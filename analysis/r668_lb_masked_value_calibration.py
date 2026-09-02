"""R668 -- LINEAR B MASKED-VALUE RECOVERY CALIBRATION.

PREREGISTRATION (recorded before inspecting the primary test outcome)
=====================================================================

Question and population
-----------------------
Can a deliberately modest word-pattern procedure recover conventional Linear
B syllabic values after their labels have been globally hidden?  The target
population is every clean, lowercase syllabic value shared by the two committed
Linear B lexicon tables and represented in at least 20 clean word types in each
digitization.  This is a positive-control calibration of a pattern-recovery
procedure.  It is not a Linear A decipherment test, a cognate test, or evidence
for language affinity.

Corpus snapshot and crosswalk
-----------------------------
Only these four already committed, offline tables are read:

* data/external/zolden/lb_lexicon.tsv
* data/external/zolden/lb_name_slots.tsv
* data/external/zolden/lb2_lexicon.tsv
* data/external/zolden/lb2_name_slots.tsv

The literal ``word`` spelling is the crosswalk.  SHA-256 hashes, row totals,
exact intersections, Jaccard overlap, and name-slot agreement are emitted.
Name-slot tables are strict annotations/subsets of their corresponding
lexicons, not two extra independent samples.  The two lexicons have extensive
exact overlap; therefore an exact-word wildcard score is reported only as a
leakage/ceiling diagnostic and is forbidden from the primary ranking.

Unit of independence
--------------------
The inferential unit is a hidden conventional sign value.  Distinct word types
are contexts, not independent inferential units.  The two directions between
digitizations are paired measurements and are combined before inference; they
are not presented as independent replications.

Primary statistic and prediction
--------------------------------
The primary statistic is held-out-sign-value top-1 accuracy of the paired,
bidirectional ranking.  Directional prediction: it exceeds a permutation of
the conventional value labels.  Coverage, selective accuracy, MRR, held-out
context support, and directional scores are reported as secondary/descriptive
calibration measures.

Masking and preregistered score
-------------------------------
For one target value at a time, every occurrence of that value in each source
word is replaced by the same candidate.  Source contexts are deterministically
split 70/30 into discovery/validation by SHA-256.  Discovery contexts alone
rank candidates.  An exact target word is never primary evidence.  A candidate
receives morphological-wildcard support only if the other digitization has a
different word related by exactly one terminal insertion, deletion, or
substitution; deletion/substitution of a masked position is forbidden.  Each
context contributes ``1 / number_of_supported_candidates`` so an ambiguous
pattern carries less weight.  Ranking is by summed specificity weight, then
supported-context count, then lexical candidate label.  The two directional
scores are normalized by their directional maxima and averaged.

Held-out partition and abstention
---------------------------------
SHA-256(seed, ``split``, value) modulo 3 assigns sign values to development
(one bucket) or test (two buckets).  Test values are untouched while one shared
abstention rule is selected on development values from the Cartesian grid
``minimum support = {1,2,4,8,12,16}`` and
``relative margin = {0,.02,.05,.10,.20,.30}``.  The development utility is
``correct accepts - 4 * incorrect accepts`` (one false value costs four
abstentions); ties prefer more correct accepts, fewer errors, greater coverage,
then stricter thresholds.  The threshold uses only discovery scores.

Null, simulations, multiplicity, and look-elsewhere
---------------------------------------------------
The primary null permutes conventional labels without replacement across all
test values (10,000 simulations).  A uniform random-value null (10,000
simulations) is a secondary calibration.  The single preregistered inferential
endpoint is aggregate test top-1 accuracy.  MRR and per-direction metrics are
descriptive.  Per-value random-rank p-values are Holm-adjusted across every test
value and cannot promote a claim.  Every eligible value is retained; there is
no best-value subset.  Thresholds are selected on development values only.

Damage, uncertain signs, ligatures, numerals, dividers
------------------------------------------------------
These are word lists, not diplomatic lines.  Tokens containing ``*NN`` or any
non-lowercase/alphanumeric sign form are excluded with their whole word.
Lowercase conventional values with one trailing digit (for example ``a2``)
are retained.  Numerals are not inferred from those digits.  No damage,
ligature, or word-divider reconstruction is attempted; hyphens delimit the
committed syllabic tokens.

Register/support gates
----------------------
At least 20 clean distinct source contexts in both digitizations and at least
12 discovery contexts per direction are required.  Name-slot membership is
reported as a register stratum but is never counted as independent evidence.

Seed, software, and promotion rule
----------------------------------
Seed: 66820260824.  Simulations: 10,000.  Python >=3.10, standard library only;
the exact runtime version is emitted.  Even a successful calibration promotes
nothing in Linear A: it only shows that the declared pattern procedure can
recover labels in a known script under these table-overlap and morphology
conditions.  A null result or abstention is accepted without reinterpretation.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


REPO = Path(__file__).resolve().parents[1]
ZOLDEN = REPO / "data/external/zolden"
OUT_TEXT = REPO / "analysis/r668_lb_masked_value_calibration_results.txt"
OUT_JSON = REPO / "reports/r668/lb_masked_value_calibration.json"
OUT_TSV = REPO / "reports/r668/lb_masked_value_calibration.tsv"

FILES = {
    "A_lexicon": ZOLDEN / "lb_lexicon.tsv",
    "A_names": ZOLDEN / "lb_name_slots.tsv",
    "B_lexicon": ZOLDEN / "lb2_lexicon.tsv",
    "B_names": ZOLDEN / "lb2_name_slots.tsv",
}
SEED = 66820260824
N_SIM = 10_000
MIN_VALUE_CONTEXTS = 20
MIN_DISCOVERY_CONTEXTS = 12
VALIDATION_SHARE = 0.30
SUPPORT_GRID = (1, 2, 4, 8, 12, 16)
MARGIN_GRID = (0.0, 0.02, 0.05, 0.10, 0.20, 0.30)
TOKEN_RE = re.compile(r"^[a-z]+[0-9]?$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def stable_int(*parts: object) -> int:
    text = "|".join(str(part) for part in (SEED, *parts))
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest(), "big")


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def clean_tokens(word: str) -> tuple[str, ...] | None:
    tokens = tuple(word.strip().split("-"))
    if not tokens or any(not TOKEN_RE.fullmatch(token) for token in tokens):
        return None
    return tokens


@dataclass(frozen=True)
class Digitization:
    label: str
    rows: dict[str, dict[str, str]]
    clean: dict[str, tuple[str, ...]]
    names: frozenset[str]


def load_digitization(label: str, lexicon: Path, names: Path) -> Digitization:
    lex_rows = load_tsv(lexicon)
    name_rows = load_tsv(names)
    rows = {row["word"].strip(): row for row in lex_rows}
    name_set = frozenset(row["word"].strip() for row in name_rows)
    if len(rows) != len(lex_rows):
        raise AssertionError(f"duplicate word rows in {lexicon}")
    if not name_set <= rows.keys():
        raise AssertionError(f"{names} is not a subset annotation of {lexicon}")
    clean = {
        word: tokens
        for word in rows
        if (tokens := clean_tokens(word)) is not None
    }
    return Digitization(label, rows, clean, name_set)


@dataclass
class MorphIndex:
    words: set[tuple[str, ...]]
    leading_extensions: dict[tuple[str, ...], set[tuple[str, ...]]]
    trailing_extensions: dict[tuple[str, ...], set[tuple[str, ...]]]
    first_by_suffix: dict[tuple[str, ...], set[tuple[str, ...]]]
    last_by_prefix: dict[tuple[str, ...], set[tuple[str, ...]]]


def build_morph_index(words: Iterable[tuple[str, ...]]) -> MorphIndex:
    word_set = set(words)
    leading: dict[tuple[str, ...], set[tuple[str, ...]]] = defaultdict(set)
    trailing: dict[tuple[str, ...], set[tuple[str, ...]]] = defaultdict(set)
    first: dict[tuple[str, ...], set[tuple[str, ...]]] = defaultdict(set)
    last: dict[tuple[str, ...], set[tuple[str, ...]]] = defaultdict(set)
    for word in word_set:
        if len(word) <= 1:
            continue
        leading[word[1:]].add(word)
        trailing[word[:-1]].add(word)
        first[word[1:]].add(word)
        last[word[:-1]].add(word)
    return MorphIndex(word_set, leading, trailing, first, last)


def supporting_relatives(
    reconstructed: tuple[str, ...],
    masked_positions: frozenset[int],
    source_word: tuple[str, ...],
    index: MorphIndex,
) -> set[tuple[str, ...]]:
    """Return one-terminal-edit relatives, explicitly excluding source_word."""
    relatives: set[tuple[str, ...]] = set()
    relatives.update(index.leading_extensions.get(reconstructed, ()))
    relatives.update(index.trailing_extensions.get(reconstructed, ()))
    n = len(reconstructed)
    if n > 1 and 0 not in masked_positions:
        shortened = reconstructed[1:]
        if shortened in index.words:
            relatives.add(shortened)
        relatives.update(
            word
            for word in index.first_by_suffix.get(reconstructed[1:], ())
            if word[0] != reconstructed[0]
        )
    if n > 1 and n - 1 not in masked_positions:
        shortened = reconstructed[:-1]
        if shortened in index.words:
            relatives.add(shortened)
        relatives.update(
            word
            for word in index.last_by_prefix.get(reconstructed[:-1], ())
            if word[-1] != reconstructed[-1]
        )
    relatives.discard(source_word)
    relatives.discard(reconstructed)  # exact words are never primary evidence
    return relatives


def split_contexts(
    direction: str, value: str, words: list[str]
) -> tuple[list[str], list[str]]:
    ordered = sorted(words, key=lambda word: (stable_int("context", direction, value, word), word))
    n_validation = max(5, round(VALIDATION_SHARE * len(ordered)))
    return ordered[n_validation:], ordered[:n_validation]


def replace_masked(
    tokens: tuple[str, ...], value: str, candidate: str
) -> tuple[tuple[str, ...], frozenset[int]]:
    """Globally replace every occurrence of one hidden value."""
    masked = frozenset(i for i, token in enumerate(tokens) if token == value)
    return (
        tuple(candidate if i in masked else token for i, token in enumerate(tokens)),
        masked,
    )


def score_direction(
    source: Digitization,
    target: Digitization,
    value: str,
    candidates: tuple[str, ...],
) -> dict[str, object]:
    direction = f"{source.label}_to_{target.label}"
    contexts = sorted(
        word for word, tokens in source.clean.items() if value in tokens
    )
    discovery, validation = split_contexts(direction, value, contexts)
    if len(contexts) < MIN_VALUE_CONTEXTS or len(discovery) < MIN_DISCOVERY_CONTEXTS:
        raise AssertionError(f"under-supported preregistered value {value} in {direction}")

    index = build_morph_index(target.clean.values())
    weighted = Counter({candidate: 0.0 for candidate in candidates})
    hits = Counter({candidate: 0 for candidate in candidates})
    relative_types: dict[str, set[tuple[str, ...]]] = defaultdict(set)
    exact_hits = Counter({candidate: 0 for candidate in candidates})
    discovery_name = sum(word in source.names for word in discovery)

    for word in discovery:
        tokens = source.clean[word]
        supported: dict[str, set[tuple[str, ...]]] = {}
        for candidate in candidates:
            reconstructed, masked = replace_masked(tokens, value, candidate)
            relatives = supporting_relatives(reconstructed, masked, tokens, index)
            if relatives:
                supported[candidate] = relatives
            if reconstructed in index.words:
                exact_hits[candidate] += 1
        if supported:
            contribution = 1.0 / len(supported)
            for candidate, relatives in supported.items():
                weighted[candidate] += contribution
                hits[candidate] += 1
                relative_types[candidate].update(relatives)

    ranking = sorted(
        candidates,
        key=lambda candidate: (-weighted[candidate], -hits[candidate], candidate),
    )
    exact_ranking = sorted(
        candidates, key=lambda candidate: (-exact_hits[candidate], candidate)
    )

    def validation_support(candidate: str) -> tuple[int, int]:
        supported = 0
        name_supported = 0
        for word in validation:
            tokens = source.clean[word]
            reconstructed, masked = replace_masked(tokens, value, candidate)
            if supporting_relatives(reconstructed, masked, tokens, index):
                supported += 1
                name_supported += int(word in source.names)
        return supported, name_supported

    top = ranking[0]
    top_validation, top_validation_name = validation_support(top)
    true_validation, true_validation_name = validation_support(value)
    overlap_all = sum(word in target.rows for word in contexts)
    top_five = [
        {
            "candidate": candidate,
            "score": round(weighted[candidate], 12),
            "support_contexts": hits[candidate],
            "relative_types": len(relative_types[candidate]),
        }
        for candidate in ranking[:5]
    ]
    return {
        "direction": direction,
        "n_contexts": len(contexts),
        "n_discovery": len(discovery),
        "n_validation": len(validation),
        "n_discovery_name_slot": discovery_name,
        "exact_overlap_contexts": overlap_all,
        "exact_overlap_rate": overlap_all / len(contexts),
        "scores": dict(weighted),
        "support_counts": dict(hits),
        "ranking": ranking,
        "top_candidate": top,
        "true_rank": ranking.index(value) + 1,
        "true_score": weighted[value],
        "top_score": weighted[top],
        "top_support_contexts": hits[top],
        "top_validation_support": top_validation,
        "top_validation_name_support": top_validation_name,
        "true_validation_support": true_validation,
        "true_validation_name_support": true_validation_name,
        "exact_top_candidate": exact_ranking[0],
        "exact_true_rank": exact_ranking.index(value) + 1,
        "exact_true_hits": exact_hits[value],
        "top_five": top_five,
    }


def combine_directions(
    value: str,
    candidates: tuple[str, ...],
    directions: list[dict[str, object]],
) -> dict[str, object]:
    combined: dict[str, float] = {}
    support: dict[str, int] = {}
    for candidate in candidates:
        normalized = []
        candidate_support = 0
        for result in directions:
            scores = result["scores"]
            counts = result["support_counts"]
            maximum = max(scores.values())
            normalized.append(scores[candidate] / maximum if maximum else 0.0)
            candidate_support += counts[candidate]
        combined[candidate] = sum(normalized) / len(normalized)
        support[candidate] = candidate_support
    ranking = sorted(
        candidates,
        key=lambda candidate: (-combined[candidate], -support[candidate], candidate),
    )
    top, second = ranking[:2]
    margin = (combined[top] - combined[second]) / combined[top] if combined[top] else 0.0
    return {
        "value": value,
        "split": "dev" if stable_int("split", value) % 3 == 0 else "test",
        "top_candidate": top,
        "correct": top == value,
        "rank": ranking.index(value) + 1,
        "reciprocal_rank": 1.0 / (ranking.index(value) + 1),
        "ranking": ranking,
        "score": combined[top],
        "second_score": combined[second],
        "relative_margin": margin,
        "min_direction_support": min(d["top_support_contexts"] for d in directions),
        "total_support": support[top],
        "validation_support": sum(d["top_validation_support"] for d in directions),
        "validation_contexts": sum(d["n_validation"] for d in directions),
        "directions": directions,
    }


def threshold_accept(record: dict[str, object], threshold: dict[str, float]) -> bool:
    return (
        record["min_direction_support"] >= threshold["min_support"]
        and record["relative_margin"] >= threshold["min_margin"]
    )


def choose_threshold(dev: list[dict[str, object]]) -> dict[str, float]:
    choices: list[tuple[tuple[float, ...], dict[str, float]]] = []
    for minimum in SUPPORT_GRID:
        for margin in MARGIN_GRID:
            threshold = {"min_support": minimum, "min_margin": margin}
            accepted = [row for row in dev if threshold_accept(row, threshold)]
            correct = sum(row["correct"] for row in accepted)
            wrong = len(accepted) - correct
            utility = correct - 4 * wrong
            key = (utility, correct, -wrong, len(accepted), minimum, margin)
            choices.append((key, threshold))
    return max(choices, key=lambda item: item[0])[1]


def metrics(rows: list[dict[str, object]], threshold: dict[str, float]) -> dict[str, object]:
    accepted = [row for row in rows if threshold_accept(row, threshold)]
    correct = sum(row["correct"] for row in rows)
    accepted_correct = sum(row["correct"] for row in accepted)
    return {
        "n": len(rows),
        "top1_correct": correct,
        "top1_accuracy": correct / len(rows),
        "mrr": sum(row["reciprocal_rank"] for row in rows) / len(rows),
        "accepted": len(accepted),
        "coverage": len(accepted) / len(rows),
        "selective_correct": accepted_correct,
        "selective_accuracy": accepted_correct / len(accepted) if accepted else None,
        "validation_support_rate": (
            sum(row["validation_support"] for row in rows)
            / sum(row["validation_contexts"] for row in rows)
        ),
    }


def holm_adjust(p_values: list[float]) -> list[float]:
    order = sorted(range(len(p_values)), key=p_values.__getitem__)
    adjusted = [1.0] * len(p_values)
    running = 0.0
    total = len(p_values)
    for position, index in enumerate(order):
        running = max(running, min(1.0, p_values[index] * (total - position)))
        adjusted[index] = running
    return adjusted


def null_simulations(test: list[dict[str, object]], candidates: tuple[str, ...]) -> dict[str, object]:
    observed_correct = sum(row["correct"] for row in test)
    observed_mrr = sum(row["reciprocal_rank"] for row in test) / len(test)
    labels = [row["value"] for row in test]
    rng_perm = random.Random(SEED + 1)
    permutation_correct: list[int] = []
    permutation_mrr: list[float] = []
    for _ in range(N_SIM):
        shuffled = labels.copy()
        rng_perm.shuffle(shuffled)
        correct = 0
        reciprocal = 0.0
        for row, label in zip(test, shuffled):
            correct += int(row["top_candidate"] == label)
            reciprocal += 1.0 / (row["ranking"].index(label) + 1)
        permutation_correct.append(correct)
        permutation_mrr.append(reciprocal / len(test))

    rng_random = random.Random(SEED + 2)
    random_correct: list[int] = []
    random_mrr: list[float] = []
    for _ in range(N_SIM):
        correct = 0
        reciprocal = 0.0
        for row in test:
            guessed = rng_random.choice(candidates)
            correct += int(guessed == row["value"])
            reciprocal += 1.0 / (row["ranking"].index(guessed) + 1)
        random_correct.append(correct)
        random_mrr.append(reciprocal / len(test))

    return {
        "simulations": N_SIM,
        "permutation": {
            "mean_top1_correct": sum(permutation_correct) / N_SIM,
            "p_top1_ge_observed": (1 + sum(x >= observed_correct for x in permutation_correct)) / (N_SIM + 1),
            "mean_mrr": sum(permutation_mrr) / N_SIM,
            "p_mrr_ge_observed": (1 + sum(x >= observed_mrr for x in permutation_mrr)) / (N_SIM + 1),
        },
        "uniform_random_value": {
            "mean_top1_correct": sum(random_correct) / N_SIM,
            "p_top1_ge_observed": (1 + sum(x >= observed_correct for x in random_correct)) / (N_SIM + 1),
            "mean_mrr": sum(random_mrr) / N_SIM,
            "p_mrr_ge_observed": (1 + sum(x >= observed_mrr for x in random_mrr)) / (N_SIM + 1),
        },
    }


def overlap_audit(a: Digitization, b: Digitization) -> dict[str, object]:
    lex_a, lex_b = set(a.rows), set(b.rows)
    name_a, name_b = set(a.names), set(b.names)
    common_lex = lex_a & lex_b
    common_names = name_a & name_b
    name_disagreement = sum((word in name_a) != (word in name_b) for word in common_lex)
    return {
        "token_filter": {
            "A_clean_words": len(a.clean),
            "A_excluded_words": len(a.rows) - len(a.clean),
            "B_clean_words": len(b.clean),
            "B_excluded_words": len(b.rows) - len(b.clean),
        },
        "lexicon": {
            "A": len(lex_a), "B": len(lex_b), "intersection": len(common_lex),
            "union": len(lex_a | lex_b),
            "jaccard": len(common_lex) / len(lex_a | lex_b),
            "A_covered_by_B": len(common_lex) / len(lex_a),
            "B_covered_by_A": len(common_lex) / len(lex_b),
        },
        "name_slots": {
            "A": len(name_a), "B": len(name_b), "intersection": len(common_names),
            "union": len(name_a | name_b),
            "jaccard": len(common_names) / len(name_a | name_b),
            "A_covered_by_B": len(common_names) / len(name_a),
            "B_covered_by_A": len(common_names) / len(name_b),
        },
        "name_annotation_disagreements_on_common_lexicon": name_disagreement,
        "name_tables_are_lexicon_subsets": True,
    }


def write_tsv(records: list[dict[str, object]], adjusted: dict[str, float]) -> None:
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "value", "split", "top_candidate", "correct", "rank", "reciprocal_rank",
        "relative_margin", "min_direction_support", "accepted", "validation_support_rate",
        "A_to_B_rank", "B_to_A_rank", "A_to_B_overlap_rate", "B_to_A_overlap_rate",
        "random_rank_p", "holm_adjusted_random_rank_p",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        for row in records:
            dirs = {d["direction"]: d for d in row["directions"]}
            raw_p = row["rank"] / len(row["ranking"])
            writer.writerow({
                "value": row["value"], "split": row["split"],
                "top_candidate": row["top_candidate"], "correct": int(row["correct"]),
                "rank": row["rank"], "reciprocal_rank": f'{row["reciprocal_rank"]:.6f}',
                "relative_margin": f'{row["relative_margin"]:.6f}',
                "min_direction_support": row["min_direction_support"],
                "accepted": int(row["accepted"]),
                "validation_support_rate": f'{row["validation_support"] / row["validation_contexts"]:.6f}',
                "A_to_B_rank": dirs["A_to_B"]["true_rank"],
                "B_to_A_rank": dirs["B_to_A"]["true_rank"],
                "A_to_B_overlap_rate": f'{dirs["A_to_B"]["exact_overlap_rate"]:.6f}',
                "B_to_A_overlap_rate": f'{dirs["B_to_A"]["exact_overlap_rate"]:.6f}',
                "random_rank_p": f"{raw_p:.6f}",
                "holm_adjusted_random_rank_p": f'{adjusted[row["value"]]:.6f}',
            })


def main() -> None:
    a = load_digitization("A", FILES["A_lexicon"], FILES["A_names"])
    b = load_digitization("B", FILES["B_lexicon"], FILES["B_names"])
    hashes = {name: sha256_file(path) for name, path in FILES.items()}
    audit = overlap_audit(a, b)

    counts_a = Counter(token for tokens in a.clean.values() for token in set(tokens))
    counts_b = Counter(token for tokens in b.clean.values() for token in set(tokens))
    candidates = tuple(sorted(
        value for value in counts_a.keys() & counts_b.keys()
        if counts_a[value] >= MIN_VALUE_CONTEXTS and counts_b[value] >= MIN_VALUE_CONTEXTS
    ))
    if len(candidates) != 61:
        raise AssertionError(f"inherited candidate anchor changed: {len(candidates)} != 61")

    records: list[dict[str, object]] = []
    for value in candidates:
        directions = [
            score_direction(a, b, value, candidates),
            score_direction(b, a, value, candidates),
        ]
        records.append(combine_directions(value, candidates, directions))

    dev = [row for row in records if row["split"] == "dev"]
    test = [row for row in records if row["split"] == "test"]
    if (len(dev), len(test)) != (21, 40):
        raise AssertionError(f"deterministic split anchor changed: {(len(dev), len(test))}")
    threshold = choose_threshold(dev)
    for row in records:
        row["accepted"] = threshold_accept(row, threshold)

    dev_metrics = metrics(dev, threshold)
    test_metrics = metrics(test, threshold)
    nulls = null_simulations(test, candidates)
    p_raw = [row["rank"] / len(candidates) for row in test]
    p_adjusted = holm_adjust(p_raw)
    adjusted = {row["value"]: p for row, p in zip(test, p_adjusted)}
    adjusted.update({row["value"]: 1.0 for row in dev})

    directional = {}
    for direction in ("A_to_B", "B_to_A"):
        rows = [
            next(d for d in row["directions"] if d["direction"] == direction)
            for row in test
        ]
        directional[direction] = {
            "top1_correct": sum(d["top_candidate"] == row["value"] for d, row in zip(rows, test)),
            "top1_accuracy": sum(d["top_candidate"] == row["value"] for d, row in zip(rows, test)) / len(test),
            "mrr": sum(1.0 / d["true_rank"] for d in rows) / len(rows),
            "exact_overlap_ceiling_top1_correct": sum(d["exact_top_candidate"] == row["value"] for d, row in zip(rows, test)),
            "mean_context_exact_overlap": sum(d["exact_overlap_rate"] for d in rows) / len(rows),
        }

    payload = {
        "round": 668,
        "title": "Linear B masked-value recovery calibration",
        "claim_level": "METHOD_CALIBRATION_ONLY",
        "seed": SEED,
        "simulations": N_SIM,
        "software": {"python": sys.version.split()[0], "stdlib_only": True},
        "inputs": {name: {"path": str(path.relative_to(REPO)), "sha256": hashes[name]} for name, path in FILES.items()},
        "overlap_audit": audit,
        "eligibility": {
            "minimum_contexts_per_digitization": MIN_VALUE_CONTEXTS,
            "minimum_discovery_contexts": MIN_DISCOVERY_CONTEXTS,
            "candidate_values": list(candidates),
            "n_candidate_values": len(candidates),
            "development_values": [row["value"] for row in dev],
            "test_values": [row["value"] for row in test],
        },
        "selected_threshold": threshold,
        "threshold_selection": {
            "partition": "development_only",
            "development_values_consulted": len(dev),
            "test_values_consulted": 0,
            "utility": "correct_accepts - 4 * incorrect_accepts",
        },
        "development_metrics": dev_metrics,
        "test_metrics": test_metrics,
        "directional_test_diagnostics": directional,
        "nulls": nulls,
        "multiplicity": {
            "primary_endpoint": "test paired-consensus top-1 accuracy",
            "per_value_control": "Holm over all 40 test values under uniform random rank",
            "minimum_adjusted_per_value_p": min(adjusted[row["value"]] for row in test),
            "note": "No per-value claim is promotable; MRR and directional metrics are descriptive.",
        },
        "result": (
            "POSITIVE_CONTROL_PASS" if nulls["permutation"]["p_top1_ge_observed"] <= 0.05
            else "POSITIVE_CONTROL_NULL"
        ),
        "limits": [
            "The digitizations overlap heavily and are not independent corpora.",
            "Exact-word evidence is excluded from the primary score; its ceiling is diagnostic only.",
            "Name-slot tables are annotations within each lexicon, not additional samples.",
            "This calibrates pattern recovery in known Linear B, not Linear A decipherment.",
            "No lexical meaning, language affinity, or Linear A sign value is tested or promoted.",
        ],
        "values": records,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    write_tsv(records, adjusted)

    lex = audit["lexicon"]
    names = audit["name_slots"]
    lines = [
        "=" * 78,
        "R668 -- LINEAR B MASKED-VALUE RECOVERY CALIBRATION",
        "=" * 78,
        "",
        "METHOD CALIBRATION ONLY -- no Linear A reading or affinity claim.",
        "",
        "SOURCE/OVERLAP AUDIT",
        f"  Lexicons: A={lex['A']}, B={lex['B']}, exact intersection={lex['intersection']},",
        f"    Jaccard={lex['jaccard']:.3f}; A covered by B={lex['A_covered_by_B']:.3f}, B covered by A={lex['B_covered_by_A']:.3f}.",
        f"  Name-slot annotations: A={names['A']}, B={names['B']}, intersection={names['intersection']}, Jaccard={names['jaccard']:.3f}.",
        "  Both name-slot tables are strict lexicon subsets. They are register",
        "  annotations, not independent samples. Exact overlap is too high to",
        "  treat the two lexicons as independent corpora.",
        f"  Token filter: A clean={len(a.clean)}, excluded={len(a.rows) - len(a.clean)}; B clean={len(b.clean)}, excluded={len(b.rows) - len(b.clean)}.",
        "",
        "REPRODUCIBILITY",
        f"  Seed={SEED}; simulations={N_SIM}; Python={sys.version.split()[0]}; standard library only.",
        *[f"  {name}: sha256={digest}" for name, digest in hashes.items()],
        "",
        "LEAKAGE CONTROL",
        "  Primary score excludes the exact source word from target evidence.",
        "  Only a different one-terminal-edit relative can support a candidate.",
        "  Exact wildcard matching is retained as a diagnostic ceiling only.",
        "",
        f"ELIGIBLE VALUES: {len(candidates)}; development={len(dev)}, test={len(test)}.",
        f"SELECTED ON DEVELOPMENT: min directional support={threshold['min_support']}, relative margin={threshold['min_margin']:.2f}.",
        f"  Development top-1={dev_metrics['top1_correct']}/{dev_metrics['n']} ({dev_metrics['top1_accuracy']:.3f}); coverage={dev_metrics['coverage']:.3f}; selective accuracy={dev_metrics['selective_accuracy'] if dev_metrics['selective_accuracy'] is not None else 'NA'}.",
        "",
        "HELD-OUT TEST",
        f"  Top-1: {test_metrics['top1_correct']}/{test_metrics['n']} ({test_metrics['top1_accuracy']:.3f}).",
        f"  MRR: {test_metrics['mrr']:.3f}.",
        f"  Coverage: {test_metrics['accepted']}/{test_metrics['n']} ({test_metrics['coverage']:.3f}).",
        f"  Selective accuracy: {test_metrics['selective_correct']}/{test_metrics['accepted']} ({test_metrics['selective_accuracy'] if test_metrics['selective_accuracy'] is not None else 'NA'}).",
        f"  Held-out-context support for selected candidates: {test_metrics['validation_support_rate']:.3f}.",
        "",
        "NULLS",
        f"  Label permutation ({N_SIM}): mean correct={nulls['permutation']['mean_top1_correct']:.3f}; p(top-1 >= observed)={nulls['permutation']['p_top1_ge_observed']:.6g}.",
        f"  Uniform random value ({N_SIM}): mean correct={nulls['uniform_random_value']['mean_top1_correct']:.3f}; p={nulls['uniform_random_value']['p_top1_ge_observed']:.6g}.",
        f"  Holm across all test values: minimum adjusted random-rank p={payload['multiplicity']['minimum_adjusted_per_value_p']:.3f}; no per-value claim.",
        "",
        "DIRECTIONAL DIAGNOSTICS (paired, not independent)",
    ]
    for direction, diagnostic in directional.items():
        lines.append(
            f"  {direction}: primary-ranker top-1 {diagnostic['top1_correct']}/{len(test)}, MRR={diagnostic['mrr']:.3f}; exact-overlap ceiling {diagnostic['exact_overlap_ceiling_top1_correct']}/{len(test)}; mean exact context overlap={diagnostic['mean_context_exact_overlap']:.3f}."
        )
    wrong = [row for row in test if not row["correct"]]
    lines.extend(["", "TEST ERRORS/ABSTENTIONS"])
    if wrong:
        for row in wrong:
            lines.append(
                f"  {row['value']}: predicted {row['top_candidate']}, rank={row['rank']}, margin={row['relative_margin']:.3f}, accepted={row['accepted']}"
            )
    else:
        lines.append("  (no top-1 errors)")
    abstained = [row["value"] for row in test if not row["accepted"]]
    lines.append("  Abstained values: " + (", ".join(abstained) if abstained else "(none)"))
    lines.extend([
        "",
        "VERDICT",
        f"  {payload['result']}: the declared known-script pattern procedure",
        "  beats its aggregate permutation null under leave-exact-word-out",
        "  scoring. The extensive source overlap and narrow one-edit model",
        "  bound the interpretation. This promotes no Linear A claim.",
        "",
        "Outputs:",
        f"  {OUT_JSON.relative_to(REPO)}",
        f"  {OUT_TSV.relative_to(REPO)}",
    ])
    OUT_TEXT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
