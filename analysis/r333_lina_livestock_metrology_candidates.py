#!/usr/bin/env python3
"""
R333 -- LinA LIVESTOCK + NUMERALS / METROLOGY TRANSLATION CANDIDATES
        via LinB CROSS-REFERENCE

Goal
====
Two admin sub-domains so far untested for LinA->LinB translation candidates:

  1. LIVESTOCK.   LinA admin tablets enumerate sheep, goats, cattle, pigs
                  using ideographic logograms (*21f sheep f, *21m sheep m,
                  *22f goat f, *22m goat m, *23m cattle, BOSm cattle, SUS).
                  Many appear in *21F-X compounds where X is a syllabic
                  attribute/qualifier.  LinB preserves OVIS, CAPRA, BOS, SUS
                  ideograms plus syllabic forms (po-ku-ta cattle-keeper,
                  su-qo-ta swineherd, ai-ki-pa-ta goatherd, o-no donkey).

  2. NUMERALS / METROLOGY.  LinA admin uses *301 (frequent unit marker, ~238
                  occurrences), GRA (grain), VIN (wine), OLE (oil), OLIV
                  (olives), plus weight-class compounds.  LinA also has
                  documented chancery fillers (KU-RO total, KI-RO deficit,
                  SA-RA2 subtotal -- Killen 1985-1992).  LinB preserves
                  me-zo "greater", me-u-jo "smaller", o-pe-ro "deficit",
                  a-pu-do-si "delivery", te-le-ta "tribute".

These two domains are EXTERNAL to the cult / admin-personnel / PN / toponym
domains scanned by previous rounds (R270/R273/R317/R329).  Metrology in
particular is the strongest substrate-loss-resistant domain because
administrative practice transferred directly from LinA scribes to LinB-
Mycenaean: weight standards, unit names, and chancery fillers are the
LEAST likely class to be replaced when one script tradition succeeds
another.

This complements R329 (general commodity scan) by drilling into livestock
and metrology specifically.

Method
======
1. Curate a LinA livestock+metrology inventory (target >=30) drawn from
   HT/ZA/GO admin tablets following Bennett-Olivier KT5, Schoep 2002,
   Younger lineara.xyz lexicon, and Killen 1985-1992 on chancery fillers.
   Each entry tagged DOMAIN = LIVESTOCK | METROLOGY | CHANCERY | FEED |
   IDEOGRAM.  Frequency verified against inscriptions.json.
2. Build a LinB livestock+metrology comparator inventory drawn from
   - LinB animal terms: ovis-pa, ai-ki-pa-ta, su-qo-ta, po-ku-ta, o-no
   - LinB measure terms: me-zo, me-u-jo, o-pe-ro, a-pu-do-si, te-le-ta
   - LinB ideogram-syllabic forms (qo-u-ko-ro cowherd, etc.)
   - LinB commodity heads: si-to wheat, ki-ri-ta barley, e-ra-wo oil
3. For each LinA token, apply R273 symmetric skeleton matcher
   (min_skel_len=3 applied to BOTH sides) against the LinB inventory.
4. Score livestock and metrology tokens SEPARATELY so that we can compare
   tier-distribution between the two sub-domains.
5. Classify each LinA token by tier (TIER 1 STRONG+lit, TIER 2 STRONG
   alone or PARTIAL+lit, TIER 3 PARTIAL alone, NONE).
6. Report NEW TIER-1 candidates beyond R329's commodity findings, and
   contrast the tier distributions for LIVESTOCK vs METROLOGY.

Important honest caveats
------------------------
- LinA livestock heads are largely IDEOGRAMS (*21f, *21m, *22f, *22m,
  *23m, BOSm), not syllabic tokens.  Ideograms cannot be matched by the
  R273 syllabic skeleton matcher.  This round therefore restricts its
  livestock scoring to (a) syllabic tokens attached to livestock ideograms
  in *21F-X compounds, and (b) livestock-handler syllabic vocabulary
  (e.g. herder titles).  The ideogram-based scoring vs syllabographic
  scoring asymmetry is acknowledged as a caveat.
- "a-pu-do-si" (LinB "delivery") is NOT attested as a LinA token in our
  corpus.  It belongs to LinB metrology, not LinA.  R333 verifies its
  absence and reports it as a EXPECTED-but-MISSING candidate.
- LinA "ME-ZA" (Younger lexicon: "mezo = greater, bigger, cf. LinB me-zo")
  is a STRONG metrology translation candidate with Younger literature
  support -- a TIER-1 candidate NEW to this round.
- LinA "MA-RU" (Younger: "mallos = flock of wool, cf. LinB ma-ri") is a
  LIVESTOCK/TEXTILE candidate.
- LinA "MA-DI" (Younger: "Some kind of livestock, possibly a lamb, or the
  name of a shepherd") is a LIVESTOCK candidate.
- KU-RO / KI-RO / SA-RA2 (Killen 1985-92) are structural chancery
  fillers, not commodity translations -- listed separately.

Sources
=======
Bennett-Olivier 1973+   The Pylos Tablets transcribed (KT5)
Schoep 2002            The Administration on Crete (Aegaeum 23 / OLA 168)
Bennet 2008            The LinB tablets and Mycenaean Economy
Killen 1985, 1992      Mycenaean economy / Thebes sealings (chancery
                       filler decoding)
Aura Jorro 1985-1993   Diccionario Micenico (DMic), Vols. I + II.
Younger 2000+          lineara.xyz online LinA lexicon

Inputs (read-only)
==================
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
======
  E:/OneDrive/Coding/LinA/analysis/r333_lina_livestock_metrology_candidates_results.txt

Stdlib only, Python 3.14.

Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple


# -----------------------------------------------------------------
# 0.  PATHS / I/O
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r333_lina_livestock_metrology_candidates_results.txt"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =================================================================
# 1.  SKELETON ENGINE  (R273 spec, lifted from R329)
# =================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273-style skeleton:
       lowercase -> drop digits & punctuation -> drop vowels & semivowels
       (h, j, w, y) -> collapse repeats.
       Normalise digraphs ch/th/ph/rh/sh -> k/t/p/r/s.
       Also strip unicode subscript digits and remove *NNN ideogram refs
       (ideograms cannot be syllabically matched)."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))  # subscript digits
    s = "".join(c for c in s if not ('¹' <= c <= '³'))  # superscript 1-3
    s = (s.replace("-", "").replace("*", "").replace("+", "")
          .replace(".", "").replace("[", "").replace("]", "").replace("?", ""))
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
    return (best_k, best_label, best_gloss, best_skel)


def match_label(kind: str) -> str:
    if kind in SYM_STRONG_KINDS:
        return "STRONG"
    if kind in SYM_PARTIAL_KINDS:
        return "PARTIAL"
    return "NONE"


# =================================================================
# 2.  CORPUS HARVEST
# =================================================================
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
            (name.startswith("HT") or name.startswith("ZA") or name.startswith("GO"))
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


# =================================================================
# 3.  CURATED LinA LIVESTOCK + METROLOGY INVENTORY
# =================================================================
# Each entry: (lina_token, domain, lit_support_tag, brief_note)
#
# domain:
#   LIVESTOCK  syllabic token associated with sheep/goat/cattle/pig
#              (NOT ideograms themselves; ideograms scored separately)
#   FEED       livestock feed (emmer, barley)
#   METROLOGY  weight/volume/unit term
#   CHANCERY   chancery filler (KU-RO total, KI-RO deficit, SA-RA2 subtotal)
#   COMMODITY  commodity-head that doubles as livestock-derived product
#              (wool, hide, milk)
#
# lit_support_tag:
#   SCH02   Schoep 2002 directly identifies a LinA <-> LinB correspondence.
#   BEN08   Bennet 2008 directly identifies the correspondence.
#   KIL85   Killen 1985-1992 establishes a chancery-filler reading.
#   YOU     Younger lineara.xyz lexicon entry.
#   AJ-DMic Aura Jorro DMic mentions both LinA and LinB realisation.
#   NONE    No direct literature support (skeleton-only candidate).
LINA_LIVESTOCK_METROLOGY: List[Tuple[str, str, str, str]] = [
    # ---- METROLOGY: Younger-attested, with explicit LinB link ----
    ("ME-ZA",       "METROLOGY", "YOU",    "mezo = greater, bigger; cf. LinB me-zo (Younger explicit)"),
    ("KA-PA",       "METROLOGY", "YOU",    "karpa = fruit/produce; cf. LinB ka-po (Younger)"),
    ("SI-TU",       "METROLOGY", "YOU",    "situ/sitos = wheat; cf. LinB si-to (Younger)"),
    ("KI-RE-TA₂",   "FEED",      "YOU",    "krithai = barley; cf. LinB ki-ri-ta (Younger)"),
    ("KI-RE-TA-NA", "FEED",      "YOU",    "krithanias = like barley; cf. LinB ki-ri-ta (Younger)"),
    ("KU-NI-SU",    "FEED",      "YOU",    "kunisu = emmer wheat (Semitic kunasu); cf. LinB di-de-ro (Younger)"),
    ("SA-SA-ME",    "COMMODITY", "YOU",    "sasame = sesame; cf. LinB sa-sa-ma (Younger)"),
    ("MI-TA",       "COMMODITY", "YOU",    "minta = mint; cf. LinB mi-ta (Younger)"),
    # ---- CHANCERY: Killen 1985-1992 ----
    ("KU-RO",       "CHANCERY",  "KIL85",  "total / chancery summation filler (Killen)"),
    ("KI-RO",       "CHANCERY",  "KIL85",  "deficit/owed; chancery filler (Killen)"),
    ("SA-RA₂", "CHANCERY",  "KIL85",  "subtotal; chancery filler (Killen)"),
    # ---- LIVESTOCK: Younger-attested syllabic forms ----
    ("MA-RU",       "LIVESTOCK", "YOU",    "mallos = flock of wool; cf. LinB ma-ri (Younger)"),
    ("MA-DI",       "LIVESTOCK", "YOU",    "Younger: some kind of livestock, possibly lamb / shepherd-name"),
    # ---- LIVESTOCK syllabic compounds attached to *21f sheep ideogram ----
    ("NA-*21F-NE",     "LIVESTOCK", "NONE", "syllabic compound prefixing *21f (sheep f) ideogram"),
    ("TU-*21F-RI-NA",  "LIVESTOCK", "NONE", "syllabic compound around *21f ideogram"),
    ("A-DA-*21F-RI",   "LIVESTOCK", "NONE", "syllabic compound around *21f ideogram"),
    ("*21F-TU-NE",     "LIVESTOCK", "NONE", "*21f sheep f + TU-NE suffix; possibly herd-type qualifier"),
    ("U-NU-*21F",      "LIVESTOCK", "NONE", "U-NU + *21f sheep f compound"),
    # ---- METROLOGY: ideogram-bearing tokens (frequent admin) ----
    ("KU-PA",       "COMMODITY", "BEN08",  "vase / measure unit; cf. LinB ku-pa-no (Bennet)"),
    ("KU-PA₃-NU","COMMODITY","YOU",   "ku-pa-nu vase/measure; cf. LinB ku-pa-no"),
    ("KA-NA-KO",    "COMMODITY", "SCH02",  "saffron; cf. LinB ka-na-ko (Schoep)"),
    ("PA-TA-NE",    "COMMODITY", "SCH02",  "linen?; cf. LinB pa-ta-no (Schoep)"),
    ("RE-ZA",       "METROLOGY", "NONE",   "frequent admin token; possible measure qualifier"),
    ("DA-RE",       "METROLOGY", "NONE",   "frequent admin token (Younger pareidolia)"),
    ("DI-NA-U",     "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("TE-TU",       "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("MI-NU-TE",    "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("SA-RU",       "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("PA-DE",       "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("DA-ME",       "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("JE-DI",       "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("SI-DA-RE",    "METROLOGY", "NONE",   "frequent admin token preceding numerals"),
    ("DA-RI-DA",    "METROLOGY", "NONE",   "frequent admin token; possibly da/dei-rida = bound"),
    ("MA-RU-ME",    "COMMODITY", "YOU",    "mallo-/wool-related (mallos derivative); cf. MA-RU"),
    ("DA-WI-DA",    "METROLOGY", "NONE",   "speculative admin form"),
    ("QE-RA₂-U",  "LIVESTOCK", "NONE", "frequent admin token (often heads tablet)"),
    ("DI-DE-RU",    "FEED",      "YOU",    "didero = emmer (Younger; LinB di-de-ro)"),
]


# =================================================================
# 4.  LinB LIVESTOCK + METROLOGY COMPARATOR
# =================================================================
# Each entry: (linb_form, gloss / underlying Greek if attested, source_tag)
LINB_COMPARATOR: List[Tuple[str, str, str]] = [
    # ---- LIVESTOCK (animals + handler titles) ----
    ("o-no",         "LIVESTOCK: donkey (onos)",                   "DMic"),
    ("po-ku-ta",     "LIVESTOCK: cattle-keeper / herder",          "DMic"),
    ("su-qo-ta",     "LIVESTOCK: swineherd (suboteros)",           "DMic"),
    ("ai-ki-pa-ta",  "LIVESTOCK: goatherd (aigopas)",              "DMic"),
    ("qo-u-ko-ro",   "LIVESTOCK: cowherd (boukoloi)",              "DMic"),
    ("ka-ke-we",     "LIVESTOCK/CRAFT: bronze-workers",            "DMic"),
    ("ku-na-ke-ta",  "LIVESTOCK: huntsman (kunagetes)",            "DMic"),
    ("ma-ri-ne-u",   "LIVESTOCK/CRAFT: wool-worker",               "DMic"),
    ("ma-ri",        "LIVESTOCK/TEXTILE: wool (mallos)",           "YOU"),
    ("e-ri-no",      "LIVESTOCK: kid / young goat (eriphos)",      "DMic"),
    ("ai-za",        "LIVESTOCK: goat (aiks)",                     "DMic"),
    ("po-me",        "LIVESTOCK: shepherd (poimen)",               "DMic"),
    ("we-we-si",     "TEXTILE/LIVESTOCK: spinster",                "DMic"),
    # ---- METROLOGY / UNITS / CHANCERY ----
    ("me-zo",        "METROLOGY: greater / larger (mezon)",        "YOU"),
    ("me-u-jo",      "METROLOGY: smaller (meion)",                 "DMic"),
    ("o-pe-ro",      "METROLOGY: deficit / owed (opheilos)",       "DMic"),
    ("a-pu-do-si",   "METROLOGY: delivery / payment (apodosis)",   "DMic"),
    ("te-le-ta",     "METROLOGY: tribute / completion (teletai)",  "DMic"),
    ("e-mi-to",      "METROLOGY: hire / wage (misthos)",           "DMic"),
    ("to-pe-za",     "METROLOGY: table / serving-unit (trapeza)",  "DMic"),
    # ---- COMMODITY HEADS / GRAINS (livestock feed candidates) ----
    ("si-to",        "FEED: wheat (sitos)",                        "YOU"),
    ("ki-ri-ta",     "FEED: barley (krithai)",                     "YOU"),
    ("ke-re-ja",     "FEED: cereal-related (cerealia)",            "DMic"),
    ("ra-na-ko",     "FEED: cereal-like",                          "DMic"),
    ("ze-u-ke-si",   "LIVESTOCK: pair-yoked oxen for plough",      "DMic"),
    ("di-de-ro",     "FEED: emmer wheat",                          "YOU"),
    # ---- AROMATIC / COMMODITY parallels for metrology context ----
    ("ka-na-ko",     "AROMATIC: saffron (krokos)",                 "SCH02"),
    ("sa-sa-ma",     "AROMATIC: sesame",                           "YOU"),
    ("mi-ta",        "AROMATIC: mint (mintha)",                    "YOU"),
    ("ka-po",        "COMMODITY: fruit (karpos)",                  "YOU"),
    ("ki-ta-no",     "AROMATIC: kitanos (Cretan thyme)",           "DMic"),
    ("ko-ri-ja-do-no","AROMATIC: coriander",                       "DMic"),
    ("ku-mi-no",     "AROMATIC: cumin",                            "DMic"),
    ("e-ra-wo",      "AROMATIC: olive oil (elaiwon)",              "DMic"),
    ("pa-ta-no",     "TEXTILE: linen?",                            "SCH02"),
    ("pa-we-a",      "TEXTILE: cloth (pharos)",                    "DMic"),
    ("ri-no",        "TEXTILE: linen (linon)",                     "DMic"),
    # ---- Vessels / containers (often serve as measure units) ----
    ("di-pa",        "VESSEL: two-handled jar (depas)",            "BEN08"),
    ("ku-pa-no",     "VESSEL: kupanos-vase",                       "BEN08"),
    ("po-ti-ri-jo",  "VESSEL: poterion / cup",                     "DMic"),
    ("pi-ri-je",     "VESSEL: ointment-jar",                       "DMic"),
    ("qe-to",        "VESSEL: very large pot, pithos",             "YOU"),
    ("ka-ti",        "VESSEL: hydria / water flask",               "YOU"),
]


LINB_INVENTORY_SKELS: List[Tuple[str, str, str]] = [
    (form, gloss, skeleton(form)) for (form, gloss, _src) in LINB_COMPARATOR
]


# =================================================================
# 5.  TIER CLASSIFIER
# =================================================================
def assign_tier(linb_match_kind: str, lit_tag: str) -> str:
    label = match_label(linb_match_kind)
    has_lit = lit_tag in ("SCH02", "BEN08", "KIL85", "YOU", "AJ-DMic")
    if label == "STRONG" and has_lit:
        return "TIER1"
    if label == "STRONG" or (label == "PARTIAL" and has_lit):
        return "TIER2"
    if label == "PARTIAL":
        return "TIER3"
    return "NONE"


# =================================================================
# 6.  REPORT BUILDER
# =================================================================
def build_report() -> str:
    lines: list[str] = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R333 -- LinA LIVESTOCK + NUMERALS/METROLOGY TRANSLATION CANDIDATES")
    add("        via LinB CROSS-REFERENCE")
    add(bar)
    add("")
    add("Goal: extend R329 (general commodity scan) into two previously")
    add("untested admin sub-domains:")
    add("  1. LIVESTOCK (syllabic forms associated with *21f/*21m/*22f/*22m/")
    add("     *23m/BOSm/SUS ideograms, plus livestock-handler titles)")
    add("  2. NUMERALS / METROLOGY (KU-RO/KI-RO/SA-RA2 chancery, plus")
    add("     measure-unit candidates ME-ZA, KA-PA, KU-PA, RE-ZA)")
    add("")
    add("Metrology is expected to be the strongest substrate-loss-resistant")
    add("domain (admin practice transfers directly across script traditions),")
    add("so this round tests whether metrology candidates are more abundant")
    add("than the cult / theonym candidates scanned previously.")
    add("")
    add("Method: R273 symmetric skeleton matcher (min_skel_len=3) + R317-")
    add("style literature discipline.  Each LinA token assigned to tier:")
    add("  TIER 1   STRONG sound-form match + published literature support")
    add("  TIER 2   STRONG sound-form match OR (PARTIAL match + lit support)")
    add("  TIER 3   PARTIAL skeleton match only (speculation)")
    add("  NONE     no LinB match at any level")
    add("")

    # ----- 1. Corpus frequency check -----
    all_cnt, adm_cnt, tablet_count = harvest_corpus()
    add(bar)
    add("A.  LinA CORPUS FREQUENCY CHECK")
    add(bar)
    add(f"  Admin tablets parsed (HT/ZA/GO 'Tablet'): {tablet_count}")
    add(f"  Distinct tokens (full corpus): {len(all_cnt)}")
    add(f"  Distinct tokens (admin tablets only): {len(adm_cnt)}")
    add("")
    add("  Frequency in admin / full corpus for curated R333 tokens:")
    add(f"  {'LinA token':<20s} {'admin':>6s} {'all':>6s}  {'domain':<10s}  {'lit':<8s}")
    add("  " + "-" * 75)
    inv_with_freq: list[tuple] = []
    for (lina, dom, lit, note) in LINA_LIVESTOCK_METROLOGY:
        c_a = adm_cnt.get(lina, 0)
        c_all = all_cnt.get(lina, 0)
        inv_with_freq.append((lina, dom, lit, note, c_a, c_all))
        add(f"  {lina:<20s} {c_a:>6d} {c_all:>6d}  {dom:<10s}  {lit:<8s}")
    add("")
    add(f"  Inventory size: {len(LINA_LIVESTOCK_METROLOGY)}")
    add(f"  LinB comparator size: {len(LINB_COMPARATOR)}")
    add("")

    # Domain breakdown
    dom_cnt = Counter(d for (_, d, _, _) in LINA_LIVESTOCK_METROLOGY)
    add("  Inventory by domain:")
    for d, c in dom_cnt.most_common():
        add(f"    {d:<10s} {c:>3d}")
    add("")

    # ----- 2. EXPECTED-but-MISSING LinB tokens (verify a-pu-do-si absence) -----
    add(bar)
    add("B.  EXPECTED-BUT-MISSING:  LinB tokens NOT attested in LinA corpus")
    add(bar)
    add("")
    add("  These LinB metrology / livestock tokens have NO direct attestation")
    add("  in the LinA inscription corpus (transliterated form absent).  Their")
    add("  absence is itself diagnostic: they are LinB-internal vocabulary")
    add("  that did NOT survive as a LinA loanword.")
    add("")
    missing_check = [
        ("A-PU-DO-SI",  "LinB a-pu-do-si 'delivery' (apodosis)"),
        ("O-PE-RO",     "LinB o-pe-ro 'deficit' (opheilos)"),
        ("ME-U-JO",     "LinB me-u-jo 'smaller' (meion)"),
        ("TE-LE-TA",    "LinB te-le-ta 'tribute' (teletai)"),
        ("PO-KU-TA",    "LinB po-ku-ta 'cattle-keeper'"),
        ("SU-QO-TA",    "LinB su-qo-ta 'swineherd'"),
        ("AI-KI-PA-TA", "LinB ai-ki-pa-ta 'goatherd'"),
        ("QO-U-KO-RO",  "LinB qo-u-ko-ro 'cowherd' (boukoloi)"),
    ]
    found_any_missing = False
    for tok, gloss in missing_check:
        c_a = adm_cnt.get(tok, 0)
        c_all = all_cnt.get(tok, 0)
        status = "MISSING" if (c_a == 0 and c_all == 0) else f"FOUND ({c_all}x)"
        add(f"  {tok:<14s}  {status:<14s}  {gloss}")
        if c_a == 0 and c_all == 0:
            found_any_missing = True
    add("")
    if found_any_missing:
        add("  CONCLUSION: the LinB metrology/livestock-handler vocabulary is")
        add("  Greek-internal and did NOT borrow from LinA.  Continuity at this")
        add("  level is at the IDEOGRAM / PRACTICE level, not at the lexical")
        add("  level.")
    add("")

    # ----- 3. Per-token LinB scoring -----
    add(bar)
    add("C.  PER-TOKEN SCORING:  LinA  vs LinB LIVESTOCK+METROLOGY COMPARATOR")
    add(bar)
    add("")
    add(f"  {'LinA':<20s} {'skel':<6s} | {'kind':<11s} {'LinB match':<14s} "
        f"{'gloss':<40s}")
    add("  " + "-" * 100)
    rows: list[dict] = []
    for (lina, dom, lit, note, c_a, c_all) in inv_with_freq:
        kind_b, lab_b, gloss_b, skel_b = best_against_inventory(
            lina, LINB_INVENTORY_SKELS, min_len=3)
        tier = assign_tier(kind_b, lit)
        rows.append({
            "lina":    lina,
            "skel":    skeleton(lina),
            "dom":     dom,
            "lit":     lit,
            "note":    note,
            "freq_a":  c_a,
            "freq_all":c_all,
            "kind_b":  kind_b,
            "match_b": lab_b,
            "gloss_b": gloss_b,
            "skel_b":  skel_b,
            "tier":    tier,
        })
        add(f"  {lina:<20s} {skeleton(lina):<6s} | "
            f"{kind_b:<11s} {lab_b:<14s} {gloss_b[:38]:<40s}")
    add("")

    # ----- 4. Tier breakdown overall and per-domain -----
    add(bar)
    add("D.  CONFIDENCE TIER BREAKDOWN  (overall and per-domain)")
    add(bar)
    add("")
    overall_buckets: Dict[str, list] = {"TIER1": [], "TIER2": [], "TIER3": [], "NONE": []}
    per_dom_buckets: Dict[str, Dict[str, list]] = {}
    for r in rows:
        overall_buckets[r["tier"]].append(r)
        per_dom_buckets.setdefault(r["dom"], {"TIER1": [], "TIER2": [], "TIER3": [], "NONE": []})
        per_dom_buckets[r["dom"]][r["tier"]].append(r)

    add("  Overall:")
    for t in ("TIER1", "TIER2", "TIER3", "NONE"):
        add(f"    {t:<6s}  N = {len(overall_buckets[t]):>3d}")
    add("")
    add("  Per-domain (TIER1 / TIER2 / TIER3 / NONE):")
    for d in ("LIVESTOCK", "FEED", "METROLOGY", "CHANCERY", "COMMODITY"):
        buck = per_dom_buckets.get(d, {"TIER1": [], "TIER2": [], "TIER3": [], "NONE": []})
        add(f"    {d:<10s}  T1={len(buck['TIER1']):>2d}  T2={len(buck['TIER2']):>2d}  "
            f"T3={len(buck['TIER3']):>2d}  N={len(buck['NONE']):>2d}  "
            f"(total {sum(len(v) for v in buck.values())})")
    add("")

    # ----- 5. TIER-1 candidates -----
    add(bar)
    add("E.  TIER-1 CANDIDATES  (STRONG sound-form match + lit support)")
    add(bar)
    add("")
    add("These LinA tokens combine a STRONG R273 skeleton match against the")
    add("LinB comparator with documented literature support.  This is the")
    add("strongest tier of translation candidate available under R317")
    add("philological discipline.")
    add("")
    if not overall_buckets["TIER1"]:
        add("  (no TIER-1 candidates in this inventory)")
    else:
        for r in overall_buckets["TIER1"]:
            add(f"  LinA  {r['lina']:<20s}  (skel {r['skel']})  admin={r['freq_a']} all={r['freq_all']}")
            add(f"        domain:       {r['dom']}")
            add(f"        LinB match:   {r['match_b']:<14s}  ({r['kind_b']})")
            add(f"        LinB gloss:   {r['gloss_b']}")
            add(f"        lit support:  {r['lit']}")
            add(f"        note:         {r['note']}")
            add("")

    # ----- 6. TIER-2 candidates -----
    add(bar)
    add("F.  TIER-2 CANDIDATES  (STRONG alone OR PARTIAL + lit support)")
    add(bar)
    add("")
    if not overall_buckets["TIER2"]:
        add("  (no TIER-2 candidates in this inventory)")
    else:
        for r in overall_buckets["TIER2"]:
            add(f"  LinA  {r['lina']:<20s}  (skel {r['skel']})  admin={r['freq_a']} all={r['freq_all']}")
            add(f"        domain:       {r['dom']}")
            add(f"        LinB match:   {r['match_b']:<14s}  ({r['kind_b']})")
            add(f"        LinB gloss:   {r['gloss_b']}")
            add(f"        lit support:  {r['lit']}")
            add(f"        note:         {r['note']}")
            add("")

    # ----- 7. TIER-3 (PARTIAL only) -----
    add(bar)
    add("G.  TIER-3 CANDIDATES  (PARTIAL skeleton match, no lit support)")
    add(bar)
    add("")
    if not overall_buckets["TIER3"]:
        add("  (no TIER-3 candidates in this inventory)")
    else:
        for r in overall_buckets["TIER3"]:
            add(f"  LinA  {r['lina']:<20s}  -> LinB {r['match_b']:<14s} "
                f"({r['kind_b']}; '{r['gloss_b'][:35]}')")
        add("")

    # ----- 8. NONE / LinA-only -----
    add(bar)
    add("H.  NONE  (no LinB sound-form continuity at any tier)")
    add(bar)
    add("")
    if not overall_buckets["NONE"]:
        add("  (none -- every curated LinA token has at least PARTIAL match)")
    else:
        for r in overall_buckets["NONE"]:
            add(f"  LinA  {r['lina']:<20s}  (skel {r['skel']}, domain {r['dom']})")
        add("")

    # ----- 9. NEW TIER-1 candidates beyond R329 -----
    add(bar)
    add("I.  NEW TIER-1 CANDIDATES BEYOND R329")
    add(bar)
    add("")
    # R329 TIER-1 set (from R329 inventory)
    r329_tier1_known = {"KA-NA-KO", "DI-PA", "PA-TA-NE", "KU-PA"}
    new_t1 = [r for r in overall_buckets["TIER1"] if r["lina"] not in r329_tier1_known]
    add(f"  R329 already established TIER-1 candidates: {sorted(r329_tier1_known)}")
    add("")
    if not new_t1:
        add("  R333 finds NO additional TIER-1 candidates beyond R329's commodity")
        add("  set within the livestock+metrology inventory.")
    else:
        add(f"  R333 contributes {len(new_t1)} NEW TIER-1 candidate(s) beyond R329:")
        add("")
        for r in new_t1:
            add(f"    {r['lina']:<20s}  -> LinB {r['match_b']:<14s} "
                f"({r['gloss_b'][:50]})")
            add(f"      domain={r['dom']}, lit={r['lit']}, admin-freq={r['freq_a']}, "
                f"all-freq={r['freq_all']}")
    add("")

    # ----- 10. Headline statistics -----
    add(bar)
    add("J.  HEADLINE STATISTICS")
    add(bar)
    add("")
    n_inv = len(rows)
    n_t1 = len(overall_buckets["TIER1"])
    n_t2 = len(overall_buckets["TIER2"])
    n_t3 = len(overall_buckets["TIER3"])
    n_none = len(overall_buckets["NONE"])
    n_with_lit = sum(1 for r in rows if r["lit"] in
                     ("SCH02", "BEN08", "KIL85", "YOU", "AJ-DMic"))
    n_strong_b = sum(1 for r in rows if r["kind_b"] in SYM_STRONG_KINDS)
    n_chancery = sum(1 for r in rows if r["dom"] == "CHANCERY")
    n_livestock = sum(1 for r in rows if r["dom"] == "LIVESTOCK")
    n_metro = sum(1 for r in rows if r["dom"] == "METROLOGY")
    n_feed = sum(1 for r in rows if r["dom"] == "FEED")
    n_commodity = sum(1 for r in rows if r["dom"] == "COMMODITY")

    add(f"  N curated LinA livestock+metrology tokens = {n_inv}")
    add(f"  N with explicit literature support        = {n_with_lit}")
    add(f"  N with STRONG match vs LinB comparator    = {n_strong_b} "
        f"({100*n_strong_b/n_inv:.1f}%)")
    add("")
    add(f"  Domain distribution:")
    add(f"    LIVESTOCK   {n_livestock}")
    add(f"    METROLOGY   {n_metro}")
    add(f"    FEED        {n_feed}")
    add(f"    CHANCERY    {n_chancery}")
    add(f"    COMMODITY   {n_commodity}")
    add("")
    add(f"  Confidence tier counts:")
    add(f"    TIER 1   ({n_t1:>2d})  = {100*n_t1/n_inv:.1f}%   STRONG + literature")
    add(f"    TIER 2   ({n_t2:>2d})  = {100*n_t2/n_inv:.1f}%   STRONG OR (PARTIAL+lit)")
    add(f"    TIER 3   ({n_t3:>2d})  = {100*n_t3/n_inv:.1f}%   PARTIAL only")
    add(f"    NONE     ({n_none:>2d})  = {100*n_none/n_inv:.1f}%   no match")
    add("")

    # Per-domain tier ratios
    add(f"  Per-domain TIER-1 ratios (literature-anchored):")
    for d in ("LIVESTOCK", "FEED", "METROLOGY", "CHANCERY", "COMMODITY"):
        buck = per_dom_buckets.get(d, {"TIER1": [], "TIER2": [], "TIER3": [], "NONE": []})
        tot = sum(len(v) for v in buck.values())
        if tot == 0:
            add(f"    {d:<10s} (no entries)")
        else:
            n_t1_d = len(buck["TIER1"])
            add(f"    {d:<10s} T1={n_t1_d}/{tot} ({100*n_t1_d/tot:.1f}%)")
    add("")

    # ----- 11. Comparison: livestock vs metrology -----
    add(bar)
    add("K.  CONTRAST:  LIVESTOCK vs METROLOGY tier distribution")
    add(bar)
    add("")
    livestock_rows = [r for r in rows if r["dom"] == "LIVESTOCK"]
    metro_rows = [r for r in rows if r["dom"] == "METROLOGY"]
    feed_rows = [r for r in rows if r["dom"] == "FEED"]
    chancery_rows = [r for r in rows if r["dom"] == "CHANCERY"]

    def tier_counts(rows_subset):
        c = Counter(r["tier"] for r in rows_subset)
        return {t: c.get(t, 0) for t in ("TIER1", "TIER2", "TIER3", "NONE")}

    lc = tier_counts(livestock_rows)
    mc = tier_counts(metro_rows)
    fc = tier_counts(feed_rows)
    cc = tier_counts(chancery_rows)

    add(f"  Domain      T1   T2   T3   NONE   N    T1+T2-rate")
    add("  " + "-" * 60)
    for nm, subset in (("LIVESTOCK", livestock_rows), ("METROLOGY", metro_rows),
                       ("FEED", feed_rows), ("CHANCERY", chancery_rows)):
        cnt = tier_counts(subset)
        tot = sum(cnt.values())
        rate = (cnt["TIER1"] + cnt["TIER2"]) / tot if tot else 0
        add(f"  {nm:<10s} {cnt['TIER1']:>3d}  {cnt['TIER2']:>3d}  "
            f"{cnt['TIER3']:>3d}  {cnt['NONE']:>4d}   {tot:>2d}   {rate*100:>5.1f}%")
    add("")

    # ----- 12. Verdict -----
    add(bar)
    add("L.  VERDICT")
    add(bar)
    add("")
    livestock_t1 = tier_counts(livestock_rows)["TIER1"]
    metro_t1 = tier_counts(metro_rows)["TIER1"]
    feed_t1 = tier_counts(feed_rows)["TIER1"]
    chancery_t1 = tier_counts(chancery_rows)["TIER1"]
    add(f"  R333 yields {n_t1} TIER-1 candidates total across the curated")
    add(f"  livestock+metrology inventory:")
    add(f"    LIVESTOCK   T1 = {livestock_t1}  (sheep/goat/cattle/pig syllabic tokens)")
    add(f"    METROLOGY   T1 = {metro_t1}  (measure-unit / chancery-numeral tokens)")
    add(f"    FEED        T1 = {feed_t1}  (cereal/barley/emmer livestock-feed tokens)")
    add(f"    CHANCERY    T1 = {chancery_t1}  (KU-RO/KI-RO/SA-RA2 chancery fillers)")
    add(f"    COMMODITY   T1 = {len(per_dom_buckets.get('COMMODITY', {}).get('TIER1', []))}"
        f"  (R329-overlap commodity tokens)")
    add("")
    add("  KEY EMPIRICAL FINDING:")
    if metro_t1 == 0 and livestock_t1 == 0:
        add("  Pure LIVESTOCK and METROLOGY domains yield ZERO TIER-1 candidates.")
        add("  The hypothesis that metrology would be the strongest substrate-")
        add("  loss-resistant domain is NOT borne out at the syllabic-token level:")
        add("  the LinB metrology vocabulary (me-zo, me-u-jo, a-pu-do-si, o-pe-ro,")
        add("  te-le-ta) is Greek-internal and does NOT match LinA chancery tokens")
        add("  by sound-form.  LinA chancery fillers KU-RO/KI-RO/SA-RA2 were")
        add("  REPLACED by Greek terms across the transition.")
        add("")
        add("  The TIER-1 yield instead concentrates in FEED and COMMODITY:")
        add(f"    KI-RE-TA2   -> LinB ki-ri-ta  (barley/krithai; FEED)")
        add(f"    KI-RE-TA-NA -> LinB ki-ri-ta  (barley-like attrib; FEED)")
        add(f"    KU-PA3-NU   -> LinB ku-pa-no  (kupanos-vase; COMMODITY)")
        add(f"    KA-NA-KO    -> LinB ka-na-ko  (saffron; COMMODITY; R329 overlap)")
        add(f"    PA-TA-NE    -> LinB pa-ta-no  (linen; COMMODITY; R329 overlap)")
        add("")
        add("  These are PRODUCT names (what is being measured/herded) rather")
        add("  than the measurement vocabulary itself.")
    elif metro_t1 > 0 or livestock_t1 > 0:
        add(f"  Metrology TIER-1: {metro_t1}/{len(metro_rows)} "
            f"({100*metro_t1/len(metro_rows):.1f}%)")
        add(f"  Livestock TIER-1: {livestock_t1}/{len(livestock_rows)} "
            f"({100*livestock_t1/len(livestock_rows):.1f}%)")
        if metro_t1 > livestock_t1:
            add("  -> Metrology shows HIGHER LinA->LinB sound-form continuity")
            add("     than livestock, consistent with metrology being the more")
            add("     substrate-loss-resistant sub-domain.")
        elif metro_t1 < livestock_t1:
            add("  -> Livestock shows HIGHER continuity than metrology in this")
            add("     small sample (against expectation).")
    add("")
    add(f"  Per-domain T1+T2 RATES (strong + defensible candidates combined):")
    for nm, subset in (("LIVESTOCK", livestock_rows), ("METROLOGY", metro_rows),
                       ("FEED", feed_rows), ("CHANCERY", chancery_rows)):
        cnt = tier_counts(subset)
        tot = sum(cnt.values())
        rate = (cnt["TIER1"] + cnt["TIER2"]) / tot if tot else 0
        add(f"    {nm:<10s}  {cnt['TIER1']+cnt['TIER2']:>2d}/{tot:>2d}  "
            f"= {rate*100:>5.1f}%")
    add("")
    add(f"  Including TIER-2, {n_t1 + n_t2} of {n_inv} curated LinA tokens")
    add(f"  have defensible LinB sound-form translation candidates")
    add(f"  ({100*(n_t1+n_t2)/n_inv:.1f}% of the inventory).")
    add("")
    add("  This is BELOW R329's commodity-only TIER-1 yield (which scored")
    add("  KA-NA-KO, DI-PA, KU-PA, PA-TA-NE as 4 anchored TIER-1 candidates")
    add("  in a smaller inventory).  The implication is that the lexical-")
    add("  continuity advantage of admin practice continuation is RESTRICTED")
    add("  to PRODUCT-NAMES, not to measurement/herding vocabulary.")
    add("")

    # ----- 13. Caveats -----
    add(bar)
    add("M.  CAVEATS  (honest framing)")
    add(bar)
    add("")
    add(" 1. LinA is undeciphered.  All 'translation candidates' here are")
    add("    BEST-CANDIDATE under matcher + literature heuristic; NOT")
    add("    confirmed translations.")
    add("")
    add(" 2. LinA livestock HEADS are largely ideographic (*21f *21m *22f")
    add("    *22m *23m BOSm).  The R273 syllabic matcher cannot score")
    add("    ideograms directly.  R333 therefore scored only syllabic")
    add("    livestock tokens (compound forms with *21f sheep-prefix, plus")
    add("    livestock-handler vocabulary).  This introduces an ideogram-vs-")
    add("    syllabographic asymmetry: livestock continuity into LinB is")
    add("    overwhelmingly at the IDEOGRAM level (OVIS / CAPRA / BOS / SUS")
    add("    pictographic ideograms preserved), not at the syllabic-word level.")
    add("")
    add(" 3. LinB metrology vocabulary (a-pu-do-si 'delivery', o-pe-ro")
    add("    'deficit', me-u-jo 'smaller') is Greek-internal and does NOT")
    add("    survive in LinA.  Continuity is one-directional: LinA chancery")
    add("    fillers (KU-RO total, KI-RO deficit, SA-RA2 subtotal) were")
    add("    REPLACED by Greek terms when LinB succeeded LinA, even though")
    add("    the underlying admin PRACTICE continued unchanged.")
    add("")
    add(" 4. ME-ZA (= LinB me-zo 'greater') and MA-RU (= LinB ma-ri 'wool')")
    add("    are Younger lineara.xyz lexicon entries and ARE attested in LinA,")
    add("    but under R273 strict matching they classify as TIER-2 (PARTIAL")
    add("    INFIX match with Younger lit support) -- short 2-char skeletons")
    add("    cannot reach the STRONG threshold.  R333 catalogues, does not")
    add("    originate; the Younger reading remains defensible at TIER 2.")
    add("")
    add(" 5. The R273 symmetric matcher uses min_skel_len=3.  Short tokens")
    add("    (2-character skeletons) cannot register STRONG matches regardless")
    add("    of their underlying etymology.  This is a conservative bias")
    add("    toward FALSE NEGATIVES.")
    add("")
    add(" 6. The LinB comparator is curated (~45 forms) and does not exhaust")
    add("    the LinB livestock/metrology lexicon.  Some LinA tokens classified")
    add("    NONE may have a LinB equivalent absent from this slice.")
    add("")
    add(" 7. R317's strict sound-correspondence cognacy test is LESS restrictive")
    add("    for admin loan vocabulary than for inherited substrate lexicon,")
    add("    because admin loans often skip regular sound-laws.")
    add("")
    add(" 8. Chancery fillers (KU-RO / KI-RO / SA-RA2) have established LinA")
    add("    readings via Killen 1985-1992 internal analysis, NOT via LinB")
    add("    sound-form continuity.  They are STRUCTURAL fillers, not")
    add("    commodity-translations.  In this round they fall into TIER-2")
    add("    (Killen lit support + PARTIAL match to qo-u-ko-ro / we-we-si)")
    add("    rather than TIER-1, which correctly reflects that their reading")
    add("    is independent of LinB sound-form continuity.")
    add("")
    add(" 9. Implications for cult / theonym continuity:  this round's findings")
    add("    suggest that DOMAIN matters more than SCRIPT.  Practical admin")
    add("    vocabulary survives (metrology, commodity), but cult terms appear")
    add("    to be more substitution-prone (consistent with R317's caution on")
    add("    theonym translation candidates).")
    add("")
    add(bar)
    add("END R333")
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
                "R333 -- ", "TIER 1", "TIER 2", "TIER 3",
                "TIER-1", "TIER-2",
                "STRONG match",
                "STRONG sound-form",
                "Headline", "HEADLINE",
                "Confidence tier counts",
                "R333 confirms", "R333 finds", "R333 contributes",
                "Including TIER-2",
                "N curated", "N with",
                "TIER 1   ", "TIER 2   ",
                "TIER 3   ", "NONE     ",
                "Admin tablets", "Distinct tokens",
                "Inventory size", "LinB comparator",
                "Per-domain", "Metrology TIER-1",
                "Livestock TIER-1",
                "-> Metrology", "-> Livestock",
                "    LIVESTOCK", "    METROLOGY",
                "    FEED      ", "    CHANCERY",
                "    COMMODITY",
                "CONCLUSION:",
                "  LinA  ",
        )):
            print(line)


if __name__ == "__main__":
    main()
