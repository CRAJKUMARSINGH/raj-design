from datetime import date
from io import BytesIO
import unittest

from openpyxl import load_workbook
from bedach_seed import bedach_seed_bytes

from intake import apply_intake_rates, read_intake, review_questions, template_bytes
from takeoff import calculate


def filled_template():
    book = load_workbook(BytesIO(template_bytes()))
    for cell, value in {
        "B2": "Test bridge", "B3": "High-level", "B4": 100.5, "B5": "Survey BM-1",
        "B6": "Cantilever", "B7": 8.4, "B8": date(2026, 11, 27), "B9": "INR",
        "B10": "Skew",
    }.items():
        book["Project"][cell] = value
    for name in ("Cross-sections", "L-section"):
        book[name].append(("River", 0, 98.0, "Survey 1"))
        book[name].append(("River", 8, 97.5, "Survey 1"))
    for effective, rate in (("2025-01-01", 80), ("2026-11-01", 90), ("2027-01-01", 110)):
        book["Unit Rates"].append(("C01", "Concrete", "m3", rate, effective, "Test schedule"))
    return book


def packed(book):
    data = BytesIO()
    book.save(data)
    return data.getvalue()


class IntakeTests(unittest.TestCase):
    def test_project_sheet_only_saves_with_missing_evidence_questions(self):
        for remove_supporting_sheets in (False, True):
            with self.subTest(remove_supporting_sheets=remove_supporting_sheets):
                book = filled_template()
                for name in ("Cross-sections", "L-section", "Unit Rates"):
                    if remove_supporting_sheets:
                        del book[name]
                    else:
                        book[name].delete_rows(2, book[name].max_row - 1)
                intake = read_intake(packed(book))
                self.assertEqual(intake["project"]["name"], "Test bridge")
                self.assertEqual(intake["cross_sections"], {})
                self.assertEqual(intake["longitudinal_profiles"], {})
                self.assertEqual(intake["effective_rates"], [])
                prompts = review_questions(intake)
                self.assertTrue(any("cross-section survey" in prompt for prompt in prompts))
                self.assertTrue(any("longitudinal survey" in prompt for prompt in prompts))

    def test_bedach_seed_preserves_variant_rates_and_undated_status(self):
        for case, prefix, concrete, steel, deck in (
            ("bedach-high", "BED-HL", 4508, 88.817, 444.53),
            ("bedach-submersible", "BED-SUB", 3863, 85, 442.63),
        ):
            with self.subTest(case=case):
                book = load_workbook(BytesIO(bedach_seed_bytes(case)))
                project = book["Project"]
                self.assertEqual(project["B4"].value, 442.5)
                self.assertEqual(project["B7"].value, 8.4)
                self.assertEqual(project["B12"].value, deck)
                self.assertIn("11.20 m worksheet / 10.80 m notes", project["B16"].value)
                self.assertIsNone(project["B11"].value)
                rates = {row[0].value: row for row in book["Unit Rates"].iter_rows(min_row=2)}
                self.assertEqual(len(rates), 35)
                self.assertEqual(rates[f"{prefix}-024"][3].value, concrete)
                self.assertEqual(rates[f"{prefix}-041"][2].value, "kg")
                self.assertAlmostEqual(rates[f"{prefix}-041"][3].value, steel)
                self.assertIsNone(rates[f"{prefix}-024"][4].value)
                self.assertIn("Abstract!E24/F24", rates[f"{prefix}-024"][5].value)
                for sheet in ("Cross-sections", "L-section"):
                    book[sheet].append(("Test", 0, 437, "Test survey"))
                    book[sheet].append(("Test", 1, 436, "Test survey"))
                project["B5"] = "Test datum"
                project["B6"] = "Test abutment"
                data = read_intake(packed(book))
                self.assertEqual(len(data["rate_history"]), 35)
                self.assertEqual(data["effective_rates"], [])
                rates[f"{prefix}-024"][4].value = "2026-11-27"
                project["B8"] = "2026-11-27"
                data = read_intake(packed(book))
                self.assertEqual(data["effective_rates"][0]["unit_rate"], concrete)
                measured = {
                    "project": data["project"]["name"], "currency": "INR",
                    "volumes": [{"item": "V01", "description": "Concrete", "reference": "Trial",
                                 "count": 1, "length_m": 2, "width_m": 1, "depth_m": 1,
                                 "rate_item": f"{prefix}-024"}],
                }
                summary, _, _ = calculate(apply_intake_rates(measured, data))
                self.assertEqual(summary["Total"], f"{2 * concrete:.2f}")

    def test_date_selection_questions_and_measured_takeoff(self):
        data = read_intake(packed(filled_template()))
        self.assertEqual(data["project"]["bridge_type"], "High-level")
        self.assertEqual(len(data["rate_history"]), 3)
        self.assertEqual(data["effective_rates"][0]["unit_rate"], 90)
        self.assertTrue(any("skew angle" in item for item in review_questions(data)))
        inputs = {"project": "Test bridge", "currency": "INR",
                  "volumes": [{"item": "X", "description": "Concrete", "reference": "D1",
                               "count": 1, "length_m": 2, "width_m": 2, "depth_m": 1,
                               "rate_item": "C01"}]}
        takeoff = apply_intake_rates(inputs, data)
        self.assertEqual(takeoff["volumes"][0]["rate_per_m3"], 90)
        summary, _, _ = calculate(takeoff)
        self.assertEqual(summary["Total"], "360.00")
        data["effective_rates"][0]["unit"] = "kg"
        with self.assertRaisesRegex(ValueError, "unit m3"):
            apply_intake_rates(inputs, data)

    def test_partial_dated_rates_preserve_measurements_and_subtotal(self):
        book = filled_template()
        book["Project"]["B8"] = "2026-11-01"
        book["Unit Rates"].append(("S01", "Rebar", "kg", 65, "2026-11-02", "Later schedule"))
        intake = read_intake(packed(book))
        submitted = {"project": "Test bridge", "currency": "INR",
                     "volumes": [{"item": "V01", "description": "Concrete", "reference": "D1",
                                  "count": 2, "length_m": 2, "width_m": 1, "depth_m": 1,
                                  "rate_item": " c01 "}],
                     "bars": [{"member": "Trial", "mark": "B01", "reference": "D1", "count": 5,
                               "diameter_mm": 16, "cut_length_mm": 1000, "unit_mass_kg_m": 1.58,
                               "rate_item": "s01"}]}
        diagnostics = []
        bound = apply_intake_rates(submitted, intake, diagnostics=diagnostics)
        summary, _, bars = calculate(bound)
        self.assertEqual(summary["Priced subtotal"], "360.00")
        self.assertIsNone(summary["Total"])
        self.assertEqual(summary["Bar mass (kg)"], "7.90")
        self.assertEqual(len(bars), 1)
        self.assertEqual(diagnostics[0]["line"], "B01")
        self.assertEqual(diagnostics[0]["estimate_date"], "2026-11-01")
        self.assertEqual(submitted["volumes"][0]["rate_item"], " c01 ")

    def test_missing_or_invalid_data_reports_sheet_and_row(self):
        book = filled_template()
        book["Cross-sections"]["B3"] = 0
        with self.assertRaisesRegex(ValueError, "Cross-sections row 3"):
            read_intake(packed(book))
        book["Cross-sections"]["B3"] = "=1+1"
        with self.assertRaisesRegex(ValueError, "entered values"):
            read_intake(packed(book))
        book["Cross-sections"]["B3"] = 2
        book["Project"]["B11"] = 0
        with self.assertRaisesRegex(ValueError, "nonzero skew"):
            read_intake(packed(book))

    def test_normal_submersible_without_rates(self):
        book = filled_template()
        book["Project"]["B3"] = "Submersible"
        book["Project"]["B8"] = None
        book["Project"]["B9"] = None
        book["Project"]["B10"] = "Normal"
        book["Unit Rates"].delete_rows(2, 3)
        data = read_intake(packed(book))
        self.assertEqual(data["project"]["bridge_type"], "Submersible")
        self.assertFalse(data["effective_rates"])
        self.assertFalse(any("skew angle" in item for item in review_questions(data)))

    def test_all_four_bridge_combinations_save(self):
        for bridge_type in ("High-level", "Submersible"):
            for alignment, angle in (("Normal", 0), ("Skew", 20)):
                with self.subTest(bridge_type=bridge_type, alignment=alignment):
                    book = filled_template()
                    book["Project"]["B3"] = bridge_type
                    book["Project"]["B10"] = alignment
                    book["Project"]["B11"] = angle
                    project = read_intake(packed(book))["project"]
                    self.assertEqual((project["bridge_type"], project["alignment"], project["skew_deg"]),
                                     (bridge_type, alignment, angle))
