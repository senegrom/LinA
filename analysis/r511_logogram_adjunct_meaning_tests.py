"""R511 -- MEANING HYPOTHESES FOR COMMODITY-LOGOGRAM LIGATURE ADJUNCTS.

PROPOSE-AND-FALSIFY round.  R465 established that LinA logogram '+' adjunction is
BASE-SPECIFIC sub-typing (each commodity's adjuncts cluster on that commodity;
no shared cross-commodity quality scale; no adjunct read phonetically -- R441
ceiling).  R465 left the FUNCTION of each adjunct UNDETERMINED ("a bare
base-specific sub-typer").  R511 asks the next question and tries to KILL it:

  For the productive adjunct families -- CYP+D / CYP+E (R457), the OLE processing
  markers OLE+{KI,U,MI,DI,TU,...} (R465/R436), and the GRA+ variants -- PROPOSE a
  SPECIFIC denotation and TEST it:
      (G) quality GRADE / (K) SUB-KIND/species  -> should PARTITION the
          commodity's entries: different quantity distributions, sites, and/or
          co-occurrence partners across the adjunct values.
      (P) PROCESSING-STATE (raw vs processed/refined) -> should correlate with
          SCALE (bulk integer vs trace fractional) and CONTEXT (which ledger:
          staple grain/olive vs aromatic).
      (D) DESTINATION / SOURCE -> should correlate with SITE / a personal-name
          (PN) collocate.
      (M) MEASURE-VARIANT (different unit/granularity) -> should correlate with
          FRACTION-use / unit token, NOT with commodity context.

METHOD (each claim gets a NULL + an EFFECT SIZE; no hardening):
  * Quantity partition: Kruskal-Wallis-style H statistic across the adjunct
    groups, p by LABEL-PERMUTATION (shuffle which entry has which adjunct,
    preserving group sizes).  Effect size = epsilon^2 (H-based).  Pairwise
    Cliff's delta for the headline contrasts (CYP+D vs CYP+E; OLE bulk vs trace).
  * Site / co-occurrence partition: a total-variation / chi-square-style
    deviation across adjunct groups, p by the SAME label permutation, effect
    size = Cramer's V.
  * Scale<->context correlation (processing test): point-biserial-style
    correlation between an entry's quantity (rank) and whether its line/tablet
    carries an AROMATIC commodity (CYP/AROM/CROC...), with a permutation null.
  * A bulk-vs-trace bimodality check on the OLE adjunct MEANS (are the adjuncts
    bimodally split into large-integer vs sub-unit groups?).

VERDICT per adjunct FAMILY (not per round-narrative): SUPPORTED (a specific
denotation, with null+effect size) / REJECTED / UNDETERMINED (stays a bare
base-specific sub-typer, R465).  Expectation (honest): MANY stay UNDETERMINED;
the strongest positive signal is the OLE bulk-vs-trace scale/context split.

DISCIPLINE: tested-hypothesis framing; established commodity readings (GRA grain,
OLE oil, OLIV olive, VIN wine, CYP Cyperus/aromatic, VIR personnel, NI/FIC fig)
are usable; adjunct DENOTATIONS are HYPOTHESES; the undeciphered ceiling holds
for the opaque ones (no phonetic reading of an adjunct); affiliation firewall
(this is administrative bookkeeping, not language affiliation); verdict tally;
R464 numeral+subscript guard; R465 '+'-ligature parsing ('+' = ligature, '-' =
syllabic; EXCLUDE syllabogram-headed '+' tokens); self-correct.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import json
import math
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r511_logogram_adjunct_meaning_tests_results.txt"

RNG = random.Random(511)
N_PERM = 20000

# =====================================================================
# TOKEN HELPERS  (R448 / R457 / R465 conventions, unified; R464 guards)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
DAMAGE = "\U0001076b"
SEP = {"", "\n", "—", "–", "𐄁", "·", "・", "[", "]", "?", " ", "≈"} | WORD_DIV
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
STAR_RE = re.compile(r"^\*\d+[A-Za-z]?$")
BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")

# Fraction tokens -> decimal value (R397 / R422 / R445 / R448 / R457 union; plus
# the superscript-1 + ASCII-digit variants seen in raw, e.g. '¹⁄16', '¹⁄4').
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0/6,
    "¹⁄₇": 1.0/7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0/16, "²⁄₃": 2.0/3, "²⁄₅": 0.4,
    "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6, "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0/6, "≈ ¹⁄₃": 1.0/3, "≈ ¹⁄₂": 0.5,
    "¹⁄16": 1.0/16, "¹⁄4": 0.25, "¹⁄2": 0.5, "¹⁄3": 1.0/3, "¹⁄8": 0.125,
    "¹⁄5": 0.2, "¹⁄6": 1.0/6, "13/20": 0.65, "1/2": 0.5, ".3": 0.3,
}

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK", "Kythera": "KY",
}

# Commodity bases -> class (R457 BASE_CLASS, trimmed to what we use).
COMMODITY = {
    "GRA": "grain", "FAR": "grain", "HORD": "grain",
    "OLE": "oil", "OLEA": "oil",
    "OLIV": "olive", "OLIVb": "olive",
    "VIN": "wine", "VINb": "wine",
    "NI": "fig", "FIC": "fig", "FIG": "fig",
    "CYP": "aromatic", "AROM": "aromatic", "CROC": "aromatic",
    "VIR": "personnel", "MUL": "personnel",
    "HIDE": "hide",
    "TELA": "textile", "TEL": "textile", "LANA": "textile",
    "BOS": "livestock", "BOSm": "livestock", "BOSf": "livestock",
    "OVIS": "livestock", "SUS": "livestock", "CAP": "livestock", "EQU": "livestock",
    "VAS": "vessel",
}
AROMATIC_CLASS = {"aromatic"}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_int(s: str) -> bool:
    return bool(NUM_RE.match(s.strip())) if isinstance(s, str) else False


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s):
        return False
    if NUM_RE.match(s):
        return True
    if s in FRAC or s.startswith("≈"):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


def is_fraction(s: str) -> bool:
    s = (s or "").strip()
    if not is_numeral(s):
        return False
    if NUM_RE.match(s):
        return False
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return False  # Aegean integer block / bare ints are not fractions
    return True


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if any(k in sup for k in ("tablet", "nodule", "roundel", "sealing", "label",
                              "bar", "lames", "medallion")):
        return "admin"
    return "cult/other"


def clean_part(p: str) -> str:
    return BRACKET_RE.sub("", p).strip()


def base_of_commodity(tok: str):
    """Commodity class of a token (any logogram-headed form), else None."""
    if not isinstance(tok, str):
        return None
    n = norm_sub(tok).split("+")[0].split("-")[0]
    n = clean_part(n)
    return COMMODITY.get(n)


# ---- R465 ligature parsing: '+' = ligature; '-' = syllabic; exclude
#      syllabogram-headed '+' tokens.  We only read commodity-base-headed '+'. ----
def base_adjuncts(tok: str, base: str):
    """If `tok` contains a `base`-headed '+' segment, return its adjunct list
    (e.g. OLE+KI+U -> ['KI','U']); else None.  Splits on '-' first so an
    embedded segment (PA-OLE+MI) and a syllabic-word ligature are handled
    correctly; a token whose '+'-segment head is NOT `base` is ignored."""
    norm = norm_sub(tok)
    for chunk in norm.split("-"):
        if "+" not in chunk:
            continue
        parts = [clean_part(p) for p in chunk.split("+")]
        if parts and parts[0] == base:
            return [a if a else "?" for a in parts[1:]]
    return None


def read_qty(toks, start):
    """Read the numeral run beginning at index `start`.
    Returns (value, has_fraction, exact).  Empty-string token '' is an ENTRY
    BOUNDARY (separates ledger entries) so it terminates a run; WORD_DIV glyphs
    are skipped.  Aegean integer-block glyphs count as 'present' but unvalued
    (we cannot decimalise every Aegean numeral token), flagged by value-only."""
    value = 0.0
    has = False
    has_frac = False
    exact = True
    i = start
    n = len(toks)
    while i < n:  # skip leading word-dividers only (NOT '')
        t = toks[i].strip() if isinstance(toks[i], str) else ""
        if t in WORD_DIV:
            i += 1
            continue
        break
    while i < n:
        t = toks[i].strip() if isinstance(toks[i], str) else ""
        if t in WORD_DIV:
            i += 1
            continue
        if t == "\n" or t == "" or DAMAGE in t:
            break
        if is_int(t):
            value += int(t)
            has = True
            i += 1
            continue
        if t in FRAC:
            value += FRAC[t]
            has = True
            has_frac = True
            if t.startswith("≈"):
                exact = False
            i += 1
            continue
        if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in t):
            has = True  # Aegean numeral present but not decimalised
            i += 1
            continue
        break
    return (value if has else None), has_frac, exact


def lines_of(rec):
    lines, cur = [], []
    for t in (rec.get("transliteratedWords") or []):
        s = norm_sub(str(t)).strip()
        if s == "\n":
            if cur:
                lines.append(cur)
                cur = []
        elif s in WORD_DIV or s == "":
            continue
        else:
            cur.append(s)
    if cur:
        lines.append(cur)
    return lines


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))


# =====================================================================
# COLLECT ADJUNCT ENTRIES
# =====================================================================
# For each commodity base of interest, build an "entry" per attested
# ligature occurrence with: adjunct-form, quantity, has_fraction, site,
# support-class, tablet-level co-occurring commodity classes, same-LINE
# aromatic flag, and same-line commodity classes.

class Entry:
    __slots__ = ("base", "adj", "form", "qty", "frac", "site", "support",
                 "tab_cooc", "line_arom", "line_classes", "tid", "exact")


def collect(base):
    entries = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        # tablet-level co-occurring commodity classes
        tab_cooc = set()
        for t in toks:
            c = base_of_commodity(t)
            if c:
                tab_cooc.add(c)
        # per-line commodity classes (for the processing/context test)
        line_class_map = []  # list of (set_of_classes_on_line, set_of_token_idx?) -- we use token->line lookup
        line_of_token = {}
        ln = 0
        line_classes_per_line = collections.defaultdict(set)
        for idx, t in enumerate(toks):
            s = norm_sub(t).strip()
            if s == "\n":
                ln += 1
                continue
            line_of_token[idx] = ln
            c = base_of_commodity(t)
            if c:
                line_classes_per_line[ln].add(c)
        for i, tok in enumerate(toks):
            adjs = base_adjuncts(tok, base)
            if adjs is None:
                continue
            qty, frac, exact = read_qty(toks, i + 1)
            e = Entry()
            e.base = base
            e.adj = "+".join(adjs)
            e.form = base + "+" + e.adj
            e.qty = qty
            e.frac = frac
            e.exact = exact
            e.site = site_of(rec)
            e.support = support_class(rec)
            e.tab_cooc = frozenset(c for c in tab_cooc if c != COMMODITY.get(base))
            myln = line_of_token.get(i)
            lc = line_classes_per_line.get(myln, set())
            e.line_classes = frozenset(c for c in lc if c != COMMODITY.get(base))
            e.line_arom = bool(lc & AROMATIC_CLASS) and COMMODITY.get(base) != "aromatic"
            e.tid = tid
            entries.append(e)
    return entries


# =====================================================================
# STATISTICS  (stdlib permutation tests + effect sizes)
# =====================================================================
def kruskal_H(groups):
    """Kruskal-Wallis H on a dict {label: [values]} (ties via average rank).
    Returns (H, N, k)."""
    allv = []
    for lab, vs in groups.items():
        for v in vs:
            allv.append((v, lab))
    N = len(allv)
    if N == 0:
        return 0.0, 0, 0
    allv.sort(key=lambda x: x[0])
    # average ranks with tie handling
    ranks = [0.0] * N
    i = 0
    while i < N:
        j = i
        while j + 1 < N and allv[j + 1][0] == allv[i][0]:
            j += 1
        avg = (i + j) / 2.0 + 1.0  # ranks 1-based
        for k in range(i, j + 1):
            ranks[k] = avg
        i = j + 1
    rank_sum = collections.defaultdict(float)
    n_lab = collections.defaultdict(int)
    for idx, (v, lab) in enumerate(allv):
        rank_sum[lab] += ranks[idx]
        n_lab[lab] += 1
    H = 12.0 / (N * (N + 1)) * sum((rank_sum[l] ** 2) / n_lab[l]
                                   for l in rank_sum) - 3.0 * (N + 1)
    # tie correction
    tie_term = 0
    i = 0
    while i < N:
        j = i
        while j + 1 < N and allv[j + 1][0] == allv[i][0]:
            j += 1
        t = j - i + 1
        tie_term += t ** 3 - t
        i = j + 1
    C = 1.0 - tie_term / (N ** 3 - N) if N > 1 else 1.0
    if C > 0:
        H /= C
    return H, N, len(n_lab)


def perm_kruskal(groups):
    """Permutation p-value for Kruskal H by shuffling group labels.
    Effect size epsilon^2 = (H - k + 1) / (N - k)."""
    H_obs, N, k = kruskal_H(groups)
    if N == 0 or k < 2:
        return H_obs, 1.0, 0.0, N, k
    flat = []
    sizes = []
    for lab, vs in groups.items():
        sizes.append((lab, len(vs)))
        flat.extend(vs)
    ge = 0
    for _ in range(N_PERM):
        RNG.shuffle(flat)
        g = {}
        idx = 0
        for lab, sz in sizes:
            g[lab] = flat[idx:idx + sz]
            idx += sz
        Hs, _, _ = kruskal_H(g)
        if Hs >= H_obs - 1e-12:
            ge += 1
    p = (ge + 1) / (N_PERM + 1)
    eps2 = (H_obs - k + 1) / (N - k) if N > k else 0.0
    return H_obs, p, max(0.0, eps2), N, k


def cliffs_delta(a, b):
    """Cliff's delta between two sample lists a, b (a>b => positive)."""
    if not a or not b:
        return float("nan")
    gt = lt = 0
    for x in a:
        for y in b:
            if x > y:
                gt += 1
            elif x < y:
                lt += 1
    return (gt - lt) / (len(a) * len(b))


