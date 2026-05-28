"""
R418 -- PHONOTACTIC CONSTRAINT GRAMMAR OF LINEAR A
==================================================

NEW HIGH-POWER METHOD.  Extract the actual ADMITTED-vs-FORBIDDEN within-token
sign-bigram inventory of Linear A -- the phonotactic constraint grammar -- with
NO phonetic readings, no vocabulary, no glosses.

WHY THIS GOES BEYOND R411 (entropy typology)
--------------------------------------------
R411 typed LinA as ISOLATING-LEANING with light affixation from sequence
ENTROPY.  But entropy is an aggregate scalar: a stream can have moderate
redundancy either because some adjacencies are slightly preferred OR because
some adjacencies are categorically BANNED while the rest combine ~freely.
Those are different grammars.  This round resolves them by extracting the
DISCRETE combinatorial grammar:

  * ADMITTED bigrams   : ordered sign-pairs that DO occur (count >= 1).
  * STRUCTURAL GAPS    : ordered sign-pairs that DO NOT occur (count 0) even
    though, under a free-combination (independence) null, they SHOULD have
    occurred a non-trivial number of times (expected >= threshold).  These are
    the "forbidden adjacencies" -- the structured holes that distinguish a
    natural-language phonotactics from a free code.

A NATURAL LANGUAGE has many high-expected structural gaps (phonotactic
constraints carve out forbidden adjacencies); a RANDOM / free code does not
(every high-expected pair tends to show up).  The decisive test (Sec. 6) is
NOT against an absolute number but against a WITHIN-DATA shuffled null that
preserves the exact unigram frequencies and randomises only the ORDER: if the
observed structural-gap rate sits ABOVE the shuffled-null band, LinA has more
forbidden adjacencies than its own letter frequencies alone force -> a genuine
combinatorial (phonotactic) grammar.

(This is the R416 within-data-baseline discipline: never read a raw gap count
as "structure"; always compare to a frequency-matched order-randomised null,
because rare signs trivially fail to meet some neighbours by chance.)

METHOD
------
1. Load LinA (R411/R340 loader idiom); keep TOKENs (syllabograms only --
   numerals, fractions, logograms, separators dropped).  Split each token into
   signs (hyphen parts).
2. Build the full ordered SIGN x SIGN within-token adjacency matrix
   (collections.Counter; stdlib only; NO numpy).
3. ADMITTED vs FORBIDDEN classification with an independence-expected
   threshold; report the structural-gap rate.
4. POSITION-conditioned phonotactics (initial / medial / final adjacencies).
5. VOWEL / CONSONANT-class structure using the agreed AB sign values
   (la_core_phonotactic_signature.SYLLABLE_MAP).  Vowel-harmony test:
   does an a-vowel sign preferentially precede another a-vowel sign, etc.?
   Tested against the SAME shuffled null (do NOT claim harmony unless it
   beats the null).
6. NATURAL-LANGUAGE TEST: shuffled-bigram null (preserve unigram freqs,
   randomise order, 1000x).  Report the null band for the structural-gap rate
   (and the vowel-harmony statistic) and where the observed value falls.
7. Verdict + bottom line.

Output : analysis/r418_phonotactic_bigram_grammar_results.txt
Stdlib only (math, collections, json, random, statistics).  Python 3.14.
"""

from __future__ import annotations

import io
import json
import math
import random
import re
import statistics
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

random.seed(418)

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r418_phonotactic_bigram_grammar_results.txt"

N_SHUFFLE = 1000          # within-data null replicates
EXP_THRESHOLD = 3.0       # a zero-observed pair is a STRUCTURAL GAP if its
                          # independence-expected count >= this

# ============================================================================
# 0. OUTPUT BUFFER
# ============================================================================
_LINES: list[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)
    print(s)


# ============================================================================
# 1. TOKEN CLASSIFICATION  (R411 / R340 logic, verbatim semantics)
# ============================================================================
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S",
}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")

TOKEN_WHITELIST_WITH_ASTERISK = {
    "A-TA-I-*301-WA-JA",
    "TA-NA-I-*301-U-TI-NU",
    "A-NA-TI-*301-WA-JA",
    "*301-WA",
    "*28B-NU-MA-RE",
}


def is_linA_number_char(s: str) -> bool:
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s: str) -> bool:
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith("*"):
        return True
    if "+" in s:
        return True
    if re.search(r"\*\d", s):
        return True
    if "AROM" in s and "-" in s:
        return True
    return False


