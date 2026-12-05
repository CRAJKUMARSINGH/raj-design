"""Verify generated sample artifacts and original file hashes."""

import hashlib
import csv
import json
import math
from pathlib import Path
from zipfile import ZipFile

import ezdxf
from openpyxl import load_workbook
from pypdf import PdfReader

from archive_drawings import ARCHIVE, SOM_DRAWINGS
from integration import BEDACH_SOURCES, ESTIMATE, ROOT, SIRVAL, SOM
from workbook import WORKBOOK_PART, compatible_print_metadata, sheet_parts


def verify_source_hashes():
    lines = [line for line in (ROOT / "SOURCE-SHA256.txt").read_text(encoding="utf-8").splitlines()
             if line.strip()]
    records = [line.split(maxsplit=1) for line in lines]
    assert len({relative for _, relative in records}) == len(records)
    for expected, relative in records:
        assert len(expected) == 64
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == expected, relative
    covered = {relative for _, relative in records}
    supplied = {
        path.relative_to(ROOT).as_posix()
        for folder, suffixes in (
            (ROOT / "sources", {".doc", ".pdf", ".xls", ".xlsx"}),
            (ROOT / "sources" / "legacy", {".pdf", ".txt", ".xls", ".xlsx"}),
        )
        for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in suffixes and not path.name.startswith("~$")
    }
    assert covered == supplied, sorted(supplied - covered)


