#!/usr/bin/env python3
"""R627: exhaustive stem network for terminal -TE and -JE.

The experiment tests whether TE and JE repeatedly occupy the same detachable
word-final slot across visible stems.  It preserves ending frequencies and
word-frequency/length strata in its randomisation.  A shared slot is a
morphological function; it is not a named case, sound value, or translation.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from linear_a_research import (  # noqa: E402
    Occurrence,
    build_occurrences,
    component_length,
    effective_site,
    ending,
    frequency_bin,
    load_documents,
    load_external_doc_flags,
    stem,
    write_json,
)

ROUND = "r627"
RESULT = ROOT / "analysis" / "r627_suffix_slot_network_results.txt"
REPORT = ROOT / "reports" / ROUND / "suffix_slot_network.json"
SEED = 6272026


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


def fisher_one_sided(a: int, b: int, c: int, d: int, alternative: str) -> float:
    population = a + b + c + d
    successes = a + c
    draws = a + b
    low = max(0, draws - (population - successes))
    high = min(draws, successes)
    xs = range(a, high + 1) if alternative == "greater" else range(low, a + 1)
    return min(1.0, sum(hypergeom(x, population, successes, draws) for x in xs))


def type_inventory(occurrences: Sequence[Occurrence]) -> dict[str, dict[str, object]]:
    grouped: dict[str, list[Occurrence]] = defaultdict(list)
    for row in occurrences:
        grouped[row.token].append(row)
    inventory = {}
    for token, rows in grouped.items():
        inventory[token] = {
            "token": token,
            "stem": stem(token),
            "ending": ending(token),
            "frequency": len(rows),
            "frequency_bin": frequency_bin(len(rows)),
            "length": component_length(token),
            "documents": sorted({row.doc_id for row in rows}),
            "sites": sorted({effective_site(row) for row in rows}),
            "followed_by_numeral": sum(row.followed_by_numeral for row in rows),
            "document_final": sum(row.document_final_content for row in rows),
            "occurrences": len(rows),
        }
    return inventory


def stem_families(inventory: dict[str, dict[str, object]]) -> dict[str, dict[str, object]]:
    by_stem: dict[str, list[dict[str, object]]] = defaultdict(list)
    tokens = set(inventory)
    for row in inventory.values():
        if row["stem"]:
            by_stem[str(row["stem"])].append(row)
    output = {}
    for base, rows in by_stem.items():
        endings = sorted({str(row["ending"]) for row in rows})
        output[base] = {
            "stem": base,
            "bare_attested": base in tokens,
            "bare": inventory.get(base),
            "endings": endings,
            "forms": sorted(rows, key=lambda row: str(row["token"])),
            "has_te": "TE" in endings,
            "has_je": "JE" in endings,
            "sites": sorted({site for row in rows for site in row["sites"]}),
        }
    return output


def statistics(families: dict[str, dict[str, object]]) -> dict[str, int]:
    return {
        "te_je_same_stem": sum(row["has_te"] and row["has_je"] for row in families.values()),
        "bare_je": sum(row["bare_attested"] and row["has_je"] for row in families.values()),
        "bare_te": sum(row["bare_attested"] and row["has_te"] for row in families.values()),
        "bare_te_je_triplet": sum(row["bare_attested"] and row["has_te"] and row["has_je"] for row in families.values()),
    }


def permutation_test(
    inventory: dict[str, dict[str, object]],
    observed: dict[str, int],
    permutations: int,
) -> dict[str, object]:
    rows = [row for row in inventory.values() if row["stem"] and row["ending"]]
    # Endings are exchangeable only within a conservative word-length and
    # frequency stratum.  Stems and bare-form inventory remain fixed.
    strata: dict[tuple[int, str], list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        strata[(int(row["length"]), str(row["frequency_bin"]))].append(index)
    endings = [str(row["ending"]) for row in rows]
    bare_tokens = set(inventory)
    rng = random.Random(SEED)
    extreme = Counter()
    distributions = {key: Counter() for key in observed}

    for _ in range(permutations):
        permuted = endings[:]
        for indexes in strata.values():
            values = [permuted[index] for index in indexes]
            rng.shuffle(values)
            for index, value in zip(indexes, values):
                permuted[index] = value
        assigned: dict[str, set[str]] = defaultdict(set)
        for row, suffix in zip(rows, permuted):
            assigned[str(row["stem"])].add(suffix)
        stats = {
            "te_je_same_stem": sum("TE" in values and "JE" in values for values in assigned.values()),
            "bare_je": sum(stem_name in bare_tokens and "JE" in values for stem_name, values in assigned.items()),
            "bare_te": sum(stem_name in bare_tokens and "TE" in values for stem_name, values in assigned.items()),
            "bare_te_je_triplet": sum(stem_name in bare_tokens and "TE" in values and "JE" in values for stem_name, values in assigned.items()),
        }
        for key, value in stats.items():
            distributions[key][value] += 1
            extreme[key] += value >= observed[key]

    return {
        "permutations": permutations,
        "strata": {f"length={key[0]}|freq={key[1]}": len(indexes) for key, indexes in sorted(strata.items())},
        "tests": {
            key: {
                "observed": observed[key],
                "empirical_p": (extreme[key] + 1) / (permutations + 1),
                "null_distribution": dict(sorted(distributions[key].items())),
            }
            for key in observed
        },
    }


def ending_context(occurrences: Sequence[Occurrence], suffix: str) -> dict[str, object]:
    rows = [row for row in occurrences if ending(row.token) == suffix]
    return {
        "occurrences": len(rows),
        "types": len({row.token for row in rows}),
        "sites": sorted({effective_site(row) for row in rows}),
        "numeral_followed": sum(row.followed_by_numeral for row in rows),
        "document_final": sum(row.document_final_content for row in rows),
        "documents": sorted({row.doc_id for row in rows}),
    }


def context_contrast(te: dict[str, object], je: dict[str, object]) -> dict[str, float]:
    te_n = int(te["occurrences"])
    je_n = int(je["occurrences"])
    te_num = int(te["numeral_followed"])
    je_num = int(je["numeral_followed"])
    te_final = int(te["document_final"])
    je_final = int(je["document_final"])
    return {
        "je_more_numeral_depleted_p": fisher_one_sided(je_num, je_n - je_num, te_num, te_n - te_num, "less"),
        "je_more_document_final_p": fisher_one_sided(je_final, je_n - je_final, te_final, te_n - te_final, "greater"),
    }


def source_sensitivity(
    occurrences: Sequence[Occurrence],
    flags: dict[str, set[str]],
) -> dict[str, object]:
    scenarios = {
        "all": occurrences,
        "exclude_any_flag": [row for row in occurrences if not flags.get(row.doc_id)],
        "exclude_underdot": [row for row in occurrences if "underdot" not in flags.get(row.doc_id, set())],
        "exclude_source_divergence": [row for row in occurrences if "source_divergence" not in flags.get(row.doc_id, set())],
    }
    output = {}
    for name, rows in scenarios.items():
        inventory = type_inventory(rows)
        families = stem_families(inventory)
        output[name] = {
            "occurrences": len(rows),
            "statistics": statistics(families),
            "te_je_families": [
                row for row in families.values() if row["has_te"] and row["has_je"]
            ],
        }
    return output


def render(payload: dict[str, object]) -> str:
    lines = [
        "ROUND r627 — TERMINAL -TE / -JE STEM-SLOT NETWORK",
        "=" * 78,
        "",
        "SCOPE",
        "-" * 78,
        f"Corpus surface: {payload['loader']['selected']}",
        f"Documents: {payload['loader']['documents']:,}",
        f"Word occurrences: {payload['word_occurrences']:,}",
        f"Word types: {payload['word_types']:,}",
        "",
        "OBSERVED STEM RELATIONS",
        "-" * 78,
    ]
    for key, value in payload["observed_statistics"].items():
        test = payload["permutation"]["tests"][key]
        lines.append(f"{key}: {value}; matched permutation p={test['empirical_p']:.10g}")
    lines.extend([
        "",
        "STEMS WITH BOTH -TE AND -JE",
        "-" * 78,
    ])
    both = payload["te_je_families"]
    if not both:
        lines.append("None.")
    for row in both:
        forms = ", ".join(form["token"] for form in row["forms"] if form["ending"] in {"TE", "JE"})
        lines.append(
            f"{row['stem']}: bare={'yes' if row['bare_attested'] else 'no'}; "
            f"forms={forms}; sites={','.join(row['sites'])}"
        )
    lines.extend([
        "",
        "ENDING CONTEXT",
        "-" * 78,
        f"-TE: {payload['te_context']['occurrences']} occurrences / {payload['te_context']['types']} types; "
        f"numeral-followed={payload['te_context']['numeral_followed']}; final={payload['te_context']['document_final']}",
        f"-JE: {payload['je_context']['occurrences']} occurrences / {payload['je_context']['types']} types; "
        f"numeral-followed={payload['je_context']['numeral_followed']}; final={payload['je_context']['document_final']}",
        f"JE more numeral-depleted than TE: p={payload['context_contrast']['je_more_numeral_depleted_p']:.8g}",
        f"JE more document-final than TE: p={payload['context_contrast']['je_more_document_final_p']:.8g}",
        "",
        "SOURCE SENSITIVITY",
        "-" * 78,
    ])
    for name, scenario in payload["source_sensitivity"].items():
        lines.append(f"{name}: {scenario['statistics']}")
    lines.extend([
        "",
        "VERDICT",
        "-" * 78,
        str(payload["verdict"]),
        "",
        "A repeated TE/JE stem slot would support morphology.  It would still not",
        "identify either suffix as a named case or justify a phonetic, lexical,",
        "theonymic, toponymic, or language-family interpretation.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--permutations", type=int, default=1_000_000)
    args = parser.parse_args()

    documents, loader = load_documents(require_calibration=True)
    occurrences = build_occurrences(documents)
    inventory = type_inventory(occurrences)
    families = stem_families(inventory)

    required = {"A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE"}
    missing = required - set(inventory)
    if missing:
        raise RuntimeError(f"r624 A-TA-NA calibration missing: {sorted(missing)}")

    observed = statistics(families)
    permutation = permutation_test(inventory, observed, args.permutations)
    te = ending_context(occurrences, "TE")
    je = ending_context(occurrences, "JE")
    if je["occurrences"] != 8 or je["types"] != 7:
        raise RuntimeError(f"r624 JE calibration failed: {je}")
    flags = load_external_doc_flags()
    both = sorted(
        (row for row in families.values() if row["has_te"] and row["has_je"]),
        key=lambda row: str(row["stem"]),
    )

    core_p = permutation["tests"]["te_je_same_stem"]["empirical_p"]
    triplet_p = permutation["tests"]["bare_te_je_triplet"]["empirical_p"]
    if observed["te_je_same_stem"] >= 2 and core_p < 0.05:
        verdict = "REPLICATED_SHARED_SUFFIX_SLOT_CANDIDATE"
    elif observed["bare_te_je_triplet"] >= 1:
        verdict = "SINGLE_HIGH_VALUE_TRIPLET_NOT_A_GENERAL_PARADIGM"
    else:
        verdict = "NO_TE_JE_SHARED_STEM_PARADIGM"

    payload: dict[str, object] = {
        "round": ROUND,
        "loader": loader,
        "word_occurrences": len(occurrences),
        "word_types": len(inventory),
        "observed_statistics": observed,
        "permutation": permutation,
        "te_je_families": both,
        "bare_je_families": sorted(
            (row for row in families.values() if row["bare_attested"] and row["has_je"]),
            key=lambda row: str(row["stem"]),
        ),
        "bare_te_families": sorted(
            (row for row in families.values() if row["bare_attested"] and row["has_te"]),
            key=lambda row: str(row["stem"]),
        ),
        "te_context": te,
        "je_context": je,
        "context_contrast": context_contrast(te, je),
        "source_flags_for_te_je_documents": {
            doc_id: sorted(flags.get(doc_id, set()))
            for doc_id in sorted(set(te["documents"]) | set(je["documents"]))
        },
        "source_sensitivity": source_sensitivity(occurrences, flags),
        "verdict": verdict,
        "triplet_empirical_p": triplet_p,
    }
    write_json(REPORT, payload)
    text = render(payload)
    RESULT.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
