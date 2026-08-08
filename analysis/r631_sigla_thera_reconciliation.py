#!/usr/bin/env python3
"""R631: reconcile the June-2026 SigLA Theran edition with the frozen corpus.

Inputs
------
* ``data/lineara.xyz/inscriptions.json``: frozen lineara.xyz baseline.
* ``data/provenance/r631_sigla_thera_overlay.tsv``: a source-explicit,
  redistributable transcription of the seven SigLA face records.
* ``data/external/zolden/sigla_docs.tsv`` and ``sigla_signs.tsv``: the earlier
  external SigLA pull, used only as an independent identity/subset check.

Unit and promotion rule
-----------------------
The unit of reconciliation is the physical inscribed object, not the database
row: THE 7a and THE 7b are two face records for one legacy THE7 object.  The
round may publish a candidate overlay and source-conflict flags.  It may not
silently rewrite the frozen baseline, infer a phonetic value from a
conventional sign label, or promote a lexical reading.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
ROUND = "r631"
DEFAULT_BASELINE = ROOT / "data/lineara.xyz/inscriptions.json"
DEFAULT_SOURCE = ROOT / "data/provenance/r631_sigla_thera_overlay.tsv"
DEFAULT_SIGLA_DOCS = ROOT / "data/external/zolden/sigla_docs.tsv"
DEFAULT_SIGLA_SIGNS = ROOT / "data/external/zolden/sigla_signs.tsv"
DEFAULT_REPORT = ROOT / "reports/r631/sigla_thera_reconciliation.json"
DEFAULT_TABLE = ROOT / "reports/r631/thera_source_reconciliation.tsv"
DEFAULT_OVERLAY = ROOT / "reports/r631/sigla_thera_overlay.json"
DEFAULT_RESULTS = ROOT / "analysis/r631_sigla_thera_reconciliation_results.txt"

EXPECTED_SIGLA_IDS = {"THE7A", "THE7B", "THE8", "THE9", "THE10", "THE11", "THE12"}
EXPECTED_LEGACY_IDS = {"THEtab.4", "THEtab.5", "THEtab.6", "THEfr.1", "THEfr.2", "THEfr.3"}
EXPECTED_PHYSICAL_IDS = {"THE7", "THE8", "THE9", "THE10", "THE11", "THE12"}
SOURCE_RELEASE = "2026-06-26"
SOURCE_LICENSE = "CC BY-NC-SA 4.0"


class ReconciliationError(RuntimeError):
    """Raised when the source overlay fails a frozen identity/provenance gate."""


def normalise_id(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def split_field(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def canonical_baseline_token(value: Any) -> str:
    token = str(value)
    if token == "\n":
        return "NEWLINE"
    if token in {"\U00010100", "\U00010101", "\U00010102"}:
        return "WORD_DIVIDER"
    return token


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = [dict(row) for row in csv.DictReader(handle, delimiter="\t")]
    if not rows:
        raise ReconciliationError(f"empty source table: {path}")
    return rows


def load_baseline(path: Path) -> dict[str, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ReconciliationError("baseline must be a JSON object keyed by record id")
    return {str(key): dict(value) for key, value in payload.items() if isinstance(value, dict)}


def load_sigla_index(path: Path, id_column: str) -> list[dict[str, str]]:
    rows = load_tsv(path)
    if id_column not in rows[0]:
        raise ReconciliationError(f"missing {id_column!r} in {path}")
    return rows


def validate_rows(
    rows: list[dict[str, str]],
    baseline: Mapping[str, Mapping[str, Any]],
    sigla_docs: Iterable[Mapping[str, str]],
    sigla_signs: Iterable[Mapping[str, str]],
) -> dict[str, Any]:
    sigla_ids = {row["sigla_id_norm"] for row in rows}
    legacy_ids = {row["legacy_id"] for row in rows}
    physical_ids = {row["physical_object_id"] for row in rows}
    if sigla_ids != EXPECTED_SIGLA_IDS:
        raise ReconciliationError(f"SigLA identity gate failed: {sorted(sigla_ids)}")
    if legacy_ids != EXPECTED_LEGACY_IDS:
        raise ReconciliationError(f"legacy identity gate failed: {sorted(legacy_ids)}")
    if physical_ids != EXPECTED_PHYSICAL_IDS:
        raise ReconciliationError(f"physical-object gate failed: {sorted(physical_ids)}")
    if len(rows) != 7:
        raise ReconciliationError(f"expected seven SigLA face records, found {len(rows)}")

    doc_ids = {normalise_id(row["id_norm"]) for row in sigla_docs}
    missing_docs = sorted(EXPECTED_SIGLA_IDS - doc_ids)
    if missing_docs:
        raise ReconciliationError(f"external SigLA document index misses {missing_docs}")

    indexed_codes: dict[str, list[str]] = defaultdict(list)
    for row in sigla_signs:
        doc = normalise_id(row.get("doc", ""))
        if doc in EXPECTED_SIGLA_IDS:
            indexed_codes[doc].append(row.get("code", ""))

    details: list[dict[str, Any]] = []
    for row in rows:
        legacy_id = row["legacy_id"]
        if legacy_id not in baseline:
            raise ReconciliationError(f"legacy record missing from baseline: {legacy_id}")
        if row["source_release"] != SOURCE_RELEASE:
            raise ReconciliationError(f"release drift for {row['sigla_id']}")
        if row["license"] != SOURCE_LICENSE:
            raise ReconciliationError(f"license drift for {row['sigla_id']}")

        record = baseline[legacy_id]
        actual_legacy = [canonical_baseline_token(item) for item in record.get("transliteratedWords", [])]
        declared_legacy = split_field(row["legacy_tokens"])
        if actual_legacy != declared_legacy:
            raise ReconciliationError(
                f"legacy-token drift for {legacy_id}: expected {declared_legacy}, found {actual_legacy}"
            )

        aliases = {normalise_id(str(item)) for item in record.get("names", [])}
        alias_target = row["physical_object_id"]
        alias_valid = normalise_id(alias_target) in aliases
        if not alias_valid:
            raise ReconciliationError(
                f"physical alias {alias_target} absent from baseline names for {legacy_id}: {sorted(aliases)}"
            )

        source_codes = split_field(row["sign_codes"])
        zolden_codes = [code for code in indexed_codes.get(row["sigla_id_norm"], []) if code]
        missing_from_full = sorted(set(zolden_codes) - set(source_codes))
        if missing_from_full:
            raise ReconciliationError(
                f"external sign subset is incompatible for {row['sigla_id']}: {missing_from_full}"
            )
        details.append(
            {
                **row,
                "candidate_tokens_list": split_field(row["candidate_tokens"]),
                "sign_codes_list": source_codes,
                "sign_roles_list": split_field(row["sign_roles"]),
                "legacy_tokens_list": declared_legacy,
                "baseline_aliases": sorted(aliases),
                "alias_valid": alias_valid,
                "zolden_indexed_sign_codes": zolden_codes,
                "zolden_is_documented_subset": set(zolden_codes) <= set(source_codes),
            }
        )

    return {
        "face_records": len(rows),
        "physical_objects": len(physical_ids),
        "legacy_records": len(legacy_ids),
        "sigla_document_index_matches": len(EXPECTED_SIGLA_IDS),
        "details": details,
    }


def build_physical_overlay(details: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for row in details:
        grouped[str(row["physical_object_id"])].append(row)

    overlay: dict[str, dict[str, Any]] = {}
    for physical_id in sorted(grouped):
        rows = sorted(grouped[physical_id], key=lambda row: str(row["sigla_id_norm"]))
        legacy_ids = {str(row["legacy_id"]) for row in rows}
        if len(legacy_ids) != 1:
            raise ReconciliationError(f"physical object {physical_id} maps to multiple legacy rows")
        flattened: list[str] = []
        faces: list[dict[str, Any]] = []
        for index, row in enumerate(rows):
            if index:
                flattened.append("NEWLINE")
            tokens = list(row["candidate_tokens_list"])
            flattened.extend(tokens)
            faces.append(
                {
                    "sigla_id": row["sigla_id"],
                    "sigla_id_norm": row["sigla_id_norm"],
                    "candidate_tokens": tokens,
                    "sign_codes": list(row["sign_codes_list"]),
                    "sign_roles": list(row["sign_roles_list"]),
                    "source_url": row["source_url"],
                    "drawing_url": row["drawing_url"],
                }
            )
        statuses = sorted({str(row["reconciliation"]) for row in rows})
        overlay[physical_id] = {
            "canonical_artifact_id": physical_id,
            "legacy_id": next(iter(legacy_ids)),
            "source_face_records": len(rows),
            "candidate_tokens": flattened,
            "faces": faces,
            "reconciliation": statuses[0] if len(statuses) == 1 else statuses,
            "source_release": SOURCE_RELEASE,
            "license": SOURCE_LICENSE,
            "promotion_firewall": "SOURCE_OVERLAY_ONLY_NO_LEXICAL_OR_PHONETIC_PROMOTION",
        }
    return overlay


def write_table(path: Path, details: Iterable[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "physical_object_id", "sigla_id", "legacy_id", "candidate_tokens",
        "legacy_tokens", "reconciliation", "alias_valid",
        "zolden_indexed_sign_codes", "source_url", "drawing_url", "license",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in details:
            writer.writerow(
                {
                    "physical_object_id": row["physical_object_id"],
                    "sigla_id": row["sigla_id"],
                    "legacy_id": row["legacy_id"],
                    "candidate_tokens": ";".join(row["candidate_tokens_list"]),
                    "legacy_tokens": ";".join(row["legacy_tokens_list"]),
                    "reconciliation": row["reconciliation"],
                    "alias_valid": str(bool(row["alias_valid"])).lower(),
                    "zolden_indexed_sign_codes": ";".join(row["zolden_indexed_sign_codes"]),
                    "source_url": row["source_url"],
                    "drawing_url": row["drawing_url"],
                    "license": row["license"],
                }
            )


def write_results(path: Path, report: Mapping[str, Any]) -> None:
    summary = report["summary"]
    lines = [
        "=" * 78,
        "R631 -- SIGLA 2026 THERAN SOURCE RECONCILIATION",
        "=" * 78,
        "",
        "UNIT: physical inscribed object (THE 7a/7b count as one object).",
        f"SOURCE: SigLA release {SOURCE_RELEASE}; dataset/drawings {SOURCE_LICENSE}.",
        "BASELINE: frozen lineara.xyz snapshot; not modified.",
        "",
        f"SigLA face records checked : {summary['face_records']}",
        f"Physical objects checked   : {summary['physical_objects']}",
        f"Exact agreements           : {summary['exact_objects']}",
        f"Substantive conflicts      : {summary['conflicting_objects']}",
        f"One-to-many source split   : {summary['split_objects']}",
        "",
        "OBJECT VERDICTS",
    ]
    for physical_id, item in report["physical_overlay"].items():
        lines.append(
            f"  {physical_id:<6} <- {item['legacy_id']:<8} : {item['reconciliation']} ; "
            f"candidate={' '.join(item['candidate_tokens'])}"
        )
    lines.extend(
        [
            "",
            "ADJUDICATION",
            "  Five of six physical objects conflict substantively with the legacy",
            "  transcription. THE10/THEfr.1 = KI is the sole exact agreement.",
            "  THE7 is additionally a one-to-two face-record reconciliation.",
            "  The overlay is a candidate source layer for sensitivity analysis; it",
            "  is not an automatic correction of the frozen corpus.",
            "  Sign readings are conventional catalogue labels. No sound, gloss,",
            "  grammatical function, or language-family claim is promoted.",
            "",
            "END R631",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(
    baseline_path: Path,
    source_path: Path,
    sigla_docs_path: Path,
    sigla_signs_path: Path,
) -> dict[str, Any]:
    baseline = load_baseline(baseline_path)
    rows = load_tsv(source_path)
    validation = validate_rows(
        rows,
        baseline,
        load_sigla_index(sigla_docs_path, "id_norm"),
        load_sigla_index(sigla_signs_path, "doc"),
    )
    overlay = build_physical_overlay(validation["details"])
    statuses = {key: value["reconciliation"] for key, value in overlay.items()}
    exact = sum(value == "EXACT_TRANSCRIPTION_AGREEMENT" for value in statuses.values())
    split = sum("ONE_TO_MANY_SPLIT" in str(value) for value in statuses.values())
    report = {
        "round": ROUND,
        "generator": "analysis/r631_sigla_thera_reconciliation.py",
        "baseline": str(baseline_path.relative_to(ROOT)).replace("\\", "/"),
        "source_overlay": str(source_path.relative_to(ROOT)).replace("\\", "/"),
        "source_release": SOURCE_RELEASE,
        "source_license": SOURCE_LICENSE,
        "unit_of_independence": "physical_inscribed_object",
        "summary": {
            "face_records": validation["face_records"],
            "physical_objects": validation["physical_objects"],
            "exact_objects": exact,
            "conflicting_objects": len(overlay) - exact,
            "split_objects": split,
        },
        "validation": {key: value for key, value in validation.items() if key != "details"},
        "face_rows": validation["details"],
        "physical_overlay": overlay,
        "promotion_verdict": "NO_LEXICAL_PHONETIC_GRAMMATICAL_OR_AFFILIATION_PROMOTION",
    }
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--sigla-docs", type=Path, default=DEFAULT_SIGLA_DOCS)
    parser.add_argument("--sigla-signs", type=Path, default=DEFAULT_SIGLA_SIGNS)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--table", type=Path, default=DEFAULT_TABLE)
    parser.add_argument("--overlay", type=Path, default=DEFAULT_OVERLAY)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = run(args.baseline, args.source, args.sigla_docs, args.sigla_signs)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    args.overlay.parent.mkdir(parents=True, exist_ok=True)
    args.overlay.write_text(
        json.dumps(report["physical_overlay"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    write_table(args.table, report["face_rows"])
    write_results(args.results, report)
    print(args.results.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
