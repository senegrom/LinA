"""
R432 -- SEPARATING THE ONOMASTIC LAYER FROM THE LEXICAL LAYER VIA PHONOTACTIC
SIGNATURE: DO HAPAX TOKENS DIFFER PHONOTACTICALLY FROM RECURRING TOKENS?
=============================================================================

NEW METHOD.  R345 found LinA's hapax fraction is 0.788 (elevated) and
hypothesised the low-frequency tail is largely PERSONAL NAMES.  R418 found a
categorical phonotactic constraint grammar.  R432 combines them:

  Do HAPAX tokens (corpus count == 1, hypothesised onomasticon) carry a
  DIFFERENT phonotactic signature than RECURRING tokens (count >= 3,
  hypothesised common nouns / admin terms / cult vocabulary)?

If YES, the phonotactic signature CLASSIFIES unlabelled tokens as onomastic
vs lexical -- separating the two layers without external glosses, and giving a
tool to strip PNs out of substrate-vocabulary analyses (where R317/R421 showed
over-reach happens).

CROSS-LINGUISTIC PRIOR
----------------------
In most languages, personal names:
  * are LONGER than common vocabulary,
  * draw on a WIDER sign inventory (more rare signs),
  * admit RARER / FORBIDDEN clusters (loan PNs violate native phonotactics),
  * do NOT carry productive grammatical SUFFIXES (inflection attaches to
    native lexical stems, not foreign names).
If LinA hapax show this profile, it supports "hapax tail = onomasticon".

CRITICAL METHODOLOGICAL CONTROL (R416 discipline)
-------------------------------------------------
Hapax are by DEFINITION rare, so many naive hapax-vs-recurring differences are
ARTEFACTS of frequency / sampling, NOT of phonotactic class.  We therefore test
every metric against TWO nulls:

  NULL-A (label-shuffle): randomly relabel the pooled token TYPES as
    hapax/recurring preserving the two class sizes, recompute the metric gap,
    1000x.  This asks: is the gap bigger than random partition of the SAME
    type pool?  (Controls type-set sampling.)

  NULL-B (frequency-matched downsample): the SHARP control.  Hapax are seen
    once; a recurring type is seen >=3x but each individual OCCURRENCE is also
    a single inscription event.  We draw, for each recurring type, ONE random
    occurrence-context, AND we down-sample the recurring TYPE SET to the hapax
    N by bootstrap, recomputing the metric gap 1000x.  More importantly, for
    inventory-breadth / rare-sign metrics that are mechanically inflated by
    having MORE types, we compare hapax against EQUAL-SIZED random subsamples
    of recurring types (size = N_hapax), so type-count is held fixed.

Only differences that BEAT BOTH nulls are reported as genuine phonotactic-class
signal rather than frequency artefacts.

PLAN
----
1. Load corpus (R345 classifier).  Partition syllabographic TYPES into
   HAPAX (count==1) vs RECURRING (count>=3); drop count==2 ambiguous middle.
2. Phonotactic signatures per class:
   - mean token length (signs) + length distribution
   - sign-inventory breadth + type-token richness
   - initial-sign distribution
   - final-sign distribution (R338/R348 suffix signs -TE/-RO/-NE/-SE)
   - bigram-rarity using R418 within-token bigram frequencies
   - rare-sign load (signs of low corpus frequency)
3. Statistical tests vs NULL-A and NULL-B for every metric.
4. Cult-context vs admin-context hapax split (R345 / R364): long cult compounds
   vs short admin PNs.
5. Classifier feasibility: length + suffix-absence + bigram-rarity score ->
   rough accuracy separating likely-PN from likely-lexical on the
   context-labelled subset.
6. Save full output to r432_hapax_vs_recurring_phonotactics_results.txt.

Stdlib only (json, re, math, random, statistics, collections).  Python 3.14.

Sources: R345 (hapax context), R418 (phonotactic bigram grammar),
R338/R348 (grammatical suffixes / positional bias), R364 (cult compounds),
R416 (within-data baseline discipline), R317/R421 (substrate over-reach).
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(432)

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r432_hapax_vs_recurring_phonotactics_results.txt"

N_NULL = 1000

# R338/R348 productive grammatical SUFFIX signs (the final-sign morphemes that
# attach to LEXICAL stems: All -TE, Dat/Gen -RE/-RO, -NE, -SE; plus -NA -TI -SI).
SUFFIX_SIGNS_CORE = {"TE", "RO", "NE", "SE"}            # task-specified core
SUFFIX_SIGNS_ALL = {"TE", "RE", "RO", "NE", "SE", "NA", "TI", "SI"}

# ---------------------------------------------------------------------------
# 0. OUTPUT BUFFER
# ---------------------------------------------------------------------------
_LINES: List[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


# ===========================================================================
# 1. TOKEN CLASSIFICATION  (R345 logic, verbatim semantics)
# ===========================================================================
STRUCTURAL_LITERAL: Set[str] = {"\n", "𐄁", "—", "≈", "?", " "}


def normalise_subscript(token: str) -> str:
    out = token
    table = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
             "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
    for k, v in table.items():
        out = out.replace(k, v)
    return out


def is_syllabic_only(token: str) -> bool:
    if not token:
        return False
    for c in token:
        if c == "-":
            continue
        if c.isdigit():
            continue
        if "₀" <= c <= "₉":
            continue
        if c.isalpha() and c.isupper() and ord(c) < 128:
            continue
        return False
    return True


def is_syllabic_mixed(token: str) -> bool:
    if "*" not in token:
        return False
    parts = token.split("-")
    if len(parts) < 3:
        return False
    has_syllabic_part = False
    has_star_part = False
    for p in parts:
        if not p:
            continue
        if p.startswith("*"):
            has_star_part = True
            continue
        if is_syllabic_only(p):
            has_syllabic_part = True
            continue
    return has_syllabic_part and has_star_part


def is_numeral(token: str) -> bool:
    if not token:
        return False
    if token in ("¹⁄₂", "¹⁄₄", "³⁄₄", "¹⁄₃", "¹⁄₅", "¹⁄₆", "¹⁄₈",
                 "¹⁄₁₆", "³⁄₈", "⅝", "≈ ¹⁄₆"):
        return True
    if "⁄" in token:
        return True
    if token.replace(".", "").replace(",", "").isdigit():
        return True
    if all(0x10700 <= ord(c) <= 0x1077F for c in token):
        return True
    return False


def is_logogram(token: str) -> bool:
    if not token:
        return False
    if token.startswith("*"):
        if "-" in token and is_syllabic_mixed(token):
            return False
        return True
    if "+" in token:
        head = token.split("+")[0]
        if head and head.isupper() and head.isalpha():
            return True
        if head.startswith("*"):
            return True
    return False


def classify_token(token: str) -> str:
    if not token or token in STRUCTURAL_LITERAL:
        return "structural"
    if is_numeral(token):
        return "numeral"
    if is_syllabic_mixed(token):
        return "syllabic_mixed"
    if is_logogram(token):
        return "logogram"
    if is_syllabic_only(token):
        return "syllabic"
    return "other"


def token_to_signs(tok: str) -> List[str]:
    """Split a TOKEN into signs (hyphen parts), preserving *NNN parts as one
    sign each.  Drop empty parts."""
    return [p for p in tok.split("-") if p]


def count_signs(tok: str) -> int:
    return len(token_to_signs(tok))


# ===========================================================================
# 2. CULT + ADMIN REFERENCE SETS  (R345 / R331 / R340)
# ===========================================================================
CULT_TOKENS: Set[str] = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "JA-TA-I-U-JA", "A-TA-I-U-JA",
    "JA-DI-KI-TU", "JA-DI-KI-TE-DU-PU2-RE", "DI-KI-TU", "DI-KI-TE",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "PI-PI-TU-NA",
    "I-DA-MA-TE", "DA-MA-TE",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "KA-NA-SI",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU",
    "DU-PU2-RE", "DU-PU2-RE-JA",
}

ADMIN_LOGOGRAM_HEADS: Set[str] = {
    "GRA", "OLE", "VIN", "FIC", "OLIV", "CYP", "MA+RU",
    "BOSf", "BOSm", "OVISf", "OVISm", "CAPf", "CAPm",
    "SUSf", "SUSm", "VIR", "MUL", "HIDE", "VAS",
    "*301", "*304", "*308", "*305", "*306", "*307",
    "*411", "*86", "*131", "*164", "*22F", "*23M", "*21M", "*21F",
    "*516", "*565", "*566", "*505",
}


# ===========================================================================
# 3. CORPUS LOAD
# ===========================================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def harvest(corpus: Dict[str, dict]):
    """Return:
        global_freq        : Counter[type -> corpus occurrence count]
                             (syllabic + syllabic_mixed)
        type_first_ctx      : Dict[type -> (is_cult_ctx, is_admin_ctx)] for the
                             FIRST inscription a type appears in (for hapax that
                             IS its unique context; reused for recurring too for
                             the context split, but split analysis restricts to
                             hapax as the task requests)
        inscription_recs    : list of per-inscription dicts (for context tags)
    """
    global_freq: Counter = Counter()
    inscription_recs: List[dict] = []
    for k, e in corpus.items():
        twords = e.get("transliteratedWords") or []
        site = e.get("site") or "?"
        support = e.get("support") or "?"
        ctx = e.get("context") or ""
        token_recs: List[Tuple[str, str]] = []
        for ww in twords:
            if not isinstance(ww, str):
                continue
            ws = ww.strip()
            if not ws:
                continue
            cls = classify_token(ws)
            if cls == "structural":
                continue
            token_recs.append((ws, cls))
            if cls in ("syllabic", "syllabic_mixed"):
                global_freq[ws] += 1
        inscription_recs.append({
            "id": k, "site": site, "support": support, "context": ctx,
            "tokens": token_recs,
        })
    return global_freq, inscription_recs


def build_context_tags(inscription_recs: List[dict]) -> Dict[str, dict]:
    """For each syllabic/syllabic_mixed TYPE, compute whether it EVER appears in
    a cult-context inscription and/or an admin-context inscription.

    cult-context inscription  = contains >=1 token from CULT_TOKENS.
    admin-context inscription = contains >=1 numeral AND >=1 admin logogram.
    Returns type -> {"cult": bool, "admin": bool}.
    """
    tags: Dict[str, dict] = defaultdict(lambda: {"cult": False, "admin": False})
    for rec in inscription_recs:
        toks = rec["tokens"]
        syl_set = {t for t, c in toks if c in ("syllabic", "syllabic_mixed")}
        has_cult = bool(syl_set & CULT_TOKENS)
        has_numeral = any(c == "numeral" for _, c in toks)
        logos = {t for t, c in toks if c == "logogram"}
        has_admin_log = any(
            (lg in ADMIN_LOGOGRAM_HEADS or
             lg.split("+")[0].split("-")[0] in ADMIN_LOGOGRAM_HEADS)
            for lg in logos
        )
        is_admin_ctx = has_numeral and has_admin_log
        for t in syl_set:
            if has_cult:
                tags[t]["cult"] = True
            if is_admin_ctx:
                tags[t]["admin"] = True
    return tags


# ===========================================================================
# 4. PHONOTACTIC METRICS
# ===========================================================================
def sign_corpus_freq(types_with_freq: Dict[str, int]) -> Counter:
    """Token-weighted sign frequency over the WHOLE syllabic corpus (each type
    counted by its corpus occurrence count) -- the reference 'how common is this
    sign' distribution used for rare-sign load and bigram rarity."""
    sf: Counter = Counter()
    for tok, c in types_with_freq.items():
        for s in token_to_signs(tok):
            sf[s] += c
    return sf


