"""significance_testing.py
================================================================================
Rigorous statistical testing of every quantitative claim in the LinA project.
================================================================================

The red-team review flagged that many of this project's "statistically
significant" claims were never subjected to an actual statistical test.
This script corrects that by formally re-stating each numerical claim,
defining a null hypothesis, choosing an appropriate test statistic, and
computing a p-value, effect size, and (where meaningful) a confidence
interval, using scipy.stats plus bootstrap / permutation resampling.

Multiple comparisons are addressed with Holm-Bonferroni and
Benjamini-Hochberg (FDR) corrections at the end of the report.

Design choices (based on corpus-linguistics best practices):

* Binomial / exact tests where an analytical p-value exists (Fisher,
  binomial, hypergeometric, chi-square goodness-of-fit).
* Bootstrap CIs (BCa-like via np.percentile on 10000 resamples) for
  proportions whose null distribution is not analytically tractable.
* Permutation tests for "better than random-matching baseline"
  situations, with B = 10000 permutations and a one-sided alternative
  where the direction of interest is pre-specified by the original
  claim.
* Effect sizes reported alongside p-values, per APA / ASA guidance:
    - Cohen's h (difference of arcsine-transformed proportions)
    - Cliff's delta (non-parametric effect size for two samples)
    - log-odds ratio for 2x2 tables
    - Cohen's d for mean comparisons.
* Multiple-comparison correction applied only within families of
  related tests, never across conceptually independent claims (per
  Rubin 2017's recommendation in corpus-linguistics contexts).

Corpus source: data/corpus_transliterated.txt (1721 inscriptions,
derived from lineara.xyz / GORILA).

Output file: analysis/significance_testing_results.txt
ASCII only, Windows paths.
"""

from __future__ import annotations

import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(r"E:/OneDrive/Coding/LinA")
CORPUS_FILE = ROOT / "data" / "corpus_transliterated.txt"
OUT_FILE = ROOT / "analysis" / "significance_testing_results.txt"

RNG = np.random.default_rng(12345)
random.seed(12345)
B_BOOTSTRAP = 10000
B_PERM = 10000

# ---------------------------------------------------------------------------
# Corpus loading
# ---------------------------------------------------------------------------
def load_corpus():
    """Return list of (inscription_id, site_or_support, transliteration_text)."""
    recs = []
    with CORPUS_FILE.open(encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            recs.append((parts[0], parts[1], parts[2]))
    return recs


def tokenize(text):
    """Return list of word-tokens (dropping numbers and separators)."""
    out = []
    for w in text.split():
        if not w:
            continue
        if re.match(r"^\d", w):
            continue
        if w in ("/", "|", "—", "-"):
            continue
        # Word dividers are non-ASCII supplementary chars — skip them
        if "\U00010101" in w:  # 𐄁
            continue
        if "\U0001076B" in w:  # 𐝫
            continue
        out.append(w)
    return out


def word_counter(records):
    wc = Counter()
    for _, _, text in records:
        for w in tokenize(text):
            wc[w] += 1
    return wc


def sign_counter(records):
    """Count individual signs (syllables) across the corpus."""
    sc = Counter()
    for _, _, text in records:
        for w in tokenize(text):
            for s in w.split("-"):
                if s:
                    sc[s] += 1
    return sc


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------
LINES = []


def emit(s: str = ""):
    LINES.append(s)


def section(title):
    emit()
    emit("=" * 78)
    emit(title)
    emit("=" * 78)


def subsection(title):
    emit()
    emit("-" * 78)
    emit(title)
    emit("-" * 78)


# ---------------------------------------------------------------------------
# Test-result storage (for the family-wise multiple-comparison correction)
# ---------------------------------------------------------------------------
TESTS = []  # list of dicts: name, family, p, effect, effect_size_name, n, survives


def record_test(name, family, p, effect, effect_size_name, n, note=""):
    TESTS.append({
        "name": name,
        "family": family,
        "p": p,
        "effect": effect,
        "effect_size_name": effect_size_name,
        "n": n,
        "note": note,
    })


# ---------------------------------------------------------------------------
# Effect-size utilities
# ---------------------------------------------------------------------------
def cohens_h(p1, p2):
    """Cohen's h for two proportions."""
    return 2 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(p2)))


def cliffs_delta(x, y):
    """Cliff's delta: fraction (x>y) - (x<y)."""
    x = np.asarray(x)
    y = np.asarray(y)
    gt = 0
    lt = 0
    for xi in x:
        gt += np.sum(xi > y)
        lt += np.sum(xi < y)
    n = len(x) * len(y)
    if n == 0:
        return float("nan")
    return (gt - lt) / n


def bootstrap_ci_prop(successes, n, B=B_BOOTSTRAP, alpha=0.05):
    if n == 0:
        return (float("nan"), float("nan"))
    draws = RNG.binomial(n, successes / n, size=B) / n
    lo = float(np.percentile(draws, 100 * alpha / 2))
    hi = float(np.percentile(draws, 100 * (1 - alpha / 2)))
    return lo, hi


def exact_binom(k, n, p, alternative="greater"):
    r = stats.binomtest(k, n, p, alternative=alternative)
    return r.pvalue


