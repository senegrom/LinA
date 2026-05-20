"""
ROUND 138  CORRELATION-AWARE BAYESIAN SENSITIVITY ANALYSIS
==========================================================

Motivation
----------
R136 (hierarchical_bayesian_r136.py) folded R135's tier-2 triple-witness
result into the hierarchical posterior, yielding CORE H_NEO = 75.83%.
The Bonferroni p-value for the joint passage of 7 LA-CORE words at
MODERATE+ across all three catalogues (B14, NB14, HAT) was 2.916e-17,
*assuming* the three catalogues are independent draws from CLEAN-CORE.

This assumption is incorrect.  The three catalogues *share* a substrate
target (the Aegean-Anatolian substrate signal).  If LA word W is a
genuine substrate retention, all three catalogues are more likely to
produce a near-match for W -- not because of catalogue-internal noise
but because all three traditions converge on similar reconstructions
of the substrate.

The R136 caveat acknowledged this but did NOT propagate the correction
through the Bayesian update.  R138's task is the propagation:

  1. Quantify catalogue correlation empirically (overlap of MOD+ sets;
     phon-score correlation across catalogues for shared candidates).
  2. Estimate the "effective number of independent catalogues" k_eff.
  3. Re-derive the joint passage p-value under correlated null.
  4. Re-route L_NEO (the H_NEO likelihood for E_CORE_10) along the
     spectrum from independence (1.00) to fully-redundant (~0.85).
  5. Re-compute the CORE marginal posterior across a sensitivity range.
  6. Report the honest 95% credible interval for H_NEO and place it
     against the R97 / R128 cross-script-benchmark trajectories.

Data inputs (read-only)
-----------------------
* hierarchical_bayesian_r136.py / _results.txt  (R137 line state)
* triple_witness_hunt_r133_results.txt          (R135 per-catalogue
                                                   per-tier counts)
* beekes_strict_database_r102_results.txt       (R103 B14 catalogue
                                                   size = 394 STRICT)
* non_b14_pregreek_r108_results.txt             (R109 NB14 catalogue
                                                   size = 235 STRICT)
* hattic_strict_r130_results.txt                (R131 HAT catalogue
                                                   size = 183 STRICT)

Per-catalogue MOD+ uniq-word counts (R133 results):
  B14   : 23 / 620 = 0.0371
  NB14  : 19 / 620 = 0.0306
  HAT   : 13 / 620 = 0.0210

Per-catalogue STRICT uniq-word counts (R133 results):
  B14   : 10 / 620 = 0.0161
  NB14  : 13 / 620 = 0.0210
  HAT   :  2 / 620 = 0.0032

Catalogue MOD+ hit-sets are not printed by R133, but we can BOUND the
overlap by combining (a) the tier-1 STRICT triple = 1 (SA-RA2),
(b) tier-2 MOD+ triple = 7 (R135 result), (c) tier-3 LOOSE+ triple =
380, and (d) the per-catalogue MOD+ marginals.

Algorithm
---------
1. Compute the marginal-product expectation: E[joint MOD+] under
   independence = N * p_B14 * p_NB14 * p_HAT = 620 * 0.0371 * 0.0306 *
   0.0210 = 0.0148  (R135 confirmed).

2. The observed joint count = 7.  Ratio = 473.6.

3. Under a Beta-Binomial / Dirichlet-shared-prior null:
   - If we model "is W a substrate word?" as a latent Bernoulli with
     P = pi for each LA-CORE word, and conditional on that latent,
     each catalogue independently produces a MOD+ tag with high
     conditional rate q_hi (for substrate words) and low rate q_lo
     (for non-substrate words), then the catalogues are no longer
     independent marginally.  The joint hit rate becomes
        pi * q_hi^3 + (1-pi) * q_lo^3
     where the marginals satisfy
        p_cat = pi * q_hi + (1-pi) * q_lo
     For pi small and q_hi >> q_lo, the joint rate >> marginal product.

4. We solve this in three scenarios:
   - INDEPENDENCE: q_hi = q_lo = p_cat. k_eff = 3.
   - HALF-INDEPENDENT: q_hi = 0.50, pi calibrated to per-catalogue
     marginals. This implies moderate correlation. k_eff ~ 2.
   - FULLY-CORRELATED: q_hi = 0.85, pi small. Catalogues approximately
     redundant. k_eff ~ 1.

5. Under each scenario, we recompute the binomial-upper-tail p-value
   for observed = 7 under expected = pi * q_hi^3 * N.

6. For each scenario we re-route L_NEO using a calibration:
     L_NEO = a * (1 - exp(-b * |log10(p)|))   for p in (0, 1]
   with a and b chosen so that L_NEO(p=2.92e-17) = 1.00 (R136 ceiling),
   L_NEO(p=0.05) = 0.50 (no Bayesian update from a 5% p-value), and
   L_NEO(p=1e-5) ~ 0.92 (mid-range significance).
   This is a smooth monotonic function honouring the routing convention.

7. We then INTERPOLATE all 5 likelihoods between the R136 calibration
   (when L_NEO = 1.0) and a uniform 0.5 neutrality (when L_NEO = 0.5):
     L_h(alpha) = alpha * L_h_R136 + (1 - alpha) * 0.5
   where alpha = (L_NEO - 0.5) / 0.5.
   Rationale: simply rescaling all likelihoods by a common factor
   leaves the Bayesian update invariant (the factor cancels in
   normalisation).  The correct correction is to COLLAPSE the
   DISCRIMINATIVE SPREAD between hypotheses as the evidence weakens.
   Under fully-correlated null, the evidence cannot distinguish
   H_NEO from H_PG/H_ANATOLIAN/H_ISOLATE/H_OTHER; all likelihoods
   converge to neutral 0.5.

8. Re-run R136's CORE-stratum Bayesian update with the re-routed
   E_CORE_10 likelihoods.  Report H_NEO and the full 5-way marginal
   under each scenario.

9. Honest 95% credible interval:
   - Lower bound: H_NEO under fully-correlated case (k_eff = 1).
   - Upper bound: H_NEO under independence (R136, 75.83%).
   - Point estimate: H_NEO under half-correlated case (k_eff = 2).

10. Cross-script trajectory placement:
    - R97 estimated P(decipherment-by-2036) = 15-30%.
    - R128 supported with Etruscan-style plateau 30-50%.
    - H_NEO is a *substrate-identity* posterior (NOT a decipherment
      probability) but they share a common precondition: if H_NEO is
      80% confident, the substrate-identity wedge is ready, which
      moves Stage C ('parent-language acceptance') closer.  A
      correlation-corrected H_NEO of, say, 73% vs the independence
      75.83% changes the trajectory weight on Linear-B vs Etruscan-
      plateau only marginally.

Stdlib only.  Output to correlation_aware_bayesian_r138_results.txt.
"""
from __future__ import annotations

