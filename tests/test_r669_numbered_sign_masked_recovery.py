from __future__ import annotations

import contextlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r669_la_numbered_sign_masked_recovery.py"
_spec = importlib.util.spec_from_file_location("r669_la_masked_recovery", SCRIPT)
assert _spec and _spec.loader
r669 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = r669
_spec.loader.exec_module(r669)


@contextlib.contextmanager
def committed_outputs_kept(*paths: Path):
    """main() rewrites the round's committed outputs in place. Put their committed bytes back afterwards: the report
    records its inputs' relative paths with the platform's separator, and R684 pins the committed bytes."""
    saved = {path: path.read_bytes() for path in paths if path.exists()}
    try:
        yield
    finally:
        for path, data in saved.items():
            path.write_bytes(data)


class R669LinearADeploymentTests(unittest.TestCase):
    # Pinned to the canonical committed bytes (LF; enforced by .gitattributes -text).
    # Earlier pins were taken from a non-canonical checkout and could not pass on a clean clone.
    EXPECTED_INPUT_HASHES = {
        "linear_a_baseline": "630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4",
        "r668_A_lexicon": "7259f2c11c6db17fc57be880f6b33269f0a9d20da499beadb400154c994ca768",
        "r668_A_names": "7292aa9065bff433fa01660974f1c32bee10b4acbde92b61b42d1b67e6a44391",
        "r668_B_lexicon": "797fc72d44578fa3c6e21c3191cbf3514a929e563cfc7177c8941902330efdcf",
        "r668_B_names": "047dffdb7c95a2907e71b24909c055fc3cb07773ea0029a33d573aefee528279",
        "r668_frozen_report": "dc3bef83735dd02fe11ffa3996f410d0321532fb8e725ec61080eac55539bdd4",
        "r668_procedure": "89cdffd799c1544eee5e6a5bb1fba76c90d4f5413c1bd84343b6c1f281593d75",
    }

    @classmethod
    def setUpClass(cls) -> None:
        # One complete deterministic execution supplies every later assertion.
        with committed_outputs_kept(r669.OUT_TEXT, r669.OUT_JSON, r669.OUT_TSV):
            r669.main()
            cls.payload = json.loads(r669.OUT_JSON.read_text(encoding="utf-8"))

    def test_input_hashes_and_frozen_r668_contract(self) -> None:
        observed = {
            name: item["sha256"] for name, item in self.payload["inputs"].items()
        }
        self.assertEqual(observed, self.EXPECTED_INPUT_HASHES)
        frozen = self.payload["frozen_r668"]
        self.assertEqual(frozen["result"], "POSITIVE_CONTROL_PASS")
        self.assertEqual(frozen["candidate_count"], 61)
        self.assertEqual(
            frozen["threshold"], {"min_margin": 0.1, "min_support": 16}
        )
        self.assertFalse(frozen["threshold_retuned_on_linear_a"])

    def test_physical_faces_collapse_without_series_damage(self) -> None:
        self.assertEqual(r669.physical_object_id("HT9a"), "HT9")
        self.assertEqual(r669.physical_object_id("HT9b"), "HT9")
        self.assertEqual(r669.physical_object_id("GO2r"), "GO2")
        self.assertEqual(r669.physical_object_id("GO2v"), "GO2")
        self.assertEqual(r669.physical_object_id("HT123+124a"), "HT123+124")
        self.assertEqual(r669.physical_object_id("HTWa1001"), "HTWa1001")

    def test_clean_word_filter_and_global_mask(self) -> None:
        candidates = frozenset(self.payload["frozen_r668"]["candidate_values"])
        self.assertEqual(
            r669.normalize_clean_la_word("DA-SI-*118", candidates),
            ("*118", ("da", "si", "*118")),
        )
        self.assertEqual(
            r669.normalize_clean_la_word("SU-PU₂-*188", candidates),
            None,  # pu2 is not one of the 61 frozen candidates
        )
        self.assertIsNone(r669.normalize_clean_la_word("*118", candidates))
        self.assertIsNone(r669.normalize_clean_la_word("*188+KU", candidates))
        self.assertIsNone(r669.normalize_clean_la_word("*188-*86", candidates))
        reconstructed, masked = r669.replace_target(
            ("*301", "*301"), "*301", "ma"
        )
        self.assertEqual(reconstructed, ("ma", "ma"))
        self.assertEqual(masked, frozenset({0, 1}))

    def test_exact_homograph_is_diagnostic_not_primary_support(self) -> None:
        r668 = r669.load_r668()
        digitization = r668.Digitization(
            label="X",
            rows={"a-ka": {"word": "a-ka"}},
            clean={"a-ka": ("a", "ka")},
            names=frozenset({"a-ka"}),
        )
        context = r669.LAContext(
            context_id="*999:test",
            target="*999",
            physical_object="OBJ1",
            form="*999-ka",
            tokens=("*999", "ka"),
            record_ids=("OBJ1a",),
            line_numbers=(1,),
            sites=("TEST",),
            supports=("Tablet",),
        )
        scored = r669.score_direction(
            r668, [context], "*999", ("a", "e"), digitization
        )
        self.assertEqual(scored["exact_counts"]["a"], 1)
        self.assertEqual(scored["exact_name_counts"]["a"], 1)
        self.assertEqual(scored["scores"]["a"], 0.0)
        self.assertEqual(scored["support_counts"]["a"], 0)

    def test_component_holdout_has_no_object_or_form_leakage(self) -> None:
        by_sign = {row["sign"]: row for row in self.payload["values"]}
        for target in self.payload["searched_signs"]:
            split = by_sign[target]["split"]
            self.assertEqual(split["object_overlap"], 0)
            self.assertEqual(split["form_overlap"], 0)

    def test_exhaustive_population_and_primary_anchors(self) -> None:
        self.assertEqual(self.payload["corpus_audit"]["baseline_records"], 1721)
        self.assertEqual(self.payload["corpus_audit"]["raw_numbered_sign_types"], 130)
        self.assertEqual(self.payload["corpus_audit"]["clean_context_tuples"], 169)
        self.assertFalse(self.payload["corpus_audit"]["translatedWords_read"])
        eligible = [row for row in self.payload["inventory"] if row["eligible"]]
        self.assertEqual(len(eligible), 22)
        self.assertEqual(len(self.payload["searched_signs"]), 22)
        expected = {
            "*118": (14, 10, 14, "ko", 4, "UNDERPOWERED_FROZEN_SUPPORT_ABSTAIN"),
            "*301": (32, 20, 32, "ma", 11, "UNDERPOWERED_FROZEN_SUPPORT_ABSTAIN"),
            "*306": (9, 6, 9, "a", 5, "UNDERPOWERED_FROZEN_SUPPORT_ABSTAIN"),
            "*314": (5, 5, 5, "a", 3, "UNDERPOWERED_FROZEN_SUPPORT_ABSTAIN"),
            "*47": (5, 5, 4, "ki", 3, "UNDERPOWERED_FROZEN_SUPPORT_ABSTAIN"),
        }
        for sign, anchor in expected.items():
            record = self.payload["primary_results"][sign]
            observed = (
                record["contexts"],
                record["forms"],
                record["physical_objects"],
                record["top_candidate"],
                record["frozen_min_direction_support"],
                record["decision"],
            )
            self.assertEqual(observed, anchor)

    def test_look_elsewhere_family_and_claim_firewall(self) -> None:
        family = self.payload["multiplicity"]
        self.assertEqual(family["searched_signs"], 22)
        self.assertEqual(family["candidates_per_sign"], 61)
        self.assertEqual(family["candidate_tests"], 22 * 61)
        self.assertEqual(family["sign_max_tests"], 22)
        self.assertGreater(family["minimum_candidate_holm_p"], 0.05)
        self.assertGreater(family["minimum_sign_max_holm_p"], 0.05)
        self.assertEqual(self.payload["result"], "NO_PROVISIONAL_VALUE_CANDIDATE")
        self.assertEqual(
            self.payload["claim_ceiling"],
            "PROVISIONAL_PHONETIC_FEATURE_OR_VALUE_ONLY_NEVER_READ",
        )
        self.assertFalse(self.payload["corpus_mutation"])
        self.assertTrue(
            all(
                record["claim_level"] == "OPAQUE_VALUE_ABSTAIN"
                and record["decision"].endswith("ABSTAIN")
                and not record["corpus_mutation"]
                for record in self.payload["values"]
            )
        )


if __name__ == "__main__":
    unittest.main()
