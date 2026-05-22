#!/usr/bin/env python3
"""
R334 -- MORPHEME-LEVEL DECOMPOSITION OF LinA COMPOUND TOKENS
=============================================================

Goal
----
Prior candidate-hunting rounds (R328-R333) all matched WHOLE LinA tokens
against reference inventories.  But many LinA libation tokens are
TRANSPARENTLY COMPOUND:

  A-TA-I-WA-JA           (5 syllables; HEADER)
  JA-SA-SA-RA-ME         (5 syllables; THEONYM)
  I-PI-NA-MA             (4 syllables; HEADER)
  A-RE-PI-RE-NA          (5 syllables; APPELL)
  U-NA-KA-NA-SI          (5 syllables; THEONYM)
  JA-DI-KI-TE-DU-PU2-RE  (7 syllables; libation-formula compound)
  DI-RI-NA-DU-PU2-RE     (6 syllables; libation-formula compound)
  PA-TA-DA-DU-PU2-RE     (6 syllables; libation-formula compound)

R334 tests whether DECOMPOSITION yields additional translation candidates
that whole-token matching missed.  Two operational tests:

  T1  Recurrence test:  any non-trivial substring (>=2 syllables, >=3
      consonant skeleton) that appears in 2+ DISTINCT LinA tokens within
      the libation + admin token universe is a CANDIDATE MORPHEME.

  T2  Composition test:  if every part of a compound has an independent
      defensible translation candidate, propose a compositional reading.

  T3  Symmetric matcher test:  for each candidate morpheme, run R273
      symmetric matcher (min_skel_len=3) against five reference pools
      (Pre-Greek lexicon, LinB vocabulary, Greek pantheon, Anatolian-IE,
      Cretan dialect substrate per R306).

Critical honesty caveat
-----------------------
LinA has no attested word-division markers.  "Morpheme boundary"
identification is INTERPRETIVE.  A recurring substring might be:
  (a) a real morpheme (lexical or grammatical),
  (b) a syllabographic coincidence (homophonic sequence in different
      words, without etymological identity),
  (c) a partial-overlap artefact of two unrelated tokens.
R334 does NOT claim decisive morpheme identification; it reports
recurring substrings as CANDIDATE morphemes and offers translation
candidates for the strongest signals.

Method
------
Step 1.  Harvest token inventory.
         - LinA libation register (R257 + R331 augmented): 51 tokens
         - LinA admin register (R270 top 50 + extended)
         - Combine to ~100 unique tokens.

Step 2.  Enumerate substrings.
         For each token T = [s1, s2, ..., sN] with N >= 4 syllables,
         enumerate all contiguous substrings of length L where
         2 <= L <= N-1 (so excluding T itself).  For each substring,
         record skeleton.

Step 3.  Frequency-rank candidate morphemes.
         Keep substrings appearing in 2+ distinct tokens AND with
         skeleton length >= 3.

Step 4.  Per-morpheme translation candidate hunt.
         For each candidate morpheme, score skeleton match against:
           (a) Pre-Greek lexicon (Beekes 2010/2014 EDG + Furnee 1972)
           (b) LinB vocabulary (Aura Jorro DMic + Ventris-Chadwick)
           (c) Greek pantheon (canonical + Cretan-specific)
           (d) Anatolian-IE (R270/R273 Hittite + Luwian)
           (e) Cretan dialect substrate (R306 + Hesychius glosses)

Step 5.  Compound interpretation.
         For each high-frequency compound (>= 4 syllables), check whether
         it can be re-segmented into 2+ candidate morphemes.  Propose
         compositional reading.

Step 6.  Tier assignment for morpheme-level candidates.
         TIER 1 = STRONG skel match + lit support + appears in 2+ compounds
         TIER 2 = STRONG match + appears in 2+ compounds (no lit support)
                  OR PARTIAL + lit support + appears in 2+ compounds
         TIER 3 = PARTIAL only
         NONE   = no match

Output
------
  E:/OneDrive/Coding/LinA/analysis/r334_morpheme_decomposition_candidates_results.txt

Caveats reported in output:
  - Morpheme boundaries are interpretive (LinA undeciphered).
  - A substring appearing in 2+ tokens does NOT prove etymological
    morpheme identity.
  - LinA orthography contains *NNN ideograms inline with syllabic
    forms; we exclude tokens containing ideograms from substring
    enumeration to avoid mixing logographic + syllabographic counts.

Stdlib only.  Python 3.14.

Sources cited
-------------
Beek10  = Beekes, R.S.P. 2010. Etymological Dictionary of Greek. Brill.
Beek14  = Beekes, R.S.P. 2014. Pre-Greek: Phonology, Morphology, Lexicon.
Bur85   = Burkert, W. 1985. Greek Religion. Harvard.
DMic    = Aura Jorro, F. 1985-93. Diccionario Micenico.
VC73    = Ventris-Chadwick 1973. Documents in Mycenaean Greek.
Bryce05 = Bryce, T. 2005. The Kingdom of the Hittites.
Younger = J. Younger, https://people.ku.edu/~jyounger/LinearA/
Mel03   = Melchert, H.C. 2003. The Luwians.
Soy04   = Soysal, O. 2004. Hattischer Wortschatz.
Mayer80 = Mayer, W. 1980. Hurritisch-Hittische Religiose Lexikographie.
Hesy    = Hesychius of Alexandria, Lexicon (5th c. CE).
Furn72  = Furnee, E.J. 1972. Die wichtigsten konsonantischen Erscheinungen.
R257    = r257_lina_libation_interpretatio_test.py
R270    = r270_admin_tablets_substrate_signal.py
R273    = r273_stricter_floor_retest.py
R306    = R306 Cretan dialect substrate (referenced contextually)
R317    = r317_sound_correspondence_cognacy.py
R328-333 = whole-token candidate-hunt rounds preceding this morpheme-level
           decomposition.

Do NOT touch the 5 user-facing docs.  Do NOT commit.
"""
from __future__ import annotations

import json
import re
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
OUT_PATH = ROOT / "analysis" / "r334_morpheme_decomposition_candidates_results.txt"


# =====================================================================
# 1.  R273 SYMMETRIC SKELETON MATCHER  (lifted verbatim, min_len=3)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Consonant skeleton, R273/R329/R331 conventions."""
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
    """R273 symmetric matcher.  STRONG requires BOTH skeletons >= min_len."""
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
PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                 "SHARED-STEM", "DRIFT"}


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2,
            "DRIFT-LO": 1, "NONE": 0}.get(kind, 0)


def match_label(kind: str) -> str:
    if kind in STRONG_KINDS:
        return "STRONG"
    if kind in PARTIAL_KINDS:
        return "PARTIAL"
    return "NONE"


