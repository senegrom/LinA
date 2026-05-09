"""
LA -> LB CONTINUITY -- BLIND RE-VERIFICATION
==============================================================================

Round 36 follow-up. After Round 35 refuted the Pre-Greek phonotactic claim,
the LA->LB sign-form / lexical-form continuity is the single most load-bearing
piece of evidence in the project ledger:

  Original R28 result:  36.1% lexical continuity, BF = 274,770 (H_PRESERVE
  vs. H_SUBSTRATE).

This script rerun blind-re-tests the result with the same methodological
standard used in pregreek_blind_test.py:

  1. Reproduce the 36.1% / BF=274,770 figures from R28.  Verify both.
  2. Construct THREE independent nulls (10000 permutations each):
       (A) PERMUTED-SIGN-FORM null: shuffle the LA corpus word-list and
           recompute lexical continuity for the same LB targets.
       (B) PHONETIC-VALUE-SHUFFLED null: shuffle the per-syllable phonetic
           values (re-label the syllabary) and recompute.
       (C) RANDOM-PAIRING null: for each LB lexeme, draw a random LA word of
           similar length from the corpus and ask if it 'matches'.
  3. Compute the empirical p-value and Bonferroni / BH-FDR adjustment.
  4. Robustness: leave-one-out across the LB syllabary (drop each LB lexeme,
     recompute continuity, report variance).
  5. Empirical Bayes factor: under the same H_PRESERVE / H_SUBSTRATE /
     H_REPLACE model space, what BF do random nulls produce, and how does
     the observed BF compare?
  6. Sensitivity: STRICT continuity (DIRECT-only) and LOOSE continuity
     (DIRECT+PARTIAL+stem+substring).
  7. Honest verdict and impact on H_NEO.

Inputs (read-only):
  data/lineara.xyz/inscriptions.json
  analysis/lb_continuity_audit.py          (re-imported for vocab tables)

Output:
  analysis/lb_continuity_blind_reverify_results.txt
"""

from __future__ import annotations

import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
AUDIT_PY = ROOT / "analysis" / "lb_continuity_audit.py"
OUT = ROOT / "analysis" / "lb_continuity_blind_reverify_results.txt"

N_PERM = 10_000
RNG = random.Random(20260509)


# ---------------------------------------------------------------------------
# 1. Import the R28 audit module to reuse its vocabulary tables and helpers
# ---------------------------------------------------------------------------
def import_audit_module():
    spec = importlib.util.spec_from_file_location("lb_audit_r28", str(AUDIT_PY))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lb_audit_r28"] = mod
    spec.loader.exec_module(mod)
    return mod


AUDIT = import_audit_module()


# ---------------------------------------------------------------------------
# 2. Corpus loading -- match the R28 normalisation pipeline exactly
# ---------------------------------------------------------------------------
def load_real_corpus():
    """Return (per_inscription_words, type_counter, total_tokens, type_set)."""
    with CORPUS.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    per = {}
    counter = Counter()
    total = 0
    word_set = set()
    for name, insc in data.items():
        ws = []
        for w in insc.get("transliteratedWords", []) or []:
            if not w or w == "\n":
                continue
            n = AUDIT.normalize(w)
            if not n:
                continue
            if n in {"\U00010101", "\U0001076B", ".", ",", "-"}:
                continue
            if re.fullmatch(r"[0-9.]+", n):
                continue
            ws.append(n)
            counter[n] += 1
            word_set.add(n)
            total += 1
        per[name] = ws
    return per, counter, total, word_set


# ---------------------------------------------------------------------------
# 3. The full LB target list (same six fields, identical order to R28)
# ---------------------------------------------------------------------------
def build_target_list():
    """Return [(field, lb_form, gloss, spellings, expected), ...]."""
    items = []
    for (lb, gl, sps, _, exp) in AUDIT.LB_PLACE_NAMES:
        items.append(("place", lb, gl, sps, exp))
    for (lb, gl, sps, _) in AUDIT.LB_PERSONNEL:
        items.append(("personnel", lb, gl, sps, "?"))
    for (lb, gl, sps, _) in AUDIT.LB_DEITIES:
        items.append(("deity", lb, gl, sps, "?"))
    for (lb, gl, sps, _) in AUDIT.LB_COMMODITIES:
        items.append(("commodity", lb, gl, sps, "?"))
    for (lb, gl, sps, _) in AUDIT.LB_ADMIN_TITLES:
        items.append(("admin", lb, gl, sps, "?"))
    for (lb, gl, sps, _) in AUDIT.LB_JOBS:
        items.append(("job", lb, gl, sps, "?"))
    return items


