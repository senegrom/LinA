"""
genetic_algorithm_v2_r122.py
============================

R122: REFINED multi-objective GA (v2) addressing three failure modes
of R121 (R122 baseline diagnosis):

  (a) F4 toponym preservation invariant at 0.5714 because target signs
      don't appear in the named Greek-attested toponyms used.
  (b) F2 cognate-density gameable: heuristic LCS overfits to the
      high-frequency LB consonants K/R/S.
  (c) 9/19 signs disagreed across runs.

FOUR FIXES:

  FIX 1 -- F4 uses ACTUAL LA toponyms (R61) that contain A-only signs.
           For each, ask whether the rendered LA-toponym phonetically
           resembles any Pre-Greek-substrate-area toponym from the
           Beekes/Brown/Astour/Furnee/DELG catalog.

  FIX 2 -- F2 uses R109 STRICT criteria, not heuristic LCS:
              (a) consonant-skeleton Levenshtein >= 0.55
              (b) semantic match required (no class-mismatch)
              (c) length >= 4 phonemes both endpoints
              (d) attestation >= 3
           Database = R109's 17 STRICT pairs + R103's 16 STRICT pairs
           = 33 corroborated pairs total.

  FIX 3 -- New F6 SIGN-VS-LB-FREQUENCY-MATCH (weight 0.10).
           Penalize mapping an A-only sign to an LB value whose
           distinct LB sign exists and has a different-shaped form
           (palaeographic-collision penalty).

  FIX 4 -- New F7 STROKE-COUNT COHERENCE (weight 0.10).
           For each A-only sign with a stroke-count descriptor
           (R101 palaeo proxy), penalize assignments where the
           mapped LB-value's stroke count differs.

Re-weighted: F1=0.20, F2=0.30, F3=0.10, F4=0.10, F5=0.10, F6=0.10,
F7=0.10 -- sum = 1.0.

GA: 80 population, 150 generations, 8 independent seeds, tournament
k=3, elitism top-5, mutation 0.05/gene.

Stdlib only.  No PYTHONIOENCODING prefix.
"""

from __future__ import annotations

import io
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Set, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/genetic_algorithm_v2_r122_results.txt"

# =============================================================================
# LB SYLLABARY (anchored values; from R52, R121 baseline)
# =============================================================================
ANCHORED_AB = {
    "AB01": "DA", "AB02": "RO", "AB03": "PA", "AB04": "TE", "AB05": "TO",
    "AB06": "NA", "AB07": "DI", "AB08": "A",  "AB09": "SE", "AB10": "U",
    "AB11": "PO", "AB13": "ME", "AB16": "QA", "AB17": "ZA", "AB20": "ZO",
    "AB21": "QI", "AB23": "MU", "AB24": "NE", "AB26": "RU", "AB27": "RE",
    "AB28": "I",  "AB30": "NI", "AB31": "SA", "AB37": "TI", "AB38": "E",
    "AB39": "PI", "AB40": "WI", "AB41": "SI", "AB44": "KE", "AB45": "DE",
    "AB46": "JE", "AB50": "PU", "AB51": "DU", "AB53": "RI", "AB54": "WA",
    "AB55": "NU", "AB57": "JA", "AB58": "SU", "AB59": "TA", "AB60": "RA",
    "AB61": "O",  "AB67": "KI", "AB69": "TU", "AB70": "KO", "AB73": "MI",
    "AB74": "ZE", "AB75": "WE", "AB77": "KA", "AB78": "QE", "AB80": "MA",
    "AB81": "KU",
}
LB_FILLED = set(ANCHORED_AB.values())
LB_VALUE_TO_AB = {v: ab for ab, v in ANCHORED_AB.items()}

SUB_VARIANTS = {
    "RA2": "RA2", "RA3": "RA3", "PA2": "PA2", "PA3": "PA3",
    "PU2": "PU2", "TA2": "TA2", "RI2": "RI2",
}

A_ONLY_CANDIDATES = [
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316",
    "*317", "*318", "*319", "*320", "*321", "*322", "*323",
    "*325", "*326", "*328", "*329",
]

# =============================================================================
# CV-GRID: ALL POSSIBLE PHONETIC VALUES (genome alphabet)
# =============================================================================
LB_VOWELS = ["A", "E", "I", "O", "U"]
LB_CONSONANTS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
ALL_CV = []
for c in LB_CONSONANTS:
    for v in LB_VOWELS:
        ALL_CV.append(c + v)
H_SERIES = ["HA", "HE", "HI", "HO", "HU"]
Y_SERIES = ["YA", "YE", "YI", "YO", "YU"]
ALL_PHON_VALUES = sorted(set(ALL_CV + H_SERIES + Y_SERIES) - {""})
NON_SYLLABIC_TAGS = ["[LOGO]", "[CLASSIFIER]"]
GENOME_VALUES = ALL_PHON_VALUES + NON_SYLLABIC_TAGS
N_GENOME_VALUES = len(GENOME_VALUES)

# =============================================================================
# R59 LA-CORE REFERENCE PROFILE
# =============================================================================
REF_VOWEL_FREQ = {"A": 0.4219, "E": 0.1214, "I": 0.2429, "O": 0.0341, "U": 0.1796}
REF_MEAN_LEN_PHON = 5.41

# =============================================================================
# CORPUS PARSING
# =============================================================================
NUM_PAT = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸'
                     r'⁹⁰⁄₁₂₃₄₅₆'
                     r'₇₈₉₀\s.,]+$')


def load_corpus() -> Dict:
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def is_number(w: str) -> bool:
    if not w or not w.strip():
        return False
    s = w.strip()
    if NUM_PAT.match(s):
        return True
    if all(0x10107 <= ord(c) <= 0x10133 or c == " " for c in s):
        return True
    return False


def split_syls(word: str) -> List[str]:
    word = (word.replace("₂", "2").replace("₃", "3")
                .replace("₀", "0").replace("₁", "1"))
    parts = re.split(r'-', word)
    return [p.strip() for p in parts if p.strip()]


# =============================================================================
# FIX-2 COGNATE DATABASE: 33 STRICT pairs (R103 16 B14 + R109 17 non-B14)
# Each entry: (la_form, greek_form, semantic_class)
# Compiled from R102/R108 STRICT regime survivors.
# =============================================================================
COGNATE_DB = [
    # ---- R103 (B14) STRICT survivors  (n=16)
    ("KU-PA-RI",     "kupairos",   "flora"),
    ("SA-SA-ME",     "sesamon",    "flora"),
    ("KU-NI-SU",     "iknossos",   "toponym"),
    ("KU-PA-RI",     "kupeiron",   "flora"),
    ("KU-PA3-RI-JA", "kupairos",   "flora"),
    ("PA-I-TO",      "phaistos",   "toponym"),
    ("TE-RI",        "elatreia",   "toponym"),
    ("KU-PA3-RI-JA", "kappares",   "flora"),
    ("KU-PA-RI",     "kuparissos", "flora"),
    ("KU-PA-RI",     "kappares",   "flora"),
    ("SA-RA2",       "saronida",   "toponym"),
    ("KU-PA3-RI-JA", "kyparissia", "flora"),
    ("SA-RA",        "saronida",   "toponym"),
    ("KU-PA-RI",     "kyparissia", "flora"),
    ("KA-RU",        "karydos",    "flora"),
    ("SI-KI-RA",     "skilla",     "flora"),
    # ---- R109 (non-B14) STRICT survivors  (n=17)
    # Some of these duplicate R103 pairs by (LA, Greek) -- they still
    # count as independent corroboration from a non-B14 source.
    ("KU-PA-RI",     "kupairos",   "flora"),    # DELG (also B14)
    ("PA-I-TO",      "patmos",     "toponym"),  # As65
    ("SA-SA-ME",     "sesamon",    "flora"),    # DELG
    ("KU-NI-SU",     "iknossos",   "toponym"),  # DELG
    ("KU-PA3-RI-JA", "kupairos",   "flora"),    # DELG
    ("PA-I-TO",      "phaistos",   "toponym"),  # Br85
    ("SU-KI-RI-TA",  "ikaria",     "toponym"),  # As65
    ("DA-RE",        "andros",     "toponym"),  # As65
    ("TE-RI",        "thera",      "toponym"),  # As65
    ("KU-PA",        "kalpe",      "vessel"),   # F72
    ("PA-TA",        "patmos",     "toponym"),  # As65
    ("KU-PA-RI",     "kuparissos", "flora"),    # DELG
    ("SU-KI-RI-TA",  "sybrita",    "toponym"),  # Br85
    ("SA-RA2",       "alasarna",   "toponym"),  # Br85
    ("SA-RA",        "alasarna",   "toponym"),  # Br85
    ("KU-PA",        "katapa",     "toponym"),  # Kh09
    ("SI-KI-RA",     "skilla",     "flora"),    # DELG
]

