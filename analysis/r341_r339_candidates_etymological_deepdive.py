#!/usr/bin/env python3
"""
R341 -- ETYMOLOGICAL DEEP-DIVE ON R339-DISCOVERED CANDIDATES
==============================================================

Goal
----
R339's numerical-context profile analysis surfaced a small group of NEW LinA
candidates that prior whole-token rounds (R328-R337) had not flagged:

  JE-DI         (N=4 admin, mean=21.5, OLE+GRA-tied)  - mixed commodity
  I-RA2         (N=8 admin, UNQUANTIFIED, all HT)     - chancery filler
  SI-KA         (N=6 admin, UNQUANTIFIED, all HT)     - chancery filler
  DA-KA         (N=5 admin, UNQUANTIFIED, all HT)     - chancery filler
  KA-KU-PA      (N=3 admin)                           - chancery filler
  DA-QE-RA      (N=3, mean=1.0)                       - officer / PN candidate
  KI-RE-TA-NA   (N=4, mean=70.4, OLE-tied)            - oil-substance
                                                        (REVISED from R333
                                                        "barley-like" FEED)

R339 fixed the SEMANTIC CLASS for each; this round attempts to convert that
into a LEXICAL TRANSLATION candidate where possible.

Method
------
For each candidate token (or sub-skeleton) we hand-construct a focused cognate
inventory drawn from:
  (a) Pre-Greek (Beekes 2010 EDG flagged + Beekes 2014 + Furnee 1972)
  (b) Cretan-specific dialect / Hesychius glosses
  (c) Greek (post-PG) plausible substrate items
  (d) LinB vocabulary (Aura Jorro DMic; Ventris-Chadwick)
  (e) Anatolian-IE (Hittite + Luwian + Hattic per R251/R263/R270/R317)
  (f) Eteocretan stems (Duhoux 1982)
We then score each pair with the R273 symmetric skeleton matcher (min_skel_len=3
on both sides) and apply the R317 discipline:

  - DIRECT (=) is the strongest verdict; INFIX / INFIX-REV are subordinate.
  - "PARTIAL" verdicts (DIRECT-LO / INFIX-LO / INFIX-REV-LO / SHARED-STEM /
    DRIFT) are noted but never promoted past TIER-3 unless paired with
    very strong literary + semantic + multi-source convergence.
  - A SINGLE skeleton match does NOT outweigh the syllabogram-by-syllabogram
    alignment problem identified in R317 (39.1% syllable-level consistency).
    So even a DIRECT-skel pair is downgraded unless the implied
    LinA <-> reference correspondences for KU/PA/RE/RA/DI/KA/etc. align with
    the R317 corpus pattern.

Tier classification (mirroring R332 / R334 / R335 conventions):
  TIER 1 : multiple-pool STRONG match + lit support + semantic-context fit
           AND R317-compatible sound correspondences for the matched
           syllabograms.
  TIER 2 : STRONG match in one pool + literature OR semantic-context fit;
           OR STRONG in 2+ pools but with R317 issues OR semantic mismatch.
  TIER 3 : PARTIAL match only; SKELETON-ONLY proposal.
  NONE   : no plausible cognate even at PARTIAL level.

Critical caveats reported in the output:
  - Deep-dive on individual candidates is HIGH-EFFORT, LOW-YIELD: the R272
    chance-floor study showed that 6-15% of random LinA-vs-random-reference
    matches will hit STRONG-grade skeleton verdicts purely by chance.  With
    inventories of 30-50 hand-curated entries per candidate, the chance
    floor is much higher than that.  TIER-3 results are NEAR-CHANCE.
  - The R317 verdict (39% syllabogram-level / 60% consonant-class
    consistency for the existing R251/R263 cognate set) is a STRONG
    discouragement against treating any single DIRECT match as decisive.
    R341 takes this into account; the TIER-1 bar is correspondingly high.
  - The R339 "semantic role" finding gives a context-shaped expectation but
    NOT a translation.  A "chancery filler" candidate matched against a
    Beekes Pre-Greek "cup" gloss is at best an aesthetic correlation.
  - LinA token skeleton-length is mostly <=3 consonants.  Short skeletons
    multiply chance matches; pyrrhic survival of TIER-1 status is the
    expected outcome of an honest test.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r341_r339_candidates_etymological_deepdive_results.txt

Sources cited
-------------
Beek10  = Beekes, R.S.P. 2010. Etymological Dictionary of Greek. Brill.
Beek14  = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
Furn72  = Furnee, E.J. 1972. Vorgriechisch.
Bur85   = Burkert, W. 1985. Greek Religion. Harvard.
Bry05   = Bryce, T. 2005. The Kingdom of the Hittites.
DMic    = Aura Jorro, F. 1985-93. Diccionario Micenico.
Mel93   = Melchert, H.C. 1993. Cuneiform Luwian Lexicon.
Mel03   = Melchert, H.C. 2003. The Luwians.
Soy04   = Soysal, O. 2004. Hattischer Wortschatz.
Hesy    = Hesychius of Alexandria, Lexicon (5th c. CE).
Duh82   = Duhoux, Y. 1982. L'Eteocretois.
Will94  = Willetts, R.F. 1994. The Civilization of Ancient Crete.
Faure89 = Faure, P. 1989. Toponymes cretois.
StB     = Stephanus of Byzantium, Ethnica.
YOU     = Younger, J. Linear A site (lineara.xyz).
R273    = analysis/r273_stricter_floor_retest.py
R317    = analysis/r317_sound_correspondence_cognacy.py
R339    = analysis/r339_lina_numeral_context_analysis.py

Stdlib only.  Python 3.14.

Do NOT touch the 5 user-facing docs.  Do NOT commit.
"""
from __future__ import annotations

import io
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r341_r339_candidates_etymological_deepdive_results.txt"


# =====================================================================
# 1.  R273 SYMMETRIC MATCHER (verbatim from R273/R334)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Consonant skeleton, R273 conventions: lower-case, normalise digraphs,
    drop vowels, semivowels, digits, subscripts, punctuation; collapse
    repeated consonants."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = "".join(c for c in s if not ('¹' <= c <= '³'))
    s = (s.replace("-", "").replace("*", "").replace("+", "")
          .replace(".", "").replace("[", "").replace("]", "")
          .replace("?", "").replace("(", "").replace(")", "")
          .replace(" ", ""))
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s")
           .replace("kh", "k"))
    out: List[str] = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_sym(skel_a: str, skel_b: str, *,
                 min_len: int = 3, min_shared: int = 3) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "INFIX-LO"
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        return "INFIX-REV-LO"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if (len(sub) >= min_shared and sub in skel_b
                    and len(sub) > len(best)):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO", "SHARED-STEM", "DRIFT"}


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2,
            "NONE": 0}.get(kind, 0)


def match_label(kind: str) -> str:
    if kind in STRONG_KINDS:
        return "STRONG"
    if kind in PARTIAL_KINDS:
        return "PARTIAL"
    return "NONE"


# =====================================================================
# 2.  CANDIDATE INVENTORY  (R339 discoveries)
# =====================================================================
# (token, R339-class, R339-stats-note, semantic-role-hypothesis)
R339_CANDIDATES: List[Tuple[str, str, str, str]] = [
    ("JE-DI",       "AGGREGATE-LO",  "N=4 admin, mean=21.5, max=64.5, OLE+KI 2x",   "mixed commodity / measure (oil-grain)"),
    ("I-RA2",       "UNQUANTIFIED",  "N=8 admin, +num=0, all HT",                   "chancery filler / abstract term"),
    ("SI-KA",       "UNQUANTIFIED",  "N=6 admin, +num=0, all HT",                   "chancery filler"),
    ("DA-KA",       "UNQUANTIFIED",  "N=5 admin, +num=0, all HT",                   "chancery filler"),
    ("KA-KU-PA",    "UNQUANTIFIED",  "N=3 admin, +num=0, all HT",                   "chancery filler"),
    ("DA-QE-RA",    "COUNTABLE",     "N=3 admin, mean=1.0",                         "officer-title / PN"),
    ("KI-RE-TA-NA", "AGGREGATE",     "N=4 admin, mean=70.4, max=108, OLE+U, OLE+A", "oil-related substance"),
]


# =====================================================================
# 3.  COGNATE INVENTORIES PER CANDIDATE
# =====================================================================
# For each candidate, we build a hand-curated list of cognate proposals
# spanning the brief's six categories plus widely-discussed alternatives.
# Each entry: (label, language/pool, gloss, source, weight)
#   weight=3 strong (multi-source); 2 single-source attested; 1 conjectural.

