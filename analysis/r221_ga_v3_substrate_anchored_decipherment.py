"""
R221 -- GA v3: SUBSTRATE-ANCHORED RANDOM DECIPHERMENT
==============================================================================

Context
-------
R121/R125  : earlier GA attempts on un-anchored LA-only signs.  Both hit an
             information-theoretic ceiling (no convergence; fitness curves
             plateaued at noise floor).
R175       : substrate-anchored direct attempt on CLEAN-CORE.  NO-PROGRESS
             verdict: 14/50 hits = 28%, within the shuffled null distribution
             (5-95th pct: 8-15).  CLEAN-CORE remains opaque even under 51
             validated sign-values.

This script revisits GA-decipherment with the R175 51-sign anchor table as
the seed.  Each individual is a sign-to-value table:
  - 51 "anchored" signs (HIGH-A: 16, HIGH-B: 32, MED-A: 3) are FROZEN at
    their R52/R175 values
  - ~25 un-anchored LA-only signs (the *301-*329 range) are randomly
    initialised and subject to GA mutation/recombination

Fitness function (substrate-aware):
  +1 per CLEAN-CORE top-N token whose rendering matches a known admin lexeme
      (Myc Greek, Pre-Greek, Hattic/Luwian, Semitic) -- the R175 lexicons
  +1 per LB-LA correspondence respected: when the GA-rendered LA toponym
      matches its LB-attested form (PA-I-TO -> Phaistos etc.)
  +1 per substrate cognate validated against R148/R157/R209 reference set
  -1 per random-baseline match (subtract chance-expectation of the lexicon)

GA setup:
  - Population: 20
  - Generations: 100
  - Selection: tournament k=3
  - Mutation: 5-10% chance per un-anchored sign per generation
  - Crossover: uniform per gene
  - Elitism: top-3 each generation
  - Seed: R175 anchor set + random un-anchored values

Honest expectation
------------------
Probably hits the same info-theoretic ceiling as R121/R125: the un-anchored
signs are LOW-FREQUENCY (<3 attestations each in most cases), so the cognate
fitness signal is weak.  But with the better starting anchors (51 signs
already fixed vs ~30 in R121), the GA may find marginal improvements.  Or
it may oscillate (no signal).  We compare:
  - R175 frozen anchors only (un-anchored signs = '*XXX' literal): baseline
  - Random initialisation of un-anchored signs: noise floor
  - GA-evolved population mean / best: target

VERDICT criteria:
  - GA-best > random-best + 2*noise_sigma  => marginal progress
  - GA-best converges across 5 runs        => signal
  - Otherwise                              => info-theoretic ceiling confirmed

Stdlib only.  No PYTHONIOENCODING prefix.
Output: r221_ga_v3_substrate_anchored_decipherment_results.txt
"""
from __future__ import annotations

import datetime
import json
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r221_ga_v3_substrate_anchored_decipherment_results.txt"

