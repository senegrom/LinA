#!/usr/bin/env python3
"""R657: test whether R656's independent frequency-2 types are support-conditioned.

The complete set of seven exact clean-core types recurring on independent
physical objects is evaluated.  The test permutes the seven pair labels among
the 14 attested support positions, preserving the support multiset and pair
sizes.  It asks how often a random pairing matches at least as many supports as
the observed exact-token pairing.

This is an exploratory post-discovery structural test.  It may identify a
support-conditioned label *class*, but cannot assign a sound, translation,
named grammatical category, or language affiliation.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
R656 = ROOT / "reports/r656/clean_core_recurrence.json"
R655 = ROOT / "reports/r655/clean_core.json"
OUT_JSON = ROOT / "reports/r657/support_conditioned_labels.json"
OUT_TSV = ROOT / "reports/r657/support_conditioned_labels.tsv"
OUT_PRED = ROOT / "reports/r657/P38_support_replication_prediction.json"
OUT_RESULTS = ROOT / "analysis/r657_support_conditioned_low_frequency_labels_results.txt"


def broad_support(value: str) -> str:
    text = value.lower()
    if "nodule" in text:
        return "NODULE"
    if "roundel" in text:
        return "ROUNDEL"
    if "vessel" in text:
        return "VESSEL"
    if "inked" in text:
        return "INKED_INSCRIPTION"
    if any(word in text for word in ("tablet", "lames", "bar", "label")):
        return "TABLET_OR_LABEL"
    return "OTHER_OBJECT"


def function_candidate(support: str) -> str:
    return {
        "NODULE": "IDENTITY_TAG_EXPRESSION_CANDIDATE",
        "ROUNDEL": "ROUNDEL_CATEGORY_LABEL_CANDIDATE",
        "VESSEL": "VESSEL_MARK_OR_LABEL_CANDIDATE",
        "INKED_INSCRIPTION": "ISOLATED_INKED_LABEL_OR_FORMULA_CANDIDATE",
    }.get(support, "SUPPORT_CONDITIONED_LABEL_CANDIDATE")


@lru_cache(maxsize=None)
def matching_distribution(labels: tuple[str, ...]) -> tuple[tuple[int, int], ...]:
    """Return (matched_pairs, number_of_labeled_matchings) for all pairings."""
    if not labels:
        return ((0, 1),)
    first = labels[0]
    counts: Counter[int] = Counter()
    for index in range(1, len(labels)):
        second = labels[index]
        remainder = tuple(sorted(labels[1:index] + labels[index + 1 :]))
        for matches, ways in matching_distribution(remainder):
            counts[matches + int(first == second)] += ways
    return tuple(sorted(counts.items()))


def tail_probability(labels: list[str], observed: int) -> dict[str, Any]:
    distribution = dict(matching_distribution(tuple(sorted(labels))))
    total = sum(distribution.values())
    tail = sum(ways for matches, ways in distribution.items() if matches >= observed)
    return {
        "observed_matched_pairs": observed,
        "total_pairings": total,
        "tail_pairings": tail,
        "exact_p_greater_equal": tail / total,
        "distribution": {str(key): value for key, value in sorted(distribution.items())},
    }


def analyse() -> dict[str, Any]:
    recurrence = json.loads(R656.read_text(encoding="utf-8"))
    clean = json.loads(R655.read_text(encoding="utf-8"))
    item_by_token: dict[str, list[dict[str, Any]]] = {}
    for item in clean["tokens"]:
        token = str(item["token"]).replace("₂", "2").replace("₃", "3").replace("₄", "4")
        item_by_token.setdefault(token, []).append(item)

    independent = [
        row for row in recurrence["repeated_types"]
        if str(row["recurrence_class"]).startswith("INDEPENDENT_")
    ]
    if len(independent) != 7:
        raise SystemExit(f"ABORT: expected seven independent repeated types, found {len(independent)}")

    rows: list[dict[str, Any]] = []
    exact_labels: list[str] = []
    broad_labels: list[str] = []
    for row in independent:
        token = row["token"]
        occurrences = item_by_token[token]
        if len(occurrences) != 2:
            raise SystemExit(f"ABORT: {token} no longer has exactly two clean-core occurrences")
        exact = [str(item["support"]) for item in occurrences]
        broad = [broad_support(value) for value in exact]
        exact_labels.extend(exact)
        broad_labels.extend(broad)
        rows.append({
            "token": token,
            "records": row["record_ids"],
            "sites": row["site_names"],
            "exact_supports": ";".join(exact),
            "broad_support": broad[0] if len(set(broad)) == 1 else ";".join(broad),
            "exact_support_match": len(set(exact)) == 1,
            "broad_support_match": len(set(broad)) == 1,
            "function_candidate": function_candidate(broad[0]) if len(set(broad)) == 1 else "NONE",
            "individual_promotion": "NONE_FREQUENCY_TWO",
        })

    exact_observed = sum(bool(row["exact_support_match"]) for row in rows)
    broad_observed = sum(bool(row["broad_support_match"]) for row in rows)
    exact_test = tail_probability(exact_labels, exact_observed)
    broad_test = tail_probability(broad_labels, broad_observed)
    if exact_test["total_pairings"] != 135135 or broad_test["total_pairings"] != 135135:
        raise SystemExit("ABORT: perfect-matching count drift")
    if exact_observed != 6 or broad_observed != 7:
        raise SystemExit("ABORT: observed support-match gate drift")

    return {
        "round": "r657",
        "status": "PASS",
        "design": "complete frequency-2 independent clean-core set; post-discovery exploratory exact label permutation",
        "independent_repeated_types": len(rows),
        "exact_support_matches": exact_observed,
        "broad_support_matches": broad_observed,
        "exact_support_test": exact_test,
        "broad_support_test": broad_test,
        "candidates": rows,
        "class_level_verdict": "EXPLORATORY_SUPPORT_CONDITIONED_LOW_FREQUENCY_LABEL_SYSTEM",
        "individual_promotions": [],
        "promotion_ceiling": "unnamed support-conditioned FUNCTION class only",
        "forbidden_inferences": [
            "sound value", "English gloss", "lexical READ", "named case or morpheme", "language affiliation"
        ],
    }


def write_outputs(result: dict[str, Any]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = [
        "token", "records", "sites", "exact_supports", "broad_support",
        "exact_support_match", "broad_support_match", "function_candidate",
        "individual_promotion",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in result["candidates"]:
            writer.writerow({key: row[key] for key in fields})

    prediction = {
        "prediction_id": "P38",
        "registered_by": "r657",
        "status": "LIVE_FUTURE_EVIDENCE",
        "unit": "first newly published, independently adjudicated exact-token occurrence",
        "targets": {
            row["token"]: row["broad_support"] for row in result["candidates"]
        },
        "success": "new exact occurrence is on the frozen broad support class",
        "failure": "new exact occurrence is securely on a different broad support class",
        "exclusions": [
            "another face of an already counted object",
            "duplicate database record",
            "source-contested reading",
            "damaged or uncertain exact-token identity",
        ],
        "claim_ceiling": "support-conditioned FUNCTION replication; never sound or meaning",
    }
    OUT_PRED.write_text(json.dumps(prediction, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    p_exact = result["exact_support_test"]["exact_p_greater_equal"]
    p_broad = result["broad_support_test"]["exact_p_greater_equal"]
    lines = [
        "=" * 78,
        "R657 -- SUPPORT-CONDITIONED LOW-FREQUENCY LABEL SYSTEM",
        "=" * 78,
        "STATUS: PASS (EXPLORATORY; POST-DISCOVERY)",
        "",
        f"Independent frequency-2 exact types: {result['independent_repeated_types']}",
        f"Exact-support matches: {result['exact_support_matches']}/7",
        f"Broad-support matches: {result['broad_support_matches']}/7",
        f"Exact label-permutation p(>= observed): {p_exact:.12g} "
        f"({result['exact_support_test']['tail_pairings']}/{result['exact_support_test']['total_pairings']})",
        f"Broad label-permutation p(>= observed): {p_broad:.12g} "
        f"({result['broad_support_test']['tail_pairings']}/{result['broad_support_test']['total_pairings']})",
        "",
        "CANDIDATE DOSSIERS",
    ]
    for row in result["candidates"]:
        lines.append(
            f"  {row['token']:<15} {row['broad_support']:<19} "
            f"{row['function_candidate']} | {row['records']}"
        )
    lines += [
        "",
        "INTERPRETATION",
        "All seven independent exact-repeat pairs stay within one broad support",
        "class. Under random reassignment of the seven pair labels among the 14",
        "observed support positions, a result this support-consistent occurs in",
        "45 of 135,135 perfect matchings (p = 1/3003). The same tail holds for",
        "the exact-support score: six matches are the maximum possible because",
        "PU2 occurs once on a clay vessel and once on a stone vessel.",
        "",
        "This is evidence that the frequency-2 clean-core repeats are conventional",
        "support-conditioned labels, not a random sample of free lexical material.",
        "It does not identify any individual denotation. Each item remains OPAQUE;",
        "P38 freezes the next-occurrence support prediction for future evidence.",
        "=" * 78,
    ]
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    result = analyse()
    write_outputs(result)
    print(OUT_RESULTS.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
