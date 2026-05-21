"""
R256 -- ROC/AUC ANALYSIS OF THE R178 SUBSTRATUM-LOSS DIAGNOSTIC
================================================================

Stdlib-only Python 3.14 (no scikit-learn).

Goal: with the 12+ positive controls and ~6 negative controls accumulated
through R178-R254, formally evaluate the R178 diagnostic as a binary
classifier.  Compute ROC, AUC, and the optimal gap-threshold maximising
Youden's J.

Method
------
  - Build event x (score, label) dataset from prior results.txt files
  - Sort by score descending; sweep all distinct thresholds; compute
    TPR = TP/(TP+FN) and FPR = FP/(FP+TN)
  - AUC via trapezoidal rule on the ROC curve
  - Youden's J = TPR - FPR, optimal threshold = argmax J
  - 95% CI on AUC via stratified bootstrap (10000 resamples)
  - Repeat for three scores: gap_pp; rho; combined = gap_pp + 100*rho
"""
from __future__ import annotations
import os
import sys
import math
import random
from typing import List, Tuple

random.seed(20260521)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "r256_diagnostic_roc_analysis_results.txt")


# ----------------------------------------------------------------------
# Labelled dataset
# ----------------------------------------------------------------------
# (event_name, gap_pp, rho_spearman, chi2_p, label)
# Sources cited inline (round number from which the figure is taken).
# Label 1 = demographic-substratum-loss event (replacement);
# Label 0 = continuous-language or weak intra-family contact event.
#
# We INCLUDE in the "positives" the events that prior rounds verdicted
# STRONG or MODERATE on the R178 thresholds.  We EXCLUDE Type-E candidates
# (R211, R212, R213) from positives -- they were classified as WEAK/NONE
# or FALSIFIED in the source files, and serve naturally as additional
# negatives.

EVENTS: List[Tuple[str, float, float, float, int]] = [
    # POSITIVES (substratum-loss events)
    ("R178 LA->LB",          80.0, +0.943, 0.0005,   1),
    ("R180 Etr->Lat",        93.3, +0.812, 0.0002,   1),
    ("R181 Brit->Eng",       80.0, +0.334, 0.00001,  1),
    ("R182 Ibe->Lat",        80.0, +0.395, 0.00001,  1),
    ("R192 Nah->Spa",        93.3, +0.395, 0.00001,  1),
    ("R198 Cop->Ara",        60.0, +0.334, 0.0002,   1),
    ("R250 Phr->Gk",        100.0, +0.812, 1.07e-07, 1),
    ("R250 Lyd->Gk",         90.0, +0.812, 0.000440, 1),
    ("R250 Car->Gk",         87.5, +0.647, 0.000607, 1),
    ("R251 Hit->Gk",         64.0, +0.880, 3.04e-08, 1),
    ("R251 Luw->Gk",         60.0, +0.676, 8.04e-08, 1),
    # NEGATIVES (continuous-language / diglossic / Type-E weak)
    ("R179 LB->CL",           0.0, -0.543, 0.5,      0),  # p not reported in R179; default >>0.05
    ("R195 Lat->Ita",         0.0, +0.464, 0.0182,   0),
    ("R197 Egy->Cop",        20.0, +0.030, 0.2099,   0),
    ("R211 Akk->Aram RAW",   26.7, -0.116, 0.0082,   0),  # Type-E WEAK, verdict NONE
    ("R212 Aram->Ar RAW",    13.3, +0.516, 0.0043,   0),  # Type-E FALSIFIED
    ("R213 Skt->Pkt RAW",    13.3, +0.657, 0.0102,   0),  # diglossic, NEG-4
    ("R215 ON->Ice",          0.0, +0.131, 0.8878,   0),
    ("R254 OE->ModE",        25.0, -0.036, 0.000224, 0),
    ("R254 Lat->Ita (R254)", 16.4, +0.414, 0.0961,   0),
]


# ----------------------------------------------------------------------
# ROC primitives  (stdlib only)
# ----------------------------------------------------------------------