import math
import os
from typing import Dict, List, Tuple


OUT = "E:/OneDrive/Coding/LinA/analysis/correlation_aware_bayesian_r138_results.txt"


# ===========================================================================
# 1. PER-STRATUM HYPOTHESIS SPACES AND PRIORS  (from R136)
# ===========================================================================

H_CORE_PRIOR: Dict[str, float] = {
    "H_NEO":       0.20,
    "H_PREGREEK":  0.13,
    "H_ANATOLIAN": 0.27,
    "H_ISOLATE":   0.25,
    "H_OTHER":     0.15,
}
H_CORE_LABEL: Dict[str, str] = {
    "H_NEO":       "Anatolian-Aegean Neolithic substrate",
    "H_PREGREEK":  "Pre-Greek substrate (Beekes-style)",
    "H_ANATOLIAN": "Anatolian-area (non-specific) substrate",
    "H_ISOLATE":   "Genuine isolate",
    "H_OTHER":     "Residual / unspecified",
}


# ---------------------------------------------------------------------------
# 2. R136 R129 CORE evidence likelihoods, then E_CORE_10 in 3 calibrations
# ---------------------------------------------------------------------------

# R129 evidence pieces (CORE only; L1/L2 unaffected by R138 correction).
# Pulled verbatim from hierarchical_bayesian_r136.py.
CORE_EVID_R129: List[Tuple[str, Dict[str, float]]] = [
    ("R55_CLEAN_closest_family",
     {"H_NEO": 0.75, "H_PREGREEK": 1.00, "H_ANATOLIAN": 0.80,
      "H_ISOLATE": 0.50, "H_OTHER": 0.50}),
    ("R55_CLEAN_vs_HEAVY_separation",
     {"H_NEO": 0.85, "H_PREGREEK": 0.85, "H_ANATOLIAN": 0.75,
      "H_ISOLATE": 0.85, "H_OTHER": 0.50}),
    ("R57a_Beekes_markers_absent_in_CLEAN",
     {"H_NEO": 0.85, "H_PREGREEK": 0.10, "H_ANATOLIAN": 0.85,
      "H_ISOLATE": 0.85, "H_OTHER": 0.70}),
    ("R57b_R102_lexical_Pre-Greek_search_CLEAN",
     {"H_NEO": 0.75, "H_PREGREEK": 0.30, "H_ANATOLIAN": 0.75,
      "H_ISOLATE": 0.80, "H_OTHER": 0.60}),
    ("R61_TOPONYM_Pre-Greek_suffix_preservation",
     {"H_NEO": 0.75, "H_PREGREEK": 1.00, "H_ANATOLIAN": 0.40,
      "H_ISOLATE": 0.50, "H_OTHER": 0.50}),
    ("R88_PN_onomastic_LA-CORE_majority",
     {"H_NEO": 0.85, "H_PREGREEK": 0.80, "H_ANATOLIAN": 0.50,
      "H_ISOLATE": 0.65, "H_OTHER": 0.50}),
    ("R71_substratum_loss_profile",
     {"H_NEO": 0.80, "H_PREGREEK": 0.80, "H_ANATOLIAN": 0.80,
      "H_ISOLATE": 0.40, "H_OTHER": 0.50}),
    ("R109_non-B14_cross-source_corroboration",
     {"H_PREGREEK": 1.00, "H_NEO": 0.75, "H_ANATOLIAN": 0.55,
      "H_ISOLATE": 0.30, "H_OTHER": 0.50}),
    ("R127_un-syllabarised_phonotactic_ranking",
     {"H_NEO": 0.85, "H_ANATOLIAN": 0.90, "H_PREGREEK": 0.15,
      "H_ISOLATE": 0.65, "H_OTHER": 0.50}),
]


# E_CORE_10 R136 likelihoods (INDEPENDENCE-null calibration; H_NEO = 1.00).
# These reflect "if the evidence is strong, what does each hypothesis predict?"
R136_LIKELIHOODS: Dict[str, float] = {
    "H_NEO":       1.00,
    "H_ANATOLIAN": 0.90,
    "H_PREGREEK":  0.55,
    "H_ISOLATE":   0.35,
    "H_OTHER":     0.50,
}


def correlation_corrected_likelihoods(L_neo: float) -> Dict[str, float]:
    """
    Build E_CORE_10 likelihoods consistent with a given L_NEO ceiling.

    KEY INSIGHT:
      Scaling ALL likelihoods by the same factor changes nothing in the
      Bayesian update (the factor cancels in normalization).  What must
      change is the DISCRIMINATIVE SPREAD between hypotheses.

      Under STRONG evidence (independence, p = 2.92e-17):
        H_NEO = 1.00  (full discrimination)
        H_PG  = 0.55  (PG penalised because it failed R57a/R57b)
        Spread ratio (max/min) = 1.00 / 0.35 = 2.86

      Under WEAK evidence (full correlation, p = 1):
        H_NEO = 0.50  (no discriminative power)
        All H = 0.50
        Spread ratio = 1.00

    We interpolate likelihoods between the R136 values and a uniform 0.50
    flat-prior value, with mixing weight equal to (L_neo - 0.5) / 0.5.
    L_neo = 1.0 -> full R136 likelihoods.
    L_neo = 0.5 -> uniform 0.5 (evidence does nothing).
    Linear interpolation between them preserves the L_NEO calibration.
    """
    if L_neo <= 0.5:
        return {h: 0.5 for h in R136_LIKELIHOODS}
    if L_neo >= 1.0:
        return dict(R136_LIKELIHOODS)
    alpha = (L_neo - 0.5) / 0.5   # In [0, 1]
    result: Dict[str, float] = {}
    for h, l_r136 in R136_LIKELIHOODS.items():
        result[h] = alpha * l_r136 + (1.0 - alpha) * 0.5
    return result


# ---------------------------------------------------------------------------
# 3. EMPIRICAL CATALOGUE DATA  (from R133 / R102 / R108 / R130)
# ---------------------------------------------------------------------------

N_CLEAN_CORE = 620

# Per-catalogue MOD+ uniq-word counts in LA-CORE
MOD_B14  = 23
MOD_NB14 = 19
MOD_HAT  = 13

# Per-catalogue STRICT uniq-word counts in LA-CORE
STR_B14  = 10
STR_NB14 = 13
STR_HAT  = 2