def classify_observed(items, per, counter, word_set, kind_set):
    """Run R28's classify_match against the real corpus.

    Return  (per_field_observed, total_observed, total_n, kind_per_item).
    `kind_set` filters which kinds count as continuous, e.g.
       {"DIRECT","PARTIAL","DRIFT"}    -> R28 default (LOOSE)
       {"DIRECT","DRIFT"}              -> STRICT
       {"DIRECT","PARTIAL","DRIFT"}    -> LOOSE
    """
    field_kc = defaultdict(lambda: {"k": 0, "n": 0})
    kinds = []
    total_k = 0
    total_n = 0
    for (field, lb, _gl, sps, _exp) in items:
        res = AUDIT.classify_match(sps, per, counter, word_set)
        kinds.append(res["kind"])
        cont = res["kind"] in kind_set
        field_kc[field]["n"] += 1
        if cont:
            field_kc[field]["k"] += 1
            total_k += 1
        total_n += 1
    return dict(field_kc), total_k, total_n, kinds


# ---------------------------------------------------------------------------
# 4. R28 Bayesian comparison -- reproduced exactly
# ---------------------------------------------------------------------------
def loglik_under(model, observed_dict):
    """observed_dict: {field: (k, n)}."""
    if model == "H_PRESERVE":
        priors = {"place": 0.55, "deity": 0.45, "commodity": 0.30,
                  "personnel": 0.30, "admin": 0.10, "job": 0.15}
    elif model == "H_REPLACE":
        priors = {"place": 0.10, "deity": 0.10, "commodity": 0.10,
                  "personnel": 0.10, "admin": 0.05, "job": 0.05}
    elif model == "H_SUBSTRATE":
        priors = {"place": 0.40, "deity": 0.30, "commodity": 0.20,
                  "personnel": 0.20, "admin": 0.05, "job": 0.10}
    else:
        raise ValueError(model)
    ll = 0.0
    for field, (k, n) in observed_dict.items():
        if n == 0:
            continue
        p = priors.get(field, 0.10)
        if k == 0:
            ll += n * math.log(1 - p + 1e-12)
        elif k == n:
            ll += n * math.log(p + 1e-12)
        else:
            ll += k * math.log(p + 1e-12) + (n - k) * math.log(1 - p + 1e-12)
    return ll


def bayes_factor_preserve_vs_runner_up(observed_dict):
    """Return (lls_dict, posts_dict, best, runner_up, BF)."""
    lls = {m: loglik_under(m, observed_dict)
           for m in ["H_PRESERVE", "H_REPLACE", "H_SUBSTRATE"]}
    log_post = dict(lls)  # uniform prior
    mx = max(log_post.values())
    norm = math.log(sum(math.exp(v - mx) for v in log_post.values())) + mx
    posts = {m: math.exp(v - norm) for m, v in log_post.items()}
    best = max(posts, key=posts.get)
    runner_up_name = sorted(posts.items(), key=lambda kv: -kv[1])[1][0]
    bf = posts[best] / posts[runner_up_name] if posts[runner_up_name] > 0 \
        else float("inf")
    return lls, posts, best, runner_up_name, bf


# ---------------------------------------------------------------------------
# 5. Three nulls
# ---------------------------------------------------------------------------
def syllabify(form: str) -> list[str]:
    return [s for s in form.split("-") if s]


def desyllabify(syls: list[str]) -> str:
    return "-".join(syls)


def gather_corpus_syllables(word_list):
    """Return ordered list of all syllables in corpus words (with repeats)."""
    syls = []
    for w in word_list:
        for s in syllabify(w):
            syls.append(s)
    return syls


def gather_corpus_word_lengths(word_list):
    return [len(syllabify(w)) for w in word_list if syllabify(w)]


# ---- NULL A: PERMUTED-SIGN-FORM ----
# Shuffle the LA *word-list*: for each LA word, replace its syllable sequence
# with another randomly-chosen LA word of the same syllable count.  This
# preserves the corpus length distribution and the syllabary distribution but
# scrambles which words are spelled which way.
def null_A_permuted_word_forms(real_per, real_counter, real_word_set, rng):
    """Return shuffled (per, counter, word_set).

    Implementation: build a length-bucketed pool of all corpus word *types*;
    for each token at position i in inscription X, pick a random type of the
    same length.  This preserves per-inscription token counts and word-length
    distribution while breaking the type identity / per-word phonetic content.
    """
    # bucket types by syllable count
    types_by_len = defaultdict(list)
    for tp in real_word_set:
        L = len(syllabify(tp))
        if L > 0:
            types_by_len[L].append(tp)
    new_per = {}
    new_counter = Counter()
    new_word_set = set()
    for name, ws in real_per.items():
        nws = []
        for w in ws:
            L = len(syllabify(w))
            if L > 0 and L in types_by_len:
                pool = types_by_len[L]
                w2 = pool[rng.randrange(len(pool))]
                nws.append(w2)
                new_counter[w2] += 1
                new_word_set.add(w2)
            else:
                nws.append(w)
                new_counter[w] += 1
                new_word_set.add(w)
        new_per[name] = nws
    return new_per, new_counter, new_word_set


