import unittest

from review_signoff import (ReviewError, reconcile_totals, release_state,
                            reviewed_register, shear_verdict)

SIGNED = {"reviewer": "A. Engineer", "registration": "CE-1", "date": "2027-01-25",
          "candidate": "rc1", "disposition": "accepted"}


class SignoffTests(unittest.TestCase):
    def test_nothing_closes_without_review(self):
        state = release_state({})
        self.assertEqual(state["closed"], 0)
        self.assertFalse(state["construction_ready"])

    def test_signed_review_closes_one_conflict(self):
        state = release_state({"CONF-05": SIGNED})
        self.assertEqual(state["closed"], 1)
        self.assertNotIn("CONF-05", state["open"])

    def test_missing_registration_is_refused(self):
        for value in ("", None, 1):
            with self.subTest(value=value), self.assertRaises(ReviewError):
                reviewed_register({"CONF-05": {**SIGNED, "registration": value}})

    def test_rejected_stays_open(self):
        reg = reviewed_register({"CONF-04": {**SIGNED, "disposition": "rejected"}})
        self.assertEqual(next(c for c in reg if c["id"] == "CONF-04")["status"], "open")

    def test_alternative_must_be_listed(self):
        with self.assertRaises(ReviewError):
            reviewed_register({"CONF-06": {**SIGNED, "disposition": "accepted_alternative",
                                           "alternative": "4.00 m"}})
        reg = reviewed_register({"CONF-06": {**SIGNED, "disposition": "accepted_alternative",
                                             "alternative": "3.60 m — original workbook value from external aqueduct source"}})
        self.assertTrue(next(c for c in reg if c["id"] == "CONF-06")["decision"].startswith("3.60"))

    def test_review_of_other_candidate_is_stale(self):
        state = release_state({"CONF-05": SIGNED}, candidate="rc2")
        self.assertIn("CONF-05", state["stale_reviews"])
        self.assertIn("CONF-05", state["open"])

    def test_all_eight_signed_closes_conflicts_for_that_candidate(self):
        from conflicts import KNOWN_CONFLICTS
        reviews = {c["id"]: SIGNED for c in KNOWN_CONFLICTS}
        state = release_state(reviews, candidate="rc1")
        self.assertTrue(state["all_conflicts_closed"])
        self.assertFalse(state["construction_ready"])
        self.assertFalse(release_state(reviews, candidate="rc2")["all_conflicts_closed"])
        self.assertFalse(release_state(reviews)["all_conflicts_closed"])

    def test_source_register_untouched(self):
        from conflicts import KNOWN_CONFLICTS
        reviewed_register({"CONF-05": SIGNED})
        self.assertTrue(all(c["status"] == "open" for c in KNOWN_CONFLICTS))

    def test_shear_verdict_som_footing(self):
        self.assertIn("not required", shear_verdict(0.056, 0.23))
        self.assertIn("should be provided", shear_verdict(0.30, 0.23))

    def test_reconcile_bedach_stale_figure(self):
        r = reconcile_totals([600.00, 664.83], {"abstract": 1264.83, "report": 987.60})
        self.assertTrue(r["matches"]["abstract"])
        self.assertFalse(r["matches"]["report"])
        self.assertEqual(r["differences"]["report"], -277.23)


if __name__ == "__main__":
    unittest.main()