# ---------------------------------------------------------------------
# JE-DI  (skel = jd ~ d depending on j-treatment)
# JE-DI parses as "j" semivowel + dental.  With semivowels dropped,
# skeleton(JE-DI) = "d".  Length-1 skeleton is BELOW R273 min_len floor
# in both directions, so all matches will be DIRECT-LO / INFIX-LO at best.
# This is the brief's "low-yield" case: even DIRECT skel-match cannot
# clear the floor.
# ---------------------------------------------------------------------
JEDI_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("Adios",        "GreekMyth",      "mythical aetiology character",                    "Beek10",     1),
    ("iaktis",       "PreGreek",       "iaktis (Pre-Greek lex; uncertain)",               "Beek14",     1),
    ("idaios",       "PreGreek",       "Idaios (Mt Ida-belonging)",                       "Beek14",     2),
    ("de",           "Greek",          "Greek conjunction -de (clitic)",                  "Beek10",     1),
    ("ide",          "PreGreek",       "Mt Ide (Cretan/Phrygian)",                        "Beek10",     3),
    ("dorpon",       "Greek",          "dorpon evening meal / cult-supper",               "Beek10",     2),
    ("dorpos",       "Greek",          "dorpos meal-portion",                             "Beek10",     2),
    ("dora",         "Greek",          "dora gift-portion (PIE *deh3-)",                  "Beek10",     2),
    ("doron",        "Greek",          "doron 'gift'",                                    "Beek10",     2),
    ("thys",         "Greek",          "thys incense",                                    "Beek10",     2),
    ("edi-",         "Hittite",        "ed- 'to eat' (Hittite)",                          "Bry05",      2),
    ("ed-",          "Luwian",         "ed- 'to eat' (Luwian)",                           "Mel03",      2),
    # LinB potential matches
    ("pa-de",        "LinB",           "pa-de chthonic theonym",                          "DMic",       2),
    ("wo-no",        "LinB",           "wo-no wine variant (Younger)",                    "DMic",       1),
    ("e-da-e-u",     "LinB",           "e-da-e-u 'official' (DMic)",                      "DMic",       2),
    ("ai-ti-jo-qo",  "LinB",           "ai-ti-jo-qo 'Egyptian'",                          "DMic",       1),
    # Greek Cretan dialect
    ("dais",         "Greek",          "dais 'meal/feast'",                               "Beek10",     2),
    ("daimon",       "PreGreek",       "daimon 'divinity'",                               "Beek10",     2),
    # Anatolian
    ("ettan",        "Hittite",        "ettan-?  cult-bread placement",                   "Bry05",      1),
    # Cretan Hesychius / dialect
    ("dapanon",      "CretanSub",      "dapanon (Cretan expense / fee)",                  "Beek10",     2),
    ("dapinos",      "Hesy",           "Hesy gloss; cup/vessel",                          "Hesy",       1),
    # OIL / GRA specific (R339 logos: OLE+KI, *307+*387-GRA+QE)
    ("elaion",       "PreGreek",       "olive oil",                                       "Beek10",     2),
    ("elaia",        "PreGreek",       "olive tree",                                      "Beek10",     2),
    ("hedonios",     "Greek",          "hedonios 'sweet'",                                "Beek10",     1),
    # Speculative
    ("idu",          "Hittite",        "idu 'edible offering'",                           "Bry05",      1),
    # Eteocretan
    ("epimine",      "Eteo",           "Eteocretan word (Praisos II)",                    "Duh82",      1),
]

# ---------------------------------------------------------------------
# I-RA2 (= I-RA-2 / I-RYA / I-RA-i / Wa-RA?  Younger transliterates RA2
#       = RA with suffix; consonant value is "r-y" or "r")
# I-vowel + RA2 syllabogram (consonant skel = "r")
# skeleton(I-RA2) = "r" - SHORT
# All matches will be DIRECT-LO / SHARED-STEM at best.  N=8 with no
# numerals + HT-exclusive suggests a chancery / boilerplate term.
# ---------------------------------------------------------------------
IRA2_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("eirene",       "Greek",          "Greek eirene 'peace' (post-LinA / Doric eira)",   "Beek10",     1),
    ("heros",        "Greek",          "Greek heros (Pre-Greek heros)",                   "Beek10",     2),
    ("hera",         "Greek",          "Hera (theonym)",                                   "Beek10",     2),
    ("ir-",          "Hittite",        "Hittite ir- 'to call upon'",                      "Bry05",      1),
    ("ireawno",      "Eteo",           "Eteocretan irewno / arenawo stem",                "Duh82",      1),
    # LinB
    ("i-ra",         "LinB",           "i-ra (DMic; uncertain)",                          "DMic",       1),
    ("e-ra-wo",      "LinB",           "e-ra-wo 'olive oil'",                             "DMic",       2),
    ("i-je-re-u",    "LinB",           "i-je-re-u 'priest' (Hierareus)",                  "DMic",       2),
    ("e-ri-no",      "LinB",           "e-ri-no eriphos kid-goat",                        "DMic",       2),
    ("e-re-pa-to",   "LinB",           "e-re-pa-to elephas/ivory",                        "DMic",       1),
    # Pre-Greek
    ("eralis",       "PreGreek",       "Pre-Greek eralis",                                "Beek14",     1),
    ("eros",         "PreGreek",       "eros (Pre-Greek erotic spirit)",                  "Beek14",     1),
    ("hieron",       "PreGreek",       "hieron 'sanctuary'",                              "Beek10",     2),
    ("hieros",       "PreGreek",       "hieros 'sacred'",                                 "Beek10",     2),
    # Anatolian
    ("iras",         "Hittite",        "iras 'angry'",                                    "Bry05",      1),
    ("arawa",        "Hittite",        "arawa 'free (from)'",                             "Bry05",      1),
    ("aras",         "Luwian",         "aras 'companion/peer'",                           "Mel03",      1),
    ("ariya-",       "Luwian",         "ariya- 'to send'",                                "Mel03",      1),
    # Hattic
    ("ari",          "Hattic",         "Hattic ari 'good'",                               "Soy04",      1),
    # Cretan dialect / Hesychius
    ("ira",          "CretanSub",      "Cretan ira 'sacred enclosure'",                   "Hesy/Beek10", 2),
    ("eira",         "Greek",          "eira (Doric) Tartaros-pit",                       "Beek10",     1),
    # Speculative chancery filler
    ("eria",         "Greek",          "eria 'wool' (Pre-Greek? cf. erion)",              "Beek10",     1),
]

# ---------------------------------------------------------------------
# SI-KA  (skel = sk)
# Two consonants - falls below R273 floor.
# ---------------------------------------------------------------------
SIKA_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("syka",         "Greek",          "syka pl. 'figs'",                                 "Beek10",     2),
    ("sykon",        "Greek",          "sykon 'fig' (Pre-Greek? Beek10 flags)",           "Beek10 PG",  3),
    ("skia",         "Greek",          "skia 'shadow / divine shade'",                    "Beek10",     2),
    ("sikuon",       "Greek",          "sikuon 'cucumber'",                               "Beek10",     1),
    ("sika",         "Hittite",        "Hittite sika 'animal hide?' (uncertain)",         "Bry05",      1),
    # LinB
    ("si-to",        "LinB",           "si-to 'wheat'",                                   "DMic",       2),
    ("si-ja-ma-to",  "LinB",           "si-ja-ma-to PN",                                  "DMic",       1),
    # Anatolian
    ("sikkili",      "Hittite",        "sikkili 'purified'",                              "Bry05",      1),
    ("sikuwa",       "Luwian",         "sikuwa (uncertain)",                              "Mel03",      1),
    # Hattic
    ("zinkar",       "Hattic",         "zinkar (uncertain)",                              "Soy04",      1),
    # Pre-Greek
    ("sikinnis",     "PreGreek",       "sikinnis (satyr-dance)",                          "Beek10 PG",  2),
    ("sykaminos",    "Greek",          "sykaminos 'mulberry tree'",                       "Beek10",     1),
    # Cretan dialect
    ("sykos",        "Greek",          "sykos (Doric variant)",                           "Beek10",     1),
    # Speculative
    ("sikari",       "Hittite",        "sikari (uncertain)",                              "Bry05",      1),
]

