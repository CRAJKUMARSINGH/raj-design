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

from integration import BEDACH_SOURCES, ESTIMATE, ROOT, SIRVAL, SOM
from workbook import WORKBOOK_PART, compatible_print_metadata, sheet_parts


def verify_source_hashes():
    for line in (ROOT / "SOURCE-SHA256.txt").read_text(encoding="utf-8").splitlines():
        expected, relative = line.split(maxsplit=1)
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == expected, relative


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


def verify_pdf(path, pages, expected):
    doc = PdfReader(path)
    assert len(doc.pages) == pages
    assert all(841 < p.mediabox.width < 843 and 594 < p.mediabox.height < 596 for p in doc.pages)
    text = "\n".join(p.extract_text() for p in doc.pages)
    for value in expected:
        assert value in text, value
    assert "NOT FOR CONSTRUCTION" in text


def verify_unresolved(folder, result):
    with (folder / "unresolved.csv").open(encoding="utf-8-sig", newline="") as stream:
        row_count = sum(1 for _ in csv.DictReader(stream))
    assert row_count == result["comparison"].get("UNRESOLVED", 0)
    assert row_count == sum(result["unresolved_categories"].values())
    with (folder / "dependency-priority.csv").open(encoding="utf-8-sig", newline="") as stream:
        counts = [int(row["affected_formula_count"]) for row in csv.DictReader(stream)]
    assert counts == sorted(counts, reverse=True)
    assert all(0 < count <= row_count for count in counts)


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
        assert book["ABUTMENT FOOTING DESIGN"]["E56"].value == "#N/A"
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
                    "Schematic plan and elevation", "12 spans at 8.8 m c/c"])
        print(f"{case}: {result['report_pages']} PDF pages, {result['comparison']}")

    folder = output / "sirval"
    result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
    verify_unresolved(folder, result)
    verify_legacy_drawings(folder, result, 8, 11.2, 87.75)
    assert result["drawing_geometry"]["design_notes_span_cc_m"] == 10.8
    book = verify_workbook(SIRVAL, folder / "recalculated.xlsx")
    assert book["Deck Anchorage"]["A2"].value == book["STABILITY CHECK FOR PIER"]["A2"].value
    assert book["Deck Anchorage"]["D7"].value == "#N/A"
    verify_workbook(ESTIMATE, folder / "estimate.xlsx")
    verify_pdf(folder / "design-report.pdf", result["report_pages"],
               ["SIRVAL design provenance", "11.2 m c/c", "10.80 m c/c", "Archived estimate and rates",
                "Schematic plan and elevation", "8 spans at 11.2 m c/c", "Check withheld"])
    print(f"sirval: {result['report_pages']} PDF pages, {result['comparison']}, "
          f"estimate {result['estimate']['comparison']}")
    folder = output / "som-hydraulic-inputs"
    result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
    verify_unresolved(folder, result)
    book = verify_workbook(SOM, folder / "recalculated.xlsx")
    assert book["HYDRAULICS"]["C32"].value == .036
    assert book["afflux calculation"]["G27"].value == 1.7
    assert math.isclose(book["HYDRAULICS"]["C35"].value, 899.9299344694023 * .033 / .036)
    assert book["afflux calculation"]["B33"].value < 5.82
    for key in ("hydraulic_comparison", "afflux_comparison"):
        assert all(math.isclose(item["named"], item["workbook"], rel_tol=1e-9)
                   for item in result[key].values())
    verify_pdf(folder / "design-report.pdf", result["report_pages"], ["0.036", "1.700"])
    for case, source in BEDACH_SOURCES.items():
        folder = output / case
        result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
        verify_unresolved(folder, result)
        book = verify_workbook(source, folder / "recalculated.xlsx")
        estimate = result["estimate_review"]
        assert estimate["abstract_matches"]
        assert estimate["line_status"]["UNRESOLVED"] == 0
        assert estimate["general_abstract_grand_total_inr"] == estimate["general_abstract_grand_total_recomputed_inr"]
        assert result["measurement_review"]["status"]["MATCH"] > 0
        assert (folder / "measurements.csv").is_file()
        assert book["Tech Report"]["D3"].value.startswith("DESIGN OF")
        assert result["abutment_review"][-1]["status"] == "Resultant at or beyond footing edge"
        assert result["abutment_review"][-1]["uniaxial_contact"]["q_max_kpa"] is None
        if case == "bedach-high":
            assert book["Deck Anchorage"]["A2"].value == book["STABILITY CHECK FOR PIER"]["A2"].value
            assert book["Deck Anchorage"]["D7"].value == "#N/A"
            assert result["replayed_array"]["destination"] == "Tech Report!D3:K3"
            assert load_workbook(folder / "recalculated.xlsx")["Tech Report"].array_formulae == {"D3": "D3:K3"}
            spans = 18
        else:
            assert len(result["reconstructed_formula_cells"]) == 60
            assert len(result["invalid_print_names_removed"]) == 11
            spans = 12
        verify_pdf(folder / "design-report.pdf", result["report_pages"],
                   ["Cantilever abutments and return walls", "Estimate reconciliation",
                    "Archived foundation evidence", "Bridge measurements", "Model peak", "Withheld",
                    "Check withheld"])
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
