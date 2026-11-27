from math import sqrt
import unittest

from survey_review import profile_gradients, section_at_level


def points(*stations):
    return [{"distance_m": distance, "level_m": level} for distance, level in stations]


class SurveyReviewTests(unittest.TestCase):
    def test_crossing_segments_are_interpolated_at_stage(self):
        section = section_at_level(points((0, 4), (4, 0), (8, 4)), 2)
        self.assertEqual(section["status"], "within_surveyed_bounds")
        self.assertEqual(section["surveyed_wetted_width_m"], 4)
        self.assertEqual(section["surveyed_flow_area_m2"], 4)
        self.assertAlmostEqual(section["surveyed_wetted_perimeter_m"], 4 * sqrt(2))
        self.assertAlmostEqual(section["hydraulic_radius_m"], 1 / sqrt(2))

    def test_partial_bounds_and_dry_section(self):
        section = section_at_level(points((0, 0), (4, 4)), 2)
        self.assertEqual(section["status"], "survey_truncated")
        self.assertEqual(section["ends_below_hfl"], ["first"])
        self.assertEqual(section["surveyed_flow_area_m2"], 2)
        self.assertIsNone(section["hydraulic_radius_m"])
        dry = section_at_level(points((0, 2), (4, 2.1)), 2)
        self.assertEqual(dry["status"], "dry")
        self.assertEqual(dry["surveyed_wetted_perimeter_m"], 0)

    def test_profile_keeps_rises_and_falls(self):
        profile = profile_gradients(points((0, 102), (10, 103), (30, 100)))
        self.assertEqual([row["grade_percent"] for row in profile["segments"]], [10, -15])
        self.assertAlmostEqual(profile["end_to_end_grade_percent"], -200 / 30)
