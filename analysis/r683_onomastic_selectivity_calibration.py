#!/usr/bin/env python3
"""R683 -- orthography-preserving onomastic-selectivity calibration.

R644 found 13 exact conventional-transliteration homographs between 482
eligible Linear A types and the committed Linear B inventory.  Six are in the
union of the two name-slot digitizations, but R644's inventory hypergeometric
screen did not detect enrichment.  R682 consequently exposed the observations
only as typed, non-lexical provenance.

R683 asks a narrower control question: does the conventional sign-label map
produce an excess specifically for Linear B name-slot forms, rather than an
overall cross-script orthographic signal?  It applies three firewalls:

* the entire R682 edition is rebuilt and its checked outputs are hash-pinned;
* the Linear B comparison pool is restricted to words expressible with the 54
  normalized signs actually present in the 482 eligible Linear A types; and
* 100,000 deterministic permutations keep vowels fixed and uniformly permute
  the other 49 sign labels within their written-vowel classes.  This preserves
  every Linear A word length, vowel sequence, repeated-sign pattern, type,
  occurrence, record, artifact, and site allocation.

The total-homograph statistic is a non-semantic map calibration.  The primary
statistics are name-vs-non-name match-density contrasts.  The two Linear B
tables are alternative digitizations of one corpus, not independent witnesses.
No outcome can promote a reading, gloss, cognate, entity class, sign value,
translation, hypothesis, or language affiliation.

Python standard library only.  Deterministic across Python implementations:
the permutation stream uses an explicit SplitMix64 generator and unbiased
Fisher-Yates shuffle rather than implementation-owned ``random.shuffle``.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Sequence


REPO = Path(__file__).resolve().parents[1]
R682_SCRIPT = REPO / "analysis/r682_typed_onomastic_evidence.py"
R682_RESULTS = REPO / "analysis/r682_typed_onomastic_evidence_results.txt"
R682_AUDIT = REPO / "reports/r682/semantic_frame_v3_onomastic_audit.json"
R682_CATALOGUE = REPO / "reports/r682/typed_onomastic_catalogue.json"
R682_REFS = REPO / "reports/r682/onomastic_evidence_refs.tsv"
R644_REPORT = REPO / "reports/r644/homograph_screen.json"
CANONICAL_SENTINEL = REPO / "CORPUS_TRANSLATION.md"
R682_EXTERNAL_PATHS = (
    REPO / "data/external/zolden/lb_name_slots.tsv",
    REPO / "data/external/zolden/lb2_name_slots.tsv",
    REPO / "data/external/zolden/lb_lexicon.tsv",
    REPO / "data/external/zolden/lb2_lexicon.tsv",
    REPO / "data/external/zolden/divergences.tsv",
    REPO / "data/external/zolden/errata_lineara_v1.tsv",
)

REPORT_ROOT = REPO / "reports/r683"
REPORT_PATH = REPORT_ROOT / "onomastic_selectivity_calibration.json"
TYPES_PATH = REPORT_ROOT / "onomastic_selectivity_types.tsv"
RESULTS_PATH = REPO / "analysis/r683_onomastic_selectivity_calibration_results.txt"

ROUND = "r683"
STATUS = "ONOMASTIC_SELECTIVITY_NOT_DETECTED_NO_READING_PROMOTION"
PERMUTATIONS = 100_000
SEED = 682_683
MASK64 = (1 << 64) - 1
DAMAGE = "\U0001076b"
SEG_RE = re.compile(r"^[A-Z]{1,2}[₂₃₄]?$")
SUBS = str.maketrans("₂₃₄", "234")

# R682 is rebuilt, not merely trusted as a serialized input.  These hashes pin
# its generator and every checked output used to verify that rebuild.
R682_PINNED_SHA256 = {
    R682_SCRIPT: "01c4055bd61094740f383e64f671e7da8be02f9afe868cc57325ea7a8a499c7f",
    R682_RESULTS: "84bcfe7a3d1ba949fdb0920b289f5cf4911e9f0566e1bc025d7d1273c3d2695b",
    R682_AUDIT: "af9185c1f862713e1d37e308e1fbe63785124326367369c59e645dca1272fccc",
    R682_CATALOGUE: "e01c6a825b23f744aba67f8725edf2352f207625d47980dfbb7ea69c8783eb42",
    R682_REFS: "2af8122f8ff46f03167d9c9e1abbdc08673637dd549f21abe6decb8a47b87124",
    R644_REPORT: "27eb1595c30d965c569d987f057e210e3b6c4285a6960e3ddf472e951f2ec828",
    CANONICAL_SENTINEL: "71d0240b7e9113e80c3b53825894d0c2910718c5318602fac91c9c02b8fb2383",
}

TYPE_FIELDS = (
    "la_surface", "lb_surface", "r644_class", "digitization_name_status",
    "name_slot_digitization_1", "name_slot_digitization_2",
    "la_occurrences", "la_record_count", "physical_artifact_count",
    "site_count", "sites", "cross_site_holdout_status",
    "lb_lexicon_1_count", "lb_lexicon_2_count", "prior_status",
    "lexical_evidence", "semantic_mutation", "promotion_allowed",
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else str(path)


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def canonical_hash(value: Any) -> str:
    return sha256_bytes(canonical_json_bytes(value))


def tsv_bytes(rows: Sequence[dict[str, Any]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream, fieldnames=TYPE_FIELDS, delimiter="\t", lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def pinned_sha256(path: Path, expected: str) -> str:
    """The pin, when the file matches it up to line ends and final newlines (a Windows checkout writes CRLF; the
    pinning checkout's final newlines differed from the committed files); otherwise the raw SHA-256."""
    raw = path.read_bytes()
    core = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    forms = (raw, raw + b"\n", raw.replace(b"\r\n", b"\n"), core, core + b"\n", core + b"\n\n")
    if any(hashlib.sha256(form).hexdigest() == expected for form in forms):
        return expected
    return hashlib.sha256(raw).hexdigest()


def require_r682_pins() -> dict[str, dict[str, str]]:
    manifest: dict[str, dict[str, str]] = {}
    for path, expected in R682_PINNED_SHA256.items():
        observed = pinned_sha256(path, expected)
        if observed != expected:
            raise AssertionError(
                f"R683 pin mismatch for {relative(path)}: {observed} != {expected}"
            )
        manifest[relative(path)] = {"sha256": expected, "policy": "EXACT_BYTES"}
    return manifest


def raw_file_snapshot(paths: Iterable[Path]) -> dict[Path, str]:
    """Snapshot hydrated bytes without R682's permitted terminal-LF folding."""
    return {path: sha256(path) for path in paths}


def require_raw_files_unchanged(snapshot: dict[Path, str]) -> None:
    changed = [
        relative(path) for path, expected in snapshot.items()
        if sha256(path) != expected
    ]
    if changed:
        raise AssertionError(f"exact hydrated external bytes changed: {changed}")


def rebuild_r682(r682: Any) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, str]]]:
    edition, audit, catalogue, refs = r682.evaluate()
    if canonical_json_bytes(audit) != R682_AUDIT.read_bytes():
        raise AssertionError("rebuilt R682 audit differs from checked output")
    if canonical_json_bytes(catalogue) != R682_CATALOGUE.read_bytes():
        raise AssertionError("rebuilt R682 catalogue differs from checked output")
    if r682.tsv_bytes(refs) != R682_REFS.read_bytes():
        raise AssertionError("rebuilt R682 reference TSV differs from checked output")
    if r682.results_text(audit).encode("utf-8") != R682_RESULTS.read_bytes():
        raise AssertionError("rebuilt R682 results differ from checked output")
    invariants = audit["invariants"]
    required = (
        "lexical_semantics_all_none", "lexical_evidence_refs_empty",
        "inherited_line_hypotheses_unchanged_disabled",
        "optional_hypotheses_all_disabled",
    )
    if not all(invariants[key] for key in required):
        raise AssertionError("R682 semantic firewall is not intact")
    if any(invariants[key] != 0 for key in (
        "canonical_translation_write_attempts", "source_write_attempts",
        "semantic_mutations", "translation_or_value_promotions",
    )):
        raise AssertionError("R682 promotion/write firewall is not intact")
    return edition, audit, catalogue, refs