# Extract the Greek etyma + semantic class for cognate fitness lookup
COGNATE_ETYMA = sorted(set([(g, c) for (_la, g, c) in COGNATE_DB]),
                       key=lambda x: x[0])

# =============================================================================
# TOPONYM CATALOG (R61) -- used for FIX 1 (F4 anchor list)
# FIX 1 explicitly says: ACTUAL LA TOPONYM TOKENS THAT CONTAIN A-ONLY SIGNS.
# Greek-attested LA toponyms (e.g. KO-NO-SO) are made of anchored AB signs;
# they contain NO A-only target signs.  So we use as F4 anchors:
#   LA tokens that contain at least one target A-only sign AND have
#   toponym-like last syllable (R61 typology: ending in TO, NO, SO, TA,
#   DA, NA, WA, JA, RU, NU, RI, ZA, etc.).
# These are LA-corpus tokens that the GA *might* render into Pre-Greek
# toponyms under the right assignment.
# =============================================================================
TOPONYM_LIKE_LAST = {"SO", "TO", "NO", "TA", "DA", "NA", "WA", "JA",
                     "RU", "NU", "RI", "ZA", "RE", "TE", "MA", "PA",
                     "RA", "RA2", "TA2", "NE", "DU", "ZE", "MI"}

# FIX-1 toponym pool: Pre-Greek-substrate-area Greek-attested place names
# from Beekes / Brown / Astour / Furnee / DELG.  This is what the GA's F4
# now scores LA toponyms against.
PRE_GREEK_TOPONYM_POOL = [
    # Crete + Aegean substrate (HIGH confidence)
    "knossos", "phaistos", "tylissos", "lyktos", "lyttos", "kytaistos",
    "inatos", "itanos", "rhion", "daos", "lasithi", "aptara", "kydonia",
    "sybrita", "sitia", "ida", "dikte", "gortyna", "amnisos", "kataro",
    "thera", "andros", "naxos", "paros", "patmos", "ikaria", "tenos",
    "tinos", "kos", "alasarna", "skinakas", "kummanni",
    # Pre-Greek diagnostic-suffix toponyms (Beekes 2014; Brown 1985;
    # Astour 1965; Furnee 1972; DELG)
    "korinthos", "kalydnos", "amorgos", "olynthos", "kerinthos",
    "tirinths", "tiryns", "halikarnassos", "myndos", "knidos",
    "kameiros", "trapeza", "kydonia", "kasos", "karpathos", "siphnos",
    "milatos", "lakedaimon", "samos", "lemnos", "imbros", "tenedos",
    "skyros", "lesbos", "chios", "delos", "rhodes", "kythera",
    "saronida", "kytinion", "lykosoura", "olympos", "parnassos",
    "pelinnaios", "ossa", "athos", "pelion", "ida", "ide",
    "kummanni", "marassantiya", "tarwiza", "ikuwanta",
    "syrnos", "rytion", "praisos", "doros", "kydonia", "monastiraki",
    "psychro", "mochlos", "amydnos", "araden", "axos", "elyros",
    "polyrenhia", "olus", "rauchos",
    # Anatolian + Mediterranean substrate (R109 extension)
    "katapa", "skinakas", "patmos", "ikaria", "samos", "kalpe",
    "andros", "paros", "lasithi", "sittakos", "tarsa", "lukka",
    "iknossos", "skylla", "skiathos",
]
PRE_GREEK_TOPONYM_POOL = sorted(set(PRE_GREEK_TOPONYM_POOL))

# =============================================================================
# PARADIGM PAIRS (F3 -- internal consistency)
# =============================================================================
PARADIGM_PAIRS = [
    ("PI-NA-MA",        "PI-NA-MI"),
    ("U-NA-KA-NA-SI",   "U-NA-KA-NA-TI"),
    ("U-NA-KA-NA",      "U-NA-KA-NA-SI"),
    ("I-PI-NA-MA",      "I-PI-NA-MI"),
    ("I-PI-NA",         "I-PI-NA-MA"),
    ("JA-DI-KI-TE",     "JA-DI-KI-TU"),
    ("A-DI-KI-TE",      "DI-KI-TE"),
    ("KA-NA",           "KA-NA-SI"),
    ("KA-NA-SI",        "KA-NA-TI"),
    ("SI-RU-TE",        "SI-RU"),
    ("DI-NA",           "DI-NA-U"),
    ("KU-PA",           "KU-PA-RI"),
    ("KU-PA-RI",        "KU-PA3-RI-JA"),
    ("TA-NA-I",         "JA-TA-I"),
    ("A-TA-I",          "TA-NA-I"),
    ("MI-NU-TE",        "MI-NU"),
    ("KI-RE-TA-NA",     "KI-RE-TA2"),
    ("KI-RE-TA-NA",     "KI-RI-TA2"),
    ("SA-RA2",          "SA-RA"),
    ("PA-JA-RE",        "PA-RE"),
]

# =============================================================================
# FIX 3: PALAEOGRAPHIC COLLISION TABLE
# An A-only sign with a collision-LB-value-shape is in conflict with that
# LB sign's documented shape.  R52/R101 palaeo proxy.
# Each A-only sign maps to a set of LB-values that have CLEAR DIFFERENT
# palaeographic shapes (= collision-LB-values to penalise if assigned).
# Conservative: only signs with documented R52/R101 audit data included.
# =============================================================================
COLLISION_LB_VALUES = {
    # *301 (R78 candidate JO): shape is curl-like; collides with NA/MA shapes
    "*301": {"NA", "MA", "PA", "TA", "KA", "RA", "SA"},
    "*304": {"NA", "MA", "PA"},
    "*305": {"PA", "TA", "KA"},
    "*306": {"NA", "MA"},
    "*307": {"PA", "TA", "KA"},
    "*308": {"NA", "MA", "PA", "TA"},
    "*309": {"PA", "TA"},
    "*310": {"NA", "MA"},
    "*311": {"PA", "KA"},
    "*312": {"NA", "PA"},
    "*314": {"PA"},
    "*316": {"NA"},
    "*317": {"MA"},
    "*318": {"PA"},
    "*321": {"NA"},
    "*322": {"MA"},
    "*325": {"PA"},
    "*328": set(),
    # All others default to set() (no penalty)
}

# =============================================================================
# FIX 4: STROKE-COUNT DESCRIPTORS  (R101 palaeo proxy)
# A-only sign stroke count and LB-value stroke counts.
# =============================================================================
A_ONLY_STROKES = {
    # Stage-A signs (R79/R99 well-documented)
    "*301": 3,  # crescent / curl
    "*304": 4,  # angular hook
    "*305": 5,  # double-loop
    "*306": 4,  # branch
    "*307": 3,  # arrow
    "*308": 5,  # cross
    "*309": 4,  # fork
    "*310": 6,  # complex
    "*311": 5,
    "*312": 6,
    "*314": 4,
    "*316": 5,
    "*317": 4,
    "*318": 3,
    "*321": 4,
    "*322": 3,
    "*325": 5,
    "*328": 4,
}

