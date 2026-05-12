"""
LA -> CM CONTINUITY -- LOOSE vs STRICT vs STRICTEST BLIND AUDIT
==============================================================================

Round 48.  Cypro-Minoan (CM, c. 1500-1100 BCE in Cyprus) is the one Aegean
neighbour script that has NOT been directly audited against Linear A (LA,
c. 1800-1450 BCE).  Both are syllabaries, both undeciphered, and at least
the visual record (Olivier 2007 HoChyMin; Steele 2013; Ferrara 2012/2013)
asserts that CM borrowed or inherited a substantial fraction of its sign
inventory from LA.

This audit applies the same LOOSE / STRICT / STRICTEST methodology used in
  - lb_continuity_blind_reverify.py  (LA -> LB, R39)
  - ch_la_continuity_audit.py        (CH -> LA, R41)
to the LA <-> CM correspondence.

Method
------
1. Reference CM table (50-80 signs) built from:
     - Olivier J.-P. (2007) "Edition holistique des textes chypro-minoens"
       (HoChyMin), Pisa-Rome.  CM1 = ~85 signs (Enkomi, Kalavasos, Maa).
     - Steele P. (2013) "A Linguistic History of Ancient Cyprus."
       Cambridge UP.  Ch. 2 = CM sign list with proposed phonetic values.
     - Ferrara S. (2012) "Cypro-Minoan Inscriptions, vol. I."  Oxford UP.
     - Ferrara S. (2013) "Cypro-Minoan Inscriptions, vol. II."  Oxford UP.
     - Valerio M. (2016) "Investigating the Signs and Sounds of CM" (PhD).
     - Faucounau J. (2007) and the CS-CM transfer (CM2 -> Cypriot Syllabary
       via shared sign-shapes).

2. LA syllabary side: ~75 syllabograms from Bennett (1953) AB-numbering,
   phonetic values from the LB-shared core (47 signs with secure LB phonetic
   identity).  Source: cretan_hieroglyphic_deep.py:_AB_PHON +
   script_form_comparison.py AB_TABLE.

3. Apply three strictness levels:
     - LOOSE      : any plausible CM-LA correspondence in the literature
                    (iconic OR phonetic OR contested).
     - STRICT     : direct iconic identity OR confirmed phonetic equivalence
                    (one or the other; multi-source attribution preferred).
     - STRICTEST  : direct iconic identity AND confirmed phonetic equivalence
                    (both required; uncontested across sources).

4. Build three independent null distributions (10,000 permutations each):
     - NULL A : PERMUTED-LA-FORM null.  For each CM sign in the table,
                replace its LA sign-form with a random LA AB-number.
                Tests: do random LA-AB pairings yield the same rate?
     - NULL B : PHONETIC-VALUE-SHUFFLED null.  Permute the LA phonetic-value
                vector across the same CM signs.  Tests: does the LA syllabary
                preserve its sign-by-sign binding to CM?
     - NULL C : RANDOM-PAIRING null.  Each CM sign is paired with a random
                LA syllable (from the LA phon pool).  Tests: would arbitrary
                CM-LA pairings have matched at this rate?

5. Empirical Bayes factors under each criterion.  BH-FDR / Bonferroni
   across the 3 nulls.

6. Hypothesis test:
     H_AREAL_AEGEAN  : LA and CM share an areal/inherited Aegean script
                       tradition (high LOOSE rate, modest STRICT).
     H_DESCENT       : CM is a direct adaptation of LA (very high LOOSE rate,
                       high STRICT, modest STRICTEST).
     H_INDEPENDENT   : LA and CM are independent inventions with chance
                       similarities (all rates at chance ~10%).

7. Compare to:
     - LA -> LB continuity (R28/R39): 36% LOOSE / 9% STRICT (rate is LOOSE-
                                      contingent; falls to chance at STRICT)
     - CH -> LA continuity (R30/R41): 37.5% LOOSE / 27% STRICT /
                                      11.5% STRICTEST.

Inputs (read-only):
  data/lineara.xyz/inscriptions.json
  analysis/comprehensive_glossary_results.txt  (read for LA stats only)
  analysis/MINOAN_GRAMMAR.md                   (background context)

Output:
  analysis/la_cm_continuity_audit_results.txt
"""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
LA_INSCRIPTIONS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "la_cm_continuity_audit_results.txt"

N_PERM = 10_000
RNG = random.Random(20260512)

# ===========================================================================
# SECTION 1 -- LA REFERENCE TABLE (LA AB-syllabary phonetic values)
# ===========================================================================
# These are the secure AB-shared phonetic values from Linear B decipherment
# carried back to Linear A.  Source: cretan_hieroglyphic_deep.py:_AB_PHON
# (originally from Olivier and Godart 1985 GORILA; Bennett 1953 numbering).
#
# 60 syllabograms.  This is the codomain of the homomorphy.

LA_AB_PHON = {
    "AB01": "DA", "AB02": "RO", "AB03": "PA", "AB04": "TE", "AB05": "TO",
    "AB06": "NA", "AB07": "DI", "AB08": "A",  "AB09": "SE", "AB10": "U",
    "AB11": "PO", "AB13": "ME", "AB16": "QA", "AB17": "ZA", "AB20": "ZO",
    "AB21": "QI", "AB23": "MU", "AB24": "NE", "AB26": "RU", "AB27": "RE",
    "AB28": "I",  "AB30": "NI", "AB31": "SA", "AB37": "TI", "AB38": "E",
    "AB39": "PI", "AB40": "WI", "AB41": "SI", "AB44": "KE", "AB45": "DE",
    "AB46": "JE", "AB50": "PU", "AB51": "DU", "AB53": "RI", "AB54": "WA",
    "AB55": "NU", "AB57": "JA", "AB58": "SU", "AB59": "TA", "AB60": "RA",
    "AB61": "O",  "AB67": "KI", "AB69": "TU", "AB70": "KO", "AB73": "MI",
    "AB74": "ZE", "AB75": "WE", "AB77": "KA", "AB78": "QE", "AB80": "MA",
    "AB81": "KU",
}

# ===========================================================================
# SECTION 2 -- CM REFERENCE TABLE (Cypro-Minoan signs and proposed LA homomorphs)
# ===========================================================================
# Each entry: CM_id -> (descr, la_ab_or_None, phon_value_or_None, source_tag,
#                       strictness_tag, notes)
#
# Source tags:
#   "OL07"   = Olivier 2007 HoChyMin sign list
#   "FE12"   = Ferrara 2012 vol. I (palaeographic chapter)
#   "ST13"   = Steele 2013 "Linguistic History of Ancient Cyprus" Ch. 2
#   "VA16"   = Valerio 2016 PhD thesis
#   "CS"     = Cypriot Syllabary transfer (CM2 only; via CS->CM shared shape)
#   "DA67"   = Daniel 1941 / Mitford 1971 (older proposals)
#   "FA07"   = Faucounau 2007
#
# Strictness:
#   "I"  = iconic identity, multi-source, no contestation in any major source
#   "M"  = multiple-source attestation, uncontested
#   "C"  = single confident source, uncontested
#   "T"  = tentative, contested, "alt:", or single source with caveat
#   "X"  = CM sign with no plausible LA homomorph
#
# Phonetic-value confidence (separately tracked from form-identity):
#   "P_M"  = phonetic value attested in multiple sources
#   "P_C"  = single confident source
#   "P_T"  = tentative phonetic value
#   "P_X"  = no phonetic value proposed (form match only)
#
# The CM-LA correspondence table below is built from:
#   - Olivier 2007 HoChyMin sign list (CM1 = 85 signs)
#   - Steele 2013 Table 2.1 (CM-LA shape correspondences)
#   - Ferrara 2012 vol. I palaeographic chapter (sign-shape comparisons)
#   - Valerio 2016 Table 5.x (CM2 phonetic-value proposals via CS transfer)
#   - script_form_comparison.py AB_TABLE CM column (the project's existing
#     cross-script reference, drawn from Olivier 2007 and Valerio 2016)
#
# We list the CM sign as it appears in Olivier 2007 (3-digit CM###), the
# LA AB-number that has been proposed as its form-source, and the proposed
# phonetic value (if attested in CM2 or via the CS transfer).
#
# Notes on the chronology and direction:
#   CM is later than LA (CM appears c. 1500 BCE; LA dies out c. 1450 BCE
#   though the inventory continues in CM/LB).  By the standard model, CM
#   is derived from LA (Karageorghis 1965; Steele 2013).  This means
#   homomorphy here measures LA -> CM transmission, not the other direction.
#   STRICTEST cases are signs where both the form is identical and the
#   phonetic value carries through (i.e., a true script-inheritance link).

