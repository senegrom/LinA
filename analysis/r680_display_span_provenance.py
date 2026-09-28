#!/usr/bin/env python3
"""R680 -- typed display-to-diplomatic-span provenance.

Question
    Can every R678 display label on the 849 lines cleared by R674 be linked
    to exactly one diplomatic source span without treating that link as
    lexical evidence or changing any R678 scientific field?

Design
    Rebuild the pinned R678 edition in memory.  For the three display classes
    inherited from the R674 lexical-trigger audit, resolve one baseline token
    span per slot using explicit fixed, auditable rules: conventional catalogue
    token families, fixed operator tokens, exact token identity, compound-host
    inverse display normalization, or an explicit COMPONENT_OF relation.
    Repeated same-label spans are accepted only as an order-preserving
    slot/token bijection.  No fuzzy matching is permitted.

Firewall
    ``display_source_refs`` document renderer lineage.  They are never
    ``lexical_evidence_refs`` and do not establish a meaning, sign value,
    reading, grammar, attachment, translation, or language affiliation.
    Cross-layer comparisons are labelled ALIGNED_EXACT_SIGN_SEQUENCE,
    ALIGNED_BOUNDARY_SPAN_REVIEW, VARIANT_REVIEW, ALIGNED_OTHER_REVIEW,
    BASELINE_ONLY_NOT_ASSESSED, or NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED.

Deterministic; Python stdlib only.  R678 is an immutable input projection.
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
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


REPO = Path(__file__).resolve().parents[1]
R678_SCRIPT = REPO / "analysis/r678_semantic_frame_v2.py"
R678_REPORT = REPO / "reports/r678/semantic_frame_v2_audit.json"
R678_LEDGER = REPO / "reports/r678/interface_changes.tsv"
R664_REPORT = REPO / "reports/r664/source_critical_alignment.json"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"

DEFAULT_REPORT_ROOT = REPO / "reports/r680"
DEFAULT_RESULTS = REPO / "analysis/r680_display_span_provenance_results.txt"

ROUND = "r680"
SCHEMA_VERSION = "r680-1"
STATUS = "TYPED_DISPLAY_SPAN_PROVENANCE_NOT_LEXICAL_EVIDENCE"
BASELINE_PATH = "data/lineara.xyz/LinearAInscriptions.json"
RAW_BASELINE = REPO / BASELINE_PATH

PINNED_SHA256 = {
    R678_SCRIPT: "b2e4421f2f6b1c7e001b53789017d1e4c633ee2347dc8ad93bc0e3f2e7a05e5b",
    R678_REPORT: "fed4cbe7793c20d4c8988db212f2d5a812c8a7100218e4dd1fc84388e1a41859",
    R678_LEDGER: "fce05540af47f30e295d51f5636f54004175a7f85f70e06fe580da638aa2fbfa",
    R664_REPORT: "7311e5484c6654a0c33e4850308cbaa7646c8dcaafdb65163fa0dded185c63c5",
    RAW_BASELINE: "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660",
}

ELIGIBLE_DISPLAY_CLASSES = {
    "CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK",
    "FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME",
    "STRUCTURAL_CATEGORY_LABEL_NOT_LEXEME",
}

CONVENTIONAL_BASES = {
    "GRAIN": "GRA",
    "OIL": "OLE",
    "WINE": "VIN",
    "OLIVES": "OLIV",
    "FIGS": "NI",
    "CYPERUS": "CYP",
    "PERSONNEL": "VIR",
    "SHEEP": "OVI",
    "GOAT": "CAP",
    "CATTLE": "BOS",
    "PIG": "SUS",
}

OPERATOR_TOKENS = {
    "TOTAL": "KU-RO",
    "OWED/DEFICIT": "KI-RO",
    "GRAND-TOTAL": "PO-TO-KU-RO",
}

HOST_INVERSE_REPLACEMENTS = (
    ("AROMATICS", "AROM"),
    ("CYPERUS", "CYP"),
    ("OLIVES", "OLIV"),
    ("GRAIN", "GRA"),
    ("WINE", "VIN"),
    ("OIL", "OLE"),
    ("TA2", "TA₂"),
    ("PA3", "PA₃"),
)

COMPONENT_PREFIXES = ("occupation-class ", "head-count unit ")
BOUNDARY_OPERATIONS = {"JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"}
MATCH_KIND_FIELD = "_r680_match_kind"

LEDGER_FIELDS = (
    "provenance_id",
    "inscription_id",
    "line_no",
    "slot_index_1based",
    "role",
    "display_surface",
    "display_class",
    "mapping_rule",
    "span_relation",
    "resolution",
    "ordinal_in_group_1based",
    "group_size",
    "token_index_1based",
    "baseline_word_index_0based",
    "transliteration_token",
    "sign_token",
    "source_layer",
    "source_path",
    "r664_comparison_status",
    "r664_span_match_kind",
    "r664_event_match_kinds",
    "r664_source_pair_count",
    "r664_source_pairs",
    "r664_event_ids",
    "line_r664_event_count",
    "r678_sign_content",
    "r678_physical_line_placement",
    "lexical_evidence",
    "semantic_mutation",
)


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


def _relative(path: Path) -> str:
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
                f"input SHA-256 mismatch for {_relative(path)}: "
                f"expected {expected}, got {observed}"
            )
        manifest[_relative(path)] = {"sha256": observed}
    return manifest


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected object in {path}")
    return value


def r678_lexical_line_keys() -> set[tuple[str, str]]:
    """Read the exact R678 lexical-semantic change population."""
    with R678_LEDGER.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    lexical_rows = [row for row in rows if row.get("axis") == "lexical_semantics"]
    keys = {
        (str(row["inscription_id"]), str(row["line_no"]))
        for row in lexical_rows
    }
    if len(lexical_rows) != 849 or len(keys) != 849:
        raise AssertionError(
            "pinned R678 ledger does not contain 849 unique lexical-semantic line keys"
        )
    return keys


def event_map(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Index every nested R664 event without depending on report layout."""
    result: dict[str, dict[str, Any]] = {}

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            event_id = value.get("event_id")
            if isinstance(event_id, str):
                previous = result.setdefault(event_id, value)
                if previous != value:
                    raise ValueError(f"conflicting definitions for {event_id}")
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(report)
    if len(result) != 6324:
        raise AssertionError(f"unexpected R664 event population: {len(result)}")
    return result


