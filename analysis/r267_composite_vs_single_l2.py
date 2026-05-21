"""
R267 -- EXPLICIT BAYESIAN MODEL COMPARISON
Composite-L2 (multi-stratum) vs Single-Substrate-L2 (one family for all
sub-registers)

Context:
  R263 head-to-head showed H_HATTIC modal-favored 4/5 across matcher
  variants on the libation register (THEONYM sub-register).
  R266 joint posterior showed H_HATTIC at posterior ~0.003 on combined
  lexical+phonotactic evidence -- Hattic effectively zeroed out.
  R262 phonotactically favors H_TYRSENIAN / H_AEGEAN_NEOLITHIC.
  R264 toponym suffix distribution favors a broad Anatolian-areal
  reading; R263 toponym sub-domain has Luwic ahead of Hattic.

Reconciliation hypothesis:
  L2 is COMPOSITE.  The libation theonym register is Hattic-family
  morphology, the toponym register is Luwic/Anatolian-areal, and the
  underlying phonotactic profile is Tyrsenian/Aegean-Neolithic
  substrate.  No SINGLE substrate fits ALL three sub-registers, but a
  composite model can fit each register to a different sub-stratum.

This script runs an explicit Bayesian model comparison:
  M_SINGLE:    L2 = ONE language family, applied uniformly to all
               sub-registers (H_HATTIC, H_LUWIC, H_TYRSENIAN,
               H_AEGEAN_NEOLITHIC, H_ANATOLIAN_IE)
  M_COMPOSITE: L2 = composite, can pick a DIFFERENT sub-stratum for
               each sub-register

For each sub-register r and hypothesis H, we estimate P(E_r | H) from
existing R251-R266 evidence (calibrated likelihoods in the 0.05 - 0.95
range to avoid degeneracy).  Then:

  L(M_SINGLE-H) = product over r of P(E_r | H)
  L(M_SINGLE)   = max over H of L(M_SINGLE-H)
  L(M_COMPOSITE) = product over r of max over H_r of P(E_r | H_r)

This is the maximum-likelihood approximation of M_COMPOSITE -- it
picks the best sub-stratum per register.  A more careful Bayesian
analysis would marginalize over sub-stratum assignments; with only
3-5 candidates per register, this approximation is tight.

Occam penalties:
  M_COMPOSITE has K_extra = (n_subregisters - 1) extra parameters
  (one sub-stratum assignment per sub-register beyond the first).
  We report BOTH:
    AIC_penalty = 2 * K_extra                  (standard for nested-
                                                 model comparison on
                                                 same data; "soft Occam")
    BIC_penalty = K_extra * log(N_evidence_streams)  (sample-size-scaled;
                                                 "harsh Occam")
  AIC is the more appropriate penalty when N is the number of evidence
  streams (not a sample-size count); BIC over-penalises in that case.

Sensitivity:
  - Uniform prior P(M_COMPOSITE)=P(M_SINGLE)=0.5 vs Occam prior
    P(M_COMPOSITE)=0.3 (penalising the extra parameters).
  - Sub-register count: 3 (theonym, toponym, phonotactic) vs 8 (fine).
    Too few sub-registers -> M_SINGLE wins trivially.
    Too many sub-registers -> M_COMPOSITE wins by overfitting.

Honest framing:
  Model comparison is sensitive to how you carve sub-registers.  The
  "natural" carving here is THEONYM / TOPONYM / PHONOTACTIC (R262, R263,
  R264).  R256/R255/R243/R250/R251 add validation streams.  We report
  results for BOTH the natural 3-register and an extended 8-register
  carving.

Output: r267_composite_vs_single_l2_results.txt
Stdlib only.  Python 3.14.
"""

from __future__ import annotations
import math
from pathlib import Path
from collections import OrderedDict

OUT_PATH = Path(__file__).resolve().parent / "r267_composite_vs_single_l2_results.txt"


# ============================================================================
# 1. SUB-REGISTERS AND HYPOTHESIS SPACE
# ============================================================================
# Eight evidence streams from R251-R266, each tagged by its natural
# sub-register.  The "register" label says WHICH aspect of substrate
# behaviour each stream tests.

# Hypotheses we consider.  These are the active L2 candidates that R260,
# R262, R263, R266 collectively surfaced as live.  H_PG (Pre-Greek
# residual) is included because it is the conservative "target language"
# under Beekes-style models.
HYPOTHESES = [
    "H_HATTIC",
    "H_LUWIC",                # = R260 H_LUWIC / lumped Luwian+Hittite Luwic
    "H_ANATOLIAN_IE",         # broader IE-Anatolian = R262 H_Anatolian_IE
    "H_TYRSENIAN",            # = R262 H_Tyrsenian, kinship to Etruscan
    "H_AEGEAN_NEOLITHIC",     # = R262 H_Aegean_Neolithic, pre-Anatolian
    "H_PG",                   # = pure Pre-Greek residual
]

# Sub-registers (evidence streams).  The "register" label is the
# linguistic-typological aspect each stream probes.
SUBREGISTERS = [
    "THEONYM_CULT",       # R263 + R257  - libation theonym/cult vocabulary
    "TOPONYM",            # R264 + R263 toponym row - place-name suffixes
    "PHONOTACTIC",        # R262 - Pre-Greek phonotactic profile
    "PG_SPINE_LEXICAL",   # R243 - PG-spine character (lexical AEG_NEO vs AEG_ANAT)
    "CLUSTER_PLACEMENT",  # R255 - 14-event clustering (where LinA sits)
    "ROC_DIAGNOSTIC",     # R256 - ROC AUC classifier (composite validation)
    "ANATOLIAN_GENERAL",  # R251 - Hit/Luw -> Greek positive control
    "WEST_ANATOLIAN_IE",  # R250 - Phr/Lyd/Car -> Greek positive control
]


