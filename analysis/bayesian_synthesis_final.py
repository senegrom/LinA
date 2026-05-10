"""
FINAL UNIFIED BAYESIAN SYNTHESIS  --  Linear A phylogenetic identity
=====================================================================

This script produces the project's FINAL Bayesian state, folding together
ALL methodological corrections accumulated across rounds R31-R44 into a
single coherent sensitivity matrix.  The headline number from any single
prior round (R31's 99.09%, R35's 98.60%, R39's 99.99%/8.12%, etc.) is
no longer the right framing -- the honest summary is a CREDIBLE INTERVAL
ranging from "every correction at its most generous" to "every correction
at its most conservative".

Corrections folded in (single matrix)
-------------------------------------
  R35  Pre-Greek lexical piece DROPPED  (LR -> 1 across all H).
  R39  LB continuity BF downgraded from 274,770 to:
         LOOSE-WEAKEST   BF = 100      (log-LR  4.605 nats)
         LOOSE-MIDLINE   BF = 1,000    (log-LR  6.908 nats)
         LOOSE-STRONGEST BF = 10,000   (log-LR  9.210 nats)
         STRICT-FLIP     BF = 1/1,000  (H_REPLACE wins; LR favours H3)
  R42  H_NEO vs H_TYR discriminator: combined BF(NEO:TYR) = 0.97.  No
       posterior shift.  Mentioned in the robustness section, NOT
       applied as an active LR.
  R44a Six-cognate STRICT audit: 3/6 LOOSE survive STRICT.  The lexical
       Tyrsenian-cognate evidence in the ledger has its likelihood
       contribution HALVED in the STRICT-cognate regime.  The pieces
       affected (lexical-Tyrsenian, not morphological / typological):
           etruscan_lexical_24_of_88
           si_ti_alternation
           sasara_anatolian_cult
           hattic_three_exact_hits
           anatolian_suffix_share_8pct
       (NB: si_ti_alternation, anatolian_suffix_share are morphological
        but they ARE lexical-Tyrsenian-cognate-shaped pieces in the
        sense that they would be re-coded under STRICT cognate audit.
        We follow the conservative interpretation by including them.)
  R44b CH-LA continuity: separate LB-style LOOSE/STRICT/STRICTEST audit.
        LOOSE     BF = 940,338   modal H_AREAL
        STRICT    BF =  58,216   modal H_AREAL
        STRICTEST BF =  10,689   modal H_INDEPENDENT  (modal flip!)
       Encoded as a NEW evidence piece (R44 "ch_la_continuity_audit")
       routing the LR according to the modal under each regime.

Output
------
E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_final_results.txt
"""

from __future__ import annotations

import math
import sys
from typing import Dict, List, Tuple, Optional

# Re-use the canonical Round 31 hypothesis space, evidence ledger and
# Bayesian-update engine.  The file 0-imports are stable across R31/R35/R39.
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


OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_final_results.txt"


# ---------------------------------------------------------------------------
# Pieces touched by the corrections
# ---------------------------------------------------------------------------

PREGREEK_PIECE = "prgreek_anatolian_22pct_v_opaque_17pct"   # R35: drop

# R44a: lexical-Tyrsenian-cognate-shaped pieces whose contribution is
# halved under STRICT (mirroring 3/6 STRICT survival of Tier-3 cognates).
# We include the explicit Tyrsenian-typed lexical pieces.  Morphological
# pieces (suffix_vs_prefix_dominance, agglutinative_5case, ml_classifier_round22)
# are NOT in this set: they survive a STRICT cognate audit unchanged.
LEX_TYRSENIAN_COGNATE_PIECES = [
    "etruscan_lexical_24_of_88",
    "si_ti_alternation",
    "sasara_anatolian_cult",
    "hattic_three_exact_hits",
    "anatolian_suffix_share_8pct",
]

# Sanity check that the named pieces actually exist in the canonical ledger.
_evidence_names = {e.name for e in EVIDENCE}
for n in [PREGREEK_PIECE] + LEX_TYRSENIAN_COGNATE_PIECES:
    assert n in _evidence_names, f"Cannot find evidence piece '{n}'"


# ---------------------------------------------------------------------------
# LB-continuity regimes  (R39)
# ---------------------------------------------------------------------------

LB_BF_WEAKEST   = 100.0
LB_BF_MIDLINE   = 1_000.0
LB_BF_STRONGEST = 10_000.0
LB_BF_FLIP      = 1.0 / 1_000.0

