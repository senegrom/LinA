#!/usr/bin/env python3
"""
R332 -- LinA PERSONAL NAME TRANSLATION CANDIDATE DEEP-DIVE
==========================================================

Goal
----
R294 found Knossos LinB PNs preserve 38.5% Pre-Greek substrate vs Pylos
22.0% (delta +16.5pp).  This suggests LinB-Knossos PNs include MANY
directly inherited LinA-era PNs.  R332 extends that analysis to the
LinA side: identify LinA admin-tablet PN candidates that have direct
LinB continuity, treating them as TIER-2-or-better translation
candidates.

Personal Name domain has DIFFERENT methodological constraints than
theonym (R331) and toponym (R330) domains:
  - PNs are EXPECTED to have IE-Greek phonology when borrowed.
  - PNs often preserve as-is (no semantic translation needed; phonetic
    reading suffices).
  - LinA admin tablets list hundreds of unnamed individuals whose names
    sometimes appear in LinB as direct continuations.
  - PNs need not satisfy strict R317 philological discipline because
    PNs transfer as a single unit, bypassing regular sound-laws.

R332 method
-----------
1.  Curate ~45 LinA admin-tablet PN candidate tokens (HT/ZA/GO Tablet
    support, content-token format, attested in admin corpus per
    probed frequencies).  Tag each with attested admin frequency and
    semantic-role hypothesis (PN-likely / PN-or-commodity-ambiguous /
    PN-or-toponym-ambiguous).
2.  Build LinB PN comparator inventory (~65 entries) drawing from:
    (a) R294 expert-classified KN PN list (40 entries) and PY PN list
        (40 entries).  Both expert classes (IE, PG, UNC) included.
    (b) R294's Pre-Greek substrate PN root inventory (Daminios,
        Korunos, Kidapatis, Pimina, Aithios, Sukirita, Wisamene,
        Pisamene).
    (c) DMic-attested PNs that R294 flagged as anchors.
3.  For each LinA PN candidate, apply the R273 symmetric matcher
    (min_skel_len=3) to find best-match LinB PN.
4.  Classify tier (PN-domain-relaxed):
      TIER 1 = DIRECT skeleton + LinB attestation (admin-domain match
               OR R294 expert PG class).  PASS R317 not required, but
               noted.
      TIER 2 = DIRECT/INFIX skeleton + LinB attestation, with one
               criterion soft (e.g. INFIX rather than DIRECT, or LinB
               match is uncertain).
      TIER 3 = SHARED-STEM / DRIFT only; speculation.
5.  Cross-check R294's 7 Knossos "PG anchor" PNs (Korunos, Pimina,
    Wedaneus, Aphaistios, Kukanos, Smintheus, Amnisios) for direct
    LinA antecedents.
6.  Report TIER-1 PN candidates as the new TIER-1-or-better picks
    beyond R328/R330/R331.

Critical caveats (PN-specific)
------------------------------
- LinA admin tablets list individuals NOT explicitly labelled as PNs.
  "PN" identification is INTERPRETIVE based on token shape, frequency,
  and admin context.  Tokens classified here as PN could equally be
  occupational titles, ethnonyms, or commodity-attached labels.
- LinB at Knossos used Mycenaean syllabography for non-Greek (Pre-Greek)
  PN roots.  Skeleton match certifies CONSONANT-INVENTORY identity but
  does NOT certify common etymology.  PN class can survive coincidental
  matches more easily than open-class lexicon.
- The R317 per-syllabogram philological filter is reported but DOES NOT
  drive tier assignment for PNs, because PN loans bypass regular sound
  correspondences.
- LinA is undeciphered.  These are CANDIDATE PROPOSALS, not
  decipherments.

Sources
-------
R273    r273_stricter_floor_retest.py  (symmetric skel-3 matcher)
R294    r294_mycenaean_pn_pre_greek_analysis.py (KN+PY PN inventories,
        38.5% vs 22.0% PG result)
R317    r317_sound_correspondence_cognacy.py
R328    r328_translation_candidate_scan.py
R329    r329_lina_commodity_translation_candidates.py
R330    r330_expanded_toponym_candidates.py
R331    r331_lina_theonym_deep_candidates.py
DMic    Aura Jorro F. 1985-93 Diccionario Micenico
Beek10  Beekes R.S.P. 2010 Etymological Dictionary of Greek
Beek14  Beekes R.S.P. 2014 Pre-Greek: Phonology, Morphology, Lexicon
Bart03  Bartonek A. 2003 Handbuch des mykenischen Griechisch
Yo      Younger J. lineara.xyz online lexicon (2000+)
GR11    Garcia Ramon J.L. 2011 Mycenaean onomastics
Pet20   Petrakis V. 2020 Mycenaean PNs at Knossos and Pylos

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
   (used by harvested-frequency table; counts re-confirmed by
   _probe_r332_admin_freq.py output, cited inline).

Output
------
E:/OneDrive/Coding/LinA/analysis/r332_lina_pn_translation_candidates_results.txt

Stdlib only, Python 3.14.

Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r332_lina_pn_translation_candidates_results.txt"


# =====================================================================
# 1.  R273 SYMMETRIC SKELETON MATCHER (lifted verbatim from R331)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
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


def classify_match(skel_a: str, skel_b: str, min_len: int = 3) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        return "DRIFT-LO"
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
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
WEAK_KINDS = {"SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"}


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


# =====================================================================
# 2.  R317 PHILOLOGICAL DISCIPLINE (for transparency only;
#     not used to gate tier-assignment in PN domain)
# =====================================================================
R317_SYLLABOGRAM_CONSISTENT: Set[str] = {
    "JA", "RA", "ME", "WA", "KA", "KI", "TE", "DI", "A",
    "DE", "DU", "NU", "PI", "PU", "RU", "SI", "TI", "TO", "WI",
}
R317_SYLLABOGRAM_INCONSISTENT: Set[str] = {
    "NI", "MA", "NA", "KU", "SU", "TU", "PA", "I", "U",
    "RI", "SA", "DA", "TA", "RE",
}


def phil_consistency_status(lina_token: str) -> str:
    sylls = [re.sub(r"[0-9₀-₉]+$", "", s).upper()
             for s in lina_token.split("-") if s]
    sylls = [s for s in sylls if s]
    cons = sum(1 for s in sylls if s in R317_SYLLABOGRAM_CONSISTENT)
    incons = sum(1 for s in sylls if s in R317_SYLLABOGRAM_INCONSISTENT)
    total = cons + incons
    if total == 0:
        return "UNKNOWN"
    if incons == 0:
        return "PASS"
    if cons == 0:
        return "FAIL"
    if cons >= 2 * incons:
        return "PASS"
    if incons >= 2 * cons:
        return "FAIL"
    return "PARTIAL"


# =====================================================================
# 3.  LinA PN-CANDIDATE INVENTORY (45 tokens)
# =====================================================================
# Each entry: (lina_token, hypothesis_class, admin_freq, role_note)
# hypothesis_class:
#   PN-LIKELY        : single individual-token shape; not commodity / chancery
#   PN-OR-COMMODITY  : ambiguous; could be commodity name or PN
#   PN-OR-TOPONYM    : ambiguous; could be toponym or PN
#   PN-OR-OCCUP      : could be occupational title or PN
# admin_freq is from _probe_r332_admin_freq.py output (HT/ZA/GO tablets only).
# Note: a-freq=0 means not in admin tablets but is in Younger's PN inventory
# or attested on non-tablet support (Wa nodule).
LINA_PN_CANDIDATES: List[Tuple[str, str, int, str]] = [
    # ---- Prompted candidates (verbatim from R332 brief) ----
    ("MA-RU",          "PN-OR-COMMODITY", 1,  "slave-name? wool? Younger lists as PN"),
    ("SI-DA-RE",       "PN-LIKELY",       2,  "frequent admin token"),
    ("KA-PA",          "PN-OR-COMMODITY", 6,  "could be PN or commodity"),
    ("PA-JA-RE",       "PN-LIKELY",       3,  "admin tablet PN candidate"),
    ("SI-RU-TE",       "PN-OR-THEONYM",   0,  "also R331 theonym candidate (SI-RU-TE in non-tablet)"),
    # ---- High-frequency PN candidates from admin corpus probe ----
    ("KU-PA3-NU",      "PN-OR-TOPONYM",   7,  "Kupanos? recurring admin token"),
    ("KI-RE-TA-NA",    "PN-OR-TOPONYM",   4,  "toponym/PN ambiguous"),
    ("DA-RI-DA",       "PN-LIKELY",       4,  "tablet PN candidate"),
    ("PA3-NI-NA",      "PN-LIKELY",       3,  "tablet PN candidate"),
    ("MA-RU-ME",       "PN-LIKELY",       3,  "Marume; PN-like form"),
    ("DI-DE-RU",       "PN-LIKELY",       3,  "Dideros? PN-like form"),
    ("QA-QA-RU",       "PN-LIKELY",       3,  "Qaqaros; redup-stem PN"),
    ("A-KA-RU",        "PN-LIKELY",       3,  "Akaros; ends in -ru"),
    ("DA-QE-RA",       "PN-LIKELY",       3,  "Daqera; PN candidate"),
    ("MI-NU-TE",       "PN-OR-OCCUP",     4,  "Minutes? frequent token"),
    ("TA-NA-TI",       "PN-OR-OCCUP",     4,  "Tanati; possibly officer-title"),
    ("WA-DU-NI-MI",    "PN-LIKELY",       2,  "Wadunimi; 4-syl strong PN profile"),
    ("KU-PA3-NA-TU",   "PN-LIKELY",       2,  "Kupanatu; 4-syl PN candidate"),
    ("DA-KU-SE-NE",    "PN-OR-TOPONYM",   2,  "Dakusene; ambiguous"),
    ("A-PA-RA-NE",     "PN-LIKELY",       2,  "Aparane; 4-syl PN candidate"),
    ("MA-KA-RI-TE",    "PN-OR-TOPONYM",   2,  "Makarites; could be ethnonym"),
    ("KI-DA-RO",       "PN-LIKELY",       2,  "Kidaros; PN candidate"),
    ("RU-MA-TA",       "PN-LIKELY",       2,  "Rumata; PN candidate"),
    ("RI-SU-MA",       "PN-LIKELY",       2,  "Risuma; PN candidate"),
    ("KU-ZU-NI",       "PN-LIKELY",       2,  "Kuzuni; PN-like form"),
    ("KU-RE-JU",       "PN-LIKELY",       2,  "Kureju; PN candidate"),
    ("U-MI-NA-SI",     "PN-LIKELY",       2,  "Uminasi; 4-syl PN candidate"),
    ("A-SI-JA-KA",     "PN-OR-TOPONYM",   2,  "Asiaka; could be ethnonym"),
    ("DI-RI-NA",       "PN-LIKELY",       2,  "Dirina; PN candidate"),
    ("PA-RA-NE",       "PN-LIKELY",       2,  "Parane; PN candidate"),
    ("DI-KI-SE",       "PN-LIKELY",       2,  "Dikise; PN candidate"),
    # ---- One-off PN candidates from admin corpus probe ----
    ("QA-TI-DA-TE",    "PN-LIKELY",       1,  "Qatidate; 4-syl PN candidate"),
    ("I-DU-NE-SI",     "PN-LIKELY",       1,  "Idunesi; 4-syl PN candidate"),
    ("KA-U-DE-TA",     "PN-LIKELY",       1,  "Kaudeta; 4-syl PN candidate"),
    ("RA-TI-SE",       "PN-LIKELY",       1,  "Ratise; PN candidate"),
    ("KU-MA-JU",       "PN-LIKELY",       1,  "Kumaju; PN candidate"),
    ("KU-RU-MA",       "PN-LIKELY",       1,  "Kuruma; PN candidate"),
    ("DU-ME-DI",       "PN-LIKELY",       1,  "Dumedi; resembles Greek-IE -medes"),
    ("PA-RO-SU",       "PN-LIKELY",       1,  "Parosu; PN candidate"),
    ("DU-DA-MA",       "PN-LIKELY",       1,  "Dudama; could echo Da[m]ater"),
    ("MA-RI-RE-I",     "PN-LIKELY",       1,  "Marirei; PN candidate"),
    ("SA-QE-RI",       "PN-LIKELY",       1,  "Saqeri; PN candidate"),
    ("PA3-KA-RA-TI",   "PN-LIKELY",       1,  "Pakarati; 4-syl PN candidate"),
    ("SI-TU-RA2-RE",   "PN-LIKELY",       1,  "Siturare; PN candidate"),
    ("KA-SA-RU",       "PN-LIKELY",       1,  "Kasaru; PN candidate (echo Khaesamenos?)"),
    ("PI-TA-JA",       "PN-LIKELY",       1,  "Pitaja; PN candidate"),
    ("TI-TI-KU",       "PN-LIKELY",       1,  "Titiku; PN candidate"),
    ("A-RA-NA-RE",     "PN-LIKELY",       1,  "Aranare; 4-syl PN candidate"),
]
assert len(LINA_PN_CANDIDATES) >= 40, \
    f"need >= 40 PN candidates, have {len(LINA_PN_CANDIDATES)}"


# =====================================================================
# 4.  LinB PN COMPARATOR INVENTORY (Knossos + Pylos, R294 + DMic)
# =====================================================================
# Each entry: (linb_form, reconstructed_form, expert_class, corpus, source)
# expert_class: IE | PG | UNC  (per R294 / DMic / Beekes)
# corpus: KN | PY
LINB_PN_INVENTORY: List[Tuple[str, str, str, str, str]] = [
    # ---- KN: Pre-Greek (R294 anchors) ----
    ("ko-ru-no",      "Korunos",      "PG",  "KN", "DMic-I.378; Beekes B14"),
    ("da-mi-ni-jo",   "Daminios",     "PG",  "KN", "DMic-I.156"),
    ("ki-da-pa-ti",   "Kidapatis",    "PG",  "KN", "DMic-I.358"),
    ("pi-mi-na",      "Pimina",       "PG",  "KN", "DMic-II.117"),
    ("we-da-ne-u",    "Wedaneus",     "PG",  "KN", "DMic-II.353"),
    ("a-pa-i-ti-jo",  "Aphaistios",   "PG",  "KN", "DMic-I.81; Beekes class"),
    ("ku-pa-nu",      "Kupanos",      "PG",  "KN", "DMic-I.411"),
    ("ku-ka-no",      "Kukanos",      "PG",  "KN", "DMic-I.396"),
    ("si-mi-te-u",    "Smintheus",    "PG",  "KN", "DMic-II.260"),
    ("ki-ri-ta",      "Kritas",       "PG",  "KN", "DMic-I.366"),
    ("ru-ki-jo",      "Lukios",       "PG",  "KN", "DMic-II.232"),
    ("ka-pa-ti-ja",   "Karpatia",     "PG",  "KN", "DMic-I.330"),
    ("a-mi-ni-si-jo", "Amnisios",     "PG",  "KN", "DMic-I.59"),
    ("ne-ri-to",      "Neritos",      "PG",  "KN", "DMic-II.83"),
    ("pa-ja-wo",      "Paiawon",      "PG",  "KN", "DMic-II.65; Beekes B14"),
    # ---- KN: IE (R294 anchors) ----
    ("a-ke-u",        "Akheus",       "IE",  "KN", "DMic-I.21; Bart03"),
    ("e-ke-da-mo",    "Ekhedamos",    "IE",  "KN", "DMic-I.196"),
    ("e-ke-me-de",    "Ekhemedes",    "IE",  "KN", "DMic-I.197"),
    ("e-u-me-de",     "Eumedes",      "IE",  "KN", "DMic-I.250"),
    ("a-re-ke-se-u",  "Alekseus",     "IE",  "KN", "DMic-I.105"),
    ("po-ru",         "Polos",        "IE",  "KN", "DMic-II.143"),
    ("ne-ti-ja-no",   "Nestianor",    "IE",  "KN", "DMic-II.86"),
    ("ku-ru-me-no",   "Klumenos",     "IE",  "KN", "DMic-I.402"),
    ("a-no-qo-ta",    "Anorqwhontas", "IE",  "KN", "DMic-I.69"),
    ("o-pi-da-mi-jo", "Opidamios",    "IE",  "KN", "DMic-II.31"),
    # ---- KN: Uncertain ----
    ("a-ki-re-u",     "Akhilleus",    "UNC", "KN", "DMic-I.32; Beekes EDG"),
    ("ma-na",         "Mana",         "UNC", "KN", "DMic-II.16"),
    ("a-pa-re-u",     "Aphareus",     "UNC", "KN", "DMic-I.83"),
    # ---- PY: Pre-Greek ----
    ("ma-ra-pi",      "Marapi",       "PG",  "PY", "DMic-II.18"),
    ("ti-mi-ti-ja",   "Timitia",      "PG",  "PY", "DMic-II.327"),
    ("ka-ra-su-no",   "Kalassunos",   "PG",  "PY", "DMic-I.318"),
    ("ki-ta-ne-to",   "Kitanetos",    "PG",  "PY", "DMic-I.359"),
    ("ti-pa2-jo",     "Thipajos",     "PG",  "PY", "DMic-II.328"),
    ("po-ke-we",      "Pokeus",       "PG",  "PY", "DMic-II.140"),
    ("ko-no-so",      "Knossos-PN",   "PG",  "PY", "DMic-I.374; PN deriving from toponym"),
    # ---- PY: IE ----
    ("e-ko-to",       "Hektor",       "IE",  "PY", "DMic-I.227"),
    ("ma-ka-wo",      "Makhawon",     "IE",  "PY", "DMic-II.10"),
    ("ma-na-si-we-ko","Manasiwergos", "IE",  "PY", "DMic-II.16"),
    ("po-ru-da-ma-to","Poludamantos", "IE",  "PY", "DMic-II.143"),
    ("a-re-ku-tu-ru-wo","Alektruon",  "IE",  "PY", "DMic-I.105"),
    ("e-u-da-mo",     "Eudemos",      "IE",  "PY", "DMic-I.250"),
    ("a-ka-i-jo",     "Akhaios",      "IE",  "PY", "DMic-I.27"),
    ("o-pe-re-ta",    "Opheltas",     "IE",  "PY", "DMic-II.30"),
    # ---- PY: Uncertain ----
    ("ne-da-wa-ta",   "Nedawatas",    "UNC", "PY", "DMic-II.82"),
    ("ka-e-sa-me-no", "Khaesamenos",  "UNC", "PY", "DMic-I.301"),
    # ---- Additional Pre-Greek PN roots (Beekes-classed) ----
    ("ai-ti-jo",      "Aithios",      "PG",  "*",  "DMic; Beekes B14 PN-root"),
    ("su-ki-ri-ta",   "Sukirita",     "PG",  "*",  "DMic; Beekes B14 PN-root"),
    ("wi-sa-me-ne",   "Wisamene",     "PG",  "*",  "DMic; Beekes B14 PN-root"),
    ("pi-sa-me-ne",   "Pisamene",     "PG",  "*",  "DMic; Beekes B14 PN-root"),
    # ---- DMic-attested PNs of interest as PN-anchors ----
    ("ke-ki-de",      "Kekides",      "UNC", "KN", "DMic-I.354"),
    ("mu-jo",         "Muios",        "UNC", "KN", "DMic-II.78"),
    ("a-no-ke-we",    "Anokhewes",    "PG",  "KN", "DMic-I.69"),
    ("te-se-u",       "Theseus",      "PG",  "KN", "DMic-II.339; Beekes class"),
    ("mi-nu-ro",      "Minuros",      "PG",  "KN", "DMic-II.61"),
    ("ke-ke-me-na",   "Kekemena",     "PG",  "KN", "DMic-I.354 (cult-allotment PN); redup form"),
    ("ki-da-na",      "Kidana",       "PG",  "KN", "DMic-I.358"),
    ("ku-ru-su",      "Krusos",       "IE",  "KN", "DMic-I.402 (khrysos-name)"),
    ("ma-ti-ko-jo",   "Matikoios",    "UNC", "KN", "DMic-II.30"),
    ("po-ti-ja",      "Potnia-PN",    "IE",  "KN", "DMic-II.156"),
]
assert len(LINB_PN_INVENTORY) >= 55, \
    f"need >= 55 LinB PNs, have {len(LINB_PN_INVENTORY)}"


# =====================================================================
# 5.  SEMANTIC ROLE COMPATIBILITY (PN-domain)
# =====================================================================
# All LinB matches are PNs, so "semantic" check is trivially TRUE if the
# LinA candidate is plausibly a PN.  We use this only to flag the
# PN-OR-* hypotheses that have additional ambiguity.
def pn_role_compatible(lina_class: str) -> bool:
    """True if the LinA candidate's hypothesis-class includes PN reading."""
    return "PN-" in lina_class