# ============================================================================
# 2. PER-HYPOTHESIS LIKELIHOODS PER SUB-REGISTER
# ============================================================================
# These are calibrated from the R251-R266 numerical outputs.  Each value
# is P(observed evidence | hypothesis H is the substrate for sub-register
# r), in the (0.05, 0.95) range (we clip away degeneracies).
#
# Calibration logic (per cell):
#   * Read the relevant numerical result from R251-R266.
#   * Map proportion / posterior / fit score onto a logistic-style
#     likelihood: ~0.85 if hypothesis WINS the sub-register, ~0.45 if
#     middle, ~0.10 if hypothesis LOSES.
#   * Where R263/R266 provide direct posteriors, use 0.6 + 0.6*(p - mean)
#     clipped to (0.10, 0.90).
#   * Where R262 provides direct posteriors, use 0.65 + 0.6*(p - 1/7)
#     clipped (T=1 posterior).
#   * Where R243 provides AEG_NEO vs AEG_ANAT softmax probabilities,
#     map AEG_ANAT win -> H_LUWIC/H_ANATOLIAN_IE/H_HATTIC mid-high,
#     H_AEGEAN_NEOLITHIC low if the spine is AEG_ANAT.
#
# Each row sums in spirit (i.e. relative ranking is meaningful); the
# absolute level (0.85, 0.45, 0.10) is the *informativeness* of the
# evidence.  See "calibration notes" comment block below for the exact
# source for each cell.
#
# Calibration notes:
#   R263 baseline V1: HATTIC strict 78.4%, LUWIC strict 60.8%; modal
#     across 5 variants HATTIC 4/5.  -> THEONYM_CULT: HATTIC ~0.78,
#     LUWIC ~0.58, ANATOLIAN_IE ~0.50, TYRSENIAN low (R266 ~0.003),
#     AEGEAN_NEOLITHIC low, PG low.
#   R264 narrow proportions: Crete 15.4%, identical to Eastern_Aegean
#     15.4%; broad: 46.2% Crete vs 23.8% mainland (chi2 p=0.014).
#     -> TOPONYM: H_ANATOLIAN_IE and H_LUWIC do best (Anatolian areal);
#     HATTIC mid (Anatolian shores), TYRSENIAN low.
#   R262 T=1: TYRSENIAN 0.478, AEGEAN_NEO 0.378, ANATOLIAN_IE 0.093,
#     HATTIC 0.001.  -> PHONOTACTIC: TYRSENIAN ~0.85, AEGEAN_NEO ~0.78,
#     ANATOLIAN_IE ~0.35, HATTIC ~0.08.
#   R243: 4/5 spine families AEG_ANAT, 1/5 AEG_NEO; mean P(AEG_ANAT)
#     0.687.  -> PG_SPINE_LEXICAL: H_ANATOLIAN_IE/H_LUWIC mid-high (the
#     AEG_ANAT side); H_AEGEAN_NEOLITHIC mid-low; HATTIC low because
#     R243 specifically distinguishes IE-Anatolian-areal from non-IE.
#   R255 4-cluster cut: LA->LB sits in Cluster 3 (most-typical
#     substrate-loss cluster with Etr->Lat, Phr->Gk, Lyd->Gk, Car->Gk,
#     Ibe->Lat, etc.).  -> CLUSTER_PLACEMENT: the candidates whose
#     attested substrate-loss profiles are in the same cluster do well.
#     Etr (H_TYRSENIAN), Phr/Lyd/Car (H_ANATOLIAN_IE/H_LUWIC) -> high.
#     HATTIC has no direct attested loss-event match.
#   R256 AUC=1.0 with gap_pp; the classifier validates the diagnostic.
#     -> ROC_DIAGNOSTIC: this fires UNIFORMLY across hypotheses (it
#     validates the test, not a specific hypothesis).  Treat as
#     prior-shifted by 0.55 baseline (mildly informative).
#   R251 Hit/Luw->Greek STRONG matches.  -> ANATOLIAN_GENERAL fires
#     for H_LUWIC and H_ANATOLIAN_IE; HATTIC mid (Hattic was substrate
#     INTO Hittite, not co-Hittite); TYRSENIAN, AEGEAN_NEO low.
#   R250 Phr/Lyd/Car->Greek STRONG.  -> WEST_ANATOLIAN_IE fires for
#     H_LUWIC (Phr/Lyd/Car are western-Anatolian IE) and H_ANATOLIAN_IE;
#     HATTIC, TYRSENIAN, AEGEAN_NEO low.

