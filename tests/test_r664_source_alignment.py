from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r664_source_critical_alignment.py"
REPORT = REPO / "reports/r664/source_critical_alignment.json"
EVENTS = REPO / "reports/r664/alignment_events.tsv"

_spec = importlib.util.spec_from_file_location("r664_source_alignment", SCRIPT)
assert _spec and _spec.loader
r664 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = r664
_spec.loader.exec_module(r664)


def all_events(apparatus: dict) -> list[dict]:
    return [event for document in apparatus["documents"]
            for field in ("alignments", "source_change_alignments")
            for event in document[field]]


class R664SourceAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.apparatus = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.events = all_events(cls.apparatus)

    def test_full_current_marshal_population_is_reachable(self) -> None:
        decoded = r664.decode_sigla()
        self.assertEqual(decoded["sign_objects"], 2531)
        self.assertEqual(decoded["data_objects"], 54614)
        self.assertEqual(decoded["map_documents"], 772)
        self.assertEqual(decoded["all_occurrences"], 4942)
        self.assertEqual(decoded["word_occurrences"], 3286)
        self.assertGreater(decoded["word_occurrences"], 0)

    def test_report_locks_declared_and_observed_populations(self) -> None:
        summary = self.apparatus["summary"]
        self.assertEqual(self.apparatus["schema_version"], "1.1")
        self.assertEqual(summary["baseline_records"], 1721)
        self.assertEqual(summary["sigla_current_map_documents"], 772)
        self.assertEqual(summary["sigla_current_all_sign_occurrences"], 4942)
        self.assertEqual(summary["sigla_current_word_assigned_occurrences"], 3286)
        self.assertEqual(summary["sigla_document_like_string_diagnostic"], 764)
        self.assertEqual(summary["sigla_provenance_claim_documents"], 802)
        self.assertEqual(summary["sigla_provenance_claim_sign_attestations"], 5144)
        self.assertEqual(summary["sigla_claim_observation_status"],
                         "UNRESOLVED_SNAPSHOT_MISMATCH")
        self.assertEqual(summary["zolden_document_rows"], 748)
        self.assertEqual(summary["zolden_sign_rows"], 3174)
        self.assertEqual(summary["r636_overlay_rows"], 18)
        self.assertEqual(summary["r647_gap_overlay_rows"], 7)
        self.assertEqual(summary["rila_s1_crosswalk_rows"], 0)

    def test_rila_s1_is_explicitly_missing_for_every_artifact(self) -> None:
        documents = self.apparatus["documents"]
        self.assertEqual(len(documents), 1621)
        self.assertTrue(all(document["rila_s1"]["status"] ==
                            "MISSING_WITNESS" for document in documents))
        self.assertTrue(all(document["rila_s1"]["witness"] is None
                            for document in documents))

    def test_ht9a_current_join_is_boundary_not_sign_conflict(self) -> None:
        joins = [event for event in self.events
                 if event["artifact_id"] == "HT9"
                 and event["source_pair"] ==
                 "lineara_baseline__sigla_current"
                 and event["operation"] == "JOIN_IN_SOURCE"]
        self.assertEqual(len(joins), 1)
        event = joins[0]
        expected = ["AB008", "AB026", "AB081", "AB002"]
        self.assertEqual(event["left_signs_effective"], expected)
        self.assertEqual(event["right_signs"], expected)
        self.assertEqual(event["left_surface"], "A-RU + KU-RO")
        self.assertEqual(event["right_surface"], "A-RU-KU-RO")
        self.assertEqual([ref["doc"] for ref in event["baseline_refs"]],
                         ["HT9a", "HT9a"])

    def test_line_coordinate_conventions_are_explicit_and_consistent(self) -> None:
        for event in self.events:
            for side in ("left_refs", "right_refs"):
                for ref in event[side]:
                    if ref["line_index"] is None:
                        self.assertIsNone(ref["line_no"])
                    else:
                        self.assertEqual(ref["line_no"],
                                         ref["line_index"] + 1)
                    self.assertEqual(
                        ref["physical_line_nos"],
                        [value + 1 for value in ref["physical_line_indexes"]],
                    )
        ht9_join = next(event for event in self.events
                        if event["artifact_id"] == "HT9"
                        and event["source_pair"] ==
                        "lineara_baseline__sigla_current"
                        and event["operation"] == "JOIN_IN_SOURCE")
        self.assertEqual(ht9_join["baseline_refs"][0]["line_index"], 7)
        self.assertEqual(ht9_join["baseline_refs"][0]["line_no"], 8)
        self.assertEqual(
            ht9_join["baseline_refs"][0]["physical_line_indexes"], [4])
        self.assertEqual(
            ht9_join["baseline_refs"][0]["physical_line_nos"], [5])

    def test_all_named_ab21_ab22_overlays_remain_traceable(self) -> None:
        expected = {row["correction_id"]
                    for row in r664.load_tsv(r664.AB_OVERLAY)}
        observed = {overlay for event in self.events
                    for overlay in event["overlay_ids"]}
        self.assertEqual(len(expected), 18)
        self.assertEqual(observed, expected)

    def test_direct_current_zolden_events_are_generic_and_pairwise_counted(self) -> None:
        direct = [event for event in self.events
                  if event["source_pair"] ==
                  "sigla_current__zolden_derived"]
        pair = self.apparatus["summary"]["pairwise"][
            "sigla_current__zolden_derived"]
        self.assertEqual(len(direct), 1279)
        self.assertEqual(pair["alignment_events"], 1279)
        self.assertEqual(pair["comparable_events"], 1175)
        self.assertEqual(pair["event_counts"]["EXACT"], 1062)
        self.assertEqual(pair["event_counts"]["SIGN_SUBSTITUTION"], 113)
        self.assertTrue(all(event["left_layer"] == "sigla_current"
                            and event["right_layer"] == "zolden_derived"
                            for event in direct))
        forbidden = {"baseline_refs", "baseline_surface",
                     "baseline_signs_raw", "baseline_signs_effective"}
        self.assertTrue(all(forbidden.isdisjoint(event) for event in direct))

    def test_tsv_is_complete_and_uses_generic_columns(self) -> None:
        with EVENTS.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual(len(rows), len(self.events))
        self.assertIn("left_refs", rows[0])
        self.assertIn("right_refs", rows[0])
        direct = next(row for row in rows if row["source_pair"] ==
                      "sigla_current__zolden_derived")
        self.assertEqual(direct["baseline_refs"], "")

    def test_split_join_requires_exact_concatenation(self) -> None:
        def word(surface: str, signs: list[str]) -> dict:
            return {"source_doc": "T1", "word_index": 0,
                    "surface": surface, "signs": signs, "damage": False}

        left = [word("A-RU", ["AB008", "AB026"]),
                word("KU-RO", ["AB081", "AB002"])]
        right = [word("A-RU-KU-RO",
                      ["AB008", "AB026", "AB081", "AB002"])]
        aligned = r664.align_words(left, right)
        self.assertEqual(len(aligned), 1)
        self.assertEqual(r664.event_kind(*aligned[0]), "JOIN_IN_SOURCE")
        right[0]["signs"][-1] = "AB003"
        self.assertNotEqual(r664.event_kind(left, right), "JOIN_IN_SOURCE")


if __name__ == "__main__":
    unittest.main()
