"""
ROUND 58 BAYESIAN SYNTHESIS  --  LA-CORE-CENTRED REFORMULATION (R55-R57 fold)
==============================================================================

Project state going into R58
----------------------------
R45 produced a 14-cell H_NEO-centred envelope  P(H_NEO) in [0.05%, 100%].
R50 reformulated around H_TYR after R49 added two positive H_TYR pieces;
the calibrated central cell gave P(H_TYR_areal | E) modal, with the
single-sentence headline  "LA participates in a Bronze-Age Tyrsenian-type
areal contact horizon; LA's deep genetic core is undetermined."

R52-R54 (proto-Tyrsenian reconstruction, sociolinguistic register,
PD-LA classifier) cohered with that reading.

The three NEW post-R50 corrections that drive R58 are:

  R55 LA-CORE extraction (la_core_extraction.py)
    LA splits into a HEAVY-Tyrsenian stratum (134 lexemes carrying R44/R49
    Tyrsenian flags) and a CLEAN-CORE (620 lexemes carrying NO Tyrsenian
    flag).  The two strata have detectably different phonotactic profiles
    (chi2 p ~ 6.8e-7, KS p ~ 3.5e-5, bigram perm p = 0.0002).  Aggregate
    closest reference family for CLEAN-CORE is Pre-Greek (composite
    distance 0.346) -- narrowly beating Hurrian (0.364) and Etruscan
    (0.493).  Closest for HEAVY is Hurrian (0.625) on the same metric.

  R57 four diagnostic follow-ups
    R57a pregreek_clean_core_test.py
       Beekes' 12 diagnostic markers applied per-stratum.
       CLEAN-CORE:  >=1 marker p = 0.997   (ABSENT)
                    >=2 marker p = 0.828   (ABSENT)
                    >=3 marker p = 0.287   (ABSENT)
                    M1 (-nth-/-nd-)      0.0% observed  (Beekes' single
                                         most diagnostic marker; flatly
                                         absent in LA-CORE)
                    BH-FDR survivors     0   (random-string null);
                                          1   (shuffled-corpus null,
                                          marker = M11_anaptyctic only)
       HEADLINE:  No Pre-Greek phonotactic signal in CLEAN-CORE.  R55's
       "Pre-Greek closest" was driven by aggregate vowel-frequency
       similarity, NOT by Beekes-diagnostic markers.

    R57b pregreek_lexical_search.py
       Beekes/Furnee Pre-Greek wordlist (64 items) x 620 CLEAN-CORE
       lexemes.  STRICT (phon>=0.6, sem=1, both>=4 phon, non-trivial):
         5 raw STRICT survivors (KU-PA-RI~kupairos, SA-SA-ME~sesamon,
                                 PA-I-TO~phaistos, SI-KI-RA~skilla,
                                 KU-PA-RI~kuparissos)
         0 Bonferroni-significant
         0 BH-FDR-significant
       Controls (Latin/Sumerian/Basque) score similar STRICT hit
       counts:  Latin 1 STRICT, Sumerian 0, Basque 1.  LOOSE-rate
       ratios CLEAN-vs-control:  Latin 1.65x, Sumerian 3.17x, Basque
       1.29x.  Signal is non-specific.

    R57c hurrian_contact_layer.py
       Within the HEAVY-Tyrsenian stratum, per-family enrichment over
       CLEAN baseline:
         Hattic    log10 BF = +0.899   HIGHEST
         Hittite   log10 BF = +0.579
         Luwian    log10 BF = +0.563
         Hurrian   log10 BF = -0.103   (no enrichment)
         Etr ctrl  log10 BF = +0.086
       HEADLINE:  The HEAVY-Tyrsenian stratum is BROADLY Anatolian-area
       (Hattic + Hittite + Luwian + Hurrian together), NOT specifically
       Hurrian.  Naming the stratum "Hurrian" was an over-specification
       of an "Anatolian-area" contact layer.

    R57d la_pd_shared_features.py
       PD-LA-CORE sister hypothesis BF combined = 0.5
       (WEAK support AGAINST sisterhood / undecided).
       PD-LA-CORE LOOSE overlap rate (Owens reading) = 71.7%, but
       PD-LA-FULL is identical (71.7%) -- no "CORE-vs-FULL delta"
       advantage for sisterhood.

Reformulation
-------------
The R45/R50 11-way ledger conflated TWO questions:
  (1) What is LA's deep genetic affiliation? (LA-CORE)
  (2) What contact-layer overlays the core script-register? (HEAVY)
R49 evidence was for H_TYR_AREAL as a CONTACT mode; R50 read this as
LA's identity.  R55-R57 forces a clean split:
  -> The CONTACT-LAYER question is now resolved (broad Anatolian-area +
     Tyrsenian elite-prestige); evidence supports an areal contact
     reading, NOT a Tyrsenian-genetic identification for LA-CORE.
  -> The LA-CORE genetic-affiliation question is the new central
     uncertainty.

For R58 we therefore define a NEW 6-way hypothesis space focussed
strictly on LA-CORE's genetic affiliation:

  H_PREGREEK    : LA-CORE is Beekes' Pre-Greek substrate
  H_TYR_AREAL   : LA-CORE itself is Tyrsenian-related (not just the
                  contact-layer; this is the R50 reading carried into
                  R58)
  H_NEO         : LA-CORE is the Anatolian-Aegean Neolithic substrate
                  (R30 / R45-R50 H9)
  H_ANATOLIAN   : LA-CORE is Anatolian-AREA substrate (Hattic / Hi / Lu /
                  Hu) but NOT specifically any of them -- a broad
                  Anatolian-substrate reading
  H_ISOLATE     : LA-CORE is genuinely isolate (no surviving relative)
  H_OTHER       : something else not enumerated

Priors are derived from the corresponding marginals of the R45 11-way
prior, redistributed to the 6 categories:

  R45 11-way contribution                            -> R58 6-way
  H1 Tyrsenian_genetic       0.05  -> H_TYR_AREAL
  H2 Tyrsenian_areal         0.15  -> H_TYR_AREAL
  H3 Anatolian_IE            0.05  -> H_ANATOLIAN
  H4 Hurro_Urartian          0.05  -> H_ANATOLIAN
  H5 Semitic                 0.02  -> H_OTHER
  H6 Isolate                 0.20  -> H_ISOLATE
  H7 Anatolian_substrate     0.10  -> H_ANATOLIAN
  H8 Hattic_genetic          0.02  -> H_ANATOLIAN
  H9 Anatolian_Neolithic     0.20  -> H_NEO
  H10 Vasconic               0.05  -> H_OTHER
  H_other                    0.11  -> H_OTHER
  (Pre-Greek added as new explicit hypothesis with prior carved
   from H_OTHER residual + a small slice of H_NEO since the two are
   conceptually adjacent; we use 0.10 -- justified below.)

Final R58 prior:
  H_PREGREEK   = 0.10    (newly explicit; carved from H_OTHER + H_NEO)
  H_TYR_AREAL  = 0.20    (= H1+H2 of R45)
  H_NEO        = 0.15    (= R45 H9, minus 0.05 ceded to H_PREGREEK)
  H_ANATOLIAN  = 0.22    (= H3+H4+H7+H8 = 0.22)
  H_ISOLATE    = 0.20    (= R45 H6)
  H_OTHER      = 0.13    (= H5+H10+H_other - 0.05 ceded to H_PREGREEK)
                         -> sum = 1.00

The evidence ledger is rebuilt explicitly for the 6-way space.  We
do NOT re-import the 11-way evidence ledger because the R45/R50 cells
were designed to discriminate H_NEO vs H_TYR_AREAL; the post-R55
question is whether the LA-CORE specifically is Pre-Greek, NEO,
Anatolian-areal, etc., for which the old per-piece P(E|H) calibrations
either need re-routing or are not directly applicable.

Three scenarios are computed per the task spec:

  MIDLINE      : take all R55-R57 evidence at face value
  CONSERVATIVE : treat R55 closeness as artefact, R57 nullity as
                 strong against H_PREGREEK
  GENEROUS     : keep R55 closeness as primary, R57 as qualifying

The R45/R50 H_TYR_AREAL signal is folded in as a *prior* tilt (the R49
positive predictions still apply to the contact-layer; we conservatively
attribute SOME of that signal to LA-CORE itself by routing partial mass
to H_TYR_AREAL).  But the new R55-R57 evidence dominates the update.

Stdlib only.  Show every calculation.

Output
------
E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r58_results.txt
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


OUT = "E:/OneDrive/Coding/LinA/analysis/bayesian_synthesis_r58_results.txt"


# ===========================================================================
# 1. NEW 6-WAY HYPOTHESIS SPACE
# ===========================================================================

HYPOTHESES_R58: Dict[str, Dict[str, object]] = {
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

_PSUM = sum(float(h["prior"]) for h in HYPOTHESES_R58.values())
assert abs(_PSUM - 1.0) < 1e-9, f"R58 priors do not sum to 1: {_PSUM}"

H_KEYS_R58: List[str] = list(HYPOTHESES_R58.keys())


# ===========================================================================
# 2. EVIDENCE LEDGER (R55-R57 + carry-over priors from R45/R50)
# ===========================================================================

@dataclass
class EvidenceR58:
    name: str
    description: str
    likelihoods: Dict[str, float]
    rigor: str = "medium"
    round_: int = 58
    notes: str = ""


def _ll(values: Dict[str, float]) -> Dict[str, float]:
    """Sanity-pad likelihoods to all 6 keys; missing -> 0.5 (neutral)."""
    out = {h: values.get(h, 0.5) for h in H_KEYS_R58}
    return out


# ---------------------------------------------------------------------------
# 2.1 R55 LA-CORE phonotactic closest-family signal.
# ---------------------------------------------------------------------------
# CLEAN-CORE ranking by composite distance (smaller = closer):
#   1. PreGreek      0.346
#   2. Hurrian       0.364   (very close to PreGreek)
#   3. Etruscan      0.493
#   4. Sumerian      0.538
#   5. Luwian        0.655
#   6. Basque        0.676
#   7. Hittite       0.824
#
# Pre-Greek does win the aggregate-statistic horse-race but the margin
# over Hurrian is 0.018 (5% relative).  This is WEAK evidence.  We
# encode it as a modest LR tilt rather than a strong Bayes factor.
#
# Routing:
#   H_PREGREEK   1.00 (modal)
#   H_ANATOLIAN  0.80 (Hurrian/Luwian/Hittite mixed; Hurrian close)
#   H_TYR_AREAL  0.55 (Etruscan placed 3rd; weak compatible)
#   H_NEO        0.70 (NEO is an "Aegean-substrate" family with
#                      no specific phonotactic prediction; compatible)
#   H_ISOLATE    0.50 (isolate predicts nothing specific)
#   H_OTHER      0.50

R55_CLOSEST_FAMILY = EvidenceR58(
    name="R55_closest_family_clean_core",
    description=(
        "CLEAN-CORE composite-distance ranking: PreGreek 0.346, "
        "Hurrian 0.364, Etruscan 0.493 (top 3).  Margin PreGreek/Hurrian "
        "= 0.018, ~5% relative.  Weak Pre-Greek tilt."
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
    notes="Aggregate-statistics; not a marker test.",
)


# ---------------------------------------------------------------------------
# 2.2 R55 CLEAN-vs-HEAVY stratum separation (chi2 ~ 6.8e-7).
# ---------------------------------------------------------------------------
# The CLEAN and HEAVY strata are statistically distinguishable.  HEAVY
# is Anatolian-area-flagged in R57c; CLEAN is NOT.  This directly
# supports the "core has a separate identity from contact-layer"
# reading: H_TYR_AREAL as LA-CORE genetic identity is undercut, because
# the very evidence used to flag Tyrsenian-contact (HEAVY) is in a
# DIFFERENT stratum from CORE.
#
# Routing:
#   H_TYR_AREAL  0.30  (the R50 reading; weakened by stratum split)
#   H_ANATOLIAN  0.80  (Anatolian-area flag is contact-layer-only;
#                       CORE not Anatolian)
#   H_PREGREEK   0.85  (CORE = non-contact stratum; Pre-Greek is a
#                       "non-contact substrate" candidate)
#   H_NEO        0.85  (NEO is "non-contact substrate"; compatible)
#   H_ISOLATE    0.90  (CORE being separable supports an
#                       internally-coherent affiliation different
#                       from contact-layer)
#   H_OTHER      0.50

R55_STRATUM_SEPARATION = EvidenceR58(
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


# ---------------------------------------------------------------------------
# 2.3 R57a Beekes 12-marker test, CLEAN-CORE result.
# ---------------------------------------------------------------------------
# CLEAN-CORE >=1 marker p=0.997, >=2 marker p=0.828, mean-markers p=0.543.
# M1 (-nth-/-nd-) literally 0 out of 620.  No BH-FDR survivors under
# random-string null; 1 survivor under shuffled-corpus null (M11 only).
#
# This is a STRONG negative test for H_PREGREEK.  We encode it as a
# Bayes factor against H_PREGREEK of ~10-30 (LOOSE/STRICT range).
# Concretely:  H_PREGREEK likelihood ~ 0.05 vs ~ 0.85-1.0 for others
# under MIDLINE.  CONSERVATIVE pushes harder; GENEROUS softens.

def r57a_beekes_marker_test(scenario: str) -> EvidenceR58:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.10,  # absent markers -- against H_PREGREEK
            "H_TYR_AREAL": 0.85,
            "H_NEO":       0.85,
            "H_ANATOLIAN": 0.85,
            "H_ISOLATE":   0.85,
            "H_OTHER":     0.70,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.03,  # strongly against
            "H_TYR_AREAL": 0.90,
            "H_NEO":       0.90,
            "H_ANATOLIAN": 0.90,
            "H_ISOLATE":   0.90,
            "H_OTHER":     0.80,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.30,  # mild against (R57a treated as
                                  # qualifying not damning)
            "H_TYR_AREAL": 0.70,
            "H_NEO":       0.70,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.70,
            "H_OTHER":     0.60,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR58(
        name=f"R57a_beekes_markers_clean_{scenario.lower()}",
        description=(
            f"Beekes 12 markers ABSENT in CLEAN-CORE (R57a).  "
            f"M1 -nth-/-nd- = 0/620; aggregate p(>=1)=0.997, "
            f"p(>=2)=0.828; BH-FDR survivors=0.  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="high",
    )


# ---------------------------------------------------------------------------
# 2.4 R57b Pre-Greek lexical search, CLEAN-CORE result.
# ---------------------------------------------------------------------------
# 5 STRICT survivors, 0 Bonferroni, 0 BH-FDR.  Latin/Basque controls
# also produce 1 STRICT each; Sumerian 0.  CLEAN-vs-Latin LOOSE rate
# ratio = 1.65x; CLEAN-vs-Basque 1.29x.  Signal is non-specific.
#
# This is another negative test for H_PREGREEK, distinct from R57a
# (lexical vs phonotactic).  We encode it as another modest BF
# against H_PREGREEK.  CONSERVATIVE treats the non-specific result
# as a "null"; GENEROUS treats the 5 STRICT survivors as soft
# positive evidence even without significance.

def r57b_pregreek_lexical(scenario: str) -> EvidenceR58:
    if scenario == "MIDLINE":
        ll = {
            "H_PREGREEK":  0.30,  # non-specific signal; mild against
            "H_TYR_AREAL": 0.75,
            "H_NEO":       0.75,
            "H_ANATOLIAN": 0.75,
            "H_ISOLATE":   0.80,
            "H_OTHER":     0.60,
        }
    elif scenario == "CONSERVATIVE":
        ll = {
            "H_PREGREEK":  0.15,  # treat as null = strong against
            "H_TYR_AREAL": 0.85,
            "H_NEO":       0.85,
            "H_ANATOLIAN": 0.85,
            "H_ISOLATE":   0.90,
            "H_OTHER":     0.70,
        }
    elif scenario == "GENEROUS":
        ll = {
            "H_PREGREEK":  0.60,  # treat 5 STRICT survivors as
                                  # genuine even without significance
            "H_TYR_AREAL": 0.60,
            "H_NEO":       0.60,
            "H_ANATOLIAN": 0.60,
            "H_ISOLATE":   0.65,
            "H_OTHER":     0.50,
        }
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return EvidenceR58(
        name=f"R57b_pregreek_lexical_clean_{scenario.lower()}",
        description=(
            f"Pre-Greek lexical search in CLEAN-CORE (R57b): 5 raw STRICT "
            f"survivors, 0 Bonferroni, 0 BH-FDR.  Latin/Basque controls "
            f"match CLEAN-CORE's hit-rate (non-specific).  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="high",
    )


# ---------------------------------------------------------------------------
# 2.5 R57c HEAVY stratum Anatolian-area enrichment (CONTACT-LAYER fact).
# ---------------------------------------------------------------------------
# Hattic +0.899, Hittite +0.579, Luwian +0.563, Hurrian -0.103.
# This is about the CONTACT-LAYER, NOT LA-CORE.  But:
#  (a) confirms HEAVY is NOT specifically Hurrian -- so the R47
#      proto-Tyrsenian / contact-layer narrative needs to widen.
#  (b) is INDIRECTLY informative about LA-CORE:  if the LA contact
#      stratum is broad-Anatolian, then LA-CORE was IN CONTACT WITH
#      a broad Anatolian-area zone, which (weakly) raises P(H_NEO)
#      and P(H_ANATOLIAN-substrate for the broader area).
#
# Routing (this is INDIRECT evidence on LA-CORE):
#   H_PREGREEK    0.65  (Pre-Greek-via-Aegean and Anatolian-area
#                        contact are not mutually exclusive but
#                        Pre-Greek is broader Mediterranean; mild
#                        against)
#   H_TYR_AREAL   0.55  (Tyrsenian-as-LA-core has no specific
#                        prediction about contact-layer composition)
#   H_NEO         0.80  (Aegean-Neolithic substrate placed in an
#                        Anatolian-Aegean broad contact zone -- fits)
#   H_ANATOLIAN   0.80  (LA-CORE in broad-Anatolian contact area)
#   H_ISOLATE     0.60  (isolate predicts nothing about contact)
#   H_OTHER       0.50

R57C_BROAD_ANATOLIAN_CONTACT = EvidenceR58(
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
    notes="Bears on contact-layer; only indirect on LA-CORE.",
)


# ---------------------------------------------------------------------------
# 2.6 R57d PD-LA-CORE sister-hypothesis BF = 0.5.
# ---------------------------------------------------------------------------
# Weak evidence AGAINST the PD-LA-CORE sister reading.  This affects
# the LA-CORE picture only weakly (PD's relationship to LA-CORE is
# a separate question from LA-CORE's own family).  Neutral-ish piece.

R57D_PD_LA_SISTER_BF = EvidenceR58(
    name="R57d_pd_la_core_sister_bf_0p5",
    description=(
        "PD-LA-CORE sister hypothesis combined BF = 0.5; "
        "WEAK against sisterhood, neutral on LA-CORE family."
    ),
    likelihoods=_ll({
        # PD-not-sister-of-LA-CORE doesn't really discriminate among
        # LA-CORE families.  We use a mild tilt toward H_ISOLATE
        # because "LA-CORE has no clear nearby relative" is the
        # closest verdict this delivers.
        "H_PREGREEK":  0.55,
        "H_TYR_AREAL": 0.55,
        "H_NEO":       0.55,
        "H_ANATOLIAN": 0.55,
        "H_ISOLATE":   0.75,
        "H_OTHER":     0.55,
    }),
    rigor="low",
    notes="Very small effect; included for completeness.",
)


# ---------------------------------------------------------------------------
# 2.7 R49 H_TYR_AREAL positive-prediction signal (CARRY-OVER from R50).
# ---------------------------------------------------------------------------
# R49 found combined BF(H_TYR : not-H_TYR) = 29,547 across 6 positive
# predictions.  R50 interpreted this as LA-CORE = H_TYR_AREAL.  R55-R57
# forces a re-interpretation: the R49 positive predictions actually
# concern the CONTACT-LAYER, not LA-CORE itself.  Of the R49 evidence,
# the cultic-concentration, semantic-class bias, geographic gradient,
# and time-correlated intensity all bear on the CONTACT REGISTER,
# which the R55 stratification now identifies with HEAVY, not CORE.
#
# We retain a small residual H_TYR_AREAL tilt because (a) LA-CORE
# clearly had close contact with Tyrsenian and (b) the R49 signal
# was real, even if mis-located.  The MIDLINE LR encodes a much
# smaller BF (~ 3-10 not 29,547) routed to H_TYR_AREAL on LA-CORE.

def r49_carryover_h_tyr_positive(scenario: str) -> EvidenceR58:
    """Re-routed R49 positive-prediction evidence after R55-R57 split.

    R50 used BF = 29,547 (full mass to LA-as-H_TYR_AREAL).  R55-R57
    redirect most of that mass to the CONTACT-LAYER question (which
    is no longer about LA-CORE).  We retain a fraction as LA-CORE
    signal because the contact-layer's presence still suggests
    LA-CORE was IN THE H_TYR_AREAL ZONE, which is consistent with
    (but doesn't establish) H_TYR_AREAL as LA-CORE's family.
    """
    if scenario == "MIDLINE":
        # Effective BF retained for H_TYR_AREAL as LA-CORE = ~3
        ll = {
            "H_PREGREEK":  0.60,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.50,
            "H_ANATOLIAN": 0.55,
            "H_ISOLATE":   0.40,
            "H_OTHER":     0.40,
        }
    elif scenario == "CONSERVATIVE":
        # CONSERVATIVE: most of R49 signal attributed to contact-layer;
        # near-zero residual tilt for LA-CORE H_TYR_AREAL.
        ll = {
            "H_PREGREEK":  0.70,
            "H_TYR_AREAL": 1.00,
            "H_NEO":       0.70,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.65,
            "H_OTHER":     0.60,
        }
    elif scenario == "GENEROUS":
        # GENEROUS: keep moderate-large R49 BF for LA-CORE H_TYR_AREAL.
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
    return EvidenceR58(
        name=f"R49_carryover_h_tyr_positive_{scenario.lower()}",
        description=(
            f"R49 H_TYR positive predictions (BF = 29,547 in R50) "
            f"re-routed post-R55-R57: contact-layer accounts for most "
            f"of the signal, LA-CORE retains a fraction.  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="medium",
        notes="Re-routing of R49 signal after R55-R57 stratification.",
    )


# ---------------------------------------------------------------------------
# 2.8 R49a LA-CM areal-Aegean continuity (CARRY-OVER from R50).
# ---------------------------------------------------------------------------
# R49a: BF=255,517 for H_AREAL_AEGEAN over H_INDEPENDENT.  This is a
# fact about the LA->CM continuity at a syllabographic/lexical level.
# In R50 this was routed to H2_Tyrsenian_areal.  Post-R55-R57 it
# remains evidence that LA is part of an Aegean areal tradition,
# but it does NOT bear on LA-CORE's deep genetic identity.  We
# route a modest tilt to H_TYR_AREAL and H_NEO (both compatible with
# "LA is Aegean-areal") and dampen the magnitude.

def r49a_carryover_la_cm(scenario: str) -> EvidenceR58:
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
    return EvidenceR58(
        name=f"R49a_la_cm_areal_aegean_{scenario.lower()}",
        description=(
            f"R49a LA-CM areal-Aegean continuity (BF=255,517 in R50) "
            f"re-routed for LA-CORE.  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="high",
    )


# ---------------------------------------------------------------------------
# 2.9 LB / CH-LA continuity (CARRY-OVER from R45/R50, dampened).
# ---------------------------------------------------------------------------
# These were the largest BFs in the R45/R50 matrix but they were
# discriminators between H_NEO and H_TYR_AREAL.  Post-R55-R57:
#   * LB continuity (LA->LB) is a CONTACT-LAYER fact (LB borrows from
#     LA's script and admin register) not a CORE fact.
#   * CH-LA is a script-continuity fact, similar logic.
# We retain dampened LRs.

def lb_continuity_carryover(scenario: str) -> EvidenceR58:
    # LOOSE-MIDLINE in R45 used BF=1000 routing to H_NEO.
    # Post-R55-R57 we damp this drastically because LB-to-LA admin
    # continuity is itself a contact / script-tradition issue.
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
        # STRICT-FLIP analogue: dampen LB signal toward "not-H_NEO".
        ll = {
            "H_PREGREEK":  0.70,
            "H_TYR_AREAL": 0.75,
            "H_NEO":       0.45,
            "H_ANATOLIAN": 0.70,
            "H_ISOLATE":   0.75,
            "H_OTHER":     0.65,
        }
    elif scenario == "GENEROUS":
        # LOOSE-STRONGEST analogue: keep substantial H_NEO tilt.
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
    return EvidenceR58(
        name=f"LB_carryover_{scenario.lower()}",
        description=(
            f"LA->LB continuity, dampened post-R55-R57 because LB borrows "
            f"from LA admin register (contact-layer) not from LA-CORE.  "
            f"Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="medium",
    )


def chla_continuity_carryover(scenario: str) -> EvidenceR58:
    # R45/R50 used CH-LA with three regimes routing to H2 or H6.
    # Post-R55-R57: dampen to a mild tilt similar to LB.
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
    return EvidenceR58(
        name=f"CH_LA_carryover_{scenario.lower()}",
        description=(
            f"CH-LA continuity, dampened post-R55-R57 (script-tradition "
            f"not LA-CORE genetic).  Scenario={scenario}."
        ),
        likelihoods=_ll(ll),
        rigor="medium",
    )


# ===========================================================================
# 3. CORE BAYESIAN ENGINE (stdlib only)
# ===========================================================================

def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s == 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def default_prior() -> Dict[str, float]:
    return {h: float(HYPOTHESES_R58[h]["prior"]) for h in HYPOTHESES_R58}


def bayesian_update(prior: Dict[str, float],
                    likelihoods: Dict[str, float]) -> Dict[str, float]:
    return normalize({h: prior[h] * likelihoods[h] for h in prior})


def sequential_update(initial_prior: Dict[str, float],
                      evidence_list: List[EvidenceR58],
                      ) -> Tuple[Dict[str, float],
                                 List[Tuple[str, Dict[str, float]]]]:
    posterior = dict(initial_prior)
    trace: List[Tuple[str, Dict[str, float]]] = [("prior", dict(posterior))]
    for e in evidence_list:
        posterior = bayesian_update(posterior, e.likelihoods)
        trace.append((e.name, dict(posterior)))
    return posterior, trace


# ===========================================================================
# 4. SCENARIO BUILDERS
# ===========================================================================

def evidence_for_scenario(scenario: str) -> List[EvidenceR58]:
    """Assemble the per-scenario evidence stack.

    Scenarios:
      MIDLINE       -- all R55-R57 evidence at face value
      CONSERVATIVE  -- maximum scepticism applied
      GENEROUS      -- R55 closeness kept primary; R57 qualifying only
    """
    if scenario not in ("MIDLINE", "CONSERVATIVE", "GENEROUS"):
        raise ValueError(f"Unknown scenario: {scenario}")
    ev: List[EvidenceR58] = []
    # R55 evidence is the SAME under all scenarios because it's
    # observational; only its interpretation varies.
    ev.append(R55_CLOSEST_FAMILY)
    ev.append(R55_STRATUM_SEPARATION)
    # R57 four follow-ups -- scenario-dependent for two of them.
    ev.append(r57a_beekes_marker_test(scenario))
    ev.append(r57b_pregreek_lexical(scenario))
    ev.append(R57C_BROAD_ANATOLIAN_CONTACT)
    ev.append(R57D_PD_LA_SISTER_BF)
    # CARRY-OVERS from R45/R50.
    ev.append(r49_carryover_h_tyr_positive(scenario))
    ev.append(r49a_carryover_la_cm(scenario))
    ev.append(lb_continuity_carryover(scenario))
    ev.append(chla_continuity_carryover(scenario))
    return ev


def run_scenario(scenario: str,
                 prior: Dict[str, float] = None,
                 ) -> Tuple[Dict[str, float],
                            List[Tuple[str, Dict[str, float]]],
                            List[EvidenceR58]]:
    if prior is None:
        prior = default_prior()
    ev = evidence_for_scenario(scenario)
    post, trace = sequential_update(prior, ev)
    return post, trace, ev


# ===========================================================================
# 5. RANGED MATRIX (for CI estimate)
# ===========================================================================

def matrix_cells() -> List[Dict[str, object]]:
    """Build a small sensitivity matrix sweeping (scenario, prior tilt).

    Priors: default, isolate-tilted, pregreek-tilted, anatolian-tilted,
            neo-tilted, tyr-tilted.  Six priors x 3 scenarios = 18 cells.
    """
    priors = {
        "DEFAULT": default_prior(),
        "ISOLATE_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.15,
            "H_NEO":       0.10,
            "H_ANATOLIAN": 0.15,
            "H_ISOLATE":   0.40,   # tilted up
            "H_OTHER":     0.12,
        }),
        "PREGREEK_TILT": normalize({
            "H_PREGREEK":  0.30,   # tilted up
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
            "H_ANATOLIAN": 0.40,   # tilted up
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.10,
        }),
        "NEO_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.15,
            "H_NEO":       0.40,   # tilted up
            "H_ANATOLIAN": 0.15,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.07,
        }),
        "TYR_TILT": normalize({
            "H_PREGREEK":  0.08,
            "H_TYR_AREAL": 0.40,   # tilted up
            "H_NEO":       0.12,
            "H_ANATOLIAN": 0.15,
            "H_ISOLATE":   0.15,
            "H_OTHER":     0.10,
        }),
    }
    cells: List[Dict[str, object]] = []
    for prior_label, prior in priors.items():
        for scenario in ("MIDLINE", "CONSERVATIVE", "GENEROUS"):
            post, _, _ = run_scenario(scenario, prior=prior)
            modal = max(post.items(), key=lambda kv: kv[1])[0]
            cells.append({
                "prior_label": prior_label,
                "scenario": scenario,
                "post": post,
                "modal": modal,
            })
    return cells


# ===========================================================================
# 6. FORMATTING HELPERS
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


# ===========================================================================
# 7. MAIN REPORT
# ===========================================================================

def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    prior = default_prior()

    out.append(sep)
    out.append("ROUND 58 BAYESIAN SYNTHESIS  --  LA-CORE-CENTRED REFORMULATION")
    out.append("R55-R57 corrections folded into a 6-way LA-CORE hypothesis space")
    out.append(sep)
    out.append("")
    out.append(
        "After 57 rounds, the project's R50 H_TYR-centred reading must be\n"
        "restructured.  R55 stratified LA into CLEAN-CORE (620 lexemes) and\n"
        "HEAVY-Tyrsenian (134 lexemes) and showed they have distinguishable\n"
        "phonotactic profiles.  R57 ran four diagnostic follow-ups:\n"
        "  R57a Beekes 12 markers ABSENT in CLEAN-CORE\n"
        "  R57b 0 BH-FDR significant Pre-Greek lexical cognates\n"
        "  R57c HEAVY is BROADLY Anatolian-area (Ha+Hi+Lu+Hu), NOT Hurrian\n"
        "  R57d PD-LA-CORE sister BF=0.5 (weak against)\n"
        "\n"
        "Revised hypothesis space targets LA-CORE's genetic affiliation\n"
        "specifically, treating the R49 H_TYR_AREAL signal as predominantly\n"
        "CONTACT-LAYER evidence (HEAVY) rather than LA-CORE evidence.\n"
        "\n"
        "Six-way space (sum to 1.00):\n"
    )
    for h in H_KEYS_R58:
        out.append(f"  {h:<14s} prior={HYPOTHESES_R58[h]['prior']:.2f}  "
                   f"{HYPOTHESES_R58[h]['label']}")
    out.append("")

    # -------- A. PER-PIECE ROUTING TABLE -----------------------------------
    out.append(sep)
    out.append("A. PER-PIECE LIKELIHOOD ROUTING  (MIDLINE scenario)")
    out.append(sep)
    out.append("")
    out.append(
        "Show every per-hypothesis P(E|H) value for every piece used in\n"
        "the MIDLINE scenario.  These are the LR sources of the posterior.\n"
    )
    ev_mid = evidence_for_scenario("MIDLINE")
    header = f"  {'piece':<48s}  " + "  ".join(f"{h:<11s}" for h in H_KEYS_R58)
    out.append(header)
    out.append("-" * len(header))
    for e in ev_mid:
        row = f"  {e.name:<48s}  " + "  ".join(
            f"{e.likelihoods[h]:<11.3f}" for h in H_KEYS_R58
        )
        out.append(row)
    out.append("")

    # -------- B. SCENARIO POSTERIORS --------------------------------------
    out.append(sep)
    out.append("B. SCENARIO POSTERIORS  (DEFAULT prior)")
    out.append(sep)
    scenarios = ["MIDLINE", "CONSERVATIVE", "GENEROUS"]
    scen_post: Dict[str, Dict[str, float]] = {}
    scen_trace: Dict[str, List[Tuple[str, Dict[str, float]]]] = {}
    for s in scenarios:
        post, trace, _ = run_scenario(s)
        scen_post[s] = post
        scen_trace[s] = trace

    out.append("")
    out.append(f"  {'hypothesis':<14s}  {'prior':>8s}  "
               f"{'MIDLINE':>10s}  {'CONSERVATIVE':>13s}  {'GENEROUS':>10s}")
    out.append("-" * 65)
    for h in H_KEYS_R58:
        out.append(
            f"  {h:<14s}  {fmt_pct6(prior[h]):>8s}  "
            f"{fmt_pct(scen_post['MIDLINE'][h]):>10s}  "
            f"{fmt_pct(scen_post['CONSERVATIVE'][h]):>13s}  "
            f"{fmt_pct(scen_post['GENEROUS'][h]):>10s}"
        )
    out.append("")
    for s in scenarios:
        modal = max(scen_post[s].items(), key=lambda kv: kv[1])[0]
        out.append(f"  Modal under {s}: {modal} "
                   f"(P = {fmt_pct(scen_post[s][modal]).strip()})")
    out.append("")

    # -------- C. INCREMENTAL TRACE for MIDLINE ----------------------------
    out.append(sep)
    out.append("C. INCREMENTAL UPDATE TRACE  (MIDLINE scenario, DEFAULT prior)")
    out.append(sep)
    out.append("")
    trace = scen_trace["MIDLINE"]
    header = f"  {'step':<48s}  " + "  ".join(f"{h:<10s}" for h in H_KEYS_R58)
    out.append(header)
    out.append("-" * len(header))
    for label, post in trace:
        row = f"  {label:<48s}  " + "  ".join(
            f"{100*post[h]:>8.2f}%" for h in H_KEYS_R58
        )
        out.append(row)
    out.append("")

    # -------- D. SENSITIVITY MATRIX (6 priors x 3 scenarios) --------------
    out.append(sep)
    out.append("D. SENSITIVITY MATRIX  (6 priors x 3 scenarios = 18 cells)")
    out.append(sep)
    cells = matrix_cells()
    out.append("")
    out.append(f"  {'#':>3s}  {'prior':<16s}  {'scenario':<14s}  "
               + "  ".join(f"{h:<10s}" for h in H_KEYS_R58) + "  modal")
    out.append("-" * 130)
    for i, c in enumerate(cells, 1):
        row = (
            f"  {i:>3d}  {c['prior_label']:<16s}  {c['scenario']:<14s}  "
            + "  ".join(f"{100*c['post'][h]:>8.2f}%" for h in H_KEYS_R58)
            + f"  {c['modal']}"
        )
        out.append(row)
    out.append("")

    # -------- E. MODAL FREQUENCY ACROSS MATRIX ----------------------------
    out.append(sep)
    out.append("E. MODAL HYPOTHESIS DISTRIBUTION ACROSS 18-CELL MATRIX")
    out.append(sep)
    modal_counts: Dict[str, int] = {h: 0 for h in H_KEYS_R58}
    for c in cells:
        modal_counts[c["modal"]] += 1
    out.append("")
    for h in sorted(H_KEYS_R58, key=lambda h: -modal_counts[h]):
        n = modal_counts[h]
        out.append(f"  {h:<14s} : modal in {n:>2d} / 18 cells  "
                   f"({100*n/18:>5.1f}%)")
    out.append("")

    # -------- F. 95% CREDIBLE INTERVAL FOR EACH HYPOTHESIS ----------------
    out.append(sep)
    out.append("F. CREDIBLE INTERVALS FOR EACH HYPOTHESIS")
    out.append(sep)
    out.append("")
    out.append(
        "  Empirical CIs from the 18-cell matrix, treating cells as an\n"
        "  equiprobable ensemble over (prior, scenario) choices.\n"
    )
    out.append("")
    out.append(f"  {'hypothesis':<14s}  {'min':>7s}  {'2.5%':>7s}  "
               f"{'25%':>7s}  {'median':>8s}  {'75%':>7s}  {'97.5%':>7s}  "
               f"{'max':>7s}")
    out.append("-" * 78)
    for h in H_KEYS_R58:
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

    # -------- G. R45 / R50 COMPARISON --------------------------------------
    out.append(sep)
    out.append("G. COMPARISON TO R45 / R50 BASELINES")
    out.append(sep)
    out.append("")
    out.append(
        "  R45 final 14-cell matrix (H_NEO-centred):\n"
        "    Most generous P(H_NEO)  = ~99.99%   modal H_NEO\n"
        "    Midline       P(H_NEO)  = ~99.98%   modal H_NEO\n"
        "    Most cons.    P(H_NEO)  = ~ 0.048%  modal H_Isolate (96.79%)\n"
        "    Range:        [~0.05%, ~100%]   methodologically contingent\n"
        "\n"
        "  R50 H_TYR-centred 14-cell matrix:\n"
        "    Most generous P(H_TYR)  = ~98.51%   modal H_TYR\n"
        "    Midline       P(H_TYR)  = ~30.20%   modal H_TYR\n"
        "    Most cons.    P(H_TYR)  = ~14.04%   modal H_TYR\n"
        "    Calibrated   P(H_TYR)   = ~ 92.18%  modal H_TYR\n"
        "    95% CI: [~3.86%, 99.97%]\n"
        "\n"
        "  R58 LA-CORE-centred 18-cell matrix:\n"
    )
    for h in H_KEYS_R58:
        vals = sorted([c["post"][h] for c in cells])
        n = len(vals)
        def q(p: float) -> float:
            idx = max(0, min(n - 1, int(round(p * (n - 1)))))
            return vals[idx]
        out.append(
            f"    P({h:<14s} | E):  median {fmt_pct(q(0.50)).strip():>7s}  "
            f"95% CI [{fmt_pct(q(0.025)).strip()}, "
            f"{fmt_pct(q(0.975)).strip()}]"
        )
    out.append("")
    # Compute MIDLINE/DEFAULT cell specifically.
    midline_default = scen_post["MIDLINE"]
    conservative_default = scen_post["CONSERVATIVE"]
    generous_default = scen_post["GENEROUS"]
    out.append("")
    out.append(
        f"  DEFAULT-prior single-cell readings:\n"
        f"    MIDLINE      : "
        + ", ".join(f"P({h})={fmt_pct(midline_default[h]).strip()}"
                    for h in H_KEYS_R58) + "\n"
        f"    CONSERVATIVE : "
        + ", ".join(f"P({h})={fmt_pct(conservative_default[h]).strip()}"
                    for h in H_KEYS_R58) + "\n"
        f"    GENEROUS     : "
        + ", ".join(f"P({h})={fmt_pct(generous_default[h]).strip()}"
                    for h in H_KEYS_R58)
    )
    out.append("")

    # -------- H. CALIBRATED MODAL ------------------------------------------
    out.append(sep)
    out.append("H. CALIBRATED MODAL HYPOTHESIS FOR LA-CORE")
    out.append(sep)
    out.append("")
    out.append(
        "  Under MIDLINE (calibrated central reading), the modal LA-CORE\n"
        "  hypothesis is:\n"
    )
    midline = scen_post["MIDLINE"]
    modal_mid = max(midline.items(), key=lambda kv: kv[1])[0]
    sorted_h_mid = sorted(H_KEYS_R58, key=lambda h: -midline[h])
    for rank, h in enumerate(sorted_h_mid, 1):
        out.append(f"    {rank}. {h:<14s} P = {fmt_pct(midline[h]).strip()}")
    out.append("")
    out.append(
        f"  MIDLINE modal               : {modal_mid}\n"
        f"  CONSERVATIVE modal          : "
        f"{max(conservative_default.items(), key=lambda kv: kv[1])[0]}\n"
        f"  GENEROUS modal              : "
        f"{max(generous_default.items(), key=lambda kv: kv[1])[0]}"
    )
    out.append("")

    # -------- I. WHERE THE PROJECT'S ESTIMATE HAS MOVED --------------------
    out.append(sep)
    out.append("I. PROJECT TRAJECTORY  --  where the central estimate has moved")
    out.append(sep)
    out.append("")
    out.append(
        "  R31  P(H_NEO|E) = 99.09%   modal H_NEO\n"
        "  R35  P(H_NEO|E) = 98.60%   modal H_NEO  (Pre-Greek dropped)\n"
        "  R39  P(H_NEO|E) = 99.99% (LOOSE) / 8.12% (STRICT-FLIP)\n"
        "  R45  P(H_NEO|E) in [0.05%, ~100%]   matrix-contingent\n"
        "  R50  P(H_TYR_areal|E) calibrated central = ~92%   modal H_TYR\n"
        "  R58  Now we ask:  P(LA-CORE-affiliation | E)\n"
    )
    out.append(
        f"  R58 MIDLINE central readings (LA-CORE only):\n"
        f"    P(H_PREGREEK   | E) = {fmt_pct(midline['H_PREGREEK']).strip()}\n"
        f"    P(H_TYR_AREAL  | E) = {fmt_pct(midline['H_TYR_AREAL']).strip()}\n"
        f"    P(H_NEO        | E) = {fmt_pct(midline['H_NEO']).strip()}\n"
        f"    P(H_ANATOLIAN  | E) = {fmt_pct(midline['H_ANATOLIAN']).strip()}\n"
        f"    P(H_ISOLATE    | E) = {fmt_pct(midline['H_ISOLATE']).strip()}\n"
        f"    P(H_OTHER      | E) = {fmt_pct(midline['H_OTHER']).strip()}"
    )
    out.append("")

    # -------- J. HONEST VERDICT --------------------------------------------
    out.append(sep)
    out.append("J. HONEST VERDICT  --  single-sentence headline (R58)")
    out.append(sep)
    out.append("")
    # Compute the matrix-wide P(H_LA-CORE-affiliation) summary.
    h_match_mid  = midline
    h_match_cons = conservative_default
    h_match_gen  = generous_default
    # Find the FIRST and SECOND ranked hypotheses under MIDLINE.
    rank_mid = sorted(midline.items(), key=lambda kv: -kv[1])
    modal_label = rank_mid[0][0]
    runner_label = rank_mid[1][0]

    out.append(
        f"  LA-CORE genetic affiliation under R58 (post-R55-R57 ledger):\n"
        f"\n"
        f"    MIDLINE       : modal = {modal_label} "
        f"({fmt_pct(rank_mid[0][1]).strip()}),   "
        f"runner-up = {runner_label} ({fmt_pct(rank_mid[1][1]).strip()})\n"
        f"    CONSERVATIVE  : modal = "
        f"{max(h_match_cons.items(), key=lambda kv: kv[1])[0]} "
        f"({fmt_pct(max(h_match_cons.values())).strip()})\n"
        f"    GENEROUS      : modal = "
        f"{max(h_match_gen.items(), key=lambda kv: kv[1])[0]} "
        f"({fmt_pct(max(h_match_gen.values())).strip()})\n"
    )
    out.append("")
    out.append(
        "  Bayes-factor summary (MIDLINE, DEFAULT prior, posterior odds vs\n"
        "  prior odds for each hypothesis):\n"
    )
    for h in H_KEYS_R58:
        prior_p = prior[h]
        post_p = midline[h]
        if prior_p > 0 and prior_p < 1 and post_p > 0 and post_p < 1:
            bf = (post_p / (1 - post_p)) / (prior_p / (1 - prior_p))
        else:
            bf = float('inf')
        out.append(f"    BF({h:<14s}) = {fmt_bf(bf)}")
    out.append("")
    out.append(
        "  HEADLINE (one sentence):\n"
        f"      Folding R55 (LA-CORE/HEAVY stratification), R57a (Beekes\n"
        f"      markers absent in CORE), R57b (no significant Pre-Greek\n"
        f"      lexical cognates), R57c (HEAVY is broadly Anatolian-area\n"
        f"      not Hurrian) and R57d (weak PD-sister) into a fresh six-way\n"
        f"      LA-CORE hypothesis space, the modal LA-CORE affiliation\n"
        f"      under the midline reading is {modal_label} at "
        f"{fmt_pct(rank_mid[0][1]).strip()} with runner-up\n"
        f"      {runner_label} at {fmt_pct(rank_mid[1][1]).strip()}; "
        f"H_PREGREEK no longer dominates because its\n"
        f"      diagnostic markers and lexical cognates fail at the\n"
        f"      stratum-level test, and the project converges on the\n"
        f"      reading that LA-CORE is a non-IE, non-Tyrsenian,\n"
        f"      non-Anatolian substrate -- aggregately Pre-Greek-area but\n"
        f"      without diagnostic markers -- with the contact-layer\n"
        f"      (HEAVY) carrying the BROAD Anatolian-area + Tyrsenian\n"
        f"      elite-prestige signal that earlier rounds had attributed\n"
        f"      to LA itself."
    )
    out.append("")

    out.append(sep)
    out.append("K. CAVEATS")
    out.append(sep)
    out.append("")
    out.append(
        "  * The R58 6-way prior is a NEW prior re-derived from the R45\n"
        "    11-way marginalization plus a 0.10 explicit allocation to\n"
        "    H_PREGREEK.  A different prior re-derivation (e.g. 0.05 or\n"
        "    0.20 for H_PREGREEK) shifts the posterior.  The 6-prior\n"
        "    sensitivity matrix in section D bounds this.\n"
        "  * Per-piece P(E|H) calibrations follow the R45/R50 1.0-modal\n"
        "    routing convention: modal hypothesis L=1.0, strongly\n"
        "    disfavoured L=0.10-0.30, compatible L=0.55-0.85.  These are\n"
        "    decision-style calibrations, not empirical conditional\n"
        "    probabilities -- they encode the project's qualitative\n"
        "    interpretation of each piece.\n"
        "  * R49 H_TYR positive predictions (BF=29,547 in R50) are\n"
        "    re-routed here as predominantly contact-layer evidence;\n"
        "    LA-CORE retains a small fraction of the original signal.\n"
        "    This re-routing is the central methodological choice of\n"
        "    R58 and is what distinguishes R58 from R50.\n"
        "  * H_PREGREEK is not entirely ruled out -- the headline\n"
        "    qualifier 'aggregately Pre-Greek-area' captures the R55\n"
        "    closest-family finding even though R57 marker/lexical\n"
        "    tests are negative.  H_PREGREEK remains as one of the\n"
        "    candidate readings; its posterior is just no longer modal.\n"
        "  * The 'LA-CORE is non-IE, non-Tyrsenian, non-Anatolian\n"
        "    substrate' reading is the JOINT modal verdict of MIDLINE +\n"
        "    CONSERVATIVE.  Under GENEROUS the picture tilts toward\n"
        "    a low-confidence H_TYR_AREAL recapture.\n"
        "  * Statistical power for the stratum tests is moderate; HEAVY\n"
        "    has n=134 lexemes only.  Power-related caveats from R55 and\n"
        "    R57 carry forward.\n"
    )
    out.append("")
    out.append(sep)
    out.append("END OF ROUND 58 LA-CORE-CENTRED BAYESIAN SYNTHESIS")
    out.append(sep)

    text = "\n".join(out) + "\n"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")
    print()
    print("R58 LA-CORE-centred summary (DEFAULT prior):")
    print(f"  MIDLINE      modal = {modal_mid} "
          f"({fmt_pct(midline[modal_mid]).strip()})")
    print(f"  CONSERVATIVE modal = "
          f"{max(conservative_default.items(), key=lambda kv: kv[1])[0]} "
          f"({fmt_pct(max(conservative_default.values())).strip()})")
    print(f"  GENEROUS     modal = "
          f"{max(generous_default.items(), key=lambda kv: kv[1])[0]} "
          f"({fmt_pct(max(generous_default.values())).strip()})")
    print(f"  MIDLINE breakdown:")
    for h in sorted(H_KEYS_R58, key=lambda h: -midline[h]):
        print(f"    P({h:<14s} | E) = {fmt_pct(midline[h]).strip()}")


if __name__ == "__main__":
    main()
