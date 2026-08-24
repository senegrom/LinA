from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r675_sigla_snapshot_mismatch_audit.py"
REPORT = REPO / "reports/r675/sigla_snapshot_mismatch_audit.json"
DELTA = REPO / "reports/r675/snapshot_delta_candidates.tsv"

_spec = importlib.util.spec_from_file_location("r675_snapshot_audit", SCRIPT)
assert _spec and _spec.loader
r675 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = r675
_spec.loader.exec_module(r675)


class R675SiglaSnapshotMismatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_diagnosis_is_two_snapshots_not_decoder_undercount(self) -> None:
        diagnosis = self.report["diagnosis"]
        self.assertEqual(diagnosis["status"], "HISTORICAL_SNAPSHOT_SUPERSEDED")
        self.assertFalse(diagnosis["decoder_or_frontend_undercount"])
        self.assertEqual(
            diagnosis["delta_membership_status"],
            "PARTIALLY_LOCALISED_NOT_RECONSTRUCTED",
        )
        self.assertEqual(diagnosis["translation_or_value_promotions"], 0)

    def test_current_marshal_is_structurally_exhausted(self) -> None:
        current = self.report["current_committed_witness"]
        self.assertEqual(current["map"]["nodes"], 772)
        self.assertEqual(current["map"]["unique_raw_keys"], 772)
        self.assertEqual(current["map"]["unique_option_objects"], 772)
        self.assertEqual(current["map"]["unique_document_objects"], 772)
        self.assertEqual(current["map"]["metadata_key_mismatches"], [])
        self.assertEqual(current["attestations"]["canonical_total"], 4942)
        self.assertEqual(current["attestations"]["unique_canonical_objects"], 4942)
        self.assertEqual(current["attestations"]["word_assigned"], 3286)
        self.assertEqual(current["attestations"]["nonword_or_ungrouped"], 1656)
        self.assertTrue(all(current["decoder_exhaustion"][key] for key in (
            "all_declared_objects_decoded",
            "both_payloads_consumed_to_eof",
            "all_map_nodes_reached",
            "all_canonical_attestations_counted",
        )))

    def test_byte_hashes_and_logical_hash_scopes_are_separate(self) -> None:
        current = self.report["current_committed_witness"]
        historical = self.report["historical_snapshot_claim"]
        self.assertEqual(
            current["tracked_canonical_sha256"],
            "22902491c4edee9ebf7fb91edde8813c77c6d30237dff66a014b507fdf46f8e8",
        )
        self.assertEqual(
            current["tracked_canonical_git_blob_sha1"], r675.LINA_TRACKED_BLOB)
        normalisation = current["transport_newline_normalisation"]
        self.assertEqual(
            normalisation["policy"],
            "STRIP_TRAILING_CR_LF_BYTES_THEN_APPEND_ONE_LF",
        )
        self.assertEqual(
            normalisation["scope"], "OUTSIDE_EMBEDDED_MARSHAL_LITERALS")
        self.assertFalse(normalisation["marshal_payload_affected"])
        self.assertNotIn("local_hydrated_sha256", current)
        self.assertNotIn("local_hydrated_bytes", current)
        self.assertNotIn("local_trailing_lf_count", current)
        self.assertEqual(
            historical["raw_database_sha256"],
            "cc624f148fd84c94fd2910b0adf92ecace25f52f9175664122bdf8384a8f1b9d",
        )
        self.assertEqual(
            historical["generated_sigla_corpus_sha256"],
            "7e2157090b847a1bafccd2a7465babd8a9c9b4f7de5b28ce22ecf9ce3f5106b8",
        )
        self.assertNotEqual(
            historical["raw_database_sha256"],
            historical["generated_sigla_corpus_sha256"],
        )

    def test_terminal_transport_variants_canonicalise_identically(self) -> None:
        source = r675.SIGLA_DB.read_bytes()
        canonical = r675.canonicalise_terminal_newlines(source)
        stem = canonical.rstrip(b"\r\n")
        for variant in (
            stem,
            stem + b"\n",
            stem + b"\n\n",
            stem + b"\r\n",
            stem + b"\r\n\r\n",
        ):
            with self.subTest(suffix=variant[len(stem):]):
                self.assertEqual(
                    r675.canonicalise_terminal_newlines(variant), canonical)
        self.assertEqual(r675.sha256_bytes(canonical), self.report[
            "current_committed_witness"]["tracked_canonical_sha256"])

    def test_same_count_semantics_reproduce_aggregate_delta(self) -> None:
        current = self.report["current_committed_witness"]["attestations"]
        self.assertEqual(
            (current["confident"], current["doubtful"],
             current["unreadable_or_unclassified"], current["erasures"],
             current["ghosts"]),
            (4540, 44, 358, 100, 7),
        )
        self.assertEqual(
            self.report["aggregate_historical_minus_current"],
            {"documents": 30, "attestations": 202, "confident": 172,
             "doubtful": 0, "unreadable_or_unclassified": 30,
             "erasures": 4, "ghosts": 0},
        )

    def test_history_negative_is_explicit_and_bounded(self) -> None:
        history = self.report["repository_history"]
        source = self.report["historical_snapshot_claim"]["primary_source"]
        self.assertEqual(history["history_window"]["commits_checked"], 100)
        self.assertTrue(history["r636_commit_inside_checked_window"])
        self.assertEqual(
            history["distinct_git_blobs_in_100_commit_window"],
            [r675.LINA_TRACKED_BLOB],
        )
        self.assertFalse(history["claimed_cc624_payload_committed_at_tracked_path"])
        self.assertEqual(len(source["public_commits_checked"]), 7)
        self.assertFalse(source["raw_database_path_present_in_any_checked_commit"])
        self.assertFalse(source["generated_corpus_path_present_in_any_checked_commit"])

    def test_partial_localisation_never_claims_exact_diff(self) -> None:
        derived = self.report["derived_document_localisation"]
        self.assertEqual(derived["zolden_only_documents"], 30)
        self.assertEqual(derived["zolden_only_registered_release_faces"], 29)
        self.assertEqual(derived["zolden_only_other_ids"], ["PE 6"])
        self.assertEqual(derived["zolden_word_sign_rows_on_zolden_only_ids"], 140)
        self.assertEqual(derived["unaccounted_if_nested_addition_model"], 62)
        self.assertFalse(derived["exact_historical_delta_reconstructed"])
        with DELTA.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual(len(rows), 30)
        self.assertEqual(
            sum(row["registered_2026_release_face"] == "true" for row in rows),
            29,
        )
        self.assertEqual(
            [row["document_id"] for row in rows
             if row["registered_2026_release_face"] == "false"],
            ["PE 6"],
        )


if __name__ == "__main__":
    unittest.main()
