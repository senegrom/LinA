#!/usr/bin/env python3
"""
R285 -- PHONOTACTIC TYPE-FREQUENCY (KL-DIVERGENCE / CHI-SQUARE / Z-SCORE)
========================================================================

Independent (non-cognate / non-matcher) methodology
---------------------------------------------------
All R263 / R277 / R279 / R282 / R283 tests use the R273-symmetric
skeleton-matcher.  That matcher has known issues:
  - R272: chance-floor inflation on short skeletons
  - R273: floor symmetry (DIRECT vs INFIX) corrected
  - R277: the matcher is asymmetric in length-population effects
  - R283: matcher score interpretation hinges on token-set size

A METHODOLOGICALLY INDEPENDENT signal is PHONOTACTIC TYPE-FREQUENCY:
ignore word-level cognacy entirely and just ask whether the
distribution of consonant n-grams in the LinA corpus matches the
n-gram distribution of each candidate substrate.

This is a STRUCTURAL test, not a lexical one.  It cannot 'decipher'
anything, but it can corroborate / contradict matcher-based
substrate inferences.

Method
======
1. Build consonant skeletons (vowels + semivowels + digits + dashes
   stripped) for every token in every corpus.
2. For each corpus, compute:
     - 1-gram (singleton) consonant frequencies (probability dist.)
     - 2-gram (bigram) consonant frequencies
     - 3-gram (trigram) consonant frequencies
3. Apply Laplace (+1) smoothing on the shared alphabet so that
   KL-divergence is finite.
4. For each LinA register vs each candidate, compute:
     - KL-divergence(LinA || candidate) on 1g, 2g, 3g
     - chi-square statistic on bigram counts pooled
     - z-score of KL-divergence against a random shuffled-corpus
       null (10 000 permutations of LinA's own skeleton string)
5. Rank candidates by phonotactic similarity (lower KL = better fit).
6. Apply a small Bayesian update on L1 / L2 hypotheses from the
   PHONOTACTIC LR (best vs worst KL among the candidates), keeping
   the update CONSERVATIVE because phonotactic distance is a much
   weaker signal than direct cognacy.

Corpora (LinA targets)
======================
1. LinA-LIBATION  : R257 51-token libation register
2. LinA-ADMIN     : R270 50-token admin top-50
3. LinA-ALL       : LIBATION + ADMIN combined ( ~100 unique tokens )

Candidate substrates
====================
4. Hattic-cult            : R263 80-token Hattic cult vocabulary
5. Luwic-cult             : R263 130-token Luwic cult vocabulary
6. Hittite-Luwian-place   : R251 Hittite + Luwian toponym + admin
                            subset
7. Pre-Greek-Aegean-Local : R278/R283 33-floor Pre-Greek Aegean
8. Tyrsenian-distinctive  : R278/R283 40-floor Tyrsenian distinctive
9. Cycladic-distinctive   : R283 51-floor Cycladic distinctive
10. Sumerian-Akkadian     : R252 Sumerian 80-token + Akkadian
                            80-token combined (NEGATIVE control:
                            this is Mesopotamian, geographically
                            distant; SHOULD show high distance)

Honest framing
==============
- LinA's CV-only syllabary is an ORTHOGRAPHIC constraint, not a
  linguistic phonotactic constraint.  Skeleton extraction strips
  vowels and partly normalises, but the source data are CV
  syllables and the comparator data are not.  This is an
  asymmetry the test cannot fully overcome.
- Sample sizes are small (50 - 130 tokens per corpus).  KL-divergence
  is biased on small samples; smoothing partly compensates.
- Phonotactic distance is a STRUCTURAL signal that runs on a
  different axis from cognacy.  It can support OR contradict
  cognate-based findings.

Stdlib-only.  Python 3.12+.

Outputs
=======
E:/OneDrive/Coding/LinA/analysis/r285_phonotactic_zscore_test_results.txt
"""

from __future__ import annotations

import math
import random
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r285_phonotactic_zscore_test_results.txt"


