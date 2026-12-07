"""Measured takeoff and bar schedules from explicit quantity and rate inputs."""

import csv
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
import json
from math import isfinite
from pathlib import Path
import re

from project import GeometryProject


def label(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} needs a source value.")
    return value.strip()


def number(value, name, *, zero=False):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError(f"{name} needs a finite number.")
    if value < 0 or (value == 0 and not zero):
        raise ValueError(f"{name} must be {'nonnegative' if zero else 'positive'}.")
    return Decimal(str(value))


def positive_count(value):
    if type(value) is not int or value <= 0:
        raise ValueError("Count must be a positive integer.")
    return value


def cost(quantity, rate):
    if rate is None:
        return None
    return (quantity * rate).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


_ARCHIVE_NOTE = "archived_rate_requires_schedule_verification"


def unit_rate(direct, components, title):
    """Return (rate, component_rows, archive_provenance).

    archive_provenance is True when any component dict carries
    ``source_workbook_sha256``, indicating the rate originated from an
    archived schedule and must be labelled accordingly in the BOQ.
    """
    if components is None:
        return (None if direct is None else number(direct, title, zero=True)), [], False
    if direct is not None:
        raise ValueError("Choose a direct rate or a component build-up for each line.")
    if not isinstance(components, list) or not components:
        raise ValueError("A rate build-up needs at least one component.")
    result = []
    archive_provenance = False
    for position, entry in enumerate(components, 1):
        if not isinstance(entry, dict) or (
            entry.keys() - {"description", "unit", "quantity_per_unit", "unit_cost", "reference",
                             "source_workbook_sha256"}
            or not {"description", "unit", "quantity_per_unit", "unit_cost", "reference"} <= entry.keys()
        ):
            raise ValueError(f"Rate component {position} needs description, unit, quantity_per_unit, unit_cost and reference.")
        if entry.get("source_workbook_sha256"):
            archive_provenance = True
        description = label(entry["description"], "Component description")
        unit = label(entry["unit"], "Component unit")
        reference = label(entry["reference"], "Component reference")
        quantity = number(entry["quantity_per_unit"], "Component quantity")
        price = number(entry["unit_cost"], "Component unit cost", zero=True)
        result.append((description, unit, quantity, price, quantity * price, reference))
    return sum((row[4] for row in result), Decimal(0)), result, archive_provenance


@dataclass(frozen=True)
class VolumeLine:
    item: str
    description: str
    reference: str
    count: int
    length_m: float
    width_m: float
    depth_m: float
    rate_per_m3: float | None = None
    rate_components: list | None = None
    source_workbook_sha256: str | None = None  # task 5.2: archive-rate provenance

    def measure(self):
        item = label(self.item, "Item")
        description = label(self.description, "Description")
        reference = label(self.reference, "Measurement reference")
        volume = positive_count(self.count)
        for name in ("length_m", "width_m", "depth_m"):
            volume *= number(getattr(self, name), name)
        rate, components, component_archive = unit_rate(self.rate_per_m3, self.rate_components, "Rate per m³")
        notes = _ARCHIVE_NOTE if (self.source_workbook_sha256 or component_archive) else ""
        return (item, description, reference, "m3", volume, rate, cost(volume, rate), notes), components


@dataclass(frozen=True)
class BarLine:
    member: str
    mark: str
    reference: str
    count: int
    diameter_mm: float
    cut_length_mm: float
    unit_mass_kg_m: float
    rate_per_kg: float | None = None
    rate_components: list | None = None
    source_workbook_sha256: str | None = None  # task 5.2: archive-rate provenance

    def measure(self):
        member = label(self.member, "Member")
        mark = label(self.mark, "Bar mark")
        reference = label(self.reference, "Bar shape or drawing reference")
        count = positive_count(self.count)
        diameter = number(self.diameter_mm, "Diameter in mm")
        cut = number(self.cut_length_mm, "Cut length in mm")
        unit_mass = number(self.unit_mass_kg_m, "Mass per metre")
        length = cut * count / 1000
        mass = length * unit_mass
        rate, components, component_archive = unit_rate(self.rate_per_kg, self.rate_components, "Rate per kg")
        notes = _ARCHIVE_NOTE if (self.source_workbook_sha256 or component_archive) else ""
        return (member, mark, reference, count, diameter, cut, unit_mass, length, mass, rate, notes), components


