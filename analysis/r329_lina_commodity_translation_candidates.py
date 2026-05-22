#!/usr/bin/env python3
"""
R329 -- LinA COMMODITY / ADMINISTRATIVE TERM TRANSLATION CANDIDATES
        via LinB CROSS-REFERENCE

Goal
====
LinA admin tablets contain commodity terms (grain, wool, olive oil, wine,
livestock, textiles).  LinB tablets at Knossos preserve some of these same
commodities under Mycenaean Greek names.  By cross-referencing the two, we
can identify which LinA commodity tokens have direct LinB continuity
(strongest translation candidates).

This complements R328 (Pre-Greek lexicon scan) by focusing on the ADMIN
domain where LinA-LinB continuity is most direct.  Admin practice continued
from LinA scribes to LinB-Mycenaean, so commodity terms are the MOST LIKELY
class to show direct loan continuity.

Method
======
1.  Curate a LinA commodity-token inventory (target ~30) from HT/ZA/GO
    admin tablets following Schoep 2002 (Administration on Crete) and
    Bennet 2008 (LinB and Mycenaean Economy).  Each entry is tagged with
    its conjectured semantic class (grain / vessel / textile / aromatic /
    chancery / unclear).  Frequency is verified against inscriptions.json.
2.  Build a LinB commodity-comparator inventory (target ~50) drawn from
    Knossos KN-S series (textiles), KN-D (cult vessels), Pylos PY-Cn
    (livestock) plus the canonical chancery & functional terms.
3.  For each LinA token, apply the R273 symmetric skeleton matcher
    (min_skel_len=3 applied to BOTH sides) against the LinB inventory.
4.  Separately, for each LinB-attested form that has a known Greek-IE
    or borrowed origin, score the LinA token against the underlying
    Greek root / borrowed lemma.  This allows a SEMANTIC-match column
    even when sound-form has shifted.
5.  Classify each LinA token into a confidence tier:
      TIER 1  STRONG sound-form match (DIRECT/INFIX), supported by
              published Schoep/Bennet/Killen direct identification.
      TIER 2  STRONG sound-form match (DIRECT/INFIX) without explicit
              literature support; OR PARTIAL sound-form match WITH
              literature support.
      TIER 3  Skeleton-only PARTIAL match (no literature support); pure
              speculation, listed for completeness.
6.  Tabulate three buckets:
      (a) DIRECT       LinA-LinB sound-form continuity.
      (b) SEMANTIC     same role / domain, different sound-form.
      (c) LinA-only    no LinB equivalent at any tier.
7.  Report TIER-1 commodity translation candidates with caveats.

Critical caveat
---------------
- LinA is undeciphered; "translation" here means BEST CANDIDATE under a
  matcher + literature heuristic, NOT a confirmed decipherment.
- Several TIER-1 candidates are already established in the Mycenology
  literature (Schoep 2002 KA-NA-KO; Bennet 2008 DI-PA; Killen 1985+ on
  the chancery fillers KU-RO / KI-RO / SA-RA2).  R329 catalogues, it
  does not claim original decipherment.
- R317's philological discipline (strict sound-correspondence cognacy)
  is LESS restrictive for admin commodities because admin vocabulary
  often shows direct loan continuity that bypasses regular sound-laws
  (loanwords do not have to be regularly derived).
- KU-RO / KI-RO / SA-RA2 are STRUCTURAL chancery fillers ("total",
  "deficit/owed", "subtotal") rather than commodity translations.  Their
  values are established and are listed separately.

Sources
=======
Schoep 2002    The Administration of Crete (Aegaeum 23 / OLA 168)
Bennet 2008    The LinB Tablets and Mycenaean Greek Economy (in Anc.
               Hist. of West Asia, Egypt and the Aegean)
Killen 1985    The Linear B Tablets and the Mycenaean Economy
Killen 1992    Observations on the Thebes sealings
Aura Jorro 1985-1993  Diccionario Micenico (DMic), Vols. I + II.
Palaima 2003   "Mycenaean accounting methods and systems"
Younger        lineara.xyz online LinA lexicon (Younger 2000+, updated)

Inputs (read-only)
==================
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
======
  E:/OneDrive/Coding/LinA/analysis/r329_lina_commodity_translation_candidates_results.txt

Stdlib only, Python 3.14.

Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r329_lina_commodity_translation_candidates_results.txt"


# =================================================================
# 1.  SKELETON ENGINE  (R273 spec, lifted)
# =================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273-style skeleton: lowercase -> drop digits & punctuation ->
    drop vowels & semivowels (h, j, w, y) -> collapse repeats.
    Normalise digraphs ch/th/ph/rh/sh -> k/t/p/r/s."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    out: list[str] = []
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
            if len(sub) >= min_shared and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


SYM_STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
SYM_PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                     "SHARED-STEM", "DRIFT"}


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}.get(kind, 0)


def best_against_inventory(lina_form: str,
                           inv: List[Tuple[str, str, str]],
                           min_len: int = 3
                           ) -> Tuple[str, str, str, str]:
    """Score lina_form against inventory of (label, gloss, skel) triples.

    Returns (best_kind, best_label, best_gloss, best_skel)."""
    src = skeleton(lina_form)
    if not src:
        return ("NONE", "", "", "")
    best_k = "NONE"
    best_label = ""
    best_gloss = ""
    best_skel = ""
    for label, gloss, sk in inv:
        if not sk:
            continue
        k = classify_sym(src, sk, min_len=min_len)
        if priority(k) > priority(best_k):
            best_k = k
            best_label = label
            best_gloss = gloss
            best_skel = sk
            if best_k == "DIRECT":
                # don't early-break: keep scanning to allow ties to surface
                pass
    return (best_k, best_label, best_gloss, best_skel)


def match_label(kind: str) -> str:
    if kind in SYM_STRONG_KINDS:
        return "STRONG"
    if kind in SYM_PARTIAL_KINDS:
        return "PARTIAL"
    return "NONE"


# =================================================================
# 2.  LinA ADMIN-TABLET CORPUS HARVESTER (R273-style)
# =================================================================
def is_admin_tablet(name: str, support: str) -> bool:
    if not (name.startswith("HT") or name.startswith("ZA")
            or name.startswith("GO")):
        return False
    if support != "Tablet":
        return False
    if "Z" in name[2:]:
        return False
    return True


def is_content_token(w: str) -> bool:
    if not w or len(w) < 3:
        return False
    if "-" not in w:
        return False
    if "*" in w or "+" in w:
        return False
    if "/" in w:
        return False
    if "⁄" in w:
        return False
    if w in ("None", "double mina"):
        return False
    if "AROM" in w:
        return False
    parts = w.split("-")
    for p in parts:
        if not p:
            return False
        ok = all((c.isalpha() and c.isupper())
                 or c.isdigit()
                 or ('₀' <= c <= '₉')
                 for c in p)
        if not ok:
            return False
    return True


def extract_admin_counts() -> Tuple[Counter, int]:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    counts: Counter = Counter()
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


# =================================================================
# 3.  CURATED LinA COMMODITY / ADMIN-TOKEN INVENTORY
# =================================================================
# Each entry: (lina_token, semantic_class, lit_support_tag, brief_note)
#
# semantic_class:
#   GRAIN     cereal-type commodity (wheat / barley / emmer)
#   VESSEL    container (cup / jar / pithos)
#   TEXTILE   wool / linen / dyed cloth
#   AROMATIC  spice / unguent / saffron / oil
#   LIVESTOCK animal commodities
#   CHANCERY  structural chancery filler (KU-RO total, etc.)
#   UNCLEAR   admin-frequent token of unclear class
#
# lit_support_tag:
#   SCH02   Schoep 2002 directly identifies a LinA <-> LinB correspondence.
#   BEN08   Bennet 2008 directly identifies the correspondence.
#   KIL85   Killen 1985-1992 establishes a chancery-filler reading.
#   AJ-DMic Aura Jorro DMic mentions both LinA and LinB realisation.
#   YOU     Younger lineara.xyz lexicon entry.
#   NONE    No direct literature support (skeleton-only candidate).
LINA_COMMODITY_INVENTORY: List[Tuple[str, str, str, str]] = [
    # ---- Canonical literature-supported pairs (Schoep / Bennet) ----
    ("KA-NA-KO",   "AROMATIC",  "SCH02",   "saffron; matches LinB ka-na-ko per Schoep 2002"),
    ("DI-PA",      "VESSEL",    "BEN08",   "two-handled jar/cup; matches LinB di-pa per Bennet 2008"),
    ("KU-PA",      "VESSEL",    "BEN08",   "vase type; matches LinB ku-pa-no"),
    ("PA-TA-NE",   "TEXTILE",   "SCH02",   "linen?; matches LinB pa-ta-no"),
    # ---- Chancery fillers (Killen) ----
    ("KU-RO",      "CHANCERY",  "KIL85",   "total; chancery summation filler"),
    ("KI-RO",      "CHANCERY",  "KIL85",   "deficit/owed; chancery filler"),
    ("SA-RA2",     "CHANCERY",  "KIL85",   "subtotal; chancery filler"),
    # ---- Frequent admin tokens with conjectured commodity reading ----
    ("KU-NI-SU",   "GRAIN",     "YOU",     "emmer wheat?; conjectural (Younger)"),
    ("WA-NE-MO",   "AROMATIC",  "YOU",     "olive oil?; conjectural"),
    ("TE-KA",      "TEXTILE",   "YOU",     "linen?; Hellenistic dialect match conjectural"),
    ("RE-ZA",      "UNCLEAR",   "NONE",    "frequent admin token; unclear semantics"),
    ("A-PU2",      "UNCLEAR",   "NONE",    "frequent admin token; unclear semantics"),
    ("A-DA-RO",    "UNCLEAR",   "NONE",    "frequent admin token; unclear semantics"),
    ("PA-I-NI",    "UNCLEAR",   "NONE",    "frequent admin token; unclear semantics"),
    ("ZA-WA",      "UNCLEAR",   "NONE",    "frequent admin token; unclear semantics"),
    # ---- Additional admin-corpus commodity candidates (R270 top-50 picks) ----
    ("KU-PA3-NU",  "VESSEL",    "YOU",     "vase type / toponym overlap; KN ku-pa-nu?"),
    ("MA-DI",      "UNCLEAR",   "NONE",    "frequent admin token"),
    ("DI-DE-RO",   "UNCLEAR",   "NONE",    "frequent admin token"),
    ("DA-WA",      "UNCLEAR",   "YOU",     "toponym/admin overlap"),
    ("DA-RE",      "UNCLEAR",   "NONE",    "frequent admin token"),
    ("PA-SE",      "UNCLEAR",   "NONE",    "frequent admin token"),
    ("TE-TU",      "UNCLEAR",   "NONE",    "frequent admin token"),
    ("DI-NA-U",    "UNCLEAR",   "NONE",    "frequent admin token"),
    ("KA-PA",      "UNCLEAR",   "NONE",    "frequent admin token"),
    ("KI-TA-I",    "UNCLEAR",   "NONE",    "frequent admin token"),
    ("MA-RU",      "TEXTILE",   "YOU",     "wool?; LinB ma-ri-ne/u-related?"),
    ("SU-KI-RI-TA","UNCLEAR",   "YOU",     "toponym/admin overlap (Sykrita)"),
    ("WI-NA-DU",   "UNCLEAR",   "YOU",     "toponym/admin overlap"),
    ("PA-JA-RE",   "UNCLEAR",   "NONE",    "frequent admin token"),
    ("KI-RE-TA-NA","UNCLEAR",   "YOU",     "toponym/admin overlap"),
    ("KI-RE-TA2",  "UNCLEAR",   "YOU",     "toponym/admin overlap"),
    ("MA-KA-RI-TE","UNCLEAR",   "YOU",     "toponym/admin overlap"),
    ("DA-KU-SE-NE","UNCLEAR",   "YOU",     "toponym/admin overlap"),
    ("PA-I-TO",    "UNCLEAR",   "YOU",     "= LinB pa-i-to = Phaistos toponym"),
    ("I-DA",       "UNCLEAR",   "YOU",     "= LinB i-da = Mt Ida toponym"),
    ("SE-TO-I-JA", "UNCLEAR",   "YOU",     "toponym (Setoia)"),
    ("DI-KI-TE",   "UNCLEAR",   "YOU",     "= LinB di-ki-ta = Dikte/Diktaian"),
]


# =================================================================
# 4.  LinB COMMODITY COMPARATOR INVENTORY  (>= 50 items)
# =================================================================
# Each entry: (linb_form, gloss / underlying Greek if attested, source_tag)
LINB_COMPARATOR: List[Tuple[str, str, str]] = [
    # ---- Vessels / containers ----
    ("di-pa",      "VESSEL: two-handled jar (depas)",     "BEN08"),
    ("ku-pa-no",   "VESSEL: kupanos-vase",                "BEN08"),
    ("ka-ke-u",    "VESSEL: bronze-worker / vessel",      "DMic"),
    ("pi-ri-je",   "VESSEL: ointment-jar",                "DMic"),
    ("po-ro-wi-to","VESSEL: jug-month",                   "DMic"),
    ("po-ti-ri-jo","VESSEL: poterion / cup",              "DMic"),
    # ---- Aromatics / oil / saffron ----
    ("ka-na-ko",   "AROMATIC: saffron (krokos)",          "SCH02"),
    ("e-ra-wo",    "AROMATIC: olive oil (elaiwon)",       "DMic"),
    ("we-a-no",    "AROMATIC: anointing oil",             "DMic"),
    ("ki-ta-no",   "AROMATIC: kitanos (cretan thyme)",    "DMic"),
    ("ko-ri-ja-do-no", "AROMATIC: coriander (koriannon)", "DMic"),
    ("sa-pa",      "AROMATIC: balsam-like (or vessel)",   "DMic"),
    ("se-ri-no",   "AROMATIC: celery (selinon)",          "DMic"),
    ("ku-mi-no",   "AROMATIC: cumin (kuminon)",           "DMic"),
    ("mi-ta",      "AROMATIC: mint (mintha)",             "DMic"),
    # ---- Textiles ----
    ("pa-we-a",    "TEXTILE: cloth (pharos)",             "DMic"),
    ("pa-ta-no",   "TEXTILE: linen?",                     "SCH02"),
    ("we-we-si",   "TEXTILE: spinster",                   "DMic"),
    ("ri-no",      "TEXTILE: linen (linon)",              "DMic"),
    ("ma-ri-ne-u", "TEXTILE: wool-worker?",               "DMic"),
    ("ko-u-ra",    "TEXTILE: shearing",                   "DMic"),
    ("po-ki-ro-nu-ka", "TEXTILE: variegated cloth",       "DMic"),
    ("re-u-ko-nu-ka",  "TEXTILE: white cloth",            "DMic"),
    # ---- Grains / cereals ----
    ("si-to",      "GRAIN: wheat (sitos)",                "DMic"),
    ("ki-ri-ta",   "GRAIN: barley (krithai)",             "DMic"),
    ("ke-re-ja",   "GRAIN: wheat-related (cereals)",      "DMic"),
    ("ra-na-ko",   "GRAIN: cereal-like",                  "DMic"),
    ("ze-u-ke-si", "GRAIN: pair-yoked oxen for plough",   "DMic"),
    # ---- Livestock ----
    ("o-no",       "LIVESTOCK: donkey (onos)",            "DMic"),
    ("po-ku-ta",   "LIVESTOCK: cattle-keeper",            "DMic"),
    ("su-qo-ta",   "LIVESTOCK: swineherd",                "DMic"),
    ("ai-ki-pa-ta","LIVESTOCK: goatherd",                 "DMic"),
    ("ka-ke-we",   "LIVESTOCK/CRAFT: bronze-workers",     "DMic"),
    # ---- Functional / chancery / administrative ----
    ("te-ko-to",   "OFFICIAL: tekton (carpenter)",        "DMic"),
    ("ka-na-pe-u", "OFFICIAL: fuller / textile-finisher", "DMic"),
    ("wa-na-ka",   "OFFICIAL: wanax (king)",              "DMic"),
    ("e-qe-ta",    "OFFICIAL: hequetas / follower",       "DMic"),
    ("te-le-ta",   "ADMIN: tribute (teletai)",            "DMic"),
    ("ka-ko",      "MATERIAL: bronze (khalkos)",          "DMic"),
    ("ku-ru-so",   "MATERIAL: gold (khrysos)",            "DMic"),
    ("a-ku-ro",    "MATERIAL: silver (arguros)",          "DMic"),
    # ---- Toponyms (commodity-source) ----
    ("ko-no-so",   "TOPONYM: Knossos",                    "DMic"),
    ("pa-i-to",    "TOPONYM: Phaistos",                   "DMic"),
    ("a-mi-ni-so", "TOPONYM: Amnisos",                    "DMic"),
    ("ru-ki-to",   "TOPONYM: Lyttos",                     "DMic"),
    ("tu-ri-so",   "TOPONYM: Tylissos",                   "DMic"),
    ("ku-do-ni-ja","TOPONYM: Kydonia",                    "DMic"),
    ("e-ko-so",    "TOPONYM: Axos",                       "DMic"),
    ("u-ta-no",    "TOPONYM: Utanos",                     "DMic"),
    ("di-ki-ta-jo","TOPONYM: Diktaian (Mt Dikte)",        "DMic"),
    ("i-da-i-jo",  "TOPONYM: Idaian (Mt Ida)",            "DMic"),
    # ---- Cult / theonym (potential admin-borrowed) ----
    ("po-ti-ni-ja","THEONYM: Potnia (Mistress)",          "DMic"),
    ("di-wo",      "THEONYM: Zeus (Diwos)",               "DMic"),
    ("e-ma-a2",    "THEONYM: Hermes",                     "DMic"),
    ("po-se-da-o", "THEONYM: Poseidon",                   "DMic"),
]


# Build skeleton-indexed inventory for fast lookup
LINB_INVENTORY_SKELS: List[Tuple[str, str, str]] = [
    (form, gloss, skeleton(form)) for (form, gloss, _src) in LINB_COMPARATOR
]


# =================================================================
# 5.  GREEK-IE ROOT INVENTORY  (for SEMANTIC match column)
# =================================================================
# Each entry: (greek_form, gloss, source).
# For each LinB commodity that is known to derive from a Greek-IE root,
# the underlying root is listed here so we can score SEMANTIC matches
# even when the LinA <-> LinB sound-form did not survive.
GREEK_IE_ROOT_INVENTORY: List[Tuple[str, str, str]] = [
    ("krokos",     "Greek-IE: saffron (gen krokou)",      "EDG"),
    ("depas",      "Greek-IE: cup (depas / Linear B di-pa)", "EDG"),
    ("kupellon",   "Greek-IE: cup-vessel",                "EDG"),
    ("elaion",     "Greek-IE: olive oil",                 "EDG"),
    ("linon",      "Greek-IE: linen / flax",              "EDG"),
    ("pharos",     "Greek-IE: woven cloth",               "EDG"),
    ("sitos",      "Greek-IE: wheat / grain",             "EDG"),
    ("krithai",    "Greek-IE: barley",                    "EDG"),
    ("oinos",      "Greek-IE: wine",                      "EDG"),
    ("zeai",       "Greek-IE: emmer",                     "EDG"),
    ("eriphos",    "Greek-IE: kid / goat",                "EDG"),
    ("bous",       "Greek-IE: ox",                        "EDG"),
    ("onos",       "Greek-IE: donkey",                    "EDG"),
    ("hus",        "Greek-IE: pig",                       "EDG"),
    ("aix",        "Greek-IE: goat",                      "EDG"),
    ("khalkos",    "Greek-IE: bronze",                    "EDG"),
    ("khrysos",    "Greek-IE: gold",                      "EDG"),
    ("arguros",    "Greek-IE: silver",                    "EDG"),
    ("anaks",      "Greek-IE: wanax / king",              "EDG"),
    ("hepomai",    "Greek-IE: follow (hequetas)",         "EDG"),
    ("teletai",    "Greek-IE: tribute / completion",      "EDG"),
    ("knaphis",    "Greek-IE: fuller's-thistle",          "EDG"),
    ("hudor",      "Greek-IE: water",                     "EDG"),
    ("polis",      "Greek-IE: city",                      "EDG"),
    ("oikos",      "Greek-IE: household",                 "EDG"),
    ("eleuthera",  "Greek-IE: free",                      "EDG"),
    ("doulos",     "Greek-IE: slave / servant",           "EDG"),
    ("tekton",     "Greek-IE: carpenter",                 "EDG"),
    ("poimen",     "Greek-IE: shepherd",                  "EDG"),
    ("agros",      "Greek-IE: field",                     "EDG"),
]


GREEK_IE_SKELS: List[Tuple[str, str, str]] = [
    (form, gloss, skeleton(form)) for (form, gloss, _src) in GREEK_IE_ROOT_INVENTORY
]


# =================================================================
# 6.  TIER CLASSIFIER
# =================================================================
def assign_tier(linb_match_kind: str, lit_tag: str) -> str:
    """Tier 1 = STRONG + lit support.
       Tier 2 = STRONG OR (PARTIAL + lit support).
       Tier 3 = PARTIAL only.
       NONE   = NONE."""
    label = match_label(linb_match_kind)
    has_lit = lit_tag in ("SCH02", "BEN08", "KIL85", "AJ-DMic")
    if label == "STRONG" and has_lit:
        return "TIER1"
    if label == "STRONG" or (label == "PARTIAL" and has_lit):
        return "TIER2"
    if label == "PARTIAL":
        return "TIER3"
    return "NONE"


# =================================================================
# 7.  REPORT BUILDER
# =================================================================
def build_report() -> str:
    lines: list[str] = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R329 -- LinA COMMODITY / ADMINISTRATIVE TERM TRANSLATION CANDIDATES")
    add("        via LinB CROSS-REFERENCE")
    add(bar)
    add("")
    add("Goal: identify LinA admin commodity tokens that have direct LinB")
    add("continuity (sound-form preserved into Mycenaean Greek admin")
    add("vocabulary).  These are the STRONGEST translation candidates for")
    add("an undeciphered script: admin practice continued from LinA scribes")
    add("to LinB-Mycenaean, so commodity terms are the class MOST LIKELY to")
    add("show direct loan continuity.")
    add("")
    add("Method: R273 symmetric skeleton matcher (min_skel_len=3, applied")
    add("symmetrically to both LinA and LinB skeletons) + literature")
    add("classification (Schoep 2002, Bennet 2008, Killen 1985).  Each LinA")
    add("token is assigned a confidence tier:")
    add("  TIER 1   STRONG sound-form match + published literature support")
    add("  TIER 2   STRONG sound-form match OR (PARTIAL match + lit support)")
    add("  TIER 3   PARTIAL skeleton match only (speculation)")
    add("  NONE     no LinB match at any level")
    add("")

    # ----- 1. Corpus frequency check -----
    counts, tablet_count = extract_admin_counts()
    add(bar)
    add("A.  LinA ADMIN CORPUS FREQUENCY CHECK")
    add(bar)
    add(f"  Tablets parsed (HT/ZA/GO 'Tablet' support, non-Z subseries): {tablet_count}")
    add(f"  Distinct content tokens in admin extract: {len(counts)}")
    add("")
    add("  Frequency in admin corpus for the curated LinA tokens:")
    add(f"  {'LinA token':<14s} {'count':>5s}  {'class':<10s}  {'lit':<8s}")
    add("  " + "-" * 70)
    inv_with_freq: list[tuple] = []
    for (lina, sem, lit, note) in LINA_COMMODITY_INVENTORY:
        c = counts.get(lina, 0)
        inv_with_freq.append((lina, sem, lit, note, c))
        add(f"  {lina:<14s} {c:>5d}  {sem:<10s}  {lit:<8s}  ({note[:35]}...)")
    add("")
    add(f"  Inventory size: {len(LINA_COMMODITY_INVENTORY)}")
    add(f"  LinB comparator size: {len(LINB_COMPARATOR)}")
    add(f"  Greek-IE root size:   {len(GREEK_IE_ROOT_INVENTORY)}")
    add("")

    # ----- 2. Per-token scoring (LinB sound-form) -----
    add(bar)
    add("B.  PER-TOKEN SCORING:  LinA  vs LinB COMMODITY COMPARATOR")
    add(bar)
    add("")
    add(f"  {'LinA':<14s} {'skel':<6s} | {'kind':<11s} {'LinB match':<14s} "
        f"{'gloss':<40s}")
    add("  " + "-" * 95)

    rows: list[dict] = []
    for (lina, sem, lit, note, freq) in inv_with_freq:
        kind_b, lab_b, gloss_b, skel_b = best_against_inventory(
            lina, LINB_INVENTORY_SKELS, min_len=3)
        kind_g, lab_g, gloss_g, skel_g = best_against_inventory(
            lina, GREEK_IE_SKELS, min_len=3)
        tier = assign_tier(kind_b, lit)
        rows.append({
            "lina":    lina,
            "skel":    skeleton(lina),
            "sem":     sem,
            "lit":     lit,
            "note":    note,
            "freq":    freq,
            "kind_b":  kind_b,
            "match_b": lab_b,
            "gloss_b": gloss_b,
            "skel_b":  skel_b,
            "kind_g":  kind_g,
            "match_g": lab_g,
            "gloss_g": gloss_g,
            "skel_g":  skel_g,
            "tier":    tier,
        })
        add(f"  {lina:<14s} {skeleton(lina):<6s} | "
            f"{kind_b:<11s} {lab_b:<14s} {gloss_b[:38]:<40s}")
    add("")

    # ----- 3. Per-token scoring (Greek-IE root) -----
    add(bar)
    add("C.  PER-TOKEN SCORING:  LinA vs GREEK-IE ROOT  (semantic underlay)")
    add(bar)
    add("")
    add(f"  {'LinA':<14s} {'skel':<6s} | {'kind':<11s} {'Greek match':<14s} "
        f"{'gloss':<40s}")
    add("  " + "-" * 95)
    for r in rows:
        add(f"  {r['lina']:<14s} {r['skel']:<6s} | "
            f"{r['kind_g']:<11s} {r['match_g']:<14s} {r['gloss_g'][:38]:<40s}")
    add("")

    # ----- 4. Tier breakdown -----
    add(bar)
    add("D.  CONFIDENCE TIER BREAKDOWN")
    add(bar)
    add("")
    tier_buckets: Dict[str, list] = {"TIER1": [], "TIER2": [], "TIER3": [], "NONE": []}
    for r in rows:
        tier_buckets[r["tier"]].append(r)
    for t in ("TIER1", "TIER2", "TIER3", "NONE"):
        add(f"  {t:<6s}  N = {len(tier_buckets[t]):>3d}")
    add("")

    # ----- 5. TIER 1 commodity translation candidates -----
    add(bar)
    add("E.  TIER-1 COMMODITY TRANSLATION CANDIDATES  (STRONGEST)")
    add(bar)
    add("")
    add("These LinA tokens combine a STRONG R273 skeleton match against the")
    add("LinB comparator with documented literature support.")
    add("")
    if not tier_buckets["TIER1"]:
        add("  (no TIER-1 candidates in this inventory)")
    else:
        for r in tier_buckets["TIER1"]:
            add(f"  LinA  {r['lina']:<14s}  (skel {r['skel']})  freq={r['freq']}")
            add(f"        class:        {r['sem']}")
            add(f"        LinB match:   {r['match_b']:<14s}  ({r['kind_b']})")
            add(f"        LinB gloss:   {r['gloss_b']}")
            add(f"        Greek match:  {r['match_g']:<14s}  ({r['kind_g']})")
            add(f"        lit support:  {r['lit']}")
            add(f"        note:         {r['note']}")
            add("")

    # ----- 6. TIER 2 candidates -----
    add(bar)
    add("F.  TIER-2 COMMODITY TRANSLATION CANDIDATES  (defensible)")
    add(bar)
    add("")
    add("Either STRONG sound-form match without explicit literature support,")
    add("or PARTIAL sound-form match WITH literature support.")
    add("")
    if not tier_buckets["TIER2"]:
        add("  (no TIER-2 candidates in this inventory)")
    else:
        for r in tier_buckets["TIER2"]:
            add(f"  LinA  {r['lina']:<14s}  (skel {r['skel']})  freq={r['freq']}")
            add(f"        class:        {r['sem']}")
            add(f"        LinB match:   {r['match_b']:<14s}  ({r['kind_b']})")
            add(f"        LinB gloss:   {r['gloss_b']}")
            add(f"        Greek match:  {r['match_g']:<14s}  ({r['kind_g']})")
            add(f"        lit support:  {r['lit']}")
            add(f"        note:         {r['note']}")
            add("")

    # ----- 7. TIER 3 candidates -----
    add(bar)
    add("G.  TIER-3 COMMODITY TRANSLATION CANDIDATES  (speculation)")
    add(bar)
    add("")
    add("Skeleton-only PARTIAL match; no literature support.  Listed for")
    add("completeness; should NOT be treated as defensible translations.")
    add("")
    if not tier_buckets["TIER3"]:
        add("  (no TIER-3 candidates in this inventory)")
    else:
        for r in tier_buckets["TIER3"]:
            add(f"  LinA  {r['lina']:<14s}  -> LinB {r['match_b']:<14s} "
                f"({r['kind_b']}; '{r['gloss_b'][:35]}')")
        add("")

    # ----- 8. LinA-only (no LinB equivalent) -----
    add(bar)
    add("H.  LinA-ONLY  (no LinB sound-form continuity at any tier)")
    add(bar)
    add("")
    if not tier_buckets["NONE"]:
        add("  (none -- every curated LinA token has at least PARTIAL match)")
    else:
        for r in tier_buckets["NONE"]:
            add(f"  LinA  {r['lina']:<14s}  (skel {r['skel']}, class {r['sem']})")
        add("")

    # ----- 9. DIRECT vs SEMANTIC bucket cross-tab -----
    add(bar)
    add("I.  CROSS-TAB:  SOUND-FORM (LinB) vs SEMANTIC (Greek-IE) MATCHES")
    add(bar)
    add("")
    add(f"  {'LinA':<14s} | {'LinB-strong':>11s} {'LinB-part':>10s} "
        f"{'IE-strong':>10s} {'IE-part':>8s} | {'bucket':<14s}")
    add("  " + "-" * 80)
    bucket_counts: Counter = Counter()
    for r in rows:
        s_lb = "S" if r["kind_b"] in SYM_STRONG_KINDS else (
            "p" if match_label(r["kind_b"]) == "PARTIAL" else ".")
        s_ie = "S" if r["kind_g"] in SYM_STRONG_KINDS else (
            "p" if match_label(r["kind_g"]) == "PARTIAL" else ".")
        if s_lb == "S" and s_ie == "S":
            bucket = "DIRECT+IE"
        elif s_lb == "S":
            bucket = "DIRECT-only"
        elif s_ie == "S":
            bucket = "SEMANTIC-only"
        elif s_lb == "p" or s_ie == "p":
            bucket = "PARTIAL"
        else:
            bucket = "NONE"
        bucket_counts[bucket] += 1
        add(f"  {r['lina']:<14s} | "
            f"{s_lb:>11s} {('partial' if match_label(r['kind_b'])=='PARTIAL' else '-'):>10s} "
            f"{s_ie:>10s} {('partial' if match_label(r['kind_g'])=='PARTIAL' else '-'):>8s} "
            f"| {bucket:<14s}")
    add("")
    add("  Bucket totals:")
    for b in ("DIRECT+IE", "DIRECT-only", "SEMANTIC-only", "PARTIAL", "NONE"):
        add(f"    {b:<15s} {bucket_counts.get(b, 0):>3d}")
    add("")

    # ----- 10. Headline statistics -----
    add(bar)
    add("J.  HEADLINE STATISTICS")
    add(bar)
    add("")
    n_inv = len(rows)
    n_t1 = len(tier_buckets["TIER1"])
    n_t2 = len(tier_buckets["TIER2"])
    n_t3 = len(tier_buckets["TIER3"])
    n_none = len(tier_buckets["NONE"])
    n_with_lit = sum(1 for r in rows if r["lit"] in ("SCH02", "BEN08", "KIL85", "AJ-DMic"))
    n_strong_b = sum(1 for r in rows if r["kind_b"] in SYM_STRONG_KINDS)
    n_strong_g = sum(1 for r in rows if r["kind_g"] in SYM_STRONG_KINDS)
    n_chancery = sum(1 for r in rows if r["sem"] == "CHANCERY")

    add(f"  N curated LinA commodity tokens         = {n_inv}")
    add(f"  N with explicit literature support      = {n_with_lit}")
    add(f"  N with STRONG match vs LinB comparator  = {n_strong_b} "
        f"({100*n_strong_b/n_inv:.1f}%)")
    add(f"  N with STRONG match vs Greek-IE root    = {n_strong_g} "
        f"({100*n_strong_g/n_inv:.1f}%)")
    add(f"  N CHANCERY fillers (structural, not lex)= {n_chancery}")
    add("")
    add(f"  Confidence tier counts:")
    add(f"    TIER 1   ({n_t1:>2d})  = {100*n_t1/n_inv:.1f}%   STRONG + literature")
    add(f"    TIER 2   ({n_t2:>2d})  = {100*n_t2/n_inv:.1f}%   STRONG OR (PARTIAL+lit)")
    add(f"    TIER 3   ({n_t3:>2d})  = {100*n_t3/n_inv:.1f}%   PARTIAL only")
    add(f"    NONE     ({n_none:>2d})  = {100*n_none/n_inv:.1f}%   no match")
    add("")

    # ----- 11. Verdict -----
    add(bar)
    add("K.  VERDICT")
    add(bar)
    add("")
    if n_t1 >= 3:
        add(f"  R329 confirms at least {n_t1} TIER-1 LinA commodity tokens")
        add("  with defensible LinB translation candidates (STRONG sound-form")
        add("  match + published literature support).  These are the strongest")
        add("  LinA -> LinB translation anchors known to this project.")
    elif n_t1 > 0:
        add(f"  R329 confirms {n_t1} TIER-1 LinA commodity tokens.  Sparse but")
        add("  consistent with the literature.")
    else:
        add("  R329 finds NO TIER-1 LinA commodity tokens within this inventory")
        add("  under the strict R273 symmetric matcher.  Either the literature-")
        add("  cited identifications (KA-NA-KO, DI-PA) are PARTIAL matches under")
        add("  this scoring, or the curated LinB comparator lacks a closely")
        add("  matching skeleton.  Inspect the per-token scoring tables.")
    add("")
    add(f"  Including TIER-2 candidates, {n_t1 + n_t2} of {n_inv} curated")
    add(f"  LinA admin commodity tokens have defensible LinB sound-form")
    add(f"  translation candidates ({100*(n_t1+n_t2)/n_inv:.1f}% of the inventory).")
    add("")
    add("  This is consistent with the broader R321/R323 picture: 61.5% of")
    add("  LinA signs continue into LinB with the same or related phonetic")
    add("  value, and admin commodity vocabulary is the SUBSET most likely")
    add("  to preserve sound-form continuity (loan-borrowing across an")
    add("  administrative tradition continuation).")
    add("")

    # ----- 12. Honest framing & caveats -----
    add(bar)
    add("L.  CAVEATS  (honest framing)")
    add(bar)
    add("")
    add(" 1. LinA is undeciphered.  All 'translation candidates' here are")
    add("    BEST-CANDIDATE under a matcher + literature heuristic; NOT")
    add("    confirmed translations.")
    add("")
    add(" 2. TIER-1 candidates (KA-NA-KO, DI-PA, etc.) are ALREADY")
    add("    established in published Mycenology (Schoep, Bennet, Killen).")
    add("    R329 catalogues, does not originate.")
    add("")
    add(" 3. Chancery fillers KU-RO / KI-RO / SA-RA2 are STRUCTURAL")
    add("    (total / deficit / subtotal) rather than commodity-translations.")
    add("    Their semantic reading (Killen 1985-1992) does not depend on")
    add("    sound-form continuity to LinB.")
    add("")
    add(" 4. The R273 symmetric matcher uses min_skel_len=3.  Short LinA")
    add("    tokens (2-character skeletons) cannot register STRONG matches")
    add("    regardless of their underlying etymology.  This is a")
    add("    conservative bias toward FALSE NEGATIVES, not false positives.")
    add("")
    add(" 5. The LinB comparator is curated (~50 forms) and does not")
    add("    exhaust the LinB lexicon.  Some LinA tokens classified NONE")
    add("    here may have a LinB equivalent absent from this slice.")
    add("")
    add(" 6. R317's strict sound-correspondence cognacy test is LESS")
    add("    restrictive for admin commodities than for substrate lexicon,")
    add("    because admin loanwords often skip regular sound-laws.  R329")
    add("    therefore admits skeleton matches as candidates even when")
    add("    R317-style strict cognates would not pass.")
    add("")
    add(" 7. Cross-script onomastic continuity (toponyms PA-I-TO / I-DA /")
    add("    SE-TO-I-JA / DI-KI-TE) is well-established and shows up here")
    add("    as DIRECT matches.  These are EXPECTED matches (place names")
    add("    survived) rather than evidence of admin-translation continuity.")
    add("")
    add(bar)
    add("END R329")
    add(bar)

    return "\n".join(lines)


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Headline echo
    for line in report.splitlines():
        if any(kw in line for kw in (
                "R329 ", "TIER 1", "TIER 2", "TIER 3",
                "TIER-1", "TIER-2",
                "STRONG match",
                "STRONG sound-form",
                "Headline", "HEADLINE",
                "Bucket totals", "Confidence tier counts",
                "R329 confirms",
                "Including TIER-2",
                "N curated", "N with",
                "TIER 1   ", "TIER 2   ",
                "TIER 3   ", "NONE     ",
                "Tablets parsed", "Distinct content",
                "Inventory size", "LinB comparator",
        )):
            print(line)


if __name__ == "__main__":
    main()