def verify_code_junction_sources():
    folder = ROOT / "output" / "verified" / "code-junction"
    report = json.loads((folder / "source-check.json").read_text(encoding="utf-8"))
    assert report["status"] == "engineering_review_required"
    assert len(report["pair_comparisons"]) == 2
    for pair in report["pair_comparisons"]:
        assert pair["sheet_names_match"]
        assert pair["xls_nonempty_cells"] == pair["xlsx_nonempty_cells"] == pair["compared_cells"]
        assert pair["xls_formula_records"] == pair["xlsx_formula_cells"]
        assert pair["cached_value_differences"] == 0
    requisite = report["som_requisite_cells"]
    assert len(requisite["trough_references"]) == 20
    for cell in requisite["trough_cells"].values():
        assert cell["xls_formula_record"] is None
        assert cell["xlsx_data_type"] != "f"
    footing = requisite["footing_cells"]
    assert footing["FOOTING DESIGN!D13"]["xlsx_formula"] == 3.6
    assert footing["FOOTING DESIGN!D22"]["xlsx_formula"] == 0
    assert footing["FOOTING DESIGN!E23"]["xlsx_formula"] == "=D13*D22"
    assert footing["FOOTING DESIGN!E23"]["xls_formula_record"]["formula"] == "D13*D22"
    assert footing["STRESS DIAGRAM!D18"]["xlsx_formula"] == "='FOOTING DESIGN'!D13"
    assert footing["STRESS DIAGRAM!B21"]["xlsx_formula"] == "='FOOTING DESIGN'!E23"
    assert footing["STRESS DIAGRAM!D18"]["xls_formula_record"]["formula"] == "'FOOTING DESIGN'!D13:D13"
    assert footing["STRESS DIAGRAM!B21"]["xls_formula_record"]["formula"] == "'FOOTING DESIGN'!E23:E23"
    ayad = report["ayad_link_check"]
    assert ayad["supplied_filename"] == "design of Pier Footing JAKHAM 060905.xls"
    assert not ayad["identity_matches_requested_filename"]
    assert len(ayad["supplied_internal_jakham_titles"]) == 2
    assert not ayad["supplied_internal_ayad_titles"]
    assert len(ayad["companion_jakham_titles"]) == 3
    assert len(ayad["external_link_targets"]) == 2
    assert all(target.casefold().endswith("design of pier footing ayad bridge.xls")
               for target in ayad["external_link_targets"])
    assert ayad["external_link_cached_values"] == {"STRESS DIAGRAM!D18": 3.6, "STRESS DIAGRAM!B21": 0}
    candidate = ayad["candidate_requisite_cells"]
    assert candidate["FOOTING DESIGN!D13"]["value"] == 3.6
    assert candidate["FOOTING DESIGN!D22"]["value"] == .1
    assert math.isclose(candidate["FOOTING DESIGN!E23"]["value"], .36)
    assert math.isclose(candidate["STRESS DIAGRAM!B21"]["value"], .36)
    assert ayad["som_cache_matches"] == {"STRESS DIAGRAM!D18": True, "STRESS DIAGRAM!B21": False}
    comparison = ayad["comparison_to_som_footing"]
    assert comparison["sheet_names_match"]
    assert comparison["compared_cells"] == 213
    assert comparison["cached_value_differences"] == 44
    assert comparison["left_formula_records"] == 50
    assert comparison["right_formula_records"] == 49
    assert comparison["common_formula_positions"] == 49
    assert comparison["formula_positions_only_left"] == ["FOOTING DESIGN!E76"]
    assert not comparison["formula_positions_only_right"]
    assert not ayad["accepted_for_som_repairs"]
    linked = report["linked_ayad_original_check"]
    assert linked["identity_matches_requested_filename"]
    assert linked["external_link_cached_values"] == {"STRESS DIAGRAM!D18": 3.6, "STRESS DIAGRAM!B21": 0}
    linked_cells = linked["candidate_requisite_cells"]
    assert linked_cells["FOOTING DESIGN!D13"]["value"] == 4.2
    assert linked_cells["FOOTING DESIGN!D22"]["value"] == 0
    assert linked_cells["STRESS DIAGRAM!D18"]["value"] == 4.2
    assert linked_cells["STRESS DIAGRAM!B21"]["value"] == 0
    assert linked["som_cache_matches"] == {"STRESS DIAGRAM!D18": False, "STRESS DIAGRAM!B21": True}
    assert linked["comparison_to_som_footing"]["cached_value_differences"] == 46
    assert not linked["accepted_for_som_repairs"]
    assert len(report["legacy_files"]) == 7
    for source in report["legacy_files"]:
        path = ROOT / "sources" / "legacy" / source["name"]
        assert path.read_bytes()[:8] == bytes.fromhex("d0cf11e0a1b11ae1")
    assert {item["name"] for item in report["legacy_files"] if item["has_vba"]} == {
        "AQUEDUCT ACROSS SOM RIVER 181205.xls", "PIER HFL.xls"
    }
    pdfs = {item["name"]: item for item in report["pdfs"]}
    assert pdfs["COMPLETE DESIGN.pdf"]["pages"] == 75
    assert pdfs["Deck Slab Drawings.pdf"]["pages"] == 5
    assert pdfs["Deck Slab Drawings.pdf"]["text_pages"] == 0
    assert set(pdfs) == {"COMPLETE DESIGN.pdf", "Deck Slab Drawings.pdf",
                         *(drawing.filename for drawing in SOM_DRAWINGS)}
    for drawing in SOM_DRAWINGS:
        assert pdfs[drawing.filename]["pages"] == 1
    bars = report["bar_schedule_review"]
    assert bars["length_allowance_factor"] == 1.25
    assert len(bars["sheets"]) == 3
    for sheet in bars["sheets"]:
        assert sheet["numeric_lines"] == sheet["length_arithmetic_matches"]
        assert sheet["numeric_lines"] == sheet["weight_arithmetic_matches"]
        assert sheet["total_matches"]
    estimate = report["estimate_review"]
    assert all(item["matches"] for item in estimate["general_abstract_checks"])
    assert estimate["abstract_amount_matches"] == 58
    assert estimate["abstract_amount_differences"] == 0
    assert math.isclose(estimate["general_abstract"]["grand_total_inr"], 81439678.17906527)
    assert len(list((folder / "deck-pages").glob("*.png"))) == 5
    assert len(list((folder / "complete-pages").glob("*.png"))) == 4


