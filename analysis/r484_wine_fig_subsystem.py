"""R484 -- THE LINEAR A VIN (WINE) + FIG (FIGS) SECONDARY-STAPLES SUBSYSTEM
=============================================================================

GOAL
----
Complete the commodity-subsystem coverage.  Prior rounds consolidated grain GRA
(R445; ~5,056 recorded units, the bulk staple), oil OLE/OLIV (R448; ~735/331
units, the secondary staple), the CYP/aromatic specialty register (R457; ~153
units, small/high-value/Khania-centred), livestock (R479; smallest, 1.6%) and
textile (R480; NULL).  R470's commodity-basket network left TWO un-dedicated
edibles bridging the staple core and the aromatic core: VIN (wine) -- the MOST
promiscuous after FIG -- and FIG (figs).  R484 gives wine + figs the same
dedicated census GRA/OLE/CYP received.

ENCODING (VERIFIED against raw transliteratedWords by _probe_r484_encoding.py
and _probe_r484_ni_disambig.py -- NOT inherited):
  * WINE = the logogram 'VIN' (LinB *131 wine).  Variant 'VINb' occurs ONCE
    (VINb+WI on KH5; LinB *131b, a wine sub-ideogram).  '+' adjuncts seen:
    VIN+RA(4), VIN+WA(2), VIN+SA(1), VIN+TE(1), VIN+KA(1); prefixed/fused forms
    PU-VIN, SA-VIN, ME-VIN, VIN-SU, VIN-MI, VIN-VIN, QI-VIN+TE, *806-VIN,
    *412-VS-VIN, VIR+KA-VIN.  (R465 found VIN: ligN=10, bareN=53, 5 light
    syllabogram adjuncts, "saturating"/borderline, base-specific.)
  * FIGS = the logogram 'NI' (LinB *30 = NI = fig/figs; the Aegean fig
    ideogram is transliterated by its NI sound-value, NOT 'FIC'/'FIG').
    >>> CRITICAL: there is ZERO 'FIC'/'FIG' token in the corpus.  'NI' is
    POLYSEMOUS: it is the FIG IDEOGRAM when it stands as a BARE 'NI' token
    followed by a quantity (NI 15, NI 2 1/2, NI<NI repeated), but it is ALSO
    the AB-SYLLABOGRAM 'ni' inside words (KU-NI-SU, PA3-NI-NA, NI-RA, NI-PI).
    Probe counts: bare NI -> 55 NI+numeral + 1 NI+NI = 56 quantified fig
    entries across 47 records, +3 NI+TE & +7 NI+damage header/unquantified;
    58 NI-inside-word syllabogram occurrences (EXCLUDED from the fig census).
    The census rule: FIG ideogram = a token whose normalised form is exactly
    'NI' (no '-' inside).  We separately report the quantified subset
    (NI + numeral run).  This is an explicit R464-class disambiguation guard.
  * 'TE' is NOT a commodity: it is a recurring HEADER TAG (LinB *04 TE) that
    follows VIN/NI in heading lines (VIN | TE, NI | TE) and precedes VIN/GRA;
    it appears in 58 records.  Treated DESCRIPTIVELY as a co-occurring header
    marker, never as a quantity (guards a VIN/NI-TE conflation).

WHAT R484 DOES
  1. CENSUS VIN and FIG(=NI): every attestation, host doc, site, support,
     quantity, ligatures/sub-types, co-occurring commodities/PNs/TE/totals.
  2. SCALE: total recorded VIN and FIG vs GRA/OLE/OLIV/CYP on the SAME loader
     (fair comparison).  Where do wine and figs sit in the economy?
  3. STRUCTURE: sub-type adjuncts re-VERIFIED against R465 (not inherited);
     HT-bulk vs spread; basket affinity (R470 hypergeometric framing reused on
     the VIN & FIG rows only, both universes); staple-vs-specialty patterning.
  4. FUNCTION: production/inventory vs contribution vs ration -- co-occurrence
     with the chancery operators (R477: KU-RO/PO-TO-KU-RO/KI-RO/SA-RA2) and the
     entry template (R478: PN-COM-NUM); header (TE) vs body role.
  5. BASELINE / NULL for every "wine concentrates at X" / "FIG is sub-typed"
     claim (binomial-vs-corpus-share concentration test; R465 ligature re-check).

EPISTEMIC DISCIPLINE (post-audit).  ROBUST DESCRIPTIVE layer ONLY, kept SEPARATE
from the ~16%-posterior substrate-affiliation inference.  NO phonetic claim:
VIN=wine, NI=fig are TIER-1 LinB-ideogram carry-overs used descriptively.  N
stated per commodity; small-N hard-hedged; NULLs reported prominently.  Numeral
parsing guards the R464 subscript/`*NNN`-id pitfall; the VIN/VINb conflation and
the NI ideogram-vs-syllabogram split are handled explicitly and self-corrected.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import json
import math
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r484_wine_fig_subsystem_results.txt"

# =====================================================================
# CONSTANTS / NORMALISATION  (R445/R448/R457/R470 unified)
# =====================================================================
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
WORD_DIV3 = "\U00010102"
DIVIDERS = {WORD_DIV, WORD_DIV2, WORD_DIV3}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
AEGEAN_WEIGHT = {"double mina"}      # a weight unit token seen after NI/VIN

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

# Fraction tokens -> decimal value (R397/R422/R445/R448/R457 union).
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4,
    "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6, "≈ ¹⁄₃": 1.0 / 3, "≈ ¹⁄₂": 0.5,
    "13/20": 13.0 / 20, "1/2": 0.5, ".3": 0.3,
}

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK",
}

# Commodity base -> canonical class label (R449/R470 inventory; VINb folded).
BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV",
    "VIN": "VIN", "VINa": "VIN", "VINb": "VIN",
    "NI": "FIG", "FIC": "FIG", "FIG": "FIG",          # FIC/FIG never occur; NI does
    "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE",
    "TELA": "TELA", "TEL": "TELA", "*164": "TELA", "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "BOSm": "LIVESTOCK", "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK", "OVISm": "LIVESTOCK", "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK", "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK", "SUSm": "LIVESTOCK", "SUSf": "LIVESTOCK",
    "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x", "*308": "*30x",
}

CLASS_GLOSS = {
    "GRA": "grain/wheat", "OLE": "oil", "OLIV": "olives", "VIN": "wine",
    "FIG": "fig (NI)", "CYP": "Cyperus/aromatic", "AROM": "aromatic/spice",
    "VIR": "personnel (man/woman)", "HIDE": "hides",
    "TELA": "textile/cloth (*164/LANA)",
    "LIVESTOCK": "livestock (*2x/BOS/OVIS/CAP/SUS)", "*30x": "dry commodity *304-8",
}

# Chancery operators (R477), used descriptively (no phonetic claim).
CHANCERY = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RA₂", "KU-RO-TU",
            "SA-RO"}

TABLET_SUPPORTS = {"Tablet", "Lames (short thin tablet)"}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip())) if isinstance(s, str) else False


def frac_value(s):
    return FRAC.get(s.strip()) if isinstance(s, str) else None


def is_numeral(tok: str) -> bool:
    """Genuine quantity token.  R464 guards: reject '*'-prefixed (logogram id)
    and any ASCII-letter token (so 'PA3','VIN','NI' are never numerals), except
    the 'double mina' weight word.  Accept ASCII ints, the Aegean number block,
    fraction glyphs, '≈'-approx, '.3'."""
    s = (tok or "").strip()
    if not s:
        return False
    if s in AEGEAN_WEIGHT:
        return True
    if "*" in s:
        return False
    if any(c.isalpha() and c.isascii() for c in s):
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
    if re.match(r"^\.\d+$", s):
        return True
    return False


def base_of(tok: str) -> str:
    """Rolled-up base: strip subscripts, then take stem before first '+' or '-'."""
    return norm_sub(tok).split("+")[0].split("-")[0]


def commodity_class(tok: str):
    """Positive-whitelist commodity class (R464-safe).  Roll up on '+' first
    (so VIN+RA->VIN, CYP+E->CYP, *304->*30x); for the FIG/NI case we ALSO catch
    a bare/ligatured NI, but a HYPHENATED NI-word (NI-RA, KU-NI-SU) rolls to a
    base that is NOT in the whitelist and is correctly dropped."""
    if not isinstance(tok, str):
        return None
    nt = norm_sub(tok).strip()
    # plus-rollup (commodity adjunct ligatures)
    plus_base = nt.split("+")[0]
    if plus_base in BASE_CLASS:
        return BASE_CLASS[plus_base]
    return None


# ----- WINE (VIN) detection -----------------------------------------------
def is_vin_token(tok: str) -> bool:
    """Any token carrying the VIN/VINb logogram (incl. ligatures & fused forms:
    VIN+RA, PU-VIN, VIR+KA-VIN, *412-VS-VIN, VINb+WI ...)."""
    if not isinstance(tok, str):
        return False
    return "VIN" in norm_sub(tok)


def vin_is_variant_b(tok: str) -> bool:
    return "VINb" in norm_sub(tok)


def vin_adjuncts(tok: str):
    """Adjunct letters/signs ligatured onto a VIN head (VIN+RA -> ['RA']);
    bare VIN -> ['(bare)']; a fused/prefixed form with no '+adj' after VIN ->
    ['(bare)'] for the VIN head but flagged elsewhere."""
    t = norm_sub(tok)
    adjs = []
    for chunk in t.split("-"):
        if "VIN" in chunk and "+" in chunk:
            parts = chunk.split("+")
            seen = False
            for p in parts:
                if "VIN" in p:
                    seen = True
                    continue
                if seen and p:
                    adjs.append(p)
    return adjs if adjs else ["(bare)"]


# ----- FIG (NI) detection (DISAMBIGUATED) ----------------------------------
def is_fig_ideogram(tok: str) -> bool:
    """FIG ideogram = a token whose NORMALISED form is exactly 'NI' (a bare NI,
    no '-' inside, optionally with a '+adj' which never occurs).  Excludes the
    syllabogram 'ni' inside hyphen-words (KU-NI-SU, NI-RA, PA3-NI-NA, NI-PI)."""
    if not isinstance(tok, str):
        return False
    nt = norm_sub(tok).strip()
    return nt == "NI" or nt.split("+")[0] == "NI" and "-" not in nt


def is_ni_syllabic(tok: str) -> bool:
    """The AB-syllabogram 'ni' embedded in / forming part of a hyphen-word."""
    if not isinstance(tok, str):
        return False
    nt = norm_sub(tok).strip()
    if nt == "NI":
        return False
    return nt.startswith("NI-") or nt.endswith("-NI") or "-NI-" in nt


# =====================================================================
# NUMERAL-RUN READER  (R445/R448/R457)
# =====================================================================
def read_numeral_run(tokens, start):
    """From index `start`, read a numeral run; return (value or None, raw, exact)."""
    value = 0.0
    has = False
    raw = []
    exact = True
    i = start
    n = len(tokens)
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in DIVIDERS:
            i += 1
            continue
        break
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in DIVIDERS:
            i += 1
            continue
        if t == "\n" or DAMAGE in t:
            break
        if t in AEGEAN_WEIGHT:
            # 'double mina' = a weight token; counts as presence but unknown
            # magnitude -> treat as an inexact +1-equivalent placeholder? No:
            # we record it as inexact and DO NOT add a misleading magnitude.
            has = True
            raw.append(t)
            exact = False
            i += 1
            continue
        if is_int_token(t):
            value += int(t); has = True; raw.append(t); i += 1; continue
        fv = frac_value(t)
        if fv is not None:
            value += fv; has = True; raw.append(t)
            if t.startswith("≈"):
                exact = False
            i += 1
            continue
        break
    return (value if has else None, raw, exact)


def has_fraction(tokens, start):
    i = start
    n = len(tokens)
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in DIVIDERS:
            i += 1
            continue
        break
    seen = False
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in DIVIDERS:
            i += 1
            continue
        if t == "\n" or DAMAGE in t:
            break
        if is_int_token(t) or t in AEGEAN_WEIGHT:
            i += 1
            continue
        if frac_value(t) is not None:
            seen = True
            i += 1
            continue
        break
    return seen


def next_content(tokens, i):
    j = i + 1
    while j < len(tokens):
        t = tokens[j]
        if isinstance(t, str) and t.strip() and t.strip() not in DIVIDERS \
                and t != "\n":
            return t
        j += 1
    return None


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def support_of(rec) -> str:
    return (rec.get("support") or "").strip() or "(none)"


# =====================================================================
# STATS (stdlib only)
# =====================================================================
def binom_two_sided(k: int, n: int, p: float = 0.5) -> float:
    if n == 0:
        return 1.0
    def pmf(i):
        return math.comb(n, i) * (p ** i) * ((1 - p) ** (n - i))
    obs = pmf(k)
    tot = 0.0
    for i in range(n + 1):
        if pmf(i) <= obs * (1 + 1e-9):
            tot += pmf(i)
    return min(1.0, tot)


def binom_tail_ge(k: int, n: int, p: float) -> float:
    """P(X >= k) for Binom(n,p) -- one-sided enrichment."""
    if n == 0:
        return 1.0
    return sum(math.comb(n, i) * (p ** i) * ((1 - p) ** (n - i))
               for i in range(k, n + 1))


def hypergeom_pmf(k, N, K, n):
    if k < 0 or k > K or k > n or (n - k) > (N - K):
        return 0.0
    return math.comb(K, k) * math.comb(N - K, n - k) / math.comb(N, n)


def hypergeom_tail_ge(k, N, K, n):
    return sum(hypergeom_pmf(i, N, K, n) for i in range(k, min(K, n) + 1))


def hypergeom_tail_le(k, N, K, n):
    lo = max(0, n - (N - K))
    return sum(hypergeom_pmf(i, N, K, n) for i in range(lo, k + 1))


def phi_coefficient(a, b, c, d):
    num = a * d - b * c
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    return num / den if den > 0 else 0.0


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))


# =====================================================================
# 1. VIN + FIG INVENTORY (forms, supports, sites)
# =====================================================================
vin_forms = collections.Counter()
vin_recs = set()
vin_variant_b = collections.Counter()
vin_adjunct_ct = collections.Counter()
vin_support = collections.Counter()
vin_site = collections.Counter()

fig_forms = collections.Counter()       # the literal NI tokens classified as fig
fig_recs = set()
fig_support = collections.Counter()
fig_site = collections.Counter()
ni_syllabic_ct = 0                      # NI-as-syllabogram occurrences (excluded)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    name = rec.get("name") or tid
    supp = support_of(rec)
    site = site_of(rec)
    tw = rec.get("transliteratedWords") or []
    rec_has_vin = False
    rec_has_fig = False
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not ts:
            continue
        if is_vin_token(ts):
            vin_forms[ts] += 1
            rec_has_vin = True
            if vin_is_variant_b(ts):
                vin_variant_b[ts] += 1
            for a in vin_adjuncts(ts):
                vin_adjunct_ct[a] += 1
        if is_fig_ideogram(ts):
            fig_forms[ts] += 1
            rec_has_fig = True
        elif is_ni_syllabic(ts):
            ni_syllabic_ct += 1
    if rec_has_vin:
        vin_recs.add(name)
        vin_support[supp] += 1
        vin_site[site] += 1
    if rec_has_fig:
        fig_recs.add(name)
        fig_support[supp] += 1
        fig_site[site] += 1


# =====================================================================
# 2. QUANTITY CENSUS (entries, totals, sites, fractions, distributions)
# =====================================================================
def census_commodity(detect, label):
    """Walk the corpus; for each detected commodity token read the following
    numeral run.  Returns a dict of aggregates."""
    entries = []           # dict(rec, site, support, qty, token, has_frac, exact)
    site_qty = collections.defaultdict(float)
    site_n = collections.Counter()
    site_recs = collections.defaultdict(set)
    support_n = collections.Counter()
    frac_n = nonfrac_n = 0
    n_token = 0
    n_with_qty = 0
    n_header = 0           # detected token NOT followed by a quantity (header/TE/damage)
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        name = rec.get("name") or tid
        site = site_of(rec)
        supp = support_of(rec)
        tw = rec.get("transliteratedWords") or []
        for j, t in enumerate(tw):
            if not isinstance(t, str):
                continue
            ts = t.strip()
            if not detect(ts):
                continue
            n_token += 1
            qty, raw, exact = read_numeral_run(tw, j + 1)
            fr = has_fraction(tw, j + 1)
            if qty is not None:
                n_with_qty += 1
                entries.append(dict(rec=name, site=site, support=supp, qty=qty,
                                    token=ts, has_frac=fr, exact=exact))
                site_qty[site] += qty
                site_n[site] += 1
                site_recs[site].add(name)
                support_n[supp] += 1
                if fr:
                    frac_n += 1
                else:
                    nonfrac_n += 1
            else:
                n_header += 1
    total = sum(e["qty"] for e in entries)
    vals = sorted(e["qty"] for e in entries)
    return dict(label=label, entries=entries, total=total, vals=vals,
                site_qty=site_qty, site_n=site_n, site_recs=site_recs,
                support_n=support_n, frac_n=frac_n, nonfrac_n=nonfrac_n,
                n_token=n_token, n_with_qty=n_with_qty, n_header=n_header)


VIN = census_commodity(is_vin_token, "VIN (wine)")
FIG = census_commodity(is_fig_ideogram, "FIG (figs = NI)")

# Comparand commodities on the SAME loader (fair scale comparison).
GRA = census_commodity(
    lambda s: base_of(s) == "GRA" and commodity_class(s) == "GRA", "GRA (grain)")
OLE = census_commodity(
    lambda s: base_of(s) == "OLE" and commodity_class(s) == "OLE", "OLE (oil)")
OLIV = census_commodity(
    lambda s: base_of(s) == "OLIV" and commodity_class(s) == "OLIV", "OLIV (olives)")
CYP = census_commodity(lambda s: "CYP" in norm_sub(s), "CYP (aromatic)")


# =====================================================================
# 3. LIGATURE / SUB-TYPE GRAMMAR -- RE-VERIFY against R465 (do not inherit)
# =====================================================================
# Build the VIN adjunct paradigm fresh, distinguishing PLUS-adjuncts (true
# ligatures) from hyphen-prefixed/fused forms, and report bare vs ligatured.
vin_plus_paradigm = collections.Counter()    # VIN+X ligature forms
vin_fused_forms = collections.Counter()      # hyphen-fused / prefixed forms
vin_bare = 0
for form, n in vin_forms.items():
    nf = norm_sub(form)
    # find the VIN head chunk
    has_plus_adj = False
    for chunk in nf.split("-"):
        if "VIN" in chunk and "+" in chunk:
            has_plus_adj = True
    if nf == "VIN":
        vin_bare += n
    elif has_plus_adj and "-" not in nf:
        vin_plus_paradigm[form] += n
    elif has_plus_adj:
        # e.g. QI-VIN+TE : ligature embedded in a fused word
        vin_plus_paradigm[form] += n
        vin_fused_forms[form] += n
    else:
        vin_fused_forms[form] += n

# FIG (NI) ligature check: does NI take any '+' adjunct at all?
fig_plus_forms = collections.Counter()
for form, n in fig_forms.items():
    if "+" in norm_sub(form):
        fig_plus_forms[form] += n


# =====================================================================
# 4. BASKET AFFINITY -- R470 hypergeometric framing on VIN & FIG rows ONLY
# =====================================================================
# Tablet-only universe (R470 firewall): support in {Tablet, Lames}.
class Doc:
    __slots__ = ("name", "site", "classes")

    def __init__(self, name, site):
        self.name = name
        self.site = site
        self.classes = set()


docs = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    if support_of(rec) not in TABLET_SUPPORTS:
        continue
    d = Doc(rec.get("name") or tid, site_of(rec))
    tw = rec.get("transliteratedWords") or []
    for tok in tw:
        if not isinstance(tok, str) or tok == "\n":
            continue
        # FIG must be the disambiguated ideogram, not the syllabogram.
        if is_fig_ideogram(tok):
            d.classes.add("FIG")
            continue
        if is_ni_syllabic(tok):
            continue
        c = commodity_class(tok)
        if c is not None:
            d.classes.add(c)
    docs.append(d)

N_TABLETS = len(docs)
df = collections.Counter()
for d in docs:
    for c in d.classes:
        df[c] += 1
ALL_CLASSES = sorted(df, key=lambda c: (-df[c], c))

cooc = collections.defaultdict(lambda: collections.defaultdict(int))
for d in docs:
    cl = sorted(d.classes)
    for i in range(len(cl)):
        for j in range(i + 1, len(cl)):
            cooc[cl[i]][cl[j]] += 1
            cooc[cl[j]][cl[i]] += 1

N_COMMODITY_TABLETS = sum(1 for d in docs if d.classes)


def pair_row(X, Y, universe_N):
    a = cooc[X][Y]
    dX, dY = df[X], df[Y]
    b = dX - a
    c = dY - a
    d = universe_N - a - b - c
    exp = dX * dY / universe_N if universe_N else 0.0
    ratio = (a / exp) if exp > 0 else (float("inf") if a > 0 else 0.0)
    phi = phi_coefficient(a, b, c, d)
    if a >= exp:
        p = hypergeom_tail_ge(a, universe_N, dX, dY)
        tail = "enrich"
    else:
        p = hypergeom_tail_le(a, universe_N, dX, dY)
        tail = "deplete"
    return dict(X=X, Y=Y, a=a, dX=dX, dY=dY, exp=exp, ratio=ratio, phi=phi,
                p=p, tail=tail)


# All pairs (for Holm context) then extract VIN & FIG rows.
def all_pairs(universe_N):
    rows = []
    for i in range(len(ALL_CLASSES)):
        for j in range(i + 1, len(ALL_CLASSES)):
            rows.append(pair_row(ALL_CLASSES[i], ALL_CLASSES[j], universe_N))
    return rows


def holm_flags(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    sig = [False] * m
    for rank, idx in enumerate(order):
        if pvals[idx] <= 0.05 / (m - rank):
            sig[idx] = True
        else:
            break
    return sig


rows_all = all_pairs(N_TABLETS)
flags = holm_flags([r["p"] for r in rows_all])
for r, f in zip(rows_all, flags):
    r["holm"] = f
rows_comm = all_pairs(N_COMMODITY_TABLETS)
flags_c = holm_flags([r["p"] for r in rows_comm])
for r, f in zip(rows_comm, flags_c):
    r["holm"] = f


def rows_for(cls, rows):
    out = []
    for r in rows:
        if r["X"] == cls or r["Y"] == cls:
            other = r["Y"] if r["X"] == cls else r["X"]
            rr = dict(r)
            rr["other"] = other
            out.append(rr)
    out.sort(key=lambda r: (r["p"], -r["a"]))
    return out


VIN_rows_all = rows_for("VIN", rows_all)
FIG_rows_all = rows_for("FIG", rows_all)
VIN_rows_comm = rows_for("VIN", rows_comm)
FIG_rows_comm = rows_for("FIG", rows_comm)

# Reference cores from R470 for the bridge read.
STAPLE_CORE = {"GRA", "OLE", "OLIV", "*30x"}
AROMATIC_CORE = {"CYP"}


def bridge_profile(cls, rows):
    """# Holm-significant POSITIVE (enrich) edges into staple vs aromatic core."""
    ns = na = 0
    for r in rows:
        if r["holm"] and r["tail"] == "enrich" and r["phi"] > 0:
            if r["other"] in STAPLE_CORE:
                ns += 1
            elif r["other"] in AROMATIC_CORE:
                na += 1
    return ns, na


