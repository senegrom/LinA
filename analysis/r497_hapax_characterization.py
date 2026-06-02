"""
==============================================================================
R497 -- CHARACTERIZING THE HAPAX LEGOMENA OF LINEAR A
        (the once-only word-types: are they names, or a long lexical tail?)
==============================================================================

WHAT THIS IS.  R461 found that ~800 of ~946 probable-name TYPES occur exactly
once (are HAPAX).  R444/R345 found the hapax stratum is the most NAME-LIKE part
of the inventory; R490 located a real OPAQUE tail and an onomastic middle.  This
round looks DIRECTLY at the hapax tail: it defines the hapax set operationally,
counts it and its token share, and COMPARES hapax vs recurring word-types on
four axes -- word LENGTH, SIGN/CELL RARITY (R486), SITE & SUPPORT/GENRE
concentration, and likelihood-of-being-a-personal-name (the R461/R471/R444 name
profile) -- each against a baseline with an EFFECT SIZE.  It then INTERPRETS
whether the hapax tail is mostly an OPEN ONOMASTIC class (expected to be hapax-
rich) or signals UNDERSAMPLING / a long lexical tail, and what that implies for
the decipherment ceiling (R490's opaque tail).

THE HAPAX-INFLATION TRAP (honoured, explicitly).  The program previously
DOWNGRADED a Jaccard cross-site result that was inflated by hapaxes (a hapax
sits at one site BY CONSTRUCTION, so it cannot be shared; near-zero sharing is a
SAMPLING property, not a signal).  R497 is built around the discipline that
*a hapax-heavy result is usually a property of the count, not a discovery*.  We
therefore (i) never read a per-hapax statistic (a singleton's "site
concentration" is 100% trivially); (ii) report hapax-vs-recurring CONTRASTS with
effect sizes and a stated baseline, not raw hapax numbers alone; (iii) flag, for
every comparison, whether the effect is plausibly just the open-class /
undersampling expectation; and (iv) check the LENGTH confound directly (longer
words are rarer for combinatorial reasons, so a length difference can MIMIC a
name-vs-lexicon signal).

OPERATIONAL DEFINITIONS (documented; conservative).
  CORPUS FREQUENCY of a TYPE = number of token-occurrences across all
  transliteratedWords (NOT document count).  HAPAX = frequency exactly 1.
  We analyse the SYLLABIC-WORD inventory and EXCLUDE non-lexical material:
    - NUMERALS / fractions / measure-words  (R464 guard, verbatim from R490);
    - STRUCTURAL separators / damage sigla / the literal "None";
    - pure LOGOGRAMS / ligatures (commodity ideograms, 'X+Y' compounds);
    - bare *NNN ids used as standalone sign-tokens.
  Two syllabic populations are tracked (decided up front, both reported):
    SYL-PURE  : every hyphen-part is an AB syllabogram (re_syl), >=1 part.
                This is the clean syllabic-word inventory.
    SYL+STAR  : SYL-PURE plus syllabic words that CONTAIN a *NNN sign (e.g.
                TE-*301, *324-DI-RA) -- name-/word-shaped lexemes whose core is
                an unidentified sign.  Reported as a sensitivity stratum.
  Single-sign syllabic tokens (PA, RO, ...) are abbreviations/labels, not
  word-types; they are reported separately and EXCLUDED from the main
  hapax-vs-recurring lexeme comparison (kept in a single-sign appendix).

  RECURRING baseline = frequency >= 2 (and, for the sharper contrasts, the
  count>=3 stratum used by R444/R461).  We report BOTH cut points so the
  reader can see the comparison is not an artefact of where the line is drawn.

NAME PROFILE (likelihood-of-being-a-PN), descriptive, NOT a phonetic claim:
  (a) PN-SHAPE (R461/R490): a multi-sign pure-syllabic token that is not a known
      function/chancery word, toponym, cult title, or commodity term.  This is
      the operational "probable-name" membership the program uses.
  (b) PN-SCORE (R444/R432): the suffix-free phonotactic name-likeness score
      pn = 0.6*len + bigram_rarity + sign_surprisal (AUC~0.75).  Used here only
      as a CONTINUOUS descriptive contrast between strata (higher = more name-
      like), NOT to gate membership and NOT recalibrated.

SIGN/CELL RARITY (R486): for each type we compute the mean corpus rarity of its
  AB syllabograms (rarity = -log token-freq-share) and the mean rarity of its CV
  *cells* (the R486 grid cell = the syllabogram's standard CV value).  Tests
  whether hapaxes are built from rarer signs / rarer cells than recurring words.

EFFECT SIZES.  Numeric axes: Cliff's delta (rank dominance, robust, in [-1,1])
  + standardized mean difference (Cohen's d) + medians.  Categorical axes
  (site / support-genre / PN-shape): rate difference + risk ratio + Cramer's V
  on the hapax-vs-recurring x category table, with the LENGTH-confound called
  out.  Permutation p-values where a null is meaningful (label-shuffle).

DISCIPLINE.  Descriptive only; kept SEPARATE from the ~16% substrate-
affiliation inference; NO phonetic readings.  N stated for every figure.  Self-
corrects the R464 numeral pitfall and the hapax-inflation over-read.

Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output     : analysis/r497_hapax_characterization_results.txt

Sources: R461 (name pool, ~800/946 hapax, hapax-inflation guard), R471 (PN
profile), R444/R345 (hapax onomasticon, PN-score, prevalence framing), R486
(CV-grid sign rarity), R490 (coverage tiers, opaque tail, R464 numeral guard),
R416 (within-data discipline; the downgraded-Jaccard precedent).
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
from typing import Callable, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r497_hapax_characterization_results.txt"

RNG_SEED = 20260602
N_PERM = 10000

_BUF = io.StringIO()


def w(s: str = "") -> None:
    _BUF.write(s + "\n")


def wrap(s: str, width: int = 76, indent: str = "  ") -> None:
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


# ===========================================================================
# 0. NORMALISATION + R464-SAFE NUMERAL / STRUCTURAL GUARD  (from R490, verbatim
#    semantics) + SYLLABOGRAM / STAR / LOGOGRAM classification
# ===========================================================================
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d",
            "\U0001076e", "\U0001076b"}
SEP = {"", " ", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", "\n",
       "\U0001D169"} | DIVIDERS
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
NUM_RE = re.compile(r"^\d+$")
# an AB syllabogram glyph: 1-3 uppercase ASCII letters + up to 2 unicode subs.
RE_SYL = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    if s == "None":
        return True
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def is_numeral(s: str) -> bool:
    """R464-guarded QUANTITY (numeral OR fraction OR measure-word).  A '*' token
    is a *NNN sign-id, never a quantity; subscript digits inside syllabograms
    (the '2' in I-RA2) and ASCII digits inside *NNN ids (*301) are NOT
    numerals.  Aegean number + klasmatogram Unicode blocks tested before the
    Latin-alpha guard (R490 audit fix)."""
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    body = s.replace(DAMAGE, "")
    if body and all(0x10740 <= ord(c) <= 0x1077F for c in body):
        return True
    if body and all(0x10100 <= ord(c) <= 0x1013F for c in body):
        return True
    if set(s) == {"|"}:
        return True
    low = s.lower()
    if "mina" in low:
        return True
    if re.fullmatch(r"\.?\d+(?:[./]\d+)?", s):
        return True
    if any("A" <= ch <= "Z" or "a" <= ch <= "z" for ch in s):
        return False
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


def signs(tok: str) -> List[str]:
    return [p for p in norm(tok).split("-") if p]


def is_real_sign(p: str) -> bool:
    """A real AB syllabogram glyph (after subscript normalisation)."""
    return bool(re.fullmatch(r"[A-Z]{1,3}[0-9]{0,2}", p)) and not p.lstrip(
        "0123456789") == ""


def is_pure_syllabic(tok: str) -> bool:
    sg = [p for p in tok.split("-") if p]
    return bool(sg) and all(RE_SYL.fullmatch(p) for p in sg)


def has_star(tok: str) -> bool:
    return "*" in tok


def is_ligature_or_logogram(tok: str) -> bool:
    """'+' compound (ligature/logogram) or a token that is a bare logogram head.
    We classify at the WORD level: anything with '+' is a logogram/ligature."""
    return "+" in tok


# Star-syllabic word: >=2 hyphen parts, each part is a syllabogram OR a *NNN id;
# at least one real syllabogram present; no '+' ligature.
RE_STAR_PART = re.compile(r"^\*[0-9A-F]+$")


def star_part_ok(p: str) -> bool:
    if RE_SYL.fullmatch(p):
        return True
    if p.startswith("*") and RE_STAR_PART.fullmatch(p):
        return True
    return False


def is_star_syllabic_word(raw: str) -> bool:
    if "*" not in raw or "+" in raw or "[" in raw or "'" in raw:
        return False
    sg = [p for p in raw.split("-") if p]
    if len(sg) < 2:
        return False
    if not all(star_part_ok(p) for p in sg):
        return False
    return any(RE_SYL.fullmatch(p) for p in sg)


# ===========================================================================
# 1. NAME-PROFILE reference sets  (reproduced from R461/R490; descriptive)
# ===========================================================================
FUNCTION_WORDS = {norm(x) for x in {
    "KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU", "JE-DI", "KU-PA",
    "PO-TO", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA", "MA-KA-RI-TE", "DA-KA",
    "TO-SO", "KU-RO-TU",
}}
READ_TOPONYM = {norm(x) for x in {
    "PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA", "U-MI-NA-SI", "I-DA",
    "DI-KI-TE", "PA-I-TO-NA", "SU-KI-RI-TE-I-JA", "KU-TA-I-TO", "RU-KI-TO",
    "A-MI-NI-SO",
}}
READ_CULT = {norm(x) for x in {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "I-DA-MA-TE", "DA-MA-TE",
}}
# libation / cult-register formulae (R490 FUNCTION_CULT_REGISTER) -- not names
CULT_REGISTER = {norm(x) for x in {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA", "*301-WA-JA", "*301-WA", "A-TA-I-*301",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "PI-PI-TU-NA", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "DI-KI-TU",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "KA-NA-SI",
}}
NON_NAME = FUNCTION_WORDS | READ_TOPONYM | READ_CULT | CULT_REGISTER


def is_pn_shaped(tok: str) -> bool:
    """R461/R490 probable-name membership: multi-sign pure-syllabic, NOT a known
    function/chancery word, toponym, cult title, or cult-register formula."""
    t = norm(tok)
    if not is_pure_syllabic(tok):
        return False
    if len([p for p in t.split("-") if p]) < 2:
        return False
    return t not in NON_NAME


# ===========================================================================
# 2. R486 SIGN / CELL RARITY scaffold (the standard AB CV values, descriptive)
# ===========================================================================
CV_GRID = {
    "(V)": ["A", "E", "I", "O", "U"],
    "d-": ["DA", "DE", "DI", "DU"], "j-": ["JA", "JE", "JU"],
    "k-": ["KA", "KE", "KI", "KO", "KU"], "m-": ["MA", "ME", "MI", "MU"],
    "n-": ["NA", "NE", "NI", "NU"], "p-": ["PA", "PI", "PO", "PU"],
    "q-": ["QA", "QE", "QI"], "r-": ["RA", "RE", "RI", "RO", "RU"],
    "s-": ["SA", "SE", "SI", "SU"], "t-": ["TA", "TE", "TI", "TO", "TU"],
    "w-": ["WA", "WI"], "z-": ["ZA", "ZE", "ZO", "ZU"],
}
SUPP_VARIANTS = {"PA2": "PA", "PA3": "PA", "PU2": "PU", "TA2": "TA",
                 "RA2": "RA", "RA3": "RA", "PI2": "PI", "A2": "A", "QA2": "QA",
                 "RE2": "RE", "AU": None, "TWE": None, "NWA": None, "DWE": None,
                 "AI": None}
SCAFFOLD = set(SUPP_VARIANTS)
for _cells in CV_GRID.values():
    SCAFFOLD.update(_cells)


def base_cell(val: str) -> str:
    """Collapse a homophone variant to its base CV cell (RA2 -> RA); leave
    complex/diphthong signs as themselves; non-scaffold -> itself."""
    if val in SUPP_VARIANTS and SUPP_VARIANTS[val]:
        return SUPP_VARIANTS[val]
    return val


# ===========================================================================
# 3. SITE / SUPPORT-GENRE GROUPING
# ===========================================================================
SITE_GROUPS = {"Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH",
               "Knossos": "KN", "Zakros": "ZA"}


def site_label(raw: str) -> str:
    return SITE_GROUPS.get((raw or "").strip(), "OTHER")


# support -> coarse GENRE class (administrative-ledger vs sealing vs cult-vessel
# vs other).  Descriptive grouping only.
SUPPORT_GENRE = {
    "Tablet": "LEDGER", "Lames (short thin tablet)": "LEDGER",
    "3-sided bar": "LEDGER", "4-sided bar": "LEDGER", "Roundel": "SEAL/ROUNDEL",
    "Nodule": "SEAL/NODULE", "Sealing": "SEAL/NODULE",
    "Stone vessel": "VESSEL/CULT", "Clay vessel": "VESSEL/CULT",
    "clay vessel": "VESSEL/CULT", "Stone object": "VESSEL/CULT",
    "Metal object": "OBJECT", "ivory object": "OBJECT", "Triton": "VESSEL/CULT",
    "Loom weight": "OBJECT", "Architecture": "OBJECT",
    "Inked inscription": "OTHER", "Graffito": "OTHER", "Label": "OTHER",
}


def support_genre(raw: str) -> str:
    return SUPPORT_GENRE.get((raw or "").strip(), "OTHER")


# ===========================================================================
# 4. LOAD CORPUS -> per-type frequency, sites, supports, docs
# ===========================================================================
def load() -> dict:
    with open(CORPUS, encoding="utf-8") as fh:
        raw = json.load(fh)
    return {k: v for k, v in raw.items() if isinstance(v, dict)}


def classify_word(raw: str) -> str:
    """Word-level class: STRUCTURAL / NUMERAL / LOGOGRAM / SYL-PURE / SYL-STAR /
    SINGLE-SYL / BARE-STAR / OTHER.  (raw is one transliteratedWords element.)"""
    if is_structural(raw):
        return "STRUCTURAL"
    if is_numeral(raw):
        return "NUMERAL"
    if is_ligature_or_logogram(raw):
        return "LOGOGRAM"
    if is_pure_syllabic(raw):
        sg = [p for p in raw.split("-") if p]
        return "SINGLE-SYL" if len(sg) == 1 else "SYL-PURE"
    if is_star_syllabic_word(raw):
        return "SYL-STAR"
    if "*" in raw:
        # bare *NNN id or *NNN with numeric/letter tail but no real syllabogram
        return "BARE-STAR"
    return "OTHER"


def build():
    """Return a dict of per-type records over the SYLLABIC universe.
      type(normalised) -> {raw, cls, freq, docs, sites Counter, genres Counter}
    plus aggregate counters for the non-lexical classes and totals."""
    data = load()
    n_doc = len(data)
    rec: Dict[str, dict] = {}
    class_occ = Counter()          # word-class -> token occurrences
    class_types: Dict[str, set] = defaultdict(set)
    tot_content_occ = 0

    for v in data.values():
        site = site_label(v.get("site"))
        genre = support_genre(v.get("support"))
        seen_here: set = set()
        for ww in (v.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            cls = classify_word(ww)
            if cls == "STRUCTURAL":
                continue
            tot_content_occ += 1
            class_occ[cls] += 1
            t = norm(ww)
            class_types[cls].add(t)
            if cls in ("SYL-PURE", "SYL-STAR", "SINGLE-SYL"):
                r = rec.get(t)
                if r is None:
                    r = {"raw": ww, "cls": cls, "freq": 0, "docs": 0,
                         "sites": Counter(), "genres": Counter()}
                    rec[t] = r
                r["freq"] += 1
                r["sites"][site] += 1
                r["genres"][genre] += 1
                if t not in seen_here:
                    r["docs"] += 1
                    seen_here.add(t)
    return (rec, n_doc, class_occ, class_types, tot_content_occ)


# ===========================================================================
# 5. R444/R432 PN-SCORE (suffix-free, descriptive name-likeness)
# ===========================================================================
def build_pn_score(rec: Dict[str, dict]):
    """Reproduce the R432/R444 suffix-free phonotactic name-likeness score over
    the syllabic universe (token-weighted sign + bigram distributions).  Returns
    a closure score(type)->float (higher = more name-like).  Uses pure-syllabic
    + star-syllabic types (the scoring universe), token-weighted, leave-one-out
    on the bigram rarity (own_count = type freq)."""
    sign_freq: Counter = Counter()
    bg_freq: Counter = Counter()
    for t, r in rec.items():
        sg = signs(t)
        c = r["freq"]
        for s in sg:
            sign_freq[s] += c
        for a, b in zip(sg[:-1], sg[1:]):
            bg_freq[(a, b)] += c
    total_signs = sum(sign_freq.values())
    total_bg = sum(bg_freq.values())
    Vb = len(bg_freq) if bg_freq else 1
    Vs = len(sign_freq) if sign_freq else 1

    def bigram_rarity(sg: List[str], own_count: int) -> Optional[float]:
        if len(sg) < 2:
            return None
        own_bg = Counter(zip(sg[:-1], sg[1:])) if own_count else None
        surp = []
        for a, b in zip(sg[:-1], sg[1:]):
            c = bg_freq.get((a, b), 0)
            d = total_bg
            if own_count:
                c -= own_bg[(a, b)] * own_count
                d -= own_count * (len(sg) - 1)
            denom = d + Vb
            p = (c + 1) / denom if denom > 0 else 1.0 / Vb
            surp.append(-math.log(p))
        return statistics.fmean(surp)

    def sign_surprisal(sg: List[str]) -> float:
        denom = total_signs + Vs
        if not sg:
            return 0.0
        return statistics.fmean(
            [-math.log((sign_freq.get(s, 0) + 1) / denom) for s in sg])

    def score(t: str) -> Optional[float]:
        sg = signs(t)
        if not sg:
            return None
        L = len(sg)
        rar = bigram_rarity(sg, rec[t]["freq"]) if t in rec else \
            bigram_rarity(sg, 0)
        if rar is None:
            return None      # length-1: PN-score undefined (needs a bigram)
        return 0.6 * L + 1.0 * rar + 1.0 * sign_surprisal(sg)

    return score, sign_freq, total_signs


# ===========================================================================
# 6. EFFECT-SIZE HELPERS
# ===========================================================================
def cliffs_delta(a: List[float], b: List[float]) -> float:
    """Cliff's delta: P(A>B) - P(A<B) in [-1,1].  O(n log n) via sorting b."""
    if not a or not b:
        return float("nan")
    bs = sorted(b)
    n = len(bs)
    import bisect
    a_gt_b = a_lt_b = 0
    for x in a:
        lo = bisect.bisect_left(bs, x)     # #b strictly < x  -> x > those b
        hi = bisect.bisect_right(bs, x)    # n-hi = #b strictly > x -> x < those b
        a_gt_b += lo                       # count of (a>b) contributed by x
        a_lt_b += n - hi                   # count of (a<b) contributed by x
    # Cliff's delta = (#(a>b) - #(a<b)) / (|a||b|);  +ve = a tends to exceed b
    return (a_gt_b - a_lt_b) / (len(a) * n)


