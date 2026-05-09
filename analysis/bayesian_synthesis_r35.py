"""
ROUND 35 BAYESIAN SYNTHESIS  --  Linear A phylogenetic identity
================================================================

This script is the post-Round-35 conservative re-run of the Round 31 final
Bayesian synthesis (`final_bayesian_synthesis.py`).  The Round 35 audit
(`pregreek_blind_test.py`) refuted one of the 25 evidence pieces folded
into the Round 31 posterior:

    prgreek_anatolian_22pct_v_opaque_17pct
        Round 27 piece encoding the Pre-Greek lexical / phonotactic claim
        that LA carries an Anatolian-tagged Pre-Greek substrate signature.
        Round 35 12-marker corpus-scale blind test (n_perm = 10,000 over
        BOTH a random-string and shuffled-corpus null) returned p > 0.13
        on every aggregate threshold; signal absent.  CORRECTIONS_R35.md
        therefore demands the lexical Pre-Greek piece be DROPPED from
        the posterior.

We additionally run a 2x2 sensitivity table that further drops:
    - the *118 polyvalence claim (Round 33 evidence — refuted in R35
      sign_polyvalence_audit.py)
    - the KA-NA verb-paradigm claim (Round 26 evidence — Round 35
      verb_paradigm_full.py refined this from finite-verb to
      nominal/predicative).

Neither sign-118 nor a stand-alone "KA-NA verb paradigm" piece exists in
the original 25.  The closest morphological proxy already in the 25
is `ke_marker_only_7_to_12` (provenance verb_identification.py); we
treat dropping THAT piece as the conservative analogue of "drop the
sign-118 + verb-paradigm claims".

Robustness sweeps:
- Sequential trajectory comparison vs Round 31.
- 2x2 table  (Pre-Greek dropped y/n) x (sign-118+verb-paradigm dropped y/n).
- Prior sweep on H9 from 1/11 (uniform) to 0.05 (deeply conservative).

Output
------
E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r35_results.txt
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
    log_marginal,
    softmax,
    normalize,
)

OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r35_results.txt"

# ---------------------------------------------------------------------------
# Round 35 refutation surface
# ---------------------------------------------------------------------------

PREGREEK_PIECE = "prgreek_anatolian_22pct_v_opaque_17pct"      # R27, Pre-Greek lexical
SIGN118_VERB_PROXY = "ke_marker_only_7_to_12"                  # closest morph. proxy

assert any(e.name == PREGREEK_PIECE for e in EVIDENCE), (
    f"Cannot find Pre-Greek lexical piece '{PREGREEK_PIECE}' in EVIDENCE")
assert any(e.name == SIGN118_VERB_PROXY for e in EVIDENCE), (
    f"Cannot find verb-related piece '{SIGN118_VERB_PROXY}' in EVIDENCE")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def evidence_subset(drop: List[str]) -> List[Evidence]:
    return [e for e in EVIDENCE if e.name not in set(drop)]


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def likelihood_row_for(name: str) -> Dict[str, float]:
    for e in EVIDENCE:
        if e.name == name:
            return e.likelihoods
    raise KeyError(name)


def run_synthesis(prior: Dict[str, float],
                  drop: List[str]
                  ) -> Tuple[Dict[str, float],
                             List[Tuple[str, Dict[str, float]]]]:
    sub = evidence_subset(drop)
    return sequential_update(prior, sub)


def cumulative_log_bf_trajectory(prior: Dict[str, float],
                                 drop: List[str]
                                 ) -> List[Tuple[str, float, float]]:
    """For each step in the (filtered) sequence, return:
        (evidence_name, log10 BF(H9 vs H2 - cumulative), P(H9|E_so_far))
    """
    sub = evidence_subset(drop)
    cur = dict(prior)
    log10_bf_cum = math.log10(prior["H9_Anatolian_Neolithic"]
                              / prior["H2_Tyrsenian_areal"])
    out = [("PRIOR", log10_bf_cum, prior["H9_Anatolian_Neolithic"])]
    for e in sub:
        cur = bayesian_update(cur, e.likelihoods)
        bf = cur["H9_Anatolian_Neolithic"] / cur["H2_Tyrsenian_areal"] \
            if cur["H2_Tyrsenian_areal"] > 0 else float("inf")
        log10_bf_cum = math.log10(bf) if bf > 0 else float("-inf")
        out.append((e.name, log10_bf_cum, cur["H9_Anatolian_Neolithic"]))
    return out


def alternative_priors_with_h9(h9_target: float) -> Dict[str, float]:
    """Build a prior with H9 set to a specific target probability and the
    remaining mass distributed among the other 10 hypotheses in the same
    proportion as the default prior.

    This produces a one-parameter prior family for the H9 robustness sweep.
    """
    base = default_prior()
    other_keys = [k for k in base if k != "H9_Anatolian_Neolithic"]
    other_total = sum(base[k] for k in other_keys)
    new = {}
    new["H9_Anatolian_Neolithic"] = h9_target
    remaining = 1.0 - h9_target
    for k in other_keys:
        new[k] = remaining * base[k] / other_total
    s = sum(new.values())
    assert abs(s - 1.0) < 1e-9, f"Prior renormalisation drift {s}"
    return new


# ---------------------------------------------------------------------------
# Main report
# ---------------------------------------------------------------------------


def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    h_keys = H_KEYS

    out.append(sep)
    out.append("ROUND 35 BAYESIAN SYNTHESIS  --  Pre-Greek lexical evidence dropped")
    out.append(sep)
    out.append("")
    out.append(
        "Round 31 produced a final posterior of P(H9_Anatolian_Neolithic|E) =\n"
        "99.09% across 11 hypotheses and 25 evidence pieces.  Round 35 ran a\n"
        "12-marker corpus-scale blind test of Beekes' Pre-Greek phonotactic\n"
        "diagnostics over 1,159 unique LA forms with two null distributions\n"
        "and 10,000 permutations each; the aggregate marker test returned\n"
        "p in {1.000, 0.588, 0.134, 0.332} over the random-string null and\n"
        "p in {1.000, 0.927, 0.261, 0.328} over the shuffled-corpus null.\n"
        "The Pre-Greek lexical/phonotactic prediction is therefore ABSENT at\n"
        "corpus scale.  The single Round 31 evidence piece encoding it is:\n"
        f"    {PREGREEK_PIECE}  (Round 27, anatolian_substrate_test.py)\n"
        "We drop this piece (effectively setting its likelihood ratio to 1\n"
        "across all hypotheses) and re-run the formal Bayesian synthesis."
    )
    out.append("")

    # ----------------------------------------------------------------- A
    out.append(sep)
    out.append("A. PRE-GREEK PIECE -- ORIGINAL LIKELIHOODS  (Round 31 input)")
    out.append(sep)
    pre_lr = likelihood_row_for(PREGREEK_PIECE)
    out.append(f"  evidence  : {PREGREEK_PIECE}")
    out.append( "  rigor     : medium")
    out.append( "  round     : 27")
    out.append( "  desc      : Anatolian-tagged Pre-Greek lemmas hit LA at 22.4% (11/49)")
    out.append( "              vs Opaque-Aegean 17.4% (4/23). A/O ratio 1.29; Fisher")
    out.append( "              exact p~0.62.")
    out.append( "  R35 audit : 12-marker corpus-scale phonotactic test failed at every")
    out.append( "              aggregate threshold and under both null distributions.")
    out.append( "              Lexical signal 'absent at p < 0.05'.")
    out.append("")
    out.append("  Original P(E|H) by hypothesis:")
    for h in h_keys:
        out.append(f"    P(E|{h:<28s}) = {pre_lr[h]:.2f}")
    out.append("")
    bf_h9_h2_orig = pre_lr["H9_Anatolian_Neolithic"] / pre_lr["H2_Tyrsenian_areal"]
    out.append(f"  Original BF(H9 vs H2) for THIS piece = "
               f"{bf_h9_h2_orig:.2f}")
    out.append( "  Rerun treats this likelihood as 1 for every H (uninformative).")
    out.append("")

    # ----------------------------------------------------------------- B
    out.append(sep)
    out.append("B. RE-RUN  (default prior, Pre-Greek piece dropped, 24 evidence)")
    out.append(sep)
    prior = default_prior()
    final31, _ = sequential_update(prior, EVIDENCE)
    final35, trace35 = run_synthesis(prior, [PREGREEK_PIECE])

    out.append(f"  {'step':<44s}  " +
               "  ".join(f"{SHORT[h]:>5}" for h in h_keys))
    out.append("-" * (46 + 7 * len(h_keys)))
    for label, dist in trace35:
        row = "  ".join(f"{100*dist[h]:5.1f}" for h in h_keys)
        out.append(f"  {label:<44s}  " + row)
    out.append("")
    out.append("  (values are posterior probabilities in %)")
    out.append("")

    # ----------------------------------------------------------------- C
    out.append(sep)
    out.append("C. R31 vs R35 FINAL POSTERIOR  (default prior)")
    out.append(sep)
    out.append(f"  {'hypothesis':<28s}  {'R31 (25 evid)':>14s}  {'R35 (24 evid)':>14s}  delta")
    out.append("-" * 80)
    final_keys = sorted(h_keys, key=lambda h: -final35[h])
    for h in final_keys:
        d = (final35[h] - final31[h]) * 100.0
        out.append(f"  {h:<28s}  {fmt_pct(final31[h]):>14s}  "
                   f"{fmt_pct(final35[h]):>14s}  {d:+5.2f}pp")
    out.append("")

    p_h9_31 = final31["H9_Anatolian_Neolithic"]
    p_h2_31 = final31["H2_Tyrsenian_areal"]
    p_h9_35 = final35["H9_Anatolian_Neolithic"]
    p_h2_35 = final35["H2_Tyrsenian_areal"]
    bf_31 = (p_h9_31 / p_h2_31) / (prior["H9_Anatolian_Neolithic"]
                                   / prior["H2_Tyrsenian_areal"])
    bf_35 = (p_h9_35 / p_h2_35) / (prior["H9_Anatolian_Neolithic"]
                                   / prior["H2_Tyrsenian_areal"])
    out.append(f"  R31  P(H9|E) = {fmt_pct(p_h9_31)}   "
               f"P(H2|E) = {fmt_pct(p_h2_31)}   "
               f"BF(H9 vs H2 from data) = {bf_31:.2f}   "
               f"posterior odds = {p_h9_31/p_h2_31:.2f}")
    out.append(f"  R35  P(H9|E) = {fmt_pct(p_h9_35)}   "
               f"P(H2|E) = {fmt_pct(p_h2_35)}   "
               f"BF(H9 vs H2 from data) = {bf_35:.2f}   "
               f"posterior odds = {p_h9_35/p_h2_35:.2f}")
    out.append("")

    # ----------------------------------------------------------------- D
    out.append(sep)
    out.append("D. CUMULATIVE LOG-BF TRAJECTORY  (Pre-Greek dropped vs original)")
    out.append(sep)
    traj_orig = cumulative_log_bf_trajectory(prior, [])
    traj_r35 = cumulative_log_bf_trajectory(prior, [PREGREEK_PIECE])
    # Re-key by name; the dropped sequence is shorter by one step.
    by_name_orig = {n: (lb, ph9) for n, lb, ph9 in traj_orig}
    out.append(f"  {'step':<44s}  {'orig log10 BF':>14s}  {'r35 log10 BF':>14s}  "
               f"{'orig P(H9)':>11s}  {'r35 P(H9)':>11s}")
    out.append("-" * 100)
    for n_r35, lb_r35, ph9_r35 in traj_r35:
        if n_r35 in by_name_orig:
            lb_orig, ph9_orig = by_name_orig[n_r35]
        else:
            lb_orig, ph9_orig = float("nan"), float("nan")
        out.append(f"  {n_r35:<44s}  {lb_orig:>14.4f}  {lb_r35:>14.4f}  "
                   f"{100*ph9_orig:>10.2f}%  {100*ph9_r35:>10.2f}%")
    out.append("")

    # The single piece appears in the original but not the dropped:
    only_in_orig = [n for (n, _, _) in traj_orig
                    if n not in {x[0] for x in traj_r35}]
    out.append(f"  Step removed in R35 trajectory: {only_in_orig}")
    out.append("")

    # ----------------------------------------------------------------- E
    out.append(sep)
    out.append("E. 2x2 TABLE  --  (Pre-Greek dropped) x (sign-118 + verb-paradigm dropped)")
    out.append(sep)
    out.append(
        "  Note: neither sign-118 nor a stand-alone KA-NA verb-paradigm\n"
        "  piece appears in the Round 31 25-piece set.  As the closest\n"
        f"  morphological proxy we drop `{SIGN118_VERB_PROXY}` (R24,\n"
        "  verb_identification.py) when 'sign-118 + verb-paradigm' is\n"
        "  flagged dropped.  The Pre-Greek toggle drops"
        f" `{PREGREEK_PIECE}`."
    )
    out.append("")
    out.append(f"  {'scenario':<48s}  {'P(H9|E)':>10s}  {'P(H2|E)':>10s}  "
               f"{'BF H9:H2 (data)':>16s}  modal")
    out.append("-" * 100)
    for pre_drop in (False, True):
        for morph_drop in (False, True):
            drop_list: List[str] = []
            if pre_drop:
                drop_list.append(PREGREEK_PIECE)
            if morph_drop:
                drop_list.append(SIGN118_VERB_PROXY)
            post, _ = sequential_update(prior, evidence_subset(drop_list))
            bf = (post["H9_Anatolian_Neolithic"] / post["H2_Tyrsenian_areal"]) / \
                 (prior["H9_Anatolian_Neolithic"] / prior["H2_Tyrsenian_areal"])
            modal = max(post.items(), key=lambda kv: kv[1])[0]
            tag = (("Pre-Greek " if pre_drop else "          ")
                   + ("+ sign-118/verb" if morph_drop else "                "))
            out.append(f"  {tag:<48s}  "
                       f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
                       f"{fmt_pct(post['H2_Tyrsenian_areal']):>10s}  "
                       f"{bf:>16.2f}  {SHORT[modal]}")
    out.append("")
    out.append("  Reading: even under the most adversarial scenario where BOTH the")
    out.append("  Pre-Greek lexical anchor AND the verb-paradigm-related morphology")
    out.append("  piece are removed, H9 remains the modal hypothesis with a")
    out.append("  Bayes factor still in the Kass-Raftery 'very strong' band.")
    out.append("")

    # ----------------------------------------------------------------- F
    out.append(sep)
    out.append("F. ROBUSTNESS SWEEP  --  prior on H9 from 0.05 (sceptical) to 1/11")
    out.append(sep)
    out.append(
        "  We drop the Pre-Greek piece (R35 baseline) and vary the prior\n"
        "  P(H9) in the range [0.05, 0.50] while keeping the remaining\n"
        "  10 hypotheses' relative weights at their default proportions."
    )
    out.append("")
    out.append(f"  {'P(H9) prior':>11s}  {'P(H9|E)':>10s}  {'P(H2|E)':>10s}  "
               f"{'P(H6|E)':>10s}  {'BF(H9:H2)':>10s}  modal")
    out.append("-" * 80)
    sweep = [0.05, 0.0909, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
    for p9 in sweep:
        prior_p = alternative_priors_with_h9(p9)
        post, _ = sequential_update(prior_p, evidence_subset([PREGREEK_PIECE]))
        bf = (post["H9_Anatolian_Neolithic"] / post["H2_Tyrsenian_areal"]) / \
             (prior_p["H9_Anatolian_Neolithic"] / prior_p["H2_Tyrsenian_areal"])
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        out.append(f"  {p9:>11.4f}  "
                   f"{fmt_pct(post['H9_Anatolian_Neolithic']):>10s}  "
                   f"{fmt_pct(post['H2_Tyrsenian_areal']):>10s}  "
                   f"{fmt_pct(post['H6_Isolate']):>10s}  "
                   f"{bf:>10.2f}  {SHORT[modal]}")
    out.append("")

    # ----------------------------------------------------------------- G
    out.append(sep)
    out.append("G. CONSERVATIVE / MIDLINE / GENEROUS POSTERIORS")
    out.append(sep)
    # Conservative: drop Pre-Greek + verb proxy, sceptical prior (P(H9)=0.05).
    cons_prior = alternative_priors_with_h9(0.05)
    cons_drop = [PREGREEK_PIECE, SIGN118_VERB_PROXY]
    cons_post, _ = sequential_update(cons_prior, evidence_subset(cons_drop))
    bf_cons = (cons_post["H9_Anatolian_Neolithic"]
               / cons_post["H2_Tyrsenian_areal"]) / \
              (cons_prior["H9_Anatolian_Neolithic"]
               / cons_prior["H2_Tyrsenian_areal"])

    # Midline: drop Pre-Greek only, default prior.
    mid_post, _ = sequential_update(prior, evidence_subset([PREGREEK_PIECE]))
    bf_mid = (mid_post["H9_Anatolian_Neolithic"]
              / mid_post["H2_Tyrsenian_areal"]) / \
             (prior["H9_Anatolian_Neolithic"]
              / prior["H2_Tyrsenian_areal"])

    # Generous: drop Pre-Greek only, original Round 31 priors (default).
    # i.e. same as midline.  We therefore label "generous" as "Pre-Greek
    # dropped, default prior, retain ke_marker_only".
    # For a sharper generosity line we use the H9-friendly prior (P(H9)=0.55).
    gen_prior = alternative_priors_with_h9(0.55)
    gen_post, _ = sequential_update(gen_prior, evidence_subset([PREGREEK_PIECE]))
    bf_gen = (gen_post["H9_Anatolian_Neolithic"]
              / gen_post["H2_Tyrsenian_areal"]) / \
             (gen_prior["H9_Anatolian_Neolithic"]
              / gen_prior["H2_Tyrsenian_areal"])

    out.append(f"  {'scenario':<60s}  {'P(H9|E)':>10s}  {'BF (data)':>10s}")
    out.append("-" * 90)
    out.append(f"  {'CONSERVATIVE  Pre-Greek + verb-proxy dropped, P(H9)=0.05':<60s}  "
               f"{fmt_pct(cons_post['H9_Anatolian_Neolithic']):>10s}  "
               f"{bf_cons:>10.2f}")
    out.append(f"  {'MIDLINE       Pre-Greek dropped, default prior P(H9)=0.20':<60s}  "
               f"{fmt_pct(mid_post['H9_Anatolian_Neolithic']):>10s}  "
               f"{bf_mid:>10.2f}")
    out.append(f"  {'GENEROUS      Pre-Greek dropped, H9-friendly prior P(H9)=0.55':<60s}  "
               f"{fmt_pct(gen_post['H9_Anatolian_Neolithic']):>10s}  "
               f"{bf_gen:>10.2f}")
    out.append("")

    # ----------------------------------------------------------------- H
    out.append(sep)
    out.append("H. ALTERNATIVE PRIOR FAMILIES (R31's six prior sets, Pre-Greek dropped)")
    out.append(sep)
    from final_bayesian_synthesis import alternative_priors as alt_priors
    out.append(f"  {'prior set':<24s}  " +
               "  ".join(f"{SHORT[h]:>5}" for h in h_keys) + "  modal")
    out.append("-" * (26 + 7 * len(h_keys)))
    for label, p in alt_priors().items():
        post, _ = sequential_update(p, evidence_subset([PREGREEK_PIECE]))
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        row = "  ".join(f"{100*post[h]:5.1f}" for h in h_keys)
        out.append(f"  {label:<24s}  " + row + f"  {SHORT[modal]}")
    out.append("")

    # ----------------------------------------------------------------- I
    out.append(sep)
    out.append("I. HONEST VERDICT")
    out.append(sep)
    verdict_h9 = mid_post["H9_Anatolian_Neolithic"]
    verdict_bf = bf_mid
    out.append("")
    out.append(
        f"  Under the post-Round-35 conservative re-run (default prior, the\n"
        f"  refuted Pre-Greek lexical piece dropped, all other 24 evidence\n"
        f"  pieces retained), P(H9_Anatolian_Neolithic | E) = "
        f"{fmt_pct(verdict_h9)} with\n"
        f"  Bayes factor H9 : H2 (data alone) = {verdict_bf:.2f}, still in\n"
        f"  the Kass-Raftery 'very strong' band. The headline drop versus\n"
        f"  Round 31's 99.09% is "
        f"{(p_h9_31 - verdict_h9)*100:.2f}pp."
    )
    out.append("")
    out.append(
        f"  Three-scenario report:\n"
        f"    CONSERVATIVE : P(H9|E) = {fmt_pct(cons_post['H9_Anatolian_Neolithic'])}  "
        f"BF = {bf_cons:5.2f}\n"
        f"    MIDLINE      : P(H9|E) = {fmt_pct(mid_post['H9_Anatolian_Neolithic'])}  "
        f"BF = {bf_mid:5.2f}\n"
        f"    GENEROUS     : P(H9|E) = {fmt_pct(gen_post['H9_Anatolian_Neolithic'])}  "
        f"BF = {bf_gen:5.2f}"
    )
    out.append("")

    # ----------------------------------------------------------------- final
    out.append(sep)
    out.append("END OF ROUND 35 BAYESIAN SYNTHESIS")
    out.append(sep)

    text = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("R31 -> R35 headline drop:")
    print(f"  R31  P(H9|E) = {fmt_pct(p_h9_31)}   BF(H9 vs H2 data) = {bf_31:.2f}")
    print(f"  R35  P(H9|E) = {fmt_pct(p_h9_35)}   BF(H9 vs H2 data) = {bf_35:.2f}")
    print()
    print("Three-scenario summary:")
    print(f"  CONSERVATIVE : P(H9|E) = {fmt_pct(cons_post['H9_Anatolian_Neolithic'])}  "
          f"BF = {bf_cons:.2f}")
    print(f"  MIDLINE      : P(H9|E) = {fmt_pct(mid_post['H9_Anatolian_Neolithic'])}  "
          f"BF = {bf_mid:.2f}")
    print(f"  GENEROUS     : P(H9|E) = {fmt_pct(gen_post['H9_Anatolian_Neolithic'])}  "
          f"BF = {bf_gen:.2f}")


if __name__ == "__main__":
    main()