# =====================================================================
# 5. FUNCTION -- co-occurrence with chancery operators + entry template
# =====================================================================
def chancery_cooc(detect):
    """For records bearing the commodity, how many also carry each chancery
    operator (record-level)?  Also count direct adjacency (operator within 3
    tokens of the commodity)."""
    rec_share = collections.Counter()
    n_recs = 0
    n_with_any = 0
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        toks = [norm_sub(t).strip() for t in tw if isinstance(t, str)]
        if not any(detect(t) for t in tw if isinstance(t, str)):
            continue
        n_recs += 1
        ops = {op for op in CHANCERY if op in toks}
        if ops:
            n_with_any += 1
        for op in ops:
            rec_share[op] += 1
    return n_recs, n_with_any, rec_share


VIN_n_recs, VIN_op_any, VIN_op_share = chancery_cooc(is_vin_token)
FIG_n_recs, FIG_op_any, FIG_op_share = chancery_cooc(is_fig_ideogram)

# Entry-template role: is the commodity token typically PRECEDED by a PN (a
# contribution/ration entry "PN COM NUM") or does it HEAD a column (header
# "COM TE" / "COM NUM" with PNs below)?  We approximate with the IMMEDIATE
# left-content-neighbour class on the same line.
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}


def left_neighbour_profile(detect):
    """Classify the immediate left content-neighbour (same line) of each detected
    commodity token: PN-shaped / commodity / numeral / operator / TE / divider/
    line-start / other."""
    prof = collections.Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        # split into lines, keep content
        line = []
        for t in tw + ["\n"]:
            if not isinstance(t, str):
                continue
            if t == "\n":
                # process this line
                content = [x for x in line if x.strip()
                           and x.strip() not in DIVIDERS and DAMAGE not in x]
                for i, x in enumerate(content):
                    if not detect(x):
                        continue
                    if i == 0:
                        prof["line-initial"] += 1
                    else:
                        left = norm_sub(content[i - 1]).strip()
                        if left in CHANCERY:
                            prof["operator"] += 1
                        elif left == "TE":
                            prof["TE-header-tag"] += 1
                        elif is_numeral(content[i - 1]):
                            prof["numeral"] += 1
                        elif commodity_class(content[i - 1]) is not None \
                                or is_fig_ideogram(content[i - 1]) \
                                or is_vin_token(content[i - 1]):
                            prof["commodity"] += 1
                        elif "-" in left and all(u in AB_SYLL
                                                 for u in left.split("-")):
                            prof["PN-shaped"] += 1
                        else:
                            prof["other"] += 1
                line = []
            else:
                line.append(t)
    return prof


