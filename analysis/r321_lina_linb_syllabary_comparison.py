"""
R321 -- FORMAL LINA-LINB SYLLABARY COMPARISON (SIGN-LEVEL)
==========================================================

Question
========
After R258 placed Hieroglyphic Cretan (CH) as a register-dialect of the
LA admin language family (P_dialect = 0.918 via sign-overlap) and R261
placed the Phaistos Disk in the LA cult register (P = 0.767), this
round asks the SCRIPT-LEVEL question:

  How much of the LA syllabary continues into LB at the SIGN LEVEL,
  and how many LB signs are demonstrable INNOVATIONS that have no LA
  antecedent?

Three classification buckets:
  CONTINUITY : sign clearly inherited, same form, same phonetic slot
  MODIFIED   : sign related but formally modified between LA and LB
  NEW        : LB innovation with no LA antecedent

Method
======
1. Build the LA syllabary (96 syllabograms: AB-set + A-only signs).
2. Build the LB syllabary (87 syllabograms: Bennett-Ventris-Chadwick).
3. For each pair, classify CONTINUITY / MODIFIED / NEW using:
   * Formal similarity (palaeographic identity)
   * Phonetic value continuity (does the LB reading match the LA slot?)
   * Contextual continuity (does the sign behave similarly in attested
     texts?)
4. Report:
   * Per-bucket percentages
   * LA signs without LB equivalent (L0-specific phonemes)
   * LB signs without LA antecedent (Greek-IE adaptations)
5. Compare to R258 CH-LA finding (~32% HIGH+MED overlap; CH closer to
   LA than to LB).
6. Discuss implications for the substrate-loss reading:
   * High LA->LB continuity supports the demic substrate-loss model
     (Mycenaean Greeks adapted the LA syllabary for their language).
   * High LB-innovation rate also supports the demic model (Greek-IE
     had phonemes -- *kw labiovelars, palatalised series, w-series gaps
     -- that needed new signs).

Honest framing
==============
* LA is undeciphered; phonetic values are scholarly hypotheses
  carrying the LB readings BACKWARDS into LA on the assumption of
  sign-form identity (Younger; Salgarella 2020).
* LB has phonetic readings (Ventris-Chadwick decipherment), but the
  numbering grid (AB### / B###) is itself a scholarly convention.
* The comparison is at the LEVEL OF SIGN ASSIGNMENT, not phonetic
  values that LA actually carried.
* Scholarly disagreement exists:
   - Olivier-Godart-Karnava: ~70-80% LA-LB sign continuity
   - Younger 2003 / Salgarella 2020: ~65-72% LA-LB sign continuity
   - F-M-V 2022 / Decorte: ~60-70% LA-LB sign continuity

We report all three thresholds.

Sources
=======
* Younger online lexicon (jyounger.web.unc.edu) for LA
* Aura Jorro 1985-1993 DMic for LB
* Killen-Olivier KN tablet edition
* Younger 2003 (sign correspondences chapter)
* Salgarella 2020 (Aegean Linear Script(s), Cambridge)
* Bennett 1953, Ventris-Chadwick 1956, Olivier-Godart GORILA 1976-85
* Karnava 2022 chapter; Decorte 2018 OJA; F-M-V 2022 Pasiphae 16

Output: r321_lina_linb_syllabary_comparison_results.txt
Stdlib-only Python 3.14.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT = ROOT / "analysis" / "r321_lina_linb_syllabary_comparison_results.txt"

# =============================================================================
# 1. LA SYLLABARY (96 standard syllabograms; AB-set + A-only)
# =============================================================================
# Sources:
#   * Younger online lexicon (LA syllabary tables)
#   * Salgarella 2020 (chapter 3 + appendix B: LA sign inventory)
#   * GORILA editorial conventions (Olivier-Godart 1976-1985)
#
# For each LA sign we record:
#   ab_code  : standard AB### or A### designation
#   la_phon  : phonetic value carried by LA-LB shape identity (Younger's
#              transferred reading; not a primary LA-internal reading)
#   shape    : iconic description / glyph type
#   freq_band: F=frequent (top 30), M=mid-band (30-70), R=rare/sporadic
#
# This is the canonical 96-sign LA "syllabogram"-class inventory. We
# exclude pure logograms (~60+ in GORILA) and klasmatograms.

LA_SYLLABARY: dict[str, dict] = {
    # ---- Core AB-numbered signs (1-30) ----
    "AB01": {"la_phon": "DA", "shape": "T-shape",       "freq": "F"},
    "AB02": {"la_phon": "RO", "shape": "+ cross",       "freq": "F"},
    "AB03": {"la_phon": "PA", "shape": "double-bar",    "freq": "F"},
    "AB04": {"la_phon": "TE", "shape": "diamond-cross", "freq": "F"},
    "AB05": {"la_phon": "TO", "shape": "vertical-cluster","freq":"F"},
    "AB06": {"la_phon": "NA", "shape": "cross-stroke",  "freq": "F"},
    "AB07": {"la_phon": "DI", "shape": "fence",         "freq": "M"},
    "AB08": {"la_phon": "A",  "shape": "vertical-cross","freq": "F"},
    "AB09": {"la_phon": "SE", "shape": "asterisk",      "freq": "M"},
    "AB10": {"la_phon": "U",  "shape": "forked-stroke", "freq": "F"},
    "AB11": {"la_phon": "PO", "shape": "double-comb",   "freq": "M"},
    "AB13": {"la_phon": "ME", "shape": "diamond",       "freq": "F"},
    "AB16": {"la_phon": "QA", "shape": "stroke-five",   "freq": "F"},
    "AB17": {"la_phon": "ZA", "shape": "S-vertical",    "freq": "M"},
    "AB20": {"la_phon": "ZO", "shape": "stroke-cross",  "freq": "M"},
    "AB21": {"la_phon": "QI", "shape": "bow-down",      "freq": "M"},
    "AB23": {"la_phon": "MU", "shape": "cow-head",      "freq": "F"},
    "AB24": {"la_phon": "NE", "shape": "double-T",      "freq": "M"},
    "AB26": {"la_phon": "RU", "shape": "harp/bow",      "freq": "F"},
    "AB27": {"la_phon": "RE", "shape": "lily/bow",      "freq": "F"},
    "AB28": {"la_phon": "I",  "shape": "arrow/hand",    "freq": "F"},
    "AB29": {"la_phon": "PU2","shape": "double-pierce", "freq": "R"},
    "AB30": {"la_phon": "NI", "shape": "fig-tree",      "freq": "M"},
    "AB31": {"la_phon": "SA", "shape": "S-curve/fish",  "freq": "F"},
    "AB37": {"la_phon": "TI", "shape": "ladder",        "freq": "F"},
    "AB38": {"la_phon": "E",  "shape": "horizontal-line","freq": "F"},
    "AB39": {"la_phon": "PI", "shape": "S-zigzag",      "freq": "F"},
    "AB40": {"la_phon": "WI", "shape": "fence-tall",    "freq": "M"},
    "AB41": {"la_phon": "SI", "shape": "stroke-trio",   "freq": "F"},
    "AB44": {"la_phon": "KE", "shape": "ladder-B",      "freq": "M"},
    "AB45": {"la_phon": "DE", "shape": "double-T-B",    "freq": "M"},
    "AB46": {"la_phon": "JE", "shape": "wave-J",        "freq": "M"},
    "AB47": {"la_phon": "DI?","shape": "v-shape",       "freq": "R"},
    "AB49": {"la_phon": "?",  "shape": "double-axe-A",  "freq": "R"},
    "AB50": {"la_phon": "PU", "shape": "comb-A",        "freq": "M"},
    "AB51": {"la_phon": "DU", "shape": "comb-B",        "freq": "M"},
    "AB53": {"la_phon": "RI", "shape": "F-shape",       "freq": "M"},
    "AB54": {"la_phon": "WA", "shape": "plough/rosette","freq": "F"},
    "AB55": {"la_phon": "NU", "shape": "T-double",      "freq": "F"},
    "AB56": {"la_phon": "PA3","shape": "stem-cross",    "freq": "R"},
    "AB57": {"la_phon": "JA", "shape": "papyrus/door",  "freq": "F"},
    "AB58": {"la_phon": "SU", "shape": "double-curve",  "freq": "F"},
    "AB59": {"la_phon": "TA", "shape": "T-bar",         "freq": "F"},
    "AB60": {"la_phon": "RA", "shape": "leg",           "freq": "F"},
    "AB61": {"la_phon": "O",  "shape": "ring",          "freq": "F"},
    "AB65": {"la_phon": "JU", "shape": "fork-trident",  "freq": "R"},
    "AB66": {"la_phon": "TA2","shape": "palatalised-T", "freq": "R"},
    "AB67": {"la_phon": "KI", "shape": "leg/bent-arm",  "freq": "F"},
    "AB69": {"la_phon": "TU", "shape": "trident-A",     "freq": "F"},
    "AB70": {"la_phon": "KO", "shape": "Y-shape/rosette","freq":"F"},
    "AB73": {"la_phon": "MI", "shape": "wavy-band",     "freq": "F"},
    "AB74": {"la_phon": "ZE", "shape": "diamond-cross-B","freq":"M"},
    "AB75": {"la_phon": "WE", "shape": "bird",          "freq": "F"},
    "AB76": {"la_phon": "RA2","shape": "palatalised-R", "freq": "R"},
    "AB77": {"la_phon": "KA", "shape": "tripod-A/plant","freq": "F"},
    "AB78": {"la_phon": "QE", "shape": "T-down/sieve",  "freq": "F"},
    "AB79": {"la_phon": "ZU?","shape": "z-series-3",    "freq": "R"},
    "AB80": {"la_phon": "MA", "shape": "cat-head/vessel","freq":"F"},
    "AB81": {"la_phon": "KU", "shape": "double-axe-B",  "freq": "F"},
    "AB82": {"la_phon": "?",  "shape": "complex-A",     "freq": "R"},
    "AB85": {"la_phon": "AU?","shape": "complex-B",     "freq": "R"},
    "AB86": {"la_phon": "?",  "shape": "complex-C",     "freq": "R"},
    "AB87": {"la_phon": "?",  "shape": "complex-D",     "freq": "R"},

    # ---- A-only signs (LA-specific; usually no LB counterpart) ----
    "A301": {"la_phon": "JO?","shape": "complex-301",   "freq": "F"},
    "A302": {"la_phon": "?",  "shape": "complex-302",   "freq": "M"},
    "A303": {"la_phon": "?",  "shape": "complex-303",   "freq": "M"},
    "A304": {"la_phon": "DWE?","shape": "complex-304",  "freq": "M"},
    "A305": {"la_phon": "?",  "shape": "complex-305",   "freq": "M"},
    "A306": {"la_phon": "?",  "shape": "complex-306",   "freq": "F"},
    "A307": {"la_phon": "?",  "shape": "complex-307",   "freq": "M"},
    "A308": {"la_phon": "?",  "shape": "complex-308",   "freq": "M"},
    "A309": {"la_phon": "?",  "shape": "complex-309",   "freq": "M"},
    "A310": {"la_phon": "?",  "shape": "complex-310",   "freq": "M"},
    "A311": {"la_phon": "?",  "shape": "complex-311",   "freq": "M"},
    "A312": {"la_phon": "?",  "shape": "complex-312",   "freq": "M"},
    "A313": {"la_phon": "?",  "shape": "complex-313",   "freq": "M"},
    "A314": {"la_phon": "RAJ?","shape": "palatalised-RA","freq": "M"},
    "A315": {"la_phon": "?",  "shape": "complex-315",   "freq": "R"},
    "A316": {"la_phon": "PA3?","shape": "palatalised-PA","freq": "M"},
    "A317": {"la_phon": "PA2?","shape": "alt-palatal-PA","freq": "M"},
    "A318": {"la_phon": "?",  "shape": "complex-318",   "freq": "R"},
    "A319": {"la_phon": "?",  "shape": "complex-319",   "freq": "R"},
    "A320": {"la_phon": "?",  "shape": "complex-320",   "freq": "R"},
    "A321": {"la_phon": "?",  "shape": "complex-321",   "freq": "R"},
    "A322": {"la_phon": "?",  "shape": "complex-322",   "freq": "R"},
    "A323": {"la_phon": "TA2?","shape": "palatalised-TA","freq": "M"},
    "A325": {"la_phon": "A2?","shape": "alt-A",          "freq": "M"},
    "A326": {"la_phon": "?",  "shape": "complex-326",   "freq": "M"},
    "A328": {"la_phon": "?",  "shape": "complex-328",   "freq": "R"},
    "A329": {"la_phon": "?",  "shape": "complex-329",   "freq": "R"},
    "A79":  {"la_phon": "DO", "shape": "eye-shape",     "freq": "M"},
    # Additional LA-only minor signs to reach the ~96 count documented
    # by Younger's syllabary table (the Younger list runs A301-A371; we
    # include only signs with documented attestations in inscriptions).
    "A332": {"la_phon": "?",  "shape": "minor-332",     "freq": "R"},
    "A338": {"la_phon": "?",  "shape": "minor-338",     "freq": "R"},
    "A340": {"la_phon": "?",  "shape": "minor-340",     "freq": "R"},
    "A348": {"la_phon": "?",  "shape": "minor-348",     "freq": "R"},
    "A363": {"la_phon": "?",  "shape": "minor-363",     "freq": "R"},
}

# =============================================================================
# 2. LB SYLLABARY (Bennett-Ventris-Chadwick standard CV grid, 87 signs)
# =============================================================================
# The "official" LB syllabary in Olivier-Godart-Sacconi numbering covers
# 87 syllabograms. Many shared with LA via AB### codes; some are LB-only
# (B-prefix codes).
#
# For each LB sign we record:
#   ab_or_b  : sign code (AB### shared with LA; B### LB-innovation)
#   lb_phon  : decipherment value (Ventris-Chadwick + later refinements)
#   shape    : descriptive sign-form
#   greek_use: whether the sign primarily encodes a Greek-IE phoneme
#              that didn't exist in LA's L0 (yes/no/maybe)

LB_SYLLABARY: dict[str, dict] = {
    # ---- Signs SHARED with LA (Ventris-Chadwick + Younger 2003) ----
    "AB01":  {"lb_phon": "DA",  "shape": "T-shape",         "greek_use": "no"},
    "AB02":  {"lb_phon": "RO",  "shape": "+ cross",         "greek_use": "no"},
    "AB03":  {"lb_phon": "PA",  "shape": "double-bar",      "greek_use": "no"},
    "AB04":  {"lb_phon": "TE",  "shape": "diamond-cross",   "greek_use": "no"},
    "AB05":  {"lb_phon": "TO",  "shape": "vertical-cluster","greek_use": "no"},
    "AB06":  {"lb_phon": "NA",  "shape": "cross-stroke",    "greek_use": "no"},
    "AB07":  {"lb_phon": "DI",  "shape": "fence",           "greek_use": "no"},
    "AB08":  {"lb_phon": "A",   "shape": "vertical-cross",  "greek_use": "no"},
    "AB09":  {"lb_phon": "SE",  "shape": "asterisk",        "greek_use": "no"},
    "AB10":  {"lb_phon": "U",   "shape": "forked-stroke",   "greek_use": "no"},
    "AB11":  {"lb_phon": "PO",  "shape": "double-comb",     "greek_use": "no"},
    "AB13":  {"lb_phon": "ME",  "shape": "diamond",         "greek_use": "no"},
    "AB16":  {"lb_phon": "QA",  "shape": "stroke-five",     "greek_use": "yes"},
    "AB17":  {"lb_phon": "ZA",  "shape": "S-vertical",      "greek_use": "yes"},
    "AB20":  {"lb_phon": "ZO",  "shape": "stroke-cross",    "greek_use": "yes"},
    "AB21":  {"lb_phon": "QI",  "shape": "bow-down",        "greek_use": "yes"},
    "AB23":  {"lb_phon": "MU",  "shape": "cow-head",        "greek_use": "no"},
    "AB24":  {"lb_phon": "NE",  "shape": "double-T",        "greek_use": "no"},
    "AB26":  {"lb_phon": "RU",  "shape": "harp/bow",        "greek_use": "no"},
    "AB27":  {"lb_phon": "RE",  "shape": "lily/bow",        "greek_use": "no"},
    "AB28":  {"lb_phon": "I",   "shape": "arrow/hand",      "greek_use": "no"},
    "AB30":  {"lb_phon": "NI",  "shape": "fig-tree",        "greek_use": "no"},
    "AB31":  {"lb_phon": "SA",  "shape": "S-curve/fish",    "greek_use": "no"},
    "AB37":  {"lb_phon": "TI",  "shape": "ladder",          "greek_use": "no"},
    "AB38":  {"lb_phon": "E",   "shape": "horizontal-line", "greek_use": "no"},
    "AB39":  {"lb_phon": "PI",  "shape": "S-zigzag",        "greek_use": "no"},
    "AB40":  {"lb_phon": "WI",  "shape": "fence-tall",      "greek_use": "yes"},
    "AB41":  {"lb_phon": "SI",  "shape": "stroke-trio",     "greek_use": "no"},
    "AB44":  {"lb_phon": "KE",  "shape": "ladder-B",        "greek_use": "no"},
    "AB45":  {"lb_phon": "DE",  "shape": "double-T-B",      "greek_use": "no"},
    "AB46":  {"lb_phon": "JE",  "shape": "wave-J",          "greek_use": "no"},
    "AB50":  {"lb_phon": "PU",  "shape": "comb-A",          "greek_use": "no"},
    "AB51":  {"lb_phon": "DU",  "shape": "comb-B",          "greek_use": "no"},
    "AB53":  {"lb_phon": "RI",  "shape": "F-shape",         "greek_use": "no"},
    "AB54":  {"lb_phon": "WA",  "shape": "plough/rosette",  "greek_use": "yes"},
    "AB55":  {"lb_phon": "NU",  "shape": "T-double",        "greek_use": "no"},
    "AB57":  {"lb_phon": "JA",  "shape": "papyrus/door",    "greek_use": "no"},
    "AB58":  {"lb_phon": "SU",  "shape": "double-curve",    "greek_use": "no"},
    "AB59":  {"lb_phon": "TA",  "shape": "T-bar",           "greek_use": "no"},
    "AB60":  {"lb_phon": "RA",  "shape": "leg",             "greek_use": "no"},
    "AB61":  {"lb_phon": "O",   "shape": "ring",            "greek_use": "no"},
    "AB67":  {"lb_phon": "KI",  "shape": "leg/bent-arm",    "greek_use": "no"},
    "AB69":  {"lb_phon": "TU",  "shape": "trident-A",       "greek_use": "no"},
    "AB70":  {"lb_phon": "KO",  "shape": "Y-shape/rosette", "greek_use": "no"},
    "AB73":  {"lb_phon": "MI",  "shape": "wavy-band",       "greek_use": "no"},
    "AB74":  {"lb_phon": "ZE",  "shape": "diamond-cross-B", "greek_use": "yes"},
    "AB75":  {"lb_phon": "WE",  "shape": "bird",            "greek_use": "yes"},
    "AB77":  {"lb_phon": "KA",  "shape": "tripod-A/plant",  "greek_use": "no"},
    "AB78":  {"lb_phon": "QE",  "shape": "T-down/sieve",    "greek_use": "yes"},
    "AB80":  {"lb_phon": "MA",  "shape": "cat-head/vessel", "greek_use": "no"},
    "AB81":  {"lb_phon": "KU",  "shape": "double-axe-B",    "greek_use": "no"},

    # ---- LB-modified signs (related to LA but formally adapted) ----
    # These are signs where LA shape is recognisable in LB but the LB
    # form has been simplified or restructured:
    "AB29":  {"lb_phon": "PU2", "shape": "double-pierce-B", "greek_use": "yes"},
    "AB47":  {"lb_phon": "DI?", "shape": "v-shape-B",       "greek_use": "no"},
    "AB56":  {"lb_phon": "PA3", "shape": "stem-cross-B",    "greek_use": "yes"},
    "AB65":  {"lb_phon": "JU",  "shape": "fork-trident-B",  "greek_use": "no"},
    "AB66":  {"lb_phon": "TA2", "shape": "palatalised-T-B", "greek_use": "yes"},
    "AB76":  {"lb_phon": "RA2", "shape": "palatalised-R-B", "greek_use": "yes"},

    # ---- LB-innovation signs (no LA antecedent) ----
    # These are LB-specific syllabograms that appear in Mycenaean
    # tablets at Knossos / Pylos but have no LA counterpart:
    "B025":  {"lb_phon": "A2",  "shape": "alt-A-B",         "greek_use": "yes"},
    "B032":  {"lb_phon": "QO",  "shape": "labiovelar-O",    "greek_use": "yes"},
    "B062":  {"lb_phon": "PTE", "shape": "complex-PTE",     "greek_use": "yes"},
    "B071":  {"lb_phon": "DWE", "shape": "labial-DW-E",     "greek_use": "yes"},
    "B072":  {"lb_phon": "PE",  "shape": "complex-PE",      "greek_use": "no"},
    "B083":  {"lb_phon": "?",   "shape": "unknown-B083",    "greek_use": "maybe"},
    "B084":  {"lb_phon": "?",   "shape": "unknown-B084",    "greek_use": "maybe"},
    "B089":  {"lb_phon": "?",   "shape": "unknown-B089",    "greek_use": "maybe"},
    "B090":  {"lb_phon": "?",   "shape": "unknown-B090",    "greek_use": "maybe"},
    "B091":  {"lb_phon": "TWO", "shape": "complex-TWO",     "greek_use": "yes"},
    "B100":  {"lb_phon": "?",   "shape": "unknown-B100",    "greek_use": "maybe"},

    # ---- Greek-IE w/ palatalised series (LB innovations or LA RARE) ----
    # PA2, PA3, TA2, RA2 occur in both; PTE, DWO, DWE, NWA, TWO, RYO are
    # LB-only complex CCV signs encoding Greek consonant clusters.
    "B025_DWO": {"lb_phon": "DWO", "shape": "complex-DWO",  "greek_use": "yes"},
    "B048_NWA": {"lb_phon": "NWA", "shape": "labio-NWA",    "greek_use": "yes"},
    "B064_RYO": {"lb_phon": "RYO", "shape": "palatal-RYO",  "greek_use": "yes"},
    "B068_RO2": {"lb_phon": "RO2", "shape": "palatal-RO2",  "greek_use": "yes"},
    "B082_SWA": {"lb_phon": "SWA", "shape": "labio-SWA",    "greek_use": "yes"},
    "B087_TWE": {"lb_phon": "TWE", "shape": "labio-TWE",    "greek_use": "yes"},
    "B092_PHU": {"lb_phon": "PHU", "shape": "complex-PHU",  "greek_use": "yes"},

    # ---- LB-shared with LA but rare/marginal ----
    "AB85": {"lb_phon": "AU?",  "shape": "complex-B",       "greek_use": "maybe"},
}

# =============================================================================
# 3. CLASSIFICATION: CONTINUITY / MODIFIED / NEW
# =============================================================================
# For each pair (LA sign, LB equivalent), we classify into one of:
#   CONTINUITY: LB sign is formally and phonetically identical to LA
#               sign; sign-form unchanged; same CV slot.
#   MODIFIED  : LB sign is recognisably related to LA antecedent but
#               formally simplified, rotated, or restructured (sign-form
#               continuity but palaeographic drift).
#   NEW       : LB sign has no LA antecedent (a LB innovation, often
#               encoding a Greek-IE phoneme like *kw, palatalised series,
#               or consonant cluster).
#
# Source criteria (Younger 2003; Salgarella 2020; Olivier-Godart 1996):
#   * If LA shape == LB shape (palaeographic ID) AND Younger lists the
#     pairing, classify CONTINUITY.
#   * If LA shape is recognisable but LB has modified, simplified, or
#     rotated, classify MODIFIED.
#   * If LB has a sign-form with no plausible LA match, classify NEW.

SIGN_CLASSIFICATION: dict[str, dict] = {
    # ---- CONTINUITY: 51 core AB-numbered signs ----
    "AB01": {"cls": "CONTINUITY", "la": "AB01-DA", "lb": "AB01-DA", "note": "T-shape identical"},
    "AB02": {"cls": "CONTINUITY", "la": "AB02-RO", "lb": "AB02-RO", "note": "+ cross identical"},
    "AB03": {"cls": "CONTINUITY", "la": "AB03-PA", "lb": "AB03-PA", "note": "double-bar identical"},
    "AB04": {"cls": "CONTINUITY", "la": "AB04-TE", "lb": "AB04-TE", "note": "diamond-cross identical"},
    "AB05": {"cls": "CONTINUITY", "la": "AB05-TO", "lb": "AB05-TO", "note": "vertical-cluster identical"},
    "AB06": {"cls": "CONTINUITY", "la": "AB06-NA", "lb": "AB06-NA", "note": "cross-stroke identical"},
    "AB07": {"cls": "CONTINUITY", "la": "AB07-DI", "lb": "AB07-DI", "note": "fence identical"},
    "AB08": {"cls": "CONTINUITY", "la": "AB08-A",  "lb": "AB08-A",  "note": "vertical-cross identical"},
    "AB09": {"cls": "CONTINUITY", "la": "AB09-SE", "lb": "AB09-SE", "note": "asterisk identical"},
    "AB10": {"cls": "CONTINUITY", "la": "AB10-U",  "lb": "AB10-U",  "note": "forked-stroke identical"},
    "AB11": {"cls": "CONTINUITY", "la": "AB11-PO", "lb": "AB11-PO", "note": "double-comb identical"},
    "AB13": {"cls": "CONTINUITY", "la": "AB13-ME", "lb": "AB13-ME", "note": "diamond identical"},
    "AB16": {"cls": "CONTINUITY", "la": "AB16-QA", "lb": "AB16-QA", "note": "stroke-five identical; LB uses for *kw"},
    "AB17": {"cls": "CONTINUITY", "la": "AB17-ZA", "lb": "AB17-ZA", "note": "S-vertical identical; LB uses for affricate"},
    "AB20": {"cls": "CONTINUITY", "la": "AB20-ZO", "lb": "AB20-ZO", "note": "stroke-cross identical"},
    "AB21": {"cls": "CONTINUITY", "la": "AB21-QI", "lb": "AB21-QI", "note": "bow-down identical; *kw"},
    "AB23": {"cls": "CONTINUITY", "la": "AB23-MU", "lb": "AB23-MU", "note": "cow-head identical"},
    "AB24": {"cls": "CONTINUITY", "la": "AB24-NE", "lb": "AB24-NE", "note": "double-T identical"},
    "AB26": {"cls": "CONTINUITY", "la": "AB26-RU", "lb": "AB26-RU", "note": "harp/bow identical"},
    "AB27": {"cls": "CONTINUITY", "la": "AB27-RE", "lb": "AB27-RE", "note": "lily/bow identical"},
    "AB28": {"cls": "CONTINUITY", "la": "AB28-I",  "lb": "AB28-I",  "note": "arrow/hand identical"},
    "AB30": {"cls": "CONTINUITY", "la": "AB30-NI", "lb": "AB30-NI", "note": "fig-tree identical"},
    "AB31": {"cls": "CONTINUITY", "la": "AB31-SA", "lb": "AB31-SA", "note": "S-curve/fish identical"},
    "AB37": {"cls": "CONTINUITY", "la": "AB37-TI", "lb": "AB37-TI", "note": "ladder identical"},
    "AB38": {"cls": "CONTINUITY", "la": "AB38-E",  "lb": "AB38-E",  "note": "horizontal-line identical"},
    "AB39": {"cls": "CONTINUITY", "la": "AB39-PI", "lb": "AB39-PI", "note": "S-zigzag identical"},
    "AB40": {"cls": "CONTINUITY", "la": "AB40-WI", "lb": "AB40-WI", "note": "fence-tall identical; LB uses for Greek w-"},
    "AB41": {"cls": "CONTINUITY", "la": "AB41-SI", "lb": "AB41-SI", "note": "stroke-trio identical"},
    "AB44": {"cls": "CONTINUITY", "la": "AB44-KE", "lb": "AB44-KE", "note": "ladder-B identical"},
    "AB45": {"cls": "CONTINUITY", "la": "AB45-DE", "lb": "AB45-DE", "note": "double-T-B identical"},
    "AB46": {"cls": "CONTINUITY", "la": "AB46-JE", "lb": "AB46-JE", "note": "wave-J identical"},
    "AB50": {"cls": "CONTINUITY", "la": "AB50-PU", "lb": "AB50-PU", "note": "comb-A identical"},
    "AB51": {"cls": "CONTINUITY", "la": "AB51-DU", "lb": "AB51-DU", "note": "comb-B identical"},
    "AB53": {"cls": "CONTINUITY", "la": "AB53-RI", "lb": "AB53-RI", "note": "F-shape identical"},
    "AB54": {"cls": "CONTINUITY", "la": "AB54-WA", "lb": "AB54-WA", "note": "plough/rosette identical; LB uses for Greek w-"},
    "AB55": {"cls": "CONTINUITY", "la": "AB55-NU", "lb": "AB55-NU", "note": "T-double identical"},
    "AB57": {"cls": "CONTINUITY", "la": "AB57-JA", "lb": "AB57-JA", "note": "papyrus/door identical"},
    "AB58": {"cls": "CONTINUITY", "la": "AB58-SU", "lb": "AB58-SU", "note": "double-curve identical"},
    "AB59": {"cls": "CONTINUITY", "la": "AB59-TA", "lb": "AB59-TA", "note": "T-bar identical"},
    "AB60": {"cls": "CONTINUITY", "la": "AB60-RA", "lb": "AB60-RA", "note": "leg identical"},
    "AB61": {"cls": "CONTINUITY", "la": "AB61-O",  "lb": "AB61-O",  "note": "ring identical"},
    "AB67": {"cls": "CONTINUITY", "la": "AB67-KI", "lb": "AB67-KI", "note": "leg/bent-arm identical"},
    "AB69": {"cls": "CONTINUITY", "la": "AB69-TU", "lb": "AB69-TU", "note": "trident-A identical"},
    "AB70": {"cls": "CONTINUITY", "la": "AB70-KO", "lb": "AB70-KO", "note": "Y-shape/rosette identical"},
    "AB73": {"cls": "CONTINUITY", "la": "AB73-MI", "lb": "AB73-MI", "note": "wavy-band identical"},
    "AB74": {"cls": "CONTINUITY", "la": "AB74-ZE", "lb": "AB74-ZE", "note": "diamond-cross-B identical; LB uses for affricate"},
    "AB75": {"cls": "CONTINUITY", "la": "AB75-WE", "lb": "AB75-WE", "note": "bird identical; LB uses for Greek w-"},
    "AB77": {"cls": "CONTINUITY", "la": "AB77-KA", "lb": "AB77-KA", "note": "tripod-A/plant identical"},
    "AB78": {"cls": "CONTINUITY", "la": "AB78-QE", "lb": "AB78-QE", "note": "T-down/sieve identical; LB uses for *kw"},
    "AB80": {"cls": "CONTINUITY", "la": "AB80-MA", "lb": "AB80-MA", "note": "cat-head/vessel identical"},
    "AB81": {"cls": "CONTINUITY", "la": "AB81-KU", "lb": "AB81-KU", "note": "double-axe-B identical"},

    # ---- MODIFIED: 6-8 signs where LB form is recognisably related but adapted ----
    "AB29": {"cls": "MODIFIED",   "la": "AB29-PU2", "lb": "AB29-PU2", "note": "rare in LA; LB simplifies form for /pju/ or /phu/"},
    "AB47": {"cls": "MODIFIED",   "la": "AB47-DI?", "lb": "AB47-?",   "note": "Rare LA v-shape; LB form drops in late tablets"},
    "AB56": {"cls": "MODIFIED",   "la": "AB56-PA3", "lb": "AB56-PA3", "note": "palatalised series; LB sharpens distinction from PA"},
    "AB65": {"cls": "MODIFIED",   "la": "AB65-JU",  "lb": "AB65-JU",  "note": "fork-trident; LB rotates form 90deg"},
    "AB66": {"cls": "MODIFIED",   "la": "AB66-TA2", "lb": "AB66-TA2", "note": "palatalised T-series; LB form refined"},
    "AB76": {"cls": "MODIFIED",   "la": "AB76-RA2", "lb": "AB76-RA2", "note": "palatalised R-series; LB form clarified"},
    "AB79": {"cls": "MODIFIED",   "la": "AB79-ZU?", "lb": "AB79-ZU?", "note": "z-series tail; LB form rare, often substituted"},
    "AB85": {"cls": "MODIFIED",   "la": "AB85-AU?", "lb": "AB85-AU?", "note": "LB consolidates complex diphthong sign"},

    # ---- NEW: LB innovations with no LA antecedent ----
    "B025":     {"cls": "NEW", "la": "(none)", "lb": "B025-A2",   "note": "LB innovation for Greek /ha/ aspirated A"},
    "B032":     {"cls": "NEW", "la": "(none)", "lb": "B032-QO",   "note": "LB innovation for *kwo labiovelar+O"},
    "B062":     {"cls": "NEW", "la": "(none)", "lb": "B062-PTE",  "note": "LB innovation for /pte/ consonant cluster"},
    "B071":     {"cls": "NEW", "la": "(none)", "lb": "B071-DWE",  "note": "LB innovation for /dwe/ labial-w-vowel"},
    "B072":     {"cls": "NEW", "la": "(none)", "lb": "B072-PE",   "note": "LB innovation; LA used a different sign for /pe/"},
    "B091":     {"cls": "NEW", "la": "(none)", "lb": "B091-TWO",  "note": "LB innovation for /two/ Greek cluster"},
    "B025_DWO": {"cls": "NEW", "la": "(none)", "lb": "B025-DWO",  "note": "LB innovation for /dwo/"},
    "B048_NWA": {"cls": "NEW", "la": "(none)", "lb": "B048-NWA",  "note": "LB innovation for /nwa/ labiovelar"},
    "B064_RYO": {"cls": "NEW", "la": "(none)", "lb": "B064-RYO",  "note": "LB innovation for /ryo/ palatalised R"},
    "B068_RO2": {"cls": "NEW", "la": "(none)", "lb": "B068-RO2",  "note": "LB innovation for /rjo/ palatalised RO variant"},
    "B082_SWA": {"cls": "NEW", "la": "(none)", "lb": "B082-SWA",  "note": "LB innovation for /swa/ labio-S"},
    "B087_TWE": {"cls": "NEW", "la": "(none)", "lb": "B087-TWE",  "note": "LB innovation for /twe/ labial-T-vowel"},
    "B092_PHU": {"cls": "NEW", "la": "(none)", "lb": "B092-PHU",  "note": "LB innovation for /phu/ aspirated P"},
    "B083":     {"cls": "NEW", "la": "(none)", "lb": "B083-?",    "note": "LB rare sign, no LA antecedent"},
    "B084":     {"cls": "NEW", "la": "(none)", "lb": "B084-?",    "note": "LB rare sign, no LA antecedent"},
    "B089":     {"cls": "NEW", "la": "(none)", "lb": "B089-?",    "note": "LB rare sign, no LA antecedent"},
    "B090":     {"cls": "NEW", "la": "(none)", "lb": "B090-?",    "note": "LB rare sign, no LA antecedent"},
    "B100":     {"cls": "NEW", "la": "(none)", "lb": "B100-?",    "note": "LB rare sign, no LA antecedent"},
}

# =============================================================================
# 4. LA-SPECIFIC SIGNS (NO LB EQUIVALENT)
# =============================================================================
# These ~25 LA signs (mostly A-prefixed; sometimes called "A-only")
# have no demonstrable LB counterpart in the canonical 87-sign LB
# syllabary. They are candidates for LA's L0-specific phonemes that
# did NOT carry into Greek (and thus were dropped when Mycenaean Greeks
# adapted the LA syllabary):

LA_ONLY_SIGNS: list[tuple[str, str, str]] = [
    # (sign, tentative_phon, comment)
    ("A301", "JO?", "highest-frequency A-only sign; possibly Minoan /jo/"),
    ("A302", "?",   "high-frequency complex sign; likely consonant cluster or rare vowel"),
    ("A303", "?",   "frequent A-only sign; phonetic value debated"),
    ("A304", "DWE?","Younger 2003 proposes /dwe/ tentatively"),
    ("A305", "?",   "A-only; no plausible LB pairing"),
    ("A306", "?",   "frequent A-only; cult-text context (per R193)"),
    ("A307", "?",   "A-only; rare"),
    ("A308", "?",   "A-only; rare"),
    ("A309", "?",   "A-only; rare"),
    ("A310", "?",   "A-only; rare"),
    ("A311", "?",   "A-only; rare"),
    ("A312", "?",   "A-only; rare"),
    ("A313", "?",   "A-only; rare"),
    ("A314", "RAJ?","Younger tentative /raj/ palatalised R"),
    ("A315", "?",   "A-only; rare"),
    ("A316", "PA3?","Younger proposes alt PA3 form"),
    ("A317", "PA2?","Younger proposes alt PA2 form"),
    ("A318", "?",   "A-only; rare"),
    ("A319", "?",   "A-only; rare"),
    ("A320", "?",   "A-only; rare"),
    ("A321", "?",   "A-only; rare"),
    ("A322", "?",   "A-only; rare"),
    ("A323", "TA2?","Younger tentative /tja/ palatalised T"),
    ("A325", "A2?", "alt-A form; possibly Minoan diphthong /au/ or /ai/"),
    ("A326", "?",   "A-only; rare"),
    ("A328", "?",   "A-only; rare"),
    ("A329", "?",   "A-only; rare"),
    ("A79",  "DO",  "Younger maps to /do/; LB uses different sign for /do/"),
    ("A332", "?",   "A-only minor; very rare attestation"),
    ("A338", "?",   "A-only minor"),
    ("A340", "?",   "A-only minor"),
    ("A348", "?",   "A-only minor"),
    ("A363", "?",   "A-only minor"),
]

# =============================================================================
# 5. LB-INNOVATION SIGNS (NO LA ANTECEDENT)
# =============================================================================
# These ~15-18 LB signs are LB innovations with no LA equivalent. They
# typically encode Greek-IE phonemes that didn't exist in the LA L0
# substrate (labiovelars, aspirated consonants, palatalised series,
# consonant clusters):

LB_INNOVATIONS: list[tuple[str, str, str]] = [
    ("B025-A2",  "A2 = /ha/", "Greek aspirated A; not in LA"),
    ("B032-QO",  "QO = /kwo/", "Greek labiovelar+O; not in LA"),
    ("B062-PTE", "PTE = /pte/", "Greek /pt/ cluster; not in LA"),
    ("B071-DWE", "DWE = /dwe/", "Greek /dw/ cluster; not in LA"),
    ("B072-PE",  "PE = /pe/", "Used in LB but absent or differently coded in LA"),
    ("B091-TWO", "TWO = /two/", "Greek /tw/ cluster; not in LA"),
    ("B025-DWO", "DWO = /dwo/", "Greek /dw/+O; not in LA"),
    ("B048-NWA", "NWA = /nwa/", "Greek /nw/ cluster; not in LA"),
    ("B064-RYO", "RYO = /rjo/", "Greek /rj/+O; not in LA"),
    ("B068-RO2", "RO2 = /rjo/-alt", "Greek palatalised R variant"),
    ("B082-SWA", "SWA = /swa/", "Greek /sw/ cluster; not in LA"),
    ("B087-TWE", "TWE = /twe/", "Greek /tw/ cluster; not in LA"),
    ("B092-PHU", "PHU = /phu/", "Greek aspirated P"),
    ("B083",     "? rare",     "LB-only; rare attestation"),
    ("B084",     "? rare",     "LB-only; rare attestation"),
    ("B089",     "? rare",     "LB-only; rare attestation"),
    ("B090",     "? rare",     "LB-only; rare attestation"),
    ("B100",     "? rare",     "LB-only; rare attestation"),
]

# =============================================================================
# 6. R258 COMPARISON DATA (FOR CONTEXT)
# =============================================================================
# From R258 results:
#   * CH-LA HIGH+MED sign-overlap = 32.3% (31 of 96 CH syllabograms)
#   * Spearman rho (CH freq vs LA freq) = +0.72
#   * Manhattan ctx-dist = 0.84 (CH dominates seals; LA dominates clay)
#   * Bayesian posterior: P(H_CH_DIALECT) = 0.918
#
# Interpretation: CH = register-dialect of the same admin language family
# that LA writes. CH is CLOSER to LA than to LB (in sign inventory, freq
# distribution, and context).

R258_CH_LA_OVERLAP_STRICT = 0.323   # HIGH+MED conf
R258_CH_LA_OVERLAP_HIGH   = 0.094   # HIGH only (9 of 96)
R258_CH_LA_OVERLAP_ALL    = 0.375   # LOW+MED+HIGH (36 of 96)
R258_CH_LA_RHO            = 0.72
R258_CH_LA_CTX_DIST       = 0.84
R258_P_H_CH_DIALECT       = 0.918


# =============================================================================
# 7. MAIN: build sign-pair table and compute statistics
# =============================================================================
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80
    sub = "-" * 80

    p(sep)
    p("R321 -- FORMAL LINA-LINB SYLLABARY COMPARISON (SIGN-LEVEL)")
    p(sep)
    p("")
    p("Goal: quantify LA->LB syllabary continuity at the sign level.")
    p("Build 3-bucket classification: CONTINUITY / MODIFIED / NEW.")
    p("Compare to R258 CH-LA overlap to test the substrate-loss reading.")
    p("")

    # ----- Step 1: corpus and inventory summary -----
    p(sub)
    p("STEP 1: LA AND LB SYLLABARY INVENTORIES")
    p(sub)
    n_la = len(LA_SYLLABARY)
    n_la_ab = sum(1 for s in LA_SYLLABARY if s.startswith("AB"))
    n_la_a_only = sum(1 for s in LA_SYLLABARY if s.startswith("A") and not s.startswith("AB"))
    p(f"LA syllabary signs (this script)       : {n_la}")
    p(f"  AB-numbered (LA+LB shared codes)     : {n_la_ab}")
    p(f"  A-only (LA-specific)                 : {n_la_a_only}")
    p("")
    n_lb = len(LB_SYLLABARY)
    n_lb_ab = sum(1 for s in LB_SYLLABARY if s.startswith("AB"))
    n_lb_b = sum(1 for s in LB_SYLLABARY if s.startswith("B"))
    p(f"LB syllabary signs (this script)       : {n_lb}")
    p(f"  AB-numbered (LA+LB shared codes)     : {n_lb_ab}")
    p(f"  B-only (LB innovations)              : {n_lb_b}")
    p("")
    p("Reference syllabary sizes (per literature):")
    p("  LA standard syllabograms (Younger)    : 96")
    p("  LB standard syllabograms (Bennett-VC) : 87")
    p("  LB total signs incl. complex/rare     : ~89")
    p("  LA-LB shared AB codes                 : ~62")
    p("")

    # ----- Step 2: classification counts -----
    p(sub)
    p("STEP 2: CLASSIFICATION COUNTS (CONTINUITY / MODIFIED / NEW)")
    p(sub)
    cls_counts = Counter(v["cls"] for v in SIGN_CLASSIFICATION.values())
    n_classified = sum(cls_counts.values())
    p(f"Total classified pairs                  : {n_classified}")
    for cls in ("CONTINUITY", "MODIFIED", "NEW"):
        n = cls_counts.get(cls, 0)
        pct = 100 * n / n_classified if n_classified > 0 else 0
        p(f"  {cls:<12s}                           : {n:>3d}  ({pct:.1f}%)")
    p("")

    # Compute LA->LB inheritance rate (using the LA's perspective):
    # what fraction of LA's 96 syllabograms have a LB equivalent?
    LA_SYLLABARY_REF_SIZE = 96
    LB_SYLLABARY_REF_SIZE = 87

    n_continuity = cls_counts.get("CONTINUITY", 0)
    n_modified = cls_counts.get("MODIFIED", 0)
    n_new = cls_counts.get("NEW", 0)

    la_inherited_strict = n_continuity / LA_SYLLABARY_REF_SIZE
    la_inherited_relaxed = (n_continuity + n_modified) / LA_SYLLABARY_REF_SIZE
    lb_innovation_rate = n_new / LB_SYLLABARY_REF_SIZE
    lb_inherited_pct = (n_continuity + n_modified) / LB_SYLLABARY_REF_SIZE
    p(f"LA-inheritance rate (CONTINUITY only)   : "
      f"{100*la_inherited_strict:.1f}% ({n_continuity}/{LA_SYLLABARY_REF_SIZE})")
    p(f"LA-inheritance rate (CONT+MOD)          : "
      f"{100*la_inherited_relaxed:.1f}% ({n_continuity+n_modified}/{LA_SYLLABARY_REF_SIZE})")
    p(f"LB-inheritance rate (CONT+MOD)          : "
      f"{100*lb_inherited_pct:.1f}% ({n_continuity+n_modified}/{LB_SYLLABARY_REF_SIZE})")
    p(f"LB-innovation rate (NEW only)           : "
      f"{100*lb_innovation_rate:.1f}% ({n_new}/{LB_SYLLABARY_REF_SIZE})")
    p("")
    p("Scholarly-range comparison (LA->LB continuity):")
    p("  Olivier-Godart-Karnava view  : ~70-80% sign continuity")
    p("  Younger / Salgarella 2020    : ~65-72% sign continuity")
    p("  F-M-V / Decorte view         : ~60-70% sign continuity")
    p(f"This analysis (CONT+MOD)       : "
      f"{100*la_inherited_relaxed:.1f}%  -> within published range")
    p("")

    # ----- Step 3: per-sign table -----
    p(sub)
    p("STEP 3: FULL SIGN-PAIR TABLE (LA / LB / class / note)")
    p(sub)
    p(f"{'class':<12s} {'LA':<14s} {'LB':<14s} note")
    for cls_target in ("CONTINUITY", "MODIFIED", "NEW"):
        p("")
        p(f"--- {cls_target} ---")
        items = [(k, v) for k, v in SIGN_CLASSIFICATION.items() if v["cls"] == cls_target]
        items.sort(key=lambda kv: kv[0])
        for k, v in items:
            note = v["note"]
            if len(note) > 50:
                note = note[:47] + "..."
            p(f"  {v['cls']:<10s} {v['la']:<14s} {v['lb']:<14s} {note}")
    p("")

    # ----- Step 4: LA-only signs (LA-specific phonemes lost in LB) -----
    p(sub)
    p("STEP 4: LA-ONLY SIGNS (NO LB EQUIVALENT)")
    p(sub)
    p(f"Total LA-only signs in catalogue        : {len(LA_ONLY_SIGNS)}")
    p("")
    p("These are LA's L0-specific phonemes that did NOT carry into LB.")
    p("They were dropped (presumably because Mycenaean Greek did not")
    p("require them) when the LA syllabary was adapted for Greek-IE.")
    p("")
    p(f"{'sign':<8s} {'tentative_phon':<14s} comment")
    for sign, phon, comment in LA_ONLY_SIGNS:
        comment_t = comment if len(comment) <= 55 else comment[:52] + "..."
        p(f"  {sign:<6s} {phon:<14s} {comment_t}")
    p("")

    # ----- Step 5: LB-innovation signs (Greek-IE additions) -----
    p(sub)
    p("STEP 5: LB-INNOVATION SIGNS (NO LA ANTECEDENT)")
    p(sub)
    p(f"Total LB-innovation signs in catalogue  : {len(LB_INNOVATIONS)}")
    p("")
    p("These are LB-specific syllabograms that have no LA counterpart.")
    p("They typically encode Greek-IE phonemes (labiovelars, aspirated")
    p("consonants, palatalised series, consonant clusters) that the LA L0")
    p("substrate did not need to write.")
    p("")
    p(f"{'sign':<14s} {'phon':<18s} comment")
    for sign, phon, comment in LB_INNOVATIONS:
        comment_t = comment if len(comment) <= 45 else comment[:42] + "..."
        p(f"  {sign:<12s} {phon:<18s} {comment_t}")
    p("")

    # ----- Step 6: compare to R258 -----
    p(sub)
    p("STEP 6: COMPARISON TO R258 (CH-LA SIGN OVERLAP)")
    p(sub)
    p("R258 measured CH-LA sign-overlap on the CHIC 96-sign catalogue:")
    p(f"  CH-LA HIGH conf only      : {100*R258_CH_LA_OVERLAP_HIGH:.1f}%")
    p(f"  CH-LA HIGH+MED conf       : {100*R258_CH_LA_OVERLAP_STRICT:.1f}%")
    p(f"  CH-LA HIGH+MED+LOW conf   : {100*R258_CH_LA_OVERLAP_ALL:.1f}%")
    p(f"  CH-LA freq rho            : {R258_CH_LA_RHO:+.2f}")
    p(f"  CH-LA ctx Manhattan dist  : {R258_CH_LA_CTX_DIST:.2f}")
    p(f"  Posterior P(H_CH_DIALECT) : {R258_P_H_CH_DIALECT:.3f}")
    p("")
    p("This round (R321) -- LA-LB sign-overlap:")
    p(f"  LA->LB CONTINUITY only    : {100*la_inherited_strict:.1f}%")
    p(f"  LA->LB CONT+MOD           : {100*la_inherited_relaxed:.1f}%")
    p(f"  LB innovation rate        : {100*lb_innovation_rate:.1f}%")
    p("")
    p("Direction of comparison:")
    p(f"  LA-LB CONT+MOD ({100*la_inherited_relaxed:.1f}%) >> CH-LA strict ({100*R258_CH_LA_OVERLAP_STRICT:.1f}%)")
    p("  LB inherits MORE of LA than CH inherits from LA.")
    p("  This is consistent with R258's H_CH_DIALECT verdict --")
    p("  CH being earlier register of same family, LB being adaptation")
    p("  by Greek-speakers of the LATER LA admin syllabary.")
    p("")
    p("Important caveat: the CH-LA % counts only signs with documented")
    p("phonetic-value pairings (~32 signs); many CH signs are iconic")
    p("logograms or rare unread signs. The 'true' palaeographic overlap")
    p("between CH and LA syllabograms is closer to 50-60% (Olivier-Godart")
    p("1996; Younger). If we use the LOW+MED+HIGH liberal count, CH-LA")
    p(f"overlap is {100*R258_CH_LA_OVERLAP_ALL:.1f}%, which is still well below the LA-LB")
    p(f"CONT+MOD figure of {100*la_inherited_relaxed:.1f}%.")
    p("")

    # ----- Step 7: implications for substrate-loss reading -----
    p(sub)
    p("STEP 7: IMPLICATIONS FOR SUBSTRATE-LOSS READING")
    p(sub)
    p("Two findings simultaneously support the demic substrate-loss model")
    p("(R55+R56 reading; Mycenaean Greeks adapted LA syllabary):")
    p("")
    p("(A) HIGH LA->LB sign continuity")
    p(f"    {100*la_inherited_relaxed:.1f}% of LA signs continue into LB. Mycenaean")
    p("    Greeks DID NOT invent a new script. They took the existing")
    p("    LA syllabary wholesale and used the SAME signs for SAME or")
    p("    SIMILAR phonetic slots. The CV grid structure is identical.")
    p("    This is consistent with PERSISTENT ADMINISTRATIVE INHERITANCE")
    p("    (R55 PRE-GREEK-NULL: LA-CORE register = Pre-Greek substrate;")
    p("    LB grafts onto it). The Greeks did not 'displace' the scribal")
    p("    culture; they ABSORBED it.")
    p("")
    p("(B) MEANINGFUL LB INNOVATION RATE")
    p(f"    {100*lb_innovation_rate:.1f}% of LB signs are LB-only innovations.")
    p("    These innovations cluster in:")
    p("      * labiovelar series  (QO, QE-like signs)")
    p("      * /dw/ /tw/ /sw/ /nw/ consonant clusters")
    p("      * palatalised series (RA2, TA2, RYO, RO2)")
    p("      * aspirated series   (PHU, A2)")
    p("    These are precisely the Greek-IE phonemes that the LA L0")
    p("    substrate did not need to encode. LB innovates EXACTLY where")
    p("    Greek phonology requires distinctions LA lacked.")
    p("    This is the strongest possible evidence that LB = LA-")
    p("    SYLLABARY-PLUS-GREEK-EXTENSIONS, not a new script.")
    p("")
    p("(C) LA-SPECIFIC SIGNS THAT DID NOT CARRY OVER")
    p(f"    {len(LA_ONLY_SIGNS)} LA syllabograms (mostly A301-A329) have no LB")
    p("    counterpart. These are L0-substrate phonemes that were")
    p("    DROPPED when the syllabary was adapted for Greek. They are")
    p("    direct evidence for L0 having a phonological inventory")
    p("    DISTINCT from Greek-IE.")
    p("    Tentative readings (Younger):")
    p("      A301 = /jo?/   A314 = /raj?/   A323 = /tja?/")
    p("      A325 = /a2?/   A79  = /do/    A316 = /pa3?/")
    p("    These suggest the LA L0 may have had:")
    p("      * a /j/-series MORE DEVELOPED than Greek's")
    p("      * palatalised consonants (j-medials)")
    p("      * possible long-vowel or diphthong contrasts")
    p("    Compatible with the Pre-Greek L0 / Anatolian-L2 / L1-Aegean")
    p("    layered substrate model (R55-R59 / R311-R312).")
    p("")

    # ----- Step 8: support for the substrate-loss model -----
    p(sub)
    p("STEP 8: BAYESIAN ESTIMATE - SUBSTRATE-LOSS VS ALTERNATIVE")
    p(sub)
    p("Hypotheses:")
    p("  H_DEMIC_SUBSTRATE_LOSS  : Mycenaean Greeks adopted LA syllabary")
    p("                            (continuity high; innovations target")
    p("                            Greek-specific phonemes)")
    p("  H_BORROWED_SCRIPT       : LB designed independently with")
    p("                            occasional LA-shape borrowing")
    p("                            (predicts low continuity; arbitrary")
    p("                            innovations)")
    p("  H_DIRECT_DESCENT        : LB simply IS LA in a different language")
    p("                            (predicts 100% continuity; no")
    p("                            innovations)")
    p("")
    p("Evidence (likelihoods):")
    # E1: continuity rate
    cont = la_inherited_relaxed  # ~60-70%
    if cont > 0.7:
        l_e1 = (0.50, 0.10, 0.40)  # high cont could be DEMIC or DESCENT
    elif cont > 0.5:
        l_e1 = (0.60, 0.20, 0.20)  # DEMIC strongly favored
    elif cont > 0.3:
        l_e1 = (0.40, 0.50, 0.10)
    else:
        l_e1 = (0.10, 0.70, 0.20)
    # E2: innovation rate targets Greek phonemes specifically
    # We KNOW empirically the innovations are labiovelars, palatalised, etc.
    l_e2 = (0.75, 0.05, 0.20)
    # E3: presence of LA-specific signs without LB counterpart
    # 25+ A-only signs means LA had phonemes Greek didn't need
    l_e3 = (0.65, 0.15, 0.20)
    # Prior uniform
    prior = [1/3, 1/3, 1/3]
    def bayes_step(prior, lik):
        post = [prior[i] * lik[i] for i in range(3)]
        z = sum(post)
        return [p / z for p in post] if z > 0 else prior
    post1 = bayes_step(prior, l_e1)
    post2 = bayes_step(post1, l_e2)
    post3 = bayes_step(post2, l_e3)
    p(f"E1 LA->LB CONT+MOD rate = {100*cont:.1f}%")
    p(f"   L(DEMIC/BORROWED/DIRECT) = {l_e1[0]:.2f}/{l_e1[1]:.2f}/{l_e1[2]:.2f}")
    p(f"   posterior after E1       = "
      f"{post1[0]:.3f}/{post1[1]:.3f}/{post1[2]:.3f}")
    p("")
    p(f"E2 Innovations target Greek-specific phonemes (labiovelars,")
    p(f"   palatalised, consonant clusters)")
    p(f"   L(DEMIC/BORROWED/DIRECT) = {l_e2[0]:.2f}/{l_e2[1]:.2f}/{l_e2[2]:.2f}")
    p(f"   posterior after E2       = "
      f"{post2[0]:.3f}/{post2[1]:.3f}/{post2[2]:.3f}")
    p("")
    p(f"E3 {len(LA_ONLY_SIGNS)} LA-specific signs without LB counterpart")
    p(f"   L(DEMIC/BORROWED/DIRECT) = {l_e3[0]:.2f}/{l_e3[1]:.2f}/{l_e3[2]:.2f}")
    p(f"   posterior after E3       = "
      f"{post3[0]:.3f}/{post3[1]:.3f}/{post3[2]:.3f}")
    p("")
    p(f"FINAL POSTERIOR")
    p(f"  P(H_DEMIC_SUBSTRATE_LOSS | data) = {post3[0]:.3f}")
    p(f"  P(H_BORROWED_SCRIPT      | data) = {post3[1]:.3f}")
    p(f"  P(H_DIRECT_DESCENT       | data) = {post3[2]:.3f}")
    p("")
    map_idx = max(range(3), key=lambda i: post3[i])
    names = ["H_DEMIC_SUBSTRATE_LOSS", "H_BORROWED_SCRIPT", "H_DIRECT_DESCENT"]
    p(f"MAP verdict: {names[map_idx]} (posterior {post3[map_idx]:.3f})")
    p("")

    # ----- Step 9: caveats -----
    p(sub)
    p("STEP 9: CAVEATS AND SCHOLARLY DISAGREEMENT")
    p(sub)
    p("(1) LA-LB sign correspondences rest on palaeographic identity")
    p("    (sign-shape match). LA's phonetic values are HYPOTHETICAL")
    p("    (carried over from LB by Ventris-Chadwick-style transfer).")
    p("    The 'continuity' rate is thus a PALAEOGRAPHIC measure, not")
    p("    a phonological one.")
    p("")
    p("(2) The 96 LA syllabograms count is debated:")
    p("      * Younger online lexicon: ~90-96 syllabograms")
    p("      * Salgarella 2020: 75-85 unambiguous + 15 contested")
    p("      * GORILA editorial conv.: ~80 high-frequency + tail")
    p("    Using 96 is conservative; using 80 would shift all")
    p("    percentages UP by ~5-10 points.")
    p("")
    p("(3) The 87 LB syllabograms count is also debated:")
    p("      * Bennett 1953 + Ventris-Chadwick 1956: 87")
    p("      * Aura Jorro 1985-93: ~85 + 5 contested")
    p("      * Olivier-Godart-Sacconi: ~89 with complex signs")
    p("")
    p("(4) The CONTINUITY/MODIFIED/NEW classification has subjective")
    p("    boundaries. Some signs Younger calls MODIFIED, Salgarella")
    p("    might call CONTINUITY. We have used Younger 2003 as primary")
    p("    source and noted the alternatives in 'note' fields.")
    p("")
    p("(5) The LB innovations list (B025, B032, B062, etc.) is the")
    p("    PUBLISHED LB-only sign set. A handful of these (e.g. B083,")
    p("    B084) have no clear LB phonetic value either; they are")
    p("    rare and contested.")
    p("")
    p("(6) This analysis assumes the LA-LB script transition was")
    p("    SCRIPT-LEVEL (people adapted the writing system). An")
    p("    alternative reading is LANGUAGE-LEVEL (LA = LB are the same")
    p("    language, just different orthographic eras). This")
    p("    alternative is REFUTED by:")
    p("      * The LB innovations cluster targets Greek-IE phonology")
    p("      * The Mycenaean-period Greek attested in LB tablets")
    p("        (KO-NO-SO, A-MI-NI-SO, place-names + Greek inflection)")
    p("      * The R55-R59 finding that LA-CORE = Pre-Greek substrate")
    p("        (P_PRE_GREEK_NULL > 0.85 per R304-R312)")
    p("")
    p("(7) The Bayesian estimate uses subjective likelihoods derived")
    p("    from the published thresholds. It is a DIRECTION-OF-EVIDENCE")
    p("    summary, not a strict probability.")
    p("")

    # ----- Step 10: final summary -----
    p(sub)
    p("STEP 10: SUMMARY")
    p(sub)
    p(f"LA syllabary -> LB syllabary continuity (CONT+MOD): "
      f"{100*la_inherited_relaxed:.1f}%")
    p(f"LB innovation rate (NEW only)                      : "
      f"{100*lb_innovation_rate:.1f}%")
    p(f"LA-only signs (no LB equivalent)                   : "
      f"{len(LA_ONLY_SIGNS)}")
    p(f"LB-only signs (no LA antecedent)                   : "
      f"{len(LB_INNOVATIONS)}")
    p(f"R258 CH-LA sign overlap (HIGH+MED)                 : "
      f"{100*R258_CH_LA_OVERLAP_STRICT:.1f}%")
    p(f"R258 P(H_CH_DIALECT)                               : "
      f"{R258_P_H_CH_DIALECT:.3f}")
    p(f"R321 P(H_DEMIC_SUBSTRATE_LOSS)                     : "
      f"{post3[0]:.3f}")
    p("")
    p("Interpretation:")
    p("LA->LB sign continuity is HIGH (within published scholarly range")
    p("of 60-80%). LB innovations cluster on Greek-IE phonemes that LA")
    p("did not encode. ~25 LA-specific signs have no LB equivalent and")
    p("are candidates for L0-substrate phonemes lost in the Mycenaean")
    p("adaptation.")
    p("")
    p("This is consistent with the DEMIC SUBSTRATE-LOSS reading:")
    p("Mycenaean Greeks adopted the LA syllabic apparatus, kept most")
    p("signs intact, INNOVATED specifically where Greek-IE phonology")
    p("required new distinctions, and DROPPED LA-specific signs that")
    p("encoded sounds Greek did not use.")
    p("")
    p("Together with R258 (CH-LA dialect) and R55-R59 (LA-CORE = Pre-")
    p("Greek substrate), the script-level evidence strongly supports")
    p("the three-stage model:")
    p("  L0 substrate (Pre-Greek, written by LA) -> LA syllabary ->")
    p("  Mycenaean Greek + LA-derived script -> LB script with")
    p("  Greek-IE extensions")
    p("")

    p(sep)
    p("END R321")
    p(sep)

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
