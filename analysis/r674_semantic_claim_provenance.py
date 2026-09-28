#!/usr/bin/env python3
"""R674 -- provenance audit for R665's lexical-semantics interface axis.

R665 correctly separates diplomatic text from inherited functional rendering,
but its ``lexical_semantics`` confidence is still computed from two fields in
that inherited rendering: an English semantic label and the inherited line
grade.  This round asks a narrower source-critical question: does the R665
interface carry a *typed, independently inspectable lexical-evidence link* for
each non-NONE lexical confidence?

The answer is descriptive, not a refutation of conventional logogram labels or
functional operator analyses.  R664 event identifiers establish witness
alignment and transcription; generic ``rNNN`` citations establish historical
lineage; neither is silently reclassified as lexical evidence.  Until a typed
lexical-evidence field exists, this audit recommends that the interface report
the lexical axis as NONE/NOT ASSESSED and display inherited English terms as
conventional sign labels, functional-role labels, or category-membership
labels.  It changes no transliteration, gloss, value, or canonical file.

Deterministic, stdlib only.  The unit is an R665 physical line; repeated lines
on the same object are retained because this is a coverage/provenance audit,
not an inferential frequency test.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


REPO = Path(__file__).resolve().parents[1]
R665_SCRIPT = REPO / "analysis/r665_semantic_frame_edition.py"
DEFAULT_REPORT_DIR = REPO / "reports/r674"
DEFAULT_RESULT = REPO / "analysis/r674_semantic_claim_provenance_results.txt"
ROUND = "r674"

_SPEC = importlib.util.spec_from_file_location("r665_for_r674", R665_SCRIPT)
if _SPEC is None or _SPEC.loader is None:  # pragma: no cover - installation failure
    raise RuntimeError(f"cannot load {R665_SCRIPT}")
R665 = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = R665
_SPEC.loader.exec_module(R665)

LEXICAL_TRIGGER_ROLES = {
    "OPERATOR",
    "COMMODITY/CATEGORY",
    "PERSONNEL",
    "LIVESTOCK",
}

# These are conventional English catalogue labels for logograms/ideograms.
# The audit does not dispute them; it requires the interface to say what kind
# of label they are and to link any asserted semantic confidence separately.
CONVENTIONAL_SIGN_LABELS = {
    "GRAIN",
    "OIL",
    "WINE",
    "OLIVES",
    "FIGS",
    "CYPERUS",
    "PERSONNEL",
    "SHEEP",
    "GOAT",
    "CATTLE",
    "PIG",
}

LEDGER_FIELDS = (
    "inscription_id",
    "line_no",
    "inherited_grade",
    "current_lexical_semantics",
    "trigger_surfaces",
    "display_classes",
    "generic_round_refs",
    "r664_transcription_event_count",
    "typed_lexical_evidence_ref_count",
    "provenance_status",
    "recommended_lexical_semantics",
    "recommended_display_action",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(path: Path) -> str:
    """SHA-256 of the file with CRLF read as LF and its final newlines collapsed to one: the form the committed
    report recorded (a Windows checkout writes CRLF; the originating checkout's final newlines differed)."""
    lf = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(lf.rstrip(b"\n") + b"\n").hexdigest()


def portable(meta: dict[str, Any]) -> dict[str, Any]:
    """An R665 input record with a forward-slash path and its byte hash in canonical form."""
    out = dict(meta)
    if "path" in out:
        out["path"] = str(out["path"]).replace("\\", "/")
        if "byte_sha256" in out:
            out["byte_sha256"] = canonical_sha256(REPO / out["path"])
    return out


def display_class(slot: dict[str, Any]) -> str:
    """Classify what an inherited English surface is doing in the UI."""
    role = str(slot.get("role", ""))
    surface = str(slot.get("surface", ""))
    if role == "OPERATOR":
        return "FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME"
    if surface in CONVENTIONAL_SIGN_LABELS or role in {"PERSONNEL", "LIVESTOCK"}:
        return "CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK"
    return "STRUCTURAL_CATEGORY_LABEL_NOT_LEXEME"


def _lexical_refs(line: dict[str, Any]) -> list[str]:
    """Accept only explicitly typed lexical evidence, never generic citations.

    R665-1 currently has no such field.  Keeping the reader explicit makes the
    future passing condition concrete without treating an arbitrary round ID or
    R664 witness event as proof of meaning.
    """
    refs: list[str] = []
    for key in ("lexical_evidence_refs", "lexical_semantics_evidence_refs"):
        value = line.get(key)
        if isinstance(value, list):
            refs.extend(str(item) for item in value if str(item).strip())
    confidence = line.get("confidence_evidence")
    if isinstance(confidence, dict):
        value = confidence.get("lexical_semantics")
        if isinstance(value, list):
            refs.extend(str(item) for item in value if str(item).strip())
    return list(dict.fromkeys(refs))


def audit_edition(edition: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, str]]]:
    confidence_counts: Counter[str] = Counter()
    display_counts: Counter[str] = Counter()
    provenance_counts: Counter[str] = Counter()
    ledger: list[dict[str, str]] = []
    total_lines = 0
    semantic_slots = 0
    with_generic_ref = 0
    all_with_generic_ref = 0
    with_r664 = 0
    with_typed_lexical_ref = 0

    for record in edition.get("records", []):
        rid = str(record.get("inscription_id", ""))
        for line in record.get("lines", []):
            total_lines += 1
            current = str(line.get("confidence", {}).get("lexical_semantics", "NONE"))
            confidence_counts[current] += 1
            if current == "NONE":
                continue

            slots = [
                slot for slot in line.get("structural_frame", {}).get("slots", [])
                if slot.get("role") in LEXICAL_TRIGGER_ROLES
            ]
            if not slots:
                raise AssertionError(
                    f"{rid}:{line.get('line_no')} has non-NONE lexical confidence without a trigger slot"
                )
            semantic_slots += len(slots)
            classes = [display_class(slot) for slot in slots]
            display_counts.update(classes)
            generic_refs = [
                str(slot["evidence_rounds"])
                for slot in slots if str(slot.get("evidence_rounds", "")).strip()
            ]
            with_generic_ref += int(bool(generic_refs))
            all_with_generic_ref += int(len(generic_refs) == len(slots))
            r664_events = line.get("diplomatic", {}).get("source_critical_event_ids", []) or []
            with_r664 += int(bool(r664_events))
            lexical_refs = _lexical_refs(line)
            with_typed_lexical_ref += int(bool(lexical_refs))

            if lexical_refs:
                provenance_status = "TYPED_LEXICAL_EVIDENCE_LINK_PRESENT_REVIEW_REQUIRED"
                recommendation = "REVIEW_TYPED_EVIDENCE_BEFORE_RETAINING_AXIS"
            else:
                provenance_status = "NO_TYPED_LEXICAL_EVIDENCE_LINK_IN_INTERFACE"
                recommendation = "SET_AXIS_NONE_AND_RETAIN_ONLY_TYPED_DISPLAY_LABEL"
            provenance_counts[provenance_status] += 1

            row = {
                "inscription_id": rid,
                "line_no": str(line.get("line_no", "")),
                "inherited_grade": str(line.get("inherited_grade", "")),
                "current_lexical_semantics": current,
                "trigger_surfaces": " | ".join(str(slot.get("surface", "")) for slot in slots),
                "display_classes": " | ".join(classes),
                "generic_round_refs": " | ".join(generic_refs),
                "r664_transcription_event_count": str(len(r664_events)),
                "typed_lexical_evidence_ref_count": str(len(lexical_refs)),
                "provenance_status": provenance_status,
                "recommended_lexical_semantics": "NONE" if not lexical_refs else "REVIEW",
                "recommended_display_action": recommendation,
            }
            ledger.append(row)

    non_none = sum(value for key, value in confidence_counts.items() if key != "NONE")
    assert len(ledger) == non_none
    assert semantic_slots == sum(display_counts.values())
    assert all(
        row["recommended_lexical_semantics"] != "HIGH" for row in ledger
    ), "a provenance audit must not promote lexical confidence"

    summary = {
        "unit": "R665_PHYSICAL_LINE",
        "lines_total": total_lines,
        "current_lexical_confidence": dict(sorted(confidence_counts.items())),
        "current_non_none_lines": non_none,
        "lexical_trigger_slots": semantic_slots,
        "display_class_slots": dict(sorted(display_counts.items())),
        "lines_with_any_generic_round_reference": with_generic_ref,
        "lines_with_all_trigger_slots_generically_referenced": all_with_generic_ref,
        "lines_with_r664_transcription_events": with_r664,
        "lines_with_typed_lexical_evidence_refs": with_typed_lexical_ref,
        "provenance_status_lines": dict(sorted(provenance_counts.items())),
    }
    return summary, ledger


