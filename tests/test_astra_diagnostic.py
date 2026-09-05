"""Tests for the Astra invented-data diagnostic, not the Linear A corpus.

Runs only the standalone diagnostic and reads its saved JSON. No historical
analysis is imported and no tracked file is regenerated.
"""
from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "astra" / "r693_null_diagnostic.py"
REPORT = ROOT / "reports" / "astra" / "r693_null_diagnostic_results.json"


class AstraDiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        before = (SCRIPT.read_bytes(), REPORT.read_bytes())
        run = subprocess.run(
            [sys.executable, str(SCRIPT)],
            check=True, capture_output=True, text=True, encoding="utf-8",
            timeout=30,
        )
        cls.actual = json.loads(run.stdout)
        cls.saved = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.unchanged = before == (SCRIPT.read_bytes(), REPORT.read_bytes())

    def test_saved_report_reproduces(self) -> None:
        self.assertEqual(self.actual, self.saved)

    def test_conditional_branch_cannot_accept(self) -> None:
        self.assertTrue(self.actual["conditional_support_equals_excluded_set"])
        self.assertEqual(self.actual["accepted_by_branch"]["conditional_bigram"], 0)
        self.assertGreater(self.actual["proposals_by_branch"]["conditional_bigram"], 0)
        self.assertGreater(self.actual["accepted_by_branch"]["independent_fallback"], 0)

    def test_exact_law_is_normalised_and_off_observed_support(self) -> None:
        law = self.actual["exact_accepted_proposal_probabilities"]
        self.assertEqual(sum(map(Fraction, law.values()), Fraction(0)), 1)
        self.assertEqual(len(law), 6)
        self.assertTrue(set(law).isdisjoint(self.actual["observed_prefixes"]))

    def test_scope_and_simulation_denominator(self) -> None:
        self.assertEqual(
            self.actual["scope"],
            "invented-data diagnostic, not a Linear A corpus rerun",
        )
        self.assertEqual(sum(self.actual["proposals_by_branch"].values()), 100_000)

    def test_inputs_are_not_rewritten(self) -> None:
        self.assertTrue(self.unchanged)


if __name__ == "__main__":
    unittest.main()
