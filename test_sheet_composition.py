import unittest

from sheet_composition import CATALOGUE, compose, compose_for_case, compose_from_project
from project import BridgeProject


class CatalogueTests(unittest.TestCase):
    def test_every_calculation_name_is_from_the_archived_indexes(self):
        from template_report import BEDACH_SECTION_SHEETS, SECTIONS
        from bedach import ESTIMATE_SHEETS
        known = {name for _, names in SECTIONS for name in names}
        known.update(name for names in BEDACH_SECTION_SHEETS.values() for name in names)
        known.update(ESTIMATE_SHEETS)
        known.update({"Project", "Cross-sections", "L-section", "Unit Rates"})
        for row in CATALOGUE:
            if row["kind"] in ("calculation", "estimate") and row["status"] != "inventory_count_only":
                self.assertIn(row["name"], known)

    def test_catalogue_does_not_author_a_new_workbook(self):
        self.assertGreater(len(CATALOGUE), 40)
        self.assertTrue(any(row["status"] == "inventory_count_only" for row in CATALOGUE))


class ComposeTests(unittest.TestCase):
    def test_square_submersible_wall_keeps_som_core_and_drops_cantilever(self):
        result = compose("submersible", "square", "wall", False)
        names = {row["name"] for row in result["selected"]}
        self.assertIn("HYDRAULICS", names)
        self.assertIn("STABILITY CHECK FOR PIER", names)
        self.assertIn("STABILITY CHECK ABUTMENT", names)
        self.assertNotIn("CAN-ABUTMENT FOOTING DESIGN", names)
        self.assertNotIn("Tech Report", names)
        self.assertGreaterEqual(result["counts"]["calculation"], 25)
        self.assertFalse(result["broken_feeds"])
        self.assertIn("No new formula is authored", result["basis"])

    def test_skew_cantilever_with_estimate_adds_bedach_and_cost_sheets(self):
        result = compose("submersible", "skew", "cantilever_rc", True)
        names = {row["name"] for row in result["selected"]}
        self.assertIn("CAN-ABUTMENT FOOTING DESIGN", names)
        self.assertIn("STEEL IN CANT-ABUTMENT", names)
        self.assertIn("Tech Report", names)
        self.assertIn("Bridge measurements", names)
        self.assertEqual(result["alignment"], "skew")
        self.assertFalse(result["broken_feeds"])

    def test_viroli_returns_keep_the_return_footing_sheet(self):
        result = compose("high_level", "square", "viroli", False)
        names = {row["name"] for row in result["selected"]}
        self.assertIn("CAN-RETURN FOOTING DESIGN", names)
        self.assertEqual(result["calculation_donor"], "SIRVAL / BEDACH high-level stability workbook")

    def test_unknown_abutment_is_refused(self):
        with self.assertRaises(ValueError):
            compose(abutment_type="invented_box")

    def test_compose_from_project_uses_bridge_type_and_alignment(self):
        project = BridgeProject(bridge_type="high_level", alignment="skew", skew_deg=30)
        result = compose_from_project(project, abutment_type="berruch", include_estimate=True)
        self.assertEqual(result["bridge_type"], "high_level")
        self.assertEqual(result["alignment"], "skew")
        self.assertEqual(result["abutment_type"], "cantilever_rc")

    def test_reconstruction_donors_are_not_output_tabs(self):
        result = compose()
        names = {row["name"] for row in result["selected"]}
        self.assertNotIn("TROUGH (Aqueduct SOM)", names)
        self.assertTrue(any("reconstruction donor" in row["reason"] for row in result["omitted"]))

    def test_archive_union_is_the_hundred_tab_inventory(self):
        union = compose()["counts"]["archive_union_tabs"]
        self.assertEqual(union, 26 + 7 + 4 + 57 + 4 + 2)
        self.assertGreaterEqual(union, 90)


class CaseCompositionTests(unittest.TestCase):
    def test_case_maps_to_the_expected_axes(self):
        som = compose_for_case("som")
        self.assertEqual((som["bridge_type"], som["alignment"], som["abutment_type"]),
                         ("submersible", "square", "wall"))
        bedach = compose_for_case("bedach-high", include_estimate=True)
        self.assertEqual((bedach["bridge_type"], bedach["alignment"], bedach["abutment_type"]),
                         ("high_level", "skew", "cantilever_rc"))
        names = {row["name"] for row in bedach["selected"]}
        self.assertIn("CAN-ABUTMENT FOOTING DESIGN", names)
        self.assertNotIn("CAN-ABUTMENT FOOTING DESIGN",
                         {row["name"] for row in som["selected"]})

    def test_unknown_case_is_refused(self):
        with self.assertRaises(ValueError):
            compose_for_case("invented-case")

    def test_som_case_selects_every_workbook_section_sheet(self):
        from template_report import SECTIONS
        selected = {row["name"] for row in compose_for_case("som")["selected"]}
        wanted = {name for _, names in SECTIONS for name in names}
        self.assertTrue(wanted <= selected, sorted(wanted - selected))

    def test_bedach_case_selects_every_bedach_section_sheet(self):
        from template_report import BEDACH_SECTION_SHEETS
        selected = {row["name"] for row in compose_for_case("bedach-high", include_estimate=True)["selected"]}
        wanted = {name for names in BEDACH_SECTION_SHEETS.values() for name in names}
        self.assertTrue(wanted <= selected, sorted(wanted - selected))

    def test_sirval_case_selects_every_workbook_section_sheet(self):
        from template_report import SECTIONS
        selected = {row["name"] for row in compose_for_case("sirval", include_estimate=True)["selected"]}
        wanted = {name for _, names in SECTIONS for name in names}
        self.assertTrue(wanted <= selected, sorted(wanted - selected))


if __name__ == "__main__":
    unittest.main()
