"""Cross-check archived BEDACH estimate and footing worksheets."""

import csv
from math import fsum, isclose, isfinite, prod

from foundation import uniaxial_contact

ESTIMATE_SHEETS = ("Tech Report", "General Abs. ", "Abstract", "Bridge measurements")
ABUTMENT_FOOTINGS = {
    "CAN-ABUTMENT FOOTING DESIGN": ("D5", "D6", "D8", "D9", "D10", "E18"),
    "CAN-RETURN FOOTING DESIGN": ("D6", "D7", "D9", "D10", "D11", "E19"),
}


def numeric(value):
    return type(value) in (int, float) and isfinite(value)


def review_estimate(book, csv_path):
    abstract = book["Abstract"]
    summary = book["General Abs. "]
    total_row = next(c.row for c in abstract["F"]
                     if isinstance(c.value, str) and c.value.strip().startswith("Total"))
    items = []
    number = detail = ""
    for row in range(5, total_row):
        item, particulars, quantity, rate, unit, amount = (
            abstract[f"{col}{row}"].value for col in "ABCEFG")
        if item is not None:
            number = str(item).strip()
            detail = " ".join(str(particulars or "").split())
        if amount is None:
            continue
        calculated = quantity * rate if numeric(quantity) and numeric(rate) else None
        if calculated == 0 and quantity == 0 and isinstance(amount, str) and not amount.strip():
            status = "ZERO QUANTITY"
        elif calculated is not None and numeric(amount):
            status = "MATCH" if isclose(calculated, amount, rel_tol=0, abs_tol=.01) else "DIFFERS"
        else:
            status = "UNRESOLVED"
        items.append((number, detail, f"Abstract!G{row}", quantity, unit, rate, amount, calculated, status))
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("item", "particulars", "source_cell", "quantity", "unit", "archived_rate_inr",
                         "archived_amount_inr", "recomputed_amount_inr", "status"))
        writer.writerows(items)
    full_replay = bool(items) and all(x[-2] is not None for x in items)
    recomputed = fsum(x[-2] for x in items) if full_replay else None
    archived = abstract[f"G{total_row}"].value
    required = {address: summary[address].value for address in ("G11", "G13", "G15", "G17", "G19", "G21", "G23")}
    grand = None
    if all(numeric(value) for value in required.values()):
        subtotal = fsum(required[address] for address in ("G11", "G13", "G15", "G17"))
        grand = subtotal + required["G21"]
    return {
        "basis": book["Tech Report"]["D41"].value,
        "technical_report_cost_statement": book["Tech Report"]["D38"].value,
        "estimate_lines": len(items),
        "line_status": {status: sum(item[-1] == status for item in items)
                        for status in ("MATCH", "ZERO QUANTITY", "DIFFERS", "UNRESOLVED")},
        "abstract_cell": f"Abstract!G{total_row}",
        "abstract_archived_inr": archived,
        "abstract_recomputed_inr": recomputed,
        "abstract_matches": recomputed is not None and numeric(archived)
        and isclose(recomputed, archived, rel_tol=0, abs_tol=.01),
        "general_abstract_bridge_work_inr": summary["G9"].value,
        "general_abstract_grand_total_inr": required["G23"],
        "general_abstract_grand_total_recomputed_inr": grand,
    }


def review_footings(book):
    reviews = []
    for name, (length, width, vertical, moment, other_axis, pressure) in ABUTMENT_FOOTINGS.items():
        if name not in book:
            continue
        sheet = book[name]
        span, breadth, force, bending, transverse = (
            sheet[cell].value for cell in (length, width, vertical, moment, other_axis))
        contact = None
        if all(numeric(value) for value in (span, breadth, force, bending, transverse)):
            if min(span, breadth, force) > 0 and transverse == 0:
                contact = uniaxial_contact(force, span, breadth, bending)
        if all(numeric(value) for value in (span, force, bending)) and min(span, force) > 0:
            eccentricity = abs(bending / force)
            if eccentricity >= span / 2:
                status = "Resultant at or beyond footing edge"
            elif eccentricity > span / 6:
                status = "Outside middle third"
            else:
                status = "Within middle third along checked axis"
        else:
            eccentricity = None
            status = "Unavailable"
        reviews.append({
            "sheet": name, "length_cell": length, "vertical_cell": vertical, "moment_cell": moment,
            "archived_pressure_cell": pressure, "archived_pressure_kpa": sheet[pressure].value,
            "length_m": span, "vertical_kn": force, "moment_knm": bending,
            "eccentricity_m": eccentricity, "status": status,
            "breadth_m": breadth, "breadth_cell": width,
            "transverse_moment_knm": transverse, "transverse_moment_cell": other_axis,
            "uniaxial_contact": contact,
            "heading": sheet["A2"].value if isinstance(sheet["A2"].value, str) else None,
        })
    return reviews


def review_measurements(book, csv_path):
    """Check explicitly dimensioned cubic-metre lines in the source ledger."""
    sheet = book["Bridge measurements"]
    results = []
    for row in range(6, sheet.max_row + 1):
        element, count, length, width, depth, volume, unit = (
            sheet[f"{column}{row}"].value for column in "CDEFGHI")
        if not (isinstance(unit, str) and unit.strip().casefold() == "cum" and numeric(volume)):
            continue
        factors = (count, length, width, depth)
        if all(numeric(value) and value >= 0 for value in factors):
            computed = prod(factors)
            status = "MATCH" if isclose(computed, volume, abs_tol=.01, rel_tol=0) else "REVIEW"
        else:
            computed = None
            status = "SOURCE ONLY"
        results.append((f"{sheet.title}!H{row}", element, *factors, volume, computed, status))
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("source_cell", "element", "count", "length_m", "width_m", "depth_m",
                         "archived_volume_m3", "rectangular_product_m3", "status"))
        writer.writerows(results)
    return {
        "lines": len(results),
        "status": {status: sum(row[-1] == status for row in results)
                   for status in ("MATCH", "REVIEW", "SOURCE ONLY")},
        "basis": "Rectangular product D × E × F × G for numeric cubic-metre lines. "
                 "Source-only lines include totals and geometry expressed in text.",
    }