def looks_like_token(s: str) -> bool:
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def classify_entry(s: str) -> str:
    if s in SEP_CHARS:
        return "SEP"
    if not s.strip() or s == "None":
        return "SEP"
    if re_int.fullmatch(s):
        return "INT"
    if re_frac_only.fullmatch(s):
        return "FRAC"
    if s.startswith("≈"):
        return "FRAC"
    if is_linA_number_char(s):
        return "INT"
    if is_logogram(s):
        return "LOGO"
    if looks_like_token(s):
        return "TOKEN"
    return "OTHER"


def token_to_signs(tok: str) -> list[str]:
    """Split a TOKEN into syllabogram signs (hyphen parts)."""
    return tok.split("-")


def load_lina_tokens() -> tuple[list[list[str]], int]:
    """Return (list_of_token_sign_lists, n_records).  One element per TOKEN
    occurrence; logograms / numerals / fractions / separators dropped."""
    with open(INSCR_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    token_streams: list[list[str]] = []
    n_records = 0
    for _tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        n_records += 1
        tw = rec.get("transliteratedWords") or []
        for word in tw:
            s = str(word).strip()
            if not s:
                continue
            if classify_entry(s) == "TOKEN":
                token_streams.append(token_to_signs(s))
    return token_streams, n_records


# ============================================================================
# 2. AGREED AB SIGN VALUES  (verbatim from la_core_phonotactic_signature.py)
#    Used ONLY for the vowel / consonant-class structure (Sec. 5).  Signs
#    without an agreed value (e.g. *301) are simply UNCLASSIFIED there; the
#    bigram-grammar sections (1-4, 6) are value-AGNOSTIC.
# ============================================================================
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


def _norm_sign(s: str) -> str:
    """Normalise subscript digits so SYLLABLE_MAP keys match (PA2 etc.)."""
    return s.replace("₂", "2").replace("₃", "3")


def sign_vowel(s: str) -> str | None:
    cv = SYLLABLE_MAP.get(_norm_sign(s))
    if cv is None:
        return None
    v = cv[1]
    if v == "au":          # diphthong sign AU -> count under 'a' bucket head
        return "a"
    return v or None       # pure-vowel signs A/E/.. have empty consonant, vowel set


def sign_consonant(s: str) -> str | None:
    cv = SYLLABLE_MAP.get(_norm_sign(s))
    if cv is None:
        return None
    return cv[0] or None   # None for pure vowel signs (no onset consonant)


# ============================================================================
# 3. BIGRAM EXTRACTION
# ============================================================================
def within_token_bigrams(token_streams: list[list[str]]) -> list[tuple[str, str]]:
    """Flat list of ALL ordered within-token adjacent sign pairs."""
    out: list[tuple[str, str]] = []
    for signs in token_streams:
        for a, b in zip(signs[:-1], signs[1:]):
            out.append((a, b))
    return out


def position_bigrams(token_streams: list[list[str]]):
    """Bucket within-token bigrams by position class:
       INITIAL : the first adjacency (signs[0] -> signs[1]) of a token
       FINAL   : the last  adjacency (signs[-2] -> signs[-1]) of a token
       MEDIAL  : every other interior adjacency
    A length-2 token's single adjacency is BOTH initial and final; we count it
    in both buckets (it is the only adjacency, so it defines both edges)."""
    init: Counter = Counter()
    med: Counter = Counter()
    fin: Counter = Counter()
    for signs in token_streams:
        m = len(signs)
        if m < 2:
            continue
        pairs = list(zip(signs[:-1], signs[1:]))
        for idx, pr in enumerate(pairs):
            is_first = (idx == 0)
            is_last = (idx == len(pairs) - 1)
            if is_first:
                init[pr] += 1
            if is_last:
                fin[pr] += 1
            if not is_first and not is_last:
                med[pr] += 1
    return init, med, fin


# ============================================================================
# 4. STRUCTURAL-GAP CORE
# ============================================================================
def structural_gaps(unigrams: Counter, observed: Counter, n_pairs: int,
                    threshold: float, allow_self: bool = True):
    """Return (gap_pairs, n_highexp, n_gap, expected_of_pair).

    expected count under independence for ordered pair (a,b):
        E[(a,b)] = p(a) * p(b) * n_pairs
    where p(.) are the unigram probabilities ESTIMATED FROM THE BIGRAM SLOTS
    (i.e. over the same population of adjacency positions).  A pair is:
       * HIGH-EXPECTED if E >= threshold,
       * a STRUCTURAL GAP if HIGH-EXPECTED and observed count == 0.
    allow_self controls whether (a,a) self-pairs are eligible (kept True: a
    repeated sign IS a legal adjacency a priori, so its absence is meaningful).
    """
    total = sum(unigrams.values())
    if total == 0:
        return [], 0, 0, {}
    p = {s: c / total for s, c in unigrams.items()}
    signs = list(unigrams.keys())
    gap_pairs = []
    n_highexp = 0
    n_gap = 0
    exp_of = {}
    for a in signs:
        pa = p[a]
        for b in signs:
            if not allow_self and a == b:
                continue
            e = pa * p[b] * n_pairs
            if e >= threshold:
                n_highexp += 1
                if observed.get((a, b), 0) == 0:
                    n_gap += 1
                    gap_pairs.append((a, b, e))
                    exp_of[(a, b)] = e
    gap_pairs.sort(key=lambda t: t[2], reverse=True)
    return gap_pairs, n_highexp, n_gap, exp_of


def gap_rate_from_stream(bigram_stream: list[tuple[str, str]],
                         unigrams: Counter, threshold: float) -> float:
    """Structural-gap RATE = n_gap / n_highexp for a given bigram multiset,
    using the FIXED unigram distribution `unigrams` to define expectations and
    the HIGH-EXPECTED reference set (so observed and null share one denominator
    and one candidate pool)."""
    observed = Counter(bigram_stream)
    n_pairs = len(bigram_stream)
    total = sum(unigrams.values())
    if total == 0 or n_pairs == 0:
        return 0.0
    p = {s: c / total for s, c in unigrams.items()}
    signs = list(unigrams.keys())
    n_high = 0
    n_gap = 0
    for a in signs:
        pa = p[a]
        for b in signs:
            e = pa * p[b] * n_pairs
            if e >= threshold:
                n_high += 1
                if observed.get((a, b), 0) == 0:
                    n_gap += 1
    return n_gap / n_high if n_high else 0.0


# ============================================================================
# 5. SHUFFLED NULL  (preserve unigram freqs over adjacency slots; randomise
#    ORDER).  We draw a fresh bigram multiset by permuting the multiset of
#    LEFT slots independently of the multiset of RIGHT slots is NOT correct
#    (that breaks the marginal coupling).  Correct construction: take the flat
#    sign-occurrence multiset that fills the adjacency slots and randomly
#    re-pair them.  We approximate the order-randomised null by SHUFFLING the
#    concatenated within-token sign stream and re-cutting tokens of the SAME
#    length structure -- this preserves both the unigram frequencies AND the
#    number of adjacency slots per token, destroying only WHICH sign sits next
#    to WHICH.  That is the cleanest "same letters, random order" null.
# ============================================================================
def shuffled_gap_rates(token_streams: list[list[str]], unigrams: Counter,
                       threshold: float, n_rep: int):
    """For each replicate: pool ALL signs that participate in >=2-sign tokens,
    shuffle, re-deal back into tokens preserving each token's length, recompute
    the within-token bigram multiset, and measure its structural-gap rate
    against the SAME unigram-derived high-expected reference.  Returns the list
    of gap rates (length n_rep)."""
    # only tokens with >=2 signs contribute adjacency slots
    lens = [len(t) for t in token_streams if len(t) >= 2]
    pool: list[str] = [s for t in token_streams if len(t) >= 2 for s in t]
    rates: list[float] = []
    for _ in range(n_rep):
        random.shuffle(pool)
        # re-deal into same-length tokens
        bg: list[tuple[str, str]] = []
        i = 0
        for L in lens:
            chunk = pool[i:i + L]
            i += L
            for a, b in zip(chunk[:-1], chunk[1:]):
                bg.append((a, b))
        rates.append(gap_rate_from_stream(bg, unigrams, threshold))
    return rates


# ============================================================================
# 6. VOWEL-HARMONY STATISTIC (+ shuffled null)
# ============================================================================
def vowel_harmony_rate(bigram_stream: list[tuple[str, str]]) -> tuple[float, int]:
    """Among within-token adjacencies where BOTH signs have an agreed vowel,
    fraction where the two vowels MATCH (a-a, e-e, ...).  Returns (rate, n)."""
    same = 0
    n = 0
    for a, b in bigram_stream:
        va, vb = sign_vowel(a), sign_vowel(b)
        if va is None or vb is None:
            continue
        n += 1
        if va == vb:
            same += 1
    return (same / n if n else 0.0), n


def shuffled_vowel_harmony(token_streams: list[list[str]], n_rep: int):
    """Same order-randomised null as gaps, measuring the vowel-match rate."""
    lens = [len(t) for t in token_streams if len(t) >= 2]
    pool: list[str] = [s for t in token_streams if len(t) >= 2 for s in t]
    rates: list[float] = []
    for _ in range(n_rep):
        random.shuffle(pool)
        bg: list[tuple[str, str]] = []
        i = 0
        for L in lens:
            chunk = pool[i:i + L]
            i += L
            for a, b in zip(chunk[:-1], chunk[1:]):
                bg.append((a, b))
        r, _n = vowel_harmony_rate(bg)
        rates.append(r)
    return rates


def consonant_cooccurrence(bigram_stream: list[tuple[str, str]]):
    """Ordered consonant-class -> consonant-class adjacency counts (onsets;
    pure-vowel signs excluded as they have no onset C).  Returns a Counter
    keyed by (c1, c2)."""
    cc: Counter = Counter()
    for a, b in bigram_stream:
        ca, cb = sign_consonant(a), sign_consonant(b)
        if ca is None or cb is None:
            continue
        cc[(ca, cb)] += 1
    return cc


# ============================================================================
# 7. PERCENTILE HELPERS
# ============================================================================
def pct(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    if q <= 0:
        return sorted_vals[0]
    if q >= 100:
        return sorted_vals[-1]
    pos = (len(sorted_vals) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def empirical_p_high(observed: float, null_vals: list[float]) -> float:
    """One-sided p that null >= observed (i.e. observed is in the UPPER tail).
    Add-one smoothing."""
    ge = sum(1 for v in null_vals if v >= observed)
    return (ge + 1) / (len(null_vals) + 1)


def empirical_p_low(observed: float, null_vals: list[float]) -> float:
    le = sum(1 for v in null_vals if v <= observed)
    return (le + 1) / (len(null_vals) + 1)


def z_vs_null(observed: float, null_vals: list[float]) -> float:
    mu = statistics.fmean(null_vals)
    sd = statistics.pstdev(null_vals)
    return (observed - mu) / sd if sd > 0 else float("inf")


# ============================================================================
# 8. MAIN
# ============================================================================
def main() -> None:
    token_streams, n_records = load_lina_tokens()

    # restrict the adjacency analysis to tokens with >=2 signs
    multi = [t for t in token_streams if len(t) >= 2]

    sign_stream = [s for t in token_streams for s in t]
    inventory = sorted(set(sign_stream))
    inv_size = len(inventory)

    bigram_stream = within_token_bigrams(token_streams)
    observed = Counter(bigram_stream)
    n_pairs = len(bigram_stream)

    # unigram distribution OVER ADJACENCY SLOTS (the population the
    # independence model must match): every sign occurrence inside a >=2-sign
    # token fills one or two adjacency slots; we use the within-token sign
    # occurrences as the unigram base so E sums are commensurate with n_pairs.
    slot_unigrams = Counter(s for t in multi for s in t)

    w("=" * 78)
    w("R418 -- PHONOTACTIC CONSTRAINT GRAMMAR OF LINEAR A")
    w("=" * 78)
    w("")
    w("Method: extract the ADMITTED-vs-FORBIDDEN within-token sign-bigram")
    w("inventory (the discrete combinatorial / phonotactic grammar) with no")
    w("phonetic values, no vocabulary, no glosses.  A natural language has")
    w("STRUCTURED GAPS -- adjacencies that SHOULD occur under free combination")
    w("but are categorically absent; a free code does not.  The decisive test")
    w("is a WITHIN-DATA shuffled null (same unigram freqs, randomised order):")
    w("does LinA have MORE high-expected structural gaps than its own letter")
    w("frequencies force?  (R416 baseline discipline.)  Stdlib only.")
    w("")
    w("-" * 78)
    w("0. CORPUS BASIS")
    w("-" * 78)
    w(f"  inscriptions.json records              : {n_records}")
    w(f"  TOKEN occurrences (syllabic words)     : {len(token_streams)}")
    w(f"  ... of which >=2 signs (have bigrams)  : {len(multi)}")
    w(f"  distinct signs (LinA inventory)        : {inv_size}")
    w(f"  ordered SIGN x SIGN matrix cells       : {inv_size * inv_size}")
    w(f"  within-token adjacency tokens (bigram occ) : {n_pairs}")
    w(f"  DISTINCT within-token bigram types     : {len(observed)}")
    w(f"  expected-count threshold for 'high-exp': E >= {EXP_THRESHOLD}")
    w(f"  shuffled-null replicates               : {N_SHUFFLE}")
    w("")

    # ------------------------------------------------------------------
    # 1. ADMITTED INVENTORY
    # ------------------------------------------------------------------
    w("-" * 78)
    w("1. ADMITTED BIGRAM INVENTORY  (count >= 1)")
    w("-" * 78)
    w(f"  observed (admitted) ordered bigram TYPES : {len(observed)}")
    w(f"  of {inv_size}x{inv_size} = {inv_size*inv_size} possible ordered cells "
      f"=> matrix fill = {100*len(observed)/(inv_size*inv_size):.1f}%")
    hapax_bg = sum(1 for c in observed.values() if c == 1)
    w(f"  bigram types seen exactly once (hapax)   : {hapax_bg} "
      f"({100*hapax_bg/len(observed):.1f}% of observed types)")
    w("")
    w("  Top 25 ADMITTED bigrams by frequency:")
    w(f"    {'bigram':<12s}{'count':>7s}")
    for (a, b), c in observed.most_common(25):
        w(f"    {a + '-' + b:<12s}{c:>7d}")
    w("")

    # ------------------------------------------------------------------
    # 2. STRUCTURAL GAPS (forbidden high-expected pairs)
    # ------------------------------------------------------------------
    gap_pairs, n_highexp, n_gap, _exp = structural_gaps(
        slot_unigrams, observed, n_pairs, EXP_THRESHOLD, allow_self=True)
    gap_rate = n_gap / n_highexp if n_highexp else 0.0

    w("-" * 78)
    w("2. STRUCTURAL GAPS  (FORBIDDEN: high-expected, ZERO observed)")
    w("-" * 78)
    w("  A structural gap = ordered pair (a,b) with observed count 0 whose")
    w("  independence-expected count  E = p(a)*p(b)*N_pairs  is >= "
      f"{EXP_THRESHOLD}.")
    w("  These are pairs that SHOULD recur if signs combined freely but DON'T.")
    w("")
    w(f"  HIGH-EXPECTED ordered pairs (E >= {EXP_THRESHOLD})   : {n_highexp}")
    w(f"  ... of which are STRUCTURAL GAPS (0 obs)   : {n_gap}")
    w(f"  STRUCTURAL-GAP RATE                        : {gap_rate:.4f} "
      f"({100*gap_rate:.1f}% of high-expected pairs are forbidden)")
    w("")
    w("  Top 20 FORBIDDEN high-expected sign-pairs (highest expected, 0 seen):")
    w(f"    {'forbidden':<12s}{'E[count]':>10s}   {'note'}")
    for a, b, e in gap_pairs[:20]:
        note = "self-pair" if a == b else ""
        w(f"    {a + '-' + b:<12s}{e:>10.2f}   {note}")
    w("")

    # ------------------------------------------------------------------
    # 3. POSITION-CONDITIONED PHONOTACTICS
    # ------------------------------------------------------------------
    init, med, fin = position_bigrams(token_streams)
    w("-" * 78)
    w("3. POSITION-CONDITIONED PHONOTACTICS")
    w("-" * 78)
    w("  Within-token adjacencies bucketed by position of the adjacency:")
    w("    INITIAL = token's first  adjacency (sign1->sign2)")
    w("    MEDIAL  = interior adjacencies")
    w("    FINAL   = token's last   adjacency (signN-1->signN)")
    w("  (A 2-sign token's single adjacency is both initial and final.)")
    w("")
    w(f"  INITIAL: {sum(init.values()):>5d} occ, {len(init):>4d} distinct types")
    w(f"  MEDIAL : {sum(med.values()):>5d} occ, {len(med):>4d} distinct types")
    w(f"  FINAL  : {sum(fin.values()):>5d} occ, {len(fin):>4d} distinct types")
    w("")
    # pairs admitted in one position but absent in another (position-specific)
    init_set, med_set, fin_set = set(init), set(med), set(fin)
    only_init = init_set - med_set - fin_set
    only_fin = fin_set - med_set - init_set
    w(f"  bigrams attested ONLY token-initially (never medial/final): "
      f"{len(only_init)}")
    w(f"  bigrams attested ONLY token-finally   (never medial/initial): "
      f"{len(only_fin)}")
    w("  -> position-specific admission = a positional phonotactic constraint")
    w("     (an adjacency legal at one token edge but not the other).")
    w("")
    w("  Top 10 INITIAL-position bigrams:")
    for (a, b), c in init.most_common(10):
        w(f"    {a + '-' + b:<12s}{c:>6d}")
    w("")
    w("  Top 10 FINAL-position bigrams:")
    for (a, b), c in fin.most_common(10):
        w(f"    {a + '-' + b:<12s}{c:>6d}")
    w("")

    # ------------------------------------------------------------------
    # 4. NATURAL-LANGUAGE TEST: gap rate vs shuffled null
    # ------------------------------------------------------------------
    w("-" * 78)
    w("4. NATURAL-LANGUAGE TEST -- structural-gap rate vs SHUFFLED NULL")
    w("-" * 78)
    w("  Null: pool all signs in >=2-sign tokens, SHUFFLE, re-deal into tokens")
    w("  of the SAME lengths, recompute within-token bigrams, measure the gap")
    w("  rate against the SAME high-expected reference set.  This preserves the")
    w("  exact unigram frequencies and the per-token slot counts; it destroys")
    w("  only WHICH sign sits next to WHICH.  If LinA's observed gap rate sits")
    w("  ABOVE the null band, LinA forbids MORE adjacencies than its letter")
    w("  frequencies alone force -> a genuine combinatorial phonotactic grammar.")
    w("")
    null_rates = shuffled_gap_rates(multi, slot_unigrams, EXP_THRESHOLD, N_SHUFFLE)
    null_sorted = sorted(null_rates)
    nmu = statistics.fmean(null_rates)
    nsd = statistics.pstdev(null_rates)
    lo95 = pct(null_sorted, 2.5)
    hi95 = pct(null_sorted, 97.5)
    p_hi = empirical_p_high(gap_rate, null_rates)
    z = z_vs_null(gap_rate, null_rates)
    w(f"  observed structural-gap rate          : {gap_rate:.4f}")
    w(f"  shuffled-null mean +- sd              : {nmu:.4f} +- {nsd:.4f}")
    w(f"  shuffled-null 95% band [2.5%,97.5%]   : [{lo95:.4f}, {hi95:.4f}]")
    w(f"  shuffled-null min / max               : {null_sorted[0]:.4f} / "
      f"{null_sorted[-1]:.4f}")
    w(f"  observed vs null  z-score             : {z:+.2f}")
    w(f"  one-sided p (null >= observed)        : {p_hi:.4f}")
    above = gap_rate > hi95
    w("")
    if above and p_hi < 0.05:
        w("  VERDICT: observed gap rate is ABOVE the null 95% band and the")
        w("  upper-tail p < 0.05 -> SIGNIFICANT excess of forbidden adjacencies.")
        w("  LinA has a STRUCTURED PHONOTACTIC GRAMMAR beyond unigram frequency.")
    elif gap_rate > nmu and p_hi < 0.10:
        w("  VERDICT: observed gap rate exceeds the null mean (upper-tail")
        w("  p < 0.10) -> SUGGESTIVE excess of forbidden adjacencies; a real but")
        w("  modest combinatorial constraint layer beyond unigram frequency.")
    else:
        w("  VERDICT: observed gap rate is WITHIN/below the null band -> the")
        w("  structural gaps are EXPLAINED by unigram frequency + sparsity")
        w("  alone; no extra combinatorial phonotactic grammar is demonstrated")
        w("  by this statistic at this corpus size.")
    w("")
    w("  NOTE (R416 discipline): the RAW gap count is NOT itself evidence --")
    w("  rare signs trivially miss some neighbours by chance, and the shuffled")
    w("  null already contains exactly that chance effect.  Only the EXCESS")
    w("  over the null counts as grammar.")
    w("")

    # ------------------------------------------------------------------
    # 5. VOWEL / CONSONANT-CLASS STRUCTURE
    # ------------------------------------------------------------------
    w("-" * 78)
    w("5. VOWEL / CONSONANT-CLASS STRUCTURE  (agreed AB sign values)")
    w("-" * 78)
    w("  Using the agreed AB syllabary values (la_core_phonotactic_signature")
    w("  SYLLABLE_MAP).  Signs without an agreed value (e.g. *301) are excluded")
    w("  from THIS section only; Secs 1-4 are value-agnostic.")
    w("")
    valued = sum(1 for s in inventory if SYLLABLE_MAP.get(_norm_sign(s)))
    w(f"  inventory signs with an agreed AB value : {valued} / {inv_size}")

    # vowel-of-sign distribution among adjacency slots
    vslot = Counter(v for s in (x for t in multi for x in t)
                    if (v := sign_vowel(s)) is not None)
    w(f"  vowel buckets present (a/e/i/o/u)        : "
      f"{', '.join(f'{k}:{vslot[k]}' for k in sorted(vslot))}")
    w("")

    # ---- vowel-harmony test ----
    vh_obs, vh_n = vowel_harmony_rate(bigram_stream)
    w("  VOWEL-HARMONY TEST")
    w("  ------------------")
    w("  Among within-token adjacencies where BOTH signs carry an agreed vowel,")
    w("  fraction whose vowels MATCH (a-a / e-e / ...).  A Turkic-style vowel")
    w("  harmony would push this WELL ABOVE the order-randomised null.")
    w("")
    w(f"  adjacencies with both vowels known      : {vh_n}")
    w(f"  observed vowel-MATCH rate               : {vh_obs:.4f}")
    if vh_n >= 30:
        vh_null = shuffled_vowel_harmony(multi, N_SHUFFLE)
        vh_sorted = sorted(vh_null)
        vh_mu = statistics.fmean(vh_null)
        vh_sd = statistics.pstdev(vh_null)
        vh_lo = pct(vh_sorted, 2.5)
        vh_hi = pct(vh_sorted, 97.5)
        vh_p_hi = empirical_p_high(vh_obs, vh_null)
        vh_p_lo = empirical_p_low(vh_obs, vh_null)
        vh_z = z_vs_null(vh_obs, vh_null)
        w(f"  shuffled-null mean +- sd                : {vh_mu:.4f} +- {vh_sd:.4f}")
        w(f"  shuffled-null 95% band                  : [{vh_lo:.4f}, {vh_hi:.4f}]")
        w(f"  observed vs null z                      : {vh_z:+.2f}")
        w(f"  one-sided p (null >= obs, harmony)      : {vh_p_hi:.4f}")
        w(f"  one-sided p (null <= obs, DISharmony)   : {vh_p_lo:.4f}")
        w("")
        if vh_obs > vh_hi and vh_p_hi < 0.05:
            w("  -> VOWEL HARMONY: observed match rate ABOVE null 95% band")
            w("     (p<0.05).  Signs of a vowel-harmony constraint -- a MAJOR")
            w("     typological finding; flag for replication.")
        elif vh_obs < vh_lo and vh_p_lo < 0.05:
            w("  -> VOWEL ANTI-HARMONY (DISSIMILATION): match rate BELOW null")
            w("     95% band (p<0.05).  Adjacent signs AVOID sharing a vowel.")
        else:
            w("  -> NO vowel harmony or anti-harmony: the vowel-match rate is")
            w("     WITHIN the order-randomised null band.  Adjacent-sign vowels")
            w("     combine as their frequencies predict; no harmony constraint.")
    else:
        w("  (too few both-vowel-known adjacencies for a null test; SKIPPED)")
    w("")

    # ---- consonant cooccurrence ----
    cc = consonant_cooccurrence(bigram_stream)
    w("  CONSONANT-CLASS CO-OCCURRENCE (onset C of sign a -> onset C of sign b)")
    w("  --------------------------------------------------------------------")
    w("  Top 15 ordered onset-consonant adjacencies (pure-vowel signs excluded):")
    w(f"    {'c1->c2':<10s}{'count':>7s}")
    for (c1, c2), c in cc.most_common(15):
        w(f"    {c1 + '->' + c2:<10s}{c:>7d}")
    w("")
    # consonant self-adjacency (gemination-like) overall rate vs all
    cc_total = sum(cc.values())
    cc_same = sum(v for (c1, c2), v in cc.items() if c1 == c2)
    w(f"  same-consonant adjacencies (c->c)       : {cc_same} / {cc_total} "
      f"= {100*cc_same/cc_total:.1f}%" if cc_total else "  (no onset adjacencies)")
    w("")

    # ------------------------------------------------------------------
    # 6. VERDICT
    # ------------------------------------------------------------------
    w("=" * 78)
    w("6. VERDICT -- DOES LINA HAVE A STRUCTURED PHONOTACTIC GRAMMAR?")
    w("=" * 78)
    w("")
    w(f"  (a) Matrix sparsity: only {100*len(observed)/(inv_size*inv_size):.1f}% "
      f"of the {inv_size}x{inv_size} ordered cells are filled.  Sparsity ALONE")
    w("      is not grammar (a small corpus is sparse by accident), which is")
    w("      exactly why the shuffled null is the arbiter.")
    w(f"  (b) Structural-gap rate {gap_rate:.3f} vs shuffled-null "
      f"[{lo95:.3f},{hi95:.3f}] (z={z:+.2f}, p={p_hi:.3f}):")
    if above and p_hi < 0.05:
        gv = ("SIGNIFICANT excess of forbidden adjacencies -> a real "
              "combinatorial\n      phonotactic grammar beyond unigram frequency.")
    elif gap_rate > nmu and p_hi < 0.10:
        gv = ("SUGGESTIVE excess -> a modest but real constraint layer beyond\n"
              "      unigram frequency.")
    else:
        gv = ("NOT distinguishable from the frequency+sparsity null -> the gaps\n"
              "      are explained without invoking extra adjacency rules.")
    w(f"      {gv}")
    w(f"  (c) Vowel harmony: {'tested' if vh_n>=30 else 'not testable (too sparse)'}"
      f" -- see Sec.5 verdict.")
    w("")
    w("  Relationship to R411: R411 typed LinA isolating-leaning from ENTROPY.")
    w("  This round asked the orthogonal question -- is the redundancy carried")
    w("  by CATEGORICAL adjacency bans (a discrete grammar) or merely by graded")
    w("  frequency preferences?  The shuffled-null result above answers that")
    w("  directly and is the load-bearing finding of R418.")
    w("")

    # ------------------------------------------------------------------
    # 7. BOTTOM LINE
    # ------------------------------------------------------------------
    w("=" * 78)
    w("7. BOTTOM LINE")
    w("=" * 78)
    w("")
    bl_grammar = (above and p_hi < 0.05)
    bl_suggest = (not bl_grammar) and (gap_rate > nmu and p_hi < 0.10)
    if bl_grammar:
        w(f"  Linear A's within-token sign adjacency is governed by a DISCRETE")
        w(f"  PHONOTACTIC GRAMMAR.  Of {n_highexp} ordered sign-pairs that SHOULD")
        w(f"  recur under free combination (expected >= {EXP_THRESHOLD}), {n_gap} "
          f"are categorically")
        w(f"  ABSENT -- a structural-gap rate of {100*gap_rate:.1f}%, SIGNIFICANTLY")
        w(f"  above the order-randomised null ({100*nmu:.1f}% +- {100*nsd:.1f}%, "
          f"z={z:+.2f}, p={p_hi:.3f}).")
        w("  That excess of FORBIDDEN adjacencies is the fingerprint of a real")
        w("  combinatorial sound-pattern, not a free code: it is structure that")
        w("  unigram frequency alone cannot produce.  This SHARPENS R411's")
        w("  entropy verdict: LinA's redundancy is (at least partly) categorical")
        w("  -- there are adjacencies the language simply does not allow --")
        w("  which is what a natural-language phonotactics looks like and what a")
        w("  random/heraldic code does not.")
    elif bl_suggest:
        w("  Linear A shows a SUGGESTIVE (not yet decisive) layer of categorical")
        w(f"  adjacency constraints: the structural-gap rate {100*gap_rate:.1f}% "
          f"exceeds the order-")
        w(f"  randomised null mean {100*nmu:.1f}% (z={z:+.2f}, p={p_hi:.3f}) but "
          f"not the full 95%")
        w("  band.  There is some grammar beyond unigram frequency, but at this")
        w("  corpus size the discrete-phonotactics signal is modest; it")
        w("  COMPLEMENTS rather than overturns R411's entropy-based read.")
    else:
        w("  At this corpus size, Linear A's structural gaps are NOT")
        w(f"  distinguishable from a frequency-matched, order-randomised null")
        w(f"  ({100*gap_rate:.1f}% observed vs {100*nmu:.1f}% +- {100*nsd:.1f}% "
          f"null, z={z:+.2f}, p={p_hi:.3f}).")
        w("  In other words, the sign-adjacency redundancy R411 measured is")
        w("  carried mostly by GRADED unigram frequency, not by a layer of")
        w("  CATEGORICAL bans that exceeds what those frequencies already force.")
        w("  This does NOT mean LinA lacks phonotactics -- the (C)V syllabary")
        w("  itself is a phonotactic constraint -- but the WITHIN-token bigram")
        w("  ban-rate does not, by itself and at n~{} adjacencies, beat the".format(n_pairs))
        w("  null.  The honest reading: consistent with R411's isolating-leaning")
        w("  natural language, with the discrete adjacency-grammar signal too")
        w("  small to certify against its own frequency baseline here.")
    w("")
    if vh_n >= 30:
        w(f"  Vowel harmony: observed match rate {vh_obs:.3f}; the order-")
        w("  randomised null verdict is reported in Sec.5 (NOT claimed unless it")
        w("  beats the null).")
    w("")
    w("=" * 78)
    w("END R418")
    w("=" * 78)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")


if __name__ == "__main__":
    main()
