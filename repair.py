"""Compatibility edits applied only to generated workbook copies."""

import re
from math import isclose, isfinite
from zipfile import ZipFile

from lxml import etree as ET

from workbook import load_source_workbook, sheet_parts, write_workbook


def plan_repairs(source, som=False, *, restore_deck_heading=False):
    changes = []
    workbook_names = "xl/workbook.xml"
    with ZipFile(source) as package:
        book = ET.fromstring(package.read(workbook_names))
        scoped = {}
        for name in book.findall("{*}definedNames/{*}definedName"):
            if name.get("localSheetId") is not None and re.fullmatch(
                r"(?:'[^']+'|\w+)!\$?[A-Z]+\$?\d+", name.text or ""
            ):
                scoped.setdefault(int(name.get("localSheetId")), {})[name.get("name")] = name.text
        for index, (sheet, part) in enumerate(sheet_parts(package)):
            root = ET.fromstring(package.read(part))
            for cell in root.findall("{*}sheetData/{*}row/{*}c"):
                formula = cell.find("{*}f")
                if formula is None or not formula.text:
                    value = cell.findtext("{*}v")
                    if (restore_deck_heading and sheet == "Deck Anchorage" and cell.get("r") == "A2"
                            and cell.get("t") == "e" and value == "#REF!"):
                        changes.append((part, "A2", value, "'STABILITY CHECK FOR PIER'!A2"))
                    continue
                address = cell.get("r")
                old = formula.text
                parts = re.split(r'("(?:[^"]|"")*"|\'(?:[^\']|\'\')*\')', old)
                for position in range(0, len(parts), 2):
                    for name, reference in scoped.get(index, {}).items():
                        parts[position] = re.sub(
                            r"(?<![\w.])" + re.escape(name) + r"(?![\w.!])",
                            lambda match: reference, parts[position], flags=re.I,
                        )
                updated = "".join(parts)
                if (restore_deck_heading and sheet == "Deck Anchorage"
                        and address == "A2" and old == "#REF!"):
                    # Both source books repeat the work title in the pier heading.
                    updated = "'STABILITY CHECK FOR PIER'!A2"
                if som and sheet == "Pier Cap":
                    # Historical substitutions from repairs.json, pending engineering review.
                    updated = updated.replace("'[6]STABILITY CHECK FOR PIER'!",
                                              "'STABILITY CHECK FOR PIER'!")
                    updated = updated.replace("'[6]STABILITY CHECK ABUTMENT'!",
                                              "'STABILITY CHECK ABUTMENT'!")
                if address in {"A1", "A2"}:
                    # Scalar heading formulas over a single-row, merged source range.
                    updated = re.sub(r"^(.+!\$?A\$?\d+):\$?[A-Z]+\$?(\d+)$",
                                     heading_intersection, updated)
                if updated != old:
                    changes.append((part, address, old, updated))
    return changes


def heading_intersection(match):
    first = match[1]
    return first if re.search(r"\d+$", first)[0] == match[2] else match[0]


def compare_named_ayad_footing(source, reconstruction_values):
    """Audit the workbook actually named by the SOM relationships."""
    book = load_source_workbook(source)
    footing = book["FOOTING DESIGN"]
    diagram = book["STRESS DIAGRAM"]
    width, offset = (footing[cell].value for cell in ("D13", "D22"))
    if (diagram["D18"].value, diagram["B21"].value, footing["E23"].value) != (
        "='FOOTING DESIGN'!D13", "='FOOTING DESIGN'!E23", "=D13*D22"
    ) or not all(type(value) in (float, int) for value in (width, offset)):
        raise ValueError("Unexpected formula chain in the Ayad footing comparison copy.")
    fresh = {"D18": width, "B21": width * offset}
    converted = load_source_workbook(source, data_only=True)["STRESS DIAGRAM"]
    if any(converted[cell].value != value for cell, value in fresh.items()):
        raise ValueError("The Ayad footing comparison copy disagrees with its recalculated values.")
    differences = {cell: fresh[cell] - value for cell, value in reconstruction_values.items()}
    return {
        "linked_workbook": "design of Pier Footing ayad bridge.xls",
        "comparison_copy": source.name,
        "sheet": diagram.title,
        "named_source_values": fresh,
        "som_reconstruction_values": reconstruction_values,
        "differences": differences,
        "status": "source_conflict_requires_engineering_review" if any(differences.values())
                  else "source_values_agree",
    }


def prepare(source, dest):
    changes = plan_repairs(source)
    write_workbook(source, dest, {}, repairs=changes)
    return changes


