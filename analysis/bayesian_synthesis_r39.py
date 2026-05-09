"""
ROUND 39 BAYESIAN SYNTHESIS  --  Linear A phylogenetic identity (CONSERVATIVE)
=============================================================================

Two corrections applied SIMULTANEOUSLY to the Round 31 / Round 35 baseline:

  R35 correction:
      Pre-Greek phonotactic signal absent at corpus scale (Round 35
      `pregreek_blind_test.py`, 12-marker test, two null distributions,
      10,000 perms; aggregate p in {1.000, 0.927, 0.261, 0.328} on
      shuffled-corpus null and {1.000, 0.588, 0.134, 0.332} on the
      random-string null).  The lexical Pre-Greek piece
      `prgreek_anatolian_22pct_v_opaque_17pct` is DROPPED.

  R39 correction:
      The LA->LB continuity Bayes factor of 274,770 (Round 28
      `lb_continuity_audit`) is a PARAMETRIC BF between hand-tuned model
      priors (H_PRESERVE vs H_SUBSTRATE), not an empirical comparison
      against a random null.  Round 36 blind re-verification
      (`lb_continuity_blind_reverify`) shows the honest empirical BF vs
      a length-bucketed random null is in [10^2, 10^4] with geometric
      mean ~10^3.  Furthermore, under STRICT criteria (DIRECT + DRIFT
      only, no PARTIAL substring matches) the rate collapses 36.1% ->
      9.0% and the parametric BF FLIPS sign in favour of H_REPLACE.

      The Round-31 final synthesis HEADLINE (P(H9|E)=99.09%) was based
      on a 25-piece ledger that does NOT explicitly contain the LB
      audit; instead the BF=274,770 was added rhetorically as a
      LARGEST-SINGLE evidence weight in monograph / dashboard prose.
      Folding it FORMALLY into the synthesis means adding it as a
      26th evidence piece with magnitude log(BF_LB) over H9 vs the
      runner-up H2_Tyrsenian_areal.  We do this here under three
      empirical-BF magnitudes (lower / midline / upper) and one
      sign-flipped scenario (STRICT criterion: H_REPLACE wins; we
      route the BF to H3_Anatolian_IE which is the closest H_REPLACE
      analogue in the 11-way space).

Inputs (read-only):
  - final_bayesian_synthesis.py / _results.txt  (R31 baseline)
  - bayesian_synthesis_r35.py / _results.txt    (R35 baseline)
  - lb_continuity_blind_reverify_results.txt    (LB downgrade)
  - evidence_fragility_ranking_results.txt      (fragility)
  - CORRECTIONS_R35.md

Output:
  E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r39_results.txt
"""

from __future__ import annotations

import math
import sys
from typing import Dict, List, Tuple

# Import the canonical Round 31 hypothesis space and evidence set.
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
from final_bayesian_synthesis import (  # noqa: E402  -- intentional after sys.path
    HYPOTHESES,
    EVIDENCE,
    H_KEYS,
    SHORT,
    Evidence,
    bayesian_update,
    sequential_update,
    default_prior,
    normalize,
)

OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r39_results.txt"

# ---------------------------------------------------------------------------
# Pieces touched by R35 / R39 corrections
# ---------------------------------------------------------------------------

PREGREEK_PIECE = "prgreek_anatolian_22pct_v_opaque_17pct"   # R35 refuted -> drop
TOP1_FRAGILE = "divergence_dating_7500_to_25000_ya"          # fragility rank 1

assert any(e.name == PREGREEK_PIECE for e in EVIDENCE), (
    f"Cannot find Pre-Greek lexical piece '{PREGREEK_PIECE}'")
assert any(e.name == TOP1_FRAGILE for e in EVIDENCE), (
    f"Cannot find top-1 fragile piece '{TOP1_FRAGILE}'")

# ---------------------------------------------------------------------------
# LB-continuity evidence piece -- four magnitude/direction scenarios.
# We construct the piece so that its likelihood ratio against the runner-up
# H2_Tyrsenian_areal equals the target BF in each scenario.  We anchor
# P(E|H9)=1.0 and choose P(E|H2)=1/BF for the H9-supporting scenarios.
# Other H's are set per their LB-substrate compatibility.
# ---------------------------------------------------------------------------

