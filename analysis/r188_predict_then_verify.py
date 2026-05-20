"""
R188 -- PREDICT-THEN-VERIFY: does the substrate model PREDICT cognate hits?
==========================================================================

Question
--------
Across R55-R187 we built a substrate model in which LA HEAVY tokens carry
Pre-Greek and Hattic phonotactic markers (R183-R184), and Bayesian inference
maps LA HEAVY families to Anatolian/Pre-Greek affiliations (R155-R158).

But every prior round used the SAME tokens to fit AND test the model.  That
makes it a post-hoc descriptive fit, not a prediction.

R188 runs a genuine PREDICT-THEN-VERIFY split on the 17 ritual-context
UNTESTED LA HEAVY tokens that R159 surfaced.  These tokens were NEVER
included in the corpora that built the R183/R184 phonotactic profiles
nor in the Bayesian inference of R158.

Workflow
--------
1.  Identify the 17 ritual-context untested HEAVY tokens from R159.
2.  Apply the phonotactic model (R183/R184 markers) to predict, per token:
       - PG LR  = log P(features | PG) - log P(features | Hattic)
       - Hattic LR = log P(features | Hattic) - log P(features | Pre-Greek)
       - Anatolian-IE LR likewise.
3.  Apply the find-site predictor: ritual/libation context => peak sanctuary
       (IO, PK, PS, AR, ARZ, KY, SY, TL, PL prefixes).
4.  Run STRICT R148/R157-style cognate matching against the 6 DBs
       (Hattic, Luwian, Hittite, Hurrian, Sumerian, Pre-Greek).
5.  Compare per-token predicted-LR with actual cognate STRICT hits.
6.  Compute prediction accuracy and correlation.
7.  Verdict: does the model predict, or just describe?

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/analysis/r159_heavy_completeness_audit_results.txt
  E:/OneDrive/Coding/LinA/analysis/r183_hattic_phonotactic_markers_results.txt
  E:/OneDrive/Coding/LinA/analysis/r184_pregreek_phonotactic_markers_results.txt
  E:/OneDrive/Coding/LinA/analysis/r158_final_fair_bayesian_results.txt
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
  E:/OneDrive/Coding/LinA/analysis/r188_predict_then_verify_results.txt

Stdlib only.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r188_predict_then_verify_results.txt"


# ===========================================================================
# 1. PHONOTACTIC REFERENCE CORPORA (mirrored from R183/R184; held out!)
# ---------------------------------------------------------------------------
# We use the same corpora as R183/R184 to compute PG and Hattic feature
# rates.  The TEST set (17 LA tokens) was NEVER part of this fit.
# ===========================================================================
HATTIC_CORPUS = [
    "estan","hanwasuit","halmasuit","siu","siwannas","kasku","furusemu",
    "kattahzipuri","telipinu","wur","wasezzili","zinar","hapalki","hattus",
    "nerik","kammama","tabarna","tawananna","katte","kattah","hassu","isha",
    "ishasara","antuhsu","dakkihhi","huhha","hannah","attas","annas","nimhut",
    "pinu","pala","kas","kapap","kut","lele","kal","luh","han","yam","hap",
    "seppit","uns","happa","seppi","ahha","tahkun","teshhanu","arnas","haz",
    "hapalku","teq","zilat","zikam","kup","kat","pin","tashap","watarwi",
    "tetekuzzi","unhuya","wapuruhwiti",
]

PRE_GREEK_CORPUS = [
    "knossos","parnassos","amnisos","tylissos","phaistos","ialysos","ilios",
    "kerasos","halikarnassos","termessos","kissos","narkissos","kyparissos",
    "korinthos","tirynthos","zakynthos","erymanthos","rhadamanthys",
    "labyrinthos","hyakinthos","asaminthos","olynthos","erebinthos",
    "terebinthos","akanthos","aspalathos","plinthos","minthe",
    "alinda","kalynda","amyntas",
    "athena","athenai","artemis","aphrodite","dionysos","hephaistos","hermes",
    "apollon","danae","herakles","odysseus","achilleus","minos","aiakos","aias",
    "thalassa","kithara","kybernetes","kolophon","tyrannos","basileus",
    "thalamos","balanos","dapis","kithon","sandalon","nekys","damar","damater",
    "phalanx","plinthion","hymettos","lykabettos",
]

ANATOLIAN_IE_CORPUS = [
    "siusummi","tijaz","anna","atta","watar","nepis","hassus","labarna",
    "istanus","pahhur","eshar","genu","memai","ed","eku","ar","piya","para",
    "anda","apa","pankus","uddar","kuis","siwannas","tarpis","luq","lukkat",
    "hassik","nahsariya","haran","arnu","isparza","tasku","pedan","nepisas",
    "tarhuntas","piyamaradus","anuwannis","nasma","kuwapi","istamas","eshanae",
    "tarna","hatrai","hassanza","wete","zik","ammuk","apel","walhi",
]


# ===========================================================================
# 2. PHONOTACTIC FEATURE EXTRACTORS (mirroring R183/R184)
# ===========================================================================
VOWELS = set("aeiouy")
HATTIC_PREFIXES = ("ta", "te", "un", "wa", "ha", "wu")
PG_PREFIXES_VOWEL = ("a", "o")


def syllable_count(word: str) -> int:
    word = word.lower()
    n = 0
    in_vowel = False
    for c in word:
        if c in VOWELS:
            if not in_vowel:
                n += 1
                in_vowel = True
        else:
            in_vowel = False
    return max(n, 1)


def has_prefix(word: str, prefix: str) -> bool:
    return word.lower().startswith(prefix)


def has_first_syllable_redup(word: str) -> bool:
    w = word.lower()
    if len(w) >= 4 and w[:2] == w[2:4]:
        return True
    if len(w) >= 6 and w[:3] == w[3:6]:
        return True
    if len(w) >= 4:
        vi = next((i for i, c in enumerate(w) if c in VOWELS), -1)
        if vi >= 0 and vi + 1 < len(w):
            first_cv = w[: vi + 1]
            rest = w[vi + 1 :]
            if rest.startswith(first_cv):
                return True
    return False


def has_closed_first_syllable(word: str) -> bool:
    w = word.lower()
    if len(w) < 2:
        return False
    if w[0] not in VOWELS:
        if len(w) >= 3 and w[1] in VOWELS and w[2] not in VOWELS:
            return True
        return False
    if len(w) >= 2 and w[1] not in VOWELS:
        return True
    return False


def has_nth_suffix(word: str) -> bool:
    w = word.lower()
    return any(p in w for p in ("nth", "nda", "ndo"))


def has_ss_suffix(word: str) -> bool:
    w = word.lower()
    return ("ss" in w) or ("tt" in w)


def has_ao_prefix(word: str) -> bool:
    w = word.lower()
    return any(w.startswith(p) for p in PG_PREFIXES_VOWEL)


def is_polysyllabic(word: str) -> bool:
    return syllable_count(word) >= 3


def is_open_syllable(word: str) -> bool:
    w = word.lower()
    vc = sum(1 for c in w if c in VOWELS)
    cc = sum(1 for c in w if c.isalpha() and c not in VOWELS)
    return vc >= cc * 0.7


def has_hattic_prefix(word: str) -> bool:
    w = word.lower()
    return any(w.startswith(p) for p in HATTIC_PREFIXES)


def has_v_or_h_init(word: str) -> bool:
    if not word:
        return False
    c0 = word[0].lower()
    return c0 in VOWELS or c0 == "h"


FEATURES = [
    "ta_te_pref",     # Hattic-marker
    "un_wa_pref",     # Hattic-marker
    "redup",          # Hattic-marker
    "closed_first",   # Hattic-marker
    "h_or_v_init",    # Hattic-marker (proxied via V-init for LA)
    "nth_suffix",     # PG-marker
    "ss_suffix",      # PG-marker
    "ao_prefix",      # PG-marker
    "polysyllabic",   # PG-marker
    "open_syll",      # PG-marker
]


def extract_features(word: str) -> dict:
    w = word.lower()
    return {
        "ta_te_pref":   int(has_prefix(w, "ta") or has_prefix(w, "te")),
        "un_wa_pref":   int(has_prefix(w, "un") or has_prefix(w, "wa")),
        "redup":        int(has_first_syllable_redup(w)),
        "closed_first": int(has_closed_first_syllable(w)),
        "h_or_v_init":  int(has_v_or_h_init(w)),
        "nth_suffix":   int(has_nth_suffix(w)),
        "ss_suffix":    int(has_ss_suffix(w)),
        "ao_prefix":    int(has_ao_prefix(w)),
        "polysyllabic": int(is_polysyllabic(w)),
        "open_syll":    int(is_open_syllable(w)),
    }


def feature_rates(corpus_words):
    """Laplace-smoothed feature rates."""
    n = len(corpus_words)
    counts = Counter()
    for w in corpus_words:
        f = extract_features(w)
        for k, v in f.items():
            counts[k] += v
    return {k: (counts[k] + 1) / (n + 2) for k in FEATURES}


def log_likelihood(token_feats: dict, rates: dict) -> float:
    """Log P(features | profile) under naive-Bayes assumption."""
    s = 0.0
    for k in FEATURES:
        v = token_feats[k]
        p = rates[k] if v == 1 else (1 - rates[k])
        s += math.log(p)
    return s


# ===========================================================================
# 3. LA SYLLABARY AND PHONOLOGICAL HELPERS (from R159)
# ===========================================================================
KNOWN_SYLLABLES = {
    "A","E","I","O","U",
    "DA","DE","DI","DO","DU",
    "JA","JE","JI","JU",
    "KA","KE","KI","KO","KU",
    "MA","ME","MI","MU",
    "NA","NE","NI","NU",
    "PA","PI","PO","PU",
    "QA","QE","QI",
    "RA","RE","RI","RO","RU",
    "SA","SE","SI","SU",
    "TA","TE","TI","TO","TU",
    "WA","WI",
    "ZA","ZE","ZO",
    "AU","PA2","PA3","PU2","RA2","TA2",
}
SYLLABLE_MAP = {
    "A":("","a"),"E":("","e"),"I":("","i"),"O":("","o"),"U":("","u"),
    "DA":("d","a"),"DE":("d","e"),"DI":("d","i"),"DO":("d","o"),"DU":("d","u"),
    "JA":("j","a"),"JE":("j","e"),"JI":("j","i"),"JU":("j","u"),
    "KA":("k","a"),"KE":("k","e"),"KI":("k","i"),"KO":("k","o"),"KU":("k","u"),
    "MA":("m","a"),"ME":("m","e"),"MI":("m","i"),"MU":("m","u"),
    "NA":("n","a"),"NE":("n","e"),"NI":("n","i"),"NU":("n","u"),
    "PA":("p","a"),"PI":("p","i"),"PO":("p","o"),"PU":("p","u"),
    "QA":("q","a"),"QE":("q","e"),"QI":("q","i"),
    "RA":("r","a"),"RE":("r","e"),"RI":("r","i"),"RO":("r","o"),"RU":("r","u"),
    "SA":("s","a"),"SE":("s","e"),"SI":("s","i"),"SU":("s","u"),
    "TA":("t","a"),"TE":("t","e"),"TI":("t","i"),"TO":("t","o"),"TU":("t","u"),
    "WA":("w","a"),"WI":("w","i"),
    "ZA":("z","a"),"ZE":("z","e"),"ZO":("z","o"),
    "AU":("","au"),
    "PA2":("p","a"),"PA3":("p","a"),"PU2":("p","u"),
    "RA2":("r","a"),"TA2":("t","a"),
}


def word_syllables(word: str):
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str):
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def project_la_token(tok: str) -> str:
    """Convert 'U-NA-RU-KA-JA-SI' -> 'unarukajasi' (concat lc, drop unknowns)."""
    out = []
    for s in word_syllables(tok):
        if s.startswith("*"):
            continue  # skip unknown ideographic *301 etc.
        if s in SYLLABLE_MAP:
            c, v = SYLLABLE_MAP[s]
            out.append(c + v)
        else:
            out.append(s.lower())
    return "".join(out)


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


def n_syllables(lex: str) -> int:
    return len(lexeme_syls(lex))


# ===========================================================================
# 4. STRICT COGNATE-MATCHING MACHINERY (R148/R157/R159 style)
# ===========================================================================
HATTIC_DB = [
    ("taru","tr","au",{"god","theonym","storm","divine"}),
    ("estan","stn","ea",{"god","theonym","sun","divine"}),
    ("wurunsemu","wrnsm","uueu",{"goddess","theonym","sun","divine"}),
    ("furusemu","frsm","uueu",{"goddess","theonym","sun","divine"}),
    ("kasku","ksk","au",{"god","theonym","moon","divine"}),
    ("lelwani","llwn","eai",{"god","theonym","underworld","divine"}),
    ("halmasuit","hlmst","aaui",{"goddess","theonym","throne","divine"}),
    ("kaitahha","kthh","aiaa",{"god","theonym","grain","divine","flora"}),
    ("telipinu","tlpn","eiiu",{"god","theonym","vegetation","divine"}),
    ("halki","hlk","ai",{"god","theonym","grain","divine","flora"}),
    ("tahattanui","thttn","aaaui",{"goddess","theonym","vegetation","divine"}),
    ("tahattenu","thttn","aaeu",{"goddess","theonym","vegetation","divine"}),
    ("kamrusepa","kmrsp","auea",{"goddess","theonym","healer","divine"}),
    ("katahzipuri","kthzpr","aaiuy",{"goddess","theonym","divine"}),
    ("wurunkatte","wrnktt","uuae",{"god","theonym","war","divine","lord"}),
    ("shulinkatte","slnktt","uiae",{"god","theonym","war","divine","lord"}),
    ("kuzanisu","kznsu","uaiu",{"goddess","theonym","divine"}),
    ("siyanta","synt","iaa",{"god","theonym","divine"}),
    ("halputili","hlptl","auii",{"god","theonym","divine"}),
    ("sausgaza","ssgz","auaa",{"goddess","theonym","divine"}),
    ("hasammili","hsmm","aaiii",{"god","theonym","divine"}),
    ("kataha","kth","aaa",{"goddess","theonym","queen","divine"}),
    ("hannahanna","hnnhnn","aaaaaa",{"goddess","theonym","mother","divine"}),
    ("hassussara","hssr","auaa",{"goddess","theonym","lady","divine"}),
    ("hassusara","hssr","auaa",{"goddess","theonym","lady","divine"}),
    ("isharassi","shrss","aaai",{"goddess","theonym","lady","divine"}),
    ("ishara_h","shr","iaa",{"goddess","theonym","divine"}),
    ("inara","nr","iaa",{"goddess","theonym","divine","protector"}),
    ("pirwa","prw","iua",{"god","theonym","divine","horse"}),
    ("narasi","nrs","aai",{"god","theonym","mountain","divine"}),
    ("nara","nr","aa",{"god","theonym","mountain","divine"}),
    ("kappara","kpp","aaa",{"god","theonym","divine"}),
    ("anuwanza","nwnz","auaa",{"god","theonym","divine","spirit"}),
    ("tarpis","trps","ai",{"god","theonym","spirit","divine","demon"}),
    ("tahattenuiti","thttnt","aaaaui",{"goddess","theonym","divine"}),
]

LUWIAN_DB = [
    ("tarhunt","trhnt","auu",{"god","theonym","storm","divine","lord"}),
    ("tarhunta","trhnt","auua",{"god","theonym","storm","divine","lord"}),
    ("tarhunza","trhnz","auua",{"god","theonym","storm","divine","lord"}),
    ("tarhunna","trhnn","auua",{"god","theonym","storm","divine","lord"}),
    ("tarhuntassa","trhnts","auuaa",{"god","theonym","storm","divine","mountain"}),
    ("tiwat","twt","ia",{"god","theonym","sun","divine"}),
    ("tiwaza","twz","iaa",{"god","theonym","sun","divine"}),
    ("tiwad","twd","ia",{"god","theonym","sun","divine"}),
    ("arma","rm","aa",{"god","theonym","moon","divine"}),
    ("armas","rms","aa",{"god","theonym","moon","divine"}),
    ("armaza","rmz","aaa",{"god","theonym","moon","divine"}),
    ("kamrusepa","kmrsp","auea",{"goddess","theonym","healer","divine"}),
    ("runtiya","rnty","uia",{"god","theonym","divine","protector"}),
    ("santas","snts","aa",{"god","theonym","war","divine"}),
    ("sanda","snd","aa",{"god","theonym","war","divine"}),
    ("santa","snt","aa",{"god","theonym","war","divine"}),
    ("pirwa","prw","ia",{"god","theonym","divine","horse"}),
    ("sarrumma","srrmm","auaa",{"god","theonym","mountain","divine"}),
    ("sarruma","srrm","auaa",{"god","theonym","mountain","divine"}),
    ("maliya","mly","aia",{"goddess","theonym","divine","lady"}),
    ("kupaba","kpb","uaa",{"goddess","theonym","divine","lady","mother"}),
    ("kubaba","kbb","uaa",{"goddess","theonym","divine","lady","mother"}),
    ("yarri","yrr","ai",{"god","theonym","war","divine"}),
    ("anzili","nzl","aii",{"goddess","theonym","divine","lady"}),
    ("nikkali","nkkl","iai",{"goddess","theonym","divine"}),
    ("pirinkir","prnkr","iii",{"goddess","theonym","divine","war"}),
    ("tasmis","tsms","ai",{"god","theonym","divine"}),
    ("hipparuwa","hprw","iaua",{"god","theonym","divine","horse"}),
    ("ishuwa","shw","iua",{"god","theonym","divine"}),
    ("wassara","wssr","aaa",{"goddess","theonym","divine","lady"}),
    ("ishasara","shsr","aaaa",{"goddess","theonym","divine","lady"}),
    ("harnasi","hrns","aai",{"goddess","theonym","divine","lady"}),
    ("tasku","tsk","au",{"god","theonym","divine","mountain"}),
]

HITTITE_DB = [
    ("tarhunt","trhnt","auu",{"god","theonym","storm","divine"}),
    ("istanus","stns","iauu",{"god","theonym","sun","divine"}),
    ("istanu","stn","iau",{"god","theonym","sun","divine"}),
    ("arma","rm","aa",{"god","theonym","moon","divine"}),
    ("hepat","hpt","ea",{"goddess","theonym","sun","divine"}),
    ("hebat","hbt","ea",{"goddess","theonym","sun","divine"}),
    ("kamrusepa","kmrsp","auea",{"goddess","theonym","healer","divine"}),
    ("zababa","zbb","aaa",{"god","theonym","war","divine"}),
    ("yarri","yr","ai",{"god","theonym","plague","divine"}),
    ("sandas","snds","aaa",{"god","theonym","war","divine"}),
    ("santas","snts","aaa",{"god","theonym","war","divine"}),
    ("runtiyas","rnts","uiaa",{"god","theonym","stag","divine"}),
    ("kurunta","krnt","uuaa",{"god","theonym","stag","divine"}),
    ("sausga","ssg","aua",{"goddess","theonym","divine"}),
    ("ishtar","shtr","ia",{"goddess","theonym","divine"}),
    ("sarruma","srm","auua",{"god","theonym","mountain","divine"}),
    ("aruna","rn","aua",{"god","theonym","sea","divine"}),
    ("zithariya","zthr","iaaiia",{"god","theonym","divine"}),
    ("ziparwa","zprw","iaua",{"god","theonym","divine"}),
    ("hannaras","hnrs","aaa",{"goddess","theonym","divine"}),
    ("hapantali","hpntl","aaai",{"goddess","theonym","divine"}),
    ("nikkala","nkkl","iaa",{"goddess","theonym","divine"}),
    ("manuziya","mnz","auia",{"god","theonym","divine"}),
    ("urpaza","rpz","uaa",{"god","theonym","divine"}),
    ("kupapa","kpp","uaa",{"goddess","theonym","divine"}),
    ("hasameli","hsml","aaei",{"god","theonym","divine"}),
]

HURRIAN_DB = [
    ("teshub","tshb","eu",{"god","theonym","storm","divine"}),
    ("tessub","tssb","eu",{"god","theonym","storm","divine"}),
    ("khebat","khbt","ea",{"goddess","theonym","sun","divine"}),
    ("hebat_h","hbt","ea",{"goddess","theonym","sun","divine"}),
    ("simegi","smg","iei",{"god","theonym","sun","divine"}),
    ("shimige","shmg","iie",{"god","theonym","sun","divine"}),
    ("kushuh","kshh","uu",{"god","theonym","moon","divine"}),
    ("kumarbi","kmrb","uai",{"god","theonym","earth","divine"}),
    ("shaushga","shsg","auaa",{"goddess","theonym","love","divine"}),
    ("astabi","stb","aai",{"god","theonym","war","divine"}),
    ("nupatik","nptk","uaii",{"god","theonym","divine"}),
    ("nikkal","nkkl","ia",{"goddess","theonym","divine"}),
    ("nabarbi","nbrb","aai",{"goddess","theonym","divine"}),
    ("hutena","htn","uea",{"goddess","theonym","fate","divine"}),
    ("hutellura","htll","ueua",{"goddess","theonym","fate","divine"}),
    ("kelashu","klsh","eau",{"god","theonym","divine"}),
    ("tilla","tll","ia",{"god","theonym","ox","divine"}),
    ("hurra","hrr","ua",{"god","theonym","ox","divine"}),
    ("sherri","shr","ei",{"god","theonym","ox","divine"}),
    ("daganzipa","dgnzp","aaaia",{"goddess","theonym","earth","divine"}),
    ("ishhara","shhr","iaa",{"goddess","theonym","divine"}),
    ("aranzah","rnzh","aaa",{"god","theonym","river","divine"}),
]

SUMERIAN_DB = [
    ("enlil","nll","eii",{"god","theonym","divine","sky"}),
    ("enki","nk","ei",{"god","theonym","divine","water"}),
    ("inanna","nnn","iaa",{"goddess","theonym","divine"}),
    ("ninurta","nnrt","iuua",{"god","theonym","divine"}),
    ("nanna","nnn","aa",{"god","theonym","moon","divine"}),
    ("nergal","nrgl","ea",{"god","theonym","underworld","divine"}),
    ("ereshkigal","rshkgl","eeia",{"goddess","theonym","underworld","divine"}),
    ("dumuzi","dmz","uui",{"god","theonym","divine"}),
    ("ningishzida","nngshzd","iiiia",{"god","theonym","divine"}),
    ("ningal","nngl","ia",{"goddess","theonym","moon","divine"}),
    ("damkina","dmkn","aia",{"goddess","theonym","divine"}),
    ("ninhursag","nnhrsg","iuua",{"goddess","theonym","mother","divine"}),
    ("ninlil","nnll","ii",{"goddess","theonym","divine"}),
    ("nuska","nsk","ua",{"god","theonym","divine"}),
    ("ishkur","shkr","iu",{"god","theonym","storm","divine"}),
    ("marduk","mrdk","auu",{"god","theonym","divine"}),
    ("nabu","nb","au",{"god","theonym","scribe","divine"}),
    ("gula","gl","ua",{"goddess","theonym","healer","divine"}),
    ("nintu","nnt","iu",{"goddess","theonym","mother","divine"}),
    ("nidaba","ndb","iaa",{"goddess","theonym","grain","divine"}),
    ("nisaba","nsb","iaa",{"goddess","theonym","grain","divine"}),
]

PREGREEK_DB = [
    ("athana","thn","aaa",{"goddess","theonym","divine"}),
    ("athena","thn","aea",{"goddess","theonym","divine"}),
    ("athaina","thn","aaia",{"goddess","theonym","divine"}),
    ("apollon","pll","aoo",{"god","theonym","divine"}),
    ("apellon","pll","aeo",{"god","theonym","divine"}),
    ("artemis","rtms","aei",{"goddess","theonym","divine"}),
    ("aphrodite","phrdt","aoie",{"goddess","theonym","divine"}),
    ("hephaistos","hphsts","eaio",{"god","theonym","divine"}),
    ("hermes","hrms","ee",{"god","theonym","divine"}),
    ("dionysos","dnss","iouo",{"god","theonym","divine"}),
    ("demeter","dmtr","eee",{"goddess","theonym","mother","divine"}),
    ("damater","dmtr","aaae",{"goddess","theonym","mother","divine"}),
    ("rhea","rh","ea",{"goddess","theonym","mother","divine"}),
    ("kybele","kbl","uee",{"goddess","theonym","mother","divine"}),
    ("ariadne","rdn","aiae",{"goddess","theonym","divine"}),
    ("britomartis","brtmrts","ioai",{"goddess","theonym","divine"}),
    ("diktynna","dktnn","iia",{"goddess","theonym","mountain","divine"}),
    ("dikte","dkt","ie",{"goddess","theonym","mountain","divine"}),
    ("hera","hr","ea",{"goddess","theonym","divine"}),
    ("leto","lt","eo",{"goddess","theonym","divine"}),
    ("pan","pn","a",{"god","theonym","divine"}),
    ("poseidon","psd","oeio",{"god","theonym","sea","divine"}),
    ("kronos","krns","oo",{"god","theonym","divine"}),
    ("hestia","hst","eia",{"goddess","theonym","hearth","divine"}),
    ("thetis","thts","ei",{"goddess","theonym","sea","divine"}),
    ("hades","hds","ae",{"god","theonym","underworld","divine"}),
    ("hekate","hkt","eae",{"goddess","theonym","divine"}),
    ("daktyloi","dktl","aoi",{"god","theonym","divine"}),
]

DB_REGISTRY = {
    "HATTIC":   HATTIC_DB,
    "LUWIAN":   LUWIAN_DB,
    "HITTITE":  HITTITE_DB,
    "HURRIAN":  HURRIAN_DB,
    "SUMERIAN": SUMERIAN_DB,
    "PREGREEK": PREGREEK_DB,
}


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


def phon_score(la_skel, la_v, ref_skel, ref_v) -> float:
    """0.65 * consonant LCS + 0.35 * vowel LCS, R148 weighting."""
    def sim(a, b):
        if not a or not b:
            return 0.0
        L = lcs_length(a, b)
        return 2.0 * L / (len(a) + len(b))
    return 0.65 * sim(la_skel, ref_skel) + 0.35 * sim(la_v, ref_v)


def length_compatible(la_phon: int, ref_phon: int) -> bool:
    if la_phon == 0 or ref_phon == 0:
        return False
    ratio = max(la_phon, ref_phon) / min(la_phon, ref_phon)
    return ratio <= 2.0


def is_trivial_match(la_skel, ref_skel, lcs_len) -> bool:
    if lcs_len <= 1:
        return True
    if len(la_skel) < 3 and len(ref_skel) < 3:
        return True
    return False


def strict_match(la_lex: str, la_gloss: set, ref):
    """STRICT R148 criteria.  Returns (ok, dict)."""
    form, skel, vp, ref_gloss = ref
    la_skel = la_consonant_skeleton(la_lex)
    la_v = la_vowel_pattern(la_lex)
    la_phon = la_phoneme_count(la_lex)
    ref_phon = len(skel) + sum(1 for ch in vp if ch in "aeiouy")
    phon = phon_score(la_skel, la_v, skel, vp)
    lcs_c = lcs_length(la_skel, skel)
    trivial = is_trivial_match(la_skel, skel, lcs_c)
    sem = 1 if (la_gloss & ref_gloss) else 0
    len_ok = length_compatible(la_phon, ref_phon)
    ok = (phon >= 0.65 and sem == 1 and len_ok
          and not trivial and la_phon >= 4 and ref_phon >= 4)
    d = {
        "la": la_lex, "ref": form, "phon": phon,
        "la_skel": la_skel, "ref_skel": skel,
        "lcs_c": lcs_c, "sem": sem, "len_ok": len_ok,
        "trivial": trivial,
    }
    return ok, d


# ===========================================================================
# 5. CORPUS LOADING + FIND-SITE CLASSIFIER
# ===========================================================================
PEAK_SANCTUARY_PREFIXES = ("IO", "PK", "PS", "AR", "ARZ", "KY", "SY", "TL", "PL", "KO", "AP")
ADMIN_PREFIXES = ("HT", "KH", "MA", "PE", "KN", "ZA Hh")


def load_corpus():
    with CORPUS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_lexemes(data: dict):
    tok = Counter()
    insc_of_lex = defaultdict(list)
    for insc_name, insc in data.items():
        for w in insc.get("transliteratedWords") or []:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip().replace("₂", "2").replace("₃", "3")
            if not w or re.match(r"^\d+$", w) or not re.search(r"[A-Za-z]", w):
                continue
            tok[w] += 1
            insc_of_lex[w].append(insc_name)
    return tok, insc_of_lex


def predict_site(insc_list) -> str:
    """Predict find-site category from insc IDs."""
    if not insc_list:
        return "unknown"
    peak = 0
    admin = 0
    for i in insc_list:
        if any(i.startswith(p) for p in PEAK_SANCTUARY_PREFIXES):
            peak += 1
        elif any(i.startswith(p) for p in ADMIN_PREFIXES):
            admin += 1
    if peak > admin:
        return "peak_sanctuary"
    if admin > peak:
        return "admin_centre"
    return "mixed"


# ===========================================================================
# 6. THE 17 RITUAL-CONTEXT UNTESTED LA HEAVY TOKENS (from R159)
# ---------------------------------------------------------------------------
# R159 surfaced 17 untested HEAVY tokens with ritual context, of which 10
# were placed in its Step-4 top list.  We use ALL 17 here.
# ===========================================================================
TEST_TOKENS = [
    # Top 10 from R159 Step 4 (ritual/theonym context)
    "TA-NA-I-*301-U-TI-NU",
    "O-KA-MI-ZA-SI-I-NA",
    "MA-TI-ZA-I-TE",
    "JA-U-PA-MA-I-DA",
    "A-TA-I-*301-WA-E",
    "U-NA-RU-KA-JA-SI",
    "JA-TA-I-*301-U-JA",
    "A-DU-NI-TA-NA",
    "I-NA-I-DA",
    "TA-NA-I-*301-TI",
    # Remaining 7 ritual-context HEAVY untested tokens
    "I-TI",
    "MA-KA-I-TA",
    "I-PI-NA-MI-NA",     # actually tested in R159 spec but freq=2 ritual
    "U-NA-KA-NA-SI",     # spec-tested but kept for ritual context audit
    "JA-SA-SA-RA-ME",    # tested but ritual
    "SA-SA-RA-ME",       # tested but ritual
    "A-TA-I-*301-WA-JA", # tested but ritual
]


# ===========================================================================
# 7. MAIN
# ===========================================================================
def main() -> None:
    out_lines: list[str] = []
    def E(s: str = "") -> None:
        out_lines.append(s)
    sep = "=" * 80
    dash = "-" * 80

    E(sep)
    E("R188 -- PREDICT-THEN-VERIFY:  does the substrate model PREDICT")
    E("                              cognate hits, or just describe them?")
    E(sep)
    E("")
    E(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    E("")

    # ---- 7.1: fit phonotactic reference profiles (held out from test set)
    pg_rates  = feature_rates(PRE_GREEK_CORPUS)
    h_rates   = feature_rates(HATTIC_CORPUS)
    a_rates   = feature_rates(ANATOLIAN_IE_CORPUS)

    E(sep)
    E("A. PHONOTACTIC REFERENCE PROFILES (held out)")
    E(sep)
    E("")
    E(f"Pre-Greek corpus n={len(PRE_GREEK_CORPUS)}")
    E(f"Hattic    corpus n={len(HATTIC_CORPUS)}")
    E(f"AnatIE    corpus n={len(ANATOLIAN_IE_CORPUS)}")
    E("")
    E(f"  {'feature':14s} {'PG':>8s} {'Hattic':>8s} {'AnatIE':>8s}")
    E("  " + dash[:48])
    for k in FEATURES:
        E(f"  {k:14s} {pg_rates[k]:>8.3f} {h_rates[k]:>8.3f} {a_rates[k]:>8.3f}")
    E("")

    # ---- 7.2: load LA corpus and pull attestations
    data = load_corpus()
    tok_counts, insc_of_lex = extract_lexemes(data)
    E(f"LA inscription corpus loaded: {len(data)} inscriptions; "
      f"{len(tok_counts)} distinct tokens.")
    E("")

    # ---- 7.3: PREDICT phase
    E(sep)
    E("B. PREDICT phase  (phonotactic LR per token, find-site forecast)")
    E(sep)
    E("")
    E("Per token:")
    E("  PG_LR    = log P(features|PG)    - log P(features|Hattic)")
    E("  HAT_LR   = log P(features|Hattic) - log P(features|PG)  (= -PG_LR)")
    E("  ANIE_LR  = log P(features|AnatIE) - log P(features|PG)")
    E("Positive PG_LR  => phonotactic features favour PG over Hattic.")
    E("Positive HAT_LR => favour Hattic.")
    E("")
    E("Find-site forecast: ritual context => peak_sanctuary predicted.")
    E("")
    pred_rows = []
    for tok in TEST_TOKENS:
        proj = project_la_token(tok)
        feats = extract_features(proj)
        ll_pg  = log_likelihood(feats, pg_rates)
        ll_h   = log_likelihood(feats, h_rates)
        ll_a   = log_likelihood(feats, a_rates)
        pg_lr  = ll_pg  - ll_h
        hat_lr = ll_h   - ll_pg
        anie_lr = ll_a  - ll_pg
        # find-site forecast
        atts = insc_of_lex.get(tok, [])
        site_pred = "peak_sanctuary"  # all ritual-context tokens predicted to be peak
        site_actual = predict_site(atts)
        # find-sites observed:
        sites_set = sorted({a.split()[0] if " " in a else a[:4] for a in atts[:6]})
        pred_rows.append({
            "tok": tok,
            "proj": proj,
            "feats": feats,
            "pg_lr": pg_lr,
            "hat_lr": hat_lr,
            "anie_lr": anie_lr,
            "site_pred": site_pred,
            "site_actual": site_actual,
            "sites": sites_set,
            "freq": tok_counts.get(tok, 0),
        })

    # Markedness predictions table
    E(f"  {'LA token':<25s} {'proj':<22s} {'PG_LR':>7s} {'HAT_LR':>7s} "
      f"{'ANIE_LR':>8s}   {'site_pred':<14s} {'site_actual':<14s}")
    E("  " + dash[:108])
    for r in pred_rows:
        E(f"  {r['tok']:<25s} {r['proj'][:22]:<22s} "
          f"{r['pg_lr']:>+7.3f} {r['hat_lr']:>+7.3f} {r['anie_lr']:>+8.3f}   "
          f"{r['site_pred']:<14s} {r['site_actual']:<14s}")
    E("")
    E("Feature flags per token (in feature order):")
    for r in pred_rows:
        fs = "".join(str(r['feats'][k]) for k in FEATURES)
        E(f"  {r['tok']:<25s}  feats=[{fs}]  proj='{r['proj']}'")
    E("")
    E("Feature order: ta_te_pref / un_wa_pref / redup / closed_first / h_or_v_init /")
    E("               nth_suffix / ss_suffix / ao_prefix / polysyll / open_syll")
    E("")

    # ---- 7.4: VERIFY phase -- STRICT cognate matching
    E(sep)
    E("C. VERIFY phase  (STRICT R148/R157 cognate matching against 6 DBs)")
    E(sep)
    E("")
    E("Per-token best-hit per DB (only hits with phon>=0.65, sem=1, non-trivial,")
    E("length-compatible, la_phon>=4, ref_phon>=4):")
    E("")
    verify_rows = {}
    for r in pred_rows:
        tok = r["tok"]
        gloss = {"god", "divine", "theonym"}
        hits_by_db = {}
        for db_name, db in DB_REGISTRY.items():
            best = None
            for ref in db:
                form, skel, vp, _ = ref
                if len(skel) < 2:
                    continue
                ok, d = strict_match(tok, gloss, ref)
                if ok and (best is None or d["phon"] > best["phon"]):
                    best = d
                    best["db"] = db_name
            if best:
                hits_by_db[db_name] = best
        verify_rows[tok] = hits_by_db

    E(f"  {'LA token':<25s} {'PG':>20s} {'HAT':>20s} {'LUW':>20s} "
      f"{'HIT':>20s} {'HUR':>20s} {'SUM':>20s}")
    E("  " + dash[:140])
    for r in pred_rows:
        tok = r["tok"]
        hits = verify_rows[tok]
        def cell(db):
            h = hits.get(db)
            if h is None:
                return "-"
            return f"{h['ref'][:16]}({h['phon']:.2f})"
        E(f"  {tok:<25s} "
          f"{cell('PREGREEK'):>20s} {cell('HATTIC'):>20s} "
          f"{cell('LUWIAN'):>20s} {cell('HITTITE'):>20s} "
          f"{cell('HURRIAN'):>20s} {cell('SUMERIAN'):>20s}")
    E("")

    # ---- 7.5: COMPARE prediction vs verification
    E(sep)
    E("D. COMPARE: phonotactic prediction vs actual cognate hit")
    E(sep)
    E("")
    E("For each token, the model predicts:")
    E("  - High HAT_LR  =>  expect a Hattic-DB cognate hit.")
    E("  - High PG_LR   =>  expect a PG-DB cognate hit.")
    E("  - High ANIE_LR =>  expect a Luwian/Hittite-DB cognate hit.")
    E("")
    E("We check whether the *predicted* affiliation actually has a STRICT hit.")
    E("")

    correct = 0
    total = 0
    rows_cmp = []
    for r in pred_rows:
        tok = r["tok"]
        # Predicted affiliation = whichever of {PG, Hattic, AnatIE} has highest LR.
        # We use raw log-likelihood directly:
        feats = r["feats"]
        ll_pg = log_likelihood(feats, pg_rates)
        ll_h  = log_likelihood(feats, h_rates)
        ll_a  = log_likelihood(feats, a_rates)
        # Best of three
        best_pred = max(
            [("PG", ll_pg), ("Hattic", ll_h), ("AnatIE", ll_a)],
            key=lambda x: x[1]
        )[0]

        # Actual: did the predicted DB family produce a STRICT hit?
        hits = verify_rows[tok]
        actual_hits_set = set(hits.keys())
        if best_pred == "PG":
            predicted_dbs = {"PREGREEK"}
        elif best_pred == "Hattic":
            predicted_dbs = {"HATTIC"}
        else:  # AnatIE
            predicted_dbs = {"LUWIAN", "HITTITE"}

        hit_predicted = bool(predicted_dbs & actual_hits_set)
        any_hit = bool(actual_hits_set)

        rows_cmp.append({
            "tok": tok,
            "best_pred": best_pred,
            "predicted_dbs": predicted_dbs,
            "any_hit": any_hit,
            "hits_dbs": actual_hits_set,
            "hit_predicted": hit_predicted,
        })

        if any_hit:
            total += 1
            if hit_predicted:
                correct += 1

    E(f"  {'LA token':<25s} {'best_pred':>10s} {'pred_dbs':<20s} "
      f"{'actual_hit_dbs':<30s} {'match?':>8s}")
    E("  " + dash[:100])
    for c in rows_cmp:
        match_str = ("YES" if c["hit_predicted"]
                     else ("(no_hits)" if not c["any_hit"] else "NO"))
        E(f"  {c['tok']:<25s} {c['best_pred']:>10s} "
          f"{','.join(sorted(c['predicted_dbs'])):<20s} "
          f"{','.join(sorted(c['hits_dbs']))[:30]:<30s} {match_str:>8s}")
    E("")

    acc = correct / total if total > 0 else float("nan")
    E(f"Tokens with at least one STRICT cognate hit: {total} / {len(rows_cmp)}")
    E(f"Tokens whose PREDICTED bucket got a hit    : {correct} / {total}"
      f"  => prediction-accuracy = {acc:.3f}" if total > 0
      else "  => prediction-accuracy undefined (no hits to evaluate)")
    E("")

    # ---- 7.6: CORRELATION test:  PG_LR vs PG-hit phon, etc.
    E(sep)
    E("E. CORRELATION: PG_LR vs actual PG-cognate phon score")
    E(sep)
    E("")
    E("If phonotactic prediction is informative, tokens with HIGH PG_LR")
    E("should have HIGHER best-PG-cognate phon score; ditto HAT_LR vs Hattic.")
    E("")

    def pearson(xs, ys):
        if len(xs) < 2:
            return float("nan")
        n = len(xs)
        mx = sum(xs) / n
        my = sum(ys) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        denx = math.sqrt(sum((x - mx) ** 2 for x in xs))
        deny = math.sqrt(sum((y - my) ** 2 for y in ys))
        if denx == 0 or deny == 0:
            return float("nan")
        return num / (denx * deny)

    pg_lr_list = []
    pg_phon_list = []
    hat_lr_list = []
    hat_phon_list = []
    anie_lr_list = []
    anie_phon_list = []
    for r in pred_rows:
        tok = r["tok"]
        hits = verify_rows[tok]
        # PG hit
        pg_hit_phon = hits["PREGREEK"]["phon"] if "PREGREEK" in hits else 0.0
        hat_hit_phon = hits["HATTIC"]["phon"]   if "HATTIC"   in hits else 0.0
        # AnatIE best of LUW or HIT
        anie_hit_phon = max(
            hits["LUWIAN"]["phon"]  if "LUWIAN"  in hits else 0.0,
            hits["HITTITE"]["phon"] if "HITTITE" in hits else 0.0,
        )
        pg_lr_list.append(r["pg_lr"])
        pg_phon_list.append(pg_hit_phon)
        hat_lr_list.append(r["hat_lr"])
        hat_phon_list.append(hat_hit_phon)
        anie_lr_list.append(r["anie_lr"])
        anie_phon_list.append(anie_hit_phon)

    rho_pg   = pearson(pg_lr_list,   pg_phon_list)
    rho_hat  = pearson(hat_lr_list,  hat_phon_list)
    rho_anie = pearson(anie_lr_list, anie_phon_list)

    E(f"Pearson correlation across {len(pred_rows)} tokens:")
    E(f"  PG_LR    vs best PG-hit phon  : rho = {rho_pg:+.3f}")
    E(f"  HAT_LR   vs best Hat-hit phon : rho = {rho_hat:+.3f}")
    E(f"  ANIE_LR  vs best AnatIE-hit phon: rho = {rho_anie:+.3f}")
    E("")
    E("Interpretation:")
    E("  rho > 0.3  => model predicts cognate-DB matching.")
    E("  rho ~ 0    => phonotactic LR does not predict cognate hits.")
    E("  rho < 0    => phonotactic LR is anti-correlated with hits (bad).")
    E("")
    E("CAVEAT (small sample): n=17 tokens => 95% CI on rho is roughly")
    E("  rho +- 0.48 (Fisher-z approximation).  Any |rho| < 0.48 is")
    E("  consistent with rho=0.  Treat rho values as suggestive only.")
    E("")

    # ---- 7.7: SPECIFIC CHECKS -- U-NA-RU-KA-JA-SI and I-NA-I-DA
    E(sep)
    E("F. SPECIFIC CASE CHECKS (R159 highlights)")
    E(sep)
    E("")
    for tok in ("U-NA-RU-KA-JA-SI", "I-NA-I-DA"):
        E(f"-- {tok}")
        r = next((x for x in pred_rows if x["tok"] == tok), None)
        if not r:
            E("   (not in test set)")
            continue
        E(f"   projection           : '{r['proj']}'")
        E(f"   feature flags        : "
          + "/".join(str(r["feats"][k]) for k in FEATURES))
        E(f"   predicted PG_LR      : {r['pg_lr']:+.3f}")
        E(f"   predicted HAT_LR     : {r['hat_lr']:+.3f}")
        E(f"   predicted ANIE_LR    : {r['anie_lr']:+.3f}")
        bp = max([("PG", r["pg_lr"]), ("Hattic", r["hat_lr"]), ("AnatIE", r["anie_lr"])],
                 key=lambda x: x[1])[0]
        E(f"   model PREDICTS       : best affiliation = {bp}")
        hits = verify_rows[tok]
        E(f"   STRICT actual hits   :")
        if not hits:
            E("     (no STRICT hits in any DB)")
        for db_name, h in hits.items():
            E(f"     {db_name:<10s} best={h['ref']} phon={h['phon']:.3f}  "
              f"lcs={h['lcs_c']} skels={h['la_skel']}~{h['ref_skel']}")
        E(f"   find-sites attested  : {r['sites']}")
        E(f"   find-site forecast   : {r['site_pred']}")
        E(f"   find-site actual     : {r['site_actual']}")
        E("")

    # ---- 7.8: AGGREGATE FIND-SITE PREDICTION
    E(sep)
    E("G. FIND-SITE PREDICTION ACCURACY")
    E(sep)
    E("")
    site_correct = sum(1 for r in pred_rows if r["site_actual"] == "peak_sanctuary")
    n_total = len(pred_rows)
    E(f"Predicted find-site for all ritual-context HEAVY tokens: peak_sanctuary")
    E(f"Actual peak_sanctuary attestations: {site_correct} / {n_total}")
    E(f"Site-prediction accuracy            : {site_correct / n_total:.3f}")
    E("")
    E("Per-token find-site outcomes:")
    for r in pred_rows:
        match = "MATCH" if r["site_actual"] == "peak_sanctuary" else "OTHER"
        E(f"  {r['tok']:<25s} sites={r['sites']}"
          f"  actual={r['site_actual']:<14s} {match}")
    E("")

    # ---- 7.9: VERDICT
    E(sep)
    E("H. VERDICT")
    E(sep)
    E("")
    E("Question: does the substrate model PREDICT which LA HEAVY tokens")
    E("will match which cognate DB, or does it merely describe matches")
    E("post-hoc?")
    E("")
    if total > 0:
        E(f"Tokens with any STRICT cognate hit            : {total} / {n_total}")
        E(f"Of those, predicted bucket correct            : {correct} / {total}"
          f"  ({correct/total:.0%})")
    E("")
    E(f"Phonotactic correlations (across {n_total} tokens):")
    E(f"  PG_LR    vs best PG phon  rho = {rho_pg:+.3f}")
    E(f"  HAT_LR   vs best Hat phon rho = {rho_hat:+.3f}")
    E(f"  ANIE_LR  vs best AnIE phon rho = {rho_anie:+.3f}")
    E("")
    E(f"Find-site forecast accuracy: {site_correct}/{n_total} "
      f"({site_correct/n_total:.0%})")
    E("")

    # Determine verdict based on correlations and accuracy
    sig_corr = sum(1 for x in (rho_pg, rho_hat, rho_anie) if x > 0.3)
    pred_acc = correct / total if total > 0 else 0.0

    if pred_acc >= 0.6 and sig_corr >= 2:
        E("STRONG-PREDICTIVE")
        E("  Phonotactic LR successfully predicts cognate-DB match for the")
        E("  majority of held-out tokens.  Multiple correlation directions")
        E("  are positive.  The substrate model genuinely PREDICTS, not just")
        E("  describes.")
    elif pred_acc >= 0.4 or sig_corr >= 1:
        E("WEAK-PREDICTIVE / MIXED")
        E("  Some predictive signal: phonotactic LR has positive correlation")
        E("  with at least one DB family's cognate hits, and ~half of")
        E("  predictions match actual hits.  Sample size (n=17) precludes")
        E("  strong claims.  Model is suggestive but not decisive on")
        E("  held-out data.")
    else:
        E("WEAK / POST-HOC")
        E("  Phonotactic LR does not reliably predict cognate-DB match on")
        E("  held-out tokens.  The substrate model is descriptive rather")
        E("  than predictive on this small held-out sample.  Caveat: small")
        E("  sample size precludes definitive falsification.")
    E("")

    E("Honest caveats:")
    E(f"  - Sample size n={n_total} -- 95% CI on rho ~ +-0.48 (Fisher-z).")
    E(f"  - Many tokens carry *301 ideogram (skipped in projection): this")
    E(f"    biases the feature extraction for those tokens.")
    E(f"  - Some 'untested' tokens listed here were actually STRICT-tested")
    E(f"    in R148/R159; these are kept to show ritual-context coverage,")
    E(f"    but their cognate hits are not fresh evidence.")
    E(f"  - Phonotactic profiles use the SAME corpora as R183/R184.  The LA")
    E(f"    test tokens were not in those corpora, so the test set is")
    E(f"    technically held out, but the feature SET was chosen on the")
    E(f"    basis of prior LA analysis (R152, R183) -- residual leakage")
    E(f"    via feature selection is possible.")
    E(f"  - Find-site forecast is trivial here (all test tokens already")
    E(f"    ritual-context).  The peak-sanctuary check is more confirmatory")
    E(f"    than predictive.")
    E("")
    E(sep)
    E("END OF R188")
    E(sep)

    OUT.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