def evaluate() -> tuple[dict[str, Any], list[dict[str, str]]]:
    source, source_meta = R665.load_source(R665.DEFAULT_SOURCE)
    baseline, baseline_meta = R665.load_baseline(R665.DEFAULT_BASELINE)
    alignment, alignment_meta = R665.load_alignment(R665.DEFAULT_ALIGNMENT)
    edition, r665_audit = R665.build_edition(source, baseline, alignment)
    coverage, ledger = audit_edition(edition)
    report = {
        "round": ROUND,
        "status": "LEXICAL_PROVENANCE_GAP_NOT_SEMANTIC_REFUTATION",
        "question": (
            "Does every non-NONE R665 lexical-semantics confidence carry a typed, "
            "independently inspectable lexical-evidence link?"
        ),
        "declared_inputs": {
            "r653_interpretive_source": portable(source_meta),
            "baseline": portable(baseline_meta),
            "r664_alignment": portable(alignment_meta),
            "r665_generator": {
                "path": R665_SCRIPT.relative_to(REPO).as_posix(),
                "byte_sha256": sha256_file(R665_SCRIPT),
                "schema_version": R665.SCHEMA_VERSION,
            },
        },
        "method": {
            "inclusion": "all R665 lines whose lexical_semantics axis is not NONE",
            "typed_lexical_evidence_rule": (
                "only a dedicated lexical_evidence_refs field qualifies; generic round "
                "citations and R664 transcription events do not"
            ),
            "display_classes": {
                "FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME": "operator/function gloss",
                "CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK": "catalogue/logogram label",
                "STRUCTURAL_CATEGORY_LABEL_NOT_LEXEME": "category membership or role label",
            },
            "statistics": "coverage counts only; no independence assumption or p-value",
        },
        "coverage": coverage,
        "r665_cross_check": {
            "records": r665_audit["records"],
            "lines": r665_audit["lines"],
            "hypotheses_rendered_by_default": r665_audit["hypotheses_rendered_by_default"],
        },
        "decision": {
            "typed_link_gate_pass": coverage["lines_with_typed_lexical_evidence_refs"]
            == coverage["current_non_none_lines"],
            "verdict": "CURRENT_LEXICAL_CONFIDENCE_AXIS_NOT_INDEPENDENTLY_AUDITABLE",
            "recommended_interface_change": (
                "Set current lexical confidence to NONE/NOT ASSESSED until typed lexical "
                "evidence is linked; retain English surfaces only under their display class."
            ),
            "claim_ceiling": (
                "This audit identifies an interface provenance gap. It does not refute a "
                "conventional logogram identification or a functional operator analysis."
            ),
            "promotion": False,
            "promotions": [],
        },
        "invariants": {
            "canonical_translation_writes": 0,
            "transliteration_changes": 0,
            "lexical_or_sign_value_promotions": 0,
            "r664_events_count_as_transcription_only": True,
            "generic_round_citations_count_as_lineage_only": True,
            "ledger_rows_equal_non_none_lines": len(ledger) == coverage["current_non_none_lines"],
        },
    }
    return report, ledger


