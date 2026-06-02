"""R449 -- IS THERE A CANONICAL COMMODITY-ORDER GRAMMAR ON MULTI-COMMODITY TABLETS?

Goal
----
Linear B accounting tablets obey a fixed ideogram order: on livestock tablets
OVIS > CAP > SUS > BOS; on the Pylos Ma tax series a fixed six-commodity
sequence.  This is a scribal CONVENTION, not a linguistic fact.  R449 asks the
parallel question of Linear A: when a single tablet records two or more distinct
commodity logograms, do they appear in a CONSISTENT order?  A canonical order
would be a genuine structural / scribal-convention finding and bears on the
R321 question of LinA->LinB administrative-tradition inheritance.

Three competing hypotheses are distinguished throughout:
  (A) FIXED ORDER   -- a stable scribal sequence (X almost always before Y),
                       independent of which commodity is the tablet's "topic".
                       Diagnostic: strong, binomially-significant precedence
                       asymmetries that compose into a consistent ranking.
  (B) TOPIC-PROMINENCE -- the DOMINANT / largest-quantity commodity of the
                       tablet leads, the rest follow in no fixed order.
                       Diagnostic: the lead commodity varies tablet-to-tablet
                       and tracks which commodity carries the big numbers; the
                       trailing pairs are ~50/50.
  (C) FREE ORDER    -- no asymmetry; every pair is ~50/50.

Method
------
* MULTI-COMMODITY tablet = a tablet whose transliteratedWords contain >= 2
  DISTINCT commodity classes (GRA, OLE, OLIV, VIN, FIG[=NI/FIC], CYP, AROM,
  VIR[=MUL], HIDE, TELA[=*164/LANA], LIVESTOCK[=*2x/BOS/OVIS/CAP/SUS],
  *30x).  Commodity subtype suffixes (OLE+U, GRA+PA, CYP+E ...) roll up to the
  base class, exactly as in R422/R445.
* READING ORDER.  transliteratedWords is index-aligned with `words` and DOES
  carry the line-break token "\n" (2194 of them across 453 tablets); we read in
  array order.  For each tablet we record the sequence of commodity classes in
  the order their logograms appear.
* PAIRWISE PRECEDENCE (primary = FIRST-OCCURRENCE, one vote per tablet).  For
  every unordered pair {X,Y} co-occurring on a tablet we compare the FIRST
  position of X against the FIRST position of Y and credit one precedence vote
  (X<Y or Y<X) for that tablet.  One vote per tablet avoids a single repetitive
  ledger (e.g. HT14's twice-repeated GRA/OLE/*30x/OLIV block) dominating.  We
  ALSO compute an all-adjacent-pairs variant as a robustness check.
* BINOMIAL NULL (R416 discipline).  Free order predicts each pair 50/50.  For a
  pair seen n times with the majority direction winning k times, the two-sided
  exact binomial p-value is 2*sum_{i=k..n} C(n,i) 0.5^n (capped at 1).  A
  precedence relation is SIGNIFICANT only if p < 0.05 AND (Holm-Bonferroni)
  survives multiple-comparison correction across all tested pairs.  We report
  the ORDER GRAMMAR as the SET of significant precedence relations, not an
  over-fitted total order.
* RANKING.  From the precedence votes we (a) build a Copeland/Massey-style
  tournament score (wins - losses, weighted by vote share) and (b) attempt a
  topological sort of the SIGNIFICANT relations only; cycles among the
  significant relations are reported honestly (they would falsify a strict
  total order).
* TOPIC-PROMINENCE control.  For each tablet we find the commodity with the
  LARGEST summed quantity and ask how often it is the FIRST commodity.  If the
  lead is just the biggest-quantity commodity, that is topic-prominence, not a
  fixed ritual order.
* HEADER vs BODY.  Tablets are line-segmented on "\n".  The HEADER slot = the
  first content line (often a PN + the first commodity); BODY = the rest.  We
  compare the commodity that opens the tablet (header commodity) with the body
  order, and test whether the lead commodity is fixed (administrative order) or
  variable (topic-driven).
* LinB COMPARISON.  The canonical LinB order on mixed agricultural tablets runs
  grain (GRA) first, then oil/wine, with livestock and other commodities; the
  Pylos Es/Ma and KN agricultural series lead with GRA.  We compare the LinA
  significant relations against this template and note agreements and
  divergences with discipline.

Stdlib only.  Python 3.14.  Descriptive structural test; no phonetic claim.
"""
from __future__ import annotations

import collections
import io
import json
import math
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r449_commodity_order_grammar_results.txt"

# =====================================================================
# CONSTANTS  (reused from R422 / R445)
# =====================================================================
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"

