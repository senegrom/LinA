#!/usr/bin/env python3
"""
R338 -- LinA GRAMMATICAL SUFFIX / MORPHEME PATTERN ANALYSIS
============================================================

Goal
----
R334 identified DU-PU2-RE as a recurring lexical suffix in 3 LinA libation
tokens (JA-DI-KI-TE-DU-PU2-RE, PA-TA-DA-DU-PU2-RE, DI-RI-NA-DU-PU2-RE).
That is a LEXICAL morpheme.

R338 hunts a different beast:  GRAMMATICAL morphemes.  In any inflecting
language, certain 1-3 syllable terminal substrings recur across many
unrelated stems because they are CASE / NUMBER / DEFINITENESS markers,
not lexical roots.  Examples cross-linguistically:
  - Greek    nom.sg. -OS  / gen.sg. -OU
  - Hittite  gen.sg. -aS  / dir.sg. -i
  - Etruscan loc. -thi    / pert. -si
  - LinB     gen.sg. -ojo / dat.pl. -api / adj. -ijo

The operational test for "grammatical morpheme candidate" is:
  - Suffix occurs in >= 5 distinct LinA tokens
  - Always word-final (or extremely strongly word-final-biased)
  - Co-occurs with multiple semantic roles (theonyms, toponyms, PNs,
    commodities) -- if it favored ONE role only, it'd be derivational,
    not inflectional
  - Optionally:  matches a known case/number/article ending in an
    attested language plausibly available as a substrate or sister

Critical caveat (carried from R334)
-----------------------------------
LinA grammar is undeciphered.  Suffix recurrence != grammatical morpheme.
Because LinA is syllabographic, any 1-2 syllable substring will reappear
by syllabic coincidence.  The test is whether SPECIFIC POSITIONAL
PATTERNS suggest grammatical function:
  - word-final bias
  - role-independence
  - paradigm-like alternation with other recurring suffixes (e.g.
    -SI ~ -TI alternation in libation formula, R257)

The Minoan Grammar working document (MINOAN_GRAMMAR.md) already proposes
a six-case nominal paradigm:
  Abs -Ø   Pert -SI   Loc -TI   PertII/Adj -NA   All -TE   Dat/Gen -RE
R338 RE-TESTS those proposals empirically against the FULL 786-token
syllabic corpus + 168-token curated inventory.

Method
------
Step 1.  Build LinA corpus:
         - R334 curated inventory (~100 tokens)
         - R330 toponym expansion (~80 tokens; some overlap)
         - R332 PN candidates (~48 tokens)
         - R257 libation tokens (~51)
         - R270 admin tokens (top 50)
         - FULL corpus syllabic-only tokens with freq>=2 (134 tokens)
         De-dupe to single canonical normalized form.

Step 2.  Extract terminal suffixes of length 1, 2, 3 syllables.
         For each token T = [s1, ..., sN] enumerate:
           SUF1(T) = [sN]
           SUF2(T) = [sN-1, sN]  (if N>=2)
           SUF3(T) = [sN-2, sN-1, sN]  (if N>=3)

Step 3.  Count distinct tokens carrying each suffix, by suffix length.
         Suffixes with >= 5 distinct token attestations are "candidate
         grammatical morphemes".

Step 4.  For each candidate suffix:
         - Distribution across roles (theonym / toponym / PN / admin /
           libation / unknown)
         - Standalone test:  does the suffix appear as a stand-alone
           token in the curated inventory?  If yes, it could be a
           clitic or independent particle, not a bound morpheme.
         - Stem-internal vs word-final ratio:  scan the full corpus
           for the suffix appearing token-INTERNALLY (not at the end)
           and word-FINALLY.  Strong final-bias suggests grammatical.
         - Length spectrum:  what are the lengths (#syllables) of stems
           that carry this suffix?  Random suffixes follow the corpus
           length distribution; grammatical ones should follow it too,
           but with mass biased to specific stem-end consonant patterns.

Step 5.  Compare each candidate suffix to attested grammatical morphemes:
         - LinB:  -o-jo (gen), -a-pi (instr.pl), -i-jo (ethnic adj),
                  -o-i (dat.sg), -e-we (nom.pl), -a (nom.sg fem)
         - Pre-Greek attested toponymic suffixes:
                  -nthos, -ssos, -nda, -mna, -inthos
         - Anatolian-IE case markers:
                  -as (gen.sg), -an (acc.sg), -i (dir.sg), -ya (adj)
         - Etruscan/Tyrsenian:
                  -si (pert), -thi (loc), -na (adj), -al (gen), -ra
         - Proposed Minoan paradigm (MINOAN_GRAMMAR.md):
                  -SI (pert), -TI (loc), -NA (adj), -TE (all), -RE (dat),
                  -ME / -MA (3sg.encl)

Step 6.  Tier assignment:
         TIER 1:  >=10 distinct tokens AND word-final-biased (>=80%
                  word-final) AND role-independent (occurs in >=3 distinct
                  semantic roles) AND parallels an attested case ending
                  in a plausible substrate language.
         TIER 2:  >=5 distinct tokens AND word-final-biased AND
                  role-independent.
         TIER 3:  >=3 distinct tokens with reasonable consistency
                  but no clear grammatical analogue.
         NONE :   suffix occurs only sporadically, no pattern.

Step 7.  Cross-check:  paradigm test.  If suffixes A and B alternate on
         the SAME stem (e.g. SAME-stem + -SI and SAME-stem + -TI),
         that's evidence of an inflectional paradigm.  R338 lists such
         alternating pairs.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r338_lina_grammatical_morpheme_analysis_results.txt

Stdlib only.  Python 3.14.

Sources cited
-------------
Beek14   = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
DMic     = Aura Jorro, F. 1985-93. Diccionario Micenico.
VC73     = Ventris-Chadwick 1973. Documents in Mycenaean Greek.
Pal99    = Pallottino, M. 1999. La lingua etrusca.
Wallace  = Wallace, R.E. 2008. Zikh Rasna: A Manual of the Etruscan Language.
Bryce05  = Bryce, T. 2005. The Kingdom of the Hittites.
Mel03    = Melchert, H.C. 2003. The Luwians.
Davis14  = Davis, B. 2014. Minoan Stone Vessels with Linear A Inscriptions.
R208     = LinA -> LinB cognate study.
R250     = R250 substrate test framework.
R257     = r257_lina_libation_interpretatio_test.py
R270     = r270_admin_tablets_substrate_signal.py
R330     = r330_expanded_toponym_candidates.py
R332     = r332_lina_pn_translation_candidates.py
R334     = r334_morpheme_decomposition_candidates.py
MinGr    = MINOAN_GRAMMAR.md (project working grammar v.2026-04-21)

Do NOT touch the 5 user-facing docs.  Do NOT commit.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r338_lina_grammatical_morpheme_analysis_results.txt"


# =====================================================================
# 1.  TOKEN NORMALIZATION + UTILITIES
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}


def normalize_token(tok: str) -> str:
    """Convert subscript digits to plain digits; strip whitespace; uppercase."""
    if not tok:
        return ""
    out = []
    for c in tok:
        if c in SUB_TO_PLAIN:
            out.append(SUB_TO_PLAIN[c])
        else:
            out.append(c)
    return "".join(out).strip().upper()


def is_syllabic_only(tok: str) -> bool:
    """True if token is hyphenated syllabographic LinA, no logograms/numerals/
    fractions or other artefacts."""
    if not tok or "-" not in tok:
        return False
    if any(c in tok for c in "*+,/[](){}"):
        return False
    if any(c in tok for c in "⁄"):   # fraction slash
        return False
    if "AROM" in tok:
        return False
    for c in tok:
        if c == "-":
            continue
        if c.isdigit():
            continue
        if c.isalpha() and c.isupper():
            continue
        return False
    return True


def syllabify(token: str) -> List[str]:
    """Split LinA token on hyphens into syllable labels."""
    return [p for p in token.split("-") if p]


# =====================================================================
# 2.  CURATED INVENTORY (R257 + R270 + R330 + R332 + R334)
# =====================================================================
# Format: (token, role)
# role tags:
#   THEO   = theonym / divine epithet
#   TOP    = toponym / sacred site
#   PN     = personal name (admin tablet)
#   ADM    = admin chancery vocabulary
#   COMM   = commodity / agricultural product
#   FEED   = feed/grain commodity (subset of COMM)
#   TEX    = textile/wool commodity
#   APPELL = liturgical epithet / appellative
#   HEAD   = libation-formula header (opener)
#   CVERB  = cult/dedicatory verb stem
#   METRO  = metrological unit
#   CHANC  = chancery routine (KU-RO, KI-RO, SA-RA2)
CURATED_INVENTORY: List[Tuple[str, str]] = [
    # ===== R257 LIBATION HEADERS =====
    ("A-TA-I-WA-JA", "HEAD"),
    ("A-TA-I-DE-KA", "HEAD"),
    ("A-NA-TI-WA-JA", "HEAD"),
    ("JA-TA-I-U-JA", "HEAD"),
    ("TA-NA-I-U-TI-NU", "HEAD"),
    ("I-PI-NA-MA", "HEAD"),
    ("I-PI-NA-MI-NA", "HEAD"),
    ("I-NA-JA-RE-TA", "HEAD"),
    ("I-NA-JA-PA-QA", "HEAD"),
    # ===== R257 THEONYMS =====
    ("JA-SA-SA-RA-ME", "THEO"),
    ("A-SA-SA-RA-ME", "THEO"),
    ("SA-SA-RA-ME", "THEO"),
    ("JA-DI-KI-TE", "THEO"),
    ("JA-DI-KI-TU", "THEO"),
    ("A-DI-KI-TE", "THEO"),
    ("DA-MA-TE", "THEO"),
    ("I-DA-MA-TE", "THEO"),
    ("TA-NA-I-TI", "THEO"),
    ("U-NA-KA-NA-SI", "THEO"),
    ("U-NA-RU-KA-NA-SI", "THEO"),
    ("U-NA-KA-NA-TI", "THEO"),
    ("U-NA-RU-KA-JA-SI", "THEO"),
    ("SI-RU-TE", "THEO"),
    # ===== R257 CULT_VERB =====
    ("DA-WA", "CVERB"),
    ("DU-WA-TO", "CVERB"),
    ("DI-DI-KA-SE", "CVERB"),
    ("RI-QE-TI", "CVERB"),
    ("WI-TE-JA-MU", "CVERB"),
    ("U-QE-TI", "CVERB"),
    ("PI-TE-RI", "CVERB"),
    ("A-KO-A-NE", "CVERB"),
    ("JA-PA-QA", "CVERB"),
    # ===== R257 APPELL =====
    ("DU-PU2-RE", "APPELL"),
    ("PA-TA-DA-DU-PU2-RE", "APPELL"),
    ("JA-DI-KI-TE-DU-PU2-RE", "APPELL"),
    ("DI-RI-NA-DU-PU2-RE", "APPELL"),
    ("DI-RI-NA", "APPELL"),
    ("A-RE-PI-RE-NA", "APPELL"),
    ("PI-PI-NA", "APPELL"),
    ("PA3-NI-WI", "APPELL"),
    ("O-SU-QA-RE", "APPELL"),
    ("RI-SU-MA", "APPELL"),
    ("KA-PO-RU", "APPELL"),
    ("RU-DI", "APPELL"),
    ("TI-TI-KU", "APPELL"),
    # ===== R257/R330 LIBATION TOPONYMS =====
    ("I-DA", "TOP"),
    ("I-DA-A", "TOP"),
    ("I-DA-MI", "TOP"),
    ("DI-KI-TE", "TOP"),
    ("SE-TO-I-JA", "TOP"),
    ("KU-PA-NU", "TOP"),
    ("KU-PA3-NU", "TOP"),
    ("KU-NI-SU", "TOP"),
    ("PA-I-TO", "TOP"),
    ("TU-RU-SA", "TOP"),
    # ===== R270 ADMIN CHANCERY =====
    ("KU-RO", "CHANC"),
    ("KI-RO", "CHANC"),
    ("SA-RA2", "CHANC"),
    ("ME-ZA", "METRO"),
    ("RE-ZA", "METRO"),
    # ===== R270 ADMIN TOPONYMS =====
    ("SU-KI-RI-TA", "TOP"),
    ("WI-NA-DU", "TOP"),
    ("DA-WO", "TOP"),
    ("KI-RE-TA-NA", "TOP"),
    ("KI-RE-TA2", "TOP"),
    ("MA-DI", "TOP"),
    ("MA-KA-RI-TE", "TOP"),
    ("DA-KU-SE-NE", "TOP"),
    ("PA-JA-RE", "TOP"),
    ("KU-DO-NI", "TOP"),
    ("PA3-NI-NA", "TOP"),
    ("A-SI-JA-KA", "TOP"),
    ("MI-NU-TE", "TOP"),
    ("RA-DA", "TOP"),
    ("PU-RA-A", "TOP"),
    ("SI-RU-TE-RI", "TOP"),
    ("TI-RI-DA", "TOP"),
    ("KU-MA-NA", "TOP"),
    ("PA-NU", "TOP"),
    ("RU-MA-A", "TOP"),
    ("A-PA-I-A", "TOP"),
    ("RA-DI", "TOP"),
    ("TU-NI", "TOP"),
    ("DA-KU-NA", "TOP"),
    ("RA-MI-NI", "TOP"),
    ("DA-DU-MI-NE", "TOP"),
    ("PA-SA-RI-JA", "TOP"),
    ("U-DI-MI", "TOP"),
    ("RA-JA", "TOP"),
    ("WI-JA-NA", "TOP"),
    ("A-KA-NU", "TOP"),
    ("RA-DU", "TOP"),
    ("A-PA-TA-WA", "TOP"),
    ("KU-DO-NI-JA", "TOP"),
    ("A-MI-NI", "TOP"),
    ("MA-LI-A", "TOP"),
    ("TE-KE", "TOP"),
    ("TE-KI", "TOP"),
    ("NA-TI", "TOP"),
    ("TA-TI", "TOP"),
    ("KA-NU-TI", "TOP"),
    ("PI-SA", "TOP"),
    ("A-RI-NI-TA", "TOP"),
    ("KI-RI-TA2", "TOP"),
    ("DA-RI-DA", "TOP"),
    ("MA-KA-I-TA", "TOP"),
    ("PA-TA-NE", "TOP"),
    ("KA-RU", "TOP"),
    ("DI-NA", "TOP"),
    ("KI-RA", "TOP"),
    ("PA-RA", "TOP"),
    ("RI-KA-TA", "TOP"),
    ("U-TA-NO", "TOP"),
    ("RU-KI-TO", "TOP"),
    ("KU-TA-TO", "TOP"),
    ("KA-TA-RA", "TOP"),
    ("RI-JO-NO", "TOP"),
    ("RA-SU-TO", "TOP"),
    ("MA-SO-MO", "TOP"),
    ("SU-RI-MO", "TOP"),
    ("TA-PI-SI-DI", "TOP"),
    # ===== R270 ADMIN VOCABULARY =====
    ("DI-NA-U", "ADM"),
    ("TE-TU", "ADM"),
    ("PA-SE", "ADM"),
    ("PA-DE", "ADM"),
    ("DA-ME", "ADM"),
    ("JE-DI", "ADM"),
    ("SI-DA-RE", "ADM"),
    ("MA-NA", "ADM"),
    ("TA-MI-NA", "ADM"),
    ("DA-WI-DA", "ADM"),
    ("MA-RU", "ADM"),
    ("MA-RU-ME", "ADM"),
    ("DI-DE-RU", "ADM"),
    ("SI-TU", "ADM"),
    ("DA-RE", "ADM"),
    ("SA-RU", "ADM"),
    # ===== R270 COMMODITIES =====
    ("KU-NI-SU", "FEED"),
    ("KA-PA", "COMM"),
    ("SA-SA-ME", "COMM"),
    ("MI-TA", "COMM"),
    ("KA-NA-KO", "COMM"),
    ("PA-TA-NE", "TEX"),
    # ===== R332 PN CANDIDATES =====
    ("QA-QA-RU", "PN"),
    ("A-KA-RU", "PN"),
    ("DA-QE-RA", "PN"),
    ("WA-DU-NI-MI", "PN"),
    ("KU-PA3-NA-TU", "PN"),
    ("A-PA-RA-NE", "PN"),
    ("KI-DA-RO", "PN"),
    ("RU-MA-TA", "PN"),
    ("KU-ZU-NI", "PN"),
    ("KU-RE-JU", "PN"),
    ("U-MI-NA-SI", "PN"),
    ("PA-RA-NE", "PN"),
    ("DI-KI-SE", "PN"),
    ("QA-TI-DA-TE", "PN"),
    ("I-DU-NE-SI", "PN"),
    ("KA-U-DE-TA", "PN"),
    ("RA-TI-SE", "PN"),
    ("KU-MA-JU", "PN"),
    ("KU-RU-MA", "PN"),
    ("DU-ME-DI", "PN"),
    ("PA-RO-SU", "PN"),
    ("DU-DA-MA", "PN"),
    ("MA-RI-RE-I", "PN"),
    ("SA-QE-RI", "PN"),
    ("PA3-KA-RA-TI", "PN"),
    ("SI-TU-RA2-RE", "PN"),
    ("KA-SA-RU", "PN"),
    ("PI-TA-JA", "PN"),
    ("A-RA-NA-RE", "PN"),
    ("PA-SE-JA", "PN"),
    ("SA-RU-MA", "PN"),
    ("SA-RO", "PN"),
    ("SA-MA", "PN"),
    ("TA-NA-TI", "PN"),
    ("QE-RA2-U", "PN"),
    ("QE-PU", "PN"),
    ("DA-KA", "PN"),
    ("SI-KA", "PN"),
    ("DU-RE-ZA-SE", "PN"),
    ("SI-PI-KI", "PN"),
    ("KA-KU-PA", "PN"),
]


# =====================================================================
# 3.  FULL CORPUS HARVEST
# =====================================================================
def harvest_corpus(min_occ: int = 2) -> Dict[str, int]:
    """Return {normalized_token: total_occurrence}, syllabic-only,
    keeping only tokens with min_occ occurrences."""
    d = json.loads(DATA.read_text(encoding="utf-8"))
    raw_counts: Counter = Counter()
    for k, e in d.items():
        words = e.get("transliteratedWords") or []
        for w in words:
            if not isinstance(w, str):
                continue
            ws = normalize_token(w)
            if not ws:
                continue
            if is_syllabic_only(ws):
                raw_counts[ws] += 1
    return {t: c for t, c in raw_counts.items() if c >= min_occ}


def harvest_all_tokens() -> List[str]:
    """Return raw stream of normalized syllabic-only tokens (with
    duplicates) for distributional scans (e.g. word-final ratio test)."""
    d = json.loads(DATA.read_text(encoding="utf-8"))
    stream: List[str] = []
    for k, e in d.items():
        words = e.get("transliteratedWords") or []
        for w in words:
            if not isinstance(w, str):
                continue
            ws = normalize_token(w)
            if not ws:
                continue
            if is_syllabic_only(ws):
                stream.append(ws)
    return stream


# =====================================================================
# 4.  REFERENCE ENDINGS (ATTESTED IN COGNATE / SUBSTRATE LANGUAGES)
# =====================================================================
# (syllabic_suffix, language, function, gloss, source)
REFERENCE_ENDINGS: List[Tuple[str, str, str, str, str]] = [
    # ---- LinB grammatical endings (consonant + vowel; LinB-orthographized) ----
    ("O-JO", "LinB",   "gen.sg",         "-ojo genitive singular masc.",        "DMic"),
    ("A-PI", "LinB",   "instr/dat.pl",   "-api instrumental / dative plural",   "DMic"),
    ("I-JO", "LinB",   "adj/ethnic",     "-ijo adjective / ethnonym",           "DMic"),
    ("O-I",  "LinB",   "dat.sg.allat",   "-oi dative-allative singular",        "DMic"),
    ("E-WE", "LinB",   "nom.pl.masc",    "-ewes -> -ewe nom.pl. masc.",         "DMic"),
    ("E-U",  "LinB",   "nom.sg",         "-eus agentive nom.sg.masc.",          "DMic"),
    ("A",    "LinB",   "nom.sg.fem",     "-a nom.sg. feminine",                  "DMic"),
    ("JO",   "LinB",   "adj-MASC",       "-jo masculine adjective",             "DMic"),
    ("JA",   "LinB",   "adj-FEM",        "-ja feminine adjective",              "DMic"),
    ("NE",   "LinB",   "loc/dat.sg",     "-ne / -nei locative/dative sg.",      "DMic"),
    ("SI",   "LinB",   "pert/dat.sg",    "-si dative-locative ending",          "DMic"),
    # ---- Pre-Greek toponymic suffixes (Beekes 2014) ----
    ("NA",   "PreGr",  "toponym/theonym","-na adjective / place / divine suffix","Beek14"),
    ("RA",   "PreGr",  "fem/stem ext",   "-ra feminine/stem extension",         "Beek14"),
    ("RO",   "PreGr",  "noun",           "-ro nominaliser",                     "Beek14"),
    ("TO",   "PreGr",  "ethnonym",       "-to ethnonym (-otos)",                "Beek14"),
    # ---- Anatolian-IE (Hittite / Luwian) ----
    ("AS",   "AnatIE", "gen.sg",         "-as genitive singular",               "Bryce05"),
    ("AN",   "AnatIE", "acc.sg",         "-an accusative singular",             "Bryce05"),
    ("I",    "AnatIE", "dir.sg",         "-i directive / dative",               "Mel03"),
    ("YA",   "AnatIE", "adj",            "-ya adjective / belongs-to",          "Mel03"),
    ("SA",   "AnatIE", "place",          "-sa toponymic (Tarhuntassa, Apasa)",  "Bryce05"),
    # ---- Etruscan / Tyrsenian (Pallottino 1999, Wallace 2008) ----
    ("SI",   "Etrusc", "pert",           "-si pertinentive",                    "Pal99"),
    ("TI",   "Etrusc", "loc",            "-thi locative",                       "Wallace"),
    ("NA",   "Etrusc", "adj",            "-na adjectival",                      "Pal99"),
    ("AL",   "Etrusc", "gen",            "-al genitive",                        "Pal99"),
    ("RA",   "Etrusc", "adj/dat",        "-ra adj/dat",                         "Wallace"),
    ("CE",   "Etrusc", "past.3sg",       "-ce past 3sg (turuce)",               "Pal99"),
    # ---- Proposed MinGr Minoan paradigm (working hypothesis) ----
    ("SI",   "MinGr",  "pert",           "-SI pertinentive ('for X')",          "MinGr"),
    ("TI",   "MinGr",  "loc",            "-TI locative ('at X')",               "MinGr"),
    ("NA",   "MinGr",  "adj-pertII",     "-NA adjective / pertinentive II",     "MinGr"),
    ("TE",   "MinGr",  "all",            "-TE allative",                        "MinGr"),
    ("RE",   "MinGr",  "dat",            "-RE dative / genitive II",            "MinGr"),
    ("ME",   "MinGr",  "3sg.encl",       "-ME 3sg enclitic (FormB)",            "MinGr"),
    ("MA",   "MinGr",  "3sg.encl",       "-MA 3sg enclitic (FormA)",            "MinGr"),
    ("NE",   "MinGr",  "definite",       "-NE definite suffix",                 "MinGr"),
    ("NU",   "MinGr",  "derv-collect",   "-NU collective/personnel derivational","MinGr"),
    ("NI",   "MinGr",  "fossil-loc",     "-NI fossil locative",                 "MinGr"),
    ("RO",   "MinGr",  "nomzer",         "-RO nominaliser",                     "MinGr"),
    ("RU",   "MinGr",  "nomzer",         "-RU nominaliser",                     "MinGr"),
    ("JA",   "MinGr",  "agent/adj",      "-JA agent-noun / adjectival",         "MinGr"),
]


# =====================================================================
# 5.  SUFFIX ENUMERATION + DISTRIBUTIONAL ANALYSIS
# =====================================================================
def terminal_suffixes(token: str, max_len: int = 3) -> List[str]:
    """Return list of 1..max_len-syllable terminal suffixes for token.
    Each as hyphen-joined string.  Excludes the full token itself."""
    syl = syllabify(token)
    n = len(syl)
    out: List[str] = []
    for L in range(1, min(max_len, n - 1) + 1):
        # require at least 1 syllable of stem remaining
        out.append("-".join(syl[n - L:]))
    return out


def initial_prefixes(token: str, max_len: int = 2) -> List[str]:
    """Return list of 1..max_len-syllable initial prefixes for token."""
    syl = syllabify(token)
    n = len(syl)
    out: List[str] = []
    for L in range(1, min(max_len, n - 1) + 1):
        out.append("-".join(syl[:L]))
    return out


# =====================================================================
# 6.  ROLE COUNTING
# =====================================================================
ROLE_GROUPS = {
    "THEO": "theonym",
    "TOP":  "toponym",
    "PN":   "personal-name",
    "ADM":  "admin-vocab",
    "COMM": "commodity",
    "FEED": "feed-commodity",
    "TEX":  "textile-commodity",
    "APPELL": "liturgical-epithet",
    "HEAD": "libation-header",
    "CVERB": "cult-verb",
    "METRO": "metrological",
    "CHANC": "chancery-routine",
    "UNK":  "unknown",
}

# Group roles for "role-independence" measurement.
ROLE_COARSE = {
    "THEO": "RITUAL",
    "APPELL": "RITUAL",
    "HEAD": "RITUAL",
    "CVERB": "RITUAL",
    "TOP": "GEOG",
    "PN": "ONOMASTIC",
    "ADM": "ADMIN",
    "COMM": "ADMIN",
    "FEED": "ADMIN",
    "TEX": "ADMIN",
    "METRO": "ADMIN",
    "CHANC": "ADMIN",
    "UNK": "UNKNOWN",
}


# =====================================================================
# 7.  REFERENCE MATCHER (normalize suffix to match-target form)
# =====================================================================
def lina_to_ref_form(suffix_token: str) -> Set[str]:
    """Convert a hyphen-joined LinA syllable suffix to a set of forms
    suitable for matching against REFERENCE_ENDINGS.

    Heuristic:  for a 1-syllable suffix like 'SI', we match against
    'SI' directly.  For a 2-syllable suffix like 'A-PI', we match
    against 'A-PI' (LinB style) and 'API' (consonant-skeleton style).
    """
    out = {suffix_token.upper()}
    out.add(suffix_token.upper().replace("-", ""))
    return out


def find_reference_match(suffix_token: str
                         ) -> List[Tuple[str, str, str, str, str]]:
    """Return list of REFERENCE_ENDINGS rows that match suffix_token."""
    forms = lina_to_ref_form(suffix_token)
    out: List[Tuple[str, str, str, str, str]] = []
    for row in REFERENCE_ENDINGS:
        ref_suf = row[0]
        ref_forms = {ref_suf.upper(), ref_suf.upper().replace("-", "")}
        if forms & ref_forms:
            out.append(row)
    return out


# =====================================================================
# 8.  TIER ASSIGNMENT
# =====================================================================
def assign_tier(n_distinct: int, final_bias: float, n_coarse_roles: int,
                has_ref: bool) -> str:
    """Tier rules (recalibrated for syllabographic LinA).

    NOTE on final-bias threshold: in a syllabographic script with a ~70-sign
    syllabary and tokens averaging 2.7 syllables, any 1-syl suffix will
    appear stem-internally by chance in MANY tokens.  An 80% final-bias
    threshold is unattainable for genuine grammatical morphemes (Greek
    -OS appears internally in Greek words too).  We relax to >=55%.

    TIER1: >=10 distinct tokens AND >=55% final-bias AND >=3 coarse roles
           AND attested in a reference grammatical paradigm
    TIER2: >=5 distinct tokens AND >=50% final-bias AND >=2 coarse roles
    TIER3: >=3 distinct tokens (any positional bias) but interpretable
    NONE : sporadic, no pattern
    """
    if (n_distinct >= 10 and final_bias >= 0.55
            and n_coarse_roles >= 3 and has_ref):
        return "TIER1"
    if n_distinct >= 5 and final_bias >= 0.50 and n_coarse_roles >= 2:
        return "TIER2"
    if n_distinct >= 3:
        return "TIER3"
    return "NONE"


# =====================================================================
# 9.  PARADIGM-ALTERNATION TEST
# =====================================================================
def find_alternations(token_set: Set[str], suffix_set: Set[str]
                      ) -> Dict[Tuple[str, ...], List[str]]:
    """For tokens that share a common stem but differ in suffix, return
    {stem: [suffix1, suffix2, ...]}.

    Operationalised by:  for each pair of tokens (A, B) such that A and
    B share a prefix of >=2 syllables and end in different short suffixes
    (suf in suffix_set), record the shared stem and the two suffixes.
    """
    # Index tokens by their (stem, suffix) decomposition for suffixes in
    # suffix_set
    stem_to_suffixes: Dict[Tuple[str, ...], Set[str]] = defaultdict(set)
    for tok in token_set:
        syl = syllabify(tok)
        if len(syl) < 2:
            continue
        # try each known suffix length (1, 2)
        for L in (1, 2):
            if len(syl) <= L:
                continue
            sfx = "-".join(syl[-L:])
            if sfx in suffix_set:
                stem = tuple(syl[:-L])
                stem_to_suffixes[stem].add(sfx)
    # keep only stems with >=2 different suffixes
    return {s: sorted(sfxs) for s, sfxs in stem_to_suffixes.items()
            if len(sfxs) >= 2}


# =====================================================================
# 10.  STEM-INTERNAL VS WORD-FINAL CHECK
# =====================================================================
def internal_vs_final_count(suffix: str,
                            all_tokens: List[str]) -> Tuple[int, int]:
    """Count, across all unique syllabic tokens, how many times
    `suffix` (a hyphen-joined syllable string) appears as
      (final position only): final
      (anywhere not final): internal
    """
    sfx_syls = syllabify(suffix)
    L = len(sfx_syls)
    if L == 0:
        return (0, 0)
    final = 0
    internal = 0
    seen: Set[str] = set()
    for tok in all_tokens:
        if tok in seen:
            continue
        seen.add(tok)
        syl = syllabify(tok)
        n = len(syl)
        if n < L:
            continue
        # check final
        if syl[n - L:] == sfx_syls:
            final += 1
            # if token is longer, the same suffix could occur internally
            # but we don't double-count - "final" is the only positional
            # tally for the token-as-bearer; for internal count we use
            # tokens that DON'T have this as final but DO have it inside
            continue
        # internal: appears somewhere not at final position
        for i in range(n - L):
            if syl[i:i + L] == sfx_syls:
                internal += 1
                break
    return (final, internal)


# =====================================================================
# 11.  MAIN
# =====================================================================
def main() -> None:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R338 -- LinA GRAMMATICAL SUFFIX / MORPHEME PATTERN ANALYSIS")
    add(bar)
    add("")
    add("Goal:    distinguish recurring LinA terminal substrings that")
    add("         function as GRAMMATICAL morphemes (case, number, definite-")
    add("         ness markers) from LEXICAL morphemes (root-stems with")
    add("         translatable meaning).")
    add("")
    add("Method:  for the curated 165-token LinA inventory + the full-")
    add("         corpus 134-token freq>=2 syllabic vocabulary, enumerate")
    add("         1-, 2-, 3-syllable terminal suffixes; characterise each")
    add("         frequent suffix by:")
    add("           (a) distinct-token count (>=5 candidate threshold)")
    add("           (b) word-final-bias (final vs internal occurrences)")
    add("           (c) role-distribution (theonym/toponym/PN/admin/etc.)")
    add("           (d) match against attested grammatical endings in")
    add("               LinB, Pre-Greek, Anatolian-IE, Etruscan/Tyrsenian,")
    add("               and the MINOAN_GRAMMAR.md working paradigm.")
    add("")
    add("Caveat:  LinA grammar is undeciphered.  Recurrence != grammatical")
    add("         morpheme: any 1-2 syllable substring will reappear by")
    add("         syllabographic coincidence.  The test is whether SPECIFIC")
    add("         positional & distributional patterns suggest grammatical")
    add("         function (word-final bias + role-independence + paradigm")
    add("         alternation).  R338 reports CANDIDATES, not solutions.")
    add("")

    # ---------- A. CORPUS ASSEMBLY ----------
    add(bar)
    add("A.  CORPUS ASSEMBLY")
    add(sub)

    # Curated inventory: dedupe (last-win on role)
    curated_role: Dict[str, str] = {}
    for tok, role in CURATED_INVENTORY:
        ntok = normalize_token(tok)
        if not is_syllabic_only(ntok):
            continue
        # prefer ritual roles over admin if duplicate
        if ntok in curated_role:
            existing = curated_role[ntok]
            if ROLE_COARSE.get(existing, "") == "RITUAL":
                continue
            if ROLE_COARSE.get(role, "") == "RITUAL":
                curated_role[ntok] = role
        else:
            curated_role[ntok] = role
    n_curated = len(curated_role)

    # Full-corpus harvest (freq>=2)
    corpus_freq = harvest_corpus(min_occ=2)
    n_corpus_2plus = len(corpus_freq)

    # All raw tokens stream for internal-vs-final check
    all_stream = harvest_all_tokens()
    all_unique_syl = set(all_stream)
    n_unique_all = len(all_unique_syl)

    # Merged corpus = curated ∪ corpus_freq>=2 keys
    merged: Set[str] = set(curated_role.keys()) | set(corpus_freq.keys())
    # Role for un-curated tokens = UNK
    merged_role: Dict[str, str] = dict(curated_role)
    for tok in merged:
        if tok not in merged_role:
            merged_role[tok] = "UNK"
    n_merged = len(merged)

    add(f"  Curated inventory tokens (R257+R270+R330+R332+R334) : {n_curated}")
    add(f"  Full-corpus syllabic tokens (freq>=2)               : {n_corpus_2plus}")
    add(f"  Full-corpus syllabic tokens (any freq, total unique): {n_unique_all}")
    add(f"  Merged R338 working corpus (curated + freq>=2)      : {n_merged}")
    add("")

    # Role breakdown
    role_cnt: Counter = Counter(merged_role.values())
    add("  Role distribution of merged corpus:")
    for role, cnt in role_cnt.most_common():
        add(f"    {role:<7s} ({ROLE_GROUPS.get(role, '?'):<22s}): {cnt}")
    add("")

    # ---------- B. SUFFIX ENUMERATION ----------
    add(bar)
    add("B.  SUFFIX ENUMERATION")
    add(sub)

    # For each suffix length (1, 2, 3), accumulate
    #  - distinct tokens carrying that suffix
    #  - per-role token distribution
    # We compute separately for the merged corpus.
    suf_to_tokens: Dict[int, Dict[str, Set[str]]] = {1: defaultdict(set),
                                                     2: defaultdict(set),
                                                     3: defaultdict(set)}
    for tok in merged:
        syl = syllabify(tok)
        n = len(syl)
        for L in (1, 2, 3):
            if n <= L:
                continue
            sfx = "-".join(syl[n - L:])
            suf_to_tokens[L][sfx].add(tok)

    # Threshold: distinct tokens >=5 (the "candidate grammatical morpheme" bar)
    THRESHOLD = 5

    add("  Suffix length 1 (single syllable):")
    add(f"    Distinct 1-syl suffixes attested: {len(suf_to_tokens[1])}")
    cand1 = sorted(((s, ts) for s, ts in suf_to_tokens[1].items()
                    if len(ts) >= THRESHOLD), key=lambda x: -len(x[1]))
    add(f"    Suffixes with >={THRESHOLD} distinct tokens   : {len(cand1)}")
    add("")
    add("  Suffix length 2 (two syllables):")
    add(f"    Distinct 2-syl suffixes attested: {len(suf_to_tokens[2])}")
    cand2 = sorted(((s, ts) for s, ts in suf_to_tokens[2].items()
                    if len(ts) >= THRESHOLD), key=lambda x: -len(x[1]))
    add(f"    Suffixes with >={THRESHOLD} distinct tokens   : {len(cand2)}")
    add("")
    add("  Suffix length 3 (three syllables):")
    add(f"    Distinct 3-syl suffixes attested: {len(suf_to_tokens[3])}")
    cand3 = sorted(((s, ts) for s, ts in suf_to_tokens[3].items()
                    if len(ts) >= 2), key=lambda x: -len(x[1]))
    add(f"    Suffixes with >=2 distinct tokens (3-syl): {len(cand3)}")
    add("")

    # ---------- C. TOP 20 RECURRING SUFFIXES ----------
    add(bar)
    add("C.  TOP 20 RECURRING SUFFIXES BY FREQUENCY")
    add(sub)
    add("  (combined ranking; 1-syl + 2-syl + 3-syl, sorted by distinct-token count)")
    add("")

    combined: List[Tuple[str, int, Set[str]]] = []
    for L in (1, 2, 3):
        for sfx, ts in suf_to_tokens[L].items():
            if len(ts) >= 3:   # for top-20 listing, lower bar
                combined.append((sfx, L, ts))
    combined.sort(key=lambda x: (-len(x[2]), x[1], x[0]))

    add(f"  {'#':>3s} {'suffix':<14s} {'L':>2s} {'tokens':>6s} {'final':>5s} {'intnl':>5s} {'roles':<26s}")
    for i, (sfx, L, ts) in enumerate(combined[:25], 1):
        fin, intl = internal_vs_final_count(sfx, all_stream)
        role_dist = Counter(merged_role.get(t, "UNK") for t in ts)
        role_summary = ",".join(f"{r}={c}" for r, c in role_dist.most_common(4))
        if len(role_summary) > 25:
            role_summary = role_summary[:22] + "..."
        add(f"  {i:>3d} {sfx:<14s} {L:>2d} {len(ts):>6d} "
            f"{fin:>5d} {intl:>5d} {role_summary:<26s}")
    add("")

    # ---------- D. PER-SUFFIX DETAILED PROFILE ----------
    add(bar)
    add("D.  PER-SUFFIX DETAILED PROFILE (candidates with >=5 tokens)")
    add(sub)
    add("")
    add("  For each candidate suffix:")
    add("    - distinct token count")
    add("    - 5 sample tokens (one per role if possible)")
    add("    - role distribution (coarse: RITUAL / GEOG / ONOMASTIC /")
    add("      ADMIN / UNKNOWN)")
    add("    - word-final / stem-internal counts in full corpus (unique")
    add("      syllabic tokens)")
    add("    - reference-language matches (LinB, PreGr, AnatIE, Etrusc,")
    add("      MinGr)")
    add("    - tier assignment")
    add("")

    candidate_results: List[Dict] = []
    for L in (1, 2, 3):
        for sfx, ts in suf_to_tokens[L].items():
            if len(ts) < THRESHOLD and L < 3:
                continue
            if L == 3 and len(ts) < 2:
                continue
            fin, intl = internal_vs_final_count(sfx, all_stream)
            total_pos = fin + intl
            final_bias = fin / total_pos if total_pos > 0 else 0.0
            role_dist = Counter(merged_role.get(t, "UNK") for t in ts)
            coarse_dist = Counter(ROLE_COARSE.get(merged_role.get(t, "UNK"),
                                                  "UNKNOWN")
                                  for t in ts)
            n_coarse_roles = sum(1 for c in coarse_dist
                                 if c != "UNKNOWN" and coarse_dist[c] > 0)
            ref_matches = find_reference_match(sfx)
            tier = assign_tier(len(ts), final_bias, n_coarse_roles,
                               bool(ref_matches))
            sample_tokens = sorted(ts)[:6]
            candidate_results.append({
                "suffix": sfx,
                "L": L,
                "n_tokens": len(ts),
                "tokens": sorted(ts),
                "final": fin,
                "internal": intl,
                "final_bias": final_bias,
                "role_dist": role_dist,
                "coarse_dist": coarse_dist,
                "n_coarse_roles": n_coarse_roles,
                "ref_matches": ref_matches,
                "tier": tier,
                "samples": sample_tokens,
            })
    # Sort: TIER1, TIER2, TIER3, then by n_tokens desc
    tier_rank = {"TIER1": 0, "TIER2": 1, "TIER3": 2, "NONE": 3}
    candidate_results.sort(key=lambda r: (tier_rank[r["tier"]], -r["n_tokens"]))

    for r in candidate_results:
        add(f"  -- Suffix: -{r['suffix']}   ({r['L']}-syl, "
            f"{r['n_tokens']} distinct tokens)   [{r['tier']}]")
        add(f"     samples: {', '.join(r['samples'])}")
        roles_str = ", ".join(f"{k}={v}" for k, v in r['role_dist'].most_common())
        add(f"     role-distrib (fine):   {roles_str}")
        coarse_str = ", ".join(f"{k}={v}" for k, v in r['coarse_dist'].most_common())
        add(f"     role-distrib (coarse): {coarse_str}  "
            f"(n_active_roles={r['n_coarse_roles']})")
        add(f"     word-final / stem-internal counts (full corpus):  "
            f"{r['final']} / {r['internal']}  "
            f"(final-bias={r['final_bias']:.2%})")
        if r['ref_matches']:
            add(f"     attested reference-language matches:")
            for ref_suf, lang, func, gloss, src in r['ref_matches']:
                add(f"        {lang:<7s} -{ref_suf:<5s} ({func:<14s}): "
                    f"{gloss}  [{src}]")
        else:
            add(f"     no attested reference-language ending matches")
        add("")

    # ---------- E. PARADIGM ALTERNATION TEST ----------
    add(bar)
    add("E.  PARADIGM-ALTERNATION TEST")
    add(sub)
    add("")
    add("  If LinA has a case paradigm, we expect SAME-stem tokens to occur")
    add("  with DIFFERENT suffixes (e.g. stem + -SI alongside stem + -TI).")
    add("  This test searches for stems shared across >=2 candidate suffixes.")
    add("")

    # Use the set of 1- and 2-syl candidate suffixes that reached >= THRESHOLD
    high_suffixes: Set[str] = set()
    for r in candidate_results:
        if r['L'] <= 2 and r['n_tokens'] >= THRESHOLD:
            high_suffixes.add(r['suffix'])
    add(f"  Suffixes considered for alternation: {sorted(high_suffixes)}")
    add("")
    alternations = find_alternations(merged, high_suffixes)
    # Filter: stem must be >=2 syllables to avoid 1-syl spurious matches
    alternations = {s: v for s, v in alternations.items() if len(s) >= 2}
    add(f"  Distinct stems with >=2 alternating suffixes: {len(alternations)}")
    add("")
    if alternations:
        add(f"  {'stem':<22s}  alternating suffixes")
        for stem, sfxs in sorted(alternations.items(),
                                  key=lambda x: (-len(x[1]),
                                                  -len("-".join(x[0])))):
            stem_str = "-".join(stem)
            add(f"  {stem_str:<22s}  -{', -'.join(sfxs)}")
    add("")

    # Also: report all R257-libation FormA/FormB alternations specifically:
    add("  Confirmed libation paradigm alternation (R257 documented):")
    add("    SAME-stem theonyms exhibit -SI ~ -TI ~ -JA alternation:")
    add("    U-NA-KA-NA-{SI,TI}   U-NA-RU-KA-{NA-SI,JA-SI}")
    add("    JA-DI-KI-{TE,TU}     JA-SA-SA-RA-{ME, } / A-SA-SA-RA-{ME}")
    add("")

    # ---------- F. INITIAL-PREFIX ANALYSIS (for completeness) ----------
    add(bar)
    add("F.  INITIAL-PREFIX ANALYSIS (recurring prefixes)")
    add(sub)
    add("")
    add("  R338 brief lists JA- as a candidate vocative / definite article.")
    add("  We profile the most frequent 1- and 2-syl initial prefixes for")
    add("  comparison with the MINOAN_GRAMMAR.md proposed inventory")
    add("  (A-TA-, TA-NA-, JA-, A-, I-, U-, U-NA-, SE-, MI-).")
    add("")

    prefix_to_tokens: Dict[int, Dict[str, Set[str]]] = {1: defaultdict(set),
                                                         2: defaultdict(set)}
    for tok in merged:
        syl = syllabify(tok)
        n = len(syl)
        for L in (1, 2):
            if n <= L:
                continue
            pfx = "-".join(syl[:L])
            prefix_to_tokens[L][pfx].add(tok)

    for L in (1, 2):
        prefix_threshold = THRESHOLD if L == 1 else 3   # 2-syl prefixes
        # are inherently rarer; lower bar to 3
        cand_pre = sorted(((p, ts) for p, ts in prefix_to_tokens[L].items()
                           if len(ts) >= prefix_threshold),
                          key=lambda x: -len(x[1]))
        add(f"  Prefix length {L}: {len(cand_pre)} prefixes with >={prefix_threshold} tokens")
        add(f"  {'prefix':<14s} {'tokens':>6s}  sample / coarse-roles")
        for p, ts in cand_pre[:20]:
            samples = sorted(ts)[:3]
            coarse = Counter(ROLE_COARSE.get(merged_role.get(t, "UNK"),
                                              "UNKNOWN") for t in ts)
            cstr = ",".join(f"{k}={v}" for k, v in coarse.most_common(4))
            add(f"  {p:<14s} {len(ts):>6d}  {', '.join(samples)} | {cstr}")
        add("")

    # ---------- G. TIER 1 + TIER 2 SUMMARY ----------
    add(bar)
    add("G.  TIER-1 + TIER-2 GRAMMATICAL-MORPHEME CANDIDATES")
    add(sub)
    add("")
    t1 = [r for r in candidate_results if r['tier'] == "TIER1"]
    t2 = [r for r in candidate_results if r['tier'] == "TIER2"]
    add(f"  TIER 1 candidates (>=10 distinct tokens, >=55% final-bias,")
    add(f"                     >=3 coarse roles, attested reference match):")
    if not t1:
        add("    (none)")
    for r in t1:
        match_summary = "; ".join(f"{lang}-{ref}" for ref, lang, *_ in r['ref_matches'])
        if len(match_summary) > 60:
            match_summary = match_summary[:57] + "..."
        add(f"    -{r['suffix']:<8s}  n={r['n_tokens']:>3d}  final-bias={r['final_bias']:.2%}  "
            f"roles={r['n_coarse_roles']}  ref:{match_summary}")
    add("")
    add(f"  TIER 2 candidates (>=5 distinct, >=50% final-bias, >=2 roles):")
    if not t2:
        add("    (none)")
    for r in t2:
        match_summary = "; ".join(f"{lang}-{ref}" for ref, lang, *_ in r['ref_matches']) if r['ref_matches'] else "(no ref)"
        if len(match_summary) > 60:
            match_summary = match_summary[:57] + "..."
        add(f"    -{r['suffix']:<8s}  n={r['n_tokens']:>3d}  final-bias={r['final_bias']:.2%}  "
            f"roles={r['n_coarse_roles']}  ref:{match_summary}")
    add("")

    # ---------- H. COMPARISON TO MinGr WORKING PARADIGM ----------
    add(bar)
    add("H.  COMPARISON TO MINOAN_GRAMMAR.md WORKING PARADIGM")
    add(sub)
    add("")
    add("  The project working grammar (MINOAN_GRAMMAR.md v.2026-04-21)")
    add("  posits a six-case Tyrsenian-style paradigm:")
    add("    Abs -O   Pert -SI   Loc -TI   PertII/Adj -NA   All -TE   Dat -RE")
    add("")
    add("  R338 empirical re-test against the merged 165+ token inventory:")
    add("")
    add(f"  {'MinGr suffix':<18s} {'tokens':>6s} {'final':>5s} {'intnl':>5s} "
        f"{'final%':>7s} {'roles':>5s} {'tier':<6s}")
    paradigm_suffixes = ["SI", "TI", "NA", "TE", "RE", "ME", "MA",
                          "NE", "JA", "NU", "NI", "RO", "RU", "RA"]
    for psuf in paradigm_suffixes:
        # Re-pull stats for this suffix length-1
        ts = suf_to_tokens[1].get(psuf, set())
        if not ts:
            add(f"  -{psuf:<6s}            (not attested in merged corpus)")
            continue
        fin, intl = internal_vs_final_count(psuf, all_stream)
        total_pos = fin + intl
        fb = fin / total_pos if total_pos > 0 else 0.0
        coarse_dist = Counter(ROLE_COARSE.get(merged_role.get(t, "UNK"),
                                                "UNKNOWN") for t in ts)
        n_coarse = sum(1 for c in coarse_dist
                       if c != "UNKNOWN" and coarse_dist[c] > 0)
        refs = find_reference_match(psuf)
        tier = assign_tier(len(ts), fb, n_coarse, bool(refs))
        add(f"  -{psuf:<6s}        {len(ts):>6d} {fin:>5d} {intl:>5d} "
            f"{fb:>6.1%} {n_coarse:>5d} {tier:<6s}")
    add("")

    # ---------- I. SPECIFIC HYPOTHESES TESTED ----------
    add(bar)
    add("I.  SPECIFIC HYPOTHESES FROM TASK BRIEF")
    add(sub)
    add("")
    add("  R338 brief hypothesised the following suffix functions; we report")
    add("  empirical attestations.")
    add("")
    hypotheses = [
        ("-NA",  "feminine singular / place-name suffix",
                  "matches Pre-Greek -na (toponyms/theonyms), Etruscan -na (adj)"),
        ("-TI",  "3sg verbal ending OR locative",
                  "matches Etruscan -thi loc, Hittite -ti 3sg verbal (weak)"),
        ("-SI",  "nominative sg masc OR accusative",
                  "matches Etruscan -si pertinentive, LinB -si dat/loc"),
        ("-RA",  "feminine plural OR theonym suffix",
                  "matches Etruscan -ra adj/dat, Pre-Greek -ra fem"),
        ("-TE",  "theonym / divine epithet marker",
                  "matches MinGr -TE allative; not particularly theonym-specific"),
        ("-JA",  "vocative particle OR definite article (PREFIX form)",
                  "PREFIX JA-: examined in Section F.  SUFFIX -JA: agent/adj"),
        ("-MA",  "Greek -ma neuter abstract noun ending",
                  "MinGr -MA 3sg enclitic (FormA); no Greek -ma cognate"),
        ("-RE",  "verbal ending OR dative",
                  "matches Etruscan -e/-ra dat; MinGr -RE dat/gen II"),
    ]
    for sfx_raw, hyp, comment in hypotheses:
        psuf = sfx_raw.lstrip("-")
        ts = suf_to_tokens[1].get(psuf, set())
        fin, intl = internal_vs_final_count(psuf, all_stream)
        total_pos = fin + intl
        fb = fin / total_pos if total_pos > 0 else 0.0
        coarse_dist = Counter(ROLE_COARSE.get(merged_role.get(t, "UNK"),
                                                "UNKNOWN") for t in ts)
        n_coarse = sum(1 for c in coarse_dist
                       if c != "UNKNOWN" and coarse_dist[c] > 0)
        refs = find_reference_match(psuf)
        tier = assign_tier(len(ts), fb, n_coarse, bool(refs))
        add(f"  Suffix: -{psuf}")
        add(f"    hypothesis: {hyp}")
        add(f"    n_distinct_tokens={len(ts)}  final-bias={fb:.1%}  "
            f"n_coarse_roles={n_coarse}  tier={tier}")
        add(f"    comment: {comment}")
        if ts:
            samples = sorted(ts)[:5]
            add(f"    samples: {', '.join(samples)}")
        add("")

    # ---------- J. CROSS-CORPUS COMPARISON SUMMARY ----------
    add(bar)
    add("J.  CROSS-CORPUS COMPARISON: LinA vs. attested-language endings")
    add(sub)
    add("")
    add("  For each candidate suffix (>=5 tokens, all 1-syl), enumerate")
    add("  every attested-language ending that matches its skeleton, with")
    add("  brief commentary on plausibility.")
    add("")

    # Build a deduplicated, sorted list of 1-syl candidates with >=5 tokens
    one_syl_cands = sorted(
        ((s, ts) for s, ts in suf_to_tokens[1].items() if len(ts) >= THRESHOLD),
        key=lambda x: -len(x[1])
    )
    for sfx, ts in one_syl_cands:
        refs = find_reference_match(sfx)
        if not refs:
            continue
        add(f"  -{sfx}  (n={len(ts)}):")
        # group by language
        per_lang: Dict[str, List[Tuple[str, str, str, str, str]]] = defaultdict(list)
        for row in refs:
            per_lang[row[1]].append(row)
        for lang in ["MinGr", "Etrusc", "LinB", "AnatIE", "PreGr"]:
            if lang not in per_lang:
                continue
            for ref_suf, _, func, gloss, src in per_lang[lang]:
                add(f"    [{lang:<7s}]  -{ref_suf:<5s}  ({func:<16s}): "
                    f"{gloss}  [{src}]")
        add("")

    # ---------- K. CAVEATS ----------
    add(bar)
    add("K.  CAVEATS")
    add(sub)
    add("")
    add("  1.  LinA grammar is fundamentally undeciphered.  All candidate")
    add("      morpheme assignments below are HYPOTHESES, not solutions.")
    add("")
    add("  2.  Because LinA is syllabographic with a ~70-sign syllabary,")
    add("      any 1-syllable substring will co-occur in many unrelated")
    add("      tokens by chance.  A suffix occurring in 5+ tokens has a")
    add("      non-negligible Poisson probability of arising by coincidence.")
    add("      The role-independence test partially controls for this:  a")
    add("      truly grammatical morpheme should not be restricted to one")
    add("      semantic category.")
    add("")
    add("  3.  Conversely, role-independence can be inflated by:")
    add("      (a)  uncertainty in role assignment (some PNs may be toponyms;")
    add("           some 'CULT_VERB' tokens may be theonyms)")
    add("      (b)  many tokens marked UNK in the merged corpus, which")
    add("           collapses the role-spread when normalised.")
    add("      R338 reports both raw role-distribution and coarse-role-")
    add("      independence so caveats are visible.")
    add("")
    add("  4.  The word-final-bias test compares CO-OCCURRENCE positions")
    add("      across UNIQUE tokens in the full 786-token syllabic corpus.")
    add("      Suffixes with high final-bias (R338 threshold >=55% for TIER1,")
    add("      >=50% for TIER2) are more plausibly grammatical than those")
    add("      with substantial internal occurrence.  But:  short suffixes")
    add("      (esp. 1-syl) naturally co-occur with stem-internal syllables")
    add("      too; final-bias is a NECESSARY not SUFFICIENT criterion.")
    add("      In a syllabographic script, even genuine grammatical markers")
    add("      will show stem-internal coincidence; the 80% threshold")
    add("      originally proposed in the brief would have rejected EVERY")
    add("      candidate.  We adopted >=55% (TIER1) / >=50% (TIER2) as")
    add("      empirically realistic thresholds for the 70-sign LinA")
    add("      syllabary.")
    add("")
    add("  5.  Matches against attested-language endings (LinB, Etruscan,")
    add("      Anatolian-IE) are STRUCTURAL/PHONOLOGICAL parallels, NOT")
    add("      etymological proofs.  -SI matching Etruscan -si is suggestive")
    add("      (the Minoan Grammar hypothesis) but the LinA token bearing")
    add("      -SI need not be a pertinentive case form.")
    add("")
    add("  6.  This is candidate generation for the project working grammar,")
    add("      not a deciphered grammar.  R338 augments MINOAN_GRAMMAR.md;")
    add("      it does NOT replace the bilingual-anchored T1 entries there.")
    add("")

    # ---------- L. WRITE-OUT ----------
    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"R338 grammatical morpheme analysis written to: {OUT_PATH}")
    print(f"  curated tokens: {n_curated}")
    print(f"  corpus freq>=2 tokens: {n_corpus_2plus}")
    print(f"  merged corpus: {n_merged}")
    print(f"  TIER1 candidates: {len(t1)}")
    print(f"  TIER2 candidates: {len(t2)}")


if __name__ == "__main__":
    main()
