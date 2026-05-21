"""
R266: Joint posterior combining R260 (lexical L_LUWIC pivot) and R262
(phonotactic L_Tyrsenian win).

Two L2-candidate analyses have produced TENSION:
  R260 (Bayesian refresh with R251-R256 layered onto R249):
    Under the *original* L2 partition (H_HATTIC, H_LUWIAN, H_PG, H_HITTITE,
    H_OTHER), the L2 modal remains H_HATTIC (~0.42).  Under the
    *repartitioned* L2 ALT space (H_HATTIC, H_LUWIC=H_LUWIAN+H_HITTITE,
    H_PG, H_PROTO_ANATOLIAN_IE, H_OTHER), H_LUWIC overtakes H_HATTIC at
    posterior 0.362 vs 0.292 -- the pivot recommendation.
  R262 (phonotactic mass-comparison of the Furnee/Beekes Pre-Greek profile
    against 7 candidates):
    H_Tyrsenian wins at 0.478, H_Aegean_Neolithic 2nd at 0.378,
    H_Anatolian_IE 3rd at 0.093, H_Hattic 6th of 7 at 0.0009.

These are two DIFFERENT kinds of evidence:
  - R260 = lexical-distribution (which substrate's theonym/admin vocabulary
    fits LinA matches best).
  - R262 = phonotactic-profile (which substrate's PHONOLOGICAL structure
    matches Furnee/Beekes Pre-Greek).

Tension: R260 (post-pivot) points to Anatolian-IE Luwic, R262 points to
Tyrsenian; but both DISFAVOUR Hattic.  So they agree on what L2 is NOT
(Hattic) but disagree on what it IS.

This script builds a joint posterior model:

  P_joint(H | E_lex, E_phon) ~ P_lex(H | E_lex) * P_phon(H | E_phon)
                                / P_prior(H)

assuming E_lex and E_phon are conditionally independent given H.

Pipeline:
  1. Read R260 (L2 ALT) and R262 (T=1.0) posteriors.
  2. Align on a SHARED 7-hypothesis space.
  3. Estimate the missing R260 priors (R260 didn't enumerate H_TYRSENIAN
     or H_AEGEAN_NEOLITHIC as L2 candidates).
  4. Apply the product-of-likelihoods, normalized.
  5. Robustness checks: down-weight each stream by 0.5, treat phonotactic
     as more reliable than lexical, treat lexical as more reliable.
  6. Top-3 candidates in joint, pivot recommendation, caveats.

Stdlib-only.  Output: r266_joint_posterior_r260_r262_results.txt
"""

from __future__ import annotations
import math
import sys
from pathlib import Path

OUT_PATH = Path(__file__).resolve().parent / "r266_joint_posterior_r260_r262_results.txt"


# ============================================================================
# INPUT POSTERIORS
# ============================================================================

# R260 L2 ALT posteriors (the repartitioned hypothesis space that
# motivated the pivot recommendation).  Source: r260_bayesian_refresh_
# r251_r256_results.txt lines 175-180.
R260_ALT = {
    "H_HATTIC":              0.2920,
    "H_LUWIC":               0.3615,
    "H_PG":                  0.1441,
    "H_PROTO_ANATOLIAN_IE":  0.1282,
    "H_OTHER":               0.0741,
}

# R260 L2 ALT prior (uniform-ish prior before the R251/R255 updates).
# Source: r260 results lines 169-173.
R260_ALT_PRIOR = {
    "H_HATTIC":              0.3194,
    "H_LUWIC":               0.2436,
    "H_PG":                  0.2434,
    "H_PROTO_ANATOLIAN_IE":  0.1000,
    "H_OTHER":               0.0936,
}

# R262 posteriors at T=1.0 (uniform prior; softmax over -weighted_distance).
# Source: r262 results lines 178-188.
R262_T1 = {
    "H_TYRSENIAN":          0.4776,
    "H_AEGEAN_NEOLITHIC":   0.3782,
    "H_ANATOLIAN_IE":       0.0933,
    "H_NORTH_CAUCASIAN":    0.0479,
    "H_PELASGIAN":          0.0015,
    "H_HATTIC":             0.0009,
    "H_HURRIAN":            0.0006,
}

# R262 prior is uniform 1/7 over its 7 candidates.
R262_PRIOR = {k: 1.0 / 7.0 for k in R262_T1}


