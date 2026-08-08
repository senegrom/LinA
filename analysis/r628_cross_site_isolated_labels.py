#!/usr/bin/env python3
"""R628: cross-site recurrence among isolated, uncounted inscriptions.

Repeated one-word inscriptions on independent objects are a rare route to
FUNCTION-level identification.  This round screens every type under a matched
null and explicitly collapses tablet faces/object sides.  A successful item is
only an isolated label/formula class; its denotation and sound remain unknown.
"""
from __future__ import annotations

import argparse
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from linear_a_research import (  # noqa: E402
    Document,
    Occurrence,
    build_occurrences,
    component_length,
    effective_site,
    extract_content,
    frequency_bin,
    is_administrative_support,
    is_numeral,
    load_documents,
    load_external_doc_flags,
    write_json,
)

ROUND = "r628"
RESULT = ROOT / "analysis" / "r628_cross_site_isolated_labels_results.txt"
REPORT = ROOT / "reports" / ROUND / "cross_site_isolated_labels.json"
SEED = 6282026
UNKNOWN_SITE_LABELS = frozenset({
    "?",
    "N/A",
    "NA",
    "NONE",
    "NOT RECORDED",
    "UNKNOWN",
    "UNKNOWN SITE",
    "UNK",
    "UNRECORDED",
    "UNSPECIFIED",
})


def canonical_artifact_id(doc_id: str) -> str:
    # Collapse a/b/c faces only when the suffix follows the serial number.
    # Support-class letters before the number (Za, Zb, Wa...) remain intact.
    return re.sub(r"(?<=\d)[A-Z]$", "", doc_id)


def known_site_names(sites: Iterable[object]) -> list[str]:
    """Return distinct recorded provenances, excluding metadata placeholders."""
    known = set()
    for value in sites:
        if value is None:
            continue
        site = str(value).strip().upper()
        if site and site not in UNKNOWN_SITE_LABELS:
            known.add(site)
    return sorted(known)


def has_cross_site_evidence(sites: Iterable[object]) -> bool:
    """Require two positively recorded sites for the cross-site promotion gate."""
    return len(known_site_names(sites)) >= 2