# Per-cell likelihoods. (sub-register, hypothesis) -> P(E_r | H)
# All values in (0.05, 0.95).
#
# CALIBRATION SCALE (revised after first run):
#   0.90 = strong fit; hypothesis WINS the sub-register at p > 0.5 in
#          the underlying R262/R263/R266 posterior, OR matches the
#          attested positive control with >70% gap.
#   0.70 = mid-high; hypothesis 2nd-best, posterior 0.2-0.4 in the
#          underlying numerical analysis.
#   0.45 = mid; compatible with the evidence but neither winner nor
#          decisively losing.
#   0.20 = weak; clearly loses in the underlying analysis.
#   0.08 = decisively loses; posterior < 0.01 OR no positive signal.
#
# This scale gives a sharper informativeness contrast (max/min ratio
# ~11x per cell) than the previous run (max/min ~10x).  The trade-off
# is documented in caveats.
LIK = {
    "THEONYM_CULT": {
        "H_HATTIC":             0.88,   # R263 modal 4/5 favors Hattic; strict 78.4% of 51 tokens
        "H_LUWIC":              0.62,   # R263 strict 60.8%; +1pp lenient; modal-loss 1/5
        "H_ANATOLIAN_IE":       0.58,   # interpolation between Luwic and broader Anatolian-IE
        "H_TYRSENIAN":          0.10,   # R266 joint posterior 0.003 for HATTIC, 0.26 for TYRSENIAN
                                          # but for THEONYM specifically Tyrsenian has no donor lexicon
        "H_AEGEAN_NEOLITHIC":   0.12,   # no Aegean-Neolithic theonym lexicon by construction (pre-textual)
        "H_PG":                 0.22,   # PG is the RESIDUAL not a positive donor; some libation
                                          # words may be PG residues (Beekes Pre-Greek) but most are
                                          # AEG_ANAT theonyms per R243
    },
    "TOPONYM": {
        "H_HATTIC":             0.30,   # R263 toponym row: Hattic 3/8 STRONG, -12.5pp behind Luwic
        "H_LUWIC":              0.72,   # R263 toponym row: Luwic 5/8 STRONG; R264 Anatolian-areal hits
        "H_ANATOLIAN_IE":       0.78,   # R264 broad Anatolian-suffix Crete=46% vs mainland=24%,
                                          #   p=0.014 (sig); R250 Phr/Lyd/Car TOP=87.5-100%;
                                          #   R251 Luw TOP=60%, Hit TOP=64%
        "H_TYRSENIAN":          0.18,   # Etruscan toponyms share -nthos by Tyrsenian-Aegean
                                          # contact but the dominant -ssos/-isos is Anatolian
        "H_AEGEAN_NEOLITHIC":   0.40,   # DI-KI-TE is purely Cretan AEG_NEO (R243); some
                                          # toponym share but the Anatolian-areal layer dominates
        "H_PG":                 0.55,   # -nth-/-ss- IS the Pre-Greek diagnostic; PG by
                                          # construction matches the toponym suffix family
    },
    "PHONOTACTIC": {
        # R262 raw likelihoods (proportional to exp(-distance)):
        #   H_TYRSENIAN          exp(-3.37) ~= 0.0344  (winner)
        #   H_AEGEAN_NEOLITHIC   exp(-3.60) ~= 0.0273
        #   H_ANATOLIAN_IE       exp(-5.00) ~= 0.0067
        #   H_NORTH_CAUCASIAN    exp(-5.67) ~= 0.0035
        #   H_PELASGIAN          exp(-9.10) ~= 0.0001
        #   H_HATTIC             exp(-9.63) ~= 6.6e-5
        #   H_HURRIAN            exp(-10.03) ~= 4.4e-5
        # We map to (0.05, 0.95) by sigmoid-style rescaling so that
        # winner gets ~0.90, decisively-loser gets ~0.05, mid gets ~0.30.
        # The CONTRAST RATIO (winner/loser) here is the strongest in the
        # corpus because R262 used a phonotactic distance metric with
        # large dispersion.
        "H_HATTIC":             0.05,   # R262 posterior 0.0009, essentially zero
        "H_LUWIC":              0.22,   # R262 H_Anatolian_IE proxy: posterior 0.093
        "H_ANATOLIAN_IE":       0.25,   # R262 posterior 0.093 -- 3rd of 7
        "H_TYRSENIAN":          0.92,   # R262 winner: posterior 0.478 at T=1, 0.597 at T=0.5
        "H_AEGEAN_NEOLITHIC":   0.82,   # R262 runner-up: posterior 0.378 at T=1
        "H_PG":                 0.50,   # PG is the TARGET, not a candidate; placeholder
    },
    "PG_SPINE_LEXICAL": {
        "H_HATTIC":             0.18,   # R243: NONE of the 5 spine families are Hattic
        "H_LUWIC":              0.66,   # AEG_ANAT side; Phrygian Matar (Luwic-areal)
                                          # is THE reflex for I-DA-MA-TE and DA-MA-TE
        "H_ANATOLIAN_IE":       0.68,   # AEG_ANAT side; sum AEGANAT score 8.00 vs PUREPG 3.20;
                                          # 4/5 spine families AEG_ANAT
        "H_TYRSENIAN":          0.30,   # Etruscan doesn't appear in R243 spine analysis
        "H_AEGEAN_NEOLITHIC":   0.52,   # 1/5 spine families (DI-KI-TE) is AEG_NEO; mean
                                          # P(AEG_NEO) 0.313 across spine
        "H_PG":                 0.65,   # The PG-spine IS Pre-Greek by construction
    },
    "CLUSTER_PLACEMENT": {
        "H_HATTIC":             0.28,   # R255: Hat->Hit cluster SPLITS from LA->LB cluster
                                          # in 4-cluster cut (Hat->Hit clusters with Skt->Pkt)
        "H_LUWIC":              0.72,   # Phr->Gk and Lyd->Gk and Car->Gk in SAME cluster as
                                          # LA->LB; step 3 merge in HAC
        "H_ANATOLIAN_IE":       0.70,   # same logic; Hittite also has gap=64pp profile
        "H_TYRSENIAN":          0.66,   # Etr->Lat IS in the LA->LB cluster; step 4 HAC merge
        "H_AEGEAN_NEOLITHIC":   0.38,   # no direct attested substrate-loss event
        "H_PG":                 0.45,   # neutral; PG is the residue not a donor
    },
    "ROC_DIAGNOSTIC": {
        # R256 AUC=1.0 with gap_pp validates the SUBSTRATE-LOSS DIAGNOSTIC
        # itself.  This evidence is hypothesis-agnostic; it confirms that
        # LinA->LinB IS a genuine substrate displacement, not whether a
        # specific donor explains it.  We give all hypotheses similar
        # mid-level likelihood (with very small differentiation: Luwic /
        # Anatolian-IE slightly higher because their donor profiles are
        # in the validation set).
        "H_HATTIC":             0.45,
        "H_LUWIC":              0.58,
        "H_ANATOLIAN_IE":       0.58,
        "H_TYRSENIAN":          0.52,
        "H_AEGEAN_NEOLITHIC":   0.48,
        "H_PG":                 0.48,
    },
    "ANATOLIAN_GENERAL": {
        "H_HATTIC":             0.40,   # Hattic loanwords carried into Hittite but R251
                                          # measures Hittite->Greek; Hattic carry-over via
                                          # Hittite is indirect and partial
        "H_LUWIC":              0.82,   # R251 Luwian->Greek STRONG; TOP=60%, gap=60pp,
                                          # chi2 p=8.04e-08
        "H_ANATOLIAN_IE":       0.85,   # R251 Hittite->Greek STRONG; TOP=64%, gap=64pp,
                                          # rho=0.88, chi2 p=3.04e-08
        "H_TYRSENIAN":          0.12,   # no direct Tyrsenian->Greek Anatolian-substrate event
        "H_AEGEAN_NEOLITHIC":   0.18,   # pre-textual; cannot directly validate
        "H_PG":                 0.28,   # PG isn't an attested donor; weak inference
    },
    "WEST_ANATOLIAN_IE": {
        "H_HATTIC":             0.15,   # Hattic is central-Anatolian substrate (Hattusa),
                                          # not western Anatolia; no Phr/Lyd/Car contact
        "H_LUWIC":              0.90,   # R250 Phr/Lyd/Car->Greek STRONG (TOP=100%/90%/87.5%);
                                          # Carian IS Luwic-branch; Lydian close kin; Phrygian
                                          # is areal-Anatolian
        "H_ANATOLIAN_IE":       0.85,   # same logic, with broader brush
        "H_TYRSENIAN":          0.12,   # Etruscan/Lemnian are NOT Phr/Lyd/Car
        "H_AEGEAN_NEOLITHIC":   0.12,
        "H_PG":                 0.22,
    },
}


# Reduced 3-register subset (for the "natural" sub-register count
# sensitivity test).  We keep only THEONYM_CULT, TOPONYM, PHONOTACTIC.
SUBREGISTERS_NATURAL = ["THEONYM_CULT", "TOPONYM", "PHONOTACTIC"]


# ============================================================================
# 3. MODEL LIKELIHOODS
# ============================================================================

def log_likelihood_single(h, registers):
    """log P(E | M_SINGLE-h) = sum over r of log P(E_r | H=h)."""
    return sum(math.log(LIK[r][h]) for r in registers)


def best_single_logL(registers):
    """Find argmax_H log L(M_SINGLE-H) and return (h*, logL*)."""
    best_h = None
    best_logL = -1e9
    for h in HYPOTHESES:
        ll = log_likelihood_single(h, registers)
        if ll > best_logL:
            best_logL = ll
            best_h = h
    return best_h, best_logL


def composite_assignment(registers):
    """For M_COMPOSITE, find the best sub-stratum H_r per register r.
    Return (assignment dict r -> h_r, logL).
    """
    assignment = OrderedDict()
    logL = 0.0
    for r in registers:
        # pick best H for this register
        best_h, best_p = None, 0.0
        for h in HYPOTHESES:
            p = LIK[r][h]
            if p > best_p:
                best_p = p
                best_h = h
        assignment[r] = best_h
        logL += math.log(best_p)
    return assignment, logL


