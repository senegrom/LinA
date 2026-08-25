from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r680_display_span_provenance.py"
SPEC = importlib.util.spec_from_file_location("r680_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R680 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R680
SPEC.loader.exec_module(R680)


class R680DisplaySpanProvenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.edition, cls.audit, cls.rows = R680.evaluate()

    def test_complete_exactly_one_span_coverage(self) -> None:
        self.assertEqual(self.audit["population"], {
            "eligible_display_slots": 897,
            "physical_lines": 3913,
            "r674_cleared_lines": 849,
            "records": 1721,
            "structural_slots": 5290,
        })
        self.assertEqual(self.audit["coverage"]["linked_slots"], 897)
        self.assertEqual(self.audit["coverage"]["linked_lines"], 849)
        self.assertEqual(self.audit["coverage"]["unlinked_eligible_slots"], 0)
        slots = [
            slot
            for record in self.edition["records"]
            for line in record["lines"]
            for slot in line["structural_frame"]["slots"]
        ]
        self.assertEqual(len(slots), 5290)
        self.assertTrue(all("display_source_refs" in slot for slot in slots))
        self.assertEqual(sum(bool(slot["display_source_refs"]) for slot in slots), 897)
        self.assertTrue(all(len(slot["display_source_refs"]) <= 1 for slot in slots))

    def test_fixed_rule_and_relation_counts(self) -> None:
        self.assertEqual(self.audit["coverage"]["mapping_rule_counts"], {
            "COMPOUND_COMPONENT_TOKEN": 9,
            "CONVENTIONAL_TOKEN_FAMILY": 546,
            "EXACT_TOKEN_IDENTITY": 259,
            "HOST_TOKEN_INVERSE_DISPLAY_NORMALIZATION": 28,
            "REGISTERED_OPERATOR_TOKEN": 55,
        })
        self.assertEqual(
            self.audit["coverage"]["span_relation_counts"],
            {"COMPONENT_OF": 9, "WHOLE_TOKEN": 888},
        )
        self.assertEqual(
            self.audit["coverage"]["resolution_counts"],
            {"ORDINAL_BIJECTION": 2, "UNIQUE": 895},
        )

    def test_repeated_wine_is_an_ordinal_bijection(self) -> None:
        rows = [
            row for row in self.rows
            if row["inscription_id"] == "CRZg3"
            and row["line_no"] == "1"
            and row["display_surface"] == "WINE"
        ]
        self.assertEqual(len(rows), 2)
        self.assertEqual(
            [(row["transliteration_token"], row["ordinal_in_group_1based"])
             for row in rows],
            [("VIN", "1"), ("VIN+RA", "2")],
        )
        self.assertEqual({row["resolution"] for row in rows}, {"ORDINAL_BIJECTION"})
        self.assertEqual({row["group_size"] for row in rows}, {"2"})
        self.assertEqual(len({row["token_index_1based"] for row in rows}), 2)

    def test_nine_compound_components_share_but_do_not_duplicate_spans(self) -> None:
        components = [
            row for row in self.rows
            if row["mapping_rule"] == "COMPOUND_COMPONENT_TOKEN"
        ]
        self.assertEqual(len(components), 9)
        for component in components:
            self.assertEqual(component["span_relation"], "COMPONENT_OF")
            sign = component["display_surface"].rsplit(" ", 1)[-1]
            self.assertTrue(component["transliteration_token"].endswith("+" + sign))
            whole = [
                row for row in self.rows
                if row["inscription_id"] == component["inscription_id"]
                and row["line_no"] == component["line_no"]
                and row["token_index_1based"] == component["token_index_1based"]
                and row["display_surface"] == "PERSONNEL"
                and row["span_relation"] == "WHOLE_TOKEN"
            ]
            self.assertEqual(len(whole), 1)

        by_span = defaultdict(list)
        for row in self.rows:
            by_span[(row["inscription_id"], row["baseline_word_index_0based"])].append(row)
        shared = {key: group for key, group in by_span.items() if len(group) > 1}
        self.assertEqual(len(by_span), 888)
        self.assertEqual(len(shared), 9)
        for group in shared.values():
            self.assertEqual(len(group), 2)
            self.assertEqual(
                {row["span_relation"] for row in group},
                {"WHOLE_TOKEN", "COMPONENT_OF"},
            )
            whole = [row for row in group if row["span_relation"] == "WHOLE_TOKEN"]
            component = [row for row in group if row["span_relation"] == "COMPONENT_OF"]
            self.assertEqual(len(whole), 1)
            self.assertEqual(whole[0]["display_surface"], "PERSONNEL")
            self.assertEqual(len(component), 1)
            self.assertEqual(component[0]["mapping_rule"], "COMPOUND_COMPONENT_TOKEN")

    def test_r678_line_keys_and_raw_baseline_tokens_match_exactly(self) -> None:
        row_keys = {
            (row["inscription_id"], row["line_no"])
            for row in self.rows
        }
        self.assertEqual(row_keys, R680.r678_lexical_line_keys())
        self.assertEqual(len(row_keys), 849)
        raw = R680.load_json(R680.RAW_BASELINE)
        for row in self.rows:
            self.assertEqual(
                str(raw[row["inscription_id"]]["transliteratedWords"][
                    int(row["baseline_word_index_0based"])
                ]),
                row["transliteration_token"],
            )
        coverage = self.audit["coverage"]
        self.assertTrue(coverage["r678_lexical_line_keys_match_exactly"])
        self.assertEqual(coverage["raw_baseline_token_matches"], 897)
        self.assertEqual(coverage["raw_baseline_token_mismatches"], 0)

    def test_target_ref_status_counts_retire_line_level_presence(self) -> None:
        source = self.audit["source_comparison"]
        self.assertEqual(source["status_counts"], {
            "ALIGNED_BOUNDARY_SPAN_REVIEW": 3,
            "ALIGNED_EXACT_SIGN_SEQUENCE": 91,
            "BASELINE_ONLY_NOT_ASSESSED": 662,
            "NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED": 93,
            "VARIANT_REVIEW": 48,
        })
        self.assertEqual(
            source["line_level_event_id_slots_retired_as_status_endpoint"], 804
        )
        self.assertEqual(source["target_ref_event_slots"], 804)
        self.assertEqual(source["exclusive_match_kind_counts"], {
            "BOUNDARY_SPAN": 3,
            "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN": 1,
            "NONE": 93,
            "WHOLE_TOKEN": 800,
        })
        self.assertEqual(source["pure_whole_token_event_slots"], 800)
        self.assertEqual(source["pure_boundary_span_event_slots"], 3)
        self.assertEqual(
            source["mixed_whole_token_and_boundary_span_event_slots"], 1
        )
        self.assertEqual(source["any_whole_token_event_slots"], 801)
        self.assertEqual(source["any_boundary_span_event_slots"], 4)
        self.assertEqual(source["no_line_event_slots"], 93)
        self.assertEqual(source["line_events_but_no_target_ref_match_slots"], 0)
        self.assertTrue(source["line_level_presence_is_not_token_specific"])
        self.assertEqual(
            source["exact_status_source_pair_count_distribution"],
            {"1": 2, "2": 89},
        )

    def test_every_attached_event_matches_exact_document_and_word_index(self) -> None:
        events = R680.event_map(R680.load_json(R680.R664_REPORT))
        for row in self.rows:
            event_ids = row["r664_event_ids"].split("|") if row["r664_event_ids"] else []
            pairs = sorted({events[event_id]["source_pair"] for event_id in event_ids})
            self.assertEqual(int(row["r664_source_pair_count"]), len(pairs))
            self.assertEqual(row["r664_source_pairs"], "|".join(pairs))
            expected_match_kinds = []
            for event_id in event_ids:
                event = events[event_id]
                self.assertTrue(any(
                    str(ref.get("doc", "")) == row["inscription_id"]
                    and str(ref.get("word_index")) == row["baseline_word_index_0based"]
                    for ref in event.get("baseline_refs", [])
                ))
                boundary_match = (
                    event.get("operation") in R680.BOUNDARY_OPERATIONS
                    and len(event.get("baseline_refs", [])) > 1
                )
                if boundary_match:
                    self.assertIn(event.get("operation"), R680.BOUNDARY_OPERATIONS)
                    expected_match_kinds.append("BOUNDARY_SPAN")
                else:
                    self.assertEqual(
                        event.get("baseline_surface"),
                        row["transliteration_token"],
                    )
                    expected_match_kinds.append("WHOLE_TOKEN")
            self.assertEqual(
                row["r664_event_match_kinds"], "|".join(expected_match_kinds)
            )
            status = row["r664_comparison_status"]
            operations = {events[event_id]["operation"] for event_id in event_ids}
            if status == "NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED":
                self.assertFalse(event_ids)
                self.assertEqual(row["r664_span_match_kind"], "NONE")
            elif status == "BASELINE_ONLY_NOT_ASSESSED":
                self.assertTrue(event_ids)
                self.assertEqual(operations, {"BASELINE_ONLY"})
                self.assertEqual(row["r664_span_match_kind"], "WHOLE_TOKEN")
            elif status == "ALIGNED_BOUNDARY_SPAN_REVIEW":
                self.assertTrue(operations <= R680.BOUNDARY_OPERATIONS)
                self.assertTrue(operations)
                self.assertEqual(row["r664_span_match_kind"], "BOUNDARY_SPAN")
                self.assertTrue(all(
                    len(events[event_id].get("baseline_refs", [])) > 1
                    for event_id in event_ids
                ))
            elif status == "ALIGNED_EXACT_SIGN_SEQUENCE":
                self.assertEqual(operations, {"EXACT"})
                self.assertEqual(row["r664_span_match_kind"], "WHOLE_TOKEN")
            elif status == "VARIANT_REVIEW":
                self.assertIn("SIGN_SUBSTITUTION", operations)
                self.assertIn(row["r664_span_match_kind"], {
                    "WHOLE_TOKEN",
                    "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN",
                })
            else:  # pragma: no cover - closed status contract
                self.fail(f"unknown comparison status: {status}")

    def test_join_boundary_positive_controls_remain_review_only(self) -> None:
        controls = {
            ("HT9a", "9", "KU-RO"): 2,
            ("ARKH2", "2", "*131B"): 2,
            ("PEZg6", "1", "TE"): 1,
        }
        for key, pair_count in controls.items():
            matches = [
                row for row in self.rows
                if (
                    row["inscription_id"], row["line_no"],
                    row["transliteration_token"],
                ) == key
            ]
            self.assertEqual(len(matches), 1)
            row = matches[0]
            self.assertEqual(
                row["r664_comparison_status"],
                "ALIGNED_BOUNDARY_SPAN_REVIEW",
            )
            self.assertEqual(row["r664_span_match_kind"], "BOUNDARY_SPAN")
            self.assertEqual(int(row["r664_source_pair_count"]), pair_count)
            self.assertTrue(row["r664_event_ids"])

        matches = [
            row for row in self.rows
            if row["inscription_id"] == "ZA4a"
            and row["line_no"] == "4"
            and row["transliteration_token"] == "SE"
        ]
        self.assertEqual(len(matches), 1)
        row = matches[0]
        self.assertEqual(row["r664_comparison_status"], "VARIANT_REVIEW")
        self.assertEqual(
            row["r664_span_match_kind"],
            "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN",
        )
        self.assertEqual(
            row["r664_event_ids"],
            "R664-E006137|R664-E006149",
        )
        self.assertEqual(
            row["r664_event_match_kinds"],
            "WHOLE_TOKEN|BOUNDARY_SPAN",
        )

    def test_repeated_identical_surface_events_cannot_cross_contaminate(self) -> None:
        line = {"diplomatic": {"source_critical_event_ids": ["E1", "E2"]}}
        events = {
            "E1": {
                "event_id": "E1",
                "left_layer": "lineara_baseline",
                "right_layer": "sigla_current",
                "baseline_surface": "VIN",
                "left_surface": "VIN",
                "right_surface": "VIN",
                "baseline_refs": [{"doc": "SYN", "word_index": 10}],
                "operation": "EXACT",
                "evidence_grade": "EXACT_SIGN_SEQUENCE",
            },
            "E2": {
                "event_id": "E2",
                "left_layer": "lineara_baseline",
                "right_layer": "sigla_current",
                "baseline_surface": "VIN",
                "left_surface": "VIN",
                "right_surface": "VIR",
                "baseline_refs": [{"doc": "SYN", "word_index": 11}],
                "operation": "SIGN_SUBSTITUTION",
                "evidence_grade": "SIGN_CONFLICT",
            },
        }
        first = R680.relevant_events(
            line, "VIN", events, inscription_id="SYN", baseline_word_index=10
        )
        second = R680.relevant_events(
            line, "VIN", events, inscription_id="SYN", baseline_word_index=11
        )
        self.assertEqual([event["event_id"] for event in first], ["E1"])
        self.assertEqual([event["event_id"] for event in second], ["E2"])
        self.assertEqual(R680.comparison_status(first), "ALIGNED_EXACT_SIGN_SEQUENCE")
        self.assertEqual(R680.comparison_status(second), "VARIANT_REVIEW")

    def test_additive_projection_and_lexical_firewall(self) -> None:
        projection = self.audit["r678_additive_projection"]
        self.assertTrue(projection["preserved"])
        self.assertEqual(
            projection["r678_sha256_before"],
            projection["r678_sha256_after_removing_r680_fields"],
        )
        self.assertNotEqual(
            projection["r678_sha256_before"], projection["r680_augmented_sha256"]
        )
        self.assertEqual(self.audit["lexical_firewall"], {
            "display_refs_count_as_lexical_evidence": False,
            "lexical_semantics_counts": {"NONE": 3913},
            "typed_lexical_evidence_refs": 0,
        })
        self.assertEqual(self.audit["hypotheses"], {"enabled": 0, "total": 610})
        self.assertEqual(self.audit["invariants"]["semantic_mutations"], 0)

    def test_checked_outputs_match_rebuild_exactly(self) -> None:
        self.assertEqual(
            (REPO / "reports/r680/display_span_provenance_audit.json").read_bytes(),
            R680.canonical_json_bytes(self.audit),
        )
        self.assertEqual(
            (REPO / "reports/r680/display_span_provenance.tsv").read_bytes(),
            R680.ledger_bytes(self.rows),
        )
        self.assertEqual(
            (REPO / "analysis/r680_display_span_provenance_results.txt").read_text(
                encoding="utf-8"
            ),
            R680.results_text(self.audit),
        )

    def test_second_rebuild_is_deterministic(self) -> None:
        _, audit, rows = R680.evaluate()
        self.assertEqual(R680.canonical_hash(audit), R680.canonical_hash(self.audit))
        self.assertEqual(R680.ledger_bytes(rows), R680.ledger_bytes(self.rows))


if __name__ == "__main__":
    unittest.main()