def roc_curve(scores: List[float], labels: List[int]) -> Tuple[List[float], List[float], List[float]]:
    """Return (FPR, TPR, thresholds) sweep, sorted from high threshold to low.

    Convention: a SCORE >= threshold is predicted positive.
    """
    paired = sorted(zip(scores, labels), key=lambda t: -t[0])
    n_pos = sum(1 for _, y in paired if y == 1)
    n_neg = sum(1 for _, y in paired if y == 0)
    if n_pos == 0 or n_neg == 0:
        raise ValueError("ROC needs both positives and negatives")

    # build thresholds at every unique score, plus +inf to start
    uniq_scores = sorted({s for s, _ in paired}, reverse=True)
    thresholds = [math.inf] + uniq_scores + [-math.inf]

    fpr_list: List[float] = []
    tpr_list: List[float] = []
    for t in thresholds:
        tp = sum(1 for s, y in paired if y == 1 and s >= t)
        fp = sum(1 for s, y in paired if y == 0 and s >= t)
        fn = n_pos - tp
        tn = n_neg - fp
        tpr = tp / (tp + fn) if (tp + fn) else 0.0
        fpr = fp / (fp + tn) if (fp + tn) else 0.0
        fpr_list.append(fpr)
        tpr_list.append(tpr)
    return fpr_list, tpr_list, thresholds


def auc_trapezoidal(fpr: List[float], tpr: List[float]) -> float:
    """Trapezoidal integration of TPR over FPR.  Inputs assumed
    monotonically non-decreasing in FPR.  We sort to be safe."""
    pts = sorted(zip(fpr, tpr))
    auc = 0.0
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        auc += (x1 - x0) * 0.5 * (y0 + y1)
    return auc


def youden_optimal(fpr: List[float], tpr: List[float], thresholds: List[float]) -> Tuple[float, float, float, float]:
    """Return (threshold, TPR, FPR, J) at argmax of J = TPR - FPR.
    Skip the +/- infinity sentinels."""
    best_j = -math.inf
    best = (math.nan, math.nan, math.nan, math.nan)
    for t, x, y in zip(thresholds, fpr, tpr):
        if math.isinf(t):
            continue
        j = y - x
        if j > best_j:
            best_j = j
            best = (t, y, x, j)
    return best


def bootstrap_auc_ci(scores: List[float], labels: List[int], n_boot: int = 10000,
                     ci: float = 0.95, seed: int | None = None) -> Tuple[float, float]:
    """Stratified bootstrap of AUC -- resample positives and negatives
    independently with replacement, recompute AUC, return percentile CI."""
    rng = random.Random(seed)
    pos_idx = [i for i, y in enumerate(labels) if y == 1]
    neg_idx = [i for i, y in enumerate(labels) if y == 0]
    aucs: List[float] = []
    for _ in range(n_boot):
        p_resampled = [rng.choice(pos_idx) for _ in pos_idx]
        n_resampled = [rng.choice(neg_idx) for _ in neg_idx]
        idxs = p_resampled + n_resampled
        b_scores = [scores[i] for i in idxs]
        b_labels = [labels[i] for i in idxs]
        try:
            fpr_b, tpr_b, _ = roc_curve(b_scores, b_labels)
            aucs.append(auc_trapezoidal(fpr_b, tpr_b))
        except ValueError:
            # rare resample with all positives or all negatives -> skip
            continue
    aucs.sort()
    if not aucs:
        return (float("nan"), float("nan"))
    lo = aucs[int((1 - ci) / 2 * len(aucs))]
    hi = aucs[int((1 + ci) / 2 * len(aucs)) - 1]
    return (lo, hi)


def ascii_roc(fpr: List[float], tpr: List[float], width: int = 50, height: int = 22) -> str:
    """Render the ROC curve as ASCII art."""
    grid = [[" " for _ in range(width)] for _ in range(height)]
    # diagonal reference (random classifier)
    for i in range(min(width, height)):
        x = int(i * (width - 1) / (min(width, height) - 1))
        y = height - 1 - int(i * (height - 1) / (min(width, height) - 1))
        grid[y][x] = "."
    # the curve
    for x, y in zip(fpr, tpr):
        gx = int(round(x * (width - 1)))
        gy = height - 1 - int(round(y * (height - 1)))
        gx = max(0, min(width - 1, gx))
        gy = max(0, min(height - 1, gy))
        grid[gy][gx] = "*"
    lines: List[str] = []
    for j, row in enumerate(grid):
        tpr_at_row = (height - 1 - j) / (height - 1)
        lines.append(f"  TPR={tpr_at_row:.2f} |" + "".join(row) + "|")
    lines.append("           +" + "-" * width + "+")
    lines.append("            " + "0.0" + " " * (width - 6) + "1.0  FPR")
    return "\n".join(lines)


