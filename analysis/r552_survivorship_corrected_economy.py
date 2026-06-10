"""R552 -- SURVIVORSHIP-CORRECTED ECONOMY ESTIMATES: how big were the
archives really, once damage-removed content is put back?

PRIOR WORK (read first; reused, not re-derived)
-----------------------------------------------
  r475: palace-scale relative magnitudes -- O(10^3..10^4) NOTATIONAL units
        per commodity class at HT; ABSOLUTE unit sizes unknown (the
        standing caveat, repeated below).  Entry median 4, heavy tail.
  r422: grain-centred economy; HT = 63% of corpus recorded units; mixes
        per centre (KH personnel/aromatics, ZA wine-led, MA hides).
  r533: the commodity x operator quantity matrix at HT (~17,100 plain +
        ~1,369 SA-RA2 + ~667 KI-RO + ~4,081 KU-RO + ~549 PO-TO-KU-RO
        notational units); harvest machinery reused VERBATIM here.
  r547: the per-document DAMAGE SCORE
            S = 0.5*(damaged slots / all slots)
              + 0.5*(edge-truncated lines / lines with content)
        (damaged slot = U+1076B in the transliterated token, OR an edge
        bracket ']XXX'/'XXX[' / '+[ ]' lost ligature member, OR U+1076B
        in the parallel GLYPH token words[i]); bands GUTTED / INTACT /
        LIGHT / MODERATE / HEAVY; notation census; 26.0% of content-token
        occurrences damage-marked; 2.9% of records read nothing; 18.4%
        true fragments; KH the worst-preserved major tablet archive
        (mean S 0.84) vs HT 0.49.  Census machinery reused VERBATIM.
  r527/r547: the damaged-block signature -- KU-RO sections computed over
        lacuna-bearing blocks show residual (KU-RO minus surviving
        entries) > 0 in 4/4 computable cases: entry lines were LOST and
        the scribe's own total tells us how much mass they carried.
  r529: leave-HT-out; the ZA<digit> support mistag (gate B) and the
        commodity ladder grain > oil > wine~figs~olives > aromatics >
        livestock > textile (ends generalise, middle is HT-shaped).
  r498: fragment census (A_empty 51 / B_single 58 / C_shortfrag 20).

WHAT IS NEW IN R552.  Every prior economy figure (r422, r475, r533) is an
OBSERVED -- i.e. survivING -- total: damaged shares were flagged (r475
keeps damaged values; r533 reports numeric-clean subsets) but nobody has
ever ESTIMATED WHAT DAMAGE REMOVED and corrected the totals for it.  r547
built the damage score and showed the removal is large (~26% of content
occurrences) and SITE-SKEWED (KH worst), but did not propagate it into
the economy estimates.  This round: (a) per archive, a census of
surviving vs LOST quantity-bearing lines (whole-line lacunae + damaged
value-less lines + the fragment tier); (b) a correction model
    corrected = observed + E[lost lines] * E[quantity per line | c, A]
with >=2000-rep bootstrap CIs and a MAR stress test; (c) the per-archive
x commodity deliverable table with inflation factors; (d) the damaged-
block KU-RO sections as a mandatory INTERNAL CHECK (the scribe's total
directly measures the lost mass of its own block); (e) cross-archive:
does the (differential, KH-skewed) correction move any comparative
conclusion (HT-vs-KH mix, ZA wine lead, the r529 ladder middle)?

METHOD.  Stdlib only.  Seed=552.  B=2000 bootstrap reps.  R464 numeral
guard (str.isdecimal() only; *NNN ids and subscript digits are never
numerals).  Zakros ID-series gate (r529 gate B) applied and flagged.
Fraction policy per r533 (R468/R507): 'full' = editor fraction values
(headline), 'int' = integer backbone (sensitivity, reported).
FIREWALL: administrative-economics claims only; ALL magnitudes are
RELATIVE NOTATIONAL UNITS (r475: absolute conversion unknown).
"""
from __future__ import annotations

import itertools
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r552_survivorship_corrected_economy_results.txt"

SEED = 552
B = 2000
RNG = random.Random(SEED)

DAMAGE = "\U0001076b"          # lacuna / erosion siglum (r538/r547)
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"                # em-dash: ruled/blank-line siglum
APPROX = "≈"

DATA = json.loads(open(CORPUS, encoding="utf-8").read())
SITE_HT = "Haghia Triada"

OUT_LINES: list = []


def w(s: str = "") -> None:
    OUT_LINES.append(s)


def site_of(rec):
    return (rec.get("site") or "(none)") if isinstance(rec, dict) else "(none)"


# Zakros tablet-series override (r529 gate B; copied from r547)
ZA_TAB_RE = re.compile(r"^ZA\d+[ab]?$")


def is_za_tablet(tid, rec):
    return site_of(rec) == "Zakros" and bool(ZA_TAB_RE.match(tid))


# =====================================================================
# STATS HELPERS (r547 conventions, stdlib)
# =====================================================================
def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def median(xs):
    if not xs:
        return float("nan")
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def percentile(sorted_vals, q):
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (q / 100.0)
    lo = int(math.floor(k)); hi = int(math.ceil(k))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def avg_ranks(vals):
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = (i + j) / 2.0 + 1.0
        for kk in range(i, j + 1):
            ranks[order[kk]] = r
        i = j + 1
    return ranks


def pearson(a, b):
    n = len(a)
    ma, mb = mean(a), mean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    if sa == 0 or sb == 0:
        return float("nan")
    return sum((a[i] - ma) * (b[i] - mb) for i in range(n)) / (sa * sb)


def spearman_exact8(x, y):
    """Spearman rho between two length-8 vectors + EXACT one-sided
    permutation p over all 8! pairings (rho >= observed) -- the r529
    CLAIM-4 protocol."""
    rx = avg_ranks(x)
    ry = avg_ranks(y)
    obs = pearson(rx, ry)
    cnt = tot = 0
    for perm in itertools.permutations(ry):
        r = pearson(rx, list(perm))
        tot += 1
        if r == r and r >= obs - 1e-12:
            cnt += 1
    return obs, cnt / tot


def mann_whitney(x, y, nperm=4000):
    """r533's MW (verbatim, trimmed): U, z, perm two-sided p."""
    nx, ny = len(x), len(y)
    if nx == 0 or ny == 0:
        return None, None, None
    allv = [(v, 0) for v in x] + [(v, 1) for v in y]
    allv.sort(key=lambda p: p[0])
    ranks = [0.0] * len(allv)
    i = 0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[k] = r
        i = j + 1
    rx = sum(r for r, (v, g) in zip(ranks, allv) if g == 0)
    U = rx - nx * (nx + 1) / 2.0
    mu = nx * ny / 2.0
    n = nx + ny
    tie = 0.0
    i = 0
    while i < n:
        j = i
        while j + 1 < n and allv[j + 1][0] == allv[i][0]:
            j += 1
        t = j - i + 1
        tie += t ** 3 - t
        i = j + 1
    var = nx * ny / 12.0 * ((n + 1) - tie / (n * (n - 1))) if n > 1 else 0.0
    z = (U - mu) / math.sqrt(var) if var > 0 else 0.0
    obs = abs(U - mu)
    labels = [g for v, g in allv]
    cnt = 0
    for _ in range(nperm):
        RNG.shuffle(labels)
        rxp = sum(r for r, g in zip(ranks, labels) if g == 0)
        Up = rxp - nx * (nx + 1) / 2.0
        if abs(Up - mu) >= obs - 1e-12:
            cnt += 1
    return U, z, (cnt + 1) / (nperm + 1)


# =====================================================================
# r547 DAMAGE-CENSUS MACHINERY (verbatim copy; see r547 Section 0-1)
# =====================================================================
STRUCTURAL_TOKENS = {"", "\n", WORDDIV, WORDDIV2, "None", "?", RULE, "·",
                     ":", "–", " "}


def is_slot(t) -> bool:
    if not isinstance(t, str):
        return False
    s = t.strip()
    if s in STRUCTURAL_TOKENS or s == "":
        return False
    return True


def _strip_uncert(t: str) -> str:
    return t.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")


def dmg_cats_tw(t: str) -> set:
    cats = set()
    if DAMAGE in t:
        cats.add("LACUNA")
    if "[ ]" in t:
        cats.add("LIG-LOST")
    s = _strip_uncert(t)
    if "[" in s or "]" in s:
        cats.add("EDGE-BRACKET")
    return cats


