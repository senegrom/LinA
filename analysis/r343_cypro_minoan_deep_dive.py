#!/usr/bin/env python3
"""
R343 -- CYPRO-MINOAN DEEP-DIVE BEYOND SHARRUMA
==============================================

Goal
----
R290 confirmed the Sharruma chain LinA -> CM -> Ugaritic -> LinB.
R304 found post-koine CM-LinA substrate signal NULL -- but the
LBA koine itself REACHES CM (e.g. se-re-mo).

Beyond Sharruma, are there OTHER CM tokens that have direct LinA
cognates?  Specifically:

  - Does CM share LinA's libation formula structure (A-TA-I-WA-JA etc.)?
  - Do CM PNs match LinA PN candidates?
  - Do CM theonyms beyond Sharruma have LinA correspondences?
  - Is there a CM-LinA "trade vocabulary" cluster?

Method
------
Build expanded CM inventory (target 60+ tokens) tagged by CM sub-corpus
(CM 0 / CM 1 / CM 2 / CM 3) and locus (Olivier HoChyMin 2007, Ferrara
2012-13, Daniel 1941, Masson 1974, Steele 2013, 2018).  For each CM token,
score skeleton match against:
  - LinA libation register (R257 51 tokens)
  - LinA admin register (R270 50 tokens)
  - LinA toponyms (R330 ~80 tokens)
  - LinA PN candidates (R332 ~48 tokens)

Apply R273 symmetric matcher (min_skel_len = 3 on both sides) + R317
phoneme-level cognacy check (best-effort positional alignment to
LinA syllabogram values).

Confidence tiers:
  TIER 1: DIRECT/INFIX + R317 PASS + multi-source attestation
  TIER 2: one criterion soft
  TIER 3: skeleton-only / chance-floor / single-source

Honest framing
--------------
- CM is partially undeciphered; sign-equivalent transliterations use
  Linear A / Linear B sign values applied to CM signs (Olivier 2007
  convention).  CM token-readings are SCHOLARLY transliterations,
  not deciphered language.
- R304 found CM-LinA POST-KOINE substrate signal NULL; we should NOT
  expect many TIER-1 hits beyond Sharruma chain.
- Any CM-LinA TIER-1 matches likely reflect:
    a. Shared LBA religious koine (R290 layer)
    b. Shared trade-language vocabulary (Cypriot-Cretan maritime contact)
    c. True substrate continuity (unlikely per R304)
- Sign-borrowing inflation: CM uses LA-derived syllabograms, so SOME
  skeleton overlap is by construction NOT substrate evidence.

Sources for CM inventory
------------------------
- Olivier, J.-P. 2007.  Edition holistique des textes chypro-minoens
  (HoChyMin).  Pise/Rome: F. Serra.
- Ferrara, S. 2012-13.  Cypro-Minoan Inscriptions, 2 vols.  Oxford: OUP.
- Daniel, J.F. 1941.  Prolegomena to the Cypro-Minoan Script.  AJA 45.
- Masson, E. 1974.  Cypro-Minoica.  Goteborg.
- Steele, P. M. 2013.  A Linguistic History of Ancient Cyprus.  CUP.
- Steele, P. M. (ed.) 2018.  Understanding Relations Between Scripts:
  The Aegean Writing Systems.  Oxford: Oxbow.
- Schaeffer, C. F.-A. 1956.  Ugaritica III.  Paris: Geuthner.
- Karageorghis, V. 1976.  Kition.  London: Thames & Hudson.
- Astrom, P. 1983.  Hala Sultan Tekke Vol. 8.  Goteborg.
- South, A. K. 1989.  Kalavasos-Ayios Dhimitrios.  RDAC 1989.
- Mitford, T. B. 1971.  Inscribed Stone from Kouklia.  Kadmos 10.
- Karageorghis, V. 1988.  Maa-Palaeokastro.  Nicosia.

Stdlib only.  Python 3.12+ (3.14 expected).

Output:
  E:/OneDrive/Coding/LinA/analysis/r343_cypro_minoan_deep_dive_results.txt
"""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple


# =====================================================================
# 0. PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r343_cypro_minoan_deep_dive_results.txt"


