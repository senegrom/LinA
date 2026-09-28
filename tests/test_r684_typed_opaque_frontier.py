from __future__ import annotations

import copy
import csv
import importlib.util
import io
import json
import re
import sys
import tempfile
import time
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r684_typed_opaque_frontier.py"
RESULTS = REPO / "analysis/r684_typed_opaque_frontier_results.txt"
AUDIT = REPO / "reports/r684/semantic_frame_v3_frontier_audit.json"
CATALOGUE = REPO / "reports/r684/typed_opaque_frontier_catalogue.json"
REFS = REPO / "reports/r684/opaque_frontier_refs.tsv"
ARTIFACT_JSON = REPO / "artifacts/r684/semantic_frame_v3_frontier.json"
ARTIFACT_MARKDOWN = REPO / "artifacts/r684/semantic_frame_v3_frontier.md"
ARTIFACT_AUDIT = REPO / "artifacts/r684/semantic_frame_v3_frontier.audit"
SCHEMA = REPO / "docs/schemas/r684_semantic_frame_v3_frontier.schema.json"
R682_SCHEMA = REPO / "docs/schemas/r682_semantic_frame_v3_onomastic.schema.json"
R655 = REPO / "reports/r655/clean_core.json"
R656 = REPO / "reports/r656/clean_core_recurrence.json"
R657 = REPO / "reports/r657/support_conditioned_labels.json"
R657_P38 = REPO / "reports/r657/P38_support_replication_prediction.json"
R658 = REPO / "reports/r658/clean_core_sign_catalogue_audit.json"
R661 = REPO / "reports/r661/priority_sign_deployment_modes.json"
R662 = REPO / "reports/r662/sign_deployment_classifier.json"
R669_TSV = REPO / "reports/r669/numbered_sign_masked_recovery.tsv"
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"

SCRIPT_SHA256 = "8705232b973ad074d9e656a9c82d73d25148d2688900c30d35cf014115719a58"

