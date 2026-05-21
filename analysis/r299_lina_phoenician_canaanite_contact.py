#!/usr/bin/env python3
"""
R299 -- LinA / PHOENICIAN-CANAANITE (NW SEMITIC) CONTACT TEST
=============================================================

Goal
----
The LBA Eastern Mediterranean was a maritime network in which Aegean (Minoan +
Mycenaean), Cypriot, Levantine (Ugarit, Byblos, Tyre, Sidon), and Egyptian
centres traded extensively.  Phoenician / Canaanite NW Semitic was the spoken
language of the Levantine coast in the period contemporaneous with LinA
(c.1800-1450 BCE; Middle Bronze Age and early Late Bronze Age).

Test: do LinA libation / admin tokens show Phoenician / Canaanite (NW Semitic)
substrate or loan signal?

If YES (significant match rate):
  - Either Levantine trade-loans entered LinA admin
  - Or LinA has unexpected Semitic substrate
If NO (chance-floor only):
  - LinA is genuinely NOT in direct lexical contact with NW Semitic
  - Supports the Aegean-Anatolian-isolated model from R207 / R273 / R286

Method
------
Score skeleton match between Phoenician / Canaanite (NW Semitic) inventory
and LinA libation + LinA admin tokens, using R273's symmetric matcher
(min_skel_len = 3 applied to BOTH sides; STRONG = DIRECT / INFIX / INFIX-REV).

Negative control: Sumerian-Akkadian inventory (R252).  R285 showed
Sumerian-Akkadian ranked 7/7 on LinA-LIBATION phonotactic z-score, i.e.
behaves as a chance-floor reference for Mesopotamian substrate that should
NOT match LinA.  The Sumerian-Akkadian comparison gives us the chance-floor
baseline: if Phoenician matches LinA at roughly the same rate, then the
Phoenician match is also chance-floor and there is no contact signal.

Test:
  - LinA-LIBATION x Phoenician/Canaanite   STRICT and LENIENT
  - LinA-LIBATION x Sumerian-Akkadian      STRICT and LENIENT (control)
  - LinA-ADMIN    x Phoenician/Canaanite   STRICT and LENIENT
  - LinA-ADMIN    x Sumerian-Akkadian      STRICT and LENIENT (control)
  - Differentials and Fisher exact tests

Expected
--------
- NULL result (Phoenician ~ Sumerian-Akkadian): supports Aegean-Anatolian
  isolated LinA.  The 3-stratum model L0/L1/L2 (Aegean / Anatolian / Pre-Greek)
  does NOT need a 4th L3 Levantine-trade-loan stratum.

- Small positive (Phoenician > Sumerian by ~5-10pp): consistent with
  documented Levantine LBA trade contact (Bourriau 1991, Sherratt 1998,
  Stager 2001).  Trade-loan-only, not substrate-level.

- Significant positive (Phoenician >> Sumerian, p <= 0.05): would shift the
  substrate model and require an L3 Levantine-trade-loan stratum.

Honest framing
--------------
- LinA-attested sites like Akrotiri (Thera), Knossos have artistic evidence
  of Levantine contact (Egyptian-style frescoes, Cypriot pottery, possibly
  Levantine craftsmen at Akrotiri).
- BUT extensive trade contact doesn't necessarily produce substrate loans.
- Phoenician / Canaanite influence on Mycenaean Greek (in LinB) is minimal
  (mostly admin loans like khrusos "gold", and some plant names).
- Predicted: small positive signal, but not substrate-level.

Sources
-------
- Olmo Lete & Sanmartin 2003.  A Dictionary of the Ugaritic Language in the
  Alphabetic Tradition (DULAT).  Leiden: Brill.
- Donner & Roellig 1962-2002.  Kanaanaeische und Aramaeische Inschriften
  (KAI).  Wiesbaden: Harrassowitz.
- Pardee, D. 2002.  Ritual and Cult at Ugarit.  Atlanta: SBL.
- Mayer, W. 1980.  Studien zur Hethitischen und Ugaritischen Religion.
- Bourriau, J. 1991.  "Patterns of change in Levantine pottery in Aegean
  Bronze Age".
- Sherratt, S. 1998.  "Sea Peoples and the economic structure of the late
  second millennium in the Eastern Mediterranean", in Mediterranean Peoples
  in Transition, ed. S. Gitin et al., 292-313.
- Stager, L. 2001.  "Phoenicia in the LBA: archaeological and textual data".
- van Soldt 1991 (Akkadian at Ugarit), Sivan 2001 (Grammar of NW Semitic).

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output:
  E:/OneDrive/Coding/LinA/analysis/r299_lina_phoenician_canaanite_contact_results.txt

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple


# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = (ROOT / "analysis"
            / "r299_lina_phoenician_canaanite_contact_results.txt")


# -----------------------------------------------------------------
# 1.  LinA LIBATION INVENTORY  (R257; 51 tokens; lifted verbatim from R273)
# -----------------------------------------------------------------
LIBATION_TOKENS: List[str] = [
    # HEADER
    "A-TA-I-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-WA-JA", "JA-TA-I-U-JA",
    "TA-NA-I-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    # THEONYM
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "SI-RU-TE",
    # TOPONYM (in libation register)
    "I-DA", "I-DA-A", "I-DA-MI", "SE-TO-I-JA",
    "KU-PA-NU", "KU-NI-SU", "PA-I-TO", "TU-RU-SA",
    # CULT_VERB
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
    "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
    # APPELL
    "DU-PU2-RE", "PA3-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU2-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]


# -----------------------------------------------------------------
# 2.  LinA ADMIN INVENTORY  (R270 top-50; lifted verbatim from R285)
# -----------------------------------------------------------------
ADMIN_TOKENS: List[str] = [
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


# -----------------------------------------------------------------
# 3.  PHOENICIAN / CANAANITE (NW SEMITIC) INVENTORY  (~95 tokens)
# -----------------------------------------------------------------
# Sources:
#   - DULAT (Olmo Lete & Sanmartin 2003)
#   - KAI (Donner & Roellig)
#   - Pardee 2002 Ritual and Cult at Ugarit
#   - van Soldt 1991, Sivan 2001
#   - Hoftijzer & Jongeling 1995 (Dictionary of NW Semitic Inscriptions)
# Romanisations follow standard Ugaritic / Phoenician transcription.
# 'sh' = shin, 'h' = he or het, 'q' = qoph, ''' = aleph/ayin (silenced),
# 'kh' = kaph/khaf.  These are normalised by the skeleton() function.
PHOENICIAN_CANAANITE_FORMS: List[str] = [
    # ---------- THEONYMS (Ugaritic / Phoenician / Canaanite) ----------
    "El",          # supreme deity, head of pantheon (Ugaritic 'il)
    "Elyon",       # epithet 'most high'
    "Baal",        # storm god, principal active deity ('Lord')
    "Baalat",      # consort
    "Baalshamem",  # 'Lord of heavens'
    "Baalzebub",   # 'Lord of flies' (Ekron oracle)
    "Baalhammon",  # Carthaginian variant
    "Baalmelqart", # Tyrian 'Lord-king-of-the-city'
    "Asherah",     # consort of El (Ugaritic Athirat)
    "Athirat",     # Ugaritic form of Asherah
    "Anat",        # warrior-goddess
    "Astarte",     # love-war goddess (Ishtar parallel)
    "Ashtoret",    # alt. transcription of Astarte
    "Dagon",       # grain god
    "Mot",         # death god
    "Yamm",        # sea god (rival of Baal)
    "Reshef",      # plague / war god
    "Shapshu",     # sun god (Ugaritic; cognate Shemesh)
    "Shemesh",     # sun god (Phoenician)
    "Yarikh",      # moon god
    "Kothar",      # craftsman god
    "Adonis",      # dying-young god ('Adon, 'lord')
    "Eshmun",      # healer god (Sidonian)
    "Melqart",     # Tyrian city-king-god (Hercules-parallel)
    "Tanit",       # Carthaginian principal goddess
    "Adon",        # 'Lord' (theonym + appellative)
    "Pidray",      # storm-related minor goddess
    "Tallay",      # dew-goddess
    "Arsay",       # earth-related minor goddess
    "Horon",       # serpent / chthonic deity
    "Sakon",       # priestly title later theonymised
    # ---------- CULT VOCAB (NW Semitic) ----------
    "baal",        # 'lord/master' (root b-'-l)
    "krpn",        # 'cup' (libation vessel; Ugaritic)
    "skn",         # 'rite/festival' (also stele, statue)
    "mlk",         # 'king' (also Molk-rite for child sacrifice)
    "qdsh",        # 'holy' (root q-d-sh; Phoenician qdsh)
    "zbl",         # 'exalted' (epithet of Baal: zbl b'l 'ars)
    "ebed",        # 'servant' (root '-b-d)
    "abdi",        # 'servant of' (in PN; Ugaritic 'bd)
    "abdimilki",   # 'servant of Milki' (theophoric)
    "ndr",         # 'vow'
    "zbh",         # 'sacrifice' (Phoenician zbh)
    "nrr",         # 'lamp' (cult-lamp)
    "shalom",      # 'peace/wholeness' (s-l-m root)
    "salam",       # variant transcription
    "shema",       # 'hear/listen' (cult invocation)
    "shemesh",     # already in theonyms but used appellatively too
    "kohen",       # 'priest' (Phoenician khn)
    "khanan",      # 'be gracious' (theophoric in personal names)
    "barakh",      # 'bless' (root b-r-k)
    "mizbeah",     # 'altar' (root z-b-h)
    "mishkan",     # 'tabernacle/dwelling' (Phoen-Hebr root sh-k-n)
    "qadosh",      # 'holy one'
    "yahweh",      # divine name (Hebrew/Canaanite YHWH)
    "elohim",      # 'gods' (plural; Canaanite-Hebrew theonym)
    "shalom",      # cult greeting
    "shofar",      # 'horn-trumpet' (cult instrument)
    "kadesh",      # 'holy place' (cult site name)
    # ---------- TOPONYMS (Levantine LBA cities) ----------
    "Tyros",       # Tyre
    "Tyre",        # alt transcription
    "Sur",         # native Phoenician name of Tyre
    "Sidon",       # Sidon (Phoen. Sidon)
    "Gubl",        # native Phoenician name of Byblos
    "Byblos",      # Greek Byblos
    "Berytus",     # Beirut (Greek)
    "Beirut",      # Phoenician native
    "Akko",        # Acre
    "Akka",        # Akkadian variant
    "Tell-Akka",   # archaeological designation
    "Lebanon",     # mountain / region
    "Lebon",       # variant
    "Hazor",       # Galilee fortress
    "Megiddo",     # major LBA city
    "Qadesh",      # Kadesh-on-Orontes (battle 1274 BCE)
    "Aleppo",      # Halab
    "Halab",       # native Aleppo
    "Ugarit",      # principal Late Bronze Age Levantine city
    "Mtnu",        # Hurrian-Ugaritic name for Ugarit
    "Karkemish",   # Carchemish
    "Aradus",      # Arwad (island-city)
    "Arwad",       # native Arwad
    "Ekron",       # Philistine city (later 1st millennium)
    "Ashkelon",    # Philistine city
    "Ashdod",      # Philistine city
    "Gaza",        # Philistine city
    "Joppa",       # Yaffo
    "Yaffo",       # native Joppa
    "Beth-Shean",  # Egyptian-controlled LBA site
    "Tiphsah",     # river-crossing town
    "Tadmor",      # Palmyra
    # ---------- TRADE / ADMIN VOCABULARY ----------
    "knaan",       # 'Canaan' (Phoen knn for self-designation; merchant)
    "kena",        # short form
    "abrim",       # 'Hebrews/Eber' (across-river people)
    "ivri",        # alt transcription of 'Hebrew'
    "bazr",        # 'harvest' (root b-z-r)
    "smr",         # 'wool/garment' (root s-m-r)
    "krsn",        # 'carobs' (Phoenician trade-good)
    "tarshish",    # 'trade-ship/refinery' or distant trading place
    "kerem",       # 'vineyard'
    "zeit",        # 'olive'
    "iron",        # 'metal/iron' (Phoenician)
    "kesef",       # 'silver'
    "zahab",       # 'gold' (cognate Akk. khurasu)
    "khurasu",     # 'gold' (loaned Akk; appears in Phoen-Akk bilinguals)
    "yayin",       # 'wine'
    "shemen",      # 'oil'
    "qemach",      # 'flour'
    "lebanah",     # 'frankincense/incense'
    "qetoret",     # 'incense'
    "sefer",       # 'document/letter'
    "malakh",      # 'messenger'
    "shoter",      # 'official/scribe'
    "sar",         # 'chief/officer' (Phoen sr)
    "rab",         # 'great/chief'
    "abram",       # 'father is exalted' (theophoric)
    "ahimelek",    # 'brother of the king' (theophoric PN)
    "yotam",       # 'YH is perfect' (PN)
    # ---------- TEXTILE / COMMODITY (LBA trade goods) ----------
    "argaman",     # 'purple-dye' (Phoenician specialty)
    "tekhelet",    # 'blue-purple dye'
    "shasch",      # 'fine linen'
    "kuttonet",    # 'tunic' (Sem. *kutn-)
    "saddin",      # 'linen-cloth'
]


# -----------------------------------------------------------------
# 4.  SUMERIAN-AKKADIAN NEGATIVE-CONTROL INVENTORY (R252; lifted from R285)
# -----------------------------------------------------------------
SUMERIAN_AKKADIAN_FORMS: List[str] = [
    # Sumerian toponyms + Akkadian reflexes
    "Eridu", "Eridu", "Uruk", "Uruk", "Ur", "Uru", "Nippur",
    "Nippur", "Lagash", "Lagash", "Girsu", "Girsu", "Kish", "Kish",
    "Adab", "Adab", "Umma", "Umma", "Shuruppak", "Shuruppak",
    "Larsa", "Larsa", "Sippar", "Sippar", "Isin", "Isin",
    "Eshnunna", "Eshnunna", "Akkad", "Akkadu", "Mari", "Mari",
    "Babylon", "Babili", "Nineveh", "Ninua", "Ashur", "Ashur",
    "Der", "Der",
    # Sumerian admin + Akkadian reflex (where attested)
    "LUGAL", "sharru", "ENSI2", "ishshakku", "EN", "enu", "NIN",
    "beltum", "DUB-SAR", "tupsharru", "DUB", "tuppu", "AGRIG",
    "abarakku", "SUKKAL", "sukkallu", "E2-GAL", "ekallu", "UGULA",
    "aklu", "DI-KU5", "dayyanu", "MASKIM", "rabisu", "GIR3",
    "girru", "GAL", "rabu", "LU2", "awilu", "ARAD", "wardu",
    "GEME2", "amtu", "KI-EN-GI", "Shumeru", "NAM-LUGAL", "sharrutu",
    # Sumerian cult + Akkadian reflex
    "ME", "parsu", "GARZA", "parsu", "UDUG", "utukku", "LAMA",
    "lamassu", "E2", "bitu", "ESH3", "eshu", "ZIGGURAT",
    "ziqqurratu", "KU3", "ellu", "SANGA", "shangu", "ISHIB",
    "ishippu", "GUDU4", "pashishu", "MASHMASH", "mashmashu",
    "DINGIR", "ilu", "BARA2", "parakku", "EREN2", "eremu",
    "NAM-TAR", "namtaru", "ABZU", "apsu",
    # Sumerian theonyms + Akkadian reflex
    "An", "Anu", "Enlil", "Enlil", "Enki", "Ea", "Inanna", "Ishtar",
    "Utu", "Shamash", "Nanna", "Sin", "Ningirsu", "Ninurta",
    "Dumuzi", "Tammuz", "Ninhursag", "Ninhursag", "Ereshkigal",
    "Ereshkigal", "Nergal", "Nergal", "Nisaba", "Nisaba",
    "Asarluhi", "Asalluhi", "Gibil", "Gibil", "Ninmah", "Ninmah",
    "Lugalbanda", "Lugalbanda", "Gilgamesh", "Gilgamesh",
    "Geshtinanna", "Geshtinanna", "Ningal", "Ningal",
    "Damgalnuna", "Damkina",
]


# -----------------------------------------------------------------
# 5.  SKELETON  (R273 form -- LinA / Anatolian / NW-Semitic compatible)
# -----------------------------------------------------------------
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Consonant skeleton (mirrors R273 with NW-Semitic-friendly digraph
    handling: 'sh' -> single s, 'kh' -> k, etc.).  We use the more
    aggressive transcription normalisation from R252 because Phoenician,
    Ugaritic, and Akkadian transcriptions all share 'sh' / 'kh' / 'ch'
    digraph conventions and we want to compare them on a level field.
    """
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "")
    s = s.replace("'", "").replace("\"", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("kh", "k")
           .replace("sh", "s"))
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


