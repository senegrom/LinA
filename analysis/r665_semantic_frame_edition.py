#!/usr/bin/env python3
"""R665 -- scope-safe semantic-frame edition (deterministic rendering round).

QUESTION
    Can the frozen R653 best-effort English payload be exposed without turning
    structural roles, carried headings, or legacy lexical proposals into
    unmarked translation claims?

TARGET POPULATION AND UNIT
    Every line of every record in the frozen 1,721-record R653 interpretive
    payload.  The transformation unit is an inscription line; counts are
    descriptive and are not treated as independent observations.

DECLARED INPUTS
    * data/interpretive/r653_interpretive_records.json, normalized JSON SHA-256
      4059b7a1e7435b60c8a4a3e445e85dd5a90158e3adeebc41525732db64626823.
    * data/lineara.xyz/LinearAInscriptions.json, normalized JSON SHA-256
      cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660.
      Diplomatic transliteration is split from each record's
      ``transliteratedWords`` at physical-line newline tokens.
    * reports/r664/source_critical_alignment.json, when present.  Its byte hash
      is reported at run time; R665 copies matched source-critical evidence but
      does not adjudicate it.

OUTPUT AND INVARIANTS
    The rebuild-only edition contains, for every source line, separate
    diplomatic/source text, a structural frame, a conservative paraphrase,
    hypotheses[], and five confidence axes.  The canonical
    CORPUS_TRANSLATION.md is never opened for writing.  ENTITY/HEADING is the
    default entity label.  Legacy carried-heading language and speculative
    lexical proposals are hypotheses and are disabled by default.

SCIENTIFIC-CHECKLIST DISPOSITIONS
    This is a deterministic edition/rendering round, not an inferential test:
    there is no directional statistic, null, simulation, multiple testing, or
    discovery/holdout split.  Damage, uncertain signs, ligatures, numerals and
    dividers remain verbatim in the diplomatic field and lower only declared
    confidence axes.  All registers and supports are included.  There is no
    random seed; Python >=3.10 and schema r665-1 are recorded in the manifest.

CLAIM-PROMOTION RULE
    No claim can be promoted.  R665 neither changes inherited grades nor maps
    OPAQUE -> FUNCTION or FUNCTION -> READ.  It only makes inherited claims and
    uncertainties more explicit.

Default invocation:
    python analysis/r665_semantic_frame_edition.py

Generated full-corpus artefacts are written below artifacts/r665/.  Pass
--write-reports to refresh the small deterministic audit files under
reports/r665/.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import platform
import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


REPO = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = REPO / "data/interpretive/r653_interpretive_records.json"
DEFAULT_BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
DEFAULT_ALIGNMENT = REPO / "reports/r664/source_critical_alignment.json"
DEFAULT_ARTIFACT_ROOT = REPO / "artifacts/r665"
DEFAULT_REPORT_ROOT = REPO / "reports/r665"
SOURCE_NORMALIZED_SHA256 = "4059b7a1e7435b60c8a4a3e445e85dd5a90158e3adeebc41525732db64626823"
BASELINE_NORMALIZED_SHA256 = "cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660"
SCHEMA_VERSION = "r665-1"
AXIS_VALUES = {"HIGH", "MEDIUM", "LOW", "NONE", "NOT_APPLICABLE"}

_BRACE_RE = re.compile(r"\{([^{}]+)\}")
_OPAQUE_RE = re.compile(r"\[\[([^\]]*)\]\]")
_NUMBER_RE = re.compile(
    r"(?<![\w])(?:≈\s*)?(?:[A-Z][A-Z0-9]*(?:\+[A-Z0-9]+)*)"
    r"\[(?:ed\.[^\]]+|fraction)\]"
    r"|(?<![\w*])(?:≈\s*)?(?:\d+(?:\s+\d+/\d+)?|\d+/\d+)(?![\w])"
)
_LEGACY_ENTITY_RE = re.compile(r"\{PN(?P<qual>[^:}]*)\s*:\s*(?P<value>[^}|]+)(?P<cite>\s*\|[^}]*)?\}")
_LINE_NUMBER_RE = re.compile(r"\d+")

SEMANTIC_MARKERS: dict[str, str] = {
    "GRAND-TOTAL": "OPERATOR",
    "TOTAL": "OPERATOR",
    "OWED/DEFICIT": "OPERATOR",
    "DEFICIT": "OPERATOR",
    "GRAIN": "COMMODITY/CATEGORY",
    "OIL": "COMMODITY/CATEGORY",
    "WINE": "COMMODITY/CATEGORY",
    "OLIVES": "COMMODITY/CATEGORY",
    "FIGS": "COMMODITY/CATEGORY",
    "CYPERUS": "COMMODITY/CATEGORY",
    "PERSONNEL": "PERSONNEL",
    "SHEEP": "LIVESTOCK",
    "GOAT": "LIVESTOCK",
    "CATTLE": "LIVESTOCK",
    "PIG": "LIVESTOCK",
}


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _canonical_json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def load_source(path: Path, *, require_pin: bool = True) -> tuple[dict[str, Any], dict[str, str]]:
    """Load R653, accepting harmless trailing whitespace but pinning its JSON value."""
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8"))
    normalized = _canonical_json_bytes(obj)
    normalized_sha = _sha256(normalized)
    if require_pin and normalized_sha != SOURCE_NORMALIZED_SHA256:
        raise ValueError(
            "R653 normalized JSON SHA-256 mismatch: "
            f"expected {SOURCE_NORMALIZED_SHA256}, got {normalized_sha}"
        )
    return obj, {
        "path": str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
        "byte_sha256": _sha256(raw),
        "normalized_json_sha256": normalized_sha,
    }


def load_baseline(path: Path, *, require_pin: bool = True) -> tuple[dict[str, Any], dict[str, str]]:
    """Load the 1,721-record baseline that supplies real transliteration lines."""
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8"))
    normalized_sha = _sha256(_canonical_json_bytes(obj))
    if require_pin and normalized_sha != BASELINE_NORMALIZED_SHA256:
        raise ValueError(
            "baseline normalized JSON SHA-256 mismatch: "
            f"expected {BASELINE_NORMALIZED_SHA256}, got {normalized_sha}"
        )
    return obj, {
        "path": str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
        "byte_sha256": _sha256(raw),
        "normalized_json_sha256": normalized_sha,
    }


def _split_physical_lines(tokens: Any) -> tuple[list[list[str]], int]:
    """Split a lineara.xyz token stream; ignore only a terminal empty line."""
    lines: list[list[str]] = [[]]
    for token in tokens or []:
        if token == "\n":
            lines.append([])
        else:
            lines[-1].append(str(token))
    dropped = int(len(lines) > 1 and not lines[-1])
    if dropped:
        lines.pop()
    return lines, dropped


def baseline_lines(record: dict[str, Any]) -> tuple[list[dict[str, Any]], int]:
    transliterations, dropped_a = _split_physical_lines(record.get("transliteratedWords", []))
    signs, dropped_b = _split_physical_lines(record.get("words", []))
    if len(signs) != len(transliterations):
        raise ValueError(
            f"baseline {record.get('name', '<unknown>')}: words/transliteratedWords line mismatch "
            f"({len(signs)} != {len(transliterations)})"
        )
    return [
        {
            "transliteration_tokens": trans,
            "transliteration": " ".join(trans),
            "sign_tokens": signs[i],
            "signs": " ".join(signs[i]),
        }
        for i, trans in enumerate(transliterations)
    ], max(dropped_a, dropped_b)


def _normalize_entity_labels(text: str) -> tuple[str, int]:
    count = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal count
        count += 1
        qualifier = match.group("qual").strip()
        qualifier = f" ({qualifier})" if qualifier else ""
        cite = match.group("cite") or ""
        return f"{{ENTITY/HEADING{qualifier}: {match.group('value').strip()}{cite}}}"

    return _LEGACY_ENTITY_RE.sub(repl, text), count


def _line_number(value: Any) -> int | None:
    if isinstance(value, int):
        return value
    if value is None:
        return None
    match = _LINE_NUMBER_RE.search(str(value))
    return int(match.group()) if match else None


def _record_id(entry: dict[str, Any], inherited: str | None = None) -> str | None:
    for key in ("record_id", "inscription_id", "document_id", "object_id", "doc", "id"):
        value = entry.get(key)
        if isinstance(value, str) and value:
            return value
    return inherited


def _string_ids(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(item) for item in value if isinstance(item, (str, int))]
    return []


def _baseline_ref_keys(ref: Any, inherited_ids: list[str]) -> list[tuple[str, int | None]]:
    if isinstance(ref, dict):
        rid = _record_id(ref)
        ids = [rid] if rid else inherited_ids
        line_no = _line_number(
            ref.get("line_no", ref.get("line", ref.get("physical_line", ref.get("locus"))))
        )
        return [(item, line_no) for item in ids]
    if isinstance(ref, str):
        # R664 references may be `HT9a:8`, `HT9a line 8`, or token-only refs.
        match = re.match(r"^([A-Za-z]+[A-Za-z0-9+]*)(?:\s+(?:line\s*)?|[:./#])?(\d+)?", ref)
        if match:
            rid, line = match.groups()
            return [(rid, int(line) if line else None)]
    return [(rid, None) for rid in inherited_ids]


def alignment_index(obj: Any) -> dict[tuple[str, int | None], list[dict[str, Any]]]:
    """Index common r664-style containers without discarding any matched entry.

    The recursive reader intentionally accepts a narrow set of record/locus
    container names.  It will not reinterpret witness rows as line decisions.
    """
    found: dict[tuple[str, int | None], list[dict[str, Any]]] = {}
    seen_objects: set[int] = set()

    # R664 schema 1.1: only `documents[].alignments[]` is baseline evidence.
    # `source_change_alignments` compares two SigLA releases and must not be
    # mistaken for a baseline witness. Stable non-sensitive exact matches are
    # copied as compact concordance records; every non-EXACT or
    # variant-sensitive event is copied losslessly.
    if isinstance(obj, dict) and isinstance(obj.get("documents"), list):
        for document in obj["documents"]:
            if not isinstance(document, dict):
                continue
            inherited_ids = _string_ids(document.get("baseline_ids"))
            if not inherited_ids and isinstance(document.get("artifact_id"), str):
                inherited_ids = [document["artifact_id"]]
            for entry in document.get("alignments", []) or []:
                if not isinstance(entry, dict):
                    continue
                stable_exact = (
                    entry.get("operation") == "EXACT"
                    and not entry.get("variant_sensitive", False)
                )
                refs = entry.get("baseline_refs") or []
                keys: list[tuple[str, int | None]] = []
                for ref in refs:
                    keys.extend(_baseline_ref_keys(ref, inherited_ids))
                if not keys:
                    keys = [(rid, None) for rid in inherited_ids]
                if stable_exact:
                    payload = {
                        "event_id": entry.get("event_id"),
                        "artifact_id": entry.get("artifact_id"),
                        "operation": "EXACT",
                        "evidence_grade": entry.get("evidence_grade"),
                        "line_relation": entry.get("line_relation"),
                        "damage": entry.get("damage"),
                        "variant_sensitive": False,
                        "baseline_surface": entry.get("baseline_surface"),
                        "source_surface": entry.get("source_surface"),
                        "baseline_refs": copy.deepcopy(entry.get("baseline_refs", [])),
                        "stable_exact_summary": True,
                    }
                else:
                    payload = copy.deepcopy(entry)
                for key in dict.fromkeys(keys):
                    found.setdefault(key, []).append(payload)
        return found

    def add(entry: dict[str, Any], inherited_ids: list[str]) -> None:
        rid = _record_id(entry, inherited_ids[0] if inherited_ids else None)
        local_ids = _string_ids(entry.get("baseline_ids"))
        artifact_id = entry.get("artifact_id")
        if not local_ids and isinstance(artifact_id, str):
            local_ids = [artifact_id]
        if not local_ids and rid:
            local_ids = [rid]
        if not local_ids:
            local_ids = inherited_ids
        locus_keys = {
            "baseline", "preferred", "selected", "consensus", "variants",
            "witnesses", "source_readings", "status", "decision_class",
            "alignment_status", "invariant", "locus",
            "surfaces", "evidence_grade", "event_id", "baseline_refs",
            "variant_sensitive",
        }
        is_locus = any(key in entry for key in locus_keys)
        if local_ids and is_locus:
            payload = copy.deepcopy(entry)
            refs = entry.get("baseline_refs")
            keys: list[tuple[str, int | None]] = []
            if isinstance(refs, list) and refs:
                for ref in refs:
                    keys.extend(_baseline_ref_keys(ref, local_ids))
            if not keys:
                line_no = _line_number(
                    entry.get("line_no", entry.get("line", entry.get("physical_line")))
                )
                keys = [(item, line_no) for item in local_ids]
            for key in dict.fromkeys(keys):
                found.setdefault(key, []).append(payload)

        object_id = id(entry)
        if object_id in seen_objects:
            return
        seen_objects.add(object_id)
        next_ids = local_ids or inherited_ids
        for key in ("documents", "alignments", "loci", "entries", "decisions", "records", "lines"):
            value = entry.get(key)
            if isinstance(value, list):
                for child in value:
                    if isinstance(child, dict):
                        add(child, next_ids)
            elif isinstance(value, dict):
                for map_key, child in value.items():
                    if isinstance(child, dict):
                        add(child, next_ids or [str(map_key)])
                    elif isinstance(child, list):
                        for item in child:
                            if isinstance(item, dict):
                                add(item, next_ids or [str(map_key)])

    if isinstance(obj, dict):
        add(obj, [])
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, dict):
                add(item, [])
    return found


def load_alignment(path: Path | None) -> tuple[dict[tuple[str, int | None], list[dict[str, Any]]], dict[str, Any]]:
    if path is None or not path.is_file():
        return {}, {"status": "NOT_AVAILABLE", "path": str(path) if path else None}
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8"))
    index = alignment_index(obj)
    total_events = sum(
        len(doc.get("alignments", []) or [])
        for doc in obj.get("documents", [])
        if isinstance(doc, dict)
    ) if isinstance(obj, dict) else None
    retained_events = len({
        event.get("event_id", id(event))
        for events in index.values() for event in events
    })
    return index, {
        "status": "LOADED",
        "path": str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
        "byte_sha256": _sha256(raw),
        "indexed_loci": sum(len(v) for v in index.values()),
        "indexed_keys": len(index),
        "baseline_alignment_events_total": total_events,
        "retained_alignment_events": retained_events,
        "stable_exact_events_compacted": len({
            event.get("event_id") for events in index.values() for event in events
            if event.get("stable_exact_summary")
        }),
    }


def _alignment_for(
    index: dict[tuple[str, int | None], list[dict[str, Any]]], rid: str, line_no: int | None
) -> list[dict[str, Any]]:
    return copy.deepcopy(index.get((rid, line_no), []))


def _role_for_brace(body: str) -> tuple[str, str, str | None]:
    core, _, citation = body.partition("|")
    label, sep, value = core.partition(":")
    label_l = label.strip().lower()
    value = value.strip() if sep else label.strip()
    if label_l.startswith("entity/heading") or label_l.startswith("pn"):
        role = "ENTITY/HEADING"
    elif "toponym" in label_l or "dedicant" in label_l or "who" in label_l:
        role = "ENTITY/HEADING"
    elif "commodity" in label_l or "what" in label_l or "label-sign" in label_l:
        role = "COMMODITY/CATEGORY"
    elif "measure-unit" in label_l or "count-unit" in label_l or "head-count" in label_l:
        role = "UNIT"
    elif "total" in label_l or "operator" in label_l or "header" in label_l:
        role = "OPERATOR/HEADING"
    elif "classifier" in label_l or "class" in label_l:
        role = "CLASSIFIER"
    elif "ligature" in label_l or "siglum" in label_l:
        role = "LIGATURE/SIGLUM"
    else:
        role = "FUNCTION"
    return role, value, citation.strip() or None


def extract_slots(rendering: str) -> list[dict[str, Any]]:
    """Extract only roles explicitly visible in the inherited functional line."""
    slots: list[tuple[int, dict[str, Any]]] = []
    occupied: list[tuple[int, int]] = []
    for match in _BRACE_RE.finditer(rendering):
        role, value, citation = _role_for_brace(match.group(1))
        slot: dict[str, Any] = {
            "role": role,
            "surface": value,
            "basis": "EXPLICIT_IN_INHERITED_FUNCTIONAL_RENDERING",
        }
        if citation:
            slot["evidence_rounds"] = citation
        slots.append((match.start(), slot))
        occupied.append(match.span())
    for match in _OPAQUE_RE.finditer(rendering):
        slots.append((match.start(), {
            "role": "OPAQUE", "surface": match.group(1), "basis": "EXPLICIT_OPACITY"
        }))
        occupied.append(match.span())

    masked = list(rendering)
    for start, end in occupied:
        masked[start:end] = " " * (end - start)
    residual = "".join(masked)
    marker_spans: list[tuple[int, int]] = []
    for marker, role in sorted(SEMANTIC_MARKERS.items(), key=lambda kv: -len(kv[0])):
        for match in re.finditer(rf"(?<![\w-]){re.escape(marker)}(?![\w-])", residual):
            if any(match.start() < end and start < match.end() for start, end in marker_spans):
                continue
            slots.append((match.start(), {
                "role": role, "surface": marker,
                "basis": "EXPLICIT_IN_INHERITED_FUNCTIONAL_RENDERING",
            }))
            marker_spans.append(match.span())
    for match in _NUMBER_RE.finditer(residual):
        slots.append((match.start(), {
            "role": "QUANTITY", "surface": match.group(0).strip(),
            "basis": "EXPLICIT_NUMERIC_RENDERING",
        }))
    slots.sort(key=lambda item: (item[0], item[1]["role"], item[1]["surface"]))
    return [slot for _, slot in slots]


def _has_damage_or_uncertainty(line: dict[str, Any], record: dict[str, Any]) -> bool:
    old = str(line.get("old", ""))
    damage = str(record.get("damage", "")).upper()
    return (
        damage not in {"", "INTACT"}
        or any(mark in old for mark in ("[[", "[?]", "<...>", "unread"))
        or bool(re.search(r"\[(?:ed\.[^\]]*\?|fraction\?)\]", old))
        or bool(line.get("opaque_items"))
    )


def confidence_axes(
    record: dict[str, Any], line: dict[str, Any], slots: list[dict[str, Any]], alignments: list[dict[str, Any]]
) -> tuple[dict[str, str], dict[str, str]]:
    old = str(line.get("old", ""))
    inherited = str(line.get("confidence", "LOW")).upper()
    uncertainty = _has_damage_or_uncertainty(line, record)
    alignment_text = json.dumps(alignments, ensure_ascii=False).upper() if alignments else ""

    variant_sensitive = any(bool(item.get("variant_sensitive")) for item in alignments)
    if variant_sensitive or any(
        tag in alignment_text
        for tag in ("OPEN_VARIANT", "PARTIAL_CONSENSUS", "UNRESOLVED", "SIGN_CONFLICT", "NONCOMPARABLE")
    ):
        source = "LOW"
        source_reason = "A matched source-critical locus is variant-sensitive, noncomparable, or conflicting."
    elif alignments and any(tag in alignment_text for tag in ("CONSENSUS", "ADOPTED", "INVARIANT", "EXACT")):
        source = "HIGH" if not uncertainty else "MEDIUM"
        source_reason = "Matched source-critical evidence is convergent; damage still applies where shown."
    elif uncertainty:
        source = "LOW"
        source_reason = "No decisive alignment overlay and the inherited line is damaged or uncertain."
    else:
        source = "MEDIUM"
        source_reason = "Inherited transcription is retained without a decisive line-level r664 overlay."

    structural_roles = {slot["role"] for slot in slots}
    if inherited == "OPAQUE" or not slots:
        structure = "NONE" if inherited == "OPAQUE" else "LOW"
        structure_reason = "No stable explicit structural slot is available."
    elif inherited == "HIGH" and not uncertainty:
        structure = "HIGH"
        structure_reason = "The inherited high-confidence functional rendering has explicit slots."
    else:
        structure = "MEDIUM" if structural_roles - {"OPAQUE", "QUANTITY"} else "LOW"
        structure_reason = "Only inherited explicit roles are represented; no new role is inferred."

    explicit_entity = any(slot["role"] == "ENTITY/HEADING" for slot in slots)
    carried = str(line.get("translation", "")).startswith("Further entry for ")
    if explicit_entity:
        attachment = "HIGH"
        attachment_reason = "The entity/heading is explicit on this same inherited line."
    elif carried:
        attachment = "LOW"
        attachment_reason = "Legacy prose carries a prior heading; R665 records but does not apply that hypothesis."
    else:
        attachment = "NOT_APPLICABLE"
        attachment_reason = "No cross-line attachment is asserted."

    semantic_roles = structural_roles & {
        "OPERATOR", "COMMODITY/CATEGORY", "PERSONNEL", "LIVESTOCK"
    }
    if semantic_roles and inherited == "HIGH" and not uncertainty:
        lexical = "HIGH"
        lexical_reason = "A secure inherited lexical/logographic label is explicit."
    elif semantic_roles:
        lexical = "MEDIUM"
        lexical_reason = "An inherited semantic class is explicit, but uncertainty or lower line confidence remains."
    else:
        lexical = "NONE"
        lexical_reason = "No lexical-semantic claim is made; structural roles and transliterated entities are not meanings."

    if inherited == "OPAQUE":
        completeness = "NONE"
        completeness_reason = "The inherited line is opaque."
    elif uncertainty:
        completeness = "LOW"
        completeness_reason = "Damage, explicit opacity, or uncertain notation leaves the line incomplete."
    elif inherited == "HIGH":
        completeness = "HIGH"
        completeness_reason = "The inherited line is high-confidence with no displayed damage or opacity."
    else:
        completeness = "MEDIUM"
        completeness_reason = "The visible functional content is represented, but the line is not fully read."

    axes = {
        "source_transcription": source,
        "structure": structure,
        "attachment": attachment,
        "lexical_semantics": lexical,
        "completeness": completeness,
    }
    assert set(axes.values()) <= AXIS_VALUES
    reasons = {
        "source_transcription": source_reason,
        "structure": structure_reason,
        "attachment": attachment_reason,
        "lexical_semantics": lexical_reason,
        "completeness": completeness_reason,
    }
    return axes, reasons


def _hypotheses(line: dict[str, Any]) -> list[dict[str, Any]]:
    hypotheses: list[dict[str, Any]] = []
    for claim in line.get("speculative_items", []) or []:
        hypotheses.append({
            "kind": "LEXICAL_OR_ROLE_PROPOSAL",
            "claim": str(claim),
            "source": "r653.speculative_items",
            "status": "UNPROMOTED",
            "enabled": False,
        })
    translation = str(line.get("translation", ""))
    carry = re.match(r"Further entry for ([^:]+):?", translation)
    if carry:
        hypotheses.append({
            "kind": "CROSS_LINE_ATTACHMENT",
            "claim": f"inherit ENTITY/HEADING {carry.group(1).strip()}",
            "source": "r653 legacy prose",
            "status": "UNVALIDATED_SCOPE_INFERENCE",
            "enabled": False,
        })
    if "[commodity carried from preceding entry?]" in translation:
        hypotheses.append({
            "kind": "CROSS_LINE_COMMODITY_ATTACHMENT",
            "claim": "inherit commodity/category from a preceding entry",
            "source": "r653 legacy prose",
            "status": "UNVALIDATED_SCOPE_INFERENCE",
            "enabled": False,
        })
    return hypotheses


def _explicit_alignment_selection(alignments: list[dict[str, Any]]) -> str | None:
    """Use only a selection explicitly named by r664; never choose a witness here."""
    candidates: list[str] = []
    for entry in alignments:
        for key in (
            "selected_transliteration", "consensus_transliteration",
            "preferred_transliteration", "selected",
        ):
            value = entry.get(key)
            if isinstance(value, str) and value.strip():
                candidates.append(value.strip())
        surfaces = entry.get("surfaces")
        if isinstance(surfaces, dict):
            for key in ("selected", "consensus", "preferred"):
                value = surfaces.get(key)
                if isinstance(value, str) and value.strip():
                    candidates.append(value.strip())
    unique = list(dict.fromkeys(candidates))
    return unique[0] if len(unique) == 1 else None


def transform_line(
    record: dict[str, Any], line: dict[str, Any], baseline_line: dict[str, Any],
    alignments: list[dict[str, Any]],
    *, include_hypotheses: bool = False,
) -> tuple[dict[str, Any], dict[str, int]]:
    inherited = str(line.get("old", ""))
    normalized, entity_rewrites = _normalize_entity_labels(inherited)
    slots = extract_slots(normalized)
    hypotheses = _hypotheses(line)
    axes, reasons = confidence_axes(record, line, slots, alignments)

    # This is deliberately a controlled functional paraphrase.  It neither
    # supplies "for" nor carries an entity/commodity across a physical line.
    conservative = normalized.strip() or "[no surviving functional content]"
    aligned_selection = _explicit_alignment_selection(alignments)
    transliteration = aligned_selection or baseline_line["transliteration"]
    diplomatic_basis = (
        "r664_explicit_source_critical_selection"
        if aligned_selection else "lineara.xyz.transliteratedWords"
    )
    result: dict[str, Any] = {
        "line_no": line.get("line_no"),
        "diplomatic": {
            "transliteration": transliteration,
            "transliteration_tokens": copy.deepcopy(baseline_line["transliteration_tokens"]),
            "signs": baseline_line["signs"],
            "sign_tokens": copy.deepcopy(baseline_line["sign_tokens"]),
            "basis": diplomatic_basis,
            "source_critical_event_ids": [
                item["event_id"] for item in alignments if item.get("event_id")
            ],
            "damage_and_uncertainty_preserved": True,
        },
        "inherited_functional_rendering": normalized,
        "structural_frame": {
            "slots": slots,
            "cross_line_attachment": "UNRESOLVED" if any(
                h["kind"].startswith("CROSS_LINE_") for h in hypotheses
            ) else "NOT_ASSERTED",
            "carried_context": [],
        },
        "conservative_paraphrase": conservative,
        "hypotheses": hypotheses,
        "confidence": axes,
        "confidence_rationale": reasons,
        "inherited_grade": line.get("confidence", "OPAQUE"),
        "opaque_items": copy.deepcopy(line.get("opaque_items", []) or []),
    }
    if include_hypotheses:
        result["hypothesis_inclusive_legacy_paraphrase"] = line.get("translation", "")
    counters = {
        "entity_label_rewrites": entity_rewrites,
        "hypotheses": len(hypotheses),
        "lexical_hypotheses": sum(h["kind"] == "LEXICAL_OR_ROLE_PROPOSAL" for h in hypotheses),
        "attachment_hypotheses": sum(h["kind"].startswith("CROSS_LINE_") for h in hypotheses),
        "alignment_event_id_references": len(alignments),
        "aligned_lines": int(bool(alignments)),
    }
    return result, counters


def build_edition(
    source: dict[str, Any], baseline: dict[str, Any],
    alignment: dict[tuple[str, int | None], list[dict[str, Any]]],
    *, include_hypotheses: bool = False,
) -> tuple[dict[str, Any], dict[str, Any]]:
    records_out: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    confidence_counts: dict[str, Counter[str]] = {
        axis: Counter() for axis in (
            "source_transcription", "structure", "attachment", "lexical_semantics", "completeness"
        )
    }
    source_ids: list[str] = []
    output_ids: list[str] = []
    source_line_total = 0
    dropped_terminal_empty_lines = 0
    baseline_id_set = set(baseline)
    unmapped_alignment = [
        {
            "r664_record_key": rid,
            "line_no": line_no,
            "event_ids": [event["event_id"] for event in events if event.get("event_id")],
        }
        for (rid, line_no), events in alignment.items()
        if rid not in baseline_id_set
    ]

    for record in source.get("records", []):
        rid = str(record["inscription_id"])
        if rid not in baseline:
            raise KeyError(f"R653 record {rid} is absent from the pinned baseline")
        physical_lines, dropped = baseline_lines(baseline[rid])
        dropped_terminal_empty_lines += dropped
        if len(physical_lines) != len(record.get("lines", [])):
            raise ValueError(
                f"{rid}: R653/baseline physical-line mismatch "
                f"({len(record.get('lines', []))} != {len(physical_lines)})"
            )
        source_ids.append(rid)
        lines_out = []
        document_alignment = copy.deepcopy(alignment.get((rid, None), []))
        document_alignment_ids = [
            event["event_id"] for event in document_alignment if event.get("event_id")
        ]
        if document_alignment:
            counts["aligned_documents"] += 1
            counts["document_alignment_event_id_references"] += len(document_alignment)
        for line_position, line in enumerate(record.get("lines", [])):
            source_line_total += 1
            line_no = _line_number(line.get("line_no"))
            aligned = _alignment_for(alignment, rid, line_no)
            transformed, local = transform_line(
                record, line, physical_lines[line_position], aligned,
                include_hypotheses=include_hypotheses
            )
            lines_out.append(transformed)
            counts.update(local)
            for axis, value in transformed["confidence"].items():
                confidence_counts[axis][value] += 1
        records_out.append({
            "inscription_id": rid,
            "site": record.get("site"),
            "support_header": record.get("header"),
            "register": record.get("register"),
            "genre": record.get("genre"),
            "damage": record.get("damage"),
            "inherited_document_confidence": record.get("document_confidence"),
            "document_source_critical_event_ids": document_alignment_ids,
            "lines": lines_out,
        })
        output_ids.append(rid)

    assert source_ids == output_ids, "record order or identity changed"
    assert len(set(output_ids)) == len(output_ids), "duplicate inscription id"
    assert set(output_ids) == set(baseline), "R653 and baseline record identifiers differ"
    assert sum(len(r["lines"]) for r in records_out) == source_line_total
    indexed_event_ids = {
        event.get("event_id")
        for events in alignment.values() for event in events
        if event.get("event_id")
    }
    emitted_event_ids = {
        event_id
        for record in records_out
        for event_id in record["document_source_critical_event_ids"]
    } | {
        event_id
        for item in unmapped_alignment for event_id in item["event_ids"]
    } | {
        event_id
        for record in records_out for line in record["lines"]
        for event_id in line["diplomatic"]["source_critical_event_ids"]
    }
    assert indexed_event_ids == emitted_event_ids, "retained r664 event was lost from R665"
    assert all(
        not h["enabled"]
        for record in records_out for line in record["lines"] for h in line["hypotheses"]
    ), "a hypothesis was enabled in the default evidence layer"
    assert all(
        "{PN" not in line["conservative_paraphrase"]
        and "Further entry for" not in line["conservative_paraphrase"]
        for record in records_out for line in record["lines"]
    ), "legacy entity/scope prose leaked into the conservative edition"

    audit = {
        "records": len(records_out),
        "lines": source_line_total,
        "baseline_terminal_empty_lines_dropped": dropped_terminal_empty_lines,
        "unmapped_alignment_loci_preserved": len(unmapped_alignment),
        "unmapped_alignment_entries_preserved": sum(
            len(item["event_ids"]) for item in unmapped_alignment
        ),
        **dict(sorted(counts.items())),
        "hypotheses_rendered_by_default": 0,
        "confidence_axes": {
            axis: dict(sorted(counter.items())) for axis, counter in confidence_counts.items()
        },
        "invariants": {
            "one_to_one_record_order": True,
            "one_to_one_line_count": True,
            "canonical_flagship_write_attempts": 0,
            "default_entity_label": "ENTITY/HEADING",
            "cross_line_context_carried_by_default": False,
            "claim_promotions": 0,
        },
    }
    return {
        "round": "r665",
        "schema_version": SCHEMA_VERSION,
        "status": "STRUCTURED_SEMANTIC_FRAME_EDITION_NOT_DECIPHERMENT",
        "hypotheses_in_legacy_paraphrase_enabled": include_hypotheses,
        "unmapped_source_critical_evidence": unmapped_alignment,
        "records": records_out,
    }, audit


def render_markdown(edition: dict[str, Any]) -> str:
    lines = [
        "# Linear A semantic-frame edition (R665)", "",
        "> This is a function-level evidence display, not a decipherment. Hypotheses are off by default.", "",
    ]
    for record in edition["records"]:
        lines += [f"## {record['inscription_id']}", ""]
        for line in record["lines"]:
            no = line.get("line_no")
            frame = " | ".join(
                f"{slot['role']}={slot['surface']}" for slot in line["structural_frame"]["slots"]
            ) or "NO STABLE FRAME"
            lines += [
                f"- **Line {no}: diplomatic transliteration:** `{line['diplomatic']['transliteration']}`",
                f"  - inherited functional rendering: `{line['inherited_functional_rendering']}`",
                f"  - frame: `{frame}`",
                f"  - conservative: {line['conservative_paraphrase']}",
                "  - confidence: " + ", ".join(
                    f"{key}={value}" for key, value in line["confidence"].items()
                ),
            ]
            if line["hypotheses"]:
                lines.append(f"  - hypotheses: {len(line['hypotheses'])} disabled")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_canonical_json_bytes(obj))


def _results_text(
    source_meta: dict[str, Any], baseline_meta: dict[str, Any],
    alignment_meta: dict[str, Any], audit: dict[str, Any],
) -> str:
    lines = [
        "R665 semantic-frame edition — deterministic run", "",
        "DECLARED INPUTS",
        f"  R653 path: {source_meta['path']}",
        f"  R653 byte SHA-256: {source_meta['byte_sha256']}",
        f"  R653 normalized JSON SHA-256: {source_meta['normalized_json_sha256']}",
        f"  baseline path: {baseline_meta['path']}",
        f"  baseline byte SHA-256: {baseline_meta['byte_sha256']}",
        f"  baseline normalized JSON SHA-256: {baseline_meta['normalized_json_sha256']}",
        f"  R664 alignment status: {alignment_meta['status']}",
    ]
    if alignment_meta.get("path"):
        lines.append(f"  R664 path: {alignment_meta['path']}")
    if alignment_meta.get("byte_sha256"):
        lines.append(f"  R664 byte SHA-256: {alignment_meta['byte_sha256']}")
    if alignment_meta.get("baseline_alignment_events_total") is not None:
        lines += [
            f"  R664 baseline alignment events: {alignment_meta['baseline_alignment_events_total']}",
            f"  R664 events retained in R665: {alignment_meta['retained_alignment_events']}",
            f"  stable exact events compacted: {alignment_meta['stable_exact_events_compacted']}",
        ]
    lines += [
        "", "POPULATION (descriptive; lines are not independence units)",
        f"  records: {audit['records']}",
        f"  lines: {audit['lines']}",
        f"  terminal empty baseline lines ignored: {audit['baseline_terminal_empty_lines_dropped']}",
        f"  lines with source-critical event IDs: {audit.get('aligned_lines', 0)}",
        f"  line-level event-ID references: {audit.get('alignment_event_id_references', 0)}",
        f"  documents with record-level evidence: {audit.get('aligned_documents', 0)}",
        f"  record-level event-ID references: {audit.get('document_alignment_event_id_references', 0)}",
        f"  unmapped source-only loci preserved: {audit.get('unmapped_alignment_loci_preserved', 0)}",
        f"  unmapped source-only entries preserved: {audit.get('unmapped_alignment_entries_preserved', 0)}",
        "", "SAFETY TRANSFORMATIONS",
        f"  legacy PN labels rewritten to ENTITY/HEADING: {audit.get('entity_label_rewrites', 0)}",
        f"  lexical/role hypotheses isolated: {audit.get('lexical_hypotheses', 0)}",
        f"  cross-line attachment hypotheses isolated: {audit.get('attachment_hypotheses', 0)}",
        f"  hypotheses rendered by default: {audit['hypotheses_rendered_by_default']}",
        "", "CONFIDENCE AXES",
    ]
    for axis, counts in audit["confidence_axes"].items():
        lines.append("  " + axis + ": " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    lines += [
        "", "INVARIANTS",
        "  one input record -> one output record: PASS",
        "  one input line -> one output line: PASS",
        "  canonical CORPUS_TRANSLATION.md write attempts: 0 (PASS)",
        "  cross-line context carried into conservative text: 0 (PASS)",
        "  enabled hypotheses in evidence layer: 0 (PASS)",
        "  OPAQUE->FUNCTION / FUNCTION->READ promotions: 0 (PASS)",
        "", "INTERPRETATION",
        "  R665 changes the edition interface, not the decipherment state. It exposes",
        "  which wording is transcriptional, structural, attached, lexical, or merely",
        "  complete, and prevents inherited scope/lexical proposals from becoming",
        "  unmarked English claims.", "",
    ]
    return "\n".join(lines)


def generate(
    *, source_path: Path = DEFAULT_SOURCE, baseline_path: Path = DEFAULT_BASELINE,
    alignment_path: Path | None = DEFAULT_ALIGNMENT,
    artifact_root: Path = DEFAULT_ARTIFACT_ROOT, report_root: Path | None = None,
    include_hypotheses: bool = False, require_pin: bool = True,
) -> dict[str, Any]:
    source, source_meta = load_source(source_path, require_pin=require_pin)
    baseline, baseline_meta = load_baseline(baseline_path, require_pin=require_pin)
    alignment, alignment_meta = load_alignment(alignment_path)
    edition, audit = build_edition(
        source, baseline, alignment, include_hypotheses=include_hypotheses
    )
    audit["source_alignment"] = {
        key: alignment_meta.get(key)
        for key in (
            "status", "byte_sha256", "baseline_alignment_events_total",
            "retained_alignment_events", "stable_exact_events_compacted",
            "indexed_keys", "indexed_loci",
        )
    }
    edition["manifest"] = {
        "source": source_meta,
        "baseline": baseline_meta,
        "alignment": alignment_meta,
        "python": platform.python_version(),
        "generator": "analysis/r665_semantic_frame_edition.py",
        "canonical_flagship_write_attempts": 0,
    }
    artifact_root.mkdir(parents=True, exist_ok=True)
    json_path = artifact_root / "semantic_frame_edition.json"
    md_path = artifact_root / "semantic_frame_edition.md"
    audit_path = artifact_root / "semantic_frame_audit.json"
    _write_json(json_path, edition)
    md_path.write_text(render_markdown(edition), encoding="utf-8")
    _write_json(audit_path, audit)
    if report_root is not None:
        report_root.mkdir(parents=True, exist_ok=True)
        _write_json(report_root / "semantic_frame_audit.json", audit)
        (REPO / "analysis/r665_semantic_frame_edition_results.txt").write_text(
            _results_text(source_meta, baseline_meta, alignment_meta, audit), encoding="utf-8"
        )
    return {
        "edition": edition,
        "audit": audit,
        "source": source_meta,
        "baseline": baseline_meta,
        "alignment": alignment_meta,
        "paths": {"json": str(json_path), "markdown": str(md_path), "audit": str(audit_path)},
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--alignment", type=Path, default=DEFAULT_ALIGNMENT)
    parser.add_argument("--artifact-root", type=Path, default=DEFAULT_ARTIFACT_ROOT)
    parser.add_argument("--write-reports", action="store_true")
    parser.add_argument("--include-hypotheses", action="store_true",
                        help="add the legacy hypothesis-inclusive prose as a separate field")
    parser.add_argument("--allow-unpinned-input", action="store_true",
                        help="fixtures only: do not require the frozen R653 content hash")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(
        source_path=args.source,
        baseline_path=args.baseline,
        alignment_path=args.alignment,
        artifact_root=args.artifact_root,
        report_root=DEFAULT_REPORT_ROOT if args.write_reports else None,
        include_hypotheses=args.include_hypotheses,
        require_pin=not args.allow_unpinned_input,
    )
    print(_results_text(
        result["source"], result["baseline"], result["alignment"], result["audit"]
    ), end="")
    print("artefacts:")
    for name, path in result["paths"].items():
        print(f"  {name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