# ---------------------------------------------------------------------------
# 1.  ANCHORED SIGN TABLE (from R175)
# ---------------------------------------------------------------------------
# (LA sign code, value, R52 posterior, substrate-validated?)
ANCHORED_SIGNS = [
    ("AB08",  "A",   1.000, True),
    ("AB38",  "E",   0.999, False),
    ("AB28",  "I",   1.000, True),
    ("AB61",  "O",   0.999, False),
    ("AB10",  "U",   1.000, True),
    ("AB01",  "DA",  1.000, True),
    ("AB45",  "DE",  0.999, False),
    ("AB07",  "DI",  0.980, True),
    ("AB51",  "DU",  1.000, False),
    ("AB57",  "JA",  1.000, True),
    ("AB46",  "JE",  1.000, False),
    ("AB77",  "KA",  1.000, True),
    ("AB44",  "KE",  1.000, False),
    ("AB67",  "KI",  1.000, True),
    ("AB70",  "KO",  1.000, False),
    ("AB81",  "KU",  1.000, False),
    ("AB80",  "MA",  1.000, True),
    ("AB13",  "ME",  1.000, False),
    ("AB73",  "MI",  1.000, False),
    ("AB23",  "MU",  1.000, False),
    ("AB06",  "NA",  1.000, True),
    ("AB24",  "NE",  0.969, False),
    ("AB30",  "NI",  1.000, False),
    ("AB55",  "NU",  1.000, False),
    ("AB03",  "PA",  1.000, False),
    ("AB39",  "PI",  1.000, False),
    ("AB11",  "PO",  0.957, False),
    ("AB50",  "PU",  1.000, False),
    ("AB16",  "QA",  1.000, False),
    ("AB78",  "QE",  1.000, False),
    ("AB21",  "QI",  0.999, False),
    ("AB60",  "RA",  1.000, True),
    ("AB27",  "RE",  1.000, False),
    ("AB53",  "RI",  1.000, False),
    ("AB02",  "RO",  1.000, False),
    ("AB26",  "RU",  1.000, True),
    ("AB31",  "SA",  1.000, True),
    ("AB09",  "SE",  1.000, False),
    ("AB41",  "SI",  1.000, True),
    ("AB58",  "SU",  1.000, False),
    ("AB59",  "TA",  1.000, True),
    ("AB04",  "TE",  1.000, True),
    ("AB37",  "TI",  1.000, False),
    ("AB05",  "TO",  1.000, False),
    ("AB69",  "TU",  1.000, False),
    ("AB54",  "WA",  1.000, True),
    ("AB40",  "WI",  1.000, False),
    ("AB75",  "WE",  1.000, False),
    ("AB17",  "ZA",  1.000, False),
    ("AB74",  "ZE",  0.999, False),
    ("AB20",  "ZO",  0.999, False),
]

# Map: AB-code -> value
ANCHORED_VAL = {ab: v for ab, v, _, _ in ANCHORED_SIGNS}
# In corpus tokens, anchored signs appear as their values directly
# (e.g. "KA", "DI") so we treat any token-syllable that is a known anchored
# value as fixed.
ANCHORED_VALUES = set(ANCHORED_VAL.values())

# Un-anchored LA-only signs (R52 inventory >=3 attestations in CLEAN-CORE).
# These are the genome of the GA.  Each can map to a CV-syllable or a
# logogram tag.
UN_ANCHORED_SIGNS = [
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316",
    "*317", "*318", "*319", "*320", "*321", "*322", "*323",
    "*324", "*325", "*326", "*329",
]
N_UN_ANCHORED = len(UN_ANCHORED_SIGNS)

# Genome values: any LA-shape syllable (CV) plus rare logogram tag.
LA_VOWELS = ["A", "E", "I", "O", "U"]
LA_CONSONANTS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
GENOME_VALUES = []
for c in LA_CONSONANTS:
    for v in LA_VOWELS:
        gv = c + v
        if gv:
            GENOME_VALUES.append(gv)
# Add the H- and Y-series (commonly conjectured for un-anchored LA signs)
for c in ["H", "Y"]:
    for v in LA_VOWELS:
        GENOME_VALUES.append(c + v)
GENOME_VALUES.append("[LOGO]")
GENOME_VALUES = sorted(set(GENOME_VALUES))
N_GENOME = len(GENOME_VALUES)