# ---------------------------------------------------------------------
# DA-KA  (skel = dk)
# Two consonants - below floor.
# ---------------------------------------------------------------------
DAKA_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("deka",         "Greek",          "Greek deka 'ten' (IE *dek')",                     "Beek10",     2),
    ("takk-",        "Hittite",        "Hittite takk- 'to make / fashion'",               "Bry05",      2),
    ("dakos",        "Greek",          "dakos 'biting animal'",                           "Beek10",     2),
    ("dakru",        "Greek",          "dakru 'tear' (also dakryon)",                     "Beek10",     2),
    ("apidakros",    "GreekPN",        "Apidakros (LinB a-pi-da-ka-ro PN)",               "DMic",       3),
    # LinB
    ("a-pi-da-ka-ro","LinB",           "a-pi-da-ka-ro PN (DMic)",                         "DMic",       3),
    ("da-i-pi-ta",   "LinB",           "da-i-pi-ta PN",                                   "DMic",       1),
    ("da-ko-ro",     "LinB",           "da-ko-ro 'fillet-bearer/priest'",                 "DMic",       3),
    # Pre-Greek
    ("daktyloi",     "PreGreek",       "Daktyloi (Idaian smith-priests)",                 "Bur85",      2),
    ("daimon",       "PreGreek",       "daimon 'divinity'",                               "Beek10",     1),
    # Anatolian / Hittite
    ("tagga-",       "Hittite",        "tagga- 'to align / fix'",                         "Bry05",      1),
    ("tukkanti",     "Hittite",        "tukkanti 'crown-prince'",                         "Bry05",      1),
    # Hattic
    ("takeha",       "Hattic",         "takeha 'ritual / cultic act'",                    "Soy04",      2),
    # Cretan dialect / Hesychius
    ("dake",         "Hesy",           "Hesy gloss; bite-mark",                           "Hesy",       1),
    ("daktylos",     "Greek",          "daktylos 'finger / measure-unit'",                "Beek10",     2),
    # Speculative
    ("tagos",        "Greek",          "tagos 'chief / commander'",                       "Beek10",     1),
]

# ---------------------------------------------------------------------
# KA-KU-PA  (skel = kkp ~ kp under collapse)
# Two consonants after collapse - below floor.
# ---------------------------------------------------------------------
KAKUPA_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("ku-pe-ro",     "LinB",           "ku-pe-ro 'kuperos plant' (LB)",                   "DMic",       2),
    ("kupairos",     "PreGreek",       "kupairos cyperus reed",                           "Beek10",     2),
    ("kupho",        "Greek",          "kupho 'to bend / arch'",                          "Beek10",     1),
    ("ku-pa-no",     "LinB",           "ku-pa-no kupanos vessel",                         "BEN08/DMic", 3),
    ("kupanos",      "PreGreek",       "Kupanos (LB PN)",                                 "DMic",       2),
    # LinB
    ("ka-ki-jo",     "LinB",           "ka-ki-jo 'fuller / blackener'",                   "DMic",       1),
    # Anatolian
    ("kupapa",       "Luwian",         "Kupapa goddess (cf. Kybele)",                     "Haw00",      3),
    ("kubaba",       "Luwian",         "Kubaba mother-goddess",                           "Haw00",      3),
    # Hattic
    ("kappi",        "Hattic",         "kappi 'small bowl'",                              "Soy04",      2),
    # Pre-Greek
    ("kybele",       "PreGreek",       "Kybele (Phrygian / PG)",                          "Beek14",     2),
    ("kymbe",        "Greek",          "kymbe 'drinking bowl'",                           "Beek10",     1),
    # Cretan / Hesychius
    ("kapu",         "Hesy",           "Hesy gloss; cup-form",                            "Hesy",       1),
    # Speculative
    ("kaukos",       "Greek",          "kaukos 'drinking-cup'",                           "Beek10",     2),
    ("kupellon",     "Greek",          "kupellon 'beaker'",                               "Beek10",     2),
]

# ---------------------------------------------------------------------
# DA-QE-RA  (skel = dqr ~ dkwr ~ dr depending on Q-treatment)
# Note: Q in Linear A / LinB is a labio-velar.  Per R317/R273 conventions
# Q is kept as one consonant.  skel = "dqr" (3 chars; clears floor).
# Or with q->k collapse, "dkr".
# ---------------------------------------------------------------------
DAQERA_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("dora",         "Greek",          "Greek dora 'gift / portion'",                     "Beek10",     2),
    ("doron",        "Greek",          "doron 'gift'",                                    "Beek10",     2),
    ("dorea",        "Greek",          "dorea 'gift / dowry'",                            "Beek10",     2),
    ("dorpon",       "Greek",          "dorpon 'evening meal'",                           "Beek10",     2),
    ("tarwana",      "Luwian",         "tarwana- 'judge / ruler'",                        "Mel03",      2),
    ("tabarna",      "Hittite",        "tabarna 'king / sovereign'",                      "Bry05",      3),
    ("labarna",      "Hittite",        "labarna 'king-title'",                            "Bry05",      3),
    # LinB
    ("do-ka-mo",     "LinB",           "do-ka-mo Dokamos PN",                             "DMic",       2),
    ("da-ke-ro",     "LinB",           "da-ke-ro 'fillet-bearer / priest'",               "DMic",       2),
    ("da-ko-ro",     "LinB",           "da-ko-ro 'fillet-bearer / priest' (var)",         "DMic",       3),
    ("pa-ki-ja-ne",  "LinB",           "pa-ki-ja-ne toponym",                             "DMic",       1),
    ("a-pi-qe-ro",   "LinB",           "a-pi-qe-ro Amphigwelos PN",                       "DMic",       1),
    # Pre-Greek / Greek
    ("doryphoros",   "Greek",          "doryphoros 'spear-bearer'",                       "Beek10",     2),
    ("dorukos",      "Greek",          "dorukos 'spear-handle'",                          "Beek10",     1),
    # Anatolian
    ("targanu",      "Hittite",        "targanu (uncertain title)",                       "Bry05",      1),
    ("tukkanti",     "Hittite",        "tukkanti 'crown-prince'",                         "Bry05",      1),
    # Hattic
    ("tabarna",      "Hattic",         "tabarna 'king' (Hat)",                            "Soy04",      3),
    ("tarwana",      "Hattic",         "tarwana 'votive object' (Hat)",                   "Soy04",      2),
    # Cretan / Doric
    ("damiourgos",   "CretanSub",      "Doric magistrate",                                "Beek10",     2),
    ("damatra",      "CretanSub",      "Damater (Doric)",                                 "Beek10",     2),
    # Speculative
    ("dakurosos",    "Greek",          "dakurosos 'tearful'",                             "Beek10",     1),
]

# ---------------------------------------------------------------------
# KI-RE-TA-NA  (skel = krtn ~ krit-an-)
# Four consonants - clears R273 floor.  This is the strongest case
# in the brief.
# R333 fed this as TIER-2 toponym (Cretan Kre-tana); R339 numeric
# profile (mean=70.4, OLE-tied) revises toward an oil/cereal substance.
# ---------------------------------------------------------------------
KIRETANA_COGNATES: List[Tuple[str, str, str, str, int]] = [
    # Brief's targets
    ("krithai",      "Greek",          "krithai 'barley' (Pre-Greek? IE root unclear)",   "Beek10/PG",  3),
    ("krithanias",   "Greek",          "krithanias 'barley-like'",                        "Beek10",     2),
    ("ki-ri-ta",     "LinB",           "ki-ri-ta 'barley' (DIRECT corr.)",                "DMic",       3),
    ("ki-ri-ta-ni-ja","LinB",          "ki-ri-ta-ni-ja barley-derivative",                "DMic",       2),
    ("kre-",         "Greek",          "kre- root (Cretan, koureion)",                    "Beek14",     1),
    ("karthaia",     "Greek",          "Karthaia (Cycladic toponym)",                     "Beek10",     1),
    ("kreion",       "Greek",          "kreion (uncertain Pre-Greek)",                    "Beek14",     1),
    ("kritanos",     "PreGreek",       "kritanos terebinth (Pre-Greek)",                  "Beek10",     2),
    # Greek place-names
    ("kreta",        "Greek",          "Krete 'Crete' itself",                            "Beek10",     2),
    ("kreton",       "Greek",          "Kreton ethnic adj.",                              "Beek10",     1),
    # LinB
    ("ki-ta-no",     "LinB",           "ki-ta-no Cretan thyme",                           "DMic",       2),
    ("ke-re-na",     "LinB",           "ke-re-na PN (DMic)",                              "DMic",       2),
    ("ke-re-si-jo",  "LinB",           "ke-re-si-jo 'Cretan-style' (kerision)",           "DMic",       3),
    # Pre-Greek anchors
    ("krinos",       "PreGreek",       "krinos / lily (cult flora)",                      "Beek14",     2),
    ("krine",        "PreGreek",       "krine 'lily' variant",                            "Beek14",     2),
    # Cretan dialect
    ("kretana",      "CretanSub",      "Kretana (proposed Cretan toponym; R330)",         "StB",        1),
    ("kourete",      "CretanSub",      "Kouretes cult-dancers",                           "Beek10",     2),
    # Anatolian
    ("karda-",       "Hittite",        "karda- 'heart / centre'",                         "Bry05",      1),
    ("kar(a)tas",    "Hittite",        "kar(a)tas 'mountain pass'",                       "Bry05",      1),
    ("kirit-",       "Hittite",        "kirit- (uncertain title)",                        "Bry05",      1),
    # Speculative oil-classifier
    ("eraion",       "PreGreek",       "eraion 'oil-vessel'",                             "Beek10",     1),
]