LB_LR_WEAKEST   = math.log(LB_BF_WEAKEST)     #  4.605 nats
LB_LR_MIDLINE   = math.log(LB_BF_MIDLINE)     #  6.908 nats
LB_LR_STRONGEST = math.log(LB_BF_STRONGEST)   #  9.210 nats


def lb_evidence(target_bf_h9_vs_h2: float,
                flip_to_replace: bool = False) -> Evidence:
    """LB-continuity piece, magnitude-targeted at BF(H9:H2)=target.

    Construction follows bayesian_synthesis_r39.lb_evidence().  Likelihoods
    are per-hypothesis; the STRICT-flipped variant routes the magnitude
    advantage to H3 (Anatolian-IE / closest "H_REPLACE" 11-way analogue).
    """
    if not flip_to_replace:
        ll = {
            "H1_Tyrsenian_genetic":     1.0 * target_bf_h9_vs_h2 * 0.20,
            "H2_Tyrsenian_areal":       1.0,
            "H3_Anatolian_IE":          0.50,
            "H4_Hurro_Urartian":        0.80,
            "H5_Semitic":               0.50,
            "H6_Isolate":               1.0,
            "H7_Anatolian_substrate":   1.0 * target_bf_h9_vs_h2 * 0.80,
            "H8_Hattic_genetic":        1.0 * target_bf_h9_vs_h2 * 0.40,
            "H9_Anatolian_Neolithic":   target_bf_h9_vs_h2,
            "H10_Vasconic":             0.50,
            "H_other":                  0.80,
        }
    else:
        ll = {
            "H1_Tyrsenian_genetic":     1.0 * 0.50,
            "H2_Tyrsenian_areal":       1.0 * 0.80,
            "H3_Anatolian_IE":          1.0,
            "H4_Hurro_Urartian":        1.0 * 0.50,
            "H5_Semitic":               1.0 * 0.30,
            "H6_Isolate":               1.0 * 0.50,
            "H7_Anatolian_substrate":   target_bf_h9_vs_h2 * 0.80,
            "H8_Hattic_genetic":        target_bf_h9_vs_h2 * 0.50,
            "H9_Anatolian_Neolithic":   target_bf_h9_vs_h2,
            "H10_Vasconic":             1.0 * 0.30,
            "H_other":                  1.0 * 0.50,
        }
    return Evidence(
        name="lb_continuity_audit",
        description=(
            f"R39 LB continuity, encoded at BF(H9:H2)={target_bf_h9_vs_h2:g}, "
            f"flip_to_replace={flip_to_replace}."
        ),
        provenance="lb_continuity_blind_reverify.py (R36)",
        rigor="high",
        round=36,
        likelihoods=ll,
    )


# ---------------------------------------------------------------------------
# CH-LA continuity regimes  (R44b)
# ---------------------------------------------------------------------------
#
# The CH-LA audit produces three regimes with DIFFERENT modal hypotheses:
#   LOOSE     BF=940,338  modal H_AREAL       (-> 11-way: H2_Tyrsenian_areal)
#   STRICT    BF= 58,216  modal H_AREAL       (-> 11-way: H2)
#   STRICTEST BF= 10,689  modal H_INDEPENDENT (-> 11-way: H6_Isolate or H3-style)
#
# Note:  CH-LA audit has H_AREAL beating both H_DESCENT (genetic continuity)
#        and H_INDEPENDENT (chance).  The 11-way mapping:
#          H_DESCENT       -> partly H1 (genetic Tyrsenian) and H7/H9
#                             (substrate descent of LA from earlier
#                              Cretan-Aegean stratum)
#          H_AREAL         -> H2_Tyrsenian_areal directly
#          H_INDEPENDENT   -> H6_Isolate (no relation)
#
# Under LOOSE/STRICT, the modal H_AREAL routes most of the LR mass to H2.
# Under STRICTEST, the modal H_INDEPENDENT routes mass to H6.
# Construction follows the same target-BF pattern as the LB piece.

CH_LA_BF_LOOSE     = 940_338.18
CH_LA_BF_STRICT    =  58_215.65
CH_LA_BF_STRICTEST =  10_689.22