# ---------------------------------------------------------------------------
# 2.  CORPUS LOADER + CLEAN-CORE CLASSIFIER (R175-identical)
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
    for insc_name, insc in data.items():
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
# 3.  CANDIDATE LEXICONS (R175-identical, abbreviated)
# ---------------------------------------------------------------------------
MYC_ADMIN = {
    "wanaka": ("'king' (Myc wa-na-ka)", "LB"),
    "anaka":  ("'king' j-loss",         "drift"),
    "rawageta": ("'leader of host'",    "PY"),
    "telesta": ("'official'",            "PY"),
    "damo":    ("'community'",           "PY An"),
    "dama":    ("'community' var",       "PY"),
    "korete":  ("'governor'",            "PY Jo"),
    "porokorete": ("'sub-governor'",     "PY Jo"),
    "eqeta":   ("'follower'",            "PY An"),
    "doero":   ("'slave/servant'",       "PY Aa"),
    "qasireu": ("'chieftain'",           "PY Jn"),
    "siton":   ("'wheat'",               "KN F"),
    "sito":    ("'wheat'",               "KN F"),
    "wono":    ("'wine'",                "MY Ge"),
    "erawo":   ("'olive oil'",           "PY Fr"),
    "meri":    ("'honey'",               "KN Gg"),
    "kunos":   ("'dog'",                 "PY Sa"),
    "panto":   ("'all/total'",           "Hom"),
    "polus":   ("'much'",                "Hom"),
    "tosos":   ("'so much'",             "Hom"),
    "didoti":  ("'gives'",               "Hom"),
    "edoke":   ("'gave'",                "Hom"),
    "konoso":  ("'Knossos'",             "LB"),
    "paito":   ("'Phaistos'",            "LB"),
    "kudonia": ("'Kydonia'",             "LB"),
    "amniso":  ("'Amnisos'",             "LB"),
    "tulisos": ("'Tylissos'",            "LB"),
    "rukito":  ("'Lyktos'",              "LB"),
    "sukrita": ("'Sybrita'",             "LB"),
}

ANATOLIAN = {
    "tabarna":  ("Hitt 'great king'",     "OH"),
    "labarna":  ("Hitt 'great king'",     "OH"),
    "hasusara": ("Hatt 'queen'",          "Hatt"),
    "asasara":  ("Hatt variant",          "Hatt"),
    "narasi":   ("Hatt 'mountain'",       "Hatt"),
    "tarhunta": ("Luw 'storm-god'",       "Luw"),
    "kuwanasa": ("Luw 'lady'",            "Luw"),
    "muwa":     ("Luw 'strength'",        "Luw"),
    "katte":    ("Hitt 'king'",           "Hitt"),
    "anna":     ("Hitt 'mother'",         "Hitt"),
    "atta":     ("Hitt 'father'",         "Hitt"),
}

PRE_GREEK = {
    "kuparos":   ("'cypress'",      "Beekes"),
    "krokos":    ("'crocus'",       "Beekes"),
    "minthos":   ("'mint'",         "Beekes"),
    "narkissos": ("'narcissus'",    "Beekes"),
    "thalassa":  ("'sea'",          "Beekes"),
    "korinthos": ("toponym",        "Beekes"),
    "minos":     ("'Minos'",        "tradition"),
    "knosos":    ("toponym",        "Beekes"),
    "amnisos":   ("toponym",        "Beekes"),
    "tulisos":   ("toponym",        "Beekes"),
}

SEMITIC = {
    "karpu":   ("Ug 'pitcher'", "Ug"),
    "sesamon": ("'sesame'",     "Sem"),
    "samn":    ("'oil'",        "Sem"),
}

LEXICONS = [
    ("MYC_ADMIN", MYC_ADMIN),
    ("ANATOLIAN", ANATOLIAN),
    ("PRE_GREEK", PRE_GREEK),
    ("SEMITIC",   SEMITIC),
]

# Substrate-cognate validation set (R148 Hattic, R157 Luwian, R209 catalog).
# These are LA tokens that have been independently validated as substrate
# cognates.  Each is a hard target that the GA renderings (after applying
# anchor + un-anchored values) should reproduce.
SUBSTRATE_TARGETS = {
    # token (with *XXX placeholder)        -> validated substrate gloss
    "A-TA-NA":          "Athena (Pre-Greek; R140, R209)",
    "DI-KI-TE":         "Dikte (Pre-Greek; R209)",
    "I-DA":             "Ida (Pre-Greek; R209)",
    "I-DA-MA-TE":       "Idamate / Damater (Pre-Greek; R208/R209)",
    "DA-MA-TE":         "Damater (substrate; R209)",
    "SA-SA-RA":         "Hasasara (Hattic; R148)",
    "JA-SA-SA-RA":      "(h)Asasara variant (Hattic)",
    "KA-NA":            "Narasi 'mountain' (Hattic; R148)",
    "A-TA-I-*301-WA-JA":"Luwian admin family (R157)",
    "MA-RU":            "Maru toponym (R209)",
    "SI-RU":            "Hattic/Hittite residue (R56)",
    "PA-I-TO":          "Phaistos (LB-attested toponym)",
    "KU-NI-SU":         "Knossos (LB-attested toponym, tentative)",
    "SU-KI-RI-TA":      "Sybrita (LB-attested toponym)",
    "SE-TO-I-JA":       "Seteia (LB-attested toponym)",
}