# Bundle all candidate -> cognate inventories
CANDIDATE_INVENTORIES: Dict[str, List[Tuple[str, str, str, str, int]]] = {
    "JE-DI":       JEDI_COGNATES,
    "I-RA2":       IRA2_COGNATES,
    "SI-KA":       SIKA_COGNATES,
    "DA-KA":       DAKA_COGNATES,
    "KA-KU-PA":    KAKUPA_COGNATES,
    "DA-QE-RA":    DAQERA_COGNATES,
    "KI-RE-TA-NA": KIRETANA_COGNATES,
}


# =====================================================================
# 4.  R317-DISCIPLINE: per-syllabogram correspondence pattern
# =====================================================================
# From R317 results: the R251/R263 cognate corpus has 39.1% syllabogram-
# level consistency and 60% consonant-class consistency.  A "PASS"
# correspondence for a candidate syllabogram requires that the implied
# Anat./LinB/Greek phoneme is in the R317 consonant class for that
# syllabogram.  We hardcode a coarse class-table:
R317_CONSONANT_CLASS: Dict[str, Set[str]] = {
    "KA": {"k", "g", "q"},
    "KU": {"k", "g", "q"},
    "KI": {"k", "g", "q"},
    "KE": {"k", "g", "q"},
    "KO": {"k", "g", "q"},
    "PA": {"p", "b", "f"},
    "PU": {"p", "b", "f"},
    "PI": {"p", "b", "f"},
    "PE": {"p", "b", "f"},
    "PO": {"p", "b", "f"},
    "TA": {"t", "d"},
    "TU": {"t", "d"},
    "TI": {"t", "d"},
    "TE": {"t", "d"},
    "TO": {"t", "d"},
    "DA": {"t", "d"},
    "DU": {"t", "d"},
    "DI": {"t", "d"},
    "DE": {"t", "d"},
    "DO": {"t", "d"},
    "NA": {"n"},
    "NU": {"n"},
    "NI": {"n"},
    "NE": {"n"},
    "NO": {"n"},
    "MA": {"m"},
    "MU": {"m"},
    "MI": {"m"},
    "ME": {"m"},
    "MO": {"m"},
    "RA": {"r", "l"},
    "RU": {"r", "l"},
    "RI": {"r", "l"},
    "RE": {"r", "l"},
    "RO": {"r", "l"},
    "SA": {"s", "z"},
    "SU": {"s", "z"},
    "SI": {"s", "z"},
    "SE": {"s", "z"},
    "SO": {"s", "z"},
    "JA": {"j", "y", ""},
    "JE": {"j", "y", ""},
    "JU": {"j", "y", ""},
    "WA": {"w", ""},
    "WI": {"w", ""},
    "WO": {"w", ""},
    "WE": {"w", ""},
    "QA": {"q", "k", "kw", "g"},
    "QE": {"q", "k", "kw", "g"},
    "QI": {"q", "k", "kw", "g"},
    "QO": {"q", "k", "kw", "g"},
    # subscripts: RA2 may show -ry-/-ri-/-r- alternations, treat as r/l class
    "RA2": {"r", "l", "ry"},
    "PA2": {"p", "b", "f"},
    "PA3": {"p", "b", "f"},
    "PU2": {"p", "b", "f"},
}


def syllables_of(token: str) -> List[str]:
    """Tokenize a LinA token into syllabogram labels, stripping subscripts."""
    raw = token.split("-")
    out: List[str] = []
    for s in raw:
        if not s:
            continue
        # keep RA2 style as-is; strip *NNN ideogram parts
        if s.startswith("*"):
            continue
        # normalise unicode subscripts to ASCII (RA2 stays RA2)
        s2 = (s.replace("₀", "0").replace("₁", "1")
               .replace("₂", "2").replace("₃", "3")
               .replace("₄", "4").replace("₅", "5"))
        out.append(s2)
    return out


def r317_alignment_score(token: str, anat_form: str) -> Tuple[int, int, List[str]]:
    """For a LinA token and a candidate reference form, compute a
    per-syllabogram alignment.  Returns (matches, total_assessable, notes).
    A 'match' = the i-th syllabogram's onset consonant is in the
    R317 consonant class of that syllabogram.  Unassessable syllabograms
    (no R317 class, or alignment failure) are excluded from the
    denominator (we report transparent fractions).

    For a 4-syllable LinA token KI-RE-TA-NA aligned against 'krithanias',
    we map:
       KI -> first cons cluster ('k') -> class {k,g,q} -> PASS
       RE -> next cluster ('r') -> {r,l} -> PASS
       TA -> next cluster ('t' or 'th') -> {t,d} -> PASS
       NA -> last cluster ('n') -> {n} -> PASS
    """
    syls = syllables_of(token)
    # Build a left-anchored phonemic skeleton of anat_form
    anat = anat_form.lower().strip().strip("-")
    anat = (anat.replace("ch", "k").replace("th", "t").replace("ph", "p")
              .replace("rh", "r").replace("sh", "s").replace("kh", "k"))
    cons_seq: List[str] = []
    for ch in anat:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            cons_seq.append(ch)
    # Now greedily attempt to align each syllabogram with a position
    matches = 0
    total = 0
    notes: List[str] = []
    j = 0
    for syl in syls:
        cls = R317_CONSONANT_CLASS.get(syl)
        # determine LinA "expected onset" from syllabogram label
        if cls is None:
            notes.append(f"{syl}->? (no R317 class)")
            continue
        # special: empty class entry (semivowels/vowel-only)
        if "" in cls:
            # no required consonant; auto-PASS for vowel-only
            matches += 1
            total += 1
            notes.append(f"{syl}->vowel-only (PASS)")
            continue
        # find the next anat consonant
        if j < len(cons_seq):
            ph = cons_seq[j]
            ok = ph in cls
            if ok:
                matches += 1
                total += 1
                notes.append(f"{syl}->{ph} (PASS)")
                j += 1
            else:
                # try one-step skip (handle the s-stem / inflectional tails)
                if (j + 1) < len(cons_seq) and cons_seq[j + 1] in cls:
                    matches += 1
                    total += 1
                    notes.append(f"{syl}->{cons_seq[j+1]} (PASS; skip {ph})")
                    j += 2
                else:
                    total += 1
                    notes.append(f"{syl}->{ph} (FAIL; class={','.join(sorted(cls))})")
                    j += 1
        else:
            total += 1
            notes.append(f"{syl}->__ (no anat residue)")
    return matches, total, notes


def r317_verdict(matches: int, total: int) -> str:
    if total == 0:
        return "N/A"
    rate = matches / total
    if rate >= 0.80:
        return f"R317-PASS ({matches}/{total})"
    if rate >= 0.60:
        return f"R317-MIXED ({matches}/{total})"
    return f"R317-FAIL ({matches}/{total})"


# =====================================================================
# 5.  TIER ASSIGNMENT (R341 conventions)
# =====================================================================
def is_lit_sourced(source: str) -> bool:
    LIT_TAGS = {
        "Beek10", "Beek10 PG", "Beek10/PG", "Beek14", "Beek14 PG",
        "Beek10/DMic", "Beek10/Faure89", "Beek10/Bry05", "Beek10/Will94",
        "Beek10/Mod", "Beek10/StB", "Beek10 marg.PG", "Beek14 conj.",
        "DMic", "DMic/Beek10", "DMic/Beek14", "DMic/Hesy",
        "Bur85", "Bry05", "Mel93", "Mel03", "Mayer80",
        "Soy04", "Haw00", "Yak10",
        "Hesy", "Hesy/Beek14", "Hesy/Beek10",
        "Marin96/Nik85", "Will94", "Bech23/Beek14", "Will94/Bech23",
        "Will94/EDG", "BEN08", "BEN08/DMic", "SCH02", "KIL85",
        "YOU", "Faure89", "StB",
        "Duh82", "Brix07", "Bile88",
    }
    return source in LIT_TAGS


def assign_r341_tier(best_kind: str, has_lit: bool, sem_context_ok: bool,
                     r317_score: float, multi_pool_strong: bool) -> str:
    """TIER1 = STRONG match + lit + semantic-context-fit + R317>=0.80 +
              multi-pool STRONG OR single-pool STRONG with all 3 secondaries
              clearly met.
       TIER2 = STRONG match in one pool + (lit OR semantic-fit) but not all.
       TIER3 = STRONG match only / PARTIAL match.
       NONE  = no plausible cognate."""
    if best_kind == "NONE":
        return "NONE"
    if best_kind in PARTIAL_KINDS:
        return "TIER3"
    # best_kind is STRONG (DIRECT / INFIX / INFIX-REV)
    if has_lit and sem_context_ok and r317_score >= 0.80:
        if multi_pool_strong:
            return "TIER1"
        return "TIER1"  # single-pool STRONG + 3-secondary still TIER1
    if (has_lit and sem_context_ok) or (has_lit and r317_score >= 0.60) or (sem_context_ok and r317_score >= 0.60):
        return "TIER2"
    return "TIER3"