# -----------------------------------------------------------------
# 6.  R273 SYMMETRIC MATCHER  (min_len applied to BOTH DIRECT and INFIX)
# -----------------------------------------------------------------
def classify_match(skel_a: str, skel_b: str, min_len: int = 3) -> str:
    """DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT > NONE.

    DIRECT and INFIX matches require BOTH skeletons to have length >= min_len.
    Short skeletons that match DIRECT-equality demote to DIRECT-LO (PARTIAL).
    """
    if not skel_a or not skel_b:
        return "NONE"

    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        else:
            return "DIRECT-LO"

    if skel_a in skel_b:
        if len(skel_a) >= min_len:
            return "INFIX"
        else:
            return "DRIFT-LO"

    if skel_b in skel_a:
        if len(skel_b) >= min_len:
            return "INFIX-REV"
        else:
            return "DRIFT-LO"

    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"

    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"

    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
PARTIAL_KINDS = {"SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"}


def match_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


def match_against_inventory(lina_token: str, inventory_forms: List[str],
                            min_len: int = 3
                            ) -> Tuple[str, str, str]:
    src_skel = skeleton(lina_token)
    if not src_skel:
        return ("NONE", "", "")
    best_kind = "NONE"
    best_form = ""
    best_form_skel = ""
    for form in inventory_forms:
        sk = skeleton(form)
        if not sk:
            continue
        k = classify_match(src_skel, sk, min_len)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_form = form
            best_form_skel = sk
            if best_kind == "DIRECT":
                break
    return (best_kind, best_form_skel, best_form)


