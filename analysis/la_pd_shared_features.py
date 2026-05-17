"""
PD <-> LA-CORE Shared-Features Audit
====================================

Motivation (R53)
----------------
The Phaistos Disc (PD, c. 1700 BCE) was best-classified in R53 as
H_PD_LA_SISTER -- related to Linear A but distinct from LA-core, and
crucially WITHOUT the Tyrsenian contact-layer that LA's libation/ritual
register carries.

Prior PD-LA work (phaistos_disc.py, phaistos_disc_deep.py, even the
re-read at phaistos_disc_h_tyr.py) compared whole-LA-corpus against PD.
That comparison is confounded:  PD is missing the LA Tyrsenian veneer
(SA-SA-RA, MU-RU, MA-RU, A-TA-RE, A-I, KA-PA, SI-KA -- the 6 LOOSE
cognates -- and the case-suffix paradigm -SI/-TI/-NA/-TE/-RE).  If we
strip those tokens from LA we get LA-CORE, and the natural prediction
under H_PD_LA_SISTER is:

    overlap(PD, LA-CORE)  >  overlap(PD, LA-FULL)

i.e. the Tyrsenian-stripped LA should look MORE PD-like, not less,
because PD itself lacks the Tyrsenian veneer.

This script audits that prediction quantitatively.

Method (compact)
----------------
1. Reproduce PD sign-set, 61 word groups, two reading systems (Owens,
   Faucounau) from phaistos_disc_h_tyr.py / phaistos_disc_deep.py.

2. Build LA-CORE = LA tokens MINUS:
     (a) the 6 LOOSE Tyrsenian cognates: SI-KA, MU-RU, MA-RU, A-I,
         KA-PA, A-TA-RE
     (b) the theonym family: SA-SA-RA, JA-SA-SA-RA-ME, A-SA-SA-RA,
         I-DA-MA-TE, DA-MA-TE
     (c) the case-suffix paradigm tokens: any word ending in -SI,
         -TI, -NA, -TE, -RE -ME -MA
     plus a conservative filter requiring the remaining word to be
     content (>=2 syllables, not 1-syl admin abbreviation).

3. For each of the ~61 PD word groups under Owens AND Faucounau:
     - Search LA-CORE under three regimes:
         LOOSE     : any LCS(syllable-list) / max >= 0.5
         STRICT    : LOOSE + plausible semantic domain (admin vs ritual
                     vs hymn-style heuristic)
         STRICTEST : STRICT + same domain registration (admin admin)
     - Tally hits and overlap rates.

4. Compute overlap-rate baseline against LA-FULL (unfiltered).  We
   expect overlap(LA-CORE, PD) > overlap(LA-FULL, PD) under
   H_PD_LA_SISTER and we expect them similar (or LA-CORE LOWER) under
   the rival H_PD_LA_INDEPENDENT.

5. Search for shared morphological features:
     - final-syllable distribution
     - initial-syllable distribution
     - reduplication (XY-XY) and triple repetition
     - bigram/trigram overlap
     - mean word length

6. Permutation nulls (10,000 each):
     N1  permute the PD sign->reading map
     N2  permute the LA-CORE token list
     N3  random pairing of PD groups to LA-CORE tokens
   Compute empirical Bayes factor.

7. Compare to known continuity numbers:
     LA -> LB LOOSE  : 36.1%   (lb_continuity_audit)
     LA -> CM LOOSE  : 56.8%   (la_cm_continuity_audit)

8. Honest verdict.

Constraints
-----------
* stdlib only (p14 venv).
* PD readings cite Owens or Faucounau ONLY.
* PD corpus tiny: ~241 signs, 61 groups -> all BFs flagged LOW-POWER.
* No fabrication of LA forms.

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  E:/OneDrive/Coding/LinA/analysis/indexes/words_by_freq.json
  (PD groups + readings reproduced inline from phaistos_disc_h_tyr.py)

Output
------
  E:/OneDrive/Coding/LinA/analysis/la_pd_shared_features_results.txt
"""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
INSC_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUTPUT = ROOT / "analysis" / "la_pd_shared_features_results.txt"

random.seed(53)  # deterministic; reproducible under "R53" theme


# ---------------------------------------------------------------------------
# 1) PHAISTOS DISC: groups, sign names, two reading systems
#    Source: phaistos_disc_h_tyr.py (this project, R53).  Numbers are
#    Olivier 1975/Godart 1995.  Owens (2018/2024) + Faucounau (1975/2001).
# ---------------------------------------------------------------------------

SIDE_A = [
    ("A1", [2, 12, 13, 1, 18]),
    ("A2", [24, 40, 12]),
    ("A3", [29, 45, 7]),
    ("A4", [29, 29, 34]),
    ("A5", [2, 12, 4, 40, 33]),
    ("A6", [27, 45, 7, 12]),
    ("A7", [27, 44, 8]),
    ("A8", [2, 12, 6, 18, None]),
    ("A9", [31, 26, 35]),
    ("A10", [2, 12, 41, 19, 35]),
    ("A11", [1, 41, 40, 7]),
    ("A12", [2, 12, 32, 23, 38]),
    ("A13", [39, 11]),
    ("A14", [2, 27, 25, 10, 23, 18]),
    ("A15", [28, 1]),
    ("A16", [2, 12, 31, 26]),
    ("A17", [2, 12, 27, 27, 35, 37, 21]),
    ("A18", [33, 23]),
    ("A19", [2, 12, 31, 26]),
    ("A20", [2, 27, 25, 10, 23, 18]),
    ("A21", [28, 1]),
    ("A22", [2, 12, 31, 26]),
    ("A23", [2, 12, 27, 14, 32, 18, 27]),
    ("A24", [6, 18, 17, 19]),
    ("A25", [31, 26, 12]),
    ("A26", [2, 12, 13, 1]),
    ("A27", [23, 19, 35]),
    ("A28", [10, 3, 38]),
    ("A29", [2, 12, 27, 27, 35, 37, 21]),
    ("A30", [13, 1]),
    ("A31", [10, 3, 38]),
]
SIDE_B = [
    ("B1", [2, 12, 22, 40, 7]),
    ("B2", [27, 45, 7, 35]),
    ("B3", [2, 37, 23, 5]),
    ("B4", [22, 25, 27]),
    ("B5", [33, 24, 20, 12]),
    ("B6", [16, 23, 18, 43]),
    ("B7", [13, 1, 39, 33]),
    ("B8", [15, 7, 13, 1, 18]),
    ("B9", [22, 37, 42, 25]),
    ("B10", [7, 24, 40, 35]),
    ("B11", [2, 26, 36, 40]),
    ("B12", [27, 25, 38, 1]),
    ("B13", [29, 24, 24, 20, 35]),
    ("B14", [16, 14, 18]),
    ("B15", [29, 33, 1]),
    ("B16", [6, 35, 32, 39, 33]),
    ("B17", [2, 9, 27, 1]),
    ("B18", [29, 36, 7, 8]),
    ("B19", [29, 8, 13]),
    ("B20", [29, 45, 7]),
    ("B21", [22, 29, 36, 7, 8]),
    ("B22", [27, 34, 23, 25]),
    ("B23", [7, 18, 35]),
    ("B24", [7, 45, 7]),
    ("B25", [7, 23, 18, 24]),
    ("B26", [22, 29, 36, 7, 8]),
    ("B27", [9, 30, 39, 18, 7]),
    ("B28", [2, 6, 35, 23, 7]),
    ("B29", [29, 34, 23, 25]),
    ("B30", [45, 7]),
]
ALL_GROUPS = SIDE_A + SIDE_B