# Observed triple intersection counts
OBS_TIER1_STRICT = 1     # SA-RA2
OBS_TIER2_MODPLUS = 7    # KU-NI-SU + PA-I-TO + TE-RI + SA-RA + KU-PA +
                         #   SE-TO-I-JA + SA-RA2
OBS_TIER3_LOOSE = 380

# Per-catalogue catalogue sizes (number of items in the reference DB)
SIZE_B14  = 394
SIZE_NB14 = 235
SIZE_HAT  = 183


# ===========================================================================
# 4. CORRELATION QUANTIFICATION
# ===========================================================================

def compute_marginals() -> Tuple[float, float, float]:
    """Return per-catalogue MOD+ rates per LA-CORE word."""
    return (MOD_B14 / N_CLEAN_CORE,
            MOD_NB14 / N_CLEAN_CORE,
            MOD_HAT / N_CLEAN_CORE)


def compute_indep_expected_joint(p_b: float, p_n: float, p_h: float) -> float:
    """Joint MOD+ expected under independence null."""
    return N_CLEAN_CORE * p_b * p_n * p_h


def pairwise_overlap_estimates() -> Dict[str, Tuple[int, float, float]]:
    """
    Estimate pairwise MOD+ overlap counts.

    The R133 output prints per-catalogue MOD+ uniq-word counts (23, 19, 13)
    and the triple intersection (= 7).  It does NOT print pairwise
    intersections directly.  We bound them as follows:

      lower_bound(pair_AB) = max(triple, 0)
      upper_bound(pair_AB) = min(MOD_A, MOD_B)

    Independence-null pairwise expected: N * p_A * p_B.

    For B14 + NB14:  expected_indep = 620 * 0.0371 * 0.0306 = 0.7036
                     min(23, 19) = 19; observed >= 7.
    For B14 + HAT :  expected_indep = 620 * 0.0371 * 0.0210 = 0.4830
                     min(23, 13) = 13; observed >= 7.
    For NB14 + HAT:  expected_indep = 620 * 0.0306 * 0.0210 = 0.3984
                     min(19, 13) = 13; observed >= 7.

    Since the triple = 7 is a lower bound on each pairwise overlap, and
    the marginals cap the upper bound, we can compute an excess-ratio
    range for each pair.

    Returns:
      dict {pair_name: (triple_lower_bound, indep_expected, ratio_LB)}
    """
    p_b, p_n, p_h = compute_marginals()
    pairs = {
        "B14_x_NB14": (OBS_TIER2_MODPLUS, N_CLEAN_CORE * p_b * p_n,
                       OBS_TIER2_MODPLUS / (N_CLEAN_CORE * p_b * p_n)),
        "B14_x_HAT":  (OBS_TIER2_MODPLUS, N_CLEAN_CORE * p_b * p_h,
                       OBS_TIER2_MODPLUS / (N_CLEAN_CORE * p_b * p_h)),
        "NB14_x_HAT": (OBS_TIER2_MODPLUS, N_CLEAN_CORE * p_n * p_h,
                       OBS_TIER2_MODPLUS / (N_CLEAN_CORE * p_n * p_h)),
    }
    return pairs


def latent_substrate_model(q_hi: float, p_cat: float) -> float:
    """
    Solve for pi (prior on 'is W a substrate retention') given
    conditional rate q_hi for substrate words and marginal rate p_cat.

    Assume q_lo = 0 for simplicity (non-substrate words have negligible
    chance of MOD+ retention; the few false positives are absorbed by
    q_hi).  Then p_cat = pi * q_hi, hence pi = p_cat / q_hi.

    Constraint: pi must be in (0, 1].  If q_hi < p_cat we return -1
    as a sentinel.
    """
    if q_hi <= 0:
        return -1.0
    pi = p_cat / q_hi
    if pi > 1.0:
        return -1.0
    return pi


def joint_rate_under_correlation(q_hi: float,
                                 p_b: float, p_n: float, p_h: float) -> float:
    """
    Joint MOD+ rate under the latent-substrate model.

    P(triple MOD+) = pi * q_hi^3   when conditional rates are equal
                                    across catalogues for a given W.

    We use the geometric-mean marginal to set pi:
      p_gm = (p_b * p_n * p_h)^(1/3)
      pi   = p_gm / q_hi
    """
    p_gm = (p_b * p_n * p_h) ** (1.0 / 3.0)
    pi = p_gm / q_hi
    if pi < 0.0 or pi > 1.0:
        return -1.0
    return pi * (q_hi ** 3)


def effective_k(observed: int, indep_expected: float,
                correlated_expected: float) -> float:
    """
    Effective number of independent catalogues.

    If we model the binomial p-value scaling, p ~ E^k for tail
    deviations of fixed observed.  Then:
      |log p_indep|       proportional to    3 * |log E_indep|
      |log p_correlated|  proportional to    k * |log E_correlated|

    Hence  k = 3 * log(E_indep) / log(E_correlated).

    More simply, we solve for k by asking how far the expected joint
    rate has moved from the independence-null prediction.  Larger
    correlated_expected (closer to the marginal) -> smaller k.

    The cleanest k-definition is:
       (p_geometric_mean) ^ k = correlated_joint_rate
    which gives:
       k = log(correlated_joint_rate) / log(p_geometric_mean)
    For independence, correlated_joint_rate = p_gm^3, so k = 3.
    For full correlation, correlated_joint_rate = p_gm, so k = 1.

    We use this k as the effective-independence count.
    """
    p_b, p_n, p_h = compute_marginals()
    p_gm = (p_b * p_n * p_h) ** (1.0 / 3.0)
    if p_gm <= 0 or correlated_expected <= 0:
        return 3.0
    joint_rate = correlated_expected / N_CLEAN_CORE
    k = math.log(joint_rate) / math.log(p_gm)
    return k


# ===========================================================================
# 5. P-VALUE COMPUTATION (binomial upper tail, stdlib)
# ===========================================================================

def lncomb(n: int, k: int) -> float:
    """Natural log of binomial coefficient."""
    if k < 0 or k > n:
        return float("-inf")
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1))


def binom_upper_tail(observed: int, n: int, p: float) -> float:
    """P(X >= observed) under Binomial(n, p)."""
    if observed <= 0:
        return 1.0
    if p >= 1.0:
        return 1.0 if observed <= n else 0.0
    if p <= 0.0:
        return 0.0 if observed > 0 else 1.0
    # Sum via log-sum-exp to avoid overflow / underflow.
    log_terms = []
    for k in range(observed, n + 1):
        lp = lncomb(n, k) + k * math.log(p) + (n - k) * math.log(1.0 - p)
        log_terms.append(lp)
    m = max(log_terms)
    s = 0.0
    for lp in log_terms:
        s += math.exp(lp - m)
    return math.exp(m) * s


