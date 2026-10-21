from __future__ import annotations

import contextlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r668_lb_masked_value_calibration.py"
_spec = importlib.util.spec_from_file_location("r668_lb_calibration", SCRIPT)
assert _spec and _spec.loader
r668 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = r668
_spec.loader.exec_module(r668)


@contextlib.contextmanager
def committed_outputs_kept(*paths: Path):
    """main() rewrites the round's committed outputs in place. Put their committed bytes back afterwards: the report
    records its inputs' relative paths with the platform's separator, and R669 and R684 pin the committed bytes."""
    saved = {path: path.read_bytes() for path in paths if path.exists()}
    try:
        yield
    finally:
        for path, data in saved.items():
            path.write_bytes(data)


class R668LinearBCalibrationTests(unittest.TestCase):
    # Pinned to the canonical committed bytes (LF; enforced by .gitattributes -text).
    # Earlier pins were taken from a non-canonical checkout and could not pass on a clean clone.
    EXPECTED_HASHES = {
        "A_lexicon": "7259f2c11c6db17fc57be880f6b33269f0a9d20da499beadb400154c994ca768",
        "A_names": "7292aa9065bff433fa01660974f1c32bee10b4acbde92b61b42d1b67e6a44391",
        "B_lexicon": "797fc72d44578fa3c6e21c3191cbf3514a929e563cfc7177c8941902330efdcf",
        "B_names": "047dffdb7c95a2907e71b24909c055fc3cb07773ea0029a33d573aefee528279",
    }

    def test_input_hash_anchors(self) -> None:
        observed = {name: r668.sha256_file(path) for name, path in r668.FILES.items()}
        self.assertEqual(observed, self.EXPECTED_HASHES)

    def test_name_tables_are_annotations_not_extra_samples(self) -> None:
        a = r668.load_digitization("A", r668.FILES["A_lexicon"], r668.FILES["A_names"])
        b = r668.load_digitization("B", r668.FILES["B_lexicon"], r668.FILES["B_names"])
        self.assertEqual((len(a.rows), len(a.names)), (3839, 1641))
        self.assertEqual((len(b.rows), len(b.names)), (4791, 1751))
        self.assertTrue(a.names <= a.rows.keys())
        self.assertTrue(b.names <= b.rows.keys())

    def test_overlap_audit_reproduces_inherited_anchors(self) -> None:
        a = r668.load_digitization("A", r668.FILES["A_lexicon"], r668.FILES["A_names"])
        b = r668.load_digitization("B", r668.FILES["B_lexicon"], r668.FILES["B_names"])
        audit = r668.overlap_audit(a, b)
        self.assertEqual(audit["lexicon"]["intersection"], 3615)
        self.assertEqual(audit["lexicon"]["union"], 5015)
        self.assertEqual(audit["name_slots"]["intersection"], 1339)
        self.assertEqual(audit["name_slots"]["union"], 2053)
        self.assertGreater(audit["lexicon"]["A_covered_by_B"], 0.94)

    def test_exact_word_is_never_primary_evidence(self) -> None:
        exact_only = r668.build_morph_index([("a", "ka")])
        relatives = r668.supporting_relatives(
            ("a", "ka"), frozenset({0}), ("a", "ka"), exact_only
        )
        self.assertEqual(relatives, set())

        with_derivative = r668.build_morph_index([("a", "ka"), ("a", "ka", "jo")])
        relatives = r668.supporting_relatives(
            ("a", "ka"), frozenset({0}), ("a", "ka"), with_derivative
        )
        self.assertEqual(relatives, {("a", "ka", "jo")})

    def test_global_mask_replaces_every_occurrence(self) -> None:
        reconstructed, positions = r668.replace_masked(("a", "ka", "a"), "a", "e")
        self.assertEqual(reconstructed, ("e", "ka", "e"))
        self.assertEqual(positions, frozenset({0, 2}))

    def test_masked_terminal_cannot_be_substituted_away(self) -> None:
        index = r668.build_morph_index([("e", "ka")])
        relatives = r668.supporting_relatives(
            ("a", "ka"), frozenset({0}), ("a", "ka"), index
        )
        self.assertEqual(relatives, set())

        # Changing an unmasked terminal is a permitted morphological relative.
        index = r668.build_morph_index([("a", "ke")])
        relatives = r668.supporting_relatives(
            ("a", "ka"), frozenset({0}), ("a", "ka"), index
        )
        self.assertEqual(relatives, {("a", "ke")})

    def test_context_and_value_splits_are_deterministic_and_disjoint(self) -> None:
        words = [f"a-{token}" for token in ("ka", "ke", "ki", "ko", "ku", "ma", "me", "mi", "mo", "mu")]
        discovery_1, validation_1 = r668.split_contexts("A_to_B", "a", words)
        discovery_2, validation_2 = r668.split_contexts("A_to_B", "a", list(reversed(words)))
        self.assertEqual(discovery_1, discovery_2)
        self.assertEqual(validation_1, validation_2)
        self.assertFalse(set(discovery_1) & set(validation_1))
        self.assertEqual(set(discovery_1) | set(validation_1), set(words))

    def test_full_deterministic_run_and_claim_firewall(self) -> None:
        with committed_outputs_kept(r668.OUT_TEXT, r668.OUT_JSON, r668.OUT_TSV):
            r668.main()
            payload = json.loads(r668.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual(payload["eligibility"]["n_candidate_values"], 61)
        self.assertEqual(len(payload["eligibility"]["development_values"]), 21)
        self.assertEqual(len(payload["eligibility"]["test_values"]), 40)
        self.assertEqual(payload["selected_threshold"], {"min_margin": 0.1, "min_support": 16})
        self.assertEqual(payload["threshold_selection"]["partition"], "development_only")
        self.assertEqual(payload["threshold_selection"]["test_values_consulted"], 0)
        self.assertEqual(payload["test_metrics"]["top1_correct"], 38)
        self.assertEqual(payload["test_metrics"]["accepted"], 38)
        self.assertEqual(payload["test_metrics"]["selective_correct"], 38)
        self.assertEqual(payload["result"], "POSITIVE_CONTROL_PASS")
        self.assertEqual(payload["claim_level"], "METHOD_CALIBRATION_ONLY")
        self.assertEqual(payload["simulations"], 10_000)
        self.assertTrue(payload["software"]["stdlib_only"])
        self.assertEqual(
            {name: item["sha256"] for name, item in payload["inputs"].items()},
            self.EXPECTED_HASHES,
        )
        self.assertTrue(any("not Linear A decipherment" in limit for limit in payload["limits"]))
        self.assertTrue(any("not independent corpora" in limit for limit in payload["limits"]))
        self.assertLessEqual(payload["nulls"]["permutation"]["p_top1_ge_observed"], 0.001)


if __name__ == "__main__":
    unittest.main()
