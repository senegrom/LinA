from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r674_semantic_claim_provenance.py"
REPORT = REPO / "reports/r674/semantic_claim_provenance.json"
LEDGER = REPO / "reports/r674/lexical_provenance_ledger.tsv"

SPEC = importlib.util.spec_from_file_location("r674", SCRIPT)
assert SPEC and SPEC.loader
R674 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R674
SPEC.loader.exec_module(R674)


def fixture_edition() -> dict:
    return {
        "records": [{
            "inscription_id": "T1",
            "lines": [
                {
                    "line_no": 1,
                    "inherited_grade": "HIGH",
                    "confidence": {"lexical_semantics": "HIGH"},
                    "diplomatic": {"source_critical_event_ids": ["R664-E1"]},
                    "structural_frame": {"slots": [
                        {"role": "OPERATOR", "surface": "TOTAL", "basis": "INHERITED"}
                    ]},
                },
                {
                    "line_no": 2,
                    "inherited_grade": "MEDIUM",
                    "confidence": {"lexical_semantics": "MEDIUM"},
                    "diplomatic": {"source_critical_event_ids": []},
                    "structural_frame": {"slots": [
                        {
                            "role": "COMMODITY/CATEGORY",
                            "surface": "OIL",
                            "evidence_rounds": "r500",
                        }
                    ]},
                },
                {
                    "line_no": 3,
                    "inherited_grade": "OPAQUE",
                    "confidence": {"lexical_semantics": "NONE"},
                    "diplomatic": {"source_critical_event_ids": []},
                    "structural_frame": {"slots": [{"role": "OPAQUE", "surface": "X"}]},
                },
            ],
        }]
    }


class R674SemanticClaimProvenanceTests(unittest.TestCase):
    def test_transcription_and_generic_round_refs_are_not_lexical_evidence(self) -> None:
        summary, ledger = R674.audit_edition(fixture_edition())
        self.assertEqual(summary["current_non_none_lines"], 2)
        self.assertEqual(summary["lines_with_r664_transcription_events"], 1)
        self.assertEqual(summary["lines_with_any_generic_round_reference"], 1)
        self.assertEqual(summary["lines_with_typed_lexical_evidence_refs"], 0)
        self.assertTrue(all(row["recommended_lexical_semantics"] == "NONE" for row in ledger))

    def test_display_classes_do_not_turn_role_labels_into_lexemes(self) -> None:
        summary, _ = R674.audit_edition(fixture_edition())
        classes = summary["display_class_slots"]
        self.assertEqual(classes["FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME"], 1)
        self.assertEqual(classes["CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK"], 1)

    def test_full_rebuild_matches_committed_report(self) -> None:
        committed = json.loads(REPORT.read_text(encoding="utf-8"))
        rebuilt, ledger = R674.evaluate()
        self.assertEqual(rebuilt, committed)
        coverage = committed["coverage"]
        self.assertEqual(coverage["lines_total"], 3913)
        self.assertEqual(coverage["current_non_none_lines"], 849)
        self.assertEqual(coverage["lexical_trigger_slots"], 888)
        self.assertEqual(coverage["lines_with_typed_lexical_evidence_refs"], 0)
        self.assertEqual(len(ledger), 849)

    def test_ledger_is_complete_and_contains_no_promotion(self) -> None:
        with LEDGER.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual(len(rows), 849)
        self.assertTrue(all(row["recommended_lexical_semantics"] == "NONE" for row in rows))
        self.assertTrue(all(int(row["typed_lexical_evidence_ref_count"]) == 0 for row in rows))

    def test_claim_ceiling_is_explicit(self) -> None:
        committed = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertFalse(committed["decision"]["promotion"])
        self.assertEqual(committed["decision"]["promotions"], [])
        self.assertIn("does not refute", committed["decision"]["claim_ceiling"])
        self.assertEqual(committed["invariants"]["canonical_translation_writes"], 0)


if __name__ == "__main__":
    unittest.main()