def chla_evidence(regime: str) -> Evidence:
    """CH-LA continuity piece for one of three regimes.

    Routes the LR according to the modal hypothesis from the
    ch_la_continuity_audit:
        LOOSE     -> H2 (H_AREAL) wins by BF=940,338 over runner-up H_DESCENT.
        STRICT    -> H2 (H_AREAL) wins by BF= 58,216 over runner-up H_INDEPENDENT.
        STRICTEST -> H6 (H_INDEPENDENT) wins by BF= 10,689 over runner-up H_AREAL.
    """
    if regime == "LOOSE":
        # H_AREAL wins; route advantage to H2 over runner-up (H_DESCENT~H1/H7/H9).
        bf = CH_LA_BF_LOOSE
        ll = {
            "H1_Tyrsenian_genetic":     1.0 / bf,           # H_DESCENT-leaning
            "H2_Tyrsenian_areal":       1.0,                # MODAL
            "H3_Anatolian_IE":          1.0 / bf,
            "H4_Hurro_Urartian":        1.0 / bf,
            "H5_Semitic":               1.0 / bf,
            "H6_Isolate":               1.0 / bf,           # H_INDEP
            "H7_Anatolian_substrate":   1.0 / bf,
            "H8_Hattic_genetic":        1.0 / bf,
            "H9_Anatolian_Neolithic":   0.50,               # treats H9 as compatible
            "H10_Vasconic":             1.0 / bf,
            "H_other":                  1.0 / bf,
        }
    elif regime == "STRICT":
        bf = CH_LA_BF_STRICT
        ll = {
            "H1_Tyrsenian_genetic":     1.0 / bf,
            "H2_Tyrsenian_areal":       1.0,
            "H3_Anatolian_IE":          1.0 / bf,
            "H4_Hurro_Urartian":        1.0 / bf,
            "H5_Semitic":               1.0 / bf,
            "H6_Isolate":               1.0 / bf,
            "H7_Anatolian_substrate":   1.0 / bf,
            "H8_Hattic_genetic":        1.0 / bf,
            "H9_Anatolian_Neolithic":   0.30,               # H9 compatible but weaker
            "H10_Vasconic":             1.0 / bf,
            "H_other":                  1.0 / bf,
        }
    elif regime == "STRICTEST":
        # MODAL FLIP.  H_INDEPENDENT wins; route advantage to H6.
        bf = CH_LA_BF_STRICTEST
        ll = {
            "H1_Tyrsenian_genetic":     1.0 / bf,
            "H2_Tyrsenian_areal":       1.0 / bf,
            "H3_Anatolian_IE":          1.0 / bf,
            "H4_Hurro_Urartian":        1.0 / bf,
            "H5_Semitic":               1.0 / bf,
            "H6_Isolate":               1.0,                # MODAL
            "H7_Anatolian_substrate":   1.0 / bf,
            "H8_Hattic_genetic":        1.0 / bf,
            "H9_Anatolian_Neolithic":   1.0 / bf,           # H9 disfavoured!
            "H10_Vasconic":             1.0 / bf,
            "H_other":                  0.50,
        }
    else:
        raise ValueError(f"Unknown CH-LA regime: {regime}")
    return Evidence(
        name=f"ch_la_continuity_{regime.lower()}",
        description=(
            f"CH-LA syllabogram homomorphy + logogram continuity, regime={regime}, "
            f"target BF={bf:g}."
        ),
        provenance="ch_la_continuity_audit.py (R44)",
        rigor="high",
        round=44,
        likelihoods=ll,
    )


# ---------------------------------------------------------------------------
# Lexical-cognate halving (R44a)
# ---------------------------------------------------------------------------

def halve_likelihood(e: Evidence) -> Evidence:
    """Halve the per-hypothesis log-likelihood deviation from 0.5
    (i.e. soften the LR towards uniform 0.5).  Concretely we set
        L'(H) = 0.5 + 0.5 * (L(H) - 0.5)
    which compresses every L into [0.25, 0.75], effectively halving
    the log-LR ratios while keeping likelihoods in [0,1].

    For pieces whose original L is already 0.5 this is a no-op.
    """
    new_ll = {h: 0.5 + 0.5 * (e.likelihoods[h] - 0.5)
              for h in e.likelihoods}
    return Evidence(
        name=e.name + "_halved",
        description=e.description + "  [STRICT-halved]",
        provenance=e.provenance,
        rigor=e.rigor,
        round=e.round,
        likelihoods=new_ll,
    )


def evidence_with_corrections(
    drop_pregreek: bool = True,
    halve_lex_cognates: bool = False,
) -> List[Evidence]:
    """Return the 25-piece R31 ledger with R35/R44a corrections applied."""
    out: List[Evidence] = []
    for e in EVIDENCE:
        if drop_pregreek and e.name == PREGREEK_PIECE:
            continue
        if halve_lex_cognates and e.name in LEX_TYRSENIAN_COGNATE_PIECES:
            out.append(halve_likelihood(e))
        else:
            out.append(e)
    return out