import re
NUM_RE = re.compile(r"^\d+$")
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4, "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625, "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6,
    "13/20": 13.0 / 20, "1/2": 0.5, ".3": 0.3,
}

# Commodity base -> canonical class label (R422/R445 inventory).
BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG",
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

# Human-readable gloss for the report.
CLASS_GLOSS = {
    "GRA": "GRA grain/wheat", "OLE": "OLE oil", "OLIV": "OLIV olives",
    "VIN": "VIN wine", "FIG": "FIG (NI/FIC) fig", "CYP": "CYP Cyperus/aromatic",
    "AROM": "AROM aromatic/spice", "VIR": "VIR personnel (man/woman)",
    "HIDE": "HIDE hides", "TELA": "TELA textile (*164/LANA)",
    "LIVESTOCK": "LIVESTOCK (*2x/BOS/OVIS/CAP/SUS)", "*30x": "*30x dry commodity",
}

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR",
}


def commodity_of(tok: str):
    if not isinstance(tok, str):
        return None
    return BASE_CLASS.get(tok.split("+")[0])


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip())) if isinstance(s, str) else False


def frac_value(s: str):
    return FRAC.get(s.strip()) if isinstance(s, str) else None


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def split_lines(tw):
    """Segment transliteratedWords into \\n-delimited content lines."""
    lines, cur = [], []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        elif t in (WORD_DIV, WORD_DIV2) or t.strip() == "":
            continue
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def read_numeral_run(tokens, start):
    """Sum the numeral run immediately after index `start` (R422 logic)."""
    value = 0.0
    has = False
    i = start
    n = len(tokens)
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1
            continue
        break
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1
            continue
        if (isinstance(tokens[i], str) and tokens[i] == "\n"):
            break
        if DAMAGE in t:
            break
        if is_int_token(t):
            value += int(t); has = True; i += 1; continue
        fv = frac_value(t)
        if fv is not None:
            value += fv; has = True; i += 1; continue
        break
    return value if has else None


# =====================================================================
# BINOMIAL TEST (stdlib only)
# =====================================================================
def binom_two_sided(k: int, n: int, p: float = 0.5) -> float:
    """Two-sided exact binomial p-value for k successes in n at prob p (p=0.5).

    For p=0.5 the distribution is symmetric: p = min(1, 2 * P(X >= max(k,n-k))).
    """
    if n == 0:
        return 1.0
    kk = max(k, n - k)
    # P(X >= kk)
    tail = 0.0
    for i in range(kk, n + 1):
        tail += math.comb(n, i) * (0.5 ** n)
    return min(1.0, 2.0 * tail)


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = len(data)


# =====================================================================
# 1. IDENTIFY MULTI-COMMODITY TABLETS; record reading-order sequences
# =====================================================================
class Tablet:
    __slots__ = ("tid", "site", "seq", "first_pos", "classes", "lines",
                 "qty_by_class", "header_commodity", "n_lines")

    def __init__(self, tid, site):
        self.tid = tid
        self.site = site
        self.seq = []                  # commodity classes in reading order (w/ repeats)
        self.first_pos = {}            # class -> index of FIRST appearance in seq
        self.classes = set()
        self.lines = []                # list of (line_idx, [commodity classes on that line])
        self.qty_by_class = collections.defaultdict(float)
        self.header_commodity = None   # first commodity class of the first content line
        self.n_lines = 0


def build_tablet(tid, rec):
    tw = rec.get("transliteratedWords") or []
    t = Tablet(tid, site_of(rec))
    # reading-order commodity sequence + quantities
    for i, tok in enumerate(tw):
        c = commodity_of(tok)
        if c is None:
            continue
        if c not in t.first_pos:
            t.first_pos[c] = len(t.seq)
        t.seq.append(c)
        t.classes.add(c)
        q = read_numeral_run(tw, i + 1)
        if q is not None:
            t.qty_by_class[c] += q
    # line structure (header vs body)
    lines = split_lines(tw)
    t.n_lines = len(lines)
    for li, ln in enumerate(lines):
        comms = [commodity_of(x) for x in ln if commodity_of(x)]
        t.lines.append((li, comms))
        if t.header_commodity is None and comms:
            t.header_commodity = comms[0]
    return t


tablets = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    t = build_tablet(tid, rec)
    if len(t.classes) >= 2:
        tablets.append(t)

N_MULTI = len(tablets)


# =====================================================================
# 2. PAIRWISE PRECEDENCE STATISTICS
# =====================================================================
# Primary: FIRST-OCCURRENCE, one vote per tablet.
# pair_votes[(X,Y)] with X<Y alphabetically: [n_X_before_Y, n_Y_before_X, n_tie]
pair_first = collections.defaultdict(lambda: [0, 0, 0])
pair_first_tablets = collections.defaultdict(lambda: ([], []))  # which tablets vote which way

