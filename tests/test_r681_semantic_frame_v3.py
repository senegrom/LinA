from __future__ import annotations

import importlib.util
import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r681_semantic_frame_v3.py"
AUDIT = REPO / "reports/r681/semantic_frame_v3_audit.json"
MIGRATION = REPO / "reports/r681/lineation_axis_migration.tsv"
REVIEWS = REPO / "reports/r681/slot_review_overlay.tsv"
RESULTS = REPO / "analysis/r681_semantic_frame_v3_results.txt"
SCHEMA = REPO / "docs/schemas/r681_semantic_frame_v3.schema.json"

SPEC = importlib.util.spec_from_file_location("r681_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R681 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R681
SPEC.loader.exec_module(R681)


def validate_json_schema(
    value: object, schema: dict[str, object], root: dict[str, object], path: str = "$"
) -> None:
    """Validate the complete edition against the schema subset used here."""
    if "$ref" in schema:
        ref = str(schema["$ref"])
        if not ref.startswith("#/$defs/"):
            raise AssertionError(f"unsupported schema reference at {path}: {ref}")
        target = root["$defs"][ref.removeprefix("#/$defs/")]
        validate_json_schema(value, target, root, path)
        return
    if "const" in schema:
        assert value == schema["const"], f"{path}: const mismatch"
    if "enum" in schema:
        assert value in schema["enum"], f"{path}: enum mismatch {value!r}"

    expected_type = schema.get("type")
    if expected_type is not None:
        expected_types = (
            list(expected_type) if isinstance(expected_type, list)
            else [str(expected_type)]
        )

        def matches(name: str) -> bool:
            return {
                "object": isinstance(value, dict),
                "array": isinstance(value, list),
                "string": isinstance(value, str),
                "integer": isinstance(value, int) and not isinstance(value, bool),
                "number": isinstance(value, (int, float)) and not isinstance(value, bool),
                "boolean": isinstance(value, bool),
                "null": value is None,
            }[name]

        assert any(matches(name) for name in expected_types), (
            f"{path}: expected {expected_types}, got {type(value).__name__}"
        )

    if isinstance(value, dict) and schema.get("type") == "object":
        properties = schema.get("properties", {})
        required = set(schema.get("required", []))
        assert required <= set(value), f"{path}: missing {sorted(required - set(value))}"
        if schema.get("additionalProperties") is False:
            assert set(value) <= set(properties), (
                f"{path}: unexpected keys {sorted(set(value) - set(properties))}"
            )
        for key, child in value.items():
            if key in properties:
                validate_json_schema(child, properties[key], root, f"{path}.{key}")
    elif isinstance(value, list) and schema.get("type") == "array":
        if "minItems" in schema:
            assert len(value) >= int(schema["minItems"]), f"{path}: too few items"
        if "maxItems" in schema:
            assert len(value) <= int(schema["maxItems"]), f"{path}: too many items"
        if schema.get("uniqueItems"):
            encoded = [json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value]
            assert len(encoded) == len(set(encoded)), f"{path}: duplicate items"
        if "items" in schema:
            for index, item in enumerate(value):
                validate_json_schema(item, schema["items"], root, f"{path}[{index}]")
    elif isinstance(value, str):
        if "minLength" in schema:
            assert len(value) >= int(schema["minLength"]), f"{path}: string too short"
        if "pattern" in schema:
            assert re.search(str(schema["pattern"]), value), f"{path}: pattern mismatch"
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema:
            assert value >= schema["minimum"], f"{path}: below minimum"
        if "maximum" in schema:
            assert value <= schema["maximum"], f"{path}: above maximum"


class R681SemanticFrameV3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        (
            cls.edition,
            cls.audit,
            cls.migration_rows,
            cls.review_rows,
        ) = R681.evaluate()

    def test_pins_and_checked_outputs_are_exact(self) -> None:
        for path, expected in R681.PINNED_SHA256.items():
            self.assertEqual(R681.pinned_sha256(path, expected), expected)
        self.assertEqual(AUDIT.read_bytes(), R681.canonical_json_bytes(self.audit))
        self.assertEqual(
            MIGRATION.read_bytes(),
            R681.tsv_bytes(self.migration_rows, R681.LINE_MIGRATION_FIELDS),
        )
        self.assertEqual(
            REVIEWS.read_bytes(),
            R681.tsv_bytes(self.review_rows, R681.SLOT_REVIEW_FIELDS),
        )
        self.assertEqual(
            RESULTS.read_text(encoding="utf-8"), R681.results_text(self.audit)
        )

    def test_exact_line_bijection_and_registered_construct_migration(self) -> None:
        lines = [
            line for record in self.edition["records"] for line in record["lines"]
        ]
        self.assertEqual(len(lines), 3913)
        self.assertEqual(len(self.migration_rows), 3913)
        self.assertEqual(
            Counter(line["confidence"]["encoded_ordinal_lineation"] for line in lines),
            Counter(R681.EXPECTED_LINEATION),
        )
        self.assertEqual(
            Counter(
                line["legacy_r678_interface"]["confidence"][
                    "physical_line_placement"
                ]
                for line in lines
            ),
            Counter(R681.EXPECTED_LEGACY_LINEATION),
        )
        self.assertTrue(all(
            "physical_line_placement" not in line["confidence"]
            and "physical_line_placement" not in line["confidence_basis"]
            for line in lines
        ))
        self.assertTrue(all(
            line["legacy_r678_interface"]["source_round"] == "r678"
            and line["legacy_r678_interface"]["status"]
            == "PROVENANCE_ONLY_SUPERSEDED_CONSTRUCT"
            for line in lines
        ))
        self.assertEqual(
            Counter(row["migration_class"] for row in self.migration_rows),
            Counter({
                "CONSTRUCT_AND_EVIDENCE_GATE_MIGRATION_HIGH_TO_MEDIUM": 151,
                "CONSTRUCT_RENAME_ONLY_LEVEL_UNCHANGED": 3762,
            }),
        )

    def test_lineation_basis_is_typed_and_never_uses_dependence_p(self) -> None:
        for record in self.edition["records"]:
            for line in record["lines"]:
                basis = line["confidence_basis"]["encoded_ordinal_lineation"]
                self.assertEqual(basis["source_round"], "r679")
                self.assertEqual(
                    basis["construct"],
                    "ENCODED_ORDINAL_LINEATION_NOT_DIRECT_PHYSICAL_PLACEMENT",
                )
                self.assertFalse(
                    basis["aligned_layers_are_independent_epigraphic_witnesses"]
                )
                self.assertEqual(
                    basis["independent_epigraphic_witnesses_directly_inspected"], 0
                )
                self.assertFalse(
                    basis["restricted_permutation_diagnostic_used_for_line_confidence"]
                )
                self.assertFalse(basis["content_and_damage_fields_consulted"])
                self.assertFalse(basis["automatic_change"])
                self.assertNotIn("p_one_sided_overlap", basis)
                self.assertIn("not direct physical placement", basis["meaning"])

    def test_all_r680_display_refs_and_ordered_event_kinds_are_preserved(self) -> None:
        display = self.audit["r680_display_source_preservation"]
        self.assertTrue(display["preserved_exactly"])
        self.assertEqual(display["linked_refs"], 897)
        self.assertEqual(display["status_counts"], R681.EXPECTED_DISPLAY_STATUS)
        self.assertEqual(
            display["match_granularity_counts"],
            R681.EXPECTED_DISPLAY_GRANULARITY,
        )
        self.assertTrue(display["ordered_r664_event_match_kinds_preserved"])
        mixed = []
        for record in self.edition["records"]:
            for line in record["lines"]:
                for slot in line["structural_frame"]["slots"]:
                    for ref in slot["display_source_refs"]:
                        if ref["r664_span_match_kind"] == (
                            "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN"
                        ):
                            mixed.append(ref)
        self.assertEqual(len(mixed), 1)
        self.assertEqual(
            mixed[0]["r664_event_match_kinds"],
            ["WHOLE_TOKEN", "BOUNDARY_SPAN"],
        )

    def test_r679_review_overlay_is_exactly_the_157_r677_keys(self) -> None:
        annotated = []
        r677_keys = set()
        for record in self.edition["records"]:
            rid = str(record["inscription_id"])
            for line in record["lines"]:
                line_no = R681.line_number(line["line_no"])
                for slot_index, slot in enumerate(
                    line["structural_frame"]["slots"], start=1
                ):
                    key = (rid, line_no, slot_index)
                    if slot["r677_review"]["action"] == "REVIEW_TRANSCRIPTION":
                        r677_keys.add(key)
                    if "r679_review" in slot:
                        annotated.append((key, slot["r679_review"]))
        self.assertEqual(len(annotated), 157)
        self.assertEqual({key for key, _ in annotated}, r677_keys)
        self.assertEqual(
            Counter(review["review_class"] for _, review in annotated),
            Counter(R681.EXPECTED_REVIEW_CLASSES),
        )
        for _, review in annotated:
            self.assertEqual(
                review["scope"], "TRANSCRIPTION_OR_APPARATUS_REVIEW_ONLY"
            )
            self.assertEqual(review["status"], "REVIEW_ONLY_NO_AUTOMATIC_CHANGE")
            self.assertFalse(review["automatic_change"])
            self.assertFalse(review["semantic_mutation_allowed"])
            self.assertIsInstance(review["alias_candidates"], list)
            self.assertIsInstance(review["vs_suffix_candidate"], bool)
            self.assertEqual(len(review["event_ids"]), 2)
        vs = [review for _, review in annotated if review["vs_suffix_candidate"]]
        self.assertEqual(len(vs), 2)
        self.assertTrue(all(
            review["vs_suffix_candidate_label"]
            == "VS_SUFFIX_NOT_SEPARATE_SIGN_CANDIDATE"
            for review in vs
        ))
        self.assertTrue(all(
            review["vs_suffix_candidate_label"] is None
            for _, review in annotated if not review["vs_suffix_candidate"]
        ))

    def test_source_context_is_exact_r679_and_not_independent(self) -> None:
        r679 = R681.load_json(R681.R679_REPORT)
        context = self.edition["source_layer_context"]
        self.assertEqual(context["source_ancestry"], r679["source_ancestry"])
        self.assertEqual(
            context["source_layer_dependence"], r679["source_layer_dependence"]
        )
        self.assertFalse(
            context["aligned_layers_are_independent_epigraphic_witnesses"]
        )
        self.assertEqual(
            context["independent_epigraphic_witnesses_directly_inspected"], 0
        )
        self.assertTrue(context["restricted_permutation_is_diagnostic_only"])
        self.assertFalse(context["restricted_permutation_feeds_line_confidence"])

    def test_population_lexical_hypothesis_event_and_other_axis_firewalls(self) -> None:
        self.assertEqual(self.audit["population"], {
            "physical_lines": 3913,
            "r664_alignment_events_including_source_only": 5045,
            "records": 1721,
            "source_only_events": 73,
            "structural_slots": 5290,
        })
        self.assertEqual(self.audit["lexical_firewall"], {
            "lexical_semantics_counts": {"NONE": 3913},
            "typed_lexical_evidence_refs": 0,
        })
        self.assertEqual(self.audit["hypotheses"], {"enabled": 0, "total": 610})
        self.assertTrue(self.audit["other_axes_preservation"]["byte_equivalent"])
        self.assertEqual(self.audit["invariants"]["semantic_mutations"], 0)

    def test_both_reversible_gates_are_exact(self) -> None:
        gates = self.audit["reversible_gates"]
        self.assertTrue(gates["r680_augmented_preserved"])
        self.assertEqual(
            gates["r680_augmented_sha256_before"],
            gates["r680_augmented_sha256_after_stripping_r681"],
        )
        self.assertTrue(gates["r678_preserved"])
        self.assertEqual(
            gates["r678_sha256_expected"],
            gates["r678_sha256_after_stripping_r681_and_display_refs"],
        )
        restored = R681.strip_r681_restore_r680(self.edition)
        self.assertEqual(
            R681.canonical_hash(restored), gates["r680_augmented_sha256_before"]
        )

    def test_full_edition_conforms_to_closed_machine_schema(self) -> None:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(self.edition), set(schema["required"]))
        validate_json_schema(self.edition, schema, schema)

        defs = schema["$defs"]
        line_keys = set(defs["line"]["required"])
        confidence_keys = set(defs["confidence"]["required"])
        basis_keys = set(defs["confidenceBasis"]["required"])
        display_ref_keys = set(defs["displaySourceRef"]["required"])
        review_keys = set(defs["r679Review"]["required"])
        for record in self.edition["records"]:
            for line in record["lines"]:
                self.assertEqual(set(line), line_keys)
                self.assertEqual(set(line["confidence"]), confidence_keys)
                self.assertEqual(set(line["confidence_basis"]), basis_keys)
                for slot in line["structural_frame"]["slots"]:
                    for ref in slot["display_source_refs"]:
                        self.assertEqual(set(ref), display_ref_keys)
                    if "r679_review" in slot:
                        self.assertEqual(set(slot["r679_review"]), review_keys)

    def test_ignored_full_artifact_writer_roundtrips_in_temporary_directory(self) -> None:
        with tempfile.TemporaryDirectory(prefix="r681-test-") as directory:
            old_root = R681.ARTIFACT_ROOT
            root = Path(directory) / "r681"
            R681.ARTIFACT_ROOT = root
            try:
                R681.write_artifacts(self.edition, self.audit)
            finally:
                R681.ARTIFACT_ROOT = old_root
            self.assertEqual(
                (root / "semantic_frame_v3.json").read_bytes(),
                R681.canonical_json_bytes(self.edition),
            )
            self.assertEqual(
                (root / "semantic_frame_v3.md").read_text(encoding="utf-8"),
                R681.render_markdown(self.edition),
            )
            self.assertEqual(
                (root / "semantic_frame_v3.audit").read_bytes(),
                R681.canonical_json_bytes(self.audit),
            )

    def test_second_rebuild_is_deterministic(self) -> None:
        edition, audit, migration_rows, review_rows = R681.evaluate()
        self.assertEqual(R681.canonical_hash(edition), R681.canonical_hash(self.edition))
        self.assertEqual(R681.canonical_hash(audit), R681.canonical_hash(self.audit))
        self.assertEqual(
            R681.tsv_bytes(migration_rows, R681.LINE_MIGRATION_FIELDS),
            R681.tsv_bytes(self.migration_rows, R681.LINE_MIGRATION_FIELDS),
        )
        self.assertEqual(
            R681.tsv_bytes(review_rows, R681.SLOT_REVIEW_FIELDS),
            R681.tsv_bytes(self.review_rows, R681.SLOT_REVIEW_FIELDS),
        )


if __name__ == "__main__":
    unittest.main()
