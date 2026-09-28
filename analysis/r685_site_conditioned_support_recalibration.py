#!/usr/bin/env python3
"""R685 -- site-conditioned recalibration of the legacy R657 association.

R657 selected the seven independent frequency-two exact types found in R655
and R656, then globally re-paired their 14 support-labelled occurrences.  Its
45/135135 = 1/3003 tail is arithmetically correct, but the selected population
is post-discovery and the global matching null does not condition on the
strong site/support structure of the corpus.

R685 is a standalone, read-only recalibration.  It rebuilds the 14 endpoints
from R684's checked occurrence ledger, independently rejoins every endpoint to
R655 and the pinned baseline source, and validates unordered recurrence
aggregates against R656 and R657.  Four exhaustive matching designs are then
kept separate:

* the controlling diagnostic fixes endpoint membership in each observed
  exact-site-pair stratum;
* a coarsened sensitivity fixes only observed same/cross endpoint-pool
  membership and ignores exact sites inside a pool;
* an occurrence-level sensitivity conditions on exactly four same-site edges;
* an occurrence-level sensitivity conditions on the observed multiset of
  exact site-pair signatures while allowing endpoint reassignment.

Every integer distribution is independently enumerated.  Exact-support,
broad-support, and joint one-sided tails are reported separately without an
add-one correction.  No minimum p-value is selected and no p-values are
combined.  R657's 1/3003 result remains a historical arithmetic reference,
not a fifth recalibrated null.  Because both the population and this
recalibration are post-discovery, none of the tests is confirmatory and no
reading, role, function, value, gloss, translation, or affiliation is
promoted.

Python standard library only.  Inputs are exact-byte pinned and raw-guarded;
reports are written only with ``--write-reports``.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Iterator, Sequence


REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
R655 = REPO / "reports/r655/clean_core.json"
R656 = REPO / "reports/r656/clean_core_recurrence.json"
R657_SCRIPT = REPO / "analysis/r657_support_conditioned_low_frequency_labels.py"
R657_RESULTS = REPO / "analysis/r657_support_conditioned_low_frequency_labels_results.txt"
R657 = REPO / "reports/r657/support_conditioned_labels.json"
R657_TSV = REPO / "reports/r657/support_conditioned_labels.tsv"
R657_P38 = REPO / "reports/r657/P38_support_replication_prediction.json"
R684_AUDIT = REPO / "reports/r684/semantic_frame_v3_frontier_audit.json"
R684_REFS = REPO / "reports/r684/opaque_frontier_refs.tsv"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

REPORT_ROOT = REPO / "reports/r685"
REPORT_PATH = REPORT_ROOT / "site_conditioned_support_recalibration.json"
PAIR_PATH = REPORT_ROOT / "site_conditioned_pair_inventory.tsv"
NULL_PATH = REPORT_ROOT / "null_distributions.tsv"
RESULTS_PATH = REPO / "analysis/r685_site_conditioned_support_recalibration_results.txt"

ROUND = "r685"
STATUS = "SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION"
SUBSCRIPT_TRANSLATION = str.maketrans("₂₃₄", "234")
SURFACE_NORMALIZATION_POLICY = "UNICODE_SUBSCRIPT_2_3_4_TO_ASCII_DIGIT"
BASELINE_SOURCE_PATH = "data/lineara.xyz/LinearAInscriptions.json"

PRIMARY_ID = "PRIMARY_EXACT_SITE_PAIR_STRATUM"
COARSENED_ID = "SENSITIVITY_COARSENED_SAME_CROSS_POOLS"
FOUR_SAME_ID = "SENSITIVITY_EXACTLY_FOUR_SAME_SITE_EDGES"
SITE_MULTISET_ID = "SENSITIVITY_EXACT_SITE_PAIR_MULTISET"
LEGACY_ID = "HISTORICAL_R657_GLOBAL_PAIRING_REFERENCE"

PINNED_SHA256 = {
    BASELINE: "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
    R655: "c4784b5c6ba0fe3afd187f22ef3474f6a33d97a414206fef968a1593a22609ad",
    R656: "b76ae5410874e9738c27efa28981086d8ddc4e1d4ebdcfa0ca671c3cdd3ea4e0",
    R657_SCRIPT: "d809647b09e13d94ef9b775cfaa2f37333772b62b1f9544ba8bfb2eb2c34ce76",
    R657_RESULTS: "5e4ba38fc5297fe85fd39aad44ab32a9ed9fc0fa0c205d1b477cbdbb5302ceac",
    R657: "0831f0d6e34191131edba850d81bb4a0f94abe58e10fa51c8b6d2c6873153f9d",
    R657_TSV: "f69981ce4e8ba4cb4bfd84a666d4b24a7e4781c604c8bdf40a1dc14161bad1b6",
    R657_P38: "6e163138841db333c90a1a5f46a8a51dd4720ad2ba67033d9dd884e24b1616ba",
    R684_AUDIT: "978b8fd91484630da32750308e23128b7cccaaceb33e5becf05d92117fb22f56",
    R684_REFS: "462904bbb7706d0418492d91ddbaee08003242f70c905a024cd649b3b45215ed",
    CANONICAL_SENTINEL: "71d0240b7e9113e80c3b53825894d0c2910718c5318602fac91c9c02b8fb2383",
}

PAIR_FIELDS = (
    "occurrence_id", "pair_id", "r684_reference_id",
    "r684_clean_occurrence_evidence_id", "r684_recurrence_evidence_id",
    "r657_exploratory_evidence_id", "surface",
    "normalized_surface", "occurrence_index_within_pair", "r655_index_0based",
    "record_id", "physical_artifact_id", "exact_site",
    "site_provenance", "r655_site_group", "exact_support", "broad_support",
    "pair_site_pattern", "exact_site_pair_stratum", "line_no_1based",
    "token_index_1based", "baseline_word_index_0based", "r655_source_token",
    "baseline_transliteration_token", "baseline_sign_token",
    "surface_alignment_status", "surface_normalization_policy",
    "r656_recurrence_class", "r657_exact_support_match",
    "r657_broad_support_match", "reading_status", "role_status",
    "promotion_allowed",
)

NULL_FIELDS = (
    "test_id", "test_class", "test_name", "exact_score", "broad_score",
    "configuration_count", "total_configurations", "observed_exact_score",
    "observed_broad_score", "exact_tail_count_ge_observed",
    "broad_tail_count_ge_observed", "joint_tail_count_ge_observed",
    "exact_tail_fraction", "broad_tail_fraction", "joint_tail_fraction",
    "exact_p_ge", "broad_p_ge", "joint_p_ge", "exchangeability_unit",
    "conditioning", "site_support_dependence_policy",
    "confirmatory_inference_allowed", "minimum_p_selection_allowed",
    "p_value_combination_allowed",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {relative(path)}")
    return value


def load_tsv(path: Path) -> list[dict[str, str]]:
    return list(
        csv.DictReader(path.read_text(encoding="utf-8").splitlines(), delimiter="\t")
    )


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {relative(path)}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def tsv_bytes(rows: Sequence[dict[str, Any]], fields: Sequence[str]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream, fieldnames=list(fields), delimiter="\t", lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def normalize_token(token: str) -> str:
    return token.translate(SUBSCRIPT_TRANSLATION).strip()


def physical_artifact_id(record: str) -> str:
    return re.sub(r"(?<=\d)[a-d]$", "", record)


def broad_support(value: str) -> str:
    text = value.lower()
    if "nodule" in text:
        return "NODULE"
    if "roundel" in text:
        return "ROUNDEL"
    if "vessel" in text:
        return "VESSEL"
    if "inked" in text:
        return "INKED_INSCRIPTION"
    if any(word in text for word in ("tablet", "lames", "bar", "label")):
        return "TABLET_OR_LABEL"
    return "OTHER_OBJECT"


def bool_text(value: bool) -> str:
    return "true" if value else "false"


def fraction_text(numerator: int, denominator: int) -> str:
    divisor = math.gcd(numerator, denominator)
    return f"{numerator // divisor}/{denominator // divisor}"


def assert_safe_outputs(*values: Any) -> None:
    """Prevent legacy candidate/function labels from leaking into R685 outputs."""
    forbidden_keys = {
        "function_candidate", "class_level_verdict", "candidate_dossiers",
        "candidate_verdict", "candidate_results", "candidate_syllables",
        "top_candidate", "second_candidate", "candidates",
    }

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            overlap = forbidden_keys & set(value)
            if overlap:
                raise AssertionError(
                    f"unsafe R685 output keys: {sorted(overlap)}"
                )
            for child in value.values():
                visit(child)
        elif isinstance(value, (list, tuple)):
            for child in value:
                visit(child)
        elif isinstance(value, str) and "_CANDIDATE" in value:
            raise AssertionError(f"unsafe R685 candidate-label value: {value}")

    for item in values:
        visit(item)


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
                f"R685 pin mismatch for {relative(path)}: {observed} != {expected}"
            )
        manifest[relative(path)] = {"sha256": expected, "policy": "EXACT_BYTES"}
    return dict(sorted(manifest.items()))


def split_lines(document: dict[str, Any]) -> list[list[dict[str, Any]]]:
    transliterations = list(document.get("transliteratedWords") or [])
    signs = list(document.get("words") or [])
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
    return lines


def validate_r657_rebuild() -> tuple[dict[str, Any], list[dict[str, str]], dict[str, Any]]:
    r657 = load_json(R657)
    module = load_module("r657_for_r685", R657_SCRIPT)
    rebuilt = module.analyse()
    if rebuilt != r657:
        raise AssertionError("R657 analysis no longer rebuilds its checked JSON object")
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
    ):
        raise AssertionError("frozen R657 population or claim ceiling changed")

    tsv_rows = load_tsv(R657_TSV)
    if len(tsv_rows) != 7:
        raise AssertionError("R657 TSV candidate count changed")
    tsv_by_surface = {normalize_token(row["token"]): row for row in tsv_rows}
    json_by_surface = {
        normalize_token(row["token"]): row for row in r657["candidates"]
    }
    if set(tsv_by_surface) != set(json_by_surface) or len(tsv_by_surface) != 7:
        raise AssertionError("R657 JSON/TSV surface keys changed")
    for surface, source in json_by_surface.items():
        row = tsv_by_surface[surface]
        expected = {
            "token": source["token"],
            "records": source["records"],
            "sites": source["sites"],
            "exact_supports": source["exact_supports"],
            "broad_support": source["broad_support"],
            "exact_support_match": str(source["exact_support_match"]),
            "broad_support_match": str(source["broad_support_match"]),
            "function_candidate": source["function_candidate"],
            "individual_promotion": source["individual_promotion"],
        }
        if any(row[key] != value for key, value in expected.items()):
            raise AssertionError(f"R657 JSON/TSV mismatch for {surface}")
        if source["individual_promotion"] != "NONE_FREQUENCY_TWO":
            raise AssertionError(f"R657 individual promotion changed for {surface}")

    p38 = load_json(R657_P38)
    if (
        p38.get("prediction_id") != "P38"
        or p38.get("registered_by") != "r657"
        or p38.get("status") != "LIVE_FUTURE_EVIDENCE"
        or p38.get("unit")
        != "first newly published, independently adjudicated exact-token occurrence"
        or p38.get("targets")
        != {row["token"]: row["broad_support"] for row in r657["candidates"]}
    ):
        raise AssertionError("frozen P38 identity, status, unit, or targets changed")
    results = R657_RESULTS.read_text(encoding="utf-8")
    if "45/135135" not in results or "p = 1/3003" not in results:
        raise AssertionError("R657 historical result text changed")
    return r657, tsv_rows, p38


def checked_r684_endpoints() -> tuple[dict[str, Any], list[dict[str, str]]]:
    audit = load_json(R684_AUDIT)
    population = audit.get("population", {})
    invariants = audit.get("invariants", {})
    required_invariants = (
        "all_93_exact_record_global_word_joins",
        "no_surface_only_joins",
        "r656_located_type_aggregates_exact",
        "r657_legacy_exploratory_not_site_calibrated",
        "r657_occurrence_refs_14_empty_79",
        "r657_individual_promotions_empty",
        "r657_p38_live_unevaluated",
        "r657_function_candidate_and_class_verdict_omitted",
        "p_values_and_evidence_counts_not_combined",
    )
    if (
        audit.get("round") != "r684"
        or audit.get("status") != "TYPED_OPAQUE_FRONTIER_EVIDENCE_NOT_READING"
        or population.get("clean_occurrence_refs") != 93
        or population.get("r657_exploratory_types") != 7
        or population.get("r657_exploratory_occurrence_refs") != 14
        or not all(invariants.get(key) is True for key in required_invariants)
    ):
        raise AssertionError("R684 checked source-ledger contract changed")
    refs = load_tsv(R684_REFS)
    selected = [row for row in refs if row["r657_exploratory_evidence_id"]]
    if len(refs) != 93 or len(selected) != 14:
        raise AssertionError("R684 occurrence-ledger population changed")
    if any(
        row["reading_status"] != "OPAQUE"
        or row["role_status"] != "ABSTAIN"
        or row["lexical_evidence"] != "false"
        or row["semantic_mutation"] != "false"
        or row["hypothesis_enabled"] != "false"
        for row in selected
    ):
        raise AssertionError("R684 selected endpoint firewall changed")
    return audit, selected


def locate_baseline_occurrence(
    baseline: dict[str, Any], ledger: dict[str, str], target: dict[str, Any],
) -> dict[str, Any]:
    record = ledger["inscription_id"]
    if record not in baseline:
        raise AssertionError(f"R684/R655 record absent from baseline: {record}")
    matches = [
        occurrence
        for line in split_lines(baseline[record])
        for occurrence in line
        if normalize_token(occurrence["transliteration_token"])
        == normalize_token(target["token"])
    ]
    if len(matches) != 1:
        raise AssertionError(
            f"R685 exact record/token join is not unique: {record} {target['token']}"
        )
    occurrence = matches[0]
    expected_status = (
        "RAW_EXACT"
        if occurrence["transliteration_token"] == target["token"]
        else "DECLARED_SUBSCRIPT_NORMALIZED"
    )
    checks = {
        "baseline_word_index_0based": str(occurrence["baseline_word_index_0based"]),
        "line_no_1based": str(occurrence["line_no_1based"]),
        "token_index_1based": str(occurrence["token_index_1based"]),
        "transliteration_token": occurrence["transliteration_token"],
        "sign_token": occurrence["sign_token"],
        "surface_alignment_status": expected_status,
        "surface_normalization_policy": SURFACE_NORMALIZATION_POLICY,
    }
    if any(ledger[key] != value for key, value in checks.items()):
        raise AssertionError(f"R684/source locator mismatch: {record} {target['token']}")
    return occurrence


def build_population(
    r655: dict[str, Any], r656: dict[str, Any], r657: dict[str, Any],
    baseline: dict[str, Any], ledger_rows: Sequence[dict[str, str]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, str]], dict[str, Any]]:
    if r655.get("round") != "r655" or r655.get("clean_core_count") != 93:
        raise AssertionError("R655 clean-core population changed")
    targets = r655.get("tokens", [])
    if len(targets) != 93:
        raise AssertionError("R655 target row count changed")
    if (
        r656.get("round") != "r656"
        or r656.get("status") != "PASS"
        or r656.get("clean_core_occurrences") != 93
        or r656.get("distinct_exact_types") != 85
        or r656.get("independent_repeated_types") != 7
        or r656.get("independent_same_site_types") != 4
        or r656.get("independent_cross_site_types") != 3
    ):
        raise AssertionError("R656 recurrence population changed")

    candidate_by_surface = {
        normalize_token(row["token"]): row for row in r657["candidates"]
    }
    recurrence_rows = [
        row for row in r656["repeated_types"]
        if str(row["recurrence_class"]).startswith("INDEPENDENT_")
    ]
    recurrence_by_surface = {
        normalize_token(row["token"]): row for row in recurrence_rows
    }
    if set(candidate_by_surface) != set(recurrence_by_surface):
        raise AssertionError("R656/R657 independent-repeat type sets differ")

    ledger_by_surface: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in ledger_rows:
        ledger_by_surface[normalize_token(row["r655_source_token"])].append(row)
    if set(ledger_by_surface) != set(candidate_by_surface):
        raise AssertionError("R684 ledger/R657 selected type sets differ")
    if any(len(rows) != 2 for rows in ledger_by_surface.values()):
        raise AssertionError("each R657 type must have exactly two R684 endpoints")

    pair_rows: list[dict[str, Any]] = []
    occurrences: list[dict[str, Any]] = []
    inventory: list[dict[str, str]] = []
    occurrence_number = 0
    for pair_number, surface in enumerate(sorted(candidate_by_surface), 1):
        pair_id = f"R685-P{pair_number:06d}"
        candidate = candidate_by_surface[surface]
        recurrence = recurrence_by_surface[surface]
        endpoints = sorted(
            ledger_by_surface[surface],
            key=lambda row: (
                row["inscription_id"], int(row["baseline_word_index_0based"]),
            ),
        )

        records = {row["inscription_id"] for row in endpoints}
        artifacts = {row["physical_artifact_id"] for row in endpoints}
        sites = {row["dependence_site_or_r655_group"] for row in endpoints}
        supports = Counter(row["support"] for row in endpoints)
        if records != set(candidate["records"].split(";")):
            raise AssertionError(f"R657 record aggregate mismatch for {surface}")
        if sites != set(candidate["sites"].split(";")):
            raise AssertionError(f"R657 site aggregate mismatch for {surface}")
        if supports != Counter(candidate["exact_supports"].split(";")):
            raise AssertionError(f"R657 support aggregate mismatch for {surface}")
        if records != set(recurrence["record_ids"].split(";")):
            raise AssertionError(f"R656 record aggregate mismatch for {surface}")
        if artifacts != set(recurrence["physical_object_ids"].split(";")):
            raise AssertionError(f"R656 artifact aggregate mismatch for {surface}")
        if sites != set(recurrence["site_names"].split(";")):
            raise AssertionError(f"R656 site aggregate mismatch for {surface}")
        # R656 stores a unique support set, unlike R657's endpoint-level list.
        if set(supports) != set(recurrence["supports"].split(";")):
            raise AssertionError(f"R656 support-set mismatch for {surface}")
        if len(artifacts) != 2 or int(recurrence["physical_objects"]) != 2:
            raise AssertionError(f"R656 independent-artifact count changed for {surface}")

        site_signature = tuple(sorted(row["dependence_site_or_r655_group"] for row in endpoints))
        site_pattern = "SAME_SITE" if site_signature[0] == site_signature[1] else "CROSS_SITE"
        exact_labels = [row["support"] for row in endpoints]
        broad_labels = [broad_support(value) for value in exact_labels]
        exact_match = len(set(exact_labels)) == 1
        broad_match = len(set(broad_labels)) == 1
        if (
            exact_match is not bool(candidate["exact_support_match"])
            or broad_match is not bool(candidate["broad_support_match"])
            or candidate["individual_promotion"] != "NONE_FREQUENCY_TWO"
        ):
            raise AssertionError(f"R657 observed support status changed for {surface}")
        evidence_ids = {row["r657_exploratory_evidence_id"] for row in endpoints}
        if len(evidence_ids) != 1:
            raise AssertionError(f"R684 R657 evidence ID split for {surface}")
        r657_evidence_id = next(iter(evidence_ids))

        pair_occurrence_ids: list[str] = []
        pair_indices: list[int] = []
        for within_pair, ledger in enumerate(endpoints, 1):
            occurrence_number += 1
            occurrence_id = f"R685-O{occurrence_number:06d}"
            pair_occurrence_ids.append(occurrence_id)
            r655_index = int(ledger["r655_index_0based"])
            target = targets[r655_index]
            if (
                target["record"] != ledger["inscription_id"]
                or normalize_token(target["token"]) != surface
                or target["support"] != ledger["support"]
                or target["site"] != ledger["site_group_r655"]
            ):
                raise AssertionError(f"R655/R684 endpoint mismatch at index {r655_index}")
            located = locate_baseline_occurrence(baseline, ledger, target)
            record = ledger["inscription_id"]
            exact_site = ledger["dependence_site_or_r655_group"]
            if (
                ledger["dependence_site_provenance"] != "BASELINE_FINDSPOT"
                or str(baseline[record].get("site") or "") != exact_site
                or str(baseline[record].get("support") or "") != ledger["support"]
                or physical_artifact_id(record) != ledger["physical_artifact_id"]
                or ledger["source_path"] != BASELINE_SOURCE_PATH
            ):
                raise AssertionError(f"R684 baseline provenance mismatch: {record}")
            occurrence = {
                "occurrence_id": occurrence_id,
                "pair_id": pair_id,
                "r684_reference_id": ledger["reference_id"],
                "r684_clean_occurrence_evidence_id": ledger[
                    "clean_occurrence_evidence_id"
                ],
                "r684_recurrence_evidence_id": ledger["recurrence_evidence_id"],
                "r657_exploratory_evidence_id": r657_evidence_id,
                "surface": candidate["token"],
                "normalized_surface": surface,
                "occurrence_index_within_pair": within_pair,
                "r655_index_0based": r655_index,
                "record_id": record,
                "physical_artifact_id": ledger["physical_artifact_id"],
                "site": exact_site,
                "site_provenance": ledger["dependence_site_provenance"],
                "r655_site_group": ledger["site_group_r655"],
                "exact_support": ledger["support"],
                "broad_support": broad_support(ledger["support"]),
                "pair_site_pattern": site_pattern,
                "exact_site_pair_signature": site_signature,
                "line_no_1based": int(ledger["line_no_1based"]),
                "token_index_1based": int(ledger["token_index_1based"]),
                "baseline_word_index_0based": int(ledger["baseline_word_index_0based"]),
                "r655_source_token": ledger["r655_source_token"],
                "baseline_transliteration_token": located["transliteration_token"],
                "baseline_sign_token": located["sign_token"],
                "surface_alignment_status": ledger["surface_alignment_status"],
                "surface_normalization_policy": ledger["surface_normalization_policy"],
                "r656_recurrence_class": recurrence["recurrence_class"],
                "r657_exact_support_match": exact_match,
                "r657_broad_support_match": broad_match,
                "reading_status": "OPAQUE",
                "role_status": "ABSTAIN",
                "promotion_allowed": False,
            }
            pair_indices.append(len(occurrences))
            occurrences.append(occurrence)
            inventory.append({
                "occurrence_id": occurrence_id,
                "pair_id": pair_id,
                "r684_reference_id": ledger["reference_id"],
                "r684_clean_occurrence_evidence_id": ledger[
                    "clean_occurrence_evidence_id"
                ],
                "r684_recurrence_evidence_id": ledger["recurrence_evidence_id"],
                "r657_exploratory_evidence_id": r657_evidence_id,
                "surface": candidate["token"],
                "normalized_surface": surface,
                "occurrence_index_within_pair": str(within_pair),
                "r655_index_0based": str(r655_index),
                "record_id": record,
                "physical_artifact_id": ledger["physical_artifact_id"],
                "exact_site": exact_site,
                "site_provenance": ledger["dependence_site_provenance"],
                "r655_site_group": ledger["site_group_r655"],
                "exact_support": ledger["support"],
                "broad_support": broad_support(ledger["support"]),
                "pair_site_pattern": site_pattern,
                "exact_site_pair_stratum": " || ".join(site_signature),
                "line_no_1based": ledger["line_no_1based"],
                "token_index_1based": ledger["token_index_1based"],
                "baseline_word_index_0based": ledger["baseline_word_index_0based"],
                "r655_source_token": ledger["r655_source_token"],
                "baseline_transliteration_token": located["transliteration_token"],
                "baseline_sign_token": located["sign_token"],
                "surface_alignment_status": ledger["surface_alignment_status"],
                "surface_normalization_policy": ledger["surface_normalization_policy"],
                "r656_recurrence_class": recurrence["recurrence_class"],
                "r657_exact_support_match": bool_text(exact_match),
                "r657_broad_support_match": bool_text(broad_match),
                "reading_status": "OPAQUE",
                "role_status": "ABSTAIN",
                "promotion_allowed": "false",
            })

        pair_rows.append({
            "pair_id": pair_id,
            "r657_exploratory_evidence_id": r657_evidence_id,
            "surface": candidate["token"],
            "normalized_surface": surface,
            "occurrence_ids": pair_occurrence_ids,
            "occurrence_indices_0based": pair_indices,
            "records": [row["inscription_id"] for row in endpoints],
            "physical_artifact_ids": [row["physical_artifact_id"] for row in endpoints],
            "exact_sites": [row["dependence_site_or_r655_group"] for row in endpoints],
            "exact_site_pair_signature": list(site_signature),
            "site_pattern": site_pattern,
            "exact_supports": exact_labels,
            "broad_supports": broad_labels,
            "exact_support_match": exact_match,
            "broad_support_match": broad_match,
            "r656_recurrence_class": recurrence["recurrence_class"],
            "individual_promotion": "NONE_FREQUENCY_TWO",
            "post_discovery_selected": True,
            "confirmatory_inference_allowed": False,
        })

    site_counts = Counter(item["site"] for item in occurrences)
    exact_support_counts = Counter(item["exact_support"] for item in occurrences)
    broad_support_counts = Counter(item["broad_support"] for item in occurrences)
    alignment_counts = Counter(item["surface_alignment_status"] for item in occurrences)
    pattern_counts = Counter(item["site_pattern"] for item in pair_rows)
    if site_counts != Counter({
        "Khania": 7, "Haghia Triada": 2, "Arkhalkhori": 1,
        "Fourni": 1, "Kea": 1, "Palaikastro": 1, "Phaistos": 1,
    }):
        raise AssertionError(f"R685 selected site counts changed: {site_counts}")
    if exact_support_counts != Counter({
        "Roundel": 6, "Nodule": 4, "Inked inscription": 2,
        "Clay vessel": 1, "Stone vessel": 1,
    }):
        raise AssertionError(f"R685 exact support counts changed: {exact_support_counts}")
    if broad_support_counts != Counter({
        "ROUNDEL": 6, "NODULE": 4, "INKED_INSCRIPTION": 2, "VESSEL": 2,
    }):
        raise AssertionError(f"R685 broad support counts changed: {broad_support_counts}")
    if alignment_counts != Counter({"RAW_EXACT": 12, "DECLARED_SUBSCRIPT_NORMALIZED": 2}):
        raise AssertionError(f"R685 selected alignment counts changed: {alignment_counts}")
    if pattern_counts != Counter({"SAME_SITE": 4, "CROSS_SITE": 3}):
        raise AssertionError(f"R685 pair-pattern counts changed: {pattern_counts}")
    span_keys = {
        (item["record_id"], item["baseline_word_index_0based"])
        for item in occurrences
    }
    artifacts = {item["physical_artifact_id"] for item in occurrences}
    if len(occurrences) != 14 or len(span_keys) != 14 or len(artifacts) != 14:
        raise AssertionError("R685 endpoint/span/artifact independence count changed")
    if any(item["site_provenance"] != "BASELINE_FINDSPOT" for item in occurrences):
        raise AssertionError("a selected R685 endpoint lacks baseline findspot provenance")

    observed_exact = sum(item["exact_support_match"] for item in pair_rows)
    observed_broad = sum(item["broad_support_match"] for item in pair_rows)
    if (observed_exact, observed_broad) != (6, 7):
        raise AssertionError("R685 observed support scores changed")
    population = {
        "selected_types": len(pair_rows),
        "selected_occurrence_endpoints": len(occurrences),
        "distinct_records": len({item["record_id"] for item in occurrences}),
        "distinct_face_collapsed_physical_artifacts": len(artifacts),
        "distinct_exact_sites": len(site_counts),
        "exact_site_counts": dict(sorted(site_counts.items())),
        "exact_support_counts": dict(sorted(exact_support_counts.items())),
        "broad_support_counts": dict(sorted(broad_support_counts.items())),
        "same_site_pairs": pattern_counts["SAME_SITE"],
        "cross_site_pairs": pattern_counts["CROSS_SITE"],
        "raw_exact_surface_alignments": alignment_counts["RAW_EXACT"],
        "declared_subscript_normalized_alignments": alignment_counts[
            "DECLARED_SUBSCRIPT_NORMALIZED"
        ],
        "unique_record_global_word_locators": len(span_keys),
        "baseline_findspot_provenance_endpoints": sum(
            item["site_provenance"] == "BASELINE_FINDSPOT" for item in occurrences
        ),
    }
    return pair_rows, occurrences, inventory, population


def perfect_matchings(indices: tuple[int, ...]) -> Iterator[tuple[tuple[int, int], ...]]:
    """Enumerate every perfect matching of distinguishable occurrence indices."""
    if not indices:
        yield ()
        return
    first = indices[0]
    for position in range(1, len(indices)):
        second = indices[position]
        remainder = indices[1:position] + indices[position + 1 :]
        for rest in perfect_matchings(remainder):
            yield ((first, second),) + rest


def matching_scores(
    matching: Sequence[tuple[int, int]], occurrences: Sequence[dict[str, Any]],
) -> tuple[int, int]:
    exact = sum(
        occurrences[left]["exact_support"] == occurrences[right]["exact_support"]
        for left, right in matching
    )
    broad = sum(
        occurrences[left]["broad_support"] == occurrences[right]["broad_support"]
        for left, right in matching
    )
    return exact, broad


def site_signature(
    edge: tuple[int, int], occurrences: Sequence[dict[str, Any]],
) -> tuple[str, str]:
    return tuple(sorted((occurrences[edge[0]]["site"], occurrences[edge[1]]["site"])))


def matching_key(
    matching: Sequence[tuple[int, int]],
) -> tuple[tuple[int, int], ...]:
    """Canonical identity for a perfect matching of labelled endpoints."""
    return tuple(sorted(tuple(sorted(edge)) for edge in matching))


def convolve_joint(left: Counter[tuple[int, int]], right: Counter[tuple[int, int]]) -> Counter[tuple[int, int]]:
    output: Counter[tuple[int, int]] = Counter()
    for (exact_left, broad_left), left_count in left.items():
        for (exact_right, broad_right), right_count in right.items():
            output[(exact_left + exact_right, broad_left + broad_right)] += (
                left_count * right_count
            )
    return output


def enumerate_nulls(
    pairs: Sequence[dict[str, Any]], occurrences: Sequence[dict[str, Any]],
) -> tuple[dict[str, Counter[tuple[int, int]]], dict[str, Any]]:
    all_indices = tuple(range(len(occurrences)))
    observed_site_multiset = Counter(
        tuple(pair["exact_site_pair_signature"]) for pair in pairs
    )

    global_distribution: Counter[tuple[int, int]] = Counter()
    four_same_distribution: Counter[tuple[int, int]] = Counter()
    site_multiset_distribution: Counter[tuple[int, int]] = Counter()
    primary_global_crosscheck: Counter[tuple[int, int]] = Counter()
    coarsened_global_crosscheck: Counter[tuple[int, int]] = Counter()
    primary_keys: set[tuple[tuple[int, int], ...]] = set()
    four_same_keys: set[tuple[tuple[int, int], ...]] = set()
    coarsened_keys: set[tuple[tuple[int, int], ...]] = set()
    site_multiset_keys: set[tuple[tuple[int, int], ...]] = set()
    for matching in perfect_matchings(all_indices):
        scores = matching_scores(matching, occurrences)
        global_distribution[scores] += 1
        key = matching_key(matching)
        signatures = Counter(site_signature(edge, occurrences) for edge in matching)
        same_site_edges = sum(left == right for left, right in signatures.elements())
        if same_site_edges == 4:
            four_same_distribution[scores] += 1
            four_same_keys.add(key)
        if signatures == observed_site_multiset:
            site_multiset_distribution[scores] += 1
            site_multiset_keys.add(key)
        if all(
            tuple(occurrences[left]["exact_site_pair_signature"])
            == tuple(occurrences[right]["exact_site_pair_signature"])
            == site_signature((left, right), occurrences)
            for left, right in matching
        ):
            primary_global_crosscheck[scores] += 1
            primary_keys.add(key)
        if all(
            occurrences[left]["pair_site_pattern"]
            == occurrences[right]["pair_site_pattern"]
            for left, right in matching
        ):
            coarsened_global_crosscheck[scores] += 1
            coarsened_keys.add(key)

    primary_distribution: Counter[tuple[int, int]] = Counter({(0, 0): 1})
    by_signature: dict[tuple[str, str], list[int]] = defaultdict(list)
    for index, occurrence in enumerate(occurrences):
        by_signature[tuple(occurrence["exact_site_pair_signature"])].append(index)
    for signature in sorted(by_signature):
        local_distribution: Counter[tuple[int, int]] = Counter()
        for matching in perfect_matchings(tuple(by_signature[signature])):
            if all(site_signature(edge, occurrences) == signature for edge in matching):
                local_distribution[matching_scores(matching, occurrences)] += 1
        if not local_distribution:
            raise AssertionError(f"empty exact-site-pair stratum: {signature}")
        primary_distribution = convolve_joint(primary_distribution, local_distribution)
    if primary_distribution != primary_global_crosscheck:
        raise AssertionError(
            "independent primary Cartesian/global-predicate enumerations differ"
        )

    coarsened_distribution: Counter[tuple[int, int]] = Counter({(0, 0): 1})
    by_pattern: dict[str, list[int]] = defaultdict(list)
    for index, occurrence in enumerate(occurrences):
        by_pattern[occurrence["pair_site_pattern"]].append(index)
    if {key: len(value) for key, value in by_pattern.items()} != {
        "SAME_SITE": 8, "CROSS_SITE": 6,
    }:
        raise AssertionError("coarsened endpoint-pool sizes changed")
    for pattern in ("SAME_SITE", "CROSS_SITE"):
        local_distribution: Counter[tuple[int, int]] = Counter()
        for matching in perfect_matchings(tuple(by_pattern[pattern])):
            local_distribution[matching_scores(matching, occurrences)] += 1
        coarsened_distribution = convolve_joint(
            coarsened_distribution, local_distribution
        )
    if coarsened_distribution != coarsened_global_crosscheck:
        raise AssertionError(
            "independent coarsened Cartesian/global-predicate enumerations differ"
        )

    overlap = four_same_keys & coarsened_keys
    null_sets = {
        PRIMARY_ID: primary_keys,
        COARSENED_ID: coarsened_keys,
        FOUR_SAME_ID: four_same_keys,
        SITE_MULTISET_ID: site_multiset_keys,
    }
    overlap_matrix = {
        left: {
            right: len(null_sets[left] & null_sets[right])
            for right in (PRIMARY_ID, COARSENED_ID, FOUR_SAME_ID, SITE_MULTISET_ID)
        }
        for left in (PRIMARY_ID, COARSENED_ID, FOUR_SAME_ID, SITE_MULTISET_ID)
    }
    overlap_audit = {
        "coarsened_same_cross_pool_configurations": len(coarsened_keys),
        "exactly_four_same_site_edge_configurations": len(four_same_keys),
        "intersection_configurations": len(overlap),
        "coarsened_only_configurations": len(coarsened_keys - four_same_keys),
        "exactly_four_same_site_only_configurations": len(
            four_same_keys - coarsened_keys
        ),
        "ensembles_identical": coarsened_keys == four_same_keys,
        "pairwise_intersection_matrix": overlap_matrix,
        "interpretation": (
            "Equal universe sizes do not imply equal conditioning: the binary "
            "endpoint-pool predicate and the exactly-four-site-equal-edge "
            "predicate define different matching ensembles."
        ),
    }
    if overlap_audit != {
        "coarsened_same_cross_pool_configurations": 1575,
        "exactly_four_same_site_edge_configurations": 1575,
        "intersection_configurations": 225,
        "coarsened_only_configurations": 1350,
        "exactly_four_same_site_only_configurations": 1350,
        "ensembles_identical": False,
        "pairwise_intersection_matrix": {
            PRIMARY_ID: {
                PRIMARY_ID: 15, COARSENED_ID: 15, FOUR_SAME_ID: 15,
                SITE_MULTISET_ID: 15,
            },
            COARSENED_ID: {
                PRIMARY_ID: 15, COARSENED_ID: 1575, FOUR_SAME_ID: 225,
                SITE_MULTISET_ID: 15,
            },
            FOUR_SAME_ID: {
                PRIMARY_ID: 15, COARSENED_ID: 225, FOUR_SAME_ID: 1575,
                SITE_MULTISET_ID: 105,
            },
            SITE_MULTISET_ID: {
                PRIMARY_ID: 15, COARSENED_ID: 15, FOUR_SAME_ID: 105,
                SITE_MULTISET_ID: 105,
            },
        },
        "interpretation": overlap_audit["interpretation"],
    }:
        raise AssertionError(f"R685 n=1575 ensemble overlap changed: {overlap_audit}")

    expected = {
        PRIMARY_ID: Counter({(4, 5): 12, (6, 7): 3}),
        COARSENED_ID: Counter({
            (2, 2): 576, (3, 3): 288, (0, 0): 192, (2, 3): 168,
            (1, 1): 96, (4, 5): 90, (4, 4): 72, (0, 1): 48,
            (5, 5): 36, (6, 7): 9,
        }),
        FOUR_SAME_ID: Counter({
            (3, 3): 540, (2, 2): 480, (4, 4): 180, (4, 5): 120,
            (2, 3): 120, (5, 5): 60, (3, 4): 60, (6, 7): 15,
        }),
        SITE_MULTISET_ID: Counter({(4, 5): 90, (6, 7): 15}),
    }
    observed = {
        PRIMARY_ID: primary_distribution,
        COARSENED_ID: coarsened_distribution,
        FOUR_SAME_ID: four_same_distribution,
        SITE_MULTISET_ID: site_multiset_distribution,
        LEGACY_ID: global_distribution,
    }
    for test_id, expected_distribution in expected.items():
        if observed[test_id] != expected_distribution:
            raise AssertionError(
                f"R685 independently enumerated distribution changed: {test_id}: "
                f"{observed[test_id]}"
            )
    if sum(global_distribution.values()) != 135135:
        raise AssertionError("global 14-endpoint matching count changed")
    return observed, overlap_audit


def test_result(
    *, test_id: str, test_class: str, name: str, exchangeability_unit: str,
    conditioning: list[str], site_support_dependence_policy: str,
    limitations: list[str], distribution: Counter[tuple[int, int]],
    observed_exact: int = 6, observed_broad: int = 7,
) -> dict[str, Any]:
    total = sum(distribution.values())
    exact_tail = sum(
        count for (exact, _), count in distribution.items()
        if exact >= observed_exact
    )
    broad_tail = sum(
        count for (_, broad), count in distribution.items()
        if broad >= observed_broad
    )
    joint_tail = sum(
        count for (exact, broad), count in distribution.items()
        if exact >= observed_exact and broad >= observed_broad
    )
    return {
        "test_id": test_id,
        "test_class": test_class,
        "name": name,
        "exchangeability_unit": exchangeability_unit,
        "conditioning": conditioning,
        "site_support_dependence_policy": site_support_dependence_policy,
        "alternative": {
            "exact_support": "MATCHED_PAIRS_GREATER_THAN_OR_EQUAL_TO_6",
            "broad_support": "MATCHED_PAIRS_GREATER_THAN_OR_EQUAL_TO_7",
            "joint": "EXACT_GE_6_AND_BROAD_GE_7",
        },
        "observed": {
            "exact_support_matched_pairs": observed_exact,
            "broad_support_matched_pairs": observed_broad,
        },
        "total_configurations": total,
        "distribution": [
            {
                "exact_support_matched_pairs": exact,
                "broad_support_matched_pairs": broad,
                "configurations": count,
            }
            for (exact, broad), count in sorted(distribution.items())
        ],
        "tails": {
            "exact_support": {
                "tail_configurations": exact_tail,
                "total_configurations": total,
                "exact_fraction": fraction_text(exact_tail, total),
                "p_greater_equal": exact_tail / total,
            },
            "broad_support": {
                "tail_configurations": broad_tail,
                "total_configurations": total,
                "exact_fraction": fraction_text(broad_tail, total),
                "p_greater_equal": broad_tail / total,
            },
            "joint": {
                "tail_configurations": joint_tail,
                "total_configurations": total,
                "exact_fraction": fraction_text(joint_tail, total),
                "p_greater_equal": joint_tail / total,
            },
        },
        "tail_correction": "NONE_EXHAUSTIVE_EXACT_ENUMERATION",
        "post_discovery": True,
        "confirmatory_inference_allowed": False,
        "minimum_p_selection_allowed": False,
        "p_value_combination_allowed": False,
        "limitations": limitations,
    }


def null_tsv_rows(tests: Sequence[dict[str, Any]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for test in tests:
        tails = test["tails"]
        for item in test["distribution"]:
            rows.append({
                "test_id": test["test_id"],
                "test_class": test["test_class"],
                "test_name": test["name"],
                "exact_score": str(item["exact_support_matched_pairs"]),
                "broad_score": str(item["broad_support_matched_pairs"]),
                "configuration_count": str(item["configurations"]),
                "total_configurations": str(test["total_configurations"]),
                "observed_exact_score": str(test["observed"]["exact_support_matched_pairs"]),
                "observed_broad_score": str(test["observed"]["broad_support_matched_pairs"]),
                "exact_tail_count_ge_observed": str(tails["exact_support"]["tail_configurations"]),
                "broad_tail_count_ge_observed": str(tails["broad_support"]["tail_configurations"]),
                "joint_tail_count_ge_observed": str(tails["joint"]["tail_configurations"]),
                "exact_tail_fraction": tails["exact_support"]["exact_fraction"],
                "broad_tail_fraction": tails["broad_support"]["exact_fraction"],
                "joint_tail_fraction": tails["joint"]["exact_fraction"],
                "exact_p_ge": f"{tails['exact_support']['p_greater_equal']:.12f}",
                "broad_p_ge": f"{tails['broad_support']['p_greater_equal']:.12f}",
                "joint_p_ge": f"{tails['joint']['p_greater_equal']:.12f}",
                "exchangeability_unit": test["exchangeability_unit"],
                "conditioning": " || ".join(test["conditioning"]),
                "site_support_dependence_policy": test["site_support_dependence_policy"],
                "confirmatory_inference_allowed": "false",
                "minimum_p_selection_allowed": "false",
                "p_value_combination_allowed": "false",
            })
    return rows


def evaluate() -> tuple[dict[str, Any], list[dict[str, str]], list[dict[str, str]]]:
    manifest = require_pins()
    r657, _r657_rows, p38 = validate_r657_rebuild()
    r684_audit, ledger_rows = checked_r684_endpoints()
    r655 = load_json(R655)
    r656 = load_json(R656)
    baseline = load_json(BASELINE)
    pairs, occurrences, inventory, population = build_population(
        r655, r656, r657, baseline, ledger_rows,
    )
    distributions, overlap_audit = enumerate_nulls(pairs, occurrences)

    primary = test_result(
        test_id=PRIMARY_ID,
        test_class="CONTROLLING_RECALIBRATION_DIAGNOSTIC",
        name="Exact-site-pair-stratum conditional matching",
        exchangeability_unit=(
            "DISTINGUISHABLE_OCCURRENCE_ENDPOINTS_WITHIN_THEIR_OBSERVED_"
            "TYPE_ASSIGNED_UNORDERED_EXACT_SITE_PAIR_STRATUM"
        ),
        conditioning=[
            "FROZEN_R657_SEVEN_TYPE_FOURTEEN_ENDPOINT_POST_DISCOVERY_POPULATION",
            "ENDPOINT_SITE_AND_SUPPORT_LABELS_REMAIN_ATTACHED",
            "EACH_ENDPOINT_REMAINS_IN_ITS_OBSERVED_TYPE_ASSIGNED_EXACT_SITE_PAIR_STRATUM",
            "EVERY_REPAIRED_EDGE_MUST_REPRODUCE_THAT_STRATUM_SIGNATURE",
        ],
        site_support_dependence_policy=(
            "PRESERVES_ENDPOINT_SITE_SUPPORT_JOINT_LABELS_AND_OBSERVED_"
            "TYPE_ASSIGNED_EXACT_SITE_PAIR_STRATA"
        ),
        limitations=[
            "ONLY_KHANIA_KHANIA_HAS_MORE_THAN_ONE_TYPE_AND_IS_INFORMATIVE",
            "SIX_KHANIA_KHANIA_ENDPOINTS_YIELD_ONLY_FIFTEEN_MATCHINGS",
            "FOUR_SINGLETON_STRATA_FORCE_THREE_EXACT_AND_FOUR_BROAD_MATCHES",
            "CONDITIONS_ON_OBSERVED_LABEL_TO_SITE_TOPOLOGY_ASSIGNMENT_NOT_ONLY_AGGREGATE_TOPOLOGY",
            "MAXIMALLY_CONDITIONED_CONSERVATIVE_DIAGNOSTIC_NOT_A_PRESPECIFIED_EXCHANGEABILITY_MODEL",
            "POST_DISCOVERY_POPULATION_AND_RECALIBRATION_NOT_CONFIRMATORY",
        ],
        distribution=distributions[PRIMARY_ID],
    )
    coarsened = test_result(
        test_id=COARSENED_ID,
        test_class="SENSITIVITY_ONLY",
        name="Coarsened observed same-site/cross-site endpoint-pool matching",
        exchangeability_unit=(
            "DISTINGUISHABLE_OCCURRENCE_ENDPOINTS_WITHIN_THE_OBSERVED_"
            "BINARY_SAME_SITE_OR_CROSS_SITE_PAIR_POOL"
        ),
        conditioning=[
            "EACH_ENDPOINT_REMAINS_IN_ITS_OBSERVED_PAIRS_BINARY_SAME_OR_CROSS_POOL",
            "SUPPORT_LABELS_REMAIN_ATTACHED_TO_ENDPOINTS",
            "EXACT_SITE_IDENTITY_IS_IGNORED_INSIDE_EACH_POOL",
            "NEW_EDGES_NEED_NOT_HAVE_THE_TOPOLOGY_NAMED_BY_THEIR_ENDPOINT_POOL",
            "PERFECT_MATCHINGS_ARE_ENUMERATED_SEPARATELY_THEN_COMBINED_ACROSS_POOLS",
        ],
        site_support_dependence_policy=(
            "DOES_NOT_PRESERVE_EXACT_SITE_PAIRING; EXACT_SITE_IDENTITY_IGNORED_"
            "WITHIN_BINARY_POOLS"
        ),
        limitations=[
            "LESS_CONDITIONED_THAN_PRIMARY",
            "BINARY_POOL_MEMBERSHIP_IS_ITSELF_OBSERVED_POST_DISCOVERY_STRUCTURE",
            "SAME_POOL_REMATCHING_CAN_CREATE_AN_EXACT_CROSS_SITE_EDGE",
            "MUST_NOT_OVERRIDE_CONTROLLING_DIAGNOSTIC",
        ],
        distribution=distributions[COARSENED_ID],
    )
    four_same = test_result(
        test_id=FOUR_SAME_ID,
        test_class="SENSITIVITY_ONLY",
        name="Occurrence-level matching conditioned on exactly four same-site edges",
        exchangeability_unit="ALL_FOURTEEN_DISTINGUISHABLE_OCCURRENCE_ENDPOINTS",
        conditioning=[
            "ENDPOINT_SITE_AND_SUPPORT_LABELS_REMAIN_ATTACHED",
            "GLOBAL_PERFECT_MATCHING_HAS_EXACTLY_FOUR_SITE_EQUAL_EDGES",
            "WHICH_ENDPOINTS_OCCUPY_SAME_OR_CROSS_EDGES_MAY_CHANGE",
        ],
        site_support_dependence_policy=(
            "PRESERVES_ENDPOINT_SITE_SUPPORT_JOINT_LABELS_BUT_ONLY_CONDITIONS_"
            "THE_GLOBAL_SAME_SITE_EDGE_COUNT"
        ),
        limitations=[
            "DOES_NOT_FIX_EXACT_SITE_PAIR_SIGNATURES",
            "DOES_NOT_FIX_OBSERVED_ENDPOINT_MEMBERSHIP_IN_SAME_OR_CROSS_PAIRS",
            "MUST_NOT_OVERRIDE_CONTROLLING_DIAGNOSTIC",
        ],
        distribution=distributions[FOUR_SAME_ID],
    )
    site_multiset = test_result(
        test_id=SITE_MULTISET_ID,
        test_class="SENSITIVITY_ONLY",
        name="Occurrence-level matching conditioned on the observed exact-site-pair multiset",
        exchangeability_unit="ALL_FOURTEEN_DISTINGUISHABLE_OCCURRENCE_ENDPOINTS",
        conditioning=[
            "ENDPOINT_SITE_AND_SUPPORT_LABELS_REMAIN_ATTACHED",
            "GLOBAL_MATCHING_REPRODUCES_THE_OBSERVED_MULTISET_OF_UNORDERED_EXACT_SITE_PAIR_SIGNATURES",
            "ENDPOINT_TO_SIGNATURE_ASSIGNMENT_MAY_CHANGE",
            "THE_KHANIA_ENDPOINT_PAIRED_WITH_PHAISTOS_MAY_BE_REASSIGNED",
        ],
        site_support_dependence_policy=(
            "PRESERVES_ENDPOINT_SITE_SUPPORT_JOINT_LABELS_AND_THE_EXACT_SITE_PAIR_"
            "MULTISET_BUT_NOT_OBSERVED_ENDPOINT_TO_STRATUM_MEMBERSHIP"
        ),
        limitations=[
            "LESS_CONDITIONED_THAN_PRIMARY_ENDPOINT_STRATUM_MEMBERSHIP",
            "KHANIA_ENDPOINT_REASSIGNMENT_CHANGES_THE_INFORMATIVE_POOL",
            "MUST_NOT_OVERRIDE_CONTROLLING_DIAGNOSTIC",
        ],
        distribution=distributions[SITE_MULTISET_ID],
    )
    legacy = test_result(
        test_id=LEGACY_ID,
        test_class="HISTORICAL_REFERENCE_ONLY_NOT_RECALIBRATED_NULL",
        name=(
            "Frozen R657 global matching reference with an independently "
            "R685-recomputed joint view"
        ),
        exchangeability_unit="ALL_FOURTEEN_DISTINGUISHABLE_OCCURRENCE_ENDPOINTS",
        conditioning=[
            "SUPPORT_LABEL_MULTISET_ONLY",
            "NO_SITE_OR_SITE_PAIR_STRUCTURE_CONDITIONED",
        ],
        site_support_dependence_policy=(
            "DOES_NOT_PRESERVE_SITE_OR_SITE_SUPPORT_DEPENDENCE_IN_THE_PAIRING_NULL"
        ),
        limitations=[
            "HISTORICAL_ARITHMETIC_ONLY",
            "NOT_A_FIFTH_RECALIBRATED_NULL",
            "LEGACY_INFERENTIAL_INTERPRETATION_SUPERSEDED_BY_R685",
        ],
        distribution=distributions[LEGACY_ID],
    )
    legacy["channel_provenance"] = {
        "exact_support": "R657_REPORTED_AND_R685_INDEPENDENTLY_REPRODUCED",
        "broad_support": "R657_REPORTED_AND_R685_INDEPENDENTLY_REPRODUCED",
        "joint": (
            "R685_RECOMPUTED_FROM_FROZEN_R657_ENDPOINTS_NOT_REPORTED_BY_R657"
        ),
    }

    exact_marginal = Counter()
    broad_marginal = Counter()
    for item in legacy["distribution"]:
        exact_marginal[item["exact_support_matched_pairs"]] += item["configurations"]
        broad_marginal[item["broad_support_matched_pairs"]] += item["configurations"]
    expected_exact = Counter({
        int(score): count for score, count in r657["exact_support_test"]["distribution"].items()
    })
    expected_broad = Counter({
        int(score): count for score, count in r657["broad_support_test"]["distribution"].items()
    })
    if exact_marginal != expected_exact or broad_marginal != expected_broad:
        raise AssertionError("R685 global enumeration does not reproduce R657 marginals")
    for name, source in (
        ("exact_support", r657["exact_support_test"]),
        ("broad_support", r657["broad_support_test"]),
    ):
        tail = legacy["tails"][name]
        if (
            tail["tail_configurations"] != source["tail_pairings"]
            or tail["total_configurations"] != source["total_pairings"]
            or abs(tail["p_greater_equal"] - source["exact_p_greater_equal"]) > 1e-15
            or tail["exact_fraction"] != "1/3003"
        ):
            raise AssertionError(f"R657 historical {name} tail changed")

    recalibrated_tests = [primary, coarsened, four_same, site_multiset]
    all_reported_tests = recalibrated_tests + [legacy]
    expected_tails = {
        PRIMARY_ID: (3, 15, "1/5"),
        COARSENED_ID: (9, 1575, "1/175"),
        FOUR_SAME_ID: (15, 1575, "1/105"),
        SITE_MULTISET_ID: (15, 105, "1/7"),
        LEGACY_ID: (45, 135135, "1/3003"),
    }
    for test in all_reported_tests:
        expected_tail, expected_total, expected_fraction = expected_tails[test["test_id"]]
        for channel in ("exact_support", "broad_support", "joint"):
            tail = test["tails"][channel]
            if (
                tail["tail_configurations"] != expected_tail
                or tail["total_configurations"] != expected_total
                or tail["exact_fraction"] != expected_fraction
            ):
                raise AssertionError(f"R685 tail changed: {test['test_id']} {channel}")

    null_rows = null_tsv_rows(all_reported_tests)
    if any(
        test["confirmatory_inference_allowed"]
        or test["minimum_p_selection_allowed"]
        or test["p_value_combination_allowed"]
        for test in all_reported_tests
    ):
        raise AssertionError("R685 inference firewall failed")

    report = {
        "round": ROUND,
        "status": STATUS,
        "output_contract": "STANDALONE_RECALIBRATION_NO_SEMANTIC_FRAME_OVERLAY",
        "question": (
            "Does R657's frozen support concordance remain unusual after exact "
            "site-pair dependence is conditioned without promoting a post-discovery claim?"
        ),
        "manifest": {
            "exact_input_pins": manifest,
            "generator": "analysis/r685_site_conditioned_support_recalibration.py",
            "runtime_contract": "PYTHON_STDLIB_ONLY_DETERMINISTIC_EXHAUSTIVE_ENUMERATION",
            "surface_normalization_policy": SURFACE_NORMALIZATION_POLICY,
        },
        "source_rebuild": {
            "endpoint_authority": "R684_CHECKED_OCCURRENCE_LEDGER",
            "r684_reference_rows": 93,
            "r684_selected_r657_reference_rows": 14,
            "r655_occurrence_rows_independently_rejoined": 14,
            "baseline_record_global_word_locators_independently_rejoined": 14,
            "r656_unordered_type_aggregates_reproduced": True,
            "r657_unordered_type_aggregates_reproduced": True,
            "r657_generator_rebuilt_checked_json_object": True,
            "r657_semicolon_fields_positionally_zipped": False,
            "r657_source_function_and_class_labels_inspected_for_parity_only": True,
            "r657_source_function_and_class_labels_imported": 0,
            "r684_audit_status": r684_audit["status"],
            "all_selected_endpoints_baseline_findspot_provenance": True,
            "all_selected_endpoints_face_collapsed_artifact_distinct": True,
            "source_or_corpus_writes": 0,
        },
        "population": population,
        "observed": {
            "exact_support_matched_pairs": 6,
            "broad_support_matched_pairs": 7,
            "same_site_pairs": 4,
            "cross_site_pairs": 3,
            "selection_status": "POST_DISCOVERY_R656_FREQUENCY_TWO_INDEPENDENT_TYPES",
            "confirmatory_inference_allowed": False,
            "support_statistic_contract": {
                "exact_support": (
                    "BYTE_SEMANTIC_EQUALITY_OF_FROZEN_SOURCE_STRINGS_WITH_NO_"
                    "CASE_FOLDING_OR_SITE_GROUP_ALIASING"
                ),
                "exact_support_labels": [
                    "Clay vessel", "Inked inscription", "Nodule", "Roundel",
                    "Stone vessel",
                ],
                "broad_support": "FROZEN_R657_BROAD_SUPPORT_CLASSIFIER",
                "broad_support_only_merge_in_selected_sample": (
                    "Clay vessel AND Stone vessel TO VESSEL"
                ),
            },
        },
        "pair_inventory": pairs,
        "controlling_recalibration_diagnostic": primary,
        "named_sensitivities": {
            "coarsened_same_cross_pools": coarsened,
            "exactly_four_same_site_edges": four_same,
            "exact_site_pair_multiset": site_multiset,
        },
        "sensitivity_ensemble_overlap_audit": overlap_audit,
        "historical_r657_reference": {
            "test": legacy,
            "r657_source_reported_tests": {
                "exact_support_test": r657["exact_support_test"],
                "broad_support_test": r657["broad_support_test"],
            },
            "r685_recomputed_joint_view": {
                "provenance": (
                    "R685_RECOMPUTED_FROM_FROZEN_R657_ENDPOINTS_NOT_REPORTED_BY_R657"
                ),
                "distribution": legacy["distribution"],
                "tail": legacy["tails"]["joint"],
            },
            "legacy_exact_tail_pairings": 45,
            "legacy_broad_tail_pairings": 45,
            "legacy_total_pairings": 135135,
            "legacy_exact_fraction": "1/3003",
            "arithmetic_preserved": True,
            "frozen_r657_files_modified": False,
            "inferential_interpretation_superseded": True,
            "not_a_recalibrated_null": True,
        },
        "conditioning_interpretation": {
            "controlling_exact_site_pair_stratum_fraction": "1/5",
            "controlling_exact_site_pair_stratum_p": 0.2,
            "all_four_recalibrations_same_sample_post_discovery_sensitivities": True,
            "independent_confirmation_tests": 0,
            "controlling_diagnostic_classification": (
                "MAXIMALLY_CONDITIONED_POST_DISCOVERY_CONSERVATIVE_"
                "CONDITIONAL_DIAGNOSTIC_NOT_CONFIRMATORY"
            ),
            "controlling_model_prespecified": False,
            "conditions_observed_label_to_site_topology_assignment": True,
            "singleton_strata": 4,
            "successes_forced_before_permutation": {
                "exact_support_matched_pairs": 3,
                "broad_support_matched_pairs": 4,
            },
            "site_conditioned_association_detected": False,
            "only_informative_primary_stratum": ["Khania", "Khania"],
            "informative_primary_stratum_support_endpoints": {
                "Nodule": 2, "Roundel": 4,
            },
            "p_values_selected_by_minimum": False,
            "p_values_combined": False,
            "sensitivity_results_override_controlling_diagnostic": False,
            "failure_to_reject_interpreted_as_no_effect": False,
            "cleaner_aggregate_topology_comparator": SITE_MULTISET_ID,
            "interpretation": (
                "The frozen concordance is descriptive, but support conditioning "
                "beyond the observed type-assigned exact-site-pair strata is not detected."
            ),
        },
        "p38_future_replication": {
            "source_prediction": p38,
            "evaluated_in_r685": False,
            "new_occurrences_adjudicated_in_r685": 0,
            "modified_by_r685": False,
            "inferential_promotion_in_r685_allowed": False,
        },
        "outputs": {
            "report": relative(REPORT_PATH),
            "pair_inventory": relative(PAIR_PATH),
            "null_distributions": relative(NULL_PATH),
            "results": relative(RESULTS_PATH),
        },
        "firewall": {
            "standalone_report_only": True,
            "semantic_frame_overlay_fields_added": 0,
            "canonical_translation_writes": 0,
            "source_writes": 0,
            "semantic_mutations": 0,
            "readings_promoted": 0,
            "roles_promoted": 0,
            "functions_promoted": 0,
            "sign_values_promoted": 0,
            "glosses_promoted": 0,
            "translations_changed": 0,
            "language_affiliations_promoted": 0,
            "individual_type_promotions": 0,
            "p_values_combined": False,
            "minimum_p_value_selected": False,
        },
        "claim_ceiling": [
            "The frozen seven pairs are descriptively concordant on 6/7 exact supports and 7/7 broad supports.",
            "After controlling by observed type-assigned exact-site-pair stratum, the exact, broad, and joint tails are 3/15 = 1/5; site-conditioned association is not detected.",
            "The controlling diagnostic is maximally conditioned on the observed label-to-site-topology assignment: four singleton strata force three exact and four broad matches before permutation, so it is conservative and not a prespecified exchangeability model.",
            "The smaller named sensitivity tails cannot override the controlling diagnostic and are not confirmatory.",
            "R685 supersedes R657's inferential interpretation, not its frozen files or historical arithmetic.",
            "P38 remains live, unchanged, and unevaluated; no current occurrence scores it.",
            "No label system, function, denotation, role, reading, sign value, gloss, morpheme, translation, or language affiliation is promoted.",
        ],
    }
    assert_safe_outputs(report, inventory, null_rows)
    return report, inventory, null_rows


def results_text(report: dict[str, Any]) -> str:
    population = report["population"]
    observed = report["observed"]
    primary = report["controlling_recalibration_diagnostic"]
    sensitivities = report["named_sensitivities"]
    legacy = report["historical_r657_reference"]["test"]

    def tail_line(label: str, test: dict[str, Any]) -> str:
        exact = test["tails"]["exact_support"]
        broad = test["tails"]["broad_support"]
        joint = test["tails"]["joint"]
        return (
            f"  {label}: exact {exact['tail_configurations']}/{exact['total_configurations']}"
            f"={exact['exact_fraction']} p={exact['p_greater_equal']:.12f}; "
            f"broad {broad['tail_configurations']}/{broad['total_configurations']}"
            f"={broad['exact_fraction']} p={broad['p_greater_equal']:.12f}; "
            f"joint {joint['tail_configurations']}/{joint['total_configurations']}"
            f"={joint['exact_fraction']} p={joint['p_greater_equal']:.12f}."
        )

    return "\n".join([
        "=" * 78,
        "R685 -- SITE-CONDITIONED R657 SUPPORT RECALIBRATION",
        "=" * 78,
        f"STATUS: {report['status']}",
        "",
        "FROZEN POPULATION / SOURCE REBUILD",
        f"  R657 population: {population['selected_types']} types / {population['selected_occurrence_endpoints']} occurrence endpoints.",
        f"  Exact source joins: {population['unique_record_global_word_locators']}; records={population['distinct_records']}; face-collapsed artifacts={population['distinct_face_collapsed_physical_artifacts']}.",
        f"  Surface alignment: raw exact={population['raw_exact_surface_alignments']}; declared subscript-normalized={population['declared_subscript_normalized_alignments']}.",
        f"  Pair site pattern: same={population['same_site_pairs']}; cross={population['cross_site_pairs']}; all endpoints use baseline findspot provenance.",
        "  R684 ledger -> R655/baseline locators -> R656/R657 unordered aggregates: PASS.",
        "",
        "OBSERVED LEGACY ASSOCIATION",
        f"  Exact-support matches: {observed['exact_support_matched_pairs']}/7.",
        f"  Broad-support matches: {observed['broad_support_matched_pairs']}/7.",
        "  Population and recalibration are post-discovery; confirmatory inference is forbidden.",
        "",
        "CONTROLLING RECALIBRATION DIAGNOSTIC",
        "  Each endpoint remains assigned to the unordered site-pair stratum of",
        "  its observed type; endpoints are rematched only within that stratum.",
        "  Null joint distribution (exact,broad): (4,5)=12; (6,7)=3; total=15.",
        tail_line("PRIMARY", primary),
        "  Four singleton strata force 3 exact and 4 broad matches; only the six",
        "  Khania-Khania endpoints permute. This is a maximally conditioned,",
        "  post-discovery conservative diagnostic, not a prespecified exchangeability",
        "  model. Association beyond the observed exact-site-pair strata is not detected.",
        "",
        "NAMED SENSITIVITIES ONLY",
        tail_line("COARSENED SAME/CROSS ENDPOINT POOLS", sensitivities["coarsened_same_cross_pools"]),
        tail_line("EXACTLY FOUR SAME-SITE EDGES", sensitivities["exactly_four_same_site_edges"]),
        tail_line("EXACT SITE-PAIR MULTISET / KH ENDPOINT REASSIGNMENT", sensitivities["exact_site_pair_multiset"]),
        "  These exchangeability units are different. They are not independent",
        "  matching ensembles: their equal n=1,575 universes overlap in only 225",
        "  states (1,350 states are unique to each ensemble). They are not independent",
        "  tests, do not override the controlling diagnostic, and are never selected",
        "  by their minimum p-value or combined.",
        "  The exact-site-pair-multiset sensitivity is the cleaner comparator that",
        "  conditions aggregate site topology without fixing endpoint-to-stratum assignment.",
        "",
        "HISTORICAL R657 REFERENCE",
        tail_line("GLOBAL UNCONDITIONED MATCHING", legacy),
        "  Exact and broad marginals/tails are R657-reported and R685-reproduced;",
        "  the displayed joint distribution/tail is R685-recomputed from the frozen",
        "  endpoints and was not reported by R657.",
        "  The arithmetic is preserved as history. This is not a fifth recalibrated",
        "  null; its inferential interpretation is superseded, not its frozen files.",
        "",
        "P38 / CLAIM CEILING",
        "  P38 remains LIVE_FUTURE_EVIDENCE, unchanged, and unevaluated in R685.",
        "  No label system, function, denotation, role, reading, sign value, gloss,",
        "  morpheme, translation, hypothesis, or language affiliation is promoted.",
        "  Canonical/source writes, semantic mutations, and promotions: 0.",
        "=" * 78,
        "",
    ])


def atomic_write(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp-r685")
    temporary.write_bytes(value)
    temporary.replace(path)


def write_reports(
    report: dict[str, Any], inventory: Sequence[dict[str, str]],
    null_rows: Sequence[dict[str, str]],
) -> None:
    atomic_write(REPORT_PATH, canonical_json_bytes(report))
    atomic_write(PAIR_PATH, tsv_bytes(inventory, PAIR_FIELDS))
    atomic_write(NULL_PATH, tsv_bytes(null_rows, NULL_FIELDS))
    atomic_write(RESULTS_PATH, results_text(report).encode("utf-8"))


def generate(*, reports: bool = False) -> dict[str, Any]:
    input_before = {path: sha256(path) for path in PINNED_SHA256}
    try:
        report, inventory, null_rows = evaluate()
        if reports:
            write_reports(report, inventory, null_rows)
    finally:
        input_after = {path: sha256(path) for path in PINNED_SHA256}
        if input_after != input_before:
            raise AssertionError("raw-byte guard: an exact R685 input changed")
    return {
        "report": report,
        "inventory": inventory,
        "null_rows": null_rows,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reports", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(reports=args.write_reports)
    print(results_text(result["report"]), end="")
    if args.write_reports:
        print(f"wrote report: {relative(REPORT_PATH)}")
        print(f"wrote pair inventory: {relative(PAIR_PATH)}")
        print(f"wrote null distributions: {relative(NULL_PATH)}")
        print(f"wrote results: {relative(RESULTS_PATH)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