def verify_bridge_archive_sources():
    folder = ROOT / "output" / "verified" / "bridge-archive"
    report = json.loads((folder / "source-check.json").read_text(encoding="utf-8"))
    assert report["status"] == "engineering_review_required"
    assert report["archive_read_only"]
    assert not report["runtime_source_selection_changed"]
    assert report["inventory"]["workbook_count"] == 236
    assert report["inventory"]["by_suffix"] == {".xls": 213, ".xlsx": 23}
    assert report["exact_filename_occurrences"]["design of pier footing ayad bridge.xls"] == 1
    assert report["exact_filename_occurrences"]["submersible bridge across ayad river.xls"] == 0
    som = report["original_som_comparison"]
    assert som["sheet_names_match"] and som["xls_sheets"] == som["xlsx_sheets"] == 26
    assert som["xls_formula_records"] == som["xlsx_raw_formula_nodes"] == 2295
    assert som["raw_formula_positions_match"]
    assert not som["raw_formula_positions_only_xls"] and not som["raw_formula_positions_only_xlsx"]
    assert som["cached_value_differences"] == 5
    assert len(som["merged_cache_differences"]) == 4
    assert som["substantive_cached_value_differences"] == [{
        "sheet": "LLOAD", "cell": "Q195", "xls": None, "xlsx": "'LLPIER(2)'!P92"
    }]
    assert not som["q195_formula_references"]
    assert som["conversion_differences_explained"]
    assert som["archive_xlsx_hash_matches"] == [
        "KHERWARA BRIDGE/Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xlsx"
    ]
    targets = [item.get("target_normalized") for item in som["external_links"]["links"]]
    assert any(target and "SISARAMA BRIDGE" in target.upper() for target in targets)
    assert "design of Pier Footing ayad bridge.xls" in targets
    ayad = report["ayad_footing"]
    assert ayad["sha256"] == "4e0ffbff01d84d717096190711f16924d543e0488d9eb4cf12ce83bf4f362b66"
    assert ayad["sheet_names"] == ["FOOTING DESIGN", "STRESS DIAGRAM"]
    assert ayad["fresh_chain_matches_cache"]
    cells = ayad["requisite_cells"]
    assert cells["FOOTING DESIGN!D13"]["value"] == 4.2
    assert cells["FOOTING DESIGN!D22"]["value"] == 0
    assert cells["STRESS DIAGRAM!D18"]["value"] == 4.2
    assert cells["STRESS DIAGRAM!B21"]["value"] == 0
    assert ayad["som_cache_comparison"]["STRESS DIAGRAM!D18"]["matches"] is False
    assert ayad["som_cache_comparison"]["STRESS DIAGRAM!B21"]["matches"] is True
    assert not ayad["accepted_for_som_repairs"]
    ayad_links = [item.get("target_normalized") for item in ayad["external_links"]["links"]]
    assert "SUBMERSIBLE BRIDGE ACROSS AYAD RIVER.xls" in ayad_links
    conversion = report["ayad_conversion_comparison"]
    assert conversion["conversion_verified"]
    assert conversion["compared_nonempty_cells"] == 215
    assert conversion["xls_formula_records"] == conversion["xlsx_formula_cells"] == 54
    assert conversion["cached_value_differences"] == 0
    scan = report["precedent_scan"]
    assert scan["workbook_count"] == 236
    assert scan["scanned_count"] == 234 and scan["unreadable_count"] == 2
    assert not scan["all_workbooks_readable"]
    assert any("encrypted" in item["error"].lower() for item in scan["scan_errors"])
    assert any("invalid xml" in item["error"].lower() for item in scan["scan_errors"])
    assert scan["candidate_count"] == 0 and not scan["exact_four_cell_match_found"]
    high_level = next(item for item in report["selected_workbooks"]
                      if item["path"].endswith("HIGH LEVEL BRIDGE ACROSS AYAD RIVER.xls"))
    values = high_level["precedent_values"]["values"]
    assert not math.isclose(values["D280"], 12100.837536)
    assert not math.isclose(values["J282"], 3522.2239557599432)
    assert values["J283"] is None
    assert high_level["precedent_values"]["row_283_context"]["K283"] == "Stress Diagram"
    assert not math.isclose(values["D296"], 258.56357441323684)
    assert high_level["precedent_values"]["row_278_context"]["E278"] == "kN/m2"
    assert high_level["precedent_values"]["row_281_context"]["E281"] == "kN/m2"
    matches = {}
    for item in report["local_archive_matches"]:
        local_file = item["local_file"]
        if local_file.startswith("CODE-JUNCTION/"):
            local_file = "sources/legacy/" + local_file.removeprefix("CODE-JUNCTION/")
        matches[local_file] = item
    for local in (
        "sources/legacy/AQUEDUCT ACROSS SOM RIVER 181205.xls",
        "sources/legacy/BAR SCHEDULE SOM AQUEDUCT.xls",
        "sources/legacy/design of Pier Footing ayad bridge.xls",
        "sources/legacy/design of Pier Footing JAKHAM 060905.xls",
        "sources/legacy/design of Pier Footing SOM 060905.xls",
        "sources/legacy/Estimate Som Aqueduct 181205.xls",
        "sources/legacy/PIER HFL.xls",
        "sources/legacy/plus Stability Analysis HIGH LEVEL BRIDGE - BEDACH.xlsx",
        "sources/legacy/plus Stability Analysis SUBMERSIBLE BRIDGE - BEDACH.xlsx",
        *(f"sources/legacy/{drawing.filename}" for drawing in SOM_DRAWINGS),
    ):
        assert matches[local]["exact_archive_match"], local
    effects = report["som_footing_width_effect"]
    assert math.isclose(effects["FOOTING DESIGN"]["archived_E56"], 123.47838787194249)
    assert math.isclose(effects["FOOTING DESIGN"]["width_scenarios"]["3.6"],
                        effects["FOOTING DESIGN"]["archived_E56"])
    assert effects["FOOTING DESIGN"]["width_scenarios"]["4.2"] > effects["FOOTING DESIGN"]["archived_E56"]
    assert math.isclose(effects["ABUTMENT FOOTING DESIGN"]["archived_E56"], 157.48125555555555)