def conventional_match(surface: str, token: str) -> bool:
    base = CONVENTIONAL_BASES[surface]
    if surface in {"OLIVES", "FIGS"}:
        return token == base
    # Catalogue tokens carry both ligature modifiers (``+...``) and series
    # suffixes such as ``VINb``/``CAPm``.  The frozen R678 population proves
    # the same-label slot/token cardinality below, so a prefix can never
    # silently select an extra span.
    return token.startswith(base)


def commodity_host(rendering: str) -> str:
    match = re.search(r"([^\s{}]+)\{commodity-slot\}", rendering)
    if match is None:
        raise ValueError("commodity-slot has no explicit host in legacy rendering")
    host = match.group(1)
    for display, diplomatic in HOST_INVERSE_REPLACEMENTS:
        host = host.replace(display, diplomatic)
    return host


def candidate_indices(
    line: dict[str, Any], slot: dict[str, Any]
) -> tuple[list[int], str, str]:
    """Return candidate token indexes, rule, and span relation."""
    tokens = [str(value) for value in line["diplomatic"]["transliteration_tokens"]]
    display_class = str(slot["display_class"])
    surface = str(slot["surface"])
    if display_class == "CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK":
        return (
            [index for index, token in enumerate(tokens) if conventional_match(surface, token)],
            "CONVENTIONAL_TOKEN_FAMILY",
            "WHOLE_TOKEN",
        )
    if display_class == "FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME":
        expected = OPERATOR_TOKENS.get(surface)
        if expected is None:
            raise ValueError(f"unregistered operator display surface: {surface}")
        return (
            [index for index, token in enumerate(tokens) if token == expected],
            "REGISTERED_OPERATOR_TOKEN",
            "WHOLE_TOKEN",
        )
    if surface == "commodity-slot":
        expected = commodity_host(
            str(line["legacy_r665_interface"]["functional_rendering"])
        )
        return (
            [index for index, token in enumerate(tokens) if token == expected],
            "HOST_TOKEN_INVERSE_DISPLAY_NORMALIZATION",
            "WHOLE_TOKEN",
        )
    if surface.startswith(COMPONENT_PREFIXES):
        component = surface.rsplit(" ", 1)[-1]
        return (
            [
                index for index, token in enumerate(tokens)
                if token.endswith("+" + component)
            ],
            "COMPOUND_COMPONENT_TOKEN",
            "COMPONENT_OF",
        )
    return (
        [index for index, token in enumerate(tokens) if token == surface],
        "EXACT_TOKEN_IDENTITY",
        "WHOLE_TOKEN",
    )


