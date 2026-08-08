#!/usr/bin/env python3
"""R625: source-, site-, and genre-robust audit of terminal -JE.

This round is deliberately narrower than r623-r624.  It asks whether the -JE
signal survives conservative source flags and cluster controls.  It never maps
JE to a sound, named case, lexical gloss, or language family.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Sequence

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "tools"))
from linear_a_research import (  # noqa: E402
    EXPECTED_JE,
    Occurrence,
    build_occurrences,
    component_length,
    effective_site,
    ending,
    frequency_bin,
    is_administrative_support,
    load_documents,
    load_external_doc_flags,
    write_json,
)

ROUND = "r625"
RESULT = ROOT / "analysis" / "r625_terminal_je_source_robustness_results.txt"
REPORT = ROOT / "reports" / ROUND / "terminal_je_source_robustness.json"
SEED = 6252026


def logchoose(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hypergeom_probability(x: int, population: int, successes: int, draws: int) -> float:
    if not (max(0, draws - (population - successes)) <= x <= min(draws, successes)):
        return 0.0
    return math.exp(
        logchoose(successes, x)
        + logchoose(population - successes, draws - x)
        - logchoose(population, draws)
    )


def fisher_one_sided(a: int, b: int, c: int, d: int, alternative: str) -> float:
    """Fisher exact p for [[a,b],[c,d]], fixed margins."""
    population = a + b + c + d
    successes = a + c
    draws = a + b
    low = max(0, draws - (population - successes))
    high = min(draws, successes)
    if alternative == "less":
        xs = range(low, a + 1)
    elif alternative == "greater":
        xs = range(a, high + 1)
    else:
        observed = hypergeom_probability(a, population, successes, draws)
        xs = [x for x in range(low, high + 1) if hypergeom_probability(x, population, successes, draws) <= observed + 1e-15]
    return min(1.0, sum(hypergeom_probability(x, population, successes, draws) for x in xs))


def bh_adjust(pvalues: dict[str, float]) -> dict[str, float]:
    ordered = sorted(pvalues, key=pvalues.get)
    m = len(ordered)
    adjusted: dict[str, float] = {}
    running = 1.0
    for rank_from_end, key in enumerate(reversed(ordered), 1):
        rank = m - rank_from_end + 1
        running = min(running, pvalues[key] * m / rank)
        adjusted[key] = min(1.0, running)
    return adjusted


def je_occurrences(occurrences: Sequence[Occurrence]) -> list[Occurrence]:
    return [occ for occ in occurrences if ending(occ.token) == "JE"]


def calibration(rows: Sequence[Occurrence]) -> dict[str, object]:
    pairs = Counter((row.doc_id, row.token) for row in rows)
    expected_found = {
        doc_id: pairs[(doc_id, token)]
        for doc_id, token in EXPECTED_JE.items()
    }
    return {
        "occurrences": len(rows),
        "types": len({row.token for row in rows}),
        "documents": len({row.doc_id for row in rows}),
        "non_administrative": sum(not is_administrative_support(row.support) for row in rows),
        "document_final_content": sum(row.document_final_content for row in rows),
        "followed_by_numeral": sum(row.followed_by_numeral for row in rows),
        "expected_anchor_multiplicity": expected_found,
    }


def occurrence_tests(target: Sequence[Occurrence], background: Sequence[Occurrence]) -> dict[str, object]:
    a_num = sum(row.followed_by_numeral for row in target)
    c_num = sum(row.followed_by_numeral for row in background)
    a_final = sum(row.document_final_content for row in target)
    c_final = sum(row.document_final_content for row in background)
    a_nonadmin = sum(not is_administrative_support(row.support) for row in target)
    c_nonadmin = sum(not is_administrative_support(row.support) for row in background)
    return {
        "target_n": len(target),
        "background_n": len(background),
        "numeral_followed": {
            "target": a_num,
            "background": c_num,
            "p_depleted": fisher_one_sided(a_num, len(target) - a_num, c_num, len(background) - c_num, "less"),
        },
        "document_final": {
            "target": a_final,
            "background": c_final,
            "p_enriched": fisher_one_sided(a_final, len(target) - a_final, c_final, len(background) - c_final, "greater"),
        },
        "non_administrative": {
            "target": a_nonadmin,
            "background": c_nonadmin,
            "p_enriched": fisher_one_sided(a_nonadmin, len(target) - a_nonadmin, c_nonadmin, len(background) - c_nonadmin, "greater"),
        },
    }


def type_rows(occurrences: Sequence[Occurrence]) -> dict[str, dict[str, object]]:
    grouped: dict[str, list[Occurrence]] = defaultdict(list)
    for row in occurrences:
        grouped[row.token].append(row)
    output: dict[str, dict[str, object]] = {}
    for token, rows in grouped.items():
        sites = {effective_site(row) for row in rows}
        output[token] = {
            "token": token,
            "ending": ending(token),
            "length": component_length(token),
            "frequency": len(rows),
            "frequency_bin": frequency_bin(len(rows)),
            "site_breadth": len(sites),
            "sites": sorted(sites),
            "documents": sorted({row.doc_id for row in rows}),
            "always_final": all(row.document_final_content for row in rows),
            "always_nonadmin": all(not is_administrative_support(row.support) for row in rows),
            "never_numeral_followed": not any(row.followed_by_numeral for row in rows),
        }
    return output


def composite(row: dict[str, object]) -> int:
    return int(bool(row["always_final"])) + int(bool(row["always_nonadmin"])) + int(bool(row["never_numeral_followed"]))


def distance(a: dict[str, object], b: dict[str, object]) -> tuple[int, int, int]:
    return (
        abs(int(a["length"]) - int(b["length"])),
        0 if a["frequency_bin"] == b["frequency_bin"] else 1,
        abs(int(a["site_breadth"]) - int(b["site_breadth"])),
    )


def matched_group_score(
    targets: Sequence[dict[str, object]],
    universe: Sequence[dict[str, object]],
    rng: random.Random,
) -> int:
    available = list(universe)
    score = 0
    for target in sorted(targets, key=lambda row: (row["frequency"], row["length"]), reverse=True):
        best_distance = min(distance(target, candidate) for candidate in available)
        pool = [candidate for candidate in available if distance(target, candidate) == best_distance]
        chosen = rng.choice(pool)
        available.remove(chosen)
        score += composite(chosen)
    return score


def matched_type_test(
    rows: dict[str, dict[str, object]],
    target_ending: str,
    permutations: int,
    seed: int,
) -> dict[str, object]:
    target = [row for row in rows.values() if row["ending"] == target_ending]
    universe = [row for row in rows.values() if row["ending"] != target_ending]
    observed = sum(composite(row) for row in target)

    # The original implementation recomputed every target/candidate distance
    # for every permutation.  Distances are invariant, so prepare ordered
    # candidate bands once.  During each draw only the handful of previously
    # selected candidates need to be excluded.  Preserving target, universe,
    # and band order makes this deterministic optimisation exactly equivalent
    # to ``matched_group_score`` for the same random seed.
    ordered_target = sorted(
        target,
        key=lambda row: (row["frequency"], row["length"]),
        reverse=True,
    )
    candidate_scores = [composite(candidate) for candidate in universe]
    candidate_bands: list[list[list[int]]] = []
    for target_row in ordered_target:
        by_distance: dict[tuple[int, int, int], list[int]] = defaultdict(list)
        for candidate_index, candidate in enumerate(universe):
            by_distance[distance(target_row, candidate)].append(candidate_index)
        candidate_bands.append([by_distance[key] for key in sorted(by_distance)])

    rng = random.Random(seed)
    extreme = 0
    distribution = Counter()
    for _ in range(permutations):
        removed: set[int] = set()
        value = 0
        for bands in candidate_bands:
            for band in bands:
                pool = [index for index in band if index not in removed]
                if not pool:
                    continue
                chosen = rng.choice(pool)
                removed.add(chosen)
                value += candidate_scores[chosen]
                break
        distribution[value] += 1
        extreme += value >= observed
    return {
        "ending": target_ending,
        "target_types": len(target),
        "observed_composite": observed,
        "maximum_composite": 3 * len(target),
        "permutations": permutations,
        "empirical_p": (extreme + 1) / (permutations + 1),
        "null_distribution": dict(sorted(distribution.items())),
        "target_rows": target,
    }


def ending_screen(rows: dict[str, dict[str, object]], permutations: int) -> dict[str, object]:
    counts = Counter(str(row["ending"]) for row in rows.values() if row["ending"])
    eligible = sorted(ending_name for ending_name, count in counts.items() if count >= 4)
    tests = {}
    for index, ending_name in enumerate(eligible):
        tests[ending_name] = matched_type_test(
            rows,
            ending_name,
            permutations,
            SEED + index * 1009,
        )
    qvalues = bh_adjust({name: float(result["empirical_p"]) for name, result in tests.items()})
    for name, qvalue in qvalues.items():
        tests[name]["bh_q"] = qvalue
        tests[name]["bonferroni_p"] = min(1.0, float(tests[name]["empirical_p"]) * len(tests))
    return {"eligible_endings": eligible, "tests": tests}


def filtered_occurrences(
    occurrences: Sequence[Occurrence],
    flags: dict[str, set[str]],
    excluded_flags: set[str],
) -> list[Occurrence]:
    return [row for row in occurrences if not (flags.get(row.doc_id, set()) & excluded_flags)]


def leave_one_site_out(occurrences: Sequence[Occurrence]) -> list[dict[str, object]]:
    target = je_occurrences(occurrences)
    sites = sorted({effective_site(row) for row in target})
    output = []
    for site in sites:
        reduced = [row for row in occurrences if effective_site(row) != site]
        target_reduced = je_occurrences(reduced)
        background = [row for row in reduced if ending(row.token) != "JE"]
        output.append({"excluded_site": site, **occurrence_tests(target_reduced, background)})
    return output


def cluster_collapse(rows: Sequence[Occurrence]) -> list[Occurrence]:
    """One row per word type/site, reducing duplicate faces/objects conservatively."""
    seen: set[tuple[str, str]] = set()
    result = []
    for row in rows:
        key = (row.token, effective_site(row))
        if key in seen:
            continue
        seen.add(key)
        result.append(row)
    return result


def verdict(payload: dict[str, object]) -> str:
    full = payload["full_occurrence_tests"]
    matched = payload["full_type_screen"]["tests"]["JE"]
    sensitivity = payload["sensitivity"]
    full_three = (
        full["numeral_followed"]["p_depleted"] < 0.05
        and full["document_final"]["p_enriched"] < 0.05
        and full["non_administrative"]["p_enriched"] < 0.05
    )
    sensitive_p = max(
        scenario["tests"]["JE"]["empirical_p"]
        for scenario in sensitivity.values()
        if "tests" in scenario and "JE" in scenario["tests"]
    )
    if full_three and matched["bh_q"] < 0.05 and sensitive_p < 0.05:
        return "ROBUST_UNNAMED_RELATIONAL_ENDING_CANDIDATE"
    if matched["bh_q"] < 0.05 or full_three:
        return "CLUSTER_OR_SOURCE_SENSITIVE_MORPHOLOGICAL_CANDIDATE"
    return "DISTRIBUTIONAL_LEAD_ONLY"


def render(payload: dict[str, object]) -> str:
    calibration_data = payload["calibration"]
    full = payload["full_occurrence_tests"]
    je = payload["full_type_screen"]["tests"]["JE"]
    lines = [
        "ROUND r625 — TERMINAL -JE SOURCE, SITE, AND GENRE ROBUSTNESS",
        "=" * 78,
        "",
        "SCOPE",
        "-" * 78,
        f"Corpus surface: {payload['loader']['selected']}",
        f"Documents: {payload['loader']['documents']:,}",
        f"Valid phonetic-word occurrences: {payload['word_occurrences']:,}",
        "The conventional label JE is not treated as a proved sound value.",
        "",
        "FROZEN r623/r624 CALIBRATION",
        "-" * 78,
        f"-JE occurrences: {calibration_data['occurrences']}",
        f"-JE word types: {calibration_data['types']}",
        f"Non-administrative: {calibration_data['non_administrative']}/{calibration_data['occurrences']}",
        f"Document-final content word: {calibration_data['document_final_content']}/{calibration_data['occurrences']}",
        f"Directly followed by numeral: {calibration_data['followed_by_numeral']}/{calibration_data['occurrences']}",
        "",
        "OCCURRENCE-LEVEL EXACT TESTS",
        "-" * 78,
        f"Numeral depletion p = {full['numeral_followed']['p_depleted']:.10g}",
        f"Document-final enrichment p = {full['document_final']['p_enriched']:.10g}",
        f"Non-administrative enrichment p = {full['non_administrative']['p_enriched']:.10g}",
        "",
        "MATCHED TYPE-LEVEL MULTIPLE-ENDING SCREEN",
        "-" * 78,
        f"Eligible endings: {len(payload['full_type_screen']['eligible_endings'])}",
        f"JE types: {je['target_types']}",
        f"JE composite: {je['observed_composite']}/{je['maximum_composite']}",
        f"JE empirical p = {je['empirical_p']:.10g}",
        f"JE BH q = {je['bh_q']:.10g}",
        f"JE Bonferroni p = {je['bonferroni_p']:.10g}",
        "",
        "SENSITIVITY",
        "-" * 78,
    ]
    for name, scenario in payload["sensitivity"].items():
        test = scenario.get("tests", {}).get("JE")
        if test:
            lines.append(
                f"{name}: n={scenario['occurrences']:,}, JE types={test['target_types']}, "
                f"p={test['empirical_p']:.6g}, q={test.get('bh_q', float('nan')):.6g}"
            )
        else:
            lines.append(f"{name}: JE no longer eligible")
    lines.extend([
        "",
        "LEAVE-ONE-JE-SITE-OUT",
        "-" * 78,
    ])
    for row in payload["leave_one_site_out"]:
        lines.append(
            f"exclude {row['excluded_site']}: n={row['target_n']}; "
            f"p(num depletion)={row['numeral_followed']['p_depleted']:.5g}; "
            f"p(final)={row['document_final']['p_enriched']:.5g}; "
            f"p(non-admin)={row['non_administrative']['p_enriched']:.5g}"
        )
    lines.extend([
        "",
        "VERDICT",
        "-" * 78,
        str(payload["verdict"]),
        "",
        "The only permitted promotion is an unnamed distributional/morphological",
        "candidate.  This round cannot identify a genitive, possessive, allative,",
        "adjectival, dedicatory, phonetic, lexical, or language-family value.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--permutations", type=int, default=1_000_000)
    parser.add_argument("--screen-permutations", type=int, default=200_000)
    args = parser.parse_args()

    documents, loader = load_documents(require_calibration=True)
    occurrences = build_occurrences(documents)
    target = je_occurrences(occurrences)
    calibration_data = calibration(target)

    # Abort rather than silently changing the test population.
    expected = {
        "occurrences": 8,
        "types": 7,
        "documents": 8,
        "non_administrative": 6,
        "document_final_content": 7,
        "followed_by_numeral": 0,
    }
    for key, value in expected.items():
        if calibration_data[key] != value:
            raise RuntimeError(f"r623/r624 calibration mismatch for {key}: {calibration_data[key]} != {value}; {calibration_data}")
    if not all(calibration_data["expected_anchor_multiplicity"].values()):
        raise RuntimeError(f"missing frozen JE anchors: {calibration_data}")

    background = [row for row in occurrences if ending(row.token) != "JE"]
    rows = type_rows(occurrences)
    full_screen = ending_screen(rows, args.screen_permutations)
    # Re-run JE at the larger budget and replace only its Monte Carlo result.
    full_screen["tests"]["JE"] = matched_type_test(rows, "JE", args.permutations, SEED)
    pvalues = {name: float(result["empirical_p"]) for name, result in full_screen["tests"].items()}
    qvalues = bh_adjust(pvalues)
    for name, result in full_screen["tests"].items():
        result["bh_q"] = qvalues[name]
        result["bonferroni_p"] = min(
            1.0,
            result["empirical_p"] * len(full_screen["tests"]),
        )

    flags = load_external_doc_flags()
    scenarios: dict[str, list[Occurrence]] = {
        "exclude_any_external_flag": filtered_occurrences(occurrences, flags, {"underdot", "source_divergence", "candidate_erratum"}),
        "exclude_underdot_docs": filtered_occurrences(occurrences, flags, {"underdot"}),
        "exclude_source_divergence_docs": filtered_occurrences(occurrences, flags, {"source_divergence"}),
        "exclude_thera": [row for row in occurrences if effective_site(row) not in {"THE", "THERA"}],
        "collapse_type_by_site": cluster_collapse(occurrences),
    }
    sensitivity: dict[str, object] = {}
    for index, (name, scenario_rows) in enumerate(scenarios.items()):
        scenario_types = type_rows(scenario_rows)
        screen = ending_screen(scenario_types, min(args.screen_permutations, 100_000))
        if "JE" in screen["tests"]:
            screen["tests"]["JE"] = matched_type_test(
                scenario_types, "JE", min(args.permutations, 300_000), SEED + 50_000 + index
            )
            pvals = {key: float(value["empirical_p"]) for key, value in screen["tests"].items()}
            qvals = bh_adjust(pvals)
            for key, value in screen["tests"].items():
                value["bh_q"] = qvals[key]
                value["bonferroni_p"] = min(
                    1.0,
                    value["empirical_p"] * len(screen["tests"]),
                )
        sensitivity[name] = {"occurrences": len(scenario_rows), **screen}

    payload: dict[str, object] = {
        "round": ROUND,
        "seed": SEED,
        "loader": loader,
        "word_occurrences": len(occurrences),
        "calibration": calibration_data,
        "full_occurrence_tests": occurrence_tests(target, background),
        "full_type_screen": full_screen,
        "external_flags_for_je_docs": {
            row.doc_id: sorted(flags.get(row.doc_id, set())) for row in target
        },
        "sensitivity": sensitivity,
        "leave_one_site_out": leave_one_site_out(occurrences),
    }
    payload["verdict"] = verdict(payload)
    write_json(REPORT, payload)
    RESULT.write_text(render(payload), encoding="utf-8")
    print(render(payload))


if __name__ == "__main__":
    main()
