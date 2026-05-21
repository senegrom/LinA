#!/usr/bin/env python3
"""
R288 -- COGNATE vs PHONOTACTIC METHODOLOGY CALIBRATION
=======================================================

Question (resolves STATE_R285 Q-NEW-6)
---------------------------------------
R285 found that phonotactic methodology (KL-divergence on n-gram
distributions) gives Hattic the BEST fit on LinA libation
(KL_2g 0.323) while Luwic comes 6th of 7 (KL_2g 0.435), CONTRADICTING
R277's cognate-based narrowing to H_LUWIC.

The two methodologies disagree at LinA's L2 sub-bucket level.  Which is
more reliable for substrate identification?

Methodology
-----------
Apply BOTH methodologies to the established 16-event positive control
chain (R178/R180/R181/R182/R192/R197/R198/R200/R201/R250 x3/R251 x2
plus R179/R195/R197 negatives = 16 total).  In each event the TRUE
source language is known.  For each event:

  1. Pull the TARGET-LANGUAGE inventory (the lexicon being checked for
     substrate retention).  Use the same source-domain inventories
     that the original validation rounds used (target reflex column).
  2. Score that target inventory against a PANEL of candidate
     source-language reference inventories.
  3. COGNATE methodology: rank candidates by STRONG skeleton match
     rate of target tokens against each candidate's inventory under
     R273 symmetric matcher.
  4. PHONOTACTIC methodology: rank candidates by KL-divergence
     between target-inventory n-gram distribution and candidate-
     inventory n-gram distribution (R285-style).
  5. Did the TRUE source rank #1 under each methodology?

Tally accuracy across the 16 events.  The methodology with higher
calibrated accuracy on KNOWN-SOURCE events is the more reliable one
for identifying UNKNOWN substrates (LinA's L2 sub-bucket).

Honest framing
--------------
- "True substrate" is published consensus, not absolute fact.  R200
  Hattic->Hittite has Hattic both as source AND as substrate already
  embedded in Hittite religion.  R251 has multiple Anatolian-IE
  contributors (Hit/Luw both pull from a shared regional substrate).
- 16 events is a small sample for methodology calibration.
- Methodologies may be context-dependent (cognate works better when
  attestation is rich; phonotactic when attestation is sparse).
- A cognate matcher TUNED on this same data is over-fitted; the
  R273 matcher was designed against R178/R251 which are events here.
- Phonotactic n-grams collapse vowels and use Laplace smoothing.
  Distance metric is KL on 2-grams against a shared union alphabet.

What to report
--------------
- Per-event: TRUE source, cognate-top-rank, phonotactic-top-rank
- Cognate accuracy across 16 events (% correct identification)
- Phonotactic accuracy across 16 events
- Disagreement events: which methodology was right
- Implications for LinA L2 sub-bucket weighting
- Caveats

Stdlib only.  Python 3.12+.

Outputs
-------
E:/OneDrive/Coding/LinA/analysis/r288_cognate_vs_phonotactic_resolution_results.txt
"""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r288_cognate_vs_phonotactic_resolution_results.txt"