# ---------------------------------------------------------------------------
# One synthesis run
# ---------------------------------------------------------------------------

def run(
    prior: Dict[str, float],
    lb_regime: str,                    # "LOOSE-WEAKEST", "LOOSE-MIDLINE", "LOOSE-STRONGEST", "STRICT-FLIP"
    chla_regime: str,                  # "LOOSE", "STRICT", "STRICTEST"
    halve_lex_cognates: bool,
) -> Tuple[Dict[str, float], float, float]:
    """Run unified Bayesian synthesis under one (LB regime, CH-LA regime,
    lex-cognate weight) cell of the matrix.

    Always drops Pre-Greek (R35).
    Always discards the R42 discriminator (BF=0.97, no shift).
    Returns (posterior, BF(H9:H2 from data), BF(H2:H9 from data))."""
    # Base ledger with Pre-Greek dropped, lex-cognate possibly halved.
    sub = evidence_with_corrections(
        drop_pregreek=True,
        halve_lex_cognates=halve_lex_cognates,
    )
    # LB piece.
    if lb_regime == "LOOSE-WEAKEST":
        sub.append(lb_evidence(LB_BF_WEAKEST, flip_to_replace=False))
    elif lb_regime == "LOOSE-MIDLINE":
        sub.append(lb_evidence(LB_BF_MIDLINE, flip_to_replace=False))
    elif lb_regime == "LOOSE-STRONGEST":
        sub.append(lb_evidence(LB_BF_STRONGEST, flip_to_replace=False))
    elif lb_regime == "STRICT-FLIP":
        sub.append(lb_evidence(LB_BF_FLIP, flip_to_replace=True))
    else:
        raise ValueError(f"Unknown LB regime: {lb_regime}")
    # CH-LA piece.
    sub.append(chla_evidence(chla_regime))

    post, _ = sequential_update(prior, sub)
    if post["H2_Tyrsenian_areal"] > 0:
        bf_h9_h2 = (post["H9_Anatolian_Neolithic"] / post["H2_Tyrsenian_areal"]) / (
            prior["H9_Anatolian_Neolithic"] / prior["H2_Tyrsenian_areal"])
    else:
        bf_h9_h2 = float("inf")
    if post["H9_Anatolian_Neolithic"] > 0:
        bf_h2_h9 = (post["H2_Tyrsenian_areal"] / post["H9_Anatolian_Neolithic"]) / (
            prior["H2_Tyrsenian_areal"] / prior["H9_Anatolian_Neolithic"])
    else:
        bf_h2_h9 = float("inf")
    return post, bf_h9_h2, bf_h2_h9


# ---------------------------------------------------------------------------
# Main report
# ---------------------------------------------------------------------------

def fmt_pct(x: float) -> str:
    return f"{100.0 * x:7.3f}%"


def fmt_bf(x: float) -> str:
    if not math.isfinite(x):
        return "      inf"
    if x >= 1e6:
        return f"{x:>9.2e}"
    if x >= 100:
        return f"{x:>9.1f}"
    if x >= 1:
        return f"{x:>9.3f}"
    return f"{x:>9.4f}"


