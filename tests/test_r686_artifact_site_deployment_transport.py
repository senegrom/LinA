from __future__ import annotations

import copy
import csv
import importlib.util
import io
import json
import math
import re
import sys
import tempfile
import time
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r686_artifact_site_deployment_transport.py"
RESULTS = REPO / "analysis/r686_artifact_site_deployment_transport_results.txt"
REPORT = REPO / "reports/r686/artifact_site_deployment_transport.json"
OCCURRENCE_TSV = REPO / "reports/r686/deployment_occurrence_ledger.tsv"
CONTROL_TSV = REPO / "reports/r686/control_transport_scores.tsv"
TARGET_TSV = REPO / "reports/r686/target_transport_scores.tsv"
FRONTIER_TSV = REPO / "reports/r686/frontier_impact.tsv"
SCHEMA = REPO / "docs/schemas/r686_artifact_site_deployment_transport.schema.json"
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
R662 = REPO / "reports/r662/sign_deployment_classifier.json"
R679 = REPO / "reports/r679/transcription_review_queue.tsv"
R684_REFS = REPO / "reports/r684/opaque_frontier_refs.tsv"
R669_SCRIPT = REPO / "analysis/r669_la_numbered_sign_masked_recovery.py"

EXPECTED_SHA256 = {
    SCRIPT: "39dba83cc0aab6cbc7e92fd006077966141bcb4faf2658491716011c91542ff7",
    RESULTS: "77223bd1bcd88c6a49fe92780271cf50d838e9de24e65b5a1a838df0b57e04ff",
    REPORT: "d2d14fa7411eca77d7b23d48203944b17436ab920b4da849cfe51e3a765306c2",
    OCCURRENCE_TSV: "7dbb8364fba6d2222e9711a6de652d5ec0819220d2e722aad0c51ee423aff352",
    CONTROL_TSV: "e2cad82507eda2f9023b3105cda95ae2f87ef03677cd9bcac5af55e28807d49f",
    TARGET_TSV: "bd69f51de0bdb7f6b77d711ea38c84af65b8118b8983bf72c3ff7d508a4251d0",
    FRONTIER_TSV: "d58a8b0d63113713a6275ba24d103b462813b342885e400dc0c53c8f29b0e723",
}

R684_PROTECTED_PATHS = (
    REPO / "analysis/r684_typed_opaque_frontier.py",
    REPO / "analysis/r684_typed_opaque_frontier_results.txt",
    REPO / "reports/r684/semantic_frame_v3_frontier_audit.json",
    REPO / "reports/r684/typed_opaque_frontier_catalogue.json",
    REPO / "reports/r684/opaque_frontier_refs.tsv",
    REPO / "artifacts/r684/semantic_frame_v3_frontier.json",
    REPO / "artifacts/r684/semantic_frame_v3_frontier.md",
    REPO / "artifacts/r684/semantic_frame_v3_frontier.audit",
)

PRIMARY = "PRIMARY_TABLET_ONLY_HT_NON_HT_TRANSPORT"
ALL_SUPPORT = "SENSITIVITY_ALL_SUPPORT_HT_NON_HT_TRANSPORT"
STRICT = "SENSITIVITY_STRICT_NON_HT_TABLET_NON_TABLET_TRANSPORT"
FULL = "SENSITIVITY_FULL_CORPUS_ARTIFACT_EQUAL_LOO_NON_TRANSPORT"
R679_PANEL = "SENSITIVITY_R679_RECORD_EXCLUSION_PRIMARY_TRANSPORT"
PANEL_IDS = (PRIMARY, ALL_SUPPORT, STRICT, FULL, R679_PANEL)
TARGETS = ("*301", "*306", "*118", "*314", "*47", "*333", "*805")
FRONTIER_IDS = (
    "R684-R000014",
    "R684-R000040",
    "R684-R000051",
    "R684-R000064",
    "R684-R000085",
)

SPEC = importlib.util.spec_from_file_location("r686_contract_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R686 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R686
SPEC.loader.exec_module(R686)


def load_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"expected object: {path}")
    return value


