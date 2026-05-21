"""
R227 -- GA v4: CLUSTER-CONSTRAINED DECIPHERMENT
==============================================================================

Hypothesis
----------
R221 GA v3 stalled (0/25 sign convergence, fitness inside random null).
R225/R226 showed that admin-token CO-OCCURRENCE clusters DO recover useful
structural roles (personnel / commodity / header / place) for opaque tokens.

This script extends R221's substrate-anchored GA by adding CLUSTER-AWARE
fitness penalties.  The idea: if KI-RO, KU-PA3-NU, MA-DI, etc. cluster as
PERSONNEL by co-occurrence (R225/R226), then any genome that renders these
into NOT-personal-name-shaped strings is penalised.  Likewise, commodity
cluster tokens should look commodity-like (matchable to wheat / wine / oil
vocabulary), and header cluster tokens should look header-like.

Cluster sources (R226 high-confidence assignments):
  PERSONNEL: A-DU, KU-PA3-NU, DA-RE, MA-DI, KU-NI-SU, JE-DI, DA-RI-DA,
             KI-DA-RO, PA, DI, MA
  HEADER   : *21F-TU-NE, PI-TA-KA-SE, KA-U-DE-TA, TE, [3/4]
  COMMODITY: KU-RO, KI-RO, SA-RU, PA-JA-RE, DA-QE-RA, PO-TO-KU-RO,
             MA-KA-RI-TE, PA-I-TO, SA-RA2
  PLACE    : SU-KI-RI-TA, SE-TO-I-JA

Note: many of these are FUNCTIONAL labels (KU-RO = 'total', KI-RO = 'deficit')
not biological roles, so the cluster label is an admin-DOMAIN bucket.

New fitness component (cluster_pen):
  PENALTY if a cluster-assigned token, when rendered with the current genome,
  produces a string whose shape is INCOMPATIBLE with its cluster role.
  Compatibility is a heuristic:
    PERSONNEL : 2-4 syllables, mostly CV, no logogram chars
    HEADER    : 1-2 syllables, may end in -RE / -TE / -NA (admin suffixes)
    COMMODITY : 1-3 syllables, may match Myc-Greek admin vocabulary
                (wono, sito, erawo, meri, panto, tosos, didoti...)
    PLACE     : 2-4 syllables, ends in -TO / -SO / -NI / -JA / -TA / -RA

The fitness function adds:
  f_cluster: +1 per cluster-role token whose rendering matches its expected
             shape profile.  Subtract the chance-baseline cluster hit count.

VERDICT criteria:
  - GA v4 best > random-init two-sigma                => marginal signal
  - GA v4 sign-convergence > R221 (0/25)              => structural recovery
  - Otherwise                                         => no improvement
                                                         from cluster prior

Stdlib only.  No PYTHONIOENCODING prefix.
Output: r227_ga_v4_cluster_constrained_results.txt
"""
from __future__ import annotations

import datetime
import json
import random
import re
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r227_ga_v4_cluster_constrained_results.txt"

# ---------------------------------------------------------------------------
# 1.  ANCHORED SIGN TABLE (R175 / R221 identical)
# ---------------------------------------------------------------------------
ANCHORED_SIGNS = [
    ("AB08",  "A"), ("AB38",  "E"), ("AB28",  "I"), ("AB61",  "O"), ("AB10",  "U"),
    ("AB01",  "DA"), ("AB45",  "DE"), ("AB07",  "DI"), ("AB51",  "DU"),
    ("AB57",  "JA"), ("AB46",  "JE"),
    ("AB77",  "KA"), ("AB44",  "KE"), ("AB67",  "KI"), ("AB70",  "KO"), ("AB81",  "KU"),
    ("AB80",  "MA"), ("AB13",  "ME"), ("AB73",  "MI"), ("AB23",  "MU"),
    ("AB06",  "NA"), ("AB24",  "NE"), ("AB30",  "NI"), ("AB55",  "NU"),
    ("AB03",  "PA"), ("AB39",  "PI"), ("AB11",  "PO"), ("AB50",  "PU"),
    ("AB16",  "QA"), ("AB78",  "QE"), ("AB21",  "QI"),
    ("AB60",  "RA"), ("AB27",  "RE"), ("AB53",  "RI"), ("AB02",  "RO"), ("AB26",  "RU"),
    ("AB31",  "SA"), ("AB09",  "SE"), ("AB41",  "SI"), ("AB58",  "SU"),
    ("AB59",  "TA"), ("AB04",  "TE"), ("AB37",  "TI"), ("AB05",  "TO"), ("AB69",  "TU"),
    ("AB54",  "WA"), ("AB40",  "WI"), ("AB75",  "WE"),
    ("AB17",  "ZA"), ("AB74",  "ZE"), ("AB20",  "ZO"),
]
ANCHORED_VAL = {ab: v for ab, v in ANCHORED_SIGNS}
ANCHORED_VALUES = set(ANCHORED_VAL.values())

UN_ANCHORED_SIGNS = [
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316",
    "*317", "*318", "*319", "*320", "*321", "*322", "*323",
    "*324", "*325", "*326", "*329",
]
N_UN_ANCHORED = len(UN_ANCHORED_SIGNS)

LA_VOWELS = ["A", "E", "I", "O", "U"]
LA_CONSONANTS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
GENOME_VALUES: list[str] = []
for c in LA_CONSONANTS:
    for v in LA_VOWELS:
        gv = c + v
        if gv:
            GENOME_VALUES.append(gv)