def verify_workbook(source, revised):
    with ZipFile(source) as original, ZipFile(revised) as result:
        assert result.testzip() is None
        assert set(original.namelist()) == set(result.namelist())
        sheets = {part for _, part in sheet_parts(original)}
        for member in set(original.namelist()) - sheets:
            expected = original.read(member)
            if member == WORKBOOK_PART:
                expected, _ = compatible_print_metadata(expected)
            assert expected == result.read(member), member
    return load_workbook(revised, data_only=True)


def verify_pdf(path, pages, expected, *, shear_review=()):
    doc = PdfReader(path)
    assert len(doc.pages) == pages
    assert all(841 < p.mediabox.width < 843 and 594 < p.mediabox.height < 596 for p in doc.pages)
    text = "\n".join(p.extract_text() for p in doc.pages)
    paragraphs = " ".join(text.split())
    for value in expected:
        assert " ".join(value.split()) in paragraphs, value
    assert "NOT FOR CONSTRUCTION" in paragraphs
    for item in shear_review:
        assert item["comparison"] in paragraphs, item


def verify_unresolved(folder, result):
    with (folder / "unresolved.csv").open(encoding="utf-8-sig", newline="") as stream:
        row_count = sum(1 for _ in csv.DictReader(stream))
    assert row_count == result["comparison"].get("UNRESOLVED", 0)
    assert row_count == sum(result["unresolved_categories"].values())
    priority = folder / "dependency-priority.csv"
    if priority.exists():
        with priority.open(encoding="utf-8-sig", newline="") as stream:
            counts = [int(row["affected_formula_count"]) for row in csv.DictReader(stream)]
        assert counts == sorted(counts, reverse=True)
        assert all(0 < count <= row_count for count in counts)


