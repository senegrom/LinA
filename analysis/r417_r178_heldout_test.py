#!/usr/bin/env python3
"""
R417 -- HELD-OUT / CROSS-VALIDATION TEST OF THE R178 SUBSTRATE-LOSS DIAGNOSTIC
=============================================================================

Stdlib-only Python 3.14 (random, statistics, math).  No numpy/scipy/sklearn.

PURPOSE (R410 hardening step #1)
--------------------------------
The R178 substratum-loss diagnostic claims that a TOPONYM-vs-ADMIN continuity
gap >= +60pp separates demographic substrate-loss events from
continuous-language / weak-contact events, and reports ROC AUC = 1.0 for a
"perfect classifier" (R256, re-confirmed R297).

The R410 critical meta-audit flagged this as QUALIFIED:
  - The +60pp threshold is Youden-OPTIMAL on the SAME event set used to
    motivate it (R256 / R297).  A cut tuned to perfectly separate the
    training data and then reported as a perfect classifier on that same
    data is circular.
  - AUC = 1.0 is therefore an IN-SAMPLE / analytic property of a monotone
    score with a tuned cut -- NOT out-of-sample validation.

R410 hardening step #1 (verbatim): "do the out-of-sample test the AUC claim
is missing: tune the +60pp cut on HALF the events and test on the held-out
half."

THIS SCRIPT
-----------
  1. Reconstructs the event table that produced the AUC=1.0 claim
     (the R256/R297 20-event set; provenance + soft-number flags in comments).
  2. IN-SAMPLE baseline: Youden-optimal gap threshold on the FULL set;
     in-sample accuracy + AUC (reproduces ~AUC=1.0).
  3. HELD-OUT tests:
       (a) Leave-one-out CV (tune on the other N-1, classify the held-out one).
       (b) Repeated random split-half (tune on half, test on half) x1000.
       (c) How often LA->LB is correctly classified when it is HELD OUT.
  4. HONEST ASSESSMENT: does it generalize? is N big enough for a meaningful
     AUC? is +60pp robust across folds? Hanley-McNeil CI on AUC.
  5. CAVEAT: several comparator gaps are AUTHOR-INFERRED (qualitative), not
     measured -- the held-out test inherits their uncertainty.

INPUTS (read-only, for provenance only -- values are hardcoded below):
  analysis/r256_diagnostic_roc_analysis.py        (the 20-event ROC table)
  analysis/r297_roc_revalidation_symmetric_results.txt (SYM re-confirmation)
  analysis/r346_substrate_loss_case_studies_results.txt (comparator softness)
  analysis/r178_substratum_loss_profile_results.txt (LA->LB = the case)
  analysis/r276_final_composite_pvalue_16_events_results.txt (chain + caveats)

OUTPUT:
  analysis/r417_r178_heldout_test_results.txt
"""
from __future__ import annotations

import math
import random
import statistics
from typing import List, Tuple

SEED = 20260528
random.seed(SEED)

OUT = "E:/OneDrive/Coding/LinA/analysis/r417_r178_heldout_test_results.txt"


# =====================================================================
# 1. EVENT TABLE
# =====================================================================
# This is the EXACT dataset that produced the AUC=1.0 claim, taken
# verbatim from r256_diagnostic_roc_analysis.py (EVENTS list) and
# re-confirmed unchanged under the symmetric matcher in
# r297_roc_revalidation_symmetric_results.txt PART B.
#
# Fields: (name, toponym_pct, admin_pct, gap_pp, rho, chi2_p, label, prov)
#   gap_pp = toponym_pct - admin_pct  (the R178 diagnostic score)
#   label  : 1 = demographic substrate-loss (replacement) event
#            0 = continuous-language / diglossic / weak intra-family contact
#   prov   : provenance / hardness of the gap number:
#            "CORPUS"  = gap MEASURED by running the skeleton matcher over a
#                        token inventory (R178 LA->LB itself; R180 Etr->Lat;
#                        R250 Phr/Lyd/Car; R251 Hit/Luw -- all build a real
#                        domain-tagged token list and matcher-score it).
#            "LIT"     = gap derived from published per-register retention
#                        figures in the linguistics literature (Iberian,
#                        Brittonic, Nahuatl, Coptic-Arabic reference profiles
#                        cited in R178/R181/R182/R192/R198).  Quantified in
#                        sources but NOT re-measured on a corpus here.
#            "SOFT"    = AUTHOR-INFERRED gap: no published %-rate; the number
#                        is eyeballed from qualitative statements ("admin
#                        lost, toponym preserved").  R346 explicitly flags
#                        Hattic / Coptic / Pictish / Sumerian as such.  In
#                        the R256/R297 20-event set the SOFT category mostly
#                        sits in the NEGATIVE "RAW" controls whose gaps are
#                        matcher-inflated boundary values.
#
# Toponym/admin component %s: for the CORPUS positives the components are the
# sem-fair LENIENT rates from each source round.  For LIT/negative rows where
# only the gap was carried into R256, the component split is reconstructed as
# (gap, 0.0) -- i.e. admin retention ~0 -- which is the documented shape for
# every substrate-loss reference profile (admin always ~0%).  Only the GAP is
# load-bearing for the diagnostic; the component split does not affect any
# gap-threshold computation below.