for c in ["H", "Y"]:
    for v in LA_VOWELS:
        GENOME_VALUES.append(c + v)
GENOME_VALUES.append("[LOGO]")
GENOME_VALUES = sorted(set(GENOME_VALUES))
N_GENOME = len(GENOME_VALUES)

# ---------------------------------------------------------------------------
# 2.  CORPUS LOADER + CLEAN-CORE CLASSIFIER (R175/R221-identical, minimal)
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


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure_syls)


def classify_lexeme(lex: str) -> tuple[str, str]:
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "R53 ledger Tyr-flag=N"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme"
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY", f"STRICT case suffix -{last}"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL", f"LOOSE case suffix -{last}"
    if "SA-SA-RA" in lex:
        return "HEAVY", "theonym SA-SA-RA family"
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY", f"contains {cog}"
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL", "R53 ledger cultic/prestige/technical"
    if syl_lexeme_filter(lex):
        return "CLEAN", "no Tyr marker, pure syllabic"
    return "UNCLASSIFIED", "non-pure-syllabic or under-length"


def load_corpus_tokens() -> Counter:
    with CORPUS.open("r", encoding="utf-8") as f:
        data = json.load(f)
    tok_counts: Counter = Counter()
    for _insc_name, insc in data.items():
        tws = insc.get("transliteratedWords") or []
        for w in tws:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip()
            if not w:
                continue
            if re.match(r"^\d+$", w):
                continue
            if not re.search(r"[A-Za-z]", w):
                continue
            w = w.replace("₂", "2").replace("₃", "3").upper()
            tok_counts[w] += 1
    return tok_counts


# ---------------------------------------------------------------------------
# 3.  CANDIDATE LEXICONS (R221-identical)
# ---------------------------------------------------------------------------
MYC_ADMIN = {
    "wanaka": "king",
    "anaka":  "king-j-loss",
    "rawageta": "leader",
    "telesta": "official",
    "damo":    "community",
    "dama":    "community-var",
    "korete":  "governor",
    "porokorete": "sub-governor",
    "eqeta":   "follower",
    "doero":   "slave",
    "qasireu": "chieftain",
    "siton":   "wheat",
    "sito":    "wheat",
    "wono":    "wine",
    "erawo":   "olive-oil",
    "meri":    "honey",
    "kunos":   "dog",
    "panto":   "all-total",
    "polus":   "much",
    "tosos":   "so-much",
    "didoti":  "gives",
    "edoke":   "gave",
    "konoso":  "Knossos",
    "paito":   "Phaistos",
    "kudonia": "Kydonia",
    "amniso":  "Amnisos",
    "tulisos": "Tylissos",
    "rukito":  "Lyktos",
    "sukrita": "Sybrita",
}
ANATOLIAN = {
    "tabarna":  "Hitt-great-king",
    "labarna":  "Hitt-great-king",
    "hasusara": "Hatt-queen",
    "asasara":  "Hatt-variant",
    "narasi":   "Hatt-mountain",
    "tarhunta": "Luw-storm-god",
    "kuwanasa": "Luw-lady",
    "muwa":     "Luw-strength",
    "katte":    "Hitt-king",
    "anna":     "Hitt-mother",
    "atta":     "Hitt-father",
}
PRE_GREEK = {
    "kuparos":   "cypress",
    "krokos":    "crocus",
    "minthos":   "mint",
    "narkissos": "narcissus",
    "thalassa":  "sea",
    "korinthos": "toponym",
    "minos":     "Minos",
    "knosos":    "toponym",
    "amnisos":   "toponym",
    "tulisos":   "toponym",
}
SEMITIC = {
    "karpu":   "Ug-pitcher",
    "sesamon": "sesame",
    "samn":    "oil",
}
LEXICONS = [
    ("MYC_ADMIN", MYC_ADMIN),
    ("ANATOLIAN", ANATOLIAN),
    ("PRE_GREEK", PRE_GREEK),
    ("SEMITIC",   SEMITIC),
]

# Substrate / LB-LA pairs (R221-identical)
SUBSTRATE_TARGETS = {
    "A-TA-NA":          "Athena",
    "DI-KI-TE":         "Dikte",
    "I-DA":             "Ida",
    "I-DA-MA-TE":       "Idamate",
    "DA-MA-TE":         "Damater",
    "SA-SA-RA":         "Hasasara",
    "JA-SA-SA-RA":      "Asasara",
    "KA-NA":            "Narasi",
    "A-TA-I-*301-WA-JA": "Luwian-admin",
    "MA-RU":            "Maru",
    "SI-RU":            "Hattic-residue",
    "PA-I-TO":          "Phaistos",
    "KU-NI-SU":         "Knossos",
    "SU-KI-RI-TA":      "Sybrita",
    "SE-TO-I-JA":       "Seteia",
}
LB_LA_PAIRS = [
    ("A-TA-NA", "atana"),
    ("DI-KI-TE", "dikite"),
    ("I-DA", "ida"),
    ("DA-MA-TE", "damate"),
    ("PA-I-TO", "paito"),
    ("KU-NI-SU", "kunisu"),
    ("SU-KI-RI-TA", "sukirita"),
]

