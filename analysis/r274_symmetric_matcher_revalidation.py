#!/usr/bin/env python3
"""
R274 -- SYMMETRIC-MATCHER RE-TEST of R251 (Hit/Luw -> Greek) and R263
        (Hattic vs Luwic head-to-head on LinA libation).

Question
========
R272 found the Anatolian-IE matcher chance floor is ~30% strict.
R273 found that closing the asymmetric DIRECT loophole (apply
min-skel-len=3 to BOTH DIRECT and INFIX uniformly) drops admin rate
from 38% to 6% and libation from 27.5% to 15.7%, reversing R270's
anomaly to match R207's prediction directionally.

R274 re-tests the TWO most-load-bearing Anatolian-IE matcher results
using the new symmetric matcher:

  1. R251 Hit/Luw -> Greek substratum-loss (was STRONG with
     gap +60-64 pp / chi-square p < 1e-7)
  2. R263 Hattic vs Luwic head-to-head on LinA libation register
     (was Hattic 40 STRONG vs Luwic 31 STRONG)

Both originally used the ASYMMETRIC matcher (DIRECT allowed at any
length; INFIX floored at >= 3).  The symmetric re-test (R273 style)
will tell us:
  - Does R251's STRONG verdict for Hit/Luw -> Greek survive?
  - Does R263's Hattic-modal verdict on libation survive?

Symmetric matcher specification (from R273)
-------------------------------------------
  DIRECT     : src_skel == tgt_skel, BOTH with len >= 3
  INFIX      : src_skel substring of tgt_skel, BOTH with len >= 3
  INFIX-REV  : tgt_skel substring of src_skel, BOTH with len >= 3
  SHARED-STEM: >=3-char shared substring (any length src/tgt)
  DRIFT      : >=2-char shared bigram (any length src/tgt)
  Result:
    STRONG    = DIRECT (under floor)
    PARTIAL   = INFIX, INFIX-REV (under floor), SHARED-STEM, DRIFT,
                DIRECT-LO (DIRECT below floor), INFIX-LO, INFIX-REV-LO
    NONE      = otherwise

  Asymmetric (R251/R263 original):
    STRONG    = DIRECT (any length), INFIX (src len >= 3),
                INFIX-REV (tgt len >= 3)
    PARTIAL   = SHARED-STEM (>=3-char shared substring), DRIFT
    NONE      = otherwise

The DIFFERENCE is that 2-character DIRECT equalities (and 2-character
INFIX matches in either direction) are demoted from STRONG to PARTIAL
under the symmetric matcher.

The KEY question for R251:
  Does gap_v1 = TOPONYM% - ADMIN% stay >= +60pp under symmetric?
  If gap stays high but absolute rates drop, the verdict is preserved
  (gap-based comparisons are robust to chance-floor shifts that affect
  both numerator and denominator).  If gap drops below +30pp, R251 fails.

The KEY question for R263:
  Does Hattic still win STRONG overall (modal 4/5 in R263)?
  If the differential survives symmetric -> composite-L2 reading
  (Hattic theonym + Luwic toponym) is genuine.
  If differential collapses -> R263's modal-Hattic-4/5 was a matcher
  artefact, and we can't claim a Hattic-flavored theonymic register.

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/analysis/r251_hittite_luwian_substratum_loss.py
  E:/OneDrive/Coding/LinA/analysis/r263_luwic_vs_hattic_head_to_head.py
  E:/OneDrive/Coding/LinA/analysis/r269_final_bayesian_refresh_r267_r268_results.txt

Output
------
  E:/OneDrive/Coding/LinA/analysis/r274_symmetric_matcher_revalidation_results.txt

Stdlib only.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# -----------------------------------------------------------------
# 0. PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r274_symmetric_matcher_revalidation_results.txt"


# =================================================================
# A. R251 INVENTORIES (lifted verbatim from R251)
# =================================================================
HITTITE_TOKENS: Dict[str, List[Tuple[str, str, str, str]]] = {
    "TOPONYM": [
        ("Hattusa",      "",            "Bry05; CTH",   "imperial capital"),
        ("Wilusa",       "Ilios",       "Bry05; Hom",   "Wilusa -> Ilios/Troy"),
        ("Taruisa",      "Troia",       "Bry05; Hom",   "Taruisa -> Troia"),
        ("Apasa",        "Ephesos",     "Bry05; Hom",   "Arzawa cap -> Ephesos"),
        ("Millawanda",   "Miletos",     "Bry05; Hom",   "Millawanda -> Miletos"),
        ("Lukka",        "Lykia",       "Bry05; Hom",   "Lukka -> Lykia"),
        ("Karkisa",      "Karia",       "Bry05; Her",   "Karkisa -> Karia"),
        ("Masa",         "Mysia",       "Bry05; Her",   "Masa -> Mysia"),
        ("Adaniya",      "Adana",       "Bry05",        "Adaniya -> Adana"),
        ("Tarsa",        "Tarsos",      "Bry05; Strab", "Tarsa -> Tarsos"),
        ("Kummanni",     "Komana",      "Bry05; Strab", "Kummanni -> Komana"),
        ("Halpa",        "Halepos",     "Bry05; Strab", "Halpa -> Halepos"),
        ("Kanesh",       "",            "Bry05",        "Kanesh (lost)"),
        ("Nesa",         "",            "Bry05",        "Nesa (lost)"),
        ("Hupisna",      "Kybistra",    "Bry05; Strab", "Hupisna -> Kybistra"),
        ("Tuwanuwa",     "Tyana",       "Bry05; Strab", "Tuwanuwa -> Tyana"),
        ("Lalanda",      "Laranda",     "Bry05; Strab", "Lalanda -> Laranda"),
        ("Parha",        "Perge",       "Bry05; Strab", "Parha -> Perge"),
        ("Salapa",       "",            "Bry05",        "Salapa (lost)"),
        ("Zalpa",        "",            "Bry05",        "Zalpa (lost)"),
        ("Marassanta",   "Halys",       "Bry05; Her",   "Marassanta -> Halys"),
        ("Hanigalbat",   "",            "Bry05",        "Hanigalbat (lost)"),
        ("Tegarama",     "",            "Bry05",        "Tegarama (lost)"),
        ("Pala",         "Paphlagonia", "Bry05; Strab", "Pala -> Paphlagonia"),
        ("Kummahu",      "Kommagene",   "Bry05; Strab", "Kummahu -> Kommagene"),
    ],
    "ADMIN": [
        ("labarna",       "",      "Bry05; HEG",        "great king (Hattic; lost)"),
        ("tabarna",       "",      "Bry05; HEG",        "variant (lost)"),
        ("hassu",         "",      "Kloek08",           "king (lost)"),
        ("tawananna",     "",      "Bry05",             "queen (lost)"),
        ("tuhkanti",      "",      "Bry05; HEG",        "crown prince (lost)"),
        ("panku",         "",      "Beck96; Bry05",     "assembly (lost)"),
        ("EN",            "",      "Beck96",            "lord/master (lost)"),
        ("LUGAL",         "",      "Beck96",            "king (lost)"),
        ("auriyas",       "",      "HEG",               "border-guard (lost)"),
        ("antuhsa",       "",      "HEG",               "subject (lost)"),
        ("halugatalla",   "",      "HEG",               "messenger (lost)"),
        ("hattalwa",      "",      "HEG",               "hostage (lost)"),
        ("ishiul",        "",      "Beck96; HEG",       "treaty (lost)"),
        ("lingai",        "",      "HEG",               "oath (lost)"),
        ("link-",         "",      "HEG",               "to swear (lost)"),
        ("DUB.SAR",       "",      "Beck96",            "scribe (lost)"),
        ("akkala",        "",      "HEG",               "fortified post (lost)"),
        ("uppessar",      "",      "HEG",               "tribute (lost)"),
        ("sahhan",        "",      "HEG",               "tax-service (lost)"),
        ("luzzi",         "",      "HEG",               "labor service (lost)"),
        ("tuzziya",       "",      "HEG",               "army (lost)"),
        ("hatreshar",     "",      "HEG",               "official seal (lost)"),
        ("MAH",           "",      "Beck96",            "great-house (lost)"),
        ("gulashan",      "",      "HEG",               "record entry (lost)"),
        ("nakkussi",      "",      "HEG; Beck96",       "scapegoat-tribute (lost)"),
    ],
    "CULT": [
        ("hassuwas",     "",            "HEG",          "purification (lost)"),
        ("itkalzi",      "",            "HEG; CTH",     "purification (lost)"),
        ("ambassi",      "",            "HEG; CTH",     "burnt sacrifice (lost)"),
        ("keldi",        "",            "HEG",          "wellness-sacrifice (lost)"),
        ("attaliyatar",  "",            "HEG",          "patrimonial cult (lost)"),
        ("siwanniyas",   "",            "HEG",          "godly (lost)"),
        ("istanu",       "",            "HEG; CTH",     "Sun-god/altar (lost)"),
        ("huwasi",       "",            "HEG; CTH",     "stele (lost)"),
        ("nuntarriyashas","",           "CTH",          "AN.TAH.SUM festival (lost)"),
        ("purulli",      "",            "CTH; HEG",     "New-Year festival (lost)"),
        ("hassu-",       "",            "HEG",          "to bear (cult; lost)"),
        ("malduwas",     "",            "HEG",          "votive prayer (lost)"),
        ("KI.LAM",       "",            "Beck96",       "KI.LAM festival (lost)"),
        ("waganna",      "",            "HEG",          "libation (lost)"),
        ("piran-huyatar","",            "HEG",          "running-before-god (lost)"),
        ("hupita",       "",            "HEG",          "cult-vehicle (lost)"),
        ("salli",        "",            "HEG",          "great-one (lost)"),
        ("hesta",        "Hestia",      "Kloek08; LSJ", "hearth (partial)"),
        ("tarpalli",     "",            "HEG",          "substitute-victim (lost)"),
        ("LIL",          "",            "Beck96",       "field-cult (lost)"),
    ],
    "THEONYM": [
        ("Tarhunna",      "Zeus",        "Bry05; CTH",   "Storm-god -> Zeus"),
        ("Tarhunt",       "Zeus",        "Bry05; CTH",   "variant -> Zeus"),
        ("Tarhuntassa",   "",            "Bry05",        "city of Tarhunt (lost)"),
        ("Telipinu",      "",            "CTH",          "vegetation-god (lost)"),
        ("Hebat",         "Hekate",      "CTH; LSJ",     "Hebat -> Hekate"),
        ("Sharruma",      "",            "CTH",          "son of Tessub (lost)"),
        ("Kamrusepa",     "",            "CTH",          "magic-goddess (lost)"),
        ("Ishara",        "",            "CTH",          "love/oath (lost)"),
        ("Lelwani",       "",            "CTH",          "chthonic (lost)"),
        ("Inara",         "",            "CTH",          "Inara (lost)"),
        ("Pirwa",         "",            "CTH",          "horse-god (lost)"),
        ("Apaliunas",     "Apollon",     "Beck96; CTH",  "Apulunas -> Apollo"),
        ("Hesti",         "Hestia",      "HEG; LSJ",     "Hesti -> Hestia"),
        ("Wurusemu",      "",            "CTH",          "Sun-goddess (lost)"),
        ("Arinna",        "Arinna",      "CTH; Strab",   "Arinna (preserved)"),
        ("Sausga",        "",            "CTH",          "Sauska (lost)"),
        ("Tessub",        "",            "CTH",          "Storm-god (lost)"),
        ("Anzili",        "",            "CTH",          "Anzili (lost)"),
        ("Ilaliyantes",   "",            "CTH",          "Ilaliyantes (lost)"),
        ("Sun-goddess",   "Helios",      "CTH; LSJ",     "Wurusemu -> Helios"),
    ],
    "KINSHIP": [
        ("atta",       "",          "Kloek08",          "father (lost)"),
        ("anna",       "",          "Kloek08",          "mother (lost)"),
        ("huhha",      "",          "Kloek08",          "grandfather (lost)"),
        ("hanna",      "",          "Kloek08",          "grandmother (lost)"),
        ("negna-",     "",          "Kloek08",          "brother (lost)"),
        ("nega-",      "",          "Kloek08",          "sister (lost)"),
        ("haszi",      "",          "Kloek08; HEG",     "kin-descendant (lost)"),
        ("attas",      "",          "Kloek08",          "father (lost)"),
        ("annas",      "",          "Kloek08",          "mother (lost)"),
        ("DUMU",       "",          "Beck96",           "son (lost)"),
        ("DUMU.MUNUS", "",          "Beck96",           "daughter (lost)"),
        ("LUGAL.GAL",  "",          "Beck96",           "great-king (lost)"),
        ("haszi-",     "",          "Kloek08",          "to beget (lost)"),
        ("hassu",      "",          "Kloek08",          "begetter (lost)"),
        ("hassatar",   "",          "Kloek08",          "lineage (lost)"),
    ],
    "BODY/NATURAL": [
        ("aniyatt-",   "",            "Kloek08",        "to do/make (lost)"),
        ("watar",      "",            "Kloek08",        "water (cognate, not loan)"),
        ("nepis",      "",            "Kloek08",        "sky (cognate)"),
        ("luli-",      "",            "Kloek08",        "pool (lost)"),
        ("alpa-",      "",            "Kloek08",        "cloud (cognate)"),
        ("kessar",     "",            "Kloek08",        "hand (cognate)"),
        ("pata-",      "",            "Kloek08",        "foot (cognate)"),
        ("ais",        "",            "Kloek08",        "mouth (cognate)"),
        ("genu",       "",            "Kloek08",        "knee (cognate)"),
        ("antuhsa",    "",            "Kloek08",        "person/human (lost)"),
        ("appa-",      "",            "Kloek08",        "back/again (cognate)"),
        ("ishas",      "",            "Kloek08",        "lord-of-self (lost)"),
        ("siwatt-",    "",            "Kloek08",        "day (cognate)"),
        ("witta-",     "",            "Kloek08",        "year (lost)"),
        ("nakki-",     "",            "Kloek08",        "heavy (lost)"),
        ("salli-",     "",            "Kloek08",        "great (lost)"),
        ("kursa",      "",            "Kloek08",        "fleece/shield (lost)"),
        ("paprata",    "",            "Kloek08",        "impurity (lost)"),
        ("anda",       "",            "Kloek08",        "in/into (lost)"),
        ("para",       "",            "Kloek08",        "forth (cognate)"),
    ],
}


LUWIAN_TOKENS: Dict[str, List[Tuple[str, str, str, str]]] = {
    "TOPONYM": [
        ("Apasa",        "Ephesos",     "Bry05; Hom",      "Apasa -> Ephesos"),
        ("Wilusa",       "Ilios",       "Bry05; Hom",      "Wilusa -> Ilios"),
        ("Millawanda",   "Miletos",     "Bry05; Hom",      "Millawanda -> Miletos"),
        ("Lukka",        "Lykia",       "Bry05; Hom",      "Lukka -> Lykia"),
        ("Karkisa",      "Karia",       "Bry05; Her",      "Karkisa -> Karia"),
        ("Masa",         "Mysia",       "Bry05; Her",      "Masa -> Mysia"),
        ("Arzawa",       "",            "Bry05",           "Arzawa (lost)"),
        ("Mira",         "",            "Bry05",           "Mira (lost)"),
        ("Seha",         "",            "Bry05",           "Seha (lost)"),
        ("Hapalla",      "",            "Bry05",           "Hapalla (lost)"),
        ("Pitassa",      "Pisidia",     "Bry05; Strab",    "Pitassa -> Pisidia"),
        ("Tarhuntassa",  "",            "Bry05",           "Tarhuntassa (lost)"),
        ("Adaniya",      "Adana",       "Bry05",           "Adaniya -> Adana"),
        ("Tarsa",        "Tarsos",      "Bry05; Strab",    "Tarsa -> Tarsos"),
        ("Hiyawa",       "Hiawa/Ahhia", "Haw00; Bry05",    "Que/Hiyawa"),
        ("Karkamis",     "Karchemis",   "Haw00; Strab",    "Karkamis -> Karchemis"),
        ("Tuwanuwa",     "Tyana",       "Haw00; Strab",    "Tuwanuwa -> Tyana"),
        ("Hupisna",      "Kybistra",    "Haw00; Strab",    "Hupisna -> Kybistra"),
        ("Halpa",        "Halepos",     "Haw00; Strab",    "Halpa -> Halepos"),
        ("Tabal",        "Tibarenoi",   "Haw00; Strab",    "Tabal -> Tibareni"),
        ("Hama",         "Hamath",      "Haw00; Strab",    "Hama (preserved)"),
        ("Gurgum",       "",            "Haw00",           "Gurgum (lost)"),
        ("Kummuh",       "Kommagene",   "Haw00; Strab",    "Kummuh -> Kommagene"),
        ("Til-Garimmu",  "Togarmah",    "Haw00; Strab",    "Til-Garimmu -> Togarma"),
        ("Ahhiyawa",     "Achaia",      "Bry05; Hom",      "Ahhiyawa -> Achaia"),
    ],
    "ADMIN": [
        ("tarwana",      "",        "Mel93; Yak10",       "ruler (lost)"),
        ("hantawat-",    "",        "Mel93",              "king (lost)"),
        ("tipas-",       "",        "Mel93",              "lord (lost)"),
        ("REX",          "",        "Haw00",              "the king (lost)"),
        ("MAGNUS",       "",        "Haw00",              "great-one (lost)"),
        ("kuwanza-",     "",        "Mel93",              "warrior (lost)"),
        ("huwarkilas",   "",        "Mel93",              "scribe-priest (lost)"),
        ("MAGNUS.REX",   "",        "Haw00",              "great-king (lost)"),
        ("HEROS",        "",        "Haw00",              "hero (lost)"),
        ("MIThIm",       "",        "Mel93",              "official (lost)"),
        ("piyantal-",    "",        "Mel93",              "tribute-payer (lost)"),
        ("uppessar",     "",        "Mel93",              "tribute (lost)"),
        ("FORTIS",       "",        "Haw00",              "strong-one (lost)"),
        ("BONUS",        "",        "Haw00",              "favoured (lost)"),
        ("EUNUCHUS",     "",        "Haw00",              "eunuch (lost)"),
        ("SCRIBA-la",    "",        "Haw00",              "scribe (lost)"),
        ("CAELUM",       "",        "Haw00",              "high-one (lost)"),
        ("OCULUS-la",    "",        "Haw00",              "overseer (lost)"),
        ("LITUUS",       "",        "Haw00",              "augur (lost)"),
        ("upati-",       "",        "Mel93",              "service (lost)"),
        ("massana-",     "",        "Mel93",              "vassal-state (lost)"),
        ("TUTHALI",      "",        "Mel93; Haw00",       "Tuthaliya (lost)"),
    ],
    "CULT": [
        ("massana-",       "",         "Mel93",            "god (lost)"),
        ("DEUS",           "",         "Haw00",            "the god (lost)"),
        ("istanu",         "",         "Mel93",            "Sun-altar (lost)"),
        ("huwasi",         "",         "Mel93; Haw00",     "cult-stele (lost)"),
        ("piya-",          "",         "Mel93",            "to dedicate (lost)"),
        ("nahha-",         "",         "Mel93",            "to revere (lost)"),
        ("siwana-",        "",         "Mel93",            "divine (lost)"),
        ("upati-",         "",         "Mel93",            "votive service (lost)"),
        ("LIBARE",         "",         "Haw00",            "to libate (lost)"),
        ("LIBATIO",        "",         "Haw00",            "libation (lost)"),
        ("SACRIFICIUM",    "",         "Haw00",            "sacrifice (lost)"),
        ("hassu-",         "",         "Mel93",            "to be born/cult-birth (lost)"),
        ("tatariya-",      "",         "Mel93",            "to curse (lost)"),
        ("hilanni",        "",         "Mel93",            "porch (lost)"),
        ("tuppi",          "",         "Mel93",            "tablet (lost)"),
        ("malhassan",      "",         "Mel93",            "cleansing-ritual (lost)"),
        ("walliya-",       "",         "Mel93",            "to praise (lost)"),
        ("MAGNUS.DEUS",    "",         "Haw00",            "Great God (lost)"),
        ("CASTRUM-tas",    "",         "Haw00",            "fortified-cult (lost)"),
        ("annari-",        "",         "Mel93",            "manliness (lost)"),
    ],
    "THEONYM": [
        ("Tarhunzas",     "Zeus",        "Mel93; Haw00",  "Storm-god -> Zeus"),
        ("Runtiyas",      "",            "Mel93; Haw00",  "Stag-god (lost)"),
        ("Karhuhas",      "",            "Haw00",         "Karhuha (lost)"),
        ("Iya",           "",            "Mel93; Haw00",  "Iya (lost)"),
        ("Iyamassis",     "",            "Mel93",         "Iyamassis (lost)"),
        ("Apaliunas",     "Apollon",     "Beck96; Mel93", "Apa(li)unas -> Apollo"),
        ("Kupapa",        "Hekate",      "Haw00",         "Kupapa -> Kybebe"),
        ("Tarhunzas-tab", "Tarchon",     "Haw00",         "Tarhunzas -> Tarchon"),
        ("Sarruma",       "",            "Haw00",         "Sharruma (lost)"),
        ("Halki",         "",            "Mel93",         "Halki (lost)"),
        ("Telipinu",      "",            "Mel93",         "Telipinu (lost)"),
        ("Hapantali",     "",            "Mel93",         "Hapantali (lost)"),
        ("Marwainzi",     "",            "Mel93",         "dark-gods (lost)"),
        ("Maliya",        "",            "Mel93",         "Maliya (lost)"),
        ("Pihassassi",    "",            "Mel93",         "Pihassassi (lost)"),
        ("Pirwa",         "",            "Mel93",         "Pirwa (lost)"),
        ("Hipatu",        "",            "Mel93",         "Hebat (lost)"),
        ("Sausga",        "",            "Mel93",         "Sauska (lost)"),
        ("Lelwani",       "",            "Mel93",         "Lelwani (lost)"),
        ("Tatis",         "Zeus-Pater",  "Mel93",         "father-Zeus (partial)"),
    ],
    "KINSHIP": [
        ("tati-",       "",       "Mel93",                "father (lost)"),
        ("anni-",       "",       "Mel93",                "mother (lost)"),
        ("huha-",       "",       "Mel93",                "grandfather (lost)"),
        ("hana-",       "",       "Mel93",                "grandmother (lost)"),
        ("nani-",       "",       "Mel93",                "brother (lost)"),
        ("nana-",       "",       "Mel93",                "sister (lost)"),
        ("nimuwa-",     "",       "Mel93",                "son (lost)"),
        ("FILIUS",      "",       "Haw00",                "the son (lost)"),
        ("FILIA",       "",       "Haw00",                "the daughter (lost)"),
        ("hasaman-",    "",       "Mel93",                "kin (lost)"),
        ("hudara-",     "",       "Mel93",                "wife (lost)"),
        ("UXOR",        "",       "Haw00",                "the wife (lost)"),
        ("hassu-",      "",       "Mel93",                "to beget (lost)"),
        ("tatiya-",     "",       "Mel93",                "to be father (lost)"),
        ("MATER",       "",       "Haw00",                "the mother (lost)"),
    ],
    "BODY/NATURAL": [
        ("piya-",       "",            "Mel93",            "to give (lost)"),
        ("uwa-",        "",            "Mel93",            "to come (lost)"),
        ("istanu",      "",            "Mel93",            "sun (lost basic)"),
        ("zarza",       "",            "Mel93",            "heart (cognate)"),
        ("issa-",       "",            "Mel93",            "mouth (cognate)"),
        ("haran-",      "",            "Mel93",            "eagle (cognate)"),
        ("hawa-",       "",            "Mel93",            "sheep (cognate)"),
        ("wawa-",       "",            "Mel93",            "cow (cognate)"),
        ("walwa-",      "",            "Mel93",            "lion (cognate)"),
        ("alati-",      "",            "Mel93",            "garment (lost)"),
        ("tappas-",     "",            "Mel93",            "sky (cognate)"),
        ("watar",       "",            "Mel93",            "water (cognate)"),
        ("nawa-",       "",            "Mel93",            "ship (cognate)"),
        ("kessar",      "",            "Mel93",            "hand (cognate)"),
        ("pata-",       "",            "Mel93",            "foot (cognate)"),
        ("usni-",       "",            "Mel93",            "ear (lost)"),
        ("massana-",    "",            "Mel93",            "god (lost)"),
        ("immara-",     "",            "Mel93",            "wild-animal (lost)"),
        ("ulant-",      "",            "Mel93",            "dead (lost)"),
        ("hudar-",      "",            "Mel93",            "wind (lost)"),
    ],
}


# =================================================================
# B. R263 INVENTORIES (lifted verbatim from R263)
# =================================================================
LIBATION = [
    # HEADER (9)
    ("A-TA-I-WA-JA",       "HEADER",    "primary libation header"),
    ("A-TA-I-DE-KA",       "HEADER",    "variant header -DE-KA"),
    ("A-NA-TI-WA-JA",      "HEADER",    "variant header A-NA-TI-..."),
    ("JA-TA-I-U-JA",       "HEADER",    "Apodoulou header JA-TA-I-U-JA"),
    ("TA-NA-I-U-TI-NU",    "HEADER",    "Iouktas header TA-NA-I-U-TI-NU"),
    ("I-PI-NA-MA",         "HEADER",    "recurring ritual marker"),
    ("I-PI-NA-MI-NA",      "HEADER",    "Palaikastro variant I-PI-NA-MI-NA"),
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
    ("TA-NA-I-TI",         "THEONYM",   "Psykhro variant TA-NA-I-TI"),
    ("U-NA-KA-NA-SI",      "THEONYM",   "recurring slot post-Sasarame"),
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
assert len(LIBATION) == 51


HATTIC_CULT: List[Tuple[str, str, str, str]] = [
    ("Eshtan",       "THEONYM",     "sun-god (m.)",                          "Soy04"),
    ("Estan",        "THEONYM",     "sun-god variant",                       "Soy04"),
    ("Wurushemu",    "THEONYM",     "sun-goddess of Arinna",                  "Soy04"),
    ("Wurunshemu",   "THEONYM",     "sun-goddess variant",                    "Soy04"),
    ("Taru",         "THEONYM",     "storm-god",                              "Soy04"),
    ("Kashku",       "THEONYM",     "moon-god",                               "Soy04"),
    ("Kasku",        "THEONYM",     "moon-god variant",                       "Soy04"),
    ("Telipinu",     "THEONYM",     "vegetation-god",                         "Soy04"),
    ("Telepinu",     "THEONYM",     "Telipinu variant",                       "Soy04"),
    ("Halmashuit",   "THEONYM",     "throne-goddess",                         "Soy04"),
    ("Halmashuitt",  "THEONYM",     "throne-goddess variant",                 "Kli96"),
    ("Hashshushar",  "THEONYM",     "mother-goddess",                        "Soy04"),
    ("Hashshushara", "THEONYM",     "mother-goddess full form",               "Soy04"),
    ("Kataha",       "THEONYM",     "queen-goddess of Ankuwa",                "Soy04"),
    ("Inara",        "THEONYM",     "tutelary goddess",                        "Soy04"),
    ("Inaras",       "THEONYM",     "Inara s-stem variant",                    "Soy04"),
    ("Mezzulla",     "THEONYM",     "daughter-goddess",         "Soy04"),
    ("Hilashshi",    "THEONYM",     "courtyard-god",                            "Soy04"),
    ("Tasimmet",     "THEONYM",     "weather-deity",         "Kli96"),
    ("Shulinkatte",  "THEONYM",     "war-god",    "Soy04"),
    ("Hapantali",    "THEONYM",     "shepherd-goddess",             "Soy04"),
    ("Hannahanna",   "THEONYM",     "grandmother-goddess",                      "Soy04"),
    ("Lelwani",      "THEONYM",     "Underworld deity",         "Soy04"),
    ("Zithariya",    "THEONYM",     "tutelary deity",                            "Kli96"),
    ("Pirinkir",     "THEONYM",     "Hattic-area Ishtar equivalent",            "Kli96"),
    ("ahapi",        "CULT_NOUN",   "altar / cult-pit",                "Soy04"),
    ("ahap",         "CULT_NOUN",   "altar shortform",                          "Soy04"),
    ("zappina",      "CULT_NOUN",   "purification basin",                       "Kli96"),
    ("takeha",       "CULT_NOUN",   "ritual / cultic act",                       "Soy04"),
    ("luliya",       "CULT_NOUN",   "lustration / libation water",               "Soy04"),
    ("parsuna",      "CULT_NOUN",   "divine image / cult statue",                "Kli96"),
    ("parshuna",     "CULT_NOUN",   "image variant",                             "Kli96"),
    ("tarwana",      "CULT_NOUN",   "votive object",                    "Soy04"),
    ("tabarna",      "CULT_NOUN",   "ritual title",                 "Soy04"),
    ("hilammar",     "CULT_NOUN",   "vestibule",                  "Soy04"),
    ("karimna",      "CULT_NOUN",   "temple-room",                                "Soy04"),
    ("ishpant",      "CULT_NOUN",   "libation",              "Soy04"),
    ("zalha",        "CULT_NOUN",   "cult-pit",                                   "Soy04"),
    ("teshepi",      "CULT_NOUN",   "cult vessel",                                "Soy04"),
    ("tipina",       "CULT_NOUN",   "small offering",                             "Soy04"),
    ("pinu",         "CULT_NOUN",   "child-deity offering",                        "Soy04"),
    ("kappi",        "CULT_NOUN",   "small bowl",                            "Soy04"),
    ("zarawana",     "CULT_NOUN",   "purificatory rite",                           "Kli96"),
    ("hashap",       "CULT_NOUN",   "festival-day cult",                           "Kli96"),
    ("zinar",        "CULT_NOUN",   "lyre",                      "Soy04"),
    ("huppar",       "CULT_NOUN",   "cult vessel huppar-",                         "Soy04"),
    ("nikmant",      "CULT_NOUN",   "offering bread",                              "Soy04"),
    ("arinniti",     "CULT_VERB",   "sun-priest verb root",                         "Soy04"),
    ("taua",         "CULT_VERB",   "to libate / pour",                              "Soy04"),
    ("wahnu",        "CULT_VERB",   "to turn / consecrate",                           "Soy04"),
    ("piaski",       "CULT_VERB",   "to give / dedicate",                              "Soy04"),
    ("zahanai",      "CULT_VERB",   "to sanctify",                                     "Kli96"),
    ("kappinu",      "CULT_VERB",   "to libate from cup",                              "Soy04"),
    ("uppanu",       "CULT_VERB",   "to send up (offer)",                              "Soy04"),
    ("hassu",        "CULT_VERB",   "to consecrate",                                    "Soy04"),
    ("haspi",        "CULT_VERB",   "to libate / dedicate-haspi",                        "Soy04"),
    ("Hatti",        "TOPONYM",     "Hattic homeland",                                "Soy04"),
    ("Hattusa",      "TOPONYM",     "capital",                                        "Soy04"),
    ("Hattus",       "TOPONYM",     "Hattusa s-stem variant",                          "Soy04"),
    ("Arinna",       "TOPONYM",     "sun-shrine",                                      "Soy04"),
    ("Arina",        "TOPONYM",     "Arinna variant",                                  "Soy04"),
    ("Nerik",        "TOPONYM",     "storm-shrine",                                    "Soy04"),
    ("Nirik",        "TOPONYM",     "Nerik variant",                                   "Soy04"),
    ("Ankuwa",       "TOPONYM",     "Hattic cult-centre",                             "Soy04"),
    ("Zalpa",        "TOPONYM",     "northern Anatolian cult-centre",                  "Soy04"),
    ("Zalpuwa",      "TOPONYM",     "Zalpa variant",                                    "Soy04"),
    ("Tuhumiyara",   "TOPONYM",     "Hattic cult-site",                                "Soy04"),
    ("Hahharwa",     "TOPONYM",     "Hattic-area cult-site",                           "Kli96"),
    ("Halmashuit",   "TOPONYM",     "throne-shrine",                    "Kli96"),
    ("Karahna",      "TOPONYM",     "Hattic cult-site",                                "Soy04"),
    ("Tahurpa",      "TOPONYM",     "Hattic cult-site",                                "Soy04"),
    ("katte",        "ROYAL_TITLE", "king",                          "Soy04"),
    ("kattah",       "ROYAL_TITLE", "queen",                                            "Soy04"),
    ("taunarnu",     "ROYAL_TITLE", "great-king",                    "Soy04"),
    ("labarna",      "ROYAL_TITLE", "great king",                  "Soy04"),
    ("tawananna",    "ROYAL_TITLE", "queen consort",                    "Soy04"),
    ("urunza",       "EPITHET",     "great",                      "Soy04"),
    ("dahapi",       "EPITHET",     "altar-epithet",                                    "Soy04"),
    ("tahattanu",    "EPITHET",     "epithet of moon-god",                              "Soy04"),
    ("ishduwa",      "EPITHET",     "noble (epithet)",                                  "Soy04"),
    ("waashul",      "EPITHET",     "good / prosperous",                       "Soy04"),
    ("hashushshar",  "EPITHET",     "queenly-epithet",                                  "Soy04"),
    ("zashapuna",    "EPITHET",     "lordly-epithet",                                   "Soy04"),
    ("zilipuri",     "EPITHET",     "Zilipuri",                       "Soy04"),
]
assert len(HATTIC_CULT) == 84, f"expected 84 Hattic entries, got {len(HATTIC_CULT)}"


LUWIC_CULT: List[Tuple[str, str, str, str]] = [
    ("Tarhunzas",    "THEONYM",   "storm-god",                              "Haw00"),
    ("Tarhunt",      "THEONYM",   "storm-god",                              "Mel93"),
    ("Tarhunta",     "THEONYM",   "storm-god variant",                              "Mel03"),
    ("Tarhuwant",    "THEONYM",   "Tarhunta variant",                                "Mel03"),
    ("Trqqas",       "THEONYM",   "Lycian storm-god",                    "Mel03"),
    ("Runtiyas",     "THEONYM",   "stag-god (HLuw.)",                                "Haw00"),
    ("Runt",         "THEONYM",   "stag-god (CLuw.)",                                "Mel93"),
    ("Kruntiya",     "THEONYM",   "Lycian stag-god",                                  "Mel03"),
    ("Sanda",        "THEONYM",   "war-god",                                          "Mel03"),
    ("Sandas",       "THEONYM",   "war-god s-form",                                    "Mel03"),
    ("Iyamassis",    "THEONYM",   "cult-god",                                          "Yak10"),
    ("Karhuhas",     "THEONYM",   "stag-god of Karkemish",                              "Haw00"),
    ("Kubaba",       "THEONYM",   "mother-goddess of Karkemish",                        "Haw00"),
    ("Kubabas",      "THEONYM",   "Kubaba s-form",                                       "Haw00"),
    ("Kuwapis",      "THEONYM",   "Luwic deity",                                          "Mel03"),
    ("Apaliunas",    "THEONYM",   "Apollo etymon",                                        "Mel03"),
    ("Pirwa",        "THEONYM",   "stag-/horse-god",                                       "Mel03"),
    ("Pirwas",       "THEONYM",   "Pirwa s-form",                                          "Mel03"),
    ("Malis",        "THEONYM",   "fate-goddess",                                          "Mel03"),
    ("Malliya",      "THEONYM",   "Malis variant",                                          "Mel93"),
    ("Hipatu",       "THEONYM",   "Luwic Hebat",                                            "Mel03"),
    ("Hebatu",       "THEONYM",   "consort of storm-god",                                    "Mel03"),
    ("Sarruma",      "THEONYM",   "mountain-god",                            "Mel03"),
    ("Sharruma",     "THEONYM",   "Sarruma variant",                                          "Mel03"),
    ("Lelwani",      "THEONYM",   "Underworld",                          "Mel03"),
    ("Pihassassi",   "THEONYM",   "lightning-storm-god",                                       "Yak10"),
    ("Maliya",       "THEONYM",   "river-goddess",                                              "Mel03"),
    ("Hapantali",    "THEONYM",   "shepherd-deity",                       "Mel03"),
    ("Lefs",         "THEONYM",   "Lydian Zeus",                                                  "Mel03"),
    ("Levs",         "THEONYM",   "Lydian Zeus variant",                                          "Mel03"),
    ("Artimu",       "THEONYM",   "Lydian Artemis",                                                "Mel03"),
    ("Artimus",      "THEONYM",   "Artimu variant",                                                "Mel03"),
    ("Pldans",       "THEONYM",   "Lydian Apollo",                   "Mel03"),
    ("Kandawls",     "THEONYM",   "Lydian Hermes",                                                  "Mel03"),
    ("Trojan",       "THEONYM",   "Trojan",                    "Mel03"),
    ("massana",      "CULT_NOUN", "god",                                                            "Mel93"),
    ("massanis",     "CULT_NOUN", "of-god",                                                  "Mel93"),
    ("massanassa",   "CULT_NOUN", "divine-pertaining",                                                "Haw00"),
    ("masan",        "CULT_NOUN", "god (Lycian)",                                                      "Mel03"),
    ("kuwarsa",      "CULT_NOUN", "purification",                                                       "Mel93"),
    ("kuwarsah",     "CULT_NOUN", "purification-action",                                                "Mel93"),
    ("warwalan",     "CULT_NOUN", "offering",                                                            "Mel93"),
    ("warwalassa",   "CULT_NOUN", "of-offering",                                                          "Haw00"),
    ("uralli",       "CULT_NOUN", "blessing",                                                              "Mel93"),
    ("urallassa",    "CULT_NOUN", "of-blessing",                                                            "Haw00"),
    ("zalla",        "CULT_NOUN", "cult-image",                                                              "Mel03"),
    ("tipas",        "CULT_NOUN", "sky / heaven",                                              "Mel93"),
    ("hutarla",      "CULT_NOUN", "cult-pit",                                                    "Mel93"),
    ("tappassi",     "CULT_NOUN", "cult-vessel",                                              "Mel93"),
    ("titansa",      "CULT_NOUN", "consecration",                                                              "Mel93"),
    ("malhassa",     "CULT_NOUN", "cult-bread",                                                                "Mel93"),
    ("parna",        "CULT_NOUN", "house / temple",                                                             "Mel93"),
    ("parnassa",     "CULT_NOUN", "of-the-house",                                                                "Haw00"),
    ("alala",        "CULT_NOUN", "cult-cry",                                                                    "Mel93"),
    ("piha",         "CULT_NOUN", "splendour",                                  "Mel93"),
    ("waliya",       "CULT_NOUN", "good-thing",                                                       "Mel93"),
    ("luwa",         "CULT_NOUN", "purification-water",                                                           "Mel93"),
    ("nakkussi",     "CULT_NOUN", "scapegoat",                                                     "Mel93"),
    ("salahsa",      "CULT_NOUN", "cult-purificatum",                                                              "Mel93"),
    ("upati",        "CULT_NOUN", "estate / cult-land",                                                            "Mel93"),
    ("zursa",        "CULT_NOUN", "altar-stone",                                                                    "Mel93"),
    ("dupaduparsa",  "CULT_NOUN", "cult-dance",                                                                      "Mel93"),
    ("zaparha",      "CULT_NOUN", "vessel cult-vessel",                                                              "Mel93"),
    ("hararna",      "CULT_NOUN", "altar / podium",                                                                  "Mel93"),
    ("hulali",       "CULT_NOUN", "wool / cult-thread",                                                              "Mel93"),
    ("warpa",        "CULT_NOUN", "enclosure",                                                       "Mel93"),
    ("titaimi",      "CULT_NOUN", "nursling / cult-infant",                                                          "Mel93"),
    ("uppa",         "CULT_VERB", "to send up (offer)",                                                                "Mel93"),
    ("piya",         "CULT_VERB", "to give / dedicate",                                                                "Mel93"),
    ("anta-",        "CULT_VERB", "to call upon",                                                                "Mel93"),
    ("hwa",          "CULT_VERB", "to run / process",                                                                    "Mel93"),
    ("waliya-",      "CULT_VERB", "to libate / pour",                                                                    "Mel93"),
    ("luwa-",        "CULT_VERB", "to purify",                                                                            "Mel93"),
    ("massanahit",   "CULT_VERB", "to deify",                                                                             "Mel93"),
    ("dupi-",        "CULT_VERB", "to libate / strike",                                                                    "Mel93"),
    ("hilana",       "CULT_VERB", "to enter sanctuary",                                                                    "Mel93"),
    ("ishuwa",       "CULT_VERB", "to scatter (offering)",                                                                  "Mel93"),
    ("titai",        "CULT_VERB", "to consecrate",                                                                           "Mel93"),
    ("warpa-",       "CULT_VERB", "to enclose ritually",                                                                     "Mel93"),
    ("hulali-",      "CULT_VERB", "to wind / consecrate-thread",                                                              "Mel93"),
    ("kuwarsah-",    "CULT_VERB", "to purify",                                                                                 "Mel93"),
    ("hassa-",       "CULT_VERB", "to engender / consecrate",                                                                  "Mel93"),
    ("Lukka",        "TOPONYM",   "Lycia",                                                                                       "Mel03"),
    ("Lukkas",       "TOPONYM",   "Lukka s-form",                                                                                "Mel03"),
    ("Wilusa",       "TOPONYM",   "Troy / Ilion",                                                                                "Mel03"),
    ("Wilusas",      "TOPONYM",   "Wilusa s-form",                                                                                "Mel03"),
    ("Apasa",        "TOPONYM",   "Ephesos",                                                                    "Mel03"),
    ("Apasas",       "TOPONYM",   "Apasa s-form",                                                                                  "Mel03"),
    ("Millawanda",   "TOPONYM",   "Miletos",                                                                                       "Mel03"),
    ("Milawatas",    "TOPONYM",   "Millawanda variant",                                                                            "Mel03"),
    ("Karkisa",      "TOPONYM",   "Karkisa region",                                                                                "Mel03"),
    ("Karkisas",     "TOPONYM",   "Karkisa s-form",                                                                                "Mel03"),
    ("Masa",         "TOPONYM",   "Masa region",                                                                  "Mel03"),
    ("Pisidia",      "TOPONYM",   "Pisidia",                                                                                       "Mel03"),
    ("Tarhuntassa",  "TOPONYM",   "Luwic capital",                                                       "Mel03"),
    ("Kizzuwatna",   "TOPONYM",   "Luwic-area kingdom",                                                                            "Mel03"),
    ("Hattusa",      "TOPONYM",   "shared with Hatti",                                                                              "Mel03"),
    ("Sardis",       "TOPONYM",   "Lydian capital",                                                                                "Mel03"),
    ("Hyllus",       "TOPONYM",   "Lydian river-name",                                                                              "Mel03"),
    ("Kaikos",       "TOPONYM",   "Aeolian-Luwic river-name",                                                                       "Mel03"),
    ("Karkemish",    "TOPONYM",   "HLuw. cult-centre",                                                                              "Haw00"),
    ("Maliya",       "TOPONYM",   "Maliya river",                                                                            "Mel03"),
    ("Saputa",       "TOPONYM",   "Luwic-area cult-site",                                                                            "Haw00"),
    ("Tarsa",        "TOPONYM",   "Tarsos (Luwic)",                                                                                  "Mel03"),
    ("Pina",         "TOPONYM",   "Lycian Pinara",                                                                                   "Mel03"),
    ("Pinara",       "TOPONYM",   "Lycian city Pinara",                                                                              "Mel03"),
    ("Telmessos",    "TOPONYM",   "Lycian city",                                                                                     "Mel03"),
    ("Limyra",       "TOPONYM",   "Lycian city",                                                                                     "Mel03"),
    ("Xanthos",      "TOPONYM",   "Lycian capital",                                                                                  "Mel03"),
    ("Patara",       "TOPONYM",   "Lycian city",                                                                                     "Mel03"),
    ("Idrias",       "TOPONYM",   "Carian Idrias",                                                                                    "Mel03"),
    ("Mylasa",       "TOPONYM",   "Carian capital",                                                                                  "Mel03"),
    ("Kaunos",       "TOPONYM",   "Carian Kaunos",                                                                                   "Mel03"),
    ("hantawat",     "ROYAL_TITLE","king",                                                                                            "Mel93"),
    ("hantawatis",   "ROYAL_TITLE","king s-form",                                                                                     "Mel93"),
    ("kuna",         "ROYAL_TITLE","ruler",                                                                                             "Mel93"),
    ("urhi",         "EPITHET",    "stag-like / strong",                                                                                "Mel93"),
    ("ura",          "EPITHET",    "great",                                                                                              "Mel93"),
    ("uras",         "EPITHET",    "great s-form",                                                                                       "Mel93"),
    ("parnili",      "EPITHET",    "of-the-house",                                                                                       "Mel93"),
    ("annan",        "EPITHET",    "of mother",                                                                          "Mel93"),
    ("tatis",        "EPITHET",    "of father",                                                                           "Mel93"),
    ("nakkis",       "EPITHET",    "heavy / honoured",                                                                                     "Mel93"),
    ("pihammas",     "EPITHET",    "splendid",                                                                     "Mel93"),
    ("walwannis",    "EPITHET",    "lion-attributive",                                                                                      "Mel93"),
    ("kummiyas",     "EPITHET",    "of pure place",                                                                          "Mel93"),
    ("hashshu",      "EPITHET",    "king-epithet",                                                                                            "Mel93"),
    ("sarli",        "EPITHET",    "high / lofty",                                                                                            "Mel93"),
    ("muwa",         "EPITHET",    "strong / forceful",                                                                                       "Mel93"),
    ("muwattalli",   "EPITHET",    "strongest",                                                                              "Mel93"),
]
assert len(LUWIC_CULT) == 130, f"expected 130 Luwic entries, got {len(LUWIC_CULT)}"


# =================================================================
# C. SHARED SKELETON + MATCHER ENGINE
# =================================================================
VOWELS_BASE = set("aeiouAEIOU")
SEMIVOWELS_BASE = set("jwyhJWYH")


def skeleton_r251(s: str) -> str:
    """R251-style skeleton (used in R251 inventories).

    Steps:
      1. lower-case, ch->k, th->t, ph->p, rh->r
      2. drop digits, dashes
      3. drop vowels and semi-vowels (default h is semivowel)
      4. collapse repeated consonants
    """
    s = s.lower()
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r"))
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS_BASE and ch not in SEMIVOWELS_BASE:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def skeleton_r263(s: str, *,
                  vowels: Optional[set] = None,
                  semivowels: Optional[set] = None,
                  collapse_repeats: bool = True) -> str:
    """R263-style skeleton with sh->s normalisation and parametrisation."""
    if vowels is None:
        vowels = VOWELS_BASE
    if semivowels is None:
        semivowels = SEMIVOWELS_BASE
    s = s.lower()
    s = s.replace("-", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "*":
            j = i + 1
            while j < len(s) and s[j].isdigit():
                j += 1
            i = j
            continue
        if ch.isdigit():
            i += 1
            continue
        if ch.isalpha() and ch not in vowels and ch not in semivowels:
            if collapse_repeats:
                if not out or out[-1] != ch:
                    out.append(ch)
            else:
                out.append(ch)
        i += 1
    return "".join(out)


# ----------------------------------------------------------------
# Symmetric matcher  (R273 spec): apply min_len floor to DIRECT,
# INFIX, INFIX-REV uniformly.  Promotes to STRONG only if both
# skeletons satisfy floor; otherwise demotes to PARTIAL grade.
# ----------------------------------------------------------------
def classify_symmetric(skel_a: str, skel_b: str, *,
                       min_len: int = 3,
                       min_shared: int = 3) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        else:
            return "DIRECT-LO"      # demoted to PARTIAL grade
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        else:
            return "INFIX-LO"       # demoted to PARTIAL grade
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        else:
            return "INFIX-REV-LO"   # demoted to PARTIAL grade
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


def classify_asymmetric(skel_a: str, skel_b: str, *,
                        min_shared: int = 3) -> str:
    """R251/R263 ORIGINAL matcher: DIRECT at any length, INFIX/INFIX-REV
    at any length (no floor).  Re-implemented for reference."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
    if skel_a in skel_b:
        return "INFIX"
    if skel_b in skel_a:
        return "INFIX-REV"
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