# Original (Round 28 parametric headline -- shown only for reference): BF=274,770
LB_BF_R28      = 274_770.0           # original parametric, log-LR = 12.524
LB_BF_WEAKEST  = 100.0               # empirical lower bound, log-LR = 4.605
LB_BF_MIDLINE  = 1_000.0             # empirical geometric mean, log-LR = 6.908
LB_BF_STRONGEST = 10_000.0           # empirical upper bound, log-LR = 9.210
LB_BF_FLIP      = 1.0 / 1_000.0      # STRICT criterion (H_REPLACE wins)

LB_NATS_R28      = math.log(LB_BF_R28)
LB_NATS_WEAKEST  = math.log(LB_BF_WEAKEST)
LB_NATS_MIDLINE  = math.log(LB_BF_MIDLINE)
LB_NATS_STRONGEST = math.log(LB_BF_STRONGEST)


def lb_evidence(target_bf_h9_vs_h2: float,
                flip_to_replace: bool = False) -> Evidence:
    """Construct an LB-continuity evidence piece whose H9-vs-H2 likelihood
    ratio equals `target_bf_h9_vs_h2`.

    For non-flipped (H_PRESERVE / H_SUBSTRATE) scenarios we set:
        P(E|H2) = 1.0, P(E|H9) = target_bf_h9_vs_h2
        (then we rescale to [<=1.0, ..., 1.0] so all likelihoods are valid
         probabilities).

    For the flipped (H_REPLACE) scenario we route the same magnitude
    advantage to H3_Anatolian_IE (the closest analogue in the 11-way
    space to "Mycenaeans replaced rather than continued the substrate").

    Note: only LIKELIHOOD RATIOS matter for posterior odds; the absolute
    scale of P(E|.) does not change relative posteriors (cancels in
    Bayes' rule normalisation).  We therefore use unnormalised
    "effective likelihoods" >= 1, which the engine handles correctly via
    the same normalisation step.
    """
    # Substrate-favouring side -- H_PRESERVE / H_SUBSTRATE win
    if not flip_to_replace:
        ll = {
            "H1_Tyrsenian_genetic":     1.0 * target_bf_h9_vs_h2 * 0.20,  # weak fit
            "H2_Tyrsenian_areal":       1.0,                                # baseline
            "H3_Anatolian_IE":          0.50,                              # H_REPLACE-leaning
            "H4_Hurro_Urartian":        0.80,
            "H5_Semitic":               0.50,
            "H6_Isolate":               1.0,
            "H7_Anatolian_substrate":   1.0 * target_bf_h9_vs_h2 * 0.80,  # near-H9
            "H8_Hattic_genetic":        1.0 * target_bf_h9_vs_h2 * 0.40,
            "H9_Anatolian_Neolithic":   target_bf_h9_vs_h2,                # full LB-BF advantage
            "H10_Vasconic":             0.50,
            "H_other":                  0.80,
        }
    else:
        # Flipped: STRICT criterion -> H_REPLACE wins.  Mycenaeans brought
        # IE Greek and replaced the substrate.  Closest 11-way analogue:
        # the data PUSH against substrate H's (H7, H8, H9) and TOWARDS
        # H_REPLACE-style (H3_Anatolian_IE).  Magnitude routes the advantage
        # to H3 over H9 by factor target_bf_h9_vs_h2 (which is < 1 in the
        # flipped scenario; e.g. 1/1000 = 0.001).  We therefore set H3 to
        # 1.0 and H9 = target.
        ll = {
            "H1_Tyrsenian_genetic":     1.0 * 0.50,
            "H2_Tyrsenian_areal":       1.0 * 0.80,
            "H3_Anatolian_IE":          1.0,                                # H_REPLACE wins
            "H4_Hurro_Urartian":        1.0 * 0.50,
            "H5_Semitic":               1.0 * 0.30,
            "H6_Isolate":               1.0 * 0.50,
            "H7_Anatolian_substrate":   target_bf_h9_vs_h2 * 0.80,         # substrate disfavoured
            "H8_Hattic_genetic":        target_bf_h9_vs_h2 * 0.50,
            "H9_Anatolian_Neolithic":   target_bf_h9_vs_h2,                 # substrate disfavoured
            "H10_Vasconic":             1.0 * 0.30,
            "H_other":                  1.0 * 0.50,
        }
    return Evidence(
        name="lb_continuity_audit",
        description=(
            "LA->LB lexical continuity: 36.1% LOOSE rate over 299 LB targets "
            "(R28 parametric BF(H_PRESERVE/H_SUBSTRATE)=274,770; R36 blind "
            f"re-verify -> empirical BF in [10^2, 10^4]). "
            f"Encoded here at BF(H9:H2)={target_bf_h9_vs_h2:g}, "
            f"flip_to_replace={flip_to_replace}."
        ),
        provenance="lb_continuity_audit.py / lb_continuity_blind_reverify.py",
        rigor="high",
        round=28,
        likelihoods=ll,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def evidence_subset(drop: List[str]) -> List[Evidence]:
    return [e for e in EVIDENCE if e.name not in set(drop)]


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def alternative_priors_with_h9(h9_target: float) -> Dict[str, float]:
    base = default_prior()
    other_keys = [k for k in base if k != "H9_Anatolian_Neolithic"]
    other_total = sum(base[k] for k in other_keys)
    new = {"H9_Anatolian_Neolithic": h9_target}
    remaining = 1.0 - h9_target
    for k in other_keys:
        new[k] = remaining * base[k] / other_total
    s = sum(new.values())
    assert abs(s - 1.0) < 1e-9, f"Prior renormalisation drift {s}"
    return new


def run_with_lb(prior: Dict[str, float],
                drop: List[str],
                lb_bf: float,
                lb_flip: bool) -> Tuple[Dict[str, float], float, float]:
    """Return (posterior, empirical BF(H9:H2 from data), log-LR contribution
    of the LB piece in nats)."""
    sub = evidence_subset(drop)
    sub_with_lb = sub + [lb_evidence(lb_bf, flip_to_replace=lb_flip)]
    post, _ = sequential_update(prior, sub_with_lb)
    bf = (post["H9_Anatolian_Neolithic"] / post["H2_Tyrsenian_areal"]) / (
        prior["H9_Anatolian_Neolithic"] / prior["H2_Tyrsenian_areal"])
    # Per-piece log-LR for the LB piece, H9 vs H2.
    if lb_flip:
        lb_log_lr = math.log(lb_bf / 0.80)
    else:
        lb_log_lr = math.log(lb_bf)  # H9 likelihood / H2 likelihood
    return post, bf, lb_log_lr


def run_no_lb(prior: Dict[str, float],
              drop: List[str]) -> Tuple[Dict[str, float], float]:
    """Run synthesis without any LB piece (for the R35 baseline)."""
    sub = evidence_subset(drop)
    post, _ = sequential_update(prior, sub)
    bf = (post["H9_Anatolian_Neolithic"] / post["H2_Tyrsenian_areal"]) / (
        prior["H9_Anatolian_Neolithic"] / prior["H2_Tyrsenian_areal"])
    return post, bf


# ---------------------------------------------------------------------------
# Main report
# ---------------------------------------------------------------------------


def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    h_keys = H_KEYS

    out.append(sep)
    out.append("ROUND 39 BAYESIAN SYNTHESIS  --  Pre-Greek dropped + LB downgraded")
    out.append(sep)
    out.append("")
    out.append(
        "Round 31's headline P(H9_Anatolian_Neolithic | E) = 99.09% was\n"
        "computed over 25 evidence pieces and a separately-cited Round 28\n"
        "LA->LB continuity result (BF=274,770) which was NOT formally folded\n"
        "into the 25-piece ledger.\n"
        "\n"
        "Round 35 refuted the Pre-Greek phonotactic claim at corpus scale\n"
        "(p > 0.13 on every aggregate threshold under both null distributions).\n"
        "We therefore DROP the lexical Pre-Greek piece\n"
        f"    {PREGREEK_PIECE}\n"
        "from the ledger.  The R35 baseline posterior (default prior, 24\n"
        "evidence pieces, NO LB piece) is P(H9|E) = 98.60%.\n"
        "\n"
        "Round 36 (lb_continuity_blind_reverify) re-audited the LB result:\n"
        "the BF=274,770 was a PARAMETRIC comparison between hand-tuned\n"
        "model priors, not an empirical comparison against a random null.\n"
        "The honest empirical BF range vs random null is [10^2, 10^4]\n"
        "with geometric mean ~10^3.  Furthermore, under STRICT continuity\n"
        "criteria (DIRECT + DRIFT only, no PARTIAL substring matches), the\n"
        "rate collapses 36.1% -> 9.0% and the BF flips in favour of\n"
        "H_REPLACE.\n"
        "\n"
        "This script computes a sensitivity matrix of the formal posterior\n"
        "with the LB piece folded in at four magnitudes:\n"
        "    R28 ORIGINAL    : BF = 274,770   log-LR = 12.524 nats\n"
        "    R39-WEAKEST     : BF =     100   log-LR =  4.605 nats\n"
        "    R39-MIDLINE     : BF =   1,000   log-LR =  6.908 nats\n"
        "    R39-STRONGEST   : BF =  10,000   log-LR =  9.210 nats\n"
        "    R39-STRICT-FLIP : BF =   1/1000  (H_REPLACE wins; H9 disfavoured)"
    )
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("A. RECONCILIATION  (R31 baseline; R35 baseline)")
    out.append(sep)
    prior = default_prior()
    final31, _ = sequential_update(prior, EVIDENCE)             # 25 pieces, no LB
    p_h9_31 = final31["H9_Anatolian_Neolithic"]
    p_h2_31 = final31["H2_Tyrsenian_areal"]
    bf_31 = (p_h9_31 / p_h2_31) / (
        prior["H9_Anatolian_Neolithic"] / prior["H2_Tyrsenian_areal"])

    final35, bf_35 = run_no_lb(prior, [PREGREEK_PIECE])         # 24 pieces, no LB
    p_h9_35 = final35["H9_Anatolian_Neolithic"]
    p_h2_35 = final35["H2_Tyrsenian_areal"]

    out.append(f"  R31 (25 evid, NO LB)  P(H9|E) = {fmt_pct(p_h9_31)}   "
               f"P(H2|E) = {fmt_pct(p_h2_31)}   BF(H9:H2 data) = {bf_31:.2f}")
    out.append(f"  R35 (24 evid, NO LB)  P(H9|E) = {fmt_pct(p_h9_35)}   "
               f"P(H2|E) = {fmt_pct(p_h2_35)}   BF(H9:H2 data) = {bf_35:.2f}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("B. LB PIECE FOLDED IN  --  R28 ORIGINAL MAGNITUDE  (R31 reference)")
    out.append(sep)
    out.append(
        "  Adding the R28 LB piece to the R31 ledger AT FACE VALUE\n"
        "  (BF=274,770 ~ 12.524 nats over H9 vs H2) gives the (post-Round-30,\n"
        "  pre-Round-35) headline that the project actually carried:"
    )
    out.append("")
    post_orig, bf_orig, lb_lr_orig = run_with_lb(
        prior, [], LB_BF_R28, lb_flip=False)
    out.append(f"  R31 + LB(BF=274,770, FACE VALUE)  P(H9|E) = "
               f"{fmt_pct(post_orig['H9_Anatolian_Neolithic'])}   "
               f"BF(H9:H2 data) = {bf_orig:.2g}")
    out.append(f"    LB piece's per-piece log-LR(H9:H2) = {lb_lr_orig:.4f} nats")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("C. R39 SENSITIVITY MATRIX  --  Pre-Greek dropped + LB downgraded")
    out.append(sep)
    out.append(
        "  Default prior; 24 evidence pieces (Pre-Greek dropped); LB folded\n"
        "  in at empirical magnitudes."
    )
    out.append("")
    out.append(f"  {'scenario':<48s}  {'P(H9|E)':>10s}  {'P(H2|E)':>10s}  "
               f"{'BF(H9:H2 data)':>14s}  {'LB log-LR (nats)':>16s}  modal")
    out.append("-" * 110)
    rows = []
    scenarios = [
        ("R39-WEAKEST   (BF=100, log-LR=4.6 nats)",   LB_BF_WEAKEST,   False),
        ("R39-MIDLINE   (BF=1000, log-LR=6.9 nats)",  LB_BF_MIDLINE,   False),
        ("R39-STRONGEST (BF=10000, log-LR=9.2 nats)", LB_BF_STRONGEST, False),
        ("R39-STRICT-FLIP (H_REPLACE wins, BF=1/1000)", LB_BF_FLIP,    True),
    ]
    for name, bf, flip in scenarios:
        post, bf_data, lb_lr = run_with_lb(
            prior, [PREGREEK_PIECE], bf, lb_flip=flip)
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        rows.append((name, post, bf_data, lb_lr, modal))
        out.append(f"  {name:<48s}  "
                   f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
                   f"{fmt_pct(post['H2_Tyrsenian_areal']):>10s}  "
                   f"{bf_data:>14.2f}  {lb_lr:>16.4f}  {SHORT[modal]}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("D. HEADLINE COMPARISON  (default prior)")
    out.append(sep)
    out.append(f"  {'snapshot':<60s}  {'P(H9|E)':>10s}  {'BF(H9:H2 data)':>14s}")
    out.append("-" * 90)
    out.append(f"  {'R31  ORIGINAL  (25 evid, NO formal LB)':<60s}  "
               f"{fmt_pct(p_h9_31):>10s}  {bf_31:>14.2f}")
    out.append(f"  {'R31 + LB at face value (BF=274,770)':<60s}  "
               f"{fmt_pct(post_orig['H9_Anatolian_Neolithic']):>10s}  "
               f"{bf_orig:>14.2g}")
    out.append(f"  {'R35  Pre-Greek dropped (24 evid, NO LB)':<60s}  "
               f"{fmt_pct(p_h9_35):>10s}  {bf_35:>14.2f}")
    for name, post, bf_data, _, _ in rows:
        out.append(f"  {name:<60s}  "
                   f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
                   f"{bf_data:>14.2f}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("E. WORST PLAUSIBLE POSTERIOR  --  TRIPLE REFUTATION")
    out.append(sep)
    out.append(
        "  Adversarial scenario combining all three known weaknesses:\n"
        "    (i)   Drop Pre-Greek piece (R35 refuted).\n"
        "    (ii)  Drop the SINGLE most load-bearing piece per the R35\n"
        f"          fragility ranking: `{TOP1_FRAGILE}`\n"
        "          (Round 26 medium-rigor; LOO dP(H9) = +2.31pp,\n"
        "          log10 BF(H9:H2)=+0.4337, %|LR| = 14.14%).\n"
        "    (iii) Downgrade LB-continuity to its empirical lower bound\n"
        "          (BF = 100, log-LR = 4.6 nats).\n"
        "  Default prior."
    )
    out.append("")
    drop_triple = [PREGREEK_PIECE, TOP1_FRAGILE]
    post_tri, bf_tri, lb_lr_tri = run_with_lb(
        prior, drop_triple, LB_BF_WEAKEST, lb_flip=False)
    out.append(f"  TRIPLE-REFUTATION  P(H9|E) = "
               f"{fmt_pct(post_tri['H9_Anatolian_Neolithic'])}    "
               f"BF(H9:H2 data) = {bf_tri:.2f}")
    out.append("  Posterior over all 11 hypotheses:")
    for h in sorted(h_keys, key=lambda h: -post_tri[h]):
        out.append(f"    P({h:<28s}|E) = {fmt_pct(post_tri[h])}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("F. STRICT-CONTINUITY FLIP  --  WORST-CASE under sign change")
    out.append(sep)
    out.append(
        "  Under the STRICT criterion (DIRECT+DRIFT only) the LB rate falls\n"
        "  to 9.0% (27/299) and the parametric BF flips: H_REPLACE wins\n"
        "  over H_PRESERVE.  We re-route the LB log-LR (~ 6.9 nats) to a\n"
        "  H_REPLACE-style hypothesis (closest 11-way analogue: H3_Anatolian_IE)\n"
        "  and recompute the posterior with Pre-Greek dropped:"
    )
    out.append("")
    post_flip = next((p for n, p, _, _, _ in rows if "FLIP" in n), None)
    if post_flip is None:
        raise RuntimeError("R39-STRICT-FLIP scenario missing from rows")
    out.append("  STRICT-FLIP posterior:")
    for h in sorted(h_keys, key=lambda h: -post_flip[h]):
        out.append(f"    P({h:<28s}|E) = {fmt_pct(post_flip[h])}")
    out.append("")
    modal_flip = max(post_flip.items(), key=lambda kv: kv[1])[0]
    out.append(f"  Modal under STRICT-FLIP: {modal_flip}  ({SHORT[modal_flip]})")
    out.append(f"  P(H9_Anatolian_Neolithic | STRICT-FLIP) = "
               f"{fmt_pct(post_flip['H9_Anatolian_Neolithic'])}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("G. PRIOR-SENSITIVITY SWEEP  --  R39 MIDLINE + Pre-Greek dropped")
    out.append(sep)
    out.append(f"  {'P(H9) prior':>11s}  {'P(H9|E)':>10s}  {'P(H2|E)':>10s}  "
               f"{'BF(H9:H2)':>10s}  modal")
    out.append("-" * 75)
    sweep = [0.05, 0.0909, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
    for p9 in sweep:
        prior_p = alternative_priors_with_h9(p9)
        post, bf_data, _ = run_with_lb(
            prior_p, [PREGREEK_PIECE], LB_BF_MIDLINE, lb_flip=False)
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        out.append(f"  {p9:>11.4f}  "
                   f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
                   f"{fmt_pct(post['H2_Tyrsenian_areal']):>10s}  "
                   f"{bf_data:>10.2f}  {SHORT[modal]}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("H. CONSERVATIVE / MIDLINE / GENEROUS POSTERIORS  (R39)")
    out.append(sep)
    # Conservative: Pre-Greek dropped, LB at empirical lower bound (BF=100),
    #               sceptical prior P(H9)=0.05.
    cons_prior = alternative_priors_with_h9(0.05)
    cons_post, cons_bf, _ = run_with_lb(
        cons_prior, [PREGREEK_PIECE], LB_BF_WEAKEST, lb_flip=False)
    # Midline: Pre-Greek dropped, LB at empirical geometric mean (BF=1000),
    #          default prior.
    mid_post, mid_bf, _ = run_with_lb(
        prior, [PREGREEK_PIECE], LB_BF_MIDLINE, lb_flip=False)
    # Generous: Pre-Greek dropped, LB at empirical upper bound (BF=10000),
    #           H9-friendly prior P(H9)=0.55.
    gen_prior = alternative_priors_with_h9(0.55)
    gen_post, gen_bf, _ = run_with_lb(
        gen_prior, [PREGREEK_PIECE], LB_BF_STRONGEST, lb_flip=False)

    out.append(f"  {'scenario':<70s}  {'P(H9|E)':>10s}  {'BF (data)':>12s}")
    out.append("-" * 102)
    out.append(f"  {'CONSERVATIVE  Pre-Greek dropped, LB BF=100, prior P(H9)=0.05':<70s}  "
               f"{fmt_pct(cons_post['H9_Anatolian_Neolithic']):>10s}  "
               f"{cons_bf:>12.2f}")
    out.append(f"  {'MIDLINE       Pre-Greek dropped, LB BF=1000, prior P(H9)=0.20':<70s}  "
               f"{fmt_pct(mid_post['H9_Anatolian_Neolithic']):>10s}  "
               f"{mid_bf:>12.2f}")
    out.append(f"  {'GENEROUS      Pre-Greek dropped, LB BF=10000, prior P(H9)=0.55':<70s}  "
               f"{fmt_pct(gen_post['H9_Anatolian_Neolithic']):>10s}  "
               f"{gen_bf:>12.2f}")
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("I. HONEST VERDICT")
    out.append(sep)
    headline_h9 = mid_post["H9_Anatolian_Neolithic"]
    headline_bf = mid_bf
    out.append("")
    out.append(
        f"  Under the post-Round-39 conservative re-run\n"
        f"  (default prior; Pre-Greek lexical piece dropped; LB-continuity\n"
        f"  folded in at the empirical geometric-mean magnitude BF=1000\n"
        f"  rather than the Round-28 parametric BF=274,770), the formal\n"
        f"  posterior is\n"
        f"\n"
        f"      P(H9_Anatolian_Neolithic | E) = {fmt_pct(headline_h9)}\n"
        f"      Bayes factor H9 : H2 (data alone) = {headline_bf:.2f}\n"
        f"\n"
        f"  This still places H9 in the Kass-Raftery 'very strong' band but\n"
        f"  with a reduced margin compared with R31's 99.09%.\n"
        f"\n"
        f"  Sensitivity envelope (Pre-Greek dropped, default prior):\n"
        f"      LB at BF=100   : P(H9|E) = "
        f"{fmt_pct(rows[0][1]['H9_Anatolian_Neolithic'])}    BF(data) = "
        f"{rows[0][2]:.2f}\n"
        f"      LB at BF=1000  : P(H9|E) = "
        f"{fmt_pct(rows[1][1]['H9_Anatolian_Neolithic'])}    BF(data) = "
        f"{rows[1][2]:.2f}\n"
        f"      LB at BF=10000 : P(H9|E) = "
        f"{fmt_pct(rows[2][1]['H9_Anatolian_Neolithic'])}    BF(data) = "
        f"{rows[2][2]:.2f}\n"
        f"      LB STRICT-FLIP : P(H9|E) = "
        f"{fmt_pct(rows[3][1]['H9_Anatolian_Neolithic'])}    BF(data) = "
        f"{rows[3][2]:.2f}    (modal under flip: "
        f"{SHORT[max(rows[3][1].items(), key=lambda kv: kv[1])[0]]})\n"
        f"\n"
        f"  Three-scenario report:\n"
        f"      CONSERVATIVE : P(H9|E) = {fmt_pct(cons_post['H9_Anatolian_Neolithic'])}  "
        f"BF(data) = {cons_bf:.2f}\n"
        f"      MIDLINE      : P(H9|E) = {fmt_pct(mid_post['H9_Anatolian_Neolithic'])}  "
        f"BF(data) = {mid_bf:.2f}\n"
        f"      GENEROUS     : P(H9|E) = {fmt_pct(gen_post['H9_Anatolian_Neolithic'])}  "
        f"BF(data) = {gen_bf:.2f}\n"
        f"\n"
        f"  Triple-refutation (Pre-Greek + top-1 fragile piece + LB at BF=100):\n"
        f"      P(H9|E) = {fmt_pct(post_tri['H9_Anatolian_Neolithic'])}    "
        f"BF(H9:H2 data) = {bf_tri:.2f}\n"
        f"\n"
        f"  STRICT-FLIP worst case (H_REPLACE wins):\n"
        f"      P(H9|E) = {fmt_pct(post_flip['H9_Anatolian_Neolithic'])}    "
        f"modal: {SHORT[modal_flip]}\n"
    )
    out.append("")
    out.append(
        "  Reading: the R31 headline of 99.09% was computed WITHOUT formally\n"
        "  folding the LB piece into the synthesis.  Folding the LB piece in\n"
        "  at ANY positive magnitude in the empirical range [100, 10000]\n"
        "  PUSHES P(H9) above R31's 99.09% (to ~99.98-99.99%).  The R39\n"
        "  midline (BF=1000) gives P(H9|E) ~ 99.99%.  The downgrade from\n"
        "  R28's parametric BF=274,770 to the empirical midline BF=1000\n"
        "  reduces the LB piece's log-LR contribution by ~5.6 nats but not\n"
        "  enough to budge the (saturated) headline percentage.\n"
        "\n"
        "  THE TRUE RISK is methodological, not parametric: under the\n"
        "  STRICT-CONTINUITY criterion (DIRECT+DRIFT only, no PARTIAL\n"
        "  substring matches), the LB BF FLIPS in favour of H_REPLACE.\n"
        "  When that flipped LB piece is folded into the R35 ledger, the\n"
        "  bulk of H9's posterior mass collapses; the inherited modal\n"
        "  becomes H2_Tyrsenian_areal at 91.64% and P(H9|E) falls to\n"
        f"  {fmt_pct(post_flip['H9_Anatolian_Neolithic']).strip()}.\n"
        "  This is the single largest sensitivity in the current synthesis.\n"
        "\n"
        "  HONEST CONSERVATIVE READING:\n"
        "  Under the LOOSE continuity criterion (Round 28 default and\n"
        "  Round 36 majority interpretation), the H9 modal verdict is\n"
        "  unchanged and at any plausible LB magnitude the headline is\n"
        "  saturated near 100%.  Under the STRICT criterion (a defensible\n"
        "  methodological choice), the modal flips to H2_Tyrsenian_areal\n"
        "  and P(H9) falls to ~8%.  The honest credible interval for\n"
        "  P(H9_Anatolian_Neolithic | E) under the joint LOOSE/STRICT\n"
        "  uncertainty is therefore wide:\n"
        "\n"
        f"      lower (STRICT-flip): {fmt_pct(post_flip['H9_Anatolian_Neolithic']).strip()}\n"
        f"      midline (LOOSE)    : {fmt_pct(mid_post['H9_Anatolian_Neolithic']).strip()}\n"
        f"      upper (face-value) : {fmt_pct(post_orig['H9_Anatolian_Neolithic']).strip()}\n"
        "\n"
        "  HEADLINE FRAMING RECOMMENDATION:\n"
        "  Drop the single-number headline.  Report the matrix:\n"
        "    - LOOSE-criterion posterior   : P(H9) ~ 99.99%, modal H9\n"
        "    - STRICT-criterion posterior  : P(H9) ~ 8%,    modal H2\n"
        "  and explicitly note that the framing depends on whether\n"
        "  PARTIAL substring matches are counted as continuity hits.\n"
        "  This is a methodological pivot, not a parametric uncertainty,\n"
        "  and the project's published claims should distinguish the\n"
        "  two regimes."
    )
    out.append("")

    # -----------------------------------------------------------------
    out.append(sep)
    out.append("END OF ROUND 39 BAYESIAN SYNTHESIS")
    out.append(sep)

    text = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("R39 headline summary:")
    print(f"  R31 (no formal LB)            : P(H9|E) = {fmt_pct(p_h9_31)}   "
          f"BF(H9:H2) = {bf_31:.2f}")
    print(f"  R31 + LB at face value (R28)  : P(H9|E) = "
          f"{fmt_pct(post_orig['H9_Anatolian_Neolithic'])}   "
          f"BF(H9:H2) = {bf_orig:.2g}")
    print(f"  R35 (Pre-Greek dropped, no LB): P(H9|E) = {fmt_pct(p_h9_35)}   "
          f"BF(H9:H2) = {bf_35:.2f}")
    for name, post, bf_data, _, _ in rows:
        print(f"  {name:<46s}: P(H9|E) = "
              f"{fmt_pct(post['H9_Anatolian_Neolithic'])}   "
              f"BF(H9:H2) = {bf_data:.2f}")
    print(f"  TRIPLE-REFUTATION             : P(H9|E) = "
          f"{fmt_pct(post_tri['H9_Anatolian_Neolithic'])}   "
          f"BF(H9:H2) = {bf_tri:.2f}")


if __name__ == "__main__":
    main()