def bedach_load_summary_repairs(source, high_level, sirval):
    """Recover local links only when both references and BEDACH precedents agree."""
    archive = load_source_workbook(source, data_only=True)
    trial = load_source_workbook(source)
    references = [load_source_workbook(path)["loadsumm "] for path in (high_level, sirval)]
    with ZipFile(source) as package:
        part = dict(sheet_parts(package))["loadsumm "]
    repairs = []
    for row in trial["loadsumm "].iter_rows():
        for cell in row:
            if cell.value != "=#N/A":
                continue
            formula, confirmation = (sheet[cell.coordinate].value for sheet in references)
            if formula != confirmation or not isinstance(formula, str):
                continue
            if not re.fullmatch(r"=LLOAD![A-Z]+\d+(?:\+LLOAD![A-Z]+\d+)*", formula):
                continue
            addresses = re.findall(r"LLOAD!([A-Z]+\d+)", formula)
            inputs = [trial["LLOAD"][address].value for address in addresses]
            expected = archive["loadsumm "][cell.coordinate].value
            if all(type(value) in (int, float) for value in (*inputs, expected)):
                if isclose(sum(inputs), expected, rel_tol=1e-9, abs_tol=1e-9):
                    repairs.append((part, cell.coordinate, "#N/A", formula[1:]))
    return repairs


def bedach_title_array(source):
    """Evaluate the direct Tech Report title array from eight original cells."""
    book = load_source_workbook(source)
    sheet = book["Tech Report"]
    title = sheet["D3"].value
    if (getattr(title, "ref", None), getattr(title, "text", None)) != (
        "D3:K3", "='afflux calculation'!A4:H4"
    ):
        return {}
    cells = book["afflux calculation"]["A4:H4"][0]
    if any(cell.data_type in {"f", "e"} for cell in cells):
        return {}
    return {(sheet.title, f"{column}3"): cell.value if cell.value is not None else 0
            for column, cell in zip("DEFGHIJK", cells)}


def excel_literal(value):
    if isinstance(value, str):
        return '"' + value.replace('"', '""') + '"'
    if type(value) in (int, float) and isfinite(value):
        return format(value, ".15g")
    raise ValueError(f"Unsupported source literal: {value!r}")


def som_external_source_repairs(source, trough_source, footing_source):
    """Localize SOM links only when the supplied source cells corroborate the archive."""
    if not trough_source or not footing_source or not trough_source.exists() or not footing_source.exists():
        return [], []
    book = load_source_workbook(source)
    cached = load_source_workbook(source, data_only=True)
    trough = load_source_workbook(trough_source)
    footing = load_source_workbook(footing_source)
    footing_cached = load_source_workbook(footing_source, data_only=True)
    if "TROUGH" not in trough.sheetnames or "STRESS DIAGRAM" not in footing.sheetnames:
        raise ValueError("The supplied SOM source workbooks lack the required sheets")
    if footing["STRESS DIAGRAM"]["D18"].value != "='FOOTING DESIGN'!D13":
        raise ValueError("Unexpected STRESS DIAGRAM D18 formula")
    if footing["STRESS DIAGRAM"]["B21"].value != "='FOOTING DESIGN'!E23":
        raise ValueError("Unexpected STRESS DIAGRAM B21 formula")
    if footing["FOOTING DESIGN"]["E23"].value != "=D13*D22":
        raise ValueError("Unexpected footing tension-area formula")
    width = footing["FOOTING DESIGN"]["D13"].value
    offset = footing["FOOTING DESIGN"]["D22"].value
    if type(width) not in (int, float) or type(offset) not in (int, float):
        raise ValueError("Footing source inputs must be numeric")
    stress_values = {"D18": width, "B21": width * offset}
    for cell, value in stress_values.items():
        if not isclose(value, footing_cached["STRESS DIAGRAM"][cell].value, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"Footing source cache does not corroborate {cell}")
    with ZipFile(source) as package:
        parts = dict(sheet_parts(package))
    changes, evidence = [], []
    for sheet_name in ("STEEL IN FLARED  PIER BASE ", "STEEL IN PIER"):
        sheet = book[sheet_name]
        for row in sheet.iter_rows():
            for cell in row:
                match = re.fullmatch(r"=\[1\]TROUGH!([A-Z]+\d+)", str(cell.value), flags=re.I)
                if not match:
                    continue
                reference = match[1].upper()
                source_cell = trough["TROUGH"][reference]
                value = source_cell.value
                if source_cell.data_type in {"f", "e"} or value is None:
                    raise ValueError(f"TROUGH source is not a literal at {reference}")
                archived = cached[sheet_name][cell.coordinate].value
                same = (isclose(value, archived, rel_tol=1e-12, abs_tol=1e-12)
                        if type(value) in (int, float) and type(archived) in (int, float)
                        else value == archived)
                if not same:
                    raise ValueError(f"TROUGH source does not corroborate {sheet_name}!{cell.coordinate}")
                formula = excel_literal(value)
                changes.append((parts[sheet_name], cell.coordinate, str(cell.value)[1:], formula))
                evidence.append({
                    "sheet": sheet_name, "cell": cell.coordinate, "original": cell.value,
                    "replayed_formula": "=" + formula, "source_workbook": trough_source.name,
                    "source_cells": [f"TROUGH!{reference}"], "source_values": {reference: value},
                    "archived_value": archived,
                    "basis": "Supplied TROUGH literal; SOM external-link cache corroborates",
                    "status": "reconstructed_requires_engineering_review",
                })
    for sheet_name, index in (("FOOTING DESIGN", 2), ("ABUTMENT FOOTING DESIGN", 7)):
        cell = book[sheet_name]["E56"]
        original = str(cell.value)
        pattern = rf"'\[{index}\]STRESS DIAGRAM'!(D18|B21)"
        if not re.search(pattern, original, flags=re.I):
            raise ValueError(f"Unexpected external stress link at {sheet_name}!E56")
        formula = re.sub(pattern, lambda match: excel_literal(stress_values[match[1].upper()]),
                         original, flags=re.I)
        changes.append((parts[sheet_name], "E56", original[1:], formula[1:]))
        evidence.append({
            "sheet": sheet_name, "cell": "E56", "original": original,
            "replayed_formula": formula, "source_workbook": footing_source.name,
            "source_cells": ["STRESS DIAGRAM!D18", "STRESS DIAGRAM!B21"],
            "source_values": stress_values,
            "source_formulas": {key: footing["STRESS DIAGRAM"][key].value for key in stress_values},
            "archived_value": cached[sheet_name]["E56"].value,
            "basis": "Supplied footing formulas freshly evaluated; SOM external-link caches corroborate",
            "status": "reconstructed_requires_engineering_review",
        })
    return changes, evidence