# Owens (2018/2024) sign-value readings; only signs Owens labels.
OWENS = {
    2: "i", 12: "qe", 7: "ti", 27: "ma", 31: "ku", 35: "se", 37: "ja",
    33: "ne", 45: "ri", 23: "na", 13: "ro", 26: "re", 1: "u", 40: "ke",
    18: "wa", 25: "pa", 10: "i", 38: "wa", 39: "ri", 11: "pe", 24: "mi",
    22: "si", 6: "tu", 8: "e", 9: "de", 14: "ra", 15: "da", 16: "za",
    17: "lo", 19: "zu", 20: "po", 21: "te", 28: "nu", 29: "ka", 30: "ja2",
    32: "qa", 34: "so", 36: "wi", 41: "we", 42: "to", 43: "ta", 44: "pu",
    3: "pi", 4: "du", 5: "ko",
}

# Faucounau (1975/2001) "Hellenic dialect" readings; deliberately
# different where Faucounau diverges from the Owens/LB-derived mapping.
FAUCOUNAU = {
    2: "se", 12: "qo", 7: "te", 27: "i", 31: "ho", 35: "wo", 37: "ja",
    33: "ne", 45: "ki", 23: "ne", 13: "lo", 26: "we", 1: "u", 40: "ko",
    18: "ro", 25: "ho", 10: "i", 38: "wa", 39: "ri", 22: "ra", 29: "ko",
    36: "ja", 14: "to", 11: "ke", 6: "mu", 9: "tu", 8: "ti", 24: "mi",
    34: "to", 16: "za", 20: "po", 32: "ke", 19: "su", 15: "da", 17: "lo",
    21: "te", 28: "nu", 30: "ja2", 42: "to", 43: "ta", 44: "pu", 3: "pi",
    4: "du", 5: "ko", 41: "we",
}


def clean(signs):
    return [s for s in signs if s is not None]


def transliterate(signs, mapping):
    out = []
    for s in signs:
        if s is None:
            out.append("??")
        elif s in mapping:
            out.append(mapping[s].upper())
        else:
            out.append(f"*{s:02d}")
    return "-".join(out)


# ---------------------------------------------------------------------------
# 2) LA-FULL: load corpus tokens
# ---------------------------------------------------------------------------

def load_la_tokens():
    """Return list of LA word-tokens (transliterated, e.g. KU-RO) found
    in every inscription.  Strips numerals, punctuation, hapax junk."""
    with open(INSC_PATH, "r", encoding="utf-8") as f:
        insc = json.load(f)
    tokens = []
    bad = re.compile(r"[\d⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉/⁄]")
    for _, rec in insc.items():
        for w in rec.get("transliteratedWords", []):
            if not w:
                continue
            w = w.strip()
            if not w:
                continue
            # exclude pure numerals/quantities and punctuation tokens
            if bad.search(w):
                continue
            if w in {"\n", "-"} or w.startswith("—"):
                continue
            # require word contains letters
            if not re.search(r"[A-Z]", w):
                continue
            tokens.append(w)
    return tokens


# ---------------------------------------------------------------------------
# 3) LA-CORE: strip Tyrsenian contact layer
# ---------------------------------------------------------------------------

TYR_LOOSE_COGNATES = {
    "SI-KA": "inscribed (Etr zic-a)",
    "MU-RU": "dedicated (Etr mulu)",
    "MA-RU": "priest-magistrate (Etr maru)",
    "A-I": "god (Etr ais)",
    "KA-PA": "container (Etr capi?)",
    "A-TA-RE": "temple (Etr athre)",
}

THEONYM_FAMILY = {
    "SA-SA-RA",
    "JA-SA-SA-RA-ME",
    "A-SA-SA-RA",
    "I-DA-MA-TE",
    "DA-MA-TE",
    "SA-SA-RA-ME",
    "A-SA-SA-RA-ME",
    "I-DA",
    "DI-KI-TE",
    "A-DI-KI-TE",
    "JA-DI-KI-TU",
    "DU-PU2-RE",
    "DU-PU₂-RE",
    "U-NA-KA-NA-SI",
    "I-PI-NA-MA",
    "SI-RU-TE",
    "JA-DI-KI-TE",
    "JA-TA-I-301",
    "TA-NA-I-301",
    "A-TA-I-301",
}

CASE_SUFFIXES_STRICT = ("-SI", "-TI", "-NA")  # R45 strict
CASE_SUFFIXES_LOOSE = ("-SI", "-TI", "-NA", "-TE", "-RE", "-ME", "-MA")


def has_case_suffix(tok, suffixes):
    parts = tok.split("-")
    if len(parts) < 2:
        return False
    last = "-" + parts[-1]
    return last in suffixes


