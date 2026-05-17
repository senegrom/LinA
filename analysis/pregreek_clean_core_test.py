"""
PRE-GREEK STRATIFIED PHONOTACTIC TEST  (Round 56)
==============================================================================

R35 (analysis/pregreek_blind_test.py) ran Beekes' 12-marker Pre-Greek classifier
against the FULL Linear A corpus and got p = 1.0 / 0.59 / 0.13 / 0.33 -- no
Pre-Greek signal.  R35 concluded H_NEO's lexical lever does not cash out.

R55 (analysis/la_core_extraction.py) tested a different question: with the
Tyrsenian contact-layer STRIPPED OUT, does the remaining CLEAN-CORE
phonotactically resemble any reference family?  Answer: CLEAN-CORE composite
distance ranks Pre-Greek closest (composite 0.346, beating Etruscan, Hittite,
Luwian, Hurrian, Basque, Sumerian).  But that was a vowel-frequency /
mean-length comparison -- NOT Beekes' specific markers.

The R35 conclusion may therefore be confounded:  the FULL-LA test mixes
LA-core + Tyrsenian contact-layer.  The Tyrsenian layer (admin / cultic /
prestige) is by hypothesis the WRONG place to look for Pre-Greek markers; if
we strip it out, the residual signal may surface.

This script applies the R35 12-marker classifier separately to three strata:

    (a) CLEAN-CORE        (R55: 620 lexemes, Tyrsenian-flag-free)
    (b) HEAVY-Tyrsenian   (R55: 134 lexemes, explicit Tyrsenian markers) -- CONTROL
    (c) FULL corpus       (R35: ~1159 word forms) -- baseline reproduction

For each stratum, both R35 null distributions are run with 10,000 permutations:
  - RANDOM-STRING null preserving per-position syllable frequencies
  - SHUFFLED-CORPUS null permuting each word's syllables in place

Per-marker p-values are computed via permutation and BH-FDR corrected.
Aggregate tests are >=1, >=2, >=3 markers per word, and mean markers per word.

Stratification logic is reproduced EXACTLY from R55 (la_core_extraction.py):
  HEAVY = explicit HEAVILY_TYR_LEXEMES, STRICT_TYR_SUFFIXES, theonym substrings
  CLEAN = everything else that is pure-syllabic, including EXPLICIT_NON_TYR

Stdlib only.  Output: pregreek_clean_core_test_results.txt (UTF-8).
"""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "pregreek_clean_core_test_results.txt"

# Match R35 RNG seed for reproducibility; per-stratum jitter applied below.
BASE_SEED = 20260509
N_PERM = 10_000


# ---------------------------------------------------------------------------
# 1. PRE-GREEK PHONOTACTIC MARKERS  (12 features, IDENTICAL to R35)
# ---------------------------------------------------------------------------
MARKERS = [
    ("M1_nth_nd",
     "suffix containing -nt- / -nd- / -nth- (Beekes' single most diagnostic marker)",
     None,
     r"n[td]"),
    ("M2_geminate",
     "geminate -ss-/-tt-/-nn-/-ll- (LA writes by repeated syllable, e.g. SA-SA-)",
     r"\b([A-Z])([A-Z])-\1\2\b",
     None),
    ("M3_ssos_ending",
     "word ends in repeated-S syllable like -SO-SO-, -SA-SA, or -SI-SO  (Knossos type)",
     r"S[AOI]-S[AOI]\b|S[AOI](\b|-?[0-9])",
     None),
    ("M4_initial_nasal_cluster",
     "initial pn-/kn-/gn-/mn- cluster (LA: KV-NV- or MV-NV-) at word start",
     r"^[KMPG][AEIOU]-N[AEIOU]",
     None),
    ("M5_a_o_alternation",
     "same consonant-skeleton appears with a- and o-vowels in the corpus",
     None, None),
    ("M6_u_o_alternation",
     "same consonant-skeleton appears with u- and o-vowels in the corpus",
     None, None),
    ("M7_i_e_alternation",
     "same consonant-skeleton appears with i- and e-vowels in the corpus",
     None, None),
    ("M8_prenasalised_stop",
     "prenasalised stop sequence: M+P/B/W or N+T/D/K syllables adjacent",
     r"\b(M[AEIOU]-P|N[AEIOU]-T|N[AEIOU]-D|N[AEIOU]-K)",
     None),
    ("M9_inthos_final",
     "word ends with -I/U-NI-TO / -I-TE / -I-TI (the -inthos suffix written in LA)",
     r"[IU]-N[IUO]-T[OE](\b|[0-9])|[IU]-T[OE](\b|[0-9])",
     None),
    ("M10_sos_final",
     "word ends with -SO / -SU / -SA after >=2 syllables (Beekes -ssos type)",
     r"[A-Z][AEIOU]-[A-Z][AEIOU]-S[AOIU]\b",
     None),
    ("M11_anaptyctic",
     "consonant clusters resolved by anaptyctic vowel (e.g. KU-PA-RI- = kypari-)",
     r"\bK[UI]-P[AE]|P[AE]-R[AEI]-|S[AE]-T[AE]-|T[AE]-R[AEI]",
     None),
    ("M12_final_open",
     "word ends in a vowel-only (open) syllable (the Pre-Greek -e/-a final)",
     r"-?[AEIOU]\b|[A-Z][AEIOU]\b",
     None),
]
N_MARKERS = len(MARKERS)


