"""Four-sheet project intake and effective-date rate selection."""

from datetime import date, datetime
from io import BytesIO
from math import isfinite
import re
from zipfile import BadZipFile, ZipFile

from bsr_rates import resolve_bsr_rate
from lxml.etree import XMLSyntaxError
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils.exceptions import InvalidFileException


PROJECT_FIELDS = (
    ("Project name", "name"),
    ("Bridge type", "bridge_type"),
    ("HFL (m RL)", "hfl_m"),
    ("Survey datum", "datum"),
    ("Abutment type", "abutment_type"),
    ("Deck width (m)", "deck_width_m"),
    ("Estimate date", "estimate_date"),
    ("Currency", "currency"),
    ("Alignment", "alignment"),
    ("Skew angle (degrees)", "skew_deg"),
    ("Deck level (m RL)", "deck_m"),
    ("Foundation basis", "foundation_basis"),
    ("Design standards basis", "standards_basis"),
    ("Loading basis", "loading_basis"),
    ("Span arrangement", "spans"),
)
TABLE_HEADERS = {
    "Cross-sections": ("Section ID", "Offset (m)", "Ground level (m RL)", "Survey reference"),
    "L-section": ("Profile ID", "Chainage (m)", "Level (m RL)", "Survey reference"),
    "Unit Rates": ("Item code", "Description", "Unit", "Unit rate", "Effective date", "Rate source"),
}
BRIDGE_TYPES = ("High-level", "Submersible")


def template_bytes():
    book = Workbook()
    project = book.active
    project.title = "Project"
    project.append(("Project field", "Value"))
    tips = ("", "Select the bridge type.", "Use the same datum for HFL and both surveys.",
            "Enter the survey benchmark or datum reference.", "Enter the proposed abutment type.",
            "Enter the overall deck width.",
            "Use YYYY-MM-DD. To revise a rate, append its item code with a later effective date.",
            "Enter a three-letter currency code if rates are supplied.", "Select Normal or Skew.",
            "Measure from square. Sign follows your documented alignment convention.",
            "Enter the trial deck RL if already established.", "Reference geotechnical and foundation information.",
            "Reference the applicable design standards and editions.", "Reference the adopted loads and combinations.",
            "Enter the proposed spans or a drawing reference if known.")
    for (field, _), tip in zip(PROJECT_FIELDS, tips):
        project.append((field, None, tip))
    project["C1"] = "Entry guidance"
    project["B8"].number_format = "yyyy-mm-dd"
    bridge_type = DataValidation(type="list", formula1='"High-level,Submersible"', showErrorMessage=True)
    project.add_data_validation(bridge_type)
    bridge_type.add("B3")
    alignment = DataValidation(type="list", formula1='"Normal,Skew"', showErrorMessage=True)
    project.add_data_validation(alignment)
    alignment.add("B10")
    for name, headers in TABLE_HEADERS.items():
        sheet = book.create_sheet(name)
        sheet.append(headers)
        if name == "Unit Rates":
            sheet.column_dimensions["E"].number_format = "yyyy-mm-dd"
    widths = ((23, 35, 65), (25, 17, 26, 37), (25, 18, 22, 37), (18, 39, 14, 17, 19, 38))
    for sheet, columns in zip(book, widths):
        sheet.freeze_panes = "B2" if sheet is project else "A2"
        sheet.sheet_view.showGridLines = sheet is not project
        sheet.row_dimensions[1].height = 25
        for cell, width in zip(sheet[1], columns):
            sheet.column_dimensions[cell.column_letter].width = width
            cell.fill = PatternFill("solid", fgColor="173449")
            cell.font = Font(color="FFFFFF", bold=True)
            cell.alignment = Alignment(vertical="center")
    for entry, guidance in project.iter_rows(min_row=2, min_col=2, max_col=3):
        entry.fill = PatternFill("solid", fgColor="E9F4F5")
        guidance.alignment = Alignment(wrap_text=True, vertical="center")
        project.row_dimensions[entry.row].height = 31
    buffer = BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def text_entry(value, reference):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{reference} requires text.")
    return value.strip()


def numeric_entry(value, reference):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError(f"{reference} requires a finite number.")
    return value


def date_entry(value, reference):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise ValueError(f"{reference} requires a calendar date in YYYY-MM-DD format.")


def sheet_rows(sheet, headers):
    for index, cells in enumerate(sheet.iter_rows(max_col=len(headers)), 1):
        if index > 10_001:
            raise ValueError(f"{sheet.title} exceeds 10,000 input rows.")
        if any(cell.data_type in {"f", "e"} for cell in cells):
            raise ValueError(f"{sheet.title} row {index} requires entered values.")
        values = tuple(cell.value for cell in cells)
        if index == 1 and values != headers:
            raise ValueError(f"{sheet.title} has unexpected column headers. Use the intake template.")
        if index > 1 and any(value is not None for value in values):
            yield index, values


