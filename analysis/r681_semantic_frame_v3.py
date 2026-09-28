#!/usr/bin/env python3
"""R681 -- evidence-first semantic-frame interface v3.

R681 is a deterministic interface migration over the final R680 augmented
R678 edition. It adopts R679's strict *encoded ordinal lineation* construct,
preserves the superseded R678 physical-placement construct as provenance, and
attaches R679 review-only apparatus annotations to exactly the 157 R677 slot
review keys. R679's exploratory science is consumed from pinned checked
outputs and is never recomputed here.

The migration changes no sign content, role, surface, display-source span,
lexical evidence, meaning, hypothesis, attachment, translation, or source
transcription. Aligned source layers remain dependent computational layers,
not independent epigraphic witnesses. Deterministic; Python stdlib only.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import platform
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Sequence


REPO = Path(__file__).resolve().parents[1]
R679_REPORT = REPO / "reports/r679/source_family_alignment_calibration.json"
R679_QUEUE = REPO / "reports/r679/transcription_review_queue.tsv"
R679_LINEATION = REPO / "reports/r679/encoded_lineation_audit.tsv"
R680_SCRIPT = REPO / "analysis/r680_display_span_provenance.py"
R680_AUDIT = REPO / "reports/r680/display_span_provenance_audit.json"
R680_TSV = REPO / "reports/r680/display_span_provenance.tsv"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

REPORT_ROOT = REPO / "reports/r681"
ARTIFACT_ROOT = REPO / "artifacts/r681"
RESULTS_PATH = REPO / "analysis/r681_semantic_frame_v3_results.txt"

ROUND = "r681"
SCHEMA_VERSION = "r681-1"
STATUS = "EVIDENCE_FIRST_SEMANTIC_FRAME_V3_NOT_DECIPHERMENT"

PINNED_SHA256 = {
    R679_REPORT: "31de71517f9fa537c37a63fa97258e8c2cfcd4f7fe418fafbc5ccabc1a1c6759",
    R679_QUEUE: "d79aa0f4bd225c785ffd40bd622b0d34ad33379f9cdd1730646f591a2b76a1e7",
    R679_LINEATION: "c3e364ff4cbdc5bf4763a60fb8470b707ffbab33412e72634a77aa48661d0d00",
    R680_SCRIPT: "5a7dcb9641d5e4427a5dbb55a574455fc5ed35259fea123754f9ea83f3076a6d",
    R680_AUDIT: "1e55fe5a3951dae714abb8f1fd08c43b80610848b91323199fa27c1e164ddd67",
    R680_TSV: "8c850c8f6be1b2dbb9e9d3996c97c114faf6d9fc115e86313923bb89739b11f1",
}

LINE_MIGRATION_FIELDS = (
    "migration_id", "inscription_id", "line_no", "artifact_id",
    "legacy_construct", "legacy_r678_label", "active_construct",
    "active_r681_label", "r679_id", "r679_evidence_class",
    "migration_class", "event_count", "source_pair_count", "source_pairs",
    "line_relations", "event_ids", "semantic_mutation",
)

SLOT_REVIEW_FIELDS = (
    "r679_review_id", "inscription_id", "line_no", "slot_index_1based",
    "artifact_id", "role", "slot_surface", "review_class",
    "raw_layer_pattern", "nuisance_class", "known_spine_residual_pattern",
    "alias_candidates", "vs_suffix_candidate", "vs_suffix_candidate_label",
    "sigla_event_id",
    "zolden_event_id", "event_ids", "scope", "automatic_change",
    "semantic_mutation",
)

EXPECTED_LINEATION = {"HIGH": 192, "MEDIUM": 980, "NONE": 2741}
EXPECTED_LEGACY_LINEATION = {"HIGH": 343, "MEDIUM": 829, "NONE": 2741}
EXPECTED_REVIEW_CLASSES = {
    "REVIEW_APPARATUS_PARSER_SUFFIX_CANDIDATE": 2,
    "REVIEW_ENCODING_ALIAS_CANDIDATE": 48,
    "REVIEW_SOURCE_FAMILY_CONSENSUS_VS_BASELINE": 45,
    "REVIEW_THREE_WAY_SOURCE_DIVERGENCE": 1,
    "REVIEW_UNCERTAINTY_COVERAGE_MARKER_ONLY": 54,
    "REVIEW_WORD_BOUNDARY_ONLY": 7,
}
EXPECTED_DISPLAY_STATUS = {
    "ALIGNED_BOUNDARY_SPAN_REVIEW": 3,
    "ALIGNED_EXACT_SIGN_SEQUENCE": 91,
    "BASELINE_ONLY_NOT_ASSESSED": 662,
    "NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED": 93,
    "VARIANT_REVIEW": 48,
}
EXPECTED_DISPLAY_GRANULARITY = {
    "BOUNDARY_SPAN": 3,
    "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN": 1,
    "NONE": 93,
    "WHOLE_TOKEN": 800,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else path.as_posix()


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def require_pins() -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for path, expected in PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise ValueError(
                f"R681 input mismatch for {relative(path)}: "
                f"expected {expected}, got {observed}"
            )
        manifest[relative(path)] = {"sha256": observed}
    return manifest


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected object in {path}")
    return value


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def line_number(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError(f"invalid line number: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    text = str(value).strip()
    if text.isdigit():
        return int(text)
    raise ValueError(f"invalid line number: {value!r}")


def split_pipe(value: str) -> list[str]:
    return [item for item in value.split("|") if item]


def tsv_bytes(rows: Sequence[dict[str, str]], fields: Sequence[str]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream, fieldnames=list(fields), delimiter="\t", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def line_index(rows: Sequence[dict[str, str]]) -> dict[tuple[str, int], dict[str, str]]:
    result: dict[tuple[str, int], dict[str, str]] = {}
    for row in rows:
        key = (str(row["inscription_id"]), line_number(row["line_no"]))
        if key in result:
            raise ValueError(f"duplicate R679 lineation key: {key}")
        result[key] = row
    if len(result) != 3913:
        raise AssertionError(f"unexpected R679 lineation population: {len(result)}")
    return result


def queue_index(rows: Sequence[dict[str, str]]) -> dict[tuple[str, int, int], dict[str, str]]:
    result: dict[tuple[str, int, int], dict[str, str]] = {}
    for row in rows:
        key = (
            str(row["inscription_id"]), line_number(row["line_no"]),
            int(row["slot_index"]),
        )
        if key in result:
            raise ValueError(f"duplicate R679 queue key: {key}")
        result[key] = row
    if len(result) != 157:
        raise AssertionError(f"unexpected R679 queue population: {len(result)}")
    return result


def display_source_projection(edition: dict[str, Any]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for record in edition["records"]:
        rid = str(record["inscription_id"])
        for line in record["lines"]:
            line_no = line_number(line["line_no"])
            for slot_index, slot in enumerate(
                line["structural_frame"]["slots"], start=1
            ):
                output.append({
                    "key": [rid, line_no, slot_index],
                    "display_source_refs": copy.deepcopy(
                        slot.get("display_source_refs", [])
                    ),
                })
    return output


def other_axes_projection(edition: dict[str, Any]) -> list[dict[str, Any]]:
    """Project every record field except the one renamed lineation construct."""
    records = copy.deepcopy(edition["records"])
    for record in records:
        for line in record["lines"]:
            line["confidence"].pop("physical_line_placement", None)
            line["confidence"].pop("encoded_ordinal_lineation", None)
            line["confidence_basis"].pop("physical_line_placement", None)
            line["confidence_basis"].pop("encoded_ordinal_lineation", None)
            line.pop("legacy_r678_interface", None)
            for slot in line["structural_frame"]["slots"]:
                slot.pop("r679_review", None)
    return records


def strip_r681_restore_r680(edition: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(edition)
    identity = result.pop("legacy_r680_overlay_identity")
    result["round"] = identity["round"]
    result["schema_version"] = identity["schema_version"]
    result["status"] = identity["status"]
    result.pop("r681_manifest", None)
    result.pop("source_layer_context", None)
    for record in result["records"]:
        for line in record["lines"]:
            legacy = line.pop("legacy_r678_interface")
            line["confidence"].pop("encoded_ordinal_lineation")
            line["confidence"]["physical_line_placement"] = copy.deepcopy(
                legacy["confidence"]["physical_line_placement"]
            )
            line["confidence_basis"].pop("encoded_ordinal_lineation")
            line["confidence_basis"]["physical_line_placement"] = copy.deepcopy(
                legacy["confidence_basis"]["physical_line_placement"]
            )
            for slot in line["structural_frame"]["slots"]:
                slot.pop("r679_review", None)
    return result


def retained_event_ids(edition: dict[str, Any]) -> tuple[set[str], set[str]]:
    line_ids = {
        str(event_id)
        for record in edition["records"]
        for line in record["lines"]
        for event_id in line["diplomatic"]["source_critical_event_ids"]
    }
    all_ids = set(line_ids)
    all_ids.update(
        str(event_id)
        for record in edition["records"]
        for event_id in record["document_source_critical_event_ids"]
    )
    all_ids.update(
        str(event_id)
        for item in edition["unmapped_source_critical_evidence"]
        for event_id in item["event_ids"]
    )
    return all_ids, line_ids


def review_annotation(row: dict[str, str]) -> dict[str, Any]:
    event_ids = [row["sigla_event_id"], row["zolden_event_id"]]
    if not all(event_ids):
        raise AssertionError(f"R679 queue row lacks both aligned event IDs: {row['r679_id']}")
    return {
        "review_id": row["r679_id"],
        "source_round": "r679",
        "review_class": row["recommended_review_class"],
        "raw_layer_pattern": row["raw_layer_pattern"],
        "nuisance_class": row["nuisance_class"],
        "known_spine_residual_pattern": row["known_spine_residual_pattern"],
        "alias_candidates": split_pipe(row["alias_candidates"]),
        "vs_suffix_candidate": bool(row["vs_suffix_candidate"]),
        "vs_suffix_candidate_label": row["vs_suffix_candidate"] or None,
        "event_ids": event_ids,
        "event_ids_by_aligned_pair": {
            "lineara_baseline__sigla_current": row["sigla_event_id"],
            "lineara_baseline__zolden_derived": row["zolden_event_id"],
        },
        "artifact_id": row["artifact_id"],
        "scope": "TRANSCRIPTION_OR_APPARATUS_REVIEW_ONLY",
        "status": "REVIEW_ONLY_NO_AUTOMATIC_CHANGE",
        "automatic_change": False,
        "semantic_mutation_allowed": False,
    }


def lineation_basis(row: dict[str, str], migration_class: str) -> dict[str, Any]:
    return {
        "source_round": "r679",
        "r679_id": row["r679_id"],
        "construct": "ENCODED_ORDINAL_LINEATION_NOT_DIRECT_PHYSICAL_PLACEMENT",
        "construct_description": (
            "encoded ordinal lineation agreement, not direct physical placement"
        ),
        "policy": "R679_STRICT_ENCODED_ORDINAL_LINEATION_EVIDENCE_GATE",
        "evidence_class": row["evidence_class"],
        "migration_class": migration_class,
        "prior_r678_label": row["r678_physical_line_placement"],
        "r679_recommended_action": row["recommended_action"],
        "artifact_id": row["artifact_id"],
        "event_count": int(row["event_count"]),
        "source_pair_count": int(row["source_pair_count"]),
        "source_pairs": split_pipe(row["source_pairs"]),
        "line_relations": split_pipe(row["line_relations"]),
        "event_ids": split_pipe(row["event_ids"]),
        "aligned_layers_are_independent_epigraphic_witnesses": False,
        "independent_epigraphic_witnesses_directly_inspected": 0,
        "restricted_permutation_diagnostic_used_for_line_confidence": False,
        "content_and_damage_fields_consulted": False,
        "automatic_change": False,
        "meaning": (
            "agreement or conflict in encoded ordinal line indexes among available "
            "aligned computational layers; NONE means not assessed; not direct "
            "physical placement"
        ),
    }


def build_v3(
    r680_edition: dict[str, Any], r680_audit: dict[str, Any],
    r679_report: dict[str, Any], line_rows: Sequence[dict[str, str]],
    queue_rows: Sequence[dict[str, str]], direct_manifest: dict[str, dict[str, str]],
    r680_module: Any,
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, str]], list[dict[str, str]]]:
    base_hash = canonical_hash(r680_edition)
    expected_base_hash = r680_audit["r678_additive_projection"]["r680_augmented_sha256"]
    if base_hash != expected_base_hash:
        raise AssertionError("rebuilt R680 augmented edition hash changed")
    if r680_edition.get("round") != "r678" or r680_edition.get("schema_version") != "r678-1":
        raise AssertionError("unexpected R680 base identity")

    lines = line_index(line_rows)
    queue = queue_index(queue_rows)
    edition_line_keys = {
        (str(record["inscription_id"]), line_number(line["line_no"]))
        for record in r680_edition["records"] for line in record["lines"]
    }
    if len(edition_line_keys) != 3913 or set(lines) != edition_line_keys:
        raise AssertionError("R679/R680 line keys are not an exact 3,913-key bijection")

    r677_review_keys: set[tuple[str, int, int]] = set()
    for record in r680_edition["records"]:
        rid = str(record["inscription_id"])
        for line in record["lines"]:
            line_no = line_number(line["line_no"])
            for slot_index, slot in enumerate(line["structural_frame"]["slots"], start=1):
                if slot["r677_review"]["action"] == "REVIEW_TRANSCRIPTION":
                    r677_review_keys.add((rid, line_no, slot_index))
    if set(queue) != r677_review_keys or len(r677_review_keys) != 157:
        raise AssertionError("R679 queue keys do not exactly equal R677 slot-review keys")

    before_display = display_source_projection(r680_edition)
    before_display_hash = canonical_hash(before_display)
    before_other_axes_hash = canonical_hash(other_axes_projection(r680_edition))
    edition = copy.deepcopy(r680_edition)
    edition["legacy_r680_overlay_identity"] = {
        "round": r680_edition["round"],
        "schema_version": r680_edition["schema_version"],
        "status": r680_edition["status"],
    }
    edition["round"] = ROUND
    edition["schema_version"] = SCHEMA_VERSION
    edition["status"] = STATUS
    edition["r681_manifest"] = {
        "direct_inputs": copy.deepcopy(direct_manifest),
        "r680_augmented_projection_sha256": base_hash,
        "r679_science_recomputed": False,
        "generator": "analysis/r681_semantic_frame_v3.py",
        "python": platform.python_version(),
    }
    edition["source_layer_context"] = {
        "source_round": "r679",
        "source_ancestry": copy.deepcopy(r679_report["source_ancestry"]),
        "source_layer_dependence": copy.deepcopy(r679_report["source_layer_dependence"]),
        "aligned_layers_are_independent_epigraphic_witnesses": False,
        "independent_epigraphic_witnesses_directly_inspected": 0,
        "restricted_permutation_is_diagnostic_only": True,
        "restricted_permutation_feeds_line_confidence": False,
    }

    migration_rows: list[dict[str, str]] = []
    review_rows: list[dict[str, str]] = []
    legacy_counts: Counter[str] = Counter()
    active_counts: Counter[str] = Counter()
    evidence_counts: Counter[str] = Counter()
    migration_counts: Counter[str] = Counter()
    review_class_counts: Counter[str] = Counter()
    line_counter = 0
    slot_counter = 0

    for record in edition["records"]:
        rid = str(record["inscription_id"])
        for line in record["lines"]:
            line_counter += 1
            line_no = line_number(line["line_no"])
            row = lines[(rid, line_no)]
            if row["artifact_id"] != line["r677_review"]["artifact_id"]:
                raise AssertionError(f"R679 artifact mismatch at {rid}:{line_no}")
            old_label = str(line["confidence"].pop("physical_line_placement"))
            old_basis = copy.deepcopy(
                line["confidence_basis"].pop("physical_line_placement")
            )
            if old_label != row["r678_physical_line_placement"]:
                raise AssertionError(f"R679 legacy-lineation mismatch at {rid}:{line_no}")
            row_event_ids = split_pipe(row["event_ids"])
            if sorted(row_event_ids) != sorted(
                str(value) for value in line["diplomatic"]["source_critical_event_ids"]
            ):
                raise AssertionError(f"R679 line-event mismatch at {rid}:{line_no}")
            new_label = row["strict_encoded_ordinal_lineation"]
            migration_class = (
                "CONSTRUCT_AND_EVIDENCE_GATE_MIGRATION_HIGH_TO_MEDIUM"
                if old_label == "HIGH" and new_label == "MEDIUM"
                else "CONSTRUCT_RENAME_ONLY_LEVEL_UNCHANGED"
            )
            if old_label != new_label and migration_class.endswith("LEVEL_UNCHANGED"):
                raise AssertionError(f"unregistered lineation migration at {rid}:{line_no}")
            line["legacy_r678_interface"] = {
                "source_round": "r678",
                "status": "PROVENANCE_ONLY_SUPERSEDED_CONSTRUCT",
                "confidence": {"physical_line_placement": old_label},
                "confidence_basis": {"physical_line_placement": old_basis},
            }
            line["confidence"]["encoded_ordinal_lineation"] = new_label
            line["confidence_basis"]["encoded_ordinal_lineation"] = lineation_basis(
                row, migration_class
            )
            legacy_counts[old_label] += 1
            active_counts[new_label] += 1
            evidence_counts[row["evidence_class"]] += 1
            migration_counts[migration_class] += 1
            migration_rows.append({
                "migration_id": f"R681-M{line_counter:06d}",
                "inscription_id": rid,
                "line_no": str(line_no),
                "artifact_id": row["artifact_id"],
                "legacy_construct": "R678_PHYSICAL_LINE_PLACEMENT",
                "legacy_r678_label": old_label,
                "active_construct": "R681_ENCODED_ORDINAL_LINEATION",
                "active_r681_label": new_label,
                "r679_id": row["r679_id"],
                "r679_evidence_class": row["evidence_class"],
                "migration_class": migration_class,
                "event_count": row["event_count"],
                "source_pair_count": row["source_pair_count"],
                "source_pairs": row["source_pairs"],
                "line_relations": row["line_relations"],
                "event_ids": row["event_ids"],
                "semantic_mutation": "false",
            })

            for slot_index, slot in enumerate(line["structural_frame"]["slots"], start=1):
                slot_counter += 1
                key = (rid, line_no, slot_index)
                if key not in queue:
                    if "r679_review" in slot:
                        raise AssertionError(f"unexpected pre-existing R679 review at {key}")
                    continue
                review = queue[key]
                if (
                    review["role"] != str(slot["role"])
                    or review["slot_surface"] != str(slot["surface"])
                    or review["artifact_id"] != slot["r677_review"]["artifact_id"]
                    or review["artifact_id"] != line["r677_review"]["artifact_id"]
                ):
                    raise AssertionError(f"R679 slot identity mismatch at {key}")
                event_ids = [review["sigla_event_id"], review["zolden_event_id"]]
                if event_ids != slot["r677_review"]["event_ids"]:
                    raise AssertionError(f"R679/R677 slot-event mismatch at {key}")
                if not set(event_ids) <= set(line["diplomatic"]["source_critical_event_ids"]):
                    raise AssertionError(f"R679 slot events do not belong to line at {key}")
                if review["automatic_change"] != "false":
                    raise AssertionError(f"R679 queue automatic-change flag changed at {key}")
                annotation = review_annotation(review)
                slot["r679_review"] = annotation
                review_class_counts[annotation["review_class"]] += 1
                review_rows.append({
                    "r679_review_id": annotation["review_id"],
                    "inscription_id": rid,
                    "line_no": str(line_no),
                    "slot_index_1based": str(slot_index),
                    "artifact_id": review["artifact_id"],
                    "role": str(slot["role"]),
                    "slot_surface": str(slot["surface"]),
                    "review_class": annotation["review_class"],
                    "raw_layer_pattern": annotation["raw_layer_pattern"],
                    "nuisance_class": annotation["nuisance_class"],
                    "known_spine_residual_pattern": annotation[
                        "known_spine_residual_pattern"
                    ],
                    "alias_candidates": "|".join(annotation["alias_candidates"]),
                    "vs_suffix_candidate": str(
                        annotation["vs_suffix_candidate"]
                    ).lower(),
                    "vs_suffix_candidate_label": (
                        annotation["vs_suffix_candidate_label"] or ""
                    ),
                    "sigla_event_id": event_ids[0],
                    "zolden_event_id": event_ids[1],
                    "event_ids": "|".join(event_ids),
                    "scope": annotation["scope"],
                    "automatic_change": "false",
                    "semantic_mutation": "false",
                })

    if line_counter != 3913 or slot_counter != 5290:
        raise AssertionError(f"R681 population changed: {line_counter}/{slot_counter}")
    if dict(legacy_counts) != EXPECTED_LEGACY_LINEATION:
        raise AssertionError(f"legacy R678 lineation counts changed: {legacy_counts}")
    if dict(active_counts) != EXPECTED_LINEATION:
        raise AssertionError(f"active R681 lineation counts changed: {active_counts}")
    if dict(migration_counts) != {
        "CONSTRUCT_AND_EVIDENCE_GATE_MIGRATION_HIGH_TO_MEDIUM": 151,
        "CONSTRUCT_RENAME_ONLY_LEVEL_UNCHANGED": 3762,
    }:
        raise AssertionError(f"unexpected migration classes: {migration_counts}")
    if dict(review_class_counts) != EXPECTED_REVIEW_CLASSES:
        raise AssertionError(f"unexpected R679 review classes: {review_class_counts}")
    vs_review_rows = sum(row["vs_suffix_candidate"] == "true" for row in review_rows)
    if vs_review_rows != 2:
        raise AssertionError(f"unexpected VS suffix review population: {vs_review_rows}")

    after_display = display_source_projection(edition)
    after_display_hash = canonical_hash(after_display)
    if after_display != before_display:
        raise AssertionError("R681 changed an R680 display_source_refs value")
    after_other_axes_hash = canonical_hash(other_axes_projection(edition))
    if after_other_axes_hash != before_other_axes_hash:
        raise AssertionError("R681 changed an axis outside the registered migration")

    linked_refs = [
        ref
        for item in after_display
        for ref in item["display_source_refs"]
    ]
    display_status = Counter(ref["r664_comparison_status"] for ref in linked_refs)
    display_granularity = Counter(ref["r664_span_match_kind"] for ref in linked_refs)
    if dict(display_status) != EXPECTED_DISPLAY_STATUS:
        raise AssertionError(f"R680 display status changed: {display_status}")
    if dict(display_granularity) != EXPECTED_DISPLAY_GRANULARITY:
        raise AssertionError(f"R680 display granularity changed: {display_granularity}")

    hypotheses = [
        hypothesis for record in edition["records"] for line in record["lines"]
        for hypothesis in line["hypotheses"]
    ]
    slots = [
        slot for record in edition["records"] for line in record["lines"]
        for slot in line["structural_frame"]["slots"]
    ]
    lexical_refs = sum(len(slot.get("lexical_evidence_refs", [])) for slot in slots)
    lexical_counts = Counter(
        str(line["confidence"]["lexical_semantics"])
        for record in edition["records"] for line in record["lines"]
    )
    all_events, line_events = retained_event_ids(edition)
    source_only_events = all_events - line_events
    if len(all_events) != 5045 or len(source_only_events) != 73:
        raise AssertionError("R681 event-retention population changed")
    if lexical_refs != 0 or lexical_counts != Counter({"NONE": 3913}):
        raise AssertionError("R681 crossed the lexical evidence firewall")
    if len(hypotheses) != 610 or any(item.get("enabled") for item in hypotheses):
        raise AssertionError("R681 changed hypothesis state")

    restored_r680 = strip_r681_restore_r680(edition)
    restored_r680_hash = canonical_hash(restored_r680)
    if restored_r680_hash != base_hash:
        raise AssertionError("R681 reversal does not reproduce the R680 augmented edition")
    restored_r678 = r680_module.strip_r680_fields(restored_r680)
    restored_r678_hash = canonical_hash(restored_r678)
    expected_r678_hash = r680_audit["r678_additive_projection"]["r678_sha256_before"]
    if restored_r678_hash != expected_r678_hash:
        raise AssertionError("R681+R680 reversal does not reproduce rebuilt R678")

    ancestry = edition["source_layer_context"]["source_ancestry"]
    dependence = edition["source_layer_context"]["source_layer_dependence"]
    if ancestry != r679_report["source_ancestry"]:
        raise AssertionError("R681 source ancestry is not exact R679 ancestry")
    if dependence != r679_report["source_layer_dependence"]:
        raise AssertionError("R681 source dependence is not exact R679 dependence")
    if ancestry["independent_epigraphic_witnesses_directly_inspected"] != 0:
        raise AssertionError("R681 independent-witness count changed")

    audit = {
        "round": ROUND,
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "question": (
            "Can R679's evidence-gated encoded ordinal lineation and review-only "
            "apparatus be exposed in an R680-preserving semantic-frame v3 interface?"
        ),
        "manifest": {
            "direct_inputs": copy.deepcopy(direct_manifest),
            "r679_science_recomputed": False,
            "generator": "analysis/r681_semantic_frame_v3.py",
            "python": platform.python_version(),
        },
        "population": {
            "records": len(edition["records"]),
            "physical_lines": line_counter,
            "structural_slots": slot_counter,
            "r664_alignment_events_including_source_only": len(all_events),
            "source_only_events": len(source_only_events),
        },
        "lineation_axis_migration": {
            "r679_r680_line_key_bijection": True,
            "line_keys": len(lines),
            "legacy_construct": "R678_PHYSICAL_LINE_PLACEMENT",
            "legacy_counts": dict(sorted(legacy_counts.items())),
            "active_construct": "R681_ENCODED_ORDINAL_LINEATION",
            "active_counts": dict(sorted(active_counts.items())),
            "evidence_class_counts": dict(sorted(evidence_counts.items())),
            "migration_class_counts": dict(sorted(migration_counts.items())),
            "construct_and_evidence_gate_high_to_medium": 151,
            "classification": (
                "CONSTRUCT_AND_EVIDENCE_GATE_MIGRATION_NOT_TRANSCRIPTION_OR_SEMANTIC_CHANGE"
            ),
            "active_physical_line_placement_fields": 0,
            "legacy_r678_interfaces": line_counter,
        },
        "r679_slot_review_overlay": {
            "rows": len(review_rows),
            "exact_r677_review_key_bijection": set(queue) == r677_review_keys,
            "review_class_counts": dict(sorted(review_class_counts.items())),
            "vs_suffix_candidate_rows": vs_review_rows,
            "identity_validation": {
                "role_matches": len(review_rows),
                "surface_matches": len(review_rows),
                "artifact_matches": len(review_rows),
                "ordered_r677_event_pair_matches": len(review_rows),
                "line_event_membership_matches": len(review_rows),
                "errors": 0,
            },
            "scope_counts": {
                "TRANSCRIPTION_OR_APPARATUS_REVIEW_ONLY": len(review_rows)
            },
            "automatic_changes": 0,
            "semantic_mutations": 0,
        },
        "r680_display_source_preservation": {
            "projection_sha256_before": before_display_hash,
            "projection_sha256_after": after_display_hash,
            "preserved_exactly": before_display == after_display,
            "linked_refs": len(linked_refs),
            "status_counts": dict(sorted(display_status.items())),
            "match_granularity_counts": dict(sorted(display_granularity.items())),
            "ordered_r664_event_match_kinds_preserved": True,
        },
        "source_layer_context": {
            "source_ancestry_exact_r679": ancestry == r679_report["source_ancestry"],
            "source_layer_dependence_exact_r679": dependence
            == r679_report["source_layer_dependence"],
            "aligned_layers_are_independent_epigraphic_witnesses": False,
            "independent_epigraphic_witnesses_directly_inspected": 0,
            "restricted_permutation_is_diagnostic_only": True,
            "restricted_permutation_feeds_line_confidence": False,
        },
        "other_axes_preservation": {
            "projection_sha256_before": before_other_axes_hash,
            "projection_sha256_after": after_other_axes_hash,
            "byte_equivalent": before_other_axes_hash == after_other_axes_hash,
        },
        "lexical_firewall": {
            "lexical_semantics_counts": dict(sorted(lexical_counts.items())),
            "typed_lexical_evidence_refs": lexical_refs,
        },
        "hypotheses": {
            "total": len(hypotheses),
            "enabled": sum(bool(item.get("enabled")) for item in hypotheses),
        },
        "reversible_gates": {
            "r680_augmented_sha256_before": base_hash,
            "r680_augmented_sha256_after_stripping_r681": restored_r680_hash,
            "r680_augmented_preserved": restored_r680_hash == base_hash,
            "r678_sha256_expected": expected_r678_hash,
            "r678_sha256_after_stripping_r681_and_display_refs": restored_r678_hash,
            "r678_preserved": restored_r678_hash == expected_r678_hash,
        },
        "outputs": {
            "lineation_migration_tsv": "reports/r681/lineation_axis_migration.tsv",
            "slot_review_tsv": "reports/r681/slot_review_overlay.tsv",
            "artifact_json": "artifacts/r681/semantic_frame_v3.json",
            "artifact_markdown": "artifacts/r681/semantic_frame_v3.md",
            "artifact_audit": "artifacts/r681/semantic_frame_v3.audit",
        },
        "invariants": {
            "r679_science_recomputed": False,
            "exact_line_key_bijection": set(lines) == edition_line_keys,
            "exact_slot_review_key_bijection": set(queue) == r677_review_keys,
            "all_r680_display_source_refs_preserved": before_display == after_display,
            "other_axes_byte_equivalent": before_other_axes_hash == after_other_axes_hash,
            "all_hypotheses_disabled": all(not item.get("enabled") for item in hypotheses),
            "lexical_semantics_all_none": lexical_counts == Counter({"NONE": 3913}),
            "lexical_evidence_refs_empty": lexical_refs == 0,
            "canonical_translation_write_attempts": 0,
            "source_write_attempts": 0,
            "semantic_mutations": 0,
            "translation_or_value_promotions": 0,
        },
        "claim_ceiling": [
            "Encoded ordinal lineation is an alignment-interface construct, not direct physical placement.",
            "The 151 HIGH-to-MEDIUM rows are a construct/evidence-gate migration, not a transcription or semantic change.",
            "R679 review annotations remain review-only and do not adopt aliases, parser candidates, or source readings.",
            "Aligned source layers are dependent computational layers, not independent epigraphic witnesses.",
            "No p-value contributes to a line-confidence label.",
            "No reading, sign value, gloss, grammar, attachment, translation, hypothesis, or language affiliation is promoted.",
        ],
    }
    return edition, audit, migration_rows, review_rows


def evaluate() -> tuple[
    dict[str, Any], dict[str, Any], list[dict[str, str]], list[dict[str, str]]
]:
    direct_manifest = require_pins()
    sentinel_before = sha256(CANONICAL_SENTINEL)
    r679_report = load_json(R679_REPORT)
    line_rows = load_tsv(R679_LINEATION)
    queue_rows = load_tsv(R679_QUEUE)
    r680 = load_module("r680_for_r681", R680_SCRIPT)
    r680_edition, r680_audit, r680_rows = r680.evaluate()
    if canonical_json_bytes(r680_audit) != R680_AUDIT.read_bytes():
        raise AssertionError("rebuilt R680 audit differs from pinned checked output")
    if r680.ledger_bytes(r680_rows) != R680_TSV.read_bytes():
        raise AssertionError("rebuilt R680 TSV differs from pinned checked output")
    edition, audit, migration_rows, review_rows = build_v3(
        r680_edition, r680_audit, r679_report, line_rows, queue_rows,
        direct_manifest, r680,
    )
    sentinel_after = sha256(CANONICAL_SENTINEL)
    if sentinel_after != sentinel_before:
        raise AssertionError("canonical translation changed during R681 evaluation")
    audit["canonical_translation_sentinel"] = {
        "path": "CORPUS_TRANSLATION.md",
        "sha256_before": sentinel_before,
        "sha256_after": sentinel_after,
        "unchanged": sentinel_before == sentinel_after,
    }
    return edition, audit, migration_rows, review_rows


def render_markdown(edition: dict[str, Any]) -> str:
    output = [
        "# Linear A evidence-first semantic-frame edition (R681)",
        "",
        "> This is not a translation or decipherment.",
        "> Encoded ordinal lineation is not direct physical placement.",
        "> Aligned source layers are not independent epigraphic witnesses.",
        "",
    ]
    for record in edition["records"]:
        output.extend((f"## {record['inscription_id']}", ""))
        for line in record["lines"]:
            output.append(
                f"- **Line {line['line_no']} diplomatic:** "
                f"`{line['diplomatic']['transliteration']}`"
            )
            output.append(f"  - evidence frame: `{line['evidence_first_rendering']}`")
            output.append(
                "  - confidence: " + ", ".join(
                    f"{axis}={label}" for axis, label in line["confidence"].items()
                )
            )
            reviews = [
                slot["r679_review"]["review_id"]
                for slot in line["structural_frame"]["slots"]
                if "r679_review" in slot
            ]
            if reviews:
                output.append("  - R679 transcription review: " + ", ".join(reviews))
        output.append("")
    return "\n".join(output)


def results_text(audit: dict[str, Any]) -> str:
    migration = audit["lineation_axis_migration"]
    reviews = audit["r679_slot_review_overlay"]
    display = audit["r680_display_source_preservation"]
    return "\n".join([
        "=" * 78,
        "R681 -- EVIDENCE-FIRST SEMANTIC-FRAME INTERFACE V3",
        "=" * 78,
        "",
        "Population: 1721 records / 3913 lines / 5290 slots.",
        f"Exact R679/R680 line-key bijection: {migration['line_keys']}/3913.",
        f"Legacy R678 physical-placement construct: {migration['legacy_counts']}.",
        f"Active encoded ordinal lineation: {migration['active_counts']}.",
        "Construct/evidence-gate HIGH-to-MEDIUM migrations: 151; semantic mutations: 0.",
        "Active physical_line_placement fields: 0; provenance-only legacy copies: 3913.",
        "",
        f"R679 slot reviews attached: {reviews['rows']}; exact R677-key bijection: PASS.",
        f"Review classes: {reviews['review_class_counts']}.",
        "All review annotations remain transcription/apparatus-review-only; automatic changes: 0.",
        "",
        f"R680 display-source refs preserved exactly: {display['linked_refs']}/897.",
        f"Display status: {display['status_counts']}.",
        f"Display match granularity: {display['match_granularity_counts']}.",
        "Other scientific axes byte-equivalent: PASS.",
        "R681 -> R680 augmented reversal: PASS; R681 -> R678 reversal: PASS.",
        "",
        "Source ancestry and dependence context copied exactly from checked R679 outputs.",
        "Independent epigraphic witnesses directly inspected: 0.",
        "Restricted-permutation p is diagnostic only and never feeds line confidence.",
        "Lexical semantics: NONE=3913; lexical evidence refs: 0.",
        "Hypotheses: 610 total / 0 enabled; events: 5045 / source-only: 73.",
        "Canonical/source writes: 0.",
        "",
        "No reading, value, gloss, grammar, attachment, translation, hypothesis,",
        "source transcription, or language affiliation was promoted or rewritten.",
        "=" * 78,
        "",
    ])


def write_reports(
    audit: dict[str, Any], migration_rows: Sequence[dict[str, str]],
    review_rows: Sequence[dict[str, str]],
) -> dict[str, str]:
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    audit_path = REPORT_ROOT / "semantic_frame_v3_audit.json"
    migration_path = REPORT_ROOT / "lineation_axis_migration.tsv"
    review_path = REPORT_ROOT / "slot_review_overlay.tsv"
    audit_path.write_bytes(canonical_json_bytes(audit))
    migration_path.write_bytes(tsv_bytes(migration_rows, LINE_MIGRATION_FIELDS))
    review_path.write_bytes(tsv_bytes(review_rows, SLOT_REVIEW_FIELDS))
    RESULTS_PATH.write_text(results_text(audit), encoding="utf-8", newline="\n")
    return {
        "audit": relative(audit_path),
        "lineation_migration": relative(migration_path),
        "slot_reviews": relative(review_path),
        "results": relative(RESULTS_PATH),
    }


def write_artifacts(edition: dict[str, Any], audit: dict[str, Any]) -> dict[str, str]:
    ARTIFACT_ROOT.mkdir(parents=True, exist_ok=True)
    json_path = ARTIFACT_ROOT / "semantic_frame_v3.json"
    markdown_path = ARTIFACT_ROOT / "semantic_frame_v3.md"
    audit_path = ARTIFACT_ROOT / "semantic_frame_v3.audit"
    json_path.write_bytes(canonical_json_bytes(edition))
    markdown_path.write_text(render_markdown(edition), encoding="utf-8", newline="\n")
    audit_path.write_bytes(canonical_json_bytes(audit))
    return {
        "artifact_json": relative(json_path),
        "artifact_markdown": relative(markdown_path),
        "artifact_audit": relative(audit_path),
    }


def generate(
    *, reports: bool = False, artifacts: bool = False,
) -> dict[str, Any]:
    input_hashes_before = {path: sha256(path) for path in PINNED_SHA256}
    sentinel_before = sha256(CANONICAL_SENTINEL)
    edition, audit, migration_rows, review_rows = evaluate()
    paths: dict[str, str] = {}
    if reports:
        paths.update(write_reports(audit, migration_rows, review_rows))
    if artifacts:
        paths.update(write_artifacts(edition, audit))
    if {path: sha256(path) for path in PINNED_SHA256} != input_hashes_before:
        raise AssertionError("an R681 source/input changed while writing outputs")
    if sha256(CANONICAL_SENTINEL) != sentinel_before:
        raise AssertionError("canonical translation changed while writing R681 outputs")
    return {
        "edition": edition,
        "audit": audit,
        "migration_rows": migration_rows,
        "review_rows": review_rows,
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