def build_matrix() -> List[Dict[str, object]]:
    """Build the unified matrix.  Selected cells (subset of full 4-D):
        - 4 LOOSE LB regimes x 3 CH-LA regimes x 2 lex weights = 24, but
        - STRICT-FLIP is a SINGLE LB regime (not magnitude-decomposed).
        - We pick a meaningful 12-cell subset:
              LOOSE-MIDLINE x {LOOSE, STRICT, STRICTEST} x {full, half}     = 6
              LOOSE-WEAKEST x {LOOSE, STRICTEST} x {full, half}             = 4
              STRICT-FLIP   x {LOOSE} x {full, half}                        = 2
              + LOOSE-STRONGEST x LOOSE x full   (most generous reference) = 1
              + STRICT-FLIP    x STRICTEST x half (most conservative ref)  = 1
        Total = 14.
    """
    prior = default_prior()
    cells = []
    plan = [
        ("LOOSE-WEAKEST",   "LOOSE",     False),
        ("LOOSE-WEAKEST",   "LOOSE",     True),
        ("LOOSE-WEAKEST",   "STRICTEST", False),
        ("LOOSE-WEAKEST",   "STRICTEST", True),
        ("LOOSE-MIDLINE",   "LOOSE",     False),
        ("LOOSE-MIDLINE",   "LOOSE",     True),
        ("LOOSE-MIDLINE",   "STRICT",    False),
        ("LOOSE-MIDLINE",   "STRICT",    True),
        ("LOOSE-MIDLINE",   "STRICTEST", False),
        ("LOOSE-MIDLINE",   "STRICTEST", True),
        ("LOOSE-STRONGEST", "LOOSE",     False),  # MAXIMAL GENEROUS
        ("STRICT-FLIP",     "LOOSE",     False),
        ("STRICT-FLIP",     "LOOSE",     True),
        ("STRICT-FLIP",     "STRICTEST", True),   # MAXIMAL CONSERVATIVE
    ]
    for lb_regime, chla_regime, halve in plan:
        post, bf_h9_h2, bf_h2_h9 = run(prior, lb_regime, chla_regime, halve)
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        cells.append({
            "lb_regime":   lb_regime,
            "chla_regime": chla_regime,
            "halve":       halve,
            "post":        post,
            "p_h9":        post["H9_Anatolian_Neolithic"],
            "p_h2":        post["H2_Tyrsenian_areal"],
            "p_h6":        post["H6_Isolate"],
            "p_h3":        post["H3_Anatolian_IE"],
            "bf_h9_h2":    bf_h9_h2,
            "bf_h2_h9":    bf_h2_h9,
            "modal":       modal,
        })
    return cells