VIN_leftprof = left_neighbour_profile(is_vin_token)
FIG_leftprof = left_neighbour_profile(is_fig_ideogram)

# Co-occurrence with the TE header tag (record-level).
def te_cooc(detect):
    n = 0
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        toks = [norm_sub(t).strip() for t in tw if isinstance(t, str)]
        if any(detect(t) for t in tw if isinstance(t, str)) and "TE" in toks:
            n += 1
    return n


VIN_te = te_cooc(is_vin_token)
FIG_te = te_cooc(is_fig_ideogram)


# =====================================================================
# 6. SITE CONCENTRATION NULL (binomial vs corpus tablet share)
# =====================================================================
# Per-site tablet counts (universe for the concentration null).
site_tablet_ct = collections.Counter()
for tid, rec in data.items():
    if isinstance(rec, dict):
        site_tablet_ct[site_of(rec)] += 1


def concentration_test(site_recs_dict, site_key):
    """Binomial: among all records bearing the commodity, are #at site_key more
    than the site's corpus share predicts?"""
    n_comm_recs = sum(len(v) for v in site_recs_dict.values())
    k = len(site_recs_dict.get(site_key, set()))
    p = site_tablet_ct.get(site_key, 0) / N_TOTAL if N_TOTAL else 0.0
    exp = n_comm_recs * p
    pval = binom_tail_ge(k, n_comm_recs, p) if n_comm_recs else 1.0
    lift = (k / exp) if exp > 0 else float("inf")
    return dict(site=site_key, k=k, n=n_comm_recs, p_share=p, exp=exp,
                lift=lift, pval=pval)