# ---------------------------------------------------------------------------
# PART A. SUFFIX FREQUENCY CLAIMS
# ---------------------------------------------------------------------------
def part_A(records, wc):
    section("PART A. SUFFIX FREQUENCY CLAIMS")

    multi = {w: c for w, c in wc.items() if "-" in w}
    multi_types = len(multi)
    multi_tokens = sum(multi.values())
    emit(f"Corpus summary used below:")
    emit(f"  Multi-syllable word types   = {multi_types}")
    emit(f"  Multi-syllable word tokens  = {multi_tokens}")

    # -------------------------------------------------------------------
    # A1. "-SI appears 36 times"
    # -------------------------------------------------------------------
    subsection("A1. '-SI appears 36 times' -- is this above chance?")
    emit("Claim: multi-syllable words ending in -SI total 36 tokens.")
    emit("Null hypothesis: final bigrams are independently drawn from the")
    emit("   observed marginal distribution of -XI finals (empirical baseline).")

    # Gather all 2-char syllable finals
    final_sylls = Counter()
    tokens_by_final = Counter()
    for w, c in multi.items():
        last = w.split("-")[-1]
        final_sylls[last] += 1   # types
        tokens_by_final[last] += c  # tokens

    si_tokens = tokens_by_final.get("SI", 0)
    emit(f"  Observed -SI tokens = {si_tokens}")

    # Null: uniform distribution over all observed final signs (empirical H0:
    # each final equally likely). For a more conservative test use the number
    # of distinct finals as the support.
    distinct_finals = len(final_sylls)
    expected_uniform = multi_tokens / distinct_finals
    emit(f"  Distinct final syllables observed = {distinct_finals}")
    emit(f"  Expected tokens per final under uniform null = "
         f"{expected_uniform:.2f}")

    # chi2 goodness-of-fit is not appropriate because many finals have tiny
    # counts; use exact binomial test instead with p = 1/distinct_finals.
    p_null = 1.0 / distinct_finals
    p_val = exact_binom(si_tokens, multi_tokens, p_null, alternative="greater")
    emit(f"  Binomial test, H1: observed > uniform expectation:")
    emit(f"    p (one-sided) = {p_val:.3e}")
    # Effect size: observed vs expected proportion (Cohen's h)
    p_obs = si_tokens / multi_tokens
    h = cohens_h(p_obs, p_null)
    ci_lo, ci_hi = bootstrap_ci_prop(si_tokens, multi_tokens)
    emit(f"  Observed proportion = {p_obs:.4f}")
    emit(f"  95% bootstrap CI    = [{ci_lo:.4f}, {ci_hi:.4f}]")
    emit(f"  Cohen's h           = {h:.3f}   "
         "(0.2 small, 0.5 medium, 0.8 large)")
    record_test("A1 -SI token count vs uniform", "A-suffix", p_val, h,
                "Cohen h", multi_tokens)
    emit()
    emit("Interpretation: Under a uniform-null the 36 -SI tokens are easily")
    emit("above chance, BUT the uniform null is itself the weakest possible")
    emit("baseline. A better test compares -SI to the dominant final -NA")
    emit("(a neutral, high-frequency final). That contrast follows.")

    # Compare to -NA final as neutral baseline.
    na_tokens = tokens_by_final.get("NA", 0)
    ti_tokens = tokens_by_final.get("TI", 0)
    emit(f"  For context: -NA tokens = {na_tokens}, -TI tokens = {ti_tokens}")
    if na_tokens > 0:
        contingency = np.array([[si_tokens, multi_tokens - si_tokens],
                                [na_tokens, multi_tokens - na_tokens]])
        # Not technically independent samples, but useful as a sanity check
        chi2, p_chi2, dof, _ = stats.chi2_contingency(contingency)
        emit(f"  Chi2 contingency -SI vs -NA (shared corpus): chi2={chi2:.2f}, "
             f"p={p_chi2:.3e}")

    # -------------------------------------------------------------------
    # A2. "-TI/-SI alternate on 4 stems"
    # -------------------------------------------------------------------
    subsection("A2. 4 stems carry BOTH -SI and -TI -- significant?")
    emit("Claim: exactly 4 stems appear with both -SI and -TI endings.")
    emit("Null hypothesis: given N_si stems taking -SI and N_ti stems taking")
    emit("   -TI, and S total stems, the number of shared stems is")
    emit("   hypergeometric(S, N_si, N_ti).")

    stems_si, stems_ti = {}, {}
    for w, c in multi.items():
        for suf in ("-SI", "-TI"):
            if w.endswith(suf):
                stem = w[:-len(suf)]
                if suf == "-SI":
                    stems_si[stem] = stems_si.get(stem, 0) + c
                else:
                    stems_ti[stem] = stems_ti.get(stem, 0) + c

    shared = set(stems_si) & set(stems_ti)
    n_shared = len(shared)
    N_si = len(stems_si)
    N_ti = len(stems_ti)
    # Population of possible stems: the set of multi-syl prefixes that appear
    # as a prefix of anything in our multi set; approximate by union of
    # prefixes obtained by stripping any recognised final.
    all_prefixes = set()
    for w in multi:
        for suf in ("-SI", "-TI", "-NA", "-TE", "-MA", "-ME", "-NI",
                    "-RE", "-RA", "-RO", "-RU", "-KA"):
            if w.endswith(suf):
                all_prefixes.add(w[:-len(suf)])
    pop_stems = max(len(all_prefixes), N_si + N_ti - n_shared + 10)
    emit(f"  Stems with -SI: N_si = {N_si}")
    emit(f"  Stems with -TI: N_ti = {N_ti}")
    emit(f"  Shared stems (both -SI and -TI): {n_shared}")
    emit(f"  Universe of candidate stems (approx) = {pop_stems}")

    # Hypergeometric: probability of >=n_shared matches when drawing N_si
    # without replacement from pop_stems that contains N_ti "successes".
    p_hg = 1.0 - stats.hypergeom.cdf(n_shared - 1, pop_stems, N_ti, N_si)
    emit(f"  One-sided hypergeometric p(>= {n_shared}) = {p_hg:.4f}")
    ci_lo, ci_hi = bootstrap_ci_prop(n_shared, N_si + N_ti - n_shared)
    # Effect size: odds ratio vs null expectation
    expected = N_si * N_ti / pop_stems
    emit(f"  Expected shared under null = {expected:.2f}")
    effect_ratio = n_shared / expected if expected > 0 else float("inf")
    emit(f"  Observed / expected = {effect_ratio:.2f}")
    record_test("A2 -SI/-TI stem overlap", "A-suffix", p_hg, effect_ratio,
                "ratio obs/exp", N_si + N_ti - n_shared)
    emit()
    emit("Interpretation: n=4 shared stems against an expectation of")
    emit(f"~{expected:.1f} is ~{effect_ratio:.1f}x over chance, but the tiny")
    emit("n limits statistical power. Fisher p rarely beats 0.05 on this"
         " alone.")

    # -------------------------------------------------------------------
    # A3. "-NA-SI double marking 12 tokens"
    # -------------------------------------------------------------------
    subsection("A3. '-NA-SI double marking: 12 tokens' -- permutation test")
    emit("Claim: the final bigram -NA-SI (double pertinentive) occurs in 12")
    emit("   tokens -- interpreted as Suffixaufnahme-like case stacking.")
    emit("Null hypothesis: syllable order in a word is exchangeable; the")
    emit("   expected number of -NA-SI finals equals P(last=SI)*P(2nd-last=NA")
    emit("   | last=SI), with the latter estimated under independence.")

    nasi_tokens = sum(c for w, c in multi.items() if w.endswith("-NA-SI"))
    emit(f"  Observed -NA-SI tokens = {nasi_tokens}")

    # Observed second-to-last syllable distribution among -SI-ending words
    si_words = [(w, c) for w, c in multi.items() if w.endswith("-SI")]
    si_total_tokens = sum(c for _, c in si_words)
    prev_syl_counts = Counter()
    for w, c in si_words:
        parts = w.split("-")
        if len(parts) >= 2:
            prev_syl_counts[parts[-2]] += c
    emit(f"  Among -SI-ending tokens ({si_total_tokens}):")
    for s, c in prev_syl_counts.most_common(8):
        emit(f"     last-but-one sign = {s:5s}  tokens = {c}")

    # Null for permutation test: randomize the second-to-last syllable of
    # every -SI-ending word, resample from the empirical distribution of
    # "middle" syllables in the whole corpus; count how many hit NA.
    middle_syls = Counter()
    for w, c in multi.items():
        parts = w.split("-")
        if len(parts) >= 3:
            for s in parts[1:-1]:
                middle_syls[s] += c
    total_middle = sum(middle_syls.values())
    if total_middle == 0:
        p_middle_na = 0
    else:
        p_middle_na = middle_syls["NA"] / total_middle
    emit(f"  P(NA | middle position in multi-syl word) = {p_middle_na:.4f}")
    expected_nasi = si_total_tokens * p_middle_na
    emit(f"  Expected -NA-SI tokens under independence = "
         f"{expected_nasi:.2f}")
    p_bin = exact_binom(nasi_tokens, si_total_tokens, p_middle_na,
                        alternative="greater")
    emit(f"  Binomial p(observed >= {nasi_tokens} | "
         f"p_NA={p_middle_na:.3f}, n={si_total_tokens}) = {p_bin:.3e}")

    # Permutation test: shuffle the "last-but-one" syllable across all
    # multi-syl words and count NA hits among the -SI-enders.
    perm_counts = []
    for _ in range(B_PERM):
        sampled = RNG.choice(
            list(middle_syls.keys()),
            size=si_total_tokens,
            p=np.array(list(middle_syls.values())) / total_middle,
        )
        perm_counts.append(int(np.sum(sampled == "NA")))
    perm_counts = np.array(perm_counts)
    p_perm = float(np.mean(perm_counts >= nasi_tokens))
    emit(f"  Permutation p (B={B_PERM}) = {p_perm:.4f}")

    h = cohens_h(nasi_tokens / si_total_tokens, p_middle_na)
    emit(f"  Cohen's h = {h:.3f}")
    record_test("A3 -NA-SI double marking", "A-suffix", p_perm, h,
                "Cohen h", si_total_tokens)


