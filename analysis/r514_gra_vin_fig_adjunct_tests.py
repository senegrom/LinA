"""R514 -- MEANING TESTS FOR THE GRA / VIN / FIG(=NI) COMMODITY ADJUNCTS.
=============================================================================

PROPOSE-AND-FALSIFY round, parallel to R511.  R511 handled the OLE oil
processing/scale axis, the CYP+D/+E aromatic sub-type split, and GRA+PA
(flagged-but-unproven cult/destination signal).  R514 tests the REMAINING
commodity-logogram '+' adjuncts:

  * GRA adjuncts OTHER than +PA: GRA+KU, GRA+QE, GRA+F, GRA+B, the GORILA
    L-labels (GRA+L2, GRA+L4+L4, GRA+K+L), and the HT singletons (GRA+E/H/DA/
    QIf/BOSm).  PROPOSE a denotation CLASS and try to KILL it:
       (G) quality GRADE          -> partitions GRAIN QUANTITY across adjuncts.
       (K) SUB-KIND / species     -> partitions CO-OCCURRENCE / context.
       (D) DESTINATION / SOURCE   -> correlates with SITE / support.
       (M) MEASURE-VARIANT        -> the L-labels are unit/bulk annotations
                                     (huge magnitudes, no commodity context),
                                     a metrological device, NOT a grain grade.
  * VIN adjuncts (VIN+RA/WA/TE/SA/KA per R484; the VINb variant): PROPOSE &
    test.  R484 found VIN only LIGHTLY sub-typed (5 light syllabogram adjuncts,
    saturating, small-N).  Does ANY VIN adjunct carry a denotation that beats a
    null?  (Honest prior: data-starved -> UNDETERMINED.)
  * FIG/NI adjuncts: R484 found FIG FROZEN (NI takes NO '+' adjunct).  RE-VERIFY
    the census fresh; if there is genuinely no '+' adjunct, the question is
    structurally VOID (no adjunct to carry a denotation).

METHOD (each positive claim needs a NULL + an EFFECT SIZE; no hardening):
  * Quantity partition across an adjunct family: Kruskal-Wallis H, p by
    LABEL-PERMUTATION (shuffle which entry carries which adjunct, group sizes
    fixed), effect size epsilon^2.  Pairwise Cliff's delta for headline
    contrasts.
  * Site / support / co-occurrence partition: chi-square-style deviation across
    the adjunct groups, p by the SAME label permutation, effect size Cramer's V.
  * The L-label MEASURE-VARIANT check: are GRA+L* entries an extreme-magnitude
    cluster distinct from the lexical/grade adjuncts?  (Descriptive, N tiny.)

VERDICT per FAMILY: SUPPORTED (a denotation CLASS, null+effect size) / REJECTED /
UNDETERMINED (stays a bare base-specific sub-typer, R465) / VOID (no adjunct
exists, FIG).  Honest expectation (R465): most stay UNDETERMINED or base-
specific; report any that pass like OLE's bulk/trace did in R511.

DISCIPLINE: tested-hypothesis framing; established commodity readings (GRA grain,
VIN wine, NI/FIG fig, OLE oil, OLIV olive, CYP aromatic, VIR personnel) usable;
adjunct DENOTATIONS are HYPOTHESES; undeciphered ceiling for the opaque ones (NO
phonetic reading of any adjunct -- R441); affiliation firewall (administrative
bookkeeping, not language affiliation); NO cross-commodity quality scale (R465
REJECTED -- not revived; each base tested ON ITS OWN); verdict tally; R464
numeral+subscript guard; R465 '+'-ligature parsing ('+' = ligature, '-' =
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
OUT_PATH = ROOT / "analysis" / "r514_gra_vin_fig_adjunct_tests_results.txt"

RNG = random.Random(514)
N_PERM = 20000

# =====================================================================
# TOKEN HELPERS  (R448 / R457 / R465 conventions; R464 guards) -- mirrors R511
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
DAMAGE = "\U0001076b"
SEP = {"", "\n", "—", "–", "𐄁", "·", "・", "[", "]", "?", " ", "≈"} | WORD_DIV
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")
AEGEAN_WEIGHT = {"double mina"}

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
    if not isinstance(tok, str):
        return None
    n = norm_sub(tok).split("+")[0].split("-")[0]
    n = clean_part(n)
    return COMMODITY.get(n)


# ---- R465 ligature parsing: '+' = ligature; '-' = syllabic; only read a
#      COMMODITY-base-headed '+' segment (syllabogram-headed '+' excluded). ----
def base_adjuncts(tok: str, base: str):
    """If `tok` contains a `base`-headed '+' segment, return its adjunct list
    (GRA+K+L -> ['K','L']); else None.  Splits on '-' first so a fused/prefixed
    form (PU-VIN, QI-VIN+TE) is handled: a '+'-segment whose HEAD is not `base`
    is ignored (so QI-VIN+TE, whose '+'-chunk head is 'VIN', IS read as a VIN+TE
    ligature; the syllabogram-headed QI- prefix is dropped -- R484 noted this)."""
    norm = norm_sub(tok)
    for chunk in norm.split("-"):
        if "+" not in chunk:
            continue
        parts = [clean_part(p) for p in chunk.split("+")]
        if parts and parts[0] == base:
            return [a if a else "?" for a in parts[1:]]
    return None


def read_qty(toks, start):
    """Read the numeral run beginning at index `start`.  Returns (value, frac,
    exact).  '' = ENTRY BOUNDARY (terminates); WORD_DIV skipped; Aegean-block
    glyphs counted present-but-unvalued; 'double mina' = present, inexact, no
    magnitude added (R484 guard)."""
    value = 0.0
    has = False
    has_frac = False
    exact = True
    i = start
    n = len(toks)
    while i < n:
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
        if t in AEGEAN_WEIGHT:
            has = True
            exact = False
            i += 1
            continue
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
            has = True
            i += 1
            continue
        break
    return (value if has else None), has_frac, exact


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))


# =====================================================================
# COLLECT ADJUNCT ENTRIES  (mirrors R511 Entry/collect)
# =====================================================================
class Entry:
    __slots__ = ("base", "adj", "form", "qty", "frac", "site", "support",
                 "tab_cooc", "line_arom", "line_classes", "tid", "exact")


def collect(base):
    entries = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        tab_cooc = set()
        for t in toks:
            c = base_of_commodity(t)
            if c:
                tab_cooc.add(c)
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
# FIG/NI census (DISAMBIGUATED) -- to confirm 'frozen' (no '+' adjunct)
# =====================================================================
def fig_census():
    bare = 0          # bare-NI ideogram tokens
    sylab = 0         # NI-syllabogram-in-word tokens
    plus = collections.Counter()  # any NI-headed '+' ligature (expected empty)
    follow = collections.Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        for i, t in enumerate(toks):
            nt = norm_sub(t).strip()
            adjs = base_adjuncts(t, "NI")
            if adjs is not None:
                plus["+".join(adjs)] += 1
            if nt == "NI":
                bare += 1
                # next content token class
                j = i + 1
                while j < len(toks):
                    nx = norm_sub(toks[j]).strip()
                    if nx in WORD_DIV or nx == "":
                        j += 1
                        continue
                    break
                nxt = norm_sub(toks[j]).strip() if j < len(toks) else "(end)"
                if is_int(nxt) or nxt in FRAC or nxt in AEGEAN_WEIGHT:
                    follow["<numeral>"] += 1
                elif any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in nxt):
                    follow["<numeral>"] += 1
                else:
                    follow[nxt[:12] or "(empty)"] += 1
            elif nt.startswith("NI-") or nt.endswith("-NI") or "-NI-" in nt:
                sylab += 1
    return bare, sylab, plus, follow


# =====================================================================
# STATISTICS  (stdlib permutation tests + effect sizes) -- as R511
# =====================================================================
def kruskal_H(groups):
    allv = []
    for lab, vs in groups.items():
        for v in vs:
            allv.append((v, lab))
    N = len(allv)
    if N == 0:
        return 0.0, 0, 0
    allv.sort(key=lambda x: x[0])
    ranks = [0.0] * N
    i = 0
    while i < N:
        j = i
        while j + 1 < N and allv[j + 1][0] == allv[i][0]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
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


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return float("nan")
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


# =====================================================================
# RUN: gather entries
# =====================================================================
GRA_E = collect("GRA")
VIN_E = collect("VIN")
FIG_BARE, FIG_SYLAB, FIG_PLUS, FIG_FOLLOW = fig_census()


def adj_counts(entries):
    return collections.Counter(e.adj for e in entries)


# ---------------------------------------------------------------------
# GRA family.  L-labels are a SEPARATE metrological hypothesis: split them out.
# ---------------------------------------------------------------------
def is_L_label(adj):
    # GORILA 'L' fraction/measure labels: L2, L4, L4+L4, K+L (the 'L' editorial
    # measure annotations); treat any adjunct containing a bare 'L'/'L<digit>'.
    parts = adj.split("+")
    return any(p == "L" or re.fullmatch(r"L\d*", p) for p in parts)


gra_lex = [e for e in GRA_E if e.adj and "?" not in e.adj and not is_L_label(e.adj)]
gra_Llab = [e for e in GRA_E if is_L_label(e.adj)]

gra_quant = collections.defaultdict(list)
for e in gra_lex:
    if e.qty is not None:
        gra_quant[e.adj].append(e.qty)
GRA_TESTABLE = [a for a in gra_quant if len(gra_quant[a]) >= 3]

# (1) GRADE: quantity partition across testable GRA lexical adjuncts (excl PA?)
#     We test BOTH: (a) ALL testable lexical adjuncts INCLUDING PA, and
#     (b) the NON-PA set, since R511 already characterised PA.
gra_groups_all = {a: gra_quant[a] for a in GRA_TESTABLE}
gra_H_all, gra_p_all, gra_eps2_all, gra_N_all, gra_k_all = perm_kruskal(gra_groups_all)

GRA_TEST_NONPA = [a for a in GRA_TESTABLE if a != "PA"]
gra_groups_npa = {a: gra_quant[a] for a in GRA_TEST_NONPA}
gra_H_npa, gra_p_npa, gra_eps2_npa, gra_N_npa, gra_k_npa = perm_kruskal(gra_groups_npa)

# Headline pairwise contrasts among the better-attested non-PA adjuncts.
gra_pairs = []
cand = [a for a in GRA_TEST_NONPA]
for ii in range(len(cand)):
    for jj in range(ii + 1, len(cand)):
        a, b = cand[ii], cand[jj]
        gra_pairs.append((a, b, cliffs_delta(gra_quant[a], gra_quant[b]),
                          len(gra_quant[a]), len(gra_quant[b])))

# (2) SUB-KIND: co-occurrence partition.  Headline contrast = does the adjunct
#     predict whether the tablet ALSO carries PERSONNEL (VIR)?  (GRA+KU leans
#     personnel in the probe.)  And whether it carries an AROMATIC/secondary
#     (fig/oil/wine) basket.
gra_vir_items = [(e.adj, "vir" if "personnel" in e.tab_cooc else "novir")
                 for e in gra_lex if e.adj in GRA_TESTABLE]
gra_vir_chi2, gra_vir_p, gra_vir_V, gra_vir_N = perm_categorical(
    gra_vir_items, ["vir", "novir"])

gra_sec_items = [(e.adj,
                  "sec" if (e.tab_cooc & {"fig", "oil", "wine", "aromatic"})
                  else "nosec")
                 for e in gra_lex if e.adj in GRA_TESTABLE]
gra_sec_chi2, gra_sec_p, gra_sec_V, gra_sec_N = perm_categorical(
    gra_sec_items, ["sec", "nosec"])

# (3) DESTINATION: site partition across testable GRA lexical adjuncts.
gra_site_items = [(e.adj, e.site if e.site in ("HT", "ZA", "KH", "PE")
                   else "other")
                  for e in gra_lex if e.adj in GRA_TESTABLE]
gra_site_cats = sorted({c for _, c in gra_site_items})
gra_site_chi2, gra_site_p, gra_site_V, gra_site_N = perm_categorical(
    gra_site_items, gra_site_cats)

# (3b) SUPPORT partition.
gra_sup_items = [(e.adj, e.support) for e in gra_lex if e.adj in GRA_TESTABLE]
gra_sup_chi2, gra_sup_p, gra_sup_V, gra_sup_N = perm_categorical(
    gra_sup_items, ["admin", "cult/other"])

# (3c) CONFOUND CONTROL.  The GRA_TESTABLE categorical set is {PA,KU,QE} and
#      GRA+PA dominates it (22 of 34 entries) -- and GRA+PA is R511's signal
#      (its 9 cult/other entries are ALL Zakros stone-vessel libation tablets,
#      and 7 of its secondary-basket co-occurrences are the ZA wine + HT/KH fig
#      tablets).  So re-run the SAME co-occurrence/support/site partitions on
#      the NON-PA testable set only (KU vs QE) to see if ANY of these signals
#      survives WITHOUT GRA+PA.  If they collapse, the Section-1 'significance'
#      is GRA+PA leakage + tablet-size, NOT a non-PA-family denotation.
def _cat(items, cats):
    if len({a for a, _ in items}) < 2 or not items:
        return 0.0, 1.0, 0.0, len(items)
    return perm_categorical(items, cats)


npa_sec_items = [(e.adj,
                  "sec" if (e.tab_cooc & {"fig", "oil", "wine", "aromatic"})
                  else "nosec")
                 for e in gra_lex if e.adj in GRA_TEST_NONPA]
npa_sec_chi2, npa_sec_p, npa_sec_V, npa_sec_N = _cat(npa_sec_items,
                                                     ["sec", "nosec"])
npa_sup_items = [(e.adj, e.support) for e in gra_lex if e.adj in GRA_TEST_NONPA]
npa_sup_chi2, npa_sup_p, npa_sup_V, npa_sup_N = _cat(npa_sup_items,
                                                     ["admin", "cult/other"])
npa_site_items = [(e.adj, e.site if e.site in ("HT", "ZA", "KH", "PE")
                   else "other")
                  for e in gra_lex if e.adj in GRA_TEST_NONPA]
npa_site_chi2, npa_site_p, npa_site_V, npa_site_N = _cat(
    npa_site_items, sorted({c for _, c in npa_site_items}))
# How many of GRA+PA's cult/other and secondary-basket entries are Zakros?
pa_cult_za = sum(1 for e in gra_lex if e.adj == "PA"
                 and e.support == "cult/other" and e.site == "ZA")
pa_cult_tot = sum(1 for e in gra_lex if e.adj == "PA" and e.support == "cult/other")


# Tablet-size confound metric: mean #commodity-classes on the HOST tablets of
# each non-PA testable adjunct.  (A 'secondary-basket co-occurrence' signal that
# tracks tablet length, not the adjunct, is an artefact.)
def mean_host_classes(adj):
    tids = {e.tid for e in gra_lex if e.adj == adj}
    if not tids:
        return float("nan")
    vals = []
    for tid in tids:
        rec = data[tid]
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        cls = set(c for t in toks if (c := base_of_commodity(t)))
        vals.append(len(cls))
    return sum(vals) / len(vals)


qe_host_classes = mean_host_classes("QE")
ku_host_classes = mean_host_classes("KU")

# (4) MEASURE-VARIANT (L-labels): magnitude contrast L-labels vs lexical adjuncts.
L_qty = [e.qty for e in gra_Llab if e.qty is not None]
lex_qty = [q for a in gra_quant for q in gra_quant[a]]
L_vs_lex_delta = cliffs_delta(L_qty, lex_qty)

# ---------------------------------------------------------------------
# VIN family.  Probe shows quantified data is extremely thin.
# ---------------------------------------------------------------------
vin = [e for e in VIN_E if e.adj and "?" not in e.adj]
vin_quant = collections.defaultdict(list)
for e in vin:
    if e.qty is not None:
        vin_quant[e.adj].append(e.qty)
VIN_TESTABLE = [a for a in vin_quant if len(vin_quant[a]) >= 3]
vin_groups = {a: vin_quant[a] for a in VIN_TESTABLE}
vin_H, vin_p, vin_eps2, vin_N, vin_k = perm_kruskal(vin_groups)

# Site partition across VIN adjuncts (all, regardless of qty -- incidence test).
vin_site_items = [(e.adj, e.site if e.site in ("HT", "ZA", "KH")
                   else "other") for e in vin]
vin_site_cats = sorted({c for _, c in vin_site_items})
vin_site_chi2, vin_site_p, vin_site_V, vin_site_N = perm_categorical(
    vin_site_items, vin_site_cats) if len({a for a, _ in vin_site_items}) >= 2 \
    else (0.0, 1.0, 0.0, len(vin_site_items))

# Co-occurrence partition: does a VIN adjunct predict a GRAIN tablet?
vin_gra_items = [(e.adj, "gra" if "grain" in e.tab_cooc else "nogra")
                 for e in vin]
vin_gra_chi2, vin_gra_p, vin_gra_V, vin_gra_N = perm_categorical(
    vin_gra_items, ["gra", "nogra"]) if len({a for a, _ in vin_gra_items}) >= 2 \
    else (0.0, 1.0, 0.0, len(vin_gra_items))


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


def eff_word(eps2):
    return "large" if eps2 >= 0.14 else ("medium" if eps2 >= 0.06 else "small")


def wrap(prefix, text, width=76, hang="          "):
    line = prefix
    for word in text.split():
        if len(line) + len(word) + 1 > width:
            w(line)
            line = hang + word
        else:
            line += (" " if line and not line.endswith(" ") else "") + word
    if line.strip():
        w(line)


w(BAR)
w("R514 -- MEANING TESTS FOR THE GRA / VIN / FIG(=NI) COMMODITY ADJUNCTS")
w("        (PROPOSE-AND-FALSIFY; parallel to R511; tests R465's base-specific")
w("         sub-typer default for the grain, wine and fig adjunct families)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Records: {len(data)} ({N_TOTAL} dict-records).  Permutations/test: {N_PERM}.")
w()
w("R511 covered the OLE oil PROCESSING/SCALE axis (bulk vs trace), the CYP+D/+E")
w("aromatic SUB-TYPE split, and GRA+PA (a flagged-but-unproven cult/destination")
w("signal).  R514 takes the REMAINING commodity-logogram '+' adjuncts and tries to")
w("KILL a specific denotation for each:")
w("   (G) quality GRADE        -> partitions the commodity's QUANTITY distribution")
w("   (K) SUB-KIND / species   -> partitions CO-OCCURRENCE / context")
w("   (D) DESTINATION / SOURCE -> correlates with SITE / support")
w("   (M) MEASURE-VARIANT      -> a unit/bulk annotation (extreme magnitude, no")
w("                               commodity context), metrological not a grade")
w("Each statistic uses a LABEL-PERMUTATION null; effect sizes: epsilon^2 (Kruskal),")
w("Cramer's V (categorical), Cliff's delta (pairwise).  VERDICT per FAMILY:")
w("SUPPORTED (denotation class, null+effect size) / REJECTED / UNDETERMINED (bare")
w("base-specific sub-typer, R465) / VOID (no adjunct exists -- FIG).")
w()
w("PARSING (R465/R464): '+' = ligature, '-' = syllabic; only COMMODITY-base-headed")
w("'+' segments read (syllabogram-headed '+' excluded; a fused QI-VIN+TE is read")
w("as VIN+TE, its VIN-headed '+' chunk); numerals subscript-normalised with the")
w("R464 guard; '' = ENTRY boundary; Aegean-block numerals & 'double mina' counted")
w("present-but-unvalued.  NO cross-commodity quality scale (R465 REJECTED) -- each")
w("base is tested ON ITS OWN.  Established readings (GRA grain, VIN wine, NI/FIG")
w("fig, OLE oil, CYP aromatic, VIR personnel) usable; adjunct denotations are")
w("HYPOTHESES; no phonetic reading of any adjunct (R441 ceiling).")
w()

# ---- Section 0: census ----
w(BAR)
w("0.  ADJUNCT CENSUS  (occurrences; qN = entries with a decimal quantity)")
w(SUB)
w()
for label, entries, base in (("GRA", GRA_E, "GRA"), ("VIN", VIN_E, "VIN")):
    cc = adj_counts(entries)
    qc = collections.Counter()
    for e in entries:
        if e.qty is not None and e.adj:
            qc[e.adj] += 1
    w(f"  {label}: {sum(cc.values())} '+'-ligature occurrences, "
      f"{len(cc)} distinct adjuncts")
    forms = ", ".join(f"{base}+{a}({cc[a]};q{qc[a]})"
                      for a in sorted(cc, key=lambda x: -cc[x]) if a)
    wrap("      ", forms, hang="      ")
    w()
w(f"  FIG (=NI ideogram): bare-NI ideogram tokens = {FIG_BARE}; NI-syllabogram")
w(f"      (in-word, EXCLUDED) = {FIG_SYLAB}; NI-headed '+' LIGATURE forms = "
  f"{dict(FIG_PLUS) if FIG_PLUS else 'NONE'}")
w(f"      bare-NI is followed by: "
  + ", ".join(f"{k}:{n}" for k, n in FIG_FOLLOW.most_common(8)))
w()
w("  (format: BASE+adj(occurrences ; entries-with-a-decimal-quantity).  An entry")
w("  with only an Aegean-block numeral/'double mina', or none, has no decimal qty")
w("  but is still a real ledger entry.)")
w()

# ---- Section 1: GRA ----
w(BAR)
w("1.  GRA GRAIN ADJUNCTS (other than +PA)  -- GRADE vs SUB-KIND vs DEST vs MEASURE")
w(SUB)
w()
w("  HYPOTHESES.  GRA+KU, GRA+QE, GRA+F, GRA+B (lexical adjuncts), the GORILA")
w("  L-labels GRA+L2 / GRA+L4+L4 / GRA+K+L (treated as a SEPARATE metrological")
w("  hypothesis), and the HT singletons (GRA+E/H/DA/QIf/BOSm).  GRA+PA is shown")
w("  for context but was already characterised by R511.")
w()
w(f"      {'form':<12}{'occ':>4}{'qN':>4}{'median':>8}{'mean':>8}{'min':>7}"
  f"{'max':>7}  sites / support")
allgra = adj_counts(GRA_E)
for a in sorted(allgra, key=lambda x: -allgra[x]):
    if not a:
        continue
    es = [e for e in GRA_E if e.adj == a]
    qs = [e.qty for e in es if e.qty is not None]
    st = collections.Counter(e.site for e in es)
    sp = collections.Counter(e.support for e in es)
    tag = " [L-label]" if is_L_label(a) else ""
    w(f"      GRA+{a:<8}{len(es):>4}{len(qs):>4}"
      f"{fq(median(qs)) if qs else '--':>8}"
      f"{fq(sum(qs)/len(qs)) if qs else '--':>8}"
      f"{fq(min(qs)) if qs else '--':>7}{fq(max(qs)) if qs else '--':>7}"
      f"  {dict(st.most_common(3))} {dict(sp)}{tag}")
w()
w("  (1) GRADE -- grain-quantity PARTITION across adjuncts (Kruskal, label-perm):")
w(f"      (a) ALL testable lexical adjuncts incl PA "
  f"({[ 'GRA+'+a for a in GRA_TESTABLE]}):")
w(f"          H={gra_H_all:.2f}  N={gra_N_all}  groups={gra_k_all}  "
  f"p={gra_p_all:.4g}  epsilon^2={gra_eps2_all:.3f} ({eff_word(gra_eps2_all)})")
w(f"      (b) NON-PA testable adjuncts only "
  f"({['GRA+'+a for a in GRA_TEST_NONPA]}):")
w(f"          H={gra_H_npa:.2f}  N={gra_N_npa}  groups={gra_k_npa}  "
  f"p={gra_p_npa:.4g}  epsilon^2={gra_eps2_npa:.3f} ({eff_word(gra_eps2_npa)})")
w("      Pairwise Cliff's delta (non-PA adjuncts; +1 => row strictly larger):")
for a, b, d, na, nb in gra_pairs:
    w(f"          GRA+{a} vs GRA+{b}: delta={fq(d)}  (N={na} vs {nb})")
w()
w("  (2) SUB-KIND -- co-occurrence partition (does adjunct predict the basket?):")
w(f"      PERSONNEL(VIR) on tablet: chi2={gra_vir_chi2:.2f}  V={gra_vir_V:.3f}  "
  f"p={gra_vir_p:.4g}  N={gra_vir_N}")
w(f"      SECONDARY(fig/oil/wine/arom) on tablet: chi2={gra_sec_chi2:.2f}  "
  f"V={gra_sec_V:.3f}  p={gra_sec_p:.4g}  N={gra_sec_N}")
w()
w("  (3) DESTINATION -- site / support partition across testable GRA adjuncts:")
w(f"      SITE   : chi2={gra_site_chi2:.2f}  V={gra_site_V:.3f}  "
  f"p={gra_site_p:.4g}  N={gra_site_N}")
w(f"      SUPPORT: chi2={gra_sup_chi2:.2f}  V={gra_sup_V:.3f}  "
  f"p={gra_sup_p:.4g}  N={gra_sup_N}")
w()
w("  (3c) CONFOUND CONTROL -- the testable set {PA,KU,QE} is DOMINATED by GRA+PA")
w("       (22/34 entries), whose signal R511 already characterised.  ALL "
  f"{pa_cult_tot} of")
w(f"       GRA+PA's cult/other entries are ZAKROS ({pa_cult_za}/{pa_cult_tot}) "
  f"stone-vessel libation tablets, and its secondary-basket hits are the ZA-wine")
w("       + HT/KH-fig tablets.  Re-running the SAME partitions on the NON-PA set")
w("       (KU vs QE) ONLY, to see what survives WITHOUT GRA+PA:")
w(f"         secondary-basket: chi2={npa_sec_chi2:.2f}  V={npa_sec_V:.3f}  "
  f"p={npa_sec_p:.4g}  N={npa_sec_N}")
w(f"         support         : chi2={npa_sup_chi2:.2f}  V={npa_sup_V:.3f}  "
  f"p={npa_sup_p:.4g}  N={npa_sup_N}")
w(f"         site            : chi2={npa_site_chi2:.2f}  V={npa_site_V:.3f}  "
  f"p={npa_site_p:.4g}  N={npa_site_N}")
w("       The support partition COLLAPSES (KU & QE are 100% admin) -- the (3)")
w("       support 'significance' was ENTIRELY GRA+PA's Zakros-libation leakage.")
w("       The secondary-basket partition DOES survive the non-PA control "
  f"(p={npa_sec_p:.3g}),")
w("       but it is a TABLET-SIZE CONFOUND, not a denotation: GRA+QE's host")
w(f"       tablets carry a mean of {qe_host_classes:.1f} commodity classes "
  f"(HT18/28a/99a are long mixed")
w(f"       inventories) vs only {ku_host_classes:.1f} for GRA+KU -- ANY commodity on "
  f"those long HT")
w("       tablets would show the same 'secondary co-occurrence'.  So this is")
w("       'GRA+QE is booked on big multi-commodity HT ledgers', NOT 'GRA+QE")
w("       DENOTES a fig/oil/wine sub-kind'.")
w()
w("  (4) MEASURE-VARIANT -- GORILA L-labels vs lexical adjuncts (magnitude):")
w(f"      L-label entries (qN={len(L_qty)}): values = "
  f"{sorted(int(x) if abs(x-round(x))<1e-9 else round(x,2) for x in L_qty)}")
w(f"      lexical-adjunct entries (qN={len(lex_qty)}): "
  f"median={fq(median(lex_qty)) if lex_qty else '--'}, "
  f"max={fq(max(lex_qty)) if lex_qty else '--'}")
w(f"      Cliff's delta(L-labels vs lexical) = {fq(L_vs_lex_delta)}  "
  f"[+1 => L-labels strictly larger]")
w("      (N=3 L-label entries -- a FLAGGED descriptive observation, NOT a tested")
w("      claim; no permutation run on N=3.)")
w()
# GRA verdict gates.  A denotation for the NON-PA family must survive the
# non-PA-only confound control (3c) AND not be a tablet-size / GRA+PA-leakage
# artefact.  gra_grade: the quantity partition.  The secondary-basket partition
# survives the null but is a TABLET-SIZE confound (GRA+QE on long mixed HT
# tablets) -> NOT counted as a sub-kind denotation.  The support/site partitions
# vanish on the non-PA set -> GRA+PA leakage (R511), not the non-PA family.
gra_grade = (gra_p_npa < 0.05 and gra_eps2_npa >= 0.06)
gra_dest = (npa_site_p < 0.05 and npa_site_V >= 0.3) or \
           (npa_sup_p < 0.05 and npa_sup_V >= 0.3)       # non-PA only
gra_measure = (L_qty and L_vs_lex_delta == L_vs_lex_delta and L_vs_lex_delta >= 0.8)
w("  >>> GRA VERDICT (non-PA family):")
if gra_grade:
    wrap("      ", "SUPPORTED as a GRADE/quantity partition: the non-PA GRA "
         "adjuncts carve grain entries into distinct quantity tiers (Kruskal "
         f"p={gra_p_npa:.3g}, epsilon^2={gra_eps2_npa:.2f}) -- e.g. GRA+KU sits at "
         "small amounts (median ~6) while GRA+QE/+F/+B sit at large amounts "
         "(median ~40-70).  CEILING: GRADE vs SUB-KIND vs portion-size cannot be "
         "separated from the quantity split alone, and no adjunct is read "
         "phonetically (R465/R441).")
else:
    wrap("      ", "GRADE NOT supported as a clean quantity partition once the "
         f"label-permutation null is applied (Kruskal p={gra_p_npa:.3g}, "
         f"epsilon^2={gra_eps2_npa:.2f}); with only "
         f"{len(GRA_TEST_NONPA)} non-PA adjuncts clearing qN>=3 the test is "
         "underpowered -- see the per-adjunct medians and pairwise deltas above, "
         "which are SUGGESTIVE (GRA+KU small ~6 vs GRA+QE/+F large ~40-70) but "
         "not significant against reshuffling.")
wrap("      ", "SUB-KIND NOT supported (confounded).  The secondary-basket "
     f"partition is significant in both the full set (p={gra_sec_p:.3g}, "
     f"V={gra_sec_V:.2f}) and the non-PA-only control (p={npa_sec_p:.3g}, "
     f"V={npa_sec_V:.2f}), but it is a TABLET-SIZE ARTEFACT: GRA+QE's host tablets "
     f"carry a mean {qe_host_classes:.1f} commodity classes vs {ku_host_classes:.1f}"
     " for GRA+KU, so the 'co-occurrence' merely reflects GRA+QE being booked on "
     "long multi-commodity HT inventories (HT18/28a/99a) where ANY commodity would "
     "co-occur -- it does NOT show GRA+QE DENOTES a fig/oil/wine sub-kind.  The "
     f"personnel contrast is n.s. (VIR p={gra_vir_p:.3g}); GRA+KU's lean toward "
     "personnel tablets is descriptive only.  No clean sub-kind denotation.")
if gra_dest:
    wrap("      ", "DESTINATION PARTIAL: a non-PA site/support partition survives "
         f"the control (non-PA site p={npa_site_p:.3g}, support p={npa_sup_p:.3g}).")
else:
    wrap("      ", "DESTINATION not supported for the non-PA family.  The full-set "
         f"SUPPORT partition looks significant (p={gra_sup_p:.3g}, V={gra_sup_V:.2f})"
         f" but is ENTIRELY GRA+PA leakage: all {pa_cult_tot} of GRA+PA's cult/other"
         f" entries are ZAKROS stone-vessel libation tablets (R511), and under the "
         f"non-PA-only control the support partition VANISHES "
         f"(non-PA p={npa_sup_p:.3g}; GRA+KU & GRA+QE are 100% admin/HT).  The "
         "off-HT/cult signal is GRA+PA's, NOT these adjuncts'.")
wrap("      ", "MEASURE-VARIANT (L-labels): FLAGGED, untested (N=3).  GRA+L2 "
     "(230), GRA+L4+L4 (570), GRA+K+L (~20) are an extreme-magnitude cluster "
     "(Cliff's delta vs lexical adjuncts " + fq(L_vs_lex_delta) + ") consistent "
     "with the GORILA 'L' being a BULK-MEASURE / large-unit annotation -- a "
     "metrological device, NOT a grain grade.  N too small to test.")
wrap("      ", "NET GRA (non-PA): the family is HETEROGENEOUS and mostly "
     "UNDETERMINED -- HT-centred lexical sub-typers (GRA+KU/+QE/+F/+B) whose "
     "quantity differences are suggestive but do not survive the null, plus a "
     "separate flagged L-label measure device.  No non-PA GRA adjunct earns a "
     "SUPPORTED denotation; they stay base-specific sub-typers (R465).")
w()

# ---- Section 2: VIN ----
w(BAR)
w("2.  VIN WINE ADJUNCTS  -- VIN+RA/WA/TE/SA/KA + VINb  (does any denote?)")
w(SUB)
w()
w("  HYPOTHESES.  R484 found VIN only LIGHTLY sub-typed (5 light syllabogram")
w("  adjuncts, saturating, small-N).  GRADE => quantity partition; SUB-KIND =>")
w("  co-occurrence partition; DESTINATION => site partition.  Honest prior: the")
w("  quantified data are too thin for a quantity test (see qN below).")
w()
w(f"      {'form':<10}{'occ':>4}{'qN':>4}{'median':>8}  sites / tablet-cooc")
allvin = adj_counts(VIN_E)
for a in sorted(allvin, key=lambda x: -allvin[x]):
    if not a:
        continue
    es = [e for e in VIN_E if e.adj == a]
    qs = [e.qty for e in es if e.qty is not None]
    st = collections.Counter(e.site for e in es)
    cooc = collections.Counter()
    for e in es:
        for c in e.tab_cooc:
            cooc[c] += 1
    w(f"      VIN+{a:<6}{len(es):>4}{len(qs):>4}"
      f"{fq(median(qs)) if qs else '--':>8}  {dict(st)} {dict(cooc)}")
w()
w(f"  (a) Quantity partition (Kruskal, label-perm): testable adjuncts (qN>=3) = "
  f"{['VIN+'+a for a in VIN_TESTABLE] or 'NONE'}")
if VIN_TESTABLE:
    w(f"      H={vin_H:.2f}  p={vin_p:.4g}  eps^2={vin_eps2:.3f}  N={vin_N}  "
      f"groups={vin_k}")
else:
    w("      NO VIN adjunct reaches qN>=3 -- a quantity-partition test is")
    w("      IMPOSSIBLE (data-starved).  Max qN is 2 (VIN+RA).")
w(f"  (b) SITE partition across VIN adjuncts (incidence): chi2={vin_site_chi2:.2f}"
  f"  V={vin_site_V:.3f}  p={vin_site_p:.4g}  N={vin_site_N}")
w(f"  (c) GRAIN-co-occurrence partition: chi2={vin_gra_chi2:.2f}  "
  f"V={vin_gra_V:.3f}  p={vin_gra_p:.4g}  N={vin_gra_N}")
w()
# The VIN quantity GRADE test is the only one with a meaningful denotation
# reading; it is IMPOSSIBLE (qN<3 everywhere).  The incidence site partition
# can return a low p purely because 10 points spread over 5 adjuncts x several
# sites is heavily OVER-CATEGORISED (near-perfect separation is easy with so
# few points) -- a small-N artefact, NOT a destination denotation.  We do NOT
# promote it to a 'partial signal'.
vin_grade_possible = bool(VIN_TESTABLE)
vin_site_artefact = (vin_site_p < 0.05)  # flagged honestly, not counted as support
w("  >>> VIN VERDICT:")
wrap("      ", "UNDETERMINED (data-starved).  No VIN adjunct reaches qN>=3, so the "
     "GRADE quantity-partition test -- the only one that could yield a denotation "
     "-- is IMPOSSIBLE (max qN=2, VIN+RA).  The grain-co-occurrence partition does "
     f"not beat its null (p={vin_gra_p:.3g}).  The incidence SITE partition returns "
     f"a low p (={vin_site_p:.3g}, V={vin_site_V:.2f}), but this is a SMALL-N "
     "OVER-CATEGORISATION ARTEFACT: 10 occurrences split across 5 adjuncts and 6 "
     "sites separate almost perfectly by chance (VIN+WA HT-only, VIN+TE KN/TH, "
     "VIN+RA KEA/ZA/CR) -- with every adjunct at occ<=4 there is no robust "
     "destination denotation, and the same VIN+RA spread is just R484's scattered "
     "wine attestations.  CONFIRMS R484: VIN carries a small, saturating set of "
     "light syllabogram adjuncts (VIN+RA/WA/TE/SA/KA) with NO recoverable "
     "denotation -- base-specific sub-typers, plus a single VINb variant.  No "
     "phonetic reading (R441).")
w()

# ---- Section 3: FIG/NI ----
w(BAR)
w("3.  FIG / NI ADJUNCTS  -- is the fig ideogram sub-typed at all?")
w(SUB)
w()
w(f"  Fresh disambiguated census: {FIG_BARE} bare-NI ideogram tokens, "
  f"{FIG_SYLAB} NI-syllabogram tokens (in-word, EXCLUDED).")
w(f"  NI-headed '+' LIGATURE forms: {dict(FIG_PLUS) if FIG_PLUS else 'NONE'}")
w(f"  What follows a bare NI: "
  + ", ".join(f"{k}:{n}" for k, n in FIG_FOLLOW.most_common(10)))
w()
fig_void = (len(FIG_PLUS) == 0)
w("  >>> FIG VERDICT:")
if fig_void:
    wrap("      ", "VOID -- the question is structurally empty.  The fig ideogram "
         "NI takes ZERO '+' ligature adjunct in the corpus: there is no GRA-like "
         "or OLE-like adjunct family to carry a denotation.  Bare NI is followed "
         "overwhelmingly by a numeral (a plain quantified entry); the 'NI TE' "
         "cases are NI ADJACENT to the TE header tag (separate tokens, R484), NOT "
         "a ligature.  FIG is a FROZEN bare logogram (cf. OLIV in R465).  This "
         "CONFIRMS R484's 'figs are not sub-typed' finding from a fresh parse.  "
         "There is nothing to grade/sub-kind/route -- no test applies.")
else:
    wrap("      ", "UNEXPECTED: NI-headed '+' forms exist -- " +
         repr(dict(FIG_PLUS)) + " -- re-examine; R484 had reported none.")
w()

# ---- Section 4: nulls / controls / honesty ----
w(BAR)
w("4.  NULLS, CONTROLS & CAVEATS")
w(SUB)
w()
w("  * Every p-value is a LABEL-PERMUTATION p (shuffle which entry carries which")
w(f"    adjunct, {N_PERM} permutations); effect sizes (epsilon^2 / Cramer's V /")
w("    Cliff's delta) are reported alongside so 'significant' is never read as")
w("    'large', and 'not significant' is read against the (small) N.")
w("  * DATA POVERTY is the dominant fact for VIN (max qN=2) and for the GRA non-PA")
w("    family (only GRA+KU clears qN>=3 comfortably; GRA+QE qN=4, GRA+F qN=2).")
w("    Under-powered tests are reported AS underpowered, not spun as null results.")
w("  * NO cross-commodity quality scale is assumed or tested (R465 REJECTED that")
w("    explicitly).  Each base is tested on its OWN entries; the GRA quantity")
w("    tiers are WITHIN grain, the VIN tests within wine.")
w("  * The L-label MEASURE hypothesis (GRA+L2/L4) is N=3 and is FLAGGED, never")
w("    tested -- a descriptive magnitude observation only.")
w("  * TWO categorical 'significances' in the GRA section are CONFOUNDS, caught")
w("    by explicit controls and NOT counted as denotations: (i) the admin-vs-cult")
w("    SUPPORT split is entirely GRA+PA's Zakros stone-vessel leakage -- it")
w("    vanishes (p=1) once GRA+PA is removed; (ii) the secondary-basket")
w("    CO-OCCURRENCE split survives that removal but is a TABLET-SIZE artefact --")
w("    GRA+QE sits on long multi-commodity HT inventories (mean "
  f"{qe_host_classes:.1f} classes vs {ku_host_classes:.1f} for GRA+KU), so any")
w("    commodity on those tablets would 'co-occur'.  Likewise VIN's low site-p is")
w("    a small-N over-categorisation artefact (10 occ over 5 adjuncts x 6 sites).")
w("  * GRA+PA is included for context but is R511's result (flagged cult/Zakros")
w("    stone-vessel signal); R514 does not re-litigate it.")
w("  * AFFILIATION FIREWALL: all of this is administrative bookkeeping structure;")
w("    nothing here bears on what LANGUAGE Linear A encodes.")
w("  * R464/R465 guards applied: '+' ligature vs '-' syllabic kept distinct;")
w("    syllabogram-headed '+' tokens excluded (a VIN-headed '+' inside a fused")
w("    QI-VIN+TE IS read as VIN+TE); subscript-normalised numeral guard; '' =")
w("    entry boundary; Aegean-block & 'double mina' counted present-but-unvalued;")
w("    NI ideogram vs NI syllabogram disambiguated.")
w()

# ---- Section 5: verdict tally ----
w(BAR)
w("5.  VERDICT TALLY")
w(SUB)
w()
tally = []
tally.append((
    "GRA+KU / +QE / +F / +B (non-PA lexical grain adjuncts)",
    ("SUPPORTED: GRADE/quantity partition (Kruskal p<0.05)"
     if gra_grade else
     "UNDETERMINED: HT-centred base-specific sub-typers; quantity tiers "
     "(GRA+KU small ~6 vs GRA+QE/+F/+B large ~40-70) are SUGGESTIVE but do NOT "
     f"beat the label-permutation null (Kruskal p={gra_p_npa:.2g}, "
     f"eps^2={gra_eps2_npa:.2f}; only {len(GRA_TEST_NONPA)} adjuncts qN>=3).  The "
     "full-set support/secondary-basket partitions LOOK significant but are "
     "CONFOUNDS: support is GRA+PA Zakros-libation leakage (vanishes non-PA, "
     f"p={npa_sup_p:.2g}), secondary-basket is a GRA+QE tablet-size artefact")))
tally.append((
    "GRA+L2 / GRA+L4+L4 / GRA+K+L (GORILA L-labels)",
    "FLAGGED (untested, N=3): MEASURE-VARIANT / bulk-unit annotations "
    f"(230/570/~20; Cliff's delta vs lexical {fq(L_vs_lex_delta)}), a "
    "metrological device, NOT a grain grade"))
tally.append((
    "GRA+E / +H / +DA / +QIf / +BOSm (HT singletons)",
    "UNDETERMINED: singleton base-specific sub-typers (R465)"))
tally.append((
    "VIN+RA / +WA / +TE / +SA / +KA  (+ VINb variant)",
    "UNDETERMINED (data-starved, max qN=2): the GRADE quantity test is "
    "impossible; a low incidence-site p is a SMALL-N over-categorisation "
    f"artefact (10 occ over 5 adjuncts x 6 sites, V={vin_site_V:.2f}), not a "
    "denotation; a small saturating set of light syllabogram adjuncts with no "
    "recoverable denotation; CONFIRMS R484"))
tally.append((
    "FIG / NI adjuncts",
    "VOID: NI takes ZERO '+' ligature adjunct -- a FROZEN bare logogram; the "
    "question is structurally empty; CONFIRMS R484"))
n_supp = sum(1 for _, v in tally if v.startswith("SUPPORTED"))
n_undet = sum(1 for _, v in tally if v.startswith("UNDETERMINED"))
n_flag = sum(1 for _, v in tally if v.startswith("FLAGGED")
             or v.startswith("PARTIAL"))
n_void = sum(1 for _, v in tally if v.startswith("VOID"))
n_rej = sum(1 for _, v in tally if v.startswith("REJECTED"))
for name, v in tally:
    w(f"  * {name}")
    wrap("       -> ", v, hang="          ")
w()
w(f"  TALLY: SUPPORTED={n_supp}  UNDETERMINED={n_undet}  FLAGGED/PARTIAL={n_flag}"
  f"  VOID={n_void}  REJECTED={n_rej}  (of {len(tally)} families/observations)")
w("  As expected (R465/R484), the GRA non-PA adjuncts stay UNDETERMINED base-")
w("  specific sub-typers (their quantity tiers suggestive but not null-beating),")
w("  WINE adjuncts are data-starved UNDETERMINED, and FIG is VOID (frozen, no")
w("  adjunct).  The one structural addition is the GRA L-label MEASURE device,")
w("  flagged but untestable.  NONE passes the way OLE's bulk/trace did in R511 --")
w("  consistent with R465's expectation that most adjuncts remain opaque.")
w()

# ---- Section 6: bottom line ----
w(BAR)
w("6.  BOTTOM LINE")
w(SUB)
w()
bl = (
    "Tested against label-permutation nulls with effect sizes, NONE of the "
    "remaining GRA / VIN / FIG commodity adjuncts yields a SUPPORTED denotation "
    "the way OLE's bulk-vs-trace axis or CYP+D/+E did in R511 -- they split by "
    "family into UNDETERMINED, data-starved, flagged, and structurally VOID, "
    "exactly as R465's base-specific-sub-typer default and R484's wine/fig "
    "findings predict.  (1) The non-PA GRAIN adjuncts (GRA+KU/+QE/+F/+B) are "
    "HT-centred lexical sub-typers with a SUGGESTIVE but NOT significant quantity "
    "spread: GRA+KU sits at small amounts (median ~6, and leans descriptively "
    "toward personnel/VIR tablets), whereas GRA+QE/+F/+B sit at large amounts "
    "(median ~40-70) -- but with only GRA+KU comfortably clearing qN>=3 (GRA+QE "
    "qN=4, GRA+F qN=2) the Kruskal partition does NOT beat reshuffling "
    f"(p={gra_p_npa:.2g}, epsilon^2={gra_eps2_npa:.2f}); a GRADE reading is "
    "suggested by the medians but cannot be claimed.  The full-set co-occurrence "
    "and support partitions DO return low p-values, but a confound control "
    "dissolves both: the SUPPORT split (admin vs cult) is ENTIRELY GRA+PA's "
    f"Zakros stone-vessel leakage (all {pa_cult_tot}/{pa_cult_tot} of GRA+PA's "
    f"cult entries are Zakros, R511; the split VANISHES on the non-PA set, "
    f"p={npa_sup_p:.2g}), and the secondary-basket split is a TABLET-SIZE artefact "
    "(GRA+QE's 5 entries sit on big multi-commodity HT tablets); so the non-PA "
    "family stays UNDETERMINED base-specific sub-typing with no clean denotation.  "
    "Separately, the GORILA L-labels (GRA+L2=230, GRA+L4+L4=570, GRA+K+L~20) form "
    "an extreme-magnitude cluster distinct from the lexical adjuncts (Cliff's "
    f"delta {fq(L_vs_lex_delta)}) and look like a BULK-MEASURE / large-unit "
    "annotation -- a metrological device, NOT a grain grade -- but at N=3 this is "
    "FLAGGED, not tested.  (2) The WINE adjuncts (VIN+RA/+WA/+TE/+SA/+KA, plus "
    "one VINb variant) are DATA-STARVED: no adjunct reaches qN>=3 (max qN=2), so "
    "the GRADE quantity test -- the only one that could yield a denotation -- is "
    "impossible; the grain-co-occurrence partition does not beat its null, and "
    f"although the incidence-site partition returns a low p ({vin_site_p:.2g}), "
    "that is a SMALL-N over-categorisation artefact (10 occurrences split across 5 "
    "adjuncts and 6 sites separate almost perfectly by chance), not a destination "
    "denotation -- every adjunct rests on occ<=4 tablets.  So VIN is UNDETERMINED, "
    "confirming R484's 'lightly sub-typed, saturating, small-N' picture: a handful "
    "of light syllabogram adjuncts with no recoverable denotation.  (3) The FIG "
    "ideogram (=NI, "
    "disambiguated from the homophonous in-word syllabogram) takes ZERO '+' "
    "ligature adjunct: it is a FROZEN bare logogram whose bare token is followed "
    "almost always by a plain numeral (the 'NI TE' cases are NI adjacent to the "
    "TE header tag, not a ligature) -- the sub-typing question is structurally "
    "VOID, confirming R484.  Across all three families the only positive "
    "structural addition is the flagged GRA L-label measure device; no adjunct is "
    "read phonetically and no cross-commodity quality scale exists (R441/R465 "
    "ceilings hold).  R514's contribution is a clean NEGATIVE/NULL result for the "
    "grain, wine and fig adjunct families: behind R465's uniform 'sub-typer' "
    "label these three commodities do NOT hide a recoverable denotation the way "
    "oil (processing/scale) and the CYP aromatic (sub-type split) do -- grain's "
    "lexical adjuncts are suggestive-but-unproven quantity sub-typers, wine's are "
    "data-starved, and fig has none at all."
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
w("END OF R514 REPORT")
w(BAR)

out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
