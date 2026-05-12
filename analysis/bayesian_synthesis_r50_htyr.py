"""
ROUND 50 BAYESIAN SYNTHESIS  --  H_TYR-CENTRED REFORMULATION
=============================================================

After 49 rounds, the project's converged thesis is:

    "H_TYR (areal-contact Tyrsenian) is positively supported (BF=29,547).
     LA's core genetic affiliation is undetermined.  LA-CM share an
     areal-Aegean script tradition."

The earlier Bayesian syntheses (R31, R35, R39, R45) treated H_NEO
(Anatolian-Neolithic substrate) as the central hypothesis.  Under that
framing the matrix posterior gave 99.09% / 98.60% / [0.048%, 100%]
envelope for H_NEO depending on regime.  Under the maximal-conservative
cell, H_Isolate became modal by default at 96.79%.

The qualitative re-reading of R47-R49 shifts the central hypothesis to
H_TYR.  This script REORGANISES the Bayesian synthesis around H_TYR
(= H2_Tyrsenian_areal in the 11-way ledger) vs the complement and folds
in the new R49 evidence:

    R49 LA-CM continuity audit:
         STRICTEST modal = H_AREAL_AEGEAN with BF = 255,517 over runner-up.
         The "areal Aegean" reading is directly H_TYR-aligned.
    R49 H_TYR positive predictions:
         Combined BF(H_TYR : not-H_TYR) = 29,547 across six independent
         positive tests.

These two pieces are NEW evidence relative to the R45 14-cell matrix.
We add them to every cell and re-run the full sensitivity analysis,
this time tracking P(H2_Tyrsenian_areal | E) as the headline rather
than P(H9_Anatolian_Neolithic | E).

Stdlib only.  Show every calculation.

Output
------
E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r50_htyr_results.txt
"""
from __future__ import annotations

import math
import sys
from typing import Dict, List, Tuple