SPEC = importlib.util.spec_from_file_location("r684_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R684 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R684
SPEC.loader.exec_module(R684)


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_json_schema(
    value: object, schema: dict[str, object], root: dict[str, object], path: str = "$"
) -> None:
    """Validate the JSON-Schema subset used by the complete R682/R684 contracts."""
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
            list(expected_type)
            if isinstance(expected_type, list)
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


def walk_keys_and_strings(value: object) -> tuple[set[str], set[str]]:
    keys: set[str] = set()
    strings: set[str] = set()

    def visit(item: object) -> None:
        if isinstance(item, dict):
            for key, child in item.items():
                keys.add(key)
                visit(child)
        elif isinstance(item, list):
            for child in item:
                visit(child)
        elif isinstance(item, str):
            strings.add(item)

    visit(value)
    return keys, strings


class R684TypedOpaqueFrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        started = time.monotonic()
        result = R684.generate()
        cls.evaluate_seconds = time.monotonic() - started
        cls.edition = result["edition"]
        cls.audit = result["audit"]
        cls.catalogue = result["catalogue"]
        cls.tsv_rows = result["refs"]
        cls.paths = result["paths"]
        cls.refs = [
            ref
            for record in cls.edition["records"]
            for line in record["lines"]
            for ref in line["opaque_frontier_refs"]
        ]
        cls.lines = [
            line for record in cls.edition["records"] for line in record["lines"]
        ]
        cls.schema = load_json(SCHEMA)
        cls.r682_schema = load_json(R682_SCHEMA)

    def test_pins_checked_outputs_and_deterministic_serializers(self) -> None:
        self.assertEqual(R684.pinned_sha256(SCRIPT, SCRIPT_SHA256), SCRIPT_SHA256)
        manifest = R684.require_pins()
        self.assertEqual(set(manifest), {R684.relative(path) for path in R684.PINNED_SHA256})
        for path, expected in R684.PINNED_SHA256.items():
            self.assertEqual(R684.pinned_sha256(path, expected), expected)
            self.assertEqual(
                manifest[R684.relative(path)],
                {"sha256": expected, "policy": "EXACT_BYTES"},
            )

        self.assertEqual(AUDIT.read_bytes(), R684.canonical_json_bytes(self.audit))
        self.assertEqual(
            CATALOGUE.read_bytes(), R684.canonical_json_bytes(self.catalogue)
        )
        self.assertEqual(REFS.read_bytes(), R684.tsv_bytes(self.tsv_rows))
        self.assertEqual(
            RESULTS.read_bytes(), R684.results_text(self.audit).encode("utf-8")
        )
        # artifacts/r684/ is gitignored (rebuild-only, --write-artifacts): each is compared when present, and on a
        # fresh clone there is nothing to compare
        rendered = R684.render_markdown(self.edition).encode("utf-8")
        for artifact, expected in (
            (ARTIFACT_JSON, R684.canonical_json_bytes(self.edition)),
            (ARTIFACT_MARKDOWN, rendered),
            (ARTIFACT_AUDIT, R684.canonical_json_bytes(self.audit)),
        ):
            if artifact.exists():
                self.assertEqual(artifact.read_bytes(), expected)
        self.assertEqual(self.paths, {})
        self.assertEqual(R684.tsv_bytes(self.tsv_rows), R684.tsv_bytes(self.tsv_rows))
        self.assertEqual(R684.results_text(self.audit), R684.results_text(self.audit))
        self.assertLess(self.evaluate_seconds, 900.0)

    def test_complete_closed_schema_and_inherited_r682_contract(self) -> None:
        new_defs = {
            "r682OverlayIdentity",
            "r684Manifest",
            "opaqueFrontierContext",
            "opaqueFrontierRef",
            "typedOpaqueCatalogue",
            "r684Audit",
        }
        self.assertTrue(new_defs <= set(self.schema["$defs"]))
        for name, definition in self.r682_schema["$defs"].items():
            if name != "line":
                self.assertEqual(self.schema["$defs"][name], definition)
        r684_line = copy.deepcopy(self.schema["$defs"]["line"])
        r684_line["required"].remove("opaque_frontier_refs")
        r684_line["properties"].pop("opaque_frontier_refs")
        self.assertEqual(r684_line, self.r682_schema["$defs"]["line"])
        for name, definition in self.r682_schema["properties"].items():
            if name not in {"round", "schema_version", "status"}:
                self.assertEqual(self.schema["properties"][name], definition)

        validate_json_schema(self.edition, self.schema, self.schema)
        validate_json_schema(
            self.catalogue, self.schema["$defs"]["typedOpaqueCatalogue"], self.schema
        )
        validate_json_schema(
            self.audit, self.schema["$defs"]["r684Audit"], self.schema
        )
        restored = R684.strip_r684_restore_r682(self.edition)
        validate_json_schema(restored, self.r682_schema, self.r682_schema)

        diplomatic = self.edition["records"][0]["lines"][0]["diplomatic"]
        diplomatic["unexpected"] = True
        try:
            with self.assertRaises(AssertionError):
                validate_json_schema(self.edition, self.schema, self.schema)
        finally:
            diplomatic.pop("unexpected")
        self.refs[0]["unexpected"] = True
        try:
            with self.assertRaises(AssertionError):
                validate_json_schema(self.edition, self.schema, self.schema)
        finally:
            self.refs[0].pop("unexpected")
        self.catalogue["next_evidence_blockers"][0]["unexpected"] = True
        try:
            with self.assertRaises(AssertionError):
                validate_json_schema(
                    self.catalogue,
                    self.schema["$defs"]["typedOpaqueCatalogue"],
                    self.schema,
                )
        finally:
            self.catalogue["next_evidence_blockers"][0].pop("unexpected")
        self.audit["exact_join"]["unexpected"] = True
        try:
            with self.assertRaises(AssertionError):
                validate_json_schema(
                    self.audit, self.schema["$defs"]["r684Audit"], self.schema
                )
        finally:
            self.audit["exact_join"].pop("unexpected")

    def test_exact_join_recurrence_sites_and_tsv_bijection(self) -> None:
        self.assertEqual(len(self.refs), 93)
        self.assertEqual(len(self.tsv_rows), 93)
        json_by_id = {ref["reference_id"]: ref for ref in self.refs}
        tsv_by_id = {row["reference_id"]: row for row in self.tsv_rows}
        self.assertEqual(set(json_by_id), set(tsv_by_id))
        self.assertEqual(len(json_by_id), 93)
        self.assertEqual(
            list(csv.DictReader(io.StringIO(REFS.read_text(encoding="utf-8")), delimiter="\t")),
            self.tsv_rows,
        )

        baseline = load_json(BASELINE)
        r655 = load_json(R655)
        for ref in self.refs:
            target = r655["tokens"][ref["r655_index_0based"]]
            self.assertEqual(target["record"], ref["inscription_id"])
            self.assertEqual(target["token"], ref["r655_source_token"])
            document = baseline[ref["inscription_id"]]
            index = ref["baseline_word_index_0based"]
            self.assertEqual(document["transliteratedWords"][index], ref["transliteration_token"])
            self.assertEqual(document["words"][index], ref["sign_token"])
            self.assertEqual(tsv_by_id[ref["reference_id"]]["inscription_id"], ref["inscription_id"])
            self.assertEqual(
                tsv_by_id[ref["reference_id"]]["baseline_word_index_0based"], str(index)
            )

        self.assertEqual(
            Counter(ref["surface_alignment_status"] for ref in self.refs),
            Counter({"RAW_EXACT": 89, "DECLARED_SUBSCRIPT_NORMALIZED": 4}),
        )
        normalized = {
            (
                item["inscription_id"],
                item["r655_source_token"],
                item["baseline_token"],
            )
            for item in self.audit["exact_join"]["declared_normalized_spans"]
        }
        self.assertEqual(
            normalized,
            {
                ("HT122b", "*306-KI-TA2", "*306-KI-TA₂"),
                ("KEZb6", "PU2", "PU₂"),
                ("PKZa16", "PU2", "PU₂"),
                ("MILZb1", "PA3-SI-*47", "PA₃-SI-*47"),
            },
        )
        self.assertEqual(
            len({(ref["inscription_id"], ref["line_no_1based"]) for ref in self.refs}),
            89,
        )
        self.assertEqual(len({ref["physical_artifact_id"] for ref in self.refs}), 84)
        self.assertEqual(
            Counter(ref["dependence_site_provenance"] for ref in self.refs),
            Counter({"BASELINE_FINDSPOT": 92, "R655_GROUP_FALLBACK_NOT_FINDSPOT": 1}),
        )
        self.assertEqual(
            {
                ref["inscription_id"]
                for ref in self.refs
                if ref["dependence_site_provenance"]
                == "R655_GROUP_FALLBACK_NOT_FINDSPOT"
            },
            {"DRAZg1"},
        )
        known_sites = {
            ref["dependence_site_or_r655_group"]
            for ref in self.refs
            if ref["dependence_site_provenance"] == "BASELINE_FINDSPOT"
        }
        all_strata = {ref["dependence_site_or_r655_group"] for ref in self.refs}
        self.assertEqual((len(known_sites), len(all_strata)), (26, 27))
        self.assertIn("REST", all_strata - known_sites)

        recurrence = self.catalogue["recurrence_evidence"]
        self.assertEqual(len(recurrence), 85)
        self.assertEqual(
            Counter(item["recurrence_class"] for item in recurrence),
            Counter(
                {
                    "HAPAX": 77,
                    "INDEPENDENT_CROSS_SITE_REPEAT": 3,
                    "INDEPENDENT_SAME_SITE_REPEAT": 4,
                    "SAME_OBJECT_FACE_REPEAT": 1,
                }
            ),
        )
        self.assertEqual(
            Counter(ref["recurrence_class"] for ref in self.refs),
            Counter(
                {
                    "HAPAX": 77,
                    "INDEPENDENT_CROSS_SITE_REPEAT": 6,
                    "INDEPENDENT_SAME_SITE_REPEAT": 8,
                    "SAME_OBJECT_FACE_REPEAT": 2,
                }
            ),
        )
        self.assertTrue(self.audit["recurrence"]["located_aggregate_crosscheck"]["all_aggregates_exact"])

    def test_numbered_sign_projection_and_blocker_units(self) -> None:
        codepoints = {item["evidence_id"]: item for item in self.catalogue["codepoint_evidence"]}
        deployments = {item["evidence_id"]: item for item in self.catalogue["deployment_evidence"]}
        values = {item["evidence_id"]: item for item in self.catalogue["value_search_evidence"]}
        blockers = {item["evidence_id"]: item for item in self.catalogue["next_evidence_blockers"]}
        deployment_signs = {item["sign"] for item in deployments.values()}
        for ref in self.refs:
            signs = R684.STAR_SIGN_RE.findall(R684.normalize_token(ref["transliteration_token"]))
            self.assertEqual([codepoints[eid]["sign"] for eid in ref["codepoint_evidence_ids"]], signs)
            self.assertEqual([values[eid]["sign"] for eid in ref["value_search_evidence_ids"]], signs)
            self.assertEqual(
                [deployments[eid]["sign"] for eid in ref["deployment_evidence_ids"]],
                [sign for sign in signs if sign in deployment_signs],
            )
            self.assertEqual(
                [blockers[eid]["sign"] for eid in ref["next_blocker_evidence_ids"]],
                signs if signs else [None],
            )
            self.assertEqual(
                [blockers[eid]["next_blocker_class"] for eid in ref["next_blocker_evidence_ids"]],
                ref["next_blocker_classes"],
            )

        self.assertEqual(
            Counter(ref["numbered_sign_value_status"] for ref in self.refs),
            Counter({"UNVALUED": 84, "NOT_APPLICABLE_NO_NUMBERED_SIGN": 9}),
        )
        self.assertEqual(
            Counter(
                ref["shape_class"]
                for ref in self.refs
                if ref["numbered_sign_value_status"] == "NOT_APPLICABLE_NO_NUMBERED_SIGN"
            ),
            Counter({"ISOLATED-SIGN": 4, "OTHER": 3, "NUMERAL-BEARING": 2}),
        )
        self.assertEqual(len(codepoints), 55)
        self.assertEqual(sum(item["mapped_in_r620"] for item in codepoints.values()), 48)
        self.assertEqual(
            {item["sign"] for item in codepoints.values() if not item["mapped_in_r620"]},
            {"*347", "*356", "*357", "*359", "*360", "*801", "*809"},
        )
        self.assertEqual(sum(len(ref["codepoint_evidence_ids"]) for ref in self.refs), 93)
        self.assertEqual(sum(len(ref["deployment_evidence_ids"]) for ref in self.refs), 38)
        self.assertEqual(sum(bool(ref["deployment_evidence_ids"]) for ref in self.refs), 36)
        self.assertEqual(sum(len(ref["value_search_evidence_ids"]) for ref in self.refs), 93)
        self.assertEqual(sum(len(ref["next_blocker_evidence_ids"]) for ref in self.refs), 102)
        self.assertEqual(len(blockers), 56)
        self.assertTrue(
            all(
                not item["automatic_unlock"]
                and not item["sufficient_for_reading"]
                and not item["promotion_allowed"]
                for item in blockers.values()
            )
        )

        searched_by_sign = {item["sign"]: item["searched"] for item in values.values()}
        searched_links = sum(
            searched_by_sign[sign]
            for ref in self.refs
            for sign in R684.STAR_SIGN_RE.findall(R684.normalize_token(ref["transliteration_token"]))
        )
        searched_tokens = sum(
            any(
                searched_by_sign[sign]
                for sign in R684.STAR_SIGN_RE.findall(R684.normalize_token(ref["transliteration_token"]))
            )
            for ref in self.refs
        )
        self.assertEqual((searched_links, 93 - searched_links, searched_tokens), (49, 44, 47))
        self.assertEqual(
            Counter(ref["value_search_status"] for ref in self.refs),
            Counter(
                {
                    "R669_SEARCHED_ABSTAIN": 42,
                    "R669_MIXED_SEARCHED_AND_INELIGIBLE_ALL_ABSTAIN": 5,
                    "R669_NOT_SEARCHED_INELIGIBLE_ABSTAIN": 37,
                    "NOT_APPLICABLE_NO_NUMBERED_SIGN": 9,
                }
            ),
        )
        mixed = {
            (ref["inscription_id"], R684.normalize_token(ref["transliteration_token"]))
            for ref in self.refs
            if ref["value_search_status"]
            == "R669_MIXED_SEARCHED_AND_INELIGIBLE_ALL_ABSTAIN"
        }
        self.assertEqual(
            mixed,
            {
                ("HT123+124b", "*188-*308"),
                ("HT24b", "*539-*118"),
                ("HT94a", "*318-*306"),
                ("HTWa1025", "*905-*301"),
                ("KHWc2065", "*805-*351"),
            },
        )
        repeated = [
            ref for ref in self.refs if R684.normalize_token(ref["transliteration_token"]) == "*301-*301"
        ]
        self.assertEqual(len(repeated), 2)
        self.assertTrue(
            all(
                len(ref["codepoint_evidence_ids"]) == 2
                and len(set(ref["codepoint_evidence_ids"])) == 1
                and len(ref["next_blocker_evidence_ids"]) == 2
                for ref in repeated
            )
        )

        r661 = {item["sign"]: item for item in load_json(R661)["priority_signs"]}
        r662 = {item["sign"]: item for item in load_json(R662)["targets"]}
        projection_661 = {
            "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE": "DUAL_DEPLOYMENT_MOBILE_PATTERN",
            "WORD_MOBILE_WITH_SINGLE_STANDALONE_CANDIDATE": "WORD_MOBILE_SINGLE_STANDALONE_PATTERN",
            "WORD_BOUND_INITIAL_BASE_CANDIDATE": "WORD_BOUND_INITIAL_BASE_PATTERN",
            "SUPPORT_RESTRICTED_WORD_BASE_CANDIDATE": "SUPPORT_RESTRICTED_WORD_BASE_PATTERN",
        }
        projection_662 = {
            "SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT": "CONTROL_LIKE_DEPLOYMENT_PATTERN",
            "OUT_OF_DISTRIBUTION_ABSTAIN": "OOD_ABSTAIN",
            "IN_DISTRIBUTION_AMBIGUOUS": "IN_DISTRIBUTION_AMBIGUOUS",
        }
        by_sign = {item["sign"]: item for item in deployments.values()}
        self.assertEqual(set(by_sign), set(r661))
        self.assertEqual(set(by_sign), set(r662))
        for sign, item in by_sign.items():
            self.assertEqual(item["descriptive_deployment_pattern"], projection_661[r661[sign]["deployment_class"]])
            self.assertEqual(item["heldout_deployment_result"], projection_662[r662[sign]["verdict"]])
            self.assertNotIn("CANDIDATE", item["descriptive_deployment_pattern"])
        self.assertEqual(
            self.catalogue["deployment_method_context"]["statistic_scope"],
            "GLOBAL_CONTROL_NOT_PER_SIGN_REPLICATION",
        )
        self.assertFalse(
            self.catalogue["value_search_method_context"]["digitizations_are_independent_witnesses"]
        )

    def test_r657_is_downgraded_legacy_evidence_with_live_p38(self) -> None:
        source = load_json(R657)
        p38_source = load_json(R657_P38)
        aggregate = self.catalogue["r657_exploratory_association"]
        type_rows = self.catalogue["r657_type_evidence"]
        p38 = self.catalogue["r657_p38_future_replication"]
        self.assertEqual((len(type_rows), aggregate["occurrences"]), (7, 14))
        self.assertEqual(
            (aggregate["exact_support_matches"], aggregate["broad_support_matches"]),
            (6, 7),
        )
        for name, observed in (("exact_support_test", 6), ("broad_support_test", 7)):
            test = aggregate["tests"][name]
            self.assertEqual(
                (test["observed_matched_pairs"], test["tail_pairings"], test["total_pairings"]),
                (observed, 45, 135135),
            )
            self.assertAlmostEqual(test["exact_p_greater_equal"], 1 / 3003, places=15)
        self.assertEqual(aggregate["individual_promotions"], [])
        self.assertFalse(aggregate["inferential_promotion_allowed"])
        self.assertEqual((aggregate["same_site_pairs"], aggregate["cross_site_pairs"]), (4, 3))
        self.assertIn(
            "GLOBAL_PAIRING_NULL_DOES_NOT_PRESERVE_SUPPORT_OR_SITE_DEPENDENCE",
            aggregate["caveats"],
        )
        self.assertIn("FOUR_OF_SEVEN_PAIRS_ARE_SAME_SITE", aggregate["caveats"])

        source_by_surface = {
            R684.normalize_token(item["token"]): item for item in source["candidates"]
        }
        output_by_surface = {
            R684.normalize_token(item["surface"]): item for item in type_rows
        }
        self.assertEqual(set(source_by_surface), set(output_by_surface))
        safe_keys = {
            "evidence_id",
            "evidence_kind",
            "source_round",
            "status",
            "replication_status",
            "surface",
            "records",
            "sites",
            "exact_supports",
            "broad_support",
            "exact_support_match",
            "broad_support_match",
            "individual_promotion",
            "r656_recurrence_class",
            "reading_status",
            "role_status",
            "inferential_promotion_allowed",
        }
        for surface, item in output_by_surface.items():
            source_item = source_by_surface[surface]
            self.assertEqual(set(item), safe_keys)
            self.assertEqual(item["records"], source_item["records"].split(";"))
            self.assertEqual(item["sites"], source_item["sites"].split(";"))
            self.assertEqual(item["exact_supports"], source_item["exact_supports"].split(";"))
            self.assertEqual(item["broad_support"], source_item["broad_support"])
            self.assertEqual(item["individual_promotion"], "NONE_FREQUENCY_TWO")
            self.assertIn(
                item["r656_recurrence_class"],
                {"INDEPENDENT_CROSS_SITE_REPEAT", "INDEPENDENT_SAME_SITE_REPEAT"},
            )
            self.assertEqual((item["reading_status"], item["role_status"]), ("OPAQUE", "ABSTAIN"))
            self.assertFalse(item["inferential_promotion_allowed"])

        r657_ids = {item["evidence_id"]: item for item in type_rows}
        counts = Counter(
            ref["r657_exploratory_evidence_id"]
            for ref in self.refs
            if ref["r657_exploratory_evidence_id"] is not None
        )
        self.assertEqual(set(counts), set(r657_ids))
        self.assertEqual(set(counts.values()), {2})
        self.assertEqual(sum(counts.values()), 14)
        self.assertEqual(sum(ref["r657_exploratory_evidence_id"] is None for ref in self.refs), 79)
        for ref in self.refs:
            evidence_id = ref["r657_exploratory_evidence_id"]
            if evidence_id is not None:
                item = r657_ids[evidence_id]
                self.assertIn(ref["inscription_id"], item["records"])
                self.assertEqual(
                    R684.normalize_token(ref["transliteration_token"]),
                    R684.normalize_token(item["surface"]),
                )

        self.assertEqual(p38["prediction_id"], p38_source["prediction_id"])
        self.assertEqual(p38["unit"], p38_source["unit"])
        self.assertEqual(p38["targets"], p38_source["targets"])
        self.assertEqual(p38["success"], p38_source["success"])
        self.assertEqual(p38["failure"], p38_source["failure"])
        self.assertEqual(p38["exclusions"], p38_source["exclusions"])
        self.assertEqual(p38["claim_ceiling"], p38_source["claim_ceiling"])
        self.assertEqual(p38["status"], "LIVE_FUTURE_EVIDENCE")
        self.assertFalse(p38["evaluated_in_r684"])
        self.assertFalse(p38["inferential_promotion_allowed"])
        self.assertFalse(self.audit["r657_legacy_exploratory_association"]["science_recomputed"])
        self.assertEqual(
            self.audit["r657_legacy_exploratory_association"][
                "post_hoc_site_sensitivities_included"
            ],
            0,
        )

    def test_candidate_renderer_and_promotion_firewalls(self) -> None:
        source657 = load_json(R657)
        forbidden_values = {
            source657["class_level_verdict"],
            source657["promotion_ceiling"],
            *(item["function_candidate"] for item in source657["candidates"]),
        }
        rows669 = list(
            csv.DictReader(R669_TSV.read_text(encoding="utf-8").splitlines(), delimiter="\t")
        )
        forbidden_values.update(
            row[key]
            for row in rows669
            for key in ("top_candidate", "A_top_candidate", "B_top_candidate")
            if row[key]
        )
        forbidden_keys = {
            "function_candidate",
            "class_level_verdict",
            "promotion_ceiling",
            "top_candidate",
            "A_top_candidate",
            "B_top_candidate",
            "candidate_results",
            "directions",
            "values",
            "provisional_value",
        }
        keys, strings = walk_keys_and_strings(
            [self.catalogue, self.refs, self.edition["opaque_frontier_context"]]
        )
        self.assertFalse(keys & forbidden_keys)
        self.assertFalse(strings & forbidden_values)

        self.assertEqual(
            Counter(line["confidence"]["lexical_semantics"] for line in self.lines),
            Counter({"NONE": 3913}),
        )
        slots = [slot for line in self.lines for slot in line["structural_frame"]["slots"]]
        self.assertEqual(sum(len(slot.get("lexical_evidence_refs", [])) for slot in slots), 0)
        inherited = [hypothesis for line in self.lines for hypothesis in line["hypotheses"]]
        optional = self.edition["optional_person_place_hypotheses"]
        self.assertEqual((len(inherited), sum(bool(item.get("enabled")) for item in inherited)), (610, 0))
        self.assertEqual((len(optional), sum(bool(item["enabled"]) for item in optional)), (4, 0))
        self.assertTrue(
            all(
                ref["reading_status"] == "OPAQUE"
                and ref["role_status"] == "ABSTAIN"
                and not ref["lexical_evidence"]
                and not ref["semantic_mutation_allowed"]
                and not ref["hypothesis_enabled"]
                for ref in self.refs
            )
        )

        markdown = R684.render_markdown(self.edition)
        self.assertEqual(markdown.count("  - opaque frontier: "), 93)
        self.assertIn("OPAQUE is lexical/semantic interpretation status", markdown)
        self.assertIn("candidate syllables are neither imported nor rendered", markdown)
        sentinel = "R684_FORBIDDEN_CANDIDATE_SENTINEL"
        value_item = self.edition["opaque_frontier_catalogue"]["value_search_evidence"][0]
        value_item["top_candidate"] = sentinel
        try:
            self.assertNotIn(sentinel, R684.render_markdown(self.edition))
        finally:
            value_item.pop("top_candidate")
        blocker = self.edition["opaque_frontier_catalogue"]["next_evidence_blockers"][0]
        blocker["promotion_allowed"] = True
        try:
            with self.assertRaises(AssertionError):
                R684.render_markdown(self.edition)
        finally:
            blocker["promotion_allowed"] = False
        original_value_status = self.refs[0]["numbered_sign_value_status"]
        self.refs[0]["numbered_sign_value_status"] = "PROVISIONAL_VALUE"
        try:
            with self.assertRaises(AssertionError):
                R684.render_markdown(self.edition)
        finally:
            self.refs[0]["numbered_sign_value_status"] = original_value_status

    def test_exact_reversal_and_raw_source_guards(self) -> None:
        before = R684.canonical_hash(self.edition)
        restored = R684.strip_r684_restore_r682(self.edition)
        self.assertEqual(R684.canonical_hash(self.edition), before)
        self.assertEqual(R684.canonical_hash(restored), R684.R682_EDITION_SHA256)
        self.assertEqual(
            R684.canonical_hash(restored),
            self.audit["reversible_gate"]["r682_sha256_after_stripping_r684"],
        )
        self.assertTrue(self.audit["reversible_gate"]["r682_preserved_exactly"])
        self.assertFalse(self.audit["r682_rebuild"]["r682_edition_mutated_before_copy"])
        self.assertTrue(self.audit["canonical_translation_sentinel"]["unchanged"])
        self.assertEqual(
            self.audit["canonical_translation_sentinel"]["sha256_before"],
            self.audit["canonical_translation_sentinel"]["sha256_after"],
        )
        self.assertTrue(self.audit["invariants"]["all_direct_and_r682_external_raw_bytes_guarded"])
        for key in (
            "candidate_syllables_imported",
            "canonical_translation_write_attempts",
            "source_write_attempts",
            "semantic_mutations",
            "reading_role_value_promotions",
        ):
            self.assertEqual(self.audit["invariants"][key], 0)

        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "guarded-source.bin"
            source.write_bytes(b"original")
            pins = {**R684.PINNED_SHA256, source: R684.sha256(source)}

            def mutate_and_return() -> tuple[object, object, object, object]:
                source.write_bytes(b"mutated")
                return self.edition, self.audit, self.catalogue, self.tsv_rows

            with patch.object(R684, "PINNED_SHA256", pins), patch.object(
                R684, "evaluate", mutate_and_return
            ):
                with self.assertRaisesRegex(AssertionError, "raw-byte guard"):
                    R684.generate()

            source.write_bytes(b"original")

            def mutate_and_raise() -> tuple[object, object, object, object]:
                source.write_bytes(b"mutated-then-error")
                raise RuntimeError("injected evaluation failure")

            with patch.object(R684, "PINNED_SHA256", pins), patch.object(
                R684, "evaluate", mutate_and_raise
            ):
                with self.assertRaisesRegex(AssertionError, "raw-byte guard"):
                    R684.generate()


if __name__ == "__main__":
    unittest.main()