def relevant_events(
    line: dict[str, Any], token: str, events: dict[str, dict[str, Any]],
    *, inscription_id: str, baseline_word_index: int,
) -> list[dict[str, Any]]:
    """Return token-specific R664 events, preserving boundary-span matches.

    A whole-token match requires surface, document, and global word index.
    R664 JOIN/SPLIT events can instead align a multi-token baseline span to a
    different source boundary. If such a span contains the target reference,
    retain it as BOUNDARY_SPAN even though its aggregate surface cannot equal
    the individual token. Copies carry an R680-private match-kind marker; the
    pinned R664 event objects are never mutated.
    """
    result: list[dict[str, Any]] = []
    for event_id in line["diplomatic"]["source_critical_event_ids"]:
        if event_id not in events:
            raise ValueError(f"unknown R664 event ID: {event_id}")
        event = events[event_id]
        baseline_surface = event.get("baseline_surface")
        left_is_baseline = event.get("left_layer") == "lineara_baseline"
        right_is_baseline = event.get("right_layer") == "lineara_baseline"
        surface_matches = (
            baseline_surface == token
            or (left_is_baseline and event.get("left_surface") == token)
            or (right_is_baseline and event.get("right_surface") == token)
        )
        refs = event.get("baseline_refs")
        if not isinstance(refs, list):
            refs = (
                event.get("left_refs", []) if left_is_baseline
                else event.get("right_refs", []) if right_is_baseline
                else []
            )
        target_ref_matches = any(
            str(ref.get("doc", "")) == inscription_id
            and ref.get("word_index") == baseline_word_index
            for ref in refs if isinstance(ref, dict)
        )
        boundary_span_matches = (
            target_ref_matches
            and str(event.get("operation", "")) in BOUNDARY_OPERATIONS
            and len(refs) > 1
        )
        if boundary_span_matches or (surface_matches and target_ref_matches):
            matched = copy.copy(event)
            matched[MATCH_KIND_FIELD] = (
                "BOUNDARY_SPAN" if boundary_span_matches else "WHOLE_TOKEN"
            )
            result.append(matched)
    return result


def comparison_status(events: list[dict[str, Any]]) -> str:
    if not events:
        return "NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED"
    comparable = [
        event for event in events
        if str(event.get("operation", "")) != "BASELINE_ONLY"
    ]
    if not comparable:
        return "BASELINE_ONLY_NOT_ASSESSED"
    operations = {str(event.get("operation", "")) for event in comparable}
    grades = {str(event.get("evidence_grade", "")) for event in comparable}
    if operations & {"SIGN_SUBSTITUTION", "NONCOMPARABLE"} or grades & {
        "SIGN_CONFLICT", "NONCOMPARABLE",
    }:
        return "VARIANT_REVIEW"
    if any(
        event.get(MATCH_KIND_FIELD) == "BOUNDARY_SPAN"
        for event in comparable
    ):
        return "ALIGNED_BOUNDARY_SPAN_REVIEW"
    if grades == {"EXACT_SIGN_SEQUENCE"}:
        return "ALIGNED_EXACT_SIGN_SEQUENCE"
    return "ALIGNED_OTHER_REVIEW"


def event_match_kind(events: list[dict[str, Any]]) -> str:
    if not events:
        return "NONE"
    kinds = {str(event.get(MATCH_KIND_FIELD, "")) for event in events}
    if not kinds <= {"WHOLE_TOKEN", "BOUNDARY_SPAN"} or "" in kinds:
        raise AssertionError(f"unknown R680 event match kind: {sorted(kinds)}")
    if kinds == {"WHOLE_TOKEN", "BOUNDARY_SPAN"}:
        return "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN"
    return next(iter(kinds))