ANCHORAGE_LINKS = {
    "sirval": {
        "L6": ("'afflux calculation'!C86", ("C86",), "Afflux flood level"),
        "D7": ("'afflux calculation'!B84", ("B84",), "Afflux"),
        "F9": ("'afflux calculation'!C17", ("C17",), "Number of spans"),
        "E20": ("'afflux calculation'!C13/'afflux calculation'!C83", ("C13", "C83"),
                "Obstructed velocity derived as discharge divided by net flow area"),
        "I24": ("D24+'afflux calculation'!B84", ("B84",), "HFL plus afflux"),
        "F26": ("'afflux calculation'!B84", ("B84",), "Afflux"),
    },
    "bedach-high": {
        "L6": ("'afflux calculation'!C92", ("C92",), "Afflux flood level"),
        "D7": ("'afflux calculation'!B86", ("B86",), "Afflux"),
        "F9": ("'afflux calculation'!C19", ("C19",), "Number of spans"),
        "E20": ("'afflux calculation'!B91", ("B91",), "Adopted design velocity"),
        "I24": ("D24+'afflux calculation'!B86", ("B86",), "HFL plus afflux"),
        "F26": ("'afflux calculation'!B86", ("B86",), "Afflux"),
    },
    "bedach-submersible": {
        "L6": ("'afflux calculation'!C93", ("C93",), "Afflux flood level"),
        "D7": ("'afflux calculation'!B87", ("B87",), "Afflux"),
        "F9": ("'afflux calculation'!B21", ("B21",), "Number of spans"),
        "E20": ("'afflux calculation'!B92", ("B92",), "Adopted design velocity"),
        "I24": ("D24+'afflux calculation'!B87", ("B87",), "HFL plus afflux"),
        "F26": ("'afflux calculation'!B87", ("B87",), "Afflux"),
    },
}

ANCHORAGE_DONOR_INPUTS = {"L6": "F79", "D7": "B78", "F9": "C18", "E20": "B83",
                         "I24": "B78", "F26": "B78"}
ANCHORAGE_UNITS = {"L6": "m RL", "D7": "m", "F9": "count", "E20": "m/s",
                   "I24": "m RL", "F26": "m"}