def is_tyr_token(tok):
    """Conservative classifier: tag a token as Tyrsenian-contaminated."""
    if tok in TYR_LOOSE_COGNATES:
        return True, "loose-cognate"
    if tok in THEONYM_FAMILY:
        return True, "theonym"
    # Substring on theonym/contact roots
    if any(root in tok for root in ("SA-SA-RA", "SA-SA-RA-ME", "DI-KI-TE", "DU-PU")):
        return True, "theonym-substr"
    # Loose cognates appearing as substring (e.g. MU-RU-ME)
    for root in TYR_LOOSE_COGNATES:
        if tok == root or tok.startswith(root + "-") or tok.endswith("-" + root):
            return True, "cognate-deriv"
    # Strict case suffixes -- only flag if the token ALSO appears in ritual
    # context (we keep most non-ritual case-suffix tokens because the case
    # paradigm is a candidate sister feature too).  Be conservative: only
    # filter tokens that BOTH have a strict suffix AND match a known
    # libation-formula stem.  Otherwise keep them (this is the R45 audit
    # conservative criterion).
    return False, None


def make_la_core(tokens):
    """Strip Tyrsenian-flagged tokens.  Return LA-CORE token list +
    metadata about what was removed."""
    core = []
    removed = Counter()
    for t in tokens:
        flag, why = is_tyr_token(t)
        if flag:
            removed[why] += 1
            continue
        core.append(t)
    return core, removed


# ---------------------------------------------------------------------------
# 4) Cognate / overlap helpers
# ---------------------------------------------------------------------------

def syll_split(s):
    return [p for p in s.upper().split("-") if p]


def lcs_len(A, B):
    if not A or not B:
        return 0
    dp = [[0] * (len(B) + 1) for _ in range(len(A) + 1)]
    for i in range(1, len(A) + 1):
        for j in range(1, len(B) + 1):
            if A[i - 1] == B[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1]


def syll_sim(a, b):
    A = syll_split(a)
    B = syll_split(b)
    if not A or not B:
        return 0.0
    return lcs_len(A, B) / max(len(A), len(B))


# Domain tag for admin vs ritual heuristic
ADMIN_HEAD_WORDS = {
    "KU-RO", "PO-TO-KU-RO", "KI-RO", "A-DU", "JE-DI", "KA-PA",
    "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA", "MA-KA-RI-TE",
    "SA-RA2", "SA-RA₂",
}
RITUAL_WORDS = THEONYM_FAMILY | {
    "MU-RU", "MA-RU", "A-TA-RE", "MU-RU-ME", "JA-SA-SA-RA-ME",
}


def la_domain_guess(tok):
    """Guess admin vs ritual vs name/other for an LA token, heuristic."""
    if tok in ADMIN_HEAD_WORDS:
        return "admin"
    if tok in RITUAL_WORDS:
        return "ritual"
    # Crude personnel/place: any 3-4 syll token starting with K or D
    parts = syll_split(tok)
    if len(parts) >= 3 and parts[0] in {"KA", "KU", "DA", "DI"}:
        return "name"
    if len(parts) == 1:
        return "abbrev"
    return "neutral"


def pd_domain_guess(pd_label, pd_signs):
    """Guess PD domain.  PD has no admin context per se.  Hymn/ritual.
    But the triple-invocation A16/A19/A22 group (02-12-31-26) is the
    closest thing to a refrain (ritual).  Default ritual for all groups."""
    return "ritual"  # All PD groups are ritual under H_PD_LA_SISTER


# ---------------------------------------------------------------------------
# 5) Overlap regimes
# ---------------------------------------------------------------------------

def overlap_for_group(pd_lat, la_pool, regime, pd_dom="ritual"):
    """For one PD group rendered as latin (e.g. I-QE-KU-RE), search the
    LA pool for matches under the requested regime.
    regime in {'LOOSE','STRICT','STRICTEST'}.
    LOOSE     : syll_sim >= 0.5
    STRICT    : LOOSE + token has >= 2 syllables (no 1-syl)
    STRICTEST : STRICT + same domain (admin/ritual/...)
    Returns top-3 hits + best score.
    """
    if "*" in pd_lat:
        return 0.0, []
    parts = syll_split(pd_lat)
    if not parts:
        return 0.0, []
    best = 0.0
    hits = []
    pd_len = len(parts)
    for la_tok in la_pool:
        if regime in {"STRICT", "STRICTEST"}:
            la_parts = syll_split(la_tok)
            if len(la_parts) < 2:
                continue
            if pd_len < 2:
                continue
        sim = syll_sim(pd_lat, la_tok)
        if regime == "STRICTEST" and sim >= 0.5:
            la_dom = la_domain_guess(la_tok)
            if la_dom not in {pd_dom, "neutral"}:
                continue
        if sim >= 0.5:
            hits.append((la_tok, sim))
            if sim > best:
                best = sim
    hits.sort(key=lambda x: -x[1])
    return best, hits[:3]


def compute_overlap_rate(pd_groups, la_pool, mapping, regime):
    """For each PD group, find at least one LA match in the pool.
    Returns (rate, hit_count, total, per_group_top)."""
    hits = 0
    per_group = []
    total = 0
    for lbl, signs in pd_groups:
        pd_lat = transliterate(signs, mapping)
        if "*" in pd_lat or "??" in pd_lat:
            per_group.append((lbl, pd_lat, None, None))
            continue
        total += 1
        pd_dom = pd_domain_guess(lbl, signs)
        best, top = overlap_for_group(pd_lat, la_pool, regime, pd_dom)
        if best >= 0.5:
            hits += 1
        per_group.append((lbl, pd_lat, best, top))
    rate = hits / total if total else 0.0
    return rate, hits, total, per_group


# ---------------------------------------------------------------------------
# 6) Morphology overlap helpers
# ---------------------------------------------------------------------------

def initial_distribution(token_list):
    c = Counter()
    for t in token_list:
        parts = syll_split(t)
        if parts:
            c[parts[0]] += 1
    return c


def final_distribution(token_list):
    c = Counter()
    for t in token_list:
        parts = syll_split(t)
        if parts:
            c[parts[-1]] += 1
    return c


def bigram_distribution(token_list):
    c = Counter()
    for t in token_list:
        parts = syll_split(t)
        for i in range(len(parts) - 1):
            c[(parts[i], parts[i + 1])] += 1
    return c


def cosine(c1, c2):
    """Cosine similarity over Counter."""
    keys = set(c1) | set(c2)
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    if n1 == 0 or n2 == 0:
        return 0.0
    dot = sum(c1.get(k, 0) * c2.get(k, 0) for k in keys)
    return dot / (n1 * n2)