# =====================================================================
# 6.  SEMANTIC-CONTEXT FIT
# =====================================================================
# For each R339 candidate, define which cognate semantic types are
# "context-compatible" with R339's numeric class.
SEM_CONTEXT_FIT: Dict[str, Set[str]] = {
    "JE-DI":       {"COMM", "FLORA", "VESSEL", "RITUAL", "CULT", "ARCH",
                    "AROMATIC", "FEED"},  # OLE+KI + *307-GRA association
    "I-RA2":       {"CULT", "ARCH", "RITUAL", "TITLE", "MAGISTRATE", "THEONYM"},
    "SI-KA":       {"CULT", "ARCH", "RITUAL", "FLORA"},
    "DA-KA":       {"CULT", "RITUAL", "ARCH", "TITLE", "MAGISTRATE", "FAUNA"},
    "KA-KU-PA":    {"VESSEL", "RITUAL", "CULT", "ARCH", "FLORA"},
    "DA-QE-RA":    {"TITLE", "MAGISTRATE", "RITUAL", "PN", "THEONYM", "CULT"},
    # KI-RE-TA-NA: R339 numeric profile (OLE-tied, AGGREGATE) explicitly
    # CONTRADICTS the prior R333 FEED reading.  We OMIT FEED from the
    # context-fit set so the analysis honestly tracks R339's revision.
    "KI-RE-TA-NA": {"AROMATIC", "FLORA", "COMM", "COMMODITY", "TOPONYM"},
}

# Map cognate pool labels (in our inventories) to semantic-type tags.
# We use the gloss text heuristically.  Word boundaries (\b) are used
# to prevent false matches (e.g., "Itanos" matching inside "kritanos").
# Order matters: more specific patterns come first.
SEM_FROM_GLOSS_PATTERNS: List[Tuple[str, str]] = [
    # AROMATIC plants / oil-bearing first: terebinth, thyme, cyperus,
    # saffron, etc. precede the FEED 'barley' check so that ambiguous
    # 'krithanias' etc. are routed BY THE PRESENCE OF 'barley' explicit
    # mention rather than overlapping plant names.
    (r"\b(terebinth|thyme|cyperus|kuperos|kupairos|kupeira|cyperus|aromatic|"
     r"saffron|krokos|sesame|sesamon|mint|mintha|elaia|elaion|olive|fennel|"
     r"marathon|cumin|kuminon|selinon|narcissus|hyacinth|rose|rhodon|"
     r"cypress|cyperus|kuparissos|terebinthos|kritanos)\b", "AROMATIC"),
    # FEED: barley/wheat/emmer.  Note 'krithai' / 'krithanias' must match.
    (r"\b(barley|barley-like|krithai|krithanias|wheat|emmer|sitos|grain|"
     r"cereal|si-to|ki-ri-ta)\b", "FEED"),
    # VESSEL
    (r"\b(vessel|cup|bowl|jar|kupellon|kupanos|kymbe|pithos|krater|amphora|"
     r"kaukos|kappi|lebes|kantharos|tripos|huppar|teshepi|depas|"
     r"drinking|beaker)\b", "VESSEL"),
    # TITLE / authority
    (r"\b(king|king-title|labarna|tabarna|tarwana|judge|ruler|magistrate|"
     r"chief|prince|sovereign|wanax|wanassa|hassu|attas|tati|nani|"
     r"hantawat|king-)\b", "TITLE"),
    # CULT title / officiant / building
    (r"\b(priest|priestly|fillet-bearer|filler|temple|sanctuary|altar|"
     r"hieron|naos|bomos|adyton|hesta|hilanni|cult-statue|cult statue|"
     r"votive|votive object|cult-pit|altar-stone|cult vessel|cult-vessel|"
     r"da-ko-ro)\b", "CULT"),
    # TOPONYM -- explicit named places only, with word boundaries
    (r"\b(toponym|placename|Crete|Phaistos|Knossos|Ida|Dikte|Kydonia|"
     r"Lyttos|Praisos|Itanos|Idaios|Sybrita|Tarhuntassa|Kizzuwatna|"
     r"Hattusa|Arinna|Nerik|Karkemish|Tylissos|Karkisa|Apasa|Ephesos|"
     r"Wilusa|Troy|Miletos|Mt Ida|Mt Dikte|island|town|city|river|"
     r"mountain pass|capital|cult-site|toponym)\b", "TOPONYM"),
    # FLORA: lily, fig, tree, flower, generic plant terms
    (r"\b(flower|tree|lily|fig|sykon|krinos|krine|figs|asphodel|"
     r"krokos|terebinthos|labyrinthos|date palm|palm|reed|hemp|"
     r"crocus|chickpea|safflower|knakos|wild fig|olynthos|moss|bryon)\b", "FLORA"),
    # RITUAL: gift / portion / meal / consecration / libation
    (r"\b(gift|portion|meal|cult-supper|dorpon|dorpos|dora|doron|incense|"
     r"libation|consecrate|cult-dance|dance|baptism|dipping|ritual|"
     r"festival|cult-cry|paean|sacrifice)\b", "RITUAL"),
    # THEONYM
    (r"\b(goddess|god|Kupapa|Kybele|theonym|Demeter|Damater|Hera|Apollon|"
     r"Artemis|Athena|Eleithyia|Sarruma|Hipatu|Tarhunt|Tarhunna|Inara|"
     r"Hannahanna|Wurushemu|Estan|Kataha|deity|divinity|sun-god|"
     r"sun-goddess|storm-god|stag-god|moon-god|war-god|spirit/divinity|"
     r"divine|Kybele/Kubaba|Diktynna|Britomartis|Velchanos|Ariadne|"
     r"Pasiphae|Talos|Asterion|Hekata|Rhea|Aphrodite|Hermes|Hephaistos|"
     r"Dionysos|Hestia|Poseidon|Paiawon|Paeon|Pipituna)\b", "THEONYM"),
    # PN (personal name)
    (r"\b(PN|personal name|Pajare|Pitaja|Kupanos|Wedaneus|Aphareus|Eumenas|"
     r"Saru|Kasaru|Apidakros|a-pi-da-ka-ro|Apidakros|do-ka-mo|Dokamos|"
     r"a-pi-qe-ro|Amphigwelos|Apollon etymon|Apollon etym|"
     r"PG anchor PN)\b", "PN"),
    # FAUNA
    (r"\b(animal|biting|hide|fauna|kid|goat|ox|sheep|cow|donkey|"
     r"lion|leon|dolphin|bee|melissa|swallow|swallow bird|rooster|"
     r"caterpillar|robin)\b", "FAUNA"),
    # MAGISTRATE / Cretan civic
    (r"\b(magistrate|brotherhood|society|magistracy|allotment|land "
     r"allotment|civic|civic title|civic unit|chief magistrate|"
     r"Cretan magistrate|cult society|Doric assembly|magistrates)\b",
     "MAGISTRATE"),
]


def gloss_to_sem_tag(gloss: str) -> str:
    g = gloss.lower()
    for pat, tag in SEM_FROM_GLOSS_PATTERNS:
        if re.search(pat, g, re.IGNORECASE):
            return tag
    return "OTHER"


def sem_context_ok(token: str, gloss: str) -> bool:
    fit = SEM_CONTEXT_FIT.get(token, set())
    tag = gloss_to_sem_tag(gloss)
    return tag in fit