# ============================================================================
# UNIFIED HYPOTHESIS SPACE
# ============================================================================
# We need a SHARED set of hypotheses.  Two judgement calls:
#
#  (a) Mapping R260's two Anatolian-IE buckets (H_LUWIC + H_PROTO_ANATOLIAN_
#      IE) onto R262's single H_ANATOLIAN_IE bucket.  R260 splits into
#      Luwic vs broader Anatolian-IE; R262 lumps them.  For the joint we
#      have two options:
#        (i) keep R260's split, AND splitting R262's H_ANATOLIAN_IE
#            proportionally between H_LUWIC and H_PROTO_ANATOLIAN_IE;
#       (ii) collapse R260's two buckets back into H_ANATOLIAN_IE.
#      We go with (ii) because R262 cannot distinguish Luwic from broader
#      Anatolian-IE -- both have the same phonotactic profile (Anatolian-IE
#      has phonemic vowel length, geminates, no PRENASALIZED).  Splitting
#      R262's value would be vacuous.
#
#  (b) Estimating R260's posterior for H_TYRSENIAN and H_AEGEAN_NEOLITHIC,
#      which R260 did NOT enumerate.  R260's L2 space implicitly absorbed
#      these into H_OTHER.  Brief asks: assign equal prior probability
#      (e.g., H_TYRSENIAN under R260 ~0.10 if we treat L1=Tyrsenian
#      evidence carrying over to L2; otherwise 0.05).
#
#      Default: 0.05 for each.  This treats R260's H_OTHER bucket as
#      uniformly split among the candidates R260 didn't name.  We carve
#      0.05 from H_OTHER for each of H_TYRSENIAN, H_AEGEAN_NEOLITHIC,
#      H_NORTH_CAUCASIAN, H_PELASGIAN, H_HURRIAN.
#
# The unified space therefore has 8 hypotheses:
UNIFIED_HYPS = [
    "H_HATTIC",
    "H_ANATOLIAN_IE",      # = R260's H_LUWIC + H_PROTO_ANATOLIAN_IE
    "H_TYRSENIAN",
    "H_AEGEAN_NEOLITHIC",
    "H_NORTH_CAUCASIAN",
    "H_PG",                # Pre-Greek as 'unknown residue' (R260)
    "H_HURRIAN",
    "H_OTHER",             # residual (Pelasgian, etc.)
]


def reshape_r260(r260_alt: dict, off_book_prior: float = 0.05) -> dict:
    """
    Re-cast R260 posteriors onto UNIFIED_HYPS.

    R260's H_OTHER originally absorbed everything R260 didn't enumerate.
    We carve `off_book_prior` mass from H_OTHER for each of the
    candidates R260 didn't name (H_TYRSENIAN, H_AEGEAN_NEOLITHIC,
    H_NORTH_CAUCASIAN, H_HURRIAN, H_PELASGIAN), then re-collect what's
    left as H_OTHER.

    H_LUWIC + H_PROTO_ANATOLIAN_IE are folded into H_ANATOLIAN_IE.
    """
    out = {}
    # named candidates
    out["H_HATTIC"]         = r260_alt["H_HATTIC"]
    out["H_ANATOLIAN_IE"]   = r260_alt["H_LUWIC"] + r260_alt["H_PROTO_ANATOLIAN_IE"]
    out["H_PG"]             = r260_alt["H_PG"]
    # off-book candidates: carve from H_OTHER
    n_offbook = 4  # H_TYRSENIAN, H_AEGEAN_NEOLITHIC, H_NORTH_CAUCASIAN, H_HURRIAN
    carve = n_offbook * off_book_prior
    if r260_alt["H_OTHER"] < carve:
        # not enough mass -- clip but warn
        carve = r260_alt["H_OTHER"] * 0.8
    out["H_TYRSENIAN"]        = off_book_prior
    out["H_AEGEAN_NEOLITHIC"] = off_book_prior
    out["H_NORTH_CAUCASIAN"]  = off_book_prior
    out["H_HURRIAN"]          = off_book_prior
    # H_OTHER is what's left over (includes H_PELASGIAN, H_STEPPE,
    # and unspecified miscellany).
    leftover = r260_alt["H_OTHER"] - carve
    out["H_OTHER"]            = max(leftover, 0.001)
    # normalize so the row sums to 1
    s = sum(out.values())
    return {k: v / s for k, v in out.items()}