def strip_r680_fields(edition: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(edition)
    for record in result["records"]:
        for line in record["lines"]:
            for slot in line["structural_frame"]["slots"]:
                slot.pop("display_source_refs", None)
    return result


def _validate_r678_report(
    r678_audit: dict[str, Any], sentinel_hash: str
) -> None:
    observed = copy.deepcopy(r678_audit)
    observed["canonical_translation_sentinel"] = {
        "path": "CORPUS_TRANSLATION.md",
        "sha256_before": sentinel_hash,
        "sha256_after": sentinel_hash,
        "unchanged": True,
    }
    expected = load_json(R678_REPORT)
    if observed != expected:
        raise AssertionError("rebuilt R678 audit differs from the pinned report")


def build_overlay(
    r678_edition: dict[str, Any],
    r678_audit: dict[str, Any],
    events: dict[str, dict[str, Any]],
    raw_baseline: dict[str, Any],
    lexical_line_keys: set[tuple[str, str]],
    direct_manifest: dict[str, dict[str, str]],
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    before_hash = canonical_hash(r678_edition)
    edition = copy.deepcopy(r678_edition)
    rows: list[dict[str, str]] = []
    rule_counts: Counter[str] = Counter()
    relation_counts: Counter[str] = Counter()
    resolution_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    class_counts: Counter[str] = Counter()
    linked_line_keys: set[tuple[str, str]] = set()
    slot_total = 0
    eligible_total = 0

    for record in edition["records"]:
        rid = str(record["inscription_id"])
        baseline_word_offset = 0
        for line in record["lines"]:
            line_no = str(line["line_no"])
            tokens = [str(value) for value in line["diplomatic"]["transliteration_tokens"]]
            signs = [str(value) for value in line["diplomatic"]["sign_tokens"]]
            slots = line["structural_frame"]["slots"]
            for slot in slots:
                slot_total += 1
                slot["display_source_refs"] = []

            groups: dict[tuple[str, str, str], list[int]] = {}
            candidates_by_slot: dict[int, tuple[list[int], str, str]] = {}
            for slot_index, slot in enumerate(slots):
                display_class = str(slot["display_class"])
                if display_class not in ELIGIBLE_DISPLAY_CLASSES:
                    continue
                eligible_total += 1
                candidates, rule, relation = candidate_indices(line, slot)
                candidates_by_slot[slot_index] = (candidates, rule, relation)
                group_key = (display_class, str(slot["surface"]), rule)
                groups.setdefault(group_key, []).append(slot_index)

            for group_key, slot_indexes in groups.items():
                first_candidates, rule, relation = candidates_by_slot[slot_indexes[0]]
                if any(
                    candidates_by_slot[index] != (first_candidates, rule, relation)
                    for index in slot_indexes
                ):
                    raise AssertionError(f"non-identical candidate set within {rid}:{line_no} group")
                if len(first_candidates) != len(slot_indexes):
                    raise ValueError(
                        f"display span is not an exact slot/token bijection on {rid}:{line_no}: "
                        f"{group_key} has {len(slot_indexes)} slots and "
                        f"{len(first_candidates)} candidate tokens"
                    )
                resolution = "UNIQUE" if len(slot_indexes) == 1 else "ORDINAL_BIJECTION"
                for ordinal, (slot_index, token_index) in enumerate(
                    zip(slot_indexes, first_candidates), start=1
                ):
                    if len(tokens) != len(signs) or token_index >= len(signs):
                        raise ValueError(
                            f"eligible diplomatic token/sign span mismatch on {rid}:{line_no}"
                        )
                    slot = slots[slot_index]
                    token = tokens[token_index]
                    baseline_word_index = baseline_word_offset + token_index
                    matched_events = relevant_events(
                        line, token, events,
                        inscription_id=rid,
                        baseline_word_index=baseline_word_index,
                    )
                    status = comparison_status(matched_events)
                    match_kind = event_match_kind(matched_events)
                    event_match_kinds = [
                        str(event[MATCH_KIND_FIELD]) for event in matched_events
                    ]
                    source_pairs = sorted({
                        str(event["source_pair"])
                        for event in matched_events
                    })
                    if not source_pairs and matched_events:
                        raise AssertionError("R664 event is missing its source_pair")
                    raw_record = raw_baseline.get(rid)
                    if not isinstance(raw_record, dict):
                        raise AssertionError(f"missing raw baseline record: {rid}")
                    raw_tokens = raw_record.get("transliteratedWords")
                    if not isinstance(raw_tokens, list):
                        raise AssertionError(f"raw baseline token list missing: {rid}")
                    if (
                        baseline_word_index >= len(raw_tokens)
                        or str(raw_tokens[baseline_word_index]) != token
                    ):
                        raise AssertionError(
                            f"raw baseline token mismatch at {rid}:{baseline_word_index}: "
                            f"expected {token!r}"
                        )
                    provenance_id = f"R680-P{len(rows) + 1:06d}"
                    event_ids = [str(event["event_id"]) for event in matched_events]
                    ref = {
                        "provenance_id": provenance_id,
                        "kind": "DISPLAY_SOURCE_SPAN_NOT_LEXICAL_EVIDENCE",
                        "source_layer": "lineara_baseline",
                        "source_path": BASELINE_PATH,
                        "token_index_1based": token_index + 1,
                        "baseline_word_index_0based": baseline_word_index,
                        "transliteration_token": token,
                        "sign_token": signs[token_index],
                        "mapping_rule": rule,
                        "span_relation": relation,
                        "resolution": resolution,
                        "ordinal_in_group_1based": ordinal,
                        "group_size": len(slot_indexes),
                        "r664_comparison_status": status,
                        "r664_span_match_kind": match_kind,
                        "r664_event_match_kinds": event_match_kinds,
                        "r664_source_pair_count": len(source_pairs),
                        "r664_source_pairs": source_pairs,
                        "r664_event_ids": event_ids,
                        "lexical_evidence": False,
                        "semantic_mutation_allowed": False,
                    }
                    slot["display_source_refs"] = [ref]
                    row = {
                        "provenance_id": provenance_id,
                        "inscription_id": rid,
                        "line_no": line_no,
                        "slot_index_1based": str(slot_index + 1),
                        "role": str(slot["role"]),
                        "display_surface": str(slot["surface"]),
                        "display_class": str(slot["display_class"]),
                        "mapping_rule": rule,
                        "span_relation": relation,
                        "resolution": resolution,
                        "ordinal_in_group_1based": str(ordinal),
                        "group_size": str(len(slot_indexes)),
                        "token_index_1based": str(token_index + 1),
                        "baseline_word_index_0based": str(baseline_word_index),
                        "transliteration_token": token,
                        "sign_token": signs[token_index],
                        "source_layer": "lineara_baseline",
                        "source_path": BASELINE_PATH,
                        "r664_comparison_status": status,
                        "r664_span_match_kind": match_kind,
                        "r664_event_match_kinds": "|".join(event_match_kinds),
                        "r664_source_pair_count": str(len(source_pairs)),
                        "r664_source_pairs": "|".join(source_pairs),
                        "r664_event_ids": "|".join(event_ids),
                        "line_r664_event_count": str(len(
                            line["diplomatic"]["source_critical_event_ids"]
                        )),
                        "r678_sign_content": str(line["confidence"]["sign_content"]),
                        "r678_physical_line_placement": str(
                            line["confidence"]["physical_line_placement"]
                        ),
                        "lexical_evidence": "false",
                        "semantic_mutation": "false",
                    }
                    rows.append(row)
                    linked_line_keys.add((rid, line_no))
                    rule_counts[rule] += 1
                    relation_counts[relation] += 1
                    resolution_counts[resolution] += 1
                    status_counts[status] += 1
                    class_counts[str(slot["display_class"])] += 1
            # The pinned baseline stores a literal newline token between
            # physical lines, so R664's baseline ``word_index`` is the local
            # token index plus this cumulative offset.
            baseline_word_offset += len(tokens) + 1

    after_strip_hash = canonical_hash(strip_r680_fields(edition))
    augmented_hash = canonical_hash(edition)
    all_slots = [
        slot
        for record in edition["records"]
        for line in record["lines"]
        for slot in line["structural_frame"]["slots"]
    ]
    all_lines = [
        line for record in edition["records"] for line in record["lines"]
    ]
    hypotheses = [
        hypothesis for line in all_lines for hypothesis in line["hypotheses"]
    ]
    typed_refs = sum(
        len(slot.get("lexical_evidence_refs", [])) for slot in all_slots
    )
    display_refs = sum(
        len(slot.get("display_source_refs", [])) for slot in all_slots
    )
    line_level_event_slots = sum(
        int(int(row["line_r664_event_count"]) > 0) for row in rows
    )
    target_ref_event_slots = sum(
        int(bool(row["r664_event_ids"])) for row in rows
    )
    match_kind_counts = Counter(row["r664_span_match_kind"] for row in rows)
    pure_whole_token_event_slots = match_kind_counts["WHOLE_TOKEN"]
    pure_boundary_span_event_slots = match_kind_counts["BOUNDARY_SPAN"]
    mixed_event_slots = match_kind_counts["MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN"]
    any_whole_token_event_slots = pure_whole_token_event_slots + mixed_event_slots
    any_boundary_span_event_slots = pure_boundary_span_event_slots + mixed_event_slots
    if linked_line_keys != lexical_line_keys:
        missing = sorted(lexical_line_keys - linked_line_keys)
        extra = sorted(linked_line_keys - lexical_line_keys)
        raise AssertionError(
            f"R680/R678 lexical line-key mismatch: missing={missing[:3]}, extra={extra[:3]}"
        )

    span_groups: dict[tuple[str, str], list[dict[str, str]]] = {}
    for row in rows:
        key = (row["inscription_id"], row["baseline_word_index_0based"])
        span_groups.setdefault(key, []).append(row)
    shared_span_groups = {
        key: group for key, group in span_groups.items() if len(group) > 1
    }
    intended_shared_spans = 0
    for key, group in shared_span_groups.items():
        valid = (
            len(group) == 2
            and {row["span_relation"] for row in group}
            == {"WHOLE_TOKEN", "COMPONENT_OF"}
            and sum(
                row["display_surface"] == "PERSONNEL"
                and row["span_relation"] == "WHOLE_TOKEN"
                for row in group
            ) == 1
            and sum(
                row["mapping_rule"] == "COMPOUND_COMPONENT_TOKEN"
                and row["span_relation"] == "COMPONENT_OF"
                for row in group
            ) == 1
        )
        if not valid:
            raise AssertionError(f"unregistered shared source span: {key}, {group}")
        intended_shared_spans += 1

    exact_pair_counts = Counter(
        int(row["r664_source_pair_count"])
        for row in rows
        if row["r664_comparison_status"] == "ALIGNED_EXACT_SIGN_SEQUENCE"
    )

    expected_rules = {
        "COMPOUND_COMPONENT_TOKEN": 9,
        "CONVENTIONAL_TOKEN_FAMILY": 546,
        "EXACT_TOKEN_IDENTITY": 259,
        "HOST_TOKEN_INVERSE_DISPLAY_NORMALIZATION": 28,
        "REGISTERED_OPERATOR_TOKEN": 55,
    }
    if dict(rule_counts) != expected_rules:
        raise AssertionError(f"unexpected mapping-rule counts: {rule_counts}")
    if slot_total != 5290 or eligible_total != 897 or display_refs != 897:
        raise AssertionError(
            f"unexpected R680 coverage: slots={slot_total}, eligible={eligible_total}, "
            f"refs={display_refs}"
        )
    if len(linked_line_keys) != 849:
        raise AssertionError(f"display provenance does not cover 849 lines: {len(linked_line_keys)}")
    if before_hash != after_strip_hash:
        raise AssertionError("R680 changed the R678 projection")
    if typed_refs != 0:
        raise AssertionError("display provenance leaked into lexical evidence")
    if any(line["confidence"]["lexical_semantics"] != "NONE" for line in all_lines):
        raise AssertionError("R680 changed lexical confidence")
    if any(hypothesis.get("enabled") for hypothesis in hypotheses):
        raise AssertionError("R680 enabled a hypothesis")
    expected_statuses = {
        "ALIGNED_BOUNDARY_SPAN_REVIEW": 3,
        "ALIGNED_EXACT_SIGN_SEQUENCE": 91,
        "BASELINE_ONLY_NOT_ASSESSED": 662,
        "NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED": 93,
        "VARIANT_REVIEW": 48,
    }
    if dict(status_counts) != expected_statuses:
        raise AssertionError(f"unexpected R664 status counts: {status_counts}")
    if (
        target_ref_event_slots != 804
        or dict(match_kind_counts) != {
            "BOUNDARY_SPAN": 3,
            "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN": 1,
            "NONE": 93,
            "WHOLE_TOKEN": 800,
        }
        or any_whole_token_event_slots != 801
        or any_boundary_span_event_slots != 4
        or line_level_event_slots != 804
    ):
        raise AssertionError(
            f"unexpected target-ref event granularity: {match_kind_counts}"
        )
    if intended_shared_spans != 9 or len(span_groups) != 888:
        raise AssertionError(
            f"unexpected source-span sharing: {intended_shared_spans}, {len(span_groups)}"
        )
    if dict(exact_pair_counts) != {1: 2, 2: 89}:
        raise AssertionError(
            f"unexpected exact-status source-pair support: {exact_pair_counts}"
        )

    audit = {
        "round": ROUND,
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "question": (
            "Can every relevant R678 display label be linked to exactly one diplomatic "
            "source span without creating lexical evidence or changing R678?"
        ),
        "manifest": {
            "direct_inputs": direct_manifest,
            "r678_transitive_manifest": copy.deepcopy(r678_audit["manifest"]),
            "python": platform.python_version(),
            "generator": "analysis/r680_display_span_provenance.py",
        },
        "population": {
            "records": len(edition["records"]),
            "physical_lines": len(all_lines),
            "structural_slots": slot_total,
            "r674_cleared_lines": 849,
            "eligible_display_slots": eligible_total,
        },
        "coverage": {
            "linked_slots": display_refs,
            "linked_lines": len(linked_line_keys),
            "unlinked_eligible_slots": eligible_total - display_refs,
            "refs_per_linked_slot": {"ONE": display_refs},
            "display_class_counts": dict(sorted(class_counts.items())),
            "mapping_rule_counts": dict(sorted(rule_counts.items())),
            "span_relation_counts": dict(sorted(relation_counts.items())),
            "resolution_counts": dict(sorted(resolution_counts.items())),
            "r678_lexical_line_keys": len(lexical_line_keys),
            "r678_lexical_line_keys_match_exactly": linked_line_keys == lexical_line_keys,
            "raw_baseline_token_matches": len(rows),
            "raw_baseline_token_mismatches": 0,
            "distinct_source_spans": len(span_groups),
            "shared_source_spans": len(shared_span_groups),
            "intended_personnel_component_shared_spans": intended_shared_spans,
            "other_shared_source_spans": len(shared_span_groups) - intended_shared_spans,
        },
        "source_comparison": {
            "status_counts": dict(sorted(status_counts.items())),
            "exact_status_source_pair_count_distribution": {
                str(key): value for key, value in sorted(exact_pair_counts.items())
            },
            "line_level_event_id_slots_retired_as_status_endpoint": line_level_event_slots,
            "target_ref_event_slots": target_ref_event_slots,
            "exclusive_match_kind_counts": dict(sorted(match_kind_counts.items())),
            "pure_whole_token_event_slots": pure_whole_token_event_slots,
            "pure_boundary_span_event_slots": pure_boundary_span_event_slots,
            "mixed_whole_token_and_boundary_span_event_slots": mixed_event_slots,
            "any_whole_token_event_slots": any_whole_token_event_slots,
            "any_boundary_span_event_slots": any_boundary_span_event_slots,
            "no_line_event_slots": eligible_total - line_level_event_slots,
            "line_events_but_no_target_ref_match_slots": (
                line_level_event_slots - target_ref_event_slots
            ),
            "line_level_presence_is_not_token_specific": True,
            "policy": (
                "whole-token R664 comparisons require exact baseline surface, document, and "
                "baseline word index; JOIN/SPLIT comparisons may match a target reference inside "
                "a multi-token baseline span and remain ALIGNED_BOUNDARY_SPAN_REVIEW, never "
                "whole-token exact; explicit BASELINE_ONLY and no token-level comparison are "
                "separate not-assessed statuses; mixed whole-token/boundary event sets remain "
                "explicit; sign conflict/substitution controls their VARIANT_REVIEW status"
            ),
            "aligned_layers_are_not_independent_epigraphic_witnesses": True,
        },
        "lexical_firewall": {
            "typed_lexical_evidence_refs": typed_refs,
            "lexical_semantics_counts": dict(sorted(Counter(
                str(line["confidence"]["lexical_semantics"]) for line in all_lines
            ).items())),
            "display_refs_count_as_lexical_evidence": False,
        },
        "hypotheses": {
            "total": len(hypotheses),
            "enabled": sum(bool(hypothesis.get("enabled")) for hypothesis in hypotheses),
        },
        "r678_additive_projection": {
            "r678_sha256_before": before_hash,
            "r680_augmented_sha256": augmented_hash,
            "r678_sha256_after_removing_r680_fields": after_strip_hash,
            "preserved": before_hash == after_strip_hash,
            "removed_field": "slot.display_source_refs",
        },
        "invariants": {
            "r678_projection_preserved": before_hash == after_strip_hash,
            "exactly_one_ref_per_linked_slot": display_refs == eligible_total,
            "all_eligible_slots_linked": display_refs == eligible_total,
            "all_849_cleared_lines_covered": len(linked_line_keys) == 849,
            "r678_lexical_line_keys_match_exactly": linked_line_keys == lexical_line_keys,
            "all_display_spans_match_raw_baseline_tokens": len(rows) == 897,
            "only_intended_source_span_sharing": (
                intended_shared_spans == 9
                and len(shared_span_groups) == intended_shared_spans
            ),
            "exact_status_pair_count_is_89_two_plus_2_one": (
                dict(exact_pair_counts) == {1: 2, 2: 89}
            ),
            "event_match_granularity_is_explicit": dict(match_kind_counts) == {
                "BOUNDARY_SPAN": 3,
                "MIXED_WHOLE_TOKEN_AND_BOUNDARY_SPAN": 1,
                "NONE": 93,
                "WHOLE_TOKEN": 800,
            },
            "lexical_semantics_all_none": all(
                line["confidence"]["lexical_semantics"] == "NONE" for line in all_lines
            ),
            "lexical_evidence_refs_remain_empty": typed_refs == 0,
            "all_hypotheses_disabled": all(
                not hypothesis.get("enabled") for hypothesis in hypotheses
            ),
            "semantic_mutations": 0,
            "canonical_translation_write_attempts": 0,
        },
        "claim_ceiling": [
            "A display source reference proves only which pinned diplomatic token span a renderer label came from.",
            "It does not prove that a conventional English catalogue label is a lexeme, meaning, or sign value.",
            "R664 exact status is agreement among aligned source layers, not independent epigraphic confirmation.",
            "No reading, gloss, grammar, attachment, translation, hypothesis, or language affiliation is promoted.",
        ],
    }
    return edition, audit, rows


def evaluate() -> tuple[dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    direct_manifest = require_pins()
    sentinel_hash = sha256(CANONICAL_SENTINEL)
    r678 = load_module("r678_for_r680", R678_SCRIPT)
    r678_edition, r678_audit, _ = r678.evaluate(include_r677=True)
    _validate_r678_report(r678_audit, sentinel_hash)
    events = event_map(load_json(R664_REPORT))
    raw_baseline = load_json(RAW_BASELINE)
    lexical_line_keys = r678_lexical_line_keys()
    edition, audit, rows = build_overlay(
        r678_edition, r678_audit, events, raw_baseline,
        lexical_line_keys, direct_manifest,
    )
    if sha256(CANONICAL_SENTINEL) != sentinel_hash:
        raise AssertionError("canonical translation changed during R680 evaluation")
    audit["canonical_translation_sentinel"] = {
        "path": "CORPUS_TRANSLATION.md",
        "sha256_before": sentinel_hash,
        "sha256_after": sentinel_hash,
        "unchanged": True,
    }
    return edition, audit, rows


def ledger_bytes(rows: list[dict[str, str]]) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, delimiter="\t", fieldnames=LEDGER_FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def results_text(audit: dict[str, Any]) -> str:
    coverage = audit["coverage"]
    source = audit["source_comparison"]
    return "\n".join([
        "=" * 78,
        "R680 -- TYPED DISPLAY-TO-DIPLOMATIC-SPAN PROVENANCE",
        "=" * 78,
        "",
        "Population: 1721 records / 3913 physical lines / 5290 slots.",
        "R674-cleared lines: 849.",
        f"Eligible display slots: {audit['population']['eligible_display_slots']}.",
        f"Exactly linked slots: {coverage['linked_slots']}; unlinked: {coverage['unlinked_eligible_slots']}.",
        f"Linked lines: {coverage['linked_lines']}.",
        "",
        "Mapping rules: " + ", ".join(
            f"{key}={value}" for key, value in coverage["mapping_rule_counts"].items()
        ) + ".",
        "Span relations: " + ", ".join(
            f"{key}={value}" for key, value in coverage["span_relation_counts"].items()
        ) + ".",
        "Resolution: " + ", ".join(
            f"{key}={value}" for key, value in coverage["resolution_counts"].items()
        ) + ".",
        "",
        "Target-ref-aware R664 status: " + ", ".join(
            f"{key}={value}" for key, value in source["status_counts"].items()
        ) + ".",
        (
            "Line-level event-ID presence (retired as non-token-specific): "
            f"{source['line_level_event_id_slots_retired_as_status_endpoint']}; "
            f"target-ref-aware events: {source['target_ref_event_slots']} "
            f"(pure whole-token {source['pure_whole_token_event_slots']}; "
            f"pure boundary-span {source['pure_boundary_span_event_slots']}; "
            "mixed whole-token + boundary-span "
            f"{source['mixed_whole_token_and_boundary_span_event_slots']}; "
            f"overlapping any-whole {source['any_whole_token_event_slots']}; "
            f"any-boundary {source['any_boundary_span_event_slots']}); "
            f"no line event: {source['no_line_event_slots']}; "
            "line event but no target-ref match: "
            f"{source['line_events_but_no_target_ref_match_slots']}."
        ),
        (
            "Exact whole-token rows by available aligned source pairs: "
            f"one={source['exact_status_source_pair_count_distribution']['1']}; "
            f"two={source['exact_status_source_pair_count_distribution']['2']}."
        ),
        (
            "Pinned-key checks: R678 lexical lines=849/849; raw baseline tokens=897/897; "
            "source spans=888 with exactly 9 intended PERSONNEL/component shares."
        ),
        "Explicit baseline-only and no token comparison both mean not assessed; variant rows remain review-only.",
        "Aligned source layers are not independent epigraphic witnesses.",
        "",
        "Lexical evidence references: 0.",
        "Lexical semantics: NONE=3913.",
        "Hypotheses: 610 total / 0 enabled.",
        "R678 additive projection preserved: PASS.",
        "Canonical CORPUS_TRANSLATION.md writes: 0.",
        "",
        "No reading, value, gloss, grammar, cross-line attachment, translation,",
        "hypothesis, canonical file, or language affiliation was promoted or rewritten.",
        "=" * 78,
        "",
    ])


def write_reports(
    audit: dict[str, Any], rows: list[dict[str, str]],
    *, report_root: Path = DEFAULT_REPORT_ROOT,
    results_path: Path = DEFAULT_RESULTS,
) -> dict[str, str]:
    report_root.mkdir(parents=True, exist_ok=True)
    audit_path = report_root / "display_span_provenance_audit.json"
    ledger_path = report_root / "display_span_provenance.tsv"
    audit_path.write_bytes(canonical_json_bytes(audit))
    ledger_path.write_bytes(ledger_bytes(rows))
    results_path.write_text(results_text(audit), encoding="utf-8", newline="\n")
    return {
        "audit": _relative(audit_path),
        "ledger": _relative(ledger_path),
        "results": _relative(results_path),
    }


def generate(*, write: bool = False) -> dict[str, Any]:
    before = sha256(CANONICAL_SENTINEL)
    edition, audit, rows = evaluate()
    paths: dict[str, str] = {}
    if write:
        paths = write_reports(audit, rows)
    if sha256(CANONICAL_SENTINEL) != before:
        raise AssertionError("canonical translation changed while writing R680 reports")
    return {"edition": edition, "audit": audit, "rows": rows, "paths": paths}


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write-reports", action="store_true",
        help="refresh the checked compact audit, full provenance TSV, and results text",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(write=args.write_reports)
    print(results_text(result["audit"]), end="")
    for key, path in result["paths"].items():
        print(f"wrote {key}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