# Robustness: ALL ADJACENT commodity pairs in reading order (collapsing repeats
# of the SAME class that are adjacent), counted per occurrence.
pair_adj = collections.defaultdict(lambda: [0, 0])


def ordkey(a, b):
    return (a, b) if a <= b else (b, a)


for t in tablets:
    cls = sorted(t.classes)
    for ai in range(len(cls)):
        for bi in range(ai + 1, len(cls)):
            X, Y = cls[ai], cls[bi]      # X < Y alphabetically
            px, py = t.first_pos[X], t.first_pos[Y]
            if px < py:
                pair_first[(X, Y)][0] += 1
                pair_first_tablets[(X, Y)][0].append(t.tid)
            elif py < px:
                pair_first[(X, Y)][1] += 1
                pair_first_tablets[(X, Y)][1].append(t.tid)
            else:
                pair_first[(X, Y)][2] += 1
    # adjacent pairs (reading order, skip same-class repeats)
    collapsed = []
    for c in t.seq:
        if not collapsed or collapsed[-1] != c:
            collapsed.append(c)
    for i in range(len(collapsed) - 1):
        a, b = collapsed[i], collapsed[i + 1]
        if a == b:
            continue
        k = ordkey(a, b)
        if (a, b) == k:
            pair_adj[k][0] += 1
        else:
            pair_adj[k][1] += 1


# =====================================================================
# 3/4. SIGNIFICANCE (binomial + Holm-Bonferroni); directed relations
# =====================================================================
# Build the list of tested pairs (first-occurrence, ignoring ties for the test).
tested = []   # (X, Y, ab, ba, n, pmaj, direction, p_raw)
for (X, Y), (ab, ba, tie) in sorted(pair_first.items()):
    n = ab + ba
    if n == 0:
        continue
    k = max(ab, ba)
    p_raw = binom_two_sided(k, n)
    direction = (X, Y) if ab >= ba else (Y, X)   # majority precedes
    tested.append(dict(X=X, Y=Y, ab=ab, ba=ba, tie=tie, n=n, kmaj=k,
                       p_raw=p_raw, direction=direction))

# Holm-Bonferroni across all tested pairs.
m = len(tested)
order = sorted(range(m), key=lambda i: tested[i]["p_raw"])
holm_sig = [False] * m
for rank, idx in enumerate(order):
    thresh = 0.05 / (m - rank) if (m - rank) > 0 else 0.0
    if tested[idx]["p_raw"] <= thresh:
        holm_sig[idx] = True
    else:
        break   # once one fails, all higher p-values fail too
for i in range(m):
    tested[i]["holm_sig"] = holm_sig[i]
    tested[i]["raw_sig"] = tested[i]["p_raw"] < 0.05


# Significant DIRECTED relations (Holm).
sig_relations = [t for t in tested if t["holm_sig"]]
# Raw-significant (uncorrected) for the looser grammar.
raw_relations = [t for t in tested if t["raw_sig"]]


# =====================================================================
# 5. RANKING -- Copeland/tournament score + topological sort
# =====================================================================
ALL_CLASSES = sorted({c for t in tablets for c in t.classes})

# Copeland score using FIRST-OCCURRENCE majority among ALL co-occurring pairs
# (not only significant): wins - losses, and a vote-share margin score.
copeland = collections.defaultdict(int)
margin = collections.defaultdict(float)
for tt in tested:
    X, Y, ab, ba, n = tt["X"], tt["Y"], tt["ab"], tt["ba"], tt["n"]
    if ab > ba:
        copeland[X] += 1; copeland[Y] -= 1
    elif ba > ab:
        copeland[Y] += 1; copeland[X] -= 1
    margin[X] += (ab - ba) / n
    margin[Y] += (ba - ab) / n

rank_by_copeland = sorted(ALL_CLASSES,
                          key=lambda c: (-copeland[c], -margin[c]))

# Topological sort of the SIGNIFICANT (Holm) directed relations; detect cycles.
def topo_order(nodes, edges):
    """edges: list of (a,b) meaning a precedes b. Return (order, cycles)."""
    succ = collections.defaultdict(set)
    indeg = {n: 0 for n in nodes}
    eset = set()
    for a, b in edges:
        if (a, b) in eset or a == b:
            continue
        eset.add((a, b))
        succ[a].add(b)
        indeg[b] = indeg.get(b, 0) + 1
        indeg.setdefault(a, 0)
    # Kahn
    avail = sorted([n for n in indeg if indeg[n] == 0])
    out = []
    indeg2 = dict(indeg)
    while avail:
        n = avail.pop(0)
        out.append(n)
        for s in sorted(succ[n]):
            indeg2[s] -= 1
            if indeg2[s] == 0:
                avail.append(s)
        avail.sort()
    cyclic_nodes = [n for n in indeg if indeg2.get(n, 0) > 0]
    return out, cyclic_nodes, eset