# ---------------------------------------------------------------------------
# 2. R55 STRATIFICATION REGISTRY  (copied verbatim from la_core_extraction.py)
# ---------------------------------------------------------------------------
KNOWN_SYLLABLES = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JI", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MU",
    "NA", "NE", "NI", "NU",
    "PA", "PI", "PO", "PU",
    "QA", "QE", "QI",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WI",
    "ZA", "ZE", "ZO",
    "AU", "PA2", "PA3", "PU2", "RA2", "TA2",
}

HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}
LOOSE_TYR_SUFFIXES = {"TE", "RE"}
PARTIAL_TYR_LEXEMES = {
    "A-TA-I-*301-DE-KA", "A-TA-I-*301-WA-JA",
    "DA-MA-TE", "I-DA-MA-TE", "JA-DI-KI-TU",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-NA-SI",
    "TA-NA-I-*301-TI",
    "I-PI-NA-MA", "I-NA-JA-RE-TA",
    "PA-DE", "KA-NA", "JA-PI", "DA-MA",
    "I-DA", "DI-KI-TE",
    "KO-RU", "PU-KO", "PA-TA-NE",
}
EXPLICIT_NON_TYR_LEXEMES = {
    "A-DU", "JE-DI", "DA-QE-RA",
    "DA-RE", "DA-RI-DA", "KI-DA-RO", "KU-PA3-NU",
    "MA-DI", "SA-RU", "PA-JA-RE",
    "PA-I-TO", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "KU-RO", "PO-TO-KU-RO", "KI-RO",
    "KU-RU-KU", "SA-SA-ME", "SI-KI-RA",
    "SA-RA2", "SA-RA",
    "KI-RE-TA-NA",
}


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure_syls)


def classify_lexeme(lex: str) -> tuple[str, str]:
    """R55-identical Tyrsenian-flag classifier."""
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "R53 ledger Tyr-flag=N"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme (R44/R49)"
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY", f"STRICT case suffix -{last}"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL", f"LOOSE case suffix -{last}"
    if "SA-SA-RA" in lex:
        return "HEAVY", "theonym SA-SA-RA family"
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY", f"contains {cog}"
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL", "R53 ledger cultic/prestige/technical"
    if syl_lexeme_filter(lex):
        return "CLEAN", "no Tyr marker, pure syllabic"
    return "UNCLASSIFIED", "non-pure-syllabic or under-length"


# ---------------------------------------------------------------------------
# 3. R35-IDENTICAL CORPUS LOADER (FULL stratum)
# ---------------------------------------------------------------------------
def load_corpus_words_full() -> list[str]:
    """Reproduce R35's load_corpus_words().  Unique transliterated word forms."""
    with CORPUS.open("r", encoding="utf-8") as f:
        data = json.load(f)
    seen = set()
    words: list[str] = []
    for _, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w or w == "\n":
                continue
            w_str = str(w).strip()
            w_str = w_str.replace("₂", "2").replace("₃", "3")
            if not re.search(r"[A-Za-z]", w_str):
                continue
            w_str = w_str.upper()
            if len(w_str) < 2:
                continue
            if w_str in seen:
                continue
            seen.add(w_str)
            words.append(w_str)
    return words


def load_corpus_lexemes_stratified() -> tuple[Counter, dict[str, list[str]]]:
    """R55-style lexeme extraction with per-inscription tracking."""
    with CORPUS.open("r", encoding="utf-8") as f:
        data = json.load(f)
    tok_counts: Counter = Counter()
    insc_of_lex: dict[str, list[str]] = defaultdict(list)
    for insc_name, insc in data.items():
        tws = insc.get("transliteratedWords") or []
        for w in tws:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip()
            if not w:
                continue
            if re.match(r"^\d+$", w):
                continue
            w = w.replace("₂", "2").replace("₃", "3")
            if not re.search(r"[A-Za-z]", w):
                continue
            tok_counts[w] += 1
            insc_of_lex[w].append(insc_name)
    return tok_counts, insc_of_lex


# ---------------------------------------------------------------------------
# 4. R35-IDENTICAL HELPERS
# ---------------------------------------------------------------------------
def syllables(w: str) -> list[str]:
    return [s for s in w.split("-") if s and re.search(r"[A-Z]", s)]


def consonant_skeleton(w: str) -> str:
    out = []
    for syl in syllables(w):
        m = re.match(r"^([^AEIOU0-9]*)([AEIOU])?", syl)
        if m and m.group(1):
            out.append(m.group(1))
        else:
            out.append("")
    return "-".join(out)


def vowel_string(w: str) -> str:
    out = []
    for syl in syllables(w):
        m = re.search(r"[AEIOU]", syl)
        out.append(m.group(0) if m else "")
    return "".join(out)


