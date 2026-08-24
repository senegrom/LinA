from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r665_semantic_frame_edition.py"
_spec = importlib.util.spec_from_file_location("r665_semantic", SCRIPT)
assert _spec and _spec.loader
r665 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r665)


def fixture() -> dict:
    return {
        "round": "fixture",
        "records": [
            {
                "inscription_id": "T1",
                "site": "Test",
                "header": "Test tablet",
                "genre": "LEDGER",
                "register": "LEDGER(TAB)",
                "damage": "INTACT",
                "document_confidence": "MEDIUM",
                "lines": [
                    {
                        "line_no": 1,
                        "old": "{PN: A-KA} GRAIN 10",
                        "translation": "For A-KA: 10 units of grain.",
                        "confidence": "HIGH",
                        "speculative_items": [],
                        "opaque_items": [],
                    },
                    {
                        "line_no": 2,
                        "old": "{measure-unit: *304 | r504/r512} 5",
                        "translation": "Further entry for A-KA: 5, possibly oil.",
                        "confidence": "MEDIUM",
                        "speculative_items": ["*304≈oil-related measure (legacy proposal)"],
                        "opaque_items": [],
                    },
                    {
                        "line_no": 3,
                        "old": "[[*999]] 2",
                        "translation": "Further entry for A-KA: unread *999 2 [commodity carried from preceding entry?].",
                        "confidence": "OPAQUE",
                        "speculative_items": [],
                        "opaque_items": ["*999"],
                    },
                ],
            }
        ],
    }


def baseline_fixture() -> dict:
    return {
        "T1": {
            "name": "T1",
            "transliteratedWords": ["A-KA", "GRA", "10", "\n", "*304", "5", "\n", "*999", "2"],
            "words": ["A-KA-signs", "GRA-sign", "10", "\n", "*304-sign", "5", "\n", "*999-sign", "2"],
        }
    }