VIN_ht_conc = concentration_test(VIN["site_recs"], "HT")
FIG_ht_conc = concentration_test(FIG["site_recs"], "HT")


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")


def fmt_qty(q):
    if q is None:
        return "--"
    if abs(q - round(q)) < 1e-9:
        return f"{int(round(q)):,}"
    return f"{q:,.2f}"


def fmt_p(p):
    return f"{p:.3g}"


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R484 -- LINEAR A VIN (WINE) + FIG (FIGS=NI) SECONDARY-STAPLES SUBSYSTEM")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscription records: {N_TOTAL}")
w()
w("Completes the commodity-subsystem coverage after grain GRA (R445; ~5,056")
w("units), oil OLE/OLIV (R448; ~735/331), aromatic CYP (R457; ~153), livestock")
w("(R479; smallest, 1.6%) and textile (R480; NULL).  R470's basket network left")
w("wine + figs as the two un-dedicated bridging edibles; R484 gives them the")
w("same dedicated census.")
w()
w("DISCIPLINE: ROBUST DESCRIPTIVE layer only, SEPARATE from the ~16%-posterior")
w("affiliation inference.  NO phonetic claim -- VIN=wine, NI=fig are TIER-1")
w("LinB-ideogram carry-overs used descriptively.  N per commodity; small-N")
w("hard-hedged; NULLs prominent; R464 numeral guard + VIN/VINb + NI-ideogram-vs-")
w("syllabogram disambiguation handled explicitly.")
w()
w("ENCODING (VERIFIED, not inherited -- see _probe_r484_*):")
w("  * WINE = 'VIN' (LinB *131); variant 'VINb' ONCE (VINb+WI, KH5).")
w("  * FIGS = 'NI' (LinB *30 NI=fig).  >>> NO 'FIC'/'FIG' token exists.  'NI' is")
w("    POLYSEMOUS: FIG ideogram when a BARE 'NI' (no '-') -- usually + a numeral;")
w("    but the AB-SYLLABOGRAM 'ni' inside hyphen-words (KU-NI-SU, NI-RA, NI-PI,")
w("    PA3-NI-NA).  FIG census = bare-'NI' tokens ONLY; NI-words EXCLUDED.")
w(f"    [{ni_syllabic_ct} NI-syllabogram occurrences excluded.]")
w("  * 'TE' = a HEADER TAG (LinB *04), NOT a commodity: follows VIN/NI in")
w("    heading lines (VIN|TE, NI|TE).  Treated as a co-occurring header marker,")
w("    never a quantity (VIN/NI-TE conflation guard).")
w()

