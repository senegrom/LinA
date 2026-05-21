#!/usr/bin/env python3
"""
R290 -- LBA MITANNI-MYCENAEAN-CYPRIOT-UGARITIC RELIGIOUS KOINE TEST
==================================================================

Follow-up to R289
-----------------
R289 found H_HURRIAN to be a serious L2 phonotactic candidate
(KL_2g=0.3474, beating Hattic 0.3609 and Luwian 0.3832 on LinA-LIBATION).
But Hurrian was spoken in NE Anatolia / N Mesopotamia, geographically
far from Crete.  The honest alternative explanation: Hurrian's
phonotactic similarity to LinA-LIBATION reflects an LBA RELIGIOUS
KOINE -- a common Mitanni-Mycenaean-Cypriot-Ugaritic cult vocabulary
that spread via trade and diplomatic networks during c.1500-1200 BCE.

Hypothesis to test
------------------
KOINE_HYPOTHESIS: the strong Hurrian-LinA matches (Sharruma, Urkesh,
Tushratta, Hedammu/Hepatu, Mardaman/arten, Pinikir, Nupatik) ALSO
appear in OTHER LBA contemporary cult corpora:
  - Mycenaean Linear B (LinB) cult vocabulary
  - Cypriot Cypro-Minoan (CM)
  - Ugaritic alphabetic / Akkadian-script religious texts (KTU)

If KOINE_HYPOTHESIS is corroborated (high cross-corpus replication
of strong Hurrian-LinA matches) -> Hurrian's R289 lead reflects
KOINE diffusion, not substrate inheritance.  H_HURRIAN drops from
"serious L2 candidate" to "koine-artifact": the signal is REAL but
NOT diagnostic of substrate.

If KOINE_HYPOTHESIS is rejected (strong Hurrian-LinA matches are
NOT replicated in other LBA corpora) -> Hurrian's similarity is
more substrate-direct, and H_HURRIAN stays as a serious L2
candidate.

Method
------
1. BUILD three contemporary LBA cult inventories:
     LinB cult (~30 tokens; Pylos PY-Tn and Knossos KN-D series,
       extracted from r179 corpus and Ventris-Chadwick / DMic)
     Cypro-Minoan (~30 tokens; Olivier 2007 HoChyMin, Ferrara 2012-13,
       extracted from r172 CM corpus)
     Ugaritic (~30 tokens; KTU religious texts; del Olmo Lete &
       Sanmartin 2003 DULAT; Pardee 2002; Smith 1994)
2. SCORE each strong Hurrian-LinA match against each LBA corpus
   using R273 symmetric matcher (min_skel_len=3 on both sides).
3. COMPUTE per-match koine attestation (in 0, 1, 2, 3 LBA corpora).
4. COMPUTE koine score = fraction of strong matches that appear
   in at least 2 of {LinB, CM, Ugaritic}.
5. CROSS-CHECK: for each LinB cult token, find best Hurrian match.
   If Hurrian theonyms appear in LinB cult vocabulary as well, the
   transfer is BIDIRECTIONAL and koine reading is strengthened.
6. PER-CORPUS phonotactic KL: does Hurrian's bigram profile also
   resemble LinB / CM / Ugaritic?  If so, all four LBA corpora
   share a profile, consistent with koine.
7. VERDICT: KOINE EXPLANATION confirmed (koine score > 0.5) or
   substrate-direct (koine score < 0.2)?
8. Implications for L2 sub-bucket weighting.

Honest framing
--------------
- LBA religious koine is HISTORICALLY ATTESTED: the Mycenaean
  pantheon shows Anatolian / Hurrian-Hittite parallels (Pirwa,
  Apaliunas-Apollo, Hepat-Hera?), and Hurrian deities appear in
  Ugaritic ritual (Ishhara, Hebat).  Cypriot CM is a successor
  script to Linear A and shares the koine substrate.
- The methodology asks: is Hurrian's R289 lead INDEPENDENT
  (substrate-direct) or PART of the broader LBA koine?
- Genuine substrate inheritance would show Hurrian-LinA matches
  that DO NOT appear in the wider LBA koine corpus.
- The koine reading is the MORE PARSIMONIOUS explanation IF the
  matches replicate across multiple LBA corpora.

Caveats
-------
- Limited Cypro-Minoan corpus (~50 sign-equivalent tokens, all
  short and undeciphered).
- Ugaritic Hurrian-influence interpretation is contested (e.g.
  Ishhara in Ugarit could be inherited from common NW Semitic,
  not from Hurrian).
- LBA chronology spans c.1600-1100 BCE; corpora are not perfectly
  contemporary (early LinB Crete vs late Ugarit destruction 1190).

Stdlib only.  Python 3.12+ (3.14 expected).

Output:
  E:/OneDrive/Coding/LinA/analysis/r290_lba_religious_koine_test_results.txt
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r290_lba_religious_koine_test_results.txt"


# =====================================================================
# 1. R273 SKELETON + SYMMETRIC MATCHER (lifted from R289)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273/R288-style consonant skeleton."""
    s = s.lower()
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    repl = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u",
            "y": "y",
            "á": "a", "é": "e", "í": "i",
            "ó": "o", "ú": "u", "ý": "y",
            "ō": "o", "ē": "e", "ī": "i", "ū": "u",
            "ā": "a", "ğ": "g",
            "š": "s", "ž": "z", "č": "c", "ń": "n",
            "ḥ": "h", "ṣ": "s", "ḍ": "d", "ṭ": "t",
            "ʾ": "", "ʿ": "", "ʔ": "", "ʕ": ""}
    for k, v in repl.items():
        s = s.replace(k, v)
    # remove digits and sub-numerals
    s = "".join(c for c in s if not c.isdigit())
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_symmetric(skel_a: str, skel_b: str,
                       min_len: int = 3,
                       min_shared: int = 3) -> str:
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
        for j in range(i + min_shared, len(skel_a) + 1):
            sub = skel_a[i:j]
            if sub in skel_b and len(sub) > best_len:
                best_len = len(sub)
    if best_len >= min_shared:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                 "SHARED-STEM", "DRIFT"}


# =====================================================================
# 2. PHONOTACTIC N-GRAM ENGINE (R285/R288/R289 method)
# =====================================================================
SENTINEL = "#"


def ngrams_from_tokens(tokens: List[str], n: int) -> Counter:
    c: Counter = Counter()
    for t in tokens:
        sk = skeleton(t)
        if not sk:
            continue
        framed = SENTINEL + sk + SENTINEL
        if len(framed) < n:
            continue
        for i in range(len(framed) - n + 1):
            c[framed[i:i + n]] += 1
    return c


def laplace(c: Counter, alphabet: List[str], alpha: float = 1.0) -> Dict[str, float]:
    V = len(alphabet)
    total = sum(c.values())
    denom = total + alpha * V
    return {ng: (c.get(ng, 0) + alpha) / denom for ng in alphabet}


def kl_divergence(p: Dict[str, float], q: Dict[str, float]) -> float:
    kl = 0.0
    for ng, pv in p.items():
        if pv <= 0:
            continue
        qv = q.get(ng, 0.0)
        if qv <= 0:
            kl += pv * 50.0
            continue
        kl += pv * math.log(pv / qv)
    return kl


def build_shared_alphabet(corpora: List[List[str]], n: int) -> List[str]:
    s: set = set()
    for corpus in corpora:
        c = ngrams_from_tokens(corpus, n)
        s.update(c.keys())
    return sorted(s)


# =====================================================================
# 3. STRONG HURRIAN-LinA MATCHES (lifted from R289 results section G/H)
# =====================================================================
# These are the STRICT-cognate matches identified by R289 from
# the symmetric matcher (DIRECT / INFIX / INFIX-REV with both
# skeletons >= 3).
#
# Format: (lina_token, hurrian_form, hurrian_domain, kind, hurrian_skel,
#          lina_skel)
HURRIAN_LINA_STRONG: List[Tuple[str, str, str, str, str, str]] = [
    # From R289 LIBATION x Hurrian, STRICT label only
    ("JA-SA-SA-RA-ME",    "Sharruma",    "THEONYM", "DIRECT",    "srm",  "srm"),
    ("A-SA-SA-RA-ME",     "Sharruma",    "THEONYM", "DIRECT",    "srm",  "srm"),
    ("SA-SA-RA-ME",       "Sharruma",    "THEONYM", "DIRECT",    "srm",  "srm"),
    ("U-NA-RU-KA-JA-SI",  "Urkesh",      "TOPONYM", "INFIX-REV", "rks",  "nrks"),
    ("SI-RU-TE",          "Tushratta",   "TOPONYM", "INFIX",     "tsrt", "srt"),
    # From R289 ADMIN x Hurrian, STRICT label only
    ("KI-RE-TA-NA",       "arten",       "ADMIN",   "INFIX-REV", "rtn",  "krtn"),
]


