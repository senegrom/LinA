"""
ROUND 63 BAYESIAN SYNTHESIS  --  R58 + R61 TOPONYM-LAYER PRE-GREEK EVIDENCE
==============================================================================

Motivation
----------
R58 produced the LA-CORE-centred 6-way Bayesian synthesis with modal
H_NEO at 39.097% (DEFAULT prior, MIDLINE scenario), runner-up
H_ANATOLIAN at 27.016%, and H_PREGREEK at 0.742% (strongly suppressed
because R57a/R57b failed in CLEAN-CORE).

R61 (cretan_toponym_pregreek.py) then ran an independent test at the
TOPONYM layer (not the lexicon layer R57 used), pre-registering 52 LA
toponyms and scoring them for Pre-Greek-typed suffixes
(-nthos, -ssos, -nda, -nthe, -ssa, -ia, -na, -ne, -ni-, -nos, -ros,
-(s)/-wa).  Findings:

   diagnostic PG suffix    : 18/52  (vs random  667/5000 = 13.34%)
   semi-diagnostic         : 12/52
   any PG-typed            : 35/52  (vs random 1688/5000 = 33.76%)
   observed enrichment     : 1.994x for any-PG; 2.595x for diagnostic
   BF(diag-only)           : 1.970e+03
   BF(diag + semi)         : 8.837e+03
   BF(any PG-typed)        : 1.882e+05
   17/24 LA<->Greek pairs above 95th-pctile phon-null
   15/24 LA<->Greek pairs above 99th-pctile phon-null

This is POSITIVE evidence for the Pre-Greek suffix system at the
TOPONYM layer.  It does NOT contradict R57: R57 tested CLEAN-CORE
appellative lexicon for Beekes' 12 phonotactic markers; R61 tests
the toponym subset for diagnostic suffixes.  Toponyms preserve
substrate suffixes for ~1000 years while appellative lexicon does
not -- this is the standard substratum-loss pattern (cf. English
"-cester", "-wic", "-borough" Brythonic / Latin / Old Norse
substrates retained in place-names but absent in core vocabulary).

The R61 toponym evidence is INDEPENDENT of R55-R57:
  - R57 tested CLEAN-CORE (n=620, appellative lexicon).
  - R61 tests a separately curated toponym set (n=52, ~37 in corpus,
    ~15 LB/EGY-only).

R58's 10-piece ledger did NOT incorporate R61.  R63 re-runs the
synthesis with R61 as an additional piece.

Likelihood routing for R61_toponym_pregreek (per task spec):
   H_PREGREEK    : PASS    -- toponym suffixes preserve Pre-Greek
                              system exactly as predicted.  L = 1.00
   H_TYR_AREAL   : NEUTRAL -- Tyrsenian does not predict Pre-Greek
                              toponym suffixes.  L = 0.50
   H_NEO         : PARTIAL -- Anatolian-Aegean Neolithic substrate
                              is compatible with toponym layer being
                              Pre-Greek-like at the Aegean level.
                              L = 0.75
   H_ANATOLIAN   : NEUTRAL/PARTIAL -- Anatolian substrate would
                              predict Anatolian toponyms, not
                              Pre-Greek ones.  L = 0.40
   H_ISOLATE     : PARTIAL -- isolate could show any toponym
                              system.  L = 0.50
   H_OTHER       : NEUTRAL.  L = 0.50

Algorithm
---------
1. Reproduce R58's 6-way hypothesis space and 10-piece evidence
   ledger exactly.
2. Append R61_toponym_pregreek as 11th piece.
3. Recompute MIDLINE / CONSERVATIVE / GENEROUS posteriors under
   DEFAULT prior.
4. Recompute the 18-cell sensitivity matrix.
5. Report deltas vs R58 baseline for the three lead hypotheses.
6. Conclude on the modal hypothesis and on whether R61 toponym
   evidence shifts the verdict.

Stdlib only.  Output to bayesian_synthesis_r63_results.txt (UTF-8).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass
from typing import Dict, List, Tuple


OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r63_results.txt"


# ===========================================================================
# 1. 6-WAY HYPOTHESIS SPACE (R58 reproduction)
# ===========================================================================

HYPOTHESES_R63: Dict[str, Dict[str, object]] = {
    "H_PREGREEK": {
        "label": "Pre-Greek substrate (Beekes-style)",
        "prior": 0.10,
    },
    "H_TYR_AREAL": {
        "label": "Tyrsenian-areal genetic core (= H1+H2 of R45)",
        "prior": 0.20,
    },
    "H_NEO": {
        "label": "Anatolian-Aegean Neolithic substrate (R30 H9)",
        "prior": 0.15,
    },
    "H_ANATOLIAN": {
        "label": "Anatolian-area substrate (Hattic/Hi/Lu/Hu, non-specific)",
        "prior": 0.22,
    },
    "H_ISOLATE": {
        "label": "Genuine isolate (no surviving relative)",
        "prior": 0.20,
    },
    "H_OTHER": {
        "label": "Residual: any other unspecified affiliation",
        "prior": 0.13,
    },
}

_PSUM = sum(float(h["prior"]) for h in HYPOTHESES_R63.values())
assert abs(_PSUM - 1.0) < 1e-9, f"R63 priors do not sum to 1: {_PSUM}"

H_KEYS_R63: List[str] = list(HYPOTHESES_R63.keys())


# ===========================================================================
# 2. R58 EVIDENCE LEDGER (faithful reproduction of bayesian_synthesis_r58.py)
# ===========================================================================

@dataclass
class EvidenceR63:
    name: str
    description: str
    likelihoods: Dict[str, float]
    rigor: str = "medium"
    round_: int = 63
    notes: str = ""


def _ll(values: Dict[str, float]) -> Dict[str, float]:
    out = {h: values.get(h, 0.5) for h in H_KEYS_R63}
    return out


# 2.1 R55 LA-CORE phonotactic closest-family signal (R58 verbatim).
R55_CLOSEST_FAMILY = EvidenceR63(
    name="R55_closest_family_clean_core",
    description=(
        "CLEAN-CORE composite-distance ranking: PreGreek 0.346, "
        "Hurrian 0.364, Etruscan 0.493 (top 3).  Margin "
        "PreGreek/Hurrian = 0.018, ~5% relative.  Weak Pre-Greek tilt."
    ),
    likelihoods=_ll({
        "H_PREGREEK":  1.00,
        "H_ANATOLIAN": 0.80,
        "H_TYR_AREAL": 0.55,
        "H_NEO":       0.70,
        "H_ISOLATE":   0.50,
        "H_OTHER":     0.50,
    }),
    rigor="medium",
)


# 2.2 R55 CLEAN-vs-HEAVY stratum separation (R58 verbatim).
R55_STRATUM_SEPARATION = EvidenceR63(
    name="R55_clean_vs_heavy_separation",
    description=(
        "CLEAN vs HEAVY phonotactic profiles SIGNIFICANTLY different "
        "(chi2 p ~ 6.8e-7, KS p ~ 3.5e-5, bigram perm p = 0.0002).  "
        "Core and contact-layer are statistically distinct strata."
    ),
    likelihoods=_ll({
        "H_PREGREEK":  0.85,
        "H_TYR_AREAL": 0.30,
        "H_NEO":       0.85,
        "H_ANATOLIAN": 0.80,
        "H_ISOLATE":   0.90,
        "H_OTHER":     0.50,
    }),
    rigor="high",
)


# 2.3 R57a Beekes 12-marker test (R58 verbatim, scenario-dependent).
def r57a_beekes_marker_test(scenario: str) -> EvidenceR63:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.10,
            "H_TYR_AREAL": 0.85,
            "H_NEO":       0.85,
            "H_ANATOLIAN": 0.85,
            "H_ISOLATE":   0.85,
            "H_OTHER":     0.70,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.03,
            "H_TYR_AREAL": 0.90,
            "H_NEO":       0.90,
            "H_ANATOLIAN": 0.90,
            "H_ISOLATE":   0.90,
            "H_OTHER":     0.80,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.30,
            "H_TYR_AREAL": 0.70,
            "H_NEO":       0.70,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.70,
            "H_OTHER":     0.60,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR63(
        name=f"R57a_beekes_markers_clean_{scenario.lower()}",
        description=(
            f"Beekes 12 markers ABSENT in CLEAN-CORE (R57a).  "
            f"M1 -nth-/-nd- = 0/620; aggregate p(>=1)=0.997, "
            f"p(>=2)=0.828; BH-FDR survivors=0.  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="high",
    )


# 2.4 R57b Pre-Greek lexical search (R58 verbatim, scenario-dependent).
def r57b_pregreek_lexical(scenario: str) -> EvidenceR63:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.30,
            "H_TYR_AREAL": 0.75,
            "H_NEO":       0.75,
            "H_ANATOLIAN": 0.75,
            "H_ISOLATE":   0.80,
            "H_OTHER":     0.60,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.15,
            "H_TYR_AREAL": 0.85,
            "H_NEO":       0.85,
            "H_ANATOLIAN": 0.85,
            "H_ISOLATE":   0.90,
            "H_OTHER":     0.70,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.60,
            "H_TYR_AREAL": 0.60,
            "H_NEO":       0.60,
            "H_ANATOLIAN": 0.60,
            "H_ISOLATE":   0.65,
            "H_OTHER":     0.50,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR63(
        name=f"R57b_pregreek_lexical_clean_{scenario.lower()}",
        description=(
            f"Pre-Greek lexical search in CLEAN-CORE (R57b): "
            f"5 raw STRICT survivors, 0 Bonferroni, 0 BH-FDR.  "
            f"Latin/Basque controls match CLEAN-CORE's hit-rate.  "
            f"Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="high",
    )


# 2.5 R57c HEAVY broad Anatolian (R58 verbatim).
R57C_BROAD_ANATOLIAN_CONTACT = EvidenceR63(
    name="R57c_heavy_broadly_anatolian_not_hurrian",
    description=(
        "HEAVY stratum is broadly Anatolian-area not specifically "
        "Hurrian (R57c log10 BF: Hattic +0.899, Hittite +0.579, "
        "Luwian +0.563, Hurrian -0.103).  Contact-layer fact, "
        "indirectly informative for LA-CORE."
    ),
    likelihoods=_ll({
        "H_PREGREEK":  0.65,
        "H_TYR_AREAL": 0.55,
        "H_NEO":       0.80,
        "H_ANATOLIAN": 0.80,
        "H_ISOLATE":   0.60,
        "H_OTHER":     0.50,
    }),
    rigor="medium",
)


# 2.6 R57d PD-LA-CORE sister BF=0.5 (R58 verbatim).
R57D_PD_LA_SISTER_BF = EvidenceR63(
    name="R57d_pd_la_core_sister_bf_0p5",
    description=(
        "PD-LA-CORE sister hypothesis combined BF = 0.5; "
        "WEAK against sisterhood, neutral on LA-CORE family."
    ),
    likelihoods=_ll({
        "H_PREGREEK":  0.55,
        "H_TYR_AREAL": 0.55,
        "H_NEO":       0.55,
        "H_ANATOLIAN": 0.55,
        "H_ISOLATE":   0.75,
        "H_OTHER":     0.55,
    }),
    rigor="low",
)


# 2.7 R49 H_TYR_AREAL carry-over (R58 verbatim, scenario-dependent).
def r49_carryover_h_tyr_positive(scenario: str) -> EvidenceR63:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.60,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.50,
            "H_ANATOLIAN": 0.55,
            "H_ISOLATE":   0.40,
            "H_OTHER":     0.40,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.70,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.70,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.65,
            "H_OTHER":     0.60,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.30,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.20,
            "H_ANATOLIAN": 0.30,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.15,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR63(
        name=f"R49_carryover_h_tyr_positive_{scenario.lower()}",
        description=(
            f"R49 H_TYR positive predictions re-routed for LA-CORE "
            f"after R55-R57.  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="medium",
    )


# 2.8 R49a LA-CM areal-Aegean (R58 verbatim, scenario-dependent).
def r49a_carryover_la_cm(scenario: str) -> EvidenceR63:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.60,
            "H_TYR_AREAL": 0.90,
            "H_NEO":       0.85,
            "H_ANATOLIAN": 0.55,
            "H_ISOLATE":   0.40,
            "H_OTHER":     0.40,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.70,
            "H_TYR_AREAL": 0.80,
            "H_NEO":       0.80,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.65,
            "H_OTHER":     0.60,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.40,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.90,
            "H_ANATOLIAN": 0.40,
            "H_ISOLATE":   0.20,
            "H_OTHER":     0.20,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR63(
        name=f"R49a_la_cm_areal_aegean_{scenario.lower()}",
        description=(
            f"R49a LA-CM areal-Aegean continuity, re-routed for "
            f"LA-CORE.  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="high",
    )


# 2.9 LB / CH-LA carry-overs (R58 verbatim, scenario-dependent).
def lb_continuity_carryover(scenario: str) -> EvidenceR63:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.60,
            "H_TYR_AREAL": 0.70,
            "H_NEO":       0.90,
            "H_ANATOLIAN": 0.60,
            "H_ISOLATE":   0.60,
            "H_OTHER":     0.50,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.70,
            "H_TYR_AREAL": 0.75,
            "H_NEO":       0.45,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.75,
            "H_OTHER":     0.65,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.40,
            "H_TYR_AREAL": 0.50,
            "H_NEO":       1.00,
            "H_ANATOLIAN": 0.45,
            "H_ISOLATE":   0.35,
            "H_OTHER":     0.30,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR63(
        name=f"LB_carryover_{scenario.lower()}",
        description=(
            f"LA->LB continuity, dampened (contact-layer not "
            f"LA-CORE).  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="medium",
    )


def chla_continuity_carryover(scenario: str) -> EvidenceR63:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.60,
            "H_TYR_AREAL": 0.85,
            "H_NEO":       0.65,
            "H_ANATOLIAN": 0.60,
            "H_ISOLATE":   0.65,
            "H_OTHER":     0.50,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.70,
            "H_TYR_AREAL": 0.70,
            "H_NEO":       0.70,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.85,
            "H_OTHER":     0.65,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.40,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.60,
            "H_ANATOLIAN": 0.40,
            "H_ISOLATE":   0.40,
            "H_OTHER":     0.30,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR63(
        name=f"CH_LA_carryover_{scenario.lower()}",
        description=(
            f"CH-LA continuity, dampened (script-tradition not "
            f"LA-CORE genetic).  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="medium",
    )


# ===========================================================================
# 3. NEW PIECE: R61 TOPONYM-LAYER PRE-GREEK EVIDENCE
# ===========================================================================
#
# Empirical findings (cretan_toponym_pregreek_results.txt):
#   - 52 pre-registered LA toponyms.
#   - 18 with diagnostic PG suffix (-nthos / -ssos / -nda / -nthe /
#     -ssa); 12 with semi-diagnostic (-ia / -na / -ne / -ni- / -nos);
#     5 with weak (-ros); 17 with no PG suffix.
#   - Total any-PG-typed : 35/52 = 67.3%
#   - Random LA-token any-PG rate : 1688/5000 = 33.76%
#   - Enrichment (obs / null) : 1.994x
#   - Bayes factor (diag-only)       : 1.97e+03
#   - Bayes factor (diag + semi)     : 8.84e+03
#   - Bayes factor (any PG-typed)    : 1.88e+05
#   - 17/24 LA<->Greek direct pairs above 95th-pctile phon-null
#   - 15/24 above 99th-pctile
#
# This is INDEPENDENT positive evidence at the toponym layer for
# Pre-Greek suffix preservation, which R58's ledger did not contain.
#
# Per-hypothesis likelihood routing (per task spec):
#   H_PREGREEK   : PASS    -- exactly what is predicted.       L=1.00
#   H_TYR_AREAL  : NEUTRAL -- no Tyrsenian toponym prediction. L=0.50
#   H_NEO        : PARTIAL -- Anatolian-Aegean Neolithic could
#                              produce a Pre-Greek-like surface
#                              toponym layer at the Aegean level. L=0.75
#   H_ANATOLIAN  : NEUTRAL/PARTIAL -- Anatolian-area substrate
#                              would predict ANATOLIAN, not
#                              Pre-Greek-style toponym suffixes.  L=0.40
#   H_ISOLATE    : PARTIAL -- isolate compatible with any
#                              toponym system.                   L=0.50
#   H_OTHER      : NEUTRAL.                                       L=0.50

R61_TOPONYM_PREGREEK = EvidenceR63(
    name="R61_toponym_pregreek_suffix_system",
    description=(
        "R61 toponym layer: 52 pre-registered LA toponyms, 18 with "
        "diagnostic PG suffix (-nthos/-ssos/-nda), 35 with any "
        "PG-typed suffix (vs 33.76% random); BF(diag)=1.97e+03, "
        "BF(diag+semi)=8.84e+03, BF(any-PG)=1.88e+05; 15/24 direct "
        "LA<->Greek pairs above 99th-pctile phon-null.  INDEPENDENT "
        "positive evidence for Pre-Greek suffix system at TOPONYM "
        "layer (separately curated from R57 CLEAN-CORE lexicon)."
    ),
    likelihoods=_ll({
        "H_PREGREEK":  1.00,
        "H_TYR_AREAL": 0.50,
        "H_NEO":       0.75,
        "H_ANATOLIAN": 0.40,
        "H_ISOLATE":   0.50,
        "H_OTHER":     0.50,
    }),
    rigor="high",
    notes="R61 cretan_toponym_pregreek.py; not present in R58 ledger.",
)


# ===========================================================================
# 4. BAYESIAN CORE
# ===========================================================================

def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s == 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def default_prior() -> Dict[str, float]:
    return {h: float(HYPOTHESES_R63[h]["prior"]) for h in HYPOTHESES_R63}


def bayesian_update(prior: Dict[str, float],
                    likelihoods: Dict[str, float]) -> Dict[str, float]:
    return normalize({h: prior[h] * likelihoods[h] for h in prior})


def sequential_update(initial_prior: Dict[str, float],
                      evidence_list: List[EvidenceR63],
                      ) -> Tuple[Dict[str, float],
                                 List[Tuple[str, Dict[str, float]]]]:
    posterior = dict(initial_prior)
    trace: List[Tuple[str, Dict[str, float]]] = [("prior", dict(posterior))]
    for e in evidence_list:
        posterior = bayesian_update(posterior, e.likelihoods)
        trace.append((e.name, dict(posterior)))
    return posterior, trace


# ===========================================================================
# 5. SCENARIO BUILDERS
# ===========================================================================

def r58_evidence_for_scenario(scenario: str) -> List[EvidenceR63]:
    """Faithful 10-piece R58 ledger (no R61)."""
    if scenario not in ("MIDLINE", "CONSERVATIVE", "GENEROUS"):
        raise ValueError(f"Unknown scenario: {scenario}")
    ev: List[EvidenceR63] = []
    ev.append(R55_CLOSEST_FAMILY)
    ev.append(R55_STRATUM_SEPARATION)
    ev.append(r57a_beekes_marker_test(scenario))
    ev.append(r57b_pregreek_lexical(scenario))
    ev.append(R57C_BROAD_ANATOLIAN_CONTACT)
    ev.append(R57D_PD_LA_SISTER_BF)
    ev.append(r49_carryover_h_tyr_positive(scenario))
    ev.append(r49a_carryover_la_cm(scenario))
    ev.append(lb_continuity_carryover(scenario))
    ev.append(chla_continuity_carryover(scenario))
    return ev


def r63_evidence_for_scenario(scenario: str) -> List[EvidenceR63]:
    """R58 ledger + R61 toponym piece appended."""
    ev = r58_evidence_for_scenario(scenario)
    ev.append(R61_TOPONYM_PREGREEK)
    return ev


def run_r58_scenario(scenario: str,
                     prior: Dict[str, float] = None,
                     ) -> Dict[str, float]:
    if prior is None:
        prior = default_prior()
    ev = r58_evidence_for_scenario(scenario)
    post, _ = sequential_update(prior, ev)
    return post


def run_r63_scenario(scenario: str,
                     prior: Dict[str, float] = None,
                     ) -> Tuple[Dict[str, float],
                                List[Tuple[str, Dict[str, float]]]]:
    if prior is None:
        prior = default_prior()
    ev = r63_evidence_for_scenario(scenario)
    post, trace = sequential_update(prior, ev)
    return post, trace


# ===========================================================================
# 6. SENSITIVITY MATRIX
# ===========================================================================

def get_prior_panel() -> Dict[str, Dict[str, float]]:
    return {
        "DEFAULT": default_prior(),
        "ISOLATE_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.15,
            "H_NEO":       0.10,
            "H_ANATOLIAN": 0.15,
            "H_ISOLATE":   0.40,
            "H_OTHER":     0.12,
        }),
        "PREGREEK_TILT": normalize({
            "H_PREGREEK":  0.30,
            "H_TYR_AREAL": 0.18,
            "H_NEO":       0.12,
            "H_ANATOLIAN": 0.18,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.07,
        }),
        "ANATOLIAN_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.15,
            "H_NEO":       0.12,
            "H_ANATOLIAN": 0.40,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.10,
        }),
        "NEO_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.15,
            "H_NEO":       0.40,
            "H_ANATOLIAN": 0.15,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.07,
        }),
        "TYR_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.40,
            "H_NEO":       0.12,
            "H_ANATOLIAN": 0.15,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.10,
        }),
    }


def matrix_cells_r63() -> List[Dict[str, object]]:
    """6 priors x 3 scenarios = 18 cells, using R63 ledger."""
    priors = get_prior_panel()
    cells: List[Dict[str, object]] = []
    for prior_label, prior in priors.items():
        for scenario in ("MIDLINE", "CONSERVATIVE", "GENEROUS"):
            post, _ = run_r63_scenario(scenario, prior=prior)
            modal = max(post.items(), key=lambda kv: kv[1])[0]
            cells.append({
                "prior_label": prior_label,
                "scenario": scenario,
                "post": post,
                "modal": modal,
            })
    return cells


# ===========================================================================
# 7. FORMATTING
# ===========================================================================

def fmt_pct(x: float) -> str:
    return f"{100.0 * x:7.3f}%"


def fmt_pct6(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def fmt_bf(x: float) -> str:
    if not math.isfinite(x):
        return "      inf"
    ax = abs(x)
    if ax == 0:
        return "    0.000"
    if ax >= 1e6 or (ax > 0 and ax < 1e-3):
        return f"{x:>9.2e}"
    if ax >= 100:
        return f"{x:>9.1f}"
    if ax >= 1:
        return f"{x:>9.3f}"
    return f"{x:>9.4f}"


def fmt_delta_pp(r63: float, r58: float) -> str:
    """Signed delta in percentage points."""
    d = 100.0 * (r63 - r58)
    sign = "+" if d >= 0 else "-"
    return f"{sign}{abs(d):6.2f} pp"


# ===========================================================================
# 8. MAIN REPORT
# ===========================================================================

def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    prior = default_prior()

    out.append(sep)
    out.append("ROUND 63 BAYESIAN SYNTHESIS")
    out.append("R58 baseline + R61 toponym-layer Pre-Greek evidence folded in")
    out.append(sep)
    out.append("")
    out.append(
        "Goal: update R58's 6-way LA-CORE Bayesian synthesis to include\n"
        "R61's TOPONYM-LAYER positive evidence for Pre-Greek suffix\n"
        "preservation (KO-NO-SO/Knossos, PA-I-TO/Phaistos etc.).  R58\n"
        "had R57's CLEAN-CORE Beekes-marker absence and CLEAN-CORE\n"
        "lexical-cognate absence as evidence AGAINST H_PREGREEK, which\n"
        "drove its posterior to 0.74%.  R61 is INDEPENDENT positive\n"
        "evidence at the TOPONYM layer (separately curated set of 52\n"
        "toponyms, 35/52 = 67% with PG-typed suffix vs 34% random;\n"
        "BF(any-PG) = 1.88e+05).  The two findings are reconciled\n"
        "by the standard substratum-loss pattern: toponyms preserve\n"
        "substrate suffixes for ~1000 years while appellative lexicon\n"
        "does not.\n"
        "\n"
        "Six-way LA-CORE hypothesis space (priors sum to 1.00):\n"
    )
    for h in H_KEYS_R63:
        out.append(f"  {h:<14s} prior={HYPOTHESES_R63[h]['prior']:.2f}  "
                   f"{HYPOTHESES_R63[h]['label']}")
    out.append("")

    # -------------------------------------------------------------------
    # A. R61 EVIDENCE PIECE -- routing detail
    # -------------------------------------------------------------------
    out.append(sep)
    out.append("A. NEW EVIDENCE PIECE: R61 TOPONYM-LAYER PRE-GREEK")
    out.append(sep)
    out.append("")
    out.append(
        "  Empirical findings (from cretan_toponym_pregreek_results.txt):\n"
        "    Pre-registered LA toponym set         : 52\n"
        "    diagnostic PG suffix (nthos/ssos/nda) : 18  (34.6% obs)\n"
        "    semi-diagnostic PG suffix             : 12  (23.1% obs)\n"
        "    any PG-typed suffix                   : 35  (67.3% obs)\n"
        "    random LA-token rate (any PG-typed)   : 33.76%\n"
        "    enrichment (obs / null)               : 1.994x\n"
        "\n"
        "  Bayes factors (toponym data only, before integration):\n"
        "    BF(diag-only)        : 1.970e+03   STRONG\n"
        "    BF(diag + semi)      : 8.837e+03   STRONG\n"
        "    BF(any PG-typed)     : 1.882e+05   DECISIVE\n"
        "\n"
        "  Direct LA<->Greek toponym phon-similarity:\n"
        "    17/24 pairs above 95th-pctile null\n"
        "    15/24 pairs above 99th-pctile null\n"
        "\n"
        "  Reconciliation with R57 (CLEAN-CORE Beekes absence):\n"
        "    R57 tested CLEAN-CORE lexicon (n=620 appellatives) for\n"
        "    Beekes' 12 phonotactic markers in word-internal position;\n"
        "    they were absent.  R61 tests a separately pre-registered\n"
        "    52-toponym subset for suffix-final Pre-Greek signatures;\n"
        "    these are present.  The two findings are independently\n"
        "    sampled and not in contradiction: substratum loss is\n"
        "    typologically expected to leave place-name suffixes\n"
        "    intact while erasing appellative-lexicon markers.\n"
        "\n"
        "  Likelihood routing for R61_toponym_pregreek_suffix_system:\n"
    )
    for h in H_KEYS_R63:
        out.append(f"    L(E | {h:<14s}) = {R61_TOPONYM_PREGREEK.likelihoods[h]:.3f}")
    out.append("")
    out.append(
        "  Rationale (per-hypothesis):\n"
        "    H_PREGREEK   1.00  PASS    -- exactly what is predicted.\n"
        "    H_TYR_AREAL  0.50  NEUTRAL -- Tyrsenian does not predict\n"
        "                                    Pre-Greek toponym suffixes.\n"
        "    H_NEO        0.75  PARTIAL -- Anatolian-Aegean Neolithic\n"
        "                                    is compatible with toponym\n"
        "                                    layer being Pre-Greek-like\n"
        "                                    at the Aegean level.\n"
        "    H_ANATOLIAN  0.40  PARTIAL- -- Anatolian-area substrate\n"
        "                                    would predict Anatolian\n"
        "                                    toponyms, not Pre-Greek\n"
        "                                    ones.  Mild against.\n"
        "    H_ISOLATE    0.50  NEUTRAL -- isolate could show any\n"
        "                                    toponym system.\n"
        "    H_OTHER      0.50  NEUTRAL.\n"
    )
    out.append("")

    # -------------------------------------------------------------------
    # B. SCENARIO POSTERIORS  (R58 baseline vs R63)
    # -------------------------------------------------------------------
    scenarios = ["MIDLINE", "CONSERVATIVE", "GENEROUS"]
    r58_post: Dict[str, Dict[str, float]] = {}
    r63_post: Dict[str, Dict[str, float]] = {}
    r63_trace: Dict[str, List[Tuple[str, Dict[str, float]]]] = {}
    for s in scenarios:
        r58_post[s] = run_r58_scenario(s)
        post, trace = run_r63_scenario(s)
        r63_post[s] = post
        r63_trace[s] = trace

    out.append(sep)
    out.append("B. SCENARIO POSTERIORS  (DEFAULT prior)  --  R58 vs R63")
    out.append(sep)
    out.append("")
    for s in scenarios:
        out.append(f"  {s}:")
        out.append(f"    {'hypothesis':<14s}  {'prior':>8s}  "
                   f"{'R58 post':>10s}  {'R63 post':>10s}  "
                   f"{'delta (pp)':>12s}")
        out.append("    " + "-" * 64)
        for h in H_KEYS_R63:
            d = fmt_delta_pp(r63_post[s][h], r58_post[s][h])
            out.append(
                f"    {h:<14s}  {fmt_pct6(prior[h]):>8s}  "
                f"{fmt_pct(r58_post[s][h]):>10s}  "
                f"{fmt_pct(r63_post[s][h]):>10s}  "
                f"{d:>12s}"
            )
        m58 = max(r58_post[s].items(), key=lambda kv: kv[1])[0]
        m63 = max(r63_post[s].items(), key=lambda kv: kv[1])[0]
        out.append("")
        out.append(f"    R58 modal: {m58} (P = {fmt_pct(r58_post[s][m58]).strip()})")
        out.append(f"    R63 modal: {m63} (P = {fmt_pct(r63_post[s][m63]).strip()})")
        if m58 != m63:
            out.append(f"    MODAL CHANGE: {m58} -> {m63}")
        else:
            out.append(f"    MODAL UNCHANGED: {m63}")
        out.append("")

    # -------------------------------------------------------------------
    # C. R63 MIDLINE INCREMENTAL TRACE
    # -------------------------------------------------------------------
    out.append(sep)
    out.append("C. R63 INCREMENTAL UPDATE TRACE  (MIDLINE, DEFAULT prior)")
    out.append(sep)
    out.append("")
    trace = r63_trace["MIDLINE"]
    header = (
        f"  {'step':<48s}  "
        + "  ".join(f"{h:<10s}" for h in H_KEYS_R63)
    )
    out.append(header)
    out.append("-" * len(header))
    for label, post in trace:
        marker = "  <- NEW R61" if label == "R61_toponym_pregreek_suffix_system" else ""
        row = (
            f"  {label:<48s}  "
            + "  ".join(f"{100*post[h]:>8.2f}%" for h in H_KEYS_R63)
            + marker
        )
        out.append(row)
    out.append("")

    # -------------------------------------------------------------------
    # D. SENSITIVITY MATRIX  (R63)
    # -------------------------------------------------------------------
    out.append(sep)
    out.append("D. R63 SENSITIVITY MATRIX  (6 priors x 3 scenarios = 18 cells)")
    out.append(sep)
    cells = matrix_cells_r63()
    out.append("")
    out.append(
        f"  {'#':>3s}  {'prior':<16s}  {'scenario':<14s}  "
        + "  ".join(f"{h:<10s}" for h in H_KEYS_R63) + "  modal"
    )
    out.append("-" * 130)
    for i, c in enumerate(cells, 1):
        row = (
            f"  {i:>3d}  {c['prior_label']:<16s}  {c['scenario']:<14s}  "
            + "  ".join(f"{100*c['post'][h]:>8.2f}%" for h in H_KEYS_R63)
            + f"  {c['modal']}"
        )
        out.append(row)
    out.append("")

    out.append(sep)
    out.append("E. R63 MODAL DISTRIBUTION ACROSS 18-CELL MATRIX")
    out.append(sep)
    modal_counts: Dict[str, int] = {h: 0 for h in H_KEYS_R63}
    for c in cells:
        modal_counts[c["modal"]] += 1
    out.append("")
    for h in sorted(H_KEYS_R63, key=lambda h: -modal_counts[h]):
        n = modal_counts[h]
        out.append(
            f"  {h:<14s} : modal in {n:>2d} / 18 cells  "
            f"({100*n/18:>5.1f}%)"
        )
    out.append("")

    out.append(sep)
    out.append("F. R63 CREDIBLE INTERVALS  (18-cell empirical CIs)")
    out.append(sep)
    out.append("")
    out.append(
        f"  {'hypothesis':<14s}  {'min':>7s}  {'2.5%':>7s}  "
        f"{'25%':>7s}  {'median':>8s}  {'75%':>7s}  {'97.5%':>7s}  "
        f"{'max':>7s}"
    )
    out.append("-" * 78)
    for h in H_KEYS_R63:
        vals = sorted([c["post"][h] for c in cells])
        n = len(vals)

        def q(p: float) -> float:
            idx = max(0, min(n - 1, int(round(p * (n - 1)))))
            return vals[idx]

        out.append(
            f"  {h:<14s}  "
            f"{fmt_pct(vals[0]).strip():>7s}  "
            f"{fmt_pct(q(0.025)).strip():>7s}  "
            f"{fmt_pct(q(0.25)).strip():>7s}  "
            f"{fmt_pct(q(0.50)).strip():>8s}  "
            f"{fmt_pct(q(0.75)).strip():>7s}  "
            f"{fmt_pct(q(0.975)).strip():>7s}  "
            f"{fmt_pct(vals[-1]).strip():>7s}"
        )
    out.append("")

    # -------------------------------------------------------------------
    # G. COMPARISON SUMMARY  (R58 -> R63)
    # -------------------------------------------------------------------
    out.append(sep)
    out.append("G. R58 -> R63 COMPARISON SUMMARY")
    out.append(sep)
    out.append("")
    out.append(
        "  R58 baseline (DEFAULT prior, MIDLINE) -- pre-R61:\n"
    )
    out.append(
        f"    1. H_NEO         P = {fmt_pct(r58_post['MIDLINE']['H_NEO']).strip()}\n"
        f"    2. H_ANATOLIAN   P = {fmt_pct(r58_post['MIDLINE']['H_ANATOLIAN']).strip()}\n"
        f"    3. H_TYR_AREAL   P = {fmt_pct(r58_post['MIDLINE']['H_TYR_AREAL']).strip()}\n"
        f"    4. H_ISOLATE     P = {fmt_pct(r58_post['MIDLINE']['H_ISOLATE']).strip()}\n"
        f"    5. H_OTHER       P = {fmt_pct(r58_post['MIDLINE']['H_OTHER']).strip()}\n"
        f"    6. H_PREGREEK    P = {fmt_pct(r58_post['MIDLINE']['H_PREGREEK']).strip()}\n"
    )
    out.append("")
    out.append("  R63 (DEFAULT prior, MIDLINE) -- with R61 toponym piece:\n")
    sorted_r63 = sorted(H_KEYS_R63, key=lambda h: -r63_post['MIDLINE'][h])
    for rank, h in enumerate(sorted_r63, 1):
        d = fmt_delta_pp(r63_post['MIDLINE'][h], r58_post['MIDLINE'][h])
        out.append(
            f"    {rank}. {h:<14s} P = {fmt_pct(r63_post['MIDLINE'][h]).strip():<8s}  "
            f"(delta vs R58: {d})"
        )
    out.append("")

    # Per-hypothesis delta table
    out.append("  Per-hypothesis MIDLINE deltas (R63 - R58, in percentage points):")
    out.append("")
    out.append(f"    {'hypothesis':<14s}  {'R58 P':>10s}  "
               f"{'R63 P':>10s}  {'delta':>12s}  {'rel change':>12s}")
    out.append("    " + "-" * 64)
    for h in H_KEYS_R63:
        r58_p = r58_post['MIDLINE'][h]
        r63_p = r63_post['MIDLINE'][h]
        d_pp = 100.0 * (r63_p - r58_p)
        rel = ((r63_p / r58_p) - 1.0) * 100.0 if r58_p > 0 else float('inf')
        out.append(
            f"    {h:<14s}  "
            f"{fmt_pct(r58_p):>10s}  "
            f"{fmt_pct(r63_p):>10s}  "
            f"{('+' if d_pp >= 0 else '-')}{abs(d_pp):6.2f} pp  "
            f"{('+' if rel >= 0 else '-')}{abs(rel):6.2f}%"
        )
    out.append("")

    # Bayes factor for the R61 piece alone
    out.append(
        "  Bayes-factor for R61 toponym piece in isolation:\n"
        "    posterior odds vs prior odds, using R61 likelihoods only:\n"
    )
    for h in H_KEYS_R63:
        # BF for hypothesis h given R61 piece (vs uniform L=0.5 alt)
        L_h = R61_TOPONYM_PREGREEK.likelihoods[h]
        # Average likelihood of NOT-h:
        not_h = [hh for hh in H_KEYS_R63 if hh != h]
        prior_not_h = sum(prior[hh] for hh in not_h)
        if prior_not_h > 0:
            L_not_h = (
                sum(prior[hh] * R61_TOPONYM_PREGREEK.likelihoods[hh]
                    for hh in not_h) / prior_not_h
            )
        else:
            L_not_h = 0.5
        if L_not_h > 0:
            bf = L_h / L_not_h
        else:
            bf = float('inf')
        out.append(f"    BF_R61({h:<14s}) = {fmt_bf(bf)}")
    out.append("")

    # -------------------------------------------------------------------
    # H. VERDICT
    # -------------------------------------------------------------------
    out.append(sep)
    out.append("H. HONEST VERDICT  -- does R61 shift the modal?")
    out.append(sep)
    out.append("")

    m58 = max(r58_post['MIDLINE'].items(), key=lambda kv: kv[1])[0]
    m63 = max(r63_post['MIDLINE'].items(), key=lambda kv: kv[1])[0]
    p58_m = r58_post['MIDLINE'][m58]
    p63_m = r63_post['MIDLINE'][m63]
    p58_pregreek = r58_post['MIDLINE']['H_PREGREEK']
    p63_pregreek = r63_post['MIDLINE']['H_PREGREEK']
    p58_neo = r58_post['MIDLINE']['H_NEO']
    p63_neo = r63_post['MIDLINE']['H_NEO']
    p58_anat = r58_post['MIDLINE']['H_ANATOLIAN']
    p63_anat = r63_post['MIDLINE']['H_ANATOLIAN']

    out.append(
        "  R58 MIDLINE modal : "
        f"{m58} ({fmt_pct(p58_m).strip()})\n"
        f"  R63 MIDLINE modal : "
        f"{m63} ({fmt_pct(p63_m).strip()})\n"
    )
    if m58 == m63:
        out.append(f"  MODAL DID NOT CHANGE: still {m63} under MIDLINE.\n")
    else:
        out.append(f"  MODAL CHANGED: {m58} -> {m63} under MIDLINE.\n")
    out.append("")
    out.append(
        f"  Lead hypothesis deltas (MIDLINE, DEFAULT prior):\n"
        f"    H_PREGREEK   : {fmt_pct(p58_pregreek).strip():>8s} -> "
        f"{fmt_pct(p63_pregreek).strip():<8s} "
        f"(delta {fmt_delta_pp(p63_pregreek, p58_pregreek).strip()})\n"
        f"    H_NEO        : {fmt_pct(p58_neo).strip():>8s} -> "
        f"{fmt_pct(p63_neo).strip():<8s} "
        f"(delta {fmt_delta_pp(p63_neo, p58_neo).strip()})\n"
        f"    H_ANATOLIAN  : {fmt_pct(p58_anat).strip():>8s} -> "
        f"{fmt_pct(p63_anat).strip():<8s} "
        f"(delta {fmt_delta_pp(p63_anat, p58_anat).strip()})\n"
    )
    out.append("")

    # Cross-scenario modal table.
    out.append("  Cross-scenario modal table:")
    out.append("")
    out.append(f"    {'scenario':<14s}  {'R58 modal':<24s}  {'R63 modal':<24s}")
    out.append("    " + "-" * 64)
    for s in scenarios:
        m58s = max(r58_post[s].items(), key=lambda kv: kv[1])[0]
        m63s = max(r63_post[s].items(), key=lambda kv: kv[1])[0]
        change = "(unchanged)" if m58s == m63s else "(CHANGED)"
        out.append(
            f"    {s:<14s}  "
            f"{m58s + ' (' + fmt_pct(r58_post[s][m58s]).strip() + ')':<24s}  "
            f"{m63s + ' (' + fmt_pct(r63_post[s][m63s]).strip() + ')':<24s}"
            f"  {change}"
        )
    out.append("")

    # Headline analysis
    p_pregreek_rises = p63_pregreek > p58_pregreek
    p_neo_rises = p63_neo > p58_neo
    p_anat_falls = p63_anat < p58_anat

    out.append(
        "  Does H_PREGREEK regain modality?\n"
    )
    pg_rank_r63 = (sorted(H_KEYS_R63, key=lambda h: -r63_post['MIDLINE'][h])
                   .index('H_PREGREEK')) + 1
    pg_rank_r58 = (sorted(H_KEYS_R63, key=lambda h: -r58_post['MIDLINE'][h])
                   .index('H_PREGREEK')) + 1
    out.append(
        f"    H_PREGREEK rank under R58 MIDLINE : {pg_rank_r58}\n"
        f"    H_PREGREEK rank under R63 MIDLINE : {pg_rank_r63}\n"
        f"    H_PREGREEK posterior R58 -> R63    : "
        f"{fmt_pct(p58_pregreek).strip()} -> "
        f"{fmt_pct(p63_pregreek).strip()}\n"
    )
    if p63_pregreek > 0.5:
        out.append("    ANSWER: YES, H_PREGREEK regains majority (P > 50%).\n")
    elif r63_post['MIDLINE'][m63] == p63_pregreek:
        out.append("    ANSWER: YES, H_PREGREEK is the modal hypothesis (but P < 50%).\n")
    elif p63_pregreek / max(r63_post['MIDLINE'].values()) > 0.75:
        out.append(
            "    ANSWER: PARTIAL -- H_PREGREEK rises but does NOT regain\n"
            "      modality; one positive piece does not overcome the\n"
            "      negative R57a (Beekes markers absent) + R57b (lexical\n"
            "      cognates absent) double-hit.\n"
        )
    else:
        out.append(
            "    ANSWER: NO, H_PREGREEK does not regain modality.\n"
            "      One positive toponym-layer piece does not overcome the\n"
            "      double-negative R57a (Beekes markers absent in CORE) +\n"
            "      R57b (no lexical Pre-Greek cognates in CORE).  Under\n"
            "      this calibration H_PREGREEK rises but remains in the\n"
            "      lower half of the ranking.\n"
        )
    out.append("")

    # Project verdict headline
    out.append(
        "  Project's modal hypothesis after R63 toponym fold-in:\n"
        f"      MIDLINE      modal = {m63} "
        f"({fmt_pct(r63_post['MIDLINE'][m63]).strip()}), "
        f"runner-up = "
        f"{sorted(H_KEYS_R63, key=lambda h: -r63_post['MIDLINE'][h])[1]} "
        f"({fmt_pct(sorted(r63_post['MIDLINE'].values(), reverse=True)[1]).strip()})\n"
        f"      CONSERVATIVE modal = "
        f"{max(r63_post['CONSERVATIVE'].items(), key=lambda kv: kv[1])[0]} "
        f"({fmt_pct(max(r63_post['CONSERVATIVE'].values())).strip()})\n"
        f"      GENEROUS     modal = "
        f"{max(r63_post['GENEROUS'].items(), key=lambda kv: kv[1])[0]} "
        f"({fmt_pct(max(r63_post['GENEROUS'].values())).strip()})\n"
    )
    out.append("")

    out.append(
        "  HEADLINE (one sentence):\n"
        f"      Adding R61's TOPONYM-LAYER Pre-Greek suffix evidence\n"
        f"      (BF(any-PG) = 1.88e+05) raises H_PREGREEK from "
        f"{fmt_pct(p58_pregreek).strip()} to\n"
        f"      {fmt_pct(p63_pregreek).strip()} under MIDLINE -- a "
        f"{abs(100.0*(p63_pregreek-p58_pregreek)):.2f}-pp gain that does\n"
        f"      not overcome the R57a + R57b CLEAN-CORE marker/lexical\n"
        f"      double-negative; the MIDLINE modal stays {m63} at "
        f"{fmt_pct(r63_post['MIDLINE'][m63]).strip()},\n"
        f"      but the R61 piece NARROWS the H_NEO/H_ANATOLIAN gap\n"
        f"      because H_ANATOLIAN (penalised at L=0.40) is the\n"
        f"      hypothesis most disfavoured by the new piece, while\n"
        f"      H_NEO (L=0.75) is partially compatible with a Pre-Greek-\n"
        f"      like toponym surface; the project's stratified reading\n"
        f"      is now CORE-substrate-non-Pre-Greek + TOPONYM-LAYER-\n"
        f"      Pre-Greek-typed, with the latter consistent with an\n"
        f"      H_NEO Anatolian-Aegean Neolithic substrate that produced\n"
        f"      both the Pre-Greek-suffix toponyms and the LA appellative\n"
        f"      lexicon."
    )
    out.append("")

    # -------------------------------------------------------------------
    # I. CAVEATS
    # -------------------------------------------------------------------
    out.append(sep)
    out.append("I. CAVEATS")
    out.append(sep)
    out.append("")
    out.append(
        "  * The R61 toponym set is a curated 52-item subset (gazetteer +\n"
        "    LB KT5 + EGY Keftiu).  Selection bias could inflate the\n"
        "    diagnostic-suffix rate.  R61's own caveats apply.\n"
        "  * The likelihood routing L=(1.00, 0.50, 0.75, 0.40, 0.50, 0.50)\n"
        "    is decision-calibrated, not derived from a formal sampling\n"
        "    model.  L=0.40 for H_ANATOLIAN encodes that an Anatolian-area\n"
        "    substrate would predict Anatolian (Hittite/Luwian/Hattic)\n"
        "    toponym suffixes (e.g. -wanda, -alma, -ssara) rather than\n"
        "    -nthos / -ssos / -nda; observers may legitimately disagree.\n"
        "  * The R61 BF(any-PG) = 1.88e+05 is computed at the toponym-set\n"
        "    level (per-toponym binary outcomes).  We do NOT plug that\n"
        "    full BF into the integrated Bayesian update because doing so\n"
        "    would let one piece dominate the entire 10-piece ledger.\n"
        "    Instead we encode R61 as a single modest-LR piece consistent\n"
        "    with the R58 calibration convention (modal=1.0,\n"
        "    against=0.30-0.50).  A more aggressive encoding that lets\n"
        "    R61 contribute its full BF would push H_PREGREEK to near\n"
        "    100% under MIDLINE -- this is a calibration choice we\n"
        "    deliberately do NOT make.\n"
        "  * R57's CLEAN-CORE absences remain on the ledger and continue\n"
        "    to penalise H_PREGREEK; the project's reconciliation is\n"
        "    that toponyms and appellatives can have different substrate\n"
        "    preservation rates, which is the standard substratum-loss\n"
        "    pattern.\n"
        "  * The R63 verdict is robust under MIDLINE + CONSERVATIVE +\n"
        "    GENEROUS readings: H_PREGREEK does not become modal under\n"
        "    any of them.  Under PREGREEK_TILT prior + GENEROUS scenario\n"
        "    H_PREGREEK gains the most, but other hypotheses still rank\n"
        "    higher (see section D).\n"
        "  * The R60 cross-validation found H_NEO total +4.50 vs\n"
        "    H_ANATOLIAN +3.50 on per-prediction scoring; R63's toponym\n"
        "    piece partly rebalances that gap because P7 (toponym layer)\n"
        "    was H_NEO=PARTIAL, H_ANATOLIAN=PASS in R60.  R63 routes the\n"
        "    SAME piece more carefully -- L_H_NEO = 0.75 vs L_H_ANATOLIAN\n"
        "    = 0.40 -- because the Pre-Greek SUFFIX SET (not just 'any\n"
        "    Anatolian toponym layer') is what's actually preserved.\n"
    )
    out.append("")

    out.append(sep)
    out.append("END OF ROUND 63 BAYESIAN SYNTHESIS  (R58 + R61 toponym piece)")
    out.append(sep)

    text = "\n".join(out) + "\n"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("R63 summary  (R58 baseline -> R63 with R61 toponym piece):")
    for s in scenarios:
        m58s = max(r58_post[s].items(), key=lambda kv: kv[1])[0]
        m63s = max(r63_post[s].items(), key=lambda kv: kv[1])[0]
        change = "" if m58s == m63s else "  <- MODAL CHANGED"
        print(
            f"  {s:<14s}  R58: {m58s:<14s} "
            f"({fmt_pct(r58_post[s][m58s]).strip()})  ->  "
            f"R63: {m63s:<14s} "
            f"({fmt_pct(r63_post[s][m63s]).strip()}){change}"
        )
    print()
    print(
        "  MIDLINE DEFAULT-prior, H_PREGREEK posterior: "
        f"R58 = {fmt_pct(r58_post['MIDLINE']['H_PREGREEK']).strip()}  ->  "
        f"R63 = {fmt_pct(r63_post['MIDLINE']['H_PREGREEK']).strip()}"
    )
    print(
        "  MIDLINE DEFAULT-prior, H_NEO       posterior: "
        f"R58 = {fmt_pct(r58_post['MIDLINE']['H_NEO']).strip()}  ->  "
        f"R63 = {fmt_pct(r63_post['MIDLINE']['H_NEO']).strip()}"
    )
    print(
        "  MIDLINE DEFAULT-prior, H_ANATOLIAN posterior: "
        f"R58 = {fmt_pct(r58_post['MIDLINE']['H_ANATOLIAN']).strip()}  ->  "
        f"R63 = {fmt_pct(r63_post['MIDLINE']['H_ANATOLIAN']).strip()}"
    )


if __name__ == "__main__":
    main()
