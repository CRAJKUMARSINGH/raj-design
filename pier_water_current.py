"""Archived pier water-current load chains and direction consistency evidence."""

from math import cos, isclose, isfinite, sin
from zipfile import ZipFile

from workbook import load_source_workbook, sheet_parts

PIER = "STABILITY CHECK FOR PIER"
DIRECTIONS = {
    "longitudinal": ((88, 97, 106), (113, 115, 117)),
    "transverse": ((129, 138, 147), (154, 156, 158)),
}


def numeric(value):
    return type(value) in (int, float) and isfinite(value)


def worksheet_candidates(skew):
    angle = "(20+ABS(J5))" if skew else "20"
    yield "E77", "E15", ("E15",), lambda v: v["E15"]
    yield "D79", "E77", ("E77",), lambda v: v["E77"]
    yield "D80", f"D79*SIN({angle}*3.14/180)", ("D79", "J5") if skew else ("D79",), (
        lambda v: v["D79"] * sin((20 + abs(v.get("J5", 0))) * 3.14 / 180))
    yield "D81", "D80^2*2", ("D80",), lambda v: v["D80"] ** 2 * 2
    yield "D82", "E8-E18", ("E8", "E18"), lambda v: v["E8"] - v["E18"]
    yield "E119", "E77", ("E77",), lambda v: v["E77"]
    yield "D120", "E119", ("E119",), lambda v: v["E119"]
    yield "D121", "D120*COS(20*3.14/180)", ("D120",), lambda v: v["D120"] * cos(20 * 3.14 / 180)
    yield "D122", "D121^2*2", ("D121",), lambda v: v["D121"] ** 2 * 2
    yield "D123", "D82", ("D82",), lambda v: v["D82"]
    # Rebind the velocity-square ordinates only when the archived SOM profile agrees.
    for row, base in ((82, "D81"), (123, "D122")):
        yield f"F{row}", base, (base,), lambda v, b=base: v[b]
        for column, depth in (("G", .975), ("H", 1.1)):
            top, height = f"F{row}", f"D{row}"
            yield f"{column}{row}", f"{top}*({height}-{depth})/{height}", (top, height), (
                lambda v, t=top, h=height, d=depth: v[t] * (v[h] - d) / v[h])
    for direction, (forces, totals) in DIRECTIONS.items():
        profile_row = 82 if direction == "longitudinal" else 123
        for force_row, left, right in zip(forces, "FGH", "GHJ"):
            left_cell, right_cell = f"{left}{profile_row}", f"{right}{profile_row}"
            a, b = f"D{force_row - 4}", f"F{force_row - 4}"
            for target, upstream in ((a, left_cell), (b, right_cell)):
                yield target, upstream, (upstream,), lambda v, key=upstream: v[key]
            result = f"H{force_row - 4}"
            yield result, f"({a}+{b})/2", (a, b), lambda v, a=a, b=b: (v[a] + v[b]) / 2
            for col, upstream in (("H", result), ("J", f"H{force_row - 3}")):
                yield f"{col}{force_row}", upstream, (upstream,), lambda v, key=upstream: v[key]
            d, f, h, j = (f"{col}{force_row}" for col in "DFHJ")
            yield f"M{force_row}", f"{d}*{f}*{h}*{j}/100", (d, f, h, j), (
                lambda v, d=d, f=f, h=h, j=j: v[d] * v[f] * v[h] * v[j] / 100)
            for row in range(force_row + 1, force_row + 4):
                area_force, location, level = f"M{force_row}", f"P{force_row}", f"D{row}"
                yield f"F{row}", area_force, (area_force,), lambda v, key=area_force: v[key]
                yield f"H{row}", f"{location}-{level}", (location, level), (
                    lambda v, z=location, o=level: v[z] - v[o])
                yield f"J{row}", f"{area_force}*({location}-{level})", (area_force, location, level), (
                    lambda v, q=area_force, z=location, o=level: v[q] * (v[z] - v[o]))
        for offset, row in enumerate(totals, 1):
            keys = tuple(f"J{force_row + offset}" for force_row in forces)
            for target, upstream in zip((f"F{row-1}", f"H{row-1}", f"H{row}"), keys):
                yield target, upstream, (upstream,), lambda v, key=upstream: v[key]
            yield f"J{row}", "+".join(keys), keys, lambda v: sum(v.values())