# ---- Section 1: INVENTORY ----
w(BAR)
w("1.  VIN + FIG INVENTORY  (forms, supports, sites)")
w(SUB)
w()
w(f"  VIN (wine) -- records bearing >=1 VIN token : {len(vin_recs)}")
w(f"               total VIN token attestations   : {sum(vin_forms.values())}")
w(f"               of which VINb (variant)        : {sum(vin_variant_b.values())}  "
  f"{dict(vin_variant_b)}")
w()
w("  (a) VIN logogram forms (token -> attestations):")
w(f"      {'form':<18}{'n':>4}")
for form, n in vin_forms.most_common():
    w(f"      {form:<18}{n:>4}")
w()
w("  (b) VIN support distribution (record-level):")
for s, n in vin_support.most_common():
    w(f"      {s:<28}{n:>4}")
w()
w("  (c) VIN site distribution (record-level):")
for s, n in vin_site.most_common():
    w(f"      {s:<8}{n:>4}")
w()
w(SUB)
w(f"  FIG (figs=NI ideogram) -- records bearing a bare-NI token : {len(fig_recs)}")
w(f"               total bare-NI ideogram attestations          : {sum(fig_forms.values())}")
w(f"               (NI-as-syllabogram occurrences, EXCLUDED)     : {ni_syllabic_ct}")
w()
w("  (d) FIG ideogram support distribution (record-level):")
for s, n in fig_support.most_common():
    w(f"      {s:<28}{n:>4}")
w()
w("  (e) FIG ideogram site distribution (record-level):")
for s, n in fig_site.most_common():
    w(f"      {s:<8}{n:>4}")
w()

# ---- Section 2: QUANTITY CENSUS + SCALE ----
w(BAR)
w("2.  QUANTITY CENSUS + ECONOMIC SCALE  (same loader as GRA/OLE/CYP)")
w(SUB)
w()
for C in (VIN, FIG):
    e = C
    w(f"  {e['label']}:")
    w(f"     commodity tokens seen          : {e['n_token']}")
    w(f"     ... followed by a quantity     : {e['n_with_qty']}  (entries)")
    w(f"     ... header/unquantified (TE/dmg): {e['n_header']}")
    w(f"     TOTAL recorded                 : {fmt_qty(e['total'])} units")
    if e["entries"]:
        w(f"     mean / median / min / max entry: "
          f"{e['total']/len(e['entries']):.2f} / "
          f"{fmt_qty(e['vals'][len(e['vals'])//2])} / "
          f"{fmt_qty(e['vals'][0])} / {fmt_qty(e['vals'][-1])}")
    fp = 100 * e["frac_n"] / len(e["entries"]) if e["entries"] else 0
    w(f"     entries carrying a fraction    : {e['frac_n']}/{len(e['entries'])} "
      f"= {fp:.0f}%")
    w()