def corpus_bigram_freq(types_with_freq: Dict[str, int]) -> Counter:
    """R418-style within-token ordered bigram frequencies over the WHOLE
    syllabic corpus, token-weighted by corpus occurrence count.  This is the
    reference phonotactic-frequency table against which token rarity is scored."""
    bg: Counter = Counter()
    for tok, c in types_with_freq.items():
        signs = token_to_signs(tok)
        for a, b in zip(signs[:-1], signs[1:]):
            bg[(a, b)] += c
    return bg


def token_bigram_rarity(tok: str, bg_freq: Counter, total_bg: int,
                        own_count: int = 0) -> Optional[float]:
    """Mean negative-log-probability of a token's within-token bigrams under a
    REFERENCE bigram distribution (higher = rarer/less native).  Add-one
    smoothing over the reference bigram-type vocabulary so unseen/forbidden
    pairs score high but finite.  Returns None for length-1 tokens.

    Pass the FULL-corpus bigram table as the reference with LEAVE-ONE-OUT
    (own_count = the token's corpus count) so the token's OWN contribution is
    subtracted before scoring.  This is non-vacuous (a token scored against a
    table it helped build cannot have a 'rare' bigram) and scores hapax and
    recurring SYMMETRICALLY against 'the rest of the corpus grammar'."""
    signs = token_to_signs(tok)
    if len(signs) < 2:
        return None
    own_bg = Counter(zip(signs[:-1], signs[1:])) if own_count else None
    V = len(bg_freq) if bg_freq else 1
    surp = []
    for a, b in zip(signs[:-1], signs[1:]):
        c = bg_freq.get((a, b), 0)
        d = total_bg
        if own_count:
            sub = own_bg[(a, b)] * own_count
            c -= sub
            d -= own_count * (len(signs) - 1)  # token's bigram-slot mass
        denom = d + V
        p = (c + 1) / denom if denom > 0 else 1.0 / V
        surp.append(-math.log(p))
    return statistics.fmean(surp)


def token_forbidden_count(tok: str, bg_freq: Counter,
                         own_count: int = 0) -> Tuple[int, int]:
    """(#within-token bigrams ABSENT from the reference bigram table once this
    token's own contribution is removed, total #within-token bigrams).  Pass
    the FULL-corpus bigram table as bg_freq and own_count = the token's corpus
    frequency: a bigram is then 'absent/forbidden' iff NO OTHER token in the
    entire corpus contains it -- a candidate forbidden / loanword / foreign-PN
    adjacency.  The leave-one-out makes the test non-vacuous (a token scored
    against a table it helped build can never have an absent bigram) and
    symmetric across the hapax and recurring classes."""
    signs = token_to_signs(tok)
    if len(signs) < 2:
        return 0, 0
    own_bg = Counter(zip(signs[:-1], signs[1:])) if own_count else None
    n_unseen = 0
    n = 0
    for a, b in zip(signs[:-1], signs[1:]):
        n += 1
        c = bg_freq.get((a, b), 0)
        if own_count:
            c -= own_bg[(a, b)] * own_count
        if c <= 0:
            n_unseen += 1
    return n_unseen, n