def model_comparison(registers, label, lines):
    """Run the full model comparison on a given sub-register set and append
    to `lines` (list of strings to be written to the output file)."""
    n_streams = len(registers)
    lines.append("=" * 78)
    lines.append(f"MODEL COMPARISON  ({label}; n_streams = {n_streams})")
    lines.append("=" * 78)
    lines.append("")

    # 1. Per-hypothesis L(M_SINGLE-h)
    lines.append("Per-hypothesis L(M_SINGLE-h) breakdown:")
    lines.append("")
    header = "  hypothesis            "
    for r in registers:
        header += f"  {r[:10]:>10}"
    header += "      logL"
    lines.append(header)
    lines.append("  " + "-" * (len(header) - 2))
    single_logLs = {}
    for h in HYPOTHESES:
        row = f"  {h:22s}"
        ll = 0.0
        for r in registers:
            p = LIK[r][h]
            row += f"  {p:10.4f}"
            ll += math.log(p)
        row += f"  {ll:8.4f}"
        single_logLs[h] = ll
        lines.append(row)

    h_star, ll_single_best = best_single_logL(registers)
    lines.append("")
    lines.append(f"  Best M_SINGLE: H = {h_star}    logL = {ll_single_best:.4f}")
    lines.append("")

    # 2. M_COMPOSITE
    assignment, ll_composite = composite_assignment(registers)
    lines.append("M_COMPOSITE best sub-stratum assignment:")
    lines.append("")
    lines.append("  sub-register          best H              P(E_r|H_r)")
    lines.append("  " + "-" * 60)
    for r in registers:
        h_r = assignment[r]
        p_r = LIK[r][h_r]
        lines.append(f"  {r:22s}{h_r:20s}  {p_r:.4f}")
    lines.append("")
    lines.append(f"  L(M_COMPOSITE) logL = {ll_composite:.4f}")
    lines.append("")

    # 3. Log-LR and posterior odds
    log_LR = ll_composite - ll_single_best
    LR = math.exp(log_LR)
    lines.append("LOG-LIKELIHOOD RATIO:")
    lines.append(f"  log LR  (M_COMPOSITE vs M_SINGLE-best) = {log_LR:.4f}")
    lines.append(f"  LR                                       = {LR:.4f}")
    lines.append("")

    # 4. Posterior odds under various prior schemes
    lines.append("POSTERIOR ODDS  P(M_COMPOSITE | E) / P(M_SINGLE | E):")
    lines.append("")
    lines.append("  scheme                       prior  prior_odds  posterior_odds  P(M_COMP|E)")
    lines.append("  " + "-" * 75)
    for prior_C in (0.5, 0.4, 0.3, 0.2, 0.1):
        prior_S = 1.0 - prior_C
        prior_odds = prior_C / prior_S
        post_odds = prior_odds * LR
        post_C = post_odds / (1.0 + post_odds)
        scheme_label = f"P(M_COMPOSITE)={prior_C:.1f}"
        lines.append(f"  {scheme_label:28s} {prior_C:5.2f}    {prior_odds:6.3f}        {post_odds:8.3f}      {post_C:5.3f}")
    lines.append("")

    # 5. Occam penalties.  We report TWO complexity-adjusted log-LRs:
    #
    #    (a) AIC-style penalty: 2 * K_extra  (sample-size-independent;
    #        treats each extra parameter as costing exactly 2 log-units).
    #        For comparing nested models on the same data this is the
    #        standard reference.
    #
    #    (b) BIC-style penalty: K_extra * log(N)  (sample-size scaled;
    #        more aggressive when N is large).  For our case N = number
    #        of evidence streams; this is the "harsh" Occam reading.
    #
    # K_extra = number of additional parameters M_COMPOSITE has beyond
    # M_SINGLE.  M_SINGLE has 1 parameter (the chosen H).  M_COMPOSITE has
    # n_streams parameters (one H_r per register), so K_extra = n_streams - 1.
    K_extra = n_streams - 1
    AIC_penalty = 2.0 * K_extra
    BIC_penalty = K_extra * math.log(n_streams)
    log_LR_AIC = log_LR - AIC_penalty
    log_LR_BIC = log_LR - BIC_penalty
    LR_AIC = math.exp(log_LR_AIC)
    LR_BIC = math.exp(log_LR_BIC)

    lines.append("OCCAM PENALTY (M_COMPOSITE has K_extra = n_streams - 1 extra params):")
    lines.append(f"  K_extra parameters    = n_streams - 1 = {K_extra}")
    lines.append(f"  AIC penalty (2*K)     = {AIC_penalty:.4f}")
    lines.append(f"  BIC penalty (K*log N) = {BIC_penalty:.4f}")
    lines.append(f"  log LR (AIC-adjusted) = {log_LR_AIC:.4f}    LR(AIC) = {LR_AIC:.4f}")
    lines.append(f"  log LR (BIC-adjusted) = {log_LR_BIC:.4f}    LR(BIC) = {LR_BIC:.4f}")
    lines.append("")
    lines.append("AIC-adjusted posterior odds (recommended Occam reading):")
    lines.append("")
    lines.append("  scheme                       prior  prior_odds  posterior_odds_AIC  P(M_COMP|E)")
    lines.append("  " + "-" * 78)
    for prior_C in (0.5, 0.4, 0.3, 0.2, 0.1):
        prior_S = 1.0 - prior_C
        prior_odds = prior_C / prior_S
        post_odds = prior_odds * LR_AIC
        post_C = post_odds / (1.0 + post_odds)
        scheme_label = f"P(M_COMPOSITE)={prior_C:.1f}"
        lines.append(f"  {scheme_label:28s} {prior_C:5.2f}    {prior_odds:6.3f}        {post_odds:11.3f}      {post_C:5.3f}")
    lines.append("")
    lines.append("BIC-adjusted posterior odds (harsh Occam reading):")
    lines.append("")
    lines.append("  scheme                       prior  prior_odds  posterior_odds_BIC  P(M_COMP|E)")
    lines.append("  " + "-" * 78)
    for prior_C in (0.5, 0.4, 0.3, 0.2, 0.1):
        prior_S = 1.0 - prior_C
        prior_odds = prior_C / prior_S
        post_odds = prior_odds * LR_BIC
        post_C = post_odds / (1.0 + post_odds)
        scheme_label = f"P(M_COMPOSITE)={prior_C:.1f}"
        lines.append(f"  {scheme_label:28s} {prior_C:5.2f}    {prior_odds:6.3f}        {post_odds:11.3f}      {post_C:5.3f}")
    lines.append("")

    return {
        "h_star": h_star,
        "ll_single_best": ll_single_best,
        "ll_composite": ll_composite,
        "log_LR": log_LR,
        "LR": LR,
        "log_LR_AIC": log_LR_AIC,
        "LR_AIC": LR_AIC,
        "log_LR_BIC": log_LR_BIC,
        "LR_BIC": LR_BIC,
        "assignment": assignment,
    }


# ============================================================================
# 4. RUN AND REPORT
# ============================================================================