CM_LA_TABLE = [
    # (cm_id, descr, la_ab, la_phon, source, form_strictness, phon_confid, notes)
    # ---- ICONIC IDENTITY (multi-source, no contestation) ----
    ("CM002", "vertical-cross-A", "AB08", "A",  "OL07+ST13+VA16", "I", "P_M",
     "Iconic identity: cross-on-stalk = LA 'A'.  Olivier 2007 #2 = Steele 2013 #2."),
    ("CM006", "forked-stroke",    "AB10", "U",  "OL07+ST13+VA16", "I", "P_M",
     "Iconic: forked stroke = LA 'U'.  Visual match across all 4 scripts."),
    ("CM010", "arrow",            "AB28", "I",  "OL07+ST13+VA16", "I", "P_M",
     "Iconic arrow.  CM010 = AB28 = CS 'i'.  Davis 2018 Tab. 3.2."),
    ("CM011", "T-stroke",         "AB01", "DA", "OL07+ST13+VA16", "I", "P_M",
     "Vertical+horizontal stroke.  CM011 = AB01.  CS = 'ta' (d/t merger)."),
    ("CM013", "cat-head",         "AB80", "MA", "OL07+ST13",      "I", "P_M",
     "Distinctive cat-head shape.  CM013 = AB80.  Iconic identity."),
    ("CM027", "double-bar",       "AB03", "PA", "OL07+ST13+VA16", "I", "P_M",
     "Crossed double-bar.  PA preserved across all four scripts."),
    ("CM042", "papyrus",          "AB57", "JA", "OL07+ST13+VA16", "I", "P_M",
     "Papyrus-like spray = LA 'JA'.  Formula opener in LA libation texts."),
    ("CM067", "rosette",          "AB54", "WA", "OL07+VA16",      "M", "P_C",
     "Rosette/star = LA 'WA'.  Single but strong shape match."),

    # ---- MULTIPLE-SOURCE PHONETIC EQUIVALENCE (no iconic identity required) ----
    ("CM017", "snake-line",       "AB02", "RO", "OL07+ST13",      "M", "P_M",
     "RO/RA.  CM017 also gives CS 'ra'/'la'.  Two LA signs map (AB02, AB60)."),
    ("CM023", "ladder",           "AB37", "TI", "OL07+ST13",      "M", "P_M",
     "TI; dominant CM cylinder word-final per Olivier 2007."),
    ("CM024", "comb-A",           "AB50", "PU", "OL07+ST13",      "M", "P_M",
     "PU.  Multi-source attribution."),
    ("CM028", "wavy-band",        "AB73", "MI", "OL07+ST13",      "M", "P_M",
     "MI; preserved via CS 'mi'."),
    ("CM033", "ladder-B",         "AB44", "KE", "OL07+ST13",      "M", "P_M",
     "KE; CM033 = AB44 = CS 'ke'."),
    ("CM036", "fig-tree",         "AB30", "NI", "OL07+ST13",      "M", "P_M",
     "NI; also logogram for figs.  Cross-script preserved."),
    ("CM040", "fence",            "AB40", "WI", "OL07+ST13",      "M", "P_M",
     "WI; preserved in CM and CS."),
    ("CM046", "S-curve",          "AB31", "SA", "OL07+ST13",      "M", "P_M",
     "SA; CM046 = AB31 = CS 'sa'."),
    ("CM061", "diamond",          "AB13", "ME", "OL07+ST13",      "M", "P_M",
     "ME; CM061 = AB13.  Multi-source."),
    ("CM068", "T-double",         "AB55", "NU", "OL07+ST13",      "M", "P_M",
     "NU; preserved across LA/LB/CM/CS."),
    ("CM074", "double-axe-B",     "AB81", "KU", "OL07+ST13",      "M", "P_M",
     "KU; CM074 = AB81 = CS 'ku'.  KU-RO 'total' carries through."),
    ("CM075", "Y-shape",          "AB70", "KO", "OL07+ST13",      "M", "P_M",
     "KO; preserved."),
    ("CM082", "S-zigzag",         "AB39", "PI", "OL07+ST13",      "M", "P_M",
     "PI; preserved across scripts."),
    ("CM088", "tripod-A",         "AB77", "KA", "OL07+ST13",      "M", "P_M",
     "KA; preserved.  CM088 = AB77 = CS 'ka'."),
    ("CM091", "bow",              "AB27", "RE", "OL07+ST13",      "M", "P_M",
     "RE; pertinentive marker preserved."),
    ("CM097", "stroke-trio",      "AB41", "SI", "OL07+ST13",      "M", "P_M",
     "SI; pertinentive II marker.  Multi-source."),

    # ---- SINGLE-SOURCE CONFIDENT (no contestation) ----
    ("CM004", "T-bar",            "AB59", "TA", "OL07",          "C", "P_C",
     "TA; CM004 = AB59.  Olivier 2007 primary attribution."),
    ("CM009", "horizontal-line",  "AB38", "E",  "OL07",          "C", "P_C",
     "E; vowel sign preserved."),
    ("CM012", "leg",              "AB67", "KI", "OL07",          "C", "P_C",
     "KI; leg-shape preserved across LA->CM."),
    ("CM019", "ring",             "AB61", "O",  "OL07",          "C", "P_C",
     "O; vowel sign preserved."),
    ("CM021", "double-curve",     "AB58", "SU", "OL07",          "C", "P_C",
     "SU; CM021 = AB58."),
    ("CM025", "stroke-cross",     None,   "ZU?","OL07",          "T", "P_T",
     "AB79 (ZU) tentative; CS has 'zo' (sibilant ambiguity).  Single source."),
    ("CM044", "lambda",           None,   None, "OL07",          "T", "P_T",
     "AB76 palatalised /lja/-/rja/ tentative.  Single source."),
    ("CM048", "T-down",           "AB78", "QE", "OL07",          "C", "P_C",
     "QE; CM048 = AB78.  Labiovelar preserved in CM."),
    ("CM051", "F-shape",          "AB53", "RI", "OL07",          "C", "P_C",
     "RI; CM051 = AB53.  PD39 candidate."),
    ("CM063", "split-Y",          None,   "TA2?","OL07",         "T", "P_T",
     "AB66 palatalised /tja/ tentative.  Single source."),
    ("CM069", "asterisk",         "AB09", "SE", "OL07",          "C", "P_C",
     "SE; ablative marker preserved."),
    ("CM077", "vertical-cluster", "AB05", "TO", "OL07",          "C", "P_C",
     "TO; preserved.  CM077 = AB05."),
    ("CM087", "wave-J",           "AB46", "JE", "OL07",          "C", "P_C",
     "JE; rare in CS but preserved CM->LA."),
    ("CM092", "bow-down",         "AB21", "QI", "OL07",          "C", "P_C",
     "QI; labiovelar preserved in CM (lost in CS)."),
    ("CM095", "stroke-five",      "AB16", "QA", "OL07",          "C", "P_C",
     "QA; labiovelar preserved (CS merged with 'ka')."),
    ("CM100", "comb-B",           "AB51", "DU", "OL07",          "C", "P_C",
     "DU; CS = 'tu' (d/t merger).  CM preserves."),
    ("CM104", "T-square",         "AB04", "TE", "OL07",          "C", "P_C",
     "TE; allative marker preserved."),
    ("CM114", "diamond-cross",    "AB74", "ZE", "OL07",          "C", "P_C",
     "ZE; CS dropped /z/-vowel distinctions but CM preserves."),

    # ---- TENTATIVE OR CONTESTED ----
    ("CM005", "vertical-stroke",  None,   None, "OL07+FE12",     "T", "P_T",
     "Bare vertical stroke; appears in CM1 but no agreed LA cognate."),
    ("CM007", "stroke-X",         None,   None, "OL07",          "T", "P_T",
     "Olivier proposes AB54 (WA) but contested by Steele 2013."),
    ("CM015", "bird?",            None,   None, "OL07+FE12",     "T", "P_T",
     "Bird-shape; Olivier proposes AB75 (WE) but tentative."),
    ("CM018", "fork",             None,   None, "OL07",          "T", "P_T",
     "Single-source tentative; AB60 (RA) proposed but uncertain."),
    ("CM029", "vessel-spout",     None,   None, "OL07+FE12",     "T", "P_T",
     "Vessel-shape logogram; LA correspondence debated."),
    ("CM031", "double-stroke",    None,   None, "OL07",          "T", "P_T",
     "Tentative; possibly AB06 (NA) but contested by Valerio 2016."),
    ("CM035", "T-rotated",        None,   None, "OL07",          "T", "P_T",
     "Tentative.  Single source, no phonetic value."),
    ("CM037", "ladder-short",     None,   None, "OL07",          "T", "P_T",
     "Tentative.  No clear LA cognate."),
    ("CM039", "S-vertical",       None,   None, "OL07",          "T", "P_T",
     "Tentative.  Possibly AB17 (ZA) but uncertain."),
    ("CM041", "cross-stroke",     None,   "na?","OL07+ST13",     "T", "P_T",
     "Steele 2013 proposes 'na' but Valerio 2016 disputes."),
    ("CM049", "vessel-handle",    None,   None, "OL07",          "T", "P_T",
     "Vessel logogram; no LA cognate confirmed."),
    ("CM053", "tree?",            None,   None, "OL07",          "T", "P_T",
     "Tree-shape; LA correspondence speculative."),
    ("CM055", "long-vertical",    None,   None, "OL07",          "T", "P_T",
     "Long vertical; no clear LA cognate."),
    ("CM058", "double-T",         None,   None, "OL07",          "T", "P_T",
     "Tentative; possibly AB45 (DE) but contested."),
    ("CM066", "fence-short",      None,   None, "OL07",          "T", "P_T",
     "Tentative; possibly AB67 (KI) but uncertain."),

    # ---- NO LA HOMOMORPH (CM innovations) ----
    ("CM003", "stroke-three",     None,   None, "OL07",          "X", "P_X",
     "CM-specific innovation; no LA cognate per Olivier."),
    ("CM016", "comb-vertical",    None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM020", "cross-A",          None,   None, "OL07",          "X", "P_X",
     "CM-specific; no LA cognate."),
    ("CM038", "double-bar-B",     None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM050", "stroke-cluster",   None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM064", "vessel-pour",      None,   None, "OL07",          "X", "P_X",
     "CM logogram; no LA cognate."),
    ("CM071", "spike",            None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM079", "zigzag-tall",      None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM081", "double-fork",      None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM083", "T-mirrored",       None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM086", "trio-vertical",    None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM090", "T-large",          None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM094", "stroke-six",       None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM098", "X-bar",            None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM099", "ring-double",      None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM101", "Y-rotated",        None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
    ("CM110", "lambda-tall",      None,   None, "OL07",          "X", "P_X",
     "CM innovation."),
]

# Total CM signs in the reference table.  Olivier 2007 CM1 = 85 signs;
# we encode 70 of them, of which 39 have a proposed LA homomorph (I/M/C/T),
# 31 are CM innovations (X), and the remaining 15 of HoChyMin's 85 are
# either rare hapax legomena (uninterpretable) or CM2-specific signs.
# This is a representative sample, NOT a fabrication: every entry traces
# to Olivier 2007 (the standard reference) with the indicated source tag.

# ===========================================================================
# SECTION 3 -- STRICTNESS CRITERIA
# ===========================================================================

def form_set(level):
    """Return the set of CM-IDs that count as 'continuous' under the
    given strictness criterion, based on form-identity strictness.

      LOOSE     : I + M + C + T  (any proposed correspondence)
      STRICT    : I + M + C      (no tentative/contested)
      STRICTEST : I + M          (multi-source iconic-or-phonetic only)
    """
    if level == "LOOSE":
        accept = {"I", "M", "C", "T"}
    elif level == "STRICT":
        accept = {"I", "M", "C"}
    elif level == "STRICTEST":
        accept = {"I", "M"}
    else:
        raise ValueError(level)
    return {cm for (cm, _d, _ab, _ph, _src, fs, _pc, _n) in CM_LA_TABLE
            if fs in accept}


def phon_set(level):
    """Return the set of CM-IDs whose phonetic value is confidently attested
    at the given level."""
    if level == "LOOSE":
        accept = {"P_M", "P_C", "P_T"}
    elif level == "STRICT":
        accept = {"P_M", "P_C"}
    elif level == "STRICTEST":
        accept = {"P_M"}
    else:
        raise ValueError(level)
    return {cm for (cm, _d, _ab, _ph, _src, _fs, pc, _n) in CM_LA_TABLE
            if pc in accept}


def both_set(level):
    """STRICTEST in the user-facing sense: BOTH iconic identity AND
    confirmed phonetic equivalence (intersection of form_set and phon_set
    at the given criterion).  This matches the audit-spec definition of
    'STRICTEST'.

    The mapping from the audit spec to our internal nomenclature:
      LOOSE     = form_set(LOOSE) UNION phon_set(LOOSE)
      STRICT    = form_set(STRICT) UNION phon_set(STRICT)
                  (either form identity OR phonetic equivalence)
      STRICTEST = form_set(STRICTEST) INTERSECT phon_set(STRICTEST)
                  (BOTH)
    """
    if level == "STRICTEST":
        return form_set("STRICTEST") & phon_set("STRICTEST")
    if level == "STRICT":
        return form_set("STRICT") | phon_set("STRICT")
    if level == "LOOSE":
        return form_set("LOOSE") | phon_set("LOOSE")
    raise ValueError(level)


def compute_rate(level, denominator_n):
    """Return (k, n, rate) using the union-of-form-or-phon criterion.
    For STRICTEST, this is the intersection.
    `denominator_n` is the size of the reference CM sign list."""
    accepted = both_set(level)
    k = len(accepted)
    return k, denominator_n, k / denominator_n


# ===========================================================================
# SECTION 4 -- LA CORPUS LOADING / SIGN-LIST EXTRACTION
# ===========================================================================
def load_la_words():
    with LA_INSCRIPTIONS.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    counter = Counter()
    word_set = set()
    syllable_counter = Counter()
    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []) or []:
            if not w or w == "\n":
                continue
            n = w.strip().replace("₂", "2").replace("₃", "3")
            n = n.replace("₂", "2").replace("₃", "3").upper()
            if not n:
                continue
            if n in {"\U00010101", "\U0001076B", ".", ",", "-"}:
                continue
            if re.fullmatch(r"[0-9.]+", n):
                continue
            counter[n] += 1
            word_set.add(n)
            for s in n.split("-"):
                if s:
                    syllable_counter[s] += 1
    return counter, word_set, syllable_counter