def token_rare_sign_load(tok: str, sign_freq: Counter, rare_threshold: int) -> Tuple[int, int]:
    """(#signs in token whose corpus frequency <= rare_threshold, #signs)."""
    signs = token_to_signs(tok)
    n_rare = sum(1 for s in signs if sign_freq.get(s, 0) <= rare_threshold)
    return n_rare, len(signs)


def token_mean_sign_surprisal(tok: str, sign_freq: Counter, total_signs: int) -> float:
    """Mean unigram surprisal of a token's signs (rare-sign load, continuous)."""
    signs = token_to_signs(tok)
    V = len(sign_freq) if sign_freq else 1
    denom = total_signs + V
    surp = [-math.log((sign_freq.get(s, 0) + 1) / denom) for s in signs]
    return statistics.fmean(surp) if surp else 0.0


# ---------------------------------------------------------------------------
# metric vector for a SET of token types (the class-level signature)
# ---------------------------------------------------------------------------
def class_signature(types: List[str], freq: Dict[str, int],
                    sign_freq: Counter, total_signs: int,
                    bg_freq: Counter, total_bg: int,
                    rare_threshold: int,
                    ref_bg: Counter, ref_total_bg: int,
                    ref_member_freq: Optional[Dict[str, int]] = None) -> dict:
    """Phonotactic signature of a SET of token types.

    bg_freq / total_bg : (unused for scoring now; kept for signature parity)
    ref_bg / ref_total_bg : the reference bigram table used to score bigram
        rarity AND the forbidden/absent-bigram fraction = the FULL-corpus
        attested bigram grammar (R418), scored with LEAVE-ONE-OUT so a token's
        own contribution is removed before it is judged.  This is non-vacuous
        and symmetric across the hapax and recurring classes.
    ref_member_freq : map of EVERY token to its corpus count, used for the
        leave-one-out subtraction (own_count) in the bigram-rarity / forbidden
        metrics; pass the full corpus `freq` so each token is held out of its
        own evaluation."""
    if ref_member_freq is None:
        ref_member_freq = {}
    n = len(types)
    lengths = [count_signs(t) for t in types]
    # inventory breadth
    all_signs = [s for t in types for s in token_to_signs(t)]
    distinct_signs = set(all_signs)
    # initial / final signs
    initials = Counter(token_to_signs(t)[0] for t in types if token_to_signs(t))
    finals = Counter(token_to_signs(t)[-1] for t in types if token_to_signs(t))
    n_with_signs = sum(1 for t in types if token_to_signs(t))
    fin_core = sum(finals[s] for s in SUFFIX_SIGNS_CORE)
    fin_all = sum(finals[s] for s in SUFFIX_SIGNS_ALL)
    # bigram rarity vs NATIVE baseline (only multi-sign tokens), leave-one-out
    rar = [r for t in types
           if (r := token_bigram_rarity(t, ref_bg, ref_total_bg,
                                        ref_member_freq.get(t, 0))) is not None]
    # forbidden/non-native-bigram fraction across all multi-sign tokens
    tot_unseen = 0
    tot_bg = 0
    n_with_unseen = 0
    n_multi = 0
    for t in types:
        u, nb = token_forbidden_count(t, ref_bg, ref_member_freq.get(t, 0))
        if nb > 0:
            n_multi += 1
            tot_unseen += u
            tot_bg += nb
            if u > 0:
                n_with_unseen += 1
    # rare-sign load
    tot_rare = 0
    tot_sgn = 0
    for t in types:
        r, ns = token_rare_sign_load(t, sign_freq, rare_threshold)
        tot_rare += r
        tot_sgn += ns
    mean_sign_surp = statistics.fmean(
        [token_mean_sign_surprisal(t, sign_freq, total_signs) for t in types]
    ) if types else 0.0
    return {
        "n": n,
        "mean_len": statistics.fmean(lengths) if lengths else 0.0,
        "median_len": statistics.median(lengths) if lengths else 0.0,
        "len_dist": Counter(lengths),
        "distinct_signs": len(distinct_signs),
        "ttr_signs": len(distinct_signs) / len(all_signs) if all_signs else 0.0,
        "signs_total": len(all_signs),
        "initials": initials,
        "finals": finals,
        "frac_suffix_core": fin_core / n_with_signs if n_with_signs else 0.0,
        "frac_suffix_all": fin_all / n_with_signs if n_with_signs else 0.0,
        "mean_bigram_rarity": statistics.fmean(rar) if rar else 0.0,
        "n_multi": n_multi,
        "frac_forbidden_bigrams": tot_unseen / tot_bg if tot_bg else 0.0,
        "frac_tokens_with_forbidden": n_with_unseen / n_multi if n_multi else 0.0,
        "frac_rare_signs": tot_rare / tot_sgn if tot_sgn else 0.0,
        "mean_sign_surprisal": mean_sign_surp,
    }


# ===========================================================================
# 5. NULL MODELS
# ===========================================================================
def scalar_metric(types: List[str], freq, sign_freq, total_signs,
                  bg_freq, total_bg, rare_threshold, ref_bg, ref_total_bg,
                  ref_member_freq, key: str) -> float:
    """Compute one scalar class-signature metric for an arbitrary type list."""
    sig = class_signature(types, freq, sign_freq, total_signs,
                           bg_freq, total_bg, rare_threshold,
                           ref_bg, ref_total_bg, ref_member_freq)
    return sig[key]


def null_A_label_shuffle(pool_types: List[str], n_hapax: int,
                         metric_fn, n_rep: int) -> List[float]:
    """NULL-A: randomly relabel the POOLED type set (hapax + recurring) into a
    pseudo-hapax group of size n_hapax and a pseudo-recurring remainder;
    recompute the metric GAP (hapax_metric - recurring_metric) each replicate.
    Controls 'is the observed gap bigger than a random split of the same pool?'"""
    gaps = []
    pool = list(pool_types)
    for _ in range(n_rep):
        random.shuffle(pool)
        h = pool[:n_hapax]
        r = pool[n_hapax:]
        gaps.append(metric_fn(h) - metric_fn(r))
    return gaps