def reshape_r262(r262_t1: dict) -> dict:
    """
    Re-cast R262 posteriors onto UNIFIED_HYPS.
    R262's H_PELASGIAN folds into H_OTHER.
    R262's H_ANATOLIAN_IE maps 1:1 (we kept it lumped).
    R260 includes H_PG which R262 does not (Pre-Greek is the TARGET of
    R262, not a candidate); we therefore have to assign R262's H_PG
    value.  Use the SMALLEST R262 posterior as a 'this candidate didn't
    score well' placeholder: H_PG is essentially the H_OTHER residue
    after the 7 candidates, so we give it a tiny placeholder ~ 0.005
    and re-normalize.
    """
    out = {}
    out["H_HATTIC"]           = r262_t1["H_HATTIC"]
    out["H_ANATOLIAN_IE"]     = r262_t1["H_ANATOLIAN_IE"]
    out["H_TYRSENIAN"]        = r262_t1["H_TYRSENIAN"]
    out["H_AEGEAN_NEOLITHIC"] = r262_t1["H_AEGEAN_NEOLITHIC"]
    out["H_NORTH_CAUCASIAN"]  = r262_t1["H_NORTH_CAUCASIAN"]
    out["H_HURRIAN"]          = r262_t1["H_HURRIAN"]
    # H_PG: Pre-Greek is the TARGET of R262, so by definition R262 cannot
    # say P(H_PG | E_phon).  Assign a small placeholder equal to the
    # smallest enumerated posterior.  This biases the joint slightly
    # against H_PG -- which is conservative given R260 already
    # demoted H_PG from 0.243 -> 0.144 under R251/R255.
    out["H_PG"]               = min(r262_t1.values())   # ~0.0006
    # H_OTHER: residue (includes H_PELASGIAN, H_STEPPE, and miscellany).
    out["H_OTHER"]            = r262_t1["H_PELASGIAN"]
    s = sum(out.values())
    return {k: v / s for k, v in out.items()}


def reshape_r260_prior(r260_alt_prior: dict, off_book_prior: float = 0.05) -> dict:
    """Same reshape as for posteriors, but applied to R260's prior."""
    out = {}
    out["H_HATTIC"]         = r260_alt_prior["H_HATTIC"]
    out["H_ANATOLIAN_IE"]   = r260_alt_prior["H_LUWIC"] + r260_alt_prior["H_PROTO_ANATOLIAN_IE"]
    out["H_PG"]             = r260_alt_prior["H_PG"]
    n_offbook = 4
    carve = n_offbook * off_book_prior
    if r260_alt_prior["H_OTHER"] < carve:
        carve = r260_alt_prior["H_OTHER"] * 0.8
    out["H_TYRSENIAN"]        = off_book_prior
    out["H_AEGEAN_NEOLITHIC"] = off_book_prior
    out["H_NORTH_CAUCASIAN"]  = off_book_prior
    out["H_HURRIAN"]          = off_book_prior
    leftover = r260_alt_prior["H_OTHER"] - carve
    out["H_OTHER"]            = max(leftover, 0.001)
    s = sum(out.values())
    return {k: v / s for k, v in out.items()}


def reshape_r262_prior() -> dict:
    """R262 prior is uniform 1/7 across the 7 R262 candidates.  Project
    onto UNIFIED_HYPS: H_PG and H_OTHER share what would have been
    H_PELASGIAN's 1/7."""
    base = 1.0 / 7.0
    out = {}
    out["H_HATTIC"]           = base
    out["H_ANATOLIAN_IE"]     = base
    out["H_TYRSENIAN"]        = base
    out["H_AEGEAN_NEOLITHIC"] = base
    out["H_NORTH_CAUCASIAN"]  = base
    out["H_HURRIAN"]          = base
    out["H_PG"]               = base / 2.0  # half of what R262 had as 'misc'
    out["H_OTHER"]            = base / 2.0  # other half (was Pelasgian)
    s = sum(out.values())
    return {k: v / s for k, v in out.items()}


# ============================================================================
# JOINT POSTERIOR
# ============================================================================