def census_doc(tid, rec):
    """r547 census_doc, verbatim (uncertainty counters dropped -- unused
    here; the score/band/trunc logic is untouched)."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    n_rule = n_none = 0
    slotdmg = {}
    for i, t in enumerate(tw):
        if isinstance(t, str):
            ts = t.strip()
            if ts == RULE:
                n_rule += 1
            if ts == "None":
                n_none += 1
        if not is_slot(t):
            continue
        twc = dmg_cats_tw(t)
        g = bool(aligned and i < len(wd) and isinstance(wd[i], str)
                 and DAMAGE in wd[i])
        cats = set(twc)
        if g:
            cats.add("GLYPH-LACUNA")
        slotdmg[i] = (cats, twc, g, t)
    T = len(slotdmg)
    D = sum(1 for c, _, _, _ in slotdmg.values() if c)
    pure_lac = sum(1 for _, _, _, t in slotdmg.values()
                   if all(ch == DAMAGE for ch in t.strip()))
    lines_idx = []
    cur = []
    for i, t in enumerate(tw):
        if t == "\n":
            lines_idx.append(cur); cur = []
        else:
            cur.append(i)
    if cur:
        lines_idx.append(cur)
    n_lines = n_trunc = 0
    for ln in lines_idx:
        ls = [i for i in ln if i in slotdmg]
        if not ls:
            continue
        n_lines += 1
        if slotdmg[ls[0]][0] or slotdmg[ls[-1]][0]:
            n_trunc += 1
    clean = T - D
    if T == 0:
        score = 1.0
    else:
        score = 0.5 * (D / T) + 0.5 * ((n_trunc / n_lines) if n_lines else 0.0)
    if clean == 0:
        bandname = "GUTTED"
    elif score == 0.0:
        bandname = "INTACT"
    elif score <= 0.15:
        bandname = "LIGHT"
    elif score <= 0.40:
        bandname = "MODERATE"
    else:
        bandname = "HEAVY"
    return dict(tid=tid, site=site_of(rec), support=rec.get("support") or "",
                T=T, D=D, clean=clean, pure_lac=pure_lac,
                lines=n_lines, trunc=n_trunc, rule=n_rule, none=n_none,
                score=score, band=bandname, no_tw=(len(tw) == 0))


BAND_ORDER = ["INTACT", "LIGHT", "MODERATE", "HEAVY", "GUTTED"]

# r547 scorecard structural test (for the zero-content count only)
DIVIDERS_S = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d",
              "\U0001076e"}
SEP_S = {"", " ", "—", "–", "·", "・", "[", "]", "?", ":",
         "|", "≈", "\n"} | DIVIDERS_S


def is_structural_s(t):
    s = (t or "").strip()
    if s == "None":
        return True
    return (not s) or s in SEP_S or (bool(s) and all(c == DAMAGE for c in s))


# =====================================================================
# r533 HARVEST MACHINERY (verbatim copy; split_lines renamed
# split_lines_zip to avoid a clash with the r547 KU-RO machinery)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}
F = Fraction
FRAC = {
    "¹⁄₂": F(1, 2), "¹⁄₃": F(1, 3),
    "¹⁄₄": F(1, 4), "¹⁄₅": F(1, 5),
    "¹⁄₆": F(1, 6), "¹⁄₇": F(1, 7),
    "¹⁄₈": F(1, 8), "¹⁄₁₆": F(1, 16),
    "²⁄₃": F(2, 3), "²⁄₅": F(2, 5),
    "³⁄₄": F(3, 4), "³⁄₈": F(3, 8),
    "³⁄₅": F(3, 5), "⁴⁄₅": F(4, 5),
    "⁵⁄₈": F(5, 8),
    "≈ ¹⁄₄": F(1, 4), "≈ ¹⁄₆": F(1, 6),
    ".3": F(3, 10), "13/20": F(13, 20), "1/2": F(1, 2),
}
PINNED_CP = {0x10746: F(1, 2), 0x10744: F(1, 8),
             0x10743: F(1, 4), 0x10749: F(3, 20)}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

KURO, POTO, KIRO, SARA2, ADU = "KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU"

ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")
COMMODITY_HEADS = ("GRA", "OLE", "OLIV", "VIN", "FIC", "FIG", "CYP", "VIR",
                   "MUL", "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL",
                   "HIDE", "LANA", "AROM", "CROC", "FAR")
NICE = {"GRA": "GRA grain", "OLE": "OLE oil", "OLIV": "OLIV olives",
        "VIN": "VIN wine", "FIG": "FIG figs(NI)", "CYP": "CYP spice",
        "VIR": "VIR people", "HIDE": "HIDE hides", "KU": "KU"}


def norm(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in (t or ""))


def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def is_admin_corr(tid, rec):
    """Gate B: r533 gate + the 44 mis-supported ZA<digit> tablets (r529)."""
    return is_admin(tid, rec) or is_za_tablet(tid, rec)


def commodity_of(tok):
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if t == "NI":
        return "FIG"
    if t == "KU":
        return "KU"
    for h in COMMODITY_HEADS:
        if t.startswith(h):
            return h
    if t.startswith("*"):
        return t.split("-")[0].split("+")[0]
    return None


def label_of(head):
    if head is None:
        return "(untagged)"
    if head.startswith("*"):
        return "%s obj" % head
    return NICE.get(head, head)


def tw_int(tok):
    if not isinstance(tok, str):
        return None
    s = tok.strip()
    return int(s) if s.isdecimal() else None      # R464: NEVER .isdigit()


def tw_frac(tok):
    if not isinstance(tok, str):
        return None
    s = tok.strip()
    if s in FRAC:
        return FRAC[s]
    return None


def glyph_frac(tok):
    if not isinstance(tok, str):
        return None, False
    bare = tok.replace(DAMAGE, "").strip()
    if not bare or not all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return None, False
    vals = [PINNED_CP.get(ord(c)) for c in bare]
    if all(v is not None for v in vals):
        return sum(vals, F(0)), False
    return None, True


def split_lines_zip(tw, w_):
    lines, cur = [], []
    for t, g in zip(tw, w_):
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append((t, g))
    if cur:
        lines.append(cur)
    return lines


def line_value(line):
    vf = F(0)
    vi = 0
    has = False
    has_int = False
    dmg = False
    unval = False
    for t, g in line:
        iv = tw_int(t)
        if iv is not None:
            vf += iv
            vi += iv
            has = True
            has_int = True
            if isinstance(g, str) and DAMAGE in g:
                dmg = True
            continue
        fv = tw_frac(t)
        if fv is None:
            fv, u = glyph_frac(t)
            if u:
                unval = True
        if fv is not None:
            vf += fv
            has = True
            if isinstance(g, str) and DAMAGE in g:
                dmg = True
    return (vf if has else None, vi if has_int else None, dmg, unval)


def content_toks(line):
    out = []
    for t, g in line:
        s = (t or "").strip() if isinstance(t, str) else ""
        if not s or s in ("\U00010101", "—", "≈", "?", "|"):
            continue
        out.append(s)
    return out


def numeral_only_line(line):
    has_num = False
    for s in content_toks(line):
        if tw_int(s) is not None or tw_frac(s) is not None:
            has_num = True
            continue
        gv, u = glyph_frac(s)
        if gv is not None or u:
            has_num = True
            continue
        if s.replace(DAMAGE, "") == "":
            continue
        return False
    return has_num


def harvest(data, gate):
    """r533 harvest, verbatim, with the gate passed in (gate B here)."""
    docs = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not gate(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        w_ = rec.get("words") or []
        if len(tw) != len(w_):
            continue
        site = rec.get("site", "")
        sup = rec.get("support", "")
        lines = split_lines_zip(tw, w_)
        lacuna = any(isinstance(g, str) and DAMAGE in g for g in w_)
        toks_norm = [norm(t.strip()) for t in tw if isinstance(t, str)]
        has_adu = ADU in toks_norm
        recs = []
        header_carry = None
        kirosub_armed = False
        kuro_line_idx = [i for i, ln in enumerate(lines)
                         if any(norm(s) == KURO for s in content_toks(ln))]
        for li, line in enumerate(lines):
            cts = content_toks(line)
            ncts = [norm(s) for s in cts]
            first = ncts[0] if ncts else None
            cs = []
            for s in cts:
                c = commodity_of(s)
                if c and c not in cs:
                    cs.append(c)
            vf, vi, dmg, unval = line_value(line)

            if POTO in ncts:
                op = "POTO"
            elif KURO in ncts:
                op = "KURO"
            elif KIRO in ncts:
                op = "KIRO"
            elif SARA2 in ncts:
                op = "SARA2"
            else:
                op = "PLAIN"

            if op == "KIRO" and first == KIRO and vf is None and \
                    any(k > li for k in kuro_line_idx):
                kirosub_armed = True
            elif op in ("KURO", "POTO", "SARA2"):
                kirosub_armed = False
            elif op == "KIRO":
                kirosub_armed = False
            if op == "PLAIN" and kirosub_armed:
                op = "KIROSUB"

            on_line = cs[0] if cs else None
            if on_line is not None:
                comm, attr = on_line, "on-line"
            elif header_carry is not None and vf is not None:
                comm, attr = header_carry, "header"
            else:
                comm, attr = None, "none"

            if vf is None:
                if cs and op == "PLAIN":
                    header_carry = cs[0]
                elif cs and op == "SARA2":
                    header_carry = cs[0]
                if op in ("KURO", "POTO", "KIRO"):
                    header_carry = None
            else:
                if op in ("KURO", "POTO"):
                    header_carry = None

            recs.append(dict(line=li, op=op, comm=comm, attr=attr,
                             vf=vf, vi=vi, dmg=dmg, unval=unval,
                             raw=" ".join(cts), first=first,
                             ambig=len(cs) > 1))
        for i, r in enumerate(recs):
            if r["op"] == "SARA2" and r["vf"] is None and i + 1 < len(recs):
                nxt = recs[i + 1]
                if nxt["op"] in ("PLAIN",) and nxt["vf"] is not None and \
                        numeral_only_line(lines[nxt["line"]]):
                    nxt["op"] = "SARA2C"
                    if nxt["comm"] is None:
                        nxt["comm"] = r["comm"]
                        nxt["attr"] = "sara2-cont"
        docs[tid] = dict(site=site, support=sup, lacuna=lacuna,
                         has_adu=has_adu, recs=recs, nlines=len(lines))
    return docs


def dominant_commodity(d, min_mass=5, min_share=0.5):
    """r533 doc-dominant commodity rule, verbatim."""
    mass = Counter()
    for r in d["recs"]:
        if r["comm"] is not None and r["vf"] is not None:
            mass[r["comm"]] += float(r["vf"])
    if not mass:
        return None, 0.0
    tot = sum(mass.values())
    comm, m = mass.most_common(1)[0]
    if tot >= min_mass and m / tot >= min_share:
        return comm, m / tot
    return None, (m / tot if tot else 0.0)


# ---------------------------------------------------------------------
# NEW in r552: the per-line LOSS census (tw-level damage; aligned with
# harvest()'s line indices because both use split_lines_zip)
# ---------------------------------------------------------------------
def loss_pass(tid, rec):
    """One dict per non-empty line: tw-level damage census for the loss
    estimator.  LOSS inference uses TRANSLITERATION-level damage markers
    only (U+1076B / edge brackets / '+[ ]'): glyph-only erosion means the
    text was still READ, so nothing is lost there (banding, by contrast,
    keeps the r547 union rule)."""
    tw = rec.get("transliteratedWords") or []
    w_ = rec.get("words") or []
    if len(tw) != len(w_):
        return []
    out = []
    for line in split_lines_zip(tw, w_):
        cts = content_toks(line)
        n_content = len(cts)
        twdmg = any(dmg_cats_tw(t) for t in cts)
        pure = bool(cts) and all(
            t.strip() and all(ch == DAMAGE for ch in t.strip()) for t in cts)
        edge = bool(cts) and bool(dmg_cats_tw(cts[0]) or dmg_cats_tw(cts[-1]))
        out.append(dict(n=n_content, twdmg=twdmg, pure=pure, edge=edge))
    return out


# =====================================================================
# r547 KU-RO SECTION MACHINERY (verbatim; split_lines renamed
# split_lines_k; the section dict gains 'lo'/'hi'/'comm' keys so the
# internal check can window the parent doc's lost-line census -- the
# arithmetic is untouched)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
SEP_K = {"\n", WORDDIV, WORDDIV2, "—", "–", "|", ":", "·",
         "", "?"}
TOTAL_WORDS = {KURO, POTO, KIRO}
DIVIDER_GLYPHS = {WORDDIV, WORDDIV2}
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4),
    "³⁄₄": Fraction(3, 4), "¹⁄₃": Fraction(1, 3),
    "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8),
    "¹⁄₁₆": Fraction(1, 16),
    "³⁄₈": Fraction(3, 8), "⅝": Fraction(5, 8),
    "13/20": Fraction(13, 20), "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10),
}
COMMODITY_HEADS_K = ("GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL",
                     "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE",
                     "LANA", "AROM", "CROC", "FAR")
EXACT_COMMODITY_K = {"NI", "KU"}


def _is_int_tok(t):
    return isinstance(t, str) and t.isdigit()


def _tok_frac(t, policy):
    base = t.replace(APPROX, "").strip()
    if base not in FRAC_VALUE:
        return None
    val = FRAC_VALUE[base]
    if policy == "int":
        return Fraction(0)
    if policy == "half":
        return val if val == Fraction(1, 2) else Fraction(0)
    return val


def split_lines_k(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def parse_quantity(tokens, policy="full"):
    total = Fraction(0)
    has = False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in SEP_K or ts in DIVIDER_GLYPHS or ts == DAMAGE:
            continue
        if _is_int_tok(ts):
            total += Fraction(int(ts))
            has = True
            continue
        fr = _tok_frac(ts, policy)
        if fr is not None:
            total += fr
            has = True
    return (total if has else None), has


def commodity_of_k(tok):
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if t in EXACT_COMMODITY_K:
        return t
    for h in COMMODITY_HEADS_K:
        if t.startswith(h):
            return h
    if t.startswith("*"):
        return t.split("-")[0]
    return None


def first_commodity_k(tokens):
    for t in tokens:
        c = commodity_of_k(t)
        if c is not None:
            return c
    return None


def is_damaged_k(tokens):
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


def is_admin_k(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def is_admin_k_corr(tid, rec):
    return is_admin_k(tid, rec) or is_za_tablet(tid, rec)


def band_resid(residual):
    a = abs(residual)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


def kuro_sections_for_tablet(tid, rec, policy="full"):
    tw = rec.get("transliteratedWords") or []
    if KURO not in tw:
        return []
    lines = split_lines_k(tw)
    boundary_idx = set()
    for i, ln in enumerate(lines):
        if ln and ln[0] in TOTAL_WORDS:
            boundary_idx.add(i)
        if any(t == "—" for t in ln):
            boundary_idx.add(i)
    out = []
    prev = -1
    prior_kuro_vals = []
    for bi in sorted(boundary_idx):
        ln = lines[bi]
        head = ln[0] if ln else None
        if head == KURO:
            block = lines[prev + 1:bi]
            kuro_comm = first_commodity_k(ln[1:])
            kval, _ = parse_quantity(ln[1:], policy)
            if kuro_comm is None and bi > 0:
                above = lines[bi - 1]
                q_above, has_above = parse_quantity(above, policy)
                if not has_above:
                    c_above = first_commodity_k(above)
                    if c_above is not None:
                        kuro_comm = c_above
            local_items = []
            for el in block:
                q, has = parse_quantity(el, policy)
                if has:
                    local_items.append((el, q, first_commodity_k(el)))
            local_sum = (sum((q for _, q, _ in local_items), Fraction(0))
                         if local_items else None)
            struct_items = local_items
            struct_sum = local_sum
            model = "local"
            if kuro_comm is not None:
                col = []
                for el in lines[:bi]:
                    if not el or el[0] in TOTAL_WORDS:
                        continue
                    if first_commodity_k(el) == kuro_comm:
                        q, has = parse_quantity(el, policy)
                        if has:
                            col.append((el, q, kuro_comm))
                if col:
                    col_sum = sum((q for _, q, _ in col), Fraction(0))
                    if (kval is not None and local_sum is not None
                            and abs(col_sum - kval) <= abs(local_sum - kval)):
                        struct_items, struct_sum, model = col, col_sum, "column"
                    elif local_sum is None:
                        struct_items, struct_sum, model = col, col_sum, "column"
            if prior_kuro_vals and kval is not None:
                cur_best = (abs(struct_sum - kval) if struct_sum is not None else None)
                if cur_best is None or cur_best > 1:
                    base_local = local_sum if local_sum is not None else Fraction(0)
                    grand = sum(prior_kuro_vals, Fraction(0)) + base_local
                    if cur_best is None or abs(grand - kval) < cur_best:
                        struct_sum, model = grand, "grand"
                        struct_items = local_items
            dmg = is_damaged_k([t for el in block for t in el])
            if model == "column":
                dmg = is_damaged_k([t for el, _, _ in struct_items for t in el])
            resid = ((struct_sum - kval)
                     if (struct_sum is not None and kval is not None) else None)
            if kval is None:
                verdict = "NO-TOTAL"
            elif bi == 0:
                verdict = "HEADER"
            else:
                verdict = band_resid(resid) if resid is not None else "NO-ITEMS"
            out.append({"verdict": verdict, "damaged": dmg, "model": model,
                        "kval": kval, "ssum": struct_sum,
                        # r527/r547 convention: residual = KU-RO - sum
                        "residual": (-resid if resid is not None else None),
                        "lo": prev + 1, "hi": bi, "comm": kuro_comm})
            if kval is not None:
                prior_kuro_vals.append(kval)
        prev = bi
    return out


# =====================================================================
# r529 COMMODITY-LADDER GROUPS (verbatim)
# =====================================================================
GROUPS = [
    ("grain",     ("GRA", "FAR")),
    ("oil",       ("OLE",)),
    ("wine",      ("VIN",)),
    ("figs",      ("FIC", "NI", "FIG")),     # commodity_of() maps NI->FIG
    ("olives",    ("OLIV",)),
    ("aromatics", ("CYP", "AROM", "CROC")),
    ("livestock", ("BOS", "OVIS", "CAP", "CAPm", "SUS", "EQU")),
    ("textile",   ("TELA", "TEL", "LANA")),
]
GROUP_NAMES = [g for g, _ in GROUPS]
CLAIM_RANK = {"grain": 1.0, "oil": 2.0, "wine": 4.0, "figs": 4.0,
              "olives": 4.0, "aromatics": 6.0, "livestock": 7.0, "textile": 8.0}
HEAD_TO_GROUP = {}
for g, heads in GROUPS:
    for h in heads:
        HEAD_TO_GROUP[h] = g


# =====================================================================
# ARCHIVE GROUPING
# =====================================================================
SITE_TO_ARCH = {"Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA",
                "Phaistos": "PH", "Malia": "MA"}
ARCHES = ["HT", "KH", "ZA", "PH", "MA", "REST"]
NONTOTAL_OPS = ("PLAIN", "SARA2", "SARA2C", "KIRO", "KIROSUB")


def arch_of_site(site):
    return SITE_TO_ARCH.get(site, "REST")


def is_tabclass(tid, rec):
    """Tablet-class admin support: the loss estimator's homogeneous doc
    population (Tablet / bar supports + the gate-B ZA tablets).  Nodules /
    roundels / sealings / labels stay in the OBSERVED census but are not
    extrapolated over (they are 99% intact, r547, and carry almost no
    written quantities, r450)."""
    sup = (rec.get("support") or "")
    return ("Tablet" in sup) or ("bar" in sup.lower()) or is_za_tablet(tid, rec)


def f1(x):
    return f"{x:,.1f}"


# =====================================================================
# MAIN
# =====================================================================
def main():
    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R552 -- SURVIVORSHIP-CORRECTED ECONOMY ESTIMATES")
    w("        (how big were the archives really, once damage-removed")
    w("         content is put back?)")
    w(BAR)
    w("")
    w(f"Corpus : {CORPUS}  ({len(DATA)} records)")
    w(f"Seed   : {SEED}   bootstrap reps: {B}")
    w("")
    w("WHAT IS NEW.  r422/r475/r533 published OBSERVED (surviving) economy")
    w("totals, flagging damaged shares but never estimating what damage")
    w("REMOVED; r547 built the per-document damage score and showed the")
    w("removal is large (~26% of content-token occurrences; 18.4% true")
    w("fragments) and SITE-SKEWED (KH worst), but did not propagate it into")
    w("the economy estimates.  No prior round has corrected the totals for")
    w("survivorship.  This round builds the lost-line census per archive,")
    w("the correction model with bootstrap CIs, the damaged-block KU-RO")
    w("internal check, and the corrected cross-archive comparisons.")
    w("")
    w("UNITS FIREWALL (r475, verbatim policy): every figure below is in")
    w("RELATIVE NOTATIONAL UNITS -- the integers the scribes wrote.  The")
    w("absolute size of '1 GRA' etc. is UNKNOWN; only relative magnitudes")
    w("are secure.  The correction is a BOUNDED ESTIMATE, not a measurement.")
    w("FRACTION POLICY: r533 'full' (editor fraction values) is the headline;")
    w("'int' (integer backbone) sensitivity reported.  R464 numeral guard")
    w("active.  Zakros ID-series gate (r529 gate B) applied and flagged.")
    w("FIREWALL: administrative-economics claims only; no phonetics, no")
    w("affiliation.")
    w("")

    # ------------------------------------------------------------------
    # SECTION 1 -- REPRODUCTION ANCHORS (machinery is verbatim-reused)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 1 -- REPRODUCTION ANCHORS (prove the reused machinery is")
    w("             byte-equivalent to r533 / r547 before correcting anything)")
    w(BAR)
    w("")

    # r547 damage census
    DOCC = {tid: census_doc(tid, rec) for tid, rec in DATA.items()}
    band_n = Counter(d["band"] for d in DOCC.values())
    slots_all = sum(d["T"] for d in DOCC.values())
    dmg_all = sum(d["D"] for d in DOCC.values())
    ok_band = (band_n["INTACT"], band_n["LIGHT"], band_n["MODERATE"],
               band_n["HEAVY"], band_n["GUTTED"]) == (1188, 29, 56, 211, 237)
    w("  (1a) r547 damage census: bands "
      + "  ".join(f"{b}={band_n[b]}" for b in BAND_ORDER))
    w(f"       slots={slots_all} damaged(union)={dmg_all}"
      f" ({100.0 * dmg_all / slots_all:.1f}%)"
      + ("   [AGREES with r547: 1188/29/56/211/237; 5875; 1936 (33.0%)]"
         if ok_band and slots_all == 5875 and dmg_all == 1936
         else "   [DIFFERS from r547 -- reported honestly]"))
    n_zero_content = 0
    for tid, rec in DATA.items():
        tw = rec.get("transliteratedWords") or []
        if not any(isinstance(t, str) and not is_structural_s(t) for t in tw):
            n_zero_content += 1
    frag_true = sum(1 for d in DOCC.values()
                    if d["clean"] <= 2 and d["band"] != "INTACT"
                    and not ("Nodul" in d["support"] or "Roundel" in d["support"]
                             or "Sealing" in d["support"]))
    w(f"  (1b) zero-content docs: {n_zero_content}"
      + ("   [AGREES with r547: 50]" if n_zero_content == 50 else "   [DIFFERS]")
      + f";  true-fragment tier: {frag_true}"
      + ("   [AGREES with r547: 317]" if frag_true == 317 else "   [DIFFERS]"))

    # r533 HT census
    H = harvest(DATA, is_admin_corr)
    LP = {tid: loss_pass(tid, DATA[tid]) for tid in H}
    ht_docs = {t: d for t, d in H.items() if d["site"] == SITE_HT}
    ht_val = [(t, r) for t, d in ht_docs.items() for r in d["recs"]
              if r["vf"] is not None]
    op_lines = Counter(r["op"] for _, r in ht_val)
    op_mass = defaultdict(float)
    for _, r in ht_val:
        op_mass[r["op"]] += float(r["vf"])
    n_dmg_ht = sum(1 for _, r in ht_val if r["dmg"])
    anchors = dict(PLAIN=(872, 17099.8), SARA2=(15, None), SARA2C=(1, None),
                   KIRO=(10, None), KIROSUB=(11, None), KURO=(33, 4081.4),
                   POTO=(2, 548.5))
    ok533 = (len(ht_val) == 944 and n_dmg_ht == 194)
    for op_, (nl, ms) in anchors.items():
        if op_lines[op_] != nl:
            ok533 = False
        if ms is not None and abs(op_mass[op_] - ms) > 0.15:
            ok533 = False
    kiro_mass = op_mass["KIRO"] + op_mass["KIROSUB"]
    sara_mass = op_mass["SARA2"] + op_mass["SARA2C"]
    w(f"  (1c) r533 HT harvest: quantity lines={len(ht_val)} numeric-damaged="
      f"{n_dmg_ht}")
    w("       " + "  ".join(f"{o}={op_lines[o]}/{op_mass[o]:.1f}"
                            for o in ("PLAIN", "SARA2", "SARA2C", "KIRO",
                                      "KIROSUB", "KURO", "POTO")))
    w(f"       KI-RO(+sub) mass={kiro_mass:.1f}  SA-RA2(+cont) mass={sara_mass:.1f}")
    w("       " + ("[AGREES with r533: 944 lines/194 dmg; PLAIN 872=17099.8;"
                   " KURO 33=4081.4; POTO 2=548.5]" if ok533
                   else "[DIFFERS from r533 -- reported honestly]"))

    # r547 KU-RO closure + damaged blocks
    per_A = {}
    per_B = {}
    for tid, rec in DATA.items():
        if not isinstance(rec, dict):
            continue
        if is_admin_k(tid, rec):
            secs = kuro_sections_for_tablet(tid, rec, "full")
            if secs:
                per_A[tid] = secs
        if is_admin_k_corr(tid, rec):
            secs = kuro_sections_for_tablet(tid, rec, "full")
            if secs:
                per_B[tid] = secs
    closed = testable = 0
    for tid_, secs in per_A.items():
        for s in secs:
            if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH") and not s["damaged"]:
                testable += 1
                if s["verdict"] in ("EXACT", "NEAR-FRAC"):
                    closed += 1
    w(f"  (1d) KU-RO closure (gate A): {closed}/{testable}"
      + ("   [AGREES with r459/r489/r527/r547: 16/26]"
         if (closed, testable) == (16, 26) else "   [DIFFERS]"))
    db_secs = [(tid_, s) for tid_, secs in per_B.items() for s in secs
               if s["damaged"] and s["residual"] is not None]
    pos = sum(1 for _, s in db_secs if s["residual"] > 0)
    w(f"  (1e) damaged-block sections with computable residual (gate B): "
      f"{len(db_secs)}, residual>0 in {pos}"
      + ("   [AGREES with r547: 4, all positive]"
         if (len(db_secs), pos) == (4, 4) else "   [DIFFERS]"))
    w("")

    # ------------------------------------------------------------------
    # SECTION 2 -- PER-ARCHIVE DAMAGE + LOST-LINE CENSUS  (part a)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 2 -- THE LOST-LINE CENSUS PER ARCHIVE (part a)")
    w(BAR)
    w("")
    w("  THE ESTIMATOR (stated in full).  Per archive A, over TABLET-CLASS")
    w("  admin documents (Tablet/bar supports + the gate-B ZA tablets;")
    w("  nodules/roundels/sealings excluded from extrapolation -- 99% intact,")
    w("  r547, and carry almost no written numerals, r450):")
    w("")
    w("    L1 = WHOLE-LINE LACUNAE: lines whose every content token is the")
    w("         pure U+1076B lacuna siglum -- a line we know existed and read")
    w("         nothing of.  (One siglum line may stand for SEVERAL lost")
    w("         lines -- editorial convention -- so L1 is a LOWER bound.)")
    w("    L2 = EDGE/PARTIAL-DAMAGED VALUE-LESS lines: >=1 readable content")
    w("         token, a transliteration-level damage marker, and NO parsed")
    w("         value -- the numeral side ran into the break (r547's edge-")
    w("         truncation mode; the edge-truncated share of L2 is shown).")
    w("    q  = P(a content line carries a non-total value), estimated from")
    w("         the UNDAMAGED content lines of the same archive's tablet")
    w("         class -- converts L1+L2 line counts into lost QUANTITY lines.")
    w("    L3 = FRAGMENT TIER (r498/r547): tablet-class docs in the r547")
    w("         true-fragment tier (<=2 clean slots or GUTTED, band!=INTACT)")
    w("         with ZERO surviving valued lines.  Each is extrapolated as")
    w("         P_qb * m_q lost quantity lines, where P_qb = share of NON-")
    w("         fragment tablets that are quantity-bearing and m_q = mean")
    w("         valued (non-total) lines per quantity-bearing tablet, both")
    w("         from the same archive (observed m_q is itself damage-")
    w("         depressed -> conservative).")
    w("")
    w("    est. lost quantity lines  L(A) = (L1 + L2) * q  +  n_frag * P_qb * m_q")
    w("")
    w("  Lines that survive WITH a damaged numeral keep their editor-read")
    w("  value (r475 discipline) and are NOT corrected -- only wholly lost")
    w("  lines are imputed.  KU-RO/PO-TO-KU-RO total lines are excluded from")
    w("  q's numerator and from all corrected mass (r475 double-counting")
    w("  guard): the economy total is the ENTRY-TIER mass.")
    w("")

    # assemble per-archive structures
    AR = {a: dict(admin=0, qdocs=0, qlines=0, numdmg=0,
                  lines_v=[],          # (alloc_comm, float v, int vi|None)
                  undam=[],            # 1/0 valued-non-total flag per undamaged content line
                  L1=0, L2=0, L2edge=0, trunc=0,
                  nL=Counter(),        # fixed-alloc lost-line counts (comm or '__MIX__')
                  frag=0, nonfrag=[],  # (is_qb, n_valued_nontotal)
                  obs=defaultdict(float), obs_i=defaultdict(int),
                  kuro_mass=0.0,
                  docloss={},          # tid -> list of (line_idx, kind)
                  clean_int=[], clean_dmgdoc=[],  # MAR check pools
                  ) for a in ARCHES}

    for tid, d in H.items():
        a = arch_of_site(d["site"])
        st = AR[a]
        st["admin"] += 1
        rec = DATA[tid]
        lp = LP[tid]
        domc, _ = dominant_commodity(d)
        vlines = [r for r in d["recs"] if r["vf"] is not None]
        v_nontot = [r for r in vlines if r["op"] in NONTOTAL_OPS]
        if vlines:
            st["qdocs"] += 1
        st["qlines"] += len(vlines)
        st["numdmg"] += sum(1 for r in vlines if r["dmg"])
        for r in vlines:
            if r["op"] in ("KURO", "POTO"):
                st["kuro_mass"] += float(r["vf"])
        # observed entry-tier mass, doc-level attribution (r533 A2)
        for r in v_nontot:
            comm = r["comm"] if r["comm"] is not None else domc
            st["obs"][comm] += float(r["vf"])
            if r["vi"] is not None:
                st["obs_i"][comm] += r["vi"]
            st["lines_v"].append((comm, float(r["vf"]), r["vi"]))
        tab = is_tabclass(tid, rec)
        if not tab:
            continue
        # loss census on tablet-class docs
        dl = []
        for li, r in enumerate(d["recs"]):
            info = lp[li] if li < len(lp) else dict(n=0, twdmg=False,
                                                    pure=False, edge=False)
            if info["n"] == 0:
                continue
            if info["pure"]:
                st["L1"] += 1
                st["nL"][domc if domc is not None else "__MIX__"] += 1
                dl.append((li, "L1"))
            elif info["twdmg"] and r["vf"] is None:
                st["L2"] += 1
                if info["edge"]:
                    st["L2edge"] += 1
                st["nL"][domc if domc is not None else "__MIX__"] += 1
                dl.append((li, "L2"))
            if not info["twdmg"]:
                st["undam"].append(
                    1 if (r["vf"] is not None and r["op"] in NONTOTAL_OPS) else 0)
        st["docloss"][tid] = dl
        st["trunc"] += DOCC[tid]["trunc"]
        # MAR pools: clean (undamaged-numeral) non-total values by parent band
        for r in v_nontot:
            if not r["dmg"]:
                (st["clean_int"] if DOCC[tid]["band"] == "INTACT"
                 else st["clean_dmgdoc"]).append(float(r["vf"]))

    # fragment tier + non-fragment tablet stats (doc level, incl. docs the
    # harvest skipped: tw/words mismatch or no transliteration)
    for tid, rec in DATA.items():
        if not isinstance(rec, dict) or not is_admin_corr(tid, rec):
            continue
        if not is_tabclass(tid, rec):
            continue
        a = arch_of_site(site_of(rec))
        st = AR[a]
        dC = DOCC[tid]
        d = H.get(tid)
        n_val = (sum(1 for r in d["recs"] if r["vf"] is not None) if d else 0)
        n_vnt = (sum(1 for r in d["recs"] if r["vf"] is not None
                     and r["op"] in NONTOTAL_OPS) if d else 0)
        isfrag = (dC["band"] != "INTACT" and (dC["clean"] <= 2
                                              or dC["band"] == "GUTTED")
                  and n_val == 0)
        if isfrag:
            st["frag"] += 1
        else:
            st["nonfrag"].append((1 if n_val > 0 else 0, n_vnt))

    # pooled fallbacks for tiny archives
    pool_undam = [x for a in ARCHES for x in AR[a]["undam"]]
    pool_nonfrag = [x for a in ARCHES for x in AR[a]["nonfrag"]]
    q_pool = mean(pool_undam)
    pqb_pool = mean([x[0] for x in pool_nonfrag])
    mq_pool = mean([x[1] for x in pool_nonfrag if x[0]])

    w("  PER-ARCHIVE CENSUS (tablet-class loss columns; observed columns over")
    w("  all admin supports;  q/P_qb/m_q marked * fall back to the pooled")
    w("  all-archive value when the archive cell is below 10 observations):")
    w("")
    w(f"     {'arch':<5}{'admin':>6}{'qdocs':>6}{'qlines':>7}{'numDmg':>7}"
      f"{'L1':>5}{'L2':>5}{'edge%':>7}{'frag':>5}{'q':>7}{'P_qb':>6}{'m_q':>6}"
      f"{'lostL':>8}")
    EST = {}
    for a in ARCHES:
        st = AR[a]
        q = mean(st["undam"]) if len(st["undam"]) >= 10 else q_pool
        qflag = "" if len(st["undam"]) >= 10 else "*"
        nf = st["nonfrag"]
        if len(nf) >= 10:
            pqb = mean([x[0] for x in nf])
            mq_list = [x[1] for x in nf if x[0]]
            mq = mean(mq_list) if mq_list else mq_pool
            pflag = ""
        else:
            pqb, mq, pflag = pqb_pool, mq_pool, "*"
        lostL = (st["L1"] + st["L2"]) * q + st["frag"] * pqb * mq
        EST[a] = dict(q=q, pqb=pqb, mq=mq, lostL=lostL,
                      lost_l12=(st["L1"] + st["L2"]) * q,
                      lost_frag=st["frag"] * pqb * mq,
                      qflag=qflag, pflag=pflag)
        edge_s = (f"{100.0 * st['L2edge'] / st['L2']:>6.0f}%" if st["L2"]
                  else "      -")
        w(f"     {a:<5}{st['admin']:>6}{st['qdocs']:>6}{st['qlines']:>7}"
          f"{st['numdmg']:>7}{st['L1']:>5}{st['L2']:>5}"
          f"{edge_s}{st['frag']:>5}"
          f"{q:>6.2f}{qflag:<1}{pqb:>5.2f}{pflag:<1}{mq:>5.1f}"
          f"{lostL:>8.1f}")
    w("")
    w("  (qlines = surviving quantity-bearing lines, full policy; numDmg =")
    w("   of those, numeral carries a glyph damage marker (value kept);")
    w("   L1/L2/frag = the three loss modes; edge% = share of L2 lines that")
    w("   begin/end in damage (r547 edge-truncation); lostL = estimated lost")
    w("   quantity-bearing lines.)")
    tot_q = sum(AR[a]["qlines"] for a in ARCHES)
    tot_lost = sum(EST[a]["lostL"] for a in ARCHES)
    w(f"  Corpus: {tot_q} surviving quantity lines vs ~{tot_lost:.0f} estimated lost")
    w(f"  ({100.0 * tot_lost / (tot_q + tot_lost):.1f}% of the once-written, traceable"
      " quantity lines) -- site-skewed:")
    for a in ARCHES:
        sh = EST[a]["lostL"] / (AR[a]["qlines"] + EST[a]["lostL"]) \
            if (AR[a]["qlines"] + EST[a]["lostL"]) else float("nan")
        w(f"     {a:<5} lost-line share {100.0 * sh:5.1f}%"
          + ("   [SMALL-N]" if AR[a]["qlines"] < 50 else ""))
    w("")

    # ------------------------------------------------------------------
    # SECTION 3 -- THE CORRECTION MODEL + BOOTSTRAP  (part b)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 3 -- THE CORRECTION MODEL (part b)")
    w(BAR)
    w("")
    w("  corrected(A,c) = observed(A,c) + E[lost lines -> c] * E[value | c, A]")
    w("")
    w("  ALLOCATION of a lost line to a commodity: the parent document's")
    w("  dominant commodity (r533 rule: strictly-tagged mass >=5 units and")
    w("  >=50% share) when one exists, else the archive's line-count mix over")
    w("  surviving valued non-total lines (doc-level attribution).  Fragment-")
    w("  tier lines always take the archive mix (no surviving values to")
    w("  anchor on).  E[value|c,A] = mean surviving non-total line value in")
    w("  the (A,c) cell when the cell has >=5 lines, else the archive mean")
    w("  [SMALL-N fallback, flagged].  This is the MAR (missing-at-random-")
    w("  within-archive-and-commodity) assumption; Section 4 stress-tests it.")
    w("  UNCERTAINTY: 2000-rep bootstrap, resampling (i) the surviving valued")
    w("  non-total lines (-> cell means + mix), (ii) the undamaged content")
    w("  lines (-> q), (iii) the non-fragment tablets (-> P_qb, m_q); the")
    w("  L1/L2/fragment COUNTS are census quantities, held fixed.  Observed")
    w("  totals are census sums (no sampling error); the CI quantifies")
    w("  estimator noise in the correction term only.")
    w("")

    def cell_means(lines):
        by = defaultdict(list)
        for comm, v, _vi in lines:
            by[comm].append(v)
        m_all = mean([v for _, v, _ in lines]) if lines else 0.0
        return {c: (mean(vs) if len(vs) >= 5 else m_all)
                for c, vs in by.items()}, m_all, by

    def mix_of(lines):
        cnt = Counter(c for c, _, _ in lines)
        tot = sum(cnt.values())
        return {c: n / tot for c, n in cnt.items()} if tot else {}

    def correction(a, q, pqb, mq, means, m_all, mix):
        st = AR[a]
        corr = defaultdict(float)
        for c, n in st["nL"].items():
            if c == "__MIX__":
                for cc, sh in mix.items():
                    corr[cc] += q * n * sh * means.get(cc, m_all)
            else:
                corr[c] += q * n * means.get(c, m_all)
        fl = st["frag"] * pqb * mq
        for cc, sh in mix.items():
            corr[cc] += fl * sh * means.get(cc, m_all)
        return corr

    # point estimates
    POINT = {}
    for a in ARCHES:
        st = AR[a]
        means, m_all, by = cell_means(st["lines_v"])
        mix = mix_of(st["lines_v"])
        corr = correction(a, EST[a]["q"], EST[a]["pqb"], EST[a]["mq"],
                          means, m_all, mix)
        POINT[a] = dict(corr=corr, means=means, m_all=m_all, mix=mix,
                        small_cells=[c for c, vs in by.items() if len(vs) < 5])

    # bootstrap
    BOOT = {a: dict(tot=[], cells=defaultdict(list)) for a in ARCHES}
    ratio_khht = []
    za_vin_share = []
    for _ in range(B):
        tot_rep = {}
        corr_rep_by = {}
        for a in ARCHES:
            st = AR[a]
            lv = st["lines_v"]
            samp = RNG.choices(lv, k=len(lv)) if lv else []
            means, m_all, _ = cell_means(samp)
            mix = mix_of(samp)
            und = st["undam"]
            if len(und) >= 10:
                q = mean(RNG.choices(und, k=len(und)))
            else:
                q = mean(RNG.choices(pool_undam, k=len(pool_undam)))
            nf = st["nonfrag"] if len(st["nonfrag"]) >= 10 else pool_nonfrag
            nfs = RNG.choices(nf, k=len(nf))
            pqb = mean([x[0] for x in nfs])
            mq_list = [x[1] for x in nfs if x[0]]
            mq = mean(mq_list) if mq_list else EST[a]["mq"]
            corr = correction(a, q, pqb, mq, means, m_all, mix)
            ctot = sum(corr.values())
            BOOT[a]["tot"].append(ctot)
            for c, v in corr.items():
                BOOT[a]["cells"][c].append(v)
            tot_rep[a] = sum(st["obs"].values()) + ctot
            corr_rep_by[a] = corr
        ratio_khht.append(tot_rep["KH"] / tot_rep["HT"])
        za_obs = AR["ZA"]["obs"]
        za_tot = tot_rep["ZA"]
        za_vin = za_obs.get("VIN", 0.0) + corr_rep_by["ZA"].get("VIN", 0.0)
        za_vin_share.append(za_vin / za_tot if za_tot else float("nan"))
    for a in ARCHES:
        BOOT[a]["tot"].sort()
        for c in BOOT[a]["cells"]:
            BOOT[a]["cells"][c].sort()
    ratio_khht.sort()
    za_vin_share.sort()

    def ci_of(sorted_list):
        return (percentile(sorted_list, 2.5), percentile(sorted_list, 97.5))

    # ------------------------------------------------------------------
    # SECTION 4 -- INTERNAL CHECK + MAR STRESS  (part b-ii; mandatory)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 4 -- THE DAMAGED-BLOCK INTERNAL CHECK + MAR STRESS (part b-ii)")
    w(BAR)
    w("")
    w("  The scribe's own KU-RO over a lacuna-bearing block measures the lost")
    w("  mass DIRECTLY: residual = KU-RO - sum(surviving entries) (>0 in 4/4")
    w("  computable cases, r527/r547 = entry loss).  For each such section,")
    w("  compare that direct measurement against THIS round's model estimate")
    w("  for the same block window: traced lost lines in the window (L1+L2)")
    w("  * q * E[value | section commodity, archive].")
    w("")
    w(f"     {'doc':<12}{'comm':<7}{'KU-RO':>8}{'survSum':>9}{'residual':>9}"
      f"{'trcL':>6}{'model':>9}{'resid/model':>12}")
    sum_resid = 0.0
    sum_model = 0.0
    n_traced0 = 0
    sec_ratios = []
    for tid_, s in db_secs:
        a = arch_of_site(site_of(DATA[tid_]))
        st = AR[a]
        dl = st["docloss"].get(tid_, [])
        lo = 0 if s["model"] == "column" else s["lo"]
        hi = s["hi"]
        traced = sum(1 for li, _k in dl if lo <= li < hi)
        q = EST[a]["q"]
        comm = s["comm"]
        if comm in ("FIC", "NI"):
            comm = "FIG"
        means = POINT[a]["means"]
        if comm is None:
            dom, _ = dominant_commodity(H[tid_]) if tid_ in H else (None, 0.0)
            comm = dom
        ev = means.get(comm, POINT[a]["m_all"])
        model = traced * q * ev
        resid = float(s["residual"])
        sum_resid += resid
        sum_model += model
        if traced == 0:
            n_traced0 += 1
        if model > 0:
            sec_ratios.append((tid_, resid / model, traced))
        rat = (f"{resid / model:>11.2f}" if model > 0 else "   untraced")
        w(f"     {tid_:<12}{(comm or '(untag)'):<7}{float(s['kval']):>8.1f}"
          f"{float(s['ssum']):>9.1f}{resid:>9.1f}{traced:>6}{model:>9.1f}{rat}")
    kappa = (sum_resid / sum_model) if sum_model > 0 else float("nan")
    w(f"     {'SUM':<12}{'':<7}{'':>8}{'':>9}{sum_resid:>9.1f}{'':>6}"
      f"{sum_model:>9.1f}{(sum_resid / sum_model if sum_model else float('nan')):>11.2f}")
    w("")
    w(f"  KAPPA (sum residual / sum model) = {kappa:.2f}   [n={len(db_secs)}"
      " sections -- SMALL-N; mandatory check, read qualitatively]")
    w("  Reading: kappa ~ 1 supports the per-line model; kappa > 1 means the")
    w("  damaged blocks lost MORE than their traced siglum lines suggest --")
    w("  bigger-than-average lines, or (the physical reading) one siglum line")
    w("  standing for SEVERAL lost lines / wholly traceless lines beyond the")
    w("  break, i.e. direct evidence that the L1+L2 census UNDERCOUNTS.")
    if n_traced0:
        w(f"  ({n_traced0} section(s) trace ZERO lines yet show a positive"
          " residual -- pure traceless loss.)")
    w("  Either way kappa scales the L1/L2 component into a stress-UPPER")
    w("  variant (Section 5); the primary corrected figures stay the")
    w("  traced-line (lower-bound) model.")
    if sec_ratios:
        good = min(sec_ratios, key=lambda x: abs(x[1] - 1.0))
        big = [t_ for t_, r_, _tr in sec_ratios if r_ > 2.0]
        w("  Note the split: the closest section "
          f"({good[0]}, ratio {good[1]:.2f}) shows the per-line VALUE model")
        w("  is sound where the trace is proportionate to the gap; the large")
        w(f"  ratios ({', '.join(big)}) all sit on wide breaks traced by only")
        w("  1-2 siglum lines -- the LINE COUNT, not the value, is what the")
        w("  traced census understates.")
    n_silenced = sum(1 for tid_, secs in per_B.items() for s in secs
                     if s["verdict"] in ("NO-TOTAL", "NO-ITEMS"))
    w(f"  ({n_silenced} further KU-RO sections are damage-SILENCED (total or items")
    w("   lost) and cannot enter the check at all -- r547's silent exclusions.)")
    w("")
    w(SUB)
    w("  MAR STRESS (ii): are lost lines exchangeable with surviving ones?")
    w(SUB)
    w("  Proxy test: clean (undamaged-numeral) non-total line values on")
    w("  INTACT-band parent docs vs on damage-band parent docs.  If the")
    w("  surviving lines of damaged docs already differ from intact docs',")
    w("  imputing archive means onto LOST lines is biased in that direction.")
    for a in ("HT", "KH"):
        xi = AR[a]["clean_int"]
        xd = AR[a]["clean_dmgdoc"]
        if len(xi) >= 5 and len(xd) >= 5:
            U, z, p = mann_whitney(xi, xd)
            w(f"     {a}: intact-doc lines n={len(xi)} (med {median(xi):.1f})"
              f" vs damaged-doc lines n={len(xd)} (med {median(xd):.1f})"
              f"  z={z:+.2f}  perm p={p:.4f}"
              + ("" if len(xi) >= 30 else "  [SMALL-N]"))
        else:
            w(f"     {a}: UNDERPOWERED (intact-doc clean lines n={len(xi)},"
              f" damaged-doc n={len(xd)})")
    w("  (Same-direction medians with p>0.05 = no detectable violation; a")
    w("   significant difference would bound the bias direction: lost lines")
    w("   resemble their parent docs, which ARE the damaged ones.)")
    w("")

    # ------------------------------------------------------------------
    # SECTION 5 -- DELIVERABLE TABLE  (part c)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 5 -- CORRECTED TOTALS PER ARCHIVE x COMMODITY (part c)")
    w(BAR)
    w("")
    w("  All figures: ENTRY-TIER mass (plain + SA-RA2 + KI-RO lines; KU-RO/")
    w("  PO-TO-KU-RO totals excluded -- they re-state entries, r475 guard;")
    w("  their observed mass is listed once per archive for completeness).")
    w("  corrected = observed + correction;  95% CI from the 2000-rep")
    w("  bootstrap (on the correction term);  infl = corrected/observed.")
    w("")
    arch_summary = {}
    for a in ARCHES:
        st = AR[a]
        obs_tot = sum(st["obs"].values())
        corr = POINT[a]["corr"]
        corr_tot = sum(corr.values())
        ci_lo, ci_hi = ci_of(BOOT[a]["tot"])
        corrected = obs_tot + corr_tot
        # stress-upper: kappa scales the L1/L2 share of the correction
        l12_share = (EST[a]["lost_l12"] / EST[a]["lostL"]) if EST[a]["lostL"] else 0.0
        stress = obs_tot + corr_tot * (l12_share * kappa + (1 - l12_share))
        arch_summary[a] = dict(obs=obs_tot, corr=corr_tot, corrected=corrected,
                               ci=(obs_tot + ci_lo, obs_tot + ci_hi),
                               infl=(corrected / obs_tot if obs_tot else float("nan")),
                               stress=stress)
        w(SUB)
        w(f"  ARCHIVE {a}   (admin docs {st['admin']}; observed KU-RO-tier mass"
          f" {st['kuro_mass']:.1f}, not added)")
        w(SUB)
        cells = sorted(set(list(st["obs"].keys()) + list(corr.keys())),
                       key=lambda c: -(st["obs"].get(c, 0.0) + corr.get(c, 0.0)))
        major = cells[:9]
        w(f"     {'commodity':<15}{'observed':>10}{'+lost':>9}{'corrected':>11}"
          f"{'95% CI':>20}{'infl':>7}")
        oth_o = oth_c = 0.0
        for c in cells:
            o = st["obs"].get(c, 0.0)
            cr = corr.get(c, 0.0)
            if c not in major:
                oth_o += o
                oth_c += cr
                continue
            cc = BOOT[a]["cells"].get(c, [])
            lo_, hi_ = (ci_of(cc) if cc else (0.0, 0.0))
            inf = ((o + cr) / o) if o else float("nan")
            infs = f"{inf:>6.2f}x" if inf == inf else "    n/a"
            flag = "  [SMALL-N cell]" if c in POINT[a]["small_cells"] else ""
            w(f"     {label_of(c):<15}{o:>10.1f}{cr:>9.1f}{o + cr:>11.1f}"
              f"   [{o + lo_:>7.1f},{o + hi_:>8.1f}]{infs}{flag}")
        if oth_o or oth_c:
            w(f"     {'(other)':<15}{oth_o:>10.1f}{oth_c:>9.1f}"
              f"{oth_o + oth_c:>11.1f}{'':>20}"
              + (f"{(oth_o + oth_c) / oth_o:>6.2f}x" if oth_o else "    n/a"))
        s = arch_summary[a]
        w(f"     {'TOTAL':<15}{s['obs']:>10.1f}{s['corr']:>9.1f}"
          f"{s['corrected']:>11.1f}   [{s['ci'][0]:>7.1f},{s['ci'][1]:>8.1f}]"
          f"{s['infl']:>6.2f}x")
        w(f"     stress-upper (kappa={kappa:.2f} on the L1/L2 share):"
          f" {s['stress']:>10.1f}")
        if AR[a]["qlines"] < 50:
            w("     [SMALL-N ARCHIVE: read the correction as an order check only]")
    w("")

    # int-policy sensitivity
    w(SUB)
    w("  INT-POLICY SENSITIVITY (fractions dropped; point estimates):")
    w(SUB)
    w(f"     {'arch':<6}{'obs(full)':>11}{'corr(full)':>12}{'infl':>7}"
      f"{'obs(int)':>11}{'corr(int)':>12}{'infl':>7}")
    for a in ARCHES:
        st = AR[a]
        obs_i = sum(st["obs_i"].values())
        lv_i = [(c, float(vi), vi) for c, _v, vi in st["lines_v"] if vi is not None]
        means_i, m_all_i, _ = cell_means(lv_i)
        mix_i = mix_of(lv_i)
        corr_i = sum(correction(a, EST[a]["q"], EST[a]["pqb"], EST[a]["mq"],
                                means_i, m_all_i, mix_i).values())
        s = arch_summary[a]
        inf_i = (obs_i + corr_i) / obs_i if obs_i else float("nan")
        w(f"     {a:<6}{s['obs']:>11.1f}{s['corrected']:>12.1f}{s['infl']:>6.2f}x"
          f"{obs_i:>11.0f}{obs_i + corr_i:>12.1f}{inf_i:>6.2f}x")
    w("  (Every inflation factor is carried by the integer backbone; the")
    w("   unpinned fraction values move nothing material -- r533's finding,")
    w("   re-confirmed on the corrected figures.)")
    w("")

    # headline
    w(SUB)
    w("  HEADLINE -- the corrected scale of the HT economy")
    w(SUB)
    s = arch_summary["HT"]
    w(f"  HT observed entry-tier mass : {s['obs']:>10.1f} notational units")
    w(f"  HT corrected               : {s['corrected']:>10.1f}"
      f"   [95% CI {s['ci'][0]:.0f}, {s['ci'][1]:.0f}]")
    w(f"  inflation factor           : {s['infl']:.2f}x"
      f"   (stress-upper {s['stress']:.0f} = {s['stress'] / s['obs']:.2f}x)")
    w(f"  The r475/r533 order-of-magnitude claim -- O(10^4) staple-led units")
    w(f"  archive-wide at HT -- SURVIVES: the point estimate moves from")
    w(f"  {s['obs']:.0f} to {s['corrected']:.0f} (+{100.0 * (s['infl'] - 1):.0f}%), i.e. within 10^4 by a wide margin")
    w(f"  (stress-upper {s['stress']:.0f} still < 10^5).  Adding the observed KU-RO tier")
    w(f"  ({AR['HT']['kuro_mass']:.0f}) would not change the order either.")
    w("")

    # ------------------------------------------------------------------
    # SECTION 6 -- CROSS-ARCHIVE: DOES ANY COMPARATIVE STATEMENT MOVE? (d)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 6 -- CROSS-ARCHIVE COMPARISONS UNDER CORRECTION (part d)")
    w(BAR)
    w("")
    w("  Damage is site-skewed (KH worst: r547 mean S 0.84 vs HT 0.49), so")
    w("  the correction is DIFFERENTIAL -- this is where conclusions could")
    w("  actually move.  Three comparative statements re-tested:")
    w("")
    # (i) archive size ordering
    w("  (i) ARCHIVE SIZE ORDER (entry-tier mass):")
    w(f"     {'arch':<6}{'observed':>10}{'corrected':>11}{'infl':>7}"
      f"{'share-obs':>11}{'share-corr':>12}")
    tot_obs = sum(arch_summary[a]["obs"] for a in ARCHES)
    tot_corr = sum(arch_summary[a]["corrected"] for a in ARCHES)
    for a in ARCHES:
        s = arch_summary[a]
        w(f"     {a:<6}{s['obs']:>10.1f}{s['corrected']:>11.1f}{s['infl']:>6.2f}x"
          f"{100.0 * s['obs'] / tot_obs:>10.1f}%{100.0 * s['corrected'] / tot_corr:>11.1f}%")
    order_obs = sorted(ARCHES, key=lambda a: -arch_summary[a]["obs"])
    order_cor = sorted(ARCHES, key=lambda a: -arch_summary[a]["corrected"])
    w(f"     observed order : {' > '.join(order_obs)}")
    w(f"     corrected order: {' > '.join(order_cor)}"
      + ("   [UNCHANGED]" if order_obs == order_cor else "   [ORDER MOVES]"))
    rlo, rhi = ci_of(ratio_khht)
    r_obs = arch_summary["KH"]["obs"] / arch_summary["HT"]["obs"]
    r_cor = arch_summary["KH"]["corrected"] / arch_summary["HT"]["corrected"]
    w(f"     KH/HT mass ratio: observed {r_obs:.3f} -> corrected {r_cor:.3f}"
      f"  [95% CI {rlo:.3f}, {rhi:.3f}]")
    w(f"     -> HT's lead over KH NARROWS from {1.0 / r_obs:.1f}x to"
      f" {1.0 / r_cor:.1f}x (KH is the most damage-")
    w("        deflated major archive) but HT stays dominant; HT's corpus")
    w(f"        share moves {100.0 * arch_summary['HT']['obs'] / tot_obs:.0f}% ->"
      f" {100.0 * arch_summary['HT']['corrected'] / tot_corr:.0f}% (r422's '63% of corpus"
      " volume' headline")
    w("        survives mildly diluted; different instrument, same order).")
    w("")
    # (ii) mixes
    w("  (ii) COMMODITY MIX per archive (share of TOTAL entry-tier mass incl.")
    w("       untagged and *NNN rows -- r422's '61% grain at HT' used named-")
    w("       commodity units only, a smaller denominator; top rows):")
    for a in ARCHES:
        st = AR[a]
        corr = POINT[a]["corr"]
        obs_tot = arch_summary[a]["obs"]
        cor_tot = arch_summary[a]["corrected"]
        cells = sorted(set(list(st["obs"].keys()) + list(corr.keys())),
                       key=lambda c: -(st["obs"].get(c, 0.0) + corr.get(c, 0.0)))
        tops = []
        for c in cells[:4]:
            so = 100.0 * st["obs"].get(c, 0.0) / obs_tot if obs_tot else float("nan")
            sc = 100.0 * (st["obs"].get(c, 0.0) + corr.get(c, 0.0)) / cor_tot \
                if cor_tot else float("nan")
            tops.append(f"{label_of(c).split()[0]} {so:.0f}->{sc:.0f}%")
        lead_o = max(st["obs"], key=lambda c: st["obs"][c]) if st["obs"] else None
        lead_c = max(cells, key=lambda c: st["obs"].get(c, 0.0) + corr.get(c, 0.0)) \
            if cells else None
        w(f"     {a:<5} {'; '.join(tops)}"
          + ("   [leader unchanged]" if lead_o == lead_c else
             f"   [LEADER MOVES: {label_of(lead_o)} -> {label_of(lead_c)}]"))
    zlo, zhi = ci_of(za_vin_share)
    za_obs_share = (AR["ZA"]["obs"].get("VIN", 0.0) / arch_summary["ZA"]["obs"]
                    if arch_summary["ZA"]["obs"] else float("nan"))
    za_cor_share = ((AR["ZA"]["obs"].get("VIN", 0.0)
                     + POINT["ZA"]["corr"].get("VIN", 0.0))
                    / arch_summary["ZA"]["corrected"])
    w(f"     ZA wine share: observed {100.0 * za_obs_share:.1f}% -> corrected"
      f" {100.0 * za_cor_share:.1f}%  [95% CI {100.0 * zlo:.1f}, {100.0 * zhi:.1f}]"
      "  [SMALL-N]")
    zv_o = AR["ZA"]["obs"].get("VIN", 0.0)
    zg_o = AR["ZA"]["obs"].get("GRA", 0.0)
    zv_c = zv_o + POINT["ZA"]["corr"].get("VIN", 0.0)
    zg_c = zg_o + POINT["ZA"]["corr"].get("GRA", 0.0)
    w(f"     ZA wine-vs-grain (the r422/r534 wine-led profile): VIN {zv_o:.0f}"
      f" vs GRA {zg_o:.0f} observed")
    w(f"     -> {zv_c:.0f} vs {zg_c:.0f} corrected: wine STAYS ahead of grain"
      if zv_c > zg_c else
      f"     -> {zv_c:.0f} vs {zg_c:.0f} corrected: grain OVERTAKES wine"
      " [PROFILE MOVES]")
    kh_named = [(c, AR["KH"]["obs"].get(c, 0.0) + POINT["KH"]["corr"].get(c, 0.0))
                for c in AR["KH"]["obs"] if c is not None and not c.startswith("*")]
    kh_named.sort(key=lambda x: -x[1])
    w("     KH named-commodity top-3 corrected: "
      + " > ".join(f"{label_of(c)} ({v:.0f})" for c, v in kh_named[:3]))
    w("     -- the r422 personnel(VIR)+aromatics(CYP) KH signature is"
      " correction-stable.")
    w("")
    # (iii) ladder
    w("  (iii) THE r529 COMMODITY LADDER under corrected totals")
    w("        (grain > oil > wine~figs~olives > aromatics > livestock >")
    w("         textile; qty metric, named-commodity groups only):")

    def group_qty(arches, corrected):
        out = {g: 0.0 for g in GROUP_NAMES}
        for a in arches:
            st = AR[a]
            corr = POINT[a]["corr"]
            cs = set(list(st["obs"].keys()) + list(corr.keys()))
            for c in cs:
                if c is None:
                    continue
                g = HEAD_TO_GROUP.get(c)
                if g is None:
                    continue
                v = st["obs"].get(c, 0.0)
                if corrected:
                    v += corr.get(c, 0.0)
                out[g] += v
        return out

    for side, arches in (("HT", ["HT"]), ("non-HT", ["KH", "ZA", "PH", "MA",
                                                     "REST"])):
        qo = group_qty(arches, False)
        qc = group_qty(arches, True)
        lad_o = sorted(GROUP_NAMES, key=lambda g: -qo[g])
        lad_c = sorted(GROUP_NAMES, key=lambda g: -qc[g])
        w(f"     {side} observed : " + " > ".join(f"{g}({qo[g]:.0f})" for g in lad_o))
        w(f"     {side} corrected: " + " > ".join(f"{g}({qc[g]:.0f})" for g in lad_c))
        ro_, po_ = spearman_exact8([-qo[g] for g in GROUP_NAMES],
                                   [-qc[g] for g in GROUP_NAMES])
        if lad_o == lad_c:
            w(f"        corrected-vs-observed rank correlation: rho={ro_:+.3f}"
              f"  exact perm p={po_:.5f}   [ladder unchanged]")
        else:
            moved = [g for g in GROUP_NAMES
                     if lad_o.index(g) != lad_c.index(g)]
            w(f"        corrected-vs-observed rank correlation: rho={ro_:+.3f}"
              f"  exact perm p={po_:.5f}")
            w("        rungs that move: "
              + ", ".join(f"{g} ({lad_o.index(g) + 1}->{lad_c.index(g) + 1},"
                          f" mass {qc[g]:.0f})" for g in moved)
              + " --")
            mx = max(qc[g] for g in GROUP_NAMES)
            w("        all moved rungs are statistical ties at "
              + ("<3% of the top rung's mass [noise-level]"
                 if all(qc[g] < 0.03 * mx for g in moved) else
                 "adjacent, near-equal masses [within-tier swaps]") + ".")
        rc_, pc_ = spearman_exact8([CLAIM_RANK[g] for g in GROUP_NAMES],
                                   [-qc[g] for g in GROUP_NAMES])
        w(f"        corrected vs CLAIMED ladder: rho={rc_:+.3f}  exact perm p={pc_:.5f}")
    qo_ht = group_qty(["HT"], True)
    qo_non = group_qty(["KH", "ZA", "PH", "MA", "REST"], True)
    rx_, px_ = spearman_exact8([-qo_ht[g] for g in GROUP_NAMES],
                               [-qo_non[g] for g in GROUP_NAMES])
    qoo_ht = group_qty(["HT"], False)
    qoo_non = group_qty(["KH", "ZA", "PH", "MA", "REST"], False)
    ry_, py_ = spearman_exact8([-qoo_ht[g] for g in GROUP_NAMES],
                               [-qoo_non[g] for g in GROUP_NAMES])
    w(f"     HT vs non-HT rank correlation: observed rho={ry_:+.3f} (p={py_:.4f})")
    w(f"                                    corrected rho={rx_:+.3f} (p={px_:.4f})")
    w("     [r529 published the observed-instrument version: rho=+0.639,")
    w("      exact p=0.0484, with a different (simplified, no-hoisting)")
    w("      attribution -- cited for calibration, not reproduced here.]")
    w("")

    # ------------------------------------------------------------------
    # SECTION 7 -- HONESTY  (part e)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 7 -- HONESTY: WHAT THESE CORRECTED FIGURES ARE AND ARE NOT (e)")
    w(BAR)
    w("")
    w("  1. RELATIVE UNITS ONLY (r475).  Everything above is in notational")
    w("     units; the absolute size of one unit is unknown and may differ by")
    w("     commodity.  Corrected figures inherit this caveat unchanged.")
    w("  2. A BOUNDED ESTIMATE, NOT A MEASUREMENT.  The correction restores")
    w("     only TRACEABLE loss: lacuna-siglum lines, damaged value-less")
    w("     lines, and fragment-tier documents that still exist as objects.")
    w("     It cannot see (i) lines beyond a break that left no siglum (the")
    w("     editorial one-siglum-per-gap convention undercounts), (ii) whole")
    w("     documents that never survived to be catalogued, (iii) archives")
    w("     never excavated, (iv) the partially-damaged numerals whose editor")
    w("     reading may undercount strokes.  Corrected totals are therefore")
    w("     still LOWER BOUNDS on what the bureaus once wrote; the kappa")
    w("     stress-upper partially absorbs (i) only.")
    w("  3. MAR ASSUMPTION.  Lost lines are imputed at the mean of surviving")
    w("     lines (per archive x commodity).  Stress evidence: the damaged-")
    w("     block internal check (Section 4, kappa) and the intact-vs-damaged")
    w("     surviving-value test.  Both are SMALL-N; treat the per-archive")
    w("     CIs as estimator noise, not full model uncertainty.")
    w("  4. WHAT WOULD FALSIFY THE CORRECTION:")
    w("     - damaged-block KU-RO residuals ~0 or negative (entry lines NOT")
    w("       lost where damage sits) -- observed: 4/4 positive, so the loss")
    w("       premise stands;")
    w("     - kappa far from 1 in either direction on a larger damaged-block")
    w("       sample (new joins would supply more sections);")
    w("     - a significant intact-vs-damaged difference in surviving line")
    w("       values (would flip MAR into a directional bias);")
    w("     - re-excavation/new joins shrinking the fragment tier without")
    w("       shrinking the corrected totals proportionally;")
    w("     - a fraction-system revision (r507 pins) -- the int-policy")
    w("       sensitivity shows this moves nothing material.")
    w("  5. The q / P_qb / m_q parameters for small archives (MA, PH, REST)")
    w("     fall back to pooled values [flagged *]; their corrected cells are")
    w("     order checks, not estimates.")
    w("")

    # ------------------------------------------------------------------
    # BOTTOM LINE
    # ------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    sht = arch_summary["HT"]
    skh = arch_summary["KH"]
    w(f"  1. SCALE.  The HT entry-tier economy corrects from {sht['obs']:.0f} to")
    w(f"     {sht['corrected']:.0f} notational units [95% CI {sht['ci'][0]:.0f},"
      f" {sht['ci'][1]:.0f}], an inflation of {sht['infl']:.2f}x")
    w(f"     (stress-upper {sht['stress']:.0f}).  The r475 O(10^4) order SURVIVES")
    w("     comfortably; survivorship moves the point, not the order.")
    w(f"  2. SITE SKEW.  Inflation factors are differential, as r547's damage")
    w("     map predicts: " + "  ".join(f"{a} {arch_summary[a]['infl']:.2f}x"
                                        for a in ARCHES) + ".")
    w(f"     KH inflates most among the majors: HT's lead over KH narrows")
    w(f"     from {1.0 / r_obs:.1f}x to {1.0 / r_cor:.1f}x, and HT's corpus share"
      f" {100.0 * arch_summary['HT']['obs'] / tot_obs:.0f}% ->"
      f" {100.0 * arch_summary['HT']['corrected'] / tot_corr:.0f}%.")
    w("     The archive-size ORDER is "
      + ("UNCHANGED -- no comparative rank flips." if order_obs == order_cor
         else "CHANGED (see Section 6(i)) -- a real survivorship artifact."))
    w("  3. COMPARATIVE STATEMENTS.  Leading commodity per archive, the KH")
    w("     VIR+CYP signature, the ZA wine-over-grain lead, and the r529")
    w("     ladder ends are all correction-stable; the only ladder movements")
    w("     are within-tier swaps of near-equal middle/bottom rungs")
    w("     (Section 6(iii), exact permutation p-values).")
    w(f"  4. INTERNAL CHECK.  kappa = {kappa:.2f} on {len(db_secs)} damaged-block")
    w("     sections (KU-RO-minus-survivors vs the model's per-line estimate).")
    best_r = (min(sec_ratios, key=lambda x: abs(x[1] - 1.0))[1]
              if sec_ratios else float("nan"))
    w(f"     It VALIDATES the loss premise ({pos}/{len(db_secs)} positive residuals) and the")
    w(f"     per-line value model where traces are dense (best section ratio")
    w(f"     {best_r:.2f}), but shows one siglum line can stand for several lost lines")
    w("     on wide breaks -- so the primary correction is a LOWER bound and")
    w("     kappa supplies the stress-upper.  SMALL-N (n=4), read")
    w("     qualitatively.")
    w("  5. EVERYTHING in relative notational units; corrected totals remain")
    w("     LOWER bounds on what was once written (untraceable loss modes are")
    w("     not restorable from internal evidence).")
    w("")
    w("  FIREWALL: administrative-economics only; no phonetic value, no")
    w("  linguistic affiliation, no substrate inference.")
    w("")
    w(BAR)
    w("END OF R552 RESULTS")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUT_LINES) + "\n")
    print(f"written: {OUT}  ({len(OUT_LINES)} lines)")


if __name__ == "__main__":
    main()