def run_matching(forms: List[str], inventory: List[str],
                 min_len: int = 3):
    out = []
    for f in forms:
        kind, mf_skel, match_form = match_against_inventory(
            f, inventory, min_len)
        out.append({
            "token":      f,
            "skel":       skeleton(f),
            "skel_len":   len(skeleton(f)),
            "match_form": match_form,
            "match_skel": mf_skel,
            "kind":       kind,
            "label":      match_label(kind),
        })
    return out


def aggregate(matched_rows):
    n = len(matched_rows)
    m = sum(1 for r in matched_rows if r["label"] == "MATCHED")
    p = sum(1 for r in matched_rows if r["label"] == "PARTIAL")
    nf = n - m - p
    lenient = (m + p) / n if n else 0.0
    strict = m / n if n else 0.0
    return {
        "N": n,
        "matched": m,
        "partial": p,
        "notfound": nf,
        "lenient": lenient,
        "strict": strict,
    }


# -----------------------------------------------------------------
# 7.  STATISTICS  (stdlib only)
# -----------------------------------------------------------------
def chisq_2x2_yates(a, b, c, d) -> Tuple[float, float]:
    n = a + b + c + d
    if n == 0:
        return 0.0, 1.0
    row1 = a + b
    row2 = c + d
    col1 = a + c
    col2 = b + d
    expected = [
        row1 * col1 / n, row1 * col2 / n,
        row2 * col1 / n, row2 * col2 / n,
    ]
    observed = [a, b, c, d]
    chi2 = 0.0
    for o, ex in zip(observed, expected):
        if ex > 0:
            chi2 += (max(0.0, abs(o - ex) - 0.5) ** 2) / ex
    dof = 1
    if chi2 == 0:
        return 0.0, 1.0
    x = chi2 / dof
    h = 2.0 / (9.0 * dof)
    z = (x ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, p


def fisher_exact_2x2(a, b, c, d) -> float:
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b
    r2 = c + d
    c1 = a + c
    c2 = b + d
    if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0

    def log_choose(n, k):
        if k < 0 or k > n:
            return float("-inf")
        return (math.lgamma(n + 1) - math.lgamma(k + 1)
                - math.lgamma(n - k + 1))

    def log_prob(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if a_ < 0 or b_ < 0 or c_ < 0 or d_ < 0:
            return float("-inf")
        return (log_choose(r1, a_) + log_choose(r2, c_)
                - log_choose(n, c1))

    lp_obs = log_prob(a)
    lo = max(0, c1 - r2)
    hi = min(c1, r1)
    p_sum = 0.0
    for a_ in range(lo, hi + 1):
        lp = log_prob(a_)
        if lp <= lp_obs + 1e-12:
            p_sum += math.exp(lp)
    return min(1.0, p_sum)


def two_prop_z(p1: float, n1: int, p2: float, n2: int) -> Tuple[float, float]:
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p_pool = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return z, p


def fmt_pct(x):
    return f"{100 * x:5.1f}%"


def skel_length_distribution(forms: List[str]) -> Dict[int, int]:
    dist: Counter = Counter()
    for f in forms:
        dist[len(skeleton(f))] += 1
    return dict(sorted(dist.items()))


# -----------------------------------------------------------------
# 8.  BUILD REPORT
# -----------------------------------------------------------------
def build_report():
    lines = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R299 -- LinA / PHOENICIAN-CANAANITE (NW SEMITIC) CONTACT TEST")
    add(bar)
    add("")
    add("Question")
    add("--------")
    add("The LBA Eastern Mediterranean was a maritime network in which")
    add("Aegean (Minoan + Mycenaean), Cypriot, Levantine (Ugarit, Byblos,")
    add("Tyre, Sidon), and Egyptian centres traded extensively.  LinA")
    add("tablets (c.1800-1450 BCE) are contemporaneous with MBA / early LBA")
    add("Levantine activity.  Do LinA libation / admin tokens show")
    add("Phoenician / Canaanite (NW Semitic) substrate or loan signal?")
    add("")
    add("Method: R273 symmetric skeleton matcher (min_skel_len=3 applied")
    add("symmetrically to DIRECT, INFIX, INFIX-REV).  STRICT = MATCHED only;")
    add("LENIENT = MATCHED + PARTIAL.")
    add("")
    add("Inventories:")
    add(f"  Phoenician/Canaanite (NW Semitic):  {len(PHOENICIAN_CANAANITE_FORMS)} forms")
    add(f"  Sumerian-Akkadian (neg. control):    {len(SUMERIAN_AKKADIAN_FORMS)} forms")
    add(f"  LinA-LIBATION (R257):                {len(LIBATION_TOKENS)} tokens")
    add(f"  LinA-ADMIN (R270 top 50):            {len(ADMIN_TOKENS)} tokens")
    add("")

    # ---- A. Skeleton-length distributions of inventories ----
    add(bar)
    add("INVENTORY SKELETON-LENGTH DISTRIBUTION")
    add(bar)
    add("")
    pc_dist = skel_length_distribution(PHOENICIAN_CANAANITE_FORMS)
    sa_dist = skel_length_distribution(SUMERIAN_AKKADIAN_FORMS)
    add(f"  {'skel_len':<10s} {'Phoenician':>12s} {'Sumerian-Akk':>14s}")
    add("  " + "-" * 40)
    all_lens = sorted(set(list(pc_dist.keys()) + list(sa_dist.keys())))
    for L in all_lens:
        add(f"  {L:<10d} {pc_dist.get(L, 0):>12d} {sa_dist.get(L, 0):>14d}")
    add("")

    # Tokens with skeleton-length < 3 (cannot match STRONG at min_len=3)
    def short_count(dist, threshold):
        return sum(v for k, v in dist.items() if k < threshold)

    pc_short = short_count(pc_dist, 3)
    sa_short = short_count(sa_dist, 3)
    add(f"  Phoenician forms with skel<3 (cannot match STRONG at min=3): "
        f"{pc_short}/{len(PHOENICIAN_CANAANITE_FORMS)}")
    add(f"  Sumerian-Akk forms with skel<3 (cannot match STRONG at min=3): "
        f"{sa_short}/{len(SUMERIAN_AKKADIAN_FORMS)}")
    add("")

    # ---- B. Run all four matchings ----
    lib_pc = run_matching(LIBATION_TOKENS, PHOENICIAN_CANAANITE_FORMS,
                          min_len=3)
    lib_sa = run_matching(LIBATION_TOKENS, SUMERIAN_AKKADIAN_FORMS,
                          min_len=3)
    adm_pc = run_matching(ADMIN_TOKENS, PHOENICIAN_CANAANITE_FORMS,
                          min_len=3)
    adm_sa = run_matching(ADMIN_TOKENS, SUMERIAN_AKKADIAN_FORMS,
                          min_len=3)

    agg_lib_pc = aggregate(lib_pc)
    agg_lib_sa = aggregate(lib_sa)
    agg_adm_pc = aggregate(adm_pc)
    agg_adm_sa = aggregate(adm_sa)

    add(bar)
    add("MAIN RESULTS  (R273 symmetric matcher, min_len=3)")
    add(bar)
    add("")
    add(f"  {'comparison':<32s} {'N':>3s} | "
        f"{'MATCH':>5s} {'PART':>5s} {'NONE':>5s} | "
        f"{'STRICT':>8s} {'LENIENT':>8s}")
    add("  " + "-" * 76)

    for label, agg in [
        ("LinA-LIBATION x Phoenician",   agg_lib_pc),
        ("LinA-LIBATION x SumerianAkk",  agg_lib_sa),
        ("LinA-ADMIN    x Phoenician",   agg_adm_pc),
        ("LinA-ADMIN    x SumerianAkk",  agg_adm_sa),
    ]:
        add(f"  {label:<32s} {agg['N']:>3d} | "
            f"{agg['matched']:>5d} {agg['partial']:>5d} "
            f"{agg['notfound']:>5d} | "
            f"{fmt_pct(agg['strict']):>8s} {fmt_pct(agg['lenient']):>8s}")
    add("")

    # ---- C. Differentials ----
    add(bar)
    add("DIFFERENTIALS  (Phoenician minus Sumerian-Akkadian, in pp)")
    add(bar)
    add("")
    delta_lib_strict = agg_lib_pc["strict"] - agg_lib_sa["strict"]
    delta_lib_lenient = agg_lib_pc["lenient"] - agg_lib_sa["lenient"]
    delta_adm_strict = agg_adm_pc["strict"] - agg_adm_sa["strict"]
    delta_adm_lenient = agg_adm_pc["lenient"] - agg_adm_sa["lenient"]

    add(f"  LIBATION  STRICT  Phoenician - SumAkk = "
        f"{100 * delta_lib_strict:+6.1f} pp  "
        f"({fmt_pct(agg_lib_pc['strict'])} - "
        f"{fmt_pct(agg_lib_sa['strict'])})")
    add(f"  LIBATION  LENIENT Phoenician - SumAkk = "
        f"{100 * delta_lib_lenient:+6.1f} pp  "
        f"({fmt_pct(agg_lib_pc['lenient'])} - "
        f"{fmt_pct(agg_lib_sa['lenient'])})")
    add(f"  ADMIN     STRICT  Phoenician - SumAkk = "
        f"{100 * delta_adm_strict:+6.1f} pp  "
        f"({fmt_pct(agg_adm_pc['strict'])} - "
        f"{fmt_pct(agg_adm_sa['strict'])})")
    add(f"  ADMIN     LENIENT Phoenician - SumAkk = "
        f"{100 * delta_adm_lenient:+6.1f} pp  "
        f"({fmt_pct(agg_adm_pc['lenient'])} - "
        f"{fmt_pct(agg_adm_sa['lenient'])})")
    add("")

    # ---- D. Fisher exact and chi-square tests ----
    add(bar)
    add("STATISTICAL TESTS  (Phoenician vs SumerianAkkadian)")
    add(bar)
    add("")

    def fisher_block(agg_pc, agg_sa, label):
        a = agg_pc["matched"]
        b = agg_pc["N"] - a
        c = agg_sa["matched"]
        d = agg_sa["N"] - c
        chi2, p = chisq_2x2_yates(a, b, c, d)
        pf = fisher_exact_2x2(a, b, c, d)
        z, pz = two_prop_z(agg_pc["strict"], agg_pc["N"],
                           agg_sa["strict"], agg_sa["N"])
        add(f"  {label} STRICT")
        add(f"    Phoenician   strict = {fmt_pct(agg_pc['strict'])} "
            f"({a}/{agg_pc['N']})")
        add(f"    Sumerian-Akk strict = {fmt_pct(agg_sa['strict'])} "
            f"({c}/{agg_sa['N']})")
        add(f"    chi^2 (Yates)       = {chi2:.3f}  p = {p:.4g}")
        add(f"    Fisher exact        p = {pf:.4g}")
        add(f"    Two-prop z          = {z:+.3f}  p = {pz:.4g}")
        if pf <= 0.05:
            add("    -> REJECT H0 of equal STRICT match rate (Fisher)")
        else:
            add("    -> Cannot reject H0 of equal STRICT match rate")
        add("")
        return pf

    pf_lib_strict = fisher_block(agg_lib_pc, agg_lib_sa, "LIBATION")
    pf_adm_strict = fisher_block(agg_adm_pc, agg_adm_sa, "ADMIN")

    # LENIENT tests too
    def fisher_block_lenient(agg_pc, agg_sa, label):
        a = agg_pc["matched"] + agg_pc["partial"]
        b = agg_pc["N"] - a
        c = agg_sa["matched"] + agg_sa["partial"]
        d = agg_sa["N"] - c
        chi2, p = chisq_2x2_yates(a, b, c, d)
        pf = fisher_exact_2x2(a, b, c, d)
        add(f"  {label} LENIENT")
        add(f"    Phoenician   lenient = {fmt_pct(agg_pc['lenient'])} "
            f"({a}/{agg_pc['N']})")
        add(f"    Sumerian-Akk lenient = {fmt_pct(agg_sa['lenient'])} "
            f"({c}/{agg_sa['N']})")
        add(f"    chi^2 (Yates)        = {chi2:.3f}  p = {p:.4g}")
        add(f"    Fisher exact         p = {pf:.4g}")
        if pf <= 0.05:
            add("    -> REJECT H0 of equal LENIENT match rate (Fisher)")
        else:
            add("    -> Cannot reject H0 of equal LENIENT match rate")
        add("")
        return pf

    pf_lib_lenient = fisher_block_lenient(agg_lib_pc, agg_lib_sa, "LIBATION")
    pf_adm_lenient = fisher_block_lenient(agg_adm_pc, agg_adm_sa, "ADMIN")

    # ---- E. Per-token inspection: STRONG matches against Phoenician ----
    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-LIBATION STRONG matches vs Phoenician")
    add(bar)
    add("")
    add(f"  {'token':<22s} {'skel':<6s} {'len':>3s}  "
        f"{'kind':<13s}  {'matched form'}")
    add("  " + "-" * 70)
    n_lib_strong = 0
    for r in lib_pc:
        if r["label"] == "MATCHED":
            n_lib_strong += 1
            add(f"  {r['token']:<22s} {r['skel']:<6s} {r['skel_len']:>3d}  "
                f"{r['kind']:<13s}  {r['match_form']}  "
                f"(skel: {r['match_skel']})")
    add(f"  -- {n_lib_strong} STRONG matches --")
    add("")

    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-ADMIN STRONG matches vs Phoenician")
    add(bar)
    add("")
    add(f"  {'token':<16s} {'skel':<6s} {'len':>3s}  "
        f"{'kind':<13s}  {'matched form'}")
    add("  " + "-" * 70)
    n_adm_strong = 0
    for r in adm_pc:
        if r["label"] == "MATCHED":
            n_adm_strong += 1
            add(f"  {r['token']:<16s} {r['skel']:<6s} {r['skel_len']:>3d}  "
                f"{r['kind']:<13s}  {r['match_form']}  "
                f"(skel: {r['match_skel']})")
    add(f"  -- {n_adm_strong} STRONG matches --")
    add("")

    # ---- F. Per-token inspection: STRONG matches against Sumerian-Akk ----
    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-LIBATION STRONG matches vs Sumerian-Akkadian "
        "(neg control)")
    add(bar)
    add("")
    add(f"  {'token':<22s} {'skel':<6s} {'len':>3s}  "
        f"{'kind':<13s}  {'matched form'}")
    add("  " + "-" * 70)
    n_lib_sa_strong = 0
    for r in lib_sa:
        if r["label"] == "MATCHED":
            n_lib_sa_strong += 1
            add(f"  {r['token']:<22s} {r['skel']:<6s} {r['skel_len']:>3d}  "
                f"{r['kind']:<13s}  {r['match_form']}  "
                f"(skel: {r['match_skel']})")
    add(f"  -- {n_lib_sa_strong} STRONG matches --")
    add("")

    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-ADMIN STRONG matches vs Sumerian-Akkadian "
        "(neg control)")
    add(bar)
    add("")
    add(f"  {'token':<16s} {'skel':<6s} {'len':>3s}  "
        f"{'kind':<13s}  {'matched form'}")
    add("  " + "-" * 70)
    n_adm_sa_strong = 0
    for r in adm_sa:
        if r["label"] == "MATCHED":
            n_adm_sa_strong += 1
            add(f"  {r['token']:<16s} {r['skel']:<6s} {r['skel_len']:>3d}  "
                f"{r['kind']:<13s}  {r['match_form']}  "
                f"(skel: {r['match_skel']})")
    add(f"  -- {n_adm_sa_strong} STRONG matches --")
    add("")

    # ---- G. Cross-control vs LinA tokens, and prior anchors ----
    add(bar)
    add("PRIOR REFERENCE: R273 / R285 anchors for context")
    add(bar)
    add("")
    add("R273 LinA-LIBATION  x Anatolian-IE STRICT  = 19.6% (10/51)")
    add("R273 LinA-ADMIN     x Anatolian-IE STRICT  = 16.0% (8/50)")
    add("R285 Sumerian-Akkadian phonotactic-z rank vs LinA-LIBATION: 7/7")
    add("     (Mesopotamian; far from LinA; chance-floor reference)")
    add("")

    # ---- H. Verdict ----
    add(bar)
    add("VERDICT")
    add(bar)
    add("")

    # Define verdict categories
    # Significant positive: Phoenician >> Sumerian (Fisher p <= 0.05 +
    #                       at least 10pp delta in same direction)
    # Trade-loan small positive: 3pp <= delta <= 10pp, Fisher p > 0.05
    # Null: |delta| < 3pp, Fisher p > 0.05
    # Negative anomaly: Phoenician < Sumerian by >= 3pp
    def verdict_for(delta, pf, label):
        if delta >= 0.10 and pf <= 0.05:
            return f"{label}: SIGNIFICANT POSITIVE (substrate-level contact)"
        if delta >= 0.05 and pf <= 0.10:
            return f"{label}: MODERATE POSITIVE (trade-loan plausible)"
        if delta >= 0.03:
            return f"{label}: SMALL POSITIVE (direction toward trade-loan; not significant)"
        if abs(delta) < 0.03:
            return f"{label}: NULL (no contact signal; consistent with chance floor)"
        return f"{label}: NEGATIVE (Phoenician < SumAkk; matcher chance-floor or counter-evidence)"

    v_lib_strict = verdict_for(delta_lib_strict, pf_lib_strict, "LIBATION STRICT")
    v_adm_strict = verdict_for(delta_adm_strict, pf_adm_strict, "ADMIN STRICT")
    v_lib_lenient = verdict_for(delta_lib_lenient, pf_lib_lenient, "LIBATION LENIENT")
    v_adm_lenient = verdict_for(delta_adm_lenient, pf_adm_lenient, "ADMIN LENIENT")

    add(f"  {v_lib_strict}")
    add(f"  {v_adm_strict}")
    add(f"  {v_lib_lenient}")
    add(f"  {v_adm_lenient}")
    add("")

    # Master verdict
    sig_signals = sum(
        1 for d, pf in [
            (delta_lib_strict, pf_lib_strict),
            (delta_adm_strict, pf_adm_strict),
        ]
        if d >= 0.10 and pf <= 0.05
    )
    mod_signals = sum(
        1 for d in [delta_lib_strict, delta_adm_strict]
        if d >= 0.05
    )
    small_signals = sum(
        1 for d in [delta_lib_strict, delta_adm_strict]
        if d >= 0.03
    )
    near_null = (abs(delta_lib_strict) < 0.03 and abs(delta_adm_strict) < 0.03)

    add("MASTER VERDICT")
    add("--------------")
    if sig_signals >= 1:
        add("SIGNIFICANT POSITIVE Phoenician-LinA differential detected.")
        add("This would shift the substrate model: the 3-stratum L0/L1/L2")
        add("model (Aegean / Anatolian / Pre-Greek) needs reconsideration,")
        add("with a possible 4th L3 Levantine-trade-loan stratum.")
        master = "SHIFT 3-stratum -> consider 4th L3 Levantine stratum"
    elif mod_signals >= 1:
        add("MODERATE POSITIVE Phoenician-LinA differential (5-10pp).")
        add("Consistent with documented Levantine LBA trade contact")
        add("(Bourriau 1991, Sherratt 1998, Stager 2001).  Trade-loan-")
        add("level, not substrate-level.  The 3-stratum L0/L1/L2 model")
        add("is intact; LBA Levantine influence shows up as expected")
        add("low-level trade vocabulary borrowing.")
        master = "TRADE-LOAN-LEVEL only; no L3 needed"
    elif small_signals >= 1 and not near_null:
        add("SMALL POSITIVE direction (3-5pp); not statistically significant.")
        add("Consistent with weak / occasional trade-loan signal at the")
        add("phonotactic-skeleton level.  The 3-stratum L0/L1/L2 model")
        add("is intact.")
        master = "WEAK trade-loan direction; no substrate-level signal"
    elif near_null:
        add("NULL result: Phoenician-Canaanite matches LinA at roughly the")
        add("same rate as the Sumerian-Akkadian chance-floor control.  LinA")
        add("is NOT in direct lexical contact with NW Semitic at a level")
        add("detectable by skeleton matching.  This supports the Aegean-")
        add("Anatolian-isolated model (R207 / R273 / R286).  The 3-stratum")
        add("L0/L1/L2 model stays at three strata; no L3 Levantine-trade-")
        add("loan stratum is required.")
        master = "NULL; 3-stratum L0/L1/L2 model intact; no L3 needed"
    else:
        add("NEGATIVE Phoenician-LinA differential: Sumerian-Akkadian matches")
        add("LinA at a HIGHER rate than Phoenician-Canaanite.  This is")
        add("counter-intuitive given Levantine LBA trade contact and is")
        add("most easily read as a chance-floor matcher artefact (both")
        add("inventories are essentially random with respect to LinA).")
        master = "NEGATIVE / matcher chance-floor"

    add("")
    add(f"  Master verdict label: {master}")
    add("")

    # ---- I. Implications and follow-ups ----
    add(bar)
    add("IMPLICATIONS")
    add(bar)
    add("")
    add(" 1. STRATUM MODEL.  The R286 3-stratum model (L0 Anatolian /")
    add("    L1 Aegean / L2 Pre-Greek):")
    if sig_signals >= 1:
        add("    -> would need a 4th L3 Levantine-trade-loan stratum.")
    else:
        add("    -> remains at 3 strata; no L3 Levantine stratum needed.")
    add("")
    add(" 2. TRADE-LOAN vs SUBSTRATE.  The R207 substrate model")
    add("    distinguishes substrate (population-level language contact")
    add("    leaving inherited lexicon) from trade-loan (lexical")
    add("    borrowing in specific domains without population mixing).")
    add("    Phoenician/Canaanite contact with LinA is documented")
    add("    archaeologically (Akrotiri frescoes, Cypriot pottery) but")
    add("    is expected to be trade-loan-only.")
    if mod_signals >= 1:
        add("    -> Current data is consistent with the trade-loan reading.")
    elif small_signals >= 1:
        add("    -> Current data shows weak direction toward trade-loan,")
        add("       but signal is at or near matcher chance-floor.")
    else:
        add("    -> Current data shows NO trade-loan signal above chance")
        add("       floor.  Either trade was not lexicalised in admin/cult")
        add("       vocabulary, or the matcher lacks resolution.")
    add("")
    add(" 3. COMPARISON TO LinB.  Phoenician/Canaanite influence on")
    add("    Mycenaean Greek (in LinB) is minimal: ~5-10 known loans")
    add("    (khrusos 'gold', possibly elephas 'ivory').  If LinA shows")
    add("    less Phoenician contact than even LinB, that's consistent")
    add("    with LinA predating much of the Late Bronze Age intensification")
    add("    of Levantine trade.")
    add("")

    # ---- J. Caveats ----
    add(bar)
    add("CAVEATS  (honestly stated)")
    add(bar)
    add("")
    add(" 1. INVENTORY CONSTRUCTION.  The Phoenician/Canaanite inventory")
    add("    spans c.2000-500 BCE (LBA Ugarit + Iron Age Phoenician).  Some")
    add("    forms (e.g. Tanit, Eshmun, Melqart) are post-LBA and reflect")
    add("    1st-millennium religious developments.  For strict LBA contact")
    add("    test, only the Ugaritic-era forms (El, Baal, Anat, Mot, Yamm,")
    add("    Kothar, Athirat, Reshef, Shapshu, Yarikh) are strictly relevant.")
    add("    But contact-loan vocabulary across centuries is closely related,")
    add("    so including the wider inventory is reasonable for a NULL test.")
    add("")
    add(" 2. SKELETON-LENGTH BIAS.  Phoenician/Canaanite forms tend to be")
    add("    longer (3-5 consonants typical: Baal-shamem, Melqart, Asherah)")
    add("    than Sumerian-Akkadian forms (mix of short logo-like LUGAL, EN,")
    add("    DUB and longer compounds).  The min_len=3 floor partly equalises")
    add("    this but the longer Phoenician forms have a baseline INFIX-REV")
    add("    advantage (more substrings to overlap with LinA's 2-3 consonant")
    add("    skeletons).  The Sumerian-Akkadian baseline corrects for this.")
    add("")
    add(" 3. NW SEMITIC CONSONANT INVENTORY.  NW Semitic has consonant")
    add("    distinctions (emphatics, gutturals, sibilants) that are flattened")
    add("    in the skeleton (sh -> s, kh -> k, ayin -> [removed]).  This")
    add("    inflates apparent NW Semitic / LinA matches that are spurious at")
    add("    the etymological level.  A real cognate test would require")
    add("    systematic sound-law correspondences (e.g. Sem. */sh/ vs LinA")
    add("    /s/), which is beyond scope.")
    add("")
    add(" 4. TRADE-VS-SUBSTRATE DISTINCTION.  Even with a positive signal,")
    add("    skeleton matching cannot distinguish trade-loan from substrate.")
    add("    Substrate diagnosis would require (a) sound-law evidence, (b)")
    add("    distribution across vernacular vs prestige register, (c)")
    add("    archaeological co-occurrence patterns at LinA sites.  R299 is")
    add("    only a preliminary screen.")
    add("")
    add(" 5. CONTROL GROUP CHOICE.  Sumerian-Akkadian is geographically")
    add("    far from Crete and unattested in Aegean Bronze Age contact,")
    add("    making it a reasonable chance-floor reference.  However, R285")
    add("    showed Sumerian-Akkadian DID rank 7/7 (worst) on LinA-LIBATION")
    add("    phonotactic z-score, confirming its chance-floor status.  A")
    add("    second control (e.g. Egyptian, Hurrian, or Cypro-Minoan) would")
    add("    triangulate this further.")
    add("")
    add(" 6. R299 IS A NULL/POSITIVE SCREEN, NOT A SUBSTRATE PROOF.  Even")
    add("    a significant Phoenician > Sumerian differential could be")
    add("    explained by (a) genuine NW Semitic / LinA contact, (b)")
    add("    inflated by longer Phoenician forms, or (c) areal-Aegean")
    add("    phonotactic similarity at the consonant-skeleton level.  R299")
    add("    can only show the direction; etymological cognacy requires")
    add("    follow-up case-by-case study of the specific matches.")
    add("")
    add(bar)
    add("END R299")
    add(bar)

    return "\n".join(lines)


def main():
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # echo headline lines
    for line in report.splitlines():
        if any(kw in line for kw in
               ("VERDICT", "Master verdict",
                "LIBATION STRICT", "ADMIN STRICT",
                "LIBATION LENIENT", "ADMIN LENIENT",
                "Phoenician   strict", "Sumerian-Akk strict",
                "Phoenician   lenient", "Sumerian-Akk lenient",
                "STRICT  Phoenician", "LENIENT Phoenician",
                "Fisher exact",
                "Phoenician/Canaanite", "Sumerian-Akkadian",
                "LinA-LIBATION", "LinA-ADMIN",
                "STRONG matches",
                "REJECT H0",
                "SIGNIFICANT POSITIVE",
                "MODERATE POSITIVE",
                "SMALL POSITIVE",
                "NULL result",
                "NEGATIVE Phoenician")):
            print(line)


if __name__ == "__main__":
    main()
