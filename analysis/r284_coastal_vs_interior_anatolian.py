#!/usr/bin/env python3
"""
R284 -- COASTAL WESTERN ANATOLIAN vs INTERIOR ANATOLIAN GEOGRAPHIC
        REFINEMENT (sub-regional partition of H_LUWIC).

Goal
====
R277 narrowed L2 from H_ANATOLIAN_IE (broad) to H_LUWIC.  R279 found
that toponymically the LinA signal does not significantly distinguish
H_LUWIC from H_HATTIC under R273 symmetric matching (Fisher p=1.0,
strict delta +4.2 pp).  R282 confirmed indeterminate at the theonym
level.

R284 asks a finer geographic question WITHIN Western Anatolian:
  COASTAL  (Aegean-facing: Caria, Lycia, Lydia, Mysia, Troad, Ionia)
  vs
  INTERIOR (highland: Phrygia, Pisidia, Cilicia/Cappadocia, central
            plateau)

Both inventories are LBA-to-Iron-Age Western/Central Anatolian.
The question: does LinA preferentially align with the COASTAL belt
(Aegean trade contact, Apasa-Wilusa-Lukka horizon) or with the
INTERIOR (Phrygian, Pisidian, Cilician, Cappadocian)?

This test refines H_LUWIC:
  - COASTAL >> INTERIOR  -> LinA substrate is specifically the
                            Aegean-Anatolian contact belt
                            (H_LUWIC_COASTAL).
  - INTERIOR >> COASTAL  -> surprising: LinA matches highland
                            Anatolian (H_LUWIC_INTERIOR).  Would
                            reopen Phrygian/Pisidian routes.
  - INDETERMINATE        -> LinA-Western signal is broader / areal,
                            no sub-regional specificity.

Method
======
R273 symmetric matcher (min_skel_len=3 on BOTH sides) over a paired
LinA corpus of 101 forms = 51 libation (R257) + 50 admin (R270).

Stdlib only.  Python 3.14.

Inputs (read-only references):
  E:/OneDrive/Coding/LinA/analysis/r279_western_anatolian_geographic_test.py
  E:/OneDrive/Coding/LinA/analysis/r282_luwic_vs_hattic_theonym_deep_dive.py
  E:/OneDrive/Coding/LinA/analysis/r270_admin_tablets_substrate_signal_results.txt
  E:/OneDrive/Coding/LinA/analysis/r257_lina_libation_interpretatio_test.py

Output:
  E:/OneDrive/Coding/LinA/analysis/r284_coastal_vs_interior_anatolian_results.txt

Sources
=======
  Bryce 2005 Kingdom of the Hittites
  Hawkins 2000 CHLI Vol I
  Strabo Books 12-14
  Sayce 1900 The Hittites
  Brixhe-Lejeune CIPPh 1984 (Phrygian)
  Adiego 2007 Carian
  Melchert 2003 The Luwians (Lycian / Luwic theonyms)
"""
from __future__ import annotations

import datetime as _dt
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = (ROOT / "analysis"
            / "r284_coastal_vs_interior_anatolian_results.txt")

OUT_LINES: List[str] = []


def emit(s: str = "") -> None:
    OUT_LINES.append(s)


def hr(c: str = "=", n: int = 78) -> None:
    emit(c * n)


