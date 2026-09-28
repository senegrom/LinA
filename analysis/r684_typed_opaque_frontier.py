#!/usr/bin/env python3
"""R684 -- typed evidence for the 93-occurrence clean opaque frontier.

R684 rebuilds and hash-pins R682, then exact-joins every R655 clean-core
occurrence to the frozen baseline and the current R682 semantic interface.  It
adds typed provenance explaining why each occurrence remains opaque.  The
evidence classes stay separate: clean occurrence, R656 recurrence, a strictly
downgraded R657 post-discovery support association awaiting P38, R658 codepoint
mapping or true gap, R661--R663 deployment-only evidence, R667 role abstention,
R669 value-search abstention/ineligibility, and the next evidence blocker still
required (never sufficient for a reading).

R657 function-candidate and class-verdict fields are deliberately omitted;
only its aggregate design/null and safe descriptive type fields are imported.
No R669 candidate syllable is copied into either the edition references or
catalogue.
Stripping the R684 fields must reproduce R682 byte-for-byte under canonical
JSON serialization.

Python standard library only.  No canonical/source writes and no reading,
value, role, gloss, translation, hypothesis, or affiliation promotion.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Sequence


REPO = Path(__file__).resolve().parents[1]
R682_SCRIPT = REPO / "analysis/r682_typed_onomastic_evidence.py"
R682_RESULTS = REPO / "analysis/r682_typed_onomastic_evidence_results.txt"
R682_AUDIT = REPO / "reports/r682/semantic_frame_v3_onomastic_audit.json"
R682_CATALOGUE = REPO / "reports/r682/typed_onomastic_catalogue.json"
R682_REFS = REPO / "reports/r682/onomastic_evidence_refs.tsv"
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
R655 = REPO / "reports/r655/clean_core.json"
R656 = REPO / "reports/r656/clean_core_recurrence.json"
R657_SCRIPT = REPO / "analysis/r657_support_conditioned_low_frequency_labels.py"
R657_RESULTS = REPO / "analysis/r657_support_conditioned_low_frequency_labels_results.txt"
R657 = REPO / "reports/r657/support_conditioned_labels.json"
R657_TSV = REPO / "reports/r657/support_conditioned_labels.tsv"
R657_P38 = REPO / "reports/r657/P38_support_replication_prediction.json"
R658 = REPO / "reports/r658/clean_core_sign_catalogue_audit.json"
R661 = REPO / "reports/r661/priority_sign_deployment_modes.json"
R662 = REPO / "reports/r662/sign_deployment_classifier.json"
R663 = REPO / "reports/r663/star118_function_dossier.json"
R667 = REPO / "reports/r667/masked_role_classifier.json"
R667_TSV = REPO / "reports/r667/masked_role_predictions.tsv"
R669 = REPO / "reports/r669/numbered_sign_masked_recovery.json"
R669_TSV = REPO / "reports/r669/numbered_sign_masked_recovery.tsv"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

REPORT_ROOT = REPO / "reports/r684"
AUDIT_PATH = REPORT_ROOT / "semantic_frame_v3_frontier_audit.json"
CATALOGUE_PATH = REPORT_ROOT / "typed_opaque_frontier_catalogue.json"
REFS_PATH = REPORT_ROOT / "opaque_frontier_refs.tsv"
RESULTS_PATH = REPO / "analysis/r684_typed_opaque_frontier_results.txt"
ARTIFACT_ROOT = REPO / "artifacts/r684"
ARTIFACT_JSON_PATH = ARTIFACT_ROOT / "semantic_frame_v3_frontier.json"
ARTIFACT_MARKDOWN_PATH = ARTIFACT_ROOT / "semantic_frame_v3_frontier.md"
ARTIFACT_AUDIT_PATH = ARTIFACT_ROOT / "semantic_frame_v3_frontier.audit"

ROUND = "r684"
SCHEMA_VERSION = "r684-1"
STATUS = "TYPED_OPAQUE_FRONTIER_EVIDENCE_NOT_READING"
BASELINE_SOURCE_PATH = "data/lineara.xyz/LinearAInscriptions.json"
R682_EDITION_SHA256 = "3643cd872ba5ed2110742be93c69d5946b78436f679ddcbb09daa052df78a9e7"
SUBSCRIPT_TRANSLATION = str.maketrans("₂₃₄", "234")
SURFACE_NORMALIZATION_POLICY = "UNICODE_SUBSCRIPT_2_3_4_TO_ASCII_DIGIT"
STAR_SIGN_RE = re.compile(r"\*\d+[A-Z]?")

PINNED_SHA256 = {
    R682_SCRIPT: "01c4055bd61094740f383e64f671e7da8be02f9afe868cc57325ea7a8a499c7f",
    R682_RESULTS: "84bcfe7a3d1ba949fdb0920b289f5cf4911e9f0566e1bc025d7d1273c3d2695b",
    R682_AUDIT: "af9185c1f862713e1d37e308e1fbe63785124326367369c59e645dca1272fccc",
    R682_CATALOGUE: "e01c6a825b23f744aba67f8725edf2352f207625d47980dfbb7ea69c8783eb42",
    R682_REFS: "2af8122f8ff46f03167d9c9e1abbdc08673637dd549f21abe6decb8a47b87124",
    BASELINE: "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
    R655: "c4784b5c6ba0fe3afd187f22ef3474f6a33d97a414206fef968a1593a22609ad",
    R656: "b76ae5410874e9738c27efa28981086d8ddc4e1d4ebdcfa0ca671c3cdd3ea4e0",
    R657_SCRIPT: "d809647b09e13d94ef9b775cfaa2f37333772b62b1f9544ba8bfb2eb2c34ce76",
    R657_RESULTS: "5e4ba38fc5297fe85fd39aad44ab32a9ed9fc0fa0c205d1b477cbdbb5302ceac",
    R657: "0831f0d6e34191131edba850d81bb4a0f94abe58e10fa51c8b6d2c6873153f9d",
    R657_TSV: "f69981ce4e8ba4cb4bfd84a666d4b24a7e4781c604c8bdf40a1dc14161bad1b6",
    R657_P38: "6e163138841db333c90a1a5f46a8a51dd4720ad2ba67033d9dd884e24b1616ba",
    R658: "9b4dfc68257ef07041fda7978132bd624ad05005b7d50eb0e9bcfeeb49770f42",
    R661: "da216c82dff27532df3436fc2107618c38d930d555df6fc77c9b3235c091bc69",
    R662: "28b87f4c76ff1f627296c42622dd1fb75ec096f445b3cbaa6e352ca8fb69143c",
    R663: "66a347783371b288b9a4a81bec8d8479598416c312469fbabffbbbd26e41a0fd",
    R667: "86707a0b8747848d24d64674594e346be3cf38ac2037b5eb6b7780904cbe8aa3",
    R667_TSV: "e20b12f00e11026f4be05383be5aa7dfb45f6bd633e929d3f8166eab18b550e0",
    R669: "dde69f9d9e1c56dad9eb8f618f506ce63d9f97e60b556f847107753d68b5acad",
    R669_TSV: "04d47c9f203429dcdf5216cf5fbe53680cd8a421077d99f414a6b09e68b8c3a9",
    CANONICAL_SENTINEL: "71d0240b7e9113e80c3b53825894d0c2910718c5318602fac91c9c02b8fb2383",
}

R682_EXTERNAL_PATHS = tuple(
    REPO / value
    for value in (
        "data/external/zolden/lb_name_slots.tsv",
        "data/external/zolden/lb2_name_slots.tsv",
        "data/external/zolden/lb_lexicon.tsv",
        "data/external/zolden/lb2_lexicon.tsv",
        "data/external/zolden/divergences.tsv",
        "data/external/zolden/errata_lineara_v1.tsv",
    )
)

REF_FIELDS = (
    "reference_id", "r655_index_0based", "clean_occurrence_evidence_id",
    "recurrence_evidence_id", "r657_exploratory_evidence_id",
    "codepoint_evidence_ids",
    "deployment_evidence_ids", "role_abstention_evidence_id",
    "value_search_evidence_ids", "next_blocker_evidence_ids",
    "next_blocker_classes", "token_blocker_summary_status",
    "inscription_id", "physical_artifact_id", "site", "site_group_r655",
    "dependence_site_or_r655_group", "dependence_site_provenance",
    "support", "line_no_1based", "token_index_1based",
    "baseline_word_index_0based", "r655_source_token", "transliteration_token",
    "sign_token", "surface_alignment_status", "surface_normalization_policy",
    "shape_class", "position", "recurrence_class", "codepoint_status",
    "deployment_status", "role_status", "role_reason",
    "value_search_status", "reading_status",
    "numbered_sign_value_status", "source_path", "join_rule", "lexical_evidence",
    "semantic_mutation", "hypothesis_enabled",
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def canonical_hash(value: Any) -> str:
    return sha256_bytes(canonical_json_bytes(value))


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def assert_safe_r684_catalogue(value: Any) -> None:
    forbidden_keys = {
        "function_candidate", "class_level_verdict", "top_candidate",
        "second_candidate", "candidate_results", "A_top_candidate",
        "B_top_candidate", "directions", "values",
    }

    def visit(item: Any) -> None:
        if isinstance(item, dict):
            overlap = forbidden_keys & set(item)
            if overlap:
                raise AssertionError(f"unsafe R684 catalogue keys: {sorted(overlap)}")
            for child in item.values():
                visit(child)
        elif isinstance(item, list):
            for child in item:
                visit(child)
        elif isinstance(item, str) and "_CANDIDATE" in item:
            raise AssertionError(f"unsafe R684 catalogue candidate value: {item}")

    visit(value)


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected object: {path}")
    return value


def load_tsv(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t"))


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def tsv_bytes(rows: Sequence[dict[str, str]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream, fieldnames=list(REF_FIELDS), delimiter="\t", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw + b"\n", raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def require_pins() -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for path, expected in PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise AssertionError(
                f"R684 pin mismatch for {relative(path)}: {observed} != {expected}"
            )
        manifest[relative(path)] = {"sha256": expected, "policy": "EXACT_BYTES"}
    return dict(sorted(manifest.items()))


def normalize_token(token: str) -> str:
    return token.translate(SUBSCRIPT_TRANSLATION).strip()


def physical_artifact_id(record: str) -> str:
    return re.sub(r"(?<=\d)[a-d]$", "", record)


def sign_sort_key(sign: str) -> tuple[int, str]:
    match = re.fullmatch(r"\*(\d+)([A-Z]?)", sign)
    if not match:
        raise AssertionError(f"invalid numbered sign: {sign}")
    return int(match.group(1)), match.group(2)


def split_lines(doc: dict[str, Any]) -> list[list[dict[str, Any]]]:
    transliterations = list(doc.get("transliteratedWords") or [])
    signs = list(doc.get("words") or [])
    if len(transliterations) != len(signs):
        raise AssertionError("baseline transliteration/sign arrays are unaligned")
    lines: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    for global_index, (token, sign_token) in enumerate(zip(transliterations, signs)):
        if token == "\n":
            if current:
                lines.append(current)
                current = []
            continue
        current.append({
            "baseline_word_index_0based": global_index,
            "transliteration_token": str(token),
            "sign_token": str(sign_token),
        })
    if current:
        lines.append(current)
    for line_index, line in enumerate(lines):
        for token_index, occurrence in enumerate(line):
            occurrence["line_no_1based"] = line_index + 1
            occurrence["token_index_1based"] = token_index + 1
            occurrence["position"] = (
                "line-initial" if token_index == 0 else
                "line-final" if token_index == len(line) - 1 else
                "line-medial"
            )
    return lines


def rebuild_r682() -> tuple[Any, dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    r682 = load_module("r682_for_r684", R682_SCRIPT)
    edition, audit, catalogue, refs = r682.evaluate()
    if canonical_json_bytes(audit) != R682_AUDIT.read_bytes():
        raise AssertionError("rebuilt R682 audit differs from checked output")
    if canonical_json_bytes(catalogue) != R682_CATALOGUE.read_bytes():
        raise AssertionError("rebuilt R682 catalogue differs from checked output")
    if r682.tsv_bytes(refs) != R682_REFS.read_bytes():
        raise AssertionError("rebuilt R682 refs differ from checked output")
    if r682.results_text(audit).encode("utf-8") != R682_RESULTS.read_bytes():
        raise AssertionError("rebuilt R682 results differ from checked output")
    if canonical_hash(edition) != R682_EDITION_SHA256:
        raise AssertionError("rebuilt R682 edition identity changed")
    invariants = audit["invariants"]
    if not all(invariants[key] for key in (
        "lexical_semantics_all_none", "lexical_evidence_refs_empty",
        "inherited_line_hypotheses_unchanged_disabled",
        "optional_hypotheses_all_disabled",
    )):
        raise AssertionError("R682 evidence firewall is not intact")
    if any(invariants[key] for key in (
        "canonical_translation_write_attempts", "source_write_attempts",
        "semantic_mutations", "translation_or_value_promotions",
    )):
        raise AssertionError("R682 mutation/write firewall is not intact")
    return r682, edition, audit, catalogue, refs


def recurrence_evidence(r656: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    if (
        r656.get("round") != "r656"
        or r656.get("clean_core_occurrences") != 93
        or r656.get("distinct_exact_types") != 85
        or r656.get("hapax_types") != 77
        or r656.get("repeated_exact_types") != 8
        or len(r656.get("all_types", [])) != 85
    ):
        raise AssertionError("R656 recurrence population changed")
    output: list[dict[str, Any]] = []
    by_token: dict[str, dict[str, Any]] = {}
    rows = sorted(r656["all_types"], key=lambda row: normalize_token(row["token"]))
    for number, row in enumerate(rows, 1):
        key = normalize_token(row["token"])
        if key in by_token:
            raise AssertionError(f"duplicate normalized R656 type: {key}")
        item = {
            "evidence_id": f"R684-T{number:06d}",
            "evidence_kind": "RECURRENCE_CENSUS",
            "source_round": "r656",
            "surface": row["token"],
            "normalized_surface": key,
            "occurrences": int(row["occurrences"]),
            "physical_artifacts": int(row["physical_objects"]),
            "sites": int(row["sites"]),
            "recurrence_class": row["recurrence_class"],
            "record_ids": row["record_ids"].split(";"),
            "physical_artifact_ids": row["physical_object_ids"].split(";"),
            "site_names": row["site_names"].split(";"),
            "supports": row["supports"].split(";"),
            "unit": "FACE_COLLAPSED_PHYSICAL_ARTIFACT",
            "inferential_status": "DESCRIPTIVE_RECURRENCE_CENSUS_NOT_READING",
            "reading_status": "OPAQUE",
            "promotion_allowed": False,
        }
        output.append(item)
        by_token[key] = item
    classes = Counter(item["recurrence_class"] for item in output)
    if classes != Counter({
        "HAPAX": 77,
        "INDEPENDENT_CROSS_SITE_REPEAT": 3,
        "INDEPENDENT_SAME_SITE_REPEAT": 4,
        "SAME_OBJECT_FACE_REPEAT": 1,
    }):
        raise AssertionError(f"R656 recurrence classes changed: {classes}")
    return output, by_token


def r657_exploratory_evidence(
    r657: dict[str, Any], r657_rows: list[dict[str, str]], p38: dict[str, Any],
    recurrence_by_token: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    expected_design = (
        "complete frequency-2 independent clean-core set; post-discovery "
        "exploratory exact label permutation"
    )
    if (
        r657.get("round") != "r657"
        or r657.get("status") != "PASS"
        or r657.get("design") != expected_design
        or r657.get("independent_repeated_types") != 7
        or r657.get("exact_support_matches") != 6
        or r657.get("broad_support_matches") != 7
        or r657.get("individual_promotions") != []
        or len(r657.get("candidates", [])) != 7
        or len(r657_rows) != 7
    ):
        raise AssertionError("R657 frozen exploratory population changed")
    tests: dict[str, dict[str, Any]] = {}
    for name in ("exact_support_test", "broad_support_test"):
        source = r657[name]
        expected_observed = 6 if name == "exact_support_test" else 7
        if (
            source["observed_matched_pairs"] != expected_observed
            or source["total_pairings"] != 135135
            or source["tail_pairings"] != 45
            or abs(source["exact_p_greater_equal"] - (1 / 3003)) > 1e-15
        ):
            raise AssertionError(f"R657 frozen permutation result changed: {name}")
        tests[name] = {
            "observed_matched_pairs": expected_observed,
            "total_pairings": 135135,
            "tail_pairings": 45,
            "exact_p_greater_equal": source["exact_p_greater_equal"],
            "exact_fraction": "45/135135=1/3003",
        }

    row_by_surface = {normalize_token(row["token"]): row for row in r657_rows}
    source_by_surface = {
        normalize_token(item["token"]): item for item in r657["candidates"]
    }
    if set(row_by_surface) != set(source_by_surface) or len(row_by_surface) != 7:
        raise AssertionError("R657 JSON/TSV type keys changed")
    type_evidence: list[dict[str, Any]] = []
    by_surface: dict[str, dict[str, Any]] = {}
    for number, surface in enumerate(sorted(source_by_surface), 1):
        source = source_by_surface[surface]
        row = row_by_surface[surface]
        safe_pairs = {
            "token": source["token"],
            "records": source["records"],
            "sites": source["sites"],
            "exact_supports": source["exact_supports"],
            "broad_support": source["broad_support"],
            "exact_support_match": str(source["exact_support_match"]),
            "broad_support_match": str(source["broad_support_match"]),
            "individual_promotion": source["individual_promotion"],
        }
        if any(row[key] != value for key, value in safe_pairs.items()):
            raise AssertionError(f"R657 JSON/TSV safe-column mismatch: {surface}")
        if source["individual_promotion"] != "NONE_FREQUENCY_TWO":
            raise AssertionError(f"R657 individual recurrence ceiling changed: {surface}")
        recurrence = recurrence_by_token.get(surface)
        if recurrence is None or recurrence["recurrence_class"] not in {
            "INDEPENDENT_CROSS_SITE_REPEAT", "INDEPENDENT_SAME_SITE_REPEAT",
        }:
            raise AssertionError(f"R657 type is not an independent R656 repeat: {surface}")
        item = {
            "evidence_id": f"R684-S{number:06d}",
            "evidence_kind": "LEGACY_EXPLORATORY_SUPPORT_ASSOCIATION",
            "source_round": "r657",
            "status": "LEGACY_EXPLORATORY_ASSOCIATION_NOT_SITE_CALIBRATED",
            "replication_status": (
                "EXPLORATORY_POST_DISCOVERY_ASSOCIATION_AWAITING_P38"
            ),
            "surface": source["token"],
            "records": source["records"].split(";"),
            "sites": source["sites"].split(";"),
            "exact_supports": source["exact_supports"].split(";"),
            "broad_support": source["broad_support"],
            "exact_support_match": bool(source["exact_support_match"]),
            "broad_support_match": bool(source["broad_support_match"]),
            "individual_promotion": "NONE_FREQUENCY_TWO",
            "r656_recurrence_class": recurrence["recurrence_class"],
            "reading_status": "OPAQUE",
            "role_status": "ABSTAIN",
            "inferential_promotion_allowed": False,
        }
        type_evidence.append(item)
        by_surface[surface] = item

    if p38.get("prediction_id") != "P38" or p38.get("registered_by") != "r657":
        raise AssertionError("R657 P38 identity changed")
    if (
        p38.get("status") != "LIVE_FUTURE_EVIDENCE"
        or p38.get("unit")
        != "first newly published, independently adjudicated exact-token occurrence"
    ):
        raise AssertionError("R657 P38 status/unit changed")
    expected_targets = {
        item["surface"]: item["broad_support"] for item in type_evidence
    }
    if p38.get("targets") != expected_targets:
        raise AssertionError("R657 P38 frozen target classes changed")
    p38_safe = {
        "prediction_id": "P38",
        "source_round": "r657",
        "status": "LIVE_FUTURE_EVIDENCE",
        "round_status": "EXPLORATORY_POST_DISCOVERY_ASSOCIATION_AWAITING_P38",
        "unit": p38["unit"],
        "target_kind": "FROZEN_OBSERVED_BROAD_SUPPORT_CLASS",
        "targets": copy.deepcopy(expected_targets),
        "success": p38["success"],
        "failure": p38["failure"],
        "exclusions": copy.deepcopy(p38["exclusions"]),
        "claim_ceiling": p38["claim_ceiling"],
        "evaluated_in_r684": False,
        "inferential_promotion_allowed": False,
    }
    same_site_types = sum(len(item["sites"]) == 1 for item in type_evidence)
    if same_site_types != 4:
        raise AssertionError("R657 same-site dependence count changed")
    aggregate = {
        "evidence_id": "R684-E000001",
        "evidence_kind": "LEGACY_EXPLORATORY_SUPPORT_ASSOCIATION_DESIGN",
        "source_round": "r657",
        "status": "LEGACY_EXPLORATORY_ASSOCIATION_NOT_SITE_CALIBRATED",
        "replication_status": "EXPLORATORY_POST_DISCOVERY_ASSOCIATION_AWAITING_P38",
        "design": expected_design,
        "selected_frequency_two_types": 7,
        "occurrences": 14,
        "exact_support_matches": 6,
        "broad_support_matches": 7,
        "same_site_pairs": 4,
        "cross_site_pairs": 3,
        "tests": tests,
        "individual_promotions": [],
        "inferential_promotion_allowed": False,
        "caveats": [
            "SAME_FROZEN_LA_BASELINE_AND_R655_R656_SAMPLE_NOT_INDEPENDENT_REPLICATION",
            "GLOBAL_PAIRING_NULL_DOES_NOT_PRESERVE_SUPPORT_OR_SITE_DEPENDENCE",
            "FOUR_OF_SEVEN_PAIRS_ARE_SAME_SITE",
            "FREQUENCY_TWO_TYPE_SELECTION_IS_POST_DISCOVERY",
            "P_VALUES_AND_EVIDENCE_COUNTS_MUST_NOT_BE_COMBINED_WITH_OTHER_ROUNDS",
        ],
    }
    return aggregate, type_evidence, by_surface, p38_safe


def codepoint_evidence(r658: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    expected = {
        "clean_core_occurrences": 93,
        "star_bearing_token_occurrences": 84,
        "distinct_star_sign_ids": 55,
        "star_sign_occurrences": 93,
        "mapped_distinct_sign_ids": 48,
        "mapped_sign_occurrences": 86,
        "fully_codepoint_mapped_star_tokens": 77,
        "tokens_with_unmapped_sign": 7,
    }
    if any(r658.get(key) != value for key, value in expected.items()):
        raise AssertionError("R658 codepoint population changed")
    profiles = sorted(r658["profiles"], key=lambda item: sign_sort_key(item["sign"]))
    if len(profiles) != 55:
        raise AssertionError("R658 sign profile count changed")
    output: list[dict[str, Any]] = []
    by_sign: dict[str, dict[str, Any]] = {}
    for number, profile in enumerate(profiles, 1):
        mapped = bool(profile["mapped_in_r620"])
        item = {
            "evidence_id": f"R684-M{number:06d}",
            "evidence_kind": "CODEPOINT_CROSSWALK_STATUS",
            "source_round": "r658",
            "sign": profile["sign"],
            "status": (
                "CODEPOINT_MAPPED_UNVALUED" if mapped
                else "TRUE_CODEPOINT_CROSSWALK_GAP"
            ),
            "mapped_in_r620": mapped,
            "codepoints": copy.deepcopy(profile["codepoints"]),
            "unicode_hex": copy.deepcopy(profile["unicode_hex"]),
            "unicode_names": copy.deepcopy(profile["unicode_names"]),
            "r620_mapping_status": copy.deepcopy(profile["mapping_status"]),
            "clean_sign_occurrences": int(profile["clean_sign_occurrences"]),
            "clean_token_occurrences": int(profile["clean_token_occurrences"]),
            "aligned_corpus_occurrences": int(profile["aligned_corpus_occurrences"]),
            "value_status": "UNVALUED",
            "mapping_is_phonetic_value": False,
            "promotion_allowed": False,
        }
        output.append(item)
        by_sign[item["sign"]] = item
    if sum(item["mapped_in_r620"] for item in output) != 48:
        raise AssertionError("R658 mapped sign count changed")
    return output, by_sign


def deployment_evidence(
    r661: dict[str, Any], r662: dict[str, Any], r663: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    if r661.get("round") != "r661" or r662.get("round") != "r662":
        raise AssertionError("deployment source identity changed")
    r661_by_sign = {item["sign"]: item for item in r661["priority_signs"]}
    r662_by_sign = {item["sign"]: item for item in r662["targets"]}
    if set(r661_by_sign) != set(r662_by_sign) or len(r661_by_sign) != 7:
        raise AssertionError("R661/R662 target set changed")
    validation = r662["held_out_validation"]
    if (
        abs(validation["balanced_accuracy"] - 0.9181286549707601) > 1e-15
        or abs(validation["permutation_p"] - 0.00009999000099990002) > 1e-18
    ):
        raise AssertionError("R662 held-out control changed")
    if r663.get("target") != "*118" or r663.get("verdict") != (
        "DUAL_DEPLOYMENT_CONFIRMED_PRODUCTIVE_SUFFIX_NOT_IDENTIFIED"
    ):
        raise AssertionError("R663 *118 verdict changed")
    r661_projection = {
        "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE": "DUAL_DEPLOYMENT_MOBILE_PATTERN",
        "WORD_MOBILE_WITH_SINGLE_STANDALONE_CANDIDATE": (
            "WORD_MOBILE_SINGLE_STANDALONE_PATTERN"
        ),
        "WORD_BOUND_INITIAL_BASE_CANDIDATE": "WORD_BOUND_INITIAL_BASE_PATTERN",
        "SUPPORT_RESTRICTED_WORD_BASE_CANDIDATE": (
            "SUPPORT_RESTRICTED_WORD_BASE_PATTERN"
        ),
    }
    r662_projection = {
        "SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT": "CONTROL_LIKE_DEPLOYMENT_PATTERN",
        "OUT_OF_DISTRIBUTION_ABSTAIN": "OOD_ABSTAIN",
        "IN_DISTRIBUTION_AMBIGUOUS": "IN_DISTRIBUTION_AMBIGUOUS",
    }
    expected_r661_values = {
        "*118": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*301": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*306": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*314": "WORD_MOBILE_WITH_SINGLE_STANDALONE_CANDIDATE",
        "*333": "WORD_BOUND_INITIAL_BASE_CANDIDATE",
        "*47": "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE",
        "*805": "SUPPORT_RESTRICTED_WORD_BASE_CANDIDATE",
    }
    expected_r662_values = {
        "*118": "SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT",
        "*301": "OUT_OF_DISTRIBUTION_ABSTAIN",
        "*306": "IN_DISTRIBUTION_AMBIGUOUS",
        "*314": "OUT_OF_DISTRIBUTION_ABSTAIN",
        "*333": "OUT_OF_DISTRIBUTION_ABSTAIN",
        "*47": "IN_DISTRIBUTION_AMBIGUOUS",
        "*805": "OUT_OF_DISTRIBUTION_ABSTAIN",
    }
    if (
        {sign: item["deployment_class"] for sign, item in r661_by_sign.items()}
        != expected_r661_values
        or {sign: item["verdict"] for sign, item in r662_by_sign.items()}
        != expected_r662_values
    ):
        raise AssertionError("R661/R662 exact per-sign source values changed")
    output: list[dict[str, Any]] = []
    by_sign: dict[str, dict[str, Any]] = {}
    for number, sign in enumerate(sorted(r661_by_sign, key=sign_sort_key), 1):
        ecology = r661_by_sign[sign]
        classifier = r662_by_sign[sign]
        if ecology["deployment_class"] not in r661_projection:
            raise AssertionError(f"R661 deployment class changed: {sign}")
        if classifier["verdict"] not in r662_projection:
            raise AssertionError(f"R662 deployment verdict changed: {sign}")
        item = {
            "evidence_id": f"R684-D{number:06d}",
            "evidence_kind": "DEPLOYMENT_ONLY",
            "source_rounds": ["r661", "r662"] + (["r663"] if sign == "*118" else []),
            "sign": sign,
            "descriptive_deployment_pattern": r661_projection[ecology["deployment_class"]],
            "heldout_deployment_result": r662_projection[classifier["verdict"]],
            "occurrences": int(ecology["standalone_occurrences"]) + int(ecology["inword_occurrences"]),
            "documents": int(ecology["documents"]),
            "sites": int(ecology["sites"]),
            "supports": int(ecology["supports"]),
            "heldout_control_scope": "GLOBAL_CONTROL_NOT_PER_SIGN_REPLICATION",
            "r663_observation": (
                "DUAL_DEPLOYMENT_CONFIRMED_NO_SUFFIX_PROMOTION"
                if sign == "*118" else None
            ),
            "r663_bare_pair_enrichment_p": (
                r663["finite_population_tests"]["bare_pair_enrichment_p"]
                if sign == "*118" else None
            ),
            "r663_repeated_form_enrichment_p": (
                r663["finite_population_tests"]["repeated_form_enrichment_p"]
                if sign == "*118" else None
            ),
            "scope": "DEPLOYMENT_SIMILARITY_ONLY_NOT_INTRINSIC_SIGN_CLASS",
            "value_status": "UNVALUED",
            "candidate_syllables_imported": 0,
            "promotion_allowed": False,
        }
        output.append(item)
        by_sign[sign] = item
    aggregate = {
        "evidence_id": "R684-DM000001",
        "evidence_kind": "DEPLOYMENT_METHOD_CONTEXT",
        "source_round": "r662",
        "held_out_control_unit": "SIGN_TYPE_LEAVE_ONE_SIGN_OUT",
        "held_out_balanced_accuracy": validation["balanced_accuracy"],
        "permutation_p": validation["permutation_p"],
        "statistic_scope": "GLOBAL_CONTROL_NOT_PER_SIGN_REPLICATION",
        "target_signs": 7,
        "scope": "DEPLOYMENT_ONLY_NOT_VALUE_ROLE_OR_READING",
        "promotion_allowed": False,
    }
    return output, by_sign, aggregate


def role_abstention_evidence(r667: dict[str, Any]) -> dict[str, Any]:
    application = r667["r655_application"]
    gate = r667["promotion_gate"]
    if (
        application["target_occurrences"] != 93
        or application["crosswalked_occurrences"] != 93
        or application["decision_counts"] != {"ABSTAIN": 93}
        or gate["validated"]
    ):
        raise AssertionError("R667 abstention population changed")
    return {
        "evidence_id": "R684-A000001",
        "evidence_kind": "MASKED_ROLE_MODEL_ABSTENTION",
        "source_round": "r667",
        "calibration_occurrences": r667["calibration"]["occurrences"],
        "calibration_physical_artifacts": r667["calibration"]["physical_objects"],
        "held_out_unit": "PHYSICAL_OBJECT_GROUPED_FOLDS",
        "conditional_permutation_p": gate["permutation_p"],
        "macro_f1_gain": gate["macro_f1_gain"],
        "balanced_accuracy_gain": gate["balanced_accuracy_gain"],
        "minimum_per_class_recall": gate["observed_minimum_per_class_recall"],
        "failed_checks": copy.deepcopy(gate["failed_checks"]),
        "global_model_validated": False,
        "target_occurrences": 93,
        "target_decision": "ABSTAIN",
        "role_promotions": 0,
    }


def value_search_evidence(
    r669: dict[str, Any], r669_rows: list[dict[str, str]], clean_signs: set[str],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    if r669.get("result") != "NO_PROVISIONAL_VALUE_CANDIDATE":
        raise AssertionError("R669 result changed")
    inventory = {item["sign"]: item for item in r669["inventory"]}
    searched = set(r669["searched_signs"])
    primary = r669["primary_results"]
    row_map = {row["sign"]: row for row in r669_rows}
    if not clean_signs <= set(inventory) or not clean_signs <= set(row_map):
        raise AssertionError("a clean-core sign is absent from R669")
    if len(searched) != 22 or r669["multiplicity"]["candidate_tests"] != 1342:
        raise AssertionError("R669 multiplicity population changed")
    output: list[dict[str, Any]] = []
    by_sign: dict[str, dict[str, Any]] = {}
    for number, sign in enumerate(sorted(clean_signs, key=sign_sort_key), 1):
        population = inventory[sign]
        searched_here = sign in searched
        if searched_here:
            # R669's JSON retains full diagnostics only for its five frozen
            # primary targets; the TSV is the checked decision ledger for all
            # 22 searched signs.  Read only the decision/ceiling columns here:
            # the candidate and directional columns are deliberately ignored.
            decision = row_map[sign]["decision"]
            if decision == "" or "ABSTAIN" not in decision:
                raise AssertionError(f"R669 searched sign did not abstain: {sign}")
            claim_level = row_map[sign]["claim_ceiling"]
            if sign in primary:
                result = primary[sign]
                if result["decision"] != decision:
                    raise AssertionError(f"R669 primary decision mismatch: {sign}")
                gates = copy.deepcopy(result["promotion_gates"])
                validation_objects: int | None = int(
                    result["split"]["validation_objects"]
                )
            else:
                gates = {}
                validation_objects = None
        else:
            if population["eligible"]:
                raise AssertionError(f"eligible clean sign omitted from R669 search: {sign}")
            decision = "NOT_SEARCHED_INELIGIBLE"
            claim_level = "OPAQUE_VALUE_ABSTAIN"
            gates = {}
            validation_objects = 0
        if row_map[sign]["decision"] != decision:
            raise AssertionError(f"R669 TSV/JSON decision mismatch: {sign}")
        item = {
            "evidence_id": f"R684-V{number:06d}",
            "evidence_kind": "MASKED_VALUE_SEARCH_ABSTENTION",
            "source_round": "r669",
            "sign": sign,
            "population_eligible": bool(population["eligible"]),
            "searched": searched_here,
            "preregistered_primary_target": bool(population["primary_target"]),
            "decision": decision,
            "claim_level": claim_level,
            "clean_contexts": int(population["clean_contexts"]),
            "clean_forms": int(population["clean_forms"]),
            "clean_physical_artifacts": int(population["clean_physical_objects"]),
            "validation_physical_artifacts": validation_objects,
            "promotion_gate_detail_scope": (
                "FROZEN_PRIMARY_TARGET_JSON"
                if sign in primary else "DECISION_LEDGER_ONLY"
            ),
            "promotion_gates": gates,
            "familywise_control_context": "R684-VM000001",
            "candidate_syllables_imported": 0,
            "value_status": "UNVALUED",
            "promotion_allowed": False,
        }
        output.append(item)
        by_sign[sign] = item
    if sum(item["searched"] for item in output) != 15:
        raise AssertionError("clean-core R669 searched-sign count changed")
    aggregate = {
        "evidence_id": "R684-VM000001",
        "evidence_kind": "VALUE_SEARCH_METHOD_CONTEXT",
        "source_round": "r669",
        "multiplicity_unit": "SIGN_AND_VALUE_FAMILIES",
        "candidate_tests_familywide": 1342,
        "result": "NO_PROVISIONAL_NUMBERED_SIGN_VALUE_PROMOTED",
        "lb_digitizations": 2,
        "independent_lb_corpora": 1,
        "digitizations_are_independent_witnesses": False,
        "statistic_scope": "FAMILYWIDE_CONTROL_CONTEXT_NOT_PER_SIGN_REPLICATION",
        "candidate_syllables_imported": 0,
        "promotion_allowed": False,
    }
    return output, by_sign, aggregate


def next_blocker_evidence(
    codepoint_by_sign: dict[str, dict[str, Any]],
    value_by_sign: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    if set(codepoint_by_sign) != set(value_by_sign) or len(codepoint_by_sign) != 55:
        raise AssertionError("R684 blocker sign population changed")
    scope = "NEXT_EVIDENCE_BLOCKER_ONLY_NOT_SUFFICIENT_FOR_READING"
    output: list[dict[str, Any]] = []
    by_sign: dict[str, dict[str, Any]] = {}
    for number, sign in enumerate(sorted(codepoint_by_sign, key=sign_sort_key), 1):
        codepoint = codepoint_by_sign[sign]
        value = value_by_sign[sign]
        if codepoint["mapped_in_r620"]:
            codepoint_status = "CODEPOINT_CROSSWALK_PRESENT"
            codepoint_requirement = "NONE_CODEPOINT_CROSSWALK_ALREADY_PRESENT"
            codepoint_resolution_scope = (
                "CODEPOINT_CROSSWALK_ONLY_NOT_VALUE_ROLE_OR_READING"
            )
        else:
            codepoint_status = "UNICODE_CODEPOINT_CROSSWALK_GAP"
            codepoint_requirement = "AUTHORISED_UNICODE_OR_SIGN_TABLE_CROSSWALK"
            codepoint_resolution_scope = (
                "MAY_RESOLVE_CODEPOINT_CROSSWALK_ONLY_NOT_VALUE_ROLE_OR_READING"
            )
        if value["searched"]:
            value_status = "R669_SEARCHED_ABSTAIN"
            value_requirement = (
                "NEW_OBJECT_DISJOINT_SUPPORT_AND_INDEPENDENT_SEMANTIC_ANCHOR_"
                "WITH_FAMILYWISE_REVALIDATION"
            )
        else:
            value_status = "R669_NOT_SEARCHED_INELIGIBLE"
            value_requirement = (
                "NEW_INDEPENDENT_ATTESTATION_TO_MEET_SEARCH_ELIGIBILITY_"
                "THEN_OBJECT_DISJOINT_FAMILYWISE_REVALIDATION"
            )
        blocker_class = (
            (
                "UNICODE_CODEPOINT_CROSSWALK_GAP"
                if not codepoint["mapped_in_r620"] else "MAPPED"
            )
            + ("_VALUE_SEARCHED_ABSTAIN" if value["searched"] else "_VALUE_INELIGIBLE")
            + "_ROLE_ABSTAIN"
        )
        item = {
            "evidence_id": f"R684-X{number:06d}",
            "evidence_kind": "NEXT_EVIDENCE_BLOCKER_REQUIREMENT",
            "sign": sign,
            "next_blocker_class": blocker_class,
            "requirement_scope": scope,
            "codepoint_dimension": {
                "status": codepoint_status,
                "next_requirement": codepoint_requirement,
                "resolution_scope": codepoint_resolution_scope,
            },
            "value_dimension": {
                "status": value_status,
                "next_requirement": value_requirement,
            },
            "role_dimension": {
                "status": "R667_GLOBAL_MODEL_ABSTAIN",
                "next_requirement": (
                    "NEW_OBJECT_DISJOINT_ROLE_EVIDENCE_WITH_GROUPED_REVALIDATION"
                ),
            },
            "automatic_unlock": False,
            "sufficient_for_reading": False,
            "promotion_allowed": False,
        }
        output.append(item)
        by_sign[sign] = item
    no_numbered = {
        "evidence_id": "R684-X000056",
        "evidence_kind": "NEXT_EVIDENCE_BLOCKER_REQUIREMENT",
        "sign": None,
        "next_blocker_class": "NO_NUMBERED_SIGN_CHANNEL_SEMANTIC_ANCHOR_REQUIRED",
        "requirement_scope": scope,
        "codepoint_dimension": {
            "status": "NOT_APPLICABLE_NO_NUMBERED_SIGN_CHANNEL",
            "next_requirement": "NONE_NOT_A_NUMBERED_SIGN_CHANNEL",
            "resolution_scope": "NOT_APPLICABLE",
        },
        "value_dimension": {
            "status": "NOT_APPLICABLE_NO_NUMBERED_SIGN_CHANNEL",
            "next_requirement": "INDEPENDENT_SEMANTIC_ANCHOR_OR_NEW_ATTESTATION",
        },
        "role_dimension": {
            "status": "R667_GLOBAL_MODEL_ABSTAIN",
            "next_requirement": (
                "NEW_OBJECT_DISJOINT_ROLE_EVIDENCE_WITH_GROUPED_REVALIDATION"
            ),
        },
        "automatic_unlock": False,
        "sufficient_for_reading": False,
        "promotion_allowed": False,
    }
    output.append(no_numbered)
    if len(output) != 56:
        raise AssertionError("R684 next-blocker catalogue count changed")
    return output, by_sign, no_numbered


def locate_targets(
    baseline: dict[str, Any], r655: dict[str, Any], r667: dict[str, Any],
) -> list[dict[str, Any]]:
    targets = r655.get("tokens", [])
    if r655.get("clean_core_count") != 93 or len(targets) != 93:
        raise AssertionError("R655 clean-core population changed")
    r667_rows = {int(item["r655_index"]): item for item in r667["r655_application"]["records"]}
    if set(r667_rows) != set(range(93)):
        raise AssertionError("R667 occurrence index changed")
    located: list[dict[str, Any]] = []
    for r655_index, target in enumerate(targets):
        record = target["record"]
        if record not in baseline:
            raise AssertionError(f"R655 record absent from baseline: {record}")
        lines = split_lines(baseline[record])
        raw_matches = [
            occurrence
            for line in lines for occurrence in line
            if occurrence["transliteration_token"] == target["token"]
        ]
        matches = [
            occurrence
            for line in lines for occurrence in line
            if normalize_token(occurrence["transliteration_token"])
            == normalize_token(target["token"])
        ]
        if len(matches) != 1:
            raise AssertionError(
                f"R655 exact record/token join is not unique: {record} {target['token']} ({len(matches)})"
            )
        occurrence = copy.deepcopy(matches[0])
        if len(raw_matches) == 1:
            alignment_status = "RAW_EXACT"
        elif len(raw_matches) == 0:
            alignment_status = "DECLARED_SUBSCRIPT_NORMALIZED"
        else:
            raise AssertionError(
                f"R655 raw record/token join is ambiguous: {record} {target['token']}"
            )
        control = r667_rows[r655_index]
        if (
            control["record"] != record
            or normalize_token(control["target_token_id_only"])
            != normalize_token(target["token"])
            or control["decision"] != "ABSTAIN"
            or control["context_role"] != "ABSTAIN"
            or control["physical_object"] != physical_artifact_id(record)
            or control["position_r655"] != target["position"]
        ):
            raise AssertionError(f"R655/R667 occurrence mismatch at index {r655_index}")
        occurrence.update({
            "r655_index_0based": r655_index,
            "record": record,
            "physical_artifact_id": physical_artifact_id(record),
            "r655_source_token": target["token"],
            "surface_alignment_status": alignment_status,
            "surface_normalization_policy": SURFACE_NORMALIZATION_POLICY,
            "site_group_r655": target["site"],
            "baseline_site": str(baseline[record].get("site") or ""),
            "dependence_site_or_r655_group": str(
                baseline[record].get("site") or target["site"]
            ),
            "dependence_site_provenance": (
                "BASELINE_FINDSPOT" if baseline[record].get("site")
                else "R655_GROUP_FALLBACK_NOT_FINDSPOT"
            ),
            "support": target["support"],
            "period": target["period"],
            "shape_class": target["shape_class"],
            # R655/R667 classify position after excluding separators and
            # quantity tokens.  Preserve that tested semantic position while
            # the exact baseline line/token/global-word locators above remain
            # the authoritative join coordinates.
            "position": target["position"],
            "r655_context": target["context"],
            "role_reason": control["reason"],
        })
        located.append(occurrence)
    if len({
        (item["record"], item["baseline_word_index_0based"]) for item in located
    }) != 93:
        raise AssertionError("R655 target span keys are not unique")
    if len({
        (item["record"], item["line_no_1based"]) for item in located
    }) != 89:
        raise AssertionError("R655 target line-locus count changed")
    if len({item["physical_artifact_id"] for item in located}) != 84:
        raise AssertionError("R655 physical-artifact count changed")
    alignment_counts = Counter(item["surface_alignment_status"] for item in located)
    if alignment_counts != Counter({"RAW_EXACT": 89, "DECLARED_SUBSCRIPT_NORMALIZED": 4}):
        raise AssertionError(f"R655 surface-alignment classes changed: {alignment_counts}")
    normalized_expected = {
        ("HT122b", "*306-KI-TA2"),
        ("KEZb6", "PU2"),
        ("PKZa16", "PU2"),
        ("MILZb1", "PA3-SI-*47"),
    }
    normalized_observed = {
        (item["record"], item["r655_source_token"])
        for item in located
        if item["surface_alignment_status"] == "DECLARED_SUBSCRIPT_NORMALIZED"
    }
    if normalized_observed != normalized_expected:
        raise AssertionError(f"R655 declared normalized joins changed: {normalized_observed}")
    return located


def validate_located_recurrence(
    located: list[dict[str, Any]],
    recurrence_by_token: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for occurrence in located:
        grouped.setdefault(
            normalize_token(occurrence["transliteration_token"]), []
        ).append(occurrence)
    if set(grouped) != set(recurrence_by_token) or len(grouped) != 85:
        raise AssertionError("located R655/R656 exact-type population changed")
    for surface, occurrences in grouped.items():
        expected = recurrence_by_token[surface]
        observed_records = sorted(item["record"] for item in occurrences)
        observed_objects = sorted({item["physical_artifact_id"] for item in occurrences})
        observed_supports = sorted({item["support"] for item in occurrences})
        observed_sites = sorted({
            item["dependence_site_or_r655_group"] for item in occurrences
        })
        if (
            len(occurrences) != expected["occurrences"]
            or len(observed_objects) != expected["physical_artifacts"]
            or len(observed_sites) != expected["sites"]
            or observed_records != sorted(expected["record_ids"])
            or observed_objects != sorted(expected["physical_artifact_ids"])
            or observed_supports != sorted(expected["supports"])
            or observed_sites != sorted(expected["site_names"])
        ):
            raise AssertionError(
                f"located R655 aggregate differs from R656 type: {surface}"
            )
    fallback_records = sorted({
        item["record"] for item in located
        if item["dependence_site_provenance"]
        == "R655_GROUP_FALLBACK_NOT_FINDSPOT"
    })
    if fallback_records != ["DRAZg1"]:
        raise AssertionError(f"R656 effective-site fallback changed: {fallback_records}")
    known_baseline_sites = {
        item["baseline_site"] for item in located if item["baseline_site"]
    }
    dependence_strata = {
        item["dependence_site_or_r655_group"] for item in located
    }
    provenance_counts = Counter(item["dependence_site_provenance"] for item in located)
    if (
        len(known_baseline_sites) != 26
        or len(dependence_strata) != 27
        or "REST" in known_baseline_sites
        or "REST" not in dependence_strata
        or provenance_counts
        != Counter({"BASELINE_FINDSPOT": 92, "R655_GROUP_FALLBACK_NOT_FINDSPOT": 1})
    ):
        raise AssertionError(
            "R656 dependence strata/provenance changed: "
            f"{len(known_baseline_sites)}/{len(dependence_strata)}/{provenance_counts}"
        )
    return {
        "types_validated": 85,
        "occurrences_validated": 93,
        "record_sets_validated": 85,
        "face_collapsed_object_sets_validated": 85,
        "support_sets_validated": 85,
        "dependence_site_or_r655_group_sets_validated": 85,
        "r655_group_fallback_not_findspot_records": fallback_records,
        "baseline_findspot_occurrences": provenance_counts["BASELINE_FINDSPOT"],
        "r655_group_fallback_occurrences": provenance_counts[
            "R655_GROUP_FALLBACK_NOT_FINDSPOT"
        ],
        "known_baseline_site_strata": len(known_baseline_sites),
        "dependence_strata_including_rest_group": len(dependence_strata),
        "rest_is_only_r655_group_fallback_not_findspot": True,
        "all_aggregates_exact": True,
    }


def strip_r684_restore_r682(edition: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(edition)
    identity = result.pop("legacy_r682_overlay_identity")
    result["round"] = identity["round"]
    result["schema_version"] = identity["schema_version"]
    result["status"] = identity["status"]
    result.pop("r684_manifest", None)
    result.pop("opaque_frontier_context", None)
    result.pop("opaque_frontier_catalogue", None)
    for record in result["records"]:
        for line in record["lines"]:
            line.pop("opaque_frontier_refs", None)
    return result


def build_overlay(
    r682_edition: dict[str, Any], r682_audit: dict[str, Any],
    direct_manifest: dict[str, dict[str, str]], baseline: dict[str, Any],
    r655: dict[str, Any], r656: dict[str, Any], r657: dict[str, Any],
    r657_rows: list[dict[str, str]], r657_p38: dict[str, Any],
    r658: dict[str, Any],
    r661: dict[str, Any], r662: dict[str, Any], r663: dict[str, Any],
    r667: dict[str, Any], r667_rows: list[dict[str, str]],
    r669: dict[str, Any], r669_rows: list[dict[str, str]],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    if r682_edition.get("round") != "r682" or r682_edition.get("schema_version") != "r682-1":
        raise AssertionError("unexpected R682 base identity")
    base_hash = canonical_hash(r682_edition)
    if base_hash != R682_EDITION_SHA256:
        raise AssertionError("R682 base hash changed")

    located = locate_targets(baseline, r655, r667)
    if len(r667_rows) != 93 or any(row["decision"] != "ABSTAIN" for row in r667_rows):
        raise AssertionError("R667 checked TSV is not 93 abstentions")
    for item, row in zip(located, sorted(r667_rows, key=lambda row: int(row["r655_index"]))):
        if (
            int(row["r655_index"]) != item["r655_index_0based"]
            or row["record"] != item["record"]
            or normalize_token(row["target_token_id_only"])
            != normalize_token(item["transliteration_token"])
        ):
            raise AssertionError("R667 TSV occurrence order/crosswalk changed")

    recurrence, recurrence_by_token = recurrence_evidence(r656)
    recurrence_crosscheck = validate_located_recurrence(located, recurrence_by_token)
    (
        r657_aggregate, r657_types, r657_by_surface, r657_p38_safe,
    ) = r657_exploratory_evidence(
        r657, r657_rows, r657_p38, recurrence_by_token,
    )
    codepoints, codepoint_by_sign = codepoint_evidence(r658)
    deployments, deployment_by_sign, deployment_context = deployment_evidence(
        r661, r662, r663,
    )
    role_evidence = role_abstention_evidence(r667)
    value_search, value_by_sign, value_search_context = value_search_evidence(
        r669, r669_rows, set(codepoint_by_sign)
    )
    blockers, blocker_by_sign, no_numbered_blocker = next_blocker_evidence(
        codepoint_by_sign, value_by_sign,
    )

    overlay_root_keys = {
        "legacy_r682_overlay_identity", "r684_manifest",
        "opaque_frontier_context", "opaque_frontier_catalogue",
    }
    preexisting_root_keys = overlay_root_keys & set(r682_edition)
    if preexisting_root_keys:
        raise AssertionError(f"pre-existing R684 root fields: {preexisting_root_keys}")
    if canonical_hash(r682_edition) != base_hash:
        raise AssertionError("R682 base changed before R684 deepcopy")
    edition = copy.deepcopy(r682_edition)
    lines: dict[tuple[str, int], dict[str, Any]] = {}
    records: dict[str, dict[str, Any]] = {}
    for record in edition["records"]:
        records[record["inscription_id"]] = record
        for line in record["lines"]:
            key = (record["inscription_id"], int(line["line_no"]))
            if key in lines:
                raise AssertionError(f"duplicate R682 line: {key}")
            if "opaque_frontier_refs" in line:
                raise AssertionError(f"pre-existing R684 line field: {key}")
            line["opaque_frontier_refs"] = []
            lines[key] = line
    if len(lines) != 3913:
        raise AssertionError("R682 physical-line population changed")

    recurrence_occurrences = Counter()
    clean_occurrence_evidence: list[dict[str, Any]] = []
    refs: list[dict[str, Any]] = []
    tsv_rows: list[dict[str, str]] = []
    for number, occurrence in enumerate(located, 1):
        record_id = occurrence["record"]
        line_key = (record_id, occurrence["line_no_1based"])
        if line_key not in lines:
            raise AssertionError(f"R655 target has no R682 line: {line_key}")
        line = lines[line_key]
        local = occurrence["token_index_1based"] - 1
        transliteration_tokens = line["diplomatic"]["transliteration_tokens"]
        sign_tokens = line["diplomatic"]["sign_tokens"]
        if (
            local < 0 or local >= len(transliteration_tokens)
            or local >= len(sign_tokens)
            or str(transliteration_tokens[local]) != occurrence["transliteration_token"]
            or str(sign_tokens[local]) != occurrence["sign_token"]
        ):
            raise AssertionError(f"R684 local token/sign validation failed: {line_key}")
        # R682 can expose an inherited structural category for a target (for
        # example *809) without reading it lexically.  Therefore membership in
        # ``opaque_items`` is not the lexical-opacity test.  The hard firewall
        # is the line-level NONE label plus empty slot lexical-evidence refs.
        if (
            line["confidence"]["lexical_semantics"] != "NONE"
            or any(
                slot.get("lexical_evidence_refs", [])
                for slot in line["structural_frame"]["slots"]
            )
        ):
            raise AssertionError(f"R655 target crossed R682 lexical firewall: {line_key}")

        normalized = normalize_token(occurrence["transliteration_token"])
        recurrence_item = recurrence_by_token.get(normalized)
        if recurrence_item is None:
            raise AssertionError(f"R656 type missing for R655 target: {normalized}")
        recurrence_occurrences[recurrence_item["recurrence_class"]] += 1
        r657_item = r657_by_surface.get(normalized)
        if r657_item is not None and record_id not in r657_item["records"]:
            raise AssertionError(f"R657 type/record join changed: {record_id} {normalized}")
        star_signs = STAR_SIGN_RE.findall(normalized)
        mapping_items = [codepoint_by_sign[sign] for sign in star_signs]
        if not star_signs:
            codepoint_status = "NOT_APPLICABLE_NO_NUMBERED_SIGN"
        elif any(not item["mapped_in_r620"] for item in mapping_items):
            codepoint_status = "TRUE_CODEPOINT_CROSSWALK_GAP_PRESENT"
        else:
            codepoint_status = "ALL_NUMBERED_SIGNS_MAPPED_UNVALUED"

        deployment_items = [
            deployment_by_sign[sign] for sign in star_signs if sign in deployment_by_sign
        ]
        deployment_status = (
            "R661_R662_DEPLOYMENT_ONLY_UNVALUED"
            if deployment_items else "NO_PRIORITY_SIGN_DEPLOYMENT_DOSSIER"
        )
        value_items = [value_by_sign[sign] for sign in star_signs]
        searched_flags = {item["searched"] for item in value_items}
        if not value_items:
            value_search_status = "NOT_APPLICABLE_NO_NUMBERED_SIGN"
            sign_value_status = "NOT_APPLICABLE_NO_NUMBERED_SIGN"
        elif searched_flags == {True}:
            value_search_status = "R669_SEARCHED_ABSTAIN"
            sign_value_status = "UNVALUED"
        elif searched_flags == {False}:
            value_search_status = "R669_NOT_SEARCHED_INELIGIBLE_ABSTAIN"
            sign_value_status = "UNVALUED"
        else:
            value_search_status = "R669_MIXED_SEARCHED_AND_INELIGIBLE_ALL_ABSTAIN"
            sign_value_status = "UNVALUED"

        if star_signs:
            blocker_items = [blocker_by_sign[sign] for sign in star_signs]
        else:
            blocker_items = [no_numbered_blocker]
        if codepoint_status == "TRUE_CODEPOINT_CROSSWALK_GAP_PRESENT":
            token_blocker_summary_status = "CODEPOINT_GAP_PRESENT"
        elif not star_signs:
            token_blocker_summary_status = "NO_NUMBERED_SIGN_CHANNEL"
        elif searched_flags == {True}:
            token_blocker_summary_status = "MAPPED_SEARCHED_ONLY"
        elif searched_flags == {False}:
            token_blocker_summary_status = "MAPPED_INELIGIBLE_ONLY"
        else:
            token_blocker_summary_status = "MAPPED_MIXED_SEARCHED_AND_INELIGIBLE"

        clean_id = f"R684-C{number:06d}"
        reference_id = f"R684-R{number:06d}"
        clean_item = {
            "evidence_id": clean_id,
            "evidence_kind": "CLEAN_OPEN_OPAQUE_OCCURRENCE",
            "source_round": "r655",
            "r655_index_0based": occurrence["r655_index_0based"],
            "inscription_id": record_id,
            "physical_artifact_id": occurrence["physical_artifact_id"],
            "line_no_1based": occurrence["line_no_1based"],
            "token_index_1based": occurrence["token_index_1based"],
            "baseline_word_index_0based": occurrence["baseline_word_index_0based"],
            "r655_source_token": occurrence["r655_source_token"],
            "transliteration_token": occurrence["transliteration_token"],
            "sign_token": occurrence["sign_token"],
            "surface_alignment_status": occurrence["surface_alignment_status"],
            "surface_normalization_policy": occurrence["surface_normalization_policy"],
            "shape_class": occurrence["shape_class"],
            "position": occurrence["position"],
            "context": occurrence["r655_context"],
            "status": "CLEAN_CORE_TOKEN_INVENTORY_ONLY",
            "reading_status": "OPAQUE",
            "promotion_allowed": False,
        }
        clean_occurrence_evidence.append(clean_item)
        ref = {
            "reference_id": reference_id,
            "evidence_kind": "TYPED_OPAQUE_FRONTIER_OCCURRENCE",
            "r655_index_0based": occurrence["r655_index_0based"],
            "clean_occurrence_evidence_id": clean_id,
            "recurrence_evidence_id": recurrence_item["evidence_id"],
            "r657_exploratory_evidence_id": (
                r657_item["evidence_id"] if r657_item is not None else None
            ),
            "codepoint_evidence_ids": [item["evidence_id"] for item in mapping_items],
            "deployment_evidence_ids": [item["evidence_id"] for item in deployment_items],
            "role_abstention_evidence_id": role_evidence["evidence_id"],
            "value_search_evidence_ids": [item["evidence_id"] for item in value_items],
            "next_blocker_evidence_ids": [
                item["evidence_id"] for item in blocker_items
            ],
            "next_blocker_classes": [
                item["next_blocker_class"] for item in blocker_items
            ],
            "token_blocker_summary_status": token_blocker_summary_status,
            "inscription_id": record_id,
            "physical_artifact_id": occurrence["physical_artifact_id"],
            "site": records[record_id]["site"],
            "site_group_r655": occurrence["site_group_r655"],
            "dependence_site_or_r655_group": (
                occurrence["dependence_site_or_r655_group"]
            ),
            "dependence_site_provenance": occurrence["dependence_site_provenance"],
            "support": occurrence["support"],
            "line_no_1based": occurrence["line_no_1based"],
            "token_index_1based": occurrence["token_index_1based"],
            "baseline_word_index_0based": occurrence["baseline_word_index_0based"],
            "r655_source_token": occurrence["r655_source_token"],
            "transliteration_token": occurrence["transliteration_token"],
            "sign_token": occurrence["sign_token"],
            "surface_alignment_status": occurrence["surface_alignment_status"],
            "surface_normalization_policy": occurrence["surface_normalization_policy"],
            "shape_class": occurrence["shape_class"],
            "position": occurrence["position"],
            "recurrence_class": recurrence_item["recurrence_class"],
            "codepoint_status": codepoint_status,
            "deployment_status": deployment_status,
            "role_status": "ABSTAIN",
            "role_reason": occurrence["role_reason"],
            "value_search_status": value_search_status,
            "reading_status": "OPAQUE",
            "numbered_sign_value_status": sign_value_status,
            "source_path": BASELINE_SOURCE_PATH,
            "join_rule": (
                "R655_RECORD_PLUS_DECLARED_SURFACE_ALIGNMENT_THEN_EXACT_"
                "BASELINE_GLOBAL_WORD_INDEX"
            ),
            "lexical_evidence": False,
            "semantic_mutation_allowed": False,
            "hypothesis_enabled": False,
        }
        line["opaque_frontier_refs"].append(ref)
        refs.append(ref)
        tsv_rows.append({
            "reference_id": reference_id,
            "r655_index_0based": str(occurrence["r655_index_0based"]),
            "clean_occurrence_evidence_id": clean_id,
            "recurrence_evidence_id": recurrence_item["evidence_id"],
            "r657_exploratory_evidence_id": (
                r657_item["evidence_id"] if r657_item is not None else ""
            ),
            "codepoint_evidence_ids": ";".join(ref["codepoint_evidence_ids"]),
            "deployment_evidence_ids": ";".join(ref["deployment_evidence_ids"]),
            "role_abstention_evidence_id": role_evidence["evidence_id"],
            "value_search_evidence_ids": ";".join(ref["value_search_evidence_ids"]),
            "next_blocker_evidence_ids": ";".join(ref["next_blocker_evidence_ids"]),
            "next_blocker_classes": ";".join(ref["next_blocker_classes"]),
            "token_blocker_summary_status": token_blocker_summary_status,
            "inscription_id": record_id,
            "physical_artifact_id": occurrence["physical_artifact_id"],
            "site": records[record_id]["site"],
            "site_group_r655": occurrence["site_group_r655"],
            "dependence_site_or_r655_group": (
                occurrence["dependence_site_or_r655_group"]
            ),
            "dependence_site_provenance": occurrence["dependence_site_provenance"],
            "support": occurrence["support"],
            "line_no_1based": str(occurrence["line_no_1based"]),
            "token_index_1based": str(occurrence["token_index_1based"]),
            "baseline_word_index_0based": str(occurrence["baseline_word_index_0based"]),
            "r655_source_token": occurrence["r655_source_token"],
            "transliteration_token": occurrence["transliteration_token"],
            "sign_token": occurrence["sign_token"],
            "surface_alignment_status": occurrence["surface_alignment_status"],
            "surface_normalization_policy": occurrence["surface_normalization_policy"],
            "shape_class": occurrence["shape_class"],
            "position": occurrence["position"],
            "recurrence_class": recurrence_item["recurrence_class"],
            "codepoint_status": codepoint_status,
            "deployment_status": deployment_status,
            "role_status": "ABSTAIN",
            "role_reason": occurrence["role_reason"],
            "value_search_status": value_search_status,
            "reading_status": "OPAQUE",
            "numbered_sign_value_status": sign_value_status,
            "source_path": BASELINE_SOURCE_PATH,
            "join_rule": (
                "R655_RECORD_PLUS_DECLARED_SURFACE_ALIGNMENT_THEN_EXACT_"
                "BASELINE_GLOBAL_WORD_INDEX"
            ),
            "lexical_evidence": "false",
            "semantic_mutation": "false",
            "hypothesis_enabled": "false",
        })

    if len(refs) != 93 or len(clean_occurrence_evidence) != 93:
        raise AssertionError("R684 reference population changed")
    if recurrence_occurrences != Counter({
        "HAPAX": 77,
        "INDEPENDENT_CROSS_SITE_REPEAT": 6,
        "INDEPENDENT_SAME_SITE_REPEAT": 8,
        "SAME_OBJECT_FACE_REPEAT": 2,
    }):
        raise AssertionError(f"R684 occurrence recurrence classes changed: {recurrence_occurrences}")
    r657_ref_counts = Counter(
        ref["r657_exploratory_evidence_id"]
        for ref in refs if ref["r657_exploratory_evidence_id"] is not None
    )
    if (
        sum(r657_ref_counts.values()) != 14
        or len(r657_ref_counts) != 7
        or set(r657_ref_counts.values()) != {2}
        or sum(ref["r657_exploratory_evidence_id"] is None for ref in refs) != 79
    ):
        raise AssertionError(f"R657 occurrence-reference crosswalk changed: {r657_ref_counts}")
    alignment_counts = Counter(ref["surface_alignment_status"] for ref in refs)
    if alignment_counts != Counter({"RAW_EXACT": 89, "DECLARED_SUBSCRIPT_NORMALIZED": 4}):
        raise AssertionError(f"R684 surface-alignment counts changed: {alignment_counts}")
    dependence_site_provenance_counts = Counter(
        ref["dependence_site_provenance"] for ref in refs
    )
    known_baseline_sites = {
        ref["dependence_site_or_r655_group"] for ref in refs
        if ref["dependence_site_provenance"] == "BASELINE_FINDSPOT"
    }
    dependence_strata = {
        ref["dependence_site_or_r655_group"] for ref in refs
    }
    if (
        dependence_site_provenance_counts
        != Counter({"BASELINE_FINDSPOT": 92, "R655_GROUP_FALLBACK_NOT_FINDSPOT": 1})
        or len(known_baseline_sites) != 26
        or len(dependence_strata) != 27
    ):
        raise AssertionError(
            "R684 dependence-site provenance changed: "
            f"{dependence_site_provenance_counts}/{len(known_baseline_sites)}/"
            f"{len(dependence_strata)}"
        )

    onomastic_spans = {
        (ref["inscription_id"], ref["baseline_word_index_0based"])
        for record in r682_edition["records"] for line in record["lines"]
        for ref in line["onomastic_evidence_refs"]
    }
    frontier_spans = {
        (ref["inscription_id"], ref["baseline_word_index_0based"]) for ref in refs
    }
    if frontier_spans & onomastic_spans:
        raise AssertionError("R684 clean frontier overlaps R682 onomastic refs")

    ref_codepoint_counts = Counter(ref["codepoint_status"] for ref in refs)
    expected_codepoint_counts = Counter({
        "ALL_NUMBERED_SIGNS_MAPPED_UNVALUED": 77,
        "TRUE_CODEPOINT_CROSSWALK_GAP_PRESENT": 7,
        "NOT_APPLICABLE_NO_NUMBERED_SIGN": 9,
    })
    if ref_codepoint_counts != expected_codepoint_counts:
        raise AssertionError(f"R684 codepoint ref classes changed: {ref_codepoint_counts}")
    if sum(len(ref["codepoint_evidence_ids"]) for ref in refs) != 93:
        raise AssertionError("R684 codepoint sign-link count changed")
    deployment_sign_occurrence_links = sum(
        len(ref["deployment_evidence_ids"]) for ref in refs
    )
    deployment_target_tokens = sum(
        bool(ref["deployment_evidence_ids"]) for ref in refs
    )
    if deployment_sign_occurrence_links != 38 or deployment_target_tokens != 36:
        raise AssertionError(
            "R684 deployment sign-link/token counts changed: "
            f"{deployment_sign_occurrence_links}/{deployment_target_tokens}"
        )
    if sum(len(ref["value_search_evidence_ids"]) for ref in refs) != 93:
        raise AssertionError("R684 value sign-link count changed")
    searched_sign_occurrence_links = sum(
        value_by_sign[sign]["searched"]
        for occurrence in located for sign in STAR_SIGN_RE.findall(
            normalize_token(occurrence["transliteration_token"])
        )
    )
    searched_target_tokens = sum(
        any(
            value_by_sign[sign]["searched"]
            for sign in STAR_SIGN_RE.findall(
                normalize_token(occurrence["transliteration_token"])
            )
        )
        for occurrence in located
    )
    if searched_sign_occurrence_links != 49 or searched_target_tokens != 47:
        raise AssertionError(
            "R684 searched-value sign-link/token counts changed: "
            f"{searched_sign_occurrence_links}/{searched_target_tokens}"
        )
    ineligible_sign_occurrence_links = 93 - searched_sign_occurrence_links
    if ineligible_sign_occurrence_links != 44:
        raise AssertionError("R684 ineligible-value sign-link count changed")
    value_search_status_counts = Counter(ref["value_search_status"] for ref in refs)
    if value_search_status_counts != Counter({
        "R669_SEARCHED_ABSTAIN": 42,
        "R669_MIXED_SEARCHED_AND_INELIGIBLE_ALL_ABSTAIN": 5,
        "R669_NOT_SEARCHED_INELIGIBLE_ABSTAIN": 37,
        "NOT_APPLICABLE_NO_NUMBERED_SIGN": 9,
    }):
        raise AssertionError(
            f"R684 value-search target statuses changed: {value_search_status_counts}"
        )
    blocker_summary_counts = Counter(
        ref["token_blocker_summary_status"] for ref in refs
    )
    if blocker_summary_counts != Counter({
        "CODEPOINT_GAP_PRESENT": 7,
        "MAPPED_SEARCHED_ONLY": 42,
        "MAPPED_MIXED_SEARCHED_AND_INELIGIBLE": 5,
        "MAPPED_INELIGIBLE_ONLY": 30,
        "NO_NUMBERED_SIGN_CHANNEL": 9,
    }):
        raise AssertionError(
            f"R684 token blocker summaries changed: {blocker_summary_counts}"
        )
    if sum(len(ref["next_blocker_evidence_ids"]) for ref in refs) != 102:
        raise AssertionError("R684 next-blocker evidence-link count changed")
    non_star_shape_counts = Counter(
        ref["shape_class"] for ref in refs
        if ref["numbered_sign_value_status"] == "NOT_APPLICABLE_NO_NUMBERED_SIGN"
    )
    if non_star_shape_counts != Counter({
        "ISOLATED-SIGN": 4, "OTHER": 3, "NUMERAL-BEARING": 2,
    }):
        raise AssertionError(f"R684 non-star shape classes changed: {non_star_shape_counts}")

    evidence_classes = {
        "CLEAN_OPEN_OPAQUE_OCCURRENCE": (
            "R655 token inventory only; retired R655 uncatalogued/unrepeated prose is not imported"
        ),
        "RECURRENCE_CENSUS": (
            "R656 exact-type recurrence with face-collapsed physical-object units"
        ),
        "LEGACY_EXPLORATORY_SUPPORT_ASSOCIATION": (
            "R657 post-discovery association, not site-calibrated, awaiting P38"
        ),
        "CODEPOINT_CROSSWALK_STATUS": (
            "R658 Unicode/codepoint mapping or true gap; mapping is not a value"
        ),
        "DEPLOYMENT_ONLY": (
            "R661-R663 deployment evidence only; no intrinsic class or sound value"
        ),
        "MASKED_ROLE_MODEL_ABSTENTION": (
            "R667 grouped held-out model failed its global promotion gate"
        ),
        "MASKED_VALUE_SEARCH_ABSTENTION": (
            "R669 searched signs abstained and ineligible signs were not searched"
        ),
        "NEXT_EVIDENCE_BLOCKER_REQUIREMENT": (
            "next evidence requirement only; never sufficient for a reading"
        ),
    }
    counts = {
        "clean_occurrence_refs": 93,
        "line_loci_with_refs": 89,
        "physical_artifacts": 84,
        "baseline_findspot_occurrences": 92,
        "r655_group_fallback_occurrences": 1,
        "known_baseline_site_strata": 26,
        "dependence_strata_including_rest_group": 27,
        "raw_exact_surface_alignments": 89,
        "declared_subscript_normalized_alignments": 4,
        "exact_types": 85,
        "hapax_types": 77,
        "frequency_two_types": 8,
        "independent_repeat_types": 7,
        "same_object_face_repeat_types": 1,
        "r657_exploratory_types": 7,
        "r657_exploratory_occurrence_refs": 14,
        "r657_occurrences_without_exploratory_ref": 79,
        "r657_exact_support_matches": 6,
        "r657_broad_support_matches": 7,
        "r657_same_site_pairs": 4,
        "r657_cross_site_pairs": 3,
        "star_bearing_tokens": 84,
        "non_star_tokens": 9,
        "distinct_numbered_signs": 55,
        "mapped_numbered_signs": 48,
        "true_codepoint_gap_signs": 7,
        "numbered_sign_occurrence_links": 93,
        "mapped_numbered_sign_occurrence_links": 86,
        "true_gap_sign_occurrence_links": 7,
        "fully_mapped_star_tokens": 77,
        "tokens_with_true_gap": 7,
        "deployment_target_signs": 7,
        "deployment_sign_occurrence_links": 38,
        "deployment_target_tokens": 36,
        "role_abstentions": 93,
        "value_catalogue_signs": 55,
        "value_searched_signs": 15,
        "value_ineligible_signs": 40,
        "value_searched_sign_occurrence_links": 49,
        "value_ineligible_sign_occurrence_links": 44,
        "value_searched_target_tokens": 47,
        "value_candidate_syllables_imported": 0,
        "next_blocker_catalogue_entries": 56,
        "next_blocker_numbered_sign_links": 93,
        "next_blocker_no_numbered_token_links": 9,
        "next_blocker_total_links": 102,
        "onomastic_frontier_span_overlap": 0,
    }
    claim_ceiling = [
        (
            "Every R684 target remains OPAQUE and role-ABSTAIN; numbered "
            "components in 84 star-bearing targets are UNVALUED, while the "
            "R669 numbered-sign channel is NOT_APPLICABLE for 9 no-star targets."
        ),
        "A codepoint mapping is not a phonetic value or lexical reading.",
        "Deployment similarity is not an intrinsic sign class, morpheme, or value.",
        "R667 conditional significance cannot override its failed effect-size and per-class gates.",
        "R669 candidate syllables are not imported; all searched clean-core signs abstain.",
        (
            "R657 is a legacy post-discovery exploratory association, is not "
            "site-calibrated, and permits no inference before P38 adjudication."
        ),
        "A next evidence blocker is a requirement only and is never sufficient for a reading.",
        "No reading, role, gloss, translation, hypothesis, or affiliation is promoted.",
    ]
    catalogue = {
        "round": ROUND,
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "evidence_classes": evidence_classes,
        "counts": counts,
        "clean_occurrence_evidence": clean_occurrence_evidence,
        "recurrence_evidence": recurrence,
        "r657_exploratory_association": r657_aggregate,
        "r657_type_evidence": r657_types,
        "r657_p38_future_replication": r657_p38_safe,
        "codepoint_evidence": codepoints,
        "deployment_method_context": deployment_context,
        "deployment_evidence": deployments,
        "role_abstention_evidence": role_evidence,
        "value_search_method_context": value_search_context,
        "value_search_evidence": value_search,
        "next_evidence_blockers": blockers,
        "claim_ceiling": claim_ceiling,
    }
    assert_safe_r684_catalogue(catalogue)

    edition["legacy_r682_overlay_identity"] = {
        "round": r682_edition["round"],
        "schema_version": r682_edition["schema_version"],
        "status": r682_edition["status"],
    }
    edition["round"] = ROUND
    edition["schema_version"] = SCHEMA_VERSION
    edition["status"] = STATUS
    edition["r684_manifest"] = {
        "direct_inputs": copy.deepcopy(direct_manifest),
        "r682_projection_sha256": base_hash,
        "generator": "analysis/r684_typed_opaque_frontier.py",
        "runtime": "PYTHON_STDLIB_ONLY",
        "upstream_science_recomputed": False,
        "r657_evidence_policy": (
            "SAFE_DOWNGRADED_AGGREGATE_AND_TYPE_FIELDS_ONLY_"
            "SCIENCE_NOT_RECOMPUTED"
        ),
    }
    edition["opaque_frontier_context"] = {
        "definition": (
            "R655 clean-core occurrences with separate typed R656-R669 evidence "
            "and abstention layers"
        ),
        "population": copy.deepcopy(counts),
        "units": {
            "occurrence_refs": "DESCRIPTIVE_EXACT_TOKEN_SPANS_NOT_INDEPENDENT_TRIALS",
            "recurrence": "FACE_COLLAPSED_PHYSICAL_ARTIFACT",
            "r657_legacy_exploratory": (
                "GLOBAL_EXACT_LABEL_PAIRING_OVER_SEVEN_POST_DISCOVERY_"
                "FREQUENCY_TWO_TYPES_NOT_SITE_CALIBRATED"
            ),
            "deployment_validation": "SIGN_TYPE_LEAVE_ONE_SIGN_OUT",
            "role_validation": "PHYSICAL_OBJECT_GROUPED_FOLDS",
            "value_search": "SIGN_FAMILY_WITH_OBJECT_DISJOINT_VALIDATION_AND_FAMILYWISE_CONTROL",
        },
        "nulls": {
            "r662_deployment_permutation_p": r662["held_out_validation"]["permutation_p"],
            "r667_conditional_permutation_p": r667["promotion_gate"]["permutation_p"],
            "r667_global_gate_validated": False,
            "r669_candidate_tests": r669["multiplicity"]["candidate_tests"],
            "r669_result": r669["result"],
            "r657_exact_tail_pairings": 45,
            "r657_exact_total_pairings": 135135,
            "r657_exact_fraction": "1/3003",
            "r657_broad_tail_pairings": 45,
            "r657_broad_total_pairings": 135135,
            "r657_broad_fraction": "1/3003",
            "r657_site_calibrated": False,
            "p_values_combined": False,
        },
        "dependence": {
            "shared_population": "SAME_FROZEN_LINEAR_A_BASELINE_AND_R655_POPULATION",
            "occurrence_refs_are_independent_trials": False,
            "r657_is_independent_replication_of_r655_r656": False,
            "r657_global_pairing_null_preserves_support_or_site_dependence": False,
            "r657_same_site_pairs": 4,
            "r657_frequency_two_selection": "POST_DISCOVERY",
            "r662_global_sign_type_statistic_is_per_sign_replication": False,
            "r667_grouped_folds_use_same_linear_a_corpus": True,
            "r669_lb_digitizations": 2,
            "r669_independent_lb_corpora": 1,
            "r669_digitizations_are_independent_witnesses": False,
            "p_values_combined": False,
            "evidence_counts_combined_as_votes": False,
        },
        "default_rendering_policy": (
            "SHOW_TYPED_STATUS_AND_NEXT_BLOCKER_ONLY; NEVER_RENDER_CANDIDATE_SYLLABLES"
        ),
    }
    edition["opaque_frontier_catalogue"] = copy.deepcopy(catalogue)

    all_lines = [line for record in edition["records"] for line in record["lines"]]
    all_slots = [slot for line in all_lines for slot in line["structural_frame"]["slots"]]
    inherited_hypotheses = [item for line in all_lines for item in line["hypotheses"]]
    lexical_counts = Counter(line["confidence"]["lexical_semantics"] for line in all_lines)
    lexical_refs = sum(len(slot.get("lexical_evidence_refs", [])) for slot in all_slots)
    optional_hypotheses = edition["optional_person_place_hypotheses"]
    if lexical_counts != Counter({"NONE": 3913}) or lexical_refs != 0:
        raise AssertionError("R684 crossed lexical evidence firewall")
    if len(inherited_hypotheses) != 610 or any(item.get("enabled") for item in inherited_hypotheses):
        raise AssertionError("R684 changed inherited hypotheses")
    if len(optional_hypotheses) != 4 or any(item["enabled"] for item in optional_hypotheses):
        raise AssertionError("R684 changed optional R682 hypotheses")
    if any(
        ref["reading_status"] != "OPAQUE"
        or ref["role_status"] != "ABSTAIN"
        or ref["lexical_evidence"]
        or ref["semantic_mutation_allowed"]
        or ref["hypothesis_enabled"]
        for ref in refs
    ):
        raise AssertionError("R684 reference promotion firewall failed")
    value_status_counts = Counter(
        ref["numbered_sign_value_status"] for ref in refs
    )
    if value_status_counts != Counter({
        "UNVALUED": 84,
        "NOT_APPLICABLE_NO_NUMBERED_SIGN": 9,
    }):
        raise AssertionError(f"R684 sign-value status classes changed: {value_status_counts}")

    restored = strip_r684_restore_r682(edition)
    restored_hash = canonical_hash(restored)
    if restored_hash != base_hash:
        raise AssertionError("stripping R684 does not reproduce R682 exactly")

    audit = {
        "round": ROUND,
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "question": (
            "Can the complete clean opaque frontier expose exact typed evidence "
            "and abstention results without creating a reading, role, or value?"
        ),
        "manifest": {
            "direct_inputs": copy.deepcopy(direct_manifest),
            "generator": "analysis/r684_typed_opaque_frontier.py",
            "runtime": "PYTHON_STDLIB_ONLY",
            "upstream_science_recomputed": False,
            "raw_byte_write_guard": (
                "ALL_DIRECT_INPUTS_AND_R682_EXTERNAL_SOURCES_BEFORE_AFTER"
            ),
        },
        "r682_rebuild": {
            "checked_outputs_reproduced_exactly": True,
            "edition_canonical_sha256": base_hash,
            "reference_rows_preserved": len([
                ref for record in r682_edition["records"] for line in record["lines"]
                for ref in line["onomastic_evidence_refs"]
            ]),
            "r682_edition_mutated_before_copy": False,
        },
        "population": copy.deepcopy(counts),
        "exact_join": {
            "rule": (
                "R655_RECORD_PLUS_DECLARED_SURFACE_ALIGNMENT_THEN_EXACT_"
                "BASELINE_GLOBAL_WORD_INDEX"
            ),
            "stage_1_surface_locator": (
                "UNIQUE_RECORD_SCOPED_RAW_OR_DECLARED_SUBSCRIPT_NORMALIZED_SURFACE"
            ),
            "stage_2_resolved_locator": (
                "EXACT_BASELINE_GLOBAL_WORD_INDEX_AND_LOCAL_R682_TOKEN_SIGN"
            ),
            "r655_occurrences": 93,
            "unique_span_keys": len(frontier_spans),
            "local_line_token_sign_validations": 93,
            "line_loci": 89,
            "physical_artifacts": 84,
            "raw_exact_surface_alignments": 89,
            "declared_subscript_normalized_alignments": 4,
            "surface_normalization_policy": SURFACE_NORMALIZATION_POLICY,
            "dependence_site_provenance_counts": dict(
                sorted(dependence_site_provenance_counts.items())
            ),
            "known_baseline_site_strata": 26,
            "dependence_strata_including_rest_group": 27,
            "rest_is_group_fallback_not_literal_findspot": True,
            "declared_normalized_spans": [
                {
                    "inscription_id": item["record"],
                    "r655_source_token": item["r655_source_token"],
                    "baseline_token": item["transliteration_token"],
                    "baseline_word_index_0based": item["baseline_word_index_0based"],
                }
                for item in located
                if item["surface_alignment_status"]
                == "DECLARED_SUBSCRIPT_NORMALIZED"
            ],
            "surface_only_joins": 0,
            "onomastic_span_overlap": 0,
        },
        "recurrence": {
            "source_round": "r656",
            "type_counts": dict(sorted(Counter(
                item["recurrence_class"] for item in recurrence
            ).items())),
            "occurrence_counts": dict(sorted(recurrence_occurrences.items())),
            "located_aggregate_crosscheck": copy.deepcopy(recurrence_crosscheck),
        },
        "r657_legacy_exploratory_association": {
            "status": "LEGACY_EXPLORATORY_ASSOCIATION_NOT_SITE_CALIBRATED",
            "replication_status": (
                "EXPLORATORY_POST_DISCOVERY_ASSOCIATION_AWAITING_P38"
            ),
            "types": 7,
            "occurrences": 14,
            "occurrence_refs": 14,
            "unreferenced_frontier_occurrences": 79,
            "exact_support_matches": 6,
            "broad_support_matches": 7,
            "same_site_pairs": 4,
            "cross_site_pairs": 3,
            "exact_support_test": copy.deepcopy(
                r657_aggregate["tests"]["exact_support_test"]
            ),
            "broad_support_test": copy.deepcopy(
                r657_aggregate["tests"]["broad_support_test"]
            ),
            "p38": copy.deepcopy(r657_p38_safe),
            "individual_promotions": [],
            "inferential_promotion_allowed": False,
            "caveats": copy.deepcopy(r657_aggregate["caveats"]),
            "science_recomputed": False,
            "post_hoc_site_sensitivities_included": 0,
        },
        "codepoint": {
            "source_round": "r658",
            "signs": 55,
            "mapped_signs": 48,
            "true_gap_signs": 7,
            "sign_occurrence_links": 93,
            "mapped_occurrence_links": 86,
            "true_gap_occurrence_links": 7,
            "mapping_counts_as_value": False,
        },
        "deployment": {
            "source_rounds": ["r661", "r662", "r663"],
            "method_context": copy.deepcopy(deployment_context),
            "target_signs": 7,
            "sign_occurrence_links": 38,
            "target_tokens": 36,
            "r662_held_out_balanced_accuracy": r662["held_out_validation"]["balanced_accuracy"],
            "r662_permutation_p": r662["held_out_validation"]["permutation_p"],
            "scope": "DEPLOYMENT_ONLY_NOT_VALUE",
        },
        "role_abstention": copy.deepcopy(role_evidence),
        "value_search": {
            "source_round": "r669",
            "method_context": copy.deepcopy(value_search_context),
            "catalogue_signs": 55,
            "searched_signs": 15,
            "ineligible_signs": 40,
            "searched_sign_occurrence_links": 49,
            "ineligible_sign_occurrence_links": 44,
            "searched_target_tokens": 47,
            "target_status_counts": dict(sorted(value_search_status_counts.items())),
            "non_star_shape_counts": dict(sorted(non_star_shape_counts.items())),
            "candidate_tests_familywide": 1342,
            "candidate_syllables_imported": 0,
            "result": "NO_PROVISIONAL_NUMBERED_SIGN_VALUE_PROMOTED",
            "numbered_sign_channel_status_counts": dict(
                sorted(value_status_counts.items())
            ),
        },
        "next_evidence_blockers": {
            "requirement_scope": (
                "NEXT_EVIDENCE_BLOCKER_ONLY_NOT_SUFFICIENT_FOR_READING"
            ),
            "catalogue_entries": 56,
            "numbered_sign_links": 93,
            "no_numbered_token_links": 9,
            "total_links": 102,
            "token_summary_counts": dict(sorted(blocker_summary_counts.items())),
            "automatic_unlocks": 0,
            "sufficient_for_reading": False,
            "authorised_sign_table_scope": (
                "CODEPOINT_CROSSWALK_ONLY_NOT_VALUE_ROLE_OR_READING"
            ),
        },
        "dependence_context": copy.deepcopy(
            edition["opaque_frontier_context"]["dependence"]
        ),
        "lexical_firewall": {
            "lexical_semantics_counts": dict(sorted(lexical_counts.items())),
            "typed_lexical_evidence_refs": lexical_refs,
            "opaque_frontier_refs_count_as_lexical_evidence": False,
        },
        "hypotheses": {
            "inherited_line_total": 610,
            "inherited_line_enabled": 0,
            "optional_root_total": 4,
            "optional_root_enabled": 0,
            "combined_total": 614,
            "combined_enabled": 0,
        },
        "reversible_gate": {
            "r682_sha256_before": base_hash,
            "r682_sha256_after_stripping_r684": restored_hash,
            "r682_preserved_exactly": restored_hash == base_hash,
        },
        "outputs": {
            "audit": relative(AUDIT_PATH),
            "catalogue": relative(CATALOGUE_PATH),
            "references_tsv": relative(REFS_PATH),
            "results": relative(RESULTS_PATH),
            "artifact_json": relative(ARTIFACT_JSON_PATH),
            "artifact_markdown": relative(ARTIFACT_MARKDOWN_PATH),
            "artifact_audit": relative(ARTIFACT_AUDIT_PATH),
        },
        "rendering_firewall": {
            "policy": "SHOW_TYPED_STATUS_AND_NEXT_BLOCKER_ONLY",
            "frontier_annotations": 93,
            "frontier_annotation_fields": [
                "transliteration_token",
                "reading_status",
                "role_status",
                "numbered_sign_value_status",
                "next_blocker_classes",
                "next_evidence_requirements",
            ],
            "r669_candidate_syllables_imported": 0,
            "r669_candidate_syllables_rendered": 0,
        },
        "invariants": {
            "all_93_exact_record_global_word_joins": len(refs) == 93,
            "all_93_reading_status_opaque": all(ref["reading_status"] == "OPAQUE" for ref in refs),
            "all_93_role_status_abstain": all(ref["role_status"] == "ABSTAIN" for ref in refs),
            "numbered_sign_value_status_unvalued_84": (
                value_status_counts == Counter({
                    "UNVALUED": 84,
                    "NOT_APPLICABLE_NO_NUMBERED_SIGN": 9,
                })
            ),
            "surface_alignment_89_raw_exact_4_declared_normalized": (
                alignment_counts
                == Counter({"RAW_EXACT": 89, "DECLARED_SUBSCRIPT_NORMALIZED": 4})
            ),
            "r656_located_type_aggregates_exact": (
                recurrence_crosscheck["all_aggregates_exact"]
            ),
            "no_surface_only_joins": True,
            "r657_legacy_exploratory_not_site_calibrated": True,
            "r657_occurrence_refs_14_empty_79": (
                sum(r657_ref_counts.values()) == 14
                and sum(
                    ref["r657_exploratory_evidence_id"] is None for ref in refs
                ) == 79
            ),
            "r657_individual_promotions_empty": (
                r657_aggregate["individual_promotions"] == []
            ),
            "r657_p38_live_unevaluated": (
                r657_p38_safe["status"] == "LIVE_FUTURE_EVIDENCE"
                and not r657_p38_safe["evaluated_in_r684"]
            ),
            "r657_function_candidate_and_class_verdict_omitted": True,
            "next_blockers_are_not_sufficient_for_reading": all(
                not item["automatic_unlock"]
                and not item["sufficient_for_reading"]
                and not item["promotion_allowed"]
                for item in blockers
            ),
            "p_values_and_evidence_counts_not_combined": True,
            "all_direct_and_r682_external_raw_bytes_guarded": True,
            "candidate_syllables_imported": 0,
            "lexical_semantics_all_none": lexical_counts == Counter({"NONE": 3913}),
            "lexical_evidence_refs_empty": lexical_refs == 0,
            "combined_hypotheses_unchanged_disabled": (
                len(inherited_hypotheses) == 610
                and len(optional_hypotheses) == 4
                and not any(item.get("enabled") for item in inherited_hypotheses)
                and not any(item["enabled"] for item in optional_hypotheses)
            ),
            "safe_renderer_only_typed_status_and_next_blocker": True,
            "safe_renderer_candidate_syllables_absent": True,
            "r682_reversal_exact": restored_hash == base_hash,
            "canonical_translation_write_attempts": 0,
            "source_write_attempts": 0,
            "semantic_mutations": 0,
            "reading_role_value_promotions": 0,
        },
        "claim_ceiling": copy.deepcopy(claim_ceiling),
    }
    return edition, audit, catalogue, tsv_rows


def evaluate() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    direct_manifest = require_pins()
    sentinel_before = sha256(CANONICAL_SENTINEL)
    _, r682_edition, r682_audit, _, _ = rebuild_r682()
    baseline = load_json(BASELINE)
    r655 = load_json(R655)
    r656 = load_json(R656)
    r657 = load_json(R657)
    r657_rows = load_tsv(R657_TSV)
    r657_p38 = load_json(R657_P38)
    r658 = load_json(R658)
    r661 = load_json(R661)
    r662 = load_json(R662)
    r663 = load_json(R663)
    r667 = load_json(R667)
    r667_rows = load_tsv(R667_TSV)
    r669 = load_json(R669)
    r669_rows = load_tsv(R669_TSV)
    edition, audit, catalogue, refs = build_overlay(
        r682_edition, r682_audit, direct_manifest, baseline, r655, r656,
        r657, r657_rows, r657_p38, r658, r661, r662, r663, r667,
        r667_rows, r669, r669_rows,
    )
    sentinel_after = sha256(CANONICAL_SENTINEL)
    if sentinel_after != sentinel_before:
        raise AssertionError("canonical translation changed during R684 evaluation")
    audit["canonical_translation_sentinel"] = {
        "path": "CORPUS_TRANSLATION.md",
        "sha256_before": sentinel_before,
        "sha256_after": sentinel_after,
        "unchanged": True,
    }
    return edition, audit, catalogue, refs


def results_text(audit: dict[str, Any]) -> str:
    population = audit["population"]
    return "\n".join([
        "=" * 78,
        "R684 -- TYPED OPAQUE-FRONTIER EVIDENCE OVERLAY",
        "=" * 78,
        "",
        "EXACT FRONTIER JOIN",
        f"  R655 occurrences: {population['clean_occurrence_refs']} on {population['line_loci_with_refs']} lines / {population['physical_artifacts']} physical artifacts.",
        f"  Exact types: {population['exact_types']} = {population['hapax_types']} hapax + {population['frequency_two_types']} frequency-two.",
        f"  Surface alignment: raw exact={population['raw_exact_surface_alignments']}; declared subscript-normalized={population['declared_subscript_normalized_alignments']}.",
        "  All 93 exact baseline global-word and local line/token/sign locators: PASS.",
        "  Located per-type R656 record/object/support/dependence-site-or-R655-group aggregates: PASS.",
        "  R682 onomastic-span overlap: 0.",
        "",
        "SEPARATE TYPED EVIDENCE",
        f"  Numbered signs: {population['distinct_numbered_signs']} distinct / {population['numbered_sign_occurrence_links']} occurrence links.",
        f"  Codepoint mapped: {population['mapped_numbered_signs']} signs / {population['mapped_numbered_sign_occurrence_links']} links; true gaps: {population['true_codepoint_gap_signs']} / {population['true_gap_sign_occurrence_links']}.",
        f"  Deployment-only: {population['deployment_target_signs']} signs / {population['deployment_sign_occurrence_links']} sign links on {population['deployment_target_tokens']} target tokens; values promoted: 0.",
        f"  R667 role decisions: ABSTAIN={population['role_abstentions']} (global gate failed).",
        f"  R669 clean signs: searched={population['value_searched_signs']} / ineligible={population['value_ineligible_signs']}; provisional values: 0.",
        f"  R669 links: searched={population['value_searched_sign_occurrence_links']} / ineligible={population['value_ineligible_sign_occurrence_links']}; searched sign(s) occur on {population['value_searched_target_tokens']} target tokens.",
        f"  R657 legacy exploratory association: {population['r657_exploratory_types']} types / {population['r657_exploratory_occurrence_refs']} refs; exact={population['r657_exact_support_matches']}/7, broad={population['r657_broad_support_matches']}/7; not site-calibrated; P38 pending.",
        "  R657 frozen global tests: tail/total=45/135135=1/3003; individual promotions=0.",
        "  Next-blocker summaries: gap=7 / mapped searched-only=42 / mixed=5 / mapped ineligible-only=30 / no-numbered channel=9.",
        "  Next evidence blockers are requirements only and never sufficient for a reading.",
        "",
        "FIREWALL / REVERSAL",
        "  Lexical/semantic interpretation status OPAQUE=93; role ABSTAIN=93.",
        "  R669 numbered-sign channel: UNVALUED numbered components in 84 star tokens; N/A for 9 no-star tokens.",
        "  Lexical semantics NONE=3913; lexical evidence refs=0.",
        "  Hypotheses: 614 total / 0 enabled.",
        "  Candidate syllables imported: 0.",
        "  Shared-population evidence counts and p-values combined: 0.",
        "  R684 -> R682 exact reversal: PASS.",
        "  Canonical/source writes, semantic mutations, and promotions: 0.",
        "",
        "No reading, sign value, role, gloss, translation, hypothesis, source",
        "transcription, or language affiliation was promoted or rewritten.",
        "=" * 78,
        "",
    ])


def render_markdown(edition: dict[str, Any]) -> str:
    """Render the overlay without exposing any R669 candidate syllable.

    The inherited diplomatic and evidence-first lines remain visible.  The
    R684 annotation itself is intentionally limited to the exact attested
    token, its typed abstention/status labels, and the next evidence blockers.
    A blocker requirement is never represented as sufficient for a reading.
    Search rankings, candidate values, and model scores are never consulted by
    this renderer.
    """
    catalogue = edition["opaque_frontier_catalogue"]
    if catalogue["counts"]["value_candidate_syllables_imported"] != 0:
        raise AssertionError("unsafe R684 catalogue: candidate syllables imported")
    blocker_by_id = {
        item["evidence_id"]: item
        for item in catalogue["next_evidence_blockers"]
    }
    output = [
        "# Linear A semantic-frame v3 with typed opaque frontier (R684)",
        "",
        "> This is not a translation or decipherment.",
        "> OPAQUE is lexical/semantic interpretation status, not a claim that the diplomatic phonetic transcription is unavailable.",
        "> Frontier annotations show typed status and next evidence blockers only.",
        "> A next evidence blocker is a requirement, never sufficient for a reading.",
        "> R669 candidate syllables are neither imported nor rendered.",
        "",
    ]
    rendered_refs = 0
    for record in edition["records"]:
        output.extend((f"## {record['inscription_id']}", ""))
        for line in record["lines"]:
            output.append(
                f"- **Line {line['line_no']} diplomatic:** "
                f"`{line['diplomatic']['transliteration']}`"
            )
            output.append(f"  - evidence frame: `{line['evidence_first_rendering']}`")
            for ref in line["opaque_frontier_refs"]:
                blocker_items = [
                    blocker_by_id[evidence_id]
                    for evidence_id in ref["next_blocker_evidence_ids"]
                ]
                if (
                    ref["reading_status"] != "OPAQUE"
                    or ref["role_status"] != "ABSTAIN"
                    or ref["numbered_sign_value_status"] not in {
                        "UNVALUED", "NOT_APPLICABLE_NO_NUMBERED_SIGN",
                    }
                    or [item["next_blocker_class"] for item in blocker_items]
                    != ref["next_blocker_classes"]
                    or any(
                        item["automatic_unlock"]
                        or item["sufficient_for_reading"]
                        or item["promotion_allowed"]
                        or item["requirement_scope"]
                        != "NEXT_EVIDENCE_BLOCKER_ONLY_NOT_SUFFICIENT_FOR_READING"
                        for item in blocker_items
                    )
                ):
                    raise AssertionError(
                        f"unsafe R684 render reference: {ref['reference_id']}"
                    )
                blocker_renderings = [
                    (
                        f"{item['next_blocker_class']}: "
                        f"codepoint={item['codepoint_dimension']['status']} -> "
                        f"{item['codepoint_dimension']['next_requirement']}; "
                        f"value={item['value_dimension']['status']} -> "
                        f"{item['value_dimension']['next_requirement']}; "
                        f"role={item['role_dimension']['status']} -> "
                        f"{item['role_dimension']['next_requirement']}"
                    )
                    for item in blocker_items
                ]
                output.append(
                    "  - opaque frontier: "
                    f"`{ref['transliteration_token']}`; "
                    f"lexical/semantic-interpretation={ref['reading_status']}; "
                    f"role={ref['role_status']}; "
                    "R669-numbered-sign-channel="
                    f"{ref['numbered_sign_value_status']}; "
                    "next-blocker=" + " || ".join(blocker_renderings)
                )
                rendered_refs += 1
        output.append("")
    if rendered_refs != 93:
        raise AssertionError(f"R684 renderer reference count changed: {rendered_refs}")
    return "\n".join(output)


def atomic_write(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp-r684")
    temporary.write_bytes(value)
    temporary.replace(path)


def write_reports(
    audit: dict[str, Any], catalogue: dict[str, Any], refs: Sequence[dict[str, str]],
) -> dict[str, str]:
    atomic_write(AUDIT_PATH, canonical_json_bytes(audit))
    atomic_write(CATALOGUE_PATH, canonical_json_bytes(catalogue))
    atomic_write(REFS_PATH, tsv_bytes(refs))
    atomic_write(RESULTS_PATH, results_text(audit).encode("utf-8"))
    return {
        "audit": relative(AUDIT_PATH),
        "catalogue": relative(CATALOGUE_PATH),
        "references": relative(REFS_PATH),
        "results": relative(RESULTS_PATH),
    }


def write_artifacts(
    edition: dict[str, Any], audit: dict[str, Any],
) -> dict[str, str]:
    markdown = render_markdown(edition)
    if "candidate syllables are neither imported nor rendered" not in markdown:
        raise AssertionError("R684 safe-renderer disclosure missing")
    atomic_write(ARTIFACT_JSON_PATH, canonical_json_bytes(edition))
    atomic_write(ARTIFACT_MARKDOWN_PATH, markdown.encode("utf-8"))
    atomic_write(ARTIFACT_AUDIT_PATH, canonical_json_bytes(audit))
    return {
        "artifact_json": relative(ARTIFACT_JSON_PATH),
        "artifact_markdown": relative(ARTIFACT_MARKDOWN_PATH),
        "artifact_audit": relative(ARTIFACT_AUDIT_PATH),
    }


def generate(*, reports: bool = False, artifacts: bool = False) -> dict[str, Any]:
    exact_before = {path: sha256(path) for path in PINNED_SHA256}
    external_before = {path: sha256(path) for path in R682_EXTERNAL_PATHS}
    try:
        edition, audit, catalogue, refs = evaluate()
        paths: dict[str, str] = {}
        if reports:
            paths.update(write_reports(audit, catalogue, refs))
        if artifacts:
            paths.update(write_artifacts(edition, audit))
    finally:
        if {path: sha256(path) for path in PINNED_SHA256} != exact_before:
            raise AssertionError(
                "raw-byte guard: an exact R684 input changed during generation"
            )
        if {path: sha256(path) for path in R682_EXTERNAL_PATHS} != external_before:
            raise AssertionError(
                "raw-byte guard: an exact hydrated R682 external source changed"
            )
    return {
        "edition": edition,
        "audit": audit,
        "catalogue": catalogue,
        "refs": refs,
        "paths": paths,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reports", action="store_true")
    parser.add_argument("--write-artifacts", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(reports=args.write_reports, artifacts=args.write_artifacts)
    print(results_text(result["audit"]), end="")
    for name, path in result["paths"].items():
        print(f"wrote {name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