def verify_som_source_recovery(result, book):
    assert result["engineering_decisions"]["review_status"] == "engineering_review_required"
    structural = result["structural_comparison"]
    for key in ("ll_abstract_k2_kn", "class_a_i28_t", "hoop_d87_required_mm2", "hoop_d88_provided_mm2"):
        assert structural[key]["matches_workbook"], structural[key]
    steel = structural["pier_steel_check"]
    assert steel["status"] == "arithmetic_comparison"
    assert set(steel["comparisons"]) == {"D45", "D49", "D50"}
    assert all(item["matches"] for item in steel["comparisons"].values())
    width_review = result["shear_width_review"]
    assert width_review["status"] == "engineering_review_required"
    assert len(width_review["sections"]) == 2
    for section in width_review["sections"]:
        assert sorted(row["width_m"] for row in section["scenarios"]) == [3.6, 3.8, 4.2]
        assert len(section["baseline_comparison"]) == 6
        assert all(row["matches"] for row in section["baseline_comparison"].values())
    ayad = result["ayad_footing_comparison"]
    assert ayad["named_source_values"] == {"D18": 4.2, "B21": 0}
    assert ayad["som_reconstruction_values"] == {"D18": 3.6, "B21": 0}
    assert math.isclose(ayad["differences"]["D18"], .6)
    assert ayad["status"] == "source_conflict_requires_engineering_review"
    assert len(result["reconstructed_formula_cells"]) == 42
    evidence = result["reconstruction_evidence"]
    assert len(evidence) == 42
    assert all(item["status"] == "reconstructed_requires_engineering_review" for item in evidence)
    records = {(item["sheet"], item["cell"]): item for item in evidence}
    assert sum(item["source_workbook"] == "AQUEDUCT ACROSS SOM RIVER 181205.xlsx"
               for item in evidence) == 40
    assert sum(item["source_workbook"] == "design of Pier Footing SOM 060905.xlsx"
               for item in evidence) == 2
    for sheet in ("STEEL IN FLARED  PIER BASE ", "STEEL IN PIER"):
        assert records[sheet, "F17"]["source_values"] == {"F22": 415}
        assert records[sheet, "F24"]["source_values"] == {"E34": 3.6}
    for sheet_name in ("FOOTING DESIGN", "ABUTMENT FOOTING DESIGN"):
        sheet = book[sheet_name]
        actual = sheet["E56"].value
        expected = sheet["E55"].value / 3.6 * (3.6 - sheet["E54"].value)
        assert type(actual) in (int, float) and math.isfinite(actual)
        assert math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)
        assert records[sheet_name, "E56"]["source_values"] == {"D18": 3.6, "B21": 0}
        assert "Named Ayad source D18 = 4.20 m" in records[sheet_name, "E56"]["basis"]
    assert len(result["shear_review"]) == 6
    assert all(item["comparison"] != "Shear comparison withheld" for item in result["shear_review"])


def verify_som_archive(path, audit):
    report = PdfReader(path)
    assert len(report.pages) == audit["report_pages"]
    reference = PdfReader(ROOT / "sources" / "Untitled.pdf")
    assert len(audit["archive_drawings"]) == len(SOM_DRAWINGS)
    assert set(report.attachments) == {drawing.filename for drawing in SOM_DRAWINGS}
    bookmarks = {entry.title: report.get_destination_page_number(entry)
                 for entry in report.outline if not isinstance(entry, list)}
    last = 0
    for drawing in SOM_DRAWINGS:
        assert any(entry["filename"] == drawing.filename and entry["section"] == drawing.section
                   for entry in audit["archive_drawings"])
        assert report.attachments[drawing.filename] == [(ARCHIVE / drawing.filename).read_bytes()]
        index = bookmarks[drawing.title]
        assert index > last
        text = " ".join(report.pages[index].extract_text().split())
        assert drawing.filename in text and drawing.notes[0] in text
        if drawing.section == 11:
            inputs = audit["drawing_geometry"]["inputs"]
            assert f"Active worksheet levels | HFL {inputs['hfl']:.3f} m" in text
        if drawing.reference_page:
            source = PdfReader(ARCHIVE / drawing.filename).pages[0]
            compiled = reference.pages[drawing.reference_page - 1]
            assert source.get_contents().get_data() == compiled.get_contents().get_data()
            assert source.extract_text() == compiled.extract_text()
            annotation = {43: "Bridge Center Level", 53: "Old Pipe Culverts 14 Row 600 mm"}
            assert annotation[drawing.reference_page] in text
            entry = next(item for item in audit["archive_drawings"] if item["filename"] == drawing.filename)
            assert entry["compiled_reference_page"] == drawing.reference_page
        assert "NOT FOR CONSTRUCTION" in text
        last = index
    assert any(annotation.get_object().get("/Dest", [None])[0] == report.pages[
        bookmarks["Archived pier section and foundation plan"]
    ].indirect_reference for annotation in report.pages[0]["/Annots"])