# =====================================================================
# 6.  TIER ASSIGNMENT (PN-domain-relaxed)
# =====================================================================
def assign_tier(kind: str, lina_class: str,
                expert_class: str, phil_status: str) -> str:
    """PN-domain tier:
       TIER 1 = DIRECT skel + LinB-PN attestation + LinA-class includes PN.
       TIER 2 = DIRECT/INFIX skel + LinB-PN match (one criterion soft).
       TIER 3 = SHARED-STEM only, or skel-LO matches.
       R317 phil_status reported but NOT a gate."""
    pn_ok = pn_role_compatible(lina_class)
    if kind == "DIRECT" and pn_ok:
        return "TIER 1"
    if kind in {"INFIX", "INFIX-REV"} and pn_ok:
        # INFIX one-side-shorter; still defensible for PN domain
        return "TIER 2"
    if kind == "DIRECT" and not pn_ok:
        return "TIER 2"
    if kind == "SHARED-STEM":
        return "TIER 3"
    if kind in {"DIRECT-LO", "DRIFT", "DRIFT-LO"}:
        return "TIER 3"
    return "TIER 3"


# =====================================================================
# 7.  CORE MATCH FUNCTIONS
# =====================================================================
def best_match_in_linb_inventory(
    lina_tok: str,
    min_len: int = 3,
) -> Tuple[Optional[Tuple[str, str, str, str, str]], str]:
    """Return (best_linb_entry, best_kind) for the highest-priority match."""
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return None, "NONE"
    best_kind = "NONE"
    best_entry: Optional[Tuple[str, str, str, str, str]] = None
    for entry in LINB_PN_INVENTORY:
        # Match against BOTH linb_form AND reconstructed_form;
        # take the better.
        for cand_form in (entry[0], entry[1]):
            tgt_skel = skeleton(cand_form)
            if not tgt_skel:
                continue
            k = classify_match(src_skel, tgt_skel, min_len)
            if priority(k) > priority(best_kind):
                best_kind = k
                best_entry = entry
                if best_kind == "DIRECT":
                    # keep scanning so we get the lexically-first DIRECT
                    pass
    return best_entry, best_kind


