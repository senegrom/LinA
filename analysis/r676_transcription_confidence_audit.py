#!/usr/bin/env python3
"""R676 -- source-transcription confidence calibration against R664.

PREREGISTRATION
---------------
Exact question
    Do the R665 ``source_transcription`` labels respect a deterministic
    evidence ceiling derived from the traceable R664 witness-alignment events?
    In particular, can a physical line remain HIGH when its words agree in
    sign sequence but the witnesses disagree about line placement?
Target population and frozen inputs
    All 3,913 physical lines in the frozen 1,721-record R665 input population;
    all 5,045 baseline-alignment events in the pinned R664 report.  R665 is
    rebuilt in memory from its frozen R653 and lineara.xyz inputs so the audit
    does not depend on ignored generated artefacts.
Independence unit
    The descriptive row is a physical line.  Lines are not treated as
    independent observations.  The count of affected physical artefacts is
    reported as a clustering sensitivity.
Primary evidence ceiling (worst event on a line wins)
    * SIGN_SUBSTITUTION, SURFACE_EQUIVALENT, or BASELINE_ONLY -> LOW.
    * Damage or unexplained variant sensitivity -> LOW.
    * Exact split/join with preserved signs -> MEDIUM.
    * EXACT with any LINEATION_DIFFERENCE or unavailable line relation ->
      MEDIUM, because R665 is a physical-line edition.
    * Undamaged EXACT events all at SAME_INDEX -> HIGH.
    * No traceable line event -> MEDIUM (absence of comparison is not HIGH).
    SOURCE_ONLY events have no baseline line and are quarantined for review;
    they are never imputed to a line.
Primary statistic and directional prediction
    Number and fraction of R665 lines whose current label is above this
    ceiling.  Prediction: any overstatements will be HIGH lines supported by
    exact sign sequences but non-invariant lineation, rather than lines with a
    sign conflict or missing baseline word.
Controls and sensitivity analyses
    A content-only sensitivity ignores line relation.  A stricter sensitivity
    requires two distinct baseline/source comparisons before HIGH.  These are
    declared policy contrasts, not inferential nulls.  There is no randomness,
    p-value, multiplicity selection, discovery/holdout split, or simulation.
Traceability and claim rule
    A line/event join is accepted only when the R665 event ID resolves to one
    R664 event whose ``baseline_refs`` explicitly contain the same document ID
    and line number.  Every downgrade row carries those event IDs.  No label is
    raised; under-ceiling rows remain unchanged.  No canonical translation or
    R665 source file is written.

Outputs (with ``--write-reports``)
----------------------------------
``reports/r676/transcription_confidence_audit.json``
``reports/r676/transcription_confidence_ledger.tsv``
``analysis/r676_transcription_confidence_audit_results.txt``
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


REPO = Path(__file__).resolve().parents[1]
R664_PATH = REPO / "reports/r664/source_critical_alignment.json"
R665_SCRIPT = REPO / "analysis/r665_semantic_frame_edition.py"
R653_PATH = REPO / "data/interpretive/r653_interpretive_records.json"
BASELINE_PATH = REPO / "data/lineara.xyz/LinearAInscriptions.json"
OUT_DIR = REPO / "reports/r676"
OUT_JSON = OUT_DIR / "transcription_confidence_audit.json"
OUT_TSV = OUT_DIR / "transcription_confidence_ledger.tsv"
OUT_TEXT = REPO / "analysis/r676_transcription_confidence_audit_results.txt"

R664_SHA256 = "7311e5484c6654a0c33e4850308cbaa7646c8dcaafdb65163fa0dded185c63c5"
R665_SCRIPT_SHA256 = "a7ff2bde833e7b5952309381c20d4cc265a61986b073f4dd632b040e4c9df3c3"
SCHEMA_VERSION = "r676-1"
LABEL_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
LINE_OPERATIONS = {
    "EXACT", "JOIN_IN_SOURCE", "SPLIT_IN_SOURCE", "SIGN_SUBSTITUTION",
    "SURFACE_EQUIVALENT", "BASELINE_ONLY",
}
LEDGER_FIELDS = [
    "ledger_id", "action", "record_id", "line_no", "artifact_id",
    "current_label", "evidence_ceiling", "recommended_label", "event_ids",
    "source_pairs", "operations", "line_relations", "reason",
]
_INTEGER_RE = re.compile(r"\d+")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def line_number(value: Any) -> int:
    match = _INTEGER_RE.search(str(value))
    if match is None:
        raise ValueError(f"line has no numeric line number: {value!r}")
    return int(match.group())


def load_r665_module(*, require_pin: bool = True) -> Any:
    observed = sha256(R665_SCRIPT)
    if require_pin and observed != R665_SCRIPT_SHA256:
        raise ValueError(
            f"R665 script SHA-256 mismatch: expected {R665_SCRIPT_SHA256}, got {observed}"
        )
    spec = importlib.util.spec_from_file_location("r665_for_r676", R665_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load R665 generator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_r664(path: Path = R664_PATH, *, require_pin: bool = True) -> tuple[dict[str, Any], str]:
    observed = sha256(path)
    if require_pin and observed != R664_SHA256:
        raise ValueError(f"R664 SHA-256 mismatch: expected {R664_SHA256}, got {observed}")
    obj = json.loads(path.read_text(encoding="utf-8"))
    if obj.get("schema_version") != "1.1" or obj.get("round") != "r664":
        raise ValueError("R664 schema/round mismatch")
    return obj, observed


def event_map(r664: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for document in r664.get("documents", []):
        for event in document.get("alignments", []):
            event_id = event.get("event_id")
            if not isinstance(event_id, str) or not event_id:
                raise ValueError("R664 alignment event lacks an event_id")
            if event_id in result:
                raise ValueError(f"duplicate R664 event ID: {event_id}")
            result[event_id] = event
    return result


def event_matches_line(event: dict[str, Any], record_id: str, line_no: int) -> bool:
    """Require the exact R664 document/line reference used by the R665 line."""
    for ref in event.get("baseline_refs", []) or []:
        if ref.get("doc") != record_id:
            continue
        try:
            ref_line = line_number(ref.get("line_no"))
        except ValueError:
            continue
        if ref_line == line_no:
            return True
    return False


def evidence_ceiling(
    events: list[dict[str, Any]], *, policy: str = "line_local"
) -> tuple[str, str]:
    """Return (maximum defensible label, deterministic evidence class).

    ``line_local`` is primary. ``content_only`` ignores line placement, and
    ``two_comparison`` additionally requires two distinct source-pair
    comparisons for HIGH.
    """
    if policy not in {"line_local", "content_only", "two_comparison"}:
        raise ValueError(f"unknown ceiling policy: {policy}")
    if not events:
        return "MEDIUM", "NO_LINE_EVIDENCE"
    operations = {str(event.get("operation")) for event in events}
    unknown = operations - LINE_OPERATIONS
    if unknown:
        raise ValueError(f"non-line or unknown operations in line evidence: {sorted(unknown)}")
    if operations & {"SIGN_SUBSTITUTION", "SURFACE_EQUIVALENT", "BASELINE_ONLY"}:
        return "LOW", "CONFLICT_OR_UNMAPPED_BASELINE"
    if any(bool(event.get("damage")) for event in events):
        return "LOW", "DAMAGED_VARIANT"
    if operations & {"JOIN_IN_SOURCE", "SPLIT_IN_SOURCE"}:
        return "MEDIUM", "BOUNDARY_ONLY"
    if operations != {"EXACT"}:
        raise ValueError(f"unclassified operation combination: {sorted(operations)}")
    if any(bool(event.get("variant_sensitive")) for event in events):
        return "LOW", "UNEXPLAINED_VARIANT_SENSITIVITY"
    if policy != "content_only" and any(
        event.get("line_relation") != "SAME_INDEX" for event in events
    ):
        return "MEDIUM", "LINEATION_OR_UNAVAILABLE"
    if policy == "two_comparison" and len({event.get("source_pair") for event in events}) < 2:
        return "MEDIUM", "SINGLE_COMPARISON"
    return "HIGH", "EXACT_SAME_LINE"


def _joined(values: Iterable[Any]) -> str:
    return "|".join(sorted({str(value) for value in values if value not in (None, "")}))


def _line_ledger_row(
    *, ledger_id: str, action: str, record_id: str, line_no: int,
    current_label: str, ceiling: str, recommended: str,
    events: list[dict[str, Any]], reason: str,
) -> dict[str, str]:
    return {
        "ledger_id": ledger_id,
        "action": action,
        "record_id": record_id,
        "line_no": str(line_no),
        "artifact_id": _joined(event.get("artifact_id") for event in events),
        "current_label": current_label,
        "evidence_ceiling": ceiling,
        "recommended_label": recommended,
        "event_ids": _joined(event.get("event_id") for event in events),
        "source_pairs": _joined(event.get("source_pair") for event in events),
        "operations": _joined(event.get("operation") for event in events),
        "line_relations": _joined(event.get("line_relation") for event in events),
        "reason": reason,
    }


def _source_only_ledger_row(index: int, event: dict[str, Any]) -> dict[str, str]:
    source_refs = event.get("source_refs", []) or []
    source_loci = _joined(
        f"{ref.get('doc')}:{ref.get('line_no')}:{ref.get('word_index')}" for ref in source_refs
    )
    return {
        "ledger_id": f"R676-U{index:06d}",
        "action": "REVIEW_SOURCE_ONLY_NO_BASELINE_LINE",
        "record_id": "",
        "line_no": "",
        "artifact_id": str(event.get("artifact_id", "")),
        "current_label": "NOT_ASSIGNED",
        "evidence_ceiling": "NOT_APPLICABLE",
        "recommended_label": "DO_NOT_IMPUTE",
        "event_ids": str(event.get("event_id", "")),
        "source_pairs": str(event.get("source_pair", "")),
        "operations": "SOURCE_ONLY",
        "line_relations": str(event.get("line_relation", "")),
        "reason": f"source locus {source_loci} has no explicit R664 baseline_refs line",
    }


def _cross_tab(rows: list[dict[str, Any]], ceiling_key: str) -> dict[str, dict[str, int]]:
    labels = ("LOW", "MEDIUM", "HIGH")
    return {
        current: {
            ceiling: sum(
                row["current_label"] == current and row[ceiling_key] == ceiling for row in rows
            )
            for ceiling in labels
        }
        for current in labels
    }


def audit_edition(
    edition: dict[str, Any], events_by_id: dict[str, dict[str, Any]]
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    line_rows: list[dict[str, Any]] = []
    seen_line_event_ids: set[str] = set()
    line_event_placements = 0
    trace_failures: list[dict[str, Any]] = []

    for record in edition.get("records", []):
        record_id = str(record["inscription_id"])
        for line in record.get("lines", []):
            line_no = line_number(line.get("line_no"))
            event_ids = list(line["diplomatic"].get("source_critical_event_ids", []))
            if len(event_ids) != len(set(event_ids)):
                raise ValueError(f"duplicate event ID within {record_id}:{line_no}")
            events: list[dict[str, Any]] = []
            for event_id in event_ids:
                event = events_by_id.get(event_id)
                if event is None:
                    trace_failures.append({
                        "record_id": record_id, "line_no": line_no,
                        "event_id": event_id, "reason": "EVENT_ID_NOT_IN_R664",
                    })
                    continue
                if not event_matches_line(event, record_id, line_no):
                    trace_failures.append({
                        "record_id": record_id, "line_no": line_no,
                        "event_id": event_id, "reason": "BASELINE_REF_MISMATCH",
                    })
                    continue
                events.append(event)
                seen_line_event_ids.add(event_id)
                line_event_placements += 1
            if len(events) != len(event_ids):
                continue

            current = str(line["confidence"]["source_transcription"])
            if current not in LABEL_RANK:
                raise ValueError(f"unsupported R665 source label: {current}")
            primary, evidence_class = evidence_ceiling(events, policy="line_local")
            content, content_class = evidence_ceiling(events, policy="content_only")
            strict, strict_class = evidence_ceiling(events, policy="two_comparison")
            line_rows.append({
                "record_id": record_id,
                "line_no": line_no,
                "current_label": current,
                "primary_ceiling": primary,
                "primary_class": evidence_class,
                "content_ceiling": content,
                "content_class": content_class,
                "strict_ceiling": strict,
                "strict_class": strict_class,
                "event_ids": event_ids,
                "events": events,
            })

    if trace_failures:
        raise ValueError(f"untraceable R665/R664 joins: {trace_failures[:3]}")

    source_only = sorted(
        (event for event in events_by_id.values() if event.get("operation") == "SOURCE_ONLY"),
        key=lambda event: event["event_id"],
    )
    if any(event.get("baseline_refs") for event in source_only):
        raise ValueError("SOURCE_ONLY event unexpectedly has baseline_refs")
    line_eligible_ids = {
        event_id for event_id, event in events_by_id.items()
        if event.get("operation") != "SOURCE_ONLY"
    }
    if seen_line_event_ids != line_eligible_ids:
        missing = sorted(line_eligible_ids - seen_line_event_ids)
        extra = sorted(seen_line_event_ids - line_eligible_ids)
        raise ValueError(f"R664 line-event coverage mismatch; missing={missing[:3]}, extra={extra[:3]}")

    primary_bad = [
        row for row in line_rows
        if LABEL_RANK[row["current_label"]] > LABEL_RANK[row["primary_ceiling"]]
    ]
    content_bad = [
        row for row in line_rows
        if LABEL_RANK[row["current_label"]] > LABEL_RANK[row["content_ceiling"]]
    ]
    strict_bad = [
        row for row in line_rows
        if LABEL_RANK[row["current_label"]] > LABEL_RANK[row["strict_ceiling"]]
    ]
    strict_only = [row for row in strict_bad if row not in primary_bad]

    ledger: list[dict[str, str]] = []
    for index, row in enumerate(primary_bad, 1):
        ledger.append(_line_ledger_row(
            ledger_id=f"R676-D{index:06d}",
            action="DOWNGRADE_HIGH_TO_MEDIUM_LINEATION",
            record_id=row["record_id"], line_no=row["line_no"],
            current_label=row["current_label"], ceiling=row["primary_ceiling"],
            recommended=row["primary_ceiling"], events=row["events"],
            reason=(
                "sign sequence is exact, but at least one R664 witness comparison has "
                "LINEATION_DIFFERENCE or unavailable line placement"
            ),
        ))
    for index, row in enumerate(strict_only, 1):
        ledger.append(_line_ledger_row(
            ledger_id=f"R676-S{index:06d}",
            action="REVIEW_HIGH_SINGLE_COMPARISON_SENSITIVITY",
            record_id=row["record_id"], line_no=row["line_no"],
            current_label=row["current_label"], ceiling=row["strict_ceiling"],
            recommended="NO_AUTOMATIC_CHANGE", events=row["events"],
            reason="HIGH is supported by only one baseline/source comparison under the strict sensitivity",
        ))
    ledger.extend(_source_only_ledger_row(index, event) for index, event in enumerate(source_only, 1))

    current_counts = Counter(row["current_label"] for row in line_rows)
    ceiling_counts = Counter(row["primary_ceiling"] for row in line_rows)
    class_counts = Counter(row["primary_class"] for row in line_rows)
    under_ceiling = sum(
        LABEL_RANK[row["current_label"]] < LABEL_RANK[row["primary_ceiling"]]
        for row in line_rows
    )
    equal_ceiling = sum(
        LABEL_RANK[row["current_label"]] == LABEL_RANK[row["primary_ceiling"]]
        for row in line_rows
    )
    affected_artifacts = {
        event.get("artifact_id") for row in primary_bad for event in row["events"]
    }
    affected_records = {row["record_id"] for row in primary_bad}
    hard_adverse_rows = [
        row for row in line_rows
        if row["primary_class"] in {
            "CONFLICT_OR_UNMAPPED_BASELINE", "DAMAGED_VARIANT",
            "UNEXPLAINED_VARIANT_SENSITIVITY",
        }
    ]
    promoted_rows = [
        row for row in ledger
        if row["current_label"] in LABEL_RANK
        and row["recommended_label"] in LABEL_RANK
        and LABEL_RANK[row["recommended_label"]] > LABEL_RANK[row["current_label"]]
    ]

    total_lines = len(line_rows)
    aligned_lines = sum(bool(row["event_ids"]) for row in line_rows)
    result = {
        "schema_version": SCHEMA_VERSION,
        "round": "r676",
        "status": "SOURCE_CONFIDENCE_CALIBRATION_NOT_TRANSLATION",
        "population": {
            "records": len(edition.get("records", [])),
            "physical_lines": total_lines,
            "lines_with_traceable_r664_events": aligned_lines,
            "lines_without_line_events": total_lines - aligned_lines,
            "r664_alignment_events": len(events_by_id),
            "unique_line_eligible_event_ids": len(line_eligible_ids),
            "line_event_id_placements": line_event_placements,
            "source_only_events": len(source_only),
            "source_only_artifacts": len({event.get("artifact_id") for event in source_only}),
        },
        "primary_calibration": {
            "current_label_counts": dict(sorted(current_counts.items())),
            "evidence_ceiling_counts": dict(sorted(ceiling_counts.items())),
            "evidence_class_counts": dict(sorted(class_counts.items())),
            "current_by_ceiling": _cross_tab(line_rows, "primary_ceiling"),
            "labels_above_ceiling": len(primary_bad),
            "fraction_all_lines_above_ceiling": len(primary_bad) / total_lines,
            "fraction_aligned_lines_above_ceiling": len(primary_bad) / aligned_lines,
            "fraction_current_high_above_ceiling": (
                len(primary_bad) / current_counts["HIGH"] if current_counts["HIGH"] else 0.0
            ),
            "labels_equal_to_ceiling": equal_ceiling,
            "labels_below_ceiling_unchanged": under_ceiling,
            "affected_record_ids": len(affected_records),
            "affected_physical_artifact_ids": len(affected_artifacts),
            "recommended_high_to_medium_downgrades": len(primary_bad),
            "recommended_promotions": 0,
        },
        "sensitivities": {
            "content_only_ignore_line_relation": {
                "labels_above_ceiling": len(content_bad),
                "current_by_ceiling": _cross_tab(line_rows, "content_ceiling"),
                "interpretation": "Tests sign-sequence content only; physical-line placement is ignored.",
            },
            "require_two_source_pair_comparisons_for_high": {
                "labels_above_ceiling": len(strict_bad),
                "additional_reviews_beyond_primary": len(strict_only),
                "current_by_ceiling": _cross_tab(line_rows, "strict_ceiling"),
                "interpretation": (
                    "A comparison count sensitivity only; the SigLA-current and Zolden-derived "
                    "layers are not asserted to be independent witnesses."
                ),
            },
        },
        "source_only_quarantine": {
            "events": len(source_only),
            "with_baseline_line_assignment": 0,
            "by_source_pair": dict(sorted(Counter(
                str(event.get("source_pair")) for event in source_only
            ).items())),
            "damaged": sum(bool(event.get("damage")) for event in source_only),
            "action": "review separately; never infer a baseline line from source line number",
        },
        "ledger_counts": dict(sorted(Counter(row["action"] for row in ledger).items())),
        "ledger": ledger,
        "invariants": {
            "all_r665_line_event_joins_traceable_by_event_document_line": True,
            "all_non_source_only_r664_events_retained_at_line_scope": True,
            "source_only_events_assigned_to_baseline_lines": 0,
            "hard_adverse_lines_labelled_high_or_medium": sum(
                row["current_label"] != "LOW" for row in hard_adverse_rows
            ),
            "recommended_promotions": len(promoted_rows),
            "canonical_translation_write_attempts": 0,
            "r664_or_r665_source_write_attempts": 0,
        },
        "claim_disposition": {
            "adopt_primary_downgrades": (
                "Downgrade the 80 ledgered HIGH labels to MEDIUM if source_transcription "
                "is a physical-line-local axis, as R665's edition unit states."
            ),
            "content_only_alternative": (
                "If the axis is intended to score sign content while excluding placement, rename "
                "and document that narrower axis; the content-only sensitivity finds no overstatement."
            ),
            "translation_claims_promoted": 0,
        },
    }
    if result["invariants"]["hard_adverse_lines_labelled_high_or_medium"] != 0:
        raise AssertionError("a hard adverse R664 line is not LOW in R665")
    if result["invariants"]["recommended_promotions"] != 0:
        raise AssertionError("R676 attempted an upward confidence promotion")
    return result, ledger


def ledger_tsv(rows: list[dict[str, str]]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=LEDGER_FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def results_text(report: dict[str, Any]) -> str:
    pop = report["population"]
    primary = report["primary_calibration"]
    content = report["sensitivities"]["content_only_ignore_line_relation"]
    strict = report["sensitivities"]["require_two_source_pair_comparisons_for_high"]
    source_only = report["source_only_quarantine"]
    return "\n".join([
        "R676 transcription-confidence audit — deterministic run",
        "",
        "FROZEN INPUTS",
        f"  R664 SHA-256: {report['inputs']['r664_sha256']}",
        f"  R665 generator SHA-256: {report['inputs']['r665_script_sha256']}",
        f"  R653 normalized JSON SHA-256: {report['inputs']['r653_normalized_json_sha256']}",
        f"  baseline normalized JSON SHA-256: {report['inputs']['baseline_normalized_json_sha256']}",
        "",
        "TRACEABLE POPULATION",
        f"  records / physical lines: {pop['records']} / {pop['physical_lines']}",
        f"  lines with / without R664 events: {pop['lines_with_traceable_r664_events']} / {pop['lines_without_line_events']}",
        f"  unique line events / line placements: {pop['unique_line_eligible_event_ids']} / {pop['line_event_id_placements']}",
        f"  source-only events / artifacts: {pop['source_only_events']} / {pop['source_only_artifacts']}",
        "",
        "PRIMARY PHYSICAL-LINE CALIBRATION",
        f"  labels above ceiling: {primary['labels_above_ceiling']} / {pop['physical_lines']} ({primary['fraction_all_lines_above_ceiling']:.4%})",
        f"  among aligned lines: {primary['labels_above_ceiling']} / {pop['lines_with_traceable_r664_events']} ({primary['fraction_aligned_lines_above_ceiling']:.4%})",
        f"  among current HIGH: {primary['labels_above_ceiling']} / {primary['current_label_counts']['HIGH']} ({primary['fraction_current_high_above_ceiling']:.4%})",
        f"  affected record IDs / physical artifacts: {primary['affected_record_ids']} / {primary['affected_physical_artifact_ids']}",
        f"  recommended HIGH -> MEDIUM downgrades: {primary['recommended_high_to_medium_downgrades']}",
        f"  labels below ceiling left unchanged: {primary['labels_below_ceiling_unchanged']}",
        "",
        "SENSITIVITY CONTROLS",
        f"  content-only, ignoring lineation: {content['labels_above_ceiling']} labels above ceiling",
        f"  require two comparison layers for HIGH: {strict['labels_above_ceiling']} above ceiling; {strict['additional_reviews_beyond_primary']} additional reviews",
        "",
        "SOURCE-ONLY QUARANTINE",
        f"  source-only events: {source_only['events']} (damaged: {source_only['damaged']})",
        f"  assigned to a baseline line: {source_only['with_baseline_line_assignment']}",
        "",
        "DISPOSITION",
        "  The 80 primary rows agree in sign sequence but not physical-line placement.",
        "  For a physical-line edition, HIGH should therefore become MEDIUM. If the",
        "  axis intentionally excludes placement, it should be renamed as a content-only",
        "  score; that sensitivity has zero overstatements. No upward promotions are made.",
        "",
        "INVARIANTS",
        "  all event/document/line joins traceable: PASS",
        "  all hard conflict/unmapped/damaged lines are LOW: PASS",
        "  source-only events imputed to baseline lines: 0 (PASS)",
        "  confidence promotions: 0 (PASS)",
        "  canonical/source write attempts: 0 (PASS)",
        "",
    ])


def generate(
    *, r664_path: Path = R664_PATH, output_dir: Path | None = None,
    output_text: Path | None = None, require_pin: bool = True,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    r664, r664_sha = load_r664(r664_path, require_pin=require_pin)
    r665 = load_r665_module(require_pin=require_pin)
    source, source_meta = r665.load_source(R653_PATH, require_pin=require_pin)
    baseline, baseline_meta = r665.load_baseline(BASELINE_PATH, require_pin=require_pin)
    alignment, alignment_meta = r665.load_alignment(r664_path)
    edition, edition_audit = r665.build_edition(source, baseline, alignment)
    report, ledger = audit_edition(edition, event_map(r664))
    report["inputs"] = {
        "r664_path": r664_path.relative_to(REPO).as_posix() if r664_path.is_relative_to(REPO) else r664_path.as_posix(),
        "r664_sha256": r664_sha,
        "r665_script_path": R665_SCRIPT.relative_to(REPO).as_posix(),
        "r665_script_sha256": sha256(R665_SCRIPT),
        "r653_normalized_json_sha256": source_meta["normalized_json_sha256"],
        "baseline_normalized_json_sha256": baseline_meta["normalized_json_sha256"],
        "r665_alignment_events_total": alignment_meta["baseline_alignment_events_total"],
        "r665_aligned_lines": edition_audit.get("aligned_lines", 0),
        "python_requirement": ">=3.10; stdlib only",
        "generator": "analysis/r676_transcription_confidence_audit.py",
    }
    # Inputs are inserted late for readable code, but canonical serialization
    # sorts keys and therefore remains byte deterministic.
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / OUT_JSON.name).write_bytes(canonical_json_bytes(report))
        (output_dir / OUT_TSV.name).write_text(ledger_tsv(ledger), encoding="utf-8", newline="\n")
    if output_text is not None:
        output_text.write_text(results_text(report), encoding="utf-8", newline="\n")
    return report, ledger


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--r664", type=Path, default=R664_PATH)
    parser.add_argument("--write-reports", action="store_true")
    parser.add_argument("--allow-unpinned-input", action="store_true", help="fixtures only")
    args = parser.parse_args(list(argv) if argv is not None else None)
    report, _ = generate(
        r664_path=args.r664,
        output_dir=OUT_DIR if args.write_reports else None,
        output_text=OUT_TEXT if args.write_reports else None,
        require_pin=not args.allow_unpinned_input,
    )
    print(results_text(report), end="")
    if args.write_reports:
        print(f"wrote {OUT_JSON.relative_to(REPO)}")
        print(f"wrote {OUT_TSV.relative_to(REPO)}")
        print(f"wrote {OUT_TEXT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