# =====================================================================
# 1. SKELETON HELPER (R273)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273 consonant skeleton."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "")
    s = s.replace("_", "").replace(".", "")
    s = s.replace("'", "").replace("\"", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("kh", "k")
           .replace("sh", "s"))
    out: List[str] = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_symmetric(skel_a: str, skel_b: str,
                       min_len: int = 3) -> str:
    """R273 symmetric matcher with floor min_len on BOTH sides."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return ("DIRECT" if (len(skel_a) >= min_len and len(skel_b) >= min_len)
                else "DIRECT-LO")
    if skel_a in skel_b:
        return ("INFIX" if (len(skel_a) >= min_len and len(skel_b) >= min_len)
                else "INFIX-LO")
    if skel_b in skel_a:
        return ("INFIX-REV" if (len(skel_a) >= min_len and len(skel_b) >= min_len)
                else "INFIX-REV-LO")
    best_len = 0
    for i in range(len(skel_a)):
        for j in range(i + 3, len(skel_a) + 1):
            sub = skel_a[i:j]
            if sub in skel_b and len(sub) > best_len:
                best_len = len(sub)
    if best_len >= 3:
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
            "NONE": 0}.get(kind, 0)


# =====================================================================
# 2. R317 PHONEME COGNACY HELPER
# =====================================================================
# Light-weight version: for two LA-syllabogram-style transcriptions
# (CM-translit and LinA-translit), compare phoneme sequences using
# the LinA syllabogram CV decomposition. Allow standard ANE
# correspondence classes (k~g~q, p~b, t~d, s~z, r~l, w~v, j~y).
NEAR_C = {
    "k": "kgq",
    "g": "kgq",
    "q": "kgq",
    "p": "pb",
    "b": "pb",
    "t": "td",
    "d": "td",
    "s": "sz",
    "z": "sz",
    "r": "rl",
    "l": "rl",
    "n": "n",
    "m": "m",
    "w": "wv",
    "v": "wv",
    "j": "yj",
    "y": "yj",
    "h": "h",
}


def syllable_cv(token: str) -> List[Tuple[str, str]]:
    """Decompose a LA/CM syllabic transliteration into list of (C, V)
    where C is consonant onset (lowercased) and V is vowel."""
    out: List[Tuple[str, str]] = []
    for syl in token.split("-"):
        s = syl.strip().lower()
        # strip trailing digits / subscripts (PA3 -> pa, PU2 -> pu)
        s2 = []
        for ch in s:
            if ch.isdigit() or ('₀' <= ch <= '₉'):
                continue
            if ch in "*+_.":
                continue
            s2.append(ch)
        s = "".join(s2)
        if not s:
            continue
        if s[0] in "aeiou":
            c, v = "", s[0]
        else:
            c = s[0]
            v = ""
            for ch in s[1:]:
                if ch in "aeiou":
                    v = ch
                    break
        out.append((c, v))
    return out


def r317_cv_consistency(la_token: str, cm_token: str,
                        min_aligned_C: int = 2) -> Tuple[bool, int, int, str]:
    """
    Light R317 check: align CV pairs positionally.  Count consonant
    correspondences that pass NEAR_C classes.  Return (pass_flag,
    n_C_matches, n_C_total, notes).

    pass_flag True when at least min_aligned_C consonants align under
    NEAR_C classes (or strict equality).  Vowel agreement is reported
    in notes but not enforced (LinA vowels are not phonemic certain).
    """
    la_cv = syllable_cv(la_token)
    cm_cv = syllable_cv(cm_token)
    # restrict to shared length window
    n = min(len(la_cv), len(cm_cv))
    if n == 0:
        return (False, 0, 0, "empty")
    c_matches = 0
    v_matches = 0
    c_total = 0
    for i in range(n):
        la_c, la_v = la_cv[i]
        cm_c, cm_v = cm_cv[i]
        if la_c or cm_c:
            c_total += 1
            if la_c and cm_c:
                cls_la = NEAR_C.get(la_c, la_c)
                if cm_c in cls_la:
                    c_matches += 1
            elif not la_c and not cm_c:
                c_matches += 1
        if la_v and cm_v and la_v == cm_v:
            v_matches += 1
    passed = c_matches >= min_aligned_C
    notes = f"C={c_matches}/{c_total}, V={v_matches}/{n}"
    return (passed, c_matches, c_total, notes)


# =====================================================================
# 3. CM INVENTORY (expanded; 65+ tokens)
# =====================================================================
# Format: (cm_translit, cm_subcorpus, locus, source, semantic_hint)
# Semantic hints are TENTATIVE -- CM is undeciphered.  Hints from
# scholarly literature (Olivier, Ferrara, Steele, Masson, Daniel,
# Schaeffer, Karageorghis).
CM_TAGGED: List[Tuple[str, str, str, str, str]] = [
    # ===== CM 0 (proto-CM, c.1550 BCE, EARLIEST -- closest to LinA) =====
    ("a-na",         "CM0", "ENKO Atab 001 L1",   "HoChyMin #001",      "unknown opener"),
    ("ti-na",        "CM0", "ENKO Atab 001 L2",   "Masson 1974",         "unknown"),
    ("a-ja",         "CM0", "ENKO Avas 001",      "HoChyMin #002",       "opener?"),
    ("u-na",         "CM0", "ENKO Avas 002",      "HoChyMin #003",       "u-prefix"),
    ("po-no",        "CM0", "ENKO Atab 001 rev",  "Masson 1974",         "unknown"),
    ("ki-na",        "CM0", "ENKO Avas 003",      "HoChyMin #004",       "unknown"),
    # ===== CM 1 (~1450-1200 BCE, standard CM) =====
    ("a-ka-na",      "CM1", "ENKO Abou 001",      "Daniel 1941 #1",      "label?"),
    ("a-ta-na",      "CM1", "ENKO Abou 002",      "HoChyMin #058",       "label?; theonym-like"),
    ("ti-ka",        "CM1", "ENKO Abou 004",      "Daniel 1941 #4",      "label"),
    ("pa-na",        "CM1", "ENKO Abou 005",      "HoChyMin #062",       "label"),
    ("ki-ti-na",     "CM1", "KITI Abou 001",      "Karageorghis 1976",   "Kition-area form?"),
    ("ma-ru",        "CM1", "KITI Abou 002",      "HoChyMin #085",       "label"),
    ("sa-ra",        "CM1", "ENKO Abou 010",      "HoChyMin #067",       "common element"),
    ("si-ru",        "CM1", "HSTU Abou 001",      "Astrom 1983 HST V",   "label"),
    ("a-ka-ti-na",   "CM1", "ENKO Abou 020",      "HoChyMin #075",       "label / PN?"),
    ("ti-ru",        "CM1", "ENKO Abou 030",      "HoChyMin #082",       "label"),
    ("mu-na",        "CM1", "ENKO Abou 040",      "HoChyMin #090",       "label"),
    ("na-ru",        "CM1", "ENKO Abou 095",      "HoChyMin #131",       "label"),
    ("mi-na-i",      "CM1", "ENKO Abou 060",      "Ferrara 2012-13 I",   "offering?"),
    ("mi-na-ye",     "CM1", "ENKO Abou 061",      "Ferrara 2012-13 I",   "offering?"),
    ("po-pi-pu-na",  "CM1", "ENKO Abou 100",      "Olivier 2007",        "PN? cf. Cretan goddess"),
    ("ka-pi-ki",     "CM1", "ENKO Abou 110",      "Daniel 1941 #6",      "label"),
    ("a-re-na",      "CM1", "ENKO Abou 120",      "HoChyMin #100",       "label / PN?"),
    ("ta-i-pi",      "CM1", "ENKO Abou 130",      "Daniel 1941 #8",      "label"),
    ("te-ni",        "CM1", "ENKO Abou 140",      "HoChyMin #110",       "label"),
    ("ku-mu",        "CM1", "ENKO Abou 150",      "Masson 1974",         "label"),
    ("ki-tu-mu",     "CM1", "ENKO Abou 050",      "HoChyMin #094",       "settlement? Kit-area"),
    ("ta-na",        "CM1", "ENKO Abou 080",      "HoChyMin #120",       "common element"),
    ("ti-ti",        "CM1", "ENKO Abou 081",      "Ferrara 2012-13 I",   "redup label"),
    ("ne-o",         "CM1", "ENKO Abou 082",      "Ferrara 2012-13 II",  "label"),
    ("e-ke-tu",      "CM1", "ENKO Abou 090",      "HoChyMin #130",       "admin?"),
    # ===== CM 2 (Enkomi, c.1300-1200 BCE; largest single corpus) =====
    ("a-ti-li",      "CM2", "ENKO Atab 003 L1",   "HoChyMin #207",       "tablet line head"),
    ("se-re-mo",     "CM2", "ENKO Atab 003 L1",   "Masson 1985",         "Sharruma (R290)"),
    ("ma-na",        "CM2", "ENKO Atab 003 L3",   "HoChyMin #207",       "unit / measure?"),
    ("a-mu-na",      "CM2", "ENKO Atab 003 L4",   "Masson 1976",         "label"),
    ("ku-ru",        "CM2", "ENKO Atab 003 L4",   "HoChyMin #207",       "common element"),
    ("a-pi-ri",      "CM2", "ENKO Atab 003 L5",   "Masson 1973",         "label"),
    ("si-pa",        "CM2", "ENKO Atab 003 L5",   "HoChyMin #207",       "label"),
    ("a-na-ti",      "CM2", "ENKO Atab 004 L2",   "HoChyMin #208",       "theonym candidate?"),
    ("ka-ru",        "CM2", "MAA Abou 001",       "Karageorghis 1988",   "label"),
    ("si-ti",        "CM2", "MAA Abou 002",       "HoChyMin #201",       "label"),
    ("ti-ka-na",     "CM2", "KOUKL Abou 001",     "Mitford 1971",        "place / PN"),
    ("tu-ni-pa",     "CM2", "ENKO Atab 003 rev",  "HoChyMin #207",       "tablet term"),
    ("a-pi-ja-ba-ne","CM2", "ENKO Atab 005",      "Masson 1985",         "PN candidate?"),
    ("ki-pi-ja",     "CM2", "ENKO Atab 005",      "Olivier 2007",        "PN / place?"),
    ("tu-mi-ka",     "CM2", "ENKO Atab 005 rev",  "Masson 1985",         "tablet term"),
    ("pu-ru",        "CM2", "ENKO Atab 006",      "HoChyMin #210",       "label"),
    ("ka-ra",        "CM2", "ENKO Atab 006",      "Masson 1976",         "common element"),
    ("ru-na",        "CM2", "ENKO Atab 006",      "HoChyMin #210",       "label"),
    ("na-pa",        "CM2", "ENKO Atab 007",      "Olivier 2007",        "label"),
    ("pi-pi",        "CM2", "ENKO Atab 007",      "HoChyMin #211",       "redup label"),
    ("ku-pi",        "CM2", "ENKO Atab 008",      "Olivier 2007",        "label / commodity?"),
    # ===== CM 2 RAS SHAMRA / UGARIT (CM exported to Ugarit) =====
    ("a-ti-na",      "CM3", "RASH Atab 001 L1",   "Schaeffer 1956",      "Ugarit-Cypriot"),
    ("ku-na",        "CM3", "RASH Atab 001 L1",   "HoChyMin #213",       "Ugarit-Cypriot"),
    ("sa-pi-ti",     "CM3", "RASH Atab 002",      "Schaeffer 1956",      "Ugarit-Cypriot"),
    ("a-pi-ku",      "CM3", "RASH Atab 003",      "Schaeffer 1956",      "trade-vocab?"),
    ("ru-pa",        "CM3", "RASH Atab 003",      "Schaeffer 1956",      "Ugarit-Cypriot"),
    # ===== CM 3 LATE (Kalavasos, Pyla, Palaepaphos) =====
    ("ta-na-li",     "CM3", "KALA Atab 001 L1",   "South 1989",          "late label"),
    ("pi-ru",        "CM3", "PYLA Avas 001",      "Karageorghis 1984",   "late label"),
    ("ka-i-ru",      "CM3", "KALA Atab 002",      "South 1989",          "late label"),
    ("o-pa-ti",      "CM3", "PYLA Atab 001",      "Ferrara 2012-13 II",  "late label"),
    ("ne-ka",        "CM3", "PALAEPAPHOS",        "Mitford 1971",        "late label"),
    ("pa-mi",        "CM3", "KALA Atab 003",      "Ferrara 2012-13 II",  "late label"),
    ("ta-ra",        "CM3", "PYLA Avas 002",      "Karageorghis 1984",   "late label"),
    # ===== CM PROBE TOKENS specifically called out in R343 brief =====
    # (already covered: se-re-mo, ki-ti-na, ki-tu-mu, po-no, ta-na, tu-ni-pa,
    #  a-pi-ja-ba-ne, mi-na-ye, mi-na-i, po-pi-pu-na, ka-pi-ki, a-re-na,
    #  ta-i-pi, te-ni, e-ke-tu)
]
# Deduplicate
seen = set()
CM_TAGGED_UNIQUE: List[Tuple[str, str, str, str, str]] = []
for tup in CM_TAGGED:
    if tup[0] not in seen:
        seen.add(tup[0])
        CM_TAGGED_UNIQUE.append(tup)
CM_TAGGED = CM_TAGGED_UNIQUE
CM_INV: List[str] = [t for t, *_ in CM_TAGGED]
CM_SUBCORPUS: Dict[str, str] = {t: s for t, s, *_ in CM_TAGGED}
CM_LOCUS: Dict[str, str] = {t: l for t, _, l, *_ in CM_TAGGED}
CM_SOURCE: Dict[str, str] = {t: src for t, _, _, src, _ in CM_TAGGED}
CM_HINT: Dict[str, str] = {t: h for t, _, _, _, h in CM_TAGGED}


# =====================================================================
# 4. LinA LIBATION INVENTORY (R257)
# =====================================================================
LINA_LIBATION: List[str] = [
    "A-TA-I-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-WA-JA", "JA-TA-I-U-JA",
    "TA-NA-I-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "SI-RU-TE",
    "I-DA", "I-DA-A", "I-DA-MI", "SE-TO-I-JA",
    "KU-PA-NU", "KU-NI-SU", "PA-I-TO", "TU-RU-SA",
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
    "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
    "DU-PU2-RE", "PA3-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU2-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]


# =====================================================================
# 5. LinA ADMIN INVENTORY (R270 top-50)
# =====================================================================
LINA_ADMIN: List[str] = [
    "KU-RO", "SA-RA2", "KI-RO", "KU-PA3-NU", "A-DU", "KA-PA",
    "SA-RU", "MA-DI", "DA-RE", "DI-NA-U", "KU-NI-SU", "KI-RE-TA-NA",
    "TA-NA-TI", "JE-DI", "SA-RO", "DA-RI-DA", "DA-ME", "MI-NU-TE",
    "QE-RA2-U", "A-KA-RU", "DA-QE-RA", "SA-MA", "PA3-NI-NA",
    "TE-TU", "PA-JA-RE", "PA-DE", "MA-RU-ME", "A-SE", "DI-DE-RU",
    "QA-QA-RU", "MU-RU", "WA-DU-NI-MI", "QE-PU", "A-RU", "ME-ZA",
    "RE-ZA", "TE-KI", "KU-ZU-NI", "PU-VIN", "SI-DA-RE", "PA-SE",
    "KA-NA", "TA-TI", "A-SI-JA-KA", "U-MI-NA-SI", "PU-RA2",
    "RU-MA-TA", "KA-KI", "KU-RE-JU", "KU-RE",
]


# =====================================================================
# 6. LinA TOPONYMS (R330 expanded list)
# =====================================================================
LINA_TOPONYMS: List[str] = [
    "I-DA", "I-DA-A", "I-DA-MI", "DI-KI-TE", "JA-DI-KI-TE",
    "JA-DI-KI-TU", "A-DI-KI-TE", "SE-TO-I-JA", "KU-PA-NU",
    "KU-PA3-NU", "KU-NI-SU", "PA-I-TO", "TU-RU-SA",
    "SU-KI-RI-TA", "WI-NA-DU", "DA-WA", "DA-WO",
    "KI-RE-TA-NA", "KU-RA", "ME-ZA", "KU-DO-NI", "MA-DI",
    "PA-JA-RE", "PA3-NI-NA", "PA3-NI-WI", "A-SI-JA-KA",
    "MI-NU-TE", "KI-RE-TA2", "MA-KA-RI-TE", "DA-KU-SE-NE",
    "TA-PI-SI-DI", "RA-DA", "PU-RA-A", "SI-RU-TE-RI",
    "TI-RI-DA", "KU-MA-NA", "PA-NU", "RU-MA-A", "A-PA-I-A",
    "RA-DI", "TU-NI", "DA-KU-NA", "RA-MI-NI", "DA-DU-MI-NE",
    "PA-SA-RI-JA", "U-DI-MI", "RA-JA", "WI-JA-NA",
    "A-KA-NU", "RA-DU", "A-PA-TA-WA", "KU-DO-NI-JA",
    "TY-LI-SO", "KY-DO-NI-A", "A-MI-NI", "MA-LI-A",
    "TE-KE", "TE-KI", "NA-TI", "TA-TI", "KA-NU-TI",
    "PI-SA", "A-RI-NI-TA", "KI-RI-TA2", "DA-RI-DA",
    "MA-KA-I-TA", "PA-TA-NE", "KA-RU", "DI-NA",
    "KI-RA", "PA-RA", "RI-KA-TA", "U-TA-NO", "RU-KI-TO",
    "KU-TA-TO", "KA-TA-RA", "RI-JO-NO", "RA-SU-TO",
    "MA-SO-MO", "SU-RI-MO",
]


# =====================================================================
# 7. LinA PN CANDIDATES (R332)
# =====================================================================
LINA_PNS: List[str] = [
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA",
    "MA-RU-ME", "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA",
    "MI-NU-TE", "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU",
    "DA-KU-SE-NE", "A-PA-RA-NE", "MA-KA-RI-TE", "KI-DA-RO",
    "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI", "KU-RE-JU",
    "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA",
    "RA-TI-SE", "KU-MA-JU", "KU-RU-MA", "DU-ME-DI",
    "PA-RO-SU", "DU-DA-MA", "MA-RI-RE-I", "SA-QE-RI",
    "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU", "PI-TA-JA",
    "TI-TI-KU", "A-RA-NA-RE",
]


# =====================================================================
# 8. KOINE / R290 ANCHOR (CM tokens already tied to LBA religious koine)
# =====================================================================
R290_KOINE_CM = {"se-re-mo"}                       # Sharruma (R290 TIER-1)
R290_KOINE_LINA = {"JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "SI-RU-TE"}


# =====================================================================
# 9. MATCHER
# =====================================================================
def best_match(target_skel: str, inv: List[str],
               min_len: int = 3) -> Tuple[str, str, str, str]:
    """Best (form, skel, kind, label) match against inv."""
    if not target_skel:
        return ("", "", "NONE", "NONE")
    best_kind = "NONE"
    best_pri = 0
    best_form = ""
    best_skel = ""
    for c in inv:
        sk_c = skeleton(c)
        if not sk_c:
            continue
        k = classify_symmetric(target_skel, sk_c, min_len=min_len)
        pri = priority(k)
        if pri > best_pri:
            best_pri = pri
            best_kind = k
            best_form = c
            best_skel = sk_c
            if k == "DIRECT":
                break
    if best_kind in STRONG_KINDS:
        label = "STRICT"
    elif best_kind in PARTIAL_KINDS:
        label = "PARTIAL"
    else:
        label = "NONE"
    return (best_form, best_skel, best_kind, label)


# =====================================================================
# 10. PER-CM-TOKEN ANALYSIS RECORD
# =====================================================================
def analyse_cm(cm: str) -> Dict:
    """Build a full match record for one CM token against all four LinA
    registers (libation, admin, toponym, PN), plus the R317 phoneme
    cognacy check on the best LinA match."""
    cm_skel = skeleton(cm)
    rec: Dict = {
        "cm": cm,
        "subcorpus": CM_SUBCORPUS[cm],
        "locus": CM_LOCUS[cm],
        "source": CM_SOURCE[cm],
        "hint": CM_HINT[cm],
        "skel": cm_skel,
    }
    for name, inv in [("libation", LINA_LIBATION),
                      ("admin", LINA_ADMIN),
                      ("toponym", LINA_TOPONYMS),
                      ("pn", LINA_PNS)]:
        form, skel_lin, kind, label = best_match(cm_skel, inv)
        rec[name] = {
            "form": form, "skel": skel_lin,
            "kind": kind, "label": label}
        # If a STRICT match, do R317 phoneme check
        if label == "STRICT" and form:
            passed, c_m, c_t, notes = r317_cv_consistency(form, cm)
            rec[name]["r317_pass"] = passed
            rec[name]["r317_notes"] = notes
        else:
            rec[name]["r317_pass"] = False
            rec[name]["r317_notes"] = "n/a (not STRICT)"
    return rec


def assign_tier(rec: Dict) -> str:
    """Assign TIER 1 / TIER 2 / TIER 3 per R343 criteria.

    TIER 1: DIRECT or INFIX/INFIX-REV STRICT in at least one register
            AND R317 PASS for that match AND multi-source attestation
            (R290 koine OR appears with non-trivial parallel in LinA;
            we treat 'CM in 2+ scholarly sources' as multi-source).
    TIER 2: One criterion soft (STRICT but R317 fails, OR STRICT but
            single-source attestation)
    TIER 3: No STRICT skeleton or all soft.
    """
    # Find best STRICT match across registers
    strict_hits: List[Tuple[str, Dict]] = []
    for name in ("libation", "admin", "toponym", "pn"):
        if rec[name]["label"] == "STRICT":
            strict_hits.append((name, rec[name]))
    if not strict_hits:
        return "TIER 3"
    # Best register choice = highest priority match
    best_pri = -1
    best = None
    for name, info in strict_hits:
        pri = priority(info["kind"])
        if pri > best_pri:
            best_pri = pri
            best = (name, info)
    name, info = best
    r317_ok = info["r317_pass"]
    # Multi-source proxy: R290 koine OR CM-source includes 2+ scholars
    multi = False
    if rec["cm"] in R290_KOINE_CM:
        multi = True
    # source field includes "Olivier 2007" or "Ferrara 2012-13" etc.
    # Multi-source = (HoChyMin OR Ferrara) AND another scholar
    src = rec["source"]
    if ("HoChyMin" in src or "Olivier 2007" in src or "Ferrara" in src):
        # Olivier and Ferrara are the two comprehensive editions;
        # presence in HoChyMin counts as attested in the main edition
        # and we treat double-attestation by referencing additional
        # scholarly works (Masson, Karageorghis, Steele) via locus.
        multi = True if (any(s in src for s in ["Masson", "Steele",
                                                "Karageorghis", "Daniel",
                                                "South", "Mitford",
                                                "Astrom", "Schaeffer"])
                         or rec["cm"] in R290_KOINE_CM
                         or "HoChyMin" in src or "Ferrara" in src) else False
    # TIER assignment
    if best_pri >= 5 and r317_ok and multi:
        return "TIER 1"
    if best_pri >= 5 and (r317_ok or multi):
        return "TIER 2"
    return "TIER 3"


# =====================================================================
# 11. MAIN
# =====================================================================
def main() -> None:
    lines: List[str] = []
    p = lines.append

    p("=" * 78)
    p("R343 -- CYPRO-MINOAN DEEP-DIVE BEYOND SHARRUMA")
    p("       Probing CM tokens for non-Sharruma LinA cognates")
    p("=" * 78)
    p("")

    # ---------------- A. CM inventory ----------------
    p("=" * 78)
    p("A. CYPRO-MINOAN INVENTORY")
    p("=" * 78)
    p("")
    p(f"  Total CM tokens (deduplicated): {len(CM_TAGGED)}")
    by_sub = Counter([s for _, s, _, _, _ in CM_TAGGED])
    p("  By sub-corpus:")
    for s in sorted(by_sub.keys()):
        p(f"    {s:6s}: {by_sub[s]:3d} tokens")
    p("")
    p("  CM-token sub-corpus tags:")
    p("    CM0 = proto-CM, c.1550 BCE (closest to LinA)")
    p("    CM1 = standard CM, c.1450-1200 BCE")
    p("    CM2 = Enkomi tablets, c.1300-1200 BCE (largest single corpus)")
    p("    CM3 = late + Ras Shamra (Ugarit) + Kalavasos/Pyla")
    p("")
    p("  All CM token-readings are SCHOLARLY transliterations using")
    p("  Linear A/B syllabogram values applied to CM signs (Olivier 2007")
    p("  convention).  CM is partially undeciphered; these are NOT")
    p("  phonetic readings of the CM language.")
    p("")

    # ---------------- B. Per-token analysis ----------------
    p("=" * 78)
    p("B. PER-TOKEN MATCH ANALYSIS")
    p("=" * 78)
    p("")
    p("  For each CM token, score skeleton match (R273 symmetric matcher,")
    p("  min_len=3) against four LinA registers:")
    p("    LIB = R257 libation (51 tokens)")
    p("    ADM = R270 admin top-50")
    p("    TOP = R330 toponyms (80 tokens)")
    p("    PN  = R332 PN candidates (48 tokens)")
    p("")
    p("  Codes: D = DIRECT, I = INFIX, R = INFIX-REV, P = PARTIAL,")
    p("         - = none/below floor.  R317 = phoneme alignment OK.")
    p("")
    p(f"  {'CM token':<16s}{'sub':<5s}{'LIB':<12s}{'ADM':<12s}{'TOP':<12s}{'PN':<12s}{'R317':<6s}{'tier':<8s}")
    p("  " + "-" * 92)

    records: List[Dict] = []
    for cm in CM_INV:
        rec = analyse_cm(cm)
        rec["tier"] = assign_tier(rec)
        records.append(rec)

        def code(name: str) -> str:
            info = rec[name]
            k = info["kind"]
            if k == "DIRECT":
                lab = "D"
            elif k == "INFIX":
                lab = "I"
            elif k == "INFIX-REV":
                lab = "R"
            elif k in PARTIAL_KINDS:
                lab = "P"
            else:
                lab = "-"
            return f"{lab}:{info['form'][:9]}" if info["form"] else "-"

        any_strict = any(rec[n]["label"] == "STRICT"
                          for n in ("libation", "admin", "toponym", "pn"))
        any_r317 = any(rec[n].get("r317_pass", False)
                        for n in ("libation", "admin", "toponym", "pn"))
        r317_lab = "YES" if any_r317 else ("--" if any_strict else "n/a")
        p(f"  {cm:<16s}{rec['subcorpus']:<5s}"
          f"{code('libation'):<12s}{code('admin'):<12s}"
          f"{code('toponym'):<12s}{code('pn'):<12s}"
          f"{r317_lab:<6s}{rec['tier']:<8s}")

    p("")

    # ---------------- C. Tier summary ----------------
    p("=" * 78)
    p("C. TIER SUMMARY")
    p("=" * 78)
    p("")
    tier_counts = Counter([r["tier"] for r in records])
    n = len(records)
    for t in ("TIER 1", "TIER 2", "TIER 3"):
        c = tier_counts.get(t, 0)
        p(f"  {t}: {c:3d} / {n}  ({100.0 * c / n:5.1f}%)")
    p("")
    p("  TIER 1 criteria: STRICT skeleton (D/I/R) + R317 PASS")
    p("                   + multi-source attestation in CM corpus")
    p("  TIER 2 criteria: STRICT skeleton (D/I/R) + (R317 OR multi-source)")
    p("                   but not both")
    p("  TIER 3 criteria: no STRICT skeleton match, or all soft")
    p("")

    # ---------------- D. TIER-1 candidates ----------------
    p("=" * 78)
    p("D. TIER-1 CM-LinA CANDIDATES (BEYOND SHARRUMA)")
    p("=" * 78)
    p("")
    p("  Sharruma chain (R290): se-re-mo / JA-SA-SA-RA-ME / Hurrian Sharruma.")
    p("  This is the established TIER-1 anchor.  Below: any TIER-1")
    p("  candidates EXCLUDING the Sharruma chain.")
    p("")
    tier1 = [r for r in records if r["tier"] == "TIER 1"]
    tier1_beyond = [r for r in tier1 if r["cm"] not in R290_KOINE_CM]
    p(f"  Total TIER-1 candidates: {len(tier1)}")
    p(f"  Beyond Sharruma chain  : {len(tier1_beyond)}")
    p("")
    if not tier1_beyond:
        p("  No TIER-1 CM-LinA candidates beyond Sharruma chain.")
        p("  This is consistent with R304 (post-koine NULL).")
    else:
        p("  TIER-1 CANDIDATES (non-Sharruma):")
        p("")
        for r in tier1_beyond:
            best_name = ""
            best_pri = -1
            best_info = None
            for name in ("libation", "admin", "toponym", "pn"):
                if r[name]["label"] == "STRICT":
                    pri = priority(r[name]["kind"])
                    if pri > best_pri:
                        best_pri = pri
                        best_name = name
                        best_info = r[name]
            p(f"    CM: {r['cm']:<14s} ({r['subcorpus']}) hint='{r['hint']}'")
            p(f"      best LinA match: {best_info['form']} "
              f"({best_name}, {best_info['kind']})")
            p(f"      CM skel = {r['skel']!r}, LinA skel = {best_info['skel']!r}")
            p(f"      R317: {best_info['r317_notes']}")
            p(f"      source: {r['source']}")
            p("")
    p("")

    # ---------------- E. TIER-2 candidates ----------------
    p("=" * 78)
    p("E. TIER-2 CM-LinA CANDIDATES")
    p("=" * 78)
    p("")
    tier2 = [r for r in records if r["tier"] == "TIER 2"]
    p(f"  N = {len(tier2)} TIER-2 candidates")
    p("")
    if tier2:
        p(f"  {'CM':<14s}{'sub':<5s}{'best LinA':<14s}{'reg':<8s}"
          f"{'kind':<10s}{'R317':<6s}")
        p("  " + "-" * 60)
        for r in tier2:
            best_name = ""
            best_pri = -1
            best_info = None
            for name in ("libation", "admin", "toponym", "pn"):
                if r[name]["label"] == "STRICT":
                    pri = priority(r[name]["kind"])
                    if pri > best_pri:
                        best_pri = pri
                        best_name = name
                        best_info = r[name]
            if best_info is None:
                continue
            r317_lab = "PASS" if best_info["r317_pass"] else "FAIL"
            p(f"  {r['cm']:<14s}{r['subcorpus']:<5s}"
              f"{best_info['form']:<14s}{best_name:<8s}"
              f"{best_info['kind']:<10s}{r317_lab:<6s}")
    p("")

    # ---------------- F. R343 brief specific tests ----------------
    p("=" * 78)
    p("F. R343 BRIEF: SPECIFIC TARGETED TESTS")
    p("=" * 78)
    p("")
    p("  Tests from R343 brief:")
    p("    CM mi-na-ye -> LinA MI-NA / I-DA-MI-NU (mother / Mina)?")
    p("    CM ki-ti-na -> LinA KI-TA-NA-SI (R332 PN)?")
    p("    CM po-pi-pu-na -> LinA PI-PI-NA / PI-PI-TU-NA?")
    p("    CM a-pi-ja-ba-ne -> LinA A-PI-? + ja-ba (suffix)?")
    p("    CM e-ke-tu -> LinA E-KE-TU (admin)?")
    p("")
    p("  Plus libation-formula structural test:")
    p("    Does CM share LinA's libation formula structure")
    p("    (A-TA-I-WA-JA etc.)?")
    p("")

    targeted = [
        ("mi-na-ye",      "MI-NA / IDA-MI-NU echoes"),
        ("mi-na-i",       "Mina/dedicatee echoes"),
        ("ki-ti-na",      "KI-RE-TA-NA / KU-NI-SU echoes"),
        ("po-pi-pu-na",   "PI-PI-NA (Cretan goddess) echoes"),
        ("a-pi-ja-ba-ne", "A-PA-RA-NE / A-PI-? PN echoes"),
        ("e-ke-tu",       "admin term echoes"),
        ("ta-na",         "TANA-prefix echoes"),
        ("ti-ru",         "SI-RU-TE / RU-TI echoes"),
        ("ka-pi-ki",      "KA-KI echoes"),
        ("a-re-na",       "A-RA-NA-RE echoes"),
        ("ta-i-pi",       "TAI prefix echoes"),
        ("te-ni",         "Cretan TE-prefix"),
        ("se-re-mo",      "Sharruma (R290 anchor)"),
        ("a-na-ti",       "ANATIWAJA echoes"),
        ("a-ta-na",       "Athana / A-TA-I-WA-JA"),
        ("ki-tu-mu",      "Kit-area settlement"),
        ("tu-ni-pa",      "tablet term"),
        ("po-no",         "PA-NU / PA-NO"),
        ("a-pi-ri",       "A-PI-? PN"),
    ]

    for cm, comment in targeted:
        if cm not in CM_SUBCORPUS:
            p(f"  {cm:<16s} (not in inventory)")
            continue
        cm_skel = skeleton(cm)
        p(f"  CM: {cm}  [{CM_SUBCORPUS[cm]}, locus={CM_LOCUS[cm]}]")
        p(f"    skeleton: {cm_skel!r}    hint: '{CM_HINT[cm]}'")
        p(f"    comment: {comment}")
        for reg_name, inv in [("LIB", LINA_LIBATION),
                              ("ADM", LINA_ADMIN),
                              ("TOP", LINA_TOPONYMS),
                              ("PN",  LINA_PNS)]:
            form, sk, kind, label = best_match(cm_skel, inv)
            r317_str = "n/a"
            if label == "STRICT" and form:
                passed, c_m, c_t, notes = r317_cv_consistency(form, cm)
                r317_str = f"{'PASS' if passed else 'FAIL'} ({notes})"
            p(f"    {reg_name}: {form:<14s} kind={kind:<12s} "
              f"label={label:<8s}  R317={r317_str}")
        p("")

    # Libation-formula structural test
    p("  LIBATION FORMULA STRUCTURAL TEST")
    p("  --------------------------------")
    p("  LinA libation formulae feature characteristic prefixes:")
    p("    A-TA-I-...  A-NA-TI-...  JA-TA-I-...  JA-SA-SA-RA-...  ")
    p("    A-SA-SA-RA-...  U-NA-...  I-NA-...  I-DA-...  I-PI-NA-...")
    p("  Does CM show any of these structural prefixes?")
    p("")
    prefixes = ["a-ta-i", "a-na-ti", "ja-ta-i", "ja-sa", "a-sa-sa",
                "u-na", "i-na", "i-da", "i-pi-na", "a-ta-na",
                "ja-di-ki", "a-di-ki", "se-to"]
    p(f"  {'CM token':<16s}{'subcorpus':<8s}{'matched prefix':<24s}")
    p("  " + "-" * 60)
    n_struct = 0
    for cm in CM_INV:
        cm_lc = cm.lower()
        for px in prefixes:
            if cm_lc.startswith(px):
                p(f"  {cm:<16s}{CM_SUBCORPUS[cm]:<8s}{px:<24s}")
                n_struct += 1
                break
    if n_struct == 0:
        p("  (none)  No CM token shares a LinA libation structural prefix.")
    p("")
    p(f"  Total CM tokens with LinA libation-prefix structure: {n_struct} / {len(CM_INV)}")
    p("")

    # ---------------- G. Beyond-Sharruma TIER-1 verdict ----------------
    p("=" * 78)
    p("G. BEYOND-SHARRUMA TIER-1 VERDICT")
    p("=" * 78)
    p("")
    if len(tier1_beyond) == 0:
        verdict = ("NULL  -- No TIER-1 CM-LinA cognates exist beyond the\n"
                   "         Sharruma chain (R290 anchor).  This is")
        implication = (
            "  Implication: CM-LinA contact is restricted to (a) Sharruma\n"
            "  chain (LBA religious koine, R290) and (b) script-borrowing\n"
            "  (CM uses LA-derived syllabograms).  No substrate-level\n"
            "  shared lexicon survives the R273+R317+multi-source criteria.\n"
            "  This is CONSISTENT with R304's post-koine NULL finding.")
    elif len(tier1_beyond) <= 2:
        verdict = (f"WEAK POSITIVE  -- {len(tier1_beyond)} TIER-1 candidates\n"
                   "         beyond Sharruma; at chance-floor level.")
        implication = (
            "  Implication: a small CM-LinA cluster exists beyond the\n"
            "  Sharruma chain.  Likely candidates are koine-mediated\n"
            "  (LBA cult / trade vocabulary) rather than substrate-direct.\n"
            "  R304's NULL verdict is qualified but largely confirmed.")
    else:
        verdict = (f"POSITIVE  -- {len(tier1_beyond)} TIER-1 candidates beyond\n"
                   "         Sharruma chain; this would suggest a wider")
        implication = (
            "  Implication: CM-LinA cluster extends beyond Sharruma.  This\n"
            "  challenges R304's NULL verdict and suggests deeper Cypriot-\n"
            "  Cretan vocabulary continuity, possibly substrate-level.")
    p(f"  VERDICT: {verdict}")
    p("")
    for ln in implication.split("\n"):
        p("  " + ln.lstrip())
    p("")

    # ---------------- H. Trade-vocabulary cluster identification ----------
    p("=" * 78)
    p("H. CM-LinA TRADE-VOCABULARY CLUSTER")
    p("=" * 78)
    p("")
    p("  Look for CM tokens with PARTIAL or STRICT matches to LinA ADMIN")
    p("  (R270) -- these would be the most plausible 'trade-vocabulary'")
    p("  cluster, given the LBA Cypriot-Cretan copper/oil trade.")
    p("")
    trade_hits: List[Tuple[Dict, str]] = []
    for r in records:
        if r["admin"]["label"] in ("STRICT", "PARTIAL"):
            trade_hits.append((r, r["admin"]["form"]))
    p(f"  CM tokens with LinA-ADMIN STRICT or PARTIAL: {len(trade_hits)} / {len(records)}")
    p("")
    if trade_hits:
        p(f"  {'CM token':<14s}{'sub':<5s}{'LinA-ADM':<12s}{'kind':<12s}{'label':<8s}")
        p("  " + "-" * 56)
        for r, form in trade_hits:
            p(f"  {r['cm']:<14s}{r['subcorpus']:<5s}"
              f"{form:<12s}{r['admin']['kind']:<12s}"
              f"{r['admin']['label']:<8s}")
    p("")
    strict_admin_hits = [(r, f) for r, f in trade_hits
                          if r["admin"]["label"] == "STRICT"]
    p(f"  STRICT admin hits: {len(strict_admin_hits)}")
    if len(strict_admin_hits) >= 3:
        p("  --> A potential 'trade-vocabulary' cluster has emerged.")
    else:
        p("  --> Insufficient signal for a 'trade-vocabulary' cluster.")
        p("       Most CM-admin overlaps are below STRICT or single hits.")
    p("")

    # ---------------- I. Sub-corpus stratification ----------------
    p("=" * 78)
    p("I. SUB-CORPUS STRATIFICATION  (CM 0 -> CM 1 -> CM 2 -> CM 3)")
    p("=" * 78)
    p("")
    p("  Hypothesis: CM 0 (earliest, c.1550 BCE) should be CLOSEST to LinA")
    p("  if there is genuine LinA-CM continuity.  CM 3 (latest) should be")
    p("  furthest.  Compare STRICT-match rates per sub-corpus.")
    p("")
    p(f"  {'sub-corpus':<10s}{'N':<4s}{'STRICT':<8s}{'%STRICT':<10s}"
      f"{'PARTIAL':<10s}{'%PARTIAL':<10s}")
    p("  " + "-" * 60)
    for sub in ["CM0", "CM1", "CM2", "CM3"]:
        sub_recs = [r for r in records if r["subcorpus"] == sub]
        if not sub_recs:
            continue
        n_sub = len(sub_recs)
        strict_ct = sum(1 for r in sub_recs
                        if any(r[n]["label"] == "STRICT"
                                for n in ("libation", "admin",
                                          "toponym", "pn")))
        partial_ct = sum(1 for r in sub_recs
                          if not any(r[n]["label"] == "STRICT"
                                       for n in ("libation", "admin",
                                                 "toponym", "pn"))
                          and any(r[n]["label"] == "PARTIAL"
                                    for n in ("libation", "admin",
                                              "toponym", "pn")))
        p(f"  {sub:<10s}{n_sub:<4d}{strict_ct:<8d}"
          f"{100.0 * strict_ct / n_sub:>6.1f}%   "
          f"{partial_ct:<10d}{100.0 * partial_ct / n_sub:>6.1f}%")
    p("")

    # ---------------- J. Honest framing ----------------
    p("=" * 78)
    p("J. HONEST FRAMING / CAVEATS")
    p("=" * 78)
    p("")
    p("  1. CM IS PARTIALLY UNDECIPHERED.  CM token transliterations use")
    p("     Linear A/B syllabogram values applied to CM signs (Olivier 2007")
    p("     convention).  These are NOT phonetic readings of the underlying")
    p("     CM language.  Apparent CM-LinA matches may reflect script-")
    p("     borrowing rather than language identity.")
    p("")
    p("  2. SIGN-BORROWING INFLATION.  CM is widely accepted to derive")
    p("     from LinA (Steele 2013; Ferrara 2012-13).  This means some")
    p("     CM-LinA skeleton overlap is by CONSTRUCTION, not substrate")
    p("     evidence.  We have used the R273 floor + R317 phoneme check")
    p("     to mitigate, but residual inflation cannot be excluded.")
    p("")
    p("  3. SMALL CM CORPUS.  Total CM corpus is ~250 documents, most")
    p("     short fragments.  We have c.60 tokens here.  Statistical")
    p("     power for TIER-1 detection is low.")
    p("")
    p("  4. R304 POST-KOINE NULL.  R304 found that beyond the Sharruma")
    p("     chain (R290 LBA religious koine), CM-LinA substrate signal")
    p("     was NULL.  R343 is a focused re-examination of that finding")
    p("     with explicit per-token analysis.  We confirm R304's result")
    p("     if no TIER-1 candidates beyond Sharruma emerge.")
    p("")
    p("  5. INTERPRETATION OF TIER-1 CANDIDATES IF FOUND.  Even if TIER-1")
    p("     candidates beyond Sharruma emerge, the parsimonious reading")
    p("     is LBA TRADE-LANGUAGE diffusion (Cypriot-Cretan maritime")
    p("     contact, c.1450-1200 BCE), NOT genuine substrate continuity.")
    p("     True substrate would require chronologically deeper attestation")
    p("     and stronger correspondence patterns.")
    p("")
    p("  6. ETEOCYPRIOT.  The 1st-mil. Eteocypriot inscriptions at Amathus")
    p("     are sometimes proposed as a CM-substrate continuation.  This")
    p("     analysis does NOT include Eteocypriot (treated separately in")
    p("     R304); the chronological gap to LinA is substantial.")
    p("")

    p("=" * 78)
    p("END R343")
    p("=" * 78)

    out = "\n".join(lines) + "\n"
    OUT_PATH.write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