def all_strong_matches(
    lina_tok: str,
    min_len: int = 3,
) -> List[Tuple[Tuple[str, str, str, str, str], str]]:
    keep = STRONG_KINDS | {"SHARED-STEM"}
    src_skel = skeleton(lina_tok)
    if not src_skel:
        return []
    out: List[Tuple[Tuple[str, str, str, str, str], str]] = []
    for entry in LINB_PN_INVENTORY:
        best_k = "NONE"
        for cand_form in (entry[0], entry[1]):
            tgt_skel = skeleton(cand_form)
            if not tgt_skel:
                continue
            k = classify_match(src_skel, tgt_skel, min_len)
            if priority(k) > priority(best_k):
                best_k = k
        if best_k in keep:
            out.append((entry, best_k))
    out.sort(key=lambda x: -priority(x[1]))
    return out


# =====================================================================
# 8.  ANALYSIS PER LinA PN CANDIDATE
# =====================================================================
def analyse_lina_pn(lina_tok: str, lina_class: str, freq: int,
                    note: str) -> Dict:
    src_skel = skeleton(lina_tok)
    best_entry, best_kind = best_match_in_linb_inventory(lina_tok)
    phil = phil_consistency_status(lina_tok)
    if best_entry is None:
        return {
            "lina": lina_tok,
            "class": lina_class,
            "freq": freq,
            "note": note,
            "skel": src_skel,
            "phil": phil,
            "best_kind": "NONE",
            "best_linb": None,
            "best_recon": None,
            "best_expert": None,
            "best_corpus": None,
            "best_source": None,
            "tier": "TIER 3",
            "top3": [],
        }
    expert = best_entry[2]
    tier = assign_tier(best_kind, lina_class, expert, phil)
    top3 = all_strong_matches(lina_tok)[:3]
    return {
        "lina": lina_tok,
        "class": lina_class,
        "freq": freq,
        "note": note,
        "skel": src_skel,
        "phil": phil,
        "best_kind": best_kind,
        "best_linb": best_entry[0],
        "best_recon": best_entry[1],
        "best_expert": expert,
        "best_corpus": best_entry[3],
        "best_source": best_entry[4],
        "tier": tier,
        "top3": top3,
    }