def recover_pier_water_current(source, donor, *, skew, design_velocity_cell=None):
    """Restore only locally corroborated calculations. Keep conflicting moments separate."""
    book = load_source_workbook(source)
    archived = load_source_workbook(source, data_only=True)
    donor_book = load_source_workbook(donor)
    try:
        sheet, values, witness = book[PIER], archived[PIER], donor_book[PIER]
        if any(sheet[cell].value != witness[cell].value for cell in ("B75", "B76", "B111", "B118", "B152")):
            return [], []
        with ZipFile(source) as package:
            part = dict(sheet_parts(package))[PIER]
        changes, evidence = [], []
        if design_velocity_cell:
            hydraulic = archived["afflux calculation"]
            label = hydraulic[f"A{design_velocity_cell[1:]}"].value
            velocity = hydraulic[design_velocity_cell].value
            if (isinstance(label, str) and label.strip().casefold() == "however we consider design velocity"
                    and numeric(velocity) and numeric(sheet["E15"].value)
                    and isclose(velocity, sheet["E15"].value, rel_tol=1e-12)):
                location = f"'afflux calculation'!{design_velocity_cell}"
                changes.append((part, "E15", str(velocity), location))
                evidence.append({
                    "sheet": PIER, "cell": "E15", "original": str(velocity),
                    "replayed_formula": "=" + location,
                    "source_cells": [location], "source_values": {location: velocity},
                    "dependency_map": {"adopted_design_velocity_m_s": location},
                    "basis": "Same-project adopted design velocity agrees with the archived pier input.",
                    "status": "reconstructed_requires_engineering_review",
                })
        restored = set()
        totals = {f"J{row}" for _, rows in DIRECTIONS.values() for row in rows}
        for cell, formula, inputs, compute in worksheet_candidates(skew):
            old = sheet[cell].value
            operands = {key: values[key].value for key in inputs}
            if not numeric(old) or not all(numeric(value) for value in operands.values()):
                continue
            try:
                expected = compute(operands)
            except ZeroDivisionError:
                continue
            if not isclose(expected, old, rel_tol=1e-9, abs_tol=1e-9):
                continue
            if cell in totals and not all(key in restored or sheet[key].data_type == "f" for key in inputs):
                continue
            changes.append((part, cell, str(old), formula))
            restored.add(cell)
            evidence.append({
                "sheet": PIER, "cell": cell, "original": str(old), "replayed_formula": "=" + formula,
                "source_cells": [f"{PIER}!{key}" for key in inputs], "source_values": operands,
                "donor_workbook": donor.name, "donor_cell": f"{PIER}!{cell}",
                "donor_formula": witness[cell].value, "dependency_map": {key: key for key in inputs},
                "basis": "Local force and moment operands reproduce the archived result. Legacy pressure and angle convention.",
                "status": "reconstructed_requires_engineering_review",
            })
        return changes, evidence
    finally:
        book.close()
        archived.close()
        donor_book.close()


def review_pier_water_current(book):
    sheet = book[PIER]
    rows = []
    for direction, (forces, totals) in DIRECTIONS.items():
        for offset, total in enumerate(totals, 1):
            members = []
            levels = []
            valid = True
            for label, row in zip(("Deck slab", "Pier cap", "Pier shaft"), forces):
                force, rl, reference = (sheet[cell].value for cell in (f"M{row}", f"P{row}", f"D{row + offset}"))
                if not all(numeric(value) for value in (force, rl, reference)):
                    valid = False
                    break
                levels.append(reference)
                moment_cell = f"J{row + offset}"
                moment = force * (rl - reference)
                stored_member = sheet[moment_cell].value
                members.append(dict(element=label, force_kn=force, force_rl_m=rl,
                                    lever_m=rl - reference, moment_knm=moment,
                                    workbook_moment_cell=moment_cell,
                                    workbook_moment_knm=stored_member if numeric(stored_member) else None,
                                    moment_difference_knm=moment - stored_member if numeric(stored_member) else None,
                                    force_cell=f"M{row}", force_level_cell=f"P{row}",
                                    moment_reference_level_cell=f"D{row + offset}"))
            stored = sheet[f"J{total}"].value
            valid = valid and all(isclose(level, levels[0], abs_tol=1e-9, rel_tol=0) for level in levels)
            calculated = sum(item["moment_knm"] for item in members) if valid else None
            rows.append(dict(direction=direction, reference_rl_m=levels[0] if valid else None,
                             force_kn=sum(item["force_kn"] for item in members) if valid else None,
                             calculated_moment_knm=calculated, workbook_moment_knm=stored if numeric(stored) else None,
                             moment_difference_knm=calculated - stored if valid and numeric(stored) else None,
                             workbook_total_cell=f"J{total}", members=members,
                             status=("withheld" if calculated is None or not numeric(stored) else
                                     "matches" if isclose(calculated, stored, abs_tol=.01, rel_tol=0) else "conflict")))
    return rows