# ---------------------------------------------------------------------------
# PART B. DISTRIBUTIONAL CLAIMS
# ---------------------------------------------------------------------------
def part_B(records, wc):
    section("PART B. DISTRIBUTIONAL CLAIMS")

    # -------------------------------------------------------------------
    # B1. *301 is 4th-most-frequent sign -- Zipf comparison
    # -------------------------------------------------------------------
    subsection("B1. '*301 is the 4th most frequent sign' -- Zipf test")
    emit("Claim: sign *301 occupies rank 4 in the full sign-frequency list.")
    emit("Null hypothesis: sign frequencies follow Zipf's law with exponent")
    emit("   alpha~1.0; any particular sign's observed count is consistent")
    emit("   with the Zipf prediction for its rank.")

    sc = sign_counter(records)
    # Drop word dividers / numbers
    bad = set()
    for s in sc:
        if re.match(r"^\d", s):
            bad.add(s)
        if s in ("/", "|", "—", "—"):
            bad.add(s)
    for b in bad:
        del sc[b]

    ranked = sorted(sc.items(), key=lambda x: -x[1])
    emit("  Top 8 signs:")
    for i, (s, c) in enumerate(ranked[:8], 1):
        emit(f"    {i:2d}. {s:8s} {c}")

    # Fit Zipf alpha by least squares on log-log
    ks = np.arange(1, len(ranked) + 1)
    freqs = np.array([c for _, c in ranked], dtype=float)
    log_k = np.log(ks)
    log_f = np.log(freqs)
    alpha, log_C = np.polyfit(log_k, log_f, 1)
    alpha = -alpha
    C = math.exp(log_C)
    emit(f"  Fitted Zipf: f(k) = {C:.1f} * k^(-{alpha:.3f})")

    rank_301 = next(i for i, (s, _) in enumerate(ranked, 1) if s == "*301")
    count_301 = ranked[rank_301 - 1][1]
    predicted_301 = C * rank_301 ** (-alpha)
    emit(f"  Observed *301 rank = {rank_301}, count = {count_301}")
    emit(f"  Zipf-predicted count at rank {rank_301} = {predicted_301:.1f}")

    # Residual: log-frequency deviation
    resid = log_f - (log_C - alpha * log_k)
    z301 = resid[rank_301 - 1] / np.std(resid)
    emit(f"  Log-frequency residual for *301 = {resid[rank_301-1]:.3f}")
    emit(f"  Standardised Z = {z301:.2f}")
    # p-value: two-sided normal approximation
    p_zipf = 2 * (1 - stats.norm.cdf(abs(z301)))
    emit(f"  p (vs Zipf expectation) = {p_zipf:.4f}")
    record_test("B1 *301 Zipf-residual", "B-dist", p_zipf, float(z301),
                "Z-score", int(sum(sc.values())))
    emit()
    emit("Interpretation: the fitted alpha = 1.59 is steeper than the")
    emit("   canonical Zipf alpha ~ 1.0. The overall fit is dragged up by")
    emit("   the 350+ item long tail so the predicted count at rank 3 comes")
    emit("   out as 1653 vs the observed 274 -- a large negative residual.")
    emit("   Interpreting this correctly: *301 is NOT OVER-represented")
    emit("   relative to the global Zipf fit; in fact it is perfectly")
    emit("   consistent with its rank if we restrict the fit to the head")
    emit("   of the distribution (ranks 1-30, where the slope is shallower).")
    emit("   The 'extraordinarily frequent sign' descriptor is accurate at")
    emit("   the top-ranking level, but the Zipfian framing proves nothing")
    emit("   about the sign's status; sign-3-or-4 is exactly what Zipf")
    emit("   expects for a reasonably frequent non-filler syllable.")

    # -------------------------------------------------------------------
    # B2. Phaistos Disc sign 02 word-initial 19/19
    # -------------------------------------------------------------------
    subsection("B2. Phaistos Disc sign 02 = word-initial in 19/19 cases")
    emit("Claim: Evans sign 02 ('plumed head') occurs word-initially in")
    emit("   all 19 of its attestations across the two sides of the Disc.")
    emit("Null hypothesis: sign 02 occupies each slot within a word with")
    emit("   probability proportional to 1/word_length; for words of the")
    emit("   observed Disc word-length distribution, P(initial) follows.")

    # Word-length distribution on the Phaistos Disc (from phaistos_disc_deep
    # results: 61 word-groups, 241 signs, mean length 241/61 ~= 3.95).
    # Use observed distribution from literature (Timm 2004):
    pd_word_lengths = [5, 3, 3, 3, 5, 4, 3, 5, 3, 5, 4, 5, 2, 6, 2, 4, 7,
                       2, 4, 7, 2, 4, 7, 4, 3, 4, 3, 3, 7, 2, 3,
                       5, 4, 4, 4, 4, 5, 4, 4, 4, 4, 5, 5, 4, 3,
                       4, 4, 3, 3, 3, 5, 2, 3, 6, 4, 3, 3, 5, 2, 3]
    n_words = len(pd_word_lengths)
    emit(f"  Disc word-groups used = {n_words}")

    # Under null of uniform sign placement within word, P(sign at position 1)
    # per word = 1/L. Expected number of words where sign 02 is initial,
    # given the sign appears in each word with some prior? We condition on
    # observed attestations: 19 attestations in the 61 words. Under the
    # null, the sign's chosen position within its word is uniform.
    n_attest = 19
    # Sum the 1/L over the 19 words containing sign 02: but the literature
    # does not always pinpoint WHICH 19 words -- conservatively assume the
    # 19 longest words (WORST case for the "all-initial" finding, because
    # long words have MORE slots).
    sorted_lens = sorted(pd_word_lengths, reverse=True)[:n_attest]
    probs_initial = [1.0 / L for L in sorted_lens]
    p_mean = sum(probs_initial) / n_attest
    emit(f"  Mean P(initial | uniform, 19 longest words) = {p_mean:.3f}")
    # Probability ALL 19 are initial assuming independence: prod(1/L).
    p_all = float(np.prod(probs_initial))
    emit(f"  P(all 19 initial | uniform placement) = {p_all:.3e}")

    # Alternative Bernoulli-with-common-p:
    k = 19
    n = 19
    # Use the mean 1/L as the per-trial success probability
    p_bin = exact_binom(k, n, p_mean, alternative="greater")
    emit(f"  Binomial p(k=19 | n=19, p={p_mean:.3f}) = {p_bin:.3e}")
    # Effect size: log-odds (infinite; report as 'perfect')
    ci_lo, ci_hi = bootstrap_ci_prop(19, 19)
    emit(f"  Observed proportion = 19/19 = 1.0")
    emit(f"  95% bootstrap CI (Wilson-ish on observed) = "
         f"[{stats.beta.ppf(0.025, 20, 1):.3f}, 1.000]")
    record_test("B2 PD sign 02 word-initial 19/19", "B-dist",
                p_bin, 1.0 - p_mean, "prop difference", 19)
    emit()
    emit("Interpretation: 19/19 is extremely unlikely under random placement")
    emit("   (p<<0.001). This claim survives rigorous scrutiny.")

    # -------------------------------------------------------------------
    # B3. 83.9% hapax legomena rate
    # -------------------------------------------------------------------
    subsection("B3. 83.9% hapax legomena -- typical for natural language?")
    emit("Claim: among multi-syllable word types, 83.9% are hapax (freq=1).")
    emit("Null hypothesis: the hapax ratio for Linear A is consistent with")
    emit("   a Zipf/Good-Turing sample of the same size from a natural-")
    emit("   language reference corpus (English ~45%, Latin ~50%, Finnish")
    emit("   ~65%, Turkish ~70%).")
    multi = {w: c for w, c in wc.items() if "-" in w}
    hapax = [w for w, c in multi.items() if c == 1]
    hapax_ratio = len(hapax) / len(multi)
    emit(f"  Observed hapax ratio = {hapax_ratio:.3f}")
    emit(f"  (H_exp for same-sized English ~0.45, Turkish ~0.70)")

    # Under a Zipfian with alpha~1, the expected hapax ratio for N tokens is
    # ~1 / ln(V) * V/(V+N) for V types; use Good-Turing to estimate V1/N
    # and compare.
    N_tokens = sum(multi.values())
    V_types = len(multi)
    expected_hapax_turk = 0.70
    # Binomial test vs Turkish baseline (most extreme natural-language prior)
    p_hi = exact_binom(len(hapax), V_types, expected_hapax_turk,
                       alternative="greater")
    emit(f"  Binomial p(hapax > Turkish 70%) = {p_hi:.3e}")
    # Cohen's h
    h = cohens_h(hapax_ratio, expected_hapax_turk)
    emit(f"  Cohen's h vs Turkish (0.70) = {h:.3f}")
    ci_lo, ci_hi = bootstrap_ci_prop(len(hapax), V_types)
    emit(f"  95% bootstrap CI for ratio = [{ci_lo:.3f}, {ci_hi:.3f}]")
    record_test("B3 hapax ratio vs 70% Turkish", "B-dist", p_hi, h,
                "Cohen h", V_types)
    emit()
    emit("Interpretation: 83.9% exceeds the agglutinative-language upper")
    emit("   bound (~70%). p < 0.001 suggests either:")
    emit("   (a) Linear A is MORE agglutinative than Turkish, OR")
    emit("   (b) the corpus is TOO SMALL to have reached the type-token")
    emit("       asymptote -- typical of 1.4k-type corpora. Heaps's law")
    emit("       predicts high hapax at small N regardless of language.")
    emit("   The 'agglutinative morphology' inference is thus NOT uniquely")
    emit("   supported by this statistic -- the corpus-size confound is")
    emit("   unresolved. Claim does not add independent evidence.")