def cohens_d(a: List[float], b: List[float]) -> float:
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    va, vb = statistics.variance(a), statistics.variance(b)
    na, nb = len(a), len(b)
    sp = math.sqrt(((na - 1) * va + (nb - 1) * vb) / (na + nb - 2))
    return (ma - mb) / sp if sp > 0 else float("nan")


def med(x: List[float]) -> float:
    return statistics.median(x) if x else float("nan")


def desc(x: List[float]) -> Tuple[float, float, float]:
    """(mean, median, n) guard-safe."""
    if not x:
        return (float("nan"), float("nan"), 0)
    return (statistics.fmean(x), statistics.median(x), len(x))


def cramers_v_2xk(table: List[List[int]]) -> Tuple[float, float, int]:
    """Cramer's V + chi2 for a 2 x k table (k = #categories).  Returns
    (V, chi2, n)."""
    r, c = len(table), len(table[0])
    row = [sum(table[i]) for i in range(r)]
    col = [sum(table[i][j] for i in range(r)) for j in range(c)]
    n = sum(row)
    if n == 0:
        return 0.0, 0.0, 0
    chi2 = 0.0
    for i in range(r):
        for j in range(c):
            e = row[i] * col[j] / n
            if e > 0:
                chi2 += (table[i][j] - e) ** 2 / e
    k = min(r - 1, c - 1)
    V = math.sqrt(chi2 / (n * k)) if k > 0 else 0.0
    return V, chi2, n


