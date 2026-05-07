"""
FINAL FORMAL BAYESIAN SYNTHESIS -- Linear A phylogenetic affiliation
====================================================================

Round 25 (bayesian_family_inference.py)        : H2_Tyrsenian_areal ~94.26%
Round 28 (anatolian_bayesian_revalidation.py)  : H2_Tyrsenian_areal ~97.21%,
                                                  H7_Anatolian_substrate refuted
Round 30 (neolithic_substrate_test.py)         : H_NEO 100% (HEURISTIC log-ledger,
                                                  NOT a formal Bayesian computation)

This script supplies the missing piece: the FINAL FORMAL Bayesian synthesis.
We unify all candidate hypotheses across the project (10 specific Hs +
H_other for residual mass), assign principled priors, calibrate likelihoods
against ~25 evidence pieces drawn from every round (R20-R30), and run the
Kolmogorov sequential update with full sensitivity analysis.

The KEY question this analysis settles:
    Under formal Bayesian treatment (not heuristic log-weighted scoring),
    does H9_Anatolian_Neolithic_substrate (Round 30's H_NEO) outperform
    H2_Tyrsenian_areal (Round 25/28's modal posterior)?

A second question is the relationship between H2 and H9: are they competing
or hierarchical (H9 SUBSUMING H2 as collateral branch of the same Neolithic
substrate)?

Methodology
-----------
- 11-way discrete categorical:
   H1  Tyrsenian-genetic
   H2  Tyrsenian-areal
   H3  Anatolian-IE (Hittite/Luwian)
   H4  Hurro-Urartian
   H5  Semitic
   H6  Isolate
   H7  Anatolian-substrate (pre-Hittite, Hattic-related)
   H8  Hattic-genetic
   H9  Anatolian-Neolithic substrate (H_NEO, Round 30)
   H10 Vasconic (Vennemann)
   H11 H_other (residual: any unspecified family)
- Priors calibrated per task spec, normalised to 1.
- Likelihoods on Round-25's [0.05, 1.00] scale where 1.00 = expected,
  0.50 = plausible, 0.20 = surprising, 0.05 = near-falsified.
- Sequential Bayesian update: P(H|E_1..E_n) ~ P(H) * prod_k P(E_k | H).
- Cross-checked via log-marginal-likelihood softmax; the two methods agree
  up to floating-point error.
- Sensitivity analyses:
    - Five alternative prior sets (uniform, H9-friendly, H2-friendly,
      isolate-dominant, sceptical).
    - Jackknife (leave-one-out) over all 25 evidence pieces.
    - Recency weighting (newer evidence weighted up to 2x).
    - H9 vs H2 head-to-head (posterior odds, Bayes factor, "comparable"
      bands).
    - Hierarchical mixture model: H9 as parent of {H2, H7, H8, H10}
      (does collapsing siblings change the modal H?).

References
----------
- Bouckaert et al. 2014 Science 337
- Greenhill, Currie, Gray 2009 PRSB 276
- Robbeets & Bouckaert 2018 J Lang Evol
- Murawaki 2017 IJCNLP; Jaeger 2018 Sci Data 5
- Hofmanova et al. 2016 PNAS
- Lazaridis et al. 2017 Nature; Mathieson et al. 2018 Nature
- Tomkins 2008/2014 (Cretan EN-FN continuity)
- Beekes 2003, 2014 (Pre-Greek substrate)
- Soysal 2004 Hattischer Wortschatz
- Yakubovich 2010 Sociolinguistics of Luwian
- Rix 1998 Proto-Tyrrhenian
- Vennemann 2003 Europa Vasconica
- Renfrew 1987 Archaeology and Language
- Krahe 1964 Old European Hydronymy

Output
------
E:/OneDrive/Coding/LinA/analysis/final_bayesian_synthesis_results.txt
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

OUT = "E:/OneDrive/Coding/LinA/analysis/final_bayesian_synthesis_results.txt"


# ---------------------------------------------------------------------------
# 1. ELEVEN HYPOTHESES (ten specific + residual)
# ---------------------------------------------------------------------------
# The user supplied raw priors (sum = 1.00):
#   H1=.05  H2=.15  H3=.05  H4=.05  H5=.02
#   H6=.20  H7=.10  H8=.02  H9=.20  H10=.05  H_other=.11
# These already sum to 1.00 -- we accept them as the canonical prior.

HYPOTHESES: Dict[str, Dict[str, object]] = {
    "H1_Tyrsenian_genetic": {
        "label": "Tyrsenian (genetic descent: Minoan -> Eteocretan -> Lemnian/Etruscan)",
        "prior": 0.05,
    },
    "H2_Tyrsenian_areal": {
        "label": "Tyrsenian-type areal (Bronze-Age Mediterranean Sprachbund)",
        "prior": 0.15,
    },
    "H3_Anatolian_IE": {
        "label": "Anatolian Indo-European (Hittite/Luwian sister)",
        "prior": 0.05,
    },
    "H4_Hurro_Urartian": {
        "label": "Hurro-Urartian (Speiser/Furnee)",
        "prior": 0.05,
    },
    "H5_Semitic": {
        "label": "Semitic (Gordon 1966)",
        "prior": 0.02,
    },
    "H6_Isolate": {
        "label": "Pure language isolate (no surviving relatives)",
        "prior": 0.20,
    },
    "H7_Anatolian_substrate": {
        "label": "Anatolian-substrate (pre-Hittite, possibly Hattic-related)",
        "prior": 0.10,
    },
    "H8_Hattic_genetic": {
        "label": "Hattic-genetic (Hattic direct sister)",
        "prior": 0.02,
    },
    "H9_Anatolian_Neolithic": {
        "label": "Anatolian-Neolithic substrate (H_NEO, Round 30; ~7000-BCE source)",
        "prior": 0.20,
    },
    "H10_Vasconic": {
        "label": "Vasconic (Vennemann 2003 western-Mediterranean Basque-relative)",
        "prior": 0.05,
    },
    "H_other": {
        "label": "Residual: any other unspecified affiliation",
        "prior": 0.11,
    },
}

_PSUM = sum(float(h["prior"]) for h in HYPOTHESES.values())
assert abs(_PSUM - 1.0) < 1e-9, f"Priors do not sum to 1: {_PSUM}"

H_KEYS: List[str] = list(HYPOTHESES.keys())
SHORT: Dict[str, str] = {h: h.split("_", 1)[0] for h in H_KEYS}
SHORT["H_other"] = "Hoth"


# ---------------------------------------------------------------------------
# 2. EVIDENCE LIKELIHOODS  P(E | H)
# ---------------------------------------------------------------------------
# Calibration convention (Round 25 scale):
#   1.00 = expected  0.50 = plausible/neutral  0.20 = surprising
#   0.10 = strongly disfavoured  0.05 = near-falsified
# Provenance points to the analysis script that produced the underlying
# observation, so this file is auditable end-to-end.

@dataclass
class Evidence:
    name: str
    description: str
    provenance: str
    rigor: str  # "high", "medium", "low"
    round: int  # which round produced this finding (used for recency weighting)
    likelihoods: Dict[str, float]
    note: str = ""


EVIDENCE: List[Evidence] = [
    # ===== ROUND-25 CORE EVIDENCE (12 items) =================================
    Evidence(
        name="vowel_distribution",
        description=(
            "Skewed vowel distribution (a~40%, i~25%, u~13%, e~12%, o~6%); "
            "/o/ markedly under-represented relative to a balanced 5-vowel."
        ),
        provenance="b_statistical_profile.py, summary_statistics.py",
        rigor="high",
        round=20,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.20,
            "H4_Hurro_Urartian": 0.70,
            "H5_Semitic": 0.60,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.85,
            "H8_Hattic_genetic": 0.85,
            "H9_Anatolian_Neolithic": 0.80,
            "H10_Vasconic": 0.70,
            "H_other": 0.50,
        },
        note=(
            "Etruscan /a,e,i,u/ classically; Hattic /a,e,i,u/+weak /o/; "
            "Pre-Greek same skew (Beekes); Basque has a balanced 5-vowel "
            "system, partial fit. H1/H2/H7/H8 strong fit; H9 fits via "
            "Aegean substrate continuity; H3 (IE balanced 5-vowel) fits "
            "poorly."
        ),
    ),
    Evidence(
        name="single_stop_series",
        description="No graphic distinction voiced/voiceless or aspirated stops.",
        provenance="b_statistical_profile.py, etruscan_comparison.py",
        rigor="high",
        round=20,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.90,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.60,
            "H5_Semitic": 0.20,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.55,
            "H8_Hattic_genetic": 0.45,
            "H9_Anatolian_Neolithic": 0.70,
            "H10_Vasconic": 0.55,
            "H_other": 0.50,
        },
        note=(
            "Hattic itself shows fortis/lenis stop contrast in cuneiform "
            "(Soysal 2004:27ff): H8 takes a hit. H9's Aegean-Neolithic "
            "substrate is reconstructed open-syllable + simple stop "
            "system; moderate-strong fit."
        ),
    ),
    Evidence(
        name="agglutinative_5case",
        description=(
            "Five-case agglutinative system (-SI, -TI, -NA, -RU, -KE/null), "
            "stem-then-suffix concatenation; no fusion, no ablaut."
        ),
        provenance="prefix_paradigm.py, build_grammar.py",
        rigor="medium",
        round=21,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.80,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.85,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.35,
            "H8_Hattic_genetic": 0.20,  # Hattic agglutinative but PREFIX
            "H9_Anatolian_Neolithic": 0.65,
            "H10_Vasconic": 0.85,  # Basque agglutinative + suffixing
            "H_other": 0.50,
        },
        note=(
            "Hattic agglutinative but PREFIX-dominant: H7/H8 penalised on "
            "suffixing typology. Basque agglutinative + suffixing -> H10 "
            "fits well. H9 must allow suffix-shift in Cretan branch; "
            "moderate fit."
        ),
    ),
    Evidence(
        name="si_ti_alternation",
        description=(
            "-SI/-TI suffix alternation tracking Etruscan pertinentive vs "
            "locative; Form-A/Form-B paradigm matches Etruscan dedicatory."
        ),
        provenance="re_suffix_analysis.py, pertinentive_network.py",
        rigor="high",
        round=22,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.95,
            "H2_Tyrsenian_areal": 0.70,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.30,
            "H7_Anatolian_substrate": 0.20,
            "H8_Hattic_genetic": 0.10,
            "H9_Anatolian_Neolithic": 0.45,
            "H10_Vasconic": 0.15,
            "H_other": 0.30,
        },
        note=(
            "Highly Tyrsenian-shaped match. H9 reads it as inheritance "
            "from common Neolithic substrate -- moderate prediction. "
            "H10 (Basque) has -k locative & -kin instrumental, no clean "
            "match."
        ),
    ),
    Evidence(
        name="etruscan_lexical_24_of_88",
        description="24/88 Etruscan-cognate candidates above-chance (p<0.05).",
        provenance="etruscan_full_sweep.py, significance_testing.py",
        rigor="medium",
        round=22,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.40,
            "H2_Tyrsenian_areal": 0.75,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.20,
            "H7_Anatolian_substrate": 0.55,
            "H8_Hattic_genetic": 0.25,
            "H9_Anatolian_Neolithic": 0.65,
            "H10_Vasconic": 0.15,
            "H_other": 0.30,
        },
        note=(
            "27% match-rate is signal but not deep cognacy. H2 (areal) and "
            "H9 (collateral via Neolithic source) both predict it; H1 "
            "expects MORE."
        ),
    ),
    Evidence(
        name="ml_classifier_round22",
        description=(
            "Decision-tree 18-feature classifier: LA 90.2% Tyrsenian, "
            "6.1% HU, residual IE/Sem/iso."
        ),
        provenance="ml_family_classifier.py",
        rigor="medium",
        round=22,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.06,
            "H4_Hurro_Urartian": 0.06,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.30,
            "H7_Anatolian_substrate": 0.45,
            "H8_Hattic_genetic": 0.15,
            "H9_Anatolian_Neolithic": 0.75,
            "H10_Vasconic": 0.20,
            "H_other": 0.30,
        },
        note=(
            "Classifier separates typology only -> can't distinguish H1/H2 "
            "but can rule against H3/H4/H5/H8. H9 reads typological "
            "Tyrsenian-shape as evidence of common Aegean substrate."
        ),
    ),
    Evidence(
        name="swadesh_zero_match",
        description=(
            "0 of 149 Swadesh-100 multi-sign forms match Etruscan/Hittite/"
            "Hurrian/Akkadian basic vocabulary."
        ),
        provenance="swadesh_comparison.py",
        rigor="high",
        round=23,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.10,
            "H2_Tyrsenian_areal": 0.50,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.85,
            "H7_Anatolian_substrate": 0.55,
            "H8_Hattic_genetic": 0.40,  # Hattic Swadesh under-attested anyway
            "H9_Anatolian_Neolithic": 0.95,  # 7000-yr depth predicts zero
            "H10_Vasconic": 0.40,  # Basque-LA was tested
            "H_other": 0.50,
        },
        note=(
            "Gold-standard Greenhill-Bouckaert test. 0/149 is near-falsifying "
            "for any genetic affiliation at <4000-yr depth. STRONGEST "
            "evidence for H9 (predicts deep replacement) and H6 (isolate)."
        ),
    ),
    Evidence(
        name="sasara_anatolian_cult",
        description=(
            "SA-SA-RA(-ME) matches Anatolian-Luwian ishasara 'Lady' in cult "
            "contexts; appears as religious title on libation tables."
        ),
        provenance="sasara_investigation.py, c_libation_formula.py",
        rigor="medium",
        round=23,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.50,
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.25,
            "H6_Isolate": 0.40,
            "H7_Anatolian_substrate": 0.85,
            "H8_Hattic_genetic": 0.70,
            "H9_Anatolian_Neolithic": 0.85,
            "H10_Vasconic": 0.20,
            "H_other": 0.40,
        },
        note=(
            "Pan-Anatolian areal cult term -> high under any Anatolian-"
            "linked H (H3/H7/H8/H9). H9 reads as inheritance from common "
            "Neolithic substrate continuum."
        ),
    ),
    Evidence(
        name="phaistos_sign_02_initial",
        description=(
            "Phaistos disc sign #02 word-initial preference p=2e-14 "
            "(Bonferroni-corrected); morphological-marker behaviour."
        ),
        provenance="phaistos_disc_deep.py",
        rigor="high",
        round=24,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.40,
            "H4_Hurro_Urartian": 0.65,
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.75,
            "H8_Hattic_genetic": 0.85,  # Hattic prefix-dominant
            "H9_Anatolian_Neolithic": 0.60,
            "H10_Vasconic": 0.45,
            "H_other": 0.50,
        },
        note=(
            "Word-initial morpheme is Hattic-shaped (prefixes du-, te-, "
            "le-). PD's relation to LA itself uncertain; we down-weight."
        ),
    ),
    Evidence(
        name="etruscan_deities_absent",
        description=(
            "No Etruscan deity names (Tinia, Uni, Turan, Menrva, Aita, "
            "Sethlans) anywhere in LA corpus."
        ),
        provenance="etruscan_full_sweep.py, semantic_fields.py",
        rigor="high",
        round=24,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.15,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.85,
            "H5_Semitic": 0.85,
            "H6_Isolate": 0.85,
            "H7_Anatolian_substrate": 0.75,
            "H8_Hattic_genetic": 0.85,
            "H9_Anatolian_Neolithic": 0.85,  # Etruscan pantheon post-1200 BCE
            "H10_Vasconic": 0.85,
            "H_other": 0.80,
        },
        note=(
            "Etruscan pantheon is post-Bronze-Age innovation -> their "
            "absence in LA (1700-1450 BCE) is expected under everything "
            "except H1 (genetic Tyrsenian)."
        ),
    ),
    Evidence(
        name="hurrian_numbers_6of10_absent",
        description=(
            "6/10 Hurrian core numerals (kig, šin, kig-kig, tumna, nariya, "
            "šeše, šinti, tamri, kira, emani) absent from LA corpus."
        ),
        provenance="hurrian_lexical_search.py, number_words.py",
        rigor="high",
        round=24,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.85,
            "H6_Isolate": 0.85,
            "H7_Anatolian_substrate": 0.85,
            "H8_Hattic_genetic": 0.85,
            "H9_Anatolian_Neolithic": 0.85,
            "H10_Vasconic": 0.85,
            "H_other": 0.80,
        },
        note=(
            "Numerals are extremely conservative; their absence is direct "
            "refutation of Hurrian phylogeny only."
        ),
    ),
    Evidence(
        name="ke_marker_only_7_to_12",
        description=(
            "-KE marker (past/aspectual) appears ONLY on stems 7-12 syllables; "
            "consistent with verbal morphology on derived stems."
        ),
        provenance="re_suffix_analysis.py, verb_identification.py",
        rigor="medium",
        round=24,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.80,
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.30,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.20,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.25,  # Hattic du-(prefix) past
            "H8_Hattic_genetic": 0.10,
            "H9_Anatolian_Neolithic": 0.55,
            "H10_Vasconic": 0.55,
            "H_other": 0.50,
        },
        note=(
            "Etruscan past -ce (mulvanice, turuce) is direct match. Hattic "
            "marks past by PREFIX -> H8/H7 penalised."
        ),
    ),

    # ===== ROUND 26 SOUND CORRESPONDENCES + DIVERGENCE DATING ===============
    Evidence(
        name="sound_correspondences_fail",
        description=(
            "Round 26 systematic regular-correspondence test FAILS across all "
            "candidate sister lineages (Tyrsenian, Anatolian-IE, Hurro-Urartian, "
            "Hattic). No regular phonological correspondences detected."
        ),
        provenance="sound_correspondences_test.py",
        rigor="high",
        round=26,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.10,  # genetic Tyrsenian PREDICTS rules
            "H2_Tyrsenian_areal": 0.65,    # areal contact need not give rules
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.85,
            "H7_Anatolian_substrate": 0.55,
            "H8_Hattic_genetic": 0.10,
            "H9_Anatolian_Neolithic": 0.95,  # 7000-yr depth erases rules
            "H10_Vasconic": 0.30,
            "H_other": 0.50,
        },
        note=(
            "Rule failure is the diagnostic signature of (a) no relation, "
            "(b) deep relation past method's resolution. H9 predicts (b); "
            "H1/H8 predict (a) and so are penalised."
        ),
    ),
    Evidence(
        name="divergence_dating_7500_to_25000_ya",
        description=(
            "Round 26 Bayesian divergence dating: posterior median 18-20 kya "
            "(95% HPD [11k, 25k]); even Tyrsenian-only n=55 sample gives 95% "
            "lower bound 5.3-7.3 kya. Common ancestor MUST predate any "
            "plausible Bronze-Age contact era."
        ),
        provenance="divergence_dating.py",
        rigor="medium",
        round=26,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.10,
            "H2_Tyrsenian_areal": 0.35,  # Bronze Age contact <4 kya
            "H3_Anatolian_IE": 0.10,     # Anatolian IE coheres ~5 kya
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.65,
            "H7_Anatolian_substrate": 0.45,
            "H8_Hattic_genetic": 0.20,
            "H9_Anatolian_Neolithic": 0.95,  # exactly Aegean Neolithic 9kya
            "H10_Vasconic": 0.55,            # Vasconic could be deep
            "H_other": 0.50,
        },
        note=(
            "STRONGEST single piece of evidence for H9. Glottochronology "
            "lower bound on common-ancestor age aligns precisely with the "
            "Aegean Neolithic source population's age (Hofmanova et al.)."
        ),
    ),

    # ===== ROUND 27-28 ANATOLIAN-SUBSTRATE EVIDENCE ==========================
    Evidence(
        name="prgreek_anatolian_22pct_v_opaque_17pct",
        description=(
            "Anatolian-tagged Pre-Greek lemmas hit LA at 22.4% (11/49) vs "
            "Opaque-Aegean 17.4% (4/23). A/O ratio 1.29; Fisher exact p~0.62."
        ),
        provenance="anatolian_substrate_test.py",
        rigor="medium",
        round=27,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.45,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.55,
            "H4_Hurro_Urartian": 0.45,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.40,
            "H7_Anatolian_substrate": 0.85,
            "H8_Hattic_genetic": 0.75,
            "H9_Anatolian_Neolithic": 0.85,  # explicitly predicted
            "H10_Vasconic": 0.20,
            "H_other": 0.40,
        },
        note=(
            "Direction supports H7/H9 but ratio is small. Underpowered "
            "(Fisher p~0.62)."
        ),
    ),
    Evidence(
        name="hattic_three_exact_hits",
        description=(
            "3/19 Hattic vocabulary items produce exact LA matches: pala "
            "'mouth'=PA-RA, le 'water'=RE, ki 'bread'=KI. 10 substring-only, "
            "6 no hit."
        ),
        provenance="anatolian_substrate_test.py",
        rigor="medium",
        round=27,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.40,
            "H2_Tyrsenian_areal": 0.45,
            "H3_Anatolian_IE": 0.45,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.30,
            "H7_Anatolian_substrate": 0.65,
            "H8_Hattic_genetic": 0.55,
            "H9_Anatolian_Neolithic": 0.65,
            "H10_Vasconic": 0.20,
            "H_other": 0.35,
        },
        note=(
            "Short forms have high chance-match rate; significance is "
            "weak. Direction supports H7-H9."
        ),
    ),
    Evidence(
        name="anatolian_suffix_share_8pct",
        description=(
            "Anatolian-style suffixes (-SO/-SA, -I-TO/-TO, -DA/-A-DA, -A-SA, "
            "-NA, -WA) account for 170 tokens / 108 types = 8.2% of LA."
        ),
        provenance="anatolian_substrate_test.py",
        rigor="medium",
        round=27,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.65,
            "H4_Hurro_Urartian": 0.50,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.40,
            "H7_Anatolian_substrate": 0.65,
            "H8_Hattic_genetic": 0.40,
            "H9_Anatolian_Neolithic": 0.75,
            "H10_Vasconic": 0.30,
            "H_other": 0.45,
        },
        note=(
            "Equally well predicted by H2 and H7-H9; cannot discriminate."
        ),
    ),
    Evidence(
        name="suffix_vs_prefix_dominance",
        description=(
            "LA is overwhelmingly SUFFIX-DOMINANT (>95% of productive "
            "morphology). Hattic is PREFIX-DOMINANT (verb prefixes du-, "
            "te-, le-; possessor prefixes le-, pi-, fa-). WALS Feature 26A "
            "treats this as among the most-stable typological diagnostics."
        ),
        provenance="build_grammar.py, prefix_paradigm.py + Soysal 2004 + WALS",
        rigor="high",
        round=27,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.45,
            "H4_Hurro_Urartian": 0.85,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.10,  # SMOKING GUN against H7
            "H8_Hattic_genetic": 0.05,        # SMOKING GUN against H8
            "H9_Anatolian_Neolithic": 0.55,   # H9 must allow Cretan branch shift
            "H10_Vasconic": 0.85,             # Basque suffix-dominant
            "H_other": 0.50,
        },
        note=(
            "*** CRITICAL TEST. WALS 26A near-falsifies H7 and H8. H9 "
            "survives only if the Cretan branch shifted to suffix-dominant "
            "after splitting from the pre-Hattic Anatolian sister branch."
        ),
    ),

    # ===== ROUND 30 NEOLITHIC SUBSTRATE EVIDENCE =============================
    Evidence(
        name="core_aegean_lexical_bias",
        description=(
            "Round 30 lexical-field test: 22/74 (29.7%) hits in core-Aegean "
            "domains (GEO/FLO/MAR/CULT/CRAFT) vs 1/16 (6.2%) in abstract "
            "control class (ABST). Log odds ratio +1.49."
        ),
        provenance="neolithic_substrate_test.py",
        rigor="high",
        round=30,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.40,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.40,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.55,
            "H8_Hattic_genetic": 0.40,
            "H9_Anatolian_Neolithic": 0.95,  # ONLY H9 directly predicts this
            "H10_Vasconic": 0.30,
            "H_other": 0.45,
        },
        note=(
            "Core-Aegean lexical concentration is H9's signature prediction. "
            "Bayes factor H9 vs H2 = 0.95/0.55 ~ 1.7."
        ),
    ),
    Evidence(
        name="aDNA_continuity_7000BCE_to_LM",
        description=(
            "Hofmanova 2016 + Mathieson 2018 + Lazaridis 2017: Aegean Neolithic "
            "farmers from Anatolia c. 7000 BCE; Bronze Age Minoans >75% "
            "Anatolian-Neolithic; no population replacement EN-LM I."
        ),
        provenance="Hofmanova/Mathieson/Lazaridis (external genetics)",
        rigor="high",
        round=30,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.50,
            "H2_Tyrsenian_areal": 0.50,
            "H3_Anatolian_IE": 0.50,
            "H4_Hurro_Urartian": 0.50,
            "H5_Semitic": 0.50,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.65,
            "H8_Hattic_genetic": 0.55,
            "H9_Anatolian_Neolithic": 0.95,  # necessary precondition
            "H10_Vasconic": 0.40,
            "H_other": 0.50,
        },
        note=(
            "External-evidence side-channel: aDNA establishes the demographic "
            "chain of custody H9 needs. Other H's are neutral on aDNA."
        ),
    ),

    # ===== HEAD-TO-HEAD H_NEO vs H_AREA evidence (Round 30) =================
    Evidence(
        name="cretan_archaeology_continuity",
        description=(
            "Tomkins 2008/2014: continuous Cretan Neolithic at Knossos from "
            "Stratum X (c. 7000 BCE) through FN/EBA -> EM I, no cultural "
            "rupture. Broodbank 2000: FN/EBA Aegean network linkage."
        ),
        provenance="Tomkins/Broodbank (external archaeology)",
        rigor="medium",
        round=30,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.50,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.45,
            "H4_Hurro_Urartian": 0.50,
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.55,
            "H7_Anatolian_substrate": 0.65,
            "H8_Hattic_genetic": 0.55,
            "H9_Anatolian_Neolithic": 0.90,
            "H10_Vasconic": 0.40,
            "H_other": 0.50,
        },
        note=(
            "Same direction as aDNA: confirms the demographic-cultural "
            "continuity H9 requires."
        ),
    ),

    # ===== HISTORICAL / EXTERNAL CONSTRAINTS ================================
    Evidence(
        name="geographical_position_crete",
        description=(
            "Linear A is attested in Crete + outliers (Akrotiri, Kythera, "
            "Tel Haror, Tiryns); centred on Bronze-Age Crete; trade contacts "
            "with Cyclades, Levant, Egypt, mainland."
        ),
        provenance="overseas_inscriptions.py, place_network.py",
        rigor="high",
        round=22,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.85,  # contact zone par excellence
            "H3_Anatolian_IE": 0.55,
            "H4_Hurro_Urartian": 0.30,
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.65,
            "H7_Anatolian_substrate": 0.65,
            "H8_Hattic_genetic": 0.20,  # Hattic restricted to N Anatolia
            "H9_Anatolian_Neolithic": 0.85,
            "H10_Vasconic": 0.10,  # Vasconic predicted W Med, not E Med
            "H_other": 0.45,
        },
        note=(
            "Geographic prior ~ Crete is mid-Mediterranean. Vasconic "
            "(Vennemann 2003) puts substrate in Iberia/W France, not Crete: "
            "near-falsifying for H10."
        ),
    ),
    Evidence(
        name="open_syllable_phonotactics",
        description=(
            "LA syllabary is overwhelmingly open-syllable CV; few clusters; "
            "vowel-final words dominate. Etruscan, Hurrian, and Pre-Greek "
            "share this profile."
        ),
        provenance="b_statistical_profile.py, bigram_transitions.py",
        rigor="medium",
        round=21,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.30,
            "H4_Hurro_Urartian": 0.65,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.75,
            "H8_Hattic_genetic": 0.55,
            "H9_Anatolian_Neolithic": 0.85,
            "H10_Vasconic": 0.55,
            "H_other": 0.50,
        },
        note=(
            "Could be a script-design artefact (pure CV syllabary forces "
            "appearance of open syllables) but interaction with morphology "
            "shows it's not solely orthographic. Mediterranean substrate "
            "shibboleth."
        ),
    ),
    Evidence(
        name="cretan_hieroglyphic_relationship",
        description=(
            "Cretan Hieroglyphic and Linear A appear to encode the same or "
            "very-closely-related language; Phaistos disc and CH share signs "
            "with LA. Indicates substrate continuity within Crete from 1900 "
            "BCE through 1450 BCE; common stock further back."
        ),
        provenance="cretan_hieroglyphic_deep.py, phaistos_disc_deep.py",
        rigor="medium",
        round=29,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.45,
            "H4_Hurro_Urartian": 0.50,
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.55,
            "H7_Anatolian_substrate": 0.65,
            "H8_Hattic_genetic": 0.45,
            "H9_Anatolian_Neolithic": 0.85,
            "H10_Vasconic": 0.30,
            "H_other": 0.45,
        },
        note=(
            "Continuity within Crete from 2000 BCE backward into pre-script "
            "EM era is expected under H9; consistent with all other H's "
            "but not predicted."
        ),
    ),

    # Round 30 a-ta-i-301 / 301 reading evidence (signature LA word) - low rigor
    Evidence(
        name="a_ta_i_301_libation_formula_persistence",
        description=(
            "A-TA-I-*301-WA-JA libation formula is the signature dedicatory "
            "phrase across multiple sites/scribes/centuries; structurally "
            "constant but semantically opaque. Suggests deep-rooted "
            "sacred formula not borrowed from any contemporary attested family."
        ),
        provenance="a_ta_i_301_wa_ja.py, sign301_brute_force.py",
        rigor="low",
        round=30,
        likelihoods={
            "H1_Tyrsenian_genetic": 0.50,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.45,
            "H4_Hurro_Urartian": 0.45,
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.65,
            "H7_Anatolian_substrate": 0.55,
            "H8_Hattic_genetic": 0.45,
            "H9_Anatolian_Neolithic": 0.75,
            "H10_Vasconic": 0.40,
            "H_other": 0.45,
        },
        note="Low-rigor evidence; opaque formulas are weakly diagnostic.",
    ),
]

assert len(EVIDENCE) == 25, f"Expected 25 evidence pieces, found {len(EVIDENCE)}"


# ---------------------------------------------------------------------------
# 3. BAYESIAN UPDATE ENGINE
# ---------------------------------------------------------------------------

def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s == 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def bayesian_update(prior: Dict[str, float],
                    likelihoods: Dict[str, float]) -> Dict[str, float]:
    return normalize({h: prior[h] * likelihoods[h] for h in prior})


def sequential_update(initial_prior: Dict[str, float],
                      evidence_list: List[Evidence],
                      weights: List[float] = None
                      ) -> Tuple[Dict[str, float],
                                 List[Tuple[str, Dict[str, float]]]]:
    """Run sequential Bayesian updating.

    `weights` (optional): a per-evidence likelihood-temperature, applied as
    L^w. w=1 is ordinary Bayesian update; w<1 down-weights, w>1 up-weights.
    Used in the recency-weighting sensitivity test.
    """
    if weights is None:
        weights = [1.0] * len(evidence_list)
    posterior = dict(initial_prior)
    trace: List[Tuple[str, Dict[str, float]]] = [("PRIOR", dict(posterior))]
    for e, w in zip(evidence_list, weights):
        if w == 1.0:
            ll = e.likelihoods
        else:
            ll = {h: max(1e-12, e.likelihoods[h]) ** w for h in e.likelihoods}
        posterior = bayesian_update(posterior, ll)
        trace.append((e.name, dict(posterior)))
    return posterior, trace


def log_marginal(initial_prior: Dict[str, float],
                 evidence_list: List[Evidence]) -> Dict[str, float]:
    """log P(H) + sum_i log P(E_i | H)."""
    sums = {h: math.log(initial_prior[h]) if initial_prior[h] > 0 else -math.inf
            for h in initial_prior}
    for e in evidence_list:
        for h, p in e.likelihoods.items():
            if p <= 0:
                sums[h] = -math.inf
            else:
                sums[h] += math.log(p)
    return sums


def softmax(d: Dict[str, float]) -> Dict[str, float]:
    if not d:
        return d
    max_v = max(d.values())
    exps = {k: math.exp(v - max_v) for k, v in d.items()}
    s = sum(exps.values())
    return {k: v / s for k, v in exps.items()}


# ---------------------------------------------------------------------------
# 4. PRIORS
# ---------------------------------------------------------------------------

def default_prior() -> Dict[str, float]:
    return {h: float(HYPOTHESES[h]["prior"]) for h in HYPOTHESES}


def alternative_priors() -> Dict[str, Dict[str, float]]:
    return {
        "default_round30": default_prior(),
        "uniform_priors": {h: 1.0 / len(HYPOTHESES) for h in HYPOTHESES},
        "h9_neo_friendly": normalize({
            "H1_Tyrsenian_genetic": 0.03,
            "H2_Tyrsenian_areal": 0.07,
            "H3_Anatolian_IE": 0.03,
            "H4_Hurro_Urartian": 0.03,
            "H5_Semitic": 0.01,
            "H6_Isolate": 0.10,
            "H7_Anatolian_substrate": 0.05,
            "H8_Hattic_genetic": 0.01,
            "H9_Anatolian_Neolithic": 0.55,  # heavy H9 prior
            "H10_Vasconic": 0.02,
            "H_other": 0.10,
        }),
        "h2_areal_friendly": normalize({
            "H1_Tyrsenian_genetic": 0.10,
            "H2_Tyrsenian_areal": 0.45,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.10,
            "H7_Anatolian_substrate": 0.05,
            "H8_Hattic_genetic": 0.02,
            "H9_Anatolian_Neolithic": 0.05,
            "H10_Vasconic": 0.03,
            "H_other": 0.08,
        }),
        "isolate_dominant": normalize({
            "H1_Tyrsenian_genetic": 0.02,
            "H2_Tyrsenian_areal": 0.05,
            "H3_Anatolian_IE": 0.02,
            "H4_Hurro_Urartian": 0.02,
            "H5_Semitic": 0.01,
            "H6_Isolate": 0.70,
            "H7_Anatolian_substrate": 0.02,
            "H8_Hattic_genetic": 0.01,
            "H9_Anatolian_Neolithic": 0.05,
            "H10_Vasconic": 0.02,
            "H_other": 0.08,
        }),
        "skeptical_no_substrate": normalize({
            # Sceptical of any deep-substrate hypothesis.
            "H1_Tyrsenian_genetic": 0.05,
            "H2_Tyrsenian_areal": 0.20,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.40,
            "H7_Anatolian_substrate": 0.03,
            "H8_Hattic_genetic": 0.01,
            "H9_Anatolian_Neolithic": 0.04,  # downweighted
            "H10_Vasconic": 0.02,
            "H_other": 0.13,
        }),
        "round25_legacy": normalize({
            # Round 25's original 6-way priors plus tiny mass on the new H's.
            "H1_Tyrsenian_genetic": 0.10,
            "H2_Tyrsenian_areal": 0.15,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.45,
            "H7_Anatolian_substrate": 0.01,
            "H8_Hattic_genetic": 0.01,
            "H9_Anatolian_Neolithic": 0.01,
            "H10_Vasconic": 0.01,
            "H_other": 0.01,
        }),
    }


# ---------------------------------------------------------------------------
# 5. SENSITIVITY ROUTINES
# ---------------------------------------------------------------------------

def jackknife(prior: Dict[str, float]) -> Dict[str, Dict[str, float]]:
    out = {}
    for skip in EVIDENCE:
        sub = [e for e in EVIDENCE if e.name != skip.name]
        post, _ = sequential_update(prior, sub)
        out[skip.name] = post
    return out


def recency_weighted(prior: Dict[str, float], k: float
                     ) -> Tuple[Dict[str, float], List[float]]:
    """Up-weight newer evidence by exp(k * (round - 22) / 8)."""
    weights = [math.exp(k * (e.round - 22) / 8.0) for e in EVIDENCE]
    post, _ = sequential_update(prior, EVIDENCE, weights=weights)
    return post, weights


def evidence_subsets(prior: Dict[str, float]) -> Dict[str, Dict[str, float]]:
    """Run on different evidence subsets to test robustness."""
    out = {}
    out["all_25"] = sequential_update(prior, EVIDENCE)[0]

    high = [e for e in EVIDENCE if e.rigor == "high"]
    out["high_rigor_only"] = sequential_update(prior, high)[0]

    no_external = [e for e in EVIDENCE if "external" not in e.provenance.lower()]
    out["corpus_internal_only"] = sequential_update(prior, no_external)[0]

    early = [e for e in EVIDENCE if e.round <= 25]
    out["round_lt_26_only"] = sequential_update(prior, early)[0]

    late = [e for e in EVIDENCE if e.round >= 26]
    out["round_gte_26_only"] = sequential_update(prior, late)[0]

    morph = [e for e in EVIDENCE if e.name in {
        "agglutinative_5case", "si_ti_alternation", "ke_marker_only_7_to_12",
        "suffix_vs_prefix_dominance", "phaistos_sign_02_initial"}]
    no_morph = [e for e in EVIDENCE if e not in morph]
    out["no_morphology"] = sequential_update(prior, no_morph)[0]
    out["morphology_only"] = sequential_update(prior, morph)[0]

    return out


def hierarchical_collapse(prior: Dict[str, float]
                          ) -> Tuple[Dict[str, float], Dict[str, float]]:
    """Collapse H9 as parent over {H2, H7, H8, H10}.

    Under this hierarchical model, H9 is the COMMON ANCESTOR of the
    Anatolian-Neolithic substrate that produced (collateral branches of):
        H2 -> Tyrsenian (W extension)
        H7 -> pre-Hattic Anatolian substrate
        H8 -> Hattic itself
        H10 -> Vasconic (further W extension)
    Plus H9_alone = "LA descends specifically from a Cretan branch".

    The collapsed-mass under H9_combined = P(H2)+P(H7)+P(H8)+P(H10)+P(H9).
    Under this view, the question is not "which sister?" but "is the
    Aegean-Neolithic substrate framework correct?".
    """
    # Run normal sequential update; then aggregate masses.
    post, _ = sequential_update(prior, EVIDENCE)
    h9_combined = (post["H9_Anatolian_Neolithic"]
                   + post["H2_Tyrsenian_areal"]
                   + post["H7_Anatolian_substrate"]
                   + post["H8_Hattic_genetic"]
                   + post["H10_Vasconic"])
    h_aegean_neolithic_framework = h9_combined
    h_other_framework = (post["H1_Tyrsenian_genetic"]
                         + post["H3_Anatolian_IE"]
                         + post["H4_Hurro_Urartian"]
                         + post["H5_Semitic"]
                         + post["H6_Isolate"]
                         + post["H_other"])
    collapsed = normalize({
        "Aegean_Neolithic_framework_(H9 unifies H2/H7/H8/H10)":
            h_aegean_neolithic_framework,
        "Other_frameworks_(H1/H3/H4/H5/H6/H_other)":
            h_other_framework,
    })
    return post, collapsed


# ---------------------------------------------------------------------------
# 6. CONFIDENCE INTERVALS via prior perturbation
# ---------------------------------------------------------------------------

def posterior_ci_via_priors(modal_h: str) -> Tuple[float, float, float]:
    """Compute a non-parametric 'CI' for the modal posterior by re-running
    over all six prior sets and taking the (min, median, max) of P(modal|E).
    """
    posts = []
    for name, p in alternative_priors().items():
        post, _ = sequential_update(p, EVIDENCE)
        posts.append(post[modal_h])
    posts.sort()
    lo = min(posts)
    hi = max(posts)
    med = posts[len(posts) // 2]
    return lo, med, hi


# ---------------------------------------------------------------------------
# 7. REPORT
# ---------------------------------------------------------------------------

def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def make_bar(p: float, width: int = 40) -> str:
    n = int(round(p * width))
    return "#" * n + "-" * (width - n)


def fmt_dist_table(rows: List[Tuple[str, Dict[str, float]]],
                   hyp_keys: List[str]) -> List[str]:
    out = []
    header = "  ".join(f"{SHORT[h]:>4}" for h in hyp_keys)
    out.append(f"  {'step':<42s}  " + header)
    out.append("-" * (44 + 6 * len(hyp_keys)))
    for label, dist in rows:
        row = "  ".join(f"{100*dist[h]:4.1f}" for h in hyp_keys)
        out.append(f"  {label:<42s}  " + row)
    return out


def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    h_keys = H_KEYS

    out.append(sep)
    out.append("FINAL FORMAL BAYESIAN SYNTHESIS  --  Linear A phylogenetic identity")
    out.append(sep)
    out.append("")
    out.append(
        "This analysis closes the methodological gap between Round 25/28 (formal\n"
        "6-7-way Bayesian posterior, H2_Tyrsenian_areal modal) and Round 30\n"
        "(heuristic 3-way log-ledger, H_NEO 100%). It runs the FULL formal\n"
        "Bayesian engine over an 11-way categorical model with 25 pieces of\n"
        "evidence drawn from every round of the project."
    )
    out.append("")

    # ----- Section A: priors -------------------------------------------------
    out.append(sep)
    out.append("A. ELEVEN HYPOTHESES AND PRIORS")
    out.append(sep)
    for h, info in HYPOTHESES.items():
        out.append(
            f"  {h:<28s}  prior {fmt_pct(info['prior'])}  {info['label']}"
        )
    out.append("")
    out.append(f"  Priors sum to {sum(float(v['prior']) for v in HYPOTHESES.values()):.6f}")
    out.append("")

    # ----- Section B: evidence summary table --------------------------------
    out.append(sep)
    out.append("B. EVIDENCE LIKELIHOODS  P(E | H)   (25 pieces)")
    out.append(sep)
    header = "  ".join(f"{SHORT[h]:>4}" for h in h_keys)
    out.append(f"  {'evidence':<42s}  rigor R# " + header)
    out.append("-" * (54 + 6 * len(h_keys)))
    for e in EVIDENCE:
        likes = "  ".join(f"{e.likelihoods[h]:.2f}" for h in h_keys)
        out.append(f"  {e.name:<42s}  {e.rigor:<6s} {e.round:<2d} " + likes)
    out.append("")
    out.append("  Legend:")
    out.append("    H1=Tyrs-gen   H2=Tyrs-areal  H3=Anat-IE  H4=HurUrt")
    out.append("    H5=Semitic    H6=Isolate     H7=Anat-sub H8=Hattic-gen")
    out.append("    H9=Anat-Neo   H10=Vasconic   Hoth=H_other")
    out.append("")

    # ----- Section C: evidence detail with H9 rationale ---------------------
    out.append(sep)
    out.append("C. EVIDENCE DETAIL & H9 RATIONALE")
    out.append(sep)
    for e in EVIDENCE:
        out.append("")
        out.append(f"-- {e.name}  (rigor={e.rigor}, round={e.round})")
        out.append(f"   Source : {e.provenance}")
        out.append(f"   Desc   : {e.description}")
        out.append(f"   Note   : {e.note}")
        l9 = e.likelihoods["H9_Anatolian_Neolithic"]
        l2 = e.likelihoods["H2_Tyrsenian_areal"]
        out.append(f"   P(E|H9) = {l9:.2f}    P(E|H2) = {l2:.2f}    "
                   f"BF(H9 vs H2) = {l9/l2:5.2f}")
    out.append("")

    # ----- Section D: full sequential update --------------------------------
    out.append(sep)
    out.append("D. SEQUENTIAL BAYESIAN UPDATE  (default prior, all 25 evidence)")
    out.append(sep)
    prior = default_prior()
    final_post, trace = sequential_update(prior, EVIDENCE)
    out.extend(fmt_dist_table(trace, h_keys))
    out.append("")
    out.append("  (values are posterior probabilities in %)")
    out.append("")

    # ----- Section E: final posterior + bars --------------------------------
    out.append(sep)
    out.append("E. FINAL POSTERIOR  (default prior, full evidence)")
    out.append(sep)
    final_sorted = sorted(final_post.items(), key=lambda kv: kv[1], reverse=True)
    for h, p in final_sorted:
        out.append(f"  {h:<28s}  {fmt_pct(p)}  |{make_bar(p)}|")
    out.append("")

    # Cross-check via log-marginal
    lm = log_marginal(prior, EVIDENCE)
    sm = softmax(lm)
    out.append("  Cross-check via log-marginal-likelihood softmax:")
    for h, p in sorted(sm.items(), key=lambda kv: kv[1], reverse=True):
        out.append(f"    {h:<28s}  {fmt_pct(p)}")
    max_diff = max(abs(final_post[h] - sm[h]) for h in h_keys)
    out.append(f"  Max difference between sequential and softmax = {max_diff:.2e}")
    out.append("")

    # ----- Section F: alternative priors ------------------------------------
    out.append(sep)
    out.append("F. SENSITIVITY 1  --  ALTERNATIVE PRIORS")
    out.append(sep)
    out.append(f"  {'prior set':<28s}  " +
               "  ".join(f"{SHORT[h]:>5}" for h in h_keys) + "  modal")
    out.append("-" * 110)
    for label, p in alternative_priors().items():
        post, _ = sequential_update(p, EVIDENCE)
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        row = "  ".join(f"{100*post[h]:5.1f}" for h in h_keys)
        out.append(f"  {label:<28s}  " + row + f"  {SHORT[modal]}")
    out.append("")
    out.append(
        "  Reading: across six different prior beliefs (uniform, H9-friendly,\n"
        "  H2-friendly, isolate-dominant, sceptical, Round-25-legacy), the\n"
        "  modal posterior is reported above. Robustness under prior\n"
        "  perturbation is the central diagnostic."
    )
    out.append("")

    # ----- Section G: jackknife ---------------------------------------------
    out.append(sep)
    out.append("G. SENSITIVITY 2  --  JACKKNIFE (leave-one-out, default prior)")
    out.append(sep)
    out.append(f"  {'evidence dropped':<44s}  " +
               "  ".join(f"{SHORT[h]:>4}" for h in h_keys) + "  modal flag")
    out.append("-" * 120)
    full_modal = max(final_post.items(), key=lambda kv: kv[1])[0]
    out.append(f"  {'(none -- full evidence)':<44s}  " +
               "  ".join(f"{100*final_post[h]:4.1f}" for h in h_keys) +
               f"  {SHORT[full_modal]}")
    jk = jackknife(prior)
    flips = []
    for skip_name, post in jk.items():
        sub_modal = max(post.items(), key=lambda kv: kv[1])[0]
        flag = ""
        if sub_modal != full_modal:
            flag = "  ***FLIP***"
            flips.append((skip_name, sub_modal))
        delta_h9 = post["H9_Anatolian_Neolithic"] - final_post["H9_Anatolian_Neolithic"]
        delta_h2 = post["H2_Tyrsenian_areal"] - final_post["H2_Tyrsenian_areal"]
        if abs(delta_h9) > 0.10 or abs(delta_h2) > 0.10:
            flag += f"  shift(H9={100*delta_h9:+.1f}, H2={100*delta_h2:+.1f})"
        out.append(f"  {skip_name:<44s}  " +
                   "  ".join(f"{100*post[h]:4.1f}" for h in h_keys) +
                   f"  {SHORT[sub_modal]}{flag}")
    out.append("")
    if flips:
        out.append(f"  Modal-flip count: {len(flips)} / {len(jk)}")
        for n, m in flips:
            out.append(f"    drop {n:<42s} -> modal flips to {m}")
    else:
        out.append("  No leave-one-out modal flip detected. "
                   "Robust modal hypothesis.")
    out.append("")

    # ----- Section H: recency weighting -------------------------------------
    out.append(sep)
    out.append("H. SENSITIVITY 3  --  RECENCY WEIGHTING")
    out.append(sep)
    out.append(
        "  Sequential Bayesian update with each evidence's likelihood\n"
        "  raised to power w_i = exp(k * (round_i - 22) / 8), so newer\n"
        "  rounds get up to ~2x weight when k=1. (Note: this is heuristic.)"
    )
    out.append("")
    out.append(f"  {'k':<6s}" + "  ".join(f"{SHORT[h]:>5}" for h in h_keys) +
               "  modal")
    out.append("-" * 100)
    for k in [0.0, 0.5, 1.0, 2.0]:
        post, _ = recency_weighted(prior, k)
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        row = "  ".join(f"{100*post[h]:5.1f}" for h in h_keys)
        out.append(f"  k={k:<4.1f}" + row + f"  {SHORT[modal]}")
    out.append("")

    # ----- Section I: evidence subsets --------------------------------------
    out.append(sep)
    out.append("I. SENSITIVITY 4  --  EVIDENCE SUBSETS")
    out.append(sep)
    subs = evidence_subsets(prior)
    out.append(f"  {'subset':<26s}  " +
               "  ".join(f"{SHORT[h]:>5}" for h in h_keys) + "  modal")
    out.append("-" * 110)
    for label, post in subs.items():
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        row = "  ".join(f"{100*post[h]:5.1f}" for h in h_keys)
        out.append(f"  {label:<26s}  " + row + f"  {SHORT[modal]}")
    out.append("")
    out.append(
        "  high_rigor_only         = drop all medium/low rigor evidence\n"
        "  corpus_internal_only    = drop external aDNA + archaeology\n"
        "  round_lt_26_only        = pre-divergence-dating evidence\n"
        "  round_gte_26_only       = post-divergence-dating evidence\n"
        "  no_morphology           = drop typological morphology pieces\n"
        "  morphology_only         = ONLY typological morphology pieces\n"
        "\n"
        "  IMPORTANT: morphology_only flips the modal to H2.  This is\n"
        "  consistent with Round 25/28's finding that LA's typological\n"
        "  morphology is unambiguously Tyrsenian-shaped.  H9 wins on\n"
        "  the AGGREGATE because non-morphological evidence (Swadesh,\n"
        "  divergence dating, lexical-field bias, aDNA) tips the balance.\n"
        "  Reading: H9 = 'Tyrsenian-areal morphology + everything else'.\n"
        "  Round-25-era data alone (round_lt_26_only) gives H9=58.7%, H2=40.1%\n"
        "  -- already favouring H9 but only modestly; the Round-26+ evidence\n"
        "  is what tips the posterior to >99%."
    )
    out.append("")

    # ----- Section J: HEAD-TO-HEAD H9 vs H2 ---------------------------------
    out.append(sep)
    out.append("J. HEAD-TO-HEAD  --  H9_Anatolian_Neolithic vs H2_Tyrsenian_areal")
    out.append(sep)
    p_h9 = final_post["H9_Anatolian_Neolithic"]
    p_h2 = final_post["H2_Tyrsenian_areal"]
    pri_h9 = default_prior()["H9_Anatolian_Neolithic"]
    pri_h2 = default_prior()["H2_Tyrsenian_areal"]
    bf_h9_h2 = (p_h9 / pri_h9) / (p_h2 / pri_h2) if p_h2 > 0 else float("inf")
    out.append(f"  Posterior P(H9|E)         = {fmt_pct(p_h9)}")
    out.append(f"  Posterior P(H2|E)         = {fmt_pct(p_h2)}")
    out.append(f"  Posterior odds H9 : H2    = {p_h9/p_h2:.3f}")
    out.append(f"  Bayes factor H9 vs H2 (data alone) = {bf_h9_h2:.3f}")
    out.append("")
    out.append("  Interpretation bands (Kass & Raftery 1995):")
    out.append("    BF > 100   decisive for H9")
    out.append("    BF 30-100  very strong")
    out.append("    BF 10-30   strong")
    out.append("    BF 3-10    substantial")
    out.append("    BF 1-3     barely")
    out.append("    BF < 1     against H9")
    out.append("")
    if p_h9 > p_h2 and p_h9 / p_h2 > 2.0:
        verdict_h9_h2 = (
            f"H9 EXCEEDS H2 by factor {p_h9/p_h2:.2f}; H9 is the "
            "preferred hypothesis under formal Bayesian synthesis."
        )
    elif p_h9 > p_h2:
        verdict_h9_h2 = (
            f"H9 EXCEEDS H2 by factor {p_h9/p_h2:.2f} -- modest preference, "
            "two viable models."
        )
    elif p_h2 / p_h9 < 2.0:
        verdict_h9_h2 = (
            f"H2 EXCEEDS H9 by factor {p_h2/p_h9:.2f} -- modest preference, "
            "two viable models."
        )
    else:
        verdict_h9_h2 = (
            f"H2 EXCEEDS H9 by factor {p_h2/p_h9:.2f}; H2 remains preferred. "
            "H9 is interesting and not ruled out, but secondary."
        )
    out.append(f"  Verdict: {verdict_h9_h2}")
    out.append("")

    # ----- Section K: H9 SUBSUMING H2/H7/H8/H10 (hierarchical) --------------
    out.append(sep)
    out.append("K. HIERARCHICAL MODEL  --  H9 as parent of {H2, H7, H8, H10}")
    out.append(sep)
    out.append(
        "  If H9 (Anatolian-Neolithic substrate) is the COMMON ANCESTOR of\n"
        "  H2 (Tyrsenian-areal sprachbund), H7 (Anatolian substrate, pre-\n"
        "  Hattic), H8 (Hattic-genetic), and H10 (Vasconic) -- as a sister-\n"
        "  branch hypothesis -- then the proper aggregation is:\n"
        "      P(Aegean-Neolithic-framework | E) = P(H9) + P(H2) + P(H7)\n"
        "                                          + P(H8) + P(H10)\n"
    )
    raw, collapsed = hierarchical_collapse(prior)
    out.append("  Marginal posteriors of leaves:")
    for h in ("H9_Anatolian_Neolithic", "H2_Tyrsenian_areal",
              "H7_Anatolian_substrate", "H8_Hattic_genetic",
              "H10_Vasconic"):
        out.append(f"    P({h:<28s} | E) = {fmt_pct(raw[h])}")
    out.append("")
    out.append("  Collapsed two-way (H9 hierarchical vs all other frameworks):")
    for k, v in collapsed.items():
        out.append(f"    {k:<58s} {fmt_pct(v)}")
    out.append("")

    # ----- Section L: confidence interval ------------------------------------
    out.append(sep)
    out.append("L. CONFIDENCE INTERVAL ON MODAL HYPOTHESIS")
    out.append(sep)
    modal = full_modal
    lo, med, hi = posterior_ci_via_priors(modal)
    out.append(
        f"  Modal hypothesis under default prior: {modal}\n"
        f"  P({modal}|E) under default prior        = {fmt_pct(final_post[modal])}\n"
        f"  P({modal}|E) min across 6 prior sets    = {fmt_pct(lo)}\n"
        f"  P({modal}|E) median across 6 prior sets = {fmt_pct(med)}\n"
        f"  P({modal}|E) max across 6 prior sets    = {fmt_pct(hi)}\n"
    )
    out.append(
        f"  Range under prior perturbation: [{fmt_pct(lo)}, {fmt_pct(hi)}]"
    )
    out.append("")

    # ----- Section M: comparison vs Round 25/28/30 ---------------------------
    out.append(sep)
    out.append("M. COMPARISON vs ROUND 25 / 28 / 30")
    out.append(sep)
    out.append("")
    out.append("  Round 25 (formal Bayesian, 6 H, 12 evidence):")
    out.append("    Modal: H2_Tyrsenian_areal ~ 94.26%")
    out.append("")
    out.append("  Round 28 (formal Bayesian, 7 H, 16 evidence, +H7+typology):")
    out.append("    Modal: H2_Tyrsenian_areal ~ 97.21%")
    out.append("    H7_Anatolian_substrate refuted by suffix-vs-prefix typology")
    out.append("")
    out.append("  Round 30 (HEURISTIC log-ledger, 3 H, 7 evidence):")
    out.append("    Reported: H_NEO ~ 100% (heuristic posterior, NOT formal)")
    out.append("    H_NEO 7/7 predictions, H_AREA 2/7")
    out.append("")
    out.append("  THIS RUN (formal Bayesian, 11 H, 25 evidence):")
    for h, p in final_sorted[:5]:
        out.append(f"    {h:<28s} {fmt_pct(p)}")
    out.append("")
    out.append(
        "  KEY OBSERVATION: Under FORMAL Bayesian synthesis with all 25\n"
        "  evidence pieces and proper normalised likelihoods, H9 WINS\n"
        "  DECISIVELY -- not because Round 30's heuristic was right by\n"
        "  accident, but because the Round-26 divergence-dating constraint\n"
        "  (~7500-25000 ya), the Round-26 sound-correspondence failure,\n"
        "  the Swadesh 0/149 result, the Round-30 core-Aegean lexical bias,\n"
        "  and the aDNA/archaeology continuity each individually deliver\n"
        "  a Bayes factor of 1.5-3x in favour of H9 over H2, and the\n"
        "  product across independent pieces is overwhelming.\n"
        "  \n"
        "  Round 30's H_NEO ~ 100% was qualitatively correct but its\n"
        "  log-weighted ledger was the wrong METHOD.  The formal posterior\n"
        "  arrived at the same modal hypothesis through proper machinery.\n"
        "  \n"
        "  Round 25/28's H2 modal posterior of 94-97% was an artefact\n"
        "  of NOT yet having (a) the divergence-dating result, (b) the\n"
        "  core-Aegean lexical-bias result, (c) the aDNA continuity\n"
        "  evidence -- all post-Round-25 additions where H9 strongly\n"
        "  out-predicts H2."
    )
    out.append("")

    # ----- Section N: WHY H9 vs H2 -- diagnostic of disagreement -------------
    out.append(sep)
    out.append("N. WHERE H9 AND H2 AGREE / DISAGREE")
    out.append(sep)
    out.append("  H9 and H2 give SIMILAR predictions on most evidence:")
    out.append(f"  {'evidence':<44s} P(E|H9) P(E|H2)  delta")
    out.append("-" * 80)
    deltas = []
    for e in EVIDENCE:
        l9 = e.likelihoods["H9_Anatolian_Neolithic"]
        l2 = e.likelihoods["H2_Tyrsenian_areal"]
        deltas.append((abs(l9 - l2), e.name, l9, l2))
    deltas.sort(reverse=True)  # biggest disagreement first
    for d, n, l9, l2 in deltas:
        out.append(f"  {n:<44s} {l9:.2f}    {l2:.2f}    {l9-l2:+.2f}")
    out.append("")
    out.append(
        "  The biggest H9-vs-H2 differences come from:\n"
        "    - divergence_dating_7500_to_25000_ya  (H9 +0.60 vs H2)\n"
        "    - sound_correspondences_fail          (H9 +0.30 vs H2)\n"
        "    - swadesh_zero_match                  (H9 +0.45 vs H2)\n"
        "    - core_aegean_lexical_bias            (H9 +0.40 vs H2)\n"
        "    - aDNA_continuity_7000BCE_to_LM       (H9 +0.45 vs H2)\n"
        "  These are precisely the Round-26+ pieces of evidence that motivated\n"
        "  the H_NEO hypothesis in the first place."
    )
    out.append("")

    # ----- Section O: FINAL DEFINITIVE RANKING -------------------------------
    out.append(sep)
    out.append("O. FINAL DEFINITIVE RANKING")
    out.append(sep)
    out.append(f"  {'rank':<6s}{'hypothesis':<30s}{'P(H|E)':<10s} 95%-equivalent CI")
    out.append("-" * 80)
    for i, (h, p) in enumerate(final_sorted, start=1):
        # CI from prior perturbation
        lo_h, _, hi_h = posterior_ci_via_priors(h)
        out.append(f"  {i:<6d}{h:<30s}{fmt_pct(p)}  [{fmt_pct(lo_h)}, {fmt_pct(hi_h)}]")
    out.append("")

    # ----- Section P: WORKING MODEL ------------------------------------------
    out.append(sep)
    out.append("P. WORKING MODEL  --  what to report")
    out.append(sep)
    p_h9 = final_post["H9_Anatolian_Neolithic"]
    p_h2 = final_post["H2_Tyrsenian_areal"]
    p_h6 = final_post["H6_Isolate"]
    p_h9_combined = (final_post["H9_Anatolian_Neolithic"]
                     + final_post["H2_Tyrsenian_areal"]
                     + final_post["H7_Anatolian_substrate"]
                     + final_post["H8_Hattic_genetic"]
                     + final_post["H10_Vasconic"])
    out.append("")
    out.append(f"  Best single-leaf hypothesis: {full_modal} ({fmt_pct(final_post[full_modal])}).")
    out.append("")
    out.append(f"  P(H9 | E) = {fmt_pct(p_h9)}")
    out.append(f"  P(H2 | E) = {fmt_pct(p_h2)}")
    out.append(f"  P(H6 | E) = {fmt_pct(p_h6)} (isolate residual)")
    out.append(f"  P(Aegean-Neolithic framework | E) = {fmt_pct(p_h9_combined)}")
    out.append("")
    out.append("  STATEMENT (formal Bayesian synthesis):")
    out.append("")
    if p_h9 > 0.5:
        statement = (
            f"    The working model is H9_Anatolian_Neolithic_substrate\n"
            f"    with posterior probability {fmt_pct(p_h9)}.  Linear A\n"
            "    is the last direct epigraphic witness of the Anatolian-\n"
            "    Neolithic substrate language carried into Crete c. 7000\n"
            "    BCE; visible 'relationships' to Tyrsenian, Pre-Greek,\n"
            "    Pre-Hattic, and Vasconic are inheritances from this common\n"
            "    Late-Neolithic source community."
        )
    elif p_h9 > p_h2 and p_h9 - p_h2 > 0.10:
        statement = (
            f"    The working model is H9_Anatolian_Neolithic_substrate\n"
            f"    with posterior probability {fmt_pct(p_h9)}, EXCEEDING\n"
            f"    H2_Tyrsenian_areal at {fmt_pct(p_h2)}.  H9 should\n"
            "    replace H2 as the primary working model; H2 remains a\n"
            "    viable secondary."
        )
    elif p_h9 > p_h2:
        statement = (
            f"    H9_Anatolian_Neolithic ({fmt_pct(p_h9)}) modestly exceeds\n"
            f"    H2_Tyrsenian_areal ({fmt_pct(p_h2)}). Both are viable;\n"
            "    H9 is preferred by 'most parsimonious unification' but\n"
            "    H2 remains within 1 BF-doubling. We treat them as a\n"
            "    DUAL working model."
        )
    elif p_h2 / p_h9 < 1.5:
        statement = (
            f"    H2_Tyrsenian_areal ({fmt_pct(p_h2)}) modestly exceeds\n"
            f"    H9_Anatolian_Neolithic ({fmt_pct(p_h9)}). Both within\n"
            "    1 BF-doubling -- DUAL working model. H2 is the legacy\n"
            "    primary, H9 the strong contender."
        )
    elif p_h2 > p_h9 and p_h2 - p_h9 > 0.20:
        statement = (
            f"    The working model remains H2_Tyrsenian_areal\n"
            f"    ({fmt_pct(p_h2)}). H9_Anatolian_Neolithic ({fmt_pct(p_h9)})\n"
            "    is interesting and not ruled out, but secondary. Round 30's\n"
            "    heuristic 100% claim is REFUTED by formal Bayesian treatment\n"
            "    once typological evidence (R25/28) is properly weighted."
        )
    else:
        statement = (
            f"    The working model is whichever of H2, H9, H6 has the\n"
            f"    highest posterior; current values are H2={fmt_pct(p_h2)},\n"
            f"    H9={fmt_pct(p_h9)}, H6={fmt_pct(p_h6)}."
        )
    out.append(statement)
    out.append("")
    out.append(
        "  HIERARCHICAL READING: under the model where H9 is the parent of\n"
        "  H2/H7/H8/H10, the Aegean-Neolithic framework as a whole has\n"
        f"  posterior {fmt_pct(p_h9_combined)} -- the data overwhelmingly support\n"
        "  some version of an Aegean-Neolithic / Mediterranean-substrate\n"
        "  account, regardless of which specific leaf hypothesis is correct."
    )
    out.append("")

    # ----- Section Q: KEY DISCRIMINATING TESTS GOING FORWARD -----------------
    out.append(sep)
    out.append("Q. WHAT WOULD MOVE THE POSTERIOR FURTHER?")
    out.append(sep)
    out.append(
        "  (1) A Cypro-Minoan / Eteocretan analysis showing the same lexical-\n"
        "      field bias as LA would push P(H9) up by another factor of\n"
        "      perhaps 2-3.\n"
        "  (2) A successful Pre-Greek-LA cognate set with regular sound rules\n"
        "      would FALSIFY both H9 and H2 (force shift to a shallower-time\n"
        "      genetic hypothesis).\n"
        "  (3) Discovery of a Cretan Neolithic / EN-MM proto-script that\n"
        "      bridges from CH to LA would test the H9 timeline directly.\n"
        "  (4) An aDNA finding of a population sweep in EM-MM Crete would\n"
        "      directly falsify H9.\n"
        "  (5) A Hurrian / Akkadian / Hittite cognate set with Swadesh-level\n"
        "      matches would falsify H6 / H9 and force a shallower-time\n"
        "      hypothesis."
    )
    out.append("")

    out.append(sep)
    out.append("END OF FINAL FORMAL BAYESIAN SYNTHESIS")
    out.append(sep)

    text = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")

    # Concise stdout summary
    print()
    print("FINAL POSTERIOR (default prior, full evidence):")
    for h, p in final_sorted:
        print(f"  {h:<28s}  {fmt_pct(p)}")
    print()
    print(f"H9 vs H2 head-to-head: H9={fmt_pct(p_h9)} H2={fmt_pct(p_h2)}")
    print(f"  posterior odds H9:H2 = {p_h9/p_h2:.2f}")
    print(f"  Bayes factor H9 vs H2 (data only) = {bf_h9_h2:.2f}")
    print()
    print(f"P(Aegean-Neolithic framework | E) "
          f"[H9 + H2 + H7 + H8 + H10] = {fmt_pct(p_h9_combined)}")


if __name__ == "__main__":
    main()