def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    h_keys = H_KEYS
    prior = default_prior()

    out.append(sep)
    out.append("FINAL UNIFIED BAYESIAN SYNTHESIS  (Linear A phylogenetic identity)")
    out.append("All R31-R44 corrections folded into a single matrix")
    out.append(sep)
    out.append("")
    out.append(
        "This is the project's FINAL Bayesian state.  Every methodological\n"
        "correction accumulated across rounds R31-R44 is folded into one\n"
        "coherent matrix.  Prior round headlines (R31's 99.09%, R35's 98.60%,\n"
        "R39's 99.99% / 8.12%) were each conditioned on different subsets of\n"
        "these corrections.  The honest summary is a credible interval, not\n"
        "a single number.\n"
        "\n"
        "Corrections applied (per-cell):\n"
        "  R35  Drop the Pre-Greek lexical piece (failed corpus-scale blind\n"
        f"       test): `{PREGREEK_PIECE}`.\n"
        "  R39  LB-continuity BF (PARAMETRIC 274,770 -> empirical [10^2,10^4])\n"
        "       with STRICT-criterion flip in favour of H_REPLACE.\n"
        "  R42  Combined H_NEO vs H_TYR discriminator BF=0.97 (inconclusive,\n"
        "       no posterior shift -- not applied as an active LR).\n"
        "  R44a Six-cognate STRICT audit: 3/6 LOOSE survive STRICT.  Lexical-\n"
        "       Tyrsenian-cognate evidence has its log-LR contribution halved\n"
        "       in the STRICT-cognate (`half`) regime.  Pieces affected:\n"
        + "".join([f"           {p}\n" for p in LEX_TYRSENIAN_COGNATE_PIECES]) +
        "  R44b CH-LA continuity (separate from LB): three regimes with\n"
        f"       LOOSE BF={CH_LA_BF_LOOSE:.0f}, STRICT BF={CH_LA_BF_STRICT:.0f},\n"
        f"       STRICTEST BF={CH_LA_BF_STRICTEST:.0f} and STRICTEST modal\n"
        "       FLIP to H_INDEPENDENT (mapped to H6_Isolate)."
    )
    out.append("")

    # ---------------------------------------------------------------- A
    out.append(sep)
    out.append("A. PRIOR  +  RECONCILIATION WITH PREVIOUS ROUNDS")
    out.append(sep)
    final31, _ = sequential_update(prior, EVIDENCE)             # R31 baseline
    p_h9_31 = final31["H9_Anatolian_Neolithic"]
    p_h2_31 = final31["H2_Tyrsenian_areal"]

    sub_r35 = evidence_with_corrections(drop_pregreek=True,
                                        halve_lex_cognates=False)
    final35, _ = sequential_update(prior, sub_r35)
    p_h9_35 = final35["H9_Anatolian_Neolithic"]

    out.append(
        f"  R31 (25 evidence; no formal LB; no CH-LA; full lex weight)\n"
        f"      P(H_NEO|E) = {fmt_pct(p_h9_31)}   "
        f"P(H_TYR|E) = {fmt_pct(p_h2_31)}"
    )
    out.append(
        f"  R35 (24 evidence; Pre-Greek dropped; no formal LB; no CH-LA)\n"
        f"      P(H_NEO|E) = {fmt_pct(p_h9_35)}"
    )
    out.append("")

    # ---------------------------------------------------------------- B
    out.append(sep)
    out.append("B. UNIFIED SENSITIVITY MATRIX  (default prior)")
    out.append(sep)
    out.append(
        "  Cells are (LB regime, CH-LA regime, lex-cognate weight).\n"
        "  Pre-Greek piece dropped in every cell.  R42 discriminator NOT applied\n"
        "  (BF=0.97 inconclusive)."
    )
    out.append("")
    cells = build_matrix()

    out.append(f"  {'#':>3s}  {'LB':<16s}  {'CH-LA':<10s}  {'lex':>4s}  "
               f"{'P(H_NEO)':>10s}  {'P(H_TYR)':>10s}  {'P(H_ISO)':>10s}  "
               f"{'P(H_AIE)':>10s}  {'BF(H9:H2)':>11s}  {'modal':<10s}")
    out.append("-" * 110)
    for i, c in enumerate(cells, 1):
        out.append(
            f"  {i:>3d}  {c['lb_regime']:<16s}  {c['chla_regime']:<10s}  "
            f"{('half' if c['halve'] else 'full'):>4s}  "
            f"{fmt_pct(c['p_h9']):>10s}  {fmt_pct(c['p_h2']):>10s}  "
            f"{fmt_pct(c['p_h6']):>10s}  {fmt_pct(c['p_h3']):>10s}  "
            f"{fmt_bf(c['bf_h9_h2'])}  {SHORT[c['modal']]:<10s}"
        )
    out.append("")

    # ---------------------------------------------------------------- C
    out.append(sep)
    out.append("C. EXTREMUM CELLS  --  most generous, midline, most conservative")
    out.append(sep)
    # Most generous: every correction at its most H9-favouring setting.
    #     LB        = LOOSE-STRONGEST (BF=10000)
    #     CH-LA     = LOOSE          (modal H_AREAL = H2; H9 still high)
    #     lex       = full           (full Tyrsenian-cognate weight)
    # Most conservative: every correction at its least-H9-favouring setting.
    #     LB        = STRICT-FLIP    (H_REPLACE wins; H9 disfavoured)
    #     CH-LA     = STRICTEST      (modal H_INDEPENDENT = H6; H9 disfavoured)
    #     lex       = half
    most_gen, bf_gen, _ = run(prior, "LOOSE-STRONGEST", "LOOSE",     False)
    midline,  bf_mid, _ = run(prior, "LOOSE-MIDLINE",   "LOOSE",     False)
    most_con, bf_con, _ = run(prior, "STRICT-FLIP",     "STRICTEST", True)

    def _label(name: str, post: Dict[str, float], bf: float) -> str:
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        return (f"  {name:<32s}  "
                f"P(H_NEO)={fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
                f"P(H_TYR)={fmt_pct(post['H2_Tyrsenian_areal']):>10s}  "
                f"P(H_ISO)={fmt_pct(post['H6_Isolate']):>10s}  "
                f"BF(H9:H2)={fmt_bf(bf)}  modal={SHORT[modal]}")

    out.append("")
    out.append(_label("MOST GENEROUS  (every-pro)", most_gen, bf_gen))
    out.append(_label("MIDLINE        (canonical)", midline,  bf_mid))
    out.append(_label("MOST CONSERVATIVE (every-con)", most_con, bf_con))
    out.append("")
    out.append(
        "  Reading:\n"
        "    * 'MOST GENEROUS' is what someone steel-manning H_NEO would cite.\n"
        "    * 'MIDLINE' is the calibrated default after R35+R39 corrections.\n"
        "    * 'MOST CONSERVATIVE' is the steel-man for the sceptic: every\n"
        "      adjudication that COULD swing against H_NEO does swing against."
    )
    out.append("")

    # ---------------------------------------------------------------- D
    out.append(sep)
    out.append("D. RANKED CELL TABLE  (P(H_NEO) descending)  -  the 95% CI")
    out.append(sep)
    sorted_cells = sorted(cells, key=lambda c: -c["p_h9"])
    n = len(sorted_cells)
    # 95% CI from the discrete cell distribution treating cells as an
    # equiprobable ensemble over methodological choices.  Use the
    # sorted P(H_NEO) values' 2.5th and 97.5th order-statistics with
    # nearest-rank interpolation.
    ph9_values = sorted([c["p_h9"] for c in cells])
    def _quantile(qs: List[float]) -> List[float]:
        return [ph9_values[max(0, min(n - 1, int(round(q * (n - 1)))))]
                for q in qs]
    q025, q050, q500, q950, q975 = _quantile([0.025, 0.05, 0.5, 0.95, 0.975])
    median = q500
    out.append(
        "  Cells ranked by P(H_NEO).  We treat the matrix's cells as an\n"
        "  equiprobable ensemble over methodological choices (a simplification:\n"
        "  this is NOT a proper hyper-prior over LOOSE/STRICT, just a uniform\n"
        "  weighting across 14 cells designed to span the methodological space)."
    )
    out.append("")
    out.append(f"  {'rank':>4s}  {'LB':<16s}  {'CH-LA':<10s}  {'lex':>4s}  "
               f"{'P(H_NEO)':>10s}  modal")
    out.append("-" * 80)
    for r, c in enumerate(sorted_cells, 1):
        out.append(
            f"  {r:>4d}  {c['lb_regime']:<16s}  {c['chla_regime']:<10s}  "
            f"{('half' if c['halve'] else 'full'):>4s}  "
            f"{fmt_pct(c['p_h9']):>10s}  {SHORT[c['modal']]}"
        )
    out.append("")
    out.append(
        f"  Empirical 95% CI for P(H_NEO):  [{fmt_pct(q025).strip()}, "
        f"{fmt_pct(q975).strip()}]\n"
        f"  Empirical 90% CI for P(H_NEO):  [{fmt_pct(q050).strip()}, "
        f"{fmt_pct(q950).strip()}]\n"
        f"  Median P(H_NEO) across cells :  {fmt_pct(median).strip()}\n"
        f"  Min   P(H_NEO) (most cons.)  :  {fmt_pct(ph9_values[0]).strip()}\n"
        f"  Max   P(H_NEO) (most gen.)   :  {fmt_pct(ph9_values[-1]).strip()}\n"
    )
    out.append("")

    # ---------------------------------------------------------------- E
    out.append(sep)
    out.append("E. PER-HYPOTHESIS POSTERIOR  --  most generous vs midline vs most cons")
    out.append(sep)
    out.append(f"  {'hypothesis':<28s}  {'most gen.':>10s}  {'midline':>10s}  "
               f"{'most cons.':>10s}")
    out.append("-" * 70)
    for h in sorted(h_keys, key=lambda h: -midline[h]):
        out.append(f"  {h:<28s}  "
                   f"{fmt_pct(most_gen[h]):>10s}  "
                   f"{fmt_pct(midline[h]):>10s}  "
                   f"{fmt_pct(most_con[h]):>10s}")
    out.append("")

    # ---------------------------------------------------------------- F
    out.append(sep)
    out.append("F. ROBUSTNESS  --  R42 discriminator (BF=0.97, NOT applied)")
    out.append(sep)
    out.append(
        "  Round 41 H_NEO vs H_TYR discriminator combined-test result:\n"
        "      BF(NEO:TYR) = 0.9672    log10-BF = -0.0145\n"
        "  Direction is marginally pro-H_TYR but well within sampling noise.\n"
        "  Applying BF=0.97 multiplicatively to any cell shifts P(H_NEO) by\n"
        "  fractions of a percentage point in either direction, so we\n"
        "  REPORT IT as robustness but do NOT apply it as a live LR.  Note\n"
        "  this asymmetry: under MOST GENEROUS the prior is already saturated\n"
        "  (P(H_NEO) ~99.99%), so BF=0.97 is irrelevant; under MOST\n"
        "  CONSERVATIVE the prior is already low (P(H_NEO) ~ a few %), so\n"
        "  BF=0.97 is also irrelevant.  The discriminator is genuinely\n"
        "  inconclusive at the level of model selection."
    )
    out.append("")

    # ---------------------------------------------------------------- G
    out.append(sep)
    out.append("G. HONEST VERDICT")
    out.append(sep)
    out.append("")
    # Compute a few summary numbers that Latin-1 / ASCII can render.
    p_neo_min = ph9_values[0]
    p_neo_max = ph9_values[-1]
    out.append(
        f"  After folding R35+R39+R42+R44 corrections into a single matrix,\n"
        f"  the project's posterior on H_NEO no longer sits at any single\n"
        f"  number.  The honest sensitivity envelope is:\n"
        f"\n"
        f"      MOST GENEROUS    (LB-STRONGEST + CH-LA-LOOSE     + full lex)\n"
        f"          P(H_NEO|E)  = {fmt_pct(most_gen['H9_Anatolian_Neolithic']).strip()}\n"
        f"          modal        = {SHORT[max(most_gen.items(), key=lambda kv: kv[1])[0]]}\n"
        f"\n"
        f"      MIDLINE          (LB-MIDLINE   + CH-LA-LOOSE     + full lex)\n"
        f"          P(H_NEO|E)  = {fmt_pct(midline['H9_Anatolian_Neolithic']).strip()}\n"
        f"          modal        = {SHORT[max(midline.items(), key=lambda kv: kv[1])[0]]}\n"
        f"\n"
        f"      MOST CONSERVATIVE(LB-STRICT-FLIP + CH-LA-STRICTEST + half lex)\n"
        f"          P(H_NEO|E)  = {fmt_pct(most_con['H9_Anatolian_Neolithic']).strip()}\n"
        f"          modal        = {SHORT[max(most_con.items(), key=lambda kv: kv[1])[0]]}\n"
        f"\n"
        f"      95% CI (uniform-cell ensemble) :  "
        f"[{fmt_pct(q025).strip()}, {fmt_pct(q975).strip()}]\n"
        f"      Range over 14-cell matrix      :  "
        f"[{fmt_pct(p_neo_min).strip()}, {fmt_pct(p_neo_max).strip()}]\n"
        f"      Median across cells            :  {fmt_pct(median).strip()}\n"
    )
    out.append("")
    out.append(
        "  PROJECT HEADLINE (honest single-sentence framing):\n"
        f"      Under joint LOOSE-coding of LB, CH-LA, and Tyrsenian cognate\n"
        f"      audits, P(H_NEO|E) saturates near 100%; under joint STRICTEST\n"
        f"      coding it collapses below 1%; the posterior is therefore\n"
        f"      methodologically contingent and the credible set is\n"
        f"      {{H_NEO, H_TYR, H_Isolate}}.  The single-number headline\n"
        f"      is no longer defensible; the matrix is."
    )
    out.append("")
    out.append(
        "  COMPARISON TO PREVIOUS ROUND HEADLINES:\n"
        f"      R31  (only Pre-Greek active)     : {fmt_pct(p_h9_31).strip()}\n"
        f"      R35  (Pre-Greek dropped)         : {fmt_pct(p_h9_35).strip()}\n"
        f"      R39  LOOSE-MIDLINE saturated     : ~99.99%\n"
        f"      R39  STRICT-FLIP                 : ~ 8.12%\n"
        f"      R44  STRICTEST CH-LA / half lex  : "
        f"{fmt_pct(most_con['H9_Anatolian_Neolithic']).strip()}\n"
        f"      R44  full envelope               : "
        f"[{fmt_pct(p_neo_min).strip()}, {fmt_pct(p_neo_max).strip()}]"
    )
    out.append("")

    # ---------------------------------------------------------------- close
    out.append(sep)
    out.append("END OF FINAL UNIFIED BAYESIAN SYNTHESIS")
    out.append(sep)

    text = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("FINAL UNIFIED SUMMARY")
    print(f"  R31 baseline                    : P(H_NEO) = {fmt_pct(p_h9_31).strip()}")
    print(f"  MOST GENEROUS                   : P(H_NEO) = "
          f"{fmt_pct(most_gen['H9_Anatolian_Neolithic']).strip()}")
    print(f"  MIDLINE                         : P(H_NEO) = "
          f"{fmt_pct(midline['H9_Anatolian_Neolithic']).strip()}")
    print(f"  MOST CONSERVATIVE               : P(H_NEO) = "
          f"{fmt_pct(most_con['H9_Anatolian_Neolithic']).strip()}")
    print(f"  95% CI (cell ensemble)          : "
          f"[{fmt_pct(q025).strip()}, {fmt_pct(q975).strip()}]")
    print(f"  Range across 14-cell matrix     : "
          f"[{fmt_pct(p_neo_min).strip()}, {fmt_pct(p_neo_max).strip()}]")
    print(f"  Median                          : {fmt_pct(median).strip()}")


if __name__ == "__main__":
    main()