class R665SemanticFrameTests(unittest.TestCase):
    def test_entity_default_and_no_scope_leak(self) -> None:
        edition, audit = r665.build_edition(fixture(), baseline_fixture(), {})
        lines = edition["records"][0]["lines"]
        self.assertEqual(lines[0]["diplomatic"]["transliteration"], "A-KA GRA 10")
        self.assertNotIn("ENTITY/HEADING", lines[0]["diplomatic"]["transliteration"])
        self.assertIn("ENTITY/HEADING", lines[0]["conservative_paraphrase"])
        self.assertIn("ENTITY/HEADING", lines[0]["inherited_functional_rendering"])
        self.assertNotIn("{PN", lines[0]["conservative_paraphrase"])
        self.assertNotIn("Further entry for", lines[1]["conservative_paraphrase"])
        self.assertEqual(lines[1]["structural_frame"]["carried_context"], [])
        self.assertEqual(lines[1]["structural_frame"]["cross_line_attachment"], "UNRESOLVED")
        self.assertEqual(audit["entity_label_rewrites"], 1)

    def test_hypotheses_are_separate_and_disabled(self) -> None:
        edition, audit = r665.build_edition(fixture(), baseline_fixture(), {})
        lines = edition["records"][0]["lines"]
        self.assertEqual(len(lines[1]["hypotheses"]), 2)
        self.assertTrue(all(not h["enabled"] for h in lines[1]["hypotheses"]))
        self.assertEqual(len(lines[2]["hypotheses"]), 2)
        self.assertEqual(audit["hypotheses_rendered_by_default"], 0)
        self.assertNotIn("hypothesis_inclusive_legacy_paraphrase", lines[1])

    def test_optional_legacy_prose_never_changes_conservative_field(self) -> None:
        off, _ = r665.build_edition(fixture(), baseline_fixture(), {}, include_hypotheses=False)
        on, _ = r665.build_edition(fixture(), baseline_fixture(), {}, include_hypotheses=True)
        off_line = off["records"][0]["lines"][1]
        on_line = on["records"][0]["lines"][1]
        self.assertEqual(off_line["conservative_paraphrase"], on_line["conservative_paraphrase"])
        self.assertIn("hypothesis_inclusive_legacy_paraphrase", on_line)
        self.assertTrue(all(not h["enabled"] for h in on_line["hypotheses"]))

    def test_alignment_is_copied_without_selection(self) -> None:
        alignment = {
            ("T1", 2): [{
                "event_id": "E1",
                "record_id": "T1",
                "line_no": 2,
                "status": "OPEN_VARIANT",
                "variants": ["*304", "*308"],
                "witnesses": [{"source": "A"}, {"source": "B"}],
            }]
        }
        edition, audit = r665.build_edition(fixture(), baseline_fixture(), alignment)
        line = edition["records"][0]["lines"][1]
        self.assertEqual(line["diplomatic"]["source_critical_event_ids"], ["E1"])
        self.assertNotIn("variants", json.dumps(line))
        self.assertEqual(line["confidence"]["source_transcription"], "LOW")
        self.assertEqual(audit["aligned_lines"], 1)

    def test_alignment_index_accepts_nested_record_lines(self) -> None:
        obj = {
            "records": [{
                "inscription_id": "T1",
                "lines": [{"line_no": 2, "alignment_status": "CONSENSUS", "variants": []}],
            }]
        }
        index = r665.alignment_index(obj)
        self.assertIn(("T1", 2), index)
        self.assertEqual(index[("T1", 2)][0]["alignment_status"], "CONSENSUS")

    def test_alignment_index_accepts_r664_documents_contract(self) -> None:
        obj = {
            "documents": [{
                "artifact_id": "T1",
                "baseline_ids": ["T1"],
                "alignments": [{
                    "event_id": "E1",
                    "baseline_refs": [{"record_id": "T1", "line_no": 2}],
                    "sigla_refs": ["s1"],
                    "surfaces": {"baseline": "*304", "sigla": "*308"},
                    "evidence_grade": "OPEN_VARIANT",
                    "variant_sensitive": True,
                }],
            }]
        }
        index = r665.alignment_index(obj)
        self.assertIn(("T1", 2), index)
        self.assertTrue(index[("T1", 2)][0]["variant_sensitive"])

    def test_final_r664_schema_when_available(self) -> None:
        path = REPO / "reports/r664/source_critical_alignment.json"
        if not path.is_file():
            self.skipTest("final r664 alignment not materialized")
        index, meta = r665.load_alignment(path)
        self.assertEqual(meta["baseline_alignment_events_total"], 5045)
        self.assertEqual(meta["retained_alignment_events"], 5045)
        self.assertEqual(meta["stable_exact_events_compacted"], 1211)
        events = [event for values in index.values() for event in values]
        self.assertFalse(any("source_change" in json.dumps(event).lower() for event in events))
        critical = [
            event for event in events
            if event.get("operation") != "EXACT" or event.get("variant_sensitive")
        ]
        self.assertTrue(critical)
        self.assertTrue(all(not event.get("stable_exact_summary") for event in critical))
        source, _ = r665.load_source(REPO / "data/interpretive/r653_interpretive_records.json")
        baseline, _ = r665.load_baseline(REPO / "data/lineara.xyz/LinearAInscriptions.json")
        edition, _ = r665.build_edition(source, baseline, index)
        emitted = {
            event_id
            for record in edition["records"]
            for event_id in record["document_source_critical_event_ids"]
        } | {
            event_id
            for record in edition["records"] for line in record["lines"]
            for event_id in line["diplomatic"]["source_critical_event_ids"]
        } | {
            event_id
            for item in edition["unmapped_source_critical_evidence"]
            for event_id in item["event_ids"]
        }
        resolvable = {
            event.get("event_id")
            for values in index.values() for event in values if event.get("event_id")
        }
        self.assertEqual(emitted, resolvable)

    def test_generator_does_not_touch_canonical_flagship(self) -> None:
        source = fixture()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source_path = root / "source.json"
            source_path.write_text(json.dumps(source), encoding="utf-8")
            baseline_path = root / "baseline.json"
            baseline_path.write_text(json.dumps(baseline_fixture()), encoding="utf-8")
            sentinel = REPO / "CORPUS_TRANSLATION.md"
            before = sentinel.read_bytes() if sentinel.is_file() else None
            result = r665.generate(
                source_path=source_path,
                baseline_path=baseline_path,
                alignment_path=root / "absent.json",
                artifact_root=root / "out",
                report_root=None,
                require_pin=False,
            )
            after = sentinel.read_bytes() if sentinel.is_file() else None
            self.assertEqual(before, after)
            self.assertEqual(result["audit"]["invariants"]["canonical_flagship_write_attempts"], 0)
            self.assertTrue((root / "out/semantic_frame_edition.json").is_file())

    def test_full_pinned_source_cardinality_when_available(self) -> None:
        source_path = REPO / "data/interpretive/r653_interpretive_records.json"
        if not source_path.is_file():
            self.skipTest("full pinned R653 source not materialized")
        source, meta = r665.load_source(source_path)
        baseline_path = REPO / "data/lineara.xyz/LinearAInscriptions.json"
        baseline, baseline_meta = r665.load_baseline(baseline_path)
        edition, audit = r665.build_edition(source, baseline, {})
        self.assertEqual(meta["normalized_json_sha256"], r665.SOURCE_NORMALIZED_SHA256)
        self.assertEqual(baseline_meta["normalized_json_sha256"], r665.BASELINE_NORMALIZED_SHA256)
        self.assertEqual(audit["records"], 1721)
        self.assertEqual(audit["lines"], 3913)
        self.assertEqual(audit["baseline_terminal_empty_lines_dropped"], 2)
        self.assertEqual(len(edition["records"]), 1721)
        self.assertEqual(audit["hypotheses_rendered_by_default"], 0)


if __name__ == "__main__":
    unittest.main()