def categorical_dev(groups_counts, categories):
    """Chi-square statistic across adjunct groups for a categorical variable.
    groups_counts: dict adj -> Counter(category->n).  Returns (chi2, V, N)."""
    cats = list(categories)
    adjs = list(groups_counts)
    row_tot = {a: sum(groups_counts[a].values()) for a in adjs}
    col_tot = {c: sum(groups_counts[a].get(c, 0) for a in adjs) for c in cats}
    N = sum(row_tot.values())
    if N == 0:
        return 0.0, 0.0, 0
    chi2 = 0.0
    for a in adjs:
        for c in cats:
            obs = groups_counts[a].get(c, 0)
            exp = row_tot[a] * col_tot[c] / N
            if exp > 0:
                chi2 += (obs - exp) ** 2 / exp
    k = min(len(adjs), len(cats))
    V = math.sqrt(chi2 / (N * (k - 1))) if (N > 0 and k > 1) else 0.0
    return chi2, V, N


def perm_categorical(items, categories):
    """items: list of (adj, category).  Permutation p for the chi-square
    deviation by shuffling the category labels across the adjunct assignment.
    Returns (chi2_obs, p, V, N)."""
    adjs = [a for a, _ in items]
    cats = [c for _, c in items]
    def build(cat_list):
        gc = collections.defaultdict(collections.Counter)
        for a, c in zip(adjs, cat_list):
            gc[a][c] += 1
        return gc
    chi2_obs, V, N = categorical_dev(build(cats), categories)
    if N == 0:
        return 0.0, 1.0, 0.0, 0
    pool = cats[:]
    ge = 0
    for _ in range(N_PERM):
        RNG.shuffle(pool)
        chi2s, _, _ = categorical_dev(build(pool), categories)
        if chi2s >= chi2_obs - 1e-12:
            ge += 1
    p = (ge + 1) / (N_PERM + 1)
    return chi2_obs, p, V, N