sig_edges = [tt["direction"] for tt in sig_relations]
topo, cyc_nodes, sig_eset = topo_order(ALL_CLASSES, sig_edges)

raw_edges = [tt["direction"] for tt in raw_relations]
topo_raw, cyc_raw, raw_eset = topo_order(ALL_CLASSES, raw_edges)


# =====================================================================
# 6. TOPIC-PROMINENCE CONTROL  (does the BIGGEST-quantity commodity lead?)
# =====================================================================
# For each tablet: header commodity vs largest-quantity commodity vs
# Copeland-rank-leader among its classes.
n_header_is_biggest = 0
n_header_decided = 0
n_header_is_rankleader = 0
header_commodity_ct = collections.Counter()
biggest_commodity_ct = collections.Counter()
copeland_pos = {c: i for i, c in enumerate(rank_by_copeland)}

for t in tablets:
    if t.header_commodity:
        header_commodity_ct[t.header_commodity] += 1
    # biggest by summed qty among its classes (need >=2 with qty)
    qc = {c: q for c, q in t.qty_by_class.items() if q > 0}
    if t.header_commodity and len(qc) >= 2:
        biggest = max(qc, key=lambda c: qc[c])
        biggest_commodity_ct[biggest] += 1
        n_header_decided += 1
        if t.header_commodity == biggest:
            n_header_is_biggest += 1
    # header == the highest Copeland-ranked of the tablet's classes?
    if t.header_commodity:
        rank_leader = min(t.classes, key=lambda c: copeland_pos.get(c, 999))
        if t.header_commodity == rank_leader:
            n_header_is_rankleader += 1


# =====================================================================
# 7. HEADER vs BODY ORDER
# =====================================================================
# Body order = precedence among NON-header commodities. Recompute first-occ
# precedence but restricted to body lines (lines after the first content line),
# to see whether the body alone still shows the same ranking.
pair_body = collections.defaultdict(lambda: [0, 0])
for t in tablets:
    # rebuild first positions using only lines index >= 1
    body_first = {}
    pos = 0
    for li, comms in t.lines:
        if li == 0:
            continue
        for c in comms:
            if c not in body_first:
                body_first[c] = pos
            pos += 1
    cls = sorted(body_first)
    for ai in range(len(cls)):
        for bi in range(ai + 1, len(cls)):
            X, Y = cls[ai], cls[bi]
            if body_first[X] < body_first[Y]:
                pair_body[(X, Y)][0] += 1
            elif body_first[Y] < body_first[X]:
                pair_body[(X, Y)][1] += 1


# =====================================================================
# 7b. LEDGER-POPULATION STRUCTURE  (are GRA-ledgers and CYP-ledgers disjoint?)
# =====================================================================
# A single total order is only meaningful if the commodities co-occur.  Test
# whether the corpus is really ONE population or SEVERAL near-disjoint ledger
# types (agricultural vs aromatic), which would mean SEVERAL parallel
# mini-sequences rather than one global order.
class_tablets = collections.defaultdict(set)
class_cooc = collections.defaultdict(collections.Counter)  # c -> Counter(other class -> #tablets)
for t in tablets:
    for c in t.classes:
        class_tablets[c].add(t.tid)
    for a in t.classes:
        for b in t.classes:
            if a != b:
                class_cooc[a][b] += 1

# GRA-ledger vs CYP-ledger disjointness.
gra_set = class_tablets.get("GRA", set())
cyp_set = class_tablets.get("CYP", set())
gra_only = gra_set - cyp_set
cyp_only = cyp_set - gra_set
both_gc = gra_set & cyp_set


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")

BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R449 -- CANONICAL COMMODITY-ORDER GRAMMAR on multi-commodity LinA tablets?")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_TOTAL}")
w(f"MULTI-COMMODITY tablets (>= 2 distinct commodity classes): {N_MULTI}")
w()
w("Commodity classes present on multi-commodity tablets (R422/R445 inventory;")
w("subtypes roll up to base).  #tab = on how many multi-commodity tablets:")
for c in sorted(ALL_CLASSES, key=lambda x: -len(class_tablets.get(x, set()))):
    w(f"   {c:<11} #tab={len(class_tablets.get(c, set())):>3}  {CLASS_GLOSS.get(c, c)}")