# ---------------------------------------------------------------------------
# 4.  R225 / R226 CLUSTER ASSIGNMENTS (high-confidence only)
# ---------------------------------------------------------------------------
# Per R226 functional-role inventory, confidence=high
CLUSTER_PERSONNEL = [
    # multi-syllable known forms
    "A-DU", "KU-PA3-NU", "DA-RE", "MA-DI",
    "KU-NI-SU", "JE-DI", "DA-RI-DA", "KI-DA-RO",
    # high-conf single-letter signs in personnel cluster
    "PA", "DI", "MA",
]
CLUSTER_HEADER = [
    "*21F-TU-NE", "PI-TA-KA-SE", "KA-U-DE-TA",
    "TE",
]
CLUSTER_COMMODITY = [
    "KU-RO", "KI-RO", "SA-RU", "PA-JA-RE",
    "DA-QE-RA", "PO-TO-KU-RO", "MA-KA-RI-TE",
    "PA-I-TO", "SA-RA2",
]
CLUSTER_PLACE = [
    "SU-KI-RI-TA", "SE-TO-I-JA", "KU-NI-SU", "PA-I-TO",
]

ALL_CLUSTER_TOKENS = (
    {t: "PERSONNEL" for t in CLUSTER_PERSONNEL}
    | {t: "HEADER" for t in CLUSTER_HEADER}
    | {t: "COMMODITY" for t in CLUSTER_COMMODITY}
    | {t: "PLACE" for t in CLUSTER_PLACE}
)

# ---------------------------------------------------------------------------
# 5.  PHONETIC + LEXICON-MATCH (R221-identical, minimal)
# ---------------------------------------------------------------------------
def apply_drift(phon: str) -> list[str]:
    cands = {phon}
    if phon.startswith("ja"):
        cands.add("a" + phon[2:])
        cands.add("ai" + phon[2:])
    if phon.startswith("je"):
        cands.add("e" + phon[2:])
    if phon.startswith("w"):
        cands.add(phon[1:])
    cands.add(phon.replace("r", "l"))
    if "t" in phon:
        i = phon.find("t")
        cands.add(phon[:i] + "d" + phon[i + 1:])
    if "qa" in phon:
        cands.add(phon.replace("qa", "kwa"))
        cands.add(phon.replace("qa", "pa"))
    if "qe" in phon:
        cands.add(phon.replace("qe", "kwe"))
        cands.add(phon.replace("qe", "te"))
    if "qi" in phon:
        cands.add(phon.replace("qi", "kwi"))
        cands.add(phon.replace("qi", "ti"))
    if "z" in phon:
        cands.add(phon.replace("z", "zd"))
        cands.add(phon.replace("z", "ds"))
    vowels = "aeiou"
    if len(phon) >= 4:
        for i in range(1, len(phon) - 1):
            if phon[i] in vowels and phon[i - 1] not in vowels and \
               phon[i + 1] not in vowels:
                cands.add(phon[:i] + phon[i + 1:])
                break
    return sorted(cands)


def consonant_skeleton(s: str) -> str:
    return re.sub(r"[aeiou]", "", s)


def match_strength(cands: list[str], lex_word: str) -> str:
    lex_norm = lex_word.lower()
    for cand in cands:
        if cand == lex_norm:
            return "EXACT"
    lex_skel = consonant_skeleton(lex_norm)
    if not lex_skel or len(lex_skel) < 2:
        return "NONE"
    for cand in cands:
        cand_skel = consonant_skeleton(cand)
        if not cand_skel or len(cand_skel) < 2:
            continue
        if cand_skel[0] != lex_skel[0]:
            continue
        if len(cand_skel) != len(lex_skel):
            continue
        mismatches = sum(1 for a, b in zip(cand_skel, lex_skel) if a != b)
        if mismatches == 0:
            return "NEAR"
        if mismatches == 1 and len(cand_skel) >= 3:
            return "NEAR"
    return "NONE"


def render_token(token: str, genome: dict[str, str]) -> str:
    syls = word_syllables(token)
    out = []
    for s in syls:
        if s in ANCHORED_VALUES:
            out.append(s.lower())
        elif s in genome:
            v = genome[s]
            if v == "[LOGO]":
                out.append("X")
            else:
                out.append(v.lower())
        elif s.startswith("*"):
            out.append("X")
        elif s in KNOWN_SYLLABLES:
            out.append(s.lower())
        else:
            out.append("X")
    return "".join(out)


def best_match_for_token(token: str, genome: dict[str, str]) -> tuple[str, str, str] | None:
    phon = render_token(token, genome)
    if "x" in phon or "X" in phon:
        return None
    cands = apply_drift(phon)
    best = None
    for lex_name, lex in LEXICONS:
        for lex_word, _ in lex.items():
            s = match_strength(cands, lex_word)
            if s == "EXACT":
                return (lex_name, lex_word, s)
            if s == "NEAR" and best is None:
                best = (lex_name, lex_word, s)
    return best