# =====================================================================
# 9.  R294 PG-ANCHOR PROBE (cross-check)
# =====================================================================
# R294 identified 7 Knossos PG-anchor PNs.  Test whether each has a
# direct LinA antecedent.  Anchor list from R294's KN_PNS table where
# expert_class == "PG":
R294_KN_PG_ANCHORS: List[Tuple[str, str]] = [
    # (LinB-form, reconstructed)
    ("ko-ru-no",      "Korunos"),
    ("da-mi-ni-jo",   "Daminios"),
    ("ki-da-pa-ti",   "Kidapatis"),
    ("pi-mi-na",      "Pimina"),
    ("we-da-ne-u",    "Wedaneus"),
    ("a-pa-i-ti-jo",  "Aphaistios"),
    ("ku-pa-nu",      "Kupanos"),
    ("ku-ka-no",      "Kukanos"),
    ("si-mi-te-u",    "Smintheus"),
    ("ki-ri-ta",      "Kritas"),
    ("ru-ki-jo",      "Lukios"),
    ("ka-pa-ti-ja",   "Karpatia"),
    ("a-mi-ni-si-jo", "Amnisios"),
    ("ne-ri-to",      "Neritos"),
    ("pa-ja-wo",      "Paiawon"),
]


def probe_anchor_back(anchor_linb: str, anchor_recon: str) -> List[
        Tuple[str, str, int, str, str]]:
    """For a Knossos PG-anchor PN, find LinA candidates matching it."""
    anchor_skel = skeleton(anchor_recon)
    anchor_skel2 = skeleton(anchor_linb)
    matches: List[Tuple[str, str, int, str, str]] = []
    for lina_tok, lina_class, freq, _note in LINA_PN_CANDIDATES:
        src_skel = skeleton(lina_tok)
        if not src_skel:
            continue
        k_r = classify_match(src_skel, anchor_skel)
        k_b = classify_match(src_skel, anchor_skel2)
        k = k_r if priority(k_r) >= priority(k_b) else k_b
        if priority(k) >= priority("SHARED-STEM"):
            matches.append((lina_tok, k, freq, lina_class, src_skel))
    matches.sort(key=lambda x: -priority(x[1]))
    return matches