def deck_anchorage_repairs(source, case, reference):
    """Recover broken links only where the common SOM template and local data agree."""
    links = ANCHORAGE_LINKS.get(case)
    if not links:
        return [], []
    book = load_source_workbook(source)
    cached = load_source_workbook(source, data_only=True)
    template = load_source_workbook(reference)["Deck Anchorage"]
    sheet = book["Deck Anchorage"]
    if sheet["A2"].value in ("=#REF!", "#REF!"):
        local_title = cached["STABILITY CHECK FOR PIER"]["A2"].value
        if not isinstance(local_title, str) or not local_title.strip() or local_title.startswith("#"):
            raise ValueError("A local project title is required to restore the anchorage heading.")
    for row in sheet.iter_rows():
        for cell in row:
            if cell.data_type != "f" or "#REF!" in str(cell.value) or cell.coordinate == "A2":
                continue
            expected = template[cell.coordinate].value
            if not isinstance(expected, str) or cell.value.casefold() != expected.casefold():
                raise ValueError(f"Deck Anchorage template differs at {cell.coordinate}")
    with ZipFile(source) as package:
        part = dict(sheet_parts(package))["Deck Anchorage"]
    changes, evidence = [], []
    for coordinate, (formula, references, basis) in links.items():
        cell = sheet[coordinate]
        if cell.data_type != "e" and "#REF!" not in str(cell.value):
            continue
        donor_ref = f"'afflux calculation'!{ANCHORAGE_DONOR_INPUTS[coordinate]}"
        donor_formula = template[coordinate].value
        donor_prefix = "=D24+" if coordinate == "I24" else "="
        if donor_formula != donor_prefix + donor_ref:
            raise ValueError(f"Unexpected donor anchorage formula at {coordinate}.")
        target_refs = [f"'afflux calculation'!{ref}" for ref in references]
        dependency = "/".join(target_refs)
        rebound = donor_formula[1:].replace(donor_ref, dependency)
        if rebound != formula:
            raise ValueError(f"Unexpected local anchorage binding at {coordinate}.")
        values = {ref: cached["afflux calculation"][ref].value for ref in references}
        if not all(type(value) in (int, float) and isfinite(value) for value in values.values()):
            raise ValueError(f"Anchorage source evidence is not numeric at {coordinate}")
        if len(references) == 2 and values[references[1]] <= 0:
            raise ValueError(f"Anchorage velocity requires positive flow area at {coordinate}.")
        dependency_map = {donor_ref: dependency}
        if coordinate == "I24":
            hfl = cached[sheet.title]["D24"].value
            if type(hfl) not in (int, float) or not isfinite(hfl):
                raise ValueError("Anchorage flood level requires a local D24 value.")
            dependency_map["'Deck Anchorage'!D24"] = "'Deck Anchorage'!D24"
            values["D24"] = hfl
        original = str(cell.value)
        changes.append((part, coordinate, original.removeprefix("="), rebound))
        evidence.append({
            "sheet": sheet.title, "cell": coordinate, "original": original,
            "replayed_formula": "=" + rebound,
            "donor_workbook": reference.name, "donor_cell": f"{template.title}!{coordinate}",
            "donor_formula": donor_formula, "dependency_map": dependency_map,
            "output_unit": ANCHORAGE_UNITS[coordinate],
            "source_cells": (["Deck Anchorage!D24"] if coordinate == "I24" else [])
                            + [f"afflux calculation!{ref}" for ref in references],
            "source_values": values, "basis": basis,
            "status": "reconstructed_requires_engineering_review",
        })
    return changes, evidence


def bedach_stress_diagram_repairs(source, sirval):
    """Localize three links corroborated by the supplied SIRVAL drawing and caches."""
    book = load_source_workbook(source)
    cached = load_source_workbook(source, data_only=True)
    drawing = load_source_workbook(sirval, data_only=True)["AbutMENT Drawing"]
    sheet_name = "Abut Footing STRESS DIAGRAM (2)"
    expected = {
        "B8": "='[9]CANTILEVER AbutMENT Drawing'!K7/1000",
        "F8": "='[9]CANTILEVER AbutMENT Drawing'!K8/1000",
        "D18": "='[9]CANTILEVER AbutMENT Drawing'!M33/1000",
    }
    with ZipFile(source) as package:
        part = dict(sheet_parts(package))[sheet_name]
    changes, evidence = [], []
    for coordinate, source_cell in (("B8", "K7"), ("F8", "K8"), ("D18", "M33")):
        if book[sheet_name][coordinate].value != expected[coordinate]:
            raise ValueError(f"Unexpected stress-diagram link at {coordinate}")
        value = drawing[source_cell].value
        archived = cached[sheet_name][coordinate].value
        if type(value) not in (int, float) or not isclose(value / 1000, archived, rel_tol=1e-9):
            raise ValueError(f"Stress-diagram source does not corroborate {coordinate}")
        formula = f"{value:g}/1000"
        changes.append((part, coordinate, expected[coordinate][1:], formula))
        evidence.append({
            "sheet": sheet_name, "cell": coordinate, "original": expected[coordinate],
            "replayed_formula": "=" + formula,
            "source_cells": [f"AbutMENT Drawing!{source_cell}"],
            "source_values": {source_cell: value}, "archived_value": archived,
            "basis": "Supplied SIRVAL drawing value divided by 1000; archived BEDACH result corroborates",
            "status": "reconstructed_requires_engineering_review",
        })
    return changes, evidence