def verify_som_report_crosswalk(audit):
    coverage = audit["worksheet_page_coverage"]
    crosswalk = audit["reference_crosswalk"]
    assert coverage["status"] == "coverage_verified"
    assert coverage["pdf_pages"] == audit["report_pages"]
    assert len(coverage["worksheets"]) == 25 and not coverage["missing_worksheets"]
    assert not coverage["non_landscape_a4_pages"]
    assert crosswalk["reference_pages"] == 76 and not crosswalk["unmapped_pages"]
    assert [entry["physical_page"] for entry in crosswalk["pages"]] == list(range(1, 77))
    assert {entry["section"] for entry in audit["annexures"]} == set(range(1, 19))
    assert any(entry["section"] == 10 and entry["status"] == "missing"
               for entry in audit["annexures"])
    assert audit["status"] == "engineering_review_required"


def verify_legacy_drawings(folder, result, spans, span_cc, hfl):
    geometry = result["drawing_geometry"]
    assert geometry["inputs"]["n"] == spans
    assert math.isclose(geometry["inputs"]["span"], span_cc)
    plan = ezdxf.readfile(folder / "plan.dxf")
    elevation = ezdxf.readfile(folder / "elevation.dxf")
    assert plan.units == elevation.units == ezdxf.units.M
    assert len(plan.modelspace().query("LINE")) == spans + 3
    mark, = elevation.modelspace().query('LINE[layer=="HFL"]')
    assert math.isclose(mark.dxf.start.y, hfl)
    assert math.isclose(mark.dxf.end.x, spans * span_cc)
    assert all((folder / f"{view}.svg").is_file() for view in ("plan", "elevation"))