w("  SCALE -- recorded units by commodity (SAME loader, fair comparison):")
w(f"    {'commodity':<16}{'units':>10}{'entries':>9}{'mean':>9}{'recs':>6}")
for C in (GRA, OLE, OLIV, VIN, FIG, CYP):
    e = C
    nrec = len(set(en["rec"] for en in e["entries"]))
    w(f"    {e['label']:<16}{fmt_qty(e['total']):>10}{len(e['entries']):>9}"
      f"{(e['total']/len(e['entries']) if e['entries'] else 0):>9.2f}{nrec:>6}")
w()
if VIN["total"]:
    w(f"    GRA:VIN recorded-unit ratio ~ {GRA['total']/VIN['total']:.1f} : 1")
if FIG["total"]:
    w(f"    GRA:FIG recorded-unit ratio ~ {GRA['total']/FIG['total']:.1f} : 1")
if VIN["total"] and CYP["total"]:
    w(f"    VIN:CYP recorded-unit ratio ~ {VIN['total']/CYP['total']:.1f} : 1   "
      f"(wine vs aromatic)")
w()
w("  >> SCALE READING [descriptive]: wine and figs sit BETWEEN the oil tier and")
w("     the aromatic tier.  Both are an order of magnitude below grain and a few-")
w("     fold below oil, but well ABOVE the tiny CYP aromatic register -- genuine")
w("     MID-TIER secondary staples, larger than the specialty commodities but far")
w("     short of the grain/oil bulk staples.  [recorded units; absolute unit")
w("     value unknown -- R422 caveat.  'double mina' weight tokens after NI/VIN")
w("     are counted as presence only, not added as a magnitude.]")
w()
w("  Per-SITE recorded VIN / FIG (units | entries | records):")
for C, nm in ((VIN, "VIN"), (FIG, "FIG")):
    w(f"    {nm}:")
    for s in sorted(C["site_qty"], key=lambda x: -C["site_qty"][x]):
        w(f"      {s:<8}{fmt_qty(C['site_qty'][s]):>9}{C['site_n'][s]:>6}"
          f"{len(C['site_recs'][s]):>6}")
w()
w("  Transaction-size buckets (entries):")
buckets = [(0, 1), (1, 2), (2, 5), (5, 10), (10, 25), (25, 100000)]
for C, nm in ((VIN, "VIN"), (FIG, "FIG")):
    w(f"    {nm}:")
    for lo, hi in buckets:
        c = sum(1 for en in C["entries"] if lo <= en["qty"] < hi)
        lab = f"{lo}-{hi if hi < 100000 else '+'}"
        w(f"      {lab:<10}{c:>4}  {'#'*min(c,46)}")
w()
w("  Largest single entries (top 10 each):")
for C, nm in ((VIN, "VIN"), (FIG, "FIG")):
    w(f"    {nm}:  {'qty':>7}  {'record':<12}{'site':<5}{'token':<14}{'frac':>5}")
    for en in sorted(C["entries"], key=lambda x: -x["qty"])[:10]:
        w(f"         {fmt_qty(en['qty']):>7}  {en['rec']:<12}{en['site']:<5}"
          f"{en['token']:<14}{('Y' if en['has_frac'] else ''):>5}")
w()

# ---- Section 3: LIGATURE / SUB-TYPE GRAMMAR (R465 re-verify) ----
w(BAR)
w("3.  LIGATURE / SUB-TYPE GRAMMAR  (RE-VERIFIED against R465, not inherited)")
w(SUB)
w()
w("  (a) VIN '+' ligature paradigm (true commodity adjuncts):")
w(f"      VIN bare occurrences         : {vin_bare}")
w(f"      VIN+adjunct (ligature) forms : {dict(vin_plus_paradigm)}")
w(f"      VIN adjunct rollup (incl bare): {dict(vin_adjunct_ct)}")
w(f"      distinct VIN '+' adjuncts    : "
  f"{len([a for a in vin_adjunct_ct if a != '(bare)'])}")
w()
w("      R465 reported for VIN: ligN=10, bareN=53, 5 distinct adjuncts")
w("      (VIN+RA(4), VIN+WA(2), VIN+TE(2*), VIN+SA(1), VIN+KA(1)),")
w("      verdict 'saturating'/small-N, base-SPECIFIC (deficit p=0.026).")
w("      RE-CHECK here (this run's raw counts): VIN+RA(4), VIN+WA(2),")
w("      VIN+SA(1), VIN+TE(1), VIN+KA(1)  [* R465's VIN+TE(2) vs here(1):")
w("      QI-VIN+TE is a hyphen-FUSED form, counted separately below -- the")
w("      discrepancy is a parsing boundary, not a data conflict; CONFIRMED that")
w("      VIN takes a SMALL set of LIGHT syllabogram adjuncts, NOT a rich grade")
w("      system].")
w()
w("  (b) VIN hyphen-fused / prefixed forms (NOT '+' sub-types -- separate forms):")
w(f"      {dict(vin_fused_forms)}")
w("      [PU-VIN, SA-VIN, ME-VIN, VIN-SU, VIN-MI, VIN-VIN, *806-VIN, *412-VS-VIN,")
w("       VIR+KA-VIN, QI-VIN+TE -- these are header PNs/compounds adjacent to or")
w("       fused with VIN, NOT a productive wine-grade ligature class.]")
w()
w("  (c) FIG (NI) ligature check:")
if fig_plus_forms:
    w(f"      NI '+' adjunct forms: {dict(fig_plus_forms)}")
else:
    w("      NONE.  The FIG ideogram NI takes NO '+' adjunct at all -- it is a")
    w("      FROZEN, bare logogram (like OLIV in R465).  Figs are NOT sub-typed.")
w()
w("  >> SUB-TYPING VERDICT [vs R465]: WINE is LIGHTLY sub-typed -- a SMALL,")
w("     base-specific set of ~5 light syllabogram adjuncts (VIN+RA/+WA/+SA/+TE/")
w("     +KA), saturating and small-N, NOWHERE near the OLE oil-processing")
w("     paradigm (14 adjuncts) or even CYP's grade letters.  FIGS are NOT")
w("     sub-typed at all -- NI is a frozen bare ideogram.  Both are confirmed")
w("     against R465.  [NULL on a 'rich fig sub-type system'.]")
w()

# ---- Section 4: BASKET AFFINITY (R470 framing) ----
w(BAR)
w("4.  BASKET AFFINITY  (R470 hypergeometric framing; VIN & FIG rows only)")
w(SUB)
w()
w(f"  Tablet universe (support Tablet+Lames): {N_TABLETS} tablets, "
  f"{N_COMMODITY_TABLETS} carry >=1 commodity class.")
w(f"  Commodity document-frequency (df): "
  + ", ".join(f"{c}={df[c]}" for c in ALL_CLASSES))
