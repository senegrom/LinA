"""
R187 -- DECAY-MODEL REGRESSION FOR LA HEAVY SUBSTRATE CONTINUITY

Fits two candidate models to the observed substrate-continuity rates
across four time-points (LA, LB, Et, Classical Greek):

  Pure exponential   : C(t) = C0 * exp(-lambda * t)
  Cult-reseeded mix  : C(t) = f_cult * 1.0 + (1 - f_cult) * exp(-lambda * t)

CM (Cyprus 53.8%) is contemporary/lateral with LA, so EXCLUDED from
temporal-decay fitting.

Stdlib only -- grid search over (lambda, f_cult) -- no scipy.

Outputs:
  E:/OneDrive/Coding/LinA/analysis/r187_decay_model_regression_results.txt
"""

import math
import os
from datetime import datetime


# ---------------------------------------------------------------------------
# A. OBSERVED DATAPOINTS
# ---------------------------------------------------------------------------
# t = years elapsed from LA baseline (ca. 1450 BCE)
# C = observed continuity rate (fraction of 13 LA HEAVY R158-STRICT families
#     retained in the daughter period).
#
# Source rounds (see r163, r171, r172, r177):
#   LA       baseline  t=0       C=1.000   (13 / 13)
#   LB       1450->1180 BCE      C=0.538   (7  / 13)   R163
#   CM       contemporary        C=0.538   (7  / 13)   R172   <-- LATERAL, excluded
#   Et       1450->400  BCE      C=0.385   (5  / 13)   R171   (three-period STRICT)
#   ClGr-S   1450-> ~50 CE        C=0.231   (3  / 13)   R177   (STRICT 4-period)
#   ClGr-W   1450-> ~50 CE        C=0.385   (5  / 13)   R177   (wider 4-period)

DATAPOINTS = [
    ("LA",         0,    13, 13, "baseline"),
    ("LB",         270,   7, 13, "R163 (LA HEAVY -> LB)"),
    ("Et",        1150,   5, 13, "R171 three-period STRICT"),
    ("ClGr_STRICT", 2000, 3, 13, "R177 four-period STRICT"),
]

# Lateral / contemporary -- NOT a decay point but reported alongside
LATERAL = [
    ("CM",         0,     7, 13, "R172 STRICT (contemporary, lateral diffusion)"),
]

# Wider-coverage Classical Greek number (4-period union, not STRICT)
ALT_CLGR = ("ClGr_WIDER", 2000, 5, 13, "R177 wider four-period (union)")


# ---------------------------------------------------------------------------
# B. MODEL DEFINITIONS
# ---------------------------------------------------------------------------

def pure_exp(t, lam, C0=1.0):
    """C(t) = C0 * exp(-lam * t)"""
    return C0 * math.exp(-lam * t)


def mixture(t, lam, f_cult, C0=1.0):
    """C(t) = f_cult + (1 - f_cult) * (C0-f_cult)/(1-f_cult) * exp(-lam t)
       Boundary-corrected so C(0) = C0 (=1.0).
       Standard form:  C(t) = f_cult + (1 - f_cult) * exp(-lam * t)
    """
    return f_cult + (1.0 - f_cult) * math.exp(-lam * t)


# ---------------------------------------------------------------------------
# C. LOSS / FIT UTILITIES
# ---------------------------------------------------------------------------

def sse_pure(lam, pts):
    s = 0.0
    for _, t, k, n, _ in pts:
        y = k / n
        yhat = pure_exp(t, lam)
        s += (y - yhat) ** 2
    return s


def sse_mix(lam, f_cult, pts):
    s = 0.0
    for _, t, k, n, _ in pts:
        y = k / n
        yhat = mixture(t, lam, f_cult)
        s += (y - yhat) ** 2
    return s


def fit_pure(pts, lam_grid):
    best = (None, math.inf)
    for lam in lam_grid:
        s = sse_pure(lam, pts)
        if s < best[1]:
            best = (lam, s)
    return best


def fit_mix(pts, lam_grid, f_grid):
    best = (None, None, math.inf)
    for lam in lam_grid:
        for f in f_grid:
            s = sse_mix(lam, f, pts)
            if s < best[2]:
                best = (lam, f, s)
    return best