# =====================================================================
# 2.  LinA LIBATION + ADMIN TOKEN INVENTORY (R257 + R270/R273 + ext.)
# =====================================================================
# Format: token, register, role, attestation-note
# Tokens with '*NNN' ideograms or numerals are excluded from morpheme
# enumeration because mixing logographic and syllabographic strings
# would inflate spurious substring counts.
LINA_TOKEN_INVENTORY: List[Tuple[str, str, str, str]] = [
    # ===== LIBATION REGISTER =====
    # HEADER
    ("A-TA-I-WA-JA",     "LIB", "HEADER",  "primary libation-formula header"),
    ("A-TA-I-DE-KA",     "LIB", "HEADER",  "ZAZb3 variant header"),
    ("A-NA-TI-WA-JA",    "LIB", "HEADER",  "IOZa8 variant header"),
    ("JA-TA-I-U-JA",     "LIB", "HEADER",  "APZa1 Apodoulou header"),
    ("TA-NA-I-U-TI-NU",  "LIB", "HEADER",  "IOZa6 Iouktas header"),
    ("I-PI-NA-MA",       "LIB", "HEADER",  "header/ritual marker"),
    ("I-PI-NA-MI-NA",    "LIB", "HEADER",  "PKZa10/11 Palaikastro variant"),
    ("I-NA-JA-RE-TA",    "LIB", "HEADER",  "APZa1 second slot"),
    ("I-NA-JA-PA-QA",    "LIB", "HEADER",  "PKZa Palaikastro second slot"),
    # THEONYM
    ("JA-SA-SA-RA-ME",   "LIB", "THEONYM", "primary divine epithet"),
    ("A-SA-SA-RA-ME",    "LIB", "THEONYM", "initial-vowel variant"),
    ("SA-SA-RA-ME",      "LIB", "THEONYM", "short-form variant KHZc106"),
    ("JA-DI-KI-TE",      "LIB", "THEONYM", "Diktean cult"),
    ("JA-DI-KI-TU",      "LIB", "THEONYM", "vocative/locative variant IOZa2"),
    ("A-DI-KI-TE",       "LIB", "THEONYM", "initial-vowel variant PKZa12"),
    ("DA-MA-TE",         "LIB", "THEONYM", "Kythera KYZa2"),
    ("I-DA-MA-TE",       "LIB", "THEONYM", "Arkhalokhori ARZf1/f2 metal theonym"),
    ("TA-NA-I-TI",       "LIB", "THEONYM", "Psykhro PSZa2 variant"),
    ("U-NA-KA-NA-SI",    "LIB", "THEONYM", "recurring final slot"),
    ("U-NA-RU-KA-NA-SI", "LIB", "THEONYM", "IOZa16 variant"),
    ("U-NA-KA-NA-TI",    "LIB", "THEONYM", "PKZa11 variant"),
    ("U-NA-RU-KA-JA-SI", "LIB", "THEONYM", "PKZa12 variant"),
    ("SI-RU-TE",         "LIB", "THEONYM", "recurring final-slot ritual term"),
    # CULT_VERB
    ("DA-WA",            "LIB", "CULT_V",  "recurring verbal stem"),
    ("DU-WA-TO",         "LIB", "CULT_V",  "KNZa10 verbal slot"),
    ("DI-DI-KA-SE",      "LIB", "CULT_V",  "ZAZb3 verbal form"),
    ("RI-QE-TI",         "LIB", "CULT_V",  "Poros verbal stem"),
    ("WI-TE-JA-MU",      "LIB", "CULT_V",  "Platanos slot"),
    ("U-QE-TI",          "LIB", "CULT_V",  "Platanos slot"),
    ("PI-TE-RI",         "LIB", "CULT_V",  "Palaikastro slot"),
    ("A-KO-A-NE",        "LIB", "CULT_V",  "Palaikastro slot"),
    ("JA-PA-QA",         "LIB", "CULT_V",  "Palaikastro slot"),
    # APPELL / SANCTUARY
    ("DU-PU2-RE",        "LIB", "APPELL",  "recurring appell; 'temple/sanctuary'?"),
    ("PA-TA-DA-DU-PU2-RE","LIB", "APPELL", "compound: PA-TA-DA + DU-PU2-RE"),
    ("JA-DI-KI-TE-DU-PU2-RE", "LIB", "APPELL", "compound: JA-DI-KI-TE + DU-PU2-RE"),
    ("DI-RI-NA-DU-PU2-RE","LIB","APPELL",  "compound: DI-RI-NA + DU-PU2-RE"),
    ("DI-RI-NA",         "LIB", "APPELL",  "recurring appell; possible 'Driada'?"),
    ("A-RE-PI-RE-NA",    "LIB", "APPELL",  "Areprena; recurring appell"),
    ("PI-PI-NA",         "LIB", "APPELL",  "recurring appell"),
    ("PA3-NI-WI",        "LIB", "APPELL",  "Paniwi; recurring appell"),
    ("O-SU-QA-RE",       "LIB", "APPELL",  "Osuqare"),
    ("RI-SU-MA",         "LIB", "APPELL",  "Risuma"),
    ("KA-PO-RU",         "LIB", "APPELL",  "Kaporu"),
    ("RU-DI",            "LIB", "APPELL",  "Rudi"),
    ("TI-TI-KU",         "LIB", "APPELL",  "Titiku"),
    # Libation toponyms
    ("I-DA",             "LIB", "TOP",     "Mt Ida"),
    ("I-DA-A",           "LIB", "TOP",     "Mt Ida variant"),
    ("I-DA-MI",          "LIB", "TOP",     "Mt Ida + suffix"),
    ("SE-TO-I-JA",       "LIB", "TOP",     "Setoija toponym"),
    ("KU-PA-NU",         "LIB", "TOP",     "Kupanu (Kupanos PN?)"),
    ("KU-NI-SU",         "LIB", "TOP",     "Kunisu / emmer-wheat"),
    ("PA-I-TO",          "LIB", "TOP",     "Phaistos"),
    ("TU-RU-SA",         "LIB", "TOP",     "Tylissos / Turusa"),
    # ===== ADMIN REGISTER  (R270 top-50 verified, syllabic only) =====
    ("KU-RO",            "ADM", "CHANC",   "chancery total (Killen)"),
    ("KI-RO",            "ADM", "CHANC",   "chancery deficit (Killen)"),
    ("SA-RA2",           "ADM", "CHANC",   "chancery subtotal (Killen)"),
    ("ME-ZA",            "ADM", "METRO",   "greater (Younger; LinB me-zo)"),
    ("KU-NI-SU",         "ADM", "FEED",    "emmer wheat"),
    ("PA-I-TO",          "ADM", "TOP",     "Phaistos toponym"),
    ("SU-KI-RI-TA",      "ADM", "TOP",     "Sukirita toponym"),
    ("WI-NA-DU",         "ADM", "TOP",     "Winadu toponym"),
    ("I-DA",             "ADM", "TOP",     "Mt Ida"),
    ("DA-WA",            "ADM", "TOP",     "Dawo (LinB da-wo)"),
    ("SE-TO-I-JA",       "ADM", "TOP",     "Setoija"),
    ("DI-KI-TE",         "ADM", "TOP",     "Mt Dikte"),
    ("KU-PA3-NU",        "ADM", "TOP",     "Kupa-nu"),
    ("KI-RE-TA-NA",      "ADM", "FEED",    "barley-like"),
    ("KI-RE-TA2",        "ADM", "FEED",    "krithai = barley"),
    ("MA-DI",            "ADM", "PN/LIV",  "PN candidate; livestock"),
    ("MA-KA-RI-TE",      "ADM", "TOP/PN",  "Makarites/Makaritos"),
    ("DA-KU-SE-NE",      "ADM", "PN",      "Dakusene PN"),
    ("PA-JA-RE",         "ADM", "PN",      "Pajare PN"),
    ("DA-RE",            "ADM", "PN",      "Dare PN"),
    ("DI-NA-U",          "ADM", "ADM_V",   "Dinau admin term"),
    ("TE-TU",            "ADM", "ADM_V",   "Tetu admin term"),
    ("RE-ZA",            "ADM", "METRO",   "Reza measure"),
    ("PA-SE",            "ADM", "ADM_V",   "Pase admin term"),
    ("TA-TI",            "ADM", "ADM_V",   "Tati admin term"),
    ("KA-PA",            "ADM", "COMM",    "karpa = fruit"),
    ("SA-RU",             "ADM", "ADM_V",  "Saru frequent"),
    ("SA-SA-ME",         "ADM", "COMM",    "sesame"),
    ("MI-TA",            "ADM", "COMM",    "mint"),
    ("MI-NU-TE",         "ADM", "ADM_V",   "Minute frequent admin"),
    ("PA-DE",            "ADM", "ADM_V",   "Pade frequent admin"),
    ("DA-ME",            "ADM", "ADM_V",   "Dame frequent admin"),
    ("JE-DI",            "ADM", "ADM_V",   "Jedi frequent admin"),
    ("SI-DA-RE",         "ADM", "ADM_V",   "Sidare admin"),
    ("DA-RI-DA",         "ADM", "ADM_V",   "Darida admin"),
    ("MA-RU",            "ADM", "TEXTILE", "mallos = wool"),
    ("MA-RU-ME",         "ADM", "TEXTILE", "wool-derivative"),
    ("DI-DE-RU",         "ADM", "FEED",    "emmer wheat"),
    ("SI-TU",            "ADM", "COMM",    "sitos = wheat"),
    ("MA-NA",            "ADM", "ADM_V",   "Mana admin term"),
    ("TA-MI-NA",         "ADM", "ADM_V",   "Tamina admin"),
    ("TI-TI-KU",         "ADM", "PN",      "Titiku PN"),
    ("SA-RU-MA",         "ADM", "PN/EPI",  "Saruma; cf Sharruma"),
    ("PA-TA-NE",         "ADM", "TEXTILE", "linen (Schoep)"),
    ("KA-NA-KO",         "ADM", "COMM",    "saffron (Schoep)"),
    ("PI-TA-JA",         "ADM", "PN",      "Pitaja PN"),
    ("KA-SA-RU",         "ADM", "PN",      "Kasaru PN"),
    ("A-RA-NA-RE",       "ADM", "PN",      "Aranare 4-syl PN"),
    ("DA-WI-DA",         "ADM", "ADM_V",   "Dawida admin"),
]

# Token strings only (deduped while preserving order)
_seen: Set[str] = set()
LINA_TOKENS_UNIQUE: List[str] = []
LINA_TOKEN_META: Dict[str, Tuple[str, str, str]] = {}
for tok, reg, role, note in LINA_TOKEN_INVENTORY:
    if tok in _seen:
        # When a token appears in both LIB and ADM, prefer LIB
        if LINA_TOKEN_META[tok][0] == "LIB":
            continue
    _seen.add(tok)
    LINA_TOKENS_UNIQUE.append(tok)
    LINA_TOKEN_META[tok] = (reg, role, note)

