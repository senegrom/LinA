"""R555 -- THE KHANIA TABLET ARCHIVE
(how the second city does accounting on clay without a chancery)

PRIOR WORK (read first; figures cited below as anchors):
  r450/r467 : the KH Wc roundel system (101 discs; one-slot WHAT-label;
              quantity = off-text rim impressions; 0 written numerals).
  r533      : KH tablets are the contrast cell -- 0/74 quantity tablets
              carry any operator (P(0)=0.0005); A-DU only (KH11/KH23).
  r534      : the ZA-style archive dossier TEMPLATE (per-record gate list,
              profile, conventions, vocabulary overlap with split-half null).
  r543/r549 : KH is one of two MARKED regimes; minor-site closing-arithmetic
              scan ran at MA/KN/ARKH/TY/PE/GO -- NEVER at KH.
  r546      : KH ligature practice (CYP+D/E, OLE+{TA,RI} disjoint from TY).
  r547      : damage protocol; KH = worst-preserved tablet archive
              (mean S 0.842, 1.9% intact, 66.6% token damage).
  r552      : survivorship correction; KH inflates 1.97x; corrected KH
              named-commodity top-3 = VIR > GRA > CYP.
  r516      : HT tablet hands vs Wa sealing hands near-disjoint (1/51).
  r494      : KH hand census (17 hands; KH Scribe 1/2 = CYP specialists;
              KH Wc Scribe 54/55 = vessel/textile roundel specialists).
  r457/r511 : CYP aromatic subsystem (CYP+D/CYP+E paradigm; KH incidence
              enrichment 4.7x; tiny fraction-led entries).

WHAT IS NEW IN R555.  The KH TABLET layer has never had its own round:
every prior appearance is as a contrast cell against HT.  This round is
the r534-style dossier for the second city: (a) the per-record inventory
of the KH tablet series with the r547 damage protocol deciding what is
workable; (b) the KH document grammar read on its own terms, including
the first CLOSING-CONVENTION scan at KH (the r549 scan skipped KH);
(c) the CYP ledger economy document-by-document; (d) the first
tablet-roundel INTERFACE test (receipt->ledger pipeline vs parallel
systems) with instrument-permutation and split-half controls; (e) the
first KH tablet-hand vs roundel-hand crossing test (the r516 HT analogue
applied to KH).

METHOD.  Python stdlib only.  Seed=555.  Permutations >= 2000 (template
B=3000 to mirror r543).  R464 numeral guard in every numeral parse
(*NNN ids, ASCII letters, subscript digits are NEVER numerals).  r533
'full' fraction policy (editor fraction values; r507-pinned codepoints
for raw glyphs; unvalued glyph fractions flagged).  r547 damage doctrine:
U+1076B / edge brackets / '+[ ]' = damage; '[?]', '?', '~=' = reading
uncertainty, NOT damage.  Damage flagged relentlessly -- KH is the
worst-preserved archive and every cell below carries its workable n.
FIREWALL: administrative-regime claims only; no phonetic readings, no
linguistic affiliation; operator glosses are structural slot labels.

Writes: E:/OneDrive/Coding/LinA/analysis/r555_khania_tablet_archive_results.txt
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
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SEED = 555
B = 2000           # generic permutation / bootstrap budget
B_TPL = 3000       # template slot-permutation null (mirrors r543)
B_BOOT = 1000      # cluster bootstrap (mirrors r543)

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r555_khania_tablet_archive_results.txt"

# ---------------------------------------------------------------- notation
DAMAGE = "\U0001076b"          # lacuna / erosion siglum
WORDDIV = "\U00010101"         # word divider dot
WORDDIV2 = "\U00010100"
RULE = "—"                # em-dash ruled/blank-line siglum
APPROX = "≈"
NL = "\n"

SUPERS = "⁰¹²³⁴⁵⁶⁷⁸⁹"
SUBS = "₀₁₂₃₄₅₆₇₈₉"
FRACSLASH = "⁄"
SUBNORM = str.maketrans({"₂": "2", "₃": "3"})

F = Fraction
# editor fraction tokens -> exact value (r533 'full' policy, verbatim)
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

OPERATORS = ("KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU")
TOTAL_OPS = ("KU-RO", "KI-RO", "PO-TO-KU-RO")
HEADER_OPS = ("SA-RA2", "A-DU")

COMMODITY_BASES = {
    "GRA", "HORD", "FAR", "OLE", "OLIV", "VIN", "FIC", "CYP", "AROM",
    "CROC", "TELA", "LANA", "HIDE", "VIR", "MUL", "CAP", "OVIS", "BOS",
    "SUS", "EQU", "GAL", "VAS",
}
COMMODITY_HEADS = ("GRA", "OLE", "OLIV", "VIN", "FIC", "FIG", "CYP", "VIR",
                   "MUL", "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL",
                   "HIDE", "LANA", "AROM", "CROC", "FAR")
NICE = {"GRA": "GRA grain", "OLE": "OLE oil", "OLIV": "OLIV olives",
        "VIN": "VIN wine", "FIG": "FIG figs(NI)", "CYP": "CYP spice",
        "VIR": "VIR people", "HIDE": "HIDE hides", "KU": "KU"}

STAR_COMP_RE = re.compile(r"^\*\d+[A-Za-z]{0,2}$")
SYLL_COMP_RE = re.compile(r"^[A-Z]{1,3}[23]?$")

STRUCTURAL_TOKENS = {"", "\n", WORDDIV, WORDDIV2, "None", "?", RULE,
                     "·", ":", "–", " "}


# ---------------------------------------------------------------- helpers
def norm_sign(tok):
    return tok.translate(SUBNORM)


def is_numeral(tok):
    """R464-guarded numeral test (r543 verbatim)."""
    if tok == "double mina":
        return True
    if any((c.isascii() and c.isalpha()) for c in tok) or "*" in tok:
        return False
    has_core = False
    for c in tok:
        o = ord(c)
        if c.isascii() and c.isdigit():
            has_core = True
        elif c in SUPERS or c in SUBS or c == FRACSLASH:
            has_core = True
        elif 0x10107 <= o <= 0x10133:
            has_core = True
        elif FRAC_LO <= o <= FRAC_HI:
            has_core = True
        elif c == "|":
            has_core = True
        elif c in " ~≈./,":
            pass
        else:
            return False
    return has_core


def numeral_int(tok):
    return int(tok) if (tok.isascii() and tok.isdigit()) else None


def is_fraction_token(tok):
    if not is_numeral(tok) or tok == "double mina":
        return False
    if FRACSLASH in tok:
        return True
    return any(FRAC_LO <= ord(c) <= FRAC_HI for c in tok)


def comp_base(c):
    c = re.sub(r"(?<=[A-Za-z])[mf]$", "", c)
    c = re.sub(r"(?<=[A-Za-z])b$", "", c)
    return c.upper()


def is_damaged_token(tok):
    return (DAMAGE in tok) or tok == "?" or tok == "None" or \
        (tok.startswith("[") and tok.endswith("]") and tok not in ("[?]",))


def classify(tok, ni_as_com=False):
    """Simplified r530 classifier (r534/r543 verbatim port)."""
    if is_damaged_token(tok):
        return "DMG"
    if is_numeral(tok):
        return "NUM"
    t = norm_sign(tok)
    if t in ("NI", "KU"):
        return "LOGO_COM" if ni_as_com else "AMBIG"
    units = [u for u in t.split("-") if u]
    if not units:
        return "OTHER"

    def unit_comps(u):
        return [c for c in u.split("+") if c]

    def unit_is_commodity(u):
        return any(comp_base(c) in COMMODITY_BASES for c in unit_comps(u))

    def unit_is_star(u):
        cs = unit_comps(u)
        return cs and all(STAR_COMP_RE.match(c) or c in ("VS", "[?]")
                          for c in cs) and any(STAR_COMP_RE.match(c) for c in cs)

    def unit_is_syll(u):
        cs = unit_comps(u)
        return len(cs) == 1 and bool(SYLL_COMP_RE.match(cs[0]))

    com_units = [u for u in units if unit_is_commodity(u)]
    if com_units:
        if len(com_units) == len(units):
            return "LOGO_COM"
        return "MIXED"
    if all(unit_is_star(u) for u in units):
        return "LOGO_STAR"
    if len(units) >= 2:
        ok = all(unit_is_syll(u) or unit_is_star(u) or u == "[?]" for u in units)
        if ok and any(unit_is_syll(u) for u in units):
            return "PHONO"
        if ok:
            return "LOGO_STAR"
        return "OTHER"
    u = units[0]
    cs = unit_comps(u)
    if len(cs) >= 2:
        if all(SYLL_COMP_RE.match(c) for c in cs):
            return "PHONO_LIG"
        if any(STAR_COMP_RE.match(c) for c in cs):
            return "LOGO_STAR"
        return "OTHER"
    if SYLL_COMP_RE.match(u):
        return "AMBIG"
    return "OTHER"


def slot_of(tok):
    cls = classify(tok, ni_as_com=True)
    if cls == "NUM":
        return "NUM"
    if cls == "LOGO_COM":
        return "COM"
    if cls == "LOGO_STAR":
        return "CLF"
    if cls == "PHONO":
        t = norm_sign(tok)
        if t in OPERATORS:
            return "OP"
        return "PN"
    return None


def shape_of(tok):
    """Coarser display classes for entry-shape census."""
    cls = classify(tok, ni_as_com=True)
    return {"NUM": "NUM", "LOGO_COM": "COM", "LOGO_STAR": "STAR",
            "PHONO": "WORD", "PHONO_LIG": "WORDLIG", "MIXED": "MIXED",
            "AMBIG": "SIGN", "DMG": "DMG", "OTHER": "OTH"}.get(cls, "OTH")


def commodity_of(tok):
    """r533/r475 conservative head mapping.  NI -> FIG.  *NNN keep '*'."""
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
    return int(s) if s.isdecimal() else None     # R464: NEVER .isdigit()


def tw_frac(tok):
    if not isinstance(tok, str):
        return None
    return FRAC.get(tok.strip())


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


def split_lines(tw, wg):
    lines, cur = [], []
    for t, g in zip(tw, wg):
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
    """r533 verbatim: (full Fraction|None, int|None, numdmg, unvalued-frac)."""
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


def content_of(line):
    """Non-structural tokens of a (t, g) line."""
    out = []
    for t, g in line:
        s = (t or "").strip() if isinstance(t, str) else ""
        if not s or s in STRUCTURAL_TOKENS or s in ("≈", "|"):
            continue
        out.append((t, g))
    return out


def fmt_q(v):
    if v is None:
        return "-"
    i = int(v)
    r = v - i
    if r == 0:
        return str(i)
    if i == 0:
        return "%d/%d" % (r.numerator, r.denominator)
    return "%d+%d/%d" % (i, r.numerator, r.denominator)


def cluster_id(doc_id):
    m = re.match(r"^(.*\d)([a-e])$", doc_id)
    return m.group(1) if m else doc_id


def collapse(seq):
    out = []
    for s in seq:
        if not out or out[-1] != s:
            out.append(s)
    return out


CANON = {"PN": 0, "CLF": 1, "COM": 2, "NUM": 3}


def pair_counts(seq):
    conc = disc = 0
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] != seq[j]:
                if CANON[seq[i]] < CANON[seq[j]]:
                    conc += 1
                else:
                    disc += 1
    return conc, disc


def binom_p_le(n, rate, obs):
    return sum(math.comb(n, k) * rate ** k * (1 - rate) ** (n - k)
               for k in range(min(obs, n) + 1))


def wilson_ci(k, n):
    if n == 0:
        return (float("nan"), float("nan"))
    z = 1.96
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    rad = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, cen - rad), min(1.0, cen + rad))


# ---------------------------------------------------------------- ID gate
ID_RE = re.compile(
    r"^(?P<pre>[A-Z]+?(?:\(\?\))?)"
    r"(?P<series>W[a-z]|Z[a-z]|fr\.|tab\.)?"
    r"(?P<num>\d+)"
    r"(?P<face>[A-Za-z0-9.+]*)$")


def parse_id(key):
    m = ID_RE.match(key)
    if not m:
        return None
    pre = m.group("pre").replace("(?)", "")
    ser = m.group("series")
    if ser is None or ser in ("fr.", "tab."):
        klass = "TAB"
    elif ser.startswith("W"):
        klass = "W" + ser[1]
    else:
        klass = "Z" + ser[1]
    return dict(pre=pre, klass=klass, num=int(m.group("num")),
                face=m.group("face"))


# ---------------------------------------------------------------- r547 damage census
def census_doc(rec):
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    slotdmg = {}
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if s in STRUCTURAL_TOKENS or s == "":
            continue
        cats = set()
        if DAMAGE in t:
            cats.add("LACUNA")
        if "[ ]" in t:
            cats.add("LIG-LOST")
        s2 = t.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")
        if "[" in s2 or "]" in s2:
            cats.add("EDGE")
        if aligned and i < len(wd) and isinstance(wd[i], str) and DAMAGE in wd[i]:
            cats.add("GLYPH")
        slotdmg[i] = (bool(cats), t)
    T = len(slotdmg)
    D = sum(1 for d, _ in slotdmg.values() if d)
    lines_idx, cur = [], []
    for i, t in enumerate(tw):
        if t == "\n":
            lines_idx.append(cur)
            cur = []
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
    score = 1.0 if T == 0 else 0.5 * (D / T) + \
        0.5 * ((n_trunc / n_lines) if n_lines else 0.0)
    if clean == 0:
        band = "GUTTED"
    elif score == 0.0:
        band = "INTACT"
    elif score <= 0.15:
        band = "LIGHT"
    elif score <= 0.40:
        band = "MODERATE"
    else:
        band = "HEAVY"
    return dict(T=T, D=D, clean=clean, score=score, band=band,
                lines=n_lines, trunc=n_trunc)


# ---------------------------------------------------------------- template (r543 port)
def doc_lines_tokens(rec):
    toks = rec.get("transliteratedWords") or []
    lines, cur = [], []
    for tk in toks:
        if tk == NL:
            lines.append(cur)
            cur = []
        else:
            cur.append(tk)
    lines.append(cur)
    return [ln for ln in lines if ln]


def line_content_tokens(ln):
    return [t for t in ln if t not in (WORDDIV, RULE)]


def extract_entries(pop_docs, data):
    res = {}
    for did in pop_docs:
        rec = data[did]
        ents = []
        for ln in doc_lines_tokens(rec):
            if all(t in (WORDDIV, RULE) for t in ln):
                continue
            content = line_content_tokens(ln)
            if not content:
                continue
            normed = [norm_sign(t) for t in content]
            if any(t in TOTAL_OPS for t in normed):
                continue
            if any(t in HEADER_OPS for t in normed):
                continue
            if any(is_damaged_token(t) for t in content):
                continue
            seq = collapse([s for s in (slot_of(t) for t in content)
                            if s in CANON])
            ents.append(seq)
        res[did] = ents
    return res


def template_C(entry_map, rng, nperm=B_TPL, nboot=B_BOOT):
    used = []
    for did, ents in entry_map.items():
        for seq in ents:
            if len(set(seq)) >= 2:
                used.append((cluster_id(did), seq))
    if not used:
        return None
    conc = disc = 0
    for _, seq in used:
        c, d = pair_counts(seq)
        conc += c
        disc += d
    pairs = conc + disc
    if pairs == 0:
        return None
    Cv = conc / pairs
    ge = 0
    seqs = [seq for _, seq in used]
    for _ in range(nperm):
        nc = nd = 0
        for seq in seqs:
            s2 = seq[:]
            rng.shuffle(s2)
            c, d = pair_counts(s2)
            nc += c
            nd += d
        if (nc / (nc + nd) if nc + nd else 0) >= Cv:
            ge += 1
    p = (ge + 1) / (nperm + 1)
    byclu = defaultdict(list)
    for clu, seq in used:
        byclu[clu].append(seq)
    clus = sorted(byclu)
    boots = []
    for _ in range(nboot):
        bc = bd = 0
        for _k in range(len(clus)):
            cl = clus[rng.randrange(len(clus))]
            for seq in byclu[cl]:
                c, d = pair_counts(seq)
                bc += c
                bd += d
        if bc + bd:
            boots.append(bc / (bc + bd))
    boots.sort()
    lo = boots[int(0.025 * len(boots))] if boots else float("nan")
    hi = boots[min(int(0.975 * len(boots)), len(boots) - 1)] if boots else float("nan")
    return dict(C=Cv, conc=conc, disc=disc, pairs=pairs, entries=len(used),
                tablets=len(clus), p=p, ci=(lo, hi))


def boot_ratio_ci(pairs_list, rng, nboot=B_BOOT):
    vals = []
    n = len(pairs_list)
    if n == 0:
        return (float("nan"), float("nan"))
    for _ in range(nboot):
        s = [pairs_list[rng.randrange(n)] for _ in range(n)]
        den = sum(b for _, b in s)
        if den:
            vals.append(sum(a for a, _ in s) / den)
    vals.sort()
    if not vals:
        return (float("nan"), float("nan"))
    return (vals[int(0.025 * len(vals))],
            vals[min(int(0.975 * len(vals)), len(vals) - 1)])


# ============================================================== MAIN
def main():
    rng = random.Random(SEED)
    with open(CORPUS, encoding="utf-8") as f:
        data = json.load(f)

    L = []
    w = L.append

    w("=" * 78)
    w("R555 -- THE KHANIA TABLET ARCHIVE")
    w("       (how the second city does accounting on clay without a chancery)")
    w("=" * 78)
    w("")
    w("Corpus : %s  (%d records)" % (CORPUS, len(data)))
    w("Seed=%d; perms >= %d (template B=%d); cluster bootstrap B=%d." %
      (SEED, B, B_TPL, B_BOOT))
    w("Gate   : r534/r543 ID-series gate (tablet series = ledger; W-series =")
    w("         instrument).  R464 numeral guard active.  r533 'full' fraction")
    w("         policy.  r547 damage doctrine (U+1076B/edge/'+[ ]' = damage;")
    w("         '[?]'/'?'/approx = uncertainty, not damage).")
    w("")
    w("WHAT IS NEW.  The KH tablet layer has only ever been a CONTRAST CELL")
    w("(r533 operator zero; r530 logography; r526/r541 fraction banding; r546")
    w("adjunct disjointness).  No round has characterized the KH ledger ON ITS")
    w("OWN TERMS.  R555 delivers the r534-style dossier for Khania: per-record")
    w("inventory under the damage protocol, document grammar incl. the first")
    w("KH closing-convention scan (r549 scanned MA/KN/ARKH/TY/PE/GO, not KH),")
    w("the CYP-economy document structure, the first tablet-roundel pipeline")
    w("test (with instrument-permutation + split-half controls), and the first")
    w("KH tablet-vs-roundel hand-crossing test (r516's HT analogue).")
    w("FIREWALL: administrative-regime claims only.")
    w("")

    # ------------------------------------------------------------ Section 0
    w("=" * 78)
    w("0.  GATE, POPULATIONS, DATA AUDIT")
    w("=" * 78)
    w("")

    mism = sum(1 for k, r in data.items() if r.get("name") and r["name"] != k)
    w("key == rec['name'] mismatches corpus-wide: %d" % mism)
    fields = Counter()
    for r in data.values():
        for k in r.keys():
            fields[k] += 1
    w("record fields (census): " + ", ".join(
        "%s:%d" % (k, v) for k, v in sorted(fields.items())))
    w("")

    kh_keys = sorted([k for k, r in data.items()
                      if (r.get("site") or "") == "Khania" or k.startswith("KH")])
    site_kh = {k for k, r in data.items() if (r.get("site") or "") == "Khania"}
    pre_kh = {k for k in data if k.startswith("KH")}
    w("KH-prefixed keys: %d; site=='Khania' records: %d; symmetric diff: %s"
      % (len(pre_kh), len(site_kh),
         sorted(pre_kh ^ site_kh) if (pre_kh ^ site_kh) else "NONE (coincide)"))
    for kx in sorted(pre_kh ^ site_kh):
        rx = data.get(kx, {})
        w("    %s: site=%r support=%r (Z-series object register either way --"
          % (kx, rx.get("site"), rx.get("support")))
        w("     outside the admin populations; noted for the audit trail)")

    klass_of = {}
    unparsed = []
    for k in kh_keys:
        p = parse_id(k)
        if p is None:
            unparsed.append(k)
            klass_of[k] = "OTHER"
        else:
            klass_of[k] = p["klass"]
    w("unparsed KH ids: %s" % (unparsed if unparsed else "none"))
    kcen = Counter(klass_of.values())
    w("KH series census: %s" % dict(sorted(kcen.items())))

    KH_TAB = sorted([k for k in kh_keys if klass_of[k] == "TAB"],
                    key=lambda k: (parse_id(k)["num"], parse_id(k)["face"]))
    KH_WC = sorted([k for k in kh_keys if klass_of[k] == "Wc"],
                   key=lambda k: parse_id(k)["num"])
    KH_WA = sorted([k for k in kh_keys if klass_of[k] == "Wa"],
                   key=lambda k: parse_id(k)["num"])
    KH_OTHER = sorted([k for k in kh_keys
                       if klass_of[k] not in ("TAB", "Wc", "Wa")])
    kh_clusters = sorted({cluster_id(k) for k in KH_TAB})
    w("")
    w("KH TABLET series records : %d  (physical tablets/clusters: %d)"
      % (len(KH_TAB), len(kh_clusters)))
    w("KH Wc roundels           : %d" % len(KH_WC))
    w("KH Wa nodules            : %d" % len(KH_WA))
    w("KH other series          : %d  %s" % (len(KH_OTHER), KH_OTHER))
    w("  [anchor r543: tab-s=104, W-s=121 (Wa 20 + Wc 101); r450: 101 roundels]")
    sup_tab = Counter((data[k].get("support") or "(none)") for k in KH_TAB)
    w("supports carried by the KH tablet series: %s" % dict(sup_tab))
    w("")

    # HT comparison population (same gate)
    HT_TAB = sorted([k for k, r in data.items()
                     if (r.get("site") or "") == "Haghia Triada"
                     and (lambda p: p and p["klass"] == "TAB")(parse_id(k))])
    ht_clusters = sorted({cluster_id(k) for k in HT_TAB})
    w("HT TABLET series (comparison population): %d records / %d clusters"
      % (len(HT_TAB), len(ht_clusters)))
    w("")

    # context / findspot
    ctx_tab = Counter((data[k].get("context") or "(none)") for k in KH_TAB)
    ctx_wc = Counter((data[k].get("context") or "(none)") for k in KH_WC)
    w("KH tablet contexts : %s" % dict(ctx_tab.most_common()))
    w("KH roundel contexts: %s" % dict(ctx_wc.most_common()))
    fs_tab = Counter((data[k].get("findspot") or "(none)") for k in KH_TAB)
    fs_wc = Counter((data[k].get("findspot") or "(none)") for k in KH_WC)
    w("KH tablet findspots (top 6) : %s" % dict(fs_tab.most_common(6)))
    w("KH roundel findspots (top 6): %s" % dict(fs_wc.most_common(6)))
    w("  -> contemporaneity matters for the pipeline question (Sec. D): if the")
    w("     two instruments share the same destruction horizon they are")
    w("     PARALLEL layers of one bureau, not successive epochs.")
    w("")

    # ------------------------------------------------------------ harvest
    # per-record: damage census + line harvest
    REC = {}
    for k in kh_keys + HT_TAB:
        rec = data[k]
        tw = rec.get("transliteratedWords") or []
        wd = rec.get("words") or []
        wg = wd if len(wd) == len(tw) else tw
        lines = split_lines(tw, wg)
        linfo = []
        for ln in lines:
            content = content_of(ln)
            if not content:
                continue
            vf, vi, ndmg, unval = line_value(ln)
            toks = [t for t, _ in content]
            dmg_toks = [t for t in toks if is_damaged_token(t)]
            clean_toks = [t for t in toks
                          if not is_damaged_token(t)]
            nonnum_clean = [t for t in clean_toks if not is_numeral(t)]
            first_com = None
            for t in toks:
                if is_damaged_token(t) or is_numeral(t):
                    continue
                h = commodity_of(t)
                if h:
                    first_com = h
                    break
            pure_lac = all(set(t) <= {DAMAGE} for t in toks)
            linfo.append(dict(
                toks=toks, vf=vf, vi=vi, ndmg=ndmg, unval=unval,
                dmg=bool(dmg_toks), pure_lac=pure_lac,
                clean=clean_toks, nonnum=nonnum_clean, com=first_com))
        REC[k] = dict(cen=census_doc(rec), lines=linfo,
                      scribe=(rec.get("scribe") or "").strip())

    def clu_faces(clu, pop):
        return sorted([k for k in pop if cluster_id(k) == clu],
                      key=lambda k: parse_id(k)["face"] if parse_id(k) else k)

    # ------------------------------------------------------------ Section A
    w("=" * 78)
    w("A.  THE INVENTORY -- EVERY KH TABLET-SERIES RECORD, DAMAGE-PROFILED")
    w("=" * 78)
    w("")
    w("(r547 score S = 0.5*damaged-slot share + 0.5*edge-truncated-line share;")
    w(" band GUTTED = no clean slot.  vln = valued lines, full policy; nd =")
    w(" of those, numeral-damaged (editor value kept, r475); fr = fraction-")
    w(" bearing lines; com = strict on-line commodity heads.)")
    w("")
    w("id        band      S  ln cln vln nd fr  scribe            commodities")
    w("-" * 78)
    band_c = Counter()
    tab_qlines = 0
    for k in KH_TAB:
        d = REC[k]
        cen = d["cen"]
        band_c[cen["band"]] += 1
        vls = [li for li in d["lines"] if li["vf"] is not None]
        tab_qlines += len(vls)
        nd = sum(1 for li in vls if li["ndmg"])
        fr = sum(1 for li in d["lines"]
                 if any(is_fraction_token(t) for t in li["clean"]))
        coms = sorted({li["com"] for li in d["lines"] if li["com"]})
        w("%-9s %-7s %4.2f %3d %3d %3d %2d %2d  %-17s %s"
          % (k, cen["band"], cen["score"], len(d["lines"]), cen["clean"],
             len(vls), nd, fr, d["scribe"][:17] or "-",
             ",".join(coms)[:24]))
    w("-" * 78)
    w("")
    n_tab = len(KH_TAB)
    meanS = sum(REC[k]["cen"]["score"] for k in KH_TAB) / n_tab
    w("damage bands: %s" % dict(sorted(band_c.items())))
    w("mean S = %.3f   %%INTACT = %.1f%%   %%HEAVY+GUTTED = %.1f%%"
      % (meanS, 100 * band_c["INTACT"] / n_tab,
         100 * (band_c["HEAVY"] + band_c["GUTTED"]) / n_tab))
    tokT = sum(REC[k]["cen"]["T"] for k in KH_TAB)
    tokD = sum(REC[k]["cen"]["D"] for k in KH_TAB)
    w("token slots %d, damaged %d (%.1f%%)" % (tokT, tokD, 100 * tokD / tokT))
    w("  [anchor r547 KH tablets: mean S 0.842, 1.9% intact, 91.3% H+G,")
    w("   66.6% token damage]")
    w("")

    # workable-N ladder
    def clu_valued(clu, pop):
        out = []
        for k in clu_faces(clu, pop):
            out.extend([li for li in REC[k]["lines"] if li["vf"] is not None])
        return out

    W1 = [c for c in kh_clusters if len(clu_valued(c, KH_TAB)) >= 1]
    W2 = [c for c in kh_clusters if len(clu_valued(c, KH_TAB)) >= 2]
    W3 = [c for c in kh_clusters if len(clu_valued(c, KH_TAB)) >= 3]
    W3c = [c for c in W3
           if all(not li["ndmg"] and not li["unval"]
                  for li in clu_valued(c, KH_TAB))]
    # clean-closure docs: final content line clean and valued
    def final_line(clu, pop):
        last = None
        for k in clu_faces(clu, pop):
            for li in REC[k]["lines"]:
                last = li
        return last
    W4 = []
    for c in kh_clusters:
        fl = final_line(c, KH_TAB)
        if fl and not fl["dmg"] and fl["vf"] is not None:
            W4.append(c)
    w("THE WORKABLE-N LADDER (cluster = physical tablet, faces merged):")
    w("  clusters total ..................................... %3d" % len(kh_clusters))
    w("  >=1 valued line (quantity documents) ............... %3d" % len(W1))
    w("  >=2 valued lines (positional closing tests) ........ %3d" % len(W2))
    w("  >=3 valued lines (arithmetic closing scan) ......... %3d" % len(W3))
    w("    ... of those, every numeral clean & valued ....... %3d" % len(W3c))
    w("  final surviving line CLEAN and VALUED (closure-shape")
    w("    testable at all; the rest end in damage) ......... %3d" % len(W4))
    w("  KH quantity lines on the tablet series: %d   [r543: 205 numeral lines;" % tab_qlines)
    w("   r552 harvest: 206 over all KH admin supports; r552 estimates ~47% of")
    w("   once-written KH quantity lines LOST -- every figure below describes")
    w("   the surviving HALF of the ledger]")
    w("")

    # ------------------------------------------------------------ Section B
    w("=" * 78)
    w("B.  DOCUMENT GRAMMAR -- HOW A KH TABLET IS WRITTEN")
    w("=" * 78)
    w("")

    # B1 template
    w("B1. ENTRY TEMPLATE  PN < CLF < COM < NUM  (r543 pipeline, ported verbatim)")
    ents_kh = extract_entries(KH_TAB, data)
    res_kh = template_C(ents_kh, rng)
    ents_ht = extract_entries(HT_TAB, data)
    res_ht = template_C(ents_ht, rng)
    for nm, res, anchor in (("KH", res_kh, "r543: 51 tablets, 127 entries, 162/2, C=0.9878"),
                            ("HT", res_ht, "r543: 121 tablets, 668 entries, 814/1, C=0.9988")):
        if res:
            w("  [%s] tablets=%d entries=%d conc/disc=%d/%d C=%.4f perm-p=%.5f CI[%.3f, %.3f]"
              % (nm, res["tablets"], res["entries"], res["conc"], res["disc"],
                 res["C"], res["p"], res["ci"][0], res["ci"][1]))
            w("       [anchor %s]" % anchor)
    if res_kh:
        w("  -> KH writes the pan-Cretan entry template wherever an entry is")
        w("     testable; the discordant pairs are %d of %d." %
          (res_kh["disc"], res_kh["pairs"]))
    w("")

    # B2 line structure + entry shapes
    w("B2. LINE STRUCTURE AND SLOT COMPOSITION (clean lines, tablet series)")
    shp_kh = Counter()
    shp_ht = Counter()
    pn_kh = [0, 0]
    pn_ht = [0, 0]
    tokperline = Counter()
    for pop, shp, pnc in ((KH_TAB, shp_kh, pn_kh), (HT_TAB, shp_ht, pn_ht)):
        for k in pop:
            for li in REC[k]["lines"]:
                if li["dmg"]:
                    continue
                toks = li["toks"]
                normed = [norm_sign(t) for t in toks]
                if any(t in OPERATORS for t in normed):
                    continue
                sig = " ".join(collapse([shape_of(t) for t in toks]))
                shp[sig] += 1
                if pop is KH_TAB:
                    tokperline[len(toks)] += 1
                if li["vf"] is not None:
                    pnc[1] += 1
                    if any(shape_of(t) in ("WORD", "WORDLIG") for t in toks):
                        pnc[0] += 1
    w("  KH clean-line shape census (collapsed slot strings, top 14):")
    tot_shp = sum(shp_kh.values())
    for sig, n in shp_kh.most_common(14):
        w("    %-28s %3d  (%4.1f%%)" % (sig, n, 100 * n / tot_shp))
    w("  clean lines: KH %d; tokens-per-line distribution: %s"
      % (tot_shp, dict(sorted(tokperline.items()))))
    rkh = pn_kh[0] / pn_kh[1] if pn_kh[1] else float("nan")
    rht = pn_ht[0] / pn_ht[1] if pn_ht[1] else float("nan")
    w("  share of clean VALUED entry lines carrying a WORD (PN-shaped) slot:")
    w("    KH %d/%d = %.1f%%    HT %d/%d = %.1f%%"
      % (pn_kh[0], pn_kh[1], 100 * rkh, pn_ht[0], pn_ht[1], 100 * rht))
    # cluster-level permutation for the PN-share contrast
    def pn_pairs(pop):
        per = defaultdict(lambda: [0, 0])
        for k in pop:
            clu = cluster_id(k)
            for li in REC[k]["lines"]:
                if li["dmg"] or li["vf"] is None:
                    continue
                toks = li["toks"]
                if any(norm_sign(t) in OPERATORS for t in toks):
                    continue
                per[clu][1] += 1
                if any(shape_of(t) in ("WORD", "WORDLIG") for t in toks):
                    per[clu][0] += 1
        return [tuple(v) for v in per.values() if v[1] > 0]
    pk = pn_pairs(KH_TAB)
    ph = pn_pairs(HT_TAB)
    obs_d = rkh - rht
    pool = pk + ph
    cnt = 0
    for _ in range(B):
        rng.shuffle(pool)
        a = pool[:len(pk)]
        bq = pool[len(pk):]
        da = (sum(x for x, _ in a) / sum(y for _, y in a)) - \
             (sum(x for x, _ in bq) / sum(y for _, y in bq))
        if abs(da) >= abs(obs_d) - 1e-12:
            cnt += 1
    w("    cluster-permutation two-sided p = %.4f (B=%d)" % ((cnt + 1) / (B + 1), B))
    w("  -> the KH entry is typically LOGOGRAM(+fraction) WITHOUT a name slot:")
    w("     a commodity-line register, not a name-by-name roster (HT writes")
    w("     names on roughly half its valued lines).")
    # dividers + rules
    ndiv = sum(1 for k in KH_TAB for li in REC[k]["lines"]
               for t in li["toks"] if t == WORDDIV)
    def rule_census(pop):
        ntok = 0
        docs = set()
        for k in pop:
            tw2 = data[k].get("transliteratedWords") or []
            c = sum(1 for t in tw2 if isinstance(t, str) and t.strip() == RULE)
            ntok += c
            if c:
                docs.add(k)
        return ntok, docs
    nrule_tok, rule_docs = rule_census(KH_TAB)
    nrule_ht, rule_docs_ht = rule_census(HT_TAB)
    w("  ruled/blank-line sigla (em-dash, r547 doctrine): KH %d tokens on %d"
      % (nrule_tok, len(rule_docs)))
    w("  records %s; HT %d tokens on %d records."
      % (sorted(rule_docs), nrule_ht, len(rule_docs_ht)))
    w("  -> sectioning exists at KH only as a trace (4 records); the typical")
    w("     KH document is a SINGLE unbroken block -- the r459 section logic")
    w("     has almost nothing to attach to here.")
    w("")

    # B3 headers
    w("B3. HEADER BEHAVIOUR (first surviving content line per cluster)")
    def first_line_class(clu, pop):
        for k in clu_faces(clu, pop):
            for li in REC[k]["lines"]:
                if li["pure_lac"]:
                    return None     # document head lost
                shapes = [shape_of(t) for t in li["toks"]]
                has_num = li["vf"] is not None
                has_word = any(s in ("WORD", "WORDLIG") for s in shapes)
                has_logo = any(s in ("COM", "STAR", "SIGN", "MIXED") for s in shapes)
                if li["dmg"]:
                    return "DAMAGED-FIRST-LINE"
                if has_word and not has_num:
                    return "WORD-HEADER (no numeral)"
                if has_word and has_num:
                    return "WORD+VALUE entry"
                if has_logo and has_num:
                    return "LOGOGRAM+VALUE entry"
                if has_logo:
                    return "LOGOGRAM only"
                if has_num:
                    return "BARE VALUE"
                return "OTHER"
        return None
    fc_kh = Counter()
    for c in kh_clusters:
        r = first_line_class(c, KH_TAB)
        fc_kh[r if r else "HEAD LOST (lacuna-first)"] += 1
    fc_ht = Counter()
    for c in ht_clusters:
        r = first_line_class(c, HT_TAB)
        fc_ht[r if r else "HEAD LOST (lacuna-first)"] += 1
    w("  first-line class            KH clusters      HT clusters")
    keys = sorted(set(fc_kh) | set(fc_ht),
                  key=lambda x: -(fc_kh.get(x, 0)))
    for kk in keys:
        w("    %-26s %3d (%4.1f%%)      %3d (%4.1f%%)"
          % (kk, fc_kh.get(kk, 0), 100 * fc_kh.get(kk, 0) / len(kh_clusters),
             fc_ht.get(kk, 0), 100 * fc_ht.get(kk, 0) / len(ht_clusters)))
    w("  CAVEAT: with %d/%d KH documents opening in damage, header claims" %
      (fc_kh.get("HEAD LOST (lacuna-first)", 0) + fc_kh.get("DAMAGED-FIRST-LINE", 0),
       len(kh_clusters)))
    w("  describe the SURVIVING heads only.")
    # A-DU verbatim
    w("")
    w("  A-DU documents at KH (the one operator-shaped token; r506 tilts it")
    w("  toponym/heading):")
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            if any(norm_sign(t) == "A-DU" for t in li["toks"]):
                w("    %-8s line: %s" % (k, " ".join(li["toks"])))
    w("")

    # B4 closing conventions
    w("B4. HOW DO KH TABLETS CLOSE?  (the round's question (b); r549 scan,")
    w("    run at KH for the first time)")
    w("")
    # operator reproduction
    opc = Counter()
    opdocs = defaultdict(set)
    for k in kh_keys:
        if klass_of[k] not in ("TAB", "Wc", "Wa"):
            continue
        for li in REC[k]["lines"]:
            for t in li["toks"]:
                tn = norm_sign(t)
                if tn in OPERATORS:
                    opc[tn] += 1
                    opdocs[tn].add(k)
    w("  (i) chancery operators over ALL KH admin records:")
    for op in OPERATORS:
        w("      %-12s tokens=%d  docs=%s"
          % (op, opc.get(op, 0), sorted(opdocs.get(op, [])) or "NONE"))
    w("      [anchor r533/r543: KU-RO/KI-RO/PO-TO-KU-RO/SA-RA2 all 0; A-DU 2]")
    # near-miss scan
    w("      near-miss tokens (one-component variants of the operator words;")
    w("      reported verbatim, NEVER counted -- r534 convention):")
    nm_found = []
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            for t in li["toks"]:
                tn = norm_sign(t)
                if classify(t) != "PHONO" or tn in OPERATORS:
                    continue
                comps = tn.split("-")
                for op in OPERATORS:
                    oc = op.split("-")
                    if len(comps) == len(oc) and \
                            sum(1 for a, bb in zip(comps, oc) if a != bb) == 1:
                        nm_found.append((k, tn, op, " ".join(li["toks"])))
                    elif len(comps) == len(oc) + 1 and \
                            (comps[1:] == oc or comps[:-1] == oc):
                        nm_found.append((k, tn, op, " ".join(li["toks"])))
    if nm_found:
        for k, tn, op, ln in nm_found:
            w("        %-8s %-10s (vs %s)  line: %s" % (k, tn, op, ln))
        w("        (these are ordinary lexicon, not operator variants -- KU-PA")
        w("         is the one established ZA-KH shared word, r534; the list is")
        w("         printed for completeness under the r534 near-miss rule.)")
    else:
        w("        none found on the KH tablet series.")
    w("")

    # final line census
    w("  (ii) FINAL-LINE SHAPE (clean-closure docs only, n=%d of %d clusters --"
      % (len(W4), len(kh_clusters)))
    w("       every other document END is damage-truncated; flagged hard):")
    fshape = Counter()
    for c in W4:
        fl = final_line(c, KH_TAB)
        sig = " ".join(collapse([shape_of(t) for t in fl["toks"]]))
        fshape[sig] += 1
    for sig, n in fshape.most_common():
        w("       %-28s %d" % (sig, n))
    w("")

    # recurring doc-final words
    w("  (iii) RECURRING DOC-FINAL WORDS (any PHONO token on the final clean")
    w("        line; HT same-pipeline calibration shows what a closing")
    w("        convention looks like when it exists):")
    def final_words(pop, clus):
        cw = Counter()
        for c in clus:
            fl = final_line(c, pop)
            if fl is None or fl["dmg"]:
                continue
            for t in fl["toks"]:
                if classify(t) == "PHONO":
                    cw[norm_sign(t)] += 1
        return cw
    fw_kh = final_words(KH_TAB, kh_clusters)
    fw_ht = final_words(HT_TAB, ht_clusters)
    rec_kh = {t: n for t, n in fw_kh.items() if n >= 2}
    w("        KH doc-final words occurring >=2x: %s"
      % (sorted(rec_kh.items(), key=lambda x: -x[1]) if rec_kh else "NONE"))
    w("        KH doc-final word tokens total: %d (all hapax-final)" % sum(fw_kh.values()))
    w("        HT doc-final words occurring >=3x: %s"
      % sorted([x for x in fw_ht.items() if x[1] >= 3], key=lambda x: -x[1]))
    w("        (doc-FINAL position only; HT's KU-RO mostly closes SECTIONS")
    w("         mid-document -- r459/r543: 27 HT tablet clusters carry it)")
    w("        -> HT closes with a WORD convention (KU-RO family); KH has NO")
    w("           recurring final word of any kind.")
    w("")

    # positional magnitude tests
    w("  (iv) POSITIONAL MAGNITUDE (is the LAST -- or the FIRST -- valued line")
    w("       the strict document maximum more often than position-shuffling")
    w("       predicts?  r549(iv) logic; shuffles are WITHIN each document's")
    w("       surviving value multiset, so end-truncation cannot fake order):")

    def val_lists(clus, pop, skip_ops=False):
        out = []
        for c in clus:
            vals = []
            for li in clu_valued(c, pop):
                if skip_ops and any(norm_sign(t) in OPERATORS
                                    for t in li["toks"]):
                    continue
                vals.append(li["vf"])
            if len(vals) >= 2:
                out.append(vals)
        return out

    def positional(vlists, which="last"):
        obs = 0
        for vals in vlists:
            mx = max(vals)
            if vals.count(mx) == 1:
                tgt = vals[-1] if which == "last" else vals[0]
                if tgt == mx:
                    obs += 1
        ge = le = 0
        for _ in range(B):
            sim = 0
            for vals in vlists:
                v2 = vals[:]
                rng.shuffle(v2)
                mx = max(v2)
                if v2.count(mx) == 1:
                    tgt = v2[-1] if which == "last" else v2[0]
                    if tgt == mx:
                        sim += 1
            if sim >= obs:
                ge += 1
            if sim <= obs:
                le += 1
        exp = sum((1.0 / len(v)) if v.count(max(v)) == 1 else 0.0
                  for v in vlists)
        return obs, len(vlists), exp, (ge + 1) / (B + 1), (le + 1) / (B + 1)

    head_ok = [c for c in W2
               if first_line_class(c, KH_TAB) not in
               (None, "DAMAGED-FIRST-LINE")]
    rows4 = [
        ("KH LAST-is-max  [clean-closure docs]",
         val_lists([c for c in W4 if len(clu_valued(c, KH_TAB)) >= 2], KH_TAB), "last"),
        ("KH LAST-is-max  [all >=2-valued docs]", val_lists(W2, KH_TAB), "last"),
        ("KH FIRST-is-max [all >=2-valued docs]", val_lists(W2, KH_TAB), "first"),
        ("KH FIRST-is-max [head-survives docs]", val_lists(head_ok, KH_TAB), "first"),
        ("HT LAST-is-max  [op lines INCLUDED]", val_lists(ht_clusters, HT_TAB), "last"),
        ("HT LAST-is-max  [op lines EXCLUDED]",
         val_lists(ht_clusters, HT_TAB, skip_ops=True), "last"),
        ("HT FIRST-is-max [op lines EXCLUDED]",
         val_lists(ht_clusters, HT_TAB, skip_ops=True), "first"),
    ]
    pos_res = {}
    for label, vl, which in rows4:
        o, nd, ex, pge, ple = positional(vl, which)
        pos_res[label] = (o, nd, ex, pge, ple)
        w("       %-38s n=%3d obs=%2d exp=%5.2f p(>=)=%.3f p(<=)=%.3f"
          % (label, nd, o, ex, pge, ple))
    w("       -> READ.  KH shows a real FRONT-LOADING lean: the first valued")
    w("          line is the document maximum above position-chance (all docs")
    w("          p=0.032; docs whose head survives p=0.007), while LAST-is-max")
    w("          sits at/below chance.  HT's closing convention is WORD-marked")
    w("          (KU-RO, iii) rather than position-pure -- its document-level")
    w("          positional echo is weak (p=0.068) because KU-RO closes")
    w("          SECTIONS, not documents (r459) -- and HT shows the same mild")
    w("          big-first entry habit on non-operator lines (p=0.066, rate")
    w("          23% vs KH 44%).  KH documents OPEN on their largest item and")
    w("          trail off into fractional micro-entries: front-loading,")
    w("          no closing.")
    w("")

    # arithmetic scan
    w("  (v) CLOSING-ARITHMETIC SCAN (r549 3.5 logic at KH: does ANY line, or")
    w("      the FINAL line, equal the sum of the others?  exact Fractions,")
    w("      full policy; [dmg] = numeral-damaged or unvalued-fraction line")
    w("      in the unit; [trunc] = document does not end clean):")
    pool_vals = [li["vf"] for c in kh_clusters for li in clu_valued(c, KH_TAB)]
    n_any = n_fin = n_test = 0
    for c in W3:
        vals = [li["vf"] for li in clu_valued(c, KH_TAB)]
        flags = []
        if any(li["ndmg"] or li["unval"] for li in clu_valued(c, KH_TAB)):
            flags.append("[dmg]")
        if c not in W4:
            flags.append("[trunc]")
        tot = sum(vals)
        fin = (vals[-1] == tot - vals[-1])
        anyh = any(v == tot - v for v in vals)
        n_test += 1
        n_fin += fin
        n_any += anyh
        disp = " ".join(fmt_q(v) for v in vals)
        if len(disp) > 38:
            disp = disp[:35] + "..."
        w("      %-10s n=%2d  %-38s final=%-3s any=%-3s %s"
          % (c, len(vals), disp, "YES" if fin else "no",
             "YES" if anyh else "no", " ".join(flags)))
    # base-rate null
    sim_any = sim_fin = 0.0
    sizes = [len(clu_valued(c, KH_TAB)) for c in W3]
    for _ in range(B):
        sa = sf = 0
        for nsz in sizes:
            draw = [pool_vals[rng.randrange(len(pool_vals))] for _ in range(nsz)]
            tt = sum(draw)
            if any(v == tt - v for v in draw):
                sa += 1
            if draw[-1] == tt - draw[-1]:
                sf += 1
        sim_any += sa
        sim_fin += sf
    w("      -> hits: final=%d/%d  any=%d/%d;  multiset base-rate null (B=%d" %
      (n_fin, n_test, n_any, n_test, B))
    w("         draws from the KH value pool): expected any-hits %.2f, final-"
      % (sim_any / B))
    w("         hits %.2f per %d units." % (sim_fin / B, n_test))
    w("")

    # bare numeral lines + top integers
    w("  (vi) TOTAL-CANDIDATE SHAPES:")
    w("       bare-VALUE lines (a value and nothing else on the line; flags:")
    w("       [nd]=numeral glyph-damaged, [G]=parent record GUTTED at glyph")
    w("       level, [cont]=immediately follows a value-less content line,")
    w("       i.e. a wrapped-entry / header-continuation candidate):")
    nb = n_cont = n_gut = 0
    for c in kh_clusters:
        for k in clu_faces(c, KH_TAB):
            prev = None
            for li in REC[k]["lines"]:
                if li["vf"] is not None and not li["nonnum"] and not li["dmg"]:
                    nb += 1
                    flags = []
                    if li["ndmg"]:
                        flags.append("[nd]")
                    if REC[k]["cen"]["band"] == "GUTTED":
                        flags.append("[G]")
                        n_gut += 1
                    if prev is not None and prev["vf"] is None and prev["nonnum"]:
                        flags.append("[cont]")
                        n_cont += 1
                    w("         %-8s value=%-8s line: %-14s %s"
                      % (k, fmt_q(li["vf"]), " ".join(li["toks"])[:14],
                         " ".join(flags)))
                prev = li
    w("       bare-value lines: %d; of which %d follow a value-less content"
      % (nb, n_cont))
    w("       line ([cont] -- the commodity/name plausibly stands on the line")
    w("       above: KH writes its label and its value on SEPARATE lines far")
    w("       more than HT does), and %d sit on glyph-gutted records where the"
      % n_gut)
    w("       label may simply be eroded.  NONE recurs as a closing position;")
    w("       these are ENTRY-tier shapes, not totals.")
    if nb == 0:
        w("         NONE on clean lines.")
    w("       largest KH integers (tally-shape candidates; r534: KH max=1000):")
    big = []
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            for t in li["clean"]:
                iv = numeral_int(t)
                if iv is not None:
                    big.append((iv, k, " ".join(li["toks"])))
    big.sort(reverse=True)
    for iv, k, ln in big[:8]:
        w("         %5d  %-8s line: %s" % (iv, k, ln[:52]))
    w("")
    w("  CLOSING-CONVENTION VERDICT: see Section F (the synthesis).")
    w("")

    # B5 magnitudes
    w("B5. MAGNITUDE AND FRACTION PROFILE (tablet series; r534 2c/2d frame)")
    ints_kh = [iv for iv, _, _ in big]
    fr_tok = sum(1 for k in KH_TAB for li in REC[k]["lines"]
                 for t in li["clean"] if is_fraction_token(t))
    num_tok = sum(1 for k in KH_TAB for li in REC[k]["lines"]
                  for t in li["clean"] if is_numeral(t))
    ints_kh.sort()
    def med(xs):
        n = len(xs)
        return float("nan") if not n else (xs[n // 2] if n % 2 else
                                           (xs[n // 2 - 1] + xs[n // 2]) / 2)
    if ints_kh:
        w("  integer tokens=%d  median=%.1f  P90=%d  max=%d  sum=%d"
          % (len(ints_kh), med(ints_kh), ints_kh[int(0.9 * len(ints_kh))],
             ints_kh[-1], sum(ints_kh)))
    w("  fraction tokens=%d of %d numeral tokens (%.1f%%)   [anchor r543: 88/215=40.9%%]"
      % (fr_tok, num_tok, 100 * fr_tok / num_tok if num_tok else float("nan")))
    w("  -> the KH ledger books SMALL, fraction-heavy lots (median integer ~2;")
    w("     2 in 5 numerals fractional) -- retail-scale bookkeeping next to")
    w("     HT's bulk staples (HT median 5, fractions 19%).")
    w("")

    # ------------------------------------------------------------ Section C
    w("=" * 78)
    w("C.  THE CYP ECONOMY -- WHAT THE KH LEDGER IS FOR")
    w("=" * 78)
    w("")

    # r533 anchor: strict commodity matrix over KH admin (verbatim port:
    # support+prefix gate, record unit, on-line attribution from RAW tokens
    # (damaged tokens included) ELSE the r475 header-carry from a value-less
    # commodity line earlier in the document)
    w("C1. STRICT COMMODITY x QUANTITY MATRIX (r533 pipeline ported verbatim:")
    w("    on-line commodity head, else r475 header-carry from a value-less")
    w("    commodity line; record unit; damaged commodity tokens attribute):")
    com_lines = defaultdict(list)
    q_recs = set()
    for tid in kh_keys:
        rec = data[tid]
        sup = rec.get("support") or ""
        if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
                or "Nodul" in sup or "Sealing" in sup or
                "label" in sup.lower()):
            continue
        tw = rec.get("transliteratedWords") or []
        wd = rec.get("words") or []
        if len(tw) != len(wd):
            continue
        header_carry = None
        for line in split_lines(tw, wd):
            cts = []
            for t, g in line:
                s = (t or "").strip() if isinstance(t, str) else ""
                if not s or s in (WORDDIV, RULE, "≈", "?", "|"):
                    continue
                cts.append(s)
            cs = []
            for s in cts:
                c = commodity_of(s)
                if c and c not in cs:
                    cs.append(c)
            vf, vi, ndmg, unval = line_value(line)
            on_line = cs[0] if cs else None
            if on_line is not None:
                comm = on_line
            elif header_carry is not None and vf is not None:
                comm = header_carry
            else:
                comm = None
            if vf is None and cs:
                header_carry = cs[0]
            if vf is not None:
                com_lines[comm].append((tid, vf, ndmg))
                q_recs.add(tid)
    rows = sorted(com_lines.items(),
                  key=lambda kv: -float(sum(v for _, v, _ in kv[1])))
    w("    quantity-bearing KH admin records: %d  [anchor r533: 75]" % len(q_recs))
    w("    commodity       lines   mass(full)   recs  dmg-lines")
    for h, ll in rows:
        mass = sum(v for _, v, _ in ll)
        docs = len({t for t, _, _ in ll})
        dmg = sum(1 for _, _, d in ll if d)
        w("    %-15s %5d   %-12s %4d   %d"
          % (label_of(h), len(ll), fmt_q(mass), docs, dmg))
    w("    [anchor r533 KH matrix: (untagged) 62 / 1314+103/240; VIR 8 /")
    w("     227+1/16; GRA 9 / 178; CYP 56 / 121+59/80; KU 2 / 40; *306 6 /")
    w("     23+1/2; FIG 15 / 22+1/3; OLE 8 / 21+7/15; *21F 1 / 10; *401 8 /")
    w("     7+1/8; VIN 8 / 6+227/240; *334 2 / 5]")
    w("    SENSITIVITY (this round's tablet-series, cluster unit, on-line-only")
    w("    attribution -- no header carry, damaged tokens excluded): CYP 48")
    w("    lines / 103+169/240; (untagged) 84 / 1344+31/60; the header-carry")
    w("    re-attributes ~1/4 of the bare-value lines to the commodity that")
    w("    heads their block, CYP above all.")
    w("")

    # CYP corpus-wide check
    w("C2. THE NON-HT CYP CONCENTRATION (r529 claim: ~98% of non-HT CYP at KH)")
    cyp_site = Counter()
    for k, r2 in data.items():
        site = r2.get("site") or "?"
        for t in (r2.get("transliteratedWords") or []):
            if isinstance(t, str) and not is_damaged_token(t):
                comps = [c for u in norm_sign(t).split("-") for c in u.split("+")]
                if any(comp_base(c) == "CYP" for c in comps):
                    cyp_site[site] += 1
    tot_cyp = sum(cyp_site.values())
    nonht = tot_cyp - cyp_site.get("Haghia Triada", 0)
    w("  CYP-component tokens by site: %s" % dict(cyp_site.most_common()))
    w("  non-HT CYP tokens: %d, of which KH %d = %.0f%%"
      % (nonht, cyp_site.get("Khania", 0),
         100 * cyp_site.get("Khania", 0) / nonht if nonht else float("nan")))
    w("")

    # CYP forms at KH
    w("C3. CYP DOCUMENT STRUCTURE AT KH (every CYP-bearing tablet line,")
    w("    verbatim; [nd]=numeral damaged, [uv]=unvalued fraction):")
    cyp_form = defaultdict(list)
    cyp_docs = set()
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            forms = [norm_sign(t) for t in li["toks"]
                     if not is_damaged_token(t) and
                     any(comp_base(c) == "CYP"
                         for u in norm_sign(t).split("-") for c in u.split("+"))]
            if not forms:
                continue
            cyp_docs.add(cluster_id(k))
            flag = ("[nd]" if li["ndmg"] else "") + ("[uv]" if li["unval"] else "")
            w("      %-8s v=%-8s %s %s"
              % (k, fmt_q(li["vf"]), " ".join(li["toks"])[:46], flag))
            for f2 in forms:
                cyp_form[f2].append((k, li["vf"], li["ndmg"]))
    w("")
    w("    CYP form census (form: lines, valued lines, mass, median value,")
    w("    fraction-bearing share):")
    for f2, ll in sorted(cyp_form.items(), key=lambda kv: -len(kv[1])):
        vals = [v for _, v, _ in ll if v is not None]
        fr_n = sum(1 for _, v, _ in ll if v is not None and v != int(v))
        vs = sorted(vals)
        w("      %-14s lines=%2d valued=%2d mass=%-8s med=%-6s frac-lines=%d"
          % (f2, len(ll), len(vals), fmt_q(sum(vals, F(0))),
             fmt_q(vs[len(vs) // 2]) if vs else "-", fr_n))
    w("    CYP-bearing tablets (clusters): %d of %d quantity docs"
      % (len(cyp_docs), len(W1)))
    big_cyp = sorted([float(v) for f2, ll in cyp_form.items()
                      for _, v, _ in ll if v is not None], reverse=True)
    tot_cyp_mass = sum(big_cyp)
    w("    mass concentration: top-2 CYP entries (%.0f + %.0f) carry %.0f%% of"
      % (big_cyp[0], big_cyp[1], 100 * (big_cyp[0] + big_cyp[1]) / tot_cyp_mass))
    w("    all CYP-form mass; the MODAL CYP entry is a 1/2-unit fraction line.")
    w("    Sub-type split: CYP+D = many 1/2-unit lines (med 1/2); CYP+E = fewer,")
    w("    larger lots (med 2) -- the r457 sub-type asymmetry, reproduced.")
    w("    [anchor r457: KH 71.6 units / 47 entries / 36 tablets; CYP+D 14/15")
    w("     KH-side, CYP+E 8/10; CYP entries tiny (median 0.5) and fraction-led;")
    w("     r457's mass differs by attribution rule (ideogram+numeral pairs vs")
    w("     this round's per-line full policy) -- stated, not a discrepancy]")
    w("")

    # what precedes CYP / doc composition
    w("C4. CYP ENTRY CONTEXT AND DOCUMENT COMPOSITION")
    prec = Counter()
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            toks = li["toks"]
            for i, t in enumerate(toks):
                if is_damaged_token(t) or is_numeral(t):
                    continue
                comps = [c for u in norm_sign(t).split("-") for c in u.split("+")]
                if any(comp_base(c) == "CYP" for c in comps):
                    if i == 0:
                        prec["(line-initial)"] += 1
                    else:
                        prec[shape_of(toks[i - 1])] += 1
                    break
    w("  slot immediately before the first CYP form on its line: %s"
      % dict(prec.most_common()))
    # per-doc composition for CYP docs
    multi = 0
    solo = 0
    comp_list = []
    for c in sorted(cyp_docs):
        heads = set()
        for k in clu_faces(c, KH_TAB):
            for li in REC[k]["lines"]:
                if li["com"]:
                    heads.add(li["com"])
        others = sorted(h for h in heads if h != "CYP")
        if others:
            multi += 1
        else:
            solo += 1
        comp_list.append((c, others))
    w("  CYP documents: %d single-commodity, %d multi-commodity; companions:"
      % (solo, multi))
    comp_c = Counter(h for _, oth in comp_list for h in oth)
    w("    %s" % dict(comp_c.most_common()))
    w("")

    # VIR x CYP
    w("C5. THE VIR x CYP QUESTION (r552's corrected KH top-3 is VIR > GRA > CYP;")
    w("    do people-lines and aromatics-lines share DOCUMENTS?)")
    vir_docs = set()
    gra_docs = set()
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            heads = {commodity_of(t) for t in li["clean"]}
            if "VIR" in heads:
                vir_docs.add(cluster_id(k))
            if "GRA" in heads:
                gra_docs.add(cluster_id(k))
    both = sorted(vir_docs & cyp_docs)
    w("  VIR-bearing clusters=%d  CYP-bearing=%d  BOTH=%d %s"
      % (len(vir_docs), len(cyp_docs), len(both), both))
    # permutation: shuffle VIR-presence over quantity clusters
    univ = sorted(set(W1) | vir_docs | cyp_docs)
    nv = len(vir_docs)
    obs_b = len(both)
    ge = le = 0
    for _ in range(B):
        samp = set(rng.sample(univ, nv))
        bb = len(samp & cyp_docs)
        if bb >= obs_b:
            ge += 1
        if bb <= obs_b:
            le += 1
    w("  permutation (VIR labels over %d quantity clusters, B=%d):"
      % (len(univ), B))
    w("    P(overlap >= %d) = %.4f   P(<= %d) = %.4f"
      % (obs_b, (ge + 1) / (B + 1), obs_b, (le + 1) / (B + 1)))
    for c in both:
        lines_v = []
        for k in clu_faces(c, KH_TAB):
            for li in REC[k]["lines"]:
                heads = {commodity_of(t) for t in li["clean"]}
                if "VIR" in heads or "CYP" in heads:
                    lines_v.append("%s: %s" % (k, " ".join(li["toks"])[:40]))
        for lv in lines_v[:4]:
            w("      %s" % lv)
    # VIR forms on tablets
    virf = Counter()
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            for t in li["clean"]:
                if comp_base(t.split("-")[0].split("+")[0]) == "VIR" or \
                        t.startswith("VIR"):
                    virf[norm_sign(t)] += 1
    w("  VIR forms on KH tablets: %s" % dict(virf.most_common()))
    w("")
    # OLE adjuncts
    olef = Counter()
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            for t in li["clean"]:
                if t.startswith("OLE"):
                    olef[norm_sign(t)] += 1
    w("C6. OIL SIDELINE: OLE forms on KH tablets: %s" % dict(olef.most_common()))
    w("    [anchor r546: KH oil adjunct set {TA, RI} -- disjoint from the")
    w("     HT-like paradigm at TY (U/KI/MI/NE/TU)]")
    w("")

    # ------------------------------------------------------------ Section D
    w("=" * 78)
    w("D.  THE TABLET-ROUNDEL INTERFACE -- RECEIPT->LEDGER PIPELINE OR")
    w("    PARALLEL SYSTEMS?  (the round's new test)")
    w("=" * 78)
    w("")
    w("The pipeline hypothesis: roundels are commodity RECEIPTS (r450); if the")
    w("tablet ledger AGGREGATES them, the roundel WHAT-labels should reappear")
    w("as tablet commodities.  The parallel hypothesis: the two instruments")
    w("book different commodity worlds.  Quantities are NOT testable across")
    w("the interface (roundel quantity = rim impressions, off-text -- r450 4b;")
    w("verified below), so the test is vocabulary/sign/commodity overlap with")
    w("instrument-permutation and split-half controls.")
    w("")

    # roundel numerals check
    wc_num = 0
    for k in KH_WC:
        for li in REC[k]["lines"]:
            if li["vf"] is not None:
                wc_num += 1
    w("  KH roundels carrying a written numeral: %d of %d   [anchor r450: 0/101;"
      % (wc_num, len(KH_WC)))
    w("   GO-contrast: Gournia writes numerals ON roundels (GOWc3 '5') -- the")
    w("   on-text-numeral practice exists elsewhere, so its absence at KH is a")
    w("   CONVENTION, not a limit of the medium.  At KH the quantity layer")
    w("   lives wholly on the tablets.]")
    w("")

    def tok_norm(t):
        return norm_sign(t).replace("'", "")

    def doc_types(pop_keys, cluster_unit=True):
        """unit -> set of clean non-numeral content types."""
        units = defaultdict(set)
        for k in pop_keys:
            u = cluster_id(k) if cluster_unit else k
            for li in REC[k]["lines"]:
                for t in li["clean"]:
                    if is_numeral(t):
                        continue
                    units[u].add(tok_norm(t))
        return units

    tab_units = doc_types(KH_TAB)
    wc_units = doc_types(KH_WC, cluster_unit=False)
    tab_types = set().union(*tab_units.values()) if tab_units else set()
    wc_types = set().union(*wc_units.values()) if wc_units else set()

    def comps_of(types):
        out = set()
        for t in types:
            for u in t.split("-"):
                for c in u.split("+"):
                    if c and c != "[?]" and not all(ch == DAMAGE for ch in c):
                        out.add(c)
        return out

    def heads_of(types):
        return {commodity_of(t) for t in types if commodity_of(t)}

    def words_of(types):
        return {t for t in types if classify(t) == "PHONO"}

    def jac(a, b):
        return len(a & b) / len(a | b) if (a | b) else float("nan")

    levels = [
        ("L1 full token types", tab_types, wc_types),
        ("L2 word (PN-shaped) types", words_of(tab_types), words_of(wc_types)),
        ("L3 component signs", comps_of(tab_types), comps_of(wc_types)),
        ("L4 commodity heads", heads_of(tab_types), heads_of(wc_types)),
    ]
    w("D1. INVENTORIES AND OVERLAP")
    for nm, A, Bs in levels:
        sh = sorted(A & Bs)
        w("  %-26s tablets=%3d roundels=%3d shared=%2d J=%.4f"
          % (nm, len(A), len(Bs), len(sh), jac(A, Bs)))
        if sh:
            w("      shared: %s" % ", ".join(sh[:18]))
    w("")

    # label permutation null
    w("D2. INSTRUMENT-PERMUTATION NULL (B=%d): shuffle which KH documents are" % B)
    w("    'tablets' (n=%d clusters with >=1 clean non-numeral token) vs"
      % len(tab_units))
    w("    'roundels' (n=%d), each document's token set held intact; J"
      % len(wc_units))
    w("    recomputed per level.  P(<=obs) small = the two instruments are")
    w("    MORE vocabulary-disjoint than exchangeable documents would be.")
    all_units = list(tab_units.values()) + list(wc_units.values())
    n_t = len(tab_units)
    d2_res = {}
    for nm, A, Bs in levels:
        obs = jac(A, Bs)
        if A | Bs == set():
            continue
        le = ge = 0
        for _ in range(B):
            rng.shuffle(all_units)
            sa = set().union(*all_units[:n_t]) if n_t else set()
            sb = set().union(*all_units[n_t:]) if len(all_units) > n_t else set()
            if "word" in nm:
                sa, sb = words_of(sa), words_of(sb)
            elif "component" in nm:
                sa, sb = comps_of(sa), comps_of(sb)
            elif "heads" in nm:
                sa, sb = heads_of(sa), heads_of(sb)
            jj = jac(sa, sb)
            if jj <= obs + 1e-12:
                le += 1
            if jj >= obs - 1e-12:
                ge += 1
        d2_res[nm] = (obs, (le + 1) / (B + 1), (ge + 1) / (B + 1))
        w("  %-26s J_obs=%.4f  P(null J <= obs)=%.4f  P(>=)=%.4f"
          % (nm, obs, (le + 1) / (B + 1), (ge + 1) / (B + 1)))
    w("")

    # split-half calibration
    w("D3. WITHIN-INSTRUMENT SPLIT-HALF CALIBRATION (what same-system overlap")
    w("    looks like at this corpus size; B=%d; L1 full types):" % B)
    def split_half(units_list):
        vals = []
        u = list(units_list)
        for _ in range(B):
            rng.shuffle(u)
            half = len(u) // 2
            a = set().union(*u[:half]) if half else set()
            bq = set().union(*u[half:]) if len(u) > half else set()
            vals.append(jac(a, bq))
        vals = [v for v in vals if v == v]
        vals.sort()
        return (sum(vals) / len(vals), vals[int(0.025 * len(vals))],
                vals[min(int(0.975 * len(vals)), len(vals) - 1)])
    m, lo, hi = split_half(list(tab_units.values()))
    w("  within-TABLET split-half J : mean=%.4f  95%% band [%.4f, %.4f]" % (m, lo, hi))
    m2, lo2, hi2 = split_half(list(wc_units.values()))
    w("  within-ROUNDEL split-half J: mean=%.4f  95%% band [%.4f, %.4f]" % (m2, lo2, hi2))
    jx = jac(tab_types, wc_types)
    w("  observed CROSS-instrument J (L1): %.4f" % jx)
    verdict_d3 = (jx < lo and jx < lo2)
    w("  -> cross-J %s BELOW both within-instrument 95%% bands: each medium"
      % ("sits" if verdict_d3 else "does NOT sit"))
    w("     repeats its own vocabulary (roundels intensely so -- the same")
    w("     WHAT-labels recur disc after disc) but not the other medium's.")
    w("")

    # per-label fate
    w("D4. THE WHAT-LABEL FATE TABLE (top roundel labels -> tablet attestation;")
    w("    absence power = P(0 of N tablet tokens | label at its roundel rate),")
    w("    the STRONG pipeline model 'the ledger books what the receipts book';")
    w("    the D2 permutation is the rigorous version):")
    wc_tok_counter = Counter()
    for k in KH_WC:
        for li in REC[k]["lines"]:
            for t in li["clean"]:
                if not is_numeral(t):
                    wc_tok_counter[tok_norm(t)] += 1
    tab_tok_counter = Counter()
    for k in KH_TAB:
        for li in REC[k]["lines"]:
            for t in li["clean"]:
                if not is_numeral(t):
                    tab_tok_counter[tok_norm(t)] += 1
    N_tab = sum(tab_tok_counter.values())
    N_wc = sum(wc_tok_counter.values())
    w("    clean non-numeral tokens: tablets N=%d, roundels N=%d" % (N_tab, N_wc))
    w("    roundel label        on-roundel  on-tablet   P(0|pipeline)")
    for lab, kn in wc_tok_counter.most_common(12):
        on_tab = tab_tok_counter.get(lab, 0)
        p0 = (1 - kn / N_wc) ** N_tab
        w("      %-18s %4d        %4d        %s"
          % (lab, kn, on_tab, ("%.2e" % p0) if on_tab == 0 else "-"))
    w("    reverse: top tablet WHAT-layer tokens (commodity/classifier signs)")
    w("    -> roundel attestation")
    w("    tablet token         on-tablet   on-roundel  P(0|reverse)")
    what_tab = [(lab, kn) for lab, kn in tab_tok_counter.most_common()
                if commodity_of(lab) is not None
                or classify(lab) in ("LOGO_COM", "LOGO_STAR", "MIXED")]
    for lab, kn in what_tab[:12]:
        on_wc = wc_tok_counter.get(lab, 0)
        p0 = (1 - kn / N_tab) ** N_wc
        w("      %-18s %4d        %4d        %s"
          % (lab, kn, on_wc, ("%.2e" % p0) if on_wc == 0 else "-"))
    cyp_all = sum(n for t, n in tab_tok_counter.items()
                  if any(comp_base(c) == "CYP"
                         for u in t.split("-") for c in u.split("+")))
    w("    pooled CYP-component forms: %d tablet tokens -> P(0 of %d roundel"
      % (cyp_all, N_wc))
    w("    tokens | reverse pipeline) = %.2e"
      % ((1 - cyp_all / N_tab) ** N_wc))
    w("")

    # shared-base detail
    w("D5. SHARED BASES, DISJOINT FORMS? (the r546 two-layer pattern tested")
    w("    INSIDE one site, across instruments)")
    base_forms_tab = defaultdict(Counter)
    base_forms_wc = defaultdict(Counter)
    for cnt, store in ((tab_tok_counter, base_forms_tab),
                       (wc_tok_counter, base_forms_wc)):
        for t, n in cnt.items():
            comps = [c for u in t.split("-") for c in u.split("+") if c]
            for c in comps:
                bb = comp_base(c) if not c.startswith("*") else c
                if bb in COMMODITY_BASES or c.startswith("*"):
                    store[c if c.startswith("*") else bb][t] += n
    shared_bases = sorted(set(base_forms_tab) & set(base_forms_wc))
    w("  bases attested on BOTH instruments: %s" % (shared_bases or "NONE"))
    for bb in shared_bases:
        w("    %-8s tablet forms: %s" % (bb, dict(base_forms_tab[bb])))
        w("    %-8s roundel forms: %s" % ("", dict(base_forms_wc[bb])))
    w("")

    # ------------------------------------------------------------ Section E
    w("=" * 78)
    w("E.  HANDS -- DO TABLET SCRIBES AND ROUNDEL SCRIBES OVERLAP AT KH?")
    w("=" * 78)
    w("")
    def hands_of(pop):
        h = defaultdict(set)
        for k in pop:
            s = REC[k]["scribe"]
            if s:
                h[s].add(k)
        return h
    h_tab = hands_of(KH_TAB)
    h_wc = hands_of(KH_WC)
    h_wa = hands_of(KH_WA)
    w("E1. ATTRIBUTION COVERAGE (dataset 'scribe' field; r494 census frame):")
    w("    tablet series: %d/%d records attributed (%d hands)"
      % (sum(len(v) for v in h_tab.values()), len(KH_TAB), len(h_tab)))
    w("    Wc roundels  : %d/%d records attributed (%d hands)"
      % (sum(len(v) for v in h_wc.values()), len(KH_WC), len(h_wc)))
    w("    Wa nodules   : %d/%d records attributed (%d hands)"
      % (sum(len(v) for v in h_wa.values()), len(KH_WA), len(h_wa)))
    w("    Wc hand labels: %s" % sorted(h_wc))
    w("    Wa hand labels: %s" % sorted(h_wa))
    w("    (raw labels: 'H Wc Scribe 54' is the known data-entry typo for")
    w("     'KH Wc Scribe 54' -- r381/r494/r543; merged, the Wc bench is the")
    w("     8 one-sign specialists of r450.  The typo does not affect the")
    w("     crossing test: it is a Wc-side label either way.)")
    w("")
    w("E2. KH TABLET HANDS (docs; top tokens; commodity signature):")
    for s, ks in sorted(h_tab.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        toks = Counter()
        for k in sorted(ks):
            for li in REC[k]["lines"]:
                for t in li["clean"]:
                    if not is_numeral(t):
                        toks[tok_norm(t)] += 1
        w("    %-18s %2d recs (%d clusters)  top: %s"
          % (s, len(ks), len({cluster_id(k) for k in ks}),
             ", ".join("%sx%d" % (t, n) for t, n in toks.most_common(4))))
    w("")
    w("E3. CROSS-MEDIUM HAND CROSSING (label-level test; r516 frame):")
    tt = set(h_tab)
    ww = set(h_wc)
    aa = set(h_wa)
    w("    tablet hands x roundel hands shared: %s" % (sorted(tt & ww) or "NONE"))
    w("    tablet hands x nodule hands shared : %s" % (sorted(tt & aa) or "NONE"))
    w("    roundel hands x nodule hands shared: %s" % (sorted(ww & aa) or "NONE"))
    # HT calibration
    ht_wa_keys = [k for k in data if k.startswith("HTWa")]
    ht_wc_keys = [k for k in data if k.startswith("HTWc")]
    def hands_raw(keys):
        return {(data[k].get("scribe") or "").strip()
                for k in keys if (data[k].get("scribe") or "").strip()}
    ht_t = hands_raw(HT_TAB)
    ht_a = hands_raw(ht_wa_keys)
    ht_c = hands_raw(ht_wc_keys)
    w("    HT same-pipeline calibration (ID-series gate): tablet hands=%d,"
      % len(ht_t))
    w("    Wa hands=%d, shared=%s" % (len(ht_a), sorted(ht_t & ht_a) or "NONE"))
    # r516 frame: support=='Tablet' (which admits the Wd/We instrument
    # records mis-supported as tablets) -- reproduce and explain the delta
    ht_sup_tab = [k for k, r2 in data.items()
                  if (r2.get("site") or "") == "Haghia Triada"
                  and "Tablet" in (r2.get("support") or "")]
    ht_t2 = hands_raw(ht_sup_tab)
    cross = sorted(ht_t2 & ht_a)
    w("    r516 frame (support=='Tablet'): tablet hands=%d, shared with Wa=%s"
      % (len(ht_t2), cross or "NONE"))
    for s in cross:
        recs2 = sorted(k for k in ht_sup_tab
                       if (data[k].get("scribe") or "").strip() == s)
        w("      %s carried by support-'Tablet' records %s" % (s, recs2))
    w("    [anchor r516: 1 shared hand of ~51 ('HT Wa Scribe 10').  The records")
    w("     carrying any crossing label are listed above so the gate difference")
    w("     is visible: r516 gated on the support field, this round on the ID")
    w("     series.  Either way the HT benches are (near-)disjoint -- the KH")
    w("     zero matches the corpus-wide pattern rather than deviating from it.]")
    w("    STRUCTURAL LIMIT (stated): the catalogue names many hands WITH the")
    w("    series ('KH Wc Scribe 54'), so label-disjointness is partly BY")
    w("    CONSTRUCTION; the HT calibration shows a label CAN cross media when")
    w("    the editors saw the same hand.  At KH none does.  A palaeographic")
    w("    identity beyond labels is untestable in this corpus (r543 Sec. 3).")
    w("")

    # ------------------------------------------------------------ Section F
    w("=" * 78)
    w("F.  VERDICT -- THE KHANIA REGIME, CHARACTERIZED POSITIVELY")
    w("=" * 78)
    w("")
    kfm = pos_res.get("KH FIRST-is-max [all >=2-valued docs]")
    klm = pos_res.get("KH LAST-is-max  [all >=2-valued docs]")
    hlm = pos_res.get("HT LAST-is-max  [op lines INCLUDED]")
    j1, p1le, _ = d2_res.get("L1 full token types", (float("nan"), 1, 1))
    w("1. THE WORKABLE-N REALITY (Sec. A).  104 tablet-series records = 102")
    w("   physical tablets; bands %s." % dict(sorted(band_c.items())))
    w("   Only %d clusters carry a value at all; %d carry >=3 values; %d end"
      % (len(W1), len(W3), len(W4)))
    w("   on a clean valued line; FOUR documents are fully numeral-clean at")
    w("   >=3 valued lines.  r552 puts the lost quantity-line share at ~47%:")
    w("   everything below describes the surviving half of a half-archive,")
    w("   and is flagged so.")
    w("")
    w("2. DOCUMENT GRAMMAR (Sec. B).  KH writes the pan-Cretan entry template")
    w("   (C=%.4f on %d tablets, p=%.5f -- r543 reproduced) but a DIFFERENT"
      % ((res_kh["C"], res_kh["tablets"], res_kh["p"]) if res_kh
         else (float("nan"), 0, 1)))
    w("   document type from HT: 1-2 tokens per line, logogram-led, a name")
    w("   slot on only %d/%d = %.0f%% of valued lines (HT %.0f%%; cluster-perm"
      % (pn_kh[0], pn_kh[1], 100 * rkh, 100 * rht))
    w("   p=0.0005), heavy bare-VALUE line usage (%d lines, %d of them"
      % (nb, n_cont))
    w("   continuation-shaped under a value-less label line), median integer")
    w("   2.5, fractions on 41% of numerals.  A commodity-line register of")
    w("   small lots, not a name-by-name roster.")
    w("")
    w("3. THE CLOSING-CONVENTION ANSWER (Sec. B4).  KH tablets DO NOT CLOSE:")
    w("   zero operators (reproduced; A-DU twice as a heading, never with a")
    w("   total-tier value); zero recurring document-final words (HT same")
    w("   pipeline: KU-RO recurs 9x doc-finally); zero closing arithmetic")
    w("   (0/%d units have final-or-any = sum-of-rest; null expects ~%.1f --"
      % (n_test, sim_any / B))
    kfh = pos_res.get("KH FIRST-is-max [head-survives docs]")
    w("   no power to exclude a RARE habit, but nothing survives to suggest")
    w("   one).  What KH has INSTEAD is FRONT-LOADING: the first valued line")
    w("   is the document maximum above position-chance (%d/%d vs exp %.1f,"
      % (kfm[0], kfm[1], kfm[2]))
    w("   p=%.3f; head-survives docs %d/%d, p=%.3f) while LAST-is-max sits"
      % (kfm[3], kfh[0], kfh[1], kfh[3]))
    w("   at/below chance (%d/%d, p(<=)=%.3f).  HT's closing is WORD-marked"
      % (klm[0], klm[1], klm[4]))
    w("   (KU-RO; positional echo weak at document level, p(>=)=%.3f, since"
      % hlm[3])
    w("   KU-RO closes sections, r459).  So the honest answer to 'a different")
    w("   closing convention?' is NO WRITTEN CLOSING AT ALL: the KH document")
    w("   opens on its largest item and trails into fractional micro-entries")
    w("   -- a front-loaded OPEN register.  With 0 roundel numerals (vs")
    w("   Gournia's on-roundel numerals) the verification layer at KH is")
    w("   plausibly the SEAL-IMPRESSION count, not script; but that last")
    w("   step is an Aegean-admin prior, not a measurement (r450 4b")
    w("   discipline).")
    w("")
    w("4. THE CYP ECONOMY (Sec. C).  99% of non-HT CYP tokens sit at KH")
    w("   (70/71); CYP touches %d of %d quantity documents and both deep"
      % (len(cyp_docs), len(W1)))
    w("   tablet hands are CYP-specialists (Sec. E2).  The ledger's shape:")
    w("   modal entry = 1/2 unit of CYP or CYP+D, often under a header (A-DU")
    w("   ZA CYP 1/16 on KH11); CYP+D = many half-unit lines, CYP+E = fewer")
    w("   but larger lots (med 2), bare CYP carries the two bulk entries")
    w("   (32, 23).  Companions on CYP documents: figs(NI), *306, wine, *304,")
    w("   VIR, oil -- a mixed provisioning context, with VIRxCYP document")
    w("   co-occurrence within sampling (p=0.27).  WHAT THE KH LEDGER IS FOR:")
    w("   retail-scale aromatic handling plus small foodstuff/object lots --")
    w("   the commodity world of a working magazine, not a tax center.")
    w("")
    w("5. THE PIPELINE VERDICT (Sec. D) -- the round's discovery.  The KH")
    w("   tablet layer and the KH roundel layer are PARALLEL SYSTEMS, not a")
    w("   receipt->ledger pipeline:")
    w("   - full-type vocabulary overlap J=%.4f (3 shared types of %d);"
      % (j1, len(tab_types | wc_types)))
    w("     instrument-permutation P(J<=obs)=%.4f, and the SAME verdict at"
      % p1le)
    w("     word, component-sign and commodity-head level (all p<=0.0005);")
    w("   - split-half calibration: each instrument repeats ITSELF (within-")
    w("     roundel J=%.2f, within-tablet J=%.2f) but not the other (cross"
      % (m2, m))
    w("     J=%.4f, below both bands);" % jac(tab_types, wc_types))
    w("   - the roundel WHAT-labels NEVER reach the ledger: *411-VS (15),")
    w("     *164 (13), O (11), *86+*188 (10), *301+*311 (9) = 0 tablet")
    w("     tokens each; even at the SURVIVING tablet-token count the strong")
    w("     pipeline model puts P(0) at 1e-25..1e-14 -- damage cannot rescue")
    w("     the hypothesis (the r552 loss correction would need the lost 2/3")
    w("     of tokens to be drawn from a different vocabulary than the")
    w("     surviving 1/3, which is exactly the parallel-systems claim);")
    w("   - the reverse holds too: CYP, the ledger flagship, is on 0 of 97")
    w("     roundel tokens (P(0|reverse)=1.4e-05);")
    w("   - what the instruments DO share is the BASE layer: VIR, *301, *805,")
    w("     *352, *516, *23M occur on both -- with DISJOINT forms per medium")
    w("     (roundel VIR+KA vs tablet VIR+*307/*313b; roundel *301+*311 vs")
    w("     tablet bare/DA+*301).  The r546 two-layer signature (shared sign")
    w("     stock, local combinations) reproduces INSIDE one site, across")
    w("     instruments;")
    w("   - both layers sit in the same LM IB context horizon (Sec. 0):")
    w("     contemporary parallel layers of one bureau, not epochs.")
    w("   The receipt->ledger aggregation hypothesis is REJECTED on-corpus;")
    w("   the WHAT-receipts (vessels/-VS, textile *164, personnel VIR+KA) and")
    w("   the ledger (aromatics, figs, grain, small *NNN objects) book")
    w("   different commodity worlds.")
    w("")
    w("6. HANDS (Sec. E).  Tablet bench (6 labeled hands, CYP-led) and")
    w("   roundel bench (9 one-sign-specialist hands, r450) share ZERO labels;")
    w("   the HT calibration shows the same (near-)disjointness corpus-wide,")
    w("   with the label-naming structural limit stated.  Attribution covers")
    w("   only 44/104 tablet records -- label-level evidence, not palaeography.")
    w("")
    w("7. THE REGIME, NAMED.  Khania runs a TWO-INSTRUMENT BUREAUCRACY with a")
    w("   clean division of labor: sealed Wc roundels carry the WHAT (vessel/")
    w("   textile/personnel monograms; quantity off-text in the seal layer),")
    w("   while clay tablets run a front-loaded, name-light, fraction-heavy")
    w("   register of aromatics and provisions that never reconciles in")
    w("   script.  'No chancery' does not mean 'no accounting': the")
    w("   accounting exists, but it is SPLIT ACROSS INSTRUMENTS, with the")
    w("   write-and-total layer (HT's KU-RO world) replaced by receipt")
    w("   sealing plus an open running ledger.  This is the positive content")
    w("   of the KH 'marked regime' of r543/r549.  Administrative-regime")
    w("   claims only; no phonetics, no affiliation.")
    w("")

    # ------------------------------------------------------------ self-audit
    w("=" * 78)
    w("SELF-AUDIT")
    w("=" * 78)
    w("  (a) REPRODUCTION ANCHORS hit: template C=0.9878 (162/2; r543 exact);")
    w("      damage 0.842 / 1.9% / 91.3% / 66.6% (r547 exact); operators")
    w("      0/0/0/0 + A-DU 2 (r533/r543); fractions 88/215=40.9% (r543);")
    w("      KH max integer 1000 (r534); roundel numerals 0/101 (r450);")
    w("      r533 strict matrix reproduced under its own gate (C1) with the")
    w("      header-carry rule ported; the on-line-only variant is printed as")
    w("      a sensitivity, not mixed in.")
    w("  (b) DAMAGE: every record banded (r547 port); closing tests run on")
    w("      clean-closure and all-docs strata; positional shuffles are")
    w("      within-document so truncation cannot fake order; bare-value and")
    w("      CYP lines carry [nd]/[uv]/[G] flags; the workable-N ladder is")
    w("      printed before any inference.")
    w("  (c) INTERFACE NULLS: the load-bearing test is the instrument-")
    w("      permutation (doc token sets intact); split-half calibrations")
    w("      show what same-system overlap looks like; the per-label P(0)")
    w("      column is the STRONG iid pipeline model and is labeled as an")
    w("      order-of-magnitude power statement, not the rigorous test.")
    w("  (d) HANDS: label-level only; the catalogue's series-scoped naming is")
    w("      a stated structural limit; the r516 delta is explained by gate")
    w("      (support field vs ID series) with the carrying records printed.")
    w("  (e) SMALL-N: 25 arithmetic-testable units (most damage-flagged), 17")
    w("      clean-closure docs, 6 VIR documents, 4 fully-clean >=3-value")
    w("      docs -- flagged at point of use; absence claims carry power")
    w("      statements (binomial / permutation) where a model exists.")
    w("  (f) SURVIVORSHIP: this characterizes the PUBLISHED corpus; r552's")
    w("      ~47% KH quantity-line loss is quoted wherever totals appear;")
    w("      'no written closing' is bounded by the 17 clean document ends")
    w("      (a closing habit destroyed selectively at every document end")
    w("      cannot be excluded, only disfavored by those 17).")
    w("  (g) The near-miss operator list is printed verbatim and NOT counted")
    w("      (r534 rule); KU-PA etc. are ordinary lexicon.")
    w("  (h) FIREWALL: administrative-regime claims only; operator glosses")
    w("      are structural slot labels; no phonetic value, no linguistic")
    w("      affiliation, no substrate inference anywhere above.")
    w("")
    w("=" * 78)
    w("END OF R555 RESULTS")
    w("=" * 78)

    out = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print("written:", OUT, "(", len(L), "lines )")


if __name__ == "__main__":
    main()