def phoneme_string(w: str) -> str:
    s = re.sub(r"[^A-Za-z]", "", w).lower()
    return s


def build_alternation_index(words: list[str]) -> dict[str, set[str]]:
    idx: dict[str, set[str]] = defaultdict(set)
    for w in words:
        cs = consonant_skeleton(w)
        vs = vowel_string(w)
        if cs and vs:
            idx[cs].add(vs)
    return idx


def has_alternation(w: str, idx: dict[str, set[str]],
                     pair: tuple[str, str]) -> bool:
    cs = consonant_skeleton(w)
    if cs not in idx:
        return False
    vs_set = idx[cs]
    a, b = pair
    has_a = any(a in v for v in vs_set)
    has_b = any(b in v for v in vs_set)
    return has_a and has_b


def score_word(w: str, alt_idx: dict[str, set[str]]) -> tuple[int, list[str]]:
    hit = []
    phon = phoneme_string(w)
    for mid, _desc, syl_pat, phon_pat in MARKERS:
        if mid == "M5_a_o_alternation":
            if has_alternation(w, alt_idx, ("A", "O")):
                hit.append(mid)
        elif mid == "M6_u_o_alternation":
            if has_alternation(w, alt_idx, ("U", "O")):
                hit.append(mid)
        elif mid == "M7_i_e_alternation":
            if has_alternation(w, alt_idx, ("I", "E")):
                hit.append(mid)
        else:
            ok = False
            if syl_pat is not None:
                if re.search(syl_pat, w):
                    ok = True
            if not ok and phon_pat is not None:
                if re.search(phon_pat, phon):
                    ok = True
            if ok:
                hit.append(mid)
    return (len(hit), hit)


# ---------------------------------------------------------------------------
# 5. NULL DISTRIBUTIONS  (R35-IDENTICAL)
# ---------------------------------------------------------------------------
def position_phoneme_distribution(words: list[str]) -> tuple[list[Counter], list[int]]:
    by_pos: list[Counter] = []
    lens: list[int] = []
    for w in words:
        s = syllables(w)
        lens.append(len(s))
        for i, syl in enumerate(s):
            while len(by_pos) <= i:
                by_pos.append(Counter())
            by_pos[i][syl] += 1
    return by_pos, lens


def random_string_null(n_words: int, by_pos: list[Counter],
                        length_dist: list[int],
                        rng: random.Random) -> list[str]:
    out: list[str] = []
    pools = [(list(c.keys()), list(c.values())) for c in by_pos]
    for _ in range(n_words):
        L = rng.choice(length_dist)
        sylls = []
        for i in range(L):
            keys, weights = pools[min(i, len(pools) - 1)]
            sylls.append(rng.choices(keys, weights=weights, k=1)[0])
        out.append("-".join(sylls))
    return out


def shuffled_corpus_null(words: list[str], rng: random.Random) -> list[str]:
    out: list[str] = []
    for w in words:
        s = syllables(w)
        s2 = s[:]
        rng.shuffle(s2)
        out.append("-".join(s2))
    return out


def fraction_with_at_least(scored: list[int], k: int) -> float:
    if not scored:
        return 0.0
    return sum(1 for s in scored if s >= k) / len(scored)


def permutation_pvalue(observed: float, null: list[float]) -> float:
    n = len(null)
    if n == 0:
        return float("nan")
    geq = sum(1 for x in null if x >= observed)
    return (geq + 1) / (n + 1)


def benjamini_hochberg(pvalues: list[float], alpha: float = 0.05) -> list[bool]:
    n = len(pvalues)
    if n == 0:
        return []
    idx = sorted(range(n), key=lambda i: pvalues[i])
    pass_at = -1
    for rank, i in enumerate(idx, 1):
        if pvalues[i] <= rank / n * alpha:
            pass_at = rank
    out = [False] * n
    for rank, i in enumerate(idx, 1):
        if rank <= pass_at:
            out[i] = True
    return out


def summary(xs: list[float]) -> tuple[float, float]:
    if not xs:
        return (0.0, 0.0)
    m = sum(xs) / len(xs)
    v = sum((x - m) ** 2 for x in xs) / len(xs)
    return m, v ** 0.5