# =====================================================================
# 3.  CORPUS FREQUENCY VERIFICATION
# =====================================================================
def harvest_corpus() -> Tuple[Counter, Counter, int]:
    """Return (all_token_counts, admin_token_counts, admin_tablet_count)."""
    d = json.loads(DATA.read_text(encoding="utf-8"))
    all_cnt: Counter = Counter()
    adm_cnt: Counter = Counter()
    tablet_count = 0
    for k, e in d.items():
        words = e.get("transliteratedWords") or []
        name = e.get("name", k) or k
        support = e.get("support", "") or ""
        is_admin_tablet = (
            (name.startswith("HT") or name.startswith("ZA")
             or name.startswith("GO"))
            and support == "Tablet"
            and "Z" not in name[2:])
        if is_admin_tablet:
            tablet_count += 1
        for w in words:
            if isinstance(w, str):
                ws = w.strip()
                if not ws:
                    continue
                all_cnt[ws] += 1
                if is_admin_tablet:
                    adm_cnt[ws] += 1
    return all_cnt, adm_cnt, tablet_count


# =====================================================================
# 4.  MORPHEME ENUMERATION
# =====================================================================
def syllabify(token: str) -> List[str]:
    """Split LinA token on hyphens into syllables.

    Handles subscript digits (e.g. PU2/PU₂, RA2/RA₂, PA3) by
    treating the entire syllable label (including the digit) as one unit.
    """
    parts = token.split("-")
    return [p for p in parts if p]


def is_syllabic_only(token: str) -> bool:
    """True if token contains only A-Z syllabographic labels + digits.

    Filters out tokens with '*' (ideograms), commas, etc.  Subscript and
    plain digits are allowed (PU2, RA2, PA3 etc.)."""
    if not token or "-" not in token:
        return False
    if any(c in token for c in "*+,/[](){}"):
        return False
    # Acceptable chars: A-Z 0-9 - and unicode digits/subscripts
    for c in token:
        if c.isalpha() and not c.isupper():
            return False
        if c.isdigit():
            continue
        if c == "-":
            continue
        if c.isalpha() and c.isupper():
            continue
        if '₀' <= c <= '₉':
            continue
        # any other char fails
        return False
    return True


def enumerate_substrings(token: str, min_len_syl: int = 2,
                         min_len_skel: int = 3
                         ) -> List[Tuple[str, str]]:
    """Yield (substring_token, substring_skel) for all contiguous
    sub-sequences of syllables in the token of length >= min_len_syl
    AND not the full token AND skeleton length >= min_len_skel.
    """
    syl = syllabify(token)
    n = len(syl)
    if n < min_len_syl + 1:
        # token must have at least min_len_syl + 1 syllables to have
        # any proper substring of size min_len_syl
        return []
    out: List[Tuple[str, str]] = []
    for i in range(n):
        for j in range(i + min_len_syl, n + 1):
            if (j - i) == n:
                # full token: skip
                continue
            sub_syl = syl[i:j]
            sub_tok = "-".join(sub_syl)
            sk = skeleton(sub_tok)
            if len(sk) >= min_len_skel:
                out.append((sub_tok, sk))
    return out


# =====================================================================
# 5.  REFERENCE INVENTORIES
# =====================================================================
# (label, gloss, source)
PRE_GREEK: List[Tuple[str, str, str]] = [
    ("ide",         "Mt Ide/Mt Ida (Cretan/Phrygian Pre-Greek)",   "Beek14"),
    ("ida",         "Mt Ida (Cretan)",                             "Beek14"),
    ("idaios",      "Idaios (Mt Ida-belonging)",                   "Beek14"),
    ("idaia",       "Mater Idaia (Mt Ida cult)",                   "Beek14"),
    ("wanassa",     "Lady (Pre-Greek; Cypro-Cretan epithet)",      "Hesy/Beek14"),
    ("wanax",       "Lord (Pre-Greek)",                            "Beek14"),
    ("anassa",      "Lady (anassa)",                               "Beek14"),
    ("anaks",       "Lord (anax)",                                 "Beek14"),
    ("pelagia",     "Pelagia (sea-epithet)",                       "Beek14"),
    ("daimon",      "daimon/spirit",                               "Beek14"),
    ("nymphe",      "nymphe (youth-goddess)",                      "Beek14"),
    ("pirsouli",    "Theran saffron-picking ritual",               "Marin96/Nik85"),
    ("krinos",      "krinos/lily (cult flora)",                    "Beek14"),
    ("baitulos",    "baitylos (sacred stone)",                     "Bur85"),
    ("ariadne",     "Ariadne (Cretan; ari- + adne)",               "Beek14"),
    ("britomartis", "Cretan goddess Britomartis",                  "Beek14"),
    ("diktynna",    "Cretan Mt Dikte huntress",                    "Beek14"),
    ("eileithyia",  "Cretan birth-goddess Eileithyia",             "Beek14"),
    ("talos",       "Cretan bronze giant Talos",                   "Beek14"),
    ("minos",       "Cretan judge-king Minos",                     "Beek14"),
    ("pasiphae",    "Cretan Pasiphae",                             "Beek14"),
    ("europe",      "Cretan Europe",                               "Beek14"),
    ("rhea",        "Rhea, mother of Zeus (Pre-Greek)",            "Beek14"),
    ("kourotrophos","child-nurturing goddess",                     "Bur85"),
    ("meter",       "mother-goddess",                              "Beek10"),
    ("mater",       "Doric mother",                                "Beek10"),
    ("hekatos",     "Hekatos (far-shooter epithet)",               "Beek10"),
    ("hekate",      "Hekate chthonic goddess",                     "Beek10"),
    ("hyakinthos",  "Hyakinthos (Pre-Greek youth)",                "Beek14"),
    ("kybele",      "Kybele/Kubaba",                               "Beek14"),
    ("kourete",     "Kouretes (cult-dancers)",                     "Beek14"),
    ("daktyloi",    "Daktyloi (Idaian smith-priests)",             "Bur85"),
    # SANCTUARY / DEPOSIT-PLACE vocabulary
    ("temenos",     "temenos (sacred precinct)",                   "Beek14"),
    ("naos",        "naos (temple/shrine)",                        "Beek10"),
    ("hieron",      "hieron (sanctuary)",                          "Beek10"),
    ("adyton",      "adyton (inner sanctuary)",                    "Beek10"),
    ("bomos",       "bomos (altar)",                               "Beek10"),
    ("megaron",     "megaron (hall)",                              "Beek10"),
    # Pre-Greek -na/-nna suffixes (recurring in theonyms)
    ("athena",      "Athena (Pre-Greek -na)",                      "Beek14"),
    ("pipituna",    "Pipituna (Cretan goddess)",                   "DMic/Hesy"),
    ("erinys",      "Erinys (Pre-Greek)",                          "Beek14"),
    # Topographic compounds
    ("akropolis",   "akropolis (height-citadel)",                  "Beek10"),
    # MOTHER / FATHER / KINSHIP roots
    ("ma",          "ma/mama (cross-linguistic mother root)",      "Beek10"),
    ("mama",        "mama (cross-linguistic mother)",              "Beek10"),
    # Cult roots
    ("hosie",       "hosie/holy",                                  "Beek10"),
]


GREEK_PANTHEON: List[Tuple[str, str, str]] = [
    ("zeus",       "Zeus",                                          "Beek10"),
    ("dios",       "Zeus genitive (Diwos)",                         "Beek10"),
    ("hera",       "Hera",                                          "Beek10"),
    ("athena",     "Athena",                                        "Beek14"),
    ("athana",     "LinB a-ta-na",                                  "DMic"),
    ("apollon",    "Apollon",                                       "Beek14"),
    ("artemis",    "Artemis",                                       "Beek14"),
    ("demeter",    "Demeter",                                       "Beek14"),
    ("damater",    "Damater (Doric)",                               "Beek14"),
    ("hestia",     "Hestia",                                        "Beek10"),
    ("poseidon",   "Poseidon",                                      "Beek10"),
    ("hermes",     "Hermes",                                        "Beek14"),
    ("aphrodite",  "Aphrodite",                                     "Beek14"),
    ("dionysos",   "Dionysos",                                      "Beek14"),
    ("potnia",     "Potnia (Lady)",                                 "DMic"),
    ("diktaios",   "Diktaios Zeus (LinB di-ka-ta-jo)",              "DMic"),
    ("paiawon",    "Paiawon (LinB pa-ja-wo-ne)",                    "DMic"),
    ("qerasia",    "Qerasia (LinB qe-ra-si-ja)",                    "DMic"),
    ("manasa",     "Manasa (LinB ma-na-sa)",                        "DMic"),
    ("asasara",    "Asasara (LinB a-sa-sa-ra)",                     "DMic"),
    ("erewutija",  "Erewutija (LinB e-re-u-ti-ja, Eleuthia)",       "DMic"),
    # Cretan
    ("velchanos",  "Cretan Zeus (Phaistos)",                        "Bur85"),
    ("velkanos",   "Velkanos variant",                              "Bur85"),
]