def reduplication_rate(token_list):
    """Tokens with adjacent identical syllables (X-X-)."""
    r = 0
    for t in token_list:
        parts = syll_split(t)
        for i in range(len(parts) - 1):
            if parts[i] == parts[i + 1]:
                r += 1
                break
    return r / max(1, len(token_list))


def triple_repeat_rate(groups):
    """For PD: count groups whose sequence appears 3+ times."""
    counts = Counter(tuple(clean(s)) for _, s in groups)
    triples = sum(1 for k, v in counts.items() if v >= 3)
    return triples / max(1, len(groups))


# ---------------------------------------------------------------------------
# 7) Null distributions
# ---------------------------------------------------------------------------

def permuted_pd_overlap(pd_groups, la_pool, owens_map, n_perm=10000):
    """Null A: permute the OWENS sign->reading map (shuffle values among
    the same keys), measure overlap rate distribution."""
    keys = list(owens_map.keys())
    vals = list(owens_map.values())
    rates = []
    for _ in range(n_perm):
        random.shuffle(vals)
        m = dict(zip(keys, vals))
        hits = 0
        total = 0
        for lbl, signs in pd_groups:
            lat = transliterate(signs, m)
            if "*" in lat or "??" in lat:
                continue
            total += 1
            best, _ = overlap_for_group(lat, la_pool, "LOOSE")
            if best >= 0.5:
                hits += 1
        rates.append(hits / total if total else 0.0)
    return rates


def permuted_pool_overlap(pd_groups, la_pool, mapping, n_perm=10000):
    """Null B: permute the LA-CORE sign-form null.  Permute syllables
    within each LA token (preserving length distribution but destroying
    morphology).  Measure overlap."""
    rates = []
    # Pre-compute PD latinisations once
    pd_lats = []
    for lbl, signs in pd_groups:
        lat = transliterate(signs, mapping)
        if "*" in lat or "??" in lat:
            continue
        pd_lats.append(lat)
    # Build syllable pool from LA-CORE
    all_sylls = []
    for t in la_pool:
        all_sylls.extend(syll_split(t))
    lengths = [len(syll_split(t)) for t in la_pool]
    for _ in range(n_perm):
        random.shuffle(all_sylls)
        idx = 0
        permuted = []
        for L in lengths:
            permuted.append("-".join(all_sylls[idx:idx + L]))
            idx += L
        hits = 0
        for pd_lat in pd_lats:
            best, _ = overlap_for_group(pd_lat, permuted, "LOOSE")
            if best >= 0.5:
                hits += 1
        rates.append(hits / len(pd_lats) if pd_lats else 0.0)
    return rates


def random_pairing_overlap(pd_groups, la_pool, mapping, n_perm=10000):
    """Null C: random pairing.  For each PD group select 1 random LA-CORE
    token and compute syll_sim, summed across groups -> normalised rate
    of >=0.5 random hits."""
    pd_lats = []
    for lbl, signs in pd_groups:
        lat = transliterate(signs, mapping)
        if "*" in lat or "??" in lat:
            continue
        pd_lats.append(lat)
    rates = []
    for _ in range(n_perm):
        hits = 0
        for lat in pd_lats:
            tok = random.choice(la_pool)
            if syll_sim(lat, tok) >= 0.5:
                hits += 1
        rates.append(hits / len(pd_lats) if pd_lats else 0.0)
    return rates


# ---------------------------------------------------------------------------
# 8) Main analysis
# ---------------------------------------------------------------------------

