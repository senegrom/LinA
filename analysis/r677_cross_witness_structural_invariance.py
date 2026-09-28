#!/usr/bin/env python3
"""R677 -- cross-witness robustness of inherited structural renderings.

PREREGISTRATION (frozen before the generated R677 results were inspected)
-----------------------------------------------------------------------------
Question
    Do the transcriptional loci underlying R665 structural slots and R666
    line/scope features remain stable across the frozen lineara.xyz baseline,
    the current local SigLA witness, and the Zolden-derived SigLA witness?

Population and linkage
    Every one of the 3,913 lines in the frozen 1,721-record R653 payload is
    reconstructed with the *frozen implementations* of the R665 slot extractor
    and R666 feature extractor.  A structural slot enters the primary test only
    when its displayed surface has exactly one punctuation-normalized exact
    match among diplomatic tokens on the same physical line.  ``+`` is retained
    by normalization so a ligature/composite cannot be equated with a hyphenated
    sequence.  QUANTITY is excluded because R664 deliberately omitted numerals;
    OPAQUE is an uncertainty label rather than a structural/function reading.
    Ambiguous, semantic-label-only, missing-witness, and surface-only cases are
    enumerated, never imputed.

Independence and leakage control
    The inferential unit is the R664 physical artefact.  Faces and joined
    fragments use R664's already-frozen artefact crosswalk; document and token
    counts are descriptive.  R665/R666 labels are fixed from the baseline-side
    inherited edition without inspecting either witness outcome.  No model is
    trained and no source outcome can create or change a structural label.

Primary statistic and directional prediction
    For every directly linked structural token that has a primary-comparable
    event in both baseline--SigLA and baseline--Zolden alignments, classify the
    tri-witness result as EXACT, BOUNDARY_ONLY, or SUBSTITUTION.  The primary
    statistic is the equal-artefact mean of the within-artefact exact-or-boundary
    fraction.  Direction: higher is better.  A strong source-invariance support
    gate requires >=100 artefacts, a 10,000-resample physical-artefact bootstrap
    95% lower bound >=0.90, and <=0.05 token-level substitution fraction.
    Passing would support transcriptional robustness only, never role meaning.

Null and simulations
    One registered restricted permutation asks whether directly linked
    structural tokens are more source-stable than other tri-comparable lexical
    tokens.  Within physical-artefact x damage x aligned-sign-span strata, the
    structural labels are shuffled while label counts and outcomes are fixed.
    The statistic is the equal-stratum mean role-minus-control stability
    difference.  B=10,000, seed=678; one-sided p=(1+#null>=observed)/(B+1).
    Singleton and unmixed strata are excluded explicitly.  This is the only
    inferential p-value, so no multiple-testing correction is applicable.

Line-level R666 audit
    R666 feature and scope-status lines are scored descriptively only.  A line
    is source-complete only when every R664 lexical event touching that line is
    primary-comparable in both witnesses.  Rules/dividers/numerals excluded by
    R664 may therefore force abstention.  Equal-artefact point estimates are
    reported; no line-level independence or semantic validation is claimed.

Damage, boundaries, uncertainty, and source identity
    R664 damage flags are retained in the restricted null.  Exact split/join is
    BOUNDARY_ONLY, not a sign conflict.  SIGN_SUBSTITUTION is adverse;
    BASELINE_ONLY, SURFACE_EQUIVALENT, or absent evidence forces abstention.
    The unresolved R664 SigLA historical-count/hash mismatch remains a hard
    limit on external snapshot identity.

Claim ceiling / promotion rule
    R677 cannot promote any transcription, role, attachment, gloss, reading,
    language affiliation, or translation.  Source stability is necessary but
    not sufficient for a structural interpretation; source conflict weakens
    its basis but does not by itself falsify every individual role.  All R665
    hypotheses remain disabled and all R666 carry candidates remain candidates.

Software
    Python >=3.10, standard library only; script version r677-v1.
    Physical-artefact bootstrap seed=677; restricted-permutation seed=678.

Outputs
    reports/r677/cross_witness_structural_invariance.json
    reports/r677/structural_slot_alignment.tsv
    reports/r677/structural_line_alignment.tsv
    analysis/r677_cross_witness_structural_invariance_results.txt
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Sequence


REPO = Path(__file__).resolve().parents[1]
R653_PATH = REPO / "data/interpretive/r653_interpretive_records.json"
BASELINE_PATH = REPO / "data/lineara.xyz/LinearAInscriptions.json"
R664_PATH = REPO / "reports/r664/source_critical_alignment.json"
R665_SCRIPT = REPO / "analysis/r665_semantic_frame_edition.py"
R666_SCRIPT = REPO / "analysis/r666_section_scope_model.py"
OUT_DIR = REPO / "reports/r677"
OUT_JSON = OUT_DIR / "cross_witness_structural_invariance.json"
OUT_SLOTS = OUT_DIR / "structural_slot_alignment.tsv"
OUT_LINES = OUT_DIR / "structural_line_alignment.tsv"
OUT_TEXT = REPO / "analysis/r677_cross_witness_structural_invariance_results.txt"

SCRIPT_VERSION = "r677-v1"
SEED = 678
N_PERM = 10_000
N_BOOTSTRAP = 10_000
MIN_ARTIFACTS = 100
MIN_BOOTSTRAP_LOWER = 0.90
MAX_SUBSTITUTION_FRACTION = 0.05

PINNED_SHA256 = {
    "r653": "4059b7a1e7435b60c8a4a3e445e85dd5a90158e3adeebc41525732db64626823",
    "baseline": "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
    "r664": "7311e5484c6654a0c33e4850308cbaa7646c8dcaafdb65163fa0dded185c63c5",
    "r665_script": "a7ff2bde833e7b5952309381c20d4cc265a61986b073f4dd632b040e4c9df3c3",
    "r666_script": "912eaf6d8044537e089ba5f72f76887c5a42ccf43ba143c74bbbe25de303f152",
}

SIGLA_PAIR = "lineara_baseline__sigla_current"
ZOLDEN_PAIR = "lineara_baseline__zolden_derived"
SOURCE_PAIRS = (SIGLA_PAIR, ZOLDEN_PAIR)
EXACT_OPS = frozenset({"EXACT", "OVERLAY_RESOLVED"})
BOUNDARY_OPS = frozenset({"JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"})
SUBSTITUTION_OPS = frozenset({"SIGN_SUBSTITUTION"})
PRIMARY_OPS = EXACT_OPS | BOUNDARY_OPS | SUBSTITUTION_OPS
PRIMARY_EXCLUDED_ROLES = frozenset({"QUANTITY", "OPAQUE"})

SUBSCRIPT_ASCII = str.maketrans(
    {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
     "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
)


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_peer(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load frozen peer module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


R665 = _load_peer("r677_frozen_r665", R665_SCRIPT)
R666 = _load_peer("r677_frozen_r666", R666_SCRIPT)


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def verify_pins(paths: dict[str, Path]) -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for key, path in paths.items():
        expected = PINNED_SHA256[key]
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise ValueError(
                f"R677 frozen input mismatch for {key}: expected {expected}, got {observed}"
            )
        manifest[key] = {
            "path": path.relative_to(REPO).as_posix(),
            "sha256": observed,
        }
    return manifest


def normalize_surface(value: str) -> str:
    """Punctuation-insensitive surface key that preserves composite ``+``."""
    return re.sub(
        r"[^A-Z0-9*+]", "", str(value).translate(SUBSCRIPT_ASCII).upper()
    )


def baseline_line_tokens(record: dict[str, Any]) -> dict[int, list[dict[str, Any]]]:
    lines: dict[int, list[dict[str, Any]]] = defaultdict(list)
    line_no = 1
    for word_index, token in enumerate(record.get("transliteratedWords", []) or []):
        if token == "\n":
            line_no += 1
            continue
        surface = str(token)
        lines[line_no].append(
            {
                "word_index": word_index,
                "surface": surface,
                "surface_key": normalize_surface(surface),
            }
        )
    return dict(lines)


def operation_stratum(operation: str | None) -> str:
    if operation in EXACT_OPS:
        return "EXACT"
    if operation in BOUNDARY_OPS:
        return "BOUNDARY_ONLY"
    if operation in SUBSTITUTION_OPS:
        return "SUBSTITUTION"
    if operation in (None, "BASELINE_ONLY"):
        return "MISSING_WITNESS"
    return "ABSTAIN_NONPRIMARY"


def tri_stratum(left_operation: str | None, right_operation: str | None) -> str:
    left = operation_stratum(left_operation)
    right = operation_stratum(right_operation)
    if left in {"EXACT", "BOUNDARY_ONLY"} and right in {
        "EXACT", "BOUNDARY_ONLY"
    }:
        return "EXACT" if left == right == "EXACT" else "BOUNDARY_ONLY"
    if (
        left in {"EXACT", "BOUNDARY_ONLY", "SUBSTITUTION"}
        and right in {"EXACT", "BOUNDARY_ONLY", "SUBSTITUTION"}
        and "SUBSTITUTION" in {left, right}
    ):
        return "SUBSTITUTION"
    return "ABSTAIN"


def pair_line_stratum(events: Sequence[dict[str, Any]]) -> str:
    """Classify a line only when every aligned lexical event is scoreable."""
    if not events:
        return "NO_ALIGNED_LEXICAL_EVENT"
    operations = {str(event.get("operation")) for event in events}
    if not operations <= PRIMARY_OPS:
        if "BASELINE_ONLY" in operations:
            return "INCOMPLETE_MISSING_WITNESS"
        return "ABSTAIN_NONPRIMARY"
    if operations & SUBSTITUTION_OPS:
        return "SUBSTITUTION"
    if operations & BOUNDARY_OPS:
        return "BOUNDARY_ONLY"
    return "EXACT"


def tri_line_stratum(left: str, right: str) -> str:
    primary = {"EXACT", "BOUNDARY_ONLY", "SUBSTITUTION"}
    if left not in primary or right not in primary:
        return "ABSTAIN"
    if "SUBSTITUTION" in {left, right}:
        return "SUBSTITUTION"
    if "BOUNDARY_ONLY" in {left, right}:
        return "BOUNDARY_ONLY"
    return "EXACT"


def slot_action(link_status: str, tri: str) -> str:
    if link_status != "PRIMARY_DIRECT_SURFACE_LINK":
        return "NO_CHANGE_EXCLUDED"
    if tri == "SUBSTITUTION":
        return "REVIEW_TRANSCRIPTION"
    if tri in {"EXACT", "BOUNDARY_ONLY"}:
        return "NO_CHANGE_STABLE"
    return "ABSTAIN"


def line_action(tri: str) -> str:
    if tri == "SUBSTITUTION":
        return "REVIEW_TRANSCRIPTION"
    if tri in {"EXACT", "BOUNDARY_ONLY"}:
        return "NO_CHANGE_STABLE"
    return "NO_CHANGE_ABSTAIN"


def _percentile(sorted_values: Sequence[float], probability: float) -> float:
    if not sorted_values:
        raise ValueError("percentile requires at least one value")
    index = int((len(sorted_values) - 1) * probability)
    return sorted_values[index]


def object_weighted_metric(
    rows: Sequence[dict[str, Any]], *, bootstrap: bool, seed: int
) -> dict[str, Any]:
    grouped: dict[str, list[int]] = defaultdict(list)
    for row in rows:
        grouped[str(row["artifact_id"])].append(int(row["stable"]))
    values = [sum(items) / len(items) for _, items in sorted(grouped.items())]
    result: dict[str, Any] = {
        "physical_artifacts": len(values),
        "object_weighted_stability": sum(values) / len(values) if values else None,
    }
    if bootstrap and values:
        rng = random.Random(seed)
        n = len(values)
        simulations = [
            sum(values[rng.randrange(n)] for _ in range(n)) / n
            for _ in range(N_BOOTSTRAP)
        ]
        simulations.sort()
        result["cluster_bootstrap_95"] = [
            _percentile(simulations, 0.025),
            _percentile(simulations, 0.975),
        ]
        result["bootstrap_resamples"] = N_BOOTSTRAP
        result["bootstrap_seed"] = seed
    else:
        result["cluster_bootstrap_95"] = None
        result["bootstrap_resamples"] = 0
        result["bootstrap_seed"] = None
    return result


def restricted_permutation(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Shuffle structural labels in artefact x damage x sign-span strata."""
    strata: dict[tuple[str, bool, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        strata[
            (
                str(row["artifact_id"]),
                bool(row["damage"]),
                str(row["sign_span_bin"]),
            )
        ].append(row)

    exchangeable = [
        items
        for _, items in sorted(strata.items())
        if any(bool(item["role_linked"]) for item in items)
        and any(not bool(item["role_linked"]) for item in items)
    ]

    def score(items_by_stratum: Sequence[tuple[list[int], list[int]]]) -> float:
        differences: list[float] = []
        for role_values, control_values in items_by_stratum:
            differences.append(
                sum(role_values) / len(role_values)
                - sum(control_values) / len(control_values)
            )
        return sum(differences) / len(differences)

    observed_values: list[tuple[list[int], list[int]]] = []
    for items in exchangeable:
        observed_values.append(
            (
                [int(item["stable"]) for item in items if item["role_linked"]],
                [int(item["stable"]) for item in items if not item["role_linked"]],
            )
        )
    if not observed_values:
        return {
            "status": "ABSTAIN_NO_EXCHANGEABLE_STRATA",
            "exchangeable_strata": 0,
            "physical_artifacts": 0,
            "rows": 0,
            "observed_role_minus_control": None,
            "null_mean": None,
            "p_one_sided_role_more_stable": 1.0,
            "simulations": N_PERM,
            "seed": SEED,
        }

    observed = score(observed_values)
    rng = random.Random(SEED)
    exceed = 0
    null_sum = 0.0
    for _ in range(N_PERM):
        permuted_values: list[tuple[list[int], list[int]]] = []
        for items in exchangeable:
            outcomes = [int(item["stable"]) for item in items]
            labels = [bool(item["role_linked"]) for item in items]
            rng.shuffle(labels)
            permuted_values.append(
                (
                    [value for value, label in zip(outcomes, labels) if label],
                    [value for value, label in zip(outcomes, labels) if not label],
                )
            )
        null_score = score(permuted_values)
        null_sum += null_score
        if null_score >= observed - 1e-15:
            exceed += 1
    return {
        "status": "SCORED",
        "name": "WITHIN_ARTIFACT_DAMAGE_SIGN_SPAN_LABEL_PERMUTATION",
        "exchangeable_strata": len(exchangeable),
        "physical_artifacts": len(
            {str(item["artifact_id"]) for items in exchangeable for item in items}
        ),
        "rows": sum(len(items) for items in exchangeable),
        "observed_role_minus_control": observed,
        "null_mean": null_sum / N_PERM,
        "p_one_sided_role_more_stable": (1 + exceed) / (N_PERM + 1),
        "simulations": N_PERM,
        "seed": SEED,
        "preserves": [
            "physical artefact",
            "R664 pooled damage flag",
            "R664 aligned sign-span bin (1, 2, 3+)",
            "number of structural labels in each stratum",
            "tri-witness stability outcomes",
        ],
    }


def event_indexes(alignment: dict[str, Any]) -> dict[str, Any]:
    event_by_token: dict[tuple[str, str, int], dict[str, Any]] = {}
    events_by_line: dict[tuple[str, str, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    artifact_by_doc: dict[str, str] = {}
    for document in alignment.get("documents", []):
        artifact_id = str(document["artifact_id"])
        for baseline_id in document.get("baseline_ids", []):
            if baseline_id in artifact_by_doc:
                raise ValueError(f"duplicate R664 baseline document crosswalk: {baseline_id}")
            artifact_by_doc[str(baseline_id)] = artifact_id
        for event in document.get("alignments", []):
            pair = str(event.get("source_pair"))
            if pair not in SOURCE_PAIRS:
                continue
            for ref in event.get("baseline_refs", []):
                key = (pair, str(ref["doc"]), int(ref["word_index"]))
                if key in event_by_token:
                    raise ValueError(f"duplicate R664 baseline token event: {key}")
                event_by_token[key] = event
                line_key = (pair, str(ref["doc"]), int(ref["line_no"]))
                events_by_line[line_key][str(event["event_id"])] = event
    return {
        "event_by_token": event_by_token,
        "events_by_line": {
            key: [items[event_id] for event_id in sorted(items)]
            for key, items in events_by_line.items()
        },
        "artifact_by_doc": artifact_by_doc,
    }


def _event_operation(event: dict[str, Any] | None) -> str | None:
    return str(event["operation"]) if event is not None else None


def _event_sign_span(event: dict[str, Any]) -> int:
    return len(event.get("baseline_signs_effective", []) or [])


def _span_bin(size: int) -> str:
    if size <= 1:
        return "1"
    if size == 2:
        return "2"
    return "3+"


def summarize_rows(rows: Sequence[dict[str, Any]], *, bootstrap: bool = False) -> dict[str, Any]:
    strata = Counter(str(row["tri_stratum"]) for row in rows)
    stable_rows = [row for row in rows if row["tri_stratum"] in {"EXACT", "BOUNDARY_ONLY"}]
    metric_rows = [
        dict(row, stable=int(row["tri_stratum"] in {"EXACT", "BOUNDARY_ONLY"}))
        for row in rows
    ]
    result = {
        "rows": len(rows),
        "documents": len({str(row["inscription_id"]) for row in rows}),
        "physical_artifacts": len({str(row["artifact_id"]) for row in rows}),
        "tri_strata": dict(sorted(strata.items())),
        "exact_or_boundary": len(stable_rows),
        "token_fraction_exact_or_boundary": (
            len(stable_rows) / len(rows) if rows else None
        ),
    }
    result.update(object_weighted_metric(metric_rows, bootstrap=bootstrap, seed=677))
    return result


def build_slot_rows(
    records: Sequence[dict[str, Any]],
    baseline: dict[str, Any],
    indexes: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[tuple[str, int], str]]:
    event_by_token = indexes["event_by_token"]
    artifact_by_doc = indexes["artifact_by_doc"]
    rows: list[dict[str, Any]] = []
    primary_links: dict[tuple[str, int], str] = {}

    for record in records:
        inscription_id = str(record["inscription_id"])
        tokens_by_line = baseline_line_tokens(baseline[inscription_id])
        for raw_line in record.get("lines", []):
            line_no = int(raw_line.get("line_no") or 0)
            normalized, _ = R665._normalize_entity_labels(str(raw_line.get("old", "")))
            slots = R665.extract_slots(normalized)
            diplomatic = tokens_by_line.get(line_no, [])
            for slot_index, slot in enumerate(slots, 1):
                role = str(slot["role"])
                surface = str(slot["surface"])
                surface_key = normalize_surface(surface)
                candidates = [
                    token
                    for token in diplomatic
                    if surface_key and token["surface_key"] == surface_key
                ]
                if role == "QUANTITY":
                    link_status = "EXCLUDED_QUANTITY_R664_OMITS_NUMERALS"
                elif role == "OPAQUE":
                    link_status = "EXCLUDED_OPAQUE_NOT_STRUCTURAL_READING"
                elif not surface_key:
                    link_status = "EXCLUDED_EMPTY_NORMALIZED_SURFACE"
                elif not candidates:
                    link_status = "EXCLUDED_NO_EXACT_DIPLOMATIC_SURFACE"
                elif len(candidates) > 1:
                    link_status = "EXCLUDED_AMBIGUOUS_DIPLOMATIC_SURFACE"
                else:
                    link_status = "PRIMARY_DIRECT_SURFACE_LINK"

                candidate = candidates[0] if len(candidates) == 1 else None
                word_index = int(candidate["word_index"]) if candidate else None
                sigla_event = (
                    event_by_token.get((SIGLA_PAIR, inscription_id, word_index))
                    if word_index is not None else None
                )
                zolden_event = (
                    event_by_token.get((ZOLDEN_PAIR, inscription_id, word_index))
                    if word_index is not None else None
                )
                sigla_operation = _event_operation(sigla_event)
                zolden_operation = _event_operation(zolden_event)
                tri = tri_stratum(sigla_operation, zolden_operation)
                if link_status == "PRIMARY_DIRECT_SURFACE_LINK":
                    key = (inscription_id, int(word_index))
                    if key in primary_links:
                        raise ValueError(f"multiple primary slots map to one token: {key}")
                    primary_links[key] = role

                rows.append(
                    {
                        "artifact_id": artifact_by_doc[inscription_id],
                        "inscription_id": inscription_id,
                        "line_no": line_no,
                        "slot_index": slot_index,
                        "claim_provenance_code": "R653_OLD_R665_SLOT",
                        "role": role,
                        "slot_surface": surface,
                        "diplomatic_candidate_count": len(candidates),
                        "baseline_word_index": "" if word_index is None else word_index,
                        "baseline_surface": candidate["surface"] if candidate else "",
                        "link_status": link_status,
                        "sigla_operation": sigla_operation or "",
                        "zolden_operation": zolden_operation or "",
                        "tri_stratum": tri if link_status == "PRIMARY_DIRECT_SURFACE_LINK" else "NOT_PRIMARY",
                        "sigla_event_id": sigla_event.get("event_id", "") if sigla_event else "",
                        "zolden_event_id": zolden_event.get("event_id", "") if zolden_event else "",
                        "r677_action": slot_action(link_status, tri),
                    }
                )
    return rows, primary_links


def build_line_rows(
    records: Sequence[dict[str, Any]],
    indexes: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[tuple[str, int], str]]:
    events_by_line = indexes["events_by_line"]
    artifact_by_doc = indexes["artifact_by_doc"]
    scope_rows, _ = R666.audit_further_entries(records)
    scope_status = {
        (str(row["inscription_id"]), int(row["line_no"])): str(row["entity_scope_status"])
        for row in scope_rows
    }
    output: list[dict[str, Any]] = []
    for record in records:
        inscription_id = str(record["inscription_id"])
        for raw_line in record.get("lines", []):
            line_no = int(raw_line.get("line_no") or 0)
            normalized, _ = R665._normalize_entity_labels(str(raw_line.get("old", "")))
            roles = sorted({str(slot["role"]) for slot in R665.extract_slots(normalized)})
            feat = R666.line_features(inscription_id, raw_line)
            features: list[str] = []
            if feat.entity_anchors:
                features.append("ENTITY_ANCHOR")
            if feat.commodity_anchors:
                features.append("COMMODITY_ANCHOR")
            if feat.is_rule:
                features.append("RULE")
            if feat.is_total:
                features.append("TOTAL_CLOSE")
            if feat.is_section_header:
                features.append("SECTION_HEADER")
            if feat.is_divider_only:
                features.append("DIVIDER_ONLY")
            if feat.is_uncertain:
                features.append("UNCERTAIN_TEXT")
            key = (inscription_id, line_no)
            if key in scope_status:
                features.append("CROSS_LINE_CARRY_HYPOTHESIS")

            sigla_events = events_by_line.get((SIGLA_PAIR, inscription_id, line_no), [])
            zolden_events = events_by_line.get((ZOLDEN_PAIR, inscription_id, line_no), [])
            sigla = pair_line_stratum(sigla_events)
            zolden = pair_line_stratum(zolden_events)
            tri = tri_line_stratum(sigla, zolden)
            output.append(
                {
                    "artifact_id": artifact_by_doc[inscription_id],
                    "inscription_id": inscription_id,
                    "line_no": line_no,
                    "feature_provenance_code": "R653_R665_R666",
                    "r665_roles": ";".join(roles),
                    "r666_features": ";".join(features),
                    "r666_scope_status": scope_status.get(key, "NOT_A_CARRY_HYPOTHESIS"),
                    "sigla_event_count": len(sigla_events),
                    "sigla_exact": sum(e["operation"] in EXACT_OPS for e in sigla_events),
                    "sigla_boundary": sum(e["operation"] in BOUNDARY_OPS for e in sigla_events),
                    "sigla_substitution": sum(e["operation"] in SUBSTITUTION_OPS for e in sigla_events),
                    "sigla_missing_or_other": sum(e["operation"] not in PRIMARY_OPS for e in sigla_events),
                    "sigla_line_stratum": sigla,
                    "zolden_event_count": len(zolden_events),
                    "zolden_exact": sum(e["operation"] in EXACT_OPS for e in zolden_events),
                    "zolden_boundary": sum(e["operation"] in BOUNDARY_OPS for e in zolden_events),
                    "zolden_substitution": sum(e["operation"] in SUBSTITUTION_OPS for e in zolden_events),
                    "zolden_missing_or_other": sum(e["operation"] not in PRIMARY_OPS for e in zolden_events),
                    "zolden_line_stratum": zolden,
                    "tri_stratum": tri,
                    "r677_action": line_action(tri),
                }
            )
    return output, scope_status


def feature_metrics(rows: Sequence[dict[str, Any]], field: str) -> dict[str, Any]:
    selected = [
        row
        for row in rows
        if field in str(row["r666_features"]).split(";")
    ]
    comparable = [row for row in selected if row["tri_stratum"] != "ABSTAIN"]
    metric_rows = [
        dict(row, stable=int(row["tri_stratum"] in {"EXACT", "BOUNDARY_ONLY"}))
        for row in comparable
    ]
    strata = Counter(str(row["tri_stratum"]) for row in selected)
    result = {
        "lines": len(selected),
        "documents": len({row["inscription_id"] for row in selected}),
        "physical_artifacts": len({row["artifact_id"] for row in selected}),
        "tri_source_complete_lines": len(comparable),
        "tri_strata": dict(sorted(strata.items())),
        "line_fraction_exact_or_boundary": (
            sum(row["stable"] for row in metric_rows) / len(metric_rows)
            if metric_rows else None
        ),
    }
    result.update(object_weighted_metric(metric_rows, bootstrap=False, seed=0))
    result["disposition"] = (
        "ABSTAIN_NO_COMPLETE_LEXICAL_ALIGNMENT"
        if not comparable
        else "TRANSCRIPTIONAL_ROBUSTNESS_ONLY_NOT_SEMANTIC_VALIDATION"
    )
    return result


def scope_status_metrics(rows: Sequence[dict[str, Any]], status: str) -> dict[str, Any]:
    selected = [row for row in rows if row["r666_scope_status"] == status]
    comparable = [row for row in selected if row["tri_stratum"] != "ABSTAIN"]
    metric_rows = [
        dict(row, stable=int(row["tri_stratum"] in {"EXACT", "BOUNDARY_ONLY"}))
        for row in comparable
    ]
    result = {
        "lines": len(selected),
        "tri_source_complete_lines": len(comparable),
        "tri_strata": dict(sorted(Counter(row["tri_stratum"] for row in selected).items())),
        "line_fraction_exact_or_boundary": (
            sum(row["stable"] for row in metric_rows) / len(metric_rows)
            if metric_rows else None
        ),
    }
    result.update(object_weighted_metric(metric_rows, bootstrap=False, seed=0))
    result["promotion_allowed"] = False
    result["claim_ceiling"] = "ALIGNED SIGN STABILITY CANNOT VALIDATE CROSS-LINE SCOPE"
    return result


def evaluate(
    r653_path: Path = R653_PATH,
    baseline_path: Path = BASELINE_PATH,
    r664_path: Path = R664_PATH,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    paths = {
        "r653": r653_path,
        "baseline": baseline_path,
        "r664": r664_path,
        "r665_script": R665_SCRIPT,
        "r666_script": R666_SCRIPT,
    }
    manifest = verify_pins(paths)
    interpretive = json.loads(r653_path.read_text(encoding="utf-8"))
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    alignment = json.loads(r664_path.read_text(encoding="utf-8"))
    records = interpretive["records"]
    if len(records) != 1_721:
        raise ValueError("R677 requires the frozen 1,721-record R653 population")
    if {str(record["inscription_id"]) for record in records} != set(baseline):
        raise ValueError("R653 and baseline document IDs differ")
    if alignment.get("summary", {}).get("sigla_claim_observation_status") != "UNRESOLVED_SNAPSHOT_MISMATCH":
        raise ValueError("R677 claim ceiling expects the frozen unresolved SigLA snapshot mismatch")

    indexes = event_indexes(alignment)
    if set(indexes["artifact_by_doc"]) != set(baseline):
        raise ValueError("R664 physical-artefact crosswalk does not cover the baseline")
    slot_rows, primary_links = build_slot_rows(records, baseline, indexes)
    line_rows, scope_status = build_line_rows(records, indexes)

    primary_rows: list[dict[str, Any]] = []
    for row in slot_rows:
        if row["link_status"] != "PRIMARY_DIRECT_SURFACE_LINK":
            continue
        if row["tri_stratum"] not in {"EXACT", "BOUNDARY_ONLY", "SUBSTITUTION"}:
            continue
        primary_rows.append(row)

    primary = summarize_rows(primary_rows, bootstrap=True)
    lower = primary["cluster_bootstrap_95"][0] if primary["cluster_bootstrap_95"] else 0.0
    substitution_fraction = (
        primary["tri_strata"].get("SUBSTITUTION", 0) / primary["rows"]
        if primary["rows"] else 1.0
    )
    primary["substitution_fraction"] = substitution_fraction
    primary["registered_gate"] = {
        "min_physical_artifacts": MIN_ARTIFACTS,
        "min_cluster_bootstrap_95_lower": MIN_BOOTSTRAP_LOWER,
        "max_token_substitution_fraction": MAX_SUBSTITUTION_FRACTION,
        "physical_artifact_support_pass": primary["physical_artifacts"] >= MIN_ARTIFACTS,
        "bootstrap_lower_pass": lower >= MIN_BOOTSTRAP_LOWER,
        "substitution_fraction_pass": substitution_fraction <= MAX_SUBSTITUTION_FRACTION,
    }
    primary["registered_gate"]["overall_source_invariance_support"] = all(
        primary["registered_gate"][key]
        for key in (
            "physical_artifact_support_pass",
            "bootstrap_lower_pass",
            "substitution_fraction_pass",
        )
    )

    by_pair: dict[str, Any] = {}
    for pair, prefix in ((SIGLA_PAIR, "sigla"), (ZOLDEN_PAIR, "zolden")):
        comparable = [
            row
            for row in slot_rows
            if row["link_status"] == "PRIMARY_DIRECT_SURFACE_LINK"
            and row[f"{prefix}_operation"] in PRIMARY_OPS
        ]
        counts = Counter(operation_stratum(str(row[f"{prefix}_operation"])) for row in comparable)
        stable = counts["EXACT"] + counts["BOUNDARY_ONLY"]
        by_pair[pair] = {
            "directly_linked_comparable_tokens": len(comparable),
            "physical_artifacts": len({row["artifact_id"] for row in comparable}),
            "strata": dict(sorted(counts.items())),
            "exact_or_boundary_fraction": stable / len(comparable) if comparable else None,
        }

    by_role: dict[str, Any] = {}
    for role in sorted({str(row["role"]) for row in primary_rows}):
        role_rows = [row for row in primary_rows if row["role"] == role]
        by_role[role] = summarize_rows(role_rows, bootstrap=False)

    # Build the tri-comparable role/control universe without consulting labels
    # until after witness eligibility has been fixed.
    tri_universe: list[dict[str, Any]] = []
    event_by_token = indexes["event_by_token"]
    all_token_keys = {
        (doc, word_index)
        for pair, doc, word_index in event_by_token
        if pair in SOURCE_PAIRS
    }
    for doc, word_index in sorted(all_token_keys):
        sigla = event_by_token.get((SIGLA_PAIR, doc, word_index))
        zolden = event_by_token.get((ZOLDEN_PAIR, doc, word_index))
        if sigla is None or zolden is None:
            continue
        if sigla.get("operation") not in PRIMARY_OPS or zolden.get("operation") not in PRIMARY_OPS:
            continue
        tri = tri_stratum(str(sigla["operation"]), str(zolden["operation"]))
        if tri not in {"EXACT", "BOUNDARY_ONLY", "SUBSTITUTION"}:
            continue
        sign_span = max(_event_sign_span(sigla), _event_sign_span(zolden))
        tri_universe.append(
            {
                "artifact_id": indexes["artifact_by_doc"][doc],
                "inscription_id": doc,
                "baseline_word_index": word_index,
                "role_linked": (doc, word_index) in primary_links,
                "stable": tri in {"EXACT", "BOUNDARY_ONLY"},
                "damage": bool(sigla.get("damage")) or bool(zolden.get("damage")),
                "sign_span_bin": _span_bin(sign_span),
            }
        )
    permutation = restricted_permutation(tri_universe)

    feature_names = (
        "ENTITY_ANCHOR",
        "COMMODITY_ANCHOR",
        "RULE",
        "TOTAL_CLOSE",
        "SECTION_HEADER",
        "DIVIDER_ONLY",
        "UNCERTAIN_TEXT",
        "CROSS_LINE_CARRY_HYPOTHESIS",
    )
    line_features = {name: feature_metrics(line_rows, name) for name in feature_names}
    statuses = sorted(set(scope_status.values()))
    scope_metrics = {status: scope_status_metrics(line_rows, status) for status in statuses}

    link_status_counts = Counter(str(row["link_status"]) for row in slot_rows)
    role_totals = Counter(str(row["role"]) for row in slot_rows)
    role_links = Counter(
        str(row["role"])
        for row in slot_rows
        if row["link_status"] == "PRIMARY_DIRECT_SURFACE_LINK"
    )
    sigla_summary = alignment["summary"]
    primary_role_slots = sum(
        count for role, count in role_totals.items() if role not in PRIMARY_EXCLUDED_ROLES
    )
    primary_direct_links = link_status_counts["PRIMARY_DIRECT_SURFACE_LINK"]
    unlinked_roles = sorted(
        role
        for role in role_totals
        if role not in PRIMARY_EXCLUDED_ROLES and role_links.get(role, 0) == 0
    )
    slot_action_counts = Counter(str(row["r677_action"]) for row in slot_rows)
    line_action_counts = Counter(str(row["r677_action"]) for row in line_rows)
    summary = {
        "round": "r677",
        "script_version": SCRIPT_VERSION,
        "status": "SOURCE_CRITICAL_STRUCTURAL_ROBUSTNESS_AUDIT_NOT_DECIPHERMENT",
        "preregistered_design": {
            "independence_unit": "R664 physical artefact",
            "primary_statistic": "equal-artefact mean of within-artefact exact-or-boundary fractions",
            "primary_strata": ["EXACT", "BOUNDARY_ONLY", "SUBSTITUTION"],
            "simulations": N_PERM,
            "bootstrap_resamples": N_BOOTSTRAP,
            "bootstrap_seed": 677,
            "permutation_seed": SEED,
            "multiple_testing": "one registered permutation p-value; no correction applicable",
            "leakage_firewall": "R665/R666 labels are fixed from baseline-side inherited fields before witness outcomes",
            "claim_ceiling": "transcriptional robustness only; no structural meaning, scope, reading, or translation promotion",
        },
        "inputs": manifest,
        "source_identity_limit": {
            "sigla_claim_observation_status": sigla_summary["sigla_claim_observation_status"],
            "historical_claim_documents": sigla_summary["sigla_provenance_claim_documents"],
            "observed_documents": sigla_summary["sigla_current_map_documents"],
            "historical_claim_sign_attestations": sigla_summary["sigla_provenance_claim_sign_attestations"],
            "observed_sign_occurrences": sigla_summary["sigla_current_all_sign_occurrences"],
        },
        "population": {
            "records": len(records),
            "lines": sum(len(record.get("lines", [])) for record in records),
            "baseline_physical_artifacts": len(set(indexes["artifact_by_doc"].values())),
            "r664_all_physical_artifacts_including_source_only": sigla_summary["physical_artifacts"],
            "r664_baseline_alignment_events": sum(
                len(document.get("alignments", [])) for document in alignment["documents"]
            ),
        },
        "slot_linkage": {
            "slots": len(slot_rows),
            "primary_role_slots_excluding_quantity_and_opaque": primary_role_slots,
            "primary_direct_links": primary_direct_links,
            "primary_direct_link_fraction": primary_direct_links / primary_role_slots,
            "tri_comparable_primary_links": primary["rows"],
            "tri_comparable_fraction_of_primary_role_slots": primary["rows"] / primary_role_slots,
            "entity_heading_fraction_of_tri_comparable_primary_links": (
                by_role.get("ENTITY/HEADING", {}).get("rows", 0) / primary["rows"]
            ),
            "role_totals": dict(sorted(role_totals.items())),
            "link_status_counts": dict(sorted(link_status_counts.items())),
            "primary_direct_links_by_role": dict(sorted(role_links.items())),
            "primary_roles_with_zero_direct_links": unlinked_roles,
            "normalization_guard": "plus signs preserved; exactly one same-line diplomatic surface required",
        },
        "primary_tri_witness_structural_token_test": primary,
        "source_pair_descriptives": by_pair,
        "primary_descriptive_by_role": by_role,
        "restricted_role_vs_control_permutation": permutation,
        "r666_line_feature_robustness": line_features,
        "r666_scope_status_robustness": scope_metrics,
        "machine_actionable_recommendations": {
            "placement_keys": {
                "slot": ["inscription_id", "line_no", "slot_index"],
                "line": ["inscription_id", "line_no"],
            },
            "claim_provenance_is_separate_from_placement": True,
            "provenance_codes": {
                "R653_OLD_R665_SLOT": "claim from r653.old, extracted by frozen R665 implementation",
                "R653_R665_R666": "line features from r653 record through frozen R665/R666 implementations",
            },
            "action_codes": {
                "REVIEW_TRANSCRIPTION": "review source transcription only; do not change role, meaning, or translation automatically",
                "NO_CHANGE_STABLE": "source locus is stable under this audit; semantic edition remains unchanged",
                "ABSTAIN": "tri-witness evidence is missing/nonprimary; take no action",
                "NO_CHANGE_EXCLUDED": "slot was outside the primary test; take no action",
                "NO_CHANGE_ABSTAIN": "line evidence is insufficient; take no action",
            },
            "slot_action_counts": dict(sorted(slot_action_counts.items())),
            "line_action_counts": dict(sorted(line_action_counts.items())),
            "transcription_review_queue": {
                "file": "reports/r677/structural_slot_alignment.tsv",
                "filter": "r677_action == REVIEW_TRANSCRIPTION",
                "rows": slot_action_counts["REVIEW_TRANSCRIPTION"],
                "allowed_change": "source transcription review only; no automatic role/meaning/translation mutation",
            },
            "edition_change": "NO_AUTOMATIC_CHANGE",
        },
        "exclusions": {
            "quantity": "R664 lexical alignment deliberately excludes numerals/fractions",
            "opaque": "uncertainty label, not a structural/function reading",
            "ambiguous_or_nonmatching_surface": "no unique direct token link; retained in TSV",
            "missing_or_surface_only_witness": "not primary-comparable; retained in TSV",
            "unmixed_permutation_strata": "cannot exchange labels within the registered restricted null",
            "permutation_controls": "controls are tokens without a direct surface link, not proven non-structural tokens; latent structural controls make the contrast conservative",
            "rules_and_dividers": "may have no R664 lexical event and therefore force line-level abstention",
            "role_composition": "the tri-comparable primary set is dominated by ENTITY/HEADING; unlinked semantic-label-only roles are not generalized from it",
        },
        "verdict": (
            "DIRECTLY_LINKED_STRUCTURAL_LOCUS_SET_PASSES_STRONG_SOURCE_INVARIANCE_GATE_BUT_NO_SEMANTIC_PROMOTION"
            if primary["registered_gate"]["overall_source_invariance_support"]
            else "DIRECTLY_LINKED_STRUCTURAL_LOCUS_SET_FAILS_STRONG_SOURCE_INVARIANCE_GATE"
        ),
        "promotion": False,
        "promotions": [],
        "claim_ceiling": [
            "Exact signs across witnesses do not establish a role or meaning.",
            "A sign conflict weakens the transcriptional basis but does not prove every individual role false.",
            "Line stability cannot validate R666 cross-line attachment or section scope.",
            "The directly linked set is mostly ENTITY/HEADING and does not represent unlinked English semantic labels.",
            "All R665 hypotheses remain disabled and every R666 carry remains unpromoted.",
            "The unresolved SigLA historical snapshot mismatch prevents a broader source-identity claim.",
        ],
    }
    return summary, slot_rows, line_rows


def _fmt_fraction(value: float | None) -> str:
    return "NA" if value is None else f"{value:.3f}"


def build_results(summary: dict[str, Any]) -> str:
    primary = summary["primary_tri_witness_structural_token_test"]
    gate = primary["registered_gate"]
    permutation = summary["restricted_role_vs_control_permutation"]
    lines: list[str] = []
    add = lines.append
    add("=" * 78)
    add("R677 -- CROSS-WITNESS ROBUSTNESS OF STRUCTURAL RENDERINGS")
    add("=" * 78)
    add("")
    add("FIREWALL: source/transcription robustness only; no role, scope, lexical,")
    add("phonetic, affiliation, decipherment, or translation promotion.")
    add(
        f"Records={summary['population']['records']}; lines={summary['population']['lines']}; "
        f"baseline physical artefacts={summary['population']['baseline_physical_artifacts']}."
    )
    add(
        f"Structural slots={summary['slot_linkage']['slots']}; eligible non-quantity/non-opaque="
        f"{summary['slot_linkage']['primary_role_slots_excluding_quantity_and_opaque']}; "
        f"direct primary links={summary['slot_linkage']['primary_direct_links']}; "
        f"tri-comparable={summary['slot_linkage']['tri_comparable_primary_links']}."
    )
    add("")
    add("PRIMARY TRI-WITNESS TOKEN TEST")
    add("------------------------------")
    strata = primary["tri_strata"]
    lo, hi = primary["cluster_bootstrap_95"]
    add(
        f"Comparable directly linked tokens={primary['rows']} across "
        f"{primary['documents']} documents / {primary['physical_artifacts']} artefacts: "
        f"EXACT={strata.get('EXACT', 0)}, BOUNDARY_ONLY={strata.get('BOUNDARY_ONLY', 0)}, "
        f"SUBSTITUTION={strata.get('SUBSTITUTION', 0)}."
    )
    add(
        f"Token exact-or-boundary fraction={primary['token_fraction_exact_or_boundary']:.3f}; "
        f"equal-artefact fraction={primary['object_weighted_stability']:.3f}; "
        f"cluster bootstrap 95%=[{lo:.3f},{hi:.3f}]."
    )
    add(
        f"Strong source-invariance gate: artefact support={gate['physical_artifact_support_pass']}; "
        f"bootstrap lower>={MIN_BOOTSTRAP_LOWER:.2f}={gate['bootstrap_lower_pass']}; "
        f"substitution<={MAX_SUBSTITUTION_FRACTION:.2f}={gate['substitution_fraction_pass']}; "
        f"OVERALL={gate['overall_source_invariance_support']}."
    )
    add(
        "Coverage warning: ENTITY/HEADING supplies "
        f"{summary['slot_linkage']['entity_heading_fraction_of_tri_comparable_primary_links']:.1%} "
        "of the tri-comparable set; semantic-label-only roles with zero direct links="
        + ", ".join(summary["slot_linkage"]["primary_roles_with_zero_direct_links"])
        + "."
    )
    actions = summary["machine_actionable_recommendations"]
    add(
        f"Machine action: {actions['transcription_review_queue']['rows']} exact slot-placement keys "
        "are queued for source-transcription review; edition action=NO_AUTOMATIC_CHANGE."
    )
    add("")
    add("RESTRICTED ROLE-VS-CONTROL NULL")
    add("-------------------------------")
    add(
        f"Exchangeable strata={permutation['exchangeable_strata']}; rows={permutation['rows']}; "
        f"observed role-control={permutation['observed_role_minus_control']:.3f}; "
        f"null mean={permutation['null_mean']:.3f}; one-sided p="
        f"{permutation['p_one_sided_role_more_stable']:.4f}."
    )
    add("Directly linked structural tokens are not preferentially stable under the registered null.")
    add("Controls mean no direct surface link, not proven non-structural; contamination is conservative.")
    add("")
    add("R666 LINE FEATURES (DESCRIPTIVE; COMPLETE LEXICAL LINES ONLY)")
    add("-------------------------------------------------------------")
    for name, metric in summary["r666_line_feature_robustness"].items():
        add(
            f"{name}: complete={metric['tri_source_complete_lines']}/{metric['lines']}; "
            f"line stable={_fmt_fraction(metric['line_fraction_exact_or_boundary'])}; "
            f"artefact-weighted={_fmt_fraction(metric['object_weighted_stability'])}; "
            f"{metric['disposition']}."
        )
    add("")
    add("SOURCE IDENTITY LIMIT")
    add("---------------------")
    identity = summary["source_identity_limit"]
    add(
        f"SigLA status={identity['sigla_claim_observation_status']}: historical "
        f"{identity['historical_claim_documents']} docs/{identity['historical_claim_sign_attestations']} signs "
        f"versus observed {identity['observed_documents']}/{identity['observed_sign_occurrences']}."
    )
    add("")
    add("VERDICT")
    add("-------")
    add(summary["verdict"] + ".")
    add("NO PROMOTIONS. Exact witness agreement remains necessary but insufficient for meaning;")
    add("conflicts require caution, and R666 line stability cannot validate cross-line scope.")
    return "\n".join(lines) + "\n"


def write_tsv(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"refusing to write empty TSV: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def generate(
    out_json: Path = OUT_JSON,
    out_slots: Path = OUT_SLOTS,
    out_lines: Path = OUT_LINES,
    out_text: Path = OUT_TEXT,
) -> dict[str, Any]:
    summary, slot_rows, line_rows = evaluate()
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_text.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_tsv(out_slots, slot_rows)
    write_tsv(out_lines, line_rows)
    out_text.write_text(build_results(summary), encoding="utf-8")
    return summary


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-json", type=Path, default=OUT_JSON)
    parser.add_argument("--out-slots", type=Path, default=OUT_SLOTS)
    parser.add_argument("--out-lines", type=Path, default=OUT_LINES)
    parser.add_argument("--out-text", type=Path, default=OUT_TEXT)
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    summary = generate(args.out_json, args.out_slots, args.out_lines, args.out_text)
    print(build_results(summary), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