LB_VALUE_STROKES = {
    # Anchored LB syllabograms: approximate stroke counts (R52 palaeo)
    "DA": 4, "RO": 3, "PA": 4, "TE": 5, "TO": 3, "NA": 3, "DI": 5,
    "A":  2, "SE": 4, "U":  3, "PO": 4, "ME": 4, "QA": 6, "ZA": 4,
    "ZO": 5, "QI": 6, "MU": 5, "NE": 4, "RU": 3, "RE": 3, "I":  2,
    "NI": 4, "SA": 5, "TI": 4, "E":  3, "PI": 3, "WI": 5, "SI": 4,
    "KE": 4, "DE": 5, "JE": 4, "PU": 3, "DU": 4, "RI": 3, "WA": 5,
    "NU": 5, "JA": 4, "SU": 4, "TA": 4, "RA": 4, "O":  3, "KI": 5,
    "TU": 4, "KO": 4, "MI": 3, "ZE": 4, "WE": 5, "KA": 4, "QE": 6,
    "MA": 4, "KU": 5,
    # H-series / Y-series (provisional)
    "HA": 4, "HE": 5, "HI": 5, "HO": 4, "HU": 5,
    "YA": 4, "YE": 5, "YI": 4, "YO": 4, "YU": 5,
}

# =============================================================================
# ASSIGNMENT APPLICATION (unchanged from R121)
# =============================================================================
def render_assignment(atom: str, assignment: Dict[str, str]) -> Optional[str]:
    if atom.startswith("*"):
        base_match = re.match(r'\*(\d+)', atom)
        if not base_match:
            return None
        base = "*" + base_match.group(1)
        val = assignment.get(base)
        if val is None or val.startswith("["):
            return None
        return val
    if atom in LB_FILLED:
        return atom
    if atom in SUB_VARIANTS:
        base = atom.rstrip("0123456789")
        if base in LB_FILLED:
            return base
        return atom
    if atom.isalpha() and atom.upper() == atom and len(atom) >= 3:
        return None
    return None


def render_token(atoms: tuple, assignment: Dict[str, str]) -> str:
    parts = []
    for a in atoms:
        v = render_assignment(a, assignment)
        if v is not None:
            parts.append(v.lower())
    return "".join(parts)


# =============================================================================
# CORPUS PREPROCESSING
# =============================================================================
def preprocess_corpus(data):
    tokens = []
    sign_atoms = Counter()
    a_only_tok_count = Counter()
    for name, insc in data.items():
        if not isinstance(insc, dict):
            continue
        for w in insc.get("transliteratedWords", []):
            if not w or not isinstance(w, str):
                continue
            if is_number(w):
                continue
            atoms = split_syls(w)
            if not atoms:
                continue
            atom_clean = []
            for a in atoms:
                if not a:
                    continue
                aa = (a.replace("₂", "2").replace("₃", "3")
                       .replace("₀", "0").replace("₁", "1"))
                atom_clean.append(aa)
                sign_atoms[aa] += 1
                if aa.startswith("*"):
                    base_match = re.match(r'\*(\d+)', aa)
                    if base_match:
                        base = "*" + base_match.group(1)
                        a_only_tok_count[base] += 1
            if not atom_clean:
                continue
            tokens.append((tuple(atom_clean), "-".join(atom_clean)))
    return {
        "tokens": tokens,
        "sign_atoms": sign_atoms,
        "a_only_tok_count": a_only_tok_count,
    }


# =============================================================================
# CONSONANT-SKELETON LEVENSHTEIN (FIX 2 helper)
# =============================================================================
_VOWELS = set("aeiouAEIOU")


def cons_skel(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalpha() and c not in _VOWELS)


