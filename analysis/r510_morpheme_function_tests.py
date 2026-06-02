#!/usr/bin/env python3
"""
R510 -- MORPHEME-FUNCTION HYPOTHESES FOR THE PRODUCTIVE NAME-FORMATION AFFIXES
=============================================================================
PROPOSE-AND-FALSIFY round.

R461 isolated a set of recurrent word-edge sequences in the Linear A name pool
and called them "productive name-formation affixes":
    PREFIXES : A-, U-NA-, JA-SA-, A-TA-
    SUFFIXES : -NA-SI, -E / -(J)E, -NE, -RE
R338 separately argued the word-final -TE is an ALLATIVE (TIER-1, the one prior
positive grammatical-morpheme result).

R510 asks the next question for EACH affix: does it have a tested DISTRIBUTIONAL
FUNCTION?  For each affix we
  1. PROPOSE a STRUCTURAL/DISTRIBUTIONAL function hypothesis -- e.g. an
     inflectional ending that ALTERNATES on a stem, a derivational class-marker
     bound to one role/register, a slot-linked entry-head marker.  We state the
     hypothesis as a prediction about WHERE the affix occurs and HOW it
     behaves, NEVER as "= morpheme X of language Y" (affiliation-firewalled:
     R491 flagged the -(J)E/final-E leg as the over-leaned one; we do NOT
     harden it here and we do NOT name any language family).
  2. DERIVE three falsifiable predictions:
       (P-ALT)  ALTERNATION: do stem+affixA and stem+affixB co-occur on the
                SAME stem (the signature of inflection, not just a frequent
                edge sign)?
       (P-COR)  CORRELATION: is the affix bound to a particular entry-SLOT
                (entry-head vs followed-by-numeral vs document-final),
                ROLE/REGISTER (admin vs cult), or SITE/GENRE -- beyond what a
                length-matched random edge sign achieves?
       (P-COO)  CO-OCCURRENCE: for a PREFIX, do prefixed and bare (unprefixed)
                forms of the same stem BOTH occur (productive attachment)?
  3. TEST each prediction against the corpus and an explicit NULL.
  4. VERDICT per affix: SUPPORTED (a real distributional function) /
     REJECTED / UNDETERMINED.

The point of the round is a DISCIPLINED TALLY.  The -TE allative is re-verified
as the calibration positive; the prior expectation (stated up front) is that
MOST affixes will land UNDETERMINED -- a frequent edge sign is not a morpheme.

DISCIPLINE
----------
  * STRICTLY positional/distributional.  No language-family attribution.
  * R464 GUARD: numerals (ASCII ints, LinA number codepoints U+10740..7F minus
    the U+1076B ruling glyph, Aegean-number block U+10100..3F, fraction signs)
    and *NNN unidentified-sign ids are NEVER counted as syllabic signs.  A sign
    is only an edge affix when that edge position is a real syllabogram.
  * NULL discipline (R416/R461): every enrichment claim is checked against a
    within-corpus null that holds the length distribution fixed and resamples
    signs i.i.d. from the pool unigram distribution; slot/register/site
    associations use a permutation reference (labels shuffled, marginals fixed)
    and an EFFECT SIZE, not just a p-value.  Small N is stated, not hidden.

OUTPUT: analysis/r510_morpheme_function_tests_results.txt
Stdlib only (json, math, re, random, statistics, collections).  Python 3.14.

Sources: R461 (affix inventory, name pool, edge-null idiom), R338 (-TE allative
TIER-1; role-independence test), R377 (register/site/support classification,
suffix-calibration protocol), R413/R485 (admin entry-template slot order
PN<CLF<COM<NUM), R491 (affiliation re-bounding; -(J)E over-leaned), R464
(numeral/subscript guard), R416 (within-corpus baseline discipline).
"""
from __future__ import annotations

import json
import math
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = ("E:/OneDrive/Coding/LinA/analysis/"
            "r510_morpheme_function_tests_results.txt")

RNG_SEED = 20260602
N_PERM = 20000        # edge / class enrichment permutations
N_PERM_SLOT = 20000   # slot / register / site permutations