LINB_VOCAB: List[Tuple[str, str, str]] = [
    # LinB measure / chancery
    ("me-zo",        "greater (mezon)",                             "DMic"),
    ("me-u-jo",      "smaller (meion)",                             "DMic"),
    ("o-pe-ro",      "deficit (opheilos)",                          "DMic"),
    ("a-pu-do-si",   "delivery (apodosis)",                         "DMic"),
    ("te-le-ta",     "tribute (teletai)",                           "DMic"),
    # LinB commodities
    ("si-to",        "wheat (sitos)",                               "DMic"),
    ("ki-ri-ta",     "barley (krithai)",                            "DMic"),
    ("ka-po",        "fruit (karpos)",                              "DMic"),
    ("ka-na-ko",     "saffron",                                     "DMic"),
    ("sa-sa-ma",     "sesame",                                      "DMic"),
    ("mi-ta",        "mint",                                        "DMic"),
    ("e-ra-wo",      "olive oil",                                   "DMic"),
    ("ma-ri",        "wool (mallos)",                               "DMic"),
    # LinB theonyms / cult
    ("po-ti-ni-ja",  "Potnia (Lady)",                               "DMic"),
    ("di-ka-ta-jo",  "Diktaios Zeus",                               "DMic"),
    ("di-wo",        "Zeus (genitive Diwos)",                       "DMic"),
    ("a-ta-na",      "Athana (Athena)",                             "DMic"),
    ("e-re-u-ti-ja", "Eleuthia / birth goddess",                    "DMic"),
    ("pi-pi-tu-na",  "Pipituna (Cretan)",                           "DMic"),
    ("a-sa-sa-ra",   "Asasara",                                     "DMic"),
    ("pa-de",        "Pa-de (theonym)",                             "DMic"),
    ("pa-ja-wo-ne",  "Paiawon",                                     "DMic"),
    ("ma-na-sa",     "Manasa",                                      "DMic"),
    ("qe-ra-si-ja",  "Qerasia",                                     "DMic"),
    # LinB sanctuary / building
    ("te-me-no",     "temenos (sanctuary precinct)",                "DMic"),
    ("e-pi-ja",      "epi-(verbal preverb / on/at)",                "DMic"),
    ("wa-na-ka",     "wanax (king)",                                "DMic"),
    ("wa-na-sa",     "wanassa (queen/lady)",                        "DMic"),
    # LinB vessels (often serve as measure units)
    ("di-pa",        "depas/double-handled jar",                    "BEN08"),
    ("ku-pa-no",     "kupanos vase",                                "BEN08"),
    ("qe-to",        "pithos (very large pot)",                     "DMic"),
    # LinB toponyms (libation/cult)
    ("di-ka-ta",     "Mt Dikte",                                    "DMic"),
    ("i-da",         "Mt Ida",                                      "DMic"),
    ("pa-i-to",      "Phaistos",                                    "DMic"),
    ("da-wo",        "Dawo (toponym)",                              "DMic"),
    ("ku-ta-to",     "Kutato toponym",                              "DMic"),
    ("a-mi-ni-so",   "Amnisos",                                     "DMic"),
    # LinB cult verbs
    ("do-so",        "give/deliver (didomi)",                       "DMic"),
    ("e-ke",         "have/hold (echei)",                           "DMic"),
    ("a-ke",         "lead/bring (agei)",                           "DMic"),
    # LinB preverbs / suffixes (relevant for compound-segmentation)
    ("e-pi",         "epi- (on, upon)",                             "DMic"),
    ("a-pi",         "amphi- (around)",                             "DMic"),
    ("a-pu",         "apo- (from)",                                 "DMic"),
    ("e-ne",         "en- (in)",                                    "DMic"),
]


# Anatolian-IE inventory (R270/R273)
ANATOLIAN_IE: List[Tuple[str, str, str]] = [
    # storm-god names
    ("Tarhunzas",  "Luwian storm-god",                              "Haw00"),
    ("Tarhunt",    "CLuw storm-god",                                "Mel93"),
    ("Tarhunna",   "Hittite storm-god",                             "Bryce05"),
    ("Tarhuwant",  "Tarhunt variant",                               "Mel03"),
    ("Tarhuntassa","Storm-god place",                               "Mel03"),
    # mother / sun goddesses
    ("Hannahanna", "Hattic grandmother-goddess",                    "Soy04"),
    ("Hashshushar","Hattic mother-goddess",                         "Soy04"),
    ("Wurushemu",  "Hattic sun-goddess of Arinna",                  "Soy04"),
    ("Arinna",     "Hittite sun-goddess of Arinna",                 "Bryce05"),
    ("Inara",      "Hittite tutelary goddess",                      "Bryce05"),
    ("Kataha",     "Hattic queen-goddess",                          "Bryce05"),
    ("Hebat",      "Hurrian sun-goddess",                           "Mayer80"),
    ("Hipatu",     "Luwic Hebat",                                   "Mel03"),
    # smith / craft
    ("Sharruma",   "Hurro-Hittite storm-god",                       "Mayer80"),
    ("Sarruma",    "Sharruma variant",                              "Mayer80"),
    ("Kupapa",     "Luwian Karkamis mother",                        "Haw00"),
    ("Kubaba",     "Karkamis mother",                               "Haw00"),
    # Hittite admin / cult vocab
    ("labarna",    "King-title",                                    "Bryce05"),
    ("tabarna",    "King variant",                                  "Bryce05"),
    ("hassu",      "King (Hittite)",                                "Bryce05"),
    ("attas",      "father",                                        "Bryce05"),
    ("anna",       "mother",                                        "Bryce05"),
    ("anni",       "mother (Luwian)",                               "Mel03"),
    ("tati",       "father (Luwian)",                               "Mel03"),
    ("huwasi",     "Hittite cult-stone",                            "Bryce05"),
    ("hupita",     "Hittite priest",                                "Bryce05"),
    ("siwana",     "Luwian god (DEUS)",                             "Mel03"),
    ("istanu",     "sun-god",                                       "Bryce05"),
    ("massana",    "god (Luwian)",                                  "Mel03"),
    # toponym
    ("Karkisa",    "Hittite Karkesa",                               "Bryce05"),
    ("Apasa",      "Hittite Apasa (Ephesos)",                       "Bryce05"),
    ("Wilusa",     "Hittite Wilusa (Troy)",                         "Bryce05"),
    ("Ahhiyawa",   "Hittite Ahhiyawa",                              "Bryce05"),
    ("Adaniya",    "Hittite Adaniya (Adana)",                       "Bryce05"),
    # kinship
    ("nanna",      "moon-god (Sumerian; areal LBA)",                "Mayer80"),
    ("nani",       "Luwic younger-brother",                         "Mel03"),
    ("nimuwa",     "Luwic son",                                     "Mel03"),
    # 'temple' / 'house' / 'sanctuary'
    ("parna",      "Hittite house",                                 "Bryce05"),
    ("para",       "Luwic Para (forth/away)",                       "Mel03"),
    ("hesta",      "Hittite hesta-house",                           "Bryce05"),
    ("tarpalli",   "Hittite tarpalli (sacrifice)",                  "Bryce05"),
    ("KI.LAM",     "Hittite KI.LAM gate-house",                     "Bryce05"),
    ("hilanni",    "Luwic hilanni-portico",                         "Mel03"),
    ("malduwas",   "Hittite cult-festival",                         "Bryce05"),
    ("nuntarriyas","Hittite nuntarriya (running festival)",         "Bryce05"),
    ("antahsum",   "Hittite spring festival",                       "Bryce05"),
    # body / natural
    ("watar",      "water (Hittite)",                               "Bryce05"),
    ("nepis",      "sky (Hittite)",                                 "Bryce05"),
    ("kessar",     "hand (Hittite)",                                "Bryce05"),
    ("pata",       "foot (Hittite)",                                "Bryce05"),
]