def null_B_equal_N_gap(hapax_types: List[str], recurring_types: List[str],
                       metric_fn, n_rep: int) -> Tuple[float, List[float]]:
    """NULL-B (TRUE size-matched control).  The observed full-data gap conflates
    a CLASS effect with a TYPE-COUNT effect (hapax has ~7x more types, so its
    sign-inventory coverage etc. are mechanically larger).  To strip the
    type-count effect we hold N FIXED at k = min(N_hapax, N_recurring) and
    measure the gap between EQUAL-SIZED random subsamples of the two real
    classes:  gap_k = metric(hapax_subsample_k) - metric(recurring_subsample_k),
    n_rep times.

    Returns (mean_equal_N_gap, list_of_equal_N_gaps).  If this equal-N gap
    distribution still excludes 0 (same sign, CI off zero), the difference is a
    genuine CLASS effect, NOT a type-count artefact.  If the equal-N gap
    collapses toward 0 / straddles it, the full-data gap was a size artefact.
    This is the decisive control the round demands."""
    k = min(len(hapax_types), len(recurring_types))
    hap = list(hapax_types)
    rec = list(recurring_types)
    gaps = []
    for _ in range(n_rep):
        hs = random.sample(hap, k)
        rs = random.sample(rec, k)
        gaps.append(metric_fn(hs) - metric_fn(rs))
    return statistics.fmean(gaps), gaps


def pct(sorted_vals: List[float], q: float) -> float:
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


def emp_p_two_sided(observed: float, null_vals: List[float]) -> float:
    """Two-sided empirical p for observed against a null distribution of GAPS
    (NULL-A): fraction of |null| >= |observed|, add-one smoothed."""
    a = abs(observed)
    ge = sum(1 for v in null_vals if abs(v) >= a)
    return (ge + 1) / (len(null_vals) + 1)


def z_vs(observed: float, null_vals: List[float]) -> float:
    mu = statistics.fmean(null_vals)
    sd = statistics.pstdev(null_vals)
    return (observed - mu) / sd if sd > 0 else float("inf")


# ===========================================================================
# 6. CLASSIFIER
# ===========================================================================
def pn_score(tok: str, sign_freq: Counter, total_signs: int,
             bg_freq: Counter, total_bg: int, own_count: int = 0) -> float:
    """A simple stdlib 'likely-PN' score, higher = more name-like:
       + token length (longer -> more name-like, weak)
       + mean bigram rarity (rarer -> more name-like)
       + mean sign surprisal (rarer signs -> more name-like)
       - suffix bonus (ends in a productive grammatical suffix -> LESS name-like
         i.e. more lexical/inflected).
    bigram rarity uses LEAVE-ONE-OUT (own_count = token's corpus freq) so the
    score is computed against 'the rest of the corpus' for every token.
    Returns a single real number; threshold set on the labelled subset."""
    L = count_signs(tok)
    rar = token_bigram_rarity(tok, bg_freq, total_bg, own_count)
    if rar is None:
        rar = 0.0
    ssurp = token_mean_sign_surprisal(tok, sign_freq, total_signs)
    last = token_to_signs(tok)[-1] if token_to_signs(tok) else ""
    suffix_pen = 1.0 if last in SUFFIX_SIGNS_ALL else 0.0
    # standardised-ish weights (hand-set; this is a feasibility probe, not a fit)
    return 0.6 * L + 1.0 * rar + 1.0 * ssurp - 2.0 * suffix_pen


