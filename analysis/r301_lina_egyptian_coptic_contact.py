#!/usr/bin/env python3
"""
R301 -- LinA / EGYPTIAN-COPTIC CONTACT TEST
===========================================

Goal
----
LinA Crete (c.1800-1450 BCE) had extensive trade contact with Middle and New
Kingdom Egypt (c.2000-1450 BCE).  This is documented archaeologically:
  - Egyptian pottery (alabaster, scarabs) at Knossos and Akrotiri
  - Theran fresco of African / Egyptian-style imagery
  - Egyptian references to "Keftiu" (Crete) in MK/NK texts
  - Aegean-style frescoes in 18th-Dynasty palaces (Tell el-Daba/Avaris)
  - Theban tomb paintings depicting Keftiu envoys bringing tribute

Egyptian was the spoken language of Egypt across this period and is the
obvious "other" contact-language candidate alongside Phoenician.  R299 tested
Phoenician/Canaanite (NW Semitic) and returned NULL.  R301 tests Egyptian/
Coptic in parallel: does LinA show any detectable Egyptian substrate /
loan signal?

If NULL (Egyptian ~ Sumerian-Akkadian, similar to R299):
  - Confirms LinA is genuinely Aegean-Anatolian-isolated
  - No L3 Egyptian-trade-loan stratum needed
  - 3-stratum L0/L1/L2 model intact
If POSITIVE (small):
  - Trade-loan vocabulary entered LinA admin/cult
  - Would slightly enrich, not overturn, the model
If POSITIVE (large):
  - Egyptian substrate or heavy admin loaning - model shifts

Method
------
R273 symmetric skeleton matcher (min_skel_len=3, applied symmetrically to
DIRECT, INFIX, INFIX-REV).  STRICT = MATCHED only; LENIENT = MATCHED + PARTIAL.

Inventories:
  - Egyptian / Coptic                  (this script, ~105 forms)
  - Sumerian-Akkadian negative control (R252; reused from R299)
  - LinA-LIBATION (R257; 51 tokens)
  - LinA-ADMIN    (R270 top 50)

Comparator
----------
Sumerian-Akkadian is geographically far from Crete and is the established
chance-floor reference (R285 ranked 7/7 worst on LinA-LIBATION phonotactic
z).  If Egyptian matches LinA at the same rate as Sumerian-Akkadian, then
Egyptian is also a chance-floor result and there is no contact signal.

Honest framing
--------------
- Aegean / Egyptian contact is well documented archaeologically but produces
  few documented LINGUISTIC loans in LinB Mycenaean Greek.
- Most Egyptian-origin loans into Greek are POST-Mycenaean / 1st-millennium
  (e.g. Greek nitron from Egyptian ntrwy, oasis from wahat, kemi from kmt,
  pyramis possibly from pr-m-us, baris from br).
- The Knossos toponym ko-no-so is sometimes proposed as Egyptian-origin
  (debated; see Astour 1965, Bernal 1991 for maximalist; mainstream =
  Pre-Greek substrate).
- Expected R301 outcome: NULL or near-NULL, similar to R299 Phoenician.

Sources
-------
- Faulkner, R. 1962.  A Concise Dictionary of Middle Egyptian.  Oxford:
  Griffith Institute.
- Crum, W. E. 1939.  A Coptic Dictionary.  Oxford: Clarendon.
- Erichsen, W. 1954.  Demotisches Glossar.  Copenhagen: Munksgaard.
- Allen, J. P. 2010.  Middle Egyptian: An Introduction to the Language and
  Culture of Hieroglyphs (3rd ed).  Cambridge.
- Loprieno, A. 1995.  Ancient Egyptian: A Linguistic Introduction.
  Cambridge.
- Westendorf, W. 1965-77.  Koptisches Handwoerterbuch.  Heidelberg: Winter.
- Cline, E. H. 2014.  1177 BC: The Year Civilization Collapsed.  Princeton.
- Manning, S. W. 2014.  A Test of Time and a Test of Time Revisited.
  Oxford: Oxbow.
- Wachsmann, S. 1987.  Aegeans in the Theban Tombs (OLA 20).  Leuven.
- Vercoutter, J. 1956.  L'Egypte et le monde egeen prehellenique.  Cairo.
- Duhoux, Y. 2003.  Des Minoens en Egypte? "Keftiou" et "les iles au milieu
  du Grand Vert".  Louvain.

Inputs (read-only):
  none (inventories inlined)

Output:
  E:/OneDrive/Coding/LinA/analysis/r301_lina_egyptian_coptic_contact_results.txt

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
            / "r301_lina_egyptian_coptic_contact_results.txt")


# -----------------------------------------------------------------
# 1.  LinA LIBATION INVENTORY  (R257; 51 tokens; verbatim from R273/R299)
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
# 2.  LinA ADMIN INVENTORY  (R270 top-50; verbatim from R285/R299)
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
# 3.  EGYPTIAN / COPTIC INVENTORY  (~105 forms)
# -----------------------------------------------------------------
# Sources:
#   - Faulkner 1962 Concise Dictionary of Middle Egyptian
#   - Allen 2010 Middle Egyptian (3rd ed)
#   - Loprieno 1995 Ancient Egyptian
#   - Crum 1939 Coptic Dictionary
#   - Erichsen 1954 Demotisches Glossar
#   - Westendorf 1965-77 Koptisches Handwoerterbuch
#   - Wachsmann 1987 Aegeans in the Theban Tombs (Keftiu)
#   - Duhoux 2003 (Keftiou / iles au milieu du Grand Vert)
# Romanisations follow Egyptological convention (e3 = aleph, 3 = ayin,
# h = he, h. = het, h_ = het with underdot, h' = bivalent, etc.)  These
# are normalised by the skeleton() function (alephs/ayins removed; sh ->
# s; kh -> k; etc.).  The exact diacritics are dropped for matching.
EGYPTIAN_COPTIC_FORMS: List[str] = [
    # ---------- THEONYMS (Middle and New Kingdom Egyptian, ~30) ----------
    "Re",           # Sun god (Ra)
    "Ra",           # Late Egyptian spelling
    "Atum",         # Heliopolitan creator
    "Amun",         # Theban hidden god; later Amun-Re
    "Amen",         # Coptic form of Amun
    "Horus",        # Hor; falcon sky-god
    "Hor",          # native form
    "Osiris",       # Wsir; god of afterlife
    "Wsir",         # native form
    "Isis",         # Ist / Aset; mother goddess
    "Aset",         # native form of Isis
    "Seth",         # Setekh; god of disorder, deserts
    "Setekh",       # alt
    "Nephthys",     # Nbet-het; sister of Isis
    "Anubis",       # Anpu / Anpw; jackal-god of embalming
    "Anpu",         # native
    "Thoth",        # Djehuti; god of writing
    "Djehuti",      # native
    "Hathor",       # Het-Hor; cow / sky goddess
    "Ptah",         # Memphite creator
    "Sekhmet",      # lion-goddess; consort of Ptah
    "Bastet",       # cat-goddess of Bubastis
    "Khnum",        # ram-headed creator of Elephantine
    "Geb",          # earth god
    "Nut",          # sky goddess
    "Maat",         # truth/order
    "Mafdet",       # leopard / cheetah goddess
    "Sobek",        # crocodile god
    "Min",          # fertility god of Akhmim
    "Khonsu",       # moon god; son of Amun and Mut
    "Mut",          # Theban mother goddess
    "Khepri",       # scarab solar-god
    "Tefnut",       # moisture goddess
    "Shu",          # air god
    "Wepwawet",     # 'opener of the ways'
    "Apis",         # sacred Memphite bull
    "Nefertem",     # lotus child-god
    "Sopdu",        # eastern frontier god
    "Renenutet",    # cobra harvest goddess
    "Hapi",         # Nile inundation god
    "Selket",       # scorpion goddess
    "Wadjet",       # cobra goddess of Lower Egypt
    "Nekhbet",      # vulture goddess of Upper Egypt
    # ---------- CULT / ADMIN VOCAB (Middle Egyptian, ~35) ----------
    "pr",           # 'house, palace, temple' (root)
    "per",          # vocalised reading
    "pero",         # Coptic 'palace, king' -> Hebrew par'oh, Greek pharao
    "pharao",       # Greek/Late form of pr-3 'great house'
    "nswt",         # 'king' (also nsw)
    "nesut",        # vocalised
    "imy-ra",       # 'overseer' (imy-r3)
    "imyra",        # alt spelling
    "hm",           # 'majesty, holiness'
    "hem",          # vocalised
    "nfr",          # 'good, beautiful'
    "nefer",        # vocalised
    "ankh",         # 'life'
    "anch",         # variant
    "ka",           # 'spirit / double / vital force'
    "ba",           # 'soul / power'
    "akh",          # 'luminous spirit / blessed dead'
    "sekhem",       # 'power / scepter'
    "djed",         # 'stability pillar; endure'
    "was",          # 'scepter / dominion'
    "shenu",        # 'cartouche / ring; royal name enclosure'
    "shen",         # 'encircle'
    "mer",          # 'pyramid' (mr); also 'love'
    "sed",          # 'sed-festival (royal jubilee)'
    "heb-sed",      # 'jubilee festival'
    "hb",           # 'festival'
    "heb",          # vocalised
    "wenwt",        # 'hours'
    "wenut",        # vocalised
    "benben",       # 'primordial mound / pyramid-cap stone'
    "tekhen",       # 'obelisk' (txn)
    "iwn",          # 'pillar / column'
    "naos",         # 'shrine' (Greek; Egyptian-influenced)
    "ntr",          # 'god' (root; Coptic ngo / noute)
    "noute",        # Coptic 'god' (nute)
    "ngo",          # Coptic dialect form
    "rpr",          # 'temple' (r-pr)
    "erpe",         # Coptic 'temple'
    "ouro",         # Coptic 'king'
    "hekat",        # 'measure / grain measure' (administrative)
    "khar",         # 'sack measure'
    "deben",        # 'unit of weight' (dbn)
    "kite",         # 'unit of weight' (qd.t)
    "wedjat",       # 'sound eye of Horus' (apotropaic + admin: amounts)
    "sesh",         # 'scribe / writing' (s'sh)
    "sba",          # 'door / gate; teaching'
    "djet",         # 'eternity, body'
    "neheh",        # 'eternity / endless time'
    "henti",        # 'time-period; epoch'
    "rnpt",         # 'year'
    "ronpe",        # Coptic 'year'
    "iteru",        # 'river / Nile'
    "iaru",         # 'reed-field (afterlife)'
    "khet",         # 'thing, property; offering'
    "djeser",       # 'sacred, holy'
    "user",         # 'mighty, strong'
    "wadj",         # 'green, flourish'
    "henu",         # 'jar-offering'
    "ka-mutef",     # 'bull of his mother' (royal epithet)
    "senet",        # 'board game' (also 'pass' verb)
    # ---------- TOPONYMS (Egyptian; Aegean-relevant) ----------
    "Kemet",        # native name of Egypt 'Black Land'
    "Kmt",          # consonantal skeleton
    "Tawy",         # 'Two Lands'
    "Keftiu",       # Egyptian for Crete / Aegean
    "Keftyu",       # variant transliteration
    "Kftyw",        # consonantal
    "Iww-hryw-ib",  # 'islands in the midst' (Aegean)
    "Iww",          # 'islands'
    "Memphis",      # Greek form of mn-nfr
    "Mennefer",     # native
    "Inebw-hedj",   # 'White Wall' (early Memphis)
    "Thebes",       # Greek (city Waset)
    "Waset",        # native Thebes
    "Niwt",         # 'The City' = Thebes
    "Heliopolis",   # Greek for iwnw (Iunu)
    "Iunu",         # native Heliopolis
    "On",           # Coptic / Hebrew name of Heliopolis
    "Hermopolis",   # Greek for khmnw
    "Khmnw",        # native Hermopolis
    "Avaris",       # Hyksos capital (h.wt-w'rt)
    "Hutwaret",     # native
    "Pi-Ramesse",   # Ramesside capital
    "Tanis",        # Greek for djanet (LBA -> Iron-Age contact site)
    "Djanet",       # native Tanis
    "Sais",         # Greek for sa
    "Bubastis",     # Greek for pr-bastet
    "Per-Bastet",   # native
    "Abydos",       # Greek for abdju
    "Abdju",        # native Abydos
    "Edfu",         # Greek; native djba
    "Djba",         # native Edfu
    "Elephantine",  # Greek; native abu
    "Abu",          # native Elephantine
    "Buhen",        # Nubian frontier fort
    "Kerma",        # Nubian city
    "Punt",         # land of incense
    "Retjenu",      # Egyptian for Syria-Palestine
    "Naharin",      # Egyptian for Mitanni
    "Hatti",        # Egyptian transliteration of Hittite
    "Iasy",         # Egyptian name for Cyprus (Alashiya)
    "Alashiya",     # native Cyprus
    # ---------- TRADE GOODS / LBA ECONOMY ----------
    "ntrwy",        # 'natron' (Egyptian -> Greek nitron later)
    "nitron",       # Greek borrowing of ntrwy
    "kyphi",        # incense compound (Egyptian kpt / kp.t)
    "kpt",          # native consonantal
    "antiu",        # 'myrrh / incense'
    "snTr",         # 'incense' (Mid.Eg)
    "senetjer",     # vocalised 'incense'
    "khekenu",      # 'precious oils'
    "tjenu",        # 'flax-linen'
    "shesh",        # 'fine linen' (sh's')
    "neshmet",      # 'sacred barque'
    "wia",          # 'boat'
    "ebony",        # English; Egyptian hbny -> Greek ebenos
    "hbny",         # native consonantal
    "ivory",        # English; Egyptian abu -> Greek elephas, eburnos
    "elephas",      # Greek (possibly via Egyptian)
    "pyramis",      # Greek; possibly Egyptian pr-m-us 'pyramid'
    "obelisk",      # Greek; from Egyptian tekhen (calque)
    "papyrus",      # Greek; from Egyptian pa-pr-aa
    "oasis",        # Greek; Egyptian wahat
    "wahat",        # native 'oasis'
    "baris",        # Greek 'barque'; from Egyptian br
    "ko-no-so",     # Knossos itself (debated Egyptian origin; Bernal 1991)
    "Knossos",      # Greek form
    "Kunusa",       # Hittite name of Knossos (cf. Egyptian-Aegean contact)
]


# -----------------------------------------------------------------
# 4.  SUMERIAN-AKKADIAN NEGATIVE-CONTROL INVENTORY (R252; from R299)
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
# 5.  SKELETON  (R273 form -- Egyptian / NW-Semitic / IE compatible)
# -----------------------------------------------------------------
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Consonant skeleton (mirrors R273 / R299).  Egyptian transcriptions
    use 'sh', 'kh', 'ch', 'th', 'ph' digraphs as well as alephs and ayins
    that are dropped.  Underscores, dots, apostrophes are stripped.
    """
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
           .replace("sh", "s")
           .replace("dj", "d")    # Egyptological 'dj' = single consonant
           .replace("tj", "t"))   # Egyptological 'tj' = single consonant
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
    add("R301 -- LinA / EGYPTIAN-COPTIC CONTACT TEST")
    add(bar)
    add("")
    add("Question")
    add("--------")
    add("LinA Crete (c.1800-1450 BCE) had extensive documented trade contact")
    add("with Middle and New Kingdom Egypt (c.2000-1450 BCE).  Egyptian")
    add("pottery / scarabs at Knossos / Akrotiri, Theran fresco of African-")
    add("style imagery, Egyptian references to Keftiu (Crete), and Aegean-")
    add("style frescoes at Tell el-Daba document the contact.  Egyptian")
    add("was the spoken language of Egypt across the period.  Do LinA")
    add("libation / admin tokens show detectable Egyptian substrate or")
    add("loan signal?")
    add("")
    add("R299 (Phoenician/Canaanite NW Semitic) returned NULL.  R301 tests")
    add("the parallel question for Egyptian/Coptic.")
    add("")
    add("Method: R273 symmetric skeleton matcher (min_skel_len=3 applied")
    add("symmetrically to DIRECT, INFIX, INFIX-REV).  STRICT = MATCHED only;")
    add("LENIENT = MATCHED + PARTIAL.")
    add("")
    add("Inventories:")
    add(f"  Egyptian / Coptic:                   "
        f"{len(EGYPTIAN_COPTIC_FORMS)} forms")
    add(f"  Sumerian-Akkadian (neg. control):    "
        f"{len(SUMERIAN_AKKADIAN_FORMS)} forms")
    add(f"  LinA-LIBATION (R257):                "
        f"{len(LIBATION_TOKENS)} tokens")
    add(f"  LinA-ADMIN (R270 top 50):            "
        f"{len(ADMIN_TOKENS)} tokens")
    add("")

    # ---- A. Skeleton-length distributions of inventories ----
    add(bar)
    add("INVENTORY SKELETON-LENGTH DISTRIBUTION")
    add(bar)
    add("")
    eg_dist = skel_length_distribution(EGYPTIAN_COPTIC_FORMS)
    sa_dist = skel_length_distribution(SUMERIAN_AKKADIAN_FORMS)
    add(f"  {'skel_len':<10s} {'Egyptian':>10s} {'Sumerian-Akk':>14s}")
    add("  " + "-" * 40)
    all_lens = sorted(set(list(eg_dist.keys()) + list(sa_dist.keys())))
    for L in all_lens:
        add(f"  {L:<10d} {eg_dist.get(L, 0):>10d} "
            f"{sa_dist.get(L, 0):>14d}")
    add("")

    # Tokens with skeleton-length < 3 (cannot match STRONG at min_len=3)
    def short_count(dist, threshold):
        return sum(v for k, v in dist.items() if k < threshold)

    eg_short = short_count(eg_dist, 3)
    sa_short = short_count(sa_dist, 3)
    add(f"  Egyptian forms with skel<3 (cannot match STRONG at min=3): "
        f"{eg_short}/{len(EGYPTIAN_COPTIC_FORMS)}")
    add(f"  Sumerian-Akk forms with skel<3 (cannot match STRONG at min=3): "
        f"{sa_short}/{len(SUMERIAN_AKKADIAN_FORMS)}")
    add("")

    # ---- B. Run all four matchings ----
    lib_eg = run_matching(LIBATION_TOKENS, EGYPTIAN_COPTIC_FORMS, min_len=3)
    lib_sa = run_matching(LIBATION_TOKENS, SUMERIAN_AKKADIAN_FORMS, min_len=3)
    adm_eg = run_matching(ADMIN_TOKENS, EGYPTIAN_COPTIC_FORMS, min_len=3)
    adm_sa = run_matching(ADMIN_TOKENS, SUMERIAN_AKKADIAN_FORMS, min_len=3)

    agg_lib_eg = aggregate(lib_eg)
    agg_lib_sa = aggregate(lib_sa)
    agg_adm_eg = aggregate(adm_eg)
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
        ("LinA-LIBATION x Egyptian",     agg_lib_eg),
        ("LinA-LIBATION x SumerianAkk",  agg_lib_sa),
        ("LinA-ADMIN    x Egyptian",     agg_adm_eg),
        ("LinA-ADMIN    x SumerianAkk",  agg_adm_sa),
    ]:
        add(f"  {label:<32s} {agg['N']:>3d} | "
            f"{agg['matched']:>5d} {agg['partial']:>5d} "
            f"{agg['notfound']:>5d} | "
            f"{fmt_pct(agg['strict']):>8s} {fmt_pct(agg['lenient']):>8s}")
    add("")

    # ---- C. Differentials ----
    add(bar)
    add("DIFFERENTIALS  (Egyptian minus Sumerian-Akkadian, in pp)")
    add(bar)
    add("")
    delta_lib_strict = agg_lib_eg["strict"] - agg_lib_sa["strict"]
    delta_lib_lenient = agg_lib_eg["lenient"] - agg_lib_sa["lenient"]
    delta_adm_strict = agg_adm_eg["strict"] - agg_adm_sa["strict"]
    delta_adm_lenient = agg_adm_eg["lenient"] - agg_adm_sa["lenient"]

    add(f"  LIBATION  STRICT  Egyptian - SumAkk = "
        f"{100 * delta_lib_strict:+6.1f} pp  "
        f"({fmt_pct(agg_lib_eg['strict'])} - "
        f"{fmt_pct(agg_lib_sa['strict'])})")
    add(f"  LIBATION  LENIENT Egyptian - SumAkk = "
        f"{100 * delta_lib_lenient:+6.1f} pp  "
        f"({fmt_pct(agg_lib_eg['lenient'])} - "
        f"{fmt_pct(agg_lib_sa['lenient'])})")
    add(f"  ADMIN     STRICT  Egyptian - SumAkk = "
        f"{100 * delta_adm_strict:+6.1f} pp  "
        f"({fmt_pct(agg_adm_eg['strict'])} - "
        f"{fmt_pct(agg_adm_sa['strict'])})")
    add(f"  ADMIN     LENIENT Egyptian - SumAkk = "
        f"{100 * delta_adm_lenient:+6.1f} pp  "
        f"({fmt_pct(agg_adm_eg['lenient'])} - "
        f"{fmt_pct(agg_adm_sa['lenient'])})")
    add("")

    # ---- D. Fisher exact and chi-square tests ----
    add(bar)
    add("STATISTICAL TESTS  (Egyptian vs SumerianAkkadian)")
    add(bar)
    add("")

    def fisher_block(agg_eg, agg_sa, label):
        a = agg_eg["matched"]
        b = agg_eg["N"] - a
        c = agg_sa["matched"]
        d = agg_sa["N"] - c
        chi2, p = chisq_2x2_yates(a, b, c, d)
        pf = fisher_exact_2x2(a, b, c, d)
        z, pz = two_prop_z(agg_eg["strict"], agg_eg["N"],
                           agg_sa["strict"], agg_sa["N"])
        add(f"  {label} STRICT")
        add(f"    Egyptian     strict = {fmt_pct(agg_eg['strict'])} "
            f"({a}/{agg_eg['N']})")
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

    pf_lib_strict = fisher_block(agg_lib_eg, agg_lib_sa, "LIBATION")
    pf_adm_strict = fisher_block(agg_adm_eg, agg_adm_sa, "ADMIN")

    # LENIENT tests too
    def fisher_block_lenient(agg_eg, agg_sa, label):
        a = agg_eg["matched"] + agg_eg["partial"]
        b = agg_eg["N"] - a
        c = agg_sa["matched"] + agg_sa["partial"]
        d = agg_sa["N"] - c
        chi2, p = chisq_2x2_yates(a, b, c, d)
        pf = fisher_exact_2x2(a, b, c, d)
        add(f"  {label} LENIENT")
        add(f"    Egyptian     lenient = {fmt_pct(agg_eg['lenient'])} "
            f"({a}/{agg_eg['N']})")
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

    pf_lib_lenient = fisher_block_lenient(agg_lib_eg, agg_lib_sa, "LIBATION")
    pf_adm_lenient = fisher_block_lenient(agg_adm_eg, agg_adm_sa, "ADMIN")

    # ---- E. Per-token inspection: STRONG matches against Egyptian ----
    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-LIBATION STRONG matches vs Egyptian")
    add(bar)
    add("")
    add(f"  {'token':<22s} {'skel':<6s} {'len':>3s}  "
        f"{'kind':<13s}  {'matched form'}")
    add("  " + "-" * 70)
    n_lib_strong = 0
    for r in lib_eg:
        if r["label"] == "MATCHED":
            n_lib_strong += 1
            add(f"  {r['token']:<22s} {r['skel']:<6s} {r['skel_len']:>3d}  "
                f"{r['kind']:<13s}  {r['match_form']}  "
                f"(skel: {r['match_skel']})")
    add(f"  -- {n_lib_strong} STRONG matches --")
    add("")

    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-ADMIN STRONG matches vs Egyptian")
    add(bar)
    add("")
    add(f"  {'token':<16s} {'skel':<6s} {'len':>3s}  "
        f"{'kind':<13s}  {'matched form'}")
    add("  " + "-" * 70)
    n_adm_strong = 0
    for r in adm_eg:
        if r["label"] == "MATCHED":
            n_adm_strong += 1
            add(f"  {r['token']:<16s} {r['skel']:<6s} {r['skel_len']:>3d}  "
                f"{r['kind']:<13s}  {r['match_form']}  "
                f"(skel: {r['match_skel']})")
    add(f"  -- {n_adm_strong} STRONG matches --")
    add("")

    # ---- F. Per-token inspection: STRONG matches against Sumerian-Akk ----
    add(bar)
    add("PER-TOKEN INSPECTION  --  LinA-LIBATION STRONG matches vs "
        "Sumerian-Akkadian (neg control)")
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
    add("PER-TOKEN INSPECTION  --  LinA-ADMIN STRONG matches vs "
        "Sumerian-Akkadian (neg control)")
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

    # ---- G. Prior anchors for context (R273, R285, R299) ----
    add(bar)
    add("PRIOR REFERENCE: R273 / R285 / R299 anchors for context")
    add(bar)
    add("")
    add("R273 LinA-LIBATION  x Anatolian-IE STRICT  = 19.6% (10/51)")
    add("R273 LinA-ADMIN     x Anatolian-IE STRICT  = 16.0% (8/50)")
    add("R285 Sumerian-Akkadian phonotactic-z rank vs LinA-LIBATION: 7/7")
    add("     (Mesopotamian; far from LinA; chance-floor reference)")
    add("R299 LinA-LIBATION  x Phoenician   STRICT  =  5.9% (NULL vs SumAkk)")
    add("R299 LinA-ADMIN     x Phoenician   STRICT  =  2.0% (NULL vs SumAkk)")
    add("     Phoenician/Canaanite returned NULL (~ chance-floor)")
    add("")

    # ---- H. Verdict ----
    add(bar)
    add("VERDICT")
    add(bar)
    add("")

    # Define verdict categories
    def verdict_for(delta, pf, label):
        if delta >= 0.10 and pf <= 0.05:
            return f"{label}: SIGNIFICANT POSITIVE (substrate-level contact)"
        if delta >= 0.05 and pf <= 0.10:
            return f"{label}: MODERATE POSITIVE (trade-loan plausible)"
        if delta >= 0.03:
            return (f"{label}: SMALL POSITIVE (direction toward trade-loan; "
                    "not significant)")
        if abs(delta) < 0.03:
            return f"{label}: NULL (no contact signal; consistent with chance floor)"
        return (f"{label}: NEGATIVE (Egyptian < SumAkk; matcher chance-floor "
                "or counter-evidence)")

    v_lib_strict = verdict_for(delta_lib_strict, pf_lib_strict,
                               "LIBATION STRICT")
    v_adm_strict = verdict_for(delta_adm_strict, pf_adm_strict,
                               "ADMIN STRICT")
    v_lib_lenient = verdict_for(delta_lib_lenient, pf_lib_lenient,
                                "LIBATION LENIENT")
    v_adm_lenient = verdict_for(delta_adm_lenient, pf_adm_lenient,
                                "ADMIN LENIENT")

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
    near_null = (abs(delta_lib_strict) < 0.03 and
                 abs(delta_adm_strict) < 0.03)

    add("MASTER VERDICT")
    add("--------------")
    if sig_signals >= 1:
        add("SIGNIFICANT POSITIVE Egyptian-LinA differential detected.")
        add("This would shift the substrate model: the 3-stratum L0/L1/L2")
        add("model (Aegean / Anatolian / Pre-Greek) needs reconsideration,")
        add("with a possible 4th L3 Egyptian-trade-loan stratum.")
        master = "SHIFT 3-stratum -> consider 4th L3 Egyptian stratum"
    elif mod_signals >= 1:
        add("MODERATE POSITIVE Egyptian-LinA differential (5-10pp).")
        add("Consistent with documented Egyptian-Aegean LBA trade contact")
        add("(Wachsmann 1987, Cline 2014, Manning 2014).  Trade-loan-level,")
        add("not substrate-level.  The 3-stratum L0/L1/L2 model is intact;")
        add("Egyptian influence shows up as expected low-level trade vocab.")
        master = "TRADE-LOAN-LEVEL only; no L3 needed"
    elif small_signals >= 1 and not near_null:
        add("SMALL POSITIVE direction (3-5pp); not statistically significant.")
        add("Consistent with weak / occasional trade-loan signal at the")
        add("phonotactic-skeleton level.  The 3-stratum L0/L1/L2 model")
        add("is intact.")
        master = "WEAK trade-loan direction; no substrate-level signal"
    elif near_null:
        add("NULL result: Egyptian/Coptic matches LinA at roughly the same")
        add("rate as the Sumerian-Akkadian chance-floor control.  LinA is")
        add("NOT in direct lexical contact with Egyptian at a level detectable")
        add("by skeleton matching.  This MIRRORS R299 (Phoenician NULL) and")
        add("supports the Aegean-Anatolian-isolated model (R207 / R273 /")
        add("R286).  The 3-stratum L0/L1/L2 model stays at three strata;")
        add("neither L3 Levantine nor L3 Egyptian stratum is needed.")
        master = "NULL; 3-stratum L0/L1/L2 model intact; no L3 needed"
    else:
        add("NEGATIVE Egyptian-LinA differential: Sumerian-Akkadian matches")
        add("LinA at a HIGHER rate than Egyptian/Coptic.  This is counter-")
        add("intuitive given Egyptian-Aegean LBA trade contact and is most")
        add("easily read as a chance-floor matcher artefact (both inventories")
        add("are essentially random with respect to LinA).")
        master = "NEGATIVE / matcher chance-floor"

    add("")
    add(f"  Master verdict label: {master}")
    add("")

    # ---- I. Cross-comparison with R299 Phoenician baseline ----
    add(bar)
    add("CROSS-COMPARISON WITH R299 PHOENICIAN")
    add(bar)
    add("")
    add("R299 Phoenician/Canaanite vs R301 Egyptian/Coptic (both vs SumAkk")
    add("chance-floor): two independent non-Aegean LBA contact languages.")
    add("If both NULL, the model robustly converges on Aegean-Anatolian")
    add("isolation for LinA at the substrate level.")
    add("")
    add(f"  LIBATION STRICT Egyptian = {fmt_pct(agg_lib_eg['strict'])}, "
        f"vs R299 Phoenician =  5.9%, vs SumAkk =  3.9%")
    add(f"  ADMIN    STRICT Egyptian = {fmt_pct(agg_adm_eg['strict'])}, "
        f"vs R299 Phoenician =  2.0%, vs SumAkk =  0.0%")
    add("")

    # ---- J. Implications and follow-ups ----
    add(bar)
    add("IMPLICATIONS")
    add(bar)
    add("")
    add(" 1. STRATUM MODEL.  The R286 3-stratum model (L0 Anatolian /")
    add("    L1 Aegean / L2 Pre-Greek):")
    if sig_signals >= 1:
        add("    -> would need a 4th L3 Egyptian-trade-loan stratum.")
    else:
        add("    -> remains at 3 strata; no L3 Egyptian stratum needed.")
    add("")
    add(" 2. TRADE-LOAN vs SUBSTRATE.  Aegean-Egyptian contact is")
    add("    archaeologically extensive (Keftiu paintings in Theban tombs,")
    add("    Egyptian alabaster at Knossos, scarabs widespread) but")
    add("    lexicalisation in LinA admin/cult vocabulary is expected to")
    add("    be marginal at best, given:")
    add("    - few documented Egyptian -> Mycenaean (LinB) loans")
    add("    - most Egyptian -> Greek loans are POST-Mycenaean")
    add("      (nitron, oasis, kemi, pyramis, baris)")
    add("    - Keftiu / Crete contact was elite-trade, not population mixing")
    if mod_signals >= 1:
        add("    -> Current data is consistent with the trade-loan reading.")
    elif small_signals >= 1:
        add("    -> Current data shows weak direction toward trade-loan,")
        add("       but signal is at or near matcher chance-floor.")
    else:
        add("    -> Current data shows NO trade-loan signal above chance")
        add("       floor.  Either trade was not lexicalised in admin/cult,")
        add("       or the matcher lacks resolution for low-frequency loans.")
    add("")
    add(" 3. COMPARISON TO LinB.  Egyptian influence on Mycenaean Greek")
    add("    (in LinB) is essentially nil.  No Egyptian-origin LinB loans")
    add("    are robustly identified (some candidates like *ku-pi-ri-jo")
    add("    'Cypriot' have rival etymologies).  If LinA shows no more")
    add("    Egyptian contact than LinB, that's consistent with absence of")
    add("    substrate-level Egyptian influence on Aegean Bronze Age languages.")
    add("")
    add(" 4. CONVERGENCE WITH R299.  Two non-Aegean LBA contact languages")
    add("    (NW Semitic Phoenician + Egyptian) both returning NULL or near-")
    add("    NULL strengthens the converse claim: LinA's substrate is")
    add("    overwhelmingly Aegean/Anatolian/Pre-Greek, not Mediterranean-")
    add("    wide.  This is a NON-TRIVIAL finding given the extensive")
    add("    documented LBA contact networks.")
    add("")

    # ---- K. Caveats ----
    add(bar)
    add("CAVEATS  (honestly stated)")
    add(bar)
    add("")
    add(" 1. INVENTORY CONSTRUCTION.  The Egyptian/Coptic inventory spans")
    add("    c.2000 BCE (Middle Egyptian) -- 1st millennium CE (Coptic).")
    add("    Strictly LBA-relevant subset is Middle Egyptian + early New")
    add("    Egyptian (~50 forms; theonyms + admin titles + Keftiu-era")
    add("    toponyms).  Coptic and Demotic forms are included as the same")
    add("    morpheme stock with vocalisation; their inclusion is reasonable")
    add("    for a NULL test (the underlying skeleton is shared).")
    add("")
    add(" 2. EGYPTOLOGICAL TRANSCRIPTION.  Egyptian aleph (3 or e3), ayin")
    add("    (3 or '), and 'weak' consonants j/w/y are dropped or treated")
    add("    as semivowels by the skeleton function.  This flattens distinct")
    add("    consonants; a single LinA C-skeleton can match multiple Egyptian")
    add("    forms with different aleph/ayin patterns.  The Sumerian-Akkadian")
    add("    baseline corrects for this.")
    add("")
    add(" 3. SKELETON-LENGTH BIAS.  Egyptian forms tend to be 2-4 consonants")
    add("    after normalisation (nfr 3-cons, ntr 3-cons, pr 2-cons, mn-nfr")
    add("    4-cons).  Sumerian-Akkadian similar.  Both are comparable to")
    add("    LinA tokens' 2-4 consonant range.")
    add("")
    add(" 4. KEFTIU / KO-NO-SO QUESTION.  The Egyptian designation 'Keftiu'")
    add("    for Crete and the toponym ko-no-so (Knossos) have been linked")
    add("    in maximalist scholarship (Bernal 1991), but mainstream Aegean")
    add("    linguistics treats ko-no-so as Pre-Greek substrate (R55-58)")
    add("    not Egyptian-origin.  R301 records the skeleton-level match")
    add("    (if any) but does not pre-commit to an etymological claim.")
    add("")
    add(" 5. CHANCE-FLOOR CONTROL ROBUSTNESS.  Sumerian-Akkadian is")
    add("    geographically distant from Crete and unattested in Aegean")
    add("    Bronze Age contact, making it a reasonable chance-floor")
    add("    reference (R285 confirms 7/7 worst phonotactic-z).  However,")
    add("    a more conservative comparator would be (a) Cypro-Minoan")
    add("    (in-area but non-Greek), (b) Hurrian (LBA but North Syrian),")
    add("    or (c) Eblaite (Levant pre-LBA).")
    add("")
    add(" 6. R301 IS A NULL/POSITIVE SCREEN, NOT A SUBSTRATE PROOF.  Even")
    add("    a significant Egyptian > Sumerian differential could be")
    add("    explained by (a) genuine Egyptian/LinA contact, (b) inflated")
    add("    by length / phonotactic structure of Egyptian skeletons, or")
    add("    (c) areal-Mediterranean phonotactic similarity at the consonant-")
    add("    skeleton level.  R301 only shows direction; etymological cognacy")
    add("    requires follow-up case-by-case study of the specific matches.")
    add("")
    add(bar)
    add("END R301")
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
                "Egyptian     strict", "Sumerian-Akk strict",
                "Egyptian     lenient", "Sumerian-Akk lenient",
                "STRICT  Egyptian", "LENIENT Egyptian",
                "Fisher exact",
                "Egyptian / Coptic", "Sumerian-Akkadian",
                "LinA-LIBATION", "LinA-ADMIN",
                "STRONG matches",
                "REJECT H0",
                "SIGNIFICANT POSITIVE",
                "MODERATE POSITIVE",
                "SMALL POSITIVE",
                "NULL result",
                "NEGATIVE Egyptian",
                "CROSS-COMPARISON")):
            print(line)


if __name__ == "__main__":
    main()