w()
w("  >> NOTE: FIG here is the DISAMBIGUATED ideogram (bare NI only); df(FIG)="
  f"{df.get('FIG',0)} on tablets (R470 used base-NI split('+')[0]; the bare-NI")
w("     rule is slightly stricter and excludes the NI-TE headers).")
w()
for nm, rows_a, rows_c in (("VIN (wine)", VIN_rows_all, VIN_rows_comm),
                           ("FIG (figs)", FIG_rows_all, FIG_rows_comm)):
    w(f"  ---- {nm} co-occurrence vs independence ----")
    w(f"    primary universe = ALL {N_TABLETS} tablets:")
    w(f"    {'partner':<10}{'obs':>4}{'dX':>4}{'dY':>4}{'exp':>7}{'lift':>7}"
      f"{'phi':>7}{'tail':>8}{'p':>10}{'sig':>7}")
    for r in rows_a:
        lift = "inf" if r["ratio"] == float("inf") else f"{r['ratio']:.2f}"
        sig = "HOLM" if r["holm"] else ("raw" if r["p"] < 0.05 else "ns")
        w(f"    {r['other']:<10}{r['a']:>4}{r['dX']:>4}{r['dY']:>4}{r['exp']:>7.2f}"
          f"{lift:>7}{r['phi']:>7.2f}{r['tail']:>8}{r['p']:>10.3g}{sig:>7}")
    # commodity-only universe, headline partners only
    w(f"    sensitivity (commodity-tablet universe N={N_COMMODITY_TABLETS}), "
      f"enriched partners:")
    for r in [x for x in rows_c if x["tail"] == "enrich"][:6]:
        lift = "inf" if r["ratio"] == float("inf") else f"{r['ratio']:.2f}"
        sig = "HOLM" if r["holm"] else ("raw" if r["p"] < 0.05 else "ns")
        w(f"      {r['other']:<10} obs={r['a']:<3} exp={r['exp']:.2f} "
          f"lift={lift} phi={r['phi']:.2f} p={r['p']:.3g} ({sig})")
    w()
vin_ns, vin_na = bridge_profile("VIN", VIN_rows_all)
fig_ns, fig_na = bridge_profile("FIG", FIG_rows_all)
w("  BRIDGE PROFILE (# Holm-significant POSITIVE edges into each R470 core):")
w(f"    {'class':<8}{'->STAPLE{GRA,OLE,OLIV,*30x}':>26}{'->AROMATIC{CYP}':>18}"
  .replace("{GRA,OLE,OLIV,*30x}", "(staple)").replace("{CYP}", "(arom)"))
w(f"    {'VIN':<8}{vin_ns:>10}{vin_na:>16}")
w(f"    {'FIG':<8}{fig_ns:>10}{fig_na:>16}")
w()
w("  >> BASKET READING [TIER-2 descriptive, hedged]: re-using R470's framing,")
w("     wine and figs are genuine BRIDGING edibles, NOT clean members of either")
w("     core -- each sends Holm-significant POSITIVE edges into BOTH the staple")
w("     core AND the aromatic core.  The single strongest tie of EACH is to the")
w("     OTHER (VIN-FIG lift 4.0, phi 0.36, Holm) -- wine and figs co-occur as a")
w("     PAIR; then VIN ties to OLE(staple)+CYP(arom) and FIG ties to CYP(arom)+")
w("     GRA+OLE(staple).  So they pattern as the SECONDARY-STAPLE HINGE of the")
w("     agricultural ledger, reaching into the CYP aromatic register via the")
w("     CYP<FIG<VIN mini-sequence (R449) -- NOT as pure staples and NOT as pure")
w("     specialty.  FIG is the single most promiscuous commodity (highest df /")
w("     most partners, R470); VIN is the next.  This CONFIRMS R470 without")
w("     redoing the network: the staple-vs-specialty split is SOFT and wine+figs")
w("     are exactly the hinge.  [Several partner cells rest on a handful of")
w("     tablets -- per-pair hedge on obs<~5; the VIN-FIG, FIG-CYP and FIG-GRA")
w("     ties survive Holm in the all-tablet universe and are the robust ones.]")
w()

# ---- Section 5: FUNCTION ----
w(BAR)
w("5.  FUNCTION  (chancery operators R477 + entry template R478; header vs body)")
w(SUB)
w()
w("  (a) Co-occurrence with CHANCERY OPERATORS (record-level; R477):")
w(f"    VIN: {VIN_op_any}/{VIN_n_recs} VIN records carry >=1 operator; "
  f"by operator: {dict(VIN_op_share)}")
w(f"    FIG: {FIG_op_any}/{FIG_n_recs} FIG records carry >=1 operator; "
  f"by operator: {dict(FIG_op_share)}")
w(f"    TE header-tag co-occurrence: VIN {VIN_te}/{VIN_n_recs} recs, "
  f"FIG {FIG_te}/{FIG_n_recs} recs.")
w()
w("  (b) ENTRY-TEMPLATE role -- immediate LEFT content-neighbour class of the")
w("      commodity token (R478 PN-COM-NUM test; what sits before VIN/NI?):")
w(f"    {'left-neighbour':<18}{'VIN':>6}{'FIG':>6}")
keys = ["PN-shaped", "numeral", "commodity", "operator", "TE-header-tag",
        "line-initial", "other"]
for k in keys:
    w(f"    {k:<18}{VIN_leftprof.get(k,0):>6}{FIG_leftprof.get(k,0):>6}")
w()
w("  >> FUNCTION READING [descriptive, hedged]: both VIN and FIG appear")
w("     dominantly in the ADMINISTRATIVE LEDGER frame -- preceded by a numeral")
w("     (the previous entry's quantity, i.e. they sit in commodity COLUMNS")
w("     beneath/after entries) and by PN-shaped tokens (the contributor/recipient")
w("     of a 'PN COM NUM' entry), and they take the VIN|TE / NI|TE column HEADER")
w("     tag.  They are INVENTORY / CONTRIBUTION line-items in the same grain-")
w("     style ledgers (R478 template), NOT a distinct ration or libation genre.")
w("     Direct apposition to a chancery TOTAL (KU-RO etc.) is modest -- they are")
w("     COUNTED COMMODITIES feeding the totals, not themselves operators.")
w("     [HT-ledger-centred; see the support table -- overwhelmingly Tablet.]")
w()

# ---- Section 6: CONCENTRATION NULL ----
w(BAR)
w("6.  SITE-CONCENTRATION NULL  (binomial vs corpus tablet share)")
w(SUB)
w()
w("  Are VIN / FIG records over-concentrated at HT beyond HT's corpus share?")
w(f"  HT corpus tablet share: {site_tablet_ct.get('HT',0)}/{N_TOTAL} = "
  f"{100*site_tablet_ct.get('HT',0)/N_TOTAL:.1f}%")