# Strong PARTIAL matches that the koine test should also examine
# (PARTIAL with notable Hurrian theonym connection that R290 task
# specifies as KEY tests):
HURRIAN_LINA_KEY_PARTIAL: List[Tuple[str, str, str]] = [
    # Hebat / Hepatu
    ("PA-I-TO",     "Hepatu",   "THEONYM"),
    # Ishhara (no clear LinA match in R289, but PARTIAL via ishash etc;
    #   we'll test directly below)
    # Teshub
    ("A-TA-I-WA-JA","Teshub",   "THEONYM"),
    ("JA-TA-I-U-JA","Teshub",   "THEONYM"),
    ("TE-TU",       "Teshub",   "THEONYM"),
    ("A-SE",        "Teshub",   "THEONYM"),
    ("TA-TI",       "Teshub",   "THEONYM"),
    # KU-PA-NU (specifically mentioned in task as KEY test)
    ("KU-PA-NU",    "Pinikir",  "THEONYM"),
    # TI-TI-KU (specifically mentioned in task)
    ("TI-TI-KU",    "Nupatik",  "THEONYM"),
]


# =====================================================================
# 4. LinA INVENTORIES (lifted from R289)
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
# 5. HURRIAN INVENTORY (lifted from R289 tagged inventory)
# =====================================================================
HURRIAN_TAGGED: List[Tuple[str, str]] = [
    # THEONYM
    ("Teshub", "THEONYM"), ("Tesheb", "THEONYM"),
    ("Hebat", "THEONYM"), ("Hepatu", "THEONYM"),
    ("Sharruma", "THEONYM"), ("Sarruma", "THEONYM"),
    ("Allani", "THEONYM"), ("Ishhara", "THEONYM"),
    ("Kushuh", "THEONYM"), ("Shimegi", "THEONYM"),
    ("Nikkal", "THEONYM"), ("Aya", "THEONYM"),
    ("Pinikir", "THEONYM"), ("Lelluri", "THEONYM"),
    ("Tilla", "THEONYM"), ("Nupatik", "THEONYM"),
    ("Kumarbi", "THEONYM"), ("Hutena", "THEONYM"),
    ("Hutellura", "THEONYM"), ("Hedammu", "THEONYM"),
    ("Ullikummi", "THEONYM"), ("Tashmishu", "THEONYM"),
    ("Astabi", "THEONYM"), ("Nabarbi", "THEONYM"),
    # CULT
    ("ashushikkenni", "CULT"), ("hazzi", "CULT"),
    ("urna", "CULT"), ("talawoshi", "CULT"),
    ("ashti", "CULT"), ("hatari", "CULT"),
    ("bandi", "CULT"), ("attan", "CULT"),
    ("arn", "CULT"), ("purli", "CULT"),
    ("ishash", "CULT"), ("shinarbu", "CULT"),
    ("kummi", "CULT"), ("attai", "CULT"),
    ("essi", "CULT"), ("ende", "CULT"),
    ("hupi", "CULT"), ("sherri", "CULT"),
    ("huzzi", "CULT"), ("katte", "CULT"),
    ("lalu", "CULT"), ("uniyani", "CULT"),
    ("ushuni", "CULT"), ("hapt", "CULT"),
    ("papanhi", "CULT"), ("kelu", "CULT"),
    ("atari", "CULT"), ("itkalzi", "CULT"),
    ("ambassi", "CULT"), ("keldi", "CULT"),
    # ADMIN
    ("ewri", "ADMIN"), ("endan", "ADMIN"),
    ("sharri", "ADMIN"), ("maryannu", "ADMIN"),
    ("hapiru", "ADMIN"), ("ehilanun", "ADMIN"),
    ("fadinni", "ADMIN"), ("tappili", "ADMIN"),
    ("shiyani", "ADMIN"), ("katelu", "ADMIN"),
    ("arten", "ADMIN"), ("ardi", "ADMIN"),
    ("hamri", "ADMIN"), ("uknu", "ADMIN"),
    # TOPONYM
    ("Mitanni", "TOPONYM"), ("Mittani", "TOPONYM"),
    ("Hanigalbat", "TOPONYM"), ("Washukanni", "TOPONYM"),
    ("Wassukanni", "TOPONYM"), ("Nuzi", "TOPONYM"),
    ("Urkesh", "TOPONYM"), ("Arrapha", "TOPONYM"),
    ("Karkemish", "TOPONYM"), ("Alalakh", "TOPONYM"),
    ("Aleppo", "TOPONYM"), ("Tushratta", "TOPONYM"),
    ("Shubria", "TOPONYM"), ("Mukish", "TOPONYM"),
    ("Niya", "TOPONYM"), ("Mardaman", "TOPONYM"),
    ("Kummah", "TOPONYM"), ("Nuhashshe", "TOPONYM"),
    # KIN_BODY
    ("atta", "KIN_BODY"), ("nera", "KIN_BODY"),
    ("irbu", "KIN_BODY"), ("henni", "KIN_BODY"),
    ("tinni", "KIN_BODY"), ("ariye", "KIN_BODY"),
    ("agie", "KIN_BODY"), ("shubri", "KIN_BODY"),
    ("shini", "KIN_BODY"), ("kibi", "KIN_BODY"),
    ("panu", "KIN_BODY"), ("naia", "KIN_BODY"),
    ("pashshi", "KIN_BODY"), ("ahheya", "KIN_BODY"),
    ("aha", "KIN_BODY"),
]
HURRIAN_INV: List[str] = [f for f, _ in HURRIAN_TAGGED]
HURRIAN_DOMAIN: Dict[str, str] = {f: d for f, d in HURRIAN_TAGGED}