def render_results(report: dict[str, Any]) -> str:
    coverage = report["coverage"]
    decision = report["decision"]
    lines = [
        "R674 semantic-claim provenance audit — deterministic run",
        "",
        f"lines audited: {coverage['lines_total']}",
        f"current non-NONE lexical lines: {coverage['current_non_none_lines']}",
        f"current lexical confidence: {coverage['current_lexical_confidence']}",
        f"lexical trigger slots: {coverage['lexical_trigger_slots']}",
        f"lines with any generic round reference: {coverage['lines_with_any_generic_round_reference']}",
        f"lines with R664 transcription events: {coverage['lines_with_r664_transcription_events']}",
        f"lines with typed lexical-evidence refs: {coverage['lines_with_typed_lexical_evidence_refs']}",
        "",
        f"typed-link gate pass: {decision['typed_link_gate_pass']}",
        f"verdict: {decision['verdict']}",
        "promotion: False",
        "",
        "Claim ceiling:",
        f"  {decision['claim_ceiling']}",
        "",
    ]
    return "\n".join(lines)


def write_outputs(report: dict[str, Any], ledger: list[dict[str, str]], report_dir: Path) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "semantic_claim_provenance.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with (report_dir / "lexical_provenance_ledger.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=LEDGER_FIELDS, delimiter="\t")
        writer.writeheader()
        writer.writerows(ledger)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT_DIR)
    parser.add_argument("--result", type=Path, default=DEFAULT_RESULT)
    args = parser.parse_args()
    report, ledger = evaluate()
    write_outputs(report, ledger, args.report_dir)
    result = render_results(report)
    args.result.write_text(result, encoding="utf-8")
    print(result, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
