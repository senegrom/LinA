#!/usr/bin/env python3
"""Raw-sign-first Cretan Hieroglyphic administrative operator screen.

Candidate discovery never sees the source's Linear-A-like transliteration.  Raw
codepoint signatures are ranked in numeral-rich documents under three frozen
roles: list header, total/subtotal operator, and ordinary quantified entry head.
The raw group secondarily labelled KU-RO is fully held out until ranking ends.

The primary statistical unit is the physical document.  Conditional
randomisation samples alternative sign-group positions within the same document,
preserving document length, support/site mixture, recurrence and token count.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "external" / "cretan_hieroglyphic" / "derived"
RESULT_TEXT = ROOT / "analysis" / "r643_cretan_hieroglyphic_operator_screen_results.txt"
REPORT_DIR = ROOT / "reports" / "r643"
HELD_OUT_RAW_GROUP = "U+F2025 U+F20B1"
CONTENT_CLASSES = {"SIGN_GROUP", "UNCERTAIN_SIGN_GROUP"}
NUMERIC_CLASSES = {"NUMERAL", "NUMERIC_EDITORIAL_MARK"}
ROLES = ("LIST_HEADER", "TOTAL_OR_SUBTOTAL", "QUANTIFIED_ENTRY_HEAD")


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle, delimiter="\t")]


def _as_int(raw: str, default: int = 0) -> int:
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


def _bh(rows: list[dict[str, Any]], key: str = "p") -> None:
    ordered = sorted(enumerate(rows), key=lambda item: item[1][key])
    total = len(rows)
    running = 1.0
    for reverse_rank, (index, row) in enumerate(reversed(ordered), 1):
        rank = total - reverse_rank + 1
        running = min(running, row[key] * total / rank)
        rows[index]["bh_q"] = min(1.0, running)


def build_structure(
    documents: list[dict[str, str]],
    tokens: list[dict[str, str]],
) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    doc_meta = {row["document_id"]: row for row in documents}
    by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in tokens:
        item = dict(row)
        item["token_index"] = _as_int(row.get("token_index", ""))
        item["line_index"] = _as_int(row.get("line_index", ""), 1)
        by_document[row["document_id"]].append(item)
    for rows in by_document.values():
        rows.sort(key=lambda item: item["token_index"])

    structures: dict[str, dict[str, Any]] = {}
    sign_positions: dict[str, list[dict[str, Any]]] = {}
    for document_id, rows in by_document.items():
        content = [row for row in rows if row["token_class"] in CONTENT_CLASSES]
        if not content:
            continue
        numeric_lines = {
            row["line_index"] for row in rows if row["token_class"] in NUMERIC_CLASSES
        }
        # Ignore the synthetic empty line created by a terminal line break.
        # Positional roles are defined against the final content/numeral line.
        last_line = max(
            (
                row["line_index"]
                for row in rows
                if row["token_class"] not in {"LINE_BREAK", "SEPARATOR", "DAMAGE"}
            ),
            default=1,
        )
        first_doc_token = min(row["token_index"] for row in content)
        first_line_token: dict[int, int] = {}
        for row in content:
            first_line_token.setdefault(row["line_index"], row["token_index"])

        enriched: list[dict[str, Any]] = []
        for row in content:
            later_same_line = [
                other
                for other in rows
                if other["line_index"] == row["line_index"]
                and other["token_index"] > row["token_index"]
                and other["token_class"] not in {"LINE_BREAK", "SEPARATOR", "DAMAGE"}
            ]
            next_two = later_same_line[:2]
            followed_numeric = any(
                other["token_class"] in NUMERIC_CLASSES for other in next_two
            )
            enriched.append(
                {
                    "signature": row["raw_codepoints"],
                    "document_id": document_id,
                    "site": doc_meta.get(document_id, {}).get("site", ""),
                    "support": doc_meta.get(document_id, {}).get("support", ""),
                    "line_index": row["line_index"],
                    "doc_initial": row["token_index"] == first_doc_token,
                    "line_initial": row["token_index"]
                    == first_line_token[row["line_index"]],
                    "followed_numeric": followed_numeric,
                    "late_line": row["line_index"] >= max(1, last_line - 1),
                }
            )
        sign_positions[document_id] = enriched
        structures[document_id] = {
            "numeric_lines": len(numeric_lines),
            "site": doc_meta.get(document_id, {}).get("site", ""),
            "support": doc_meta.get(document_id, {}).get("support", ""),
            "last_line": last_line,
        }
    return structures, sign_positions


def role_score(position: dict[str, Any], role: str) -> float:
    if role == "LIST_HEADER":
        return (
            2.0 * float(position["doc_initial"])
            + float(position["line_initial"])
            + float(not position["followed_numeric"])
        )
    if role == "TOTAL_OR_SUBTOTAL":
        return (
            float(position["line_initial"])
            + 2.0 * float(position["followed_numeric"])
            + float(position["late_line"])
        )
    if role == "QUANTIFIED_ENTRY_HEAD":
        return float(position["line_initial"]) + 2.0 * float(
            position["followed_numeric"]
        )
    raise KeyError(role)


def candidate_occurrences(
    structures: dict[str, dict[str, Any]],
    sign_positions: dict[str, list[dict[str, Any]]],
    *,
    minimum_numeric_lines: int,
) -> dict[str, list[dict[str, Any]]]:
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for document_id, positions in sign_positions.items():
        if structures[document_id]["numeric_lines"] < minimum_numeric_lines:
            continue
        for position in positions:
            if position["signature"]:
                candidates[position["signature"]].append(position)
    return candidates


def _document_mean_score(
    positions: list[dict[str, Any]], role: str
) -> float:
    return sum(role_score(item, role) for item in positions) / len(positions)


def conditional_p_value(
    occurrences: list[dict[str, Any]],
    role: str,
    sign_positions: dict[str, list[dict[str, Any]]],
    *,
    permutations: int,
    seed: int,
) -> tuple[float, float, float]:
    # Repeated occurrences on one object are dependent.  First average within
    # each document, then give every document equal weight.  The null preserves
    # the candidate's within-document multiplicity but samples alternative
    # positions from that same document.
    by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in occurrences:
        by_document[item["document_id"]].append(item)
    observed = sum(
        _document_mean_score(items, role) for items in by_document.values()
    ) / len(by_document)

    rng = random.Random(seed)
    exceed = 0
    null_values: list[float] = []
    for _ in range(permutations):
        document_scores: list[float] = []
        for document_id, items in by_document.items():
            count = len(items)
            pool = sign_positions[document_id]
            if count <= len(pool):
                sampled = rng.sample(pool, count)
            else:  # defensive; malformed duplicate positions should not crash an audit
                sampled = [rng.choice(pool) for _ in range(count)]
            document_scores.append(_document_mean_score(sampled, role))
        value = sum(document_scores) / len(document_scores)
        null_values.append(value)
        exceed += value >= observed - 1e-12
    null_values.sort()
    if not null_values:
        return observed, math.nan, math.nan
    p = (exceed + 1) / (permutations + 1)
    p95_index = min(len(null_values) - 1, math.ceil(0.95 * len(null_values)) - 1)
    return observed, p, null_values[p95_index]


def score(
    documents: list[dict[str, str]],
    tokens: list[dict[str, str]],
    *,
    permutations: int,
    minimum_numeric_lines: int,
    minimum_documents: int,
    minimum_sites: int,
) -> dict[str, Any]:
    structures, sign_positions = build_structure(documents, tokens)
    candidates = candidate_occurrences(
        structures,
        sign_positions,
        minimum_numeric_lines=minimum_numeric_lines,
    )
    rows: list[dict[str, Any]] = []
    heldout: dict[str, Any] = {
        "raw_group": HELD_OUT_RAW_GROUP,
        "status": "NOT_ATTESTED_IN_NUMERAL_RICH_INPUT",
    }

    for signature, occurrences in sorted(candidates.items()):
        docs = sorted({item["document_id"] for item in occurrences})
        sites = sorted({item["site"] for item in occurrences if item["site"]})
        if signature == HELD_OUT_RAW_GROUP:
            heldout = {
                "raw_group": signature,
                "status": "HELD_OUT_FROM_DISCOVERY",
                "documents": docs,
                "sites": sites,
                "occurrences": len(occurrences),
                "role_scores": {
                    role: sum(role_score(item, role) for item in occurrences)
                    / len(occurrences)
                    for role in ROLES
                },
                "contexts": occurrences,
            }
            continue
        if len(docs) < minimum_documents or len(sites) < minimum_sites:
            continue
        for role_index, role in enumerate(ROLES):
            observed, p, null95 = conditional_p_value(
                occurrences,
                role,
                sign_positions,
                permutations=permutations,
                seed=643000 + role_index * 10000 + sum(ord(char) for char in signature),
            )
            rows.append(
                {
                    "raw_group": signature,
                    "role": role,
                    "occurrences": len(occurrences),
                    "documents": docs,
                    "sites": sites,
                    "observed_score": observed,
                    "null_95": null95,
                    "p": p,
                }
            )
    _bh(rows)
    promoted = [
        row
        for row in rows
        if row["bh_q"] <= 0.05 and row["observed_score"] > row["null_95"]
    ]
    return {
        "round": "r643",
        "status": "SCORED",
        "input_documents": len(documents),
        "input_tokens": len(tokens),
        "numeral_rich_documents": sum(
            item["numeric_lines"] >= minimum_numeric_lines for item in structures.values()
        ),
        "candidate_role_tests": len(rows),
        "parameters": {
            "permutations": permutations,
            "minimum_numeric_lines": minimum_numeric_lines,
            "minimum_documents": minimum_documents,
            "minimum_sites": minimum_sites,
            "primary_unit": "physical document hint (equal document weighting)",
            "held_out_raw_group": HELD_OUT_RAW_GROUP,
        },
        "results": rows,
        "promoted_function_candidates": promoted,
        "heldout_target": heldout,
        "promotion_firewall": (
            "A pass can name only an administrative position/function class. It cannot "
            "assign a sound value, English gloss, language family, or Linear A cognate."
        ),
    }


def pending_result(input_dir: Path, parameters: dict[str, int]) -> dict[str, Any]:
    return {
        "round": "r643",
        "status": "PREREGISTERED_NOT_SCORED",
        "reason": (
            f"Derived raw-sign layer absent at {input_dir}. Initialise the pinned "
            "submodule and run tools/import_cretan_hieroglyphic.py first."
        ),
        "parameters": {
            **parameters,
            "primary_unit": "physical document hint (equal document weighting)",
            "held_out_raw_group": HELD_OUT_RAW_GROUP,
            "candidate_discovery_uses": "raw codepoint signatures only",
            "secondary_homomorphic_annotations_visible_during_discovery": False,
        },
        "registered_roles": list(ROLES),
        "promotion_firewall": (
            "A future pass can name only an administrative position/function class."
        ),
    }


def render(result: dict[str, Any]) -> str:
    lines = [
        "ROUND r643 — RAW-SIGN CRETAN HIEROGLYPHIC OPERATOR SCREEN",
        "=" * 76,
        "",
        f"STATUS: {result['status']}",
        "",
    ]
    if result["status"] != "SCORED":
        lines.extend(
            [
                result["reason"],
                "",
                "REGISTERED DESIGN",
                "-" * 76,
                "• Candidate discovery uses raw codepoint signatures, never proposed",
                "  Linear-A-like syllabic annotations.",
                "• Primary unit: physical document hint with equal document weighting;",
                "  numeral-rich documents require",
                "  at least three numeral-bearing lines.",
                "• Roles: LIST_HEADER, TOTAL_OR_SUBTOTAL, QUANTIFIED_ENTRY_HEAD.",
                "• Null: conditional position sampling inside the same documents.",
                "• Eligibility: at least three documents and two known sites.",
                f"• Held out until ranking ends: {HELD_OUT_RAW_GROUP}, the raw group",
                "  secondarily annotated KU-RO.",
                "• Multiplicity: Benjamini-Hochberg across the complete candidate-role",
                "  inventory.",
                "",
                "No FUNCTION or READ is promoted by this preregistration.",
                "",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Input documents: {result['input_documents']}",
            f"Input tokens: {result['input_tokens']}",
            f"Numeral-rich documents: {result['numeral_rich_documents']}",
            f"Candidate-role tests: {result['candidate_role_tests']}",
            f"Corrected function candidates: {len(result['promoted_function_candidates'])}",
            "",
            "HELD-OUT TARGET",
            "-" * 76,
            json.dumps(result["heldout_target"], ensure_ascii=False, indent=2),
            "",
            "PROMOTION FIREWALL",
            "-" * 76,
            result["promotion_firewall"],
            "",
        ]
    )
    return "\n".join(lines)


def write_outputs(result: dict[str, Any]) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "operator_screen.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    rows = result.get("results", [])
    with (REPORT_DIR / "operator_screen.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        fields = (
            "raw_group",
            "role",
            "occurrences",
            "documents",
            "sites",
            "observed_score",
            "null_95",
            "p",
            "bh_q",
        )
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            flat = dict(row)
            flat["documents"] = "|".join(row.get("documents", []))
            flat["sites"] = "|".join(row.get("sites", []))
            writer.writerow(flat)
    RESULT_TEXT.write_text(render(result), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--permutations", type=int, default=10000)
    parser.add_argument("--minimum-numeric-lines", type=int, default=3)
    parser.add_argument("--minimum-documents", type=int, default=3)
    parser.add_argument("--minimum-sites", type=int, default=2)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    parameters = {
        "permutations": args.permutations,
        "minimum_numeric_lines": args.minimum_numeric_lines,
        "minimum_documents": args.minimum_documents,
        "minimum_sites": args.minimum_sites,
    }
    documents_path = args.input_dir / "documents.tsv"
    tokens_path = args.input_dir / "tokens.tsv"
    if not documents_path.is_file() or not tokens_path.is_file():
        result = pending_result(args.input_dir, parameters)
    else:
        result = score(
            read_tsv(documents_path),
            read_tsv(tokens_path),
            permutations=args.permutations,
            minimum_numeric_lines=args.minimum_numeric_lines,
            minimum_documents=args.minimum_documents,
            minimum_sites=args.minimum_sites,
        )
    write_outputs(result)
    print(render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