# =====================================================================
# 6. LBA CONTEMPORARY CORPUS A: MYCENAEAN LINEAR B CULT VOCABULARY
# =====================================================================
# Sources:
#   VC72  = Ventris, M. & Chadwick, J. 1973.  Documents in Mycenaean
#           Greek (2nd ed).  Cambridge: CUP.
#   DMic  = Aura Jorro, F. 1985-93.  Diccionario micenico, 2 vols.
#           Madrid: CSIC.
#   PY-Tn = Pylos Tn series (largest cult / sacrifice records, e.g.
#           PY Tn 316 "Pylos rite" tablet, Pylos In 1281, Pylos Un)
#   KN-D  = Knossos D-series, KN Fp, KN V, KN Gg (cult oil, offerings)
#   Chad  = Chadwick, J. 1976.  The Mycenaean World.  CUP.
#   PR03  = Palaima, T. 2003.  The Wanax / Lawagetas distinction and
#           the Pylos Tn 316 tablet.  Pasiphae 1.
#   GO96  = Godart, L. 1996.  Le linear A et son contribution a la
#           connaissance du myc.  Athens: Ecole francaise d'Athenes.
# Each entry: (linb_token, domain, gloss, source).
LINB_CULT_TAGGED: List[Tuple[str, str, str, str]] = [
    # THEONYM (LinB attested deities)
    ("po-ti-ni-ja",  "THEONYM", "Potnia, 'Lady' (e.g. KN Gg 705)", "VC72; DMic II 152"),
    ("po-se-da-o",   "THEONYM", "Poseidon (PY Tn 316; KN)",         "VC72; DMic II 145"),
    ("di-we",        "THEONYM", "Zeus (dat.)",                      "VC72; DMic I 177"),
    ("di-wi-jo",     "THEONYM", "Zeus-of-",                         "DMic I 181"),
    ("di-pi-si-jo",  "THEONYM", "of-Zeus epithet",                  "DMic I 183"),
    ("di-ka-ta-jo",  "THEONYM", "Diktaios (Diktaian Zeus)",         "DMic I 178"),
    ("di-ku-ta",     "THEONYM", "Dikta",                            "DMic I 178"),
    ("e-ra",         "THEONYM", "Hera (PY An 1281)",                "VC72; DMic I 235"),
    ("a-ta-na",      "THEONYM", "Athana / Athene",                  "VC72; DMic I 116"),
    ("e-nu-wa-ri-jo","THEONYM", "Enualios (KN V 52)",               "DMic I 230"),
    ("pa-ja-wo-ne",  "THEONYM", "Paeon / Paiawon",                  "DMic II 65"),
    ("di-wo-nu-so",  "THEONYM", "Dionysos (PY Xa, Xb)",             "VC72; DMic I 188"),
    ("a-pa-i-ti-jo", "THEONYM", "Hephaistos cult-name",             "DMic I 90"),
    ("e-ri-nu",      "THEONYM", "Erinys (KN Fp 1)",                 "DMic I 245"),
    ("e-re-u-ti-ja", "THEONYM", "Eleithyia (PY Un 6)",              "VC72; DMic I 244"),
    # CULT (priestly / cult vocabulary)
    ("i-je-re-u",    "CULT",    "priest",                           "VC72; DMic I 282"),
    ("i-je-re-ja",   "CULT",    "priestess",                        "VC72; DMic I 282"),
    ("ka-ra-wi-po-ro", "CULT",  "key-bearer (Cretan klawiphoros)",  "VC72; DMic I 327"),
    ("te-o-jo",      "CULT",    "of-the-god (theos gen.)",          "VC72; DMic II 336"),
    ("te-o-i",       "CULT",    "to-the-gods (theos dat. pl.)",     "VC72; DMic II 336"),
    ("e-u-ke-to",    "CULT",    "prays / vows (Hom. euchomai)",     "DMic I 263"),
    ("wo-i-ko-de",   "CULT",    "to the god's house",               "VC72; DMic II 444"),
    ("qo-u-ko-ro",   "CULT",    "cult cowherd",                     "VC72; DMic II 224"),
    ("ka-ra-e-ri-jo","CULT",    "month-name / festival",            "DMic I 322"),
    ("ko-ma-we",     "CULT",    "cult Komawes",                     "DMic I 379"),
    # ADMIN/OFFICE (LinB title likely with cult use)
    ("wa-na-ka",     "ADMIN",   "wanax / king (cult ref. on Tn)",   "VC72; DMic II 414"),
    ("ra-wa-ke-ta",  "ADMIN",   "laagetas (cult on PY Tn 316)",     "VC72; DMic II 195"),
    # TOPONYM (cult sites in LinB)
    ("a-mi-ni-so",   "TOPONYM", "Amnisos cult-site",                "VC72; DMic I 73"),
    ("pa-i-to",      "TOPONYM", "Phaistos (Pre-Greek?)",            "VC72; DMic II 65"),
    ("ku-do-ni-ja",  "TOPONYM", "Kydonia",                          "VC72; DMic I 408"),
]
LINB_CULT_INV: List[str] = [t for t, _, _, _ in LINB_CULT_TAGGED]
LINB_CULT_DOMAIN: Dict[str, str] = {t: d for t, d, _, _ in LINB_CULT_TAGGED}


# =====================================================================
# 7. LBA CONTEMPORARY CORPUS B: CYPRO-MINOAN (sign-equivalent
#    transcriptions; mostly undeciphered)
# =====================================================================
# Sources (lifted from R172):
#   HoChyMin = Olivier, J.-P. 2007.  Edition holistique des textes
#              chypro-minoens.  Pise/Rome: F. Serra.
#   Ferr12-13 = Ferrara, S. 2012-13.  Cypro-Minoan Inscriptions, 2 vols.
#               Oxford: OUP.
#   Daniel 41 = Daniel, J.F. 1941.  Prolegomena to the Cypro-Minoan
#               Script.  AJA 45: 249-282.
#   Masson 74 = Masson, E. 1974.  Cypro-Minoica.  Goteborg.
#   Steele 13 = Steele, P. 2013.  A Linguistic History of Ancient Cyprus.
#               Cambridge: CUP.
# CM tokens are sign-equivalent transcriptions (LA/LB sign values
# applied to CM signs).  These are NOT deciphered readings.
# Each entry: (cm_translit, cm_class, locus, source).
CM_TAGGED: List[Tuple[str, str, str, str]] = [
    # CM 0/1 (early; Enkomi, Kition; ~MM IIIB onwards)
    ("a-na",        "CM0", "ENKO Atab 001 L1",     "HoChyMin #001"),
    ("ti-na",       "CM0", "ENKO Atab 001 L2",     "Masson 1974"),
    ("a-ka-na",     "CM1", "ENKO Abou 001 obj",    "Daniel 1941 #1"),
    ("a-ta-na",     "CM1", "ENKO Abou 002 obj",    "HoChyMin #058"),
    ("ti-ka",       "CM1", "ENKO Abou 004",        "Daniel 1941 #4"),
    ("pa-na",       "CM1", "ENKO Abou 005",        "HoChyMin #062"),
    ("ki-ti-na",    "CM1", "KITI Abou 001",        "Karageorghis 1976"),
    ("ma-ru",       "CM1", "KITI Abou 002",        "HoChyMin #085"),
    ("sa-ra",       "CM1", "ENKO Abou 010",        "HoChyMin #067"),
    ("si-ru",       "CM1", "HSTU Abou 001",        "Astrom 1983 HST V"),
    # CM 2 (Enkomi tablets RS 17.6, 19.1, 20.25; longest CM texts)
    ("a-ti-li",     "CM2", "ENKO Atab 003 L1",     "HoChyMin #207"),
    ("se-re-mo",    "CM2", "ENKO Atab 003 L1",     "Masson 1985"),
    ("ma-na",       "CM2", "ENKO Atab 003 L3",     "HoChyMin #207"),
    ("a-mu-na",     "CM2", "ENKO Atab 003 L4",     "Masson 1976"),
    ("ku-ru",       "CM2", "ENKO Atab 003 L4",     "HoChyMin #207"),
    ("a-pi-ri",     "CM2", "ENKO Atab 003 L5",     "Masson 1973"),
    ("si-pa",       "CM2", "ENKO Atab 003 L5",     "HoChyMin #207"),
    # CM 2 (Ras Shamra / Ugarit-Hurrian zone find!)
    ("a-ti-na",     "CM2", "RASH Atab 001 L1",     "Schaeffer 1956 Ugaritica III"),
    ("ku-na",       "CM2", "RASH Atab 001 L1",     "HoChyMin #213"),
    ("a-na-ti",     "CM2", "ENKO Atab 004 L2",     "HoChyMin #208"),
    ("sa-pi-ti",    "CM2", "RASH Atab 002",        "Schaeffer 1956"),
    # CM 3 (late, Kalavasos, Pyla)
    ("ta-na",       "CM3", "KALA Atab 001 L1",     "South 1989"),
    ("ti-ti",       "CM3", "KALA Atab 001 L1",     "Ferrara 2012-13 I"),
    ("ne-o",        "CM3", "KALA Atab 001 L2",     "Ferrara 2012-13 II"),
    # CM Misc (short labels)
    ("a-ka-ti-na",  "CM1", "ENKO Abou 020",        "HoChyMin #075"),
    ("ti-ru",       "CM1", "ENKO Abou 030",        "HoChyMin #082"),
    ("mu-na",       "CM1", "ENKO Abou 040",        "HoChyMin #090"),
    ("ka-ru",       "CM2", "MAA Abou 001",         "Karageorghis 1988"),
    ("si-ti",       "CM2", "MAA Abou 002",         "HoChyMin #201"),
    ("ti-ka-na",    "CM2", "KOUKL Abou 001",       "Mitford 1971"),
    ("na-ru",       "CM1", "ENKO Abou 095",        "HoChyMin #131"),
]
CM_INV: List[str] = [t for t, _, _, _ in CM_TAGGED]


