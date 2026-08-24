from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r666_section_scope_model.py"
_spec = importlib.util.spec_from_file_location("r666_scope", SCRIPT)
assert _spec and _spec.loader
r666 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = r666
_spec.loader.exec_module(r666)


def line(no: int, old: str, translation: str = "") -> dict:
    return {
        "line_no": no,
        "old": old,
        "translation": translation,
        "confidence": "MEDIUM",
        "speculative_items": [],
        "opaque_items": [],
    }


class R666ScopeModelTests(unittest.TestCase):
    def test_boundary_detection_is_conservative(self) -> None:
        self.assertEqual(
            r666.line_features("X1", line(1, "——(rule)")).barrier_kind, "RULE"
        )
        self.assertEqual(
            r666.line_features("X1", line(1, "GRAND-TOTAL 10")).barrier_kind,
            "TOTAL_CLOSE",
        )
        self.assertEqual(
            r666.line_features(
                "X1", line(1, "{header: toponym-or-operator, unresolved | r544} ·")
            ).barrier_kind,
            "SECTION_HEADER",
        )
        self.assertEqual(
            r666.line_features("X1", line(1, "· ·")).barrier_kind,
            "DIVIDER_ONLY",
        )
        self.assertEqual(
            r666.line_features("X1", line(1, "[[A-KU]] 2")).barrier_kind,
            "UNCERTAIN_TEXT",
        )

    def test_rule_resets_entity_and_rule_never_inherits(self) -> None:
        record = {
            "inscription_id": "HT9b",
            "lines": [
                line(1, "{PN: WA-JA-PI}"),
                line(2, "——(rule)", "Further entry for WA-JA-PI: [rule]."),
                line(3, "OIL 2", "Further entry for WA-JA-PI: 2 units of oil."),
            ],
        }
        walked = r666.walk_record(record)
        self.assertFalse(walked[1]["entity_candidate"])
        self.assertEqual(walked[2]["pre_entity"], None)
        audited, counts = r666.audit_further_entries([record])
        self.assertEqual(len(audited), 2)
        self.assertEqual(counts["ON_RULE_BOUNDARY"], 1)
        self.assertEqual(counts["NO_UNIQUE_ACTIVE_ENTITY"], 1)

    def test_multiple_entities_do_not_choose_last(self) -> None:
        record = {
            "inscription_id": "HT96a",
            "lines": [
                line(1, "{PN: KU-MA-RO} · {PN: TE-NI} 20"),
                line(2, "FIGS 2", "Further entry for TE-NI: 2 units of figs."),
            ],
        }
        walked = r666.walk_record(record)
        self.assertEqual(walked[1]["pre_entity"], None)
        audited, counts = r666.audit_further_entries([record])
        self.assertEqual(counts["NO_UNIQUE_ACTIVE_ENTITY"], 1)
        self.assertEqual(audited[0]["r666_action"], "REMOVE_ENTITY_ATTACHMENT")

    def test_immediate_clean_line_is_candidate_not_assertion(self) -> None:
        record = {
            "inscription_id": "HT2",
            "lines": [
                line(1, "{PN: A-KA-RU} · OIL(+U) 20"),
                line(2, "OIL(+A) 17", "Further entry for A-KA-RU: 17 units of oil."),
                line(3, "OIL(+E) 3", "Further entry for A-KA-RU: 3 units of oil."),
            ],
        }
        audited, counts = r666.audit_further_entries([record])
        self.assertEqual(counts["STRUCTURALLY_COMPATIBLE_CANDIDATE"], 1)
        self.assertEqual(counts["DISTANCE_EXCEEDS_PRIMARY_LIMIT"], 1)
        self.assertEqual(
            audited[0]["r666_action"], "CANDIDATE_ONLY_UNTIL_ROLE_GATE_PASSES"
        )

    def test_physical_object_split_has_no_face_leakage(self) -> None:
        self.assertEqual(r666.physical_object_id("HT9a"), "HT9")
        self.assertEqual(r666.physical_object_id("HT9b"), "HT9")
        self.assertEqual(r666.physical_object_id("GO2r"), "GO2")
        self.assertEqual(r666.physical_object_id("GO2v"), "GO2")
        self.assertEqual(r666.physical_object_id("HTWa1001"), "HTWa1001")
        self.assertEqual(
            r666.split_for_object(r666.physical_object_id("HT9a")),
            r666.split_for_object(r666.physical_object_id("HT9b")),
        )

    def test_masked_anchor_harness_and_outputs(self) -> None:
        interpretive = {
            "records": [
                {
                    "inscription_id": "HT1a",
                    "lines": [
                        line(1, "{PN: A-KA-RU} GRAIN 1"),
                        line(2, "{PN: A-KA-RU} GRAIN 2"),
                        line(3, "——(rule)"),
                        line(4, "{PN: A-KA-RU} OIL 3"),
                    ],
                }
            ]
        }
        corpus = {
            "HT1a": {
                "support": "Tablet",
                "transliteratedWords": ["A-KA-RU", "—"],
            }
        }
        entity = r666.masked_anchor_predictions(
            interpretive["records"], corpus, "ENTITY_SLOT"
        )
        commodity = r666.masked_anchor_predictions(
            interpretive["records"], corpus, "COMMODITY"
        )
        self.assertEqual(len(entity), 1)
        self.assertTrue(entity[0].exact)
        self.assertEqual(entity[0].distance, 1)
        self.assertEqual(len(commodity), 1)
        self.assertTrue(commodity[0].exact)

        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            root = Path(tmp)
            input_path = root / "input.json"
            corpus_path = root / "corpus.json"
            input_path.write_text(json.dumps(interpretive), encoding="utf-8")
            corpus_path.write_text(json.dumps(corpus), encoding="utf-8")
            summary = r666.generate(
                input_path,
                corpus_path,
                root / "results.txt",
                root / "reports",
            )
            self.assertEqual(summary["population"]["records"], 1)
            self.assertTrue((root / "results.txt").is_file())
            self.assertTrue((root / "reports/scope_audit.json").is_file())
            self.assertTrue((root / "reports/further_entry_audit.tsv").is_file())
            self.assertTrue((root / "reports/masked_anchor_predictions.tsv").is_file())

    @unittest.skipUnless(
        r666.DEFAULT_INTERPRETIVE.is_file() and r666.DEFAULT_CORPUS.is_file(),
        "full corpus not materialized in this checkout",
    )
    def test_full_corpus_invariants(self) -> None:
        with r666.DEFAULT_INTERPRETIVE.open(encoding="utf-8") as handle:
            records = json.load(handle)["records"]
        with r666.DEFAULT_CORPUS.open(encoding="utf-8") as handle:
            corpus = json.load(handle)
        rows, counts = r666.audit_further_entries(records)
        self.assertEqual(len(records), 1721)
        self.assertEqual(len(rows), 391)
        self.assertEqual(sum(counts.values()), 391)
        boundaries = r666.boundary_census(records, corpus)
        self.assertEqual(boundaries["rule_lines"], 55)
        self.assertEqual(boundaries["r653_rule_occurrences"], 56)
        self.assertTrue(boundaries["rule_crosscheck_exact"])
        self.assertTrue(set(r666.REQUIRED_AUDIT_IDS).issubset({row["inscription_id"] for row in rows}))


if __name__ == "__main__":
    unittest.main()