def joint_posterior(
    p_lex: dict,
    p_phon: dict,
    prior: dict,
    weight_lex: float = 1.0,
    weight_phon: float = 1.0,
) -> dict:
    """
    Compute joint posterior via product-of-likelihoods.

    P_joint(H | E_lex, E_phon) ~ [P_lex(H | E_lex) / P_prior(H)]^weight_lex
                                  * [P_phon(H | E_phon) / P_prior(H)]^weight_phon
                                  * P_prior(H)

    The likelihood-ratio form makes the calculation invariant to which
    'prior' was used in each individual analysis, as long as we use the
    same SHARED prior to extract the LR factors.

    weight_lex / weight_phon let us down-weight one stream relative to
    the other (e.g. 1.0 / 0.5 = 'trust lex more').

    Numerical guards: clip 0 -> 1e-9 to avoid log(0).
    """
    EPS = 1e-9
    out = {}
    for h in UNIFIED_HYPS:
        pl = max(p_lex.get(h, EPS), EPS)
        pp = max(p_phon.get(h, EPS), EPS)
        pr = max(prior.get(h, EPS), EPS)
        # Likelihood ratios per stream
        lr_lex  = pl / pr
        lr_phon = pp / pr
        # Joint posterior unnormalized
        # = pr * (lr_lex ** w_lex) * (lr_phon ** w_phon)
        out[h] = pr * (lr_lex ** weight_lex) * (lr_phon ** weight_phon)
    s = sum(out.values())
    return {h: v / s for h, v in out.items()}


# ============================================================================
# REPORT
# ============================================================================

def fmt_table(d: dict, label: str = "p") -> str:
    rows = sorted(d.items(), key=lambda kv: -kv[1])
    lines = []
    lines.append(f"  {'hypothesis':<24} {label:>8}")
    lines.append(f"  {'-'*24} {'-'*8}")
    for k, v in rows:
        lines.append(f"  {k:<24} {v:>8.4f}")
    return "\n".join(lines)


def top_k(d: dict, k: int = 3) -> list:
    rows = sorted(d.items(), key=lambda kv: -kv[1])
    return rows[:k]


def margin(d: dict) -> tuple:
    rows = sorted(d.items(), key=lambda kv: -kv[1])
    return rows[0], rows[1], rows[0][1] - rows[1][1]