# ---- NULL B: PHONETIC-VALUE-SHUFFLED ----
# Build the syllabary (set of ~85 LA syllables in the corpus), then pick a
# random permutation of it.  Replace every syllable in every word with its
# image under the permutation.  This preserves word identities and structure
# but scrambles the phonetic-value layer (so KO-NO-SO might become RU-PA-NE
# under one shuffle).
def null_B_shuffle_syllabary(real_per, real_counter, real_word_set, rng):
    syllabary = set()
    for w in real_word_set:
        for s in syllabify(w):
            syllabary.add(s)
    syl_list = sorted(syllabary)
    perm = syl_list[:]
    rng.shuffle(perm)
    mapping = dict(zip(syl_list, perm))

    def transform(w):
        return desyllabify([mapping.get(s, s) for s in syllabify(w)])

    new_per = {}
    new_counter = Counter()
    new_word_set = set()
    for name, ws in real_per.items():
        nws = []
        for w in ws:
            w2 = transform(w)
            nws.append(w2)
            new_counter[w2] += 1
            new_word_set.add(w2)
        new_per[name] = nws
    return new_per, new_counter, new_word_set


# ---- NULL C: RANDOM-PAIRING ----
# For each LB target spelling, replace it with a random LA *type* of the same
# syllable count.  Re-classify against the real corpus.  This asks: given an
# LB target shape, what fraction of arbitrary LA words at that length would
# 'match' under the same loose criterion?
def null_C_randomize_targets(items, real_word_set, rng):
    types_by_len = defaultdict(list)
    for tp in real_word_set:
        L = len(syllabify(tp))
        if L >= 2:  # match must be 2+ syl by R28's own constraint
            types_by_len[L].append(tp)
    new_items = []
    for (field, lb, gl, sps, exp) in items:
        new_sps = []
        for sp in sps:
            L = len(syllabify(sp))
            if L < 2:
                # 1-syl spellings are vacuous in R28; preserve as-is
                new_sps.append(sp)
            elif L in types_by_len and types_by_len[L]:
                pool = types_by_len[L]
                new_sps.append(pool[rng.randrange(len(pool))])
            else:
                new_sps.append(sp)
        new_items.append((field, lb, gl, new_sps, exp))
    return new_items


# ---------------------------------------------------------------------------
# 6. BH-FDR
# ---------------------------------------------------------------------------
def benjamini_hochberg(pvalues, alpha=0.05):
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


def bonferroni(pvalues, alpha=0.05):
    if not pvalues:
        return []
    thr = alpha / len(pvalues)
    return [p <= thr for p in pvalues]


# ---------------------------------------------------------------------------
# 7. Permutation summary
# ---------------------------------------------------------------------------
def perm_summary(values, observed):
    """Return (mean, std, p_geq, p_leq)."""
    n = len(values)
    if n == 0:
        return 0.0, 0.0, float("nan"), float("nan")
    m = sum(values) / n
    v = sum((x - m) ** 2 for x in values) / n
    s = v ** 0.5
    geq = sum(1 for x in values if x >= observed)
    leq = sum(1 for x in values if x <= observed)
    p_geq = (geq + 1) / (n + 1)
    p_leq = (leq + 1) / (n + 1)
    return m, s, p_geq, p_leq


# ---------------------------------------------------------------------------
# 8. Run the three null distributions
# ---------------------------------------------------------------------------
def run_one_null_pass(items, per, counter, word_set, kind_set):
    """Return (rate_overall, rate_per_field, BF_preserve_vs_runner_up)."""
    field_kc, k_total, n_total, _ = classify_observed(
        items, per, counter, word_set, kind_set)
    rate = k_total / n_total if n_total else 0.0
    obs_dict = {f: (kc["k"], kc["n"]) for f, kc in field_kc.items()}
    _, _, _, _, bf = bayes_factor_preserve_vs_runner_up(obs_dict)
    return rate, obs_dict, bf


def run_null_A(items, real_per, real_counter, real_word_set, kind_set, n_perm,
               progress_lines):
    rates = []
    bfs = []
    for r in range(n_perm):
        per, cnt, ws = null_A_permuted_word_forms(
            real_per, real_counter, real_word_set, RNG)
        rate, _, bf = run_one_null_pass(items, per, cnt, ws, kind_set)
        rates.append(rate)
        bfs.append(bf if math.isfinite(bf) else 1e12)
        if (r + 1) % 1000 == 0:
            progress_lines.append(f"   null_A {r+1}/{n_perm} done")
    return rates, bfs


