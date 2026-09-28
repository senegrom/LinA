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
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r685_site_conditioned_support_recalibration.py"
RESULTS = REPO / "analysis/r685_site_conditioned_support_recalibration_results.txt"
REPORT = REPO / "reports/r685/site_conditioned_support_recalibration.json"
PAIR_TSV = REPO / "reports/r685/site_conditioned_pair_inventory.tsv"
NULL_TSV = REPO / "reports/r685/null_distributions.tsv"
SCHEMA = REPO / "docs/schemas/r685_site_conditioned_support_recalibration.schema.json"
R657 = REPO / "reports/r657/support_conditioned_labels.json"
R657_P38 = REPO / "reports/r657/P38_support_replication_prediction.json"
R684_REFS = REPO / "reports/r684/opaque_frontier_refs.tsv"
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"

EXPECTED_SHA256 = {
    SCRIPT: "16a33eb4a49282d589007448cbbace2e60589a0115550439bd7b063762da92dc",
    RESULTS: "823a973c7a54348368a54ab5b6adab2f5727ce7f654ac5c35c2cf32dacd9684d",
    REPORT: "513eb80ca20e2850cbc5cdda4582e5417125d4fd0ea19520a98a90bdabb5933f",
    PAIR_TSV: "a8e587a2770c0e58519261da197400afa82814a070090a5c6a0cf2608cca771e",
    NULL_TSV: "7f8a6dc590ea618adc6b9807b0de96faceb761e7e90f7933f708d66c7ab1ffdf",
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

PRIMARY = "PRIMARY_EXACT_SITE_PAIR_STRATUM"
COARSENED = "SENSITIVITY_COARSENED_SAME_CROSS_POOLS"
FOUR_SAME = "SENSITIVITY_EXACTLY_FOUR_SAME_SITE_EDGES"
SITE_MULTISET = "SENSITIVITY_EXACT_SITE_PAIR_MULTISET"
LEGACY = "HISTORICAL_R657_GLOBAL_PAIRING_REFERENCE"
TEST_IDS = (PRIMARY, COARSENED, FOUR_SAME, SITE_MULTISET, LEGACY)

SPEC = importlib.util.spec_from_file_location("r685_contract_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R685 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R685
SPEC.loader.exec_module(R685)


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
    """Validate the JSON-Schema subset used by the closed R685 contract."""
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


def perfect_matchings(indices: tuple[int, ...]):
    """Independently enumerate unlabeled matchings of labeled endpoints."""
    if not indices:
        yield ()
        return
    first = indices[0]
    for position in range(1, len(indices)):
        second = indices[position]
        remainder = indices[1:position] + indices[position + 1 :]
        for rest in perfect_matchings(remainder):
            yield ((first, second),) + rest


def matching_key(matching: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(tuple(sorted(edge)) for edge in matching))


def independent_null_enumeration(
    rows: list[dict[str, str]],
) -> tuple[
    dict[str, Counter[tuple[int, int]]],
    dict[str, set[tuple[tuple[int, int], ...]]],
]:
    observed_pairs: dict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        observed_pairs[row["pair_id"]].append(index)
    observed_site_multiset = Counter(
        tuple(sorted(rows[index]["exact_site"] for index in indices))
        for indices in observed_pairs.values()
    )
    distributions = {name: Counter() for name in TEST_IDS}
    states = {name: set() for name in TEST_IDS[:-1]}
    for matching in perfect_matchings(tuple(range(len(rows)))):
        exact = sum(
            rows[left]["exact_support"] == rows[right]["exact_support"]
            for left, right in matching
        )
        broad = sum(
            rows[left]["broad_support"] == rows[right]["broad_support"]
            for left, right in matching
        )
        score = (exact, broad)
        key = matching_key(matching)
        signatures = Counter(
            tuple(sorted((rows[left]["exact_site"], rows[right]["exact_site"])))
            for left, right in matching
        )
        distributions[LEGACY][score] += 1

        primary_ok = all(
            tuple(rows[left]["exact_site_pair_stratum"].split(" || "))
            == tuple(rows[right]["exact_site_pair_stratum"].split(" || "))
            == tuple(sorted((rows[left]["exact_site"], rows[right]["exact_site"])))
            for left, right in matching
        )
        coarsened_ok = all(
            rows[left]["pair_site_pattern"] == rows[right]["pair_site_pattern"]
            for left, right in matching
        )
        four_same_ok = sum(
            rows[left]["exact_site"] == rows[right]["exact_site"]
            for left, right in matching
        ) == 4
        multiset_ok = signatures == observed_site_multiset
        for test_id, accepted in (
            (PRIMARY, primary_ok),
            (COARSENED, coarsened_ok),
            (FOUR_SAME, four_same_ok),
            (SITE_MULTISET, multiset_ok),
        ):
            if accepted:
                distributions[test_id][score] += 1
                states[test_id].add(key)
    return distributions, states


def reported_distribution(test: dict[str, object]) -> Counter[tuple[int, int]]:
    return Counter({
        (
            int(item["exact_support_matched_pairs"]),
            int(item["broad_support_matched_pairs"]),
        ): int(item["configurations"])
        for item in test["distribution"]
    })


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


class R685SiteConditionedSupportRecalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = load_json(SCHEMA)
        cls.checked_report = load_json(REPORT)
        cls.checked_inventory = load_tsv(PAIR_TSV)
        cls.checked_null_rows = load_tsv(NULL_TSV)

        tracked = tuple(dict.fromkeys((
            *R685.PINNED_SHA256,
            *R684_PROTECTED_PATHS,
            REPORT,
            PAIR_TSV,
            NULL_TSV,
            RESULTS,
        )))
        # artifacts/r684/ is gitignored (rebuild-only) and absent on a fresh clone; absent must stay absent
        cls.tracked_before = {path: R685.sha256(path) if path.exists() else None for path in tracked}
        started = time.monotonic()
        cls.result = R685.generate(reports=False)
        cls.evaluate_seconds = time.monotonic() - started
        cls.tracked_after = {path: R685.sha256(path) if path.exists() else None for path in tracked}
        cls.report = cls.result["report"]
        cls.inventory = cls.result["inventory"]
        cls.null_rows = cls.result["null_rows"]

        started = time.monotonic()
        cls.independent_distributions, cls.independent_states = (
            independent_null_enumeration(cls.inventory)
        )
        cls.enumeration_seconds = time.monotonic() - started

    def all_tests_by_id(self) -> dict[str, dict[str, object]]:
        report = self.report
        tests = [
            report["controlling_recalibration_diagnostic"],
            *report["named_sensitivities"].values(),
            report["historical_r657_reference"]["test"],
        ]
        return {test["test_id"]: test for test in tests}

    def test_pins_checked_bytes_determinism_and_no_writes(self) -> None:
        self.assertEqual(self.tracked_before, self.tracked_after)
        self.assertEqual(set(self.result), {"report", "inventory", "null_rows"})
        self.assertNotIn("edition", self.result)
        self.assertLess(self.evaluate_seconds, 60.0)
        self.assertLess(self.enumeration_seconds, 60.0)

        for path, expected in EXPECTED_SHA256.items():
            self.assertEqual(R685.pinned_sha256(path, expected), expected)
        manifest = R685.require_pins()
        self.assertEqual(
            set(manifest), {R685.relative(path) for path in R685.PINNED_SHA256}
        )
        for path, expected in R685.PINNED_SHA256.items():
            self.assertEqual(R685.pinned_sha256(path, expected), expected)
            self.assertEqual(
                manifest[R685.relative(path)],
                {"sha256": expected, "policy": "EXACT_BYTES"},
            )

        self.assertEqual(self.report, self.checked_report)
        self.assertEqual(self.inventory, self.checked_inventory)
        self.assertEqual(self.null_rows, self.checked_null_rows)
        self.assertEqual(REPORT.read_bytes(), R685.canonical_json_bytes(self.report))
        self.assertEqual(
            PAIR_TSV.read_bytes(), R685.tsv_bytes(self.inventory, R685.PAIR_FIELDS)
        )
        self.assertEqual(
            NULL_TSV.read_bytes(), R685.tsv_bytes(self.null_rows, R685.NULL_FIELDS)
        )
        self.assertEqual(
            RESULTS.read_bytes(), R685.results_text(self.report).encode("utf-8")
        )
        self.assertEqual(
            R685.canonical_json_bytes(self.report),
            R685.canonical_json_bytes(copy.deepcopy(self.report)),
        )

    def test_complete_closed_standalone_schema(self) -> None:
        self.assertEqual(
            self.schema["$comment"],
            "R685 is a closed standalone calibration report. It adds no edition, record, line, evidence-reference, hypothesis, reading, role, or sign-value field to R684 or R682.",
        )
        validate_json_schema(self.report, self.schema, self.schema)

        bad_root = copy.deepcopy(self.report)
        bad_root["edition"] = {}
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_root, self.schema, self.schema)
        bad_pair = copy.deepcopy(self.report)
        bad_pair["pair_inventory"][0]["function_candidate"] = "UNSAFE_CANDIDATE"
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_pair, self.schema, self.schema)
        bad_tail = copy.deepcopy(self.report)
        bad_tail["controlling_recalibration_diagnostic"]["tails"]["joint"][
            "unexpected"
        ] = 1
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_tail, self.schema, self.schema)
        bad_sensitivity = copy.deepcopy(self.report)
        bad_sensitivity["named_sensitivities"]["unexpected"] = {}
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_sensitivity, self.schema, self.schema)
        bad_p38 = copy.deepcopy(self.report)
        bad_p38["p38_future_replication"]["source_prediction"]["targets"][
            "UNREGISTERED"
        ] = "ROUNDEL"
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_p38, self.schema, self.schema)

    def test_id_keyed_r684_projection_and_source_alignment(self) -> None:
        all_r684 = load_tsv(R684_REFS)
        selected = [row for row in all_r684 if row["r657_exploratory_evidence_id"]]
        self.assertEqual((len(all_r684), len(selected)), (93, 14))
        self.assertEqual(len(self.inventory), 14)
        self.assertEqual(set(self.inventory[0]), set(R685.PAIR_FIELDS))

        selected_by_id = {row["reference_id"]: row for row in selected}
        inventory_by_id = {row["r684_reference_id"]: row for row in self.inventory}
        self.assertEqual(set(inventory_by_id), set(selected_by_id))
        self.assertEqual(len(inventory_by_id), 14)
        projection = {
            "r684_clean_occurrence_evidence_id": "clean_occurrence_evidence_id",
            "r684_recurrence_evidence_id": "recurrence_evidence_id",
            "r657_exploratory_evidence_id": "r657_exploratory_evidence_id",
            "r655_index_0based": "r655_index_0based",
            "record_id": "inscription_id",
            "physical_artifact_id": "physical_artifact_id",
            "exact_site": "dependence_site_or_r655_group",
            "site_provenance": "dependence_site_provenance",
            "r655_site_group": "site_group_r655",
            "exact_support": "support",
            "line_no_1based": "line_no_1based",
            "token_index_1based": "token_index_1based",
            "baseline_word_index_0based": "baseline_word_index_0based",
            "r655_source_token": "r655_source_token",
            "baseline_transliteration_token": "transliteration_token",
            "baseline_sign_token": "sign_token",
            "surface_alignment_status": "surface_alignment_status",
            "surface_normalization_policy": "surface_normalization_policy",
            "r656_recurrence_class": "recurrence_class",
            "reading_status": "reading_status",
            "role_status": "role_status",
        }
        baseline = load_json(BASELINE)
        for reference_id, item in inventory_by_id.items():
            source = selected_by_id[reference_id]
            for target_key, source_key in projection.items():
                self.assertEqual(item[target_key], source[source_key], reference_id)
            self.assertEqual(item["normalized_surface"], R685.normalize_token(source["r655_source_token"]))
            self.assertEqual(item["site_provenance"], "BASELINE_FINDSPOT")
            self.assertEqual(item["promotion_allowed"], "false")
            self.assertEqual(source["lexical_evidence"], "false")
            self.assertEqual(source["semantic_mutation"], "false")
            self.assertEqual(source["hypothesis_enabled"], "false")
            self.assertEqual(source["source_path"], "data/lineara.xyz/LinearAInscriptions.json")
            self.assertEqual(
                source["join_rule"],
                "R655_RECORD_PLUS_DECLARED_SURFACE_ALIGNMENT_THEN_EXACT_BASELINE_GLOBAL_WORD_INDEX",
            )

            record = item["record_id"]
            document = baseline[record]
            global_index = int(item["baseline_word_index_0based"])
            self.assertEqual(str(document["site"]), item["exact_site"])
            self.assertEqual(str(document["support"]), item["exact_support"])
            self.assertEqual(
                str(document["transliteratedWords"][global_index]),
                item["baseline_transliteration_token"],
            )
            self.assertEqual(
                str(document["words"][global_index]), item["baseline_sign_token"]
            )

        self.assertEqual(
            Counter(row["site_provenance"] for row in self.inventory),
            Counter({"BASELINE_FINDSPOT": 14}),
        )
        self.assertEqual(
            Counter(row["exact_site"] for row in self.inventory),
            Counter({
                "Khania": 7,
                "Haghia Triada": 2,
                "Arkhalkhori": 1,
                "Fourni": 1,
                "Kea": 1,
                "Palaikastro": 1,
                "Phaistos": 1,
            }),
        )
        self.assertEqual(
            Counter(row["exact_support"] for row in self.inventory),
            Counter({
                "Roundel": 6,
                "Nodule": 4,
                "Inked inscription": 2,
                "Clay vessel": 1,
                "Stone vessel": 1,
            }),
        )
        self.assertEqual(
            len({row["physical_artifact_id"] for row in self.inventory}), 14
        )
        self.assertEqual(
            Counter(row["pair_site_pattern"] for row in self.inventory),
            Counter({"SAME_SITE": 8, "CROSS_SITE": 6}),
        )

        pair_rows = {row["pair_id"]: row for row in self.report["pair_inventory"]}
        grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
        for item in self.inventory:
            grouped[item["pair_id"]].append(item)
        self.assertEqual(set(pair_rows), set(grouped))
        self.assertEqual(len(pair_rows), 7)
        for pair_id, pair in pair_rows.items():
            endpoints = sorted(grouped[pair_id], key=lambda row: row["occurrence_id"])
            self.assertEqual(pair["occurrence_ids"], [row["occurrence_id"] for row in endpoints])
            self.assertEqual(pair["records"], [row["record_id"] for row in endpoints])
            self.assertEqual(
                pair["physical_artifact_ids"],
                [row["physical_artifact_id"] for row in endpoints],
            )
            self.assertEqual(pair["exact_sites"], [row["exact_site"] for row in endpoints])
            self.assertEqual(pair["exact_supports"], [row["exact_support"] for row in endpoints])
            self.assertEqual(pair["broad_supports"], [row["broad_support"] for row in endpoints])
            self.assertEqual(
                pair["exact_site_pair_signature"],
                sorted(row["exact_site"] for row in endpoints),
            )

        expected_evidence_ids = {
            "*301-*301": "R684-S000001",
            "*306-TA-JE": "R684-S000002",
            "*338": "R684-S000003",
            "*805-MI": "R684-S000004",
            "*82": "R684-S000005",
            "PU2": "R684-S000006",
            "QI": "R684-S000007",
        }
        self.assertEqual(
            {row["normalized_surface"]: row["r657_exploratory_evidence_id"] for row in pair_rows.values()},
            expected_evidence_ids,
        )
        r657 = load_json(R657)
        candidates = {
            R685.normalize_token(row["token"]): row for row in r657["candidates"]
        }
        for pair in pair_rows.values():
            source = candidates[pair["normalized_surface"]]
            self.assertEqual(set(pair["records"]), set(source["records"].split(";")))
            self.assertEqual(set(pair["exact_sites"]), set(source["sites"].split(";")))
            self.assertEqual(
                Counter(pair["exact_supports"]),
                Counter(source["exact_supports"].split(";")),
            )
        self.assertFalse(self.report["source_rebuild"]["r657_semicolon_fields_positionally_zipped"])

    def test_independent_exhaustive_nulls_tails_and_overlap(self) -> None:
        expected = {
            PRIMARY: Counter({(4, 5): 12, (6, 7): 3}),
            COARSENED: Counter({
                (0, 0): 192,
                (0, 1): 48,
                (1, 1): 96,
                (2, 2): 576,
                (2, 3): 168,
                (3, 3): 288,
                (4, 4): 72,
                (4, 5): 90,
                (5, 5): 36,
                (6, 7): 9,
            }),
            FOUR_SAME: Counter({
                (2, 2): 480,
                (2, 3): 120,
                (3, 3): 540,
                (3, 4): 60,
                (4, 4): 180,
                (4, 5): 120,
                (5, 5): 60,
                (6, 7): 15,
            }),
            SITE_MULTISET: Counter({(4, 5): 90, (6, 7): 15}),
            LEGACY: Counter({
                (0, 0): 14400,
                (0, 1): 720,
                (1, 1): 43200,
                (1, 2): 2880,
                (2, 2): 41760,
                (2, 3): 3600,
                (3, 3): 20880,
                (3, 4): 2160,
                (4, 4): 3960,
                (4, 5): 990,
                (5, 5): 540,
                (6, 7): 45,
            }),
        }
        self.assertEqual(self.independent_distributions, expected)
        tests = self.all_tests_by_id()
        self.assertEqual(set(tests), set(TEST_IDS))
        for test_id, distribution in expected.items():
            self.assertEqual(reported_distribution(tests[test_id]), distribution)
            self.assertEqual(tests[test_id]["total_configurations"], sum(distribution.values()))
            exact_tail = sum(count for (exact, _), count in distribution.items() if exact >= 6)
            broad_tail = sum(count for (_, broad), count in distribution.items() if broad >= 7)
            joint_tail = sum(
                count
                for (exact, broad), count in distribution.items()
                if exact >= 6 and broad >= 7
            )
            for channel, tail_count in (
                ("exact_support", exact_tail),
                ("broad_support", broad_tail),
                ("joint", joint_tail),
            ):
                tail = tests[test_id]["tails"][channel]
                self.assertEqual(tail["tail_configurations"], tail_count)
                self.assertEqual(tail["total_configurations"], sum(distribution.values()))
                self.assertEqual(tail["p_greater_equal"], tail_count / sum(distribution.values()))
            test = tests[test_id]
            self.assertEqual(
                test["tail_correction"], "NONE_EXHAUSTIVE_EXACT_ENUMERATION"
            )
            self.assertFalse(test["confirmatory_inference_allowed"])
            self.assertFalse(test["minimum_p_selection_allowed"])
            self.assertFalse(test["p_value_combination_allowed"])

        expected_tails = {
            PRIMARY: (3, 15, "1/5"),
            COARSENED: (9, 1575, "1/175"),
            FOUR_SAME: (15, 1575, "1/105"),
            SITE_MULTISET: (15, 105, "1/7"),
            LEGACY: (45, 135135, "1/3003"),
        }
        for test_id, (tail_count, total, fraction) in expected_tails.items():
            for channel in ("exact_support", "broad_support", "joint"):
                tail = tests[test_id]["tails"][channel]
                self.assertEqual(
                    (tail["tail_configurations"], tail["total_configurations"], tail["exact_fraction"]),
                    (tail_count, total, fraction),
                )

        expected_matrix = {
            left: {
                right: len(self.independent_states[left] & self.independent_states[right])
                for right in TEST_IDS[:-1]
            }
            for left in TEST_IDS[:-1]
        }
        overlap = self.report["sensitivity_ensemble_overlap_audit"]
        self.assertEqual(overlap["pairwise_intersection_matrix"], expected_matrix)
        self.assertEqual(
            (
                overlap["intersection_configurations"],
                overlap["coarsened_only_configurations"],
                overlap["exactly_four_same_site_only_configurations"],
                overlap["ensembles_identical"],
            ),
            (225, 1350, 1350, False),
        )
        self.assertEqual(len(self.independent_states[PRIMARY]), 15)
        self.assertEqual(len(self.independent_states[COARSENED]), 1575)
        self.assertEqual(len(self.independent_states[FOUR_SAME]), 1575)
        self.assertEqual(len(self.independent_states[SITE_MULTISET]), 105)

        self.assertEqual(len(self.null_rows), 34)
        self.assertEqual(set(self.null_rows[0]), set(R685.NULL_FIELDS))
        seen_cells: set[tuple[str, str, str]] = set()
        tsv_distributions: dict[str, Counter[tuple[int, int]]] = defaultdict(Counter)
        for row in self.null_rows:
            cell = (row["test_id"], row["exact_score"], row["broad_score"])
            self.assertNotIn(cell, seen_cells)
            seen_cells.add(cell)
            tsv_distributions[row["test_id"]][
                (int(row["exact_score"]), int(row["broad_score"]))
            ] = int(row["configuration_count"])
            test = tests[row["test_id"]]
            self.assertEqual(int(row["total_configurations"]), test["total_configurations"])
            self.assertEqual(row["confirmatory_inference_allowed"], "false")
            self.assertEqual(row["minimum_p_selection_allowed"], "false")
            self.assertEqual(row["p_value_combination_allowed"], "false")
        self.assertEqual(dict(tsv_distributions), expected)

        legacy = self.report["historical_r657_reference"]
        source = load_json(R657)
        exact_marginal = Counter()
        broad_marginal = Counter()
        for (exact, broad), count in expected[LEGACY].items():
            exact_marginal[exact] += count
            broad_marginal[broad] += count
        self.assertEqual(
            exact_marginal,
            Counter({int(key): value for key, value in source["exact_support_test"]["distribution"].items()}),
        )
        self.assertEqual(
            broad_marginal,
            Counter({int(key): value for key, value in source["broad_support_test"]["distribution"].items()}),
        )
        self.assertEqual(
            legacy["r657_source_reported_tests"],
            {
                "exact_support_test": source["exact_support_test"],
                "broad_support_test": source["broad_support_test"],
            },
        )
        self.assertEqual(
            legacy["r685_recomputed_joint_view"]["provenance"],
            "R685_RECOMPUTED_FROM_FROZEN_R657_ENDPOINTS_NOT_REPORTED_BY_R657",
        )

    def test_p38_standalone_firewalls_and_candidate_leakage(self) -> None:
        p38 = load_json(R657_P38)
        wrapper = self.report["p38_future_replication"]
        self.assertEqual(wrapper["source_prediction"], p38)
        self.assertFalse(wrapper["evaluated_in_r685"])
        self.assertFalse(wrapper["modified_by_r685"])
        self.assertFalse(wrapper["inferential_promotion_in_r685_allowed"])
        self.assertEqual(wrapper["new_occurrences_adjudicated_in_r685"], 0)
        self.assertEqual(p38["status"], "LIVE_FUTURE_EVIDENCE")

        self.assertEqual(
            self.report["output_contract"],
            "STANDALONE_RECALIBRATION_NO_SEMANTIC_FRAME_OVERLAY",
        )
        self.assertTrue(self.report["firewall"]["standalone_report_only"])
        for key, value in self.report["firewall"].items():
            if key == "standalone_report_only":
                self.assertIs(value, True)
            elif isinstance(value, bool):
                self.assertIs(value, False)
            else:
                self.assertEqual(value, 0)
        self.assertEqual(
            set(self.report["outputs"]),
            {"report", "pair_inventory", "null_distributions", "results"},
        )
        self.assertTrue(all("r685" in path for path in self.report["outputs"].values()))

        keys, strings = walk_keys_and_strings(
            {"report": self.report, "inventory": self.inventory, "null_rows": self.null_rows}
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
            "edition",
            "opaque_frontier_refs",
        }
        self.assertFalse(keys & forbidden_keys)
        self.assertFalse([value for value in strings if "_CANDIDATE" in value])
        self.assertFalse([value for value in strings if "PROVISIONAL_VALUE" in value])
        R685.assert_safe_outputs(self.report, self.inventory, self.null_rows)
        bad = copy.deepcopy(self.report)
        bad["function_candidate"] = "UNSAFE_CANDIDATE"
        with self.assertRaises(AssertionError):
            R685.assert_safe_outputs(bad)
        self.assertTrue(all(
            pair["individual_promotion"] == "NONE_FREQUENCY_TWO"
            and pair["confirmatory_inference_allowed"] is False
            for pair in self.report["pair_inventory"]
        ))
        interpretation = self.report["conditioning_interpretation"]
        self.assertFalse(interpretation["controlling_model_prespecified"])
        self.assertFalse(interpretation["failure_to_reject_interpreted_as_no_effect"])
        self.assertEqual(interpretation["independent_confirmation_tests"], 0)
        self.assertTrue(
            interpretation["all_four_recalibrations_same_sample_post_discovery_sensitivities"]
        )

    def test_raw_guard_detects_success_and_failure_path_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "guarded-source.bin"
            raw.write_bytes(b"original")
            expected = R685.sha256(raw)

            def mutate_then_return():
                raw.write_bytes(b"mutated-success")
                return {}, [], []

            with patch.object(R685, "PINNED_SHA256", {raw: expected}), patch.object(
                R685, "evaluate", mutate_then_return
            ):
                with self.assertRaisesRegex(
                    AssertionError, "raw-byte guard: an exact R685 input changed"
                ):
                    R685.generate()

            raw.write_bytes(b"original")

            def mutate_then_fail():
                raw.write_bytes(b"mutated-failure")
                raise RuntimeError("synthetic evaluation failure")

            with patch.object(R685, "PINNED_SHA256", {raw: expected}), patch.object(
                R685, "evaluate", mutate_then_fail
            ):
                with self.assertRaisesRegex(
                    AssertionError, "raw-byte guard: an exact R685 input changed"
                ):
                    R685.generate()


if __name__ == "__main__":
    unittest.main()