# Cretan dialect substrate (Hesychius + R306 etc.)
CRETAN_SUBSTRATE: List[Tuple[str, str, str]] = [
    # Hesychius Cretan glosses (relevant fragments)
    ("dipira",     "diphera (Cretan Hesy gloss; double-skin)",      "Hesy"),
    ("durpu",      "Hesy gloss; cup/vessel",                        "Hesy"),
    ("durpos",     "Hesy gloss; cf. Cretan deipnon",                "Hesy"),
    ("doulike",    "Hesy gloss; slave-name",                        "Hesy"),
    ("drimys",     "drimys (Hesy: sharp; Cretan glossed)",          "Hesy"),
    # Cretan ritual / place words
    ("damiourgos", "damiourgos (Doric magistrate)",                 "Beek10"),
    ("dapanon",    "dapanon (Cretan: expense)",                     "Beek10"),
    ("tiriax",     "Hesy gloss; Cretan TRY-stem",                   "Hesy"),
    ("kosmos",     "kosmos (Cretan civic title)",                   "Beek10"),
    ("syngonia",   "syngonia (Cretan magistracy)",                  "Beek10"),
    ("apella",     "apella (Doric assembly)",                       "Beek10"),
    # Substrate -ina/-na in Cretan place-names
    ("pelichana",  "Cretan toponym (Beek14 -na)",                   "Beek14"),
    ("amarynthos", "Eretrian/Cretan -inthos suffix",                "Beek14"),
    ("herakleion", "Cretan Herakleion (-eion)",                     "Beek14"),
    ("knossos",    "Knossos (Pre-Greek -ssos)",                     "Beek14"),
    ("phaistos",   "Phaistos (Pre-Greek)",                          "Beek14"),
    ("amnisos",    "Amnisos (Pre-Greek)",                           "Beek14"),
    # -dora "gift" / -doron / -dorpos
    ("dora",       "-dora 'gift' (PIE *deh3-)",                     "Beek10"),
    ("doron",      "doron (gift)",                                  "Beek10"),
    ("dorpon",     "dorpon (evening meal)",                         "Beek10"),
    # Sanctuary
    ("hieron",     "hieron (sanctuary)",                            "Beek10"),
    ("tholos",     "tholos (round-house tomb)",                     "Beek10"),
    # Ariadne, Britomartis, etc. live here too
    ("driada",     "Driada (Cretan dryad-nymph)",                   "Beek10"),
    ("dryas",      "dryas (oak-nymph)",                             "Beek10"),
]


# All reference pools, indexed
REF_POOLS: Dict[str, List[Tuple[str, str, str]]] = {
    "PreGreek": PRE_GREEK,
    "GreekPantheon": GREEK_PANTHEON,
    "LinB": LINB_VOCAB,
    "AnatolianIE": ANATOLIAN_IE,
    "CretanSub": CRETAN_SUBSTRATE,
}

# Pre-skeletonize all reference forms
REF_SKELETONS: Dict[str, List[Tuple[str, str, str, str]]] = {}
for pool_name, pool in REF_POOLS.items():
    items: List[Tuple[str, str, str, str]] = []
    for label, gloss, src in pool:
        sk = skeleton(label)
        if sk:
            items.append((label, gloss, src, sk))
    REF_SKELETONS[pool_name] = items


# =====================================================================
# 6.  MATCHER OVER REFERENCE POOLS
# =====================================================================
def best_in_pool(src_skel: str,
                 pool: List[Tuple[str, str, str, str]],
                 min_len: int = 3
                 ) -> Tuple[str, Optional[Tuple[str, str, str, str]]]:
    """Return (kind, entry).  Entry is (label, gloss, source, skel)."""
    if not src_skel:
        return "NONE", None
    best_k = "NONE"
    best_e: Optional[Tuple[str, str, str, str]] = None
    for entry in pool:
        sk = entry[3]
        k = classify_sym(src_skel, sk, min_len=min_len)
        if priority(k) > priority(best_k):
            best_k = k
            best_e = entry
    return best_k, best_e


def best_across_pools(src_skel: str,
                      min_len: int = 3
                      ) -> Dict[str, Tuple[str, Optional[Tuple[str, str, str, str]]]]:
    """For each pool, find the best match.  Returns {pool: (kind, entry)}."""
    out: Dict[str, Tuple[str, Optional[Tuple[str, str, str, str]]]] = {}
    for pool_name, pool in REF_SKELETONS.items():
        out[pool_name] = best_in_pool(src_skel, pool, min_len=min_len)
    return out


def overall_best(per_pool: Dict[str, Tuple[str, Optional[Tuple]]]
                 ) -> Tuple[str, str, Optional[Tuple]]:
    """Return (best_pool, best_kind, best_entry) across all pools."""
    best_pool = ""
    best_kind = "NONE"
    best_entry = None
    for pool_name, (k, e) in per_pool.items():
        if priority(k) > priority(best_kind):
            best_kind = k
            best_entry = e
            best_pool = pool_name
    return best_pool, best_kind, best_entry


# =====================================================================
# 7.  TIER ASSIGNMENT FOR MORPHEMES
# =====================================================================
def assign_morpheme_tier(kind: str, has_lit: bool, occur_count: int
                         ) -> str:
    """TIER 1: STRONG + lit + occurs in 2+ parent tokens.
       TIER 2: STRONG + occurs in 2+   OR  (PARTIAL + lit + occurs in 2+).
       TIER 3: PARTIAL or single-occurrence STRONG.
       NONE  : no match."""
    if kind in STRONG_KINDS and has_lit and occur_count >= 2:
        return "TIER1"
    if (kind in STRONG_KINDS and occur_count >= 2) \
            or (kind in PARTIAL_KINDS and has_lit and occur_count >= 2):
        return "TIER2"
    if kind in PARTIAL_KINDS or kind in STRONG_KINDS:
        return "TIER3"
    return "NONE"


def is_lit_sourced(source: str) -> bool:
    """Sources counted as 'has lit support'."""
    return source in {"Beek10", "Beek14", "DMic", "Bur85", "BEN08",
                      "KIL85", "Mayer80", "Mel03", "Mel93",
                      "Bryce05", "Haw00", "Soy04", "Hesy",
                      "Marin96/Nik85", "Hesy/Beek14",
                      "DMic/Hesy", "Beek14/Bur85", "Yak10",
                      "SCH02"}


