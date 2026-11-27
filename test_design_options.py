from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from design_options import archive_options, build_comparison, review_findings, SAMPLE


class DesignOptionsTests(unittest.TestCase):
    def test_two_notes_match_route_and_preserve_distinct_span_concepts(self):
        records = archive_options()
        self.assertEqual([(key, value, item["concept_span_count"]) for key, value, item in records],
                         [("lower", 99.5, 10), ("higher", 101.5, 12)])

    def test_edited_note_is_rejected(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "kherwara-10-span.txt").write_bytes(
                (SAMPLE / "kherwara-10-span.txt").read_bytes().replace(b"99.50", b"98.50")
            )
            with patch("design_options.SAMPLE", path), self.assertRaisesRegex(ValueError, "hash mismatch"):
                archive_options()

    def test_existing_bundle_is_preserved(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            marker = path / "previous.json"
            marker.write_text("previous run", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                build_comparison(path)
            self.assertEqual(marker.read_text(encoding="utf-8"), "previous run")

    def test_review_flags_legacy_afflux_and_flood_above_deck(self):
        readings = (
            {"reference": "afflux calculation!B78", "values": {"lower": -.03, "higher": .82}},
            {"reference": "afflux calculation!F79", "values": {"lower": 99.47, "higher": 102.32}},
            {"reference": "STABILITY CHECK FOR PIER!E21", "values": {"lower": 101.6, "higher": 101.6}},
        )
        records = review_findings(readings)
        self.assertEqual([entry["run"] for entry in records], ["lower", "higher"])
        self.assertIn("-0.030 m", records[0]["message"])
        self.assertIn("0.720 m", records[1]["message"])