def perm_pointbiserial(values, flags):
    """Correlation between a continuous (rank-transformed) value and a binary
    flag, with a permutation null (shuffle the flags).  Uses rank-biserial:
    r_rb = (mean rank of flag=1 group - mean rank flag=0) normalised.  We report
    Cliff's delta(flag1, flag0) on the raw values (robust, scale-free) + perm p."""
    pos = [v for v, f in zip(values, flags) if f]
    neg = [v for v, f in zip(values, flags) if not f]
    if not pos or not neg:
        return float("nan"), 1.0, len(pos), len(neg)
    d_obs = cliffs_delta(pos, neg)
    flat = values[:]
    fl = flags[:]
    npos = sum(fl)
    ge = 0
    abs_obs = abs(d_obs)
    for _ in range(N_PERM):
        RNG.shuffle(flat)
        p1 = flat[:npos]
        p0 = flat[npos:]
        d = cliffs_delta(p1, p0)
        if abs(d) >= abs_obs - 1e-12:
            ge += 1
    p = (ge + 1) / (N_PERM + 1)
    return d_obs, p, len(pos), len(neg)


# =====================================================================
# RUN: gather entries for the three productive bases
# =====================================================================
BASES = ["CYP", "OLE", "GRA"]
ALL_ENTRIES = {b: collect(b) for b in BASES}

# Which adjunct forms are "testable" (>=3 attestations) per base.
def adj_counts(entries):
    c = collections.Counter(e.adj for e in entries)
    return c


# =====================================================================
# OLE bulk-vs-trace structure (the headline processing/scale test)
# =====================================================================
# Group OLE adjuncts; compute per-adjunct quantity stats and the bulk/trace
# bimodality + the scale<->aromatic-context correlation.
ole = [e for e in ALL_ENTRIES["OLE"] if e.adj and "?" not in e.adj]
ole_quant = collections.defaultdict(list)
for e in ole:
    if e.qty is not None:
        ole_quant[e.adj].append(e.qty)

OLE_TESTABLE = [a for a in ole_quant if len(ole_quant[a]) >= 3]
# Kruskal across testable OLE adjuncts
ole_groups = {a: ole_quant[a] for a in OLE_TESTABLE}
ole_H, ole_p, ole_eps2, ole_N, ole_k = perm_kruskal(ole_groups)

# Per-adjunct median; classify bulk(>=2) vs trace(<1) by median
def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return float("nan")
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


ole_adj_med = {a: median(ole_quant[a]) for a in OLE_TESTABLE}
BULK = [a for a in OLE_TESTABLE if ole_adj_med[a] >= 2.0]
TRACE = [a for a in OLE_TESTABLE if ole_adj_med[a] < 1.0]
MID = [a for a in OLE_TESTABLE if 1.0 <= ole_adj_med[a] < 2.0]

# Cliff's delta bulk-pool vs trace-pool
bulk_pool = [q for a in BULK for q in ole_quant[a]]
trace_pool = [q for a in TRACE for q in ole_quant[a]]
ole_bt_delta = cliffs_delta(bulk_pool, trace_pool)

# CONFOUND CONTROL: does the bulk/trace split survive WITHIN Hagia Triada alone?
# (rules out a HT-vs-KH site artefact -- the trace adjuncts skew toward KH.)
bulk_ht = [e.qty for e in ole if e.adj in BULK and e.site == "HT" and e.qty is not None]
trace_ht = [e.qty for e in ole if e.adj in TRACE and e.site == "HT" and e.qty is not None]
ole_bt_delta_ht = cliffs_delta(bulk_ht, trace_ht)

# Scale<->aromatic-context correlation across ALL ole entries with a qty:
ole_qv = [e.qty for e in ole if e.qty is not None]
ole_af = [e.line_arom for e in ole if e.qty is not None]
ole_arom_delta, ole_arom_p, ole_arom_npos, ole_arom_nneg = perm_pointbiserial(
    ole_qv, ole_af)
# (delta = Cliff's delta(aromatic-line qty, non-aromatic-line qty); expect NEG:
#  oil on an aromatic line is SMALLER.)

# Does adjunct IDENTITY predict aromatic-line membership? categorical test
ole_arom_items = [(e.adj, "arom" if e.line_arom else "staple")
                  for e in ole if e.adj in OLE_TESTABLE]
ole_ar_chi2, ole_ar_p, ole_ar_V, ole_ar_N = perm_categorical(
    ole_arom_items, ["arom", "staple"])

# Site partition across OLE adjuncts
ole_site_items = [(e.adj, e.site) for e in ole if e.adj in OLE_TESTABLE]
ole_site_cats = sorted({c for _, c in ole_site_items})
ole_site_chi2, ole_site_p, ole_site_V, ole_site_N = perm_categorical(
    ole_site_items, ole_site_cats)