# =====================================================================
# 1. SKELETON EXTRACTION
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Return the consonant skeleton of a token.

    Mirrors the R273-symmetric matcher's skeleton function:
      - lowercase, strip digits / subscript digits / dashes
      - normalise ch->k, th->t, ph->p, rh->r, sh->s
      - replace diacritics
      - collapse adjacent equal consonants
      - drop vowels and semi-vowels
    """
    s = s.lower()
    # drop sub-script and ASCII digits
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    s = "".join(c for c in s if not c.isdigit())
    # drop syllable-boundary chars
    s = s.replace("-", "").replace("*", "").replace("+", "")
    # digraph -> single-char normalisation
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    # diacritics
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


# =====================================================================
# 2. CORPUS DEFINITIONS
# =====================================================================
# LinA-LIBATION  (R257; 51 tokens; lifted verbatim from R263 / R283)
LIBATION_TOKENS: List[str] = [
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


# LinA-ADMIN  (R270 top-50 admin inventory)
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


# Hattic-cult lexicon (R263 ~80 tokens, lifted to bare forms)
HATTIC_CULT: List[str] = [
    # Theonyms
    "Eshtan", "Estan", "Wurushemu", "Wurunshemu", "Taru", "Kashku",
    "Kasku", "Telipinu", "Telepinu", "Halmashuit", "Halmashuitt",
    "Hashshushar", "Hashshushara", "Kataha", "Inara", "Inaras",
    "Mezzulla", "Hilashshi", "Tasimmet", "Shulinkatte", "Hapantali",
    "Hannahanna", "Lelwani", "Zithariya", "Pirinkir",
    # Cult nouns
    "ahapi", "ahap", "zappina", "takeha", "luliya", "parsuna",
    "parshuna", "tarwana", "tabarna", "hilammar", "karimna",
    "ishpant", "zalha", "teshepi", "tipina", "pinu", "kappi",
    "zarawana", "hashap", "zinar", "huppar", "nikmant",
    # Cult verbs
    "arinniti", "taua", "wahnu", "piaski", "zahanai", "kappinu",
    "uppanu", "hassu", "haspi",
    # Toponyms
    "Hatti", "Hattusa", "Hattus", "Arinna", "Arina", "Nerik",
    "Nirik", "Ankuwa", "Zalpa", "Zalpuwa", "Tuhumiyara",
    "Hahharwa", "Karahna", "Tahurpa",
    # Royal
    "katte", "kattah", "taunarnu", "labarna", "tawananna",
    # Epithets
    "urunza", "dahapi", "tahattanu", "ishduwa", "waashul",
    "hashushshar", "zashapuna", "zilipuri",
]


# Luwic-cult lexicon  (R263 ~130 tokens lifted to bare forms)
LUWIC_CULT: List[str] = [
    # Theonyms
    "Tarhunzas", "Tarhunt", "Tarhunta", "Tarhuwant", "Trqqas",
    "Runtiyas", "Runt", "Kruntiya", "Sanda", "Sandas", "Iyamassis",
    "Karhuhas", "Kubaba", "Kubabas", "Kuwapis", "Apaliunas", "Pirwa",
    "Pirwas", "Malis", "Malliya", "Hipatu", "Hebatu", "Sarruma",
    "Sharruma", "Lelwani", "Pihassassi", "Maliya", "Hapantali",
    "Lefs", "Levs", "Artimu", "Artimus", "Pldans", "Kandawls",
    "Trojan",
    # Cult nouns
    "massana", "massanis", "massanassa", "masan", "kuwarsa",
    "kuwarsah", "warwalan", "warwalassa", "uralli", "urallassa",
    "zalla", "tipas", "hutarla", "tappassi", "titansa", "malhassa",
    "parna", "parnassa", "alala", "piha", "waliya", "luwa",
    "nakkussi", "salahsa", "upati", "zursa", "dupaduparsa",
    "zaparha", "hararna", "hulali", "warpa", "titaimi",
    # Cult verbs
    "uppa", "piya", "anta", "hwa", "waliya", "luwa", "massanahit",
    "dupi", "hilana", "ishuwa", "titai", "warpa", "hulali",
    "kuwarsah", "hassa",
    # Toponyms
    "Lukka", "Lukkas", "Wilusa", "Wilusas", "Apasa", "Apasas",
    "Millawanda", "Milawatas", "Karkisa", "Karkisas", "Masa",
    "Pisidia", "Tarhuntassa", "Kizzuwatna", "Hattusa", "Sardis",
    "Hyllus", "Kaikos", "Karkemish", "Maliya", "Saputa", "Tarsa",
    "Pina", "Pinara", "Telmessos", "Limyra", "Xanthos", "Patara",
    "Idrias", "Mylasa", "Kaunos",
    # Royal / epithets
    "hantawat", "hantawatis", "kuna", "urhi", "ura", "uras",
    "parnili", "annan", "tatis", "nakkis", "pihammas", "walwannis",
    "kummiyas", "hashshu", "sarli", "muwa", "muwattalli",
]


# Hittite-Luwian-place  (R251 Hittite + Luwian TOPONYM + ADMIN
# subset; bare forms; admin and toponym only)
HIT_LUW_PLACE: List[str] = [
    # Hittite TOPONYM
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # Hittite ADMIN
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "auriyas", "antuhsa", "halugatalla", "hattalwa", "ishiul",
    "lingai", "akkala", "uppessar", "sahhan", "luzzi", "tuzziya",
    "hatreshar", "gulashan", "nakkussi",
    # Luwian TOPONYM
    "Apasa", "Wilusa", "Millawanda", "Lukka", "Karkisa", "Masa",
    "Arzawa", "Mira", "Seha", "Tarhuntassa", "Kizzuwatna",
    "Kummanni", "Tarsa", "Pinara", "Xanthos", "Patara", "Telmessos",
    "Limyra", "Mylasa", "Kaunos", "Sardis", "Hyllus", "Kaikos",
    "Karkemish", "Idrias",
]


# Pre-Greek Aegean Local  (R278 / R283 33-floor list, bare forms)
PREGREEK_AEGEAN: List[str] = [
    "elaion", "elaia", "oinos", "krokos", "rhodon", "narkissos",
    "hyakinthos", "kuparissos", "daphne", "kissos", "thymos",
    "erebinthos", "asaminthos", "labrys", "plinthos", "kithara",
    "phorminx", "smaragdos", "chiton", "megaron", "thalamos",
    "pyrgos", "akropolis", "thalassa", "pontos", "kolpos",
    "akoluthos", "therapon", "anaktoron", "temenos", "Korinthos",
    "Tiryns", "Parnassos", "Halikarnassos", "Olympos", "gerontos",
    "anax", "basileus",
]


# Tyrsenian-distinctive  (R278 / R283 40-floor list, bare forms)
TYRSENIAN_DISTINCTIVE: List[str] = [
    "avils", "avil", "sealchls", "lupu", "lupuce", "svalce",
    "zilach", "zilath", "maruchva", "camthi", "purthne", "lauchum",
    "clan", "sech", "puia", "nefts", "tinia", "menerva", "turan",
    "fufluns", "nethuns", "voltumna", "selvans", "vegoia", "tages",
    "velch", "aiseras", "turuce", "muluvanece", "suthina", "fanu",
    "flerchva", "larth", "laris", "arnth", "vel", "tarchu",
    "holaies", "naphoth", "ziazi", "ziazi2", "soromsh", "aviz",
    "sialchveiz", "sialchvis", "evistho", "tavarsio", "morinail",
    "vanalasial", "aker", "heloke", "piti", "kusi", "trinaxe",
    "pitanu", "velthina",
]


# Cycladic-distinctive  (R283 51-floor list, bare forms)
CYCLADIC_DISTINCTIVE: List[str] = [
    # BA placenames
    "Akrotiri", "Phylakopi", "Chalandriani", "Skarkos", "Kavos",
    "Daskaleio", "Kastri", "Grotta", "Korphi", "Spedos",
    "Plastiras", "Pelos", "Lakkoudes", "Apeiranthos", "Marpissa",
    "Marathi",
    # Cult mountains
    "Kynthos", "Profitis", "Kounados", "Zas", "Marpessa", "Elias",
    # Figurines
    "Dokathismata", "Koumasa", "Kapsala", "Goulandris", "harpist",
    "lyrist",
    # Fresco motifs
    "pirsouli", "krinos", "papyros", "antilope", "delphis",
    "monkey_blue", "xoanon",
    # Pottery
    "teganon", "kantharos", "amphora", "askos", "pithoeides",
    "kyathos",
    # Rivers / promontories
    "Kykladnos", "Phterolakkos", "Apolakkia", "Aspronisi",
    "Therasia", "Palaia", "Strongyle",
    # Pre-Greek (Cyc-attested)
    "Ariadne", "Dionysos", "Leto", "Apollon", "Artemis", "Theseus",
    "Pelasgoi", "Karthaia", "Koressos", "Ioulis", "Poiessa",
]


# Sumerian-Akkadian combined  (R252; 80+80 = 160 entries; pulled out as
# bare Sumerian forms PLUS Akkadian reflexes; both contribute to the
# n-gram profile of the Mesopotamian "negative control" zone)
SUMERIAN_AKKADIAN: List[str] = [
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


# =====================================================================
# 3.  CORPUS REGISTRATION
# =====================================================================
LINA_CORPORA: Dict[str, List[str]] = {
    "LinA-LIBATION": LIBATION_TOKENS,
    "LinA-ADMIN":    ADMIN_TOKENS,
    "LinA-ALL":      LIBATION_TOKENS + ADMIN_TOKENS,
}

CANDIDATE_CORPORA: Dict[str, List[str]] = {
    "Hattic-cult":            HATTIC_CULT,
    "Luwic-cult":             LUWIC_CULT,
    "Hittite-Luwian-place":   HIT_LUW_PLACE,
    "Pre-Greek-Aegean-Local": PREGREEK_AEGEAN,
    "Tyrsenian-distinctive":  TYRSENIAN_DISTINCTIVE,
    "Cycladic-distinctive":   CYCLADIC_DISTINCTIVE,
    "Sumerian-Akkadian":      SUMERIAN_AKKADIAN,
}


# =====================================================================
# 4.  N-GRAM EXTRACTION  (per token, then summed; uses sentinel
#     boundaries '#...#' so initial / final positions are encoded)
# =====================================================================
SENTINEL = "#"


def ngrams_from_skeletons(tokens: List[str], n: int) -> Counter:
    """Build n-gram counts across all tokens.  Each token's skeleton
    is bracketed by SENTINEL on both sides so initial / final
    consonants are encoded.  Tokens with empty skeletons are skipped.
    """
    counter: Counter = Counter()
    for tok in tokens:
        skel = skeleton(tok)
        if not skel:
            continue
        framed = SENTINEL + skel + SENTINEL
        if len(framed) < n:
            continue
        for i in range(len(framed) - n + 1):
            counter[framed[i:i + n]] += 1
    return counter


def normalise(counter: Counter) -> Dict[str, float]:
    total = sum(counter.values())
    if total == 0:
        return {}
    return {k: v / total for k, v in counter.items()}


def laplace_distribution(counter: Counter,
                         alphabet: List[str],
                         alpha: float = 1.0) -> Dict[str, float]:
    """Laplace-smooth a counter against a shared alphabet of n-grams."""
    V = len(alphabet)
    total = sum(counter.values())
    denom = total + alpha * V
    out: Dict[str, float] = {}
    for ng in alphabet:
        out[ng] = (counter.get(ng, 0) + alpha) / denom
    return out


# =====================================================================
# 5.  DISTANCE METRICS
# =====================================================================
def kl_divergence(p: Dict[str, float],
                  q: Dict[str, float]) -> float:
    """KL(p || q) in nats.  Requires p and q on the same support."""
    kl = 0.0
    for ng, pv in p.items():
        if pv <= 0:
            continue
        qv = q.get(ng, 0.0)
        if qv <= 0:
            # Should not happen with Laplace smoothing; treat as huge
            kl += pv * 50.0
            continue
        kl += pv * math.log(pv / qv)
    return kl


def chi_square_bigram(c1: Counter, c2: Counter) -> Tuple[float, int]:
    """Chi-square statistic on two bigram count distributions.

    Returns (chi2, df).  Uses pooled expected frequencies under the
    null that both samples are drawn from the same multinomial.
    Cells with pooled expected count < 1 are dropped (sparse-cell
    safety).
    """
    keys = set(c1.keys()) | set(c2.keys())
    n1 = sum(c1.values())
    n2 = sum(c2.values())
    N = n1 + n2
    if N == 0:
        return 0.0, 0
    chi2 = 0.0
    df = 0
    for k in keys:
        o1 = c1.get(k, 0)
        o2 = c2.get(k, 0)
        e1 = (o1 + o2) * n1 / N
        e2 = (o1 + o2) * n2 / N
        if e1 < 1.0 or e2 < 1.0:
            continue
        chi2 += (o1 - e1) ** 2 / e1
        chi2 += (o2 - e2) ** 2 / e2
        df += 1
    df = max(0, df - 1)
    return chi2, df


def chi2_pvalue_wilson(chi2: float, df: int) -> float:
    """Wilson-Hilferty p-value approximation for chi-square."""
    if chi2 <= 0 or df <= 0:
        return 1.0
    x = chi2 / df
    h = 2.0 / (9.0 * df)
    z = (x ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    return 0.5 * math.erfc(z / math.sqrt(2.0))


# =====================================================================
# 6.  Z-SCORE BY PERMUTATION
# =====================================================================
def shuffled_skeleton_corpus(tokens: List[str],
                             rng: random.Random) -> List[str]:
    """Return tokens whose skeletons have been character-shuffled.
    Each token's skeleton characters are permuted in place; vowels
    are not introduced or removed.  This destroys phonotactic
    structure but preserves marginal consonant frequencies."""
    out = []
    for tok in tokens:
        sk = skeleton(tok)
        if not sk:
            out.append(tok)
            continue
        chars = list(sk)
        rng.shuffle(chars)
        out.append("".join(chars))
    return out


def shuffled_kl_distribution(tokens_lina: List[str],
                             cand_dist: Dict[str, float],
                             alphabet: List[str],
                             n_perm: int,
                             seed: int = 0) -> Tuple[float, float, List[float]]:
    """Return (mean, std, samples) of KL(shuffled || cand) over n_perm
    random shuffles of LinA skeletons."""
    rng = random.Random(seed)
    samples = []
    for _ in range(n_perm):
        shuffled = shuffled_skeleton_corpus(tokens_lina, rng)
        c = ngrams_from_skeletons(shuffled, 2)
        d = laplace_distribution(c, alphabet, alpha=1.0)
        samples.append(kl_divergence(d, cand_dist))
    if not samples:
        return 0.0, 0.0, []
    mu = sum(samples) / len(samples)
    var = sum((x - mu) ** 2 for x in samples) / len(samples)
    return mu, math.sqrt(var), samples


# =====================================================================
# 7.  ALPHABET CONSTRUCTION
# =====================================================================
def build_alphabet(all_corpora: List[List[str]], n: int) -> List[str]:
    """Union of all n-grams observed in any corpus, used as the shared
    Laplace-smoothing support."""
    s: set = set()
    for corpus in all_corpora:
        c = ngrams_from_skeletons(corpus, n)
        s.update(c.keys())
    return sorted(s)


# =====================================================================
# 8.  REPORTING UTILITIES
# =====================================================================
def top_ngrams(counter: Counter, k: int = 10) -> List[Tuple[str, int]]:
    return sorted(counter.items(), key=lambda kv: -kv[1])[:k]


# =====================================================================
# 9.  BAYESIAN UPDATE (CONSERVATIVE)
# =====================================================================
# L1 prior (from R275 / R283 / R269):
L1_PRIOR: Dict[str, float] = {
    "H_TYR_AEGEAN":  0.3341,
    "H_AEG_LOCAL":   0.2904,
    "H_TYR_ITALIC":  0.1432,
    "H_TYR_OTHER":   0.1326,
    "H_STEPPE":      0.0998,
}

# L2 prior (R260 / R263):
L2_PRIOR: Dict[str, float] = {
    "H_HATTIC":   0.4177,
    "H_LUWIAN":   0.1811,
    "H_HITTITE":  0.1420,
    "H_HURRIAN":  0.1100,
    "H_OTHER":    0.1492,
}


def renormalise(d: Dict[str, float]) -> Dict[str, float]:
    s = sum(d.values())
    if s <= 0:
        return d
    return {k: v / s for k, v in d.items()}


def bayesian_update_lr(prior: Dict[str, float],
                       lr_per_hypothesis: Dict[str, float]
                       ) -> Dict[str, float]:
    """Apply LR per hypothesis and renormalise."""
    raw = {h: prior[h] * lr_per_hypothesis.get(h, 1.0) for h in prior}
    return renormalise(raw)


# =====================================================================
# 10. MAIN
# =====================================================================
def main() -> None:
    lines: List[str] = []
    p = lines.append

    p("=" * 72)
    p("R285 PHONOTACTIC TYPE-FREQUENCY TEST")
    p("    KL-divergence + chi-square + z-score (permutation null)")
    p("    Independent of the R273-symmetric skeleton matcher")
    p("=" * 72)
    p("")

    # --- 10.1  CORPUS PREP ---
    p("-" * 72)
    p("CORPUS SIZES (token counts ; skeleton-non-empty counts)")
    p("-" * 72)
    all_corpora_for_alphabet: List[List[str]] = []
    for name, toks in LINA_CORPORA.items():
        valid = [t for t in toks if skeleton(t)]
        p(f"  {name:30s}  N_tokens={len(toks):4d}  N_valid_skel={len(valid):4d}")
        all_corpora_for_alphabet.append(toks)
    for name, toks in CANDIDATE_CORPORA.items():
        valid = [t for t in toks if skeleton(t)]
        p(f"  {name:30s}  N_tokens={len(toks):4d}  N_valid_skel={len(valid):4d}")
        all_corpora_for_alphabet.append(toks)
    p("")

    # --- 10.2  N-GRAM EXTRACTION ---
    p("-" * 72)
    p("TOP-10 BIGRAMS BY CORPUS  (frame char '#' = word boundary)")
    p("-" * 72)
    ngram_counts_1: Dict[str, Counter] = {}
    ngram_counts_2: Dict[str, Counter] = {}
    ngram_counts_3: Dict[str, Counter] = {}
    for label, toks in (list(LINA_CORPORA.items())
                        + list(CANDIDATE_CORPORA.items())):
        c1 = ngrams_from_skeletons(toks, 1)
        c2 = ngrams_from_skeletons(toks, 2)
        c3 = ngrams_from_skeletons(toks, 3)
        ngram_counts_1[label] = c1
        ngram_counts_2[label] = c2
        ngram_counts_3[label] = c3
        top = top_ngrams(c2, 10)
        p(f"  {label}")
        p("    "
          + "  ".join(f"{ng:>4s}:{cnt:3d}" for ng, cnt in top))
    p("")

    p("-" * 72)
    p("TOP-10 TRIGRAMS BY CORPUS")
    p("-" * 72)
    for label, _ in (list(LINA_CORPORA.items())
                     + list(CANDIDATE_CORPORA.items())):
        c3 = ngram_counts_3[label]
        top = top_ngrams(c3, 10)
        p(f"  {label}")
        p("    "
          + "  ".join(f"{ng:>5s}:{cnt:3d}" for ng, cnt in top))
    p("")

    # --- 10.3  ALPHABETS ---
    alphabet_1 = build_alphabet(all_corpora_for_alphabet, 1)
    alphabet_2 = build_alphabet(all_corpora_for_alphabet, 2)
    alphabet_3 = build_alphabet(all_corpora_for_alphabet, 3)
    p("-" * 72)
    p("SHARED N-GRAM ALPHABET SIZES")
    p("-" * 72)
    p(f"  |alphabet_1| = {len(alphabet_1)}")
    p(f"  |alphabet_2| = {len(alphabet_2)}")
    p(f"  |alphabet_3| = {len(alphabet_3)}")
    p("")

    # Smoothed distributions for each corpus on each alphabet
    dist_1: Dict[str, Dict[str, float]] = {}
    dist_2: Dict[str, Dict[str, float]] = {}
    dist_3: Dict[str, Dict[str, float]] = {}
    for label in list(LINA_CORPORA) + list(CANDIDATE_CORPORA):
        dist_1[label] = laplace_distribution(ngram_counts_1[label],
                                             alphabet_1, alpha=1.0)
        dist_2[label] = laplace_distribution(ngram_counts_2[label],
                                             alphabet_2, alpha=1.0)
        dist_3[label] = laplace_distribution(ngram_counts_3[label],
                                             alphabet_3, alpha=1.0)

    # --- 10.4  KL + CHI-SQUARE ---
    p("-" * 72)
    p("KL-DIVERGENCE (LinA || Candidate)  [nats; lower = closer]")
    p("-" * 72)
    p(f"  {'LinA corpus':16s} {'Candidate':28s}"
      f" {'KL_1g':>8s} {'KL_2g':>8s} {'KL_3g':>8s}")
    kl_results: Dict[str, Dict[str, Dict[str, float]]] = {}
    for lina_name in LINA_CORPORA:
        kl_results[lina_name] = {}
        for cand_name in CANDIDATE_CORPORA:
            kl1 = kl_divergence(dist_1[lina_name], dist_1[cand_name])
            kl2 = kl_divergence(dist_2[lina_name], dist_2[cand_name])
            kl3 = kl_divergence(dist_3[lina_name], dist_3[cand_name])
            kl_results[lina_name][cand_name] = {
                "kl_1g": kl1, "kl_2g": kl2, "kl_3g": kl3,
            }
            p(f"  {lina_name:16s} {cand_name:28s}"
              f" {kl1:8.4f} {kl2:8.4f} {kl3:8.4f}")
        p("")

    p("-" * 72)
    p("CHI-SQUARE on BIGRAM counts  (LinA vs Candidate)")
    p("    Yates-uncorrected; sparse cells (E<1) dropped.")
    p("-" * 72)
    p(f"  {'LinA corpus':16s} {'Candidate':28s}"
      f" {'chi2':>8s} {'df':>4s} {'p':>8s}")
    chi2_results: Dict[str, Dict[str, Tuple[float, int, float]]] = {}
    for lina_name, lina_toks in LINA_CORPORA.items():
        chi2_results[lina_name] = {}
        c_lina = ngram_counts_2[lina_name]
        for cand_name in CANDIDATE_CORPORA:
            c_cand = ngram_counts_2[cand_name]
            chi2, df = chi_square_bigram(c_lina, c_cand)
            pval = chi2_pvalue_wilson(chi2, df) if df > 0 else 1.0
            chi2_results[lina_name][cand_name] = (chi2, df, pval)
            p(f"  {lina_name:16s} {cand_name:28s}"
              f" {chi2:8.2f} {df:4d} {pval:8.4f}")
        p("")

    # --- 10.5  Z-SCORE BY PERMUTATION ---
    p("-" * 72)
    p("Z-SCORE OF KL(LinA || Candidate) AGAINST SHUFFLED-LinA NULL")
    p("    Null: 2000 character-shuffled permutations of each LinA")
    p("    corpus's skeleton tokens (preserves marginal 1-gram")
    p("    frequencies; destroys phonotactic STRUCTURE).")
    p("    z = (KL_observed - mu_null) / sigma_null.")
    p("    NEGATIVE z = LinA is closer to candidate than random.")
    p("-" * 72)
    n_perm = 2000
    z_results: Dict[str, Dict[str, float]] = {}
    for lina_name, lina_toks in LINA_CORPORA.items():
        z_results[lina_name] = {}
        p(f"  {lina_name}")
        for cand_name, cand_toks in CANDIDATE_CORPORA.items():
            mu, sigma, _ = shuffled_kl_distribution(
                lina_toks,
                dist_2[cand_name],
                alphabet_2,
                n_perm=n_perm,
                seed=hash((lina_name, cand_name)) & 0xFFFFFFFF,
            )
            kl_obs = kl_results[lina_name][cand_name]["kl_2g"]
            if sigma > 0:
                z = (kl_obs - mu) / sigma
            else:
                z = 0.0
            z_results[lina_name][cand_name] = z
            p(f"    {cand_name:28s}"
              f"  KL={kl_obs:7.4f}  mu_null={mu:7.4f}"
              f"  sigma={sigma:7.4f}  z={z:+7.3f}")
        p("")

    # --- 10.6  RANKINGS ---
    p("-" * 72)
    p("PHONOTACTIC RANKING (best = lowest KL_2g)")
    p("-" * 72)
    for lina_name in LINA_CORPORA:
        ranks = sorted(
            kl_results[lina_name].items(),
            key=lambda kv: kv[1]["kl_2g"],
        )
        p(f"  {lina_name}")
        for i, (cand_name, vals) in enumerate(ranks, 1):
            kl2 = vals["kl_2g"]
            z = z_results[lina_name][cand_name]
            p(f"    {i}. {cand_name:28s}  KL_2g={kl2:7.4f}  z={z:+7.3f}")
        p("")

    # --- 10.7  BAYESIAN UPDATE ---
    p("-" * 72)
    p("BAYESIAN UPDATE FROM PHONOTACTIC EVIDENCE  (CONSERVATIVE)")
    p("-" * 72)
    p("  LR is computed from z-score on bigram KL:")
    p("     LR = exp(-z/2)  capped to [0.5, 2.0]")
    p("  This is a DELIBERATELY GENTLE update because phonotactic")
    p("  distance is a STRUCTURAL signal, not a direct cognate signal.")
    p("")

    # Mapping from L2 hypotheses to candidate corpora
    L2_TO_CAND = {
        "H_HATTIC":  "Hattic-cult",
        "H_LUWIAN":  "Luwic-cult",
        "H_HITTITE": "Hittite-Luwian-place",
        "H_HURRIAN": None,            # no corpus in R285
        "H_OTHER":   None,
    }
    # Mapping from L1 hypotheses to candidate corpora
    L1_TO_CAND = {
        "H_TYR_AEGEAN":  "Tyrsenian-distinctive",
        "H_AEG_LOCAL":   "Pre-Greek-Aegean-Local",
        "H_TYR_ITALIC":  "Tyrsenian-distinctive",
        "H_TYR_OTHER":   "Tyrsenian-distinctive",
        "H_STEPPE":      None,
    }

    def lr_from_z(z: float) -> float:
        lr = math.exp(-z / 2.0)
        return max(0.5, min(2.0, lr))

    # L2 update from LinA-LIBATION z-scores
    z_lib = z_results["LinA-LIBATION"]
    lr_L2: Dict[str, float] = {}
    for h, cand in L2_TO_CAND.items():
        if cand is None:
            lr_L2[h] = 1.0
        else:
            lr_L2[h] = lr_from_z(z_lib[cand])
    L2_post = bayesian_update_lr(L2_PRIOR, lr_L2)
    p("  L2 PRIOR vs POSTERIOR (LinA-LIBATION phonotactic evidence)")
    p(f"  {'hypothesis':12s} {'cand':25s} {'z':>7s}"
      f" {'LR':>6s} {'prior':>7s} {'post':>7s}")
    for h in L2_PRIOR:
        cand = L2_TO_CAND.get(h, None) or "(no candidate)"
        z = z_lib.get(cand, 0.0) if cand != "(no candidate)" else 0.0
        p(f"  {h:12s} {cand:25s}"
          f" {z:+7.3f} {lr_L2[h]:6.3f}"
          f" {L2_PRIOR[h]:7.4f} {L2_post[h]:7.4f}")
    p("")

    # L1 update from LinA-ADMIN z-scores
    z_adm = z_results["LinA-ADMIN"]
    lr_L1: Dict[str, float] = {}
    for h, cand in L1_TO_CAND.items():
        if cand is None:
            lr_L1[h] = 1.0
        else:
            lr_L1[h] = lr_from_z(z_adm[cand])
    L1_post = bayesian_update_lr(L1_PRIOR, lr_L1)
    p("  L1 PRIOR vs POSTERIOR (LinA-ADMIN phonotactic evidence)")
    p(f"  {'hypothesis':14s} {'cand':25s} {'z':>7s}"
      f" {'LR':>6s} {'prior':>7s} {'post':>7s}")
    for h in L1_PRIOR:
        cand = L1_TO_CAND.get(h, None) or "(no candidate)"
        z = z_adm.get(cand, 0.0) if cand != "(no candidate)" else 0.0
        p(f"  {h:14s} {cand:25s}"
          f" {z:+7.3f} {lr_L1[h]:6.3f}"
          f" {L1_PRIOR[h]:7.4f} {L1_post[h]:7.4f}")
    p("")

    # --- 10.8  VERDICT ---
    p("-" * 72)
    p("VERDICT")
    p("-" * 72)
    # Best-fit candidates per LinA corpus
    def best_fit(lina_name: str) -> Tuple[str, float, float]:
        ranks = sorted(kl_results[lina_name].items(),
                       key=lambda kv: kv[1]["kl_2g"])
        cand, vals = ranks[0]
        return cand, vals["kl_2g"], z_results[lina_name][cand]

    lib_best = best_fit("LinA-LIBATION")
    adm_best = best_fit("LinA-ADMIN")
    all_best = best_fit("LinA-ALL")
    p(f"  LinA-LIBATION best fit: {lib_best[0]:28s}"
      f"  KL={lib_best[1]:.4f}  z={lib_best[2]:+.3f}")
    p(f"  LinA-ADMIN    best fit: {adm_best[0]:28s}"
      f"  KL={adm_best[1]:.4f}  z={adm_best[2]:+.3f}")
    p(f"  LinA-ALL      best fit: {all_best[0]:28s}"
      f"  KL={all_best[1]:.4f}  z={all_best[2]:+.3f}")
    p("")
    # Comparison: Hattic vs Luwic for libation
    # NOTE: ranking uses KL (absolute distance; lower = closer).
    # z is reported as a SECONDARY structural indicator: a
    # negative z means LinA is closer to candidate than its own
    # marginals would predict; positive z means farther.  Because
    # KL has different baselines for different candidate shapes,
    # KL and z disagree systematically; we treat KL as primary
    # for fit ranking and z as secondary for structural signal.
    hattic_lib_kl = kl_results["LinA-LIBATION"]["Hattic-cult"]["kl_2g"]
    luwic_lib_kl  = kl_results["LinA-LIBATION"]["Luwic-cult"]["kl_2g"]
    hattic_lib_z  = z_results["LinA-LIBATION"].get("Hattic-cult", 0.0)
    luwic_lib_z   = z_results["LinA-LIBATION"].get("Luwic-cult", 0.0)
    p("  L2 differential (libation):")
    p(f"    Hattic-cult :  KL_2g={hattic_lib_kl:.4f}  z={hattic_lib_z:+.3f}")
    p(f"    Luwic-cult  :  KL_2g={luwic_lib_kl:.4f}  z={luwic_lib_z:+.3f}")
    if hattic_lib_kl < luwic_lib_kl:
        p("    -> Hattic fits LinA-LIBATION phonotactic shape BETTER")
        p(f"       (KL_2g delta = {luwic_lib_kl - hattic_lib_kl:.4f}).")
    elif luwic_lib_kl < hattic_lib_kl:
        p("    -> Luwic fits LinA-LIBATION phonotactic shape BETTER")
        p(f"       (KL_2g delta = {hattic_lib_kl - luwic_lib_kl:.4f}).")
    else:
        p("    -> Tie (within rounding).")
    p("")
    # Comparison: Pre-Greek vs Tyrsenian vs Cycladic for admin
    pg_adm_kl = kl_results["LinA-ADMIN"]["Pre-Greek-Aegean-Local"]["kl_2g"]
    ty_adm_kl = kl_results["LinA-ADMIN"]["Tyrsenian-distinctive"]["kl_2g"]
    cy_adm_kl = kl_results["LinA-ADMIN"]["Cycladic-distinctive"]["kl_2g"]
    pg_adm_z = z_results["LinA-ADMIN"].get("Pre-Greek-Aegean-Local", 0.0)
    ty_adm_z = z_results["LinA-ADMIN"].get("Tyrsenian-distinctive", 0.0)
    cy_adm_z = z_results["LinA-ADMIN"].get("Cycladic-distinctive", 0.0)
    p("  L1 differential (admin):")
    p(f"    Pre-Greek-Aegean-Local :  KL_2g={pg_adm_kl:.4f}  z={pg_adm_z:+.3f}")
    p(f"    Tyrsenian-distinctive  :  KL_2g={ty_adm_kl:.4f}  z={ty_adm_z:+.3f}")
    p(f"    Cycladic-distinctive   :  KL_2g={cy_adm_kl:.4f}  z={cy_adm_z:+.3f}")
    pieces = sorted(
        [("Pre-Greek-Aegean-Local", pg_adm_kl),
         ("Tyrsenian-distinctive",  ty_adm_kl),
         ("Cycladic-distinctive",   cy_adm_kl)],
        key=lambda kv: kv[1],
    )
    p(f"    -> Best phonotactic fit on admin (by KL): {pieces[0][0]}")
    p("")

    # Sumerian-Akkadian negative-control sanity check
    sa_kl_lib = kl_results["LinA-LIBATION"]["Sumerian-Akkadian"]["kl_2g"]
    sa_kl_adm = kl_results["LinA-ADMIN"]["Sumerian-Akkadian"]["kl_2g"]
    sa_z_lib = z_results["LinA-LIBATION"].get("Sumerian-Akkadian", 0.0)
    sa_z_adm = z_results["LinA-ADMIN"].get("Sumerian-Akkadian", 0.0)
    # Where does Sumerian-Akkadian rank?
    lib_ranks = sorted(kl_results["LinA-LIBATION"].items(),
                       key=lambda kv: kv[1]["kl_2g"])
    adm_ranks = sorted(kl_results["LinA-ADMIN"].items(),
                       key=lambda kv: kv[1]["kl_2g"])
    sa_lib_rank = next((i for i, (c, _) in enumerate(lib_ranks, 1)
                        if c == "Sumerian-Akkadian"), -1)
    sa_adm_rank = next((i for i, (c, _) in enumerate(adm_ranks, 1)
                        if c == "Sumerian-Akkadian"), -1)
    n_cand = len(CANDIDATE_CORPORA)
    p("  Sumerian-Akkadian (NEGATIVE control; Mesopotamian, geographically")
    p("  and genealogically far from LinA).  EXPECTATION: Sumerian-")
    p("  Akkadian should rank near the bottom of the fit table.")
    p(f"    LinA-LIBATION  KL_2g={sa_kl_lib:.4f}  z={sa_z_lib:+.3f}"
      f"  rank {sa_lib_rank}/{n_cand}")
    p(f"    LinA-ADMIN     KL_2g={sa_kl_adm:.4f}  z={sa_z_adm:+.3f}"
      f"  rank {sa_adm_rank}/{n_cand}")
    if sa_lib_rank >= n_cand - 1 and sa_adm_rank >= n_cand - 2:
        p("    -> Negative control PASSES: Sumerian-Akkadian sits at")
        p("       or near the bottom of the rank table.")
    elif sa_lib_rank >= (n_cand + 1) // 2 + 1 \
            and sa_adm_rank >= (n_cand + 1) // 2 + 1:
        p("    -> Negative control PARTIALLY PASSES: Sumerian-Akkadian is")
        p("       in the lower half of the rank table on both registers,")
        p("       but not strictly at the bottom.  This is consistent")
        p("       with phonotactic distance being a NOISY signal.")
    else:
        p("    -> Negative control RAISES CONCERN: Sumerian-Akkadian")
        p("       ranks above the lower half on at least one register.")
        p("       Interpret all other distances with caution; the")
        p("       phonotactic signal may not robustly distinguish")
        p("       genuinely-distant substrates from candidate-area ones.")
    p("")

    # --- 10.9  CAVEATS ---
    p("-" * 72)
    p("CAVEATS")
    p("-" * 72)
    p("  1. ORTHOGRAPHIC ASYMMETRY: LinA tokens are CV-syllabic,")
    p("     comparator tokens are alphabetic.  Skeleton extraction")
    p("     strips vowels uniformly, but it does NOT remove the")
    p("     latent CV constraint on which consonants can occur in")
    p("     which positions of a LinA token (e.g. no clusters).")
    p("     This biases LinA bigrams toward sparse, simple inventories.")
    p("  2. SMALL SAMPLE: token counts 30-160 per corpus; KL-")
    p("     divergence is biased on small samples even with Laplace.")
    p("  3. TYPE-FREQUENCY ONLY: token-frequency weighting is not")
    p("     used (each unique token contributes equally).  This is")
    p("     appropriate for substrate comparison but is one design")
    p("     choice among several.")
    p("  4. THE PHONOTACTIC SIGNAL IS WEAKER THAN COGNATE SIGNALS.")
    p("     The Bayesian update applied here is intentionally")
    p("     gentle (LR capped at [0.5, 2.0]).  Treat the resulting")
    p("     posteriors as INCREMENTAL evidence, not as decisive.")
    p("  5. The comparator inventories were CURATED for cognate")
    p("     matching (R263/R278/R283), not as random samples of")
    p("     their respective languages.  Their phonotactic profiles")
    p("     therefore over-represent cult / toponym / admin")
    p("     registers and may not reflect the general phonotactics")
    p("     of Hattic, Luwic, Pre-Greek, Tyrsenian, or Cycladic")
    p("     speech.")
    p("  6. The shuffled-corpus null preserves 1-gram marginals.")
    p("     It tests whether LinA's BIGRAM structure is closer to")
    p("     a candidate than a structureless permutation of LinA")
    p("     would be.  This is a phonotactic-STRUCTURE null, not a")
    p("     random-character null.")
    p("")
    p("=" * 72)
    p("END R285")
    p("=" * 72)

    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_PATH}")


if __name__ == "__main__":
    main()