def verify(output):
    verify_source_hashes()
    verify_code_junction_sources()
    verify_bridge_archive_sources()
    som_cases = {
        "som": (100.60, 899.9299344694023, 5.82, 20, 1.5, 91.97),
        "som-hfl": (101.00, 1105.1247811048604, 6.67, 20, 1.5, 91.97),
        "som-foundation": (100.60, 899.9299344694023, 5.82, 25, 1.7, 91.77),
    }
    for case, (hfl, discharge, scour, sbc, embedment, footing) in som_cases.items():
        folder = output / case
        result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
        verify_unresolved(folder, result)
        verify_legacy_drawings(folder, result, 12, 8.8, hfl)
        book = verify_workbook(SOM, folder / "recalculated.xlsx")
        assert book["HYDRAULICS"]["F4"].value == hfl
        assert math.isclose(book["HYDRAULICS"]["C35"].value, discharge)
        assert book["afflux calculation"]["B33"].value == scour
        if case == "som":
            assert book["Deck Anchorage"]["H10"].value == 242.88
            assert book["Pier Cap"]["G22"].value == 75.4
        pier = book["STABILITY CHECK FOR PIER"]
        assert pier["E17"].value == sbc and pier["E19"].value == embedment
        assert math.isclose(pier["E20"].value, footing)
        assert book["STABILITY CHECK ABUTMENT"]["E138"].value == sbc * 10
        verify_som_source_recovery(result, book)
        verify_som_archive(folder / "design-report.pdf", result)
        verify_som_report_crosswalk(result)
        assert "should be provided" in book["FOOTING DESIGN"]["D65"].value
        assert all(math.isclose(x["named"], x["workbook"], rel_tol=1e-9)
                   for x in result["hydraulic_comparison"].values())
        assert all(math.isclose(x["named"], x["workbook"], rel_tol=1e-9)
                   for x in result["afflux_comparison"].values())
        for cap in result["cap_flexure_comparison"].values():
            assert all(math.isclose(x["named"], x["workbook"], rel_tol=1e-9)
                       for x in cap["comparisons"].values())
        for item in result["anchorage_review"]["comparisons"].values():
            assert math.isclose(item["named"], item["workbook"], rel_tol=1e-9)
        assert result["anchorage_review"]["status"] == "engineering_review_required"
        bearing = result["bearing_review"]
        assert len(bearing) == 11
        assert all(item["active_sbc_kpa"] == 10 * sbc for item in bearing)
        for cell in ("D225", "D279"):
            screen = next(item for item in bearing if item["workbook_max_cell"] == cell)
            assert math.isclose(screen["peak_difference_kpa"], 12, abs_tol=1e-8)
        verify_pdf(folder / "design-report.pdf", result["report_pages"],
                   [f"{hfl:.3f} m", f"{scour:.3f} m", "Archived standard slab drawing",
                    "Bed Slope", "River longitudinal section", "UNRESOLVED",
                    "Current SOM foundation bearing screen", f"{10 * sbc:.2f}",
                    "Schematic plan and elevation", "12 spans at 8.8 m c/c",
                    "Formula reconstruction evidence", "Supplied TROUGH literal",
                    "Footing shear arithmetic | Source width comparison"],
                   shear_review=result["shear_review"])
        print(f"{case}: {result['report_pages']} PDF pages, {result['comparison']}")

    folder = output / "sirval"
    result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
    verify_unresolved(folder, result)
    verify_legacy_drawings(folder, result, 8, 11.2, 87.75)
    assert result["drawing_geometry"]["design_notes_span_cc_m"] == 10.8
    book = verify_workbook(SIRVAL, folder / "recalculated.xlsx")
    assert book["Deck Anchorage"]["A2"].value == book["STABILITY CHECK FOR PIER"]["A2"].value
    assert math.isclose(book["Deck Anchorage"]["D7"].value, .14)
    assert math.isclose(book["Deck Anchorage"]["E20"].value, 3836.72 / 284.8213222145056)
    assert sum(item["sheet"] == "Deck Anchorage" for item in result["reconstruction_evidence"]) == 6
    assert len(result["pier_water_current"]) == 6
    assert all(item["status"] == "reconstructed_requires_engineering_review"
               for item in result["reconstruction_evidence"])
    assert all(item["donor_workbook"] == SOM.name and item["dependency_map"]
               for item in result["reconstruction_evidence"])
    assert book["Deck Anchorage"]["A2"].value == book["STABILITY CHECK FOR PIER"]["A2"].value
    assert result["anchorage_heading_binding"]["local_formula"] == "='STABILITY CHECK FOR PIER'!A2"
    verify_workbook(ESTIMATE, folder / "estimate.xlsx")
    verify_pdf(folder / "design-report.pdf", result["report_pages"],
               ["SIRVAL design provenance", "11.2 m c/c", "10.80 m c/c", "Archived estimate and rates",
                "Schematic plan and elevation", "8 spans at 11.2 m c/c", "Check withheld",
                "Formula reconstruction evidence", "reconstructed inputs require engineering review"],
               shear_review=result["shear_review"])
    print(f"sirval: {result['report_pages']} PDF pages, {result['comparison']}, "
          f"estimate {result['estimate']['comparison']}")
    folder = output / "som-hydraulic-inputs"
    result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
    verify_unresolved(folder, result)
    book = verify_workbook(SOM, folder / "recalculated.xlsx")
    assert book["HYDRAULICS"]["C32"].value == .036
    verify_som_source_recovery(result, book)
    assert book["afflux calculation"]["G27"].value == 1.7
    assert math.isclose(book["HYDRAULICS"]["C35"].value, 899.9299344694023 * .033 / .036)
    assert book["afflux calculation"]["B33"].value < 5.82
    for key in ("hydraulic_comparison", "afflux_comparison"):
        assert all(math.isclose(item["named"], item["workbook"], rel_tol=1e-9)
                   for item in result[key].values())
    verify_pdf(folder / "design-report.pdf", result["report_pages"], ["0.036", "1.700"],
               shear_review=result["shear_review"])
    verify_som_archive(folder / "design-report.pdf", result)
    verify_som_report_crosswalk(result)
    for case, source in BEDACH_SOURCES.items():
        folder = output / case
        result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
        verify_unresolved(folder, result)
        book = verify_workbook(source, folder / "recalculated.xlsx")
        estimate = result["estimate_review"]
        assert estimate["abstract_matches"]
        assert book["Deck Anchorage"]["A2"].value == book["STABILITY CHECK FOR PIER"]["A2"].value
        assert result["anchorage_heading_binding"]["local_formula"] == "='STABILITY CHECK FOR PIER'!A2"
        assert estimate["line_status"]["UNRESOLVED"] == 0
        assert estimate["general_abstract_grand_total_inr"] == estimate["general_abstract_grand_total_recomputed_inr"]
        assert result["measurement_review"]["status"]["MATCH"] > 0
        assert (folder / "measurements.csv").is_file()
        assert book["Tech Report"]["D3"].value.startswith("DESIGN OF")
        assert math.isclose(book["Deck Anchorage"]["D7"].value, .09)
        velocity_cell = "B91" if case == "bedach-high" else "B92"
        assert book["Deck Anchorage"]["E20"].value == book["afflux calculation"][velocity_cell].value
        assert all(item["status"] == "reconstructed_requires_engineering_review"
                   for item in result["reconstruction_evidence"])
        assert result["abutment_review"][-1]["status"] == "Resultant at or beyond footing edge"
        assert result["abutment_review"][-1]["uniaxial_contact"]["q_max_kpa"] is None
        drag_repairs = [item for item in result["reconstruction_evidence"]
                        if item["sheet"] == "STABILITY CHECK FOR PIER"]
        assert drag_repairs and len(result["pier_water_current"]) == 6
        if case == "bedach-high":
            assert len(result["reconstructed_formula_cells"]) == 51 + len(drag_repairs)
            assert len(result["reconstruction_evidence"]) == 51 + len(drag_repairs)
            tracked = next(row for row in result["sheet_calculation_coverage"]
                           if row["sheet"] == "Pier Cap LL tracked vehicle")
            assert tracked["fresh_input_linked_formulas"] == 6
            stress = book["Abut Footing STRESS DIAGRAM (2)"]
            assert stress["B8"].value == stress["F8"].value == 1
            assert math.isclose(stress["D18"].value, 6.45)
            assert result["replayed_array"]["destination"] == "Tech Report!D3:K3"
            assert load_workbook(folder / "recalculated.xlsx")["Tech Report"].array_formulae == {"D3": "D3:K3"}
            spans = 18
        else:
            assert len(result["reconstructed_formula_cells"]) == 108 + len(drag_repairs)
            assert len(result["reconstruction_evidence"]) == 48 + len(drag_repairs)
            assert len(result["invalid_print_names_removed"]) == 11
            assert load_workbook(folder / "recalculated.xlsx")["Deck Anchorage"]["D7"].data_type == "f"
            return_shear = next(item for item in result["shear_review"]
                                if item["sheet"] == "CAN-RETURN FOOTING DESIGN")
            assert return_shear["comparison"] == "Shear sign requires review"
            spans = 12
        abstract = next(row for row in result["sheet_calculation_coverage"] if row["sheet"] == "Abstract")
        assert abstract["fresh_input_linked_formulas"] == (36 if case == "bedach-high" else 35)
        verify_pdf(folder / "design-report.pdf", result["report_pages"],
                   ["Cantilever abutments and return walls", "Estimate reconciliation",
                    "Archived foundation evidence", "Bridge measurements", "Model peak", "Withheld",
                    "Check withheld", "Formula reconstruction evidence",
                    "reconstructed inputs require engineering review"], shear_review=result["shear_review"])
        cover = PdfReader(folder / "design-report.pdf").pages[0].extract_text()
        assert f"Spans in preamble\n{spans}\n" in cover
        print(f"{case}: {result['report_pages']} PDF pages, {result['comparison']}, "
              f"estimate {estimate['line_status']}")
    demo = output / "takeoff-demo"
    summary = json.loads((demo / "takeoff-summary.json").read_text(encoding="utf-8"))
    assert summary["Total"] == "1044.00" and summary["Unpriced lines"] == 0
    assert (demo / "boq.csv").is_file() and (demo / "bar-schedule.csv").is_file()


if __name__ == "__main__":
    verify(ROOT / "output" / "verified")