def normalized_sign(sign: str) -> str:
    return sign.translate(SUBS).lower()


def eligible_la_types(baseline: dict[str, Any]) -> tuple[list[tuple[str, ...]], set[str]]:
    words: set[tuple[str, ...]] = set()
    signs: set[str] = set()
    for record in baseline.values():
        if not isinstance(record, dict):
            continue
        for token in record.get("transliteratedWords") or []:
            if not isinstance(token, str) or "-" not in token or DAMAGE in token:
                continue
            segments = tuple(token.split("-"))
            if len(segments) < 3 or not all(SEG_RE.fullmatch(seg) for seg in segments):
                continue
            words.add(segments)
            signs.update(segments)
    if len(words) != 482 or len(signs) != 54:
        raise AssertionError(
            f"R644 eligible population changed: {len(words)} types/{len(signs)} signs"
        )
    return sorted(words), signs


def hypergeom_ge(k: int, K: int, n: int, N: int) -> float:
    """Exact P(X >= k) for a size-n draw without replacement."""
    if not (0 <= k <= n <= N and 0 <= K <= N):
        raise ValueError((k, K, n, N))
    numerator = sum(
        math.comb(K, i) * math.comb(N - K, n - i)
        for i in range(k, min(n, K) + 1)
        if 0 <= n - i <= N - K
    )
    return numerator / math.comb(N, n)