# ---------------------------------------------------------------------------
# 6.  CLUSTER-SHAPE PROFILES
# ---------------------------------------------------------------------------
# Personal-name-ish: 2-4 syllables, predominantly CV, no embedded logogram.
# We score:
#   - syllable count in target range
#   - rendered string is alphabetic (no 'x' from a [LOGO] gene)
#   - matches Anatolian/Pre-Greek lexicon (admin personnel often have
#     substrate-origin names; e.g. KU-PA3-NU has been linked to Anatolian
#     -nu names)
PN_LEXICON = {
    # Mycenaean PN forms (Pylos / Knossos B series) and Anatolian PNs
    "amunisos": "MY-amniso-PN",
    "tarhunta": "Luw-storm",
    "muwa":     "Luw-PN-element",
    "anna":     "Hitt-mother-PN",
    "atta":     "Hitt-father-PN",
    "labarna":  "Hitt-king",
    "tabarna":  "Hitt-king",
    "kunaza":   "Luw-PN-base",
    "katte":    "Hitt-king-PN",
    # Common Linear B PN endings: -kunos, -no, -ro, -wo
    "kunos":    "PN-element-dog",
    "panto":    "Myc-admin-PN-elem",
    # Anatolian -wa / -muwa endings (very common)
    "muwawa":   "Luw-PN-doublet",
    "tarhuntas": "Luw-PN",
}

# Commodity lexicon = restricted to commodity-class Myc forms
COMMODITY_LEXICON = {
    "siton":  "wheat",
    "sito":   "wheat",
    "wono":   "wine",
    "erawo":  "olive-oil",
    "meri":   "honey",
    "panto":  "all-total",
    "tosos":  "so-much",
    "didoti": "gives",
    "kuparos": "cypress",
    "kuparu":  "cypress-var",
    "sesamon": "sesame",
    "samn":    "oil",
    "karpu":   "pitcher",
}

# Header lexicon: tiny set of admin-section-marker readings.  Real LB
# headers are usually arithmetic markers (toso = 'so-much', pantes =
# 'all'), or place-of-record.
HEADER_LEXICON = {
    "tosos":  "so-much",
    "tosso":  "so-much-var",
    "panto":  "all-total",
    "doero":  "rationed",
}

PLACE_LEXICON = {
    "paito":   "Phaistos",
    "konoso":  "Knossos",
    "kunisu":  "Knossos-var",
    "kudonia": "Kydonia",
    "amniso":  "Amnisos",
    "tulisos": "Tylissos",
    "rukito":  "Lyktos",
    "sukrita": "Sybrita",
    "seteia":  "Seteia",
}

CLUSTER_LEXICON = {
    "PERSONNEL": PN_LEXICON,
    "COMMODITY": COMMODITY_LEXICON,
    "HEADER":    HEADER_LEXICON,
    "PLACE":     PLACE_LEXICON,
}


def cluster_shape_score(token: str, role: str, genome: dict[str, str]) -> int:
    """Return 0/1/2 score:
        0 = render contains [LOGO] X or fails shape constraint
        1 = render is shape-compatible (right length, alphabetic)
        2 = render also matches cluster-specific lexicon
    """
    rendered = render_token(token, genome)
    if "x" in rendered or "X" in rendered:
        return 0
    n_syls = len(word_syllables(token))
    # Shape constraints per role
    if role == "PERSONNEL":
        if n_syls < 1 or n_syls > 5:
            return 0
    elif role == "HEADER":
        if n_syls > 4:
            return 0
    elif role == "COMMODITY":
        if n_syls > 5:
            return 0
    elif role == "PLACE":
        if n_syls < 2 or n_syls > 5:
            return 0
    # Lexicon bonus
    cands = apply_drift(rendered)
    lex = CLUSTER_LEXICON.get(role, {})
    for lex_word in lex:
        s = match_strength(cands, lex_word)
        if s != "NONE":
            return 2
    return 1


# ---------------------------------------------------------------------------
# 7.  FITNESS  (R221 components + cluster_pen)
# ---------------------------------------------------------------------------
TOK_COUNTS: Counter = Counter()
CLEAN_CORE_TOKENS: list[tuple[str, int]] = []
TOP_N = 50
RELEVANT_CLUSTER_TOKENS: list[tuple[str, str]] = []  # (token, role), only
# tokens that contain >=1 un-anchored sign (so the cluster signal can affect
# the GA)


def init_corpus_data() -> None:
    global TOK_COUNTS, CLEAN_CORE_TOKENS, RELEVANT_CLUSTER_TOKENS
    TOK_COUNTS = load_corpus_tokens()
    cc = []
    for tok, freq in TOK_COUNTS.most_common():
        cls, _ = classify_lexeme(tok)
        if cls == "CLEAN":
            cc.append((tok, freq))
    CLEAN_CORE_TOKENS = cc[:TOP_N]
    rel: list[tuple[str, str]] = []
    # Include ALL cluster tokens regardless of un-anchored content, so we
    # can measure the full cluster-shape score even on anchored-only tokens
    # (which still serve as priors / shape calibration).
    for tok, role in ALL_CLUSTER_TOKENS.items():
        rel.append((tok, role))
    RELEVANT_CLUSTER_TOKENS = rel