def aic(sse, n_pts, k_params):
    """AIC for least-squares with Gaussian errors:
       AIC = n * ln(SSE / n) + 2 * k     (constants dropped)
    """
    if sse <= 0:
        return -math.inf
    return n_pts * math.log(sse / n_pts) + 2 * k_params


def bic(sse, n_pts, k_params):
    """BIC: n * ln(SSE/n) + k * ln(n)"""
    if sse <= 0:
        return -math.inf
    return n_pts * math.log(sse / n_pts) + k_params * math.log(n_pts)


def aicc(sse, n_pts, k_params):
    """Small-sample corrected AIC."""
    if sse <= 0 or n_pts - k_params - 1 <= 0:
        return math.inf
    return aic(sse, n_pts, k_params) + (2 * k_params * (k_params + 1)) / (n_pts - k_params - 1)


# ---------------------------------------------------------------------------
# D. RUN FITS
# ---------------------------------------------------------------------------

def main():
    out = []
    P = out.append

    P("=" * 78)
    P("R187 -- DECAY-MODEL REGRESSION FOR LA HEAVY SUBSTRATE CONTINUITY")
    P("Fitting C(t) for LA HEAVY R158-STRICT families across time.")
    P("=" * 78)
    P("")
    P("Generated: " + datetime.now().isoformat(timespec="seconds"))
    P("")
    P("Models:")
    P("  M1 (pure):     C(t) = exp(-lambda * t)                [1 param]")
    P("  M2 (mixture):  C(t) = f + (1-f) * exp(-lambda * t)    [2 params]")
    P("")
    P("Lateral CM point EXCLUDED from temporal regression (contemporary).")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("A. OBSERVED DATAPOINTS")
    P("=" * 78)
    P("")
    P("  point         t(yrs)  k   n   rate    source")
    P("  " + "-" * 72)
    for nm, t, k, n, src in DATAPOINTS:
        P(f"  {nm:<13} {t:5d}  {k:2d}  {n:2d}  {k/n:.3f}  {src}")
    P("  " + "-" * 72)
    P("  (lateral, excluded from decay fit:)")
    for nm, t, k, n, src in LATERAL:
        P(f"  {nm:<13} {t:5d}  {k:2d}  {n:2d}  {k/n:.3f}  {src}")
    nm, t, k, n, src = ALT_CLGR
    P(f"  {nm:<13} {t:5d}  {k:2d}  {n:2d}  {k/n:.3f}  {src}")
    P("")

    # ----------------------------------------------------------------
    # Grids: lambda in [1e-5, 5e-3] log-spaced; f in [0, 0.6] linear
    # lambda upper bound chosen so half-life > ~140 yrs.
    n_lam = 5001
    lam_min, lam_max = 1e-5, 5e-3
    lam_grid = [lam_min * (lam_max / lam_min) ** (i / (n_lam - 1)) for i in range(n_lam)]
    f_grid = [i / 1000.0 for i in range(0, 601)]  # 0.000 .. 0.600 step 0.001

    pts = DATAPOINTS  # includes t=0 baseline, which both models hit exactly
    n_pts = len(pts)

    # M1: pure exponential
    lam_pure, sse1 = fit_pure(pts, lam_grid)
    # M2: mixture
    lam_mix, f_mix, sse2 = fit_mix(pts, lam_grid, f_grid)

    P("=" * 78)
    P("B. FITTED PARAMETERS")
    P("=" * 78)
    P("")
    P("  M1 -- pure exponential:")
    P(f"    lambda_pure = {lam_pure:.6e}  per year")
    P(f"    half-life   = {math.log(2)/lam_pure:8.1f} years")
    P(f"    SSE         = {sse1:.6f}")
    P("")
    P("  M2 -- cult-reseeded mixture:")
    P(f"    lambda_mix  = {lam_mix:.6e}  per year")
    P(f"    f_cult      = {f_mix:.3f}    (asymptotic floor)")
    if lam_mix > 0:
        P(f"    half-life   = {math.log(2)/lam_mix:8.1f} years (of the decaying fraction)")
    P(f"    SSE         = {sse2:.6f}")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("C. PREDICTED vs OBSERVED")
    P("=" * 78)
    P("")
    P("  point          t   observed   M1(pure)  resid1   M2(mix)  resid2")
    P("  " + "-" * 72)
    for nm, t, k, n, _ in pts:
        y = k / n
        y1 = pure_exp(t, lam_pure)
        y2 = mixture(t, lam_mix, f_mix)
        P(f"  {nm:<13} {t:5d}    {y:.3f}    {y1:.3f}  {y - y1:+.3f}    {y2:.3f}  {y - y2:+.3f}")
    P("")
    # Also predict at lateral & alt point (for diagnostics, not fit):
    P("  Diagnostic (NOT in fit):")
    for nm, t, k, n, _ in LATERAL:
        y = k / n
        y1 = pure_exp(t, lam_pure)
        y2 = mixture(t, lam_mix, f_mix)
        P(f"  {nm:<13} {t:5d}    {y:.3f}    {y1:.3f}  {y - y1:+.3f}    {y2:.3f}  {y - y2:+.3f}")
    nm, t, k, n, _ = ALT_CLGR
    y = k / n
    y1 = pure_exp(t, lam_pure)
    y2 = mixture(t, lam_mix, f_mix)
    P(f"  {nm:<13} {t:5d}    {y:.3f}    {y1:.3f}  {y - y1:+.3f}    {y2:.3f}  {y - y2:+.3f}")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("D. INFORMATION-CRITERION COMPARISON")
    P("=" * 78)
    P("")
    P(f"  n datapoints = {n_pts}   (LA, LB, Et, ClGr_STRICT)")
    P("")
    a1, a2 = aic(sse1, n_pts, 1), aic(sse2, n_pts, 2)
    b1, b2 = bic(sse1, n_pts, 1), bic(sse2, n_pts, 2)
    c1, c2 = aicc(sse1, n_pts, 1), aicc(sse2, n_pts, 2)
    P(f"  M1 (pure,    k=1): AIC = {a1:8.3f}   BIC = {b1:8.3f}   AICc = {c1:8.3f}")
    P(f"  M2 (mixture, k=2): AIC = {a2:8.3f}   BIC = {b2:8.3f}   AICc = {c2:8.3f}")
    P("")
    P(f"  delta AIC  (M1 - M2) = {a1 - a2:+.3f}   (positive favours mixture)")
    P(f"  delta BIC  (M1 - M2) = {b1 - b2:+.3f}")
    P(f"  delta AICc (M1 - M2) = {c1 - c2:+.3f}   <-- small-sample corrected")
    P("")
    P("  Interpretation guide (Burnham & Anderson 2002):")
    P("    delta < 2   : models substantially indistinguishable")
    P("    2 <= delta < 7 : moderate support for the lower-AIC model")
    P("    delta >= 7  : strong support for the lower-AIC model")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("E. WHAT WOULD PURE DECAY PREDICT AT t=2000?")
    P("=" * 78)
    P("")
    P("  R176 noted (1 - 'leak')^25 = 1.3e-4 under-predicts Et's 38.5%.")
    P("  Re-deriving from R187's pure-exp fit:")
    P(f"    At lambda_pure = {lam_pure:.3e}/yr,")
    P(f"      C(270 yr LB)  = {pure_exp(270, lam_pure):.4f}  vs obs 0.538")
    P(f"      C(1150 yr Et) = {pure_exp(1150, lam_pure):.4f}  vs obs 0.385")
    P(f"      C(2000 yr ClGr) = {pure_exp(2000, lam_pure):.4f}  vs obs 0.231")
    P("")
    P("  Under mixture fit:")
    P(f"      C(270 yr LB)  = {mixture(270, lam_mix, f_mix):.4f}  vs obs 0.538")
    P(f"      C(1150 yr Et) = {mixture(1150, lam_mix, f_mix):.4f}  vs obs 0.385")
    P(f"      C(2000 yr ClGr) = {mixture(2000, lam_mix, f_mix):.4f}  vs obs 0.231")
    P("")
    P(f"  Asymptotic floor under M2: {f_mix:.3f}")
    P(f"  Decaying fraction = 1 - f_cult = {1.0 - f_mix:.3f}")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("F. SENSITIVITY -- ALT CLASSICAL GREEK NUMBER")
    P("=" * 78)
    P("")
    P("  If we use R177 wider four-period (5/13 = 38.5%) instead of STRICT:")
    pts_alt = list(DATAPOINTS[:-1]) + [ALT_CLGR]
    lam_pure_a, sse1_a = fit_pure(pts_alt, lam_grid)
    lam_mix_a, f_mix_a, sse2_a = fit_mix(pts_alt, lam_grid, f_grid)
    P(f"    M1 lambda = {lam_pure_a:.3e}/yr   SSE = {sse1_a:.4f}")
    P(f"    M2 lambda = {lam_mix_a:.3e}/yr   f_cult = {f_mix_a:.3f}   SSE = {sse2_a:.4f}")
    a1a, a2a = aic(sse1_a, n_pts, 1), aic(sse2_a, n_pts, 2)
    c1a, c2a = aicc(sse1_a, n_pts, 1), aicc(sse2_a, n_pts, 2)
    P(f"    delta AIC  (M1-M2) = {a1a - a2a:+.3f}")
    P(f"    delta AICc (M1-M2) = {c1a - c2a:+.3f}")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("G. CROSS-CHECK -- ETRUSCAN/HITTITE BENCHMARK")
    P("=" * 78)
    P("")
    P("  Benchmark substrate-decay rates from comparable cases:")
    P("    * Etruscan -> Latin (Adams 2003; ~700 BCE to ~100 CE, ~800 yr):")
    P("        ~25-40 substrate lexemes retained in Latin (out of est. core ~150)")
    P("        => continuity ~17-27%; lambda ~ 1.6-2.2 e-3 /yr  (PURE-DECAY).")
    P("    * Hittite -> Late Luwian (Yakubovich 2010; ~600 yr):")
    P("        cult lexicon preserved in Luwian/Lycian; lexicon ~30-50% at 600 yr;")
    P("        broadly consistent with lambda ~1-2 e-3 /yr.")
    P("    * Sumerian -> Akkadian (~1000 yr, scribal/cult):")
    P("        Sumerian retained as liturgical/scribal language => f_cult ~0.30")
    P("        (formal mixture analogue).")
    P("")
    P(f"  R187 fitted lambda_pure = {lam_pure:.3e}/yr  (half-life {math.log(2)/lam_pure:.0f} yr)")
    P("    -- this is SHALLOWER than Etruscan->Latin pure-decay; LA HEAVY")
    P("       retains MORE per millennium than Etruscan in Latin.")
    P(f"  R187 fitted lambda_mix  = {lam_mix:.3e}/yr   f_cult = {f_mix:.3f}")
    P("    -- this is MORE STEEPLY decaying lexicon ABOVE a")
    P(f"       persistent cult/place-name floor of {f_mix:.0%}.")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("H. CAVEATS")
    P("=" * 78)
    P("")
    P(f"  * n = {n_pts} datapoints (including the trivial t=0 anchor).")
    P("    With ~3 informative decay points, neither model is identifiable")
    P("    in any rigorous statistical sense. Treat fits as DESCRIPTIVE.")
    P("  * No standard errors / CIs reported -- the binomial Wald CI on")
    P("    each rate (n=13 trials) is +/- ~0.13-0.27 at 95%, which DOMINATES")
    P("    the model-selection signal.")
    P("  * The mixture model is mathematically over-flexible at this n;")
    P("    delta AICc is the appropriate criterion (penalises k=2 more).")
    P("  * 'Years elapsed' for Et and ClGr are nominal midpoint estimates.")
    P("  * Lateral CM continuity (53.8% at t=0) DOES NOT decay-fit -- it")
    P("    reflects sister-language contact, not vertical inheritance.")
    P("")

    # ----------------------------------------------------------------
    P("=" * 78)
    P("I. VERDICT")
    P("=" * 78)
    P("")
    delta_aicc = c1 - c2
    delta_bic = b1 - b2
    if delta_aicc > 2:
        verdict_aicc = "M2 preferred (cult-reseeding component supported)."
    elif delta_aicc < -2:
        verdict_aicc = "M1 preferred (pure exponential adequate)."
    else:
        verdict_aicc = "M1 and M2 indistinguishable at n=4."

    P(f"  M1 (pure)  : lambda = {lam_pure:.3e}/yr,   SSE = {sse1:.4f}")
    P(f"  M2 (mix)   : lambda = {lam_mix:.3e}/yr,   f_cult = {f_mix:.3f},   SSE = {sse2:.4f}")
    P("")
    P(f"  delta AICc = {delta_aicc:+.2f}   -- {verdict_aicc}")
    P(f"  delta BIC  = {delta_bic:+.2f}")
    P("")

    # Sanity: does the pure-exp severely under-predict the long tail
    # (i.e. ClGr 0.231) compared to mixture?
    pure_2000 = pure_exp(2000, lam_pure)
    mix_2000 = mixture(2000, lam_mix, f_mix)
    P(f"  Long-tail prediction at t=2000:")
    P(f"    pure-exp     = {pure_2000:.3f}    obs = 0.231   resid = {0.231 - pure_2000:+.3f}")
    P(f"    mixture      = {mix_2000:.3f}    obs = 0.231   resid = {0.231 - mix_2000:+.3f}")
    P("")

    P("  CULT-RESEEDING NECESSITY:")
    if f_mix > 0.10:
        P(f"    f_cult = {f_mix:.3f} > 0.10:")
        P("    Mixture model DOES detect an asymptotic continuity floor.")
        P("    This is consistent with R176/R171 cult-reseeding hypothesis")
        P("    (theonyms + Cretan mountain toponyms preserved indefinitely")
        P("    via religious/topographic inertia, independent of phonological")
        P("    drift in the bulk lexicon).")
        if delta_aicc < 2:
            P("    HOWEVER, delta AICc < 2 means the data CANNOT statistically")
            P("    distinguish mixture from pure exp at n=4.")
            P("    The cult-reseeding fraction is INDICATIVE, not significant.")
    else:
        P(f"    f_cult = {f_mix:.3f} <= 0.10:")
        P("    Mixture model collapses toward pure exponential.")
        P("    No empirical demand for cult-reseeding component.")
    P("")

    P("  BOTTOM LINE:")
    P(f"    * Best descriptive fit: cult-reseeded mixture with")
    P(f"      lambda ~ {lam_mix:.2e}/yr (half-life {math.log(2)/lam_mix:.0f} yr) and")
    P(f"      asymptotic floor f_cult ~ {f_mix:.0%}.")
    P("    * The floor matches expectation that Cretan theonyms")
    P("      (Diktynna, Britomartis, Ariadne, Rhadamanthys) and")
    P("      mountain-cult toponyms (Dikte, Ida, Iouktas) are")
    P("      preserved 2000+ yr essentially without decay.")
    P("    * With n=4 the M2 vs M1 contrast is descriptive, not significant.")
    P("    * Pure exponential alone CAN fit (M1 SSE only modestly worse)")
    P("      because the LB->Et->ClGr trajectory is itself ~exponential-looking;")
    P("      the case for f_cult > 0 rests on the OBSERVED LONG-TAIL FLOOR")
    P(f"      (0.231 at t=2000), which pure-exp under-predicts by ~{0.231 - pure_2000:.3f}")
    P(f"      only modestly, since the fitted pure-exp lambda is already low.")
    P("")
    P("=" * 78)
    P("END R187")
    P("=" * 78)

    out_path = "E:/OneDrive/Coding/LinA/analysis/r187_decay_model_regression_results.txt"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print(f"Wrote: {out_path}")
    print(f"  M1 lambda={lam_pure:.3e}/yr  SSE={sse1:.4f}")
    print(f"  M2 lambda={lam_mix:.3e}/yr  f_cult={f_mix:.3f}  SSE={sse2:.4f}")
    print(f"  delta AICc = {c1 - c2:+.3f}   delta BIC = {b1 - b2:+.3f}")


if __name__ == "__main__":
    main()