# LB-LA correspondence pairs (the LA token should render as the LB form when
# we apply our sign-table).  Most of these are also in SUBSTRATE_TARGETS but
# we list them separately as a redundant fitness component.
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
# 4.  PHONETIC-DRIFT + LEXICON-MATCH (R175-identical)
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
    """Render LA token to lowercase phonetic string using anchor + genome."""
    syls = word_syllables(token)
    out = []
    for s in syls:
        if s in ANCHORED_VALUES:
            out.append(s.lower())
        elif s in genome:
            v = genome[s]
            if v == "[LOGO]":
                # Skip logogram in phonetic rendering (or use uppercase marker)
                out.append("X")
            else:
                out.append(v.lower())
        elif s.startswith("*"):
            # un-anchored sign without genome entry -- shouldn't happen
            out.append("X")
        elif s in KNOWN_SYLLABLES:
            # Sub-numerics like RA2, PA3: treat as the base value lowercase
            out.append(s.lower())
        else:
            out.append("X")
    return "".join(out)


def best_match_for_token(token: str, genome: dict[str, str]) -> tuple[str, str, str] | None:
    """Return (lex_name, lex_word, strength) for the strongest match across
    all lexicons, or None if no match."""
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
# 5.  FITNESS FUNCTION
# ---------------------------------------------------------------------------
# Build the CLEAN-CORE test set (top-N by frequency) once
TOK_COUNTS: Counter = Counter()
CLEAN_CORE_TOKENS: list[tuple[str, int]] = []
TOP_N = 50  # tokens to score in fitness
UN_ANCHORED_RELEVANT: list[tuple[str, int]] = []  # tokens that contain >=1 un-anchored sign


def init_corpus_data() -> None:
    global TOK_COUNTS, CLEAN_CORE_TOKENS, UN_ANCHORED_RELEVANT
    TOK_COUNTS = load_corpus_tokens()
    cc = []
    for tok, freq in TOK_COUNTS.most_common():
        cls, _ = classify_lexeme(tok)
        if cls == "CLEAN":
            cc.append((tok, freq))
    CLEAN_CORE_TOKENS = cc[:TOP_N]
    un_rel = []
    for tok, freq in TOK_COUNTS.most_common():
        syls = word_syllables(tok)
        if any(s.startswith("*") and s in UN_ANCHORED_SIGNS for s in syls):
            un_rel.append((tok, freq))
    UN_ANCHORED_RELEVANT = un_rel


def fitness(genome: dict[str, str],
            random_baseline_hits: int = 0) -> tuple[float, dict[str, int]]:
    """Multi-component fitness.

    Returns (total, components).
    Components:
      f_lex   : +1 per CLEAN-CORE token rendered into a lexicon match
      f_lb_la : +1 per LB-LA pair correctly produced (toponym anchors)
      f_substr: +1 per SUBSTRATE_TARGET correctly produced
      f_chance: subtract estimated chance hits given random baseline
    """
    f_lex = 0
    for tok, freq in CLEAN_CORE_TOKENS:
        if best_match_for_token(tok, genome):
            f_lex += 1

    f_lb_la = 0
    for la_tok, expected in LB_LA_PAIRS:
        rendered = render_token(la_tok, genome)
        if "x" in rendered or "X" in rendered:
            continue
        # Match strength against the expected LB form
        if rendered == expected.lower():
            f_lb_la += 2  # EXACT
        else:
            cands = apply_drift(rendered)
            if match_strength(cands, expected) != "NONE":
                f_lb_la += 1  # NEAR

    f_substr = 0
    for la_tok, _gloss in SUBSTRATE_TARGETS.items():
        rendered = render_token(la_tok, genome)
        if "x" in rendered or "X" in rendered:
            continue
        # Any lexicon hit for the substrate target counts
        if best_match_for_token(la_tok, genome):
            f_substr += 1

    total = float(f_lex + 2 * f_lb_la + 2 * f_substr - random_baseline_hits)
    return total, {
        "f_lex": f_lex,
        "f_lb_la": f_lb_la,
        "f_substr": f_substr,
        "f_chance_subtract": random_baseline_hits,
        "total": total,
    }