# =====================================================================
# 8.  REPORT BUILDER
# =====================================================================
def main() -> None:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R334 -- MORPHEME-LEVEL DECOMPOSITION OF LinA COMPOUND TOKENS")
    add(bar)
    add("")
    add("Question:  do LinA libation + admin tokens decompose into recurring")
    add("           substrings that can be assigned independent translation")
    add("           candidates?")
    add("")
    add("Method:    enumerate all >=2-syllable proper substrings (skeleton")
    add("           length >=3) of each token in the 70+ token inventory;")
    add("           classify substrings appearing in 2+ distinct parent")
    add("           tokens as CANDIDATE MORPHEMES; for each candidate,")
    add("           score R273 symmetric skeleton match (min_skel_len=3)")
    add("           against 5 reference pools (PreGreek, GreekPantheon,")
    add("           LinB, AnatolianIE, CretanSub).")
    add("")
    add("Caveat:    morpheme-boundary identification is INTERPRETIVE.")
    add("           LinA has no attested word-division markers.  A")
    add("           substring appearing in 2+ tokens does NOT prove")
    add("           etymological morpheme identity; it could be:")
    add("             (a) a real morpheme,")
    add("             (b) a syllabographic coincidence,")
    add("             (c) a partial-overlap artefact.")
    add("           We report substrings as CANDIDATE morphemes and offer")
    add("           translation hypotheses for the strongest signals.")
    add("")
    add(bar)
    add("")

    # ---- 1. Corpus frequency check ----
    all_cnt, adm_cnt, tablet_count = harvest_corpus()
    add("A.  CORPUS FREQUENCY CHECK")
    add(sub)
    add(f"  Admin tablets (HT/ZA/GO 'Tablet'): {tablet_count}")
    add(f"  Distinct tokens (full corpus):     {len(all_cnt)}")
    add(f"  Distinct tokens (admin only):      {len(adm_cnt)}")
    add(f"  Curated R334 token inventory:      {len(LINA_TOKENS_UNIQUE)}")
    add("")
    add("  Frequency of curated R334 tokens (full / admin):")
    add("  NB: corpus uses unicode subscripts (PU2 == PU₂, RA2 == RA₂,")
    add("      PA3 == PA₃) -- frequency lookup checks both forms.")
    add(f"  {'token':<24s}  {'all':>5s}  {'adm':>5s}  {'reg':<4s}  {'role':<8s}")
    # subscript-variant frequency lookup
    sub_digits = {"2": "₂", "3": "₃", "4": "₄", "5": "₅"}

    def _gen_variants(tok: str) -> List[str]:
        """Generate all sub/plain-digit variants of a token."""
        # cap to powers of 2 mutations for sanity
        variants = {tok}
        for plain, sub in sub_digits.items():
            new_variants = set(variants)
            for v in variants:
                if plain in v:
                    new_variants.add(v.replace(plain, sub))
                if sub in v:
                    new_variants.add(v.replace(sub, plain))
            variants = new_variants
        return sorted(variants)

    def _freq(tok: str, cnt: Counter) -> int:
        total = 0
        for v in _gen_variants(tok):
            total += cnt.get(v, 0)
        return total
    for tok in LINA_TOKENS_UNIQUE:
        reg, role, _ = LINA_TOKEN_META[tok]
        add(f"  {tok:<24s}  {_freq(tok, all_cnt):>5d}  "
            f"{_freq(tok, adm_cnt):>5d}  "
            f"{reg:<4s}  {role:<8s}")
    add("")

    # ---- 2. Enumerate morphemes ----
    add(bar)
    add("B.  CANDIDATE MORPHEME ENUMERATION")
    add(sub)
    add("  Operational definition:  any contiguous syllable-sequence of length")
    add("  >=2 syllables and consonant-skeleton length >=3 that appears in")
    add("  2+ DISTINCT parent tokens in the R334 inventory.")
    add("")

    # morpheme -> list of parent tokens that contain it
    morpheme_to_parents: Dict[str, Set[str]] = defaultdict(set)
    # morpheme -> skeleton
    morpheme_skel: Dict[str, str] = {}
    # also record skeleton-based recurrence (more abstract)
    skel_to_morphemes: Dict[str, Set[str]] = defaultdict(set)
    skel_to_parents: Dict[str, Set[str]] = defaultdict(set)

    syllabic_tokens = [t for t in LINA_TOKENS_UNIQUE if is_syllabic_only(t)]

    for tok in syllabic_tokens:
        for sub_tok, sub_skel in enumerate_substrings(tok):
            morpheme_to_parents[sub_tok].add(tok)
            morpheme_skel[sub_tok] = sub_skel
            skel_to_morphemes[sub_skel].add(sub_tok)
            skel_to_parents[sub_skel].add(tok)

    # Keep morphemes appearing in 2+ parents
    recurring_morphemes = sorted(
        ((m, parents) for m, parents in morpheme_to_parents.items()
         if len(parents) >= 2),
        key=lambda x: (-len(x[1]), -len(x[0]), x[0])
    )

    # Also: skeleton-level recurrence (groups morphemes that are
    # phonologically identical even if syllabically different)
    recurring_skel = sorted(
        ((sk, parents) for sk, parents in skel_to_parents.items()
         if len(parents) >= 2),
        key=lambda x: (-len(x[1]), -len(x[0]), x[0])
    )

    add(f"  Syllabic tokens scanned:                    {len(syllabic_tokens)}")
    add(f"  Distinct candidate morphemes (syl-level):   {len(morpheme_to_parents)}")
    add(f"  Recurring morphemes (in >=2 parent tokens): {len(recurring_morphemes)}")
    add(f"  Distinct candidate morpheme-skeletons:      {len(skel_to_parents)}")
    add(f"  Recurring morpheme-skeletons (>=2 parents): {len(recurring_skel)}")
    add("")

    # Display top recurring morphemes (raw syllable form)
    add("  TOP 30 RECURRING MORPHEMES (syllable-string form):")
    add(f"  {'morpheme':<20s}  {'skel':<8s}  {'occ':>3s}  parents")
    for m, parents in recurring_morphemes[:30]:
        parent_list = ", ".join(sorted(parents))
        if len(parent_list) > 60:
            parent_list = parent_list[:57] + "..."
        add(f"  {m:<20s}  {morpheme_skel[m]:<8s}  {len(parents):>3d}  {parent_list}")
    add("")

    add("  TOP 30 RECURRING MORPHEME-SKELETONS (consonant-skeleton form):")
    add(f"  {'skel':<10s}  {'occ':>3s}  morphemes      parents")
    for sk, parents in recurring_skel[:30]:
        morphs = sorted(skel_to_morphemes[sk])
        morph_list = ", ".join(morphs[:5])
        if len(morphs) > 5:
            morph_list += f" (+{len(morphs)-5})"
        parent_list = sorted(parents)[:5]
        parent_str = ", ".join(parent_list)
        if len(parents) > 5:
            parent_str += f" (+{len(parents)-5})"
        add(f"  {sk:<10s}  {len(parents):>3d}  {morph_list:<30s}  {parent_str}")
    add("")

    # ---- 3. Per-morpheme translation candidate hunt ----
    add(bar)
    add("C.  PER-MORPHEME TRANSLATION CANDIDATE HUNT")
    add(sub)
    add("  For each recurring morpheme (appearing in 2+ parents),")
    add("  R273 symmetric skeleton matcher (min_skel_len=3) vs 5 ref pools:")
    add("  PreGreek (Beekes), GreekPantheon, LinB (DMic), AnatolianIE,")
    add("  CretanSub (Hesychius + Cretan-dialect glosses).")
    add("")

    # Per-morpheme analysis
    morpheme_results: List[Dict] = []
    for m, parents in recurring_morphemes:
        src_skel = morpheme_skel[m]
        per_pool = best_across_pools(src_skel)
        best_pool, best_kind, best_entry = overall_best(per_pool)
        has_lit = False
        gloss = ""
        label = ""
        source = ""
        if best_entry is not None:
            label, gloss, source, _ = best_entry
            has_lit = is_lit_sourced(source)
        tier = assign_morpheme_tier(best_kind, has_lit, len(parents))
        morpheme_results.append({
            "morpheme":  m,
            "skel":      src_skel,
            "skel_len":  len(src_skel),
            "parents":   sorted(parents),
            "occ":       len(parents),
            "per_pool":  per_pool,
            "best_pool": best_pool,
            "best_kind": best_kind,
            "best_label":label,
            "best_gloss":gloss,
            "best_src":  source,
            "tier":      tier,
        })

    # Sort: TIER1 first, then by occurrence count desc
    tier_rank = {"TIER1": 0, "TIER2": 1, "TIER3": 2, "NONE": 3}
    morpheme_results.sort(key=lambda r: (tier_rank[r["tier"]], -r["occ"]))

    # Report all morpheme matches
    add("  All recurring morphemes ranked by tier:")
    add(f"  {'morpheme':<20s} {'skel':<7s} {'occ':>3s} {'tier':<6s} {'kind':<11s} {'pool':<12s} match")
    for r in morpheme_results:
        match_str = f"{r['best_label']} <{r['best_src']}>" if r['best_label'] \
                    else "(no match)"
        add(f"  {r['morpheme']:<20s} {r['skel']:<7s} {r['occ']:>3d} "
            f"{r['tier']:<6s} {r['best_kind']:<11s} {r['best_pool']:<12s} "
            f"{match_str}")
    add("")

    # ---- 4. TIER 1 + TIER 2 morpheme highlights ----
    add(bar)
    add("D.  TIER-1 + TIER-2 MORPHEME-LEVEL TRANSLATION CANDIDATES")
    add(sub)
    add("  TIER 1 morphemes (STRONG match + literature + occurs 2+ parents):")
    t1 = [r for r in morpheme_results if r["tier"] == "TIER1"]
    t2 = [r for r in morpheme_results if r["tier"] == "TIER2"]
    if not t1:
        add("    (none)")
    for r in t1:
        add(f"    {r['morpheme']:<20s}  skel={r['skel']:<6s}  occ={r['occ']}")
        add(f"        best match: {r['best_label']}  ({r['best_kind']}, "
            f"pool={r['best_pool']}, src={r['best_src']})")
        add(f"        gloss: {r['best_gloss']}")
        add(f"        in parents: {', '.join(r['parents'])}")
        # Also show all-pool matches if STRONG anywhere else
        other_strong = [(p, k_e[0], k_e[1]) for p, k_e in r['per_pool'].items()
                        if p != r['best_pool']
                        and k_e[0] in STRONG_KINDS
                        and k_e[1] is not None]
        if other_strong:
            add("        also STRONG in:")
            for p, k, e in other_strong:
                add(f"          {p:<14s} {k:<10s} {e[0]} <{e[2]}>: {e[1]}")
    add("")

    add("  TIER 2 morphemes (STRONG match no lit, OR PARTIAL+lit+2+ parents):")
    if not t2:
        add("    (none)")
    for r in t2:
        add(f"    {r['morpheme']:<20s}  skel={r['skel']:<6s}  occ={r['occ']}")
        add(f"        best match: {r['best_label']}  ({r['best_kind']}, "
            f"pool={r['best_pool']}, src={r['best_src']})")
        add(f"        gloss: {r['best_gloss']}")
        add(f"        in parents: {', '.join(r['parents'])}")
    add("")

    # ---- 5. Specific prompt-mentioned morphemes (regardless of tier) ----
    add(bar)
    add("E.  SPECIFIC PROMPT-MENTIONED MORPHEMES (detailed analysis)")
    add(sub)
    add("  These morphemes were explicitly tested per the R334 prompt:")
    add("    DU-PU2-RE  SA-SA-RA  KI-TE-DU-PU2-RE  A-TA-I  I-PI-NA  +MA")
    add("    A-TA  I-WA  WA-JA  JA  NA-MA  I-NA-JA  KA-NA-SI  RA-ME")
    add("")

    target_morphemes = [
        "DU-PU2-RE",       # 2+ DU-PU2-RE compounds
        "SA-SA-RA",        # JA-SA-SA-RA-ME etc.
        "SA-SA-RA-ME",     # full
        "KI-TE-DU-PU2-RE", # JA-DI-KI-TE-DU-PU2-RE
        "A-TA-I",          # A-TA-I-WA-JA, A-TA-I-DE-KA, JA-TA-I-U-JA
        "I-PI-NA",         # I-PI-NA-MA, I-PI-NA-MI-NA
        "A-TA",            # subpart of A-TA-I
        "I-WA",            # A-TA-I-WA-JA
        "WA-JA",           # A-TA-I-WA-JA, A-NA-TI-WA-JA
        "JA-DI-KI-TE",     # JA-DI-KI-TE + DU-PU2-RE
        "DI-KI-TE",        # standalone DI-KI-TE
        "DI-RI-NA",        # DI-RI-NA + DU-PU2-RE
        "PA-TA-DA",        # PA-TA-DA + DU-PU2-RE
        "U-NA",            # U-NA-KA-NA-SI, U-NA-RU-...
        "KA-NA-SI",        # U-NA-KA-NA-SI
        "KA-NA",           # U-NA-KA-NA-SI
        "KA-NA-TI",        # U-NA-KA-NA-TI
        "I-NA-JA",         # I-NA-JA-RE-TA, I-NA-JA-PA-QA
        "NA-MA",            # I-PI-NA-MA
        "RE-NA",           # A-RE-PI-RE-NA, PI-PI-NA + suffix? (skip if not recurring)
        "MA-TE",           # DA-MA-TE, I-DA-MA-TE
        "DA-MA",           # DA-MA-TE, I-DA-MA-TE
        "I-DA",            # I-DA-MA-TE, I-DA, I-DA-A, I-DA-MI
        "RA-ME",           # JA-SA-SA-RA-ME, A-SA-SA-RA-ME, SA-SA-RA-ME
        "PI-RE",           # A-RE-PI-RE-NA
        "DU-PU2",          # DU-PU2-RE subpart
    ]

    for tm in target_morphemes:
        add(f"  --- {tm} ---")
        if tm in morpheme_to_parents:
            parents = sorted(morpheme_to_parents[tm])
            sk = morpheme_skel[tm]
            add(f"    parents: {', '.join(parents)} (occurs in {len(parents)} tokens)")
            add(f"    skeleton: {sk}")
            per_pool = best_across_pools(sk)
            for pool_name in ["PreGreek", "GreekPantheon", "LinB",
                              "AnatolianIE", "CretanSub"]:
                k, e = per_pool[pool_name]
                if e is None:
                    add(f"      {pool_name:<14s}  {k:<11s}  -")
                else:
                    add(f"      {pool_name:<14s}  {k:<11s}  {e[0]} <{e[2]}>: {e[1]}")
        else:
            # Construct ad-hoc and test against pools
            sk = skeleton(tm)
            if not sk or len(sk) < 3:
                add(f"    (skeleton too short to score: '{sk}')")
                continue
            # check if this morpheme appears in any parent
            parents = [t for t in syllabic_tokens
                       if tm in t and t != tm]
            add(f"    parents (substring search): {', '.join(parents)}")
            add(f"    skeleton: {sk}")
            per_pool = best_across_pools(sk)
            for pool_name in ["PreGreek", "GreekPantheon", "LinB",
                              "AnatolianIE", "CretanSub"]:
                k, e = per_pool[pool_name]
                if e is None:
                    add(f"      {pool_name:<14s}  {k:<11s}  -")
                else:
                    add(f"      {pool_name:<14s}  {k:<11s}  {e[0]} <{e[2]}>: {e[1]}")
        add("")

    # ---- 6. Compositional interpretation of major compounds ----
    add(bar)
    add("F.  COMPOSITIONAL INTERPRETATION OF MAJOR COMPOUND TOKENS")
    add(sub)
    add("  For each major compound, propose a 2-morpheme segmentation")
    add("  and report best-pool matches for each piece.")
    add("")

    # Compound -> proposed segmentations to test
    COMPOUNDS_TO_TEST: List[Tuple[str, List[List[str]]]] = [
        ("JA-DI-KI-TE-DU-PU2-RE", [
            ["JA-DI-KI-TE", "DU-PU2-RE"],
            ["JA", "DI-KI-TE", "DU-PU2-RE"],
        ]),
        ("DI-RI-NA-DU-PU2-RE", [
            ["DI-RI-NA", "DU-PU2-RE"],
            ["DI-RI", "NA", "DU-PU2-RE"],
        ]),
        ("PA-TA-DA-DU-PU2-RE", [
            ["PA-TA-DA", "DU-PU2-RE"],
            ["PA-TA", "DA", "DU-PU2-RE"],
        ]),
        ("A-TA-I-WA-JA", [
            ["A-TA-I", "WA-JA"],
            ["A-TA", "I-WA-JA"],
            ["A-TA", "I-WA", "JA"],
            ["A-TA-I", "WA", "JA"],
        ]),
        ("A-NA-TI-WA-JA", [
            ["A-NA-TI", "WA-JA"],
            ["A", "NA-TI", "WA-JA"],
            ["A-NA", "TI-WA-JA"],
        ]),
        ("JA-TA-I-U-JA", [
            ["JA", "TA-I-U-JA"],
            ["JA-TA-I", "U-JA"],
            ["JA-TA", "I-U-JA"],
        ]),
        ("TA-NA-I-U-TI-NU", [
            ["TA-NA-I", "U-TI-NU"],
            ["TA-NA", "I-U-TI-NU"],
            ["TA-NA-I-U", "TI-NU"],
        ]),
        ("I-PI-NA-MA", [
            ["I-PI-NA", "MA"],
            ["I-PI", "NA-MA"],
            ["I", "PI-NA-MA"],
            ["I-PI-NA-MA-stem", "+suffix"],  # marker only
        ]),
        ("I-PI-NA-MI-NA", [
            ["I-PI-NA", "MI-NA"],
            ["I-PI", "NA-MI-NA"],
        ]),
        ("JA-SA-SA-RA-ME", [
            ["JA", "SA-SA-RA-ME"],
            ["JA-SA-SA-RA", "ME"],
            ["JA-SA-SA", "RA-ME"],
        ]),
        ("A-SA-SA-RA-ME", [
            ["A", "SA-SA-RA-ME"],
            ["A-SA-SA-RA", "ME"],
            ["A-SA-SA", "RA-ME"],
        ]),
        ("I-DA-MA-TE", [
            ["I-DA", "MA-TE"],
            ["I", "DA-MA-TE"],
        ]),
        ("U-NA-KA-NA-SI", [
            ["U-NA", "KA-NA-SI"],
            ["U-NA-KA", "NA-SI"],
            ["U", "NA-KA-NA-SI"],
        ]),
        ("U-NA-RU-KA-NA-SI", [
            ["U-NA-RU", "KA-NA-SI"],
            ["U-NA", "RU-KA-NA-SI"],
        ]),
        ("U-NA-KA-NA-TI", [
            ["U-NA", "KA-NA-TI"],
            ["U-NA-KA", "NA-TI"],
        ]),
        ("A-RE-PI-RE-NA", [
            ["A-RE", "PI-RE-NA"],
            ["A-RE-PI", "RE-NA"],
            ["A", "RE-PI-RE-NA"],
        ]),
        ("I-NA-JA-RE-TA", [
            ["I-NA-JA", "RE-TA"],
            ["I-NA", "JA-RE-TA"],
        ]),
        ("I-NA-JA-PA-QA", [
            ["I-NA-JA", "PA-QA"],
            ["I-NA", "JA-PA-QA"],
        ]),
        ("DA-RI-DA", [
            ["DA-RI", "DA"],
            ["DA", "RI-DA"],
        ]),
        ("DI-DI-KA-SE", [
            ["DI-DI", "KA-SE"],
            ["DI", "DI-KA-SE"],
        ]),
        ("KU-NI-SU", [
            ["KU-NI", "SU"],
            ["KU", "NI-SU"],
        ]),
        ("KU-PA3-NU", [
            ["KU-PA3", "NU"],
            ["KU", "PA3-NU"],
        ]),
    ]

    for compound, segmentations in COMPOUNDS_TO_TEST:
        add(f"  {compound}")
        if compound not in LINA_TOKEN_META:
            add(f"    (not in inventory; sk={skeleton(compound)})")
            add("")
            continue
        reg, role, note = LINA_TOKEN_META[compound]
        add(f"    register={reg}  role={role}  attestation: {note}")
        for seg in segmentations:
            parts_str = " + ".join(seg)
            add(f"    segmentation: {parts_str}")
            for p in seg:
                if "stem" in p or "suffix" in p:
                    continue
                p_skel = skeleton(p)
                if not p_skel or len(p_skel) < 2:
                    add(f"      '{p}': skeleton '{p_skel}' (too short)")
                    continue
                per_pool = best_across_pools(p_skel)
                best_pool, best_kind, best_entry = overall_best(per_pool)
                if best_entry and best_kind in STRONG_KINDS:
                    add(f"      '{p}' sk={p_skel}: STRONG {best_kind} -> "
                        f"{best_entry[0]} <{best_entry[2]}>: {best_entry[1]}")
                elif best_entry and best_kind in PARTIAL_KINDS:
                    add(f"      '{p}' sk={p_skel}: partial {best_kind} -> "
                        f"{best_entry[0]} <{best_entry[2]}>: {best_entry[1]}")
                else:
                    add(f"      '{p}' sk={p_skel}: no match")
        add("")

    # ---- 7. NEW TIER-1 MORPHEME-LEVEL CANDIDATES SUMMARY ----
    add(bar)
    add("G.  NEW TIER-1 MORPHEME-LEVEL CANDIDATES (summary)")
    add(sub)
    add("  These are morphemes that pass ALL THREE criteria:")
    add("    (i)  STRONG skeleton match (DIRECT or INFIX, both >=3 chars)")
    add("    (ii) Literature-sourced reference match")
    add("    (iii) Occurs in 2+ distinct LinA parent tokens")
    add("")
    if not t1:
        add("  (no TIER-1 morpheme-level candidates passed all three filters)")
    else:
        add(f"  {len(t1)} TIER-1 morpheme-level candidates:")
        for r in t1:
            add(f"    {r['morpheme']} (skel={r['skel']}, occ={r['occ']}):")
            add(f"      ~  {r['best_label']}  ({r['best_gloss']})")
            add(f"      [{r['best_kind']}, pool={r['best_pool']}, "
                f"src={r['best_src']}, parents={r['parents']}]")
    add("")

    add("  ALSO: TIER-2 morpheme-level candidates (STRONG match, no lit OR")
    add("        PARTIAL+lit, occurring in 2+ tokens):")
    if not t2:
        add("    (none)")
    else:
        for r in t2:
            add(f"    {r['morpheme']} (skel={r['skel']}, occ={r['occ']}):")
            add(f"      ~  {r['best_label']}  ({r['best_gloss']})")
            add(f"      [{r['best_kind']}, pool={r['best_pool']}, "
                f"src={r['best_src']}]")
    add("")

    # ---- 8. COMPOUND-LEVEL TRANSLATION PROPOSALS ----
    add(bar)
    add("H.  COMPOUND-LEVEL COMPOSITIONAL TRANSLATION PROPOSALS")
    add(sub)
    add("  The following compounds can be GIVEN COMPOSITIONAL READINGS")
    add("  if their proposed morpheme decompositions both score STRONG")
    add("  (one is TIER 1/2; the other is at least defensible):")
    add("")

    # We need to actually rank compositional readings: for each compound,
    # find the best segmentation where both parts have lit-supported matches.
    compositional_readings: List[Dict] = []

    for compound, segmentations in COMPOUNDS_TO_TEST:
        best_seg = None
        best_score = -1
        for seg in segmentations:
            score = 0
            seg_parts: List[Dict] = []
            valid = True
            for p in seg:
                if "stem" in p or "suffix" in p:
                    valid = False
                    break
                p_skel = skeleton(p)
                if not p_skel or len(p_skel) < 3:
                    # short skel: partial signal only
                    seg_parts.append({"part": p, "skel": p_skel,
                                      "kind": "NONE", "pool": "",
                                      "label": "", "gloss": "", "src": ""})
                    continue
                per_pool = best_across_pools(p_skel)
                best_pool, best_kind, best_entry = overall_best(per_pool)
                lit = is_lit_sourced(best_entry[2]) if best_entry else False
                if best_kind in STRONG_KINDS and lit:
                    score += 3
                elif best_kind in STRONG_KINDS:
                    score += 2
                elif best_kind in PARTIAL_KINDS and lit:
                    score += 1
                seg_parts.append({
                    "part": p, "skel": p_skel,
                    "kind": best_kind, "pool": best_pool,
                    "label": best_entry[0] if best_entry else "",
                    "gloss": best_entry[1] if best_entry else "",
                    "src": best_entry[2] if best_entry else "",
                })
            if not valid:
                continue
            if score > best_score:
                best_score = score
                best_seg = {"compound": compound, "seg": seg,
                            "parts": seg_parts, "score": score}
        if best_seg is not None and best_seg["score"] >= 4:
            compositional_readings.append(best_seg)

    if not compositional_readings:
        add("  (no compositional readings reached the lit+STRONG threshold)")
    else:
        for r in compositional_readings:
            add(f"  {r['compound']}  (composition score = {r['score']})")
            add(f"    best segmentation: {' + '.join(r['seg'])}")
            for p in r["parts"]:
                if p["label"]:
                    add(f"      {p['part']:<14s} ~  {p['label']:<14s} "
                        f"({p['gloss']})  [{p['kind']}, {p['pool']}, {p['src']}]")
                else:
                    add(f"      {p['part']:<14s} ~  (no match)")
            # Heuristic gloss
            glosses = [p["gloss"] for p in r["parts"] if p["gloss"]]
            if len(glosses) >= 2:
                add(f"    hypothesised compositional reading:")
                add(f"      ~ \"" + " + ".join(glosses) + "\"")
            add("")

    # ---- 9. FINAL HONEST CAVEATS ----
    add(bar)
    add("I.  CAVEATS")
    add(sub)
    add("  1. Morpheme boundary identification is INTERPRETIVE.  LinA has")
    add("     no attested word-division markers; 'morphemes' here are")
    add("     hypothesised on the basis of substring recurrence alone.")
    add("  2. A substring appearing in 2+ tokens does NOT prove etymological")
    add("     morpheme identity.  Three alternative explanations remain:")
    add("       (a) real morpheme;")
    add("       (b) syllabographic coincidence (same phoneme sequence in")
    add("           unrelated lexemes);")
    add("       (c) partial-overlap artefact (two unrelated long tokens")
    add("           happen to share a 2-3 syllable run).")
    add("  3. The R273 symmetric matcher is FAR more permissive at the")
    add("     morpheme-level than at the whole-token level, because")
    add("     skeleton length is smaller (~3-5 consonants).  TIER-1")
    add("     candidates at the morpheme level should be treated as")
    add("     HYPOTHESES not as decipherments.")
    add("  4. Composition score (Section H) is a heuristic; it does NOT")
    add("     reflect the joint probability of both morpheme readings")
    add("     being correct.")
    add("  5. We have made no attempt to verify allomorphy or sound-law")
    add("     correspondences between proposed morpheme variants")
    add("     (e.g. A- ~ JA- ~ I- prefix alternation in headers).")
    add("  6. LinA remains undeciphered.  These are CANDIDATE morpheme")
    add("     translations; they are decipherment HYPOTHESES, not")
    add("     established readings.")
    add("")

    add(bar)
    add("J.  REPORT SUMMARY")
    add(sub)
    add(f"  Curated R334 token inventory:        {len(LINA_TOKENS_UNIQUE)}")
    add(f"  Syllabic tokens scanned:             {len(syllabic_tokens)}")
    add(f"  Recurring candidate morphemes:       {len(recurring_morphemes)}")
    add(f"  Recurring morpheme-skeletons:        {len(recurring_skel)}")
    add(f"  TIER-1 morpheme-level candidates:    {len(t1)}")
    add(f"  TIER-2 morpheme-level candidates:    {len(t2)}")
    add(f"  Compositional readings reported:     {len(compositional_readings)}")
    add("")
    add(bar)

    text = "\n".join(lines) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH}")
    print(f"  bytes: {OUT_PATH.stat().st_size}")
    print(f"  lines: {len(lines)}")


if __name__ == "__main__":
    main()