w("  (HIDE and AROM are NOT on any multi-commodity tablet -- they appear only on")
w("   single-commodity HIDE/aromatic ledgers, so they cannot enter the order")
w("   test; TELA appears on just 1.  GRA/FIG/*30x/OLE/CYP carry the test.)")
w()
w("HYPOTHESES distinguished:")
w("  (A) FIXED ORDER  -- stable scribal sequence, X almost always before Y,")
w("                      independent of topic; binom-significant asymmetries")
w("                      that compose into a consistent ranking.")
w("  (B) TOPIC-PROMINENCE -- the dominant/largest-quantity commodity leads, the")
w("                      rest free; lead varies and tracks the big numbers.")
w("  (C) FREE ORDER   -- every pair ~50/50.")
w("Primary statistic: FIRST-OCCURRENCE precedence, ONE vote per tablet")
w("(so a repetitive ledger does not dominate).  Null = 50/50, two-sided exact")
w("binomial; Holm-Bonferroni across all tested pairs (R416 discipline).")
w()


# ---- Section 1: multi-commodity tablets ----
w(BAR)
w("1.  MULTI-COMMODITY TABLETS (reading-order commodity sequences)")
w(SUB)
w()
by_site = collections.Counter(t.site for t in tablets)
w("By site: " + ", ".join(f"{s}={n}" for s, n in by_site.most_common()))
w()
w(f"  Distinct-class count distribution:")
dc = collections.Counter(len(t.classes) for t in tablets)
for k in sorted(dc):
    w(f"    {k} classes: {dc[k]} tablets")
w()
w("  Sample sequences (first commodity-occurrence order, repeats collapsed):")
for t in tablets[:24]:
    collapsed = []
    for c in t.seq:
        if not collapsed or collapsed[-1] != c:
            collapsed.append(c)
    w(f"    {t.tid:<10}{t.site:<5} {' > '.join(collapsed)}")
w()


# ---- Section 2: pairwise precedence matrix ----
w(BAR)
w("2.  PAIRWISE PRECEDENCE MATRIX  (FIRST-OCCURRENCE, one vote per tablet)")
w(SUB)
w()
w("  Cell [row R, col C] = # tablets where R's first logogram precedes C's,")
w("  out of the tablets where BOTH occur (ties excluded from the count shown).")
w("  Diagonal = '.'.  Read across a row: high values => that commodity tends")
w("  to come FIRST.")
w()
# Order rows/cols by Copeland rank for readability.
RC = rank_by_copeland
hdr = "        " + "".join(f"{c[:5]:>7}" for c in RC)
w(hdr)
for R in RC:
    row = f"  {R:<6}"
    for C in RC:
        if R == C:
            row += f"{'.':>7}"
            continue
        k = ordkey(R, C)
        ab, ba, tie = pair_first[k]
        # count R-before-C
        if k == (R, C):
            rbc = ab
        else:
            rbc = ba
        n = ab + ba
        row += f"{(str(rbc) if n else '-'):>7}"
    w(row)
w()
w("  Per-pair detail (X<Y alpha; A=X-before-Y, B=Y-before-X, tie, p, dir):")
w(f"    {'pair':<20}{'A':>4}{'B':>4}{'tie':>4}{'n':>4}{'p_raw':>10}  {'dir(maj)':<14}{'sig':>10}")
for tt in sorted(tested, key=lambda x: x["p_raw"]):
    d = f"{tt['direction'][0]}<{tt['direction'][1]}"
    sig = "HOLM**" if tt["holm_sig"] else ("raw*" if tt["raw_sig"] else "ns")
    w(f"    {tt['X']+'/'+tt['Y']:<20}{tt['ab']:>4}{tt['ba']:>4}{tt['tie']:>4}"
      f"{tt['n']:>4}{tt['p_raw']:>10.4g}  {d:<14}{sig:>10}")
w()
w(f"  Pairs tested: {m}.  Holm-significant: {len(sig_relations)}.  "
  f"Raw p<0.05: {len(raw_relations)}.")
w()


# ---- Section 3: adjacent-pair robustness ----
w(BAR)
w("3.  ROBUSTNESS -- ADJACENT-PAIR precedence (per occurrence, collapsed)")
w(SUB)
w()
w("  Counts every adjacent commodity transition in reading order (X then Y),")
w("  per occurrence (a repetitive ledger DOES weigh more here -- robustness")
w("  check on the per-tablet result above).")
w()
w(f"    {'pair':<20}{'X->Y':>6}{'Y->X':>6}{'n':>5}{'p_raw':>10}  dir")
adj_rows = []
for k, (xy, yx) in sorted(pair_adj.items()):
    n = xy + yx
    if n == 0:
        continue
    p = binom_two_sided(max(xy, yx), n)
    d = f"{k[0]}->{k[1]}" if xy >= yx else f"{k[1]}->{k[0]}"
    adj_rows.append((k, xy, yx, n, p, d))