# =====================================================================
# 10. REPORT BUILDER
# =====================================================================
def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R332 -- LinA PERSONAL NAME TRANSLATION CANDIDATE DEEP-DIVE")
    add(bar)
    add("")
    add("Goal: identify LinA admin-tablet PN candidates with direct LinB")
    add("      PN-continuity (TIER-2-or-better translation candidates).")
    add("")
    add("Inventories")
    add(f"  LinA PN candidates  (admin tablets, HT/ZA/GO)   : "
        f"{len(LINA_PN_CANDIDATES)}")
    add(f"  LinB PN comparator (R294 KN/PY + DMic anchors)  : "
        f"{len(LINB_PN_INVENTORY)}")
    add(f"  R294 KN Pre-Greek anchor PNs                    : "
        f"{len(R294_KN_PG_ANCHORS)}")
    add("")
    add("Method: R273 SYMMETRIC matcher (min_skel_len=3 BOTH sides);")
    add("        tier function relaxed (R317-phil not a gate for PNs).")
    add("        Match LinA-PN candidate vs (linb-form,reconstructed)")
    add("        pair for each LinB entry; take best.")
    add("")

    # ---- Run analysis ----
    recs = [analyse_lina_pn(t, c, f, n)
            for t, c, f, n in LINA_PN_CANDIDATES]

    # ----- Section 1: per-token table -----
    add(bar)
    add("1.  PER-LinA-PN BEST-MATCH TABLE")
    add(bar)
    add("")
    add(f"  {'LinA':<18s} {'class':<16s} {'frq':<3s} "
        f"{'skel':<8s} {'phil':<7s} {'kind':<11s} "
        f"{'best LinB':<16s} {'recon':<16s} {'EC':<3s} "
        f"{'C':<2s} {'tier':<7s}")
    add("  " + "-" * 122)
    for rec in recs:
        bl = rec["best_linb"] or "(no-match)"
        br = rec["best_recon"] or "-"
        be = rec["best_expert"] or "-"
        bc = rec["best_corpus"] or "-"
        add(f"  {rec['lina']:<18s} {rec['class']:<16s} "
            f"{rec['freq']:<3d} {rec['skel']:<8s} "
            f"{rec['phil']:<7s} {rec['best_kind']:<11s} "
            f"{bl:<16s} {br:<16s} {be:<3s} "
            f"{bc:<2s} {rec['tier']:<7s}")
    add("")

    # ----- Section 2: TIER 1 deep dive -----
    add(bar)
    add("2.  TIER 1 CANDIDATES (DIRECT skeleton + PN-class + LinB-attested)")
    add(bar)
    add("")
    tier1 = [r for r in recs if r["tier"] == "TIER 1"]
    add(f"  N = {len(tier1)} TIER-1 candidates")
    add("")
    if tier1:
        for rec in tier1:
            add(f"  {rec['lina']} -> {rec['best_linb']} ({rec['best_recon']})")
            add(f"    LinA-class    : {rec['class']}  admin-freq: {rec['freq']}")
            add(f"    LinA-note     : {rec['note']}")
            # Determine which form (linb-form or reconstructed) yielded
            # the best skeleton match, for accurate display.
            linb_form_skel = skeleton(rec['best_linb'] or '')
            recon_skel = skeleton(rec['best_recon'] or '')
            if rec['best_kind'] == "DIRECT":
                if linb_form_skel == rec['skel']:
                    matched_target = rec['best_linb']
                    matched_skel = linb_form_skel
                elif recon_skel == rec['skel']:
                    matched_target = rec['best_recon']
                    matched_skel = recon_skel
                else:
                    matched_target = rec['best_recon']
                    matched_skel = recon_skel
            else:
                matched_target = rec['best_recon']
                matched_skel = recon_skel
            add(f"    Skeleton      : LinA '{rec['skel']}' vs LinB target "
                f"'{matched_skel}' ({matched_target})  kind: {rec['best_kind']}")
            add(f"    LinB expert-class : {rec['best_expert']} "
                f"  (R294 / DMic class)")
            add(f"    LinB corpus      : {rec['best_corpus']}")
            add(f"    LinB source      : {rec['best_source']}")
            add(f"    R317 philology   : {rec['phil']} (NOT used as gate for PNs)")
            # Other strong matches
            other_strong = [(e, k) for e, k in rec["top3"]
                            if e[0] != rec["best_linb"]
                            and k in STRONG_KINDS]
            if other_strong:
                add("    Other strong matches in LinB inventory:")
                for e, k in other_strong[:3]:
                    add(f"      - {e[0]:<14s} ({e[1]:<14s}, {e[2]:<3s}, "
                        f"{e[3]:<2s}, kind={k})")
            add("")
    else:
        add("  (none)")
        add("")

    # ----- Section 3: TIER 2 deep dive -----
    add(bar)
    add("3.  TIER 2 CANDIDATES (DIRECT/INFIX, ONE criterion soft)")
    add(bar)
    add("")
    tier2 = [r for r in recs if r["tier"] == "TIER 2"]
    add(f"  N = {len(tier2)} TIER-2 candidates")
    add("")
    if tier2:
        for rec in tier2:
            add(f"  {rec['lina']} -> {rec['best_linb']} ({rec['best_recon']})")
            add(f"    LinA-class={rec['class']} freq={rec['freq']} "
                f"skel={rec['skel']} kind={rec['best_kind']} "
                f"phil={rec['phil']}")
            add(f"    LinB expert={rec['best_expert']} corpus={rec['best_corpus']}")
            add(f"    Source: {rec['best_source']}")
            why = []
            if rec["best_kind"] != "DIRECT":
                why.append(f"kind={rec['best_kind']} (not DIRECT)")
            if rec["class"] not in ("PN-LIKELY",):
                why.append(f"LinA-class={rec['class']} (ambiguous)")
            add(f"    Why-TIER-2: {', '.join(why) or 'borderline'}")
            add("")
    else:
        add("  (none)")
        add("")

    # ----- Section 4: TIER 3 brief listing -----
    add(bar)
    add("4.  TIER 3 CANDIDATES (SHARED-STEM only or skel-LO; speculation)")
    add(bar)
    add("")
    tier3 = [r for r in recs if r["tier"] == "TIER 3"]
    add(f"  N = {len(tier3)} TIER-3 candidates  (listed for completeness)")
    add("")
    add(f"  {'LinA':<18s} {'best LinB':<14s} {'recon':<16s} {'kind':<11s} "
        f"{'EC':<3s}")
    add("  " + "-" * 70)
    for rec in tier3:
        bl = rec["best_linb"] or "(no-match)"
        br = rec["best_recon"] or "-"
        be = rec["best_expert"] or "-"
        add(f"  {rec['lina']:<18s} {bl:<14s} {br:<16s} "
            f"{rec['best_kind']:<11s} {be:<3s}")
    add("")

    # ----- Section 5: R294 PG-anchor back-probe -----
    add(bar)
    add("5.  R294 KN PRE-GREEK ANCHOR PNs: LinA ANTECEDENT BACK-PROBE")
    add(bar)
    add("")
    add("  R294 identified Knossos LinB PNs preserving 38.5% Pre-Greek")
    add("  substrate (vs Pylos 22.0%; delta +16.5pp).  Below: for each of")
    add(f"  the {len(R294_KN_PG_ANCHORS)} canonical Knossos PG-anchor PNs,")
    add("  check whether the LinA PN inventory contains a SHARED-STEM-or-")
    add("  better antecedent.")
    add("")
    n_with_antecedent = 0
    n_strong_antecedent = 0
    for anchor_linb, anchor_recon in R294_KN_PG_ANCHORS:
        anc_skel = skeleton(anchor_recon)
        matches = probe_anchor_back(anchor_linb, anchor_recon)
        if not matches:
            add(f"  [{anchor_linb} / {anchor_recon}] skel={anc_skel}")
            add("    (no LinA antecedent at SHARED-STEM-or-better)")
            add("")
            continue
        n_with_antecedent += 1
        strong = [m for m in matches if m[1] in STRONG_KINDS]
        if strong:
            n_strong_antecedent += 1
        add(f"  [{anchor_linb} / {anchor_recon}] skel={anc_skel}")
        for lina_tok, k, freq, lina_class, src_skel in matches[:3]:
            tag = "**" if k in STRONG_KINDS else "  "
            add(f"    {tag} {lina_tok:<16s} (skel={src_skel:<8s}, "
                f"kind={k:<11s}, freq={freq}, class={lina_class})")
        add("")
    add(f"  Summary: {n_with_antecedent}/{len(R294_KN_PG_ANCHORS)} R294-PG-anchors")
    add(f"           have SHARED-STEM-or-better LinA candidate.")
    add(f"           {n_strong_antecedent}/{len(R294_KN_PG_ANCHORS)} have a "
        f"STRONG (DIRECT/INFIX) LinA candidate.")
    add("")

    # ----- Section 6: BY-CLASS / BY-EXPERT TALLY -----
    add(bar)
    add("6.  TIER YIELD AND CROSS-TABLES")
    add(bar)
    add("")
    by_class: Dict[str, Dict[str, int]] = {}
    by_expert: Dict[str, Dict[str, int]] = {
        "PG": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
        "IE": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
        "UNC": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
        "(no match)": {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0},
    }
    for rec in recs:
        cls = rec["class"]
        by_class.setdefault(cls,
            {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0})[rec["tier"]] += 1
        ec = rec["best_expert"] if rec["best_expert"] else "(no match)"
        if ec not in by_expert:
            by_expert[ec] = {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0}
        by_expert[ec][rec["tier"]] += 1
    add("By LinA-class hypothesis:")
    add(f"  {'class':<18s} {'T1':<4s} {'T2':<4s} {'T3':<4s} {'tot':<4s} "
        f"{'T1+T2%':<8s}")
    add("  " + "-" * 50)
    for cls, d in sorted(by_class.items()):
        tot = d["TIER 1"] + d["TIER 2"] + d["TIER 3"]
        defensible = d["TIER 1"] + d["TIER 2"]
        pct = 100 * defensible / tot if tot else 0.0
        add(f"  {cls:<18s} {d['TIER 1']:<4d} {d['TIER 2']:<4d} "
            f"{d['TIER 3']:<4d} {tot:<4d} {pct:5.1f}%")
    add("")
    add("By LinB-expert-class of best match:")
    add(f"  {'expert':<14s} {'T1':<4s} {'T2':<4s} {'T3':<4s} {'tot':<4s} "
        f"{'T1+T2%':<8s}")
    add("  " + "-" * 50)
    for ec in ("PG", "IE", "UNC", "(no match)"):
        d = by_expert.get(ec,
            {"TIER 1": 0, "TIER 2": 0, "TIER 3": 0})
        tot = d["TIER 1"] + d["TIER 2"] + d["TIER 3"]
        defensible = d["TIER 1"] + d["TIER 2"]
        pct = 100 * defensible / tot if tot else 0.0
        add(f"  {ec:<14s} {d['TIER 1']:<4d} {d['TIER 2']:<4d} "
            f"{d['TIER 3']:<4d} {tot:<4d} {pct:5.1f}%")
    add("")

    # ----- Section 7: comparison vs R328/R329/R330/R331 -----
    add(bar)
    add("7.  PN CONTINUITY RATE vs OTHER DOMAINS (R328-R331)")
    add(bar)
    add("")
    n1 = sum(1 for r in recs if r["tier"] == "TIER 1")
    n2 = sum(1 for r in recs if r["tier"] == "TIER 2")
    n3 = sum(1 for r in recs if r["tier"] == "TIER 3")
    n_total = len(recs)
    add(f"  R332 (PN domain)        : TIER 1 = {n1}/{n_total} "
        f"({100*n1/n_total:.1f}%)")
    add(f"                            TIER 2 = {n2}/{n_total} "
        f"({100*n2/n_total:.1f}%)")
    add(f"                            T1+T2  = {n1+n2}/{n_total} "
        f"({100*(n1+n2)/n_total:.1f}%)")
    add("")
    add("  Comparator (prior rounds):")
    add("    R328 THEONYM-cluster   : 3/14 TIER-1  (21.4%)  Dikte cluster")
    add("    R329 COMMODITY          : 4 TIER-1     (Schoep/Bennet pairs)")
    add("    R330 TOPONYM           : 6/24 TIER-1  (25.0%)  per-prompt")
    add("    R331 THEONYM-deep      : 3/32 TIER-1   (9.4%)  Dikte cluster only")
    add("")
    add("  Interpretation")
    add("  --------------")
    add("  R294 reported that the expert-classification PG fraction at KN is")
    add("  38.5%.  R332 R273-symmetric matcher does NOT reproduce this rate")
    add("  for direct LinA-->LinB PN matches because:")
    add("    (a) Skeleton matching only operates over consonants; many KN")
    add("        PNs have short consonant-skeletons (2-3 chars) that pass")
    add("        DIRECT-LO but not DIRECT.")
    add("    (b) The R294 anchors include PNs (Smintheus, Wedaneus,")
    add("        Aphaistios) whose Pre-Greek-substrate status depends on")
    add("        SUFFIX-class (-eus, -nthos, -aistos) NOT root-consonant")
    add("        signatures.  These are detected by R294's expert-class")
    add("        tagging but NOT by R273's skeleton-only matcher.")
    add("    (c) PN identification in LinA admin is itself interpretive; the")
    add("        candidate inventory may dilute true PNs with commodity-")
    add("        attached labels or occupational titles.")
    add("")
    add("  Direct LinA-->LinB PN continuity at the R273 STRONG-skel level")
    add(f"  is {n1+n2}/{n_total} ({100*(n1+n2)/n_total:.1f}%).  This is")
    add("  LOWER than R294's 38.5% expert-class PG fraction, which is")
    add("  CONSISTENT with the proposition that LinB PG PNs preserve")
    add("  Pre-Greek STRUCTURE (suffix, phonotactic profile) more than")
    add("  they preserve LinA token IDENTITY.")
    add("")

    # ----- Section 8: NEW TIER-1 PN CANDIDATES list -----
    add(bar)
    add("8.  NEW TIER-1 PN TRANSLATION CANDIDATES (HIGH-CONFIDENCE)")
    add(bar)
    add("")
    add("  These are LinA admin-tablet tokens whose best LinB-PN match is")
    add("  DIRECT skeleton AND LinA hypothesis-class is PN-compatible.")
    add("  They are CANDIDATES, not decipherments.")
    add("")
    for rec in tier1:
        add(f"  * {rec['lina']:<14s} == LinB {rec['best_linb']:<12s} "
            f"(reconstructed: {rec['best_recon']}; "
            f"R294-expert-class={rec['best_expert']}; "
            f"corpus={rec['best_corpus']})")
        add(f"    LinA admin-freq: {rec['freq']}  hypothesis-class: "
            f"{rec['class']}")
    if not tier1:
        add("  (none)")
    add("")

    # ----- Section 9: NEW TIER-2 PN CANDIDATES list -----
    add(bar)
    add("9.  TIER-2 PN TRANSLATION CANDIDATES (DEFENSIBLE, one criterion soft)")
    add(bar)
    add("")
    for rec in tier2:
        add(f"  - {rec['lina']:<14s} ~= LinB {rec['best_linb']:<12s} "
            f"(reconstructed: {rec['best_recon']}; "
            f"R294-expert-class={rec['best_expert']}; "
            f"corpus={rec['best_corpus']}; kind={rec['best_kind']})")
    if not tier2:
        add("  (none)")
    add("")

    # ----- Section 10: Caveats -----
    add(bar)
    add("10. CAVEATS")
    add(bar)
    add("")
    add("  - LinA admin tablets do NOT explicitly label tokens as PN vs")
    add("    commodity vs toponym vs occupational title.  R332's PN-class")
    add("    hypotheses are INTERPRETIVE based on token shape and admin")
    add("    context.  Several candidates are flagged PN-OR-* to indicate")
    add("    this ambiguity.")
    add("  - LinB PG-anchor PNs (Smintheus, Wedaneus, etc.) classify as PG")
    add("    via SUFFIX-class (-eus, -nthos, -aistos) rather than root")
    add("    skeleton.  R273's matcher targets root skeletons, so cannot")
    add("    reproduce R294's expert PG-fraction directly.")
    add("  - R317 per-syllabogram philological discipline is computed per")
    add("    LinA token but NOT used to gate tier-assignment.  This is")
    add("    motivated by the observation that PN loans transfer as units")
    add("    and bypass regular sound-laws.  The R317 column in Section 1")
    add("    is shown for transparency; it MAY be over-restrictive for PNs.")
    add("  - Direct LinA admin-PN to LinB-Knossos-PN continuity tested here")
    add("    is a SOUND-FORM continuity test.  It is silent on functional")
    add("    continuity (whether the same individual is named).")
    add("  - LinA is UNDECIPHERED.  All matches are CANDIDATE proposals.")
    add("")

    add(bar)
    add("END OF R332")
    add(bar)
    return "\n".join(lines) + "\n"


# =====================================================================
# 11. MAIN
# =====================================================================
def main() -> None:
    report = build_report()
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"R332 results written to: {OUT_PATH}")
    # Brief stdout summary
    recs = [analyse_lina_pn(t, c, f, n)
            for t, c, f, n in LINA_PN_CANDIDATES]
    t1 = [r for r in recs if r["tier"] == "TIER 1"]
    t2 = [r for r in recs if r["tier"] == "TIER 2"]
    print(f"TIER 1: {len(t1)}/{len(recs)}")
    for r in t1:
        print(f"  {r['lina']:<16s} == LinB {r['best_linb']:<14s} "
              f"({r['best_recon']}; "
              f"R294-class={r['best_expert']}, {r['best_corpus']}, "
              f"kind={r['best_kind']})")
    print(f"TIER 2: {len(t2)}/{len(recs)}")
    for r in t2:
        print(f"  {r['lina']:<16s} ~= LinB {r['best_linb']:<14s} "
              f"({r['best_recon']}; "
              f"R294-class={r['best_expert']}, {r['best_corpus']}, "
              f"kind={r['best_kind']})")


if __name__ == "__main__":
    main()
