"""R539 -- QUANTITY MAGNITUDE MIXTURES: does one commodity logogram serve
multiple accounting CONTEXTS distinguishable by quantity SCALE?

THE QUESTION
------------
R475 fixed the archive-wide relative magnitudes (staples O(10^3..4) notational
units); R499 the per-commodity fractionality/scale ladder (medians); R526 put
the roundness signature in the ENTRY layer; R533 found a three-tier OPERATOR
magnitude structure (KI-RO med 1 < entries med 4 ~< SA-RA2 med 10 << KU-RO
med 87).  NEVER TESTED: per commodity, are the ENTRY-level quantities drawn
from ONE distribution or a MIXTURE of scale regimes (e.g. GRA ration-scale
~1-10 units vs GRA bulk/harvest-scale ~100s)?  Mesopotamian parallels
distinguish ration lists from harvest accounts by exactly this magnitude
signature.  If a LinA commodity is multi-modal by scale, the modes likely
index document CONTEXTS (disbursement vs intake vs inventory) that the opaque
vocabulary may track.

WHAT IS NEW (vs priors; none re-claimed)
----------------------------------------
* R475 P2 / R499 P C gave per-commodity medians/means/histograms -- central
  tendency only, no modality test.
* R526 banded magnitudes by OPERATOR context as a confound control; R533
  rank-tested OPERATOR tiers.  Neither asked whether one commodity's PLAIN
  ENTRIES are themselves a mixture of scale regimes.
* NEW HERE: per-commodity 1-vs-2-vs-3-component Gaussian-mixture fits on
  log10 entry quantities (stdlib EM, multi-restart, fixed seeds) with BIC
  selection; DOC-level cluster bootstrap (>=500) of the selected component
  count; a Silverman critical-bandwidth unimodality test (smoothed bootstrap,
  >=500) so no verdict rests on one method; a CONSERVATIVE declaration rule
  (BIC margin AND bootstrap stability AND >=x10 mode separation AND Silverman
  concurrence) so a heavy-tailed lognormal-ish single regime is NOT
  over-split; and, for stable mixtures, mode-vs-document-context cross-tabs
  (genre / length / operator presence / fraction presence / site / word
  class) with doc-level permutation nulls.

POPULATION (one definitional divergence from R526, stated)
----------------------------------------------------------
ENTRY = a quantity group on a PLAIN line: not on/after KU-RO, PO-TO-KU-RO or
KI-RO; not a row inside a bare-KI-RO deficit section (R469 sublists); and --
NEW vs R526's harvest, which folded them into entries -- not on or continuing
a SA-RA2 line (SA-RA2 = allocation header per R506/R533, a distinct
instrument; this removes 16 quantities incl. HT102's GRA 976).  KU-RO /
PO-TO-KU-RO quantities are SUMS of entries and are excluded; KI-RO /
KIRO-SECT / SA-RA2 quantities are analysed as separate small populations
(Part 4, R533 tier link).  MAIN sample = UNDAMAGED quantities (no U+1076B on
a numeral glyph, no glyph/editor integer mismatch); damaged-inclusive
sensitivity at the end.

FRACTION POLICY (R468/R507, as in R533: stated, not re-derived)
---------------------------------------------------------------
'full' policy: editor fraction values (only J=1/2 robustly pinned R419/R468;
U+10744=1/8 pinned R507; U+10743=1/4 and U+10749=3/20 pinned at N=1 R507; the
rest are editor attributions).  Raw fraction glyphs are valued only when
every component codepoint is r507-pinned, else the quantity is flagged
UNVALUED and excluded from the log-scale fit (counted).  For log-MAGNITUDE
purposes the unpinned values are immaterial: every sub-unit fraction lies in
[1/16, ~3/4], i.e. log10 in [-1.20, -0.12], so no editor attribution can move
a quantity across a x10 mode boundary.  'int' sensitivity: integer backbone
only (bare-fraction quantities drop out).

R464 NUMERAL GUARD (CRITICAL)
-----------------------------
Integers ONLY from str.isdecimal() editor tokens (NEVER .isdigit()); every
one is glyph-backed by Aegean numerals U+10107..U+1012A (additive decode
cross-checked; mismatch = damaged, R475's 5 editorial reconstructions).  *NNN
sign-ids and subscript digits (PA3, RA2, SA-RA2's own 2) can NOT leak in.
Fractions only from `words` tokens wholly inside U+10740..U+1075F.

ZAKROS GATE (R529 data correction, applied)
-------------------------------------------
All 44 Zakros tablet-series records (ZA1..ZA33 a/b) are support-mistagged
'Stone vessel' in lineara.xyz; the support-based admin gate alone would drop
them.  Gate B: a record is admin if it passes the established support gate OR
its id matches ^ZA\\d+[ab]?$ at site Zakros (the GORILA page tablets).

DECLARATION RULE (conservative, fixed before fitting)
-----------------------------------------------------
A commodity is a DECLARED scale-mixture iff ALL of:
  C1  BIC margin: BIC(1) - BIC(k*) >= 6 for the BIC-selected k* >= 2;
  C2  bootstrap stability: >= 70% of >=500 doc-cluster bootstrap refits
      select a model containing a x10 split (adjacent component means >= 1.0
      apart in log10) with >= 10% of mixture weight on each side;
  C3  the headline model itself contains such a split;
  C4  Silverman unimodality test rejects at p <= 0.10.
C1+C3 with exactly one of C2/C4 = SUGGESTIVE (not declared).  Anything else
= SINGLE REGIME (possibly heavy-tailed).  Fits only at N >= 25; N < 40
flagged LOW POWER (k=3 in particular).  Several commodities are underpowered
-- said so, not forced.

FIREWALL: administrative-economics claims only; no language-affiliation, no
phonetic readings.  KU-RO='total', KI-RO='owed', SA-RA2='allocation header'
are the program's established FUNCTIONAL readings.  Stdlib only.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r539_quantity_mixture_contexts_results.txt"

LOG10 = math.log(10.0)

# ---------------------------------------------------------------------------
# codepoint tables (R468/R475/R499, verified in those rounds)
# ---------------------------------------------------------------------------
AEGEAN_NUM = {}
for i in range(9):
    AEGEAN_NUM[0x10107 + i] = i + 1
for i in range(9):
    AEGEAN_NUM[0x10110 + i] = 10 * (i + 1)
for i in range(9):
    AEGEAN_NUM[0x10119 + i] = 100 * (i + 1)
for i in range(9):
    AEGEAN_NUM[0x10122 + i] = 1000 * (i + 1)
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

F = Fraction
# editor fraction tokens -> value ('full' policy; R468/R507 status in header)
FRAC_TW = {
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

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}

KURO, KIRO, POTOKURO, SARA2, ADU = "KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"
ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")

# commodity_base groupings (R499/R526 BASE_CLASS, reused verbatim)
BASE_CLASS = {
    "GRA": "GRA", "FAR": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "NI", "FIC": "NI", "FIG": "NI", "CYP": "CYP", "AROM": "AROM",
    "CROC": "AROM", "VIR": "VIR", "MUL": "VIR", "HIDE": "HIDE",
    "TELA": "TELA", "TEL": "TELA", "LANA": "TELA", "MA-RU": "TELA",
}
LIVESTOCK_PREFIX = ("*21", "*22", "*23", "BOS", "OVIS", "CAP", "SUS", "EQU")
NICE = {"GRA": "GRA grain", "OLE": "OLE oil", "OLIV": "OLIV olives",
        "VIN": "VIN wine", "NI": "NI figs", "CYP": "CYP aromatic",
        "AROM": "AROM aromatic", "VIR": "VIR personnel",
        "LIVESTOCK": "livestock *21/*22", "HIDE": "HIDE hides",
        "TELA": "TELA textile", "VESSEL": "*NNN sign-ids",
        None: "(untagged)"}
SITE_SHORT = {"Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH",
              "Knossos": "KN", "Malia": "MA", "Zakros": "ZA"}

ZA_TAB_RE = re.compile(r"^ZA\d+[ab]?$")

# ---- r476-lite genre machinery (PN shape etc.; constants copied from r476) -
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU "
    "RE2 DWE TWE NWA".split())
CHANCERY = {KURO, POTOKURO, KIRO, ADU, "KU-RO-TU", "TO-SO", "SA-RA2"}
KNOWN_NON_PN = {"PA-I-TO", "PA-I-TO-NA", "KU-NI-SU", "SE-TO-I-JA",
                "SU-KI-RI-TA", "SU-KI-RI-TE-I-JA", "I-DA", "I-DA-MA-TE",
                "DA-MA-TE"}


def norm(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in (t or ""))


def is_admin_support(rec):
    sup = (rec.get("support") or "")
    return ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower())


def is_za_tablet(tid, rec):
    return (rec.get("site", "") == "Zakros") and bool(ZA_TAB_RE.match(tid))


def is_admin(tid, rec):
    if not any(tid.upper().startswith(p) for p in ADMIN_PREFIXES):
        return False
    return is_admin_support(rec) or is_za_tablet(tid, rec)   # R529 gate B


def commodity_of(tok):
    """R499/R526 commodity_base mapping.  NI->NI; livestock pooled; *NNN ->
    VESSEL (one pooled class of sign-id referents, R499 Part A)."""
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if not t:
        return None
    head = t.split("+")[0]
    base = head.split("-")[0]
    if base in BASE_CLASS:
        return BASE_CLASS[base]
    if t == "NI":
        return "NI"
    if any(base.startswith(p) for p in LIVESTOCK_PREFIX):
        return "LIVESTOCK"
    if base.startswith("*"):
        return "VESSEL"
    return None


def tw_int(tok):
    if not isinstance(tok, str):
        return None
    s = tok.strip()
    return int(s) if s.isdecimal() else None   # R464: NEVER .isdigit()


def glyph_int(gl):
    if not isinstance(gl, str):
        return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None


def frac_glyphs(gl):
    if not isinstance(gl, str):
        return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []


def frac_value(tw_tok, cps):
    """(value Fraction|None, unvalued bool) for one fraction token."""
    s = (tw_tok or "").strip()
    if s in FRAC_TW:
        return FRAC_TW[s], False
    vals = [PINNED_CP.get(c) for c in cps]
    if vals and all(v is not None for v in vals):
        return sum(vals, F(0)), False
    return None, True


def token_damaged(gl):
    return isinstance(gl, str) and DAMAGE in gl


def split_lines(tw, w):
    lines, cur = [], []
    for t, g in zip(tw, w):
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append((t, g))
    if cur:
        lines.append(cur)
    return lines


def parse_groups(line):
    """R526 quantity-group parser: an integer token always STARTS a new group;
    following fraction tokens attach; bare fraction = group with int 0."""
    groups, cur = [], None
    for idx, (t, g) in enumerate(line):
        v = tw_int(t)
        if v is not None:
            if cur:
                groups.append(cur)
            gi = glyph_int(g)
            cur = dict(start=idx, intval=v, has_int=True,
                       fv=F(v), unval=False,
                       dmg=token_damaged(g), mism=(gi is not None and gi != v))
            continue
        cps = frac_glyphs(g)
        if cps:
            val, unval = frac_value(t, cps)
            if cur is None:
                cur = dict(start=idx, intval=0, has_int=False,
                           fv=(val if val is not None else F(0)),
                           unval=unval, dmg=token_damaged(g), mism=False)
            else:
                if val is not None:
                    cur["fv"] += val
                else:
                    cur["unval"] = True
                cur["dmg"] = cur["dmg"] or token_damaged(g)
            continue
        if cur:
            groups.append(cur)
            cur = None
    if cur:
        groups.append(cur)
    return groups


def is_pn_like(tok):
    """r476 strict PN shape: hyphenated (>=2 unit) AB-syllabogram word, not a
    chancery word / commodity / known toponym."""
    if not isinstance(tok, str):
        return False
    t = norm(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if "+" in t or "*" in t:
        return False
    if commodity_of(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


# ===========================================================================
# HARVEST
# ===========================================================================
class Q:
    __slots__ = ("tablet", "site", "ssite", "comm", "attr", "ctx", "fv",
                 "intval", "has_frac", "unval", "damaged", "line", "line_pn",
                 "raw")

    def __init__(self, **k):
        for kk, vv in k.items():
            setattr(self, kk, vv)


def harvest(data):
    """Returns (quantities, doc_meta, stats)."""
    qs = []
    docmeta = {}
    stats = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        w = rec.get("words") or []
        if len(tw) != len(w):
            stats["len_mismatch_records"] += 1
            continue
        stats["admin_records"] += 1
        za_gate = is_za_tablet(tid, rec) and not is_admin_support(rec)
        if za_gate:
            stats["za_gateB_records"] += 1
        site = rec.get("site", "")
        ssite = SITE_SHORT.get(site, "OTHER")
        lines = split_lines(tw, w)
        norm_toks = [norm(t.strip()) for t in tw if isinstance(t, str)]

        # ---- per-line first pass: operator, groups, commodity carry --------
        carry = None
        kiro_sect = False
        linerecs = []
        for li, line in enumerate(lines):
            toks = [t for t, _ in line]
            ntoks = [norm((t or "").strip()) for t in toks]
            if POTOKURO in ntoks:
                op, op_idx = "POTOKURO", ntoks.index(POTOKURO)
            elif KURO in ntoks:
                op, op_idx = "KURO", ntoks.index(KURO)
            elif KIRO in ntoks:
                op, op_idx = "KIRO", ntoks.index(KIRO)
            elif SARA2 in ntoks:
                op, op_idx = "SARA2", ntoks.index(SARA2)
            else:
                op, op_idx = None, -1
            groups = parse_groups(line)
            cs = []
            for t, _ in line:
                c = commodity_of(t)
                if c and c not in cs:
                    cs.append(c)
            line_pn = any(is_pn_like(t) for t, _ in line)

            if not groups:
                if op is None:
                    if cs:
                        carry = cs[0]
                else:
                    carry = None
                    kiro_sect = (op == "KIRO")   # bare KI-RO header arms list
                linerecs.append(dict(li=li, op=op, op_idx=op_idx, groups=[],
                                     cs=cs, pn=line_pn, sect=False))
                continue
            on_line = cs[0] if cs else None
            comm = on_line if on_line is not None else carry
            attr = ("on-line" if on_line is not None else
                    ("header" if carry is not None else "none"))
            sect_here = kiro_sect and op is None
            linerecs.append(dict(li=li, op=op, op_idx=op_idx, groups=groups,
                                 cs=cs, pn=line_pn, sect=sect_here,
                                 comm=comm, attr=attr, ambig=len(cs) > 1))
            if op is not None:
                carry = None
                if op in ("KURO", "POTOKURO"):
                    kiro_sect = False

        # ---- SA-RA2 continuation pass (r533): value-less SA-RA2 line,
        #      next line numeral-only -> that line's groups are SARA2C
        for i, lr in enumerate(linerecs):
            if lr["op"] == "SARA2" and not lr["groups"] and i + 1 < len(linerecs):
                nxt = linerecs[i + 1]
                if nxt["op"] is None and nxt["groups"] and not nxt["cs"] \
                        and not nxt["pn"]:
                    nxt["op"] = "SARA2C"
                    nxt["op_idx"] = -1
                    if nxt.get("comm") is None and lr["cs"]:
                        nxt["comm"] = lr["cs"][0]
                        nxt["attr"] = "sara2-cont"

        # ---- emit quantities ------------------------------------------------
        nq = 0
        for lr in linerecs:
            for g in lr["groups"]:
                if lr["op"] in ("KURO", "POTOKURO", "KIRO", "SARA2") \
                        and g["start"] > lr["op_idx"]:
                    ctx = lr["op"]
                elif lr["op"] == "SARA2C":
                    ctx = "SARA2C"
                elif lr["sect"]:
                    ctx = "KIROSECT"
                else:
                    ctx = "ENTRY"
                qs.append(Q(tablet=tid, site=site, ssite=ssite,
                            comm=lr.get("comm"), attr=lr.get("attr", "none"),
                            ctx=ctx, fv=g["fv"], intval=g["intval"],
                            has_frac=((not g["has_int"])
                                      or (g["fv"] != g["intval"])
                                      or g["unval"]),
                            unval=g["unval"], damaged=(g["dmg"] or g["mism"]),
                            line=lr["li"], line_pn=lr["pn"],
                            raw=""))
                nq += 1
                stats["quantities"] += 1
                if g["dmg"] or g["mism"]:
                    stats["damaged"] += 1
                if g["unval"]:
                    stats["unvalued"] += 1

        # ---- doc meta (genre-lite + operator flags) -------------------------
        has_kuro = KURO in norm_toks
        has_poto = POTOKURO in norm_toks
        has_kiro = KIRO in norm_toks
        has_sara2 = SARA2 in norm_toks
        has_adu = ADU in norm_toks
        pn_set = {norm(t.strip()) for t in tw
                  if isinstance(t, str) and is_pn_like(t)}
        has_vir = any(commodity_of(t) == "VIR" for t in tw if isinstance(t, str))
        n_num = sum(1 for t in tw if isinstance(t, str) and tw_int(t) is not None)
        comm_present = any(commodity_of(t) is not None
                           for t in tw if isinstance(t, str))
        sup = (rec.get("support") or "")
        accountish = ("Tablet" in sup or "bar" in sup.lower()
                      or "Lames" in sup or za_gate)
        # r476-lite primary genre, precedence ARREARS > NAMED_ALLOC > MUSTER >
        # LEDGER (r476 sec.5: every KI-RO doc landed MIXED/ARREARS; NAMED_ALLOC
        # = >=2 distinct PN + commodity/VIR + numerals >= names)
        if not accountish:
            genre = "NON-ACCOUNT"
        elif has_kiro:
            genre = "ARREARS-doc"
        elif (len(pn_set) >= 2 and (comm_present or has_vir)
              and n_num >= len(pn_set)):
            genre = "NAMED_ALLOC"
        elif has_vir:
            genre = "MUSTER"
        elif n_num > 0:
            genre = "LEDGER"
        else:
            genre = "OTHER"
        docmeta[tid] = dict(site=site, ssite=ssite, support=sup,
                            za_gate=za_gate, genre=genre, nq=nq,
                            kuro=has_kuro or has_poto, kiro=has_kiro,
                            sara2=has_sara2, adu=has_adu, npn=len(pn_set))
    return qs, docmeta, stats


# ===========================================================================
# stats helpers (stdlib)
# ===========================================================================
def median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def sd_pop(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((v - m) ** 2 for v in xs) / len(xs))


def ranks(xs):
    idx = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and xs[idx[j + 1]] == xs[idx[i]]:
            j += 1
        r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            out[idx[k]] = r
        i = j + 1
    return out


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = mean(ra), mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    da = math.sqrt(sum((x - ma) ** 2 for x in ra))
    db = math.sqrt(sum((y - mb) ** 2 for y in rb))
    return num / (da * db) if da > 0 and db > 0 else 0.0


# ===========================================================================
# EM Gaussian mixtures on log10 values (stdlib, seeded, sigma-floored)
# ===========================================================================
SIGMA_FLOOR = 0.15      # log10 units; ~ half the 1->2 discreteness spacing
HEAD_RESTARTS = 24
BOOT_RESTARTS = 3
NBOOT = 500
NSILV = 500
NPERM = 2000
MIN_FIT_N = 25


def loglik_k1(x, floor):
    n = len(x)
    mu = mean(x)
    sd = max(floor, sd_pop(x))
    c = -math.log(sd) - 0.5 * math.log(2 * math.pi)
    inv = 0.5 / (sd * sd)
    ll = sum(c - inv * (xi - mu) ** 2 for xi in x)
    return ll, [1.0], [mu], [sd]


def em_k(x, k, rng, restarts, floor, max_iter=160, tol=1e-7):
    """Best-of-restarts EM for k in {2,3}.  Returns (ll, ws, mus, sds) or None."""
    n = len(x)
    if k == 1:
        return loglik_k1(x, floor)
    gsd = max(floor, sd_pop(x))
    lo, hi = min(x), max(x)
    best = None
    exp, log = math.exp, math.log
    for _ in range(restarts):
        if hi > lo:
            mus = sorted(rng.uniform(lo, hi) for _ in range(k))
        else:
            mus = [lo + 0.01 * j for j in range(k)]
        sds = [max(floor, gsd * rng.uniform(0.4, 1.2)) for _ in range(k)]
        ws = [1.0 / k] * k
        ll = None
        ok = True
        for _it in range(max_iter):
            cs = []
            for j in range(k):
                m, s = mus[j], sds[j]
                c0 = log(ws[j]) - log(s) - 0.5 * log(2 * math.pi)
                inv = 0.5 / (s * s)
                cs.append([c0 - inv * (xi - m) ** 2 for xi in x])
            newll = 0.0
            S0 = [0.0] * k
            S1 = [0.0] * k
            S2 = [0.0] * k
            if k == 2:
                a0, a1 = cs
                for xi, u, v in zip(x, a0, a1):
                    if u >= v:
                        e = exp(v - u)
                        den = 1.0 + e
                        newll += u + log(den)
                        r1 = e / den
                    else:
                        e = exp(u - v)
                        den = 1.0 + e
                        newll += v + log(den)
                        r1 = 1.0 / den
                    r0 = 1.0 - r1
                    S0[0] += r0
                    S1[0] += r0 * xi
                    S2[0] += r0 * xi * xi
                    S0[1] += r1
                    S1[1] += r1 * xi
                    S2[1] += r1 * xi * xi
            else:
                a0, a1, a2 = cs
                for xi, u, v, t in zip(x, a0, a1, a2):
                    mx = u if u >= v else v
                    if t > mx:
                        mx = t
                    e0 = exp(u - mx)
                    e1 = exp(v - mx)
                    e2 = exp(t - mx)
                    den = e0 + e1 + e2
                    newll += mx + log(den)
                    r0 = e0 / den
                    r1 = e1 / den
                    r2 = e2 / den
                    S0[0] += r0
                    S1[0] += r0 * xi
                    S2[0] += r0 * xi * xi
                    S0[1] += r1
                    S1[1] += r1 * xi
                    S2[1] += r1 * xi * xi
                    S0[2] += r2
                    S1[2] += r2 * xi
                    S2[2] += r2 * xi * xi
            for j in range(k):
                if S0[j] < 1e-8:
                    ok = False
                    break
                mj = S1[j] / S0[j]
                vj = S2[j] / S0[j] - mj * mj
                mus[j] = mj
                sds[j] = max(floor, math.sqrt(max(vj, 0.0)))
                ws[j] = S0[j] / n
            if not ok:
                break
            if ll is not None and abs(newll - ll) < tol * (1 + abs(newll)):
                ll = newll
                break
            ll = newll
        if ok and ll is not None and (best is None or ll > best[0]):
            order = sorted(range(k), key=lambda j: mus[j])
            best = (ll, [ws[j] for j in order], [mus[j] for j in order],
                    [sds[j] for j in order])
    return best


def bic(ll, k, n):
    return -2.0 * ll + (3 * k - 1) * math.log(n)


def fit_select(x, rng, restarts, floor=SIGMA_FLOOR):
    """Fit k=1..3, return dict with per-k fits + BIC-selected k."""
    n = len(x)
    out = {}
    for k in (1, 2, 3):
        if k == 1:
            f = loglik_k1(x, floor)
        else:
            f = em_k(x, k, rng, restarts, floor)
        if f is None:
            continue
        out[k] = dict(ll=f[0], ws=f[1], mus=f[2], sds=f[3],
                      bic=bic(f[0], k, n))
    ksel = min(out, key=lambda k: out[k]["bic"])
    return out, ksel


def split_info(fit):
    """For a fitted model: (sep, mass_lo, mass_hi, split_at) of the largest
    adjacent-mean gap; None for k=1."""
    mus, ws = fit["mus"], fit["ws"]
    k = len(mus)
    if k < 2:
        return None
    gaps = [(mus[j + 1] - mus[j], j) for j in range(k - 1)]
    sep, j = max(gaps)
    mlo = sum(ws[:j + 1])
    return sep, mlo, 1.0 - mlo, 0.5 * (mus[j] + mus[j + 1])


def qualifies(fit):
    si = split_info(fit)
    if si is None:
        return False
    sep, mlo, mhi, _ = si
    return sep >= 1.0 and min(mlo, mhi) >= 0.10


def posterior_high(fit, xi):
    """Posterior mass of components ABOVE the largest gap, at xi."""
    si = split_info(fit)
    if si is None:
        return 0.0
    cut = si[3]
    num = 0.0
    den = 0.0
    for w, m, s in zip(fit["ws"], fit["mus"], fit["sds"]):
        p = w / s * math.exp(-0.5 * ((xi - m) / s) ** 2)
        den += p
        if m > cut:
            num += p
    return num / den if den > 0 else 0.0


# ===========================================================================
# Silverman critical-bandwidth unimodality test (smoothed bootstrap)
# ===========================================================================
def kde_modes(x, h, grid=160):
    lo = min(x) - 3 * h
    hi = max(x) + 3 * h
    step = (hi - lo) / (grid - 1)
    exp = math.exp
    inv = 0.5 / (h * h)
    d = []
    for gi in range(grid):
        g = lo + gi * step
        s = 0.0
        for xi in x:
            s += exp(-inv * (g - xi) ** 2)
        d.append(s)
    cnt = 0
    for i in range(1, grid - 1):
        if d[i - 1] < d[i] >= d[i + 1]:
            cnt += 1
    if d[0] > d[1]:
        cnt += 1
    if d[-1] > d[-2]:
        cnt += 1
    return cnt


def h_crit(x, kmax=1):
    sd = sd_pop(x)
    if sd <= 0:
        return None
    hi = 0.05 * sd
    while kde_modes(x, hi) > kmax:
        hi *= 2.0
        if hi > 8 * sd:
            return hi
    lo = hi / 2.0 if hi > 0.05 * sd else 1e-4
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        if kde_modes(x, mid) > kmax:
            lo = mid
        else:
            hi = mid
    return hi


def silverman_p(x, rng, nboot=NSILV):
    """p-value for H0: unimodal.  p = share of smoothed-bootstrap resamples
    that are multimodal at h_crit(data) (Silverman 1981, variance-rescaled).
    Small p => reject unimodality."""
    hc = h_crit(x, 1)
    if hc is None:
        return None, None
    n = len(x)
    m = mean(x)
    var = sd_pop(x) ** 2
    scale = 1.0 / math.sqrt(1.0 + hc * hc / var) if var > 0 else 1.0
    cnt = 0
    for _ in range(nboot):
        y = [m + (x[rng.randrange(n)] + hc * rng.gauss(0, 1) - m) * scale
             for _ in range(n)]
        if kde_modes(y, hc, grid=96) > 1:
            cnt += 1
    return hc, cnt / nboot


def kde_at(x, h, pts):
    exp = math.exp
    inv = 0.5 / (h * h)
    c = 1.0 / (len(x) * h * math.sqrt(2 * math.pi))
    return [c * sum(exp(-inv * (p - xi) ** 2) for xi in x) for p in pts]


# ===========================================================================
# permutation helpers
# ===========================================================================
def perm_binary(entries, flags_by_unit, unit_of, phigh, rng, nperm=NPERM):
    """Two-sided permutation of a binary UNIT-level feature.
    entries: list of entry indices; unit_of: entry -> unit id;
    flags_by_unit: unit -> 0/1.  Stat = |mean phigh(1) - mean phigh(0)|."""
    units = sorted(set(unit_of(e) for e in entries))
    flags = [flags_by_unit[u] for u in units]

    def stat(fl):
        fmap = dict(zip(units, fl))
        a = [phigh[e] for e in entries if fmap[unit_of(e)] == 1]
        b = [phigh[e] for e in entries if fmap[unit_of(e)] == 0]
        if not a or not b:
            return None, 0, 0
        return mean(a) - mean(b), len(a), len(b)

    obs, na, nb = stat(flags)
    if obs is None:
        return None
    cnt = 0
    for _ in range(nperm):
        rng.shuffle(flags)
        s, _, _ = stat(flags)
        if s is not None and abs(s) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, na, nb, (cnt + 1) / (nperm + 1)


def perm_multiclass(entries, cls_by_unit, unit_of, phigh, rng, nperm=NPERM):
    """n-weighted variance of class means of phigh; permute unit classes."""
    units = sorted(set(unit_of(e) for e in entries))
    cls = [cls_by_unit[u] for u in units]

    def stat(cl):
        cmap = dict(zip(units, cl))
        by = defaultdict(list)
        for e in entries:
            by[cmap[unit_of(e)]].append(phigh[e])
        ms = [(len(v), mean(v)) for v in by.values()]
        tot = sum(n for n, _ in ms)
        gm = sum(n * m for n, m in ms) / tot
        return sum(n * (m - gm) ** 2 for n, m in ms) / tot, by

    obs, by_obs = stat(cls)
    cnt = 0
    for _ in range(nperm):
        rng.shuffle(cls)
        s, _ = stat(cls)
        if s >= obs - 1e-15:
            cnt += 1
    return obs, by_obs, (cnt + 1) / (nperm + 1)


def perm_spearman(entries, val_by_unit, unit_of, phigh, rng, nperm=NPERM):
    units = sorted(set(unit_of(e) for e in entries))
    vals = [val_by_unit[u] for u in units]

    def rho_of(vl):
        vmap = dict(zip(units, vl))
        return spearman([phigh[e] for e in entries],
                        [vmap[unit_of(e)] for e in entries])

    obs = rho_of(vals)
    cnt = 0
    for _ in range(nperm):
        rng.shuffle(vals)
        if abs(rho_of(vals)) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (nperm + 1)


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    qs, docmeta, st = harvest(data)
    L = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R539 -- QUANTITY MAGNITUDE MIXTURES PER COMMODITY")
    add("        (does one logogram serve multiple accounting contexts")
    add("         distinguishable by quantity SCALE?)")
    add(bar)
    add("")
    add("Corpus: %s" % CORPUS)
    add("        (%d records; %d admin docs harvested, %d of them via the"
        % (len(data), st["admin_records"], st["za_gateB_records"]))
    add("        R529 Zakros gate B -- ZA tablet-series records support-")
    add("        mistagged 'Stone vessel', included by ID-series gating)")
    add("")
    add("WHAT IS NEW.  R475/R499 gave per-commodity central tendency; R526")
    add("magnitude-banded roundness by OPERATOR; R533 rank-tested operator")
    add("TIERS.  This round is the first formal MODALITY test of the entry-")
    add("level quantity distribution WITHIN each commodity: 1- vs 2- vs 3-")
    add("component Gaussian mixtures on log10 quantities (stdlib EM, %d"
        % HEAD_RESTARTS)
    add("restarts, fixed seeds), BIC selection, %d-resample DOC-cluster"
        % NBOOT)
    add("bootstrap of the component count, a Silverman critical-bandwidth")
    add("unimodality test (%d smoothed-bootstrap resamples), and mode-vs-"
        % NSILV)
    add("document-context cross-tabs under doc-level permutation nulls")
    add("(>= %d perms)." % NPERM)
    add("")
    add("FRACTION POLICY: R533 'full' policy (editor fraction values; only")
    add("J=1/2 robustly pinned R419/R468; U+10744=1/8 pinned R507; U+10743=")
    add("1/4 and U+10749=3/20 pinned at N=1 R507; rest editor attributions).")
    add("Raw glyphs valued only from r507-pinned codepoints, else UNVALUED")
    add("and excluded (counted).  Sub-unit fractions lie in log10 [-1.2,")
    add("-0.12], so no unpinned attribution can cross a x10 mode boundary;")
    add("'int' sensitivity drops fraction values entirely (Part 6).")
    add("R464 GUARD: integers via str.isdecimal() only, glyph-backed; *NNN")
    add("ids and subscript digits are never numerals.")
    add("FIREWALL: administrative-economics claims only; no affiliation, no")
    add("phonetic readings.")
    add("")

    # -----------------------------------------------------------------
    # PART 0 -- harvest audit
    # -----------------------------------------------------------------
    add(bar)
    add("PART 0 -- HARVEST AUDIT")
    add(bar)
    add("")
    ctx_census = Counter(q.ctx for q in qs)
    add("quantity groups harvested ............ %d" % st["quantities"])
    add("  damage-marked / glyph-mismatch ..... %d" % st["damaged"])
    add("  unvalued-fraction groups ........... %d" % st["unvalued"])
    add("  records skipped (tw/words mismatch). %d" % st["len_mismatch_records"])
    add("")
    add("Context census (all | undamaged):")
    for c in ("ENTRY", "KURO", "KIRO", "KIROSECT", "SARA2", "SARA2C",
              "POTOKURO"):
        nall = ctx_census.get(c, 0)
        ncl = sum(1 for q in qs if q.ctx == c and not q.damaged)
        add("  %-9s %5d | %5d" % (c, nall, ncl))
    add("")
    add("POPULATION NOTE (divergence from R526 stated): SA-RA2/SA-RA2C")
    add("quantities are EXCLUDED from the entry pool here (R506/R533:")
    add("allocation-header instrument, its own tier) -- R526 had folded")
    add("them into entries.  Spot-checks:")
    ht102 = [q for q in qs if q.tablet == "HT102" and q.ctx == "SARA2"]
    add("  HT102 SA-RA2 GRA 976 context = %s (must be SARA2, not ENTRY)"
        % (ht102[0].ctx if ht102 else "NOT FOUND"))
    za15 = [q for q in qs if q.tablet == "ZA15b" and q.ctx == "KURO"]
    add("  ZA15b KU-RO VIN 78 harvested via gate B, context = %s"
        % (za15[0].ctx if za15 else "NOT FOUND"))
    za_entries = [q for q in qs if docmeta[q.tablet]["za_gate"]
                  and q.ctx == "ENTRY"]
    za_comm = Counter(NICE.get(q.comm, str(q.comm)) for q in za_entries)
    add("  Zakros gate-B ENTRY quantities added: %d  (%s)"
        % (len(za_entries),
           ", ".join("%s %d" % (c, n) for c, n in za_comm.most_common())))
    add("")

    # -----------------------------------------------------------------
    # PART 1 -- entry populations per commodity
    # -----------------------------------------------------------------
    add(bar)
    add("PART 1 -- ENTRY-LEVEL QUANTITY POPULATIONS PER COMMODITY (log scale)")
    add(bar)
    add("")
    add("MAIN sample = UNDAMAGED ENTRY quantities with a resolvable value > 0")
    add("(full policy).  Excluded per commodity: damaged, unvalued-fraction,")
    add("and (intval=0 AND no valued fraction) groups.")
    add("")

    MARQUEE = ["GRA", "VIN", "OLE", "NI", "CYP", "OLIV", "VIR", "LIVESTOCK",
               "HIDE", "VESSEL", None]

    def pool_of(comm, damaged_ok=False, int_policy=False):
        out = []
        for q in qs:
            if q.ctx != "ENTRY" or q.comm != comm:
                continue
            if not damaged_ok and q.damaged:
                continue
            if q.unval and q.intval == 0:
                continue
            v = F(q.intval) if int_policy else q.fv
            if v <= 0:
                continue
            out.append((q, float(v)))
        return out

    # log-band histogram
    BIN_EDGES = [-1.5 + 0.5 * i for i in range(11)]   # -1.5 .. 3.5

    def band_label(i):
        lo = 10 ** BIN_EDGES[i]
        hi = 10 ** BIN_EDGES[i + 1]
        return "%7.2f-%-8.2f" % (lo, hi)

    pools = {}
    add("  commodity              N   <1u   1-9  10-99 100-999 1000+  "
        "median  p90    max")
    for comm in MARQUEE:
        pl = pool_of(comm)
        pools[comm] = pl
        vals = [v for _, v in pl]
        if not vals:
            add("  %-20s %4d  (empty)" % (NICE.get(comm, str(comm)), 0))
            continue
        n = len(vals)
        c_sub = sum(1 for v in vals if v < 1)
        c_1 = sum(1 for v in vals if 1 <= v < 10)
        c_10 = sum(1 for v in vals if 10 <= v < 100)
        c_100 = sum(1 for v in vals if 100 <= v < 1000)
        c_1k = sum(1 for v in vals if v >= 1000)
        sv = sorted(vals)
        p90 = sv[min(n - 1, int(0.9 * n))]
        add("  %-20s %4d %5d %5d %6d %7d %5d  %6.2f %5.0f %6.0f"
            % (NICE.get(comm, str(comm)), n, c_sub, c_1, c_10, c_100, c_1k,
               median(vals), p90, max(vals)))
    add("")
    add("  Log-magnitude histograms (undamaged entries; bin = half decade):")
    for comm in MARQUEE:
        vals = [v for _, v in pools[comm]]
        if len(vals) < 10:
            continue
        xs = [math.log10(v) for v in vals]
        counts = [0] * (len(BIN_EDGES) - 1)
        for x in xs:
            i = max(0, min(len(counts) - 1, int((x - BIN_EDGES[0]) / 0.5)))
            counts[i] += 1
        add("  %s (N=%d):" % (NICE.get(comm, str(comm)), len(vals)))
        mx = max(counts)
        for i, c in enumerate(counts):
            if c == 0:
                continue
            add("    %s %4d %s" % (band_label(i), c,
                                   "#" * max(1, int(40 * c / mx))))
    add("")

    # -----------------------------------------------------------------
    # PART 2 -- mixture fits
    # -----------------------------------------------------------------
    add(bar)
    add("PART 2 -- MIXTURE MODALITY PER COMMODITY (EM + BIC + bootstrap +")
    add("          Silverman; conservative declaration rule)")
    add(bar)
    add("")
    add("Model: k-component Gaussian mixture on log10(quantity), sigma floor")
    add("%.2f log10-units (~x%.1f; guards against splitting the discrete"
        % (SIGMA_FLOOR, 10 ** SIGMA_FLOOR))
    add("small-integer lattice into zero-width spikes).  BIC = -2logL +")
    add("(3k-1)ln N.  Bootstrap resamples DOCUMENTS (cluster bootstrap --")
    add("entries within a tablet are not independent), %d resamples," % NBOOT)
    add("refit k=1..3 (%d restarts), record the BIC-selected model and"
        % BOOT_RESTARTS)
    add("whether it contains a x10 split (adjacent means >=1.0 apart in")
    add("log10) with >=10% weight on each side.  Silverman: h_crit for")
    add("unimodality + %d variance-rescaled smoothed-bootstrap resamples;"
        % NSILV)
    add("small p rejects 'one mode'.")
    add("")
    add("DECLARATION RULE (fixed a priori):")
    add("  C1 BIC(1)-BIC(k*) >= 6;  C2 bootstrap x10-split share >= 70%;")
    add("  C3 headline model has a x10 split with >=10% mass each side;")
    add("  C4 Silverman p <= 0.10.")
    add("  ALL four => DECLARED MIXTURE.  C1+C3 + one of C2/C4 => SUGGESTIVE.")
    add("  Else SINGLE REGIME.  Fit only at N>=%d; N<40 = LOW POWER."
        % MIN_FIT_N)
    add("")

    results = {}
    for comm in MARQUEE:
        name = NICE.get(comm, str(comm))
        pl = pools[comm]
        vals = [v for _, v in pl]
        n = len(vals)
        add(sub)
        add("%s   (N=%d undamaged entries)" % (name, n))
        add(sub)
        if n < MIN_FIT_N:
            add("  UNDERPOWERED (N<%d): no mixture fit attempted.  Values:"
                % MIN_FIT_N)
            add("    %s" % " ".join("%g" % v for v in sorted(vals)))
            add("")
            results[comm] = dict(verdict="UNDERPOWERED", n=n)
            continue
        x = [math.log10(v) for v in vals]
        rng_fit = random.Random("r539-fit-%s" % name)
        fits, ksel = fit_select(x, rng_fit, HEAD_RESTARTS)
        for k in (1, 2, 3):
            if k not in fits:
                add("  k=%d: no stable fit" % k)
                continue
            f = fits[k]
            comps = "  ".join(
                "w=%.2f mu=%+.2f(~%.2gu) sd=%.2f" % (w, m, 10 ** m, s)
                for w, m, s in zip(f["ws"], f["mus"], f["sds"]))
            add("  k=%d  logL=%8.2f  BIC=%8.2f   %s"
                % (k, f["ll"], f["bic"], comps))
        d12 = fits[1]["bic"] - fits[2]["bic"] if 2 in fits else None
        d13 = fits[1]["bic"] - fits[3]["bic"] if 3 in fits else None
        add("  BIC margins: BIC(1)-BIC(2)=%s  BIC(1)-BIC(3)=%s  selected k*=%d"
            % ("%+.1f" % d12 if d12 is not None else "--",
               "%+.1f" % d13 if d13 is not None else "--", ksel))
        fsel = fits[ksel]
        si = split_info(fsel) if ksel >= 2 else None
        if si:
            add("  largest split in k*=%d model: sep=%.2f log10 (x%.1f), mass"
                % (ksel, si[0], 10 ** si[0]))
            add("    below/above = %.0f%%/%.0f%% at cut ~%.2f (~%.2g units)"
                % (100 * si[1], 100 * si[2], si[3], 10 ** si[3]))

        # ---- doc-cluster bootstrap
        bydoc = defaultdict(list)
        for q, v in pl:
            bydoc[q.tablet].append(math.log10(v))
        docs = sorted(bydoc)
        rng_boot = random.Random("r539-boot-%s" % name)
        ksel_cnt = Counter()
        qual_cnt = 0
        nb_done = 0
        for _b in range(NBOOT):
            bx = []
            for _ in range(len(docs)):
                bx.extend(bydoc[docs[rng_boot.randrange(len(docs))]])
            if len(bx) < MIN_FIT_N or len(set(bx)) < 3:
                continue
            bfits, bk = fit_select(bx, rng_boot, BOOT_RESTARTS)
            nb_done += 1
            ksel_cnt[bk] += 1
            if bk >= 2 and qualifies(bfits[bk]):
                qual_cnt += 1
        boot_share = {k: ksel_cnt.get(k, 0) / nb_done for k in (1, 2, 3)} \
            if nb_done else {}
        qual_share = qual_cnt / nb_done if nb_done else 0.0
        add("  bootstrap (%d/%d usable doc-cluster resamples, %d docs):"
            % (nb_done, NBOOT, len(docs)))
        add("    BIC-selected k: 1: %.0f%%   2: %.0f%%   3: %.0f%%"
            % (100 * boot_share.get(1, 0), 100 * boot_share.get(2, 0),
               100 * boot_share.get(3, 0)))
        add("    share with a qualifying x10 split (>=10%% each side): %.0f%%"
            % (100 * qual_share))

        # ---- Silverman
        rng_s = random.Random("r539-silv-%s" % name)
        hc, p_uni = silverman_p(x, rng_s)
        add("  Silverman: h_crit(1 mode)=%.3f log10-units; p(unimodal)=%s"
            % (hc if hc is not None else float("nan"),
               "%.3f" % p_uni if p_uni is not None else "--"))
        # descriptive: KDE mode count at rule-of-thumb bandwidth + valley
        iqr = (sorted(x)[int(0.75 * n)] - sorted(x)[int(0.25 * n)])
        h_rot = 0.9 * min(sd_pop(x), iqr / 1.34 if iqr > 0 else sd_pop(x)) \
            * n ** -0.2
        h_rot = max(h_rot, 0.05)
        nmodes_rot = kde_modes(x, h_rot)
        valley = None
        if si:
            mus = fsel["mus"]
            j = max(range(len(mus) - 1), key=lambda j: mus[j + 1] - mus[j])
            grid = [mus[j] + (mus[j + 1] - mus[j]) * t / 40 for t in range(41)]
            dens = kde_at(x, h_rot, grid)
            peak = min(dens[0], dens[-1])
            vmin = min(dens)
            valley = vmin / peak if peak > 0 else None
        add("  descriptive: KDE modes at rule-of-thumb h=%.2f: %d%s"
            % (h_rot, nmodes_rot,
               "; valley/peak density ratio=%.2f" % valley
               if valley is not None else ""))

        # ---- verdict
        c1 = (ksel >= 2 and (fits[1]["bic"] - fits[ksel]["bic"]) >= 6.0)
        c2 = qual_share >= 0.70
        c3 = (ksel >= 2 and qualifies(fsel))
        c4 = (p_uni is not None and p_uni <= 0.10)
        if c1 and c2 and c3 and c4:
            verdict = "DECLARED MIXTURE"
        elif c1 and c3 and (c2 or c4):
            verdict = "SUGGESTIVE (not declared)"
        else:
            verdict = "SINGLE REGIME"
        lowp = " [LOW POWER N<40]" if n < 40 else ""
        add("  C1(BIC>=6)=%s C2(boot>=70%%)=%s C3(x10 split)=%s "
            "C4(Silverman<=0.10)=%s" % (c1, c2, c3, c4))
        add("  VERDICT: %s%s" % (verdict, lowp))
        # top entries for transparency
        top = sorted(pl, key=lambda t: -t[1])[:5]
        add("  largest entries: %s"
            % "; ".join("%s=%g" % (q.tablet, v) for q, v in top))
        add("")
        results[comm] = dict(verdict=verdict, n=n, fits=fits, ksel=ksel,
                             d12=d12, qual_share=qual_share, p_uni=p_uni,
                             boot_share=boot_share, c=(c1, c2, c3, c4))

    # -----------------------------------------------------------------
    # PART 3 -- mode-context cross-tabs
    # -----------------------------------------------------------------
    add(bar)
    add("PART 3 -- DO THE MODES ALIGN WITH DOCUMENT CONTEXT?")
    add(bar)
    add("")
    add("For every commodity whose BIC prefers k>=2 at all (BIC(2)<BIC(1)),")
    add("each entry gets p_high = posterior mass above the largest split of")
    add("the BIC-selected model.  Features are tested with permutation nulls")
    add("at the honest unit: DOC-level features (genre r476-lite, length,")
    add("operator presence, site) permute over DOCUMENTS (entries inherit);")
    add("ENTRY-level features (fraction presence, named line, header-carried)")
    add("permute over entries WITHIN the commodity (clustering caveat: doc-")
    add("level dependence can inflate these -- read as weaker).  Stat =")
    add("mean p_high difference (binary) / n-weighted variance of class")
    add("means (genre) / Spearman rho (doc length).  >=%d perms, two-sided."
        % NPERM)
    add("nA/nB = entries in / out of the feature class.  Cells with either")
    add("side N<10 are shown but flagged UNDERPOWERED.")
    add("")
    add("Multiple comparisons: ~10 tests x ~5 commodities -- strong-claim")
    add("bar ~p<0.001 (Bonferroni-style); 0.001<p<0.05 = suggestive only.")
    add("")

    xtab_comms = [c for c in MARQUEE
                  if results.get(c, {}).get("fits")
                  and 2 in results[c]["fits"]
                  and results[c]["fits"][2]["bic"] < results[c]["fits"][1]["bic"]]
    headline_hits = []
    for comm in xtab_comms:
        name = NICE.get(comm, str(comm))
        res = results[comm]
        fsel = res["fits"][res["ksel"]] if res["ksel"] >= 2 \
            else res["fits"][2]
        pl = pools[comm]
        entries = list(range(len(pl)))
        phigh = {}
        for i, (q, v) in enumerate(pl):
            phigh[i] = posterior_high(fsel, math.log10(v))
        n_hi = sum(1 for i in entries if phigh[i] >= 0.5)
        add(sub)
        add("%s  [%s]  -- %d entries, %d (%.0f%%) in the HIGH mode"
            % (name, res["verdict"], len(entries), n_hi,
               100 * n_hi / len(entries)))
        add(sub)
        docs_c = sorted(set(pl[i][0].tablet for i in entries))

        def unit_doc(i):
            return pl[i][0].tablet

        rngx = random.Random("r539-xtab-%s" % name)

        # doc-level binary features
        med_len = median([docmeta[d]["nq"] for d in docs_c])
        feats_doc = [
            ("doc has KU-RO", {d: 1 if docmeta[d]["kuro"] else 0
                               for d in docs_c}),
            ("doc has KI-RO", {d: 1 if docmeta[d]["kiro"] else 0
                               for d in docs_c}),
            ("doc has SA-RA2", {d: 1 if docmeta[d]["sara2"] else 0
                                for d in docs_c}),
            ("doc has A-DU", {d: 1 if docmeta[d]["adu"] else 0
                              for d in docs_c}),
            ("doc length >= median(%g qlines)" % med_len,
             {d: 1 if docmeta[d]["nq"] >= med_len else 0 for d in docs_c}),
            ("site = HT", {d: 1 if docmeta[d]["ssite"] == "HT" else 0
                           for d in docs_c}),
        ]
        add("  %-36s %5s %5s %8s %8s %8s  %s"
            % ("feature (unit)", "nA", "nB", "mean_A", "mean_B", "diff", "p"))
        for fname, fmap in feats_doc:
            if len(set(fmap.values())) < 2:
                add("  %-36s    -- constant feature, skipped" % fname)
                continue
            r = perm_binary(entries, fmap, unit_doc, phigh, rngx)
            if r is None:
                add("  %-36s    -- degenerate split" % fname)
                continue
            diff, na, nb, p = r
            flag = "  UNDERPOWERED" if min(na, nb) < 10 else ""
            star = " **" if p < 0.001 else (" *" if p < 0.05 else "")
            add("  %-36s %5d %5d %8.2f %8.2f %+8.2f  p=%.4f%s%s"
                % (fname + " (doc)", na, nb,
                   diff + mean([phigh[e] for e in entries
                                if fmap[unit_doc(e)] == 0]),
                   mean([phigh[e] for e in entries
                         if fmap[unit_doc(e)] == 0]),
                   diff, p, star, flag))
            if p < 0.05 and min(na, nb) >= 10:
                headline_hits.append((name, fname, diff, p))
        # genre multiclass
        gmap = {d: docmeta[d]["genre"] for d in docs_c}
        if len(set(gmap.values())) >= 2:
            obs, by, p = perm_multiclass(entries, gmap, unit_doc, phigh, rngx)
            cells = "  ".join("%s:%.2f(n%d)" % (g, mean(v), len(v))
                              for g, v in sorted(by.items()))
            star = " **" if p < 0.001 else (" *" if p < 0.05 else "")
            add("  %-36s wvar=%.4f  p=%.4f%s" % ("genre r476-lite (doc)",
                                                 obs, p, star))
            add("      class means: %s" % cells)
            if p < 0.05:
                headline_hits.append((name, "genre", obs, p))
        # doc length Spearman
        lmap = {d: docmeta[d]["nq"] for d in docs_c}
        rho, p = perm_spearman(entries, lmap, unit_doc, phigh, rngx)
        star = " **" if p < 0.001 else (" *" if p < 0.05 else "")
        add("  %-36s rho=%+.2f  p=%.4f%s"
            % ("doc length (Spearman, doc)", rho, p, star))
        if p < 0.05:
            headline_hits.append((name, "doc length rho=%+.2f" % rho, rho, p))

        # entry-level features
        def unit_self(i):
            return i

        feats_ent = [
            ("entry carries a fraction",
             {i: 1 if pl[i][0].has_frac else 0 for i in entries}),
            ("line carries a PN-shaped word",
             {i: 1 if pl[i][0].line_pn else 0 for i in entries}),
            ("commodity header-carried (not on-line)",
             {i: 1 if pl[i][0].attr == "header" else 0 for i in entries}),
        ]
        for fname, fmap in feats_ent:
            if len(set(fmap.values())) < 2:
                add("  %-36s    -- constant feature, skipped" % fname)
                continue
            r = perm_binary(entries, fmap, unit_self, phigh, rngx)
            if r is None:
                continue
            diff, na, nb, p = r
            flag = "  UNDERPOWERED" if min(na, nb) < 10 else ""
            star = " **" if p < 0.001 else (" *" if p < 0.05 else "")
            mb = mean([phigh[e] for e in entries if fmap[e] == 0])
            add("  %-36s %5d %5d %8.2f %8.2f %+8.2f  p=%.4f%s%s"
                % (fname + " (entry)", na, nb, diff + mb, mb, diff, p,
                   star, flag))
            if p < 0.05 and min(na, nb) >= 10:
                headline_hits.append((name, fname, diff, p))
        add("")
    if not xtab_comms:
        add("  No commodity reaches even BIC(2)<BIC(1): no cross-tabs run.")
        add("")

    # -----------------------------------------------------------------
    # PART 4 -- KI-RO / KIRO-SECT / SA-RA2 placement (R533 tier link)
    # -----------------------------------------------------------------
    add(bar)
    add("PART 4 -- KI-RO, KIRO-SECT AND SA-RA2 AS SEPARATE SMALL POPULATIONS")
    add(bar)
    add("")
    add("R533 found the operator TIERS: KI-RO (med 1) < entries (med 4) ~<")
    add("SA-RA2 (med 10) << KU-RO (med 87).  Here: where do those small")
    add("populations sit relative to the per-commodity ENTRY modes?  All")
    add("cells are tiny -- DESCRIPTIVE ONLY, no test.  Untagged lines take")
    add("the doc-dominant commodity (R533 LOOSER fallback, >=5u & >=50%),")
    add("marked '~'.")
    add("")
    # doc-dominant commodity from strict-tagged ENTRY mass
    domc = {}
    mass_by = defaultdict(lambda: Counter())
    for q in qs:
        if q.ctx == "ENTRY" and q.comm is not None and q.fv > 0:
            mass_by[q.tablet][q.comm] += float(q.fv)
    for t, cnt in mass_by.items():
        tot = sum(cnt.values())
        c, m = cnt.most_common(1)[0]
        domc[t] = c if (tot >= 5 and m / tot >= 0.5) else None

    def model_for(comm):
        r = results.get(comm)
        if r and r.get("fits") and r.get("ksel", 1) >= 2:
            return r["fits"][r["ksel"]]
        if r and r.get("fits") and 2 in r["fits"] \
                and r["fits"][2]["bic"] < r["fits"][1]["bic"]:
            return r["fits"][2]
        return None

    for ctxname in ("KIRO", "KIROSECT", "SARA2+C"):
        want = ("SARA2", "SARA2C") if ctxname == "SARA2+C" else (ctxname,)
        rowsq = [q for q in qs if q.ctx in want and not q.damaged
                 and not (q.unval and q.intval == 0) and q.fv > 0]
        vals = [float(q.fv) for q in rowsq]
        add("  %s quantities (undamaged, valued): N=%d  median=%s"
            % (ctxname, len(vals),
               "%g" % median(vals) if vals else "--"))
        for q in sorted(rowsq, key=lambda q: -float(q.fv)):
            comm = q.comm
            loose = ""
            if comm is None:
                comm = domc.get(q.tablet)
                loose = "~" if comm else ""
            mdl = model_for(comm) if comm else None
            ph = posterior_high(mdl, math.log10(float(q.fv))) if mdl else None
            add("    %-10s %-14s v=%-8g log10=%+5.2f %s"
                % (q.tablet, loose + (NICE.get(comm, str(comm)) if comm
                                      else "(untagged)"),
                   float(q.fv), math.log10(float(q.fv)),
                   ("p_high=%.2f" % ph) if ph is not None else ""))
        add("")
    kuro_vals = [float(q.fv) for q in qs
                 if q.ctx in ("KURO", "POTOKURO") and not q.damaged
                 and q.fv > 0]
    ent_vals = [v for c in MARQUEE for _, v in pools[c]]
    add("  Echo of the R533 tiers in this harvest (medians): KI-RO/SECT=%g,"
        % median([float(q.fv) for q in qs
                  if q.ctx in ("KIRO", "KIROSECT") and not q.damaged
                  and q.fv > 0]))
    add("  entries=%g, SA-RA2=%g, KU-RO(+PTK)=%g"
        % (median(ent_vals),
           median([float(q.fv) for q in qs if q.ctx in ("SARA2", "SARA2C")
                   and not q.damaged and q.fv > 0]),
           median(kuro_vals)))
    add("")

    # -----------------------------------------------------------------
    # PART 5 -- VIR control
    # -----------------------------------------------------------------
    add(bar)
    add("PART 5 -- THE VIR PEOPLE-COUNT CONTROL")
    add(bar)
    add("")
    rv = results.get("VIR", {})
    add("  Prediction: head-counts are a single small-integer regime (no")
    add("  ration-vs-bulk duality is possible for people on entry lines).")
    add("  Outcome: VIR verdict = %s (N=%d%s)."
        % (rv.get("verdict", "--"), rv.get("n", 0),
           "; k*=%d, BIC(1)-BIC(2)=%+.1f, boot x10-split share=%.0f%%, "
           "Silverman p=%.2f" % (rv.get("ksel", 1), rv.get("d12") or 0.0,
                                 100 * rv.get("qual_share", 0.0),
                                 rv.get("p_uni") if rv.get("p_uni") is not None
                                 else float("nan"))
           if rv.get("fits") else ""))
    add("")

    # -----------------------------------------------------------------
    # PART 6 -- sensitivities
    # -----------------------------------------------------------------
    add(bar)
    add("PART 6 -- SENSITIVITIES (BIC selection + split check only; the full")
    add("          bootstrap is run on the headline sample)")
    add(bar)
    add("")
    add("  variant: (a) damaged-inclusive; (b) 'int' policy (drop fraction")
    add("  values; bare-fraction entries drop out); (c) sigma floor 0.10;")
    add("  (d) sigma floor 0.20.")
    add("")
    add("  %-20s %14s %14s %14s %14s" % ("commodity", "dmg-incl", "int-policy",
                                         "floor 0.10", "floor 0.20"))

    def quick_verdict(vals, floor=SIGMA_FLOOR, tag=""):
        if len(vals) < MIN_FIT_N:
            return "N<%d" % MIN_FIT_N
        x = [math.log10(v) for v in vals]
        rng = random.Random("r539-sens-%s" % tag)
        fits, ksel = fit_select(x, rng, 12, floor)
        if ksel == 1:
            return "k*=1"
        ok = qualifies(fits[ksel])
        marg = fits[1]["bic"] - fits[ksel]["bic"]
        return "k*=%d%s d=%.0f" % (ksel, "+x10" if ok else "", marg)

    for comm in MARQUEE:
        name = NICE.get(comm, str(comm))
        va = [v for _, v in pool_of(comm, damaged_ok=True)]
        vb = [v for _, v in pool_of(comm, int_policy=True)]
        vmain = [v for _, v in pools[comm]]
        add("  %-20s %14s %14s %14s %14s"
            % (name,
               quick_verdict(va, tag="a" + name),
               quick_verdict(vb, tag="b" + name),
               quick_verdict(vmain, 0.10, "c" + name),
               quick_verdict(vmain, 0.20, "d" + name)))
    add("")

    # -----------------------------------------------------------------
    # BOTTOM LINE
    # -----------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("Per-commodity modality verdicts (undamaged ENTRY quantities, full")
    add("fraction policy; DECLARED needs BIC margin >=6 AND >=70% bootstrap")
    add("x10-split stability AND a x10 headline split AND Silverman p<=.10):")
    for comm in MARQUEE:
        r = results.get(comm, {})
        name = NICE.get(comm, str(comm))
        if r.get("verdict") == "UNDERPOWERED":
            add("  %-20s N=%-3d UNDERPOWERED (no fit)" % (name, r.get("n", 0)))
            continue
        det = ""
        if r.get("fits"):
            det = " (k*=%d, dBIC12=%+.1f, boot=%.0f%%, Silv p=%s)" % (
                r["ksel"], r["d12"] if r["d12"] is not None else 0.0,
                100 * r["qual_share"],
                "%.2f" % r["p_uni"] if r["p_uni"] is not None else "--")
        add("  %-20s N=%-3d %s%s" % (name, r.get("n", 0),
                                     r.get("verdict", "--"), det))
    add("")
    if headline_hits:
        add("Mode-context alignments at p<0.05 (suggestive unless p<0.001;")
        add("doc-level nulls; see Part 3 for the full tables):")
        for name, fname, eff, p in headline_hits:
            add("  %-18s %-38s p=%.4f" % (name, fname, p))
    else:
        add("NO mode-context alignment reached p<0.05: any multi-scale")
        add("structure stays a statistical observation, not an accounting-")
        add("context discovery.")
    add("")
    add("CAVEATS.  Several commodities are small-N (OLIV, HIDE, TELA --")
    add("UNDERPOWERED, no fit; LIVESTOCK/VIR <40 = low power).  The sub-unit")
    add("mode of fraction-heavy commodities (CYP especially) is the R499")
    add("bare-fraction layer seen from the magnitude side -- the 'int'")
    add("sensitivity shows which verdicts survive without fraction values.")
    add("Entry-level cross-tab features carry a clustering caveat.  Absolute")
    add("unit sizes remain unknown (R475); all magnitudes are notational.")
    add("Administrative-economics claims only.")
    add("")
    add(bar)
    add("END OF R539 RESULTS")
    add(bar)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("wrote", OUT, "(%d lines)" % len(L))


if __name__ == "__main__":
    main()
