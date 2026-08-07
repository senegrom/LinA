#!/usr/bin/env python3
"""Regenerate the repository's compact corpus exports with repo-relative paths."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def build_exports(
    inscriptions_path: Path,
    supplement_path: Path | None,
    tsv_path: Path,
    merged_path: Path,
) -> tuple[int, int]:
    inscriptions = load_json(inscriptions_path)
    if not isinstance(inscriptions, dict):
        raise ValueError("lineara.xyz corpus must be an object keyed by inscription id")

    supplement: list[dict[str, Any]] = []
    if supplement_path is not None and supplement_path.exists():
        raw = load_json(supplement_path)
        if not isinstance(raw, list):
            raise ValueError("lineara2 supplement must be a list")
        supplement = [row for row in raw if isinstance(row, dict)]

    tsv_path.parent.mkdir(parents=True, exist_ok=True)
    with tsv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "inscription_id",
                "site",
                "support",
                "context",
                "scribe",
                "findspot",
                "transliterated_words",
                "unicode_signs",
                "parsed_inscription",
            ]
        )
        for name, rec in sorted(inscriptions.items()):
            if not isinstance(rec, dict):
                continue
            translit = " ".join(
                str(value) for value in rec.get("transliteratedWords", []) if value != "\n"
            )
            signs = " ".join(str(value) for value in rec.get("words", []) if value != "\n")
            writer.writerow(
                [
                    name,
                    rec.get("site", ""),
                    rec.get("support", ""),
                    rec.get("context", ""),
                    rec.get("scribe", ""),
                    rec.get("findspot", ""),
                    translit,
                    signs,
                    rec.get("parsedInscription", ""),
                ]
            )

    supplement_by_name = {
        str(row.get("name")): row for row in supplement if row.get("name") not in (None, "")
    }
    merged: dict[str, dict[str, Any]] = {}
    for name, rec in inscriptions.items():
        if not isinstance(rec, dict):
            continue
        row = {
            "source": "lineara.xyz",
            "site": rec.get("site", ""),
            "support": rec.get("support", ""),
            "context": rec.get("context", ""),
            "scribe": rec.get("scribe", ""),
            "findspot": rec.get("findspot", ""),
            "transliteratedWords": rec.get("transliteratedWords", []),
            "words": rec.get("words", []),
            "parsedInscription": rec.get("parsedInscription", ""),
        }
        extra = supplement_by_name.get(name)
        if extra:
            row.update(
                {
                    "catalogue": extra.get("catalogue", ""),
                    "dimensions": extra.get("dimensions", ""),
                    "tabulatedWords": extra.get("tabulatedWords", []),
                    "tabulation": extra.get("tabulation", []),
                }
            )
        merged[name] = row

    for name, extra in supplement_by_name.items():
        if name not in merged:
            merged[name] = {
                "source": "lineara2",
                "catalogue": extra.get("catalogue", ""),
                "dimensions": extra.get("dimensions", ""),
                "tabulatedWords": extra.get("tabulatedWords", []),
                "tabulation": extra.get("tabulation", []),
            }

    merged_path.parent.mkdir(parents=True, exist_ok=True)
    merged_path.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return len(inscriptions), len(merged)


def build_parser() -> argparse.ArgumentParser:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inscriptions",
        type=Path,
        default=root / "data/lineara.xyz/inscriptions.json",
    )
    parser.add_argument(
        "--supplement",
        type=Path,
        default=root / "data/lineara2-inscriptions/supplement.json",
    )
    parser.add_argument("--tsv", type=Path, default=root / "data/linear_a_corpus.tsv")
    parser.add_argument(
        "--merged", type=Path, default=root / "data/linear_a_corpus_merged.json"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    base_count, merged_count = build_exports(
        args.inscriptions, args.supplement, args.tsv, args.merged
    )
    print(f"baseline records: {base_count}")
    print(f"merged records: {merged_count}")
    print(f"wrote {args.tsv}")
    print(f"wrote {args.merged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