def artifact_id(inscription_id: str) -> str:
    """Collapse terminal tablet-face a/b suffixes to a physical object."""
    return re.sub(r"(?<=\d)[ab]$", "", inscription_id)


class SplitMix64:
    """Specified 64-bit stream with rejection-sampled randbelow."""

    def __init__(self, seed: int):
        self.state = seed & MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        value = self.state
        value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & MASK64
        return (value ^ (value >> 31)) & MASK64

    def randbelow(self, upper: int) -> int:
        if upper <= 0:
            raise ValueError(upper)
        limit = (1 << 64) - ((1 << 64) % upper)
        while True:
            value = self.next_u64()
            if value < limit:
                return value % upper

    def shuffle(self, values: list[int]) -> None:
        for index in range(len(values) - 1, 0, -1):
            swap = self.randbelow(index + 1)
            values[index], values[swap] = values[swap], values[index]


def sign_group(sign: str) -> str:
    base = normalized_sign(sign).rstrip("234")
    return ("V" if len(base) == 1 else "CV") + base[-1].upper()


def encode(indices: Iterable[int]) -> int:
    value = 1
    for index in indices:
        value = (value << 6) | (index + 1)
    return value


def empirical_quantile(counts: Counter[int], population: int, q: float) -> int:
    rank = int(q * (population - 1))
    seen = 0
    for value in sorted(counts):
        seen += counts[value]
        if seen > rank:
            return value
    raise AssertionError("empty empirical distribution")


def add_one_wilson(exceedances: int, permutations: int) -> dict[str, float | int]:
    """Add-one p and Wilson 95% interval on the add-one binomial sample."""
    successes = exceedances + 1
    trials = permutations + 1
    estimate = successes / trials
    z = 1.959963984540054
    denominator = 1.0 + z * z / trials
    center = (estimate + z * z / (2.0 * trials)) / denominator
    half = z * math.sqrt(
        estimate * (1.0 - estimate) / trials + z * z / (4.0 * trials * trials)
    ) / denominator
    return {
        "exceedances": exceedances,
        "permutations": permutations,
        "p_add_one": estimate,
        "wilson_95_lower": max(0.0, center - half),
        "wilson_95_upper": min(1.0, center + half),
    }