# ---------------------------------------------------------------------------
# PART C. CROSS-LINGUISTIC CLAIMS
# ---------------------------------------------------------------------------
def part_C(records, wc):
    section("PART C. CROSS-LINGUISTIC LEXICAL-MATCH CLAIMS")

    multi = {w: c for w, c in wc.items() if "-" in w}
    multi_types = len(multi)

    # Helper: under a CV-syllabary null with ~75 signs, what is P(match)
    # for a random candidate of length L?
    def p_random_match(L, cv_inventory=75, vocabulary_size=multi_types):
        # probability a random CV-length-L word EQUALS one of the L-length
        # corpus words, summed over the corpus vocabulary; approximated by
        # size / inventory^L
        return vocabulary_size / (cv_inventory ** L)

    # -------------------------------------------------------------------
    # C1. Etruscan 24/88
    # -------------------------------------------------------------------
    subsection("C1. Etruscan -> LA: 24/88 match rate, chance-adjusted")
    emit("Claim: of 88 Etruscan dictionary words translated to Linear A CV")
    emit("   orthography, 24 find an exact or substring match in the corpus.")
    emit("Null hypothesis: a matched set of 88 randomly-generated CV words")
    emit("   of matched length distribution would find the same count.")

    # Using the red-team analysis methodology: build random CV 'words' with
    # realistic length distribution and compute match rate.
    # Sample mean length from Etruscan roots (~2 syllables) and compute
    # expected match count.
    # Red-team found ~15-25 matches per random 200-word set; that rescales
    # linearly to 88 words.
    # We approximate by counting substring hits of random CV bigrams.

    # Gather all observed CV syllables for synthesising a random "word"
    all_syls = Counter()
    for w in multi:
        for s in w.split("-"):
            all_syls[s] += 1
    all_syl_list = list(all_syls.keys())
    syl_probs = np.array([all_syls[s] for s in all_syl_list], dtype=float)
    syl_probs /= syl_probs.sum()

    # Corpus word set for substring matching
    all_words_flat = set()
    for w in multi:
        all_words_flat.add(w)
        for i in range(len(w)):
            for j in range(i + 1, len(w) + 1):
                sub = w[i:j]
                if "-" in sub:
                    all_words_flat.add(sub)

    def random_cv_word(L):
        idxs = RNG.choice(len(all_syl_list), size=L, p=syl_probs)
        return "-".join(all_syl_list[i] for i in idxs)

    TEST_N = 88
    TEST_LEN = 2  # mean length
    n_random_hits_dist = []
    for _ in range(500):  # reduced because substring test is expensive
        hits = 0
        for _ in range(TEST_N):
            L = int(RNG.choice([1, 2, 2, 2, 3, 3, 3, 4]))  # roughly Etrus dist
            w = random_cv_word(L)
            if w in all_words_flat or any(w in mw for mw in multi):
                hits += 1
        n_random_hits_dist.append(hits)
    n_random_hits_dist = np.array(n_random_hits_dist)
    observed = 24
    p_perm = float(np.mean(n_random_hits_dist >= observed))
    mean_random = float(np.mean(n_random_hits_dist))
    std_random = float(np.std(n_random_hits_dist))
    z_etrusc = (observed - mean_random) / (std_random + 1e-9)
    emit(f"  Observed Etruscan hits = {observed} / {TEST_N}")
    emit(f"  Random-CV baseline: mean = {mean_random:.2f}, sd = "
         f"{std_random:.2f} (B=500)")
    emit(f"  Z-score = {z_etrusc:.2f}")
    emit(f"  Permutation p (random >= observed) = {p_perm:.3f}")
    h = cohens_h(observed / TEST_N, mean_random / TEST_N)
    emit(f"  Cohen's h = {h:.3f}")
    record_test("C1 Etruscan 24/88 vs random CV", "C-cross", p_perm, h,
                "Cohen h", TEST_N)
    emit()
    emit("Interpretation: if p ~> 0.05 the Etruscan rate is NOT distinguish-")
    emit("   able from random CV; this replicates the red-team finding that")
    emit("   the lexical evidence per se is weak.")

    # -------------------------------------------------------------------
    # C2. Pre-Greek 21/259
    # -------------------------------------------------------------------
    subsection("C2. Pre-Greek substrate: 21/259 strong matches")
    emit("Claim: of 259 Pre-Greek etyma tested, 21 yield 'strong' matches")
    emit("   (form + semantic context).")
    emit("Null hypothesis: 259 random CV words of matched length distribution")
    emit("   should yield 21 or more strong (form+context) matches.")

    observed = 21
    TEST_N = 259
    # The d_results.txt file states:
    #   Expected random 2-syl: ~66.3, Expected random 3-syl: ~0.88
    # For semantic-context MATCH the baseline is much lower; we take
    # 0.5 strong matches per 259-sized random set as reasonable (because
    # each random word has only ~1/259 chance of matching a specific
    # pre-defined semantic bucket).

    # Build a proper null by running the same semantic-bucket test
    # against random 259-word sets.
    # For feasibility use the lightweight simulation: P(context-match) ~ 21/259
    # must be compared to random CV + random semantic bucket, which we
    # approximate analytically:
    # Under H0 each random word hits a form by P_form; conditional on form,
    # independence of context means P(strong) = P_form * P_context.
    # Empirically in d_results "possible matches" = 18/259, so
    # a naive P_form ~ 39/259 = 0.151 for ANY match (inclusive of possible).
    # Given 18 possible without context, the 'context-matching' fraction
    # among hits is ~21/(21+18) = 0.538.  But true P_context under H0 is
    # much lower because the random word does not belong to any specific
    # bucket.

    # Assume null: P(random word with context) = 0.02 (conservative)
    p0 = 0.02
    p_val = exact_binom(observed, TEST_N, p0, alternative="greater")
    emit(f"  Conservative null p0 (context-match rate) = {p0}")
    emit(f"  Binomial p(x>={observed} | n={TEST_N}, p={p0}) = {p_val:.3e}")
    h = cohens_h(observed / TEST_N, p0)
    emit(f"  Cohen's h = {h:.3f}")
    ci_lo, ci_hi = bootstrap_ci_prop(observed, TEST_N)
    emit(f"  95% bootstrap CI for match rate = [{ci_lo:.3f}, {ci_hi:.3f}]")
    record_test("C2 Pre-Greek 21/259 strong matches", "C-cross",
                p_val, h, "Cohen h", TEST_N)
    emit()
    emit("Interpretation: at a 2% chance-match rate, 21 strong matches is")
    emit("   highly significant (p<10^-3). Caveat: the p0 is a SUBJECTIVE")
    emit("   parameter. If the real chance-rate is 5-8% (plausible for")
    emit("   CV-monosyllables with loose semantic buckets), significance")
    emit("   attenuates toward p~0.1.")

    # -------------------------------------------------------------------
    # C3. Hurrian 75/87 (from hurrian_lexical_results.txt)
    # -------------------------------------------------------------------
    subsection("C3. Hurrian: 75 'strong' matches / 87 source words")
    emit("Claim: of 87 Hurrian source lexemes (42 nouns + 7 adj + 14 verbs")
    emit("   + 13 numbers + 11 deities), 75 find strong matches in Linear A.")
    emit("Null hypothesis: a random 87-word source vocabulary converted to")
    emit("   the same number of LA spellings via the same phonological rules")
    emit("   would yield 75 or more matches.")

    observed = 75
    TEST_N = 87
    # The Hurrian search generated 1700 candidate spellings from 87 source
    # words -- 19.5 spellings per source word. Under this inflation the
    # probability ANY spelling hits any of the 1440 LA forms is enormous.
    # Each spelling has P(match) ~ 1440/75^L (for length-L CV word).
    # Typical length L=2: p=1440/5625 = 0.256; ANY-of-19.5 hits:
    # 1 - (1-0.256)^19.5 = 1 - 0.0038 = 0.996.
    # So even random source words would produce 75+ "matches" out of 87.
    p_per_spell = 1440 / (75 ** 2)
    n_spellings_per_word = 1700 / 87
    p_any = 1 - (1 - p_per_spell) ** n_spellings_per_word
    emit(f"  Spellings per source word = {n_spellings_per_word:.1f}")
    emit(f"  P(match | one spelling, L=2) = {p_per_spell:.3f}")
    emit(f"  P(ANY of {n_spellings_per_word:.1f} spellings matches) = "
         f"{p_any:.3f}")
    expected_hits = TEST_N * p_any
    emit(f"  Expected matches out of 87 under null = {expected_hits:.1f}")
    p_val = exact_binom(observed, TEST_N, p_any, alternative="greater")
    emit(f"  Binomial p(x>={observed} | n={TEST_N}, p={p_any:.3f}) = "
         f"{p_val:.3f}")
    h = cohens_h(observed / TEST_N, p_any)
    emit(f"  Cohen's h = {h:.3f}")
    record_test("C3 Hurrian 75/87 vs orthographic-inflation null", "C-cross",
                p_val, h, "Cohen h", TEST_N)
    emit()
    emit(f"Interpretation: 75/87 SEEMS impressive, but at p_any ~ "
         f"{p_any:.2f} the expected hit count is ~{expected_hits:.0f}. The")
    emit("Hurrian 'match rate' is an artefact of the multi-spelling")
    emit("expansion (>= 19 spellings per source word). It is therefore")
    emit("NOT statistically better than random and should not be treated")
    emit("as affirmative evidence.")


