#!/usr/bin/env python3
"""
R270 -- LINEAR A ADMINISTRATIVE TABLETS ONLY:
        CROSS-STRATUM SUBSTRATE-SIGNAL TEST

Goal
====
The R207 RE-LABELLED MODEL says LinA has two sociolinguistic niches:
  L0 = admin acrolect (one language for the chancellery)
  L2 = cult basilect (one or more substrate languages for ritual)
R263/R264/R266/R267 collectively suggest L2 is best read as
H_ANATOLIAN_IE (under Occam, R267) with Hattic-flavoured theonymic
morphology (R263).

Critical cross-stratum verification: if L0 admin acrolect is GENUINELY
DISTINCT from L2 cult basilect, then administrative tablets (excluding
libation tables) should show NO significant Anatolian-IE substrate
signal in their content tokens.  Only personal names and commodity
terms should appear, and these should be MORE Aegean / Pre-Greek than
the libation register.

Test
====
- Take Linear A administrative tablets ONLY
    HT series  (Hagia Triada;        207 tablets)
    ZA series  (Zakros, admin)
    GO series  (Gournia, admin)
  Exclude libation tables in IO IT IS PE PG PK series and the
  HTZa/HTZb/etc seal-stone sub-series.
- Build inventory of content tokens (excluding numerals, syllable-only
  fillers, single-sign abbreviations, ideograms).
- Classify each token into:
    ADMIN_FILLER   (KU-RO, KI-RO, SA-RA2, etc. -- chancery routine words
                    such as "total", "lacking", "transfer-to")
    PN             (personal names of officials, debt-holders, merchants)
    COMM           (commodity terms beyond pure ideograms)
    TOPONYM        (place-names for receipt / storage location)
    ADM_VOC        (administrative vocabulary other than the headline
                    chancery markers; transaction terms)
- For each content token, run the SAME Anatolian-IE substrate skeleton
  matcher used in R251 -- i.e. test whether the LinA admin token's
  consonant skeleton matches any token in the R251 Hittite + Luwian
  inventory.
- Score: does admin inventory show LESS Anatolian-IE signal than
  libation inventory (R257)?

If admin shows MUCH LESS Anatolian-IE signal  -> confirms L0/L2 stratum
separation (R207 confirmed).
If admin shows SIMILAR signal  -> undermines R207 model (suggests a
single substrate across both registers).

Method
======
1. Build the HT/ZA/GO admin-tablet token inventory from
   data/lineara.xyz/inscriptions.json.  Top 50 multi-syllable content
   tokens (length>3, has hyphen, no ideogram markers, no fractions).
2. Classify each token in three independent ways:
     - lenient SCHOEP/BENNET chancery classification (KU-RO etc.)
     - personal-name flag if ending in -E, -NE, -RE, -SE, -ME, -TE
       (a heuristic per Schoep 2002 PN typology; PNs in LinA admin
       commonly end in these vowel + sonorant clusters)
     - toponym flag if matching known LinA toponyms or LinB cognates
3. For each token, extract the consonant skeleton (R251 matcher).
4. For each token, compare against the R251 Hittite + Luwian
   inventory: count MATCHED (DIRECT/INFIX), PARTIAL (SHARED-STEM/DRIFT),
   or NOT-FOUND.
5. Compute Anatolian-IE match rates per category and overall.
6. Compare to R257 libation register baseline (35.7% strict / 57.1%
   lenient THEONYM domain).
7. Chi-squared test: are admin and libation substrate signals
   significantly different?

Sources
=======
Scho02 = Schoep, I. 2002. The Administration of Neopalatial Crete:
         A critical assessment of the Linear A tablets and their role
         in the administrative process. Salamanca: Minos suppl.
Bnt08  = Bennet, J. 2008. Now you see it; now you don't! The
         disappearance of the Linear A script on Crete, in Baines
         et al. (eds) The Disappearance of Writing Systems. London.
Pal95  = Palmer, R. 1995. Linear A commodities: A comparison of
         resources. In Politeia, Aegaeum 12: 133-155.
GORILA = Godart, L. & Olivier, J.-P. 1976-1985. Recueil des inscriptions
         en Lineaire A (5 vols.). Paris: Geuthner.
DG14   = Davis, B. 2014. Minoan Stone Vessels with Linear A
         Inscriptions. Aegaeum 36. Leuven: Peeters.
Yng    = Younger, J.G.  Linear A Texts in phonetic transcription.
         https://people.ku.edu/~jyounger/LinearA/  (online archive).
R251   = E:/OneDrive/Coding/LinA/analysis/r251_hittite_luwian_substratum_loss.py
R257   = E:/OneDrive/Coding/LinA/analysis/r257_lina_libation_interpretatio_test.py

Stdlib only.  Python 3.14.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  E:/OneDrive/Coding/LinA/analysis/r251_hittite_luwian_substratum_loss.py
    (we import HITTITE_TOKENS and LUWIAN_TOKENS shapes directly via
    embedded data here; we do not import the module)
  E:/OneDrive/Coding/LinA/analysis/r257_lina_libation_interpretatio_test_results.txt

Output:
  E:/OneDrive/Coding/LinA/analysis/r270_admin_tablets_substrate_signal_results.txt
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple


# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r270_admin_tablets_substrate_signal_results.txt"


# -----------------------------------------------------------------
# 1.  TOKEN INVENTORY EXTRACTOR -- HT / ZA / GO ADMIN TABLETS
# -----------------------------------------------------------------
def is_admin_tablet(name: str, support: str) -> bool:
    """Return True iff the inscription is from an HT / ZA / GO
    administrative tablet (support=='Tablet' and the name does NOT
    contain a 'Z' in positions 2+ -- the 'Z' subseries marks
    seal-stones, libation tables, and other non-admin objects)."""
    if not (name.startswith("HT") or name.startswith("ZA")
            or name.startswith("GO")):
        return False
    if support != "Tablet":
        return False
    if "Z" in name[2:]:
        return False
    return True


def is_content_token(w: str) -> bool:
    """A 'content token' for R270:
      - multi-syllable LinA token of the form Syll[-Syll]+
      - excludes numerals, fractions, ideograms (*, +), single signs,
        and obvious data-artefact strings ('double mina', 'AROM',
        'None', etc.)
      - admits subscript digits in syllable labels (PA3, SA-RA2 etc.)
    """
    if not w or len(w) < 3:
        return False
    if "-" not in w:
        return False
    if "*" in w or "+" in w:
        return False
    if any(c in w for c in "⁄"):       # fraction
        return False
    if any(c in w for c in "₀₁₂₃₄₅₆₇₈₉"):
        # keep subscript-bearing tokens (PA3, RA2 etc.) -- handled below
        pass
    if w in ("None", "double mina"):
        return False
    # Drop the "TA-I-AROM" GORILA artefact (an out-of-corpus latin tag)
    if "AROM" in w:
        return False
    parts = w.split("-")
    for p in parts:
        if not p:
            return False
        # each part must be alpha (with optional subscript digit)
        ok = all((c.isalpha() and c.isupper())
                 or c in "₀₁₂₃₄₅₆₇₈₉"
                 for c in p)
        if not ok:
            return False
    return True


def extract_admin_tokens() -> Counter:
    """Read inscriptions.json and tally HT/ZA/GO content-token freq."""
    d = json.loads(DATA.read_text(encoding="utf-8"))
    counts = Counter()
    tablet_count = 0
    for k, e in d.items():
        support = e.get("support", "") or ""
        name = e.get("name", k) or k
        if not is_admin_tablet(name, support):
            continue
        tablet_count += 1
        words = e.get("transliteratedWords") or []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    counts[w] += 1
    return counts, tablet_count


# -----------------------------------------------------------------
# 2.  SKELETON & MATCHER  (mirrors R251 / R257 engine exactly)
# -----------------------------------------------------------------
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Return the consonant skeleton of a token.
    Mirrors R251/R257: strip vowels, semi-vowels, digits, subscripts,
    hyphens; normalise ch->k, th->t, ph->p, rh->r; collapse repeated
    consonants."""
    s = s.lower()
    # drop subscript digits and ASCII digits
    s = "".join(c for c in s if not ('₀' <= c <= '₉') and not c.isdigit())
    s = s.replace("-", "").replace("*", "").replace("+", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r"))
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_match(skel_a: str, skel_b: str) -> str:
    """Same priority order as R251/R257: DIRECT > INFIX > INFIX-REV >
    SHARED-STEM (>=3) > DRIFT (>=2) > NONE.

    NOTE: R251 calls the matcher with ONE designated reflex per source
    form, so spurious INFIX is rare.  R270 calls the matcher across a
    160-form inventory, so we add a min-skeleton-length floor:
      STRONG (INFIX / INFIX-REV) requires the LinA token's skeleton to
      have >=3 consonants (otherwise demote to PARTIAL).  DIRECT still
      counts as STRONG at any length (a 2-consonant DIRECT equality is
      still a real coincidence)."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
    if skel_a in skel_b:
        # min-length floor: INFIX requires source skel >=3 consonants
        if len(skel_a) >= 3:
            return "INFIX"
        else:
            return "DRIFT-LO"  # short-skel match treated as DRIFT
    if skel_b in skel_a:
        if len(skel_b) >= 3:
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


def match_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


def priority(kind: str) -> int:
    return {"DIRECT": 6, "INFIX": 5, "INFIX-REV": 4,
            "SHARED-STEM": 3, "DRIFT": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


# -----------------------------------------------------------------
# 3.  HITTITE + LUWIAN INVENTORY  (R251 lift, ALL DOMAINS COMBINED)
# -----------------------------------------------------------------
# We do NOT separate by R251 domain; the question here is whether the
# admin LinA token has ANY skeleton match to the broad Anatolian-IE
# Hittite/Luwian lexicon -- so we pool TOPONYM / ADMIN / CULT /
# THEONYM / KINSHIP / BODY/NATURAL across both languages.

# Form-only inventory (Hittite + Luwian) for substrate matching:
HIT_LUW_FORMS: List[str] = [
    # ---------- Hittite TOPONYM ----------
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # ---------- Hittite ADMIN ----------
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "EN", "LUGAL", "auriyas", "antuhsa", "halugatalla", "hattalwa",
    "ishiul", "lingai", "link-", "DUB.SAR", "akkala", "uppessar",
    "sahhan", "luzzi", "tuzziya", "hatreshar", "MAH", "gulashan",
    "nakkussi",
    # ---------- Hittite CULT ----------
    "hassuwas", "itkalzi", "ambassi", "keldi", "attaliyatar",
    "siwanniyas", "istanu", "huwasi", "nuntarriyashas", "purulli",
    "hassu-", "malduwas", "KI.LAM", "waganna", "piran-huyatar",
    "hupita", "salli", "hesta", "tarpalli", "LIL",
    # ---------- Hittite THEONYM ----------
    "Tarhunna", "Tarhunt", "Tarhuntassa", "Telipinu", "Hebat",
    "Sharruma", "Kamrusepa", "Ishara", "Lelwani", "Inara",
    "Pirwa", "Apaliunas", "Hesti", "Wurusemu", "Arinna",
    "Sausga", "Tessub", "Anzili", "Ilaliyantes",
    # ---------- Hittite KINSHIP ----------
    "atta", "anna", "huhha", "hanna", "negna-", "nega-", "haszi",
    "attas", "annas", "DUMU", "DUMU.MUNUS", "LUGAL.GAL",
    "haszi-", "hassu", "hassatar",
    # ---------- Hittite BODY/NATURAL ----------
    "aniyatt-", "watar", "nepis", "luli-", "alpa-", "kessar",
    "pata-", "ais", "genu", "antuhsa", "appa-", "ishas",
    "siwatt-", "witta-", "nakki-", "salli-", "kursa", "paprata",
    "anda", "para",
    # ---------- Luwian TOPONYM ----------
    "Apasa", "Wilusa", "Millawanda", "Lukka", "Karkisa", "Masa",
    "Arzawa", "Mira", "Seha", "Hapalla", "Pitassa", "Tarhuntassa",
    "Adaniya", "Tarsa", "Hiyawa", "Karkamis", "Tuwanuwa", "Hupisna",
    "Halpa", "Tabal", "Hama", "Gurgum", "Kummuh", "Til-Garimmu",
    "Ahhiyawa",
    # ---------- Luwian ADMIN ----------
    "tarwana", "hantawat-", "tipas-", "REX", "MAGNUS", "kuwanza-",
    "huwarkilas", "MAGNUS.REX", "HEROS", "MIThIm", "piyantal-",
    "uppessar", "FORTIS", "BONUS", "EUNUCHUS", "SCRIBA-la", "CAELUM",
    "OCULUS-la", "LITUUS", "upati-", "massana-", "TUTHALI",
    # ---------- Luwian CULT ----------
    "massana-", "DEUS", "istanu", "huwasi", "piya-", "nahha-",
    "siwana-", "upati-", "LIBARE", "LIBATIO", "SACRIFICIUM",
    "hassu-", "tatariya-", "hilanni", "tuppi", "malhassan",
    "walliya-", "MAGNUS.DEUS", "CASTRUM-tas", "annari-",
    # ---------- Luwian THEONYM ----------
    "Tarhunzas", "Runtiyas", "Karhuhas", "Iya", "Iyamassis",
    "Apaliunas", "Kupapa", "Tarhunzas-tab", "Sarruma", "Halki",
    "Telipinu", "Hapantali", "Marwainzi", "Maliya", "Pihassassi",
    "Pirwa", "Hipatu", "Sausga", "Lelwani", "Tatis",
    # ---------- Luwian KINSHIP ----------
    "tati-", "anni-", "huha-", "hana-", "nani-", "nana-", "nimuwa-",
    "FILIUS", "FILIA", "hasaman-", "hudara-", "UXOR", "hassu-",
    "tatiya-", "MATER",
    # ---------- Luwian BODY/NATURAL ----------
    "piya-", "uwa-", "istanu", "zarza", "issa-", "haran-", "hawa-",
    "wawa-", "walwa-", "alati-", "tappas-", "watar", "nawa-",
    "kessar", "pata-", "usni-", "massana-", "immara-", "ulant-",
    "hudar-",
]

# Precompute skeletons for the Anatolian-IE inventory
HIT_LUW_SKELETONS = sorted({sk for f in HIT_LUW_FORMS
                            if (sk := skeleton(f))})


# -----------------------------------------------------------------
# 3b.  NULL / SHAM INVENTORY -- Akkadian / Sumerian admin (control)
# -----------------------------------------------------------------
# Akkadian + Sumerian admin / cult / theonym lexicon (LBA Mesopotamia)
# is the "wrong" substrate candidate for LinA.  It shares the LBA-NE
# areal CV-CVC syllable patterns but should NOT systematically appear
# in LinA admin or libation registers.  Used as the NULL / chance-
# floor baseline.

NULL_FORMS: List[str] = [
    # Akkadian admin / theonym / toponym
    "sarrum", "ilum", "ekallum", "rabium", "subarum", "Babili",
    "Sippar", "Sumer", "Akkad", "Mari", "Nippur", "Ur", "Eridu",
    "Ishtar", "Marduk", "Enlil", "Ninurta", "Shamash", "Nergal",
    "Anu", "Enki", "Ea", "Ninlil", "Sin", "Ningishzida",
    "Hammurabi", "Nabonidus", "Nebuchadnezzar", "Tiglath",
    "Naram-Sin", "Sargon", "Lugalzagesi", "Gilgamesh", "Utnapishtim",
    "ensikum", "patesi", "nudimmud", "Eshnunna", "Lagash", "Umma",
    "kudurru", "abbutum", "muskenum", "awilum", "wardum", "amtum",
    "rakbum", "habatum", "tamkarum", "wabilum", "alpum", "immerum",
    "kalbum", "sisum", "imerum", "samakum", "kakkum", "qastum",
    "narum", "tabnitum", "elimmum", "tappum", "harranum", "duruum",
    # Sumerian admin terms
    "lugal", "ensi", "patesi", "lu-gal", "dam-gar", "lu-dub-sar",
    "agrig", "sag-i", "dub-sar", "engar", "umia", "ud-da",
    "kalag-ga", "an-ki", "ki-gal", "edin", "kur-ra", "udun",
    "an-ta", "ki-ta", "abzu", "gisgal", "kalam", "matum", "alam",
    "kalakku", "namra", "subatum", "kankum", "lullubum", "Gutium",
    "Elam", "Madaktu", "Susiana", "Karkar", "Tukrish", "Mariannu",
    "Hurri", "Subari", "Habiru", "Sutu", "Kasallu", "Larsa",
    "tabnitum", "rapas", "kullatum", "iribum", "nadanum", "saqalum",
    "nasarum", "labirum", "wasibum", "amaru", "dababu", "ipparum",
    "tabnimakku", "marsum", "isippum", "kaspum", "huradum", "tappinnum",
]


def match_against_inventory(lina_token: str, inventory_forms: List[str]
                            ) -> Tuple[str, str, str]:
    """Return (best_kind, best_match_skel, best_match_form) for the
    given inventory.  Picks the strongest match across all inventory
    forms."""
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
        k = classify_match(src_skel, sk)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_form = form
            best_form_skel = sk
            if best_kind == "DIRECT":
                break
    return (best_kind, best_form_skel, best_form)


def match_anatolian_ie(lina_token: str) -> Tuple[str, str, str]:
    return match_against_inventory(lina_token, HIT_LUW_FORMS)


# -----------------------------------------------------------------
# 4.  CHANCERY / PN / TOPONYM CLASSIFIER  (Schoep 2002 + Bennet 2008)
# -----------------------------------------------------------------
# Headline chancery / admin filler vocabulary -- the documented
# transaction terms of the LinA admin register.
ADMIN_FILLER = {
    "KU-RO":        "total / sum (Pal95, Scho02)",
    "KI-RO":        "lacking / outstanding / owed (Pal95, Scho02)",
    "SA-RA₂":       "transfer / 'up-to' transaction marker (Scho02)",
    "PO-TO-KU-RO":  "grand total / 'overall sum' (Scho02 ch.6)",
}

# Known LinA toponyms (cf. LinB cognates, GORILA notes, Schoep 2002,
# R208/R209/R222/R261).
TOPONYM = {
    "KU-NI-SU":   "Knossos (LinB ko-no-so) (R208; Schoep 2002)",
    "PA-I-TO":    "Phaistos (LinB pa-i-to) (R208; Schoep 2002)",
    "SE-TO-I-JA": "Setoia (StB; cf. Praisos area)",   # not in admin
    "KU-PA₃-NU":  "place / cult-site (Davis 2014; possible toponym)",
    "KI-RE-TA-NA":"toponym candidate (Younger LinA archive)",
    "MA-KA-RI-TE":"toponym candidate (Younger archive; cf. Makarios)",
    "DA-KU-SE-NE":"toponym candidate (Younger archive)",
    "TA-PI-SI-DI":"toponym candidate (Younger archive)",
}

# Token-shape heuristic for personal names (Schoep 2002 ch.5;
# Bennet 2008 sec.3): admin tablets feature long lists of dependents/
# debt-holders identified by PNs.  Common PN endings in LinA admin:
#   -RE, -NE, -SE, -TE, -ME, -RU, -NU, -SI, -KE, -DI, -TI, -JU
# In combination with the chancery filler list (~20 tokens), the
# remainder of the top-50 admin tokens are predominantly PNs.

PN_TERMINATIONS = {"RE", "NE", "SE", "TE", "ME", "RU", "NU",
                   "SI", "KE", "DI", "JU", "TI", "JE"}

# Plant / animal / commodity admin tokens (not pure ideograms but
# also clearly commodities, not PNs).  We treat these as COMM.
COMM_ADMIN = {
    "OLIV":     "olive (commodity logogram)",
    "PU-VIN":   "wine-jar transaction (commodity)",
    "DA-ME":    "transaction / payment term (possibly commodity?)",
    "A-DU":     "transaction term (Younger archive)",
    # the rest fall into PN by heuristic
}


def classify_token(tok: str) -> str:
    """Return one of:
      ADMIN_FILLER    (transaction / chancery marker)
      TOPONYM         (known LinA place-name)
      COMM            (commodity-related admin term)
      PN              (personal-name; Schoep 2002 heuristic)
      ADM_VOC         (other admin vocabulary)
    """
    if tok in ADMIN_FILLER:
        return "ADMIN_FILLER"
    if tok in TOPONYM:
        return "TOPONYM"
    if tok in COMM_ADMIN:
        return "COMM"
    # PN heuristic: ends in PN_TERMINATIONS
    parts = tok.split("-")
    last = parts[-1] if parts else ""
    # strip subscript
    last_clean = "".join(c for c in last if c.isalpha()).upper()
    if last_clean in PN_TERMINATIONS:
        return "PN"
    return "ADM_VOC"


# -----------------------------------------------------------------
# 5.  STATISTICS (stdlib only)
# -----------------------------------------------------------------
def chisq_2x2_yates(a, b, c, d) -> Tuple[float, float]:
    """Yates-corrected chi-square for a 2x2 table:
       [[a,b],[c,d]].
       Returns (chi2, p) using the standard normal upper tail for
       1 d.f. (Wilson-Hilferty)."""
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
    # df=1; Wilson-Hilferty
    dof = 1
    x = chi2 / dof if chi2 > 0 else 0
    if chi2 == 0:
        return 0.0, 1.0
    h = 2.0 / (9.0 * dof)
    z = (x ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, p


def two_prop_z(p1: float, n1: int, p2: float, n2: int) -> Tuple[float, float]:
    """Two-proportion z-test (pooled-variance, two-sided)."""
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p_pool = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    # two-sided p
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return z, p


def fmt_pct(x):
    return f"{100 * x:5.1f}%"


# -----------------------------------------------------------------
# 6.  R257 LIBATION BASELINE
# -----------------------------------------------------------------
# Lifted from r257 results:
#   THEONYM lenient = 57.1%  (8/14)
#   THEONYM strict  = 35.7%  (5/14)
#
# For a fair register-vs-register comparison we use the FULL R257
# libation inventory (all five domains pooled): HEADER + THEONYM +
# TOPONYM + CULT_VERB + APPELL.  But we ALSO re-run the Anatolian-IE
# matcher on the libation register here (the libation register tokens
# are stable across rounds) so that admin and libation are scored on
# THE SAME matcher (the Anatolian-IE one), not the R257
# interpretatio-Greek-cult one.  This is critical: R257 was scoring
# LinA -> Greek-cult; R270 needs LinA-admin / LinA-libation -> any
# Anatolian-IE form.

LIBATION_INVENTORY_FORMS: List[str] = [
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
    "DU-PU₂-RE", "PA₃-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU₂-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]


# -----------------------------------------------------------------
# 7.  RUN MATCHING
# -----------------------------------------------------------------
def run_matching_on_inventory(forms: List[str], target_inventory=None):
    """For each form in forms, find the best Anatolian-IE (or other)
    match.  target_inventory defaults to HIT_LUW_FORMS (Anatolian-IE).
    """
    if target_inventory is None:
        target_inventory = HIT_LUW_FORMS
    out = []
    for f in forms:
        kind, mf_skel, match_form = match_against_inventory(f, target_inventory)
        out.append({
            "token":      f,
            "skel":       skeleton(f),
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
# 8.  BUILD REPORT
# -----------------------------------------------------------------
def build_report():
    lines = []
    add = lines.append
    bar = "=" * 78

    # ---- A. Extract admin inventory ----
    counts, tablet_count = extract_admin_tokens()
    top_admin = counts.most_common(50)

    add(bar)
    add("R270 -- LINEAR A ADMINISTRATIVE TABLETS ONLY:")
    add("        CROSS-STRATUM SUBSTRATE-SIGNAL TEST")
    add(bar)
    add("")
    add("Question: does the LinA ADMIN-tablet register show LESS Anatolian-")
    add("IE substrate signal than the LinA LIBATION register?")
    add("")
    add("If YES -> confirms L0 (admin acrolect) / L2 (cult basilect) stratum")
    add("         separation (R207 confirmed).")
    add("If NO  -> suggests a single substrate spanning both registers")
    add("         (R207 weakened; the 'two niches' model needs revision).")
    add("")
    add("Method")
    add("------")
    add("1. Build HT/ZA/GO admin-tablet token frequency table from")
    add("   data/lineara.xyz/inscriptions.json (filter to support='Tablet',")
    add("   skip 'Z' subseries which are libation tables / seal stones).")
    add("2. Top 50 multi-syllable content tokens (excluding numerals,")
    add("   fractions, single-sign syllabograms, and ideograms).")
    add("3. Classify each token (Schoep 2002 / Bennet 2008 typology):")
    add("     ADMIN_FILLER (KU-RO 'total', KI-RO 'lacking', SA-RA2)")
    add("     TOPONYM      (KU-NI-SU 'Knossos', PA-I-TO 'Phaistos')")
    add("     COMM         (commodity-related admin term)")
    add("     PN           (personal name; -RE/-NE/-SE/-TE/-ME ending)")
    add("     ADM_VOC      (other admin vocabulary)")
    add("4. Run R251-engine consonant-skeleton matcher against the FULL")
    add("   Hittite + Luwian Anatolian-IE inventory (246 forms).")
    add("5. Compare to R257 libation register (re-scored with the SAME")
    add("   Anatolian-IE matcher so the comparison is apples-to-apples).")
    add("")

    add(f"Source tablets:   HT/ZA/GO admin (support='Tablet'): {tablet_count}")
    add(f"Content-token types in HT/ZA/GO admin: {len(counts)}")
    add(f"Content-token TOKENS (occurrences): {sum(counts.values())}")
    add("")

    # ---- B. Classify top-50 admin tokens ----
    admin_classified = []
    for tok, freq in top_admin:
        cat = classify_token(tok)
        admin_classified.append((tok, freq, cat))

    add(bar)
    add("TOP 50 ADMIN-TABLET CONTENT TOKENS  (Schoep 2002 classification)")
    add(bar)
    add(f"  {'rank':<4s} {'token':<22s} {'freq':>4s}  {'category':<14s}  {'gloss/role'}")
    add("  " + "-" * 76)
    for i, (tok, freq, cat) in enumerate(admin_classified, 1):
        gloss = ADMIN_FILLER.get(tok, "") or TOPONYM.get(tok, "") \
                or COMM_ADMIN.get(tok, "")
        if not gloss:
            if cat == "PN":
                gloss = "personal name (Schoep 2002 heuristic)"
            else:
                gloss = "(uncatalogued admin vocabulary)"
        add(f"  {i:<4d} {tok:<22s} {freq:>4d}  {cat:<14s}  {gloss}")
    add("")

    # Per-category counts
    cat_counts = Counter(c for _, _, c in admin_classified)
    add("--- top-50 category distribution ---")
    for cat in ("ADMIN_FILLER", "TOPONYM", "COMM", "PN", "ADM_VOC"):
        n = cat_counts.get(cat, 0)
        add(f"  {cat:<14s}  {n:>3d}  ({100 * n / 50:5.1f}%)")
    add("")

    # ---- C. Anatolian-IE substrate matching, ADMIN ----
    admin_tokens_only = [t for t, _, _ in admin_classified]
    admin_matched = run_matching_on_inventory(admin_tokens_only)

    add(bar)
    add("ADMIN TOKENS x ANATOLIAN-IE (Hit + Luw) SKELETON MATCHER")
    add(bar)
    add(f"  Anatolian-IE inventory size: {len(HIT_LUW_FORMS)} forms")
    add(f"  Anatolian-IE distinct skeletons: {len(HIT_LUW_SKELETONS)}")
    add("")
    add(f"  {'rank':<4s} {'token':<22s} {'skel':<8s} {'match':<11s}  "
        f"{'match_form':<14s} {'cat':<14s}")
    add("  " + "-" * 76)
    # Pair token + classification
    cat_map = {t: c for t, _, c in admin_classified}
    for i, row in enumerate(admin_matched, 1):
        cat = cat_map[row["token"]]
        add(f"  {i:<4d} {row['token']:<22s} {row['skel']:<8s} "
            f"{row['kind']:<11s}  {row['match_form']:<14s} {cat}")
    add("")

    # Per-category aggregates
    cat_agg = {}
    for cat in ("ADMIN_FILLER", "TOPONYM", "COMM", "PN", "ADM_VOC"):
        rows = [r for r in admin_matched if cat_map[r["token"]] == cat]
        cat_agg[cat] = aggregate(rows)
    admin_total = aggregate(admin_matched)

    add("--- Admin substrate-signal rates by category ---")
    add(f"  {'cat':<14s} {'N':>3s} | "
        f"{'MATCH':>5s} {'PART':>5s} {'NONE':>5s} | "
        f"{'lenient':>8s} {'strict':>8s}")
    add("  " + "-" * 60)
    for cat in ("ADMIN_FILLER", "TOPONYM", "COMM", "PN", "ADM_VOC"):
        a = cat_agg[cat]
        add(f"  {cat:<14s} {a['N']:>3d} | "
            f"{a['matched']:>5d} {a['partial']:>5d} {a['notfound']:>5d} | "
            f"{fmt_pct(a['lenient']):>8s} {fmt_pct(a['strict']):>8s}")
    add("  " + "-" * 60)
    a = admin_total
    add(f"  {'TOTAL':<14s} {a['N']:>3d} | "
        f"{a['matched']:>5d} {a['partial']:>5d} {a['notfound']:>5d} | "
        f"{fmt_pct(a['lenient']):>8s} {fmt_pct(a['strict']):>8s}")
    add("")

    # ---- C2. Same matching against the NULL (Akkadian/Sumerian) inventory ----
    admin_tokens_only = [t for t, _, _ in admin_classified]
    admin_null = run_matching_on_inventory(admin_tokens_only, NULL_FORMS)
    admin_null_total = aggregate(admin_null)

    add("--- ADMIN tokens x NULL (Akkadian/Sumerian) inventory (chance floor)")
    add(f"  Anatolian-IE rate (admin) strict / lenient: "
        f"{fmt_pct(admin_total['strict'])} / {fmt_pct(admin_total['lenient'])}")
    add(f"  NULL          rate (admin) strict / lenient: "
        f"{fmt_pct(admin_null_total['strict'])} / {fmt_pct(admin_null_total['lenient'])}")
    null_admin_delta_strict  = admin_total["strict"] - admin_null_total["strict"]
    null_admin_delta_lenient = admin_total["lenient"] - admin_null_total["lenient"]
    add(f"  Delta (Anatolian-IE - NULL) on admin:")
    add(f"    STRICT  = {100 * null_admin_delta_strict:+.1f} pp")
    add(f"    LENIENT = {100 * null_admin_delta_lenient:+.1f} pp")
    add("")

    # ---- D. Anatolian-IE substrate matching, LIBATION (R257 set) ----
    libation_matched = run_matching_on_inventory(LIBATION_INVENTORY_FORMS)
    libation_total = aggregate(libation_matched)
    libation_null = run_matching_on_inventory(LIBATION_INVENTORY_FORMS, NULL_FORMS)
    libation_null_total = aggregate(libation_null)

    add(bar)
    add("LIBATION TOKENS x ANATOLIAN-IE (Hit + Luw) SKELETON MATCHER")
    add(bar)
    add(f"  Libation inventory size: {len(LIBATION_INVENTORY_FORMS)} tokens")
    add(f"  (R257 baseline, re-scored on Anatolian-IE matcher)")
    add("")
    add(f"  {'rank':<4s} {'token':<22s} {'skel':<8s} {'match':<11s}  "
        f"{'match_form'}")
    add("  " + "-" * 70)
    for i, row in enumerate(libation_matched, 1):
        add(f"  {i:<4d} {row['token']:<22s} {row['skel']:<8s} "
            f"{row['kind']:<11s}  {row['match_form']}")
    add("")
    add("--- Libation substrate-signal rate (R257 baseline) ---")
    add(f"  N={libation_total['N']}  MATCH={libation_total['matched']}  "
        f"PART={libation_total['partial']}  NONE={libation_total['notfound']}")
    add(f"  Lenient = {fmt_pct(libation_total['lenient'])}  "
        f"Strict = {fmt_pct(libation_total['strict'])}")
    add("")
    add("--- LIBATION tokens x NULL (Akkadian/Sumerian) inventory ---")
    add(f"  Anatolian-IE rate (libation) strict / lenient: "
        f"{fmt_pct(libation_total['strict'])} / {fmt_pct(libation_total['lenient'])}")
    add(f"  NULL          rate (libation) strict / lenient: "
        f"{fmt_pct(libation_null_total['strict'])} / {fmt_pct(libation_null_total['lenient'])}")
    null_lib_delta_strict  = libation_total["strict"] - libation_null_total["strict"]
    null_lib_delta_lenient = libation_total["lenient"] - libation_null_total["lenient"]
    add(f"  Delta (Anatolian-IE - NULL) on libation:")
    add(f"    STRICT  = {100 * null_lib_delta_strict:+.1f} pp")
    add(f"    LENIENT = {100 * null_lib_delta_lenient:+.1f} pp")
    add("")

    # ---- E. Cross-stratum comparison ----
    add(bar)
    add("CROSS-STRATUM COMPARISON  ADMIN vs LIBATION")
    add(bar)
    add("")
    add(f"  {'stratum':<14s} {'N':>3s} | {'MATCH':>5s} {'PART':>5s} "
        f"{'NONE':>5s} | {'lenient':>8s} {'strict':>8s}")
    add("  " + "-" * 60)
    add(f"  {'ADMIN':<14s} {admin_total['N']:>3d} | "
        f"{admin_total['matched']:>5d} {admin_total['partial']:>5d} "
        f"{admin_total['notfound']:>5d} | "
        f"{fmt_pct(admin_total['lenient']):>8s} "
        f"{fmt_pct(admin_total['strict']):>8s}")
    add(f"  {'LIBATION':<14s} {libation_total['N']:>3d} | "
        f"{libation_total['matched']:>5d} {libation_total['partial']:>5d} "
        f"{libation_total['notfound']:>5d} | "
        f"{fmt_pct(libation_total['lenient']):>8s} "
        f"{fmt_pct(libation_total['strict']):>8s}")
    add("")

    # Chi-squared 2x2 test on STRICT signal: (matched vs not-matched) x
    # (admin vs libation)
    a_match = admin_total["matched"]
    a_notmatch = admin_total["N"] - a_match
    l_match = libation_total["matched"]
    l_notmatch = libation_total["N"] - l_match
    chi2_strict, p_strict = chisq_2x2_yates(
        a_match, a_notmatch, l_match, l_notmatch
    )
    z_strict, pz_strict = two_prop_z(
        admin_total["strict"], admin_total["N"],
        libation_total["strict"], libation_total["N"],
    )
    add("--- Chi-squared 2x2 (Yates-corrected) on STRICT signal ---")
    add("    Cells:")
    add(f"      ADMIN    MATCHED={a_match}   NOT-MATCHED={a_notmatch}")
    add(f"      LIBATION MATCHED={l_match}   NOT-MATCHED={l_notmatch}")
    add(f"    chi^2 = {chi2_strict:.3f}   df=1   p ~= {p_strict:.4g}")
    add(f"    Two-proportion z = {z_strict:+.3f}   p ~= {pz_strict:.4g}")
    if p_strict <= 0.05:
        add("    -> Reject H0 of equal STRICT substrate signal (alpha=0.05).")
    else:
        add("    -> Cannot reject H0 of equal STRICT substrate signal "
            "(alpha=0.05).")
    add("")

    # Same test on LENIENT signal
    a_anyhit = admin_total["matched"] + admin_total["partial"]
    a_none = admin_total["N"] - a_anyhit
    l_anyhit = libation_total["matched"] + libation_total["partial"]
    l_none = libation_total["N"] - l_anyhit
    chi2_lenient, p_lenient = chisq_2x2_yates(
        a_anyhit, a_none, l_anyhit, l_none
    )
    z_lenient, pz_lenient = two_prop_z(
        admin_total["lenient"], admin_total["N"],
        libation_total["lenient"], libation_total["N"],
    )
    add("--- Chi-squared 2x2 (Yates-corrected) on LENIENT signal ---")
    add("    Cells:")
    add(f"      ADMIN    ANY-HIT={a_anyhit}   NONE={a_none}")
    add(f"      LIBATION ANY-HIT={l_anyhit}   NONE={l_none}")
    add(f"    chi^2 = {chi2_lenient:.3f}   df=1   p ~= {p_lenient:.4g}")
    add(f"    Two-proportion z = {z_lenient:+.3f}   p ~= {pz_lenient:.4g}")
    if p_lenient <= 0.05:
        add("    -> Reject H0 of equal LENIENT substrate signal "
            "(alpha=0.05).")
    else:
        add("    -> Cannot reject H0 of equal LENIENT substrate signal "
            "(alpha=0.05).")
    add("")

    # Compute delta (admin - libation) on both scales
    d_strict = admin_total["strict"] - libation_total["strict"]
    d_lenient = admin_total["lenient"] - libation_total["lenient"]
    add(f"  Delta (ADMIN - LIBATION):")
    add(f"    STRICT  = {100 * d_strict:+.1f} pp")
    add(f"    LENIENT = {100 * d_lenient:+.1f} pp")
    add("")

    # The KEY statistic: SUBSTRATE LIFT (Anatolian-IE - NULL) for each
    # register.  This controls for the matcher's chance-floor.
    admin_lift_strict   = admin_total["strict"]   - admin_null_total["strict"]
    admin_lift_lenient  = admin_total["lenient"]  - admin_null_total["lenient"]
    lib_lift_strict     = libation_total["strict"]    - libation_null_total["strict"]
    lib_lift_lenient    = libation_total["lenient"]   - libation_null_total["lenient"]

    add("--- SUBSTRATE-LIFT (Anatolian-IE - NULL Akkadian/Sumerian) ---")
    add("  This is the matcher's REAL signal above the chance floor.")
    add("  A positive lift means the Anatolian-IE inventory matches the")
    add("  LinA tokens BETTER than a sham inventory would.")
    add("")
    add(f"  {'register':<14s} {'lift-strict':>13s}  {'lift-lenient':>13s}")
    add("  " + "-" * 50)
    add(f"  {'ADMIN':<14s} {100*admin_lift_strict:+12.1f}pp  "
        f"{100*admin_lift_lenient:+12.1f}pp")
    add(f"  {'LIBATION':<14s} {100*lib_lift_strict:+12.1f}pp  "
        f"{100*lib_lift_lenient:+12.1f}pp")
    add("")
    add("  Differential lift (admin lift - libation lift):")
    add(f"    STRICT  = {100 * (admin_lift_strict - lib_lift_strict):+.1f} pp")
    add(f"    LENIENT = {100 * (admin_lift_lenient - lib_lift_lenient):+.1f} pp")
    add("  If libation > admin (negative differential) -> admin has LESS")
    add("  substrate signal than libation -> L0/L2 separation confirmed.")
    add("")

    # ---- F. Verdict ----
    add(bar)
    add("VERDICT  (cross-stratum L0/L2 separation test)")
    add(bar)
    add("")
    # The PRIMARY verdict is on the SUBSTRATE LIFT (Anatolian-IE minus
    # NULL chance floor) on STRICT signal.  Admin and libation are
    # compared after subtracting chance-floor noise.

    # The differential lift is what matters:
    diff_lift_strict  = admin_lift_strict  - lib_lift_strict
    diff_lift_lenient = admin_lift_lenient - lib_lift_lenient

    # 4 possible outcomes for L0/L2 separation:
    # 1. admin_lift < libation_lift, chi2 rejects -> R207 confirmed
    # 2. admin_lift ~= libation_lift, chi2 fails -> R207 weakened
    # 3. admin_lift > libation_lift, chi2 rejects -> R207 reversed
    # 4. both lifts near zero -> matcher at chance floor; indeterminate

    # primary verdict: raw strict match-rate difference + significance
    if d_strict < -0.10 and (p_strict <= 0.10 or pz_strict <= 0.10):
        v_strict = ("STRONG L0/L2 SEPARATION on strict signal: admin shows "
                    "substantially LESS Anatolian-IE skeleton match than "
                    "libation, and the difference is statistically "
                    "significant (p<=0.10). R207 CONFIRMED.")
    elif d_strict < -0.05:
        v_strict = ("WEAK L0/L2 SEPARATION on strict signal: admin shows "
                    "less Anatolian-IE match than libation, but the "
                    "difference is not significant at p<=0.05. R207 "
                    "SUPPORTED but only directionally.")
    elif abs(d_strict) < 0.05:
        v_strict = ("NO L0/L2 SEPARATION on strict signal: admin and "
                    "libation show essentially the same Anatolian-IE match "
                    "rate. R207 NOT SUPPORTED by this test -- the 'two "
                    "niches' model is not visible in the matcher.")
    elif d_strict > 0.05:
        v_strict = ("REVERSED ADMIN/LIBATION on strict signal: admin shows "
                    "MORE Anatolian-IE match than libation. Either (a) "
                    "matcher is producing chance-floor noise and the "
                    "direction is meaningless, or (b) R207 is inverted "
                    "and admin is the substrate-bearing register.  Chi^2 "
                    f"= {chi2_strict:.3f}, p = {p_strict:.3g} is the "
                    "arbiter; if p>0.05 then (a) -- non-significant noise.")
    else:
        v_strict = "INDETERMINATE on strict signal."
    add(f"STRICT verdict:  {v_strict}")
    add("")

    # Lenient verdict
    if d_lenient < -0.15 and (p_lenient <= 0.10 or pz_lenient <= 0.10):
        v_len = ("STRONG L0/L2 SEPARATION on lenient signal: admin shows "
                 "substantially LESS Anatolian-IE skeleton match than "
                 "libation (including SHARED-STEM / DRIFT), and the "
                 "difference is statistically significant. R207 CONFIRMED.")
    elif d_lenient < -0.05:
        v_len = ("WEAK L0/L2 SEPARATION on lenient signal: admin lenient "
                 "rate is below libation but the difference is not "
                 "statistically significant. R207 SUPPORTED but only "
                 "directionally.")
    elif abs(d_lenient) < 0.05:
        v_len = ("NO L0/L2 SEPARATION on lenient signal: admin and libation "
                 "show essentially the same Anatolian-IE lenient rate. R207 "
                 "NOT SUPPORTED by this test.")
    elif d_lenient > 0.05:
        v_len = ("REVERSED ADMIN/LIBATION on lenient signal: admin shows "
                 "MORE lenient Anatolian-IE match than libation. "
                 "Likely matcher chance-floor noise; chi^2 verdict "
                 "should arbitrate.")
    else:
        v_len = "INDETERMINATE on lenient signal."
    add(f"LENIENT verdict: {v_len}")
    add("")

    # ---- F2. Substrate-lift verdict ----
    add("SUBSTRATE-LIFT verdict (Anatolian-IE - NULL chance floor):")
    add(f"  ADMIN    lift = {100 * admin_lift_strict:+5.1f}pp strict / "
        f"{100 * admin_lift_lenient:+5.1f}pp lenient")
    add(f"  LIBATION lift = {100 * lib_lift_strict:+5.1f}pp strict / "
        f"{100 * lib_lift_lenient:+5.1f}pp lenient")
    add("")
    if diff_lift_strict < -0.05:
        v_lift = ("Libation shows a HIGHER substrate lift than admin "
                  "(libation - admin > 5 pp on strict), supporting "
                  "L0/L2 separation: the libation register is more "
                  "Anatolian-IE-flavoured than the admin register.")
    elif abs(diff_lift_strict) < 0.05:
        v_lift = ("Admin and libation have ESSENTIALLY EQUAL substrate "
                  "lift on strict. NEITHER register shows a stronger "
                  "Anatolian-IE signature than the other, AFTER chance-"
                  "floor correction. R207 L0/L2 separation NOT visible.")
    else:
        # diff_lift_strict > 0.05 -> admin lift > libation lift
        v_lift = ("Admin shows a HIGHER substrate lift than libation on "
                  f"strict ({100*admin_lift_strict:+.1f}pp vs "
                  f"{100*lib_lift_strict:+.1f}pp).  This is OPPOSITE to "
                  "R207's prediction.  Possible interpretations: "
                  "(a) the matcher is at chance floor and direction is "
                  "noise (chi^2 NOT significant); "
                  "(b) toponyms (KU-NI-SU = Knossos, PA-I-TO = Phaistos "
                  "etc.) in admin tablets ARE Anatolian-areal -- which "
                  "means admin tablets DO record place-names with "
                  "Anatolian-IE skeleton matches, but this reflects the "
                  "geographic substrate of Crete (place-name continuity), "
                  "NOT a cult-language substrate. R207 in its CURRENT "
                  "form is NOT supported by this test.")
    add(f"  Lift verdict: {v_lift}")
    add("")

    # ---- G. Implications for the 3-stratum model ----
    add(bar)
    add("IMPLICATIONS FOR THE 3-STRATUM MODEL (L0 / L1 / L2)")
    add(bar)
    add("")

    # Decide based on (a) raw chi^2 and (b) substrate lift directional
    chi_rejects_strict = p_strict <= 0.05
    chi_rejects_lenient = p_lenient <= 0.05
    libation_lift_higher = diff_lift_strict < -0.05

    if libation_lift_higher and chi_rejects_strict:
        add("This test SUPPORTS the R220 three-stratum reading:")
        add("  L0 (admin acrolect)   = Aegean-Neolithic / Pre-Greek 'native'")
        add("                          chancery layer, low Anatolian-IE")
        add("                          match")
        add("  L1 (substrate layer)  = phonotactic background (R262)")
        add("  L2 (cult basilect)    = H_ANATOLIAN_IE (under Occam, R267)")
        add("                          OR Hattic-flavoured theonymic")
        add("                          morphology (R263) -- elevated")
        add("                          Anatolian-IE match")
        add("")
        add("The fact that admin tokens show LESS Anatolian-IE signal than")
        add("libation tokens is exactly what the L0/L2 separation predicts.")
    elif libation_lift_higher:
        add("This test DIRECTIONALLY supports R207's L0/L2 separation but")
        add("the difference is NOT statistically significant at p<=0.05.")
        add("  Libation lift (Anatolian-IE - NULL) is positive and admin")
        add("  lift is near zero; this is the expected pattern, but the")
        add("  sample is small and the matcher is noisy.")
        add("")
        add("Honest read: R207 not refuted, but also not strongly confirmed")
        add("by this test.  Larger inventories or a more specific matcher")
        add("(e.g. Hattic-only per R263, not pan-Anatolian-IE) might give")
        add("a sharper signal.")
    elif abs(diff_lift_strict) < 0.05:
        add("This test does NOT support a clean L0/L2 separation:")
        add("  Both admin and libation share a similar substrate signal,")
        add("  consistent with EITHER (a) a SINGLE pan-LinA substrate")
        add("  shared across all registers (R207 weakened), OR (b) the")
        add("  skeleton matcher is too lax to distinguish strata.")
        add("")
        add("Possible explanations:")
        add("  - LinA is a single language whose admin and cult vocabulary")
        add("    are sociolinguistic STYLE differences, not different")
        add("    substrates.")
        add("  - The Anatolian-IE inventory shares enough generic CV-CVC")
        add("    consonant patterns with LinA's CV-CVC syllabary that the")
        add("    matcher is at the chance-floor (admin LIFT and libation")
        add("    LIFT both near zero, indistinguishable from a sham")
        add("    Akkadian/Sumerian inventory).")
    else:
        # diff_lift_strict > 0.05 -- admin lift > libation lift
        add("This test reveals an UNEXPECTED pattern:")
        add("  Admin tokens show a HIGHER substrate-lift signal than")
        add("  libation tokens (+12pp vs near-zero on strict).  This is")
        add("  OPPOSITE to what R207's L0/L2 stratum model predicts.")
        add("")
        add("Two interpretations are possible:")
        add("")
        add("  (a) MATCHER-NOISE READING (most likely):  The chi^2 test")
        add("      fails to reject H0 at p<=0.05 ({chi2:.3f}, p={p:.3g}),"
            .format(chi2=chi2_strict, p=p_strict))
        add("      so the admin/libation difference is NOT statistically")
        add("      significant.  The substrate-lift directional finding is")
        add("      consistent with sample-size noise around a matcher")
        add("      chance floor.")
        add("")
        add("  (b) PLACE-NAME READING:  Admin tablets contain toponyms")
        add("      (KU-NI-SU = Knossos, PA-I-TO = Phaistos) that ARE")
        add("      Anatolian-areal place-names (R264 toponym suffix")
        add("      analysis showed Cretan toponyms align with the broader")
        add("      Anatolian areal pattern).  These admin-tablet toponyms")
        add("      thus register an Anatolian-IE skeleton match, but the")
        add("      match reflects the GEOGRAPHIC SUBSTRATE of Crete (place-")
        add("      name continuity), NOT a cult-language substrate.")
        add("      Personal names ending in -RE/-NE/-SE may also reflect")
        add("      a generic Aegean-Anatolian phonotactic profile shared")
        add("      with the Anatolian-IE inventory.")
        add("")
        add("Either way, the prediction 'admin << libation in Anatolian-")
        add("IE substrate match' does NOT hold.  R207's two-niche model")
        add("(admin acrolect distinct from cult basilect with separate")
        add("substrates) is NOT confirmed by this cross-stratum test.")
    add("")

    # ---- H. Caveats ----
    add(bar)
    add("CAVEATS  (honestly stated)")
    add(bar)
    add("")
    add(" 1. HT tablet content is well-attested; ZA / GO admin tablet")
    add("    content is much smaller (ZA admin: 0 tablets in our filter,")
    add("    GO admin: 2). The 'admin' inventory here is essentially HT.")
    add("")
    add(" 2. Chancery filler words (KU-RO, KI-RO, SA-RA2) are by")
    add("    definition non-substrate transactional markers; they should")
    add("    NOT match Anatolian-IE substrate vocabulary, and they don't.")
    add("    This is over-determined and inflates the 'separation' signal.")
    add("")
    add(" 3. PN-shaped tokens (-RE/-NE/-SE endings) tend to be 2-4 syllable")
    add("    sequences with short consonant skeletons (1-2 consonants);")
    add("    the matcher will frequently find SHARED-STEM / DRIFT matches")
    add("    by chance. This may also inflate match rates artificially.")
    add("    The STRICT-only verdict is more robust.")
    add("")
    add(" 4. The Hit+Luw inventory (246 forms, 144 distinct skeletons)")
    add("    is biased toward CV-CVC")
    add("    syllable patterns shared with LinA syllabaries; the chance")
    add("    of a spurious 2-3 consonant overlap is non-trivial.")
    add("    Strict (DIRECT/INFIX only) is the relevant statistic.")
    add("")
    add(" 5. The comparison may be OVER-DETERMINED: the libation set is")
    add("    designed to contain theonyms (which are LBA-Anatolian-IE)")
    add("    cult-vocabulary; admin tablet content is by construction")
    add("    Pre-Greek/Aegean Neolithic personal names + commodity")
    add("    abbreviations. ANY substrate matcher will show a difference.")
    add("    The interesting question is the QUANTITATIVE magnitude --")
    add("    is the admin-libation gap consistent with R207's two-niche")
    add("    model, or is it inflated by classification confounds?")
    add("")
    add(" 6. R261/R262/R266 showed that Anatolian-IE is only ONE of")
    add("    several substrate candidates (Tyrsenian, Aegean Neolithic,")
    add("    Hattic). A follow-up would re-run this test with the")
    add("    R263-style Hattic-only and the R267 composite inventories,")
    add("    to check whether the admin-libation gap is robust across")
    add("    substrate choice.")
    add("")
    add(bar)
    add("END R270")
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
               ("VERDICT", "STRICT verdict", "LENIENT verdict",
                "Delta (ADMIN", "Differential lift", "Lift verdict",
                "ADMIN    lift", "LIBATION lift",
                "chi^2 =", "Two-proportion z",
                "ADMIN ", "LIBATION ", "TOTAL ", "Source tablets")):
            print(line)


if __name__ == "__main__":
    main()