# ---------------------------------------------------------------------------
# 6. STRATUM TESTER
# ---------------------------------------------------------------------------
def run_stratum_test(name: str, words: list[str], seed: int) -> dict:
    """Run the full R35 protocol on a subset of words.  Returns a dict
    with observed stats, null-A / null-B aggregate p-values, and per-marker
    null-A p-values + BH-FDR significance flags."""
    n = len(words)
    rng = random.Random(seed)

    if n == 0:
        return {
            "name": name, "n": 0,
            "observed": {}, "per_marker_counts": Counter(),
            "nullA": {}, "nullB": {},
            "per_marker_p_A": {}, "per_marker_p_B": {},
            "bh_A": [], "bh_B": [],
        }

    # ---- Score real subset ----
    alt_idx = build_alternation_index(words)
    real_scores: list[int] = []
    real_hits: list[list[str]] = []
    for w in words:
        nh, hits = score_word(w, alt_idx)
        real_scores.append(nh)
        real_hits.append(hits)

    real_frac1 = fraction_with_at_least(real_scores, 1)
    real_frac2 = fraction_with_at_least(real_scores, 2)
    real_frac3 = fraction_with_at_least(real_scores, 3)
    real_per_word = sum(real_scores) / n

    counts_per_marker = Counter(m for hits in real_hits for m in hits)
    real_marker_frac = {mid: counts_per_marker.get(mid, 0) / n
                         for mid, _, _, _ in MARKERS}

    # ---- Build null distribution (a): RANDOM-STRING ----
    by_pos, length_dist = position_phoneme_distribution(words)

    nullA_frac1: list[float] = []
    nullA_frac2: list[float] = []
    nullA_frac3: list[float] = []
    nullA_per_word: list[float] = []
    # per-marker null distributions (each: list of fractions of subset words
    # carrying that marker, one entry per permutation)
    nullA_per_marker: dict[str, list[float]] = {mid: [] for mid, _, _, _ in MARKERS}

    for _ in range(N_PERM):
        nw = random_string_null(n, by_pos, length_dist, rng)
        alt = build_alternation_index(nw)
        scs = []
        marker_counts = Counter()
        for w in nw:
            ns, hh = score_word(w, alt)
            scs.append(ns)
            for h in hh:
                marker_counts[h] += 1
        nullA_frac1.append(fraction_with_at_least(scs, 1))
        nullA_frac2.append(fraction_with_at_least(scs, 2))
        nullA_frac3.append(fraction_with_at_least(scs, 3))
        nullA_per_word.append(sum(scs) / n)
        for mid, _, _, _ in MARKERS:
            nullA_per_marker[mid].append(marker_counts.get(mid, 0) / n)

    # ---- Build null distribution (b): SHUFFLED-CORPUS ----
    nullB_frac1: list[float] = []
    nullB_frac2: list[float] = []
    nullB_frac3: list[float] = []
    nullB_per_word: list[float] = []
    nullB_per_marker: dict[str, list[float]] = {mid: [] for mid, _, _, _ in MARKERS}

    for _ in range(N_PERM):
        nw = shuffled_corpus_null(words, rng)
        alt = build_alternation_index(nw)
        scs = []
        marker_counts = Counter()
        for w in nw:
            ns, hh = score_word(w, alt)
            scs.append(ns)
            for h in hh:
                marker_counts[h] += 1
        nullB_frac1.append(fraction_with_at_least(scs, 1))
        nullB_frac2.append(fraction_with_at_least(scs, 2))
        nullB_frac3.append(fraction_with_at_least(scs, 3))
        nullB_per_word.append(sum(scs) / n)
        for mid, _, _, _ in MARKERS:
            nullB_per_marker[mid].append(marker_counts.get(mid, 0) / n)

    # ---- Aggregate p-values ----
    aggA = {
        "frac1": (real_frac1, *summary(nullA_frac1),
                  permutation_pvalue(real_frac1, nullA_frac1)),
        "frac2": (real_frac2, *summary(nullA_frac2),
                  permutation_pvalue(real_frac2, nullA_frac2)),
        "frac3": (real_frac3, *summary(nullA_frac3),
                  permutation_pvalue(real_frac3, nullA_frac3)),
        "per_word": (real_per_word, *summary(nullA_per_word),
                     permutation_pvalue(real_per_word, nullA_per_word)),
    }
    aggB = {
        "frac1": (real_frac1, *summary(nullB_frac1),
                  permutation_pvalue(real_frac1, nullB_frac1)),
        "frac2": (real_frac2, *summary(nullB_frac2),
                  permutation_pvalue(real_frac2, nullB_frac2)),
        "frac3": (real_frac3, *summary(nullB_frac3),
                  permutation_pvalue(real_frac3, nullB_frac3)),
        "per_word": (real_per_word, *summary(nullB_per_word),
                     permutation_pvalue(real_per_word, nullB_per_word)),
    }

    # ---- Per-marker p-values + BH-FDR correction ----
    per_marker_p_A: dict[str, float] = {}
    per_marker_p_B: dict[str, float] = {}
    for mid, _, _, _ in MARKERS:
        per_marker_p_A[mid] = permutation_pvalue(real_marker_frac[mid],
                                                  nullA_per_marker[mid])
        per_marker_p_B[mid] = permutation_pvalue(real_marker_frac[mid],
                                                  nullB_per_marker[mid])
    pvals_A_list = [per_marker_p_A[mid] for mid, _, _, _ in MARKERS]
    pvals_B_list = [per_marker_p_B[mid] for mid, _, _, _ in MARKERS]
    bh_A = benjamini_hochberg(pvals_A_list, 0.05)
    bh_B = benjamini_hochberg(pvals_B_list, 0.05)

    # Per-marker null means for output
    null_A_marker_means = {mid: summary(nullA_per_marker[mid])[0]
                            for mid, _, _, _ in MARKERS}
    null_B_marker_means = {mid: summary(nullB_per_marker[mid])[0]
                            for mid, _, _, _ in MARKERS}

    return {
        "name": name,
        "n": n,
        "observed": {
            "total_hits": sum(real_scores),
            "per_word": real_per_word,
            "frac1": real_frac1,
            "frac2": real_frac2,
            "frac3": real_frac3,
            "per_marker_count": counts_per_marker,
            "per_marker_frac": real_marker_frac,
        },
        "nullA": aggA,
        "nullB": aggB,
        "per_marker_p_A": per_marker_p_A,
        "per_marker_p_B": per_marker_p_B,
        "per_marker_null_A_mean": null_A_marker_means,
        "per_marker_null_B_mean": null_B_marker_means,
        "bh_A": bh_A,
        "bh_B": bh_B,
    }


