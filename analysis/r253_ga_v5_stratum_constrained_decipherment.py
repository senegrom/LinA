"""
R253 -- GA v5: STRATUM-CONSTRAINED RANDOM DECIPHERMENT
==============================================================================

Context
-------
R221 (GA v3, substrate-anchored) and R227 (GA v4, cluster-constrained) both
hit NO_PROGRESS verdicts -- the un-anchored LA signs could not be recovered
from the small corpus + small candidate lexicons.  Both searched a too-large
unconstrained space (~30 values per sign across 25 signs).

This R253 v5 takes a different approach: bake the 3-stratum substrate model
directly into the GA's chromosome representation, dramatically reducing the
search space.  Per the R55/R57/R58/R59/R60 + R178/R181/R211/R213/R243
findings:

    Stratum L0_NEO  (~60% of signs):  Aegean-Anatolian Neolithic acrolect.
                                      The CV admin layer ("LA-CORE").
                                      Phonemic inventory: 5 vowels {a,i,u,e,o},
                                      8 consonants {p,t,k,m,n,r,s,l}.
    Stratum L1_TYR  (~25% of signs):  Genetic Tyrsenian layer.
                                      Etruscan-like inventory: 4 vowels
                                      {a,i,u,e}, fricative-heavy consonants
                                      {f,h,th,s,z,k,p,t,n,m,r,l}.
    Stratum L2_HAT  (~15% of signs):  Anatolian-areal (Hattic-like).
                                      6 vowels {a,i,u,e,o,a:}, simpler set
                                      {p,t,k,s,n,m,l,r,w,j}.

Each LA sign is assigned (chromosome): (stratum_id, phon_value_in_inventory).
The total search space drops from ~30^N_unanchored to ~3 * (max_inv_size) per
sign, but with strong correlation constraints (high-freq signs should be L0,
known toponyms should be L2, religious context tokens should match theonym
shapes, etc.).

Fitness function (multi-component)
----------------------------------
(a)  Cognate match per stratum: ascertain whether the rendered token matches
     a known L0/L1/L2 cognate from the established cognate list (R178/R181/
     R211/R213/R243 substrate inventory).  Reward >=3 matches per stratum.
(b)  Admin-tablet syntax: do the L0-rendered admin tablet phrases follow
     the documented "X-X-X-numeral-totalsigns" pattern?  Reward valid syntax.
(c)  Theonym shape on libation tables: do religious-context tokens
     (those occurring on libation/cult inscriptions) follow CVCV-na, CVCV-ja
     endings characteristic of substrate theonyms (A-TA-NA, JA-SA-SA-RA)?
(d)  Frequency-prior penalty: high-frequency LA signs (top 20 by attestation)
     should be in stratum L0 admin acrolect, NOT L1 or L2.
(e)  Toponym-stratum penalty: well-known LA toponyms placed in WRONG
     stratum.  KU-NI-SU (Knossos) should be L2-Anatolian-areal; JA-SA-SA-RA
     theonym family should be L0/L2 (not L1 Tyrsenian-specific).

GA parameters
-------------
Population        : 200
Generations       : 500 (early-stop on no-progress for 50 gens)
Crossover         : uniform crossover at SIGN level (preserves sign-coherence)
Mutation          : 2% per locus + 0.5% stratum-flip mutation
Elitism           : top 10% preserved
Independent runs  : 5 (different random seeds)

Honest framing
--------------
Decipherment search problems with this structure are computationally
hopeless without anchor cognates; the GA is a STRESS TEST, not a serious
decipherment attempt.  We document whatever happens.

A "success" looks like: GA converges across runs AND recovers known cognates
AND makes coherent assignments to the 80%+ unassigned signs.
A "failure" looks like: GA stuck in local optimum or fitness plateau below
the trivial baseline.

Output: r253_ga_v5_stratum_constrained_decipherment_results.txt
Stdlib-only Python 3.14, no PYTHONIOENCODING prefix.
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
OUT = ROOT / "analysis" / "r253_ga_v5_stratum_constrained_decipherment_results.txt"

# ---------------------------------------------------------------------------
# 1.  ANCHORED SIGN TABLE (R175 / R221 / R227 identical)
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

# All LA signs in our GA universe -- anchored + un-anchored.
# For GA v5 (stratum-constrained) we operate on ALL signs (anchored ones
# get their stratum assigned by the GA but their phonetic VALUE is held to
# the AB-attested value; un-anchored signs get both stratum + value via GA).
# This lets us test the stratum-coherence story across the entire syllabary.
ALL_SIGNS = sorted(ANCHORED_VALUES) + [
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316",
    "*317", "*318", "*319", "*320", "*321", "*322", "*323",
    "*324", "*325", "*326", "*329",
]
UN_ANCHORED_SIGNS = [s for s in ALL_SIGNS if s.startswith("*")]
ANCHORED_SIGN_VALUES = [s for s in ALL_SIGNS if not s.startswith("*")]

# ---------------------------------------------------------------------------
# 2.  STRATUM-CONSTRAINED PHONETIC INVENTORIES
# ---------------------------------------------------------------------------
# L0_NEO: Aegean-Anatolian Neolithic acrolect (H_NEO from R58/R59).
# CV inventory built from 5 vowels x 8 consonants + bare vowels.
L0_VOWELS = ["a", "i", "u", "e", "o"]
L0_CONS = ["p", "t", "k", "m", "n", "r", "s", "l"]
L0_INVENTORY = []
for v in L0_VOWELS:
    L0_INVENTORY.append(v)  # bare vowel
for c in L0_CONS:
    for v in L0_VOWELS:
        L0_INVENTORY.append(c + v)
# = 5 + 8*5 = 45 values

# L1_TYR: Tyrsenian-compatible (Etruscan-like, fricative-heavy).
# 4 vowels, fricatives + obstruents.
L1_VOWELS = ["a", "i", "u", "e"]
L1_CONS = ["f", "h", "th", "s", "z", "k", "p", "t", "n", "m", "r", "l"]
L1_INVENTORY = []
for v in L1_VOWELS:
    L1_INVENTORY.append(v)
for c in L1_CONS:
    for v in L1_VOWELS:
        L1_INVENTORY.append(c + v)
# = 4 + 12*4 = 52 values

# L2_HAT: Hattic-compatible (Anatolian-areal).
# 6 vowels (including aa), simpler consonant set with semivowels.
L2_VOWELS = ["a", "i", "u", "e", "o", "aa"]
L2_CONS = ["p", "t", "k", "s", "n", "m", "l", "r", "w", "j"]
L2_INVENTORY = []
for v in L2_VOWELS:
    L2_INVENTORY.append(v)
for c in L2_CONS:
    for v in L2_VOWELS:
        L2_INVENTORY.append(c + v)
# = 6 + 10*6 = 66 values

STRATUM_INV = {
    "L0_NEO": L0_INVENTORY,
    "L1_TYR": L1_INVENTORY,
    "L2_HAT": L2_INVENTORY,
}
STRATUM_NAMES = ["L0_NEO", "L1_TYR", "L2_HAT"]

# ---------------------------------------------------------------------------
# 3.  CORPUS / LEXEME CLASSIFICATION  (R55 verbatim, abbreviated)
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


def load_corpus_tokens() -> tuple[Counter, dict]:
    """Return (token_counts, token_sites)."""
    with CORPUS.open("r", encoding="utf-8") as f:
        data = json.load(f)
    tok_counts: Counter = Counter()
    tok_sites: dict[str, set] = {}
    for insc_name, insc in data.items():
        site = insc.get("site") or insc.get("findspot") or ""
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
            tok_sites.setdefault(w, set()).add(site)
    return tok_counts, tok_sites


# ---------------------------------------------------------------------------
# 4.  KNOWN COGNATE INVENTORY (R178 / R181 / R211 / R213 / R243)
# ---------------------------------------------------------------------------
# Established substrate cognates with stratum assignment.
# Each entry: LA-token -> (expected_value, stratum, source)

L0_COGNATES = {
    # admin acrolect (Neolithic-Aegean substrate)
    "KU-RO":       ("kuro",      "L0_NEO", "R226 admin 'total'"),
    "KI-RO":       ("kiro",      "L0_NEO", "R226 admin 'deficit'"),
    "PA-I-TO":     ("paito",     "L0_NEO", "R28 Keftiu Phaistos"),
    "SU-KI-RI-TA": ("sukirita",  "L0_NEO", "R28 Keftiu Sybrita"),
    "SE-TO-I-JA":  ("setoija",   "L0_NEO", "R28 Keftiu Setoia"),
    "A-DU":        ("adu",       "L0_NEO", "R226 personnel"),
    "MA-DI":       ("madi",      "L0_NEO", "R226 personnel"),
    "DA-RE":       ("dare",      "L0_NEO", "R226 personnel"),
    "DA-RI-DA":    ("darida",    "L0_NEO", "R226 personnel"),
    "KI-DA-RO":    ("kidaro",    "L0_NEO", "R226 personnel"),
    "JE-DI":       ("jedi",      "L0_NEO", "R226 personnel"),
}

L1_COGNATES = {
    # Tyrsenian-specific (Etruscan cognates passing STRICT)
    "SI-KA":       ("zica",      "L1_TYR", "R44 STRICT 'inscribed'"),
    "MU-RU":       ("mulu",      "L1_TYR", "R44 STRICT 'votive'"),
    "MA-RU":       ("maru",      "L1_TYR", "R44 STRICT 'magistrate'"),
    "A-TA-RE":     ("atharu",    "L1_TYR", "R44 STRICT 'lyre'"),
    "TU-RU-SA":    ("turuca",    "L1_TYR", "R44 'gave/dedicated'"),
}

L2_COGNATES = {
    # Anatolian-areal (Hattic / Hittite / Luwian)
    "JA-SA-SA-RA":   ("isassara",   "L2_HAT", "R148 Hattic queen / lady"),
    "JA-SA-SA-RA-ME":("isassarame", "L2_HAT", "R148 Hattic theonym variant"),
    "A-SA-SA-RA":    ("asasara",    "L2_HAT", "R148 Hattic variant"),
    "KU-NI-SU":      ("kunisu",     "L2_HAT", "Egyptian kn-w-s3 = Knossos"),
    "A-TA-NA":       ("atana",      "L2_HAT", "Pre-Greek Athana (R243 spine)"),
    "DI-KI-TE":      ("dikite",     "L2_HAT", "Pre-Greek Dikte (R243)"),
    "I-DA":          ("ida",        "L2_HAT", "Pre-Greek Mt. Ida (R243)"),
    "I-DA-MA-TE":    ("idamate",    "L2_HAT", "Pre-Greek Mater Idaia (R243)"),
    "DA-MA-TE":      ("damate",     "L2_HAT", "Pre-Greek Demeter (R243)"),
    "KA-NA":         ("kana",       "L2_HAT", "Hattic narasi/kana"),
    "A-TA":          ("atta",       "L2_HAT", "Anatolian father"),
    "TA-NA":         ("tana",       "L2_HAT", "Anatolian -na"),
}

ALL_COGNATES = {**L0_COGNATES, **L1_COGNATES, **L2_COGNATES}

# ---------------------------------------------------------------------------
# 5.  RELIGIOUS / LIBATION CONTEXT TOKENS (theonym shape rewards)
# ---------------------------------------------------------------------------
# Tokens documented to occur primarily on libation tables and cult inscriptions
# (R26, R27 libation_formula analysis).  These should match theonym shapes:
#   CVCV-na / CVCV-ja / CV-CV-CV-na / etc.
RELIGIOUS_TOKENS = {
    "A-TA-NA", "A-TA-NA-DI-WA-JA", "JA-SA-SA-RA", "JA-SA-SA-RA-ME",
    "JA-SA-SA-RA-MA", "A-SA-SA-RA", "I-DA-MA-TE", "DA-MA-TE",
    "DI-KI-TU", "DI-KI-TE", "A-TA-I-*301-WA-JA",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-NA-SI",
    "I-NA-JA-RE-TA", "I-PI-NA-MA", "TA-NA-I-*301-TI",
}

# Admin tablet syntax test set: tokens occurring on HT admin tablets in
# X-X-X-numeral-totalsigns patterns.  These should be L0 admin acrolect.
ADMIN_TABLET_TOKENS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RU",
    "A-DU", "MA-DI", "DA-RE", "KU-PA3-NU", "DA-RI-DA",
    "KI-DA-RO", "JE-DI", "DA-KA", "I-RA2", "PA-JA-RE",
    "SI-RU-TE", "MI-NU-TE", "KU-PA",
}

# High-freq LA signs (R226 top 20 by attestation in the corpus).
# These should be L0 (admin acrolect) -- penalty if assigned L1/L2.
HIGH_FREQ_SIGNS = {
    "KU", "KA", "SI", "RO", "TE", "ZE", "I", "TA", "A", "KI",
    "O", "RE", "PA", "DI", "NA", "TI", "JA", "MA", "TU", "DA",
}


# ---------------------------------------------------------------------------
# 6.  RENDERING
# ---------------------------------------------------------------------------
def render_token(token: str, sign_to_value: dict[str, str]) -> str:
    """Render LA token to lowercase phonetic string using sign_to_value mapping.

    sign_to_value is a flat dict: AB-syllable or *XXX -> phonetic value.
    """
    syls = word_syllables(token)
    out = []
    for s in syls:
        if s in sign_to_value:
            out.append(sign_to_value[s].lower())
        elif s in KNOWN_SYLLABLES:
            # Fall through: an anchored syllable not in genome (shouldn't
            # happen) -- use its LA value lowercase
            out.append(s.lower())
        elif s.startswith("*"):
            out.append("X")
        else:
            out.append("X")
    return "".join(out)


def consonant_skeleton(s: str) -> str:
    return re.sub(r"[aeiou]", "", s.replace("aa", "a"))


def cognate_match(rendered: str, target: str) -> str:
    """Return 'EXACT' / 'NEAR' / 'NONE' for cognate match."""
    r = rendered.lower().replace("aa", "a").replace("th", "t")
    t = target.lower().replace("aa", "a").replace("th", "t").replace("sh", "s")
    if r == t:
        return "EXACT"
    r_sk = consonant_skeleton(r)
    t_sk = consonant_skeleton(t)
    if not r_sk or not t_sk or len(r_sk) < 2 or len(t_sk) < 2:
        return "NONE"
    if r_sk[0] != t_sk[0]:
        return "NONE"
    if len(r_sk) != len(t_sk):
        # allow one-syllable difference for compound names
        if abs(len(r_sk) - len(t_sk)) > 1:
            return "NONE"
        # truncate to shorter
        if len(r_sk) > len(t_sk):
            r_sk = r_sk[:len(t_sk)]
        else:
            t_sk = t_sk[:len(r_sk)]
    mismatches = sum(1 for a, b in zip(r_sk, t_sk) if a != b)
    if mismatches == 0:
        return "NEAR"
    if mismatches == 1 and len(r_sk) >= 3:
        return "NEAR"
    return "NONE"


# ---------------------------------------------------------------------------
# 7.  CHROMOSOME REPRESENTATION
# ---------------------------------------------------------------------------
# A chromosome is two dicts:
#   stratum:  sign -> "L0_NEO" / "L1_TYR" / "L2_HAT"
#   value:    sign -> phonetic value (drawn from stratum's inventory)
# Anchored signs have their AB-attested phonetic value held FIXED but their
# stratum is chosen by the GA.
# Un-anchored signs (*301-*329) have BOTH stratum and value chosen by GA.


def random_chromosome(rng: random.Random) -> tuple[dict[str, str], dict[str, str]]:
    """Initialise a random chromosome with stratum prior weighted ~60/25/15."""
    stratum: dict[str, str] = {}
    value: dict[str, str] = {}
    prior = ["L0_NEO"] * 60 + ["L1_TYR"] * 25 + ["L2_HAT"] * 15
    for sign in ALL_SIGNS:
        s = rng.choice(prior)
        stratum[sign] = s
        if sign in ANCHORED_VAL:
            # Hold phonetic value fixed at AB-attested value
            value[sign] = ANCHORED_VAL[sign].lower()
        elif sign in ANCHORED_VALUES:
            # The sign IS its value (e.g. "KA")
            value[sign] = sign.lower()
        else:
            # Un-anchored *XXX: pick from stratum's inventory
            value[sign] = rng.choice(STRATUM_INV[s])
    return stratum, value


def chromosome_to_signmap(stratum: dict, value: dict) -> dict[str, str]:
    """Build flat sign -> value mapping for rendering."""
    return dict(value)


# ---------------------------------------------------------------------------
# 8.  FITNESS COMPONENTS
# ---------------------------------------------------------------------------
def fit_cognates(stratum: dict, value: dict) -> tuple[int, int, int, list[str]]:
    """Returns (n_L0, n_L1, n_L2, recovered_list) cognate matches.

    A cognate is "recovered" if the chromosome renders the LA token to a
    string that matches the expected substrate value (EXACT or NEAR).
    """
    sign_map = chromosome_to_signmap(stratum, value)
    recovered = []
    n_L0 = n_L1 = n_L2 = 0
    for la_tok, (target, target_stratum, source) in ALL_COGNATES.items():
        rendered = render_token(la_tok, sign_map)
        if "X" in rendered or "x" in rendered:
            continue
        match = cognate_match(rendered, target)
        if match in ("EXACT", "NEAR"):
            recovered.append(f"{la_tok} -> {rendered} ~ {target} ({match}, {target_stratum})")
            if target_stratum == "L0_NEO":
                n_L0 += 1
            elif target_stratum == "L1_TYR":
                n_L1 += 1
            else:
                n_L2 += 1
    return n_L0, n_L1, n_L2, recovered


def fit_theonym_shape(stratum: dict, value: dict) -> int:
    """Reward religious-context tokens that end in -na / -ja shapes.

    For each religious token whose rendering ends in a vowel after na/ja/ma/ra
    (theonym-like termination), +1.
    """
    sign_map = chromosome_to_signmap(stratum, value)
    score = 0
    for tok in RELIGIOUS_TOKENS:
        rendered = render_token(tok, sign_map)
        if "X" in rendered or "x" in rendered:
            continue
        if rendered.endswith(("na", "ja", "ra", "ma", "ta", "te", "re")):
            score += 1
    return score


def fit_admin_syntax(stratum: dict, value: dict) -> int:
    """Reward chromosome whose L0 admin tokens have admin-shape renderings.

    Admin shape: 2-4 syllable, CV-CV-CV pattern, no exotic phonemes.
    Token must be in L0 stratum (all its component anchored signs must be
    L0, or it must be in ADMIN_TABLET_TOKENS).
    """
    sign_map = chromosome_to_signmap(stratum, value)
    score = 0
    for tok in ADMIN_TABLET_TOKENS:
        # Get all signs in the token
        syls = word_syllables(tok)
        token_strata = [stratum.get(s, "?") for s in syls if s in ALL_SIGNS]
        if not token_strata:
            continue
        # Predominant stratum in this token
        if token_strata.count("L0_NEO") >= len(token_strata) - 1:
            # mostly L0 -- reward shape
            rendered = render_token(tok, sign_map)
            if "X" in rendered or "x" in rendered:
                continue
            n_sylls = len(syls)
            if 2 <= n_sylls <= 4 and len(rendered) <= 12:
                score += 1
    return score


def pen_high_freq_misassign(stratum: dict, value: dict) -> int:
    """Penalty: each high-freq sign placed in L1 or L2 (not L0)."""
    penalty = 0
    for sign in HIGH_FREQ_SIGNS:
        s = stratum.get(sign)
        if s and s != "L0_NEO":
            penalty += 1
    return penalty


def pen_toponym_misassign(stratum: dict, value: dict) -> int:
    """Penalty: well-known toponyms whose stratum doesn't match expectation.

    KU-NI-SU (Knossos) -- expected stratum has the L2 cognate file, but the
    R28/R209 evidence treats Knossos as Anatolian-areal/Aegean-substrate.
    For the GA's purpose: KU-NI-SU should have its component signs MOSTLY
    in L0 or L2 (not L1).
    JA-SA-SA-RA (Hattic theonym family): should be L2 (Anatolian-areal).
    """
    penalty = 0
    # KU-NI-SU: KU + NI + SU.  All should be L0/L2.
    for s in ("KU", "NI", "SU"):
        if stratum.get(s) == "L1_TYR":
            penalty += 1
    # JA-SA-SA-RA family: JA + SA + RA.  Should be L2 (Anatolian-areal).
    for s in ("JA", "SA", "RA"):
        if stratum.get(s) == "L1_TYR":
            penalty += 1
    return penalty


def pen_jasara_admin_misclassify(stratum: dict, value: dict) -> int:
    """User-specified: JA-SA-SA-RA-A is the libation header; its component
    signs should NOT be L0 admin acrolect (it's a theonym, L2 areal).
    Penalize if SA-SA-RA core signs are L0.
    """
    penalty = 0
    # Only penalize SA being L0 specifically (since JA, RA are too high-freq
    # to easily move; the SA position is the diagnostic).
    if stratum.get("SA") == "L0_NEO":
        penalty += 1
    return penalty


def fitness(stratum: dict, value: dict) -> tuple[float, dict]:
    """Total fitness + component breakdown."""
    n_L0, n_L1, n_L2, recovered = fit_cognates(stratum, value)
    theonym = fit_theonym_shape(stratum, value)
    admin = fit_admin_syntax(stratum, value)
    pen_hf = pen_high_freq_misassign(stratum, value)
    pen_topo = pen_toponym_misassign(stratum, value)
    pen_jasara = pen_jasara_admin_misclassify(stratum, value)

    # Reward >=3 matches per stratum: bonus
    stratum_bonus = 0
    if n_L0 >= 3: stratum_bonus += 2
    if n_L1 >= 3: stratum_bonus += 2
    if n_L2 >= 3: stratum_bonus += 2

    total = float(
        2 * n_L0 + 2 * n_L1 + 2 * n_L2
        + stratum_bonus
        + theonym
        + admin
        - 0.5 * pen_hf
        - 1.0 * pen_topo
        - 0.5 * pen_jasara
    )
    return total, {
        "n_L0_cog": n_L0,
        "n_L1_cog": n_L1,
        "n_L2_cog": n_L2,
        "stratum_bonus": stratum_bonus,
        "theonym_shape": theonym,
        "admin_syntax": admin,
        "pen_high_freq": pen_hf,
        "pen_toponym": pen_topo,
        "pen_jasara": pen_jasara,
        "total": total,
        "recovered_cognates": recovered,
    }


# ---------------------------------------------------------------------------
# 9.  GA OPERATORS
# ---------------------------------------------------------------------------
def mutate(stratum: dict, value: dict, rate_locus: float, rate_strflip: float,
           rng: random.Random) -> tuple[dict, dict]:
    """Mutate chromosome: each locus has chance to change value; each sign
    has small chance to flip stratum (changes its inventory)."""
    new_stratum = dict(stratum)
    new_value = dict(value)
    for sign in ALL_SIGNS:
        # Stratum-flip mutation
        if rng.random() < rate_strflip:
            new_s = rng.choice([s for s in STRATUM_NAMES if s != new_stratum[sign]])
            new_stratum[sign] = new_s
            if sign not in ANCHORED_VAL and sign not in ANCHORED_VALUES:
                # Re-sample value from new stratum's inventory
                new_value[sign] = rng.choice(STRATUM_INV[new_s])
        # Locus value mutation (un-anchored signs only)
        if sign not in ANCHORED_VAL and sign not in ANCHORED_VALUES:
            if rng.random() < rate_locus:
                new_value[sign] = rng.choice(STRATUM_INV[new_stratum[sign]])
    return new_stratum, new_value


def crossover(a: tuple[dict, dict], b: tuple[dict, dict],
              rng: random.Random) -> tuple[dict, dict]:
    """Uniform crossover at sign level (preserves stratum coherence)."""
    a_str, a_val = a
    b_str, b_val = b
    new_stratum: dict[str, str] = {}
    new_value: dict[str, str] = {}
    for sign in ALL_SIGNS:
        if rng.random() < 0.5:
            new_stratum[sign] = a_str[sign]
            new_value[sign] = a_val[sign]
        else:
            new_stratum[sign] = b_str[sign]
            new_value[sign] = b_val[sign]
    return new_stratum, new_value


def tournament(pop_fit: list, k: int, rng: random.Random) -> tuple[dict, dict]:
    cands = rng.sample(pop_fit, min(k, len(pop_fit)))
    cands.sort(key=lambda x: -x[1])
    return cands[0][0]


# ---------------------------------------------------------------------------
# 10.  GA MAIN LOOP
# ---------------------------------------------------------------------------
def run_ga(pop_size: int,
           generations: int,
           mut_locus: float,
           mut_strflip: float,
           tour_k: int,
           elite_frac: float,
           early_stop: int,
           rng: random.Random) -> tuple[list[dict], tuple[dict, dict], dict]:
    """Run one GA run.  Returns (history, best_chrom, summary)."""
    pop = [random_chromosome(rng) for _ in range(pop_size)]
    pop_fit: list = []
    for chrom in pop:
        total, comps = fitness(*chrom)
        pop_fit.append((chrom, total, comps))

    history: list[dict] = []
    best_score = max(pop_fit, key=lambda x: x[1])[1]
    best_chrom = max(pop_fit, key=lambda x: x[1])[0]
    no_improve = 0
    elite_n = max(1, int(elite_frac * pop_size))

    for gen in range(generations):
        pop_fit.sort(key=lambda x: -x[1])
        scores = [f for _, f, _ in pop_fit]
        gen_best = scores[0]
        gen_mean = sum(scores) / len(scores)
        gen_worst = scores[-1]
        history.append({
            "gen": gen,
            "best": gen_best,
            "mean": gen_mean,
            "worst": gen_worst,
        })

        if gen_best > best_score + 1e-9:
            best_score = gen_best
            best_chrom = (dict(pop_fit[0][0][0]), dict(pop_fit[0][0][1]))
            no_improve = 0
        else:
            no_improve += 1

        if no_improve >= early_stop:
            history.append({
                "gen": gen + 1,
                "early_stop": True,
                "best": best_score,
                "mean": gen_mean,
                "worst": gen_worst,
            })
            break

        # Build next generation
        new_pop = [chrom for chrom, _, _ in pop_fit[:elite_n]]
        while len(new_pop) < pop_size:
            simple_pf = [(c, f) for c, f, _ in pop_fit]
            pa = tournament(simple_pf, tour_k, rng)
            pb = tournament(simple_pf, tour_k, rng)
            child = crossover(pa, pb, rng)
            child = mutate(child[0], child[1], mut_locus, mut_strflip, rng)
            new_pop.append(child)

        pop_fit = []
        for chrom in new_pop:
            total, comps = fitness(*chrom)
            pop_fit.append((chrom, total, comps))

    # Final best
    pop_fit.sort(key=lambda x: -x[1])
    if pop_fit[0][1] > best_score:
        best_score = pop_fit[0][1]
        best_chrom = pop_fit[0][0]

    best_total, best_comps = fitness(*best_chrom)
    return history, best_chrom, {
        "best_score": best_score,
        "best_comps": best_comps,
        "top5": [(c, f, comps) for c, f, comps in pop_fit[:5]],
    }


# ---------------------------------------------------------------------------
# 11.  MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    L = lines.append

    L("=" * 78)
    L("R253  --  GA v5: STRATUM-CONSTRAINED RANDOM DECIPHERMENT")
    L("=" * 78)
    L(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    L("")
    L("Premise: R221 GA v3 + R227 GA v4 both NO_PROGRESS.  This GA v5 bakes")
    L("the 3-stratum substrate model directly into the chromosome:")
    L("  - L0_NEO (Aegean-Anatolian Neolithic / admin acrolect)")
    L("  - L1_TYR (genetic Tyrsenian / Etruscan-like)")
    L("  - L2_HAT (Anatolian-areal / Hattic-like)")
    L("Each LA sign gets a stratum + a value drawn from that stratum's")
    L("phonetic inventory.")
    L("")
    L(f"All LA signs in scope        : {len(ALL_SIGNS)}")
    L(f"  Anchored (value fixed)     : {len(ANCHORED_SIGN_VALUES)}")
    L(f"  Un-anchored (*XXX)         : {len(UN_ANCHORED_SIGNS)}")
    L(f"L0_NEO inventory size        : {len(L0_INVENTORY)}")
    L(f"L1_TYR inventory size        : {len(L1_INVENTORY)}")
    L(f"L2_HAT inventory size        : {len(L2_INVENTORY)}")
    L(f"Cognate inventory            : L0={len(L0_COGNATES)} L1={len(L1_COGNATES)} L2={len(L2_COGNATES)}")
    L(f"Religious tokens (theonym)   : {len(RELIGIOUS_TOKENS)}")
    L(f"Admin tablet tokens          : {len(ADMIN_TABLET_TOKENS)}")
    L(f"High-freq signs (must be L0) : {len(HIGH_FREQ_SIGNS)}")
    L("")

    # --------------------------------------------------------------
    # BASELINES
    # --------------------------------------------------------------
    L("=" * 78)
    L("A.  BASELINES")
    L("=" * 78)
    L("")

    rng_baseline = random.Random(20260521)
    random_scores = []
    random_recoveries = []
    n_baseline = 100
    for _ in range(n_baseline):
        chrom = random_chromosome(rng_baseline)
        total, comps = fitness(*chrom)
        random_scores.append(total)
        random_recoveries.append(len(comps["recovered_cognates"]))
    rand_mean = sum(random_scores) / len(random_scores)
    rand_sd = statistics.pstdev(random_scores)
    rand_min = min(random_scores)
    rand_max = max(random_scores)
    rec_mean = sum(random_recoveries) / len(random_recoveries)
    rec_max = max(random_recoveries)
    L(f"Random initialisation baseline (n={n_baseline} chromosomes, no GA):")
    L(f"  mean fitness                : {rand_mean:.2f}")
    L(f"  std dev                     : {rand_sd:.2f}")
    L(f"  min / max                   : {rand_min:.2f} / {rand_max:.2f}")
    L(f"  mean cognate recoveries     : {rec_mean:.2f}")
    L(f"  max cognate recoveries      : {rec_max}")
    L("")

    # Frozen-anchor baseline: all anchored signs L0, un-anchored signs random.
    # This represents the "scribal stratum prior" baseline.
    rng_seed_baseline = random.Random(20260522)
    seeded_scores = []
    for _ in range(n_baseline):
        chrom = random_chromosome(rng_seed_baseline)
        # Force anchored signs to L0
        for s in ANCHORED_SIGN_VALUES:
            chrom[0][s] = "L0_NEO"
        total, comps = fitness(*chrom)
        seeded_scores.append(total)
    seed_mean = sum(seeded_scores) / len(seeded_scores)
    seed_sd = statistics.pstdev(seeded_scores)
    seed_max = max(seeded_scores)
    L(f"Seeded baseline (anchored signs forced L0; n={n_baseline}):")
    L(f"  mean fitness                : {seed_mean:.2f}")
    L(f"  std dev                     : {seed_sd:.2f}")
    L(f"  max                         : {seed_max:.2f}")
    L("")

    # Two-sigma threshold
    threshold = rand_mean + 2 * rand_sd
    L(f"Two-sigma random threshold    : {threshold:.2f}")
    L("")

    # --------------------------------------------------------------
    # GA RUNS
    # --------------------------------------------------------------
    L("=" * 78)
    L("B.  GA RUNS")
    L("=" * 78)
    L("")

    POP = 200
    GENS = 500
    MUT_LOCUS = 0.02
    MUT_STRFLIP = 0.005
    KTOUR = 4
    ELITE_FRAC = 0.10
    EARLY_STOP = 50
    N_RUNS = 5

    L(f"Population         : {POP}")
    L(f"Generations        : {GENS} (early-stop on no-progress {EARLY_STOP})")
    L(f"Mutation locus     : {MUT_LOCUS}")
    L(f"Mutation str-flip  : {MUT_STRFLIP}")
    L(f"Tournament k       : {KTOUR}")
    L(f"Elitism            : top {int(ELITE_FRAC*100)}% ({int(ELITE_FRAC*POP)})")
    L(f"Independent runs   : {N_RUNS}")
    L("")

    all_runs = []
    for run_id in range(N_RUNS):
        seed = 20260521 + run_id * 17
        rng = random.Random(seed)
        history, best_chrom, summary = run_ga(
            pop_size=POP,
            generations=GENS,
            mut_locus=MUT_LOCUS,
            mut_strflip=MUT_STRFLIP,
            tour_k=KTOUR,
            elite_frac=ELITE_FRAC,
            early_stop=EARLY_STOP,
            rng=rng,
        )
        all_runs.append({
            "run_id": run_id,
            "seed": seed,
            "history": history,
            "best_chrom": best_chrom,
            "best_score": summary["best_score"],
            "best_comps": summary["best_comps"],
            "top5": summary["top5"],
        })

        c = summary["best_comps"]
        L(f"--- Run {run_id+1}/{N_RUNS}  (seed={seed}) ---")
        L(f"  Generations run         : {len(history)}")
        L(f"  Best fitness            : {summary['best_score']:.2f}")
        L(f"  Components: L0cog={c['n_L0_cog']} L1cog={c['n_L1_cog']} "
          f"L2cog={c['n_L2_cog']} bonus={c['stratum_bonus']} "
          f"theonym={c['theonym_shape']} admin={c['admin_syntax']}")
        L(f"  Penalties: HF={c['pen_high_freq']} topo={c['pen_toponym']} "
          f"jasara={c['pen_jasara']}")
        # Fitness curve sample
        h0 = history[0]
        hL = history[-1]
        sampled = history[::max(1, len(history)//8)]
        if sampled[-1] != hL:
            sampled.append(hL)
        L(f"  Fitness curve:")
        L(f"    {'gen':>5} {'best':>8} {'mean':>8} {'worst':>8}")
        for h in sampled:
            tag = " (early-stop)" if h.get("early_stop") else ""
            L(f"    {h['gen']:>5} {h['best']:>8.2f} {h['mean']:>8.2f} {h['worst']:>8.2f}{tag}")
        L(f"  Recovered cognates ({len(c['recovered_cognates'])}):")
        for rec in c['recovered_cognates'][:10]:
            L(f"    {rec}")
        if len(c['recovered_cognates']) > 10:
            L(f"    ... and {len(c['recovered_cognates']) - 10} more")
        L("")

    # --------------------------------------------------------------
    # CONVERGENCE ANALYSIS
    # --------------------------------------------------------------
    L("=" * 78)
    L("C.  CONVERGENCE ANALYSIS")
    L("=" * 78)
    L("")
    L("Sign-by-sign stratum convergence across runs:")
    L(f"  {'Sign':<10}{'Run1':<10}{'Run2':<10}{'Run3':<10}{'Run4':<10}{'Run5':<10}"
      f"{'Modal':<10}{'Agree':<8}")
    L("  " + "-" * 100)
    str_convergence = []
    for sign in ALL_SIGNS:
        strata = [r["best_chrom"][0][sign] for r in all_runs]
        c = Counter(strata)
        modal, modal_c = c.most_common(1)[0]
        str_convergence.append((sign, modal, modal_c, len(all_runs)))
        # Only print top-30 signs to keep output bounded
    # Print only un-anchored + a sample of anchored
    sample_signs = UN_ANCHORED_SIGNS + ANCHORED_SIGN_VALUES[:20]
    for sign in sample_signs:
        if sign not in ALL_SIGNS:
            continue
        strata = [r["best_chrom"][0][sign] for r in all_runs]
        c = Counter(strata)
        modal, modal_c = c.most_common(1)[0]
        L(f"  {sign:<10}" + "".join(f"{s:<10}" for s in strata) +
          f"{modal:<10}{modal_c}/{len(all_runs)}")
    L("")

    n_strat_conv = sum(1 for _, _, c, _ in str_convergence if c >= 3)
    n_strat_strong = sum(1 for _, _, c, _ in str_convergence if c >= 4)
    n_strat_unanchored_conv = sum(
        1 for sign, _, c, _ in str_convergence
        if sign in UN_ANCHORED_SIGNS and c >= 3
    )
    L(f"Signs with >=3/5 stratum agreement (CONVERGED)  : "
      f"{n_strat_conv} / {len(ALL_SIGNS)}")
    L(f"Signs with >=4/5 stratum agreement (STRONG)     : "
      f"{n_strat_strong} / {len(ALL_SIGNS)}")
    L(f"Un-anchored signs converged (>=3/5)            : "
      f"{n_strat_unanchored_conv} / {len(UN_ANCHORED_SIGNS)}")
    L("")

    # Value convergence for un-anchored signs
    L("Un-anchored sign value convergence:")
    L(f"  {'Sign':<10}{'Run1':<10}{'Run2':<10}{'Run3':<10}{'Run4':<10}{'Run5':<10}"
      f"{'Modal':<10}{'Agree':<8}")
    L("  " + "-" * 100)
    val_convergence = []
    for sign in UN_ANCHORED_SIGNS:
        vals = [r["best_chrom"][1][sign] for r in all_runs]
        c = Counter(vals)
        modal, modal_c = c.most_common(1)[0]
        val_convergence.append((sign, modal, modal_c, len(all_runs)))
        L(f"  {sign:<10}" + "".join(f"{v:<10}" for v in vals) +
          f"{modal:<10}{modal_c}/{len(all_runs)}")
    L("")
    n_val_conv = sum(1 for _, _, c, _ in val_convergence if c >= 3)
    L(f"Un-anchored signs with >=3/5 VALUE agreement   : "
      f"{n_val_conv} / {len(UN_ANCHORED_SIGNS)}")
    L("")

    # --------------------------------------------------------------
    # STRATUM HISTOGRAM (best chromosome from best run)
    # --------------------------------------------------------------
    L("=" * 78)
    L("D.  STRATUM HISTOGRAM (best chromosome, all runs)")
    L("=" * 78)
    L("")
    best_run = max(all_runs, key=lambda r: r["best_score"])
    L(f"Best run = {best_run['run_id']+1}, fitness = {best_run['best_score']:.2f}")
    L("")
    # Histogram
    for run in all_runs:
        c = Counter(run["best_chrom"][0].values())
        L(f"  Run {run['run_id']+1}  (fit={run['best_score']:.2f}):")
        for s in STRATUM_NAMES:
            n = c[s]
            pct = 100 * n / len(ALL_SIGNS)
            bar = "#" * int(pct / 2)
            L(f"    {s:<10}{n:>4}  {pct:>5.1f}%  {bar}")
        L("")

    # Expected: 60/25/15 from prior posteriors
    L("Reference (prior expectation from R55/R58/R60):")
    L(f"  L0_NEO  : ~60%")
    L(f"  L1_TYR  : ~25%")
    L(f"  L2_HAT  : ~15%")
    L("")

    # --------------------------------------------------------------
    # COGNATE RECOVERY DETAIL
    # --------------------------------------------------------------
    L("=" * 78)
    L("E.  COGNATE RECOVERY (best chromosome across runs)")
    L("=" * 78)
    L("")
    L(f"Best chromosome cognate hits ({len(best_run['best_comps']['recovered_cognates'])}):")
    for rec in best_run['best_comps']['recovered_cognates']:
        L(f"  {rec}")
    L("")
    # Tally recovered per stratum across runs
    L("Recoveries per stratum, per run:")
    L(f"  {'Run':<8}{'L0_cog':<10}{'L1_cog':<10}{'L2_cog':<10}{'total':<10}")
    L("  " + "-" * 50)
    for run in all_runs:
        c = run['best_comps']
        L(f"  R{run['run_id']+1:<7}{c['n_L0_cog']:<10}{c['n_L1_cog']:<10}"
          f"{c['n_L2_cog']:<10}{c['n_L0_cog']+c['n_L1_cog']+c['n_L2_cog']:<10}")
    L("")
    # Seeded recoveries: cognates that are "trivial" because the rendering
    # uses anchored values that map directly to the target.
    # We can identify them: a cognate is "trivially recovered" if all the
    # signs in its LA token are ANCHORED and the rendering matches by virtue
    # of the anchored values alone.
    L("Note: anchored-only cognates render to phonetic strings determined")
    L("purely by the (fixed) AB-syllabary values; their recovery does not")
    L("test the GA's search.  Below we tag which cognates depend on un-")
    L("anchored signs (GA-relevant) vs anchored-only (seeded):")
    L("")
    for la_tok, (target, st, src) in ALL_COGNATES.items():
        syls = word_syllables(la_tok)
        has_unanchored = any(s.startswith("*") for s in syls)
        tag = "GA-rel" if has_unanchored else "seeded"
        L(f"  {la_tok:<22} {target:<15} {st:<10} [{tag}]")
    L("")

    # --------------------------------------------------------------
    # COMPARISON TO BASELINES + VERDICT
    # --------------------------------------------------------------
    L("=" * 78)
    L("F.  COMPARISON TO BASELINES + VERDICT")
    L("=" * 78)
    L("")
    ga_best = best_run["best_score"]
    final_scores = [r["best_score"] for r in all_runs]
    score_mean = sum(final_scores) / len(final_scores)
    score_sd = statistics.pstdev(final_scores) if len(final_scores) > 1 else 0.0

    L(f"GA v5 best fitness            : {ga_best:.2f}")
    L(f"GA v5 inter-run mean / sd     : {score_mean:.2f} / {score_sd:.2f}")
    L(f"GA v5 inter-run range         : "
      f"{min(final_scores):.2f}  to  {max(final_scores):.2f}")
    L(f"Random-init baseline mean     : {rand_mean:.2f}  (sd={rand_sd:.2f})")
    L(f"Random-init baseline max      : {rand_max:.2f}")
    L(f"Seeded baseline (anchors L0)  : {seed_mean:.2f}  (max={seed_max:.2f})")
    L(f"Two-sigma threshold           : {threshold:.2f}")
    L("")

    # Did the GA do better than the seeded baseline?
    above_threshold = ga_best > threshold
    above_seeded = ga_best > seed_max
    inter_run_consistent = score_sd < (max(score_mean, 1.0) * 0.25)

    L(f"GA best > two-sigma threshold ? {above_threshold} "
      f"({ga_best:.2f} vs {threshold:.2f})")
    L(f"GA best > seeded max          ? {above_seeded} "
      f"({ga_best:.2f} vs {seed_max:.2f})")
    L(f"Inter-run consistency (sd<25%)? {inter_run_consistent} "
      f"(sd={score_sd:.2f})")
    L("")

    # Determine recoveries that are non-trivial (require un-anchored signs)
    non_trivial_recovered_per_run = []
    for run in all_runs:
        non_trivial = 0
        for rec in run['best_comps']['recovered_cognates']:
            # Format: "TOKEN -> render ~ target (MATCH, STRATUM)"
            la_tok = rec.split(" -> ")[0]
            syls = word_syllables(la_tok)
            if any(s.startswith("*") for s in syls):
                non_trivial += 1
        non_trivial_recovered_per_run.append(non_trivial)
    nt_max = max(non_trivial_recovered_per_run)
    L(f"Non-trivial (GA-relevant) cognate recoveries per run: "
      f"{non_trivial_recovered_per_run}")
    L(f"  Max non-trivial recoveries: {nt_max}")
    L("")

    # ----- VERDICT -----
    L("Verdict criteria:")
    L(f"  Above two-sigma threshold: {above_threshold}")
    L(f"  Stratum convergence (>=3/5 across all signs): "
      f"{n_strat_conv}/{len(ALL_SIGNS)} signs")
    L(f"  Stratum convergence on un-anchored signs: "
      f"{n_strat_unanchored_conv}/{len(UN_ANCHORED_SIGNS)}")
    L(f"  Un-anchored value convergence: "
      f"{n_val_conv}/{len(UN_ANCHORED_SIGNS)}")
    L(f"  Non-trivial cognate recoveries (best run): {nt_max}")
    L("")

    # Score thresholds
    sig_strat = n_strat_conv > 0.5 * len(ALL_SIGNS)
    val_recover_any = n_val_conv > 0
    any_nontrivial = nt_max > 0

    if above_threshold and sig_strat and any_nontrivial:
        verdict = "PROGRESS"
        L("PROGRESS: GA v5 fitness exceeds two-sigma random threshold,")
        L("stratum assignments converge across runs on majority of signs, AND")
        L("non-trivial cognates (those requiring un-anchored signs) are")
        L("spontaneously recovered.  This is the strongest possible result")
        L("but does NOT constitute decipherment -- the search-space reduction")
        L("via stratum constraints is doing most of the work; the value")
        L("assignments per un-anchored sign remain undertested.")
    elif above_threshold and sig_strat:
        verdict = "PARTIAL"
        L("PARTIAL: GA v5 fitness exceeds two-sigma random threshold AND")
        L("stratum assignments converge across runs, BUT non-trivial cognate")
        L("recovery (requiring un-anchored sign values) is zero or near-zero.")
        L("The GA has recovered the STRATUM STRUCTURE but not the actual sign-")
        L("to-value mapping for un-anchored signs.  Consistent with R221/R227")
        L("information-theoretic ceiling for value recovery.")
    elif sig_strat and not above_threshold:
        verdict = "CONVERGENCE_NO_LIFT"
        L("CONVERGENCE_NO_LIFT: Stratum convergence is artefact of the prior")
        L("(60/25/15) plus determinstic anchor-stratum drift.  No fitness")
        L("lift over random null.")
    elif above_threshold and not sig_strat:
        verdict = "WEAK_SIGNAL"
        L("WEAK_SIGNAL: GA exceeds random null but stratum assignments")
        L("oscillate across runs.  Fitness boost is from any-stratum-")
        L("assignment that happens to satisfy cognate-shape rewards.")
    else:
        verdict = "NO_PROGRESS"
        L("NO_PROGRESS: GA v5 matches R221/R227 verdict.  Even with the")
        L("3-stratum chromosome structure, the GA cannot recover sign values")
        L("from the small corpus + small cognate inventory.  The information-")
        L("theoretic ceiling is not breached by stratum constraints alone.")
    L("")

    L("HONEST CAVEATS:")
    L("  - The cognate inventory (n=28) is small.  A 'perfect' GA recovery")
    L("    would yield only 28 cognate hits absolute -- which is the same")
    L("    order of magnitude as the chance baseline (>= a few hits).")
    L("  - Anchored sign values are FIXED to their AB-attested syllables;")
    L("    the GA only chooses STRATUM for anchored signs (and stratum +")
    L("    value for *XXX un-anchored signs).  This means most of the")
    L("    stratum-convergence story is driven by which stratum-inventory")
    L("    is most compatible with the AB-attested syllabary.")
    L("  - The 60/25/15 prior is hardcoded into random_chromosome init")
    L("    and is therefore reproduced by random baseline too.")
    L("  - The stratum-flip mutation rate (0.5%) is small enough that")
    L("    most runs stay near their initialisation stratum mix.")
    L("  - This GA v5 is a STRESS TEST.  It tests whether a stratum-")
    L("    structured chromosome can RECOVER stratum assignments from")
    L("    cognate-fitness pressure.  It does NOT test value-recovery for")
    L("    un-anchored signs (which remains the harder problem R221/R227")
    L("    showed is computationally hopeless without anchor cognates).")
    L("")
    L(f"VERDICT TAG: {verdict}")
    L("")
    L("END OF R253")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Lines: {len(lines)}")
    print(f"Verdict: {verdict}")
    print(f"GA best fitness: {ga_best:.2f}")
    print(f"Random baseline mean: {rand_mean:.2f} (sd={rand_sd:.2f})")
    print(f"Stratum convergence: {n_strat_conv}/{len(ALL_SIGNS)} signs >=3/5")


if __name__ == "__main__":
    main()