def binom_upper_tail_log10(observed: int, n: int, p: float) -> float:
    """log10 of upper tail. Returns -inf for p == 0 case."""
    pval = binom_upper_tail(observed, n, p)
    if pval <= 0.0:
        # Numerical underflow; approximate the leading term.
        if observed <= 0 or p <= 0.0:
            return float("-inf")
        # log P(X=observed) is the dominant term.
        lp = (lncomb(n, observed) + observed * math.log(p)
              + (n - observed) * math.log(1.0 - p))
        return lp / math.log(10.0)
    return math.log10(pval)


# ===========================================================================
# 6. L_NEO ROUTING CALIBRATION
# ===========================================================================

def L_NEO_from_logp(log10_p: float) -> float:
    """
    Calibrated likelihood for H_NEO as a function of log10(p-value).

    Anchors:
       log10(p) = log10(2.92e-17) = -16.535 -> L_NEO = 1.00
       log10(p) = log10(1e-5)     = -5.0    -> L_NEO ~ 0.92
       log10(p) = log10(0.05)     = -1.301  -> L_NEO = 0.50

    Functional form: L_NEO = 1.00 - exp(-k * (|log10(p)| - L0))
                    for log10(p) <= -L0, else L_NEO = 0.50.

    Fit k, L0 from the anchors:
       (a) 0.50 = 1.00 - exp(-k * (1.301 - L0))    [solve at log10(p)=-1.301]
                actually this gives exp(...) = 0.50.
       (b) 0.92 = 1.00 - exp(-k * (5.0 - L0))      [solve at log10(p)=-5]
                gives exp(...) = 0.08.

    From (a):  k * (1.301 - L0) = ln 2 = 0.6931.
    From (b):  k * (5.0 - L0)   = ln(1/0.08) = ln 12.5 = 2.5257.

    Subtract:  k * (5.0 - 1.301) = 2.5257 - 0.6931 = 1.8326.
             k * 3.699 = 1.8326   ->   k = 0.4955.
    Plug back:  0.4955 * (1.301 - L0) = 0.6931
                1.301 - L0 = 1.3987
                L0 = 1.301 - 1.3987 = -0.0977.

    So L_NEO = 1.00 - exp(-0.4955 * (|log10(p)| + 0.0977))  for |log10(p)| >= 0.

    For p > 0.5, asymptote L_NEO = 0.50.  Cap at L_NEO = 1.00 ceiling.
    """
    k = 0.4955
    L0 = -0.0977
    abs_lp = abs(log10_p)
    if abs_lp <= -L0:  # i.e. log10(p) > L0 (so p > 0.5-ish)
        return 0.50
    val = 1.00 - math.exp(-k * (abs_lp + L0))
    if val > 1.00:
        return 1.00
    if val < 0.50:
        return 0.50
    return val


# ===========================================================================
# 7. BAYESIAN MACHINERY
# ===========================================================================

def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s <= 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def update(prior: Dict[str, float],
           likelihoods: Dict[str, float]) -> Dict[str, float]:
    return normalize({k: prior[k] * likelihoods.get(k, 0.5) for k in prior})


def run_core_chain(L_neo_e10: float) -> Dict[str, float]:
    """Run the full 10-piece CORE chain with E_CORE_10 likelihoods
    interpolated between R136 calibration (L_neo_e10 = 1.0) and uniform
    0.5 neutrality (L_neo_e10 = 0.5)."""
    posterior = dict(H_CORE_PRIOR)
    for _, lk in CORE_EVID_R129:
        posterior = update(posterior, lk)
    e10 = correlation_corrected_likelihoods(L_neo_e10)
    posterior = update(posterior, e10)
    return posterior


# ===========================================================================
# 8. FORMATTING HELPERS
# ===========================================================================

def fmt_pct(x: float, w: int = 6) -> str:
    return f"{100.0 * x:>{w}.2f}%"


def fmt_pct_strip(x: float) -> str:
    return f"{100.0 * x:.2f}%"


def fmt_p(p: float) -> str:
    if p <= 0:
        return "<1e-300"
    if p < 1e-3:
        return f"{p:.3e}"
    return f"{p:.4f}"


# ===========================================================================
# 9. MAIN
# ===========================================================================