def load_tsv(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8")), delimiter="\t"))


def validate_json_schema(
    value: object, schema: dict[str, object], root: dict[str, object], path: str = "$"
) -> None:
    """Validate the JSON-Schema subset used by the closed R686 contract."""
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


def all_panels(report: dict[str, object]) -> dict[str, dict[str, object]]:
    primary = report["controlling_panel"]
    sensitivities = report["named_sensitivities"]
    return {primary["panel_id"]: primary, **sensitivities}


def walk_keys_and_strings(value: object) -> tuple[set[str], list[str]]:
    keys: set[str] = set()
    strings: list[str] = []

    def visit(item: object) -> None:
        if isinstance(item, dict):
            for key, child in item.items():
                keys.add(key)
                visit(child)
        elif isinstance(item, list):
            for child in item:
                visit(child)
        elif isinstance(item, str):
            strings.append(item)

    visit(value)
    return keys, strings


def independent_quantile(distribution: Counter[int], population: int, q: float) -> int:
    rank = int(q * (population - 1))
    seen = 0
    for value in sorted(distribution):
        seen += distribution[value]
        if seen > rank:
            return value
    raise AssertionError("empty distribution")


class SemanticLayerGuard(dict):
    """A baseline record that fails if the semantic translation layer is touched."""

    @staticmethod
    def _check(key: object) -> None:
        if key == "translatedWords":
            raise AssertionError("semantic translation layer was accessed")

    def get(self, key: object, default: object = None) -> object:
        self._check(key)
        return super().get(key, default)

    def __getitem__(self, key: object) -> object:
        self._check(key)
        return super().__getitem__(key)


class R686ArtifactSiteDeploymentTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = load_json(SCHEMA)
        cls.checked_report = load_json(REPORT)
        cls.checked_occurrence_rows = load_tsv(OCCURRENCE_TSV)
        cls.checked_control_rows = load_tsv(CONTROL_TSV)
        cls.checked_target_rows = load_tsv(TARGET_TSV)
        cls.checked_frontier_rows = load_tsv(FRONTIER_TSV)

        tracked = tuple(dict.fromkeys((
            *R686.PINNED_SHA256,
            *R684_PROTECTED_PATHS,
            REPORT,
            OCCURRENCE_TSV,
            CONTROL_TSV,
            TARGET_TSV,
            FRONTIER_TSV,
            RESULTS,
        )))
        # artifacts/r684/ is gitignored (rebuild-only) and absent on a fresh clone; absent must stay absent
        cls.tracked_before = {path: R686.sha256(path) if path.exists() else None for path in tracked}
        started = time.monotonic()
        cls.result = R686.generate(reports=False, permutations=100000)
        cls.evaluate_seconds = time.monotonic() - started
        cls.tracked_after = {path: R686.sha256(path) if path.exists() else None for path in tracked}
        cls.report = cls.result["report"]
        cls.occurrence_rows = cls.result["occurrence_rows"]
        cls.control_rows = cls.result["control_rows"]
        cls.target_rows = cls.result["target_rows"]
        cls.frontier_rows = cls.result["frontier_rows"]

    def test_checked_bytes_pins_full_determinism_and_no_writes(self) -> None:
        self.assertEqual(self.tracked_before, self.tracked_after)
        self.assertEqual(
            set(self.result),
            {"report", "occurrence_rows", "control_rows", "target_rows", "frontier_rows"},
        )
        self.assertNotIn("edition", self.result)
        self.assertNotIn("overlay", self.result)
        self.assertLess(self.evaluate_seconds, 600.0)

        for path, expected in EXPECTED_SHA256.items():
            self.assertEqual(R686.pinned_sha256(path, expected), expected)
        manifest = R686.require_pins()
        self.assertEqual(set(manifest), {R686.relative(path) for path in R686.PINNED_SHA256})
        for path, expected in R686.PINNED_SHA256.items():
            self.assertEqual(R686.pinned_sha256(path, expected), expected)
            self.assertEqual(
                manifest[R686.relative(path)],
                {"sha256": expected, "policy": "EXACT_BYTES"},
            )

        self.assertEqual(self.report, self.checked_report)
        self.assertEqual(self.occurrence_rows, self.checked_occurrence_rows)
        self.assertEqual(self.control_rows, self.checked_control_rows)
        self.assertEqual(self.target_rows, self.checked_target_rows)
        self.assertEqual(self.frontier_rows, self.checked_frontier_rows)
        self.assertEqual(REPORT.read_bytes(), R686.canonical_json_bytes(self.report))
        self.assertEqual(
            OCCURRENCE_TSV.read_bytes(),
            R686.tsv_bytes(self.occurrence_rows, R686.OCCURRENCE_FIELDS),
        )
        self.assertEqual(
            CONTROL_TSV.read_bytes(),
            R686.tsv_bytes(self.control_rows, R686.CONTROL_FIELDS),
        )
        self.assertEqual(
            TARGET_TSV.read_bytes(),
            R686.tsv_bytes(self.target_rows, R686.TARGET_FIELDS),
        )
        self.assertEqual(
            FRONTIER_TSV.read_bytes(),
            R686.tsv_bytes(self.frontier_rows, R686.FRONTIER_FIELDS),
        )
        self.assertEqual(
            RESULTS.read_bytes(), R686.results_text(self.report).encode("utf-8")
        )

    def test_complete_closed_standalone_schema(self) -> None:
        self.assertIn("standalone post-discovery calibration", self.schema["$comment"])
        validate_json_schema(self.report, self.schema, self.schema)

        mutations = []
        bad = copy.deepcopy(self.report)
        bad["edition"] = {}
        mutations.append(bad)
        bad = copy.deepcopy(self.report)
        bad["controlling_panel"]["targets"]["*118"]["directions"][0]["reading"] = "x"
        mutations.append(bad)
        bad = copy.deepcopy(self.report)
        bad["controlling_panel"]["permutation_test"]["distribution"][0]["tail"] = 1
        mutations.append(bad)
        bad = copy.deepcopy(self.report)
        bad["named_sensitivities"]["UNREGISTERED_PANEL"] = {}
        mutations.append(bad)
        bad = copy.deepcopy(self.report)
        bad["manifest"]["exact_input_pins"]["untracked"] = {
            "policy": "EXACT_BYTES", "sha256": "0" * 64
        }
        mutations.append(bad)
        bad = copy.deepcopy(self.report)
        bad["empirical_loo_compatibility_rank_contract"][
            "formal_exchangeable_conformal_p_value"
        ] = True
        mutations.append(bad)
        for value in mutations:
            with self.assertRaises(AssertionError):
                validate_json_schema(value, self.schema, self.schema)

    def test_ledger_source_alignment_feature_and_numeral_audits(self) -> None:
        self.assertEqual(len(self.occurrence_rows), 6051)
        self.assertEqual(set(self.occurrence_rows[0]), set(R686.OCCURRENCE_FIELDS))
        self.assertEqual(
            [row["occurrence_id"] for row in self.occurrence_rows],
            [f"R686-O{index:07d}" for index in range(1, 6052)],
        )

        baseline = load_json(BASELINE)
        r669 = R686.load_module("r669_for_r686_contract", R669_SCRIPT)
        line_locators: dict[str, dict[int, tuple[int, int]]] = {}
        for record_id, record in baseline.items():
            locators: dict[int, tuple[int, int]] = {}
            pending: list[int] = []
            logical_line = 0
            for global_index, token in enumerate(record.get("transliteratedWords") or []):
                if token == "\n":
                    if pending:
                        logical_line += 1
                        for token_index, item_index in enumerate(pending, 1):
                            locators[item_index] = (logical_line, token_index)
                        pending = []
                    continue
                pending.append(global_index)
            if pending:
                logical_line += 1
                for token_index, item_index in enumerate(pending, 1):
                    locators[item_index] = (logical_line, token_index)
            line_locators[record_id] = locators
        for row in self.occurrence_rows:
            record = baseline[row["record_id"]]
            global_index = int(row["baseline_word_index_0based"])
            self.assertEqual(record["transliteratedWords"][global_index], row["transliteration_token"])
            self.assertEqual(str(record["words"][global_index]), row["sign_token"])
            self.assertEqual(
                line_locators[row["record_id"]][global_index],
                (int(row["line_no_1based"]), int(row["token_index_1based"])),
            )
            self.assertEqual(str(record.get("site") or "UNKNOWN"), row["site"])
            self.assertEqual(str(record.get("support") or "UNKNOWN"), row["support"])
            self.assertEqual(r669.physical_object_id(row["record_id"]), row["physical_artifact_id"])
            self.assertEqual(row["sign_token_alignment_status"], "ALIGNED_PARALLEL_ARRAY")
            self.assertEqual(row["semantic_layer_accessed"], "false")
            self.assertEqual(row["reading_promotion_allowed"], "false")

        self.assertFalse(any(row["record_id"] == "KNZg57b" for row in self.occurrence_rows))
        knz = baseline["KNZg57b"]
        self.assertEqual((len(knz["transliteratedWords"]), len(knz["words"])), (0, 10))
        self.assertEqual(
            Counter(row["component_alignment_status"] for row in self.occurrence_rows),
            Counter({"RAW_EXACT": 5923, "UNICODE_SUBSCRIPT_NORMALIZED": 128}),
        )
        normalized = Counter(
            (row["component_surface"], row["sign"])
            for row in self.occurrence_rows
            if row["component_alignment_status"] == "UNICODE_SUBSCRIPT_NORMALIZED"
        )
        self.assertEqual(
            normalized,
            Counter({("PA₃", "PA3"): 45, ("PU₂", "PU2"): 14, ("RA₂", "RA2"): 52, ("TA₂", "TA2"): 17}),
        )
        star118 = [row for row in self.occurrence_rows if row["sign"] == "*118"]
        self.assertEqual(len(star118), 26)
        self.assertEqual(
            Counter(
                row["sign"]
                for row in self.occurrence_rows
                if row["inventory_role"] == "FROZEN_PRIORITY_TARGET"
            ),
            Counter({
                "*301": 289,
                "*306": 23,
                "*118": 26,
                "*314": 6,
                "*47": 9,
                "*333": 3,
                "*805": 4,
            }),
        )
        self.assertEqual(
            (len({row["record_id"] for row in star118}), len({row["physical_artifact_id"] for row in star118})),
            (24, 24),
        )
        self.assertEqual(
            Counter(
                next(
                    name
                    for name in ("standalone", "initial_multi", "medial_multi", "final_multi")
                    if row[name] == "true"
                )
                for row in star118
            ),
            Counter({"final_multi": 18, "standalone": 3, "medial_multi": 3, "initial_multi": 2}),
        )
        self.assertEqual(sum(row["plus_compound"] == "true" for row in star118), 0)
        special = next(
            row for row in star118
            if row["record_id"] == "HT24b" and row["transliteration_token"] == "SI+ME-KI-*118"
        )
        self.assertEqual(special["plus_compound"], "false")
        self.assertEqual(special["final_multi"], "true")

        audit = self.report["feature_contract"]["numeral_inventory_audit"]
        self.assertEqual(
            audit["classes"],
            {
                "AEGEAN_NUMBER_SEQUENCE": 1,
                "ASCII_INTEGER_OR_SIMPLE_FRACTION": 1304,
                "LINEAR_A_FRACTION_SEQUENCE": 41,
                "UNICODE_SUPERSCRIPT_FRACTION": 320,
                "UNICODE_VULGAR_FRACTION": 1,
            },
        )
        self.assertEqual((audit["tokens"], audit["unique_surfaces"]), (1667, 161))
        self.assertIsNone(R686.numeral_class("PA3"))
        self.assertIsNone(R686.numeral_class("TA2"))
        self.assertEqual(R686.numeral_class("¹⁄₂"), "UNICODE_SUPERSCRIPT_FRACTION")
        self.assertEqual(
            (
                self.report["feature_contract"]["rows_changed_relative_to_ascii_only_numeral_proxy"],
                self.report["feature_contract"]["signs_changed_relative_to_ascii_only_numeral_proxy"],
                self.report["feature_contract"]["sign_artifacts_changed_relative_to_ascii_only_numeral_proxy"],
            ),
            (286, 50, 229),
        )

    def test_semantic_layer_poison_is_never_accessed(self) -> None:
        baseline = load_json(BASELINE)
        guarded = {key: SemanticLayerGuard(value) for key, value in baseline.items()}
        r662 = load_json(R662)
        syllabograms = set(r662["controls"]["syllabograms"])
        logograms = set(r662["controls"]["named_logograms"])
        targets = {row["sign"] for row in r662["targets"]}
        r679_records = {row["inscription_id"] for row in load_tsv(R679)}
        r669 = R686.load_module("r669_for_r686_semantic_guard", R669_SCRIPT)
        rows = R686.build_occurrence_ledger(
            guarded,
            syllabograms | logograms | targets,
            syllabograms,
            logograms,
            r679_records,
            r669.physical_object_id,
        )
        self.assertEqual(len(rows), 6051)
        self.assertTrue(all(row["semantic_layer_accessed"] is False for row in rows))

    def test_all_panels_populations_metrics_and_fail_closed_status(self) -> None:
        panels = all_panels(self.report)
        self.assertEqual(set(panels), set(PANEL_IDS))
        expected = {
            PRIMARY: (46, 41, 5, 138, 137, 1602, 709, 0, 0, True, 0),
            ALL_SUPPORT: (59, 53, 6, 1016, 437, 2606, 2092, 0, 0, True, 0),
            STRICT: (42, 39, 3, 137, 299, 709, 1372, 0, 0, False, 0),
            FULL: (64, 56, 8, 1453, 1453, 4698, 4698, 1453, 4698, True, 0),
            R679_PANEL: (38, 33, 5, 109, 117, 985, 517, 0, 0, True, 111),
        }
        for panel_id, values in expected.items():
            panel = panels[panel_id]
            observed = (
                panel["eligible_controls"],
                panel["eligible_syllabogram_controls"],
                panel["eligible_named_logogram_controls"],
                panel["domain_a_ledger_artifacts"],
                panel["domain_b_ledger_artifacts"],
                panel["domain_a_sign_artifacts"],
                panel["domain_b_sign_artifacts"],
                panel["cross_domain_artifact_overlap"],
                panel["cross_domain_sign_artifact_overlap"],
                panel["panel_control_diagnostic_pass"],
                panel["excluded_record_count"],
            )
            self.assertEqual(observed, values, panel_id)
            self.assertEqual(set(panel["targets"]), set(TARGETS))
            self.assertEqual(
                panel["eligible_controls"],
                panel["eligible_syllabogram_controls"] + panel["eligible_named_logogram_controls"],
            )
            if panel["cross_domain_transport"]:
                self.assertEqual(panel["cross_domain_artifact_overlap"], 0)
                self.assertEqual(panel["cross_domain_sign_artifact_overlap"], 0)

        self.assertEqual(panels[STRICT]["panel_control_status"], "CONTROL_DIAGNOSTIC_FAIL_CLOSED")
        self.assertEqual(
            panels[STRICT]["direction_diagnostics"][0]["confusion"],
            {
                "true_named_logogram_pred_named_logogram": 1,
                "true_named_logogram_pred_syll": 2,
                "true_named_logogram_pred_tie": 0,
                "true_syll_pred_named_logogram": 0,
                "true_syll_pred_syll": 39,
                "true_syll_pred_tie": 0,
            },
        )
        self.assertEqual(
            panels[STRICT]["direction_diagnostics"][0]["recall_named_logogram"],
            1 / 3,
        )
        self.assertFalse(panels[STRICT]["targets"]["*118"]["panel_compatibility_pass"])
        self.assertEqual(self.report["status"], R686.FAIL_STATUS)
        self.assertTrue(self.report["decision_logic"]["fail_closed"])

        grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
        for row in self.control_rows:
            grouped[(row["panel_id"], row["direction_id"])].append(row)
        self.assertEqual(len(self.control_rows), 434)
        for panel in panels.values():
            for diagnostic in panel["direction_diagnostics"]:
                rows = grouped[(panel["panel_id"], diagnostic["direction_id"])]
                self.assertEqual(len(rows), diagnostic["eligible_controls"])
                confusion = Counter()
                for row in rows:
                    actual = "named_logogram" if row["inventory_class"] == "NAMED_LOGOGRAM" else "syll"
                    predicted = (
                        "named_logogram"
                        if row["predicted_control_class"] == "NAMED_LOGOGRAM"
                        else "syll" if row["predicted_control_class"] == "SYLLABOGRAM" else "tie"
                    )
                    confusion[f"true_{actual}_pred_{predicted}"] += 1
                    self.assertEqual(row["fold_train_only_scaling"], "true")
                    self.assertEqual(
                        row["heldout_sign_excluded_from_scaling_and_centroids"], "true"
                    )
                self.assertEqual(dict(confusion), {
                    key: value for key, value in diagnostic["confusion"].items() if value
                })
                syll_recall = confusion["true_syll_pred_syll"] / panel["eligible_syllabogram_controls"]
                log_recall = (
                    confusion["true_named_logogram_pred_named_logogram"]
                    / panel["eligible_named_logogram_controls"]
                )
                self.assertAlmostEqual(diagnostic["recall_syllabogram"], syll_recall)
                self.assertAlmostEqual(diagnostic["recall_named_logogram"], log_recall)
                self.assertAlmostEqual(diagnostic["balanced_accuracy"], (syll_recall + log_recall) / 2)

    def test_primary_100k_distribution_tail_wilson_and_rng_contract(self) -> None:
        test = self.report["controlling_panel"]["permutation_test"]
        distribution = Counter({
            int(row["minimum_accuracy_numerator"]): int(row["permutations"])
            for row in test["distribution"]
        })
        self.assertEqual((len(distribution), sum(distribution.values())), (229, 100000))
        self.assertEqual(test["balanced_accuracy_denominator"], 410)
        for row in test["distribution"]:
            self.assertEqual(
                row["minimum_balanced_accuracy"],
                row["minimum_accuracy_numerator"] / 410,
            )
        weighted = sum(value * count for value, count in distribution.items())
        self.assertEqual(test["null_mean"], weighted / 100000 / 410)
        self.assertEqual(test["null_q025"], independent_quantile(distribution, 100000, 0.025) / 410)
        self.assertEqual(test["null_q500"], independent_quantile(distribution, 100000, 0.500) / 410)
        self.assertEqual(test["null_q975"], independent_quantile(distribution, 100000, 0.975) / 410)
        exceedances = sum(
            count
            for numerator, count in distribution.items()
            if numerator >= test["observed_minimum_numerator"]
        )
        self.assertEqual(exceedances, 0)
        self.assertEqual(test["p_add_one"], 1 / 100001)
        self.assertEqual(test["raw_exceedance_rate"], 0.0)
        z = 1.959963984540054
        expected_upper = (z * z / 100000) / (1 + z * z / 100000)
        self.assertAlmostEqual(test["wilson_95_upper"], expected_upper)
        self.assertLessEqual(test["wilson_95_upper"], 0.05)
        self.assertTrue(
            self.report["controlling_panel"]["positive_control_gate"][
                "raw_binomial_wilson_95_upper_at_most_0_05"
            ]
        )
        self.assertEqual(test["class_counts_preserved"], {"SYLLABOGRAM": 41, "NAMED_LOGOGRAM": 5})
        self.assertTrue(test["paired_domain_label_assignment_preserved"])
        self.assertTrue(test["fold_scaling_and_centroids_refit_under_each_label_assignment"])
        self.assertFalse(test["minimum_p_value_selected"])
        self.assertFalse(test["p_values_combined"])
        self.assertFalse(test["confirmatory_inference_allowed"])

        def independent_subsets(seed: int, number: int) -> list[list[int]]:
            mask = (1 << 64) - 1
            state = seed & mask

            def next_u64() -> int:
                nonlocal state
                state = (state + 0x9E3779B97F4A7C15) & mask
                value = state
                value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & mask
                value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & mask
                return (value ^ (value >> 31)) & mask

            output = []
            for _ in range(number):
                chosen: set[int] = set()
                for upper in range(46 - 5, 46):
                    limit = (1 << 64) - ((1 << 64) % (upper + 1))
                    while True:
                        value = next_u64()
                        if value < limit:
                            selected = value % (upper + 1)
                            break
                    chosen.add(upper if selected in chosen else selected)
                output.append(sorted(chosen))
            return output

        expected_subsets = independent_subsets(686662118, 8)
        rng = R686.SplitMix64(686662118)
        self.assertEqual([rng.sample_subset(46, 5) for _ in range(8)], expected_subsets)

    def test_empirical_loo_rank_contract_and_all_seven_targets(self) -> None:
        contract = self.report["empirical_loo_compatibility_rank_contract"]
        self.assertFalse(contract["formal_exchangeable_conformal_p_value"])
        self.assertEqual(
            contract["interpretation"], "EMPIRICAL_POST_SELECTION_LOO_COMPATIBILITY_RANK_ONLY"
        )
        self.assertFalse(contract["named_logogram_class_exclusion_allowed"])
        self.assertEqual(contract["minimum_primary_named_logogram_empirical_rank_fraction"], 1 / 6)
        self.assertFalse(self.report["target_selection_audit"]["confirmatory_target_inference_allowed"])
        self.assertFalse(self.report["target_selection_audit"]["minimum_p_value_selected"])
        self.assertFalse(self.report["target_selection_audit"]["p_values_combined"])

        self.assertEqual(len(self.target_rows), 63)
        self.assertEqual(set(self.target_rows[0]), set(R686.TARGET_FIELDS))
        self.assertEqual(set(row["target_sign"] for row in self.target_rows), set(TARGETS))
        expected_historical = {"*301": 290, "*306": 23, "*118": 26, "*314": 6, "*47": 9, "*333": 3, "*805": 4}
        for row in self.target_rows:
            self.assertEqual(int(row["historical_r662_occurrences"]), expected_historical[row["target_sign"]])
            self.assertEqual(row["named_logogram_exclusion_allowed"], "false")
            self.assertEqual(row["reading_promotion_allowed"], "false")
            for prefix in ("syllabogram", "named_logogram", "overall"):
                fraction = row[f"{prefix}_empirical_loo_rank_fraction"]
                numerator = row[f"{prefix}_rank_numerator"]
                denominator = row[f"{prefix}_rank_denominator"]
                if fraction:
                    self.assertAlmostEqual(float(fraction), int(numerator) / int(denominator), places=11)
                else:
                    self.assertEqual((numerator, denominator), ("", ""))

        primary = self.report["controlling_panel"]["targets"]["*118"]
        self.assertTrue(primary["panel_compatibility_pass"])
        expected = [
            ("A_TO_B", 7, "SYLLABOGRAM", 2 / 7, 1 / 2, 14 / 47),
            ("B_TO_A", 12, "SYLLABOGRAM", 1 / 7, 1 / 2, 7 / 47),
        ]
        for direction, values in zip(primary["directions"], expected):
            self.assertEqual(
                (direction["direction_id"], direction["test_artifacts"], direction["predicted_control_class"]),
                values[:3],
            )
            self.assertEqual(
                (
                    direction["syllabogram_empirical_loo_rank_fraction"],
                    direction["named_logogram_empirical_loo_rank_fraction"],
                    direction["overall_empirical_loo_rank_fraction"],
                ),
                values[3:],
            )

    def test_ma1_r679_knz_and_r684_exact_joins(self) -> None:
        census = self.report["population"]["physical_artifact_census"]
        self.assertEqual(
            (census["physical_artifacts"], census["multi_record_artifacts"], census["heterogeneous_site_artifacts"], census["heterogeneous_support_artifacts"]),
            (1595, 104, 0, 1),
        )
        self.assertEqual(
            census["support_conflicts"],
            {
                "MA1": {
                    "policy": "EXCLUDE_FROM_EVERY_SUPPORT_CONDITIONED_PANEL",
                    "records": ["MA1a", "MA1b", "MA1c"],
                    "sites": ["Malia"],
                    "supports": ["3-sided bar", "Tablet"],
                }
            },
        )
        for panel_id in (PRIMARY, STRICT, R679_PANEL):
            self.assertEqual(all_panels(self.report)[panel_id]["excluded_support_conflicted_artifacts"], ["MA1"])

        queue = load_tsv(R679)
        records = {row["inscription_id"] for row in queue}
        self.assertEqual((len(queue), len(records)), (157, 111))
        self.assertEqual(
            set(self.report["population"]["target_star118"]["r679_exposed_records"]),
            {"HT13", "HT85a", "HT99b", "HT122a", "KH99", "ARKH1a"},
        )
        exposed_star118 = [
            row for row in self.occurrence_rows
            if row["sign"] == "*118" and row["r679_record_exposed"] == "true"
        ]
        self.assertEqual(len(exposed_star118), 6)
        self.assertEqual({row["record_id"] for row in exposed_star118}, {
            "HT13", "HT85a", "HT99b", "HT122a", "KH99", "ARKH1a"
        })

        source_refs = {row["reference_id"]: row for row in load_tsv(R684_REFS)}
        self.assertEqual(len(source_refs), 93)
        self.assertEqual(len(self.frontier_rows), 5)
        self.assertEqual(
            tuple(row["r684_reference_id"] for row in self.frontier_rows), FRONTIER_IDS
        )
        occurrence_by_id = {row["occurrence_id"]: row for row in self.occurrence_rows}
        for row in self.frontier_rows:
            source = source_refs[row["r684_reference_id"]]
            occurrence = occurrence_by_id[row["r686_occurrence_id"]]
            self.assertEqual(source["inscription_id"], row["record_id"])
            self.assertEqual(source["baseline_word_index_0based"], row["baseline_word_index_0based"])
            self.assertEqual(source["transliteration_token"], row["transliteration_token"])
            self.assertEqual(source["source_path"], "data/lineara.xyz/LinearAInscriptions.json")
            self.assertEqual(
                source["join_rule"],
                "R655_RECORD_PLUS_DECLARED_SURFACE_ALIGNMENT_THEN_EXACT_BASELINE_GLOBAL_WORD_INDEX",
            )
            self.assertEqual(source["surface_alignment_status"], "RAW_EXACT")
            self.assertEqual(source["reading_status"], "OPAQUE")
            self.assertEqual(source["role_status"], "ABSTAIN")
            self.assertEqual(source["semantic_mutation"], "false")
            self.assertEqual(source["hypothesis_enabled"], "false")
            self.assertEqual(occurrence["record_id"], row["record_id"])
            self.assertEqual(occurrence["sign"], "*118")
            self.assertEqual(row["r684_overlay_written"], "false")
            self.assertEqual(row["reading_promotion_allowed"], "false")

    def test_no_candidate_semantic_or_promotion_payload_and_renderer(self) -> None:
        keys, strings = walk_keys_and_strings(
            [self.report, self.occurrence_rows, self.control_rows, self.target_rows, self.frontier_rows]
        )
        forbidden_keys = {
            "function_candidate",
            "class_level_verdict",
            "candidate_dossiers",
            "candidate_verdict",
            "candidate_results",
            "candidate_syllables",
            "top_candidate",
            "second_candidate",
            "candidates",
            "translatedWords",
            "edition",
            "semantic_frame_overlay",
        }
        self.assertFalse(forbidden_keys & keys)
        self.assertFalse(any("DUAL_DEPLOYMENT_CONFIRMED" in value for value in strings))
        self.assertFalse(any("PRODUCTIVE_SUFFIX" in value for value in strings))
        self.assertFalse(any("_CANDIDATE" in value for value in strings))
        firewall = self.report["firewall"]
        for key, value in firewall.items():
            if key in {"standalone_report_only"}:
                self.assertIs(value, True)
            elif key in {"minimum_p_value_selected", "p_values_combined"}:
                self.assertIs(value, False)
            else:
                self.assertEqual(value, 0)
        self.assertFalse(self.report["frontier_impact"]["r684_overlay_written"])
        self.assertTrue(self.report["frontier_impact"]["r684_remains_current_semantic_interface"])
        rendered = R686.results_text(self.report)
        self.assertIn("SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN", rendered)
        self.assertIn("post-selection empirical ranks, not exchangeable conformal p-values", rendered)
        self.assertIn("R684 remains the current semantic interface", rendered)
        self.assertNotIn("DUAL_DEPLOYMENT_CONFIRMED", rendered)

    def test_fail_closed_input_write_and_output_safety_guards(self) -> None:
        with self.assertRaises(ValueError):
            R686.evaluate(permutations=99999)
        with self.assertRaises(ValueError):
            R686.generate(reports=True, permutations=100, allow_smoke=True)
        with self.assertRaises(AssertionError):
            R686.assert_safe_outputs({"candidate_verdict": "unsafe"})
        with self.assertRaises(AssertionError):
            R686.assert_safe_outputs("DUAL_DEPLOYMENT_CONFIRMED")

        with tempfile.TemporaryDirectory(prefix=".r686-contract-", dir=REPO) as directory:
            temporary = Path(directory) / "pinned.bin"
            temporary.write_bytes(b"original")
            with patch.object(R686, "PINNED_SHA256", {temporary: "0" * 64}):
                with self.assertRaises(AssertionError):
                    R686.require_pins()

            original_hash = R686.sha256(temporary)

            def mutate_input(**_: object):
                temporary.write_bytes(b"mutated")
                return {}, [], [], [], []

            with (
                patch.object(R686, "PINNED_SHA256", {temporary: original_hash}),
                patch.object(R686, "evaluate", side_effect=mutate_input),
            ):
                with self.assertRaisesRegex(AssertionError, "raw-byte guard"):
                    R686.generate(reports=False)


if __name__ == "__main__":
    unittest.main()