# ---------------------------------------------------------------------------
# 7. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    out: list[str] = []
    sep = "=" * 78

    out.append(sep)
    out.append("PRE-GREEK STRATIFIED PHONOTACTIC TEST  (Round 56)")
    out.append("Beekes 2014 12-marker classifier on CLEAN-CORE / HEAVY-Tyr / FULL")
    out.append(sep)
    out.append("")
    out.append("Hypothesis under test:")
    out.append("  R35 found NO Pre-Greek signal in the FULL Linear A corpus")
    out.append("  (random-string null p_>=1 = 1.000, p_>=2 = 0.588).  But R55")
    out.append("  showed the FULL corpus is a mixture of a Tyrsenian contact-")
    out.append("  layer (134 lexemes, R44/R49 markers) plus a CLEAN-CORE")
    out.append("  (620 lexemes, no Tyrsenian flag).  The CLEAN-CORE's vowel-")
    out.append("  frequency profile is closest to Beekes' Pre-Greek reference.")
    out.append("  This test asks: does the 12-marker phonotactic classifier")
    out.append("  show a Pre-Greek signal once the Tyrsenian layer is stripped?")
    out.append("")
    out.append(f"Permutations per null per stratum : {N_PERM}")
    out.append(f"Markers tested (Beekes 2014)      : {N_MARKERS}")
    out.append("")

    out.append("Marker definitions (IDENTICAL to R35 pregreek_blind_test.py):")
    for mid, desc, _, _ in MARKERS:
        out.append(f"  {mid:<28s} {desc}")
    out.append("")

    # ---- Build the three strata ----
    full_words = load_corpus_words_full()
    tok_counts, _ = load_corpus_lexemes_stratified()

    # R55 usable lexemes: >= 2 known syllables, all-syllabic non-* parts
    usable_lex: list[str] = [w for w in tok_counts if syl_lexeme_filter(w)]
    classes: dict[str, list[str]] = defaultdict(list)
    for w in usable_lex:
        cls, _ = classify_lexeme(w)
        classes[cls].append(w)

    clean_words = sorted(classes["CLEAN"])
    heavy_words = sorted(classes["HEAVY"])

    out.append(sep)
    out.append("STRATUM SIZES (matched to R55)")
    out.append(sep)
    out.append(f"  FULL  (R35 unique transliterated word forms) : {len(full_words)}")
    out.append(f"  CLEAN-CORE  (R55 CLEAN stratum)              : {len(clean_words)}")
    out.append(f"  HEAVY-Tyr   (R55 HEAVY stratum)              : {len(heavy_words)}")
    out.append("")
    out.append("Note: FULL is R35's word-form set (all unique upper-cased")
    out.append("transliterations).  CLEAN and HEAVY are R55's pure-syllabic")
    out.append("lexemes (>=2 known syllables); they are a subset of FULL with")
    out.append("non-syllabic / single-syllable / ideogram-bearing items excluded.")
    out.append("")

    # ---- Run the three stratified tests ----
    results: dict[str, dict] = {}
    for label, words, seed in [
        ("FULL",  full_words,  BASE_SEED),
        ("CLEAN", clean_words, BASE_SEED + 1),
        ("HEAVY", heavy_words, BASE_SEED + 2),
    ]:
        print(f"Running stratum: {label}  (n={len(words)})")
        results[label] = run_stratum_test(label, words, seed)

    # ---- Per-stratum reports ----
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        n = r["n"]
        out.append(sep)
        out.append(f"STRATUM: {label}   (n = {n})")
        out.append(sep)
        obs = r["observed"]
        out.append("  Observed aggregate marker statistics:")
        out.append(f"    Total marker hits        : {obs['total_hits']}")
        out.append(f"    Mean markers per word    : {obs['per_word']:.4f}")
        out.append(f"    Fraction matching >=1    : {obs['frac1']:.4f}")
        out.append(f"    Fraction matching >=2    : {obs['frac2']:.4f}")
        out.append(f"    Fraction matching >=3    : {obs['frac3']:.4f}")
        out.append("")
        out.append("  Per-marker observed hit counts:")
        for mid, _, _, _ in MARKERS:
            c = obs["per_marker_count"].get(mid, 0)
            out.append(f"    {mid:<28s} {c:>5d}  ({obs['per_marker_frac'][mid]:.3%})")
        out.append("")

        # Aggregate p-values, null A
        out.append("  AGGREGATE per-word marker test, RANDOM-STRING null (a):")
        for key, lbl in [("frac1", ">=1 marker"),
                         ("frac2", ">=2 markers"),
                         ("frac3", ">=3 markers"),
                         ("per_word", "mean markers/word")]:
            obs_v, m, s, p = r["nullA"][key]
            out.append(f"    {lbl:<22s} observed={obs_v:.4f}  "
                       f"null_mean={m:.4f}+-{s:.4f}  p={p:.4g}")
        out.append("")
        out.append("  AGGREGATE per-word marker test, SHUFFLED-CORPUS null (b):")
        for key, lbl in [("frac1", ">=1 marker"),
                         ("frac2", ">=2 markers"),
                         ("frac3", ">=3 markers"),
                         ("per_word", "mean markers/word")]:
            obs_v, m, s, p = r["nullB"][key]
            out.append(f"    {lbl:<22s} observed={obs_v:.4f}  "
                       f"null_mean={m:.4f}+-{s:.4f}  p={p:.4g}")
        out.append("")

        # Per-marker p-values + BH-FDR
        out.append("  Per-marker permutation p-values:")
        out.append(f"    {'marker':<28s} {'obs_frac':>10s} {'nullA_mean':>11s} "
                   f"{'pA':>8s} {'nullB_mean':>11s} {'pB':>8s} BH_A BH_B")
        for i, (mid, _, _, _) in enumerate(MARKERS):
            of = obs["per_marker_frac"][mid]
            nm_a = r["per_marker_null_A_mean"][mid]
            nm_b = r["per_marker_null_B_mean"][mid]
            pa = r["per_marker_p_A"][mid]
            pb = r["per_marker_p_B"][mid]
            ba = "*" if r["bh_A"][i] else " "
            bb = "*" if r["bh_B"][i] else " "
            out.append(f"    {mid:<28s} {of:>10.4f} {nm_a:>11.4f} "
                       f"{pa:>8.4f} {nm_b:>11.4f} {pb:>8.4f}  {ba}    {bb}")
        out.append("    (BH-FDR significant at q=0.05 marked with *)")
        n_bh_A = sum(r["bh_A"])
        n_bh_B = sum(r["bh_B"])
        out.append(f"    BH-FDR survivors in {label}: null-A={n_bh_A}, null-B={n_bh_B}")
        out.append("")

    # ---- Cross-stratum comparison ----
    out.append(sep)
    out.append("CROSS-STRATUM COMPARISON")
    out.append(sep)
    out.append("")
    out.append("Aggregate >=1 marker p-values (RANDOM-STRING null):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        obs_v, m, s, p = r["nullA"]["frac1"]
        out.append(f"  {label:<6s} (n={r['n']:>4d})  obs={obs_v:.4f}  "
                   f"null_mean={m:.4f}  p={p:.4g}")
    out.append("")
    out.append("Aggregate >=2 markers p-values (RANDOM-STRING null):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        obs_v, m, s, p = r["nullA"]["frac2"]
        out.append(f"  {label:<6s} (n={r['n']:>4d})  obs={obs_v:.4f}  "
                   f"null_mean={m:.4f}  p={p:.4g}")
    out.append("")
    out.append("Aggregate >=3 markers p-values (RANDOM-STRING null):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        obs_v, m, s, p = r["nullA"]["frac3"]
        out.append(f"  {label:<6s} (n={r['n']:>4d})  obs={obs_v:.4f}  "
                   f"null_mean={m:.4f}  p={p:.4g}")
    out.append("")
    out.append("Mean markers per word (RANDOM-STRING null):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        obs_v, m, s, p = r["nullA"]["per_word"]
        out.append(f"  {label:<6s} (n={r['n']:>4d})  obs={obs_v:.4f}  "
                   f"null_mean={m:.4f}  p={p:.4g}")
    out.append("")

    # ---- Per-marker side-by-side ----
    out.append("Per-marker observed fractions side-by-side:")
    out.append(f"  {'marker':<28s} {'FULL_obs':>10s} {'CLEAN_obs':>10s} "
               f"{'HEAVY_obs':>10s} {'CLEAN/HEAVY':>11s}")
    for mid, _, _, _ in MARKERS:
        of_full  = results["FULL"]["observed"]["per_marker_frac"].get(mid, 0.0)
        of_clean = results["CLEAN"]["observed"]["per_marker_frac"].get(mid, 0.0)
        of_heavy = results["HEAVY"]["observed"]["per_marker_frac"].get(mid, 0.0)
        ratio = (of_clean / of_heavy) if of_heavy > 0 else float("inf")
        ratio_str = f"{ratio:>11.3f}" if ratio != float("inf") else "       inf"
        out.append(f"  {mid:<28s} {of_full:>10.4f} {of_clean:>10.4f} "
                   f"{of_heavy:>10.4f} {ratio_str}")
    out.append("")

    # ---- BH-FDR marker survivor side-by-side ----
    out.append("BH-FDR significant markers (null-A, q=0.05) per stratum:")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        survivors = [MARKERS[i][0] for i, b in enumerate(r["bh_A"]) if b]
        out.append(f"  {label:<6s}: {survivors if survivors else '(none)'}")
    out.append("")
    out.append("BH-FDR significant markers (null-B, q=0.05) per stratum:")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        survivors = [MARKERS[i][0] for i, b in enumerate(r["bh_B"]) if b]
        out.append(f"  {label:<6s}: {survivors if survivors else '(none)'}")
    out.append("")

    # ---- Honest verdict ----
    out.append(sep)
    out.append("HONEST VERDICT")
    out.append(sep)
    out.append("")
    out.append("Stratum-by-stratum aggregate signal (using RANDOM-STRING null):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        p1 = r["nullA"]["frac1"][3]
        p2 = r["nullA"]["frac2"][3]
        p3 = r["nullA"]["frac3"][3]
        pm = r["nullA"]["per_word"][3]
        if (p1 < 0.05 and p2 < 0.05 and pm < 0.05):
            v = "STRONG"
        elif (p1 < 0.05 or p2 < 0.05 or p3 < 0.05 or pm < 0.05):
            v = "MODEST"
        else:
            v = "ABSENT"
        out.append(f"  {label:<6s}: p(>=1)={p1:.4g}  p(>=2)={p2:.4g}  "
                   f"p(>=3)={p3:.4g}  p(per_word)={pm:.4g}  -> {v}")
    out.append("")
    out.append("Stratum-by-stratum aggregate signal (using SHUFFLED-CORPUS null):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        p1 = r["nullB"]["frac1"][3]
        p2 = r["nullB"]["frac2"][3]
        p3 = r["nullB"]["frac3"][3]
        pm = r["nullB"]["per_word"][3]
        if (p1 < 0.05 and p2 < 0.05 and pm < 0.05):
            v = "STRONG"
        elif (p1 < 0.05 or p2 < 0.05 or p3 < 0.05 or pm < 0.05):
            v = "MODEST"
        else:
            v = "ABSENT"
        out.append(f"  {label:<6s}: p(>=1)={p1:.4g}  p(>=2)={p2:.4g}  "
                   f"p(>=3)={p3:.4g}  p(per_word)={pm:.4g}  -> {v}")
    out.append("")

    # ---- Reading & R35 reconciliation ----
    full_p1   = results["FULL"]["nullA"]["frac1"][3]
    full_p2   = results["FULL"]["nullA"]["frac2"][3]
    full_pm   = results["FULL"]["nullA"]["per_word"][3]
    clean_p1  = results["CLEAN"]["nullA"]["frac1"][3]
    clean_p2  = results["CLEAN"]["nullA"]["frac2"][3]
    clean_p3  = results["CLEAN"]["nullA"]["frac3"][3]
    clean_pm  = results["CLEAN"]["nullA"]["per_word"][3]
    heavy_p1  = results["HEAVY"]["nullA"]["frac1"][3]
    heavy_p2  = results["HEAVY"]["nullA"]["frac2"][3]
    heavy_p3  = results["HEAVY"]["nullA"]["frac3"][3]
    heavy_pm  = results["HEAVY"]["nullA"]["per_word"][3]

    clean_strong = (clean_p1 < 0.05 and clean_p2 < 0.05 and clean_pm < 0.05)
    clean_modest = (clean_p1 < 0.05 or clean_p2 < 0.05 or clean_p3 < 0.05
                    or clean_pm < 0.05)
    heavy_signal = (heavy_p1 < 0.05 or heavy_p2 < 0.05 or heavy_p3 < 0.05
                    or heavy_pm < 0.05)
    full_signal = (full_p1 < 0.05 or full_p2 < 0.05 or full_pm < 0.05)

    # Per-marker survivors specifically in CLEAN that are NOT survivors in HEAVY
    clean_bh = set(MARKERS[i][0] for i, b in enumerate(results["CLEAN"]["bh_A"]) if b)
    heavy_bh = set(MARKERS[i][0] for i, b in enumerate(results["HEAVY"]["bh_A"]) if b)
    full_bh  = set(MARKERS[i][0] for i, b in enumerate(results["FULL"]["bh_A"]) if b)
    clean_only = clean_bh - heavy_bh
    heavy_only = heavy_bh - clean_bh
    shared = clean_bh & heavy_bh

    out.append("R35 RECONCILIATION:")
    out.append(f"  FULL stratum (R35-equivalent baseline):")
    out.append(f"    aggregate signal at p<0.05 over RANDOM-STRING null: "
               f"{'PRESENT' if full_signal else 'ABSENT'}")
    out.append(f"    BH-FDR markers : {sorted(full_bh) if full_bh else '(none)'}")
    out.append(f"    R35 reported p_>=1 = 1.000, p_>=2 = 0.588, p_mean = 0.332")
    out.append(f"    This re-run    p_>=1 = {full_p1:.4g}, p_>=2 = {full_p2:.4g}, "
               f"p_mean = {full_pm:.4g}")
    out.append(f"    -> R35 baseline {'REPRODUCED' if not full_signal else 'NOT REPRODUCED (signal now PRESENT)'}.")
    out.append("")
    out.append(f"  CLEAN-CORE stratum (the residual after Tyrsenian strip):")
    if clean_strong:
        out.append("    Aggregate Pre-Greek signal: STRONG")
    elif clean_modest:
        out.append("    Aggregate Pre-Greek signal: MODEST")
    else:
        out.append("    Aggregate Pre-Greek signal: ABSENT")
    out.append(f"    BH-FDR survivors (null-A) : {sorted(clean_bh) if clean_bh else '(none)'}")
    out.append("")
    out.append(f"  HEAVY-Tyrsenian stratum (control - should NOT carry Pre-Greek):")
    if heavy_signal:
        out.append("    Aggregate Pre-Greek signal: PRESENT (unexpected)")
    else:
        out.append("    Aggregate Pre-Greek signal: ABSENT (expected)")
    out.append(f"    BH-FDR survivors (null-A) : {sorted(heavy_bh) if heavy_bh else '(none)'}")
    out.append("")
    out.append(f"  Markers BH-significant in CLEAN but NOT in HEAVY: "
               f"{sorted(clean_only) if clean_only else '(none)'}")
    out.append(f"  Markers BH-significant in HEAVY but NOT in CLEAN: "
               f"{sorted(heavy_only) if heavy_only else '(none)'}")
    out.append(f"  Markers BH-significant in BOTH                  : "
               f"{sorted(shared) if shared else '(none)'}")
    out.append("")

    # ---- Headline answer ----
    out.append(sep)
    out.append("HEADLINE")
    out.append(sep)
    out.append("")
    if clean_strong and not heavy_signal:
        out.append("CLEAN-CORE shows a STRONG Pre-Greek phonotactic signal that the")
        out.append("FULL corpus and HEAVY-Tyrsenian stratum do NOT.  R35's verdict")
        out.append("was confounded by the contact-layer; with Tyrsenian-flagged")
        out.append("vocabulary removed, Beekes' Pre-Greek markers are elevated above")
        out.append("chance.  R35's 'Pre-Greek absent' conclusion should be revised")
        out.append("to 'Pre-Greek substrate signal present in LA-core, masked in the")
        out.append("FULL corpus by the Tyrsenian contact-layer.'  H_NEO's lexical")
        out.append("prediction is partially RESTORED.")
    elif clean_modest and not heavy_signal:
        out.append("CLEAN-CORE shows a MODEST Pre-Greek phonotactic signal (some")
        out.append("aggregate tests significant, others not), while HEAVY-Tyrsenian")
        out.append("does not.  R35's verdict is partially corrected: the FULL-corpus")
        out.append("null result was confounded by the contact-layer noise.  H_NEO's")
        out.append("lexical prediction is weakly restored, but the effect is partial,")
        out.append("not overwhelming.")
    elif clean_modest and heavy_signal:
        out.append("Both CLEAN-CORE and HEAVY-Tyrsenian show some Pre-Greek-marker")
        out.append("elevation.  The signal is NOT stratum-specific to CLEAN-CORE,")
        out.append("which weakens the interpretation: either markers are too coarse")
        out.append("to distinguish strata, or both strata share a deeper substrate.")
    elif not clean_modest and heavy_signal:
        out.append("CLEAN-CORE is null on Pre-Greek markers; HEAVY-Tyrsenian elevates")
        out.append("them.  This is the opposite of the expected stratum-specific")
        out.append("pattern.  The Tyrsenian register may itself carry Pre-Greek")
        out.append("phonotactics (consistent with Pre-Greek upstream of both).")
    else:
        out.append("CLEAN-CORE remains null on Beekes' 12 markers.  R35's verdict")
        out.append("stands: there is no Pre-Greek phonotactic signal in Linear A,")
        out.append("either in the full corpus or in the Tyrsenian-stripped core.")
        out.append("R55's CLEAN-CORE-vs-Pre-Greek phonotactic closeness was driven")
        out.append("by aggregate vowel-frequency / mean-length statistics, NOT by")
        out.append("the diagnostic Beekes markers.  Worth flagging in R55's report.")
    out.append("")

    out.append(sep)
    out.append("END OF REPORT")
    out.append(sep)

    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    # Console summary
    print(f"\nWrote: {OUT}")
    print("Stratum summary (null-A):")
    for label in ("FULL", "CLEAN", "HEAVY"):
        r = results[label]
        p1 = r["nullA"]["frac1"][3]
        p2 = r["nullA"]["frac2"][3]
        p3 = r["nullA"]["frac3"][3]
        pm = r["nullA"]["per_word"][3]
        print(f"  {label:<6s} n={r['n']:>4d}  "
              f"p>=1={p1:.4g}  p>=2={p2:.4g}  "
              f"p>=3={p3:.4g}  p_mean={pm:.4g}")


if __name__ == "__main__":
    main()
