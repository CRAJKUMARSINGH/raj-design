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


def unit_rate(direct, components, title):
    if components is None:
        return (None if direct is None else number(direct, title, zero=True)), []
    if direct is not None:
        raise ValueError("Choose a direct rate or a component build-up for each line.")
    if not isinstance(components, list) or not components:
        raise ValueError("A rate build-up needs at least one component.")
    result = []
    for position, entry in enumerate(components, 1):
        if not isinstance(entry, dict) or entry.keys() != {
            "description", "unit", "quantity_per_unit", "unit_cost", "reference"
        }:
            raise ValueError(f"Rate component {position} needs description, unit, quantity_per_unit, unit_cost and reference.")
        description = label(entry["description"], "Component description")
        unit = label(entry["unit"], "Component unit")
        reference = label(entry["reference"], "Component reference")
        quantity = number(entry["quantity_per_unit"], "Component quantity")
        price = number(entry["unit_cost"], "Component unit cost", zero=True)
        result.append((description, unit, quantity, price, quantity * price, reference))
    return sum((row[4] for row in result), Decimal(0)), result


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

    def measure(self):
        item = label(self.item, "Item")
        description = label(self.description, "Description")
        reference = label(self.reference, "Measurement reference")
        volume = positive_count(self.count)
        for name in ("length_m", "width_m", "depth_m"):
            volume *= number(getattr(self, name), name)
        rate, components = unit_rate(self.rate_per_m3, self.rate_components, "Rate per m³")
        return (item, description, reference, "m3", volume, rate, cost(volume, rate)), components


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
        rate, components = unit_rate(self.rate_per_kg, self.rate_components, "Rate per kg")
        return (member, mark, reference, count, diameter, cut, unit_mass, length, mass, rate), components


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
    for member, mark, reference, _, _, _, _, _, mass, rate in bars:
        boq.append(("Bar", mark, member, reference, "kg", mass, rate, cost(mass, rate)))
    priced = [row[-1] for row in boq if row[-1] is not None]
    rate_basis = label(payload.get("rate_basis"), "Rate basis") if priced else None
    subtotal = sum(priced, Decimal("0.00"))
    summary = {
        "Project": project,
        "Currency": currency,
        "Rate basis": rate_basis or "Unpriced",
        "Volume (m³)": str(sum((x[-3] for x in volumes), Decimal(0))),
        "Bar mass (kg)": str(sum((x[-2] for x in bars), Decimal(0))),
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
               "currency", "rate_basis", "unit_rate", "amount"),
              ((*row[:-2], summary["Currency"], summary["Rate basis"], *row[-2:]) for row in boq))
    write_csv(out / "bar-schedule.csv",
              ("member", "mark", "reference", "count", "diameter_mm", "cut_length_mm",
               "unit_mass_kg_m", "total_length_m", "mass_kg", "rate_per_kg"), bars)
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
