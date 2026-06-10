"""R551 -- THE *188 DOSSIER: the sign that carries the corpus's largest
deficit mass, profiled end to end (attestations / magnitudes / slot class /
HT15 / cross-sign context), on the r544 A-DU dossier model.

BACKGROUND.
  R533  archive flow matrix: KI-RO (deficit) mass concentrates on *188
        (HT15's 400-unit deficit; *188 deficits 405 vs totals 20, doc-level
        attribution) -- the single largest arrears object in the corpus;
  R469  HT15 '*188 . KI-RO 400' is one of 4 STANDALONE owed lines;
  R501  typed *188 as POLYFUNCTIONAL (4 functions; lead=ligature, attest=32,
        docs=28) among the second-tier *NNN signs -- but never centred it;
  R487  profiled the *301 pivot (5 register-conditioned functions);
  R537  used the *188 family as CLASSIFIER anchors (cluster 2 = {*188,
        MA-KA-RI-TE}, purity 0.50) -- *188's own class was never adjudicated
        and the CLASSIFIER anchor class failed its own held-out recovery
        (precision 0.21);
  R544  the A-DU dossier model: complete attestation print + nearest-class
        battery + the ATTRACTOR-CLASS confound lesson (a nominal winner
        means little when the population attractor wins most shuffles).

WHAT IS NEW (no prior round centred *188).
  (a) the COMPLETE attestation dossier -- all *188-bearing tokens (bare,
      ligature *86+*188 / *86+'*188' / *337+*188 / *188+KU, hyphen compounds
      *188-DU / *188-*308 / *188-*86 / *188-DU-SE / SU-PU2-*188 / PA3-*188)
      with document, site, support, slot, neighbours, numeral adjacency,
      attached quantities, full line + doc context, BOTH STREAMS checked
      (transliteration vs glyph codepoints: AB188 = U+10653 + the four
      precomposed ligature codepoints identified empirically);
  (b) the magnitude profile of the quantities *188 governs, against the
      r539 single-regime commodity baselines and the r504/r512 count-unit
      classes, with the r499 fraction-attachment (measure) signature;
  (c) an r537-style slot battery adjudicated against FOUR validated anchor
      classes (commodity logogram / count-unit / classifier / category-tag)
      with a label-shuffle null (B=4000) and the r544 attractor confound
      reported explicitly; the register split (tablet life vs sealing life)
      run as separate target vectors;
  (d) the HT15 400-unit deficit document read closely + the r469 arrears
      companions (HT1, HT30, HT34, HT123+124b);
  (e) cross-sign context: is *188 in the *301-stratified family or
      independent?  Doc-level co-occurrence with *301/*304/*306/*308/*312/
      *86/*337 under permutation nulls;
  (f) a hedged four-way verdict: COMMODITY-LIKE / UNIT-LIKE / TAG-LIKE /
      SUI-GENERIS, with future discriminators.

DISCIPLINE.
  R464 numeral guard (R490.is_numeral: a token containing '*' or a Latin
  letter is NEVER a numeral; subscript digits are folded by norm(), never
  read as quantities; bare 3-digit integers are QUANTITIES, never signs).
  Zakros ID-series gate (R529/R534): ^ZA<number>[ab]?$ records are TABLETS
  regardless of the bulk 'Stone vessel' support tag.  Damage protocol
  (r547): a slot is DAMAGED iff U+1076B appears in the transliterated token
  OR in its parallel glyph token; '?', '[?]', '≈' are reading uncertainty,
  NOT damage.  Fraction policy = r533 'full' (editor fraction values; only
  J=1/2 and 1/8 robustly pinned; raw glyph fractions valued only from
  r507-pinned codepoints, else UNVALUED and flagged).  FIREWALL: class-level
  function claims only; NO phonetic reading, NO substrate/affiliation claim.
  *188's N = 32 token-occurrences on 28 documents; every subdivision is
  smaller -- small-N quantified throughout, UNDERPOWERED verdicts stand.

Inputs (read-only): E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output            : E:/OneDrive/Coding/LinA/analysis/r551_sign188_dossier_results.txt
Stdlib only (imports the local stdlib-only modules R490/R476 like r537/r544).
Do NOT commit (the user commits).
"""
from __future__ import annotations

import io
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction as F

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R490          # noqa: E402
import r476_document_genre_typology as R476         # noqa: E402

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r551_sign188_dossier_results.txt"

SEED = 551
B_PERM = 4000               # >= 2000 mandated
SIGN = "*188"
AB188 = 0x10653             # LINEAR A SIGN AB188
DAMAGE = "\U0001076b"
HT = "Haghia Triada"

ZA_TAB_RE = re.compile(r"^ZA(\d+)([ab])?$")

# r533 fraction machinery ('full' policy)
FRAC = {
    "¹⁄₂": F(1, 2), "¹⁄₃": F(1, 3), "¹⁄₄": F(1, 4), "¹⁄₅": F(1, 5),
    "¹⁄₆": F(1, 6), "¹⁄₇": F(1, 7), "¹⁄₈": F(1, 8), "¹⁄₁₆": F(1, 16),
    "²⁄₃": F(2, 3), "²⁄₅": F(2, 5), "³⁄₄": F(3, 4), "³⁄₈": F(3, 8),
    "³⁄₅": F(3, 5), "⁴⁄₅": F(4, 5), "⁵⁄₈": F(5, 8),
    "≈ ¹⁄₄": F(1, 4), "≈ ¹⁄₆": F(1, 6), ".3": F(3, 10),
    "13/20": F(13, 20), "1/2": F(1, 2),
}
PINNED_CP = {0x10746: F(1, 2), 0x10744: F(1, 8),
             0x10743: F(1, 4), 0x10749: F(3, 20)}
FRAC_LO, FRAC_HI = 0x10740, 0x1077F

OPSET = ["KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO", "A-DU"]
TOPOSET = ["PA-I-TO", "U-MI-NA-SI", "SU-KI-RI-TA"]

ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA",
                  "GO", "PK", "TY", "PS", "WY", "KE")
COMMODITY_HEADS = ("GRA", "OLE", "OLIV", "VIN", "FIC", "FIG", "CYP", "VIR",
                   "MUL", "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL",
                   "HIDE", "LANA", "AROM", "CROC", "FAR")
NICE = {"GRA": "GRA grain", "OLE": "OLE oil", "OLIV": "OLIV olives",
        "VIN": "VIN wine", "FIG": "FIG figs(NI)", "CYP": "CYP spice",
        "VIR": "VIR people", "HIDE": "HIDE hides", "KU": "KU"}

# slot-battery anchor classes (validated by prior rounds; *301 EXCLUDED as
# the 5-function pivot/attractor R487; *86 and *337 EXCLUDED for leakage --
# they are *188's own ligature partners, their occurrence sets are *188's)
ANCHOR_CLASSES = {
    "COMMODITY-LOG": ["GRA", "VIN", "OLE", "OLIV", "CYP", "VIR"],
    "COUNT-UNIT": ["*304", "*308", "*305", "*306", "*312", "*316",
                   "*22F", "*131C"],
    "CLASSIFIER": ["*307", "*401", "*311"],
    "CATEGORY-TAG": ["*164", "*411"],
}
CLASS_ORDER = ["COMMODITY-LOG", "COUNT-UNIT", "CLASSIFIER", "CATEGORY-TAG"]

GENRES = R476.GENRE_ORDER
CTX = ["NUM", "OP", "TOPO", "FORM", "COM", "PN", "OTH", "SELF", "EDGE"]
SUPCLASSES = ["TABLET", "NODULE", "ROUNDEL", "VESSEL", "LAMES", "BAR",
              "OTHER"]
SCAL_NAMES = [
    "line-initial", "line-final", "sole-on-line", "doc-initial(header)",
    "doc-final", "right-is-numeral", "numeral-later-in-line",
    "right-is-commodity", "line-has-commodity", "doc-has-operator",
    "single-line-doc", "mean-line-len/8", "mean-doc-lines/12",
]

BUF = io.StringIO()
BAR = "=" * 78
SUB = "-" * 78


def w(s=""):
    BUF.write(s + "\n")


def wrap(s, width=76, indent="  "):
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
# helpers
# ===========================================================================
def disp(s):
    """Render the U+1076B lacuna siglum readably."""
    return (s or "").replace(DAMAGE, "[…]")


def units_of(tok_norm):
    parts = re.split(r"[+\-]", tok_norm or "")
    out = []
    for p in parts:
        p = p.strip("'\"[]?≈ ")
        if p:
            out.append(p)
    return out


def bears(tok, sign):
    """token carries SIGN as a unit (covers bare, hyphen compounds and
    '+' ligatures incl. the quoted *86+'*188' variant)."""
    if not isinstance(tok, str):
        return False
    if R490.is_structural(tok) or R490.is_numeral(tok):
        return False
    return sign in units_of(R490.norm(tok))


def support_of(data, tid):
    raw = (data[tid].get("support") or "?").strip()
    if ZA_TAB_RE.match(tid) and raw != "Tablet":
        return "Tablet", raw + " [ZA-gate -> Tablet]"
    return raw, raw


def support_class(s):
    s = (s or "").lower()
    if "tablet" in s:
        return "TABLET"
    if "nodule" in s or "seal" in s:
        return "NODULE"          # sealings fold into the nodule class
    if "roundel" in s:
        return "ROUNDEL"
    if "lames" in s:
        return "LAMES"
    if "bar" in s:
        return "BAR"
    if "vessel" in s or "vase" in s:
        return "VESSEL"
    return "OTHER"


def site_of(data, tid):
    return (data[tid].get("site") or "?").strip()


def lines_tg(rec):
    """lines of (translit, glyph) pairs; '\\n' splits; everything else kept
    (structural tokens retained for display, filtered later for features).
    The single corpus-wide tw/words length mismatch (KNZg57b) zips short."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    if len(wd) < len(tw):
        wd = wd + [""] * (len(tw) - len(wd))
    lines, cur = [], []
    for t, g in zip(tw, wd):
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
            continue
        cur.append((t, g if isinstance(g, str) else ""))
    if cur:
        lines.append(cur)
    return lines


def content_view(line):
    """non-structural tokens of a (t,g) line (numerals kept; dividers,
    pure-lacuna and empty tokens dropped) -- the r506/r544 line model."""
    return [(t, g) for (t, g) in line if not R490.is_structural(t)]


def slot_damaged(t, g):
    """r547 protocol: U+1076B in either stream's token = damaged slot."""
    return (DAMAGE in (t or "")) or (DAMAGE in (g or ""))


def ctx_of(raw, self_sign=None):
    if raw in ("^", "$"):
        return "EDGE"
    if R490.is_numeral(raw):
        return "NUM"
    t = R490.norm(raw)
    if self_sign is not None and self_sign in units_of(t):
        return "SELF"
    if t in OPSET:
        return "OP"
    if t in TOPOSET:
        return "TOPO"
    if t in R490.READ_CULT_VALUE or t in R490.FUNCTION_CULT_REGISTER:
        return "FORM"
    cls = R490.tok_class(t)
    if cls in ("LOGOGRAM", "STAR"):
        return "COM"
    if t in R490.READ_LOGOGRAM_HEADS or R490.has_commodity_unit(t):
        return "COM"
    if R490.is_pn_shaped(t):
        return "PN"
    return "OTH"