def bedach_tracked_reaction_repairs(source, donor):
    """Restore the two archived tracked-load intensity and reaction chains."""
    name = "Pier Cap LL tracked vehicle"
    variables = {
        "E56": ("79.63/5.3/6.695", "B56/5.3/6.695", ("B56",)),
        "D62": ("2.24*3*1.5*1/10", "ROUND(E56,2)*3*1.5/10", ("E56",)),
        "D64": ("2.24*3-1.01", "ROUND(E56,2)*3-ROUND(D62,2)", ("E56", "D62")),
        "E87": ("79.63/5.3/1.9", "B87/5.3/B75", ("B87", "B75")),
        "D92": ("7.91*3*1.5*1/10", "ROUND(E87,2)*3*1.5/10", ("E87",)),
        "D94": ("7.91*3-3.56", "ROUND(E87,2)*3-ROUND(D92,2)", ("E87", "D92")),
    }
    bindings = {
        "E56": {"79.63": "B56"},
        "D62": {"2.24": "ROUND(E56,2)"},
        "D64": {"2.24": "ROUND(E56,2)", "1.01": "ROUND(D62,2)"},
        "E87": {"79.63": "B87", "1.9": "B75"},
        "D92": {"7.91": "ROUND(E87,2)"},
        "D94": {"7.91": "ROUND(E87,2)", "3.56": "ROUND(D92,2)"},
    }
    target = load_source_workbook(source)
    reference = load_source_workbook(donor)
    archived = load_source_workbook(donor, data_only=True)
    try:
        sheet = target[name]
        witness = reference[name]
        for label in ("B57", "B61", "B63", "B88", "B91", "B93"):
            if sheet[label].value != witness[label].value:
                return [], []
        for cell, (original_formula, _, sources) in variables.items():
            value = sheet[cell].value
            cached = archived[name][cell].value
            if (witness[cell].value != "=" + original_formula or type(value) not in (int, float)
                    or type(cached) not in (int, float) or not isclose(value, cached, rel_tol=1e-12)):
                return [], []
            if any(sheet[address].value != archived[name][address].value for address in sources):
                return [], []
        with ZipFile(source) as package:
            part = dict(sheet_parts(package))[name]
        changes, evidence = [], []
        for cell, (original_formula, formula, sources) in variables.items():
            value = sheet[cell].value
            changes.append((part, cell, str(value), formula))
            evidence.append({
                "sheet": name, "cell": cell, "original": str(value), "archived_value": value,
                "replayed_formula": "=" + formula, "donor_workbook": donor.name,
                "donor_cell": f"{name}!{cell}", "donor_formula": "=" + original_formula,
                "dependency_map": bindings[cell],
                "source_cells": [f"{name}!{address}" for address in sources],
                "source_values": {address: sheet[address].value for address in sources},
                "output_unit": "legacy T/m" if cell.startswith("E") else "legacy T",
                "basis": "Matched donor worksheet narrative and stored values. Preserves printed rounding and geometry.",
                "status": "reconstructed_requires_engineering_review",
            })
        return changes, evidence
    finally:
        archived.close()
        reference.close()
        target.close()