def perm_cliffs_p(a: List[float], b: List[float], n_perm: int,
                  rng: random.Random) -> float:
    """Two-sided permutation p for Cliff's delta (label shuffle).  Subsamples
    the null pool if huge to stay tractable; reports the resulting p."""
    obs = abs(cliffs_delta(a, b))
    pool = a + b
    na = len(a)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(pool)
        d = abs(cliffs_delta(pool[:na], pool[na:]))
        if d >= obs - 1e-12:
            ge += 1
    return (ge + 1) / (n_perm + 1)


def gini_from_counts(counts: List[int]) -> float:
    """Gini concentration of a distribution given category counts (0=even,
    ->1 = all mass in one category).  Used for site/genre concentration."""
    tot = sum(counts)
    if tot <= 0 or len(counts) < 2:
        return float("nan")
    xs = sorted(counts)
    n = len(xs)
    cum = 0
    for i, x in enumerate(xs, 1):
        cum += i * x
    g = (2 * cum) / (n * tot) - (n + 1) / n
    return g


# ===========================================================================
# 7. MAIN
# ===========================================================================
def main() -> None:
    rng = random.Random(RNG_SEED)
    rec, n_doc, class_occ, class_types, tot_content_occ = build()
    score_fn, sign_freq, total_signs = build_pn_score(rec)

    # sign rarity = -log(token share); cell rarity collapses homophone variants
    sign_share = {s: c / total_signs for s, c in sign_freq.items()}
    sign_rarity = {s: -math.log(p) for s, p in sign_share.items()}
    # cell-level token freq (collapse RA2->RA etc.)
    cell_freq: Counter = Counter()
    for s, c in sign_freq.items():
        cell_freq[base_cell(s)] += c
    cell_tot = sum(cell_freq.values())
    cell_rarity = {cl: -math.log(c / cell_tot) for cl, c in cell_freq.items()}

    def mean_sign_rarity(t: str) -> Optional[float]:
        rs = [sign_rarity[s] for s in signs(t) if s in sign_rarity]
        return statistics.fmean(rs) if rs else None

    def mean_cell_rarity(t: str) -> Optional[float]:
        rs = [cell_rarity[base_cell(s)] for s in signs(t)
              if base_cell(s) in cell_rarity]
        return statistics.fmean(rs) if rs else None

    def n_signs(t: str) -> int:
        return len(signs(t))

    # ---- define the lexeme universe (multi-sign syllabic words) -------------
    # SYL-PURE multi-sign and SYL-STAR words are "lexemes"; SINGLE-SYL kept apart
    pure_multi = [t for t, r in rec.items()
                  if r["cls"] == "SYL-PURE" and n_signs(t) >= 2]
    star_words = [t for t, r in rec.items() if r["cls"] == "SYL-STAR"]
    single_syl = [t for t, r in rec.items() if r["cls"] == "SINGLE-SYL"]

    lex_pure = pure_multi                       # primary universe
    lex_all = pure_multi + star_words           # +star sensitivity universe

    def freq(t: str) -> int:
        return rec[t]["freq"]

    def split(universe: List[str]):
        hap = [t for t in universe if freq(t) == 1]
        rec2 = [t for t in universe if freq(t) >= 2]   # recurring (>=2)
        rec3 = [t for t in universe if freq(t) >= 3]
        mid = [t for t in universe if freq(t) == 2]
        return hap, rec2, rec3, mid

    hap_p, rec2_p, rec3_p, mid_p = split(lex_pure)
    hap_a, rec2_a, rec3_a, mid_a = split(lex_all)

    BAR = "=" * 78
    SUB = "-" * 78

    # ======================================================================
    w(BAR)
    w("R497 -- CHARACTERIZING THE HAPAX LEGOMENA OF LINEAR A")
    w("        (once-only word-types: open onomastic class, or long lexical")
    w("         tail / undersampling?)")
    w(BAR)
    w("")
    wrap("R461 found ~800 of ~946 probable-name TYPES are HAPAX (occur once). "
         "R497 defines the hapax set operationally, counts it and its token "
         "share, and CONTRASTS hapax vs recurring word-types on LENGTH, SIGN/CELL "
         "RARITY (R486), SITE & SUPPORT-GENRE concentration, and "
         "likelihood-of-being-a-personal-name (R461/R471/R444 name profile) -- "
         "each with a stated baseline + effect size -- then asks whether the tail "
         "is an OPEN ONOMASTIC class (expected hapax-rich) or signals "
         "UNDERSAMPLING / a long lexical tail, and what it means for the "
         "decipherment ceiling (R490's opaque tail).")
    w("")
    wrap("HAPAX-INFLATION DISCIPLINE (the program once DOWNGRADED a Jaccard "
         "result inflated by hapaxes): a hapax-heavy result is usually a SAMPLING "
         "property of the count, not a signal.  We never read a per-hapax "
         "statistic (a singleton is 100% 'site-concentrated' trivially); we "
         "report hapax-vs-recurring CONTRASTS with effect sizes and a baseline; "
         "and we call out the LENGTH confound (longer words are combinatorially "
         "rarer, which can MIMIC a name-vs-lexicon signal).  Descriptive only; "
         "kept separate from the ~16% substrate inference; no phonetic readings.")
    w("")
    wrap("HAPAX = corpus token-frequency exactly 1 (NOT document count).  "
         "Universe = SYLLABIC WORDS; numerals/fractions (R464 guard), structural "
         "sigla, pure logograms/ligatures, and bare *NNN ids are EXCLUDED.  "
         "Primary universe SYL-PURE = multi-sign (>=2) all-syllabogram words; "
         "sensitivity universe adds SYL-STAR (words containing a *NNN sign).  "
         "Single-sign syllabic tokens are abbreviations/labels -> reported "
         "separately (appendix).  RECURRING baseline = freq>=2; the sharper "
         "contrasts also report freq>=3.")
    w("")
    w(f"Corpus: {CORPUS}")
    w(f"Records: {n_doc}   |   permutation budget {N_PERM}, seed {RNG_SEED}")
    w("")

    # ======================================================================
    # 1. OPERATIONAL DEFINITION + COUNTS + TOKEN SHARE
    # ======================================================================
    w(BAR)
    w("1.  THE HAPAX SET: DEFINITION, COUNTS, TOKEN SHARE")
    w(BAR)
    w("")
    w("  Word-class census (token occurrences; one transliteratedWords element =")
    w("  one token).  Non-lexical classes are EXCLUDED from the lexeme analysis:")
    w(f"  {'class':<14}{'types':>8}{'occ':>9}   role")
    w("  " + "-" * 64)
    roles = {
        "SYL-PURE": "multi/single syllabic word  (ANALYSED, multi-sign)",
        "SYL-STAR": "syllabic word with *NNN     (sensitivity stratum)",
        "SINGLE-SYL": "1-sign syllabic abbrev.     (appendix only)",
        "LOGOGRAM": "commodity/ligature          (EXCLUDED)",
        "BARE-STAR": "bare *NNN sign-id           (EXCLUDED)",
        "NUMERAL": "quantity (R464 guard)       (EXCLUDED)",
        "OTHER": "garbled / mixed glyph       (EXCLUDED)",
    }
    for cls in ["SYL-PURE", "SYL-STAR", "SINGLE-SYL", "LOGOGRAM", "BARE-STAR",
                "NUMERAL", "OTHER"]:
        w(f"  {cls:<14}{len(class_types.get(cls,set())):>8}"
          f"{class_occ.get(cls,0):>9}   {roles[cls]}")
    w(f"  {'(content tot)':<14}{'':>8}{tot_content_occ:>9}   "
      f"non-structural token occurrences")
    w("")

    def report_counts(universe, hap, rec2, rec3, mid, label):
        n = len(universe)
        occ = sum(freq(t) for t in universe)
        hap_occ = len(hap)            # each hapax contributes 1 occ
        w(f"  [{label}]  N types = {n}   (token occ = {occ})")
        w(f"     HAPAX (freq==1) : {len(hap):>5} types  "
          f"({100*len(hap)/n:.1f}% of types)   "
          f"{hap_occ} tok ({100*hap_occ/occ:.1f}% of this universe's tokens)")
        w(f"     freq==2         : {len(mid):>5} types  "
          f"({100*len(mid)/n:.1f}%)")
        w(f"     RECUR (freq>=2) : {len(rec2):>5} types  ({100*len(rec2)/n:.1f}%)")
        w(f"     RECUR (freq>=3) : {len(rec3):>5} types  ({100*len(rec3)/n:.1f}%)")
        # token share of recurring
        rec2_occ = sum(freq(t) for t in rec2)
        w(f"     => recurring (>=2) carry {rec2_occ} tok "
          f"({100*rec2_occ/occ:.1f}% of tokens) on {100*len(rec2)/n:.1f}% of types")
        return n, occ

    w(SUB)
    w("1a. PRIMARY universe SYL-PURE (multi-sign all-syllabogram words)")
    w(SUB)
    n_pure, occ_pure = report_counts(lex_pure, hap_p, rec2_p, rec3_p, mid_p,
                                     "SYL-PURE multi-sign")
    w("")
    w(SUB)
    w("1b. SENSITIVITY universe SYL+STAR (adds words containing a *NNN sign)")
    w(SUB)
    n_all, occ_all = report_counts(lex_all, hap_a, rec2_a, rec3_a, mid_a,
                                   "SYL-PURE + SYL-STAR")
    w("")
    wrap("READOUT.  The hapax fraction of the syllabic-word inventory is very "
         "high -- consistent with R461's ~800/946.  This is the FIRST hapax-"
         "inflation caution: a high singleton fraction is the SIGNATURE of an "
         "open productive class (names) AND of an undersampled long tail; the "
         "count alone does not discriminate.  The token share is the honest "
         "framing: hapaxes are NUMEROUS as TYPES but, being once-only, carry a "
         "MODEST share of running tokens, while the few recurring types carry a "
         "disproportionate token mass (a steep Zipfian, exactly as expected for "
         "BOTH hypotheses).  The discriminating evidence is the hapax-vs-recurring "
         "CONTRASTS in Sections 2-5, not these counts.")
    w("")

    # convenience: numeric-axis getters that drop None
    def vals(universe, fn):
        out = []
        for t in universe:
            v = fn(t)
            if v is not None and not (isinstance(v, float) and math.isnan(v)):
                out.append(v)
        return out

    # ======================================================================
    # 2. WORD LENGTH
    # ======================================================================
    w(BAR)
    w("2.  WORD LENGTH (signs per word):  hapax vs recurring")
    w(BAR)
    w("")
    wrap("Baseline = the recurring (freq>=2) stratum of the SAME universe.  "
         "Effect sizes: Cliff's delta (rank dominance, +ve = hapax longer) and "
         "Cohen's d, with medians.  CONFOUND NOTE up front: word length is the "
         "single biggest hapax confound -- a longer string has combinatorially "
         "more possible spellings, so it is rarer for purely statistical reasons. "
         "A 'hapaxes are longer' result is therefore EXPECTED under BOTH the "
         "open-onomastic and the undersampling readings; it is reported, but it "
         "is NOT by itself evidence of a name-vs-lexicon distinction.")
    w("")

    def numeric_block(universe, hap, rec2, rec3, fn, name, more_is="hapax>recur",
                      do_perm=True):
        ha = vals(hap, fn)
        r2 = vals(rec2, fn)
        r3 = vals(rec3, fn)
        m_h = desc(ha)
        m_2 = desc(r2)
        m_3 = desc(r3)
        d_cliff2 = cliffs_delta(ha, r2)
        d_cliff3 = cliffs_delta(ha, r3)
        d_cohen2 = cohens_d(ha, r2)
        w(f"  {name}")
        w(f"     hapax        : mean {m_h[0]:.3f}  median {m_h[1]:.2f}  "
          f"(n={m_h[2]})")
        w(f"     recur(>=2)   : mean {m_2[0]:.3f}  median {m_2[1]:.2f}  "
          f"(n={m_2[2]})")
        w(f"     recur(>=3)   : mean {m_3[0]:.3f}  median {m_3[1]:.2f}  "
          f"(n={m_3[2]})")
        w(f"     Cliff's delta hapax vs recur>=2 : {d_cliff2:+.3f}   "
          f"(>=3: {d_cliff3:+.3f})   [+ = {more_is}]")
        w(f"     Cohen's d     hapax vs recur>=2 : {d_cohen2:+.3f}")
        if do_perm:
            p = perm_cliffs_p(ha, r2, N_PERM, rng)
            w(f"     perm p (|delta| vs recur>=2, {N_PERM}x) : {p:.4f}")
        w("")
        return d_cliff2, d_cohen2

    w(SUB)
    w("2a. SYL-PURE universe")
    w(SUB)
    dlen_c, dlen_d = numeric_block(lex_pure, hap_p, rec2_p, rec3_p,
                                   lambda t: float(n_signs(t)),
                                   "LENGTH (signs/word)")
    # length distribution side-by-side
    def len_hist(universe):
        c = Counter(n_signs(t) for t in universe)
        return c
    hh = len_hist(hap_p)
    rh = len_hist(rec2_p)
    w("  Length distribution (% of stratum at each sign-count):")
    w(f"     {'signs':>6}{'hapax%':>10}{'recur>=2%':>12}")
    nh, nr = len(hap_p), len(rec2_p)
    for L in range(2, 9):
        hp = 100 * hh.get(L, 0) / nh if nh else 0
        rp = 100 * rh.get(L, 0) / nr if nr else 0
        w(f"     {L:>6}{hp:>10.1f}{rp:>12.1f}")
    extra_h = sum(c for L, c in hh.items() if L >= 9)
    extra_r = sum(c for L, c in rh.items() if L >= 9)
    w(f"     {'>=9':>6}{100*extra_h/nh if nh else 0:>10.1f}"
      f"{100*extra_r/nr if nr else 0:>12.1f}")
    w("")
    w(SUB)
    w("2b. SYL+STAR universe (sensitivity)")
    w(SUB)
    numeric_block(lex_all, hap_a, rec2_a, rec3_a,
                  lambda t: float(n_signs(t)), "LENGTH (signs/word)",
                  do_perm=False)

    # ======================================================================
    # 3. SIGN / CELL RARITY  (R486)
    # ======================================================================
    w(BAR)
    w("3.  SIGN & CV-CELL RARITY (R486):  do hapaxes use rarer signs / cells?")
    w(BAR)
    w("")
    wrap("Per type we take the MEAN corpus rarity of its signs (rarity = "
         "-log token-frequency-share over the syllabic universe) and the mean "
         "rarity of its CV CELLS (R486 grid cell; homophone variants RA2->RA "
         "collapsed).  Higher = built from rarer signs/cells.  Baseline = "
         "recurring stratum.  IMPORTANT confound: a type's own tokens inflate "
         "the frequency of its signs, so a recurring type's signs look commoner "
         "PARTLY because that type recurs (a mild self-reference effect); we "
         "report it but lean on the CELL measure and the direction/size, not a "
         "fragile p-value.  A hapax-rarer-signs result is again WEAK evidence: "
         "rare signs cluster in rare (hence hapax) words almost by definition.")
    w("")
    w(SUB)
    w("3a. SYL-PURE universe -- mean SIGN rarity")
    w(SUB)
    numeric_block(lex_pure, hap_p, rec2_p, rec3_p, mean_sign_rarity,
                  "mean SIGN rarity (-log freq share)")
    w(SUB)
    w("3b. SYL-PURE universe -- mean CV-CELL rarity (variants collapsed)")
    w(SUB)
    numeric_block(lex_pure, hap_p, rec2_p, rec3_p, mean_cell_rarity,
                  "mean CELL rarity (-log freq share)", do_perm=False)
    # length-controlled check: rarity among length-2 words only
    w(SUB)
    w("3c. LENGTH-CONTROLLED: mean SIGN rarity among 2-sign words ONLY")
    w(SUB)
    wrap("Holding length fixed at 2 signs removes the length confound from the "
         "rarity comparison.  If hapaxes STILL use rarer signs at fixed length, "
         "the rarity effect is not merely a length artefact.", indent="  ")
    w("")
    hp2 = [t for t in hap_p if n_signs(t) == 2]
    rc2_2 = [t for t in rec2_p if n_signs(t) == 2]
    if len(hp2) >= 5 and len(rc2_2) >= 5:
        numeric_block(hp2, hp2, rc2_2, [t for t in rec3_p if n_signs(t) == 2],
                      mean_sign_rarity,
                      "mean SIGN rarity | length==2", do_perm=True)
    else:
        w("  (too few 2-sign types in a stratum for a stable contrast)")
        w("")

    # ======================================================================
    # 4. SITE & SUPPORT-GENRE CONCENTRATION
    # ======================================================================
    w(BAR)
    w("4.  SITE & SUPPORT-GENRE CONCENTRATION:  where do hapaxes sit?")
    w(BAR)
    w("")
    wrap("Two questions.  (i) Is the hapax tail DISTRIBUTED differently across "
         "sites / support-genres than the recurring stock?  (ii) Are hapaxes "
         "more single-site / single-genre CONCENTRATED than recurring types?  "
         "Question (ii) is a HAPAX-INFLATION TRAP in its purest form: a hapax "
         "occurs once, so it is ALWAYS at exactly one site and one support -- its "
         "'concentration' is 1.0 by construction and tells us NOTHING.  We "
         "therefore do NOT compute per-hapax concentration; we only compare the "
         "MARGINAL site/genre DISTRIBUTION of the hapax type-set vs the recurring "
         "type-set (each type counted once, by its primary site/genre), with "
         "Cramer's V, and we state the dominant-archive (HT) confound.")
    w("")

    def primary_cat(t: str, which: str) -> str:
        c = rec[t]["sites"] if which == "site" else rec[t]["genres"]
        if not c:
            return "OTHER"
        m = max(c.values())
        return sorted([k for k, v in c.items() if v == m])[0]

    def cat_table(hap, rec2, which, order):
        # rows: hapax, recur ; cols: categories in `order`
        idx = {c: i for i, c in enumerate(order)}
        tab = [[0] * len(order) for _ in range(2)]
        for t in hap:
            tab[0][idx.get(primary_cat(t, which), idx["OTHER"])] += 1
        for t in rec2:
            tab[1][idx.get(primary_cat(t, which), idx["OTHER"])] += 1
        return tab

    site_order = ["HT", "KH", "PH", "KN", "ZA", "OTHER"]
    genre_order = ["LEDGER", "SEAL/NODULE", "SEAL/ROUNDEL", "VESSEL/CULT",
                   "OBJECT", "OTHER"]

    def report_cat(hap, rec2, which, order, title):
        tab = cat_table(hap, rec2, which, order)
        V, chi2, n = cramers_v_2xk(tab)
        nh = sum(tab[0])
        nr = sum(tab[1])
        w(f"  {title}  (primary {which} per type; hapax n={nh}, recur n={nr})")
        w(f"     {'category':<14}{'hapax%':>9}{'recur%':>9}{'rateDiff':>10}"
          f"{'riskRatio':>11}")
        for j, cat in enumerate(order):
            hp = tab[0][j] / nh if nh else 0
            rp = tab[1][j] / nr if nr else 0
            rr = (hp / rp) if rp > 0 else float("inf")
            rrtxt = f"{rr:.2f}" if math.isfinite(rr) else "inf"
            w(f"     {cat:<14}{100*hp:>8.1f}{100*rp:>9.1f}"
              f"{100*(hp-rp):>+9.1f}{rrtxt:>11}")
        w(f"     Cramer's V (hapax-vs-recur x {which}) = {V:.3f}  "
          f"(chi2={chi2:.1f}, n={n})")
        # label-shuffle permutation p for V
        obs = V
        labels = [0] * nh + [1] * nr
        cats = ([primary_cat(t, which) for t in hap] +
                [primary_cat(t, which) for t in rec2])
        idx = {c: i for i, c in enumerate(order)}
        ge = 0
        for _ in range(N_PERM):
            rng.shuffle(labels)
            tb = [[0] * len(order) for _ in range(2)]
            for lab, ct in zip(labels, cats):
                tb[lab][idx.get(ct, idx["OTHER"])] += 1
            Vp, _, _ = cramers_v_2xk(tb)
            if Vp >= obs - 1e-12:
                ge += 1
        p = (ge + 1) / (N_PERM + 1)
        w(f"     perm p (label-shuffle, {N_PERM}x) = {p:.4f}")
        w("")
        return V, p

    w(SUB)
    w("4a. SITE distribution (SYL-PURE)")
    w(SUB)
    Vsite, psite = report_cat(hap_p, rec2_p, "site", site_order,
                              "SITE of hapax vs recurring types")
    w(SUB)
    w("4b. SUPPORT-GENRE distribution (SYL-PURE)")
    w(SUB)
    Vgenre, pgenre = report_cat(hap_p, rec2_p, "genre", genre_order,
                                "SUPPORT-GENRE of hapax vs recurring types")
    wrap(f"Interpretation (read the NUMBER, do not pre-judge it).  The site "
         f"contrast is a SMALL-TO-MODERATE association (Cramer's V {Vsite:.2f}), "
         f"NOT negligible: the difference is DIRECTIONAL and interpretable -- the "
         f"RECURRING stock is far more concentrated in the HT mega-archive "
         f"(~73% of recurring types vs ~40% of hapaxes), while the hapax tail is "
         f"comparatively MORE DISPERSED to the smaller sites (KH/KN/ZA) and to "
         f"the 'OTHER' sites.  This is the expected geometry of a dominant "
         f"archive: HT supplies most TOKENS, so its lexemes recur and fill the "
         f"recurring stratum, whereas a site seen only a few times contributes "
         f"almost only singletons; the dispersion is thus partly a per-site "
         f"SAMPLING-DEPTH artefact, not proof of a distinct provincial name "
         f"register.  Crucially the difference is one of DEGREE within the SAME "
         f"category set (both strata are LEDGER-dominated, both are HT-led) -- "
         f"there is no hapax-only site or genre.  The support-genre contrast is "
         f"weaker still (V {Vgenre:.2f}); the one notable shift is hapaxes' higher "
         f"share on VESSEL/CULT supports (~30% vs ~15%), where one-off "
         f"dedicatory/personal inscriptions naturally produce singletons.  So the "
         f"honest statement is NOT 'identical distributions' but 'the tail is the "
         f"thin, more-dispersed end of the SAME archive distribution', the "
         f"dispersion largely tracking per-site sample depth.")
    w("")

    # ======================================================================
    # 5. LIKELIHOOD OF BEING A PERSONAL NAME
    # ======================================================================
    w(BAR)
    w("5.  LIKELIHOOD-OF-BEING-A-PN:  is the hapax tail more name-like?")
    w(BAR)
    w("")
    wrap("Two descriptive readouts, NEITHER a phonetic claim.  (a) PN-SHAPE "
         "RATE: the fraction of each stratum that is PN-shaped (multi-sign "
         "pure-syllabic, not a known function/chancery/toponym/cult word -- the "
         "R461/R490 probable-name membership).  (b) PN-SCORE: the R432/R444 "
         "suffix-free phonotactic name-likeness score (0.6*len + bigram_rarity + "
         "sign_surprisal, AUC~0.75), as a CONTINUOUS contrast (higher = more "
         "name-like).  R345/R444 predict the hapax stratum is MORE name-like and "
         "the recurring stratum more lexical; this is the test of that.  Caveat: "
         "the PN-score is partly driven by length, the very confound flagged in "
         "Section 2 -- so a higher hapax PN-score is partly mechanical; we report "
         "the LENGTH-CONTROLLED PN-shape rate to separate the two.")
    w("")
    # PN-shape rate
    def pn_rate(universe):
        n = len(universe)
        k = sum(1 for t in universe if is_pn_shaped(t))
        return k, n, (k / n if n else float("nan"))

    w(SUB)
    w("5a. PN-SHAPE RATE (SYL-PURE)")
    w(SUB)
    kh, nh, rh_ = pn_rate(hap_p)
    k2, n2, r2_ = pn_rate(rec2_p)
    k3, n3, r3_ = pn_rate(rec3_p)
    w(f"     hapax        : {kh}/{nh} PN-shaped = {100*rh_:.1f}%")
    w(f"     recur(>=2)   : {k2}/{n2} PN-shaped = {100*r2_:.1f}%")
    w(f"     recur(>=3)   : {k3}/{n3} PN-shaped = {100*r3_:.1f}%")
    w(f"     rate diff hapax - recur>=2 : {100*(rh_-r2_):+.1f} pts   "
      f"risk ratio {rh_/r2_ if r2_>0 else float('nan'):.3f}")
    # 2x2 chi for PN-shape x stratum (hapax vs recur>=2)
    a = kh
    b = nh - kh
    c = k2
    d = n2 - k2
    tab = [[a, b], [c, d]]
    Vpn, chi2pn, npn = cramers_v_2xk(tab)
    w(f"     Cramer's V (PN-shape x hapax/recur) = {Vpn:.3f} (chi2={chi2pn:.1f})")
    w("")
    # length-controlled PN-shape rate (length==2 and length>=3 buckets)
    w(SUB)
    w("5b. LENGTH-CONTROLLED PN-SHAPE RATE (within each sign-count bucket)")
    w(SUB)
    w(f"     {'len':>5}{'hapax PN%':>12}{'recur>=2 PN%':>15}{'rateDiff':>10}"
      f"{'(nH,nR)':>14}")
    for L in (2, 3, 4):
        hb = [t for t in hap_p if n_signs(t) == L]
        rb = [t for t in rec2_p if n_signs(t) == L]
        if hb and rb:
            hr = sum(1 for t in hb if is_pn_shaped(t)) / len(hb)
            rr = sum(1 for t in rb if is_pn_shaped(t)) / len(rb)
            w(f"     {L:>5}{100*hr:>12.1f}{100*rr:>15.1f}{100*(hr-rr):>+10.1f}"
              f"{f'({len(hb)},{len(rb)})':>14}")
    hb = [t for t in hap_p if n_signs(t) >= 5]
    rb = [t for t in rec2_p if n_signs(t) >= 5]
    if hb and rb:
        hr = sum(1 for t in hb if is_pn_shaped(t)) / len(hb)
        rr = sum(1 for t in rb if is_pn_shaped(t)) / len(rb)
        w(f"     {'>=5':>5}{100*hr:>12.1f}{100*rr:>15.1f}{100*(hr-rr):>+10.1f}"
          f"{f'({len(hb)},{len(rb)})':>14}")
    w("")
    w(SUB)
    w("5c. PN-SCORE (continuous name-likeness; SYL-PURE)")
    w(SUB)
    numeric_block(lex_pure, hap_p, rec2_p, rec3_p, score_fn,
                  "PN-score (0.6len+bigram_rarity+sign_surprisal)")
    # length-controlled PN-score at length==2
    w(SUB)
    w("5d. LENGTH-CONTROLLED PN-SCORE among 2-sign words ONLY")
    w(SUB)
    if len(hp2) >= 5 and len(rc2_2) >= 5:
        numeric_block(hp2, hp2, rc2_2, [t for t in rec3_p if n_signs(t) == 2],
                      score_fn, "PN-score | length==2", do_perm=True)
    else:
        w("  (too few 2-sign types for a stable contrast)")
        w("")

    # ======================================================================
    # 6. SINGLE-SIGN APPENDIX (kept out of the lexeme comparison)
    # ======================================================================
    w(BAR)
    w("6.  APPENDIX: single-sign syllabic tokens (abbreviations/labels)")
    w(BAR)
    w("")
    ss_hap = [t for t in single_syl if freq(t) == 1]
    ss_rec = [t for t in single_syl if freq(t) >= 2]
    w(f"  single-sign syllabic types: {len(single_syl)}  "
      f"(hapax {len(ss_hap)}, recur {len(ss_rec)}); token occ "
      f"{sum(freq(t) for t in single_syl)}")
    w("  These are letter-labels / abbreviations / unit marks, NOT word-types;")
    w("  excluded from Sections 2-5.  Most are HIGH-frequency (a small alphabet of")
    w("  reused signs), the opposite of the multi-sign tail -- a sanity check that")
    w("  the hapax phenomenon is a property of WORDS, not of signs.")
    w("")

    # ======================================================================
    # 7. INTERPRETATION
    # ======================================================================
    w(BAR)
    w("7.  INTERPRETATION:  open onomastic class, or undersampled lexical tail?")
    w(BAR)
    w("")
    # gather the headline effect sizes
    pn_len = dlen_c
    # recompute key contrasts compactly for the synthesis
    sr_h = vals(hap_p, mean_sign_rarity)
    sr_r = vals(rec2_p, mean_sign_rarity)
    d_rar = cliffs_delta(sr_h, sr_r)
    ps_h = vals(hap_p, score_fn)
    ps_r = vals(rec2_p, score_fn)
    d_pn = cliffs_delta(ps_h, ps_r)

    wrap("WHAT THE CONTRASTS SAY (each a hapax-vs-recurring effect size, with the "
         "confound stated):")
    w("")
    w(f"   - LENGTH        : Cliff's delta {pn_len:+.3f} (hapaxes longer).  "
      "EXPECTED under")
    w("                     BOTH hypotheses (longer = combinatorially rarer); not")
    w("                     discriminating on its own.")
    w(f"   - SIGN RARITY   : Cliff's delta {d_rar:+.3f} (hapaxes use rarer signs/")
    w("                     cells).  Partly mechanical (rare signs concentrate in")
    w("                     rare words) + a mild self-reference deflation of")
    w("                     recurring-type signs; weak evidence, see length-")
    w("                     controlled row (Sec 3c).")
    w(f"   - PN-SHAPE RATE : hapax {100*rh_:.0f}% vs recur>=2 {100*r2_:.0f}% "
      f"(diff {100*(rh_-r2_):+.0f} pts,")
    w(f"                     V={Vpn:.2f}).  This is the KEY length-robust axis:")
    w("                     the gap PERSISTS and in fact WIDENS within every")
    w("                     length bucket (Sec 5b: +8pts at len2 -> +56pts at")
    w("                     len>=5), because the long RECURRING types are lexical/")
    w("                     cult formulae (not PN-shaped) while the long hapaxes")
    w("                     stay name-shaped.")
    w(f"   - PN-SCORE      : Cliff's delta {d_pn:+.3f} (hapaxes more name-like);")
    w("                     partly length-driven (Sec 5d controls for it).")
    w(f"   - SITE / GENRE  : Cramer's V {Vsite:.2f} / {Vgenre:.2f} (small-to-")
    w("                     moderate).  Same category set (both LEDGER- and HT-")
    w("                     led, no hapax-only site/genre) but the tail is MORE")
    w("                     DISPERSED off the HT mega-archive -- largely a per-")
    w("                     site sampling-depth effect, not a provincial register.")
    w("")
    wrap("SYNTHESIS (hedged).  The hapax tail is best read as MOSTLY an OPEN "
         "ONOMASTIC class -- the administrative onomasticon of personal (and some "
         "place) names that R444 estimated at ~81% of types and R490 placed in "
         "the FUNCTION-assigned tier.  The supporting pattern is internally "
         "consistent: hapaxes are longer, built from rarer signs, and score more "
         "name-like.  The DISCRIMINATING axis -- the one that is not just a "
         "length artefact -- is the PN-SHAPE rate: hapaxes are name-shaped at a "
         "higher rate within EVERY length bucket, and the gap WIDENS with length "
         "(+8 pts at 2 signs to +56 pts at >=5 signs), because the long RECURRING "
         "types are lexical/cult formulae (KU-RO, commodity terms, the "
         "JA-SA-SA-RA-ME-class libation strings) while the long hapaxes remain "
         "name-shaped.  The recurring stock is correspondingly the short, "
         "frequent, lexical/chancery core.  An open name "
         "class is INHERENTLY hapax-rich: every new individual recorded once adds "
         "a singleton, so a large hapax fraction is the EXPECTED morphology of an "
         "onomasticon, not an anomaly.")
    w("")
    wrap("BUT WE DO NOT OVER-READ (the hapax-inflation discipline).  Three "
         "honest caveats keep this from hardening into more than it is.  (1) "
         "UNDERSAMPLING is NOT excluded and is partly REAL: a once-attested "
         "corpus type is exactly what an undersampled larger vocabulary also "
         "produces, and several of the diagnostic contrasts (length, sign "
         "rarity, raw PN-score) are mechanically EXPECTED under undersampling "
         "too -- they do not, by themselves, prove 'name'.  The two readings are "
         "not mutually exclusive: the tail is an open onomastic class THAT IS "
         "ALSO undersampled (we see each name once because sampling is thin). (2) "
         "The PN-SHAPE label is a SHAPE, not a reading: it certifies a token "
         "looks like a name slot, not that it is one -- a thin residue of the "
         "tail is surely opaque lexicon, loan-words, or damaged spellings, not "
         "personal names. (3) The site/genre contrast is the finding LEAST "
         "vulnerable to hapax inflation in the trapped direction (we compare "
         "marginal distributions of type-sets, never per-hapax concentration). "
         "It shows the tail is the SAME archive distribution's thin end -- same "
         "sites and genres as the recurring stock, no hapax-only register -- but "
         "MORE DISPERSED off the HT mega-archive (small-to-moderate V~0.25), a "
         "dispersion that largely tracks per-site sampling depth (sparsely-"
         "sampled sites contribute almost only singletons).  That fits 'an open "
         "onomasticon embedded in the ordinary administration, thinly sampled at "
         "the provincial sites' better than 'a distinct lexical register'.")
    w("")
    wrap("DECIPHERMENT-CEILING IMPLICATION (R490's opaque tail).  If the hapax "
         "tail is overwhelmingly an open onomastic class, then the lexical "
         "decipherment ceiling is NOT bounded by it: names are FUNCTION-assigned "
         "(slot known, value not), not OPAQUE-lexical, so the ~800 hapaxes do NOT "
         "represent ~800 unrecoverable WORDS -- they represent one productive name "
         "category we can describe but not pronounce-with-meaning.  The genuinely "
         "lexical translatable target stays SMALL (R444's recurring lexical core "
         "of ~185 types; R446's ~48 multi-sign appellatives), and R490's real "
         "OPAQUE tail is the THIN residue of the hapax set that is NOT name-shaped "
         "plus the undeciphered *NNN forms -- not the onomastic bulk.  The "
         "practical ceiling is therefore set by corpus SIZE for the recurring "
         "lexicon (more tablets would recur more lexemes) and by the "
         "fundamentally un-glossable nature of names for the tail; growing the "
         "corpus would mostly add MORE hapax names, not lift the lexical ceiling. "
         "This is descriptive; it makes no substrate-affiliation claim.")
    w("")

    # ======================================================================
    # BOTTOM LINE
    # ======================================================================
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    wrap(f"Of {n_pure} multi-sign syllabic Linear A word-types, {len(hap_p)} "
         f"({100*len(hap_p)/n_pure:.0f}%) are HAPAX (occur exactly once), carrying "
         f"{100*len(hap_p)/occ_pure:.0f}% of the universe's tokens; recurring "
         f"types (>=2) are {100*len(rec2_p)/n_pure:.0f}% of types but carry "
         f"{100*sum(freq(t) for t in rec2_p)/occ_pure:.0f}% of tokens -- a steep "
         f"Zipfian expected under any model.  Versus the recurring stock the "
         f"hapax tail is LONGER (Cliff's delta {pn_len:+.2f}), built from RARER "
         f"signs/cells (delta {d_rar:+.2f}), scores MORE NAME-LIKE (PN-score delta "
         f"{d_pn:+.2f}), and is PN-SHAPED at a higher rate "
         f"({100*rh_:.0f}% vs {100*r2_:.0f}%, Cramer's V {Vpn:.2f}); it occupies "
         f"the SAME sites and support-genres as the recurring stock but is more "
         f"DISPERSED off the dominant HT archive (Cramer's V {Vsite:.2f} / "
         f"{Vgenre:.2f}, small-to-moderate, largely a per-site sampling-depth "
         f"effect).  Read together -- and "
         f"resisting the hapax-inflation trap that downgraded an earlier Jaccard "
         f"result -- the tail is MOSTLY an OPEN ONOMASTIC class (personal/place "
         f"names), the administrative onomasticon that R444 put at ~81% of types "
         f"and R490 placed in the FUNCTION-assigned tier: an open name class is "
         f"inherently hapax-rich, and the length/rarity/PN-score contrasts are "
         f"exactly its expected morphology.  Critically, this is NOT a long "
         f"OPAQUE-LEXICAL tail: names are slot-known not value-opaque, so the "
         f"~{len(hap_p)} hapaxes do not raise the lexical decipherment ceiling -- "
         f"the translatable lexicon stays small (R444 ~185 recurring lexical "
         f"types), more tablets would mostly add more hapax NAMES, and R490's true "
         f"opaque residue is the thin non-name fraction plus undeciphered *NNN. "
         f"We HEDGE: undersampling is real and not excluded (the tail is an open "
         f"onomasticon that is ALSO thinly sampled), several contrasts are "
         f"mechanically expected under undersampling alone, and PN-shape is a "
         f"shape not a reading -- so the result is a property-consistent "
         f"interpretation, not a census.  Descriptive only; no phonetic or "
         f"substrate-affiliation claim.")
    w("")
    w(BAR)
    w("END R497")
    w(BAR)

    text = _BUF.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write(
        "[SUMMARY] SYL-PURE multi-sign N=%d hapax=%d (%.0f%%, %.0f%% of tok); "
        "recur>=2=%d\n" % (n_pure, len(hap_p), 100*len(hap_p)/n_pure,
                           100*len(hap_p)/occ_pure, len(rec2_p)))
    sys.stdout.write(
        "[SUMMARY] LENGTH delta=%+.3f  SIGN-RARITY delta=%+.3f  "
        "PN-score delta=%+.3f\n" % (pn_len, d_rar, d_pn))
    sys.stdout.write(
        "[SUMMARY] PN-shape hapax=%.0f%% recur=%.0f%% V=%.2f | "
        "SITE V=%.2f GENRE V=%.2f\n" % (100*rh_, 100*r2_, Vpn, Vsite, Vgenre))


if __name__ == "__main__":
    main()
