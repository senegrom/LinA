"""
genetic_algorithm_decipherment_r121.py
======================================

R121: Multi-objective genetic algorithm searching for the most-consistent
assignment of phonetic values to A-only signs.

R99/R101 scored signs ONE AT A TIME against LB-syllabogram profiles, then
collapsed values onto a few likely-gap candidates (JI/JO/QO/HO dominated).
This GA instead scores WHOLE-ASSIGNMENTS (all ~25 unanchored signs
simultaneously) against MULTIPLE objectives, finding mutually-consistent
solutions that one-at-a-time methods may miss.

ALGORITHM
---------
1. Assignment space: each A-only sign with >=3 attestations can map to
   any CV-grid value (~75 options including JO/JI/HE/HA/etc.) or to a
   logogram tag [LOGO] or [CLASSIFIER].

2. Multi-objective fitness (each in [0,1], combined as weighted sum):

   F1 PHONOTACTIC (0.20) -- Bhattacharyya similarity to R59 LA-CORE
       reference profile (mean word length ~5.4, vowel a 0.42 / i 0.24 /
       u 0.18 / e 0.12 / o 0.034, CV-fraction 0.879).
   F2 COGNATE DENSITY (0.30) -- STRICT cognate matches against
       expanded Beekes (R103) + non-B14 Pre-Greek (R109) catalog,
       normalised by log(1+50).
   F3 INTERNAL CONSISTENCY (0.20) -- mean similarity within attested
       morphological-paradigm pairs (e.g. PI-NA-MA / PI-NA-MI).
   F4 TOPONYM PRESERVATION (0.15) -- fraction of LB-attested LA-
       toponyms whose phonetic form matches their Greek-attested
       cognate at >=0.6 under this assignment.
   F5 SUBSTRATUM-LOSS PROFILE (0.15) -- toponym-hit-rate minus
       appellative-hit-rate (R71's asymmetric loss signal).

3. GA setup (compromise from spec's 100/200/10 to fit 5-10 min budget):
   - Population: 60
   - Generations: 100
   - Mutation rate: 0.05 per gene
   - Crossover: uniform per gene
   - Selection: tournament (k=3)
   - Elitism: top-5 each generation
   - 6 independent runs (different random seeds)
   - Informed initial seeding from R79/R99 distributional posteriors

4. Convergence analysis across the 6 seeds: which signs converge to
   the same modal value?  Compare to R79/R99 baselines.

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
from typing import Dict, List, Optional, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/genetic_algorithm_decipherment_r121_results.txt"

# =============================================================================
# LB SYLLABARY (anchored values; from R52)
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
# Symbol-name (used in corpus) -> anchored value:
ANCHORED = {}
# Sub-numeric variants (RA2, PA2, etc.) appear as standalone atoms; track
# the parent value:
for ab, v in ANCHORED_AB.items():
    pass  # we'll map sign tokens directly below

# In the corpus, anchored signs appear as their phonetic values directly
# (e.g. "DA", "PA"), and A-only signs appear as "*304", "*305" etc.
# We treat all atoms that match a known LB phonetic value as already anchored.
LB_FILLED = set(ANCHORED_AB.values())

# Sub-numeric variants we sometimes encounter (treat as their numeric base
# anchor: RA2 ~ RA, PA2 ~ PA, etc.)
SUB_VARIANTS = {
    "RA2": "RA2",  # keep separate -- could be /la/ etc.
    "RA3": "RA3",
    "PA2": "PA2",
    "PA3": "PA3",
    "PU2": "PU2",
    "TA2": "TA2",
    "RI2": "RI2",  # rare
}

# A-only signs (R52 inventory, restricted by R78/R79/R99 to those with
# attestations).  We focus on signs that appear >=3 times in the corpus.
# *301 was treated in R78 (JO); *304/*305/*306/*308 in R79.  Stage-B
# (R99) covers *307/*309/*310/*311/*312/*313/*314/*315/*316/*317/
# *318/*319/*320/*321/*322/*323/*325/*326/*328/*329.
A_ONLY_CANDIDATES = [
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*310", "*311", "*312", "*313", "*314", "*315", "*316",
    "*317", "*318", "*319", "*320", "*321", "*322", "*323",
    "*325", "*326", "*328", "*329",
]

# =============================================================================
# CV-GRID: ALL POSSIBLE PHONETIC VALUES (including gap positions)
# =============================================================================
LB_VOWELS = ["A", "E", "I", "O", "U"]
LB_CONSONANTS = ["", "D", "J", "K", "M", "N", "P", "Q", "R", "S", "T", "W", "Z"]
ALL_CV = []
for c in LB_CONSONANTS:
    for v in LB_VOWELS:
        ALL_CV.append(c + v)
# Add non-LB H-series (probably attested in LA per R67):
H_SERIES = ["HA", "HE", "HI", "HO", "HU"]
# Add Y-series:
Y_SERIES = ["YA", "YE", "YI", "YO", "YU"]
ALL_PHON_VALUES = sorted(set(ALL_CV + H_SERIES + Y_SERIES) - {""})
# Plus the logogram and classifier tags:
NON_SYLLABIC_TAGS = ["[LOGO]", "[CLASSIFIER]"]
GENOME_VALUES = ALL_PHON_VALUES + NON_SYLLABIC_TAGS
N_GENOME_VALUES = len(GENOME_VALUES)

# =============================================================================
# R59 LA-CORE REFERENCE PHONOTACTIC PROFILE
# =============================================================================
REF_VOWEL_FREQ = {"A": 0.4219, "E": 0.1214, "I": 0.2429, "O": 0.0341, "U": 0.1796}
REF_MEAN_LEN_PHON = 5.41
REF_PCT_CV = 0.8791
REF_PCT_INIT_V = 0.2274
REF_PCT_V_SYL = 0.1204

# =============================================================================
# CORPUS PARSING
# =============================================================================
NUM_PAT = re.compile(r'^[\d¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀\s.,]+$')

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

def is_ligature(atom: str) -> bool:
    return "+" in atom or "[" in atom or "]" in atom

# =============================================================================
# COGNATE DATABASES (R103 + R109 expansion)
# =============================================================================
# STRICT survivors from R103 + R109 (compiled from the result files).
# Each entry: LA-token -> list of (greek, phon-similarity-from-source).
# We use these to score F2 cognate density: under a given assignment, count
# how many LA tokens phon-match a Pre-Greek etymon at >=0.65 (R103/R109
# STRICT threshold) using their NEW reading.
PRE_GREEK_ETYMA = [
    # From R103 STRICT
    ("kupairos", "flora"), ("kuparissos", "flora"), ("kupeiron", "flora"),
    ("sesamon", "flora"), ("iknossos", "toponym"), ("phaistos", "toponym"),
    ("elatreia", "toponym"), ("kappares", "flora"),
    ("psaron", "fauna"), ("siderion", "material"), ("krithe", "flora"),
    ("krater", "vessel"), ("ariadne", "divine"),
    ("daimon", "divine"), ("artemis", "divine"), ("ourania", "divine"),
    ("tinaks", "title"), ("limen", "place"),
    ("smarainos", "flora"), ("psaron", "fauna"), ("akona", "place"),
    ("akon", "weapon"), ("karyon", "flora"), ("iarda", "toponym"),
    ("tiara", "object"), ("anax", "title"),
    ("lukka", "place"), ("tarsa", "place"),
    # From R109 non-B14 strict survivors
    ("ikaria", "toponym"), ("sybrita", "toponym"),
    ("kalpe", "vessel"), ("patmos", "toponym"), ("andros", "toponym"),
    ("thera", "toponym"), ("kummanni", "toponym"), ("skinakas", "toponym"),
    ("kourites", "cretan"), ("kedros", "flora"),
    ("alasarna", "place"), ("phaidra", "cretan"),
    ("kissaris", "flora"), ("kerasos", "flora"), ("skilla", "flora"),
    ("katapa", "toponym"), ("skaphe", "vessel"),
    ("tenos", "toponym"), ("tinos", "toponym"), ("paros", "toponym"),
    ("axos", "toponym"), ("kados", "vessel"), ("pteris", "flora"),
    ("kuanos", "material"),
]

# =============================================================================
# TOPONYM CATALOG (R61)
# =============================================================================
# LA-form -> (Greek-attested form, status).  Used for F4 (toponym preservation).
TOPONYMS = {
    "KO-NO-SO":    ("knossos",   "LB-ONLY"),
    "A-MI-NI-SO":  ("amnisos",   "LB-ONLY"),
    "TU-RI-SO":    ("tylissos",  "LB-ONLY"),
    "RU-KI-TO":    ("lyktos",    "LB-ONLY"),
    "KU-TA-TO":    ("kytaistos", "LB-ONLY"),
    "WI-NA-TO":    ("inatos",    "LB-ONLY"),
    "U-TA-NO":     ("itanos",    "LB-ONLY"),
    "DA-WO":       ("daos",      "LB-ONLY"),
    "RA-SU-TO":    ("lasithi",   "LB-ONLY"),
    "RI-JO-NO":    ("rhion",     "LB-ONLY"),
    "A-PA-TA-WA":  ("aptara",    "LB-ONLY"),
    "KU-DO-NI-JA": ("kydonia",   "LB-ONLY"),
    "KU-DO-NI":    ("kydonia",   "LB-ONLY"),
    "PA-I-TO":     ("phaistos",  "CORPUS-CONFIRMED"),
    "KU-NI-SU":    ("knossos",   "CORPUS-CONFIRMED"),
    "SU-KI-RI-TA": ("sybrita",   "CORPUS-CONFIRMED"),
    "SE-TO-I-JA":  ("sitia",     "CORPUS-CONFIRMED"),
    "WI-NA-DU":    ("inatos",    "CORPUS-CONFIRMED"),
    "DA-WA":       ("daos",      "CORPUS-CONFIRMED"),
    "I-DA":        ("ida",       "CORPUS-CONFIRMED"),
    "DI-KI-TE":    ("dikte",     "CORPUS-CONFIRMED"),
}

# =============================================================================
# MORPHOLOGICAL-PAIR DATA (R82 / R98 blockers and paradigms)
# =============================================================================
# Pairs that should be morphologically related.  Each pair is two LA tokens
# expected to differ only in suffix (vowel-quality alternation, plural,
# etc.).  Under a correct assignment they ought to have HIGH phonetic
# similarity AT THE SHARED-SKELETON LEVEL (consonant order) and a
# PLAUSIBLE vowel-alternation pattern at the suffix.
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
# CORPUS PREPROCESSING (one-time; reused across all GA runs)
# =============================================================================
def preprocess_corpus(data):
    """Return precomputed structures used by every fitness evaluation.

    Returns dict with:
       - tokens: list of (token-as-list-of-atoms, token-string)
       - sign_token_counts: Counter atom -> count
       - a_only_attest: Counter of A-only-sign -> token-attestation
       - corpus_atoms_total: int
    """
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
                # Skip pure-ligature/logogram atoms (numbers, KIRO, etc., are
                # actually ALL-LATIN logograms in the .json -- they're
                # not part of the syllabic stream).
                if not a:
                    continue
                # Strip subscript-like noise
                aa = (a.replace("₂", "2").replace("₃", "3")
                       .replace("₀", "0").replace("₁", "1"))
                atom_clean.append(aa)
                sign_atoms[aa] += 1
                # Track A-only-sign attestations (atoms starting with '*'
                # for star-prefixed signs):
                if aa.startswith("*"):
                    # Strip ligature suffixes like '*304+PA'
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
# ASSIGNMENT APPLICATION
# =============================================================================
def render_assignment(atom: str, assignment: Dict[str, str]) -> Optional[str]:
    """Map an atom to its phonetic value under the current assignment.

    Returns:
       - None if the atom is a logogram tag or contains a ligature we
         can't read (it contributes zero to fitness).
       - The phonetic value otherwise.
    """
    # Logograms (all-Latin, no star prefix, not a known LB syllabogram and
    # not a sub-variant) -- treat as non-syllabic (return None).
    # Sub-variants (RA2, PA2, etc.) get their base value.
    if atom.startswith("*"):
        base_match = re.match(r'\*(\d+)', atom)
        if not base_match:
            return None
        base = "*" + base_match.group(1)
        val = assignment.get(base)
        if val is None or val.startswith("["):
            return None
        # Ligatures: '*304+PA' or '*304+[ ]' -> just take the base reading
        return val
    # Known LB filled value (anchored)?
    if atom in LB_FILLED:
        return atom
    # Sub-variants: take their numeric base, treat as same base value
    if atom in SUB_VARIANTS:
        base = atom.rstrip("0123456789")
        if base in LB_FILLED:
            return base
        return atom  # leave as-is; will be skipped
    # Pure-numeric or non-syllabic logograms (all-caps Latin words)?
    if atom.isalpha() and atom.upper() == atom and len(atom) >= 3:
        return None  # treat as logogram (GRA, OLE, VIN, etc.)
    return None  # unrecognised: skip


def render_token(atoms: tuple, assignment: Dict[str, str]) -> str:
    """Concatenate the rendered phonetic string for a multi-atom token."""
    parts = []
    for a in atoms:
        v = render_assignment(a, assignment)
        if v is not None:
            parts.append(v.lower())
    return "".join(parts)


# =============================================================================
# FITNESS COMPONENTS
# =============================================================================

_TOKEN_STATS_CACHE: Dict[str, Tuple[int, int, int, int, int, int]] = {}

def _token_stats(t: str) -> Tuple[int, int, int, int, int, int]:
    """Return (na, ne, ni, no, nu, total_phon_len)."""
    cached = _TOKEN_STATS_CACHE.get(t)
    if cached is not None:
        return cached
    na = ne = ni = no = nu = 0
    for ch in t:
        if ch == 'a':
            na += 1
        elif ch == 'e':
            ne += 1
        elif ch == 'i':
            ni += 1
        elif ch == 'o':
            no += 1
        elif ch == 'u':
            nu += 1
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
    bc_vowel = (math.sqrt(obs[0] * ref[0]) + math.sqrt(obs[1] * ref[1]) +
                math.sqrt(obs[2] * ref[2]) + math.sqrt(obs[3] * ref[3]) +
                math.sqrt(obs[4] * ref[4]))
    mean_len = total_len / n_words
    len_sim = 1.0 - min(1.0, abs(mean_len - REF_MEAN_LEN_PHON) /
                        max(mean_len, REF_MEAN_LEN_PHON))
    return 0.6 * bc_vowel + 0.4 * len_sim


_VOWEL_SET = set("aeiou")
_PHON_SIM_CACHE: Dict[Tuple[str, str], float] = {}

def phon_similarity(a: str, b: str) -> float:
    """Rough phonetic similarity in [0,1].  Memoized."""
    if not a or not b:
        return 0.0
    key = (a, b) if a <= b else (b, a)
    cached = _PHON_SIM_CACHE.get(key)
    if cached is not None:
        return cached
    # Skeleton: consonants only
    sa = "".join(ch for ch in a.lower() if ch not in _VOWEL_SET and ch != " ")
    sb = "".join(ch for ch in b.lower() if ch not in _VOWEL_SET and ch != " ")
    if not sa or not sb:
        _PHON_SIM_CACHE[key] = 0.0
        return 0.0
    # LCS length on skeleton
    m, n = len(sa), len(sb)
    if m == 0 or n == 0:
        _PHON_SIM_CACHE[key] = 0.0
        return 0.0
    # Quick-reject if length difference too big
    if abs(m - n) > max(m, n):
        _PHON_SIM_CACHE[key] = 0.0
        return 0.0
    dp = [0] * (n + 1)
    for i in range(1, m + 1):
        prev = 0
        ci = sa[i - 1]
        for j in range(1, n + 1):
            tmp = dp[j]
            if ci == sb[j - 1]:
                dp[j] = prev + 1
            elif dp[j - 1] > tmp:
                dp[j] = dp[j - 1]
            # else: dp[j] stays
            prev = tmp
    lcs = dp[n]
    base = lcs / max(m, n)
    la, lb = len(a), len(b)
    len_pen = 1.0 - min(1.0, abs(la - lb) / max(la, lb))
    va = set(ch for ch in a.lower() if ch in _VOWEL_SET)
    vb = set(ch for ch in b.lower() if ch in _VOWEL_SET)
    if va or vb:
        v_overlap = len(va & vb) / len(va | vb)
    else:
        v_overlap = 0.0
    score = 0.5 * base + 0.3 * len_pen + 0.2 * v_overlap
    _PHON_SIM_CACHE[key] = score
    return score


_COGNATE_HIT_CACHE: Dict[str, bool] = {}

# Threshold matches R103/R109 STRICT regime: 0.70 (slightly above R102's
# 0.65 to compensate for our heuristic similarity being more permissive
# than the published phon-score).
COGNATE_THRESHOLD = 0.70

def _is_cognate_hit(rendered: str) -> bool:
    cached = _COGNATE_HIT_CACHE.get(rendered)
    if cached is not None:
        return cached
    best = 0.0
    for ety, _cls in PRE_GREEK_ETYMA:
        s = phon_similarity(rendered, ety)
        if s > best:
            best = s
            if best >= 0.90:
                break
    hit = best >= COGNATE_THRESHOLD
    _COGNATE_HIT_CACHE[rendered] = hit
    return hit


def fitness_cognate(rendered_tokens: List[str],
                    dynamic_indices: Optional[set] = None) -> Tuple[float, int]:
    """F2: STRICT cognate density vs R103+R109 Pre-Greek catalog.

    If `dynamic_indices` is provided, restrict to those positions: that
    isolates the signal due to the genome-controlled re-renderings.
    """
    if not rendered_tokens:
        return 0.0, 0
    strict_hits = 0
    seen = set()
    if dynamic_indices is None:
        iterator = enumerate(rendered_tokens)
    else:
        iterator = ((i, rendered_tokens[i]) for i in dynamic_indices
                    if i < len(rendered_tokens))
    for _i, t in iterator:
        if not t or len(t) < 3 or t in seen:
            continue
        seen.add(t)
        if _is_cognate_hit(t):
            strict_hits += 1
    if not seen:
        return 0.0, 0
    rate = strict_hits / len(seen)
    return math.sqrt(rate), strict_hits


def fitness_consistency(tokens_dict: Dict[str, tuple],
                        assignment: Dict[str, str]) -> float:
    """F3: internal-consistency among morphological-paradigm pairs.

    For each pair, compute phon_similarity of the rendered strings.  We
    REWARD pairs that come out moderately similar (0.55-0.85), as a
    correct reading should produce closely-related but distinguishable
    forms.  Penalise pairs that come out identical (collapse) or
    completely dissimilar.
    """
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
            # degenerate collapse
            scores.append(0.2)
            continue
        sim = phon_similarity(sa, sb)
        # Bell-shaped reward peaking at sim ~ 0.7
        # peak = exp(-((sim - 0.7) / 0.25)^2)
        reward = math.exp(-((sim - 0.7) / 0.25) ** 2)
        scores.append(reward)
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def fitness_toponym(tokens_dict: Dict[str, tuple],
                    assignment: Dict[str, str]) -> Tuple[float, int]:
    """F4: fraction of LB-attested LA-toponyms that match their Greek
    cognate at phon-sim >= 0.6 under the current assignment."""
    hits = 0
    total = 0
    for la_form, (greek, status) in TOPONYMS.items():
        atoms = tokens_dict.get(la_form)
        if atoms is None:
            continue
        total += 1
        rendered = render_token(atoms, assignment)
        if not rendered:
            continue
        if phon_similarity(rendered, greek) >= 0.6:
            hits += 1
    if total == 0:
        return 0.0, 0
    return hits / total, hits


_APP_HIT_CACHE: Dict[str, bool] = {}
APPELLATIVE_ETYMA = [(e, c) for e, c in PRE_GREEK_ETYMA
                     if c not in ("toponym", "cretan")]


def _is_appellative_hit(rendered: str) -> bool:
    cached = _APP_HIT_CACHE.get(rendered)
    if cached is not None:
        return cached
    for ety, _cls in APPELLATIVE_ETYMA:
        if phon_similarity(rendered, ety) >= COGNATE_THRESHOLD:
            _APP_HIT_CACHE[rendered] = True
            return True
    _APP_HIT_CACHE[rendered] = False
    return False


def fitness_substratum_loss(rendered_tokens: List[str],
                            tokens_dict: Dict[str, tuple],
                            assignment: Dict[str, str],
                            dynamic_indices: Optional[set] = None) -> float:
    """F5: toponym-hit-rate minus appellative-hit-rate."""
    # Toponym rate
    top_hits = 0
    top_total = 0
    for la_form, (greek, status) in TOPONYMS.items():
        atoms = tokens_dict.get(la_form)
        if atoms is None:
            continue
        top_total += 1
        rendered = render_token(atoms, assignment)
        if rendered and phon_similarity(rendered, greek) >= 0.55:
            top_hits += 1
    top_rate = top_hits / top_total if top_total else 0.0
    # Appellative rate (restricted to dynamic tokens if available)
    app_hits = 0
    app_total = 0
    seen = set()
    if dynamic_indices is None:
        iterator = (t for t in rendered_tokens)
    else:
        iterator = (rendered_tokens[i] for i in dynamic_indices
                    if i < len(rendered_tokens))
    for t in iterator:
        if not t or t in seen or len(t) < 3:
            continue
        seen.add(t)
        app_total += 1
        if _is_appellative_hit(t):
            app_hits += 1
    app_rate = app_hits / app_total if app_total else 0.0
    return max(0.0, min(1.0, 0.5 + 0.5 * (top_rate - app_rate)))


def fitness_total(assignment: Dict[str, str],
                  rendered_tokens: List[str],
                  tokens_dict: Dict[str, tuple],
                  dynamic_indices: Optional[set] = None
                  ) -> Tuple[float, Dict[str, float]]:
    """Weighted fitness in [0,1].

    If dynamic_indices is provided, F2 and F5 restrict to those tokens
    (the ones whose rendering depends on the genome).  F1 still uses
    full corpus (it measures global phonotactic shape).  F3/F4 are
    independent of the corpus iteration.
    """
    f1 = fitness_phonotactic(rendered_tokens)
    f2, n_cog = fitness_cognate(rendered_tokens, dynamic_indices)
    f3 = fitness_consistency(tokens_dict, assignment)
    f4, n_top = fitness_toponym(tokens_dict, assignment)
    f5 = fitness_substratum_loss(rendered_tokens, tokens_dict, assignment,
                                  dynamic_indices)
    fit = 0.20 * f1 + 0.30 * f2 + 0.20 * f3 + 0.15 * f4 + 0.15 * f5
    breakdown = {"F1_phonotactic": f1, "F2_cognate": f2,
                 "F3_consistency": f3, "F4_toponym": f4,
                 "F5_substratum_loss": f5,
                 "n_strict_cognates": n_cog,
                 "n_toponym_hits": n_top}
    return fit, breakdown


def evaluate(assignment: Dict[str, str],
             corpus: List[tuple],
             tokens_dict: Dict[str, tuple]) -> Tuple[float, Dict[str, float]]:
    rendered = [render_token(atoms, assignment) for atoms, _ in corpus]
    return fitness_total(assignment, rendered, tokens_dict)


# =============================================================================
# OPTIMIZED EVALUATOR (Phase 2)
#
# Most corpus tokens contain ZERO A-only-target signs.  Their rendering is
# CONSTANT across all assignments and can be precomputed once.  Only tokens
# containing at least one target sign need re-rendering per evaluation.
# =============================================================================
def precompute_partial_renders(corpus, target_set):
    """For each token, find which target signs it contains (and at which
    atom positions), then precompute the static-part of its rendering.

    Returns:
        (fixed_rendered: List[str],
         dynamic_tokens: List[(idx, atoms, fixed_prefix_parts, var_positions)])
    where fixed_rendered[idx] is the pre-rendered string for tokens with no
    target signs; dynamic_tokens lists the rest with their structure.
    """
    fixed = []  # parallel to corpus, but None for dynamic tokens
    dynamic = []  # list of (corpus_idx, atoms_tuple, target_atom_indices)
    for idx, (atoms, _key) in enumerate(corpus):
        has_target = False
        for a in atoms:
            if a.startswith("*"):
                base_match = re.match(r'\*(\d+)', a)
                if base_match and ("*" + base_match.group(1)) in target_set:
                    has_target = True
                    break
        if not has_target:
            # render with empty assignment (no target signs present)
            fixed.append(render_token(atoms, {}))
        else:
            fixed.append(None)
            dynamic.append((idx, atoms))
    return fixed, dynamic


def fast_evaluate(assignment, corpus, tokens_dict,
                  fixed_rendered, dynamic_list, dynamic_idx_set=None):
    """Evaluate fitness using pre-rendered fixed tokens + dynamic re-render.

    `dynamic_idx_set` if supplied restricts F2/F5 to the dynamic
    indices, so the GA's signal is concentrated where the genome
    actually changes things.
    """
    rendered = list(fixed_rendered)  # shallow copy
    for idx, atoms in dynamic_list:
        rendered[idx] = render_token(atoms, assignment)
    return fitness_total(assignment, rendered, tokens_dict, dynamic_idx_set)


# =============================================================================
# INFORMED SEEDING (from R79/R99 distributional posteriors)
# =============================================================================
# These are the candidate top-3 readings R79/R99 produced (used as
# initial-population seed weights, NOT hard constraints).
R79_R99_POSTERIORS = {
    # *301 R78 -> JO
    "*301": [("JO", 0.5), ("JI", 0.2), ("QO", 0.15)],
    # *304 R79 -> logogram/JI
    "*304": [("[LOGO]", 0.4), ("JI", 0.2), ("JO", 0.15), ("QO", 0.1)],
    "*305": [("[LOGO]", 0.4), ("JO", 0.2), ("JI", 0.1), ("QO", 0.1)],
    "*306": [("JO", 0.3), ("JI", 0.2), ("QO", 0.15), ("[LOGO]", 0.2)],
    "*307": [("JI", 0.25), ("JO", 0.2), ("QO", 0.15), ("[LOGO]", 0.2)],
    "*308": [("[LOGO]", 0.3), ("JO", 0.25), ("JI", 0.15)],
    "*309": [("[LOGO]", 0.3), ("KU", 0.15), ("KO", 0.1)],
    # Stage-B signs: weak priors, broad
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
    """Draw a value from the R79/R99 seed prior (uniform tail over the
    remaining mass)."""
    prior = R79_R99_POSTERIORS.get(sign, [])
    if not prior:
        return rng.choice(GENOME_VALUES)
    # Compute remaining mass
    used_mass = sum(p for _, p in prior)
    tail = max(0.0, 1.0 - used_mass)
    r = rng.random()
    cum = 0.0
    for v, p in prior:
        cum += p
        if r <= cum:
            return v
    # Tail: uniform over remaining genome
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
           fixed_rendered, dynamic_list,
           pop_size=100, n_gen=200, mut_rate=0.05, elite_n=5):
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
                                  dynamic_idx_set)
            scored.append((ind, f, br))
        scored.sort(key=lambda x: x[1], reverse=True)
        # Track best
        if scored[0][1] > best_fit:
            best_fit = scored[0][1]
            best_ind = dict(scored[0][0])
            best_breakdown = dict(scored[0][2])
        # Record history
        avg_fit = sum(x[1] for x in scored) / len(scored)
        history.append((gen, scored[0][1], avg_fit))
        # Elitism + offspring
        new_pop = [dict(x[0]) for x in scored[:elite_n]]
        # Make tournament list of (ind, fit)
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
# MAIN
# =============================================================================
def main():
    out_lines = []
    def emit(line=""):
        out_lines.append(line)
        # also print so we can watch progress
        print(line, flush=True)

    emit("=" * 80)
    emit("GENETIC ALGORITHM DECIPHERMENT  (R121)")
    emit("Multi-objective GA over A-only-sign assignments")
    emit("=" * 80)
    emit("Corpus      : %s" % CORPUS)

    data = load_corpus()
    emit("Inscriptions: %d" % len(data))

    pre = preprocess_corpus(data)
    corpus = pre["tokens"]
    sign_atoms = pre["sign_atoms"]
    a_only_attest = pre["a_only_tok_count"]

    # Build token-string -> atoms map (for fast paradigm-pair / toponym lookups)
    tokens_dict = {}
    for atoms, key in corpus:
        # Use the most natural key (the joined transliterated string with hyphens)
        # We also build canonical key by joining atoms with '-':
        tokens_dict[key] = atoms

    emit("Distinct tokens (cleaned): %d" % len(tokens_dict))
    emit("")

    # Restrict GA target signs to A-only signs with >=3 attestations
    sign_list = [s for s in A_ONLY_CANDIDATES if a_only_attest.get(s, 0) >= 3]
    emit("A-only candidates total: %d" % len(A_ONLY_CANDIDATES))
    emit("A-only with >=3 attestations (GA targets): %d" % len(sign_list))
    for s in sign_list:
        emit("    %-7s attestations=%d  R79/R99-top=%s"
             % (s, a_only_attest[s],
                R79_R99_POSTERIORS.get(s, [("?", 0)])[0][0]))
    emit("")

    # Sanity check: how many paradigm pairs and toponyms exist in the corpus?
    pp_present = sum(1 for a, b in PARADIGM_PAIRS
                     if a in tokens_dict and b in tokens_dict)
    top_present = sum(1 for t in TOPONYMS if t in tokens_dict)
    emit("Paradigm pairs present in corpus: %d/%d"
         % (pp_present, len(PARADIGM_PAIRS)))
    emit("Toponyms present in corpus     : %d/%d"
         % (top_present, len(TOPONYMS)))
    emit("Pre-Greek etyma in catalog     : %d" % len(PRE_GREEK_ETYMA))
    emit("")

    # ---- Precompute fixed (constant) renders for tokens with no target signs.
    target_set = set(sign_list)
    fixed_rendered, dynamic_list = precompute_partial_renders(corpus, target_set)
    n_dyn = len(dynamic_list)
    n_total = len(corpus)
    dynamic_idx_set = set(idx for idx, _ in dynamic_list)
    emit("Fixed tokens (constant render) : %d / %d  (%.1f%%)"
         % (n_total - n_dyn, n_total, 100.0 * (n_total - n_dyn) / n_total))
    emit("Dynamic tokens (re-render/eval) : %d / %d  (%.1f%%)"
         % (n_dyn, n_total, 100.0 * n_dyn / n_total))
    emit("F2/F5 score is RESTRICTED TO DYNAMIC TOKENS")
    emit("  (concentrates the GA signal where the genome actually re-renders)")
    emit("")

    # =========================================================================
    # Baseline 1: ALL A-only signs treated as [LOGO]  (R79/R99 default)
    # =========================================================================
    base_logo = {s: "[LOGO]" for s in sign_list}
    fit_logo, br_logo = fast_evaluate(base_logo, corpus, tokens_dict,
                                       fixed_rendered, dynamic_list,
                                       dynamic_idx_set)
    emit("=" * 80)
    emit("BASELINE 1: all A-only signs = [LOGO]  (R79/R99 default)")
    emit("=" * 80)
    emit("  Fitness: %.4f" % fit_logo)
    for k, v in sorted(br_logo.items()):
        if isinstance(v, float):
            emit("    %-20s %.4f" % (k, v))
        else:
            emit("    %-20s %d" % (k, v))
    emit("")

    # =========================================================================
    # Baseline 2: R79/R99 top-1 distributional assignment
    # =========================================================================
    base_r79 = {}
    for s in sign_list:
        top = R79_R99_POSTERIORS.get(s, [("[LOGO]", 1.0)])[0][0]
        base_r79[s] = top
    fit_r79, br_r79 = fast_evaluate(base_r79, corpus, tokens_dict,
                                     fixed_rendered, dynamic_list,
                                     dynamic_idx_set)
    emit("=" * 80)
    emit("BASELINE 2: R79/R99 top-1 distributional assignment")
    emit("=" * 80)
    emit("  Assignment:")
    for s in sign_list:
        emit("    %-7s -> %s" % (s, base_r79[s]))
    emit("  Fitness: %.4f" % fit_r79)
    for k, v in sorted(br_r79.items()):
        if isinstance(v, float):
            emit("    %-20s %.4f" % (k, v))
        else:
            emit("    %-20s %d" % (k, v))
    emit("")

    # =========================================================================
    # GA: 10 independent runs
    # =========================================================================
    # Compromise from the spec's (10, 100, 200) to fit the 5-10 min budget.
    # 6 runs * 60 * 100 = 36,000 evaluations (~6-8 min on this machine).
    N_RUNS = 6
    POP = 60
    GEN = 100
    MUT = 0.05
    ELITE = 5

    emit("=" * 80)
    emit("GA RUNS: %d independent runs, pop=%d, gen=%d, mut=%.2f, elite=%d"
         % (N_RUNS, POP, GEN, MUT, ELITE))
    emit("=" * 80)
    emit("")

    best_per_run = []  # list of (best_ind, best_fit, breakdown)
    for run_i in range(N_RUNS):
        seed = 1000 + run_i
        emit("--- Run %d (seed=%d) ---" % (run_i + 1, seed))
        best_ind, best_fit, br, hist = run_ga(
            sign_list, corpus, tokens_dict, seed,
            fixed_rendered, dynamic_list,
            pop_size=POP, n_gen=GEN, mut_rate=MUT, elite_n=ELITE)
        emit("  Final best fitness: %.4f  (last-gen avg=%.4f)"
             % (best_fit, hist[-1][2]))
        emit("  Generations to plateau (within 0.005 of best):")
        plateau_gen = next((g for g, b, _ in hist if b >= best_fit - 0.005), GEN)
        emit("    gen %d" % plateau_gen)
        emit("  Breakdown:")
        for k, v in sorted(br.items()):
            if isinstance(v, float):
                emit("    %-20s %.4f" % (k, v))
            else:
                emit("    %-20s %d" % (k, v))
        emit("  Assignment:")
        for s in sign_list:
            emit("    %-7s -> %s" % (s, best_ind[s]))
        emit("")
        best_per_run.append((best_ind, best_fit, br))

    # =========================================================================
    # Convergence analysis across runs
    # =========================================================================
    emit("=" * 80)
    emit("CONVERGENCE ANALYSIS  (modal value across %d runs)" % N_RUNS)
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
    # Sort by agreement (highest first)
    convergence.sort(key=lambda x: -x["agreement"])
    emit("%-7s  %-10s  %-7s  %-10s  %-7s  %s" %
         ("SIGN", "MODAL", "AGREE", "R79/R99-top", "AGREES", "OTHER VOTES"))
    emit("-" * 90)
    for c in convergence:
        other_votes = ", ".join("%s=%d" % (k, v) for k, v in c["votes"].items()
                                if k != c["modal"])
        if not other_votes:
            other_votes = "(unanimous)"
        emit("%-7s  %-10s  %5.1f%%  %-10s  %-7s  %s" %
             (c["sign"], c["modal"], 100 * c["agreement"],
              c["r79_top"], "YES" if c["agrees_with_r79"] else "no",
              other_votes))
    emit("")

    # Top-5 most-convergent
    emit("--- TOP-5 MOST-CONVERGENT (highest cross-seed agreement) ---")
    for c in convergence[:5]:
        emit("  %-7s  modal=%-10s  agreement=%.1f%%  R79/R99-top=%s  (%s)" %
             (c["sign"], c["modal"], 100 * c["agreement"],
              c["r79_top"], "agrees" if c["agrees_with_r79"] else "DIFFERS"))
    emit("")

    # Differs from R79/R99
    emit("--- SIGNS WHERE GA-MODAL DIFFERS FROM R79/R99 ---")
    differs = [c for c in convergence if not c["agrees_with_r79"]]
    if not differs:
        emit("  (none -- GA fully recovered R79/R99 distributional baseline)")
    else:
        for c in differs:
            emit("  %-7s  GA-modal=%-10s  (agreement %.1f%%)  vs  R79/R99=%s" %
                 (c["sign"], c["modal"], 100 * c["agreement"], c["r79_top"]))
    emit("")

    # =========================================================================
    # Best-overall assignment
    # =========================================================================
    best_per_run.sort(key=lambda x: -x[1])
    best_overall_ind, best_overall_fit, best_overall_br = best_per_run[0]
    emit("=" * 80)
    emit("BEST-OVERALL ASSIGNMENT  (highest fitness across all runs)")
    emit("=" * 80)
    emit("  Fitness: %.4f" % best_overall_fit)
    emit("  Improvement over Baseline 1 (all-LOGO):  %.4f -> %.4f  (+%.4f)"
         % (fit_logo, best_overall_fit, best_overall_fit - fit_logo))
    emit("  Improvement over Baseline 2 (R79/R99):   %.4f -> %.4f  (+%.4f)"
         % (fit_r79, best_overall_fit, best_overall_fit - fit_r79))
    emit("  Breakdown:")
    for k, v in sorted(best_overall_br.items()):
        if isinstance(v, float):
            emit("    %-20s %.4f" % (k, v))
        else:
            emit("    %-20s %d" % (k, v))
    emit("  Assignment:")
    for s in sign_list:
        marker = " (= R79/R99)" if best_overall_ind[s] == base_r79[s] else " (DIFFERS)"
        emit("    %-7s -> %-10s%s" % (s, best_overall_ind[s], marker))
    emit("")

    # =========================================================================
    # Cross-check: GA results vs anchored signs (sanity test)
    # =========================================================================
    emit("=" * 80)
    emit("SANITY CHECK: did the GA disturb any anchored AB readings?")
    emit("=" * 80)
    emit("  The GA never touches anchored signs (they are not in the genome).")
    emit("  Confirmation: |sign_list| = %d, all are *-prefixed A-only signs."
         % len(sign_list))
    n_star = sum(1 for s in sign_list if s.startswith("*"))
    emit("  Star-prefixed in genome: %d / %d" % (n_star, len(sign_list)))
    emit("")

    # Per-objective verification of best-overall:
    rendered_best = list(fixed_rendered)
    for idx, atoms in dynamic_list:
        rendered_best[idx] = render_token(atoms, best_overall_ind)
    f1 = fitness_phonotactic(rendered_best)
    f2, n_cog = fitness_cognate(rendered_best, dynamic_idx_set)
    f3 = fitness_consistency(tokens_dict, best_overall_ind)
    f4, n_top = fitness_toponym(tokens_dict, best_overall_ind)
    f5 = fitness_substratum_loss(rendered_best, tokens_dict, best_overall_ind,
                                  dynamic_idx_set)
    emit("Best-overall per-objective verification:")
    emit("  F1 phonotactic        : %.4f" % f1)
    emit("  F2 cognate density    : %.4f  (%d STRICT hits)" % (f2, n_cog))
    emit("  F3 internal cons.     : %.4f" % f3)
    emit("  F4 toponym preservn.  : %.4f  (%d toponym matches)" % (f4, n_top))
    emit("  F5 substratum loss    : %.4f" % f5)
    emit("")

    # =========================================================================
    # Honest assessment
    # =========================================================================
    emit("=" * 80)
    emit("HONEST ASSESSMENT")
    emit("=" * 80)
    convergent_signs = [c for c in convergence if c["agreement"] >= 0.6]
    emit("  Signs with cross-seed agreement >=60%%: %d / %d"
         % (len(convergent_signs), len(sign_list)))
    emit("  Best fitness achieved : %.4f" % best_overall_fit)
    emit("  R79/R99 baseline fit  : %.4f" % fit_r79)
    emit("  All-LOGO baseline fit : %.4f" % fit_logo)
    gain_over_r79 = best_overall_fit - fit_r79
    gain_over_logo = best_overall_fit - fit_logo
    emit("  Gain over R79/R99     : %+.4f (%.1f%%)"
         % (gain_over_r79,
            100 * gain_over_r79 / fit_r79 if fit_r79 > 0 else 0.0))
    emit("  Gain over all-LOGO    : %+.4f (%.1f%%)"
         % (gain_over_logo,
            100 * gain_over_logo / fit_logo if fit_logo > 0 else 0.0))
    emit("")
    emit("  Caveats:")
    emit("    (1) The fitness function is HEURISTIC; high fitness does not")
    emit("        guarantee a correct phonetic reading.")
    emit("    (2) Cross-seed convergence to the same modal value indicates")
    emit("        a stable local optimum, NOT necessarily ground truth.")
    emit("    (3) The Pre-Greek catalog used for F2 is small (~%d items);"
         % len(PRE_GREEK_ETYMA))
    emit("        the GA could overfit to those specific etyma.")
    emit("    (4) Paradigm-pair F3 uses ~%d hand-curated pairs; under-"
         % pp_present)
    emit("        sampled w.r.t. the full corpus.")
    emit("    (5) Improvement over the all-LOGO baseline shows the GA")
    emit("        IS finding non-trivial structure, but the absolute size")
    emit("        of the gain (~%.3f) should be weighed against the rule-"
         % gain_over_logo)
    emit("        of-thumb that fitness < ~0.5 means no genuine anchoring.")
    emit("")

    if best_overall_fit < 0.4:
        emit("  VERDICT: GA fitness < 0.4 -- the multi-objective fitness")
        emit("           cannot anchor the A-only signs robustly with these")
        emit("           features.  R79/R99 distributional approach remains")
        emit("           the best operational baseline.")
    elif best_overall_fit < 0.6:
        emit("  VERDICT: GA fitness in [0.4, 0.6] -- partial anchoring.")
        emit("           Top-5 convergent signs are PLAUSIBLE candidate")
        emit("           readings to follow up, but the absolute fitness")
        emit("           level suggests substantial residual uncertainty.")
    else:
        emit("  VERDICT: GA fitness >= 0.6 -- substantial anchoring.")
        emit("           Top-5 convergent signs warrant inclusion in the")
        emit("           working A-only-sign reading table.")
    emit("")
    emit("=" * 80)
    emit("END R121")
    emit("=" * 80)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines))
    print("Wrote: %s" % OUT, flush=True)


if __name__ == "__main__":
    main()