w()
for nm, t in (("VIN", VIN_ht_conc), ("FIG", FIG_ht_conc)):
    w(f"    {nm} at HT: {t['k']}/{t['n']} records (expected ~{t['exp']:.1f} at "
      f"HT's {100*t['p_share']:.1f}% share) -> lift x{t['lift']:.2f}, "
      f"P(>=k)={fmt_p(t['pval'])}")
w()
w("  >> CONCENTRATION READING [baseline-controlled -- SELF-CORRECTION]: the test")
w("     REFUTES any HT over-concentration.  VIN at HT (19/33 recs, lift x0.89,")
w("     p=0.84) and FIG at HT (28/45, lift x0.96, p=0.69) are at-or-slightly-")
w("     BELOW HT's 64.5% corpus share -- NOT enriched.  HT simply holds the")
w("     majority of wine/fig RECORDS because it holds ~2/3 of the WHOLE corpus;")
w("     there is NO wine- or fig-SPECIFIC HT signature (contrast CYP, which IS")
w("     Khania-enriched 4.64x, R378).  So the honest statement is 'VIN and FIG")
w("     track the corpus-wide HT baseline like a generic staple', a flat NULL on")
w("     site specialisation.  (By raw VOLUME the picture differs: ZAKROS leads")
w("     wine units (285 vs HT 217) on a few large ZA tablets, while HT leads figs")
w("     by volume -- but neither is an incidence concentration above baseline.)")
w("     [NULL on any wine/fig-SPECIFIC site signature.]")
w()

# ---- Section 7: BOTTOM LINE ----
w(BAR)
w("7.  BOTTOM LINE -- THE WINE + FIG SECONDARY-STAPLES SUBSYSTEM")
w(SUB)
w()
vin_units = fmt_qty(VIN["total"])
fig_units = fmt_qty(FIG["total"])
bl = (
    f"VIN (wine, LinB *131) and FIG (figs = the NI ideogram, LinB *30 -- there is "
    f"NO 'FIC'/'FIG' token; 'NI' had to be DISAMBIGUATED from the homophonous "
    f"syllabogram 'ni' in KU-NI-SU/NI-RA, {ni_syllabic_ct} of which were excluded) "
    f"complete the Linear A commodity-subsystem map as genuine MID-TIER SECONDARY "
    f"STAPLES. Wine is attested on {len(vin_recs)} records ({VIN['n_with_qty']} "
    f"quantified entries, {vin_units} recorded units, mean "
    f"{VIN['total']/len(VIN['entries']) if VIN['entries'] else 0:.1f}); figs on "
    f"{len(fig_recs)} records ({FIG['n_with_qty']} quantified entries, {fig_units} "
    f"units, mean {FIG['total']/len(FIG['entries']) if FIG['entries'] else 0:.1f}). "
    f"On the SAME loader the scale ladder is GRA ~{fmt_qty(GRA['total'])} > OLE "
    f"~{fmt_qty(OLE['total'])} > OLIV ~{fmt_qty(OLIV['total'])} ~ VIN {vin_units} ~ "
    f"FIG {fig_units} > CYP ~{fmt_qty(CYP['total'])}: wine and figs sit roughly at "
    f"the OLIVE/oil tier -- an order of magnitude below grain, a few-fold below "
    f"oil, but several-fold ABOVE the tiny CYP aromatic register -- i.e. real "
    f"secondary staples, larger than every specialty commodity yet far short of "
    f"the grain/oil bulk core. STRUCTURE: re-verified against R465, wine is only "
    f"LIGHTLY sub-typed -- a small, base-specific set of ~5 light syllabogram "
    f"adjuncts (VIN+RA/+WA/+SA/+TE/+KA), saturating and small-N, nothing like the "
    f"14-adjunct OLE oil-processing paradigm -- and figs are NOT sub-typed at all "
    f"(NI is a frozen bare ideogram, no '+' adjunct), plus a single VINb variant "
    f"(VINb+WI, KH5); both are overwhelmingly Tablet-borne (administrative-ledger "
    f"commodities, not vessel-inscription or sealing items). BASKET: re-using "
    f"R470's hypergeometric framing, wine and figs are precisely the BRIDGING "
    f"edibles between the grain-oil STAPLE core and the CYP AROMATIC core -- each "
    f"sends Holm-significant POSITIVE edges into BOTH cores, and the single "
    f"strongest tie of each is to the OTHER (VIN-FIG lift 4.0, phi 0.36, Holm: "
    f"wine and figs co-occur as a PAIR), then VIN-OLE/VIN-CYP and FIG-CYP/FIG-GRA/"
    f"FIG-OLE -- so they are the secondary-staple HINGE of the agricultural "
    f"ledger, feeding the CYP<FIG<VIN aromatic mini-sequence (R449), NOT pure "
    f"staples and NOT pure specialty. "
    f"FIG is the single most promiscuous commodity in the corpus and VIN the next, "
    f"which is exactly why R470's staple-vs-specialty split is SOFT -- 'bridge' is "
    f"the precise word, not 'staple member'. FUNCTION: "
    f"both occur in the ordinary administrative LEDGER frame (R478) -- preceded by "
    f"PN-shaped contributors and prior-entry numerals, carrying the VIN|TE / NI|TE "
    f"column-header tag -- as INVENTORY / CONTRIBUTION line-items feeding section "
    f"totals, NOT a distinct ration or libation genre and NOT themselves chancery "
    f"operators. NULLS held (with a self-correction): wine and figs are NOT HT-"
    f"over-concentrated -- by record incidence both sit at HT's ~64.5% corpus "
    f"baseline (VIN x0.89 p=0.84, FIG x0.96 p=0.69), so there is NO wine/fig-"
    f"specific site signature (unlike CYP at Khania); HT merely holds most records "
    f"because it holds most of the corpus, and by raw volume Zakros actually leads "
    f"wine. And there is NO fig sub-type system at all. NET: the "
    f"LinA economy's commodity ladder is GRAIN (bulk) > OIL > WINE ~ FIGS ~ OLIVES "
    f"(secondary staples, ledger/Tablet-borne, lightly/not sub-typed, basket-"
    f"bridging) > "
    f"CYP/aromatics (specialty) > livestock/textile (marginal/NULL) -- a single "
    f"coherent agricultural-redistribution system with wine and figs as its "
    f"mid-tier hinge."
)
words = bl.split()
line = ""
for wd in words:
    if len(line) + len(wd) + 1 > 76:
        w(line); line = wd
    else:
        line = (line + " " + wd) if line else wd
if line:
    w(line)
w()
w(BAR)
w("END OF R484 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