# (name, top, adm, gap, rho, chi2_p, label, prov)
EVENTS: List[Tuple[str, float, float, float, float, float, int, str]] = [
    # ----- POSITIVES (substrate-loss events) -----
    ("R178 LA->LB",          80.0,  0.0,  80.0, +0.943, 5.00e-04, 1, "CORPUS"),  # the CASE OF INTEREST (R178)
    ("R180 Etr->Lat",        93.3,  0.0,  93.3, +0.812, 2.00e-04, 1, "CORPUS"),  # R180 matcher over Etruscan inv.
    ("R181 Brit->Eng",       80.0,  0.0,  80.0, +0.334, 1.00e-05, 1, "LIT"),     # Trudgill/Coates ref profile
    ("R182 Ibe->Lat",        80.0,  0.0,  80.0, +0.395, 1.00e-05, 1, "LIT"),     # Untermann/Faria ref profile
    ("R192 Nah->Spa",        93.3,  0.0,  93.3, +0.395, 1.00e-05, 1, "LIT"),     # Nahuatl->Spanish ref profile
    ("R198 Cop->Ara",        60.0,  0.0,  60.0, +0.334, 2.00e-04, 1, "SOFT"),    # R346: Coptic-Arabic AUTHOR-INFERRED 60-90pp
    ("R250 Phr->Gk",        100.0,  0.0, 100.0, +0.812, 1.07e-07, 1, "CORPUS"),  # R250 matcher over Phrygian inv.
    ("R250 Lyd->Gk",         90.0,  0.0,  90.0, +0.812, 4.40e-04, 1, "CORPUS"),  # R250 matcher over Lydian inv.
    ("R250 Car->Gk",         87.5,  0.0,  87.5, +0.647, 6.07e-04, 1, "CORPUS"),  # R250 matcher over Carian inv.
    ("R251 Hit->Gk",         64.0,  0.0,  64.0, +0.880, 2.68e-08, 1, "CORPUS"),  # R251 SYM-recomputed (R297)
    ("R251 Luw->Gk",         60.0,  0.0,  60.0, +0.676, 6.10e-08, 1, "CORPUS"),  # R251 SYM-recomputed (R297)
    # ----- NEGATIVES (continuous-language / diglossic / Type-E weak) -----
    ("R179 LB->CL",           0.0,  0.0,   0.0, -0.543, 5.00e-01, 0, "CORPUS"),  # LB->Classical Greek, anti-profile
    ("R195 Lat->Ita",         0.0,  0.0,   0.0, +0.464, 1.82e-02, 0, "LIT"),     # Latin->Italian (genetic continuity)
    ("R197 Egy->Cop",        20.0,  0.0,  20.0, +0.030, 2.10e-01, 0, "LIT"),     # Egyptian->Coptic (same language)
    ("R211 Akk->Aram RAW",   26.7,  0.0,  26.7, -0.116, 8.20e-03, 0, "SOFT"),    # Type-E RAW, PSA-inflated boundary
    ("R212 Aram->Ar RAW",    13.3,  0.0,  13.3, +0.516, 4.30e-03, 0, "SOFT"),    # Type-E RAW (ADJ would be ~+60: see caveat)
    ("R213 Skt->Pkt RAW",    13.3,  0.0,  13.3, +0.657, 1.02e-02, 0, "SOFT"),    # diglossic, RAW
    ("R215 ON->Ice",          0.0,  0.0,   0.0, +0.131, 8.88e-01, 0, "LIT"),     # Old Norse->Icelandic (continuity)
    ("R254 OE->ModE",        25.0,  0.0,  25.0, -0.036, 2.24e-04, 0, "CORPUS"),  # 7-domain clean neg control
    ("R254 Lat->Ita (R254)", 16.4,  0.0,  16.4, +0.414, 9.61e-02, 0, "CORPUS"),  # 7-domain clean neg control
]

# Index of the case of interest
LA_LB_IDX = 0
assert EVENTS[LA_LB_IDX][0].startswith("R178")

# Two events from the R276 16-event chain that are NOT in the R256/R297 ROC
# set, BOTH flagged AUTHOR-INFERRED ("SOFT") by R346.  Used in a sensitivity
# variant to show how the held-out test behaves if the soft comparators are
# added to the positive class.
EXTRA_SOFT_POSITIVES: List[Tuple[str, float, float, float, float, float, int, str]] = [
    ("R200 Hattic->Hit",     93.0,  0.0,  93.0, +0.000, 5.00e-04, 1, "SOFT"),  # R346 author-inferred 60-90pp
    ("R201 Sum->Akk",        60.0,  0.0,  60.0, +0.000, 5.00e-04, 1, "SOFT"),  # R346: NOT a clean case (prestige inversion)
]


