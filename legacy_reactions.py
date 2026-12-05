"""Replay selected historical bridge reaction checks against approved source copies."""

from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
from math import isclose
from shutil import copy2

from openpyxl.utils.cell import coordinate_to_tuple
import xlrd

from approved_archive import APPROVED, ROOT, check_register


def cell(sheet, address):
    row, column = coordinate_to_tuple(address)
    return sheet.cell_value(row - 1, column - 1)


def support_reaction(load, span, offset, centroid):
    """Reaction from a resultant, using the archived span and eccentricity convention."""
    return load * (span - centroid + offset) / span


def compare(sheet, address, inputs, result, unit, equation):
    stored = cell(sheet, address)
    return {
        "sheet": sheet.name, "cell": address, "unit": unit, "inputs": inputs,
        "equation": equation, "computed": result, "stored": stored,
        "difference": result - stored,
        "status": "matches" if isclose(result, stored, rel_tol=0, abs_tol=1e-9) else "conflict",
    }


def benchmark(placement, pier, abutment):
    loads = placement.sheet_by_name("Loads")
    design = pier.sheet_by_name("LLOAD")
    summary = pier.sheet_by_name("loadsumm ")
    abut = abutment.sheet_by_name("LL ABUT (2)")
    checks = []
    for inputs, target in (
        (("E19", "C25", "E26", "E20"), "I28"),
        (("C161", "C166", "E167", "D161"), "I169"),
        (("H160", "H166", "F167", "F163"), "I170"),
    ):
        values = {address: cell(design, address) for address in inputs}
        checks.append(compare(design, target, values, support_reaction(*values.values()), "t",
                              "load × (span − centroid + offset) / span"))
    transverse = {item["cell"]: item["computed"] for item in checks[1:]}
    checks.append(compare(design, "I172", transverse, sum(transverse.values()), "t", "Rb + Rc"))
    archived_components = {key: cell(design, key) for key in transverse}
    checks.append(compare(design, "I172", archived_components, sum(archived_components.values()),
                          "t", "Stored Rb + stored Rc before whole-tonne rounding"))

    inputs = {address: cell(abut, address) for address in ("E14", "E19", "A19", "B14", "H24", "H12", "C22")}
    # The source's C22 expression supplies the 1.2 m addition to the deck depth.
    if inputs["C22"] != "100*(15-5.12+0.28)/15+10*(1.2+1)/15":
        raise ValueError("Unrecognized abutment braking lever arm expression")
    reaction = support_reaction(inputs["E14"], inputs["E19"], inputs["A19"], inputs["B14"])
    reaction += inputs["H24"] * (1.2 + inputs["H12"]) / inputs["E19"]
    checks.append(compare(abut, "H22", inputs, reaction, "t",
                          "Support reaction plus braking force × lever arm / span"))
    checks.append(compare(abut, "H23", {"E14": inputs["E14"], "H22": reaction},
                          inputs["E14"] - reaction, "t", "Total applied load − near reaction"))

    for rows, reaction_col, moment_col, eccentricity_col in (
        (range(5, 10), "A", "B", "H"), (range(13, 18), "C", "D", "G"),
    ):
        for row in rows:
            inputs = {key: cell(summary, key) for key in (f"{reaction_col}{row}", f"{eccentricity_col}{row}")}
            reaction, eccentricity = inputs.values()
            checks.append(compare(summary, f"{moment_col}{row}", inputs, reaction * eccentricity,
                                  "t·m", "Vertical reaction × printed transverse eccentricity"))
    typical_eccentricity = cell(loads, "F58")
    placement_comparison = []
    for reaction_cell, moment_cell in (("A7", "B7"), ("C15", "D15")):
        reaction = cell(summary, reaction_cell)
        placement_comparison.append(compare(
            summary, moment_cell, {reaction_cell: reaction, "Loads!F58": typical_eccentricity},
            reaction * typical_eccentricity, "t·m", "Vertical reaction × two-lane placement eccentricity",
        ))
    return {
        "placement_reference": {"sheet": loads.name, "code_note_cell": "A151",
                                "code_note": cell(loads, "A151")},
        "pier_example": {"span_m": cell(design, "C25"), "span_cell": "LLOAD!C25", "lanes": 3},
        "abutment_example": {"span_m": cell(abut, "E19"), "span_cell": "LL ABUT (2)!E19", "lanes": 3},
        "checks": checks,
        "two_lane_placement_comparison": placement_comparison,
        "limitations": [
            "Historical examples use the source units t and t·m.",
            "Applicable revision, usable width, axle placement and project-specific load cases require verification.",
            "Placement and pier examples show wheeled 70R. The separate abutment example lists tracked cases.",
            "Engineering review is required before transferring these reactions into a project.",
        ],
    }


def main():
    sources = check_register(APPROVED)
    stamp = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d_%H%M%S")
    run = ROOT / "outputs" / f"{stamp}_IST_legacy-slab-reactions"
    inputs = run / "input"
    outputs = run / "output"
    inputs.mkdir(parents=True)
    outputs.mkdir()
    with ExitStack() as stack:
        books = []
        provenance = []
        for source_id in (13, 15, 14):
            source, entry, _ = sources[source_id]
            copy = copy2(source, inputs / source.name)
            books.append(stack.enter_context(xlrd.open_workbook(copy, on_demand=True)))
            provenance.append({"id": source_id, "file": source.name, "sha256": entry["sha256"]})
        result = benchmark(*books)
    result["sources"] = provenance
    (outputs / "reaction-audit.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(run)


if __name__ == "__main__":
    main()