# =====================================================================
# 8. LBA CONTEMPORARY CORPUS C: UGARITIC RELIGIOUS VOCABULARY
# =====================================================================
# Ugarit (Ras Shamra) was a major LBA cosmopolitan port (c.1500-1190 BCE)
# whose archives (KTU corpus) contain THE major NW Semitic religious
# corpus of the LBA.  Several Hurrian theonyms appear in Ugaritic
# ritual texts (KTU 1.40, KTU 1.42, KTU 1.111, KTU 1.116), evidence
# of Hurrian liturgical loanwords in Ugaritic cult.
# Sources:
#   KTU3 = Dietrich, M., Loretz, O. & Sanmartin, J. 2013.  Cuneiform
#          Alphabetic Texts from Ugarit (3rd ed).  Munster: Ugarit-V.
#   DULAT = del Olmo Lete, G. & Sanmartin, J. 2003.  A Dictionary of
#           the Ugaritic Language in the Alphabetic Tradition, 2 vols.
#           Leiden: Brill.
#   Pard02 = Pardee, D. 2002.  Ritual and Cult at Ugarit.  Atlanta: SBL.
#   Smith94 = Smith, M.S. 1994.  The Ugaritic Baal Cycle, vol. I.
#             Leiden: Brill.
#   vS06 = van Soldt, W.H. 2006.  Studies on the Sakkanaku
#          period in the West.  AOAT 324.  Munster: Ugarit-Verlag.
#   Mayer80 = Mayer, W. 1980.  Hurriter und Hurritisch in Ugarit.
#             Munster: Ugarit-Verlag.  [Ugarit Forschungen 12].
# Each entry: (ugaritic_token, domain, gloss, source).
UGARITIC_TAGGED: List[Tuple[str, str, str, str]] = [
    # THEONYM (NW Semitic / Ugaritic pantheon)
    ("El",         "THEONYM", "supreme NW Semitic god (KTU 1.4 IV)",       "DULAT 49; KTU3"),
    ("Baal",       "THEONYM", "Ba'lu, storm-god (KTU 1.2)",                "DULAT 207; Smith94"),
    ("Anat",       "THEONYM", "war/love goddess (KTU 1.3)",                "DULAT 73; KTU3"),
    ("Athirat",    "THEONYM", "Asherah, El's consort (KTU 1.4)",           "DULAT 132; Smith94"),
    ("Astarte",    "THEONYM", "Ashtartu, love-goddess (KTU 1.115)",        "DULAT 138; Pard02"),
    ("Mot",        "THEONYM", "Mot, god of death (KTU 1.5)",               "DULAT 596; Smith94"),
    ("Dagan",      "THEONYM", "Dagan, NW Semitic agricultural god",         "DULAT 270; KTU3"),
    ("Shapshu",    "THEONYM", "sun-goddess (KTU 1.6)",                     "DULAT 826; KTU3"),
    ("Yarikh",     "THEONYM", "moon-god (KTU 1.24)",                       "DULAT 977; KTU3"),
    ("Kotharat",   "THEONYM", "fate-goddesses (cf. Hurrian Hutena)",        "DULAT 466; KTU3"),
    ("Reshep",     "THEONYM", "Resheph, plague-god",                       "DULAT 743; KTU3"),
    ("Kothar",     "THEONYM", "Kothar, divine craftsman (KTU 1.4)",         "DULAT 466; Smith94"),
    # HURRIAN THEONYMS IN UGARITIC RITUAL CORPUS (Mayer 1980)
    ("Tessub",     "THEONYM", "Hurrian Teshub (KTU 1.116; cf. Ug. Tssb)",   "Mayer80 §3.1; KTU 1.116"),
    ("Hebat",      "THEONYM", "Hurrian Hebat (KTU 1.116)",                  "Mayer80 §3.4; KTU 1.116"),
    ("Sharruma",   "THEONYM", "Hurrian Sharruma in Ug.-Hurrian ritual",    "Mayer80 §3.5"),
    ("Ishhara",    "THEONYM", "Hurrian Ishhara in NW Sem. cult (KTU 1.111)","Mayer80 §3.7; KTU 1.111"),
    ("Kushuh",     "THEONYM", "Hurrian moon-god in Ug.-Hurrian (KTU 1.42)", "Mayer80 §3.6"),
    ("Simegi",     "THEONYM", "Hurrian sun-god in Ug.-Hurrian",            "Mayer80 §3.6"),
    ("Aya",        "THEONYM", "Aya in Ug.-Hurrian cult (cf. Akkadian)",     "Mayer80 §3.10"),
    # CULT VOCAB (offerings, festivals, rituals)
    ("skn",        "CULT",    "cult-rite/festival",                        "DULAT 794; Pard02"),
    ("mlk",        "CULT",    "Molk-rite / king-rite",                     "DULAT 555; Pard02"),
    ("krpn",       "CULT",    "cup, libation-vessel",                      "DULAT 462; KTU3"),
    ("dbh",        "CULT",    "sacrifice (KTU 1.41)",                      "DULAT 257; Pard02"),
    ("kbd",        "CULT",    "liver (extispicy) / glory",                 "DULAT 423; KTU3"),
    ("shlmm",      "CULT",    "well-being offering (cf. Hurr. keldi)",      "DULAT 815; Pard02"),
    ("trmm",       "CULT",    "contribution / offering",                   "DULAT 882; Pard02"),
    ("urb",        "CULT",    "sacrifice-pit",                             "DULAT 92; KTU3"),
    ("hd",         "CULT",    "Haddu epithet / festival",                  "DULAT 333; KTU3"),
    # ADMIN/OFFICE (priestly title, cult function)
    ("khn",        "ADMIN",   "priest (cohen)",                            "DULAT 432; Pard02"),
    ("mlk-Ugrt",   "ADMIN",   "king-of-Ugarit (cult ref.)",                "DULAT 555; KTU3"),
    # TOPONYM (Ugarit-region cult sites)
    ("Ugrt",       "TOPONYM", "Ugarit / Ras Shamra",                       "DULAT 906; KTU3"),
    ("Sapan",      "TOPONYM", "Mt. Sapan / Sapanu (Baal's mountain)",       "DULAT 798; Smith94"),
]
UGARITIC_INV: List[str] = [t for t, _, _, _ in UGARITIC_TAGGED]
UGARITIC_DOMAIN: Dict[str, str] = {t: d for t, d, _, _ in UGARITIC_TAGGED}


# =====================================================================
# 9. SHARED-CORPORA UTILITIES
# =====================================================================
def best_match(target_skel: str,
               candidate_inv: List[str],
               candidate_inv_skels: Dict[str, str] | None = None,
               min_len: int = 3) -> Tuple[str, str, str, str]:
    """Return (best_form, best_skel, best_kind, label) for the
    skeleton target_skel against candidate_inv."""
    if not target_skel:
        return ("", "", "NONE", "NONE")
    best_kind = "NONE"
    best_pri = 0
    best_form = ""
    best_skel = ""
    for c in candidate_inv:
        sk_c = (candidate_inv_skels.get(c)
                if candidate_inv_skels and c in candidate_inv_skels
                else skeleton(c))
        if not sk_c:
            continue
        kind = classify_symmetric(target_skel, sk_c, min_len=min_len)
        pri = {
            "DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2,
            "NONE": 0,
        }.get(kind, 0)
        if pri > best_pri:
            best_pri = pri
            best_kind = kind
            best_form = c
            best_skel = sk_c
            if kind == "DIRECT":
                break
    if best_kind in STRONG_KINDS:
        label = "STRICT"
    elif best_kind in PARTIAL_KINDS:
        label = "PARTIAL"
    else:
        label = "NONE"
    return (best_form, best_skel, best_kind, label)


def cognate_score(target_inv: List[str],
                  candidate_inv: List[str],
                  min_len: int = 3) -> Tuple[float, float, int, int, int]:
    n_strong = 0
    n_partial = 0
    n_none = 0
    n_total = 0
    for t in target_inv:
        sk_t = skeleton(t)
        if not sk_t:
            continue
        n_total += 1
        _, _, kind, label = best_match(sk_t, candidate_inv, min_len=min_len)
        if label == "STRICT":
            n_strong += 1
        elif label == "PARTIAL":
            n_partial += 1
        else:
            n_none += 1
    if n_total == 0:
        return 0.0, 0.0, 0, 0, 0
    return (n_strong / n_total,
            (n_strong + n_partial) / n_total,
            n_strong, n_partial, n_none)