def bedach_estimate_amount_repairs(source):
    """Replace a reconciled estimate abstract's fixed amounts with quantity times rate."""
    from math import fsum

    book = load_source_workbook(source)
    try:
        sheet = book["Abstract"]
        total = next(cell for cell in sheet["F"] if isinstance(cell.value, str)
                     and cell.value.strip().startswith("Total"))
        with ZipFile(source) as package:
            part = dict(sheet_parts(package))[sheet.title]
        changes, evidence, amounts = [], [], []
        for row in range(5, total.row):
            quantity, rate, amount = (sheet[f"{column}{row}"].value for column in "CEG")
            if amount is None or (isinstance(amount, str) and not amount.strip() and quantity == 0):
                continue
            if (not all(type(value) in (int, float) and isfinite(value) for value in (quantity, rate, amount))
                    or not isclose(quantity * rate, amount, rel_tol=1e-12, abs_tol=1e-9)):
                return [], []
            amounts.append(amount)
            changes.append((part, f"G{row}", str(amount), f"C{row}*E{row}"))
        subtotal = sheet[f"G{total.row}"].value
        if not amounts or type(subtotal) not in (int, float) or not isclose(fsum(amounts), subtotal, rel_tol=1e-12):
            return [], []
        addresses = [cell for _, cell, _, _ in changes]
        changes.append((part, f"G{total.row}", str(subtotal), "SUM(" + ",".join(addresses) + ")"))
        for _, cell, original, formula in changes:
            row = int(cell[1:])
            sources = (f"C{row}", f"E{row}") if row != total.row else tuple(addresses)
            evidence.append({
                "sheet": sheet.title, "cell": cell, "original": original,
                "replayed_formula": "=" + formula, "source_cells": [f"Abstract!{key}" for key in sources],
                "source_values": {key: sheet[key].value for key in sources},
                "basis": "Local BEDACH quantity-rate identity and subtotal, reproduced from the archived abstract.",
                "status": "reconstructed_requires_engineering_review",
            })
        return changes, evidence
    finally:
        book.close()


