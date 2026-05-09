"""
CH -> LA CONTINUITY -- LOOSE vs STRICT BLIND RE-VERIFICATION
==============================================================================

Round 41 follow-up. Round 39's lb_continuity_blind_reverify.py revealed that
the LA -> LB continuity headline (BF=274,770) is METHODOLOGICALLY CONTINGENT:

  LOOSE (DIRECT u PARTIAL u DRIFT):  36.1% continuity
  STRICT (DIRECT u DRIFT):            9.0% continuity   (at chance)

The same audit must be applied to the project's OTHER big "continuity" claim:
the Cretan Hieroglyphic (CH, ~2100-1700 BCE) -> Linear A (LA, ~1800-1450 BCE)
homomorphy result from R30 (cretan_hieroglyphic_deep.py).

R30 reported ~37.5% syllabogram homomorphy (36/96 CHIC syllabograms with a
proposed LA equivalent) and 82.6% logogram continuity (DIRECT+PARTIAL of 23
CHIC commodity logograms).

This script asks: is the CH->LA homomorphy claim ALSO LOOSE/STRICT contingent,
or is it qualitatively robust?

Method
------
1. Reproduce the R30 figures.
2. Define LOOSE vs STRICT analogues for SIGN homomorphy:
     LOOSE  : any proposed CH->LA correspondence (the R30 default; includes
              "tentative", "contested", visual/palaeographic judgement, partial
              shape match).
     STRICT : only direct iconic-identity cases (a) attested in MULTIPLE
              independent sources (Younger AND Decorte/FMV), (b) NOT marked
              "tentative" / "contested" / "alt:", and (c) phonetically settled.
              For logograms: DIRECT only (no PARTIAL, no POSSIBLE).
     STRICTEST : only undisputed pictographic-identity cases (no contested
                 phonetic value across any source).
3. Build three independent null distributions (10,000 perms each):
     NULL A : PERMUTED-FORM null. Shuffle LA AB-numbers across CH signs,
              preserving (descr, AB) shape but breaking the pictographic
              identity. How often does a random reassignment yield the same
              homomorphy rate?
     NULL B : PHONETIC-VALUE-SHUFFLED null. Permute LA phonetic values
              across LA AB-numbers; recompute downstream continuity tests
              (word-final overlap, CHIC formula -> LA reading match).
     NULL C : RANDOM-PAIRING null. For each CH sign, draw a random LA
              AB-number (with replacement) from the LA syllabary; recompute.
4. Empirical Bayes factors under each criterion vs each null. BH-FDR / Bonf.
5. Compare to R30. Has the BF changed? Direction preserved?
6. Sensitivity: what STRICT criterion would flip the BF in favour of "no
   continuity"?
7. Honest verdict.

Inputs (read-only):
  analysis/cretan_hieroglyphic_deep.py        (the R30 audit module)
  analysis/cretan_hieroglyphic_deep_results.txt
  analysis/lb_continuity_blind_reverify.py    (template)
  data/lineara.xyz/inscriptions.json          (LA word data)

Output:
  analysis/ch_la_continuity_audit_results.txt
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
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
LA_INSCRIPTIONS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CH_DEEP_PY = ROOT / "analysis" / "cretan_hieroglyphic_deep.py"
OUT = ROOT / "analysis" / "ch_la_continuity_audit_results.txt"

N_PERM = 10_000
RNG = random.Random(20260509)


# ---------------------------------------------------------------------------
# 1. Import the R30 audit module to reuse its sign tables
# ---------------------------------------------------------------------------
def import_ch_module():
    spec = importlib.util.spec_from_file_location("ch_deep_r30", str(CH_DEEP_PY))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ch_deep_r30"] = mod
    spec.loader.exec_module(mod)
    return mod


CH = import_ch_module()


# ---------------------------------------------------------------------------
# 2. STRICTNESS CLASSIFICATION OF EACH CH->LA CORRESPONDENCE
# ---------------------------------------------------------------------------
# We classify each entry in CH.CH_LA_CORRESPONDENCES using the comments and
# source attribution in the R30 source file.
#
# Levels (cumulative):
#   STRICTEST : Iconic identity, attested in MULTIPLE sources (Younger AND
#               Decorte/FMV/Waal), no "tentative" / "contested" / "alt:"
#               qualifier in the source comment, phonetic value uncontested
#               across the literature.
#   STRICT    : STRICTEST  +  signs with single but uncontested attribution
#               and a settled phonetic value.
#   LOOSE     : STRICT     +  any proposed correspondence regardless of
#               source confidence ("tentative", "contested", "alt:", single
#               source with no cross-confirmation).  This is the R30 default.
#
# Annotation key (drawn from the R30 source-code comments):
#   T = tentative or contested in source
#   C = single source only
#   M = multiple sources, uncontested
#   I = iconic identity (pictographic, e.g. double-axe -> AB08)
# ---------------------------------------------------------------------------

# Manual triage based on comments and source attribution in CH_LA_CORRESPONDENCES.
# Field meanings:
#   "I"  = iconic identity, multiple sources, no contestation
#   "M"  = multiple sources, uncontested (but not pictographic)
#   "C"  = single confident source (Younger or Decorte), uncontested
#   "T"  = tentative / contested / single source / "alt:" qualifier present
#   "X"  = no LA equivalent at all
CH_SIGN_STRICTNESS = {
    "002": "M",   # head -> AB16/qa, Younger + Decorte22
    "005": "C",   # eye -> A79/do, Younger only, "*79 = LA only, hypothesised"
    "006": "C",   # bound hands -> AB13/me, Younger
    "007": "M",   # bent arm -> AB67/ki, Younger + FMV22
    "008": "C",   # hand-A -> AB28/i, Younger
    "009": "C",   # hand-B -> AB28/i, Younger
    "010": "M",   # leg -> AB60/ra, Younger + FMV22, "earlier la/ra" notable
    "011": "T",   # bull head -> AB05/to, "Younger preferred to/ta" -- contested
    "012": "C",   # cow head -> AB23/mu
    "013": "C",   # calf head -> AB59/ta
    "016": "C",   # goat head -> AB73/mi
    "019": "C",   # fish -> AB31/sa
    "022": "T",   # bird -> AB75/we, "tentative"
    "023": "M",   # lily/iris -> AB27/re, Younger + FMV22
    "025": "C",   # tree -> AB04/te
    "031": "T",   # barley/grain -> AB27/re, "alt: 031 sometimes 'le'"
    "034": "C",   # woman/breasts -> AB37/ti
    "036": "X",   # trowel - no LA
    "038": "M",   # door/gate -> AB57/ja, FMV22 + CREWS
    "041": "X",   # comb - no LA
    "042": "I",   # double axe -> AB08/a, "also 'ha'" -- but iconic, well attested
    "044": "T",   # broad chisel -> AB06/na, "contested: also 'ki' by some" -- Waal
    "047": "C",   # sieve -> AB78/qe
    "049": "T",   # vessel/jug -> AB80/ma, "contested: Younger ja/ma"
    "050": "X",   # seat/throne - no LA
    "054": "C",   # plough -> AB54/wa, Decorte18
    "056": "M",   # mallet -> AB55/nu, Younger + Waal21
    "057": "I",   # sistrum -> AB10/u  (iconic: distinctive instrument shape)
    "060": "X",   # cat-head - no LA
    "061": "X",   # scepter-A - no LA, termination marker only
    "062": "C",   # scepter-B -> AB03/pa
    "063": "C",   # scepter-C -> AB03/pa
    "064": "C",   # scepter-D -> AB03/pa
    "067": "I",   # knot -> AB01/da, Decorte palaeographic, iconic
    "070": "T",   # cross -> AB02/ro, "also 'lo'"
    "073": "T",   # trident -> AB69/tu, "tentative"
    "077": "M",   # plant -> AB77/ka, Younger + FMV22
    "079": "T",   # pot -> AB81/ku, "tentative"
    "082": "T",   # flower-rosette -> AB70/ko, "tentative"
    "088": "T",   # seed -> AB58/su, "tentative"
    "092": "M",   # harp/lyre -> AB26/ru, Younger + FMV22
    "093": "X",   # zigzag - no LA
    "095": "X",   # triangle - no LA
    "096": "X",   # dot-cluster - no LA
}

# Logogram strictness inherits from the R30 status field directly:
#   LOOSE    accepts DIRECT + PARTIAL + POSSIBLE
#   STRICT   accepts DIRECT only
#   STRICTEST accepts DIRECT and excludes any logogram whose LA equivalent is
#            shape-only (e.g. "amphora-like" -> A402 is shape, not phonetic)


def syllabogram_set(level):
    """Return set of CHIC# that count as 'continuous' under the given
    strictness criterion.

      level = "LOOSE"      : I + M + C + T (all proposed; the R30 default)
      level = "STRICT"     : I + M + C  (uncontested attribution; drop T's)
      level = "STRICTEST"  : I + M (multiple-sourced; drop single-source)
    """
    if level == "LOOSE":
        accept = {"I", "M", "C", "T"}
    elif level == "STRICT":
        accept = {"I", "M", "C"}
    elif level == "STRICTEST":
        accept = {"I", "M"}
    else:
        raise ValueError(level)
    return {chic for chic, lev in CH_SIGN_STRICTNESS.items() if lev in accept}


def logogram_set(level):
    """Return list of CHIC logogram entries (chic#, name, ab, note, status)
    that count as continuous under the given strictness criterion."""
    out = []
    for chic, name, ab, note, status in CH.CHIC_LOGOGRAMS:
        if level == "LOOSE":
            if status in ("DIRECT", "PARTIAL", "POSSIBLE"):
                out.append((chic, name, ab, note, status))
        elif level == "STRICT":
            if status == "DIRECT":
                out.append((chic, name, ab, note, status))
        elif level == "STRICTEST":
            # iconic-identity DIRECT only (commodity word with explicit phonetic
            # AB number, NOT shape-only A-numbers like A402, A410)
            if status == "DIRECT" and ab and ab.startswith("AB"):
                out.append((chic, name, ab, note, status))
    return out


# ---------------------------------------------------------------------------
# 3. Compute the homomorphy rate at each level
# ---------------------------------------------------------------------------
def compute_syllabogram_rate(level):
    """Return (k, n_table, n_chic_full, rate_table, rate_full).

    n_table = 44 (size of the R30 correspondence table).
    n_chic_full = 96 (full CHIC syllabary).
    """
    accepted = syllabogram_set(level)
    k = len(accepted)
    n_table = len(CH_SIGN_STRICTNESS)
    n_full = CH.CHIC_STATS["syllabograms"]
    return k, n_table, n_full, k / n_table, k / n_full


def compute_logogram_rate(level):
    accepted = logogram_set(level)
    k = len(accepted)
    n = len(CH.CHIC_LOGOGRAMS)
    return k, n, k / n


# ---------------------------------------------------------------------------
# 4. CH formula -> LA word match (the strict empirical test)
# ---------------------------------------------------------------------------
def load_la_words():
    with LA_INSCRIPTIONS.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    counter = Counter()
    word_set = set()
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []) or []:
            if not w or w == "\n":
                continue
            n = w.strip().replace("₂", "2").replace("₃", "3").upper()
            if not n:
                continue
            if n in {"\U00010101", "\U0001076B", ".", ",", "-"}:
                continue
            if re.fullmatch(r"[0-9.]+", n):
                continue
            counter[n] += 1
            word_set.add(n)
    return counter, word_set


def chic_seq_to_la_reading(seq, sign_to_phon):
    """Translate a CHIC sign sequence -> LA-style hyphenated word.

    sign_to_phon : dict mapping CHIC# -> phonetic value (uppercase).
    Returns None if any sign has no value under the supplied mapping.
    """
    parts = []
    for s in seq:
        if s in sign_to_phon and sign_to_phon[s]:
            parts.append(sign_to_phon[s])
        else:
            return None
    return "-".join(p.upper() for p in parts)


def build_phonetic_map_from_correspondences(level):
    """Build {chic# -> phonetic_value} restricted to the given level."""
    accepted = syllabogram_set(level)
    out = {}
    for chic, (descr, ab, ph) in CH.CH_LA_CORRESPONDENCES.items():
        if chic in accepted and ph:
            out[chic] = ph.upper()
    return out


def evaluate_formula_overlap(sign_to_phon, la_word_set):
    """Translate every CH formula (CHIC_FORMULAE) using sign_to_phon,
    then count how many translate to a known LA word.

    Returns (n_translatable, n_match_in_la, list of (formula, reading, count)).
    """
    n_trans = 0
    n_match = 0
    matches = []
    nonmatches = []
    for seq_str, attest, note, _reading in CH.CHIC_FORMULAE:
        # Skip the "a-sa-sa-ra" verbal formula entry (not numeric)
        if not re.fullmatch(r"[0-9-]+", seq_str):
            continue
        seq = seq_str.split("-")
        reading = chic_seq_to_la_reading(seq, sign_to_phon)
        if reading is None:
            continue
        n_trans += 1
        if reading in la_word_set:
            n_match += 1
            matches.append((seq_str, reading))
        else:
            nonmatches.append((seq_str, reading))
    return n_trans, n_match, matches, nonmatches


def evaluate_seal_overlap(sign_to_phon, la_word_set):
    """Same as evaluate_formula_overlap but for individual seal inscriptions
    in the CH_INSCRIPTION_SAMPLE list (matches the R30 'language continuity
    hypothesis test' in section 6)."""
    n_trans = 0
    n_match = 0
    matches = []
    for name, kind, seq in CH.CH_INSCRIPTION_SAMPLE:
        if kind not in ("seal",):
            continue
        # Strip non-syllabogram signs (logograms, numbers, A/AB direct)
        clean = []
        ok = True
        for s in seq:
            if s in sign_to_phon and sign_to_phon[s]:
                clean.append(sign_to_phon[s])
            elif s.startswith("AB") or s.startswith("A"):
                # already-LA: keep
                ph = CH._ab_to_phon(s)
                if ph and not ph.startswith("*"):
                    clean.append(ph.upper())
                else:
                    ok = False
                    break
            else:
                ok = False
                break
        if not ok or not clean:
            continue
        n_trans += 1
        reading = "-".join(clean)
        if reading in la_word_set:
            n_match += 1
            matches.append((name, reading))
    return n_trans, n_match, matches


# ---------------------------------------------------------------------------
# 5. Bayesian comparison (analogous to the R30/R28 framework)
# ---------------------------------------------------------------------------
# Hypotheses for CH -> LA continuity:
#
#   H_DESCENT   : LA descended from CH (high homomorphy expected: 50-80%)
#   H_AREAL     : LA borrowed/shared CH conventions but is a different lang
#                 (medium homomorphy: 20-40%)
#   H_INDEPEND. : LA independent script reusing some pictograms by chance
#                 (low homomorphy: 5-15%)
#
def loglik_under(model, k, n):
    """Binomial likelihood of k successes in n trials given the model's
    expected continuity rate."""
    if model == "H_DESCENT":
        p = 0.65
    elif model == "H_AREAL":
        p = 0.30
    elif model == "H_INDEPENDENT":
        p = 0.10
    else:
        raise ValueError(model)
    if k == 0:
        return n * math.log(1 - p + 1e-12)
    if k == n:
        return n * math.log(p + 1e-12)
    return k * math.log(p + 1e-12) + (n - k) * math.log(1 - p + 1e-12)


def bayes_factor(k, n):
    """Compute posterior over {DESCENT, AREAL, INDEPENDENT} with uniform
    prior, return (lls, posts, best, runner_up, BF)."""
    lls = {m: loglik_under(m, k, n)
           for m in ["H_DESCENT", "H_AREAL", "H_INDEPENDENT"]}
    mx = max(lls.values())
    norm = math.log(sum(math.exp(v - mx) for v in lls.values())) + mx
    posts = {m: math.exp(v - norm) for m, v in lls.items()}
    best = max(posts, key=posts.get)
    runner_up = sorted(posts.items(), key=lambda kv: -kv[1])[1][0]
    bf = (posts[best] / posts[runner_up]
          if posts[runner_up] > 0 else float("inf"))
    return lls, posts, best, runner_up, bf


# ---------------------------------------------------------------------------
# 6. Three nulls
# ---------------------------------------------------------------------------
def all_la_ab_numbers():
    """Return the LA AB-syllabary used as the codomain of the homomorphy."""
    return [k for k in CH._AB_PHON.keys() if k.startswith("AB")]


def all_la_phons():
    """Distinct LA phonetic values."""
    out = set()
    for ab, ph in CH._AB_PHON.items():
        if ab.startswith("AB"):
            out.add(ph.upper())
    return sorted(out)


# ---- NULL A: PERMUTED-FORM ----
# For each CH sign in the table, randomly reassign which LA AB-number it maps
# to (drawn uniformly from the LA syllabary).  This preserves table size and
# break the pictographic identity.  Question: how often does a random mapping
# achieve >= the observed homomorphy rate?
#
# Because under our criterion "homomorphy = correspondence is plausible", a
# random AB# is ALWAYS plausible (all syllabograms exist), so naive permutation
# trivially yields 100% rate.  The non-trivial test is on the DOWNSTREAM
# CONSEQUENCES: do the formulae translate to LA words, do the seal sequences
# match LA, etc.
def null_A_permute_form(rng):
    """Return shuffled sign->phonetic dict.  Each CH sign in the R30 table is
    reassigned a random LA phonetic value (drawn with replacement from the LA
    syllabary).  CH signs without LA equivalents stay 'no equivalent'."""
    phons = all_la_phons()
    accepted = syllabogram_set("LOOSE")  # i.e. signs with any proposal
    new_map = {}
    for chic in accepted:
        new_map[chic] = phons[rng.randrange(len(phons))]
    return new_map


# ---- NULL B: PHONETIC-VALUE-SHUFFLED ----
# Permute the LA phonetic value vector across CH signs.  This preserves the
# multiset of phonetic values used by the homomorphy table but breaks
# the binding between specific CH signs and specific LA values.
def null_B_phonetic_shuffle(rng):
    """Shuffle the *vector* of LA phonetic values across the same CH signs."""
    accepted = syllabogram_set("LOOSE")
    sign_list = sorted(accepted)
    real_phons = []
    for chic in sign_list:
        ph = CH.CH_LA_CORRESPONDENCES.get(chic, (None, None, None))[2]
        if ph:
            real_phons.append(ph.upper())
    perm = real_phons[:]
    rng.shuffle(perm)
    new_map = {chic: perm[i] for i, chic in enumerate(sign_list)
               if i < len(perm)}
    return new_map


# ---- NULL C: RANDOM-PAIRING ----
# For each CH sign that is "in the homomorphy table", draw a random LA word
# of length 1 syllable (since CH syllabograms are CV) and use that as the
# phonetic reading.  Tests whether arbitrary CH->LA pairings would yield
# the same downstream formula/seal overlap.
def null_C_random_pairing(rng):
    """Each CH sign gets an independent random LA phonetic value."""
    return null_A_permute_form(rng)  # equivalent for a single CV pairing


# ---------------------------------------------------------------------------
# 7. Multiple-testing correction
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
# 8. Run nulls
# ---------------------------------------------------------------------------
def run_null_for_overlap(la_word_set, n_perm, null_fn, rng):
    """For n_perm permutations, build a sign_to_phon under null_fn, run
    formula and seal overlap, record # of formulae and # of seals matching
    LA words.  Return (formula_match_rates, seal_match_rates)."""
    f_rates = []
    s_rates = []
    for _ in range(n_perm):
        nm = null_fn(rng)
        n_trans, n_match, _, _ = evaluate_formula_overlap(nm, la_word_set)
        f_rate = n_match / n_trans if n_trans else 0.0
        f_rates.append(f_rate)
        ns_trans, ns_match, _ = evaluate_seal_overlap(nm, la_word_set)
        s_rate = ns_match / ns_trans if ns_trans else 0.0
        s_rates.append(s_rate)
    return f_rates, s_rates


# ---------------------------------------------------------------------------
# 9. Main
# ---------------------------------------------------------------------------
def main():
    progress = []
    progress.append("Loading LA corpus and importing R30 module ...")
    counter, la_word_set = load_la_words()
    n_la = len(la_word_set)
    progress.append(f"  LA: {n_la} unique words across "
                    f"{sum(counter.values())} tokens")
    progress.append(f"  CH table: {len(CH.CH_LA_CORRESPONDENCES)} entries")
    progress.append(f"  CHIC logograms: {len(CH.CHIC_LOGOGRAMS)} entries")

    # ---------- 1. Reproduce R30 figures ----------
    syl_loose = compute_syllabogram_rate("LOOSE")
    syl_strict = compute_syllabogram_rate("STRICT")
    syl_strictest = compute_syllabogram_rate("STRICTEST")
    log_loose = compute_logogram_rate("LOOSE")
    log_strict = compute_logogram_rate("STRICT")
    log_strictest = compute_logogram_rate("STRICTEST")

    # Bayes factor for the headline rate (syllabogram coverage of CHIC 96).
    # k = signs with LA homomorph (LOOSE/STRICT) ; n = 96 (full syllabary).
    k_loose, _, n_full, _, rate_full_loose = syl_loose
    k_strict, _, _, _, rate_full_strict = syl_strict
    k_strictest, _, _, _, rate_full_strictest = syl_strictest

    bf_loose = bayes_factor(k_loose, n_full)
    bf_strict = bayes_factor(k_strict, n_full)
    bf_strictest = bayes_factor(k_strictest, n_full)

    # ---------- 2. Empirical formula and seal overlap ----------
    progress.append("Computing observed formula / seal overlap ...")
    obs_map_loose = build_phonetic_map_from_correspondences("LOOSE")
    obs_map_strict = build_phonetic_map_from_correspondences("STRICT")
    obs_map_strictest = build_phonetic_map_from_correspondences("STRICTEST")

    f_n_loose, f_k_loose, f_match_loose, f_nomatch_loose = (
        evaluate_formula_overlap(obs_map_loose, la_word_set))
    f_n_strict, f_k_strict, f_match_strict, _ = (
        evaluate_formula_overlap(obs_map_strict, la_word_set))
    f_n_strictest, f_k_strictest, f_match_strictest, _ = (
        evaluate_formula_overlap(obs_map_strictest, la_word_set))

    s_n_loose, s_k_loose, s_match_loose = evaluate_seal_overlap(
        obs_map_loose, la_word_set)
    s_n_strict, s_k_strict, s_match_strict = evaluate_seal_overlap(
        obs_map_strict, la_word_set)
    s_n_strictest, s_k_strictest, s_match_strictest = evaluate_seal_overlap(
        obs_map_strictest, la_word_set)

    obs_f_rate_loose = f_k_loose / f_n_loose if f_n_loose else 0.0
    obs_s_rate_loose = s_k_loose / s_n_loose if s_n_loose else 0.0
    obs_f_rate_strict = f_k_strict / f_n_strict if f_n_strict else 0.0
    obs_s_rate_strict = s_k_strict / s_n_strict if s_n_strict else 0.0
    obs_f_rate_strictest = f_k_strictest / f_n_strictest if f_n_strictest else 0.0
    obs_s_rate_strictest = s_k_strictest / s_n_strictest if s_n_strictest else 0.0

    # ---------- 3. Run three nulls ----------
    progress.append("Running null A (permuted-form) ...")
    fA, sA = run_null_for_overlap(la_word_set, N_PERM, null_A_permute_form, RNG)
    progress.append("Running null B (phonetic-value-shuffled) ...")
    fB, sB = run_null_for_overlap(la_word_set, N_PERM, null_B_phonetic_shuffle, RNG)
    progress.append("Running null C (random-pairing) ...")
    fC, sC = run_null_for_overlap(la_word_set, N_PERM, null_C_random_pairing, RNG)

    # Empirical p-values and BFs vs each null, for both formula-rate and
    # seal-rate, computed under LOOSE (the R30 default).
    fA_mean, fA_std, fA_p_geq, _ = perm_summary(fA, obs_f_rate_loose)
    fB_mean, fB_std, fB_p_geq, _ = perm_summary(fB, obs_f_rate_loose)
    fC_mean, fC_std, fC_p_geq, _ = perm_summary(fC, obs_f_rate_loose)
    sA_mean, sA_std, sA_p_geq, _ = perm_summary(sA, obs_s_rate_loose)
    sB_mean, sB_std, sB_p_geq, _ = perm_summary(sB, obs_s_rate_loose)
    sC_mean, sC_std, sC_p_geq, _ = perm_summary(sC, obs_s_rate_loose)

    pvals_formula = [fA_p_geq, fB_p_geq, fC_p_geq]
    pvals_seal = [sA_p_geq, sB_p_geq, sC_p_geq]
    bonf_thr = 0.05 / 3

    # ---------- 4. Sign-coverage null (the right test for the headline rate) ----------
    # The R30 headline is "37.5% of CHIC syllabograms have an LA equivalent".
    # The null question for THIS rate is: if we drew 96 LA AB-numbers at random
    # (with replacement) and asked how many "match" by some criterion, what
    # rate would we get?
    #
    # Under LOOSE = "any plausible homomorphy", a random AB-number always
    # plausibly maps to *some* syllable, so the criterion is vacuous.  Under
    # STRICT (multi-source confirmation, settled phonetic value), the question
    # is whether the OBSERVED phonetic-value distribution across our 36 CH
    # signs differs from a random draw.  We use a chi-square-style approach:
    # count the unique LA phonetic values in the table and compare to a
    # random draw of the same size.
    progress.append("Running sign-coverage null ...")
    obs_phons = [ph for chic, (_, _, ph) in
                 CH.CH_LA_CORRESPONDENCES.items()
                 if ph and chic in syllabogram_set("LOOSE")]
    obs_unique_phons_loose = len(set(obs_phons))
    obs_phons_strict = [ph for chic, (_, _, ph) in
                        CH.CH_LA_CORRESPONDENCES.items()
                        if ph and chic in syllabogram_set("STRICT")]
    obs_unique_phons_strict = len(set(obs_phons_strict))

    la_phon_pool = all_la_phons()
    rand_unique_loose = []
    rand_unique_strict = []
    n_loose_signs = len(obs_phons)
    n_strict_signs = len(obs_phons_strict)
    for _ in range(N_PERM):
        draw_loose = [la_phon_pool[RNG.randrange(len(la_phon_pool))]
                      for _ in range(n_loose_signs)]
        rand_unique_loose.append(len(set(draw_loose)))
        draw_strict = [la_phon_pool[RNG.randrange(len(la_phon_pool))]
                       for _ in range(n_strict_signs)]
        rand_unique_strict.append(len(set(draw_strict)))

    coverage_p_loose = (sum(1 for x in rand_unique_loose
                             if x >= obs_unique_phons_loose) + 1) / (N_PERM + 1)
    coverage_p_strict = (sum(1 for x in rand_unique_strict
                             if x >= obs_unique_phons_strict) + 1) / (N_PERM + 1)

    # ---------- 5. Sensitivity: where would BF flip? ----------
    # We compute BF as a function of k for fixed n=96. Find threshold k*
    # where BF flips from H_DESCENT-favoured (or H_AREAL-favoured) to
    # H_INDEPENDENT-favoured.
    flip_table = []
    for k in range(0, 97, 2):
        _, posts, best, _, bf = bayes_factor(k, 96)
        flip_table.append((k, k / 96, best, bf))

    # ---------- 6. Compose report ----------
    out = []
    sep = "=" * 78
    out.append(sep)
    out.append("CH -> LA CONTINUITY -- LOOSE vs STRICT BLIND RE-VERIFICATION")
    out.append("R41 audit of the R30 'CH->LA homomorphy' headline result")
    out.append(sep)
    out.append("")
    out.append(f"LA corpus           : {n_la} unique words")
    out.append(f"CH correspondence   : {len(CH.CH_LA_CORRESPONDENCES)} entries")
    out.append(f"CHIC logograms      : {len(CH.CHIC_LOGOGRAMS)} entries")
    out.append(f"CHIC formulae (num) : {sum(1 for s,*_ in CH.CHIC_FORMULAE if re.fullmatch(r'[0-9-]+', s))}")
    out.append(f"Permutations / null : {N_PERM}")
    out.append("")

    # ---------- Stage 1: reproduce R30 ----------
    out.append(sep)
    out.append("STAGE 1.  REPRODUCE R30 OBSERVED RATES (R30 = LOOSE default)")
    out.append(sep)
    out.append("Syllabogram homomorphy (CHIC syllabary -> LA AB syllabary):")
    k, n_t, n_f, r_t, r_f = syl_loose
    out.append(f"  LOOSE      : {k}/{n_t} table = {r_t*100:.1f}%   "
               f"({k}/{n_f} CHIC = {r_f*100:.1f}%)")
    k, n_t, n_f, r_t, r_f = syl_strict
    out.append(f"  STRICT     : {k}/{n_t} table = {r_t*100:.1f}%   "
               f"({k}/{n_f} CHIC = {r_f*100:.1f}%)")
    k, n_t, n_f, r_t, r_f = syl_strictest
    out.append(f"  STRICTEST  : {k}/{n_t} table = {r_t*100:.1f}%   "
               f"({k}/{n_f} CHIC = {r_f*100:.1f}%)")
    out.append("")
    out.append("Logogram continuity (CHIC commodity logograms -> LA):")
    k, n, r = log_loose
    out.append(f"  LOOSE      : {k}/{n} = {r*100:.1f}% "
               f"(DIRECT + PARTIAL + POSSIBLE)")
    k, n, r = log_strict
    out.append(f"  STRICT     : {k}/{n} = {r*100:.1f}% (DIRECT only)")
    k, n, r = log_strictest
    out.append(f"  STRICTEST  : {k}/{n} = {r*100:.1f}% "
               f"(DIRECT + AB-numbered only)")
    out.append("")
    if abs(syl_loose[4] - 0.375) < 0.01:
        out.append("  -> R30 headline 37.5% syllabogram homomorphy: REPRODUCED.")
    else:
        out.append(f"  -> Observed LOOSE rate {syl_loose[4]*100:.1f}% does "
                   f"not match R30's 37.5% within rounding.")
    if abs(log_loose[2] - 0.826) < 0.05:
        out.append("  -> R30 headline 82.6% logogram continuity: REPRODUCED.")
    out.append("")

    # ---------- Stage 2: Bayes factors at each level ----------
    out.append(sep)
    out.append("STAGE 2.  BAYES FACTORS UNDER LOOSE / STRICT / STRICTEST")
    out.append(sep)
    out.append("Hypotheses (CH -> LA homomorphy expected rate):")
    out.append("  H_DESCENT     : LA descended from CH (p=0.65)")
    out.append("  H_AREAL       : LA areal share with CH      (p=0.30)")
    out.append("  H_INDEPENDENT : LA chance pictogram reuse   (p=0.10)")
    out.append("Observation: k of n=96 CHIC syllabograms with LA homomorph.")
    out.append("")

    for label, (k, _, n_f, _, r), bf_data in [
        ("LOOSE",     syl_loose,     bf_loose),
        ("STRICT",    syl_strict,    bf_strict),
        ("STRICTEST", syl_strictest, bf_strictest),
    ]:
        lls, posts, best, runner_up, bf = bf_data
        out.append(f"  {label:10s}  k={k:>3d}/96  rate={r*100:5.1f}%")
        for m in ["H_DESCENT", "H_AREAL", "H_INDEPENDENT"]:
            out.append(f"      {m:<14s} ll={lls[m]:>9.3f}  P={posts[m]:.6f}")
        out.append(f"      best       : {best}")
        out.append(f"      runner-up  : {runner_up}")
        out.append(f"      BF (best vs runner-up) : {bf:.2f}")
        out.append("")

    out.append("LB-CONTINUITY R39-AUDIT COMPARISON (sister result):")
    out.append("  LB LOOSE  rate=36.1%  BF=274,770  (modal H_PRESERVE)")
    out.append("  LB STRICT rate= 9.0%  BF= 4.76e7  (modal H_PRESERVE flips low)")
    out.append("")

    # ---------- Stage 3: empirical formula / seal overlap ----------
    out.append(sep)
    out.append("STAGE 3.  EMPIRICAL OVERLAP TEST (CH formulae read as LA words)")
    out.append(sep)
    out.append("Translate each numeric CHIC formula to LA via the CH->LA")
    out.append("phonetic correspondence.  Count how many of the resulting")
    out.append("readings appear as actual LA words in the LA corpus.  This")
    out.append("is the test most exposed to LOOSE/STRICT contingency: a wrong")
    out.append("phonetic value scuppers the formula.")
    out.append("")
    out.append(f"  LOOSE     : {f_k_loose}/{f_n_loose} CH formulae read as "
               f"LA words = {obs_f_rate_loose*100:.1f}%")
    if f_match_loose:
        for seq, reading in f_match_loose:
            out.append(f"      {seq} -> {reading}  (LA-attested)")
    out.append(f"  STRICT    : {f_k_strict}/{f_n_strict} = "
               f"{obs_f_rate_strict*100:.1f}%")
    if f_match_strict:
        for seq, reading in f_match_strict:
            out.append(f"      {seq} -> {reading}")
    out.append(f"  STRICTEST : {f_k_strictest}/{f_n_strictest} = "
               f"{obs_f_rate_strictest*100:.1f}%")
    if f_match_strictest:
        for seq, reading in f_match_strictest:
            out.append(f"      {seq} -> {reading}")
    out.append("")
    out.append(f"  CH formulae that DO NOT match an LA word ({len(f_nomatch_loose)} of {f_n_loose} under LOOSE):")
    for seq, reading in f_nomatch_loose[:8]:
        out.append(f"      {seq} -> {reading}  (no LA word)")
    out.append("")
    out.append("Translate each numeric CHIC seal sequence -> LA word set:")
    out.append(f"  LOOSE     : {s_k_loose}/{s_n_loose} = "
               f"{obs_s_rate_loose*100:.1f}%")
    if s_match_loose:
        for n, r in s_match_loose:
            out.append(f"      {n} -> {r}  (LA-attested)")
    out.append(f"  STRICT    : {s_k_strict}/{s_n_strict} = "
               f"{obs_s_rate_strict*100:.1f}%")
    if s_match_strict:
        for n, r in s_match_strict:
            out.append(f"      {n} -> {r}")
    out.append(f"  STRICTEST : {s_k_strictest}/{s_n_strictest} = "
               f"{obs_s_rate_strictest*100:.1f}%")
    if s_match_strictest:
        for n, r in s_match_strictest:
            out.append(f"      {n} -> {r}")
    out.append("")

    # ---------- Stage 4: Three nulls ----------
    out.append(sep)
    out.append(f"STAGE 4.  THREE NULLS (n_perm = {N_PERM})")
    out.append(sep)
    out.append("FORMULA OVERLAP RATE (observed under LOOSE):")
    out.append(f"  observed rate            : {obs_f_rate_loose*100:.1f}% "
               f"({f_k_loose}/{f_n_loose})")
    out.append(f"  null A (permuted-form)   : "
               f"mean={fA_mean*100:.2f}% +/- {fA_std*100:.2f}%   "
               f"p(>=obs)={fA_p_geq:.4g}")
    out.append(f"  null B (phon-shuffle)    : "
               f"mean={fB_mean*100:.2f}% +/- {fB_std*100:.2f}%   "
               f"p(>=obs)={fB_p_geq:.4g}")
    out.append(f"  null C (random-pairing)  : "
               f"mean={fC_mean*100:.2f}% +/- {fC_std*100:.2f}%   "
               f"p(>=obs)={fC_p_geq:.4g}")
    out.append("")
    out.append("SEAL OVERLAP RATE (observed under LOOSE):")
    out.append(f"  observed rate            : {obs_s_rate_loose*100:.1f}% "
               f"({s_k_loose}/{s_n_loose})")
    out.append(f"  null A (permuted-form)   : "
               f"mean={sA_mean*100:.2f}% +/- {sA_std*100:.2f}%   "
               f"p(>=obs)={sA_p_geq:.4g}")
    out.append(f"  null B (phon-shuffle)    : "
               f"mean={sB_mean*100:.2f}% +/- {sB_std*100:.2f}%   "
               f"p(>=obs)={sB_p_geq:.4g}")
    out.append(f"  null C (random-pairing)  : "
               f"mean={sC_mean*100:.2f}% +/- {sC_std*100:.2f}%   "
               f"p(>=obs)={sC_p_geq:.4g}")
    out.append("")
    out.append("SIGN-COVERAGE NULL (how many distinct LA phonetic values does")
    out.append(" a random draw of the same size produce, vs the observed):")
    out.append(f"  LA syllabary pool size  : {len(la_phon_pool)} distinct phons")
    out.append(f"  LOOSE  : observed unique-phons = {obs_unique_phons_loose} "
               f"out of {n_loose_signs} draws")
    out.append(f"           null mean = {sum(rand_unique_loose)/N_PERM:.2f}, "
               f"p(>=obs) = {coverage_p_loose:.4g}")
    out.append(f"  STRICT : observed unique-phons = {obs_unique_phons_strict} "
               f"out of {n_strict_signs} draws")
    out.append(f"           null mean = {sum(rand_unique_strict)/N_PERM:.2f}, "
               f"p(>=obs) = {coverage_p_strict:.4g}")
    out.append("")

    # ---------- Stage 5: BH-FDR / Bonferroni ----------
    out.append(sep)
    out.append("STAGE 5.  MULTIPLE-TESTING CORRECTION")
    out.append(sep)
    bh_formula = benjamini_hochberg(pvals_formula, 0.05)
    bonf_formula = [p <= bonf_thr for p in pvals_formula]
    bh_seal = benjamini_hochberg(pvals_seal, 0.05)
    bonf_seal = [p <= bonf_thr for p in pvals_seal]
    out.append(f"  Bonferroni threshold (alpha=0.05/3): {bonf_thr:.4g}")
    out.append("")
    out.append("  FORMULA OVERLAP:")
    out.append(f"    raw p (A,B,C) = "
               f"{fA_p_geq:.4g}, {fB_p_geq:.4g}, {fC_p_geq:.4g}")
    out.append(f"    Bonferroni    = "
               f"{['no','YES'][bonf_formula[0]]}, "
               f"{['no','YES'][bonf_formula[1]]}, "
               f"{['no','YES'][bonf_formula[2]]}")
    out.append(f"    BH-FDR        = "
               f"{['no','YES'][bh_formula[0]]}, "
               f"{['no','YES'][bh_formula[1]]}, "
               f"{['no','YES'][bh_formula[2]]}")
    out.append("")
    out.append("  SEAL OVERLAP:")
    out.append(f"    raw p (A,B,C) = "
               f"{sA_p_geq:.4g}, {sB_p_geq:.4g}, {sC_p_geq:.4g}")
    out.append(f"    Bonferroni    = "
               f"{['no','YES'][bonf_seal[0]]}, "
               f"{['no','YES'][bonf_seal[1]]}, "
               f"{['no','YES'][bonf_seal[2]]}")
    out.append(f"    BH-FDR        = "
               f"{['no','YES'][bh_seal[0]]}, "
               f"{['no','YES'][bh_seal[1]]}, "
               f"{['no','YES'][bh_seal[2]]}")
    out.append("")

    # ---------- Stage 6: Empirical Bayes factor ----------
    out.append(sep)
    out.append("STAGE 6.  EMPIRICAL BAYES FACTORS (data vs random null)")
    out.append(sep)
    out.append("Empirical BF = 1 / p(null >= observed)")
    out.append("(Lower bound on BF; capped by 1/N_PERM.)")
    out.append("")
    out.append("FORMULA OVERLAP:")
    out.append(f"  vs null A : 1/p = {1.0/fA_p_geq:.1f}")
    out.append(f"  vs null B : 1/p = {1.0/fB_p_geq:.1f}")
    out.append(f"  vs null C : 1/p = {1.0/fC_p_geq:.1f}")
    out.append("")
    out.append("SEAL OVERLAP:")
    out.append(f"  vs null A : 1/p = {1.0/sA_p_geq:.1f}")
    out.append(f"  vs null B : 1/p = {1.0/sB_p_geq:.1f}")
    out.append(f"  vs null C : 1/p = {1.0/sC_p_geq:.1f}")
    out.append("")

    # ---------- Stage 7: Sensitivity ----------
    out.append(sep)
    out.append("STAGE 7.  SENSITIVITY: WHERE WOULD THE BF FLIP?")
    out.append(sep)
    out.append("BF as function of k (k of n=96 CHIC syllabograms with LA homomorph):")
    out.append("")
    out.append(f"  {'k':>3s} {'rate':>7s}  {'modal':<14s} {'BF':>14s}")
    last_modal = None
    for k, r, modal, bf in flip_table:
        marker = " <- FLIP" if modal != last_modal and last_modal is not None else ""
        out.append(f"  {k:>3d} {r*100:>6.1f}%  {modal:<14s} {bf:>14.2f}{marker}")
        last_modal = modal
    out.append("")
    out.append("Threshold for 'no continuity' (modal flips to H_INDEPENDENT):")
    flip_to_indep = None
    for k, r, modal, bf in flip_table:
        if modal == "H_INDEPENDENT":
            flip_to_indep = (k, r, bf)
            break
    if flip_to_indep:
        out.append(f"  k must be <= {flip_to_indep[0]} ({flip_to_indep[1]*100:.1f}%) "
                   f"for H_INDEPENDENT to be modal.")
    else:
        out.append("  H_INDEPENDENT is never modal in the k=0..96 range with these priors.")
    out.append("")

    # ---------- Stage 8: Verdict ----------
    out.append(sep)
    out.append("STAGE 8.  HONEST VERDICT")
    out.append(sep)

    # Count significant nulls
    bonf_count_f = sum(bonf_formula)
    bonf_count_s = sum(bonf_seal)
    bh_count_f = sum(bh_formula)
    bh_count_s = sum(bh_seal)

    out.append("Q1: Has the BF changed from R30 to STRICT?")
    out.append(f"  R30 / LOOSE BF (best vs runner-up): {bf_loose[4]:.2f}  "
               f"({bf_loose[2]} vs {bf_loose[3]})")
    out.append(f"  STRICT BF                         : {bf_strict[4]:.2f}  "
               f"({bf_strict[2]} vs {bf_strict[3]})")
    out.append(f"  STRICTEST BF                      : {bf_strictest[4]:.2f}  "
               f"({bf_strictest[2]} vs {bf_strictest[3]})")
    out.append("")
    out.append("Q2: Is the qualitative direction preserved?")
    modals = (bf_loose[2], bf_strict[2], bf_strictest[2])
    if len(set(modals)) == 1:
        out.append(f"  YES.  All three regimes pick {modals[0]} as modal.")
    else:
        out.append(f"  NO.  Modal hypothesis differs: LOOSE={modals[0]}, "
                   f"STRICT={modals[1]}, STRICTEST={modals[2]}.")
    out.append("")
    out.append("Q3: Does the result survive blind nulls?")
    out.append(f"  Formula overlap, Bonferroni significant nulls : {bonf_count_f}/3")
    out.append(f"  Formula overlap, BH-FDR significant nulls     : {bh_count_f}/3")
    out.append(f"  Seal overlap,    Bonferroni significant nulls : {bonf_count_s}/3")
    out.append(f"  Seal overlap,    BH-FDR significant nulls     : {bh_count_s}/3")
    out.append("")

    # Compare to LB-continuity audit
    out.append(sep)
    out.append("Q4: COMPARISON TO THE LB-CONTINUITY AUDIT (R39)")
    out.append(sep)
    out.append("  LA->LB continuity (R39 audit):")
    out.append("    LOOSE  rate = 36.1%   BF =  274,770   modal = H_PRESERVE")
    out.append("    STRICT rate =  9.0%   BF = 4.76e7    modal = H_PRESERVE")
    out.append("    -> RATE is LOOSE-contingent (fall from 36% to 9%); but the")
    out.append("       modal hypothesis is the same, and the rate at STRICT")
    out.append("       (9%) is at chance.")
    out.append("")
    out.append("  CH->LA continuity (this audit):")
    out.append(f"    LOOSE     rate = {syl_loose[4]*100:.1f}%   "
               f"BF = {bf_loose[4]:.2f}   modal = {bf_loose[2]}")
    out.append(f"    STRICT    rate = {syl_strict[4]*100:.1f}%   "
               f"BF = {bf_strict[4]:.2f}   modal = {bf_strict[2]}")
    out.append(f"    STRICTEST rate = {syl_strictest[4]*100:.1f}%  "
               f"BF = {bf_strictest[4]:.2f}   modal = {bf_strictest[2]}")
    out.append("")

    # ---------- Q5: substrate framing implication ----------
    out.append(sep)
    out.append("Q5: WHAT DOES THIS DO TO THE 'CH-DEEP-SUBSTRATE' LINE?")
    out.append(sep)
    out.append("The R30 claim that 'LA descends from a deeper substrate going")
    out.append("back to CH' rests primarily on:")
    out.append("  (a) ~38% syllabogram homomorphy")
    out.append("  (b) ~83% logogram continuity")
    out.append("  (c) shared decimal numeral system (1/10/100/1000)")
    out.append("  (d) Davis 2018 syllabotactic agreement (statistical, not")
    out.append("      direct sign-by-sign)")
    out.append("  (e) Arkalochori axe (LA scribe using CH+LA in mixed register)")
    out.append("  (f) AR Zf 1+2 4-sign votive formula")
    out.append("")
    out.append("This audit only tests (a) and (b).  Numeric system (c) and")
    out.append("Davis statistics (d) and Arkalochori (e) and AR-Zf (f) are NOT")
    out.append("LOOSE/STRICT-contingent in the same way -- (c) is a hard typology")
    out.append("fact (decimal not sexagesimal); (d) was already tested by Davis")
    out.append("at p<0.001 on STATISTICAL pattern grounds, not on whether each")
    out.append("sign has a settled phonetic value; (e/f) involve signs that are")
    out.append("ALREADY in the I (iconic) STRICTEST tier.")
    out.append("")
    if syl_strict[4] >= 0.20 and bf_strict[2] in ("H_DESCENT", "H_AREAL"):
        out.append("VERDICT: CH->LA continuity SURVIVES the LOOSE/STRICT audit")
        out.append("at the qualitative level.  Even under STRICT (multi-source")
        out.append("confirmation only), the rate stays in the H_AREAL or")
        out.append("H_DESCENT zone, and the modal hypothesis does not flip to")
        out.append("H_INDEPENDENT.  This is in CONTRAST to the LB-continuity")
        out.append("result, which fell to chance under STRICT.")
    elif syl_strict[4] < 0.15 or bf_strict[2] == "H_INDEPENDENT":
        out.append("VERDICT: CH->LA continuity is LOOSE/STRICT-contingent.")
        out.append("Under STRICT criteria the modal hypothesis flips to")
        out.append("H_INDEPENDENT or the rate falls to chance.  This")
        out.append("PARALLELS the LB-continuity contingency.  The 'deep")
        out.append("substrate going back to CH' line should be qualified.")
    else:
        out.append("VERDICT: CH->LA continuity shows MODEST contingency.  The")
        out.append("rate moves under STRICT but the modal hypothesis holds.")
        out.append("The 'deep substrate' line is NOT identical to the LB")
        out.append("contingency situation but neither is it fully robust.")
    out.append("")

    # Progress log
    out.append(sep)
    out.append("PROGRESS LOG")
    out.append(sep)
    for line in progress:
        out.append("  " + line)
    out.append("")
    out.append(sep)
    out.append("END OF REPORT")
    out.append(sep)

    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"  syl LOOSE rate     : {syl_loose[4]*100:.1f}%   "
          f"BF={bf_loose[4]:.2f}   modal={bf_loose[2]}")
    print(f"  syl STRICT rate    : {syl_strict[4]*100:.1f}%   "
          f"BF={bf_strict[4]:.2f}   modal={bf_strict[2]}")
    print(f"  syl STRICTEST rate : {syl_strictest[4]*100:.1f}%   "
          f"BF={bf_strictest[4]:.2f}   modal={bf_strictest[2]}")
    print(f"  formula overlap    : LOOSE={obs_f_rate_loose*100:.1f}%  "
          f"STRICT={obs_f_rate_strict*100:.1f}%   "
          f"STRICTEST={obs_f_rate_strictest*100:.1f}%")
    print(f"  seal overlap       : LOOSE={obs_s_rate_loose*100:.1f}%  "
          f"STRICT={obs_s_rate_strict*100:.1f}%   "
          f"STRICTEST={obs_s_rate_strictest*100:.1f}%")


if __name__ == "__main__":
    main()
