from __future__ import annotations

import copy
import csv
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r682_typed_onomastic_evidence.py"
AUDIT = REPO / "reports/r682/semantic_frame_v3_onomastic_audit.json"
CATALOGUE = REPO / "reports/r682/typed_onomastic_catalogue.json"
REFS = REPO / "reports/r682/onomastic_evidence_refs.tsv"
RESULTS = REPO / "analysis/r682_typed_onomastic_evidence_results.txt"
SCHEMA = REPO / "docs/schemas/r682_semantic_frame_v3_onomastic.schema.json"
R681_SCHEMA = REPO / "docs/schemas/r681_semantic_frame_v3.schema.json"

SPEC = importlib.util.spec_from_file_location("r682_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R682 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R682
SPEC.loader.exec_module(R682)


def validate_json_schema(
    value: object, schema: dict[str, object], root: dict[str, object], path: str = "$"
) -> None:
    """Validate the JSON-Schema subset used by the complete R681/R682 contracts."""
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
    expected_types: list[str] = []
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

    object_schema = expected_type == "object" or (
        isinstance(expected_type, list) and "object" in expected_type
    )
    array_schema = expected_type == "array" or (
        isinstance(expected_type, list) and "array" in expected_type
    )
    if isinstance(value, dict) and object_schema:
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
    elif isinstance(value, list) and array_schema:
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


class R682TypedOnomasticEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.edition, cls.audit, cls.catalogue, cls.ref_rows = R682.evaluate()
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.r681_schema = json.loads(R681_SCHEMA.read_text(encoding="utf-8"))

    def test_pins_and_checked_outputs_are_exact(self) -> None:
        for path, expected in R682.EXACT_PINNED_SHA256.items():
            self.assertEqual(R682.pinned_sha256(path, expected), expected)
        manifest = R682.require_pins()
        for path, expected in R682.CANONICAL_EXTERNAL_SHA256.items():
            key = R682.relative(path)
            self.assertEqual(manifest[key]["sha256"], expected)
            self.assertEqual(
                manifest[key]["acceptance"],
                "EXACT_OR_ONE_EXTRA_TERMINAL_LF_CANONICALIZED",
            )
        self.assertEqual(AUDIT.read_bytes(), R682.canonical_json_bytes(self.audit))
        self.assertEqual(
            CATALOGUE.read_bytes(), R682.canonical_json_bytes(self.catalogue)
        )
        self.assertEqual(REFS.read_bytes(), R682.tsv_bytes(self.ref_rows))
        self.assertEqual(
            RESULTS.read_text(encoding="utf-8"), R682.results_text(self.audit)
        )

    def test_second_independent_rebuild_is_byte_deterministic(self) -> None:
        edition, audit, catalogue, ref_rows = R682.evaluate()
        self.assertEqual(
            R682.canonical_json_bytes(edition),
            R682.canonical_json_bytes(self.edition),
        )
        self.assertEqual(
            R682.canonical_json_bytes(audit),
            R682.canonical_json_bytes(self.audit),
        )
        self.assertEqual(
            R682.canonical_json_bytes(catalogue),
            R682.canonical_json_bytes(self.catalogue),
        )
        self.assertEqual(R682.tsv_bytes(ref_rows), R682.tsv_bytes(self.ref_rows))

    def test_external_terminal_lf_policy_is_canonical_but_raw_guard_is_exact(self) -> None:
        for path, expected in R682.CANONICAL_EXTERNAL_SHA256.items():
            canonical = R682.canonical_external_bytes(path.read_bytes(), expected)
            self.assertEqual(R682.sha256_bytes(canonical), expected)
            self.assertEqual(
                R682.canonical_external_bytes(canonical + b"\n", expected), canonical
            )
            with self.assertRaises(ValueError):
                R682.canonical_external_bytes(canonical + b"\n\n", expected)
        self.assertTrue(
            self.audit["manifest"][
                "audit_independent_of_permitted_terminal_lf_hydration"
            ]
        )
        self.assertNotIn("observed_raw_sha256", json.dumps(self.audit))

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.tsv"
            path.write_bytes(b"a\tb\n")
            snapshot = R682.raw_file_snapshot([path])
            R682.require_raw_files_unchanged(snapshot)
            path.write_bytes(b"a\tb\n\n")
            with self.assertRaises(AssertionError):
                R682.require_raw_files_unchanged(snapshot)

    def test_r644_non_detection_headlines_every_output(self) -> None:
        screen = self.catalogue["r644_null_screen"]
        self.assertEqual(
            screen["classification"],
            "NO_DETECTED_INVENTORY_WIDE_NAME_SLOT_ENRICHMENT",
        )
        self.assertEqual(screen["la_types_eligible"], 482)
        self.assertEqual(screen["lb_pool"], {"words": 4166, "name_slot_words": 1722})
        self.assertEqual(
            (screen["exact_homograph_types"], screen["name_slot_homograph_types"]),
            (13, 6),
        )
        self.assertEqual(screen["p_overall_one_sided"], 0.4651395189560219)
        self.assertEqual(screen["length_strata"]["3 signs"]["p"], 0.43210530689384674)
        self.assertEqual(screen["length_strata"][">=4 signs"]["p"], 0.7886773048218927)
        self.assertIn("did not detect", screen["interpretation"])
        self.assertFalse(screen["promotion_allowed"])
        self.assertEqual(self.audit["r644_null_screen"], screen)
        self.assertEqual(
            self.edition["onomastic_evidence_context"]["r644_null_screen"], screen
        )

    def test_exact_catalogue_populations_and_same_corpus_warning(self) -> None:
        counts = self.catalogue["counts"]
        self.assertEqual(
            {key: counts[key] for key in (
                "exact_homograph_types", "exact_homograph_refs",
                "registered_anchor_types", "registered_anchor_refs",
                "profile_dossiers", "profile_dossier_refs",
                "optional_hypothesis_bundles",
                "optional_hypothesis_bundles_enabled", "total_line_refs",
                "unique_token_spans", "unique_la_surfaces",
            )},
            {
                "exact_homograph_types": 6, "exact_homograph_refs": 12,
                "registered_anchor_types": 4, "registered_anchor_refs": 6,
                "profile_dossiers": 5, "profile_dossier_refs": 11,
                "optional_hypothesis_bundles": 4,
                "optional_hypothesis_bundles_enabled": 0,
                "total_line_refs": 29, "unique_token_spans": 19,
                "unique_la_surfaces": 11,
            },
        )
        exact = self.catalogue["exact_lb_name_slot_homographs"]
        self.assertEqual(
            {item["la_surface"] for item in exact},
            {"TA-NA-TI", "I-TA-JA", "KI-DA-RO", "PA-RA-NE", "I-JA-TE", "DA-I-PI-TA"},
        )
        self.assertEqual(Counter(item["digitization_support"] for item in exact), Counter({
            "BOTH_DIGITIZATIONS": 4, "DIGITIZATION_1_ONLY": 2,
        }))
        self.assertTrue(self.catalogue["source_context"]["lb_indexes_are_digitizations_of_same_corpus"])
        self.assertFalse(self.catalogue["source_context"]["lb_indexes_are_independent_epigraphic_witnesses"])

    def test_registered_anchor_exact_nonexact_split_and_typed_rows(self) -> None:
        anchors = self.catalogue["registered_prior_anchors"]
        exact = [item for item in anchors if item["r644_exact_lb_homograph"]]
        nonexact = [item for item in anchors if not item["r644_exact_lb_homograph"]]
        self.assertEqual((len(exact), sum(item["la_occurrences"] for item in exact)), (3, 4))
        self.assertEqual((len(nonexact), sum(item["la_occurrences"] for item in nonexact)), (1, 2))
        self.assertEqual(nonexact[0]["la_surface"], "U-MI-NA-SI")
        comparator = nonexact[0]["typed_lb_source_rows"]
        self.assertEqual(len(comparator), 1)
        self.assertEqual(comparator[0]["word"], "a-mi-ni-so")
        self.assertEqual(comparator[0]["relationship"], "NON_EXACT_LEGACY_COMPARATOR")
        self.assertFalse(nonexact[0]["legacy_comparator_is_exact_homograph"])
        for item in anchors:
            self.assertEqual(item["status"], "REGISTERED_PRIOR_NOT_RETESTED_BY_R682")
            self.assertEqual(len(item["typed_lb_source_rows"]), 1)
            support = item["typed_lb_source_rows"][0]
            self.assertEqual(support["digitization_1"]["lexicon"]["row_key"], support["word"])
            self.assertEqual(support["digitization_2"]["lexicon"]["row_key"], support["word"])

    def test_profiles_are_legacy_only_and_preserve_representation_layers(self) -> None:
        dossiers = {
            item["la_surface"]: item
            for item in self.catalogue["legacy_profile_dossiers"]
        }
        self.assertEqual({key: value["n_occurrences"] for key, value in dossiers.items()}, {
            "A-KA-TA": 1, "DA-I-PI-TA": 2, "KI-DA-RO": 2,
            "PA-I-TO": 2, "TA-NA-TI": 4,
        })
        self.assertTrue(all(
            item["status"] == "LEGACY_PROFILE_REVIEW_ONLY"
            and item["entity_class_resolution"]
            == "PERSON_OR_PLACE_UNRESOLVED_BY_LA_PROFILE"
            and not item["lexical_evidence"]
            and not item["promotion_allowed"]
            for item in dossiers.values()
        ))
        pa_i_to = dossiers["PA-I-TO"]
        self.assertTrue(pa_i_to["positive_control"])
        self.assertIn("cannot discriminate", pa_i_to["positive_control_meaning"])
        a_ka = dossiers["A-KA-TA"]["occurrences"]
        self.assertEqual(len(a_ka), 1)
        self.assertEqual(a_ka[0]["inscription_id"], "KN32a")
        self.assertFalse(a_ka[0]["r645_transliteration_damage_flag"])
        self.assertTrue(a_ka[0]["diplomatic_sign_damage"])
        za = dossiers["DA-I-PI-TA"]["occurrences"]
        self.assertEqual({item["inscription_id"] for item in za}, {"ZA8", "ZA10a"})
        self.assertTrue(all(item["baseline_support"] == "Stone vessel" for item in za))
        self.assertTrue(all(
            item["support_correction"]["corrected_support"] == "Tablet"
            and item["support_correction"]["baseline_support"] == "Stone vessel"
            and item["support_correction"]["source_path"]
            == "analysis/r654_consensus_translation_data.py"
            for item in za
        ))
        self.assertTrue(all(
            item["legacy_prose_is_not_typed_source_evidence"]
            and item["typed_lb_source_rows"]
            for item in dossiers.values()
        ))

    def test_baseline_anomaly_is_audited_and_all_29_joins_remain_exact(self) -> None:
        baseline = R682.load_json(R682.BASELINE)
        _, by_key, exclusions = R682.baseline_token_index(baseline)
        self.assertEqual(exclusions, [{
            "inscription_id": "KNZg57b",
            "reason": "NO_TRANSLITERATION_TOKENS_WITH_SIGN_GLYPHS",
            "transliteration_tokens": 0,
            "sign_tokens": 10,
        }])
        self.assertEqual(
            self.audit["reference_join"]["baseline_index_exclusions"], exclusions
        )
        self.assertEqual(
            self.audit["reference_join"]["excluded_records_matching_r682_target_surfaces"], 0
        )

        lines = {}
        refs = []
        for record in self.edition["records"]:
            rid = str(record["inscription_id"])
            for line in record["lines"]:
                key = (rid, R682.line_number(line["line_no"]))
                lines[key] = line
                refs.extend(line["onomastic_evidence_refs"])
        self.assertEqual(len(lines), 3913)
        self.assertEqual(len(refs), 29)
        self.assertEqual(len({
            (ref["inscription_id"], ref["baseline_word_index_0based"])
            for ref in refs
        }), 19)
        self.assertEqual(len({ref["transliteration_token"] for ref in refs}), 11)
        self.assertNotIn("KNZg57b", {ref["inscription_id"] for ref in refs})
        for ref in refs:
            global_key = (ref["inscription_id"], ref["baseline_word_index_0based"])
            self.assertIn(global_key, by_key)
            baseline_row = by_key[global_key]
            for field in (
                "line_no_1based", "token_index_1based",
                "transliteration_token", "sign_token",
            ):
                self.assertEqual(ref[field], baseline_row[field])
            line = lines[(ref["inscription_id"], ref["line_no_1based"])]
            local = ref["token_index_1based"] - 1
            self.assertEqual(
                line["diplomatic"]["transliteration_tokens"][local],
                ref["transliteration_token"],
            )
            self.assertEqual(line["diplomatic"]["sign_tokens"][local], ref["sign_token"])
            self.assertEqual(ref["join_rule"], "EXACT_INSCRIPTION_AND_GLOBAL_WORD_INDEX")
            self.assertFalse(ref["lexical_evidence"])
            self.assertFalse(ref["semantic_mutation_allowed"])
            self.assertFalse(ref["hypothesis_enabled"])

    def test_lexical_hypothesis_and_reversal_firewalls(self) -> None:
        lines = [line for record in self.edition["records"] for line in record["lines"]]
        slots = [slot for line in lines for slot in line["structural_frame"]["slots"]]
        inherited = [hypothesis for line in lines for hypothesis in line["hypotheses"]]
        optional = self.edition["optional_person_place_hypotheses"]
        self.assertEqual(Counter(
            line["confidence"]["lexical_semantics"] for line in lines
        ), Counter({"NONE": 3913}))
        self.assertEqual(sum(len(slot.get("lexical_evidence_refs", [])) for slot in slots), 0)
        self.assertEqual((len(inherited), sum(bool(item["enabled"]) for item in inherited)), (610, 0))
        self.assertEqual((len(optional), sum(bool(item["enabled"]) for item in optional)), (4, 0))
        restored = R682.strip_r682_restore_r681(self.edition)
        self.assertEqual(
            R682.canonical_hash(restored),
            self.edition["r682_manifest"]["r681_projection_sha256"],
        )
        self.assertEqual(
            R682.canonical_hash(restored),
            self.audit["reversible_gate"]["r681_sha256_before"],
        )

    def test_complete_closed_schema_and_unknown_nested_field_rejection(self) -> None:
        # R682 copies the complete published R681 contract.  The only changed
        # inherited definition is `line`, where one required typed array is
        # added; every other inherited nested definition must remain exact.
        for name, definition in self.r681_schema["$defs"].items():
            if name != "line":
                self.assertEqual(self.schema["$defs"][name], definition)
        r682_line = copy.deepcopy(self.schema["$defs"]["line"])
        r682_line["required"].remove("onomastic_evidence_refs")
        r682_line["properties"].pop("onomastic_evidence_refs")
        self.assertEqual(r682_line, self.r681_schema["$defs"]["line"])
        for name, definition in self.r681_schema["properties"].items():
            if name not in {"round", "schema_version", "status"}:
                self.assertEqual(self.schema["properties"][name], definition)

        validate_json_schema(self.edition, self.schema, self.schema)
        validate_json_schema(
            self.catalogue, self.schema["$defs"]["typedCatalogue"], self.schema
        )
        restored = R682.strip_r682_restore_r681(self.edition)
        validate_json_schema(restored, self.r681_schema, self.r681_schema)

        bad_inherited = copy.deepcopy(self.edition)
        bad_inherited["records"][0]["lines"][0]["diplomatic"]["unexpected"] = True
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_inherited, self.schema, self.schema)
        bad_overlay = copy.deepcopy(self.edition)
        overlay_ref = next(
            ref
            for record in bad_overlay["records"]
            for line in record["lines"]
            for ref in line["onomastic_evidence_refs"]
        )
        overlay_ref["unexpected"] = True
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_overlay, self.schema, self.schema)

    def test_tsv_contract_and_fresh_artifact_writer(self) -> None:
        parsed = list(csv.DictReader(
            io.StringIO(REFS.read_text(encoding="utf-8")), delimiter="\t"
        ))
        self.assertEqual(parsed, self.ref_rows)
        self.assertEqual(len(parsed), 29)
        self.assertTrue(all(
            row["lexical_evidence"] == "false"
            and row["semantic_mutation"] == "false"
            and row["hypothesis_enabled"] == "false"
            for row in parsed
        ))
        with tempfile.TemporaryDirectory() as tmp:
            artifact_root = Path(tmp) / "r682"
            paths = R682.write_artifacts(
                self.edition, self.audit, artifact_root=artifact_root
            )
            self.assertEqual(set(paths), {
                "artifact_json", "artifact_markdown", "artifact_audit"
            })
            self.assertEqual(
                (artifact_root / "semantic_frame_v3_onomastic.json").read_bytes(),
                R682.canonical_json_bytes(self.edition),
            )
            self.assertEqual(
                (artifact_root / "semantic_frame_v3_onomastic.md").read_bytes(),
                R682.render_markdown(self.edition).encode("utf-8"),
            )
            self.assertEqual(
                (artifact_root / "semantic_frame_v3_onomastic.audit").read_bytes(),
                R682.canonical_json_bytes(self.audit),
            )


if __name__ == "__main__":
    unittest.main()
