#!/usr/bin/env python3
"""Reconcile canonical CHIC objects with a secondary CH discovery index.

Only exact aliases declared on the canonical object are used.  The tool never
fuzzily matches document IDs and never copies a secondary reading into the
canonical layer.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: JSONL row is not an object")
            rows.append(value)
    return rows


def _aliases(row: dict[str, Any]) -> set[str]:
    values = {
        str(row.get("document_id", "")).strip(),
        str(row.get("chic_number", "")).strip(),
    }
    raw = row.get("aliases", "")
    if isinstance(raw, list):
        values.update(str(item).strip() for item in raw)
    else:
        values.update(item.strip() for item in str(raw).split("|"))
    return {value for value in values if value}


def reconcile(
    canonical: list[dict[str, Any]], secondary: list[dict[str, Any]]
) -> dict[str, Any]:
    alias_map: dict[str, set[str]] = defaultdict(set)
    canonical_by_id: dict[str, dict[str, Any]] = {}
    for row in canonical:
        document_id = str(row.get("document_id", "")).strip()
        if not document_id:
            raise ValueError("canonical row lacks document_id")
        canonical_by_id[document_id] = row
        for alias in _aliases(row):
            alias_map[alias].add(document_id)

    matches: list[dict[str, Any]] = []
    ambiguous: list[dict[str, Any]] = []
    unmatched: list[dict[str, Any]] = []
    for row in secondary:
        candidates = {
            str(row.get("document_id", "")).strip(),
            str(row.get("source_record_name", "")).strip(),
        }
        candidates.discard("")
        resolved: set[str] = set()
        matched_aliases: list[str] = []
        for candidate in sorted(candidates):
            mapped = alias_map.get(candidate, set())
            if mapped:
                matched_aliases.append(candidate)
                resolved.update(mapped)
        record = {
            "secondary_document_id": str(row.get("document_id", "")),
            "secondary_source_record_name": str(row.get("source_record_name", "")),
            "matched_aliases": matched_aliases,
            "canonical_candidates": sorted(resolved),
        }
        if len(resolved) == 1:
            record["canonical_document_id"] = next(iter(resolved))
            record["status"] = "EXACT_ALIAS_MATCH"
            matches.append(record)
        elif len(resolved) > 1:
            record["status"] = "AMBIGUOUS_EXACT_ALIAS"
            ambiguous.append(record)
        else:
            record["status"] = "UNMATCHED"
            unmatched.append(record)

    return {
        "status": "COMPLETE",
        "matching_policy": "exact aliases declared on canonical objects only",
        "canonical_documents": len(canonical),
        "secondary_documents": len(secondary),
        "exact_matches": len(matches),
        "ambiguous": len(ambiguous),
        "unmatched": len(unmatched),
        "matches": matches,
        "ambiguous_rows": ambiguous,
        "unmatched_rows": unmatched,
        "evidence_boundary": (
            "The reconciliation maps identity only. Secondary signs, transliterations, "
            "glosses and metadata never overwrite canonical fields."
        ),
    }


def _write_tsv(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    fields = (
        "secondary_document_id",
        "secondary_source_record_name",
        "matched_aliases",
        "canonical_candidates",
        "canonical_document_id",
        "status",
    )
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            flat = dict(row)
            flat["matched_aliases"] = "|".join(row.get("matched_aliases", []))
            flat["canonical_candidates"] = "|".join(row.get("canonical_candidates", []))
            writer.writerow(flat)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("canonical_documents", type=Path)
    parser.add_argument("secondary_documents", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/cretan_hieroglyphic/source_reconciliation"),
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    result = reconcile(
        read_jsonl(args.canonical_documents), read_jsonl(args.secondary_documents)
    )
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "reconciliation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    all_rows = result["matches"] + result["ambiguous_rows"] + result["unmatched_rows"]
    _write_tsv(args.output / "reconciliation.tsv", all_rows)
    print(json.dumps({key: result[key] for key in ("exact_matches", "ambiguous", "unmatched")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