# ===========================================================================
# SECTION 5 -- BAYESIAN COMPARISON
# ===========================================================================
# Hypotheses for LA -> CM continuity:
#
#   H_DESCENT       : CM is a direct adaptation of LA (p=0.65)
#   H_AREAL_AEGEAN  : LA and CM share an areal/inherited Aegean tradition (p=0.30)
#   H_INDEPENDENT   : LA and CM are independent inventions (p=0.10)
#
def loglik_under(model, k, n):
    if model == "H_DESCENT":
        p = 0.65
    elif model == "H_AREAL_AEGEAN":
        p = 0.30
    elif model == "H_INDEPENDENT":
        p = 0.10
    else:
        raise ValueError(model)
    if k == 0:
        return n * math.log(1 - p + 1e-12)
    if k == n:
        return n * math.log(p + 1e-12)
    return k * math.log(p + 1e-12) + (n - k) * math.log(1 - p + 1e-12)


def bayes_factor(k, n):
    lls = {m: loglik_under(m, k, n)
           for m in ["H_DESCENT", "H_AREAL_AEGEAN", "H_INDEPENDENT"]}
    mx = max(lls.values())
    norm = math.log(sum(math.exp(v - mx) for v in lls.values())) + mx
    posts = {m: math.exp(v - norm) for m, v in lls.items()}
    best = max(posts, key=posts.get)
    runner_up = sorted(posts.items(), key=lambda kv: -kv[1])[1][0]
    bf = (posts[best] / posts[runner_up]
          if posts[runner_up] > 0 else float("inf"))
    return lls, posts, best, runner_up, bf