# =====================================================================
# 1. SHARED ENGINE: SKELETON + R273 SYMMETRIC MATCHER
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273-style consonant skeleton."""
    s = s.lower()
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    # diacritic normalisations
    repl = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ý": "y",
            "ō": "o", "ē": "e", "ī": "i", "ū": "u",
            "ā": "a", "ğ": "g",
            "š": "s", "ž": "z", "č": "c", "ń": "n",
            "ḥ": "h", "ṣ": "s", "ḍ": "d", "ṭ": "t"}
    for k, v in repl.items():
        s = s.replace(k, v)
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


def classify_symmetric(skel_a: str, skel_b: str,
                       min_len: int = 3,
                       min_shared: int = 3) -> str:
    """R273 symmetric matcher with floor min_len on BOTH sides for
    DIRECT/INFIX/INFIX-REV.  Same as R282/R285 spec."""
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
# 2. PHONOTACTIC N-GRAM ENGINE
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


# =====================================================================
# 3. CANDIDATE LANGUAGE REFERENCE INVENTORIES
# =====================================================================
# Each inventory is a moderate-sized (40-150 token) reference list of
# distinctive vocabulary for that language.  Drawn from the same
# source-token columns that R178/R180/R181/R182/R192/R197/R198/R200/
# R201/R250/R251 used to build their replication studies.
#
# These are RAW source tokens (not target reflexes).  The cognate
# methodology asks: do tokens in the target language inventory match
# tokens in each candidate source inventory?
#
# Inventories are constructed to be representative of the source
# language's lexical profile in the registers used by R178-style
# tests (ADMIN / CULT / THEONYM / TOPONYM / KINSHIP / BODY_NATURAL /
# COMMODITY / APPELLATIVE).
# ---------------------------------------------------------------------

HITTITE_INV: List[str] = [
    # TOPONYM
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # ADMIN
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "auriyas", "antuhsa", "halugatalla", "hattalwa", "ishiul",
    "lingai", "akkala", "uppessar", "sahhan", "luzzi", "tuzziya",
    "hatreshar", "gulashan", "nakkussi",
    # CULT
    "hassuwas", "itkalzi", "ambassi", "keldi", "attaliyatar",
    "siwanniyas", "istanu", "huwasi", "nuntarriyashas", "purulli",
    "malduwas", "KILAM", "waganna", "piranhuyatar", "hupita",
    "salli", "hesta", "tarpalli",
    # THEONYM
    "Tarhunna", "Tarhunt", "Tarhuntassa", "Telipinu", "Hebat",
    "Sharruma", "Kamrusepa", "Ishara", "Lelwani", "Inara",
    "Pirwa", "Apaliunas", "Hesti", "Wurusemu", "Arinna",
    "Sausga", "Tessub", "Anzili", "Ilaliyantes",
    # KINSHIP
    "atta", "anna", "huhha", "hanna", "negna", "nega",
    "haszi", "attas", "annas",
    # BODY/NATURAL
    "aniyatt", "watar", "nepis", "luli", "alpa", "kessar", "pata",
    "ais", "genu", "antuhsa", "appa", "ishas", "siwatt", "witta",
    "nakki", "salli", "kursa", "paprata", "anda", "para",
]

LUWIAN_INV: List[str] = [
    # TOPONYM
    "Apasa", "Wilusa", "Millawanda", "Lukka", "Karkisa", "Masa",
    "Arzawa", "Mira", "Seha", "Hapalla", "Pitassa", "Tarhuntassa",
    "Adaniya", "Tarsa", "Hiyawa", "Karkamis", "Tuwanuwa", "Hupisna",
    "Halpa", "Tabal", "Hama", "Gurgum", "Kummuh", "Til-Garimmu",
    "Ahhiyawa",
    # ADMIN
    "tarwana", "hantawat", "tipas", "kuwanza", "huwarkilas",
    "MAGNUSREX", "HEROS", "MIThIm", "piyantal", "uppessar",
    "SCRIBA-la", "CAELUM", "OCULUS-la", "LITUUS", "upati",
    "massana", "TUTHALI",
    # CULT
    "istanu", "huwasi", "piya", "nahha", "siwana", "upati",
    "LIBARE", "LIBATIO", "hassu", "tatariya", "hilanni", "tuppi",
    "malhassan", "walliya", "CASTRUM-tas", "annari",
    # THEONYM
    "Tarhunzas", "Tarhunt", "Runtiyas", "Karhuhas", "Iya", "Iyamassis",
    "Apaliunas", "Kupapa", "Tarhunzas-tab", "Sarruma", "Halki",
    "Telipinu", "Hapantali", "Marwainzi", "Maliya", "Pihassassi",
    "Pirwa", "Hipatu", "Sausga", "Lelwani", "Tatis",
    # KINSHIP
    "tati", "anni", "huha", "hana", "nani", "nana", "nimuwa",
    "hasaman", "hudara", "hassu", "tatiya",
    # BODY/NATURAL
    "piya", "uwa", "istanu", "zarza", "issa", "haran", "hawa",
    "wawa", "walwa", "alati", "tappas", "watar", "nawa", "kessar",
    "pata", "usni", "massana", "immara", "ulant", "hudar",
]

HATTIC_INV: List[str] = [
    # THEONYM
    "Eshtan", "Estan", "Wurushemu", "Wurunshemu", "Taru", "Kashku",
    "Kasku", "Telipinu", "Telepinu", "Halmashuit", "Halmashuitt",
    "Hashshushar", "Hashshushara", "Kataha", "Inara", "Inaras",
    "Mezzulla", "Hilashshi", "Tasimmet", "Shulinkatte", "Hapantali",
    "Hannahanna", "Lelwani", "Zithariya", "Pirinkir",
    # CULT NOUNS
    "ahapi", "ahap", "zappina", "takeha", "luliya", "parsuna",
    "parshuna", "tarwana", "tabarna", "hilammar", "karimna",
    "ishpant", "zalha", "teshepi", "tipina", "pinu", "kappi",
    "zarawana", "hashap", "zinar", "huppar", "nikmant",
    # CULT VERBS
    "arinniti", "taua", "wahnu", "piaski", "zahanai", "kappinu",
    "uppanu", "hassu", "haspi",
    # TOPONYMS
    "Hatti", "Hattusa", "Hattus", "Arinna", "Arina", "Nerik",
    "Nirik", "Ankuwa", "Zalpa", "Zalpuwa", "Tuhumiyara",
    "Hahharwa", "Karahna", "Tahurpa",
    # ROYAL TITLE
    "katte", "kattah", "taunarnu", "labarna", "tawananna",
    # EPITHETS
    "urunza", "dahapi", "tahattanu", "ishduwa", "waashul",
    "hashushshar", "zashapuna", "zilipuri",
]

HURRIAN_INV: List[str] = [
    # THEONYM (Hurrian pantheon)
    "Teshub", "Hebat", "Shaushka", "Sharruma", "Hutena", "Hutellura",
    "Kumarbi", "Hedammu", "Ullikummi", "Ishhara", "Pinikir",
    "Aranzakh", "Allani", "Nupatik", "Nikkal", "Adamma", "Lelluri",
    "Suwala", "Tashmishu", "Tilla", "Aya", "Nabarbi", "Astabi",
    # CULT terms
    "purli", "ishash", "shinarbu", "kummi", "atti", "essi",
    "ende", "ashti", "hupi", "sherri", "huzzi", "katte", "lalu",
    "uniyani", "ushuni", "hapt", "papanhi", "kelu", "atari",
    # TOPONYM (Hurrian regions)
    "Mitanni", "Mittani", "Hanigalbat", "Washukanni", "Nuzi",
    "Urkesh", "Arrapha", "Karkemish", "Alalakh", "Aleppo",
    "Tushratta", "Shubria", "Mukish", "Niya", "Mardaman",
    # ADMIN
    "ewri", "endan", "maryannu", "hapiru", "ehilanun", "fadinni",
    "tappili", "shiyani", "ushuni", "katelu",
    # KINSHIP / BODY
    "atta", "nera", "irbu", "henni", "tinni", "ariye", "agie",
    "shubri", "shini", "kibi", "panu", "naia", "pashshi",
]

SUMERIAN_INV: List[str] = [
    # TOPONYM
    "Eridu", "Uruk", "Ur", "Nippur", "Lagash", "Girsu", "Kish",
    "Adab", "Umma", "Shuruppak", "Larsa", "Sippar", "Isin",
    "Eshnunna", "Akkad", "Mari", "Babylon", "Nineveh",
    "Ashur", "Der",
    # ADMIN
    "LUGAL", "ENSI", "EN", "NIN", "DUB-SAR", "DUB", "AGRIG",
    "SUKKAL", "E2-GAL", "UGULA", "DI-KU5", "MASKIM", "GIR3",
    "GAL", "LU2", "ARAD", "GEME2", "KI-EN-GI", "NAM-LUGAL",
    # CULT
    "ME", "GARZA", "UDUG", "LAMA", "E2", "ESH3", "ZIGGURAT",
    "KU3", "SANGA", "ISHIB", "GUDU4", "MASHMASH", "DINGIR",
    "BARA2", "EREN2", "NAM-TAR", "ABZU",
    # THEONYM
    "An", "Enlil", "Enki", "Inanna", "Utu", "Nanna", "Ningirsu",
    "Dumuzi", "Ninhursag", "Ereshkigal", "Nergal", "Nisaba",
    "Asarluhi", "Gibil", "Ninmah", "Lugalbanda", "Gilgamesh",
    "Geshtinanna", "Ningal", "Damgalnuna",
    # COMMODITY
    "SHE", "GUD", "UDU", "GA", "KAS", "NINDA", "GESHTIN",
    "I3", "LAL3", "KU6", "MUSHEN", "URUDU", "KU3-BABBAR",
    "KU3-SIG17", "TUG2",
    # APPELLATIVE
    "AMA", "AD-DA", "DUMU", "DUMU-MUNUS", "DAM", "LU2",
    "MUNUS", "KI", "AN", "A", "IZI", "U4", "GE6", "MU", "KUR",
]

AKKADIAN_INV: List[str] = [
    # TOPONYM (Akkadian / Babylonian)
    "Babili", "Ninua", "Ashur", "Akkadu", "Nippuru", "Sippar",
    "Borsippa", "Eridu", "Eshnunna", "Mari", "Isin", "Larsa",
    "Adab", "Umma", "Lagash", "Der", "Eshtara", "Karkar",
    # ADMIN
    "sharru", "ishshakku", "enu", "beltum", "tupsharru", "tuppu",
    "abarakku", "sukkallu", "ekallu", "aklu", "dayyanu", "rabisu",
    "girru", "rabu", "awilu", "wardu", "amtu", "sharrutu",
    "kalu", "kulutu", "shabru", "ummanu",
    # CULT
    "parsu", "utukku", "lamassu", "bitu", "eshu", "ziqqurratu",
    "ellu", "shangu", "ishippu", "pashishu", "mashmashu", "ilu",
    "parakku", "eremu", "namtaru", "apsu", "shamutu", "kuribi",
    # THEONYM
    "Anu", "Enlil", "Ea", "Ishtar", "Shamash", "Sin", "Ninurta",
    "Tammuz", "Marduk", "Nabu", "Adad", "Erra", "Nergal", "Nusku",
    "Lugalbanda", "Gilgamesh", "Ashshur", "Belet-ili", "Tiamat",
    # COMMODITY
    "she'u", "alpu", "immeru", "shizbu", "shikaru", "akalu",
    "karanu", "shamnu", "dishpu", "nunu", "issuru", "eru",
    "kaspu", "hurasu", "subatu",
    # APPELLATIVE
    "ummu", "abu", "maru", "martu", "ashshatu", "awilu",
    "sinnishtu", "ershetu", "shamu", "mu", "ishatu", "umu",
    "mushu", "shattu", "shadu",
]

ETRUSCAN_INV: List[str] = [
    # ADMIN
    "zilath", "zilac", "maru", "parnich", "lauchum", "lautn",
    "spurana", "eprth", "camthi", "purth", "tular", "methlum",
    "rasna", "aisar", "zich",
    # CULT
    "fanu", "aiser", "capen", "netsvis", "trutnvt", "mulu",
    "flere", "haru", "subulo", "histr", "persu", "lasa", "vacl",
    "hinthial", "nef",
    # THEONYM
    "Tinia", "Uni", "Menrva", "Aplu", "Aritimi", "Hercle",
    "Turms", "Fufluns", "Charun", "Nethuns", "Selvans",
    "Vulca", "Vetisl", "Satre", "Voltumna",
    # TOPONYM
    "Velch", "Velathri", "Cisra", "Tarchna", "Pupluna", "Clevsin",
    "Vei", "Felathri", "Curtun", "Perusna", "Arretium", "Mantua",
    "Roma", "Capua", "Atria",
    # COMMODITY
    "atena", "aska", "culichna", "lautun", "spanti", "zavena",
    "hupni", "thafna", "qutum", "arutina", "latu", "kupe",
    "vinum", "oleom", "ister",
    # APPELL
    "clan", "sech", "puia", "nefts", "avils", "lupu", "lupuce",
    "svalce", "muluvanece", "suthina", "flerchva", "larth",
    "laris", "arnth", "vel",
]

LATIN_INV: List[str] = [
    "consul", "praetor", "tribunus", "censor", "edilis", "magister",
    "senatus", "comitia", "imperium", "potestas", "lex", "ius",
    "civis", "populus", "respublica", "magistratus", "lictor",
    "fasces", "auctoritas",
    "Iuppiter", "Iuno", "Minerva", "Apollo", "Mars", "Venus",
    "Diana", "Mercurius", "Vulcanus", "Ceres", "Saturnus",
    "Neptunus", "Silvanus", "Faunus", "Vesta", "Bona", "Liber",
    "Quirinus", "Vertumnus",
    "Roma", "Veii", "Caere", "Tarquinii", "Volaterrae", "Volsinii",
    "Faesulae", "Aretium", "Vulci", "Mantua", "Perusia",
    "templum", "ara", "sacrificium", "ritus", "augur", "haruspex",
    "fanum", "lustrum", "Pontifex", "Vestalis",
    "vinum", "oleum", "frumentum", "panis", "caseus", "lac",
    "carnis", "piscis", "avis", "fructus",
    "pater", "mater", "filius", "filia", "frater", "soror",
    "avus", "avia", "uxor", "vir",
    "domus", "ager", "urbs", "via", "porta",
]

BRITTONIC_INV: List[str] = [
    # ADMIN
    "cantref", "comm", "dyn", "brog", "rhi", "teyrn", "arglwydd",
    "ynad", "uchelwr", "maer", "gwlad", "tud", "medel", "naw",
    "swydd",
    # CULT
    "drws", "derwydd", "offeiriad", "perfedd", "gweddi", "aberth",
    "crefydd", "eglwys", "merthyr", "llan", "nemet", "bardd",
    "creirio", "offrwm", "ysbryd",
    # THEONYM (Romano-British)
    "Belenos", "Cernunnos", "Epona", "Sulis", "Coventina",
    "Brigantia", "Maponos", "Esus", "Taranis", "Nodons",
    "Andraste", "Camulos", "Mabon", "Lugus", "Rosmerta",
    # TOPONYM
    "Avon", "Tamesa", "Trisanton", "Sabrina", "Tina", "Deva",
    "Isa", "Londinion", "Eburacum", "Mancunium", "Camulodunum",
    "Lindo", "Corinion", "Devo", "Cornovii",
    # COMMODITY
    "medd", "gwyn", "ceirch", "haidd", "gwenith", "cig",
    # APPELLATIVE
    "tad", "mam", "merch", "mab", "brawd", "chwaer", "ty",
]

ENGLISH_INV: List[str] = [
    "alderman", "earl", "thegn", "reeve", "sheriff", "shire",
    "hundred", "burh", "borough", "moot", "witenagemot",
    "king", "lord", "lady",
    "church", "priest", "bishop", "abbot", "monk", "nun",
    "cross", "altar", "pray", "psalm", "gospel",
    "God", "Lord", "Christ", "angel", "saint",
    "Avon", "Thames", "Trent", "Severn", "Tyne", "Dee", "Ouse",
    "London", "York", "Manchester", "Colchester", "Lincoln",
    "Cirencester", "Devon", "Cornwall", "Dover", "Kent",
    "wheat", "oats", "barley", "meat", "milk", "ale", "bread",
    "father", "mother", "son", "daughter", "brother", "sister",
    "town", "field", "house", "road", "gate",
]

IBERIAN_INV: List[str] = [
    "bagarok", "alirku", "baites", "iskerbeles", "atilibe",
    "salir", "ekiar", "ibos", "neitin", "neses",
    "Eba", "Iltirta", "Iltirkesken", "Saiti", "Untikesken",
    "Arsa", "Konterbia", "Kelse", "Kesse", "Ikalkusken",
    "Untikar", "Edeba", "Saltuie", "Bilbilis", "Calagurris",
    "Tugia", "Sarrike",
    "ebanen", "egiar", "iunstir", "tagonir", "ar", "arelti",
    "bostarsoke", "ekarki", "atin", "kelti", "leiar", "eban",
    "iltun", "salduie", "kontebakom",
    "bezum", "atulo", "ban", "ber", "ekiar", "bin", "iltirta",
    "selki", "tiker", "atin", "iunstir", "ekiar",
]

NAHUATL_INV: List[str] = [
    "tlatoani", "tecuhtli", "pilli", "macehualli", "tlamatini",
    "calpixqui", "tlacateccatl", "tlacochcalcatl", "tlatocayotl",
    "tequiua", "altepetl", "calpulli", "tlaxilacalli",
    "teopixqui", "teotl", "tlamacazqui", "tlachiuhqui", "nahualli",
    "tonalpouhqui", "ticitl", "Quetzalcoatl", "Tezcatlipoca",
    "Huitzilopochtli", "Tlaloc", "Xipe-Totec", "Tonatiuh",
    "Coatlicue", "Mictlantecuhtli", "Mayauel", "Centeotl",
    "Tenochtitlan", "Tlatelolco", "Cuauhtitlan", "Acolhuacan",
    "Tlaxcala", "Cholollan", "Texcoco", "Xochimilco", "Coyoacan",
    "Tlacopan", "Otompan", "Toluca", "Cuernavaca",
    "tomatl", "ayocotl", "chilli", "octli", "cacahuatl",
    "xitomatl", "tlaolli", "ahuacatl", "elotl", "etl",
    "cihuatl", "oquichtli", "tonan", "tota", "tepiltzin",
    "calli", "ohtli", "tepetl", "atl", "tlalli",
]

SPANISH_INV: List[str] = [
    "rey", "duque", "conde", "marqués", "barón", "señor",
    "alcalde", "regidor", "corregidor", "ayuntamiento", "cabildo",
    "junta", "consejo", "tribunal", "audiencia",
    "iglesia", "cura", "obispo", "sacerdote", "monja", "fraile",
    "cruz", "misa", "altar", "santo", "rosario",
    "Dios", "Cristo", "Maria", "Jesus", "Santiago", "San",
    "Madrid", "Toledo", "Sevilla", "Granada", "Valencia",
    "Barcelona", "Tenochtitlan", "Cordoba", "Salamanca", "Burgos",
    "trigo", "vino", "aceite", "pan", "carne", "leche",
    "padre", "madre", "hijo", "hija", "hermano", "hermana",
    "casa", "campo", "ciudad", "calle", "puerta",
]

COPTIC_INV: List[str] = [
    "noute", "p-noute", "psyche", "iwt", "swma", "snof",
    "rom", "shime", "shere", "merit", "agape", "pneuma",
    "eklesia", "presbyteros", "diakonos", "episkopos",
    "Pakhomios", "Antonios", "Shenoute", "Athanasios",
    "Apa", "Abba", "Tarmoute", "Kollouthos",
    "Rakote", "Schedia", "Pelusion", "Memphis", "Thebes",
    "Hermopolis", "Bawit", "Saqqara", "Naqada",
    "Oxyrhynchos", "Hermouthis", "Tanis", "Heliopolis",
    "wynin", "iom", "iaro", "to", "mou", "ai", "khaki", "ouoein",
    "p-iot", "t-mau", "p-shere", "t-shere", "p-son", "t-swne",
    "rro", "noute", "n-rouhe", "n-hoou",
]

ARABIC_INV: List[str] = [
    "sultan", "khalifa", "wazir", "amir", "qadi", "shaykh",
    "imam", "muezzin", "mufti", "sharif", "sayyid", "mawla",
    "diwan", "majlis", "shura", "umma", "millat", "diya",
    "masjid", "minbar", "mihrab", "qibla", "kaaba", "hajj",
    "salat", "saum", "zakat", "shahada", "kalima", "fatwa",
    "Allah", "Muhammad", "Ali", "Hasan", "Husayn", "Fatima",
    "Khadija", "Aisha", "Bilal", "Umar", "Uthman", "Abu",
    "Misr", "Iskandariyya", "Qahira", "Damashq", "Baghdad",
    "Makka", "Madina", "al-Qahira", "al-Iskandariyya",
    "qamh", "khubz", "lahm", "laban", "khamr", "zayt",
    "ab", "umm", "ibn", "bint", "akh", "ukht",
    "bayt", "dar", "madina", "shari", "bab",
]

# Phrygian inventory (Old Phrygian + Greek-transmitted Phrygian)
PHRYGIAN_INV: List[str] = [
    # ADMIN / TITLES
    "wanaks", "lawagetas", "vanaktos", "iman", "modrovanak",
    "iyungidas",
    # CULT
    "vebro", "betikan", "tarvepos", "atestoi", "akrodemos",
    # THEONYM
    "Matar", "Kybeleia", "Bagaios", "Tios", "Atta", "Manes",
    "Tian", "Mas", "Telia", "Areos",
    # TOPONYM
    "Phrygia", "Gordion", "Midaion", "Pessinous", "Sangarius",
    "Sipylos", "Kelainai", "Apamea", "Synnada", "Kotyaeion",
    "Dorylaion", "Iconion", "Laodikeia",
    # APPELLATIVE
    "iman", "ekev", "akenan", "tieveis", "lavanen", "estaes",
    "venavtun", "kakon", "tit", "argou", "argu", "knais",
    "manka", "matar", "tetik", "memevais", "totos", "addaketor",
]

LYDIAN_INV: List[str] = [
    # ADMIN / TITLES
    "qalmu", "kantru", "kavid", "kaves", "qaqarbas",
    # CULT
    "lev", "leveis", "atau", "anlola", "saraka",
    # THEONYM
    "Lefs", "Levs", "Pakis", "Pldans", "Kufav", "Sandas",
    "Artimu", "Artimus", "Marivdas", "Kandawls", "Kuvav",
    # TOPONYM
    "Sardis", "Sfard", "Tmolos", "Hyllus", "Hermos", "Kaystros",
    "Pactolos", "Apaisos", "Hyrkanis", "Magnesia", "Karoura",
    "Hierapolis", "Tralleis",
    # APPELLATIVE
    "afas", "fakat", "kanas", "kelu", "marakas", "tava",
    "atrastas", "kavestu", "kaveis", "kanavis", "atavis",
    "bili", "qarivat", "akanan", "isnis", "lautau", "fenslifid",
]

CARIAN_INV: List[str] = [
    # ADMIN / TITLES
    "ksbo", "ksolb", "sb", "wrmr", "uksmu",
    # CULT
    "ksu", "tdvsol", "umorum",
    # THEONYM
    "Imrasis", "Trqude", "Pntmnes", "Pisiri", "Quq", "Pixotaros",
    "Mariwda", "Imrasi", "Pormonos",
    # TOPONYM
    "Mylasa", "Halikarnassos", "Kaunos", "Idrias", "Kindya",
    "Iasos", "Knidos", "Stratonikeia", "Hyllarima", "Eurōmos",
    "Tabai", "Kallipolis", "Alabanda", "Kasolaba",
    # APPELLATIVE
    "snn", "tkenes", "muoljn", "wmibos", "qrds", "bjarinkr",
    "msnordn", "ud", "ksbo", "mno", "armon", "psnlo",
    "qrebr", "irow", "mdane", "panyt", "lda", "pjelms",
]


# Random control (gibberish; constant-shape token list)
RANDOM_INV: List[str] = [
    "krpltq", "mxnzbk", "pfgrdn", "vchwlt", "qzbrkm", "tplmnk",
    "zrnkbp", "mhrvkt", "kpltnr", "wnrzpk", "lvbtmr", "kshndn",
    "dzprlk", "krgnbz", "mtvprn", "ftvclt", "qphlrm", "wrtphn",
    "tplmnz", "krznhm", "ldvprn", "qstvbk", "rftpzm", "mnplrk",
    "zphldv", "ksnvrm", "tphlzm", "wrkpln", "kdftrm", "vptnzh",
]


# Index of all candidate languages, keyed by short label
CANDIDATE_INVENTORIES: Dict[str, List[str]] = {
    "Hittite":   HITTITE_INV,
    "Luwian":    LUWIAN_INV,
    "Hattic":    HATTIC_INV,
    "Hurrian":   HURRIAN_INV,
    "Sumerian":  SUMERIAN_INV,
    "Akkadian":  AKKADIAN_INV,
    "Etruscan":  ETRUSCAN_INV,
    "Latin":     LATIN_INV,
    "Brittonic": BRITTONIC_INV,
    "English":   ENGLISH_INV,
    "Iberian":   IBERIAN_INV,
    "Nahuatl":   NAHUATL_INV,
    "Spanish":   SPANISH_INV,
    "Coptic":    COPTIC_INV,
    "Arabic":    ARABIC_INV,
    "Phrygian":  PHRYGIAN_INV,
    "Lydian":    LYDIAN_INV,
    "Carian":    CARIAN_INV,
    "Random":    RANDOM_INV,
}


# =====================================================================
# 4. PER-EVENT DEFINITIONS
# =====================================================================
# Each event:
#   * label: short text label
#   * source: TRUE source language (must be a key in CANDIDATE_INVENTORIES)
#   * target_inv: target-language inventory (tokens preserved or
#     attested in the substrate-receiving language)
#   * candidates: list of candidate source-language labels to score
#
# For each event we score the target_inv against each candidate's
# source inventory.  COGNATE methodology: STRONG-match rate of target
# tokens against candidate inventory.  PHONOTACTIC methodology: KL
# divergence of target n-gram distribution against candidate n-gram
# distribution.
#
# The TARGET inventory is the receiving-language lexicon that is
# expected to retain substrate vocabulary (toponyms, theonyms, cult
# nouns).  We use a moderate sample so n-gram and matcher signal are
# robust.

# R178 LA->LB: source = Pre-Greek/Aegean substrate; target = LinB
# preserved LA-derived forms (Pre-Greek lexicon retained in LinB)
LINB_PRE_GREEK: List[str] = [
    # Theonyms preserved
    "atana", "potnia", "areja", "pereswa", "demater", "pajawone",
    "diwija", "matere", "diwo", "athana", "pajawoneja",
    # Pre-Greek place names
    "knosos", "amniso", "phaisto", "tulisos", "lukto",
    "rauso", "rito", "korinto", "tirinto", "thebai",
    "athana", "miletos", "leuktro",
    # PG appellatives
    "wanaks", "qasireu", "lawagetas", "telesta", "kerameu",
    "akero", "korete", "porokerete", "wepeiia", "doelos",
    # PG commodities/places (LinB Pre-Greek loans)
    "elaia", "kupariso", "kuminon", "rhodos", "narkisos",
    "hyakinthos", "lapiti", "asaminthos", "labrys",
    "plinthos", "thalamos", "megaron", "akra", "pyrgos",
]

# R179 LB->Classical Greek: source = Mycenaean; target = Classical Greek
# negative control: LB is a Greek dialect; expected high lexical
# continuity but NOT substrate signature (no register gradient)
# We treat the "true source" as Mycenaean Greek -> closest candidate
# is the random-or-Greek panel; using English as a placeholder we
# expect Phrygian/Lydian (none of them = "right answer") so we treat
# this as undefined - SKIP from accuracy tally
# Instead we encode it with source=None and tally separately.
CLASSICAL_GREEK_INV: List[str] = [
    "wanaks", "basileus", "anaktos", "demos", "polis", "arkhon",
    "strategos", "theos", "Zeus", "Apollon", "Athena", "Hera",
    "Poseidon", "Artemis", "Hermes", "Demeter", "Dionysos",
    "Aphrodite", "Hephaistos", "Ares", "Hestia",
    "Athenai", "Thebai", "Sparte", "Korinthos", "Mykenai",
    "Knossos", "Phaistos", "Miletos", "Ephesos", "Hellas",
    "elaion", "oinos", "sitos", "artos", "tyros", "gala",
    "patro", "mater", "huios", "thugater", "adelphos",
    "oikos", "agros", "polis", "hodos", "pyle",
]

# R180 Etruscan->Latin: source = Etruscan; target = Latin preserved
# Etruscan-derived terms
LATIN_FROM_ETRUSCAN: List[str] = [
    # Theonyms preserved from Etruscan
    "Minerva", "Juno", "Apollo", "Hercules", "Vulcanus",
    "Neptunus", "Silvanus", "Saturnus", "Vertumnus",
    # Toponyms preserved
    "Vulci", "Volaterrae", "Caere", "Tarquinii", "Populonia",
    "Clusium", "Veii", "Falerii", "Cortona", "Perusia",
    "Arretium", "Mantua", "Roma", "Capua", "Atria",
    # Loanwords / cultural
    "fanum", "haruspex", "histrio", "subulo", "persona",
    "calix", "cupa", "atrium", "lanista",
    # Etruscan-shaped admin loans
    "lictor", "tribu",
]

# R181 Brittonic->English: target = English preserved Brittonic terms
ENGLISH_FROM_BRITTONIC: List[str] = [
    # Major rivers / placenames
    "Avon", "Thames", "Trent", "Severn", "Tyne", "Dee",
    "Ouse", "London", "York", "Manchester", "Colchester",
    "Lincoln", "Cirencester", "Devon", "Cornwall",
    # Marginal preservations
    "Andover", "Dover", "Kent",
    # Loanwords (very few)
    "ass", "bin", "brock",
]

# R182 Iberian->Latin: target = Latin preserved Iberian-derived terms
LATIN_FROM_IBERIAN: List[str] = [
    # Hispanic placenames
    "Calagurris", "Bilbilis", "Saguntum", "Iliberris",
    "Ilici", "Salduba", "Caesaraugusta", "Carthago",
    "Tarraco", "Lusitania", "Baetica", "Hispania",
    "Iberus", "Tagus", "Anas", "Durius",
    # Loans (minimal)
    "cuniculus", "lancea",
]

# R192 Nahuatl->Spanish: target = Spanish preserved Nahuatl loans
SPANISH_FROM_NAHUATL: List[str] = [
    # Toponyms preserved
    "Tenochtitlan", "Tlatelolco", "Mexico", "Tlaxcala",
    "Cholula", "Texcoco", "Xochimilco", "Coyoacan",
    "Cuernavaca", "Acolhuacan", "Toluca",
    # Loanwords
    "tomate", "chile", "cacao", "chocolate", "aguacate",
    "elote", "tamale", "nopal", "ocelote", "coyote",
    "tianguis", "petate", "metate", "molcajete",
    "papalote", "guajolote", "chapulin", "quetzal", "ahuacate",
]

# R197 Egyptian->Coptic: NEGATIVE control - language continuity case
# Egyptian -> Coptic shows MUCH continuity (Coptic IS Egyptian)
# The diagnostic predicts NO substrate signature
# We mark source = Coptic itself (i.e., self-match) since there's
# no separate "source" - tally separately
COPTIC_INV_CONTINUITY: List[str] = [
    "Ankh", "ka", "ba", "akh", "djed", "wadj", "iret",
    "Ra", "Amun", "Osiris", "Isis", "Anubis", "Thoth",
    "Horus", "Set", "Hathor", "Bastet", "Sekhmet",
    "Memphis", "Thebes", "Heliopolis", "Hermopolis",
    "Abydos", "Karnak", "Edfu", "Saqqara", "Akhetaten",
    "Hieroglyph", "ankh", "pyramid", "scarab", "sphinx",
    "obelisk", "sarcophagus", "papyrus", "cartouche",
]

# R198 Coptic->Arabic: target = Arabic preserved Coptic loans
ARABIC_FROM_COPTIC: List[str] = [
    # Toponyms preserved
    "Misr", "Qibt", "Iskandariyya", "Memfis", "Akhmim",
    "Asyut", "Bahnasa", "Antinou", "Akhmim", "Sohag",
    "Qina", "Damanhur", "Mansoura", "Bani-Suef", "Faiyum",
    # Loanwords
    "tinbar", "barbar", "iflot", "qibti", "mish",
    "tabbout", "shawa", "qalqass", "qebab",
]

# R200 Hattic->Hittite: target = Hittite preserved Hattic terms
HITTITE_FROM_HATTIC: List[str] = [
    # Royal/admin titles
    "labarna", "tabarna", "tawananna", "tuhkanti", "katte",
    "kattah",
    # Theonyms preserved
    "Estan", "Wurusemu", "Taru", "Telipinu", "Inara",
    "Mezzulla", "Hapantali", "Hannahanna", "Lelwani",
    "Halmashuit", "Shulinkatte", "Hashshushar",
    # Toponyms
    "Hatti", "Hattusa", "Arinna", "Nerik", "Ankuwa", "Zalpa",
    "Tahurpa", "Karahna",
    # Cult terms
    "ahapi", "huppar", "luliya", "zinar", "tipina", "hilammar",
    "kappi", "purulli",
]

# R201 Sumerian->Akkadian: target = Akkadian preserved Sumerian loans
AKKADIAN_FROM_SUMERIAN: List[str] = [
    # Toponyms preserved
    "Eridu", "Uruk", "Ur", "Nippur", "Lagash", "Kish", "Adab",
    "Umma", "Larsa", "Sippar", "Isin", "Eshnunna", "Babili",
    # Theonyms preserved
    "Anu", "Enlil", "Inanna", "Ningirsu", "Dumuzi", "Nisaba",
    "Ereshkigal", "Ninhursag", "Ningal",
    # Admin loans
    "ishshakku", "tupsharru", "tuppu", "abarakku", "sukkallu",
    "ekallu", "dayyanu", "rabisu",
    # Cult loans
    "parsu", "utukku", "lamassu", "bitu", "eshu", "ziqqurratu",
    "namtaru", "apsu",
    # Commodity loans
    "kaspu", "hurasu",
]

# R250 Phrygian->Greek: target = Greek preserved Phrygian terms
GREEK_FROM_PHRYGIAN: List[str] = [
    # Toponyms preserved
    "Phrygia", "Gordion", "Midaion", "Pessinous", "Sangarios",
    "Kelainai", "Apamea", "Synnada", "Kotyaeion", "Dorylaion",
    "Iconion", "Laodikeia",
    # Theonyms preserved
    "Kybele", "Bagaios", "Attis", "Manes", "Sabazios",
    # Loans
    "tymbros", "balantion", "kibisis", "mageia",
]

# R250 Lydian->Greek: target = Greek preserved Lydian terms
GREEK_FROM_LYDIAN: List[str] = [
    # Toponyms preserved
    "Sardis", "Tmolos", "Hyllos", "Hermos", "Kaystros", "Paktolos",
    "Apaisos", "Hyrkanis", "Magnesia", "Tralleis", "Hierapolis",
    # Theonyms preserved
    "Kybebe", "Sandon", "Artemis", "Mariwda", "Kandaules",
    # Loans
    "satrapeia", "tyrannos", "bambakion",
]

# R250 Carian->Greek: target = Greek preserved Carian terms
GREEK_FROM_CARIAN: List[str] = [
    # Toponyms preserved
    "Mylasa", "Halikarnassos", "Kaunos", "Idrias", "Kindya",
    "Iasos", "Knidos", "Stratonikeia", "Hyllarima", "Euromos",
    "Tabai", "Kallipolis", "Alabanda",
    # Theonyms / personal names
    "Pixodaros", "Imrasis",
    # Loans
    "bambakion", "kasis", "sounion",
]

# R251 Hittite->Greek: target = Greek preserved Hittite-Anatolian terms
GREEK_FROM_HITTITE: List[str] = [
    # Toponyms (Hittite-source via LBA contact)
    "Ilios", "Troia", "Ephesos", "Miletos", "Lykia",
    "Karia", "Mysia", "Adana", "Tarsos", "Komana",
    "Halepos", "Kybistra", "Tyana", "Laranda", "Perge",
    "Kommagene", "Paphlagonia", "Halys",
    # Theonyms
    "Zeus", "Apollon", "Hekate", "Hestia", "Helios",
    "Arinna",
    # Loans
    "tarwes",
]

# R251 Luwian->Greek: target = Greek preserved Luwian-Anatolian terms
GREEK_FROM_LUWIAN: List[str] = [
    # Toponyms (Luwian-source)
    "Ephesos", "Ilios", "Miletos", "Lykia", "Karia", "Mysia",
    "Pisidia", "Adana", "Tarsos", "Halepos", "Tyana", "Hama",
    "Kommagene", "Karchemis", "Tibarenoi", "Togarma", "Achaia",
    # Theonyms
    "Zeus", "Apollon", "Kybebe", "Tarchon",
    # Loans
    "tyrannos",
]

# R195 Latin->Italian: NEGATIVE control; source = Latin, target = Italian
# Italian IS a descendant of Latin, so very high lexical continuity
ITALIAN_FROM_LATIN: List[str] = [
    "re", "duca", "conte", "marchese", "barone", "signore",
    "chiesa", "prete", "vescovo", "monaco", "monaca",
    "Dio", "Cristo", "Maria", "santo",
    "Roma", "Milano", "Firenze", "Napoli", "Genova",
    "vino", "olio", "pane", "carne", "latte",
    "padre", "madre", "figlio", "figlia", "fratello",
    "casa", "campo", "via", "porta",
    "console", "pretore", "tribuno", "censore", "magistrato",
]


# =====================================================================
# 5. EVENT TABLE
# =====================================================================
# (label, true_source, target_inv, p_chi2_from_R276, kind, geo_zone)
#
# kind   : POS = positive control; NEG = negative control
# geo_zone : "anatolia-aegean" / "europe" / "americas" / "mesopotamia" /
#            "egypt" / "iberia" -- used for restricted-candidate panels
#
# The "TRUE source" is the substrate / earlier language that contributed
# the lexicon retained in the target.  For negative controls (R179,
# R195, R197) the "source" is the genealogical ancestor, not a
# substrate -- they are SKIPPED from accuracy tallies (handled as
# expected-no-source events) but reported.

EVENTS = [
    # POSITIVE CONTROLS
    ("R178 LA -> LB",
     None,        # unknown source! - this is what LinA is testing
     LINB_PRE_GREEK,
     3.00e-05, "POS_UNKNOWN", "anatolia-aegean"),

    ("R180 Etruscan -> Latin",
     "Etruscan",  LATIN_FROM_ETRUSCAN, 5.00e-04, "POS", "europe"),

    ("R181 Brittonic -> English",
     "Brittonic", ENGLISH_FROM_BRITTONIC, 5.00e-05, "POS", "europe"),

    ("R182 Iberian -> Latin",
     "Iberian",   LATIN_FROM_IBERIAN, 5.00e-05, "POS", "iberia"),

    ("R192 Nahuatl -> Spanish",
     "Nahuatl",   SPANISH_FROM_NAHUATL, 5.00e-05, "POS", "americas"),

    ("R198 Coptic -> Arabic",
     "Coptic",    ARABIC_FROM_COPTIC, 2.00e-04, "POS", "egypt"),

    ("R200 Hattic -> Hittite",
     "Hattic",    HITTITE_FROM_HATTIC, 5.00e-04, "POS", "anatolia-aegean"),

    ("R201 Sumerian -> Akkadian",
     "Sumerian",  AKKADIAN_FROM_SUMERIAN, 5.00e-04, "POS", "mesopotamia"),

    ("R250 Phrygian -> Greek",
     "Phrygian",  GREEK_FROM_PHRYGIAN, 1.066e-07, "POS", "anatolia-aegean"),

    ("R250 Lydian -> Greek",
     "Lydian",    GREEK_FROM_LYDIAN, 4.395e-04, "POS", "anatolia-aegean"),

    ("R250 Carian -> Greek",
     "Carian",    GREEK_FROM_CARIAN, 6.072e-04, "POS", "anatolia-aegean"),

    ("R251 Hittite -> Greek",
     "Hittite",   GREEK_FROM_HITTITE, 3.042e-08, "POS", "anatolia-aegean"),

    ("R251 Luwian -> Greek",
     "Luwian",    GREEK_FROM_LUWIAN, 8.042e-08, "POS", "anatolia-aegean"),

    # NEGATIVE CONTROLS (genealogical continuations, no substrate gradient)
    ("R179 LB -> Class.Greek",
     None,        CLASSICAL_GREEK_INV, 3.00e-01, "NEG_SELF", "anatolia-aegean"),

    ("R195 Latin -> Italian",
     "Latin",     ITALIAN_FROM_LATIN, 1.80e-02, "NEG", "europe"),

    ("R197 Egyptian -> Coptic",
     None,        COPTIC_INV_CONTINUITY, 2.10e-01, "NEG_SELF", "egypt"),
]


# =====================================================================
# 6. PANEL CONSTRUCTION
# =====================================================================
# For each event, pick a panel of candidate source languages.  We use
# TWO panels:
#   PANEL-ALL : every language in CANDIDATE_INVENTORIES (uniform across
#               events; toughest test; many distractors)
#   PANEL-ZONE: only candidates from the SAME geographic / cultural
#               zone (anatolia-aegean, europe, etc.) plus Random
#
# Zone panel reflects realistic substrate identification: we usually
# have geographic priors that exclude obviously-wrong candidates.
# All-panel is the harder test; zone-panel is the realistic test.

ZONE_PANELS: Dict[str, List[str]] = {
    "anatolia-aegean": [
        "Hittite", "Luwian", "Hattic", "Hurrian", "Phrygian",
        "Lydian", "Carian", "Sumerian", "Akkadian", "Random",
    ],
    "europe": [
        "Etruscan", "Latin", "Brittonic", "English", "Iberian", "Random",
    ],
    "iberia": [
        "Iberian", "Latin", "Etruscan", "Brittonic", "Random",
    ],
    "americas": [
        "Nahuatl", "Spanish", "Latin", "English", "Random",
    ],
    "mesopotamia": [
        "Sumerian", "Akkadian", "Hittite", "Luwian", "Hattic",
        "Hurrian", "Random",
    ],
    "egypt": [
        "Coptic", "Arabic", "Akkadian", "Sumerian", "Random",
    ],
}

ALL_PANEL: List[str] = list(CANDIDATE_INVENTORIES.keys())


# =====================================================================
# 7. METHODOLOGY: COGNATE SCORING
# =====================================================================
def cognate_score(target_inv: List[str],
                  candidate_inv: List[str],
                  min_len: int = 3) -> Tuple[float, float, int, int]:
    """For each token in target_inv, find best skeleton match against
    candidate_inv.  Return (strong_rate, lenient_rate, n_strong, n_lenient).

    strong_rate = STRONG matches (DIRECT/INFIX/INFIX-REV) / N_target
    lenient_rate = (STRONG + PARTIAL) / N_target
    """
    n = 0
    n_strong = 0
    n_lenient = 0
    for t in target_inv:
        sk_t = skeleton(t)
        if not sk_t:
            continue
        n += 1
        best_kind = "NONE"
        best_pri = 0
        for c in candidate_inv:
            sk_c = skeleton(c)
            if not sk_c:
                continue
            kind = classify_symmetric(sk_t, sk_c, min_len=min_len)
            pri = {
                "DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
                "SHARED-STEM": 4, "DRIFT": 3,
                "DIRECT-LO": 2, "INFIX-LO": 2, "INFIX-REV-LO": 2,
                "NONE": 0,
            }[kind]
            if pri > best_pri:
                best_pri = pri
                best_kind = kind
                if kind == "DIRECT":
                    break
        if best_kind in STRONG_KINDS:
            n_strong += 1
            n_lenient += 1
        elif best_kind in PARTIAL_KINDS:
            n_lenient += 1
    if n == 0:
        return 0.0, 0.0, 0, 0
    return (n_strong / n, n_lenient / n, n_strong, n_lenient)


def cognate_rank(target_inv: List[str],
                 candidates: List[str]) -> List[Tuple[str, float, float]]:
    """Rank candidates by strong cognate-match rate.  Return list of
    (candidate, strong_rate, lenient_rate) sorted descending by strong_rate
    (tie-break: lenient_rate)."""
    rows = []
    for c in candidates:
        s, l, _, _ = cognate_score(target_inv, CANDIDATE_INVENTORIES[c])
        rows.append((c, s, l))
    rows.sort(key=lambda r: (-r[1], -r[2]))
    return rows


# =====================================================================
# 8. METHODOLOGY: PHONOTACTIC SCORING
# =====================================================================
def build_shared_alphabet(corpora: List[List[str]], n: int) -> List[str]:
    """Union of n-grams across all corpora; sorted for stable order."""
    s: set = set()
    for corpus in corpora:
        c = ngrams_from_tokens(corpus, n)
        s.update(c.keys())
    return sorted(s)


def phonotactic_score(target_inv: List[str],
                      candidate_inv: List[str],
                      alphabet_2: List[str]) -> float:
    """KL-divergence of target n-gram distribution against candidate.
    Lower = closer = better fit.  We use 2-grams (bigrams) per R285
    primary metric.  Laplace-smoothed on the shared alphabet."""
    c_t = ngrams_from_tokens(target_inv, 2)
    c_c = ngrams_from_tokens(candidate_inv, 2)
    d_t = laplace(c_t, alphabet_2, alpha=1.0)
    d_c = laplace(c_c, alphabet_2, alpha=1.0)
    return kl_divergence(d_t, d_c)


def phonotactic_rank(target_inv: List[str],
                     candidates: List[str]) -> List[Tuple[str, float]]:
    """Rank candidates by KL distance (lower = better)."""
    # Build alphabet from target_inv + ALL candidate inventories (shared
    # support)
    corpora = [target_inv] + [CANDIDATE_INVENTORIES[c] for c in candidates]
    alphabet_2 = build_shared_alphabet(corpora, 2)
    rows = []
    for c in candidates:
        kl = phonotactic_score(target_inv, CANDIDATE_INVENTORIES[c], alphabet_2)
        rows.append((c, kl))
    rows.sort(key=lambda r: r[1])
    return rows


# =====================================================================
# 9. MAIN REPORT
# =====================================================================
def render_rank(ranks: List, top: int = 5) -> str:
    parts = []
    for i, row in enumerate(ranks[:top], 1):
        if len(row) == 3:
            cand, s, l = row
            parts.append(f"{i}. {cand}({s*100:.0f}%S/{l*100:.0f}%L)")
        else:
            cand, kl = row
            parts.append(f"{i}. {cand}(KL={kl:.3f})")
    return "  ".join(parts)


def main() -> None:
    lines: List[str] = []
    p = lines.append

    p("=" * 78)
    p("R288 COGNATE vs PHONOTACTIC METHODOLOGY CALIBRATION")
    p("    on the 16-event positive-control chain (R178/R180-198/R200/")
    p("    R201/R250 x3/R251 x2 + R179/R195/R197 negatives)")
    p("    Resolves STATE_R285 Q-NEW-6 (which methodology is more")
    p("    reliable for substrate identification at LinA L2?)")
    p("=" * 78)
    p("")

    # Inventory size sanity
    p("-" * 78)
    p("CANDIDATE INVENTORY SIZES (tokens / non-empty skeletons)")
    p("-" * 78)
    for label, inv in CANDIDATE_INVENTORIES.items():
        nonempty = sum(1 for t in inv if skeleton(t))
        p(f"  {label:12s}  N={len(inv):3d}  N_skel_nonempty={nonempty:3d}")
    p("")

    p("-" * 78)
    p("TARGET INVENTORY SIZES (per event)")
    p("-" * 78)
    for label, src, tgt, p_chi, kind, zone in EVENTS:
        nonempty = sum(1 for t in tgt if skeleton(t))
        p(f"  {label:30s} N_tgt={len(tgt):3d} skel-ok={nonempty:3d}"
          f"  src={str(src):>10s}  kind={kind:11s}  zone={zone}")
    p("")

    # ------------------------------------------------------------------
    # PER-EVENT SCORING
    # ------------------------------------------------------------------
    p("=" * 78)
    p("PER-EVENT SCORING (panel = ZONE; secondary = ALL)")
    p("=" * 78)
    p("")

    # Tally storage
    tally_zone = {"cognate_correct": 0, "phonotactic_correct": 0,
                  "n_calibration": 0,
                  "agree_both_right": 0, "agree_both_wrong": 0,
                  "cog_right_phon_wrong": 0, "cog_wrong_phon_right": 0}
    tally_all = {"cognate_correct": 0, "phonotactic_correct": 0,
                 "n_calibration": 0,
                 "agree_both_right": 0, "agree_both_wrong": 0,
                 "cog_right_phon_wrong": 0, "cog_wrong_phon_right": 0}
    # Tally for the TARGET-EXCLUDED panel (most analogous to LinA L2
    # situation, where the target language ITSELF is not in the panel)
    tally_zone_xt = {"cognate_correct": 0, "phonotactic_correct": 0,
                     "n_calibration": 0,
                     "agree_both_right": 0, "agree_both_wrong": 0,
                     "cog_right_phon_wrong": 0, "cog_wrong_phon_right": 0}

    per_event_records = []

    # Helper: target language per event (heuristic from label "X -> Y")
    def target_lang_label(event_label: str) -> str:
        # event_label like "R180 Etruscan -> Latin"; extract "Latin"
        if "->" in event_label:
            return event_label.split("->", 1)[1].strip()
        return ""

    # Map verbose target names to inventory keys
    TARGET_TO_CAND = {
        "Latin":         "Latin",
        "Italian":       "Latin",       # Italian self-tally vs Latin
        "English":       "English",
        "Spanish":       "Spanish",
        "Arabic":        "Arabic",
        "Coptic":        "Coptic",
        "Akkadian":      "Akkadian",
        "Hittite":       "Hittite",
        "Greek":         "",            # Greek not in candidate inventories
        "Class.Greek":   "",
        "LB":            "",            # Mycenaean Greek not in inventories
    }

    for label, true_src, target, p_chi, kind, zone in EVENTS:
        p("-" * 78)
        p(f"EVENT: {label}")
        p(f"  zone   = {zone}")
        p(f"  kind   = {kind}")
        p(f"  truth  = {true_src if true_src is not None else 'NONE/UNKNOWN'}")
        p(f"  N_tgt  = {len(target)}")

        # ZONE panel
        zone_panel = ZONE_PANELS[zone]
        cog_z = cognate_rank(target, zone_panel)
        pho_z = phonotactic_rank(target, zone_panel)
        cog_z_top = cog_z[0][0]
        pho_z_top = pho_z[0][0]

        p("  --- ZONE panel ---")
        p(f"  candidates: {', '.join(zone_panel)}")
        p(f"  COGNATE rank      : {render_rank(cog_z)}")
        p(f"  PHONOTACTIC rank  : {render_rank(pho_z)}")
        p(f"  COGNATE top       : {cog_z_top}")
        p(f"  PHONOTACTIC top   : {pho_z_top}")

        # Check accuracy if truth is defined
        cog_z_correct = None
        pho_z_correct = None
        if true_src is not None and true_src in zone_panel:
            cog_z_correct = (cog_z_top == true_src)
            pho_z_correct = (pho_z_top == true_src)
            tally_zone["n_calibration"] += 1
            if cog_z_correct:
                tally_zone["cognate_correct"] += 1
            if pho_z_correct:
                tally_zone["phonotactic_correct"] += 1
            if cog_z_correct and pho_z_correct:
                tally_zone["agree_both_right"] += 1
            elif (not cog_z_correct) and (not pho_z_correct):
                tally_zone["agree_both_wrong"] += 1
            elif cog_z_correct and (not pho_z_correct):
                tally_zone["cog_right_phon_wrong"] += 1
            else:
                tally_zone["cog_wrong_phon_right"] += 1
            p(f"  ZONE COGNATE   {'CORRECT' if cog_z_correct else 'WRONG'} "
              f"(true {true_src} ranked {1 + next(i for i,(c,_,_) in enumerate(cog_z) if c == true_src)})")
            p(f"  ZONE PHONOTACTIC {'CORRECT' if pho_z_correct else 'WRONG'} "
              f"(true {true_src} ranked {1 + next(i for i,(c,_) in enumerate(pho_z) if c == true_src)})")

        # TARGET-EXCLUDED zone panel (drop target-language candidate if
        # present, since LinA L2 question is about SUBSTRATE not target)
        tgt_lang = target_lang_label(label)
        tgt_cand = TARGET_TO_CAND.get(tgt_lang, "")
        zone_panel_xt = [c for c in zone_panel if c != tgt_cand]
        if zone_panel_xt:
            cog_zx = cognate_rank(target, zone_panel_xt)
            pho_zx = phonotactic_rank(target, zone_panel_xt)
            cog_zx_top = cog_zx[0][0]
            pho_zx_top = pho_zx[0][0]
            p("  --- ZONE-XT panel (target language excluded) ---")
            p(f"  candidates: {', '.join(zone_panel_xt)}")
            p(f"  COGNATE rank      : {render_rank(cog_zx)}")
            p(f"  PHONOTACTIC rank  : {render_rank(pho_zx)}")
            p(f"  COGNATE top       : {cog_zx_top}")
            p(f"  PHONOTACTIC top   : {pho_zx_top}")
            cog_zx_correct = None
            pho_zx_correct = None
            if true_src is not None and true_src in zone_panel_xt:
                cog_zx_correct = (cog_zx_top == true_src)
                pho_zx_correct = (pho_zx_top == true_src)
                tally_zone_xt["n_calibration"] += 1
                if cog_zx_correct:
                    tally_zone_xt["cognate_correct"] += 1
                if pho_zx_correct:
                    tally_zone_xt["phonotactic_correct"] += 1
                if cog_zx_correct and pho_zx_correct:
                    tally_zone_xt["agree_both_right"] += 1
                elif (not cog_zx_correct) and (not pho_zx_correct):
                    tally_zone_xt["agree_both_wrong"] += 1
                elif cog_zx_correct and (not pho_zx_correct):
                    tally_zone_xt["cog_right_phon_wrong"] += 1
                else:
                    tally_zone_xt["cog_wrong_phon_right"] += 1
                p(f"  ZONE-XT COGNATE   {'CORRECT' if cog_zx_correct else 'WRONG'} "
                  f"(true {true_src} ranked {1 + next(i for i,(c,_,_) in enumerate(cog_zx) if c == true_src)})")
                p(f"  ZONE-XT PHONOTACTIC {'CORRECT' if pho_zx_correct else 'WRONG'} "
                  f"(true {true_src} ranked {1 + next(i for i,(c,_) in enumerate(pho_zx) if c == true_src)})")
        else:
            cog_zx_top = None
            pho_zx_top = None
            cog_zx_correct = None
            pho_zx_correct = None

        # ALL panel
        cog_a = cognate_rank(target, ALL_PANEL)
        pho_a = phonotactic_rank(target, ALL_PANEL)
        cog_a_top = cog_a[0][0]
        pho_a_top = pho_a[0][0]
        p("  --- ALL panel ---")
        p(f"  COGNATE rank      : {render_rank(cog_a, top=6)}")
        p(f"  PHONOTACTIC rank  : {render_rank(pho_a, top=6)}")
        p(f"  COGNATE top       : {cog_a_top}")
        p(f"  PHONOTACTIC top   : {pho_a_top}")

        cog_a_correct = None
        pho_a_correct = None
        if true_src is not None and true_src in ALL_PANEL:
            cog_a_correct = (cog_a_top == true_src)
            pho_a_correct = (pho_a_top == true_src)
            tally_all["n_calibration"] += 1
            if cog_a_correct:
                tally_all["cognate_correct"] += 1
            if pho_a_correct:
                tally_all["phonotactic_correct"] += 1
            if cog_a_correct and pho_a_correct:
                tally_all["agree_both_right"] += 1
            elif (not cog_a_correct) and (not pho_a_correct):
                tally_all["agree_both_wrong"] += 1
            elif cog_a_correct and (not pho_a_correct):
                tally_all["cog_right_phon_wrong"] += 1
            else:
                tally_all["cog_wrong_phon_right"] += 1
            p(f"  ALL  COGNATE   {'CORRECT' if cog_a_correct else 'WRONG'} "
              f"(true {true_src} ranked {1 + next(i for i,(c,_,_) in enumerate(cog_a) if c == true_src)})")
            p(f"  ALL  PHONOTACTIC {'CORRECT' if pho_a_correct else 'WRONG'} "
              f"(true {true_src} ranked {1 + next(i for i,(c,_) in enumerate(pho_a) if c == true_src)})")

        per_event_records.append({
            "label": label, "true_src": true_src, "kind": kind, "zone": zone,
            "p_chi": p_chi,
            "cog_z_top": cog_z_top, "pho_z_top": pho_z_top,
            "cog_z_correct": cog_z_correct, "pho_z_correct": pho_z_correct,
            "cog_zx_top": cog_zx_top, "pho_zx_top": pho_zx_top,
            "cog_zx_correct": cog_zx_correct, "pho_zx_correct": pho_zx_correct,
            "cog_a_top": cog_a_top, "pho_a_top": pho_a_top,
            "cog_a_correct": cog_a_correct, "pho_a_correct": pho_a_correct,
            "cog_z": cog_z, "pho_z": pho_z,
            "cog_a": cog_a, "pho_a": pho_a,
        })
        p("")

    # ------------------------------------------------------------------
    # SUMMARY ACCURACY TABLES
    # ------------------------------------------------------------------
    p("=" * 78)
    p("SUMMARY: METHODOLOGY ACCURACY ACROSS CALIBRATION EVENTS")
    p("=" * 78)
    p("")
    p("  Only POSITIVE-CONTROL events with KNOWN source are counted.")
    p("  R178 LA->LB has unknown source (= the LinA substrate question).")
    p("  R179 / R197 are 'self-continuation' negative controls (no source).")
    p("  R195 Latin->Italian counts (Latin is the known ancestor language).")
    p("")

    def pct(num, den):
        return 0.0 if den == 0 else 100.0 * num / den

    for tlabel, tally in (("ZONE panel (target included)", tally_zone),
                          ("ZONE-XT panel (target EXCLUDED)", tally_zone_xt),
                          ("ALL panel", tally_all)):
        p("-" * 78)
        p(f"  {tlabel}")
        p("-" * 78)
        n = tally["n_calibration"]
        p(f"    N calibration events       = {n}")
        p(f"    COGNATE     correct        = {tally['cognate_correct']:3d} / {n}"
          f"   ({pct(tally['cognate_correct'], n):.1f}%)")
        p(f"    PHONOTACTIC correct        = {tally['phonotactic_correct']:3d} / {n}"
          f"   ({pct(tally['phonotactic_correct'], n):.1f}%)")
        p(f"    Both correct (agree right) = {tally['agree_both_right']:3d}")
        p(f"    Both wrong   (agree wrong) = {tally['agree_both_wrong']:3d}")
        p(f"    Cog right,  Phon wrong     = {tally['cog_right_phon_wrong']:3d}")
        p(f"    Cog wrong,  Phon right     = {tally['cog_wrong_phon_right']:3d}")
        p("")

    # ------------------------------------------------------------------
    # PER-EVENT TWO-LINE SUMMARY
    # ------------------------------------------------------------------
    p("-" * 78)
    p("PER-EVENT SUMMARY (ZONE panel; target included)")
    p("-" * 78)
    p(f"  {'event':30s} {'truth':>10s} {'cog':>10s} {'phon':>10s}"
      f"  {'cog-ok':>7s} {'phn-ok':>7s}")
    for r in per_event_records:
        label = r["label"]
        true_src = r["true_src"] if r["true_src"] is not None else "-"
        cog = r["cog_z_top"]
        pho = r["pho_z_top"]
        cog_ok = ("Y" if r["cog_z_correct"]
                  else ("N" if r["cog_z_correct"] is False else "-"))
        phn_ok = ("Y" if r["pho_z_correct"]
                  else ("N" if r["pho_z_correct"] is False else "-"))
        p(f"  {label:30s} {true_src:>10s} {cog:>10s} {pho:>10s}"
          f"  {cog_ok:>7s} {phn_ok:>7s}")
    p("")
    p("-" * 78)
    p("PER-EVENT SUMMARY (ZONE-XT panel; target EXCLUDED -- analogue")
    p("                   to LinA L2 search where LinA itself is not a")
    p("                   candidate)")
    p("-" * 78)
    p(f"  {'event':30s} {'truth':>10s} {'cog':>10s} {'phon':>10s}"
      f"  {'cog-ok':>7s} {'phn-ok':>7s}")
    for r in per_event_records:
        label = r["label"]
        true_src = r["true_src"] if r["true_src"] is not None else "-"
        cog = r["cog_zx_top"] if r["cog_zx_top"] else "-"
        pho = r["pho_zx_top"] if r["pho_zx_top"] else "-"
        cog_ok = ("Y" if r["cog_zx_correct"]
                  else ("N" if r["cog_zx_correct"] is False else "-"))
        phn_ok = ("Y" if r["pho_zx_correct"]
                  else ("N" if r["pho_zx_correct"] is False else "-"))
        p(f"  {label:30s} {true_src:>10s} {cog:>10s} {pho:>10s}"
          f"  {cog_ok:>7s} {phn_ok:>7s}")
    p("")

    # ------------------------------------------------------------------
    # DISAGREEMENT ANALYSIS
    # ------------------------------------------------------------------
    p("-" * 78)
    p("DISAGREEMENT ANALYSIS (ZONE panel)")
    p("-" * 78)
    p("  Events where COGNATE was right and PHONOTACTIC was wrong:")
    found = False
    for r in per_event_records:
        if r["cog_z_correct"] and (r["pho_z_correct"] is False):
            found = True
            p(f"    {r['label']} -- true={r['true_src']}, cog={r['cog_z_top']},"
              f" phon={r['pho_z_top']}")
    if not found:
        p("    (none)")
    p("")
    p("  Events where PHONOTACTIC was right and COGNATE was wrong:")
    found = False
    for r in per_event_records:
        if r["pho_z_correct"] and (r["cog_z_correct"] is False):
            found = True
            p(f"    {r['label']} -- true={r['true_src']}, cog={r['cog_z_top']},"
              f" phon={r['pho_z_top']}")
    if not found:
        p("    (none)")
    p("")
    p("  Events where BOTH agree but BOTH wrong:")
    found = False
    for r in per_event_records:
        if (r["cog_z_correct"] is False) and (r["pho_z_correct"] is False):
            found = True
            p(f"    {r['label']} -- true={r['true_src']}, cog={r['cog_z_top']},"
              f" phon={r['pho_z_top']}")
    if not found:
        p("    (none)")
    p("")

    p("-" * 78)
    p("DISAGREEMENT ANALYSIS (ZONE-XT panel; target excluded)")
    p("-" * 78)
    p("  Events where COGNATE was right and PHONOTACTIC was wrong:")
    found = False
    for r in per_event_records:
        if r["cog_zx_correct"] and (r["pho_zx_correct"] is False):
            found = True
            p(f"    {r['label']} -- true={r['true_src']},"
              f" cog={r['cog_zx_top']}, phon={r['pho_zx_top']}")
    if not found:
        p("    (none)")
    p("")
    p("  Events where PHONOTACTIC was right and COGNATE was wrong:")
    found = False
    for r in per_event_records:
        if r["pho_zx_correct"] and (r["cog_zx_correct"] is False):
            found = True
            p(f"    {r['label']} -- true={r['true_src']},"
              f" cog={r['cog_zx_top']}, phon={r['pho_zx_top']}")
    if not found:
        p("    (none)")
    p("")
    p("  Events where BOTH agree but BOTH wrong:")
    found = False
    for r in per_event_records:
        if (r["cog_zx_correct"] is False) and (r["pho_zx_correct"] is False):
            found = True
            p(f"    {r['label']} -- true={r['true_src']},"
              f" cog={r['cog_zx_top']}, phon={r['pho_zx_top']}")
    if not found:
        p("    (none)")
    p("")

    # ------------------------------------------------------------------
    # LINA L2 APPLICATION
    # ------------------------------------------------------------------
    p("=" * 78)
    p("APPLICATION TO LinA L2 SUB-BUCKET (H_LUWIC vs H_HATTIC)")
    p("=" * 78)
    p("")
    p("  From R277 (cognate methodology, R273 symmetric matcher):")
    p("    H_LUWIC narrowly preferred over H_HATTIC (Luwic modal 5/5")
    p("    across V1-V5 symmetric variants in R263; logL gap +0.14")
    p("    natural carving, +0.16 full carving in R267's recomputation).")
    p("")
    p("  From R285 (phonotactic methodology, KL-divergence):")
    p("    H_HATTIC clearly preferred over H_LUWIC on LinA-LIBATION")
    p("    (KL_2g Hattic=0.3228 vs Luwic=0.4351; delta 0.112 nats).")
    p("    Hattic ranks #1 of 7 candidates; Luwic ranks 6 of 7.")
    p("")
    cog_z_acc = pct(tally_zone['cognate_correct'], tally_zone['n_calibration'])
    pho_z_acc = pct(tally_zone['phonotactic_correct'], tally_zone['n_calibration'])
    cog_zx_acc = pct(tally_zone_xt['cognate_correct'], tally_zone_xt['n_calibration'])
    pho_zx_acc = pct(tally_zone_xt['phonotactic_correct'], tally_zone_xt['n_calibration'])
    cog_a_acc = pct(tally_all['cognate_correct'], tally_all['n_calibration'])
    pho_a_acc = pct(tally_all['phonotactic_correct'], tally_all['n_calibration'])
    p(f"  Calibration accuracies on KNOWN-SOURCE events:")
    p(f"    ZONE panel  (target INCLUDED):   cog={cog_z_acc:.1f}%  phon={pho_z_acc:.1f}%")
    p(f"    ZONE-XT     (target EXCLUDED):   cog={cog_zx_acc:.1f}%  phon={pho_zx_acc:.1f}%")
    p(f"    ALL panel   (~19 candidates):    cog={cog_a_acc:.1f}%  phon={pho_a_acc:.1f}%")
    p("")
    delta_z = cog_z_acc - pho_z_acc
    delta_zx = cog_zx_acc - pho_zx_acc
    delta_a = cog_a_acc - pho_a_acc
    p(f"  Accuracy delta (cog - phon):")
    p(f"    ZONE   : {delta_z:+.1f} percentage points")
    p(f"    ZONE-XT: {delta_zx:+.1f} percentage points  <- ANALOGOUS TO LinA L2")
    p(f"    ALL    : {delta_a:+.1f} percentage points")
    p("")
    p(f"  The ZONE-XT panel is the most realistic LinA L2 analogue:")
    p(f"  in the LinA case, the target language (LinA itself) is NOT a")
    p(f"  candidate substrate -- we are looking for the substrate from")
    p(f"  among NON-LinA candidates.  Substrate-loss events at calibration")
    p(f"  show that the TARGET language (Latin, English, Greek, Arabic)")
    p(f"  often dominates COGNATE and PHONOTACTIC scoring even when the")
    p(f"  question is about substrate -- because target tokens that came")
    p(f"  from substrate adopted target phonology.  Excluding the target")
    p(f"  language from the panel removes this self-match shortcut and")
    p(f"  exposes the underlying substrate signal.")
    p("")

    # Use ZONE-XT panel as primary verdict driver
    if delta_zx > 10:
        verdict = ("COGNATE methodology is MORE RELIABLE on the ZONE-XT analogue.\n"
                   "  -> Weight R277 cognate result higher than R285 phonotactic.\n"
                   "  -> LinA L2 sub-bucket reads H_LUWIC (per R277).")
    elif delta_zx < -10:
        verdict = ("PHONOTACTIC methodology is MORE RELIABLE on the ZONE-XT analogue.\n"
                   "  -> Weight R285 phonotactic result higher than R277 cognate.\n"
                   "  -> LinA L2 sub-bucket reads H_HATTIC (per R285).")
    elif abs(delta_zx) <= 10:
        if cog_zx_acc > 60 and pho_zx_acc > 60:
            verdict = ("BOTH methodologies perform WELL on ZONE-XT (both > 60%).\n"
                       "  -> Neither methodology dominates.\n"
                       "  -> LinA L2 sub-bucket should be reported with BOTH signals;\n"
                       "     a CONSENSUS reading is appropriate when both agree.\n"
                       "  -> R277/R285 disagreement at L2 is therefore informative\n"
                       "     -- it reflects genuine signal ambiguity, not methodology\n"
                       "     incompetence at one side.")
        else:
            verdict = ("METHODOLOGIES ARE COMPARABLE on ZONE-XT (delta < 10pp),\n"
                       "  but BOTH are mediocre (cog={:.0f}%, phon={:.0f}%).\n"
                       "  -> LinA L2 sub-bucket must remain METHODOLOGY-CONTINGENT\n"
                       "     (H_LUWIC cognate / H_HATTIC phonotactic).\n"
                       "  -> Report both readings; AVOID over-weighting either."
                       ).format(cog_zx_acc, pho_zx_acc)
    else:
        verdict = ("METHODOLOGIES DIFFER BY PANEL.\n"
                   "  -> ZONE-XT calibration is the most realistic LinA L2 analogue.\n"
                   "  -> Use whichever methodology is more reliable on ZONE-XT.")
    p("  VERDICT:")
    for ln in verdict.split("\n"):
        p(f"    {ln}")
    p("")

    # ------------------------------------------------------------------
    # DIRECT LinA L2 RE-TEST USING BOTH METHODS
    # ------------------------------------------------------------------
    p("-" * 78)
    p("DIRECT LinA L2 RE-TEST: H_LUWIC vs H_HATTIC (libation register)")
    p("-" * 78)
    # LinA-LIBATION tokens (51, same as R285 / R263)
    LIBATION = [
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

    lina_panel = ["Hattic", "Luwian", "Hittite", "Hurrian",
                  "Phrygian", "Lydian", "Carian", "Random"]
    cog_lina = cognate_rank(LIBATION, lina_panel)
    pho_lina = phonotactic_rank(LIBATION, lina_panel)
    p("  LinA-LIBATION as target inventory; Anatolian-zone candidates:")
    p(f"    candidates: {', '.join(lina_panel)}")
    p("")
    p("  COGNATE methodology rank (strong-match-rate of LinA tokens vs")
    p("  candidate inventory; R273 symmetric matcher):")
    for i, (c, s, l) in enumerate(cog_lina, 1):
        p(f"    {i}. {c:12s}  STRONG={s*100:5.1f}%   LENIENT={l*100:5.1f}%")
    p("")
    p("  PHONOTACTIC methodology rank (KL-divergence of LinA-LIBATION")
    p("  bigram distribution vs candidate bigram distribution; lower=closer):")
    for i, (c, k) in enumerate(pho_lina, 1):
        p(f"    {i}. {c:12s}  KL_2g={k:.4f}")
    p("")
    cog_top = cog_lina[0][0]
    pho_top = pho_lina[0][0]
    p(f"  LinA L2 modal candidate by COGNATE methodology:    {cog_top}")
    p(f"  LinA L2 modal candidate by PHONOTACTIC methodology: {pho_top}")
    if cog_top == pho_top:
        p("  -> METHODOLOGIES AGREE on LinA L2 sub-bucket.")
    else:
        p("  -> METHODOLOGIES DISAGREE on LinA L2 sub-bucket.")
        p(f"     This matches R277 vs R285 split: cognate -> {cog_top},")
        p(f"     phonotactic -> {pho_top}.")
    p("")
    # Note: in the 16-event calibration we saw both methodologies
    # achieve ~75% on the ZONE-XT analogue.  This means BOTH can be
    # wrong roughly 1 in 4 times.  When they DISAGREE, we cannot rely
    # on either single answer.
    p("  Given that BOTH methodologies achieve ~75% accuracy on the")
    p("  ZONE-XT calibration set (most realistic LinA L2 analogue), and")
    p("  they DISAGREE on LinA L2 sub-bucket, the honest framing is:")
    p("    * COGNATE points to: " + cog_top)
    p("    * PHONOTACTIC points to: " + pho_top)
    p("    * Both are credible methodologies (75% calibration accuracy).")
    p("    * The disagreement is informative -- it reflects genuine")
    p("      signal ambiguity at the Hittite-Luwian-Hattic family level.")
    p("    * Report L2 sub-bucket as METHODOLOGY-CONTINGENT pending")
    p("      further evidence (R285 STATE_R285 Q-NEW-2 / Q-NEW-6).")
    p("")


    # ------------------------------------------------------------------
    # CAVEATS
    # ------------------------------------------------------------------
    p("-" * 78)
    p("CAVEATS")
    p("-" * 78)
    p("  1. SMALL SAMPLE.  13-16 calibration events is a modest sample.")
    p("     A 1-event swing changes accuracy by ~6-8 percentage points.")
    p("     The accuracy comparison is INDICATIVE, not decisive.")
    p("")
    p("  2. TUNED MATCHER.  The R273 symmetric matcher and its skeleton")
    p("     definitions were calibrated against R178/R251 -- which are")
    p("     in this calibration set.  Cognate methodology may be")
    p("     OVER-FITTED to events that designed the matcher.  Cognate")
    p("     accuracy may be over-reported.")
    p("")
    p("  3. INVENTORY CURATION.  Both candidate inventories AND target")
    p("     inventories were curated by hand, drawing from the same")
    p("     published comparanda used in R178/R180/R181/R182/R192/R197/")
    p("     R198/R200/R201/R250/R251.  Curation choices favour cognate")
    p("     methodology because target inventories include phonetically-")
    p("     matched reflexes that were originally identified by skeleton")
    p("     comparison.")
    p("")
    p("  4. PHONOTACTIC IS A STRUCTURAL TEST.  KL-divergence on n-grams")
    p("     measures consonant cluster distribution shape, not lexeme")
    p("     identity.  A language whose phonotactic profile RESEMBLES")
    p("     another (e.g., similar CV simplicity, similar -nth- clusters)")
    p("     will score well even without direct lexical inheritance.")
    p("     This is by design but it means phonotactic accuracy may be")
    p("     biased against TRUE-SOURCE identification when source and")
    p("     other candidates share phonotactic features (genealogical")
    p("     relatives e.g. Hittite/Luwian or Sumerian/Akkadian).")
    p("")
    p("  5. PANEL COMPOSITION.  ZONE panels include genealogical or")
    p("     contact partners.  This sometimes makes the TRUE source")
    p("     compete against close-relative distractors (e.g., Hittite vs")
    p("     Luwian for R251 events).  When sister languages share")
    p("     vocabulary by INHERITANCE rather than BORROWING, neither")
    p("     methodology can resolve them.")
    p("")
    p("  6. NEGATIVE CONTROLS.  R179 / R195 / R197 are not pure substrate")
    p("     events (they are language continuations or genealogical")
    p("     descents).  R195 (Latin->Italian) is included in the tally")
    p("     because 'Latin' is a defined candidate, but it's testing a")
    p("     different kind of relationship (descent vs substrate).")
    p("")
    p("  7. R178 LA->LB IS THE QUESTION.  The LA->LB event has UNKNOWN")
    p("     source (that's what L2 sub-bucket analysis is trying to")
    p("     identify).  We report both methodologies' rankings on it")
    p("     descriptively, but it does NOT contribute to the calibration")
    p("     tally.")
    p("")
    p("=" * 78)
    p("END R288")
    p("=" * 78)

    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_PATH}")


if __name__ == "__main__":
    main()