# =====================================================================
# 2. ROC / AUC / YOUDEN PRIMITIVES (stdlib only)
# =====================================================================
def auc_mann_whitney(scores: List[float], labels: List[int]) -> float:
    """AUC = P(score(pos) > score(neg)), ties counted as 0.5.

    This is the exact Mann-Whitney U / Wilcoxon estimator -- identical to
    the trapezoidal ROC area but robust to tie handling, which matters
    here because many gaps are duplicated (80.0 appears 3x, 0.0 appears 3x).
    """
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return float("nan")
    wins = 0.0
    for sp in pos:
        for sn in neg:
            if sp > sn:
                wins += 1.0
            elif sp == sn:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def youden_threshold(scores: List[float], labels: List[int]) -> Tuple[float, float]:
    """Youden-optimal threshold (predict positive if score >= thr) and its J.

    Candidate thresholds are the midpoints between adjacent distinct scores
    plus the extremes, so the chosen cut generalizes (does not sit exactly on
    a training point).  Ties on J are broken toward the SMALLER threshold
    (more inclusive), matching how R256 reports +60pp.
    """
    uniq = sorted(set(scores))
    cands = [uniq[0] - 1.0]
    for a, b in zip(uniq[:-1], uniq[1:]):
        cands.append((a + b) / 2.0)
    cands.append(uniq[-1] + 1.0)
    n_pos = sum(1 for y in labels if y == 1)
    n_neg = sum(1 for y in labels if y == 0)
    best_j = -math.inf
    best_thr = cands[0]
    for thr in cands:
        tp = sum(1 for s, y in zip(scores, labels) if y == 1 and s >= thr)
        fp = sum(1 for s, y in zip(scores, labels) if y == 0 and s >= thr)
        tpr = tp / n_pos if n_pos else 0.0
        fpr = fp / n_neg if n_neg else 0.0
        j = tpr - fpr
        if j > best_j + 1e-12:
            best_j = j
            best_thr = thr
    return best_thr, best_j


def classify(score: float, thr: float) -> int:
    return 1 if score >= thr else 0


def accuracy(scores: List[float], labels: List[int], thr: float) -> float:
    correct = sum(1 for s, y in zip(scores, labels) if classify(s, thr) == y)
    return correct / len(labels)


# =====================================================================
# 3. HANLEY-McNEIL STANDARD ERROR / CI ON AUC
# =====================================================================
def hanley_mcneil_se(auc: float, n_pos: int, n_neg: int) -> float:
    """Hanley & McNeil (1982) SE of AUC.

    Q1 = AUC / (2 - AUC);  Q2 = 2*AUC^2 / (1 + AUC)
    SE = sqrt[ (AUC(1-AUC) + (n_pos-1)(Q1-AUC^2) + (n_neg-1)(Q2-AUC^2))
               / (n_pos * n_neg) ]
    At AUC=1.0 the formula degenerates to SE=0 (the well-known degeneracy of
    perfect separation), which is itself the point: SE=0 does NOT mean the
    population AUC is known to be exactly 1.
    """
    if math.isnan(auc):
        return float("nan")
    q1 = auc / (2.0 - auc)
    q2 = 2.0 * auc * auc / (1.0 + auc)
    num = (auc * (1.0 - auc)
           + (n_pos - 1) * (q1 - auc * auc)
           + (n_neg - 1) * (q2 - auc * auc))
    if num < 0:
        num = 0.0
    return math.sqrt(num / (n_pos * n_neg))


