from datetime import date
from io import BytesIO
import unittest

from openpyxl import load_workbook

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
