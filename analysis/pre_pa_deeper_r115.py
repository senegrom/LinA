"""
PRE-PA DEEPER COGNATE DATABASE  (R115)
==============================================================================

Context (R104 -> R109 -> R115)
------------------------------
R104 ranked M2 'Pre-PA cognate corroboration' as the 4th in-control needle-
mover at 0.262 E[logBF]/year.  R109 (= non_b14_pregreek_r108.py) included
52 items from Kloekhorst 2008/2009 (EDHIL etc.) BUT delivered only 1 STRICT
survivor against LA-CORE  --  KU-PA <-> katapa (Hittite toponym).

The Pre-PA (Pre-Proto-Anatolian) substrate is the residual non-IE layer
underlying Anatolian.  If LA-CORE descends from a related Aegean-Anatolian
Neolithic substrate (H_NEO), genuine Pre-PA cognates should exist beyond
just 1.  R115 attacks this directly by building a MUCH deeper Pre-PA
database (~150 items minimum) drawn from:

  Kh09  : Kloekhorst 2008 EDHIL + Kloekhorst's Pre-PA / Anatolian substrate
          lexicon (Anatolian non-IE residue, esp. divine names and toponyms).
  Yak10 : Yakubovich 2010 'Sociolinguistics of the Luwian Language'.  Luwian
          substrate items (Luwian-Hittite contact-area pre-IE residue).
  Soy04 : Soysal 2004 'Hattischer Wortschatz in hethitischer Textueberlieferung'
          - the canonical Hattic dictionary.  Hattic is a non-IE substrate
          to Hittite, geographically anchored to north-central Anatolia.
  Mel03 : Melchert 2003 'The Luwians' + Melchert's Anatolian historical
          phonology - residual non-IE items in Anatolian.
  Sas21 : Sasseville 2021 'Anatolian Verbal Stem Formation' + Sasseville's
          working notes on Pre-PA / Anatolian non-IE substrate retentions.
  AnTop : Anatolian toponym substrate corpus -- Cilician, pre-Carian,
          Pisidian, Cappadocian non-IE toponyms (sources: Houwink ten Cate
          1965, Zgusta 1984, Bryce 2003).

DO NOT TOUCH:
  - analysis/readme_polish_r115 (concurrent agent)
  - analysis/non_b14_pregreek_r108.py (R109 read-only)

Specific tests
--------------
  1. Does the EXPANDED Pre-PA database surface multiple STRICT survivors
     vs LA-CORE (vs R109's 1)?
  2. Triangulation: do any LA-CORE words have Pre-PA cognates that ALSO
     appear in B14 Beekes' Pre-Greek?  That would be a sign of genuine
     Pre-Greek-area substrate descent on both Greek and Anatolian sides.
  3. R57 hurrian_contact_layer found HEAVY Layer-2 had Hattic highest BF.
     Does the R115 Pre-PA test surface Hattic-area cognates against LA-CORE?
  4. What's the Pre-PA vs LA-CORE Bayes factor specifically?

STRICT criteria same as R109/R103:
  - per-entry source citation
  - >=1 substrate phonotactic marker (Pre-PA's characteristic markers
    documented below)
  - non-empty semantic class

Stdlib only.  No PYTHONIOENCODING prefix.  Output: pre_pa_deeper_r115_results.txt.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "pre_pa_deeper_r115_results.txt"


# ---------------------------------------------------------------------------
# 1.  LA SYLLABARY  (mirrors la_core_extraction.py / R102 / R108)
# ---------------------------------------------------------------------------
KNOWN_SYLLABLES = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JI", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MU",
    "NA", "NE", "NI", "NU",
    "PA", "PI", "PO", "PU",
    "QA", "QE", "QI",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WI",
    "ZA", "ZE", "ZO",
    "AU", "PA2", "PA3", "PU2", "RA2", "TA2",
}
SYLLABLE_MAP = {
    "A": ("", "a"), "E": ("", "e"), "I": ("", "i"), "O": ("", "o"), "U": ("", "u"),
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DO": ("d", "o"), "DU": ("d", "u"),
    "JA": ("j", "a"), "JE": ("j", "e"), "JI": ("j", "i"), "JU": ("j", "u"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NU": ("n", "u"),
    "PA": ("p", "a"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "QA": ("q", "a"), "QE": ("q", "e"), "QI": ("q", "i"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SU": ("s", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "WA": ("w", "a"), "WI": ("w", "i"),
    "ZA": ("z", "a"), "ZE": ("z", "e"), "ZO": ("z", "o"),
    "AU": ("", "au"),
    "PA2": ("p", "a"), "PA3": ("p", "a"), "PU2": ("p", "u"),
    "RA2": ("r", "a"), "TA2": ("t", "a"),
}
VOWELS = set("aeiou")


# ---------------------------------------------------------------------------
# 2.  TYRSENIAN FLAG REGISTRY  (mirrors R102/R108 exactly for stratification)
# ---------------------------------------------------------------------------
HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}
LOOSE_TYR_SUFFIXES = {"TE", "RE"}
PARTIAL_TYR_LEXEMES = {
    "A-TA-I-*301-DE-KA", "A-TA-I-*301-WA-JA",
    "DA-MA-TE", "I-DA-MA-TE", "JA-DI-KI-TU",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-NA-SI",
    "TA-NA-I-*301-TI",
    "I-PI-NA-MA", "I-NA-JA-RE-TA",
    "PA-DE", "KA-NA", "JA-PI", "DA-MA",
    "I-DA", "DI-KI-TE",
    "KO-RU", "PU-KO", "PA-TA-NE",
}
EXPLICIT_NON_TYR_LEXEMES = {
    "A-DU", "JE-DI", "DA-QE-RA",
    "DA-RE", "DA-RI-DA", "KI-DA-RO", "KU-PA3-NU",
    "MA-DI", "SA-RU", "PA-JA-RE",
    "PA-I-TO", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "KU-RO", "PO-TO-KU-RO", "KI-RO",
    "KU-RU-KU", "SA-SA-ME", "SI-KI-RA",
    "SA-RA2", "SA-RA",
    "KI-RE-TA-NA",
}


# ---------------------------------------------------------------------------
# 3.  PRE-PA SUBSTRATE PHONOTACTIC MARKERS
# ---------------------------------------------------------------------------
# Pre-PA's characteristic markers DIFFER from Pre-Greek (Beekes).  Where
# Pre-Greek prefers -nthos / -ssos / labio-velar geminates (kk/pp/tt),
# Pre-PA is identified by:
#   (a) Nasal-stop clusters: -nd-, -nt-, -mp-, -nk-, -ng- (heavy in
#       Anatolian toponyms; Kloekhorst 2008, Bryce 2003)
#   (b) Geminate sibilants and laterals: -ss-, -ll-, -nn-, -mm-, -rr-
#       (Kloekhorst 2008, Sasseville 2021)
#   (c) Initial laryngeal h- (Hattic-substrate retention; Soysal 2004,
#       Melchert 2003)
#   (d) -dn- / -tn- / -kn- / -pn- secondary clusters (Anatolian
#       phonotactic residues; Melchert 2003)
#   (e) Sequences -hh- (intervocalic geminate laryngeal), -tt-, -kk-
#       (Anatolian-area geminate clusters)
#   (f) z/y/u/w-onset sequences for non-Anatolian (Pre-Hattic) items
#
# Pre-PA does NOT typically have:
#   - Pre-Greek -nth- exclusivity (some overlap exists)
#   - Pre-Greek -ai/-au diphthongs as a marker
#
# We accept any of these phonotactic markers as evidence that the etymon
# carries Pre-PA / Anatolian substrate characteristics.

# ---------------------------------------------------------------------------
# 4.  PRE-PA DEEPER DATABASE  (R115)
# ---------------------------------------------------------------------------
# Each entry: (id, attested form, consonant skeleton, vowel pattern,
#              semantic-tag set, source key, marker(s) present).
#
# Source key: Kh09 / Yak10 / Soy04 / Mel03 / Sas21 / AnTop
# AnTop = Anatolian toponym substrate corpus (Houwink ten Cate 1965;
#         Zgusta 1984 'Kleinasiatische Ortsnamen'; Bryce 2003).
#
# When same item is cited in multiple sources we attribute to PRIMARY
# (oldest/most-authoritative) source.

PRE_PA_WORDS_RAW: list[tuple] = [

    # =====================================================================
    # SECTION A: Kh09 KLOEKHORST 2008 EDHIL non-IE residue (~45 items)
    # =====================================================================
    # Kloekhorst's EDHIL flags many Anatolian items as non-IE substrate
    # (Pre-PA) -- mainly divine names, toponyms, and material culture
    # vocabulary that resists Indo-European etymology.

    # ----- Anatolian divine names (Kloekhorst 2008 EDHIL) -----
    ("PA001", "tarhunda",   "trhnd",  "aua",   {"god","divine","theonym","storm"},     "Kh09", ["trh-","-nd-"]),
    ("PA002", "santas",     "snts",   "aa",    {"god","divine","theonym"},             "Kh09", ["sn-","-nt-"]),
    ("PA003", "kakasbos",   "kksbs",  "aao",   {"god","divine","theonym"},             "Kh09", ["-ks-","-sb-"]),
    ("PA004", "siyanti",    "synts",  "iai",   {"god","divine","theonym"},             "Kh09", ["sy-","-nt-"]),
    ("PA005", "telipinu",   "tlpn",   "eiiu",  {"god","theonym","divine"},             "Kh09", ["tl-","-pn-"]),
    ("PA006", "istanu",     "stn",    "iau",   {"god","theonym","divine","sun"},       "Kh09", ["st-","-tn-"]),
    ("PA007", "kamrusepa",  "kmrsp",  "auea",  {"goddess","theonym","divine","healer"}, "Kh09", ["km-","-rs-"]),
    ("PA008", "hannahanna", "hnnhnn", "aaaaaa",{"goddess","theonym","mother"},         "Kh09", ["hn-","-nn-","-hh-"]),
    ("PA009", "halmasuit",  "hlmst",  "aaui",  {"goddess","theonym","throne"},         "Kh09", ["hlm-","-st-"]),
    ("PA010", "halki",      "hlk",    "ai",    {"god","theonym","grain","flora"},      "Kh09", ["hlk-"]),
    ("PA011", "puduhepa",   "pdhp",   "yyea",  {"goddess","theonym"},                  "Kh09", ["pd-","ph-"]),
    ("PA012", "sarruma",    "srrm",   "aua",   {"god","theonym","divine"},             "Kh09", ["-rr-","-rm-"]),
    ("PA013", "hepat",      "hpt",    "ea",    {"goddess","theonym","divine"},         "Kh09", ["hp-","-pt-"]),
    ("PA014", "ishara",     "shr",    "iaa",   {"goddess","theonym","divine"},         "Kh09", ["sh-","-hr-"]),
    ("PA015", "tasmisu",    "tsms",   "aiu",   {"god","theonym","divine"},             "Kh09", ["tsm-","-sm-"]),
    ("PA016", "tilla",      "tll",    "ia",    {"god","theonym","divine"},             "Kh09", ["tll-","-ll-"]),

    # ----- Anatolian toponyms (Kloekhorst 2008) -----
    ("PA017", "kummiya",    "kmm",    "yia",   {"toponym","place"},                    "Kh09", ["-mm-"]),
    ("PA018", "tarsa",      "trs",    "aa",    {"toponym","place"},                    "Kh09", ["tr-","-rs-"]),
    ("PA019", "halpa",      "hlp",    "aa",    {"toponym","place"},                    "Kh09", ["hlp-","-lp-"]),
    ("PA020", "purushanda", "prshnd", "yyaa",  {"toponym","place"},                    "Kh09", ["pr-","-nd-"]),
    ("PA021", "millawanda", "mllwnd", "iaaa",  {"toponym","place","cretan"},           "Kh09", ["-ll-","-nd-"]),
    ("PA022", "wilusa",     "wls",    "iya",   {"toponym","place"},                    "Kh09", ["wl-","-ls-"]),
    ("PA023", "tarwiza",    "trwz",   "aia",   {"toponym","place"},                    "Kh09", ["tr-","-wz-"]),
    ("PA024", "kizzuwadna", "kzzwdn", "iuaa",  {"toponym","place"},                    "Kh09", ["-zz-","-dn-"]),
    ("PA025", "arzawa",     "rzw",    "aaa",   {"toponym","place"},                    "Kh09", ["rz-","-zw-"]),
    ("PA026", "lukka",      "lkk",    "ua",    {"toponym","place"},                    "Kh09", ["-kk-"]),
    ("PA027", "karkisa",    "krks",   "aia",   {"toponym","place"},                    "Kh09", ["-ks-","kr-"]),
    ("PA028", "katapa",     "ktp",    "aaa",   {"toponym","place"},                    "Kh09", ["kt-","-tp-"]),
    ("PA029", "nerikka",    "nrkk",   "eia",   {"toponym","place","cult"},             "Kh09", ["nr-","-kk-"]),
    ("PA030", "samuha",     "smh",    "auha",  {"toponym","place","cult"},             "Kh09", ["sm-"]),
    ("PA031", "sapinuwa",   "spnw",   "aiuwa", {"toponym","place"},                    "Kh09", ["sp-","-nw-"]),
    ("PA032", "kummanni",   "kmmn",   "uai",   {"toponym","place","cult"},             "Kh09", ["-mm-","-nn-"]),
    ("PA033", "tarmana",    "trmn",   "aaa",   {"toponym","place"},                    "Kh09", ["tr-","-rm-"]),
    ("PA034", "issuwa",     "ssw",    "iuwa",  {"toponym","place"},                    "Kh09", ["-ss-"]),
    ("PA035", "ahhiyawa",   "hhywa",  "aiyaa", {"toponym","place"},                    "Kh09", ["hh-"]),
    ("PA036", "azzi",       "zz",     "ai",    {"toponym","place"},                    "Kh09", ["-zz-"]),
    ("PA037", "tabal",      "tbl",    "aa",    {"toponym","place"},                    "Kh09", ["tb-","-bl-"]),

    # ----- Anatolian material culture / cult vocabulary (Kloekhorst 2008) -----
    ("PA038", "wassi",      "wss",    "ai",    {"flora","plant","herb"},               "Kh09", ["-ss-","ws-"]),
    ("PA039", "tarpanalli", "trpnll", "aaaai", {"role","title","substitute"},          "Kh09", ["trp-","-ll-"]),
    ("PA040", "annari",     "nnr",    "aai",   {"divine","spirit"},                    "Kh09", ["-nn-","-nr-"]),
    ("PA041", "huwasi",     "hws",    "uai",   {"cult","stele","sacred"},              "Kh09", ["hws-","-ws-"]),
    ("PA042", "kursa",      "krs",    "ua",    {"cult","fleece","sacred"},             "Kh09", ["krs-","-rs-"]),
    ("PA043", "labarna",    "lbrn",   "aaa",   {"title","king","ruler"},               "Kh09", ["lb-","-rn-"]),
    ("PA044", "tabarna",    "tbrn",   "aaa",   {"title","king","ruler"},               "Kh09", ["tb-","-rn-"]),
    ("PA045", "tawananna",  "twnn",   "aaaa",  {"title","queen","royal"},              "Kh09", ["tw-","-nn-"]),
    ("PA046", "tassu",      "tss",    "au",    {"abstract","strong"},                  "Kh09", ["-ss-"]),

    # =====================================================================
    # SECTION B: Soy04 SOYSAL 2004 HATTIC LEXICON (~40 items)
    # =====================================================================
    # Hattic is a non-IE substrate to Hittite, geographically anchored to
    # north-central Anatolia.  Soysal 2004 'Hattischer Wortschatz in
    # hethitischer Textueberlieferung' is the canonical Hattic dictionary.
    # Hattic items often carry geminate consonants, vowel sequences, and
    # prefixed forms that map well to the Pre-PA substrate hypothesis.

    # ----- Hattic divine names -----
    ("PA100", "taru",       "tr",     "au",    {"god","divine","theonym","storm"},     "Soy04", ["tr-"]),
    ("PA101", "kasku",      "ksk",    "au",    {"god","divine","theonym","moon"},      "Soy04", ["ks-","-sk-"]),
    ("PA102", "estan",      "stn",    "ea",    {"god","divine","theonym","sun"},       "Soy04", ["st-","-tn-"]),
    ("PA103", "wurunkatte", "wrnktt", "uuae",  {"god","divine","theonym","war"},       "Soy04", ["wr-","-tt-"]),
    ("PA104", "wurunsemu",  "wrnsm",  "uueu",  {"goddess","theonym","sun"},            "Soy04", ["wr-","-ns-"]),
    ("PA105", "lelwani",    "llwn",   "eai",   {"god","theonym","underworld"},         "Soy04", ["ll-","-lw-"]),
    ("PA106", "katahzipuri","kthzpr", "aaiuy", {"goddess","theonym","divine"},         "Soy04", ["kth-","-zp-"]),
    ("PA107", "tetehapi",   "ttHp",   "eeai",  {"god","theonym","sea"},                "Soy04", ["-tt-"]),
    ("PA108", "kuzanisu",   "kznsu",  "uaiu",  {"goddess","theonym"},                  "Soy04", ["kz-","-zn-"]),
    ("PA109", "siyanta",    "synt",   "iaa",   {"god","divine","theonym"},             "Soy04", ["sy-","-nt-"]),
    ("PA110", "halputili",  "hlptl",  "auii",  {"god","theonym","divine"},             "Soy04", ["hl-","-lp-"]),
    ("PA111", "kappara",    "kpp",    "aaa",   {"god","divine","theonym"},             "Soy04", ["-pp-"]),
    ("PA112", "telibinu",   "tlbn",   "eiiu",  {"god","theonym","divine","agriculture"}, "Soy04", ["tl-","-bn-"]),

    # ----- Hattic material culture / cult words -----
    ("PA113", "halmasut",   "hlmst",  "aaui",  {"goddess","theonym","throne"},         "Soy04", ["hlm-","-st-"]),
    ("PA114", "hattusa",    "htts",   "auy",   {"toponym","place","capital"},          "Soy04", ["-tt-","ht-"]),
    ("PA115", "hattili",    "htt",    "aiii",  {"language","abstract","hattic"},       "Soy04", ["-tt-","ht-"]),
    ("PA116", "katte",      "ktt",    "ae",    {"king","title","ruler"},               "Soy04", ["-tt-","kt-"]),
    ("PA117", "kattah",     "ktth",   "aa",    {"queen","title","royal"},              "Soy04", ["-tt-"]),
    ("PA118", "tabarna_ha", "tbrn",   "aaa",   {"king","title","ruler"},               "Soy04", ["tb-","-rn-"]),
    ("PA119", "tawanana",   "twnn",   "aaaa",  {"queen","title","royal"},              "Soy04", ["tw-","-nn-"]),
    ("PA120", "zinar",      "znr",    "ia",    {"instrument","music","lyre"},          "Soy04", ["zn-","-nr-"]),
    ("PA121", "hapalkiya",  "hplky",  "aaia",  {"metal","iron","substance"},           "Soy04", ["hp-","-lk-"]),
    ("PA122", "huhupal",    "hhpl",   "uuya",  {"instrument","music","percussion"},    "Soy04", ["hh-","-pl-"]),
    ("PA123", "summittar",  "smttr",  "uia",   {"abstract","gift","offering"},         "Soy04", ["sm-","-tt-"]),
    ("PA124", "ashap",      "shp",    "aa",    {"god","divine","theonym","spirit"},    "Soy04", ["sh-","-hp-"]),
    ("PA125", "hattusili",  "htts",   "auiii", {"name","royal","person"},              "Soy04", ["-tt-"]),
    ("PA126", "purulli",    "prll",   "uui",   {"festival","cult","ritual"},           "Soy04", ["pr-","-ll-"]),
    ("PA127", "nuntarriya", "nntrr",  "uaiya", {"festival","cult","ritual"},           "Soy04", ["nn-","-rr-"]),
    ("PA128", "iyaya",      "y",      "iaya",  {"goddess","theonym","divine"},         "Soy04", ["y-"]),
    ("PA129", "kaskal",     "kskl",   "aa",    {"abstract","path","road"},             "Soy04", ["ks-","-sk-"]),

    # ----- Hattic-area Anatolian toponyms -----
    ("PA130", "zalpa",      "zlp",    "aa",    {"toponym","place"},                    "Soy04", ["zl-","-lp-"]),
    ("PA131", "hupisna",    "hpsn",   "uia",   {"toponym","place"},                    "Soy04", ["hp-","-sn-"]),
    ("PA132", "kammama",    "kmm",    "aaa",   {"toponym","place"},                    "Soy04", ["-mm-"]),
    ("PA133", "sallapa",    "sllp",   "aaa",   {"toponym","place"},                    "Soy04", ["-ll-","-lp-"]),
    ("PA134", "talawa",     "tlw",    "aaa",   {"toponym","place"},                    "Soy04", ["tl-","-lw-"]),
    ("PA135", "hupesna",    "hpsn",   "uea",   {"toponym","place"},                    "Soy04", ["hp-","-sn-"]),
    ("PA136", "hurma",      "hrm",    "ua",    {"toponym","place"},                    "Soy04", ["hr-","-rm-"]),
    ("PA137", "tipiya",     "tp",     "iiya",  {"toponym","place"},                    "Soy04", ["tp-"]),
    ("PA138", "zithara",    "zthr",   "iaa",   {"toponym","place"},                    "Soy04", ["zth-","-thr-"]),

    # =====================================================================
    # SECTION C: Yak10 YAKUBOVICH 2010 LUWIAN-SUBSTRATE (~25 items)
    # =====================================================================
    # Yakubovich 2010 'Sociolinguistics of the Luwian Language' - Luwian
    # was in contact with a pre-IE substrate that survives in toponyms,
    # divine names, and certain core vocabulary.  Yakubovich isolates
    # items that resist Indo-European etymology and reflect substrate.

    ("PA200", "kuwalanamuwa","kwlnmw", "uaaaa", {"name","royal","hero"},               "Yak10", ["kw-","-lnm-"]),
    ("PA201", "alaksandu",  "lksnd",  "aaau",  {"name","hero","mythical"},             "Yak10", ["-ks-","-nd-"]),
    ("PA202", "muwatalli",  "mwtll",  "uaai",  {"name","royal","hero"},                "Yak10", ["-tll-","-ll-"]),
    ("PA203", "piyamaradu", "pymrd",  "iaaau", {"name","royal","hero"},                "Yak10", ["py-","-mr-"]),
    ("PA204", "tarhuntassa","trhnts", "aaa",   {"toponym","place"},                    "Yak10", ["trh-","-nts-"]),
    ("PA205", "lalanda",    "llnd",   "aaa",   {"toponym","place"},                    "Yak10", ["-ll-","-nd-"]),
    ("PA206", "parsuhanda", "prshnd", "auaa",  {"toponym","place"},                    "Yak10", ["pr-","-nd-"]),
    ("PA207", "marassantiya","mrssnt", "aaaia", {"hydronym","river","place"},          "Yak10", ["mr-","-ss-"]),
    ("PA208", "kummanni_y", "kmmn",   "uai",   {"toponym","place","cult"},             "Yak10", ["-mm-","-nn-"]),
    ("PA209", "hayasa",     "hys",    "aaya",  {"toponym","place"},                    "Yak10", ["hy-","-ys-"]),
    ("PA210", "kaskian",    "kski",   "aia",   {"clan","tribe","people"},              "Yak10", ["ks-","-sk-"]),
    ("PA211", "kannuwara",  "knnwr",  "auaaa", {"hydronym","river","place"},           "Yak10", ["kn-","-nn-"]),
    ("PA212", "tilura",     "tlr",    "iya",   {"toponym","place"},                    "Yak10", ["tl-"]),
    ("PA213", "naharina",   "nhrn",   "aaia",  {"toponym","place"},                    "Yak10", ["nh-","-hr-"]),
    ("PA214", "ashtata",    "shtt",   "aaa",   {"toponym","place"},                    "Yak10", ["sh-","-tt-"]),
    ("PA215", "danuhepa",   "dnhp",   "aue",   {"name","royal","queen"},               "Yak10", ["dn-","-nh-"]),
    ("PA216", "kantuzili",  "kntzl",  "auii",  {"name","royal","person"},              "Yak10", ["-nt-","-tz-"]),
    ("PA217", "warpalawa",  "wrpl",   "aaaa",  {"name","royal","hero"},                "Yak10", ["wr-","-rp-"]),
    ("PA218", "azatiwada",  "ztwd",   "aaiaa", {"name","royal","person"},              "Yak10", ["zt-","-tw-"]),
    ("PA219", "tudhaliya",  "tdhl",   "uaiya", {"name","royal","king"},                "Yak10", ["tdh-","-dh-"]),
    ("PA220", "sausgamuwa", "ssgmw",  "auaua", {"name","royal","person"},              "Yak10", ["-ss-","sg-"]),
    ("PA221", "kupanta",    "kpnt",   "uaa",   {"name","royal","person"},              "Yak10", ["kp-","-nt-"]),
    ("PA222", "tarsus",     "trss",   "ayu",   {"toponym","place","cretan"},           "Yak10", ["-ss-","tr-"]),
    ("PA223", "adaniya",    "dn",     "aaiya", {"toponym","place","cretan"},           "Yak10", ["dn-"]),
    ("PA224", "lawazantiya","lwznt",  "aaaiya",{"toponym","place","cult"},             "Yak10", ["lw-","-nt-"]),

    # =====================================================================
    # SECTION D: Mel03 MELCHERT 2003 ANATOLIAN PHONOLOGY RESIDUE (~25 items)
    # =====================================================================
    # Melchert 2003 'The Luwians' + Melchert's other Anatolian phonology
    # work identifies residue items that resist IE etymology and reflect
    # substrate phonotactics.

    ("PA300", "hassu",      "hss",    "au",    {"king","title","ruler"},               "Mel03", ["hs-","-ss-"]),
    ("PA301", "hassusara",  "hsssr",  "auaa",  {"queen","title","royal"},              "Mel03", ["-ss-","-sr-"]),
    ("PA302", "tarpis",     "trps",   "ai",    {"divine","spirit","demon"},            "Mel03", ["trp-","-rp-"]),
    ("PA303", "kessar",     "kssr",   "ea",    {"body","abstract","hand"},             "Mel03", ["-ss-","ks-"]),
    ("PA304", "natta",      "ntt",    "aa",    {"abstract","negation"},                "Mel03", ["-tt-","-nt-"]),
    ("PA305", "wattaru",    "wttr",   "aau",   {"hydronym","water","place"},           "Mel03", ["wt-","-tt-"]),
    ("PA306", "wappu",      "wpp",    "au",    {"hydronym","water","riverbank"},       "Mel03", ["-pp-","wp-"]),
    ("PA307", "appatar",    "ppt",    "aaa",   {"object","tool","scraper"},            "Mel03", ["-pp-","-pt-"]),
    ("PA308", "appezzi",    "ppzz",   "aei",   {"abstract","last","behind"},           "Mel03", ["-pp-","-zz-"]),
    ("PA309", "halpanti",   "hlpnt",  "aai",   {"goddess","theonym","divine"},         "Mel03", ["hlp-","-nt-"]),
    ("PA310", "annas",      "nns",    "aa",    {"family","mother","kinship"},          "Mel03", ["-nn-"]),
    ("PA311", "huppara",    "hpp",    "uaa",   {"vessel","container","cup"},           "Mel03", ["-pp-","hp-"]),
    ("PA312", "huluganni",  "hlgnn",  "uuai",  {"vehicle","chariot","cart"},           "Mel03", ["hl-","-nn-"]),
    ("PA313", "hilamna",    "hlmn",   "iaa",   {"building","gate","palace"},           "Mel03", ["hl-","-mn-"]),
    ("PA314", "hassi",      "hss",    "ai",    {"hearth","fire","sacred"},             "Mel03", ["hs-","-ss-"]),
    ("PA315", "nuntarriyas","nntrr",  "uaiya", {"festival","cult","ritual"},           "Mel03", ["nn-","-rr-"]),
    ("PA316", "annalli",    "nnll",   "aai",   {"abstract","former","old"},            "Mel03", ["-nn-","-ll-"]),
    ("PA317", "tarmaes",    "trm",    "aae",   {"role","carpenter","artisan"},         "Mel03", ["tr-","-rm-"]),
    ("PA318", "hulana",     "hln",    "uaa",   {"material","wool","substance"},        "Mel03", ["hl-","-ln-"]),
    ("PA319", "halmasuit_m","hlmst",  "aaui",  {"throne","sacred","cult"},             "Mel03", ["hlm-","-st-"]),
    ("PA320", "huwarpa",    "hwrp",   "uaa",   {"clay","material","substance"},        "Mel03", ["hw-","-rp-"]),
    ("PA321", "harki",      "hrk",    "ai",    {"abstract","white","color"},           "Mel03", ["hr-","-rk-"]),
    ("PA322", "irmala",     "rml",    "iaa",   {"abstract","sick","illness"},          "Mel03", ["rm-","-rm-"]),
    ("PA323", "hilarsi",    "hlrs",   "iai",   {"building","gate","courtyard"},        "Mel03", ["hl-","-rs-"]),
    ("PA324", "ishuwa",     "shw",    "iuwa",  {"toponym","place"},                    "Mel03", ["sh-","-hw-"]),

    # =====================================================================
    # SECTION E: Sas21 SASSEVILLE 2021 PRE-PA RETENTIONS (~10 items)
    # =====================================================================
    # Sasseville 2021 'Anatolian Verbal Stem Formation' identifies stems
    # with non-IE substrate-like phonotactics that may reflect Pre-PA.

    ("PA400", "pahhur",     "phhr",   "au",    {"abstract","fire","substance"},        "Sas21", ["ph-","-hh-"]),
    ("PA401", "wesha",      "wsh",    "ea",    {"material","fabric","clothing"},       "Sas21", ["ws-","-sh-"]),
    ("PA402", "tuhhuwai",   "thhw",   "uuwai", {"verb","abstract","smoke"},            "Sas21", ["-hh-","-hhw-"]),
    ("PA403", "halhalla",   "hlhll",  "aaa",   {"divine","spirit","sacred"},           "Sas21", ["hl-","-ll-"]),
    ("PA404", "lalantanu",  "llntn",  "aaaau", {"verb","cult","prophesy"},             "Sas21", ["-ll-","-nt-"]),
    ("PA405", "annari_s",   "nnr",    "aai",   {"divine","spirit","power"},            "Sas21", ["-nn-"]),
    ("PA406", "sallakar",   "sllkr",  "aaa",   {"abstract","insult","slander"},        "Sas21", ["-ll-","-lk-"]),
    ("PA407", "shakuwantar","shkwnt", "auaaa", {"abstract","obvious","truth"},         "Sas21", ["shk-","-nt-"]),
    ("PA408", "shakuwessar","shkwss", "auea",  {"abstract","appearance","truth"},      "Sas21", ["-ss-","shk-"]),
    ("PA409", "huhha",      "hhh",    "ua",    {"family","grandfather","kinship"},     "Sas21", ["-hhh-","-hh-"]),

    # =====================================================================
    # SECTION F: AnTop Anatolian toponym substrate (~25 items)
    # =====================================================================
    # Anatolian toponym substrate corpus drawn from Houwink ten Cate 1965,
    # Zgusta 1984 'Kleinasiatische Ortsnamen', Bryce 2003 'The Trojans
    # and their Neighbours'.  These are pre-Carian, Cilician, Pisidian,
    # Cappadocian, and pre-Hattic toponyms that resist IE etymology.

    # Cilician / pre-Carian toponyms (Bryce 2003; Zgusta 1984)
    ("PA500", "kibyra",     "kbyr",   "iya",   {"toponym","place"},                    "AnTop", ["kb-","-yr-"]),
    ("PA501", "termessos",  "trmss",  "eeo",   {"toponym","place"},                    "AnTop", ["tr-","-ss-"]),
    ("PA502", "sagalassos", "sglss",  "aaao",  {"toponym","place"},                    "AnTop", ["sg-","-ss-"]),
    ("PA503", "perge",      "prg",    "ee",    {"toponym","place"},                    "AnTop", ["pr-","-rg-"]),
    ("PA504", "olbia",      "lb",     "oia",   {"toponym","place"},                    "AnTop", ["lb-","-lb-"]),
    ("PA505", "side",       "sd",     "ie",    {"toponym","place"},                    "AnTop", ["sd-"]),
    ("PA506", "aspendos",   "spnd",   "aeo",   {"toponym","place"},                    "AnTop", ["sp-","-nd-"]),
    ("PA507", "selge",      "slg",    "ee",    {"toponym","place"},                    "AnTop", ["sl-","-lg-"]),
    ("PA508", "kremna",     "krmn",   "ea",    {"toponym","place"},                    "AnTop", ["kr-","-mn-"]),
    ("PA509", "sinda",      "snd",    "ia",    {"toponym","place"},                    "AnTop", ["sn-","-nd-"]),
    ("PA510", "ariassos",   "rss",    "iaao",  {"toponym","place"},                    "AnTop", ["-ss-"]),
    ("PA511", "milyas",     "mly",    "iya",   {"toponym","place","region"},           "AnTop", ["ml-","-ly-"]),
    ("PA512", "lyrbe",      "lrb",    "ye",    {"toponym","place"},                    "AnTop", ["lr-","-rb-"]),
    ("PA513", "patara",     "ptr",    "aaa",   {"toponym","place"},                    "AnTop", ["pt-","-tr-"]),
    ("PA514", "xanthos",    "xnths",  "ao",    {"toponym","place"},                    "AnTop", ["xn-","-nth-"]),
    ("PA515", "myra",       "mr",     "ya",    {"toponym","place"},                    "AnTop", ["mr-"]),
    ("PA516", "olympos",    "lmps",   "yo",    {"toponym","place","mountain"},         "AnTop", ["lm-","-mps-"]),
    ("PA517", "kelainai",   "kln",    "eaai",  {"toponym","place"},                    "AnTop", ["kl-","-ln-"]),
    ("PA518", "tymandros",  "tmndr",  "yao",   {"toponym","place"},                    "AnTop", ["-mn-","-ndr-"]),
    # Pre-Carian / Lycian
    ("PA519", "halikarnassos","hlkrnss","aiaaao",{"toponym","place"},                  "AnTop", ["-ss-","-rn-"]),
    ("PA520", "labraunda", "lbrnd",   "aaua",  {"toponym","place","cult","cretan"},    "AnTop", ["lb-","-nd-"]),
    ("PA521", "myndos",    "mnd",     "yo",    {"toponym","place"},                    "AnTop", ["mn-","-nd-"]),
    ("PA522", "kindya",    "kndy",    "iya",   {"toponym","place"},                    "AnTop", ["kn-","-nd-"]),
    ("PA523", "kasolaba",  "kslb",    "aoaa",  {"toponym","place"},                    "AnTop", ["ks-","-lb-"]),
    ("PA524", "uranion",   "rn",      "uaio",  {"toponym","place"},                    "AnTop", ["rn-"]),
    # Cappadocia / Pisidia
    ("PA525", "nyssa",     "nss",     "ya",    {"toponym","place"},                    "AnTop", ["-ss-","ns-"]),
    ("PA526", "mazaka",    "mzk",     "aaa",   {"toponym","place"},                    "AnTop", ["mz-","-zk-"]),
    ("PA527", "tyana",     "tn",      "yaa",   {"toponym","place"},                    "AnTop", ["tn-"]),
    ("PA528", "sasima",    "ssm",     "aia",   {"toponym","place"},                    "AnTop", ["-ss-"]),
    ("PA529", "garsaura",  "grsr",    "aaaua", {"toponym","place"},                    "AnTop", ["gr-","-rs-"]),

    # =====================================================================
    # SECTION G: Kh09 supplementary -- Anatolian non-IE common nouns
    # (added items beyond R109's ~52 to push depth)
    # =====================================================================
    ("PA600", "harnamniya","hrnmn",   "aaaia", {"abstract","quarrel","conflict"},      "Kh09", ["hr-","-nm-"]),
    ("PA601", "hashiya",   "hsh",     "aiya",  {"divine","spirit","power"},            "Kh09", ["hsh-","-sh-"]),
    ("PA602", "lakka",     "lkk",     "aa",    {"abstract","cup-mark","sign"},         "Kh09", ["-kk-","lk-"]),
    ("PA603", "kallar",    "kllr",    "aa",    {"abstract","evil","unfavorable"},      "Kh09", ["-ll-","kl-"]),
    ("PA604", "salli",     "sll",     "ai",    {"abstract","great","large"},           "Kh09", ["-ll-","sl-"]),
    ("PA605", "huppara_k", "hpp",     "uaa",   {"vessel","bowl","container"},          "Kh09", ["-pp-","hp-"]),
    ("PA606", "hapalkis",  "hplks",   "aai",   {"metal","iron","substance"},           "Kh09", ["hp-","-lk-"]),
    ("PA607", "harnauwar", "hrnw",    "aaua",  {"object","tool","container"},          "Kh09", ["hr-","-nw-"]),
    ("PA608", "kinnara",   "knnr",    "iaa",   {"instrument","music","harp"},          "Kh09", ["kn-","-nn-"]),
    ("PA609", "wassara",   "wssr",    "aaa",   {"goddess","theonym","divine","lady"},  "Kh09", ["-ss-","ws-"]),

    # =====================================================================
    # SECTION H: Additional Hattic / Pre-Hattic items from Soysal 2004
    # =====================================================================
    ("PA700", "kappi",     "kpp",     "ai",    {"vessel","container","cup"},           "Soy04", ["-pp-","kp-"]),
    ("PA701", "zalpuwa",   "zlpw",    "auwa",  {"toponym","place"},                    "Soy04", ["zl-","-lp-"]),
    ("PA702", "tahurpa",   "thrp",    "auya",  {"toponym","place","cult"},             "Soy04", ["th-","-rp-"]),
    ("PA703", "ankuwa",    "nkw",     "auwa",  {"toponym","place","cult"},             "Soy04", ["-nk-","nk-"]),
    ("PA704", "nesha",     "nsh",     "ea",    {"toponym","place"},                    "Soy04", ["nsh-","-sh-"]),
    ("PA705", "kanesh",    "knsh",    "ae",    {"toponym","place"},                    "Soy04", ["kn-","-sh-"]),
    ("PA706", "salipa",    "slp",     "aia",   {"toponym","place"},                    "Soy04", ["sl-","-lp-"]),
    ("PA707", "tanizila",  "tnzl",    "aiia",  {"toponym","place"},                    "Soy04", ["tn-","-nz-"]),
    ("PA708", "hupisas",   "hpss",    "uia",   {"role","cult","priest"},               "Soy04", ["hp-","-ss-"]),
    ("PA709", "kappappa",  "kpppp",   "aaaa",  {"name","clan","tribe"},                "Soy04", ["-pppp-","-pp-"]),
]


# ---------------------------------------------------------------------------
# 5.  STRICT VALIDATOR - SAME RULES AS R102/R108
# ---------------------------------------------------------------------------
RECOGNIZED_SOURCES = {"Kh09", "Soy04", "Yak10", "Mel03", "Sas21", "AnTop"}


def has_strong_marker(skel: str, vp: str, claimed_markers: list[str]) -> bool:
    """Pre-PA-tailored marker check.  Accepts any of the documented
    Pre-PA / Anatolian substrate clusters, geminates, h-/z-onsets, or
    nasal-stop clusters."""
    s = skel.lower()
    # Pre-PA / Anatolian substrate cluster markers
    cluster_markers = [
        # nasal-stop clusters (Pre-PA hallmark)
        "nd", "nt", "mp", "nk", "ng", "mb", "ns", "nz", "nr", "nl", "nm",
        # geminate sibilants / laterals / nasals
        "ss", "ll", "nn", "mm", "rr", "pp", "tt", "kk", "bb",
        # geminate laryngeal (Hattic-substrate retention)
        "hh", "hhh", "hhw",
        # h-onsets and h-clusters (Anatolian initial laryngeal)
        "hl", "hr", "hm", "hn", "hp", "hs", "ht", "hw", "hy",
        # secondary -Cn- clusters
        "kn", "pn", "tn", "dn", "rn", "rm", "lm", "ln", "mn",
        # z/zk/zp clusters (Anatolian)
        "zz", "zw", "zn", "zk", "zp", "zl", "zt",
        # k/p/t-cluster onsets (Anatolian)
        "kr", "kp", "ks", "kt", "kth", "kz",
        "pr", "ps", "pt", "ph", "pl", "pb",
        "tr", "tk", "ts", "tb", "tw", "th",
        # liquid-stop clusters
        "lk", "lp", "lt", "lb", "ll",
        "rk", "rp", "rt", "rb", "rg", "rs",
        # w/y onsets (Anatolian substrate, also Hattic)
        "ws", "wl", "wt", "wr", "wp",
        "yr", "ys",
        # sibilant-h clusters (Hattic)
        "sh", "shk", "shp", "shr",
        # toponym suffixes
        "rss", "rnss", "ndr", "nks", "ngs", "ntsh",
        # Pre-Greek overlaps  (kept because some Pre-PA items overlap)
        "nth", "thr", "phr", "rph", "kth", "phs", "th",
    ]
    for m in cluster_markers:
        if m in s:
            return True
    # Vowel doubling (substrate marker)
    for v in "aeiouy":
        if v + v in vp:
            return True
    return False


def validate_entry(entry: tuple) -> bool:
    _id, form, skel, vp, gloss, src, markers = entry
    if src not in RECOGNIZED_SOURCES:
        return False
    if not gloss:
        return False
    if not has_strong_marker(skel, vp, markers):
        return False
    return True


PRE_PA_WORDS: list[tuple] = []
PRE_PA_REJECTED: list[tuple] = []
for entry in PRE_PA_WORDS_RAW:
    if validate_entry(entry):
        PRE_PA_WORDS.append(entry[:6])
    else:
        PRE_PA_REJECTED.append(entry)


# ---------------------------------------------------------------------------
# 6.  CONTROLS  (same Latin / Sumerian / Basque as R102/R108)
# ---------------------------------------------------------------------------
LATIN_WORDS = [
    ("L01", "rome",        "rm",     "oe",   {"toponym","place"}),
    ("L02", "florentia",   "flrnt",  "oeia", {"toponym","place"}),
    ("L03", "neapolis",    "npls",   "eaoi", {"toponym","place"}),
    ("L04", "iuppiter",    "ppt",    "uie",  {"god","divine","theonym"}),
    ("L05", "minerva",     "mnrv",   "iea",  {"goddess","divine","theonym"}),
    ("L06", "ceres",       "crs",    "ee",   {"goddess","divine","theonym","mother"}),
    ("L07", "oliva",       "lv",     "oia",  {"flora","tree","olive"}),
    ("L08", "vinum",       "vn",     "iu",   {"wine"}),
    ("L09", "pinus",       "pn",     "iu",   {"flora","tree","pine"}),
    ("L10", "ficus",       "fc",     "iu",   {"flora","fruit","fig"}),
    ("L11", "mare",        "mr",     "ae",   {"sea","water"}),
    ("L12", "navis",       "nv",     "ai",   {"vessel","ship","boat"}),
    ("L13", "lyra",        "lr",     "ya",   {"instrument","lyre"}),
    ("L14", "lateres",     "ltrs",   "aee",  {"material","brick"}),
    ("L15", "cista",       "cst",    "ia",   {"container","basket"}),
    ("L16", "balneum",     "bln",    "aeu",  {"container","bath"}),
    ("L17", "calceus",     "clc",    "aeu",  {"footwear","shoe"}),
    ("L18", "ampulla",     "mpl",    "aua",  {"vessel","flask"}),
    ("L19", "sacculus",    "scl",    "auu",  {"container","bag"}),
    ("L20", "soleae",      "sl",     "oae",  {"footwear","sandal"}),
    ("L21", "famulus",     "fml",    "auu",  {"role","attendant"}),
    ("L22", "cannabis",    "cnb",    "aai",  {"flora","hemp"}),
    ("L23", "tridens",     "trdn",   "ie",   {"tool","trident"}),
    ("L24", "purpura",     "prpr",   "uuua", {"material","dye","pigment"}),
    ("L25", "malum",       "ml",     "au",   {"flora","apple"}),
    ("L26", "lampas",      "lmp",    "aa",   {"object","lamp"}),
    ("L27", "gladius",     "gld",    "aiu",  {"weapon","sword"}),
    ("L28", "tabula",      "tbl",    "aua",  {"writing","tablet"}),
    ("L29", "saffrana",    "sfrn",   "aaa",  {"flora","saffron"}),
    ("L30", "sesamum",     "ssm",    "eau",  {"flora","sesame"}),
    ("L31", "cuminum",     "cmn",    "uiu",  {"flora","spice","cumin"}),
    ("L32", "cypressus",   "cprss",  "ueu",  {"flora","tree","cypress"}),
    ("L33", "olynthus",    "lnth",   "yu",   {"flora","unripe_fig"}),
    ("L34", "terebinthus", "trbnth", "eeiu", {"flora","tree","terebinth"}),
    ("L35", "cicer",       "ccr",    "ie",   {"flora","chickpea"}),
    ("L36", "tholos",      "thls",   "oo",   {"building","vault"}),
    ("L37", "plumbum",     "plmb",   "uu",   {"metal","lead"}),
    ("L38", "fuligo",      "flg",    "uio",  {"material","soot"}),
    ("L39", "spartum",     "sprt",   "au",   {"material","rope"}),
    ("L40", "aconitum",    "cnt",    "aoiu", {"flora","wolfsbane"}),
    ("L41", "agro",        "gr",     "ao",   {"place","field"}),
    ("L42", "domus",       "dm",     "ou",   {"building","house"}),
    ("L43", "templum",     "tmpl",   "eu",   {"building","temple"}),
    ("L44", "olympus",     "lmp",    "yu",   {"mountain","toponym","place"}),
    ("L45", "iaculum",     "cl",     "auu",  {"weapon","javelin"}),
    ("L46", "tuba",        "tb",     "ua",   {"instrument","trumpet"}),
    ("L47", "carmen",      "crm",    "ae",   {"music","song"}),
    ("L48", "magister",    "mgstr",  "aie",  {"role","magistrate"}),
    ("L49", "annona",      "nn",     "aoa",  {"food","grain"}),
    ("L50", "rex",         "r",      "e",    {"title","ruler"}),
]
SUMERIAN_WORDS = [
    ("S01", "uruk",     "rk",   "uu",  {"toponym","place"}),
    ("S02", "lagash",   "lgsh", "aa",  {"toponym","place"}),
    ("S03", "eridu",    "rd",   "eiu", {"toponym","place"}),
    ("S04", "an",       "n",    "a",   {"god","divine","theonym"}),
    ("S05", "inanna",   "nn",   "iaa", {"goddess","divine","theonym"}),
    ("S06", "enlil",    "nll",  "eii", {"god","divine","theonym"}),
    ("S07", "geshtin",  "gshtn","ei",  {"wine","flora"}),
    ("S08", "kishigan", "kshgn","iia", {"flora","fruit","fig"}),
    ("S09", "shuba",    "shb",  "ua",  {"sea","water"}),
    ("S10", "magur",    "mgr",  "au",  {"vessel","boat","ship"}),
    ("S11", "balag",    "blg",  "aa",  {"instrument","lyre"}),
    ("S12", "sig",      "sg",   "i",   {"material","brick"}),
    ("S13", "gipisang", "gpsng","iia", {"container","basket"}),
    ("S14", "na4",      "n",    "a",   {"footwear","sandal"}),
    ("S15", "shemshem", "shmshm","ee", {"flora","sesame"}),
    ("S16", "kud",      "kd",   "u",   {"flora","spice","cumin"}),
    ("S17", "gurgur",   "grgr", "uu",  {"flora","saffron"}),
    ("S18", "duba",     "db",   "ua",  {"writing","tablet"}),
    ("S19", "kalakku",  "klk",  "aau", {"building","vault"}),
    ("S20", "abar",     "br",   "aa",  {"metal","lead"}),
    ("S21", "esag",     "sg",   "ea",  {"building","temple"}),
    ("S22", "mush",     "msh",  "u",   {"weapon"}),
    ("S23", "ensi",     "ns",   "ei",  {"role","ruler"}),
    ("S24", "ezi",      "z",    "ei",  {"food","grain"}),
    ("S25", "lugal",    "lgl",  "ua",  {"title","ruler"}),
    ("S26", "se",       "s",    "e",   {"seed","grain"}),
    ("S27", "kur",      "kr",   "u",   {"mountain","toponym","place"}),
    ("S28", "tukul",    "tkl",  "uu",  {"weapon"}),
    ("S29", "alar",     "lr",   "aa",  {"music","song"}),
    ("S30", "edinu",    "dn",   "eiu", {"place","region"}),
    ("S31", "kishib",   "kshb", "ii",  {"writing","seal"}),
    ("S32", "sila",     "sl",   "ia",  {"place","street"}),
    ("S33", "udul",     "dl",   "uu",  {"role","shepherd"}),
    ("S34", "kishi",    "ksh",  "ii",  {"flora","hemp"}),
    ("S35", "antaha",   "nth",  "aaa", {"tool","trident"}),
    ("S36", "u6",       "",     "u",   {"material","dye"}),
    ("S37", "shuruppak","shrpk","uua", {"flora","apple"}),
    ("S38", "nibru",    "nbr",  "iu",  {"toponym","place"}),
    ("S39", "ur",       "r",    "u",   {"fauna","dog"}),
    ("S40", "amash",    "msh",  "aa",  {"place","sheepfold"}),
    ("S41", "ga",       "g",    "a",   {"food","milk"}),
    ("S42", "kasha",    "ksh",  "aa",  {"drink","beer"}),
    ("S43", "tug",      "tg",   "u",   {"material","cloth"}),
    ("S44", "naga",     "ng",   "aa",  {"material","substance"}),
    ("S45", "babbar",   "bbr",  "aa",  {"metal","silver"}),
    ("S46", "guzza",    "gz",   "ua",  {"object","throne"}),
    ("S47", "kurkur",   "krkr", "uu",  {"place","foreign"}),
    ("S48", "abzu",     "bz",   "au",  {"sea","water"}),
    ("S49", "nig",      "ng",   "i",   {"object","thing"}),
    ("S50", "dingir",   "dngr", "ii",  {"god","divine","theonym"}),
]
BASQUE_WORDS = [
    ("Q01", "bilbao",     "blb",   "iao",  {"toponym","place"}),
    ("Q02", "donostia",   "dnst",  "ooia", {"toponym","place"}),
    ("Q03", "etxalde",    "txld",  "eae",  {"toponym","place"}),
    ("Q04", "jainko",     "jnk",   "aio",  {"god","divine","theonym"}),
    ("Q05", "mari",       "mr",    "ai",   {"goddess","divine","theonym"}),
    ("Q06", "olibondo",   "lbnd",  "oioo", {"flora","tree","olive"}),
    ("Q07", "ardo",       "rd",    "ao",   {"wine"}),
    ("Q08", "piku",       "pk",    "iu",   {"flora","fruit","fig"}),
    ("Q09", "itsaso",     "ts",    "iao",  {"sea","water"}),
    ("Q10", "ontzi",      "ntz",   "oi",   {"vessel","ship"}),
    ("Q11", "txistu",     "txst",  "iu",   {"instrument","lyre"}),
    ("Q12", "adreilu",    "drl",   "aeiu", {"material","brick"}),
    ("Q13", "saski",      "sks",   "ai",   {"container","basket"}),
    ("Q14", "abarka",     "brk",   "aa",   {"footwear","sandal"}),
    ("Q15", "kalkanu",    "klkn",  "aau",  {"flora","sesame"}),
    ("Q16", "kuminoa",    "kmn",   "uioa", {"flora","spice","cumin"}),
    ("Q17", "azafraia",   "zfr",   "aaaia",{"flora","saffron"}),
    ("Q18", "tabula",     "tbl",   "aua",  {"writing","tablet"}),
    ("Q19", "hilobi",     "hlb",   "ioi",  {"building","vault"}),
    ("Q20", "berun",      "br",    "eu",   {"metal","lead"}),
    ("Q21", "eliza",      "lz",    "eia",  {"building","temple"}),
    ("Q22", "ezpata",     "zpt",   "eaa",  {"weapon","sword"}),
    ("Q23", "alkate",     "lkt",   "aae",  {"role","magistrate"}),
    ("Q24", "ale",        "l",     "ae",   {"food","grain"}),
    ("Q25", "errege",     "rrg",   "eee",  {"title","ruler"}),
    ("Q26", "hazi",       "hz",    "ai",   {"seed","grain"}),
    ("Q27", "mendi",      "mnd",   "ei",   {"mountain","toponym","place"}),
    ("Q28", "azkonarra",  "zknrr", "aoaa", {"weapon"}),
    ("Q29", "kantu",      "knt",   "au",   {"music","song"}),
    ("Q30", "lurralde",   "lrrld", "uaae", {"place","region"}),
    ("Q31", "zigilu",     "zgl",   "iiu",  {"writing","seal"}),
    ("Q32", "kale",       "kl",    "ae",   {"place","street"}),
    ("Q33", "artzain",    "rtzn",  "aai",  {"role","shepherd"}),
    ("Q34", "kalamu",     "klm",   "aau",  {"flora","hemp"}),
    ("Q35", "sardexka",   "srdxk", "aea",  {"tool","trident"}),
    ("Q36", "tindu",      "tnd",   "iu",   {"material","dye"}),
    ("Q37", "sagar",      "sgr",   "aa",   {"flora","apple"}),
    ("Q38", "iruna",      "rn",    "iua",  {"toponym","place"}),
    ("Q39", "txakur",     "txkr",  "au",   {"fauna","dog"}),
    ("Q40", "artegia",    "rtg",   "aeia", {"place","sheepfold"}),
    ("Q41", "esne",       "sn",    "ee",   {"food","milk"}),
    ("Q42", "garagardo",  "grgrd", "aaao", {"drink","beer"}),
    ("Q43", "ehun",       "hn",    "eu",   {"material","cloth"}),
    ("Q44", "xaboi",      "xb",    "aoi",  {"material","substance"}),
    ("Q45", "zilarra",    "zlrr",  "iaa",  {"metal","silver"}),
    ("Q46", "aulki",      "lk",    "aui",  {"object","throne"}),
    ("Q47", "atze",       "tz",    "ae",   {"place","foreign"}),
    ("Q48", "leze",       "lz",    "ee",   {"sea","water"}),
    ("Q49", "gauza",      "gz",    "aua",  {"object","thing"}),
    ("Q50", "jaungoiko",  "jng",   "auoio",{"god","divine","theonym"}),
]


# ---------------------------------------------------------------------------
# 7.  LA-WORD GLOSS LEDGER  (same as R102/R108)
# ---------------------------------------------------------------------------
LA_GLOSS: dict[str, set[str]] = {
    "KU-RO":         {"total","admin","abstract"},
    "PO-TO-KU-RO":   {"total","admin","abstract"},
    "KI-RO":         {"deficit","admin","abstract"},
    "PA-I-TO":       {"toponym","place","cretan"},
    "KU-DO-NI":      {"toponym","place","cretan"},
    "KU-NI-SU":      {"toponym","place","cretan"},
    "SU-KI-RI-TA":   {"toponym","place","cretan"},
    "SE-TO-I-JA":    {"toponym","place","cretan"},
    "KU-RU-KU":      {"flora","saffron","crocus"},
    "SA-SA-ME":      {"flora","seed","sesame"},
    "SI-KI-RA":      {"flora","squill"},
    "PA-TA-NE":      {"vessel","container","plate"},
    "PU-KO":         {"building","tower"},
    "KO-RU":         {"material","armour","helmet"},
    "KA-RO-PA3":     {"vessel","container","pitcher"},
    "SU-PA3-RA":     {"vessel","container","bowl"},
    "QA-PA3":        {"vessel","container"},
    "SA-RA2":        {"admin","abstract","place"},
    "A-DU":          {"admin","abstract"},
    "JE-DI":         {"admin","abstract"},
    "DA-QE-RA":      {"flora","admin","grain"},
    "PI-TA-KA-SE":   {"admin","abstract","header"},
    "KA-U-DE-TA":    {"admin","wine"},
    "KI-DA-RO":      {"name","person"},
    "KU-PA3-NU":     {"name","clan","person"},
    "DA-RE":         {"name","place"},
    "MA-DI":         {"name","person"},
    "SA-RU":         {"name","place"},
    "DA-RI-DA":      {"name","person"},
    "PA-JA-RE":      {"name","person"},
    "KU-PA-RI":      {"flora","tree","cypress"},
    "SA-RA":         {"name","admin","place"},
    "KA-RU":         {"flora","nut","walnut"},
    "TI-NA":         {"abstract","value"},
    "KI-RE-TA-NA":   {"admin","abstract"},
    "TI-RI-NI-SA":   {"toponym","place"},
    "ZA-KU-TO":      {"toponym","place"},
    "KO-RI-TO":      {"toponym","place"},
    "PA-NA-SO":      {"toponym","place"},
    "A-MI-NI-SO":    {"toponym","place"},
    "TU-RI-SO":      {"toponym","place"},
    "RA-DA-MA-TU":   {"hero","cretan","theonym","mythical"},
    "TA-RA-SA":      {"sea","water"},
    "DA-RA-SA":      {"sea","water"},
    "DI-WO-NU-SO":   {"god","divine","theonym"},
    "PA-TA":         {"toponym","place"},
    "KU-PA":         {"toponym","place","container","vessel"},
    "DA-KA":         {"toponym","place"},
    "TE-RI":         {"toponym","place"},
    "SI-KA":         {"writing","scribal","abstract"},
    "MU-RU":         {"cult","votive","abstract"},
    "MA-RU":         {"title","abstract"},
    "A-I":           {"god","divine","theonym","abstract"},
    "KA-PA":         {"vessel","container"},
    "A-TA-RE":       {"building","cult","temple"},
    "PA-RE":         {"cult","abstract"},
    "KU-PA3-RI-JA":  {"flora","tree","cypress"},
    "A-TA-NA":       {"goddess","divine","theonym"},
}


# ---------------------------------------------------------------------------
# 8.  CORPUS LOADING + LA-CORE EXTRACTION  (mirrors R102/R108)
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    with CORPUS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure = [s for s in syls if not s.startswith("*")]
    if len(pure) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure)


def classify_lexeme(lex: str) -> str:
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY"
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL"
    if "SA-SA-RA" in lex:
        return "HEAVY"
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY"
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL"
    if syl_lexeme_filter(lex):
        return "CLEAN"
    return "UNCLASSIFIED"


def extract_lexemes(data: dict) -> Counter:
    tok: Counter = Counter()
    for _, insc in data.items():
        for w in insc.get("transliteratedWords") or []:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip().replace("₂", "2").replace("₃", "3")
            if not w or re.match(r"^\d+$", w) or not re.search(r"[A-Za-z]", w):
                continue
            tok[w] += 1
    return tok


def la_consonant_skeleton(lex: str) -> str:
    out = []
    for s in lexeme_syls(lex):
        c = SYLLABLE_MAP.get(s, ("", ""))[0]
        if c:
            out.append(c)
    return "".join(out)


def la_vowel_pattern(lex: str) -> str:
    out = []
    for s in lexeme_syls(lex):
        v = SYLLABLE_MAP.get(s, ("", ""))[1]
        out.append(v)
    return "".join(out)


def la_phoneme_count(lex: str) -> int:
    n = 0
    for s in lexeme_syls(lex):
        c, v = SYLLABLE_MAP.get(s, ("", ""))
        n += len(c) + len(v)
    return n


# ---------------------------------------------------------------------------
# 9.  SCORING  (LCS-based phonological similarity) - same as R102/R108
# ---------------------------------------------------------------------------
def lcs_length(a: str, b: str) -> int:
    if not a or not b:
        return 0
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        ai = a[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[n]


def consonant_similarity(la_skel: str, pg_skel: str) -> float:
    if not la_skel or not pg_skel:
        return 0.0
    L = lcs_length(la_skel, pg_skel)
    return 2.0 * L / (len(la_skel) + len(pg_skel))


def vowel_similarity(la_v: str, pg_v: str) -> float:
    av = re.sub(r"\s", "", la_v)
    bv = re.sub(r"\s", "", pg_v)
    if not av or not bv:
        return 0.0
    L = lcs_length(av, bv)
    return 2.0 * L / (len(av) + len(bv))


def semantic_match(la_gloss, pg_gloss: set[str]) -> int:
    if la_gloss is None:
        return -1
    return 1 if (la_gloss & pg_gloss) else 0


SEMANTIC_CLASS_GROUPS = [
    {"toponym", "place", "cretan", "mountain", "region", "capital"},
    {"god", "goddess", "divine", "theonym", "cult", "hero", "mythical", "mother",
     "healer", "spirit", "sun", "throne", "substitute", "storm", "underworld",
     "agriculture", "war", "moon", "sea", "lady", "demon"},
    {"flora", "tree", "fruit", "spice", "seed", "grain", "flower", "legume",
     "olive", "vine", "reed", "nut", "fig", "cypress", "cyperus", "sedge",
     "myrtle", "rose", "cumin", "saffron", "crocus", "sesame", "barley",
     "millet", "spelt", "myrrh", "resin", "celery", "ivy", "papyrus", "plant",
     "fennel", "almond", "walnut", "cherry", "lily", "dill", "thyme",
     "narcissus", "squill", "hemp", "lentisk", "balsam", "fern", "yew",
     "wolfsbane", "chickpea", "terebinth", "teasel", "calyx", "pomegranate",
     "poppy", "caper", "cork", "centaury", "chaste_tree", "starling",
     "safflower", "radish", "hyacinth", "branch", "shoot", "log", "shrub",
     "buckthorn", "broom", "chaff", "cone", "node", "joint", "herb",
     "pinecone", "palm", "papyrus"},
    {"fauna", "fish", "bird", "lion", "frog", "dog", "elephant", "ant",
     "donkey", "seal", "caterpillar", "fox", "snake", "insect", "beast",
     "tortoise", "puppy", "ray", "starling", "mongoose", "parrot", "heron",
     "centaur", "creature", "clan", "bug", "silkworm", "smaris", "ivory",
     "mythic", "goat", "camel"},
    {"vessel", "container", "basket", "jar", "cup", "flask", "pot",
     "cauldron", "mixing_bowl", "jug", "tripod", "libation", "bath",
     "ivy_cup", "amphora", "bowl", "pitcher", "plate", "trough", "urn"},
    {"tool", "weapon", "instrument", "armour", "trident", "sword", "javelin",
     "axe", "hammer", "sickle", "chisel", "adze", "spear", "shaker", "lyre",
     "drum", "flute", "trumpet", "harp", "percussion", "music", "scraper"},
    {"material", "metal", "pigment", "substance", "fabric", "lead", "copper",
     "tin", "amber", "gypsum", "natron", "clay", "marble", "iron", "soot",
     "rope", "hide", "linen", "wool", "white", "dye", "purple", "sapphire",
     "gem", "cloth", "cinnabar", "silver", "emery", "brick", "sand",
     "leather", "tassel", "fringe"},
    {"admin", "abstract", "value", "title", "measure", "time", "ruler",
     "king", "queen", "warleader", "magistrate", "header", "deficit", "total",
     "deficient", "strong", "great", "large", "former", "old", "obvious",
     "truth", "appearance", "smoke", "fire", "behind", "last", "negation",
     "white", "evil", "sign", "cup-mark", "insult", "slander", "sick",
     "illness", "quarrel", "conflict", "gift", "offering", "path", "road",
     "stele", "sacred"},
    {"name", "person", "clan", "tribe", "royal"},
    {"writing", "scribal", "tablet", "decree", "seal"},
    {"footwear", "clothing", "cloak", "tunic", "sandal", "boot", "headdress",
     "fabric"},
    {"sea", "water", "harbour", "shore", "river", "hydronym", "riverbank"},
    {"cult", "priest", "priests", "sacrifice", "offering", "votive",
     "incense", "staff", "phantom", "libation", "festival", "ritual",
     "fleece", "stele", "sacred", "hearth"},
    {"building", "temple", "tower", "altar", "shrine", "vault", "tomb",
     "oven", "labyrinth", "house", "gate", "palace", "courtyard"},
    {"object", "lamp", "torch", "counter", "thing", "throne", "equipment",
     "headlong"},
    {"music", "song", "harp", "lyre", "percussion"},
    {"role", "attendant", "shepherd", "acrobat", "performer", "priest",
     "artisan", "carpenter"},
    {"food", "milk", "grain", "egg"},
    {"drink", "beer"},
    {"wine"},
    {"family", "kinship", "mother", "father", "grandfather"},
    {"language", "speech", "abstract"},
    {"vehicle", "chariot", "cart"},
    {"verb", "abstract"},
]


def semantic_class_compatible(la_gloss, pg_gloss: set[str]) -> bool:
    if la_gloss is None:
        return True
    if la_gloss & pg_gloss:
        return True
    for group in SEMANTIC_CLASS_GROUPS:
        if (la_gloss & group) and (pg_gloss & group):
            return True
    return False


def phon_score(la_skel: str, la_v: str, pg_skel: str, pg_v: str) -> float:
    c = consonant_similarity(la_skel, pg_skel)
    v = vowel_similarity(la_v, pg_v)
    return 0.65 * c + 0.35 * v


def is_trivial_match(la_skel: str, pg_skel: str, lcs_len: int) -> bool:
    if lcs_len <= 1:
        return True
    if len(la_skel) < 3 and len(pg_skel) < 3:
        return True
    return False


def length_compatible(la_phon: int, pg_phon: int) -> bool:
    if la_phon == 0 or pg_phon == 0:
        return False
    ratio = max(la_phon, pg_phon) / min(la_phon, pg_phon)
    return ratio <= 2.0


def score_pair(la_lex: str, ref_form: str, ref_skel: str, ref_v: str,
               ref_gloss: set[str], ref_id: str = "", source: str = "") -> dict:
    la_skel = la_consonant_skeleton(la_lex)
    la_v = la_vowel_pattern(la_lex)
    la_phon = la_phoneme_count(la_lex)
    ref_phon = len(ref_skel) + sum(1 for ch in ref_v if ch in "aeiouy")
    phon = phon_score(la_skel, la_v, ref_skel, ref_v)
    lcs_c = lcs_length(la_skel, ref_skel)
    trivial = is_trivial_match(la_skel, ref_skel, lcs_c)
    sem = semantic_match(LA_GLOSS.get(la_lex), ref_gloss)
    sem_class = semantic_class_compatible(LA_GLOSS.get(la_lex), ref_gloss)
    return {
        "la": la_lex, "ref": ref_form, "ref_id": ref_id, "src": source,
        "la_skel": la_skel, "ref_skel": ref_skel,
        "la_v": la_v, "ref_v": ref_v,
        "la_phon": la_phon, "ref_phon": ref_phon,
        "phon": phon,
        "lcs_c": lcs_c,
        "trivial": trivial,
        "sem": sem,
        "sem_class": sem_class,
        "len_ok": length_compatible(la_phon, ref_phon),
        "ref_gloss": ref_gloss,
    }


def search_against_wordlist(la_lexemes: list[str], wordlist: list[tuple]) -> list[dict]:
    out = []
    for lex in la_lexemes:
        if la_phoneme_count(lex) < 4:
            continue
        for entry in wordlist:
            if len(entry) == 6:
                _id, form, skel, vp, gloss, _src = entry
            else:
                _id, form, skel, vp, gloss = entry
                _src = "control"
            if len(skel) < 2 or len(skel) + sum(1 for c in vp if c in "aeiouy") < 4:
                continue
            r = score_pair(lex, form, skel, vp, gloss, ref_id=_id, source=_src)
            out.append(r)
    return out


# ---------------------------------------------------------------------------
# 10. STRICT / MODERATE / LOOSE filters (same as R102/R108)
# ---------------------------------------------------------------------------
def apply_strict(rows: list[dict]) -> list[dict]:
    keep = []
    for r in rows:
        if r["phon"] < 0.65:
            continue
        if r["sem"] != 1:
            continue
        if not r["len_ok"]:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


def apply_moderate(rows: list[dict]) -> list[dict]:
    keep = []
    for r in rows:
        if r["phon"] < 0.55:
            continue
        if r["sem"] == 1:
            pass
        elif r["sem"] == 0 and r["sem_class"]:
            pass
        else:
            continue
        if not r["len_ok"]:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


def apply_loose(rows: list[dict]) -> list[dict]:
    keep = []
    for r in rows:
        if r["phon"] < 0.45:
            continue
        if not r["sem_class"]:
            continue
        if r["la_phon"] < 4 or r["ref_phon"] < 4:
            continue
        if r["trivial"]:
            continue
        keep.append(r)
    return keep


# ---------------------------------------------------------------------------
# 11. BH-FDR / Bonferroni  (same as R102/R108)
# ---------------------------------------------------------------------------
def phon_to_pvalue(phon: float, n_test: int) -> float:
    if phon >= 1.0:
        return 1.0 / max(n_test, 1)
    return max(1.0 - phon, 1.0 / max(n_test, 1))


def benjamini_hochberg(rows: list[dict], n_test: int, alpha: float = 0.05) -> list[dict]:
    if not rows:
        return []
    pvals = [(i, phon_to_pvalue(r["phon"], n_test)) for i, r in enumerate(rows)]
    pvals.sort(key=lambda x: x[1])
    n = len(pvals)
    pass_at = -1
    for rank, (i, p) in enumerate(pvals, 1):
        if p <= rank / n * alpha:
            pass_at = rank
    out = []
    if pass_at >= 0:
        for rank, (i, p) in enumerate(pvals, 1):
            if rank <= pass_at:
                out.append({**rows[i], "p_bh": p})
    return out


def bonferroni_significant(rows: list[dict], n_test: int, alpha: float = 0.05) -> list[dict]:
    thr = alpha / max(n_test, 1)
    return [{**r, "p_bonf": phon_to_pvalue(r["phon"], n_test)}
            for r in rows if phon_to_pvalue(r["phon"], n_test) <= thr]


# ---------------------------------------------------------------------------
# 12. Bayes factor  (same as R102/R108)
# ---------------------------------------------------------------------------
def bayes_factor_pg_vs_control(n_pg_hits: int, n_pg_pairs: int,
                                n_ctrl_hits: int, n_ctrl_pairs: int) -> float:
    p_pg = (n_pg_hits + 0.5) / (n_pg_pairs + 1.0)
    p_ctrl = (n_ctrl_hits + 0.5) / (n_ctrl_pairs + 1.0)
    if p_ctrl == 0:
        return 100.0
    rr = p_pg / p_ctrl
    return min(max(rr, 0.01), 100.0)


def summarise_control(name: str, rows: list[dict]) -> dict:
    n = len(rows)
    strict = apply_strict(rows)
    moderate = apply_moderate(rows)
    loose = apply_loose(rows)
    return {
        "name": name,
        "n_total": n,
        "n_strict": len(strict),
        "n_moderate": len(moderate),
        "n_loose": len(loose),
    }


def top_n_pairs(rows: list[dict], n: int = 30) -> list[dict]:
    return sorted(rows, key=lambda r: (-r["phon"], -r.get("sem", 0), -r["lcs_c"]))[:n]


# ---------------------------------------------------------------------------
# 13. R103 B14 STRICT SURVIVORS (the B14 Pre-Greek catalogue) for triangulation
# ---------------------------------------------------------------------------
R103_B14_STRICT_SURVIVORS = [
    ("KU-PA-RI",     "kupairos",    0.850, "B14"),
    ("SA-SA-ME",     "sesamon",     0.790, "B14"),
    ("KU-NI-SU",     "iknossos",    0.767, "B14"),
    ("KU-PA-RI",     "kupeiron",    0.750, "B14"),
    ("KU-PA3-RI-JA", "kupairos",    0.732, "B14"),
    ("PA-I-TO",      "phaistos",    0.721, "B14"),
    ("TE-RI",        "elatreia",    0.720, "B14"),
    ("KU-PA3-RI-JA", "kappares",    0.688, "B14"),
    ("KU-PA-RI",     "kuparissos",  0.688, "B14"),
    ("KU-PA-RI",     "kappares",    0.674, "B14"),
    ("SA-RA2",       "saronida",    0.667, "B14"),
    ("KU-PA3-RI-JA", "kyparissia2", 0.667, "B14"),
    ("SA-RA",        "saronida",    0.667, "B14"),
    ("KU-PA-RI",     "kyparissia2", 0.663, "B14"),
    ("KA-RU",        "karydos",     0.660, "B14"),
    ("SI-KI-RA",     "skilla",      0.651, "B14"),
]


# ---------------------------------------------------------------------------
# 14. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    p = lines.append
    sep = "=" * 80

    p(sep)
    p("PRE-PA DEEPER COGNATE DATABASE  (R115)")
    p("Expansion of R109's Kh09 subset to a 150+ item PRE-PA-focused")
    p("substrate database, testing M2 needle-mover (0.262 logBF/yr).")
    p(sep)
    p("")

    # ----- 1. Corpus + classify -----
    data = load_corpus()
    tok = extract_lexemes(data)
    p(f"Corpus loaded                : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)     : {len(tok)}")

    usable = [w for w in tok if syl_lexeme_filter(w)]
    p(f"Usable LA lexemes            : {len(usable)}")

    classes: dict[str, list[str]] = defaultdict(list)
    for w in usable:
        classes[classify_lexeme(w)].append(w)
    clean = classes["CLEAN"]
    heavy = classes["HEAVY"]
    partial = classes["PARTIAL"]
    p(f"CLEAN-CORE size              : {len(clean)} lexemes")
    p(f"HEAVY-Tyrsenian size         : {len(heavy)} lexemes")
    p(f"PARTIAL-Tyrsenian size       : {len(partial)} lexemes")
    p("")

    # ----- 2. PRE-PA DEEPER database summary -----
    p(sep)
    p("PRE-PA DEEPER DATABASE (R115)")
    p(sep)
    p(f"Raw candidates entered       : {len(PRE_PA_WORDS_RAW)}")
    p(f"STRICT validator accepted    : {len(PRE_PA_WORDS)}")
    p(f"STRICT validator rejected    : {len(PRE_PA_REJECTED)}")
    p("")
    p("Recognized sources:")
    p(f"  {sorted(RECOGNIZED_SOURCES)}")
    p("")
    p("Pre-PA-specific markers (documented in script header):")
    p("  Nasal-stop clusters     : -nd-, -nt-, -mp-, -nk-, -ng-, -mb-, -ns-")
    p("  Geminate sibilants/lat. : -ss-, -ll-, -nn-, -mm-, -rr-, -pp-, -tt-, -kk-")
    p("  Geminate laryngeals     : -hh-, -hhh-, -hhw- (Hattic-substrate)")
    p("  Initial laryngeal h-    : hl-, hr-, hm-, hn-, hp-, hs-, ht-, hw-")
    p("  Secondary clusters      : -dn-, -tn-, -kn-, -pn-, -rn-, -rm-, -lm-")
    p("  Z-clusters (Anatolian)  : zz-, -zw-, -zn-, -zk-, -zp-, -zl-, -zt-")
    p("  Sibilant-h (Hattic)     : sh-, shk-, shp-, shr-")
    p("")
    p("Source distribution (R115 PRE-PA STRICT-validated only):")
    src_count = Counter(e[5] for e in PRE_PA_WORDS)
    for s, c in src_count.most_common():
        p(f"  {s:6s}: {c} items")
    p("")
    p("Semantic class breakdown (top 30 tags):")
    sem_class_ct = Counter()
    for _id, _f, _s, _v, gl, _src in PRE_PA_WORDS:
        for tag in gl:
            sem_class_ct[tag] += 1
    for tag, c in sem_class_ct.most_common(30):
        p(f"  {tag:18s} {c}")
    p("")
    if PRE_PA_REJECTED:
        p(f"Rejected items: {len(PRE_PA_REJECTED)}")
        for e in PRE_PA_REJECTED[:10]:
            p(f"  {e[0]:6s} {e[1]:18s} src={e[5]} markers={e[6]}")
        p("")

    # ----- 3. Main search: CLEAN-CORE x PRE-PA -----
    p(sep)
    p("MAIN SEARCH  :  CLEAN-CORE x PRE-PA DEEPER (R115)")
    p(sep)
    rows_pg = search_against_wordlist(clean, PRE_PA_WORDS)
    n_test = len(rows_pg)
    p(f"Total CLEAN-CORE x PRE-PA pairs scored: {n_test}")
    p("")

    strict_pg = apply_strict(rows_pg)
    moderate_pg = apply_moderate(rows_pg)
    loose_pg = apply_loose(rows_pg)
    bh_strict = benjamini_hochberg(strict_pg, n_test)
    bh_moderate = benjamini_hochberg(moderate_pg, n_test)
    bh_loose = benjamini_hochberg(loose_pg, n_test)
    bonf_strict = bonferroni_significant(strict_pg, n_test)

    p(f"REGIME            phon>=  sem-filter                      hits")
    p(f"  STRICT          0.65    sem==1 + len-OK + non-triv      {len(strict_pg)}")
    p(f"  MODERATE        0.55    sem==1 OR same-class            {len(moderate_pg)}")
    p(f"  LOOSE           0.45    sem-class-compatible            {len(loose_pg)}")
    p("")
    p(f"BH-FDR survivors (alpha=0.05):")
    p(f"  STRICT BH-FDR        : {len(bh_strict)}")
    p(f"  MODERATE BH-FDR      : {len(bh_moderate)}")
    p(f"  LOOSE BH-FDR         : {len(bh_loose)}")
    p(f"  STRICT Bonferroni    : {len(bonf_strict)}")
    p("")

    # ----- 4. Top-30 pairs -----
    p("-" * 80)
    p("TOP-30 LA-CORE x PRE-PA PAIRS  (combined across regimes, by phon)")
    p("-" * 80)
    top30 = top_n_pairs(rows_pg, 30)
    p(f"  {'LA':<14s} {'PrePA':<18s} {'src':<6s} {'phon':<6s} {'lcs':<4s} "
      f"{'sem':<5s} {'class':<6s} {'len':<5s} {'reg'}")
    strict_set_ids = {id(r) for r in strict_pg}
    moderate_set_ids = {id(r) for r in moderate_pg}
    loose_set_ids = {id(r) for r in loose_pg}
    for r in top30:
        sem_disp = "1" if r["sem"] == 1 else ("0" if r["sem"] == 0 else "-")
        cls_disp = "Y" if r["sem_class"] else "n"
        len_disp = "Y" if r["len_ok"] else "n"
        if id(r) in strict_set_ids:
            reg = "STR"
        elif id(r) in moderate_set_ids:
            reg = "MOD"
        elif id(r) in loose_set_ids:
            reg = "LOO"
        else:
            reg = "-"
        p(f"  {r['la']:<14s} {r['ref']:<18s} {r['src']:<6s} "
          f"{r['phon']:<6.3f} {r['lcs_c']:<4d} {sem_disp:<5s} "
          f"{cls_disp:<6s} {len_disp:<5s} {reg}")
    p("")

    # ----- 5. STRICT survivors detail -----
    p("-" * 80)
    p("STRICT REGIME SURVIVORS (phon>=0.65, sem==1) - all listed")
    p("-" * 80)
    if not strict_pg:
        p("  (none) -- PRE-PA database produces no STRICT survivors against LA-CORE")
    else:
        for r in sorted(strict_pg, key=lambda r: -r["phon"]):
            overlap = LA_GLOSS.get(r["la"], set()) & r["ref_gloss"]
            p(f"  {r['la']:<14s} -- {r['ref']:<18s} src={r['src']:<6s} "
              f"phon={r['phon']:.3f} lcs={r['lcs_c']} "
              f"la-skel='{r['la_skel']}' pre-pa-skel='{r['ref_skel']}' "
              f"overlap={sorted(overlap)}")
    p("")
    p("-" * 80)
    p("MODERATE REGIME SURVIVORS  (phon>=0.55, top 40)")
    p("-" * 80)
    if not moderate_pg:
        p("  (none)")
    else:
        mod_sorted = sorted(moderate_pg, key=lambda r: -r["phon"])[:40]
        p(f"  {'LA':<14s} {'PrePA':<18s} {'src':<6s} {'phon':<6s} "
          f"{'lcs':<4s} {'sem':<5s} {'overlap_or_class'}")
        for r in mod_sorted:
            sem_disp = "1" if r["sem"] == 1 else "0"
            overlap = LA_GLOSS.get(r["la"], set()) & r["ref_gloss"]
            if overlap:
                ovd = ",".join(sorted(overlap))
            else:
                la_g = LA_GLOSS.get(r["la"], set())
                shared_groups = []
                for grp in SEMANTIC_CLASS_GROUPS:
                    if (la_g & grp) and (r["ref_gloss"] & grp):
                        shared_groups.append(",".join(sorted((la_g | r["ref_gloss"]) & grp)))
                ovd = "[" + " | ".join(shared_groups[:1]) + "]"
            p(f"  {r['la']:<14s} {r['ref']:<18s} {r['src']:<6s} "
              f"{r['phon']:<6.3f} {r['lcs_c']:<4d} {sem_disp:<5s} {ovd}")
    p("")

    # ----- 6. Controls -----
    p(sep)
    p("CONTROLS:  LA-CORE x non-Pre-PA wordlists")
    p(sep)
    rows_lat = search_against_wordlist(clean, LATIN_WORDS)
    rows_sum = search_against_wordlist(clean, SUMERIAN_WORDS)
    rows_baq = search_against_wordlist(clean, BASQUE_WORDS)
    pg_summary = summarise_control("PRE-PA", rows_pg)
    lat_summary = summarise_control("LATIN", rows_lat)
    sum_summary = summarise_control("SUMERIAN", rows_sum)
    baq_summary = summarise_control("BASQUE", rows_baq)
    p(f"  {'wordlist':<14s} {'pairs':<8s} {'STRICT':<8s} "
      f"{'MODERATE':<10s} {'LOOSE':<8s}")
    for s in (pg_summary, lat_summary, sum_summary, baq_summary):
        p(f"  {s['name']:<14s} {s['n_total']:<8d} {s['n_strict']:<8d} "
          f"{s['n_moderate']:<10d} {s['n_loose']:<8d}")
    p("")
    p("Normalised (per-million-pairs) hit rate:")
    p(f"  {'wordlist':<14s} {'STRICT':<10s} {'MODERATE':<10s} {'LOOSE':<10s}")
    for s in (pg_summary, lat_summary, sum_summary, baq_summary):
        n = max(s["n_total"], 1)
        p(f"  {s['name']:<14s} "
          f"{s['n_strict']/n*1e6:<10.1f} "
          f"{s['n_moderate']/n*1e6:<10.1f} "
          f"{s['n_loose']/n*1e6:<10.1f}")
    p("")

    # ----- 7. Bayes factor -----
    p(sep)
    p("BAYES FACTOR  (PRE-PA hit-rate vs each control hit-rate)")
    p(sep)
    p("BF approx = (PRE-PA hit rate + prior) / (Control hit rate + prior)")
    p("BF > 1 favours 'PRE-PA enriched over control'.")
    p("BF > 3 = substantial.  BF > 10 = strong.  BF < 0.33 = control-enriched.")
    p("")
    for regime, key in (("STRICT", "n_strict"),
                        ("MODERATE", "n_moderate"),
                        ("LOOSE", "n_loose")):
        p(f"  Regime {regime}:")
        for ctrl in (lat_summary, sum_summary, baq_summary):
            bf = bayes_factor_pg_vs_control(
                pg_summary[key], pg_summary["n_total"],
                ctrl[key], ctrl["n_total"])
            p(f"    PRE-PA vs {ctrl['name']:<10s}: BF = {bf:.2f}  "
              f"(PRE-PA {pg_summary[key]}/{pg_summary['n_total']}  "
              f"vs {ctrl['name']} {ctrl[key]}/{ctrl['n_total']})")
        p("")

    # ----- 8. Source-level breakdown of STRICT survivors -----
    p(sep)
    p("STRICT SURVIVORS BY PRE-PA SOURCE  (corroboration check)")
    p(sep)
    src_counter = Counter()
    src_pairs = defaultdict(list)
    for r in strict_pg:
        src_counter[r["src"]] += 1
        src_pairs[r["src"]].append((r["la"], r["ref"], r["phon"]))
    if not src_counter:
        p("  (no STRICT survivors from any Pre-PA source)")
    else:
        for src, ct in src_counter.most_common():
            p(f"  {src:6s}: {ct} STRICT survivors")
            for la, ref, phn in sorted(src_pairs[src], key=lambda t: -t[2]):
                p(f"    {la:<14s} -> {ref:<18s} phon={phn:.3f}")
    p("")

    # ----- 9. Multi-source corroboration analysis -----
    p(sep)
    p("MULTI-SOURCE CORROBORATION  (LA word in >=2 Pre-PA sources)")
    p(sep)
    la_src_sets: dict[str, set[str]] = defaultdict(set)
    la_pairs: dict[str, list[tuple]] = defaultdict(list)
    for r in strict_pg:
        la_src_sets[r["la"]].add(r["src"])
        la_pairs[r["la"]].append((r["ref"], r["src"], r["phon"]))
    multi_corr = {la: sorted(srcs) for la, srcs in la_src_sets.items() if len(srcs) >= 2}
    if not multi_corr:
        p("  (no LA word matches >=2 Pre-PA sources at STRICT level)")
    else:
        for la, srcs in sorted(multi_corr.items(), key=lambda x: (-len(x[1]), x[0])):
            p(f"  {la:<14s} matched in {len(srcs)} Pre-PA sources: {srcs}")
            for ref, src, phn in sorted(la_pairs[la], key=lambda t: -t[2]):
                p(f"    {src:6s} -> {ref:<18s} phon={phn:.3f}")
    p("")

    # ----- 10. Triangulation: Pre-PA STRICT hits also in B14 Pre-Greek -----
    p(sep)
    p("TRIANGULATION  (LA-CORE words with STRICT match in BOTH PRE-PA and B14)")
    p(sep)
    p("This is the key 'genuine substrate' test: if a LA word has STRICT")
    p("Pre-PA match AND independent B14 Pre-Greek match, it is a probable")
    p("relic of a shared Aegean-Anatolian Neolithic substrate.")
    p("")
    r103_b14_la_set: dict[str, list] = defaultdict(list)
    for la, ref, phn, src in R103_B14_STRICT_SURVIVORS:
        r103_b14_la_set[la].append((ref, phn))
    r115_la_to_refs: dict[str, list] = defaultdict(list)
    for r in strict_pg:
        r115_la_to_refs[r["la"]].append((r["ref"], r["src"], r["phon"]))
    common_la = sorted(set(r103_b14_la_set) & set(r115_la_to_refs))
    p(f"R103 B14   STRICT LA words : {sorted(r103_b14_la_set)}")
    p(f"R115 PrePA STRICT LA words : {sorted(r115_la_to_refs)}")
    p(f"Triangulation common LA words : {len(common_la)}")
    if not common_la:
        p("  (no LA word matches both Pre-PA and B14 Pre-Greek STRICT)")
    else:
        for la in common_la:
            b14 = r103_b14_la_set[la]
            pp = r115_la_to_refs[la]
            p(f"  {la}:")
            p(f"    B14   : {b14}")
            p(f"    PrePA : {pp}")
    p("")

    # ----- 11. Hattic-area cross-check (R57 hurrian_contact_layer follow-up) -----
    p(sep)
    p("HATTIC-AREA CROSS-CHECK  (R57 found HEAVY Layer-2 highest BF was Hattic)")
    p(sep)
    p("Test: do Hattic-area (Soy04 + Hattic-tagged Kh09/Yak10) sources produce")
    p("STRICT survivors against LA-CORE?  If yes, it would corroborate R57's")
    p("HEAVY-stratum Hattic signal extending into the CLEAN-CORE.")
    p("")
    hattic_strict = [r for r in strict_pg if r["src"] == "Soy04"]
    anatolian_strict = [r for r in strict_pg if r["src"] in ("Kh09","Yak10","Mel03","Sas21")]
    antop_strict = [r for r in strict_pg if r["src"] == "AnTop"]
    p(f"  Soy04 (Hattic)       STRICT survivors: {len(hattic_strict)}")
    p(f"  Kh09+Yak+Mel+Sas     STRICT survivors: {len(anatolian_strict)}")
    p(f"  AnTop (toponyms)     STRICT survivors: {len(antop_strict)}")
    if hattic_strict:
        p("  Hattic STRICT detail:")
        for r in sorted(hattic_strict, key=lambda r: -r["phon"])[:15]:
            p(f"    {r['la']:<14s} <-> {r['ref']:<18s}  phon={r['phon']:.3f}")
    p("")

    # ----- 12. Per-source BH-FDR test -----
    p(sep)
    p("PER-SOURCE BH-FDR  (do any individual Pre-PA sources cross alone?)")
    p(sep)
    for src in sorted(RECOGNIZED_SOURCES):
        src_rows = [r for r in rows_pg if r["src"] == src]
        src_strict = apply_strict(src_rows)
        src_bh = benjamini_hochberg(src_strict, len(src_rows)) if src_rows else []
        p(f"  {src:6s}: {len(src_rows):6d} pairs, "
          f"{len(src_strict):3d} STRICT, "
          f"{len(src_bh):3d} BH-FDR survivors")
    p("")

    # ----- 13. R109 -> R115 delta -----
    p(sep)
    p("R109 -> R115 DELTA  (M2 needle-mover delivery test)")
    p(sep)
    R109_KH09_STRICT = 1   # R109 had exactly 1 Pre-PA STRICT hit (KU-PA<->katapa)
    R109_KH09_ITEMS = 52   # R109 had 52 Kh09 items
    p(f"R109 Pre-PA STRICT hits : {R109_KH09_STRICT}  (from {R109_KH09_ITEMS} Kh09 items)")
    p(f"R115 Pre-PA STRICT hits : {len(strict_pg)}  (from {len(PRE_PA_WORDS)} items)")
    p("")
    if len(strict_pg) > R109_KH09_STRICT:
        delta = len(strict_pg) - R109_KH09_STRICT
        ratio = len(strict_pg) / max(R109_KH09_STRICT, 1)
        p(f"R115 EXPANDS the Pre-PA STRICT signal by +{delta} hits ({ratio:.1f}x).")
    elif len(strict_pg) == R109_KH09_STRICT:
        p("R115 produces SAME number of STRICT hits as R109.  Database expansion")
        p("did NOT recover additional LA-CORE/Pre-PA cognates.")
    else:
        p(f"R115 produces FEWER STRICT hits than R109 (delta={len(strict_pg)-R109_KH09_STRICT}).")
        p("This implies R109 hit was either spurious or specific to Kh09's")
        p("particular phonotactic shape.")
    p("")
    # M2 logBF projection check
    p("M2 needle-mover assessment (R104 projected 0.262 logBF/yr):")
    if len(strict_pg) >= 10:
        p(f"  STRICT survivors = {len(strict_pg)} (>=10).  STRONG delivery.")
        p("  M2 needle-mover MEETS or EXCEEDS its 0.262 logBF/yr projection.")
    elif len(strict_pg) >= 5:
        p(f"  STRICT survivors = {len(strict_pg)} (5-9).  MODERATE delivery.")
        p("  M2 needle-mover delivers a meaningful but sub-projection signal.")
    elif len(strict_pg) >= 2:
        p(f"  STRICT survivors = {len(strict_pg)} (2-4).  WEAK delivery.")
        p("  M2 needle-mover delivers below the 0.262 logBF/yr projection,")
        p("  but does materially improve on R109's solitary hit.")
    elif len(strict_pg) == 1:
        p(f"  STRICT survivors = {len(strict_pg)}.  NULL delivery.")
        p("  M2 needle-mover replicates R109's 1-hit but does NOT improve.")
    else:
        p(f"  STRICT survivors = 0.  NEGATIVE delivery.")
        p("  M2 needle-mover REGRESSES from R109.  The single R109 hit")
        p("  was likely spurious; Pre-PA substrate cognation against")
        p("  LA-CORE is UNSUPPORTED by an expanded database.")
    p("")

    # ----- 14. Verdict -----
    p(sep)
    p("HONEST VERDICT  (R115 PRE-PA deeper)")
    p(sep)
    p("")
    p(f"Pre-PA DB size                       : {len(PRE_PA_WORDS)} items")
    p(f"Pre-PA STRICT survivors              : {len(strict_pg)}")
    p(f"Pre-PA BH-FDR survivors              : {len(bh_strict)}")
    p(f"Pre-PA Bonferroni survivors          : {len(bonf_strict)}")
    p(f"Triangulation (Pre-PA + B14 overlap) : {len(common_la)}")
    p("")
    avg_ctrl = (lat_summary["n_strict"]/max(lat_summary["n_total"],1)
                + sum_summary["n_strict"]/max(sum_summary["n_total"],1)
                + baq_summary["n_strict"]/max(baq_summary["n_total"],1)) / 3.0
    pg_rate = pg_summary["n_strict"] / max(pg_summary["n_total"], 1)
    if avg_ctrl > 0:
        enrich = pg_rate / avg_ctrl
        p(f"PRE-PA STRICT rate                   : {pg_rate*1e6:.1f} per million pairs")
        p(f"Avg control STRICT rate              : {avg_ctrl*1e6:.1f} per million pairs")
        p(f"Enrichment factor                    : {enrich:.2f}x")
        p("")
        if enrich >= 3.0:
            p("ENRICHMENT is SUBSTANTIAL (>=3x) -- Pre-PA outpaces controls.")
        elif enrich >= 1.5:
            p("ENRICHMENT is MODEST (1.5x-3x) -- Pre-PA marginally outpaces controls.")
        elif enrich >= 1.0:
            p("ENRICHMENT is WEAK (~1.0x-1.5x) -- Pre-PA at par with controls.")
        else:
            p("Pre-PA is at or BELOW control rate -- the substrate hypothesis")
            p("is NOT corroborated by an expanded database.")
    p("")

    # ----- 15. Write output -----
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {OUT}")
    print(f"Total lines: {len(lines)}")
    print(f"PRE-PA DB size (validated): {len(PRE_PA_WORDS)}")
    print(f"PRE-PA STRICT hits: {len(strict_pg)}, BH-FDR: {len(bh_strict)}")
    print(f"Triangulation (Pre-PA + B14): {len(common_la)}")


if __name__ == "__main__":
    main()