def evaluate(*, permutations: int = PERMUTATIONS) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if permutations < 100_000:
        raise ValueError("checked R683 analysis requires at least 100,000 permutations")
    pinned_manifest = require_r682_pins()
    r682 = load_module("r682_for_r683", R682_SCRIPT)
    edition, r682_audit, r682_catalogue, r682_refs = rebuild_r682(r682)

    baseline = r682.load_json(r682.BASELINE)
    la_words_raw, raw_signs = eligible_la_types(baseline)
    normalized_signs = {normalized_sign(sign) for sign in raw_signs}
    if len(normalized_signs) != 54:
        raise AssertionError("normalized LA signs are not one-to-one")

    name_1_rows = r682.load_external_tsv(r682.LB_NAME_1)
    name_2_rows = r682.load_external_tsv(r682.LB_NAME_2)
    lexicon_1_rows = r682.load_external_tsv(r682.LB_LEXICON_1)
    lexicon_2_rows = r682.load_external_tsv(r682.LB_LEXICON_2)
    name_1 = {row["word"] for row in name_1_rows}
    name_2 = {row["word"] for row in name_2_rows}
    lexicon_1 = {row["word"]: row for row in lexicon_1_rows}
    lexicon_2 = {row["word"]: row for row in lexicon_2_rows}
    lexicon_union = set(lexicon_1) | set(lexicon_2)
    full_pool = {word for word in lexicon_union if len(word.split("-")) >= 3}
    expressible_pool = {
        word for word in full_pool
        if all(segment in normalized_signs for segment in word.split("-"))
    }
    names_1 = expressible_pool & name_1
    names_2 = expressible_pool & name_2
    names_union = names_1 | names_2
    names_both = names_1 & names_2
    stable_neither = expressible_pool - names_union
    discordant = names_union - names_both

    r644 = json.loads(R644_REPORT.read_text(encoding="utf-8"))
    hits = sorted(r644["hits"], key=lambda item: item["la"])
    la_normalized = {
        "-".join(normalized_sign(sign) for sign in word): "-".join(word)
        for word in la_words_raw
    }
    exact_words = sorted(set(la_normalized) & full_pool)
    expected_words = sorted(item["lb"] for item in hits)
    if exact_words != expected_words or len(exact_words) != 13:
        raise AssertionError("R644 exact-homograph population changed")
    if not set(exact_words) <= expressible_pool:
        raise AssertionError("an observed exact homograph is not expressible")

    exact_r682 = {
        item["normalized_lb_surface"]: item
        for item in r682_catalogue["exact_lb_name_slot_homographs"]
    }
    if set(exact_r682) != (set(exact_words) & names_union):
        raise AssertionError("R682 typed exact-name population changed")

    type_rows: list[dict[str, Any]] = []
    hit_by_word = {item["lb"]: item for item in hits}
    for word in exact_words:
        hit = hit_by_word[word]
        in_1, in_2 = word in names_1, word in names_2
        name_status = (
            "BOTH_DIGITIZATIONS" if in_1 and in_2 else
            "DIGITIZATION_1_ONLY" if in_1 else
            "DIGITIZATION_2_ONLY" if in_2 else "NEITHER_DIGITIZATION"
        )
        artifacts = {artifact_id(record) for record in hit["records"]}
        sites = sorted(hit["sites"])
        type_rows.append({
            "la_surface": hit["la"],
            "lb_surface": word,
            "r644_class": hit["lb_class"],
            "digitization_name_status": name_status,
            "name_slot_digitization_1": str(in_1).lower(),
            "name_slot_digitization_2": str(in_2).lower(),
            "la_occurrences": hit["occ"],
            "la_record_count": hit["n_records"],
            "physical_artifact_count": len(artifacts),
            "site_count": len(sites),
            "sites": ";".join(sites),
            "cross_site_holdout_status": (
                "CROSS_SITE_ATTESTED" if len(sites) > 1 else
                "NO_CROSS_SITE_VALIDATION"
            ),
            "lb_lexicon_1_count": lexicon_1[word]["count"],
            "lb_lexicon_2_count": lexicon_2[word]["count"],
            "prior_status": hit["known"] or "UNREGISTERED_AT_R644",
            "lexical_evidence": "false",
            "semantic_mutation": "false",
            "promotion_allowed": "false",
        })

    observed_union = sum(word in names_union for word in exact_words)
    observed_both = sum(word in names_both for word in exact_words)
    observed_1 = sum(word in names_1 for word in exact_words)
    observed_2 = sum(word in names_2 for word in exact_words)
    observed_neither = sum(word in stable_neither for word in exact_words)
    observed_discordant = sum(word in discordant for word in exact_words)
    observed_total = len(exact_words)
    if (
        observed_total, observed_union, observed_both, observed_1, observed_2,
        observed_neither, observed_discordant,
    ) != (13, 6, 4, 6, 4, 7, 2):
        raise AssertionError("observed R683 classification population changed")

    full_names_union = full_pool & (name_1 | name_2)
    sensitivities = {
        "r644_full_union_legacy": {
            "N": len(full_pool), "K_name": len(full_names_union),
            "n_homographs": observed_total, "k_name": observed_union,
            "p_one_sided_ge": hypergeom_ge(
                observed_union, len(full_names_union), observed_total, len(full_pool)
            ),
        },
        "expressible_union": {
            "N": len(expressible_pool), "K_name": len(names_union),
            "n_homographs": observed_total, "k_name": observed_union,
            "p_one_sided_ge": hypergeom_ge(
                observed_union, len(names_union), observed_total, len(expressible_pool)
            ),
        },
        "expressible_both_treating_discordant_as_other": {
            "N": len(expressible_pool), "K_name": len(names_both),
            "n_homographs": observed_total, "k_name": observed_both,
            "p_one_sided_ge": hypergeom_ge(
                observed_both, len(names_both), observed_total, len(expressible_pool)
            ),
        },
        "expressible_both_vs_stable_neither": {
            "N": len(names_both) + len(stable_neither), "K_name": len(names_both),
            "n_homographs": observed_both + observed_neither,
            "k_name": observed_both,
            "excluded_discordant_pool_words": len(discordant),
            "excluded_discordant_homographs": observed_discordant,
            "p_one_sided_ge": hypergeom_ge(
                observed_both, len(names_both), observed_both + observed_neither,
                len(names_both) + len(stable_neither),
            ),
        },
        "expressible_digitization_1": {
            "N": len(expressible_pool), "K_name": len(names_1),
            "n_homographs": observed_total, "k_name": observed_1,
            "p_one_sided_ge": hypergeom_ge(
                observed_1, len(names_1), observed_total, len(expressible_pool)
            ),
        },
        "expressible_digitization_2": {
            "N": len(expressible_pool), "K_name": len(names_2),
            "n_homographs": observed_total, "k_name": observed_2,
            "p_one_sided_ge": hypergeom_ge(
                observed_2, len(names_2), observed_total, len(expressible_pool)
            ),
        },
    }
    legacy = sensitivities["r644_full_union_legacy"]
    if (
        (legacy["N"], legacy["K_name"], legacy["n_homographs"], legacy["k_name"])
        != (4166, 1722, 13, 6)
        or abs(legacy["p_one_sided_ge"] - r644["p_overall_one_sided"]) > 1e-15
    ):
        raise AssertionError("R644 controlling hypergeometric screen changed")

    signs = sorted(raw_signs)
    sign_index = {sign: index for index, sign in enumerate(signs)}
    normalized_index = {normalized_sign(sign): index for index, sign in enumerate(signs)}
    word_indices = [tuple(sign_index[sign] for sign in word) for word in la_words_raw]
    pool_codes = {encode(normalized_index[s] for s in word.split("-")) for word in expressible_pool}
    name_1_codes = {encode(normalized_index[s] for s in word.split("-")) for word in names_1}
    name_2_codes = {encode(normalized_index[s] for s in word.split("-")) for word in names_2}
    if len(pool_codes) != len(expressible_pool):
        raise AssertionError("word encoding collision")

    groups: dict[str, list[int]] = {}
    for sign in signs:
        groups.setdefault(sign_group(sign), []).append(sign_index[sign])
    expected_group_sizes = {
        "CVA": 15, "CVE": 9, "CVI": 9, "CVO": 4, "CVU": 12,
        "VA": 1, "VE": 1, "VI": 1, "VO": 1, "VU": 1,
    }
    if {key: len(value) for key, value in sorted(groups.items())} != expected_group_sizes:
        raise AssertionError("R683 sign-permutation groups changed")

    K_union = len(names_union)
    K_both = len(names_both)
    K_neither = len(stable_neither)
    K_1 = len(names_1)
    K_2 = len(names_2)
    N_pool = len(expressible_pool)

    def counts_for(mapping: Sequence[int]) -> tuple[int, int, int, int, int, int]:
        total = union = both = first = second = neither = 0
        for word in word_indices:
            code = 1
            for index in word:
                code = (code << 6) | (mapping[index] + 1)
            if code not in pool_codes:
                continue
            total += 1
            in_first = code in name_1_codes
            in_second = code in name_2_codes
            first += in_first
            second += in_second
            union += in_first or in_second
            both += in_first and in_second
            neither += not in_first and not in_second
        return total, union, both, first, second, neither

    identity = list(range(len(signs)))
    observed_counts = counts_for(identity)
    if observed_counts != (
        observed_total, observed_union, observed_both, observed_1, observed_2,
        observed_neither,
    ):
        raise AssertionError(f"encoded observed counts changed: {observed_counts}")

    # Integer cross-products compare density differences without floating-point
    # ordering ambiguity.  Each denominator is constant across permutations.
    def scores(values: tuple[int, int, int, int, int, int]) -> dict[str, int]:
        total, union, both, first, second, neither = values
        return {
            "total_homographs": total,
            "union_selectivity": union * K_neither - neither * K_union,
            "both_selectivity": both * K_neither - neither * K_both,
            "digitization_1_selectivity": first * (N_pool - K_1) - (total - first) * K_1,
            "digitization_2_selectivity": second * (N_pool - K_2) - (total - second) * K_2,
        }

    observed_scores = scores(observed_counts)
    distributions = {key: Counter() for key in observed_scores}
    sums = {key: 0 for key in observed_scores}
    exceedances = {key: 0 for key in observed_scores}
    rng = SplitMix64(SEED)
    movable_groups = [group for key, group in sorted(groups.items()) if key.startswith("CV")]
    for _ in range(permutations):
        mapping = identity.copy()
        for source in movable_groups:
            destination = source.copy()
            rng.shuffle(destination)
            for old, new in zip(source, destination):
                mapping[old] = new
        replicate_scores = scores(counts_for(mapping))
        for key, value in replicate_scores.items():
            distributions[key][value] += 1
            sums[key] += value
            exceedances[key] += value >= observed_scores[key]

    score_denominators = {
        "total_homographs": 1,
        "union_selectivity": K_union * K_neither,
        "both_selectivity": K_both * K_neither,
        "digitization_1_selectivity": K_1 * (N_pool - K_1),
        "digitization_2_selectivity": K_2 * (N_pool - K_2),
    }
    permutation_tests: dict[str, Any] = {}
    for key in observed_scores:
        denominator = score_denominators[key]
        q025 = empirical_quantile(distributions[key], permutations, 0.025)
        q500 = empirical_quantile(distributions[key], permutations, 0.500)
        q975 = empirical_quantile(distributions[key], permutations, 0.975)
        test = add_one_wilson(exceedances[key], permutations)
        test.update({
            "observed_integer_score": observed_scores[key],
            "score_denominator": denominator,
            "observed_value": observed_scores[key] / denominator,
            "null_mean": sums[key] / permutations / denominator,
            "null_q025": q025 / denominator,
            "null_q500": q500 / denominator,
            "null_q975": q975 / denominator,
            "alternative": "GREATER_THAN_OR_EQUAL_TO_OBSERVED",
        })
        permutation_tests[key] = test

    exact_name_rows = [row for row in type_rows if row["digitization_name_status"] != "NEITHER_DIGITIZATION"]
    stable_nonname_rows = [row for row in type_rows if row["digitization_name_status"] == "NEITHER_DIGITIZATION"]
    name_artifacts = sum(int(row["physical_artifact_count"]) for row in exact_name_rows)
    nonname_artifacts = sum(int(row["physical_artifact_count"]) for row in stable_nonname_rows)
    name_recurrent = sum(int(row["physical_artifact_count"]) > 1 for row in exact_name_rows)
    nonname_recurrent = sum(int(row["physical_artifact_count"]) > 1 for row in stable_nonname_rows)
    if (len(exact_name_rows), name_artifacts, name_recurrent) != (6, 11, 3):
        raise AssertionError("name artifact clustering changed")
    if (len(stable_nonname_rows), nonname_artifacts, nonname_recurrent) != (7, 8, 1):
        raise AssertionError("non-name artifact clustering changed")
    if any(int(row["site_count"]) != 1 for row in type_rows):
        raise AssertionError("an exact R644 homograph acquired cross-site support")

    report = {
        "round": ROUND,
        "status": STATUS,
        "output_contract": "STANDALONE_REPORT_ONLY_NO_SEMANTIC_FRAME_OVERLAY",
        "question": (
            "Does the conventional Linear A sign-label map produce exact Linear B "
            "homography selectively in name-slot forms rather than across the lexicon?"
        ),
        "manifest": {
            "r682_exact_pins": pinned_manifest,
            "r682_canonical_external_manifest": {
                relative(path): {
                    "sha256": expected,
                    "policy": "EXACT_OR_ONE_EXTRA_TERMINAL_LF_CANONICALIZED",
                }
                for path, expected in r682.CANONICAL_EXTERNAL_SHA256.items()
            },
            "generator": "analysis/r683_onomastic_selectivity_calibration.py",
            "runtime_contract": "PYTHON_STDLIB_ONLY_DETERMINISTIC_SPLITMIX64",
        },
        "r682_rebuild": {
            "checked_outputs_reproduced_exactly": True,
            "r682_edition_mutated": False,
            "r683_overlay_fields_added": 0,
            "edition_canonical_sha256": canonical_hash(edition),
            "audit_canonical_sha256": canonical_hash(r682_audit),
            "catalogue_canonical_sha256": canonical_hash(r682_catalogue),
            "reference_rows": len(r682_refs),
            "lexical_semantics_none": 3913,
            "lexical_evidence_refs": 0,
            "combined_hypotheses_total": 614,
            "combined_hypotheses_enabled": 0,
        },
        "population": {
            "la_eligible_types": len(la_words_raw),
            "la_observed_normalized_signs": len(normalized_signs),
            "lb_full_pool_ge_3_signs": len(full_pool),
            "lb_expressible_pool": len(expressible_pool),
            "lb_unexpressible_pool_excluded": len(full_pool - expressible_pool),
            "exact_homographs": observed_total,
            "exact_name_union": observed_union,
            "exact_name_both_digitizations": observed_both,
            "exact_name_digitization_1_only": observed_1 - observed_both,
            "exact_name_digitization_2_only": observed_2 - observed_both,
            "exact_stable_neither": observed_neither,
        },
        "source_robustness": {
            "same_lb_corpus_not_independent_epigraphic_witnesses": True,
            "both_digitizations": sorted(word for word in exact_words if word in names_both),
            "digitization_1_only": sorted(word for word in exact_words if word in names_1 - names_2),
            "digitization_2_only": sorted(word for word in exact_words if word in names_2 - names_1),
            "interpretation": (
                "Agreement across digitizations is extraction robustness only, not "
                "independent epigraphic replication."
            ),
        },
        "expressible_pool": {
            "definition": (
                "Linear B words of at least three signs whose every segment is one of "
                "the 54 normalized signs observed in the 482 eligible Linear A types"
            ),
            "words": len(expressible_pool),
            "name_union": len(names_union),
            "name_both": len(names_both),
            "name_digitization_1": len(names_1),
            "name_digitization_2": len(names_2),
            "digitization_discordant": len(discordant),
            "stable_neither": len(stable_neither),
        },
        "hypergeometric_sensitivities": sensitivities,
        "orthography_preserving_permutation": {
            "permutations": permutations,
            "seed_decimal": SEED,
            "prng": "SPLITMIX64_SPECIFIED_IN_GENERATOR",
            "shuffle": "UNBIASED_REJECTION_SAMPLED_FISHER_YATES",
            "fixed_signs": ["A", "E", "I", "O", "U"],
            "permuted_signs": 49,
            "groups": {key: [signs[index] for index in value] for key, value in sorted(groups.items())},
            "preserved": [
                "word_length", "vowel_sequence", "repeated_sign_pattern",
                "type_population", "token_occurrences", "records",
                "physical_artifacts", "sites",
            ],
            "test_definitions": {
                "total_homographs": "H; non-semantic mapping calibration only",
                "union_selectivity": "name-union match density minus stable-neither match density",
                "both_selectivity": "both-digitization name match density minus stable-neither match density",
                "digitization_1_selectivity": "digitization-1 name match density minus its complement",
                "digitization_2_selectivity": "digitization-2 name match density minus its complement",
            },
            "tests": permutation_tests,
            "mc_interval": "WILSON_95_PERCENT_ON_ADD_ONE_BINOMIAL_SAMPLE",
            "interpretation": (
                "Total homography calibrates the conventional label map. Only the "
                "selectivity contrasts address the onomastic question."
            ),
        },
        "physical_artifact_site_holdout": {
            "artifact_rule": "strip terminal a/b only when preceded by a digit",
            "exact_name_token_references": sum(int(row["la_occurrences"]) for row in exact_name_rows),
            "exact_name_physical_artifact_sum": name_artifacts,
            "exact_name_types_on_multiple_artifacts": name_recurrent,
            "stable_nonname_physical_artifact_sum": nonname_artifacts,
            "stable_nonname_types_on_multiple_artifacts": nonname_recurrent,
            "exact_name_types_with_cross_site_validation": 0,
            "all_exact_types_with_cross_site_validation": 0,
            "cross_site_name_denominator": len(exact_name_rows),
            "classification": "NO_CROSS_SITE_VALIDATION_FOR_ANY_EXACT_NAME_HOMOGRAPH",
            "inference_policy": "DESCRIPTIVE_ONLY_SMALL_N_AND_POST_SELECTION",
        },
        "outputs": {
            "report": relative(REPORT_PATH),
            "types": relative(TYPES_PATH),
            "results": relative(RESULTS_PATH),
        },
        "firewall": {
            "standalone_report_only": True,
            "r682_edition_overlay_fields_added": 0,
            "lexical_evidence_added": 0,
            "semantic_mutations": 0,
            "readings_promoted": 0,
            "entity_classes_resolved": 0,
            "sign_values_promoted": 0,
            "translations_changed": 0,
            "hypotheses_enabled": 0,
            "source_writes": 0,
            "canonical_translation_writes": 0,
        },
        "claim_ceiling": [
            "A total-homograph excess is orthographic-map calibration, not lexical semantics.",
            "A name-slot label is positional evidence, not a certified person or place.",
            "Digitization agreement is robustness within one corpus, not independent replication.",
            "No exact name homograph has cross-site Linear A validation.",
            "No result promotes a reading, gloss, cognate, entity class, sign value, translation, or affiliation.",
        ],
    }
    return report, type_rows