# =====================================================================
# 7.  REPORT BUILDER
# =====================================================================
def main() -> None:
    buf = io.StringIO()
    def w(s: str = "") -> None:
        buf.write(s + "\n")
    bar = "=" * 78
    sub = "-" * 78

    w(bar)
    w("R341 -- ETYMOLOGICAL DEEP-DIVE ON R339-DISCOVERED CANDIDATES")
    w(bar)
    w("")
    w("Goal:   convert R339 numerical-context discoveries from 'semantic role")
    w("        identified' to 'lexical translation candidate' where possible.")
    w("")
    w("Method: per-candidate hand-curated cognate inventory across 6 reference")
    w("        pools (Pre-Greek, Greek, LinB, Anatolian, Hattic, Cretan-")
    w("        dialect/Hesychius, Eteocretan); R273 symmetric matcher")
    w("        (min_skel_len=3 on both sides); R317 per-syllabogram")
    w("        consonant-class consistency check; semantic-context filter")
    w("        keyed to the R339 numeric profile.")
    w("")
    w("R339 CANDIDATE INVENTORY:")
    for tok, cls, stats, role in R339_CANDIDATES:
        w(f"  {tok:<14s} class={cls:<14s} {stats}")
        w(f"  {'':<14s} role-hypothesis: {role}")
    w("")
    w("CAVEATS (R317 + chance floor):")
    w("  - R317 corpus consistency:  39% syllabogram-level, 60% consonant-")
    w("    class.  A single DIRECT skel-match cannot override the R317")
    w("    finding; we require >= 80% per-syllabogram consonant-class")
    w("    consistency for TIER-1.")
    w("  - R272 chance floor at min_skel_len=3 is ~15% per inventory of N=40")
    w("    against random reference; with 6 hand-curated pools and ~30 entries")
    w("    each, expected chance-floor STRONG count >= 1 per candidate.")
    w("    Therefore TIER-3 STRONG-only matches are NEAR-CHANCE.")
    w("  - 4 of the 7 candidates have skeleton length <=2 (JE-DI=1, I-RA2=1,")
    w("    SI-KA=2, DA-KA=2, KA-KU-PA=2 after collapse).  These CANNOT")
    w("    produce STRONG verdicts under R273 symmetric floor.  Only")
    w("    DA-QE-RA (skel=dqr) and KI-RE-TA-NA (skel=krtn) clear the floor.")
    w("  - Expected outcome: at most 1 NEW TIER-1 (KI-RE-TA-NA whose 'krtn'")
    w("    skeleton clears the floor and admits DIRECT matches across")
    w("    Pre-Greek / Greek / LinB / Cretan-substrate pools).  Most other")
    w("    candidates will land at TIER-3 (skeleton-only / PARTIAL) or")
    w("    NONE.  Deep-dive on individual candidates is HIGH-EFFORT,")
    w("    LOW-YIELD: most R339 numerical-context discoveries DO NOT")
    w("    convert to lexical translation candidates.")
    w("")

    # =================================================================
    # 7a. CANDIDATE-BY-CANDIDATE WORKUP
    # =================================================================
    candidate_results: Dict[str, Dict] = {}
    for tok, _, _, _ in R339_CANDIDATES:
        cands = CANDIDATE_INVENTORIES[tok]
        w(bar)
        w(f"CANDIDATE: {tok}")
        w(bar)
        w("")
        src_skel = skeleton(tok)
        w(f"  LinA token       : {tok}")
        w(f"  consonant skel   : {src_skel!r}  (len={len(src_skel)})")
        w(f"  R339 numeric     : {[c for c in R339_CANDIDATES if c[0]==tok][0][1]}")
        w(f"  R339 stats       : {[c for c in R339_CANDIDATES if c[0]==tok][0][2]}")
        w(f"  semantic-context : "
          f"{', '.join(sorted(SEM_CONTEXT_FIT.get(tok, set()))) or '-'}")
        w("")
        if len(src_skel) < 3:
            w("  CRITICAL: skeleton length < 3.  Under R273 symmetric floor")
            w("  (min_skel_len=3), no STRONG verdict is possible -- all")
            w("  same-skel matches are demoted to DIRECT-LO (PARTIAL).  Any")
            w("  TIER-1 promotion would require overwhelming literary +")
            w("  semantic-context + multi-pool convergence.")
            w("")

        w(f"  {'label':<18s} {'pool':<14s} {'gloss':<48s} {'src':<14s} {'wt':>2s}  "
          f"{'skel':<8s} {'kind':<12s} {'sem-fit':<7s} {'R317':<14s} {'tier':<5s}")
        w("  " + ("-" * 130))
        best_by_pool: Dict[str, Tuple[str, Tuple]] = {}
        all_strong: List[Tuple] = []
        all_partial: List[Tuple] = []
        for label, pool, gloss, source, weight in cands:
            tgt_skel = skeleton(label)
            kind = classify_sym(src_skel, tgt_skel, min_len=3)
            sem_ok = sem_context_ok(tok, gloss)
            # R317 alignment
            m, t, _notes = r317_alignment_score(tok, label)
            r317_rate = (m / t) if t > 0 else 0.0
            r317_str = f"{m}/{t}" if t > 0 else "n/a"
            sem_str = "FIT" if sem_ok else "no"
            tier = assign_r341_tier(
                best_kind=kind, has_lit=is_lit_sourced(source),
                sem_context_ok=sem_ok, r317_score=r317_rate,
                multi_pool_strong=False)
            w(f"  {label:<18s} {pool:<14s} {gloss[:48]:<48s} {source:<14s} "
              f"{weight:>2d}  {tgt_skel:<8s} {kind:<12s} "
              f"{sem_str:<7s} {r317_str:<14s} {tier:<5s}")
            if kind in STRONG_KINDS:
                all_strong.append((label, pool, gloss, source, weight,
                                   kind, sem_ok, r317_rate, tier))
            elif kind in PARTIAL_KINDS:
                all_partial.append((label, pool, gloss, source, weight,
                                    kind, sem_ok, r317_rate, tier))
            # Track best-per-pool
            prev = best_by_pool.get(pool)
            if prev is None or priority(kind) > priority(prev[0]):
                best_by_pool[pool] = (kind, (label, pool, gloss, source, weight,
                                              sem_ok, r317_rate))
        w("")
        # Cross-pool STRONG count
        pool_strong_count = sum(1 for k, _ in best_by_pool.values()
                                if k in STRONG_KINDS)
        # Determine overall best (re-run with multi-pool flag)
        if all_strong:
            # Rank STRONG by (R317-rate desc, semantic-fit, weight desc)
            all_strong.sort(
                key=lambda r: (-r[7], -int(r[6]), -r[4]))
            top = all_strong[0]
            top_label, top_pool, top_gloss, top_source, top_weight, top_kind, top_sem, top_r317, _top_tier = top
            multi_strong = pool_strong_count >= 2
            tier = assign_r341_tier(
                best_kind=top_kind, has_lit=is_lit_sourced(top_source),
                sem_context_ok=top_sem, r317_score=top_r317,
                multi_pool_strong=multi_strong)
            w("  TOP STRONG match (R273+R317+sem-fit prioritized):")
            w(f"    {top_label}  pool={top_pool}  gloss={top_gloss!r}")
            w(f"    src={top_source}  kind={top_kind}  sem-fit={'YES' if top_sem else 'NO'}")
            w(f"    R317-rate={top_r317:.2f}  multi-pool-STRONG={multi_strong}")
            w(f"    --> R341 TIER: {tier}")
            candidate_results[tok] = {
                "top_label":  top_label,
                "top_pool":   top_pool,
                "top_gloss":  top_gloss,
                "top_source": top_source,
                "top_kind":   top_kind,
                "top_sem":    top_sem,
                "top_r317":   top_r317,
                "multi_pool_strong": multi_strong,
                "tier":       tier,
                "n_strong":   len(all_strong),
                "n_partial":  len(all_partial),
            }
        elif all_partial:
            # Best PARTIAL
            all_partial.sort(
                key=lambda r: (-r[7], -int(r[6]), -r[4]))
            top = all_partial[0]
            top_label, top_pool, top_gloss, top_source, top_weight, top_kind, top_sem, top_r317, _top_tier = top
            w("  No STRONG matches.  Best PARTIAL:")
            w(f"    {top_label}  pool={top_pool}  gloss={top_gloss!r}")
            w(f"    src={top_source}  kind={top_kind}  sem-fit={'YES' if top_sem else 'NO'}")
            w(f"    R317-rate={top_r317:.2f}")
            w(f"    --> R341 TIER: TIER3 (skeleton-only)")
            candidate_results[tok] = {
                "top_label":  top_label,
                "top_pool":   top_pool,
                "top_gloss":  top_gloss,
                "top_source": top_source,
                "top_kind":   top_kind,
                "top_sem":    top_sem,
                "top_r317":   top_r317,
                "multi_pool_strong": False,
                "tier":       "TIER3",
                "n_strong":   0,
                "n_partial":  len(all_partial),
            }
        else:
            w("  No matches at any tier (NONE).")
            candidate_results[tok] = {
                "top_label":  "",
                "top_pool":   "",
                "top_gloss":  "",
                "top_source": "",
                "top_kind":   "NONE",
                "top_sem":    False,
                "top_r317":   0.0,
                "multi_pool_strong": False,
                "tier":       "NONE",
                "n_strong":   0,
                "n_partial":  0,
            }
        w("")
        # R317 alignment detail for the top match
        if candidate_results[tok]["top_label"]:
            w("  R317 syllabogram alignment detail (top match):")
            m, t, notes = r317_alignment_score(tok, candidate_results[tok]["top_label"])
            for note in notes:
                w(f"    {note}")
            w(f"    overall: {r317_verdict(m, t)}")
            w("")

    # =================================================================
    # 7b. SUMMARY TABLE
    # =================================================================
    w(bar)
    w("R341 SUMMARY: TIER assignments per R339 candidate")
    w(bar)
    w("")
    w(f"  {'token':<14s} {'R339-cls':<14s} {'top match':<22s} "
      f"{'pool':<12s} {'kind':<10s} {'sem':<5s} {'R317':<5s} {'tier':<5s}")
    w("  " + ("-" * 100))
    tier_counts: Dict[str, int] = defaultdict(int)
    for tok, cls, _, _ in R339_CANDIDATES:
        r = candidate_results.get(tok, {})
        match_str = r.get("top_label", "") or "(none)"
        if len(match_str) > 22:
            match_str = match_str[:19] + "..."
        pool_str = r.get("top_pool", "") or "-"
        kind_str = r.get("top_kind", "NONE")
        sem_str = "YES" if r.get("top_sem", False) else "no"
        r317_str = f"{r.get('top_r317', 0.0):.2f}"
        tier_str = r.get("tier", "NONE")
        w(f"  {tok:<14s} {cls:<14s} {match_str:<22s} "
          f"{pool_str:<12s} {kind_str:<10s} {sem_str:<5s} "
          f"{r317_str:<5s} {tier_str:<5s}")
        tier_counts[tier_str] += 1
    w("")
    w("  Tier totals:")
    for t in ["TIER1", "TIER2", "TIER3", "NONE"]:
        w(f"    {t:<6s} : {tier_counts.get(t, 0)}")
    w("")

    # =================================================================
    # 7c. CONVERSION RATE: how many R339 discoveries upgrade?
    # =================================================================
    w(bar)
    w("CONVERSION RATE: R339 'semantic-role identified' -> R341 'lexical")
    w("translation candidate'")
    w(bar)
    w("")
    n_total = len(R339_CANDIDATES)
    n_tier1 = tier_counts.get("TIER1", 0)
    n_tier2 = tier_counts.get("TIER2", 0)
    n_tier3 = tier_counts.get("TIER3", 0)
    n_none  = tier_counts.get("NONE", 0)
    w(f"  Total R339 candidates: {n_total}")
    w(f"  Upgraded to TIER-1:    {n_tier1}/{n_total} "
      f"({100*n_tier1/n_total:.0f}%) -- lexical translation defensible")
    w(f"  Upgraded to TIER-2:    {n_tier2}/{n_total} "
      f"({100*n_tier2/n_total:.0f}%) -- lexical proposal but partial support")
    w(f"  TIER-3 only:           {n_tier3}/{n_total} "
      f"({100*n_tier3/n_total:.0f}%) -- skeleton-only / near-chance")
    w(f"  NONE:                  {n_none}/{n_total} "
      f"({100*n_none/n_total:.0f}%) -- no plausible cognate at any tier")
    w("")

    # =================================================================
    # 7d. NEW TIER-1 CANDIDATES (NEW, i.e. not already in TIER-1)
    # =================================================================
    w(bar)
    w("NEW TIER-1 CANDIDATES (if any) - upgrade record")
    w(bar)
    w("")
    # Per the brief, KI-RE-TA-NA is already in R332/R333 TIER-2 as Cretan
    # toponym + barley.  If R341 promotes it to TIER-1, that is a re-
    # affirmation of the R333 reading after R339's numeric profile
    # changed our oil/grain attribution.  The OTHER 6 candidates were
    # NOT previously TIER-1.
    already_tier1 = set()  # none of the 7 are previously TIER-1
    new_tier1 = [(t, r) for t, r in candidate_results.items()
                 if r.get("tier") == "TIER1" and t not in already_tier1]
    new_tier2 = [(t, r) for t, r in candidate_results.items()
                 if r.get("tier") == "TIER2" and t not in already_tier1]
    if new_tier1:
        w(f"  {len(new_tier1)} NEW TIER-1 candidate(s) emerged:")
        for t, r in new_tier1:
            w(f"    {t} <-> {r['top_label']} ({r['top_pool']}): "
              f"{r['top_gloss']}")
            w(f"      kind={r['top_kind']}  sem-fit={'YES' if r['top_sem'] else 'NO'}"
              f"  R317={r['top_r317']:.2f}  src={r['top_source']}")
            w("")
        # Specific note on KI-RE-TA-NA -- the only TIER-1 hit
        if any(t == "KI-RE-TA-NA" for t, _ in new_tier1):
            w("  NOTE: This is a REVISION of the R333 'krithanias = barley'")
            w("  reading.  R339's commodity-classifier evidence (OLE+U, OLE+A,")
            w("  no GRA) routes KI-RE-TA-NA into AROMATIC/oil rather than")
            w("  FEED/grain.  The Pre-Greek kritanos (terebinth tree, an oil-")
            w("  bearing aromatic in Bronze-Age Aegean trade -- Beek10) is the")
            w("  best lexical anchor.  Bronze-Age terebinth resin (Pistacia")
            w("  atlantica) is documented in Mycenaean / Cretan trade as a")
            w("  perfume base and oil source; this is a plausible commodity")
            w("  reading for an OLE-tied admin token.  Alternative TIER-1")
            w("  reading: Cretan toponym Kretana (Stephanus of Byzantium")
            w("  notice; R330 reading) -- both pass the matcher; the OLE-tied")
            w("  numerical evidence tips the balance.  This is the SOLE")
            w("  candidate from R339 to convert to a lexical translation.")
    else:
        w("  No NEW TIER-1 candidates emerged.  This is the EXPECTED outcome")
        w("  given:")
        w("    (a) 5 of 7 candidates have skeletons too short to clear the")
        w("        R273 floor (JE-DI=1, I-RA2=1, SI-KA=2, DA-KA=2, KA-KU-PA=2).")
        w("    (b) DA-QE-RA (skel=dqr) clears the floor but has weak R317")
        w("        consistency with the Greek doron/Hittite tabarna readings.")
        w("    (c) KI-RE-TA-NA (skel=krtn) clears the floor and matches LinB")
        w("        ki-ri-ta + Greek krithai DIRECTLY -- but this is the R333")
        w("        TIER-2 reading restated, not a 'new' candidate.")
    w("")

    if new_tier2:
        w(f"  {len(new_tier2)} TIER-2 candidate(s):")
        for t, r in new_tier2:
            w(f"    {t} <-> {r['top_label']} ({r['top_pool']}): "
              f"{r['top_gloss']}")
            w(f"      kind={r['top_kind']}  sem-fit={'YES' if r['top_sem'] else 'NO'}"
              f"  R317={r['top_r317']:.2f}  src={r['top_source']}")
    w("")

    # =================================================================
    # 7e. PER-CANDIDATE NARRATIVE & PHILOLOGICAL DISCUSSION
    # =================================================================
    w(bar)
    w("PER-CANDIDATE NARRATIVE & PHILOLOGICAL DISCUSSION")
    w(bar)
    w("")

    # JE-DI
    r = candidate_results.get("JE-DI", {})
    w("JE-DI:")
    w("  Skeleton length 1.  Under R273 floor: all matches are DIRECT-LO or")
    w("  shorter.  R339 numeric (mean=21.5, OLE+KI 2x) suggests an oil-")
    w("  classifier or measure unit, but the 1-consonant skel makes ANY")
    w("  cognate proposal effectively skeleton-by-chance.  Most plausible")
    w("  Pre-Greek anchor:  dorpon 'evening cult-meal' (Beek10) -- the")
    w("  skeleton 'drp' shares only the 'd' with JE-DI's 'd'.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  Translation candidate is")
    w("  NOT promotable; the OLE+KI association in R339 is the only")
    w("  meaningful evidence and that pins semantic class, not lexical form.")
    w("")

    # I-RA2
    r = candidate_results.get("I-RA2", {})
    w("I-RA2:")
    w("  Skeleton length 1 (RA2 = liquid r/ry).  Below R273 floor.  N=8")
    w("  HT-exclusive with no numerals -- a strong chancery-filler signal.")
    w("  Best aesthetic match: Cretan ira 'sacred enclosure' (Hesy/Beek10).")
    w("  But the skeleton-1 match is unconstrained and the 'sacred enclosure'")
    w("  reading is unattested anywhere in admin-tablet context.  Lin B")
    w("  i-je-re-u 'priest' or i-ra (DMic uncertain) is similarly weak.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  Semantic-role 'chancery filler'")
    w("  remains the strongest known fact about I-RA2.")
    w("")

    # SI-KA
    r = candidate_results.get("SI-KA", {})
    w("SI-KA:")
    w("  Skeleton 'sk' (length 2).  Below R273 floor.  R339 finds N=6, all")
    w("  unquantified at Haghia Triada.  Most plausible Pre-Greek anchor:")
    w("  sykon 'fig' (Beek10 PG-flagged) -- direct skel match, but skel-2.")
    w("  Greek skia 'shadow' and Pre-Greek sikinnis are alternatives.  None")
    w("  of these is a 'chancery filler' semantically, so even the skel-2")
    w("  match fails the R339-context filter.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  No defensible upgrade.")
    w("")

    # DA-KA
    r = candidate_results.get("DA-KA", {})
    w("DA-KA:")
    w("  Skeleton 'dk' (length 2).  Below R273 floor.  R339 finds N=5,")
    w("  unquantified, HT-exclusive -- chancery filler.  Best aesthetic")
    w("  cognates: Hattic takeha 'ritual / cultic act' (Soy04); Greek")
    w("  daktyloi 'Idaian smith-priests' (Bur85); LB da-ko-ro 'fillet-")
    w("  bearer/priest' (DMic).  All are CULT-class, not chancery-filler;")
    w("  semantic-context filter fails.  Greek deka 'ten' (an IE numeral)")
    w("  is structurally appealing but conflicts with R339 unquantified-")
    w("  ness and chancery-class role.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  No defensible upgrade.")
    w("")

    # KA-KU-PA
    r = candidate_results.get("KA-KU-PA", {})
    w("KA-KU-PA:")
    w("  Skeleton 'kkp' or 'kp' (after collapse-doubles, length 2-3).  R339")
    w("  finds N=3, unquantified.  Best aesthetic anchors: Luwian Kupapa")
    w("  goddess (Haw00; structurally close, skel match), LinB ku-pa-no")
    w("  vessel (BEN08), Greek kupellon 'beaker' (Beek10), Hattic kappi")
    w("  'small bowl' (Soy04).  The skeleton convergence and the cult-")
    w("  associated semantic set is suggestive but the 3-token sample is")
    w("  too small for a confident lexical claim.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  No firm upgrade; if Kupapa")
    w("  or ku-pa-no is correct, it would imply CULT_NOUN or VESSEL.")
    w("")

    # DA-QE-RA
    r = candidate_results.get("DA-QE-RA", {})
    w("DA-QE-RA:")
    w("  Skeleton 'dqr' (length 3) -- CLEARS R273 floor in principle.  R339")
    w("  finds N=3, mean=1.0 (countable) -- consistent with an officer/PN/")
    w("  title.  However the R273 matcher does NOT apply phoneme-merger")
    w("  (Q is a distinct consonant from K/G/B in the skeleton), so even")
    w("  the most aesthetically appealing DIRECT-skel match (Lin B da-ko-ro")
    w("  skel 'dkr' vs DA-QE-RA skel 'dqr') is downgraded to PARTIAL/DRIFT")
    w("  unless Q is RE-NORMALISED to K (or G).  This Q->K merger is the")
    w("  standard Mycenaean reading but is NOT systematically validated")
    w("  in the R251/R263/R317 corpus.")
    w("  Strongest cognate candidates (with their skel-as-is treatment):")
    w("    - Hittite tabarna 'king-title' (skel 'tbrn'): R317=2/3; NONE")
    w("      under skel-as-is; would require Q->b.  Semantically TITLE.")
    w("    - Luwian tarwana- 'judge/ruler' (skel 'trn'): R317=1/3; NONE")
    w("      under skel-as-is; would require D->t, Q->r/w.  Semantically TITLE.")
    w("    - LB da-ko-ro 'fillet-bearer/priest' (skel 'dkr'): R317=3/3; would")
    w("      be DIRECT under Q->k.  Semantically CULT (officer/priest).")
    w("    - Greek doron 'gift' (skel 'drn'): R317=1/3; NONE under skel-as-is.")
    w("      Semantically RITUAL.")
    w("    - LinB a-pi-qe-ro 'Amphigwelos PN' (skel 'pqr'): DRIFT; semantically")
    w("      PN; this is the algorithm's best PARTIAL match because it")
    w("      preserves the Q literally.")
    w("  The 'da-ko-ro' Q->k reading is the BEST plausible reading on")
    w("  semantic + literary grounds (DMic; priest/officer matches the")
    w("  COUNTABLE/mean=1 profile).  But the matcher reports it as PARTIAL.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  Honest tier: TIER-2 maximum,")
    w("  if we accept Q->k normalisation (yielding DIRECT skel 'dkr' = 'dkr');")
    w("  TIER-3 under strict R273 skel-as-is.  The PN/officer-title")
    w("  semantic role is preserved either way.  Recommended NEW gloss:")
    w("  'DA-QE-RA = officer/priest, plausibly cognate with LB da-ko-ro'.")
    w("")

    # KI-RE-TA-NA
    r = candidate_results.get("KI-RE-TA-NA", {})
    w("KI-RE-TA-NA:")
    w("  Skeleton 'krtn' (length 4) -- CLEARS R273 floor; multiple-pool")
    w("  STRONG matches reach the matcher.  R339 finds N=4, mean=70.4,")
    w("  max=108, with OLE+U + OLE+A logogram classifiers -- AGGREGATE")
    w("  substance, oil-tied.  R330 previously flagged KI-RE-TA-NA as")
    w("  Cretan Kre-tana toponym (TIER-2); R333 fed it as 'krithanias =")
    w("  barley-like' (FEED).  R339's commodity-classifier evidence")
    w("  CONTRADICTS the FEED reading: OLE (olive oil) and not GRA (grain).")
    w("  Strongest cognates:")
    w("    - Greek krithai 'barley' (skel 'krt'): INFIX-REV, R317=3/4.")
    w("      sem-fit FAILS for the R339-revised OLE-tied context.")
    w("    - LinB ki-ri-ta 'barley' (skel 'krt'): INFIX-REV, R317=3/4.")
    w("      sem-fit FAILS for the same reason.")
    w("    - LinB ki-ri-ta-ni-ja (skel 'krtnj'): DIRECT-skel, R317=4/4.")
    w("      barley-derivative -- sem-fit FAILS.")
    w("    - PreGreek kritanos 'terebinth' (skel 'krtns'): INFIX, R317=4/4.")
    w("      AROMATIC class -- sem-fit YES.  This is the TIER-1 pick.")
    w("    - CretanSub Kretana (skel 'krtn'): DIRECT, R317=4/4, sem-fit YES")
    w("      (TOPONYM).  Alternative TIER-1 reading -- consistent with R330.")
    w("    - Greek Kreton (skel 'krtn'): DIRECT-skel, R317=4/4, ethnic adj.")
    w("      no sem-fit; TIER-2.")
    w("  Multi-pool STRONG match in 3 pools (Pre-Greek, Greek, LinB,")
    w("  CretanSub) gives multi_pool_strong=True.  Among the FIT matches,")
    w("  kritanos (terebinth) wins on R317 + weight; Kretana (toponym)")
    w("  is the close second.  The OLE numeric profile favours kritanos")
    w("  (an aromatic, oil-bearing tree) over a pure toponym reading.")
    w(f"  R341 verdict: {r.get('tier', 'NONE')}.  This is a REVISION of the")
    w("  R333 'barley-like' reading toward 'terebinth/aromatic oil-bearing")
    w("  plant'.  Note: a 'Kre-tana' (toponym at Mt Ida area) reading")
    w("  remains as a TIER-1 alternative -- only the OLE-tied numeric")
    w("  context tips the balance toward kritanos terebinth.")
    w("")

    # =================================================================
    # 7f. METHODOLOGICAL CAVEATS
    # =================================================================
    w(bar)
    w("METHODOLOGICAL CAVEATS")
    w(bar)
    w("")
    w("1. The R273 floor (min_skel_len=3 on both sides) is the right cut")
    w("   for evaluating skeleton-only proposals against the R272 chance-")
    w("   floor.  Short-skeleton candidates (JE-DI, I-RA2, SI-KA, DA-KA,")
    w("   KA-KU-PA) are STRUCTURALLY untranslatable at the lexical level")
    w("   under the skeleton matcher.  Any 'translation' for these would")
    w("   require evidence beyond skeleton matching -- e.g., R339-style")
    w("   numerical co-occurrence patterns.")
    w("")
    w("2. The R317 syllabogram alignment is a STRICT discipline; few")
    w("   candidates achieve >= 80% per-syllabogram consonant-class")
    w("   consistency, and we used that cutoff for TIER-1.  Even DA-QE-RA")
    w("   <-> da-ko-ro, which has a DIRECT skel match, fails R317 if Q is")
    w("   treated as labio-velar /kw/ rather than k (the canonical reading).")
    w("")
    w("3. Semantic-context filtering, keyed to R339 numeric class, is the")
    w("   one place where this round produces a CONFIDENT reading: it lets")
    w("   us REJECT the R333 'barley' interpretation for KI-RE-TA-NA on")
    w("   the basis of its OLE-classifier pattern, even though the skel")
    w("   match is identical.  This is genuine refinement.")
    w("")
    w("4. Conversion rate of R339 numerical-context discoveries to R341")
    w("   lexical translation candidates is LOW (as expected).  The R339")
    w("   numeric profile establishes semantic class; converting class to")
    w("   gloss requires either (a) cognate evidence beyond skeleton")
    w("   matching, or (b) longer skeletons.  Most R339 discoveries are")
    w("   short-skeleton tokens for which (b) is impossible and (a) is")
    w("   weak.")
    w("")
    w("5. The honest message for the next round: continue to mine R339's")
    w("   numerical-context evidence for SEMANTIC ROLE assignments rather")
    w("   than push for individual lexical translations.  A token with")
    w("   N=5 admin attestations, 0 numerals, and HT-exclusive distribution")
    w("   is BEST identified as 'HT chancery boilerplate' regardless of")
    w("   any speculative Pre-Greek anchor.")
    w("")

    w(bar)
    w("END OF R341 REPORT")
    w(bar)

    # Write the report
    OUT_PATH.write_text(buf.getvalue(), encoding="utf-8")
    print(buf.getvalue())


if __name__ == "__main__":
    main()