def write_report():
    lines = []
    A = lines.append

    A("=" * 78)
    A("R266  JOINT POSTERIOR COMBINING R260 (LEXICAL) AND R262 (PHONOTACTIC)")
    A("=" * 78)
    A("")
    A("Goal: combine the R260 'L_LUWIC pivot' lexical signal with the R262")
    A("'L_Tyrsenian win' phonotactic signal into a single joint posterior over")
    A("a shared 8-hypothesis space, assuming conditional independence of the")
    A("two evidence types given the substrate hypothesis.")
    A("")
    A("Formula: P_joint(H | E_lex, E_phon) ~ P_lex(H | E_lex) * P_phon(H | E_phon)")
    A("                                          / P_prior(H)")
    A("        i.e. multiply the LIKELIHOOD RATIOS, anchored on a shared prior.")
    A("")
    A("=" * 78)
    A("STEP 1.  R260 (lexical) and R262 (phonotactic) raw posteriors")
    A("=" * 78)
    A("")
    A("R260 L2 ALT posteriors (the repartitioned hypothesis space that")
    A("motivated the pivot recommendation):")
    A(fmt_table(R260_ALT))
    A("")
    A("R262 T=1.0 posteriors (uniform prior, softmax over -weighted_distance):")
    A(fmt_table(R262_T1))
    A("")
    A("=" * 78)
    A("STEP 2.  Hypothesis-space alignment")
    A("=" * 78)
    A("")
    A("Unified hypothesis space (8 candidates):")
    for h in UNIFIED_HYPS:
        A(f"    {h}")
    A("")
    A("Mapping decisions:")
    A("  - R260's H_LUWIC + H_PROTO_ANATOLIAN_IE  ->  H_ANATOLIAN_IE  (lumped)")
    A("    (R262 cannot distinguish Luwic from broader Anatolian-IE phonotactically.)")
    A("  - R260's H_OTHER  ->  carved into H_TYRSENIAN, H_AEGEAN_NEOLITHIC,")
    A("    H_NORTH_CAUCASIAN, H_HURRIAN (each 0.05) + residue.")
    A("  - R262's H_PG       ->  set to min of R262 posteriors (~0.0006)")
    A("    (Pre-Greek is the TARGET of R262, not a candidate.)")
    A("  - R262's H_PELASGIAN  ->  folded into H_OTHER.")
    A("")
    A("Off-book prior for R260 (carved per off-book candidate): 0.05")
    A("")

    # Build aligned distributions
    p_lex  = reshape_r260(R260_ALT, off_book_prior=0.05)
    p_phon = reshape_r262(R262_T1)
    prior  = reshape_r262_prior()   # use R262's uniform prior as the shared prior

    A("R260 -> unified 8-hyp lexical posterior:")
    A(fmt_table(p_lex, label="P_lex"))
    A("")
    A("R262 -> unified 8-hyp phonotactic posterior:")
    A(fmt_table(p_phon, label="P_phon"))
    A("")
    A("Shared prior (R262's uniform):")
    A(fmt_table(prior, label="P_prior"))
    A("")

    # Sanity check: posteriors sum to 1
    A(f"  sanity: sum(P_lex) = {sum(p_lex.values()):.6f}")
    A(f"          sum(P_phon) = {sum(p_phon.values()):.6f}")
    A(f"          sum(P_prior) = {sum(prior.values()):.6f}")
    A("")

    A("=" * 78)
    A("STEP 3.  JOINT POSTERIOR  (equal weights, w_lex = w_phon = 1.0)")
    A("=" * 78)
    A("")
    p_joint = joint_posterior(p_lex, p_phon, prior, weight_lex=1.0, weight_phon=1.0)
    A(fmt_table(p_joint, label="P_joint"))
    A("")
    top1, top2, mar = margin(p_joint)
    A(f"  Top-1 candidate: {top1[0]}  posterior = {top1[1]:.4f}")
    A(f"  Top-2 candidate: {top2[0]}  posterior = {top2[1]:.4f}")
    A(f"  Margin: {mar:.4f}")
    A("")
    top3 = top_k(p_joint, 3)
    A("  Top-3:")
    for h, p in top3:
        A(f"    {h:<24} {p:>8.4f}")
    A("")

    A("=" * 78)
    A("STEP 4.  ROBUSTNESS TO STREAM WEIGHTING")
    A("=" * 78)
    A("")
    A("  How does the joint shift if we down-weight one evidence stream?")
    A("  Run the joint with various (w_lex, w_phon) combinations.")
    A("")

    weight_scenarios = [
        ("equal weights",                  1.0,  1.0),
        ("phonotactic preferred 2x",       1.0,  2.0),
        ("phonotactic preferred 1.5x",     1.0,  1.5),
        ("lexical preferred 1.5x",         1.5,  1.0),
        ("lexical preferred 2x",           2.0,  1.0),
        ("phonotactic down-weighted 0.5x", 1.0,  0.5),
        ("lexical down-weighted 0.5x",     0.5,  1.0),
        ("lexical only (phon=0)",          1.0,  0.0),
        ("phonotactic only (lex=0)",       0.0,  1.0),
    ]
    A(f"  {'scenario':<35} {'top-1':<22} {'p':>7}  {'top-2':<22} {'p':>7}  {'margin':>7}")
    A(f"  {'-'*35} {'-'*22} {'-'*7}  {'-'*22} {'-'*7}  {'-'*7}")
    scenarios_full = []
    for label, w_lex, w_phon in weight_scenarios:
        pj = joint_posterior(p_lex, p_phon, prior, weight_lex=w_lex, weight_phon=w_phon)
        t1, t2, m = margin(pj)
        scenarios_full.append((label, w_lex, w_phon, pj, t1, t2, m))
        A(f"  {label:<35} {t1[0]:<22} {t1[1]:>7.4f}  {t2[0]:<22} {t2[1]:>7.4f}  {m:>7.4f}")
    A("")
    A("  Leader-change tally:")
    leaders = [t1[0] for (_, _, _, _, t1, _, _) in scenarios_full]
    from collections import Counter
    counter = Counter(leaders)
    for leader, n in counter.most_common():
        A(f"    {leader:<24} wins in {n} / {len(scenarios_full)} scenarios")
    A("")

    A("=" * 78)
    A("STEP 5.  ROBUSTNESS TO OFF-BOOK PRIOR (R260's invisible candidates)")
    A("=" * 78)
    A("")
    A("  R260 didn't enumerate H_TYRSENIAN, H_AEGEAN_NEOLITHIC,")
    A("  H_NORTH_CAUCASIAN, H_HURRIAN -- we carve their R260 prior from")
    A("  H_OTHER.  Default is 0.05 per candidate.  Test 0.02, 0.05, 0.10.")
    A("")
    A(f"  {'off-book prior':<18} {'top-1':<22} {'p':>7}  {'top-2':<22} {'p':>7}  {'margin':>7}")
    A(f"  {'-'*18} {'-'*22} {'-'*7}  {'-'*22} {'-'*7}  {'-'*7}")
    for ob in (0.02, 0.05, 0.10, 0.15):
        p_lex_v = reshape_r260(R260_ALT, off_book_prior=ob)
        pj = joint_posterior(p_lex_v, p_phon, prior, weight_lex=1.0, weight_phon=1.0)
        t1, t2, m = margin(pj)
        A(f"  {ob:<18.2f} {t1[0]:<22} {t1[1]:>7.4f}  {t2[0]:<22} {t2[1]:>7.4f}  {m:>7.4f}")
    A("")

    A("=" * 78)
    A("STEP 6.  ALTERNATIVE PRIOR CHOICE")
    A("=" * 78)
    A("")
    A("  Above we used R262's uniform prior as the shared prior.  What if we")
    A("  instead use R260's L2 ALT prior (which has non-uniform mass)?")
    A("")
    r260_prior_unified = reshape_r260_prior(R260_ALT_PRIOR, off_book_prior=0.05)
    A("  R260 L2 ALT prior projected onto unified 8-hyp space:")
    A(fmt_table(r260_prior_unified, label="P_prior"))
    A("")
    p_joint_r260prior = joint_posterior(
        p_lex, p_phon, r260_prior_unified,
        weight_lex=1.0, weight_phon=1.0,
    )
    A("  Joint posterior using R260-style prior:")
    A(fmt_table(p_joint_r260prior, label="P_joint"))
    A("")
    t1r, t2r, mr = margin(p_joint_r260prior)
    A(f"  Top-1 under R260-style prior: {t1r[0]}  ({t1r[1]:.4f})")
    A(f"  Top-2 under R260-style prior: {t2r[0]}  ({t2r[1]:.4f})")
    A(f"  Margin: {mr:.4f}")
    A("")

    A("=" * 78)
    A("STEP 7.  PIVOT RECOMMENDATION")
    A("=" * 78)
    A("")

    headline_t1, headline_t2, headline_mar = margin(p_joint)
    A(f"  Headline (equal weights, uniform prior, off-book=0.05):")
    A(f"    Top-1: {headline_t1[0]}  posterior = {headline_t1[1]:.4f}")
    A(f"    Top-2: {headline_t2[0]}  posterior = {headline_t2[1]:.4f}")
    A(f"    Margin: {headline_mar:.4f}")
    A("")

    # Recommendation logic
    if headline_t1[0] == "H_HATTIC":
        A("  PIVOT VERDICT: NO pivot.  H_HATTIC remains the joint modal even")
        A("  after combining R260 and R262 evidence.  Both R260's repartition")
        A("  and R262's phonotactic preference are individually significant,")
        A("  but they cancel out: R260 demoted H_HATTIC; R262 also demoted it;")
        A("  but the alternatives R260 and R262 prefer are DIFFERENT (Luwic")
        A("  vs Tyrsenian), so neither alternative gets the combined boost.")
    elif headline_t1[0] in ("H_TYRSENIAN", "H_AEGEAN_NEOLITHIC"):
        A(f"  PIVOT VERDICT: PIVOT to {headline_t1[0]}.  The joint evidence")
        A("  points to a NON-Anatolian-IE substrate.  This is a stronger")
        A("  signal than either analysis alone because phonotactic + lexical")
        A("  agreement on 'NOT H_HATTIC' propagates into a preference for")
        A(f"  {headline_t1[0]}.")
        A("")
        A("  CAVEAT: this overrides the R220 standing-strong H_HATTIC prior")
        A("  and ALSO contradicts R260's L_LUWIC pivot recommendation.  Treat")
        A("  with caution; the joint analysis depends on the off-book prior")
        A("  assignment for H_TYRSENIAN under R260.")
    elif headline_t1[0] in ("H_ANATOLIAN_IE", "H_LUWIC"):
        A(f"  PIVOT VERDICT: confirm R260 pivot to {headline_t1[0]}.")
        A("  Joint evidence supports the Anatolian-IE substrate hypothesis.")
        A("  R262's phonotactic preference for Tyrsenian is not strong enough")
        A("  to overturn R260's lexical preference.")
    elif headline_t1[0] == "H_PG":
        A("  PIVOT VERDICT: weird outcome.  H_PG wins despite being")
        A("  demoted by both R260 and R262.  Investigate prior assignments.")
    else:
        A(f"  PIVOT VERDICT: undetermined.  Joint modal is {headline_t1[0]},")
        A("  which is unusual for an L2 candidate.")
    A("")

    A("  Cross-check: scenario stability")
    A(f"    H_HATTIC wins in {counter.get('H_HATTIC',0)} / {len(scenarios_full)} weighting scenarios")
    A(f"    H_ANATOLIAN_IE wins in {counter.get('H_ANATOLIAN_IE',0)} / {len(scenarios_full)} scenarios")
    A(f"    H_TYRSENIAN wins in {counter.get('H_TYRSENIAN',0)} / {len(scenarios_full)} scenarios")
    A(f"    H_AEGEAN_NEOLITHIC wins in {counter.get('H_AEGEAN_NEOLITHIC',0)} / {len(scenarios_full)} scenarios")
    A("")

    if len(counter) >= 3 or counter.most_common(1)[0][1] < len(scenarios_full) * 0.7:
        A("  Cross-check verdict: NO CLEAR WINNER across weighting scenarios.")
        A("  The joint posterior is sensitive to how we weight the two evidence")
        A("  streams.  Recommend MORE evidence types before making a pivot.")
    else:
        A(f"  Cross-check verdict: {counter.most_common(1)[0][0]} wins under most weightings.")
    A("")

    A("=" * 78)
    A("STEP 8.  HONEST CAVEATS")
    A("=" * 78)
    A("")
    A("  1. This is a SYNTHETIC joint analysis -- it combines two existing")
    A("     posteriors, not new primary evidence.  All caveats of R260 and")
    A("     R262 propagate into the joint.")
    A("")
    A("  2. The conditional-independence assumption can be wrong if lexical")
    A("     and phonotactic evidence correlate.  E.g. if a substrate's")
    A("     loanwords carry over the donor's phonotactic profile, then a")
    A("     match on lexical distribution forces a match on phonotactics.")
    A("     We have not corrected for this.")
    A("")
    A("  3. Off-book prior for R260's invisible candidates is a JUDGEMENT")
    A("     CALL.  We default to 0.05.  Sensitivity sweep (0.02 -> 0.15)")
    A("     shows top-1 identity may shift; see Step 5.")
    A("")
    A("  4. R260's H_LUWIC + H_PROTO_ANATOLIAN_IE collapse onto R262's")
    A("     H_ANATOLIAN_IE is a structural choice.  R262 cannot distinguish")
    A("     Luwic from broader Anatolian-IE phonotactically, so we lump.")
    A("     A finer-grained analysis would need new phonotactic data on")
    A("     Luwic specifically.")
    A("")
    A("  5. R262's H_PG placeholder (min of R262 posteriors ~0.0006) under-")
    A("     weights H_PG in the joint.  R260 demoted H_PG to 0.144;")
    A("     the joint demotes it further.  This is conservative but")
    A("     potentially over-demoted.")
    A("")
    A("  6. Both R260's L2 ALT partition and R262's phonotactic-feature")
    A("     weighting are sensitive to coding decisions.  R260's pivot")
    A("     verdict ('H_LUWIC overtakes H_HATTIC') uses an off-prior shift")
    A("     of ~12pp.  R262's H_TYRSENIAN posterior is sensitive to the")
    A("     PRENASALIZED coding for Tyrsenian (Etruscan).")
    A("")
    A("=" * 78)
    A("HEADLINE")
    A("=" * 78)
    A("")
    A(f"  Joint posterior top-3 (equal weights, uniform prior, off-book=0.05):")
    for h, p in top3:
        A(f"    {h:<24} posterior = {p:.4f}")
    A("")
    A(f"  Top-1: {top3[0][0]}  ({top3[0][1]:.4f})")
    A(f"  Top-2: {top3[1][0]}  ({top3[1][1]:.4f})")
    A(f"  Margin: {top3[0][1] - top3[1][1]:.4f}")
    A("")
    A("  See Step 7 for the pivot recommendation; see Step 8 for caveats.")
    A("")
    A("=" * 78)
    A("END R266")
    A("=" * 78)
    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    write_report()
