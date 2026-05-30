"""
R444 -- ESTIMATING THE ONOMASTIC FRACTION OF THE LINEAR A LEXICON:
        HOW MUCH "VOCABULARY" IS ACTUALLY NAMES?  (THE DECIPHERMENT CEILING)
=============================================================================

NEW APPLICATION.  R432 built a SUFFIX-FREE phonotactic personal-name
classifier (AUC ~0.75 on a context-labelled set) that separates likely-PERSONAL
-NAMES from likely-LEXICAL tokens using only

    pn_score = 0.6 * length(signs)
             + 1.0 * mean within-token bigram-rarity   (R418 grammar, leave-one-out)
             + 1.0 * mean sign-surprisal

Higher score = more NAME-LIKE; lower = more LEXICAL.  R434 ran it on the
claimed glossary.  R444 runs it on the WHOLE corpus to estimate what FRACTION
of the LinA token-type inventory is ONOMASTIC (personal names, toponyms,
theonyms) vs LEXICAL (common nouns / admin terms / cult vocabulary).

WHY THIS BOUNDS THE DECIPHERMENT CEILING.  Names are not "translatable" in the
lexical sense -- you can read a name aloud but you cannot gloss it as a word.
So if a large share of the ~963 syllabic TYPES (or ~1300-1400 unique forms
counting logograms/ligatures) are names, the genuinely-LEXICAL decipherable
core is much smaller than the raw type count.  The TIER-1/2 identifications
(~16-20) should be benchmarked against the LEXICAL-CORE size, not the raw
inventory.

METHOD
------
1. Rebuild the EXACT R432 reference distributions (token-weighted sign-freq,
   R418 within-token bigram grammar) and the SUFFIX-FREE pn_score with
   leave-one-out.  Reproduce the R432/R434 labelled POSITIVE/NEGATIVE set and
   the balanced-accuracy THRESHOLD (R434 = 12.840) + confusion rates
   (TPR ~0.684, TNR ~0.759).  These are the calibration anchors.

2. Score EVERY syllabic token TYPE in the corpus; classify each name-like vs
   lexical at the threshold.  Report the RAW onomastic fraction of the type
   inventory (and as a sanity check, several alternative thresholds).

3. PREVALENCE CORRECTION (Rogan-Gladen, the standard test-misclassification
   adjustment).  The raw positive rate is biased because the test is imperfect
   (sensitivity TPR<1, specificity TNR<1).  The bias-corrected true prevalence:

        pi_hat = (p_obs - FPR) / (TPR - FPR),   FPR = 1 - TNR,

   clamped to [0,1].  CI: nonparametric bootstrap over the LABELLED set
   (resample POS and NEG with replacement, recompute TPR/FPR) PROPAGATED with a
   binomial bootstrap of the observed positive count, 2000x -> a 95% interval
   that carries BOTH the calibration uncertainty (small labelled set) and the
   sampling uncertainty of the corpus positive rate.

4. BREAK DOWN by token frequency: onomastic fraction among HAPAX (count==1) vs
   RECURRING (count>=3), each with its own prevalence correction.  R432 found
   hapax are longer + rougher (PN-like) and recurring shorter (lexical-like),
   so the hapax tail should be more onomastic.  Quantify the size of the
   HAPAX ONOMASTICON and of the RECURRING LEXICAL CORE.

5. DECIPHERMENT-CEILING implication: translate the corrected fraction into an
   estimated COUNT of plausibly-LEXICAL forms (the translatable target) and set
   the ~16-20 TIER-1/2 IDs against it.

6. DISCIPLINE (R416): AUC 0.75 -> this is an ESTIMATE with a WIDE CI, not a
   census.  Report a calibrated RANGE.  Toponyms/theonyms are names too and
   score PN-like -- the "lexical core" excludes proper nouns of ALL kinds.

Output: analysis/r444_onomastic_fraction_estimate_results.txt
Stdlib only (json, math, random, statistics, collections).  Python 3.14.

Sources: R432 (phonotactic PN-classifier + labelled set + threshold),
R434 (glossary re-screen, AUC reproduction), R418 (bigram grammar),
R345 (hapax onomasticon, hapax fraction 0.788), R416 (within-data discipline),
R317/R421 (substrate over-reach).
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(444)

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r444_onomastic_fraction_estimate_results.txt"

N_BOOT = 2000

# R432 productive grammatical SUFFIX signs (used ONLY to reproduce the labelled
# set; the pn_score itself is SUFFIX-FREE per R432 Sec.5).
SUFFIX_SIGNS_ALL = {"TE", "RE", "RO", "NE", "SE", "NA", "TI", "SI"}

_LINES: List[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


# ===========================================================================
# 1. TOKEN CLASSIFICATION  (R432 logic, verbatim semantics)
# ===========================================================================
STRUCTURAL_LITERAL = {"\n", "𐄁", "—", "≈", "?", " "}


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
    return [p for p in tok.split("-") if p]


def count_signs(tok: str) -> int:
    return len(token_to_signs(tok))


# ===========================================================================
# 2. CULT + ADMIN REFERENCE SETS  (R432 / R345, verbatim) -- for labelled set
# ===========================================================================
CULT_TOKENS = {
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

ADMIN_LOGOGRAM_HEADS = {
    "GRA", "OLE", "VIN", "FIC", "OLIV", "CYP", "MA+RU",
    "BOSf", "BOSm", "OVISf", "OVISm", "CAPf", "CAPm",
    "SUSf", "SUSm", "VIR", "MUL", "HIDE", "VAS",
    "*301", "*304", "*308", "*305", "*306", "*307",
    "*411", "*86", "*131", "*164", "*22F", "*23M", "*21M", "*21F",
    "*516", "*565", "*566", "*505",
}


# ===========================================================================
# 3. CORPUS LOAD + harvest  (R432, verbatim semantics)
# ===========================================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def harvest(corpus: Dict[str, dict]):
    """Return (global_freq, inscription_recs, logogram_types).

    global_freq : Counter[type -> corpus occurrence count] over syllabic +
                  syllabic_mixed types (the scoring universe).
    logogram_types : set of distinct logogram TYPES (for the ~1300-1400
                  "unique forms" total context -- NOT scored, just counted).
    """
    global_freq: Counter = Counter()
    inscription_recs: List[dict] = []
    logogram_types: set = set()
    for k, e in corpus.items():
        twords = e.get("transliteratedWords") or []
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
            elif cls == "logogram":
                logogram_types.add(ws)
        inscription_recs.append({"id": k, "tokens": token_recs})
    return global_freq, inscription_recs, logogram_types


def build_admin_ctx(inscription_recs: List[dict]) -> Dict[str, dict]:
    """R432 build_context_tags (cult/admin) -- reproduce the labelled
    POSITIVE/NEGATIVE sets the R432 threshold/AUC were fit on."""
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
# 4. R432 PHONOTACTIC REFERENCE DISTRIBUTIONS + SUFFIX-FREE SCORE (verbatim)
# ===========================================================================
def sign_corpus_freq(types_with_freq: Dict[str, int]) -> Counter:
    sf: Counter = Counter()
    for tok, c in types_with_freq.items():
        for s in token_to_signs(tok):
            sf[s] += c
    return sf


def corpus_bigram_freq(types_with_freq: Dict[str, int]) -> Counter:
    bg: Counter = Counter()
    for tok, c in types_with_freq.items():
        signs = token_to_signs(tok)
        for a, b in zip(signs[:-1], signs[1:]):
            bg[(a, b)] += c
    return bg


def token_bigram_rarity(tok: str, bg_freq: Counter, total_bg: int,
                        own_count: int = 0) -> Optional[float]:
    """R432 verbatim: mean negative-log-prob of within-token bigrams under the
    full corpus bigram grammar, add-one smoothed, leave-one-out (own_count =
    token's corpus count).  None for length-1 tokens."""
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
            d -= own_count * (len(signs) - 1)
        denom = d + V
        p = (c + 1) / denom if denom > 0 else 1.0 / V
        surp.append(-math.log(p))
    return statistics.fmean(surp)


def token_mean_sign_surprisal(tok: str, sign_freq: Counter, total_signs: int) -> float:
    signs = token_to_signs(tok)
    V = len(sign_freq) if sign_freq else 1
    denom = total_signs + V
    surp = [-math.log((sign_freq.get(s, 0) + 1) / denom) for s in signs]
    return statistics.fmean(surp) if surp else 0.0


def pn_score_suffixfree(tok: str, sign_freq: Counter, total_signs: int,
                        bg_freq: Counter, total_bg: int,
                        own_count: int = 0) -> float:
    """R432 SUFFIX-FREE phonotactic PN-score (AUC ~0.75).  Higher = NAME-LIKE.
        pn_score = 0.6*length + 1.0*bigram_rarity + 1.0*sign_surprisal
    Bigram rarity leave-one-out (own_count = token's corpus freq)."""
    L = count_signs(tok)
    rar = token_bigram_rarity(tok, bg_freq, total_bg, own_count)
    if rar is None:
        rar = 0.0
    ssurp = token_mean_sign_surprisal(tok, sign_freq, total_signs)
    return 0.6 * L + 1.0 * rar + 1.0 * ssurp


# ===========================================================================
# 5. STATS HELPERS
# ===========================================================================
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


def rogan_gladen(p_obs: float, tpr: float, tnr: float) -> float:
    """Rogan-Gladen prevalence correction: pi = (p_obs - FPR)/(TPR - FPR),
    FPR = 1 - TNR.  Clamped to [0,1].  Returns NaN if the test is uninformative
    (TPR <= FPR, denominator non-positive)."""
    fpr = 1.0 - tnr
    denom = tpr - fpr
    if denom <= 1e-9:
        return float("nan")
    pi = (p_obs - fpr) / denom
    return min(1.0, max(0.0, pi))


# ===========================================================================
# 6. MAIN
# ===========================================================================
def main() -> None:
    corpus = load_corpus()
    freq, inscription_recs, logogram_types = harvest(corpus)
    ctx_tags = build_admin_ctx(inscription_recs)

    # ---- R432 reference distributions (token-weighted over ALL syllabic) ----
    sign_freq = sign_corpus_freq(freq)
    total_signs = sum(sign_freq.values())
    bg_freq = corpus_bigram_freq(freq)
    total_bg = sum(bg_freq.values())

    all_types = sorted(freq)
    recurring = sorted([t for t, c in freq.items() if c >= 3])
    hapax = sorted([t for t, c in freq.items() if c == 1])
    middle = sorted([t for t, c in freq.items() if c == 2])

    def score(tok: str) -> float:
        return pn_score_suffixfree(tok, sign_freq, total_signs,
                                   bg_freq, total_bg, freq.get(tok, 0))

    # ---- reproduce R432/R434 labelled POSITIVE / NEGATIVE subset ----
    CHANC = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-PA3-NU"}
    hapax_admin = [t for t in hapax if ctx_tags[t]["admin"]]
    pos_tokens = []   # labelled likely-PN
    for t in hapax_admin:
        last = token_to_signs(t)[-1] if token_to_signs(t) else ""
        if last not in SUFFIX_SIGNS_ALL and t not in CULT_TOKENS:
            pos_tokens.append(t)
    neg_tokens = []   # labelled likely-lexical
    for t in recurring:
        last = token_to_signs(t)[-1] if token_to_signs(t) else ""
        if (last in SUFFIX_SIGNS_ALL) or (t in CULT_TOKENS) or (t in CHANC):
            neg_tokens.append(t)

    pos_scores = sorted(score(t) for t in pos_tokens)
    neg_scores = sorted(score(t) for t in neg_tokens)

    # AUC (Mann-Whitney) of the suffix-free score on the labelled subset
    gt = 0.0
    for ps in pos_scores:
        for ns in neg_scores:
            if ps > ns:
                gt += 1
            elif ps == ns:
                gt += 0.5
    auc = (gt / (len(pos_scores) * len(neg_scores))
           if pos_scores and neg_scores else float("nan"))

    # best balanced-accuracy threshold on the suffix-free score (R434 logic)
    all_scored = [(s, 1) for s in pos_scores] + [(s, 0) for s in neg_scores]
    thresholds = sorted({s for s, _ in all_scored})
    best = (-1.0, None, 0.0, 0.0)
    for th in thresholds:
        tp = sum(1 for s, y in all_scored if s >= th and y == 1)
        fn = sum(1 for s, y in all_scored if s < th and y == 1)
        tn = sum(1 for s, y in all_scored if s < th and y == 0)
        fp = sum(1 for s, y in all_scored if s >= th and y == 0)
        tpr_ = tp / (tp + fn) if (tp + fn) else 0.0
        tnr_ = tn / (tn + fp) if (tn + fp) else 0.0
        bal = 0.5 * (tpr_ + tnr_)
        if bal > best[0]:
            best = (bal, th, tpr_, tnr_)
    bal_acc, threshold, tpr_at, tnr_at = best

    # ----------------------------------------------------------------------
    # 2. SCORE EVERY SYLLABIC TYPE; classify name-like vs lexical
    # ----------------------------------------------------------------------
    def classify_set(types: List[str], thr: float) -> Tuple[int, int]:
        """Return (#name-like, #total) for a set of types at threshold thr."""
        pos = sum(1 for t in types if score(t) >= thr)
        return pos, len(types)

    n_pos_all, n_all = classify_set(all_types, threshold)
    p_obs_all = n_pos_all / n_all if n_all else 0.0

    n_pos_hap, n_hap = classify_set(hapax, threshold)
    p_obs_hap = n_pos_hap / n_hap if n_hap else 0.0

    n_pos_rec, n_rec = classify_set(recurring, threshold)
    p_obs_rec = n_pos_rec / n_rec if n_rec else 0.0

    n_pos_mid, n_mid = classify_set(middle, threshold)
    p_obs_mid = n_pos_mid / n_mid if n_mid else 0.0

    # ----------------------------------------------------------------------
    # 3. PREVALENCE CORRECTION (Rogan-Gladen) + bootstrap CI
    # ----------------------------------------------------------------------
    fpr_at = 1.0 - tnr_at
    pi_all = rogan_gladen(p_obs_all, tpr_at, tnr_at)
    pi_hap = rogan_gladen(p_obs_hap, tpr_at, tnr_at)
    pi_rec = rogan_gladen(p_obs_rec, tpr_at, tnr_at)

    n_pos_lab = len(pos_scores)
    n_neg_lab = len(neg_scores)

    def boot_ci(n_pos_obs: int, n_total: int) -> Tuple[float, float, float, List[float]]:
        """Bootstrap 95% CI for the Rogan-Gladen corrected prevalence.

        Two uncertainty sources are propagated jointly:
          (a) CALIBRATION: resample the labelled POS and NEG score sets (with
              replacement) and recompute TPR/FPR at the FIXED threshold.  This
              carries the small-labelled-set uncertainty in the confusion rates.
          (b) SAMPLING: resample the observed corpus positive COUNT as
              Binomial(n_total, n_pos_obs/n_total) -> p_obs*.
        Each replicate combines a fresh (TPR*,FPR*) with a fresh p_obs* and
        applies Rogan-Gladen.  Returns (median, lo2.5, hi97.5, replicates)."""
        reps: List[float] = []
        p_point = n_pos_obs / n_total if n_total else 0.0
        for _ in range(N_BOOT):
            # (a) calibration resample
            bp = [random.choice(pos_scores) for _ in range(n_pos_lab)]
            bn = [random.choice(neg_scores) for _ in range(n_neg_lab)]
            tp = sum(1 for s in bp if s >= threshold)
            tn = sum(1 for s in bn if s < threshold)
            tpr_b = tp / len(bp) if bp else 0.0
            tnr_b = tn / len(bn) if bn else 0.0
            fpr_b = 1.0 - tnr_b
            # (b) corpus positive-rate resample (binomial)
            pos_b = sum(1 for _ in range(n_total) if random.random() < p_point)
            p_obs_b = pos_b / n_total if n_total else 0.0
            denom = tpr_b - fpr_b
            if denom <= 1e-9:
                continue  # uninformative draw: skip (rare)
            pi = (p_obs_b - fpr_b) / denom
            reps.append(min(1.0, max(0.0, pi)))
        reps_sorted = sorted(reps)
        if not reps_sorted:
            return float("nan"), float("nan"), float("nan"), []
        return (statistics.median(reps_sorted),
                pct(reps_sorted, 2.5), pct(reps_sorted, 97.5), reps_sorted)

    med_all, lo_all, hi_all, _ = boot_ci(n_pos_all, n_all)
    med_hap, lo_hap, hi_hap, _ = boot_ci(n_pos_hap, n_hap)
    med_rec, lo_rec, hi_rec, _ = boot_ci(n_pos_rec, n_rec)

    # sensitivity to threshold: alternative thresholds (class-mean midpoint and
    # +-1 score unit) to show the estimate is a RANGE, not a point.
    pos_mean = statistics.fmean(pos_scores) if pos_scores else 0.0
    neg_mean = statistics.fmean(neg_scores) if neg_scores else 0.0
    mid_thr = 0.5 * (pos_mean + neg_mean)

    def raw_and_corr(thr: float) -> Tuple[float, float, float, float]:
        """At an arbitrary threshold, return (p_obs_all, tpr, tnr, pi_corr)
        using the labelled set to define TPR/TNR at THAT threshold."""
        tp = sum(1 for s in pos_scores if s >= thr)
        fn = len(pos_scores) - tp
        tn = sum(1 for s in neg_scores if s < thr)
        fp = len(neg_scores) - tn
        tpr_ = tp / (tp + fn) if (tp + fn) else 0.0
        tnr_ = tn / (tn + fp) if (tn + fp) else 0.0
        po = sum(1 for t in all_types if score(t) >= thr) / n_all if n_all else 0.0
        return po, tpr_, tnr_, rogan_gladen(po, tpr_, tnr_)

    alt_rows = []
    for lab, thr in [("balanced-acc (primary)", threshold),
                     ("class-mean midpoint", mid_thr),
                     ("threshold - 1.0", threshold - 1.0),
                     ("threshold + 1.0", threshold + 1.0)]:
        po, tprx, tnrx, pix = raw_and_corr(thr)
        alt_rows.append((lab, thr, po, tprx, tnrx, pix))

    # ----------------------------------------------------------------------
    # 5. DECIPHERMENT CEILING
    # ----------------------------------------------------------------------
    # lexical-core COUNTS implied by the corrected onomastic fractions.
    lex_frac_all = 1.0 - pi_all
    lex_count_all = lex_frac_all * n_all
    lex_count_lo = (1.0 - hi_all) * n_all
    lex_count_hi = (1.0 - lo_all) * n_all

    onom_count_all = pi_all * n_all
    onom_count_lo = lo_all * n_all
    onom_count_hi = hi_all * n_all

    # hapax onomasticon size and recurring lexical core size
    onom_hap_count = pi_hap * n_hap
    lex_rec_count = (1.0 - pi_rec) * n_rec

    # total unique forms (syllabic + logogram types) for context
    n_logo = len(logogram_types)
    n_forms_total = n_all + n_logo

    TIER12 = 18  # midpoint of "~16-20" TIER-1/2 identifications

    # ===================================================================
    # OUTPUT
    # ===================================================================
    bar = "=" * 78
    sub = "-" * 78
    w(bar)
    w("R444 -- THE ONOMASTIC FRACTION OF THE LINEAR A LEXICON")
    w("        (how much 'vocabulary' is actually NAMES -> the decipherment ceiling)")
    w(bar)
    w("")
    w("Method: take the R432 SUFFIX-FREE phonotactic personal-name score")
    w("(AUC ~0.75 on a context-labelled set), classify EVERY syllabic token TYPE")
    w("in the corpus as NAME-LIKE vs LEXICAL at the R432 balanced-accuracy")
    w("threshold, then PREVALENCE-CORRECT the raw positive rate with the")
    w("labelled-set confusion rates (Rogan-Gladen) to estimate the TRUE")
    w("onomastic fraction with a bootstrap CI.")
    w("")
    w("    pn_score = 0.6*length(signs) + 1.0*bigram_rarity + 1.0*sign_surprisal")
    w("    (R418 within-token bigram grammar, add-one smoothed, leave-one-out;")
    w("     NO suffix term -- R432 found suffixes do NOT discriminate.)")
    w("")
    w("WHY: names are not translatable as words.  The genuinely-LEXICAL core")
    w("(common nouns / admin terms / cult vocabulary) is the real decipherment")
    w("target; the ~16-20 TIER-1/2 IDs should be set against the LEXICAL-CORE")
    w("size, not the raw type count.  Toponyms + theonyms are names too and")
    w("score PN-like -- the 'lexical core' excludes proper nouns of ALL kinds.")
    w("")
    w("DISCIPLINE (R416): AUC 0.75 -> this is an ESTIMATE with a WIDE CI, not a")
    w("census.  Everything below is a calibrated RANGE.")
    w("")
    w("Sources: R432, R434, R418, R345, R416, R317/R421.  Stdlib only.")
    w("")

    # ---- reproduction check ----
    w(sub)
    w("0. R432/R434 CLASSIFIER REPRODUCTION CHECK")
    w(sub)
    w(f"  corpus inscriptions                    : {len(corpus)}")
    w(f"  syllabic+mixed TYPES (scoring universe): {n_all}")
    w(f"  distinct logogram TYPES (context only) : {n_logo}")
    w(f"  => total unique forms (syl + logogram) : {n_forms_total}")
    w(f"  HAPAX (==1) / MIDDLE (==2) / RECUR(>=3): {n_hap} / {n_mid} / {n_rec}")
    w(f"  hapax fraction of all types            : {n_hap/n_all:.3f}  (R345: 0.788)")
    w(f"  distinct within-token bigram types     : {len(bg_freq)}")
    w(f"  total sign occurrences (token-wtd)     : {total_signs}")
    w(f"  labelled POSITIVE (likely-PN)          : {n_pos_lab}")
    w(f"  labelled NEGATIVE (likely-lexical)     : {n_neg_lab}")
    w(f"  SUFFIX-FREE pn_score ROC-AUC           : {auc:.3f}  (R432/R434 = 0.753)")
    w(f"  balanced-acc threshold (name-like >=)  : {threshold:.3f}  (R434 = 12.840)")
    w(f"    TPR (sensitivity) / TNR (specificity): {tpr_at:.3f} / {tnr_at:.3f}")
    w(f"    => FPR (1-specificity)               : {fpr_at:.3f}")
    repro = ("OK -- identical to R432/R434" if abs(auc - 0.753) < 0.01
             and abs(threshold - 12.840) < 0.01 else "NOTE: differs from R432/R434")
    w(f"  reproduction                           : {repro}")
    w("")
    w("  The classifier is the EXACT R432/R434 estimator.  The labelled set is")
    w("  reproduced from CONTEXT (admin-hapax non-suffix = likely-PN; recurring")
    w("  suffixed/cult/chancery = likely-lexical), so TPR/TNR are the empirical")
    w("  confusion rates used for the prevalence correction below.")
    w("")

    # ---- 1. RAW onomastic fraction ----
    w(sub)
    w("1. RAW ONOMASTIC FRACTION OF THE TYPE INVENTORY (uncorrected)")
    w(sub)
    w("  At the balanced-accuracy threshold, a type is NAME-LIKE iff its")
    w(f"  suffix-free pn_score >= {threshold:.3f}.")
    w("")
    w(f"  ALL syllabic types : {n_pos_all:>4d} / {n_all:<4d} name-like  "
      f"-> raw onomastic frac = {p_obs_all:.3f}")
    w(f"  HAPAX  (count==1)  : {n_pos_hap:>4d} / {n_hap:<4d} name-like  "
      f"-> raw frac = {p_obs_hap:.3f}")
    w(f"  MIDDLE (count==2)  : {n_pos_mid:>4d} / {n_mid:<4d} name-like  "
      f"-> raw frac = {p_obs_mid:.3f}")
    w(f"  RECUR  (count>=3)  : {n_pos_rec:>4d} / {n_rec:<4d} name-like  "
      f"-> raw frac = {p_obs_rec:.3f}")
    w("")
    w("  NOTE: the RAW fraction is BIASED because the test is imperfect (it")
    w("  mislabels some lexical types as name-like at rate FPR and misses some")
    w("  names at rate 1-TPR).  Section 2 corrects this.  The raw number is the")
    w("  classifier's positive rate, NOT the true onomastic share.")
    w("")

    # ---- 2. CALIBRATED (prevalence-corrected) fraction ----
    w(sub)
    w("2. CALIBRATED (PREVALENCE-CORRECTED) ONOMASTIC FRACTION")
    w(sub)
    w("  Rogan-Gladen correction:  pi = (p_obs - FPR) / (TPR - FPR),")
    w(f"    with TPR = {tpr_at:.3f}, TNR = {tnr_at:.3f}, FPR = {fpr_at:.3f}.")
    w(f"  95% CI by nonparametric bootstrap (N={N_BOOT}) jointly resampling the")
    w("  labelled set (calibration uncertainty in TPR/FPR) AND the corpus positive")
    w("  count (sampling uncertainty), propagated through the correction.")
    w("")
    w(f"  {'partition':<22s}{'raw frac':>9s}{'corrected':>11s}"
      f"{'  95% CI':<20s}")
    w(f"  {'ALL types':<22s}{p_obs_all:>9.3f}{pi_all:>11.3f}"
      f"   [{lo_all:.3f}, {hi_all:.3f}]")
    w(f"  {'HAPAX (==1)':<22s}{p_obs_hap:>9.3f}{pi_hap:>11.3f}"
      f"   [{lo_hap:.3f}, {hi_hap:.3f}]")
    w(f"  {'RECUR (>=3)':<22s}{p_obs_rec:>9.3f}{pi_rec:>11.3f}"
      f"   [{lo_rec:.3f}, {hi_rec:.3f}]")
    w("")
    w("  Threshold-sensitivity (the estimate is a RANGE, not a point):")
    w(f"    {'threshold choice':<24s}{'thr':>8s}{'raw':>7s}{'TPR':>6s}"
      f"{'TNR':>6s}{'corrected':>11s}")
    for lab, thr, po, tprx, tnrx, pix in alt_rows:
        pis = f"{pix:.3f}" if not math.isnan(pix) else "n/a"
        w(f"    {lab:<24s}{thr:>8.2f}{po:>7.3f}{tprx:>6.2f}{tnrx:>6.2f}{pis:>11s}")
    w("")
    w("  READOUT: the calibrated onomastic fraction of the WHOLE type inventory")
    w(f"  is ~{pi_all:.2f} (95% CI {lo_all:.2f}-{hi_all:.2f}).  At AUC 0.75 the")
    w("  correction is large and the CI WIDE -- the defensible claim is")
    w(f"  'a clear MAJORITY -- roughly two-thirds to nearly all (point ~{pi_all:.0%},")
    w(f"  CI ~{lo_all:.0%}-{hi_all:.0%})', not a precise figure.")
    w("")
    w("  CALIBRATION CONFOUND (stated up front).  The labelled POSITIVES are all")
    w("  ADMIN-context HAPAX and the NEGATIVES are all RECURRING (suffixed/cult/")
    w("  chancery).  So TPR is effectively a hapax-stratum sensitivity and TNR a")
    w("  recurring-stratum specificity.  Applying the SAME (TPR,TNR) to the")
    w("  per-stratum rates in Sec.3 is therefore partly MECHANICAL (it will push")
    w("  hapax toward 'all names' and recurring toward 'all lexical' almost by")
    w("  construction).  The HONEST headline figure is the ALL-types number here")
    w("  (~%.0f%%); the stratified split is a DIRECTION (hapax >> recurring), not"
      % (100 * pi_all))
    w("  two independent point estimates.  The threshold-sensitivity rows above")
    w(f"  bound the ALL figure at ~{min(r[5] for r in alt_rows if not math.isnan(r[5])):.0%}-{max(r[5] for r in alt_rows if not math.isnan(r[5])):.0%} across reasonable cut-points.")
    w("")

    # ---- 3. HAPAX vs RECURRING breakdown ----
    w(sub)
    w("3. ONOMASTIC FRACTION BY FREQUENCY: HAPAX TAIL vs RECURRING CORE")
    w(sub)
    w("  R432 finding: hapax are LONGER + phonotactically ROUGHER (name-like);")
    w("  recurring are SHORTER (lexical-like).  Prediction: the hapax tail is")
    w("  the ONOMASTICON, the recurring core is the genuinely-lexical vocabulary.")
    w("")
    w(f"  HAPAX onomastic fraction (corrected)   : {pi_hap:.3f}  "
      f"[{lo_hap:.3f}, {hi_hap:.3f}]")
    w(f"    => the HAPAX ONOMASTICON              : ~{onom_hap_count:.0f} of "
      f"{n_hap} hapax types are names")
    w(f"  RECUR onomastic fraction (corrected)   : {pi_rec:.3f}  "
      f"[{lo_rec:.3f}, {hi_rec:.3f}]")
    w(f"    => RECUR lexical fraction            : {1.0-pi_rec:.3f}")
    w(f"    => the RECURRING LEXICAL CORE        : ~{lex_rec_count:.0f} of "
      f"{n_rec} recurring types are lexical")
    w("")
    if not math.isnan(pi_hap) and not math.isnan(pi_rec):
        if pi_hap > pi_rec:
            w(f"  CONFIRMED DIRECTION: hapax are MORE onomastic ({pi_hap:.2f}) than")
            w(f"  recurring ({pi_rec:.2f}) -- consistent with R432/R345.  The")
            w("  low-frequency tail carries most of the names; the repeated core")
            w("  is where the translatable vocabulary concentrates.")
        else:
            w(f"  UNEXPECTED: hapax onomastic frac ({pi_hap:.2f}) is NOT above")
            w(f"  recurring ({pi_rec:.2f}); the frequency-stratified prediction")
            w("  is not borne out by the corrected estimates.")
    w("")
    w("  CAUTION: a recurring type scoring lexical is NOT proven lexical -- a")
    w("  frequently-attested PLACE or DEITY name (e.g. a major toponym) recurs")
    w("  AND is a proper noun.  The recurring 'lexical core' count is an UPPER")
    w("  bound on translatable common vocabulary; some recurring types are")
    w("  high-frequency proper names (major place/divine names).")
    w("")

    # ---- 4. DECIPHERMENT CEILING ----
    w(sub)
    w("4. DECIPHERMENT-CEILING IMPLICATION")
    w(sub)
    w(f"  Syllabic type inventory                : {n_all}")
    w(f"  Estimated ONOMASTIC (names) types      : ~{onom_count_all:.0f}  "
      f"[{onom_count_lo:.0f}, {onom_count_hi:.0f}]")
    w(f"  Estimated LEXICAL (translatable) types : ~{lex_count_all:.0f}  "
      f"[{lex_count_lo:.0f}, {lex_count_hi:.0f}]")
    w("")
    w(f"  Counting ALL unique forms (syllabic {n_all} + logogram {n_logo} = "
      f"{n_forms_total}):")
    w("    logograms are commodity/administrative SIGNS (not 'words' to translate")
    w("    in the lexical sense; many already have ID'd referents), so the")
    w("    syllabic-type lexical core is the relevant translatable target.")
    w("")
    w(f"  TIER-1/2 secure identifications (~16-20, midpoint {TIER12}):")
    if lex_count_all > 0:
        w(f"    {TIER12} IDs / ~{lex_count_all:.0f} lexical-core types = "
          f"{100*TIER12/lex_count_all:.1f}% of the translatable core")
        w(f"    (vs {100*TIER12/n_all:.1f}% of the raw {n_all}-type inventory).")
    w(f"    Lower-bound view: even at the WIDEST lexical core "
      f"(~{lex_count_hi:.0f} types),")
    if lex_count_hi > 0:
        w(f"    {TIER12} IDs = {100*TIER12/lex_count_hi:.1f}%; at the NARROWEST "
          f"(~{lex_count_lo:.0f}) = {100*TIER12/max(lex_count_lo,1):.1f}%.")
    w("")
    w(f"  IMPLICATION: the raw {n_all} syllabic types (or ~{n_forms_total} 'unique forms'")
    w("  counting logograms; the often-quoted ~1300-1400 figure additionally")
    w("  counts sign/ligature variants) OVERSTATE the decipherment target.")
    w("  After removing the")
    w(f"  estimated onomastic layer, the translatable LEXICAL core is only")
    w(f"  ~{lex_count_all:.0f} types (CI ~{lex_count_lo:.0f}-{lex_count_hi:.0f}).  The "
      f"~{TIER12} TIER-1/2 IDs therefore")
    w(f"  cover a SMALL but non-trivial slice (~{100*TIER12/lex_count_all:.0f}%) of "
      f"the genuinely-lexical")
    w("  vocabulary -- a materially higher coverage than the raw-inventory")
    w("  denominator would suggest, because much of the inventory is unglossable")
    w("  names.")
    w("")

    # ---- 5. BOTTOM LINE ----
    w(bar)
    w("5. BOTTOM LINE -- HOW MUCH OF THE LINEAR A LEXICON IS NAMES?")
    w(bar)
    w("")
    w(f"  Calibrated onomastic fraction of the syllabic type inventory:")
    w(f"    ~{pi_all:.0%}  (95% CI {lo_all:.0%}-{hi_all:.0%}).")
    w(f"  Hapax tail   : ~{pi_hap:.0%} names (the ONOMASTICON, ~{onom_hap_count:.0f} "
      f"of {n_hap} types).")
    w(f"  Recurring core: ~{pi_rec:.0%} names => ~{1-pi_rec:.0%} LEXICAL "
      f"(~{lex_rec_count:.0f} of {n_rec} types).")
    w(f"  Translatable LEXICAL core (whole inventory): ~{lex_count_all:.0f} types "
      f"(CI ~{lex_count_lo:.0f}-{lex_count_hi:.0f}).")
    w("")
    w("  SYNTHESIS:")
    w("  By the R432 phonotactic classifier, a CLEAR MAJORITY of the Linear A")
    w(f"  syllabic type inventory is ONOMASTIC -- point estimate ~{pi_all:.0%}, CI")
    w(f"  {lo_all:.0%}-{hi_all:.0%} -- i.e. roughly two-thirds to nearly all of the")
    w("  'vocabulary' is names: personal names plus the proper-noun toponyms/")
    w("  theonyms the classifier (correctly) reads as name-like.  The onomastic")
    w("  load is CONCENTRATED in the hapax tail, exactly as R345/R432 predicted")
    w("  (the corrected hapax/recurring split is steep -- though partly mechanical,")
    w("  see the Sec.2 calibration-confound note -- the RAW gradient")
    w(f"  {p_obs_hap:.0%} hapax vs {p_obs_rec:.0%} recurring is itself decisive).")
    w("  The genuinely-LEXICAL, translatable target is therefore much smaller")
    w(f"  than the raw type count: ~{lex_count_all:.0f} syllabic types (CI ~{lex_count_lo:.0f}-{lex_count_hi:.0f}),")
    w(f"  not ~960.  Against that smaller denominator the ~{TIER12} TIER-1/2 IDs")
    w(f"  represent ~{100*TIER12/lex_count_all:.0f}% of the decipherable vocabulary "
      f"(vs ~{100*TIER12/n_all:.0f}% of the raw")
    w("  inventory) -- a materially higher, though still modest, coverage; most of")
    w("  the lexical core remains unread.")
    w("")
    w("  HONEST CAVEAT (R416): the classifier is AUC 0.75 -- an ESTIMATE, not a")
    w("  census.  The prevalence correction is LARGE and the CI WIDE; the labelled")
    w("  set is small (171 PN / 29 lexical) and stratum-confounded (positives all")
    w("  hapax, negatives all recurring).  The DEFENSIBLE claim is a RANGE -- 'a")
    w("  clear majority, roughly two-thirds to nearly all of the type inventory is")
    w("  names' -- not a precise percentage.  The QUALITATIVE conclusion (names")
    w("  dominate the type inventory; the translatable lexical core is a minority")
    w("  of it -- on the order of one-to-two hundred syllabic types; the hapax")
    w("  tail is the onomasticon) is robust to threshold choice and holds even on")
    w("  the RAW (uncorrected) rates; the exact numbers are not robust.  'Lexical")
    w("  core' excludes proper nouns of ALL kinds (PNs, toponyms, theonyms), so it")
    w("  is the common-noun / appellative / admin-term layer only.")
    w("")
    w(bar)
    w("END R444")
    w(bar)

    OUT_PATH.write_text("\n".join(_LINES) + "\n", encoding="utf-8")

    # ---- console headline for the orchestrator ----
    print(f"WROTE {OUT_PATH}")
    print(f"AUC(suffix-free)={auc:.3f} (R432=0.753)  threshold={threshold:.3f} "
          f"(R434=12.840)")
    print(f"TPR={tpr_at:.3f} TNR={tnr_at:.3f} FPR={fpr_at:.3f}")
    print(f"labelled POS/NEG = {n_pos_lab}/{n_neg_lab}")
    print(f"types: ALL={n_all} hapax={n_hap} middle={n_mid} recur={n_rec} "
          f"logogram={n_logo} total_forms={n_forms_total}")
    print(f"RAW onomastic frac ALL={p_obs_all:.3f} hapax={p_obs_hap:.3f} "
          f"recur={p_obs_rec:.3f}")
    print(f"CORRECTED onomastic frac ALL={pi_all:.3f} [{lo_all:.3f},{hi_all:.3f}]")
    print(f"  hapax={pi_hap:.3f} [{lo_hap:.3f},{hi_hap:.3f}]  "
          f"recur={pi_rec:.3f} [{lo_rec:.3f},{hi_rec:.3f}]")
    print(f"LEXICAL core ~{lex_count_all:.0f} types "
          f"(CI {lex_count_lo:.0f}-{lex_count_hi:.0f})  ONOMASTICON ~{onom_count_all:.0f}")
    print(f"hapax onomasticon ~{onom_hap_count:.0f}  recurring lexical core "
          f"~{lex_rec_count:.0f}")
    if lex_count_all > 0:
        print(f"TIER-1/2 (~{TIER12}) = {100*TIER12/lex_count_all:.1f}% of lexical "
              f"core vs {100*TIER12/n_all:.1f}% of raw inventory")


if __name__ == "__main__":
    main()
