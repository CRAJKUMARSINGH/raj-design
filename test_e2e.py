"""Check trial verification, takeoff and drawing handoffs against source geometry."""

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

import ezdxf
from openpyxl import load_workbook

from drawings import export_legacy_geometry, pier_section
from integration import SIRVAL, SOM, has_changed_inputs
from project import BridgeProject
from reinforcement import generate_bar_schedule
from takeoff import design_linked_quantities
from verification import verify_trial_design


class TestWorkbookTrialWorkflow(unittest.TestCase):
    def test_som_archive_applicability_compares_submitted_values_to_source(self):
        self.assertFalse(has_changed_inputs(SOM, {}))
        self.assertFalse(has_changed_inputs(SOM, {"HYDRAULICS!F4": 100.6}))
        self.assertFalse(has_changed_inputs(SOM, {"STABILITY CHECK FOR PIER!E17": 20.0000000001}))
        self.assertFalse(has_changed_inputs(SOM, {"STABILITY CHECK FOR PIER!E17": 20.0}))
        self.assertTrue(has_changed_inputs(SOM, {"HYDRAULICS!F4": 101.0}))
        self.assertTrue(has_changed_inputs(SOM, {
            "HYDRAULICS!F4": 100.6,
            "STABILITY CHECK FOR PIER!E19": 1.7,
        }))
        self.assertTrue(has_changed_inputs(SOM, {"HYDRAULICS!ZZZ9": 1.0}))
        self.assertTrue(has_changed_inputs(SOM, {"missing sheet!A1": 1.0}))
        self.assertTrue(has_changed_inputs(SOM, {"malformed": 1.0}))

    def test_som_workbook_trial(self):
        self.check_workflow(
            SOM, "som", "submersible", spans=12, span=8.8, hfl=100.6, gross_volume=665.28
        )

    def test_som_elevation_uses_current_hydraulic_levels(self):
        workbook = load_workbook(SOM, data_only=True)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                pier = workbook["STABILITY CHECK FOR PIER"]
                afflux = workbook["afflux calculation"]
                for hfl, flood, footing in ((100.6, 100.83, 91.97), (101.6, 102.52, 92.67)):
                    pier["E8"] = hfl
                    pier["D109"] = footing
                    afflux["F79"] = flood
                    audit = export_legacy_geometry(workbook, "som", folder)
                    self.assertEqual(audit["sources"]["flood_with_afflux_m"], "afflux calculation!F79")
                    doc = ezdxf.readfile(folder / "elevation.dxf")
                    self.assertEqual(audit["sources"]["pier_footing_rl_m"], "STABILITY CHECK FOR PIER!D109")
                    for layer, expected in (("HFL", hfl), ("FLOOD_WITH_AFFLUX", flood),
                                            ("PIER_FOOTING_DATUM", footing)):
                        lines = doc.modelspace().query(f'LINE[layer=="{layer}"]')
                        self.assertEqual(len(lines), 1)
                        self.assertEqual(lines[0].dxf.start.y, expected)
                        self.assertEqual(lines[0].dxf.end.y, expected)
                    svg = ElementTree.parse(folder / "elevation.svg")
                    labels = " ".join(node.text or "" for node in svg.findall(".//{*}text"))
                    self.assertIn(f"flood with afflux RL {flood:.3f} m", labels)
                    self.assertIn(f"pier footing RL {footing:.3f} m", labels)
        finally:
            workbook.close()

    def test_sirval_workbook_trial(self):
        self.check_workflow(
            SIRVAL, "sirval", "high_level", spans=8, span=11.2, hfl=87.75, gross_volume=564.48
        )

    def check_workflow(self, source, case, bridge_type, *, spans, span, hfl, gross_volume):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            book = load_workbook(source, data_only=True)
            geometry = export_legacy_geometry(book, case, folder)
            book.close()
            values = geometry["inputs"]
            self.assertEqual(values["n"], spans)
            self.assertAlmostEqual(values["span"], span)
            self.assertAlmostEqual(values["hfl"], hfl)

            trial = BridgeProject(
                site_name=case.upper(), bridge_type=bridge_type,
                n_spans=values["n"], span_cc_m=values["span"],
                deck_width_m=values["width"], deck_thickness_m=values["thickness"],
                pier_width_m=values["pier"], hfl_m=values["hfl"], deck_level_m=values["deck"],
            )
            self.assertEqual(trial.validate(), [])
            verification = verify_trial_design(trial)
            statuses = {check["name"]: check["status"] for check in verification["checks"]}
            self.assertEqual(statuses["Geometry — clear span"], "pass")
            self.assertEqual(statuses["Deck above HFL"], "review")
            self.assertEqual(statuses["Footing bearing"], "withheld")
            self.assertFalse(verification["all_pass"])

            lines = design_linked_quantities(trial)["lines"]
            deck = next(line for line in lines if "Deck slab" in line["description"])
            self.assertAlmostEqual(deck["quantity_m3"], gross_volume, places=2)
            self.assertAlmostEqual(geometry["results"]["deck_concrete_m3"], gross_volume, places=2)
            self.assertTrue(generate_bar_schedule(trial))

            for path in (folder / "plan.dxf", folder / "elevation.dxf", Path(pier_section(trial, folder)["dxf"])):
                self.assertTrue(list(ezdxf.readfile(path).modelspace()), path.name)


if __name__ == "__main__":
    unittest.main()