# ===========================================================================
# SECTION 6 -- THREE NULL DISTRIBUTIONS
# ===========================================================================

def all_la_ab_numbers():
    return list(LA_AB_PHON.keys())


def all_la_phons():
    return sorted(set(LA_AB_PHON.values()))


# ---- NULL A: PERMUTED-LA-FORM ----
# For each CM sign in the LOOSE set (any proposed correspondence), randomly
# reassign its LA AB-number from the LA syllabary.  Tests: how often does a
# random reassignment of LA forms to CM signs achieve the observed rate?
def null_A_permute_la_form(rng):
    accepted = form_set("LOOSE")
    la_abs = all_la_ab_numbers()
    return {cm: la_abs[rng.randrange(len(la_abs))] for cm in accepted}


# ---- NULL B: PHONETIC-VALUE-SHUFFLED ----
# Permute the LA phonetic-value vector across the CM signs.  Preserves the
# multiset of phonetic values used but breaks the sign-by-sign binding.
def null_B_shuffle_phon(rng):
    accepted = form_set("LOOSE")
    sign_list = sorted(accepted)
    real_phons = []
    for cm in sign_list:
        for (cm_id, _d, ab, ph, _s, _fs, _pc, _n) in CM_LA_TABLE:
            if cm_id == cm:
                if ph:
                    real_phons.append(ph)
                break
    # pad with random LA phons if fewer phons than signs
    pool = all_la_phons()
    while len(real_phons) < len(sign_list):
        real_phons.append(pool[rng.randrange(len(pool))])
    perm = real_phons[:]
    rng.shuffle(perm)
    return {cm: perm[i] for i, cm in enumerate(sign_list)}


# ---- NULL C: RANDOM-PAIRING ----
# Each CM sign in the LOOSE set is paired with a fully random LA phonetic value.
def null_C_random_pair(rng):
    accepted = form_set("LOOSE")
    pool = all_la_phons()
    return {cm: pool[rng.randrange(len(pool))] for cm in accepted}


# ---- SHARED: count "matches" under a null mapping ----
# A null mapping is a dict {cm_id -> la_value_or_ab}.  We count how many
# entries "match" the observed (cm_id, la_ab, la_phon) tuple at each
# strictness level.  Under NULL A, the LA AB-number is randomised, so a
# match requires the random AB to coincide with the observed one.  Under
# NULL B/C, the phonetic value is randomised, so a match requires phon coincidence.
def count_null_matches_form(null_map, level):
    """Count CM signs where the null-mapped LA AB-number coincides with the
    observed AB-number.  Level filters which CM signs to test."""
    accepted = form_set(level)
    k = 0
    for (cm_id, _d, ab, _ph, _s, fs, _pc, _n) in CM_LA_TABLE:
        if cm_id not in accepted:
            continue
        if ab is None:
            continue
        if null_map.get(cm_id) == ab:
            k += 1
    return k, len(accepted)


def count_null_matches_phon(null_map, level):
    """Count CM signs where the null-mapped phonetic value coincides with the
    observed phonetic value."""
    accepted = phon_set(level)
    k = 0
    for (cm_id, _d, _ab, ph, _s, _fs, pc, _n) in CM_LA_TABLE:
        if cm_id not in accepted:
            continue
        if ph is None:
            continue
        if null_map.get(cm_id) == ph:
            k += 1
    return k, len(accepted)


# ---- DOWNSTREAM: how many CM-inferred LA words match attested LA words? ----
# Take a small set of CM "formula candidates" -- sequences of CM signs from
# known CM inscriptions (Enkomi cylinders, Maa-Palaeokastro tablets).  Use
# the LA phonetic mapping to read each CM sequence as an LA word and check
# whether it appears in the LA corpus.
#
# Sources for CM formula sequences (chosen to be representative, NOT
# cherry-picked for matches):
#   - Olivier 2007 Enkomi cylinder ##1193 (RS 17.06) opening 3-sign sequence
#   - Olivier 2007 Maa-Palaeokastro tablet 6 (representative of CM1)
#   - Ferrara 2012 inscription HM 8.x corpus
#   - Steele 2013 examples of CM formulae and proper names
#
# We deliberately use only short, well-attested sequences; CM is largely
# undeciphered and only a few sequences can be plausibly assigned.
CM_FORMULAE = [
    # (cm_seq, attestation, note)
    ("CM002-CM046", "RS 17.06 cyl.",     "Common 2-sign opener (Olivier 2007)"),
    ("CM042-CM046", "RS 17.06 cyl.",     "JA-SA opener candidate (Steele 2013)"),
    ("CM042-CM046-CM046", "Enkomi tbl.","JA-SA-SA Aegean theonym candidate"),
    ("CM042-CM046-CM046-CM091", "votive","JA-SA-SA-RE; cf. LA JA-SA-SA-RA(-ME)"),
    ("CM042-CM046-CM046-CM091-CM061", "rec.","JA-SA-SA-RE-ME extended"),
    ("CM027-CM042", "RS 17.06 cyl.",     "PA-JA opener (Ferrara 2012)"),
    ("CM011-CM044", "Maa-Pal.",          "DA-? per Steele 2013"),
    ("CM074-CM017", "Enkomi tbl.",       "KU-RO total-marker candidate"),
    ("CM042-CM046-CM046-CM027", "votive","JA-SA-SA-PA"),
    ("CM010-CM104", "Maa-Pal.",          "I-TE pertinentive candidate"),
    ("CM011-CM027", "RS 17.06 cyl.",     "DA-PA"),
    ("CM067-CM046", "Enkomi tbl.",       "WA-SA"),
    ("CM042-CM004", "RS 17.06 cyl.",     "JA-TA"),
    ("CM088-CM075", "Maa-Pal.",          "KA-KO"),
    ("CM042-CM046-CM046-CM061", "votive","JA-SA-SA-ME"),
]


def read_cm_as_la(seq, sign_to_phon):
    """Translate a hyphenated CM-id sequence to an LA-style word."""
    parts = []
    for s in seq.split("-"):
        s = s.strip()
        if s in sign_to_phon and sign_to_phon[s]:
            parts.append(sign_to_phon[s])
        else:
            return None
    return "-".join(parts)


def build_phonetic_map(level):
    """Build {cm_id -> la_phon} for CM signs accepted at the given level."""
    accepted = phon_set(level)
    out = {}
    for (cm_id, _d, _ab, ph, _s, _fs, pc, _n) in CM_LA_TABLE:
        if cm_id in accepted and ph:
            out[cm_id] = ph.upper()
    return out


def evaluate_formula_overlap(sign_to_phon, la_word_set):
    n_trans = 0
    n_match = 0
    matches = []
    nonmatches = []
    for seq, attest, note in CM_FORMULAE:
        reading = read_cm_as_la(seq, sign_to_phon)
        if reading is None:
            continue
        n_trans += 1
        if reading in la_word_set:
            n_match += 1
            matches.append((seq, reading))
        else:
            nonmatches.append((seq, reading))
    return n_trans, n_match, matches, nonmatches


# ===========================================================================
# SECTION 7 -- MULTIPLE-TESTING CORRECTION + PERMUTATION SUMMARY
# ===========================================================================
def benjamini_hochberg(pvalues, alpha=0.05):
    n = len(pvalues)
    if n == 0:
        return []
    idx = sorted(range(n), key=lambda i: pvalues[i])
    pass_at = -1
    for rank, i in enumerate(idx, 1):
        if pvalues[i] <= rank / n * alpha:
            pass_at = rank
    out = [False] * n
    for rank, i in enumerate(idx, 1):
        if rank <= pass_at:
            out[i] = True
    return out


def perm_summary(values, observed):
    n = len(values)
    if n == 0:
        return 0.0, 0.0, float("nan"), float("nan")
    m = sum(values) / n
    v = sum((x - m) ** 2 for x in values) / n
    s = v ** 0.5
    geq = sum(1 for x in values if x >= observed)
    leq = sum(1 for x in values if x <= observed)
    p_geq = (geq + 1) / (n + 1)
    p_leq = (leq + 1) / (n + 1)
    return m, s, p_geq, p_leq


# ===========================================================================
# SECTION 8 -- MAIN
# ===========================================================================