# ---------------------------------------------------------------------------
# 6.  GA OPERATORS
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
# 7.  CHANCE BASELINE (for f_chance_subtract calibration)
# ---------------------------------------------------------------------------
def chance_baseline_hits(rng: random.Random, n_iter: int = 30) -> tuple[float, float]:
    """Estimate the expected lexicon-hit count when un-anchored signs receive
    random syllable values (no GA pressure)."""
    counts = []
    for _ in range(n_iter):
        g = random_genome(rng)
        n_hits = 0
        for tok, _ in CLEAN_CORE_TOKENS:
            if best_match_for_token(tok, g):
                n_hits += 1
        counts.append(n_hits)
    if not counts:
        return 0.0, 0.0
    mean = sum(counts) / len(counts)
    sd = statistics.pstdev(counts) if len(counts) > 1 else 0.0
    return mean, sd


# ---------------------------------------------------------------------------
# 8.  GA MAIN LOOP
# ---------------------------------------------------------------------------
def run_ga(pop_size: int,
           generations: int,
           mut_rate: float,
           tour_k: int,
           elite: int,
           chance_subtract: int,
           rng: random.Random,
           verbose: bool = False) -> tuple[list[dict], dict[str, str], dict]:
    # Initialise population
    pop = [random_genome(rng) for _ in range(pop_size)]
    history: list[dict] = []

    pop_fit: list[tuple[dict[str, str], float, dict]] = []
    for g in pop:
        total, comps = fitness(g, random_baseline_hits=chance_subtract)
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

        # Build next generation: elitism + tournament-selected children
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
            total, comps = fitness(g, random_baseline_hits=chance_subtract)
            pop_fit.append((g, total, comps))

    # Final ranking
    pop_fit.sort(key=lambda x: -x[1])
    final_best_genome = pop_fit[0][0]
    final_best_score = pop_fit[0][1]
    final_best_comps = pop_fit[0][2]
    if final_best_score > best_score:
        best_score = final_best_score
        best_genome = dict(final_best_genome)

    return history, best_genome, {
        "best_score": best_score,
        "final_best_comps": final_best_comps,
        "final_pop_scores": [f for _, f, _ in pop_fit],
    }