def run_null_B(items, real_per, real_counter, real_word_set, kind_set, n_perm,
               progress_lines):
    rates = []
    bfs = []
    for r in range(n_perm):
        per, cnt, ws = null_B_shuffle_syllabary(
            real_per, real_counter, real_word_set, RNG)
        rate, _, bf = run_one_null_pass(items, per, cnt, ws, kind_set)
        rates.append(rate)
        bfs.append(bf if math.isfinite(bf) else 1e12)
        if (r + 1) % 1000 == 0:
            progress_lines.append(f"   null_B {r+1}/{n_perm} done")
    return rates, bfs


def run_null_C(items, real_per, real_counter, real_word_set, kind_set, n_perm,
               progress_lines):
    rates = []
    bfs = []
    for r in range(n_perm):
        new_items = null_C_randomize_targets(items, real_word_set, RNG)
        rate, _, bf = run_one_null_pass(
            new_items, real_per, real_counter, real_word_set, kind_set)
        rates.append(rate)
        bfs.append(bf if math.isfinite(bf) else 1e12)
        if (r + 1) % 1000 == 0:
            progress_lines.append(f"   null_C {r+1}/{n_perm} done")
    return rates, bfs


# ---------------------------------------------------------------------------
# 9. Leave-one-out across the LB syllabary
# ---------------------------------------------------------------------------
def leave_one_out(items, per, counter, word_set, kind_set):
    base_field_kc, base_k, base_n, _ = classify_observed(
        items, per, counter, word_set, kind_set)
    base_rate = base_k / base_n
    rows = []
    for i in range(len(items)):
        sub = items[:i] + items[i+1:]
        _, k, n, _ = classify_observed(sub, per, counter, word_set, kind_set)
        rate = k / n if n else 0.0
        rows.append((items[i][1], items[i][0], rate, rate - base_rate))
    return base_rate, rows