def _footing_repairs_for_sheets(target, donor_xls, donor_sha256, sheets):
    """Shared implementation for footing-sheet formula recovery by similitude.

    For every cell that the donor XLS carries as a BIFF formula record, check
    whether the corresponding cell in *target* has an OOXML formula element.  If
    it does, that cell is already live — skip it.  If the target cell holds only
    a numeric value (cached-only), recover the donor formula, rebind any
    single-cell range refs produced by the BIFF decompiler (``Sheet!R1:R1`` →
    ``Sheet!R1``), verify that all sheet references exist in the target, and
    emit a change entry and an evidence record.  Cells whose required sheet
    references are absent from the target are withheld.

    Parameters
    ----------
    target:
        Path to the BEDACH XLSX workbook to be patched.
    donor_xls:
        Path to the registered XLS donor workbook (#071).
    donor_sha256:
        Lower-case hex SHA-256 that *donor_xls* must match before any cell is
        read.
    sheets:
        Sequence of worksheet names to process.

    Returns
    -------
    tuple[list, list]
        ``(changes, evidence)`` in the same format as ``plan_repairs``.

        *changes* entries: ``(part, cell_address, old_value, new_formula)``
        where *part* is the OOXML sheet part path and *new_formula* does not
        include the leading ``=``.

        *evidence* entries: dicts with ``donor_workbook``, ``donor_sha256``,
        ``donor_cell``, ``target_cell``, ``recovered_formula``,
        ``dependency_mapping``, and ``review_status``.  Withheld cells carry
        ``status = "withheld"`` and ``reason`` instead.

    Raises
    ------
    ValueError
        If the donor SHA-256 does not match, or if any required sheet from
        *sheets* is absent from the target.
    """
    from approved_archive import verified_xls
    from code_junction_check import formula_records as biff_formula_records

    # ----- 1. Verify and open donor ------------------------------------------
    donor_book = verified_xls(donor_xls.parent, donor_xls.name, donor_sha256)
    try:
        donor_records = biff_formula_records(donor_xls)
    finally:
        donor_book.release_resources()

    # ----- 2. Load target (formulas view + data view) ------------------------
    target_formulas = load_source_workbook(target)
    for sheet_name in sheets:
        if sheet_name not in target_formulas.sheetnames:
            raise ValueError(
                f"Required sheet {sheet_name!r} is absent from target workbook {target.name}"
            )
    target_sheetnames = set(target_formulas.sheetnames)

    # ----- 3. Map OOXML sheet-part paths ------------------------------------
    with ZipFile(target) as pkg:
        part_map = dict(sheet_parts(pkg))
        # Identify which cells already have OOXML formulas in each target sheet
        target_formula_cells = {}
        for sheet_name in sheets:
            part = pkg.read(part_map[sheet_name])
            root = ET.fromstring(part)
            target_formula_cells[sheet_name] = {
                cell.get("r")
                for cell in root.findall("{*}sheetData/{*}row/{*}c")
                if cell.find("{*}f") is not None
            }

    # ----- 4. Helper: normalise BIFF single-cell range refs ------------------
    _RANGE_PATTERN = re.compile(
        r"('(?:[^']|'')*'|(?!\d)\w+)!(\$?[A-Z]+\$?\d+):\2",
        re.IGNORECASE,
    )

    def _normalise(formula):
        """Collapse ``Sheet!A1:A1`` → ``Sheet!A1`` (BIFF decompiler artefact)."""
        return _RANGE_PATTERN.sub(r"\1!\2", formula)

    # ----- 5. Helper: collect sheet references from a formula ----------------
    _SHEET_REF_PATTERN = re.compile(
        r"(?:'([^']+)'|([A-Za-z_]\w*))!",
        re.IGNORECASE,
    )

    def _referenced_sheets(formula):
        return {
            m.group(1) or m.group(2)
            for m in _SHEET_REF_PATTERN.finditer(formula)
        }

    # ----- 6. Walk donor formula records for each target sheet ---------------
    changes, evidence = [], []

    for sheet_name in sheets:
        part_path = part_map[sheet_name]
        already_live = target_formula_cells[sheet_name]
        target_sheet_data = target_formulas[sheet_name]

        for (donor_sheet, cell_ref), record in sorted(donor_records.items()):
            if donor_sheet != sheet_name:
                continue

            # Skip if the target already carries a live formula here
            if cell_ref in already_live:
                continue

            # Skip if the target cell is completely absent (not cached-only)
            target_cell = target_sheet_data[cell_ref]
            cached_value = target_cell.value
            if cached_value is None:
                continue

            # Only recover cells that hold a plain numeric cache
            if not isinstance(cached_value, (int, float)):
                continue

            raw_formula = record.get("formula")
            if not raw_formula:
                evidence.append({
                    "target_cell": f"{sheet_name}!{cell_ref}",
                    "status": "withheld",
                    "reason": "Donor formula text could not be decompiled",
                })
                continue

            # Normalise BIFF single-cell range artefacts
            normalised = _normalise(raw_formula)

            # Build dependency mapping (original BIFF text → normalised)
            dep_map = {}
            if normalised != raw_formula:
                for orig_m, norm_m in zip(
                    _RANGE_PATTERN.finditer(raw_formula),
                    [normalised],  # only used for the evidence record
                ):
                    orig_ref = orig_m.group(0)
                    norm_ref = _RANGE_PATTERN.sub(r"\1!\2", orig_ref)
                    dep_map[orig_ref] = norm_ref

            # Verify every referenced sheet exists in the target
            refs = _referenced_sheets(normalised)
            missing_sheets = refs - target_sheetnames
            if missing_sheets:
                evidence.append({
                    "target_cell": f"{sheet_name}!{cell_ref}",
                    "status": "withheld",
                    "reason": (
                        f"Sheet reference(s) absent from target: "
                        f"{sorted(missing_sheets)}"
                    ),
                })
                continue

            changes.append((part_path, cell_ref, str(cached_value), normalised))
            evidence.append({
                "donor_workbook": str(donor_xls),
                "donor_sha256": donor_sha256,
                "donor_cell": f"{sheet_name}!{cell_ref}",
                "target_cell": f"{sheet_name}!{cell_ref}",
                "recovered_formula": "=" + normalised,
                "dependency_mapping": dep_map,
                "review_status": "engineering_review_required",
            })

    return changes, evidence


def bedach_footing_repairs(target, donor_xls, donor_sha256):
    """Recover cached-only footing formulas by similitude from donor workbook #071.

    Covers sheets: 'FOOTING DESIGN' and 'Footing STRESS DIAGRAM'.

    Delegates to :func:`_footing_repairs_for_sheets`.  See that function for
    full parameter and return documentation.

    Raises
    ------
    ValueError
        If the donor SHA-256 does not match, or if a required sheet ('FOOTING
        DESIGN' or 'Footing STRESS DIAGRAM') is absent from the target.
    """
    return _footing_repairs_for_sheets(
        target,
        donor_xls,
        donor_sha256,
        ("FOOTING DESIGN", "Footing STRESS DIAGRAM"),
    )