def fitness(genome: dict[str, str],
            random_baseline_hits: int = 0,
            cluster_subtract: float = 0.0) -> tuple[float, dict[str, float]]:
    f_lex = 0
    for tok, _ in CLEAN_CORE_TOKENS:
        if best_match_for_token(tok, genome):
            f_lex += 1

    f_lb_la = 0
    for la_tok, expected in LB_LA_PAIRS:
        rendered = render_token(la_tok, genome)
        if "x" in rendered or "X" in rendered:
            continue
        if rendered == expected.lower():
            f_lb_la += 2
        else:
            cands = apply_drift(rendered)
            if match_strength(cands, expected) != "NONE":
                f_lb_la += 1

    f_substr = 0
    for la_tok, _gloss in SUBSTRATE_TARGETS.items():
        rendered = render_token(la_tok, genome)
        if "x" in rendered or "X" in rendered:
            continue
        if best_match_for_token(la_tok, genome):
            f_substr += 1

    # Cluster-shape component: sum cluster_shape_score across all cluster
    # tokens (full weight on lexicon-match, half weight on shape only).
    f_cluster_raw = 0.0
    f_cluster_lexhits = 0
    for tok, role in RELEVANT_CLUSTER_TOKENS:
        s = cluster_shape_score(tok, role, genome)
        if s == 2:
            f_cluster_raw += 2.0
            f_cluster_lexhits += 1
        elif s == 1:
            f_cluster_raw += 0.5

    total = float(
        f_lex
        + 2 * f_lb_la
        + 2 * f_substr
        + f_cluster_raw
        - random_baseline_hits
        - cluster_subtract
    )
    return total, {
        "f_lex": f_lex,
        "f_lb_la": f_lb_la,
        "f_substr": f_substr,
        "f_cluster_raw": f_cluster_raw,
        "f_cluster_lexhits": f_cluster_lexhits,
        "chance_subtract": random_baseline_hits,
        "cluster_subtract": cluster_subtract,
        "total": total,
    }


# ---------------------------------------------------------------------------
# 8.  GA OPERATORS (R221-identical)
# ---------------------------------------------------------------------------
def random_genome(rng: random.Random) -> dict[str, str]:
    return {sign: rng.choice(GENOME_VALUES) for sign in UN_ANCHORED_SIGNS}


def mutate(genome: dict[str, str], rate: float, rng: random.Random) -> dict[str, str]:
    out = dict(genome)
    for sign in UN_ANCHORED_SIGNS:
        if rng.random() < rate:
            out[sign] = rng.choice(GENOME_VALUES)
    return out


def crossover(a: dict[str, str], b: dict[str, str], rng: random.Random) -> dict[str, str]:
    out: dict[str, str] = {}
    for sign in UN_ANCHORED_SIGNS:
        out[sign] = a[sign] if rng.random() < 0.5 else b[sign]
    return out


def tournament(pop_fit: list[tuple[dict[str, str], float]], k: int,
               rng: random.Random) -> dict[str, str]:
    cand = rng.sample(pop_fit, min(k, len(pop_fit)))
    cand.sort(key=lambda x: -x[1])
    return cand[0][0]


# ---------------------------------------------------------------------------
# 9.  CHANCE BASELINE
# ---------------------------------------------------------------------------
def chance_baseline(rng: random.Random, n_iter: int = 30
                    ) -> tuple[float, float, float, float]:
    """Estimate chance hits for (lex, cluster_raw)."""
    lex_counts = []
    clust_counts = []
    for _ in range(n_iter):
        g = random_genome(rng)
        n_lex = 0
        for tok, _ in CLEAN_CORE_TOKENS:
            if best_match_for_token(tok, g):
                n_lex += 1
        lex_counts.append(n_lex)
        c_raw = 0.0
        for tok, role in RELEVANT_CLUSTER_TOKENS:
            s = cluster_shape_score(tok, role, g)
            if s == 2:
                c_raw += 2.0
            elif s == 1:
                c_raw += 0.5
        clust_counts.append(c_raw)
    return (
        sum(lex_counts) / len(lex_counts),
        statistics.pstdev(lex_counts) if len(lex_counts) > 1 else 0.0,
        sum(clust_counts) / len(clust_counts),
        statistics.pstdev(clust_counts) if len(clust_counts) > 1 else 0.0,
    )


# ---------------------------------------------------------------------------
# 10.  GA MAIN LOOP
# ---------------------------------------------------------------------------
def run_ga(pop_size: int,
           generations: int,
           mut_rate: float,
           tour_k: int,
           elite: int,
           chance_subtract: int,
           cluster_subtract: float,
           rng: random.Random) -> tuple[list[dict], dict[str, str], dict]:
    pop = [random_genome(rng) for _ in range(pop_size)]
    history: list[dict] = []
    pop_fit: list[tuple[dict[str, str], float, dict]] = []
    for g in pop:
        total, comps = fitness(
            g,
            random_baseline_hits=chance_subtract,
            cluster_subtract=cluster_subtract,
        )
        pop_fit.append((g, total, comps))

    best_genome = max(pop_fit, key=lambda x: x[1])[0]
    best_score = max(pop_fit, key=lambda x: x[1])[1]

    for gen in range(generations):
        pop_fit.sort(key=lambda x: -x[1])
        scores = [f for _, f, _ in pop_fit]
        gen_mean = sum(scores) / len(scores)
        gen_best = scores[0]
        gen_worst = scores[-1]
        history.append({
            "gen": gen,
            "best": gen_best,
            "mean": gen_mean,
            "worst": gen_worst,
            "best_comps": pop_fit[0][2],
        })
        if gen_best > best_score:
            best_score = gen_best
            best_genome = dict(pop_fit[0][0])
        new_pop = [dict(g) for g, _, _ in pop_fit[:elite]]
        while len(new_pop) < pop_size:
            simple_pop_fit = [(g, f) for g, f, _ in pop_fit]
            parent_a = tournament(simple_pop_fit, tour_k, rng)
            parent_b = tournament(simple_pop_fit, tour_k, rng)
            child = crossover(parent_a, parent_b, rng)
            child = mutate(child, mut_rate, rng)
            new_pop.append(child)
        pop_fit = []
        for g in new_pop:
            total, comps = fitness(
                g,
                random_baseline_hits=chance_subtract,
                cluster_subtract=cluster_subtract,
            )
            pop_fit.append((g, total, comps))

    pop_fit.sort(key=lambda x: -x[1])
    if pop_fit[0][1] > best_score:
        best_score = pop_fit[0][1]
        best_genome = dict(pop_fit[0][0])
    return history, best_genome, {
        "best_score": best_score,
        "final_best_comps": pop_fit[0][2],
        "final_pop_scores": [f for _, f, _ in pop_fit],
    }


