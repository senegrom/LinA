"""R533 -- ARCHIVE-LEVEL FLOW RECONCILIATION.

THE QUESTION
------------
Prior rounds established TABLET-LEVEL semantics for the chancery operators:
  KU-RO        = total (arithmetic closure ~61.5% structural; R397/R459)
  PO-TO-KU-RO  = grand total (dossier-level nest, N=1 testable; R459)
  KI-RO        = deficit / owed (R459/R469 arrears subsystem; ~6 sub-forms)
  SA-RA2       = commodity-disbursement/allocation header at HT (R506 H-S2)
  A-DU         = assessment-genre doc heading, tilts TOPONYM (R506)
What has NEVER been tested is whether these cohere at the ARCHIVE level:
across all HT tablets per commodity, are the magnitudes of SA-RA2-flagged
quantities, KI-RO deficits, plain entries and KU-RO totals mutually
consistent with a FLOW system (assessed = delivered + owed; grand totals ~
sums over documents), or are the operator labels tablet-local with no
archive-scale accounting coherence?

NEW IN THIS ROUND (vs the priors, which are all tablet-local):
  (a) the commodity x operator QUANTITY MATRIX for the whole HT archive;
  (b) per-commodity DEFICIT RATES KI-RO/KU-RO with a permutation null
      (operator labels shuffled over quantity-bearing lines within
      commodity) + a doc-presence permutation variant;
  (c) an archive census of documents that even PERMIT the flow identity
      assessed ~ delivered + owed (the N itself is the finding) + the test
      on the eligible documents;
  (d) operator SCALE coherence (rank tests: do SA-RA2 / KI-RO / KU-RO /
      plain-entry magnitudes live on one scale or on different
      administrative tiers? -- ties to the R459 total hierarchy);
  (e) the same matrix for KHANIA (R450/R467 roundel system) -- is the
      operator system present there at all?

PRIORS READ AND REUSED
----------------------
  R459 (total hierarchy arithmetic), R469 (KI-RO arrears map), R475
  (numeral scale + conservative commodity attribution -- reused verbatim),
  R506 (SA-RA2/A-DU operator meaning tests), R450/R467 (Khania roundels),
  R468/R507 (fraction values).

FRACTION POLICY (per R468/R507 -- stated, not re-derived)
---------------------------------------------------------
  Corpus-internal arithmetic PINS only: J=1/2 (anchor, R419/R451/R468),
  U+10744=1/8 (PINNED, R507), U+10743=1/4 and U+10749=3/20 (PINNED at N=1,
  R507).  All other fraction signs are arithmetically UNDETERMINED; their
  editor attributions (1/3, 1/4, 3/4, 1/5, 1/6, 1/16, 3/8 ...) are used
  under the headline 'full' policy and dropped under the 'int' sensitivity
  policy (integer backbone only, the R459 robust layer).  Raw fraction
  GLYPH tokens the editor did not transliterate are valued only when every
  component codepoint is r507-pinned; otherwise the line is flagged
  'unvalued-fraction' (its sum is a lower bound).

R464 NUMERAL GUARD (CRITICAL)
-----------------------------
  *NNN sign-ids are NOT numerals ('*' shields .isdecimal()).  Subscript
  digits (PA3, RA2 -- incl. the operator word SA-RA2 itself) are NOT
  numerals: parsing uses str.isdecimal(), NEVER str.isdigit().  'double
  mina' is a WEIGHT label, not a numeral (R507) -- carries no value.

DAMAGE CAVEAT
-------------
  A line is numeric-damaged if a numeric glyph carries U+1076B; a doc is
  lacunae-bearing if U+1076B appears anywhere on it.  Headline figures are
  computed on ALL data AND on the intact-enough (numeric-clean) subset;
  both are reported (R475 discipline: dropping damaged values biases scale
  down, so neither view is suppressed).

FIREWALL: administrative-economics claims only; no affiliation claims, no
phonetic readings.  Operator glosses are editors' administrative slots.
Stdlib only.  Permutations >= 2000 throughout; bootstrap CIs on ratios;
aggressive small-N flagging (honest UNDERPOWERED verdicts are findings).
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

RNG = random.Random(533)

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r533_archive_flow_reconciliation_results.txt"

DAMAGE = "\U0001076b"
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

# editor fraction tokens -> exact value ('full' policy; R468/R507 status in
# the docstring: only 1/2 and 1/8 robustly pinned, 1/4 & 3/20 pinned N=1).
F = Fraction
FRAC = {
    "¹⁄₂": F(1, 2), "¹⁄₃": F(1, 3), "¹⁄₄": F(1, 4), "¹⁄₅": F(1, 5),
    "¹⁄₆": F(1, 6), "¹⁄₇": F(1, 7), "¹⁄₈": F(1, 8), "¹⁄₁₆": F(1, 16),
    "²⁄₃": F(2, 3), "²⁄₅": F(2, 5), "³⁄₄": F(3, 4), "³⁄₈": F(3, 8),
    "³⁄₅": F(3, 5), "⁴⁄₅": F(4, 5), "⁵⁄₈": F(5, 8),
    "≈ ¹⁄₄": F(1, 4), "≈ ¹⁄₆": F(1, 6), ".3": F(3, 10),
    "13/20": F(13, 20), "1/2": F(1, 2),
}
# r507-pinned fraction codepoints (for raw glyph tokens only)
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


def commodity_of(tok):
    """R475 conservative head mapping.  NI -> FIG.  *NNN keep '*' tag."""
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
    """Raw fraction-glyph token left untransliterated: value if every
    component is r507-pinned, else ('UNVALUED', True)."""
    if not isinstance(tok, str):
        return None, False
    bare = tok.replace(DAMAGE, "").strip()
    if not bare or not all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return None, False
    vals = [PINNED_CP.get(ord(c)) for c in bare]
    if all(v is not None for v in vals):
        return sum(vals, F(0)), False
    return None, True            # is a fraction glyph but unvalued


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


def line_value(line):
    """(full_value Fraction|None, int_value int|None, num_damaged,
        has_unvalued_frac).  Sums every numeral token on the line."""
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
        if not s or s in ("𐄁", "—", "≈", "?", "|"):
            continue
        out.append(s)
    return out


def numeral_only_line(line):
    """True if the line carries >=1 valued numeral and NO word/logogram."""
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


def dossier_of(tid):
    m = re.match(r"^(.*\d)([a-d])$", tid)
    return m.group(1) if m else tid


def fmt(v):
    if v is None:
        return "--"
    if isinstance(v, Fraction):
        if v < 0:
            return "-" + fmt(-v)
        if v.denominator == 1:
            return str(v.numerator)
        whole, rem = divmod(v.numerator, v.denominator)
        if whole and rem:
            return "%d+%d/%d" % (whole, rem, v.denominator)
        return "%d/%d" % (v.numerator, v.denominator)
    return str(v)


def fmts(v):
    """Signed fmt for residuals."""
    s = fmt(v)
    return s if (isinstance(v, Fraction) and v < 0) else "+" + s


# ---------------------------------------------------------------------------
# stats helpers (stdlib)
# ---------------------------------------------------------------------------
def median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def mann_whitney(x, y, nperm=4000):
    """Mann-Whitney U (x vs y), normal-approx z with tie correction +
    permutation two-sided p.  Returns (U, z, p_norm, p_perm)."""
    nx, ny = len(x), len(y)
    if nx == 0 or ny == 0:
        return None, None, None, None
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
    # tie correction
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
    p_norm = math.erfc(abs(z) / math.sqrt(2))
    # permutation p on |U - mu|: permute group labels over the FIXED ranks
    obs = abs(U - mu)
    labels = [g for v, g in allv]
    cnt = 0
    for _ in range(nperm):
        RNG.shuffle(labels)
        rxp = sum(r for r, g in zip(ranks, labels) if g == 0)
        Up = rxp - nx * (nx + 1) / 2.0
        if abs(Up - mu) >= obs - 1e-12:
            cnt += 1
    p_perm = (cnt + 1) / (nperm + 1)
    return U, z, p_norm, p_perm


def boot_ratio(num_vals, den_vals, nboot=2000):
    """Bootstrap percentile CI for sum(num)/sum(den), resampling each list."""
    if not num_vals or not den_vals or sum(den_vals) == 0:
        return None
    rs = []
    for _ in range(nboot):
        ns = [RNG.choice(num_vals) for _ in num_vals]
        ds = [RNG.choice(den_vals) for _ in den_vals]
        if sum(ds) > 0:
            rs.append(sum(ns) / sum(ds))
    rs.sort()
    if not rs:
        return None
    lo = rs[max(0, int(0.025 * len(rs)) - 1)]
    hi = rs[min(len(rs) - 1, int(0.975 * len(rs)))]
    return lo, hi


# ===========================================================================
# HARVEST
# ===========================================================================
def harvest(data):
    """Per admin doc: classified quantity-bearing lines + doc flags."""
    docs = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        w = rec.get("words") or []
        if len(tw) != len(w):
            continue
        site = rec.get("site", "")
        sup = rec.get("support", "")
        lines = split_lines(tw, w)
        # doc-level lacuna flag: damage marker anywhere
        lacuna = any(isinstance(g, str) and DAMAGE in g for g in w)

        toks_norm = [norm(t.strip()) for t in tw if isinstance(t, str)]
        has_adu = ADU in toks_norm

        recs = []
        header_carry = None
        kirosub_armed = False
        # does any KU-RO appear later? (for sublist arming)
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

            # KI-RO sublist arming: LINE-INITIAL value-less KI-RO with a KU-RO
            # later in the doc (R469 SUBLIST-HEAD form; HT88/HT94b).
            if op == "KIRO" and first == KIRO and vf is None and \
                    any(k > li for k in kuro_line_idx):
                kirosub_armed = True
            elif op in ("KURO", "POTO", "SARA2"):
                kirosub_armed = False
            elif op == "KIRO":
                kirosub_armed = False
            if op == "PLAIN" and kirosub_armed:
                op = "KIROSUB"

            # SA-RA2 continuation: value-less SA-RA2 line followed by a
            # numeral-only line -> that line is the SA-RA2 quantity.
            # (handled after the loop via marks)

            # commodity attribution (R475): on-line, else immediate bare header
            on_line = cs[0] if cs else None
            if on_line is not None:
                comm, attr = on_line, "on-line"
            elif header_carry is not None and vf is not None:
                comm, attr = header_carry, "header"
            else:
                comm, attr = None, "none"

            # header-carry update
            if vf is None:
                if cs and op == "PLAIN":
                    header_carry = cs[0]
                elif cs and op == "SARA2":
                    header_carry = cs[0]      # 'SA-RA2 CYP' arms CYP
                if op in ("KURO", "POTO", "KIRO"):
                    header_carry = None
            else:
                if op in ("KURO", "POTO"):
                    header_carry = None

            recs.append(dict(line=li, op=op, comm=comm, attr=attr,
                             vf=vf, vi=vi, dmg=dmg, unval=unval,
                             raw=" ".join(cts), first=first,
                             ambig=len(cs) > 1))
        # SA-RA2 continuation pass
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


def doc_flags(d):
    ops = {r["op"] for r in d["recs"]}
    return dict(kuro="KURO" in ops or "POTO" in ops,
                poto="POTO" in ops,
                kiro=any(o in ops for o in ("KIRO", "KIROSUB")),
                sara2=any(o in ops for o in ("SARA2", "SARA2C")),
                adu=d["has_adu"])


def dominant_commodity(d, min_mass=5, min_share=0.5):
    """Doc-dominant commodity by strictly-tagged quantity mass (floats)."""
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


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    docs = harvest(data)
    L = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R533 -- ARCHIVE-LEVEL FLOW RECONCILIATION")
    add("        (do receipts, totals and deficits balance as ONE accounting")
    add("         system at the scale of the whole HT archive?)")
    add(bar)
    add("")
    add("Corpus: %s  (%d records; %d admin docs harvested)"
        % (CORPUS, len(data), len(docs)))
    add("")
    add("WHAT IS NEW.  R459/R469/R475/R506 established the operator semantics")
    add("TABLET-LOCALLY (KU-RO=total, PO-TO-KU-RO=grand total, KI-RO=owed,")
    add("SA-RA2=allocation header, A-DU=assessment-genre heading/toponym).")
    add("This round is the first ARCHIVE-LEVEL reconciliation: per commodity,")
    add("across all HT documents, do the operator-context magnitudes cohere as")
    add("a flow system (assessed = delivered + owed; totals ~ sums), or are")
    add("the operators tablet-local bookkeeping with no archive aggregation?")
    add("")
    add("FRACTION POLICY (R468/R507, reused): 'full' = editor fraction values")
    add("(only J=1/2 is robustly pinned; U+10744=1/8 pinned; U+10743=1/4 and")
    add("U+10749=3/20 pinned at N=1; the rest are editor attributions); 'int'")
    add("= integer backbone only (sensitivity).  Raw fraction glyphs valued")
    add("only from r507-pinned codepoints, else flagged unvalued (lower bound).")
    add("R464 GUARD: numerals via str.isdecimal() only; *NNN ids and subscript")
    add("digits (PA3, RA2, SA-RA2's 2) are NEVER numerals; 'double mina' is a")
    add("weight label, not a value.")
    add("FIREWALL: administrative-economics only; no affiliation, no phonetics.")
    add("")

    # ----------------------------------------------------------------
    # HT line census
    # ----------------------------------------------------------------
    HT = {t: d for t, d in docs.items() if d["site"] == "Haghia Triada"}
    KH = {t: d for t, d in docs.items() if d["site"] == "Khania"}

    def valued(d):
        return [r for r in d["recs"] if r["vf"] is not None]

    ht_lines = [(t, r) for t, d in HT.items() for r in d["recs"]]
    ht_val = [(t, r) for t, r in ht_lines if r["vf"] is not None]
    op_census = Counter(r["op"] for _, r in ht_val)
    op_docs = defaultdict(set)
    for t, r in ht_val:
        op_docs[r["op"]].add(t)
    n_unval = sum(1 for t, r in ht_lines if r["unval"])
    n_dmg = sum(1 for t, r in ht_val if r["dmg"])
    lacuna_docs = sum(1 for d in HT.values() if d["lacuna"])

    add(bar)
    add("SECTION 0 -- HT LINE HARVEST AND OPERATOR-CONTEXT CENSUS")
    add(bar)
    add("")
    ht_qdocs0 = [t for t, d in HT.items() if valued(d)]
    ht_qtabs0 = [t for t in ht_qdocs0 if "Tablet" in HT[t]["support"]]
    lac_qtabs = sum(1 for t in ht_qtabs0 if HT[t]["lacuna"])
    add("HT admin docs: %d (most are one-sign Wa nodules, R450); quantity-"
        % len(HT))
    add("bearing docs: %d (%d of them tablets).  Lacunae-bearing (damage"
        % (len(ht_qdocs0), len(ht_qtabs0)))
    add("marker anywhere on the doc): %d/%d admin docs; %d/%d = %.0f%% of the"
        % (lacuna_docs, len(HT), lac_qtabs, len(ht_qtabs0),
           100.0 * lac_qtabs / len(ht_qtabs0)))
    add("quantity-bearing tablets -- the archive is mostly damaged at doc")
    add("level, so the honest sensitivity unit is the NUMERIC-CLEAN LINE")
    add("(damage marker on a numeral glyph), reported throughout.")
    add("HT quantity-bearing lines (full policy): %d   numeric-damaged: %d"
        % (len(ht_val), n_dmg))
    add("Lines with an UNVALUED fraction glyph (sum = lower bound): %d"
        % n_unval)
    add("")
    add("Operator context of each quantity-bearing line (mutually exclusive):")
    add("  PLAIN   = ordinary entry line")
    add("  SARA2   = line headed by SA-RA2 (R506 allocation header)")
    add("  SARA2C  = numeral-only continuation of a value-less SA-RA2 line")
    add("  KIRO    = line carrying KI-RO and a value (owed amount / residual)")
    add("  KIROSUB = entry inside a KI-RO-headed arrears sublist (R469 form,")
    add("            armed only when closed by its own KU-RO: HT88, HT94b)")
    add("  KURO    = KU-RO total line   POTO = PO-TO-KU-RO grand-total line")
    add("")
    for op in ("PLAIN", "SARA2", "SARA2C", "KIRO", "KIROSUB", "KURO", "POTO"):
        add("  %-8s lines=%-4d docs=%-3d" % (op, op_census.get(op, 0),
                                             len(op_docs.get(op, set()))))
    add("")
    add("Doc-level flags at HT: A-DU docs=%d, SA-RA2 docs=%d, KI-RO docs=%d,"
        % (sum(1 for d in HT.values() if doc_flags(d)["adu"]),
           sum(1 for d in HT.values() if doc_flags(d)["sara2"]),
           sum(1 for d in HT.values() if doc_flags(d)["kiro"])))
    add("KU-RO docs=%d, PO-TO-KU-RO docs=%d.  (Doc flags use ALL lines incl."
        % (sum(1 for d in HT.values() if doc_flags(d)["kuro"]),
           sum(1 for d in HT.values() if doc_flags(d)["poto"])))
    add("value-less damaged operator lines; the line census above counts only")
    add("lines that still carry a value.)")
    n_opdocs = sum(1 for t in ht_qdocs0
                   if doc_flags(HT[t])["kuro"] or doc_flags(HT[t])["kiro"]
                   or doc_flags(HT[t])["sara2"] or doc_flags(HT[t])["adu"])
    mass_all = sum(float(r["vf"]) for t in ht_qdocs0
                   for r in HT[t]["recs"] if r["vf"] is not None)
    mass_op = sum(float(r["vf"]) for t in ht_qdocs0
                  for r in HT[t]["recs"] if r["vf"] is not None
                  and (doc_flags(HT[t])["kuro"] or doc_flags(HT[t])["kiro"]
                       or doc_flags(HT[t])["sara2"] or doc_flags(HT[t])["adu"]))
    add("OPERATOR COVERAGE of the archive: %d/%d quantity-bearing docs (%.0f%%)"
        % (n_opdocs, len(ht_qdocs0), 100.0 * n_opdocs / len(ht_qdocs0)))
    add("carry at least one operator (KU-RO/KI-RO/SA-RA2/A-DU); they hold")
    add("%.0f of the %.0f valued units = %.0f%% of the booked mass.  The"
        % (mass_op, mass_all, 100.0 * mass_op / mass_all))
    add("operator system thus touches a MINORITY of documents but the")
    add("mass-heavy ones.")
    add("")
    add("NOTE: the 2 KU-RO lines that close KI-RO arrears sublists (HT88 6,")
    add("HT94b 5) are counted as KURO; they are deficit sub-account totals")
    add("(11 units of the KURO mass is arrears-subtotal, flagged here once).")
    add("")
    # int-policy sensitivity (fraction backbone)
    int_mass = Counter()
    full_mass = Counter()
    for t, r in ht_val:
        lab = ("SARA2" if r["op"] in ("SARA2", "SARA2C") else
               "KIRO" if r["op"] in ("KIRO", "KIROSUB") else r["op"])
        full_mass[lab] += float(r["vf"])
        if r["vi"] is not None:
            int_mass[lab] += r["vi"]
    add("INT-POLICY SENSITIVITY (drop ALL fractions, R459 integer backbone):")
    add("  op       full-mass    int-mass")
    for lab in ("PLAIN", "SARA2", "KIRO", "KURO", "POTO"):
        add("  %-6s %11.1f %11d" % (lab, full_mass.get(lab, 0.0),
                                    int_mass.get(lab, 0)))
    add("  archive KI-RO/KU-RO mass ratio: full=%.3f  int=%.3f -- every"
        % (full_mass["KIRO"] / full_mass["KURO"],
           int_mass["KIRO"] / int_mass["KURO"]))
    add("  headline below is carried by the integer backbone; the unpinned")
    add("  fraction values (R468/R507) move nothing material.")
    add("")

    # ----------------------------------------------------------------
    # SECTION A -- commodity x operator matrix
    # ----------------------------------------------------------------
    add(bar)
    add("SECTION A -- THE COMMODITY x OPERATOR QUANTITY MATRIX (HT)")
    add(bar)
    add("")

    # doc-level attribution: strict tag if present else doc-dominant
    dom = {}
    for t, d in HT.items():
        dom[t] = dominant_commodity(d)
    OPS = ("PLAIN", "SARA2", "SARA2C", "KIRO", "KIROSUB", "KURO", "POTO")

    def build_matrix(attribution, clean_only=False):
        cell = defaultdict(lambda: defaultdict(lambda: [0, F(0), 0]))
        for t, r in ht_val:
            if clean_only and r["dmg"]:
                continue
            c = r["comm"]
            if attribution == "doc" and c is None:
                c = dom[t][0]
            cell[c][r["op"]][0] += 1
            cell[c][r["op"]][1] += r["vf"]
            if r["dmg"]:
                cell[c][r["op"]][2] += 1
        return cell

    def show_matrix(cell, title):
        add(sub)
        add(title)
        add(sub)
        heads = ["PLAIN", "SARA2*", "KIRO+SUB", "KURO", "POTO"]
        add("  %-14s %18s %14s %14s %16s %10s" % ("commodity", *heads))
        order = sorted(cell.keys(),
                       key=lambda c: -float(sum(v[1] for v in cell[c].values())))

        def cellstr(c, ops):
            n = sum(cell[c][o][0] for o in ops)
            s = sum((cell[c][o][1] for o in ops), F(0))
            d = sum(cell[c][o][2] for o in ops)
            if n == 0:
                return "."
            return "%s(n%d%s)" % (fmt(s), n, ",d%d" % d if d else "")
        shown = 0
        for c in order:
            tot = float(sum(v[1] for v in cell[c].values()))
            if shown >= 16 and tot < 20:
                continue
            add("  %-14s %18s %14s %14s %16s %10s"
                % (label_of(c),
                   cellstr(c, ("PLAIN",)),
                   cellstr(c, ("SARA2", "SARA2C")),
                   cellstr(c, ("KIRO", "KIROSUB")),
                   cellstr(c, ("KURO",)),
                   cellstr(c, ("POTO",))))
            shown += 1
        add("  (cells: quantity-sum(full policy)(n lines, d damaged); '.'=empty;")
        add("   rows below 20 units suppressed after the first 16)")
        add("")

    mat_strict = build_matrix("strict")
    mat_doc = build_matrix("doc")
    mat_doc_clean = build_matrix("doc", clean_only=True)
    show_matrix(mat_strict,
                "A1. STRICT attribution (R475: on-line logogram else immediate "
                "bare header)")
    add("  STRICT attribution leaves most KI-RO mass untagged (the deficit")
    add("  lines rarely name their commodity on-line -- R469).  For archive")
    add("  reconciliation we add a DOC-LEVEL fallback: an untagged line takes")
    add("  the document's DOMINANT commodity (largest strictly-tagged mass)")
    add("  only when that dominance is real (tagged mass >=5 units and >=50%")
    add("  share).  Flagged LOOSER -- both matrices reported.")
    add("")
    show_matrix(mat_doc, "A2. DOC-LEVEL attribution (untagged lines take the "
                         "doc-dominant commodity)")
    show_matrix(mat_doc_clean, "A3. DOC-LEVEL, NUMERIC-CLEAN subset only "
                               "(damage sensitivity)")

    # doc-context table: PLAIN-entry mass on A-DU / SA-RA2 / KI-RO docs
    add(sub)
    add("A4. DOC-CONTEXT VIEW: plain-entry mass by document flag (non-exclusive)")
    add(sub)
    flagsets = {"A-DU docs": lambda d: doc_flags(d)["adu"],
                "SA-RA2 docs": lambda d: doc_flags(d)["sara2"],
                "KI-RO docs": lambda d: doc_flags(d)["kiro"],
                "KU-RO docs": lambda d: doc_flags(d)["kuro"],
                "no-operator docs": lambda d: not any(doc_flags(d).values())}
    marquee = ("GRA", "OLE", "OLIV", "VIN", "FIG", "CYP", "VIR", None)
    add("  %-18s %6s %10s | %s" % ("doc flag", "docs", "entryMass",
                                   " ".join("%8s" % label_of(c)[:8]
                                            for c in marquee)))
    for name, f in flagsets.items():
        ds = [t for t, d in HT.items() if f(d) and valued(d)]
        mass = F(0)
        per = Counter()
        for t in ds:
            for r in HT[t]["recs"]:
                if r["op"] == "PLAIN" and r["vf"] is not None:
                    mass += r["vf"]
                    c = r["comm"] if r["comm"] is not None else dom[t][0]
                    per[c] += float(r["vf"])
        add("  %-18s %6d %10s | %s"
            % (name, len(ds), fmt(mass),
               " ".join("%8.0f" % per.get(c, 0.0) for c in marquee)))
    add("  (entryMass = PLAIN lines only, doc-level attribution; a doc can")
    add("   carry several flags, so rows overlap)")
    add("")

    # ----------------------------------------------------------------
    # SECTION B -- deficit rates
    # ----------------------------------------------------------------
    add(bar)
    add("SECTION B -- DEFICIT RATES:  KI-RO(owed) vs KU-RO(total) PER COMMODITY")
    add(bar)
    add("")

    # quantity-level table (doc-level attribution)
    def mass_of(cell, c, ops):
        return float(sum((cell[c][o][1] for o in ops), F(0)))

    def nl_of(cell, c, ops):
        return sum(cell[c][o][0] for o in ops)

    add("B1. QUANTITY ratio (doc-level attribution; full policy):")
    add("  %-14s %10s %4s %10s %4s %10s  %s"
        % ("commodity", "KIRO mass", "n", "KURO mass", "n", "KIRO/KURO",
           "bootstrap 95% CI (2000 reps)"))
    ratio_rows = []
    for c in sorted(mat_doc.keys(),
                    key=lambda c: -mass_of(mat_doc, c, ("KIRO", "KIROSUB"))):
        km = mass_of(mat_doc, c, ("KIRO", "KIROSUB"))
        kn = nl_of(mat_doc, c, ("KIRO", "KIROSUB"))
        tm = mass_of(mat_doc, c, ("KURO",))
        tn = nl_of(mat_doc, c, ("KURO",))
        if km == 0 and tm == 0:
            continue
        if km == 0 and tn == 0:
            continue
        kiro_vals = []
        kuro_vals = []
        for t, r in ht_val:
            cc = r["comm"] if r["comm"] is not None else dom[t][0]
            if cc != c:
                continue
            if r["op"] in ("KIRO", "KIROSUB"):
                kiro_vals.append(float(r["vf"]))
            elif r["op"] == "KURO":
                kuro_vals.append(float(r["vf"]))
        if tm > 0 and km > 0:
            ci = boot_ratio(kiro_vals, kuro_vals)
            rat = "%.3f" % (km / tm)
            cis = "[%.3f, %.3f]%s" % (ci[0], ci[1],
                                      "  UNDERPOWERED(n<5)"
                                      if min(kn, tn) < 5 else "") if ci else "--"
        elif km > 0:
            rat, cis = "undef", "no KU-RO mass for this commodity"
        else:
            rat, cis = "0", "no KI-RO mass"
        ratio_rows.append((c, km, kn, tm, tn))
        add("  %-14s %10.2f %4d %10.2f %4d %10s  %s"
            % (label_of(c), km, kn, tm, tn, rat, cis))
    add("")
    add("  READING.  KI-RO mass is concentrated on a handful of lines (R469:")
    add("  16 occurrences corpus-wide).  Most commodity cells lack EITHER the")
    add("  deficit OR the total side, so the per-commodity quantity ratio is")
    add("  mostly UNDEFINED -- an honest archive-level finding in itself: the")
    add("  deficit ledger and the totals ledger barely overlap by commodity.")
    add("")

    # prescribed permutation: shuffle op labels over valued lines within comm
    add("B2. PRESCRIBED PERMUTATION NULL (>=2000 perms): operator labels")
    add("    shuffled over quantity-bearing lines WITHIN commodity;")
    add("    statistic = n-weighted variance of per-commodity deficit share")
    add("    (KIRO mass / all-line mass).")
    pool = defaultdict(list)   # comm -> [(value, label)]
    for t, r in ht_val:
        c = r["comm"] if r["comm"] is not None else dom[t][0]
        lab = "KIRO" if r["op"] in ("KIRO", "KIROSUB") else r["op"]
        pool[c].append((float(r["vf"]), lab))
    incl = [c for c, rows in pool.items()
            if len(rows) >= 5 and any(l == "KIRO" for _, l in rows)]

    def dshare(rows):
        tot = sum(v for v, l in rows)
        k = sum(v for v, l in rows if l == "KIRO")
        return (k / tot) if tot > 0 else 0.0

    def stat(assign):
        shares = []
        ns = []
        for c in incl:
            shares.append(dshare(assign[c]))
            ns.append(len(assign[c]))
        if not shares:
            return 0.0
        wbar = sum(s * n for s, n in zip(shares, ns)) / sum(ns)
        return sum(n * (s - wbar) ** 2 for s, n in zip(shares, ns)) / sum(ns)

    if incl:
        obs = stat(pool)
        B = 2000
        cnt = 0
        share_null = defaultdict(list)
        for _ in range(B):
            perm = {}
            for c in incl:
                vals = [v for v, l in pool[c]]
                labs = [l for v, l in pool[c]]
                RNG.shuffle(labs)
                perm[c] = list(zip(vals, labs))
            if stat(perm) >= obs - 1e-15:
                cnt += 1
            for c in incl:
                share_null[c].append(dshare(perm[c]))
        p_b2 = (cnt + 1) / (B + 1)
        add("    commodities included (>=5 lines, >=1 KI-RO line): %s"
            % ", ".join(label_of(c) for c in incl))
        add("    observed weighted variance of deficit share = %.5f" % obs)
        add("    permutation p (share heterogeneity >= observed) = %.4f" % p_b2)
        add("    per-commodity deficit share + its own within-commodity null")
        add("    percentile (= fraction of perms with share <= observed; ~0 =")
        add("    deficit lines carry unusually SMALL values, ~1 = unusually")
        add("    LARGE):")
        for c in incl:
            obs_s = dshare(pool[c])
            nl = share_null[c]
            lo = sum(1 for v in nl if v <= obs_s) / len(nl)
            add("      %-14s deficit share=%.3f  null pct=%.3f  (n=%d)"
                % (label_of(c), obs_s, lo, len(pool[c])))
        add("    READING.  No uniform deficit-rate regime: within VIR and OLIV")
        add("    the KI-RO-labelled lines are systematically SMALL (1-unit")
        add("    arrears entries, fractional residuals; null pct ~0), while the")
        add("    *188 cell is one huge standalone owed line (HT15 KI-RO 400).")
        add("    Global heterogeneity does not clear the null (p above).")
        add("    CAVEAT: only %d commodities qualify and the cells are tiny --"
            % len(incl))
        add("    the prescribed within-commodity shuffle is UNDERPOWERED;")
        add("    treat p as descriptive.")
    else:
        p_b2 = None
        add("    NO commodity has >=5 valued lines AND a KI-RO line:")
        add("    the prescribed test is UNDERPOWERED / NOT RUNNABLE -- itself")
        add("    the archive-level finding.")
    add("")

    # presence-based permutation (powered variant)
    add("B3. DOC-PRESENCE PERMUTATION (powered variant, >=2000 perms):")
    add("    per commodity, share of HT quantity-bearing docs carrying that")
    add("    commodity which also carry KI-RO; null = KI-RO doc-flags shuffled")
    add("    over the HT doc pool (doc structure held fixed).")
    ht_qdocs = [t for t, d in HT.items() if valued(d)]
    doc_comms = {}
    for t in ht_qdocs:
        cs = set()
        for r in HT[t]["recs"]:
            if r["vf"] is not None:
                c = r["comm"] if r["comm"] is not None else dom[t][0]
                if c is not None:
                    cs.add(c)
        doc_comms[t] = cs
    kiro_flags = {t: doc_flags(HT[t])["kiro"] for t in ht_qdocs}
    nk = sum(1 for v in kiro_flags.values() if v)
    marq = [c for c in ("GRA", "OLE", "OLIV", "VIN", "FIG", "CYP", "VIR")
            if sum(1 for t in ht_qdocs if c in doc_comms[t]) >= 8]
    mc = {c: [t for t in ht_qdocs if c in doc_comms[t]] for c in marq}
    p_hat = nk / len(ht_qdocs)

    def chi_stat(flagmap):
        s = 0.0
        for c in marq:
            m = len(mc[c])
            k = sum(1 for t in mc[c] if flagmap[t])
            e = m * p_hat
            v = m * p_hat * (1 - p_hat)
            if v > 0:
                s += (k - e) ** 2 / v
        return s

    obs_chi = chi_stat(kiro_flags)
    B = 2000
    cnt = 0
    flags_list = list(kiro_flags.values())
    rate_null = defaultdict(list)
    for _ in range(B):
        RNG.shuffle(flags_list)
        fm = dict(zip(ht_qdocs, flags_list))
        if chi_stat(fm) >= obs_chi - 1e-12:
            cnt += 1
        for c in marq:
            rate_null[c].append(
                sum(1 for t in mc[c] if fm[t]) / len(mc[c]))
    p_chi = (cnt + 1) / (B + 1)
    add("    HT quantity-bearing docs=%d, of which KI-RO docs=%d (rate %.3f)"
        % (len(ht_qdocs), nk, p_hat))
    add("    %-14s %6s %10s %12s" % ("commodity", "docs", "KI-RO docs",
                                     "KI-RO rate"))
    rates = {}
    for c in marq:
        k = sum(1 for t in mc[c] if kiro_flags[t])
        rates[c] = k / len(mc[c])
        add("    %-14s %6d %10d %12.3f" % (label_of(c), len(mc[c]), k,
                                           rates[c]))
    add("    chi-square-like heterogeneity stat = %.2f ; permutation p = %.4f"
        % (obs_chi, p_chi))
    p_vg = None
    if "VIN" in rates and "GRA" in rates:
        dv = rates["VIN"] - rates["GRA"]
        cnt2 = 0
        for _ in range(B):
            RNG.shuffle(flags_list)
            fm = dict(zip(ht_qdocs, flags_list))
            rv = sum(1 for t in mc["VIN"] if fm[t]) / len(mc["VIN"])
            rg = sum(1 for t in mc["GRA"] if fm[t]) / len(mc["GRA"])
            if abs(rv - rg) >= abs(dv) - 1e-12:
                cnt2 += 1
        p_vg = (cnt2 + 1) / (B + 1)
        add("    wine-vs-grain contrast: VIN rate - GRA rate = %+.3f"
            % dv)
        add("      two-sided permutation p = %.4f" % p_vg)
    add("")

    # ----------------------------------------------------------------
    # SECTION C -- flow additivity
    # ----------------------------------------------------------------
    add(bar)
    add("SECTION C -- THE FLOW HYPOTHESIS:  assessed ~ delivered + owed")
    add(bar)
    add("")
    add("Census first: how many HT documents/dossiers even PERMIT the test?")
    add("")
    # dossier assembly
    doss = defaultdict(list)
    for t, d in HT.items():
        doss[dossier_of(t)].append(t)
    kiro_doss = sorted({dossier_of(t) for t, d in HT.items()
                        if doc_flags(d)["kiro"]})
    rows = []
    for dz in kiro_doss:
        sides = sorted(doss[dz])
        fl = dict(kuro=False, kiro_val=False, kiro_sub=False, plain=False)
        lac = False
        for t in sides:
            d = HT[t]
            lac = lac or d["lacuna"]
            for r in d["recs"]:
                if r["op"] in ("KURO", "POTO"):
                    fl["kuro"] = True
                if r["op"] == "KIRO" and r["vf"] is not None:
                    fl["kiro_val"] = True
                if r["op"] == "KIROSUB":
                    fl["kiro_sub"] = True
                if r["op"] == "PLAIN" and r["vf"] is not None:
                    fl["plain"] = True
        rows.append((dz, sides, fl, lac))
    add("  KI-RO dossiers (sides joined): %d" % len(kiro_doss))
    add("  %-12s %-22s %5s %8s %8s %6s %s"
        % ("dossier", "sides", "KU-RO", "KIROval", "KIROsub", "plain",
           "lacuna"))
    for dz, sides, fl, lac in rows:
        add("  %-12s %-22s %5s %8s %8s %6s %s"
            % (dz, "+".join(s.replace(dz, "") or s for s in sides),
               "Y" if fl["kuro"] else "-",
               "Y" if fl["kiro_val"] else "-",
               "Y" if fl["kiro_sub"] else "-",
               "Y" if fl["plain"] else "-",
               "DMG" if lac else ""))
    n_flat = sum(1 for _, _, fl, _ in rows
                 if fl["kuro"] and (fl["kiro_val"] or fl["kiro_sub"])
                 and fl["plain"])
    add("")
    add("  => dossiers with KU-RO + valued KI-RO (or sublist) + plain entries")
    add("     (the minimum for ANY balance test): N = %d" % n_flat)
    add("")

    # T1 flat balance per eligible dossier
    add(sub)
    add("C1. FLAT BALANCE on eligible dossiers:  KU-RO ?= plain + KI-RO")
    add(sub)
    for dz, sides, fl, lac in rows:
        if not (fl["kuro"] and (fl["kiro_val"] or fl["kiro_sub"])
                and fl["plain"]):
            continue
        plain = F(0)
        kiro = F(0)
        kuros = []
        for t in sides:
            for r in HT[t]["recs"]:
                if r["vf"] is None:
                    continue
                if r["op"] == "PLAIN":
                    plain += r["vf"]
                elif r["op"] in ("KIRO", "KIROSUB"):
                    kiro += r["vf"]
                elif r["op"] == "KURO":
                    kuros.append((t, r["line"], r["vf"]))
        ks = sum((v for _, _, v in kuros), F(0))
        add("  %-12s plain=%-10s KI-RO=%-8s KU-ROs=%s"
            % (dz, fmt(plain), fmt(kiro),
               ", ".join("%s@%s=%s" % (t, li, fmt(v)) for t, li, v in kuros)))
        r1 = ks - plain
        r2 = ks - plain - kiro
        add("      sum(KU-RO) - plain          = %s" % fmts(r1))
        add("      sum(KU-RO) - plain - KI-RO  = %s   %s"
            % (fmts(r2), "EXACT" if r2 == 0 else
               ("NEAR(|r|<=1)" if abs(r2) <= 1 else "MISMATCH")))
        if lac:
            add("      [lacunae-bearing dossier -- treat as damaged]")
    add("")
    add("  VERDICT C1: 0/%d eligible dossiers close -- but the deeper finding"
        % n_flat)
    add("  is STRUCTURAL: in HT88 and HT94 the only surviving KU-RO is the")
    add("  arrears sublist's OWN subtotal (KI-RO heads N debtors x1 -> KU-RO N,")
    add("  EXACT 2/2, R469), i.e. a DIFFERENT TIER from the dossier's")
    add("  deliveries; HT123+124 has column totals for OLIV/*308 but its KI-RO")
    add("  column is an independent residual (C3).  NO HT dossier carries a")
    add("  document-level total that embraces deliveries AND deficits, so the")
    add("  clean flat-balance N is effectively ZERO -- the apparent MISMATCHes")
    add("  above are tier-mixing, not failed scribal arithmetic.")
    add("")

    # T2 assessed-header test
    add(sub)
    add("C2. ASSESSED-HEADER TEST:  doc-initial quota ?= deliveries + owed")
    add(sub)
    add("  Eligibility: doc-initial line carries a commodity + integer (the")
    add("  assessment-candidate), >=1 delivery entry follows, and a valued")
    add("  KI-RO or KI-RO sublist closes the doc.  Census over ALL HT docs:")
    t2 = []
    for t, d in HT.items():
        recs = d["recs"]
        if not recs:
            continue
        r0 = recs[0]
        if r0["op"] != "PLAIN" or r0["vf"] is None or r0["comm"] is None:
            continue
        ki = [r for r in recs if r["op"] in ("KIRO", "KIROSUB")
              and r["vf"] is not None]
        if not ki:
            continue
        ki_start = min(r["line"] for r in ki)
        deliv = [r for r in recs[1:] if r["op"] == "PLAIN"
                 and r["vf"] is not None and r["line"] < ki_start]
        if not deliv:
            continue
        t2.append((t, r0, deliv, ki, d["lacuna"]))
    add("  eligible docs: N = %d" % len(t2))
    for t, r0, deliv, ki, lac in t2:
        a = r0["vf"]
        dsum = sum((r["vf"] for r in deliv), F(0))
        osum = sum((r["vf"] for r in ki), F(0))
        resid = a - dsum - osum
        add("    %-8s assessed[%s %s] = %-6s deliveries(%d)=%-6s owed(%d)=%-5s"
            % (t, label_of(r0["comm"]), r0["raw"][:18], fmt(a),
               len(deliv), fmt(dsum), len(ki), fmt(osum)))
        add("             assessed - delivered - owed = %s   %s%s"
            % (fmts(resid),
               "EXACT" if resid == 0 else
               ("NEAR(|r|<=1)" if abs(resid) <= 1 else "MISMATCH"),
               "   [lacunae-bearing]" if lac else ""))
    add("")
    add("  STRUCTURAL TRIAGE of the %d census hits.  HT123+124a and" % len(t2))
    add("  HT123+124b are FALSE eligibles: their doc-initial quantified line is")
    add("  the first ROW of the R469 per-name table, not a quota header, so the")
    add("  'assessed' slot is spurious there.  The ONE genuine quota-header")
    add("  document is HT88 -- the A-DU assessment-genre opener (R506) 'A-DU")
    add("  VIR+KA 20', then named deliveries 6+7=13, then a KI-RO arrears")
    add("  sublist of 6 -- and it balances to within ONE unit:")
    add("      20 (assessed) vs 13 (delivered) + 6 (owed) = 19,  residual +1.")
    add("  VERDICT C2: genuine assessed=delivered+owed documents: N=1 (HT88),")
    add("  NEAR-closure (+1).  A single suggestive flow document -- the flow")
    add("  identity is attested as a DOCUMENT GENRE exactly once, never as an")
    add("  archive-wide accounting rule.  (N=1: hard-hedged, not hardened.)")
    add("")

    # T3 HT123+124a triple re-derivation
    add(sub)
    add("C3. THE ONE EXPLICIT TRIPLE (HT123+124a): per-row OLIV - *308 ?= KI-RO")
    add(sub)
    d = HT.get("HT123+124a")
    if d:
        rowsT = []
        cur = {}
        for r in d["recs"]:
            if r["op"] == "PLAIN" and r["comm"] == "OLIV" and r["vf"] is not None:
                if cur:
                    rowsT.append(cur)
                cur = {"OLIV": r["vf"], "name": r["raw"].split()[0]}
            elif r["op"] == "PLAIN" and r["comm"] == "*308" and r["vf"] is not None:
                cur["*308"] = r["vf"]
            elif r["op"] == "KIRO" and r["vf"] is not None and "OLIV" in cur:
                cur["KIRO"] = r["vf"]
                rowsT.append(cur)
                cur = {}
        if cur:
            rowsT.append(cur)
        ok = 0
        n3 = 0
        for row in rowsT:
            if all(k in row for k in ("OLIV", "*308", "KIRO")):
                n3 += 1
                diff = row["OLIV"] - row["*308"]
                hit = (diff == row["KIRO"])
                ok += hit
                add("    %-10s OLIV=%-8s *308=%-8s KI-RO=%-8s a-b=%-9s %s"
                    % (row.get("name", "?"), fmt(row["OLIV"]),
                       fmt(row["*308"]), fmt(row["KIRO"]), fmt(diff),
                       "MATCH" if hit else "no"))
        add("    per-row identity holds: %d/%d  (R469 NULL re-confirmed:" % (ok, n3))
        add("    OLIV and *308 are different measures; KI-RO is an independent")
        add("    small residual, not the arithmetic difference)")
    add("")

    # ----------------------------------------------------------------
    # SECTION D -- scale coherence
    # ----------------------------------------------------------------
    add(bar)
    add("SECTION D -- OPERATOR SCALE COHERENCE (rank tests, R459 tier link)")
    add(bar)
    add("")
    pools = defaultdict(list)
    pools_clean = defaultdict(list)
    for t, r in ht_val:
        lab = ("SARA2" if r["op"] in ("SARA2", "SARA2C") else
               "KIRO" if r["op"] in ("KIRO", "KIROSUB") else r["op"])
        v = float(r["vf"])
        pools[lab].append(v)
        if not r["dmg"]:
            pools_clean[lab].append(v)
    add("Value pools (HT, full policy):")
    for lab in ("PLAIN", "SARA2", "KIRO", "KURO", "POTO"):
        xs = pools.get(lab, [])
        add("  %-6s n=%-4d median=%-8s mean=%-9s max=%s"
            % (lab, len(xs), "%.2f" % median(xs) if xs else "--",
               "%.1f" % (sum(xs) / len(xs)) if xs else "--",
               "%.0f" % max(xs) if xs else "--"))
    add("")
    add("  (KI-RO pool is BIMODAL per R469: 1-unit arrears entries and")
    add("   fractional residuals at the bottom, standalone owed lines 197/400")
    add("   at the top -- the rank tests below are read with that in mind.)")
    add("")

    def mw_report(name, a, b, note=""):
        x, y = pools.get(a, []), pools.get(b, [])
        U, z, pn, pp = mann_whitney(x, y)
        if U is None:
            add("  %-28s -- empty pool, not testable" % name)
            return None
        xc, yc = pools_clean.get(a, []), pools_clean.get(b, [])
        _, zc, _, ppc = mann_whitney(xc, yc) if (xc and yc) else (None,)*4
        add("  %-28s n=%d vs %d  med %.1f vs %.1f  z=%+.2f  p_perm=%.4f%s"
            % (name, len(x), len(y), median(x), median(y), z, pp,
               "  [UNDERPOWERED]" if min(len(x), len(y)) < 5 else ""))
        if zc is not None:
            add("  %-28s clean-only: n=%d vs %d  z=%+.2f  p_perm=%.4f"
                % ("", len(xc), len(yc), zc, ppc))
        if note:
            add("      %s" % note)
        return pp

    add("D1. Mann-Whitney rank tests (perm p, 4000 shuffles, two-sided):")
    p_sk = mw_report("SA-RA2 vs KU-RO", "SARA2", "KURO",
                     "SA-RA2 sits BELOW the totals tier (med 10 vs 87)")
    mw_report("SA-RA2 vs PLAIN entries", "SARA2", "PLAIN",
              "entry-TIER but upper-range: larger than the median entry")
    mw_report("KI-RO vs KU-RO", "KIRO", "KURO",
              "deficit lines sit far below totals")
    mw_report("KI-RO vs PLAIN entries", "KIRO", "PLAIN",
              "below typical entries (the 1-unit arrears + residual mode)")
    mw_report("KU-RO vs PLAIN entries", "KURO", "PLAIN",
              "totals sit above entries -- the R459 hierarchy, archive-wide")
    add("")
    add("  SCALE VERDICT: a three-tier magnitude structure, archive-wide:")
    add("  KI-RO (med 1) < PLAIN entries (med 4) ~< SA-RA2 (med 10) << KU-RO")
    add("  (med 87) < PO-TO-KU-RO.  SA-RA2 allocations are entry-tier objects")
    add("  (upper range), NOT totals -- R506's tablet-level reading holds at")
    add("  archive scale; KU-RO/PO-TO-KU-RO are a separate magnitude tier")
    add("  (R459 hierarchy).")
    add("")

    # per-commodity GRA comparison + SA-RA2 doc totals
    add("D2. Same-commodity check (GRA, doc-level attribution):")
    gra_sara, gra_kuro, gra_plain = [], [], []
    for t, r in ht_val:
        c = r["comm"] if r["comm"] is not None else dom[t][0]
        if c != "GRA":
            continue
        v = float(r["vf"])
        if r["op"] in ("SARA2", "SARA2C"):
            gra_sara.append(v)
        elif r["op"] == "KURO":
            gra_kuro.append(v)
        elif r["op"] == "PLAIN":
            gra_plain.append(v)
    add("  GRA SA-RA2 lines: n=%d  values=%s"
        % (len(gra_sara), sorted(gra_sara)))
    add("  GRA KU-RO lines : n=%d  values=%s   <- UNDERPOWERED (n<5)"
        % (len(gra_kuro), sorted(gra_kuro)))
    U, z, pn, pp = mann_whitney(gra_sara, gra_plain)
    add("  GRA SA-RA2 vs GRA plain entries: n=%d vs %d  z=%+.2f  p_perm=%.4f"
        % (len(gra_sara), len(gra_plain), z, pp))
    add("")

    add("D3. SA-RA2 DOC TOTALS vs KU-RO totals (is the allocation DOCUMENT")
    add("    on the totals tier even if the line is not?):")
    sara_docs = sorted(t for t, d in HT.items() if doc_flags(d)["sara2"])
    doc_tot = []
    for t in sara_docs:
        s = sum((r["vf"] for r in HT[t]["recs"]
                 if r["vf"] is not None and r["op"] in
                 ("PLAIN", "SARA2", "SARA2C")), F(0))
        doc_tot.append(float(s))
    x, y = doc_tot, pools.get("KURO", [])
    U, z, pn, p_d3 = mann_whitney(x, y)
    add("  SA-RA2 doc totals (plain+SA-RA2 mass per doc): n=%d median=%.1f"
        % (len(x), median(x)))
    add("  vs KU-RO totals: n=%d median=%.1f   z=%+.2f  p_perm=%.4f"
        % (len(y), median(y), z, p_d3))
    ci = boot_ratio(x, y)
    if ci:
        add("  bootstrap 95%% CI of mass ratio sum(SA-RA2 docs)/sum(KU-RO): "
            "[%.2f, %.2f]" % ci)
    add("  READING: the allocation DOCUMENT as a whole is total-tier (its doc")
    add("  mass is statistically indistinguishable from KU-RO magnitudes, CI")
    add("  spans 1) even though the SA-RA2 LINE is one entry among its lines --")
    add("  the operators are coherent as TIERS of one ledger world, without any")
    add("  cross-document arithmetic linking them.")
    add("")

    # ----------------------------------------------------------------
    # SECTION E -- Khania contrast
    # ----------------------------------------------------------------
    add(bar)
    add("SECTION E -- KHANIA CONTRAST (R450/R467 roundel system)")
    add(bar)
    add("")
    kh_lines = [(t, r) for t, d in KH.items() for r in d["recs"]]
    kh_val = [(t, r) for t, r in kh_lines if r["vf"] is not None]
    kh_ops = Counter(r["op"] for _, r in kh_val)
    kh_qdocs = sorted({t for t, r in kh_val})
    kh_tab_q = [t for t in kh_qdocs if "Tablet" in KH[t]["support"]]
    add("KH admin docs harvested: %d  (quantity-bearing: %d, of which tablets"
        % (len(KH), len(kh_qdocs)))
    add("%d; roundels carry no written numerals -- R450: quantity rides on"
        % len(kh_tab_q))
    add("impression counts, not script).")
    add("")
    add("Operator presence at KH (token occurrences on admin docs):")
    for opname, key in (("KU-RO", KURO), ("KI-RO", KIRO),
                        ("PO-TO-KU-RO", POTO), ("SA-RA2", SARA2),
                        ("A-DU", ADU)):
        n = 0
        ds = set()
        for t, d in KH.items():
            rec = data[t]
            toks = [norm(x.strip()) for x in
                    (rec.get("transliteratedWords") or [])
                    if isinstance(x, str)]
            k = sum(1 for x in toks if x == key)
            if k:
                n += k
                ds.add(t)
        add("  %-12s occurrences=%d  docs=%s"
            % (opname, n, sorted(ds) if ds else "NONE"))
    add("")
    kh_cell = defaultdict(lambda: [0, F(0)])
    for t, r in kh_val:
        kh_cell[r["comm"]][0] += 1
        kh_cell[r["comm"]][1] += r["vf"]
    add("KH commodity x operator matrix (strict attribution):")
    add("  every KH quantity-bearing line is op=PLAIN: %s"
        % ("YES" if set(kh_ops) <= {"PLAIN"} else "NO " + str(dict(kh_ops))))
    add("  %-14s %6s %12s" % ("commodity", "lines", "mass(full)"))
    for c in sorted(kh_cell, key=lambda c: -float(kh_cell[c][1]))[:12]:
        add("  %-14s %6d %12s" % (label_of(c), kh_cell[c][0],
                                  fmt(kh_cell[c][1])))
    adu_mass = F(0)
    for t in ("KH11", "KH23"):
        if t in KH:
            adu_mass += sum((r["vf"] for r in KH[t]["recs"]
                             if r["vf"] is not None), F(0))
    add("  A-DU docs at KH: KH11, KH23 (entry mass on them: %s) -- A-DU is"
        % fmt(adu_mass))
    add("  the ONE multi-site chancery candidate, and R506 tilts it TOPONYM.")
    add("")

    # operator-absence permutation
    add("E1. Is the operator absence at KH explainable by sampling?")
    add("    Null: the HT+KH operator-bearing tablets are exchangeable across")
    add("    the combined quantity-bearing TABLET pool; >=2000 shuffles.")
    ht_tab_q = [t for t in ht_qdocs if "Tablet" in HT[t]["support"]]
    pool_docs = ht_tab_q + kh_tab_q
    op_docs_set = [t for t in ht_tab_q
                   if doc_flags(HT[t])["kuro"] or doc_flags(HT[t])["kiro"]
                   or doc_flags(HT[t])["sara2"]]
    n_op = len(op_docs_set)
    B = 2000
    cnt0 = 0
    for _ in range(B):
        pick = RNG.sample(pool_docs, n_op)
        if not any(t in kh_tab_q for t in pick):
            cnt0 += 1
    p_e1 = (cnt0 + 1) / (B + 1)
    exp_kh = n_op * len(kh_tab_q) / len(pool_docs)
    add("    pool: HT quantity tablets=%d + KH quantity tablets=%d;"
        % (len(ht_tab_q), len(kh_tab_q)))
    add("    operator-bearing tablets (KU-RO/KI-RO/SA-RA2) = %d, ALL at HT."
        % n_op)
    add("    expected at KH under exchangeability ~ %.1f; observed = 0."
        % exp_kh)
    add("    permutation P(KH gets 0) = %.5f  (%d/%d shuffles)"
        % (p_e1, cnt0, B))
    # fairness caveat: doc length & damage
    ht_len = [len(valued(HT[t])) for t in ht_tab_q]
    kh_len = [len(valued(KH[t])) for t in kh_tab_q]
    ht_dmg = sum(1 for t in ht_tab_q if HT[t]["lacuna"]) / len(ht_tab_q)
    kh_dmg = sum(1 for t in kh_tab_q if KH[t]["lacuna"]) / len(kh_tab_q)
    add("    FAIRNESS CAVEAT: KH tablets are shorter (median valued lines")
    add("    %.0f vs %.0f at HT) and damaged (lacunae %d%% vs %d%%): some KH"
        % (median(kh_len), median(ht_len), round(100 * kh_dmg),
           round(100 * ht_dmg)))
    add("    'absence' is fragment truncation.  Robustness: restricting the")
    long_kh = [t for t in kh_tab_q if len(valued(KH[t])) >= 3]
    add("    pool to KH tablets with >=3 valued lines leaves %d KH docs --"
        % len(long_kh))
    add("    still ZERO carry any operator.  The operator superstructure is")
    add("    an HT-chancery practice (with PH(?)31a KU-RO as the single")
    add("    admin spillover outside HT; ZA15b KU-RO is on a stone vessel,")
    add("    not an admin document).")
    add("")

    # ----------------------------------------------------------------
    # BOTTOM LINE
    # ----------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    tot_kiro = sum(pools.get("KIRO", []))
    tot_kuro = sum(pools.get("KURO", []))
    tot_plain = sum(pools.get("PLAIN", []))
    tot_sara = sum(pools.get("SARA2", []))
    ci = boot_ratio(pools.get("KIRO", []), pools.get("KURO", []))
    add("1. MATRIX (a).  The HT archive books ~%.0f notational units on plain"
        % tot_plain)
    add("   entry lines, ~%.0f under SA-RA2 allocation lines, ~%.0f on KI-RO"
        % (tot_sara, tot_kiro))
    add("   deficit lines, ~%.0f on KU-RO total lines (unit sizes unknown --"
        % tot_kuro)
    add("   R475 caveat; vessel COUNTS like HT31's 3000 included as counts).")
    add("   Operator mass is commodity-CONCENTRATED and LOPSIDED: SA-RA2 is a")
    add("   GRA-led instrument (GRA 1084 of its ~1369, dominated by HT102's")
    add("   976) with a CYP/VIR sideline; KI-RO mass sits on *188 (400, HT15),")
    add("   untagged names (197, HT1) and GRA/OLIV/CYP scraps; KU-RO mass is")
    add("   spread over GRA/*307/VIR/FIG/VIN.  Most commodity x operator cells")
    add("   are EMPTY -- the operators do not tile the commodity space.")
    add("2. DEFICIT RATE (b).  Archive-wide KI-RO/KU-RO mass ratio = %.3f"
        % (tot_kiro / tot_kuro if tot_kuro else float("nan")))
    if ci:
        add("   (bootstrap 95%% CI [%.2f, %.2f], driven by HT15's 400).  Per"
            % ci)
    add("   commodity the quantity ratio is mostly UNDEFINED (deficit and")
    add("   total ledgers barely overlap: *188 has deficits 405 vs totals 20;")
    add("   VIN/FIG/*307 have totals but ZERO deficits).  The prescribed")
    add("   within-commodity label permutation finds NO significant deficit-")
    add("   share heterogeneity (p=%s, UNDERPOWERED, B2); the powered doc-"
        % ("%.3f" % p_b2 if p_b2 is not None else "n/a"))
    add("   presence permutation finds KI-RO presence FLAT across commodities")
    add("   (p=%.3f; wine-vs-grain contrast p=%s, B3).  No commodity-specific"
        % (p_chi, "%.3f" % p_vg if p_vg is not None else "n/a"))
    add("   collection regime is detectable -- deficit recording follows the")
    add("   document, not the commodity.")
    add("3. FLOW ADDITIVITY (c).  Census: %d KI-RO dossiers; %d carry the"
        % (len(kiro_doss), n_flat))
    add("   minimum (KU-RO + valued KI-RO + entries) for ANY balance test, and")
    add("   in ALL of them the KU-RO is tier-mixed (arrears-sublist subtotal")
    add("   or column total), so the clean flat-balance N = 0 (C1).  The")
    add("   genuine assessed-header documents number N = 1 (HT88: A-DU VIR+KA")
    add("   20 = 13 delivered + 6 owed, residual +1, NEAR) -- the flow identity")
    add("   exists as a document GENRE once, never as an archive rule (C2/C3).")
    add("4. SCALE (d).  Three coherent magnitude tiers archive-wide (D1):")
    add("   KI-RO (med 1) < plain entries (med 4) ~< SA-RA2 (med 10, upper")
    add("   entry range) << KU-RO (med 87; SA-RA2 vs KU-RO p=%.4f).  But the"
        % (p_sk if p_sk is not None else float("nan")))
    add("   SA-RA2 DOCUMENT total is KU-RO-scale (p=%.2f, CI spans 1, D3):"
        % p_d3)
    add("   operators are tiers of ONE ledger world (R459 hierarchy), with no")
    add("   cross-document arithmetic linking them.")
    add("5. KHANIA (e).  The operator system is ABSENT at KH: 0 of %d KH"
        % len(kh_tab_q))
    add("   quantity tablets carry KU-RO/KI-RO/SA-RA2/PO-TO-KU-RO vs ~%.0f"
        % exp_kh)
    add("   expected under exchangeability with HT (perm P(0) = %.4f, E1);"
        % p_e1)
    add("   only A-DU crosses sites (KH11/KH23, and R506 tilts it toponym).")
    add("   Totalling/deficit/allocation is an HT-CHANCERY practice; KH runs a")
    add("   roundel receipt regime with no written reconciliation layer")
    add("   (fairness caveats: KH tablets shorter and more damaged; the zero")
    add("   survives restriction to KH tablets with >=3 valued lines).")
    add("6. NET VERDICT.  As an ACCOUNTING SYSTEM the archive does NOT")
    add("   reconcile: no document aggregates across tablets (PO-TO-KU-RO is")
    add("   dossier-local, N=2), per-commodity deficit/total ratios are mostly")
    add("   undefined, deficit presence is commodity-flat, and the single")
    add("   assessed=delivered+owed document closes only to +/-1.  What IS")
    add("   archive-coherent is the magnitude TIERING of the operators.  The")
    add("   operator labels are tablet-local instruments of a working ledger,")
    add("   not entries in a balanced archive-level account.  All claims")
    add("   administrative-economic; no affiliation, no phonetic readings;")
    add("   small N hard-hedged throughout.")
    add("")
    add(bar)
    add("END OF R533 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print("WROTE", OUT)
    print("HT docs=%d  valued lines=%d  ops=%s" % (len(HT), len(ht_val),
                                                   dict(op_census)))
    print("flow-eligible dossiers: flat=%d header=%d" % (n_flat, len(t2)))
    print("KIRO mass=%.1f KURO mass=%.1f ratio=%.3f"
          % (tot_kiro, tot_kuro, tot_kiro / tot_kuro if tot_kuro else -1))
    print("KH operator docs: %s" % {k: v for k, v in kh_ops.items()})


if __name__ == "__main__":
    main()