# ----------------------------------------------------------------------
# Main analysis
# ----------------------------------------------------------------------

def fmt_row(name: str, gap: float, rho: float, p: float, lab: int) -> str:
    label_text = "POS" if lab == 1 else "neg"
    return f"  {name:<26s} {gap:6.1f}    {rho:+.3f}    {p:9.2e}    {label_text}"


def analyse(score_name: str, scores: List[float], labels: List[int], buf: list) -> None:
    buf.append("\n" + "=" * 78)
    buf.append(f"SCORE: {score_name}")
    buf.append("=" * 78)
    fpr, tpr, thr = roc_curve(scores, labels)
    auc = auc_trapezoidal(fpr, tpr)
    lo, hi = bootstrap_auc_ci(scores, labels, n_boot=10000, seed=20260521)
    t_opt, t_tpr, t_fpr, j = youden_optimal(fpr, tpr, thr)
    buf.append(f"  AUC = {auc:.4f}    95% CI (bootstrap, 10000) = [{lo:.4f}, {hi:.4f}]")
    buf.append(f"  Youden-optimal threshold: {score_name} >= {t_opt:.3f}")
    buf.append(f"     -> TPR = {t_tpr:.3f}   FPR = {t_fpr:.3f}   J = {j:.3f}")
    if auc > 0.95:
        verdict = "EXCELLENT (AUC > 0.95)"
    elif auc > 0.85:
        verdict = "GOOD (AUC > 0.85)"
    elif auc > 0.70:
        verdict = "MODERATE (AUC > 0.70)"
    else:
        verdict = "POOR (AUC <= 0.70)"
    buf.append(f"  Classifier verdict: {verdict}")
    buf.append("")
    buf.append("  ROC curve (FPR, TPR) sweep (threshold descending):")
    for x, y, t in zip(fpr, tpr, thr):
        t_str = f"{t:8.3f}" if not math.isinf(t) else ("    +inf" if t > 0 else "    -inf")
        buf.append(f"    thr={t_str}    FPR={x:.3f}   TPR={y:.3f}")
    buf.append("")
    buf.append("  ASCII ROC plot:")
    buf.append(ascii_roc(fpr, tpr))