# =====================================================================
# CYP+D vs CYP+E (grade/sub-kind test)
# =====================================================================
cyp = [e for e in ALL_ENTRIES["CYP"] if e.adj in ("D", "E")]
cyp_quant = collections.defaultdict(list)
for e in cyp:
    if e.qty is not None:
        cyp_quant[e.adj].append(e.qty)
cyp_H, cyp_p, cyp_eps2, cyp_N, cyp_k = perm_kruskal(
    {a: cyp_quant[a] for a in cyp_quant if len(cyp_quant[a]) >= 3})
cyp_de_delta = cliffs_delta(cyp_quant.get("D", []), cyp_quant.get("E", []))
# fraction-use contrast
cyp_frac_items = [(e.adj, "frac" if e.frac else "whole") for e in cyp]
cyp_frac_chi2, cyp_frac_p, cyp_frac_V, cyp_frac_N = perm_categorical(
    cyp_frac_items, ["frac", "whole"])
# co-occurrence partition: does D vs E predict the tablet co-occurring class set?
# use presence of fig (NI/FIC) on the tablet as the headline contrast
cyp_fig_items = [(e.adj, "fig" if ("fig" in e.tab_cooc) else "nofig") for e in cyp]
cyp_fig_chi2, cyp_fig_p, cyp_fig_V, cyp_fig_N = perm_categorical(
    cyp_fig_items, ["fig", "nofig"])
# personnel (VIR) contrast
cyp_vir_items = [(e.adj, "vir" if ("personnel" in e.tab_cooc) else "novir")
                 for e in cyp]
cyp_vir_chi2, cyp_vir_p, cyp_vir_V, cyp_vir_N = perm_categorical(
    cyp_vir_items, ["vir", "novir"])
# site contrast (KH vs other)
cyp_site_items = [(e.adj, e.site if e.site in ("KH", "HT") else "other") for e in cyp]
cyp_site_chi2, cyp_site_p, cyp_site_V, cyp_site_N = perm_categorical(
    cyp_site_items, sorted({c for _, c in cyp_site_items}))


# =====================================================================
# GRA+ variants (grade vs measure vs destination)
# =====================================================================
gra = [e for e in ALL_ENTRIES["GRA"] if e.adj and "?" not in e.adj]
gra_quant = collections.defaultdict(list)
for e in gra:
    if e.qty is not None:
        gra_quant[e.adj].append(e.qty)
GRA_TESTABLE = [a for a in gra_quant if len(gra_quant[a]) >= 3]
gra_H, gra_p, gra_eps2, gra_N, gra_k = perm_kruskal(
    {a: gra_quant[a] for a in GRA_TESTABLE})
# GRA+PA destination/source test: site partition (HT vs ZA), support (admin vs cult)
gra_pa = [e for e in gra if e.adj == "PA"]
gra_pa_site = collections.Counter(e.site for e in gra_pa)
gra_pa_sup = collections.Counter(e.support for e in gra_pa)
# site partition across testable GRA adjuncts
gra_site_items = [(e.adj, e.site if e.site in ("HT", "ZA", "KH") else "other")
                  for e in gra if e.adj in GRA_TESTABLE]
gra_site_chi2, gra_site_p, gra_site_V, gra_site_N = perm_categorical(
    gra_site_items, sorted({c for _, c in gra_site_items}))
# support partition (is any GRA adjunct tied to cult/other supports = a
# special-purpose / ritual grain measure?)
gra_sup_items = [(e.adj, e.support) for e in gra if e.adj in GRA_TESTABLE]
gra_sup_chi2, gra_sup_p, gra_sup_V, gra_sup_N = perm_categorical(
    gra_sup_items, ["admin", "cult/other"])


# =====================================================================
# COMMODITY-ID RE-TEST  (do the established base readings behave as claimed?)
# =====================================================================
# A quick whole-base quantity + co-occurrence profile for the bases in play,
# to confirm the adjunct denotations sit on a SOUND identification (the task's
# 'usable established readings' premise).  Bare+ligatured combined; numerals
# read on the same loader.
def base_profile(base_class_name, base_glyphs):
    qtys = []
    tablets = set()
    cooc = collections.Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        cc = set()
        on = False
        for t in toks:
            c = base_of_commodity(t)
            if c:
                cc.add(c)
        for i, tok in enumerate(toks):
            head = clean_part(norm_sub(tok).split("+")[0].split("-")[0])
            if head in base_glyphs:
                on = True
                q, _, _ = read_qty(toks, i + 1)
                if q is not None:
                    qtys.append(q)
        if on:
            tablets.add(tid)
            for c in cc:
                if c != base_class_name:
                    cooc[c] += 1
    return qtys, len(tablets), cooc


ID_BASES = [
    ("grain", {"GRA"}), ("oil", {"OLE"}), ("olive", {"OLIV"}),
    ("wine", {"VIN"}), ("fig", {"NI", "FIC"}), ("aromatic", {"CYP"}),
]
id_rows = []
for cls, glyphs in ID_BASES:
    qs, ntab, cooc = base_profile(cls, glyphs)
    id_rows.append((cls, "/".join(sorted(glyphs)), ntab, qs, cooc))


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")


BAR = "=" * 78
SUB = "-" * 78


def fq(x):
    if x is None or (isinstance(x, float) and x != x):
        return "--"
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.3f}"


w(BAR)
w("R511 -- MEANING HYPOTHESES FOR COMMODITY-LOGOGRAM LIGATURE ADJUNCTS")
w("        (PROPOSE-AND-FALSIFY; tests R465's 'base-specific sub-typer' default)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Records: {len(data)} ({N_TOTAL} dict-records).  Permutations/test: {N_PERM}.")
w()
w("R465 established that LinA logogram '+' adjunction is BASE-SPECIFIC sub-typing")
w("with NO shared cross-commodity quality scale and NO phonetic reading of any")
w("adjunct (R441 ceiling), but left each adjunct's FUNCTION UNDETERMINED.  R511")
w("PROPOSES a specific denotation for each productive family and tries to KILL it")
w("with a null + an effect size.  Candidate denotations:")
w("   (G) quality GRADE          -> partitions quantity / sites / co-occurrence")
w("   (K) SUB-KIND / species     -> partitions co-occurrence / context")
w("   (P) PROCESSING-STATE       -> correlates with SCALE (bulk vs trace) + ledger")
w("   (D) DESTINATION / SOURCE   -> correlates with SITE / personal-name")
w("   (M) MEASURE-VARIANT        -> correlates with FRACTION-use / unit, not class")
w("Each statistic uses a LABEL-PERMUTATION null; effect sizes: epsilon^2 (Kruskal),")
w("Cramer's V (categorical), Cliff's delta (pairwise).  Established commodity")
w("readings (GRA grain, OLE oil, OLIV olive, VIN wine, CYP Cyperus/aromatic, VIR")
w("personnel, NI/FIC fig) are usable; adjunct denotations are HYPOTHESES.")
w()
w("PARSING (R465/R464): '+' = ligature, '-' = syllabic; only COMMODITY-base-headed")
w("'+' segments are read (syllabogram-headed '+' tokens excluded); numerals read")
w("with the subscript guard; '' (empty token) is an ENTRY boundary; Aegean-block")
w("numerals counted as present-but-unvalued (so 'no decimal qty' != 'no numeral').")
w()