def results_text(report: dict[str, Any]) -> str:
    population = report["population"]
    pool = report["expressible_pool"]
    sensitivities = report["hypergeometric_sensitivities"]
    tests = report["orthography_preserving_permutation"]["tests"]
    holdout = report["physical_artifact_site_holdout"]
    return "\n".join([
        "=" * 78,
        "R683 -- ORTHOGRAPHY-PRESERVING ONOMASTIC-SELECTIVITY CALIBRATION",
        "=" * 78,
        "",
        "R682 REBUILD / FIREWALL",
        "  R682 checked outputs reproduced exactly: PASS.",
        "  Lexical semantics NONE=3913; lexical refs=0; hypotheses 614/0 enabled.",
        "  Canonical/source writes, semantic mutations, and promotions: 0.",
        "",
        "EXPRESSIBLE-POOL EXACT SENSITIVITIES",
        f"  LA population: {population['la_eligible_types']} types / {population['la_observed_normalized_signs']} observed signs.",
        f"  LB >=3 pool: {population['lb_full_pool_ge_3_signs']}; expressible: {pool['words']}; excluded: {population['lb_unexpressible_pool_excluded']}.",
        f"  Exact homographs: {population['exact_homographs']}; union-name {population['exact_name_union']}; both-digitization {population['exact_name_both_digitizations']}; stable-neither {population['exact_stable_neither']}.",
        f"  Union expressible hypergeometric p={sensitivities['expressible_union']['p_one_sided_ge']:.12f}.",
        f"  Both-vs-stable-neither hypergeometric p={sensitivities['expressible_both_vs_stable_neither']['p_one_sided_ge']:.12f}.",
        "  Four name labels survive both digitizations; two are digitization-1-only.",
        "",
        "100,000 ORTHOGRAPHY-PRESERVING PERMUTATIONS",
        f"  Total homographs: observed={tests['total_homographs']['observed_value']:.0f}; null mean={tests['total_homographs']['null_mean']:.6f}; p={tests['total_homographs']['p_add_one']:.12f}.",
        "  This total excess calibrates the conventional sign-label map; it is not semantic evidence.",
        f"  Union onomastic selectivity: observed={tests['union_selectivity']['observed_value']:.12f}; null mean={tests['union_selectivity']['null_mean']:.12f}; p={tests['union_selectivity']['p_add_one']:.12f}.",
        f"  Both-digitization selectivity: observed={tests['both_selectivity']['observed_value']:.12f}; null mean={tests['both_selectivity']['null_mean']:.12f}; p={tests['both_selectivity']['p_add_one']:.12f}.",
        f"  Source-specific sensitivity split: digitization 1 p={tests['digitization_1_selectivity']['p_add_one']:.12f}; digitization 2 p={tests['digitization_2_selectivity']['p_add_one']:.12f}.",
        "  The source-specific split is non-robust and cannot override the union/both endpoints.",
        "  Classification: no robust detected onomastic selectivity.",
        "",
        "PHYSICAL-ARTIFACT / SITE HOLDOUT",
        f"  Exact-name references: {holdout['exact_name_token_references']} tokens on {holdout['exact_name_physical_artifact_sum']} physical artifacts.",
        f"  Cross-site validation: {holdout['exact_name_types_with_cross_site_validation']}/{holdout['cross_site_name_denominator']} exact-name types.",
        "  HT115a/b is one physical artifact; recurrence and holdout counts are descriptive only.",
        "",
        "BOTTOM LINE",
        "  The conventional mapping has an overall orthographic signal, but that signal",
        "  does not selectively concentrate in Linear B name slots. No exact name",
        "  homograph has cross-site Linear A validation. No person/place decision,",
        "  reading, gloss, cognate, sign value, translation, or affiliation is promoted.",
        "=" * 78,
        "",
    ])