# Kinds classification under symmetric matcher:
SYM_STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
SYM_PARTIAL_KINDS = {"DIRECT-LO", "INFIX-LO", "INFIX-REV-LO",
                     "SHARED-STEM", "DRIFT"}
ASYM_STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}


def label_sym(kind: str) -> str:
    if kind in SYM_STRONG_KINDS:
        return "MATCHED"
    if kind in SYM_PARTIAL_KINDS:
        return "PARTIAL"
    return "NOT-FOUND"


def label_asym(kind: str) -> str:
    if kind in ASYM_STRONG_KINDS:
        return "MATCHED"
    if kind in ("SHARED-STEM", "DRIFT"):
        return "PARTIAL"
    return "NOT-FOUND"


# =================================================================
# D. STATS (stdlib)
# =================================================================
def spearman_rho(xs: List[float], ys: List[float]) -> float:
    def ranks(arr):
        n = len(arr)
        idx = sorted(range(n), key=lambda i: arr[i])
        ranks_local = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and arr[idx[j + 1]] == arr[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                ranks_local[idx[k]] = avg
            i = j + 1
        return ranks_local
    rx = ranks(xs)
    ry = ranks(ys)
    n = len(xs)
    if n == 0:
        return 0.0
    mean_x = sum(rx) / n
    mean_y = sum(ry) / n
    num = sum((rx[i] - mean_x) * (ry[i] - mean_y) for i in range(n))
    den_x = math.sqrt(sum((rx[i] - mean_x) ** 2 for i in range(n)))
    den_y = math.sqrt(sum((ry[i] - mean_y) ** 2 for i in range(n)))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num / (den_x * den_y)


def chisq_independence(table: List[List[int]]) -> Tuple[float, int, float]:
    rows = len(table)
    cols = len(table[0]) if rows else 0
    row_tot = [sum(r) for r in table]
    col_tot = [sum(table[r][c] for r in range(rows)) for c in range(cols)]
    grand = sum(row_tot)
    chi2 = 0.0
    for r in range(rows):
        for c in range(cols):
            exp = row_tot[r] * col_tot[c] / grand if grand else 0
            if exp > 0:
                chi2 += (table[r][c] - exp) ** 2 / exp
    dof = (rows - 1) * (cols - 1)
    if dof <= 0 or chi2 <= 0:
        return chi2, dof, 1.0
    z = ((chi2 / dof) ** (1.0 / 3.0) - (1 - 2.0 / (9 * dof))) / math.sqrt(2.0 / (9 * dof))
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, dof, p


def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


# =================================================================
# E. R251 SYMMETRIC RE-RUN
# =================================================================
DOMAINS = ["TOPONYM", "CULT", "THEONYM", "KINSHIP", "BODY/NATURAL", "ADMIN"]
PREDICTED_GRADIENT = DOMAINS[:]


def r251_run_matching(inventory: Dict[str, List[Tuple[str, str, str, str]]],
                       *, matcher: str = "sym",
                       min_len: int = 3) -> Dict[str, List[tuple]]:
    """Run matching for an R251 inventory.

    matcher = "sym"  : symmetric floor on DIRECT/INFIX/INFIX-REV
    matcher = "asym" : original R251 (no floor)
    """
    per_token: Dict[str, List[tuple]] = {}
    for dom in DOMAINS:
        rows = []
        for src_form, gr_reflex, source, gloss in inventory.get(dom, []):
            if gr_reflex:
                a = skeleton_r251(src_form)
                b = skeleton_r251(gr_reflex)
                if matcher == "sym":
                    kind = classify_symmetric(a, b, min_len=min_len)
                    label = label_sym(kind)
                else:
                    kind = classify_asymmetric(a, b)
                    label = label_asym(kind)
            else:
                kind = "NONE"
                label = "NOT-FOUND"
            rows.append((src_form, gr_reflex, source, gloss, kind, label))
        per_token[dom] = rows
    return per_token


def r251_per_domain_rates(per_token: Dict[str, List[tuple]]) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for dom in DOMAINS:
        rows = per_token[dom]
        n = len(rows)
        matched = sum(1 for r in rows if r[5] == "MATCHED")
        partial = sum(1 for r in rows if r[5] == "PARTIAL")
        notfound = sum(1 for r in rows if r[5] == "NOT-FOUND")
        lenient = (matched + partial) / n if n else 0.0
        strict = matched / n if n else 0.0
        out[dom] = {
            "N": n,
            "matched": matched,
            "partial": partial,
            "notfound": notfound,
            "lenient": lenient,
            "strict": strict,
        }
    return out


def r251_event_metrics(rates: Dict[str, dict]
                       ) -> Tuple[float, float, float, float, str]:
    """Return (gap_pp, rho, chi2_p, top_rate, verdict-on-R178-thresholds).

    Uses the SAME logic as R251: gap = TOP_lenient - ADM_lenient,
    rho on lenient rates against predicted gradient, chi-square
    over (matched, partial, notfound) x DOMAINS.
    Verdict thresholds (R178): STRONG if gap>=60pp AND rho>=0.5 AND p<=0.05
                                PARTIAL if gap>=30pp AND rho>=0.3
                                WEAK otherwise.
    """
    pred_rank = {d: (len(DOMAINS) - i) for i, d in enumerate(PREDICTED_GRADIENT)}
    pred_vec = [pred_rank[d] for d in DOMAINS]
    lenient_vec = [rates[d]["lenient"] for d in DOMAINS]
    rho = spearman_rho(pred_vec, lenient_vec)
    table = [[rates[d]["matched"], rates[d]["partial"], rates[d]["notfound"]]
             for d in DOMAINS]
    chi2, dof, p = chisq_independence(table)
    top = rates["TOPONYM"]["lenient"]
    adm = rates["ADMIN"]["lenient"]
    gap = (top - adm) * 100.0
    if gap >= 60.0 and rho >= 0.5 and p <= 0.05:
        v = "STRONG"
    elif gap >= 30.0 and rho >= 0.3:
        v = "PARTIAL"
    else:
        v = "WEAK"
    return gap, rho, p, top, v


def r251_pooled_metrics(rates_a: Dict[str, dict], rates_b: Dict[str, dict]
                        ) -> Tuple[Dict[str, float], float, float, float, str]:
    pooled_rates: Dict[str, float] = {}
    for d in DOMAINS:
        a_n = rates_a[d]["N"]; b_n = rates_b[d]["N"]
        a_m = rates_a[d]["matched"] + rates_a[d]["partial"]
        b_m = rates_b[d]["matched"] + rates_b[d]["partial"]
        n = a_n + b_n
        m = a_m + b_m
        pooled_rates[d] = (m / n) if n else 0.0
    pred_rank = {d: (len(DOMAINS) - i) for i, d in enumerate(PREDICTED_GRADIENT)}
    pred_vec = [pred_rank[d] for d in DOMAINS]
    pooled_vec = [pooled_rates[d] for d in DOMAINS]
    pooled_rho = spearman_rho(pred_vec, pooled_vec)
    table = [[0, 0, 0] for _ in DOMAINS]
    for i, d in enumerate(DOMAINS):
        for r in (rates_a, rates_b):
            table[i][0] += r[d]["matched"]
            table[i][1] += r[d]["partial"]
            table[i][2] += r[d]["notfound"]
    chi2, dof, p = chisq_independence(table)
    gap = (pooled_rates["TOPONYM"] - pooled_rates["ADMIN"]) * 100.0
    if gap >= 60.0 and pooled_rho >= 0.5 and p <= 0.05:
        v = "STRONG"
    elif gap >= 30.0 and pooled_rho >= 0.3:
        v = "PARTIAL"
    else:
        v = "WEAK"
    return pooled_rates, gap, pooled_rho, p, v


# =================================================================
# F. R263 SYMMETRIC RE-RUN
# =================================================================
ROLE_COMPATIBLE: Dict[str, set] = {
    "HEADER":    {"CULT_VERB", "CULT_NOUN", "EPITHET", "ROYAL_TITLE"},
    "THEONYM":   {"THEONYM"},
    "TOPONYM":   {"TOPONYM"},
    "CULT_VERB": {"CULT_VERB", "CULT_NOUN"},
    "APPELL":    {"EPITHET", "ROYAL_TITLE", "CULT_NOUN", "THEONYM"},
}


def r263_best_match(lina_form: str, lina_role: str,
                    lexicon: List[Tuple[str, str, str, str]],
                    *, skel_kwargs: dict,
                    matcher: str = "sym",
                    min_len: int = 3,
                    min_shared: int = 3) -> dict:
    skel_a = skeleton_r263(lina_form, **skel_kwargs)
    if not skel_a:
        return {"lexeme": "", "role": "", "skel_a": skel_a, "skel_b": "",
                "kind": "NONE", "role_match": False, "score": "NONE"}
    compat = ROLE_COMPATIBLE.get(lina_role, set())
    # Priority ordering -- DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT
    # > (LO-grade) > NONE
    KIND_PRIORITY = {
        "DIRECT": 8, "INFIX": 7, "INFIX-REV": 6,
        "SHARED-STEM": 5, "DRIFT": 4,
        "DIRECT-LO": 3, "INFIX-LO": 2, "INFIX-REV-LO": 1,
        "NONE": 0,
    }
    best = None
    best_key = (-1, -1, -1)
    for lex_form, lex_role, gloss, source in lexicon:
        skel_b = skeleton_r263(lex_form, **skel_kwargs)
        if not skel_b:
            continue
        if matcher == "sym":
            kind = classify_symmetric(skel_a, skel_b,
                                      min_len=min_len, min_shared=min_shared)
        else:
            kind = classify_asymmetric(skel_a, skel_b, min_shared=min_shared)
        if kind == "NONE":
            continue
        rm = 1 if lex_role in compat else 0
        key = (KIND_PRIORITY[kind], rm, len(skel_b))
        if key > best_key:
            best_key = key
            best = {
                "lexeme": lex_form, "role": lex_role,
                "gloss": gloss, "source": source,
                "skel_a": skel_a, "skel_b": skel_b,
                "kind": kind, "role_match": bool(rm),
            }
    if best is None:
        return {"lexeme": "", "role": "", "skel_a": skel_a, "skel_b": "",
                "kind": "NONE", "role_match": False, "score": "NONE"}
    kind = best["kind"]
    rm = best["role_match"]
    if matcher == "sym":
        strong_set = SYM_STRONG_KINDS
        weak_set = SYM_PARTIAL_KINDS
    else:
        strong_set = ASYM_STRONG_KINDS
        weak_set = {"SHARED-STEM", "DRIFT"}
    if kind in strong_set and rm:
        score = "STRONG"
    elif kind in strong_set or (kind in weak_set and rm):
        score = "PARTIAL"
    else:
        score = "NONE"
    best["score"] = score
    return best


def r263_run_one(libation, lexicon, *, skel_kwargs, matcher="sym",
                 min_len=3, min_shared=3) -> dict:
    results = []
    counts = {"STRONG": 0, "PARTIAL": 0, "NONE": 0}
    by_domain = {d: {"STRONG": 0, "PARTIAL": 0, "NONE": 0}
                 for d in ("HEADER", "THEONYM", "TOPONYM",
                           "CULT_VERB", "APPELL")}
    for lina_form, lina_role, lina_gloss in libation:
        match = r263_best_match(lina_form, lina_role, lexicon,
                                skel_kwargs=skel_kwargs,
                                matcher=matcher,
                                min_len=min_len, min_shared=min_shared)
        results.append((lina_form, lina_role, lina_gloss, match))
        counts[match["score"]] += 1
        by_domain[lina_role][match["score"]] += 1
    return {"per_token": results, "counts": counts, "by_domain": by_domain}


# R263 matcher variant sweep (V1-V5) under SYMMETRIC matcher
SYM_MATCHER_VARIANTS = [
    ("V1_baseline",
     {"vowels": VOWELS_BASE, "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": True}, 3),
    ("V2_no_repeat_collapse",
     {"vowels": VOWELS_BASE, "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": False}, 3),
    ("V3_strict_min_shared_4",
     {"vowels": VOWELS_BASE, "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": True}, 4),
    ("V4_h_is_consonant",
     {"vowels": VOWELS_BASE, "semivowels": set("jwyJWY"),
      "collapse_repeats": True}, 3),
    ("V5_min_shared_2",
     {"vowels": VOWELS_BASE, "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": True}, 2),
]


# =================================================================
# G. BAYESIAN UPDATE (R269 H_ANATOLIAN_IE posterior)
# =================================================================
# R269 L2 posterior:
#   p(H_ANATOLIAN_IE) = 0.4201
#   p(H_HATTIC)       = 0.2452
#   p(H_LUWIC)        = 0.2271
#   p(H_TYRSENIAN)    = 0.0500 (approx)
#   p(H_AEGEAN_NEOLITHIC) = 0.0500
#   p(H_OTHER)        = 0.0576
#
# R269 used R251 LR = 2.00 for H_ANATOLIAN_IE and H_LUWIC.  If R251
# survives symmetric matcher with gap >= 60pp, the LR stays 2.00.
# If gap drops below +30pp the LR would weaken to ~1.0.  If the
# verdict drops to WEAK, the LR should be ~0.5 (R251 evidence is
# now AGAINST the elevation of H_ANATOLIAN_IE).
#
# R269 also used R263 LR = 1.50 for H_HATTIC.  If the symmetric
# matcher preserves Hattic-modal-4/5 the LR stays at 1.50; if not,
# it weakens to ~1.0 (no preference between H_HATTIC and H_LUWIC).

# Approx R269 L2 prior (before R251 / R263 LR injection but assuming
# all OTHER evidence already applied).
# We reverse-engineer by dividing the R269 posteriors by the R269
# LRs for these two studies.
R269_POST_ANAT  = 0.4201
R269_POST_HATTIC = 0.2452
R269_POST_LUWIC  = 0.2271
R269_R251_LR_ANAT  = 2.00  # R269 used 2.0 for H_ANATOLIAN_IE
R269_R251_LR_LUWIC = 2.00
R269_R251_LR_HATTIC = 1.15
R269_R263_LR_HATTIC = 1.50
R269_R263_LR_ANAT  = 0.95
R269_R263_LR_LUWIC = 0.95

# Hypothesis priors that R269 fed in (per the R269 results):
R269_L2_PRIOR = {
    "H_ANATOLIAN_IE":   0.3000,
    "H_HATTIC":         0.3000,
    "H_LUWIC":          0.2000,
    "H_TYRSENIAN":      0.1000,
    "H_AEGEAN_NEOLITHIC": 0.0500,
    "H_OTHER":          0.0500,
}


def apply_lrs(priors: Dict[str, float],
              lrs: Dict[str, float]) -> Dict[str, float]:
    """Multiply priors by per-hypothesis LRs and renormalise."""
    unnorm = {k: priors[k] * lrs.get(k, 1.0) for k in priors}
    z = sum(unnorm.values())
    return {k: v / z for k, v in unnorm.items()}


# =================================================================
# H. REPORT BUILDER
# =================================================================
def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R274 -- SYMMETRIC-MATCHER RE-TEST of R251 (Hit/Luw -> Greek)")
    add("        and R263 (Hattic vs Luwic head-to-head on libation)")
    add(bar)
    add("")
    add("R273 found that closing the asymmetric DIRECT loophole (apply")
    add("min-skel-len=3 to BOTH DIRECT and INFIX uniformly) drops admin")
    add("rate from 38% to 6% and libation from 27.5% to 15.7%, reversing")
    add("R270's anomaly to match R207's prediction directionally.  R274")
    add("re-tests the two most-load-bearing Anatolian-IE matcher results")
    add("under the symmetric matcher.")
    add("")

    # =================================================================
    # PART 1: R251 RE-TEST
    # =================================================================
    add(bar)
    add("PART 1.  R251 (Hit/Luw -> Greek) symmetric re-test")
    add(bar)
    add("")
    add("R251 baseline (ASYMMETRIC matcher):")
    add("  Hit->Gk      : gap +64.0pp  rho +0.880  p=3.04e-08  STRONG")
    add("  Luw->Gk      : gap +60.0pp  rho +0.676  p=8.04e-08  STRONG")
    add("  LBA composite: gap +62.0pp  rho +0.880  p=3.28e-17  STRONG")
    add("")
    add("KEY QUESTION: does the gap remain >= +60pp under the symmetric")
    add("matcher?  If yes, R251 STRONG verdict is preserved (gap-based")
    add("comparisons are robust to chance-floor inflation that affects")
    add("both endpoints).  If the gap drops below +30pp, R251 fails.")
    add("")

    # --- Run R251 inventories under SYM matcher
    hit_sym = r251_run_matching(HITTITE_TOKENS, matcher="sym", min_len=3)
    luw_sym = r251_run_matching(LUWIAN_TOKENS,  matcher="sym", min_len=3)
    hit_sym_rates = r251_per_domain_rates(hit_sym)
    luw_sym_rates = r251_per_domain_rates(luw_sym)

    # --- For reference: ASYM re-run (should match R251 reported)
    hit_asym = r251_run_matching(HITTITE_TOKENS, matcher="asym")
    luw_asym = r251_run_matching(LUWIAN_TOKENS,  matcher="asym")
    hit_asym_rates = r251_per_domain_rates(hit_asym)
    luw_asym_rates = r251_per_domain_rates(luw_asym)

    # --- Hittite per-domain table
    add("--- HITTITE -> GREEK per-domain rates (sem-fair lenient) ---")
    add(f"  {'domain':<13s} {'N':>3s} | "
        f"{'ASYM lenient':>13s} {'ASYM strict':>12s} | "
        f"{'SYM lenient':>12s} {'SYM strict':>11s}")
    add("  " + "-" * 70)
    for d in DOMAINS:
        ar = hit_asym_rates[d]
        sr = hit_sym_rates[d]
        add(f"  {d:<13s} {ar['N']:>3d} | "
            f"{fmt_pct(ar['lenient']):>13s} {fmt_pct(ar['strict']):>12s} | "
            f"{fmt_pct(sr['lenient']):>12s} {fmt_pct(sr['strict']):>11s}")
    add("")

    # --- Luwian per-domain table
    add("--- LUWIAN -> GREEK per-domain rates (sem-fair lenient) ---")
    add(f"  {'domain':<13s} {'N':>3s} | "
        f"{'ASYM lenient':>13s} {'ASYM strict':>12s} | "
        f"{'SYM lenient':>12s} {'SYM strict':>11s}")
    add("  " + "-" * 70)
    for d in DOMAINS:
        ar = luw_asym_rates[d]
        sr = luw_sym_rates[d]
        add(f"  {d:<13s} {ar['N']:>3d} | "
            f"{fmt_pct(ar['lenient']):>13s} {fmt_pct(ar['strict']):>12s} | "
            f"{fmt_pct(sr['lenient']):>12s} {fmt_pct(sr['strict']):>11s}")
    add("")

    # --- Event metrics: ASYM vs SYM
    hit_asym_gap, hit_asym_rho, hit_asym_p, hit_asym_top, hit_asym_v = \
        r251_event_metrics(hit_asym_rates)
    luw_asym_gap, luw_asym_rho, luw_asym_p, luw_asym_top, luw_asym_v = \
        r251_event_metrics(luw_asym_rates)
    hit_sym_gap, hit_sym_rho, hit_sym_p, hit_sym_top, hit_sym_v = \
        r251_event_metrics(hit_sym_rates)
    luw_sym_gap, luw_sym_rho, luw_sym_p, luw_sym_top, luw_sym_v = \
        r251_event_metrics(luw_sym_rates)

    # --- Composite metrics
    asym_pool, asym_pool_gap, asym_pool_rho, asym_pool_p, asym_pool_v = \
        r251_pooled_metrics(hit_asym_rates, luw_asym_rates)
    sym_pool, sym_pool_gap, sym_pool_rho, sym_pool_p, sym_pool_v = \
        r251_pooled_metrics(hit_sym_rates,  luw_sym_rates)

    add("--- R251 event metrics:  ASYM vs SYM ---")
    add(f"  {'event':<18s} {'matcher':<6s} | "
        f"{'gap':>7s} {'rho':>8s} {'p':>12s}  verdict")
    add("  " + "-" * 64)
    add(f"  {'Hit->Gk':<18s} {'ASYM':<6s} | "
        f"{hit_asym_gap:+6.1f}p {hit_asym_rho:+0.3f}   {hit_asym_p:.3e}  "
        f"{hit_asym_v}")
    add(f"  {'Hit->Gk':<18s} {'SYM':<6s} | "
        f"{hit_sym_gap:+6.1f}p {hit_sym_rho:+0.3f}   {hit_sym_p:.3e}  "
        f"{hit_sym_v}")
    add(f"  {'Luw->Gk':<18s} {'ASYM':<6s} | "
        f"{luw_asym_gap:+6.1f}p {luw_asym_rho:+0.3f}   {luw_asym_p:.3e}  "
        f"{luw_asym_v}")
    add(f"  {'Luw->Gk':<18s} {'SYM':<6s} | "
        f"{luw_sym_gap:+6.1f}p {luw_sym_rho:+0.3f}   {luw_sym_p:.3e}  "
        f"{luw_sym_v}")
    add(f"  {'LBA composite':<18s} {'ASYM':<6s} | "
        f"{asym_pool_gap:+6.1f}p {asym_pool_rho:+0.3f}   {asym_pool_p:.3e}  "
        f"{asym_pool_v}")
    add(f"  {'LBA composite':<18s} {'SYM':<6s} | "
        f"{sym_pool_gap:+6.1f}p {sym_pool_rho:+0.3f}   {sym_pool_p:.3e}  "
        f"{sym_pool_v}")
    add("")

    # --- Delta vs baseline
    add("--- R251 deltas (SYM - ASYM) ---")
    add(f"  Hit->Gk:       gap delta = {hit_sym_gap - hit_asym_gap:+5.1f} pp"
        f"     rho delta = {hit_sym_rho - hit_asym_rho:+0.3f}")
    add(f"  Luw->Gk:       gap delta = {luw_sym_gap - luw_asym_gap:+5.1f} pp"
        f"     rho delta = {luw_sym_rho - luw_asym_rho:+0.3f}")
    add(f"  LBA composite: gap delta = {sym_pool_gap - asym_pool_gap:+5.1f} pp"
        f"     rho delta = {sym_pool_rho - asym_pool_rho:+0.3f}")
    add("")

    # --- Verdict R251
    hit_survives = (hit_sym_v in ("STRONG", "PARTIAL"))
    luw_survives = (luw_sym_v in ("STRONG", "PARTIAL"))
    composite_survives = (sym_pool_v in ("STRONG", "PARTIAL"))
    hit_strong_kept = (hit_sym_v == "STRONG")
    luw_strong_kept = (luw_sym_v == "STRONG")
    composite_strong_kept = (sym_pool_v == "STRONG")

    add(bar)
    add("R251 SYMMETRIC VERDICT")
    add(bar)
    if hit_strong_kept and luw_strong_kept and composite_strong_kept:
        r251_verdict = "STRONG-PRESERVED"
        add(">>> R251 STRONG VERDICT FULLY PRESERVED under symmetric matcher.")
        add("    All three events (Hit, Luw, composite) clear the R178 STRONG")
        add("    bar with gap >= +60pp, rho >= +0.5, p <= 0.05.")
    elif hit_survives and luw_survives and composite_survives:
        r251_verdict = "PARTIAL-PRESERVED"
        add(">>> R251 PARTIALLY PRESERVED: events remain PARTIAL/STRONG but")
        add("    not all clear the STRONG bar.  The chain validation is")
        add("    preserved (gap-based comparison is robust); absolute")
        add("    likelihoods over-stated in the original report.")
    elif hit_survives or luw_survives:
        r251_verdict = "PARTIAL-MIXED"
        add(">>> R251 MIXED: at least one event survives but not all.")
    else:
        r251_verdict = "FAILED"
        add(">>> R251 FAILS under symmetric matcher: neither event clears the")
        add("    PARTIAL bar.  Original STRONG verdict was matcher-driven.")
    add("")
    add(f"  Hit->Gk verdict      : {hit_sym_v}")
    add(f"  Luw->Gk verdict      : {luw_sym_v}")
    add(f"  LBA composite verdict: {sym_pool_v}")
    add("")

    # =================================================================
    # PART 2: R263 RE-TEST
    # =================================================================
    add(bar)
    add("PART 2.  R263 (Hattic vs Luwic on LinA libation) symmetric re-test")
    add(bar)
    add("")
    add("R263 baseline (ASYMMETRIC matcher V1):")
    add("  HATTIC : STRONG 40  PARTIAL 10  NONE  1   strict 78.4%")
    add("  LUWIC  : STRONG 31  PARTIAL 20  NONE  0   strict 60.8%")
    add("  Differential (Luwic - Hattic):  STRONG -9   LENIENT +1")
    add("  Modal across V1-V5: Hattic 4/5, Luwic 0/5, mixed 1/5")
    add("")
    add("KEY QUESTION: does Hattic still win STRONG overall under the")
    add("symmetric matcher?")
    add("")

    # --- Baseline V1 SYM run
    cfg_name, cfg_kw, cfg_minshared = SYM_MATCHER_VARIANTS[0]
    h_sym_run = r263_run_one(LIBATION, HATTIC_CULT,
                              skel_kwargs=cfg_kw, matcher="sym",
                              min_len=3, min_shared=cfg_minshared)
    l_sym_run = r263_run_one(LIBATION, LUWIC_CULT,
                              skel_kwargs=cfg_kw, matcher="sym",
                              min_len=3, min_shared=cfg_minshared)

    # --- ASYM reference re-run
    h_asym_run = r263_run_one(LIBATION, HATTIC_CULT,
                               skel_kwargs=cfg_kw, matcher="asym",
                               min_shared=cfg_minshared)
    l_asym_run = r263_run_one(LIBATION, LUWIC_CULT,
                               skel_kwargs=cfg_kw, matcher="asym",
                               min_shared=cfg_minshared)

    # --- Aggregate
    add("--- R263 V1 aggregate counts ---")
    add(f"  {'substrate':<10s} {'matcher':<6s} | "
        f"{'STRONG':>7s} {'PARTIAL':>8s} {'NONE':>6s} | "
        f"{'lenient':>9s} {'strict':>9s}")
    add("  " + "-" * 68)
    for label, run in (("HATTIC", h_asym_run), ("LUWIC", l_asym_run)):
        c = run["counts"]; n = sum(c.values())
        add(f"  {label:<10s} {'ASYM':<6s} | "
            f"{c['STRONG']:>7d} {c['PARTIAL']:>8d} {c['NONE']:>6d} | "
            f"{fmt_pct((c['STRONG']+c['PARTIAL'])/n):>9s} "
            f"{fmt_pct(c['STRONG']/n):>9s}")
    for label, run in (("HATTIC", h_sym_run), ("LUWIC", l_sym_run)):
        c = run["counts"]; n = sum(c.values())
        add(f"  {label:<10s} {'SYM':<6s} | "
            f"{c['STRONG']:>7d} {c['PARTIAL']:>8d} {c['NONE']:>6d} | "
            f"{fmt_pct((c['STRONG']+c['PARTIAL'])/n):>9s} "
            f"{fmt_pct(c['STRONG']/n):>9s}")
    add("")

    # Differentials
    h_asym_c = h_asym_run["counts"]
    l_asym_c = l_asym_run["counts"]
    h_sym_c = h_sym_run["counts"]
    l_sym_c = l_sym_run["counts"]
    add(f"  ASYM differential (Luwic - Hattic): STRONG "
        f"{l_asym_c['STRONG']-h_asym_c['STRONG']:+d}    LENIENT "
        f"{(l_asym_c['STRONG']+l_asym_c['PARTIAL'])-(h_asym_c['STRONG']+h_asym_c['PARTIAL']):+d}")
    add(f"  SYM  differential (Luwic - Hattic): STRONG "
        f"{l_sym_c['STRONG']-h_sym_c['STRONG']:+d}    LENIENT "
        f"{(l_sym_c['STRONG']+l_sym_c['PARTIAL'])-(h_sym_c['STRONG']+h_sym_c['PARTIAL']):+d}")
    add("")

    # --- Per-domain breakdown SYM
    add("--- R263 per-domain breakdown (SYM V1) ---")
    domains_lib = ("HEADER", "THEONYM", "TOPONYM", "CULT_VERB", "APPELL")
    add(f"  {'domain':<10s} {'N':>3s} | "
        f"{'HATT.STR':>8s} {'HATT.PAR':>8s} {'HATT.NON':>8s} | "
        f"{'LUWC.STR':>8s} {'LUWC.PAR':>8s} {'LUWC.NON':>8s} | "
        f"{'len.diff':>10s}")
    add("  " + "-" * 95)
    n_by_dom = {d: 0 for d in domains_lib}
    for _, role, _ in LIBATION:
        n_by_dom[role] += 1
    for d in domains_lib:
        h = h_sym_run["by_domain"][d]
        l = l_sym_run["by_domain"][d]
        n = n_by_dom[d]
        h_len = (h["STRONG"] + h["PARTIAL"]) / n if n else 0
        l_len = (l["STRONG"] + l["PARTIAL"]) / n if n else 0
        delta = l_len - h_len
        add(f"  {d:<10s} {n:>3d} | "
            f"{h['STRONG']:>8d} {h['PARTIAL']:>8d} {h['NONE']:>8d} | "
            f"{l['STRONG']:>8d} {l['PARTIAL']:>8d} {l['NONE']:>8d} | "
            f"{100*delta:+7.1f} pp")
    add("")
    add("--- R263 per-domain breakdown (ASYM V1, baseline reference) ---")
    add(f"  {'domain':<10s} {'N':>3s} | "
        f"{'HATT.STR':>8s} {'HATT.PAR':>8s} {'HATT.NON':>8s} | "
        f"{'LUWC.STR':>8s} {'LUWC.PAR':>8s} {'LUWC.NON':>8s}")
    add("  " + "-" * 86)
    for d in domains_lib:
        h = h_asym_run["by_domain"][d]
        l = l_asym_run["by_domain"][d]
        n = n_by_dom[d]
        add(f"  {d:<10s} {n:>3d} | "
            f"{h['STRONG']:>8d} {h['PARTIAL']:>8d} {h['NONE']:>8d} | "
            f"{l['STRONG']:>8d} {l['PARTIAL']:>8d} {l['NONE']:>8d}")
    add("")

    # --- Per-domain DIFFERENTIAL ASYM vs SYM
    add("--- R263 per-domain STRONG differentials (Hattic - Luwic) ---")
    add(f"  {'domain':<10s} {'N':>3s} | {'ASYM':>10s} {'SYM':>10s}  comment")
    add("  " + "-" * 60)
    for d in domains_lib:
        h_a = h_asym_run["by_domain"][d]
        l_a = l_asym_run["by_domain"][d]
        h_s = h_sym_run["by_domain"][d]
        l_s = l_sym_run["by_domain"][d]
        n = n_by_dom[d]
        d_asym = h_a["STRONG"] - l_a["STRONG"]
        d_sym = h_s["STRONG"] - l_s["STRONG"]
        if (d_asym > 0) == (d_sym > 0):
            comment = "sign preserved"
        elif d_sym == 0 or d_asym == 0:
            comment = "one zero"
        else:
            comment = "SIGN FLIPPED"
        add(f"  {d:<10s} {n:>3d} | "
            f"H {h_a['STRONG']}-L {l_a['STRONG']} = {d_asym:+d}    "
            f"H {h_s['STRONG']}-L {l_s['STRONG']} = {d_sym:+d}  "
            f"({comment})")
    add("")

    # --- SWEEP across V1-V5 under SYM
    add("--- R263 matcher sweep V1-V5 under SYM ---")
    add(f"  {'variant':<26s}  {'HATT.S':>6s} {'HATT.P':>6s} {'HATT.N':>6s}"
        f"  {'LUWC.S':>6s} {'LUWC.P':>6s} {'LUWC.N':>6s}  {'lenient diff':>13s}"
        f"  {'modal':<8s}")
    add("  " + "-" * 95)
    sweep_sym = []
    for vname, vcfg, vminshared in SYM_MATCHER_VARIANTS:
        h_run = r263_run_one(LIBATION, HATTIC_CULT,
                              skel_kwargs=vcfg, matcher="sym",
                              min_len=3, min_shared=vminshared)
        l_run = r263_run_one(LIBATION, LUWIC_CULT,
                              skel_kwargs=vcfg, matcher="sym",
                              min_len=3, min_shared=vminshared)
        h_c = h_run["counts"]; l_c = l_run["counts"]
        n = sum(h_c.values())
        diff = ((l_c["STRONG"] + l_c["PARTIAL"]) -
                (h_c["STRONG"] + h_c["PARTIAL"])) / n
        # Modal: which substrate has higher STRONG count?
        if l_c["STRONG"] > h_c["STRONG"]:
            modal = "LUWIC"
        elif h_c["STRONG"] > l_c["STRONG"]:
            modal = "HATTIC"
        else:
            modal = "tie"
        sweep_sym.append((vname, h_run, l_run, diff, modal))
        add(f"  {vname:<26s}  "
            f"{h_c['STRONG']:>6d} {h_c['PARTIAL']:>6d} {h_c['NONE']:>6d}"
            f"  {l_c['STRONG']:>6d} {l_c['PARTIAL']:>6d} {l_c['NONE']:>6d}  "
            f"{100*diff:+7.1f}pp     {modal:<8s}")
    add("")

    # Modal tally SYM
    n_modal_h_sym = sum(1 for _, _, _, _, m in sweep_sym if m == "HATTIC")
    n_modal_l_sym = sum(1 for _, _, _, _, m in sweep_sym if m == "LUWIC")
    n_modal_t_sym = sum(1 for _, _, _, _, m in sweep_sym if m == "tie")
    add(f"  SYM modal tally: HATTIC {n_modal_h_sym}/5   "
        f"LUWIC {n_modal_l_sym}/5   tie {n_modal_t_sym}/5")
    add("")

    # --- SWEEP across V1-V5 under ASYM (reference)
    add("--- R263 matcher sweep V1-V5 under ASYM (reference baseline) ---")
    add(f"  {'variant':<26s}  {'HATT.S':>6s} {'HATT.P':>6s} {'HATT.N':>6s}"
        f"  {'LUWC.S':>6s} {'LUWC.P':>6s} {'LUWC.N':>6s}  {'lenient diff':>13s}"
        f"  {'modal':<8s}")
    add("  " + "-" * 95)
    sweep_asym = []
    for vname, vcfg, vminshared in SYM_MATCHER_VARIANTS:
        h_run = r263_run_one(LIBATION, HATTIC_CULT,
                              skel_kwargs=vcfg, matcher="asym",
                              min_shared=vminshared)
        l_run = r263_run_one(LIBATION, LUWIC_CULT,
                              skel_kwargs=vcfg, matcher="asym",
                              min_shared=vminshared)
        h_c = h_run["counts"]; l_c = l_run["counts"]
        n = sum(h_c.values())
        diff = ((l_c["STRONG"] + l_c["PARTIAL"]) -
                (h_c["STRONG"] + h_c["PARTIAL"])) / n
        if l_c["STRONG"] > h_c["STRONG"]:
            modal = "LUWIC"
        elif h_c["STRONG"] > l_c["STRONG"]:
            modal = "HATTIC"
        else:
            modal = "tie"
        sweep_asym.append((vname, h_run, l_run, diff, modal))
        add(f"  {vname:<26s}  "
            f"{h_c['STRONG']:>6d} {h_c['PARTIAL']:>6d} {h_c['NONE']:>6d}"
            f"  {l_c['STRONG']:>6d} {l_c['PARTIAL']:>6d} {l_c['NONE']:>6d}  "
            f"{100*diff:+7.1f}pp     {modal:<8s}")
    add("")
    n_modal_h_asym = sum(1 for _, _, _, _, m in sweep_asym if m == "HATTIC")
    n_modal_l_asym = sum(1 for _, _, _, _, m in sweep_asym if m == "LUWIC")
    n_modal_t_asym = sum(1 for _, _, _, _, m in sweep_asym if m == "tie")
    add(f"  ASYM modal tally: HATTIC {n_modal_h_asym}/5   "
        f"LUWIC {n_modal_l_asym}/5   tie {n_modal_t_asym}/5")
    add("")

    # --- R263 VERDICT
    add(bar)
    add("R263 SYMMETRIC VERDICT")
    add(bar)
    hattic_still_wins_strong = (h_sym_c["STRONG"] > l_sym_c["STRONG"])
    hattic_modal_preserved = (n_modal_h_sym >= 3)
    toponym_luwic_advantage = \
        (l_sym_run["by_domain"]["TOPONYM"]["STRONG"] >
         h_sym_run["by_domain"]["TOPONYM"]["STRONG"])
    theonym_hattic_advantage = \
        (h_sym_run["by_domain"]["THEONYM"]["STRONG"] >
         l_sym_run["by_domain"]["THEONYM"]["STRONG"])

    if hattic_still_wins_strong and hattic_modal_preserved:
        r263_verdict = "HATTIC-PRESERVED"
        add(">>> R263 HATTIC-MODAL VERDICT PRESERVED under symmetric matcher.")
        add(f"    Hattic STRONG ({h_sym_c['STRONG']}) > Luwic STRONG "
            f"({l_sym_c['STRONG']})")
        add(f"    Modal sweep: Hattic {n_modal_h_sym}/5 vs Luwic "
            f"{n_modal_l_sym}/5.")
    elif hattic_still_wins_strong or hattic_modal_preserved:
        r263_verdict = "HATTIC-WEAKENED"
        add(">>> R263 HATTIC-MODAL VERDICT WEAKENED but partially preserved.")
        add(f"    Hattic STRONG ({h_sym_c['STRONG']}) vs Luwic STRONG "
            f"({l_sym_c['STRONG']})")
        add(f"    Modal sweep: Hattic {n_modal_h_sym}/5 vs Luwic "
            f"{n_modal_l_sym}/5.")
    elif l_sym_c["STRONG"] > h_sym_c["STRONG"]:
        r263_verdict = "FLIPPED-TO-LUWIC"
        add(">>> R263 SIGN FLIPPED: Luwic now beats Hattic STRONG counts.")
    else:
        r263_verdict = "DRAW"
        add(">>> R263 DRAW: Hattic and Luwic STRONG counts now tied.")
    add("")
    add(f"  Composite-L2 reading (Hattic theonym + Luwic toponym):")
    add(f"    Hattic THEONYM STRONG > Luwic THEONYM STRONG? "
        f"{'YES' if theonym_hattic_advantage else 'no'}")
    add(f"    Luwic TOPONYM STRONG  > Hattic TOPONYM STRONG? "
        f"{'YES' if toponym_luwic_advantage else 'no'}")
    add("")

    # =================================================================
    # PART 3: BAYESIAN UPDATE OF H_ANATOLIAN_IE POSTERIOR
    # =================================================================
    add(bar)
    add("PART 3.  Bayesian update of R269 H_ANATOLIAN_IE posterior")
    add(bar)
    add("")
    add("R269 L2 posterior (after R251 + R263 LRs applied):")
    add(f"  p(H_ANATOLIAN_IE)    = {R269_POST_ANAT:.4f}")
    add(f"  p(H_HATTIC)          = {R269_POST_HATTIC:.4f}")
    add(f"  p(H_LUWIC)           = {R269_POST_LUWIC:.4f}")
    add("")
    add("R269 used LRs:")
    add(f"  R251 LR(H_ANATOLIAN_IE) = {R269_R251_LR_ANAT}")
    add(f"  R251 LR(H_LUWIC)        = {R269_R251_LR_LUWIC}")
    add(f"  R251 LR(H_HATTIC)       = {R269_R251_LR_HATTIC}")
    add(f"  R263 LR(H_HATTIC)       = {R269_R263_LR_HATTIC}")
    add(f"  R263 LR(H_ANATOLIAN_IE) = {R269_R263_LR_ANAT}")
    add(f"  R263 LR(H_LUWIC)        = {R269_R263_LR_LUWIC}")
    add("")

    # Compute downweighting factors based on R274 results.
    # If R251 SYM verdict is STRONG -> keep R251 LRs at full strength
    # If PARTIAL -> downweight to half (LR ~ 1.5 instead of 2.0)
    # If WEAK   -> drop to 1.0 (no evidence)
    # Similarly for R263.
    if r251_verdict == "STRONG-PRESERVED":
        r274_r251_factor = 1.0
        r251_status_text = "full-strength (STRONG verdict survives)"
    elif r251_verdict == "PARTIAL-PRESERVED":
        r274_r251_factor = 0.5  # in log-space (sqrt of original LR)
        r251_status_text = "downweighted 50% (PARTIAL only)"
    elif r251_verdict == "PARTIAL-MIXED":
        r274_r251_factor = 0.25
        r251_status_text = "downweighted 75% (mixed)"
    else:
        r274_r251_factor = 0.0
        r251_status_text = "removed (R251 verdict failed)"

    if r263_verdict == "HATTIC-PRESERVED":
        r274_r263_factor = 1.0
        r263_status_text = "full-strength (Hattic modal preserved)"
    elif r263_verdict == "HATTIC-WEAKENED":
        r274_r263_factor = 0.5
        r263_status_text = "downweighted 50% (Hattic modal weakened)"
    elif r263_verdict == "DRAW":
        r274_r263_factor = 0.0
        r263_status_text = "removed (DRAW)"
    else:
        # Flipped to Luwic
        r274_r263_factor = -1.0   # flip the LR direction
        r263_status_text = "FLIPPED to Luwic"

    # Compute R274-revised LRs by transforming R269 LRs
    # in log-space.
    def revise_lr(orig_lr: float, factor: float) -> float:
        # factor=1.0 -> original LR
        # factor=0.5 -> sqrt(LR), midway in log-space
        # factor=0.0 -> 1.0
        # factor=-1.0 -> flip (1/LR)
        if factor == 0.0:
            return 1.0
        if factor < 0:
            return 1.0 / orig_lr
        return orig_lr ** factor

    r251_lr_anat_rev   = revise_lr(R269_R251_LR_ANAT,   r274_r251_factor)
    r251_lr_luwic_rev  = revise_lr(R269_R251_LR_LUWIC,  r274_r251_factor)
    r251_lr_hattic_rev = revise_lr(R269_R251_LR_HATTIC, r274_r251_factor)
    r263_lr_hattic_rev = revise_lr(R269_R263_LR_HATTIC, r274_r263_factor)
    r263_lr_anat_rev   = revise_lr(R269_R263_LR_ANAT,   r274_r263_factor)
    r263_lr_luwic_rev  = revise_lr(R269_R263_LR_LUWIC,  r274_r263_factor)

    add("R274 status assessment:")
    add(f"  R251 status: {r251_status_text}  (factor = {r274_r251_factor:.2f})")
    add(f"  R263 status: {r263_status_text}  (factor = {r274_r263_factor:.2f})")
    add("")
    add("R274-revised LRs:")
    add(f"  R251 LR(H_ANATOLIAN_IE) {R269_R251_LR_ANAT:.2f} -> "
        f"{r251_lr_anat_rev:.3f}")
    add(f"  R251 LR(H_LUWIC)        {R269_R251_LR_LUWIC:.2f} -> "
        f"{r251_lr_luwic_rev:.3f}")
    add(f"  R251 LR(H_HATTIC)       {R269_R251_LR_HATTIC:.2f} -> "
        f"{r251_lr_hattic_rev:.3f}")
    add(f"  R263 LR(H_HATTIC)       {R269_R263_LR_HATTIC:.2f} -> "
        f"{r263_lr_hattic_rev:.3f}")
    add(f"  R263 LR(H_ANATOLIAN_IE) {R269_R263_LR_ANAT:.2f} -> "
        f"{r263_lr_anat_rev:.3f}")
    add(f"  R263 LR(H_LUWIC)        {R269_R263_LR_LUWIC:.2f} -> "
        f"{r263_lr_luwic_rev:.3f}")
    add("")

    # Compute revised posterior by inverting the R269 R251/R263 LRs
    # on the R269 posterior and re-applying the R274-revised LRs.
    # First, divide out the R269 R251/R263 contribution:
    # post_R269 = prior * LR_R251 * LR_R263 * LR_other_norm (one Z)
    # post_pre_R251_R263 = post_R269 / (LR_R251 * LR_R263) (then renormalise)
    # post_R274 = post_pre_R251_R263 * LR_R251_rev * LR_R263_rev
    r269_post = {
        "H_ANATOLIAN_IE":   R269_POST_ANAT,
        "H_HATTIC":         R269_POST_HATTIC,
        "H_LUWIC":          R269_POST_LUWIC,
    }
    r269_r251r263_lrs = {
        "H_ANATOLIAN_IE":   R269_R251_LR_ANAT * R269_R263_LR_ANAT,
        "H_HATTIC":         R269_R251_LR_HATTIC * R269_R263_LR_HATTIC,
        "H_LUWIC":          R269_R251_LR_LUWIC * R269_R263_LR_LUWIC,
    }
    r274_r251r263_lrs = {
        "H_ANATOLIAN_IE":   r251_lr_anat_rev * r263_lr_anat_rev,
        "H_HATTIC":         r251_lr_hattic_rev * r263_lr_hattic_rev,
        "H_LUWIC":          r251_lr_luwic_rev * r263_lr_luwic_rev,
    }
    # Step 1: divide out R269 contribution
    unnorm = {k: r269_post[k] / r269_r251r263_lrs[k]
              for k in r269_post}
    # Renormalise within these three hypotheses only
    z = sum(unnorm.values())
    post_pre = {k: v / z for k, v in unnorm.items()}
    # Step 2: re-apply R274-revised LRs
    unnorm2 = {k: post_pre[k] * r274_r251r263_lrs[k]
               for k in post_pre}
    z2 = sum(unnorm2.values())
    post_r274 = {k: v / z2 for k, v in unnorm2.items()}

    add("Approximate revised posterior  (renormalised within "
        "{H_ANATOLIAN_IE, H_HATTIC, H_LUWIC} only):")
    add(f"  {'hypothesis':<22s} {'R269':>9s} {'R274':>9s} {'delta':>9s}")
    add("  " + "-" * 55)
    # Show alpha-conditional within the three hypotheses
    alpha = R269_POST_ANAT + R269_POST_HATTIC + R269_POST_LUWIC
    for h in ("H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC"):
        # Express post_r274 back on the full L2 scale by multiplying
        # by alpha (this keeps the OTHER hypotheses' mass constant).
        p_r274 = post_r274[h] * alpha
        p_r269 = r269_post[h]
        add(f"  {h:<22s} {p_r269:>9.4f} {p_r274:>9.4f} "
            f"{p_r274 - p_r269:+9.4f}")
    add("")
    add("Interpretation:")
    if r251_verdict == "STRONG-PRESERVED" and r263_verdict in ("HATTIC-PRESERVED",):
        add("  R251 and R263 both survive symmetric matcher.  R269 posterior is")
        add("  unchanged in qualitative terms; H_ANATOLIAN_IE remains the L2")
        add("  modal hypothesis.")
    elif r251_verdict in ("STRONG-PRESERVED", "PARTIAL-PRESERVED"):
        add("  R251 chain validation survives.  H_ANATOLIAN_IE remains a leading")
        add("  L2 candidate, though its margin over H_HATTIC and H_LUWIC may")
        add("  narrow under symmetric matcher.")
    else:
        add("  R251 fails under symmetric matcher.  This UNDERMINES the R251 LR")
        add("  contribution to H_ANATOLIAN_IE, weakening the R269 conclusion.")
    if r263_verdict in ("HATTIC-PRESERVED", "HATTIC-WEAKENED"):
        add("  R263 Hattic-modal verdict (the composite-L2 reading) survives.")
    else:
        add("  R263 Hattic-modal verdict (the composite-L2 reading) DOES NOT")
        add("  survive symmetric matcher.  The composite-L2 reading is artefactual.")
    add("")

    # =================================================================
    # PART 4: VERDICT and CAVEATS
    # =================================================================
    add(bar)
    add("OVERALL R274 VERDICT")
    add(bar)
    add("")
    add(f"  R251 (Hit/Luw -> Greek)    : {r251_verdict}")
    add(f"  R263 (Hattic vs Luwic libation): {r263_verdict}")
    add("")
    if r251_verdict in ("STRONG-PRESERVED", "PARTIAL-PRESERVED") \
       and r263_verdict in ("HATTIC-PRESERVED", "HATTIC-WEAKENED"):
        overall = ("BOTH R251 AND R263 SURVIVE.  The Anatolian-IE -> Greek "
                   "substratum-loss chain validation holds; the Hattic-modal "
                   "reading of LinA libation holds.  The composite-L2 reading "
                   "(Hattic theonym + Luwic toponym) is GENUINE.")
    elif r251_verdict in ("STRONG-PRESERVED", "PARTIAL-PRESERVED"):
        overall = ("R251 SURVIVES but R263 does not.  Anatolian-IE -> Greek "
                   "substratum-loss is robust to matcher noise (gap-based), "
                   "but the Hattic-vs-Luwic head-to-head was a matcher "
                   "artefact and the composite-L2 reading collapses.  L2 "
                   "modal returns to uncertain.")
    elif r263_verdict in ("HATTIC-PRESERVED", "HATTIC-WEAKENED"):
        overall = ("R263 SURVIVES but R251 does not.  The Hattic-modal reading "
                   "of LinA libation holds, but the chain validation of "
                   "Anatolian-IE -> Greek substratum-loss is reduced to noise.")
    else:
        overall = ("NEITHER R251 NOR R263 SURVIVES.  Both major Anatolian-IE "
                   "matcher results were dominated by the asymmetric DIRECT "
                   "loophole.  The chain validation, the composite-L2 reading, "
                   "and the R269 H_ANATOLIAN_IE elevation all need revision.")
    add(f"  VERDICT: {overall}")
    add("")

    add(bar)
    add("CAVEATS  (honestly stated)")
    add(bar)
    add("")
    add(" 1. The symmetric matcher is only ONE methodological correction.")
    add("    R272 estimated chance floors ~30% strict; even at symmetric")
    add("    min_len=3 a substantial fraction of matches may be coincidental.")
    add("")
    add(" 2. Small-N statistical power.  R251 per-domain N is 15-25;")
    add("    chi-square p-values are sensitive to a few cells.  R263 has")
    add("    domain N of 8-14, even smaller.  Differences of a few matches")
    add("    can flip verdicts within the noise floor.")
    add("")
    add(" 3. Hattic and Luwic inventories have different sizes (84 vs 130).")
    add("    R263 normalises by lexicon size in the LR; per-domain raw counts")
    add("    do NOT.  Larger lexicons have proportionally more chance hits.")
    add("    The symmetric matcher partly closes this loophole but does not")
    add("    fully eliminate the size bias.")
    add("")
    add(" 4. The R251 metric most robust to chance-floor inflation is the")
    add("    TOPONYM-vs-ADMIN gap (TOP% - ADM%); both endpoints see similar")
    add("    chance-floor noise, so the gap is largely preserved.  Absolute")
    add("    rates and chi-square p-values are NOT robust in the same way.")
    add("")
    add(" 5. The Bayesian update treats R251 and R263 as INDEPENDENT")
    add("    evidence streams; in reality they share the Anatolian-IE")
    add("    inventory and may have correlated errors.")
    add("")
    add(" 6. Downweighting factors (R251: 1.0/0.5/0.25/0.0; R263: 1.0/0.5/0.0/-1.0)")
    add("    are heuristic.  A formal LR re-estimation under the symmetric")
    add("    matcher would require re-running the full R260/R269 pipeline,")
    add("    which is beyond R274's scope.")
    add("")
    add(" 7. The Hit/Luw -> Greek result uses ESTABLISHED Greek reflexes")
    add("    (Wilusa -> Ilios, Apasa -> Ephesos), most of which retain")
    add("    skeleton-length >= 3 on both sides.  These are minimally")
    add("    affected by the symmetric floor.  Only short-skeleton kinship")
    add("    and body-vocab tokens (atta, anna, ais, anda) lose their")
    add("    DIRECT-equality status, and these were already scored as")
    add("    'lost' in R251 (empty Greek reflex), so the gap is largely")
    add("    insulated.")
    add("")
    add(bar)
    add("END R274")
    add(bar)

    return "\n".join(lines) + "\n"


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # echo headline lines
    for line in report.splitlines():
        if any(kw in line for kw in
               ("VERDICT", "Hit->Gk", "Luw->Gk", "LBA composite",
                "Hattic STRONG", "Luwic STRONG",
                "Differential", "modal tally",
                "delta", "Modal sweep",
                "R251 status", "R263 status",
                "R274-revised", "p(H_ANATOLIAN_IE)",
                "H_ANATOLIAN_IE", "H_HATTIC", "H_LUWIC",
                "Composite-L2",
                "R251 (Hit/Luw", "R263 (Hattic",
                ">>> ")):
            print(line)


if __name__ == "__main__":
    main()
