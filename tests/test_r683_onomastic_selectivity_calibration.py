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
import unittest
from collections import Counter
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r683_onomastic_selectivity_calibration.py"
RESULTS = REPO / "analysis/r683_onomastic_selectivity_calibration_results.txt"
REPORT = REPO / "reports/r683/onomastic_selectivity_calibration.json"
TYPES = REPO / "reports/r683/onomastic_selectivity_types.tsv"
SCHEMA = REPO / "docs/schemas/r683_onomastic_selectivity_calibration.schema.json"
R682_SCHEMA = REPO / "docs/schemas/r682_semantic_frame_v3_onomastic.schema.json"

EXPECTED_SHA256 = {
    SCRIPT: "bdda1131c243dc32f4eeca1c77519da77524c9ea515aef0a9e686c2bae90ca20",
    RESULTS: "c88b1791b4305d577248482a08f218c827b79ffd4ce00a2455c1c45b4862e3ba",
    REPORT: "0e069645db72b2b598464366fe5d9195958a268d11b64cc0e48bf3ca711a67f5",
    TYPES: "9f8056da6eea47e09dd3831365f159e6a398d00415ec9c13e87d720da9fc9a62",
}

SPEC = importlib.util.spec_from_file_location("r683_test_module", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover
    raise RuntimeError(f"cannot load {SCRIPT}")
R683 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R683
SPEC.loader.exec_module(R683)


def validate_json_schema(
    value: object, schema: dict[str, object], root: dict[str, object], path: str = "$"
) -> None:
    """Validate the JSON-Schema subset used by the closed R683 contract."""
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


def independent_hypergeom_ge(k: int, K: int, n: int, N: int) -> float:
    numerator = sum(
        math.comb(K, value) * math.comb(N - K, n - value)
        for value in range(k, min(n, K) + 1)
        if 0 <= n - value <= N - K
    )
    return numerator / math.comb(N, n)


class R683OnomasticSelectivityCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.r682_schema = json.loads(R682_SCHEMA.read_text(encoding="utf-8"))
        cls.checked_report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.checked_rows = list(csv.DictReader(
            io.StringIO(TYPES.read_text(encoding="utf-8")), delimiter="\t"
        ))

        # A fresh full-size run is compared byte-for-byte with the independently
        # generated checked files. It must be read-only for every source,
        # inherited R682 output, canonical translation, and R683 checked output.
        tracked = tuple(dict.fromkeys((
            *R683.R682_PINNED_SHA256,
            *R683.R682_EXTERNAL_PATHS,
            REPORT,
            TYPES,
            RESULTS,
        )))
        cls.tracked_before = {path: R683.sha256(path) for path in tracked}
        cls.result = R683.generate(reports=False, permutations=100_000)
        cls.tracked_after = {path: R683.sha256(path) for path in tracked}
        cls.report = cls.result["report"]
        cls.rows = cls.result["rows"]

        # Recover the inherited edition independently from the report-only run.
        cls.r682 = R683.load_module("r682_for_r683_contract_test", R683.R682_SCRIPT)
        (
            cls.r682_edition,
            cls.r682_audit,
            cls.r682_catalogue,
            cls.r682_refs,
        ) = R683.rebuild_r682(cls.r682)

    def test_exact_pins_fresh_checked_outputs_and_no_writes(self) -> None:
        self.assertEqual(self.tracked_before, self.tracked_after)
        for path, expected in EXPECTED_SHA256.items():
            self.assertEqual(R683.pinned_sha256(path, expected), expected)
        for path, expected in R683.R682_PINNED_SHA256.items():
            self.assertEqual(R683.pinned_sha256(path, expected), expected)
        self.assertEqual(REPORT.read_bytes(), R683.canonical_json_bytes(self.report))
        self.assertEqual(TYPES.read_bytes(), R683.tsv_bytes(self.rows))
        self.assertEqual(
            RESULTS.read_bytes(), R683.results_text(self.report).encode("utf-8")
        )

    def test_complete_closed_standalone_schema(self) -> None:
        self.assertEqual(
            self.schema["$comment"],
            "R683 is a closed standalone calibration report. It adds no root, line, slot, evidence-reference, or hypothesis field to the R682 edition.",
        )
        validate_json_schema(self.report, self.schema, self.schema)

        bad_root = copy.deepcopy(self.report)
        bad_root["unexpected"] = True
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_root, self.schema, self.schema)
        bad_manifest = copy.deepcopy(self.report)
        bad_manifest["manifest"]["r682_exact_pins"]["unexpected"] = {
            "sha256": "0" * 64,
            "policy": "EXACT_BYTES",
        }
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_manifest, self.schema, self.schema)
        bad_test = copy.deepcopy(self.report)
        bad_test["orthography_preserving_permutation"]["tests"][
            "union_selectivity"
        ]["unexpected"] = 1
        with self.assertRaises(AssertionError):
            validate_json_schema(bad_test, self.schema, self.schema)

    def test_full_size_permutation_is_deterministic_and_statistics_are_exact(self) -> None:
        permutation = self.report["orthography_preserving_permutation"]
        self.assertEqual(permutation["permutations"], 100_000)
        self.assertTrue(all(
            test["permutations"] == 100_000
            for test in permutation["tests"].values()
        ))
        with self.assertRaises(ValueError):
            R683.evaluate(permutations=99_999)

        expected = {
            "total_homographs": (13.0, 2.43869, 1, 1.999980000199998e-05),
            "union_selectivity": (
                0.0014160315348752887,
                -0.0004299565023531112,
                11569,
                0.11569884301156988,
            ),
            "both_selectivity": (
                0.0016140545162450727,
                -0.000430710033316948,
                14126,
                0.14126858731412686,
            ),
            "digitization_1_selectivity": (
                0.0041217798594847775,
                -0.0003305128805620609,
                905,
                0.00905990940090599,
            ),
            "digitization_2_selectivity": (
                -0.0012974388322266558,
                -0.00043509008903069694,
                69504,
                0.6950430495695044,
            ),
        }
        for key, (observed, null_mean, exceedances, p_value) in expected.items():
            test = permutation["tests"][key]
            self.assertEqual(test["observed_value"], observed)
            self.assertEqual(test["null_mean"], null_mean)
            self.assertEqual(test["exceedances"], exceedances)
            self.assertEqual(test["p_add_one"], p_value)
            self.assertEqual(
                test["p_add_one"], (test["exceedances"] + 1) / 100_001
            )
            self.assertLessEqual(test["wilson_95_lower"], test["p_add_one"])
            self.assertGreaterEqual(test["wilson_95_upper"], test["p_add_one"])
            self.assertLessEqual(test["null_q025"], test["null_q500"])
            self.assertLessEqual(test["null_q500"], test["null_q975"])

    def test_hypergeometric_sensitivities_are_recomputed_exactly(self) -> None:
        expected = {
            "r644_full_union_legacy": (6, 1722, 13, 4166, 0.4651395189560219),
            "expressible_union": (6, 758, 13, 1835, 0.4643250016439998),
            "expressible_both_treating_discordant_as_other": (
                4, 493, 13, 1835, 0.4783510271000204,
            ),
            "expressible_both_vs_stable_neither": (
                4, 493, 11, 1570, 0.47163405661313745,
            ),
            "expressible_digitization_1": (
                6, 610, 13, 1835, 0.23837662610772534,
            ),
            "expressible_digitization_2": (
                4, 641, 13, 1835, 0.7208229936009561,
            ),
        }
        observed = self.report["hypergeometric_sensitivities"]
        for key, (k, K, n, N, p_value) in expected.items():
            row = observed[key]
            self.assertEqual(
                (row["k_name"], row["K_name"], row["n_homographs"], row["N"]),
                (k, K, n, N),
            )
            self.assertEqual(row["p_one_sided_ge"], p_value)
            self.assertAlmostEqual(
                row["p_one_sided_ge"], independent_hypergeom_ge(k, K, n, N),
                places=15,
            )
        stable = observed["expressible_both_vs_stable_neither"]
        self.assertEqual(stable["excluded_discordant_pool_words"], 265)
        self.assertEqual(stable["excluded_discordant_homographs"], 2)

    def test_paired_digitizations_are_never_counted_as_replication(self) -> None:
        source = self.report["source_robustness"]
        self.assertTrue(source["same_lb_corpus_not_independent_epigraphic_witnesses"])
        self.assertIn("not independent epigraphic replication", source["interpretation"])
        self.assertEqual(source["both_digitizations"], [
            "i-ja-te", "i-ta-ja", "ki-da-ro", "pa-ra-ne",
        ])
        self.assertEqual(source["digitization_1_only"], [
            "da-i-pi-ta", "ta-na-ti",
        ])
        self.assertEqual(source["digitization_2_only"], [])
        self.assertIn("within one corpus", " ".join(self.report["claim_ceiling"]))
        # A low digitization-1 sensitivity is explicitly not allowed to overrule
        # the union/both primary controls or the paired-source warning.
        tests = self.report["orthography_preserving_permutation"]["tests"]
        self.assertLess(tests["digitization_1_selectivity"]["p_add_one"], 0.01)
        self.assertGreater(tests["union_selectivity"]["p_add_one"], 0.05)
        self.assertGreater(tests["both_selectivity"]["p_add_one"], 0.05)
        self.assertEqual(
            self.report["status"],
            "ONOMASTIC_SELECTIVITY_NOT_DETECTED_NO_READING_PROMOTION",
        )

    def test_type_ledger_and_physical_artifact_site_holdout(self) -> None:
        parsed = list(csv.DictReader(
            io.StringIO(TYPES.read_text(encoding="utf-8")), delimiter="\t"
        ))
        serialized_rows = [
            {key: str(value) for key, value in row.items()} for row in self.rows
        ]
        self.assertEqual(parsed, serialized_rows)
        self.assertEqual(len(parsed), 13)
        self.assertEqual(Counter(row["digitization_name_status"] for row in parsed), Counter({
            "NEITHER_DIGITIZATION": 7,
            "BOTH_DIGITIZATIONS": 4,
            "DIGITIZATION_1_ONLY": 2,
        }))
        self.assertTrue(all(
            row["lexical_evidence"] == "false"
            and row["semantic_mutation"] == "false"
            and row["promotion_allowed"] == "false"
            for row in parsed
        ))

        name_rows = [
            row for row in parsed
            if row["digitization_name_status"] != "NEITHER_DIGITIZATION"
        ]
        nonname_rows = [
            row for row in parsed
            if row["digitization_name_status"] == "NEITHER_DIGITIZATION"
        ]
        self.assertEqual(
            (sum(int(row["la_occurrences"]) for row in name_rows),
             sum(int(row["physical_artifact_count"]) for row in name_rows),
             sum(int(row["physical_artifact_count"]) > 1 for row in name_rows)),
            (12, 11, 3),
        )
        self.assertEqual(
            (sum(int(row["physical_artifact_count"]) for row in nonname_rows),
             sum(int(row["physical_artifact_count"]) > 1 for row in nonname_rows)),
            (8, 1),
        )
        self.assertTrue(all(
            row["site_count"] == "1"
            and row["cross_site_holdout_status"] == "NO_CROSS_SITE_VALIDATION"
            for row in parsed
        ))
        self.assertEqual(R683.artifact_id("HT115a"), "HT115")
        self.assertEqual(R683.artifact_id("HT115b"), "HT115")
        self.assertEqual(R683.artifact_id("PHWa32"), "PHWa32")

        holdout = self.report["physical_artifact_site_holdout"]
        self.assertEqual(holdout["exact_name_token_references"], 12)
        self.assertEqual(holdout["exact_name_physical_artifact_sum"], 11)
        self.assertEqual(holdout["exact_name_types_on_multiple_artifacts"], 3)
        self.assertEqual(holdout["stable_nonname_physical_artifact_sum"], 8)
        self.assertEqual(holdout["stable_nonname_types_on_multiple_artifacts"], 1)
        self.assertEqual(holdout["exact_name_types_with_cross_site_validation"], 0)
        self.assertEqual(holdout["all_exact_types_with_cross_site_validation"], 0)
        self.assertEqual(holdout["cross_site_name_denominator"], 6)

    def test_r682_is_rebuilt_exactly_and_has_no_r683_overlay(self) -> None:
        rebuild = self.report["r682_rebuild"]
        self.assertTrue(rebuild["checked_outputs_reproduced_exactly"])
        self.assertFalse(rebuild["r682_edition_mutated"])
        self.assertEqual(rebuild["r683_overlay_fields_added"], 0)
        self.assertEqual(
            R683.canonical_hash(self.r682_edition),
            rebuild["edition_canonical_sha256"],
        )
        self.assertEqual(
            R683.canonical_hash(self.r682_audit),
            rebuild["audit_canonical_sha256"],
        )
        self.assertEqual(
            R683.canonical_hash(self.r682_catalogue),
            rebuild["catalogue_canonical_sha256"],
        )
        self.assertEqual(len(self.r682_refs), rebuild["reference_rows"])
        validate_json_schema(self.r682_edition, self.r682_schema, self.r682_schema)

        self.assertEqual(self.r682_edition["round"], "r682")
        self.assertNotIn("r683", json.dumps(self.r682_edition).lower())
        for record in self.r682_edition["records"]:
            for line in record["lines"]:
                self.assertFalse(any(
                    "r683" in key.lower() or "calibration" in key.lower()
                    for key in line
                ))

    def test_all_semantic_promotion_and_hypothesis_firewalls(self) -> None:
        firewall = self.report["firewall"]
        self.assertTrue(firewall["standalone_report_only"])
        self.assertTrue(all(
            value == 0
            for key, value in firewall.items()
            if key != "standalone_report_only"
        ))
        lines = [
            line
            for record in self.r682_edition["records"]
            for line in record["lines"]
        ]
        slots = [slot for line in lines for slot in line["structural_frame"]["slots"]]
        inherited = [item for line in lines for item in line["hypotheses"]]
        optional = self.r682_edition["optional_person_place_hypotheses"]
        self.assertEqual(Counter(
            line["confidence"]["lexical_semantics"] for line in lines
        ), Counter({"NONE": 3913}))
        self.assertEqual(
            sum(len(slot.get("lexical_evidence_refs", [])) for slot in slots), 0
        )
        self.assertEqual(
            (len(inherited), sum(bool(item["enabled"]) for item in inherited)),
            (610, 0),
        )
        self.assertEqual(
            (len(optional), sum(bool(item["enabled"]) for item in optional)),
            (4, 0),
        )
        self.assertEqual(
            (len(inherited) + len(optional),
             sum(bool(item["enabled"]) for item in inherited + optional)),
            (614, 0),
        )
        audit_invariants = self.r682_audit["invariants"]
        self.assertEqual(audit_invariants["semantic_mutations"], 0)
        self.assertEqual(audit_invariants["translation_or_value_promotions"], 0)
        self.assertEqual(audit_invariants["source_write_attempts"], 0)
        self.assertEqual(audit_invariants["canonical_translation_write_attempts"], 0)

    def test_raw_source_and_canonical_translation_write_guards(self) -> None:
        self.assertEqual(
            R683.sha256(R683.CANONICAL_SENTINEL),
            R683.R682_PINNED_SHA256[R683.CANONICAL_SENTINEL],
        )
        external_snapshot = R683.raw_file_snapshot(R683.R682_EXTERNAL_PATHS)
        R683.require_raw_files_unchanged(external_snapshot)

        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            path = Path(tmp) / "source.tsv"
            path.write_bytes(b"a\tb\n")
            snapshot = R683.raw_file_snapshot([path])
            R683.require_raw_files_unchanged(snapshot)
            path.write_bytes(b"a\tb\n\n")
            with self.assertRaises(AssertionError):
                R683.require_raw_files_unchanged(snapshot)


if __name__ == "__main__":
    unittest.main()