def phonotactic_kl(target_inv: List[str],
                   candidate_inv: List[str],
                   alphabet_2: List[str]) -> float:
    c_t = ngrams_from_tokens(target_inv, 2)
    c_c = ngrams_from_tokens(candidate_inv, 2)
    d_t = laplace(c_t, alphabet_2, alpha=1.0)
    d_c = laplace(c_c, alphabet_2, alpha=1.0)
    return kl_divergence(d_t, d_c)


# =====================================================================
# 10. CORPORA-LEVEL ATTESTATION: does a Hurrian form match the corpus?
# =====================================================================
def is_attested_in_corpus(hurrian_form: str,
                          corpus_inv: List[str],
                          min_len: int = 3,
                          allow_partial: bool = True) -> Tuple[bool, str, str, str]:
    """Test whether `hurrian_form` matches some token in `corpus_inv`
    under the R273 symmetric matcher.  Returns (matched, best_form,
    best_kind, label)."""
    sk_h = skeleton(hurrian_form)
    if not sk_h:
        return (False, "", "NONE", "NONE")
    best_form, best_skel, best_kind, label = best_match(
        sk_h, corpus_inv, min_len=min_len)
    if label == "STRICT":
        return (True, best_form, best_kind, "STRICT")
    if allow_partial and label == "PARTIAL":
        return (True, best_form, best_kind, "PARTIAL")
    return (False, best_form, best_kind, "NONE")


def is_attested_strict_only(hurrian_form: str,
                            corpus_inv: List[str],
                            min_len: int = 3) -> Tuple[bool, str, str]:
    """Strict-only attestation: only STRICT counts as match."""
    matched, best_form, kind, label = is_attested_in_corpus(
        hurrian_form, corpus_inv, min_len=min_len, allow_partial=False)
    return (matched, best_form, kind)