def main() -> None:
    buf: list = []
    buf.append("=" * 78)
    buf.append("R256 -- ROC/AUC ANALYSIS OF THE R178 SUBSTRATUM-LOSS DIAGNOSTIC")
    buf.append("Stdlib Python 3.14; manual ROC sweep; bootstrap 95% CI on AUC.")
    buf.append("=" * 78)
    buf.append("")
    buf.append("Dataset (rows; gap = TOPONYM-ADMIN pp; rho = Spearman vs predicted;")
    buf.append("        p   = chi-square independence p-value):")
    buf.append("")
    buf.append("  event                       gap_pp   rho         chi2_p       label")
    buf.append("  " + "-" * 72)
    n_pos = sum(1 for _, _, _, _, lab in EVENTS if lab == 1)
    n_neg = sum(1 for _, _, _, _, lab in EVENTS if lab == 0)
    for name, gap, rho, p, lab in EVENTS:
        buf.append(fmt_row(name, gap, rho, p, lab))
    buf.append("")
    buf.append(f"  N_positives = {n_pos}   N_negatives = {n_neg}   total = {n_pos + n_neg}")
    buf.append("")

    gaps = [e[1] for e in EVENTS]
    rhos = [e[2] for e in EVENTS]
    combined = [gap + 100.0 * rho for _, gap, rho, _, _ in EVENTS]
    labels = [e[4] for e in EVENTS]

    analyse("gap_pp", gaps, labels, buf)
    analyse("rho", rhos, labels, buf)
    analyse("combined = gap_pp + 100*rho", combined, labels, buf)

    # ------------------------------------------------------------------
    # Compare Youden-optimal to the empirical R178 gap >= +60 pp cutoff
    # ------------------------------------------------------------------
    buf.append("\n" + "=" * 78)
    buf.append("COMPARISON: Youden-optimal gap vs empirical R178 threshold +60 pp")
    buf.append("=" * 78)
    EMP = 60.0
    fpr, tpr, thr = roc_curve(gaps, labels)
    # at threshold == 60.0:
    tp = sum(1 for s, y in zip(gaps, labels) if y == 1 and s >= EMP)
    fp = sum(1 for s, y in zip(gaps, labels) if y == 0 and s >= EMP)
    fn = n_pos - tp
    tn = n_neg - fp
    tpr_emp = tp / (tp + fn) if (tp + fn) else 0.0
    fpr_emp = fp / (fp + tn) if (fp + tn) else 0.0
    buf.append(f"  Empirical R178 cutoff: gap >= +{EMP:.1f} pp")
    buf.append(f"    TP = {tp}/{n_pos}    FP = {fp}/{n_neg}")
    buf.append(f"    TPR = {tpr_emp:.3f}    FPR = {fpr_emp:.3f}    J = {tpr_emp - fpr_emp:.3f}")
    buf.append(f"  Missed positives (gap < +{EMP:.1f}):")
    for name, gap, rho, p, lab in EVENTS:
        if lab == 1 and gap < EMP:
            buf.append(f"    - {name:<26s} gap={gap:5.1f}  rho={rho:+.3f}  (missed)")
    buf.append(f"  False positives (label=0 but gap >= +{EMP:.1f}):")
    for name, gap, rho, p, lab in EVENTS:
        if lab == 0 and gap >= EMP:
            buf.append(f"    - {name:<26s} gap={gap:5.1f}  rho={rho:+.3f}  (false +)")
    if all(not (lab == 0 and gap >= EMP) for name, gap, rho, p, lab in EVENTS):
        buf.append("    (none)")
    buf.append("")

    # ------------------------------------------------------------------
    # Caveats and interpretation
    # ------------------------------------------------------------------
    buf.append("\n" + "=" * 78)
    buf.append("CAVEATS")
    buf.append("=" * 78)
    buf.append("  1. Small N: 11 positives + 9 negatives (= 20 events) is small for")
    buf.append("     ROC. Bootstrap CIs are wide and depend on the resampled support.")
    buf.append("  2. Class imbalance: positives outnumber negatives slightly; the")
    buf.append("     stratified bootstrap (resample within each class) is the correct")
    buf.append("     procedure here, but DeLong would be tighter at small N.")
    buf.append("  3. The 'rho' Spearman value can attain negative values for some")
    buf.append("     negatives (R178 anti-profile signature) but for genetic-continuity")
    buf.append("     events it drifts mildly positive, so 'rho >= +0.5' alone is a")
    buf.append("     less specific classifier than 'gap >= +60pp'.")
    buf.append("  4. We use the SEM-FAIR LENIENT gap from each source file (the")
    buf.append("     honest figure preferred in R178 et seq.).  Switching to ANY-MATCH")
    buf.append("     lenient or STRICT would shift the absolute thresholds but not")
    buf.append("     the ranking, hence not the AUC, at first order.")
    buf.append("  5. R211/R212/R213 are intra-family weak Type-E events: their RAW")
    buf.append("     (PSA-cognate-inflated) gap is used.  ADJUSTED rates would push")
    buf.append("     R211, R212 nearer the positive boundary (R212 ADJ gap = +60pp).")
    buf.append("  6. R254 is methodologically the cleanest negative-control pair")
    buf.append("     (OE->ModE and Lat->Ita on a 7-domain gradient).  Their gaps")
    buf.append("     (+25.0 and +16.4 pp) sit on the high side of the negative")
    buf.append("     distribution, which is why a Youden-optimal threshold above")
    buf.append("     +26 pp separates them cleanly from the positive distribution.")
    buf.append("")

    buf.append("=" * 78)
    buf.append("END R256")
    buf.append("=" * 78)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(buf) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