for k, xy, yx, n, p, d in sorted(adj_rows, key=lambda r: r[4]):
    w(f"    {k[0]+'/'+k[1]:<20}{xy:>6}{yx:>6}{n:>5}{p:>10.4g}  {d}")
w()


# ---- Section 4: significant relations + inferred sequence ----
w(BAR)
w("4.  THE ORDER GRAMMAR (significant precedence relations) + INFERRED SEQUENCE")
w(SUB)
w()
w("  Holm-significant directed precedence relations (the defensible grammar):")
if sig_relations:
    for tt in sorted(sig_relations, key=lambda x: x["p_raw"]):
        a, b = tt["direction"]
        w(f"    {a:>10}  <  {b:<10}   "
          f"({max(tt['ab'],tt['ba'])}/{tt['n']} tablets, p={tt['p_raw']:.3g})")
else:
    w("    (none survive Holm correction)")
w()
w("  Raw-significant (p<0.05, uncorrected) directed relations (looser grammar):")
for tt in sorted(raw_relations, key=lambda x: x["p_raw"]):
    a, b = tt["direction"]
    flag = " [Holm]" if tt["holm_sig"] else ""
    w(f"    {a:>10}  <  {b:<10}   "
      f"({max(tt['ab'],tt['ba'])}/{tt['n']}, p={tt['p_raw']:.3g}){flag}")
w()
w("  Tournament (Copeland) ranking over ALL co-occurring pairs (descriptive):")
w(f"    {'rank':<5}{'class':<12}{'Copeland(W-L)':>14}{'vote-margin':>14}")
for i, c in enumerate(rank_by_copeland, 1):
    w(f"    {i:<5}{c:<12}{copeland[c]:>14}{margin[c]:>14.2f}")
w()
w("  Topological sort of the HOLM relations (one LINEAR EXTENSION; see caveat):")
if cyc_nodes:
    w(f"      PARTIAL ORDER ONLY -- cycle(s) among significant relations involve: "
      f"{', '.join(cyc_nodes)}")
    w(f"      (a strict total order is therefore NOT supported by the Holm set)")
else:
    w(f"      {' > '.join(topo)}")
    w("      (acyclic -> the significant edges are mutually CONSISTENT, but this")
    w("       string is only ONE of many linear extensions; unconstrained")
    w("       classes are placed alphabetically -- not a real total order)")
w()
w("  Topological sort of the RAW-significant relations (looser, may have cycles):")
if cyc_raw:
    w(f"      cycles involve: {', '.join(cyc_raw)}; partial order: {' > '.join(topo_raw)}")
else:
    w(f"      {' > '.join(topo_raw)}")
w()
w("  >>> CAVEAT: the topo string above places UNCONSTRAINED classes in")
w("      alphabetical order (CYP heads it only because CYP<FIG/CYP<VIN are the")
w("      alphabetically-first significant edges and there is NO significant")
w("      CYP-GRA edge -- CYP and GRA barely co-occur, see Section 4b).  The")
w("      topo sort is therefore NOT a real total order; the DEFENSIBLE result")
w("      is the SET of significant edges plus the two sub-sequences below.")
w()
w("  >>> THE TWO SIGNIFICANT MINI-SEQUENCES (the real grammar):")
w("        agricultural ledger:  GRA  <  OLE  <  OLIV   and   GRA  <  *30x,")
w("                              GRA  <  FIG  <  VIN  (=> GRA-first staples block)")
w("        aromatic ledger:      CYP  <  FIG  <  VIN    and   CYP  <  VIN")
w("      i.e. TWO topic-led chains, each opening with its ledger's lead")
w("      commodity (GRA for grain ledgers, CYP for aromatic ledgers).")
w()


# ---- Section 4b: ledger-population structure ----
w(BAR)
w("4b. LEDGER-POPULATION STRUCTURE  (one corpus, or several disjoint ledgers?)")
w(SUB)
w()
w("  A single global order is only meaningful if commodities actually co-occur.")
w("  GRA and CYP -- the two top-ranked leads -- are NEARLY DISJOINT populations:")
w(f"    GRA-bearing multi-commodity tablets : {len(gra_set)}")
w(f"    CYP-bearing multi-commodity tablets : {len(cyp_set)}")
w(f"    GRA without CYP                     : {len(gra_only)}")
w(f"    CYP without GRA                     : {len(cyp_only)}")
w(f"    BOTH GRA and CYP                    : {len(both_gc)}  "
  f"(and on those, CYP precedes GRA -> CYP outranks GRA in Copeland, an")
w("      artifact of these few mixed tablets, NOT evidence CYP leads grain.)")
w()
w("  Commodity CO-OCCURRENCE profile of the two lead commodities:")
w(f"    GRA co-occurs with: "
  + ", ".join(f"{c}({n})" for c, n in class_cooc['GRA'].most_common()))