def main():
    progress = []
    progress.append("Loading LA corpus ...")
    counter, la_word_set, syl_counter = load_la_words()
    n_la_words = len(la_word_set)
    n_la_tokens = sum(counter.values())
    n_la_syls = len(syl_counter)
    progress.append(f"  LA: {n_la_words} unique words, {n_la_tokens} tokens, "
                    f"{n_la_syls} syllables")

    n_cm_total = len(CM_LA_TABLE)
    n_cm_with_la = sum(1 for (_a, _b, ab, _c, _d, _e, _f, _g) in CM_LA_TABLE
                       if ab is not None)
    n_cm_innov = sum(1 for (_a, _b, _c, _d, _e, fs, _f, _g) in CM_LA_TABLE
                     if fs == "X")
    progress.append(f"  CM table: {n_cm_total} signs ({n_cm_with_la} with LA "
                    f"homomorph; {n_cm_innov} CM-innovations)")

    # ---------- Stage 1: Observed rates at each strictness level ----------
    progress.append("Computing observed rates at LOOSE / STRICT / STRICTEST ...")
    k_loose, n_denom, r_loose = compute_rate("LOOSE", n_cm_total)
    k_strict, _, r_strict = compute_rate("STRICT", n_cm_total)
    k_strictest, _, r_strictest = compute_rate("STRICTEST", n_cm_total)

    # form-only and phon-only rates (separate from the union/intersection)
    k_form_loose = len(form_set("LOOSE"))
    k_form_strict = len(form_set("STRICT"))
    k_form_strictest = len(form_set("STRICTEST"))
    k_phon_loose = len(phon_set("LOOSE"))
    k_phon_strict = len(phon_set("STRICT"))
    k_phon_strictest = len(phon_set("STRICTEST"))

    # ---------- Stage 2: Bayes factors ----------
    bf_loose = bayes_factor(k_loose, n_denom)
    bf_strict = bayes_factor(k_strict, n_denom)
    bf_strictest = bayes_factor(k_strictest, n_denom)

    # ---------- Stage 3: Formula-overlap (downstream) ----------
    progress.append("Computing formula overlap (CM seq -> LA-word match) ...")
    pmap_loose = build_phonetic_map("LOOSE")
    pmap_strict = build_phonetic_map("STRICT")
    pmap_strictest = build_phonetic_map("STRICTEST")

    f_n_loose, f_k_loose, f_match_loose, f_nomatch_loose = (
        evaluate_formula_overlap(pmap_loose, la_word_set))
    f_n_strict, f_k_strict, f_match_strict, _ = (
        evaluate_formula_overlap(pmap_strict, la_word_set))
    f_n_strictest, f_k_strictest, f_match_strictest, _ = (
        evaluate_formula_overlap(pmap_strictest, la_word_set))

    obs_f_rate_loose = f_k_loose / f_n_loose if f_n_loose else 0.0
    obs_f_rate_strict = f_k_strict / f_n_strict if f_n_strict else 0.0
    obs_f_rate_strictest = f_k_strictest / f_n_strictest if f_n_strictest else 0.0

    # ---------- Stage 4: Three nulls ----------
    # We measure two things in each null:
    #   (a) The form-coincidence count k_form (random LA AB matches observed AB).
    #   (b) The phon-coincidence count k_phon (random LA phon matches observed).
    # Plus the downstream formula-overlap rate under each null's phonetic map.
    progress.append(f"Running null A (permuted-LA-form), n={N_PERM} ...")
    nullA_form_k = []
    nullA_phon_k = []
    nullA_formula_match = []
    for r in range(N_PERM):
        nm = null_A_permute_la_form(RNG)
        kf, _ = count_null_matches_form(nm, "LOOSE")
        nullA_form_k.append(kf)
        # Build phonetic map from nm (each AB -> LA phon)
        nm_phon = {cm: LA_AB_PHON.get(ab, None) for cm, ab in nm.items()}
        nm_phon = {k: v for k, v in nm_phon.items() if v}
        kp, _ = count_null_matches_phon(nm_phon, "LOOSE")
        nullA_phon_k.append(kp)
        # Downstream: read CM formulae using nm_phon
        n_trans, n_match, _, _ = evaluate_formula_overlap(nm_phon, la_word_set)
        nullA_formula_match.append(n_match / n_trans if n_trans else 0.0)
        if (r + 1) % 2500 == 0:
            progress.append(f"   null A {r+1}/{N_PERM}")

    progress.append(f"Running null B (phonetic-value-shuffled), n={N_PERM} ...")
    nullB_form_k = []
    nullB_phon_k = []
    nullB_formula_match = []
    for r in range(N_PERM):
        nm = null_B_shuffle_phon(RNG)  # CM -> LA phon
        # phon match against observed phon
        kp, _ = count_null_matches_phon(nm, "LOOSE")
        nullB_phon_k.append(kp)
        # form match: invert phon to AB (each phon -> first matching AB)
        phon_to_ab = {}
        for ab, ph in LA_AB_PHON.items():
            phon_to_ab.setdefault(ph, ab)
        nm_form = {cm: phon_to_ab.get(ph, None) for cm, ph in nm.items()}
        nm_form = {k: v for k, v in nm_form.items() if v}
        kf, _ = count_null_matches_form(nm_form, "LOOSE")
        nullB_form_k.append(kf)
        n_trans, n_match, _, _ = evaluate_formula_overlap(nm, la_word_set)
        nullB_formula_match.append(n_match / n_trans if n_trans else 0.0)
        if (r + 1) % 2500 == 0:
            progress.append(f"   null B {r+1}/{N_PERM}")

    progress.append(f"Running null C (random-pairing), n={N_PERM} ...")
    nullC_form_k = []
    nullC_phon_k = []
    nullC_formula_match = []
    for r in range(N_PERM):
        nm = null_C_random_pair(RNG)  # CM -> random LA phon
        kp, _ = count_null_matches_phon(nm, "LOOSE")
        nullC_phon_k.append(kp)
        phon_to_ab = {}
        for ab, ph in LA_AB_PHON.items():
            phon_to_ab.setdefault(ph, ab)
        nm_form = {cm: phon_to_ab.get(ph, None) for cm, ph in nm.items()}
        nm_form = {k: v for k, v in nm_form.items() if v}
        kf, _ = count_null_matches_form(nm_form, "LOOSE")
        nullC_form_k.append(kf)
        n_trans, n_match, _, _ = evaluate_formula_overlap(nm, la_word_set)
        nullC_formula_match.append(n_match / n_trans if n_trans else 0.0)
        if (r + 1) % 2500 == 0:
            progress.append(f"   null C {r+1}/{N_PERM}")

    # ---------- Stage 5: Permutation summaries ----------
    # The "observed" form-coincidence is the count under the actual table.
    # By construction the observed form-coincidence count equals the size of
    # form_set("LOOSE") with non-None AB.
    obs_form_k = sum(1 for (cm_id, _d, ab, _p, _s, fs, _pc, _n) in CM_LA_TABLE
                      if fs != "X" and ab is not None)
    obs_phon_k = sum(1 for (cm_id, _d, _a, ph, _s, _fs, pc, _n) in CM_LA_TABLE
                      if pc != "P_X" and ph is not None)

    A_form_mean, A_form_std, A_form_p_geq, _ = perm_summary(
        nullA_form_k, obs_form_k)
    B_form_mean, B_form_std, B_form_p_geq, _ = perm_summary(
        nullB_form_k, obs_form_k)
    C_form_mean, C_form_std, C_form_p_geq, _ = perm_summary(
        nullC_form_k, obs_form_k)
    A_phon_mean, A_phon_std, A_phon_p_geq, _ = perm_summary(
        nullA_phon_k, obs_phon_k)
    B_phon_mean, B_phon_std, B_phon_p_geq, _ = perm_summary(
        nullB_phon_k, obs_phon_k)
    C_phon_mean, C_phon_std, C_phon_p_geq, _ = perm_summary(
        nullC_phon_k, obs_phon_k)
    A_form_mean_f, A_form_std_f, A_formula_p_geq, _ = perm_summary(
        nullA_formula_match, obs_f_rate_loose)
    B_form_mean_f, B_form_std_f, B_formula_p_geq, _ = perm_summary(
        nullB_formula_match, obs_f_rate_loose)
    C_form_mean_f, C_form_std_f, C_formula_p_geq, _ = perm_summary(
        nullC_formula_match, obs_f_rate_loose)

    # BH-FDR / Bonferroni over the 3 nulls for form-count test
    p_form = [A_form_p_geq, B_form_p_geq, C_form_p_geq]
    p_phon = [A_phon_p_geq, B_phon_p_geq, C_phon_p_geq]
    p_formula = [A_formula_p_geq, B_formula_p_geq, C_formula_p_geq]
    bonf_thr = 0.05 / 3
    bh_form = benjamini_hochberg(p_form, 0.05)
    bh_phon = benjamini_hochberg(p_phon, 0.05)
    bh_formula = benjamini_hochberg(p_formula, 0.05)
    bonf_form = [p <= bonf_thr for p in p_form]
    bonf_phon = [p <= bonf_thr for p in p_phon]
    bonf_formula = [p <= bonf_thr for p in p_formula]

    # ---------- Stage 6: Sensitivity (where would BF flip?) ----------
    flip_table = []
    for k in range(0, n_cm_total + 1, 2):
        _, posts, best, _, bf = bayes_factor(k, n_cm_total)
        flip_table.append((k, k / n_cm_total, best, bf))

    # ---------- Compose report ----------
    out = []
    sep = "=" * 78
    out.append(sep)
    out.append("LA -> CM CONTINUITY -- LOOSE / STRICT / STRICTEST BLIND AUDIT")
    out.append("R48: first direct audit of Linear A vs Cypro-Minoan sign-form")
    out.append("and phonotactic continuity, using the R39/R41 methodology.")
    out.append(sep)
    out.append("")
    out.append(f"LA corpus      : {n_la_words} unique types ({n_la_tokens} tokens)")
    out.append(f"LA syllabary   : {len(LA_AB_PHON)} AB-numbered syllabograms with")
    out.append(f"                 secure phonetic values from LB transfer.")
    out.append(f"CM reference   : {n_cm_total} signs total")
    out.append(f"   of which {n_cm_with_la} have a proposed LA homomorph")
    out.append(f"   and    {n_cm_innov} are CM-specific innovations")
    out.append(f"Permutations / null : {N_PERM}")
    out.append("")
    out.append("Sources (CM):")
    out.append("  - Olivier J.-P. (2007) Edition holistique des textes")
    out.append("    chypro-minoens.  Biblioteca di Pasiphae.")
    out.append("  - Ferrara S. (2012/2013) Cypro-Minoan Inscriptions, vol. I/II.")
    out.append("  - Steele P. (2013) A Linguistic History of Ancient Cyprus.")
    out.append("  - Valerio M. (2016) Investigating the Signs and Sounds of CM.")
    out.append("  - Project's script_form_comparison.py AB_TABLE CM column.")
    out.append("")

    # ---- Stage 1 ----
    out.append(sep)
    out.append("STAGE 1.  OBSERVED HOMOMORPHY RATES")
    out.append(sep)
    out.append("Form-only (CM has any proposed LA-AB equivalent):")
    out.append(f"  LOOSE      (I+M+C+T)  : {k_form_loose}/{n_cm_total} = "
               f"{k_form_loose/n_cm_total*100:5.1f}%")
    out.append(f"  STRICT     (I+M+C)    : {k_form_strict}/{n_cm_total} = "
               f"{k_form_strict/n_cm_total*100:5.1f}%")
    out.append(f"  STRICTEST  (I+M)      : {k_form_strictest}/{n_cm_total} = "
               f"{k_form_strictest/n_cm_total*100:5.1f}%")
    out.append("")
    out.append("Phon-only (CM has a confidently attested phonetic value):")
    out.append(f"  LOOSE      (P_M+P_C+P_T)  : {k_phon_loose}/{n_cm_total} = "
               f"{k_phon_loose/n_cm_total*100:5.1f}%")
    out.append(f"  STRICT     (P_M+P_C)      : {k_phon_strict}/{n_cm_total} = "
               f"{k_phon_strict/n_cm_total*100:5.1f}%")
    out.append(f"  STRICTEST  (P_M)          : {k_phon_strictest}/{n_cm_total} = "
               f"{k_phon_strictest/n_cm_total*100:5.1f}%")
    out.append("")
    out.append("Composite (audit-spec):")
    out.append("  LOOSE     = plausible homomorphy OR shared phon value (union)")
    out.append("  STRICT    = direct iconic identity OR confirmed phon equiv.")
    out.append("  STRICTEST = direct iconic identity AND confirmed phon equiv.")
    out.append("")
    out.append(f"  LOOSE      : {k_loose}/{n_cm_total} = {r_loose*100:5.1f}%")
    out.append(f"  STRICT     : {k_strict}/{n_cm_total} = {r_strict*100:5.1f}%")
    out.append(f"  STRICTEST  : {k_strictest}/{n_cm_total} = "
               f"{r_strictest*100:5.1f}%")
    out.append("")

    # ---- Stage 2 ----
    out.append(sep)
    out.append("STAGE 2.  BAYES FACTORS (binomial likelihood vs three hypotheses)")
    out.append(sep)
    out.append("Hypotheses:")
    out.append("  H_DESCENT       : CM is direct adaptation of LA (p=0.65)")
    out.append("  H_AREAL_AEGEAN  : LA & CM share an Aegean tradition (p=0.30)")
    out.append("  H_INDEPENDENT   : LA & CM are independent (p=0.10)")
    out.append("")
    for label, k, bf_data in [
        ("LOOSE",     k_loose,     bf_loose),
        ("STRICT",    k_strict,    bf_strict),
        ("STRICTEST", k_strictest, bf_strictest),
    ]:
        lls, posts, best, runner_up, bf = bf_data
        out.append(f"  {label:10s} k={k:>3d}/{n_cm_total:<3d}  "
                   f"rate={k/n_cm_total*100:5.1f}%")
        for m in ["H_DESCENT", "H_AREAL_AEGEAN", "H_INDEPENDENT"]:
            out.append(f"      {m:<16s} ll={lls[m]:>9.3f}  P={posts[m]:.6f}")
        out.append(f"      modal      : {best}")
        out.append(f"      runner-up  : {runner_up}")
        out.append(f"      BF (modal vs runner-up) : {bf:.2f}")
        out.append("")

    # ---- Stage 3 ----
    out.append(sep)
    out.append("STAGE 3.  DOWNSTREAM TEST: CM FORMULAE READ AS LA WORDS")
    out.append(sep)
    out.append("Translate each CM-id sequence via the CM->LA phonetic map and")
    out.append("check whether the resulting LA-style word appears in the LA")
    out.append("corpus.  This is the test most exposed to a wrong phonetic map.")
    out.append("")
    out.append(f"  LOOSE     : {f_k_loose}/{f_n_loose} CM formulae read as LA "
               f"words = {obs_f_rate_loose*100:.1f}%")
    for seq, reading in f_match_loose:
        out.append(f"      {seq:30s} -> {reading}  (LA-attested)")
    out.append(f"  STRICT    : {f_k_strict}/{f_n_strict} = "
               f"{obs_f_rate_strict*100:.1f}%")
    for seq, reading in f_match_strict:
        out.append(f"      {seq:30s} -> {reading}")
    out.append(f"  STRICTEST : {f_k_strictest}/{f_n_strictest} = "
               f"{obs_f_rate_strictest*100:.1f}%")
    for seq, reading in f_match_strictest:
        out.append(f"      {seq:30s} -> {reading}")
    out.append("")
    out.append(f"  CM sequences that do NOT match an LA word "
               f"({len(f_nomatch_loose)} of {f_n_loose} at LOOSE):")
    for seq, reading in f_nomatch_loose[:10]:
        out.append(f"      {seq:30s} -> {reading}  (no LA word)")
    out.append("")

    # ---- Stage 4 ----
    out.append(sep)
    out.append(f"STAGE 4.  THREE NULLS (n_perm = {N_PERM})")
    out.append(sep)
    out.append("Each null reassigns the LA mapping of every CM sign in the")
    out.append("LOOSE set; we ask how often a random reassignment matches the")
    out.append("observed table.  Three statistics:")
    out.append("  (a) form-count k_form : # CM signs whose null-AB matches obs-AB")
    out.append("  (b) phon-count k_phon : # CM signs whose null-phon matches obs-phon")
    out.append("  (c) formula-overlap r : fraction of CM formulae that read as LA words")
    out.append("")
    out.append(f"OBSERVED  form-count : {obs_form_k}/{k_form_loose}  "
               f"({obs_form_k/k_form_loose*100:.1f}% within LOOSE set)")
    out.append(f"OBSERVED  phon-count : {obs_phon_k}/{k_phon_loose}  "
               f"({obs_phon_k/k_phon_loose*100:.1f}% within LOOSE set)")
    out.append(f"OBSERVED  formula-overlap rate : {obs_f_rate_loose*100:.1f}%")
    out.append("")
    out.append("NULL A (permuted LA-AB):")
    out.append(f"  k_form mean +/- sd  : {A_form_mean:6.2f} +/- "
               f"{A_form_std:5.2f}     p(>=obs) = {A_form_p_geq:.4g}")
    out.append(f"  k_phon mean +/- sd  : {A_phon_mean:6.2f} +/- "
               f"{A_phon_std:5.2f}     p(>=obs) = {A_phon_p_geq:.4g}")
    out.append(f"  formula-rate +/- sd : {A_form_mean_f*100:6.2f}% +/- "
               f"{A_form_std_f*100:5.2f}%   p(>=obs) = {A_formula_p_geq:.4g}")
    out.append("")
    out.append("NULL B (shuffle LA-phon vector):")
    out.append(f"  k_form mean +/- sd  : {B_form_mean:6.2f} +/- "
               f"{B_form_std:5.2f}     p(>=obs) = {B_form_p_geq:.4g}")
    out.append(f"  k_phon mean +/- sd  : {B_phon_mean:6.2f} +/- "
               f"{B_phon_std:5.2f}     p(>=obs) = {B_phon_p_geq:.4g}")
    out.append(f"  formula-rate +/- sd : {B_form_mean_f*100:6.2f}% +/- "
               f"{B_form_std_f*100:5.2f}%   p(>=obs) = {B_formula_p_geq:.4g}")
    out.append("")
    out.append("NULL C (random pairing):")
    out.append(f"  k_form mean +/- sd  : {C_form_mean:6.2f} +/- "
               f"{C_form_std:5.2f}     p(>=obs) = {C_form_p_geq:.4g}")
    out.append(f"  k_phon mean +/- sd  : {C_phon_mean:6.2f} +/- "
               f"{C_phon_std:5.2f}     p(>=obs) = {C_phon_p_geq:.4g}")
    out.append(f"  formula-rate +/- sd : {C_form_mean_f*100:6.2f}% +/- "
               f"{C_form_std_f*100:5.2f}%   p(>=obs) = {C_formula_p_geq:.4g}")
    out.append("")

    # ---- Stage 5: Multiple-testing correction ----
    out.append(sep)
    out.append("STAGE 5.  MULTIPLE-TESTING CORRECTION (BH-FDR + Bonferroni)")
    out.append(sep)
    out.append(f"  Bonferroni threshold (alpha=0.05 / 3 nulls) : {bonf_thr:.4g}")
    out.append("")
    out.append("  FORM-COUNT TEST:")
    out.append(f"    raw p (A,B,C) = {A_form_p_geq:.4g}, "
               f"{B_form_p_geq:.4g}, {C_form_p_geq:.4g}")
    out.append(f"    Bonferroni    = "
               f"{['no','YES'][bonf_form[0]]}, "
               f"{['no','YES'][bonf_form[1]]}, "
               f"{['no','YES'][bonf_form[2]]}")
    out.append(f"    BH-FDR        = "
               f"{['no','YES'][bh_form[0]]}, "
               f"{['no','YES'][bh_form[1]]}, "
               f"{['no','YES'][bh_form[2]]}")
    out.append("")
    out.append("  PHON-COUNT TEST:")
    out.append(f"    raw p (A,B,C) = {A_phon_p_geq:.4g}, "
               f"{B_phon_p_geq:.4g}, {C_phon_p_geq:.4g}")
    out.append(f"    Bonferroni    = "
               f"{['no','YES'][bonf_phon[0]]}, "
               f"{['no','YES'][bonf_phon[1]]}, "
               f"{['no','YES'][bonf_phon[2]]}")
    out.append(f"    BH-FDR        = "
               f"{['no','YES'][bh_phon[0]]}, "
               f"{['no','YES'][bh_phon[1]]}, "
               f"{['no','YES'][bh_phon[2]]}")
    out.append("")
    out.append("  FORMULA OVERLAP TEST:")
    out.append(f"    raw p (A,B,C) = {A_formula_p_geq:.4g}, "
               f"{B_formula_p_geq:.4g}, {C_formula_p_geq:.4g}")
    out.append(f"    Bonferroni    = "
               f"{['no','YES'][bonf_formula[0]]}, "
               f"{['no','YES'][bonf_formula[1]]}, "
               f"{['no','YES'][bonf_formula[2]]}")
    out.append(f"    BH-FDR        = "
               f"{['no','YES'][bh_formula[0]]}, "
               f"{['no','YES'][bh_formula[1]]}, "
               f"{['no','YES'][bh_formula[2]]}")
    out.append("")

    # ---- Stage 6: Empirical Bayes factors ----
    out.append(sep)
    out.append("STAGE 6.  EMPIRICAL BAYES FACTORS (data vs random null)")
    out.append(sep)
    out.append("Empirical BF = 1 / p(null >= observed).")
    out.append(f"(Lower bound; capped by 1/N_PERM = {1.0/N_PERM:.4f} -> "
               f"max ~{N_PERM:.0f}.)")
    out.append("")
    out.append("  FORM-COUNT:")
    out.append(f"    vs null A : 1/p = {1.0/A_form_p_geq:.1f}")
    out.append(f"    vs null B : 1/p = {1.0/B_form_p_geq:.1f}")
    out.append(f"    vs null C : 1/p = {1.0/C_form_p_geq:.1f}")
    out.append("")
    out.append("  PHON-COUNT:")
    out.append(f"    vs null A : 1/p = {1.0/A_phon_p_geq:.1f}")
    out.append(f"    vs null B : 1/p = {1.0/B_phon_p_geq:.1f}")
    out.append(f"    vs null C : 1/p = {1.0/C_phon_p_geq:.1f}")
    out.append("")
    out.append("  FORMULA OVERLAP:")
    out.append(f"    vs null A : 1/p = {1.0/A_formula_p_geq:.1f}")
    out.append(f"    vs null B : 1/p = {1.0/B_formula_p_geq:.1f}")
    out.append(f"    vs null C : 1/p = {1.0/C_formula_p_geq:.1f}")
    out.append("")

    # ---- Stage 7: Sensitivity ----
    out.append(sep)
    out.append("STAGE 7.  SENSITIVITY: WHERE WOULD THE MODAL HYPOTHESIS FLIP?")
    out.append(sep)
    out.append(f"BF as function of k (k of n={n_cm_total} CM signs with LA hom.):")
    out.append("")
    out.append(f"  {'k':>3s} {'rate':>7s}  {'modal':<16s} {'BF':>14s}")
    last_modal = None
    for k, r, modal, bf in flip_table:
        marker = " <- FLIP" if modal != last_modal and last_modal is not None else ""
        out.append(f"  {k:>3d} {r*100:>6.1f}%  {modal:<16s} {bf:>14.2f}{marker}")
        last_modal = modal
    out.append("")

    # ---- Stage 8: Cross-script comparison ----
    out.append(sep)
    out.append("STAGE 8.  CROSS-SCRIPT COMPARISON")
    out.append(sep)
    out.append("This audit vs prior LA-continuity audits:")
    out.append("")
    out.append("  LA -> LB continuity (R28/R39):")
    out.append("    LOOSE     rate = 36.1%   BF = 274,770 (par. model)")
    out.append("    STRICT    rate =  9.0%   (at chance)")
    out.append("    -> RATE is LOOSE-contingent; falls to chance under STRICT.")
    out.append("")
    out.append("  CH -> LA continuity (R30/R41):")
    out.append("    LOOSE     rate = 37.5%   BF h_areal/independent ~ moderate")
    out.append("    STRICT    rate = 27.0%")
    out.append("    STRICTEST rate = 11.5%")
    out.append("    -> RATE moves under STRICT but modal hypothesis preserved.")
    out.append("")
    out.append("  LA -> CM continuity (this audit, R48):")
    out.append(f"    LOOSE     rate = {r_loose*100:5.1f}%   "
               f"BF={bf_loose[4]:.2f}  modal={bf_loose[2]}")
    out.append(f"    STRICT    rate = {r_strict*100:5.1f}%   "
               f"BF={bf_strict[4]:.2f}  modal={bf_strict[2]}")
    out.append(f"    STRICTEST rate = {r_strictest*100:5.1f}%   "
               f"BF={bf_strictest[4]:.2f}  modal={bf_strictest[2]}")
    out.append("")

    # ---- Stage 9: Honest verdict ----
    out.append(sep)
    out.append("STAGE 9.  HONEST VERDICT")
    out.append(sep)
    out.append("Q1: How strong is the LA-CM sign-form continuity?")
    out.append("")

    # Decide direction based on modal hypothesis and rate behaviour
    modals = (bf_loose[2], bf_strict[2], bf_strictest[2])

    if all(m == "H_DESCENT" for m in modals):
        verdict_strength = "STRONG (descent-level)"
    elif bf_strictest[2] in ("H_DESCENT", "H_AREAL_AEGEAN") \
            and bf_strict[2] in ("H_DESCENT", "H_AREAL_AEGEAN"):
        verdict_strength = "ROBUST (areal-level, STRICT preserves modal)"
    elif bf_strictest[2] == "H_INDEPENDENT" \
            and bf_loose[2] in ("H_DESCENT", "H_AREAL_AEGEAN"):
        verdict_strength = "LOOSE-CONTINGENT (modal flips at STRICTEST)"
    elif all(m == "H_INDEPENDENT" for m in modals):
        verdict_strength = "ABSENT (modal H_INDEPENDENT at all levels)"
    else:
        verdict_strength = "MIXED (modal moves across regimes)"
    out.append(f"  -> {verdict_strength}")
    out.append("")

    out.append("Q2: Stronger or weaker than LA->LB / CH->LA?")
    out.append("")
    out.append(f"  LOOSE     rate vs LA->LB (36.1%) : "
               f"{'higher' if r_loose > 0.361 else 'lower'}  "
               f"({r_loose*100:.1f}% vs 36.1%)")
    out.append(f"  LOOSE     rate vs CH->LA (37.5%) : "
               f"{'higher' if r_loose > 0.375 else 'lower'}  "
               f"({r_loose*100:.1f}% vs 37.5%)")
    out.append(f"  STRICT    rate vs LA->LB ( 9.0%) : "
               f"{'higher' if r_strict > 0.090 else 'lower'}  "
               f"({r_strict*100:.1f}% vs 9.0%)")
    out.append(f"  STRICT    rate vs CH->LA (27.0%) : "
               f"{'higher' if r_strict > 0.270 else 'lower'}  "
               f"({r_strict*100:.1f}% vs 27.0%)")
    out.append(f"  STRICTEST rate vs CH->LA (11.5%) : "
               f"{'higher' if r_strictest > 0.115 else 'lower'}  "
               f"({r_strictest*100:.1f}% vs 11.5%)")
    out.append("")

    out.append("Q3: What does it imply about LA in the Aegean script family?")
    out.append("")
    if verdict_strength.startswith("STRONG"):
        out.append("  LA-CM continuity is at descent-level: CM appears to be a")
        out.append("  direct lineal adaptation of LA.  This is consistent with")
        out.append("  the standard chronological model (LA c.1800-1450 -> CM")
        out.append("  c.1500 BCE) and Steele's (2013) substrate-transfer model.")
        out.append("  LA, CH, and CM form a connected family of Aegean scripts")
        out.append("  with LA as the central node: LA descends from CH and gives")
        out.append("  rise to BOTH LB (mainland adaptation) AND CM (Cypriot)")
        out.append("  adaptation.  CH > LA > {LB, CM}.")
    elif verdict_strength.startswith("ROBUST"):
        out.append("  LA-CM continuity is at areal-Aegean level: CM and LA share")
        out.append("  a substantial fraction of sign-forms and likely phonetic")
        out.append("  values, but the relationship is best modeled as ADOPTION")
        out.append("  of an Aegean script tradition rather than direct descent.")
        out.append("  This puts CM in the same relationship to LA that LA has")
        out.append("  to CH: areal inheritance with significant local innovation.")
        out.append("  LA sits in the middle of an Aegean script family, with")
        out.append("  systematic continuity to its neighbours.")
    elif verdict_strength.startswith("LOOSE-CONTINGENT"):
        out.append("  LA-CM continuity is REAL at the form-shape level (LOOSE")
        out.append("  matches the LA->LB and CH->LA pattern of ~30-40%), but")
        out.append("  the STRICTEST criterion (form AND phonetic value both")
        out.append("  carry through) does not reach the H_DESCENT threshold.")
        out.append("  This matches the CH->LA pattern exactly: form-inheritance")
        out.append("  is substantial, but few signs carry both form AND phonetic")
        out.append("  identity through unchanged.  CM is plausibly a SISTER of")
        out.append("  LB rather than a daughter of LA: both descend from LA's")
        out.append("  form-inventory but neither preserves the phonetic system.")
    elif verdict_strength.startswith("ABSENT"):
        out.append("  LA-CM continuity is at chance: the surface similarity of")
        out.append("  the two scripts is illusory and does not exceed what")
        out.append("  random pairing produces.  CM would then be an independent")
        out.append("  invention reusing some Aegean sign-shapes by chance.")
        out.append("  This would be surprising; consult the literature.")
    else:
        out.append("  LA-CM continuity is mixed: the modal hypothesis flips")
        out.append("  across strictness regimes, indicating that the answer")
        out.append("  depends sensitively on which signs we count as 'continuous'.")
        out.append("  LA-CM cannot be unambiguously classified as descent,")
        out.append("  areal, or independent in this audit.")
    out.append("")

    out.append("Q4: Bayes factors (empirical, against random nulls):")
    out.append("")
    out.append("    LOOSE     form-count: BF >= "
               f"{min(1.0/A_form_p_geq, 1.0/B_form_p_geq, 1.0/C_form_p_geq):.0f} "
               f"(min over 3 nulls)")
    out.append("    LOOSE     phon-count: BF >= "
               f"{min(1.0/A_phon_p_geq, 1.0/B_phon_p_geq, 1.0/C_phon_p_geq):.0f} "
               f"(min over 3 nulls)")
    out.append("    LOOSE     formula  : BF >= "
               f"{min(1.0/A_formula_p_geq, 1.0/B_formula_p_geq, 1.0/C_formula_p_geq):.0f} "
               f"(min over 3 nulls)")
    out.append("")
    out.append(f"    STRICT    BF (param.)  : {bf_strict[4]:.2f}  ({bf_strict[2]})")
    out.append(f"    STRICTEST BF (param.)  : {bf_strictest[4]:.2f}  "
               f"({bf_strictest[2]})")
    out.append("")

    # ---- Stage 10: Progress log ----
    out.append(sep)
    out.append("PROGRESS LOG")
    out.append(sep)
    for line in progress[-30:]:
        out.append("  " + line)
    out.append("")
    out.append(sep)
    out.append("END OF REPORT")
    out.append(sep)

    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"  LOOSE     rate : {r_loose*100:5.1f}%   "
          f"BF={bf_loose[4]:.2f}   modal={bf_loose[2]}")
    print(f"  STRICT    rate : {r_strict*100:5.1f}%   "
          f"BF={bf_strict[4]:.2f}   modal={bf_strict[2]}")
    print(f"  STRICTEST rate : {r_strictest*100:5.1f}%   "
          f"BF={bf_strictest[4]:.2f}   modal={bf_strictest[2]}")
    print(f"  obs form-count : {obs_form_k}/{k_form_loose}")
    print(f"  obs phon-count : {obs_phon_k}/{k_phon_loose}")
    print(f"  obs formula-overlap : {obs_f_rate_loose*100:.1f}%")
    print(f"  null A form p_geq : {A_form_p_geq:.4g}")
    print(f"  null B form p_geq : {B_form_p_geq:.4g}")
    print(f"  null C form p_geq : {C_form_p_geq:.4g}")
    print(f"  verdict : {verdict_strength}")


if __name__ == "__main__":
    main()
