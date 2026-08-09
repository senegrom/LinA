#!/usr/bin/env python3
"""Validate an authoritative, page-attributed CHIC transcription intake.

The validator is deliberately strict.  It accepts neither fuzzy aliases nor
silent token renumbering and never converts a source sign into a normalised or
phonetic value.  Successful validation emits canonical JSONL/TSV surfaces that
retain the source edition, page, figure, uncertainty, allograph, and separator
fields needed for later adjudication.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

DOCUMENT_REQUIRED = (
    "document_id",
    "chic_number",
    "source_id",
    "source_page",
)
SIGN_REQUIRED = (
    "document_id",
    "face",
    "line",
    "token_index",
    "source_sign_id",
    "token_type",
    "uncertainty",
    "source_id",
    "source_page",
)
TOKEN_TYPES = {
    "SYLLABOGRAM",
    "LOGOGRAM",
    "NUMERAL",
    "FRACTION",
    "SEPARATOR",
    "PUNCTUATION",
    "LACUNA",
    "DAMAGE",
    "IMAGE_OR_SIGN_UNCERTAIN",
    "OTHER",
}
UNCERTAINTY = {
    "SECURE",
    "PROBABLE",
    "UNCERTAIN",
    "RESTORED",
    "DAMAGED",
    "UNREADABLE",
    "IMAGE_OR_SIGN_UNCERTAIN",
}
PAGE_RE = re.compile(r"^[0-9]+(?:[-–][0-9]+)?$")
TOKEN_INDEX_RE = re.compile(r"^[1-9][0-9]*$")


class IntakeError(ValueError):
    pass


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise IntakeError(f"{path}: missing header")
        return list(reader.fieldnames), [dict(row) for row in reader]


def _require_columns(path: Path, columns: list[str], required: tuple[str, ...]) -> None:
    missing = [name for name in required if name not in columns]
    if missing:
        raise IntakeError(f"{path}: missing columns {', '.join(missing)}")


def _aliases(raw: str) -> list[str]:
    return [item.strip() for item in raw.split("|") if item.strip()]


def validate(
    documents_path: Path,
    signs_path: Path,
) -> tuple[list[dict[str, str]], list[dict[str, str]], dict[str, Any]]:
    doc_columns, documents = read_tsv(documents_path)
    sign_columns, signs = read_tsv(signs_path)
    _require_columns(documents_path, doc_columns, DOCUMENT_REQUIRED)
    _require_columns(signs_path, sign_columns, SIGN_REQUIRED)

    errors: list[str] = []
    doc_ids: dict[str, int] = {}
    chic_numbers: dict[str, str] = {}
    aliases: dict[str, str] = {}
    all_identifiers: dict[str, str] = {}

    def register_identifier(value: str, document_id: str, row_number: int, kind: str) -> None:
        if not value:
            return
        existing = all_identifiers.get(value)
        if existing is not None and existing != document_id:
            errors.append(
                f"{documents_path}:{row_number}: {kind} {value!r} collides across "
                f"objects {existing!r} and {document_id!r}"
            )
        else:
            all_identifiers[value] = document_id

    for row_number, row in enumerate(documents, 2):
        document_id = row.get("document_id", "").strip()
        chic = row.get("chic_number", "").strip()
        source_page = row.get("source_page", "").strip()
        source_id = row.get("source_id", "").strip()
        if not document_id:
            errors.append(f"{documents_path}:{row_number}: empty document_id")
        elif document_id in doc_ids:
            errors.append(
                f"{documents_path}:{row_number}: duplicate document_id {document_id!r}; "
                f"first row {doc_ids[document_id]}"
            )
        else:
            doc_ids[document_id] = row_number
        if not chic:
            errors.append(f"{documents_path}:{row_number}: empty chic_number")
        elif chic in chic_numbers and chic_numbers[chic] != document_id:
            errors.append(
                f"{documents_path}:{row_number}: CHIC number {chic!r} assigned to "
                f"both {chic_numbers[chic]!r} and {document_id!r}"
            )
        else:
            chic_numbers[chic] = document_id
        register_identifier(document_id, document_id, row_number, "document_id")
        register_identifier(chic, document_id, row_number, "chic_number")
        if not source_id:
            errors.append(f"{documents_path}:{row_number}: empty source_id")
        if not PAGE_RE.fullmatch(source_page):
            errors.append(
                f"{documents_path}:{row_number}: invalid or missing source_page {source_page!r}"
            )
        for alias in _aliases(row.get("aliases", "")):
            existing = aliases.get(alias)
            if existing is not None and existing != document_id:
                errors.append(
                    f"{documents_path}:{row_number}: alias {alias!r} maps to "
                    f"both {existing!r} and {document_id!r}"
                )
            aliases[alias] = document_id
            register_identifier(alias, document_id, row_number, "alias")

    positions: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    seen_positions: set[tuple[str, str, str, int]] = set()
    for row_number, row in enumerate(signs, 2):
        document_id = row.get("document_id", "").strip()
        if document_id not in doc_ids:
            errors.append(
                f"{signs_path}:{row_number}: unknown document_id {document_id!r}"
            )
        source_id = row.get("source_id", "").strip()
        if not source_id:
            errors.append(f"{signs_path}:{row_number}: empty source_id")
        source_page = row.get("source_page", "").strip()
        if not PAGE_RE.fullmatch(source_page):
            errors.append(
                f"{signs_path}:{row_number}: invalid or missing source_page {source_page!r}"
            )
        token_type = row.get("token_type", "").strip().upper()
        if token_type not in TOKEN_TYPES:
            errors.append(
                f"{signs_path}:{row_number}: invalid token_type {token_type!r}"
            )
        uncertainty = row.get("uncertainty", "").strip().upper()
        if uncertainty not in UNCERTAINTY:
            errors.append(
                f"{signs_path}:{row_number}: invalid uncertainty {uncertainty!r}"
            )
        token_raw = row.get("token_index", "").strip()
        if not TOKEN_INDEX_RE.fullmatch(token_raw):
            errors.append(
                f"{signs_path}:{row_number}: invalid token_index {token_raw!r}"
            )
            continue
        token_index = int(token_raw)
        face = row.get("face", "").strip()
        line = row.get("line", "").strip()
        if not face:
            errors.append(f"{signs_path}:{row_number}: empty face")
        if not line:
            errors.append(f"{signs_path}:{row_number}: empty line")
        key = (document_id, face, line, token_index)
        if key in seen_positions:
            errors.append(f"{signs_path}:{row_number}: duplicate token position {key!r}")
        seen_positions.add(key)
        positions[(document_id, face, line)].append(token_index)
        sign_id = row.get("source_sign_id", "").strip()
        if token_type not in {"LACUNA", "DAMAGE", "UNREADABLE"} and not sign_id:
            errors.append(
                f"{signs_path}:{row_number}: source_sign_id required for {token_type}"
            )
        if any(name in sign_columns for name in ("normalised_sign_id", "phonetic_value")):
            for forbidden in ("normalised_sign_id", "phonetic_value"):
                if row.get(forbidden, "").strip():
                    errors.append(
                        f"{signs_path}:{row_number}: premature {forbidden} is not allowed"
                    )

    for line_key, indexes in sorted(positions.items()):
        ordered = sorted(indexes)
        expected = list(range(1, len(ordered) + 1))
        if ordered != expected:
            errors.append(
                f"{signs_path}: non-contiguous token indexes for {line_key!r}: "
                f"observed={ordered}, expected={expected}"
            )

    if errors:
        raise IntakeError("\n".join(errors))

    summary = {
        "status": "VALID",
        "documents": len(documents),
        "sign_occurrences": len(signs),
        "aliases": len(aliases),
        "lines": len(positions),
        "token_type_counts": {
            value: sum(row.get("token_type", "").strip().upper() == value for row in signs)
            for value in sorted(TOKEN_TYPES)
            if any(row.get("token_type", "").strip().upper() == value for row in signs)
        },
        "uncertainty_counts": {
            value: sum(row.get("uncertainty", "").strip().upper() == value for row in signs)
            for value in sorted(UNCERTAINTY)
            if any(row.get("uncertainty", "").strip().upper() == value for row in signs)
        },
        "evidence_boundary": (
            "Validation preserves source sign IDs and uncertainty. It performs no "
            "allograph collapse, phonetic assignment, fuzzy document match, or translation."
        ),
    }
    return documents, signs, summary


def write_outputs(
    output_dir: Path,
    documents: list[dict[str, str]],
    signs: list[dict[str, str]],
    summary: dict[str, Any],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "documents.jsonl").open("w", encoding="utf-8") as handle:
        for row in documents:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (output_dir / "sign_occurrences.jsonl").open("w", encoding="utf-8") as handle:
        for row in signs:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    (output_dir / "validation_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", type=Path)
    parser.add_argument("sign_occurrences", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/canonical/cretan_hieroglyphic"),
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        documents, signs, summary = validate(args.documents, args.sign_occurrences)
    except IntakeError as exc:
        raise SystemExit(f"CHIC intake validation failed:\n{exc}") from exc
    write_outputs(args.output, documents, signs, summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