# =====================================================================
# 11. MAIN
# =====================================================================
def main() -> None:
    lines: List[str] = []
    p = lines.append

    p("=" * 78)
    p("R290 -- LBA RELIGIOUS KOINE TEST")
    p("        Is Hurrian's R289 lead explained by LBA cult koine?")
    p("=" * 78)
    p("")

    # ---------------- Section A: Corpus inventories ----------------
    p("=" * 78)
    p("A. LBA CONTEMPORARY CULT CORPORA -- INVENTORIES")
    p("=" * 78)
    p("")

    p(f"  Mycenaean Linear B cult vocabulary (LinB):  {len(LINB_CULT_INV)} tokens")
    by_domain: Dict[str, int] = Counter([d for _, d, _, _ in LINB_CULT_TAGGED])
    for d, n in sorted(by_domain.items()):
        p(f"    {d:10s}: {n}")
    p("    Examples: " + ", ".join(LINB_CULT_INV[:8]))
    p("")

    p(f"  Cypro-Minoan sign-equivalent transcriptions (CM):  {len(CM_INV)} tokens")
    by_cl: Dict[str, int] = Counter([c for _, c, _, _ in CM_TAGGED])
    for c, n in sorted(by_cl.items()):
        p(f"    {c:10s}: {n}")
    p("    Examples: " + ", ".join(CM_INV[:8]))
    p("    Note: CM is undeciphered.  Sign-equivalent reads only.")
    p("")

    p(f"  Ugaritic religious vocabulary (KTU-corpus):  {len(UGARITIC_INV)} tokens")
    by_dom: Dict[str, int] = Counter([d for _, d, _, _ in UGARITIC_TAGGED])
    for d, n in sorted(by_dom.items()):
        p(f"    {d:10s}: {n}")
    p("    Examples: " + ", ".join(UGARITIC_INV[:8]))
    p("")
    p(f"  Hurrian inventory (R289, lifted):  {len(HURRIAN_INV)} tokens")
    p(f"  LinA-LIBATION inventory (R257):  {len(LINA_LIBATION)} tokens")
    p("")

    # ---------------- Section B: per-strong-match attestation ----------------
    p("=" * 78)
    p("B. STRONG HURRIAN-LinA MATCHES (R289 STRICT)")
    p("   Test koine attestation: does each Hurrian form match LBA corpora?")
    p("=" * 78)
    p("")
    p("  Method: for each Hurrian form linked to LinA via R273 STRICT,")
    p("  test whether the Hurrian form ALSO appears (STRICT or PARTIAL)")
    p("  in LinB cult / Cypro-Minoan / Ugaritic religious corpora.")
    p("  An attestation across 2+ corpora suggests LBA KOINE diffusion.")
    p("")
    p(f"  {'LinA token':<22s}{'Hurrian':<14s}{'dom':<10s}"
      f"{'LinB':<14s}{'CM':<14s}{'Ugaritic':<14s}{'#corp':<7s}")
    p("  " + "-" * 92)

    summary_strict: List[Dict] = []
    for lina_t, hur_form, hur_dom, kind, hur_sk, lina_sk in HURRIAN_LINA_STRONG:
        attestations = {}
        attestations["LinB"] = is_attested_in_corpus(hur_form, LINB_CULT_INV,
                                                    allow_partial=True)
        attestations["CM"] = is_attested_in_corpus(hur_form, CM_INV,
                                                  allow_partial=True)
        attestations["Ugaritic"] = is_attested_in_corpus(hur_form, UGARITIC_INV,
                                                       allow_partial=True)
        n_corp = sum(1 for v in attestations.values() if v[0])

        def fmt_attest(at: Tuple[bool, str, str, str]) -> str:
            matched, best_form, kind_, label = at
            if matched:
                if label == "STRICT":
                    return f"S:{best_form[:10]}"
                else:
                    return f"P:{best_form[:10]}"
            return "-"

        p(f"  {lina_t:<22s}{hur_form:<14s}{hur_dom:<10s}"
          f"{fmt_attest(attestations['LinB']):<14s}"
          f"{fmt_attest(attestations['CM']):<14s}"
          f"{fmt_attest(attestations['Ugaritic']):<14s}"
          f"{n_corp:<7d}")
        summary_strict.append({
            "lina": lina_t, "hurrian": hur_form, "domain": hur_dom,
            "n_corp": n_corp, "attestations": attestations})
    p("")
    p("  Legend: S = STRICT match (R273), P = PARTIAL match, '-' = no match.")
    p("  '#corp' = number of LBA corpora (out of 3) showing match.")
    p("")

    # Counts
    n_match_2plus_partial = sum(1 for s in summary_strict if s["n_corp"] >= 2)
    n_match_3 = sum(1 for s in summary_strict if s["n_corp"] == 3)
    n_match_1 = sum(1 for s in summary_strict if s["n_corp"] == 1)
    n_match_0 = sum(1 for s in summary_strict if s["n_corp"] == 0)
    n_strict_total = len(summary_strict)
    p(f"  Strong Hurrian-LinA matches: {n_strict_total}")
    p(f"  - Replicated in ALL 3 LBA corpora      : {n_match_3}")
    p(f"  - Replicated in 2+ LBA corpora (koine) : {n_match_2plus_partial}"
      f"  ({100.0 * n_match_2plus_partial / n_strict_total:.1f}%)")
    p(f"  - Replicated in exactly 1 LBA corpus   : {n_match_1}")
    p(f"  - Replicated in 0 LBA corpora          : {n_match_0}"
      f"  ({100.0 * n_match_0 / n_strict_total:.1f}%)")
    p("")

    # STRICT-only re-run (excluding PARTIAL noise)
    p("  STRICT-only attestation (STRICT matches only, partials excluded):")
    p(f"  {'LinA token':<22s}{'Hurrian':<14s}{'LinB':<10s}{'CM':<10s}"
      f"{'Ugaritic':<10s}{'#corp':<7s}")
    p("  " + "-" * 78)
    n_strict_attest_2plus = 0
    n_strict_attest_1 = 0
    n_strict_attest_0 = 0
    for s in summary_strict:
        hur = s["hurrian"]
        b1 = is_attested_strict_only(hur, LINB_CULT_INV)
        b2 = is_attested_strict_only(hur, CM_INV)
        b3 = is_attested_strict_only(hur, UGARITIC_INV)
        n = (1 if b1[0] else 0) + (1 if b2[0] else 0) + (1 if b3[0] else 0)
        if n >= 2:
            n_strict_attest_2plus += 1
        elif n == 1:
            n_strict_attest_1 += 1
        else:
            n_strict_attest_0 += 1
        def fmt_strict(b):
            return b[1][:8] if b[0] else "-"
        p(f"  {s['lina']:<22s}{hur:<14s}"
          f"{fmt_strict(b1):<10s}{fmt_strict(b2):<10s}{fmt_strict(b3):<10s}"
          f"{n:<7d}")
    p("")
    p(f"  STRICT-only replication rates:")
    p(f"  - in 2+ corpora       : {n_strict_attest_2plus} / {n_strict_total}"
      f"  ({100.0 * n_strict_attest_2plus / n_strict_total:.1f}%)")
    p(f"  - in 1 corpus         : {n_strict_attest_1} / {n_strict_total}"
      f"  ({100.0 * n_strict_attest_1 / n_strict_total:.1f}%)")
    p(f"  - in 0 corpora        : {n_strict_attest_0} / {n_strict_total}"
      f"  ({100.0 * n_strict_attest_0 / n_strict_total:.1f}%)")
    p("")

    # ---------------- Section C: KEY-Hurrian-form tests ----------------
    p("=" * 78)
    p("C. KEY HURRIAN THEONYM TESTS  (specifically named in R290 brief)")
    p("=" * 78)
    p("")
    p("  Hurrian theonyms named as key tests:")
    p("  - Sharruma : LinA, LinB?, CM?, Ugaritic?")
    p("  - Hebat / Hepatu : LinA, LinB?, CM?, Ugaritic?")
    p("  - Ishhara : LinA, LinB?, CM?, Ugaritic?")
    p("  - Teshub : LinA, LinB?, CM?, Ugaritic?")
    p("  - Apaliunas -> Apollon : classic LBA koine theonym")
    p("")
    key_theonyms = ["Sharruma", "Hebat", "Hepatu", "Ishhara", "Teshub",
                    "Tessub", "Tesheb", "Allani", "Pinikir", "Nupatik",
                    "Kushuh", "Shimegi"]
    p(f"  {'Hurrian':<15s}{'LinA?':<14s}{'LinB?':<14s}{'CM?':<14s}{'Ugaritic?':<14s}{'#all4':<7s}")
    p("  " + "-" * 78)
    for hur in key_theonyms:
        a_la = is_attested_in_corpus(hur, LINA_LIBATION, allow_partial=True)
        a_lb = is_attested_in_corpus(hur, LINB_CULT_INV, allow_partial=True)
        a_cm = is_attested_in_corpus(hur, CM_INV, allow_partial=True)
        a_ug = is_attested_in_corpus(hur, UGARITIC_INV, allow_partial=True)
        n_all4 = sum(1 for x in [a_la, a_lb, a_cm, a_ug] if x[0])
        def f(at):
            m, fm, k, l = at
            return f"{('S' if l=='STRICT' else 'P')}:{fm[:11]}" if m else "-"
        p(f"  {hur:<15s}{f(a_la):<14s}{f(a_lb):<14s}{f(a_cm):<14s}{f(a_ug):<14s}{n_all4:<7d}")
    p("")
    p("  Interpretation:")
    p("  - Hurrian theonym in ALL 4 corpora -> strong LBA koine evidence.")
    p("  - Hurrian theonym in LinA-only -> substrate-direct candidate.")
    p("  - Hurrian theonym in LinA + Ugaritic ONLY -> Mitanni-Levantine")
    p("    transfer, possibly NOT through Aegean (so LinA match could be")
    p("    direct, not koine through Mycenaeans).")
    p("  - Hurrian theonym in LinA + LinB + CM -> Aegean-LBA cult koine.")
    p("")

    # ---------------- Section D: KEY LinA tokens ----------------
    p("=" * 78)
    p("D. KEY LinA TOKEN TESTS  (R290 brief)")
    p("=" * 78)
    p("")
    p("  R290 brief calls out:")
    p("  - KU-PA-NU : Hurrian match? LinB?")
    p("  - TI-TI-KU : Hurrian match? LinB?")
    p("")
    key_lina = ["KU-PA-NU", "TI-TI-KU"]
    p(f"  {'LinA':<14s}{'best Hurrian':<14s}{'best LinB':<14s}{'best CM':<14s}{'best Ugaritic':<14s}")
    p("  " + "-" * 78)
    for la in key_lina:
        sk_la = skeleton(la)
        if not sk_la:
            continue
        bh = best_match(sk_la, HURRIAN_INV)
        bb = best_match(sk_la, LINB_CULT_INV)
        bc = best_match(sk_la, CM_INV)
        bu = best_match(sk_la, UGARITIC_INV)
        def f2(b):
            form, skel, kind, label = b
            if label == "NONE":
                return "-"
            return f"{('S' if label=='STRICT' else 'P')}:{form[:11]}"
        p(f"  {la:<14s}{f2(bh):<14s}{f2(bb):<14s}{f2(bc):<14s}{f2(bu):<14s}")
    p("")
    p("  Apaliunas / Apollon classic LBA koine test:")
    apaliunas = "Apaliunas"
    a_la = is_attested_in_corpus(apaliunas, LINA_LIBATION, allow_partial=True)
    a_lb = is_attested_in_corpus(apaliunas, LINB_CULT_INV, allow_partial=True)
    a_cm = is_attested_in_corpus(apaliunas, CM_INV, allow_partial=True)
    a_ug = is_attested_in_corpus(apaliunas, UGARITIC_INV, allow_partial=True)
    a_hu = is_attested_in_corpus(apaliunas, HURRIAN_INV, allow_partial=True)
    def f3(at):
        m, fm, k, l = at
        return f"{('S' if l=='STRICT' else 'P')}:{fm[:11]}" if m else "-"
    p(f"  Apaliunas vs LinA  : {f3(a_la)}")
    p(f"  Apaliunas vs LinB  : {f3(a_lb)}")
    p(f"  Apaliunas vs CM    : {f3(a_cm)}")
    p(f"  Apaliunas vs Ugar. : {f3(a_ug)}")
    p(f"  Apaliunas vs Hurr. : {f3(a_hu)}")
    p("")

    # ---------------- Section E: full Hurrian inventory cross-corpus rate ----
    p("=" * 78)
    p("E. ALL-HURRIAN x LBA-CORPORA: cross-corpus replication rate")
    p("=" * 78)
    p("")
    p(f"  Hurrian inventory size: {len(HURRIAN_INV)}")
    p(f"  For each Hurrian form: # of LBA corpora (LinA, LinB, CM, Ugaritic)")
    p(f"  in which it has a PARTIAL or STRICT match.")
    p("")
    corp_count_dist: Counter = Counter()
    strict_count_dist: Counter = Counter()
    per_hurrian: List[Dict] = []
    for hur in HURRIAN_INV:
        a_la = is_attested_in_corpus(hur, LINA_LIBATION, allow_partial=True)
        a_lb = is_attested_in_corpus(hur, LINB_CULT_INV, allow_partial=True)
        a_cm = is_attested_in_corpus(hur, CM_INV, allow_partial=True)
        a_ug = is_attested_in_corpus(hur, UGARITIC_INV, allow_partial=True)
        n_partial = sum(1 for x in [a_la, a_lb, a_cm, a_ug] if x[0])
        n_strict = sum(1 for x in [a_la, a_lb, a_cm, a_ug] if x[3] == "STRICT")
        corp_count_dist[n_partial] += 1
        strict_count_dist[n_strict] += 1
        per_hurrian.append({
            "hurrian": hur, "dom": HURRIAN_DOMAIN.get(hur, "?"),
            "n_partial": n_partial, "n_strict": n_strict,
            "la": a_la, "lb": a_lb, "cm": a_cm, "ug": a_ug,
        })
    p(f"  PARTIAL-or-stricter coverage distribution:")
    p(f"    {'# corpora':<12s}{'count':<8s}{'rate':<8s}")
    for k in sorted(corp_count_dist.keys()):
        c = corp_count_dist[k]
        p(f"    {k:<12d}{c:<8d}{100.0 * c / len(HURRIAN_INV):>6.1f}%")
    p("")
    p(f"  STRICT-only coverage distribution:")
    p(f"    {'# corpora':<12s}{'count':<8s}{'rate':<8s}")
    for k in sorted(strict_count_dist.keys()):
        c = strict_count_dist[k]
        p(f"    {k:<12d}{c:<8d}{100.0 * c / len(HURRIAN_INV):>6.1f}%")
    p("")

    # Hurrian forms matching 3+ corpora (likely koine candidates)
    p("  HURRIAN FORMS matching 3+ LBA corpora (koine candidates):")
    p(f"  {'Hurrian':<15s}{'dom':<10s}{'LinA':<11s}{'LinB':<11s}{'CM':<11s}{'Ugar':<11s}")
    p("  " + "-" * 80)
    for ph in sorted(per_hurrian, key=lambda x: -x["n_partial"]):
        if ph["n_partial"] >= 3:
            def fmtshort(at):
                m, fm, k, l = at
                return f"{('S' if l=='STRICT' else 'P')}:{fm[:8]}" if m else "-"
            p(f"  {ph['hurrian']:<15s}{ph['dom']:<10s}"
              f"{fmtshort(ph['la']):<11s}{fmtshort(ph['lb']):<11s}"
              f"{fmtshort(ph['cm']):<11s}{fmtshort(ph['ug']):<11s}")
    p("")
    p("  HURRIAN FORMS matching LinA-only (substrate-direct candidates):")
    p(f"  {'Hurrian':<15s}{'dom':<10s}{'LinA':<22s}")
    p("  " + "-" * 60)
    n_lina_only = 0
    for ph in per_hurrian:
        if ph["la"][0] and not (ph["lb"][0] or ph["cm"][0] or ph["ug"][0]):
            n_lina_only += 1
            la_label = ph["la"][3]
            la_form = ph["la"][1]
            p(f"  {ph['hurrian']:<15s}{ph['dom']:<10s}"
              f"{('S' if la_label=='STRICT' else 'P')}:{la_form:<18s}")
    p(f"  Total LinA-only: {n_lina_only}")
    p("")

    # ---------------- Section F: cross-corpus phonotactic profile ----------
    p("=" * 78)
    p("F. CROSS-CORPUS BIGRAM PHONOTACTIC PROFILE")
    p("=" * 78)
    p("")
    p("  Compute KL-divergence of LinA-LIBATION against each LBA corpus")
    p("  and against Hurrian.  If all four LBA corpora have low KL to")
    p("  LinA-LIBATION, the koine-profile interpretation is supported")
    p("  (all share LBA bigram profile).  If only Hurrian has low KL,")
    p("  the substrate-direct interpretation is supported.")
    p("")
    alphabet_2 = build_shared_alphabet(
        [LINA_LIBATION, HURRIAN_INV, LINB_CULT_INV, CM_INV, UGARITIC_INV], 2)
    p(f"  Bigram alphabet size (5-corpora panel): {len(alphabet_2)}")
    p("")
    p("  LinA-LIBATION (target) KL vs candidate corpora:")
    p(f"    {'Corpus':<20s}{'N_inv':<8s}{'KL_2g':<10s}")
    p("    " + "-" * 38)
    kl_pairs = [
        ("Hurrian (R289)", HURRIAN_INV),
        ("LinB cult",      LINB_CULT_INV),
        ("Cypro-Minoan",   CM_INV),
        ("Ugaritic",       UGARITIC_INV),
    ]
    rows: List[Tuple[str, int, float]] = []
    for nm, inv in kl_pairs:
        kl = phonotactic_kl(LINA_LIBATION, inv, alphabet_2)
        rows.append((nm, len(inv), kl))
    rows.sort(key=lambda r: r[2])
    for nm, ni, kl in rows:
        p(f"    {nm:<20s}{ni:<8d}{kl:<10.4f}")
    p("")
    p("  Interpretation: lower KL = closer phonotactic profile.")
    if rows[0][0] == "Hurrian (R289)":
        p("  Hurrian retains rank-1 phonotactic profile.")
    else:
        p(f"  Top phonotactic match: {rows[0][0]} (KL={rows[0][2]:.4f})")
        p("  -> If a Mediterranean corpus (LinB / CM / Ugaritic) is closer")
        p("     to LinA than Hurrian, the koine reading is strengthened.")
    p("")

    # ---------------- Section G: Hurrian-LBA-koine cross-attestation ----
    p("=" * 78)
    p("G. HURRIAN-LBA REPLICATION: per-corpus cognate scores")
    p("=" * 78)
    p("")
    p("  Treat the Hurrian inventory as TARGET; score against each LBA")
    p("  cult corpus using R273 symmetric matcher.  If Hurrian has high")
    p("  STRICT match rates against LinB / CM / Ugaritic, the koine")
    p("  interpretation is corroborated (shared vocab in all LBA corpora).")
    p("")
    p(f"  {'Target':<20s}{'Corpus':<20s}{'STRICT%':<10s}{'LENIENT%':<10s}"
      f"{'#strict':<10s}{'#part':<10s}{'#none':<10s}")
    p("  " + "-" * 92)
    for target_name, target_inv in [("Hurrian (R289)", HURRIAN_INV)]:
        for cor_name, cor_inv in [
            ("LinA-LIBATION", LINA_LIBATION),
            ("LinB cult",     LINB_CULT_INV),
            ("Cypro-Minoan",  CM_INV),
            ("Ugaritic",      UGARITIC_INV),
        ]:
            strict_rate, lenient_rate, ns, np_, nn = cognate_score(
                target_inv, cor_inv, min_len=3)
            p(f"  {target_name:<20s}{cor_name:<20s}"
              f"{strict_rate*100:>7.1f}%   {lenient_rate*100:>7.1f}%   "
              f"{ns:<10d}{np_:<10d}{nn:<10d}")
    p("")
    p("  Now reverse: each LBA cult corpus -> Hurrian (does each LBA token")
    p("  have a Hurrian skeleton match?).")
    p("")
    p(f"  {'Target':<20s}{'Corpus':<20s}{'STRICT%':<10s}{'LENIENT%':<10s}"
      f"{'#strict':<10s}{'#part':<10s}{'#none':<10s}")
    p("  " + "-" * 92)
    for tn, ti in [("LinB cult", LINB_CULT_INV),
                   ("Cypro-Minoan", CM_INV),
                   ("Ugaritic", UGARITIC_INV)]:
        sr, lr, ns, np_, nn = cognate_score(ti, HURRIAN_INV, min_len=3)
        p(f"  {tn:<20s}{'Hurrian (R289)':<20s}"
          f"{sr*100:>7.1f}%   {lr*100:>7.1f}%   "
          f"{ns:<10d}{np_:<10d}{nn:<10d}")
    p("")

    # ---------------- Section H: koine score and verdict ----------------
    p("=" * 78)
    p("H. KOINE SCORE AND VERDICT")
    p("=" * 78)
    p("")
    p("  KOINE SCORE definitions:")
    p("  - LENIENT koine score = fraction of strong Hurrian-LinA")
    p("    matches that ALSO appear (PARTIAL or STRICT) in 2+ other")
    p("    LBA corpora (LinB / CM / Ugaritic).")
    p("  - STRICT koine score = same but requires STRICT match in")
    p("    each LBA corpus (no PARTIAL).")
    p("")
    lenient_score = n_match_2plus_partial / n_strict_total if n_strict_total else 0.0
    strict_score = n_strict_attest_2plus / n_strict_total if n_strict_total else 0.0
    p(f"  Strong Hurrian-LinA matches: {n_strict_total}")
    p(f"  LENIENT koine score: {n_match_2plus_partial}/{n_strict_total} = "
      f"{lenient_score:.3f}  ({lenient_score*100:.1f}%)")
    p(f"  STRICT koine score : {n_strict_attest_2plus}/{n_strict_total} = "
      f"{strict_score:.3f}  ({strict_score*100:.1f}%)")
    p("")

    # Verdict thresholds (preregistered in R290 brief):
    #   STRICT > 0.50 -> KOINE confirmed
    #   STRICT < 0.20 -> substrate-direct
    p("  Preregistered verdict thresholds (R290 brief):")
    p("    STRICT koine score > 0.50 -> KOINE EXPLANATION confirmed")
    p("    STRICT koine score < 0.20 -> Hurrian-LinA substrate-direct")
    p("    STRICT in 0.20-0.50      -> mixed / inconclusive")
    p("")

    if strict_score > 0.50:
        verdict = "KOINE EXPLANATION CONFIRMED"
        implication = (
            "Strong Hurrian-LinA matches replicate in 2+ LBA cult\n"
            "  corpora.  Hurrian's R289 lead reflects diffusion through\n"
            "  the LBA religious koine, NOT direct substrate inheritance.\n"
            "  H_HURRIAN drops from 'serious L2 candidate' to 'koine-\n"
            "  artifact': real signal but NOT diagnostic of L2 substrate.")
    elif strict_score < 0.20:
        verdict = "SUBSTRATE-DIRECT  (koine rejected)"
        implication = (
            "Strong Hurrian-LinA matches DO NOT replicate in other LBA\n"
            "  corpora.  Hurrian similarity is substrate-specific, not\n"
            "  koine-mediated.  H_HURRIAN remains a SERIOUS L2 candidate.")
    else:
        verdict = "INCONCLUSIVE  (mixed signal)"
        implication = (
            "Some Hurrian-LinA matches replicate in other LBA corpora,\n"
            "  some do not.  The R289 finding is partly koine-mediated\n"
            "  and partly substrate-specific.  H_HURRIAN remains a\n"
            "  candidate but with reduced confidence.")
    p(f"  STRICT-koine verdict: {verdict}")
    p(f"  Implication:")
    for ln in implication.split("\n"):
        p("    " + ln.strip("\n"))
    p("")
    if lenient_score > 0.50:
        v2 = "KOINE EXPLANATION CONFIRMED  (lenient threshold)"
    elif lenient_score < 0.20:
        v2 = "SUBSTRATE-DIRECT  (lenient threshold)"
    else:
        v2 = "INCONCLUSIVE  (lenient threshold)"
    p(f"  LENIENT-koine verdict: {v2}")
    p("")

    # ---------------- Section I: per-match attribution ----------------
    p("=" * 78)
    p("I. PER-MATCH ATTRIBUTION: WHICH HURRIAN-LinA STRONG MATCHES ARE KOINE?")
    p("=" * 78)
    p("")
    p("  For each strong Hurrian-LinA match, classify under koine vs")
    p("  substrate-direct, given its replication in LBA corpora.")
    p("")
    p(f"  {'LinA token':<22s}{'Hurrian':<14s}{'#corpora':<10s}{'class':<22s}")
    p("  " + "-" * 70)
    n_koine = 0
    n_partial_koine = 0
    n_substrate = 0
    for s in summary_strict:
        nc = s["n_corp"]
        if nc >= 2:
            classification = "KOINE-mediated"
            n_koine += 1
        elif nc == 1:
            classification = "borderline (1-corpus)"
            n_partial_koine += 1
        else:
            classification = "SUBSTRATE-direct"
            n_substrate += 1
        p(f"  {s['lina']:<22s}{s['hurrian']:<14s}{nc:<10d}{classification:<22s}")
    p("")
    p(f"  Summary:")
    p(f"    KOINE-mediated (in 2+ corpora)   : {n_koine}  "
      f"({100.0 * n_koine / n_strict_total:.1f}%)")
    p(f"    Borderline (in 1 corpus)         : {n_partial_koine}  "
      f"({100.0 * n_partial_koine / n_strict_total:.1f}%)")
    p(f"    SUBSTRATE-direct (in 0 corpora)  : {n_substrate}  "
      f"({100.0 * n_substrate / n_strict_total:.1f}%)")
    p("")

    # ---------------- Section J: L2 sub-bucket implications ----------------
    p("=" * 78)
    p("J. L2 SUB-BUCKET IMPLICATIONS")
    p("=" * 78)
    p("")
    p("  R289 added H_HURRIAN as L2 candidate with posterior (consensus)")
    p("  = 0.0228 (small mass, but identifiable as serious candidate).")
    p("")
    p("  R290 outcome -> adjust H_HURRIAN weighting:")
    p("")
    if strict_score > 0.50:
        p("  R290 finds KOINE EXPLANATION confirmed.  H_HURRIAN should be")
        p("  RECLASSIFIED as 'koine artifact' rather than substrate L2:")
        p("    * H_HURRIAN posterior remains low; do not promote to L2 family")
        p("    * The Hurrian signal is REAL but reflects LBA cult diffusion")
        p("    * The PROPER L2 candidates remain Anatolian-IE, Hattic, Luwic")
        p("    * Hurrian explains specific theonyms (Sharruma, perhaps Hebat)")
        p("      via LBA koine, but NOT a substrate L2 inheritance.")
    elif strict_score < 0.20:
        p("  R290 finds Hurrian-LinA matches NOT replicated in LBA koine.")
        p("  H_HURRIAN is substrate-direct:")
        p("    * H_HURRIAN posterior could be UPWEIGHTED in next refresh")
        p("    * The Hurrian signal is substrate-specific")
        p("    * Geographic implausibility (NE Anatolia vs Crete) remains")
        p("      the key OPEN PROBLEM.")
    else:
        p("  R290 finds inconclusive evidence.  H_HURRIAN remains a")
        p("  candidate at low posterior; the signal mixes koine and")
        p("  substrate contributions.")
    p("")

    # ---------------- Section K: caveats ----------------
    p("=" * 78)
    p("K. CAVEATS")
    p("=" * 78)
    p("")
    p("  1. LIMITED CYPRO-MINOAN CORPUS.  CM is undeciphered; we use")
    p("     ~30 sign-equivalent transcriptions from Olivier 2007 / Ferrara")
    p("     2012-13.  Sign-values are debated, so CM matches are tentative.")
    p("")
    p("  2. UGARITIC HURRIAN-INFLUENCE INTERPRETATION IS CONTESTED.  Some")
    p("     Hurrian theonyms in Ugaritic ritual (Ishhara, Hebat) could be")
    p("     LOAN from a 3rd source rather than evidence of LBA koine.")
    p("     Mayer 1980 catalogues the corpus; Pardee 2002 is more")
    p("     skeptical of generalized Hurrian influence.")
    p("")
    p("  3. LBA CHRONOLOGY SHIFTS.  The LinB corpus is c.1450-1190 BCE.")
    p("     Ugarit destruction is c.1190 BCE.  CM 2 tablets are ~1300 BCE.")
    p("     Linear A peaks earlier (c.1700-1450 BCE).  A LinA-LBA koine")
    p("     reading requires arguing that LinA's later phase overlaps the")
    p("     LBA koine, which is chronologically constrained.")
    p("")
    p("  4. CORPUS-SIZE BIAS.  Each LBA corpus is ~30 tokens, much smaller")
    p("     than Hurrian (101).  A larger LBA corpus could increase match")
    p("     rates.  We report STRICT-only as a more conservative test.")
    p("")
    p("  5. R273 MATCHER SENSITIVITY.  At min_len=3 the symmetric matcher")
    p("     can fire on short shared sequences.  We rely on R273's")
    p("     floor; this is the established R273/R282/R285/R288/R289")
    p("     baseline.")
    p("")
    p("  6. KOINE != ABSENCE OF SUBSTRATE.  Even if Hurrian-LinA matches")
    p("     are koine-mediated, this does NOT prove LinA has no L2")
    p("     substrate.  It only narrows the role Hurrian plays:")
    p("     Hurrian signal becomes diffusion-evidence, not")
    p("     substrate-evidence.  Hattic / Luwic / Anatolian-IE remain")
    p("     candidate L2 families.")
    p("")
    p("  7. THE STRONG-MATCH SET IS SMALL (N=6).  Verdicts based on small")
    p("     match-set fractions are statistically thin.  Direction is")
    p("     informative but exact koine score should be read with caution.")
    p("")

    p("=" * 78)
    p("END R290")
    p("=" * 78)

    out = "\n".join(lines) + "\n"
    OUT_PATH.write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
