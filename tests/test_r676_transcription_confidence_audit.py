from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r676_transcription_confidence_audit.py"
_spec = importlib.util.spec_from_file_location("r676_confidence", SCRIPT)
assert _spec and _spec.loader
r676 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r676)


def event(
    event_id: str, operation: str, *, line_relation: str = "SAME_INDEX",
    damage: bool = False, variant_sensitive: bool = False,
    record_id: str = "T1", line_no: int = 1, source_pair: str = "pair_a",
) -> dict:
    return {
        "event_id": event_id,
        "artifact_id": "T1",
        "source_pair": source_pair,
        "operation": operation,
        "line_relation": line_relation,
        "damage": damage,
        "variant_sensitive": variant_sensitive,
        "baseline_refs": [] if operation == "SOURCE_ONLY" else [{
            "doc": record_id, "line_no": line_no, "word_index": 0,
        }],
        "source_refs": [{"doc": "SRC", "line_no": 2, "word_index": 0}],
    }


def edition_fixture() -> dict:
    return {
        "records": [{
            "inscription_id": "T1",
            "lines": [
                {
                    "line_no": 1,
                    "diplomatic": {"source_critical_event_ids": ["E1"]},
                    "confidence": {"source_transcription": "HIGH"},
                },
                {
                    "line_no": 2,
                    "diplomatic": {"source_critical_event_ids": ["E2"]},
                    "confidence": {"source_transcription": "LOW"},
                },
            ],
        }]
    }


