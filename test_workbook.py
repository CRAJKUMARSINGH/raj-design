"""Regression tests for verified bridge review workflows."""

import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import ezdxf
from openpyxl import load_workbook

from drawings import export
from engine import excel_roundup, external_link_notices
from hydraulics import compare_som_afflux, compare_som_hydraulics, som_afflux, som_river_section
from integration import SOM, SOM_FOOTING, SOM_TROUGH
from project import LegacyProject
from reinforcement import compare_som_caps, legacy_cap_flexure
from repair import plan_repairs, som_external_source_repairs
from workbook import sheet_parts, write_workbook


class WorkbookTests(unittest.TestCase):
    def test_external_link_notices_are_captured_without_propagation(self):
        logger = logging.getLogger("formulas.excel")
        self.assertFalse(logger.propagate)
        before = len(external_link_notices())
        logger.warning("Error in loading `[9]TEST!A1`:\nopenpyxl does not support file format")
        notices = external_link_notices()
        self.assertEqual(len(notices), before + 1)
        self.assertIn("[9]TEST!A1", notices[-1])

    def test_roundup_against_excel_boundary_observations(self):
        self.assertEqual(excel_roundup(242.88000000000005, 2), 242.88)
        self.assertEqual(excel_roundup(75.40000000000002, 2), 75.4)
        self.assertEqual(excel_roundup(-75.401, 2), -75.41)
        self.assertEqual(excel_roundup(.0001, 2), .01)

    def test_asset_preservation_and_missing_formula_values(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / "review.xlsx"
            changes = plan_repairs(SOM, som=True)
            write_workbook(SOM, output, {"HYDRAULICS!F4": 101.0},
                           {("HYDRAULICS", "C29"): 554.8}, changes)
            with ZipFile(SOM) as source, ZipFile(output) as revised:
                self.assertEqual(set(source.namelist()), set(revised.namelist()))
                sheets = {part for _, part in sheet_parts(source)}
                for name in set(source.namelist()) - sheets:
                    self.assertEqual(source.read(name), revised.read(name), name)
            book = load_workbook(output, data_only=True)
            self.assertEqual(book["HYDRAULICS"]["F4"].value, 101.0)
            self.assertEqual(book["HYDRAULICS"]["C29"].value, 554.8)
            self.assertEqual(book["HYDRAULICS"]["C35"].value, "#N/A")

    def test_som_external_sources_resolve_all_direct_links(self):
        changes, evidence = som_external_source_repairs(SOM, SOM_TROUGH, SOM_FOOTING)
        self.assertEqual(len(changes), 42)
        self.assertEqual(len(evidence), 42)
        records = {(item["sheet"], item["cell"]): item for item in evidence}
        self.assertEqual(records["STEEL IN PIER", "B16"]["replayed_formula"], '="CONCRETE MIX"')
        self.assertEqual(records["STEEL IN PIER", "F17"]["source_values"], {"F22": 415})
        for sheet in ("FOOTING DESIGN", "ABUTMENT FOOTING DESIGN"):
            record = records[sheet, "E56"]
            self.assertEqual(record["source_values"], {"D18": 3.6, "B21": 0})
            self.assertNotIn("STRESS DIAGRAM", record["replayed_formula"])
        self.assertTrue(all(item["status"] == "reconstructed_requires_engineering_review"
                            for item in evidence))

    def test_named_results_against_som_source_and_perturbation(self):
        original = load_workbook(SOM, data_only=True)
        check = compare_som_hydraulics(original)
        for name, comparison in check.items():
            with self.subTest(name=name):
                self.assertAlmostEqual(comparison["named"], comparison["workbook"], places=7)
        original["HYDRAULICS"]["F4"] = 101.0
        changed = compare_som_hydraulics(original)
        self.assertAlmostEqual(changed["area_m2"]["named"], 554.8)
        self.assertAlmostEqual(changed["discharge_m3_s"]["named"], 1105.1247811)
        self.assertAlmostEqual(changed["mean_scour_m"]["named"], 6.67)

    def test_som_afflux_and_obstructed_opening(self):
        original = load_workbook(SOM, data_only=True)
        check = compare_som_afflux(original)
        self.assertAlmostEqual(check["afflux_m"]["named"], .23)
        for comparison in check.values():
            self.assertAlmostEqual(comparison["named"], comparison["workbook"], places=7)
        with self.assertRaisesRegex(ValueError, "no positive flow area"):
            som_afflux(50, 20, (10, 10), 1.2, 60, 101.0)

    def test_cap_flexure_and_insufficient_trial_depth(self):
        book = load_workbook(SOM, data_only=True)
        for name, check in compare_som_caps(book).items():
            with self.subTest(sheet=name):
                for result in check["comparisons"].values():
                    self.assertAlmostEqual(result["named"], result["workbook"], places=7)
        trial = legacy_cap_flexure(110.2, 1000, 10, 200, 150, 50, 25)
        self.assertFalse(trial["trial_depth_reaches_legacy_requirement"])
        self.assertEqual(trial["required_depth_mm"], trial["legacy_adopted_depth_mm"])

    def test_project_input_validation(self):
        self.assertEqual(LegacyProject.parse({"hfl": 101.0}).overrides, {"HYDRAULICS!F4": 101.0})
        self.assertEqual(LegacyProject.parse({"sbc_t_m2": 25.0}).overrides,
                         {"STABILITY CHECK FOR PIER!E17": 25.0})
        for payload in ({"width": 8}, {"case": "sirval", "hfl": 90}, {"hfl": True},
                        {"hfl": float("inf")}, {"sbc_t_m2": 0}, {"rock_embedment": -1},
                        {"schema_version": 2}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                LegacyProject.parse(payload)

    def test_dry_section_and_reversed_chainages(self):
        self.assertEqual(som_river_section([(0, 10), (2, 9)], hfl_m=7).area_m2, 0)
        with self.assertRaises(ValueError):
            som_river_section([(2, 10), (0, 9)], hfl_m=10)

    def test_skew_dxf_units_and_geometry(self):
        sample = Path(__file__).parent / "samples/skew25/project.json"
        with TemporaryDirectory() as folder:
            result = export(json.loads(sample.read_text()), folder)
            self.assertAlmostEqual(result["normal_clear_span"], 8.5881241)
            self.assertAlmostEqual(result["skew_support_length"], 9.2683745)
            plan = ezdxf.readfile(Path(folder) / "plan.dxf")
            self.assertEqual(plan.units, ezdxf.units.M)
            support = plan.modelspace().query("LINE")[2]
            self.assertAlmostEqual(support.dxf.end.x, 3.917, delta=.001)
            self.assertAlmostEqual(support.dxf.end.y, 8.4)
            elevation = ezdxf.readfile(Path(folder) / "elevation.dxf")
            hfl = elevation.modelspace().query('LINE[layer=="HFL"]')
            self.assertEqual(len(hfl), 1)
            self.assertAlmostEqual(hfl[0].dxf.start.y, 87.75)
            self.assertEqual(len(elevation.audit().errors), 0)


if __name__ == "__main__":
    unittest.main()
