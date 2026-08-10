from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "analysis" / "r643_cretan_hieroglyphic_operator_screen.py"
SPEC = importlib.util.spec_from_file_location("r643_scope", MODULE_PATH)
assert SPEC and SPEC.loader
r643 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = r643
SPEC.loader.exec_module(r643)


def token(
    document_id: str,
    token_index: int,
    line_index: int,
    token_class: str,
    raw_codepoints: str = "",
) -> dict[str, str]:
    return {
        "document_id": document_id,
        "token_index": str(token_index),
        "line_index": str(line_index),
        "token_class": token_class,
        "raw_codepoints": raw_codepoints,
    }


class R643HeldoutScopeTests(unittest.TestCase):
    def test_corpus_attestations_are_not_confused_with_screen_eligibility(self):
        documents = [
            {"document_id": "118", "site": "Malia", "support": ""},
            {"document_id": "321", "site": "Malia", "support": ""},
        ]
        tokens = [
            token("118", 1, 1, "SIGN_GROUP", r643.HELD_OUT_RAW_GROUP),
            token("118", 2, 1, "NUMERAL"),
            token("118", 3, 1, "LINE_BREAK"),
            token("118", 4, 2, "SIGN_GROUP", "U+F2001"),
            token("118", 5, 2, "NUMERAL"),
            token("118", 6, 2, "LINE_BREAK"),
            token("118", 7, 3, "SIGN_GROUP", "U+F2002"),
            token("118", 8, 3, "NUMERAL"),
            token("321", 1, 1, "SIGN_GROUP", r643.HELD_OUT_RAW_GROUP),
        ]

        structures, sign_positions = r643.build_structure(documents, tokens)
        result = r643.heldout_target_summary(
            structures,
            sign_positions,
            minimum_numeric_lines=3,
        )

        self.assertEqual(
            result["corpus_attestations"]["documents"], ["118", "321"]
        )
        self.assertEqual(result["corpus_attestations"]["occurrences"], 2)
        self.assertEqual(result["documents"], ["118"])
        self.assertEqual(result["occurrences"], 1)
        self.assertEqual(result["scope"], "NUMERAL_RICH_SCREEN_ELIGIBLE_ONLY")
        self.assertEqual(
            result["excluded_from_screen"],
            [
                {
                    "document_id": "321",
                    "site": "Malia",
                    "occurrences": 1,
                    "numeric_lines": 0,
                    "minimum_numeric_lines": 3,
                    "reason": "INSUFFICIENT_NUMERAL_BEARING_LINES",
                }
            ],
        )

    def test_heldout_group_never_enters_candidate_inventory(self):
        documents = [
            {"document_id": "118", "site": "Malia", "support": ""},
            {"document_id": "321", "site": "Malia", "support": ""},
        ]
        tokens = [
            token("118", 1, 1, "SIGN_GROUP", r643.HELD_OUT_RAW_GROUP),
            token("118", 2, 1, "NUMERAL"),
            token("118", 3, 2, "SIGN_GROUP", "U+F2001"),
            token("118", 4, 2, "NUMERAL"),
            token("118", 5, 3, "SIGN_GROUP", "U+F2002"),
            token("118", 6, 3, "NUMERAL"),
            token("321", 1, 1, "SIGN_GROUP", r643.HELD_OUT_RAW_GROUP),
        ]

        result = r643.score(
            documents,
            tokens,
            permutations=20,
            minimum_numeric_lines=3,
            minimum_documents=1,
            minimum_sites=1,
        )

        self.assertNotIn(
            r643.HELD_OUT_RAW_GROUP,
            {row["raw_group"] for row in result["results"]},
        )
        self.assertEqual(
            result["heldout_target"]["corpus_attestations"]["documents"],
            ["118", "321"],
        )
        self.assertEqual(result["heldout_target"]["documents"], ["118"])

    def test_excluded_heldout_attestation_does_not_change_ranked_results(self):
        documents = [
            {"document_id": "A", "site": "Knossos", "support": ""},
            {"document_id": "B", "site": "Malia", "support": ""},
            {"document_id": "321", "site": "Malia", "support": ""},
        ]
        tokens = []
        for document_id in ("A", "B"):
            tokens.extend(
                [
                    token(document_id, 1, 1, "SIGN_GROUP", "U+F2001"),
                    token(document_id, 2, 1, "NUMERAL"),
                    token(document_id, 3, 2, "SIGN_GROUP", "U+F2001"),
                    token(document_id, 4, 2, "NUMERAL"),
                    token(document_id, 5, 3, "SIGN_GROUP", "U+F2001"),
                    token(document_id, 6, 3, "NUMERAL"),
                ]
            )
        without_excluded = r643.score(
            documents[:2],
            tokens,
            permutations=40,
            minimum_numeric_lines=3,
            minimum_documents=2,
            minimum_sites=2,
        )
        with_excluded = r643.score(
            documents,
            tokens
            + [token("321", 1, 1, "SIGN_GROUP", r643.HELD_OUT_RAW_GROUP)],
            permutations=40,
            minimum_numeric_lines=3,
            minimum_documents=2,
            minimum_sites=2,
        )

        self.assertEqual(with_excluded["results"], without_excluded["results"])
        self.assertEqual(
            with_excluded["promoted_function_candidates"],
            without_excluded["promoted_function_candidates"],
        )
        self.assertEqual(
            with_excluded["heldout_target"]["excluded_from_screen"][0][
                "document_id"
            ],
            "321",
        )

    def test_committed_target_ledger_matches_report_corpus_scope(self):
        ledger_path = ROOT / "data" / "cross_script" / "ch_homomorphic_target_audit.tsv"
        report_path = ROOT / "reports" / "r643" / "operator_screen.json"
        if not ledger_path.is_file() or not report_path.is_file():
            self.skipTest("committed corpus audit fixtures are not present")

        with ledger_path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        expected_documents = sorted(
            {
                row["document_id"]
                for row in rows
                if row["raw_codepoints"] == r643.HELD_OUT_RAW_GROUP
                and row["match_scope"] == "exact_token"
            }
        )
        report = json.loads(report_path.read_text(encoding="utf-8"))
        heldout = report["heldout_target"]

        self.assertEqual(
            heldout["corpus_attestations"]["documents"], expected_documents
        )
        accounted_for = sorted(
            set(heldout["documents"])
            | {item["document_id"] for item in heldout["excluded_from_screen"]}
        )
        self.assertEqual(accounted_for, expected_documents)


if __name__ == "__main__":
    unittest.main()