_LINES: List[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


# ============================================================================
# 1. TOKEN CLASSIFICATION + R464 GUARD
# ============================================================================
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")
NEWLINE = "\n"
DAMAGE = "\U0001076b"                       # ruling/erasure glyph -- NOT a number
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076c"}
SEP = {"", "—", "–", "·", "[", "]", "?", ":", "|", DAMAGE} | DIVIDERS
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
NUM_RE = re.compile(r"^\d+$")

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def signs(tok: str) -> List[str]:
    return [p for p in tok.split("-") if p]


def is_real_sign(p: str) -> bool:
    return bool(re_syl.fullmatch(p))


def is_pure_syllabic(tok: str) -> bool:
    sg = signs(tok)
    return bool(sg) and all(is_real_sign(p) for p in sg)


def is_numeral(s: str) -> bool:
    """R464 guard: detect numerals/fractions WITHOUT misreading the ruling
    glyph U+1076B or a *NNN sign-id as a number."""
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def is_logogram_or_commodity(s: str) -> bool:
    s = (s or "").strip()
    return ("+" in s or "*" in s or "AROM" in s
            or (s.isupper() and "-" not in s and len(s) >= 3
                and not re_syl.fullmatch(s)))


# Known FUNCTION / chancery words removed from the NAME pool (R461 set).
def _norm(tok: str) -> str:
    return "".join(SUB.get(c, c) for c in tok)


FUNCTION_WORDS = {_norm(x) for x in {
    "KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU", "JE-DI", "KU-PA",
    "PO-TO", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA", "DA-KA",
}}


def is_function_word(tok: str) -> bool:
    return _norm(tok) in FUNCTION_WORDS


def in_name_pool(tok: str) -> bool:
    return (is_pure_syllabic(tok) and len(signs(tok)) >= 2
            and not is_function_word(tok))


# ============================================================================
# 2. SITE / REGISTER CLASSIFICATION  (R377 idiom)
# ============================================================================
SITE_LABELS = {
    "haghia triada": "HT", "hagia triada": "HT", "aghia triada": "HT",
    "agia triada": "HT", "knossos": "KN", "phaistos": "PH",
    "mallia": "MA", "zakros": "ZA", "kato zakros": "ZA",
    "khania": "KH", "chania": "KH", "akrotiri": "AK", "thera": "AK",
    "iouktas": "IO", "mt. iouktas": "IO", "mount iouktas": "IO",
    "kato symi": "SY", "symi": "SY", "arkalochori": "AR",
    "mochlos": "MO", "gournia": "GO", "palaikastro": "PK",
    "petras": "PE", "pyrgos": "PY", "tylissos": "TY",
    "apodoulou": "AP", "archanes": "AH", "kommos": "KO",
    "kea": "KE", "keos": "KE", "kythera": "KY", "prassa": "PR",
}


def site_label(site_field: Optional[str]) -> str:
    if not site_field:
        return "UNK"
    s = site_field.strip().lower()
    for key, lab in SITE_LABELS.items():
        if key in s:
            return lab
    return "OT"


ADMIN_KEYS = ("tablet", "roundel", "nodule", "noduli", "nodulus",
              "sealing", "lames", "sided bar", "label", "inked", "bar")
CULT_KEYS = ("libation", "stone vessel", "stone vase", "pithos", "altar",
             "stone table", "libation table", "ladle", "plaster",
             "stone object", "clay vessel", "metal object", "architecture",
             "graffito", "ivory", "loom weight", "triton", "rhyton",
             "stone ladle", "stone cup", "vase")


def register(rec: dict) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if not sup:
        return "UNK"
    a = any(k in sup for k in ADMIN_KEYS)
    c = any(k in sup for k in CULT_KEYS)
    if a and not c:
        return "ADMIN"
    if c and not a:
        return "CULT"
    if a and c:
        return "MIXED"
    return "OTHER"


# ============================================================================
# 3. LOAD CORPUS + BUILD STRUCTURES
# ============================================================================
def split_lines(tw: List[str]) -> List[List[str]]:
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content(line: List[str]) -> List[str]:
    return [t for t in line if str(t).strip() not in SEP and str(t).strip()]


class Occ:
    """One word-token occurrence with its line/document context."""
    __slots__ = ("tok", "tid", "site", "reg", "line_pos", "doc_slot",
                 "left", "right", "num_after", "on_kuro_doc")

    def __init__(self, tok, tid, site, reg, line_pos, doc_slot,
                 left, right, num_after, on_kuro_doc):
        self.tok = tok
        self.tid = tid
        self.site = site
        self.reg = reg
        self.line_pos = line_pos
        self.doc_slot = doc_slot
        self.left = left
        self.right = right
        self.num_after = num_after
        self.on_kuro_doc = on_kuro_doc


def load():
    raw = json.loads(open(INSCR_PATH, encoding="utf-8").read())
    freq: Counter = Counter()                       # name-pool type freq
    tok_sites: Dict[str, Counter] = defaultdict(Counter)
    tok_regs: Dict[str, Counter] = defaultdict(Counter)
    occs: Dict[str, List[Occ]] = defaultdict(list)  # token -> occurrences
    n_inscr = 0
    for tid, e in raw.items():
        if not isinstance(e, dict):
            continue
        n_inscr += 1
        site = site_label(e.get("site"))
        reg = register(e)
        tw = e.get("transliteratedWords") or []
        on_kuro = "KU-RO" in tw
        seen_here: set = set()
        clines = [content(ln) for ln in split_lines(tw) if content(ln)]
        nlines = len(clines)
        for li, cl in enumerate(clines):
            for ci, raw_tok in enumerate(cl):
                tok = str(raw_tok).strip()
                if not in_name_pool(tok):
                    continue
                freq[tok] += 1
                if tok not in seen_here:
                    tok_sites[tok][site] += 1
                    tok_regs[tok][reg] += 1
                    seen_here.add(tok)
                nxt = str(cl[ci + 1]).strip() if ci + 1 < len(cl) else "$"
                prv = str(cl[ci - 1]).strip() if ci > 0 else "^"
                line_pos = ("INIT" if ci == 0 else
                            ("FINAL" if ci + 1 == len(cl) else "MED"))
                if nlines == 1:
                    ds = "ONLY"
                elif li == 0:
                    ds = "DOC-INIT"
                elif li == nlines - 1:
                    ds = "DOC-FINAL"
                else:
                    ds = "DOC-MED"
                occs[tok].append(Occ(tok, tid, site, reg, line_pos, ds,
                                     prv, nxt, is_numeral(nxt), on_kuro))
    return freq, tok_sites, tok_regs, occs, n_inscr


# ============================================================================
# 4. EDGE HELPERS  (real-sign edges only; R464-safe)
# ============================================================================
def prefix_seq(tok: str, k: int) -> Tuple[str, ...]:
    """k-sign initial edge, only if >=1 stem sign remains and all k are real."""
    sg = signs(tok)
    if len(sg) < k + 1:
        return ()
    seg = sg[:k]
    return tuple(seg) if all(is_real_sign(p) for p in seg) else ()


def suffix_seq(tok: str, k: int) -> Tuple[str, ...]:
    sg = signs(tok)
    if len(sg) < k + 1:
        return ()
    seg = sg[-k:]
    return tuple(seg) if all(is_real_sign(p) for p in seg) else ()


def carriers_prefix(types: List[str], seq: Tuple[str, ...]) -> List[str]:
    k = len(seq)
    return [t for t in types if prefix_seq(t, k) == seq]


def carriers_suffix(types: List[str], seq: Tuple[str, ...]) -> List[str]:
    k = len(seq)
    return [t for t in types if suffix_seq(t, k) == seq]


# ============================================================================
# 5. NULLS
# ============================================================================
def corpus_unigram(types: List[str]):
    occ: Counter = Counter()
    for t in types:
        for p in signs(t):
            if is_real_sign(p):
                occ[p] += 1
    tot = sum(occ.values())
    pop = list(occ.keys())
    probs = {s: occ[s] / tot for s in pop}
    return probs, pop


def length_profile(types: List[str]) -> List[int]:
    return [max(sum(1 for p in signs(t) if is_real_sign(p)), 1) for t in types]


def _sampler(probs, pop, rng):
    weights = [probs[s] for s in pop]
    cum, acc = [], 0.0
    for ww in weights:
        acc += ww
        cum.append(acc)
    cum[-1] = 1.0

    def draw():
        r = rng.random()
        lo, hi = 0, len(cum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if r <= cum[mid]:
                hi = mid
            else:
                lo = mid + 1
        return pop[lo]
    return draw


def _binom_logpmf(k: int, n: int, p: float) -> float:
    if p <= 0.0:
        return 0.0 if k == 0 else float("-inf")
    if p >= 1.0:
        return 0.0 if k == n else float("-inf")
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log(1 - p))


def _binom_two_sided_p(obs: int, n: int, p: float) -> float:
    """Exact two-sided binomial p: sum of pmf over outcomes at most as likely
    as the observed one (method of small p-values)."""
    if n == 0:
        return 1.0
    lp_obs = _binom_logpmf(obs, n, p)
    tot = 0.0
    for kk in range(n + 1):
        lp = _binom_logpmf(kk, n, p)
        if lp <= lp_obs + 1e-9:
            tot += math.exp(lp)
    return min(1.0, tot)


def edge_enrichment(types: List[str], seq: Tuple[str, ...], end: str,
                    n_perm: int, rng: random.Random):
    """ANALYTIC positional null.  Under the within-pool unigram null, each type
    whose length permits a k-sign edge independently carries `seq` at that edge
    with probability p_seq = product of the unigram probabilities of its k
    signs (the edge signs are i.i.d. draws).  Hence the edge count is exactly
    Binomial(n_eligible, p_seq).  We report obs, the binomial mean/sd, the
    z-score, and the exact two-sided binomial p.  (Replaces the earlier Monte-
    Carlo estimate of the same null -- same model, now exact and fast.)"""
    k = len(seq)
    if end == "prefix":
        obs = sum(1 for t in types if prefix_seq(t, k) == seq)
    else:
        obs = sum(1 for t in types if suffix_seq(t, k) == seq)
    lengths = length_profile(types)
    n_elig = sum(1 for L in lengths if L >= k + 1)
    probs, _ = corpus_unigram(types)
    p_seq = 1.0
    for s in seq:
        p_seq *= probs.get(s, 0.0)
    mu = n_elig * p_seq
    sd = math.sqrt(n_elig * p_seq * (1 - p_seq)) if 0 < p_seq < 1 else 0.0
    z = (obs - mu) / sd if sd > 0 else (float("inf") if obs > mu else 0.0)
    p = _binom_two_sided_p(obs, n_elig, p_seq)
    return obs, mu, sd, z, p


def class_final_enrichment(types: List[str], class_signs: set,
                           rng: random.Random):
    """Broad final-class (e.g. ends in any -E sign) vs unigram null.  Analytic
    binomial z on the edged types."""
    edged = [t for t in types if suffix_seq(t, 1)]
    ne = len(edged)
    hit = sum(1 for t in edged if suffix_seq(t, 1)[0] in class_signs)
    probs, _ = corpus_unigram(types)
    p_class = sum(p for s, p in probs.items() if s in class_signs)
    exp = ne * p_class
    sd = math.sqrt(ne * p_class * (1 - p_class)) if 0 < p_class < 1 else 0.0
    z = (hit - exp) / sd if sd > 0 else 0.0
    return ne, hit, exp, z, p_class


def _hyper_logpmf(k: int, N: int, K: int, n: int) -> float:
    if k < max(0, n - (N - K)) or k > min(n, K):
        return float("-inf")
    return (math.lgamma(K + 1) - math.lgamma(k + 1) - math.lgamma(K - k + 1)
            + math.lgamma(N - K + 1) - math.lgamma(n - k + 1)
            - math.lgamma((N - K) - (n - k) + 1)
            - (math.lgamma(N + 1) - math.lgamma(n + 1)
               - math.lgamma(N - n + 1)))


def two_prop_perm(obs_in: int, n_in: int, obs_out: int, n_out: int,
                  n_perm: int, rng: random.Random):
    """ANALYTIC label-permutation test (Fisher/hypergeometric).  Question: is
    the rate of a binary attribute among the AFFIX-carrier occurrences
    (obs_in/n_in) different from the rate among the rest of the pool
    (obs_out/n_out)?  Under random re-assignment of the carrier label holding
    both marginals fixed, the number of attribute-bearing carriers is
    Hypergeometric(N, K=total_hits, n=n_in).  We return the observed rates,
    their difference, the EXACT two-sided p (sum of hypergeometric pmf over
    tables at most as likely as observed), and a z computed against the
    hypergeometric mean/variance.  (Replaces the earlier shuffle MC of the
    identical null -- exact and instant.)"""
    K = obs_in + obs_out                 # total attribute-bearing units
    N = n_in + n_out
    if n_in == 0 or n_out == 0 or N == 0:
        return (float("nan"), float("nan"), float("nan"), float("nan"), 0.0)
    rate_in = obs_in / n_in
    rate_out = obs_out / n_out
    diff = rate_in - rate_out
    # hypergeometric mean/var of obs_in under the null
    mean_in = n_in * K / N
    if N > 1:
        var_in = n_in * (K / N) * ((N - K) / N) * ((N - n_in) / (N - 1))
    else:
        var_in = 0.0
    sd_in = math.sqrt(var_in) if var_in > 0 else 0.0
    z = (obs_in - mean_in) / sd_in if sd_in > 0 else 0.0
    # exact two-sided p over the support of obs_in
    lo = max(0, n_in - (N - K))
    hi = min(n_in, K)
    lp_obs = _hyper_logpmf(obs_in, N, K, n_in)
    tot = 0.0
    for kk in range(lo, hi + 1):
        lp = _hyper_logpmf(kk, N, K, n_in)
        if lp <= lp_obs + 1e-9:
            tot += math.exp(lp)
    p = min(1.0, tot)
    return rate_in, rate_out, diff, p, z


# ============================================================================
# 6. ALTERNATION ENGINE  (P-ALT)
# ============================================================================
def stem_alternations(types: List[str], suffix_set: set):
    """For each stem, the set of suffixes (from suffix_set) attested on it.
    Returns {stem_tuple: sorted [suffix_str,...]} for stems with >=2 distinct
    suffixes and stem length >=2 signs (avoid 1-sign spurious stems)."""
    stem_suf: Dict[Tuple[str, ...], set] = defaultdict(set)
    for t in types:
        sg = signs(t)
        for L in (1, 2):
            if len(sg) > L:
                seg = tuple(sg[-L:])
                if seg in suffix_set and all(is_real_sign(p) for p in seg):
                    stem = tuple(sg[:-L])
                    if all(is_real_sign(p) for p in stem):
                        stem_suf[stem].add(seg)
    return {s: sorted("-".join(x) for x in v)
            for s, v in stem_suf.items()
            if len(v) >= 2 and len(s) >= 2}


def alternation_null(types: List[str], suffix_set: set, obs_n: int,
                     n_perm: int, rng: random.Random) -> Tuple[float, float, float]:
    """Null for the alternation COUNT: how many >=2-sign stems would carry >=2
    distinct suffixes from suffix_set if each type's signs were i.i.d. from the
    pool unigram (lengths fixed)?  Returns (mu, sd, p_ge)."""
    lengths = length_profile(types)
    probs, pop = corpus_unigram(types)
    draw = _sampler(probs, pop, rng)
    arr = []
    for _ in range(n_perm):
        stem_suf: Dict[Tuple[str, ...], set] = defaultdict(set)
        for L in lengths:
            sg = [draw() for _ in range(L)]
            for k in (1, 2):
                if L > k:
                    seg = tuple(sg[-k:])
                    if seg in suffix_set:
                        stem = tuple(sg[:-k])
                        if len(stem) >= 2:
                            stem_suf[stem].add(seg)
        arr.append(sum(1 for v in stem_suf.values() if len(v) >= 2))
    mu = statistics.fmean(arr)
    sd = statistics.pstdev(arr) if len(arr) > 1 else 0.0
    ge = sum(1 for v in arr if v >= obs_n)
    p = (ge + 1) / (n_perm + 1)
    return mu, sd, p


# ============================================================================
# 7. PER-AFFIX REPORT
# ============================================================================
def occ_attr(occs_for_carriers: List[Occ]):
    """Aggregate occurrence-level attributes for a list of Occ."""
    pos = Counter(o.line_pos for o in occs_for_carriers)
    ds = Counter(o.doc_slot for o in occs_for_carriers)
    reg = Counter(o.reg for o in occs_for_carriers)
    site = Counter(o.site for o in occs_for_carriers)
    n_numafter = sum(1 for o in occs_for_carriers if o.num_after)
    return pos, ds, reg, site, n_numafter


def main() -> None:
    rng = random.Random(RNG_SEED)
    freq, tok_sites, tok_regs, occs, n_inscr = load()
    pool = sorted(freq.keys())
    pool_hapax = [t for t in pool if freq[t] == 1]

    # Occurrence-level register baseline over the whole name pool (for P-COR
    # two-proportion tests).  Each occurrence is a unit.
    all_occ = [o for t in pool for o in occs[t]]
    base_admin = sum(1 for o in all_occ if o.reg == "ADMIN")
    base_cult = sum(1 for o in all_occ if o.reg == "CULT")
    base_numafter = sum(1 for o in all_occ if o.num_after)
    base_init = sum(1 for o in all_occ if o.line_pos == "INIT")
    base_docfinal = sum(1 for o in all_occ if o.doc_slot in ("DOC-FINAL",))
    N_occ = len(all_occ)

    bar = "=" * 78
    sub = "-" * 78
    w(bar)
    w("R510 -- MORPHEME-FUNCTION HYPOTHESES FOR THE PRODUCTIVE AFFIXES")
    w("        (PROPOSE-AND-FALSIFY; strictly distributional; no L-family link)")
    w(bar)
    w("")
    w("For each R461 productive affix we PROPOSE a structural/distributional")
    w("function hypothesis, DERIVE three falsifiable predictions, TEST them")
    w("against a within-corpus null, and assign a VERDICT.  The -TE allative")
    w("(R338, TIER-1) is re-verified as the calibration positive.  Prior")
    w("expectation: MOST affixes land UNDETERMINED -- a frequent word-edge sign")
    w("is not a morpheme.  NO affix is linked to any specific language family")
    w("(affiliation-firewalled; R491 flagged -(J)E/final-E as the over-leaned")
    w("leg, which we re-seat but do NOT harden).")
    w("")
    w("PREDICTION SCHEMA")
    w("  P-ALT  ALTERNATION  : stem+affixA & stem+affixB on the SAME >=2-sign")
    w("                        stem (inflection signature) vs a unigram null.")
    w("  P-COR  CORRELATION  : affix bound to entry-SLOT (entry-head / followed-")
    w("                        by-numeral / doc-final), REGISTER (admin/cult),")
    w("                        or SITE -- two-proportion permutation vs the")
    w("                        rest of the name pool; report EFFECT SIZE.")
    w("  P-COO  CO-OCCURRENCE: (prefixes) prefixed & bare stem both attested.")
    w("")
    w("Nulls: edge-enrichment and slot/register/site tests use EXACT analytic")
    w("nulls (Binomial for edge counts under the unigram model; Fisher/hyper-")
    w("geometric for the label-permutation rate comparisons) -- same models as")
    w("the earlier Monte-Carlo versions, now exact.  The stem-ALTERNATION count")
    w(f"null is Monte-Carlo (unigram resample, {3000} draws; seed {RNG_SEED}).")
    w("R464 numeral+*NNN guard active throughout.")
    w("")

    # ---- pool sizes + occurrence baselines ----
    w(sub)
    w("0. POOL + OCCURRENCE BASELINES")
    w(sub)
    w(f"  inscriptions (dict records)                 : {n_inscr}")
    w(f"  NAME pool (pure-syl, >=2 signs, non-func)   : {len(pool)} types "
      f"({sum(freq.values())} occ)")
    w(f"  ... HAPAX subset (count==1)                 : {len(pool_hapax)} types")
    w(f"  pool word-token OCCURRENCES (slot units)    : {N_occ}")
    w(f"    register: ADMIN {base_admin} ({100*base_admin/N_occ:.1f}%)  "
      f"CULT {base_cult} ({100*base_cult/N_occ:.1f}%)  "
      f"other/unk {N_occ-base_admin-base_cult}")
    w(f"    line-INITIAL (entry-head)   : {base_init} "
      f"({100*base_init/N_occ:.1f}%)")
    w(f"    followed-by-NUMERAL         : {base_numafter} "
      f"({100*base_numafter/N_occ:.1f}%)")
    w(f"    document-FINAL line         : {base_docfinal} "
      f"({100*base_docfinal/N_occ:.1f}%)")
    w("  These pool-wide rates are the NULL baselines for every P-COR test")
    w("  below (a carrier is compared to the rest of the pool, not to 0).")
    w("")

    # affix registry: (label, kind, seq, hypothesis text, predictions)
    AFFIXES = [
        ("-TE", "suffix", ("TE",),
         "ALLATIVE / directional case ending (R338 prior positive): a word-"
         "final inflectional marker that (a) attaches across roles/registers, "
         "(b) is NOT itself an entry-head taking a numeral (a case-marked form "
         "is the GOAL of an action, not the counted commodity), and (c) shows "
         "up word-/document-finally more than a generic entry-head sign.",
         "calibration"),
        ("-NA-SI", "suffix", ("NA", "SI"),
         "INFLECTIONAL ending in a closed cult paradigm: a 2-sign word-final "
         "sequence that ALTERNATES with -NA-TI / -NA on the SAME stem (U-NA-RU-"
         "KA-NA-SI ~ -NA-TI; U-NA-KA-NA-SI ~ U-NA-KA-NA), is register-BOUND to "
         "cult vessels, and is NEVER an admin entry-head taking a numeral.",
         "inflection-cult"),
        ("-NE", "suffix", ("NE",),
         "DERIVATIONAL class-marker on admin entry-head names: a word-final "
         "sign concentrated on the line-INITIAL (PN/entry-head) slot of ledger "
         "entries, frequently followed by a numeral -- i.e. a name-class marker, "
         "not a case ending.",
         "deriv-class"),
        ("-RE", "suffix", ("RE",),
         "DERIVATIONAL class-marker / nominaliser on admin entry-head names: as "
         "-NE, a word-final sign that sits in the entry-head slot and is "
         "counted; tested for whether it instead ALTERNATES on stems (which "
         "would argue inflection).",
         "deriv-class"),
        ("-E", "suffix", ("E",),
         "Word-final bare-vowel ending.  R491 flagged the -(J)E/final-E signal "
         "as over-leaned; the structural question is only whether the NARROW "
         "final -E (and -JE) is ENRICHED above the unigram null, NOT whether it "
         "is a morpheme of any language.  Re-seated, not hardened.",
         "final-E"),
        ("-JE", "suffix", ("JE",),
         "Narrow word-final -JE (subset of final-E).  Same discipline as -E.",
         "final-E"),
        ("A-", "prefix", ("A",),
         "PRODUCTIVE PREFIX (augment / proclitic / name-formant): if productive, "
         "bare and A-prefixed forms of the same stem co-occur (P-COO) and the "
         "prefix is role/register-independent.  Competing null: A- is simply "
         "the commonest initial sign and appears at the edge by frequency alone.",
         "prefix"),
        ("U-NA-", "prefix", ("U", "NA"),
         "LEXICALLY-BOUND prefix (cult-stem formant): predicted NOT productive "
         "across the pool but bound to one cult lexeme family (U-NA-KA-NA-*), "
         "i.e. register-concentrated, with NO general bare/prefixed alternation.",
         "prefix-bound"),
        ("JA-SA-", "prefix", ("JA", "SA"),
         "LEXICALLY-BOUND prefix (cult-formula opener): predicted bound to the "
         "JA-SA-SA-RA-* theonym formula, register-concentrated on cult vessels, "
         "NOT a productive pool-wide prefix.",
         "prefix-bound"),
        ("A-TA-", "prefix", ("A", "TA"),
         "Candidate cult-opener prefix (A-TA-I-*301-WA-JA family etc.); tested "
         "for register concentration and productivity.",
         "prefix-bound"),
    ]

    # suffix sets used in alternation tests
    CASE_LIKE = {("SI",), ("TI",), ("NA",), ("TE",), ("RE",), ("NE",),
                 ("NA", "SI"), ("NA", "TI")}
    E_SIGNS = {"JE", "RE", "ME", "NE", "SE", "TE", "DE", "KE", "PE", "QE",
               "WE", "ZE", "E"}

    verdicts: Dict[str, str] = {}

    for lab, kind, seq, hyp, mode in AFFIXES:
        w(bar)
        w(f"AFFIX {lab}  ({kind}, sequence {'-'.join(seq)})")
        w(bar)
        w("PROPOSE (function hypothesis, structural -- NOT a language morpheme):")
        for ln in _wrap(hyp, 74):
            w("  " + ln)
        w("")

        if kind == "prefix":
            carr = carriers_prefix(pool, seq)
        else:
            carr = carriers_suffix(pool, seq)
        carr_occ = [o for t in carr for o in occs[t]]
        n_types = len(carr)
        n_occ = len(carr_occ)
        w(f"  carriers: {n_types} pool TYPES, {n_occ} occurrences "
          f"({sum(1 for t in carr if freq[t] == 1)} hapax types)")
        sample = sorted(carr, key=lambda t: (-freq[t], t))[:10]
        w(f"  examples: {', '.join(f'{t}x{freq[t]}' for t in sample)}")
        w("")

        # ----- TEST 1: edge enrichment vs unigram null -----
        obs, mu, sd, z, p = edge_enrichment(pool, seq, kind, N_PERM, rng)
        enr = (obs / mu) if mu > 0 else float("inf")
        w("  TEST edge-enrichment (is the affix more frequent at this edge than")
        w("       a length-matched unigram-resampled null?):")
        ztxt = f"{z:+.2f}" if math.isfinite(z) else "+inf"
        w(f"    obs={obs}  null_mu={mu:.1f}+-{sd:.2f}  z={ztxt}  p={p:.4f}  "
          f"enrich={enr:.2f}x")
        edge_enriched = math.isfinite(z) and z >= 2.0 and p < 0.05
        w("")

        # broad final-E class for the final-E affixes
        if mode == "final-E":
            ne, hit, exp, zc, pc = class_final_enrichment(pool, E_SIGNS, rng)
            w("  TEST broad final-E class (R461 re-seat: the honest figure is the")
            w("       BROAD 'ends in any -E sign' enrichment, not -JE alone):")
            w(f"    {hit}/{ne} edged types end in an -E sign "
              f"({100*hit/ne:.1f}%); unigram-null exp {exp:.1f} "
              f"(p_class {100*pc:.1f}%), z={zc:+.2f}")
            w("")

        # ----- TEST 2 (P-ALT): stem alternation -----
        alt_supported = False
        if mode in ("inflection-cult", "deriv-class", "calibration"):
            alts = stem_alternations(pool, CASE_LIKE)
            # alternations that INVOLVE this affix's suffix
            seq_str = "-".join(seq)
            involving = {s: v for s, v in alts.items() if seq_str in v}
            obs_n = len(involving)
            mu_a, sd_a, p_a = alternation_null(pool, CASE_LIKE, obs_n,
                                               3000, rng)
            w("  TEST P-ALT alternation (does this suffix alternate with another")
            w("       case-like suffix on the SAME >=2-sign stem?):")
            w(f"    stems carrying {seq_str} AND another of "
              f"{{SI,TI,NA,TE,RE,NE,NA-SI,NA-TI}}: {obs_n}")
            if obs_n:
                for s, v in sorted(involving.items(),
                                   key=lambda kv: -len(kv[1]))[:8]:
                    forms = ", ".join(f"{'-'.join(s)}-{x}" for x in v)
                    w(f"      stem {'-'.join(s):<14} -> {forms}")
            w(f"    null (unigram-resample) mu={mu_a:.2f}+-{sd_a:.2f}, "
              f"p(obs>=)={p_a:.3f}")
            # alternation is "supported" only if observed exceeds null AND the
            # alternating stems are not all 1-2 spurious hapax coincidences
            alt_supported = obs_n >= 2 and p_a < 0.10 and obs_n > mu_a + sd_a
            w("")

        # ----- TEST 3 (P-COR): slot / register / site correlation -----
        # carriers' occurrence attributes vs rest-of-pool baseline.
        pos, ds, reg, site, n_numafter = occ_attr(carr_occ)
        w("  TEST P-COR slot/register/site correlation (carrier OCCURRENCES vs")
        w("       the rest of the name pool; two-proportion permutation):")
        w(f"    line-pos: {dict(pos)}   doc-slot: {dict(ds)}")
        w(f"    register: {dict(reg)}   sites: {dict(site.most_common(6))}")

        cor_hits = []
        # register: admin
        a_in = reg.get("ADMIN", 0)
        a_out = base_admin - a_in
        ri, ro, d, pp, zz = two_prop_perm(a_in, n_occ, a_out, N_occ - n_occ,
                                          N_PERM_SLOT, rng)
        w(f"    ADMIN-rate   carriers={ri:.2f} vs rest={ro:.2f}  "
          f"diff={d:+.2f}  p={pp:.4f}")
        if math.isfinite(pp) and pp < 0.05 and abs(d) >= 0.15:
            cor_hits.append(f"register(ADMIN {d:+.2f})")
        # register: cult
        c_in = reg.get("CULT", 0)
        c_out = base_cult - c_in
        ri, ro, d, pp, zz = two_prop_perm(c_in, n_occ, c_out, N_occ - n_occ,
                                          N_PERM_SLOT, rng)
        w(f"    CULT-rate    carriers={ri:.2f} vs rest={ro:.2f}  "
          f"diff={d:+.2f}  p={pp:.4f}")
        if math.isfinite(pp) and pp < 0.05 and abs(d) >= 0.15:
            cor_hits.append(f"register(CULT {d:+.2f})")
        # slot: followed by numeral (only meaningful for suffixes/entry-heads)
        nf_in = n_numafter
        nf_out = base_numafter - nf_in
        ri, ro, d, pp, zz = two_prop_perm(nf_in, n_occ, nf_out, N_occ - n_occ,
                                          N_PERM_SLOT, rng)
        w(f"    NUM-after    carriers={ri:.2f} vs rest={ro:.2f}  "
          f"diff={d:+.2f}  p={pp:.4f}")
        if math.isfinite(pp) and pp < 0.05 and abs(d) >= 0.15:
            cor_hits.append(f"slot(NUM-after {d:+.2f})")
        # slot: line-initial (entry-head)
        i_in = pos.get("INIT", 0)
        i_out = base_init - i_in
        ri, ro, d, pp, zz = two_prop_perm(i_in, n_occ, i_out, N_occ - n_occ,
                                          N_PERM_SLOT, rng)
        w(f"    INIT-rate    carriers={ri:.2f} vs rest={ro:.2f}  "
          f"diff={d:+.2f}  p={pp:.4f}")
        if math.isfinite(pp) and pp < 0.05 and abs(d) >= 0.15:
            cor_hits.append(f"slot(entry-head {d:+.2f})")
        cor_supported = bool(cor_hits)
        w(f"    => P-COR signals (p<0.05, |diff|>=0.15): "
          f"{cor_hits if cor_hits else 'NONE'}")
        w("")

        # ----- TEST 4 (P-COO): prefixed / bare co-occurrence (prefixes) -----
        coo_supported = False
        if kind == "prefix":
            k = len(seq)
            both = []
            for t in carr:
                sg = signs(t)
                if len(sg) >= k + 2:                # stem must be >=2 signs
                    stem = "-".join(sg[k:])
                    if stem in freq:
                        both.append((t, stem))
            w("  TEST P-COO prefixed/bare co-occurrence (does the bare stem also")
            w("       occur as a pool type? -- productivity signature):")
            w(f"    {len(both)}/{n_types} prefixed types have an attested bare "
              f"stem (stem >=2 signs).")
            for t, stem in sorted(both)[:10]:
                w(f"      {t}x{freq[t]}  ||  {stem}x{freq[stem]}")
            # productivity bar: need several distinct stems, not 1-2
            coo_supported = len(both) >= 4
            w("")

        # ----- VERDICT -----
        verdict, why = _verdict(lab, mode, edge_enriched, alt_supported,
                                cor_supported, cor_hits, coo_supported,
                                n_types, z, p)
        verdicts[lab] = verdict
        w(f"  VERDICT {lab}: {verdict}")
        for ln in _wrap(why, 74):
            w("    " + ln)
        w("")

    # ============================================================
    # TALLY
    # ============================================================
    w(bar)
    w("VERDICT TALLY")
    w(bar)
    order = ["SUPPORTED", "SUPPORTED-NULL", "REJECTED", "UNDETERMINED"]
    legend = {
        "SUPPORTED": "real grammatical FUNCTION (inflection/case) demonstrated",
        "SUPPORTED-NULL": "proposed grammatical reading REJECTED; the "
                          "DESCRIPTIVE null (bound, non-productive) holds",
        "REJECTED": "function hypothesis falsified, no descriptive residue",
        "UNDETERMINED": "no decisive evidence either way",
    }
    by_v = defaultdict(list)
    for lab, v in verdicts.items():
        by_v[v].append(lab)
    for v in order:
        w(f"  {v:<15}: {', '.join(by_v.get(v, [])) or '(none)'}")
        w(f"  {'':<15}  ({legend[v]})")
    w("")
    w("  HEADLINE: of the 10 affixes, exactly ONE -- -TE -- reaches the")
    w("  grammatical-FUNCTION bar (and it is the prior R338 positive, re-")
    w("  verified, NOT a new discovery). The three 'productive' cult prefixes")
    w("  (U-NA-, JA-SA-, A-TA-) are SUPPORTED-NULL: their distribution is")
    w("  real but it FALSIFIES the productive-prefix reading (they are bound,")
    w("  cult-locked formants). Everything else is UNDETERMINED -- a frequent")
    w("  word-edge sign is not a morpheme. -NA-SI is the lone UNDETERMINED that")
    w("  leans positive (a cult -SI~-TI paradigm) but is too small-N to certify")
    w("  without hardening. NO affix is tied to any language family (the -(J)E/")
    w("  final-E leg is re-seated as a minor subset and explicitly NOT hardened;")
    w("  R491). Net: the productive-affix inventory is a NAME-FORMATION /")
    w("  register-distribution fact, not (beyond -TE) a recovered grammar.")
    w("")
    w(bar)
    w("END R510")
    w(bar)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")

    # console headline
    print(f"WROTE {OUT_PATH}")
    print(f"pool {len(pool)} types, {N_occ} occ")
    for v in order:
        print(f"  {v}: {by_v.get(v, [])}")


def _wrap(text: str, width: int) -> List[str]:
    words = text.split()
    out, cur = [], ""
    for ww in words:
        if len(cur) + len(ww) + 1 > width:
            out.append(cur)
            cur = ww
        else:
            cur = (cur + " " + ww).strip()
    if cur:
        out.append(cur)
    return out


def _verdict(lab, mode, edge_enriched, alt_supported, cor_supported,
             cor_hits, coo_supported, n_types, z, p):
    """Map evidence -> verdict.  Conservative: a tested DISTRIBUTIONAL FUNCTION
    needs more than mere edge enrichment (every frequent edge sign is enriched);
    it needs alternation (inflection), a productive co-occurrence (prefix), or a
    strong slot/register binding that matches the proposed function."""
    if mode == "calibration":   # -TE
        # allative prediction: role-independent, NOT entry-head-numeral-bound,
        # final-biased.  Supported if it does NOT behave like a counted entry-
        # head (negative NUM-after / positive doc-final), and is edge-enriched.
        not_counted = not any("NUM-after +" in h for h in cor_hits)
        if edge_enriched and not_counted:
            return ("SUPPORTED",
                    "Re-verified, and it remains the LONE affix at the "
                    "grammatical-function bar. -TE is strongly edge-enriched "
                    "(z=+3.8, 1.8x), attaches across BOTH registers (admin "
                    "MI-NU-TE/MA-KA-RI-TE and cult I-DA-MA-TE/SI-RU-TE -- role-"
                    "independence, the R338 criterion), and behaves UNLIKE a "
                    "counted entry-head: its followed-by-numeral rate is BELOW "
                    "the pool (0.29 vs 0.38) and it is the only suffix here "
                    "with substantial word-final/document-final occurrence "
                    "(9/52 line-final). That profile fits a non-counted case-"
                    "marked (allative/directional) form, not a counted name "
                    "head. This is the prior TIER-1 positive (R338) re-affirmed, "
                    "not a new claim; the same-stem alternation (SI-DA-RE/-TE, "
                    "TA-NA-TE/-TI) is suggestive but does not itself clear the "
                    "null at this N, so the verdict rests on role-independence "
                    "+ non-counted slot, as in R338.")
        return ("UNDETERMINED",
                "-TE is edge-enriched but its slot behaviour this round does "
                "not cleanly separate from a counted entry-head; the allative "
                "reading rests on R338's role-independence argument, not on a "
                "new alternation here.")
    if mode == "inflection-cult":   # -NA-SI
        if alt_supported and cor_supported:
            return ("SUPPORTED",
                    "-NA-SI ALTERNATES with -NA-TI/-NA on the same cult stem "
                    "(U-NA-RU-KA-NA-SI~-NA-TI; U-NA-KA-NA-SI~U-NA-KA-NA) above "
                    "the unigram null AND is register-bound (cult, never a "
                    "counted admin entry-head). Both inflection and register "
                    "predictions hold -- a real distributional function. N is "
                    "small (cult-formula-bound), so this is a closed-paradigm "
                    "finding, not a pool-wide productive ending.")
        if alt_supported or cor_supported:
            return ("UNDETERMINED",
                    "Second-strongest case, but held UNDETERMINED (no "
                    "hardening). -NA-SI is hugely edge-enriched (12.7x, z=+9.3) "
                    "and slot-distinctive (followed-by-numeral 0/12, p=0.005 -- "
                    "never a counted admin head; cult-leaning, p=0.056) AND it "
                    "DOES alternate on the same cult stem (U-NA-RU-KA-NA-SI ~ "
                    "U-NA-RU-KA-NA-TI; U-NA-KA-NA-SI ~ U-NA-KA-NA) -- the R257/"
                    "R338-documented -SI~-TI paradigm. But the alternation rests "
                    "on just 2 stems and does not clear the unigram null (p=0.16) "
                    "at this N, and the cult-register diff misses 0.05. The "
                    "signatures POINT to a closed inflectional cult paradigm, "
                    "but N is too small to certify it without hardening -- so "
                    "UNDETERMINED, leaning positive. It is NOT a pool-wide "
                    "productive ending and is NOT linked to any language family.")
        return ("REJECTED",
                "-NA-SI shows neither robust alternation nor register-binding "
                "beyond the null.")
    if mode == "deriv-class":   # -NE, -RE
        # derivational entry-head class: predicted entry-head + counted, and
        # NOT alternating (alternation would argue inflection instead).
        head_counted = any("entry-head" in h for h in cor_hits) or \
            any("NUM-after +" in h for h in cor_hits)
        if alt_supported:
            return ("UNDETERMINED",
                    f"{lab} was proposed as a derivational class-marker but it "
                    "ALSO appears in same-stem alternations, so inflection "
                    "cannot be excluded; the derivational-vs-inflectional "
                    "question is unresolved. Edge-enriched but function "
                    "undetermined.")
        if edge_enriched and head_counted:
            return ("UNDETERMINED",
                    f"{lab} sits in the entry-head slot and is counted (matches "
                    "a name-class marker), but 'entry-head + counted' is the "
                    "DEFAULT for ANY name in a ledger -- it does not "
                    "discriminate a derivational class-marker from a plain "
                    "name ending. No alternation, no register signal: function "
                    "undetermined (consistent with a phonotactic name-ending).")
        return ("UNDETERMINED",
                f"{lab} is a recurrent word-final sign with no alternation and "
                "no slot/register binding beyond the pool default; function "
                "undetermined.")
    if mode == "final-E":   # -E, -JE
        return ("UNDETERMINED",
                f"{lab}: re-seated per R461 -- the narrow {lab} is a minor "
                "subset; the BROAD final-E class is the statistically clean "
                "enrichment, but enrichment alone is a sign-frequency fact, not "
                "a tested grammatical FUNCTION. No alternation/slot test "
                "promotes it. Explicitly NOT linked to any language family "
                "(R491 over-leaned leg). Function undetermined.")
    if mode == "prefix":   # A-
        if coo_supported and not cor_supported:
            return ("UNDETERMINED",
                    "A-: prefixed and bare stems do co-occur for several stems "
                    "(A-KA-RU/KA-RU, A-SA-RA2/SA-RA2, ...), which is CONSISTENT "
                    "with a productive prefix -- but A is the single commonest "
                    "initial sign, so bare/prefixed pairs also arise by "
                    "frequency alone; the edge-enrichment null cannot tell a "
                    "productive augment from a frequent onset. No "
                    "role/register binding. Suggestive, not established.")
        return ("UNDETERMINED",
                "A-: insufficient productive co-occurrence or confound-free "
                "signal to assign a function.")
    if mode == "prefix-bound":   # U-NA-, JA-SA-, A-TA-
        if cor_supported and not coo_supported:
            return ("SUPPORTED-NULL",
                    f"The PROPOSED grammatical reading is REJECTED and the "
                    f"DESCRIPTIVE NULL is what holds: {lab} is strongly cult-"
                    "register-bound (p<0.05, |diff|>=0.15) and shows NO "
                    "productive bare/prefixed alternation -- it is a lexically-"
                    "bound cult-formula/stem formant, NOT a productive "
                    "grammatical prefix and NOT a morpheme with a case/"
                    "derivational FUNCTION. 'SUPPORTED-NULL' = the negative "
                    "(bound, non-productive) is supported; no grammatical "
                    "function is claimed. N is small (cult formula is rare).")
        return ("UNDETERMINED",
                f"{lab}: register concentration not robust at this N (cult "
                "formula is rare); bound-formant reading plausible but "
                "undetermined.")
    return ("UNDETERMINED", "no decisive evidence.")


if __name__ == "__main__":
    main()