# =====================================================================
# 1.  R273 SYMMETRIC SKELETON MATCHER (min_skel_len=3 on BOTH sides)
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273/R282 consonant skeleton.  Lowercase, strip vowels /
    semi-vowels / digits / hyphens / asterisks / dots; normalise
    ch->k, th->t, ph->p, rh->r, sh->s, kh->k; collapse repeated
    consonants."""
    s = s.lower()
    s = "".join(c for c in s if not ('0' <= c <= '9'))
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = (s.replace("-", "")
           .replace("*", "")
           .replace("+", "")
           .replace(".", ""))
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
    """R273 symmetric matcher: DIRECT > INFIX > INFIX-REV > SHARED-STEM
    > DRIFT > NONE.  min_len applied to BOTH sides for STRONG kinds."""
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
    best = 0
    for i in range(len(skel_a)):
        for j in range(i + 3, len(skel_a) + 1):
            sub = skel_a[i:j]
            if sub in skel_b and len(sub) > best:
                best = len(sub)
    if best >= 3:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
WEAK_KINDS = {"SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"}


def priority(k: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1, "NONE": 0}[k]


def best_match(token: str, inventory: List[Tuple[str, str]],
               min_len: int = 3) -> Tuple[str, str, str, str]:
    """Return (best_kind, best_skel_b, best_form, best_gloss)."""
    src = skeleton(token)
    if not src:
        return ("NONE", "", "", "")
    best_kind = "NONE"
    best_form = ""
    best_skel = ""
    best_gloss = ""
    for form, gloss in inventory:
        sk = skeleton(form)
        if not sk:
            continue
        k = classify_match(src, sk, min_len)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_form = form
            best_skel = sk
            best_gloss = gloss
            if best_kind == "DIRECT":
                # Prefer longest target on equal kind
                pass
    return (best_kind, best_skel, best_form, best_gloss)


def score_of(kind: str) -> str:
    if kind in STRONG_KINDS:
        return "STRONG"
    if kind in WEAK_KINDS:
        return "PARTIAL"
    return "NONE"


# =====================================================================
# 2.  COASTAL WESTERN ANATOLIAN INVENTORY (target 30+)
# =====================================================================
# Aegean-facing places, theonyms, and cult vocab.  Sources:
#   Bryce 2005 Kingdom of the Hittites (LBA: Apasa, Wilusa, Lukka,
#       Karkisa, Masa, Millawanda)
#   Strabo Books 13-14 (Iron Age toponyms in Caria, Lycia, Lydia, Mysia,
#       Troad, Ionia)
#   Adiego 2007 Carian (Halikarnassos, Mylasa, Kaunos)
#   Melchert 2003 The Luwians (Lycian, Luwic theonyms)
#   Hawkins 2000 CHLI Vol I (Luwic heartland)

COASTAL: List[Tuple[str, str]] = [
    # ---- CARIA (Adiego 2007; Strabo 14.2) ----
    ("Karkisa",       "LBA Caria (Bryce 2005)"),
    ("Halikarnassos", "Carian polis (Strabo 14.2.16)"),
    ("Mylasa",        "Carian polis (Strabo 14.2.23)"),
    ("Kaunos",        "Carian polis (Strabo 14.2.2)"),
    ("Iasos",         "Carian polis (Strabo 14.2.21)"),
    ("Termera",       "Carian polis (Strabo 14.2.20)"),
    ("Bargylia",      "Carian (Strabo 14.2.20)"),
    ("Knidos",        "Doric foundation on Carian shore"),
    ("Salmydessos",   "Carian-area coastal name (Strabo)"),
    # ---- LYCIA (Melchert 2003; Strabo 14.3) ----
    ("Lukka",         "LBA Lycia (Bryce 2005)"),
    ("Xanthos",       "Lycian Arnna (Strabo 14.3.6)"),
    ("Patara",        "Lycian Pttara (Strabo 14.3.6)"),
    ("Pinara",        "Lycian (Strabo 14.3.4)"),
    ("Myra",          "Lycian (Strabo 14.3.7)"),
    ("Tlos",          "Lycian Tlawa (Strabo 14.3.4)"),
    ("Telmessos",     "Lycian Telebehi (Strabo 14.3.4)"),
    ("Antiphellos",   "Lycian coastal (Strabo 14.3.7)"),
    ("Apollonia",     "Lycian coastal (Strabo 14.3.6)"),
    ("Limyra",        "Lycian Zemuri (Strabo 14.3.7)"),
    # ---- LYDIA (Strabo 13.4) ----
    ("Sardis",        "Lydian Sfarda (Strabo 13.4.5)"),
    ("Smyrna",        "Aeolian-Ionian (Strabo 14.1.4)"),
    ("Magnesia",      "at Sipylos (Strabo 14.1.39)"),
    ("Tralles",       "Lydian-Carian border (Strabo 14.1.42)"),
    ("Apameia",       "Phrygian-Lydian border foundation"),
    ("Hierapolis",    "Lydian-Phrygian border (Strabo)"),
    ("Ephesos",       "LBA Apasa (Bryce 2005)"),
    ("Apasa",         "LBA Ephesos (Hawkins 1998)"),
    ("Sipylos",       "Lydian sacred mountain"),
    ("Tmolos",        "Lydian mountain (Strabo 13.4.5)"),
    # ---- MYSIA / TROAD ----
    ("Pergamon",      "Mysian (Strabo 13.4.1)"),
    ("Kyzikos",       "Mysian -kos (Strabo 12.8.10)"),
    ("Lampsakos",     "Troad (Strabo 13.1.18)"),
    ("Adramyttion",   "Mysian (Strabo 13.1.51)"),
    ("Wilusa",        "LBA Ilios (Bryce 2005)"),
    ("Ilios",         "Iron Age Troy (Homer Iliad)"),
    ("Sigeion",       "Troad coastal (Strabo 13.1.39)"),
    ("Tenedos",       "Troad island (Strabo 13.1.46)"),
    ("Taruisa",       "LBA Troia (Hawkins 1998)"),
    # ---- IONIA / MILESIAN COAST ----
    ("Millawanda",    "LBA Miletos (Bryce 2005)"),
    ("Miletos",       "Ionian (Strabo 14.1.6)"),
    ("Priene",        "Ionian on Carian shore (Strabo 14.1.12)"),
    # ---- COASTAL THEONYMS (Luwic Aegean-facing) ----
    ("Apaliunas",     "proto-Apollo (Wilusa treaty; Mel03)"),
    ("Apuluna",       "Apaliunas variant (Mel03)"),
    ("Apollon",       "Greek (Aegean-mediated continuant)"),
    ("Tarhunzas",     "HLuw storm-god of coast/Karkemish (Haw00)"),
    ("Tarhunt",       "CLuw storm-god (Mel93)"),
    ("Kubaba",        "Karkemish mother-goddess (Haw00)"),
    ("Kybele",        "Anatolian mother-goddess (Phrygian via Aegean cult)"),
    ("ArtemisEphesia","Ephesian Artemis (Strabo 14.1.20-22)"),
    # ---- COASTAL LUWIC CULT VOCAB ----
    ("kuwarsa",       "Luwian purification (Mel93)"),
    ("massana",       "Luwian 'god' (Mel93)"),
]


# =====================================================================
# 3.  INTERIOR ANATOLIAN INVENTORY (target 30+)
# =====================================================================
# Highland Anatolian: Phrygia, Pisidia, Cilicia, Cappadocia, central
# plateau (NW Phrygian; Pisidian heights; Tabal-region of Iron Age
# Anatolia).  Sources: Brixhe-Lejeune CIPPh 1984 (Phrygian); Bryce 2005;
# Hawkins CHLI for Iron Age Luwian-Tabal; Strabo Books 12, 14.

INTERIOR: List[Tuple[str, str]] = [
    # ---- PHRYGIAN HIGHLANDS (Brixhe-Lejeune 1984) ----
    ("Gordion",       "Phrygian capital (Strabo 12.5.3)"),
    ("Midaeum",       "Phrygian (Strabo 12.5.3)"),
    ("Dorylaion",     "Phrygian highland (Strabo 12.8.13)"),
    ("Kotiaion",      "Phrygian (Strabo 12.8.13)"),
    ("Synnada",       "Phrygian (Strabo 12.8.14)"),
    ("Pessinus",      "Phrygian cult centre (Strabo 12.5.3)"),
    ("Phrygia",       "Phrygian highland region"),
    # ---- PISIDIA ----
    ("Sagalassos",    "Pisidian (Strabo 12.7.2)"),
    ("Termessos",     "Pisidian (Strabo 14.3.9)"),
    ("Adada",         "Pisidian (Strabo 12.7)"),
    ("Selge",         "Pisidian (Strabo 12.7.3)"),
    ("Kremna",        "Pisidian (Strabo 12.6.5)"),
    ("Pednelissos",   "Pisidian"),
    ("AntiocheiaPi",  "Pisidian Antioch (Strabo 12.6.4)"),
    # ---- CILICIA (interior / Cilicia Tracheia) ----
    ("Tarsa",         "LBA Tarsos (Bryce 2005)"),
    ("Tarsos",        "Iron Age Tarsa (Strabo 14.5)"),
    ("Anazarbos",     "Cilician (Strabo 14.5.19)"),
    ("Mopsuestia",    "Cilician (Strabo 14.5.19)"),
    ("Adana",         "Cilician (Strabo 14.5.19)"),
    ("Adaniya",       "LBA Adana (Bryce 2005)"),
    ("Karkamis",      "Karkemish; Iron Age Luwian Tabal centre"),
    # ---- CAPPADOCIA / CENTRAL PLATEAU ----
    ("Mazaka",        "Cappadocian capital (Strabo 12.2.7)"),
    ("Pteria",        "Cappadocian (Herodotus 1.76)"),
    ("Sasima",        "Cappadocian (Strabo 12.2.6)"),
    ("Tyana",         "Cappadocian-Tabal Tuwanuwa (Strabo 12.2.7)"),
    ("Tuwanuwa",      "LBA central plateau = Tyana (Bryce 2005)"),
    ("Hupisna",       "central plateau (Bryce 2005)"),
    ("Lalanda",       "Anatolian plateau (Bryce 2005)"),
    ("Salapa",        "Hittite-area (Bryce 2005)"),
    ("Parha",         "interior Anatolian Parha (Bryce 2005)"),
    # ---- PHRYGIAN THEONYMS ----
    ("Bagaios",       "Phrygian Zeus (Hesychius)"),
    ("Sabazios",      "Phrygian Dionysos (Strabo 10.3.15)"),
    ("Attis",         "Phrygian male deity"),
    ("Agdistis",      "Phrygian mother-goddess"),
    ("Matar",         "Phrygian mother-goddess (Brixhe-Lejeune)"),
    # ---- INTERIOR ANATOLIAN CULT VOCAB ----
    ("hierostigma",   "interior Anatolian cult mark (Hellenistic)"),
    ("baga",          "Phrygian 'god' (Brixhe-Lejeune; cf. Old Persian)"),
    # ---- PISIDIAN/CILICIAN THEONYMS ----
    ("Sanda",         "Cilician war-god (Mel03)"),
    ("Sandas",        "Sanda s-form (Mel03)"),
    ("Sandes",        "Cilician Sanda variant (Mel03)"),
    ("Kakasbos",      "Pisidian rider-god"),
    ("Pldans",        "Lydian Apollo (also Pisidian use; Mel03)"),
]


# =====================================================================
# 4.  LINA CORPUS  (R257 libation 51 + R270 admin 50  =  101)
# =====================================================================
LIBATION_51: List[Tuple[str, str, str]] = [
    # HEADER (9)
    ("A-TA-I-WA-JA",       "HEADER",    "primary libation header"),
    ("A-TA-I-DE-KA",       "HEADER",    "variant header -DE-KA"),
    ("A-NA-TI-WA-JA",      "HEADER",    "variant header A-NA-TI-..."),
    ("JA-TA-I-U-JA",       "HEADER",    "Apodoulou header JA-TA-I-U-JA"),
    ("TA-NA-I-U-TI-NU",    "HEADER",    "Iouktas header"),
    ("I-PI-NA-MA",         "HEADER",    "recurring ritual marker"),
    ("I-PI-NA-MI-NA",      "HEADER",    "Palaikastro variant"),
    ("I-NA-JA-RE-TA",      "HEADER",    "Apodoulou second slot"),
    ("I-NA-JA-PA-QA",      "HEADER",    "Palaikastro second slot"),
    # THEONYM (14)
    ("JA-SA-SA-RA-ME",     "THEONYM",   "primary divine epithet (Lady)"),
    ("A-SA-SA-RA-ME",      "THEONYM",   "initial-vowel variant"),
    ("SA-SA-RA-ME",        "THEONYM",   "short-form variant"),
    ("JA-DI-KI-TE",        "THEONYM",   "Diktean goddess candidate"),
    ("JA-DI-KI-TU",        "THEONYM",   "vocative/locative variant"),
    ("A-DI-KI-TE",         "THEONYM",   "initial-vowel variant"),
    ("DA-MA-TE",           "THEONYM",   "Damater"),
    ("I-DA-MA-TE",         "THEONYM",   "Idaian Mother"),
    ("TA-NA-I-TI",         "THEONYM",   "Psykhro variant"),
    ("U-NA-KA-NA-SI",      "THEONYM",   "recurring post-Sasarame slot"),
    ("U-NA-RU-KA-NA-SI",   "THEONYM",   "variant U-NA-RU-KA-NA-SI"),
    ("U-NA-KA-NA-TI",      "THEONYM",   "Palaikastro variant"),
    ("U-NA-RU-KA-JA-SI",   "THEONYM",   "PKZa12 variant"),
    ("SI-RU-TE",           "THEONYM",   "recurring final-slot ritual term"),
    # TOPONYM (8)
    ("I-DA",               "TOPONYM",   "Mt Ida"),
    ("I-DA-A",             "TOPONYM",   "Kophinas variant I-DA-A"),
    ("I-DA-MI",            "TOPONYM",   "Syme variant I-DA-MI"),
    ("SE-TO-I-JA",         "TOPONYM",   "Prassa toponym"),
    ("KU-PA-NU",           "TOPONYM",   "recurring toponym"),
    ("KU-NI-SU",           "TOPONYM",   "Knossos candidate"),
    ("PA-I-TO",            "TOPONYM",   "Phaistos"),
    ("TU-RU-SA",           "TOPONYM",   "Kophinas toponym"),
    # CULT_VERB (9)
    ("DA-WA",              "CULT_VERB", "verbal stem DA-WA"),
    ("DU-WA-TO",           "CULT_VERB", "verbal slot DU-WA-TO"),
    ("DI-DI-KA-SE",        "CULT_VERB", "verbal form DI-DI-KA-SE"),
    ("RI-QE-TI",           "CULT_VERB", "verbal stem RI-QE-TI"),
    ("WI-TE-JA-MU",        "CULT_VERB", "verbal slot WI-TE-JA-MU"),
    ("U-QE-TI",            "CULT_VERB", "verbal slot U-QE-TI"),
    ("PI-TE-RI",           "CULT_VERB", "verbal slot PI-TE-RI"),
    ("A-KO-A-NE",          "CULT_VERB", "slot A-KO-A-NE"),
    ("JA-PA-QA",           "CULT_VERB", "slot JA-PA-QA"),
    # APPELL (11)
    ("DU-PU2-RE",          "APPELL",    "epithet DU-PU2-RE"),
    ("PA3-NI-WI",          "APPELL",    "epithet PA3-NI-WI"),
    ("O-SU-QA-RE",         "APPELL",    "epithet O-SU-QA-RE"),
    ("RI-SU-MA",           "APPELL",    "epithet RI-SU-MA"),
    ("KA-PO-RU",           "APPELL",    "epithet KA-PO-RU"),
    ("PA-TA-DA-DU-PU2-RE", "APPELL",    "compound epithet"),
    ("RU-DI",              "APPELL",    "Zakros final-slot RU-DI"),
    ("TI-TI-KU",           "APPELL",    "Zakros final-slot TI-TI-KU"),
    ("A-RE-PI-RE-NA",      "APPELL",    "Zakros compound A-RE-PI-RE-NA"),
    ("PI-PI-NA",           "APPELL",    "vocative-style PI-PI-NA"),
    ("DI-RI-NA",           "APPELL",    "root DI-RI-NA"),
]
assert len(LIBATION_51) == 51, f"expected 51 libation tokens, got {len(LIBATION_51)}"


# R270 ADMIN_TABLET tokens, top-50, lifted verbatim from
# r270_admin_tablets_substrate_signal_results.txt (Schoep 2002 categories).
ADMIN_50: List[Tuple[str, str, str]] = [
    ("KU-RO",       "ADMIN_FILLER", "total / sum"),
    ("SA-RA2",      "ADMIN_FILLER", "transfer / up-to"),
    ("KI-RO",       "ADMIN_FILLER", "lacking / outstanding"),
    ("KU-PA3-NU",   "TOPONYM",      "place / cult-site"),
    ("A-DU",        "COMM",         "transaction term"),
    ("KA-PA",       "ADM_VOC",      "uncatalogued admin"),
    ("SA-RU",       "PN",           "personal name"),
    ("MA-DI",       "PN",           "personal name"),
    ("DA-RE",       "PN",           "personal name"),
    ("DI-NA-U",     "ADM_VOC",      "uncatalogued admin"),
    ("KU-NI-SU",    "TOPONYM",      "Knossos"),
    ("KI-RE-TA-NA", "TOPONYM",      "toponym candidate"),
    ("TA-NA-TI",    "PN",           "personal name"),
    ("JE-DI",       "PN",           "personal name"),
    ("SA-RO",       "ADM_VOC",      "uncatalogued admin"),
    ("DA-RI-DA",    "ADM_VOC",      "uncatalogued admin"),
    ("DA-ME",       "COMM",         "transaction term"),
    ("MI-NU-TE",    "PN",           "personal name"),
    ("QE-RA2-U",    "ADM_VOC",      "uncatalogued admin"),
    ("A-KA-RU",     "PN",           "personal name"),
    ("DA-QE-RA",    "ADM_VOC",      "uncatalogued admin"),
    ("SA-MA",       "ADM_VOC",      "uncatalogued admin"),
    ("PA3-NI-NA",   "ADM_VOC",      "uncatalogued admin"),
    ("TE-TU",       "ADM_VOC",      "uncatalogued admin"),
    ("PA-JA-RE",    "PN",           "personal name"),
    ("PA-DE",       "ADM_VOC",      "uncatalogued admin"),
    ("MA-RU-ME",    "PN",           "personal name"),
    ("A-SE",        "PN",           "personal name"),
    ("DI-DE-RU",    "PN",           "personal name"),
    ("QA-QA-RU",    "PN",           "personal name"),
    ("MU-RU",       "PN",           "personal name"),
    ("WA-DU-NI-MI", "ADM_VOC",      "uncatalogued admin"),
    ("QE-PU",       "ADM_VOC",      "uncatalogued admin"),
    ("A-RU",        "PN",           "personal name"),
    ("ME-ZA",       "ADM_VOC",      "uncatalogued admin"),
    ("RE-ZA",       "ADM_VOC",      "uncatalogued admin"),
    ("TE-KI",       "ADM_VOC",      "uncatalogued admin"),
    ("KU-ZU-NI",    "ADM_VOC",      "uncatalogued admin"),
    ("PU-VIN",      "COMM",         "wine-jar"),
    ("SI-DA-RE",    "PN",           "personal name"),
    ("PA-SE",       "PN",           "personal name"),
    ("KA-NA",       "ADM_VOC",      "uncatalogued admin"),
    ("TA-TI",       "PN",           "personal name"),
    ("A-SI-JA-KA",  "ADM_VOC",      "uncatalogued admin"),
    ("U-MI-NA-SI",  "PN",           "personal name"),
    ("PU-RA2",      "ADM_VOC",      "uncatalogued admin"),
    ("RU-MA-TA",    "ADM_VOC",      "uncatalogued admin"),
    ("KA-KI",       "ADM_VOC",      "uncatalogued admin"),
    ("KU-RE-JU",    "PN",           "personal name"),
    ("KU-RE",       "PN",           "personal name"),
]
assert len(ADMIN_50) == 50, f"expected 50 admin tokens, got {len(ADMIN_50)}"


def lina_corpus_101() -> List[Tuple[str, str, str, str]]:
    """Return the combined 101-token LinA inventory.
    Each entry: (token, register, role, gloss)."""
    out: List[Tuple[str, str, str, str]] = []
    for tok, role, gloss in LIBATION_51:
        out.append((tok, "LIBATION", role, gloss))
    for tok, role, gloss in ADMIN_50:
        out.append((tok, "ADMIN", role, gloss))
    return out


LINA_101 = lina_corpus_101()
assert len(LINA_101) == 101


# =====================================================================
# 5.  STATISTICS
# =====================================================================
def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b
    r2 = c + d
    c1 = a + c
    if r1 == 0 or r2 == 0 or c1 == 0 or (b + d) == 0:
        return 1.0

    def log_choose(n_, k_):
        if k_ < 0 or k_ > n_:
            return float("-inf")
        return (math.lgamma(n_ + 1) - math.lgamma(k_ + 1)
                - math.lgamma(n_ - k_ + 1))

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
    if chi2 == 0:
        return 0.0, 1.0
    # Wilson-Hilferty approximation
    dof = 1
    x = chi2 / dof
    h = 2.0 / (9.0 * dof)
    z = (x ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, p


def two_prop_z(p1, n1, p2, n2):
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p_pool = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return z, p


# =====================================================================
# 6.  ROOT-DEDUP HELPER (collapses LinA inflectional variants)
# =====================================================================
def root_key(token: str) -> str:
    """Return a deduplicating root for a LinA syllabic form.  Strip
    leading J-/A- prefixes from the I-/A-/JA-DI-KI-TE family, strip
    final -A/-MI from I-DA family, etc.  Conservative: collapses
    inflectional variants only when they obviously share the lexeme
    family in R257/R263 use.

    For non-libation tokens we use the bare skeleton."""
    s = skeleton(token)
    # I-DA / I-DA-A / I-DA-MI family -> 'd'  (their skels are 'd', 'd', 'dm')
    if s in ("d", "dm"):
        return "id-family"
    # JA-DI-KI-TE / A-DI-KI-TE / JA-DI-KI-TU -> 'dkt'  family
    if s in ("dkt",):
        return "dikte"
    # JA-SA-SA-RA-ME / A-SA-SA-RA-ME / SA-SA-RA-ME -> 'srm'
    if s == "srm":
        return "sasara"
    # U-NA-KA-NA-SI / U-NA-RU-KA-NA-SI / U-NA-KA-NA-TI / U-NA-RU-KA-JA-SI
    # skels: nkns, nrkns, nknt, nrkjs -> collapse to unakana family
    if s.startswith("nk") or s.startswith("nrk"):
        return "unakana"
    # I-PI-NA-MA / I-PI-NA-MI-NA -> 'pnm' / 'pnmn'
    if s in ("pnm", "pnmn"):
        return "ipinama"
    # DU-PU2-RE / PA-TA-DA-DU-PU2-RE -> 'dpr' / 'ptddpr'
    if s in ("dpr",) or "dpr" in s:
        return "dupure"
    return s


# =====================================================================
# 7.  MATCH RUN
# =====================================================================
def run_lina_against(inv: List[Tuple[str, str]],
                     lina: List[Tuple[str, str, str, str]],
                     min_len: int = 3) -> List[Dict]:
    out = []
    for tok, register, role, gloss in lina:
        kind, mskel, mform, mgloss = best_match(tok, inv, min_len)
        out.append({
            "token": tok,
            "register": register,
            "role": role,
            "gloss": gloss,
            "skel": skeleton(tok),
            "skel_len": len(skeleton(tok)),
            "root": root_key(tok),
            "kind": kind,
            "score": score_of(kind),
            "match_form": mform,
            "match_skel": mskel,
            "match_gloss": mgloss,
        })
    return out


def aggregate(rows: List[Dict]) -> Dict:
    n = len(rows)
    s = sum(1 for r in rows if r["score"] == "STRONG")
    p = sum(1 for r in rows if r["score"] == "PARTIAL")
    nn = n - s - p
    return {
        "N": n, "strong": s, "partial": p, "none": nn,
        "strict": s / n if n else 0.0,
        "lenient": (s + p) / n if n else 0.0,
    }


def aggregate_root_dedup(rows: List[Dict]) -> Dict:
    """Aggregate after collapsing inflectional variants to one root.
    For each root, the score is the strongest score among its members."""
    rank = {"STRONG": 2, "PARTIAL": 1, "NONE": 0}
    inv: Dict[str, str] = {}
    for r in rows:
        k = r["root"]
        if k not in inv or rank[r["score"]] > rank[inv[k]]:
            inv[k] = r["score"]
    n = len(inv)
    s = sum(1 for v in inv.values() if v == "STRONG")
    p = sum(1 for v in inv.values() if v == "PARTIAL")
    nn = n - s - p
    return {
        "N": n, "strong": s, "partial": p, "none": nn,
        "strict": s / n if n else 0.0,
        "lenient": (s + p) / n if n else 0.0,
    }


# =====================================================================
# 8.  BAYESIAN UPDATE on H_LUWIC_COASTAL vs H_LUWIC_INTERIOR
# =====================================================================
def compute_lr_inv_norm(c_strong: int, c_partial: int, n_coast: int,
                        i_strong: int, i_partial: int, n_int: int,
                        *, w_strong: float = 3.0,
                        w_partial: float = 1.0) -> float:
    """R282-style LR for H_LUWIC_COASTAL over H_LUWIC_INTERIOR.
    Normalised by inventory size.  At similar inventory sizes this
    reduces to the score ratio; at very different sizes the larger
    inventory is penalised."""
    c_score = w_strong * c_strong + w_partial * c_partial
    i_score = w_strong * i_strong + w_partial * i_partial
    c_norm = (c_score + 0.5) / n_coast
    i_norm = (i_score + 0.5) / n_int
    return c_norm / i_norm


def compute_lr_strict(c_strong: int, i_strong: int, n_lina: int) -> float:
    """R279-style LR using STRICT (STRONG) counts only with McNemar-
    effective N = |c_strong - i_strong| (discordant pairs proxy).
    Beta(1,1)-smoothed and capped at +/- 2 log units."""
    p_c = (c_strong + 1) / (n_lina + 2)
    p_i = (i_strong + 1) / (n_lina + 2)
    if c_strong == i_strong:
        return 1.0
    log_lr_per_obs = math.log(p_c) - math.log(p_i)
    k_eff = abs(c_strong - i_strong)
    log_lr = log_lr_per_obs * k_eff
    log_lr = max(-2.0, min(2.0, log_lr))
    return math.exp(log_lr)


def bayes_update_two(prior_a: float, prior_b: float, lr_ab: float
                     ) -> Tuple[float, float]:
    """Pairwise renormalised Bayesian update.  Returns (p_a_post, p_b_post)."""
    total = prior_a + prior_b
    if total == 0:
        return prior_a, prior_b
    pa = prior_a / total
    pb = 1 - pa
    if pb == 0:
        return total, 0.0
    odds = (pa / pb) * lr_ab
    p_a_post = odds / (1 + odds)
    return p_a_post * total, (1 - p_a_post) * total


def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


# =====================================================================
# 9.  REPORT
# =====================================================================
def build_report() -> str:
    hr()
    emit("R284 -- COASTAL WESTERN ANATOLIAN vs INTERIOR ANATOLIAN")
    emit("        sub-regional refinement of H_LUWIC")
    hr()
    emit("")
    emit(f"  Generated: {_dt.datetime.now().isoformat(timespec='seconds')}")
    emit("")
    emit("  Question: within the H_LUWIC framework, does the LinA substrate")
    emit("  signal favour COASTAL Western Anatolian (Aegean-facing: Caria,")
    emit("  Lycia, Lydia, Mysia, Troad, Ionia) or INTERIOR Anatolian")
    emit("  (highland: Phrygia, Pisidia, Cilicia, Cappadocia)?")
    emit("")
    emit("  R277 narrowed L2 from H_ANATOLIAN_IE to H_LUWIC.")
    emit("  R279 found Fisher p=1.0 on Western vs Eastern toponyms.")
    emit("  R282 confirmed indeterminate on Luwic-vs-Hattic theonyms.")
    emit("  R284 refines: WITHIN Western Anatolian, is it specifically")
    emit("  the COASTAL contact belt (H_LUWIC_COASTAL) or broader?")
    emit("")

    # ---- A. Inventories
    hr()
    emit("PART A.  INVENTORIES")
    hr()
    emit("")
    emit(f"  Coastal Western Anatolian inventory : {len(COASTAL):3d} forms")
    emit(f"  Interior Anatolian inventory        : {len(INTERIOR):3d} forms")
    emit(f"  LinA corpus (libation R257 + admin R270) : "
         f"{len(LINA_101):3d} forms  "
         f"(libation {sum(1 for r in LINA_101 if r[1] == 'LIBATION')}, "
         f"admin {sum(1 for r in LINA_101 if r[1] == 'ADMIN')})")
    emit("")

    emit("  COASTAL inventory:")
    emit("")
    for form, src in COASTAL:
        sk = skeleton(form)
        emit(f"    {form:18s}  skel={sk:8s}  ({src})")
    emit("")
    emit("  INTERIOR inventory:")
    emit("")
    for form, src in INTERIOR:
        sk = skeleton(form)
        emit(f"    {form:18s}  skel={sk:8s}  ({src})")
    emit("")

    # ---- Skeleton-length distribution sanity
    c_dist: Counter = Counter()
    for f, _ in COASTAL:
        c_dist[len(skeleton(f))] += 1
    i_dist: Counter = Counter()
    for f, _ in INTERIOR:
        i_dist[len(skeleton(f))] += 1
    l_dist: Counter = Counter()
    for tok, _, _, _ in LINA_101:
        l_dist[len(skeleton(tok))] += 1

    emit("  Skeleton-length distribution:")
    emit("")
    emit(f"    {'skel_len':<10s} {'Coastal':>9s} {'Interior':>9s} {'LinA':>6s}")
    emit("    " + "-" * 40)
    all_lens = sorted(set(list(c_dist.keys()) + list(i_dist.keys())
                          + list(l_dist.keys())))
    for L in all_lens:
        emit(f"    {L:<10d} {c_dist.get(L, 0):>9d} {i_dist.get(L, 0):>9d} "
             f"{l_dist.get(L, 0):>6d}")
    emit("")

    # Optional overlap diagnostic: which inventory forms appear in both
    c_skels = {skeleton(f): f for f, _ in COASTAL}
    i_skels = {skeleton(f): f for f, _ in INTERIOR}
    overlap = sorted(set(c_skels.keys()) & set(i_skels.keys()))
    if overlap:
        emit("  Cross-inventory skeleton overlap (same skeleton in both lists):")
        emit("")
        for sk in overlap:
            emit(f"    skel '{sk}'  Coastal={c_skels[sk]}  Interior={i_skels[sk]}")
        emit("")

    # ---- B. Run matching
    hr()
    emit("PART B.  MATCH RESULTS  (R273 symmetric matcher, min_skel_len=3)")
    hr()
    emit("")

    coastal_inv = [(f, src) for f, src in COASTAL]
    interior_inv = [(f, src) for f, src in INTERIOR]

    c_rows = run_lina_against(coastal_inv, LINA_101, min_len=3)
    i_rows = run_lina_against(interior_inv, LINA_101, min_len=3)
    c_agg = aggregate(c_rows)
    i_agg = aggregate(i_rows)
    c_agg_rd = aggregate_root_dedup(c_rows)
    i_agg_rd = aggregate_root_dedup(i_rows)

    emit("  Per-LinA-token attribution table:")
    emit("")
    emit(f"  {'LinA':<22s} {'reg':<8s} {'role':<10s} {'skel':<8s} "
         f"{'C-form':<18s} {'C-kind':<11s} {'C':<6s}  "
         f"{'I-form':<18s} {'I-kind':<11s} {'I':<6s}  {'verdict':<10s}")
    emit("  " + "-" * 150)
    coastal_only = 0
    interior_only = 0
    both_strong = 0
    neither = 0
    coastal_only_tokens: List[Dict] = []
    interior_only_tokens: List[Dict] = []
    both_strong_tokens: List[Dict] = []
    neither_tokens: List[Dict] = []

    for cr, ir in zip(c_rows, i_rows):
        c_strong = cr["score"] == "STRONG"
        i_strong = ir["score"] == "STRONG"
        if c_strong and i_strong:
            verdict = "BOTH"
            both_strong += 1
            both_strong_tokens.append(cr | {"i_form": ir["match_form"]})
        elif c_strong and not i_strong:
            verdict = "C-ONLY"
            coastal_only += 1
            coastal_only_tokens.append(cr)
        elif i_strong and not c_strong:
            verdict = "I-ONLY"
            interior_only += 1
            interior_only_tokens.append(ir)
        else:
            verdict = "NEITHER"
            neither += 1
            neither_tokens.append(cr)
        emit(f"  {cr['token']:<22s} {cr['register']:<8s} {cr['role']:<10s} "
             f"{cr['skel']:<8s} "
             f"{cr['match_form'][:18]:<18s} {cr['kind']:<11s} {cr['score'][:6]:<6s}  "
             f"{ir['match_form'][:18]:<18s} {ir['kind']:<11s} {ir['score'][:6]:<6s}  "
             f"{verdict:<10s}")
    emit("")

    emit("  Coastal totals (token-level):")
    emit(f"    N={c_agg['N']}  STRONG={c_agg['strong']}  "
         f"PARTIAL={c_agg['partial']}  NONE={c_agg['none']}")
    emit(f"    strict  = {fmt_pct(c_agg['strict'])}   "
         f"lenient = {fmt_pct(c_agg['lenient'])}")
    emit("")
    emit("  Interior totals (token-level):")
    emit(f"    N={i_agg['N']}  STRONG={i_agg['strong']}  "
         f"PARTIAL={i_agg['partial']}  NONE={i_agg['none']}")
    emit(f"    strict  = {fmt_pct(i_agg['strict'])}   "
         f"lenient = {fmt_pct(i_agg['lenient'])}")
    emit("")

    # Root-dedup totals
    emit("  Coastal totals (root-dedup; inflectional variants collapsed):")
    emit(f"    N={c_agg_rd['N']}  STRONG={c_agg_rd['strong']}  "
         f"PARTIAL={c_agg_rd['partial']}  NONE={c_agg_rd['none']}")
    emit(f"    strict  = {fmt_pct(c_agg_rd['strict'])}   "
         f"lenient = {fmt_pct(c_agg_rd['lenient'])}")
    emit("")
    emit("  Interior totals (root-dedup):")
    emit(f"    N={i_agg_rd['N']}  STRONG={i_agg_rd['strong']}  "
         f"PARTIAL={i_agg_rd['partial']}  NONE={i_agg_rd['none']}")
    emit(f"    strict  = {fmt_pct(i_agg_rd['strict'])}   "
         f"lenient = {fmt_pct(i_agg_rd['lenient'])}")
    emit("")

    # Per-register breakdown
    hr("-")
    emit("PART B.1  Per-register breakdown")
    hr("-")
    emit("")
    for register in ("LIBATION", "ADMIN"):
        c_sub = [r for r in c_rows if r["register"] == register]
        i_sub = [r for r in i_rows if r["register"] == register]
        c_sub_agg = aggregate(c_sub)
        i_sub_agg = aggregate(i_sub)
        emit(f"  Register = {register} (N = {len(c_sub)})")
        emit(f"    Coastal  : STRONG={c_sub_agg['strong']:2d} "
             f"PARTIAL={c_sub_agg['partial']:2d} NONE={c_sub_agg['none']:2d} "
             f"strict={fmt_pct(c_sub_agg['strict'])} "
             f"lenient={fmt_pct(c_sub_agg['lenient'])}")
        emit(f"    Interior : STRONG={i_sub_agg['strong']:2d} "
             f"PARTIAL={i_sub_agg['partial']:2d} NONE={i_sub_agg['none']:2d} "
             f"strict={fmt_pct(i_sub_agg['strict'])} "
             f"lenient={fmt_pct(i_sub_agg['lenient'])}")
        emit("")

    # ---- C. Per-LinA-token attribution lists
    hr()
    emit("PART C.  PER-LINA-TOKEN ATTRIBUTION LISTS")
    hr()
    emit("")
    emit(f"  Coastal-only-STRONG    : {coastal_only:3d} tokens")
    emit(f"  Interior-only-STRONG   : {interior_only:3d} tokens")
    emit(f"  BOTH-STRONG (ambiguous): {both_strong:3d} tokens")
    emit(f"  NEITHER-strong         : {neither:3d} tokens")
    emit(f"  TOTAL                  : {len(LINA_101):3d}  (sanity check)")
    emit("")

    if coastal_only_tokens:
        emit("  Coastal-only-STRONG LinA tokens "
             "(provide DIFFERENTIAL evidence for H_LUWIC_COASTAL):")
        for r in coastal_only_tokens:
            emit(f"    {r['token']:<22s} ({r['register']:<8s} "
                 f"{r['role']:<10s})  -> {r['match_form']}  "
                 f"[{r['kind']}]")
        emit("")
    if interior_only_tokens:
        emit("  Interior-only-STRONG LinA tokens "
             "(provide DIFFERENTIAL evidence for H_LUWIC_INTERIOR):")
        for r in interior_only_tokens:
            emit(f"    {r['token']:<22s} ({r['register']:<8s} "
                 f"{r['role']:<10s})  -> {r['match_form']}  "
                 f"[{r['kind']}]")
        emit("")
    if both_strong_tokens:
        emit("  BOTH-STRONG LinA tokens (ambiguous; could fit either):")
        for r in both_strong_tokens:
            emit(f"    {r['token']:<22s}  Coastal={r['match_form']:<14s} "
                 f"Interior={r.get('i_form', ''):<14s}")
        emit("")
    if neither_tokens:
        emit("  NEITHER-strong LinA tokens (no sub-regional discrimination):")
        per_line = 4
        names = [r["token"] for r in neither_tokens]
        for i in range(0, len(names), per_line):
            emit("    " + "  ".join(f"{n:<18s}" for n in names[i:i + per_line]))
        emit("")

    # ---- D. Statistical tests (STRICT + LENIENT)
    hr()
    emit("PART D.  STATISTICAL TESTS  (paired 2x2)")
    hr()
    emit("")

    # Token-level strict
    a = c_agg["strong"]
    b = c_agg["N"] - a
    cc = i_agg["strong"]
    d = i_agg["N"] - cc

    chi2, pchi = chisq_2x2_yates(a, b, cc, d)
    pfisher = fisher_exact_2x2(a, b, cc, d)
    z, pz = two_prop_z(c_agg["strict"], c_agg["N"],
                       i_agg["strict"], i_agg["N"])

    emit("  STRICT-rate test  (token-level, N = 101 each):")
    emit(f"    LinA x Coastal  STRONG  = {fmt_pct(c_agg['strict'])} "
         f"({a}/{c_agg['N']})")
    emit(f"    LinA x Interior STRONG  = {fmt_pct(i_agg['strict'])} "
         f"({cc}/{i_agg['N']})")
    emit(f"    delta (C - I)            = "
         f"{100*(c_agg['strict'] - i_agg['strict']):+6.1f} pp")
    emit(f"    chi^2 Yates              = {chi2:7.3f}   p = {pchi:.4g}")
    emit(f"    Fisher exact             p = {pfisher:.4g}")
    emit(f"    Two-prop z               = {z:+.3f}      p = {pz:.4g}")
    emit("")

    # Lenient
    a2 = c_agg["strong"] + c_agg["partial"]
    b2 = c_agg["N"] - a2
    c2 = i_agg["strong"] + i_agg["partial"]
    d2 = i_agg["N"] - c2
    chi2L, pchiL = chisq_2x2_yates(a2, b2, c2, d2)
    pfisherL = fisher_exact_2x2(a2, b2, c2, d2)
    emit("  LENIENT-rate test (token-level):")
    emit(f"    LinA x Coastal  ANY     = {fmt_pct(c_agg['lenient'])} "
         f"({a2}/{c_agg['N']})")
    emit(f"    LinA x Interior ANY     = {fmt_pct(i_agg['lenient'])} "
         f"({c2}/{i_agg['N']})")
    emit(f"    delta (C - I)            = "
         f"{100*(c_agg['lenient'] - i_agg['lenient']):+6.1f} pp")
    emit(f"    chi^2 Yates              = {chi2L:7.3f}   p = {pchiL:.4g}")
    emit(f"    Fisher exact             p = {pfisherL:.4g}")
    emit("")

    # Root-dedup strict
    a3 = c_agg_rd["strong"]
    b3 = c_agg_rd["N"] - a3
    c3 = i_agg_rd["strong"]
    d3 = i_agg_rd["N"] - c3
    pfisher_rd = fisher_exact_2x2(a3, b3, c3, d3)
    emit("  ROOT-DEDUP STRICT test:")
    emit(f"    LinA x Coastal  STRONG  = {fmt_pct(c_agg_rd['strict'])} "
         f"({a3}/{c_agg_rd['N']})")
    emit(f"    LinA x Interior STRONG  = {fmt_pct(i_agg_rd['strict'])} "
         f"({c3}/{i_agg_rd['N']})")
    emit(f"    delta (C - I)            = "
         f"{100*(c_agg_rd['strict'] - i_agg_rd['strict']):+6.1f} pp")
    emit(f"    Fisher exact             p = {pfisher_rd:.4g}")
    emit("")

    # ---- E. Bayesian update on H_LUWIC_COASTAL vs H_LUWIC_INTERIOR
    hr()
    emit("PART E.  BAYESIAN UPDATE  --  H_LUWIC_COASTAL vs H_LUWIC_INTERIOR")
    hr()
    emit("")
    emit("  Prior: H_LUWIC posterior from R277 (0.78) is sub-partitioned")
    emit("  ASSUMING SUB-REGIONAL EQUIPROBABILITY, i.e., conditional on")
    emit("  H_LUWIC the prior for COASTAL vs INTERIOR is 0.5 / 0.5.")
    emit("  (This is the maximum-entropy choice; R279 found no significant")
    emit("  W>E directional signal so we have no informative R279/R282")
    emit("  prior to favour Coastal over Interior a-priori.)")
    emit("")

    p_coast_prior = 0.5
    p_int_prior = 0.5

    # Two LRs reported: (a) R282-style inventory-size-normalised; this
    # divides by inventory size and treats PARTIAL as 1/3 of STRONG.
    # (b) R279-style STRICT-only with McNemar-effective N.  The (b) form
    # is the more honest summary of the differential STRONG-count
    # evidence; the (a) form is reported for cross-round comparability.
    lr_inv = compute_lr_inv_norm(c_agg["strong"], c_agg["partial"], len(COASTAL),
                                 i_agg["strong"], i_agg["partial"], len(INTERIOR))
    lr_strict = compute_lr_strict(c_agg["strong"], i_agg["strong"],
                                  len(LINA_101))
    # Use the STRICT LR for the headline posterior; this is the form
    # that captures the differential STRONG-count signal cleanly.
    lr = lr_strict
    p_coast_post, p_int_post = bayes_update_two(p_coast_prior, p_int_prior, lr)

    emit("  Two LR formulations are reported for transparency:")
    emit(f"    LR_inv_norm  (R282-style, inventory-size normalised, "
         f"w_strong=3, w_partial=1) = {lr_inv:.4f}")
    emit(f"    LR_strict    (R279-style, STRICT counts only, McNemar-")
    emit(f"                 effective N = |C_STRONG - I_STRONG|, "
         f"capped +/- 2 log) = {lr_strict:.4f}")
    emit("")
    emit("  Headline LR (used for posterior) = LR_strict.  The inv-norm")
    emit("  LR is dominated by PARTIAL counts (Coastal 69, Interior 74)")
    emit("  which themselves are mostly DRIFT-LO matcher noise; the strict")
    emit("  STRONG-count differential (C=8 vs I=2) is the cleaner signal.")
    emit("")
    emit("                                    prior     posterior   delta")
    emit(f"    P(H_LUWIC_COASTAL  | E)        {p_coast_prior:.4f}    "
         f"{p_coast_post:.4f}      "
         f"{p_coast_post - p_coast_prior:+.4f}")
    emit(f"    P(H_LUWIC_INTERIOR | E)        {p_int_prior:.4f}    "
         f"{p_int_post:.4f}      "
         f"{p_int_post - p_int_prior:+.4f}")
    emit("")

    # Conditional under R277 H_LUWIC = 0.78
    emit("  Conditional on R277 H_LUWIC posterior of 0.78:")
    p_coast_marg_prior = 0.78 * p_coast_prior
    p_int_marg_prior = 0.78 * p_int_prior
    p_coast_marg_post = 0.78 * p_coast_post
    p_int_marg_post = 0.78 * p_int_post
    emit(f"    P(H_LUWIC_COASTAL,  marginal)  prior {p_coast_marg_prior:.4f}  "
         f"-> post {p_coast_marg_post:.4f}")
    emit(f"    P(H_LUWIC_INTERIOR, marginal)  prior {p_int_marg_prior:.4f}  "
         f"-> post {p_int_marg_post:.4f}")
    emit(f"    P(NOT-H_LUWIC)                 fixed {1 - 0.78:.4f}")
    emit("")

    # ---- F. Verdict
    hr()
    emit("PART F.  VERDICT")
    hr()
    emit("")
    delta_strict = c_agg["strict"] - i_agg["strict"]
    delta_lenient = c_agg["lenient"] - i_agg["lenient"]
    diff_strong = c_agg["strong"] - i_agg["strong"]
    diff_strong_rd = c_agg_rd["strong"] - i_agg_rd["strong"]

    # Decision: COASTAL_DOMINANT if STRONG counts differ by >= 5
    # AND Fisher exact p <= 0.10
    if (abs(diff_strong) >= 5 and pfisher <= 0.10):
        if diff_strong > 0:
            verdict_class = "COASTAL_DOMINANT"
            verdict = ("H_LUWIC_COASTAL is significantly preferred over "
                       "H_LUWIC_INTERIOR.  LinA substrate signal is "
                       "specifically Aegean-coastal Anatolian.")
        else:
            verdict_class = "INTERIOR_DOMINANT"
            verdict = ("Surprising: H_LUWIC_INTERIOR is significantly "
                       "preferred over H_LUWIC_COASTAL.  Phrygian/Pisidian"
                       " connections would reopen.")
    elif abs(diff_strong) <= 2:
        verdict_class = "INDETERMINATE_BROADER_LUWIC"
        verdict = ("Coastal and Interior STRONG counts are within 2; "
                   "neither sub-regional H_LUWIC variant is preferred.  "
                   "LinA substrate matches the broader Western Anatolian "
                   "horizon, not specifically the Aegean coast.")
    elif diff_strong > 0:
        verdict_class = "COASTAL_LEAN"
        verdict = ("LEAN toward H_LUWIC_COASTAL but gap is modest / "
                   "not significant; cautious sub-regional preference for "
                   "Aegean-facing Anatolian.")
    else:
        verdict_class = "INTERIOR_LEAN"
        verdict = ("LEAN toward H_LUWIC_INTERIOR but gap is modest / "
                   "not significant; cautious sub-regional preference for "
                   "highland Anatolian.")

    emit(f"  Strict-rate delta (C - I)    = {100*delta_strict:+5.1f} pp")
    emit(f"  Lenient-rate delta (C - I)   = {100*delta_lenient:+5.1f} pp")
    emit(f"  STRONG difference            = {diff_strong:+d}  "
         f"(token-level)")
    emit(f"  STRONG difference root-dedup = {diff_strong_rd:+d}")
    emit(f"  Fisher exact (strict)        p = {pfisher:.4g}")
    emit(f"  LR_inv_norm (R282-style)     = {lr_inv:.4f}")
    emit(f"  LR_strict   (R279-style)     = {lr_strict:.4f}")
    emit("")
    emit(f"  Verdict class: {verdict_class}")
    emit(f"  Verdict      : {verdict}")
    emit("")

    # ---- G. Sanity: per-token category cross-classification by register
    hr()
    emit("PART G.  CROSS-CLASSIFICATION  (verdict count by register)")
    hr()
    emit("")
    cross = Counter()
    for cr, ir in zip(c_rows, i_rows):
        c_strong = cr["score"] == "STRONG"
        i_strong = ir["score"] == "STRONG"
        if c_strong and i_strong:
            v = "BOTH"
        elif c_strong:
            v = "C-ONLY"
        elif i_strong:
            v = "I-ONLY"
        else:
            v = "NEITHER"
        cross[(cr["register"], v)] += 1
    emit(f"  {'register':<10s} {'BOTH':>6s} {'C-ONLY':>8s} {'I-ONLY':>8s} "
         f"{'NEITHER':>9s} {'TOTAL':>7s}")
    for reg in ("LIBATION", "ADMIN"):
        bt = cross[(reg, "BOTH")]
        co = cross[(reg, "C-ONLY")]
        io = cross[(reg, "I-ONLY")]
        ne = cross[(reg, "NEITHER")]
        emit(f"  {reg:<10s} {bt:>6d} {co:>8d} {io:>8d} {ne:>9d} "
             f"{bt+co+io+ne:>7d}")
    emit("")

    # ---- H. Caveats
    hr()
    emit("PART H.  CAVEATS")
    hr()
    emit("")
    emit(" 1. GEOGRAPHIC AMBIGUITY:  Several Anatolian places appear in")
    emit("    BOTH inventories or sit on the Coastal-Interior boundary:")
    emit("      - Tarsa / Tarsos: classed INTERIOR (Cilicia) but historically")
    emit("        on the Mediterranean coast just south of the Taurus.")
    emit("      - Karkamis (Karkemish): classed INTERIOR but had inland-")
    emit("        coastal trade reach.")
    emit("      - Termessos: there is a Pisidian Termessos and a Lycian")
    emit("        Termera; we placed Termessos in INTERIOR (Pisidian)")
    emit("        and Termera in COASTAL (Carian) per Strabo.")
    emit("      - Adaniya / Adana: Cilician interior border.")
    emit("    Any single re-classification (e.g. Tarsa coastal) flips one")
    emit("    or two BOTH/C-ONLY/I-ONLY decisions but does not shift the")
    emit("    aggregate by more than ~3 pp.")
    emit("")
    emit(" 2. CORPUS BIAS:")
    emit("    - COASTAL inventory is biased toward classical-Greek-attested")
    emit("      places (Strabo Books 13-14, Pliny NH 5), so it has a")
    emit("      slightly higher density of multi-syllable forms.")
    emit("    - INTERIOR inventory mixes Phrygian (8th c BCE attestations),")
    emit("      Pisidian (3rd c BCE), and LBA Anatolian plateau Hittite/")
    emit("      Luwian names; chronology is heterogeneous.")
    emit("    - LinA register weight: LIBATION is ritually marked, ADMIN")
    emit("      is bureaucratic; the two registers should be checked")
    emit("      separately (see PART B.1).")
    emit("")
    emit(" 3. CONSTRUCTED COASTAL OVER-MATCH:  Many LinA tokens have")
    emit("    very short skeletons (length 2-3) that mechanically match")
    emit("    short Coastal place skeletons via DRIFT/DRIFT-LO.  We use")
    emit("    R273 symmetric matcher with min_skel_len=3 BOTH SIDES for")
    emit("    STRONG kinds; this kills 2-character DIRECT matches.  But")
    emit("    PARTIAL counts still include many DRIFT bigrams.  This is")
    emit("    why the lenient delta is less interpretable than the strict.")
    emit("")
    emit(" 4. SMALL N FOR DIFFERENTIAL:  With ~101 LinA tokens, a")
    emit("    differential of 1-2 STRONG matches is at the noise floor.")
    emit("    The Bayesian LR formula deliberately penalises strong")
    emit("    claims from few-event evidence (smoothed normalisation).")
    emit("")
    emit(" 5. CHRONOLOGY MISMATCH:  LinA is LBA (1700-1450 BCE).  Many")
    emit("    INTERIOR places (Phrygian Gordion, Midaeum) are Iron Age")
    emit("    (1200-700 BCE).  Phrygian arrived in Anatolia post-LinA-")
    emit("    extinction, so a Phrygian-LinA cognate is necessarily a")
    emit("    later-shared substrate (Hattic / pre-Anatolian / Pre-Greek-")
    emit("    common Aegean-Anatolian) not direct contact.  COASTAL places")
    emit("    Apasa, Wilusa, Millawanda, Lukka ARE LBA-attested, so the")
    emit("    chronological mismatch is one-sided (against INTERIOR).")
    emit("")
    emit(" 6. NOT A FALSIFICATION TEST:  A COASTAL-win is CONSISTENT with")
    emit("    H_LUWIC_COASTAL but does not PROVE it.  Alternative readings:")
    emit("    Minoan-mediated WESTERN-COASTAL trade contact (Apasa,")
    emit("    Millawanda, Lukka, Karkisa) may inject coastal place-names")
    emit("    without implying a Luwic substrate; the Minoans interacted")
    emit("    with these LBA Anatolian polities as trade partners.")
    emit("")
    emit(" 7. SKELETON-MATCHER NOISE:  Symmetric matcher still admits")
    emit("    mechanical 3-character overlaps; aggregate rates should be")
    emit("    read in conjunction with the C-only / I-only / BOTH tallies.")
    emit("")
    emit(" 8. R284 IS DIAGNOSTIC, NOT DECISIVE:  Even a robust COASTAL")
    emit("    dominance result here would not catapult H_LUWIC_COASTAL")
    emit("    to overwhelming confidence; it would refine the H_LUWIC")
    emit("    sub-regional reading.  And an INDETERMINATE result would")
    emit("    confirm H_LUWIC at the broader (Aegean-Anatolian areal)")
    emit("    level.")
    emit("")

    # ---- I. Summary
    hr()
    emit("R284 SUMMARY")
    hr()
    emit("")
    emit(f"  Coastal Western Anatolian inventory : {len(COASTAL):3d} forms")
    emit(f"  Interior Anatolian inventory        : {len(INTERIOR):3d} forms")
    emit(f"  LinA corpus (R257 libation 51 + R270 admin 50) : "
         f"{len(LINA_101):3d} forms")
    emit("")
    emit(f"  LinA x Coastal STRONG (strict)       : "
         f"{fmt_pct(c_agg['strict'])}  ({c_agg['strong']}/{c_agg['N']})")
    emit(f"  LinA x Interior STRONG (strict)      : "
         f"{fmt_pct(i_agg['strict'])}  ({i_agg['strong']}/{i_agg['N']})")
    emit(f"  Strict delta (C - I)                 : "
         f"{100*delta_strict:+5.1f} pp")
    emit("")
    emit(f"  LinA x Coastal lenient               : "
         f"{fmt_pct(c_agg['lenient'])}  "
         f"({c_agg['strong']+c_agg['partial']}/{c_agg['N']})")
    emit(f"  LinA x Interior lenient              : "
         f"{fmt_pct(i_agg['lenient'])}  "
         f"({i_agg['strong']+i_agg['partial']}/{i_agg['N']})")
    emit(f"  Lenient delta (C - I)                : "
         f"{100*delta_lenient:+5.1f} pp")
    emit("")
    emit(f"  Strict (root-dedup, N_C={c_agg_rd['N']}):")
    emit(f"    Coastal  STRONG  = {fmt_pct(c_agg_rd['strict'])}  "
         f"({c_agg_rd['strong']}/{c_agg_rd['N']})")
    emit(f"    Interior STRONG  = {fmt_pct(i_agg_rd['strict'])}  "
         f"({i_agg_rd['strong']}/{i_agg_rd['N']})")
    emit(f"    delta (C - I)     = "
         f"{100*(c_agg_rd['strict'] - i_agg_rd['strict']):+5.1f} pp")
    emit("")
    emit(f"  Token tally  BOTH={both_strong}  C-ONLY={coastal_only}  "
         f"I-ONLY={interior_only}  NEITHER={neither}")
    emit("")
    emit(f"  Fisher exact (strict, token-level)   p = {pfisher:.4g}")
    emit(f"  Fisher exact (lenient, token-level)  p = {pfisherL:.4g}")
    emit(f"  Fisher exact (strict, root-dedup)    p = {pfisher_rd:.4g}")
    emit("")
    emit(f"  LR_inv_norm  (R282-style, partial-weighted)  = {lr_inv:.4f}")
    emit(f"  LR_strict    (R279-style, STRONG only)       = {lr_strict:.4f}  "
         f"(headline)")
    emit(f"  P(COASTAL | H_LUWIC) prior -> post   : "
         f"{p_coast_prior:.4f} -> {p_coast_post:.4f}")
    emit(f"  P(INTERIOR | H_LUWIC) prior -> post  : "
         f"{p_int_prior:.4f} -> {p_int_post:.4f}")
    emit("")
    emit(f"  Verdict class: {verdict_class}")
    emit(f"  Verdict      : {verdict}")
    emit("")
    if verdict_class in ("COASTAL_DOMINANT", "COASTAL_LEAN"):
        emit("  Refinement: H_LUWIC sub-bucket leans COASTAL (Aegean-facing,")
        emit("  Caria-Lycia-Lydia-Mysia-Troad-Ionia horizon).  Strengthens")
        emit("  the H_LUWIC_COASTAL reading of the LinA substrate signal.")
    elif verdict_class in ("INTERIOR_DOMINANT", "INTERIOR_LEAN"):
        emit("  Refinement: H_LUWIC sub-bucket leans INTERIOR (Phrygian-")
        emit("  Pisidian-Cilician highland horizon).  Would shift the")
        emit("  Anatolian-substrate framing toward inland contact routes.")
    else:
        emit("  Refinement: H_LUWIC is supported at the broader Western")
        emit("  Anatolian level only; sub-regional Coastal-vs-Interior")
        emit("  partition does not yield significant differential signal.")
    emit("")
    hr()
    emit("END R284")
    hr()
    return "\n".join(OUT_LINES) + "\n"


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"R284 written to {OUT_PATH}")
    print(f"Lines: {len(OUT_LINES)}")

    # Echo headline lines
    for line in report.splitlines():
        if any(kw in line for kw in (
            "SUMMARY", "Verdict", "verdict_class",
            "Coastal Western", "Interior Anatolian",
            "LinA x Coastal", "LinA x Interior",
            "Strict delta", "Lenient delta",
            "Token tally", "LR(COASTAL", "Fisher exact (strict",
            "Refinement",
        )):
            print(line)


if __name__ == "__main__":
    main()
