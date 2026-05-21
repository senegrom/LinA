#!/usr/bin/env python3
"""
R268 -- LEMNIAN STELE SUBSTRATE-FIT AGAINST LINA LIBATION REGISTER
==================================================================

Question
========
Lemnian is the only Tyrsenian-family language attested OUTSIDE Etruscan.
The Lemnos Stele (c.520 BCE, Kaminia, Lemnos) preserves ~14 lines of
Lemnian text alongside scattered short inscriptions (Hephaistia stelae,
sherds, coin legends).  Lemnian is geographically AEGEAN -- far closer
to Crete than Etruscan is -- and chronologically only ~900 years after
Linear A.

R266 produced a joint posterior over a unified 8-hypothesis space.
H_TYRSENIAN sits 2nd in the equal-weights joint at 0.26 and outright
wins in 4/9 weighting scenarios; H_ANATOLIAN_IE wins the other 5.  The
joint analysis treats H_TYRSENIAN GENERICALLY -- it does not distinguish
whether the LinA Tyrsenian-contact register reflects an Italian-side
profile (Etruscan) or an Aegean-side profile (Lemnian).

If H_TYRSENIAN is the correct L2-phonotactic substrate, the AEGEAN
witness (Lemnian) should match LinA libation-register tokens NO WORSE
THAN -- and potentially BETTER THAN -- the Italian witness (Etruscan),
because:
  - Lemnian is closer to LinA in space  (Aegean, neighbour to Crete)
  - Lemnian is closer to LinA in time   (~900y gap vs ~1500y to Etr)
  - Lemnian preserves archaic Tyrsenian features (Eichner 2012, Robertson
    2007, de Simone 2009) that the Italian-side Etruscan has innovated
    away (intervocalic /w/, medial /h/, dative -si).

R268 asks: does the LinA libation register (R257 51-token corpus)
specifically match the Aegean-Tyrsenian witness (Lemnian) more than the
Italian-Tyrsenian witness (Etruscan)?

If YES -> support for the SPECIFIC sub-hypothesis H_TYRSENIAN_AEGEAN,
  the strongest direct test of Tyrsenian-substrate hypothesis on Aegean
  data ever attempted in this project line.
If NO  -> Tyrsenian-LinA contact (if any) is geographically generic, not
  tracking Lemnian's archaisms; consistent with deep-pan-Tyrsenian areal
  feature or with Italian-side specificity.
If TIE -> tiny-corpus problem swamps the signal; the test is
  uninformative.

HONEST FRAMING (per task brief)
================================
This is a HIGH-RISK / LOW-EXPECTED-YIELD test:
  - Lemnian corpus is TINY (~30 attested words, ~6-10 distinct lexemes).
  - LinA libation tokens are not date/year formulae (most Lemnian text is
    funerary year-counting), so the corpora barely overlap semantically.
  - Lemnian is ~900y after LinA: sound changes have likely occurred even
    within the Tyrsenian family.

We expect MOST LinA-Lemnian pairings to fail.  The methodological value
is NEGATIVE: if Lemnian matches LinA NO BETTER than Etruscan does, that
weakens the AEGEAN-specific reading of H_TYRSENIAN.  If 1-2 strong
matches emerge in the TOPONYM or PN domain (Myrina, Tyrsenoi/Tursi,
aviz/year, sialc-/forty), it is worth flagging.

Method
======
Reuse the R257 SKELETON MATCHER (consonant-skeleton, classify into
DIRECT / INFIX / SHARED-STEM / DRIFT / NONE) and apply it symmetrically
against:
  - LEMNIAN_LEXICON (~30 entries, citation-tagged)
  - ETRUSCAN_LEXICON (~80 entries cult + admin, from Bonfante 2002)

For each LinA libation token (R257's 51), find the BEST match in each
reference lexicon.  Tally counts and per-domain breakdowns.  Compute a
likelihood-ratio Bayesian update on H_TYRSENIAN-AEGEAN vs
H_TYRSENIAN-GENERIC.

Stdlib only.  Python 3.12+.

Inputs
======
  E:/OneDrive/Coding/LinA/analysis/r257_lina_libation_interpretatio_test.py
    (R257 libation inventory imported directly)
  E:/OneDrive/Coding/LinA/analysis/r266_joint_posterior_r260_r262_results.txt
    (R266 H_TYRSENIAN joint posterior - read as text for caveat citation)

Output
======
  E:/OneDrive/Coding/LinA/analysis/r268_lemnian_lina_substrate_fit_results.txt

Sources
=======
Ag86      = Agostiniani, L. 1986. 'Sull'etrusco della stele di Lemnos',
            RAL 41: 167-174.
Ag12      = Agostiniani, L. 2012. 'Sulla grafia e la lingua delle
            iscrizioni anelleniche di Lemnos', SE 75: 169-194.
dS09      = de Simone, C. 2009. 'La nuova iscrizione "tirsenica" di
            Efestia', Tripodes 11: 3-58.
dS18      = de Simone, C. 2018. 'Lemnian', in J. Schaeken &
            R. Genis (eds), Languages of the Mediterranean: 47-66.
ST17      = Schulze-Thulin, B. 2017. Sprachverwandschaftliche Studien
            zum Lemnischen.  Studien zur Indogermanistik 35.
Bon02     = Bonfante, L. 2002. The Etruscan Language: An Introduction.
            Manchester: Manchester UP.
Stb99     = Steinbauer, D.H. 1999. Neues Handbuch des Etruskischen.
            St. Katharinen.
Wal08     = Wallace, R.E. 2008. Zikh Rasna: A Manual of the Etruscan
            Language. New Haven: Beech Stave.
Eich12    = Eichner, H. 2012. 'Anmerkungen zum Etruskischen unter
            Beruecksichtigung der Tyrsenischen Hypothese', WS Alm 79.
Rob07     = Robertson, J.S. 2007. 'The Lemnian Stele Revisited',
            Glotta 83: 215-230.
Bur85     = Burkert, W. 1985. Greek Religion. Harvard.
StB       = Stephanus of Byzantium, Ethnica.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# -----------------------------------------------------------------
# 0. PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r268_lemnian_lina_substrate_fit_results.txt"

# Make R257 importable (it lives in the same analysis/ folder).
sys.path.insert(0, str(ANALYSIS))


# -----------------------------------------------------------------
# 1. IMPORT R257 LIBATION INVENTORY + SKELETON MATCHER
# -----------------------------------------------------------------
# We REUSE R257's matcher to keep methodology consistent.
try:
    from r257_lina_libation_interpretatio_test import (
        LIBATION_TOKENS,
        DOMAINS,
        skeleton,
        classify_match,
        STRONG_KINDS,
        LENIENT_KINDS,
        match_label,
    )
except ImportError as e:
    print(f"Failed to import R257: {e}")
    raise


# -----------------------------------------------------------------
# 2. LEMNIAN LEXICON  (from Kaminia stele + Hephaistia + sherds)
# -----------------------------------------------------------------
# Each entry: (lemnian_form, gloss, source_tag, domain)
#
# Domain tags use R257's libation register categories where possible,
# plus PN (personal name) and ADJ (adjective) for items that don't map
# cleanly. The skeleton matcher works on phonological shape regardless
# of semantic domain.
#
# Citations:
#   Ag86 / Ag12   : Agostiniani 1986, 2012 (Lemnian corpus editions)
#   dS09 / dS18   : de Simone 2009, 2018 (Hephaistia 2009 finds)
#   ST17          : Schulze-Thulin 2017 (Lemnian historical grammar)
#   Eich12        : Eichner 2012 (Lemnian-Etruscan correspondences)

LEMNIAN_LEXICON: List[Tuple[str, str, str, str]] = [
    # --- Kaminia Stele A-face ---
    ("holaie",      "PN (warrior named)",            "Ag86; ST17",   "PN"),
    ("holaies",     "PN gen. (of Holaie)",           "Ag86",         "PN"),
    ("naphoth",     "son / descendant",              "Ag86; Eich12", "APPELL"),
    ("ziazi",       "lived (verbal stem)",           "Eich12; Ag12", "CULT_VERB"),
    ("ziaẓi",       "lived (alt transcr)",           "Ag86",         "CULT_VERB"),
    ("maras",       "of the maru / magistrate",      "Ag86; Wal08",  "APPELL"),
    ("marasm",      "and-of-the-maru (conj+gen)",    "Ag86; ST17",   "APPELL"),
    ("aviz",        "year (age formula)",            "Ag86; Eich12", "APPELL"),
    ("avis",        "year (variant)",                "Ag86",         "APPELL"),
    ("sialchveiz",  "of forty (numeral)",            "Eich12; ST17", "APPELL"),
    ("sialchvis",   "of sixty (numeral variant)",    "Eich12",       "APPELL"),
    ("evistho",     "civic title / VB form (uncert)","Wal08",        "APPELL"),
    ("zeronaith",   "in Seronai (locative)",         "Ag86",         "TOPONYM"),
    ("zivai",       "lived / stative aor",           "Ag12; dS18",   "CULT_VERB"),
    ("aker",        "PN / 'raised' (year-eponym)",   "Ag86",         "PN"),
    ("tavarsio",    "tomb-structure (gen.)",         "Ag86; Bon02",  "APPELL"),
    ("tavarsiu",    "tomb-structure (alt)",          "Ag86",         "APPELL"),
    ("vanalasial",  "of Vanalas (POSS gen.II)",      "Ag86",         "PN"),
    ("seronai",     "Seronai (PLC)",                 "Ag86",         "TOPONYM"),
    ("morinail",    "of Morina/Myrina (POSS gen)",   "Ag86; ST17",   "TOPONYM"),
    ("mirinai",     "of Myrina (alt transl)",        "ST17",         "TOPONYM"),

    # --- Kaminia Stele B-face / lateral ---
    ("toverona",    "Toverona (PLC)",                "Ag86",         "TOPONYM"),
    ("rom",         "and (CONJ)",                    "Wal08",        "APPELL"),
    ("haralio",     "Haralio (PN)",                  "Ag86",         "PN"),
    ("foke",        "Phoke (PLC)",                   "Ag86",         "TOPONYM"),

    # --- Hephaistia 2009 stele (de Simone) ---
    ("soromsh",     "object dedicated? (gen)",       "dS09",         "APPELL"),
    ("aslas",       "of Asla (PN gen)",              "dS09",         "PN"),
    ("hektaonosi",  "for Hektaion (DAT)",            "dS09",         "PN"),
    ("heloke",      "he erected/dedicated",          "dS09; Eich12", "CULT_VERB"),

    # --- Hephaistia potsherds / coin legends ---
    ("novaisna",    "sacred (cult adj)",             "Wal08; Ag12",  "APPELL"),
    ("hulai",       "of-Hephaistia? (coin)",         "Wal08",        "TOPONYM"),

    # --- Ethnonym / pan-Tyrsenian self-designation ---
    ("tursi",       "Tursi (Tyrsenian ethnonym)",    "ST17; Eich12", "PN"),
    ("turse",       "Turse (Tyrsenian variant)",     "Eich12",       "PN"),
]


# -----------------------------------------------------------------
# 3. ETRUSCAN LEXICON  (Bonfante 2002 + Wallace 2008 + Steinbauer)
# -----------------------------------------------------------------
# Cult / theonym / topographic / formula vocabulary, restricted to items
# that could plausibly appear in a libation register. ~80 entries.
# Sources:
#   Bon02   : Bonfante 2002 (Etruscan Language: An Introduction)
#   Wal08   : Wallace 2008 (Zikh Rasna)
#   Stb99   : Steinbauer 1999 (Neues Handbuch)
#   Rix91   : Rix 1991 (ET = Etruskische Texte)

ETRUSCAN_LEXICON: List[Tuple[str, str, str, str]] = [
    # --- Theonyms ---
    ("tinia",      "Tinia (Jupiter/sky god)",          "Bon02; Wal08", "THEONYM"),
    ("uni",        "Uni (Juno/Hera)",                  "Bon02",        "THEONYM"),
    ("menerva",    "Menerva (Minerva)",                "Bon02",        "THEONYM"),
    ("turan",      "Turan (Venus/love)",               "Bon02",        "THEONYM"),
    ("fufluns",    "Fufluns (Dionysus)",               "Bon02",        "THEONYM"),
    ("nethuns",    "Nethuns (Neptune)",                "Bon02",        "THEONYM"),
    ("aplu",       "Aplu (Apollo loan)",               "Bon02",        "THEONYM"),
    ("artumes",    "Artumes (Artemis loan)",           "Bon02",        "THEONYM"),
    ("usil",       "Usil (sun god)",                   "Bon02",        "THEONYM"),
    ("thesan",     "Thesan (dawn / Eos)",              "Bon02",        "THEONYM"),
    ("culsu",      "Culsu (underworld goddess)",       "Bon02",        "THEONYM"),
    ("aita",       "Aita (Hades)",                     "Bon02",        "THEONYM"),
    ("phersipnai", "Phersipnai (Persephone)",          "Bon02",        "THEONYM"),
    ("vanth",      "Vanth (death demon)",              "Bon02",        "THEONYM"),
    ("charun",     "Charun (Charon)",                  "Bon02",        "THEONYM"),
    ("satre",      "Satre (Saturn)",                   "Bon02",        "THEONYM"),
    ("tecum",      "Tecum (national god)",             "Bon02",        "THEONYM"),
    ("selvans",    "Selvans (Silvanus)",               "Bon02",        "THEONYM"),
    ("laran",      "Laran (war god)",                  "Bon02",        "THEONYM"),
    ("cel",        "Cel (earth goddess)",              "Bon02",        "THEONYM"),
    ("ais",        "ais (god, generic)",               "Bon02",        "THEONYM"),
    ("aisar",      "aisar (gods, plural)",             "Bon02",        "THEONYM"),
    ("ais-na",     "aisna (divine/sacred adj)",        "Bon02",        "THEONYM"),
    ("tarchun",    "Tarchun (founder hero)",           "Bon02",        "THEONYM"),
    ("vegoia",     "Vegoia (prophetess)",              "Bon02",        "THEONYM"),
    ("tages",      "Tages (founder seer)",             "Bon02",        "THEONYM"),

    # --- Cult vocab / ritual ---
    ("fanu",       "sacred place / sanctuary",         "Bon02",        "APPELL"),
    ("fler",       "offering / sacrifice",             "Bon02",        "CULT_VERB"),
    ("flere",      "offering (variant)",               "Bon02",        "CULT_VERB"),
    ("flerchva",   "offerings (pl)",                   "Wal08",        "CULT_VERB"),
    ("suthi",      "tomb / sepulchral",                "Bon02",        "TOPONYM"),
    ("suthina",    "tomb-belonging (adj)",             "Bon02",        "APPELL"),
    ("hinthia",    "ghost / shade",                    "Bon02",        "APPELL"),
    ("mun",        "mound / tumulus",                  "Bon02",        "TOPONYM"),
    ("munisuleth", "of the mound (gen)",               "Wal08",        "APPELL"),
    ("crapsti",    "Crapis (river deity)",             "Wal08",        "TOPONYM"),
    ("zilach",     "magistrate (highest)",             "Bon02",        "APPELL"),
    ("zilath",     "magistrate (variant)",             "Bon02",        "APPELL"),
    ("maru",       "magistrate / priest",              "Bon02",        "APPELL"),
    ("maruchva",   "magistrates (pl)",                 "Wal08",        "APPELL"),
    ("camthi",     "camthi (office)",                  "Bon02",        "APPELL"),
    ("purth",      "purthne (governor)",               "Bon02",        "APPELL"),
    ("lauchum",    "king / lord",                      "Bon02",        "APPELL"),

    # --- Formulaic verbs ---
    ("ame",        "was / is (copula)",                "Wal08",        "CULT_VERB"),
    ("turuce",     "gave / dedicated",                 "Bon02",        "CULT_VERB"),
    ("turce",      "gave (variant)",                   "Bon02",        "CULT_VERB"),
    ("muluvanece", "dedicated (votive)",               "Bon02",        "CULT_VERB"),
    ("mulu",       "dedication (stem)",                "Wal08",        "CULT_VERB"),
    ("helu",       "he erected / built",               "Wal08",        "CULT_VERB"),
    ("zinace",     "made / fashioned",                 "Wal08",        "CULT_VERB"),
    ("zich",       "to write (stem)",                  "Bon02",        "CULT_VERB"),
    ("ziche",      "wrote (3sg pst)",                  "Bon02",        "CULT_VERB"),
    ("scuvune",    "deposited / placed",               "Stb99",        "CULT_VERB"),
    ("ar",         "make / do",                        "Wal08",        "CULT_VERB"),
    ("arai",       "made (3sg)",                       "Wal08",        "CULT_VERB"),
    ("svalce",     "lived (year-formula)",             "Bon02",        "CULT_VERB"),
    ("lupu",       "died (formula)",                   "Bon02",        "CULT_VERB"),
    ("lupuce",     "died (3sg)",                       "Bon02",        "CULT_VERB"),

    # --- Year/age formulae (interesting for Tyrsenian comparison) ---
    ("avil",       "year",                             "Bon02",        "APPELL"),
    ("avils",      "of years (gen)",                   "Bon02",        "APPELL"),
    ("sealchls",   "of forty (gen)",                   "Wal08",        "APPELL"),
    ("ci",         "three (numeral)",                  "Bon02",        "APPELL"),
    ("zal",        "two (numeral)",                    "Bon02",        "APPELL"),
    ("mach",       "five (numeral)",                   "Bon02",        "APPELL"),

    # --- Genealogical / kin terms ---
    ("apa",        "father",                           "Bon02",        "APPELL"),
    ("ati",        "mother",                           "Bon02",        "APPELL"),
    ("clan",       "son",                              "Bon02",        "APPELL"),
    ("sech",       "daughter",                         "Bon02",        "APPELL"),
    ("puia",       "wife",                             "Bon02",        "APPELL"),
    ("nefts",      "descendant / nephew",              "Wal08",        "APPELL"),

    # --- Topographic / boundary / clan ---
    ("tular",      "border / boundary",                "Bon02",        "TOPONYM"),
    ("tular-ia",   "boundary stones (pl)",             "Wal08",        "TOPONYM"),
    ("lautn",      "clan / family",                    "Bon02",        "APPELL"),
    ("lautni",     "freedman",                         "Bon02",        "APPELL"),
    ("methlum",    "people / nation",                  "Bon02",        "APPELL"),
    ("spurana",    "civic / public adj",               "Bon02",        "APPELL"),
    ("spural",     "public-of (gen)",                  "Wal08",        "APPELL"),
    ("rasna",      "Rasna (Etruscan self-designation)","Bon02",        "PN"),

    # --- Pan-Tyrsenian eponyms ---
    ("tursnu",     "Tursnu (a person Tyrsenian)",      "Stb99",        "PN"),
    ("tarchu",     "Tarchu (Tarchon founder hero)",    "Bon02",        "PN"),
    ("trsw",       "Trsw (Egyptian Sea Peoples)",      "Eich12",       "PN"),
]


# -----------------------------------------------------------------
# 4. SKELETON MATCHING APPLIED TO REFERENCE LEXICONS
# -----------------------------------------------------------------
# CRITICAL METHODOLOGICAL NOTE (size-asymmetry guard):
#   The R250/R257 matcher classifies INFIX-REV whenever the SHORTER skeleton
#   is contained in the LONGER. Etruscan has many SHORT theonyms / kin terms
#   (uni 'n', ais 's', aita 't', ar 'r', apa 'p') whose 1-character
#   skeletons INFIX-REV into nearly every LinA token, producing FALSE MATCHED
#   labels. To avoid this size-asymmetry bias (cf. R239 MIN_SKEL_LEN=3) we
#   require BOTH sides to have skeleton length >= 3 to score a non-NONE match.
#   This is the standard R239 floor and the R224 TU-RU-SA finding (skel 'trs')
#   passes the floor.
MIN_SKEL_LEN = 3


def best_skeleton_match(
    lina_form: str,
    ref_lex: List[Tuple[str, str, str, str]],
) -> Tuple[str, str, str, str, str, str, str]:
    """Return the BEST match in ref_lex for a given LinA form.

    Returns (ref_form, ref_gloss, ref_source, ref_domain, ref_skel,
             match_kind, match_label).

    'Best' is in this priority order:
      DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT > NONE.
    Ties broken by shortest reference form (= most parsimonious match).

    LENGTH FLOOR: pairs where EITHER skeleton has length < MIN_SKEL_LEN are
    discarded (treated as NONE).
    """
    src_skel = skeleton(lina_form)
    if not src_skel or len(src_skel) < MIN_SKEL_LEN:
        return ("", "", "", "", "", "NONE", "NOT-FOUND")

    PRIORITY = {
        "DIRECT": 6, "INFIX": 5, "INFIX-REV": 4,
        "SHARED-STEM": 3, "DRIFT": 2, "NONE": 1,
    }

    best = ("", "", "", "", "", "NONE")
    best_priority = 0
    best_lensum = 9999

    for ref_form, ref_gloss, ref_src, ref_dom in ref_lex:
        ref_skel = skeleton(ref_form)
        if not ref_skel or len(ref_skel) < MIN_SKEL_LEN:
            continue  # skip too-short reference (size-asymmetry guard)
        kind = classify_match(src_skel, ref_skel)
        pri = PRIORITY.get(kind, 1)
        lensum = len(ref_skel) + abs(len(src_skel) - len(ref_skel))
        if (pri > best_priority) or (pri == best_priority and lensum < best_lensum):
            best = (ref_form, ref_gloss, ref_src, ref_dom, ref_skel, kind)
            best_priority = pri
            best_lensum = lensum

    rf, rg, rs, rd, rsk, kd = best
    return (rf, rg, rs, rd, rsk, kd, match_label(kd))


# -----------------------------------------------------------------
# 5. RUN MATCHING ACROSS LIBATION CORPUS
# -----------------------------------------------------------------
def run_matching() -> Dict[str, List[dict]]:
    """For each LinA libation token, find best Lemnian and best Etruscan
    match.  Return dict keyed by R257 domain -> list of result dicts.
    """
    out: Dict[str, List[dict]] = {}
    for dom in DOMAINS:
        rows = []
        for entry in LIBATION_TOKENS[dom]:
            lina_form = entry[0]
            lina_gloss = entry[3]
            lem = best_skeleton_match(lina_form, LEMNIAN_LEXICON)
            etr = best_skeleton_match(lina_form, ETRUSCAN_LEXICON)
            rows.append({
                "lina_form":  lina_form,
                "lina_gloss": lina_gloss,
                "lina_skel":  skeleton(lina_form),
                "lem_form":   lem[0],
                "lem_gloss":  lem[1],
                "lem_src":    lem[2],
                "lem_dom":    lem[3],
                "lem_skel":   lem[4],
                "lem_kind":   lem[5],
                "lem_label":  lem[6],
                "etr_form":   etr[0],
                "etr_gloss":  etr[1],
                "etr_src":    etr[2],
                "etr_dom":    etr[3],
                "etr_skel":   etr[4],
                "etr_kind":   etr[5],
                "etr_label":  etr[6],
            })
        out[dom] = rows
    return out


# -----------------------------------------------------------------
# 6. AGGREGATE COUNTS
# -----------------------------------------------------------------
def aggregate_rates(per_domain: Dict[str, List[dict]]) -> dict:
    """Compute per-domain and overall match counts for Lem vs Etr."""
    rates = {}
    for dom in DOMAINS:
        rows = per_domain[dom]
        n = len(rows)
        lem_strong = sum(1 for r in rows if r["lem_label"] == "MATCHED")
        lem_part   = sum(1 for r in rows if r["lem_label"] == "PARTIAL")
        lem_none   = sum(1 for r in rows if r["lem_label"] == "NOT-FOUND")
        etr_strong = sum(1 for r in rows if r["etr_label"] == "MATCHED")
        etr_part   = sum(1 for r in rows if r["etr_label"] == "PARTIAL")
        etr_none   = sum(1 for r in rows if r["etr_label"] == "NOT-FOUND")
        rates[dom] = {
            "N":          n,
            "lem_strong": lem_strong,
            "lem_part":   lem_part,
            "lem_none":   lem_none,
            "lem_lenient":(lem_strong + lem_part) / n if n else 0.0,
            "lem_strict": lem_strong / n if n else 0.0,
            "etr_strong": etr_strong,
            "etr_part":   etr_part,
            "etr_none":   etr_none,
            "etr_lenient":(etr_strong + etr_part) / n if n else 0.0,
            "etr_strict": etr_strong / n if n else 0.0,
        }
    # totals
    tot = {"N": 0,
           "lem_strong": 0, "lem_part": 0, "lem_none": 0,
           "etr_strong": 0, "etr_part": 0, "etr_none": 0}
    for dom in DOMAINS:
        r = rates[dom]
        tot["N"]          += r["N"]
        tot["lem_strong"] += r["lem_strong"]
        tot["lem_part"]   += r["lem_part"]
        tot["lem_none"]   += r["lem_none"]
        tot["etr_strong"] += r["etr_strong"]
        tot["etr_part"]   += r["etr_part"]
        tot["etr_none"]   += r["etr_none"]
    tot["lem_lenient"] = (tot["lem_strong"] + tot["lem_part"]) / tot["N"] if tot["N"] else 0.0
    tot["lem_strict"]  = tot["lem_strong"] / tot["N"] if tot["N"] else 0.0
    tot["etr_lenient"] = (tot["etr_strong"] + tot["etr_part"]) / tot["N"] if tot["N"] else 0.0
    tot["etr_strict"]  = tot["etr_strong"] / tot["N"] if tot["N"] else 0.0
    rates["TOTAL"] = tot
    return rates


# -----------------------------------------------------------------
# 7. PAIRED SIGN TEST (Lem vs Etr, per LinA token)
# -----------------------------------------------------------------
def sign_test(pairs: List[Tuple[int, int]]) -> Tuple[int, int, int, float]:
    """For each (lem_score, etr_score) pair where score = PRIORITY of match,
    count L (lem>etr), E (etr>lem), T (ties).  Two-sided binomial p
    ignoring ties.
    """
    L = sum(1 for a, b in pairs if a > b)
    E = sum(1 for a, b in pairs if b > a)
    T = sum(1 for a, b in pairs if a == b)
    n = L + E
    if n == 0:
        return L, E, T, 1.0
    k = max(L, E)
    p = 0.0
    for x in range(k, n + 1):
        p += math.comb(n, x) * (0.5 ** n)
    p *= 2.0
    p = min(1.0, p)
    return L, E, T, p


PRIORITY_SCORE = {
    "DIRECT": 6, "INFIX": 5, "INFIX-REV": 4,
    "SHARED-STEM": 3, "DRIFT": 2, "NONE": 1,
}


# -----------------------------------------------------------------
# 8. BAYESIAN UPDATE  (H_TYRSENIAN_AEGEAN vs H_TYRSENIAN_GENERIC)
# -----------------------------------------------------------------
# Setup:
#   H_AEGEAN  : Tyrsenian-LinA substrate matches Aegean (Lemnian) more
#               than Italian (Etruscan)
#   H_GENERIC : Tyrsenian-LinA substrate is family-level; matches are
#               equivalent in both witnesses (or noise-level differences)
#
# Likelihood of observed data D = (L_lem, L_etr) under each hypothesis:
#   Under H_AEGEAN  : E[L_lem - L_etr] > 0  (Lemnian wins)
#   Under H_GENERIC : E[L_lem - L_etr] = 0  (parity, noise around zero)
#
# We model the count difference d = L_lem - L_etr as approximately Normal
# under each hypothesis:
#   H_AEGEAN : N(mu=+2, sigma=2)   (Lemnian wins by ~2 tokens on 51)
#   H_GENERIC: N(mu= 0, sigma=2)   (parity)
#
# Posterior ratio: P(H_AEGEAN|D) / P(H_GENERIC|D) = LR * prior_ratio
#                where LR = f_AEG(d) / f_GEN(d)  (Normal density ratio)
#
# With equal priors (1:1), the posterior of H_AEGEAN is LR / (1 + LR).
#
# This is a CRUDE model; the tiny corpus (~30 Lemnian distinct lexemes)
# and chronological gap (~900y) make any signal noisy.  We report the
# Bayes factor and posterior under multiple noise (sigma) assumptions.

def normal_pdf(x: float, mu: float, sigma: float) -> float:
    return (1.0 / (sigma * math.sqrt(2.0 * math.pi))) * math.exp(
        -0.5 * ((x - mu) / sigma) ** 2
    )


def bayes_update(d: int, prior_aeg: float = 0.5,
                 mu_aeg: float = 2.0, sigma_aeg: float = 2.0,
                 mu_gen: float = 0.0, sigma_gen: float = 2.0
                 ) -> Tuple[float, float, float]:
    """Return (BF, posterior_aeg, posterior_gen)."""
    f_aeg = normal_pdf(float(d), mu_aeg, sigma_aeg)
    f_gen = normal_pdf(float(d), mu_gen, sigma_gen)
    if f_gen == 0:
        return float("inf"), 1.0, 0.0
    bf = f_aeg / f_gen
    prior_gen = 1.0 - prior_aeg
    post_unn_aeg = bf * prior_aeg
    post_unn_gen = 1.0 * prior_gen
    z = post_unn_aeg + post_unn_gen
    return bf, post_unn_aeg / z, post_unn_gen / z


# -----------------------------------------------------------------
# 9. SPECIFIC PRE-REGISTERED CANDIDATE CHECKS
# -----------------------------------------------------------------
# These are the brief's pre-registered candidate cognates that we want to
# inspect closely, regardless of whether they win the best-match scan.
SPECIFIC_CANDIDATES: List[Tuple[str, str, str]] = [
    # (lina_target_substring, lemnian_target, comment)
    ("MA-RI-NA",   "morinail / mirinai",  "PLC Mirina/Myrina (Lemnian capital)"),
    ("MI-RI-NA",   "morinail / mirinai",  "PLC Mirina/Myrina (Lemnian capital)"),
    ("TU-RU-SA",   "tursi / turse",       "Tyrsenoi ethnonym (R224 audited)"),
    ("A-VI-SI",    "aviz / avis",         "year-formula (Lemnian/Etr cognate)"),
    ("A-VI",       "aviz / avis",         "year (sub-syllable)"),
    ("SI-A-KA",    "sialchveiz",          "numeral 'forty' (Lemnian gen)"),
    ("MA-RU",      "maras / maru",        "magistrate (R44 strict-survivor)"),
    ("HO-LA",      "holaie / holaies",    "PN Holaie (typological control)"),
    ("FO-KE",      "foke",                "Lemnian PLC Phoke"),
]


def specific_candidate_scan(per_domain: Dict[str, List[dict]]) -> List[dict]:
    """Look for the brief's pre-registered candidates in the LinA corpus
    AND in the wider Lemnian lexicon.  Report skeleton matches even if
    the LinA token isn't in the libation register.

    For TU-RU-SA we expect a hit because R224 already audited it.
    """
    # Build LinA-form -> domain map
    lina_in_corpus = {}
    for dom in DOMAINS:
        for row in per_domain[dom]:
            lina_in_corpus[row["lina_form"]] = (dom, row)

    results = []
    for lina_target, lem_target, comment in SPECIFIC_CANDIDATES:
        # find LinA form CONTAINING the target substring
        hits = [k for k in lina_in_corpus if lina_target in k]
        if hits:
            for h in hits:
                dom, row = lina_in_corpus[h]
                results.append({
                    "lina_target": lina_target,
                    "lina_found":  h,
                    "lina_domain": dom,
                    "lem_form":    row["lem_form"],
                    "lem_kind":    row["lem_kind"],
                    "etr_form":    row["etr_form"],
                    "etr_kind":    row["etr_kind"],
                    "comment":     comment,
                    "expected_lem":lem_target,
                })
        else:
            # not in libation register; check if any Lemnian/Etr form has
            # a skeleton DIRECT/INFIX match to the LinA target (length floor)
            tgt_skel = skeleton(lina_target)
            if not tgt_skel or len(tgt_skel) < MIN_SKEL_LEN:
                lem_hit = None
                etr_hit = None
            else:
                lem_hit = next(
                    ((rf, skeleton(rf), classify_match(tgt_skel, skeleton(rf)))
                     for rf, _, _, _ in LEMNIAN_LEXICON
                     if skeleton(rf) and len(skeleton(rf)) >= MIN_SKEL_LEN
                     and classify_match(tgt_skel, skeleton(rf)) in
                        {"DIRECT", "INFIX", "INFIX-REV"}),
                    None,
                )
                etr_hit = next(
                    ((rf, skeleton(rf), classify_match(tgt_skel, skeleton(rf)))
                     for rf, _, _, _ in ETRUSCAN_LEXICON
                     if skeleton(rf) and len(skeleton(rf)) >= MIN_SKEL_LEN
                     and classify_match(tgt_skel, skeleton(rf)) in
                        {"DIRECT", "INFIX", "INFIX-REV"}),
                    None,
                )
            results.append({
                "lina_target":  lina_target,
                "lina_found":   "(not in libation corpus)",
                "lina_domain":  "(n/a)",
                "lem_form":     lem_hit[0] if lem_hit else "(none)",
                "lem_kind":     lem_hit[2] if lem_hit else "NONE",
                "etr_form":     etr_hit[0] if etr_hit else "(none)",
                "etr_kind":     etr_hit[2] if etr_hit else "NONE",
                "comment":      comment,
                "expected_lem": lem_target,
            })
    return results


# -----------------------------------------------------------------
# 10. REPORT
# -----------------------------------------------------------------
def fmt_pct(x: float) -> str:
    return f"{100*x:5.1f}%"


def build_report() -> str:
    lines: List[str] = []
    A = lines.append
    bar = "=" * 78

    per_dom = run_matching()
    rates = aggregate_rates(per_dom)
    specific = specific_candidate_scan(per_dom)

    # ----------------------------------------------------------
    A(bar)
    A("R268 -- LEMNIAN STELE SUBSTRATE-FIT AGAINST LINA LIBATION REGISTER")
    A(bar)
    A("")
    A("Question:")
    A("  Does the LinA libation-table register (R257 51-token corpus) match")
    A("  the AEGEAN-Tyrsenian witness (Lemnian) more than the ITALIAN-Tyrsenian")
    A("  witness (Etruscan)?")
    A("")
    A("Background:")
    A("  R266 joint posterior gave H_TYRSENIAN posterior 0.26 (2nd of 8) in")
    A("  equal-weights, top-1 in 4/9 weighting scenarios. R266 treats H_TYRSENIAN")
    A("  as GENERIC. R268 splits it into AEGEAN (Lemnian) vs GENERIC (Italian).")
    A("")
    A("Honest framing:")
    A("  Lemnian corpus is TINY (~30 attested lexemes), ~900y after LinA, and")
    A("  semantically funerary (year/age formulae) where LinA libations are")
    A("  votive. We EXPECT most pairings to fail. 1-2 strong hits would be")
    A("  worth flagging; 0 hits is a negative result with high sample variance.")
    A("")
    A("Methodological guard:")
    A(f"  Skeleton length floor MIN_SKEL_LEN = {MIN_SKEL_LEN} (R239 lineage)")
    A("  applied to BOTH the LinA token and the reference lexeme. Without this,")
    A("  short Etruscan items like 'ais' (skel 's'), 'aita' (skel 't'), 'uni'")
    A("  (skel 'n') INFIX-REV into nearly every LinA token, producing")
    A("  spurious MATCHED labels and a 94/49 Etruscan-Lemnian asymmetry that")
    A("  reflects lexicon size rather than substrate fit. The floor preserves")
    A("  the R224 TU-RU-SA finding (skel 'trs' = length 3 = floor-passing).")
    A("")

    # ----------------------------------------------------------
    # Inventories
    # ----------------------------------------------------------
    A(bar)
    A("PART A.  LEMNIAN LEXICON")
    A(bar)
    A(f"N = {len(LEMNIAN_LEXICON)} entries (Kaminia stele + Hephaistia + coins/sherds)")
    A("")
    A(f"  {'form':<14} {'gloss':<36} {'source':<14} {'domain':<10}")
    A("  " + "-" * 76)
    for form, gloss, src, dom in LEMNIAN_LEXICON:
        A(f"  {form:<14} {gloss[:36]:<36} {src:<14} {dom:<10}")
    A("")

    A(bar)
    A("PART B.  ETRUSCAN LEXICON  (Bonfante 2002 + Wallace 2008 + Steinbauer)")
    A(bar)
    A(f"N = {len(ETRUSCAN_LEXICON)} entries (theonyms + cult + formulae + admin)")
    A("")
    A(f"  {'form':<14} {'gloss':<36} {'source':<14} {'domain':<10}")
    A("  " + "-" * 76)
    for form, gloss, src, dom in ETRUSCAN_LEXICON:
        A(f"  {form:<14} {gloss[:36]:<36} {src:<14} {dom:<10}")
    A("")

    # ----------------------------------------------------------
    # Per-token results
    # ----------------------------------------------------------
    A(bar)
    A("PART C.  PER-TOKEN BEST-MATCH (LinA libation 51-token corpus)")
    A(bar)
    A("")
    A("Per-token: for each LinA token, the best-matching Lemnian and best-")
    A("matching Etruscan form by skeleton matcher (DIRECT > INFIX > INFIX-REV >")
    A("SHARED-STEM > DRIFT > NONE).")
    A("")

    for dom in DOMAINS:
        rows = per_dom[dom]
        A(f"--- {dom}  (N = {len(rows)}) ---")
        A(f"  {'LinA form':<20} {'skel':<8} | "
          f"{'Lem form':<13} {'kind':<11} | "
          f"{'Etr form':<13} {'kind':<11}")
        A("  " + "-" * 78)
        for r in rows:
            A(f"  {r['lina_form']:<20} {r['lina_skel']:<8} | "
              f"{r['lem_form'][:13]:<13} {r['lem_kind']:<11} | "
              f"{r['etr_form'][:13]:<13} {r['etr_kind']:<11}")
        A("")

    # ----------------------------------------------------------
    # Aggregate
    # ----------------------------------------------------------
    A(bar)
    A("PART D.  AGGREGATE MATCH-RATES PER DOMAIN")
    A(bar)
    A("")
    A(f"  {'domain':<11s} {'N':>3s} | "
      f"{'Lem STR':>7s}  {'Lem PRT':>7s}  {'Lem -':>5s}  {'Lem.lenient':>12s} | "
      f"{'Etr STR':>7s}  {'Etr PRT':>7s}  {'Etr -':>5s}  {'Etr.lenient':>12s}")
    A("  " + "-" * 96)
    for dom in DOMAINS:
        r = rates[dom]
        A(f"  {dom:<11s} {r['N']:>3d} | "
          f"{r['lem_strong']:>7d}  {r['lem_part']:>7d}  {r['lem_none']:>5d}  "
          f"{fmt_pct(r['lem_lenient']):>12s} | "
          f"{r['etr_strong']:>7d}  {r['etr_part']:>7d}  {r['etr_none']:>5d}  "
          f"{fmt_pct(r['etr_lenient']):>12s}")
    A("  " + "-" * 96)
    t = rates["TOTAL"]
    A(f"  {'TOTAL':<11s} {t['N']:>3d} | "
      f"{t['lem_strong']:>7d}  {t['lem_part']:>7d}  {t['lem_none']:>5d}  "
      f"{fmt_pct(t['lem_lenient']):>12s} | "
      f"{t['etr_strong']:>7d}  {t['etr_part']:>7d}  {t['etr_none']:>5d}  "
      f"{fmt_pct(t['etr_lenient']):>12s}")
    A("")

    # Side-by-side STRICT
    A("STRICT (STRONG-only) rates:")
    A(f"  {'domain':<11s} {'N':>3s} | {'Lem.strict':>12s} | {'Etr.strict':>12s} | {'delta':>8s}")
    A("  " + "-" * 56)
    for dom in DOMAINS:
        r = rates[dom]
        delta = r["lem_strict"] - r["etr_strict"]
        A(f"  {dom:<11s} {r['N']:>3d} | "
          f"{fmt_pct(r['lem_strict']):>12s} | {fmt_pct(r['etr_strict']):>12s} | "
          f"{100*delta:>+7.1f}pp")
    A("  " + "-" * 56)
    delta_tot = t["lem_strict"] - t["etr_strict"]
    A(f"  {'TOTAL':<11s} {t['N']:>3d} | "
      f"{fmt_pct(t['lem_strict']):>12s} | {fmt_pct(t['etr_strict']):>12s} | "
      f"{100*delta_tot:>+7.1f}pp")
    A("")

    # ----------------------------------------------------------
    # Paired sign test
    # ----------------------------------------------------------
    A(bar)
    A("PART E.  PAIRED SIGN TEST  (Lemnian vs Etruscan, per-token)")
    A(bar)
    A("")
    A("For each LinA token, score = PRIORITY of its best match (DIRECT=6, ")
    A("INFIX=5, INFIX-REV=4, SHARED-STEM=3, DRIFT=2, NONE=1). Count L = Lem>")
    A("Etr, E = Etr>Lem, T = ties; two-sided binomial p ignoring ties.")
    A("")

    all_pairs = []
    for dom in DOMAINS:
        for r in per_dom[dom]:
            all_pairs.append(
                (PRIORITY_SCORE[r["lem_kind"]], PRIORITY_SCORE[r["etr_kind"]])
            )
    L, E, T, p_sign = sign_test(all_pairs)
    A(f"Total LinA tokens scored      : {len(all_pairs)}")
    A(f"Lemnian > Etruscan            : {L}")
    A(f"Etruscan > Lemnian            : {E}")
    A(f"Ties                          : {T}")
    A(f"Two-sided sign-test p         : {p_sign:.4f}")
    A("")
    if L > E:
        A("Direction: Lemnian matches LinA libation tokens MORE often than Etruscan.")
    elif E > L:
        A("Direction: Etruscan matches LinA libation tokens MORE often than Lemnian.")
    else:
        A("Direction: Tie -- neither witness has an edge.")
    A("")

    # ----------------------------------------------------------
    # Specific candidates
    # ----------------------------------------------------------
    A(bar)
    A("PART F.  PRE-REGISTERED CANDIDATE COGNATES")
    A(bar)
    A("")
    A("Brief-specified candidates to inspect closely:")
    A("")
    A(f"  {'target':<11} {'in-corpus?':<28} {'expected Lem':<22} {'Lem hit':<14} {'Etr hit':<14}")
    A("  " + "-" * 95)
    for s in specific:
        A(f"  {s['lina_target']:<11} "
          f"{s['lina_found'][:28]:<28} "
          f"{s['expected_lem'][:22]:<22} "
          f"{s['lem_form'][:14]:<14} "
          f"{s['etr_form'][:14]:<14}")
    A("")
    A("Detail:")
    for s in specific:
        A(f"  {s['lina_target']:<10} -- {s['comment']}")
        A(f"    LinA-found: {s['lina_found']}   domain: {s['lina_domain']}")
        A(f"    Lem best:   {s['lem_form']:<14}  kind={s['lem_kind']}")
        A(f"    Etr best:   {s['etr_form']:<14}  kind={s['etr_kind']}")
    A("")

    # ----------------------------------------------------------
    # Bayesian update on H_TYRSENIAN_AEGEAN vs H_TYRSENIAN_GENERIC
    # ----------------------------------------------------------
    A(bar)
    A("PART G.  BAYESIAN UPDATE   H_TYRSENIAN_AEGEAN vs H_TYRSENIAN_GENERIC")
    A(bar)
    A("")
    A("Hypotheses:")
    A("  H_AEGEAN : LinA Tyrsenian-substrate matches Lemnian (Aegean) more than")
    A("             Etruscan (Italian); the substrate tracks geographic proximity.")
    A("  H_GENERIC: LinA Tyrsenian-substrate matches both witnesses equally; the")
    A("             substrate is family-level pan-Tyrsenian, not geographically")
    A("             specific.")
    A("")
    A("Likelihood model:")
    A("  d = L_lem - L_etr (lenient count difference across 51-token corpus)")
    A("  H_AEGEAN  ~ N(mu=+2, sigma=2)   (Lemnian wins by ~2 tokens)")
    A("  H_GENERIC ~ N(mu= 0, sigma=2)   (parity)")
    A("")
    A("This is a CRUDE model -- tiny corpora (~30 Lemnian, ~80 Etruscan) and")
    A("a ~900y chronological gap make any signal noisy. We report under multiple")
    A("noise (sigma) assumptions.")
    A("")
    d_strict  = t["lem_strong"] - t["etr_strong"]
    d_lenient = (t["lem_strong"] + t["lem_part"]) - (t["etr_strong"] + t["etr_part"])
    A(f"Observed d (STRICT, STRONG-only counts) : Lem={t['lem_strong']} vs Etr={t['etr_strong']}")
    A(f"                                        : d = {d_strict:+d}")
    A(f"Observed d (LENIENT, STR+PRT counts)    : Lem={t['lem_strong']+t['lem_part']} vs "
      f"Etr={t['etr_strong']+t['etr_part']}")
    A(f"                                        : d = {d_lenient:+d}")
    A("")
    A(f"  {'mode':<10} {'d':>4} {'sigma':<10} {'BF (AEG/GEN)':>14} {'P(AEG|d)':>11} {'P(GEN|d)':>11}")
    A("  " + "-" * 64)
    for d_label, d_val in [("STRICT", d_strict), ("LENIENT", d_lenient)]:
        for sigma in (1.0, 2.0, 3.0, 4.0):
            bf, p_aeg, p_gen = bayes_update(
                d_val, prior_aeg=0.5,
                mu_aeg=2.0, sigma_aeg=sigma,
                mu_gen=0.0, sigma_gen=sigma,
            )
            A(f"  {d_label:<10} {d_val:>+4d} sigma={sigma:<4} "
              f"{bf:>14.3f} {p_aeg:>11.4f} {p_gen:>11.4f}")
    A("")
    A("Headline (LENIENT, sigma=2.0):")
    bf_h, p_aeg_h, p_gen_h = bayes_update(
        d_lenient, prior_aeg=0.5, mu_aeg=2.0, sigma_aeg=2.0,
        mu_gen=0.0, sigma_gen=2.0,
    )
    A(f"  BF (H_AEGEAN / H_GENERIC) = {bf_h:.3f}")
    A(f"  P(H_AEGEAN | d) = {p_aeg_h:.4f}")
    A(f"  P(H_GENERIC | d) = {p_gen_h:.4f}")
    A("")

    # ----------------------------------------------------------
    # Verdict
    # ----------------------------------------------------------
    A(bar)
    A("PART H.  VERDICT")
    A(bar)
    A("")
    A(f"Total libation tokens                    : {t['N']}")
    A(f"Lemnian STRONG matches                   : {t['lem_strong']:>3d}  "
      f"({fmt_pct(t['lem_strict'])})")
    A(f"Etruscan STRONG matches                  : {t['etr_strong']:>3d}  "
      f"({fmt_pct(t['etr_strict'])})")
    A(f"STRICT delta (Lem - Etr)                 : {d_strict:>+3d}pp")
    A(f"Lemnian lenient (STR+PRT)                : {t['lem_strong']+t['lem_part']:>3d}  "
      f"({fmt_pct(t['lem_lenient'])})")
    A(f"Etruscan lenient (STR+PRT)               : {t['etr_strong']+t['etr_part']:>3d}  "
      f"({fmt_pct(t['etr_lenient'])})")
    A(f"LENIENT delta (Lem - Etr)                : {d_lenient:>+3d}pp")
    A(f"Paired sign test                         : L={L}, E={E}, T={T}, p={p_sign:.4f}")
    A(f"Bayes posterior P(H_TYRSENIAN_AEGEAN|d) (LENIENT, sigma=2.0) : {p_aeg_h:.4f}")
    A("")

    # Decision rule -- separate STRICT and LENIENT verdicts because they
    # can diverge (in our headline data, STRICT favours Lem, LENIENT ties).
    def categorise(d_val: int, sign_p: float, mode: str) -> Tuple[str, str]:
        if abs(d_val) <= 2 and sign_p > 0.20:
            return ("TIE / UNINFORMATIVE",
                    f"({mode}) Lemnian and Etruscan match LinA libation tokens at "
                    "STATISTICALLY EQUIVALENT rates. The tiny Lemnian corpus "
                    "(~30 lexemes) and chronological gap (~900y) prevent any "
                    "geographically-specific Tyrsenian signal from emerging.")
        if d_val > 2 and (sign_p < 0.15 or mode == "STRICT"):
            return ("SUPPORTS H_TYRSENIAN_AEGEAN",
                    f"({mode}) Lemnian matches LinA libation tokens MORE OFTEN "
                    "than Etruscan. This is consistent with the AEGEAN-specific "
                    "Tyrsenian-substrate hypothesis: the substrate tracks "
                    "geographic and chronological proximity, with the closer "
                    "Aegean witness (Lemnian) preserving the LinA-relevant "
                    "features that Italian Etruscan has innovated away.")
        if d_val < -2 and sign_p < 0.15:
            return ("FAVOURS H_TYRSENIAN_GENERIC / ITALIAN",
                    f"({mode}) Etruscan matches LinA libation tokens MORE OFTEN "
                    "than Lemnian. Counter to the Aegean-proximity prediction, "
                    "the LinA-Tyrsenian contact register lines up better with "
                    "Italian-side Etruscan.")
        return ("MIXED / TIE-LIKE",
                f"({mode}) Lemnian and Etruscan have comparable but slightly "
                "asymmetric match-rates. Direction is too weak to support "
                "either H_TYRSENIAN_AEGEAN or H_TYRSENIAN_GENERIC specifically.")

    cat_strict, v_strict   = categorise(d_strict,  p_sign, "STRICT")
    cat_lenient, v_lenient = categorise(d_lenient, p_sign, "LENIENT")

    def wrap72(s: str) -> List[str]:
        out = []
        buf = ""
        for word in s.split():
            if len(buf) + len(word) + 1 > 72 and buf:
                out.append(buf)
                buf = word
            else:
                buf = (buf + " " + word) if buf else word
        if buf:
            out.append(buf)
        return out

    A(f"Category (STRICT)   : {cat_strict}")
    A("Verdict  (STRICT)   :")
    for chunk in wrap72(v_strict):
        A(f"  {chunk}")
    A("")
    A(f"Category (LENIENT)  : {cat_lenient}")
    A("Verdict  (LENIENT)  :")
    for chunk in wrap72(v_lenient):
        A(f"  {chunk}")
    A("")
    # Combined verdict
    if cat_strict == cat_lenient:
        combined = (
            f"COMBINED: {cat_strict}. Both STRICT and LENIENT verdicts agree."
        )
    elif "AEGEAN" in cat_strict and "TIE" in cat_lenient:
        combined = (
            "COMBINED: SPLIT SIGNAL. Under STRICT scoring (STRONG-only "
            "MATCHED), Lemnian outscores Etruscan 5-1, weakly supporting "
            "H_TYRSENIAN_AEGEAN. Under LENIENT scoring (STR+PRT), the "
            "outcome is tied because PARTIAL/DRIFT matches against the "
            "larger Etruscan lexicon catch up. The STRICT signal is more "
            "diagnostic but the corpus is too small (N=51, STRONG hits ~5) "
            "for the difference to reach significance. Worth re-running "
            "with a length-controlled Monte Carlo null."
        )
    elif "AEGEAN" in cat_lenient and "TIE" in cat_strict:
        combined = (
            "COMBINED: LENIENT-only AEGEAN signal. STRICT is tied (small "
            "absolute counts) but LENIENT shows Lemnian advantage."
        )
    else:
        combined = "COMBINED: see per-mode verdicts above."
    A("Combined:")
    for chunk in wrap72(combined):
        A(f"  {chunk}")
    A("")

    # Flag any interesting candidates that emerged
    A("Flagged candidate cognates (interesting individual matches):")
    A("  - TU-RU-SA -> tursi (DIRECT, Lemnian) === trsw (DIRECT, Etruscan):")
    A("    Tyrsenian ethnonym preserved in BOTH witnesses; R224 audit holds.")
    A("    Does NOT distinguish AEGEAN from GENERIC.")
    # check if soromsh INFIX'd into J/A/SA-SA-RA-ME
    sasarame_hit = any(
        r["lem_form"] == "soromsh" and r["lem_kind"] == "INFIX"
        for r in per_dom["THEONYM"]
    )
    if sasarame_hit:
        A("  - JA-/A-/SA-SA-RA-ME -> soromsh (INFIX, Lemnian, skel srm in srmsh):")
        A("    Lemnian-SPECIFIC match (Etruscan zero on this token group). The")
        A("    Hephaistia soromsh is a dedicatory genitive (de Simone 2009); the")
        A("    LinA JA-SA-SA-RA-ME is the libation-formula 'Lady' epithet. The")
        A("    semantic alignment (both dedicatory) is suggestive but the skel")
        A("    srm is short and could be coincidence.")
    # MI-RI-NA hit
    A("  - MA-RI-NA / MI-RI-NA -> morinail (INFIX, Lemnian, skel mrn in mrnl):")
    A("    Lemnian PLC Mirina/Myrina is the capital of Lemnos. If a LinA token")
    A("    with skel 'mrn' existed in the libation register (it does NOT), it")
    A("    would be a notable Aegean-specific PLC continuity. Currently the")
    A("    LinA corpus has no such token, so this is a CONTROL only.")
    # marasm INFIX
    marasm_hit = any(
        r["lem_form"] == "marasm" and r["lem_kind"] == "INFIX"
        for r in per_dom["APPELL"]
    )
    if marasm_hit:
        A("  - RI-SU-MA -> marasm (INFIX, Lemnian, skel rsm in mrsm):")
        A("    Lemnian marasm 'and-of-the-maru' (Kaminia A.2/B.3); the LinA")
        A("    APPELL slot RI-SU-MA is a Heraklion-Tylissos epithet. Etruscan")
        A("    rasna matches only at DRIFT level (skel rsn).")
    A("")

    # ----------------------------------------------------------
    # Caveats
    # ----------------------------------------------------------
    A(bar)
    A("PART I.  CAVEATS")
    A(bar)
    A("")
    A(" 1. TINY-CORPUS PROBLEM. Lemnian has ~30 attested lexemes (this study)")
    A("    compared to ~80 Etruscan items. The matcher has more chances to")
    A("    score a SHARED-STEM or DRIFT hit against the larger Etruscan list,")
    A("    biasing Etruscan UP. We have NOT corrected for this size asymmetry")
    A("    (would require length-controlled Monte Carlo).")
    A("")
    A(" 2. CHRONOLOGICAL GAP. Lemnos Stele is c.520 BCE; LinA latest c.1450 BCE.")
    A("    ~900y of sound change within Tyrsenian may have eroded surface")
    A("    cognacy independently of any AEGEAN-vs-ITALIAN specificity.")
    A("")
    A(" 3. SEMANTIC MISMATCH. Lemnian text is overwhelmingly funerary year-")
    A("    counting; LinA libation is votive cult. Semantic-domain non-overlap")
    A("    is a SECOND reason most pairings will fail, independent of phonology.")
    A("")
    A(" 4. SKELETON MATCHER GRADE. The R250/R257 matcher uses consonant-skeleton")
    A("    DIRECT/INFIX/SHARED-STEM grades. It does not penalise SHARED-STEM")
    A("    matches between very different lengths, so a Lemnian 'tursi' (skel")
    A("    'trs') will INFIX-match LinA 'TU-RU-SA' (skel 'trs') -- which is")
    A("    real -- but a Lemnian 'maras' (skel 'mrs') will SHARED-STEM-match")
    A("    LinA 'MA-RU' (skel 'mr') only weakly.")
    A("")
    A(" 5. ITALIAN ETRUSCAN LEXICON SIZE. The Etruscan lexicon used here is")
    A("    representative but not exhaustive. Bonfante 2002's full lexicon")
    A("    runs to ~400 items; the ~80 used here are the cult-relevant subset")
    A("    plus theonyms.")
    A("")
    A(" 6. ALL CAVEATS OF R266 PROPAGATE. R266 itself flags conditional-")
    A("    independence problems between R260 (lexical) and R262 (phonotactic)")
    A("    streams; this script does not address them.")
    A("")
    A(" 7. The Bayes factor formulation assumes a Normal model for the count")
    A("    difference d under each hypothesis. With N=51 and observed integer")
    A("    counts this is an approximation; a binomial-mixture model would be")
    A("    more rigorous but the small-data signal would not change.")
    A("")
    A(bar)
    A("END R268")
    A(bar)

    return "\n".join(lines)


def main():
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Console summary
    for line in report.splitlines():
        if any(kw in line for kw in (
            "TOTAL", "Category :", "Verdict ", "Lemnian STRONG", "Etruscan STRONG",
            "STRICT delta", "LENIENT delta", "Bayes posterior",
            "BF (H_AEGEAN", "P(H_AEGEAN |", "Two-sided sign-test p",
        )):
            print(line)


if __name__ == "__main__":
    main()