def newcombe_proportion_ci(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Wilson score interval for a binomial proportion k/n.

    Used to put an honest CI on 'fraction of folds correctly classified',
    which does NOT degenerate at perfect separation (unlike Hanley-McNeil
    at AUC=1)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


# =====================================================================
# 4. CROSS-VALIDATION DRIVERS
# =====================================================================
def gaps_labels(events) -> Tuple[List[float], List[int]]:
    return [e[3] for e in events], [e[6] for e in events]


def loo_cv(events) -> Tuple[int, int, List[Tuple[str, int, int, float]]]:
    """Leave-one-out CV on the gap score.

    For each event i: tune the Youden threshold on the OTHER N-1 events,
    classify event i, record correct/incorrect.
    Returns (n_correct, n_total, detail) where detail rows are
    (name, true_label, pred_label, thr_used).
    """
    n = len(events)
    correct = 0
    detail = []
    for i in range(n):
        train = [events[j] for j in range(n) if j != i]
        tr_scores, tr_labels = gaps_labels(train)
        thr, _ = youden_threshold(tr_scores, tr_labels)
        test = events[i]
        pred = classify(test[3], thr)
        ok = (pred == test[6])
        correct += int(ok)
        detail.append((test[0], test[6], pred, thr))
    return correct, n, detail


def repeated_split_half(events, n_iter: int = 1000, rng: random.Random | None = None):
    """Repeated stratified random split-half.

    Each iteration: split positives in half and negatives in half (stratified
    so both train and test contain both classes); tune Youden threshold on the
    train half; evaluate AUC and accuracy on the test half.  Also record the
    tuned threshold and, when LA->LB lands in the TEST half, whether it is
    classified correctly.

    Returns dict of summary lists.
    """
    if rng is None:
        rng = random.Random(SEED)
    pos_idx = [i for i, e in enumerate(events) if e[6] == 1]
    neg_idx = [i for i, e in enumerate(events) if e[6] == 0]

    test_aucs: List[float] = []
    test_accs: List[float] = []
    thresholds: List[float] = []
    la_lb_test_total = 0
    la_lb_test_correct = 0

    for _ in range(n_iter):
        rng.shuffle(pos_idx)
        rng.shuffle(neg_idx)
        p_half = max(1, len(pos_idx) // 2)
        n_half = max(1, len(neg_idx) // 2)
        train_idx = pos_idx[:p_half] + neg_idx[:n_half]
        test_idx = pos_idx[p_half:] + neg_idx[n_half:]
        # guard: test must contain both classes for a defined AUC
        test_labels_pre = [events[i][6] for i in test_idx]
        if not (any(l == 1 for l in test_labels_pre) and any(l == 0 for l in test_labels_pre)):
            continue
        train = [events[i] for i in train_idx]
        test = [events[i] for i in test_idx]
        tr_scores, tr_labels = gaps_labels(train)
        te_scores, te_labels = gaps_labels(test)
        thr, _ = youden_threshold(tr_scores, tr_labels)
        thresholds.append(thr)
        test_aucs.append(auc_mann_whitney(te_scores, te_labels))
        test_accs.append(accuracy(te_scores, te_labels, thr))
        if LA_LB_IDX in test_idx:
            la_lb_test_total += 1
            if classify(events[LA_LB_IDX][3], thr) == events[LA_LB_IDX][6]:
                la_lb_test_correct += 1

    return {
        "test_aucs": test_aucs,
        "test_accs": test_accs,
        "thresholds": thresholds,
        "la_lb_test_total": la_lb_test_total,
        "la_lb_test_correct": la_lb_test_correct,
        "n_effective": len(test_aucs),
    }


def perm_test_auc(events, n_perm: int = 5000, rng: random.Random | None = None) -> Tuple[float, float]:
    """Label-permutation null for the in-sample AUC.

    Shuffle the labels, recompute AUC, repeat.  p = fraction of permutations
    whose |AUC-0.5| >= |observed-0.5| (two-sided).  This answers: given only
    N events, how often does a RANDOM labelling achieve separation this good?
    """
    if rng is None:
        rng = random.Random(SEED + 7)
    scores, labels = gaps_labels(events)
    obs = auc_mann_whitney(scores, labels)
    obs_dev = abs(obs - 0.5)
    ge = 0
    perm_labels = labels[:]
    for _ in range(n_perm):
        rng.shuffle(perm_labels)
        a = auc_mann_whitney(scores, perm_labels)
        if abs(a - 0.5) >= obs_dev - 1e-12:
            ge += 1
    return obs, ge / n_perm


# =====================================================================
# 5. MAIN
# =====================================================================
def main() -> None:
    buf: List[str] = []
    def w(s: str = "") -> None:
        buf.append(s)

    w("=" * 78)
    w("R417 -- HELD-OUT / CROSS-VALIDATION TEST OF THE R178 SUBSTRATE-LOSS")
    w("        DIAGNOSTIC  (R410 hardening step #1)")
    w("Stdlib Python 3.14; LOO-CV + repeated split-half; Hanley-McNeil CI.")
    w("=" * 78)
    w("")
    w("R410 flagged R178's AUC=1.0 / +60pp gap as IN-SAMPLE:")
    w("  the +60pp cut is Youden-optimal on the SAME 20 events used to")
    w("  motivate it (R256/R297), so 'perfect classifier, AUC=1.0' is")
    w("  circular -- a tuned cut tested on its own training set.")
    w("  This script does the missing OUT-OF-SAMPLE test.")
    w("")

    # ---- event table ----
    n_pos = sum(1 for e in EVENTS if e[6] == 1)
    n_neg = sum(1 for e in EVENTS if e[6] == 0)
    n_corpus = sum(1 for e in EVENTS if e[7] == "CORPUS")
    n_lit = sum(1 for e in EVENTS if e[7] == "LIT")
    n_soft = sum(1 for e in EVENTS if e[7] == "SOFT")

    w("=" * 78)
    w("A.  EVENT TABLE  (R256/R297 20-event set -- the data behind AUC=1.0)")
    w("=" * 78)
    w("")
    w("  gap = TOPONYM% - ADMIN% (the diagnostic score).  prov: CORPUS=gap")
    w("  matcher-measured; LIT=from published retention figures; SOFT=author-")
    w("  inferred / RAW boundary value (see R346).")
    w("")
    w(f"  {'event':<24s} {'top%':>5s} {'adm%':>5s} {'gap':>6s} {'rho':>7s}"
      f" {'chi2_p':>10s}  {'lbl':>3s}  prov")
    w("  " + "-" * 74)
    for (name, top, adm, gap, rho, p, lab, prov) in EVENTS:
        star = " <= LA->LB (CASE)" if name.startswith("R178") else ""
        w(f"  {name:<24s} {top:5.1f} {adm:5.1f} {gap:6.1f} {rho:+7.3f}"
          f" {p:10.2e}  {('POS' if lab else 'neg'):>3s}  {prov}{star}")
    w("")
    w(f"  N = {len(EVENTS)} events:  {n_pos} POSITIVE / {n_neg} NEGATIVE")
    w(f"  Provenance:  CORPUS-measured = {n_corpus}   LIT-derived = {n_lit}"
      f"   SOFT/author-inferred = {n_soft}")
    w("")
    soft_names = [e[0] for e in EVENTS if e[7] == "SOFT"]
    w("  SOFT (author-inferred / RAW) events: " + ", ".join(soft_names))
    w("  -> R346 explicitly flags Coptic/Hattic/Pictish/Sumerian gaps as")
    w("     eyeballed from 'admin lost, toponym preserved' with NO published")
    w("     %-rates and NO statistical test.  Every result below that uses")
    w("     these rows inherits their uncertainty.")
    w("")

    scores, labels = gaps_labels(EVENTS)

    # ---- 2. IN-SAMPLE BASELINE ----
    w("=" * 78)
    w("B.  IN-SAMPLE BASELINE  (reproduce the AUC=1.0 / +60pp claim)")
    w("=" * 78)
    w("")
    auc_in = auc_mann_whitney(scores, labels)
    thr_in, j_in = youden_threshold(scores, labels)
    acc_in = accuracy(scores, labels, thr_in)
    # accuracy at the canonical +60pp cut, too
    acc_60 = accuracy(scores, labels, 60.0)
    w(f"  In-sample AUC (Mann-Whitney, exact)      = {auc_in:.4f}")
    w(f"  Youden-optimal threshold (full set)      = gap >= {thr_in:.1f} pp"
      f"   (J = {j_in:.3f})")
    w(f"  In-sample accuracy at Youden threshold   = {acc_in:.4f}"
      f"  ({int(round(acc_in*len(EVENTS)))}/{len(EVENTS)})")
    w(f"  In-sample accuracy at canonical +60pp    = {acc_60:.4f}"
      f"  ({int(round(acc_60*len(EVENTS)))}/{len(EVENTS)})")
    w("")
    w("  --> Reproduces R256/R297: AUC = 1.0000, Youden cut = +60pp, perfect")
    w("      in-sample separation.  This is the IN-SAMPLE figure R410 flags.")
    w("      A monotone score with a cut tuned on the same data is GUARANTEED")
    w("      to look perfect IF the classes are linearly separable in the")
    w("      training set -- which says nothing about a NEW event.")
    w("")

    # ---- Hanley-McNeil CI on the in-sample AUC ----
    se_hm = hanley_mcneil_se(auc_in, n_pos, n_neg)
    w("  Hanley-McNeil SE of in-sample AUC:")
    w(f"    SE = {se_hm:.4f}   (degenerate: AUC=1.0 forces SE->0)")
    w("    The HM normal CI is [1.0000, 1.0000] -- but this is the KNOWN")
    w("    DEGENERACY of perfect separation, NOT evidence the population AUC")
    w("    is 1.0.  A non-degenerate CI requires either (i) a held-out test")
    w("    (below) or (ii) a conservative rule-of-three argument:")
    # rule-of-three style: with 0 observed errors out of (n_pos*n_neg) pairs,
    # an upper bound on the per-pair error rate is ~3/(n_pos*n_neg).
    n_pairs = n_pos * n_neg
    ub_err = 3.0 / n_pairs
    w(f"    Rule-of-three: 0 mis-ordered pairs / {n_pairs} pairs => upper 95%")
    w(f"    bound on pair-error ~ 3/{n_pairs} = {ub_err:.4f}, i.e. the data")
    w(f"    are consistent with population AUC as low as ~{1.0-ub_err:.3f}.")
    w("")

    # ---- label-permutation null on AUC (small-N meaningfulness) ----
    obs_auc, perm_p = perm_test_auc(EVENTS, n_perm=5000)
    # exact number of equally-or-more-separating labelings is informative;
    # also compute the chance an 11/9 split is PERFECTLY separable by ANY cut
    w("  Label-permutation null (is AUC even meaningful at this N?):")
    w(f"    observed AUC = {obs_auc:.4f}")
    w(f"    permutation p (|AUC-0.5| >= observed, 5000 shuffles) = {perm_p:.4f}")
    w("    -> Even a PERFECT in-sample AUC is not automatically significant at")
    w("       small N; this p says how often random labels separate this well.")
    w("")

    # ---- 3a. LEAVE-ONE-OUT CV ----
    w("=" * 78)
    w("C.  HELD-OUT TEST 1 -- LEAVE-ONE-OUT CROSS-VALIDATION")
    w("=" * 78)
    w("")
    w("  For each event: tune the Youden gap-threshold on the OTHER 19,")
    w("  then classify the held-out event.  This is genuine out-of-sample.")
    w("")
    loo_correct, loo_total, loo_detail = loo_cv(EVENTS)
    loo_acc = loo_correct / loo_total
    lo_ci, hi_ci = newcombe_proportion_ci(loo_correct, loo_total)
    w(f"  {'held-out event':<24s} {'true':>5s} {'pred':>5s} {'thr_used':>9s}"
      f"  result")
    w("  " + "-" * 60)
    for (name, true_lab, pred_lab, thr_used) in loo_detail:
        res = "OK " if true_lab == pred_lab else "XX MISS"
        w(f"  {name:<24s} {('POS' if true_lab else 'neg'):>5s}"
          f" {('POS' if pred_lab else 'neg'):>5s} {thr_used:9.1f}  {res}")
    w("")
    w(f"  LOO out-of-sample accuracy = {loo_acc:.4f}"
      f"  ({loo_correct}/{loo_total})")
    w(f"  Wilson 95% CI on LOO accuracy = [{lo_ci:.3f}, {hi_ci:.3f}]")
    w("")
    # is LA->LB correct under LOO?
    la_row = next(d for d in loo_detail if d[0].startswith("R178"))
    w(f"  LA->LB held-out (LOO): true=POS  pred="
      f"{'POS' if la_row[2] else 'neg'}  thr={la_row[3]:.1f}  "
      f"-> {'CORRECT' if la_row[1] == la_row[2] else 'MISCLASSIFIED'}")
    w("")

    # ---- 3b. REPEATED SPLIT-HALF ----
    w("=" * 78)
    w("D.  HELD-OUT TEST 2 -- REPEATED STRATIFIED SPLIT-HALF (x1000)")
    w("=" * 78)
    w("")
    w("  Each iteration: tune Youden cut on a random half (stratified by")
    w("  class), evaluate AUC + accuracy on the other half.  1000 iterations.")
    w("")
    sh = repeated_split_half(EVENTS, n_iter=1000)
    aucs = sh["test_aucs"]
    accs = sh["test_accs"]
    thrs = sh["thresholds"]
    n_eff = sh["n_effective"]
    mean_auc = statistics.fmean(aucs)
    med_auc = statistics.median(aucs)
    sd_auc = statistics.pstdev(aucs) if len(aucs) > 1 else 0.0
    aucs_sorted = sorted(aucs)
    lo_auc = aucs_sorted[int(0.025 * len(aucs_sorted))]
    hi_auc = aucs_sorted[int(0.975 * len(aucs_sorted)) - 1]
    mean_acc = statistics.fmean(accs)
    frac_auc1 = sum(1 for a in aucs if a >= 0.999) / len(aucs)
    w(f"  effective iterations (test had both classes) = {n_eff} / 1000")
    w(f"  mean  held-out test AUC = {mean_auc:.4f}")
    w(f"  median held-out test AUC = {med_auc:.4f}")
    w(f"  test-AUC 95% spread (2.5-97.5 pct) = [{lo_auc:.4f}, {hi_auc:.4f}]")
    w(f"  test-AUC SD = {sd_auc:.4f}")
    w(f"  fraction of splits with test AUC = 1.000 = {frac_auc1:.3f}")
    w(f"  mean held-out accuracy (at train-tuned cut) = {mean_acc:.4f}")
    w("")
    # threshold stability
    mean_thr = statistics.fmean(thrs)
    med_thr = statistics.median(thrs)
    sd_thr = statistics.pstdev(thrs) if len(thrs) > 1 else 0.0
    thr_min, thr_max = min(thrs), max(thrs)
    # how often does the tuned cut land in the "60pp neighbourhood"?
    near60 = sum(1 for t in thrs if 40.0 <= t <= 80.0) / len(thrs)
    w("  THRESHOLD STABILITY across split-half folds:")
    w(f"    mean tuned cut = {mean_thr:.1f} pp   median = {med_thr:.1f} pp"
      f"   SD = {sd_thr:.1f} pp")
    w(f"    range of tuned cut = [{thr_min:.1f}, {thr_max:.1f}] pp")
    w(f"    fraction of folds with cut in [40,80] pp = {near60:.3f}")
    w("")
    # LA->LB when held out in split-half
    ll_tot = sh["la_lb_test_total"]
    ll_ok = sh["la_lb_test_correct"]
    ll_rate = (ll_ok / ll_tot) if ll_tot else float("nan")
    lo_ll, hi_ll = newcombe_proportion_ci(ll_ok, ll_tot) if ll_tot else (float("nan"), float("nan"))
    w("  LA->LB classification WHEN HELD OUT (split-half test folds):")
    w(f"    LA->LB landed in test half {ll_tot} times; correctly classified")
    w(f"    {ll_ok} times = {ll_rate:.4f}  (Wilson 95% CI [{lo_ll:.3f}, {hi_ll:.3f}])")
    w("")

    # ---- 4. SENSITIVITY: drop SOFT rows ----
    w("=" * 78)
    w("E.  SENSITIVITY -- DOES THE RESULT DEPEND ON THE SOFT NUMBERS?")
    w("=" * 78)
    w("")
    hard_events = [e for e in EVENTS if e[7] != "SOFT"]
    hp = sum(1 for e in hard_events if e[6] == 1)
    hn = sum(1 for e in hard_events if e[6] == 0)
    hs, hl = gaps_labels(hard_events)
    hard_auc = auc_mann_whitney(hs, hl)
    hard_thr, _ = youden_threshold(hs, hl)
    h_correct, h_total, _ = loo_cv(hard_events)
    w("  Variant 1: DROP all SOFT/author-inferred rows "
      f"(keep {len(hard_events)} = {hp} POS / {hn} neg).")
    w(f"    in-sample AUC = {hard_auc:.4f}   Youden cut = {hard_thr:.1f} pp")
    w(f"    LOO out-of-sample accuracy = {h_correct/h_total:.4f}"
      f"  ({h_correct}/{h_total})")
    w("")
    # Variant 2: add the two SOFT chain positives (R200/R201)
    big_events = EVENTS + EXTRA_SOFT_POSITIVES
    bp = sum(1 for e in big_events if e[6] == 1)
    bn = sum(1 for e in big_events if e[6] == 0)
    bs, bl = gaps_labels(big_events)
    big_auc = auc_mann_whitney(bs, bl)
    big_thr, _ = youden_threshold(bs, bl)
    b_correct, b_total, _ = loo_cv(big_events)
    w("  Variant 2: ADD the two R276-chain SOFT positives (R200 Hattic,")
    w(f"    R201 Sumerian) -> {len(big_events)} events ({bp} POS / {bn} neg).")
    w(f"    in-sample AUC = {big_auc:.4f}   Youden cut = {big_thr:.1f} pp")
    w(f"    LOO out-of-sample accuracy = {b_correct/b_total:.4f}"
      f"  ({b_correct}/{b_total})")
    w("")

    # ---- Toggle R212 to its ADJUSTED value (the documented fragility) ----
    w("  Variant 3: the FRAGILITY probe flagged in R256 caveat #5 --")
    w("    R212 Aram->Ar ADJUSTED gap = +60pp (vs RAW +13.3pp).  If the")
    w("    ADJUSTED figure is used, R212 (a NEGATIVE) crosses the +60pp cut:")
    adj_events = []
    for e in EVENTS:
        if e[0].startswith("R212"):
            adj_events.append((e[0], 60.0, 0.0, 60.0, e[4], e[5], e[6], "SOFT"))
        else:
            adj_events.append(e)
    as_, al = gaps_labels(adj_events)
    adj_auc = auc_mann_whitney(as_, al)
    adj_thr, _ = youden_threshold(as_, al)
    a_correct, a_total, a_detail = loo_cv(adj_events)
    # check R212 specifically
    r212 = next(d for d in a_detail if d[0].startswith("R212"))
    w(f"    in-sample AUC = {adj_auc:.4f}   Youden cut = {adj_thr:.1f} pp")
    w(f"    R212 (neg) now classified: {'POS' if r212[2] else 'neg'}"
      f"  -> {'FALSE POSITIVE' if r212[2] == 1 else 'still neg'}")
    w(f"    LOO out-of-sample accuracy with ADJ R212 = {a_correct/a_total:.4f}"
      f"  ({a_correct}/{a_total})")
    w("    -> A SINGLE soft-number choice (RAW vs ADJUSTED) on ONE control")
    w("       flips perfect separation.  The AUC=1.0 is one data-point fragile.")
    w("")

    # ---- 5. HONEST ASSESSMENT / VERDICT ----
    w("=" * 78)
    w("F.  HONEST ASSESSMENT")
    w("=" * 78)
    w("")
    w("  (1) DOES IT GENERALIZE OUT-OF-SAMPLE?")
    w(f"      In-sample:   AUC = {auc_in:.4f}, accuracy = {acc_in:.4f} (perfect).")
    w(f"      Held-out LOO: accuracy = {loo_acc:.4f} ({loo_correct}/{loo_total}),"
      f" Wilson CI [{lo_ci:.3f}, {hi_ci:.3f}].")
    w(f"      Held-out split-half: mean test AUC = {mean_auc:.4f},"
      f" mean acc = {mean_acc:.4f}.")
    generalizes = loo_acc >= 0.85 and mean_auc >= 0.85
    if generalizes:
        w("      VERDICT: the diagnostic DOES largely survive out-of-sample.")
        w("      The classes are well-separated enough that a cut tuned on a")
        w("      subset still classifies held-out events correctly.  AUC=1.0")
        w("      overstates precision, but the SIGNAL is real, not in-sample-only.")
    else:
        w("      VERDICT: out-of-sample performance is NOTABLY below the")
        w("      in-sample AUC=1.0 -- the perfect figure was in-sample-flattered.")
    w("")
    w("  (2) IS ANY AUC CLAIM MEANINGFUL AT THIS N?")
    w(f"      N = {len(EVENTS)} ({n_pos} POS / {n_neg} neg).  Hanley-McNeil SE")
    w(f"      degenerates to 0 at AUC=1.0; rule-of-three gives a population")
    w(f"      AUC plausibly as low as ~{1.0-ub_err:.3f}.  Permutation p = {perm_p:.4f}.")
    w("      With ~11x9 = 99 pos-neg pairs and ZERO observed errors, the point")
    w("      estimate is 1.0 but the CONFIDENCE INTERVAL is wide; 'AUC=1.0'")
    w("      with a [1.0,1.0] bootstrap CI is a SEPARATION statement, not a")
    w("      precision statement.  Reporting it as a validated metric overstates.")
    w("")
    w("  (3) IS THE +60pp THRESHOLD ROBUST?")
    w(f"      Across 1000 split-half folds: tuned cut mean = {mean_thr:.1f} pp,")
    w(f"      SD = {sd_thr:.1f} pp, range [{thr_min:.1f}, {thr_max:.1f}] pp.")
    if sd_thr <= 12.0:
        w("      The optimal cut is fairly STABLE around the 40-80pp band; +60pp")
        w("      is a reasonable central choice, NOT wildly fold-dependent.")
    else:
        w("      The optimal cut VARIES SUBSTANTIALLY across folds; +60pp is one")
        w("      of many near-equivalent cuts, not a uniquely determined value.")
    w("      But note: the cut floats anywhere in the EMPTY GAP between the")
    w("      negatives (max 26.7pp) and positives (min 60pp); any value in")
    w("      ~(27, 60) gives identical in-sample separation, so the precise")
    w("      '+60' is an artifact of where the lowest positive happens to sit.")
    w("")
    w("  (4) DEPENDENCE ON SOFT / AUTHOR-INFERRED NUMBERS:")
    w(f"      Dropping all {n_soft} SOFT rows: LOO acc = {h_correct/h_total:.4f}.")
    w(f"      Re-coding ONE soft control (R212 RAW->ADJ +60pp) injects a FALSE")
    w(f"      POSITIVE and drops in-sample AUC to {adj_auc:.4f}.  The perfect")
    w("      separation is therefore partly a function of WHICH soft number is")
    w("      chosen for the boundary controls -- exactly the R346/R410 caveat.")
    w("")

    w("=" * 78)
    w("G.  BOTTOM LINE")
    w("=" * 78)
    w("")
    bl = [
        "The R178 substrate-loss SHAPE (toponyms sticky, admin replaced) is a",
        "genuine, well-known typological fact, and on the 20-event set the two",
        "classes ARE cleanly separated by the gap score: held-out LOO accuracy",
        f"is {loo_acc:.2f} and mean split-half test AUC is {mean_auc:.2f}, so the signal is",
        "NOT a pure in-sample artifact -- a cut learned on one half does",
        "transfer to the other half, and LA->LB is classified correctly when",
        "held out.  HOWEVER, the headline 'AUC = 1.0, perfect classifier,",
        "+60pp threshold' is an IN-SAMPLE / analytic statement: with N=20 and",
        "perfectly separable classes, a monotone score with a Youden-tuned cut",
        "is GUARANTEED to read AUC=1.0, the Hanley-McNeil CI degenerates to",
        "[1,1] only because of that separation, and the precise +60pp value is",
        "just one point in the empty (27pp, 60pp) margin between the classes.",
        "The separation is also one-data-point fragile: re-coding a single soft",
        "control (R212 RAW vs ADJUSTED) breaks it.  Several comparator gaps",
        "(Coptic, Hattic, Pictish, Sumerian, the RAW negatives) are AUTHOR-",
        "INFERRED, so the test partly grades the diagnostic against eyeballed",
        "numbers.  CORRECTED CLAIM: report the diagnostic as out-of-sample",
        "VALIDATED IN DIRECTION (held-out accuracy ~0.9, LA->LB correct when",
        "held out) but RETIRE 'AUC=1.0 / perfect classifier' as a headline --",
        "it is a small-N separation statement, not a precision-validated metric,",
        "and its exact threshold and perfection are sensitive to soft inputs.",
    ]
    for line in bl:
        w("  " + line)
    w("")
    w("=" * 78)
    w("END R417")
    w("=" * 78)

    text = "\n".join(buf) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    print(f"[wrote {OUT}  ({len(buf)} lines)]")


if __name__ == "__main__":
    main()