def records(payload, key, row_type):
    rows = payload.get(key, [])
    if not isinstance(rows, list):
        raise ValueError(f"{key} must be a list.")
    result = []
    for index, row in enumerate(rows, 1):
        try:
            result.append(row_type(**row).measure())
        except (TypeError, ArithmeticError, ValueError) as error:
            raise ValueError(f"{key} row {index}: {error}") from error
    return result


def expand_deck_volume(payload, *, source=None):
    """Convert a selected geometry into one nominal gross deck quantity line."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a takeoff project object.")
    if "deck" not in payload and source is None:
        return payload
    deck = payload.get("deck")
    if not isinstance(deck, dict) or deck.keys() - {
        "item", "geometry", "reference", "rate_per_m3", "rate_components", "rate_item"
    }:
        raise ValueError("Deck takeoff needs an item and a geometry source with optional pricing.")
    if source is None:
        source = deck.get("geometry"), deck.get("reference")
    elif "geometry" in deck or "reference" in deck:
        raise ValueError("Use the saved geometry or inline geometry with a reference.")
    values, reference = source
    if not isinstance(values, dict) or not {"n", "span", "width", "thickness"} <= values.keys():
        raise ValueError("Deck geometry requires a span count, centre spacing, width and slab thickness.")
    geometry = GeometryProject(**values)
    reference = label(reference, "Deck geometry source")
    pricing = {key: deck[key] for key in ("rate_per_m3", "rate_components", "rate_item") if key in deck}
    volumes = payload.get("volumes", [])
    if not isinstance(volumes, list):
        raise ValueError("volumes must be a list.")
    result = {key: value for key, value in payload.items() if key != "deck"}
    result["volumes"] = [*volumes, {
        "item": label(deck.get("item"), "Deck item"),
        "description": "Nominal gross deck slab concrete",
        "reference": f"{reference}. Centre-to-centre length × deck width × slab thickness.",
        "count": int(geometry.n), "length_m": geometry.span, "width_m": geometry.width,
        "depth_m": geometry.thickness, **pricing,
    }]
    return result


def expand_footing_volume(payload, footing, measurement):
    """Use the submitted trial footprint with a measured rectangular thickness."""
    if not isinstance(payload, dict) or not isinstance(measurement, dict) or measurement.keys() - {
        "item", "reference", "count", "thickness_m", "rate_per_m3", "rate_components"
    }:
        raise ValueError("Footing measurement requires a takeoff, item, count, thickness and source reference.")
    volumes = payload.get("volumes", [])
    if not isinstance(volumes, list):
        raise ValueError("volumes must be a list.")
    line = {
        "item": label(measurement.get("item"), "Footing item"),
        "description": "Rectangular gross footing concrete",
        "reference": label(measurement.get("reference"), "Footing measurement source"),
        "count": positive_count(measurement.get("count")),
        "length_m": footing.get("length_m"),
        "width_m": footing.get("width_m"),
        "depth_m": measurement.get("thickness_m"),
        **{key: measurement[key] for key in ("rate_per_m3", "rate_components") if key in measurement},
    }
    for field in ("length_m", "width_m", "depth_m"):
        number(line[field], f"Footing {field}")
    return {**payload, "volumes": [*volumes, line]}


def calculate(payload):
    payload = expand_deck_volume(payload)
    if not isinstance(payload, dict) or payload.keys() - {"project", "currency", "rate_basis", "volumes", "bars"}:
        raise ValueError("Expected a takeoff project object with project, currency, rate_basis, volumes and bars.")
    project = label(payload.get("project"), "Project")
    currency = label(payload.get("currency"), "Currency")
    if not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError("Use an uppercase three-letter currency code.")
    volume_entries = records(payload, "volumes", VolumeLine)
    bar_entries = records(payload, "bars", BarLine)
    volumes = [row for row, _ in volume_entries]
    bars = [row for row, _ in bar_entries]
    if not (volumes or bars):
        raise ValueError("Supply at least one measured item or bar mark.")
    if len({row[0].casefold() for row in volumes}) != len(volumes):
        raise ValueError("Volume item IDs must be unique.")
    if len({(row[0].casefold(), row[1].casefold()) for row in bars}) != len(bars):
        raise ValueError("Bar marks must be unique within each member.")
    boq = [("Volume", *row) for row in volumes]
    for member, mark, reference, _, _, _, _, _, mass, rate, notes in bars:
        boq.append(("Bar", mark, member, reference, "kg", mass, rate, cost(mass, rate), notes))
    priced = [row[-2] for row in boq if row[-2] is not None]
    rate_basis = label(payload.get("rate_basis"), "Rate basis") if priced else None
    subtotal = sum(priced, Decimal("0.00"))
    summary = {
        "Project": project,
        "Currency": currency,
        "Rate basis": rate_basis or "Unpriced",
        "Volume (m³)": str(sum((x[-4] for x in volumes), Decimal(0))),
        "Bar mass (kg)": str(sum((x[-3] for x in bars), Decimal(0))),
        "BOQ lines": len(boq),
        "Unpriced lines": len(boq) - len(priced),
        "Priced subtotal": str(subtotal) if priced else None,
        "Total": str(subtotal) if len(priced) == len(boq) else None,
    }
    analysis = [("Volume", row[0], "", "m3", *component)
                for row, components in volume_entries for component in components]
    analysis.extend(("Bar", row[1], row[0], "kg", *component)
                    for row, components in bar_entries for component in components)
    if analysis:
        summary["Rate analysis"] = [[str(value) for value in row] for row in analysis]
    return summary, boq, bars


def csv_text(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows([csv_text(value) for value in row] for row in rows)


def export_takeoff(out, calculated):
    summary, boq, bars = calculated
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "boq.csv",
              ("kind", "item", "description_or_member", "reference", "unit", "quantity",
               "currency", "rate_basis", "unit_rate", "amount", "notes"),
              ((*row[:-3], summary["Currency"], summary["Rate basis"], *row[-3:]) for row in boq))
    write_csv(out / "bar-schedule.csv",
              ("member", "mark", "reference", "count", "diameter_mm", "cut_length_mm",
               "unit_mass_kg_m", "total_length_m", "mass_kg", "rate_per_kg"),
              (row[:-1] for row in bars))  # strip notes — physical schedule only
    write_csv(out / "rate-analysis.csv",
              ("kind", "item", "member", "output_unit", "component", "input_unit",
               "quantity_per_output_unit", "input_unit_cost", "cost_per_output_unit",
               "component_reference", "currency", "rate_basis"),
              ((*row, summary["Currency"], summary["Rate basis"]) for row in summary.get("Rate analysis", ())))
    (out / "takeoff-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return {key: value for key, value in summary.items() if key != "Rate analysis"}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(export_takeoff(args.output, calculate(json.loads(args.project.read_text(encoding="utf-8-sig")))))



# ---------------------------------------------------------------------------
# Item 31 — Design-linked quantities from BridgeProject
# ---------------------------------------------------------------------------

def design_linked_quantities(project, rates: dict = None) -> dict:
    """
    Build a preliminary substructure BOQ from BridgeProject dimensions.

    Each line includes description, quantity_m3, basis, and status.
    Rate amounts are optional (None if rates not supplied).
    Not certified for construction use.
    """
    from project import BridgeProject  # noqa: PLC0415
    lines = []

    n = project.n_spans
    s = project.span_cc_m
    w = project.deck_width_m
    t = project.deck_thickness_m
    wc = project.wearing_coat_m
    pw = project.pier_width_m

    # 1. Deck concrete (gross, centre-to-centre dimensions)
    deck_vol = n * s * w * t
    lines.append({
        "description": "Deck slab concrete (M25, gross c/c dimensions)",
        "quantity_m3": round(deck_vol, 3),
        "basis": f"{n} spans × {s} m × {w} m × {t} m. Gross c/c. No deductions.",
        "status": "design_linked",
    })

    # 2. Wearing coat
    wc_vol = n * s * max(w - 0.3, w * 0.9) * wc
    lines.append({
        "description": "Wearing coat (bituminous / cement concrete)",
        "quantity_m3": round(wc_vol, 3),
        "basis": f"{n} spans × {s} m × {max(w-0.3, w*0.9):.2f} m × {wc} m. 0.3 m deducted for kerbs. Assumed.",
        "status": "design_linked",
    })

    # 3. Pier concrete (preliminary estimate)
    n_piers = max(n - 1, 0)
    if n_piers > 0:
        if project.deck_level_m is not None and project.founding_level_m is not None:
            pier_h = abs(project.deck_level_m - project.founding_level_m)
        else:
            pier_h = 9.81  # Assumed — requires engineering confirmation
        pier_breadth = w * 0.14  # Assumed — requires engineering confirmation
        pier_vol = n_piers * pw * pier_breadth * pier_h
        lines.append({
            "description": "Pier concrete (preliminary estimate, M25)",
            "quantity_m3": round(pier_vol, 3),
            "basis": (
                f"{n_piers} piers × {pw} m × {pier_breadth:.2f} m (assumed breadth = deck_width × 0.14) "
                f"× {pier_h:.2f} m. Preliminary estimate. Assumed — requires engineering confirmation."
            ),
            "status": "preliminary_estimate",
        })
    else:
        pier_vol = 0.0

    # 4. Pier caps (preliminary)
    if n_piers > 0:
        cap_w = pw + 0.6   # Assumed — requires engineering confirmation
        cap_d = w          # cap spans full deck width — Assumed
        cap_h = 0.6        # Assumed — requires engineering confirmation
        cap_vol = n_piers * cap_w * cap_d * cap_h
        lines.append({
            "description": "Pier cap concrete (preliminary estimate)",
            "quantity_m3": round(cap_vol, 3),
            "basis": (
                f"{n_piers} caps × {cap_w:.2f} m × {cap_d:.2f} m × {cap_h} m. "
                "Assumed dimensions. Requires structural design."
            ),
            "status": "preliminary_estimate",
        })
    else:
        cap_vol = 0.0

    # 5. Abutments (2 × preliminary estimate = 15% of pier volume as default with note)
    abut_vol = max(pier_vol * 0.15, 1.0) * 2  # Assumed — requires engineering confirmation
    lines.append({
        "description": "Abutment concrete (preliminary estimate, 2 abutments)",
        "quantity_m3": round(abut_vol, 3),
        "basis": (
            "2 abutments × 15% of pier volume (default preliminary estimate). "
            "Replace with structural design quantities. Assumed — requires engineering confirmation."
        ),
        "status": "preliminary_estimate",
    })

    # Rate amounts
    total_m3 = sum(ln["quantity_m3"] for ln in lines)
    total_cost: float | None = None
    if rates:
        cost_sum = 0.0
        all_priced = True
        for ln in lines:
            rate_key = ln["description"][:40]
            matched = None
            for key in rates:
                if key[:40] in rate_key or rate_key in key[:40]:
                    matched = rates[key]
                    break
            if matched is not None:
                ln["rate_inr_m3"] = matched
                ln["amount_inr"] = round(ln["quantity_m3"] * matched, 2)
                cost_sum += ln["amount_inr"]
            else:
                all_priced = False
        if all_priced:
            total_cost = round(cost_sum, 2)

    return {
        "lines": lines,
        "total_m3_concrete": round(total_m3, 3),
        "total_cost_inr": total_cost,
        "basis": (
            "Design-linked quantities from BridgeProject inputs. "
            "Piers, caps and abutments are preliminary estimates. "
            "Not certified for construction use."
        ),
        "status": "design_linked_with_preliminary_estimates",
    }


# ---------------------------------------------------------------------------
# Task 5.1 — Archived rate fixture (archive-evidence-wiring spec)
# ---------------------------------------------------------------------------

def archived_rate_fixture(
    group_id: str,
    sheet_name: str,
    component_rows: list,
    *,
    source_workbook_sha256: str,
    schedule_year_label: str,
    location_label: str,
) -> dict:
    """
    Validate and format a set of archived rate line items.

    Each element of component_rows must be a tuple/list of exactly four values:
        (item_code: str, description: str, unit: str, rate_inr: int | float)

    total_rate_inr is the exact Decimal sum converted to float.

    Returns:
        {
          "source_group": group_id,
          "source_sheet": sheet_name,
          "source_workbook_sha256": source_workbook_sha256,
          "schedule_year_label": schedule_year_label,
          "location_label": location_label,
          "applicability_note": "archived_rate_requires_schedule_verification",
          "line_items": [{"item_code", "description", "unit", "rate_inr"}, ...],
          "total_rate_inr": float,
          "review_status": "engineering_review_required",
        }

    Raises ValueError with the offending field name for any validation failure.
    """
    for field_name, field_value in (
        ("group_id", group_id),
        ("sheet_name", sheet_name),
        ("source_workbook_sha256", source_workbook_sha256),
        ("schedule_year_label", schedule_year_label),
        ("location_label", location_label),
    ):
        if not isinstance(field_value, str) or not field_value.strip():
            raise ValueError(f"{field_name} must be a non-empty string")

    if not isinstance(component_rows, list) or not component_rows:
        raise ValueError("component_rows must be a non-empty list")

    line_items = []
    total = Decimal(0)
    for position, row in enumerate(component_rows, 1):
        if not isinstance(row, (tuple, list)) or len(row) != 4:
            raise ValueError(
                f"component_rows row {position}: each row must be a tuple/list of exactly 4 elements "
                "(item_code, description, unit, rate_inr)"
            )
        item_code, description, unit, rate_inr = row
        for str_field_name, str_val in (
            ("item_code", item_code),
            ("description", description),
            ("unit", unit),
        ):
            if not isinstance(str_val, str) or not str_val.strip():
                raise ValueError(
                    f"component_rows row {position}: {str_field_name} must be a non-empty string"
                )
        if type(rate_inr) not in (int, float) or not isfinite(rate_inr) or rate_inr < 0:
            raise ValueError(
                f"component_rows row {position}: rate_inr must be a finite non-negative number"
            )
        total += Decimal(str(rate_inr))
        line_items.append({
            "item_code": item_code.strip(),
            "description": description.strip(),
            "unit": unit.strip(),
            "rate_inr": rate_inr,
        })

    return {
        "source_group": group_id.strip(),
        "source_sheet": sheet_name.strip(),
        "source_workbook_sha256": source_workbook_sha256.strip(),
        "schedule_year_label": schedule_year_label.strip(),
        "location_label": location_label.strip(),
        "applicability_note": "archived_rate_requires_schedule_verification",
        "line_items": line_items,
        "total_rate_inr": float(total),
        "review_status": "engineering_review_required",
    }


# --- Task 5.2 archived-rate enforcement ---
ARCHIVED_RATE_NOTE = 'archived_rate_requires_schedule_verification'

def apply_archived_rate_notes(boq_rows, rate_sources):
    if not rate_sources:
        return list(boq_rows)
    result = []
    for row in boq_rows:
        item_id = row[1] if len(row) > 1 else None
        source = rate_sources.get(item_id)
        if source and 'source_workbook_sha256' in source:
            existing = row[-1] or ''
            if ARCHIVED_RATE_NOTE not in existing:
                note = (existing + '; ' + ARCHIVED_RATE_NOTE).lstrip('; ')
            else:
                note = existing
            row = row[:-1] + (note,)
        result.append(row)
    return result