# ===========================================================================
# 7. MAIN
# ===========================================================================
def main() -> None:
    corpus = load_corpus()
    freq, inscription_recs = harvest(corpus)
    ctx_tags = build_context_tags(inscription_recs)

    # ---- partition ----
    hapax = sorted([t for t, c in freq.items() if c == 1])
    recurring = sorted([t for t, c in freq.items() if c >= 3])
    middle = sorted([t for t, c in freq.items() if c == 2])
    pool = hapax + recurring

    # ---- corpus reference distributions (token-weighted, ALL syllabic) ----
    sign_freq = sign_corpus_freq(freq)
    total_signs = sum(sign_freq.values())
    bg_freq = corpus_bigram_freq(freq)
    total_bg = sum(bg_freq.values())
    recurring_freq = {t: freq[t] for t in recurring}
    # REFERENCE bigram grammar = the FULL attested corpus bigram inventory
    # (R418's actual phonotactic grammar, ~1094 bigram types).  Bigram rarity
    # and the absent/forbidden-bigram fraction are scored against this WITH
    # LEAVE-ONE-OUT: each token's OWN bigram contribution is removed before it
    # is scored (own_count = its corpus freq, passed via ref_member_freq=freq).
    # This is symmetric across classes and non-vacuous: a token's bigram is
    # 'absent/forbidden' iff NO OTHER token in the entire corpus contains it.
    # (Scoring hapax against a recurring-ONLY table instead is dominated by the
    # small baseline's sparsity, not by phonotactic nativeness -- rejected.)
    ref_bg = bg_freq
    ref_total_bg = total_bg
    ref_member_freq = freq  # every token is held out of its own evaluation
    # rare-sign threshold: signs at or below the 25th percentile of corpus sign
    # frequency are 'rare' (data-driven, not arbitrary).
    sf_vals = sorted(sign_freq.values())
    rare_threshold = int(pct(sf_vals, 25.0))
    if rare_threshold < 1:
        rare_threshold = 1

    # convenience metric_fn factories bound to the reference distributions
    def mk(key: str):
        return lambda types: scalar_metric(types, freq, sign_freq, total_signs,
                                            bg_freq, total_bg, rare_threshold,
                                            ref_bg, ref_total_bg,
                                            ref_member_freq, key)

    sig_h = class_signature(hapax, freq, sign_freq, total_signs,
                            bg_freq, total_bg, rare_threshold,
                            ref_bg, ref_total_bg, ref_member_freq)
    sig_r = class_signature(recurring, freq, sign_freq, total_signs,
                            bg_freq, total_bg, rare_threshold,
                            ref_bg, ref_total_bg, ref_member_freq)

    bar = "=" * 78
    sub = "-" * 78
    w(bar)
    w("R432 -- HAPAX vs RECURRING PHONOTACTICS: IS THE ONOMASTIC LAYER")
    w("        PHONOTACTICALLY DISTINGUISHABLE FROM THE LEXICAL LAYER?")
    w(bar)
    w("")
    w("Hypothesis (R345 x R418): HAPAX types (corpus count==1) are largely the")
    w("ONOMASTICON (personal names); RECURRING types (count>=3) are common")
    w("nouns / admin terms / cult vocabulary.  If PNs follow different")
    w("phonotactics (longer, wider inventory, rarer clusters, less inflected),")
    w("the phonotactic signature can SEPARATE the two layers with no glosses.")
    w("")
    w("CRITICAL CONTROL (R416): hapax are rare BY DEFINITION, so naive")
    w("differences are frequency artefacts.  Every metric is tested against")
    w("TWO nulls: NULL-A (random relabel of the pooled type set, preserving")
    w("class sizes) and NULL-B (the EQUAL-N gap control: subsample BOTH classes")
    w("to the smaller class size and recompute the gap, holding type-count")
    w("fixed).  Only differences beating BOTH nulls are reported as genuine")
    w("phonotactic-class signal.  Bigram rarity / forbidden-bigram fraction are")
    w("scored against the full corpus grammar with LEAVE-ONE-OUT (each token")
    w("held out of its own evaluation) so the test is symmetric & non-vacuous.")
    w("")
    w("Sources: R345, R418, R338/R348, R364, R416, R317/R421.  Stdlib only.")
    w("")

    # ---------------- 0. PARTITION ----------------
    w(sub)
    w("0. PARTITION OF SYLLABOGRAPHIC TYPES")
    w(sub)
    n_types = len(freq)
    w(f"  distinct syllabic+syllabic_mixed TYPES : {n_types}")
    w(f"  HAPAX  (corpus count == 1)             : {len(hapax)}")
    w(f"  MIDDLE (count == 2, EXCLUDED)          : {len(middle)}")
    w(f"  RECURRING (count >= 3)                 : {len(recurring)}")
    w(f"  hapax fraction (of all types)          : {len(hapax)/n_types:.3f}")
    w(f"  total sign occurrences (all syllabic)  : {total_signs}")
    w(f"  distinct signs in corpus               : {len(sign_freq)}")
    w(f"  distinct within-token bigram types     : {len(bg_freq)}")
    w(f"  rare-sign threshold (corpus freq <= )  : {rare_threshold}  "
      f"(25th pct of sign freq)")
    w(f"  null replicates per test               : {N_NULL}")
    w("")

    # ---------------- 1. METRIC TABLE ----------------
    w(sub)
    w("1. PHONOTACTIC SIGNATURE -- HAPAX vs RECURRING  (raw)")
    w(sub)
    w(f"  {'metric':<34s}{'HAPAX':>12s}{'RECURRING':>12s}{'h - r':>10s}")

    def row(label, key, fmt="{:.4f}"):
        h = sig_h[key]
        r = sig_r[key]
        w(f"  {label:<34s}{fmt.format(h):>12s}{fmt.format(r):>12s}"
          f"{fmt.format(h - r):>10s}")

    row("N (types)", "n", "{:d}")
    row("mean token length (signs)", "mean_len")
    row("median token length", "median_len")
    row("distinct signs used", "distinct_signs", "{:d}")
    row("sign type-token ratio", "ttr_signs")
    row("frac final-sign in {TE,RO,NE,SE}", "frac_suffix_core")
    row("frac final-sign in 8-suffix set", "frac_suffix_all")
    row("mean bigram rarity (surprisal)", "mean_bigram_rarity")
    row("frac forbidden (unseen) bigrams", "frac_forbidden_bigrams")
    row("frac tokens w/ >=1 forbidden bg", "frac_tokens_with_forbidden")
    row("frac rare signs (load)", "frac_rare_signs")
    row("mean sign surprisal", "mean_sign_surprisal")
    w("")

    # length distribution
    w("  Length distribution (signs per token), share within class:")
    all_lens = sorted(set(list(sig_h["len_dist"]) + list(sig_r["len_dist"])))
    w(f"    {'len':>4s}{'HAPAX%':>10s}{'RECUR%':>10s}")
    nh = sig_h["n"]
    nr = sig_r["n"]
    for L in all_lens:
        ph = 100 * sig_h["len_dist"].get(L, 0) / nh if nh else 0
        pr = 100 * sig_r["len_dist"].get(L, 0) / nr if nr else 0
        w(f"    {L:>4d}{ph:>10.1f}{pr:>10.1f}")
    w("")

    # ---------------- 2. STATISTICAL TESTS ----------------
    w(sub)
    w("2. STATISTICAL TESTS  (every scalar metric vs NULL-A and NULL-B)")
    w(sub)
    w("  NULL-A: random relabel of the pooled (hapax+recurring) type set into")
    w("          groups of the SAME sizes; recompute GAP=metric(h)-metric(r),")
    w("          1000x.  Two-sided p = frac |null gap| >= |observed gap|.")
    w("          Tests whether the gap exceeds a random split of the SAME pool.")
    w("  NULL-B (size control): the DECISIVE control.  Hold N FIXED at")
    w(f"          k = min(N_hapax, N_recurring) = {min(len(hapax), len(recurring))} and recompute the GAP")
    w("          between EQUAL-SIZED random subsamples of the two REAL classes,")
    w("          1000x.  If this equal-N gap CI still excludes 0 (same sign as")
    w("          observed), the difference is a genuine CLASS effect; if it")
    w("          collapses across 0, the full-data gap was a TYPE-COUNT artefact")
    w("          (hapax simply has ~7x more types -> wider inventory by count).")
    w("")

    scalar_keys = [
        ("mean_len", "mean token length"),
        ("median_len", "median token length"),
        ("ttr_signs", "sign type-token ratio"),
        ("frac_suffix_core", "frac final {TE,RO,NE,SE}"),
        ("frac_suffix_all", "frac final 8-suffix"),
        ("mean_bigram_rarity", "mean bigram rarity"),
        ("frac_forbidden_bigrams", "frac forbidden bigrams"),
        ("frac_tokens_with_forbidden", "frac tok w/ forbidden"),
        ("frac_rare_signs", "frac rare signs"),
        ("mean_sign_surprisal", "mean sign surprisal"),
    ]

    results: Dict[str, dict] = {}
    w(f"  {'metric':<24s}{'obs gap':>9s}{'A:p':>7s}"
      f"  | {'equal-N gap CI [2.5,97.5]':<26s}{'B:p':>7s}{'verdict':>10s}")
    for key, label in scalar_keys:
        fn = mk(key)
        obs_gap = sig_h[key] - sig_r[key]
        nullA = null_A_label_shuffle(pool, len(hapax), fn, N_NULL)
        pA = emp_p_two_sided(obs_gap, nullA)
        zA = z_vs(obs_gap, nullA)
        # NULL-B: equal-N gap distribution between the two REAL classes
        muB, gapsB = null_B_equal_N_gap(hapax, recurring, fn, N_NULL)
        gB_sorted = sorted(gapsB)
        loB = pct(gB_sorted, 2.5)
        hiB = pct(gB_sorted, 97.5)
        # two-sided empirical p that the equal-N gap excludes 0
        n = len(gapsB)
        le0 = sum(1 for v in gapsB if v <= 0)
        ge0 = sum(1 for v in gapsB if v >= 0)
        pB = 2 * min((le0 + 1) / (n + 1), (ge0 + 1) / (n + 1))
        pB = min(pB, 1.0)
        # genuine if equal-N gap CI excludes 0 AND keeps the observed-gap sign
        ci_excludes_0 = (loB > 0 and hiB > 0) or (loB < 0 and hiB < 0)
        same_sign = (muB > 0) == (obs_gap > 0)
        beats_A = pA < 0.05
        beats_B = ci_excludes_0 and pB < 0.05 and same_sign
        if beats_A and beats_B:
            verdict = "GENUINE"
        elif beats_A and not beats_B:
            verdict = "size-art"
        elif (not beats_A) and beats_B:
            verdict = "B-only"
        else:
            verdict = "ns"
        results[key] = {
            "obs_h": sig_h[key], "obs_r": sig_r[key], "gap": obs_gap,
            "pA": pA, "zA": zA, "pB": pB, "muB": muB, "loB": loB, "hiB": hiB,
            "beats_A": beats_A, "beats_B": beats_B, "verdict": verdict,
        }
        band = f"[{loB:+.3f},{hiB:+.3f}] mu={muB:+.3f}"
        w(f"  {label:<24s}{obs_gap:>9.3f}{pA:>7.3f}"
          f"  | {band:<26s}{pB:>7.3f}{verdict:>10s}")
    w("")
    w("  verdict key: GENUINE = full-data gap beats label-shuffle AND the")
    w("    equal-N gap CI excludes 0 with the same sign (real CLASS effect, not")
    w("    a type-count artefact).  size-art = beats label-shuffle but the")
    w("    equal-N gap collapses across 0 -> the apparent difference was driven")
    w("    by hapax having more types, NOT by phonotactic class.  B-only =")
    w("    equal-N effect without a label-shuffle effect (rare).  ns = neither.")
    w("  NOTE: obs gap and equal-N mu can DIFFER in magnitude because the")
    w("    full-data recurring metric uses all 113 types while the equal-N gap")
    w("    subsamples both classes to k; the SIGN and CI-vs-0 are what matter.")
    w("")

    # ---------------- 3. INITIAL / FINAL SIGN DISTRIBUTION ----------------
    w(sub)
    w("3. INITIAL-SIGN and FINAL-SIGN DISTRIBUTION")
    w(sub)
    w("  Initial sign = first sign of the type; share within class.")
    w("  (R348 found A-/KU-/I- initial bias for the corpus as a whole.)")
    w("")

    def top_share(counter: Counter, denom: int, k: int = 12):
        out = []
        for s, c in counter.most_common(k):
            out.append((s, c, 100 * c / denom if denom else 0.0))
        return out

    w(f"  {'INITIAL':<8s}{'HAPAX n / %':>16s}   {'RECUR n / %':>16s}")
    init_union = [s for s, _ in (sig_h["initials"] + sig_r["initials"]).most_common(14)]
    for s in init_union:
        hc = sig_h["initials"].get(s, 0)
        rc = sig_r["initials"].get(s, 0)
        hp = 100 * hc / nh if nh else 0
        rp = 100 * rc / nr if nr else 0
        w(f"  {s:<8s}{hc:>7d} / {hp:>5.1f}    {rc:>7d} / {rp:>5.1f}")
    w("")
    w(f"  {'FINAL':<8s}{'HAPAX n / %':>16s}   {'RECUR n / %':>16s}  "
      f"{'(suffix?)':>10s}")
    fin_union = [s for s, _ in (sig_h["finals"] + sig_r["finals"]).most_common(16)]
    for s in fin_union:
        hc = sig_h["finals"].get(s, 0)
        rc = sig_r["finals"].get(s, 0)
        hp = 100 * hc / nh if nh else 0
        rp = 100 * rc / nr if nr else 0
        suf = "SUFFIX" if s in SUFFIX_SIGNS_ALL else ("core" if s in SUFFIX_SIGNS_CORE else "")
        w(f"  {s:<8s}{hc:>7d} / {hp:>5.1f}    {rc:>7d} / {rp:>5.1f}  {suf:>10s}")
    w("")
    w(f"  HAPAX end in productive suffix {{TE,RO,NE,SE}} : "
      f"{100*sig_h['frac_suffix_core']:.1f}%")
    w(f"  RECUR end in productive suffix {{TE,RO,NE,SE}} : "
      f"{100*sig_r['frac_suffix_core']:.1f}%")
    w(f"  HAPAX end in 8-suffix set : {100*sig_h['frac_suffix_all']:.1f}%   "
      f"RECUR : {100*sig_r['frac_suffix_all']:.1f}%")
    w("  PN-not-inflected prediction: hapax should carry suffixes LESS.")
    w(f"    -> direction: hapax {'LESS' if sig_h['frac_suffix_core'] < sig_r['frac_suffix_core'] else 'MORE'} "
      f"than recurring (core);  see Sec.2 for significance.")
    w("")

    # ---------------- 4. CULT vs ADMIN HAPAX ----------------
    w(sub)
    w("4. CULT-CONTEXT vs ADMIN-CONTEXT HAPAX  (R345 / R364)")
    w(sub)
    w("  Hapax split by the context of their UNIQUE inscription:")
    w("    CULT  = host inscription contains a R331/R340 cult-formula token")
    w("    ADMIN = host inscription has a numeral AND an admin logogram")
    w("  (a hapax can satisfy both; counted in each).  Prediction: long cult")
    w("  COMPOUNDS (R364) vs short admin PNs -> different length / suffix.")
    w("")
    hapax_cult = [t for t in hapax if ctx_tags[t]["cult"]]
    hapax_admin = [t for t in hapax if ctx_tags[t]["admin"]]
    hapax_neither = [t for t in hapax if not ctx_tags[t]["cult"]
                     and not ctx_tags[t]["admin"]]

    def mini_sig(types):
        if not types:
            return None
        return class_signature(types, freq, sign_freq, total_signs,
                               bg_freq, total_bg, rare_threshold,
                               ref_bg, ref_total_bg, ref_member_freq)

    sc = mini_sig(hapax_cult)
    sa = mini_sig(hapax_admin)
    sn = mini_sig(hapax_neither)
    w(f"  CULT-context hapax   : {len(hapax_cult)}")
    w(f"  ADMIN-context hapax  : {len(hapax_admin)}")
    w(f"  neither (unmarked)   : {len(hapax_neither)}")
    w("")
    w(f"  {'metric':<32s}{'CULT-hap':>10s}{'ADMIN-hap':>10s}{'neither':>10s}")
    for key, lab, fmt in [
        ("mean_len", "mean length", "{:.3f}"),
        ("frac_suffix_core", "frac suffix {TE,RO,NE,SE}", "{:.3f}"),
        ("frac_suffix_all", "frac 8-suffix", "{:.3f}"),
        ("mean_bigram_rarity", "mean bigram rarity", "{:.3f}"),
        ("frac_forbidden_bigrams", "frac forbidden bigrams", "{:.3f}"),
        ("frac_rare_signs", "frac rare signs", "{:.3f}"),
    ]:
        cv = fmt.format(sc[key]) if sc else "-"
        av = fmt.format(sa[key]) if sa else "-"
        nv = fmt.format(sn[key]) if sn else "-"
        w(f"  {lab:<32s}{cv:>10s}{av:>10s}{nv:>10s}")
    w("")
    # significance: cult-hapax length vs admin-hapax length, permutation
    if sc and sa and len(hapax_cult) >= 5 and len(hapax_admin) >= 5:
        obs_len_gap = sc["mean_len"] - sa["mean_len"]
        merged = hapax_cult + hapax_admin
        ncult = len(hapax_cult)
        perm = []
        for _ in range(N_NULL):
            random.shuffle(merged)
            g1 = merged[:ncult]
            g2 = merged[ncult:]
            l1 = statistics.fmean([count_signs(t) for t in g1])
            l2 = statistics.fmean([count_signs(t) for t in g2])
            perm.append(l1 - l2)
        p_len = emp_p_two_sided(obs_len_gap, perm)
        w(f"  CULT vs ADMIN hapax mean-length gap : {obs_len_gap:+.3f} signs")
        w(f"    permutation two-sided p             : {p_len:.4f}  "
          f"({'SIGNIFICANT' if p_len < 0.05 else 'ns'})")
        # suffix-rate difference
        obs_suf_gap = sc["frac_suffix_core"] - sa["frac_suffix_core"]
        perm2 = []
        for _ in range(N_NULL):
            random.shuffle(merged)
            g1 = merged[:ncult]
            g2 = merged[ncult:]
            def sfrac(g):
                fins = [token_to_signs(t)[-1] for t in g if token_to_signs(t)]
                return sum(1 for x in fins if x in SUFFIX_SIGNS_CORE) / len(fins) if fins else 0.0
            perm2.append(sfrac(g1) - sfrac(g2))
        p_suf = emp_p_two_sided(obs_suf_gap, perm2)
        w(f"  CULT vs ADMIN suffix-rate gap       : {obs_suf_gap:+.3f}")
        w(f"    permutation two-sided p             : {p_suf:.4f}  "
          f"({'SIGNIFICANT' if p_suf < 0.05 else 'ns'})")
    w("")
    # show example long cult hapax vs short admin hapax
    cult_sorted = sorted(hapax_cult, key=lambda t: -count_signs(t))
    admin_sorted = sorted(hapax_admin, key=lambda t: count_signs(t))
    w("  Longest CULT-context hapax (compound candidates, R364):")
    for t in cult_sorted[:10]:
        w(f"    {t:<28s} {count_signs(t)} signs")
    w("  Shortest ADMIN-context hapax (PN candidates):")
    for t in admin_sorted[:10]:
        w(f"    {t:<28s} {count_signs(t)} signs")
    w("")

    # ---------------- 5. CLASSIFIER FEASIBILITY ----------------
    w(sub)
    w("5. CLASSIFIER FEASIBILITY -- can phonotactics separate PN from lexical?")
    w(sub)
    w("  Feature score (higher = more name-like / less lexical):")
    w("    pn_score = 0.6*length + 1.0*bigram_rarity + 1.0*sign_surprisal")
    w("               - 2.0*(ends in productive suffix)")
    w("  LABELLED SUBSET for evaluation (proxy ground truth from context, NOT")
    w("  a circular use of frequency):")
    w("    POSITIVE (likely-PN)      = ADMIN-context hapax that do NOT end in a")
    w("       productive suffix and are NOT in the cult set  (one-off receipt")
    w("       payer names on admin tablets, R345).")
    w("    NEGATIVE (likely-lexical) = RECURRING types (count>=3) that DO end in")
    w("       a productive suffix OR are in the cult/chancery set (KU-RO,KI-RO,")
    w("       SA-RA2,...) -- repeatedly-used inflected common vocabulary.")
    w("  This labelling uses CONTEXT + morphology, deliberately orthogonal to")
    w("  the pn_score features' core (rarity), though length/suffix overlap is")
    w("  unavoidable; treat the accuracy as a FEASIBILITY upper-rough estimate.")
    w("")
    CHANC = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-PA3-NU"}
    pos = []  # likely PN
    for t in hapax_admin:
        last = token_to_signs(t)[-1] if token_to_signs(t) else ""
        if last not in SUFFIX_SIGNS_ALL and t not in CULT_TOKENS:
            pos.append(t)
    neg = []  # likely lexical
    for t in recurring:
        last = token_to_signs(t)[-1] if token_to_signs(t) else ""
        if (last in SUFFIX_SIGNS_ALL) or (t in CULT_TOKENS) or (t in CHANC):
            neg.append(t)
    w(f"  labelled POSITIVE (likely-PN)      : {len(pos)}")
    w(f"  labelled NEGATIVE (likely-lexical) : {len(neg)}")
    if pos and neg:
        scored = [(pn_score(t, sign_freq, total_signs, bg_freq, total_bg, freq.get(t, 0)), 1) for t in pos] + \
                 [(pn_score(t, sign_freq, total_signs, bg_freq, total_bg, freq.get(t, 0)), 0) for t in neg]
        # find threshold maximising balanced accuracy
        thresholds = sorted({s for s, _ in scored})
        best = (0.0, None, 0.0, 0.0)
        for th in thresholds:
            tp = sum(1 for s, y in scored if s >= th and y == 1)
            fn_ = sum(1 for s, y in scored if s < th and y == 1)
            tn = sum(1 for s, y in scored if s < th and y == 0)
            fp = sum(1 for s, y in scored if s >= th and y == 0)
            tpr = tp / (tp + fn_) if (tp + fn_) else 0
            tnr = tn / (tn + fp) if (tn + fp) else 0
            bal = 0.5 * (tpr + tnr)
            if bal > best[0]:
                best = (bal, th, tpr, tnr)
        bal, th, tpr, tnr = best
        # plain accuracy at that threshold
        tp = sum(1 for s, y in scored if s >= th and y == 1)
        tn = sum(1 for s, y in scored if s < th and y == 0)
        acc = (tp + tn) / len(scored)
        # AUC (Mann-Whitney)
        pos_scores = [s for s, y in scored if y == 1]
        neg_scores = [s for s, y in scored if y == 0]
        gt = 0
        for ps in pos_scores:
            for ns_ in neg_scores:
                if ps > ns_:
                    gt += 1
                elif ps == ns_:
                    gt += 0.5
        auc = gt / (len(pos_scores) * len(neg_scores)) if pos_scores and neg_scores else 0.0
        w("")
        w(f"  best balanced-accuracy threshold    : pn_score >= {th:.3f}")
        w(f"  TPR (PN recall) / TNR (lexical rec) : {tpr:.3f} / {tnr:.3f}")
        w(f"  balanced accuracy                   : {bal:.3f}")
        w(f"  plain accuracy                      : {acc:.3f}")
        w(f"  ROC-AUC (rank separation)           : {auc:.3f}")
        w("")
        # baseline: length-only and suffix-only
        def auc_of(feature):
            ps = [feature(t) for t in pos]
            ns_ = [feature(t) for t in neg]
            g = 0
            for a in ps:
                for b in ns_:
                    if a > b:
                        g += 1
                    elif a == b:
                        g += 0.5
            return g / (len(ps) * len(ns_)) if ps and ns_ else 0.0
        auc_len = auc_of(lambda t: count_signs(t))
        auc_suf = auc_of(lambda t: 0.0 if (token_to_signs(t)[-1] in SUFFIX_SIGNS_ALL) else 1.0)
        auc_rar = auc_of(lambda t: token_bigram_rarity(t, bg_freq, total_bg, freq.get(t, 0)) or 0.0)
        auc_ssurp = auc_of(lambda t: token_mean_sign_surprisal(t, sign_freq, total_signs))
        # NON-CIRCULAR score: drop the suffix term (suffix is also a label
        # criterion for the NEGATIVE class, so its inclusion is partly circular).
        # This isolates the PHONOTACTIC-ONLY separation (length+rarity+surprisal).
        auc_nosuf = auc_of(lambda t: 0.6 * count_signs(t)
                           + 1.0 * (token_bigram_rarity(t, bg_freq, total_bg, freq.get(t, 0)) or 0.0)
                           + 1.0 * token_mean_sign_surprisal(t, sign_freq, total_signs))
        w("  Single-feature ROC-AUC (which feature carries the separation):")
        w(f"    length only             : {auc_len:.3f}")
        w(f"    suffix-absence only     : {auc_suf:.3f}  (NOTE: also a label crit.)")
        w(f"    bigram-rarity only      : {auc_rar:.3f}")
        w(f"    sign-surprisal only     : {auc_ssurp:.3f}")
        w(f"    combined pn_score       : {auc:.3f}")
        w(f"    pn_score WITHOUT suffix : {auc_nosuf:.3f}  <- non-circular estimate")
        w("")
        w(f"  The suffix-absence feature doubles as a NEGATIVE-class label")
        w(f"  criterion, so its AUC and the full pn_score AUC are partly circular.")
        w(f"  The honest feasibility number is the SUFFIX-FREE pn_score AUC "
          f"({auc_nosuf:.2f}),")
        w(f"  which rests only on length + bigram-rarity + sign-surprisal.")
        feas_auc = auc_nosuf
        if feas_auc >= 0.70:
            w(f"  -> FEASIBLE: even without the (circular) suffix feature, the")
            w(f"     phonotactic-only score separates labelled PN vs lexical with")
            w(f"     AUC {feas_auc:.2f} (>0.70).  A simple stdlib rule can strip")
            w(f"     likely-PNs from substrate-vocabulary analyses.")
        elif feas_auc >= 0.60:
            w(f"  -> PARTIALLY FEASIBLE: suffix-free AUC {feas_auc:.2f} -- usable as")
            w(f"     a SOFT prior (probabilistic down-weighting) but not a hard")
            w(f"     classifier; the suffix cue adds most of the hard-split power.")
        else:
            w(f"  -> NOT FEASIBLE on phonotactics alone: suffix-free AUC "
              f"{feas_auc:.2f}")
            w(f"     ~ chance; the separation comes almost entirely from the")
            w(f"     (label-correlated) suffix cue, not from phonotactic rarity.")
    else:
        w("  (insufficient labelled examples for a classifier evaluation)")
    w("")

    # ---------------- 6. BOTTOM LINE ----------------
    w(bar)
    w("6. BOTTOM LINE -- IS THE ONOMASTIC LAYER PHONOTACTICALLY DISTINGUISHABLE?")
    w(bar)
    genuine = [lab for (key, lab) in scalar_keys if results[key]["verdict"] == "GENUINE"]
    size_art = [lab for (key, lab) in scalar_keys if results[key]["verdict"] == "size-art"]
    w("")
    w(f"  Metrics with GENUINE hapax-vs-recurring difference (beat BOTH nulls):")
    if genuine:
        for lab in genuine:
            w(f"    + {lab}")
    else:
        w("    (none survived the size-matched control)")
    w("")
    w(f"  Metrics that LOOK different but are FREQUENCY/SIZE ARTEFACTS")
    w(f"  (beat label-shuffle but NOT the size-matched control):")
    if size_art:
        for lab in size_art:
            w(f"    - {lab}")
    else:
        w("    (none)")
    w("")
    # specific prediction read-outs
    suf_core = results["frac_suffix_core"]
    forb = results["frac_forbidden_bigrams"]
    rare = results["frac_rare_signs"]
    ttr = results["ttr_signs"]
    mlen = results["mean_len"]
    w("  Targeted predictions:")
    w(f"    (P1) PNs longer    -> mean length: hapax {sig_h['mean_len']:.2f} vs "
      f"recur {sig_r['mean_len']:.2f}; verdict {mlen['verdict']}.")
    w(f"    (P2) PNs less inflected -> suffix {{TE,RO,NE,SE}}: hapax "
      f"{100*sig_h['frac_suffix_core']:.1f}% vs recur "
      f"{100*sig_r['frac_suffix_core']:.1f}%; "
      f"direction {'CONFIRMED (less)' if suf_core['gap'] < 0 else 'OPPOSITE (more)'}, "
      f"verdict {suf_core['verdict']}.")
    w(f"    (P3) PNs more forbidden clusters -> forbidden-bigram frac: hapax "
      f"{100*sig_h['frac_forbidden_bigrams']:.1f}% vs recur "
      f"{100*sig_r['frac_forbidden_bigrams']:.1f}%; verdict {forb['verdict']}.")
    w(f"    (P4) PNs wider inventory / more rare signs -> frac rare signs: hapax "
      f"{100*sig_h['frac_rare_signs']:.1f}% vs recur "
      f"{100*sig_r['frac_rare_signs']:.1f}%; verdict {rare['verdict']}.")
    w("")
    n_genuine = len(genuine)
    w("  SYNTHESIS:")
    if n_genuine >= 3:
        w(f"  The hapax (hypothesised onomasticon) and recurring (hypothesised")
        w(f"  lexicon) layers ARE phonotactically distinguishable: {n_genuine}")
        w(f"  metrics show a difference that survives BOTH the label-shuffle and")
        w(f"  the size-matched control, so they are NOT mere frequency artefacts.")
        w(f"  This supports the R345 reading that the low-frequency tail is")
        w(f"  largely a foreign-PN onomasticon obeying different phonotactics,")
        w(f"  and the classifier (Sec.5) shows a simple stdlib score can")
        w(f"  operationally separate the layers well enough to down-weight")
        w(f"  likely-PNs in substrate-vocabulary work (R317/R421 over-reach).")
    elif n_genuine >= 1:
        w(f"  PARTIAL: {n_genuine} metric(s) survive both nulls, so the two")
        w(f"  layers are PARTIALLY distinguishable -- there is a real residual")
        w(f"  phonotactic-class signal, but most apparent hapax-vs-recurring")
        w(f"  contrast is a frequency/size artefact (it vanishes under the")
        w(f"  size-matched control).  The onomastic layer is detectable as a")
        w(f"  SOFT prior, not a clean categorical split.")
    else:
        w(f"  NEGATIVE: NO metric survives the size-matched control.  Every")
        w(f"  apparent hapax-vs-recurring phonotactic difference is explained by")
        w(f"  the trivial fact that hapax are rarer / the hapax type-set is")
        w(f"  larger (more sign-inventory coverage by sheer count).  At this")
        w(f"  corpus size the onomastic layer is NOT phonotactically separable")
        w(f"  from the lexical layer by these metrics -- a caution against using")
        w(f"  hapax-status as a proxy for PN-hood without independent evidence.")
    w("")
    w(bar)
    w("END R432")
    w(bar)

    OUT_PATH.write_text("\n".join(_LINES) + "\n", encoding="utf-8")
    # console echo of headline numbers for the orchestrator
    print(f"WROTE {OUT_PATH}")
    print(f"N_hapax={len(hapax)} N_recurring={len(recurring)} N_middle={len(middle)}")
    print(f"GENUINE metrics ({len(genuine)}): {genuine}")
    print(f"size-artefact metrics: {size_art}")
    print(f"hapax mean_len={sig_h['mean_len']:.2f} recur mean_len={sig_r['mean_len']:.2f}")
    print(f"hapax suffix_core={sig_h['frac_suffix_core']:.3f} "
          f"recur suffix_core={sig_r['frac_suffix_core']:.3f}")
    print(f"hapax forbidden_bg={sig_h['frac_forbidden_bigrams']:.3f} "
          f"recur forbidden_bg={sig_r['frac_forbidden_bigrams']:.3f}")


if __name__ == "__main__":
    main()