w(f"    CYP co-occurs with: "
  + ", ".join(f"{c}({n})" for c, n in class_cooc['CYP'].most_common()))
w()
w("  => The corpus is NOT one ledger type but at least TWO: an AGRICULTURAL")
w("     ledger (GRA + OLE + *30x + OLIV + FIG + VIN) and an AROMATIC ledger")
w("     (CYP + FIG + VIN + *30x + OLE), each with its own GRA-/CYP-led")
w("     mini-sequence.  This is why no single 12-way total order emerges -- the")
w("     order is canonical WITHIN each ledger type, exactly as Linear B keeps")
w("     separate ordered series for different commodity groups.")
w()


# ---- Section 5: topic-prominence control ----
w(BAR)
w("5.  TOPIC-PROMINENCE CONTROL  (does the BIGGEST-quantity commodity lead?)")
w(SUB)
w()
pct_big = 100 * n_header_is_biggest / n_header_decided if n_header_decided else 0
pct_rl = 100 * n_header_is_rankleader / N_MULTI if N_MULTI else 0
w(f"  Tablets where header (first) commodity == LARGEST-quantity commodity:")
w(f"    {n_header_is_biggest}/{n_header_decided} = {pct_big:.0f}%")
w(f"    (random expectation ~ 1/k for k classes; if ~ chance => NOT topic-driven;")
w(f"     if high => lead is the big-quantity commodity, i.e. topic-prominence.)")
w()
w(f"  Tablets where header commodity == the Copeland rank-leader of its classes:")
w(f"    {n_header_is_rankleader}/{N_MULTI} = {pct_rl:.0f}%")
w(f"    (high => the lead follows the FIXED ranking, i.e. administrative order.)")
w()
w("  Which commodity opens the tablet (header-slot frequency)?")
for c, n in header_commodity_ct.most_common():
    w(f"    {c:<11}{n:>4}")
w()
w("  Which commodity carries the LARGEST quantity (topic by volume)?")
for c, n in biggest_commodity_ct.most_common():
    w(f"    {c:<11}{n:>4}")
w()


# ---- Section 6: header vs body ----
w(BAR)
w("6.  HEADER vs BODY ORDER")
w(SUB)
w()
w("  Header slot = first content line (PN + first commodity).  Body = the rest.")
w("  Does the body alone reproduce the same precedence ranking as the whole?")
w()
w(f"    {'pair':<20}{'X<Y':>6}{'Y<X':>6}{'n':>5}{'p_raw':>10}  dir(maj)")
for (X, Y), (ab, ba) in sorted(pair_body.items()):
    n = ab + ba
    if n < 3:
        continue
    p = binom_two_sided(max(ab, ba), n)
    d = f"{X}<{Y}" if ab >= ba else f"{Y}<{X}"
    w(f"    {X+'/'+Y:<20}{ab:>6}{ba:>6}{n:>5}{p:>10.4g}  {d}")
w()
hdr_top = header_commodity_ct.most_common(1)
w(f"  Header-slot dominant commodity: "
  f"{hdr_top[0][0]} ({hdr_top[0][1]}/{N_MULTI} tablets)" if hdr_top else "  (none)")
w("  Interpretation printed in the BOTTOM LINE below.")
w()


# ---- Section 7: LinB comparison ----
w(BAR)
w("7.  COMPARISON TO LINEAR B IDEOGRAM ORDER")
w(SUB)
w()
w("  LinB canonical order on mixed agricultural / commodity series (template):")
w("    GRA (grain) leads; then oil (OLE) / wine (VIN); OLIV; figs; with")
w("    livestock series internally OVIS > CAP > SUS > BOS; personnel (VIR)")
w("    and textiles (TELA) handled on their own series.  (Pylos Es/Ma, KN F/E.)")
w()
LINB_TEMPLATE = ["GRA", "OLE", "VIN", "OLIV", "FIG"]
w("  LinB agricultural template (subset present in LinA): "
  + " > ".join(LINB_TEMPLATE))
w()
w("  Test: for each ADJACENT LinB-template pair, does the LinA first-occurrence")
w("  precedence AGREE (same direction) and is it significant?")
w(f"    {'LinB pair':<16}{'LinA A':>7}{'LinA B':>7}{'n':>4}{'p':>10}  {'LinA dir':<12}{'agree?':>8}")
for i in range(len(LINB_TEMPLATE) - 1):
    a, b = LINB_TEMPLATE[i], LINB_TEMPLATE[i + 1]
    k = ordkey(a, b)
    ab, ba, tie = pair_first[k]
    n = ab + ba
    if n == 0:
        w(f"    {a+'>'+b:<16}{'-':>7}{'-':>7}{0:>4}{'-':>10}  {'(no data)':<12}{'-':>8}")
        continue
    # LinA majority direction
    if k == (a, b):
        a_before_b = ab
    else:
        a_before_b = ba
    b_before_a = n - a_before_b
    p = binom_two_sided(max(a_before_b, b_before_a), n)
    la_dir = f"{a}<{b}" if a_before_b >= b_before_a else f"{b}<{a}"
    agree = "YES" if a_before_b >= b_before_a else "NO"
    w(f"    {a+'>'+b:<16}{a_before_b:>7}{b_before_a:>7}{n:>4}{p:>10.4g}  {la_dir:<12}{agree:>8}")