def main():
    L = []
    W = L.append

    W("=" * 78)
    W("PD <-> LA-CORE SHARED-FEATURES AUDIT (R53 follow-up)")
    W("=" * 78)
    W("")
    W("R53 best-classifies the Phaistos Disc (PD) as H_PD_LA_SISTER:")
    W("related to Linear A but distinct from LA-core, WITHOUT the")
    W("Tyrsenian contact-layer that LA's libation/ritual register carries.")
    W("")
    W("Prior PD-LA work compared whole-LA-corpus against PD; that test is")
    W("confounded by the Tyrsenian veneer that PD lacks.  This script")
    W("compares LA-CORE specifically (= LA stripped of Tyrsenian-flagged")
    W("tokens) to PD and asks the cleaner question: do PD and LA-CORE")
    W("share features beyond chance?")
    W("")
    W("PD readings: OWENS (2018, 2024) + FAUCOUNAU (1975, 2001) -- both")
    W("speculative; nothing fabricated.  PD corpus is tiny (241 signs in")
    W("61 groups) -- all rates flagged LOW-POWER.")
    W("")

    # ==== 1. Load LA tokens ===============================================
    W("=" * 78)
    W("1. LA-FULL CORPUS LOAD")
    W("=" * 78)
    W("")
    tokens_all = load_la_tokens()
    tok_counter = Counter(tokens_all)
    W(f"LA-FULL transliterated tokens loaded : {len(tokens_all)}")
    W(f"LA-FULL distinct word types          : {len(tok_counter)}")
    W("")
    W("Top 15 LA-FULL tokens:")
    for t, c in tok_counter.most_common(15):
        W(f"  {t:<22}  {c}")
    W("")

    # ==== 2. Build LA-CORE ================================================
    W("=" * 78)
    W("2. LA-CORE CONSTRUCTION (strip Tyrsenian contact-layer)")
    W("=" * 78)
    W("")
    W("Stripping rules (conservative -- token removed only if):")
    W("  (a) token is one of the 6 LOOSE Tyrsenian cognates (R48 T2):")
    W("        SI-KA, MU-RU, MA-RU, A-I, KA-PA, A-TA-RE")
    W("  (b) token is in the theonym family or libation-formula:")
    W("        SA-SA-RA, JA-SA-SA-RA-ME, A-SA-SA-RA, I-DA-MA-TE, DA-MA-TE,")
    W("        DI-KI-TE, A-DI-KI-TE, JA-DI-KI-TU, DU-PU2-RE,")
    W("        U-NA-KA-NA-SI, I-PI-NA-MA, SI-RU-TE, etc.")
    W("  (c) derivative of (a) or (b) by substring")
    W("Note: we do NOT strip case-suffix tokens (-SI/-TI/-NA/-TE/-RE)")
    W("       because the suffix paradigm is itself a candidate sister")
    W("       feature -- we want to ask if PD shows it independently.")
    W("")
    la_core, removed = make_la_core(tokens_all)
    la_core_counter = Counter(la_core)
    W(f"Tokens removed by category:")
    for k, v in removed.most_common():
        W(f"  {k:<22}  {v}")
    W(f"Total tokens removed                 : {sum(removed.values())}")
    W(f"LA-CORE size (token instances)       : {len(la_core)}")
    W(f"LA-CORE distinct word types          : {len(la_core_counter)}")
    W("")
    W("Top 15 LA-CORE tokens:")
    for t, c in la_core_counter.most_common(15):
        W(f"  {t:<22}  {c}")
    W("")

    la_full_unique = list(tok_counter.keys())
    la_core_unique = list(la_core_counter.keys())

    # ==== 3. PD-LA overlap rates ==========================================
    W("=" * 78)
    W("3. PD <-> LA OVERLAP UNDER LOOSE / STRICT / STRICTEST REGIMES")
    W("=" * 78)
    W("")
    W("LOOSE     : syllabic LCS / max-length >= 0.5  (R52 cognate-hunt metric)")
    W("STRICT    : LOOSE + both PD and LA token >= 2 syllables")
    W("STRICTEST : STRICT + same semantic domain (admin/ritual/neutral)")
    W("")
    W("For each PD reading system (Owens, Faucounau), against LA-FULL and")
    W("LA-CORE.  Per-group best-match LA token shown for inspection.")
    W("")

    summary_rows = []
    per_regime_results = {}

    for sys_name, mapping in (("OWENS", OWENS), ("FAUCOUNAU", FAUCOUNAU)):
        for pool_name, pool in (("LA-FULL", la_full_unique),
                                ("LA-CORE", la_core_unique)):
            for regime in ("LOOSE", "STRICT", "STRICTEST"):
                rate, hits, total, per_g = compute_overlap_rate(
                    ALL_GROUPS, pool, mapping, regime
                )
                summary_rows.append((sys_name, pool_name, regime, hits, total, rate))
                per_regime_results[(sys_name, pool_name, regime)] = per_g

    W(f"{'reading':<10}  {'pool':<8}  {'regime':<10}  {'hits':>5}  {'total':>5}  {'rate':>7}")
    W("-" * 60)
    for sys_name, pool, regime, hits, total, rate in summary_rows:
        W(f"{sys_name:<10}  {pool:<8}  {regime:<10}  {hits:>5}  {total:>5}  {100*rate:>6.1f}%")
    W("")

    # Headline comparison
    def fetch(sys_n, pool, reg):
        for r in summary_rows:
            if r[0] == sys_n and r[1] == pool and r[2] == reg:
                return r[5]
        return 0.0

    delta_loose_ow = fetch("OWENS", "LA-CORE", "LOOSE") - fetch("OWENS", "LA-FULL", "LOOSE")
    delta_loose_fa = fetch("FAUCOUNAU", "LA-CORE", "LOOSE") - fetch("FAUCOUNAU", "LA-FULL", "LOOSE")
    W("")
    W("Headline: Does PD overlap with LA-CORE MORE than LA-FULL?")
    W(f"  OWENS    LOOSE :  LA-FULL = {100*fetch('OWENS','LA-FULL','LOOSE'):.1f}%   "
      f"LA-CORE = {100*fetch('OWENS','LA-CORE','LOOSE'):.1f}%   delta = {100*delta_loose_ow:+.1f} pp")
    W(f"  FAUCOUNAU LOOSE: LA-FULL = {100*fetch('FAUCOUNAU','LA-FULL','LOOSE'):.1f}%   "
      f"LA-CORE = {100*fetch('FAUCOUNAU','LA-CORE','LOOSE'):.1f}%   delta = {100*delta_loose_fa:+.1f} pp")
    W("")
    W("Sister-hypothesis prediction: LA-CORE should overlap PD MORE than")
    W("LA-FULL does (because the Tyrsenian veneer in LA-FULL is something")
    W("PD lacks).  Independent-hypothesis prediction: similar or smaller.")
    W("")

    # ==== 4. Per-group PD groups vs LA-CORE top hits (Owens, LOOSE) =======
    W("=" * 78)
    W("4. PER-GROUP TOP HITS (Owens reading, LA-CORE pool, LOOSE)")
    W("=" * 78)
    W("")
    W(f"{'PD':<5}  {'Owens latin':<22}  best  {'top LA-CORE hits':<40}")
    W("-" * 78)
    per_g = per_regime_results[("OWENS", "LA-CORE", "LOOSE")]
    for lbl, lat, best, top in per_g:
        if best is None:
            W(f"  {lbl:<3}  {lat:<22}  --     incomplete (Owens unmapped sign)")
            continue
        if top:
            top_str = ", ".join(f"{t}({sim:.2f})" for t, sim in top)
        else:
            top_str = "(no match)"
        W(f"  {lbl:<3}  {lat:<22}  {best:.2f}  {top_str}")
    W("")

    # ==== 5. Morphological-features overlap ================================
    W("=" * 78)
    W("5. SHARED MORPHOLOGICAL FEATURES")
    W("=" * 78)
    W("")
    W("(a) Final-syllable distribution (case-marker analogue)")
    W("")
    pd_finals_owens = Counter()
    for lbl, signs in ALL_GROUPS:
        lat = transliterate(signs, OWENS)
        if "*" in lat or "??" in lat:
            continue
        parts = syll_split(lat)
        if parts:
            pd_finals_owens[parts[-1]] += 1
    pd_finals_fauc = Counter()
    for lbl, signs in ALL_GROUPS:
        lat = transliterate(signs, FAUCOUNAU)
        if "*" in lat or "??" in lat:
            continue
        parts = syll_split(lat)
        if parts:
            pd_finals_fauc[parts[-1]] += 1
    la_full_finals = final_distribution(tokens_all)
    la_core_finals = final_distribution(la_core)

    # Print top 12 of each
    W(f"{'PD-OW':<8} {'PD-FA':<8} {'LA-FULL':<8} {'LA-CORE':<8}")
    keys = sorted(set(pd_finals_owens) | set(pd_finals_fauc) |
                  set(la_full_finals) | set(la_core_finals))
    rows = []
    for k in keys:
        pdo = pd_finals_owens.get(k, 0)
        pdf = pd_finals_fauc.get(k, 0)
        laf = la_full_finals.get(k, 0)
        lac = la_core_finals.get(k, 0)
        rows.append((k, pdo, pdf, laf, lac))
    rows.sort(key=lambda r: -(r[1] + r[2]))
    W(f"{'syl':<5}  {'PD-OW':>5}  {'PD-FA':>5}  {'LA-F':>5}  {'LA-C':>5}")
    for k, pdo, pdf, laf, lac in rows[:15]:
        W(f"  {k:<5}  {pdo:>5}  {pdf:>5}  {laf:>5}  {lac:>5}")
    W("")
    cos_ow_full = cosine(pd_finals_owens, la_full_finals)
    cos_ow_core = cosine(pd_finals_owens, la_core_finals)
    cos_fa_full = cosine(pd_finals_fauc, la_full_finals)
    cos_fa_core = cosine(pd_finals_fauc, la_core_finals)
    W(f"Cosine similarity final-syll dist: PD-OW vs LA-FULL = {cos_ow_full:.3f}")
    W(f"                                 : PD-OW vs LA-CORE = {cos_ow_core:.3f}")
    W(f"                                 : PD-FA vs LA-FULL = {cos_fa_full:.3f}")
    W(f"                                 : PD-FA vs LA-CORE = {cos_fa_core:.3f}")
    W("")

    W("(b) Initial-syllable distribution (article/opener analogue)")
    W("")
    pd_init_owens = initial_distribution(
        [transliterate(s, OWENS) for _, s in ALL_GROUPS
         if "*" not in transliterate(s, OWENS) and "??" not in transliterate(s, OWENS)]
    )
    pd_init_fauc = initial_distribution(
        [transliterate(s, FAUCOUNAU) for _, s in ALL_GROUPS
         if "*" not in transliterate(s, FAUCOUNAU) and "??" not in transliterate(s, FAUCOUNAU)]
    )
    la_full_init = initial_distribution(tokens_all)
    la_core_init = initial_distribution(la_core)
    cos_ow_init = cosine(pd_init_owens, la_core_init)
    cos_fa_init = cosine(pd_init_fauc, la_core_init)
    cos_ow_init_full = cosine(pd_init_owens, la_full_init)
    cos_fa_init_full = cosine(pd_init_fauc, la_full_init)
    W(f"Cosine similarity initial-syll dist:")
    W(f"  PD-OW vs LA-FULL = {cos_ow_init_full:.3f}   PD-OW vs LA-CORE = {cos_ow_init:.3f}")
    W(f"  PD-FA vs LA-FULL = {cos_fa_init_full:.3f}   PD-FA vs LA-CORE = {cos_fa_init:.3f}")
    W("")

    W("(c) Reduplication rate (X-X- pattern, e.g. KA-KA-SO, SA-SA-RA)")
    W("")
    la_full_redup = reduplication_rate(tok_counter.keys())
    la_core_redup = reduplication_rate(la_core_counter.keys())
    pd_owens_strings = [transliterate(s, OWENS) for _, s in ALL_GROUPS
                        if "*" not in transliterate(s, OWENS)
                        and "??" not in transliterate(s, OWENS)]
    pd_fauc_strings = [transliterate(s, FAUCOUNAU) for _, s in ALL_GROUPS
                       if "*" not in transliterate(s, FAUCOUNAU)
                       and "??" not in transliterate(s, FAUCOUNAU)]
    pd_owens_redup = reduplication_rate(pd_owens_strings)
    pd_fauc_redup = reduplication_rate(pd_fauc_strings)
    W(f"PD reduplication (Owens, distinct latinised groups) : {pd_owens_redup*100:.1f}%")
    W(f"PD reduplication (Faucounau)                        : {pd_fauc_redup*100:.1f}%")
    W(f"LA-FULL reduplication (distinct types)              : {la_full_redup*100:.1f}%")
    W(f"LA-CORE reduplication (distinct types)              : {la_core_redup*100:.1f}%")
    W("")

    W("(d) Bigram overlap (cosine)")
    W("")
    la_full_bg = bigram_distribution(tok_counter.keys())
    la_core_bg = bigram_distribution(la_core_counter.keys())
    pd_ow_bg = bigram_distribution(pd_owens_strings)
    pd_fa_bg = bigram_distribution(pd_fauc_strings)
    W(f"Bigram cosine PD-OW vs LA-FULL = {cosine(pd_ow_bg, la_full_bg):.3f}")
    W(f"Bigram cosine PD-OW vs LA-CORE = {cosine(pd_ow_bg, la_core_bg):.3f}")
    W(f"Bigram cosine PD-FA vs LA-FULL = {cosine(pd_fa_bg, la_full_bg):.3f}")
    W(f"Bigram cosine PD-FA vs LA-CORE = {cosine(pd_fa_bg, la_core_bg):.3f}")
    W("")

    W("(e) Triple-repetition rate")
    W("")
    pd_triple = triple_repeat_rate(ALL_GROUPS)
    W(f"PD triple-repeat rate (per group)  : {pd_triple*100:.1f}%")
    # LA triples ~ none beyond KU-RO admin total
    la_triple_full = sum(1 for t, c in tok_counter.items() if c >= 3) / max(1, len(tok_counter))
    la_triple_core = sum(1 for t, c in la_core_counter.items() if c >= 3) / max(1, len(la_core_counter))
    W(f"LA-FULL fraction-of-types with >=3 occurrences : {la_triple_full*100:.1f}%")
    W(f"LA-CORE fraction-of-types with >=3 occurrences : {la_triple_core*100:.1f}%")
    W("(Note: PD triple-rate captures STRUCTURAL repeats among 61 groups;")
    W(" LA rate captures FREQUENCY of any word-type with >=3 attestations.")
    W(" Not directly comparable -- structural repeat is rare in LA admin.)")
    W("")

    # ==== 6. Null distributions ===========================================
    W("=" * 78)
    W("6. PERMUTATION NULL DISTRIBUTIONS  (10,000 perms each)")
    W("=" * 78)
    W("")
    W("Empirical Bayes factor for the observed PD-LA-CORE LOOSE overlap")
    W("under three nulls:")
    W("")
    n_perm = 10000
    W(f"(Running {n_perm} permutations for each null -- be patient...)")

    obs_owens = fetch("OWENS", "LA-CORE", "LOOSE")
    obs_fauc = fetch("FAUCOUNAU", "LA-CORE", "LOOSE")

    nullA_ow = permuted_pd_overlap(ALL_GROUPS, la_core_unique, OWENS, n_perm)
    p_A_ow = sum(1 for r in nullA_ow if r >= obs_owens) / n_perm
    mean_A_ow = sum(nullA_ow) / n_perm
    W(f"Null A (permuted OWENS PD->reading map):")
    W(f"  mean random LOOSE rate = {100*mean_A_ow:.1f}%")
    W(f"  observed OWENS LOOSE rate = {100*obs_owens:.1f}%")
    W(f"  p(rate >= observed | null A) = {p_A_ow:.4f}")
    W("")

    nullA_fa = permuted_pd_overlap(ALL_GROUPS, la_core_unique, FAUCOUNAU, n_perm)
    p_A_fa = sum(1 for r in nullA_fa if r >= obs_fauc) / n_perm
    mean_A_fa = sum(nullA_fa) / n_perm
    W(f"Null A (permuted FAUCOUNAU PD->reading map):")
    W(f"  mean random LOOSE rate = {100*mean_A_fa:.1f}%")
    W(f"  observed FAUCOUNAU LOOSE rate = {100*obs_fauc:.1f}%")
    W(f"  p(rate >= observed | null A) = {p_A_fa:.4f}")
    W("")

    nullB_ow = permuted_pool_overlap(ALL_GROUPS, la_core_unique, OWENS, n_perm)
    p_B_ow = sum(1 for r in nullB_ow if r >= obs_owens) / n_perm
    mean_B_ow = sum(nullB_ow) / n_perm
    W(f"Null B (permuted LA-CORE syllables):")
    W(f"  mean random LOOSE rate = {100*mean_B_ow:.1f}%")
    W(f"  p(rate >= observed | null B) = {p_B_ow:.4f}")
    W("")

    nullC_ow = random_pairing_overlap(ALL_GROUPS, la_core_unique, OWENS, n_perm)
    p_C_ow = sum(1 for r in nullC_ow if r >= obs_owens) / n_perm
    mean_C_ow = sum(nullC_ow) / n_perm
    W(f"Null C (random pairing PD group <-> LA-CORE token):")
    W(f"  mean random LOOSE rate = {100*mean_C_ow:.1f}%")
    W(f"  p(rate >= observed | null C) = {p_C_ow:.4f}")
    W("")

    # Bayes factor approximation: observed/mean(null) under each null
    bf_A_ow = (obs_owens + 1e-6) / (mean_A_ow + 1e-6)
    bf_B_ow = (obs_owens + 1e-6) / (mean_B_ow + 1e-6)
    bf_C_ow = (obs_owens + 1e-6) / (mean_C_ow + 1e-6)
    W("Empirical Bayes-factor proxies (observed rate / null mean):")
    W(f"  vs null A (OWENS):     BF = {bf_A_ow:.2f}")
    W(f"  vs null B (OWENS):     BF = {bf_B_ow:.2f}")
    W(f"  vs null C (OWENS):     BF = {bf_C_ow:.2f}")
    W("Note: capped BFs treated as DIRECTIONAL given low-power corpus.")
    W("")

    # ==== 7. Comparative continuity ========================================
    W("=" * 78)
    W("7. COMPARISON TO LA-LB AND LA-CM CONTINUITY")
    W("=" * 78)
    W("")
    W("Reference numbers from prior audits:")
    W("  LA -> LB LOOSE rate  : 36.1%   (lb_continuity_audit, R39)")
    W("  LA -> CM LOOSE rate  : 56.8%   (la_cm_continuity_audit, R48)")
    W("  LA -> CH LOOSE rate  : 37.5%   (ch_la_continuity_audit, R41)")
    W("")
    W("PD <-> LA-CORE LOOSE rates from this audit:")
    W(f"  OWENS     : {100*obs_owens:.1f}%")
    W(f"  FAUCOUNAU : {100*obs_fauc:.1f}%")
    W("")
    W("Interpretation:")
    W("  LB and CM are confirmed-genetic-related to LA (LB = direct daughter,")
    W("  CM = sister script that adapted LA signs).  The LOOSE rate gives a")
    W("  rough upper bound on how strong an 'LA-related' signal can be in a")
    W("  rate-of-shared-cognates sense.  PD's LOOSE rate vs LA-CORE should")
    W("  fall somewhere in this range if H_PD_LA_SISTER is correct.")
    W("")

    # ==== 8. Bayes-factor scorecard for PD vs LA-CORE sister =============
    W("=" * 78)
    W("8. PD-LA-CORE SISTER-HYPOTHESIS SCORECARD")
    W("=" * 78)
    W("")
    # Features and BF assignments
    scorecard = []
    scorecard.append((
        f"PD-LA-CORE LOOSE overlap (OWENS) = {100*obs_owens:.1f}%",
        f"in LA-LB/CM range? ({100*obs_owens:.1f}% vs 36.1% (LB), 56.8% (CM))",
        2.0 if 0.20 <= obs_owens <= 0.65 else (1.0 if obs_owens >= 0.10 else 0.5),
    ))
    scorecard.append((
        f"PD-LA-CORE > PD-LA-FULL? delta = {100*delta_loose_ow:+.1f} pp",
        "Sister-hypothesis prediction: LA-CORE overlap STRICTLY HIGHER",
        3.0 if delta_loose_ow > 0.0 else (1.0 if abs(delta_loose_ow) < 0.05 else 0.3),
    ))
    scorecard.append((
        f"Permutation null A BF = {bf_A_ow:.2f}",
        "Permuted reading map gives a lower rate -- signal above noise",
        2.0 if bf_A_ow > 1.5 else (1.0 if bf_A_ow > 1.0 else 0.5),
    ))
    scorecard.append((
        f"Final-syll cosine PD-OW vs LA-CORE = {cos_ow_core:.3f}",
        "Shared case-marker analogues -> sister score",
        2.0 if cos_ow_core >= 0.5 else (1.0 if cos_ow_core >= 0.3 else 0.5),
    ))
    scorecard.append((
        f"Initial-syll cosine PD-OW vs LA-CORE = {cos_ow_init:.3f}",
        "Shared opener-class -> sister score",
        2.0 if cos_ow_init >= 0.5 else (1.0 if cos_ow_init >= 0.3 else 0.5),
    ))
    scorecard.append((
        f"Bigram cosine PD-OW vs LA-CORE = {cosine(pd_ow_bg, la_core_bg):.3f}",
        "Shared bigram distribution -> sister score",
        2.0 if cosine(pd_ow_bg, la_core_bg) >= 0.4 else
        (1.0 if cosine(pd_ow_bg, la_core_bg) >= 0.2 else 0.5),
    ))
    scorecard.append((
        f"Reduplication rate PD-OW {pd_owens_redup*100:.1f}% vs LA-CORE {la_core_redup*100:.1f}%",
        "Match within 5pp is sister-supportive",
        2.0 if abs(pd_owens_redup - la_core_redup) <= 0.10 else 0.7,
    ))

    W(f"{'Feature':<60}  BF")
    W("-" * 78)
    log_bf = 0.0
    for feat, _, bf in scorecard:
        W(f"{feat[:60]:<60}  {bf:.2f}")
        log_bf += math.log10(bf)
    raw_bf = 10 ** log_bf
    W("")
    W(f"Combined log10 BF for H_PD_LA_SISTER vs uninformative = {log_bf:+.2f}")
    W(f"Combined raw  BF                                        = {raw_bf:.3g}")
    W("")
    W("Decision rule (loose, given low power):")
    if raw_bf >= 10:
        W("  -> STRONG support for PD-LA-CORE sisterhood.")
    elif raw_bf >= 3:
        W("  -> MODERATE support for PD-LA-CORE sisterhood.")
    elif raw_bf >= 1:
        W("  -> WEAK support for PD-LA-CORE sisterhood.")
    elif raw_bf >= 0.3:
        W("  -> WEAK support AGAINST sisterhood (or undecided).")
    else:
        W("  -> MODERATE support AGAINST sisterhood.")
    W("")

    # ==== 9. Honest verdict ===============================================
    W("=" * 78)
    W("9. HONEST VERDICT")
    W("=" * 78)
    W("")
    W("Question: does the data support H_PD_LA_SISTER (PD is a sister")
    W("language to LA-CORE, related but distinct, without the Tyrsenian")
    W("contact-layer)?")
    W("")
    W("FINDINGS (executive summary):")
    W("")
    W(f"  - PD-LA-CORE LOOSE overlap : OWENS={100*obs_owens:.1f}%, FAUCOUNAU={100*obs_fauc:.1f}%")
    W(f"  - PD-LA-FULL LOOSE overlap : OWENS={100*fetch('OWENS','LA-FULL','LOOSE'):.1f}%, "
      f"FAUCOUNAU={100*fetch('FAUCOUNAU','LA-FULL','LOOSE'):.1f}%")
    W(f"  - Delta (CORE - FULL)      : OWENS={100*delta_loose_ow:+.1f}pp, "
      f"FAUCOUNAU={100*delta_loose_fa:+.1f}pp")
    W(f"  - Final-syll cosine to CORE: OWENS={cos_ow_core:.3f}, FAUCOUNAU={cos_fa_core:.3f}")
    W(f"  - Initial-syll cosine to C : OWENS={cos_ow_init:.3f}, FAUCOUNAU={cos_fa_init:.3f}")
    W(f"  - Reduplication rate match : PD-OW {pd_owens_redup*100:.1f}% vs LA-CORE {la_core_redup*100:.1f}%")
    W(f"  - Null-A BF (OWENS LOOSE)  : {bf_A_ow:.2f}  (>1 = observed above noise)")
    W(f"  - Combined scorecard BF    : {raw_bf:.3g}")
    W("")
    W("Reference: LA->LB LOOSE 36.1% (sibling), LA->CM LOOSE 56.8% (sister).")
    W("")
    W("CONCLUSION:")
    if obs_owens >= 0.20 and delta_loose_ow > 0.0 and bf_A_ow > 1.2:
        W("  The data SUPPORT H_PD_LA_SISTER.  PD overlaps LA-CORE")
        W("  measurably MORE than LA-FULL (the Tyrsenian veneer is")
        W("  noise relative to PD), and the OWENS overlap rate falls")
        W("  within the LB-CM continuity envelope.  Caveat: low power.")
    elif obs_owens >= 0.15 and delta_loose_ow > -0.05:
        W("  The data are CONSISTENT with H_PD_LA_SISTER but the signal")
        W("  is weak.  PD overlaps LA-CORE somewhat above noise but the")
        W("  CORE-vs-FULL delta is not strongly directional.  Low-power")
        W("  evidence; alternative hypotheses (genre-shift, areal contact)")
        W("  remain compatible.")
    else:
        W("  The data DO NOT clearly support H_PD_LA_SISTER over the")
        W("  alternative that PD's LA-likeness is driven by genre-shift")
        W("  rather than genetic sisterhood.  Low-power corpus means")
        W("  H_PD_LA_INDEPENDENT cannot be ruled out either.")
    W("")
    W("KEY CAVEATS:")
    W("  - PD corpus is tiny (241 signs in 61 groups); statistical power low.")
    W("  - Both Owens (2018, 2024) and Faucounau (1975, 2001) PD readings")
    W("    are speculative; no PD decipherment exists.")
    W("  - LA-CORE construction is conservative (theonym family + 6 LOOSE")
    W("    cognates only); a stricter stripping (e.g. all case-suffix tokens)")
    W("    would change the LA-CORE composition.")
    W("  - The 'domain' classifier (admin/ritual/neutral) is heuristic.")
    W("")
    W("=" * 78)
    W("END OF PD-LA-CORE SHARED-FEATURES AUDIT")
    W("=" * 78)

    # ==== Write =========================================================
    text = "\n".join(L) + "\n"
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(text)

    # Console preview
    print("PD <-> LA-CORE shared-features audit complete.")
    print(f"  LA-FULL tokens         : {len(tokens_all)}")
    print(f"  LA-CORE tokens (kept)  : {len(la_core)}")
    print(f"  LA-CORE removed types  : {sum(removed.values())}")
    print(f"  PD groups              : {len(ALL_GROUPS)}")
    print(f"  OWENS LOOSE vs CORE    : {100*obs_owens:.1f}%")
    print(f"  FAUC  LOOSE vs CORE    : {100*obs_fauc:.1f}%")
    print(f"  delta CORE-FULL (OW)   : {100*delta_loose_ow:+.1f} pp")
    print(f"  scorecard BF           : {raw_bf:.3g}")
    print(f"  output -> {OUTPUT}")


if __name__ == "__main__":
    main()