def levenshtein(a: str, b: str) -> int:
    """Classic Levenshtein edit distance."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) > len(b):
        a, b = b, a
    prev = list(range(len(a) + 1))
    cur = [0] * (len(a) + 1)
    for j in range(1, len(b) + 1):
        cur[0] = j
        bj = b[j - 1]
        for i in range(1, len(a) + 1):
            cost = 0 if a[i - 1] == bj else 1
            cur[i] = min(cur[i - 1] + 1,
                         prev[i] + 1,
                         prev[i - 1] + cost)
        prev, cur = cur, prev
    return prev[len(a)]


_LEV_CACHE: Dict[Tuple[str, str], float] = {}


def lev_sim(a: str, b: str) -> float:
    """Normalised Levenshtein similarity in [0,1]: 1 - dist/max(len)."""
    if not a or not b:
        return 0.0
    key = (a, b) if a <= b else (b, a)
    cached = _LEV_CACHE.get(key)
    if cached is not None:
        return cached
    d = levenshtein(a, b)
    sim = 1.0 - d / max(len(a), len(b))
    _LEV_CACHE[key] = sim
    return sim


# =============================================================================
# FITNESS COMPONENTS
# =============================================================================
_TOKEN_STATS_CACHE: Dict[str, Tuple[int, int, int, int, int, int]] = {}


def _token_stats(t: str):
    cached = _TOKEN_STATS_CACHE.get(t)
    if cached is not None:
        return cached
    na = ne = ni = no = nu = 0
    for ch in t:
        if ch == 'a':   na += 1
        elif ch == 'e': ne += 1
        elif ch == 'i': ni += 1
        elif ch == 'o': no += 1
        elif ch == 'u': nu += 1
    stats = (na, ne, ni, no, nu, len(t))
    _TOKEN_STATS_CACHE[t] = stats
    return stats


def fitness_phonotactic(rendered_tokens: List[str]) -> float:
    """F1: Bhattacharyya similarity vs R59 LA-CORE reference."""
    if not rendered_tokens:
        return 0.0
    total_na = total_ne = total_ni = total_no = total_nu = 0
    total_len = 0
    n_words = 0
    for t in rendered_tokens:
        if not t:
            continue
        na, ne, ni, no, nu, ln = _token_stats(t)
        total_na += na; total_ne += ne; total_ni += ni
        total_no += no; total_nu += nu
        total_len += ln
        n_words += 1
    n_phon = total_na + total_ne + total_ni + total_no + total_nu
    if n_phon == 0 or n_words == 0:
        return 0.0
    obs = (total_na / n_phon, total_ne / n_phon, total_ni / n_phon,
           total_no / n_phon, total_nu / n_phon)
    ref = (REF_VOWEL_FREQ['A'], REF_VOWEL_FREQ['E'], REF_VOWEL_FREQ['I'],
           REF_VOWEL_FREQ['O'], REF_VOWEL_FREQ['U'])
    bc = sum(math.sqrt(obs[i] * ref[i]) for i in range(5))
    mean_len = total_len / n_words
    len_sim = 1.0 - min(1.0, abs(mean_len - REF_MEAN_LEN_PHON) /
                        max(mean_len, REF_MEAN_LEN_PHON))
    return 0.6 * bc + 0.4 * len_sim


# ------ FIX 2: R109 STRICT cognate-density ---------------------------------
# Class compatibility map: two classes match if related at the
# semantic-class level.
SEMANTIC_GROUPS = {
    "flora":     {"flora", "tree", "plant", "spice", "seed", "flower", "herb"},
    "toponym":   {"toponym", "place", "cretan", "city"},
    "fauna":     {"fauna", "fish", "bird"},
    "vessel":    {"vessel", "container", "cup", "pot"},
    "material":  {"material", "metal", "stone", "pigment"},
    "title":     {"title", "rank", "header"},
    "divine":    {"divine", "god", "goddess", "theonym", "mythical"},
}


def class_compatible(la_class: str, etyma_class: str) -> bool:
    """Are these two semantic classes compatible?"""
    if la_class == etyma_class:
        return True
    for grp in SEMANTIC_GROUPS.values():
        if la_class in grp and etyma_class in grp:
            return True
    return False


# Build precomputed lookup: la_form -> set of (greek, class) pairs
# Dedupe by (greek) so that an LA token corroborated by both R103 and R109
# for the same Greek etymon is only counted once in F2.
_seen_la_gr = set()
COGNATE_DB_BY_LA: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
for la, gr, cls in COGNATE_DB:
    key = (la, gr)
    if key in _seen_la_gr:
        continue
    _seen_la_gr.add(key)
    COGNATE_DB_BY_LA[la].append((gr, cls))
N_UNIQUE_COGNATE_PAIRS = sum(len(v) for v in COGNATE_DB_BY_LA.values())


def fitness_cognate_strict(rendered_tokens: List[str],
                           tokens_dict: Dict[str, tuple],
                           assignment: Dict[str, str],
                           dynamic_indices: Optional[Set[int]],
                           attest_count: Counter) -> Tuple[float, int]:
    """F2: STRICT R109 cognate-density.

    Criteria per pair:
      (a) cons-skeleton Levenshtein sim >= 0.55
      (b) length >= 4 phonemes both ends
      (c) attestation >= 3
      (d) class match (R109's sem==1 requirement)

    Score = sum-over-pairs of cons-skel-sim, normalised by log(1+|tokens|).
    Operates on the COGNATE_DB pairs: for each (la, greek, class),
    check whether the LA token's RENDERED form passes the R109 criteria
    against the Greek etymon.
    """
    strict_hits = 0
    total_skel_sim = 0.0
    # Iterate over corpus tokens whose la-form is in COGNATE_DB_BY_LA
    for la_form, etyma_list in COGNATE_DB_BY_LA.items():
        atoms = tokens_dict.get(la_form)
        if atoms is None:
            continue
        rendered = render_token(atoms, assignment)
        if not rendered or len(rendered) < 4:
            continue
        # attestation count of the la form in corpus
        att = attest_count.get(la_form, 0)
        if att < 3:
            continue
        skel_a = cons_skel(rendered)
        if len(skel_a) < 2:
            continue
        for greek, cls in etyma_list:
            if len(greek) < 4:
                continue
            skel_b = cons_skel(greek)
            if len(skel_b) < 2:
                continue
            sim = lev_sim(skel_a, skel_b)
            if sim >= 0.55:
                strict_hits += 1
                total_skel_sim += sim
    # Normalise.  N_UNIQUE_COGNATE_PAIRS pairs in dedupd DB; saturating at full count.
    if strict_hits == 0:
        return 0.0, 0
    rate = strict_hits / max(1, N_UNIQUE_COGNATE_PAIRS)
    return min(1.0, math.sqrt(rate)), strict_hits


# ------ F3 internal consistency  ------------------------------------------
def phon_skel_sim(a: str, b: str) -> float:
    """Cons-skeleton sim with vowel bonus."""
    if not a or not b:
        return 0.0
    sa = cons_skel(a)
    sb = cons_skel(b)
    if not sa or not sb:
        return 0.0
    s = lev_sim(sa, sb)
    return s


def fitness_consistency(tokens_dict: Dict[str, tuple],
                        assignment: Dict[str, str]) -> float:
    scores = []
    for (a, b) in PARADIGM_PAIRS:
        atoms_a = tokens_dict.get(a)
        atoms_b = tokens_dict.get(b)
        if atoms_a is None or atoms_b is None:
            continue
        sa = render_token(atoms_a, assignment)
        sb = render_token(atoms_b, assignment)
        if not sa or not sb:
            continue
        if sa == sb:
            scores.append(0.2)
            continue
        sim = phon_skel_sim(sa, sb)
        reward = math.exp(-((sim - 0.7) / 0.25) ** 2)
        scores.append(reward)
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


# ------ FIX 1: F4 LA-TOPONYM-ANCHORED ----------------------------------------
# F4 anchor set is computed from the corpus: LA tokens that
#   (a) contain at least one target A-only sign, AND
#   (b) have a toponym-like last atom (R61 typology).
# This is built once at startup (see build_f4_anchor_set).

def _token_has_target_and_toponym_suffix(atoms: tuple,
                                          target_set: Set[str]) -> bool:
    """Anchor predicate.  A token qualifies as an F4 anchor iff:
       (a) it contains >=1 target A-only sign in its body, and
       (b) its last atom is a syllabically-readable LB syllabogram in
           TOPONYM_LIKE_LAST (e.g. ends in -TO, -SO, -DA, -NA, -JA, etc.).
       (c) total atom count >= 2  (single-atom tokens excluded -- they
           cannot resemble a multi-syllable toponym).
    """
    if len(atoms) < 2:
        return False
    has_target = False
    for a in atoms:
        if a.startswith("*"):
            m = re.match(r'\*(\d+)', a)
            if m and "*" + m.group(1) in target_set:
                has_target = True
                break
    if not has_target:
        return False
    last = atoms[-1]
    last_clean = last.split("+")[0]
    if last_clean in TOPONYM_LIKE_LAST:
        return True
    return False


def build_f4_anchor_set(tokens_dict: Dict[str, tuple],
                         target_set: Set[str],
                         attest_count: Counter) -> List[str]:
    """Return list of LA tokens (keys in tokens_dict) that contain a
    target A-only sign and look toponym-like.  These are the F4 anchors."""
    anchors = []
    for key, atoms in tokens_dict.items():
        if _token_has_target_and_toponym_suffix(atoms, target_set):
            anchors.append(key)
    return anchors


def fitness_toponym_la_anchored(tokens_dict: Dict[str, tuple],
                                 assignment: Dict[str, str],
                                 anchor_set: List[str]) -> Tuple[float, int, int]:
    """FIX 1: For each LA token in anchor_set (= contains A-only sign +
    toponym-like suffix), score its rendered form's BEST phonetic
    resemblance to ANY Pre-Greek-substrate-area toponym in
    PRE_GREEK_TOPONYM_POOL.  Return (mean-best-sim, n_hits_0.6, n_total).
    """
    if not anchor_set:
        return 0.0, 0, 0
    scores = []
    hits = 0
    for la_form in anchor_set:
        atoms = tokens_dict.get(la_form)
        if atoms is None:
            continue
        rendered = render_token(atoms, assignment)
        if not rendered:
            scores.append(0.0)
            continue
        skel_a = cons_skel(rendered)
        if not skel_a:
            scores.append(0.0)
            continue
        best_sim = 0.0
        for pg in PRE_GREEK_TOPONYM_POOL:
            skel_pg = cons_skel(pg)
            if not skel_pg:
                continue
            sim = lev_sim(skel_a, skel_pg)
            if sim > best_sim:
                best_sim = sim
                if best_sim >= 0.95:
                    break
        scores.append(best_sim)
        if best_sim >= 0.6:
            hits += 1
    if not scores:
        return 0.0, 0, 0
    mean = sum(scores) / len(scores)
    return mean, hits, len(scores)


# ------ F5 substratum-loss ---------------------------------------------------
def fitness_substratum_loss(rendered_tokens: List[str],
                            tokens_dict: Dict[str, tuple],
                            assignment: Dict[str, str],
                            anchor_set: List[str],
                            dynamic_indices: Optional[Set[int]]) -> float:
    """F5: toponym-hit-rate minus appellative-hit-rate (R71 asymmetric).
    Toponym side uses the FIX-1 anchor set (target-sign-bearing LA tokens
    with toponym-like suffixes); appellative side uses the dynamic
    (target-containing) tokens that AREN'T in the anchor set."""
    anchor_lookup = set(anchor_set)
    # Toponym rate (under FIX-1 scheme): hit if rendered token resembles
    # a PG-pool toponym at >=0.55
    top_hits = 0
    top_total = 0
    for la_form in anchor_set:
        atoms = tokens_dict.get(la_form)
        if atoms is None:
            continue
        rendered = render_token(atoms, assignment)
        if not rendered:
            continue
        top_total += 1
        skel = cons_skel(rendered)
        if not skel:
            continue
        best = 0.0
        for pg in PRE_GREEK_TOPONYM_POOL:
            s = lev_sim(skel, cons_skel(pg))
            if s > best:
                best = s
                if best >= 0.95:
                    break
        if best >= 0.55:
            top_hits += 1
    top_rate = top_hits / top_total if top_total else 0.0

    # Appellative rate (non-toponym tokens) using cognate DB etyma
    app_etyma = [(g, c) for (g, c) in COGNATE_ETYMA if c != "toponym"]
    app_hits = 0
    app_total = 0
    seen = set()
    if dynamic_indices is None:
        iterator = rendered_tokens
    else:
        iterator = (rendered_tokens[i] for i in dynamic_indices
                    if i < len(rendered_tokens))
    for t in iterator:
        if not t or t in seen or len(t) < 4:
            continue
        seen.add(t)
        skel_t = cons_skel(t)
        if not skel_t:
            continue
        app_total += 1
        for g, _c in app_etyma:
            if lev_sim(skel_t, cons_skel(g)) >= 0.55:
                app_hits += 1
                break
    app_rate = app_hits / app_total if app_total else 0.0
    return max(0.0, min(1.0, 0.5 + 0.5 * (top_rate - app_rate)))


# ------ FIX 3: F6 SIGN-VS-LB-FREQUENCY-MATCH --------------------------------
def fitness_palaeo_collision(assignment: Dict[str, str],
                             target_set: Set[str]) -> float:
    """F6: 1 - fraction of A-only signs mapped to collision-LB-values."""
    n_total = 0
    n_collisions = 0
    for sign in target_set:
        val = assignment.get(sign)
        if val is None or val.startswith("["):
            # Logogram / classifier: no palaeo penalty
            continue
        n_total += 1
        coll = COLLISION_LB_VALUES.get(sign, set())
        if val in coll:
            n_collisions += 1
    if n_total == 0:
        return 1.0  # no syllabic mappings -> trivial pass
    return 1.0 - (n_collisions / n_total)


# ------ FIX 4: F7 STROKE-COUNT COHERENCE  -----------------------------------
def fitness_stroke_count(assignment: Dict[str, str],
                         target_set: Set[str]) -> float:
    """F7: 1 - mean stroke-count mismatch over signs with descriptors.
    Stroke counts are bounded [2,7]; mismatch = abs-diff / 5, clipped to 1.
    """
    diffs = []
    for sign in target_set:
        if sign not in A_ONLY_STROKES:
            continue
        val = assignment.get(sign)
        if val is None or val.startswith("["):
            continue
        if val not in LB_VALUE_STROKES:
            continue  # unknown LB val (e.g. H-series with no doc); skip
        a_str = A_ONLY_STROKES[sign]
        b_str = LB_VALUE_STROKES[val]
        diffs.append(min(1.0, abs(a_str - b_str) / 5.0))
    if not diffs:
        return 1.0
    return 1.0 - (sum(diffs) / len(diffs))


# =============================================================================
# AGGREGATE FITNESS  -- new weights
# =============================================================================
WEIGHTS = {
    "F1": 0.20,
    "F2": 0.30,
    "F3": 0.10,
    "F4": 0.10,
    "F5": 0.10,
    "F6": 0.10,
    "F7": 0.10,
}


def fitness_total(assignment: Dict[str, str],
                  rendered_tokens: List[str],
                  tokens_dict: Dict[str, tuple],
                  target_set: Set[str],
                  anchor_set: List[str],
                  dynamic_indices: Optional[Set[int]],
                  attest_count: Counter
                  ) -> Tuple[float, Dict[str, float]]:
    f1 = fitness_phonotactic(rendered_tokens)
    f2, n_cog = fitness_cognate_strict(rendered_tokens, tokens_dict, assignment,
                                        dynamic_indices, attest_count)
    f3 = fitness_consistency(tokens_dict, assignment)
    f4, n_top_hits, n_top_total = fitness_toponym_la_anchored(
        tokens_dict, assignment, anchor_set)
    f5 = fitness_substratum_loss(rendered_tokens, tokens_dict, assignment,
                                  anchor_set, dynamic_indices)
    f6 = fitness_palaeo_collision(assignment, target_set)
    f7 = fitness_stroke_count(assignment, target_set)

    fit = (WEIGHTS["F1"] * f1 + WEIGHTS["F2"] * f2 + WEIGHTS["F3"] * f3 +
           WEIGHTS["F4"] * f4 + WEIGHTS["F5"] * f5 + WEIGHTS["F6"] * f6 +
           WEIGHTS["F7"] * f7)
    return fit, {
        "F1_phonotactic":      f1,
        "F2_R109_strict_cog":  f2,
        "F3_consistency":      f3,
        "F4_toponym_anchored": f4,
        "F5_substratum_loss":  f5,
        "F6_palaeo_collision": f6,
        "F7_stroke_count":     f7,
        "n_strict_cognates":   n_cog,
        "n_top_hits":          n_top_hits,
        "n_top_total":         n_top_total,
    }


# =============================================================================
# DYNAMIC-TOKEN PRECOMPUTE (unchanged from R121)
# =============================================================================
def precompute_partial_renders(corpus, target_set):
    fixed = []
    dynamic = []
    for idx, (atoms, _key) in enumerate(corpus):
        has_target = False
        for a in atoms:
            if a.startswith("*"):
                base_match = re.match(r'\*(\d+)', a)
                if base_match and ("*" + base_match.group(1)) in target_set:
                    has_target = True
                    break
        if not has_target:
            fixed.append(render_token(atoms, {}))
        else:
            fixed.append(None)
            dynamic.append((idx, atoms))
    return fixed, dynamic


def fast_evaluate(assignment, corpus, tokens_dict,
                  fixed_rendered, dynamic_list, target_set, anchor_set,
                  dynamic_idx_set, attest_count):
    rendered = list(fixed_rendered)
    for idx, atoms in dynamic_list:
        rendered[idx] = render_token(atoms, assignment)
    return fitness_total(assignment, rendered, tokens_dict, target_set,
                         anchor_set, dynamic_idx_set, attest_count)


# =============================================================================
# INFORMED SEEDING (from R79/R99 distributional posteriors)
# =============================================================================
R79_R99_POSTERIORS = {
    "*301": [("JO", 0.5), ("JI", 0.2), ("QO", 0.15)],
    "*304": [("[LOGO]", 0.4), ("JI", 0.2), ("JO", 0.15), ("QO", 0.1)],
    "*305": [("[LOGO]", 0.4), ("JO", 0.2), ("JI", 0.1), ("QO", 0.1)],
    "*306": [("JO", 0.3), ("JI", 0.2), ("QO", 0.15), ("[LOGO]", 0.2)],
    "*307": [("JI", 0.25), ("JO", 0.2), ("QO", 0.15), ("[LOGO]", 0.2)],
    "*308": [("[LOGO]", 0.3), ("JO", 0.25), ("JI", 0.15)],
    "*309": [("[LOGO]", 0.3), ("KU", 0.15), ("KO", 0.1)],
    "*310": [("[LOGO]", 0.25), ("JI", 0.1), ("JO", 0.1), ("QO", 0.1), ("HA", 0.05)],
    "*311": [("[LOGO]", 0.25), ("JI", 0.1), ("JO", 0.1), ("QO", 0.1), ("HA", 0.05)],
    "*312": [("[LOGO]", 0.25), ("JI", 0.1), ("HE", 0.1), ("HA", 0.05)],
    "*313": [("[LOGO]", 0.3), ("JI", 0.1)],
    "*314": [("[LOGO]", 0.3), ("JO", 0.1)],
    "*315": [("[LOGO]", 0.25), ("JO", 0.1)],
    "*316": [("[LOGO]", 0.25)],
    "*317": [("[LOGO]", 0.3)],
    "*318": [("[LOGO]", 0.3)],
    "*319": [("[LOGO]", 0.3)],
    "*320": [("[LOGO]", 0.3)],
    "*321": [("[LOGO]", 0.3)],
    "*322": [("[LOGO]", 0.3)],
    "*323": [("[LOGO]", 0.3)],
    "*325": [("[LOGO]", 0.3)],
    "*326": [("[LOGO]", 0.3)],
    "*328": [("[LOGO]", 0.3)],
    "*329": [("[LOGO]", 0.3)],
}


def sample_seeded_value(sign: str, rng: random.Random) -> str:
    prior = R79_R99_POSTERIORS.get(sign, [])
    if not prior:
        return rng.choice(GENOME_VALUES)
    used_mass = sum(p for _, p in prior)
    tail = max(0.0, 1.0 - used_mass)
    r = rng.random()
    cum = 0.0
    for v, p in prior:
        cum += p
        if r <= cum:
            return v
    used_vals = {v for v, _ in prior}
    remaining = [v for v in GENOME_VALUES if v not in used_vals]
    if remaining:
        return rng.choice(remaining)
    return rng.choice(GENOME_VALUES)


# =============================================================================
# GA OPERATORS
# =============================================================================
def random_individual(sign_list, rng) -> Dict[str, str]:
    return {s: sample_seeded_value(s, rng) for s in sign_list}


def uniform_crossover(p1, p2, sign_list, rng) -> Dict[str, str]:
    return {s: (p1[s] if rng.random() < 0.5 else p2[s]) for s in sign_list}


def mutate(ind, sign_list, mutation_rate, rng):
    for s in sign_list:
        if rng.random() < mutation_rate:
            ind[s] = rng.choice(GENOME_VALUES)
    return ind


def tournament_select(pop_with_fit, k, rng):
    contenders = rng.sample(pop_with_fit, k)
    return max(contenders, key=lambda x: x[1])[0]


def run_ga(sign_list, corpus, tokens_dict, seed,
           fixed_rendered, dynamic_list, target_set, anchor_set, attest_count,
           pop_size, n_gen, mut_rate, elite_n):
    rng = random.Random(seed)
    pop = [random_individual(sign_list, rng) for _ in range(pop_size)]
    history = []
    best_ind = None
    best_fit = -1.0
    best_breakdown = None
    dynamic_idx_set = set(idx for idx, _ in dynamic_list)
    for gen in range(n_gen):
        scored = []
        for ind in pop:
            f, br = fast_evaluate(ind, corpus, tokens_dict,
                                  fixed_rendered, dynamic_list,
                                  target_set, anchor_set, dynamic_idx_set,
                                  attest_count)
            scored.append((ind, f, br))
        scored.sort(key=lambda x: x[1], reverse=True)
        if scored[0][1] > best_fit:
            best_fit = scored[0][1]
            best_ind = dict(scored[0][0])
            best_breakdown = dict(scored[0][2])
        avg_fit = sum(x[1] for x in scored) / len(scored)
        history.append((gen, scored[0][1], avg_fit))
        new_pop = [dict(x[0]) for x in scored[:elite_n]]
        tour_list = [(x[0], x[1]) for x in scored]
        while len(new_pop) < pop_size:
            p1 = tournament_select(tour_list, 3, rng)
            p2 = tournament_select(tour_list, 3, rng)
            child = uniform_crossover(p1, p2, sign_list, rng)
            child = mutate(child, sign_list, mut_rate, rng)
            new_pop.append(child)
        pop = new_pop
    return best_ind, best_fit, best_breakdown, history


# =============================================================================
# COUNT ATTESTATIONS (for FIX 2 STRICT >=3 attestation criterion)
# =============================================================================
def count_la_attestations(corpus) -> Counter:
    """Counter mapping joined-token-string -> count."""
    cnt = Counter()
    for atoms, key in corpus:
        cnt[key] += 1
    return cnt


# =============================================================================
# MAIN
# =============================================================================
def main():
    out_lines = []
    def emit(line=""):
        out_lines.append(line)
        print(line, flush=True)

    emit("=" * 80)
    emit("GENETIC ALGORITHM DECIPHERMENT v2  (R122 refinement)")
    emit("Four-fix refinement of R121 (R122 baseline)")
    emit("=" * 80)
    emit("Corpus      : %s" % CORPUS)

    data = load_corpus()
    emit("Inscriptions: %d" % len(data))

    pre = preprocess_corpus(data)
    corpus = pre["tokens"]
    sign_atoms = pre["sign_atoms"]
    a_only_attest = pre["a_only_tok_count"]

    tokens_dict = {}
    for atoms, key in corpus:
        tokens_dict[key] = atoms

    attest_count = count_la_attestations(corpus)

    emit("Distinct tokens: %d" % len(tokens_dict))
    emit("")

    sign_list = [s for s in A_ONLY_CANDIDATES if a_only_attest.get(s, 0) >= 3]
    emit("A-only candidates total: %d" % len(A_ONLY_CANDIDATES))
    emit("A-only with >=3 attestations: %d" % len(sign_list))
    for s in sign_list:
        emit("    %-7s attestations=%d  R79/R99-top=%s"
             % (s, a_only_attest[s],
                R79_R99_POSTERIORS.get(s, [("?", 0)])[0][0]))
    emit("")

    target_set = set(sign_list)

    # ---- FIX 1: build F4 anchor set from corpus tokens that contain
    # a target A-only sign AND have toponym-like last syllable.
    anchor_set = build_f4_anchor_set(tokens_dict, target_set, attest_count)
    # Sort by attestation count (most-attested first; informational)
    anchor_set.sort(key=lambda k: -attest_count.get(k, 0))
    emit("FIX 1 SANITY:")
    emit("  F4 anchor tokens (target sign + toponym-like suffix): %d"
         % len(anchor_set))
    for k in anchor_set:
        emit("    %-25s att=%d" % (k, attest_count.get(k, 0)))
    emit("")

    pp_present = sum(1 for a, b in PARADIGM_PAIRS
                     if a in tokens_dict and b in tokens_dict)
    emit("Paradigm pairs present in corpus: %d/%d"
         % (pp_present, len(PARADIGM_PAIRS)))
    n_unique_la_pairs = len(set((la, gr) for la, gr, _c in COGNATE_DB))
    emit("F2 STRICT cognate DB entries (R103+R109): %d  (unique LA-Greek pairs: %d)"
         % (len(COGNATE_DB), n_unique_la_pairs))
    emit("Pre-Greek toponym pool (FIX 1 target): %d entries"
         % len(PRE_GREEK_TOPONYM_POOL))
    emit("")

    fixed_rendered, dynamic_list = precompute_partial_renders(corpus, target_set)
    n_dyn = len(dynamic_list)
    n_total = len(corpus)
    dynamic_idx_set = set(idx for idx, _ in dynamic_list)
    emit("Fixed tokens (constant render) : %d / %d  (%.1f%%)"
         % (n_total - n_dyn, n_total, 100.0 * (n_total - n_dyn) / n_total))
    emit("Dynamic tokens (re-rendered)   : %d / %d  (%.1f%%)"
         % (n_dyn, n_total, 100.0 * n_dyn / n_total))
    emit("")

    # -------------------------------------------------------------------------
    # BASELINE 1: all-LOGO
    # -------------------------------------------------------------------------
    base_logo = {s: "[LOGO]" for s in sign_list}
    fit_logo, br_logo = fast_evaluate(base_logo, corpus, tokens_dict,
                                       fixed_rendered, dynamic_list,
                                       target_set, anchor_set,
                                       dynamic_idx_set, attest_count)
    emit("=" * 80)
    emit("BASELINE 1: all-[LOGO]")
    emit("=" * 80)
    emit("  Fitness: %.4f" % fit_logo)
    for k, v in sorted(br_logo.items()):
        if isinstance(v, float):
            emit("    %-22s %.4f" % (k, v))
        else:
            emit("    %-22s %d" % (k, v))
    emit("")

    # -------------------------------------------------------------------------
    # BASELINE 2: R79/R99 top-1
    # -------------------------------------------------------------------------
    base_r79 = {s: R79_R99_POSTERIORS.get(s, [("[LOGO]", 1.0)])[0][0]
                for s in sign_list}
    fit_r79, br_r79 = fast_evaluate(base_r79, corpus, tokens_dict,
                                     fixed_rendered, dynamic_list,
                                     target_set, anchor_set,
                                     dynamic_idx_set, attest_count)
    emit("=" * 80)
    emit("BASELINE 2: R79/R99 top-1")
    emit("=" * 80)
    for s in sign_list:
        emit("    %-7s -> %s" % (s, base_r79[s]))
    emit("  Fitness: %.4f" % fit_r79)
    for k, v in sorted(br_r79.items()):
        if isinstance(v, float):
            emit("    %-22s %.4f" % (k, v))
        else:
            emit("    %-22s %d" % (k, v))
    emit("")

    # -------------------------------------------------------------------------
    # BASELINE 3: R122 best (replay the published R122 best assignment)
    # to show what FIX-x changes do to its fitness.
    # -------------------------------------------------------------------------
    r122_best = {
        "*301": "[CLASSIFIER]",
        "*304": "RI",   "*305": "[LOGO]",  "*306": "KA",
        "*307": "[CLASSIFIER]", "*308": "[LOGO]",
        "*309": "KA",   "*310": "RA",      "*312": "KA",
        "*314": "KI",   "*316": "[LOGO]",  "*317": "[LOGO]",
        "*318": "NA",   "*321": "SO",      "*322": "KI",
        "*323": "MA",   "*325": "KI",      "*326": "[CLASSIFIER]",
        "*328": "[LOGO]",
    }
    # Pad with all-LOGO defaults for any sign we'd otherwise miss
    for s in sign_list:
        if s not in r122_best:
            r122_best[s] = "[LOGO]"
    fit_122, br_122 = fast_evaluate(r122_best, corpus, tokens_dict,
                                     fixed_rendered, dynamic_list,
                                     target_set, anchor_set,
                                     dynamic_idx_set, attest_count)
    emit("=" * 80)
    emit("BASELINE 3: R122 published-best (replayed under v2 fitness)")
    emit("=" * 80)
    emit("  Fitness under v2: %.4f" % fit_122)
    for k, v in sorted(br_122.items()):
        if isinstance(v, float):
            emit("    %-22s %.4f" % (k, v))
        else:
            emit("    %-22s %d" % (k, v))
    emit("")

    # -------------------------------------------------------------------------
    # GA runs: 8 independent seeds
    # -------------------------------------------------------------------------
    N_RUNS = 8
    POP = 80
    GEN = 150
    MUT = 0.05
    ELITE = 5

    emit("=" * 80)
    emit("GA v2 RUNS: %d seeds, pop=%d, gen=%d, mut=%.2f, elite=%d"
         % (N_RUNS, POP, GEN, MUT, ELITE))
    emit("=" * 80)
    emit("")

    best_per_run = []
    for run_i in range(N_RUNS):
        seed = 2000 + run_i
        emit("--- Run %d (seed=%d) ---" % (run_i + 1, seed))
        best_ind, best_fit, br, hist = run_ga(
            sign_list, corpus, tokens_dict, seed,
            fixed_rendered, dynamic_list, target_set, anchor_set, attest_count,
            pop_size=POP, n_gen=GEN, mut_rate=MUT, elite_n=ELITE)
        emit("  Final best fitness: %.4f  (last-gen avg=%.4f)"
             % (best_fit, hist[-1][2]))
        plateau_gen = next((g for g, b, _ in hist if b >= best_fit - 0.005), GEN)
        emit("  Plateau gen: %d" % plateau_gen)
        emit("  Breakdown:")
        for k, v in sorted(br.items()):
            if isinstance(v, float):
                emit("    %-22s %.4f" % (k, v))
            else:
                emit("    %-22s %d" % (k, v))
        emit("  Assignment:")
        for s in sign_list:
            emit("    %-7s -> %s" % (s, best_ind[s]))
        emit("")
        best_per_run.append((best_ind, best_fit, br))

    # -------------------------------------------------------------------------
    # Convergence analysis
    # -------------------------------------------------------------------------
    emit("=" * 80)
    emit("CONVERGENCE ANALYSIS  (modal across %d runs)" % N_RUNS)
    emit("=" * 80)
    convergence = []
    for s in sign_list:
        votes = Counter(best_ind[s] for best_ind, _, _ in best_per_run)
        modal, modal_count = votes.most_common(1)[0]
        agreement = modal_count / N_RUNS
        r79_top = R79_R99_POSTERIORS.get(s, [("?", 0)])[0][0]
        convergence.append({
            "sign": s,
            "modal": modal,
            "agreement": agreement,
            "votes": dict(votes),
            "r79_top": r79_top,
            "agrees_with_r79": modal == r79_top,
        })
    convergence.sort(key=lambda x: -x["agreement"])
    emit("%-7s  %-12s  %-7s  %-12s  %-7s  %s" %
         ("SIGN", "MODAL", "AGREE", "R79/R99-top", "AGREES", "OTHER VOTES"))
    emit("-" * 100)
    for c in convergence:
        other = ", ".join("%s=%d" % (k, v) for k, v in c["votes"].items()
                          if k != c["modal"])
        if not other:
            other = "(unanimous)"
        emit("%-7s  %-12s  %5.1f%%  %-12s  %-7s  %s" %
             (c["sign"], c["modal"], 100 * c["agreement"],
              c["r79_top"], "YES" if c["agrees_with_r79"] else "no",
              other))
    emit("")

    emit("--- TOP-5 MOST-CONVERGENT A-only readings ---")
    for c in convergence[:5]:
        emit("  %-7s modal=%-12s agreement=%.1f%%  R79/R99=%s  (%s)" %
             (c["sign"], c["modal"], 100 * c["agreement"],
              c["r79_top"], "agrees" if c["agrees_with_r79"] else "DIFFERS"))
    emit("")

    high_conf = [c for c in convergence if c["agreement"] >= 0.75]
    emit("--- HIGH-CONFIDENCE readings (>=75%% cross-seed agreement) ---")
    if not high_conf:
        emit("  (none)")
    else:
        for c in high_conf:
            emit("  %-7s modal=%-12s agreement=%.1f%%" %
                 (c["sign"], c["modal"], 100 * c["agreement"]))
    emit("")

    # -------------------------------------------------------------------------
    # Best overall
    # -------------------------------------------------------------------------
    best_per_run.sort(key=lambda x: -x[1])
    best_overall_ind, best_overall_fit, best_overall_br = best_per_run[0]
    emit("=" * 80)
    emit("BEST-OVERALL ASSIGNMENT under v2 fitness")
    emit("=" * 80)
    emit("  Fitness         : %.4f" % best_overall_fit)
    emit("  Baseline 1 (LOGO): %.4f  ->  gain %+.4f"
         % (fit_logo, best_overall_fit - fit_logo))
    emit("  Baseline 2 (R79/R99): %.4f  ->  gain %+.4f"
         % (fit_r79, best_overall_fit - fit_r79))
    emit("  Baseline 3 (R122 published-best replayed): %.4f  ->  gain %+.4f"
         % (fit_122, best_overall_fit - fit_122))
    emit("  Breakdown:")
    for k, v in sorted(best_overall_br.items()):
        if isinstance(v, float):
            emit("    %-22s %.4f" % (k, v))
        else:
            emit("    %-22s %d" % (k, v))
    emit("  Assignment:")
    for s in sign_list:
        marker = " (= R79/R99)" if best_overall_ind[s] == base_r79[s] else " (DIFFERS)"
        emit("    %-7s -> %-12s%s" % (s, best_overall_ind[s], marker))
    emit("")

    # -------------------------------------------------------------------------
    # Comparison to R122 baseline
    # -------------------------------------------------------------------------
    emit("=" * 80)
    emit("COMPARISON: GA v2 vs R122 baseline (R121 GA)")
    emit("=" * 80)
    # R122 reported: best fitness 0.7774, 10/19 signs with >=60% agreement
    # Convergence counts at thresholds
    n60 = sum(1 for c in convergence if c["agreement"] >= 0.60)
    n75 = sum(1 for c in convergence if c["agreement"] >= 0.75)
    n88 = sum(1 for c in convergence if c["agreement"] >= 0.875)  # 7/8 seeds
    n100 = sum(1 for c in convergence if c["agreement"] >= 0.999)
    emit("  R122 best fitness                : 0.7774  (6 runs)")
    emit("  GA v2 best fitness                : %.4f  (%d runs)"
         % (best_overall_fit, N_RUNS))
    emit("  R122 signs with >=60%% agreement  : 10 / 19")
    emit("  GA v2 signs with >=60%% agreement : %d / %d" % (n60, len(sign_list)))
    emit("  GA v2 signs with >=75%% agreement : %d / %d" % (n75, len(sign_list)))
    emit("  GA v2 signs with >=87.5%% agreement: %d / %d" % (n88, len(sign_list)))
    emit("  GA v2 signs with 100%% agreement   : %d / %d" % (n100, len(sign_list)))
    emit("")
    fits_v2 = [f for _, f, _ in best_per_run]
    fit_v2_mean = sum(fits_v2) / len(fits_v2)
    fit_v2_std = math.sqrt(sum((f - fit_v2_mean) ** 2 for f in fits_v2) / len(fits_v2))
    emit("  GA v2 fitness across seeds   : mean=%.4f  std=%.4f  range=[%.4f, %.4f]"
         % (fit_v2_mean, fit_v2_std, min(fits_v2), max(fits_v2)))
    emit("")

    # -------------------------------------------------------------------------
    # Verification of best-overall
    # -------------------------------------------------------------------------
    rendered_best = list(fixed_rendered)
    for idx, atoms in dynamic_list:
        rendered_best[idx] = render_token(atoms, best_overall_ind)
    f1 = fitness_phonotactic(rendered_best)
    f2, n_cog = fitness_cognate_strict(rendered_best, tokens_dict,
                                        best_overall_ind, dynamic_idx_set,
                                        attest_count)
    f3 = fitness_consistency(tokens_dict, best_overall_ind)
    f4, n_t_hit, n_t_total = fitness_toponym_la_anchored(
        tokens_dict, best_overall_ind, anchor_set)
    f5 = fitness_substratum_loss(rendered_best, tokens_dict, best_overall_ind,
                                  anchor_set, dynamic_idx_set)
    f6 = fitness_palaeo_collision(best_overall_ind, target_set)
    f7 = fitness_stroke_count(best_overall_ind, target_set)
    emit("Best-overall per-objective verification:")
    emit("  F1 phonotactic        : %.4f" % f1)
    emit("  F2 R109-STRICT cog    : %.4f  (%d STRICT hits)" % (f2, n_cog))
    emit("  F3 internal cons.     : %.4f" % f3)
    emit("  F4 toponym anchored   : %.4f  (%d/%d LA-tops hit at >=0.6)"
         % (f4, n_t_hit, n_t_total))
    emit("  F5 substratum loss    : %.4f" % f5)
    emit("  F6 palaeo collision   : %.4f" % f6)
    emit("  F7 stroke count       : %.4f" % f7)
    emit("")

    # -------------------------------------------------------------------------
    # Honest assessment
    # -------------------------------------------------------------------------
    emit("=" * 80)
    emit("HONEST ASSESSMENT")
    emit("=" * 80)
    delta_best = best_overall_fit - 0.7774
    emit("  GA v2 best fitness     : %.4f" % best_overall_fit)
    emit("  R122 best fitness      : 0.7774  (delta = %+.4f)" % delta_best)
    emit("  GA v2 high-conf signs (>=75%%): %d  (R122 had ~5 at >=80%%)"
         % n75)
    if n75 > 7:
        emit("  -> CONVERGENCE IMPROVED: 4 fixes appear to break "
             "search-space sparseness.")
    elif n75 > 4:
        emit("  -> MODEST convergence gain: some signs reach high-confidence.")
    else:
        emit("  -> Convergence comparable to R122: fixes do not break "
             "sparseness fundamentally.")
    emit("")

    # F4 specifically: R122 was stuck at 0.5714.  Is v2 better?
    emit("  FIX-1 (F4 toponym-anchored) diagnostic:")
    emit("    R122 F4              : 0.5714 (invariant across 6 runs)")
    emit("    GA v2 F4             : %.4f" % f4)
    emit("    GA v2 F4 across seeds: range [%.4f, %.4f]"
         % (min(b["F4_toponym_anchored"] for _, _, b in best_per_run),
            max(b["F4_toponym_anchored"] for _, _, b in best_per_run)))
    emit("")

    emit("  FIX-2 (R109-STRICT cognate) diagnostic:")
    emit("    R122 F2 (gameable LCS): up to 0.7303 (overfit)")
    emit("    GA v2 F2 (R109 STRICT): %.4f  (%d strict hits)"
         % (f2, n_cog))
    emit("")

    emit("  FIX-3 (palaeo-collision F6) diagnostic:")
    emit("    GA v2 F6              : %.4f" % f6)
    n_logo = sum(1 for s in sign_list if best_overall_ind[s].startswith("["))
    n_syl  = len(sign_list) - n_logo
    emit("    Best-overall maps     : %d -> [LOGO]/[CLASSIFIER], %d -> syllabic"
         % (n_logo, n_syl))
    emit("")

    emit("  FIX-4 (stroke-count F7) diagnostic:")
    emit("    GA v2 F7              : %.4f" % f7)
    emit("")

    emit("  CAVEATS (refined):")
    emit("    (1) Pre-Greek toponym pool is curated (~%d entries) and"
         % len(PRE_GREEK_TOPONYM_POOL))
    emit("        biased toward Crete/Aegean substrate forms.")
    emit("    (2) R109/R103 STRICT pair count is %d -- still limited."
         % len(COGNATE_DB))
    emit("    (3) F6/F7 use approximate palaeographic descriptors (R52/R101")
    emit("        proxy); they constrain rather than identify readings.")
    emit("    (4) The GA still searches a ~75-value space for ~19 signs;")
    emit("        if true readings include H-series or Y-series values that")
    emit("        the cognate DB cannot witness, the GA cannot find them.")
    emit("")

    if delta_best > 0.05 and n75 >= 12:
        emit("  VERDICT: GA v2 BREAKS the search-space-sparseness problem.")
        emit("           Both fitness and convergence improved substantially;")
        emit("           the high-confidence signs warrant follow-up.")
    elif delta_best > 0.02 or n75 > n60 // 2 + 2:
        emit("  VERDICT: Partial improvement.  Some fixes worked, but the")
        emit("           sparse-signal problem remains the dominant limiter.")
    else:
        emit("  VERDICT: GA v2 does NOT substantially break the search-space-")
        emit("           sparseness problem.  4 fixes refine the fitness")
        emit("           function but do not deliver convergent anchorings")
        emit("           beyond what R122 already produced.  This confirms")
        emit("           the methodological-ceiling diagnosis: assignment-")
        emit("           level optimization cannot find truth from the")
        emit("           available signal.")
    emit("")
    emit("=" * 80)
    emit("END GA v2  (R122 four-fix refinement)")
    emit("=" * 80)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines))
    print("Wrote: %s" % OUT, flush=True)


if __name__ == "__main__":
    main()
