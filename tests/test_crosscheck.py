import json
from pathlib import Path
import unittest

from crosscheck import check


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path("examples/claims.json").read_text())

    def test_four_outcomes(self):
        self.assertEqual([check(r)["status"] for r in self.rows],
                         ["INSUFFICIENT", "CONFLICT", "SUPPORTED", "REFUTED"])

    def test_copies_do_not_create_more_evidence(self):
        row = self.rows[0]
        for i in range(50):
            row["observations"].append({"source": str(i), "root": "receipt", "supports": True})
        self.assertEqual(check(row)["status"], "INSUFFICIENT")

    def test_inconsistent_copies_are_reported(self):
        self.rows[0]["observations"][1]["supports"] = False
        self.assertEqual(check(self.rows[0])["status"], "CONFLICT")

    def test_threshold_is_explicit(self):
        self.assertEqual(check(self.rows[2], 3)["status"], "INSUFFICIENT")
        with self.assertRaises(ValueError):
            check(self.rows[0], 0)

    def test_no_numeric_votes(self):
        self.rows[0]["observations"][0]["supports"] = 1
        with self.assertRaises(ValueError):
            check(self.rows[0])

    def test_repeated_source(self):
        self.rows[0]["observations"][1]["source"] = "screen"
        with self.assertRaises(ValueError):
            check(self.rows[0])
