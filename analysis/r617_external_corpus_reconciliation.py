#!/usr/bin/env python3
"""R617: conservative external-corpus reconciliation and prediction scoring.

This round compares the repository's frozen lineara.xyz snapshot with an
explicit candidate snapshot.  It delegates the low-level comparison to
``tools/corpus_delta.py`` and then scores the pre-registered R563 prediction
ledger *before* any model retraining.

The scoring is intentionally conservative.  A newly relevant find class is
reported as TRIGGERED or UNDERPOWERED, never as support merely because a new
record resembles an existing claim.  Exact hypothesis tests remain the
responsibility of their named follow-up rounds.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
PINNED_UPSTREAM_SHA = "43fe7cf1abc8e6bb1ea3228c3a1bd5938709620a"
DEFAULT_BASELINE = ROOT / "data/lineara.xyz/inscriptions.json"
DEFAULT_CANDIDATE = ROOT / "data/intake/upstream/inscriptions.json"
DEFAULT_CROSSWALK = ROOT / "data/provenance/rila_s1_crosswalk.tsv"
DEFAULT_DELTA_JSON = ROOT / "reports/r617_corpus_delta.json"
DEFAULT_DELTA_MD = ROOT / "reports/r617_corpus_delta.md"
DEFAULT_SCORECARD = ROOT / "reports/r617_prediction_scorecard.tsv"
DEFAULT_RESULTS = ROOT / "analysis/r617_external_corpus_reconciliation_results.txt"
DEFAULT_LEDGER_SOURCE = ROOT / "analysis/r563_predictions_ledger.py"

OFF_ISLAND_SITES = {
    "THERA",
    "KEA",
    "MILETOS",
    "MILOS",
    "MYCENAE",
    "SAMOTHRACE",
    "KYTHERA",
    "TROY",
    "TIRYNS",
    "TEL HAROR",
    "MARGIANA",
    "HAGIOS STEPHANOS",
    "AYIOS STEPHANOS",
}
SEALING_SUPPORT_MARKERS = ("NODULE", "ROUNDEL", "SEAL", "WA", "WB", "WC", "WD", "WE", "WG", "WY")
TABLET_SUPPORT_MARKERS = ("TABLET", "BAR", "LAMELLA")


class ReconciliationError(RuntimeError):
    """Raised when a source cannot be scored without unsafe assumptions."""


def _safe_ast_value(node: ast.AST) -> Any:
    """Evaluate the tiny literal subset used by the R563 LEDGER constant."""

    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.List):
        return [_safe_ast_value(item) for item in node.elts]
    if isinstance(node, ast.Tuple):
        return tuple(_safe_ast_value(item) for item in node.elts)
    if isinstance(node, ast.Dict):
        return {
            _safe_ast_value(key): _safe_ast_value(value)
            for key, value in zip(node.keys, node.values)
        }
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict":
        if node.args:
            raise ReconciliationError("R563 LEDGER dict calls unexpectedly use positional arguments")
        return {keyword.arg: _safe_ast_value(keyword.value) for keyword in node.keywords}
    raise ReconciliationError(f"unsupported AST node in R563 LEDGER: {type(node).__name__}")


def load_prediction_ledger(path: Path) -> list[dict[str, Any]]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(target, ast.Name) and target.id == "LEDGER" for target in node.targets):
            value = _safe_ast_value(node.value)
            if not isinstance(value, list):
                raise ReconciliationError("R563 LEDGER is not a list")
            rows = [dict(item) for item in value]
            ids = [str(item.get("id", "")) for item in rows]
            if len(rows) != 35 or ids != [f"P{index:02d}" for index in range(1, 36)]:
                raise ReconciliationError(
                    f"R563 LEDGER identity gate failed: {len(rows)} rows, ids {ids[:3]}...{ids[-3:]}"
                )
            return rows
    raise ReconciliationError("R563 LEDGER assignment not found")


def load_json_object(path: Path) -> dict[str, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ReconciliationError(f"{path} must be an object keyed by record id")
    result: dict[str, dict[str, Any]] = {}
    for key, value in payload.items():
        if not isinstance(value, dict):
            raise ReconciliationError(f"record {key!r} in {path} is not an object")
        result[str(key)] = value
    return result


def _upper(value: Any) -> str:
    return str(value or "").strip().upper()


def _is_tablet(record: Mapping[str, Any]) -> bool:
    support = _upper(record.get("support"))
    return any(marker in support for marker in TABLET_SUPPORT_MARKERS)


def _is_sealing(record: Mapping[str, Any]) -> bool:
    support = _upper(record.get("support"))
    return any(marker in support for marker in SEALING_SUPPORT_MARKERS)


def _is_libation_or_z(record_id: str, record: Mapping[str, Any]) -> bool:
    """Identify cult/libation evidence without treating every Zg/Zb object as Za."""

    support = _upper(record.get("support"))
    # True Za series use a mixed-case series marker after a site prefix
    # (for example IOZa2 or PRZa1). Zakros tablets start with uppercase
    # ZA and must not be swept into the cult register.
    za_series = bool(re.match(r"^[A-Z]{2,5}Za\d", record_id))
    return za_series or any(marker in support for marker in ("STONE", "LIBATION", "OFFERING"))


def _is_mm(record: Mapping[str, Any]) -> bool:
    context = _upper(record.get("context"))
    return "MM" in context


def _candidate_record(candidate: Mapping[str, dict[str, Any]], record_id: str) -> dict[str, Any]:
    if record_id in candidate:
        return candidate[record_id]
    key = re.sub(r"[^A-Z0-9]+", "", record_id.upper())
    matches = [
        value
        for candidate_id, value in candidate.items()
        if re.sub(r"[^A-Z0-9]+", "", candidate_id.upper()) == key
    ]
    return matches[0] if len(matches) == 1 else {}


def infer_find_classes(delta: Mapping[str, Any], candidate: Mapping[str, dict[str, Any]]) -> tuple[set[str], dict[str, Any]]:
    """Classify additions separately from corrections and re-editions.

    R563 defines FC-A--G and FC-J as genuinely new written material.
    Transcription, join, support, and attribution corrections belong to
    FC-H. Mixing those channels would falsely turn six corrected numbers
    into six newly excavated tablets.
    """

    added = [str(item) for item in delta.get("added_records", [])]
    removed = [str(item) for item in delta.get("removed_records", [])]
    changed = [str(item.get("candidate_id", "")) for item in delta.get("changed_records", [])]
    metadata_ids = sorted(
        {
            str(item.get("candidate_id", ""))
            for item in delta.get("metadata_changes", [])
            if str(item.get("candidate_id", ""))
        }
    )
    added_records = [(record_id, _candidate_record(candidate, record_id)) for record_id in added]
    correction_ids = sorted(set(changed) | set(metadata_ids) | set(removed))

    classes: set[str] = set()
    diagnostics: dict[str, Any] = {
        "added": len(added),
        "removed": len(removed),
        "changed_text": len(changed),
        "metadata_change_records": len(metadata_ids),
        "corrected_or_reclassified_records": len(correction_ids),
        "added_ht_tablets": 0,
        "added_non_ht_tablets": 0,
        "added_kh_tablets": 0,
        "added_kh_roundels": 0,
        "added_libation_or_za": 0,
        "added_mm": 0,
        "added_off_island": 0,
        "added_sealings_by_site": {},
    }

    if added:
        classes.add("FC-J")
    if correction_ids:
        classes.add("FC-H")

    sealings_by_site: Counter[str] = Counter()
    for record_id, record in added_records:
        site = _upper(record.get("site"))
        rid = record_id.upper()
        if rid.startswith("HT") and _is_tablet(record):
            diagnostics["added_ht_tablets"] += 1
        if not rid.startswith("HT") and _is_tablet(record):
            diagnostics["added_non_ht_tablets"] += 1
        if rid.startswith("KH") and _is_tablet(record):
            diagnostics["added_kh_tablets"] += 1
        if rid.startswith("KH") and (_is_sealing(record) or "WC" in rid):
            diagnostics["added_kh_roundels"] += 1
        if _is_libation_or_z(record_id, record):
            diagnostics["added_libation_or_za"] += 1
        if _is_mm(record):
            diagnostics["added_mm"] += 1
        if site in OFF_ISLAND_SITES:
            diagnostics["added_off_island"] += 1
        if _is_sealing(record):
            sealings_by_site[site or "<UNKNOWN>"] += 1

    diagnostics["added_sealings_by_site"] = dict(sorted(sealings_by_site.items()))
    if diagnostics["added_ht_tablets"]:
        classes.add("FC-B")
    if diagnostics["added_non_ht_tablets"]:
        classes.add("FC-A")
    if diagnostics["added_kh_tablets"] and diagnostics["added_kh_roundels"]:
        classes.add("FC-C")
    if any(count >= 15 for count in sealings_by_site.values()):
        classes.add("FC-D")
    if diagnostics["added_libation_or_za"]:
        classes.add("FC-E")
    if diagnostics["added_mm"]:
        classes.add("FC-F")
    if diagnostics["added_off_island"]:
        classes.add("FC-G")
    # FC-I can only be triggered by a bilingual/digraphic publication or
    # a protocol-passing reading; corpus growth alone never triggers it.
    return classes, diagnostics


def _status_for_prediction(entry: Mapping[str, Any], event_classes: set[str], diagnostics: Mapping[str, Any]) -> tuple[str, str]:
    prediction_id = str(entry.get("id", ""))
    relevant = sorted(set(entry.get("fc", [])) & event_classes)
    if prediction_id == "P35":
        return "NON_PREDICTION", "Affiliation slot remains explicitly unpredicted; no language-family update is permitted."
    if not relevant:
        return "NOT_TRIGGERED", "No registered find class for this prediction occurred in the candidate delta."

    # Trigger text contains heterogeneous quantities (documents, clean
    # entries, slot pairs, hands, signs). A generic record count cannot
    # establish any of those power gates. Register the exact named test as
    # due instead of manufacturing a power or evidential verdict.
    return (
        "TRIGGERED_REQUIRES_NAMED_TEST",
        f"Relevant find class {','.join(relevant)} occurred. Run the prediction's registered instrument at its stated unit of analysis; no automatic support, contradiction, or power verdict assigned.",
    )


def write_scorecard(path: Path, ledger: Iterable[Mapping[str, Any]], event_classes: set[str], diagnostics: Mapping[str, Any]) -> Counter[str]:
    path.parent.mkdir(parents=True, exist_ok=True)
    counts: Counter[str] = Counter()
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "prediction_id",
                "title",
                "severity",
                "registered_find_classes",
                "event_find_classes",
                "status",
                "reason",
                "sources",
            ]
        )
        for entry in ledger:
            status, reason = _status_for_prediction(entry, event_classes, diagnostics)
            counts[status] += 1
            writer.writerow(
                [
                    entry.get("id", ""),
                    entry.get("title", ""),
                    entry.get("severity", ""),
                    ",".join(entry.get("fc", [])),
                    ",".join(sorted(set(entry.get("fc", [])) & event_classes)),
                    status,
                    reason,
                    entry.get("sources", ""),
                ]
            )
    return counts


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def run_delta_tool(
    baseline: Path,
    candidate: Path,
    crosswalk: Path | None,
    delta_json: Path,
    delta_md: Path,
) -> dict[str, Any]:
    command = [
        sys.executable,
        str(ROOT / "tools/corpus_delta.py"),
        _display_path(baseline),
        _display_path(candidate),
        "--markdown",
        _display_path(delta_md),
        "--json",
        _display_path(delta_json),
    ]
    if crosswalk is not None and crosswalk.exists():
        command.extend(["--crosswalk", _display_path(crosswalk)])
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    if completed.returncode != 0:
        raise ReconciliationError(
            "corpus_delta failed:\n" + completed.stdout + "\n" + completed.stderr
        )
    return json.loads(delta_json.read_text(encoding="utf-8"))


def write_results(
    path: Path,
    baseline: Path,
    candidate: Path,
    delta: Mapping[str, Any],
    event_classes: set[str],
    diagnostics: Mapping[str, Any],
    score_counts: Mapping[str, int],
) -> None:
    lines = [
        "=" * 78,
        "R617 -- EXTERNAL CORPUS RECONCILIATION AND FROZEN-PREDICTION SCORING",
        "=" * 78,
        "",
        f"Baseline:  {_display_path(baseline)}",
        f"Candidate: {_display_path(candidate)}",
        f"Pinned public upstream commit: {PINNED_UPSTREAM_SHA}",
        "Upstream duplicate-key audit: reports/r617_upstream_duplicate_keys.json",
        "",
        "CORPUS DELTA",
        f"  baseline records : {delta.get('baseline_records')}",
        f"  candidate records: {delta.get('candidate_records')}",
        f"  matched records  : {delta.get('matched_records')}",
        f"  added            : {len(delta.get('added_records', []))}",
        f"  removed          : {len(delta.get('removed_records', []))}",
        f"  changed text     : {len(delta.get('changed_records', []))}",
        f"  metadata changes : {len(delta.get('metadata_changes', []))}",
        f"  threshold crosses: {len(delta.get('threshold_crossings', []))}",
        "",
        "EVENT CLASSIFICATION",
        f"  registered find classes fired: {', '.join(sorted(event_classes)) or 'none'}",
    ]
    for key, value in diagnostics.items():
        lines.append(f"  {key}: {value}")
    lines.extend(
        [
            "",
            "R563 SCORECARD",
        ]
    )
    for status, count in sorted(score_counts.items()):
        lines.append(f"  {status}: {count}")
    lines.extend(
        [
            "",
            "ADJUDICATION",
            "  No prediction is scored SUPPORT merely because its find class fired.",
            "  TRIGGERED rows require the exact named test from R563; UNDERPOWERED is",
            "  first-class and does not count against or in favour of the prediction.",
            "  FC-I (bilingual/protocol-passing reading) is never inferred from ordinary",
            "  corpus growth. The affiliation firewall therefore remains intact.",
            "",
            "RILA-S1 STATUS",
            "  The full 107-document RILA-S1 reconciliation is not claimed here. The",
            "  authoritative frontmatter/index is access-restricted and no exact,",
            "  redistribution-permitted machine-readable transcription has been supplied.",
            "  This round establishes the deterministic crosswalk/delta machinery and",
            "  scores the currently public upstream revisions without silently treating",
            "  database record counts as physical-document counts.",
            "",
            "END R617",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--crosswalk", type=Path, default=DEFAULT_CROSSWALK)
    parser.add_argument("--delta-json", type=Path, default=DEFAULT_DELTA_JSON)
    parser.add_argument("--delta-markdown", type=Path, default=DEFAULT_DELTA_MD)
    parser.add_argument("--scorecard", type=Path, default=DEFAULT_SCORECARD)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--ledger-source", type=Path, default=DEFAULT_LEDGER_SOURCE)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.baseline.exists():
        raise ReconciliationError(f"baseline missing: {args.baseline}")
    if not args.candidate.exists():
        raise ReconciliationError(
            f"candidate missing: {args.candidate}; run tools/lineara_js_to_json.py on the pinned upstream source"
        )
    delta = run_delta_tool(
        args.baseline,
        args.candidate,
        args.crosswalk if args.crosswalk.exists() else None,
        args.delta_json,
        args.delta_markdown,
    )
    candidate = load_json_object(args.candidate)
    event_classes, diagnostics = infer_find_classes(delta, candidate)
    ledger = load_prediction_ledger(args.ledger_source)
    score_counts = write_scorecard(args.scorecard, ledger, event_classes, diagnostics)
    write_results(
        args.results,
        args.baseline,
        args.candidate,
        delta,
        event_classes,
        diagnostics,
        score_counts,
    )
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
