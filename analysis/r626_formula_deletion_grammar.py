#!/usr/bin/env python3
"""R626: deletion-aware grammar of the recurrent offering formula.

The fixed family order established in r623 is treated as the sole starting
constraint.  This round asks how slots may be omitted and whether unclassified
words recur in a stable interval between known families.  Stable interval
membership can justify a FUNCTION-level formula subslot; it cannot supply a
phonetic reading or English gloss.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from linear_a_research import (  # noqa: E402
    Occurrence,
    beta_interval,
    build_occurrences,
    effective_site,
    load_documents,
    write_json,
)

ROUND = "r626"
RESULT = ROOT / "analysis" / "r626_formula_deletion_grammar_results.txt"
REPORT = ROOT / "reports" / ROUND / "formula_deletion_grammar.json"
SLOTS = ("S1", "S3", "S4", "S5", "S6")
SLOT_INDEX = {slot: index for index, slot in enumerate(SLOTS)}
SEED = 6262026


def fallback_family(token: str) -> str | None:
    if "*301" in token:
        return "S1"
    if "SA-SA-RA-ME" in token or token == "JA-SA-SA-RA":
        # IO Za 16 writes JA-SA-SA-RA | ME across a documented boundary.
        # The frozen r413/r623 inventory treats the first fragment as the
        # attested S3 family after reconstruction.
        return "S3"
    if token.startswith("U-NA-") or "KA-NA-SI" in token or token.endswith("NA-SI"):
        return "S4"
    if token == "I-PI" or token.startswith(("I-PI-NA-MA", "I-PI-NA-MI")):
        return "S5"
    if token.startswith("SI-RU"):
        return "S6"
    return None


def _value_matcher(value: Any, slot: str) -> Callable[[str], bool] | None:
    if hasattr(value, "search") and callable(value.search):
        return lambda token: bool(value.search(token))
    if isinstance(value, str):
        if value.startswith("^") or any(ch in value for ch in "[]()|?+\\"):
            try:
                pattern = re.compile(value)
                return lambda token: bool(pattern.search(token))
            except re.error:
                pass
        return lambda token: token == value or value in token
    if isinstance(value, (set, list, tuple)) and value:
        text_values = {str(item) for item in value}
        return lambda token: token in text_values
    if callable(value):
        def wrapped(token: str) -> bool:
            try:
                result = value(token)
                return result is True or result == slot
            except Exception:
                return False
        return wrapped
    return None


def discover_family_classifier() -> tuple[Callable[[str], str | None], dict[str, object]]:
    """Reuse frozen r623 definitions when they are exposed as module globals."""
    path = ROOT / "analysis" / "r623_asasa_formula_hypothesis_audit.py"
    diagnostics: dict[str, object] = {
        "source": "embedded frozen r413/r623 inventory",
        "mapping_name": None,
        "function_name": None,
    }
    if path.exists():
        try:
            spec = importlib.util.spec_from_file_location("r623_frozen", path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                namespace = vars(module)
                # Prefer an explicit classifier that returns one of the frozen labels.
                for name, value in namespace.items():
                    if callable(value) and "famil" in name.lower():
                        probes = {
                            "A-TA-I-*301-WA-JA": "S1",
                            "JA-SA-SA-RA-ME": "S3",
                            "U-NA-KA-NA-SI": "S4",
                            "I-PI-NA-MA": "S5",
                            "SI-RU": "S6",
                        }
                        try:
                            answers = {token: value(token) for token in probes}
                        except Exception:
                            continue
                        if sum(answers[token] == expected for token, expected in probes.items()) >= 4:
                            diagnostics.update({"source": "r623 callable", "function_name": name})
                            return lambda token, fn=value: fn(token) if fn(token) in SLOTS else None, diagnostics

                for name, value in namespace.items():
                    if not isinstance(value, dict) or not set(SLOTS).issubset({str(key) for key in value}):
                        continue
                    matchers = {
                        slot: _value_matcher(value[slot], slot)
                        for slot in SLOTS
                    }
                    if sum(matcher is not None for matcher in matchers.values()) < 4:
                        continue
                    def from_mapping(token: str, matchers=matchers) -> str | None:
                        hits = [slot for slot, matcher in matchers.items() if matcher and matcher(token)]
                        return hits[0] if len(hits) == 1 else fallback_family(token)
                    diagnostics.update({"source": "r623 mapping", "mapping_name": name})
                    return from_mapping, diagnostics
        except Exception as exc:
            diagnostics["r623_import_error"] = repr(exc)
    return fallback_family, diagnostics


def group_by_document(occurrences: Sequence[Occurrence]) -> dict[str, list[Occurrence]]:
    grouped: dict[str, list[Occurrence]] = defaultdict(list)
    for occurrence in occurrences:
        grouped[occurrence.doc_id].append(occurrence)
    for rows in grouped.values():
        rows.sort(key=lambda row: row.word_index)
    return grouped


def formula_documents(
    grouped: dict[str, list[Occurrence]],
    classify: Callable[[str], str | None],
) -> list[dict[str, object]]:
    documents = []
    for doc_id, rows in grouped.items():
        labelled = [(row.word_index, classify(row.token), row.token) for row in rows]
        labelled = [(position, slot, token) for position, slot, token in labelled if slot in SLOTS]
        present = []
        first_positions: dict[str, int] = {}
        first_tokens: dict[str, str] = {}
        for position, slot, token in labelled:
            if slot not in first_positions:
                first_positions[slot] = position
                first_tokens[slot] = token
                present.append(slot)
        if len(present) < 2:
            continue
        ordered_by_text = sorted(present, key=lambda slot: first_positions[slot])
        inversions = sum(
            SLOT_INDEX[ordered_by_text[i]] > SLOT_INDEX[ordered_by_text[j]]
            for i in range(len(ordered_by_text))
            for j in range(i + 1, len(ordered_by_text))
        )
        documents.append({
            "doc_id": doc_id,
            "site": effective_site(rows[0]),
            "support": rows[0].support,
            "rows": rows,
            "present": tuple(slot for slot in SLOTS if slot in first_positions),
            "text_order": tuple(ordered_by_text),
            "positions": first_positions,
            "tokens": first_tokens,
            "inversions": inversions,
        })
    return documents


def pairwise_count(documents: Sequence[dict[str, object]]) -> tuple[int, int]:
    comparisons = 0
    inversions = 0
    for document in documents:
        order = list(document["text_order"])
        comparisons += len(order) * (len(order) - 1) // 2
        inversions += int(document["inversions"])
    return comparisons, inversions


def independent_parameters(documents: Sequence[dict[str, object]]) -> dict[str, float]:
    n = len(documents)
    return {slot: sum(slot in document["present"] for document in documents) / n for slot in SLOTS}


def pattern_has_internal_gap(pattern: Sequence[str]) -> bool:
    indexes = sorted(SLOT_INDEX[slot] for slot in pattern)
    return bool(indexes) and indexes != list(range(indexes[0], indexes[-1] + 1))


def simulate_conditioned_patterns(
    probabilities: dict[str, float],
    n_documents: int,
    simulations: int,
) -> dict[str, object]:
    rng = random.Random(SEED)
    observed_gap_tail: Counter[int] = Counter()
    distinct_counts: Counter[int] = Counter()
    for _ in range(simulations):
        patterns = []
        for _doc in range(n_documents):
            while True:
                pattern = tuple(slot for slot in SLOTS if rng.random() < probabilities[slot])
                if len(pattern) >= 2:
                    patterns.append(pattern)
                    break
        observed_gap_tail[sum(pattern_has_internal_gap(pattern) for pattern in patterns)] += 1
        distinct_counts[len(set(patterns))] += 1
    return {
        "simulations": simulations,
        "internal_gap_distribution": dict(sorted(observed_gap_tail.items())),
        "distinct_pattern_distribution": dict(sorted(distinct_counts.items())),
    }


def empirical_tail(distribution: dict[int, int] | dict[str, int], observed: int, side: str) -> float:
    parsed = {int(key): int(value) for key, value in distribution.items()}
    total = sum(parsed.values())
    if side == "greater":
        extreme = sum(value for key, value in parsed.items() if key >= observed)
    else:
        extreme = sum(value for key, value in parsed.items() if key <= observed)
    return (extreme + 1) / (total + 1)


def beta_predictive(successes: int, failures: int, value: bool, alpha: float = 0.5) -> float:
    denominator = successes + failures + 2 * alpha
    return (successes + alpha) / denominator if value else (failures + alpha) / denominator


def loo_log_score_independent(documents: Sequence[dict[str, object]]) -> float:
    score = 0.0
    for held_index, held in enumerate(documents):
        training = [document for index, document in enumerate(documents) if index != held_index]
        for slot in SLOTS:
            successes = sum(slot in document["present"] for document in training)
            failures = len(training) - successes
            score += math.log(beta_predictive(successes, failures, slot in held["present"]))
    return score


def loo_log_score_markov(documents: Sequence[dict[str, object]]) -> float:
    score = 0.0
    for held_index, held in enumerate(documents):
        training = [document for index, document in enumerate(documents) if index != held_index]
        # First slot marginal, later slots conditional on previous slot's presence.
        first = SLOTS[0]
        successes = sum(first in document["present"] for document in training)
        score += math.log(beta_predictive(successes, len(training) - successes, first in held["present"]))
        for previous, slot in zip(SLOTS, SLOTS[1:]):
            held_previous = previous in held["present"]
            relevant = [document for document in training if (previous in document["present"]) == held_previous]
            successes = sum(slot in document["present"] for document in relevant)
            failures = len(relevant) - successes
            score += math.log(beta_predictive(successes, failures, slot in held["present"]))
    return score


def intervals_for_document(
    document: dict[str, object],
    classify: Callable[[str], str | None],
) -> list[dict[str, object]]:
    rows: Sequence[Occurrence] = document["rows"]
    anchors = sorted(
        (row.word_index, SLOT_INDEX[slot], slot)
        for row in rows
        if (slot := classify(row.token)) in SLOTS
    )
    output = []
    for row in rows:
        if classify(row.token) in SLOTS:
            continue
        prior = [anchor for anchor in anchors if anchor[0] < row.word_index]
        following = [anchor for anchor in anchors if anchor[0] > row.word_index]
        left = prior[-1][2] if prior else "START"
        right = following[0][2] if following else "END"
        # The interval label preserves omitted-slot information without assuming
        # that the unknown token itself fills one entire canonical slot.
        output.append({
            "doc_id": document["doc_id"],
            "site": document["site"],
            "token": row.token,
            "interval": f"{left}>{right}",
            "word_index": row.word_index,
        })
    return output


def logchoose(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hypergeom(x: int, population: int, successes: int, draws: int) -> float:
    low = max(0, draws - (population - successes))
    high = min(draws, successes)
    if x < low or x > high:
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


def interval_candidates(interval_rows: Sequence[dict[str, object]]) -> list[dict[str, object]]:
    interval_totals = Counter(str(row["interval"]) for row in interval_rows)
    by_token: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in interval_rows:
        by_token[str(row["token"])].append(row)
    tests: dict[str, float] = {}
    candidates: dict[str, dict[str, object]] = {}
    total = len(interval_rows)
    for token, rows in by_token.items():
        if len({row["doc_id"] for row in rows}) < 2:
            continue
        counts = Counter(str(row["interval"]) for row in rows)
        interval, hits = counts.most_common(1)[0]
        a = hits
        b = len(rows) - hits
        c = interval_totals[interval] - hits
        d = total - a - b - c
        p = fisher_greater(a, b, c, d)
        tests[token] = p
        candidates[token] = {
            "token": token,
            "frequency_in_formula_docs": len(rows),
            "documents": sorted({str(row["doc_id"]) for row in rows}),
            "sites": sorted({str(row["site"]) for row in rows}),
            "dominant_interval": interval,
            "dominant_hits": hits,
            "purity": hits / len(rows),
            "fisher_p": p,
            "interval_counts": dict(sorted(counts.items())),
        }
    qvalues = bh_adjust(tests) if tests else {}
    for token, qvalue in qvalues.items():
        candidates[token]["bh_q"] = qvalue
        candidates[token]["function_candidate"] = (
            qvalue < 0.05
            and candidates[token]["purity"] >= 0.8
            and len(candidates[token]["documents"]) >= 3
            and len(candidates[token]["sites"]) >= 2
        )
    return sorted(candidates.values(), key=lambda row: (not row["function_candidate"], row["bh_q"], -row["frequency_in_formula_docs"], row["token"]))


def render(payload: dict[str, object]) -> str:
    lines = [
        "ROUND r626 — DELETION-AWARE OFFERING-FORMULA GRAMMAR",
        "=" * 78,
        "",
        "CALIBRATION",
        "-" * 78,
        f"Corpus: {payload['loader']['selected']} ({payload['loader']['documents']:,} documents)",
        f"Family-definition source: {payload['classifier']}",
        f"Documents with >=2 known families: {payload['formula_documents']}",
        f"Pairwise comparisons: {payload['pairwise_comparisons']}",
        f"Inversions: {payload['inversions']}",
        "",
        "SLOT PRESENCE",
        "-" * 78,
    ]
    for slot in SLOTS:
        row = payload["slot_presence"][slot]
        lines.append(
            f"{slot}: {row['present']}/{row['documents']} = {row['rate']:.3f} "
            f"(Wilson 95% {row['interval'][0]:.3f}–{row['interval'][1]:.3f})"
        )
    lines.extend([
        "",
        "DELETION MODEL",
        "-" * 78,
        f"Observed distinct presence patterns: {payload['observed_distinct_patterns']}",
        f"Documents with an internal slot gap: {payload['observed_internal_gap_documents']}/{payload['formula_documents']}",
        f"Independent-deletion bootstrap p(gaps >= observed): {payload['gap_tail_p']:.8g}",
        f"Independent-deletion bootstrap p(distinct <= observed): {payload['distinct_low_tail_p']:.8g}",
        f"LOO log score, independent slots: {payload['loo_log_score_independent']:.6f}",
        f"LOO log score, first-order presence dependency: {payload['loo_log_score_markov']:.6f}",
        "",
        "REPEATED UNKNOWN WORDS BY FORMULA INTERVAL",
        "-" * 78,
    ])
    candidates = payload["interval_candidates"]
    if not candidates:
        lines.append("No unknown token recurs in at least two formula documents.")
    else:
        for row in candidates[:40]:
            marker = "FUNCTION-CANDIDATE" if row["function_candidate"] else "screen"
            lines.append(
                f"{marker:18s} {row['token']:24s} n={row['frequency_in_formula_docs']:2d} "
                f"interval={row['dominant_interval']:9s} purity={row['purity']:.3f} "
                f"q={row['bh_q']:.6g} sites={','.join(row['sites'])}"
            )
    lines.extend([
        "",
        "VERDICT",
        "-" * 78,
        str(payload["verdict"]),
        "",
        "The global order remains a function-level ritual grammar.  Presence and",
        "deletion structure may identify formula subslots, but cannot by itself",
        "translate S1 as a verb, identify VSO order, or assign any English gloss.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulations", type=int, default=1_000_000)
    args = parser.parse_args()

    documents, loader = load_documents(require_calibration=True)
    occurrences = build_occurrences(documents)
    grouped = group_by_document(occurrences)
    classify, classifier_diagnostics = discover_family_classifier()
    formula_docs = formula_documents(grouped, classify)
    comparisons, inversions = pairwise_count(formula_docs)

    # These are frozen r623 replication anchors.  Failing them means that the
    # family definitions or corpus surface changed and the new round must stop.
    if len(formula_docs) != 16 or comparisons != 50 or inversions != 0:
        raise RuntimeError(
            "r623 formula calibration failed: "
            f"documents={len(formula_docs)}, comparisons={comparisons}, inversions={inversions}, "
            f"classifier={classifier_diagnostics}"
        )

    probabilities = independent_parameters(formula_docs)
    simulation = simulate_conditioned_patterns(probabilities, len(formula_docs), args.simulations)
    pattern_counts = Counter(tuple(document["present"]) for document in formula_docs)
    observed_gaps = sum(pattern_has_internal_gap(document["present"]) for document in formula_docs)
    observed_distinct = len(pattern_counts)

    interval_rows = [
        row
        for document in formula_docs
        for row in intervals_for_document(document, classify)
    ]
    candidates = interval_candidates(interval_rows)
    promoted = [row for row in candidates if row["function_candidate"]]
    slot_presence = {}
    for slot in SLOTS:
        present = sum(slot in document["present"] for document in formula_docs)
        slot_presence[slot] = {
            "present": present,
            "documents": len(formula_docs),
            "rate": present / len(formula_docs),
            "interval": beta_interval(present, len(formula_docs)),
        }

    markov_score = loo_log_score_markov(formula_docs)
    independent_score = loo_log_score_independent(formula_docs)
    payload: dict[str, object] = {
        "round": ROUND,
        "loader": loader,
        "classifier": classifier_diagnostics,
        "formula_documents": len(formula_docs),
        "pairwise_comparisons": comparisons,
        "inversions": inversions,
        "documents": [
            {
                key: value
                for key, value in document.items()
                if key != "rows"
            }
            for document in formula_docs
        ],
        "pattern_counts": {"+".join(pattern): count for pattern, count in sorted(pattern_counts.items())},
        "slot_presence": slot_presence,
        "observed_internal_gap_documents": observed_gaps,
        "observed_distinct_patterns": observed_distinct,
        "independent_presence_probabilities": probabilities,
        "bootstrap": simulation,
        "gap_tail_p": empirical_tail(simulation["internal_gap_distribution"], observed_gaps, "greater"),
        "distinct_low_tail_p": empirical_tail(simulation["distinct_pattern_distribution"], observed_distinct, "less"),
        "loo_log_score_independent": independent_score,
        "loo_log_score_markov": markov_score,
        "interval_rows": interval_rows,
        "interval_candidates": candidates,
        "promoted_function_candidates": promoted,
    }
    if promoted:
        payload["verdict"] = "ONE_OR_MORE_REPEATED_FORMULA_INTERVAL_FUNCTION_CANDIDATES"
    elif markov_score > independent_score + 2.0:
        payload["verdict"] = "DEPENDENT_SLOT_OMISSION_WITH_NO_NEW_LEXICAL_FUNCTION"
    else:
        payload["verdict"] = "ORDERED_OPTIONAL_SLOT_GRAMMAR_WITH_NO_NEW_LEXICAL_FUNCTION"

    write_json(REPORT, payload)
    text = render(payload)
    RESULT.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