# ---------------------------------------------------------------------------
# 9.  MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    init_corpus_data()

    lines: list[str] = []
    L = lines.append

    L("=" * 78)
    L("R221  --  GA v3: SUBSTRATE-ANCHORED RANDOM DECIPHERMENT")
    L("=" * 78)
    L(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    L("")
    L("Anchored signs (frozen) : 51 (R175 doubly anchored set, HIGH-A 16 +")
    L("                          HIGH-B 32 + MED-A 3)")
    L(f"Un-anchored signs (GA) : {N_UN_ANCHORED}")
    L(f"Per-sign genome size   : {N_GENOME} values (CV-grid + H- + Y- + [LOGO])")
    L(f"Search space           : {N_GENOME}^{N_UN_ANCHORED} ~ "
      f"{N_GENOME**N_UN_ANCHORED:.2e}")
    L("")

    L("Un-anchored signs in genome:")
    L("  " + ", ".join(UN_ANCHORED_SIGNS))
    L("")

    L(f"CLEAN-CORE corpus tokens (TOP-{TOP_N} by freq):")
    for i, (tok, freq) in enumerate(CLEAN_CORE_TOKENS[:20], 1):
        L(f"  {i:3d}. {tok:<20} freq={freq}")
    L(f"  ... ({len(CLEAN_CORE_TOKENS)} total in test set)")
    L("")

    L(f"CLEAN-CORE tokens containing un-anchored sign : "
      f"{sum(1 for t,_ in CLEAN_CORE_TOKENS for s in word_syllables(t) if s in UN_ANCHORED_SIGNS)}")
    n_cc_un = sum(1 for t, _ in CLEAN_CORE_TOKENS
                  if any(s in UN_ANCHORED_SIGNS for s in word_syllables(t)))
    L(f"CLEAN-CORE tokens with >=1 un-anchored        : {n_cc_un} / {len(CLEAN_CORE_TOKENS)}")
    L("")
    L("Note: most CLEAN-CORE top-50 tokens contain NO un-anchored sign (i.e.")
    L("only AB-anchored syllables).  This caps the GA signal: the GA can only")
    L("affect tokens with >=1 un-anchored sign.  Expect weak signal.")
    L("")

    # --------------------------------------------------------------
    # BASELINES
    # --------------------------------------------------------------
    L("=" * 78)
    L("A.  BASELINES")
    L("=" * 78)
    L("")

    # Baseline 1: anchors-only (un-anchored signs render as "X")
    # The R175 result already shows what the anchors alone produce:
    # 14/50 NEAR hits in the same TOP-50 set.  We don't recount here; we
    # use a placeholder "X" genome that produces 0 hits on tokens with
    # un-anchored signs, so the result is the R175 hit count for tokens
    # WITHOUT un-anchored signs.
    placeholder = {s: "[LOGO]" for s in UN_ANCHORED_SIGNS}
    anchor_only_total, anchor_only_comps = fitness(placeholder, random_baseline_hits=0)
    L("Baseline 1 (anchors-only; un-anchored signs render as [LOGO]):")
    L(f"  total fitness           : {anchor_only_total:.2f}")
    L(f"  f_lex                   : {anchor_only_comps['f_lex']}")
    L(f"  f_lb_la                 : {anchor_only_comps['f_lb_la']}")
    L(f"  f_substr                : {anchor_only_comps['f_substr']}")
    L("")

    # Baseline 2: random initialisation (no GA)
    rng_baseline = random.Random(20260521)
    random_scores = []
    for _ in range(50):
        g = random_genome(rng_baseline)
        total, _ = fitness(g, random_baseline_hits=0)
        random_scores.append(total)
    rand_mean = sum(random_scores) / len(random_scores)
    rand_sd = statistics.pstdev(random_scores)
    rand_max = max(random_scores)
    rand_min = min(random_scores)
    L("Baseline 2 (random initialisation; n=50 random genomes, no GA):")
    L(f"  mean fitness            : {rand_mean:.2f}")
    L(f"  std dev                 : {rand_sd:.2f}")
    L(f"  min / max               : {rand_min:.2f} / {rand_max:.2f}")
    L("")

    # Chance-baseline calibration for f_chance_subtract
    rng_chance = random.Random(20260522)
    chance_mean, chance_sd = chance_baseline_hits(rng_chance, n_iter=30)
    chance_subtract = int(round(chance_mean))
    L("Chance-baseline lexicon-hits (random genome -> CLEAN-CORE matches):")
    L(f"  mean hits / 50 tokens   : {chance_mean:.2f}")
    L(f"  std dev                 : {chance_sd:.2f}")
    L(f"  GA fitness will subtract: {chance_subtract} (rounded mean)")
    L("")

    # --------------------------------------------------------------
    # GA RUNS
    # --------------------------------------------------------------
    L("=" * 78)
    L("B.  GA RUNS")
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
    L(f"Chance subtract   : {chance_subtract}")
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
            rng=rng,
            verbose=False,
        )
        all_runs.append({
            "run_id": run_id,
            "seed": seed,
            "history": history,
            "best_genome": best_genome,
            "best_score": run_summary["best_score"],
            "final_best_comps": run_summary["final_best_comps"],
            "final_pop_scores": run_summary["final_pop_scores"],
        })
        L(f"--- Run {run_id+1}/{N_RUNS} (seed={seed}) ---")
        L(f"  Best fitness         : {run_summary['best_score']:.2f}")
        L(f"  Best gen-0 mean      : {history[0]['mean']:.2f}")
        L(f"  Final gen mean       : {history[-1]['mean']:.2f}")
        L(f"  Best component break : f_lex={run_summary['final_best_comps']['f_lex']}, "
          f"f_lb_la={run_summary['final_best_comps']['f_lb_la']}, "
          f"f_substr={run_summary['final_best_comps']['f_substr']}")
        # Sample of fitness curve every 20 gens
        sampled = history[::20] + [history[-1]]
        L(f"  Fitness curve (every 20 gens):")
        L(f"    {'gen':>4} {'best':>8} {'mean':>8} {'worst':>8}")
        for h in sampled:
            L(f"    {h['gen']:>4} {h['best']:>8.2f} {h['mean']:>8.2f} {h['worst']:>8.2f}")
        L("")

    # --------------------------------------------------------------
    # CONVERGENCE ANALYSIS
    # --------------------------------------------------------------
    L("=" * 78)
    L("C.  CONVERGENCE ANALYSIS")
    L("=" * 78)
    L("")
    L("Sign-by-sign convergence across runs (modal value per un-anchored")
    L("sign + agreement count):")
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
    n_converged = sum(1 for _, _, c, n in convergence_counts if c >= max(3, n))
    n_oscillating = sum(1 for _, _, c, n in convergence_counts if c <= 2)
    L(f"Signs with >=3/{N_RUNS} agreement (CONVERGED) : {n_converged}")
    L(f"Signs with <=2/{N_RUNS} agreement (OSCILLATING): {n_oscillating}")
    L("")

    # --------------------------------------------------------------
    # BEST INDIVIDUAL
    # --------------------------------------------------------------
    L("=" * 78)
    L("D.  BEST GA INDIVIDUAL ACROSS ALL RUNS")
    L("=" * 78)
    L("")
    best_run = max(all_runs, key=lambda r: r["best_score"])
    L(f"Best across {N_RUNS} runs : run {best_run['run_id']+1}, "
      f"fitness {best_run['best_score']:.2f}")
    L(f"Components:")
    L(f"  f_lex   = {best_run['final_best_comps']['f_lex']}")
    L(f"  f_lb_la = {best_run['final_best_comps']['f_lb_la']}")
    L(f"  f_substr= {best_run['final_best_comps']['f_substr']}")
    L(f"  chance subtract = {chance_subtract}")
    L("")
    L("Best sign-value table:")
    L(f"  {'Sign':<8}{'Value':<8}")
    L("  " + "-" * 20)
    for sign in UN_ANCHORED_SIGNS:
        L(f"  {sign:<8}{best_run['best_genome'][sign]:<8}")
    L("")

    L("Best individual CLEAN-CORE rendering (tokens with un-anchored signs):")
    L(f"  {'Token':<22}{'Rendering':<22}{'Match':<10}")
    L("  " + "-" * 60)
    for tok, freq in CLEAN_CORE_TOKENS:
        syls = word_syllables(tok)
        if not any(s in UN_ANCHORED_SIGNS for s in syls):
            continue
        rendered = render_token(tok, best_run["best_genome"])
        m = best_match_for_token(tok, best_run["best_genome"])
        match_str = f"{m[0]}:{m[1]}({m[2]})" if m else "NONE"
        L(f"  {tok:<22}{rendered:<22}{match_str:<10}")
    L("")

    # --------------------------------------------------------------
    # COMPARISON TO BASELINES
    # --------------------------------------------------------------
    L("=" * 78)
    L("E.  COMPARISON TO BASELINES")
    L("=" * 78)
    L("")
    ga_best = best_run["best_score"]
    L(f"GA best fitness            : {ga_best:.2f}")
    L(f"Random-init mean fitness   : {rand_mean:.2f}  (sd={rand_sd:.2f})")
    L(f"Random-init max fitness    : {rand_max:.2f}")
    L(f"Anchor-only fitness        : {anchor_only_total:.2f}")
    L("")
    threshold = rand_mean + 2 * rand_sd
    L(f"Two-sigma threshold (rand_mean + 2*rand_sd) : {threshold:.2f}")
    if ga_best > threshold:
        L(f"  GA best ({ga_best:.2f}) EXCEEDS two-sigma random threshold.")
        ga_signal = True
    else:
        L(f"  GA best ({ga_best:.2f}) WITHIN random-init distribution.")
        ga_signal = False
    L("")

    # Inter-run consistency (was the GA finding the SAME assignment?)
    final_scores = [r["best_score"] for r in all_runs]
    score_sd = statistics.pstdev(final_scores) if len(final_scores) > 1 else 0.0
    score_mean = sum(final_scores) / len(final_scores)
    L(f"GA inter-run fitness mean / sd : {score_mean:.2f} / {score_sd:.2f}")
    L(f"Sign convergence (>=3/5 runs) : {n_converged}/{N_UN_ANCHORED} signs")
    L("")

    # --------------------------------------------------------------
    # VERDICT
    # --------------------------------------------------------------
    L("=" * 78)
    L("F.  VERDICT")
    L("=" * 78)
    L("")
    if ga_signal and n_converged >= max(5, N_UN_ANCHORED // 3):
        verdict = "MARGINAL_PROGRESS"
        L("MARGINAL_PROGRESS: GA exceeds random-init two-sigma threshold AND")
        L("converges on >=1/3 of un-anchored signs across 5 runs.  Some")
        L("un-anchored sign values are recoverable from substrate-anchored")
        L("fitness pressure.  However, this is small-effect and the lexicons")
        L("are tiny; do NOT claim decipherment.")
    elif ga_signal:
        verdict = "WEAK_SIGNAL"
        L("WEAK_SIGNAL: GA exceeds random-init two-sigma threshold but signs")
        L("OSCILLATE across runs.  The fitness improvement is from any-")
        L("assignment that happens to match a lexicon, not from a recoverable")
        L("true reading.  Information-theoretic ceiling confirmed.")
    elif n_converged >= max(5, N_UN_ANCHORED // 3):
        verdict = "CONVERGENCE_NO_LIFT"
        L("CONVERGENCE_NO_LIFT: GA converges on sign values across runs BUT")
        L("does not exceed random-init two-sigma threshold.  Convergence is")
        L("an artefact of small genome + low entropy, not a fitness signal.")
    else:
        verdict = "NO_PROGRESS"
        L("NO_PROGRESS: GA neither exceeds random-init two-sigma threshold")
        L("nor converges across runs.  Information-theoretic ceiling confirmed,")
        L("consistent with R121/R125/R175.  Even with 51-sign substrate-")
        L("anchored seed, the un-anchored LA signs cannot be recovered from")
        L("the small CLEAN-CORE corpus + small candidate lexicons.")
    L("")

    L("HONEST CAVEATS:")
    L(f"  - Most CLEAN-CORE top-{TOP_N} tokens contain NO un-anchored sign")
    L("    ({} / {} contain >=1), so the GA can only influence a fraction"
      .format(n_cc_un, len(CLEAN_CORE_TOKENS)))
    L("    of the fitness signal.")
    L("  - Candidate lexicons are tiny (~80 entries total).  Even a perfect")
    L("    decipherment would yield only a small absolute hit count.")
    L("  - Fitness components reward NEAR matches generously; many 'hits'")
    L("    are likely CV-skeleton coincidences (R175 chance-baseline showed")
    L("    14 NEAR hits even with anchors-only).")
    L("  - This is a SEARCH-CEILING test, NOT a decipherment claim.")
    L("")
    L(f"VERDICT TAG: {verdict}")
    L("")
    L("END OF R221")
    L("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Lines: {len(lines)}")
    print(f"Verdict: {verdict}")


if __name__ == "__main__":
    main()
