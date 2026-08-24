from __future__ import annotations

import copy
import csv
import importlib.util
import json
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r678_semantic_frame_v2.py"
REPORT = REPO / "reports/r678/semantic_frame_v2_audit.json"
CANONICAL = REPO / "CORPUS_TRANSLATION.md"
SCHEMA = REPO / "docs/schemas/r678_semantic_frame_v2.schema.json"

_spec = importlib.util.spec_from_file_location("r678_semantic_frame_v2", SCRIPT)
assert _spec and _spec.loader
r678 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = r678
_spec.loader.exec_module(r678)


class R678SemanticFrameV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.canonical_before = r678.sha256(CANONICAL)
        cls.edition, cls.audit, cls.rows = r678.evaluate(include_r677=True)
        cls.canonical_after = r678.sha256(CANONICAL)
        cls.checked_report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.lines = [
            (str(record["inscription_id"]), line)
            for record in cls.edition["records"] for line in record["lines"]
        ]
        cls.slots = [
            (rid, line, slot)
            for rid, line in cls.lines
            for slot in line["structural_frame"]["slots"]
        ]
        cls.line_rows = r678.load_tsv(r678.R677_LINE_TSV)
        cls.slot_rows = r678.load_tsv(r678.R677_SLOT_TSV)
        cls.r676 = sys.modules["r676_for_r678"]
        r664_report, _ = cls.r676.load_r664()
        cls.r664_events = cls.r676.event_map(r664_report)

    def test_full_population_and_interface_axes(self) -> None:
        self.assertEqual(self.audit["population"], {
            "records": 1721,
            "physical_lines": 3913,
            "structural_slots": 5290,
            "r664_alignment_events_including_source_only": 5045,
        })
        split = self.audit["source_axis_split"]
        self.assertEqual(
            split["sign_content_counts"],
            {"HIGH": 139, "LOW": 2650, "MEDIUM": 1124},
        )
        self.assertEqual(
            split["physical_line_placement_counts"],
            {"HIGH": 343, "MEDIUM": 829, "NONE": 2741},
        )
        self.assertEqual(split["sign_content_label_changes"], 0)
        self.assertEqual(split["sign_content_promotions"], 0)
        self.assertEqual(split["r676_high_lineation_splits"], 80)
        for _, line in self.lines:
            self.assertNotIn("source_transcription", line["confidence"])
            self.assertIn("sign_content", line["confidence"])
            self.assertIn("physical_line_placement", line["confidence"])

    def test_exact_signs_with_lineation_difference_split_the_axes(self) -> None:
        affected = [
            line for _, line in self.lines
            if line["legacy_r665_interface"]["source_transcription"] == "HIGH"
            and line["confidence"]["sign_content"] == "HIGH"
            and line["confidence"]["physical_line_placement"] == "MEDIUM"
            and line["confidence_basis"]["sign_content"]["evidence_class"] == "EXACT_SIGN_SEQUENCE"
            and line["confidence_basis"]["physical_line_placement"]["evidence_class"]
            == "LINEATION_DIFFERENCE_PRESENT"
        ]
        self.assertEqual(len(affected), 80)

    def test_content_never_promotes_and_placement_is_independent(self) -> None:
        rank = r678.LABEL_RANK
        for rid, line in self.lines:
            legacy = line["legacy_r665_interface"]["source_transcription"]
            self.assertLessEqual(rank[line["confidence"]["sign_content"]], rank[legacy], rid)
        exact_medium = [
            line for _, line in self.lines
            if line["legacy_r665_interface"]["source_transcription"] == "MEDIUM"
            and line["confidence_basis"]["sign_content"]["evidence_class"] == "EXACT_SIGN_SEQUENCE"
            and line["confidence_basis"]["physical_line_placement"]["evidence_class"]
            == "SAME_INDEX_PLACEMENT_EVIDENCE_PRESENT"
        ]
        self.assertTrue(exact_medium)
        self.assertTrue(all(
            line["confidence"]["sign_content"] == "MEDIUM"
            and line["confidence"]["physical_line_placement"] == "HIGH"
            for line in exact_medium
        ))

    def test_placement_policy_uses_only_line_relation(self) -> None:
        same = {"line_relation": "SAME_INDEX", "operation": "SIGN_SUBSTITUTION", "damage": True}
        boundary = {"line_relation": "WORD_BOUNDARY_DIFFERENCE", "operation": "BASELINE_ONLY"}
        different = {"line_relation": "LINEATION_DIFFERENCE", "operation": "EXACT"}
        unavailable = {"line_relation": "UNAVAILABLE", "operation": "EXACT"}
        self.assertEqual(
            r678.placement_assessment([]),
            ("NONE", "NO_INFORMATIVE_LINE_PLACEMENT_EVIDENCE"),
        )
        self.assertEqual(
            r678.placement_assessment([unavailable]),
            ("NONE", "NO_INFORMATIVE_LINE_PLACEMENT_EVIDENCE"),
        )
        self.assertEqual(
            r678.placement_assessment([boundary]),
            ("NONE", "NO_INFORMATIVE_LINE_PLACEMENT_EVIDENCE"),
        )
        self.assertEqual(
            r678.placement_assessment([same, boundary]),
            ("HIGH", "SAME_INDEX_PLACEMENT_EVIDENCE_PRESENT"),
        )
        self.assertEqual(
            r678.placement_assessment([same, different]),
            ("MEDIUM", "LINEATION_DIFFERENCE_PRESENT"),
        )

    def test_conflicts_and_missing_evidence_fail_conservatively(self) -> None:
        conflicts = [
            line for _, line in self.lines
            if line["confidence_basis"]["sign_content"]["evidence_class"]
            == "CONFLICT_OR_UNMAPPED_BASELINE"
        ]
        self.assertTrue(conflicts)
        self.assertTrue(all(
            line["confidence"]["sign_content"] == "LOW"
            for line in conflicts
        ))
        self.assertGreater(len({
            line["confidence"]["physical_line_placement"] for line in conflicts
        }), 1, "content conflicts must not determine placement")
        missing = [
            line for _, line in self.lines
            if line["confidence_basis"]["sign_content"]["evidence_class"]
            == "NO_SIGN_CONTENT_COMPARISON"
        ]
        self.assertEqual(len(missing), 1778)
        self.assertTrue(all(
            line["confidence"]["physical_line_placement"] == "NONE" for line in missing
        ))
        self.assertTrue(all(
            r678.LABEL_RANK[line["confidence"]["sign_content"]]
            <= r678.LABEL_RANK[line["legacy_r665_interface"]["source_transcription"]]
            for line in missing
        ))

    def test_lexical_axis_is_not_assessed_and_labels_are_typed(self) -> None:
        self.assertTrue(all(
            line["confidence"]["lexical_semantics"] == "NONE" for _, line in self.lines
        ))
        self.assertTrue(all(
            line["confidence_basis"]["lexical_semantics"]["evidence_refs"] == []
            for _, line in self.lines
        ))
        display = Counter(slot["display_class"] for _, _, slot in self.slots)
        self.assertEqual(display, Counter({
            "NON_LEXICAL_DISPLAY_SURFACE": 4354,
            "CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK": 546,
            "STRUCTURAL_CATEGORY_LABEL_NOT_LEXEME": 296,
            "FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME": 55,
            "FUNCTIONAL_OR_HEADING_LABEL_NOT_LEXEME": 39,
        }))
        oils = [slot for _, _, slot in self.slots if slot["surface"] == "OIL"]
        totals = [slot for _, _, slot in self.slots if slot["surface"] == "TOTAL"]
        self.assertTrue(oils)
        self.assertTrue(totals)
        self.assertTrue(all(
            slot["display_class"] == "CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK"
            and slot["lexical_evidence_refs"] == [] for slot in oils
        ))
        self.assertTrue(all(
            slot["display_class"] == "FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME"
            and slot["lexical_evidence_refs"] == [] for slot in totals
        ))
        inherited_meta = [
            slot for _, _, slot in self.slots
            if slot["role"] == "OPERATOR/HEADING"
            or slot["surface"].startswith(r678.STRUCTURAL_META_LABEL_PREFIXES)
        ]
        self.assertEqual(len(inherited_meta), 76)
        self.assertTrue(all(
            slot["display_class"] != "NON_LEXICAL_DISPLAY_SURFACE"
            for slot in inherited_meta
        ))

    def test_default_surface_is_an_evidence_frame_not_prose(self) -> None:
        for _, line in self.lines:
            self.assertIn("evidence_first_rendering", line)
            self.assertNotIn("conservative_paraphrase", line)
            self.assertNotIn("inherited_functional_rendering", line)
            self.assertEqual(
                line["legacy_r665_interface"]["status"],
                "PROVENANCE_ONLY_NOT_DEFAULT_TRANSLATION",
            )
        self.assertEqual(self.edition["default_rendering"], "evidence_first_rendering")

    def test_r677_is_complete_advisory_metadata_only(self) -> None:
        overlay = self.audit["r677_advisory_overlay"]
        self.assertEqual((overlay["line_rows"], overlay["slot_rows"]), (3913, 5290))
        self.assertEqual(
            (overlay["line_review_transcription"], overlay["slot_review_transcription"]),
            (175, 157),
        )
        self.assertEqual(overlay["semantic_mutations"], 0)
        self.assertEqual(
            overlay["loaded_semantic_projection_sha256"],
            overlay["unloaded_semantic_projection_sha256"],
        )
        self.assertTrue(all(
            line["r677_review"]["semantic_mutation_allowed"] is False
            for _, line in self.lines
        ))
        self.assertTrue(all(
            slot["r677_review"]["semantic_mutation_allowed"] is False
            for _, _, slot in self.slots
        ))

    def test_r677_duplicate_missing_or_mismatched_rows_fail_closed(self) -> None:
        cases: list[tuple[str, list[dict[str, str]], list[dict[str, str]]]] = []
        duplicate_slots = copy.deepcopy(self.slot_rows)
        duplicate_slots.append(copy.deepcopy(duplicate_slots[0]))
        cases.append(("duplicate", self.line_rows, duplicate_slots))
        cases.append(("missing", self.line_rows[:-1], self.slot_rows))
        mismatched_slots = copy.deepcopy(self.slot_rows)
        mismatched_slots[0]["slot_surface"] += "-MISMATCH"
        cases.append(("surface mismatch", self.line_rows, mismatched_slots))
        mismatched_lines = copy.deepcopy(self.line_rows)
        mismatched_lines[0]["r665_roles"] += ";WRONG"
        cases.append(("line role mismatch", mismatched_lines, self.slot_rows))
        unknown_event_slots = copy.deepcopy(self.slot_rows)
        unknown_event_slots[0]["sigla_event_id"] = "R664-E999999"
        cases.append(("unknown event", self.line_rows, unknown_event_slots))
        wrong_line_slots = copy.deepcopy(self.slot_rows)
        donor = next(
            row for row in wrong_line_slots
            if row["sigla_event_id"] and row["line_no"] != wrong_line_slots[0]["line_no"]
        )
        wrong_line_slots[0]["sigla_event_id"] = donor["sigla_event_id"]
        cases.append(("wrong-line event", self.line_rows, wrong_line_slots))

        for name, line_rows, slot_rows in cases:
            with self.subTest(name=name):
                def fake_load(path: Path) -> list[dict[str, str]]:
                    return line_rows if path == r678.R677_LINE_TSV else slot_rows

                with mock.patch.object(r678, "load_tsv", side_effect=fake_load):
                    with self.assertRaises(ValueError):
                        r678.r677_indexes(self.edition, self.r664_events, self.r676)

    def test_event_quarantine_hypotheses_and_canonical_sentinel(self) -> None:
        retention = self.audit["r664_event_retention"]
        self.assertEqual((retention["retained"], retention["expected"]), (5045, 5045))
        self.assertEqual(retention["source_only_events"], 73)
        self.assertEqual(retention["source_only_attached_to_baseline_line"], 0)
        self.assertEqual(self.audit["hypotheses"], {
            "total": 610,
            "enabled": 0,
            "carried_context_nonempty_lines": 0,
        })
        self.assertEqual(self.canonical_before, self.canonical_after)
        self.assertEqual(self.checked_report["canonical_translation_sentinel"]["sha256_before"], self.canonical_before)
        self.assertTrue(self.checked_report["canonical_translation_sentinel"]["unchanged"])
        preservation = self.audit["inherited_r665_preservation"]
        self.assertTrue(preservation["preserved"])
        self.assertEqual(
            preservation["projection_sha256_before"],
            preservation["projection_sha256_after"],
        )

    def test_interface_ledger_is_exact_and_never_promotes_translation(self) -> None:
        self.assertEqual(len(self.rows), 929)
        self.assertEqual(Counter(row["axis"] for row in self.rows), Counter({
            "lexical_semantics": 849,
            "physical_line_placement": 80,
        }))
        self.assertTrue(all(row["automatic_semantic_change"] == "false" for row in self.rows))
        self.assertEqual(
            [row["change_id"] for row in self.rows],
            [f"R678-C{index:06d}" for index in range(1, 930)],
        )
        self.assertEqual(self.audit["invariants"]["translation_or_value_promotions"], 0)

    def test_checked_outputs_exactly_match_rebuild(self) -> None:
        computed = copy.deepcopy(self.audit)
        computed["canonical_translation_sentinel"] = copy.deepcopy(
            self.checked_report["canonical_translation_sentinel"]
        )
        self.assertEqual(computed, self.checked_report)
        with (REPO / "reports/r678/interface_changes.tsv").open(
            encoding="utf-8", newline=""
        ) as handle:
            checked_rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual(self.rows, checked_rows)

    def test_generated_edition_conforms_to_closed_schema_contract(self) -> None:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        defs = schema["$defs"]
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(self.edition), set(schema["required"]))
        allowed_record = set(defs["record"]["properties"])
        allowed_line = set(defs["line"]["properties"])
        allowed_diplomatic = set(
            defs["line"]["properties"]["diplomatic"]["properties"]
        )
        allowed_basis = set(defs["confidenceBasis"]["properties"])
        allowed_legacy = set(
            defs["line"]["properties"]["legacy_r665_interface"]["properties"]
        )
        allowed_slot = set(defs["slot"]["properties"])
        display_values = set(defs["displayClass"]["enum"])
        confidence_keys = set(defs["confidence"]["required"])
        for record in self.edition["records"]:
            self.assertEqual(set(record), allowed_record)
            for line in record["lines"]:
                self.assertEqual(set(line), allowed_line)
                self.assertEqual(set(line["diplomatic"]), allowed_diplomatic)
                self.assertEqual(set(line["confidence"]), confidence_keys)
                self.assertEqual(set(line["confidence_basis"]), allowed_basis)
                self.assertEqual(set(line["legacy_r665_interface"]), allowed_legacy)
                self.assertNotIn("source_transcription", line["confidence"])
                self.assertNotIn("conservative_paraphrase", line)
                for slot in line["structural_frame"]["slots"]:
                    self.assertLessEqual(set(slot), allowed_slot)
                    self.assertIn(slot["display_class"], display_values)


if __name__ == "__main__":
    unittest.main()