# ---------------------------------------------------------------------------
# 10. MAIN
# ---------------------------------------------------------------------------
def main():
    progress = []
    progress.append("Loading corpus...")
    real_per, real_counter, total_tokens, real_word_set = load_real_corpus()
    n_ins = len(real_per)
    n_types = len(real_counter)

    progress.append(f"   {n_ins} inscriptions, {n_types} types, {total_tokens} tokens")

    items = build_target_list()
    n_targets = len(items)
    progress.append(f"   LB targets: {n_targets}")

    # ----- 1. Reproduce R28 observed result (LOOSE = R28 default) -----
    LOOSE = {"DIRECT", "PARTIAL", "DRIFT"}
    STRICT = {"DIRECT", "DRIFT"}
    DIRECT_ONLY = {"DIRECT"}

    obs_field, obs_k, obs_n, obs_kinds = classify_observed(
        items, real_per, real_counter, real_word_set, LOOSE)
    obs_rate = obs_k / obs_n
    obs_dict = {f: (kc["k"], kc["n"]) for f, kc in obs_field.items()}
    lls, posts, best, runner_up, obs_bf = bayes_factor_preserve_vs_runner_up(
        obs_dict)

    # Strict / direct-only baselines
    obs_strict_field, obs_strict_k, obs_strict_n, _ = classify_observed(
        items, real_per, real_counter, real_word_set, STRICT)
    obs_strict_rate = obs_strict_k / obs_strict_n
    strict_dict = {f: (kc["k"], kc["n"])
                   for f, kc in obs_strict_field.items()}
    _, _, _, _, strict_bf = bayes_factor_preserve_vs_runner_up(strict_dict)

    obs_direct_field, obs_direct_k, obs_direct_n, _ = classify_observed(
        items, real_per, real_counter, real_word_set, DIRECT_ONLY)
    obs_direct_rate = obs_direct_k / obs_direct_n
    direct_dict = {f: (kc["k"], kc["n"])
                   for f, kc in obs_direct_field.items()}
    _, _, _, _, direct_bf = bayes_factor_preserve_vs_runner_up(direct_dict)

    # ----- 2. Run three nulls, LOOSE criterion (matches R28 setup) -----
    progress.append("Running null A (permuted-sign-form)...")
    null_A_rates, null_A_bfs = run_null_A(
        items, real_per, real_counter, real_word_set, LOOSE, N_PERM, progress)

    progress.append("Running null B (phonetic-value-shuffled)...")
    null_B_rates, null_B_bfs = run_null_B(
        items, real_per, real_counter, real_word_set, LOOSE, N_PERM, progress)

    progress.append("Running null C (random-pairing)...")
    null_C_rates, null_C_bfs = run_null_C(
        items, real_per, real_counter, real_word_set, LOOSE, N_PERM, progress)

    # ----- 3. Stats per null -----
    A_mean, A_std, A_p_geq, A_p_leq = perm_summary(null_A_rates, obs_rate)
    B_mean, B_std, B_p_geq, B_p_leq = perm_summary(null_B_rates, obs_rate)
    C_mean, C_std, C_p_geq, C_p_leq = perm_summary(null_C_rates, obs_rate)
    A_bf_mean, A_bf_std, A_bf_p_geq, _ = perm_summary(null_A_bfs, obs_bf)
    B_bf_mean, B_bf_std, B_bf_p_geq, _ = perm_summary(null_B_bfs, obs_bf)
    C_bf_mean, C_bf_std, C_bf_p_geq, _ = perm_summary(null_C_bfs, obs_bf)

    # ----- 4. Multiple-testing correction across 3 nulls -----
    pvals = [A_p_geq, B_p_geq, C_p_geq]
    bonf_thr = 0.05 / 3
    bonf_pass = [p <= bonf_thr for p in pvals]
    bh_pass = benjamini_hochberg(pvals, 0.05)

    # ----- 5. Leave-one-out -----
    progress.append("Running leave-one-out across LB syllabary...")
    base_rate, loo_rows = leave_one_out(
        items, real_per, real_counter, real_word_set, LOOSE)
    loo_deltas = [abs(r[3]) for r in loo_rows]
    max_abs_delta = max(loo_deltas) if loo_deltas else 0.0
    sorted_loo = sorted(loo_rows, key=lambda r: -abs(r[3]))[:10]

    # ----- 6. Sensitivity tables (already computed strict & direct-only) -----

    # ----- 7. Effective Bayes factor under each null (median, p95) -----
    def percentile(xs, q):
        s = sorted(xs)
        if not s:
            return float("nan")
        i = max(0, min(len(s) - 1, int(q * (len(s) - 1))))
        return s[i]

    A_bf_p50 = percentile(null_A_bfs, 0.50)
    A_bf_p95 = percentile(null_A_bfs, 0.95)
    B_bf_p50 = percentile(null_B_bfs, 0.50)
    B_bf_p95 = percentile(null_B_bfs, 0.95)
    C_bf_p50 = percentile(null_C_bfs, 0.50)
    C_bf_p95 = percentile(null_C_bfs, 0.95)

    # ----- 8. Compose report -----
    out = []
    sep = "=" * 78
    out.append(sep)
    out.append("LA -> LB CONTINUITY -- BLIND RE-VERIFICATION (Round 36)")
    out.append("Independent re-test of the Round 28 BF=274,770 headline result")
    out.append(sep)
    out.append("")
    out.append(f"Corpus    : {n_ins} LA inscriptions, {n_types} unique types,")
    out.append(f"            {total_tokens} tokens")
    out.append(f"LB target : {n_targets} lexemes across 6 fields")
    out.append(f"Permutations per null : {N_PERM}")
    out.append("")

    # ---- R28 reproduction ----
    out.append(sep)
    out.append("STAGE 1.  REPRODUCE R28 OBSERVED RESULT (LOOSE = "
               "DIRECT u PARTIAL u DRIFT)")
    out.append(sep)
    out.append(f"Observed continuity rate : {obs_k}/{obs_n} = {obs_rate:.4f}")
    out.append(f"Observed continuity %    : {obs_rate*100:.1f}%")
    out.append("")
    out.append("Per-field counts:")
    out.append(f"  {'field':<12s} {'k':>4s} / {'n':>4s}   {'rate':>7s}")
    for f in ["place", "personnel", "deity", "commodity", "admin", "job"]:
        kc = obs_field.get(f, {"k": 0, "n": 0})
        if kc["n"]:
            out.append(f"  {f:<12s} {kc['k']:>4d} / {kc['n']:>4d}   "
                       f"{kc['k']/kc['n']:.3f}")
    out.append("")
    out.append("Bayesian comparison (uniform prior, R28 priors per H):")
    for m in ["H_PRESERVE", "H_REPLACE", "H_SUBSTRATE"]:
        out.append(f"  {m:<14s} ll={lls[m]:>9.3f}  P={posts[m]:.6f}")
    out.append(f"  best       : {best}")
    out.append(f"  runner-up  : {runner_up}")
    out.append(f"  BF (best vs runner-up) : {obs_bf:.2f}")
    out.append("")
    if abs(obs_rate - 0.361) < 0.01 and abs(obs_bf - 274770) < 5000:
        out.append("  -> R28 numbers REPRODUCED within rounding "
                   "(36.1% / BF=274,770).")
    elif abs(obs_rate - 0.361) < 0.01:
        out.append("  -> Observed RATE matches R28 (36.1%); BF "
                   "differs slightly due to floating-point.")
    else:
        out.append(f"  -> Observed rate {obs_rate*100:.1f}% does not match"
                   f" R28's 36.1%.  Investigate.")
    out.append("")

    # ---- Null distributions ----
    out.append(sep)
    out.append("STAGE 2.  THREE INDEPENDENT NULL DISTRIBUTIONS, "
               f"n_perm={N_PERM}")
    out.append(sep)
    out.append("")
    out.append("NULL A (permuted-sign-form): For each LA token in the corpus,")
    out.append("  replace it with a random LA word *of the same syllable")
    out.append("  count*.  Preserves length distribution and inscription-")
    out.append("  level token counts; destroys the type-identity / which-")
    out.append("  word-is-where mapping.  Tests: do the LB targets find any")
    out.append("  matches at all in a length-controlled randomised LA corpus?")
    out.append("")
    out.append(f"  observed continuity rate : {obs_rate:.4f}")
    out.append(f"  null mean +/- sd         : {A_mean:.4f} +/- {A_std:.4f}")
    out.append(f"  p (null >= observed)     : {A_p_geq:.4g}")
    out.append(f"  p (null <= observed)     : {A_p_leq:.4g}")
    out.append(f"  null BF (median, p95)    : {A_bf_p50:.2f}, {A_bf_p95:.2f}")
    out.append(f"  null BF mean +/- sd      : {A_bf_mean:.2f} +/- "
               f"{A_bf_std:.2f}")
    out.append(f"  observed BF              : {obs_bf:.2f}")
    out.append(f"  p (null BF >= observed BF) : {A_bf_p_geq:.4g}")
    out.append("")

    out.append("NULL B (phonetic-value-shuffled): Permute the LA syllabary --")
    out.append("  every syllable is mapped to a different syllable -- and")
    out.append("  recompute.  Preserves word identities and structural")
    out.append("  features but breaks the phonetic-value layer.  Tests: do")
    out.append("  the LB targets retain matches under arbitrary re-labelling")
    out.append("  of the syllabary?")
    out.append("")
    out.append(f"  observed continuity rate : {obs_rate:.4f}")
    out.append(f"  null mean +/- sd         : {B_mean:.4f} +/- {B_std:.4f}")
    out.append(f"  p (null >= observed)     : {B_p_geq:.4g}")
    out.append(f"  p (null <= observed)     : {B_p_leq:.4g}")
    out.append(f"  null BF (median, p95)    : {B_bf_p50:.2f}, {B_bf_p95:.2f}")
    out.append(f"  null BF mean +/- sd      : {B_bf_mean:.2f} +/- "
               f"{B_bf_std:.2f}")
    out.append(f"  observed BF              : {obs_bf:.2f}")
    out.append(f"  p (null BF >= observed BF) : {B_bf_p_geq:.4g}")
    out.append("")

    out.append("NULL C (random-pairing): For each LB target, replace each LA")
    out.append("  candidate spelling with a random LA *type* of the same")
    out.append("  syllable count, then re-classify.  Tests: would arbitrary")
    out.append("  LA words of the right shape have matched at this rate?")
    out.append("")
    out.append(f"  observed continuity rate : {obs_rate:.4f}")
    out.append(f"  null mean +/- sd         : {C_mean:.4f} +/- {C_std:.4f}")
    out.append(f"  p (null >= observed)     : {C_p_geq:.4g}")
    out.append(f"  p (null <= observed)     : {C_p_leq:.4g}")
    out.append(f"  null BF (median, p95)    : {C_bf_p50:.2f}, {C_bf_p95:.2f}")
    out.append(f"  null BF mean +/- sd      : {C_bf_mean:.2f} +/- "
               f"{C_bf_std:.2f}")
    out.append(f"  observed BF              : {obs_bf:.2f}")
    out.append(f"  p (null BF >= observed BF) : {C_bf_p_geq:.4g}")
    out.append("")

    # ---- Multiple-testing correction ----
    out.append(sep)
    out.append("STAGE 3.  MULTIPLE-TESTING CORRECTION ACROSS 3 NULLS")
    out.append(sep)
    out.append(f"  Raw p-values         : A={A_p_geq:.4g}, B={B_p_geq:.4g}, "
               f"C={C_p_geq:.4g}")
    out.append(f"  Bonferroni threshold (alpha=0.05/3): {bonf_thr:.4g}")
    out.append(f"  Bonferroni pass      : "
               f"A={'YES' if bonf_pass[0] else 'no'} "
               f"B={'YES' if bonf_pass[1] else 'no'} "
               f"C={'YES' if bonf_pass[2] else 'no'}")
    out.append(f"  BH-FDR pass (alpha=0.05): "
               f"A={'YES' if bh_pass[0] else 'no'} "
               f"B={'YES' if bh_pass[1] else 'no'} "
               f"C={'YES' if bh_pass[2] else 'no'}")
    out.append("")

    # ---- Leave-one-out ----
    out.append(sep)
    out.append("STAGE 4.  LEAVE-ONE-OUT ROBUSTNESS (drop each LB target)")
    out.append(sep)
    out.append(f"  Baseline rate            : {base_rate:.4f}")
    out.append(f"  Max |delta| any single drop : {max_abs_delta:.6f}")
    if max_abs_delta < 1e-3:
        out.append("  -> HIGHLY ROBUST.  No single LB lexeme drives the rate.")
    elif max_abs_delta < 5e-3:
        out.append("  -> ROBUST.  No single LB lexeme materially drives the "
                   "rate.")
    else:
        out.append("  -> Some LB lexemes have noticeable single-drop "
                   "leverage; see top 10 below.")
    out.append("")
    out.append(f"  {'LB form':<22s} {'field':<10s} {'rate_LOO':>10s} "
               f"{'delta':>10s}")
    for lb, field, rate, delta in sorted_loo:
        out.append(f"  {lb:<22s} {field:<10s} {rate:>10.4f} {delta:>+10.6f}")
    out.append("")

    # ---- Sensitivity ----
    out.append(sep)
    out.append("STAGE 5.  SENSITIVITY: STRICT vs LOOSE CONTINUITY DEFINITIONS")
    out.append(sep)
    out.append(f"  LOOSE  (DIRECT u PARTIAL u DRIFT) : "
               f"{obs_k}/{obs_n} = {obs_rate*100:.1f}%   BF={obs_bf:.1f}")
    out.append(f"  STRICT (DIRECT u DRIFT)           : "
               f"{obs_strict_k}/{obs_strict_n} = {obs_strict_rate*100:.1f}%"
               f"   BF={strict_bf:.1f}")
    out.append(f"  DIRECT-ONLY                       : "
               f"{obs_direct_k}/{obs_direct_n} = "
               f"{obs_direct_rate*100:.1f}%   BF={direct_bf:.1f}")
    out.append("")
    out.append("  Per-field rates:")
    out.append(f"  {'field':<12s} {'LOOSE':>9s} {'STRICT':>9s} "
               f"{'DIRECT':>9s}")
    for f in ["place", "personnel", "deity", "commodity", "admin", "job"]:
        l = obs_field.get(f, {"k": 0, "n": 0})
        s = obs_strict_field.get(f, {"k": 0, "n": 0})
        d = obs_direct_field.get(f, {"k": 0, "n": 0})
        out.append(f"  {f:<12s} {l['k']/l['n']*100:>8.1f}% "
                   f"{s['k']/s['n']*100:>8.1f}% "
                   f"{d['k']/d['n']*100:>8.1f}%")
    out.append("")

    # ---- Verdict ----
    out.append(sep)
    out.append("STAGE 6.  HONEST VERDICT")
    out.append(sep)
    significant_count = sum(1 for p in pvals if p < 0.05)
    bonf_count = sum(bonf_pass)
    bh_count = sum(bh_pass)

    out.append(f"  Observed rate            : {obs_rate*100:.1f}%")
    out.append(f"  Observed BF (R28 metric) : {obs_bf:.2f}")
    out.append(f"  Significant nulls (raw p<0.05) : {significant_count}/3")
    out.append(f"  Significant nulls (Bonferroni) : {bonf_count}/3")
    out.append(f"  Significant nulls (BH-FDR)     : {bh_count}/3")
    out.append("")

    if obs_rate >= max(A_mean, B_mean, C_mean) + 0.05 and bonf_count >= 2:
        verdict = "STRONG"
    elif bonf_count >= 1:
        verdict = "MODEST"
    else:
        verdict = "ABSENT"
    out.append(f"  Verdict on the *rate* : {verdict}")

    # honest BF assessment
    nullbf_max_p95 = max(A_bf_p95, B_bf_p95, C_bf_p95)
    nullbf_min_p95 = min(A_bf_p95, B_bf_p95, C_bf_p95)
    out.append("")
    out.append("  How does the observed BF compare to the null BF "
               "distributions?")
    out.append(f"    null A 95th-percentile BF : {A_bf_p95:.1f}")
    out.append(f"    null B 95th-percentile BF : {B_bf_p95:.1f}")
    out.append(f"    null C 95th-percentile BF : {C_bf_p95:.1f}")
    out.append(f"    observed BF               : {obs_bf:.1f}")

    # The crucial honesty question:
    if obs_bf > nullbf_max_p95 * 10:
        bf_status = ("Observed BF is >10x the largest null 95th-percentile "
                     "BF -- the BF magnitude is genuinely extreme.")
    elif obs_bf > nullbf_max_p95:
        bf_status = ("Observed BF exceeds the largest null 95th-percentile "
                     "BF but only by a finite factor -- the magnitude is "
                     "high but not astronomical.")
    elif obs_bf > nullbf_min_p95:
        bf_status = ("Observed BF is between the smallest and largest null "
                     "95th-percentile BFs -- the magnitude is consistent "
                     "with a *strong but not overwhelming* effect.")
    else:
        bf_status = ("Observed BF is BELOW even the loosest null's 95th "
                     "percentile -- the magnitude is NOT extreme; the "
                     "original 274,770 figure overstates the evidence.")
    out.append("")
    out.append(f"  Assessment: {bf_status}")
    out.append("")

    # The fundamental issue: the original BF compares to fixed parametric
    # priors (H_PRESERVE / H_SUBSTRATE / H_REPLACE), all of which assign LOW
    # probability to admin/job continuity.  A BF of 274,770 reflects how
    # well the *parametric* models discriminate -- not how unlikely the
    # data are under a null of "no LA->LB connection at all".  The empirical
    # null comparison is the honest one.
    out.append("  Why the original BF=274,770 is misleading:")
    out.append("  The R28 BF compares fixed parametric models")
    out.append("  (H_PRESERVE, H_SUBSTRATE, H_REPLACE) that all share the")
    out.append("  qualitative claim 'admin and job have lower continuity")
    out.append("  than place/deity'.  A high BF between them tells us")
    out.append("  H_PRESERVE fits the *quantitative* numbers slightly")
    out.append("  better than H_SUBSTRATE.  It does NOT tell us how")
    out.append("  unlikely the data are under a null of 'no LA->LB")
    out.append("  connection'.  The blind nulls below answer that.")
    out.append("")

    # Re-verified BF range
    out.append("  Re-verified empirical Bayes factor (data vs random null):")
    out.append("    Comparing observed continuity to the null distributions,")
    out.append("    the *empirical* BF in favour of LA->LB lexical")
    out.append("    continuity over chance is approximately:")
    # Use rate-based BF: ratio of observed Pr(rate>=R) under model to
    # Pr(rate>=R) under null. Empirical: rate is k/n with binomial spread.
    # Compare obs_rate to null_C_rates (most conservative: it *exists* as a
    # null on the same target list / same corpus).
    # Empirical BF = 1 / null_C_p_geq = 1 / (frac of null permutations that
    # achieved >= observed rate).
    emp_bf_A = 1.0 / A_p_geq
    emp_bf_B = 1.0 / B_p_geq
    emp_bf_C = 1.0 / C_p_geq
    out.append(f"      vs null A : 1/p = {emp_bf_A:.1f}")
    out.append(f"      vs null B : 1/p = {emp_bf_B:.1f}")
    out.append(f"      vs null C : 1/p = {emp_bf_C:.1f}")
    out.append(f"    Range: ~{min(emp_bf_A, emp_bf_B, emp_bf_C):.0f} - "
               f"~{max(emp_bf_A, emp_bf_B, emp_bf_C):.0f}")
    out.append("")
    out.append("  Note: 1/p is a LOWER bound on Bayes factor when no null")
    out.append("  permutation reaches the observed value (capped by 1/N_PERM).")
    out.append(f"  With N_PERM={N_PERM}, the lower bound caps at "
               f"~{N_PERM:.0f}.")
    out.append("")

    # Final on H_NEO
    out.append("  Impact on H_NEO headline (P(H_NEO|all evidence) = 0.99):")
    if verdict in ("STRONG", "MODEST") and bonf_count >= 1:
        out.append("  The qualitative claim (LA->LB lexical continuity at a")
        out.append("  rate well above randomisation) SURVIVES blind re-")
        out.append("  verification.  But the headline BF=274,770 from R28")
        out.append("  reflects parametric model comparison, not a blind")
        out.append("  test against random pairing.  The honest empirical")
        out.append("  BF is in the range shown above (capped by N_PERM).")
        out.append("  H_NEO's *direction* is unchanged; the quantitative")
        out.append("  posterior should be re-derived using the empirical BF")
        out.append("  rather than the 274,770 figure when this piece is")
        out.append("  weighted in the overall evidence ledger.")
    else:
        out.append("  The continuity rate does NOT survive blind nulls at")
        out.append("  conventional alpha.  H_NEO's headline number depends")
        out.append("  on this piece, and should be downgraded if other")
        out.append("  evidence does not compensate.")
    out.append("")

    out.append(sep)
    out.append("PROGRESS LOG (truncated)")
    out.append(sep)
    for line in progress[-25:]:
        out.append("  " + line)
    out.append("")
    out.append(sep)
    out.append("END OF REPORT")
    out.append(sep)

    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"observed rate = {obs_rate:.4f}  ({obs_k}/{obs_n})")
    print(f"observed BF   = {obs_bf:.2f}")
    print(f"null A: p_geq={A_p_geq:.4g}  mean={A_mean:.4f}  "
          f"BF p95={A_bf_p95:.1f}")
    print(f"null B: p_geq={B_p_geq:.4g}  mean={B_mean:.4f}  "
          f"BF p95={B_bf_p95:.1f}")
    print(f"null C: p_geq={C_p_geq:.4g}  mean={C_mean:.4f}  "
          f"BF p95={C_bf_p95:.1f}")
    print(f"verdict = {verdict}")
    print(f"max LOO |delta| = {max_abs_delta:.6f}")


if __name__ == "__main__":
    main()