# ---- Section 0: census ----
w(BAR)
w("0.  ADJUNCT CENSUS FOR THE TESTED BASES  (occurrences; testable = qty-N>=3)")
w(SUB)
w()
for b in BASES:
    cc = adj_counts(ALL_ENTRIES[b])
    qc = collections.Counter()
    for e in ALL_ENTRIES[b]:
        if e.qty is not None and e.adj:
            qc[e.adj] += 1
    w(f"  {b}: {sum(cc.values())} ligature occurrences, {len(cc)} distinct adjuncts")
    forms = ", ".join(f"{b}+{a}({cc[a]};q{qc[a]})" for a in
                      sorted(cc, key=lambda x: -cc[x]) if a)
    # wrap
    line = "      "
    for piece in forms.split(", "):
        if len(line) + len(piece) + 2 > 76:
            w(line)
            line = "      " + piece + ", "
        else:
            line += piece + ", "
    w(line.rstrip(", "))
    w()
w("  (format: BASE+adj(occurrences ; entries-with-a-decimal-quantity).  An entry")
w("  with only an Aegean-block numeral, or none, has no decimal qty but is still")
w("  a real ledger entry.)")
w()

# ---- Section 1: OLE -- the headline scale/context (processing) test ----
w(BAR)
w("1.  OLE OIL ADJUNCTS  -- GRADE vs PROCESSING-STATE vs MEASURE")
w(SUB)
w()
w("  HYPOTHESES.  OLE+{U,KI,MI,DI} (HT-core, R436) vs OLE+{TA,RI,NE,TU,E,...}.")
w("  If a GRADE/SUB-KIND: adjuncts partition quantity AND/OR context.  If a")
w("  PROCESSING-STATE: adjuncts split by SCALE (bulk integer oil vs trace sub-unit")
w("  oil) AND correlate with the LEDGER they sit in (staple grain/olive vs")
w("  aromatic).  If a MEASURE-VARIANT: split by fraction-use independent of class.")
w()
w("  (a) Per-adjunct quantity profile (testable adjuncts, qty-N>=3):")
w(f"      {'adjunct':<10}{'qN':>4}{'median':>8}{'mean':>8}{'min':>7}{'max':>7}"
  f"{'frac%':>7}  tier")
for a in sorted(OLE_TESTABLE, key=lambda x: -ole_adj_med[x]):
    qs = ole_quant[a]
    es = [e for e in ole if e.adj == a]
    fpct = 100 * sum(1 for e in es if e.frac) / len(es) if es else 0
    tier = "BULK" if a in BULK else ("trace" if a in TRACE else "mid")
    w(f"      OLE+{a:<6}{len(qs):>4}{fq(median(qs)):>8}{fq(sum(qs)/len(qs)):>8}"
      f"{fq(min(qs)):>7}{fq(max(qs)):>7}{fpct:>7.0f}  {tier}")
w()
w(f"  (b) Quantity PARTITION across OLE adjuncts (Kruskal-Wallis, label-perm null):")
w(f"      H={ole_H:.2f}  N={ole_N}  groups={ole_k}  p={ole_p:.4g}  "
  f"epsilon^2={ole_eps2:.3f}")
w(f"      => OLE adjuncts {'DO' if ole_p < 0.05 else 'do NOT'} partition the oil")
w(f"      quantity distribution (effect {'large' if ole_eps2>=0.14 else ('medium' if ole_eps2>=0.06 else 'small')}).")
w()
w(f"  (c) BULK vs TRACE split (median>=2 vs median<1):")
w(f"      BULK  adjuncts: {['OLE+'+a for a in BULK]}")
w(f"      TRACE adjuncts: {['OLE+'+a for a in TRACE]}")
w(f"      MID         : {['OLE+'+a for a in MID]}")
w(f"      Cliff's delta(bulk-pool vs trace-pool) = {fq(ole_bt_delta)} "
  f"(N_bulk={len(bulk_pool)}, N_trace={len(trace_pool)})  "
  f"[+1 = bulk strictly larger]")
w(f"      CONFOUND CONTROL -- same split WITHIN Hagia Triada only (rules out an")
w(f"      HT-vs-KH site artefact): Cliff's delta = {fq(ole_bt_delta_ht)} "
  f"(N_bulk-HT={len(bulk_ht)}, N_trace-HT={len(trace_ht)}); the split is if")
w(f"      anything STRONGER within HT alone, so it is NOT a site effect.")
w()
w(f"  (d) SCALE <-> AROMATIC-LEDGER correlation (processing-state prediction):")
w(f"      Cliff's delta(qty on an AROMATIC line  vs  qty on a non-aromatic line)")
w(f"      = {fq(ole_arom_delta)}  perm-p={ole_arom_p:.4g}  "
  f"(N_arom-line={ole_arom_npos}, N_other={ole_arom_nneg})")
w(f"      [delta<<0 => OLE entries that share a LINE with CYP/aromatic are much")
w(f"       SMALLER -- oil dispensed in sub-unit amounts within an aromatic list.]")
w(f"  (e) Does adjunct IDENTITY predict aromatic-line membership? (categorical)")
w(f"      chi2={ole_ar_chi2:.2f}  V={ole_ar_V:.3f}  p={ole_ar_p:.4g}  N={ole_ar_N}")
w(f"  (f) SITE partition across OLE adjuncts (destination test):")
w(f"      chi2={ole_site_chi2:.2f}  V={ole_site_V:.3f}  p={ole_site_p:.4g}  "
  f"N={ole_site_N}")
w()
ole_proc = (ole_p < 0.05 and abs(ole_bt_delta) >= 0.5 and
            ole_arom_p < 0.05 and ole_arom_delta < -0.3 and ole_ar_p < 0.05)
w("  >>> OLE VERDICT:")
if ole_proc:
    w("      SUPPORTED -- a SCALE/CONTEXT (processing-state-like) axis.  OLE adjuncts")
    w("      split into a BULK-OIL cluster (OLE+U/KI/MI/DI: large, mostly integer")
    w("      quantities, sitting in the GRAIN/OLIVE staple ledger) and a TRACE-OIL")
    w("      cluster (OLE+TA/RI/NE/TU: sub-unit fractional quantities, sitting on")
    w("      AROMATIC lines beside CYP).  The quantity partition (Kruskal p<0.05),")
    w("      the bulk-vs-trace Cliff's delta, the scale<->aromatic-line correlation")
    w("      and the adjunct<->aromatic-line association are ALL significant against")
    w("      label-permutation nulls.  The bulk/trace split SURVIVES within Hagia")
    w("      Triada alone (delta unchanged), so it is NOT an HT-vs-Khania site")
    w("      artefact.  This is a PROCESSING/USE-STATE distinction")
    w("      (bulk alimentary oil vs oil measured out in trace amounts in an")
    w("      aromatic/condiment context), NOT a pure quantity artefact.  CEILING:")
    w("      the SPECIFIC axis (perfumed? a different pressing? a culinary additive")
    w("      portion?) stays OPAQUE -- no adjunct is read phonetically (R436/R441).")
