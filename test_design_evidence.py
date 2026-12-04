"""Check that archive review evidence follows the selected output scope."""

import unittest

from design_evidence import design_evidence, workbook_design_evidence
from sheet_composition import compose_for_case


class DesignEvidenceTests(unittest.TestCase):
    def test_workbook_annexure_uses_the_archived_case_configuration(self):
        som = workbook_design_evidence("som", compose_for_case("som"))
        bedach = workbook_design_evidence("bedach-high", compose_for_case("bedach-high", include_estimate=True))
        som_ids = {item["id"] for item in som}
        bedach_ids = {item["id"] for item in bedach}
        self.assertIn("larathi", som_ids)
        self.assertNotIn("skew", som_ids)
        self.assertTrue({"viroli", "skew", "bedach", "estimate"} <= bedach_ids)
        self.assertNotIn("larathi", bedach_ids)
        self.assertTrue(all(item["status"] == "current_project_review_required" for item in som + bedach))

    def test_abutment_scope_includes_measurements_only_if_requested(self):
        self.assertEqual([row["id"] for row in design_evidence(scope="abutment")],
                         ["footing", "seismic", "ayad"])
        self.assertEqual(design_evidence(scope="abutment", estimate=True)[-1]["id"], "estimate")
