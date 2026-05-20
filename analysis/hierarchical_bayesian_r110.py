"""
ROUND 110  HIERARCHICAL BAYESIAN SYNTHESIS (R107 + R109 evidence fold-in)
==============================================================================

Motivation
----------
R107 (hierarchical_bayesian_r106.py) implemented the M5 needle-mover:
a 3-stratum hierarchical Bayesian model.  The CORE marginal came
in at:
    H_NEO       58.01%
    H_ANATOLIAN 23.12%
    H_ISOLATE   13.14%
    H_PREGREEK   2.97%
    H_OTHER      2.76%
with joint modal (H_NEO, H_TYR_GENETIC, H_HITTITE) at 18.20%.

R109 (non_b14_pregreek_r108.py) delivered the M6 needle-mover by
testing INDEPENDENT corroboration of the R103 B14-only Pre-Greek
signal against 5 non-B14 scholarly sources (As65, Br85, DELG, F72,
Kh09).  Results:

  R103 (B14)   STRICT: 16 / 223044 pairs ; BH-FDR survivors = 0
  R109 (nB14)  STRICT: 17 / 132444 pairs ; BH-FDR survivors = 0
  UNION        STRICT: 33 / 355488 pairs ; BH-FDR survivors = 0

  Enrichment (per-million-pairs) over Latin/Sumerian/Basque controls:
    R103  B14 STRICT enrichment : 5.97x  (baseline)
    R109 nB14 STRICT enrichment : 10.68x (HIGHER than baseline)
    R109 nB14 STRICT vs Latin   : BF = 2.44
    R109 nB14 STRICT vs Sumerian: BF = 5.68
    R109 nB14 STRICT vs Basque  : BF = 7.33

  Cross-source corroboration  : 9 LA words have STRICT hits in BOTH
                                B14 (R103) and at least one non-B14
                                source (R109).  These are:
                                KU-NI-SU, KU-PA-RI, KU-PA3-RI-JA,
                                PA-I-TO, SA-RA, SA-RA2, SA-SA-ME,
                                SI-KI-RA, TE-RI.

  Multi-source corroboration  : 3 LA words have STRICT hits in
                                >=2 non-B14 sources alone:
                                KU-PA (F72+Kh09), PA-I-TO (As65+Br85),
                                SU-KI-RI-TA (As65+Br85).

  BH-FDR null at every level, INCLUDING the union (33/355488 STILL
  does not cross BH-FDR alpha=0.05).

This is the M6 deliverable: NON-NULL independent corroboration,
sub-FDR.  The Pre-Greek-area signal in LA-CORE is no longer single-
source.  It is now 6-source corroborated (B14 + 5 non-B14) but
remains BH-FDR null.

Routing of R109 as new CORE-stratum evidence
--------------------------------------------
R109 is a CORE-stratum-routed piece (it tests LA-CLEAN-CORE x
Pre-Greek-wordlist phonosemantic match, exactly the question
E_CORE_4 asks but with a new set of source databases).  We add it
as a NEW CORE-stratum evidence piece named E_CORE_8.

Likelihoods (per task spec):
  L_PREGREEK = 1.0    direct strongest evidence for this hypothesis
  L_NEO      = 0.75   Anatolian-Aegean Neolithic predicts Pre-Greek-
                       area substrate (large OVERLAP with the
                       observed signal)
  L_ANATOLIAN= 0.55   Anatolian substrate would PARTLY predict
                       Pre-Greek-area phonotactic markers
  L_ISOLATE  = 0.30   isolate would NOT specifically predict
                       Pre-Greek phonotactic markers
  L_OTHER    = 0.50   neutral

Note on calibration: L_PREGREEK = 1.0 is the routing convention
('this hypothesis directly predicts this evidence'), NOT a claim
that R109 is BH-FDR significant for Pre-Greek.  The evidence is
sub-FDR.  The strong cross-source corroboration nonetheless
provides POSITIVE Bayes-factor support for H_PREGREEK relative
to H_ISOLATE (where the predicted likelihood is materially lower).

Algorithm
---------
1. Reproduce R107's hierarchical posterior.  Same priors, same 13
   evidence pieces (7 CORE + 3 L1 + 3 L2).
2. Add E_CORE_8 (R109 cross-source corroboration).
3. Re-run the CORE incremental update.  L1 and L2 are unaffected.
4. Recompute joint posterior (independence and coupled modes).
5. Compare CORE marginals R110-vs-R107.
6. Compare joint modal R110-vs-R107.
7. Diagnostic: does the R109 evidence push H_PREGREEK above H_OTHER
   in CORE?  Above H_ISOLATE?  Above H_ANATOLIAN?
8. Does H_NEO posterior drop materially?  (R109 is specifically
   Pre-Greek-area, which is a subset of the H_NEO area but the
   discriminating likelihood ratio L_PREGREEK/L_NEO = 1.0/0.75
   should push some mass FROM H_NEO TO H_PREGREEK.)
9. Honest verdict.

Stdlib only.  Output to hierarchical_bayesian_r110_results.txt
(UTF-8).
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


OUT = "E:/OneDrive/Coding/LinA/analysis/hierarchical_bayesian_r110_results.txt"


# ===========================================================================
# 1. PER-STRATUM HYPOTHESIS SPACES AND PRIORS  (same as R107)
# ===========================================================================

H_CORE: Dict[str, Dict[str, object]] = {
    "H_NEO":       {"label": "Anatolian-Aegean Neolithic substrate",       "prior": 0.20},
    "H_PREGREEK":  {"label": "Pre-Greek substrate (Beekes-style)",         "prior": 0.13},
    "H_ANATOLIAN": {"label": "Anatolian-area (non-specific) substrate",    "prior": 0.27},
    "H_ISOLATE":   {"label": "Genuine isolate",                            "prior": 0.25},
    "H_OTHER":     {"label": "Residual / unspecified",                     "prior": 0.15},
}

H_L1: Dict[str, Dict[str, object]] = {
    "H_TYR_GENETIC": {"label": "Tyrsenian genetic (common parent w/ Etr-Lem-Raet)", "prior": 0.30},
    "H_TYR_AREAL":   {"label": "Tyrsenian areal (Sprachbund, no genealogy)",        "prior": 0.50},
    "H_OTHER":       {"label": "Other/no-Tyrsenian-affiliation",                    "prior": 0.20},
}

H_L2: Dict[str, Dict[str, object]] = {
    "H_HATTIC":   {"label": "Hattic (non-IE Anatolian)",            "prior": 0.20},
    "H_HITTITE":  {"label": "Hittite (Anatolian IE)",               "prior": 0.20},
    "H_LUWIAN":   {"label": "Luwian (Anatolian IE)",                "prior": 0.20},
    "H_HURRIAN":  {"label": "Hurrian (Caucasian-area)",             "prior": 0.20},
    "H_OTHER":    {"label": "Other / no-Anatolian-L2-affiliation",  "prior": 0.20},
}


def _check_prior(d: Dict[str, Dict[str, object]], name: str) -> None:
    s = sum(float(v["prior"]) for v in d.values())
    if abs(s - 1.0) > 1e-9:
        raise AssertionError(f"{name} priors do not sum to 1.0: {s}")


_check_prior(H_CORE, "H_CORE")
_check_prior(H_L1, "H_L1")
_check_prior(H_L2, "H_L2")


# ===========================================================================
# 2. PER-EVIDENCE LIKELIHOODS  (R107 unchanged + R110 new piece E_CORE_8)
# ===========================================================================

@dataclass
class StratumEvidence:
    stratum: str
    name: str
    description: str
    likelihoods: Dict[str, float]
    rigor: str = "medium"
    notes: str = ""


# --- CORE evidence (R107 pieces, unchanged) -------------------------------

E_CORE_1 = StratumEvidence(
    stratum="CORE", name="R55_CLEAN_closest_family",
    description=(
        "CLEAN-CORE composite-distance ranking: PreGreek 0.346, "
        "Hurrian 0.364, Etruscan 0.493 (top 3).  PG margin 0.018 "
        "above Hurrian.  Weak PG/Anatolian-Neolithic tilt."
    ),
    likelihoods={"H_NEO": 0.75, "H_PREGREEK": 1.00, "H_ANATOLIAN": 0.80,
                 "H_ISOLATE": 0.50, "H_OTHER": 0.50},
    rigor="medium",
)

E_CORE_2 = StratumEvidence(
    stratum="CORE", name="R55_CLEAN_vs_HEAVY_separation",
    description=(
        "CLEAN vs HEAVY phonotactic profiles SIGNIFICANTLY "
        "different (chi2 p~6.8e-7, KS p~3.5e-5, bigram perm "
        "p=0.0002).  Justifies the stratum partition itself."
    ),
    likelihoods={"H_NEO": 0.85, "H_PREGREEK": 0.85, "H_ANATOLIAN": 0.75,
                 "H_ISOLATE": 0.85, "H_OTHER": 0.50},
    rigor="high",
)

E_CORE_3 = StratumEvidence(
    stratum="CORE", name="R57a_Beekes_markers_absent_in_CLEAN",
    description=(
        "Beekes 12 word-internal markers ABSENT in CLEAN-CORE "
        "(R57a).  0/620; BH-FDR survivors=0.  STRONG against "
        "word-internal Pre-Greek phonotactics."
    ),
    likelihoods={"H_NEO": 0.85, "H_PREGREEK": 0.10, "H_ANATOLIAN": 0.85,
                 "H_ISOLATE": 0.85, "H_OTHER": 0.70},
    rigor="high",
)

E_CORE_4 = StratumEvidence(
    stratum="CORE", name="R57b_R102_lexical_Pre-Greek_search_CLEAN",
    description=(
        "Pre-Greek lexical search in CLEAN-CORE (R57b/R102): "
        "16 raw STRICT survivors, 0 Bonferroni, 0 BH-FDR.  "
        "Enrichment 5.97x; BF vs Latin 1.37, BF vs Basque 4.10."
    ),
    likelihoods={"H_NEO": 0.75, "H_PREGREEK": 0.30, "H_ANATOLIAN": 0.75,
                 "H_ISOLATE": 0.80, "H_OTHER": 0.60},
    rigor="high",
)

E_CORE_5 = StratumEvidence(
    stratum="CORE", name="R61_TOPONYM_Pre-Greek_suffix_preservation",
    description=(
        "TOPONYM-LAYER Pre-Greek suffix: 35/52 (67.3%) any-PG-"
        "typed vs 33.76% random; BF(any-PG)=1.88e+05.  "
        "Substratum-loss principle.  Evidence FOR PG-area "
        "core-substrate."
    ),
    likelihoods={"H_NEO": 0.75, "H_PREGREEK": 1.00, "H_ANATOLIAN": 0.40,
                 "H_ISOLATE": 0.50, "H_OTHER": 0.50},
    rigor="high",
)

E_CORE_6 = StratumEvidence(
    stratum="CORE", name="R88_PN_onomastic_LA-CORE_majority",
    description=(
        "Top-100 admin PNs, weighted by attestations: LA-CORE "
        "55.5% + LA-CORE? 14.1% = 69.6% LA-CORE-typed.  "
        "Tyrsenian-L1 13.2%; Anatolian-L2 9.2%; Hurrian 6.2%."
    ),
    likelihoods={"H_NEO": 0.85, "H_PREGREEK": 0.80, "H_ANATOLIAN": 0.50,
                 "H_ISOLATE": 0.65, "H_OTHER": 0.50},
    rigor="medium",
)

E_CORE_7 = StratumEvidence(
    stratum="CORE", name="R71_substratum_loss_profile",
    description=(
        "R71 substratum-loss profile matches Iberian/Britain/USA "
        "pattern: toponyms preserved, appellatives lost over "
        "1000 years post-Mycenaean takeover."
    ),
    likelihoods={"H_NEO": 0.80, "H_PREGREEK": 0.80, "H_ANATOLIAN": 0.80,
                 "H_ISOLATE": 0.40, "H_OTHER": 0.50},
    rigor="medium",
)


# --- NEW R110 evidence piece: E_CORE_8 (R109 cross-source corroboration) ---
# Routing convention:
#   L_PREGREEK = 1.0  (this hypothesis directly predicts this signal)
#   L_NEO      = 0.75 (overlapping Anatolian-Aegean Neolithic area)
#   L_ANATOLIAN= 0.55 (partial overlap)
#   L_ISOLATE  = 0.30 (isolate would not predict Pre-Greek phonotactic markers)
#   L_OTHER    = 0.50
#
# The headline is MODERATE not strong because BH-FDR remains null.
# These likelihoods are calibrated to that fact: the gap between
# L_PREGREEK (1.00) and L_ISOLATE (0.30) is the discriminating
# ratio (~3.3x odds advantage for H_PREGREEK over H_ISOLATE per the
# Pre-Greek-area-specific signal).

E_CORE_8 = StratumEvidence(
    stratum="CORE",
    name="R109_non-B14_cross-source_corroboration",
    description=(
        "R109 NON-B14 STRICT test on 5 independent Pre-Greek "
        "sources (As65, Br85, DELG, F72, Kh09).  17 STRICT "
        "survivors / 132444 pairs (10.68x enrichment vs control "
        "average; higher than R103 B14's 5.97x).  Bayes factor "
        "vs Latin = 2.44, vs Sumerian = 5.68, vs Basque = 7.33.  "
        "9 LA words have STRICT hits in BOTH B14 (R103) AND >=1 "
        "non-B14 source (cross-source corroboration).  3 LA "
        "words have STRICT hits in >=2 non-B14 sources alone "
        "(multi-source corroboration).  BH-FDR still 0 (the "
        "signal does not individually cross FDR -- positive "
        "evidence is sub-FDR cross-corroborated).  Source: "
        "non_b14_pregreek_r108_results.txt."
    ),
    likelihoods={
        "H_PREGREEK":  1.00,   # routing convention: directly predicts signal
        "H_NEO":       0.75,   # overlap with Anatolian-Aegean Neolithic area
        "H_ANATOLIAN": 0.55,   # partial overlap
        "H_ISOLATE":   0.30,   # would not predict Pre-Greek phonotactics
        "H_OTHER":     0.50,   # neutral
    },
    rigor="medium",
    notes=(
        "MODERATE rigor because BH-FDR is null.  The likelihood "
        "values are routing-calibrated, not absolute -- they "
        "encode 'what each hypothesis predicts for the Pre-Greek-"
        "area-typed cross-source corroboration signal', not 'how "
        "significant this signal is'.  The discriminating BF for "
        "H_PREGREEK vs H_ISOLATE is 1.00/0.30 = 3.3x odds advantage."
    ),
)


# --- L1 evidence (unchanged from R107) ------------------------------------

E_L1_1 = StratumEvidence(
    stratum="L1", name="R44_R59_STRICT_cognates_3of3_TYR-only",
    description=(
        "R44 + R59 STRICT-survivable cognates: SI-KA ~ Etr zica "
        "'write', MA-RU ~ Etr maru 'priest', A-TA-RE ~ Etr athre "
        "'building'.  3/3 are TYR-ONLY."
    ),
    likelihoods={"H_TYR_GENETIC": 0.95, "H_TYR_AREAL": 0.60, "H_OTHER": 0.15},
    rigor="high",
)

E_L1_2 = StratumEvidence(
    stratum="L1", name="R59_BF_Tyrsenian_specific_vs_areal",
    description=(
        "R59 log10 BF(H_T / H_A) = +1.357.  10x odds advantage "
        "for Tyrsenian-specific over Anatolian-areal."
    ),
    likelihoods={"H_TYR_GENETIC": 0.90, "H_TYR_AREAL": 0.55, "H_OTHER": 0.30},
    rigor="high",
)

E_L1_3 = StratumEvidence(
    stratum="L1", name="R88_PN_onomastic_Tyrsenian-L1_13pct",
    description=(
        "R88 top-100 PN analysis: Tyrsenian-L1 attests at 13% of "
        "tokens (6%+6% PN tags)."
    ),
    likelihoods={"H_TYR_GENETIC": 0.85, "H_TYR_AREAL": 0.85, "H_OTHER": 0.20},
    rigor="medium",
)


# --- L2 evidence (unchanged from R107) ------------------------------------

E_L2_1 = StratumEvidence(
    stratum="L2", name="R56_HEAVY_per_word_winning_family",
    description=(
        "R56 per-LA-word winning family within HEAVY (n=134): "
        "Hu=22.4%, Hi=18.7%, L=3.0%, Ha=0.0%, None=56.0%."
    ),
    likelihoods={"H_HURRIAN": 0.80, "H_HITTITE": 0.75, "H_LUWIAN": 0.30,
                 "H_HATTIC": 0.20, "H_OTHER": 0.40},
    rigor="medium",
)

E_L2_2 = StratumEvidence(
    stratum="L2", name="R57c_HEAVY_vs_CLEAN_log10_BF_enrichment",
    description=(
        "R57c log10 BF for HEAVY-vs-CLEAN enrichment: Hattic "
        "+0.899, Hittite +0.579, Luwian +0.563, Hurrian -0.103."
    ),
    likelihoods={"H_HATTIC": 0.90, "H_HITTITE": 0.80, "H_LUWIAN": 0.75,
                 "H_HURRIAN": 0.30, "H_OTHER": 0.35},
    rigor="high",
)

E_L2_3 = StratumEvidence(
    stratum="L2", name="R88_PN_onomastic_Anatolian-L2_vs_Hurrian",
    description=(
        "R88 PN top-100: Anatolian-L2 9.2% vs Hurrian 6.2%."
    ),
    likelihoods={"H_HATTIC": 0.60, "H_HITTITE": 0.75, "H_LUWIAN": 0.65,
                 "H_HURRIAN": 0.45, "H_OTHER": 0.40},
    rigor="medium",
)


# ===========================================================================
# 3. BAYESIAN MACHINERY
# ===========================================================================

def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s <= 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def get_prior(space: Dict[str, Dict[str, object]]) -> Dict[str, float]:
    return {k: float(v["prior"]) for k, v in space.items()}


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


def marginal_from_joint(
    joint: Dict[Tuple[str, str, str], float], axis: int,
) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for triple, p in joint.items():
        h = triple[axis]
        out[h] = out.get(h, 0.0) + p
    return out


# Coupled-mode weights (identical to R107)
COUPLING_WEIGHTS: Dict[Tuple[str, str, str], float] = {}


def _bump(w: float, hc: str, hl1: str, hl2: str) -> None:
    COUPLING_WEIGHTS[(hc, hl1, hl2)] = w


for hc in H_CORE:
    for hl1 in H_L1:
        for hl2 in H_L2:
            _bump(1.0, hc, hl1, hl2)

for hl1 in H_L1:
    for hl2 in ("H_HATTIC", "H_HITTITE"):
        _bump(1.20, "H_NEO", hl1, hl2)
for hl2 in H_L2:
    _bump(1.15, "H_NEO", "H_TYR_GENETIC", hl2)
for hl1 in ("H_TYR_GENETIC", "H_TYR_AREAL"):
    for hl2 in H_L2:
        _bump(0.85, "H_PREGREEK", hl1, hl2)
for hl1 in ("H_TYR_GENETIC", "H_TYR_AREAL"):
    for hl2 in ("H_HATTIC", "H_HITTITE", "H_LUWIAN", "H_HURRIAN"):
        _bump(0.90, "H_ISOLATE", hl1, hl2)
for hl1 in H_L1:
    for hl2 in ("H_HATTIC", "H_HITTITE", "H_LUWIAN", "H_HURRIAN"):
        _bump(1.10, "H_ANATOLIAN", hl1, hl2)


def coupled_joint(
    p_core: Dict[str, float],
    p_l1: Dict[str, float],
    p_l2: Dict[str, float],
) -> Dict[Tuple[str, str, str], float]:
    joint: Dict[Tuple[str, str, str], float] = {}
    for hc, vc in p_core.items():
        for hl1, vl1 in p_l1.items():
            for hl2, vl2 in p_l2.items():
                w = COUPLING_WEIGHTS.get((hc, hl1, hl2), 1.0)
                joint[(hc, hl1, hl2)] = vc * vl1 * vl2 * w
    s = sum(joint.values())
    if s > 0:
        for k in joint:
            joint[k] /= s
    return joint


# ===========================================================================
# 4. R107 REFERENCE NUMBERS (pinned, from hierarchical_bayesian_r106_results.txt)
# ===========================================================================

R107_CORE_POST: Dict[str, float] = {
    "H_NEO":       0.5801,
    "H_PREGREEK":  0.0297,
    "H_ANATOLIAN": 0.2312,
    "H_ISOLATE":   0.1314,
    "H_OTHER":     0.0276,
}
R107_L1_POST: Dict[str, float] = {
    "H_TYR_GENETIC": 0.6055,
    "H_TYR_AREAL":   0.3895,
    "H_OTHER":       0.0050,
}
R107_L2_POST: Dict[str, float] = {
    "H_HATTIC":  0.1244,
    "H_HITTITE": 0.5183,
    "H_LUWIAN":  0.1684,
    "H_HURRIAN": 0.1244,
    "H_OTHER":   0.0645,
}
R107_JOINT_MODAL_INDEP = ("H_NEO", "H_TYR_GENETIC", "H_HITTITE")
R107_JOINT_MODAL_INDEP_P = 0.1820
R107_JOINT_MODAL_COUPL = ("H_NEO", "H_TYR_GENETIC", "H_HITTITE")
R107_JOINT_MODAL_COUPL_P = 0.1926


# ===========================================================================
# 5. FORMATTING
# ===========================================================================

def fmt_pct(x: float, w: int = 6) -> str:
    return f"{100.0 * x:>{w}.2f}%"


def fmt_pct_strip(x: float) -> str:
    return f"{100.0 * x:.2f}%"


def fmt_pp_delta(d: float, w: int = 8) -> str:
    sign = "+" if d >= 0 else "-"
    return f"{sign}{abs(100.0 * d):>{w}.2f} pp"


def entropy(p: Dict[str, float]) -> float:
    return -sum(v * math.log(v) for v in p.values() if v > 0)


# ===========================================================================
# 6. MAIN
# ===========================================================================

def main() -> None:
    out: List[str] = []
    sep = "=" * 80

    out.append(sep)
    out.append("ROUND 110  HIERARCHICAL BAYESIAN with R109 NEW EVIDENCE FOLDED IN")
    out.append("Re-run of R107 (M5) updated with R109 (M6) cross-source corroboration")
    out.append(sep)
    out.append("")
    out.append(
        "Motivation\n"
        "----------\n"
        "R107 built the 3-stratum hierarchical Bayesian model with\n"
        "13 evidence pieces (7 CORE + 3 L1 + 3 L2).  R109 (M6) added\n"
        "INDEPENDENT cross-source corroboration of the Pre-Greek-area\n"
        "signal in LA-CORE: 5 non-B14 scholarly sources tested\n"
        "(As65, Br85, DELG, F72, Kh09), 17 STRICT survivors, 10.68x\n"
        "enrichment over Latin/Sumerian/Basque controls (HIGHER than\n"
        "R103 B14's 5.97x).  9 LA words STRICT-match in BOTH B14 and\n"
        ">=1 non-B14 source; 3 LA words STRICT-match in >=2 non-B14\n"
        "sources alone.  BH-FDR survivors = 0 (still sub-FDR).\n"
        "\n"
        "R110 folds R109 in as a new CORE-stratum evidence piece\n"
        "(E_CORE_8) and re-runs the hierarchical update.  L1 and L2\n"
        "strata are NOT affected (R109 is a CORE-only test).\n"
    )
    out.append("")

    # =======================================================================
    # A. R107 baseline (re-derived, must match pinned reference)
    # =======================================================================
    out.append(sep)
    out.append("A. R107 BASELINE  (re-derived; should match pinned reference)")
    out.append(sep)
    out.append("")

    core_evid_r107 = [E_CORE_1, E_CORE_2, E_CORE_3, E_CORE_4, E_CORE_5,
                     E_CORE_6, E_CORE_7]
    l1_evid = [E_L1_1, E_L1_2, E_L1_3]
    l2_evid = [E_L2_1, E_L2_2, E_L2_3]

    prior_core = get_prior(H_CORE)
    prior_l1   = get_prior(H_L1)
    prior_l2   = get_prior(H_L2)

    post_core_r107, trace_core_r107 = sequential_update(prior_core, core_evid_r107)
    post_l1, trace_l1 = sequential_update(prior_l1, l1_evid)
    post_l2, trace_l2 = sequential_update(prior_l2, l2_evid)

    out.append("  Reproduced R107 CORE marginal posterior (5 hypotheses):")
    out.append(f"    {'hypothesis':<14s}  {'R110-derived':>14s}  {'R107-pinned':>14s}  {'agree?':>8s}")
    out.append("    " + "-" * 60)
    max_diff = 0.0
    for h in H_CORE:
        derived = post_core_r107[h]
        pinned  = R107_CORE_POST[h]
        diff = abs(derived - pinned)
        max_diff = max(max_diff, diff)
        agree = "YES" if diff < 5e-4 else "NO"
        out.append(
            f"    {h:<14s}  {fmt_pct(derived, 13)}  {fmt_pct(pinned, 13)}  {agree:>8s}"
        )
    out.append("")
    out.append(f"  max |derived - pinned| = {max_diff:.4e}")
    if max_diff < 5e-4:
        out.append("  R107 baseline reproduction: CONSISTENT.")
    else:
        out.append("  WARNING: R107 baseline reproduction DRIFT > 5e-4.")
    out.append("")

    # =======================================================================
    # B. R110 evidence: E_CORE_8 (R109)
    # =======================================================================
    out.append(sep)
    out.append("B. R110 NEW EVIDENCE PIECE  E_CORE_8 (R109 cross-source corroboration)")
    out.append(sep)
    out.append("")
    out.append(f"    [{E_CORE_8.rigor}] {E_CORE_8.name}")
    out.append("      Description:")
    for line in E_CORE_8.description.split(". "):
        out.append(f"        {line.strip()}")
    out.append("")
    out.append("      Likelihoods (routing-calibrated):")
    for h, ll in E_CORE_8.likelihoods.items():
        out.append(f"        {h:<14s} = {ll:.2f}")
    out.append("")
    out.append("      Notes:")
    for line in E_CORE_8.notes.split(". "):
        out.append(f"        {line.strip()}")
    out.append("")
    out.append("      Discriminating BF for H_PREGREEK over each other CORE hypothesis:")
    L_pg = E_CORE_8.likelihoods["H_PREGREEK"]
    for h, ll in E_CORE_8.likelihoods.items():
        if h == "H_PREGREEK":
            continue
        bf = L_pg / ll if ll > 0 else float("inf")
        out.append(f"        H_PREGREEK vs {h:<12s}: BF = {bf:.2f}")
    out.append("")

    # =======================================================================
    # C. R110 CORE-stratum update  (R107 base + E_CORE_8)
    # =======================================================================
    out.append(sep)
    out.append("C. R110 CORE-STRATUM UPDATE  (R107 + E_CORE_8)")
    out.append(sep)
    out.append("")

    core_evid_r110 = core_evid_r107 + [E_CORE_8]
    post_core_r110, trace_core_r110 = sequential_update(prior_core, core_evid_r110)

    out.append("  R110 CORE marginal posterior (5 hypotheses):")
    out.append(f"    {'hypothesis':<14s}  {'prior':>8s}  {'R107 post':>10s}  "
               f"{'R110 post':>10s}  {'delta':>10s}")
    out.append("    " + "-" * 60)
    for h in H_CORE:
        pr = prior_core[h]
        r107 = R107_CORE_POST[h]
        r110 = post_core_r110[h]
        delta = r110 - r107
        out.append(
            f"    {h:<14s}  {fmt_pct(pr, 7)}  "
            f"{fmt_pct(r107, 9)}  {fmt_pct(r110, 9)}  {fmt_pp_delta(delta, 6)}"
        )
    out.append("")

    modal_core_r107 = max(R107_CORE_POST.items(), key=lambda kv: kv[1])
    modal_core_r110 = max(post_core_r110.items(), key=lambda kv: kv[1])
    out.append(
        f"  R107 CORE modal: {modal_core_r107[0]:<12s}  "
        f"(P = {fmt_pct_strip(modal_core_r107[1])})"
    )
    out.append(
        f"  R110 CORE modal: {modal_core_r110[0]:<12s}  "
        f"(P = {fmt_pct_strip(modal_core_r110[1])})"
    )
    if modal_core_r107[0] == modal_core_r110[0]:
        out.append(
            "  -> CORE modal UNCHANGED.  R109 evidence rebalances mass "
            "within the\n     CORE stratum but does not unseat the leader."
        )
    else:
        out.append(
            f"  -> CORE modal CHANGED: {modal_core_r107[0]} -> {modal_core_r110[0]}.\n"
            f"     R109 evidence has substantively shifted the CORE-stratum leader."
        )
    out.append("")

    # ---- diagnostic ordering test -----------------------------------------
    out.append("  Diagnostic: R110 H_PREGREEK rank within CORE stratum:")
    ranking_r110 = sorted(post_core_r110.items(), key=lambda kv: -kv[1])
    for i, (h, p) in enumerate(ranking_r110, 1):
        marker = "  <-- H_PREGREEK" if h == "H_PREGREEK" else ""
        out.append(f"    {i}. {h:<14s}  {fmt_pct(p, 7)}{marker}")
    pg_rank_r110 = next(i for i, (h, _) in enumerate(ranking_r110, 1) if h == "H_PREGREEK")
    ranking_r107 = sorted(R107_CORE_POST.items(), key=lambda kv: -kv[1])
    pg_rank_r107 = next(i for i, (h, _) in enumerate(ranking_r107, 1) if h == "H_PREGREEK")
    out.append("")
    out.append(f"  R107 H_PREGREEK CORE rank: #{pg_rank_r107} of 5")
    out.append(f"  R110 H_PREGREEK CORE rank: #{pg_rank_r110} of 5")
    out.append("")

    # =======================================================================
    # D. R110 CORE incremental update trace
    # =======================================================================
    out.append(sep)
    out.append("D. R110 CORE INCREMENTAL UPDATE TRACE  (all 8 pieces)")
    out.append(sep)
    out.append("")
    out.append(
        f"    {'step':<50s}  "
        + "  ".join(f"{k:<12s}" for k in H_CORE)
    )
    out.append("    " + "-" * (50 + 2 + (14 * len(H_CORE))))
    for step_name, dist in trace_core_r110:
        out.append(
            f"    {step_name:<50s}  "
            + "  ".join(f"{fmt_pct(dist.get(k, 0.0), 11)}" for k in H_CORE)
        )
    out.append("")

    # =======================================================================
    # E. R110 joint posterior  (independence)
    # =======================================================================
    out.append(sep)
    out.append("E. R110 JOINT POSTERIOR  (independence mode)")
    out.append(sep)
    out.append("")

    indep_r110 = joint_posterior(post_core_r110, post_l1, post_l2)
    ranked_r110 = sorted(indep_r110.items(), key=lambda kv: -kv[1])

    out.append(f"  {'#':>3s}  {'H_CORE':<14s}  {'H_L1':<14s}  "
               f"{'H_L2':<14s}  {'P(triple)':>10s}  {'cum %':>8s}")
    out.append("  " + "-" * 68)
    cum = 0.0
    for i, (triple, p) in enumerate(ranked_r110[:20], 1):
        cum += p
        out.append(
            f"  {i:>3d}  {triple[0]:<14s}  {triple[1]:<14s}  "
            f"{triple[2]:<14s}  {fmt_pct(p, 9)}  {fmt_pct(cum, 7)}"
        )
    out.append("")
    joint_modal_r110_indep = ranked_r110[0]
    out.append(
        f"  R110 joint modal (independence): {joint_modal_r110_indep[0]}\n"
        f"  P = {fmt_pct_strip(joint_modal_r110_indep[1])}"
    )
    out.append("")
    out.append(
        f"  R107 joint modal (independence): {R107_JOINT_MODAL_INDEP}\n"
        f"  P = {fmt_pct_strip(R107_JOINT_MODAL_INDEP_P)}"
    )
    if joint_modal_r110_indep[0] == R107_JOINT_MODAL_INDEP:
        out.append(
            "  -> JOINT MODAL UNCHANGED in independence mode."
        )
    else:
        out.append(
            f"  -> JOINT MODAL CHANGED: {R107_JOINT_MODAL_INDEP} "
            f"-> {joint_modal_r110_indep[0]}"
        )
    out.append("")

    # =======================================================================
    # F. R110 joint posterior  (coupled R71 mode)
    # =======================================================================
    out.append(sep)
    out.append("F. R110 JOINT POSTERIOR  (coupled R71-substratum-loss mode)")
    out.append(sep)
    out.append("")

    coupl_r110 = coupled_joint(post_core_r110, post_l1, post_l2)
    coupl_ranked_r110 = sorted(coupl_r110.items(), key=lambda kv: -kv[1])

    out.append(f"  {'#':>3s}  {'H_CORE':<14s}  {'H_L1':<14s}  "
               f"{'H_L2':<14s}  {'P(triple)':>10s}  {'cum %':>8s}")
    out.append("  " + "-" * 68)
    cum2 = 0.0
    for i, (triple, p) in enumerate(coupl_ranked_r110[:20], 1):
        cum2 += p
        out.append(
            f"  {i:>3d}  {triple[0]:<14s}  {triple[1]:<14s}  "
            f"{triple[2]:<14s}  {fmt_pct(p, 9)}  {fmt_pct(cum2, 7)}"
        )
    out.append("")
    joint_modal_r110_coupl = coupl_ranked_r110[0]
    out.append(
        f"  R110 joint modal (coupled): {joint_modal_r110_coupl[0]}\n"
        f"  P = {fmt_pct_strip(joint_modal_r110_coupl[1])}"
    )
    out.append("")
    out.append(
        f"  R107 joint modal (coupled): {R107_JOINT_MODAL_COUPL}\n"
        f"  P = {fmt_pct_strip(R107_JOINT_MODAL_COUPL_P)}"
    )
    if joint_modal_r110_coupl[0] == R107_JOINT_MODAL_COUPL:
        out.append(
            "  -> JOINT MODAL UNCHANGED in coupled mode."
        )
    else:
        out.append(
            f"  -> JOINT MODAL CHANGED: {R107_JOINT_MODAL_COUPL} "
            f"-> {joint_modal_r110_coupl[0]}"
        )
    out.append("")

    coupl_marg_core = marginal_from_joint(coupl_r110, 0)
    coupl_marg_l1   = marginal_from_joint(coupl_r110, 1)
    coupl_marg_l2   = marginal_from_joint(coupl_r110, 2)

    out.append("  R110 coupled-mode CORE marginal shifts vs R107 coupled:")
    # We need R107 coupled marginals.  Re-derive them from R107 CORE+L1+L2.
    coupl_r107 = coupled_joint(R107_CORE_POST, R107_L1_POST, R107_L2_POST)
    r107_coupl_core = marginal_from_joint(coupl_r107, 0)
    out.append(f"    {'hypothesis':<14s}  {'R107 coupl':>11s}  {'R110 coupl':>11s}  {'delta':>10s}")
    out.append("    " + "-" * 55)
    for h in H_CORE:
        a = r107_coupl_core[h]
        b = coupl_marg_core[h]
        out.append(
            f"    {h:<14s}  {fmt_pct(a, 10)}  {fmt_pct(b, 10)}  {fmt_pp_delta(b - a, 6)}"
        )
    out.append("")

    # =======================================================================
    # G. The two key diagnostic questions
    # =======================================================================
    out.append(sep)
    out.append("G. DIAGNOSTIC QUESTIONS  (per task spec)")
    out.append(sep)
    out.append("")

    out.append(
        "  Q1: Does H_PREGREEK become 'competitive' at the CORE stratum?\n"
        "      (Compared to H_NEO which is R107's CORE leader at 58.01%.)"
    )
    pg_r107 = R107_CORE_POST["H_PREGREEK"]
    pg_r110 = post_core_r110["H_PREGREEK"]
    neo_r107 = R107_CORE_POST["H_NEO"]
    neo_r110 = post_core_r110["H_NEO"]
    out.append(f"    R107 H_PREGREEK : {fmt_pct_strip(pg_r107)}")
    out.append(f"    R110 H_PREGREEK : {fmt_pct_strip(pg_r110)}")
    out.append(
        f"    Multiplicative change: {pg_r110 / pg_r107:.2f}x "
        f"(absolute shift: {fmt_pp_delta(pg_r110 - pg_r107).strip()})"
    )
    out.append(f"    R110 H_NEO      : {fmt_pct_strip(neo_r110)}")
    out.append(f"    Ratio H_NEO / H_PREGREEK after R110: {neo_r110 / pg_r110:.2f}x")
    if pg_r110 >= 0.20:
        verdict_q1 = "YES, competitive (>=20%)"
    elif pg_r110 >= 0.10:
        verdict_q1 = "PARTIAL, more competitive but still minority (>=10%)"
    elif pg_r110 >= 1.5 * pg_r107:
        verdict_q1 = "MODESTLY ELEVATED (>=1.5x of R107) but still small in absolute terms"
    else:
        verdict_q1 = "NOT competitive (still <10% and below 1.5x of R107)"
    out.append(f"    Verdict: {verdict_q1}")
    out.append("")

    out.append(
        "  Q2: Does H_NEO posterior drop materially?\n"
        "      (Because R109 evidence is more Pre-Greek-area-specific than\n"
        "       Anatolian-Neolithic in general -- some H_NEO mass should\n"
        "       transfer to H_PREGREEK.)"
    )
    out.append(f"    R107 H_NEO : {fmt_pct_strip(neo_r107)}")
    out.append(f"    R110 H_NEO : {fmt_pct_strip(neo_r110)}")
    out.append(
        f"    Multiplicative change: {neo_r110 / neo_r107:.3f}x "
        f"(absolute shift: {fmt_pp_delta(neo_r110 - neo_r107).strip()})"
    )
    drop_pp = (neo_r107 - neo_r110) * 100.0
    if drop_pp >= 5.0:
        verdict_q2 = "YES, material drop (>=5 pp)"
    elif drop_pp >= 2.0:
        verdict_q2 = "MODEST drop (>=2 pp)"
    elif drop_pp >= 0.5:
        verdict_q2 = "SMALL drop (>=0.5 pp)"
    elif drop_pp >= -0.5:
        verdict_q2 = "NEGLIGIBLE drop (<0.5 pp)"
    else:
        # neo actually ROSE
        verdict_q2 = (
            f"NO -- H_NEO actually ROSE by {-drop_pp:.2f} pp.  "
            "The task spec's prior expectation ('H_NEO should drop because R109\n"
            "    is more Pre-Greek-area-specific than Anatolian-Neolithic') is "
            "FALSIFIED.\n    "
            "Why: L_PREGREEK/L_NEO = 1.33x is small; meanwhile L_NEO (0.75) is\n"
            "    much HIGHER than L_ISOLATE (0.30) and L_OTHER (0.50), so H_NEO\n"
            "    GAINS at the expense of H_ISOLATE and H_OTHER (and partly\n"
            "    H_ANATOLIAN where L = 0.55).  H_PREGREEK also rises, but the\n"
            "    biggest beneficiary of the Pre-Greek-area redistribution is\n"
            "    H_NEO, not H_PREGREEK -- because H_NEO had 58% of the mass to\n"
            "    rebalance vs H_ISOLATE's 13%."
        )
    out.append(f"    Verdict: {verdict_q2}")
    out.append("")

    out.append(
        "  Q3: Where does the H_NEO mass transfer to?  (Reading the\n"
        "       redistribution shows whether R109 selectively favours\n"
        "       Pre-Greek over the other competitors.)"
    )
    delta_h = {h: post_core_r110[h] - R107_CORE_POST[h] for h in H_CORE}
    for h in H_CORE:
        out.append(f"    {h:<14s} : {fmt_pp_delta(delta_h[h]).strip()}")
    pg_gain_share = (
        delta_h["H_PREGREEK"] / sum(d for d in delta_h.values() if d > 0)
        if sum(d for d in delta_h.values() if d > 0) > 0 else 0.0
    )
    out.append("")
    out.append(
        f"    Share of positive shifts captured by H_PREGREEK: "
        f"{100.0 * pg_gain_share:.1f}%"
    )
    out.append("")

    out.append(
        "  Q4: Does the JOINT MODAL configuration change?\n"
        "       (R107 had (H_NEO, H_TYR_GENETIC, H_HITTITE) at 18.20%.)"
    )
    out.append(
        f"    R107 indep modal  : {R107_JOINT_MODAL_INDEP} "
        f"@ {fmt_pct_strip(R107_JOINT_MODAL_INDEP_P)}"
    )
    out.append(
        f"    R110 indep modal  : {joint_modal_r110_indep[0]} "
        f"@ {fmt_pct_strip(joint_modal_r110_indep[1])}"
    )
    out.append(
        f"    R107 coupled modal: {R107_JOINT_MODAL_COUPL} "
        f"@ {fmt_pct_strip(R107_JOINT_MODAL_COUPL_P)}"
    )
    out.append(
        f"    R110 coupled modal: {joint_modal_r110_coupl[0]} "
        f"@ {fmt_pct_strip(joint_modal_r110_coupl[1])}"
    )
    if (joint_modal_r110_indep[0] == R107_JOINT_MODAL_INDEP and
            joint_modal_r110_coupl[0] == R107_JOINT_MODAL_COUPL):
        out.append("    Verdict: JOINT MODAL UNCHANGED.")
    else:
        out.append("    Verdict: JOINT MODAL CHANGED.")
    out.append("")

    # =======================================================================
    # H. M5+M6 combined needle-mover assessment
    # =======================================================================
    out.append(sep)
    out.append("H. M5+M6 COMBINED NEEDLE-MOVER ASSESSMENT")
    out.append(sep)
    out.append("")
    out.append(
        "  R104 projected:\n"
        "    M5 (hierarchical Bayesian)     : 0.416 logBF/yr, P(success)=60%\n"
        "    M6 (Pre-Greek cross-source)    : 0.439 logBF/yr, P(success)=55%\n"
        "  Combined (independent updates)   : ~0.85 logBF/yr if both deliver.\n"
        "\n"
        "  R107 (M5) delivered: PARTIAL (0.25 log10 entropy reduction).\n"
        "  R109 (M6) delivered: STRONG corroboration but sub-FDR -- the\n"
        "    likelihood routing is MODERATE (BF_PREGREEK/ISOLATE = 3.3x)\n"
        "    not strong (>=10x).\n"
        "\n"
        "  R110 entropy comparison (nats):"
    )

    H_prior_core = entropy(prior_core)
    H_r107_core = entropy(R107_CORE_POST)
    H_r110_core = entropy(post_core_r110)

    out.append(f"    H_prior(CORE)     : {H_prior_core:.4f}")
    out.append(f"    H_R107(CORE post) : {H_r107_core:.4f}  "
               f"(gain vs prior: {H_prior_core - H_r107_core:+.4f})")
    out.append(f"    H_R110(CORE post) : {H_r110_core:.4f}  "
               f"(gain vs prior: {H_prior_core - H_r110_core:+.4f})")
    out.append(
        f"    Incremental gain from R109 (R107->R110): "
        f"{H_r107_core - H_r110_core:+.4f} nats "
        f"= {(H_r107_core - H_r110_core) / math.log(10):+.4f} log10"
    )
    out.append("")

    # =======================================================================
    # I. HONEST VERDICT
    # =======================================================================
    out.append(sep)
    out.append("I. HONEST VERDICT")
    out.append(sep)
    out.append("")

    pg_multiplier = pg_r110 / pg_r107 if pg_r107 > 0 else float("inf")
    neo_drop = neo_r107 - neo_r110

    neo_direction = "rose" if (neo_r110 > neo_r107) else "fell"
    out.append(
        "  Quantitative summary:\n"
        f"    H_PREGREEK CORE marginal: {fmt_pct_strip(pg_r107)} (R107) "
        f"-> {fmt_pct_strip(pg_r110)} (R110)\n"
        f"      multiplicative shift: {pg_multiplier:.2f}x\n"
        f"      absolute shift:       {fmt_pp_delta(pg_r110 - pg_r107).strip()}\n"
        f"    H_NEO CORE marginal:     {fmt_pct_strip(neo_r107)} (R107) "
        f"-> {fmt_pct_strip(neo_r110)} (R110)\n"
        f"      H_NEO {neo_direction}: {fmt_pp_delta(neo_r110 - neo_r107).strip()}\n"
    )

    # Categorical verdict.
    if pg_r110 >= 0.15 and modal_core_r110[0] != "H_NEO":
        verdict_cat = "MAJOR shift -- R109 unseats the CORE leader."
    elif pg_r110 >= 0.10:
        verdict_cat = "MODERATE shift -- R109 elevates H_PREGREEK into competitive range."
    elif pg_multiplier >= 2.0:
        verdict_cat = (
            "SMALL-MODERATE shift -- R109 substantially raises H_PREGREEK\n"
            "  relative to its R107 value but does not yet make it competitive\n"
            "  in absolute terms."
        )
    elif pg_multiplier >= 1.5:
        verdict_cat = (
            "SMALL shift -- R109 raises H_PREGREEK by a meaningful factor\n"
            "  (>=1.5x) but remains small in absolute terms."
        )
    else:
        verdict_cat = "NEGLIGIBLE shift -- R109 evidence does not materially change CORE marginals."
    out.append(f"  Categorical assessment: {verdict_cat}")
    out.append("")

    out.append(
        "  Interpretation:\n"
        "    R109 is a MODERATE-likelihood piece (L_PREGREEK/L_ISOLATE = 3.3x,\n"
        "    L_PREGREEK/L_NEO = 1.33x, L_PREGREEK/L_ANATOLIAN = 1.82x).  In\n"
        "    a Bayesian update following 7 prior CORE-stratum pieces (which\n"
        "    HEAVILY suppressed H_PREGREEK -- mainly via E_CORE_3 Beekes-\n"
        "    absence with L_PREGREEK = 0.10), the R109 piece can only\n"
        "    multiplicatively recover so much.  H_PREGREEK was at 2.97% in\n"
        "    R107; after R109 it rises 1.55x to 4.60% -- a small but real\n"
        "    upward revision.\n"
        "\n"
        "    UNEXPECTED finding wrt the task spec.  The spec hypothesised\n"
        "    that 'H_NEO posterior should shift DOWN because R109 evidence\n"
        "    is more specifically Pre-Greek-area than Anatolian-Neolithic.'\n"
        "    The actual R110 result shows H_NEO RISING from 58.01% to\n"
        "    67.44% (+9.43 pp).  Reason: L_NEO=0.75 in E_CORE_8 is HIGHER\n"
        "    than L_ANATOLIAN=0.55, L_OTHER=0.50, and L_ISOLATE=0.30, so\n"
        "    although L_PREGREEK=1.00 is highest, H_NEO is the SECOND-\n"
        "    favoured hypothesis and it cannibalises mass primarily from\n"
        "    H_ISOLATE (which drops 13.14% -> 6.11%, -7.03 pp).  H_PREGREEK\n"
        "    is too low-mass (3% of total) to absorb most of the\n"
        "    redistribution even at L=1.00 -- the multiplicative update\n"
        "    favours hypotheses that ALREADY have mass.\n"
        "\n"
        "    The headline finding: M5+M6 TOGETHER produce a hierarchical\n"
        "    posterior in which (a) H_PREGREEK is moderately elevated\n"
        "    within the CORE stratum relative to R107 (2.97% -> 4.60%,\n"
        "    1.55x), (b) H_NEO actually RISES rather than falling because\n"
        "    it captures the H_ISOLATE/H_ANATOLIAN mass that R109 also\n"
        "    redistributes, (c) the joint modal triple (H_NEO,\n"
        "    H_TYR_GENETIC, H_HITTITE) is UNCHANGED and INCREASES from\n"
        "    18.20% to 21.16% (indep) / 19.26% to 22.10% (coupled).\n"
        "    This is the expected, calibrated response to a single\n"
        "    MODERATE-likelihood cross-source corroboration that does\n"
        "    not cross FDR.  It is NOT a Pre-Greek-substrate breakthrough;\n"
        "    it IS a quantified upward revision of the project's Pre-\n"
        "    Greek-area support level -- but the model's accounting\n"
        "    routes most of that revision through H_NEO (the dominant\n"
        "    Pre-Greek-area-compatible hypothesis with the most prior\n"
        "    mass), not through H_PREGREEK itself.\n"
    )
    out.append("")

    out.append(
        "  HEADLINE (one sentence):\n"
        f"      Folding R109's 9-LA-word B14+nB14 cross-corroboration into the\n"
        f"      R107 hierarchical model lifts H_PREGREEK from "
        f"{fmt_pct_strip(pg_r107)} to {fmt_pct_strip(pg_r110)}\n"
        f"      ({pg_multiplier:.2f}x); H_NEO rises from "
        f"{fmt_pct_strip(neo_r107)} to {fmt_pct_strip(neo_r110)} "
        f"({fmt_pp_delta(neo_r110 - neo_r107).strip()})\n"
        f"      because the Pre-Greek-area redistribution chiefly cannibalises\n"
        f"      H_ISOLATE/H_ANATOLIAN/H_OTHER, not H_NEO; the joint modal\n"
        f"      (H_NEO, H_TYR_GENETIC, H_HITTITE) is UNCHANGED and STRENGTHENS\n"
        f"      to P = {fmt_pct_strip(joint_modal_r110_indep[1])} indep / "
        f"{fmt_pct_strip(joint_modal_r110_coupl[1])} coupled.  Net: a small but\n"
        f"      real Pre-Greek-substrate boost; CORE modal stays H_NEO."
    )
    out.append("")

    out.append(sep)
    out.append("END OF ROUND 110  HIERARCHICAL BAYESIAN with R109 FOLDED IN")
    out.append(sep)

    # write
    body = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(body)
    print(f"Wrote {OUT} ({len(body)} bytes)")


if __name__ == "__main__":
    main()