class R676TranscriptionConfidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if r676.R664_PATH.is_file() and r676.R653_PATH.is_file() and r676.BASELINE_PATH.is_file():
            cls.full_report, cls.full_ledger = r676.generate()
        else:
            cls.full_report = cls.full_ledger = None

    def test_declared_evidence_lattice(self) -> None:
        self.assertEqual(r676.evidence_ceiling([]), ("MEDIUM", "NO_LINE_EVIDENCE"))
        self.assertEqual(
            r676.evidence_ceiling([event("E", "EXACT")]),
            ("HIGH", "EXACT_SAME_LINE"),
        )
        self.assertEqual(
            r676.evidence_ceiling([event("E", "EXACT", line_relation="LINEATION_DIFFERENCE")]),
            ("MEDIUM", "LINEATION_OR_UNAVAILABLE"),
        )
        self.assertEqual(
            r676.evidence_ceiling([event(
                "E", "EXACT", line_relation="LINEATION_DIFFERENCE"
            )], policy="content_only"),
            ("HIGH", "EXACT_SAME_LINE"),
        )
        self.assertEqual(
            r676.evidence_ceiling([event(
                "E", "JOIN_IN_SOURCE", line_relation="WORD_BOUNDARY_DIFFERENCE",
                variant_sensitive=True,
            )]),
            ("MEDIUM", "BOUNDARY_ONLY"),
        )
        self.assertEqual(
            r676.evidence_ceiling([event("E", "EXACT", damage=True, variant_sensitive=True)]),
            ("LOW", "DAMAGED_VARIANT"),
        )
        for operation in ("SIGN_SUBSTITUTION", "SURFACE_EQUIVALENT", "BASELINE_ONLY"):
            self.assertEqual(
                r676.evidence_ceiling([event("E", operation)])[0], "LOW"
            )
        with self.assertRaises(ValueError):
            r676.evidence_ceiling([event("E", "SOURCE_ONLY")])

    def test_two_comparison_sensitivity_is_not_an_independence_claim(self) -> None:
        one = [event("E1", "EXACT", source_pair="pair_a")]
        two = one + [event("E2", "EXACT", source_pair="pair_b")]
        self.assertEqual(
            r676.evidence_ceiling(one, policy="two_comparison"),
            ("MEDIUM", "SINGLE_COMPARISON"),
        )
        self.assertEqual(
            r676.evidence_ceiling(two, policy="two_comparison"),
            ("HIGH", "EXACT_SAME_LINE"),
        )

    def test_join_requires_exact_event_document_and_line(self) -> None:
        value = event("E", "EXACT", record_id="T1", line_no=2)
        self.assertTrue(r676.event_matches_line(value, "T1", 2))
        self.assertFalse(r676.event_matches_line(value, "T1", 1))
        self.assertFalse(r676.event_matches_line(value, "T2", 2))

    def test_fixture_emits_only_supported_downgrade_and_source_only_review(self) -> None:
        events = {
            "E1": event("E1", "EXACT", line_relation="LINEATION_DIFFERENCE"),
            "E2": event("E2", "BASELINE_ONLY", record_id="T1", line_no=2),
            "E3": event("E3", "SOURCE_ONLY"),
        }
        report, ledger = r676.audit_edition(edition_fixture(), events)
        self.assertEqual(report["primary_calibration"]["labels_above_ceiling"], 1)
        self.assertEqual(report["primary_calibration"]["recommended_promotions"], 0)
        self.assertEqual(report["source_only_quarantine"]["with_baseline_line_assignment"], 0)
        self.assertEqual([row["action"] for row in ledger], [
            "DOWNGRADE_HIGH_TO_MEDIUM_LINEATION",
            "REVIEW_SOURCE_ONLY_NO_BASELINE_LINE",
        ])
        self.assertEqual(ledger[0]["recommended_label"], "MEDIUM")
        self.assertEqual(ledger[1]["recommended_label"], "DO_NOT_IMPUTE")

    def test_untraceable_fixture_join_fails_closed(self) -> None:
        events = {
            "E1": event("E1", "EXACT", record_id="WRONG", line_no=1),
            "E2": event("E2", "BASELINE_ONLY", record_id="T1", line_no=2),
        }
        with self.assertRaisesRegex(ValueError, "untraceable"):
            r676.audit_edition(edition_fixture(), events)

    def test_full_pinned_population_and_disposition(self) -> None:
        if self.full_report is None:
            self.skipTest("frozen R664/R665 inputs not materialized")
        report = self.full_report
        self.assertEqual(report["population"]["records"], 1721)
        self.assertEqual(report["population"]["physical_lines"], 3913)
        self.assertEqual(report["population"]["lines_with_traceable_r664_events"], 2135)
        self.assertEqual(report["population"]["unique_line_eligible_event_ids"], 4972)
        self.assertEqual(report["population"]["line_event_id_placements"], 4981)
        self.assertEqual(report["primary_calibration"]["labels_above_ceiling"], 80)
        self.assertEqual(report["primary_calibration"]["affected_physical_artifact_ids"], 26)
        self.assertEqual(
            report["sensitivities"]["content_only_ignore_line_relation"]["labels_above_ceiling"],
            0,
        )
        self.assertEqual(
            report["sensitivities"]["require_two_source_pair_comparisons_for_high"]
            ["additional_reviews_beyond_primary"],
            3,
        )
        self.assertEqual(report["source_only_quarantine"]["events"], 73)
        self.assertEqual(report["invariants"]["recommended_promotions"], 0)

    def test_committed_reports_are_deterministic_and_current(self) -> None:
        if self.full_report is None:
            self.skipTest("frozen R664/R665 inputs not materialized")
        json_path = REPO / "reports/r676/transcription_confidence_audit.json"
        tsv_path = REPO / "reports/r676/transcription_confidence_ledger.tsv"
        self.assertEqual(json_path.read_bytes(), r676.canonical_json_bytes(self.full_report))
        self.assertEqual(tsv_path.read_text(encoding="utf-8"), r676.ledger_tsv(self.full_ledger))
        actions = {row["action"] for row in self.full_ledger}
        self.assertEqual(actions, {
            "DOWNGRADE_HIGH_TO_MEDIUM_LINEATION",
            "REVIEW_HIGH_SINGLE_COMPARISON_SENSITIVITY",
            "REVIEW_SOURCE_ONLY_NO_BASELINE_LINE",
        })
        for row in self.full_ledger:
            if row["recommended_label"] in r676.LABEL_RANK:
                self.assertLessEqual(
                    r676.LABEL_RANK[row["recommended_label"]],
                    r676.LABEL_RANK[row["current_label"]],
                )


if __name__ == "__main__":
    unittest.main()