# ---------------------------------------------------------------------------
# 11.  MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    init_corpus_data()

    lines: list[str] = []
    L = lines.append

    L("=" * 78)
    L("R227  --  GA v4: CLUSTER-CONSTRAINED DECIPHERMENT")
    L("=" * 78)
    L(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    L("")
    L("Premise: R221 GA v3 NO_PROGRESS (0/25 sign convergence, fitness in")
    L("random null).  R225/R226 cluster analysis recovers role buckets for")
    L("opaque admin tokens (personnel / commodity / header / place).  This")
    L("script adds R226 cluster assignments as a fitness component.")
    L("")
    L(f"Anchored signs (frozen) : {len(ANCHORED_VAL)}")
    L(f"Un-anchored signs (GA)  : {N_UN_ANCHORED}")
    L(f"Per-sign genome size    : {N_GENOME}")
    L(f"Search space            : {N_GENOME}^{N_UN_ANCHORED} ~ "
      f"{N_GENOME**N_UN_ANCHORED:.2e}")
    L("")

    L("Cluster assignments (R226 high-confidence):")
    L(f"  PERSONNEL ({len(CLUSTER_PERSONNEL)}): " + ", ".join(CLUSTER_PERSONNEL))
    L(f"  HEADER    ({len(CLUSTER_HEADER)}): " + ", ".join(CLUSTER_HEADER))
    L(f"  COMMODITY ({len(CLUSTER_COMMODITY)}): " + ", ".join(CLUSTER_COMMODITY))
    L(f"  PLACE     ({len(CLUSTER_PLACE)}): " + ", ".join(CLUSTER_PLACE))
    L("")
    n_cluster_with_unanchored = sum(
        1 for tok in ALL_CLUSTER_TOKENS
        if any(s in UN_ANCHORED_SIGNS for s in word_syllables(tok))
    )
    L(f"Cluster tokens containing >=1 un-anchored sign : "
      f"{n_cluster_with_unanchored} / {len(ALL_CLUSTER_TOKENS)}")
    L("(only those can be steered by the GA via cluster signal)")
    L("")

    L(f"CLEAN-CORE corpus tokens (TOP-{TOP_N} by freq):")
    for i, (tok, freq) in enumerate(CLEAN_CORE_TOKENS[:20], 1):
        L(f"  {i:3d}. {tok:<20} freq={freq}")
    L(f"  ... ({len(CLEAN_CORE_TOKENS)} total in test set)")
    L("")

    # ----- BASELINES -----
    L("=" * 78)
    L("A.  BASELINES")
    L("=" * 78)
    L("")

    # Anchor-only (un-anchored signs render as [LOGO])
    placeholder = {s: "[LOGO]" for s in UN_ANCHORED_SIGNS}
    anchor_only_total, anchor_only_comps = fitness(
        placeholder, random_baseline_hits=0, cluster_subtract=0.0,
    )
    L("Baseline 1 (anchors-only; un-anchored signs render as [LOGO]):")
    L(f"  total fitness           : {anchor_only_total:.2f}")
    L(f"  f_lex                   : {anchor_only_comps['f_lex']}")
    L(f"  f_lb_la                 : {anchor_only_comps['f_lb_la']}")
    L(f"  f_substr                : {anchor_only_comps['f_substr']}")
    L(f"  f_cluster_raw           : {anchor_only_comps['f_cluster_raw']:.2f}")
    L(f"  f_cluster_lexhits       : {anchor_only_comps['f_cluster_lexhits']}")
    L("")

    # Random init (no GA)
    rng_baseline = random.Random(20260521)
    random_scores = []
    random_cluster_raw = []
    for _ in range(50):
        g = random_genome(rng_baseline)
        total, comps = fitness(g, random_baseline_hits=0, cluster_subtract=0.0)
        random_scores.append(total)
        random_cluster_raw.append(comps["f_cluster_raw"])
    rand_mean = sum(random_scores) / len(random_scores)
    rand_sd = statistics.pstdev(random_scores)
    rand_max = max(random_scores)
    rand_min = min(random_scores)
    L("Baseline 2 (random initialisation; n=50 random genomes, no GA):")
    L(f"  mean total fitness      : {rand_mean:.2f}")
    L(f"  std dev                 : {rand_sd:.2f}")
    L(f"  min / max               : {rand_min:.2f} / {rand_max:.2f}")
    L(f"  mean f_cluster_raw      : {sum(random_cluster_raw)/len(random_cluster_raw):.2f}")
    L("")

    # Chance baseline
    rng_chance = random.Random(20260522)
    lex_mean, lex_sd, clust_mean, clust_sd = chance_baseline(rng_chance, n_iter=30)
    chance_subtract = int(round(lex_mean))
    cluster_subtract_val = clust_mean  # subtract chance cluster score from fitness
    L("Chance-baselines (n=30 random genomes):")
    L(f"  lex hits  (mean/sd)     : {lex_mean:.2f} / {lex_sd:.2f}")
    L(f"  cluster raw (mean/sd)   : {clust_mean:.2f} / {clust_sd:.2f}")
    L(f"  Fitness subtracts       : lex={chance_subtract}, cluster={cluster_subtract_val:.2f}")
    L("")

    # ----- GA RUNS -----
    L("=" * 78)
    L("B.  GA RUNS  (cluster-constrained)")
    L("=" * 78)
    L("")
    POP = 20
    GENS = 100
    MUT = 0.07
    KTOUR = 3
    ELITE = 3
    N_RUNS = 5
    L(f"Population        : {POP}")
    L(f"Generations       : {GENS}")
    L(f"Mutation rate     : {MUT}")
    L(f"Tournament k      : {KTOUR}")
    L(f"Elitism           : top-{ELITE}")
    L(f"Independent runs  : {N_RUNS}")
    L(f"Lex subtract      : {chance_subtract}")
    L(f"Cluster subtract  : {cluster_subtract_val:.2f}")
    L("")

    all_runs = []
    for run_id in range(N_RUNS):
        seed = 20260521 + run_id * 17
        rng = random.Random(seed)
        history, best_genome, run_summary = run_ga(
            pop_size=POP,
            generations=GENS,
            mut_rate=MUT,
            tour_k=KTOUR,
            elite=ELITE,
            chance_subtract=chance_subtract,
            cluster_subtract=cluster_subtract_val,
            rng=rng,
        )
        all_runs.append({
            "run_id": run_id,
            "seed": seed,
            "history": history,
            "best_genome": best_genome,
            "best_score": run_summary["best_score"],
            "final_best_comps": run_summary["final_best_comps"],
        })
        c = run_summary["final_best_comps"]
        L(f"--- Run {run_id+1}/{N_RUNS} (seed={seed}) ---")
        L(f"  Best fitness         : {run_summary['best_score']:.2f}")
        L(f"  Best gen-0 mean      : {history[0]['mean']:.2f}")
        L(f"  Final gen mean       : {history[-1]['mean']:.2f}")
        L(f"  Best components      : f_lex={c['f_lex']}, "
          f"f_lb_la={c['f_lb_la']}, f_substr={c['f_substr']}, "
          f"f_cluster_raw={c['f_cluster_raw']:.2f}, "
          f"f_cluster_lex={c['f_cluster_lexhits']}")
        sampled = history[::20] + [history[-1]]
        L(f"  Fitness curve (every 20 gens):")
        L(f"    {'gen':>4} {'best':>8} {'mean':>8} {'worst':>8}")
        for h in sampled:
            L(f"    {h['gen']:>4} {h['best']:>8.2f} {h['mean']:>8.2f} {h['worst']:>8.2f}")
        L("")

    # ----- CONVERGENCE ANALYSIS -----
    L("=" * 78)
    L("C.  CONVERGENCE ANALYSIS")
    L("=" * 78)
    L("")
    L("Sign-by-sign convergence across runs:")
    L(f"  {'Sign':<8}{'Run1':<6}{'Run2':<6}{'Run3':<6}{'Run4':<6}{'Run5':<6}"
      f"{'Modal':<8}{'Agree/N':<8}")
    L("  " + "-" * 70)
    convergence_counts = []
    for sign in UN_ANCHORED_SIGNS:
        vals = [r["best_genome"][sign] for r in all_runs]
        c = Counter(vals)
        modal, modal_count = c.most_common(1)[0]
        convergence_counts.append((sign, modal, modal_count, len(all_runs)))
        L(f"  {sign:<8}" + "".join(f"{v:<6}" for v in vals) +
          f"{modal:<8}{modal_count}/{len(all_runs)}")
    L("")
    n_converged = sum(1 for _, _, c, _ in convergence_counts if c >= 3)
    n_oscillating = sum(1 for _, _, c, _ in convergence_counts if c <= 2)
    L(f"Signs with >=3/{N_RUNS} agreement (CONVERGED) : {n_converged}")
    L(f"Signs with <=2/{N_RUNS} agreement (OSCILLATING): {n_oscillating}")
    L("")

    # ----- PER-CLUSTER CONVERGENCE -----
    L("=" * 78)
    L("D.  PER-CLUSTER OUTPUT  (best run)")
    L("=" * 78)
    L("")
    best_run = max(all_runs, key=lambda r: r["best_score"])
    L(f"Best run = {best_run['run_id']+1}, fitness = {best_run['best_score']:.2f}")
    L("")
    for role in ["PERSONNEL", "HEADER", "COMMODITY", "PLACE"]:
        L(f"--- Cluster: {role} ---")
        L(f"  {'Token':<22}{'Render':<22}{'Shape-score':<12}{'Cluster-lex':<24}")
        L("  " + "-" * 80)
        for tok, r in RELEVANT_CLUSTER_TOKENS:
            if r != role:
                continue
            rendered = render_token(tok, best_run["best_genome"])
            score = cluster_shape_score(tok, role, best_run["best_genome"])
            cands = apply_drift(rendered) if "X" not in rendered and "x" not in rendered else []
            lex_match = ""
            if cands:
                for lex_word in CLUSTER_LEXICON.get(role, {}):
                    s = match_strength(cands, lex_word)
                    if s != "NONE":
                        lex_match = f"{lex_word}({s})"
                        break
            L(f"  {tok:<22}{rendered:<22}{score:<12}{lex_match:<24}")
        L("")

    # ----- BEST INDIVIDUAL -----
    L("=" * 78)
    L("E.  BEST GA INDIVIDUAL")
    L("=" * 78)
    L("")
    c = best_run["final_best_comps"]
    L(f"Best across {N_RUNS} runs : run {best_run['run_id']+1}, "
      f"fitness {best_run['best_score']:.2f}")
    L(f"Components:")
    L(f"  f_lex             = {c['f_lex']}")
    L(f"  f_lb_la           = {c['f_lb_la']}")
    L(f"  f_substr          = {c['f_substr']}")
    L(f"  f_cluster_raw     = {c['f_cluster_raw']:.2f}")
    L(f"  f_cluster_lexhits = {c['f_cluster_lexhits']}")
    L(f"  lex subtract      = {chance_subtract}")
    L(f"  cluster subtract  = {cluster_subtract_val:.2f}")
    L("")
    L("Best sign-value table:")
    L(f"  {'Sign':<8}{'Value':<8}")
    L("  " + "-" * 20)
    for sign in UN_ANCHORED_SIGNS:
        L(f"  {sign:<8}{best_run['best_genome'][sign]:<8}")
    L("")

    # ----- COMPARISON TO R221 AND BASELINES -----
    L("=" * 78)
    L("F.  COMPARISON TO R221  +  BASELINES")
    L("=" * 78)
    L("")
    ga_best = best_run["best_score"]
    final_scores = [r["best_score"] for r in all_runs]
    score_sd = statistics.pstdev(final_scores) if len(final_scores) > 1 else 0.0
    score_mean = sum(final_scores) / len(final_scores)
    threshold = rand_mean + 2 * rand_sd
    L(f"GA v4 best fitness         : {ga_best:.2f}")
    L(f"GA v4 inter-run mean / sd  : {score_mean:.2f} / {score_sd:.2f}")
    L(f"Random-init mean / sd      : {rand_mean:.2f} / {rand_sd:.2f}")
    L(f"Random-init max            : {rand_max:.2f}")
    L(f"Anchor-only fitness        : {anchor_only_total:.2f}")
    L(f"Two-sigma threshold        : {threshold:.2f}")
    L("")
    L("Sign convergence (>=3/5 runs):")
    L(f"  GA v4 (this run)  : {n_converged} / {N_UN_ANCHORED}")
    L(f"  GA v3 (R221)      : 0 / 25  (NO_PROGRESS verdict)")
    L("")

    ga_signal = ga_best > threshold
    converges = n_converged > 0
    improved_over_r221 = n_converged > 0

    if ga_signal and converges:
        verdict = "PROGRESS"
        L("PROGRESS: GA v4 exceeds two-sigma random threshold AND converges on")
        L(f"{n_converged} of {N_UN_ANCHORED} un-anchored signs across 5 runs.")
        L("The R225/R226 cluster prior is providing recoverable structural")
        L("signal beyond R221's lexicon-only fitness.")
    elif converges and not ga_signal:
        verdict = "CONVERGENCE_NO_LIFT"
        L("CONVERGENCE_NO_LIFT: GA v4 converges on sign values across runs BUT")
        L("does not exceed two-sigma random threshold.  Convergence is likely")
        L("driven by the deterministic shape-bonus structure (genome values")
        L("that satisfy shape constraints attract repeatedly) rather than a")
        L("real lexical signal.")
    elif ga_signal and not converges:
        verdict = "WEAK_SIGNAL"
        L("WEAK_SIGNAL: GA v4 exceeds random null threshold but signs oscillate")
        L("across runs.  Fitness boost comes from any-assignment-that-fits-")
        L("cluster-shape, not from a recoverable true reading.")
    elif improved_over_r221:
        verdict = "MARGINAL"
        L("MARGINAL: Some sign convergence (>0) versus R221's 0/25, but neither")
        L("two-sigma threshold breached nor strong cluster-lex hit count.")
    else:
        verdict = "NO_PROGRESS"
        L("NO_PROGRESS: GA v4 matches R221's verdict.  Cluster prior does not")
        L("lift the GA past the information-theoretic ceiling.  Even with")
        L("R225/R226 functional-role constraints, the un-anchored LA signs")
        L("cannot be recovered from the small corpus + small lexicons.")
    L("")

    L("HONEST CAVEATS:")
    L("  - R226 cluster labels are STRUCTURAL inferences from co-occurrence,")
    L("    not gold-standard semantics.  Some are weak (low-frequency tokens,")
    L("    PMI noise at N=1710 tablets).")
    L("  - The 'cluster shape' lexicon is a tiny hand-curated proxy.  Real")
    L("    Aegean personnel/header/commodity vocabulary is much larger and")
    L("    poorly sampled in our reference set.")
    L("  - PERSONNEL bonus accepts ANY 1-5 syllable alphabetic render, so the")
    L("    shape-1 score (no lexicon) is almost guaranteed.  Most of the")
    L("    cluster-fitness lift will come from f_cluster_lexhits.")
    L("  - This remains a SEARCH-CEILING test, NOT a decipherment claim.")
    L("")
    L(f"VERDICT TAG: {verdict}")
    L("")
    L("END OF R227")
    L("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Lines: {len(lines)}")
    print(f"Verdict: {verdict}")


if __name__ == "__main__":
    main()