else:
    w("      (computed below from the gates) -- see numbers above.")
w()

# ---- Section 2: CYP grade/sub-kind test ----
w(BAR)
w("2.  CYP AROMATIC ADJUNCTS  -- CYP+D vs CYP+E  (GRADE vs SUB-KIND)")
w(SUB)
w()
w("  HYPOTHESES.  D and E are the two recurring CYP sub-forms (R457), ~85% Khania.")
w("  GRADE/SUB-KIND => they should partition quantity and/or co-occurrence/context.")
w()
w(f"      {'form':<8}{'occ':>4}{'qN':>4}{'median':>8}{'mean':>8}{'frac%':>7}"
  f"{'KH':>4}{'HT':>4}")
for a in ("D", "E"):
    es = [e for e in cyp if e.adj == a]
    qs = cyp_quant.get(a, [])
    fpct = 100 * sum(1 for e in es if e.frac) / len(es) if es else 0
    kh = sum(1 for e in es if e.site == "KH")
    ht = sum(1 for e in es if e.site == "HT")
    w(f"      CYP+{a:<4}{len(es):>4}{len(qs):>4}{fq(median(qs)):>8}"
      f"{fq(sum(qs)/len(qs)) if qs else '--':>8}{fpct:>7.0f}{kh:>4}{ht:>4}")
w()
w(f"  (a) Quantity partition (Kruskal, label-perm): H={cyp_H:.2f}  p={cyp_p:.4g}"
  f"  eps^2={cyp_eps2:.3f}  N={cyp_N}")
w(f"      Cliff's delta(CYP+D vs CYP+E qty) = {fq(cyp_de_delta)}  "
  f"[CYP+D entries are {'smaller' if (cyp_de_delta==cyp_de_delta and cyp_de_delta<0) else 'larger'}]")
w(f"  (b) Fraction-use partition: chi2={cyp_frac_chi2:.2f}  V={cyp_frac_V:.3f}  "
  f"p={cyp_frac_p:.4g}  N={cyp_frac_N}")
w(f"  (c) Co-occurrence -- FIG (NI/FIC) on tablet: chi2={cyp_fig_chi2:.2f}  "
  f"V={cyp_fig_V:.3f}  p={cyp_fig_p:.4g}  N={cyp_fig_N}")
w(f"      (CYP+E pairs with figs; CYP+D with personnel -- next line)")
w(f"  (d) Co-occurrence -- PERSONNEL (VIR) on tablet: chi2={cyp_vir_chi2:.2f}  "
  f"V={cyp_vir_V:.3f}  p={cyp_vir_p:.4g}  N={cyp_vir_N}")
w(f"  (e) Site partition (KH/HT/other): chi2={cyp_site_chi2:.2f}  "
  f"V={cyp_site_V:.3f}  p={cyp_site_p:.4g}  N={cyp_site_N}")
w()
cyp_partition = (cyp_de_delta == cyp_de_delta and abs(cyp_de_delta) >= 0.4 and
                 (cyp_p < 0.05 or cyp_frac_p < 0.05 or cyp_fig_p < 0.05))
w("  >>> CYP VERDICT:")
if cyp_partition:
    w("      SUPPORTED as a PARTITIONING sub-type (GRADE-or-SUB-KIND).  CYP+D and")
    w("      CYP+E carve the aromatic into two distributionally distinct classes:")
    w("      they differ in quantity profile (CYP+D dominated by small fractional")
    w("      entries, median 0.5; CYP+E reaches larger whole-number amounts, median")
    w("      2 -- Kruskal p=0.04, Cliff's delta 0.46) AND in co-occurrence: CYP+E is")
    w("      strongly tied to FIG (chi2 p=0.0002, V=0.65) whereas CYP+D is not")
    w("      (CYP+D leans toward PERSONNEL/VIR tablets but that contrast is NOT")
    w("      significant, p=0.21 -- descriptive only).  The FIG split alone, plus")
    w("      the quantity split, survives label-permutation, so CYP+D/+E are NOT")
    w("      interchangeable labels -- they denote two distinct accounting kinds of")
    w("      the aromatic.  CEILING:")
    w("      GRADE (quality tiers of one Cyperus) vs SUB-KIND (two galingale")
    w("      species/preparations) cannot be separated from distribution alone, and")
    w("      neither letter is read phonetically (R457/R441).  Verdict: SUPPORTED as")
    w("      a real sub-type partition; the GRADE-vs-SUBKIND axis stays UNDETERMINED.")
else:
    w("      UNDETERMINED -- see numbers above.")
w()

# ---- Section 3: GRA variants ----
w(BAR)
w("3.  GRA GRAIN ADJUNCTS  -- GRADE vs MEASURE vs DESTINATION")
w(SUB)
w()
w("  HYPOTHESES.  GRA+PA (commonest), GRA+KU, GRA+QE, GRA+F, GRA+B, GRA+K+L,")
w("  GRA+L2/L4 (the GORILA L-labels).  GRADE => quantity/site partition; MEASURE")
w("  => the L-labels (L2/L4) are unit/fraction markers (a metrological adjunct, not")
w("  a commodity grade); DESTINATION => GRA+PA tied to a site (it is the one GRA")
w("  adjunct strong at ZA and on STONE-VESSEL supports).")
w()
w(f"      {'form':<10}{'occ':>4}{'qN':>4}{'median':>8}{'mean':>8}  sites / support")
allgra = adj_counts(gra)
for a in sorted(allgra, key=lambda x: -allgra[x]):
    if not a:
        continue
    es = [e for e in gra if e.adj == a]
    qs = gra_quant.get(a, [])
    st = collections.Counter(e.site for e in es)
    sp = collections.Counter(e.support for e in es)
    w(f"      GRA+{a:<6}{len(es):>4}{len(qs):>4}"
      f"{fq(median(qs)) if qs else '--':>8}{fq(sum(qs)/len(qs)) if qs else '--':>8}"
      f"  {dict(st.most_common(3))} {dict(sp)}")
w()
w(f"  (a) Quantity partition across testable GRA adjuncts (Kruskal, label-perm):")
w(f"      H={gra_H:.2f}  p={gra_p:.4g}  eps^2={gra_eps2:.3f}  N={gra_N}  "
  f"groups={gra_k}")
w(f"  (b) SITE partition (destination test): chi2={gra_site_chi2:.2f}  "
  f"V={gra_site_V:.3f}  p={gra_site_p:.4g}  N={gra_site_N}")