def logchoose(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hypergeom(x: int, population: int, successes: int, draws: int) -> float:
    low = max(0, draws - (population - successes))
    high = min(draws, successes)
    if not low <= x <= high:
        return 0.0
    return math.exp(logchoose(successes, x) + logchoose(population - successes, draws - x) - logchoose(population, draws))


def fisher_greater(a: int, b: int, c: int, d: int) -> float:
    population = a + b + c + d
    successes = a + c
    draws = a + b
    high = min(draws, successes)
    return min(1.0, sum(hypergeom(x, population, successes, draws) for x in range(a, high + 1)))


def bh_adjust(pvalues: dict[str, float]) -> dict[str, float]:
    ordered = sorted(pvalues, key=pvalues.get)
    m = len(ordered)
    running = 1.0
    output = {}
    for index in range(m - 1, -1, -1):
        key = ordered[index]
        rank = index + 1
        running = min(running, pvalues[key] * m / rank)
        output[key] = min(1.0, running)
    return output


def group_occurrences(occurrences: Sequence[Occurrence]) -> dict[str, list[Occurrence]]:
    grouped: dict[str, list[Occurrence]] = defaultdict(list)
    for row in occurrences:
        grouped[row.doc_id].append(row)
    for rows in grouped.values():
        rows.sort(key=lambda row: row.word_index)
    return grouped


def document_index(documents: Sequence[Document]) -> dict[str, Document]:
    return {document.doc_id: document for document in documents}


def isolated_rows(
    documents: Sequence[Document],
    occurrences: Sequence[Occurrence],
) -> list[dict[str, object]]:
    docs = document_index(documents)
    grouped = group_occurrences(occurrences)
    rows = []
    for doc_id, word_rows in grouped.items():
        if len(word_rows) != 1:
            continue
        document = docs.get(doc_id)
        if document is None:
            continue
        content = extract_content(document.text)
        if any(is_numeral(item) for item in content):
            continue
        word = word_rows[0]
        # Permit a non-phonetic object/logogram beside the word but record it;
        # the strict subset below requires no additional content item.
        additional = [item for item in content if item != word.token]
        rows.append({
            "doc_id": doc_id,
            "artifact_id": canonical_artifact_id(doc_id),
            "site": effective_site(word),
            "support": word.support,
            "token": word.token,
            "strict_one_content_item": len(content) == 1,
            "additional_content": additional,
            "administrative_support": is_administrative_support(word.support),
        })
    return rows


def type_inventory(occurrences: Sequence[Occurrence]) -> dict[str, dict[str, object]]:
    grouped: dict[str, list[Occurrence]] = defaultdict(list)
    for row in occurrences:
        grouped[row.token].append(row)
    return {
        token: {
            "token": token,
            "frequency": len(rows),
            "frequency_bin": frequency_bin(len(rows)),
            "length": component_length(token),
            "sites": sorted({effective_site(row) for row in rows}),
            "documents": sorted({row.doc_id for row in rows}),
        }
        for token, rows in grouped.items()
    }


def candidate_rows(
    occurrences: Sequence[Occurrence],
    isolated: Sequence[dict[str, object]],
    flags: dict[str, set[str]],
) -> list[dict[str, object]]:
    total_occurrences = len(occurrences)
    isolated_by_token: dict[str, list[dict[str, object]]] = defaultdict(list)
    all_counts = Counter(row.token for row in occurrences)
    for row in isolated:
        isolated_by_token[str(row["token"])].append(row)
    total_isolated = len(isolated)
    tests: dict[str, float] = {}
    candidates: dict[str, dict[str, object]] = {}
    for token, rows in isolated_by_token.items():
        artifacts = {str(row["artifact_id"]) for row in rows}
        sites = {str(row["site"]) for row in rows}
        known_sites = known_site_names(sites)
        if len(artifacts) < 2:
            continue
        a = len(rows)
        b = all_counts[token] - a
        c = total_isolated - a
        d = total_occurrences - a - b - c
        p = fisher_greater(a, b, c, d)
        tests[token] = p
        support_counts = Counter(str(row["support"]) or "UNKNOWN" for row in rows)
        flagged_docs = {
            str(row["doc_id"]): sorted(flags.get(str(row["doc_id"]), set()))
            for row in rows if flags.get(str(row["doc_id"]))
        }
        candidates[token] = {
            "token": token,
            "all_occurrences": all_counts[token],
            "isolated_occurrences": len(rows),
            "artifacts": sorted(artifacts),
            "sites": sorted(sites),
            "known_sites": known_sites,
            "documents": sorted({str(row["doc_id"]) for row in rows}),
            "strict_documents": sorted(str(row["doc_id"]) for row in rows if row["strict_one_content_item"]),
            "nonadministrative_documents": sorted(str(row["doc_id"]) for row in rows if not row["administrative_support"]),
            "support_counts": dict(sorted(support_counts.items())),
            "fisher_p": p,
            "flagged_documents": flagged_docs,
        }
    qvalues = bh_adjust(tests) if tests else {}
    for token, qvalue in qvalues.items():
        row = candidates[token]
        row["bh_q"] = qvalue
        row["cross_site"] = has_cross_site_evidence(row["sites"])
        row["source_clean_artifacts"] = len(row["artifacts"]) - len(row["flagged_documents"])
        row["function_candidate"] = (
            qvalue < 0.05
            and row["cross_site"]
            and len(row["strict_documents"]) >= 2
            and len(row["nonadministrative_documents"]) >= 2
            and row["source_clean_artifacts"] >= 2
        )
    return sorted(candidates.values(), key=lambda row: (not row["function_candidate"], row["bh_q"], -row["isolated_occurrences"], row["token"]))


def matched_global_test(
    inventory: dict[str, dict[str, object]],
    candidates: Sequence[dict[str, object]],
    permutations: int,
) -> dict[str, object]:
    """Historical circular screen, retained only to document its retirement.

    The candidate set itself is selected by isolated recurrence, so excluding
    every selected candidate from the comparison universe makes this global
    statistic invalid.  ``main`` must use ``retired_global_test`` instead.
    """
    observed = sum(bool(row["function_candidate"]) for row in candidates)
    candidate_tokens = {str(row["token"]) for row in candidates}
    target_rows = [inventory[token] for token in candidate_tokens if token in inventory]
    universe = [row for token, row in inventory.items() if token not in candidate_tokens]
    candidate_lookup = {str(row["token"]): row for row in candidates}

    def distance(a: dict[str, object], b: dict[str, object]) -> tuple[int, int]:
        return (
            abs(int(a["length"]) - int(b["length"])),
            0 if a["frequency_bin"] == b["frequency_bin"] else 1,
        )

    # Statistic for a random matched type is whether it would meet the purely
    # structural cross-site/strict recurrence conditions.  Significance itself
    # is not recycled into the random statistic.
    structural_tokens = {
        str(row["token"])
        for row in candidates
        if row["cross_site"] and len(row["strict_documents"]) >= 2 and len(row["nonadministrative_documents"]) >= 2
    }
    rng = random.Random(SEED)
    distribution = Counter()
    extreme = 0
    for _ in range(permutations):
        available = list(universe)
        selected = []
        for target in target_rows:
            best = min(distance(target, option) for option in available)
            pool = [option for option in available if distance(target, option) == best]
            choice = rng.choice(pool)
            available.remove(choice)
            selected.append(str(choice["token"]))
        value = sum(token in structural_tokens for token in selected)
        distribution[value] += 1
        extreme += value >= observed
    return {
        "observed_promoted_candidates": observed,
        "matched_types_per_draw": len(target_rows),
        "permutations": permutations,
        "empirical_p": (extreme + 1) / (permutations + 1),
        "null_distribution": dict(sorted(distribution.items())),
    }


def retired_global_test(promoted_candidates: int) -> dict[str, object]:
    return {
        "observed_promoted_candidates": promoted_candidates,
        "matched_types_per_draw": 0,
        "permutations": 0,
        "empirical_p": 1.0,
        "null_distribution": {},
        "status": "RETIRED_BEFORE_EXECUTION_CIRCULAR_SELECTION_NULL",
    }


def verdict_for_promotions(promoted: Sequence[dict[str, object]]) -> str:
    if promoted:
        return "ONE_OR_MORE_SOURCE_CLEAN_CROSS_SITE_LABEL_CANDIDATES"
    return "NO_NEW_ISOLATED_LABEL_FUNCTION_PROMOTION"


def render(payload: dict[str, object]) -> str:
    lines = [
        "ROUND r628 — CROSS-SITE ISOLATED, UNCOUNTED LABEL SCREEN",
        "=" * 78,
        "",
        "SCOPE",
        "-" * 78,
        f"Corpus: {payload['loader']['selected']} ({payload['loader']['documents']:,} documents)",
        f"Word occurrences: {payload['word_occurrences']:,}",
        f"Isolated one-word/no-numeral documents: {payload['isolated_documents']}",
        f"Strict one-content-item subset: {payload['strict_isolated_documents']}",
        "",
        "RECURRING ISOLATED TYPES",
        "-" * 78,
    ]
    if not payload["candidates"]:
        lines.append("No type occurs on two independent isolated-label artifacts.")
    for row in payload["candidates"]:
        marker = "FUNCTION-CANDIDATE" if row["function_candidate"] else "screen"
        lines.append(
            f"{marker:18s} {row['token']:24s} isolated={row['isolated_occurrences']}/"
            f"{row['all_occurrences']} artifacts={len(row['artifacts'])} "
            f"known-sites={','.join(row['known_sites']) or '(none recorded)'} "
            f"q={row['bh_q']:.6g}"
        )
        metadata_note = ""
        if row["known_sites"] != row["sites"]:
            metadata_note = f"; raw-site-metadata={','.join(row['sites']) or '(blank)'}"
        lines.append(
            f"  docs={','.join(row['documents'])}; supports={row['support_counts']}"
            f"{metadata_note}"
        )
    lines.extend([
        "",
        "MATCHED GLOBAL CHECK",
        "-" * 78,
        f"Promoted candidates: {payload['matched_global_test']['observed_promoted_candidates']}",
        f"Global matched test: {payload['matched_global_test'].get('status', 'not run')}",
        "",
        "VERDICT",
        "-" * 78,
        str(payload["verdict"]),
        "",
        "A FUNCTION-CANDIDATE means only 'conventional isolated label/formula on",
        "independent objects'.  It does not identify the labelled object, owner,",
        "recipient, workshop, deity, language, or pronunciation.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--permutations", type=int, default=500_000)
    args = parser.parse_args()

    documents, loader = load_documents(require_calibration=True)
    occurrences = build_occurrences(documents)
    isolated = isolated_rows(documents, occurrences)
    flags = load_external_doc_flags()
    candidates = candidate_rows(occurrences, isolated, flags)

    # Frozen high-priority check from r623-r624.
    target = next((row for row in candidates if row["token"] == "*306-TA-JE"), None)
    if target is None or len(target["artifacts"]) < 2 or len(target["known_sites"]) < 2:
        raise RuntimeError(f"cross-site *306-TA-JE calibration failed: {target}")

    promoted = [row for row in candidates if row["function_candidate"]]
    global_test = retired_global_test(len(promoted))
    verdict = verdict_for_promotions(promoted)

    payload: dict[str, object] = {
        "round": ROUND,
        "loader": loader,
        "word_occurrences": len(occurrences),
        "isolated_documents": len(isolated),
        "strict_isolated_documents": sum(bool(row["strict_one_content_item"]) for row in isolated),
        "isolated_rows": isolated,
        "candidates": candidates,
        "promoted_function_candidates": promoted,
        "target_306_ta_je": target,
        "matched_global_test": global_test,
        "verdict": verdict,
    }
    write_json(REPORT, payload)
    text = render(payload)
    RESULT.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
