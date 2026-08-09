#!/usr/bin/env python3
"""Import the pinned linear0.xyz Cretan Hieroglyphic layer without executing JS.

The source exposes raw custom-font glyph strings beside *proposed* Linear-A-like
transliterations.  This importer keeps those surfaces separate:

* ``raw_token`` and ``raw_codepoints`` are the discovery evidence;
* ``homomorphic_annotation`` is retained as a secondary editorial annotation;
* dictionary glosses are deliberately not imported;
* document, line, token, separator, damage, and uncertainty boundaries survive.

The output is a secondary discovery layer, never an authoritative CHIC edition.
For canonical work, populate and validate the CHIC templates under
``data/templates``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import re
from pathlib import Path
from typing import Any, Iterable

try:  # repository execution
    from tools.lineara_js_to_json import extract_map
except ModuleNotFoundError:  # direct script execution from tools/
    from lineara_js_to_json import extract_map

PINNED_REPOSITORY = "https://github.com/mwenge/linear0.xyz"
PINNED_COMMIT = "02987e2e5797d696e256fcdf1eb1289b4be76b35"
PINNED_BLOB = "5da9bc90dd3b413cd8de459706412008b4f70870"
DEFAULT_SOURCE = Path(
    "data/external/cretan_hieroglyphic/linear0/CretanHieroInscriptions.js"
)
DEFAULT_OUTPUT = Path("data/external/cretan_hieroglyphic/derived")

ASCII_NUMBER_RE = re.compile(r"^[0-9]+(?:[./][0-9]+)?$")
NUMERIC_EDITORIAL_RE = re.compile(r"^[ΛΔΘΓΠΣΞ]+$")
STRUCTURAL_RAW = {"\n", "\t", "|", "~"}

DOCUMENT_FIELDS = (
    "document_id",
    "source_record_name",
    "site",
    "findspot",
    "support",
    "scribe",
    "physical_object_hint",
    "alignment_status",
    "raw_token_count",
    "line_count",
    "image_count",
    "facsimile_count",
    "images",
    "facsimile_images",
    "image_rights",
    "image_rights_url",
)

TOKEN_FIELDS = (
    "document_id",
    "token_index",
    "line_index",
    "line_token_index",
    "raw_token",
    "raw_codepoints",
    "raw_codepoint_count",
    "token_class",
    "homomorphic_annotation",
    "annotation_status",
    "alignment_status",
    "site",
    "support",
)


def _is_private_use(char: str) -> bool:
    value = ord(char)
    return (
        0xE000 <= value <= 0xF8FF
        or 0xF0000 <= value <= 0xFFFFD
        or 0x100000 <= value <= 0x10FFFD
    )


def _contains_aegean_number(raw: str) -> bool:
    return any(0x10107 <= ord(char) <= 0x10133 for char in raw)


def codepoint_signature(raw: str) -> str:
    return " ".join(f"U+{ord(char):04X}" for char in raw)


def classify_token(raw: str, annotation: str) -> str:
    raw = raw or ""
    annotation = annotation or ""
    if raw == "\n" or annotation == "\n":
        return "LINE_BREAK"
    if raw in {"\t", "|", "~"} or annotation in {"\t", "|", "~"}:
        return "SEPARATOR"
    if raw == "X" or annotation == "X":
        return "DAMAGE"
    if ASCII_NUMBER_RE.fullmatch(annotation) or _contains_aegean_number(raw):
        return "NUMERAL"
    if NUMERIC_EDITORIAL_RE.fullmatch(annotation):
        return "NUMERIC_EDITORIAL_MARK"
    if "?" in annotation:
        return "UNCERTAIN_SIGN_GROUP"
    if any(_is_private_use(char) for char in raw):
        return "SIGN_GROUP"
    if not raw and annotation:
        return "ANNOTATION_WITHOUT_RAW_TOKEN"
    if raw and not annotation:
        return "RAW_TOKEN_WITHOUT_ANNOTATION"
    return "OTHER"


def _annotation_status(token_class: str, annotation: str) -> str:
    if token_class in {"LINE_BREAK", "SEPARATOR", "DAMAGE", "NUMERAL"}:
        return "structural_or_numeric"
    if not annotation:
        return "missing"
    return "secondary_homomorphic_not_phonetic_evidence"


def _write_tsv(path: Path, rows: Iterable[dict[str, Any]], fields: tuple[str, ...]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def _write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=False) + "\n")


def _normalise_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item) for item in value]


def import_corpus(
    source_path: Path,
    output_dir: Path,
    *,
    duplicate_policy: str = "error",
) -> dict[str, Any]:
    source_bytes = source_path.read_bytes()
    source_text = source_bytes.decode("utf-8")
    duplicates: list[dict[str, Any]] = []
    corpus = extract_map(
        source_text,
        "inscriptions",
        duplicate_policy=duplicate_policy,
        duplicate_log=duplicates,
    )

    documents: list[dict[str, Any]] = []
    tokens: list[dict[str, Any]] = []
    mismatches: list[dict[str, Any]] = []
    class_counts: dict[str, int] = {}

    for document_id, record_value in corpus.items():
        record = record_value if isinstance(record_value, dict) else {}
        raw_words = _normalise_list(record.get("words"))
        annotations = _normalise_list(record.get("transliteratedWords"))
        aligned = len(raw_words) == len(annotations)
        alignment_status = "EXACT_INDEX_ALIGNMENT" if aligned else "LENGTH_MISMATCH"
        if not aligned:
            mismatches.append(
                {
                    "document_id": document_id,
                    "raw_tokens": len(raw_words),
                    "annotations": len(annotations),
                }
            )

        line_index = 1
        line_token_index = 0
        document_token_count = 0
        max_line = 1
        for token_index, pair in enumerate(
            itertools.zip_longest(raw_words, annotations, fillvalue=""),
            start=1,
        ):
            raw_token, annotation = pair
            token_class = classify_token(raw_token, annotation)
            class_counts[token_class] = class_counts.get(token_class, 0) + 1
            current_line_token = "" if token_class == "LINE_BREAK" else line_token_index + 1
            row = {
                "document_id": document_id,
                "token_index": token_index,
                "line_index": line_index,
                "line_token_index": current_line_token,
                "raw_token": raw_token,
                "raw_codepoints": codepoint_signature(raw_token),
                "raw_codepoint_count": len(raw_token),
                "token_class": token_class,
                "homomorphic_annotation": annotation,
                "annotation_status": _annotation_status(token_class, annotation),
                "alignment_status": alignment_status,
                "site": str(record.get("site", "")),
                "support": str(record.get("support", "")),
            }
            tokens.append(row)
            document_token_count += token_class not in {"LINE_BREAK", "SEPARATOR"}
            if token_class == "LINE_BREAK":
                line_index += 1
                line_token_index = 0
                max_line = max(max_line, line_index)
            else:
                line_token_index += 1

        images = _normalise_list(record.get("images"))
        facsimiles = _normalise_list(record.get("facsimileImages"))
        documents.append(
            {
                "document_id": document_id,
                "source_record_name": str(record.get("name", document_id)),
                "site": str(record.get("site", "")),
                "findspot": str(record.get("findspot", "")),
                "support": str(record.get("support", "")),
                "scribe": str(record.get("scribe", "")),
                "physical_object_hint": document_id,
                "alignment_status": alignment_status,
                "raw_token_count": document_token_count,
                "line_count": max(1, max_line - (1 if raw_words and raw_words[-1] == "\n" else 0)),
                "image_count": len(images),
                "facsimile_count": len(facsimiles),
                "images": "|".join(images),
                "facsimile_images": "|".join(facsimiles),
                "image_rights": str(record.get("imageRights", "")),
                "image_rights_url": str(record.get("imageRightsURL", "")),
            }
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_tsv(output_dir / "documents.tsv", documents, DOCUMENT_FIELDS)
    _write_jsonl(output_dir / "documents.jsonl", documents)
    _write_tsv(output_dir / "tokens.tsv", tokens, TOKEN_FIELDS)
    _write_jsonl(output_dir / "tokens.jsonl", tokens)

    duplicate_report = {
        "policy": duplicate_policy,
        "duplicate_count": len(duplicates),
        "duplicates": duplicates,
    }
    (output_dir / "duplicate_keys.json").write_text(
        json.dumps(duplicate_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output_dir / "alignment_mismatches.json").write_text(
        json.dumps(
            {"mismatch_count": len(mismatches), "documents": mismatches},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    manifest = {
        "layer_status": "SECONDARY_DISCOVERY_ONLY",
        "source_path": source_path.as_posix(),
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "pinned_repository": PINNED_REPOSITORY,
        "pinned_commit": PINNED_COMMIT,
        "pinned_blob_sha": PINNED_BLOB,
        "map_name": "inscriptions",
        "duplicate_policy": duplicate_policy,
        "documents": len(documents),
        "tokens_including_structure": len(tokens),
        "alignment_mismatches": len(mismatches),
        "token_class_counts": dict(sorted(class_counts.items())),
        "evidence_boundary": (
            "Raw glyph strings and structure may be used for discovery. "
            "homomorphic_annotation is secondary and cannot establish a CH sound value. "
            "No dictionary gloss was imported."
        ),
    }
    (output_dir / "source.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--duplicate-policy",
        choices=("error", "identical", "first", "last"),
        default="error",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not args.source.is_file():
        raise SystemExit(
            f"source not found: {args.source}\n"
            "Initialise the pinned source first:\n"
            "  git submodule update --init data/external/cretan_hieroglyphic/linear0"
        )
    manifest = import_corpus(
        args.source,
        args.output_dir,
        duplicate_policy=args.duplicate_policy,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