# ---------------------------------------------------------------- quantities
def tw_int(tok):
    s = (tok or "").strip()
    return int(s) if s.isdecimal() else None      # R464: never .isdigit()


def tw_frac(tok):
    s = (tok or "").strip()
    return FRAC.get(s)


def glyph_frac(tok):
    bare = (tok or "").replace(DAMAGE, "").strip()
    if not bare or not all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return None, False
    vals = [PINNED_CP.get(ord(c)) for c in bare]
    if all(v is not None for v in vals):
        return sum(vals, F(0)), False
    return None, True


def qty_of_run(run):
    """value of a numeral-token run [(t,g)...] under the full policy.
    -> dict(value Fraction|None, has_int, has_frac, dmg, unvalued)"""
    val = F(0)
    got = has_int = has_frac = dmg = unval = False
    for t, g in run:
        iv = tw_int(t)
        if iv is not None:
            val += iv
            got = has_int = True
            if slot_damaged(t, g):
                dmg = True
            continue
        fv = tw_frac(t)
        if fv is None:
            fv, u = glyph_frac(t)
            if u:
                unval = True
                has_frac = True
                if slot_damaged(t, g):
                    dmg = True
                continue
        if fv is not None:
            val += fv
            got = True
            has_frac = True
            if slot_damaged(t, g):
                dmg = True
    return {"value": (val if got else None), "has_int": has_int,
            "has_frac": has_frac, "dmg": dmg, "unvalued": unval}


def fmt(v):
    if v is None:
        return "."
    if isinstance(v, int):
        return str(v)
    iv = int(v)
    rem = v - iv
    if rem == 0:
        return str(iv)
    if iv == 0:
        return "%d/%d" % (rem.numerator, rem.denominator)
    return "%d+%d/%d" % (iv, rem.numerator, rem.denominator)


# ---------------------------------------------------------------- stats
def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return None
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    hw = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, cen - hw), min(1.0, cen + hw))