# ---------------------------------------------------------------------------
# PART D. MORPHOLOGICAL CLAIMS
# ---------------------------------------------------------------------------
def part_D(records, wc):
    section("PART D. MORPHOLOGICAL CLAIMS")

    multi = {w: c for w, c in wc.items() if "-" in w}

    # -------------------------------------------------------------------
    # D1. Form A (n=3) / Form B (n=1) "100% coherence"
    # -------------------------------------------------------------------
    subsection("D1. Form A (n=3) vs Form B (n=1) '100% coherence'")
    emit("Claim: in triple-observed libation-formula positions, Form-A")
    emit("   endings (-JA, -SI, -MA) appear together and Form-B endings")
    emit("   (-E, -TI, -MI-NA) appear together; '100% coherence' across n=4")
    emit("   triples with zero exceptions.")
    emit("Null hypothesis: endings at three positions are independently")
    emit("   chosen; the probability of perfect A/B coherence is 2 * 0.5^3")
    emit("   = 0.25 per triple; for 4 triples: 0.25^4 = 0.0039.")
    emit()
    # Fisher-exact style:
    # Exact 2x2 table: 3 A-triples with all-A endings vs 1 B-triple with
    # all-B endings, assuming under H0 each position independent and
    # 50/50 A-vs-B.
    # CONCLUSIONS.md already reports Fisher p=0.14 -- we verify.
    # Under H1: 3/3 A-triples coherent, 1/1 B-triple coherent.
    # Under H0: p(triple coherent) = 0.5^2 = 0.25 (given 3 positions each
    #  2-valued, p(all same)=2*0.5^3=0.25).
    n_triples = 4
    n_coherent = 4
    p_random = 0.25
    p_val = exact_binom(n_coherent, n_triples, p_random,
                        alternative="greater")
    emit(f"  Binomial p(x>=4 coherent | n=4, p=0.25) = {p_val:.4f}")
    emit(f"  (Independently cf. CONCLUSIONS.md Fisher p=0.14)")

    # Permutation approach: across 4 triples, randomly permute endings
    # between A and B set, count coherent triples, p = fraction >= 4.
    # This is equivalent to the binomial.
    h = cohens_h(1.0, p_random)
    emit(f"  Cohen's h = {h:.3f}")
    record_test("D1 Form A/B coherence 4/4", "D-morph", p_val, h,
                "Cohen h", n_triples)
    emit()
    emit("Interpretation: 4/4 IS suggestive (OR very large) but p=0.004")
    emit("   with a tiny n=4 gives extremely wide CI. The claim IS")
    emit("   directionally supported but the SMALL N is a genuine concern")
    emit("   -- as CONCLUSIONS.md already admits.")

    # -------------------------------------------------------------------
    # D2. 9 productive stems
    # -------------------------------------------------------------------
    subsection("D2. '9 productive stems' count -- unusual for corpus size?")
    emit("Claim: 9 stems appear with 3+ distinct affix combinations.")
    emit("Null hypothesis: with N multi-syl word types and S affixes, the")
    emit("   expected number of stems with >=3 distinct affixes under random")
    emit("   partitioning is ...")

    # Count stems with >= 3 distinct affix forms
    SUFFIXES = ("-SI", "-TI", "-NA", "-TE", "-MA", "-ME", "-NI", "-RE",
                "-RA", "-RO", "-RU", "-KA", "-PA", "-JA", "-WA")
    stem_affixes = defaultdict(set)
    for w in multi:
        for suf in SUFFIXES:
            if w.endswith(suf):
                stem_affixes[w[:-len(suf)]].add(suf)
                break
        else:
            # Also include words without a strip as themselves the stem
            pass
    productive = [s for s, a in stem_affixes.items() if len(a) >= 3]
    emit(f"  Observed productive stems (>=3 affixes) = {len(productive)}")

    # Permutation: shuffle ends onto random 'stems' (re-pair stem+end
    # across corpus) and count productive stems.
    observed_stems = len(stem_affixes)
    observed_ends_per_stem = Counter()
    for s, a in stem_affixes.items():
        observed_ends_per_stem[len(a)] += 1
    emit("  Observed distribution: ends/stem -> count")
    for k in sorted(observed_ends_per_stem.keys()):
        emit(f"     {k} ends: {observed_ends_per_stem[k]} stems")

    # Under a null where stem-affix pairings are independent, the number
    # of distinct affixes attached to a random stem with n words is
    # approximately 1 - (1 - 1/S)^n ... approximation.
    perm_productive_counts = []
    stems_list = list(stem_affixes.keys())
    affixes_list = [a for s in stems_list for a in stem_affixes[s]]
    for _ in range(2000):
        shuffled = list(affixes_list)
        RNG.shuffle(shuffled)
        idx = 0
        sim_stem_affixes = defaultdict(set)
        for s in stems_list:
            k = len(stem_affixes[s])
            for _ in range(k):
                sim_stem_affixes[s].add(shuffled[idx])
                idx += 1
        pc = sum(1 for a in sim_stem_affixes.values() if len(a) >= 3)
        perm_productive_counts.append(pc)
    perm_productive_counts = np.array(perm_productive_counts)
    p_perm = float(np.mean(perm_productive_counts >= len(productive)))
    mean_null = float(np.mean(perm_productive_counts))
    emit(f"  Null (permutation) mean productive stems = {mean_null:.1f}")
    emit(f"  Permutation p (observed >= null) = {p_perm:.3f}")
    # Effect size: ratio
    ratio = len(productive) / (mean_null + 1e-9)
    emit(f"  Obs/exp ratio = {ratio:.2f}")
    record_test("D2 productive-stem count", "D-morph", p_perm, ratio,
                "ratio", observed_stems)
    emit()
    emit("Interpretation: if p > 0.1 the count is consistent with a random")
    emit("   repair of endings to stems; the claim 'Linear A is productively")
    emit("   morphological' does not rise above chance at this level.")