def read_survey(sheet, headers):
    groups = {}
    for row, (group, distance, level, reference) in sheet_rows(sheet, headers):
        prefix = f"{sheet.title} row {row}"
        group = text_entry(group, prefix)
        distance = numeric_entry(distance, prefix)
        level = numeric_entry(level, prefix)
        points = groups.setdefault(group, [])
        if points and distance <= points[-1]["distance_m"]:
            raise ValueError(f"{prefix} requires increasing stations within {group}.")
        points.append({"distance_m": distance, "level_m": level,
                       "reference": "" if reference is None else text_entry(reference, prefix)})
    if any(len(points) < 2 for points in groups.values()):
        raise ValueError(f"{sheet.title} requires at least two points for each survey ID.")
    return groups


def read_rates(sheet, as_of, currency):
    history = []
    seen = set()
    units = {}
    for row, values in sheet_rows(sheet, TABLE_HEADERS[sheet.title]):
        prefix = f"Unit Rates row {row}"
        code, description, unit, amount, effective, source = values
        code = text_entry(code, prefix)
        unit = text_entry(unit, prefix)
        if effective is not None:
            if not as_of or not currency:
                raise ValueError("Enter an estimate date and currency on Project before supplying dated rates.")
            effective = date_entry(effective, prefix)
        amount = numeric_entry(amount, prefix)
        key = code.casefold()
        if amount < 0 or (key, effective) in seen or units.setdefault(key, unit) != unit:
            raise ValueError(f"{prefix} requires a nonnegative rate, a unique date per item and a consistent unit.")
        seen.add((key, effective))
        history.append({"item_code": code, "description": text_entry(description, prefix),
                        "unit": unit, "unit_rate": amount, "effective_date": effective,
                        "source": text_entry(source, prefix)})
    selected = {}
    dated = (record for record in history if record["effective_date"] is not None)
    for record in sorted(dated, key=lambda value: value["effective_date"]):
        if record["effective_date"] <= as_of:
            selected[record["item_code"].casefold()] = record
    return history, list(selected.values())


def read_intake(payload):
    try:
        with ZipFile(BytesIO(payload)) as package:
            if sum(item.file_size for item in package.infolist()) > 16 * 1024 * 1024:
                raise ValueError("The expanded intake workbook exceeds 16 MB.")
        book = load_workbook(BytesIO(payload), read_only=True, keep_links=False)
    except (BadZipFile, InvalidFileException, KeyError, OSError, XMLSyntaxError) as error:
        raise ValueError("Upload a valid RAJ-DESIGN intake XLSX file.") from error
    try:
        if "Project" not in book.sheetnames or set(book.sheetnames) - {"Project", *TABLE_HEADERS}:
            raise ValueError("Use the RAJ-DESIGN User Input workbook with its Project sheet.")
        rows = list(sheet_rows(book["Project"], ("Project field", "Value")))
        if tuple(record[0] for _, record in rows) != tuple(field for field, _ in PROJECT_FIELDS):
            raise ValueError("Project fields differ from the intake template.")
        values = dict(zip((key for _, key in PROJECT_FIELDS), (record[1] for _, record in rows)))
        for key in ("name", "bridge_type", "datum", "abutment_type"):
            values[key] = text_entry(values[key], key)
        if values["bridge_type"] not in BRIDGE_TYPES:
            raise ValueError("Choose High-level or Submersible on Project.")
        values["hfl_m"] = numeric_entry(values["hfl_m"], "HFL")
        values["deck_width_m"] = numeric_entry(values["deck_width_m"], "Deck width")
        if values["deck_width_m"] <= 0:
            raise ValueError("Deck width must be positive.")
        if values["estimate_date"] is not None:
            values["estimate_date"] = date_entry(values["estimate_date"], "Estimate date")
        if values["currency"] is not None:
            values["currency"] = text_entry(values["currency"], "Currency")
            if not re.fullmatch(r"[A-Z]{3}", values["currency"]):
                raise ValueError("Use an uppercase three-letter currency code.")
        if values["alignment"] not in (None, "Normal", "Skew"):
            raise ValueError("Choose Normal or Skew on Project.")
        if values["skew_deg"] is not None:
            angle = numeric_entry(values["skew_deg"], "Skew angle")
            if abs(angle) >= 90 or (values["alignment"] == "Normal" and angle != 0) or (
                    values["alignment"] == "Skew" and angle == 0):
                raise ValueError("Enter zero for normal alignment or a nonzero skew angle below 90 degrees.")
        if values["deck_m"] is not None:
            values["deck_m"] = numeric_entry(values["deck_m"], "Deck level")
        for key in ("foundation_basis", "standards_basis", "loading_basis", "spans"):
            if values[key] is not None:
                values[key] = text_entry(values[key], key)
        cross = read_survey(book["Cross-sections"], TABLE_HEADERS["Cross-sections"]) if "Cross-sections" in book else {}
        longitudinal = read_survey(book["L-section"], TABLE_HEADERS["L-section"]) if "L-section" in book else {}
        history, selected = (read_rates(book["Unit Rates"], values["estimate_date"], values["currency"])
                             if "Unit Rates" in book else ([], []))
        return {"schema_version": 1, "project": values, "cross_sections": cross,
                "longitudinal_profiles": longitudinal, "rate_history": history, "effective_rates": selected}
    except (XMLSyntaxError, OSError) as error:
        raise ValueError("The intake worksheet data is unreadable.") from error
    finally:
        book.close()