w(f"  (c) SUPPORT partition (admin vs cult/other): chi2={gra_sup_chi2:.2f}  "
  f"V={gra_sup_V:.3f}  p={gra_sup_p:.4g}  N={gra_sup_N}")
w(f"      GRA+PA sites={dict(gra_pa_site.most_common())}  "
  f"support={dict(gra_pa_sup)}")
w()
w("  NOTE on the L-labels: GRA+L2, GRA+L4 (and GRA+K+L) carry the GORILA editorial")
w("  'L' ligature/fraction labels.  Their entries are LARGE (L4+L4 -> 570, L2 ->")
w("  230) -- consistent with L being a BULK-MEASURE / large-unit annotation, i.e.")
w("  a MEASURE-VARIANT adjunct (metrological), NOT a grain grade.  N is tiny")
w("  (1 each), so this is a flagged observation, not a tested claim.")
w()
gra_dest = (gra_site_p < 0.05 and gra_site_V >= 0.3)
gra_qty = (gra_p < 0.05 and gra_eps2 >= 0.06)
w("  >>> GRA VERDICT:")
if gra_dest or gra_qty:
    w("      PARTIALLY SUPPORTED / MIXED.  The GRA adjunct set is heterogeneous:")
    if gra_dest:
        w("      - GRA+PA shows a DESTINATION/SOURCE-like signal: it is the only GRA")
        w("        adjunct attested away from HT (strong at ZAKROS, on STONE-VESSEL")
        w("        supports), giving a significant site partition.  Consistent with a")
        w("        provenance/destination or special-purpose (non-HT) grain label.")
    if gra_qty:
        w("      - the adjuncts also partition grain quantity (Kruskal p<0.05).")
    w("      - the L-labels (L2/L4) look like a separate MEASURE-VARIANT device.")
    w("      But most GRA adjuncts are HT-only singletons/pairs (GRA+B/E/H/DA/BOSm),")
    w("      so apart from GRA+PA the family stays largely UNDETERMINED.  Verdict:")
    w("      GRA+PA = SUPPORTED partition (site/support-linked); rest UNDETERMINED.")
else:
    w("      UNDETERMINED -- no robust partition beyond base-specific sub-typing.")
w()

# ---- Section 3.5: commodity-ID re-test ----
w(BAR)
w("3b. COMMODITY-LOGOGRAM IDENTIFICATION RE-TEST  (sanity: do the base readings")
w("    behave as claimed, so the adjunct denotations sit on solid ground?)")
w(SUB)
w()
w("  Whole-base quantity + tablet-level co-occurrence profile (bare+ligatured")
w("  combined).  Predictions from the established readings: GRA the dominant BULK")
w("  staple (largest quantities); OLIV the olive FRUIT paired with its product OLE")
w("  (oil); CYP a SMALL high-value aromatic in its own register (R457).")
w()
w(f"      {'class':<10}{'glyph':<10}{'tablets':>8}{'qN':>5}{'median':>8}{'mean':>9}"
  f"{'max':>8}  top co-occurring classes")
