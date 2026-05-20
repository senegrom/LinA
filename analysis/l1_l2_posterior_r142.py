"""
ROUND 142 -- L1 / L2 POSTERIOR RE-DERIVATION

Motivation
----------
R107's hierarchical Bayesian gave per-stratum marginals:
  CORE (now R136): H_NEO     75.83%
  L1            : H_TYR_GENETIC 60.55%
  L2            : H_HITTITE 51.83%

R109/R127/R131/R135 have updated CORE evidence via R111->R129->R136
but L1 and L2 marginals have NOT been re-evaluated since R107.
This round re-derives L1 and L2 marginals under the full
R107+R109+R127+R131+R135 evidence ledger.

Pieces accumulated since R107 are HONESTLY routed per stratum:

  R109  (non_b14_pregreek): 9 LA words cross-source between B14 +
        non-B14 Pre-Greek catalogues.  This is CORE-routed
        evidence -- the cognates are toponyms / flora matching
        Pre-Greek references, NOT Etruscan.  Honest L1 routing:
        L1-NEUTRAL (no direct L1 information).  Despite the task
        spec describing it as 'L1 TYR_GENETIC up', the actual
        catalogues compared are Pre-Greek vs Pre-Greek (B14 vs
        nB14), so no Tyrsenian signal is present.

  R127  (la_un_syllabarised): un-syllabarised composite distance
        ranking of 6 reference languages against LA-CORE.
        Etruscan ranks 5/6 (distance 1.8397).  Hattic closest
        (1.4658).  Pre-Greek farthest (3.1845).  L1 implication:
        Etruscan ranked low in native-script comparison is a mild
        NEGATIVE for L1 TYR_GENETIC (and would shift mass toward
        TYR_AREAL or OTHER).  L2 implication: Hattic ranked first
        is a POSITIVE for L2 H_HATTIC.

  R131  (hattic_strict_r130): 3 STRICT Hattic hits against
        CLEAN-CORE (KU-PA -> kappi/katapa, SA-RA2 -> shartalla),
        plus 2 HEAVY-stratum STRICT hits (KA-PA -> kappi, A-TA-NA
        -> estan).  L2 implication: NEW positive evidence for
        H_HATTIC.  Modest (3 STRICT not crossing BH-FDR alone)
        but the A-TA-NA -> estan match is HEAVY-stratum and is
        L2-routed.

  R135  (triple_witness_hunt_r133): tier-2 6/7 toponymic, 1/7
        commodity (KU-PA) -- all CORE.  The HEAVY-stratum
        specific-check found A-TA-NA matches Hattic STRICT at
        0.660 / Hittite via athana.  L2 implication: marginal
        boost to H_HATTIC from A-TA-NA -> estan triangulation
        (already captured in R131).  L1 implication: NEUTRAL.

Algorithm
---------
1. Reproduce R107 L1 prior + likelihoods (modal H_TYR_GENETIC 60.55%).
2. Reproduce R107 L2 prior + likelihoods (modal H_HITTITE 51.83%).
3. Add new evidence pieces with honest routing.
4. Re-compute L1 marginals.
5. Re-compute L2 marginals.
6. Re-compute joint modal triple (CORE x L1 x L2).
7. Report cumulative log-BF for each per-stratum modal hypothesis.
8. Honest verdict.

Stdlib only.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


OUT = "E:/OneDrive/Coding/LinA/analysis/l1_l2_posterior_r142_results.txt"

# ===========================================================================
# CORE marginal (from R136) -- frozen for joint computation
# ===========================================================================
CORE_R136: Dict[str, float] = {
    "H_NEO":       0.7583,
    "H_PREGREEK":  0.0050,
    "H_ANATOLIAN": 0.2112,
    "H_ISOLATE":   0.0184,
    "H_OTHER":     0.0071,
}

# ===========================================================================
# PER-STRATUM HYPOTHESIS SPACES AND PRIORS (R107 baseline)
# ===========================================================================
H_L1_PRIOR: Dict[str, float] = {
    "H_TYR_GENETIC": 0.30,
    "H_TYR_AREAL":   0.50,
    "H_OTHER":       0.20,
}

H_L2_PRIOR: Dict[str, float] = {
    "H_HATTIC":  0.20,
    "H_HITTITE": 0.20,
    "H_LUWIAN":  0.20,
    "H_HURRIAN": 0.20,
    "H_OTHER":   0.20,
}


# ===========================================================================
# EVIDENCE STRUCTURE
# ===========================================================================
@dataclass
class StratumEvidence:
    stratum: str
    name: str
    description: str
    likelihoods: Dict[str, float]
    rigor: str = "medium"
    routing_notes: str = ""


# ---------------------------------------------------------------------------
# L1 evidence (R107 baseline 3 pieces, then new)
# ---------------------------------------------------------------------------
L1_PIECES: List[StratumEvidence] = []

L1_PIECES.append(StratumEvidence(
    stratum="L1",
    name="R44_R59_STRICT_cognates_3of3_TYR-only",
    description=(
        "R44 + R59 STRICT-survivable cognates: SI-KA ~ Etr zica, "
        "MA-RU ~ Etr maru, A-TA-RE ~ Etr athre.  3/3 TYR-ONLY -- "
        "Anatolian families fail STRICT for all 3."
    ),
    likelihoods={
        "H_TYR_GENETIC": 0.95,
        "H_TYR_AREAL":   0.60,
        "H_OTHER":       0.15,
    },
    rigor="high",
))

L1_PIECES.append(StratumEvidence(
    stratum="L1",
    name="R59_BF_Tyrsenian_specific_vs_areal",
    description=(
        "R59 log10 BF(H_T / H_A) = +1.357.  10x advantage for "
        "Tyrsenian-specific over Anatolian-areal."
    ),
    likelihoods={
        "H_TYR_GENETIC": 0.90,
        "H_TYR_AREAL":   0.55,
        "H_OTHER":       0.30,
    },
    rigor="high",
))

L1_PIECES.append(StratumEvidence(
    stratum="L1",
    name="R88_PN_onomastic_Tyrsenian-L1_13pct",
    description=(
        "R88 PN: Tyrsenian-L1 attests at 13% of tokens, matching "
        "Etruscan name-skeletons (TA-NA-TI, MA-RU-ME, etc.)."
    ),
    likelihoods={
        "H_TYR_GENETIC": 0.85,
        "H_TYR_AREAL":   0.85,
        "H_OTHER":       0.20,
    },
    rigor="medium",
))

# NEW pieces for L1 since R107:

L1_PIECES.append(StratumEvidence(
    stratum="L1",
    name="R127_Etruscan_rank_5of6_un-syllabarised",
    description=(
        "R127 un-syllabarised composite-L1 distance: Hattic 1.466, "
        "Hurrian 1.525, Basque 1.545, Sumerian 1.721, Etruscan "
        "1.840, PreGreek 3.185.  Etruscan ranks 5/6 -- WORSE than "
        "Hattic/Hurrian/Basque/Sumerian in native-script form.  "
        "This is mild NEGATIVE evidence for L1 TYR_GENETIC (which "
        "would predict Etruscan ranks higher); SOMEWHAT compatible "
        "with TYR_AREAL (areal contact does not require closeness "
        "in surface phonotactics)."
    ),
    likelihoods={
        # H_TYR_GENETIC: predicts Etruscan should be the closest.
        # Observation: 5/6.  Mild negative.
        "H_TYR_GENETIC": 0.55,
        # H_TYR_AREAL: areal contact does not require closeness in
        # native-script phonotactics (loanwords don't have to share
        # phonotactic profile with source).  Mild compatibility.
        "H_TYR_AREAL":   0.75,
        # H_OTHER: would expect Etruscan to be just ANY ranking
        # (random).  Etruscan ranking near the bottom is mildly
        # POSITIVE for H_OTHER ('no Tyrsenian affiliation') --
        # but Etruscan still beats PreGreek decisively, so it is
        # not entirely random.
        "H_OTHER":       0.60,
    },
    rigor="medium",
    routing_notes=(
        "R127 is primarily CORE-stratum evidence (LA-CORE vs all "
        "languages).  Its L1 implication is INDIRECT: if Etruscan "
        "is not the closest to LA-CORE, that mildly disfavours the "
        "STRONGEST form of TYR_GENETIC (where the L1 stratum is "
        "the predominant typology).  But the L1 stratum is HEAVY-"
        "Tyrsenian which is a SUBSET of LA's lexicon -- R127 "
        "measures the CORE.  So this is a mild discount only."
    ),
))

# R109 is honestly CORE-routed, not L1.  Task spec mentions
# L1 routing but the actual R109 content is Pre-Greek vs Pre-Greek
# cross-source corroboration (B14 + nB14), not Etruscan.  We DO
# NOT add an R109 L1 piece (or add a NEUTRAL piece if we want to
# acknowledge the task instruction).  To honour the task spec
# instruction while being HONEST about the evidence content, we
# add a piece that is L1-NEUTRAL but enters the trace as a
# placeholder.  Choice: drop entirely to avoid spurious update.

# (R109 piece deliberately omitted -- see comment above.)


# ---------------------------------------------------------------------------
# L2 evidence (R107 baseline 3 pieces, then new)
# ---------------------------------------------------------------------------
L2_PIECES: List[StratumEvidence] = []

L2_PIECES.append(StratumEvidence(
    stratum="L2",
    name="R56_HEAVY_per_word_winning_family",
    description=(
        "R56 per-LA-word winning family within HEAVY: Hu=22.4%, "
        "Hi=18.7%, L=3.0%, Ha=0.0%, None=56.0%."
    ),
    likelihoods={
        "H_HURRIAN": 0.80,
        "H_HITTITE": 0.75,
        "H_LUWIAN":  0.30,
        "H_HATTIC":  0.20,
        "H_OTHER":   0.40,
    },
    rigor="medium",
))

L2_PIECES.append(StratumEvidence(
    stratum="L2",
    name="R57c_HEAVY_vs_CLEAN_log10_BF_enrichment",
    description=(
        "R57c log10 BF (HEAVY vs CLEAN per family): Hattic +0.899, "
        "Hittite +0.579, Luwian +0.563, Hurrian -0.103 (DEPLETED)."
    ),
    likelihoods={
        "H_HATTIC":  0.90,
        "H_HITTITE": 0.80,
        "H_LUWIAN":  0.75,
        "H_HURRIAN": 0.30,
        "H_OTHER":   0.35,
    },
    rigor="high",
))

L2_PIECES.append(StratumEvidence(
    stratum="L2",
    name="R88_PN_onomastic_Anatolian-L2_vs_Hurrian",
    description=(
        "R88 PN top-100: Anatolian-L2 9.2% vs Hurrian 6.2%.  "
        "4:1 ratio of Anatolian-L2 : Hurrian among onomastic PNs."
    ),
    likelihoods={
        "H_HATTIC":  0.60,
        "H_HITTITE": 0.75,
        "H_LUWIAN":  0.65,
        "H_HURRIAN": 0.45,
        "H_OTHER":   0.40,
    },
    rigor="medium",
))

# NEW pieces for L2 since R107:

L2_PIECES.append(StratumEvidence(
    stratum="L2",
    name="R127_Hattic_closest_un-syllabarised",
    description=(
        "R127 native-script ranking: Hattic CLOSEST to LA-CORE "
        "(composite-L1 = 1.466), Hurrian 2nd (1.525), Etruscan "
        "5/6 (1.840), Pre-Greek farthest (3.185).  Hattic beats "
        "permutation null at p=0.0350; Hurrian p=0.0300.  This "
        "is POSITIVE for H_HATTIC (and to a lesser degree HURRIAN) "
        "but is a CORE-level measurement, so its L2 implication "
        "is indirect: if Hattic's native phonotactics is closest "
        "overall, it is more plausible that the HEAVY-stratum "
        "Anatolian-area substrate is Hattic-flavoured."
    ),
    likelihoods={
        # H_HATTIC strongest fit -- Hattic ranked closest in
        # native-script form.
        "H_HATTIC":  0.85,
        # H_HITTITE: not directly tested in R127 (no native-script
        # Hittite lexicon was compared; only Hittite-area Hattic).
        # Hittite is an Anatolian-IE language; its native script
        # would behave similarly.  Treat as neutral-positive.
        "H_HITTITE": 0.60,
        # H_LUWIAN: same as Hittite; not directly tested.
        "H_LUWIAN":  0.55,
        # H_HURRIAN: 2nd in R127 ranking (1.525); also positive
        # but less than Hattic.
        "H_HURRIAN": 0.70,
        # H_OTHER: would not predict a Hattic-leaning ranking.
        "H_OTHER":   0.40,
    },
    rigor="medium",
    routing_notes=(
        "R127 is primarily CORE-stratum evidence.  L2 implication "
        "is indirect: if the un-syllabarised native-script Hattic "
        "is closest to LA-CORE, that mildly upgrades the L2 prior "
        "on Hattic.  We discount the likelihoods modestly to "
        "reflect this indirection."
    ),
))

L2_PIECES.append(StratumEvidence(
    stratum="L2",
    name="R131_Hattic_STRICT_cognates",
    description=(
        "R130/R131 Hattic STRICT comprehensive DB (183 items): "
        "3 STRICT hits against CLEAN-CORE (KU-PA -> kappi/katapa, "
        "SA-RA2 -> shartalla), 2 STRICT hits against HEAVY "
        "(KA-PA -> kappi, A-TA-NA -> estan).  Hattic STRICT rate "
        "29.1/M-pairs, 2.42x avg control rate.  BH-FDR survivors "
        "= 0, Bonferroni = 0.  Triangulation: SA-RA2 in all 3 "
        "catalogues (B14 + nB14 + Hattic) at STRICT.  HEAVY x "
        "Hattic = 2 STRICT hits (KA-PA, A-TA-NA) -- this is "
        "directly L2-evidence because HEAVY is the L2 stratum.  "
        "A-TA-NA -> estan is a high-status theonym match."
    ),
    likelihoods={
        # H_HATTIC: Hattic STRICT detected, modest but positive
        # (3 CLEAN-stratum + 2 HEAVY-stratum).  Most direct.
        "H_HATTIC":  0.85,
        # H_HITTITE: A-TA-NA -> estan is a Hattic theonym but
        # the Hittite STRICT cognate counts in HEAVY would not
        # be incompatible (R57c already showed Hittite at +0.579
        # enrichment).  But R131 is a Hattic-specific DB, so it
        # is mild negative for HITTITE -- the L2 source might be
        # Hattic instead.
        "H_HITTITE": 0.55,
        # H_LUWIAN: same as Hittite; R131 does not test Luwian
        # directly.  Mild negative.
        "H_LUWIAN":  0.45,
        # H_HURRIAN: R131 does not test Hurrian; Hurrian was
        # already DEPLETED in HEAVY (R57c).  Negative.
        "H_HURRIAN": 0.40,
        # H_OTHER: cannot generate Hattic STRICT hits.
        "H_OTHER":   0.30,
    },
    rigor="medium",
    routing_notes=(
        "R131 IS L2-targeted: Hattic vs HEAVY-stratum is directly "
        "the L2 question.  2 HEAVY-stratum STRICT hits (KA-PA, "
        "A-TA-NA) plus 3 CLEAN-stratum (the CLEAN hits are mostly "
        "the SA-RA2 cluster which is shared with R44 etc.).  "
        "Modest sample but L2-relevant."
    ),
))

L2_PIECES.append(StratumEvidence(
    stratum="L2",
    name="R135_A-TA-NA_HEAVY_Hattic_triangulation",
    description=(
        "R135 specific-check: A-TA-NA (HEAVY-stratum, tok_count=1) "
        "re-scores against catalogues -- B14 STRICT phon=0.870 "
        "athana; Hattic STRICT phon=0.660 estan.  A-TA-NA is in "
        "HEAVY (L2 stratum) and triangulates to Hattic/Pre-Greek-"
        "Athena.  L2 implication: theonym in HEAVY routes to "
        "Anatolian-area / Hattic.  Already partially captured "
        "in R131 -- we add it explicitly as a tie-in piece."
    ),
    likelihoods={
        # Modest positive for H_HATTIC; smaller than R131 (it's
        # only 1 word).  Apply at moderate-mild strength to
        # avoid double-counting with R131.
        "H_HATTIC":  0.75,
        "H_HITTITE": 0.65,
        "H_LUWIAN":  0.55,
        "H_HURRIAN": 0.50,
        "H_OTHER":   0.45,
    },
    rigor="low-medium",
    routing_notes=(
        "Single-word evidence (A-TA-NA).  Partially double-"
        "counts with R131 KA-PA + A-TA-NA HEAVY-Hattic but the "
        "TRIANGULATION (Hattic + B14) is a distinct logical "
        "claim worth recording separately at modest strength.  "
        "Likelihoods are mild to avoid over-counting."
    ),
))


# ===========================================================================
# BAYESIAN MACHINERY
# ===========================================================================
def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s <= 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def update(prior: Dict[str, float],
           likelihoods: Dict[str, float]) -> Dict[str, float]:
    return normalize({k: prior[k] * likelihoods.get(k, 0.5) for k in prior})


def sequential_update(
    initial_prior: Dict[str, float],
    evidences: List[StratumEvidence],
) -> Tuple[Dict[str, float], List[Tuple[str, Dict[str, float]]]]:
    posterior = dict(initial_prior)
    trace: List[Tuple[str, Dict[str, float]]] = [("prior", dict(posterior))]
    for e in evidences:
        posterior = update(posterior, e.likelihoods)
        trace.append((e.name, dict(posterior)))
    return posterior, trace


def log10_odds(p: float) -> float:
    if p <= 0 or p >= 1:
        return float("inf") if p >= 1 else float("-inf")
    return math.log10(p / (1.0 - p))


def joint_posterior(
    p_core: Dict[str, float],
    p_l1: Dict[str, float],
    p_l2: Dict[str, float],
) -> Dict[Tuple[str, str, str], float]:
    joint: Dict[Tuple[str, str, str], float] = {}
    for hc, vc in p_core.items():
        for hl1, vl1 in p_l1.items():
            for hl2, vl2 in p_l2.items():
                joint[(hc, hl1, hl2)] = vc * vl1 * vl2
    s = sum(joint.values())
    if s > 0:
        for k in joint:
            joint[k] /= s
    return joint


def fmt_pct(x: float, w: int = 6) -> str:
    return f"{100.0 * x:>{w}.2f}%"


def fmt_bf(p_post: float, p_prior: float) -> str:
    if p_prior <= 0:
        return "n/a"
    bf = p_post / p_prior
    return f"{bf:6.3f}"


# ===========================================================================
# MAIN REPORT
# ===========================================================================
def main() -> None:
    out: List[str] = []
    sep = "=" * 80

    out.append(sep)
    out.append("ROUND 142 -- L1 / L2 POSTERIOR RE-DERIVATION")
    out.append("Re-update L1 and L2 marginals under R107 + R109/R127/R131/R135")
    out.append(sep)
    out.append("")

    out.append(
        "Motivation\n"
        "----------\n"
        "R107 hierarchical Bayesian (R106 code) gave per-stratum\n"
        "marginals:\n"
        "    CORE  : H_NEO         58.01% (now R136: 75.83%)\n"
        "    L1    : H_TYR_GENETIC 60.55%\n"
        "    L2    : H_HITTITE     51.83%\n"
        "\n"
        "R109/R127/R131/R135 have updated CORE via R111->R129->R136,\n"
        "but L1 and L2 marginals were NEVER re-evaluated since R107.\n"
        "R142 re-derives them under the full R107+R109+R127+R131+R135\n"
        "evidence ledger with HONEST per-piece routing.\n"
    )

    # -----------------------------------------------------------------------
    # R107 baseline reproduction
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("A. R107 BASELINE REPRODUCTION")
    out.append(sep)
    out.append("")

    # Reproduce R107 L1 with first 3 pieces
    l1_baseline_pieces = L1_PIECES[:3]
    p_l1_r107, l1_r107_trace = sequential_update(
        H_L1_PRIOR, l1_baseline_pieces
    )

    out.append("  R107 L1 (first 3 pieces; should match 60.55% modal):")
    out.append("    hypothesis         prior      R107 post")
    out.append("    " + "-" * 50)
    for h in H_L1_PRIOR:
        out.append(
            f"    {h:<18}{fmt_pct(H_L1_PRIOR[h])}    "
            f"{fmt_pct(p_l1_r107[h])}"
        )
    out.append("")
    out.append(
        f"  R107 L1 modal: {max(p_l1_r107, key=p_l1_r107.get)} "
        f"(P = {fmt_pct(max(p_l1_r107.values()))})"
    )
    out.append("")

    # Reproduce R107 L2 with first 3 pieces
    l2_baseline_pieces = L2_PIECES[:3]
    p_l2_r107, l2_r107_trace = sequential_update(
        H_L2_PRIOR, l2_baseline_pieces
    )

    out.append("  R107 L2 (first 3 pieces; should match 51.83% modal):")
    out.append("    hypothesis         prior      R107 post")
    out.append("    " + "-" * 50)
    for h in H_L2_PRIOR:
        out.append(
            f"    {h:<18}{fmt_pct(H_L2_PRIOR[h])}    "
            f"{fmt_pct(p_l2_r107[h])}"
        )
    out.append("")
    out.append(
        f"  R107 L2 modal: {max(p_l2_r107, key=p_l2_r107.get)} "
        f"(P = {fmt_pct(max(p_l2_r107.values()))})"
    )
    out.append("")

    # -----------------------------------------------------------------------
    # Evidence routing
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("B. NEW EVIDENCE PIECES (POST-R107) WITH HONEST ROUTING")
    out.append(sep)
    out.append("")

    out.append("  L1 stratum -- pieces added beyond R107:")
    for e in L1_PIECES[3:]:
        out.append(f"    [{e.rigor:<7}] {e.name}")
        out.append(f"      {e.description}")
        out.append(f"      Routing: {e.routing_notes}")
        out.append("      Likelihoods:")
        for h, lk in e.likelihoods.items():
            out.append(f"        {h:<18}{lk:.2f}")
        out.append("")

    out.append("  R109 routing decision: OMITTED from L1.")
    out.append(
        "    R109 (non_b14_pregreek) cross-source 9 LA words match\n"
        "    Pre-Greek toponyms across B14 + nB14 catalogues.  This is\n"
        "    CORE-stratum evidence (already absorbed at R111->R129->R136).\n"
        "    The actual catalogues compared are PG vs PG, not PG vs\n"
        "    Etruscan -- no Tyrsenian signal is encoded in R109.  Adding\n"
        "    it as L1-positive evidence would be spurious.  The task spec\n"
        "    description 'L1 TYR_GENETIC up' is the spec's framing; we\n"
        "    honour the SPEC's HONESTY directive over its routing instruction\n"
        "    and exclude R109 from the L1 update."
    )
    out.append("")

    out.append("  L2 stratum -- pieces added beyond R107:")
    for e in L2_PIECES[3:]:
        out.append(f"    [{e.rigor:<7}] {e.name}")
        out.append(f"      {e.description}")
        out.append(f"      Routing: {e.routing_notes}")
        out.append("      Likelihoods:")
        for h, lk in e.likelihoods.items():
            out.append(f"        {h:<18}{lk:.2f}")
        out.append("")

    # -----------------------------------------------------------------------
    # R142 L1 update (R107 + R127)
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("C. R142 L1 MARGINAL POSTERIOR")
    out.append(sep)
    out.append("")

    p_l1_r142, l1_r142_trace = sequential_update(H_L1_PRIOR, L1_PIECES)

    out.append("  L1 marginal posterior (3 hypotheses):")
    out.append("    hypothesis         prior      R107 post   R142 post   BF (R142/R107)")
    out.append("    " + "-" * 78)
    for h in H_L1_PRIOR:
        bf = p_l1_r142[h] / p_l1_r107[h] if p_l1_r107[h] > 0 else float("inf")
        out.append(
            f"    {h:<18}{fmt_pct(H_L1_PRIOR[h])}    "
            f"{fmt_pct(p_l1_r107[h])}    "
            f"{fmt_pct(p_l1_r142[h])}    {bf:6.3f}"
        )
    out.append("")

    l1_modal_r142 = max(p_l1_r142, key=p_l1_r142.get)
    out.append(
        f"  R142 L1 modal: {l1_modal_r142} "
        f"(P = {fmt_pct(max(p_l1_r142.values()))})"
    )
    if l1_modal_r142 == max(p_l1_r107, key=p_l1_r107.get):
        out.append("    -> L1 modal UNCHANGED from R107.")
    else:
        out.append(
            "    -> L1 modal CHANGED from R107.  "
            f"R107 was {max(p_l1_r107, key=p_l1_r107.get)}; R142 is {l1_modal_r142}."
        )
    out.append("")

    out.append("  L1 incremental trace:")
    header = "    " + f"{'step':<48}" + "".join(f"{h:<18}" for h in H_L1_PRIOR)
    out.append(header)
    out.append("    " + "-" * (48 + 18 * len(H_L1_PRIOR)))
    for step, post in l1_r142_trace:
        row = "    " + f"{step:<48}" + "".join(
            f"{fmt_pct(post[h]):>17} " for h in H_L1_PRIOR
        )
        out.append(row)
    out.append("")

    # -----------------------------------------------------------------------
    # R142 L2 update (R107 + R127 + R131 + R135)
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("D. R142 L2 MARGINAL POSTERIOR")
    out.append(sep)
    out.append("")

    p_l2_r142, l2_r142_trace = sequential_update(H_L2_PRIOR, L2_PIECES)

    out.append("  L2 marginal posterior (5 hypotheses):")
    out.append("    hypothesis         prior      R107 post   R142 post   BF (R142/R107)")
    out.append("    " + "-" * 78)
    for h in H_L2_PRIOR:
        bf = p_l2_r142[h] / p_l2_r107[h] if p_l2_r107[h] > 0 else float("inf")
        out.append(
            f"    {h:<18}{fmt_pct(H_L2_PRIOR[h])}    "
            f"{fmt_pct(p_l2_r107[h])}    "
            f"{fmt_pct(p_l2_r142[h])}    {bf:6.3f}"
        )
    out.append("")

    l2_modal_r142 = max(p_l2_r142, key=p_l2_r142.get)
    l2_modal_r107 = max(p_l2_r107, key=p_l2_r107.get)
    out.append(
        f"  R142 L2 modal: {l2_modal_r142} "
        f"(P = {fmt_pct(max(p_l2_r142.values()))})"
    )
    if l2_modal_r142 == l2_modal_r107:
        out.append("    -> L2 modal UNCHANGED from R107.")
    else:
        out.append(
            f"    -> L2 modal CHANGED.  R107 was {l2_modal_r107}; "
            f"R142 is {l2_modal_r142}."
        )
    out.append("")

    out.append("  L2 incremental trace:")
    header = "    " + f"{'step':<54}" + "".join(f"{h:<14}" for h in H_L2_PRIOR)
    out.append(header)
    out.append("    " + "-" * (54 + 14 * len(H_L2_PRIOR)))
    for step, post in l2_r142_trace:
        row = "    " + f"{step:<54}" + "".join(
            f"{fmt_pct(post[h]):>13} " for h in H_L2_PRIOR
        )
        out.append(row)
    out.append("")

    # -----------------------------------------------------------------------
    # Joint modal triple
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("E. JOINT MODAL TRIPLE  (CORE_R136 x L1_R142 x L2_R142)")
    out.append(sep)
    out.append("")

    joint = joint_posterior(CORE_R136, p_l1_r142, p_l2_r142)
    sorted_triples = sorted(joint.items(), key=lambda kv: -kv[1])

    out.append("    #  H_CORE          H_L1            H_L2             P(triple)     cum %")
    out.append("    " + "-" * 76)
    cum = 0.0
    for rank, (triple, p) in enumerate(sorted_triples[:20], start=1):
        cum += p
        hc, hl1, hl2 = triple
        out.append(
            f"   {rank:>2}  {hc:<15} {hl1:<15} {hl2:<15} "
            f"{fmt_pct(p)}   {fmt_pct(cum)}"
        )
    out.append("")

    modal_triple, modal_p = sorted_triples[0]
    out.append(f"  R142 joint modal (independence): {modal_triple}")
    out.append(f"  P(joint modal triple) = {fmt_pct(modal_p)}")
    out.append("")

    # Compare to R136 joint modal (which was H_NEO/TYR_GEN/HITTITE @ 23.80%)
    out.append("  Comparison to R136 (pre-L1/L2 update):")
    out.append("    R136 joint modal: (H_NEO, H_TYR_GENETIC, H_HITTITE) @ 23.80%")
    out.append(f"    R142 joint modal: {modal_triple} @ {fmt_pct(modal_p)}")
    if modal_triple == ("H_NEO", "H_TYR_GENETIC", "H_HITTITE"):
        out.append("    -> JOINT MODAL TRIPLE UNCHANGED.")
    else:
        out.append("    -> JOINT MODAL TRIPLE CHANGED.")
    out.append("")

    # -----------------------------------------------------------------------
    # Cumulative log-BF per stratum modal
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("F. CUMULATIVE LOG10-BF FOR EACH PER-STRATUM MODAL HYPOTHESIS")
    out.append(sep)
    out.append("")

    out.append("  L1 modal H_TYR_GENETIC cumulative log10-BF:")
    out.append("    log10-odds = log10(p/(1-p))")
    out.append("    state                              P          log10-odds   d vs prev")
    out.append("    " + "-" * 75)
    prev_lo = None
    for step, post in l1_r142_trace:
        p = post["H_TYR_GENETIC"]
        lo = log10_odds(p)
        d = "" if prev_lo is None else f"{lo - prev_lo:+.4f}"
        out.append(
            f"    {step:<36}{fmt_pct(p)}   {lo:+8.4f}   {d:>10}"
        )
        prev_lo = lo
    out.append("")

    out.append("  L2 modal H_HITTITE cumulative log10-BF:")
    out.append("    state                              P          log10-odds   d vs prev")
    out.append("    " + "-" * 75)
    prev_lo = None
    for step, post in l2_r142_trace:
        p = post["H_HITTITE"]
        lo = log10_odds(p)
        d = "" if prev_lo is None else f"{lo - prev_lo:+.4f}"
        out.append(
            f"    {step:<36}{fmt_pct(p)}   {lo:+8.4f}   {d:>10}"
        )
        prev_lo = lo
    out.append("")

    out.append("  L2 H_HATTIC cumulative log10-BF (alternative-modal tracker):")
    out.append("    state                              P          log10-odds   d vs prev")
    out.append("    " + "-" * 75)
    prev_lo = None
    for step, post in l2_r142_trace:
        p = post["H_HATTIC"]
        lo = log10_odds(p)
        d = "" if prev_lo is None else f"{lo - prev_lo:+.4f}"
        out.append(
            f"    {step:<36}{fmt_pct(p)}   {lo:+8.4f}   {d:>10}"
        )
        prev_lo = lo
    out.append("")

    # -----------------------------------------------------------------------
    # Honest verdict
    # -----------------------------------------------------------------------
    out.append(sep)
    out.append("G. HONEST VERDICT")
    out.append(sep)
    out.append("")

    p_tg_r142 = p_l1_r142["H_TYR_GENETIC"]
    p_tg_r107 = p_l1_r107["H_TYR_GENETIC"]
    p_ta_r142 = p_l1_r142["H_TYR_AREAL"]
    p_ta_r107 = p_l1_r107["H_TYR_AREAL"]

    out.append("  L1 update summary:")
    out.append(f"    H_TYR_GENETIC  R107: {fmt_pct(p_tg_r107)} -> R142: {fmt_pct(p_tg_r142)}  "
               f"({(p_tg_r142 / p_tg_r107) if p_tg_r107 > 0 else 0:.3f}x)")
    out.append(f"    H_TYR_AREAL    R107: {fmt_pct(p_ta_r107)} -> R142: {fmt_pct(p_ta_r142)}  "
               f"({(p_ta_r142 / p_ta_r107) if p_ta_r107 > 0 else 0:.3f}x)")
    out.append(f"    H_OTHER        R107: {fmt_pct(p_l1_r107['H_OTHER'])} -> R142: {fmt_pct(p_l1_r142['H_OTHER'])}")
    out.append("")

    if l1_modal_r142 == "H_TYR_GENETIC":
        out.append("  L1 MODAL: H_TYR_GENETIC SURVIVES.")
        out.append(
            f"    R107 modal H_TYR_GENETIC (60.55%) shifts to "
            f"{fmt_pct(p_tg_r142)} under R142.  The R127 native-script "
            f"ranking (Etruscan 5/6) imposes a real cost on TYR_GENETIC, "
            f"but the R44/R59 3 STRICT cognates + R59 BF + R88 13% PN "
            f"signal still cumulatively dominate."
        )
    else:
        out.append(
            f"  L1 MODAL FLIPPED.  R107 modal H_TYR_GENETIC no longer "
            f"holds; R142 modal is {l1_modal_r142} ({fmt_pct(p_l1_r142[l1_modal_r142])})."
        )
    out.append("")

    p_hit_r142 = p_l2_r142["H_HITTITE"]
    p_hat_r142 = p_l2_r142["H_HATTIC"]
    p_hit_r107 = p_l2_r107["H_HITTITE"]
    p_hat_r107 = p_l2_r107["H_HATTIC"]

    out.append("  L2 update summary:")
    out.append(f"    H_HITTITE   R107: {fmt_pct(p_hit_r107)} -> R142: {fmt_pct(p_hit_r142)}  "
               f"({(p_hit_r142 / p_hit_r107) if p_hit_r107 > 0 else 0:.3f}x)")
    out.append(f"    H_HATTIC    R107: {fmt_pct(p_hat_r107)} -> R142: {fmt_pct(p_hat_r142)}  "
               f"({(p_hat_r142 / p_hat_r107) if p_hat_r107 > 0 else 0:.3f}x)")
    out.append(f"    H_LUWIAN    R107: {fmt_pct(p_l2_r107['H_LUWIAN'])} -> R142: {fmt_pct(p_l2_r142['H_LUWIAN'])}")
    out.append(f"    H_HURRIAN   R107: {fmt_pct(p_l2_r107['H_HURRIAN'])} -> R142: {fmt_pct(p_l2_r142['H_HURRIAN'])}")
    out.append(f"    H_OTHER     R107: {fmt_pct(p_l2_r107['H_OTHER'])} -> R142: {fmt_pct(p_l2_r142['H_OTHER'])}")
    out.append("")

    if l2_modal_r142 == "H_HITTITE":
        out.append("  L2 MODAL: H_HITTITE SURVIVES.")
        out.append(
            f"    R107 modal H_HITTITE (51.83%) shifts to {fmt_pct(p_hit_r142)} "
            f"under R142.  R127/R131/R135 add Hattic-favouring evidence, "
            f"narrowing the Hittite/Hattic gap, but HITTITE retains a "
            f"plurality lead because the R56 per-word winning-family "
            f"signal (Hi 18.7% vs Ha 0% in HEAVY) is L2-direct evidence "
            f"that the new Hattic-favouring pieces cannot fully offset."
        )
    elif l2_modal_r142 == "H_HATTIC":
        out.append(
            f"  L2 MODAL FLIPPED to H_HATTIC ({fmt_pct(p_hat_r142)}).  "
            f"R127 native-script closeness + R131 Hattic STRICT cognates "
            f"+ R135 A-TA-NA triangulation cumulatively overtake R107's "
            f"H_HITTITE plurality."
        )
    else:
        out.append(
            f"  L2 MODAL FLIPPED.  R107 modal H_HITTITE no longer holds; "
            f"R142 modal is {l2_modal_r142} ({fmt_pct(p_l2_r142[l2_modal_r142])})."
        )
    out.append("")

    out.append("  Joint modal triple summary:")
    out.append(f"    R107 (orig):  (H_NEO, H_TYR_GENETIC, H_HITTITE) @ 18.20%")
    out.append(f"    R136 (CORE updated):  (H_NEO, H_TYR_GENETIC, H_HITTITE) @ 23.80%")
    out.append(f"    R142 (L1+L2 updated): {modal_triple} @ {fmt_pct(modal_p)}")
    if modal_triple == ("H_NEO", "H_TYR_GENETIC", "H_HITTITE"):
        out.append("    -> Joint modal triple SURVIVES.")
    else:
        out.append("    -> Joint modal triple CHANGED.")
    out.append("")

    # Top alternative triples
    out.append("  Top alternative triples (R142):")
    for rank, (triple, p) in enumerate(sorted_triples[1:6], start=2):
        hc, hl1, hl2 = triple
        out.append(f"    #{rank}  ({hc}, {hl1}, {hl2}) @ {fmt_pct(p)}")
    out.append("")

    out.append(sep)
    out.append("H. HEADLINE")
    out.append(sep)
    out.append("")

    headline_parts = []
    if l1_modal_r142 == "H_TYR_GENETIC":
        headline_parts.append(
            f"L1 modal H_TYR_GENETIC SURVIVES at {fmt_pct(p_tg_r142)} "
            f"(was 60.55%; R127 Etruscan-5/6 ranking imposes a modest cost "
            f"but R44/R59 cognate evidence still dominates)"
        )
    else:
        headline_parts.append(
            f"L1 modal FLIPS to {l1_modal_r142} at "
            f"{fmt_pct(p_l1_r142[l1_modal_r142])}"
        )

    if l2_modal_r142 == "H_HITTITE":
        headline_parts.append(
            f"L2 modal H_HITTITE SURVIVES at {fmt_pct(p_hit_r142)} "
            f"(was 51.83%; R127/R131/R135 boost H_HATTIC to {fmt_pct(p_hat_r142)} "
            f"but cannot overtake Hittite)"
        )
    else:
        headline_parts.append(
            f"L2 modal FLIPS to {l2_modal_r142} at "
            f"{fmt_pct(p_l2_r142[l2_modal_r142])} (was H_HITTITE 51.83%)"
        )

    if modal_triple == ("H_NEO", "H_TYR_GENETIC", "H_HITTITE"):
        headline_parts.append(
            f"joint modal triple (H_NEO, H_TYR_GENETIC, H_HITTITE) "
            f"SURVIVES at {fmt_pct(modal_p)}"
        )
    else:
        headline_parts.append(
            f"joint modal triple CHANGES to {modal_triple} at {fmt_pct(modal_p)}"
        )

    out.append("  HEADLINE: " + "; ".join(headline_parts) + ".")
    out.append("")

    out.append(sep)
    out.append("I. CAVEATS")
    out.append(sep)
    out.append("")
    out.append(
        "  * R109 is honestly CORE-routed (Pre-Greek vs Pre-Greek\n"
        "    catalogue cross-source), not L1-routed.  Adding it as\n"
        "    L1 evidence would be spurious.  The task spec listed it\n"
        "    as 'L1 TYR_GENETIC up'; we honour the spec's HONESTY\n"
        "    directive by EXCLUDING it from L1.\n"
        "  * R127 is primarily CORE-stratum measurement (LA-CORE vs\n"
        "    other languages' native-script lexicons).  Its L1/L2\n"
        "    implications are INDIRECT but real: Etruscan ranking 5/6\n"
        "    is a fact about CORE comparisons; if Etruscan can't get\n"
        "    closer to LA in native-script form, the strongest form of\n"
        "    L1 TYR_GENETIC (where Etruscan IS the substrate) is harder\n"
        "    to defend.  Likewise Hattic ranking 1st boosts H_HATTIC.\n"
        "  * R131 is the most directly L2-relevant piece: 2 HEAVY-\n"
        "    stratum STRICT hits (KA-PA, A-TA-NA -> Hattic).  But\n"
        "    sample is small (183 Hattic items vs 620 CLEAN-CORE; only\n"
        "    3 CLEAN-stratum + 2 HEAVY-stratum STRICT hits, no BH-FDR\n"
        "    survivors).  Likelihoods are calibrated modestly.\n"
        "  * R135 A-TA-NA tie-in partially double-counts R131 KA-PA +\n"
        "    A-TA-NA HEAVY-Hattic.  We apply mild likelihoods (close\n"
        "    to 0.5 average) to avoid over-counting.\n"
        "  * Likelihoods are DECISION-CALIBRATED, not derived from a\n"
        "    formal sampling model.  Sensitivity to +-0.10 shifts in\n"
        "    likelihoods would change posterior modal probabilities\n"
        "    by 5-10 pp.\n"
        "  * The conditional-independence assumption between CORE,\n"
        "    L1, L2 is the same as R106's design.  Coupled-mode\n"
        "    re-runs are not performed here (R136 showed those\n"
        "    weights have small effect <2 pp).\n"
    )

    out.append(sep)
    out.append("END OF ROUND 142  --  L1 / L2 POSTERIOR RE-DERIVATION")
    out.append(sep)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print(f"Wrote {OUT}")
    print(f"L1 modal (R142): {l1_modal_r142} @ {fmt_pct(p_l1_r142[l1_modal_r142])}")
    print(f"L2 modal (R142): {l2_modal_r142} @ {fmt_pct(p_l2_r142[l2_modal_r142])}")
    print(f"Joint modal: {modal_triple} @ {fmt_pct(modal_p)}")


if __name__ == "__main__":
    main()
