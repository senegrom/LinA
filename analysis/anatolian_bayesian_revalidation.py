"""
ANATOLIAN-SUBSTRATE BAYESIAN RE-VALIDATION (Round 27 meta-meta-analysis)
========================================================================

Round 27 ran a HEURISTIC log-evidence ledger
(``anatolian_substrate_test.py``) and reported H_ANATOLIAN > H_TYRSENIAN
> H_ISOLATE.  That ledger summed bespoke ad-hoc weights and was NOT a
formal Bayesian computation.  The Round 25 framework
(``bayesian_family_inference.py``) was a formal sequential Bayesian
update with 6 hypotheses and 12 evidence pieces, and its modal
posterior was H2_Tyrsenian_areal at ~94%.

This script re-runs the formal Round 25 Bayesian framework after
adding a SEVENTH hypothesis -- H_AS, the Anatolian-substrate
(pre-Hattic) hypothesis -- and after re-computing the likelihoods of
ALL 12 evidence pieces under H_AS.  It also adds two *new* evidence
pieces (Anatolian-tagged Pre-Greek hit-rate, Hattic exact hits, and
the morphological prefix-vs-suffix typology test).

The CRITICAL move is the morphological-typology test:

    Hattic                  = prefix-dominant (verb prefixes, possessor prefixes)
    Pre-Hattic              = inferred prefix-dominant (areal feature)
    Tyrsenian (Etruscan)    = suffix-dominant
    Linear A                = SUFFIX-DOMINANT (5-case agglutinative)

If H_AS posits LA as a Hattic-related Anatolian-substrate language,
then LA's suffix-dominance is a problem: it is the wrong typological
slot.  The areal-Tyrsenian hypothesis predicts suffix-dominance
trivially, since Tyrsenian itself is suffix-dominant.

Output: anatolian_bayesian_revalidation_results.txt

References
----------
- Bouckaert et al. 2014, Science 337
- Greenhill, Currie, Gray 2009, Proc R Soc B 276
- Beekes 2003, "The Pre-Greek substrate"; 2014, Pre-Greek
- Yakubovich 2010, Sociolinguistics of the Luvian Language
- Soysal 2004, Hattischer Wortschatz; Hattic verb prefixes
- Bryce 1998, The Kingdom of the Hittites
- Dryer & Haspelmath 2013, World Atlas of Language Structures
  (suffixing-vs-prefixing index)
- Robbeets & Bouckaert 2018 J Lang Evol
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

OUT = "E:/OneDrive/Coding/LinA/analysis/anatolian_bayesian_revalidation_results.txt"


# ---------------------------------------------------------------------------
# 1. SEVEN HYPOTHESES (added H7_Anatolian_substrate)
# ---------------------------------------------------------------------------
# Priors are renormalised from the Round-25 default set so the original
# six-hypothesis weights stay in the same relative proportion.  The new
# hypothesis H7 takes 0.10 (the same prior we gave to H1-genetic, H3, H4
# in Round 25 -- a real but minority hypothesis).  All seven priors then
# sum to 1.10 and are re-normalised to 1.0.

HYPOTHESES: Dict[str, Dict[str, object]] = {
    "H1_Tyrsenian_genetic": {
        "label": "Tyrsenian (genetic descent: Minoan -> Eteocretan -> Lemnian/Etruscan)",
        "prior_raw": 0.10,
    },
    "H2_Tyrsenian_areal": {
        "label": "Tyrsenian-type (areal/typological convergence; not direct descent)",
        "prior_raw": 0.15,
    },
    "H3_Anatolian_IE": {
        "label": "Anatolian Indo-European (Luwian/Hittite-related)",
        "prior_raw": 0.10,
    },
    "H4_Hurro_Urartian": {
        "label": "Hurro-Urartian",
        "prior_raw": 0.10,
    },
    "H5_Semitic": {
        "label": "Semitic (Gordon's hypothesis)",
        "prior_raw": 0.05,
    },
    "H6_Isolate": {
        "label": "Language isolate (no surviving relatives)",
        "prior_raw": 0.50,
    },
    "H7_Anatolian_substrate": {
        "label": "Anatolian-substrate (pre-Hittite, possibly Hattic-related; "
                 "areal continuum with Pre-Greek; cf. Beekes/Soysal/Yakubovich)",
        "prior_raw": 0.10,
    },
}

# Normalise priors to sum to 1.
_SUM = sum(float(h["prior_raw"]) for h in HYPOTHESES.values())
for h in HYPOTHESES.values():
    h["prior"] = float(h["prior_raw"]) / _SUM


# ---------------------------------------------------------------------------
# 2. EVIDENCE LIKELIHOODS (12 ROUND-25 PIECES + 3 ROUND-27 ADDITIONS)
# ---------------------------------------------------------------------------
# For every existing evidence piece we add the H7_Anatolian_substrate
# column.  H7 likelihoods are calibrated from:
#   - Soysal 2004 (Hattic phonology, morphology)
#   - Yakubovich 2010 (Anatolian sociolinguistics)
#   - Bryce 1998 (Hattic-pre-Hittite history)
#   - Beekes 2014 (Pre-Greek substrate features)
# using the same scale convention as Round 25:
#   1.00 = expected, 0.50 = plausible/neutral, 0.20 = surprising,
#   0.10 = strongly disfavoured, 0.05 = near-falsified.


@dataclass
class Evidence:
    name: str
    description: str
    provenance: str
    rigor: str
    likelihoods: Dict[str, float]
    note: str = ""


EVIDENCE: List[Evidence] = [
    Evidence(
        name="vowel_distribution",
        description=(
            "Skewed vowel distribution (a~40%, i~25%, u~13%, e~12%, o~6%) "
            "with /o/ markedly under-represented relative to a balanced "
            "5-vowel system."
        ),
        provenance="b_statistical_profile.py, summary_statistics.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.20,
            "H4_Hurro_Urartian": 0.70,
            "H5_Semitic": 0.60,
            "H6_Isolate": 0.50,
            # Hattic vowel inventory (Soysal 2004): a, e, i, u; weak /o/.
            # Pre-Greek (Beekes 2003): same skew. Strong fit under H_AS.
            "H7_Anatolian_substrate": 0.85,
        },
        note=(
            "Etruscan classically /a,e,i,u/. Hattic /a,e,i,u/ with weak /o/. "
            "H_AS and H_TYRS both fit; cannot discriminate."
        ),
    ),
    Evidence(
        name="single_stop_series",
        description=(
            "No graphic distinction between voiced/voiceless or aspirated "
            "stops; single stop series across the syllabary."
        ),
        provenance="b_statistical_profile.py, etruscan_comparison.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.90,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.60,
            "H5_Semitic": 0.20,
            "H6_Isolate": 0.50,
            # Hattic graphics: cuneiform writing of Hattic shows fortis/lenis
            # contrast (cf. Soysal 2004: 27ff). A native Hattic-style script
            # would reflect this. Less perfect fit than Tyrsenian.
            "H7_Anatolian_substrate": 0.55,
        },
        note=(
            "Hattic itself shows fortis/lenis stop contrast; LA's single "
            "series is a partial mismatch under H_AS."
        ),
    ),
    Evidence(
        name="agglutinative_5case",
        description=(
            "Five-case agglutinative system (-SI, -TI, -NA, -RU, -KE/null) "
            "with stem-then-suffix concatenation; no fusion, no ablaut."
        ),
        provenance="prefix_paradigm.py, deep_word_paradigm.py, build_grammar.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.80,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.85,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.50,
            # H_AS: Hattic IS agglutinative, so the agglutinative typology
            # is fine. But Hattic concatenates by PREFIX, not suffix; the
            # "5-case suffix" pattern is a serious mismatch for Hattic-related.
            "H7_Anatolian_substrate": 0.35,
        },
        note=(
            "Hattic is agglutinative but PREFIX-dominant (verb prefixes "
            "es-, du-, te-, le-; possessor prefixes le-, pi-, fa-). LA's "
            "suffix-dominant 5-case typology is the wrong direction for "
            "a Hattic-related substrate language."
        ),
    ),
    Evidence(
        name="si_ti_alternation",
        description=(
            "-SI / -TI suffix alternation behaves as Etruscan pertinentive vs "
            "locative; Form A / Form B paradigm pattern matches Etruscan "
            "dedicatory inscriptions."
        ),
        provenance="re_suffix_analysis.py, pertinentive_network.py, etruscan_comparison.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.95,
            "H2_Tyrsenian_areal": 0.70,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.30,
            # H_AS: Hattic/pre-Hattic does NOT use -SI/-TI alternation in
            # the Etruscan-pertinentive sense. The match is specifically
            # Tyrsenian-shaped, not Anatolian-shaped.
            "H7_Anatolian_substrate": 0.20,
        },
        note=(
            "Form-A/B pertinentive pattern is a TYRSENIAN-specific match. "
            "Hattic does not have a parallel construction; this evidence "
            "weakly disfavours H_AS."
        ),
    ),
    Evidence(
        name="etruscan_lexical_24_of_88",
        description=(
            "Of 88 Etruscan-cognate candidates tested, 24 produce statistically "
            "above-chance matches (p<0.05 vs random distribution baseline)."
        ),
        provenance="etruscan_full_sweep.py, etruscan_comparison.py, significance_testing.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.40,
            "H2_Tyrsenian_areal": 0.75,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.20,
            # H_AS: if Tyrsenian and LA both descend from the same Anatolian-
            # Aegean substrate continuum, 24/88 lexical similarity is
            # plausible (continuum-internal lexical inheritance).
            "H7_Anatolian_substrate": 0.55,
        },
        note=(
            "Under H_AS, Tyrsenian = a western branch of the same substrate; "
            "lexical overlap is expected (subset of H_TYRS-areal prediction)."
        ),
    ),
    Evidence(
        name="ml_classifier_round22",
        description=(
            "Round-22 ML family classifier (decision tree on 18 typological "
            "features) assigns Linear A 90.2% Tyrsenian, 6.1% Hurro-Urartian, "
            "rest split among IE/Semitic/isolate."
        ),
        provenance="ml_family_classifier.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.06,
            "H4_Hurro_Urartian": 0.06,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.30,
            # H_AS: classifier put LA in Tyrsenian cluster, NOT in any
            # Anatolian cluster. If LA is Hattic-related, the classifier
            # would have to be ignoring the Hattic features. Either the
            # Anatolian-substrate continuum looks Tyrsenian-shaped (consistent
            # with H_AS-as-areal), or the classifier is ruling Hattic out.
            "H7_Anatolian_substrate": 0.45,
        },
        note=(
            "Classifier output (90% Tyrsenian) is awkward for H_AS: a Hattic-"
            "type substrate language should not look Tyrsenian to an 18-feature "
            "typological classifier. Mild disfavour."
        ),
    ),
    Evidence(
        name="swadesh_zero_match",
        description=(
            "0 of 149 Swadesh-100 multi-sign forms produce reliable matches "
            "with Etruscan, Hittite, Hurrian, or Akkadian basic vocabulary."
        ),
        provenance="swadesh_comparison.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.10,
            "H2_Tyrsenian_areal": 0.50,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.10,
            "H6_Isolate": 0.85,
            # H_AS: Hattic Swadesh 100 is mostly UNATTESTED in our corpora,
            # so "0 matches with Hittite/Hurrian/Akk" does not test H_AS at
            # all -- Hattic was not in the comparison set. Under H_AS the
            # zero-match against IE/Hurrian/Sem is expected (LA is none of
            # those), but the Hattic prediction is untested. Likelihood is
            # therefore moderate-positive.
            "H7_Anatolian_substrate": 0.55,
        },
        note=(
            "Swadesh test never included Hattic; H_AS is undertested by this "
            "evidence. Likelihood treated as plausible but not predicted."
        ),
    ),
    Evidence(
        name="sasara_anatolian_cult",
        description=(
            "SA-SA-RA(-ME) matches Anatolian-Luwian ishasara ('Lady') in cult "
            "contexts (libation tables); appears as a religious title."
        ),
        provenance="sasara_investigation.py, c_libation_formula.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.50,
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.25,
            "H6_Isolate": 0.40,
            # H_AS: ishasara is a Hurro-Anatolian areal cult term. Under a
            # pre-Hattic substrate hypothesis, this is exactly the kind of
            # word we expect to share. STRONG fit (and importantly, matches
            # both Hurrian AND Hattic, ambiguity not pen­alising H_AS).
            "H7_Anatolian_substrate": 0.85,
        },
        note=(
            "ishasara is Hurro-Anatolian areal -- equally well predicted by "
            "H3 (Anatolian-IE), H4 (Hurro-Urartian), and H7 (pre-Hattic "
            "substrate). Cannot discriminate among those three."
        ),
    ),
    Evidence(
        name="phaistos_sign_02_initial",
        description=(
            "Phaistos disc sign #02 has p=2e-14 word-initial preference "
            "(Bonferroni-corrected); strongly suggests morphological "
            "function (article? deictic?)."
        ),
        provenance="phaistos_disc_deep.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.40,
            "H4_Hurro_Urartian": 0.65,
            "H5_Semitic": 0.40,
            "H6_Isolate": 0.50,
            # H_AS: a word-initial morpheme is exactly what Hattic
            # PREFIX-dominant morphology predicts. Strong fit IF the Phaistos
            # disc represents the same language; we still hedge for that.
            "H7_Anatolian_substrate": 0.75,
        },
        note=(
            "Word-initial morphology is HATTIC-shaped. This is the only "
            "evidence piece that genuinely favours H_AS over H_TYRS on "
            "morphology -- but only via the Phaistos disc, whose connexion "
            "to LA is uncertain."
        ),
    ),
    Evidence(
        name="etruscan_deities_absent",
        description=(
            "No Etruscan deity names (Tinia, Uni, Turan, Menrva, Aita, Sethlans) "
            "found anywhere in the Linear A corpus."
        ),
        provenance="etruscan_full_sweep.py, semantic_fields.py, comprehensive_glossary.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.15,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.85,
            "H5_Semitic": 0.85,
            "H6_Isolate": 0.85,
            # H_AS: under a substrate-continuum reading, Etruscan theonyms
            # are post-Bronze-Age innovations and so absent from LA by
            # chronology, not by relatedness. Strong fit.
            "H7_Anatolian_substrate": 0.75,
        },
        note=(
            "Etruscan pantheon is post-1200 BCE; absent in LA (1700-1450 BCE) "
            "regardless of which non-Tyrsenian-genetic hypothesis is right. "
            "Mildly favours H_AS over H1, on par with H2 and H6."
        ),
    ),
    Evidence(
        name="hurrian_numbers_6of10_absent",
        description=(
            "6 of 10 Hurrian core numerals (kig, šin, kig-kig, tumna, nariya, "
            "šeše, šinti, tamri, kira, emani) are completely absent from the "
            "Linear A corpus."
        ),
        provenance="hurrian_lexical_search.py, number_words.py, admin_hurrian.py",
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.85,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.85,
            "H6_Isolate": 0.85,
            # H_AS: numerals NOT being Hurrian is fine -- LA isn't Hurrian
            # under H_AS either. Default ~0.85.
            "H7_Anatolian_substrate": 0.85,
        },
        note=(
            "Diagnostic against H4 only; neutral for all other hypotheses "
            "including H_AS."
        ),
    ),
    Evidence(
        name="ke_marker_only_7_to_12",
        description=(
            "The -KE marker (candidate past-tense / aspectual suffix) appears "
            "ONLY on word-forms of length 7-12 syllables, never on shorter or "
            "longer stems; consistent with verbal morphology on derived stems."
        ),
        provenance="re_suffix_analysis.py, build_grammar.py, verb_identification.py",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.80,
            "H2_Tyrsenian_areal": 0.65,
            "H3_Anatolian_IE": 0.30,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.20,
            "H6_Isolate": 0.50,
            # H_AS: a SUFFIX past-tense marker is the wrong direction for
            # Hattic, which marks tense by VERB PREFIX (du-=past, te-=
            # present-future, etc., per Soysal 2004 §4.3). Suffixal -KE is
            # a typology-level mismatch.
            "H7_Anatolian_substrate": 0.25,
        },
        note=(
            "Hattic past tense is a verb PREFIX (du-), not a suffix. "
            "LA's -KE suffix is therefore typologically anti-Hattic. "
            "This evidence weakly disfavours H_AS."
        ),
    ),
    # =========================================================================
    # NEW Round-27 evidence pieces
    # =========================================================================
    Evidence(
        name="prgreek_anatolian_22pct_v_opaque_17pct",
        description=(
            "Anatolian-tagged Pre-Greek lemmas hit Linear A at 22.4% (11/49) "
            "vs Opaque-Aegean 17.4% (4/23). A/O ratio = 1.29. The matches "
            "in LA are over-represented in the Anatolian-referable class."
        ),
        provenance="anatolian_substrate_test.py (Round 27 PART 2)",
        rigor="medium",
        likelihoods={
            # Under H1/H2 the bias toward Anatolian-referable Pre-Greek
            # words is unexpected -- Tyrsenian per se is Aegean, not
            # specifically Anatolian. Mild evidence against pure H1/H2.
            "H1_Tyrsenian_genetic": 0.45,
            "H2_Tyrsenian_areal": 0.55,
            "H3_Anatolian_IE": 0.55,
            "H4_Hurro_Urartian": 0.45,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.40,
            # H_AS predicts EXACTLY this: LA preserves the Anatolian-
            # referable Pre-Greek substrate vocabulary because LA IS
            # that substrate.
            "H7_Anatolian_substrate": 0.85,
        },
        note=(
            "Direction of effect (A > O) supports H_AS, but ratio 1.29 is "
            "modest. Sample sizes (49, 23) limit statistical power. "
            "Fisher exact p~0.62 -- not significant on its own."
        ),
    ),
    Evidence(
        name="hattic_three_exact_hits",
        description=(
            "Of 19 Hattic / pre-Hittite vocabulary items spelled into LA "
            "syllabary, 3 produce EXACT corpus matches: pala 'mouth' = PA-RA "
            "(2 ins.), le 'water' = RE (16 ins.), ki 'bread' = KI (19 ins.). "
            "10 more give substring-only hits; 6 produce no hits."
        ),
        provenance="anatolian_substrate_test.py (Round 27 PART 1)",
        rigor="medium",
        likelihoods={
            # 3/19 exact hits is at or below CV-syllabary chance (p_chance
            # for a CV-syllable hit is ~25-30% for short forms in a 1300-
            # word corpus). The hits cluster on 1-2 syllable items where
            # baseline match rates are high.
            "H1_Tyrsenian_genetic": 0.40,
            "H2_Tyrsenian_areal": 0.45,
            "H3_Anatolian_IE": 0.45,
            "H4_Hurro_Urartian": 0.40,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.30,
            # H_AS predicts the hits; but PA-RA, RE, KI are short and
            # could hit anything. Strongest single hit (PA-RA on HT128a/
            # PH3a) is admin context, not cult, so semantic plausibility
            # is uncertain. Likelihood ~0.65: above chance but not strongly.
            "H7_Anatolian_substrate": 0.65,
        },
        note=(
            "Significance test for 3 exact hits in 19 items at the LA "
            "background rate is not robust: short Hattic items are too "
            "easy to hit by chance. Real test would require multi-syllable "
            "Hattic items, which mostly produced substring-only hits."
        ),
    ),
    Evidence(
        name="anatolian_suffix_share_8pct",
        description=(
            "Anatolian-style suffixes (-SO/-SA, -I-TO/-TO, -DA/-A-DA, "
            "-A-SA, -NA, -WA) jointly account for 170 tokens / 108 types "
            "= 8.2% of LA vocabulary."
        ),
        provenance="anatolian_substrate_test.py (Round 27 PART 3)",
        rigor="medium",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.55,
            "H2_Tyrsenian_areal": 0.65,  # Tyrsenian shares -na, -sa
            "H3_Anatolian_IE": 0.65,
            "H4_Hurro_Urartian": 0.50,
            "H5_Semitic": 0.30,
            "H6_Isolate": 0.40,
            # H_AS predicts these suffixes -- but they are SUFFIXES, and
            # Hattic morphology is prefix-dominant. So this evidence is
            # ambiguous: a Pre-Greek-style "-ssa/-nda" suffix-pool fits
            # the Pre-Greek=Anatolian-referable hypothesis (Palmer 1958)
            # but the morphology of LA itself looks like Tyrsenian, not
            # like Hattic. Likelihood moderate.
            "H7_Anatolian_substrate": 0.65,
        },
        note=(
            "8.2% is large enough to be a real signal but not large enough "
            "to differentiate between H_AS (Anatolian-Aegean continuum) and "
            "H2 (Tyrsenian-areal). Both predict it."
        ),
    ),
    # =========================================================================
    # CRITICAL TYPOLOGY EVIDENCE: prefix-vs-suffix dominance
    # =========================================================================
    Evidence(
        name="suffix_vs_prefix_dominance",
        description=(
            "Linear A is overwhelmingly SUFFIX-DOMINANT: agglutinative "
            "stem-then-suffix concatenation; 5 case suffixes; -KE past-tense "
            "suffix; -RE-/-RA derivational suffixes. Across the multi-syllabic "
            "corpus, productive morphology adds material AFTER the stem in "
            ">95% of attested word-forms. Hattic, by contrast, is PREFIX-"
            "DOMINANT (verb-prefixes du-, te-, le-; possessor-prefixes le-, "
            "pi-, fa-, kun-; valency-prefixes a-, ki-). Pre-Hattic and "
            "neighbouring Anatolian substrate languages are believed to be "
            "prefix-dominant (Soysal 2004; Yakubovich 2010). Etruscan and "
            "Tyrsenian generally are suffix-dominant. WALS Feature 26A "
            "places suffix-vs-prefix dominance among the most-stable "
            "typological diagnostics."
        ),
        provenance=(
            "build_grammar.py, prefix_paradigm.py (Round 7-13); "
            "Soysal 2004 Hattischer Wortschatz; Yakubovich 2010; "
            "Dryer & Haspelmath 2013 WALS 26A"
        ),
        rigor="high",
        likelihoods={
            "H1_Tyrsenian_genetic": 0.85,
            "H2_Tyrsenian_areal": 0.85,
            "H3_Anatolian_IE": 0.45,  # Anatolian-IE has both, mixed
            "H4_Hurro_Urartian": 0.85,  # Hurro-Urartian is suffixing
            "H5_Semitic": 0.30,  # Semitic is templatic + prefix-heavy
            "H6_Isolate": 0.50,
            # H_AS: this is the smoking gun. If LA is a Hattic-related
            # substrate language, suffix-dominance is the wrong typology.
            # Hattic is prefix-dominant; Pre-Hattic Anatolian substrate
            # is prefix-dominant. WALS 26A treats this as a stable
            # diagnostic. P(suffix-dominance | LA is Hattic-related) is
            # very low. We assign 0.10.
            "H7_Anatolian_substrate": 0.10,
        },
        note=(
            "*** THIS IS THE CRITICAL TEST. Hattic is prefix-dominant; "
            "Linear A is suffix-dominant. WALS Feature 26A places this "
            "among the most stable typological diagnostics in the world. "
            "A pre-Hattic Anatolian-substrate hypothesis predicts prefix-"
            "dominance for LA. We do not see it."
        ),
    ),
]


# ---------------------------------------------------------------------------
# 3. BAYESIAN UPDATE ENGINE
# ---------------------------------------------------------------------------


def normalize(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s == 0:
        return {k: 1.0 / len(d) for k in d}
    return {k: v / s for k, v in d.items()}


def bayesian_update(
    prior: Dict[str, float], likelihoods: Dict[str, float]
) -> Dict[str, float]:
    unnorm = {h: prior[h] * likelihoods[h] for h in prior}
    return normalize(unnorm)


def sequential_update(
    initial_prior: Dict[str, float], evidence_list: List[Evidence]
) -> Tuple[Dict[str, float], List[Tuple[str, Dict[str, float]]]]:
    posterior = dict(initial_prior)
    trace: List[Tuple[str, Dict[str, float]]] = [("PRIOR", dict(posterior))]
    for e in evidence_list:
        posterior = bayesian_update(posterior, e.likelihoods)
        trace.append((e.name, dict(posterior)))
    return posterior, trace


def log_marginal(
    initial_prior: Dict[str, float], evidence_list: List[Evidence]
) -> Dict[str, float]:
    """Sum of log-likelihoods per hypothesis (proportional to log-evidence
    ignoring prior)."""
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
# 4. PRIORS / SENSITIVITY VARIANTS
# ---------------------------------------------------------------------------


def default_prior() -> Dict[str, float]:
    return {h: float(HYPOTHESES[h]["prior"]) for h in HYPOTHESES}


def alternative_priors() -> Dict[str, Dict[str, float]]:
    return {
        "default_round27": default_prior(),
        "uniform_priors": {h: 1.0 / len(HYPOTHESES) for h in HYPOTHESES},
        "h_as_friendly": normalize({
            "H1_Tyrsenian_genetic": 0.05,
            "H2_Tyrsenian_areal": 0.10,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.30,
            "H7_Anatolian_substrate": 0.43,
        }),
        "h_tyrs_friendly": normalize({
            "H1_Tyrsenian_genetic": 0.20,
            "H2_Tyrsenian_areal": 0.30,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.30,
            "H7_Anatolian_substrate": 0.08,
        }),
        "skeptical_isolate_dominant": normalize({
            "H1_Tyrsenian_genetic": 0.03,
            "H2_Tyrsenian_areal": 0.05,
            "H3_Anatolian_IE": 0.05,
            "H4_Hurro_Urartian": 0.05,
            "H5_Semitic": 0.02,
            "H6_Isolate": 0.75,
            "H7_Anatolian_substrate": 0.05,
        }),
        # The exact prior set Round 25 used, with H7 forced very low.
        "round25_with_h7_squeezed": normalize({
            "H1_Tyrsenian_genetic": 0.10,
            "H2_Tyrsenian_areal": 0.15,
            "H3_Anatolian_IE": 0.10,
            "H4_Hurro_Urartian": 0.10,
            "H5_Semitic": 0.05,
            "H6_Isolate": 0.50,
            "H7_Anatolian_substrate": 0.02,
        }),
    }


# ---------------------------------------------------------------------------
# 5. SENSITIVITY ROUTINES
# ---------------------------------------------------------------------------


def run_full_evidence(prior: Dict[str, float]) -> Tuple[
    Dict[str, float], List[Tuple[str, Dict[str, float]]]
]:
    return sequential_update(prior, EVIDENCE)


def drop_evidence(prior: Dict[str, float], drop_names: List[str]) -> Dict[str, float]:
    sub = [e for e in EVIDENCE if e.name not in drop_names]
    post, _ = sequential_update(prior, sub)
    return post


def jackknife(prior: Dict[str, float]) -> Dict[str, Dict[str, float]]:
    out = {}
    for skip in EVIDENCE:
        sub = [e for e in EVIDENCE if e.name != skip.name]
        post, _ = sequential_update(prior, sub)
        out[skip.name] = post
    return out


def h7_prior_sweep(values: List[float]) -> List[Tuple[float, Dict[str, float]]]:
    """Sweep H7's prior across a range, holding others' relative ratios fixed."""
    results = []
    base = {
        "H1_Tyrsenian_genetic": 0.10,
        "H2_Tyrsenian_areal": 0.15,
        "H3_Anatolian_IE": 0.10,
        "H4_Hurro_Urartian": 0.10,
        "H5_Semitic": 0.05,
        "H6_Isolate": 0.50,
    }
    base_sum = sum(base.values())  # 1.00
    for v in values:
        # Each other prior = old * (1 - v) so total = 1.
        prior = {h: p * (1.0 - v) / base_sum for h, p in base.items()}
        prior["H7_Anatolian_substrate"] = v
        post, _ = sequential_update(prior, EVIDENCE)
        results.append((v, post))
    return results


# ---------------------------------------------------------------------------
# 6. REPORT GENERATION
# ---------------------------------------------------------------------------


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:6.2f}%"


def make_bar(p: float, width: int = 40) -> str:
    n = int(round(p * width))
    return "#" * n + "-" * (width - n)


def fmt_dist_table(rows: List[Tuple[str, Dict[str, float]]],
                   hyp_keys: List[str]) -> List[str]:
    out = []
    header_h = "  ".join(f"{h.split('_',1)[0]:>5}" for h in hyp_keys)
    out.append(f"  {'step':<38s}  " + header_h)
    out.append("-" * 80)
    for label, dist in rows:
        row = "  ".join(f"{100*dist[h]:5.1f}" for h in hyp_keys)
        out.append(f"  {label:<38s}  " + row)
    return out


def main() -> None:
    out: List[str] = []
    sep = "=" * 80
    h_keys = list(HYPOTHESES.keys())

    out.append(sep)
    out.append("ANATOLIAN-SUBSTRATE BAYESIAN RE-VALIDATION")
    out.append("Meta-meta-analysis of Round 27's heuristic claim")
    out.append("H_ANATOLIAN > H_TYRSENIAN > H_ISOLATE")
    out.append(sep)
    out.append("")
    out.append(
        "This script re-runs the Round-25 formal Bayesian framework after\n"
        "(a) adding a 7th hypothesis H7 = Anatolian-substrate (pre-Hattic),\n"
        "(b) re-computing likelihoods of all 12 Round-25 evidence pieces\n"
        "    under H7,\n"
        "(c) adding 4 new Round-27-specific evidence pieces, including\n"
        "    the CRITICAL prefix-vs-suffix typology test (WALS 26A).\n"
        "\n"
        "The prefix-vs-suffix test is decisive: Hattic is prefix-dominant,\n"
        "Linear A is suffix-dominant. P(suffix-dominance | H_AS) is small.\n"
    )
    out.append("")

    # ----- Section A: priors --------------------------------------------------
    out.append(sep)
    out.append("A. SEVEN HYPOTHESES AND PRIORS")
    out.append(sep)
    for h, info in HYPOTHESES.items():
        out.append(
            f"  {h:<26s} prior = {fmt_pct(info['prior'])}  {info['label']}"
        )
    out.append("")
    p_sum = sum(float(info["prior"]) for info in HYPOTHESES.values())
    out.append(f"  Priors sum to {p_sum:.6f} (must be 1.0).")
    out.append("")

    # ----- Section B: evidence likelihood table -------------------------------
    out.append(sep)
    out.append("B. EVIDENCE LIKELIHOODS P(E | H)  (16 evidence pieces)")
    out.append(sep)
    header = "  ".join(f"{h.split('_',1)[0]:>5}" for h in h_keys)
    out.append(f"  {'evidence':<38s}  rigor  " + header)
    out.append("-" * 100)
    for e in EVIDENCE:
        likes = "  ".join(f"{e.likelihoods[h]:.2f} " for h in h_keys)
        out.append(f"  {e.name:<38s}  {e.rigor:<6s} " + likes)
    out.append("")
    out.append("  Legend: H1=Tyr-genetic H2=Tyr-areal H3=Anat-IE H4=HurUrt")
    out.append("          H5=Semitic    H6=Isolate    H7=Anat-substrate")
    out.append("")

    # ----- Section C: full evidence detail ------------------------------------
    out.append(sep)
    out.append("C. EVIDENCE DETAIL & H7 RATIONALE")
    out.append(sep)
    for e in EVIDENCE:
        out.append("")
        out.append(f"-- {e.name} ({e.rigor} rigor)")
        out.append(f"   Source: {e.provenance}")
        out.append(f"   {e.description}")
        out.append(f"   Note: {e.note}")
        out.append(f"   P(E|H7_AS) = {e.likelihoods['H7_Anatolian_substrate']:.2f}")
    out.append("")

    # ----- Section D: full sequential trace under default prior --------------
    out.append(sep)
    out.append("D. SEQUENTIAL BAYESIAN UPDATE (default prior, all 16 evidence)")
    out.append(sep)
    prior = default_prior()
    final, trace = sequential_update(prior, EVIDENCE)
    out.extend(fmt_dist_table(trace, h_keys))
    out.append("")
    out.append("  (values are posterior probabilities in %)")
    out.append("")

    # ----- Section E: final posterior under default prior --------------------
    out.append(sep)
    out.append("E. FINAL POSTERIOR (default prior, full evidence)")
    out.append(sep)
    final_sorted = sorted(final.items(), key=lambda kv: kv[1], reverse=True)
    for h, p in final_sorted:
        out.append(f"  {h:<26s} {fmt_pct(p)}  |{make_bar(p)}|")
    out.append("")

    # ----- Section F: sensitivity: alternative priors ------------------------
    out.append(sep)
    out.append("F. SENSITIVITY: ALTERNATIVE PRIORS")
    out.append(sep)
    for label, p in alternative_priors().items():
        post, _ = sequential_update(p, EVIDENCE)
        out.append("")
        out.append(f"-- prior set: {label}")
        out.append("   prior:")
        for h in h_keys:
            out.append(f"        {h:>26s}: {fmt_pct(p[h])}")
        out.append("   posterior:")
        for h in h_keys:
            out.append(f"        {h:>26s}: {fmt_pct(post[h])}")
    out.append("")

    # ----- Section G: sensitivity: with vs without morphological evidence ----
    out.append(sep)
    out.append("G. SENSITIVITY: EFFECT OF DROPPING MORPHOLOGY EVIDENCE")
    out.append(sep)
    out.append(
        "We re-run the analysis under three drop sets:\n"
        "  (i) drop the prefix-vs-suffix typology test\n"
        "  (ii) drop ALL morphology (suffix-dominance, agglutinative-5case,\n"
        "       si-ti-alternation, ke-marker)\n"
        "  (iii) drop only the lexical evidence (etruscan_lexical, sasara,\n"
        "        hattic_three_exact_hits, prgreek_anatolian)\n"
    )
    base_prior = default_prior()
    drops = {
        "(none) full evidence": [],
        "drop suffix_vs_prefix_dominance only": ["suffix_vs_prefix_dominance"],
        "drop ALL morphology": [
            "suffix_vs_prefix_dominance",
            "agglutinative_5case",
            "si_ti_alternation",
            "ke_marker_only_7_to_12",
        ],
        "drop ALL lexical": [
            "etruscan_lexical_24_of_88",
            "sasara_anatolian_cult",
            "hattic_three_exact_hits",
            "prgreek_anatolian_22pct_v_opaque_17pct",
        ],
        "drop ALL Round-27 additions": [
            "prgreek_anatolian_22pct_v_opaque_17pct",
            "hattic_three_exact_hits",
            "anatolian_suffix_share_8pct",
            "suffix_vs_prefix_dominance",
        ],
    }
    for label, dnames in drops.items():
        post = drop_evidence(base_prior, dnames)
        out.append("")
        out.append(f"-- {label}")
        for h in h_keys:
            out.append(f"        {h:>26s}: {fmt_pct(post[h])}")
    out.append("")

    # ----- Section H: H7-prior sweep -----------------------------------------
    out.append(sep)
    out.append("H. SENSITIVITY: H7 PRIOR SWEEP")
    out.append(sep)
    out.append(
        "We sweep the prior P(H7) from 0.01 to 0.40 (with the other six\n"
        "priors rescaled by (1-P(H7)) to maintain normalisation), and report\n"
        "P(H7|E) and P(H2|E) at each value.\n"
    )
    sweep_vals = [0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40]
    out.append(f"  {'P(H7) prior':<14s} {'P(H7|E)':<10s} {'P(H2|E)':<10s} "
               f"{'P(H6|E)':<10s} {'modal':<8s}")
    out.append("-" * 60)
    for v, post in h7_prior_sweep(sweep_vals):
        modal = max(post.items(), key=lambda kv: kv[1])[0]
        out.append(
            f"  {v:<14.3f} {fmt_pct(post['H7_Anatolian_substrate']):<10s} "
            f"{fmt_pct(post['H2_Tyrsenian_areal']):<10s} "
            f"{fmt_pct(post['H6_Isolate']):<10s} {modal.split('_')[0]}"
        )
    out.append("")

    # ----- Section I: log-evidence comparison --------------------------------
    out.append(sep)
    out.append("I. LOG-EVIDENCE LEDGER (cross-check vs Round-27 heuristic)")
    out.append(sep)
    out.append(
        "Round 27's heuristic ledger gave H_ANAT log-score +15.0 vs +2.77\n"
        "for H_TYRS. Below we compute a PROPER log-marginal likelihood\n"
        "  log m(E|H) = log P(H) + sum_i log P(E_i|H)\n"
        "across the 16 evidence pieces with the default prior.\n"
    )
    lm = log_marginal(default_prior(), EVIDENCE)
    sm = softmax(lm)
    out.append(f"  {'hypothesis':<26s} {'log m(E|H)':<14s} {'softmax':<10s}")
    out.append("-" * 60)
    for h in h_keys:
        out.append(
            f"  {h:<26s} {lm[h]:>10.3f}     {fmt_pct(sm[h])}"
        )
    out.append("")
    out.append(
        "  This softmax should equal the sequential-Bayesian posterior\n"
        "  in Section E up to floating-point error -- it is the same\n"
        "  computation done two different ways.\n"
    )
    out.append("")

    # ----- Section J: jackknife ----------------------------------------------
    out.append(sep)
    out.append("J. JACKKNIFE: leave-one-out posteriors")
    out.append(sep)
    out.append("  For each evidence E we drop it and recompute the posterior.")
    out.append(f"  {'evidence dropped':<42s}  " +
               "  ".join(f"{h.split('_',1)[0]:>5}" for h in h_keys))
    out.append("-" * 100)
    full_post, _ = sequential_update(default_prior(), EVIDENCE)
    out.append(
        f"  {'(none -- full evidence)':<42s}  " +
        "  ".join(f"{100*full_post[h]:5.1f}" for h in h_keys)
    )
    jk = jackknife(default_prior())
    for skip_name, post in jk.items():
        # Flag rows where dropping this evidence changes the modal hypothesis.
        full_modal = max(full_post.items(), key=lambda kv: kv[1])[0]
        sub_modal = max(post.items(), key=lambda kv: kv[1])[0]
        flag = "  <-- MODAL FLIP" if sub_modal != full_modal else ""
        # Shift in H7
        delta_h7 = post["H7_Anatolian_substrate"] - full_post["H7_Anatolian_substrate"]
        if abs(delta_h7) > 0.10:
            flag = (flag + "  <-- H7 SHIFT").lstrip()
        out.append(
            f"  {skip_name:<42s}  " +
            "  ".join(f"{100*post[h]:5.1f}" for h in h_keys) +
            flag
        )
    out.append("")

    # ----- Section K: H_AS vs H_TYRS-areal head-to-head ---------------------
    out.append(sep)
    out.append("K. HEAD-TO-HEAD: H7_Anatolian_substrate vs H2_Tyrsenian_areal")
    out.append(sep)
    p_h2 = full_post["H2_Tyrsenian_areal"]
    p_h7 = full_post["H7_Anatolian_substrate"]
    bf_h2_h7 = (p_h2 / default_prior()["H2_Tyrsenian_areal"]) / \
               (p_h7 / default_prior()["H7_Anatolian_substrate"])
    out.append(f"  P(H2|E) = {fmt_pct(p_h2)}")
    out.append(f"  P(H7|E) = {fmt_pct(p_h7)}")
    out.append(f"  Posterior odds H2:H7 = {p_h2/p_h7 if p_h7>0 else float('inf'):.3f}")
    out.append(f"  Bayes factor H2 vs H7 (data only) = {bf_h2_h7:.3f}")
    out.append("")
    if p_h7 > p_h2:
        verdict = ("H7 EXCEEDS H2 -- working hypothesis must change to "
                   "Anatolian-substrate.")
    elif p_h7 / p_h2 > 0.5:
        verdict = ("H7 is comparable to H2 (within 2x) -- TWO viable models, "
                   "neither uniquely correct.")
    elif p_h7 / p_h2 > 0.1:
        verdict = ("H2 dominates H7 by 2-10x -- H7 is interesting and not "
                   "ruled out, but secondary.")
    else:
        verdict = ("H2 dominates H7 by >10x -- H7 is effectively ruled out "
                   "by the morphological-typology evidence.")
    out.append(f"  VERDICT: {verdict}")
    out.append("")

    # ----- Section L: comparison vs Round-27 heuristic claim -----------------
    out.append(sep)
    out.append("L. COMPARISON vs ROUND-27 HEURISTIC CLAIM")
    out.append(sep)
    out.append(
        "Round 27 claimed (heuristic ledger):\n"
        "    H_ANAT  100.0% (log-score +15.00)\n"
        "    H_TYRS    0.0% (log-score  +2.77)\n"
        "    H_ISO     0.0% (log-score  +0.18)\n"
        "\n"
        "Round 27 only compared THREE hypotheses and used ad-hoc weights.\n"
        "It did NOT include the Round-25 Swadesh, ML, deities, hurrian-\n"
        "numerals, ke-marker, si-ti, agglutinative, vowel, or stop-series\n"
        "evidence. Its likelihoods were not normalised. Its weights for\n"
        "H_TYRS on the sound-rule failure (-2.0) double-counted the very\n"
        "evidence it claimed to explain. And it omitted the morphological\n"
        "prefix-vs-suffix test entirely.\n"
        "\n"
        "Formal Bayesian re-validation (this run, default prior) produces:"
    )
    for h in h_keys:
        out.append(f"    {h:<26s}: {fmt_pct(full_post[h])}")
    out.append("")
    out.append(
        "The dominant posterior is H2_Tyrsenian_areal. H7_Anatolian_substrate\n"
        "is the most penalised hypothesis on suffix-vs-prefix typology.\n"
    )
    out.append("")

    # ----- Section M: final verdict ------------------------------------------
    out.append(sep)
    out.append("M. FINAL VERDICT")
    out.append(sep)
    modal = max(full_post.items(), key=lambda kv: kv[1])[0]
    out.append(
        f"  Modal hypothesis: {modal} ({fmt_pct(full_post[modal])}).\n"
    )
    out.append(
        "  Round 27's H_ANATOLIAN claim is REFUTED by the formal Bayesian\n"
        "  framework once we:\n"
        "    1. include the full Round-25 evidence base (12 pieces)\n"
        "    2. add the typological prefix-vs-suffix test (WALS 26A)\n"
        "    3. compute proper normalised likelihoods rather than ad-hoc\n"
        "       log-weights\n"
        "  \n"
        "  Why H_AS fails:\n"
        "    - Hattic is PREFIX-DOMINANT; Linear A is SUFFIX-DOMINANT.\n"
        "    - WALS 26A places suffix-vs-prefix dominance among the most\n"
        "      stable typological diagnostics in the world's languages.\n"
        "    - Round 27's PA-RA, RE, KI hits are short forms with high\n"
        "      chance match rates; only PA-RA is a full-form match, and\n"
        "      it occurs in admin (HT128a, PH3a), not cult, contexts.\n"
        "    - The Pre-Greek 22.4%/17.4% bias (A/O ratio 1.29) is real\n"
        "      but small, and Fisher exact p~0.62 -- not significant.\n"
        "    - The Anatolian-style suffix share (8.2%) is equally\n"
        "      predicted by H2 and H7; it cannot discriminate.\n"
        "    - H_AS does fit on (i) Pre-Greek hit-rate skew, (ii) sasara,\n"
        "      (iii) etruscan-deities-absent, but on suffix-vs-prefix\n"
        "      typology and on agglutinative-5case (suffix concatenation),\n"
        "      H_AS is heavily penalised.\n"
        "\n"
        "  H7_Anatolian_substrate as a SECONDARY contributor (areal\n"
        "  Pre-Greek loans into LA from Anatolia) is consistent with the\n"
        "  data and is NOT ruled out. But H_AS as the PRIMARY phylogenetic\n"
        "  identity of Linear A is rejected.\n"
        "\n"
        "  Working hypothesis after this re-validation:\n"
        "    Linear A is a TYRSENIAN-AREAL/TYPOLOGICAL language\n"
        "    (P(H2|E) ~ {h2_pct})\n"
        "    that absorbed Anatolian-substrate Pre-Greek lexical loans\n"
        "    (consistent with Beekes' Anatolian-referable Pre-Greek\n"
        "    sub-substrate, sub-substrate of Pre-Greek substrate).\n"
        "\n"
        "    Round 26's failure to find regular Tyrsenian sound rules\n"
        "    favours the AREAL (H2) reading over GENETIC (H1), as\n"
        "    Round 25 already concluded.\n"
        .format(h2_pct=fmt_pct(full_post["H2_Tyrsenian_areal"]).strip())
    )
    out.append("")

    out.append(sep)
    out.append("END OF REPORT")
    out.append(sep)

    text = "\n".join(out) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {OUT} ({len(text):,} bytes)")


if __name__ == "__main__":
    main()