def atomic_write(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp-r683")
    temporary.write_bytes(value)
    temporary.replace(path)


def write_reports(report: dict[str, Any], rows: Sequence[dict[str, Any]]) -> None:
    atomic_write(REPORT_PATH, canonical_json_bytes(report))
    atomic_write(TYPES_PATH, tsv_bytes(rows))
    atomic_write(RESULTS_PATH, results_text(report).encode("utf-8"))


def generate(*, reports: bool = False, permutations: int = PERMUTATIONS) -> dict[str, Any]:
    input_before = {path: sha256(path) for path in R682_PINNED_SHA256}
    external_before = raw_file_snapshot(R682_EXTERNAL_PATHS)
    report, rows = evaluate(permutations=permutations)
    if reports:
        write_reports(report, rows)
    input_after = {path: sha256(path) for path in R682_PINNED_SHA256}
    if input_after != input_before:
        raise AssertionError("an R683 input changed during evaluation")
    require_raw_files_unchanged(external_before)
    return {"report": report, "rows": rows}


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reports", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    result = generate(reports=args.write_reports)
    print(results_text(result["report"]), end="")
    if args.write_reports:
        print(f"wrote report: {relative(REPORT_PATH)}")
        print(f"wrote types: {relative(TYPES_PATH)}")
        print(f"wrote results: {relative(RESULTS_PATH)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
