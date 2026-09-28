#!/usr/bin/env python3
"""R679 -- source-family dependence and alignment-apparatus calibration.

This deterministic round audits three limitations left visible by R664--R678:

* the Zolden ``sigla_*`` tables are a derived SigLA/GORILA/lineara compilation,
  not a third independent epigraphic witness;
* R677's 157 slot-review rows mix source variants with catalogue fallbacks,
  AB000 uncertainty-coverage markers, and word-boundary differences; and
* R678's physical-placement label is based on encoded ordinal line indexes and
  called HIGH when only part of a line is comparable.

The physical artefact is the clustering/exchangeability block.  Source layers
are never counted as independent observations.  The one inferential diagnostic
is a 10,000-draw restricted permutation of same-locus adverse overlap within
artefact x current-layer-damage x Zolden-layer-damage x sign-span strata
(seed 679).  It diagnoses dependence among computational layers, not epigraphic
truth.  Two high-support catalogue mappings and the ``-VS`` parser rule remain
computational candidates only.  No source text, transcription, R678 field,
role, gloss, reading, or translation is changed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Sequence


REPO = Path(__file__).resolve().parents[1]
R664 = REPO / "reports/r664/source_critical_alignment.json"
R677_SLOTS = REPO / "reports/r677/structural_slot_alignment.tsv"
R677_LINES = REPO / "reports/r677/structural_line_alignment.tsv"
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
ZOLDEN_SOURCE = REPO / "data/external/zolden/SOURCE.json"
R636_OVERLAY = REPO / "reports/r636/ab21_ab22_correction_overlay.tsv"

OUT_DIR = REPO / "reports/r679"
OUT_JSON = OUT_DIR / "source_family_alignment_calibration.json"
OUT_QUEUE = OUT_DIR / "transcription_review_queue.tsv"
OUT_LINEATION = OUT_DIR / "encoded_lineation_audit.tsv"
OUT_TEXT = REPO / "analysis/r679_source_family_alignment_calibration_results.txt"

PINNED_SHA256 = {
    R664: "7311e5484c6654a0c33e4850308cbaa7646c8dcaafdb65163fa0dded185c63c5",
    R677_SLOTS: "8d370195493c6403c7e1c7c8ee07d218ef5fbda44a22bc2c2714153d2e5b5db4",
    R677_LINES: "a13b27ffb100716b1dcff610918c5eacaed7d188f38ac4862e68eb5d8fc115f5",
    BASELINE: "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
    ZOLDEN_SOURCE: "f1a26ee3bab23774cf79425453b945fa4a6b93a3f21b07171fe161e4e7d582dd",
    R636_OVERLAY: "4eaa63a9247e6e327406b2c2fb35c7c8ae99ab38f362d48161b9a72170bb4ce7",
}

CURRENT_PAIR = "lineara_baseline__sigla_current"
ZOLDEN_PAIR = "lineara_baseline__zolden_derived"
SOURCE_PAIRS = (CURRENT_PAIR, ZOLDEN_PAIR)
DEPENDENCE_OPERATIONS = frozenset({"EXACT", "OVERLAY_RESOLVED", "SIGN_SUBSTITUTION"})
BOUNDARY_OPERATIONS = frozenset({"JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"})
ALIAS_CANDIDATES = {"TXT:PA3": "AB056", "TXT:ZU": "AB079"}
N_PERMUTATIONS = 10_000
PERMUTATION_SEED = 679

QUEUE_FIELDS = [
    "r679_id", "inscription_id", "line_no", "slot_index", "artifact_id",
    "site", "role", "slot_surface", "raw_layer_pattern", "nuisance_class",
    "known_spine_residual_pattern", "alias_candidates", "vs_suffix_candidate",
    "sigla_event_id", "zolden_event_id", "sigla_operation", "zolden_operation",
    "sigla_pair_damage", "zolden_pair_damage", "baseline_signs", "sigla_signs",
    "zolden_signs", "recommended_review_class", "automatic_change",
]
LINEATION_FIELDS = [
    "r679_id", "inscription_id", "line_no", "artifact_id",
    "r678_physical_line_placement", "strict_encoded_ordinal_lineation",
    "evidence_class", "event_count", "source_pair_count", "source_pairs",
    "line_relations", "event_ids", "recommended_action", "automatic_change",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def verify_inputs() -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for path, expected in PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise ValueError(
                f"R679 input mismatch for {path.relative_to(REPO).as_posix()}: "
                f"expected {expected}, got {observed}"
            )
        manifest[path.relative_to(REPO).as_posix()] = {"sha256": observed}
    return manifest


def event_indexes(alignment: dict[str, Any]) -> dict[str, Any]:
    events: dict[str, dict[str, Any]] = {}
    by_token: dict[tuple[str, str, int], dict[str, Any]] = {}
    line_events: dict[tuple[str, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    artifact_by_doc: dict[str, str] = {}
    for document in alignment["documents"]:
        artifact = str(document["artifact_id"])
        for doc in document.get("baseline_ids", []):
            artifact_by_doc[str(doc)] = artifact
        for event in document.get("alignments", []):
            event_id = str(event["event_id"])
            if event_id in events:
                raise ValueError(f"duplicate R664 event: {event_id}")
            events[event_id] = event
            pair = str(event["source_pair"])
            for ref in event.get("baseline_refs", []) or []:
                line_events[(str(ref["doc"]), int(ref["line_no"]))][event_id] = event
            refs = event.get("baseline_refs", []) or []
            if pair in SOURCE_PAIRS and len(refs) == 1:
                ref = refs[0]
                key = (pair, str(ref["doc"]), int(ref["word_index"]))
                if key in by_token:
                    raise ValueError(f"duplicate one-token R664 mapping: {key}")
                by_token[key] = event
    return {
        "events": events,
        "by_token": by_token,
        "line_events": line_events,
        "artifact_by_doc": artifact_by_doc,
    }


def _span_bin(size: int) -> str:
    return "1" if size <= 1 else "2" if size == 2 else "3+"


def dependence_rows(indexes: dict[str, Any]) -> list[dict[str, Any]]:
    by_token = indexes["by_token"]
    token_keys = {
        (doc, word_index)
        for pair, doc, word_index in by_token
        if pair in SOURCE_PAIRS
    }
    rows: list[dict[str, Any]] = []
    for doc, word_index in sorted(token_keys):
        current = by_token.get((CURRENT_PAIR, doc, word_index))
        zolden = by_token.get((ZOLDEN_PAIR, doc, word_index))
        if current is None or zolden is None:
            continue
        if (
            current["operation"] not in DEPENDENCE_OPERATIONS
            or zolden["operation"] not in DEPENDENCE_OPERATIONS
        ):
            continue
        baseline = list(current.get("baseline_signs_effective", []) or [])
        rows.append({
            "artifact_id": str(current["artifact_id"]),
            "doc": doc,
            "word_index": word_index,
            "current_adverse": current["operation"] == "SIGN_SUBSTITUTION",
            "zolden_adverse": zolden["operation"] == "SIGN_SUBSTITUTION",
            "current_damage": bool(current.get("damage")),
            "zolden_damage": bool(zolden.get("damage")),
            "span_bin": _span_bin(len(baseline)),
            "same_source_signs": list(current.get("source_signs", []) or [])
            == list(zolden.get("source_signs", []) or []),
        })
    return rows


def restricted_overlap_permutation(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    strata: dict[tuple[str, bool, bool, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        strata[(
            row["artifact_id"], row["current_damage"], row["zolden_damage"],
            row["span_bin"],
        )].append(row)
    exchangeable = [
        strata[key]
        for key in sorted(strata)
        if any(row["current_adverse"] for row in strata[key])
        and any(not row["current_adverse"] for row in strata[key])
        and any(row["zolden_adverse"] for row in strata[key])
        and any(not row["zolden_adverse"] for row in strata[key])
    ]
    observed = sum(
        row["current_adverse"] and row["zolden_adverse"]
        for items in exchangeable for row in items
    )
    conditional_expectation = sum(
        sum(row["current_adverse"] for row in items)
        * sum(row["zolden_adverse"] for row in items)
        / len(items)
        for items in exchangeable
    )
    rng = random.Random(PERMUTATION_SEED)
    simulated: list[int] = []
    for _ in range(N_PERMUTATIONS):
        overlap = 0
        for items in exchangeable:
            labels = [bool(row["zolden_adverse"]) for row in items]
            rng.shuffle(labels)
            overlap += sum(
                bool(row["current_adverse"]) and label
                for row, label in zip(items, labels)
            )
        simulated.append(overlap)
    exceed = sum(value >= observed for value in simulated)
    return {
        "name": "WITHIN_ARTIFACT_LAYER_SPECIFIC_DAMAGE_SIGN_SPAN_ADVERSE_OVERLAP",
        "exchangeability_block": (
            "R664 physical artefact x current-layer damage x Zolden-layer damage "
            "x sign span"
        ),
        "exchangeable_strata": len(exchangeable),
        "physical_artifacts": len({row["artifact_id"] for items in exchangeable for row in items}),
        "rows": sum(len(items) for items in exchangeable),
        "observed_same_locus_adverse_overlap": observed,
        "conditional_null_expectation": conditional_expectation,
        "null_mean": sum(simulated) / len(simulated),
        "null_min": min(simulated),
        "null_max": max(simulated),
        "p_one_sided_overlap": (1 + exceed) / (N_PERMUTATIONS + 1),
        "simulations": N_PERMUTATIONS,
        "seed": PERMUTATION_SEED,
        "claim_ceiling": (
            "diagnoses dependence among aligned computational layers; does not establish "
            "which transcription is epigraphically correct"
        ),
    }


def source_dependence_summary(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    contingency = Counter(
        (bool(row["current_adverse"]), bool(row["zolden_adverse"])) for row in rows
    )
    artifact_table: Counter[tuple[bool, bool]] = Counter()
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["artifact_id"]].append(row)
    for items in grouped.values():
        artifact_table[(
            any(row["current_adverse"] for row in items),
            any(row["zolden_adverse"] for row in items),
        )] += 1
    both = [row for row in rows if row["current_adverse"] and row["zolden_adverse"]]

    def damage_table(field: str, adverse: str) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for damaged in (False, True):
            selected = [row for row in rows if bool(row[field]) == damaged]
            bad = sum(bool(row[adverse]) for row in selected)
            out["damaged" if damaged else "undamaged"] = {
                "rows": len(selected), "substitutions": bad,
                "substitution_fraction": bad / len(selected),
            }
        return out

    return {
        "population": {
            "one_to_one_exact_overlay_or_substitution_loci": len(rows),
            "physical_artifacts": len(grouped),
        },
        "token_contingency": {
            "neither_adverse": contingency[(False, False)],
            "sigla_current_only_adverse": contingency[(True, False)],
            "zolden_only_adverse": contingency[(False, True)],
            "both_adverse": contingency[(True, True)],
            "both_adverse_same_source_sign_sequence": sum(row["same_source_signs"] for row in both),
        },
        "artifact_any_adverse_contingency": {
            "neither_adverse": artifact_table[(False, False)],
            "sigla_current_only_adverse": artifact_table[(True, False)],
            "zolden_only_adverse": artifact_table[(False, True)],
            "both_adverse": artifact_table[(True, True)],
        },
        "pair_specific_damage_descriptives": {
            "warning": "Each R664 damage flag pools baseline with that pair's source and is not cross-pair equivalent.",
            "sigla_current_pair": damage_table("current_damage", "current_adverse"),
            "zolden_pair": damage_table("zolden_damage", "zolden_adverse"),
        },
        "restricted_permutation": restricted_overlap_permutation(rows),
    }


def _without_ab000(signs: Sequence[str]) -> list[str]:
    return [sign for sign in signs if sign != "AB000"]


def _aliases(signs: Sequence[str]) -> list[str]:
    return [ALIAS_CANDIDATES.get(sign, sign) for sign in signs]


def _known_spine(signs: Sequence[str]) -> list[str]:
    return _without_ab000(_aliases(signs))


def optimal_counterparts(baseline: Sequence[str], source: Sequence[str], index: int) -> set[str]:
    """All counterparts of one baseline position across optimal edit paths."""
    n, m = len(baseline), len(source)
    forward = [[0] * (m + 1) for _ in range(n + 1)]
    reverse = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        forward[i][0] = i
    for j in range(m + 1):
        forward[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            forward[i][j] = min(
                forward[i - 1][j] + 1,
                forward[i][j - 1] + 1,
                forward[i - 1][j - 1] + (baseline[i - 1] != source[j - 1]),
            )
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n and j == m:
                reverse[i][j] = 0
            elif i == n:
                reverse[i][j] = m - j
            elif j == m:
                reverse[i][j] = n - i
            else:
                reverse[i][j] = min(
                    reverse[i + 1][j] + 1,
                    reverse[i][j + 1] + 1,
                    reverse[i + 1][j + 1] + (baseline[i] != source[j]),
                )
    total = forward[n][m]
    result: set[str] = set()
    for j in range(m + 1):
        if forward[index][j] + 1 + reverse[index + 1][j] == total:
            result.add("<GAP>")
    for j in range(m):
        if (
            forward[index][j]
            + (baseline[index] != source[j])
            + reverse[index + 1][j + 1]
            == total
        ):
            result.add(source[j])
    return result


def raw_layer_pattern(
    baseline: Sequence[str], current: Sequence[str], zolden: Sequence[str],
    current_operation: str, zolden_operation: str,
) -> str:
    if current_operation in BOUNDARY_OPERATIONS or zolden_operation in BOUNDARY_OPERATIONS:
        return "WORD_BOUNDARY_DIFFERENCE"
    b, c, z = tuple(baseline), tuple(current), tuple(zolden)
    if c == z and c != b:
        return "SIGLA_AND_ZOLDEN_VS_BASELINE"
    if b == z and b != c:
        return "BASELINE_AND_ZOLDEN_VS_SIGLA_CURRENT"
    if len({b, c, z}) == 3:
        return "THREE_WAY"
    raise ValueError(f"unclassified R677 review pattern: {b}, {c}, {z}")


def nuisance_class(
    baseline: Sequence[str], current: Sequence[str], zolden: Sequence[str], raw_pattern: str,
) -> tuple[str, str]:
    if raw_pattern == "WORD_BOUNDARY_DIFFERENCE":
        return "NOT_APPLICABLE_BOUNDARY", "WORD_BOUNDARY_DIFFERENCE"
    if _aliases(baseline) == _aliases(current) == _aliases(zolden):
        return "ALIAS_ONLY", "CONVERGENT_KNOWN_SPINE"
    if _without_ab000(baseline) == _without_ab000(current) == _without_ab000(zolden):
        return "UNCERTAINTY_COVERAGE_ONLY", "CONVERGENT_KNOWN_SPINE"
    if _known_spine(baseline) == _known_spine(current) == _known_spine(zolden):
        return "ALIAS_AND_UNCERTAINTY_COVERAGE", "CONVERGENT_KNOWN_SPINE"
    b, c, z = tuple(_known_spine(baseline)), tuple(_known_spine(current)), tuple(_known_spine(zolden))
    if c == z and c != b:
        return "RESIDUAL", "SOURCE_LAYER_CONSENSUS_VS_BASELINE"
    if len({b, c, z}) == 3:
        return "RESIDUAL", "THREE_WAY"
    raise ValueError(f"unclassified known-sign-spine residual: {b}, {c}, {z}")


def queue_audit(
    slot_rows: Sequence[dict[str, str]], events: dict[str, dict[str, Any]],
    baseline_records: dict[str, Any], vs_corpus_cardinality_pass: bool,
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    reviews = [row for row in slot_rows if row["r677_action"] == "REVIEW_TRANSCRIPTION"]
    output: list[dict[str, str]] = []
    alias_observations: dict[str, list[dict[str, Any]]] = defaultdict(list)

    # A parser candidate must follow from the apparatus pattern, not from named
    # records.  Require an exact deletion of one TXT:VS, source-layer agreement,
    # undamaged SAME_INDEX events, the corpus-wide glyph-cardinality control,
    # and recurrence of the same sign pattern on at least two physical artefacts.
    vs_preliminary: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {}
    vs_pattern_artifacts: dict[
        tuple[tuple[str, ...], tuple[str, ...]], set[str]
    ] = defaultdict(set)
    for row in reviews:
        current_event = events[row["sigla_event_id"]]
        zolden_event = events[row["zolden_event_id"]]
        baseline = list(current_event.get("baseline_signs_effective", []) or [])
        current = list(current_event.get("source_signs", []) or [])
        zolden = list(zolden_event.get("source_signs", []) or [])
        without_vs = [sign for sign in baseline if sign != "TXT:VS"]
        qualifies = (
            vs_corpus_cardinality_pass
            and "-VS" in str(current_event.get("baseline_surface", ""))
            and baseline.count("TXT:VS") == 1
            and without_vs == current == zolden
            and current_event.get("operation") == "SIGN_SUBSTITUTION"
            and zolden_event.get("operation") == "SIGN_SUBSTITUTION"
            and current_event.get("line_relation") == "SAME_INDEX"
            and zolden_event.get("line_relation") == "SAME_INDEX"
            and not bool(current_event.get("damage"))
            and not bool(zolden_event.get("damage"))
        )
        if qualifies:
            signature = (tuple(baseline), tuple(current))
            vs_preliminary[row["sigla_event_id"]] = signature
            vs_pattern_artifacts[signature].add(row["artifact_id"])

    for number, row in enumerate(reviews, 1):
        current_event = events[row["sigla_event_id"]]
        zolden_event = events[row["zolden_event_id"]]
        baseline = list(current_event.get("baseline_signs_effective", []) or [])
        current = list(current_event.get("source_signs", []) or [])
        zolden = list(zolden_event.get("source_signs", []) or [])
        pattern = raw_layer_pattern(
            baseline, current, zolden,
            str(current_event["operation"]), str(zolden_event["operation"]),
        )
        nuisance, residual = nuisance_class(baseline, current, zolden, pattern)
        aliases: list[str] = []
        for raw, target in ALIAS_CANDIDATES.items():
            if raw not in baseline:
                continue
            raw_index = baseline.index(raw)
            current_counterparts = optimal_counterparts(baseline, current, raw_index)
            zolden_counterparts = optimal_counterparts(baseline, zolden, raw_index)
            status = (
                "PASS" if current_counterparts == {target} and zolden_counterparts == {target}
                else "FAIL" if (
                    len(current_counterparts) == 1 and len(zolden_counterparts) == 1
                    and "<GAP>" not in current_counterparts | zolden_counterparts
                ) else "ABSTAIN_AMBIGUOUS_OR_DELETED"
            )
            both_contain_target = target in _without_ab000(current) and target in _without_ab000(zolden)
            alias_observations[raw].append({
                "row": row, "artifact_id": row["artifact_id"],
                "site": str(baseline_records[row["inscription_id"]].get("site", "")),
                "status": status, "both_contain_target": both_contain_target,
            })
            if both_contain_target:
                aliases.append(f"{raw}->{target}")

        vs_signature = vs_preliminary.get(row["sigla_event_id"])
        vs_candidate = (
            "VS_SUFFIX_NOT_SEPARATE_SIGN_CANDIDATE"
            if vs_signature is not None
            and len(vs_pattern_artifacts[vs_signature]) >= 2
            else ""
        )
        if vs_candidate:
            recommendation = "REVIEW_APPARATUS_PARSER_SUFFIX_CANDIDATE"
        elif pattern == "WORD_BOUNDARY_DIFFERENCE":
            recommendation = "REVIEW_WORD_BOUNDARY_ONLY"
        elif nuisance in {"ALIAS_ONLY", "ALIAS_AND_UNCERTAINTY_COVERAGE"}:
            recommendation = "REVIEW_ENCODING_ALIAS_CANDIDATE"
        elif nuisance == "UNCERTAINTY_COVERAGE_ONLY":
            recommendation = "REVIEW_UNCERTAINTY_COVERAGE_MARKER_ONLY"
        elif residual == "SOURCE_LAYER_CONSENSUS_VS_BASELINE":
            recommendation = "REVIEW_SOURCE_FAMILY_CONSENSUS_VS_BASELINE"
        else:
            recommendation = "REVIEW_THREE_WAY_SOURCE_DIVERGENCE"
        output.append({
            "r679_id": f"R679-Q{number:06d}",
            "inscription_id": row["inscription_id"], "line_no": row["line_no"],
            "slot_index": row["slot_index"], "artifact_id": row["artifact_id"],
            "site": str(baseline_records[row["inscription_id"]].get("site", "")),
            "role": row["role"], "slot_surface": row["slot_surface"],
            "raw_layer_pattern": pattern, "nuisance_class": nuisance,
            "known_spine_residual_pattern": residual,
            "alias_candidates": "|".join(sorted(aliases)),
            "vs_suffix_candidate": vs_candidate,
            "sigla_event_id": row["sigla_event_id"], "zolden_event_id": row["zolden_event_id"],
            "sigla_operation": str(current_event["operation"]),
            "zolden_operation": str(zolden_event["operation"]),
            "sigla_pair_damage": str(bool(current_event.get("damage"))).lower(),
            "zolden_pair_damage": str(bool(zolden_event.get("damage"))).lower(),
            "baseline_signs": ";".join(baseline), "sigla_signs": ";".join(current),
            "zolden_signs": ";".join(zolden),
            "recommended_review_class": recommendation, "automatic_change": "false",
        })

    aliases_summary: dict[str, Any] = {}
    for raw, target in ALIAS_CANDIDATES.items():
        observations = alias_observations[raw]
        determinate = [item for item in observations if item["status"] != "ABSTAIN_AMBIGUOUS_OR_DELETED"]
        passed = [item for item in determinate if item["status"] == "PASS"]
        failed = [item for item in determinate if item["status"] == "FAIL"]
        artifacts = sorted({item["artifact_id"] for item in passed})
        sites = sorted({item["site"] for item in passed if item["site"]})
        minimum_other_support = max(0, len(artifacts) - 1)
        gate = (
            not failed and bool(passed) and minimum_other_support >= 10 and len(sites) >= 3
        )
        aliases_summary[f"{raw}->{target}"] = {
            "status": "COMPUTATIONAL_ENCODING_ALIAS_CANDIDATE_NOT_ADOPTED",
            "method": (
                "exploratory artifact-support sensitivity for an explicitly supplied "
                "mapping; no mapping induction is performed"
            ),
            "queue_rows_examined": len(observations),
            "supported_rows": len(passed),
            "contradictory_rows": len(failed),
            "alignment_abstentions": len(observations) - len(determinate),
            "supporting_physical_artifacts": len(artifacts),
            "supporting_sites": len(sites),
            "supporting_site_names": sites,
            "minimum_other_supporting_artifacts": minimum_other_support,
            "gate": {
                "no_determinate_contradictions": not failed and bool(passed),
                "minimum_other_supporting_artifacts_at_least_10": minimum_other_support >= 10,
                "supporting_sites_at_least_3": len(sites) >= 3,
                "support_sensitivity_gate_pass": gate,
            },
            "claim_ceiling": (
                "candidate normalization for apparatus alignment only; exploratory "
                "support is not sign-value evidence or independent validation"
            ),
        }

    raw_counts = Counter(row["raw_layer_pattern"] for row in output)
    nuisance_counts = Counter(row["nuisance_class"] for row in output)
    residual_counts = Counter(
        row["known_spine_residual_pattern"]
        for row in output if row["nuisance_class"] == "RESIDUAL"
    )
    summary = {
        "r677_slot_review_rows": len(output),
        "raw_layer_patterns": dict(sorted(raw_counts.items())),
        "known_spine_nuisance_classes": dict(sorted(nuisance_counts.items())),
        "known_sign_spine_convergence_rows": sum(
            nuisance_counts[value] for value in (
                "ALIAS_ONLY", "UNCERTAINTY_COVERAGE_ONLY",
                "ALIAS_AND_UNCERTAINTY_COVERAGE",
            )
        ),
        "residual_known_spine_patterns": dict(sorted(residual_counts.items())),
        "alias_candidates": aliases_summary,
        "vs_queue_rows": sum(bool(row["vs_suffix_candidate"]) for row in output),
        "vs_queue_artifacts": sorted({
            row["artifact_id"] for row in output if row["vs_suffix_candidate"]
        }),
        "automatic_changes": 0,
    }
    return output, summary


def vs_suffix_audit(baseline: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for record_id, record in baseline.items():
        raw_words = list(record.get("words", []) or [])
        for raw_index, token in enumerate(record.get("transliteratedWords", []) or []):
            if token == "\n" or "-VS" not in str(token):
                continue
            glyph = str(raw_words[raw_index]) if raw_index < len(raw_words) else ""
            catalogue_signs = [part for part in str(token).split("-") if part and part != "VS"]
            glyph_count = sum(
                not character.isspace() and character != "\U0001076b" for character in glyph
            )
            rows.append({
                "record_id": record_id, "token": str(token), "glyph": glyph,
                "catalogue_sign_count_excluding_vs": len(catalogue_signs),
                "glyph_count_excluding_damage_marker": glyph_count,
                "pass": len(catalogue_signs) == glyph_count,
            })
    return {
        "rule": "VS is tested as a catalogue suffix, not a hyphen-separated sign",
        "tokens": len(rows), "pass": sum(row["pass"] for row in rows),
        "fail": sum(not row["pass"] for row in rows),
        "all_tokens_cardinality_exact": bool(rows) and all(row["pass"] for row in rows),
        "candidate_status": "APPARATUS_PARSER_RULE_CANDIDATE_NOT_BASELINE_MUTATION",
    }


def lineation_audit(
    line_rows: Sequence[dict[str, str]], line_events: dict[tuple[str, int], dict[str, dict[str, Any]]],
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    output: list[dict[str, str]] = []
    for number, row in enumerate(line_rows, 1):
        key = (row["inscription_id"], int(row["line_no"]))
        events = list(line_events.get(key, {}).values())
        relations = {str(event.get("line_relation") or "UNAVAILABLE") for event in events}
        pairs = {str(event["source_pair"]) for event in events}
        old = (
            "MEDIUM" if "LINEATION_DIFFERENCE" in relations
            else "HIGH" if "SAME_INDEX" in relations else "NONE"
        )
        if relations == {"SAME_INDEX"} and pairs == set(SOURCE_PAIRS):
            strict, evidence = "HIGH", "ALL_EVENTS_SAME_ORDINAL_INDEX_BOTH_LAYERS"
        elif "LINEATION_DIFFERENCE" in relations:
            strict, evidence = "MEDIUM", "ENCODED_ORDINAL_LINEATION_CONFLICT"
        elif "SAME_INDEX" in relations:
            strict, evidence = "MEDIUM", "PARTIAL_OR_SINGLE_LAYER_SAME_ORDINAL_INDEX"
        else:
            strict, evidence = "NONE", "NO_INFORMATIVE_ENCODED_ORDINAL_COMPARISON"
        action = (
            "RECOMMEND_HIGH_TO_MEDIUM_FOR_FUTURE_INTERFACE"
            if old == "HIGH" and strict == "MEDIUM"
            else "RENAME_CONSTRUCT_ONLY_NO_LEVEL_CHANGE"
        )
        output.append({
            "r679_id": f"R679-L{number:06d}", "inscription_id": row["inscription_id"],
            "line_no": row["line_no"], "artifact_id": row["artifact_id"],
            "r678_physical_line_placement": old,
            "strict_encoded_ordinal_lineation": strict, "evidence_class": evidence,
            "event_count": str(len(events)), "source_pair_count": str(len(pairs)),
            "source_pairs": "|".join(sorted(pairs)),
            "line_relations": "|".join(sorted(relations)),
            "event_ids": "|".join(sorted(event["event_id"] for event in events)),
            "recommended_action": action, "automatic_change": "false",
        })
    old_counts = Counter(row["r678_physical_line_placement"] for row in output)
    strict_counts = Counter(row["strict_encoded_ordinal_lineation"] for row in output)
    evidence_counts = Counter(row["evidence_class"] for row in output)
    return output, {
        "construct": "encoded ordinal lineation agreement, not direct physical placement",
        "lines": len(output), "r678_recomputed_counts": dict(sorted(old_counts.items())),
        "strict_counts": dict(sorted(strict_counts.items())),
        "evidence_classes": dict(sorted(evidence_counts.items())),
        "recommended_high_to_medium": sum(
            row["recommended_action"] == "RECOMMEND_HIGH_TO_MEDIUM_FOR_FUTURE_INTERFACE"
            for row in output
        ),
        "automatic_changes": 0,
    }


def controls(
    events: dict[str, dict[str, Any]], overlay_rows: Sequence[dict[str, str]],
) -> dict[str, Any]:
    overlay_expected = {row["correction_id"] for row in overlay_rows}
    overlay_seen = {
        overlay for event in events.values() for overlay in event.get("overlay_ids", []) or []
    }
    ht9a = sorted(
        event["event_id"] for event in events.values()
        if event["artifact_id"] == "HT9" and event["operation"] in BOUNDARY_OPERATIONS
    )
    return {
        "r636_overlay_rows": len(overlay_rows),
        "r636_overlay_ids_traceable": len(overlay_expected & overlay_seen),
        "r636_overlay_ids_missing": sorted(overlay_expected - overlay_seen),
        "ht9a_boundary_event_ids": ht9a,
        "pass": overlay_expected == overlay_seen and bool(ht9a),
    }


def evaluate() -> tuple[dict[str, Any], list[dict[str, str]], list[dict[str, str]]]:
    manifest = verify_inputs()
    alignment = json.loads(R664.read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    zolden_source = json.loads(ZOLDEN_SOURCE.read_text(encoding="utf-8"))
    slot_rows, line_rows = load_tsv(R677_SLOTS), load_tsv(R677_LINES)
    overlay_rows = load_tsv(R636_OVERLAY)
    indexes = event_indexes(alignment)
    dependence = source_dependence_summary(dependence_rows(indexes))
    vs = vs_suffix_audit(baseline)
    queue_rows, queue = queue_audit(
        slot_rows, indexes["events"], baseline, vs["all_tokens_cardinality_exact"]
    )
    encoded_rows, encoded = lineation_audit(line_rows, indexes["line_events"])
    control = controls(indexes["events"], overlay_rows)
    upstreams = [str(value) for value in zolden_source.get("upstream_sources", [])]
    if not any(value.startswith("SigLA") for value in upstreams):
        raise ValueError("Zolden provenance no longer declares SigLA upstream")

    report = {
        "round": "r679", "schema_version": "r679-2",
        "status": "SOURCE_FAMILY_AND_ALIGNMENT_APPARATUS_AUDIT_NOT_DECIPHERMENT",
        "audit_design": {
            "design_status": "EXPLORATORY_OUTCOME_INSPECTED_NOT_PREREGISTERED",
            "question": "Which R664/R677 agreements are dependent-layer agreement, encoding nuisance, residual source conflict, or ordinal-lineation evidence?",
            "independence_unit": "R664 physical artefact; source layers are not independent units",
            "primary_dependence_population": "one-to-one baseline token loci exact/overlay/substitution-comparable in both baseline-source pairs",
            "null": "shuffle Zolden adverse labels within physical-artefact x current-layer-damage x Zolden-layer-damage x sign-span strata",
            "simulations": N_PERMUTATIONS, "seed": PERMUTATION_SEED,
            "positive_controls": "18 named r636 overlays remain traceable; HT9a remains a boundary event; all -VS glyph-cardinality checks must pass",
            "alias_support_sensitivity": "specified mapping has zero determinate contradictions, >=10 other supporting artefacts, and >=3 supporting sites; target is not learned and remains a candidate only",
            "promotion_rule": "none; no automatic source, transcription, semantic, or R678 change",
        },
        "inputs": manifest,
        "source_ancestry": {
            "zolden_repository": zolden_source.get("repository"),
            "zolden_commit": zolden_source.get("commit"),
            "upstream_sources": upstreams,
            "classification": "DERIVED_COMPILATION_NOT_INDEPENDENT_EPIGRAPHIC_WITNESS",
            "aligned_layers": 3,
            "independent_epigraphic_witnesses_directly_inspected": 0,
        },
        "source_layer_dependence": dependence,
        "r677_queue_reclassification": queue,
        "vs_suffix_parser_audit": vs,
        "strict_encoded_ordinal_lineation": encoded,
        "mechanical_controls": control,
        "outputs": {
            "queue": OUT_QUEUE.relative_to(REPO).as_posix(),
            "lineation": OUT_LINEATION.relative_to(REPO).as_posix(),
        },
        "verdict": "DEPENDENT_SOURCE_LAYERS_AND_ALIGNMENT_NUISANCE_REQUIRE_EXPLICIT_SEPARATION",
        "promotion": False, "promotions": [],
        "invariants": {
            "r678_writes": 0, "source_writes": 0, "automatic_changes": 0,
            "queue_rows_retained": len(queue_rows) == 157,
            "line_rows_retained": len(encoded_rows) == 3913,
        },
    }
    expected = {
        "source": {"neither_adverse": 921, "sigla_current_only_adverse": 85,
                   "zolden_only_adverse": 0, "both_adverse": 132,
                   "both_adverse_same_source_sign_sequence": 114},
        "lineation": {"HIGH": 192, "MEDIUM": 980, "NONE": 2741},
        "nuisance": {"UNCERTAINTY_COVERAGE_ONLY": 54,
                     "ALIAS_AND_UNCERTAINTY_COVERAGE": 3,
                     "ALIAS_ONLY": 45, "NOT_APPLICABLE_BOUNDARY": 7, "RESIDUAL": 48},
    }
    if dependence["token_contingency"] != expected["source"]:
        raise AssertionError("R679 source-dependence population changed")
    if encoded["strict_counts"] != expected["lineation"]:
        raise AssertionError("R679 strict lineation population changed")
    if queue["known_spine_nuisance_classes"] != expected["nuisance"]:
        raise AssertionError("R679 queue nuisance classification changed")
    if vs["tokens"] != 34 or vs["fail"] != 0:
        raise AssertionError("R679 -VS glyph-cardinality control failed")
    if not control["pass"]:
        raise AssertionError("R679 mechanical alignment controls failed")
    return report, queue_rows, encoded_rows


def tsv_text(rows: Sequence[dict[str, str]], fields: Sequence[str]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(fields), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def results_text(report: dict[str, Any]) -> str:
    source = report["source_layer_dependence"]
    tokens = source["token_contingency"]
    null = source["restricted_permutation"]
    queue = report["r677_queue_reclassification"]
    lineation = report["strict_encoded_ordinal_lineation"]
    return "\n".join([
        "R679 — SOURCE-FAMILY AND ALIGNMENT-APPARATUS CALIBRATION", "",
        "COMPUTATIONAL-LAYER DEPENDENCE DIAGNOSTIC (one-to-one common loci)",
        f"  loci / artefacts: {source['population']['one_to_one_exact_overlay_or_substitution_loci']} / {source['population']['physical_artifacts']}",
        f"  neither / current-only / Zolden-only / both adverse: {tokens['neither_adverse']} / {tokens['sigla_current_only_adverse']} / {tokens['zolden_only_adverse']} / {tokens['both_adverse']}",
        f"  both adverse with identical source signs: {tokens['both_adverse_same_source_sign_sequence']}/{tokens['both_adverse']}",
        f"  restricted overlap null: observed={null['observed_same_locus_adverse_overlap']}; mean={null['null_mean']:.4f}; max={null['null_max']}; p={null['p_one_sided_overlap']:.7f}", "",
        "R677 SLOT QUEUE (all 157 rows retained)",
        f"  raw patterns: {queue['raw_layer_patterns']}",
        f"  nuisance classes: {queue['known_spine_nuisance_classes']}",
        f"  known-sign-spine convergence (still REVIEW): {queue['known_sign_spine_convergence_rows']}",
        f"  residual known-spine patterns: {queue['residual_known_spine_patterns']}",
        f"  -VS parser candidates in queue: {queue['vs_queue_rows']}; corpus -VS cardinality={report['vs_suffix_parser_audit']['pass']}/{report['vs_suffix_parser_audit']['tokens']}", "",
        "STRICT ENCODED ORDINAL LINEATION (not physical placement)",
        f"  R678 recomputed: {lineation['r678_recomputed_counts']}",
        f"  strict: {lineation['strict_counts']}",
        f"  HIGH→MEDIUM recommendations for a future interface: {lineation['recommended_high_to_medium']}", "",
        "VERDICT", "  " + report["verdict"],
        "  No automatic transcription, sign identity, role, meaning, R678, or translation change.", "",
    ])


def generate() -> dict[str, Any]:
    report, queue_rows, line_rows = evaluate()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8", newline="\n",
    )
    OUT_QUEUE.write_text(tsv_text(queue_rows, QUEUE_FIELDS), encoding="utf-8", newline="\n")
    OUT_LINEATION.write_text(tsv_text(line_rows, LINEATION_FIELDS), encoding="utf-8", newline="\n")
    OUT_TEXT.write_text(results_text(report), encoding="utf-8", newline="\n")
    return report


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reports", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    report = generate() if args.write_reports else evaluate()[0]
    print(results_text(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