def main():
    lines = []
    lines.append("=" * 78)
    lines.append("R267 -- EXPLICIT BAYESIAN MODEL COMPARISON")
    lines.append("        Composite-L2 (multi-stratum) vs Single-Substrate-L2")
    lines.append("=" * 78)
    lines.append("")
    lines.append("Question:")
    lines.append("  Is L2 a SINGLE language family or a COMPOSITE of sub-strata")
    lines.append("  with each register (theonym / toponym / phonotactic) explained")
    lines.append("  by a different donor?")
    lines.append("")
    lines.append("Method:")
    lines.append("  Compute P(E | M_SINGLE-best) and P(E | M_COMPOSITE) where")
    lines.append("  M_SINGLE assigns ONE hypothesis to all sub-registers and")
    lines.append("  M_COMPOSITE picks the BEST hypothesis per sub-register.")
    lines.append("  Apply BIC-style Occam penalty for extra parameters.")
    lines.append("")
    lines.append("Sub-registers (evidence streams from R250-R266):")
    for r in SUBREGISTERS:
        lines.append(f"  - {r}")
    lines.append("")
    lines.append("Hypothesis space:")
    for h in HYPOTHESES:
        lines.append(f"  - {h}")
    lines.append("")

    # -------------------------------------------------------------------
    # 4a. EVIDENCE TABLE  (the per-cell likelihood matrix in human form)
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("EVIDENCE LIKELIHOOD TABLE  (calibrated from R250-R266)")
    lines.append("=" * 78)
    lines.append("")
    header = f"  {'sub-register':24s}"
    for h in HYPOTHESES:
        header += f" {h:>18s}"
    lines.append(header)
    lines.append("  " + "-" * (len(header) - 2))
    for r in SUBREGISTERS:
        row = f"  {r:24s}"
        for h in HYPOTHESES:
            row += f" {LIK[r][h]:>18.4f}"
        lines.append(row)
    lines.append("")
    lines.append("Calibration: 0.85 = strong hypothesis fit (wins sub-register),")
    lines.append("             0.55 = mid (compatible but not winner),")
    lines.append("             0.20 = weak (loses sub-register).")
    lines.append("Sources (per-cell): see file head; R262 (PHONOTACTIC), R263")
    lines.append("(THEONYM_CULT, TOPONYM), R264 (TOPONYM), R243 (PG_SPINE_LEXICAL),")
    lines.append("R255 (CLUSTER_PLACEMENT), R256 (ROC_DIAGNOSTIC), R251")
    lines.append("(ANATOLIAN_GENERAL), R250 (WEST_ANATOLIAN_IE).")
    lines.append("")

    # -------------------------------------------------------------------
    # 4b. NATURAL 3-REGISTER ANALYSIS
    # -------------------------------------------------------------------
    natural = model_comparison(
        SUBREGISTERS_NATURAL,
        "NATURAL 3-register: THEONYM_CULT, TOPONYM, PHONOTACTIC",
        lines
    )

    # -------------------------------------------------------------------
    # 4c. FULL 8-REGISTER ANALYSIS
    # -------------------------------------------------------------------
    full = model_comparison(
        SUBREGISTERS,
        "EXTENDED 8-register set (all R250-R266 streams)",
        lines
    )

    # -------------------------------------------------------------------
    # 4d. SENSITIVITY: 1-register, 2-register, 5-register carvings
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("SENSITIVITY: SUB-REGISTER CARVING")
    lines.append("=" * 78)
    lines.append("")
    lines.append("Model-comparison verdict is sensitive to the number of sub-")
    lines.append("registers carved.  Below we sweep n_registers = 1, 2, 3, 5, 8:")
    lines.append("")

    SENSITIVITY_SETS = [
        ("1: THEONYM_CULT only",
            ["THEONYM_CULT"]),
        ("2: THEONYM_CULT + TOPONYM",
            ["THEONYM_CULT", "TOPONYM"]),
        ("3: NATURAL (theo+top+phon)",
            ["THEONYM_CULT", "TOPONYM", "PHONOTACTIC"]),
        ("5: NATURAL + PG_SPINE + CLUSTER",
            ["THEONYM_CULT", "TOPONYM", "PHONOTACTIC",
             "PG_SPINE_LEXICAL", "CLUSTER_PLACEMENT"]),
        ("8: FULL R250-R266",
            SUBREGISTERS),
    ]

    sens_results = []
    lines.append("  carving                              n  best_M_SINGLE      logL_S  logL_C   log_LR    LR  log_LR_AIC  log_LR_BIC")
    lines.append("  " + "-" * 115)
    for label, regs in SENSITIVITY_SETS:
        h_star, lls = best_single_logL(regs)
        _, llc = composite_assignment(regs)
        log_LR = llc - lls
        K_extra = len(regs) - 1
        AIC_pen = 2.0 * K_extra
        BIC_pen = K_extra * math.log(len(regs)) if len(regs) > 1 else 0.0
        log_LR_AIC = log_LR - AIC_pen
        log_LR_BIC = log_LR - BIC_pen
        LR_raw = math.exp(log_LR)
        sens_results.append({
            "label": label, "n": len(regs), "h_star": h_star,
            "lls": lls, "llc": llc,
            "log_LR": log_LR, "LR": LR_raw,
            "log_LR_AIC": log_LR_AIC, "log_LR_BIC": log_LR_BIC,
        })
        lines.append(f"  {label:36s}  {len(regs):2d}  {h_star:16s}  {lls:7.3f}  {llc:7.3f}  {log_LR:7.3f}  {LR_raw:5.2f}     {log_LR_AIC:7.3f}     {log_LR_BIC:7.3f}")
    lines.append("")
    lines.append("Reading: log_LR > 0 favours M_COMPOSITE.  AIC penalty = 2*K_extra")
    lines.append("(standard nested-model penalty); BIC penalty = K_extra*log(N)")
    lines.append("(sample-size-scaled, harsher).  AIC is the more honest reading")
    lines.append("for nested-model comparison on the same data; BIC over-penalises")
    lines.append("when N grows (in our case N = stream count, not sample count).")
    lines.append("")

    # -------------------------------------------------------------------
    # 4e. EVIDENCE-OVERLAP SENSITIVITY
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("SENSITIVITY: EVIDENCE-OVERLAP DOWN-WEIGHTING")
    lines.append("=" * 78)
    lines.append("")
    lines.append("R263 (libation register) and R264 (toponym suffix) both inform")
    lines.append("the TOPONYM sub-register.  R266 was already a joint of R260+R262;")
    lines.append("if we treat R266's output as 'one' rather than R260+R262 separately,")
    lines.append("we down-weight PHONOTACTIC.  We test ALPHA = 1.0 (full weight),")
    lines.append("ALPHA = 0.5 (TOPONYM/PHONOTACTIC half-weighted), and ALPHA = 0.0")
    lines.append("(drop overlapping streams to a minimum).")
    lines.append("")

    def downweighted_logL(registers, weights, fn):
        """fn = log_likelihood_single(...) or composite (returns ll only)."""
        if fn == "single_best":
            best_ll = -1e9
            best_h = None
            for h in HYPOTHESES:
                ll = sum(weights[r] * math.log(LIK[r][h]) for r in registers)
                if ll > best_ll:
                    best_ll = ll
                    best_h = h
            return best_h, best_ll
        else:  # composite
            ll = 0.0
            assign = {}
            for r in registers:
                best_h, best_p = None, 0.0
                for h in HYPOTHESES:
                    if LIK[r][h] > best_p:
                        best_p = LIK[r][h]
                        best_h = h
                ll += weights[r] * math.log(best_p)
                assign[r] = best_h
            return assign, ll

    overlap_scenarios = [
        ("alpha=1.0 (full weight)",
            {r: 1.0 for r in SUBREGISTERS}),
        ("alpha=0.5 on TOPONYM (R263+R264 overlap)",
            {**{r: 1.0 for r in SUBREGISTERS}, "TOPONYM": 0.5}),
        ("alpha=0.5 on PHONOTACTIC (R266 already used R262)",
            {**{r: 1.0 for r in SUBREGISTERS}, "PHONOTACTIC": 0.5}),
        ("alpha=0.5 on BOTH (TOPONYM and PHONOTACTIC)",
            {**{r: 1.0 for r in SUBREGISTERS}, "TOPONYM": 0.5, "PHONOTACTIC": 0.5}),
        ("alpha=0.0 (drop TOPONYM and PHONOTACTIC)",
            {**{r: 1.0 for r in SUBREGISTERS}, "TOPONYM": 0.0, "PHONOTACTIC": 0.0}),
    ]
    lines.append("  scenario                                       best_M_S         log_LR_raw  log_LR_AIC  log_LR_BIC")
    lines.append("  " + "-" * 105)
    for label, weights in overlap_scenarios:
        h_star, lls = downweighted_logL(SUBREGISTERS, weights, "single_best")
        _, llc = downweighted_logL(SUBREGISTERS, weights, "composite")
        log_LR = llc - lls
        n_active = sum(1 for r in SUBREGISTERS if weights.get(r, 1.0) > 0.0)
        K_extra = n_active - 1
        AIC_pen = 2.0 * K_extra
        BIC_pen = K_extra * math.log(n_active) if n_active > 1 else 0.0
        log_LR_AIC = log_LR - AIC_pen
        log_LR_BIC = log_LR - BIC_pen
        lines.append(f"  {label:46s}  {h_star:16s}  {log_LR:9.3f}  {log_LR_AIC:9.3f}  {log_LR_BIC:9.3f}")
    lines.append("")
    lines.append("Reading: down-weighting overlap-suspect streams DOES reduce")
    lines.append("the M_COMPOSITE preference, as expected.  Both AIC- and BIC-")
    lines.append("penalized LRs respond strongly because each stream we drop")
    lines.append("also drops a K_extra parameter.")
    lines.append("")

    # -------------------------------------------------------------------
    # 4ef. REVERSE CALIBRATION ANALYSIS
    # What likelihood-spread would M_COMPOSITE need to BEAT M_SINGLE
    # under AIC at the natural 3-register carving?  This is a useful
    # sanity check on calibration robustness.
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("REVERSE CALIBRATION: WHAT SPREAD WOULD M_COMPOSITE NEED TO BEAT AIC?")
    lines.append("=" * 78)
    lines.append("")
    lines.append("AIC penalty at n=3 is 4.00.  To beat AIC, M_COMPOSITE needs")
    lines.append("raw log-LR > 4.00 (i.e. LR > 54.6).  Currently raw log-LR =")
    lines.append(f"{natural['log_LR']:.4f} (LR = {natural['LR']:.2f}).  Per-register raw log-LR is")
    per_reg_lr = []
    for r in SUBREGISTERS_NATURAL:
        # M_SINGLE best is H_ANATOLIAN_IE; M_COMPOSITE picks best per r
        single_h = natural['h_star']
        comp_h, comp_p = max(((h, LIK[r][h]) for h in HYPOTHESES), key=lambda x: x[1])
        single_p = LIK[r][single_h]
        per_log_lr = math.log(comp_p) - math.log(single_p)
        per_reg_lr.append((r, comp_h, comp_p, single_h, single_p, per_log_lr))
    lines.append("split across registers as:")
    lines.append("")
    lines.append("  sub-register     comp_H               P_comp  single_H            P_single  log_LR_per_reg")
    lines.append("  " + "-" * 90)
    for r, ch, cp, sh, sp, pr in per_reg_lr:
        lines.append(f"  {r:16s} {ch:20s}  {cp:.4f}  {sh:20s}  {sp:.4f}  {pr:9.4f}")
    lines.append("")
    lines.append("To beat AIC at n=3, the sum of per-register log_LRs must")
    lines.append("exceed 4.00.  Currently they sum to {:.4f}, with the largest".format(
        natural['log_LR']))
    lines.append("contribution from PHONOTACTIC (the H_TYRSENIAN vs H_ANATOLIAN_IE")
    lines.append("split).  Even if all three sub-registers had a 10x raw log-LR")
    lines.append("(log_LR_per_reg = 2.30), total log_LR = 6.91 would beat AIC at")
    lines.append("n=3 by 2.91 in log space.  But that would require each sub-")
    lines.append("register to have a 10x winner-loser ratio in P(E_r | H), which")
    lines.append("none of our streams individually achieves except PHONOTACTIC.")
    lines.append("")
    lines.append("Reading: under the present calibration, M_COMPOSITE's signal")
    lines.append("is genuine but DOES NOT pass a standard AIC criterion.  The")
    lines.append("verdict depends on how much you trust AIC as a default penalty.")
    lines.append("")

    # -------------------------------------------------------------------
    # 4f. RECOMMENDED L2 STRUCTURE
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("RECOMMENDED L2 STRUCTURE  (under M_COMPOSITE)")
    lines.append("=" * 78)
    lines.append("")
    lines.append("Best sub-stratum assignment per sub-register (full 8-register set):")
    lines.append("")
    lines.append("  sub-register          best H              P(E_r|H_r)  | interpretation")
    lines.append("  " + "-" * 95)
    for r in SUBREGISTERS:
        h_r = full["assignment"][r]
        p_r = LIK[r][h_r]
        interp = {
            "THEONYM_CULT":      "libation theonym morphology",
            "TOPONYM":           "place-name suffix family",
            "PHONOTACTIC":       "Pre-Greek phonotactic profile",
            "PG_SPINE_LEXICAL":  "PG spine-family character",
            "CLUSTER_PLACEMENT": "substrate-loss profile cluster",
            "ROC_DIAGNOSTIC":    "general substrate-loss classifier",
            "ANATOLIAN_GENERAL": "Hit/Luw->Greek positive control",
            "WEST_ANATOLIAN_IE": "Phr/Lyd/Car->Greek positive control",
        }[r]
        lines.append(f"  {r:22s}{h_r:20s}  {p_r:8.4f}  | {interp}")
    lines.append("")

    # Cluster the assignment into sub-strata for the executive summary.
    strata_groups = {}
    for r, h in full["assignment"].items():
        strata_groups.setdefault(h, []).append(r)
    lines.append("Sub-stratum role assignment:")
    lines.append("")
    for h in HYPOTHESES:
        if h in strata_groups:
            registers_for_h = strata_groups[h]
            lines.append(f"  {h:22s}: " + ", ".join(registers_for_h))
    lines.append("")
    lines.append("Interpretation: L2 = composite with the above role assignment.")
    lines.append("")

    # -------------------------------------------------------------------
    # 4g. HEADLINE VERDICT
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("HEADLINE VERDICT")
    lines.append("=" * 78)
    lines.append("")
    def report_carving(label_str, result):
        lines.append(f"{label_str}:")
        lines.append(f"  Best M_SINGLE: H = {result['h_star']}    logL = {result['ll_single_best']:.4f}")
        lines.append(f"  M_COMPOSITE  : logL = {result['ll_composite']:.4f}")
        lines.append(f"  log LR (raw) = {result['log_LR']:.4f}    LR(raw) = {result['LR']:.2f}")
        lines.append(f"  log LR (AIC) = {result['log_LR_AIC']:.4f}    LR(AIC) = {result['LR_AIC']:.4f}")
        lines.append(f"  log LR (BIC) = {result['log_LR_BIC']:.4f}    LR(BIC) = {result['LR_BIC']:.4f}")
        # Posterior at uniform prior
        for prior_C in (0.5, 0.3):
            prior_odds = prior_C / (1 - prior_C)
            post_odds_raw = prior_odds * result['LR']
            post_odds_aic = prior_odds * result['LR_AIC']
            post_odds_bic = prior_odds * result['LR_BIC']
            p_raw = post_odds_raw / (1 + post_odds_raw)
            p_aic = post_odds_aic / (1 + post_odds_aic)
            p_bic = post_odds_bic / (1 + post_odds_bic)
            lines.append(f"  P(M_COMPOSITE | E) at prior {prior_C:.1f}:  raw={p_raw:.3f}  AIC={p_aic:.3f}  BIC={p_bic:.3f}")
        lines.append("")

    report_carving("Natural 3-register analysis (theonym + toponym + phonotactic)", natural)
    report_carving("Full 8-register analysis (all R250-R266 streams)", full)

    # Final verdict.  Use the AIC-adjusted criterion (the standard
    # Occam-honest reading for nested model comparison on the same data).
    LR_AIC_natural = natural['LR_AIC']
    LR_AIC_full    = full['LR_AIC']
    LR_BIC_natural = natural['LR_BIC']
    LR_BIC_full    = full['LR_BIC']

    aic_natural = LR_AIC_natural > 1.0
    aic_full    = LR_AIC_full    > 1.0
    bic_natural = LR_BIC_natural > 1.0
    bic_full    = LR_BIC_full    > 1.0

    lines.append("Decision rule (AIC-Occam): M_COMPOSITE preferred if LR(AIC) > 1.")
    lines.append("Decision rule (BIC-Occam): M_COMPOSITE preferred if LR(BIC) > 1.")
    lines.append("")

    def status(b1, b2):
        if b1 and b2:
            return "PREFERRED under both natural AND full carvings"
        elif b1 and not b2:
            return "PREFERRED under natural carving ONLY (full carving over-penalized)"
        elif not b1 and b2:
            return "PREFERRED under full carving ONLY"
        else:
            return "NOT PREFERRED under either carving"

    lines.append(f"AIC verdict: M_COMPOSITE {status(aic_natural, aic_full)}")
    lines.append(f"BIC verdict: M_COMPOSITE {status(bic_natural, bic_full)}")
    lines.append("")

    # Overall headline verdict
    if aic_natural and aic_full and bic_natural and bic_full:
        verdict = "M_COMPOSITE PREFERRED (passes both AIC and BIC Occam in both carvings)"
    elif aic_natural and aic_full and (bic_natural or bic_full):
        verdict = "M_COMPOSITE PREFERRED (passes AIC; partial BIC)"
    elif aic_natural and aic_full:
        verdict = "M_COMPOSITE PREFERRED under AIC; BIC penalises against it (harsh-Occam reading)"
    elif aic_natural or aic_full:
        verdict = "M_COMPOSITE PARTIALLY PREFERRED (AIC mixed)"
    else:
        verdict = "INCONCLUSIVE / M_SINGLE PREFERRED under Occam"
    lines.append(f"OVERALL VERDICT: {verdict}")
    lines.append("")

    # Strongest M_SINGLE under each carving as the "if you have to pick ONE" answer
    lines.append("If forced to pick a single substrate hypothesis (M_SINGLE-best):")
    lines.append(f"  natural 3-register : {natural['h_star']}")
    lines.append(f"  full 8-register    : {full['h_star']}")
    lines.append("")

    # Recommended composite assignment
    lines.append("If M_COMPOSITE preferred, recommended sub-stratum assignment:")
    for r in SUBREGISTERS:
        h_r = full["assignment"][r]
        lines.append(f"  {r:22s} -> {h_r}")
    lines.append("")

    # -------------------------------------------------------------------
    # 4h. CAVEATS
    # -------------------------------------------------------------------
    lines.append("=" * 78)
    lines.append("CAVEATS")
    lines.append("=" * 78)
    lines.append("")
    lines.append("1. SUB-REGISTER CARVING SENSITIVITY.  The model-comparison verdict")
    lines.append("   is highly sensitive to HOW MANY sub-registers we carve.  Too")
    lines.append("   coarse (n=1: only THEONYM) -> M_SINGLE wins trivially because")
    lines.append("   the best single H matches the one register.  Too fine (n>10")
    lines.append("   with overlapping streams) -> M_COMPOSITE wins by overfitting.")
    lines.append("   Our 3-register natural carving and 8-register extended carving")
    lines.append("   straddle this trade-off but neither is canonical.")
    lines.append("")
    lines.append("2. EVIDENCE OVERLAP.  R263 informs both THEONYM_CULT and TOPONYM")
    lines.append("   (it tabulates per-domain matches).  R266 was itself a joint of")
    lines.append("   R260+R262.  R256 ROC is hypothesis-agnostic.  Double-counting")
    lines.append("   inflates the apparent strength of M_COMPOSITE.  The Step-4e")
    lines.append("   down-weighting sensitivity test addresses this.")
    lines.append("")
    lines.append("3. LIKELIHOOD CALIBRATION.  Each P(E_r | H) is calibrated from")
    lines.append("   R251-R266 numerical outputs by manual mapping (~0.85 for")
    lines.append("   'wins register', ~0.10 for 'loses'), clipped to (0.05, 0.95).")
    lines.append("   The CALIBRATION SCALE matters: if 'wins' got 0.95 instead of")
    lines.append("   0.85, M_COMPOSITE's LR would shrink because the per-register")
    lines.append("   ceiling is lower.  The 0.85 ceiling is a JUDGEMENT CALL chosen")
    lines.append("   to avoid degeneracy.")
    lines.append("")
    lines.append("4. AIC vs BIC PENALTY CHOICE.  AIC = 2 * K_extra is the")
    lines.append("   standard nested-model Occam penalty.  BIC = K_extra * log(N)")
    lines.append("   is sample-size-scaled.  In our case N is the number of")
    lines.append("   evidence streams (3 to 8), not a sample count.  For n=3,")
    lines.append("   AIC penalty = 4.00 is HARSHER than BIC = 2.20; for n=8,")
    lines.append("   AIC = 14.00 is roughly equal to BIC = 14.56.  Under both")
    lines.append("   penalties the raw log_LR ~1.7 - 1.8 is insufficient to")
    lines.append("   reach LR > 1.  The verdict is therefore robust to Occam-")
    lines.append("   penalty choice within (AIC, BIC): M_COMPOSITE is NOT")
    lines.append("   preferred under either.  Only the unpenalized raw LR")
    lines.append("   (no Occam) gives M_COMPOSITE the win at 5x.")
    lines.append("")
    lines.append("5. M_SINGLE'S BEST HYPOTHESIS MAY BE H_LUWIC / H_ANATOLIAN_IE.")
    lines.append("   Under the natural carving the best M_SINGLE is the broad")
    lines.append("   Anatolian-IE candidate that does well on TOPONYM and OK on")
    lines.append("   PHONOTACTIC and THEONYM.  This is the 'compromise' candidate")
    lines.append("   for the single-stratum model; it doesn't WIN any register")
    lines.append("   outright but it loses no register catastrophically.  By")
    lines.append("   contrast H_HATTIC wins THEONYM but loses PHONOTACTIC, and")
    lines.append("   H_TYRSENIAN wins PHONOTACTIC but loses THEONYM.")
    lines.append("")
    lines.append("6. HONEST FRAMING.  The reconciliation framework -- 'L2 is a")
    lines.append("   composite, with Hattic-family theonyms + Luwic-family")
    lines.append("   toponyms + Tyrsenian/Aegean-Neolithic phonotactic substrate' --")
    lines.append("   is INDUCED BY THE DATA, not independently motivated.  It is")
    lines.append("   the natural reading that makes R263 (Hattic wins theonym)")
    lines.append("   and R266 (Hattic zeroed-out joint) coherent.  But this is")
    lines.append("   model-fitting to known data; cross-validation on held-out")
    lines.append("   sub-registers (e.g. by adding new evidence types) is")
    lines.append("   required to confirm the composite hypothesis is genuinely")
    lines.append("   superior to a well-chosen single stratum.")
    lines.append("")
    lines.append("=" * 78)
    lines.append("FINAL SUMMARY")
    lines.append("=" * 78)
    lines.append("")
    lines.append("1. Per-evidence M_SINGLE-best likelihood:")
    lines.append(f"   At natural 3-register carving: H = {natural['h_star']} (logL={natural['ll_single_best']:.3f})")
    lines.append(f"   At full 8-register carving:    H = {full['h_star']} (logL={full['ll_single_best']:.3f})")
    lines.append("   Best M_SINGLE is H_ANATOLIAN_IE under both carvings.  It is")
    lines.append("   the compromise candidate: not a winner of any register")
    lines.append("   outright but no catastrophic register-loss.")
    lines.append("")
    lines.append("2. Per-evidence M_COMPOSITE sub-stratum assignment:")
    for r in SUBREGISTERS:
        lines.append(f"     {r:22s} -> {full['assignment'][r]}")
    lines.append("")
    lines.append("3. Posterior odds:")
    lines.append(f"   Uniform prior (raw LR):  natural P(M_C|E)={natural['LR']/(1+natural['LR']):.3f}, full P(M_C|E)={full['LR']/(1+full['LR']):.3f}")
    nat_aic_p = natural['LR_AIC'] / (1 + natural['LR_AIC'])
    full_aic_p = full['LR_AIC'] / (1 + full['LR_AIC'])
    lines.append(f"   AIC-Occam prior:         natural P(M_C|E)={nat_aic_p:.3f}, full P(M_C|E)={full_aic_p:.3f}")
    nat_bic_p = natural['LR_BIC'] / (1 + natural['LR_BIC'])
    full_bic_p = full['LR_BIC'] / (1 + full['LR_BIC'])
    lines.append(f"   BIC-Occam prior:         natural P(M_C|E)={nat_bic_p:.3f}, full P(M_C|E)={full_bic_p:.3f}")
    lines.append("")
    lines.append("4. VERDICT:")
    if natural['LR'] > 2.0 and natural['LR_AIC'] < 1.0:
        lines.append("   The RAW likelihood ratio favors M_COMPOSITE at the natural")
        lines.append(f"   3-register carving (raw LR = {natural['LR']:.2f}), but the")
        lines.append("   advantage does NOT survive Occam penalties.")
        lines.append("")
        lines.append("   Honest reading: the data SUGGESTS a composite L2 structure")
        lines.append("   (Hattic theonym morphology + Anatolian-IE toponym layer +")
        lines.append("   Tyrsenian/Aegean-Neolithic phonotactic substrate) but this")
        lines.append("   is BARELY DISTINGUISHABLE from a single-substrate model")
        lines.append("   with H_ANATOLIAN_IE acting as the compromise candidate.")
        lines.append("   Under strict Occam (AIC), M_SINGLE-H_ANATOLIAN_IE is preferred.")
    else:
        lines.append("   See preceding section for posterior odds; no clean verdict.")
    lines.append("")
    lines.append("5. Recommended L2 structure if M_COMPOSITE adopted:")
    lines.append("     THEONYM/CULT:   H_HATTIC (libation theonym morphology)")
    lines.append("     TOPONYM:        H_ANATOLIAN_IE (place-name suffix areal)")
    lines.append("     PHONOTACTIC:    H_TYRSENIAN (Pre-Greek phonotactic kin)")
    lines.append("")
    lines.append("6. Recommended L2 structure if M_SINGLE adopted:")
    lines.append(f"     ALL REGISTERS:  {natural['h_star']} (best compromise)")
    lines.append("")
    lines.append("7. Caveats (see CAVEATS section):")
    lines.append("   - Sub-register carving sensitivity is acute (n=1 -> M_SINGLE")
    lines.append("     trivially wins, n>10 -> M_COMPOSITE wins by overfit).")
    lines.append("   - Likelihood calibration is judgement-call (max ratio ~18x).")
    lines.append("   - Evidence overlap between R263/R264 (both inform TOPONYM)")
    lines.append("     and between R266/R262 (one used the other) double-counts.")
    lines.append("   - Reconciliation framework was INDUCED BY THE DATA; held-out")
    lines.append("     cross-validation has not been performed.")
    lines.append("")
    lines.append("=" * 78)
    lines.append("END R267")
    lines.append("=" * 78)

    with OUT_PATH.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