def ranks_avg(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    rk = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        for k2 in range(i, j + 1):
            rk[order[k2]] = r
        i = j + 1
    return rk


def mw_perm(x, y, rng, nperm=B_PERM):
    """two-sided rank-sum permutation; returns (z, p)."""
    if not x or not y:
        return None, None
    pooled = list(x) + list(y)
    rk = ranks_avg(pooled)
    nx = len(x)
    obs = sum(rk[:nx])
    exp = nx * (len(pooled) + 1) / 2
    idx = list(range(len(pooled)))
    devs = []
    ge = 0
    for _ in range(nperm):
        rng.shuffle(idx)
        s = sum(rk[i] for i in idx[:nx])
        devs.append(s - exp)
        if abs(s - exp) >= abs(obs - exp) - 1e-12:
            ge += 1
    p = (1 + ge) / (nperm + 1)
    s_ = sd(devs)
    zv = (obs - exp) / s_ if s_ > 0 else 0.0
    return zv, p


def prop_perm_gt(flags_a, flags_b, rng, nperm=B_PERM):
    """one-sided permutation p that pool A's TRUE-rate exceeds pool B's."""
    obs = mean(flags_a) - mean(flags_b)
    pooled = list(flags_a) + list(flags_b)
    na = len(flags_a)
    ge = 0
    for _ in range(nperm):
        rng.shuffle(pooled)
        d = mean(pooled[:na]) - mean(pooled[na:])
        if d >= obs - 1e-12:
            ge += 1
    return (1 + ge) / (nperm + 1)


def cos(u, v):
    du = dv = dot = 0.0
    for a, b in zip(u, v):
        dot += a * b
        du += a * a
        dv += b * b
    if du <= 0 or dv <= 0:
        return 0.0
    return dot / math.sqrt(du * dv)


def l2block(vec):
    n = math.sqrt(sum(x * x for x in vec))
    return vec[:] if n <= 0 else [x / n for x in vec]


def ppmi_profile(counts, total, bg, vocab):
    out = []
    for c in vocab:
        cnt = counts.get(c, 0)
        if cnt <= 0 or total <= 0 or bg.get(c, 0.0) <= 0.0:
            out.append(0.0)
        else:
            out.append(max(0.0, math.log((cnt / total) / bg[c])))
    return out


def centroid(vecs):
    n = len(vecs)
    d = len(vecs[0])
    return [sum(v[i] for v in vecs) / n for i in range(d)]


# ===========================================================================
# r533-compatible line harvest (operator context + strict/doc attribution)
# ===========================================================================
def is_admin(data, tid):
    sup, _ = support_of(data, tid)
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def commodity_of(tok):
    """r533 conservative head mapping (NI -> FIG; *NNN keep '*' tag).
    NB '*86+*188' -> '*86'; 'SU-PU2-*188' -> None: the r533 STRICT rule."""
    if not isinstance(tok, str):
        return None
    t = R490.norm(tok).strip()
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


def harvest_lines(data):
    """every quantity-bearing line of every admin doc -> dict rows with
    operator context, strict head, value, damage, unvalued flags.
    Attribution semantics are r533's VERBATIM: on-line commodity first,
    else a STICKY header-carry (armed by a value-less PLAIN/SA-RA2 line
    that names a commodity; reset by KU-RO/PO-TO-KU-RO/value-less-at-
    KI-RO); KIROSUB armed by a line-initial value-less KI-RO with a
    KU-RO later in the doc; SA-RA2C = numeral-only continuation."""
    rows = []
    for tid, rec in data.items():
        if not is_admin(data, tid):
            continue
        ls = lines_tg(rec)
        cls = [content_view(l) for l in ls]
        norms = [[R490.norm(t) for t, _g in cl] for cl in cls]
        vals = []
        for cl in cls:
            run = [(t, g) for (t, g) in cl if R490.is_numeral(t)]
            vals.append(qty_of_run(run))
        kuro_idx = [i for i, ns in enumerate(norms) if "KU-RO" in ns]
        # operator context per line (r533 verbatim)
        ops = []
        kirosub_armed = False
        for i, ns in enumerate(norms):
            if "PO-TO-KU-RO" in ns:
                op = "POTO"
            elif "KU-RO" in ns:
                op = "KURO"
            elif "KI-RO" in ns:
                op = "KIRO"
            elif "SA-RA2" in ns:
                op = "SARA2"
            else:
                op = "PLAIN"
            first = ns[0] if ns else None
            if (op == "KIRO" and first == "KI-RO"
                    and vals[i]["value"] is None
                    and any(k > i for k in kuro_idx)):
                kirosub_armed = True
            elif op in ("KURO", "POTO", "SARA2"):
                kirosub_armed = False
            elif op == "KIRO":
                kirosub_armed = False
            if op == "PLAIN" and kirosub_armed:
                op = "KIROSUB"
            ops.append(op)
        # strict commodity: on-line first head, else sticky header-carry
        strict = []
        carry = None
        for i, cl in enumerate(cls):
            cs = []
            for t, _g in cl:
                c = commodity_of(t)
                if c and c not in cs:
                    cs.append(c)
            vf = vals[i]["value"]
            if cs:
                comm = cs[0]
            elif carry is not None and vf is not None:
                comm = carry
            else:
                comm = None
            if vf is None:
                if cs and ops[i] in ("PLAIN", "SARA2"):
                    carry = cs[0]
                if ops[i] in ("KURO", "POTO", "KIRO"):
                    carry = None
            else:
                if ops[i] in ("KURO", "POTO"):
                    carry = None
            strict.append(comm)
        # SA-RA2 numeral-only continuation pass (r533)
        for i in range(len(cls) - 1):
            if ops[i] == "SARA2" and vals[i]["value"] is None:
                j = i + 1
                if (ops[j] == "PLAIN" and vals[j]["value"] is not None
                        and cls[j]
                        and all(R490.is_numeral(t) for t, _g in cls[j])):
                    ops[j] = "SARA2C"
                    if strict[j] is None:
                        strict[j] = strict[i]
        for i, cl in enumerate(cls):
            v = vals[i]
            if v["value"] is None and not v["unvalued"]:
                continue
            rows.append({
                "tid": tid, "li": i, "ctx": ops[i],
                "strict": strict[i], "value": v["value"],
                "dmg": v["dmg"], "unvalued": v["unvalued"],
                "has_frac": v["has_frac"],
                "site": site_of(data, tid),
                "heads": {commodity_of(t) for t, _g in cl
                          if commodity_of(t)},
                "line": " ".join(disp(t) for t, _g in cl),
            })
    return rows


def doc_dominant(rows):
    """r533 doc-level fallback: dominant strictly-tagged PLAIN commodity per
    doc (mass >= 5 and >= 50% of the doc's tagged PLAIN mass)."""
    bytid = defaultdict(lambda: defaultdict(F))
    for r in rows:
        if r["ctx"] == "PLAIN" and r["strict"] and r["value"] is not None:
            bytid[r["tid"]][r["strict"]] += r["value"]
    dom = {}
    for tid, masses in bytid.items():
        tot = sum(masses.values(), F(0))
        if tot <= 0:
            continue
        head, m = max(masses.items(), key=lambda kv: kv[1])
        if m >= 5 and m * 2 >= tot:
            dom[tid] = head
    return dom


# ===========================================================================
# occurrence harvest for the battery (SIGN level)
# ===========================================================================
def sign_members(key):
    """token-membership predicate per anchor/target key."""
    def pred(tok):
        return bears(tok, key)
    return pred


def harvest_sign(data, key, doc_filter=None):
    """every occurrence of a KEY-bearing token; r544 feature schema."""
    pred = sign_members(key)
    occ = []
    for tid, rec in data.items():
        if doc_filter and not doc_filter(tid):
            continue
        tw = rec.get("transliteratedWords") or []
        if not any(isinstance(t, str) and pred(t) for t in tw):
            continue
        ls = [content_view(l) for l in lines_tg(rec)]
        ls = [l for l in ls if l]
        n = len(ls)
        for li, cl in enumerate(ls):
            for ci, (t, g) in enumerate(cl):
                if not pred(t):
                    continue
                right = cl[ci + 1][0] if ci + 1 < len(cl) else "$"
                rg = cl[ci + 1][1] if ci + 1 < len(cl) else ""
                left = cl[ci - 1][0] if ci > 0 else "^"
                run = []
                for t2, g2 in cl[ci + 1:]:
                    if R490.is_numeral(t2):
                        run.append((t2, g2))
                    else:
                        break
                q = qty_of_run(run)
                sup, supdisp = support_of(data, tid)
                occ.append({
                    "tid": tid, "site": site_of(data, tid),
                    "sup": sup, "supdisp": supdisp,
                    "supc": support_class(sup),
                    "tok": R490.norm(t), "raw": t, "glyph": g,
                    "dmg": slot_damaged(t, g),
                    "li": li, "n": n, "ci": ci, "llen": len(cl),
                    "left": left, "right": right,
                    "lctx": ctx_of(left, key), "rctx": ctx_of(right, key),
                    "right_num": (R490.is_numeral(right)
                                  if right != "$" else False),
                    "rnum_dmg": slot_damaged(right, rg)
                                if right != "$" else False,
                    "num_later": any(R490.is_numeral(x)
                                     for x, _ in cl[ci + 1:]),
                    "att": q,
                    "line_has_com": any(ctx_of(x, key) == "COM"
                                        for x, _ in cl),
                    "line_ops": sorted({R490.norm(x) for x, _ in cl}
                                       & set(OPSET)),
                    "line": " ".join(disp(x) for x, _ in cl),
                })
    return occ


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    rng = random.Random(SEED)
    data = R490.load()
    n_rec = len(data)

    # ------------------------------------------------------------------
    # genre machinery (R476) with ZA-gate-corrected support; leave-SIGN-out
    # ------------------------------------------------------------------
    def rec_for_genre(tid):
        rec = data[tid]
        sup, _ = support_of(data, tid)
        if (rec.get("support") or "").strip() != sup:
            rec = dict(rec)
            rec["support"] = sup
        return rec

    loto_cache = {}

    def loso_genre(key, tid):
        """genre with every KEY-bearing token masked (leave-sign-out)."""
        ck = (key, tid)
        if ck in loto_cache:
            return loto_cache[ck]
        rec = rec_for_genre(tid)
        masked = [t for t in (rec.get("transliteratedWords") or [])
                  if not (isinstance(t, str) and bears(t, key))]
        rec2 = dict(rec)
        rec2["transliteratedWords"] = masked
        f = R476.features(tid, rec2)
        g, _mx, _rs = R476.classify(f)
        loto_cache[ck] = g
        return g

    # ------------------------------------------------------------------
    # SECTION 0 -- stream cross-check + guards
    # ------------------------------------------------------------------
    # (i) R464: '188'-bearing tokens are SIGNS; bare decimal '188' tokens
    #     would be quantities -- census both.
    star_toks = Counter()
    bare188 = 0
    for rec in data.values():
        for t in (rec.get("transliteratedWords") or []):
            if not isinstance(t, str):
                continue
            if t.strip() == "188":
                bare188 += 1
            if bears(t, SIGN):
                star_toks[R490.norm(t)] += 1
    numeral_misreads = sum(1 for tt in star_toks if R490.is_numeral(tt))

    # (ii) glyph stream: empirical codepoint map for *188-bearing tokens
    cp_map = Counter()       # codepoint signature -> count
    tok_cp = defaultdict(Counter)
    T_set, G_seen = set(), set()
    for tid, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        wd = rec.get("words") or []
        for i, t in enumerate(tw):
            if not isinstance(t, str):
                continue
            g = wd[i] if i < len(wd) and isinstance(wd[i], str) else ""
            if bears(t, SIGN):
                T_set.add((tid, i))
                for ch in g:
                    o = ord(ch)
                    if 0x10600 <= o <= 0x1077F and o != 0x1076B:
                        tok_cp[R490.norm(t)][o] += 1
    # the codepoints that ever transliterate WITH *188 inside a ligature
    lig_cps = set()
    for tt, cc in tok_cp.items():
        if "+" in tt:                      # precomposed ligature glyphs
            for o in cc:
                lig_cps.add(o)
    lig_cps.discard(AB188)
    # reverse check: every words[] slot containing AB188 or a ligature cp
    G_set = set()
    for tid, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        wd = rec.get("words") or []
        for i in range(min(len(tw), len(wd))):
            g = wd[i]
            if not isinstance(g, str):
                continue
            if any(ord(ch) == AB188 or ord(ch) in lig_cps for ch in g):
                G_set.add((tid, i))
    only_T = sorted(T_set - G_set)
    only_G = sorted(G_set - T_set)

    # (iii) ZA gate relevance
    za_docs = sorted(tid for tid, _i in T_set if tid.startswith("ZA"))

    # ------------------------------------------------------------------
    # harvest the *188 occurrences (the dossier)
    # ------------------------------------------------------------------
    occ = harvest_sign(data, SIGN)

    def occ_order(o):
        sup_rank = {"TABLET": 0, "NODULE": 1, "ROUNDEL": 2}.get(o["supc"], 3)
        return (o["site"] != HT, sup_rank, o["tid"], o["li"], o["ci"])

    occ.sort(key=occ_order)
    docs188 = sorted({o["tid"] for o in occ})
    forms = Counter(o["tok"] for o in occ)
    dmg_occ = [o for o in occ if o["dmg"]]

    # doc word-class profile per doc (excluding *188-bearing tokens)
    def doc_classes(tid):
        c = Counter()
        for cl in (content_view(l) for l in lines_tg(data[tid])):
            for t, _g in cl:
                c[ctx_of(t, SIGN)] += 1
        return c

    # ------------------------------------------------------------------
    # SECTION 2 -- magnitude machinery
    # ------------------------------------------------------------------
    rows = harvest_lines(data)
    dom = doc_dominant(rows)

    def matrix_for(headkey, level):
        """operator-context mass for one commodity head under strict or
        doc-level attribution.  level in ('strict','doc')."""
        cells = defaultdict(lambda: [F(0), 0, 0, 0])   # ctx->[mass,n,dmg,unv]
        for r in rows:
            head = r["strict"]
            if level == "doc" and head is None:
                head = dom.get(r["tid"])
            if head != headkey:
                continue
            ctx = ("KIRO" if r["ctx"] == "KIROSUB" else
                   "SARA2" if r["ctx"] == "SARA2C" else r["ctx"])
            c = cells[ctx]
            if r["value"] is not None:
                c[0] += r["value"]
            c[1] += 1
            c[2] += int(r["dmg"])
            c[3] += int(r["unvalued"])
        return cells

    m_strict = matrix_for(SIGN, "strict")
    m_doc = matrix_for(SIGN, "doc")

    # *188-attributed lines, printed (strict + doc-level)
    lines188 = [r for r in rows
                if r["strict"] == SIGN
                or (r["strict"] is None and dom.get(r["tid"]) == SIGN)]
    lines188.sort(key=lambda r: (r["tid"], r["li"]))

    # entry pools per commodity (PLAIN, strict attribution, valued)
    pools = defaultdict(list)        # label -> [(value, dmg, has_frac)]
    for r in rows:
        if r["ctx"] != "PLAIN" or r["value"] is None or r["strict"] is None:
            continue
        if len(r["heads"]) > 1:
            multi = True
        else:
            multi = False
        pools[r["strict"]].append(
            (float(r["value"]), r["dmg"], r["has_frac"], multi))
    # livestock pool (the r539 *21/*22 gender signs are NOT commodity_of
    # heads; approximate the r504 count pool with VIR + CAP/OVIS/SUS/BOS/
    # MUL/HIDE)
    COUNT_HEADS = ["VIR", "MUL", "CAP", "CAPm", "BOS", "OVIS", "SUS", "HIDE"]
    MEASURE_HEADS = ["GRA", "OLE", "OLIV", "VIN", "FIG", "CYP", "AROM"]

    def pool_vals(h, clean=False):
        xs = pools.get(h, [])
        return [v for v, d, f, m in xs if (not clean or not d)]

    p188_strict = [(float(r["value"]), r["dmg"], r["has_frac"])
                   for r in rows
                   if r["strict"] == SIGN and r["ctx"] == "PLAIN"
                   and r["value"] is not None]
    p188_doc = p188_strict + [
        (float(r["value"]), r["dmg"], r["has_frac"]) for r in rows
        if r["strict"] is None and dom.get(r["tid"]) == SIGN
        and r["ctx"] == "PLAIN" and r["value"] is not None]

    # rank tests *188 (strict PLAIN pool) vs each baseline commodity
    mw_results = []
    x188 = [v for v, d, f in p188_strict]
    for h in MEASURE_HEADS + COUNT_HEADS:
        ys = pool_vals(h)
        if len(ys) < 5 or not x188:
            mw_results.append((h, len(ys), None, None))
            continue
        zv, p = mw_perm(x188, ys, rng)
        mw_results.append((h, len(ys), zv, p))

    # fraction bands (r504-style, single-commodity-class lines only)
    def band_flags(heads):
        flags = []
        for h in heads:
            for v, d, f, m in pools.get(h, []):
                if not m:
                    flags.append(1.0 if f else 0.0)
        return flags

    meas_flags = band_flags(MEASURE_HEADS)
    count_flags = band_flags(COUNT_HEADS)
    f188_strict = [1.0 if f else 0.0 for v, d, f in p188_strict]
    f188_doc = [1.0 if f else 0.0 for v, d, f in p188_doc]
    p_frac_gt_count = prop_perm_gt(f188_strict, count_flags, rng) \
        if f188_strict and count_flags else None
    p_frac_doc_gt_count = prop_perm_gt(f188_doc, count_flags, rng) \
        if f188_doc and count_flags else None

    # bare-token b+q profile (r504 Section-2 style) for *188 + references
    def bare_profile(signkey):
        os_ = harvest_sign(data, signkey)
        bare = [o for o in os_ if o["tok"] == signkey]
        bq = [o for o in bare if o["att"]["value"] is not None
              or o["att"]["unvalued"]]
        bint = [o for o in bq if o["att"]["has_int"]
                and not o["att"]["has_frac"]]
        fr = [o for o in bq if o["att"]["has_frac"]]
        ints = [int(o["att"]["value"]) for o in bq
                if o["att"]["value"] is not None and o["att"]["has_int"]]
        return {"bareN": len(bare), "bq": len(bq), "bint": len(bint),
                "frac": len(fr),
                "fracpct": (100.0 * len(fr) / len(bq)) if bq else None,
                "intMed": median(ints), "intMax": max(ints) if ints else None}

    bare_refs = ["*304", "*308", "*305", "*306", "*312", "*22F", "*307"]
    bare_tab = {s: bare_profile(s) for s in [SIGN] + bare_refs}

    # sign-level attached quantities for *188 (all occurrence tokens)
    att188 = [o for o in occ if o["att"]["value"] is not None
              or o["att"]["unvalued"]]

    # ------------------------------------------------------------------
    # SECTION 3 -- slot battery
    # ------------------------------------------------------------------
    anchors = [a for cl in CLASS_ORDER for a in ANCHOR_CLASSES[cl]]
    lab = {a: cl for cl in CLASS_ORDER for a in ANCHOR_CLASSES[cl]}

    AG = {}

    def aggregate(key, occs):
        if not occs:
            return None
        docs = sorted({x["tid"] for x in occs})
        ag = {
            "occ": len(occs), "docs": docs,
            "li": sum(x["ci"] == 0 for x in occs),
            "lf": sum(x["ci"] + 1 == x["llen"] and x["llen"] > 1
                      for x in occs),
            "sole": sum(x["llen"] == 1 for x in occs),
            "docinit": sum(x["li"] == 0 for x in occs),
            "docfin": sum(x["li"] == x["n"] - 1 and x["n"] > 1
                          for x in occs),
            "rnum": sum(x["right_num"] for x in occs),
            "numlater": sum(x["num_later"] for x in occs),
            "rcom": sum(x["rctx"] == "COM" for x in occs),
            "lhc": sum(x["line_has_com"] for x in occs),
            "single": sum(x["n"] == 1 for x in occs),
            "llen": sum(x["llen"] for x in occs),
            "nlines": sum(x["n"] for x in occs),
            "nxt": Counter(x["rctx"] for x in occs),
            "prv": Counter(x["lctx"] for x in occs),
            "genre": Counter(), "sup": Counter(),
            "sites": sorted({x["site"] for x in occs}),
            "dop": 0, "lineop": sum(bool(x["line_ops"]) for x in occs),
        }
        for tid in docs:
            ag["genre"][loso_genre(key, tid)] += 1
            ag["sup"][support_class(support_of(data, tid)[0])] += 1
            ops_here = {R490.norm(t)
                        for cl in (content_view(l)
                                   for l in lines_tg(data[tid]))
                        for t, _g in cl} & set(OPSET)
            if ops_here:
                ag["dop"] += 1
        return ag

    for a in anchors:
        AG[a] = aggregate(a, harvest_sign(data, a))
    anchors = [a for a in anchors if AG.get(a)]

    # target variants
    occ_tab = [o for o in occ if o["supc"] == "TABLET"]
    occ_seal = [o for o in occ if o["supc"] in ("NODULE", "ROUNDEL")]
    occ_bare = [o for o in occ if o["tok"] == SIGN]
    occ_other = [o for o in occ if o["supc"] not in
                 ("TABLET", "NODULE", "ROUNDEL")]
    VAR_KEYS = ["*188[ALL]", "*188[TABLET]", "*188[SEALING]", "*188[BARE]"]
    AG["*188[ALL]"] = aggregate(SIGN, occ)
    AG["*188[TABLET]"] = aggregate(SIGN, occ_tab)
    AG["*188[SEALING]"] = aggregate(SIGN, occ_seal)
    AG["*188[BARE]"] = aggregate(SIGN, occ_bare)

    fit_pop = anchors + ["*188[ALL]"]

    def scalars(key):
        ag = AG[key]
        o = ag["occ"]
        nd = max(1, len(ag["docs"]))
        return [
            ag["li"] / o, ag["lf"] / o, ag["sole"] / o, ag["docinit"] / o,
            ag["docfin"] / o, ag["rnum"] / o, ag["numlater"] / o,
            ag["rcom"] / o, ag["lhc"] / o, ag["dop"] / nd,
            ag["single"] / o,
            min(ag["llen"] / o, 8.0) / 8.0,
            min(ag["nlines"] / o, 12.0) / 12.0,
        ]

    raw = {k: scalars(k) for k in fit_pop}
    ns = len(raw[fit_pop[0]])
    mus = [mean([raw[k][i] for k in fit_pop]) for i in range(ns)]
    sds = [sd([raw[k][i] for k in fit_pop]) for i in range(ns)]

    def bg_of(key, vocab):
        tot = Counter()
        for k in fit_pop:
            tot.update(AG[k][key])
        s = sum(tot.get(c, 0) for c in vocab)
        return {c: (tot.get(c, 0) / s if s else 0.0) for c in vocab}

    bg_nxt, bg_prv = bg_of("nxt", CTX), bg_of("prv", CTX)
    bg_gen, bg_sup = bg_of("genre", GENRES), bg_of("sup", SUPCLASSES)

    def vec_of(key):
        ag = AG[key]
        rw = scalars(key)
        A = [(rw[i] - mus[i]) / sds[i] if sds[i] > 0 else 0.0
             for i in range(ns)]
        B = ppmi_profile(ag["nxt"], ag["occ"], bg_nxt, CTX)
        C = ppmi_profile(ag["prv"], ag["occ"], bg_prv, CTX)
        D = ppmi_profile(ag["genre"], len(ag["docs"]), bg_gen, GENRES)
        E = ppmi_profile(ag["sup"], len(ag["docs"]), bg_sup, SUPCLASSES)
        v = []
        for blk, wt in zip([A, B, C, D, E], [1.25, 1.0, 1.0, 1.0, 0.75]):
            v.extend(x * wt for x in l2block(blk))
        return v

    VEC = {k: vec_of(k) for k in fit_pop + VAR_KEYS[1:] if AG.get(k)}

    def class_sims(target_vec, members_by_class):
        out = {}
        for c, mem in members_by_class.items():
            if not mem:
                out[c] = (float("-inf"), float("-inf"))
                continue
            cen = centroid([VEC[m] for m in mem])
            out[c] = (cos(target_vec, cen),
                      mean([cos(target_vec, VEC[m]) for m in mem]))
        return out

    def members(labels):
        mb = {c: [] for c in CLASS_ORDER}
        for a in anchors:
            mb[labels[a]].append(a)
        return mb

    def adjudicate(target_vec, labels):
        sims = class_sims(target_vec, members(labels))
        order = sorted(sims, key=lambda c: -sims[c][0])
        return sims, order[0], sims[order[0]][0] - sims[order[1]][0]

    sims_obs, winner_obs, margin_obs = adjudicate(VEC["*188[ALL]"], lab)

    # label-shuffle null
    label_list = [lab[a] for a in anchors]
    perm_winner = Counter()
    perm_sims = {c: [] for c in CLASS_ORDER}
    ge_margin = 0
    for _ in range(B_PERM):
        rng.shuffle(label_list)
        plab = dict(zip(anchors, label_list))
        sims_p, win_p, _m = adjudicate(VEC["*188[ALL]"], plab)
        perm_winner[win_p] += 1
        for c in CLASS_ORDER:
            perm_sims[c].append(sims_p[c][0])
        marg_w = sims_p[winner_obs][0] - max(
            sims_p[c][0] for c in CLASS_ORDER if c != winner_obs)
        if marg_w >= margin_obs - 1e-12:
            ge_margin += 1
    p_margin = (1 + ge_margin) / (B_PERM + 1)
    zstats = {}
    for c in CLASS_ORDER:
        mu, s = mean(perm_sims[c]), sd(perm_sims[c])
        obs = sims_obs[c][0]
        pz = (1 + sum(1 for x in perm_sims[c] if x >= obs - 1e-12)) \
            / (B_PERM + 1)
        zstats[c] = (mu, s, (obs - mu) / s if s > 0 else float("inf"), pz)

    # register-split + bare sensitivity calls
    var_calls = {}
    for vk in VAR_KEYS[1:]:
        if vk in VEC:
            var_calls[vk] = adjudicate(VEC[vk], lab)

    # LOO instrument panel
    loo_rows = []
    loo_ok = 0
    for a in anchors:
        mb = members(lab)
        mb[lab[a]] = [m for m in mb[lab[a]] if m != a]
        sims2 = class_sims(VEC[a], mb)
        pred = max(sims2, key=lambda c: sims2[c][0])
        loo_rows.append((a, lab[a], pred, sims2))
        loo_ok += int(pred == lab[a])

    # nearest individual anchors
    near = sorted(((cos(VEC["*188[ALL]"], VEC[a]), a) for a in anchors),
                  reverse=True)[:12]

    # KI-RO linkage mass shares
    def mass_share(cells):
        kiro = cells.get("KIRO", [F(0)])[0]
        tot = sum((cells[c][0] for c in cells), F(0))
        return kiro, tot, (float(kiro / tot) if tot else None)

    kiro_s, tot_s, share_s = mass_share(m_strict)
    kiro_d, tot_d, share_d = mass_share(m_doc)
    lineop_n = sum(bool(o["line_ops"]) for o in occ)
    docop_n = sum(1 for tid in docs188 if
                  ({R490.norm(t) for cl in (content_view(l)
                                            for l in lines_tg(data[tid]))
                    for t, _g in cl} & set(OPSET)))

    # syntax facts used by the verdict (computed, not asserted)
    rider_n = sum(1 for o in occ
                  if o["lctx"] == "COM" and o["right_num"])
    after_num_n = sum(1 for o in occ if o["lctx"] == "NUM")
    vir_doc_n = sum(1 for tid in docs188
                    if any(isinstance(t, str) and not R490.is_structural(t)
                           and not R490.is_numeral(t)
                           and "VIR" in units_of(R490.norm(t))
                           for t in (data[tid].get("transliteratedWords")
                                     or [])))
    seal_att_n = sum(1 for o in occ_seal
                     if o["att"]["value"] is not None
                     or o["att"]["unvalued"])

    # ------------------------------------------------------------------
    # SECTION 5 -- cross-sign co-occurrence
    # ------------------------------------------------------------------
    partners = ["*301", "*304", "*306", "*308", "*312", "*86", "*337",
                "KI-RO", "KU-RO", "SA-RA2"]
    docpool = sorted(tid for tid, rec in data.items()
                     if any(isinstance(t, str) and not R490.is_structural(t)
                            for t in (rec.get("transliteratedWords") or [])))
    pool_set = set(docpool)
    part_docs = {}
    for pkey in partners:
        if pkey in ("KI-RO", "KU-RO", "SA-RA2"):
            dset = {tid for tid, rec in data.items()
                    if any(isinstance(t, str)
                           and R490.norm(t) == pkey
                           for t in (rec.get("transliteratedWords") or []))}
        else:
            dset = {tid for tid, rec in data.items()
                    if any(isinstance(t, str) and bears(t, pkey)
                           for t in (rec.get("transliteratedWords") or []))}
        part_docs[pkey] = dset & pool_set
    set188 = set(docs188)
    cooc = []
    for pkey in partners:
        obs = len(set188 & part_docs[pkey])
        ge = le = 0
        for _ in range(B_PERM):
            samp = set(rng.sample(docpool, len(set188)))
            ov = len(samp & part_docs[pkey])
            if ov >= obs:
                ge += 1
            if ov <= obs:
                le += 1
        p = (1 + ge) / (B_PERM + 1)
        p_le = (1 + le) / (B_PERM + 1)
        exp = len(set188) * len(part_docs[pkey]) / len(docpool)
        cooc.append((pkey, len(part_docs[pkey]), obs, exp, p, p_le,
                     sorted(set188 & part_docs[pkey])))

    # ==================================================================
    # REPORT
    # ==================================================================
    w(BAR)
    w("R551 -- THE *188 DOSSIER")
    w("        (the sign carrying the corpus's largest deficit mass:")
    w("         attestations / magnitudes / slot class / HT15 / verdict)")
    w(BAR)
    w()
    w("Corpus : %s  (%d records)" % (CORPUS, n_rec))
    w("Seed=%d; permutation budget B=%d (>=2000) for every null." %
      (SEED, B_PERM))
    w()
    wrap("WHAT IS NEW.  No prior round centred *188.  R501 profiled it among "
         "16 second-tier *NNN signs (POLYFUNCTIONAL, lead=ligature; 32 occ / "
         "28 docs); R533 found the deficit concentration (KI-RO mass 405 vs "
         "totals 20, doc-level); R469 catalogued HT15's '*188 . KI-RO 400' "
         "as a STANDALONE owed line; r537 used the *188 family as CLASSIFIER "
         "anchors (cluster 2 = {*188, MA-KA-RI-TE}, purity 0.50) but never "
         "adjudicated *188 itself -- and its CLASSIFIER anchor class failed "
         "its own held-out recovery (precision 0.21).  R551 delivers: the "
         "complete two-stream attestation dossier, the magnitude battery "
         "against the r539 commodity baselines and the r504/r512 count-unit "
         "classes, a four-class slot adjudication with label-shuffle nulls "
         "and the r544 attractor-confound statement, the HT15 close read "
         "with the r469 arrears companions, and the cross-sign context.")
    w()
    wrap("DISCIPLINE.  R464 numeral guard; ZA ID-series gate (R529/R534); "
         "r547 damage protocol (U+1076B in either stream = damaged; "
         "'?'/'[?]'/'~' are uncertainty, not damage); r533 'full' fraction "
         "policy (unpinned glyph fractions flagged UNVALUED).  FIREWALL: "
         "class-level function claims only -- no reading, no phonetic value, "
         "no affiliation claim.  *188's N = %d occurrences on %d documents; "
         "every cell below is small -- exact counts stated, UNDERPOWERED "
         "verdicts allowed to stand." % (len(occ), len(docs188)))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("0.  GUARDS AND THE TWO-STREAM CROSS-CHECK")
    w(BAR)
    w()
    w("R464 guard (live verification):")
    w("  *188-bearing TOKENS ever classified as a numeral : %d  (must be 0)"
      % numeral_misreads)
    w("  bare decimal token '188' (a QUANTITY, not the sign): %d occurrences"
      % bare188)
    wrap("'*188' is a GORILA sign-id; a bare '188' would be a ledger "
         "numeral.  The corpus contains %d bare-188 quantity tokens, and the "
         "guard would keep the two apart regardless." % bare188)
    w()
    w("Glyph stream (words[]) identification -- empirical codepoint map of")
    w("every *188-bearing transliterated token:")
    for tt, cc in sorted(tok_cp.items(), key=lambda kv: -star_toks[kv[0]]):
        cps = ", ".join("U+%05X %s" % (o, unicodedata.name(chr(o), "?"))
                        for o in sorted(cc))
        w("  %-14s x%-2d  -> %s" % (tt, star_toks[tt], cps))
    w()
    wrap("*188 itself = LINEAR A SIGN AB188 = U+10653.  The '+' ligatures "
         "are PRECOMPOSED single codepoints (A565 = *86+'*188' U+106E5; "
         "A566 = *86+*188 U+106E6; A604 = *188+KU U+10707; A645 = *337+*188 "
         "U+10725): a glyph-stream search for U+10653 alone would MISS "
         "every ligature attestation -- hence the two-stream requirement.")
    w()
    w("Cross-check (transliteration stream T vs glyph stream G):")
    w("  T = token slots whose transliteration bears unit *188 : %d"
      % len(T_set))
    w("  G = token slots whose glyph contains U+10653 or a *188-ligature")
    w("      codepoint {%s} : %d"
      % (", ".join("U+%05X" % o for o in sorted(lig_cps)), len(G_set)))
    w("  T-only slots: %d   G-only slots: %d" % (len(only_T), len(only_G)))
    for tid, i in only_T[:10]:
        w("    T-only: %s i=%d %r" % (tid, i,
                                      data[tid]["transliteratedWords"][i]))
    for tid, i in only_G[:10]:
        w("    G-only: %s i=%d %r" % (tid, i, data[tid]["words"][i]))
    if not only_T and not only_G:
        w("  -> the two streams AGREE EXACTLY; no hidden attestation in")
        w("     either direction.  (The corpus's single tw/words length")
        w("     mismatch, KNZg57b, carries no *188.)")
    w()
    w("ZA ID-series gate: *188-bearing ZA-prefixed records: %s"
      % (", ".join(za_docs) if za_docs else "NONE"))
    wrap("No Zakros record carries *188, so the R529/R534 support "
         "correction cannot move any attestation; it is applied anyway "
         "wherever support enters a computation (battery, genre).")
    w()
    w("Damage census over the %d occurrences (r547 protocol):" % len(occ))
    w("  damaged occurrence slots: %d" % len(dmg_occ))
    for o in dmg_occ:
        w("    %-12s L%d  %-14s tw=%r glyph=%r"
          % (o["tid"], o["li"], o["tok"], disp(o["raw"]), disp(o["glyph"])))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("1.  THE COMPLETE ATTESTATION DOSSIER  (research question a)")
    w(BAR)
    w()
    w("Form inventory (token type x occurrences; %d occurrences, %d docs):"
      % (len(occ), len(docs188)))
    for tt, c in forms.most_common():
        w("    %-16s x%d" % (tt, c))
    w()
    sites = Counter(o["site"] for o in occ)
    sups = Counter(o["supc"] for o in occ)
    w("  By SITE   : %s" % ", ".join("%s=%d" % kv for kv in
                                     sites.most_common()))
    w("  By SUPPORT: %s" % ", ".join("%s=%d" % kv for kv in
                                     sups.most_common()))
    w()
    w("Per-occurrence dossier (HT tablets, then HT sealing supports, then")
    w("Khania roundels, then cult; '[…]' renders the U+1076B lacuna):")
    w()
    last_tid = None
    for o in occ:
        if o["tid"] != last_tid:
            dc = doc_classes(o["tid"])
            w("  %-12s %-13s support=%s" % (o["tid"], o["site"],
                                            o["supdisp"]))
            w("      doc word-classes (SELF = *188-bearing): %s"
              % dict(dc.most_common()))
            w("      R476 genre (sign-masked): %s"
              % loso_genre(SIGN, o["tid"]))
            last_tid = o["tid"]
        att = o["att"]
        attstr = ("none" if att["value"] is None and not att["unvalued"]
                  else ("UNVALUED-frac" if att["value"] is None
                        else fmt(att["value"])
                        + (" UNVALUED+" if att["unvalued"] else "")
                        + (" DMG" if att["dmg"] else "")))
        w("      %-14s line %d/%d  pos %d/%d  left=%s(%s) right=%s(%s)"
          % (o["tok"], o["li"] + 1, o["n"], o["ci"] + 1, o["llen"],
             disp(o["left"]), o["lctx"], disp(o["right"]), o["rctx"]))
        w("        right-is-numeral=%s  attached-qty=%s  numeral-later=%s%s"
          % ("Y" if o["right_num"] else "N", attstr,
             "Y" if o["num_later"] else "N",
             "  [token DMG]" if o["dmg"] else ""))
        w("        LINE: %s   ops-on-line: %s"
          % (o["line"],
             ",".join(o["line_ops"]) if o["line_ops"] else "none"))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("2.  MAGNITUDE PROFILE  (research question b)")
    w(BAR)
    w()
    w("2a. What *188 GOVERNS, by tier of attribution")
    w(SUB)
    w("  TIER-1 ATTACHED: numeral run immediately after the *188-bearing")
    w("  token (content-line model; dividers transparent).")
    for o in att188:
        a = o["att"]
        w("    %-12s %-14s -> %-8s%s%s" %
          (o["tid"], o["tok"], fmt(a["value"]) if a["value"] is not None
           else "UNVALUED",
           " DMG" if a["dmg"] else "",
           " (frac)" if a["has_frac"] else ""))
    w("    n=%d attached quantities over %d occurrences; on sealing"
      % (len(att188), len(occ)))
    w("    supports (nodules/roundels) the attachment count is %d/%d."
      % (sum(1 for o in occ if o["supc"] in ("NODULE", "ROUNDEL")
             and (o["att"]["value"] is not None or o["att"]["unvalued"])),
         sum(1 for o in occ if o["supc"] in ("NODULE", "ROUNDEL"))))
    w()
    w("  TIER-2 LINE-ATTRIBUTED (r533 STRICT rule, verbatim semantics:")
    w("  line's first on-line commodity head, else the STICKY bare-header")
    w("  carry; '*86+*188' attributes to *86, 'SU-PU2-*188'/'PA3-*188' to")
    w("  no head -- stated for auditability) + TIER-3 DOC-LEVEL fallback")
    w("  (untagged lines on a *188-dominant doc).  Every attributed line:")
    for r in lines188:
        lvl = "strict" if r["strict"] == SIGN else "doc-lvl"
        w("    %-12s L%-2d %-8s %-7s val=%-8s%s%s | %s"
          % (r["tid"], r["li"], r["ctx"], lvl,
             fmt(r["value"]) if r["value"] is not None else "UNVAL",
             " DMG" if r["dmg"] else "", " frac" if r["has_frac"] else "",
             r["line"][:44]))
    w()
    w("  Operator-context mass matrix for *188 (full policy):")
    w("    context     STRICT mass (n,dmg)      DOC-LEVEL mass (n,dmg)")
    for c in ["PLAIN", "KIRO", "KURO", "SARA2", "POTO"]:
        s_ = m_strict.get(c)
        d_ = m_doc.get(c)
        w("    %-8s    %-20s     %-20s"
          % (c,
             ("%s (n%d,d%d)" % (fmt(s_[0]), s_[1], s_[2])) if s_ else ".",
             ("%s (n%d,d%d)" % (fmt(d_[0]), d_[1], d_[2])) if d_ else "."))
    w()
    wrap("KI-RO share of *188-attributed mass: STRICT %s/%s = %s; "
         "DOC-LEVEL %s/%s = %s."
         % (fmt(kiro_s), fmt(tot_s),
            "%.3f" % share_s if share_s is not None else "-",
            fmt(kiro_d), fmt(tot_d),
            "%.3f" % share_d if share_d is not None else "-"))
    w()
    w("  R533 reproduction check (published cells vs this harvest):")
    repro = [
        ("strict PLAIN mass", m_strict.get("PLAIN"), F(883, 16), 10),
        ("strict KIRO  mass", m_strict.get("KIRO"), F(400), 1),
        ("doc    PLAIN mass", m_doc.get("PLAIN"), F(14491, 240), 14),
        ("doc    KIRO  mass", m_doc.get("KIRO"), F(405), 2),
        ("doc    KURO  mass", m_doc.get("KURO"), F(20), 1),
    ]
    repro_flags = []
    for nm, cell, want, wantn in repro:
        if cell is None:
            w("    %-18s THIS=empty        r533=%s (n%d)  DIVERGES"
              % (nm, fmt(want), wantn))
            repro_flags.append(False)
            continue
        ok = (cell[0] == want and cell[1] == wantn)
        repro_flags.append(ok)
        w("    %-18s THIS=%s (n%d)   r533=%s (n%d)   %s"
          % (nm, fmt(cell[0]), cell[1], fmt(want), wantn,
             "MATCH" if ok else "DIVERGES"))
    repro_all = all(repro_flags)
    w()
    w("2b. Entry-scale comparison vs the r539 single-regime baselines")
    w(SUB)
    w("  *188 strict PLAIN entry pool: n=%d  values=%s"
      % (len(p188_strict),
         sorted(round(v, 3) for v, d, f in p188_strict)))
    med_doc = median([v for v, d, f in p188_doc]) if p188_doc else None
    w("  *188 doc-level PLAIN pool   : n=%d  median=%s"
      % (len(p188_doc),
         ("%.3f" % med_doc) if med_doc is not None else "-"))
    w()
    w("  commodity      pool-n  median   p90    max   | MW z   perm p (two-")
    w("  (PLAIN strict entries, full policy)          | sided, vs *188)")
    for h, ny, zv, p in mw_results:
        ys = pool_vals(h)
        if not ys:
            w("  %-13s %5d      -      -      -  |   (empty pool)" % (h, ny))
            continue
        ys_s = sorted(ys)
        p90 = ys_s[min(len(ys_s) - 1, int(0.9 * len(ys_s)))]
        zs = "%+.2f" % zv if zv is not None else "  -  "
        ps = "%.4f" % p if p is not None else "(n<5)"
        w("  %-13s %5d %7.2f %6.1f %6.0f  | %s  %s"
          % (label_of(h)[:13], len(ys), median(ys), p90, max(ys), zs, ps))
    med188 = median([v for v, d, f in p188_strict])
    below = [label_of(h) for h, ny, zv, p in mw_results
             if p is not None and p < 0.05 and zv < 0]
    above = [label_of(h) for h, ny, zv, p in mw_results
             if p is not None and p < 0.05 and zv > 0]
    nsig = [label_of(h) for h, ny, zv, p in mw_results
            if p is not None and p >= 0.05]
    wrap("*188's strict entry median = %s (n=%d).  r539 reference medians "
         "(undamaged entries): GRA 12, VIR 11, OLIV 6.6, VIN 4, OLE 3, NI "
         "2, livestock 1, CYP 0.5.  Rank-test read-out: *188 sits BELOW "
         "%s, ABOVE %s, and is indistinguishable from %s -- i.e. the "
         "mid-band where the small staples (OLE/VIN/NI) live, not the "
         "large-tally band (GRA/VIR/HIDE) and not the sub-unit CYP band.  "
         "At n=%d these are directions, not verdicts (UNDERPOWERED)."
         % (("%.2f" % med188) if med188 is not None else "-",
            len(p188_strict),
            "/".join(below) if below else "none",
            "/".join(above) if above else "none",
            "/".join(nsig) if nsig else "none",
            len(p188_strict)))
    w()
    w("2c. Fraction-attachment (measure signature, r499/r504)")
    w(SUB)
    k = int(sum(f188_strict))
    lo, hi = wilson(k, len(f188_strict))
    kd = int(sum(f188_doc))
    lod, hid = wilson(kd, len(f188_doc))
    km = int(sum(meas_flags))
    kc = int(sum(count_flags))
    w("  pool                          frac-lines/n      rate  Wilson95%")
    w("  MEASURE band (GRA/OLE/...)       %3d/%-3d      %5.1f%%  [%4.1f,%5.1f]%%"
      % (km, len(meas_flags), 100 * mean(meas_flags),
         100 * wilson(km, len(meas_flags))[0],
         100 * wilson(km, len(meas_flags))[1]))
    w("  COUNT band (VIR/livestock/HIDE)  %3d/%-3d      %5.1f%%  [%4.1f,%5.1f]%%"
      % (kc, len(count_flags), 100 * mean(count_flags),
         100 * wilson(kc, len(count_flags))[0],
         100 * wilson(kc, len(count_flags))[1]))
    w("  *188 strict entries              %3d/%-3d      %5.1f%%  [%4.1f,%5.1f]%%"
      % (k, len(f188_strict),
         100 * mean(f188_strict) if f188_strict else 0.0,
         100 * lo, 100 * hi))
    w("  *188 doc-level entries           %3d/%-3d      %5.1f%%  [%4.1f,%5.1f]%%"
      % (kd, len(f188_doc),
         100 * mean(f188_doc) if f188_doc else 0.0, 100 * lod, 100 * hid))
    w("  perm p(*188 strict > count floor) = %s ; doc-level = %s"
      % ("%.4f" % p_frac_gt_count if p_frac_gt_count else "-",
         "%.4f" % p_frac_doc_gt_count if p_frac_doc_gt_count else "-"))
    w()
    w("2d. Bare-token quantity-slot profile vs the r504/r512 classes")
    w(SUB)
    w("  sign    bareN   b+q  b+int  own-frac%   intMed  intMax")
    for s in [SIGN] + bare_refs:
        b = bare_tab[s]
        w("  %-7s %5d %5d %6d %10s %8s %7s"
          % (s, b["bareN"], b["bq"], b["bint"],
             ("%.0f%%" % b["fracpct"]) if b["fracpct"] is not None else "-",
             ("%.1f" % b["intMed"]) if b["intMed"] is not None else "-",
             str(b["intMax"]) if b["intMax"] is not None else "-"))
    wrap("Reference classes: *308 (100 pct fractional, divisible measure, "
         "r504), *304 (divisible-leaning), *305/*22F (integer-only, "
         "count side, r512), *307 (people-tally header, r504).  *188's own "
         "row is the comparandum; with b+q this small the class can only be "
         "read directionally.")
    w()
    ints_att = [o for o in att188 if o["att"]["value"] is not None
                and not o["att"]["has_frac"]]
    frac_att = [o for o in att188 if o["att"]["has_frac"]]
    w("  Sign-level attached quantities (all token forms): %s"
      % ", ".join("%s %s" % (o["tok"], fmt(o["att"]["value"]))
                  for o in att188))
    wrap("FORM-CONDITIONED SPLIT inside the attached set: integer "
         "attachments sit on %s; fraction attachments sit on %s -- on "
         "current data every fraction rides a '+' ligature variant while "
         "the bare sign is integer-only (b+q=%d, the r504-strict cell, "
         "UNDERPOWERED)."
         % (", ".join("%s %s" % (o["tok"], fmt(o["att"]["value"]))
                      for o in ints_att) or "none",
            ", ".join("%s %s" % (o["tok"], fmt(o["att"]["value"]))
                      for o in frac_att) or "none",
            bare_tab[SIGN]["bq"]))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("3.  SLOT BATTERY: *188 vs FOUR VALIDATED ANCHOR CLASSES  (question c)")
    w(BAR)
    w()
    wrap("Feature space (r537/r544 style): 13 positional scalars (z-scored "
         "over the anchor population + *188[ALL]), next-/prev-token class "
         "PPMI (9), R476 genre PPMI (13, leave-SIGN-out: every token bearing "
         "the profiled sign is masked before genre classification), support "
         "PPMI (7, ZA-gated); blocks L2-normalised, weights 1.25/1/1/1/0.75; "
         "cosine.  SIGN-LEVEL aggregation throughout: an anchor's profile "
         "pools every token bearing that sign (GRA includes GRA+QE, *304 "
         "includes *304+PA, symmetric with *188 pooling *86+*188 etc.).")
    w()
    w("Anchors (n=%d):" % len(anchors))
    for c in CLASS_ORDER:
        mem = ANCHOR_CLASSES[c]
        w("  %-14s %s" % (c, ", ".join("%s(occ %d)" % (a, AG[a]["occ"])
                                       for a in mem if AG.get(a))))
    wrap("EXCLUDED + why: *301 (the 5-function pivot is its own class, R487 "
         "-- and with its 238-token Wa mass it would be a pure attractor); "
         "*86 and *337 (*188's own ligature partners: 12 of *188's 32 "
         "occurrences ARE *86-ligature tokens, so using them as anchors "
         "would classify *188 against itself).")
    w()
    w("3a. Raw scalar profile (*188 variants vs class means)")
    w(SUB)
    hdr = "%-24s" % "feature"
    cols = ["*188[ALL]", "*188[TABLET]", "*188[SEALING]", "*188[BARE]"]
    for c in cols:
        hdr += "%10s" % c.replace("*188[", "")[:-1]
    for c in CLASS_ORDER:
        hdr += "%10s" % c[:9]
    w(hdr)
    for i, nm in enumerate(SCAL_NAMES):
        row = "%-24s" % nm
        for ck in cols:
            row += ("%10.3f" % scalars(ck)[i]) if AG.get(ck) \
                else ("%10s" % "-")
        for c in CLASS_ORDER:
            vals = [scalars(a)[i] for a in ANCHOR_CLASSES[c] if AG.get(a)]
            row += "%10.3f" % mean(vals)
        w(row)
    w()
    w("    occurrence Ns: ALL=%d TABLET=%d SEALING=%d BARE=%d"
      % (len(occ), len(occ_tab), len(occ_seal), len(occ_bare)))
    w("    (%d occurrence(s) on other supports sit only in ALL);"
      % len(occ_other))
    w("    anchors occ %d..%d."
      % (min(AG[a]["occ"] for a in anchors),
         max(AG[a]["occ"] for a in anchors)))
    w()
    w("3b. Nearest-class adjudication (primary target = *188[ALL])")
    w(SUB)
    w("  class           centroid-cos  mean-pairwise   null mu+-sd      z     p(sim>=obs)")
    for c in CLASS_ORDER:
        mu, s, zz, pz = zstats[c]
        w("  %-14s %12.4f %14.4f   %.4f+-%.4f  %+5.2f   %.4f"
          % (c, sims_obs[c][0], sims_obs[c][1], mu, s, zz, pz))
    w()
    w("  NEAREST CLASS: %s   margin over runner-up = %.4f" %
      (winner_obs, margin_obs))
    w("  label-shuffle p (winner margin >= observed, B=%d) = %.4f"
      % (B_PERM, p_margin))
    w("  shuffle-winner distribution: %s" % dict(perm_winner))
    att_cls, att_n = perm_winner.most_common(1)[0]
    att_pct = 100 * att_n / B_PERM
    w()
    if att_pct < 35:
        att_txt = ("the shuffle-winner distribution is NEAR-UNIFORM "
                   "(largest share %s at %.0f%% vs the uniform 25%%): this "
                   "four-class anchor design has NO dominant attractor -- "
                   "unlike r544's battery, where the PN class won 61%% of "
                   "shuffles and a nominal PN call was uninformative.  The "
                   "evidential numbers remain the shuffle-cleared margin "
                   "(p above) and the per-class z-scores"
                   % (att_cls, att_pct))
    else:
        att_txt = ("under label shuffles the four-way 'winner' goes to %s "
                   "in %.0f%% of relabelings -- that class is the "
                   "population attractor, so a nominal win for it carries "
                   "little information; only the shuffle-cleared margin "
                   "and per-class z-scores are evidential"
                   % (att_cls, att_pct))
    wrap("ATTRACTOR-CLASS CONFOUND (r544 lesson, stated explicitly): "
         + att_txt + ".  Null sd per class differs (%s): the small classes "
         "(CLASSIFIER n=3, CATEGORY-TAG n=2) swing hardest under shuffles, "
         "so their observed sims are read against wide nulls."
         % ", ".join("%s %.3f" % (c, zstats[c][1]) for c in CLASS_ORDER))
    w()
    w("  *188[ALL]'s nearest individual anchors (cosine):")
    for cs, a in near:
        w("     %.3f  %-8s [%s]" % (cs, a, lab[a]))
    w()
    w("3c. Register-split + bare-token sensitivity calls")
    w(SUB)
    for vk in VAR_KEYS[1:]:
        if vk not in var_calls:
            w("  %-16s (no occurrences)" % vk)
            continue
        sims_v, win_v, marg_v = var_calls[vk]
        w("  %-16s -> %-14s (margin %.4f)  sims: %s"
          % (vk, win_v, marg_v,
             "  ".join("%s %.3f" % (c[:4], sims_v[c][0])
                       for c in CLASS_ORDER)))
    wrap("Read with the register split in mind: *188's corpus life divides "
         "into a TABLET-LEDGER life (HT tablets; numerals, the KI-RO line) "
         "and a SEALING life (KH/HT roundels, nodules and a sealing, as "
         "*86/*337-ligature or *188-DU identity tags: numeral-adjacent "
         "0/%d; the one nodule HTWa1021 carries a detached 3/4 on its "
         "next line, picked up by the Tier-2 table) -- the same "
         "register-conditioning R487 found for *301.  A single four-way "
         "call on the pooled vector averages two register profiles; the "
         "split calls above are the honest unit.  NOTE the LOO panel "
         "below before over-reading the TABLET call: COUNT-UNIT and "
         "COMMODITY-LOG are NOT separable by this instrument."
         % len(occ_seal))
    w()
    w("3d. Instrument honesty panel (leave-one-out over the %d anchors)"
      % len(anchors))
    w(SUB)
    for a, true_c, pred, sims2 in loo_rows:
        flag = "OK  " if true_c == pred else "MISS"
        w("  %-8s %-14s -> %-14s %s  (%s)"
          % (a, true_c, pred, flag,
             " / ".join("%.2f" % sims2[c][0] for c in CLASS_ORDER)))
    w("  LOO recovery: %d/%d" % (loo_ok, len(loo_rows)))
    cu_to_com = sum(1 for a, t, p, _s in loo_rows
                    if t == "COUNT-UNIT" and p == "COMMODITY-LOG")
    tag_ok = sum(1 for a, t, p, _s in loo_rows
                 if t == "CATEGORY-TAG" and p == "CATEGORY-TAG")
    wrap("Calibration read-out: the instrument separates the SEALING-TAG "
         "pole cleanly (CATEGORY-TAG %d/2 recovered; *311, the *301+*311 "
         "monogram adjunct, also lands there) but MIXES the tablet "
         "WHAT-column classes: %d/8 COUNT-UNIT anchors land on "
         "COMMODITY-LOG -- the r537 CLASSIFIER<->COMMODITY confusion "
         "reproduced.  So *188[TABLET]'s COUNT-UNIT-over-COMMODITY-LOG "
         "preference is a within-column nuance the instrument has NOT "
         "earned the right to separate; what it does support is "
         "WHAT-COLUMN (quantity-slot) versus TAG, and the two register "
         "vectors land on opposite sides of exactly that divide."
         % (tag_ok, cu_to_com))
    w()
    w("3e. The KI-RO linkage (operator adjacency of the *188 system)")
    w(SUB)
    w("  occurrences with an operator on the SAME LINE : %d/%d  (%s)"
      % (lineop_n, len(occ),
         ", ".join(sorted({op for o in occ for op in o["line_ops"]}))
         or "none"))
    w("  documents with an operator anywhere on the doc : %d/%d"
      % (docop_n, len(docs188)))
    w("  share of *188-attributed quantity mass sitting in KI-RO context:")
    w("      STRICT %s      DOC-LEVEL %s"
      % ("%.3f" % share_s if share_s is not None else "-",
         "%.3f" % share_d if share_d is not None else "-"))
    w("      (vs the archive-wide KI-RO/KU-RO mass ratio 0.163, r533)")
    w("  rider syntax (COMMODITY *188 NUMERAL) : %d/%d occurrences"
      % (rider_n, len(occ)))
    w("  *188 directly after a numeral         : %d/%d occurrences"
      % (after_num_n, len(occ)))
    w("  *188 docs carrying any VIR personnel  : %d/%d"
      % (vir_doc_n, len(docs188)))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("4.  HT15 CLOSE READ + THE ARREARS COMPANIONS  (question d)")
    w(BAR)
    w()

    def print_doc(tid, note=""):
        rec = data[tid]
        sup, supd = support_of(data, tid)
        w("  %s  [%s / %s]%s" % (tid, site_of(data, tid), supd,
                                 ("  " + note) if note else ""))
        for li, line in enumerate(lines_tg(rec)):
            cl = content_view(line)
            run = [(t, g) for t, g in cl if R490.is_numeral(t)]
            q = qty_of_run(run)
            dmg_line = any(slot_damaged(t, g) for t, g in line)
            raws = " ".join(disp(t) for t, _g in line)
            w("    L%-2d %-46s val=%-9s%s"
              % (li, raws[:46],
                 fmt(q["value"]) if q["value"] is not None else
                 ("UNVAL" if q["unvalued"] else "-"),
                 "  DMG" if dmg_line else ""))
        w()

    print_doc("HT15", note="the 400-unit deficit document")
    w("  Both streams, token by token:")
    for li, line in enumerate(lines_tg(data["HT15"])):
        for t, g in line:
            w("    L%-2d  tw=%-14r glyph=%-10r %s"
              % (li, disp(t), disp(g),
                 "DMG" if slot_damaged(t, g) else ""))
    w()
    wrap("STRUCTURE.  Four content lines + a final pure-lacuna line: a "
         "header line 'U-*34-SI GRA' (word + grain logogram, no numeral -- "
         "a heading, not an entry; U-*34-SI is one of only 3 corpus "
         "attestations of that word, r537 WHO-slot suggestive), two large "
         "GRA-side entries (DU-AROM-A 684; GRA+L4+L4 570), then '*188 . "
         "KI-RO 400' -- the R469 STANDALONE owed line -- and the document "
         "breaks off.  There is NO KU-RO: any total, if one followed, is "
         "lost in the lacuna (the deficit VALUE itself, Aegean 400 = one "
         "clean glyph U+1011C, is undamaged).")
    w()
    w("  Arithmetic probes (all FAIL -- no internal identity):")
    w("    684 - 570 = 114      (not 400)")
    w("    684 + 570 = 1254     (no stated total survives)")
    w("    400 / 1254 = %.3f   deficit-to-entries ratio" % (400 / 1254))
    w("    684 - 400 = 284 ; 570 - 400 = 170 ; (684+570)-400 = 854")
    wrap("The 400 is not derivable from the surviving numerals: like HT1 "
         "(KI-RO 197) it is a BOOKED owed amount, not a computed residual "
         "(R469).  Scale note: 400 is c. 30-1000x *188's own attached "
         "quantities elsewhere (3/8 to 13) and 20x the largest *188 KU-RO "
         "(20, HT123+124b) -- within the sign's own dossier the HT15 line "
         "is a magnitude outlier carrying %.0f%% (strict) / %.0f%% "
         "(doc-level) of all *188-attributed mass."
         % (100 * float(F(400) / tot_s), 100 * float(F(400) / tot_d)))
    w()
    print_doc("HT123+124b", note="the *188-dominant table (KU-RO 20 / KI-RO 5)")
    ent = [F(7, 4), F(4), F(1), F(10), F(13, 20), F(1, 6), F(3, 8)]
    w("  Column arithmetic (full policy):")
    w("    header row     *188-*308 11")
    w("    body entries   1+3/4, 4, 1, 10, 13/20, ~1/6, 3/8  (n=7, 2 rows")
    w("                   valueless: TI-DA-TA, KA-NA; SI-DU row DMG)")
    w("    sum(body) = %s ;  + header 11 = %s" %
      (fmt(sum(ent, F(0))), fmt(sum(ent, F(0)) + 11)))
    w("    KU-RO 20 ; KI-RO 5 (numeral glyph DAMAGED -- lower bound)")
    w("    KU-RO - sum(body) = %s ; KU-RO+KI-RO - sum(body) = %s"
      % (fmt(20 - sum(ent, F(0))), fmt(25 - sum(ent, F(0)))))
    wrap("No flat closure on side b alone (r533's C1 test, run on the "
         "JOINED a+b dossier, also MISMATCHed); the doc is lacunae-bearing "
         "and the KI-RO numeral itself is damaged, so the failure is not "
         "evidential of bad arithmetic -- it is UNTESTABLE.  Structurally "
         "this is the one document where *188 heads a column (*188-*308 11 "
         "as doc-initial header), names follow with mixed integer/fraction "
         "amounts, and the *188 account is CLOSED by a KU-RO and carries "
         "its own KI-RO -- quantity-column ledger syntax, not tag syntax.")
    w()
    w("  The r469 arrears companions (KI-RO docs without *188, for scale):")
    for tid in ["HT1", "HT30", "HT34"]:
        print_doc(tid)
    wrap("HT1 (KI-RO 197, names with 70/52/109/105), HT30 (KI-RO . CYP 8), "
         "HT34 (KI-RO 37) are the other STANDALONE owed lines (R469): "
         "substantial single amounts on tablets with no KU-RO.  HT15's 400 "
         "is the largest of the four; *188 is the only *NNN sign to head "
         "one.  The KI-RO instrument is structural (R469: no commodity "
         "monopoly), but its MASS is *188-concentrated (R533).")
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("5.  CROSS-SIGN CONTEXT  (question e)")
    w(BAR)
    w()
    w("Ligature/compound partners of *188 (from the form inventory):")
    w("  *86  : %d occ  (*86+*188 x%d, *86+'*188' x%d, *188-*86 x%d) --"
      % (forms.get("*86+*188", 0) + forms.get("*86+'*188'", 0)
         + forms.get("*188-*86", 0), forms.get("*86+*188", 0),
         forms.get("*86+'*188'", 0), forms.get("*188-*86", 0)))
    w("         A565 vs A566 are DISTINCT precomposed glyphs (GORILA's")
    w("         quoted vs plain variant) -- kept apart, not merged")
    w("  DU   : %d occ  (*188-DU x%d, *188-DU-SE x%d)"
      % (forms.get("*188-DU", 0) + forms.get("*188-DU-SE", 0),
         forms.get("*188-DU", 0), forms.get("*188-DU-SE", 0)))
    w("  KU   : %d occ  (*188+KU, A604)" % forms.get("*188+KU", 0))
    w("  *337 : %d occ  (*337+*188, A645; Khania roundels)"
      % forms.get("*337+*188", 0))
    w("  *308 : %d occ  (*188-*308, HT123+124b header)"
      % forms.get("*188-*308", 0))
    w("  syllabic hosts: SU-PU2-*188 x%d, PA3-*188 x%d"
      % (forms.get("SU-PU2-*188", 0), forms.get("PA3-*188", 0)))
    w()
    w("Doc-level co-occurrence (pool = %d docs with content; B=%d):"
      % (len(docpool), B_PERM))
    w("  partner   partner-docs  overlap  expected  p(>=obs)  p(<=obs)  shared docs")
    for pkey, nd, obs, exp, p, p_le, shared in cooc:
        w("  %-8s %12d %8d %9.2f %9.4f %9.4f  %s"
          % (pkey, nd, obs, exp, p, p_le,
             ",".join(shared[:5]) + ("..." if len(shared) > 5 else "")))
    w()
    p301_le = next(pl for pk, nd, ob, ex, p, pl, sh in cooc
                   if pk == "*301")
    exp301 = next(ex for pk, nd, ob, ex, p, pl, sh in cooc
                  if pk == "*301")
    wrap("R501 placed *188 OUTSIDE the *30x family (inherited shared-"
         "syllabary stock, not the LinA count-unit innovation series); the "
         "doc-level overlaps above test whether it nevertheless RUNS WITH "
         "the *301-stratified signs.  *301 contact is ZERO over 28 docs "
         "(expected %.1f; under-enrichment p(<=0)=%.4f) -- but read the "
         "confound: the *301 mass is the one-sign HT Wa nodule archive, "
         "where no second sign CAN co-occur, so much of the avoidance is "
         "support-structural.  The positive contacts that do exist are "
         "*308 (2 docs, p=%.4f -- the HT123+124b column header + HT26b), "
         "*312 (1 doc), and the operator pair KI-RO (2 docs, p=%.4f).  "
         "Ligature-level facts: *188 never ligatures with *301; its "
         "sealing-side life is built on *86/*337, two signs absent from "
         "the *30x system.  r537 context: the bare-*188 TYPE sat in a "
         "two-member cluster with MA-KA-RI-TE (a PN anchor) at purity "
         "0.50 -- unresolved there, adjudicated here.  NET: *188 is "
         "INDEPENDENT of the *301 pivot system; its family is the "
         "*86/*337 sealing-ligature circle plus a thin *308/*312 tablet "
         "contact."
         % (exp301, p301_le,
            next(p for pk, nd, ob, ex, p, pl, sh in cooc if pk == "*308"),
            next(p for pk, nd, ob, ex, p, pl, sh in cooc
                 if pk == "KI-RO")))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("6.  VERDICT  (question f)")
    w(BAR)
    w()
    w("Evidence scoreboard (this round's numbers):")
    w("  attestations               : %d occ / %d docs (HT %d occ, KH %d, cult 1)"
      % (len(occ), len(docs188), sites.get(HT, 0), sites.get("Khania", 0)))
    att_tab_n = sum(1 for o in att188 if o["supc"] == "TABLET")
    w("  register split             : TABLET %d occ (%d/%d attached numerals"
      % (len(occ_tab), att_tab_n, len(att188)))
    w("                               live here) vs SEALING %d occ (identity"
      % len(occ_seal))
    w("                               tags, numeral-adjacent %d/%d)"
      % (seal_att_n, len(occ_seal)))
    w("  attached quantities        : n=%d (%s)"
      % (len(att188), ", ".join(fmt(o["att"]["value"]) for o in att188)))
    w("  strict entry pool          : n=%d, median %s, fraction rate %d/%d"
      % (len(p188_strict),
         ("%.2f" % med188) if med188 is not None else "-",
         k, len(f188_strict)))
    w("  fraction vs count floor    : perm p=%s (strict), %s (doc-level)"
      % ("%.4f" % p_frac_gt_count if p_frac_gt_count else "-",
         "%.4f" % p_frac_doc_gt_count if p_frac_doc_gt_count else "-"))
    w("  KI-RO mass share           : strict %s / doc-level %s"
      % ("%.3f" % share_s if share_s is not None else "-",
         "%.3f" % share_d if share_d is not None else "-"))
    w("  battery nearest class      : %s (margin %.3f, shuffle p=%.3f)"
      % (winner_obs, margin_obs, p_margin))
    w("  shuffle-winner shares      : %s"
      % ", ".join("%s %.0f%%" % (c, 100 * perm_winner.get(c, 0) / B_PERM)
                  for c in CLASS_ORDER))
    w("  LOO instrument recovery    : %d/%d (WHAT-column classes mix)"
      % (loo_ok, len(loo_rows)))
    w()
    # the four-way discussion is data-driven where it can be; the prose
    # below states the structural facts that hold regardless of the
    # battery's nominal winner, then the hedged ranking.
    tab_call = var_calls.get("*188[TABLET]", (None, "-", 0.0))[1]
    seal_call = var_calls.get("*188[SEALING]", (None, "-", 0.0))[1]
    med_s = ("%.1f" % med188) if med188 is not None else "-"
    share_d_s = ("%.0f%%" % (100 * share_d)) if share_d is not None else "-"
    att_vals = ", ".join(fmt(o["att"]["value"]) for o in att188
                         if o["att"]["value"] is not None)
    ints_str = ", ".join(fmt(o["att"]["value"]) for o in ints_att)
    frac_str = ", ".join("%s on %s" % (fmt(o["att"]["value"]), o["tok"])
                         for o in frac_att)
    p_floor_s = ("%.4f" % p_frac_gt_count) if p_frac_gt_count else "-"
    wrap(f"FOUR-WAY CALL (COMMODITY-LIKE / UNIT-LIKE / TAG-LIKE / "
         f"SUI-GENERIS), hedged.  A single pooled answer is misleading by "
         f"construction: *188 is REGISTER-SPLIT.  (i) Its sealing-side "
         f"mass ({len(occ_seal)}/{len(occ)} occurrences; KH+HT roundels, "
         f"nodules, a sealing) is ligature identity-TAG behaviour -- "
         f"*86+*188 / *337+*188 / *188-DU in the r467 WHAT slot, "
         f"numeral-adjacent {seal_att_n}/{len(occ_seal)} times "
         f"(TAG-LIKE; split-vector call {seal_call}, the battery's "
         f"cleanest pole).  (ii) Its tablet-side life ({len(occ_tab)} "
         f"occurrences) is quantity-COLUMN behaviour: it heads a "
         f"quantified column (*188-*308 11 + roster, HT123+124b), takes "
         f"its own quantities (integers {ints_str} on the bare sign and "
         f"hyphen compounds; fractions {frac_str}), is CLOSED by a KU-RO "
         f"(20) and carries its own KI-RO (5[dmg] and HT15's 400) -- "
         f"syntax a pure tag never shows.  The split-vector call is "
         f"{tab_call}, but the LOO panel shows COUNT-UNIT and "
         f"COMMODITY-LOG are not separable by this instrument, so the "
         f"defensible tablet-side statement is WHAT-COLUMN OBJECT: an "
         f"independently booked good/object of unknown referent (the "
         f"r504 H0 shape -- own column beside other commodities, own "
         f"total, own deficit).  Dependent-rider syntax (commodity *188 "
         f"numeral, the r504 H5 shape) occurs {rider_n}/{len(occ)} "
         f"times -- H5 unsupported.  (iii) Measure-vs-count: the strict "
         f"entry fraction rate {k}/{len(f188_strict)} CLEARS the count "
         f"floor (perm p={p_floor_s}), so a strict head-count reading is "
         f"REJECTED-leaning; but the fraction signal enters through the "
         f"ligature variants and header-carried lines, while the bare "
         f"sign's own attachments are integer-only "
         f"(b+q={bare_tab[SIGN]['bq']}, UNDERPOWERED) -- "
         f"divisible-measure-compatible, not settled.  Magnitudes sit in "
         f"the ordinary entry band (median "
         f"{med_s}, the OLE/VIN/NI mid-band; below GRA/VIR/HIDE, above "
         f"CYP).  The people/head reading has no support (VIR on "
         f"{vir_doc_n}/{len(docs188)} *188 docs; *307-style personnel "
         f"syntax absent).  VERDICT: SPLIT-PROFILE -- TAG-LIKE in the "
         f"sealing register, COMMODITY-LIKE (WHAT-column object, "
         f"referent unrecovered) in the tablet register; *188 is "
         f"SUI-GENERIS only in the sense that, like *301 at larger scale "
         f"(R487), it is register-conditioned rather than one class.  "
         f"UNIT-LIKE in the dependent sense is the least supported "
         f"reading.")
    w()
    wrap(f"THE DEFICIT FACT, restated at dossier scale: {share_d_s} "
         f"(doc-level) of every quantity unit the corpus attributes to "
         f"*188 sits in KI-RO context -- and ALL of it is two lines "
         f"(HT15's 400, HT123+124b's damaged 5).  That concentration is a "
         f"property of ONE DOCUMENT (HT15), not of the sign's ordinary "
         f"behaviour: remove HT15 and *188 is a small quantity-column "
         f"object (entries 3/8 to 13, one KU-RO 20, KI-RO 5[dmg]).  The "
         f"'largest arrears object in the corpus' is thus arrears "
         f"RECORDING being document-shaped (R533: deficit recording "
         f"follows the document, not the commodity) landing once on a "
         f"*188 account of unusual size.  What *188 denotes remains "
         f"UNRECOVERED; nothing here is a reading.")
    w()
    obs301 = next(ob for pk, nd, ob, ex, p, pl, sh in cooc
                  if pk == "*301")
    w("Future discriminators (concrete, falsifiable):")
    w("  1. a FRACTION directly ATTACHED to the BARE sign -> would settle")
    w("     the divisibility question on the sign itself (currently every")
    w("     attached fraction rides a +KU / *86 ligature variant and the")
    w("     line-level fractions are header-carried; bare b+q=%d is"
      % bare_tab[SIGN]["bq"])
    w("     integer-only) -> the r504 *308-class divisible-measure reading;")
    w("  2. a *188 line under a SA-RA2 header or inside a VIR muster ->")
    w("     would break the current operator profile (only KI-RO/KU-RO);")
    w("  3. any *86+*188 / *337+*188 ROUNDEL acquiring a numeral -> would")
    w("     collapse the register split (tag vs column) this verdict rests on;")
    w("  4. a second '*188 . KI-RO <large>' document -> would make the")
    w("     deficit linkage a property of the SIGN, not of HT15;")
    w("  5. *188 co-occurring with *301 on one document (currently %s)"
      % ("%d docs" % obs301))
    w("     -> would tie it into the pivot system r501 keeps it out of.")
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    lig_n = sum(c for t, c in forms.items() if "+" in t)
    cmpd_n = sum(c for t, c in forms.items() if t != SIGN)
    ht_docs_n = sum(1 for d in docs188 if d.startswith("HT"))
    ht_tab_n = sum(1 for d in docs188 if d.startswith("HT")
                   and support_class(support_of(data, d)[0]) == "TABLET")
    wrap(f"DOSSIER: *188 = {len(occ)} token-occurrences on {len(docs188)} "
         f"documents (HT {sites.get(HT, 0)} occ on {ht_docs_n} docs incl. "
         f"{ht_tab_n} tablets; Khania {sites.get('Khania', 0)} occ, all Wc "
         f"roundels; 1 cult-vessel word PSIZa1 *188-DU-SE).  The two "
         f"streams agree exactly: AB188 = U+10653 plus four precomposed "
         f"ligature codepoints (A565/A566/A604/A645); {forms.get(SIGN, 0)} "
         f"bare tokens, {lig_n} '+' ligature tokens, "
         f"{cmpd_n - lig_n} other compounds.  MAGNITUDE: attached "
         f"quantities n={len(att188)} ({att_vals}), all on tablets, "
         f"entry-scale (strict entry median {med_s}: the OLE/VIN/NI "
         f"mid-band); fraction rate {k}/{len(f188_strict)} strict "
         f"(doc-level {kd}/{len(f188_doc)}) CLEARS the count floor (perm "
         f"p={p_floor_s}), the fraction signal entering via ligature "
         f"variants and header-carried lines (the bare sign's own "
         f"attachments are integer-only, b+q={bare_tab[SIGN]['bq']}); "
         f"KI-RO holds {share_d_s} of doc-level *188 mass, all of it HT15 400 "
         f"+ HT123+124b 5[dmg]; r533's five published cells "
         f"{'reproduce EXACTLY' if repro_all else 'DIVERGE (see 2a)'}.  "
         f"BATTERY: pooled nearest class {winner_obs} (margin "
         f"{margin_obs:.3f}, label-shuffle p={p_margin:.3f}; "
         f"{'no dominant attractor, winner shares near-uniform, max' if att_pct < 35 else 'attractor confound:'} "
         f"{att_cls} {att_pct:.0f}%; LOO {loo_ok}/{len(loo_rows)}, "
         f"WHAT-column classes mix) -- register-split calls: TABLET "
         f"{tab_call} / SEALING {seal_call}.  VERDICT: SPLIT-PROFILE -- "
         f"TAG-LIKE in the sealing register (numeral-adjacent "
         f"{seal_att_n}/{len(occ_seal)}), "
         f"COMMODITY-LIKE WHAT-column object (own column, own KU-RO, own "
         f"KI-RO; referent unrecovered) in the tablet register; "
         f"dependent-rider UNIT reading unsupported (rider syntax "
         f"{rider_n}/{len(occ)}); the deficit concentration is one "
         f"document's (HT15) doing, not the sign's ordinary economy.  All "
         f"claims class-level; small-N hedged; FIREWALL intact.")
    w()
    w(BAR)
    w("END OF R551 RESULTS")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(BUF.getvalue())
    print("written:", OUT)
    print(BUF.getvalue()[:1500])


if __name__ == "__main__":
    main()
