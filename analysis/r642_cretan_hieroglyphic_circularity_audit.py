#!/usr/bin/env python3
"""Audit circularity in proposed CH↔Linear A phonetic confirmations.

This round begins from a small, source-located target ledger because the pinned
secondary CH corpus labels raw custom-font sign groups with Linear-A-style
syllabic strings.  Literal overlap of those strings is therefore not an
independent sound correspondence.  The raw sign group and its structural
contexts are evaluated separately.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "cross_script" / "ch_homomorphic_target_audit.tsv"
OUT_TEXT = ROOT / "analysis" / "r642_cretan_hieroglyphic_circularity_audit_results.txt"
OUT_JSON = ROOT / "reports" / "r642" / "circularity_audit.json"
OUT_METHOD = ROOT / "reports" / "r642" / "methodology_audit.tsv"

METHODOLOGY_AUDIT = (
    {
        "test": "literal_cognate_lookup",
        "observed_method": "Hard-coded Linear A strings are looked up in secondary CH homomorphic annotations.",
        "problem": "The compared value is already present in the input annotation; no CH value was inferred.",
        "required_replacement": "Discover on raw sign IDs, freeze candidates, then reveal annotations only as a held-out diagnostic.",
        "status": "CIRCULAR_FOR_PHONETICS",
    },
    {
        "test": "document_wide_commodity_profile",
        "observed_method": "Every word in a document is associated with every commodity token in that document.",
        "problem": "Document-level co-occurrence leaks unrelated lines and repeated tokens into the same semantic profile.",
        "required_replacement": "Use line/entry adjacency, object-clustered units, and support/genre-matched controls.",
        "status": "NON_IDENTIFYING",
    },
    {
        "test": "line_sum_total_check",
        "observed_method": "Numerals are summed by line and a final-line sum is compared with earlier-line sums.",
        "problem": "No operator, section, unit, fraction, damage, or subtotal segmentation is established.",
        "required_replacement": "Infer sections from layout first and test every candidate operation against held-out closures.",
        "status": "NON_IDENTIFYING",
    },
    {
        "test": "token_independence",
        "observed_method": "Repeated tokens and lines may contribute as independent observations.",
        "problem": "Faces, lines, repeated impressions, and signs on one object are dependent evidence.",
        "required_replacement": "Use physical objects as the primary unit and cluster by site/support/hand.",
        "status": "PSEUDOREPLICATION_RISK",
    },
    {
        "test": "search_space_correction",
        "observed_method": "Selected positive strings are reported without the complete tested candidate inventory.",
        "problem": "Post-selection can make ordinary matches appear exceptional.",
        "required_replacement": "Register the full raw-group inventory and apply family-wise or false-discovery correction.",
        "status": "LOOK_ELSEWHERE_RISK",
    },
)


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle, delimiter="\t")]


def evaluate(rows: list[dict[str, str]]) -> dict[str, Any]:
    target = [row for row in rows if row["secondary_annotation"] == "KU-RO"]
    embedded = [row for row in rows if row["match_scope"] == "embedded_substring"]
    exact = [row for row in rows if row["match_scope"] == "exact_token"]
    raw_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in exact:
        raw_groups[row["raw_codepoints"]].append(row)

    exact_group = raw_groups.get("U+F2025 U+F20B1", [])
    exact_docs = sorted({row["document_id"] for row in exact_group})
    exact_sites = sorted({row["site"] for row in exact_group if row["site"]})
    positions = Counter(row["position"] for row in exact_group)
    contexts = Counter(
        "list_like" if "list" in row["context_summary"].lower() else "isolated_or_other"
        for row in exact_group
    )
    independent_values = {
        row["independent_phonetic_evidence"].strip().upper() for row in rows
    }

    phonetic_verdict = (
        "PHONETIC_COGNATE_NOT_TESTED"
        if independent_values <= {"NO"}
        else "REQUIRES_MANUAL_REVIEW"
    )
    if len(exact_docs) >= 3 and len(exact_sites) >= 2 and contexts["list_like"] >= 2:
        function_verdict = "RAW_GROUP_LIST_HEADER_CANDIDATE"
    elif exact_docs:
        function_verdict = "RAW_GROUP_FUNCTION_UNDERPOWERED_AND_CONTEXT_MIXED"
    else:
        function_verdict = "RAW_GROUP_NOT_ATTESTED_EXACTLY"

    return {
        "round": "r642",
        "target_annotation": "KU-RO",
        "target_rows": len(target),
        "exact_token_rows": len(exact),
        "embedded_substring_rows": len(embedded),
        "exact_raw_group": "U+F2025 U+F20B1",
        "exact_documents": exact_docs,
        "exact_sites": exact_sites,
        "position_counts": dict(sorted(positions.items())),
        "context_counts": dict(sorted(contexts.items())),
        "all_rows_lack_independent_phonetic_evidence": independent_values <= {"NO"},
        "phonetic_verdict": phonetic_verdict,
        "function_verdict": function_verdict,
        "maximum_current_claim": (
            "The raw two-sign group recurs exactly on two Malia objects: once at the "
            "start of a numerical list and once as an isolated label. This is compatible "
            "with a conventional administrative sign group but does not identify a total, "
            "sound sequence, word meaning, or language relationship."
        ),
        "methodology_findings": list(METHODOLOGY_AUDIT),
    }


def render(result: dict[str, Any]) -> str:
    lines = [
        "ROUND r642 — CRETAN HIEROGLYPHIC TRANSLITERATION CIRCULARITY AUDIT",
        "=" * 78,
        "",
        "PURPOSE",
        "-" * 78,
        "Test whether the reported Cretan Hieroglyphic ‘KU-RO confirmation’ is",
        "independent evidence or a literal lookup in a secondary transcription that",
        "already assigns Linear-A-style values. Raw glyph identity and function are",
        "kept separate from the homomorphic annotation.",
        "",
        "TARGET ACCOUNTING",
        "-" * 78,
        f"Rows carrying the exact secondary annotation KU-RO: {result['target_rows']}",
        f"Exact-token rows for raw group {result['exact_raw_group']}: {result['exact_token_rows']}",
        f"Embedded KU-RO substrings in longer proposed parses: {result['embedded_substring_rows']}",
        f"Independent physical documents: {', '.join(result['exact_documents']) or 'none'}",
        f"Sites: {', '.join(result['exact_sites']) or 'none'}",
        f"Position counts: {json.dumps(result['position_counts'], sort_keys=True)}",
        f"Context counts: {json.dumps(result['context_counts'], sort_keys=True)}",
        "",
        "ADJUDICATION",
        "-" * 78,
        f"Phonetic verdict: {result['phonetic_verdict']}",
        f"Functional verdict: {result['function_verdict']}",
        "",
        result["maximum_current_claim"],
        "",
        "WHY THE PHONETIC CLAIM FAILS",
        "-" * 78,
        "The syllables KU-RO are already supplied by the secondary digital source.",
        "Looking up that same string cannot independently recover either sign value.",
        "All four audited rows explicitly lack an independent phonetic anchor; the",
        "two exact raw-group attestations are both from Malia and have different",
        "surface roles (list-initial versus isolated).",
        "",
        "METHOD CONTROLS REQUIRED FOR THE NEXT ROUND",
        "-" * 78,
    ]
    for item in result["methodology_findings"]:
        lines.append(f"• {item['test']}: {item['status']}")
        lines.append(f"  Problem: {item['problem']}")
        lines.append(f"  Replacement: {item['required_replacement']}")
    lines.extend(
        [
            "",
            "PROMOTION FIREWALL",
            "-" * 78,
            "Not promoted: KU-RO, ‘total’, any sound value, any English gloss, or",
            "a same-language conclusion. The exact raw group remains an underpowered",
            "administrative label/header candidate to be tested in r643 without its",
            "secondary transliteration visible during candidate discovery.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    rows = read_rows(INPUT)
    result = evaluate(rows)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    OUT_TEXT.write_text(render(result), encoding="utf-8")
    OUT_METHOD.parent.mkdir(parents=True, exist_ok=True)
    with OUT_METHOD.open("w", encoding="utf-8", newline="") as handle:
        fields = ("test", "observed_method", "problem", "required_replacement", "status")
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(METHODOLOGY_AUDIT)
    print(render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