def review_questions(intake):
    project = intake["project"]
    prompts = {
        "alignment": "Is the bridge normal or skew?",
        "skew_deg": "What is the skew angle from square, including its sign convention?",
        "deck_m": "What is the trial deck level, or which hydraulic criteria should determine it?",
        "foundation_basis": "What geotechnical data and foundation basis apply?",
        "standards_basis": "Which design standards and editions govern this bridge?",
        "loading_basis": "What vehicle loading and combinations govern?",
        "spans": "What span arrangement should be checked?",
        "estimate_date": "Which estimate date should select the active rates?",
        "currency": "Which currency applies to the estimate?",
    }
    questions = [prompt for key, prompt in prompts.items() if project[key] is None
                 and (key != "skew_deg" or project["alignment"] == "Skew")]
    if not intake["effective_rates"]:
        questions.append("Which item rates and sources were effective on the estimate date?")
    if any(rate["effective_date"] is None for rate in intake["rate_history"]):
        questions.append("Which undated reference rates have an approved effective date for this estimate?")
    if not intake["cross_sections"]:
        questions.append("Can you provide the river cross-section survey on the project datum?")
    if not intake["longitudinal_profiles"]:
        questions.append("Can you provide the longitudinal survey on the project datum?")
    for key, prompt in (("cross_sections", "What survey references apply to the cross-sections?"),
                        ("longitudinal_profiles", "What survey references apply to the longitudinal profiles?")):
        if any(not point["reference"] for points in intake[key].values() for point in points):
            questions.append(prompt)
    return questions


def apply_intake_rates(payload, intake, *, diagnostics=None, resolved_rates=None):
    """Bind explicitly mapped rates; collect unavailable rates if a list is supplied."""
    project = intake["project"]
    if not isinstance(payload, dict) or payload.get("project") != project["name"] or (
            payload.get("currency") != project["currency"]):
        raise ValueError("The takeoff project name and currency must match the selected intake.")
    result = dict(payload)
    available = {row["item_code"].casefold(): row for row in intake["effective_rates"]}
    references = {}
    mapped = False
    for group, unit, field in (("volumes", "m3", "rate_per_m3"), ("bars", "kg", "rate_per_kg")):
        rows = []
        submitted = payload.get(group, [])
        if not isinstance(submitted, list):
            raise ValueError(f"{group} must be a list.")
        for original in submitted:
            if not isinstance(original, dict):
                raise ValueError(f"Each {group} line must be an object.")
            row = dict(original)
            if "rate_item" in row:
                mapped = True
                code = text_entry(row.pop("rate_item"), "Rate item")
                if row.get(field) is not None or row.get("rate_components") is not None:
                    raise ValueError(f"Choose the scheduled rate or a manual rate for {code}.")
                rate = (resolve_bsr_rate(code, project.get("estimate_date"), project["currency"])
                        if code.casefold().startswith("raj-bsr:") else available.get(code.casefold()))
                if rate and rate["unit"] == unit:
                    row[field] = rate["unit_rate"]
                    if resolved_rates is not None:
                        resolved_rates.append({**rate, "line": row.get("item", row.get("mark")), "group": group})
                    references[code.casefold()] = f"{rate['item_code']} ({rate['source']}, effective {rate['effective_date']})"
                else:
                    message = (f"Rate item {code} is unavailable for unit {unit} "
                               f"on {project.get('estimate_date') or 'an unspecified estimate date'}.")
                    if diagnostics is None:
                        raise ValueError(message)
                    diagnostics.append({"group": group, "line": row.get("item", row.get("mark")),
                                        "rate_item": code, "required_unit": unit,
                                        "estimate_date": project.get("estimate_date"), "reason": message})
            rows.append(row)
        result[group] = rows
    if not mapped:
        raise ValueError("Supply rate_item on at least one takeoff line to use the intake rates.")
    if references:
        source = f"Intake rate schedule as of {project['estimate_date']}. " + ". ".join(references.values())
        result["rate_basis"] = f"{result['rate_basis']}. {source}" if result.get("rate_basis") else source
    return result