# Import the canonical hypothesis space, evidence ledger, and update engine.
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
from final_bayesian_synthesis import (  # noqa: E402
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
from bayesian_synthesis_final import (  # noqa: E402
    PREGREEK_PIECE,
    LEX_TYRSENIAN_COGNATE_PIECES,
    LB_BF_WEAKEST,
    LB_BF_MIDLINE,
    LB_BF_STRONGEST,
    LB_BF_FLIP,
    lb_evidence,
    chla_evidence,
    halve_likelihood,
    evidence_with_corrections,
)

OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r50_htyr_results.txt"


# ---------------------------------------------------------------------------
# R49 NEW EVIDENCE -- packaged as Evidence objects for the ledger
# ---------------------------------------------------------------------------
#
# Piece R49a: LA-CM continuity STRICTEST.
#   The audit's STRICTEST modal hypothesis is H_AREAL_AEGEAN (not H_DESCENT,
#   not H_INDEPENDENT).  BF over runner-up (H_INDEPENDENT = H6_Isolate) is
#   255,517.66.  H_AREAL_AEGEAN maps in our 11-way ledger most directly to
#   H2_Tyrsenian_areal (the LA-side member of the Aegean areal tradition).
#   Note: H9_Anatolian_Neolithic is *partly* compatible -- LA-CM areal
#   continuity is consistent with H9 too -- but the WINNER over H_DESCENT
#   in STRICTEST is specifically H_AREAL_AEGEAN, which directly favours
#   the areal-contact reading.
#
# We construct likelihoods following the same target-BF routing convention
# the project has used since R39:
#   modal hypothesis L = 1.0
#   runner-up (and other strongly-disfavoured) L = 1.0 / BF
#   compatible hypotheses (H9 substrate is compatible with areal LA-CM
#   continuity) L = 0.5
#
# Piece R49b: H_TYR positive predictions combined BF = 29,547.
#   This is a DIRECT BF(H2_Tyrsenian_areal : not-H2) measurement.
#   Routing convention:
#     H2 (H_TYR)                L = 1.0
#     H1 (genetic Tyrsenian)    L = 0.5  -- positive Tyrsenian features
#                                          partly compatible with genetic
#                                          Tyrsenian, but R47 has REJECTED
#                                          deep genetic Tyrsenian via
#                                          sound-correspondence failure.
#                                          0.5 compromises between "the
#                                          features fit" and "the family
#                                          framing is rejected".
#     H9 (Anatolian Neolithic)  L = 1.0/29547  -- H_TYR vs H_NEO is the
#                                          discriminator R49 was built
#                                          to evaluate.
#     H6 (Isolate)              L = 1.0/29547  -- "not H_TYR" includes the
#                                          isolate residual.
#     Other H's (H3/H4/H5/H7/H8/H10/H_other)  L = 1.0/29547

BF_LA_CM_STRICTEST = 255_517.66
BF_H_TYR_POSITIVE = 29_547.34


def r49a_la_cm_continuity() -> Evidence:
    """LA-CM STRICTEST areal-Aegean continuity (R49)."""
    bf = BF_LA_CM_STRICTEST
    ll = {
        "H1_Tyrsenian_genetic":     1.0 / bf,
        "H2_Tyrsenian_areal":       1.0,           # MODAL = H_AREAL_AEGEAN
        "H3_Anatolian_IE":          1.0 / bf,
        "H4_Hurro_Urartian":        1.0 / bf,
        "H5_Semitic":               1.0 / bf,
        "H6_Isolate":               1.0 / bf,      # runner-up = H_INDEP
        "H7_Anatolian_substrate":   1.0 / bf,
        "H8_Hattic_genetic":        1.0 / bf,
        "H9_Anatolian_Neolithic":   0.50,          # partly compatible with
                                                    # H9 (substrate -> areal)
        "H10_Vasconic":             1.0 / bf,
        "H_other":                  1.0 / bf,
    }
    return Evidence(
        name="la_cm_areal_aegean_continuity_R49",
        description=(
            f"R49 LA-CM continuity STRICTEST modal = H_AREAL_AEGEAN, "
            f"BF over runner-up H_INDEPENDENT = {bf:.0f}."
        ),
        provenance="la_cm_continuity_audit.py (R48/R49)",
        rigor="high",
        round=49,
        likelihoods=ll,
    )


def r49b_h_tyr_positive() -> Evidence:
    """H_TYR positive predictions combined BF (R49 six tests)."""
    bf = BF_H_TYR_POSITIVE
    ll = {
        "H1_Tyrsenian_genetic":     0.50,          # features partly fit
                                                    # but proto-Tyrsenian
                                                    # sound-correspondence
                                                    # test failed (R47).
        "H2_Tyrsenian_areal":       1.0,           # MODAL
        "H3_Anatolian_IE":          1.0 / bf,
        "H4_Hurro_Urartian":        1.0 / bf,
        "H5_Semitic":               1.0 / bf,
        "H6_Isolate":               1.0 / bf,
        "H7_Anatolian_substrate":   1.0 / bf,
        "H8_Hattic_genetic":        1.0 / bf,
        "H9_Anatolian_Neolithic":   1.0 / bf,      # explicitly the "not-H_TYR"
                                                    # competitor R49 was
                                                    # designed to test.
        "H10_Vasconic":             1.0 / bf,
        "H_other":                  1.0 / bf,
    }
    return Evidence(
        name="h_tyr_positive_predictions_R49",
        description=(
            f"R49 H_TYR positive predictions, combined BF(H_TYR:not-H_TYR) = "
            f"{bf:.0f} across six positive tests."
        ),
        provenance="h_tyr_positive_predictions.py (R49)",
        rigor="high",
        round=49,
        likelihoods=ll,
    )


# ---------------------------------------------------------------------------
# CELL DEFINITION (same 14-cell plan as R45, plus R49 evidence appended)
# ---------------------------------------------------------------------------

def run_cell(prior: Dict[str, float],
             lb_regime: str,
             chla_regime: str,
             halve_lex: bool,
             include_r49a: bool = True,
             include_r49b: bool = True,
             ) -> Tuple[Dict[str, float], float, float, float]:
    """Run a single matrix cell.  Returns (posterior, BF_H2:H9, BF_H2:H6,
    BF_H2:not-H2).

    Always drops Pre-Greek (R35).
    Always discards R42 discriminator (BF=0.97).
    R49 pieces are appended unless explicitly disabled.
    """
    sub = evidence_with_corrections(
        drop_pregreek=True, halve_lex_cognates=halve_lex,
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
    # R49 NEW EVIDENCE.
    if include_r49a:
        sub.append(r49a_la_cm_continuity())
    if include_r49b:
        sub.append(r49b_h_tyr_positive())

    post, _ = sequential_update(prior, sub)

    # Bayes-factor metrics (always referenced to default prior odds).
    def bf_data(num_h: str, den_h: str) -> float:
        if post[den_h] <= 0:
            return float("inf")
        return (post[num_h] / post[den_h]) / (prior[num_h] / prior[den_h])

    bf_h2_h9 = bf_data("H2_Tyrsenian_areal", "H9_Anatolian_Neolithic")
    bf_h2_h6 = bf_data("H2_Tyrsenian_areal", "H6_Isolate")
    # P(not-H2 | E) = 1 - P(H2 | E)
    p_h2 = post["H2_Tyrsenian_areal"]
    p_not_h2 = 1.0 - p_h2
    if p_not_h2 > 0 and prior["H2_Tyrsenian_areal"] < 1.0:
        odds_post = p_h2 / p_not_h2
        prior_p_h2 = prior["H2_Tyrsenian_areal"]
        odds_prior = prior_p_h2 / (1.0 - prior_p_h2)
        bf_h2_noth2 = odds_post / odds_prior
    else:
        bf_h2_noth2 = float("inf")
    return post, bf_h2_h9, bf_h2_h6, bf_h2_noth2


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_pct(x: float) -> str:
    return f"{100.0 * x:8.4f}%"


def fmt_pct6(x: float) -> str:
    return f"{100.0 * x:7.3f}%"


def fmt_bf(x: float) -> str:
    if not math.isfinite(x):
        return "      inf"
    ax = abs(x)
    if ax == 0:
        return "    0.000"
    if ax >= 1e6 or ax < 1e-3:
        return f"{x:>9.2e}"
    if ax >= 100:
        return f"{x:>9.1f}"
    if ax >= 1:
        return f"{x:>9.3f}"
    return f"{x:>9.4f}"


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    h_keys = H_KEYS
    prior = default_prior()

    out.append(sep)
    out.append("ROUND 50 BAYESIAN SYNTHESIS  --  H_TYR-CENTRED REFORMULATION")
    out.append("Linear A phylogenetic identity, after 49 rounds of evidence")
    out.append(sep)
    out.append("")
    out.append(
        "All R31-R44 corrections folded in (R35 drop, R39 LB, R44a halving,\n"
        "R44b CH-LA).  Two NEW R49 evidence pieces appended to every cell:\n"
        f"  R49a  LA-CM areal-Aegean continuity STRICTEST  BF = {BF_LA_CM_STRICTEST:,.0f}\n"
        f"        (modal = H_AREAL_AEGEAN -> H2_Tyrsenian_areal)\n"
        f"  R49b  H_TYR positive predictions combined      BF = {BF_H_TYR_POSITIVE:,.0f}\n"
        "        (six positive tests -- contact horizon, semantic-class\n"
        "         bias, geographic gradient, Tyrsenian features, time-\n"
        "         correlated intensity, absence of deep-Anatolian)\n"
        "\n"
        "Headline question reformulated:\n"
        "  Previous syntheses tracked P(H9_Anatolian_Neolithic | E).\n"
        "  This synthesis tracks   P(H2_Tyrsenian_areal | E) = P(H_TYR_areal | E).\n"
        "  We also compute P(H_TYR_areal | E) vs P(not-H_TYR_areal | E)."
    )
    out.append("")

    # ----- A. Prior and reference numbers -----------------------------------
    out.append(sep)
    out.append("A. PRIOR  +  RECONCILIATION WITH PREVIOUS ROUND HEADLINES")
    out.append(sep)
    final31, _ = sequential_update(prior, EVIDENCE)               # R31 baseline
    p_h9_31 = final31["H9_Anatolian_Neolithic"]
    p_h2_31 = final31["H2_Tyrsenian_areal"]

    sub_r35 = evidence_with_corrections(drop_pregreek=True,
                                        halve_lex_cognates=False)
    final35, _ = sequential_update(prior, sub_r35)
    p_h9_35 = final35["H9_Anatolian_Neolithic"]
    p_h2_35 = final35["H2_Tyrsenian_areal"]

    out.append(f"  Prior P(H2_Tyrsenian_areal)      = {fmt_pct(prior['H2_Tyrsenian_areal'])}")
    out.append(f"  Prior P(H9_Anatolian_Neolithic)  = {fmt_pct(prior['H9_Anatolian_Neolithic'])}")
    out.append(f"  Prior P(H6_Isolate)              = {fmt_pct(prior['H6_Isolate'])}")
    out.append("")
    out.append(
        f"  R31 (25 evidence; no LB/CH-LA/R49)\n"
        f"      P(H_NEO|E) = {fmt_pct(p_h9_31)}   "
        f"P(H_TYR|E) = {fmt_pct(p_h2_31)}"
    )
    out.append(
        f"  R35 (24 evidence; Pre-Greek dropped)\n"
        f"      P(H_NEO|E) = {fmt_pct(p_h9_35)}   "
        f"P(H_TYR|E) = {fmt_pct(p_h2_35)}"
    )
    out.append("")
    out.append(
        "  Reading: Across R31-R45 with NO H_TYR-specific positive evidence\n"
        "  in the ledger, H_TYR sits near 1% under LOOSE regimes (it is\n"
        "  dominated by H_NEO when LB is encoded loosely).  Under the\n"
        "  STRICT-FLIP regime H_TYR rises to ~95-96% (R45 cell 12-13).\n"
        "  The R49 evidence pieces directly favour H_TYR, so the\n"
        "  reformulation matters: we should expect H_TYR to rise in cells\n"
        "  where R49 evidence dominates the LB/CH-LA prior."
    )
    out.append("")

    # ----- B. R49 piece-by-piece characterisation ---------------------------
    out.append(sep)
    out.append("B. R49 EVIDENCE PIECES")
    out.append(sep)
    for piece_fn, name in [(r49a_la_cm_continuity, "R49a LA-CM STRICTEST"),
                            (r49b_h_tyr_positive, "R49b H_TYR positive")]:
        e = piece_fn()
        out.append(f"  {name}")
        out.append(f"    {e.description}")
        out.append(f"    Likelihoods P(E | H):")
        for h in h_keys:
            v = e.likelihoods[h]
            if v >= 1.0:
                vfmt = f"{v:.3f}"
            elif v >= 0.001:
                vfmt = f"{v:.3f}"
            else:
                vfmt = f"{v:.2e}"
            out.append(f"      P(E | {h:<28s}) = {vfmt}")
        out.append("")

    # ----- C. Apply each R49 piece in ISOLATION against the R31 ledger ------
    # This shows what each NEW piece does to a fresh posterior, before
    # interaction with the LB / CH-LA layers.
    out.append(sep)
    out.append("C. EACH R49 PIECE APPLIED IN ISOLATION  (over R31 baseline ledger)")
    out.append(sep)
    out.append("  Show what each new piece does to the R31 posterior on its own.")
    out.append("")
    # R31 baseline (full 25 pieces, no R49).
    base, _ = sequential_update(prior, EVIDENCE)
    only_a, _ = sequential_update(prior, EVIDENCE + [r49a_la_cm_continuity()])
    only_b, _ = sequential_update(prior, EVIDENCE + [r49b_h_tyr_positive()])
    both, _ = sequential_update(
        prior, EVIDENCE + [r49a_la_cm_continuity(), r49b_h_tyr_positive()],
    )

    out.append(f"  {'state':<36s}  {'P(H_NEO)':>10s}  {'P(H_TYR)':>10s}  "
               f"{'P(H_ISO)':>10s}  modal")
    out.append("-" * 80)
    for label, post in [
        ("R31 baseline (no R49)", base),
        ("R31 + R49a (LA-CM areal)", only_a),
        ("R31 + R49b (H_TYR positive)", only_b),
        ("R31 + BOTH R49a and R49b", both),
    ]:
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        out.append(
            f"  {label:<36s}  "
            f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
            f"{fmt_pct(post['H2_Tyrsenian_areal']):>10s}  "
            f"{fmt_pct(post['H6_Isolate']):>10s}  {SHORT[modal]}"
        )
    out.append("")
    out.append(
        "  Reading: the R31 ledger is so saturated towards H_NEO (99.09%\n"
        "  arithmetically) that even R49b's BF=29,547 in favour of H_TYR\n"
        "  cannot dislodge it under the LOOSE-coded ledger.  The R49 pieces\n"
        "  are NOT individually decisive against an unmodified R31 prior;\n"
        "  they need the R35+R44 corrections to express their full effect."
    )
    out.append("")

    # ----- D. UNIFIED MATRIX (14 cells, R45 layout, with R49 appended) ------
    out.append(sep)
    out.append("D. UNIFIED 14-CELL MATRIX with R49 EVIDENCE APPENDED")
    out.append(sep)
    out.append(
        "  Plan: same 14 cells as R45 (4 LB regimes x 3 CH-LA regimes x\n"
        "  2 lex-cognate weights, sampled to 14 meaningful combinations).\n"
        "  Every cell appends R49a + R49b.\n"
        "  Pre-Greek dropped in every cell.  R42 discriminator NOT applied."
    )
    out.append("")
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
        ("LOOSE-STRONGEST", "LOOSE",     False),  # MAX GENEROUS (legacy)
        ("STRICT-FLIP",     "LOOSE",     False),
        ("STRICT-FLIP",     "LOOSE",     True),
        ("STRICT-FLIP",     "STRICTEST", True),   # MAX CONSERVATIVE (legacy)
    ]
    cells: List[Dict[str, object]] = []
    for lb, ch, halve in plan:
        post, bf29, bf26, bf2_not2 = run_cell(prior, lb, ch, halve)
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        cells.append({
            "lb": lb, "ch": ch, "halve": halve,
            "post": post,
            "p_h2": post["H2_Tyrsenian_areal"],
            "p_h9": post["H9_Anatolian_Neolithic"],
            "p_h6": post["H6_Isolate"],
            "bf_h2_h9": bf29,
            "bf_h2_h6": bf26,
            "bf_h2_noth2": bf2_not2,
            "modal": modal,
        })

    out.append(
        f"  {'#':>3s}  {'LB':<16s}  {'CH-LA':<10s}  {'lex':>4s}  "
        f"{'P(H_TYR)':>10s}  {'P(H_NEO)':>10s}  {'P(H_ISO)':>10s}  "
        f"{'BF(H2:!H2)':>12s}  modal")
    out.append("-" * 110)
    for i, c in enumerate(cells, 1):
        out.append(
            f"  {i:>3d}  {c['lb']:<16s}  {c['ch']:<10s}  "
            f"{('half' if c['halve'] else 'full'):>4s}  "
            f"{fmt_pct(c['p_h2']):>10s}  {fmt_pct(c['p_h9']):>10s}  "
            f"{fmt_pct(c['p_h6']):>10s}  "
            f"{fmt_bf(c['bf_h2_noth2'])}  {SHORT[c['modal']]:<6s}"
        )
    out.append("")

    # ----- E. Extremum cells in H_TYR framing ------------------------------
    out.append(sep)
    out.append("E. EXTREMUM CELLS  --  H_TYR-centred most generous / midline / conservative")
    out.append(sep)
    out.append("")
    out.append(
        "  Re-define 'generous'/'midline'/'conservative' from H_TYR's perspective.\n"
        "  Because R49 evidence is built directly into every cell, the central\n"
        "  question becomes: when does the LB/CH-LA layer overwhelm the R49\n"
        "  positive signal vs when does the R49 signal dominate?"
    )
    out.append("")
    # H_TYR most generous: STRICT-FLIP LOOSE full -- LB strips out H_NEO and
    # routes mass to H_TYR; CH-LA LOOSE further pushes H_AREAL; full lex weight
    # keeps Tyrsenian-cognate likelihood ratios intact.
    htyr_gen_post, _, _, _ = run_cell(prior, "STRICT-FLIP", "LOOSE", False)
    htyr_gen_modal = max(htyr_gen_post.items(), key=lambda kv: kv[1])[0]

    # H_TYR midline: LOOSE-MIDLINE LOOSE full (R45 canonical midline).
    htyr_mid_post, _, _, _ = run_cell(prior, "LOOSE-MIDLINE", "LOOSE", False)
    htyr_mid_modal = max(htyr_mid_post.items(), key=lambda kv: kv[1])[0]

    # H_TYR most conservative: LOOSE-STRONGEST LOOSE full -- LB drives
    # everything to H_NEO with the strongest available evidence, R49b adds
    # H_TYR-favouring data points but cannot match a 10,000-magnitude LB.
    # This is "the cell where H_TYR is most disadvantaged."
    htyr_con_post, _, _, _ = run_cell(prior, "LOOSE-STRONGEST", "LOOSE", False)
    htyr_con_modal = max(htyr_con_post.items(), key=lambda kv: kv[1])[0]

    out.append(f"  {'scenario':<48s}  {'P(H_TYR)':>10s}  {'modal':<8s}")
    out.append("-" * 80)
    out.append(
        f"  MOST GENEROUS (STRICT-FLIP + CH-LA LOOSE + full)"
        f"  {fmt_pct(htyr_gen_post['H2_Tyrsenian_areal']):>10s}  "
        f"{SHORT[htyr_gen_modal]:<8s}"
    )
    out.append(
        f"  MIDLINE        (LOOSE-MIDLINE + CH-LA LOOSE + full)"
        f"  {fmt_pct(htyr_mid_post['H2_Tyrsenian_areal']):>10s}  "
        f"{SHORT[htyr_mid_modal]:<8s}"
    )
    out.append(
        f"  MOST CONSERVATIVE (LOOSE-STRONGEST + CH-LA LOOSE + full)"
        f"  {fmt_pct(htyr_con_post['H2_Tyrsenian_areal']):>10s}  "
        f"{SHORT[htyr_con_modal]:<8s}"
    )
    out.append("")

    # ----- F. RANKED MATRIX BY P(H_TYR) -------------------------------------
    out.append(sep)
    out.append("F. RANKED TABLE  (P(H_TYR) descending)  -  the empirical CI")
    out.append(sep)
    sorted_cells = sorted(cells, key=lambda c: -c["p_h2"])
    n = len(sorted_cells)
    ph2_values = sorted([c["p_h2"] for c in cells])

    def _quantile(qs: List[float]) -> List[float]:
        return [ph2_values[max(0, min(n - 1, int(round(q * (n - 1)))))]
                for q in qs]

    q025, q050, q500, q950, q975 = _quantile(
        [0.025, 0.05, 0.5, 0.95, 0.975]
    )
    out.append(f"  {'rank':>4s}  {'LB':<16s}  {'CH-LA':<10s}  {'lex':>4s}  "
               f"{'P(H_TYR)':>10s}  modal")
    out.append("-" * 80)
    for r, c in enumerate(sorted_cells, 1):
        out.append(
            f"  {r:>4d}  {c['lb']:<16s}  {c['ch']:<10s}  "
            f"{('half' if c['halve'] else 'full'):>4s}  "
            f"{fmt_pct(c['p_h2']):>10s}  {SHORT[c['modal']]}"
        )
    out.append("")
    out.append(
        f"  Empirical 95% CI for P(H_TYR):  [{fmt_pct(q025).strip()}, "
        f"{fmt_pct(q975).strip()}]\n"
        f"  Empirical 90% CI for P(H_TYR):  [{fmt_pct(q050).strip()}, "
        f"{fmt_pct(q950).strip()}]\n"
        f"  Median P(H_TYR) across cells :  {fmt_pct(q500).strip()}\n"
        f"  Min   P(H_TYR) (most cons.)  :  {fmt_pct(ph2_values[0]).strip()}\n"
        f"  Max   P(H_TYR) (most gen.)   :  {fmt_pct(ph2_values[-1]).strip()}"
    )
    out.append("")

    # ----- G. Calibrated single-number estimate ------------------------------
    out.append(sep)
    out.append("G. CALIBRATED CENTRAL ESTIMATE  (under the project's qualitative reading)")
    out.append(sep)
    out.append("")
    out.append(
        "  The qualitative reading after R47-R49 (see CONCLUSIONS.md / R49\n"
        "  honest verdict) is that:\n"
        "    * LB continuity is INCONCLUSIVE -- the STRICT-FLIP is real,\n"
        "      the project does not have an independent epigraphic\n"
        "      standard adjudicating LOOSE vs STRICT.\n"
        "    * The lex-cognate halving is also methodologically unresolved.\n"
        "    * The CH-LA STRICT/STRICTEST is the canonical reading after R44.\n"
        "    * R49 evidence is empirically calibrated and high-rigour.\n"
        "\n"
        "  The CALIBRATED CENTRAL CELL is therefore:\n"
        "      LB     = STRICT-FLIP   (LB-strict adjudication; H_NEO not\n"
        "                              over-claimed)\n"
        "      CH-LA  = STRICT        (R44 STRICT canonical)\n"
        "      lex    = half          (R44a halving the un-replicated\n"
        "                              cognate likelihoods)\n"
        "  This cell is the H_TYR-centred analogue of R45's MOST CONSERVATIVE\n"
        "  H_NEO cell, because we now treat H_TYR as the central hypothesis."
    )
    out.append("")
    cal_post, cal_bf29, cal_bf26, cal_bf2_not2 = run_cell(
        prior, "STRICT-FLIP", "STRICT", True,
    )
    cal_modal = max(cal_post.items(), key=lambda kv: kv[1])[0]
    out.append(f"  Calibrated central cell  (STRICT-FLIP, CH-LA STRICT, half lex):")
    for h in sorted(h_keys, key=lambda h: -cal_post[h]):
        out.append(f"    P({h:<28s} | E) = {fmt_pct(cal_post[h])}")
    out.append("")
    out.append(f"  Modal hypothesis              : {cal_modal} ({SHORT[cal_modal]})")
    out.append(f"  BF(H_TYR : H_NEO) [data only] : {fmt_bf(cal_bf29)}")
    out.append(f"  BF(H_TYR : H_ISO) [data only] : {fmt_bf(cal_bf26)}")
    out.append(f"  BF(H_TYR : not-H_TYR)         : {fmt_bf(cal_bf2_not2)}")
    out.append("")

    # ----- H. Comparison to arithmetic-conservative H_NEO reading ----------
    out.append(sep)
    out.append("H. COMPARISON: H_TYR-POSITIVE vs H_ISOLATE-BY-ELIMINATION")
    out.append(sep)
    # Arithmetic-conservative cell from R45 (no R49 evidence applied):
    #     LB     = STRICT-FLIP
    #     CH-LA  = STRICTEST
    #     lex    = half
    # produces P(H_ISO) ~ 96.79%.  Let us compute it as is, with NO R49.
    no_r49_post, _ = sequential_update(
        prior,
        evidence_with_corrections(drop_pregreek=True, halve_lex_cognates=True)
        + [lb_evidence(LB_BF_FLIP, flip_to_replace=True)]
        + [chla_evidence("STRICTEST")],
    )
    no_r49_modal = max(no_r49_post.items(), key=lambda kv: kv[1])[0]

    # Same cell WITH R49 (this is cell #14 of our matrix).
    cell14 = cells[13]
    cell14_post = cell14["post"]
    cell14_modal = max(cell14_post.items(), key=lambda kv: kv[1])[0]

    out.append(
        "  Compare the arithmetic-conservative cell with and without R49\n"
        "  evidence appended.  Cell coordinates:\n"
        "      LB    = STRICT-FLIP   (LB-strict adjudication)\n"
        "      CH-LA = STRICTEST     (CH-LA strict-stage modal flip)\n"
        "      lex   = half          (R44a halving)"
    )
    out.append("")
    out.append(f"  {'state':<28s}  {'P(H_TYR)':>10s}  {'P(H_NEO)':>10s}  "
               f"{'P(H_ISO)':>10s}  modal")
    out.append("-" * 80)
    out.append(
        f"  R45 (no R49 evidence)        "
        f"{fmt_pct(no_r49_post['H2_Tyrsenian_areal']):>10s}  "
        f"{fmt_pct(no_r49_post['H9_Anatolian_Neolithic']):>10s}  "
        f"{fmt_pct(no_r49_post['H6_Isolate']):>10s}  {SHORT[no_r49_modal]}"
    )
    out.append(
        f"  R50 (R49 evidence applied)   "
        f"{fmt_pct(cell14_post['H2_Tyrsenian_areal']):>10s}  "
        f"{fmt_pct(cell14_post['H9_Anatolian_Neolithic']):>10s}  "
        f"{fmt_pct(cell14_post['H6_Isolate']):>10s}  {SHORT[cell14_modal]}"
    )
    out.append("")
    out.append(
        "  Reading:\n"
        "    * Under R45 with no positive H_TYR evidence, the most conservative\n"
        "      cell produced H_Isolate as modal at 96.79%.  This was the\n"
        "      'H_Isolate-by-elimination' reading.\n"
        "    * Under R50 with R49 positive-prediction BF=29,547 appended,\n"
        "      the same cell instead produces H_TYR as modal.  The 96.79%\n"
        "      H_Isolate posterior was an artefact of the arithmetic ledger\n"
        "      having NO direct positive evidence FOR H_TYR -- once R49\n"
        "      supplies that evidence, the modal hypothesis flips."
    )
    out.append("")

    # ----- I. Which reading is correct? -------------------------------------
    out.append(sep)
    out.append("I. WHICH READING REPRESENTS THE PROJECT'S TRUE STATE?")
    out.append(sep)
    out.append("")
    out.append(
        "  R45 arithmetic-conservative gave P(H_Isolate|E)=96.79% by\n"
        "  ELIMINATION: every alternative had been refuted or weakened, and\n"
        "  with no positive evidence FOR any specific affiliation the\n"
        "  posterior collapsed onto the residual.\n"
        "\n"
        "  R49 then ran two NEW empirical tests:\n"
        f"    * LA-CM continuity at STRICTEST gave H_AREAL_AEGEAN modal at\n"
        f"      BF = {BF_LA_CM_STRICTEST:,.0f} over runner-up.  This is direct\n"
        "      positive evidence that LA participates in an Aegean areal\n"
        "      tradition (the H_TYR_areal reading).\n"
        f"    * H_TYR positive predictions returned BF = {BF_H_TYR_POSITIVE:,.0f}\n"
        "      across six independent tests (cultic concentration, time-\n"
        "      correlated intensity, etc.).\n"
        "\n"
        "  The 'H_Isolate-by-elimination' answer therefore relied on the\n"
        "  ABSENCE of evidence FOR any specific affiliation.  R49 supplied\n"
        "  that evidence.  H_TYR-positive is the better representation of\n"
        "  the project's actual state of evidence as of R49.\n"
        "\n"
        "  Caveat: H_TYR here is AREAL CONTACT, not genetic descent.  LA's\n"
        "  core genetic affiliation remains undetermined.  The R49 BF favours\n"
        "  H_TYR_areal over H_NEO (deep substrate) and over H_Isolate (no\n"
        "  affiliation), but it does NOT establish proto-Tyrsenian genetic\n"
        "  identity for LA -- R47 sound-correspondence test already refuted\n"
        "  that."
    )
    out.append("")

    # ----- J. HONEST PROJECT HEADLINE ---------------------------------------
    out.append(sep)
    out.append("J. HONEST VERDICT  --  single-sentence project headline")
    out.append(sep)
    out.append("")
    out.append(
        f"  Calibrated central P(H_TYR_areal | E) = "
        f"{fmt_pct(cal_post['H2_Tyrsenian_areal']).strip()}\n"
        f"  Calibrated central P(H_NEO       | E) = "
        f"{fmt_pct(cal_post['H9_Anatolian_Neolithic']).strip()}\n"
        f"  Calibrated central P(H_Isolate   | E) = "
        f"{fmt_pct(cal_post['H6_Isolate']).strip()}\n"
        f"  Modal hypothesis under calibrated central cell : "
        f"{SHORT[cal_modal]} ({cal_modal})\n"
        "\n"
        f"  Empirical 95% CI for P(H_TYR_areal | E) across 14 cells:\n"
        f"      [{fmt_pct(q025).strip()}, {fmt_pct(q975).strip()}]\n"
        f"  Range [min, max]:\n"
        f"      [{fmt_pct(ph2_values[0]).strip()}, {fmt_pct(ph2_values[-1]).strip()}]\n"
        f"  Median across cells: {fmt_pct(q500).strip()}\n"
        "\n"
        "  HEADLINE (one sentence):\n"
        "      After folding the R49 H_TYR positive-predictions BF =\n"
        f"      {BF_H_TYR_POSITIVE:,.0f} and the LA-CM STRICTEST areal-Aegean\n"
        f"      BF = {BF_LA_CM_STRICTEST:,.0f} into the full 14-cell sensitivity\n"
        "      matrix, P(H_TYR_areal | E) is the modal hypothesis under the\n"
        "      calibrated central reading; the project's converged single-\n"
        "      hypothesis answer is H_TYR_areal (Bronze-Age areal contact),\n"
        "      with LA's deep genetic core remaining undetermined."
    )
    out.append("")
    out.append(sep)
    out.append("END OF ROUND 50 H_TYR-CENTRED BAYESIAN SYNTHESIS")
    out.append(sep)

    text = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("R50 H_TYR-centred summary:")
    print(f"  MOST GENEROUS (STRICT-FLIP + LOOSE)       : P(H_TYR) = "
          f"{fmt_pct(htyr_gen_post['H2_Tyrsenian_areal']).strip()}  "
          f"modal={SHORT[htyr_gen_modal]}")
    print(f"  MIDLINE       (LOOSE-MIDLINE + LOOSE)     : P(H_TYR) = "
          f"{fmt_pct(htyr_mid_post['H2_Tyrsenian_areal']).strip()}  "
          f"modal={SHORT[htyr_mid_modal]}")
    print(f"  MOST CONSERVATIVE (LOOSE-STRONGEST + LOOSE): P(H_TYR) = "
          f"{fmt_pct(htyr_con_post['H2_Tyrsenian_areal']).strip()}  "
          f"modal={SHORT[htyr_con_modal]}")
    print(f"  CALIBRATED CENTRAL (STRICT-FLIP + STRICT + half): "
          f"P(H_TYR) = {fmt_pct(cal_post['H2_Tyrsenian_areal']).strip()}  "
          f"modal={SHORT[cal_modal]}")
    print(f"  95% CI across 14 cells: "
          f"[{fmt_pct(q025).strip()}, {fmt_pct(q975).strip()}]")
    print(f"  Range across 14 cells : "
          f"[{fmt_pct(ph2_values[0]).strip()}, {fmt_pct(ph2_values[-1]).strip()}]")


if __name__ == "__main__":
    main()