def bedach_abutment_footing_repairs(target, donor_xls, donor_sha256):
    """Recover cached-only formulas by similitude from donor workbook #071 for
    the five abutment and cantilever footing sheets.

    Covers sheets:
      * ``ABUTMENT FOOTING DESIGN``
      * ``Abut Footing STRESS DIAGRAM``
      * ``CAN-ABUTMENT FOOTING DESIGN``
      * ``Abut Footing STRESS DIAGRAM (2)``
      * ``CAN-RETURN FOOTING DESIGN``

    For every cell that the donor XLS carries as a BIFF formula record, check
    whether the corresponding cell in *target* has an OOXML formula element.  If
    it does, that cell is already live — skip it.  If the target cell holds only
    a plain numeric cache, recover the donor formula, normalise any single-cell
    range artefacts produced by the BIFF decompiler (``Sheet!R1:R1`` →
    ``Sheet!R1``), verify that all sheet references exist in the target, and
    emit a change entry and an evidence record.  Cells whose required sheet
    references are absent from the target are withheld.

    Parameters
    ----------
    target:
        Path to the BEDACH XLSX workbook to be patched.
    donor_xls:
        Path to the registered XLS donor workbook (#071).
    donor_sha256:
        Lower-case hex SHA-256 that *donor_xls* must match before any cell is
        read.

    Returns
    -------
    tuple[list, list]
        ``(changes, evidence)`` in the same format as ``plan_repairs``.

        *changes* entries: ``(part, cell_address, old_value, new_formula)``
        where *part* is the OOXML sheet part path and *new_formula* does not
        include the leading ``=``.

        *evidence* entries: dicts with ``donor_workbook``, ``donor_sha256``,
        ``donor_cell``, ``target_cell``, ``recovered_formula``,
        ``dependency_mapping``, and ``review_status``.  Withheld cells carry
        ``status = "withheld"`` and ``reason`` instead.

    Raises
    ------
    ValueError
        If the donor SHA-256 does not match, or if any of the five required
        sheets is absent from the target workbook.
    """
    _ABUTMENT_SHEETS = (
        "ABUTMENT FOOTING DESIGN",
        "Abut Footing STRESS DIAGRAM",
        "CAN-ABUTMENT FOOTING DESIGN",
        "Abut Footing STRESS DIAGRAM (2)",
        "CAN-RETURN FOOTING DESIGN",
    )
    return _footing_repairs_for_sheets(target, donor_xls, donor_sha256, _ABUTMENT_SHEETS)


def bedach_general_abstract_repairs(source, donor):
    """Rebind the submersible estimate charges to its own bridge subtotal."""
    links = {
        "G9": ("ROUND(Abstract!G113,0)", ("Abstract!G113",)),
        "G11": ("SUM(G9:G10)", ("G9", "G10")),
        "G13": ("ROUND(G11*0.01,0)", ("G11",)),
        "G17": ("ROUND(G11*0.015,0)", ("G11",)),
        "G19": ("SUM(G11:G17)", ("G11", "G13", "G15", "G17")),
        "G21": ("ROUND(G19*0.13,0)", ("G19",)),
        "G23": ("G19+G21", ("G19", "G21")),
    }
    book = load_source_workbook(source)
    reference = load_source_workbook(donor)
    try:
        sheet = book["General Abs. "]
        witness = reference[sheet.title]
        for row in range(9, 24):
            if any(sheet[f"{col}{row}"].value != witness[f"{col}{row}"].value for col in "BEF"):
                return [], []
        if any(sheet[f"G{row}"].value is not None for row in (10, 12, 14, 16)) or sheet["G15"].value != 0:
            return [], []
        subtotal = book["Abstract"]["G113"].value
        if type(subtotal) not in (int, float) or not isfinite(subtotal):
            return [], []
        amount = round(subtotal)
        qc, contingency = round(amount * .01), round(amount * .015)
        total = amount + qc + contingency
        prorata = round(total * .13)
        expected = dict(zip(links, (amount, amount, qc, contingency, total, prorata, total + prorata)))
        if any(witness[cell].value != "=" + formula or sheet[cell].value != expected[cell]
               for cell, (formula, _) in links.items()):
            return [], []
        with ZipFile(source) as package:
            part = dict(sheet_parts(package))[sheet.title]
        changes, evidence = [], []
        for cell, (formula, sources) in links.items():
            original = str(sheet[cell].value)
            changes.append((part, cell, original, formula))
            evidence.append({
                "sheet": sheet.title, "cell": cell, "original": original,
                "replayed_formula": "=" + formula, "donor_workbook": donor.name,
                "donor_cell": f"{sheet.title}!{cell}", "donor_formula": "=" + formula,
                "source_cells": [key if "!" in key else f"{sheet.title}!{key}" for key in sources],
                "source_values": {key: subtotal if "!" in key else sheet[key].value for key in sources},
                "dependency_map": {key: key for key in sources},
                "basis": "Matched BEDACH general abstract labels, archived charge rates and local baseline.",
                "status": "reconstructed_requires_engineering_review",
            })
        return changes, evidence
    finally:
        reference.close()
        book.close()