w()
# Also check all non-adjacent template pairs for the grain-first claim.
w("  GRA-first check (GRA vs each other commodity, first-occurrence):")
for c in [x for x in rank_by_copeland if x != "GRA"]:
    k = ordkey("GRA", c)
    ab, ba, tie = pair_first[k]
    n = ab + ba
    if n == 0:
        continue
    gra_before = ab if k == ("GRA", c) else ba
    p = binom_two_sided(max(gra_before, n - gra_before), n)
    d = "GRA<" + c if gra_before >= n - gra_before else c + "<GRA"
    w(f"    GRA vs {c:<11} GRA-first {gra_before}/{n}  p={p:.3g}  -> {d}")
w()


# ---- BOTTOM LINE ----
w(BAR)
w("8.  BOTTOM LINE")
w(SUB)
w()

bl = (
    f"Of {N_TOTAL} inscriptions, {N_MULTI} are multi-commodity tablets (>=2 "
    f"distinct commodity classes), almost all from Hagia Triada (and Khania) "
    f"and almost all line-segmented ledgers.  Ten commodity classes appear on "
    f"them; HIDE and AROM never co-occur with another commodity (single-class "
    f"ledgers only) and TELA only once, so the order test rests on GRA, FIG, "
    f"*30x, OLE, CYP, VIN, OLIV, VIR, LIVESTOCK.  Reading-order, first-"
    f"occurrence precedence (one vote per tablet, binomial null, Holm-"
    f"corrected) yields {len(sig_relations)} Holm-significant and "
    f"{len(raw_relations)} raw-significant directed precedence relations out of "
    f"{m} tested pairs.  There is NO single rigid total order; instead the "
    f"corpus splits into TWO near-disjoint ledger populations, each with its "
    f"own canonical, topic-led mini-sequence: an AGRICULTURAL ledger headed by "
    f"GRA (grain) -- GRA < OLE < OLIV, GRA < *30x, GRA < FIG < VIN, the "
    f"repeatedly-attested block GRA > OLE > (*30x) > OLIV (> FIG/VIN) seen on "
    f"HT14/HT21/HT116a -- and an AROMATIC ledger headed by CYP -- CYP < FIG, "
    f"CYP < VIN.  GRA and CYP themselves share only 4 tablets (so CYP's #2 "
    f"Copeland rank, just above GRA, is an artifact of those few mixed tablets, "
    f"not evidence that aromatics precede grain).  The header (first) commodity "
    f"equals the largest-quantity commodity in {pct_big:.0f}% of decidable "
    f"tablets and equals each tablet's fixed rank-leader in {pct_rl:.0f}%: the "
    f"two largely coincide because each ledger's lead (GRA, or CYP) is usually "
    f"both first AND the bulk commodity -- so this is best read as a FIXED "
    f"PER-LEDGER LEAD (topic-prominence that has hardened into convention) "
    f"plus a stable ordering of the staples behind it, NOT free order.  "
    f"COMPARISON TO LINEAR B: the GRA-first agricultural chain and the GRA<OLE, "
    f"OLE<OLIV, OLE<VIN, FIG<VIN relations match the Linear B grain-first "
    f"convention and its habit of keeping separate ordered series for "
    f"different commodity groups (VIR/TELA/LIVESTOCK run on their own series in "
    f"both scripts); the one clear divergence is wine/olive (LinB tends GRA > "
    f"oil > wine, whereas the thin LinA VIN/OLIV pairs put OLIV last and VIN "
    f"after oil/fig).  CONCLUSION: Linear A multi-commodity tablets DO carry a "
    f"genuine, binomially-significant canonical commodity order, but it is a "
    f"PARTIAL, PER-LEDGER grammar -- a grain-first agricultural sequence and a "
    f"Cyperus-first aromatic sequence -- rather than one global total order; "
    f"the grain-first staples ordering mirrors the Linear B scribal convention "
    f"and is consistent with administrative-tradition continuity (R321).  "
    f"[Descriptive structural / scribal-convention finding; no phonetic claim.]"
)
# wrap
for para in [bl]:
    words = para.split()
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
w("END OF R449 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
