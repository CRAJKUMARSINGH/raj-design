"""Verify generated sample artifacts and original file hashes."""

import hashlib
import json
import math
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook
from pypdf import PdfReader

from integration import ESTIMATE, ROOT, SIRVAL, SOM
from workbook import sheet_parts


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
            assert original.read(member) == result.read(member), member
    return load_workbook(revised, data_only=True)


def verify_pdf(path, pages, expected):
    doc = PdfReader(path)
    assert len(doc.pages) == pages
    assert all(841 < p.mediabox.width < 843 and 594 < p.mediabox.height < 596 for p in doc.pages)
    text = "\n".join(p.extract_text() for p in doc.pages)
    for value in expected:
        assert value in text, value
    assert "NOT FOR CONSTRUCTION" in text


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
        verify_pdf(folder / "design-report.pdf", result["report_pages"],
                   [f"{hfl:.3f} m", f"{scour:.3f} m", "Archived standard slab drawing",
                    "Bed Slope", "River longitudinal section", "UNRESOLVED"])
        print(f"{case}: {result['report_pages']} PDF pages, {result['comparison']}")

    folder = output / "sirval"
    result = json.loads((folder / "audit.json").read_text(encoding="utf-8"))
    verify_workbook(SIRVAL, folder / "recalculated.xlsx")
    verify_workbook(ESTIMATE, folder / "estimate.xlsx")
    verify_pdf(folder / "design-report.pdf", result["report_pages"],
               ["SIRVAL design provenance", "11.2 m c/c", "10.80 m c/c", "Archived estimate and rates"])
    print(f"sirval: {result['report_pages']} PDF pages, {result['comparison']}, "
          f"estimate {result['estimate']['comparison']}")


if __name__ == "__main__":
    verify(ROOT / "output" / "verified")