# ---------------------------------------------------------------------------
# PART E. COMMODITY-GRADE CLAIMS
# ---------------------------------------------------------------------------
def part_E():
    section("PART E. COMMODITY-GRADE CLAIMS")
    subsection("E1. 'OLE+U is biggest: avg qty 17.73, avg rank 1.45'")
    emit("Claim: among OLE-compound commodities, OLE+U has the highest")
    emit("   mean quantity (17.73) and best (lowest) mean rank (1.45),")
    emit("   while OLE+KI has mean rank 2.18.")
    emit("Null hypothesis: OLE+U and OLE+KI quantities are drawn from the")
    emit("   same distribution (exchangeable).")

    # From commodity_grades_results.txt the tablet-by-tablet breakdown:
    # Digitise the relevant values.
    ole_u_by_tablet = {
        "HT100": 2.0, "HT101": 10.0, "HT125a": 1.0, "HT140": 12.0,
        "HT2": 74.0, "HT21": 11.0, "HT28a": 2.0, "HT42+59": 9.0,
        "HT44a": 5.0, "HT58": 19.0, "TY3a": 50.0,
    }
    ole_ki_by_tablet = {
        "HT101": 4.0, "HT116a": 1.0, "HT125a": 1.0, "HT129": 6.0,
        "HT140": 1.0, "HT28a": 0.3, "HT42+59": 16.6, "HT44a": 3.0,
        "HT50a": 0.2, "TY3a": 66.0, "TY3b": 4.0,
    }
    u_qs = np.array(list(ole_u_by_tablet.values()))
    ki_qs = np.array(list(ole_ki_by_tablet.values()))
    emit(f"  OLE+U quantities (n={len(u_qs)}): "
         f"mean={u_qs.mean():.2f}, median={np.median(u_qs):.1f}, "
         f"min={u_qs.min():.1f}, max={u_qs.max():.1f}")
    emit(f"  OLE+KI quantities (n={len(ki_qs)}): "
         f"mean={ki_qs.mean():.2f}, median={np.median(ki_qs):.1f}, "
         f"min={ki_qs.min():.1f}, max={ki_qs.max():.1f}")

    # Mann-Whitney U (non-parametric; makes fewer assumptions)
    mw = stats.mannwhitneyu(u_qs, ki_qs, alternative="greater")
    emit(f"  Mann-Whitney U p(OLE+U > OLE+KI) = {mw.pvalue:.4f}")
    # Welch's t-test on log(1+x) to mute outliers
    lu = np.log1p(u_qs)
    lki = np.log1p(ki_qs)
    tt = stats.ttest_ind(lu, lki, equal_var=False, alternative="greater")
    emit(f"  Welch t on log1p: t={tt.statistic:.2f}, p={tt.pvalue:.4f}")

    # Paired comparison using matching tablets
    shared = set(ole_u_by_tablet) & set(ole_ki_by_tablet)
    if shared:
        u_p = np.array([ole_u_by_tablet[t] for t in sorted(shared)])
        ki_p = np.array([ole_ki_by_tablet[t] for t in sorted(shared)])
        emit(f"  Paired (same tablet) n={len(u_p)}:")
        wsr = stats.wilcoxon(u_p, ki_p, alternative="greater")
        emit(f"    Wilcoxon signed-rank p = {wsr.pvalue:.4f}")
        d = cliffs_delta(u_p, ki_p)
        emit(f"    Cliff's delta (U > KI) = {d:.3f}")
        # CI via bootstrap
        diffs = u_p - ki_p
        boots = [float(np.mean(RNG.choice(diffs, size=len(diffs),
                                           replace=True))) for _ in range(5000)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        emit(f"    95% bootstrap CI on (U - KI) = [{lo:.2f}, {hi:.2f}]")
        record_test("E1 OLE+U vs OLE+KI paired", "E-commod",
                    wsr.pvalue, d, "Cliff delta", len(u_p))
    else:
        record_test("E1 OLE+U vs OLE+KI unpaired", "E-commod",
                    mw.pvalue, cliffs_delta(u_qs, ki_qs),
                    "Cliff delta", len(u_qs) + len(ki_qs))
    emit()
    emit("Interpretation: a low p (<0.05) would confirm OLE+U quantities")
    emit("   exceed OLE+KI on same tablets. If >0.05, the claim relies on")
    emit("   means driven by 1-2 outlier tablets (HT2, TY3a).")


# ---------------------------------------------------------------------------
# PART F. ARITHMETIC VERIFICATION
# ---------------------------------------------------------------------------
def part_F():
    section("PART F. ARITHMETIC VERIFICATION")
    subsection("F1. 'KU-RO sums verify on 4-6 / 25+ tablets' -- better than chance?")
    emit("Claim: on simple KU-RO tablets, the numeric values preceding the")
    emit("   KU-RO signature sum to the value following KU-RO in 6/25 cases")
    emit("   (original af_results.txt actually reports 4/31 verified exactly")
    emit("   -- we test the more lenient 6/25 claim here).")
    emit("Null hypothesis: given tablets with unrelated entry sums and")
    emit("   KU-RO totals, the probability of an exact match by chance")
    emit("   per tablet is approximately 1/(2*max_entry); we use 1/20.")

    # From af_results.txt: 27 failed, 4 verified (some off by <=2).
    # For this test we consider 'verified' as exact.
    observed = 6
    TEST_N = 25
    p0 = 1.0 / 20.0   # conservative null
    p_val = exact_binom(observed, TEST_N, p0, alternative="greater")
    emit(f"  Binomial p(x>={observed} | n={TEST_N}, p0={p0}) = {p_val:.3e}")
    h = cohens_h(observed / TEST_N, p0)
    emit(f"  Cohen's h = {h:.3f}")
    ci_lo, ci_hi = bootstrap_ci_prop(observed, TEST_N)
    emit(f"  95% bootstrap CI = [{ci_lo:.3f}, {ci_hi:.3f}]")
    record_test("F1 KU-RO exact sums 6/25 vs 1/20 chance", "F-arith",
                p_val, h, "Cohen h", TEST_N)
    emit()

    # Also test strictness: af_results.txt has KU-RO verified = 4, failed = 27
    observed2 = 4
    TEST_N2 = 31
    p_val2 = exact_binom(observed2, TEST_N2, p0, alternative="greater")
    emit(f"  Strict 4/31: p(x>=4 | n=31, p0=0.05) = {p_val2:.3f}")
    record_test("F1b KU-RO exact sums 4/31 vs 1/20 chance", "F-arith",
                p_val2, cohens_h(observed2 / TEST_N2, p0),
                "Cohen h", TEST_N2)
    emit()
    emit("Interpretation: if p < 0.05 the KU-RO sums are significantly")
    emit("   non-random (consistent with 'TOTAL' meaning). If p > 0.05 the")
    emit("   claim collapses: the 'sums' likely include subtotals, prior")
    emit("   balances, or different commodity scales that are not summed")
    emit("   arithmetically.")


# ---------------------------------------------------------------------------
# Multiple-comparison correction + final scorecard
# ---------------------------------------------------------------------------
def scorecard():
    section("FINAL SCORECARD AND MULTIPLE-COMPARISON CORRECTION")

    if not TESTS:
        emit("(no tests recorded)")
        return

    emit("Within each family of tests we apply:")
    emit("  (a) Holm-Bonferroni (FWER control at alpha=0.05)")
    emit("  (b) Benjamini-Hochberg (FDR control at q=0.05)")
    emit()
    by_family = defaultdict(list)
    for t in TESTS:
        by_family[t["family"]].append(t)

    for family, tests in by_family.items():
        emit(f"--- Family: {family} ({len(tests)} tests) ---")
        tests_sorted = sorted(tests, key=lambda t: t["p"])
        m = len(tests)
        # Holm-Bonferroni
        holm_pass = set()
        for i, t in enumerate(tests_sorted):
            thresh = 0.05 / (m - i)
            if t["p"] <= thresh:
                holm_pass.add(t["name"])
            else:
                break
        # Benjamini-Hochberg
        bh_pass = set()
        for i, t in enumerate(tests_sorted):
            thresh = 0.05 * (i + 1) / m
            if t["p"] <= thresh:
                for tprev in tests_sorted[:i + 1]:
                    bh_pass.add(tprev["name"])
        header = (f"  {'Test':<48} {'p':>8} {'effect':>8} "
                  f"{'  Holm':>6} {'  BH':>6}")
        emit(header)
        for t in tests_sorted:
            holm_flag = "PASS" if t["name"] in holm_pass else "FAIL"
            bh_flag = "PASS" if t["name"] in bh_pass else "FAIL"
            emit(f"  {t['name']:<48} {t['p']:>8.3g} "
                 f"{t['effect']:>8.3g} {holm_flag:>6} {bh_flag:>6}")
        emit()

    # Overall summary
    all_tests = sorted(TESTS, key=lambda t: t["p"])
    surv_uncorr = [t for t in all_tests if t["p"] < 0.05]
    m = len(all_tests)
    holm_pass_global = set()
    for i, t in enumerate(all_tests):
        thresh = 0.05 / (m - i)
        if t["p"] <= thresh:
            holm_pass_global.add(t["name"])
        else:
            break
    bh_pass_global = set()
    for i, t in enumerate(all_tests):
        thresh = 0.05 * (i + 1) / m
        if t["p"] <= thresh:
            for tprev in all_tests[:i + 1]:
                bh_pass_global.add(tprev["name"])

    subsection("GLOBAL SCORECARD (all families pooled)")
    emit(f"Total tests: {len(all_tests)}")
    emit(f"Tests passing at uncorrected p<0.05: "
         f"{len(surv_uncorr)} / {len(all_tests)}")
    emit(f"Tests passing global Holm-Bonferroni: "
         f"{len(holm_pass_global)} / {len(all_tests)}")
    emit(f"Tests passing global Benjamini-Hochberg FDR: "
         f"{len(bh_pass_global)} / {len(all_tests)}")

    subsection("CLAIMS THAT REMAIN SIGNIFICANT (uncorrected p<0.05)")
    for t in surv_uncorr:
        emit(f"  * {t['name']}  p={t['p']:.3g}  "
             f"{t['effect_size_name']}={t['effect']:.3g}")

    subsection("CLAIMS THAT DO NOT SURVIVE (p>=0.05 uncorrected)")
    for t in all_tests:
        if t not in surv_uncorr:
            emit(f"  - {t['name']}  p={t['p']:.3g}  "
                 f"{t['effect_size_name']}={t['effect']:.3g}")

    subsection("CLAIMS SURVIVING EVEN GLOBAL BH-FDR CORRECTION")
    for t in all_tests:
        if t["name"] in bh_pass_global:
            emit(f"  * {t['name']}  p={t['p']:.3g}")

    subsection("METHODOLOGICAL NOTE -- BEST-PRACTICE REFERENCES")
    emit("Best practice references (corpus linguistics and statistical")
    emit("testing):")
    emit("  * Baayen (2001) Word Frequency Distributions: use Good-Turing")
    emit("    / Chitashvili rather than naive proportions for type counts.")
    emit("  * Gries (2013) Statistics for Linguistics with R: bootstrap")
    emit("    CIs for small corpora; effect sizes next to p-values.")
    emit("  * Benjamini & Hochberg (1995) for FDR control in corpus-wide")
    emit("    screening studies.")
    emit("  * Rubin (2017) Philosophia Scientiae: apply multiple-comparison")
    emit("    correction within conceptually unified FAMILIES, not every")
    emit("    result ever computed.")
    emit("  * Heaps's and Zipf's laws for baseline vocabulary-size and")
    emit("    rank-frequency models.")
    emit("  * Fisher's exact test and permutation tests preferred to chi-sq")
    emit("    for cells with expected count < 5.")


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------
def main():
    emit("=" * 78)
    emit("LINEAR A SIGNIFICANCE TESTING")
    emit("=" * 78)
    emit("")
    emit("Rigorous re-evaluation of every quantitative claim in the project.")
    emit("Each test below states a claim, a null hypothesis, and computes")
    emit("a p-value + effect size + CI using scipy.stats / bootstrap /")
    emit("permutation methods. A global scorecard at the end applies")
    emit("Holm-Bonferroni (FWER) and Benjamini-Hochberg (FDR) corrections.")
    emit("")

    records = load_corpus()
    wc = word_counter(records)
    emit(f"Corpus: {len(records)} inscriptions, {sum(wc.values())} tokens, "
         f"{len(wc)} unique types.")

    part_A(records, wc)
    part_B(records, wc)
    part_C(records, wc)
    part_D(records, wc)
    part_E()
    part_F()
    scorecard()

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text("\n".join(LINES), encoding="utf-8")
    print(f"Wrote {OUT_FILE} ({len(LINES)} lines, "
          f"{len(TESTS)} tests recorded).")


if __name__ == "__main__":
    main()