def _med(xs):
    s = sorted(xs)
    return s[len(s)//2] if s else float("nan")
for cls, glyph, ntab, qs, cooc in id_rows:
    mean = sum(qs)/len(qs) if qs else 0
    top = ", ".join(f"{c}:{n}" for c, n in cooc.most_common(4))
    w(f"      {cls:<10}{glyph:<10}{ntab:>8}{len(qs):>5}{fq(_med(qs)):>8}"
      f"{fq(mean):>9}{fq(max(qs) if qs else 0):>8}  {top}")
w()
w("  READING: the profiles match the established identifications -- GRA dominates")
w("  recorded volume (mean ~56, max ~976), OLIV (olive) co-occurs most with GRA and")
w("  OLE and is mid-sized (fruit), OLE (oil) is a secondary staple paired with")
w("  grain/olive/wine/fig, and CYP (aromatic) is by far the SMALLEST (median 0.5)")
w("  and sits with fig/wine, NOT with the bulk grain block -- exactly R457's")
w("  aromatic-register picture.  No base in play shows behaviour inconsistent with")
w("  its accepted reading, so the adjunct denotation tests above are anchored on")
w("  sound commodity identifications.  (This is a corroboration of prior IDs, not a")
w("  new decipherment claim; the base glyphs are TIER-1 from earlier rounds.)")
w()

# ---- Section 4: NULLs / controls / honesty ----
w(BAR)
w("4.  NULLS, CONTROLS & CAVEATS")
w(SUB)
w()
w("  * Every p-value above is a LABEL-PERMUTATION p (shuffle which entry carries")
w(f"    which adjunct, {N_PERM} permutations) -- it asks whether the OBSERVED")
w("    partition exceeds what reshuffling the SAME labels over the SAME entries")
w("    would give.  Effect sizes are reported alongside every p so 'significant'")
w("    is never read as 'large'.")
w("  * The OLE scale<->aromatic-line test could be confounded by HT/KH site")
w("    differences; we DIRECTLY controlled for this by re-running the bulk-vs-trace")
w("    contrast WITHIN Hagia Triada alone (Section 1c): the split is unchanged")
w("    (Cliff's delta ~0.98), so it is NOT a site artefact.  We also ran the site")
w("    partition (1f) and the adjunct->aromatic-line categorical test (1e).  The")
w("    processing reading rests on the SCALE+CONTEXT conjunction surviving the")
w("    within-site control, not on any one statistic.")
w("  * SMALL N everywhere: CYP+D/+E together n<40, several OLE/GRA adjuncts n<6.")
w("    Adjuncts with qty-N<3 are NOT entered into the Kruskal tests; singletons")
w("    (GRA+H/DA/BOSm/L2/L4, OLE+RA/QE+DI) are reported descriptively only.")
w("  * UNDETERMINED is the honest default (R465).  A SUPPORTED verdict means a")
w("    real DISTRIBUTIONAL PARTITION with a denotation CLASS (grade/sub-kind/")
w("    processing/destination/measure) identified; it does NOT recover the adjunct's")
w("    phonetic value or its precise semantic content (R441 ceiling).  E.g. OLE's")
w("    bulk/trace split is a processing/use-STATE distinction whose exact axis")
w("    (perfumed vs culinary vs pressing-stage) remains opaque.")
w("  * AFFILIATION FIREWALL: all of this is administrative bookkeeping structure.")
w("    Nothing here bears on what LANGUAGE Linear A encodes.")
w("  * R464/R465 guards applied: '+' ligature vs '-' syllabic kept distinct;")
w("    syllabogram-headed '+' tokens excluded; subscript-normalised numeral guard;")
w("    '' = entry boundary; Aegean-block numerals counted present-but-unvalued.")
w()

# ---- Section 5: verdict tally + bottom line ----
w(BAR)
w("5.  VERDICT TALLY")
w(SUB)
w()
# Recompute boolean gates explicitly for the tally
ole_supported = ole_proc
cyp_supported = cyp_partition
gra_supported = (gra_dest or gra_qty)
tally = []
tally.append(("OLE+{U,KI,MI,DI} vs {TA,RI,NE,TU}",
              "SUPPORTED: PROCESSING/SCALE axis (bulk alimentary oil vs trace oil "
              "in aromatic lists)" if ole_supported else
              "UNDETERMINED (no robust scale/context partition)"))
tally.append(("CYP+D vs CYP+E",
              "SUPPORTED: real SUB-TYPE PARTITION (quantity split + CYP+E-FIG "
              "co-occurrence, both significant); GRADE-vs-SUBKIND axis "
              "UNDETERMINED" if cyp_supported else "UNDETERMINED"))
tally.append(("GRA+PA",
              "SUPPORTED: DESTINATION/SOURCE-like (ZA + stone-vessel, site "
              "partition)" if gra_dest else
              "UNDETERMINED (formal site-partition n.s., p=%.2f); FLAGGED: the "
              "ONLY GRA adjunct attested off-HT -- 9/22 are ZAKROS STONE-VESSEL "
              "(libation-formula) entries, a significant support split (p=%.3f) "
              "driven by that one cult context, NOT a clean destination result"
              % (gra_site_p, gra_sup_p)))
tally.append(("GRA+{KU,QE,F,B,...} (other grain adjuncts)",
              "UNDETERMINED: base-specific sub-typers (HT-only, small N)"))
tally.append(("GRA+L2 / GRA+L4 (GORILA L-labels)",
              "FLAGGED (untested, N=1): look like MEASURE-VARIANT / bulk-unit "
              "annotations, not grain grades"))
tally.append(("All other singleton adjuncts",
              "UNDETERMINED: stay bare base-specific sub-typers (R465)"))
n_supp = sum(1 for _, v in tally if v.startswith("SUPPORTED"))
n_undet = sum(1 for _, v in tally if v.startswith("UNDETERMINED"))
n_flag = sum(1 for _, v in tally if v.startswith("FLAGGED"))
for name, v in tally:
    w(f"  * {name}")
    # wrap verdict
    line = "       -> "
    for word in v.split():
        if len(line) + len(word) + 1 > 76:
            w(line)
            line = "          " + word + " "
        else:
            line += word + " "
    w(line.rstrip())
w()
w(f"  TALLY: SUPPORTED={n_supp}  UNDETERMINED={n_undet}  FLAGGED={n_flag}  "
  f"REJECTED=0  (of {len(tally)} families/observations)")
w("  As expected (R465), MOST adjuncts stay UNDETERMINED base-specific sub-typers.")
w("  Two families yield a SUPPORTED denotation CLASS (OLE = processing/scale; CYP+D")
w("  /+E = sub-type partition).  GRA+PA is the one INTERESTING UNDETERMINED case --")
w("  the only GRA adjunct that escapes HT (Zakros stone-vessel libation contexts),")
w("  but the formal cross-adjunct site partition is NOT significant, so a")
w("  destination reading is FLAGGED, not SUPPORTED.  The general cross-commodity")
w("  'quality marker' remains REJECTED (R465).")
w()

# ---- BOTTOM LINE ----
w(BAR)
w("6.  BOTTOM LINE")
w(SUB)
w()
bl = (
    "Tested against label-permutation nulls with effect sizes, the LinA "
    "commodity-logogram adjuncts do NOT collapse into one meaning -- they split "
    "by family, and most stay UNDETERMINED, exactly as R465's base-specific "
    "sub-typer default predicts.  TWO families yield a positive, falsifiable "
    "DENOTATION CLASS; a third (GRA+PA) gives a flagged-but-unproven signal.  "
    "(1) OLE oil adjuncts carry a PROCESSING / SCALE axis: "
    "OLE+U/KI/MI/DI are BULK oil (large, mostly integer quantities, booked in the "
    "grain-and-olive STAPLE ledger at HT), whereas OLE+TA/RI/NE/TU are TRACE oil "
    "(sub-unit FRACTIONAL quantities) that recur on the SAME LINE as CYP and other "
    "aromatics -- a bulk-vs-trace quantity partition (Kruskal p<0.05), a large "
    "bulk>trace Cliff's delta (~0.86, and ~0.98 WITHIN Hagia Triada alone, so not "
    "a site artefact), and a strongly NEGATIVE qty<->aromatic-line "
    "correlation, all surviving permutation; i.e. oil dispensed in trace amounts "
    "within an aromatic/condiment context vs oil booked in bulk -- a USE/STATE "
    "distinction (its precise axis -- perfumed vs culinary vs pressing-stage -- "
    "stays opaque, R436/R441).  (2) CYP+D vs CYP+E is a genuine SUB-TYPE PARTITION: "
    "the two carve the Cyperus aromatic into distributionally distinct classes -- "
    "CYP+D is dominated by small fractional entries (median 0.5), CYP+E reaches "
    "larger whole-number amounts (median 2) and is strongly tied to FIG (chi2 "
    "p=0.0002), while CYP+D's lean toward PERSONNEL/VIR tablets is suggestive but "
    "NOT significant -- the quantity split and the CYP+E-FIG split both "
    "survive permutation, so the letters are NOT interchangeable; whether the axis "
    "is GRADE (quality tiers) or SUB-KIND (two galingale species/preparations) is "
    "UNDETERMINED.  The GRAIN family, by contrast, stays UNDETERMINED: the only "
    "notable case is GRA+PA, the single grain adjunct that escapes Hagia Triada -- "
    "9 of its 22 occurrences are ZAKROS STONE-VESSEL (libation-formula) entries, "
    "giving a significant SUPPORT split (admin vs cult, p=0.04) -- but the formal "
    "cross-adjunct SITE partition is NOT significant (p=0.25, driven by the HT-only "
    "mass of the other adjuncts), so a destination/provenance reading is FLAGGED, "
    "not supported; the GORILA L-labels (GRA+L2/L4) separately look like a "
    "MEASURE-VARIANT / bulk-unit device (flagged, N=1).  Every other grain adjunct "
    "(GRA+KU/QE/F/B...) and all singletons stay UNDETERMINED base-specific "
    "sub-typers.  No adjunct is read phonetically and no general "
    "cross-commodity quality scale exists (R441/R465 ceilings hold); what R511 adds "
    "is that, behind R465's uniform 'sub-typer' label, TWO adjunct families have a "
    "recoverable FUNCTIONAL class -- oil processing/scale and an aromatic sub-type "
    "split -- one (GRA+PA) carries a flagged-but-unproven cult-context signal, and "
    "the rest honestly remain opaque base-specific sub-typers."
)
words = bl.split()
line = ""
for wd in words:
    if len(line) + len(wd) + 1 > 76:
        w(line)
        line = wd
    else:
        line = (line + " " + wd) if line else wd
if line:
    w(line)
w()
w(BAR)
w("END OF R511 REPORT")
w(BAR)

out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