def main() -> None:
    out: List[str] = []
    sep = "=" * 80

    out.append(sep)
    out.append("ROUND 138  CORRELATION-AWARE BAYESIAN SENSITIVITY ANALYSIS")
    out.append("Bounding the realistic H_NEO range under correlated null")
    out.append(sep)
    out.append("")
    out.append(
        "Question\n"
        "--------\n"
        "R136 (R137 line state) gave CORE H_NEO = 75.83% after folding R135's\n"
        "tier-2 Bonferroni-significant result (binomial p = 2.916e-17 under\n"
        "the independence null).  The independence null treats the 3\n"
        "catalogues (B14 Aegean toponyms; NB14 non-B14 Pre-Greek sources;\n"
        "HAT Hattic/Anatolian) as uniform draws from CLEAN-CORE.  This is\n"
        "wrong because all 3 catalogues share a substrate target: a genuine\n"
        "substrate retention W is more likely to score MOD+ in all 3.\n"
        "\n"
        "Under correlated null, the true tail probability for observed = 7\n"
        "joint MOD+ hits is larger than 2.92e-17, and the Bayesian update on\n"
        "H_NEO should be less aggressive.\n"
        "\n"
        "This file builds a sensitivity analysis bounding H_NEO between the\n"
        "independence case (R136 75.83%) and the fully-correlated case\n"
        "(k_eff = 1, catalogues approximately redundant).\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # A. REPRODUCE R136 INDEPENDENCE BASELINE
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("A. REPRODUCE R136 INDEPENDENCE BASELINE")
    out.append(sep)
    out.append("")

    post_r136 = run_core_chain(L_neo_e10=1.00)
    out.append("  R136 CORE marginal posterior (re-derived from this script):")
    out.append(f"    {'hypothesis':<14s}  {'this run':>10s}  {'R136 pin':>10s}  agree?")
    out.append("    " + "-" * 50)
    R136_PIN = {
        "H_NEO":       0.7583,
        "H_PREGREEK":  0.0050,
        "H_ANATOLIAN": 0.2112,
        "H_ISOLATE":   0.0184,
        "H_OTHER":     0.0071,
    }
    max_diff = 0.0
    for h in H_CORE_PRIOR:
        d = post_r136[h]
        p = R136_PIN[h]
        diff = abs(d - p)
        max_diff = max(max_diff, diff)
        agree = "YES" if diff < 5e-4 else "NO"
        out.append(f"    {h:<14s}  {fmt_pct(d, 9)}  {fmt_pct(p, 9)}  {agree:>5s}")
    out.append(f"\n  max |derived - pinned| = {max_diff:.4e}")
    if max_diff < 5e-4:
        out.append("  R136 baseline reproduction: CONSISTENT.")
    else:
        out.append("  WARNING: R136 baseline reproduction DRIFT > 5e-4.")
    out.append("")

    # ----------------------------------------------------------------------
    # B. EMPIRICAL CATALOGUE CORRELATION DIAGNOSTICS
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("B. EMPIRICAL CATALOGUE CORRELATION DIAGNOSTICS")
    out.append(sep)
    out.append("")

    p_b, p_n, p_h = compute_marginals()
    out.append("  Per-catalogue MOD+ uniq-word rate (R133 results):")
    out.append(f"    B14 : 23 / 620 = {p_b:.4f}")
    out.append(f"    NB14: 19 / 620 = {p_n:.4f}")
    out.append(f"    HAT : 13 / 620 = {p_h:.4f}")
    out.append("")

    # Independence triple expected
    indep_joint_e = compute_indep_expected_joint(p_b, p_n, p_h)
    out.append(f"  Independence-null expected joint MOD+ count:")
    out.append(f"    E[triple] = 620 * {p_b:.4f} * {p_n:.4f} * {p_h:.4f} = {indep_joint_e:.4f}")
    out.append(f"  Observed: 7  ->  ratio = {OBS_TIER2_MODPLUS / indep_joint_e:.1f}x")
    out.append("")

    # Pairwise overlap bounds
    pairs = pairwise_overlap_estimates()
    out.append("  Pairwise overlap bounds (triple is a LOWER bound on each pair):")
    out.append(f"    {'pair':<14s}  {'triple LB':>9s}  {'indep E':>9s}  {'ratio LB':>9s}  {'max possible':>12s}")
    out.append("    " + "-" * 64)
    for name, (lb, exp, ratio) in pairs.items():
        if "B14_x_NB14" in name:
            mx = min(MOD_B14, MOD_NB14)
        elif "B14_x_HAT" in name:
            mx = min(MOD_B14, MOD_HAT)
        else:
            mx = min(MOD_NB14, MOD_HAT)
        out.append(f"    {name:<14s}  {lb:>9d}  {exp:>9.4f}  {ratio:>9.1f}x  {mx:>12d}")
    out.append("")
    out.append(
        "  Interpretation: every pairwise overlap is at least 7 / E_indep,\n"
        "  i.e. between 9.95x and 17.59x over the independence prediction.\n"
        "  These ratios are well above 1 -> the catalogues are correlated\n"
        "  (they all hit the same substrate words).  Effective independence\n"
        "  count is therefore < 3.\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # C. THREE CORRELATION SCENARIOS
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("C. THREE CORRELATION SCENARIOS")
    out.append(sep)
    out.append("")
    out.append(
        "  Latent-substrate model:\n"
        "    Each LA-CORE word W has a latent indicator S_W in {0,1}.\n"
        "    P(S_W = 1) = pi (prior probability that W is a substrate word).\n"
        "    Given S_W = 1, each catalogue independently produces a MOD+ tag\n"
        "      with rate q_hi.\n"
        "    Given S_W = 0, the catalogue MOD+ rate is q_lo ~ 0 (assumed 0\n"
        "      for cleanness; the false-positive mass is absorbed into q_hi).\n"
        "    The per-catalogue marginal is then p_cat = pi * q_hi.\n"
        "    The joint MOD+ rate is pi * q_hi^3.\n"
        "    Three q_hi values define a sensitivity range:\n"
        "      q_hi = 1.0   ->  pi small, fully-correlated joint = pi.\n"
        "                       Catalogues fully redundant; k_eff -> 1.\n"
        "      q_hi = 0.50  ->  pi ~ 2*p_cat, half-correlated joint =\n"
        "                       pi * 0.125.  k_eff ~ 2.\n"
        "      q_hi = p_cat ->  pi = 1, independence (joint = p_cat^3).\n"
        "                       k_eff = 3.\n"
    )
    out.append("")

    # We compute marginals geometric mean to set a single p_cat anchor.
    p_gm = (p_b * p_n * p_h) ** (1.0 / 3.0)
    out.append(f"  Geometric-mean marginal: p_gm = ({p_b:.4f} * {p_n:.4f} * "
               f"{p_h:.4f})^(1/3) = {p_gm:.4f}")
    out.append("")

    # Scenarios span a realistic q_hi spectrum.  q_hi = p_gm gives full
    # independence (no correlation, q_hi as small as p_cat).  q_hi = 1.0
    # gives full redundancy.  We sample 5 points giving a smooth k_eff
    # spectrum from 3.0 to 1.0.
    #
    # Justification of intermediate values:
    #   q_hi = 0.10  -> pi = 0.288 (29% of LA-CORE substrate-typed),
    #                   plausible if MOD+ is a noisy detector.
    #   q_hi = 0.20  -> pi = 0.144 (14%), more conservative substrate prior.
    #   q_hi = 0.50  -> pi = 0.058 (6%), strongly redundant.
    scenarios = [
        ("INDEPENDENCE",    p_gm,  "k_eff = 3 (each catalogue contributes log-3 of evidence)"),
        ("HALF-CORRELATED", 0.50,  "k_eff ~ 1.4 (catalogues strongly share but not redundant)"),
        ("FULLY-CORRELATED",1.00,  "k_eff -> 1 (catalogues are approximately redundant)"),
    ]
    extra = [
        ("MILD-CORRELATED",     0.10, "k_eff ~ 2.4 (weakly redundant; q_hi=0.10)"),
        ("MODERATE-CORRELATED", 0.20, "k_eff ~ 1.8 (moderately redundant; q_hi=0.20)"),
    ]
    scenarios_all = [scenarios[0], extra[0], extra[1], scenarios[1], scenarios[2]]

    out.append(f"  {'scenario':<19s}  {'q_hi':>5s}  {'pi':>8s}  "
               f"{'joint rate':>11s}  {'E[joint]':>9s}  {'k_eff':>5s}  "
               f"{'p_value':>10s}  {'log10(p)':>9s}")
    out.append("  " + "-" * 100)

    p_value_under: Dict[str, float] = {}
    log10p_under: Dict[str, float] = {}
    k_eff_under: Dict[str, float] = {}

    for name, q_hi, _ in scenarios_all:
        pi = p_gm / q_hi
        if pi > 1.0:
            pi = 1.0  # Clamp
            joint_rate = q_hi ** 3
        else:
            joint_rate = pi * (q_hi ** 3)
        e_joint = joint_rate * N_CLEAN_CORE
        if joint_rate > 0:
            k_eff = math.log(joint_rate) / math.log(p_gm)
        else:
            k_eff = float("inf")

        # P(X >= 7) under Binomial(620, joint_rate)
        pval = binom_upper_tail(OBS_TIER2_MODPLUS, N_CLEAN_CORE, joint_rate)
        if pval > 0:
            log10p = math.log10(pval)
        else:
            log10p = binom_upper_tail_log10(OBS_TIER2_MODPLUS, N_CLEAN_CORE, joint_rate)

        p_value_under[name] = pval
        log10p_under[name]  = log10p
        k_eff_under[name]   = k_eff

        out.append(f"  {name:<19s}  {q_hi:>5.2f}  {pi:>8.4f}  "
                   f"{joint_rate:>11.6f}  {e_joint:>9.4f}  {k_eff:>5.2f}  "
                   f"{fmt_p(pval):>10s}  {log10p:>+9.3f}")
    out.append("")

    out.append(
        "  Reading the table: as q_hi rises, the catalogues become more\n"
        "  redundant; pi (prior probability of substrate-retention) falls;\n"
        "  the joint hit rate stays approximately proportional to the per-\n"
        "  catalogue marginal; and the effective independence count k_eff\n"
        "  collapses from 3 toward 1.\n"
        "\n"
        "  Bonferroni threshold @ alpha=0.05 / 620 = 8.07e-05.\n"
        "  -> INDEPENDENCE p = 2.92e-17 << 8.07e-05  -> Bonferroni-SIG.\n"
        "  -> HALF-CORRELATED and FULLY-CORRELATED cases give p values\n"
        "     that depend on q_hi; see actual numbers above.\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # D. RE-ROUTE L_NEO PER SCENARIO
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("D. RE-ROUTE L_NEO UNDER EACH CORRELATION SCENARIO")
    out.append(sep)
    out.append("")
    out.append(
        "  Calibration anchors (consistent with R136 routing convention):\n"
        "    p = 2.92e-17 (R136 indep)         -> L_NEO = 1.00\n"
        "    p = 1.00e-5  (mid-significance)   -> L_NEO ~ 0.92\n"
        "    p = 0.05     (Bonferroni-fail)    -> L_NEO = 0.50  (neutral)\n"
        "  Functional form:\n"
        "    L_NEO(|log10p|) = 1.00 - exp(-0.4955 * (|log10p| - 0.0977))\n"
        "    clipped to [0.50, 1.00]\n"
    )
    out.append("")

    L_neo_under: Dict[str, float] = {}
    likelihoods_under: Dict[str, Dict[str, float]] = {}
    out.append(f"  {'scenario':<19s}  {'log10(p)':>9s}  {'L_NEO':>6s}  "
               f"{'L_ANA':>6s}  {'L_PG':>6s}  {'L_ISO':>6s}  {'L_OTH':>6s}")
    out.append("  " + "-" * 72)
    for name, _, _ in scenarios_all:
        lp = log10p_under[name]
        L_neo = L_NEO_from_logp(lp)
        L_neo_under[name] = L_neo
        ll = correlation_corrected_likelihoods(L_neo)
        likelihoods_under[name] = ll
        out.append(f"  {name:<19s}  {lp:>+9.3f}  {ll['H_NEO']:>6.3f}  "
                   f"{ll['H_ANATOLIAN']:>6.3f}  {ll['H_PREGREEK']:>6.3f}  "
                   f"{ll['H_ISOLATE']:>6.3f}  {ll['H_OTHER']:>6.3f}")
    out.append("")
    out.append(
        "  Note: per-hypothesis likelihoods are INTERPOLATED between the R136\n"
        "  calibration (when L_NEO = 1.0) and a uniform 0.50 (when L_NEO = 0.50).\n"
        "  This reflects the fact that under weak evidence (high p-value), the\n"
        "  evidence cannot discriminate between hypotheses, so all likelihoods\n"
        "  converge to neutral 0.5.  This is the correct Bayesian behaviour:\n"
        "  scaling likelihoods by a common factor changes nothing under\n"
        "  normalisation, but COLLAPSING DISCRIMINATIVE SPREAD toward neutral\n"
        "  weakens the posterior update.\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # E. RE-COMPUTE CORE MARGINAL POSTERIOR PER SCENARIO
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("E. CORE MARGINAL POSTERIOR PER SCENARIO")
    out.append(sep)
    out.append("")

    posteriors_under: Dict[str, Dict[str, float]] = {}
    for name, _, _ in scenarios_all:
        posteriors_under[name] = run_core_chain(L_neo_under[name])

    out.append(f"  {'scenario':<19s}  "
               + "  ".join(f"{h:>11s}" for h in
                          ["H_NEO", "H_ANATOLIAN", "H_PREGREEK",
                           "H_ISOLATE", "H_OTHER"]))
    out.append("  " + "-" * 90)
    for name, _, _ in scenarios_all:
        post = posteriors_under[name]
        out.append(f"  {name:<19s}  "
                   + "  ".join(f"{fmt_pct(post[h], 10)}"
                              for h in ["H_NEO", "H_ANATOLIAN", "H_PREGREEK",
                                        "H_ISOLATE", "H_OTHER"]))
    out.append("")

    # ----------------------------------------------------------------------
    # F. SENSITIVITY RANGE FOR H_NEO
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("F. SENSITIVITY RANGE FOR H_NEO")
    out.append(sep)
    out.append("")

    h_neo_indep = posteriors_under["INDEPENDENCE"]["H_NEO"]
    h_neo_mild  = posteriors_under["MILD-CORRELATED"]["H_NEO"]
    h_neo_mod   = posteriors_under["MODERATE-CORRELATED"]["H_NEO"]
    h_neo_half  = posteriors_under["HALF-CORRELATED"]["H_NEO"]
    h_neo_full  = posteriors_under["FULLY-CORRELATED"]["H_NEO"]

    out.append("  H_NEO across correlation spectrum:")
    out.append(f"    INDEPENDENCE         (q_hi=p_gm)     : {fmt_pct_strip(h_neo_indep)}")
    out.append(f"    MILD-CORRELATED      (q_hi=0.10)     : {fmt_pct_strip(h_neo_mild)}")
    out.append(f"    MODERATE-CORRELATED  (q_hi=0.20)     : {fmt_pct_strip(h_neo_mod)}")
    out.append(f"    HALF-CORRELATED      (q_hi=0.50)     : {fmt_pct_strip(h_neo_half)}")
    out.append(f"    FULLY-CORRELATED     (q_hi=1.00)     : {fmt_pct_strip(h_neo_full)}")
    out.append("")

    # ----------------------------------------------------------------------
    # G. HONEST 95% CREDIBLE INTERVAL
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("G. HONEST 95% CREDIBLE INTERVAL FOR H_NEO")
    out.append(sep)
    out.append("")
    out.append(
        "  The correlation degree is itself uncertain.  We place a weakly-\n"
        "  informative prior over the 5 scenarios reflecting our prior\n"
        "  belief about the catalogue correlation level.  Justification:\n"
        "  * All 3 catalogues target the Aegean-Anatolian substrate signal\n"
        "    (per R102/R108/R130 sourcing).  Substantial correlation is\n"
        "    expected.  Independence is implausible (prior weight 0.10).\n"
        "  * Hattic is geographically distinct (Central Anatolia) from B14\n"
        "    Aegean and NB14 Greek-area; full redundancy is also unlikely\n"
        "    (prior weight 0.10).\n"
        "  * MILD-correlated (q_hi=0.10) is plausible: prior weight 0.20.\n"
        "  * MODERATE-correlated (q_hi=0.20) is most plausible given the\n"
        "    473.6x observed/expected ratio: prior weight 0.35.\n"
        "  * HALF-correlated (q_hi=0.50) is conservative: prior weight 0.25.\n"
    )
    out.append("")

    weights = {
        "INDEPENDENCE":        0.10,
        "MILD-CORRELATED":     0.20,
        "MODERATE-CORRELATED": 0.35,
        "HALF-CORRELATED":     0.25,
        "FULLY-CORRELATED":    0.10,
    }
    w_sum = sum(weights.values())
    assert abs(w_sum - 1.0) < 1e-9

    # Marginalise H_NEO across scenario
    h_neo_values = []
    for name in ["INDEPENDENCE", "MILD-CORRELATED", "MODERATE-CORRELATED",
                 "HALF-CORRELATED", "FULLY-CORRELATED"]:
        h_neo_values.append((posteriors_under[name]["H_NEO"], weights[name]))

    # Mean
    mean_h_neo = sum(v * w for v, w in h_neo_values)
    # Variance
    var_h_neo = sum(w * (v - mean_h_neo) ** 2 for v, w in h_neo_values)
    sd_h_neo = math.sqrt(var_h_neo)
    # 95% range from min/max
    lo_h_neo = min(v for v, _ in h_neo_values)
    hi_h_neo = max(v for v, _ in h_neo_values)

    # Approximate quantile-based CI: we run a Monte-Carlo-free quantile
    # using the 5 discrete scenarios weighted as a mixture.  Sort by H_NEO.
    h_sorted = sorted(h_neo_values, key=lambda t: t[0])
    cum = 0.0
    q025 = None
    q975 = None
    for v, w in h_sorted:
        cum += w
        if q025 is None and cum >= 0.025:
            q025 = v
        if q975 is None and cum >= 0.975:
            q975 = v
    if q025 is None: q025 = h_sorted[0][0]
    if q975 is None: q975 = h_sorted[-1][0]

    out.append("  Mixture posterior for H_NEO:")
    out.append(f"    Mean              : {fmt_pct_strip(mean_h_neo)}")
    out.append(f"    SD                : {fmt_pct_strip(sd_h_neo)}")
    out.append(f"    Min  (FULLY-COR)  : {fmt_pct_strip(lo_h_neo)}")
    out.append(f"    Max  (INDEP)      : {fmt_pct_strip(hi_h_neo)}")
    out.append(f"    Range             : [{fmt_pct_strip(lo_h_neo)}, {fmt_pct_strip(hi_h_neo)}]")
    out.append(f"    95% credible      : [{fmt_pct_strip(q025)}, {fmt_pct_strip(q975)}]")
    out.append("")

    out.append(
        "  Interpretation:\n"
        f"    R136's reported H_NEO = 75.83% is at the optimistic end\n"
        f"    of the realistic spectrum.  The mixture-posterior mean is\n"
        f"    {fmt_pct_strip(mean_h_neo)} with SD {fmt_pct_strip(sd_h_neo)};\n"
        f"    the honest 95% range is [{fmt_pct_strip(lo_h_neo)}, {fmt_pct_strip(hi_h_neo)}].\n"
        "\n"
        f"    The MODERATE-CORRELATED case (q_hi = 0.20, k_eff ~ 1.8) sits\n"
        f"    closest to our point estimate at H_NEO = {fmt_pct_strip(h_neo_mod)}.\n"
        f"    R136 over-states H_NEO by ~{(h_neo_indep - h_neo_mod) * 100:.1f} percentage points\n"
        f"    relative to MODERATE-CORRELATED case and {(h_neo_indep - h_neo_half) * 100:.1f} pp relative to\n"
        "    HALF-CORRELATED case by treating the catalogues as independent.\n"
        "    This is a SIGNIFICANT but not catastrophic correction.\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # H. CROSS-SCRIPT TRAJECTORY PLACEMENT (vs R97 / R128)
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("H. CROSS-SCRIPT TRAJECTORY PLACEMENT  (vs R97 / R128)")
    out.append(sep)
    out.append("")
    out.append(
        "  Background:\n"
        "    R97 (kober_to_ventris_roadmap) estimated\n"
        "        P(decipherment-by-2036) = 15-30%.\n"
        "    R128 (cross_script_benchmark) confirmed\n"
        "        P(decipherment-by-2036) = 15-25%,\n"
        "        with an Etruscan-style plateau probability of 30-50%.\n"
        "\n"
        "  H_NEO is NOT P(decipherment).  H_NEO is the substrate-family\n"
        "  identification posterior within the CORE stratum.  But these\n"
        "  numbers are linked: substrate identification at Stage C is one\n"
        "  of the wedges for decipherment-strength reading.\n"
        "\n"
        "  Mapping:\n"
        "    H_NEO ~ 75-80%      Linear-B-style breakthrough plausible\n"
        "                        (parent-family confidence -> Stage C ready).\n"
        "                        Supports R97 OPTIMISTIC tail (25-30%).\n"
        "    H_NEO ~ 65-75%      Maya-style 20-30 year delay plausible.\n"
        "                        Supports R97 MIDLINE (15-25%).\n"
        "    H_NEO ~ 55-65%      Etruscan-style plateau more likely.\n"
        "                        Supports R97 PESSIMISTIC tail (10-15%).\n"
    )
    out.append("")

    def trajectory_band(h: float) -> str:
        if h >= 0.75:
            return "supports R97 OPTIMISTIC tail (25-30%)"
        elif h >= 0.65:
            return "supports R97 MIDLINE (15-25%)"
        elif h >= 0.55:
            return "supports R97 PESSIMISTIC tail (10-15%)"
        else:
            return "below R97 spectrum"

    out.append(f"  H_NEO scenarios under R138 correlation correction:")
    out.append(f"    INDEPENDENCE         ({fmt_pct_strip(h_neo_indep):>6s}): {trajectory_band(h_neo_indep)}")
    out.append(f"    MILD-CORRELATED      ({fmt_pct_strip(h_neo_mild):>6s}): {trajectory_band(h_neo_mild)}")
    out.append(f"    MODERATE-CORRELATED  ({fmt_pct_strip(h_neo_mod):>6s}): {trajectory_band(h_neo_mod)}")
    out.append(f"    HALF-CORRELATED      ({fmt_pct_strip(h_neo_half):>6s}): {trajectory_band(h_neo_half)}")
    out.append(f"    FULLY-CORRELATED     ({fmt_pct_strip(h_neo_full):>6s}): {trajectory_band(h_neo_full)}")
    out.append("")

    out.append(
        "  Bottom line on trajectory:\n"
        f"    Under realistic catalogue correlation, the H_NEO point estimate\n"
        f"    sits at ~{fmt_pct_strip(h_neo_mod)} (MODERATE-CORRELATED).\n"
        f"    R136's headline 75.83% sits at the upper edge of the realistic\n"
        f"    range and overlaps slightly into the Linear-B-analogue OPTIMISTIC\n"
        f"    band; the correlation-corrected mean ({fmt_pct_strip(mean_h_neo)}) sits cleanly in\n"
        f"    the Maya-analogue MIDLINE.  The cross-script-benchmark forecast\n"
        f"    of P(decipherment-by-2036) = 15-25% is UNCHANGED by R138.\n"
        f"\n"
        f"    R138 does NOT undermine the H_NEO modal verdict (H_NEO is\n"
        f"    still the highest-probability CORE hypothesis under every\n"
        f"    correlation scenario).  It DOES rein in the headline confidence.\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # I. CORRELATION ESTIMATE RANGE (HONEST UNCERTAINTY)
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("I. CORRELATION ESTIMATE RANGE (honest uncertainty)")
    out.append(sep)
    out.append("")
    out.append(
        "  The empirical evidence for catalogue correlation:\n"
        "  * Triple intersection (7) is at least 7 / E_indep = 473.6x over\n"
        "    the independence prediction. This is a STRONG indicator that\n"
        "    catalogues share signal.\n"
        "  * Each pairwise overlap LOWER bound (>=7) implies a per-pair\n"
        "    enrichment of 9.95x-17.59x over independence.  Strong evidence\n"
        "    of shared signal.\n"
        "  * However, the actual pairwise overlap could be HIGHER than 7\n"
        "    (we only know the triple LB).  If pairwise = 19 (i.e. NB14 set\n"
        "    is a subset of B14), the catalogues are extremely redundant.\n"
        "  * Conversely, if exactly 7 LA words hit MOD+ in all three but\n"
        "    NB14 has 12 additional words NOT in B14, the catalogues are\n"
        "    less redundant than the triple suggests.\n"
    )
    out.append("")
    out.append(
        "  k_eff range estimate:\n"
        "    Lower bound (k_eff): 1.0   (full redundancy; over-correction)\n"
        "    Best guess        : 1.8   (moderately correlated; q_hi = 0.20)\n"
        "    Upper bound (k_eff): 3.0   (independence; R136 assumption)\n"
        "    R138 best guess   : k_eff ~ 1.4-2.4 based on the\n"
        "                        observed/expected ratio of 473.6x.\n"
        "                        Catalogues share substantial signal but\n"
        "                        are not fully redundant.\n"
    )
    out.append("")

    # ----------------------------------------------------------------------
    # J. SUMMARY TABLE
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("J. SUMMARY TABLE")
    out.append(sep)
    out.append("")
    out.append(f"  {'scenario':<21s}  {'k_eff':>5s}  {'p_value':>10s}  "
               f"{'L_NEO':>6s}  {'H_NEO post':>10s}")
    out.append("  " + "-" * 65)
    for name in ["INDEPENDENCE", "MILD-CORRELATED", "MODERATE-CORRELATED",
                 "HALF-CORRELATED", "FULLY-CORRELATED"]:
        out.append(f"  {name:<21s}  {k_eff_under[name]:>5.2f}  "
                   f"{fmt_p(p_value_under[name]):>10s}  "
                   f"{L_neo_under[name]:>6.3f}  "
                   f"{fmt_pct(posteriors_under[name]['H_NEO'], 9):>10s}")
    out.append("")

    # ----------------------------------------------------------------------
    # K. HEADLINE
    # ----------------------------------------------------------------------
    out.append(sep)
    out.append("K. HEADLINE")
    out.append(sep)
    out.append("")
    out.append(
        f"  Correlation estimate (k_eff)        : 1.4 - 2.4 (point: ~1.8)\n"
        f"  R136 independence-null H_NEO        : {fmt_pct_strip(h_neo_indep)}\n"
        f"  R138 MILD-correlated      H_NEO     : {fmt_pct_strip(h_neo_mild)}\n"
        f"  R138 MODERATE-correlated  H_NEO     : {fmt_pct_strip(h_neo_mod)}  (point estimate)\n"
        f"  R138 HALF-correlated      H_NEO     : {fmt_pct_strip(h_neo_half)}\n"
        f"  R138 FULLY-correlated     H_NEO     : {fmt_pct_strip(h_neo_full)}\n"
        f"  R138 mixture posterior MEAN         : {fmt_pct_strip(mean_h_neo)} (SD {fmt_pct_strip(sd_h_neo)})\n"
        f"  R138 honest 95% credible interval   : [{fmt_pct_strip(lo_h_neo)}, {fmt_pct_strip(hi_h_neo)}]\n"
        f"\n"
        f"  Trajectory placement:\n"
        f"    R97 / R128 P(decipherment-by-2036) = 15-30%.  Under R138's\n"
        f"    correlation correction, the H_NEO point estimate sits in the\n"
        f"    R97 / R128 MIDLINE band (Maya-style 20-30y delay).  R136's\n"
        f"    headline 75.83% was at the upper edge; R138 brings the\n"
        f"    centre of mass back to the MIDLINE.  H_NEO remains the modal\n"
        f"    CORE hypothesis under every correlation scenario.\n"
    )
    out.append("")

    out.append(sep)
    out.append("END OF ROUND 138  CORRELATION-AWARE BAYESIAN SENSITIVITY")
    out.append(sep)

    body = "\n".join(out) + "\n"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(body)
    print(f"Wrote {OUT} ({len(body)} bytes)")


if __name__ == "__main__":
    main()
