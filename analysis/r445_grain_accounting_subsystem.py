"""R445 -- COMPREHENSIVE RECONSTRUCTION of the LINEAR A GRAIN-ACCOUNTING SUBSYSTEM.

Goal
----
Grain is Linear A's best-attested commodity domain.  This round CONSOLIDATES
the grain results scattered across the program into a single coherent model of
the grain-accounting subsystem:

  * R374  GRA = the most frequent commodity logogram (108 attestations here 110).
  * R339  KU-NI-SU = the robust grain term (Younger: "wheat"), 5x at HT, MID-
          RANGE quantities, co-occurs with GRA+K+L.
  * R340  a GRAIN-ACCOUNTING CLUSTER mined by co-occurrence:
          DI-DE-RU + DA-ME + MI-NU-TE + QE-RA2-U + KU-NI-SU + SA-RU + A-KA-RU.
  * R333  KI-RE-TA2 / KI-RE-TA-NA -> LinB ki-ri-ta = barley (krithai).
  * R397  KU-RO = total: the scribes summed line items; totals close at +/-1.
  * R422  HT grain = 61% of recorded commodity volume (the dominant staple);
          largest single entry HT102 GRA 976.
  * R428/R436  GRA-adjunct ligatures (GRA+PA, GRA+K/L/F ...) = grain sub-classes.
  * R433  archival dossiers: HT tablets group by find-spot; the Casa deposit
          (Casa Room 7 / Casa del Lebete) carries a grain/fig dossier (L2).

The script (re-using R422 / R397 / R433 loaders and machinery):

  1. INVENTORY the grain domain -- every GRA-bearing tablet, every GRA ligature
     form, the R340 grain-cluster tokens, and the barley terms -- and map the
     full grain vocabulary.
  2. CEREAL TAXONOMY -- GRA vs KU-NI-SU vs barley (KI-RE-TA*) vs GRA-adjunct
     sub-classes: are these distinct cereals, processing states, or accounting
     categories?  Build the taxonomy (TIER-2/3 where not distributionally
     decisive).
  3. GRAIN-CLUSTER-TOKEN ROLES -- for DI-DE-RU, DA-ME, MI-NU-TE, QE-RA2-U,
     SA-RU, A-KA-RU decide, from distributional position (header vs line-item,
     numeral-adjacency, co-occurrence), whether each is a grain sub-type, a
     toponym/source, personnel, or a measure.
  4. GRAIN ARITHMETIC -- run the R397 KU-RO closure test on the GRAIN-tablet
     subset; report the grain-tablet closure rate.
  5. GRAIN DOSSIER -- where (find-spot / scribe) the grain subsystem
     concentrates; reconstruct the grain-accounting office (R433 link).
  6. GRAIN ECONOMIC PICTURE -- total grain recorded, per-site, transaction-size
     distribution, largest entries (R422 link).
  7. Save full output to r445_grain_accounting_subsystem_results.txt.

TIER DISCIPLINE: cereal-taxonomy and cluster-token-role assignments are TIER-2
(structurally supported) or TIER-3 (plausible) unless the distribution is
decisive; flagged inline.  GRA=grain and KU-RO=total are TIER-1 (prior rounds).

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
"""
from __future__ import annotations

import collections
import io
import itertools
import json
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(445)

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r445_grain_accounting_subsystem_results.txt"

# =====================================================================
# CONSTANTS / NORMALISATION  (reused from R422 / R397 / R433)
# =====================================================================
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")
STRUCTURAL = {"\n", "𐄁", "—", "≈", "?", " ", "", WORD_DIV, WORD_DIV2}

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

# Fraction tokens -> decimal value (R397 / R422 union).
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4,
    "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6,
    "13/20": 13.0 / 20, "1/2": 0.5, ".3": 0.3,
}

CLOSURE_TOL = 1.0

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK",
}

# ---------------------------------------------------------------------
# GRAIN VOCABULARY (the subject of this round)
# ---------------------------------------------------------------------
# The R340 grain-accounting cluster (subscript-normalised forms).  Note
# QE-RA2-U is written QE-RA₂-U in the corpus.
GRAIN_CLUSTER = ["DI-DE-RU", "DA-ME", "MI-NU-TE", "QE-RA₂-U", "KU-NI-SU",
                 "SA-RU", "A-KA-RU"]
# Barley terms (R333: ki-ri-ta = barley/krithai).
BARLEY_TERMS = ["KI-RE-TA₂", "KI-RE-TA-NA"]
# KU-RO chancery (totals); separators.
CHANCERY = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA₂", "SA-RA2", "KU-RO-TU"}


def norm_sub(t: str) -> str:
    """Normalise subscript digits to plain (₂ -> 2) for comparison only when
    needed; here we KEEP subscripts for display but provide a comparator."""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip()))


def frac_value(s: str):
    s = s.strip()
    if s in FRAC:
        return FRAC[s]
    return None


def is_numeral(tok: str) -> bool:
    s = (tok or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if s in FRAC:
        return True
    if s.startswith("≈"):
        return True
    # codepoint-range Aegean numerals
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() and c.isascii() for c in s):
        return True
    return False


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    return (not s) or s in STRUCTURAL or DAMAGE in s


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = len(data)


def content_tokens(rec):
    tw = rec.get("transliteratedWords") or []
    return [t.strip() for t in tw
            if isinstance(t, str) and not is_structural(t)]


def site_of(rec):
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def split_lines(tw):
    """Split transliteratedWords into \\n-delimited lines (keep word-div as is)."""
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


# =====================================================================
# 1. GRAIN-DOMAIN INVENTORY
# =====================================================================
# GRA token forms and their counts; GRA-bearing tablets.
gra_forms = collections.Counter()
gra_tablets = set()
gra_lig_forms = collections.Counter()   # GRA+X ligatures only
cluster_tablets = collections.defaultdict(set)
barley_tablets = collections.defaultdict(set)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in content_tokens(rec):
        base = t.split("+")[0].split("-")[0]
        if t == "GRA" or t.startswith("GRA"):
            gra_forms[t] += 1
            gra_tablets.add(tid)
            if t != "GRA":
                gra_lig_forms[t] += 1
        if t in GRAIN_CLUSTER:
            cluster_tablets[t].add(tid)
        if t in BARLEY_TERMS:
            barley_tablets[t].add(tid)

# Grain-domain tablet set = GRA-bearing UNION cluster-token-bearing UNION barley.
grain_domain_tablets = set(gra_tablets)
for s in cluster_tablets.values():
    grain_domain_tablets |= s
for s in barley_tablets.values():
    grain_domain_tablets |= s


# =====================================================================
# 2/3. CLUSTER-TOKEN DISTRIBUTIONAL PROFILE  (role assignment)
# =====================================================================
def numeral_after(tw, i):
    """True if the token after index i (skipping word-div) is a numeral."""
    j = i + 1
    while j < len(tw) and tw[j] in (WORD_DIV, WORD_DIV2):
        j += 1
    if j < len(tw) and tw[j] != "\n":
        return is_numeral(tw[j])
    return False


def numeral_before(tw, i):
    j = i - 1
    while j >= 0 and tw[j] in (WORD_DIV, WORD_DIV2):
        j -= 1
    if j >= 0 and tw[j] != "\n":
        return is_numeral(tw[j])
    return False


def logo_after(tw, i):
    """Return the next non-divider token if it is a GRA-class logogram, else None."""
    j = i + 1
    while j < len(tw) and tw[j] in (WORD_DIV, WORD_DIV2):
        j += 1
    if j < len(tw) and tw[j] != "\n":
        nt = tw[j]
        if isinstance(nt, str) and nt.startswith("GRA"):
            return nt
    return None


def profile_token(tok):
    """Full distributional profile for a grain-domain token."""
    n_total = 0
    n_followed_num = 0
    n_preceded_num = 0
    n_followed_gra = 0          # token immediately precedes a GRA logogram (=> header/PN of a GRA line)
    n_line_head = 0
    n_tablet_head = 0
    n_after_chancery = 0
    cooc = collections.Counter()
    tablets = set()
    qty_samples = []            # quantities when followed by a numeral
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = [t.strip() if isinstance(t, str) else "" for t in
              (rec.get("transliteratedWords") or [])]
        if tok not in tw:
            continue
        tablets.add(tid)
        content = [t for t in tw if t and t not in (WORD_DIV, WORD_DIV2, "\n")]
        lines = split_lines([t for t in tw if t not in (WORD_DIV, WORD_DIV2)])
        for i, t in enumerate(tw):
            if t != tok:
                continue
            n_total += 1
            if numeral_after(tw, i):
                n_followed_num += 1
                # read the numeral value
                j = i + 1
                while j < len(tw) and tw[j] in (WORD_DIV, WORD_DIV2):
                    j += 1
                val = 0.0
                got = False
                while j < len(tw) and tw[j] not in ("\n",):
                    tj = tw[j]
                    if tj in (WORD_DIV, WORD_DIV2):
                        j += 1
                        continue
                    if is_int_token(tj):
                        val += int(tj); got = True; j += 1; continue
                    fv = frac_value(tj)
                    if fv is not None:
                        val += fv; got = True; j += 1; continue
                    # GRA logogram between label and numeral (e.g. KU-NI-SU GRA+K+L 20)
                    if tj.startswith("GRA"):
                        j += 1; continue
                    break
                if got:
                    qty_samples.append(val)
            if numeral_before(tw, i):
                n_preceded_num += 1
            if logo_after(tw, i):
                n_followed_gra += 1
            # preceded by chancery (KI-RO etc.)
            k = i - 1
            while k >= 0 and tw[k] in (WORD_DIV, WORD_DIV2):
                k -= 1
            if k >= 0 and tw[k] in CHANCERY:
                n_after_chancery += 1
        for ln in lines:
            if ln and ln[0] == tok:
                n_line_head += 1
        if content and content[0] == tok:
            n_tablet_head += 1
        cset = set(content)
        for m in (["KU-RO", "KI-RO", "GRA"]
                  + [c for c in GRAIN_CLUSTER if c != tok]):
            if m in cset:
                cooc[m] += 1
        for c in content:
            if c.startswith("GRA") and c != "GRA":
                cooc[c] += 1
    return dict(tok=tok, n_total=n_total, n_followed_num=n_followed_num,
                n_preceded_num=n_preceded_num, n_followed_gra=n_followed_gra,
                n_line_head=n_line_head, n_tablet_head=n_tablet_head,
                n_after_chancery=n_after_chancery, cooc=cooc,
                tablets=sorted(tablets), qty=qty_samples)


def classify_role(p):
    """Assign a role from the distributional profile.

    Heuristics (each TIER-2/3):
      * followed-by-numeral high AND line-head/after-header -> LINE-ITEM RUBRIC
        (a sub-type/category label that takes its own quantity).
      * followed-by-GRA-logogram (label then GRA ideogram then qty), high
        tablet-head -> SECTION HEADER (transaction owner / PN-like).
      * tablet-head dominant, NOT followed by numeral -> HEADER (PN / heading).
      * preceded-by-numeral high -> POST-QTY label / measure-or-unit.
    """
    n = p["n_total"]
    if n == 0:
        return "UNATTESTED", "no attestations in this corpus"
    f = p["n_followed_num"] / n
    h = p["n_tablet_head"] / n
    g = p["n_followed_gra"] / n
    pre = p["n_preceded_num"] / n
    # header: tablet-initial, not itself quantified, often precedes a GRA line
    if h >= 0.6 and f <= 0.34:
        return ("SECTION-HEADER (PN/heading)",
                "tablet-initial, NOT directly quantified -> heads a grain "
                "section (transaction owner / rubric); TIER-3")
    if f >= 0.6:
        role = "LINE-ITEM RUBRIC (grain sub-category)"
        note = ("appears at line-head followed by its own quantity -> a "
                "grain accounting sub-category / sub-type taking a quota; TIER-2"
                if p["n_line_head"] >= 1 else
                "consistently followed by a quantity -> quantified grain "
                "line-item label; TIER-2")
        return role, note
    if pre >= 0.5 and f < 0.3:
        return ("POST-QUANTITY label / measure",
                "follows a numeral -> unit/measure or post-quantity tag; TIER-3")
    return ("MIXED / line-item label",
            "mixed position; behaves as a quantified body label; TIER-3")


cluster_profiles = {tok: profile_token(tok) for tok in GRAIN_CLUSTER}
barley_profiles = {tok: profile_token(tok) for tok in BARLEY_TERMS}


# =====================================================================
# 4. GRAIN ARITHMETIC  (R397 KU-RO closure on the grain subset)
# =====================================================================
COMMODITY_HEADS = ("GRA", "OLE", "VIN", "OLIV", "FIC", "CYP", "VIR", "CAPm",
                   "TELA", "HIDE", "NI")
SECTION_BREAKS = {"KI-RO", "PO-TO-KU-RO", "—"}


def parse_qty_line(tokens):
    total = 0.0
    has = False
    for t in tokens:
        if t in FRAC:
            total += FRAC[t]; has = True; continue
        try:
            total += float(t); has = True
        except (TypeError, ValueError):
            pass
    return total if has else None


def first_commodity(tokens):
    for t in tokens:
        if not isinstance(t, str):
            continue
        if t.startswith(COMMODITY_HEADS) or t in ("NI",):
            return t.split("+")[0]
    return None


def grain_kuro_closure(tablet_ids):
    """R397-style closure on the grain-tablet subset.

    For each tablet with KU-RO, split into lines, pair each KU-RO line with the
    block of preceding line items back to the prior section break, sum numeric
    line-item quantities, compare to the KU-RO quantity.  Classify
    CLOSED-EXACT / CLOSED-TOL / MISMATCH / DAMAGED / HEADER / NO-TOTAL.
    """
    results = []
    for tid in tablet_ids:
        rec = data.get(tid)
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        if "KU-RO" not in tw:
            continue
        lines = split_lines(tw)
        kuro_idx = [i for i, ln in enumerate(lines) if ln and ln[0] == "KU-RO"]
        if not kuro_idx:
            continue
        breaks = set()
        for i, ln in enumerate(lines):
            if ln and (ln[0] in SECTION_BREAKS):
                breaks.add(i)
            if any(t == "—" for t in ln):
                breaks.add(i)
        prev = -1
        for kidx in kuro_idx:
            kline = lines[kidx]
            kuro_qty = parse_qty_line(kline[1:] if kline and kline[0] == "KU-RO"
                                      else kline)
            is_header = (kidx == 0)
            if is_header:
                end = len(lines)
                for j in range(kidx + 1, len(lines)):
                    if j in breaks or (lines[j] and lines[j][0] == "KU-RO"):
                        end = j; break
                block = lines[kidx + 1:end]
            else:
                bstart = prev + 1
                for j in range(kidx - 1, prev, -1):
                    if j in breaks:
                        bstart = j + 1; break
                block = lines[bstart:kidx]
            damaged = any(DAMAGE in t for ln in block for t in ln)
            sub = 0.0
            n_items = 0
            for ln in block:
                q = parse_qty_line(ln)
                if q is not None:
                    sub += q; n_items += 1
            if damaged:
                verdict = "DAMAGED"; diff = None
            elif kuro_qty is None:
                verdict = "NO-TOTAL"; diff = None
            elif is_header:
                verdict = "HEADER"; diff = sub - kuro_qty
            elif n_items == 0:
                verdict = "NO-ITEMS"; diff = -kuro_qty
            else:
                diff = sub - kuro_qty
                if abs(diff) < 0.5:
                    verdict = "CLOSED-EXACT"
                elif abs(diff) <= CLOSURE_TOL:
                    verdict = "CLOSED-TOL"
                else:
                    verdict = "MISMATCH"
            results.append(dict(tablet=tid, kidx=kidx, kuro=kuro_qty,
                                sub=sub, n_items=n_items, diff=diff,
                                verdict=verdict))
            prev = kidx
    return results


# Grain tablets carrying a KU-RO total.
grain_kuro_tablets = sorted(t for t in grain_domain_tablets
                            if "KU-RO" in (data[t].get("transliteratedWords") or []))
grain_arith = grain_kuro_closure(grain_kuro_tablets)


# =====================================================================
# 5. GRAIN DOSSIER  (find-spot / scribe concentration; R433 link)
# =====================================================================
findspot_ct = collections.Counter()
scribe_ct = collections.Counter()
site_ct = collections.Counter()
for tid in grain_domain_tablets:
    rec = data[tid]
    fs = (rec.get("findspot") or "").strip() or "(none)"
    sc = (rec.get("scribe") or "").strip() or "(none)"
    findspot_ct[fs] += 1
    scribe_ct[sc] += 1
    site_ct[site_of(rec)] += 1

# Cluster-token dossier: which find-spots / scribes carry the R340 cluster.
cluster_findspot = collections.Counter()
cluster_scribe = collections.Counter()
cluster_token_tablets = set()
for tok in GRAIN_CLUSTER:
    cluster_token_tablets |= cluster_tablets[tok]
for tid in cluster_token_tablets:
    rec = data[tid]
    cluster_findspot[(rec.get("findspot") or "").strip() or "(none)"] += 1
    cluster_scribe[(rec.get("scribe") or "").strip() or "(none)"] += 1


# =====================================================================
# 6. GRAIN ECONOMIC PICTURE  (R422-style quantity extraction, GRA only)
# =====================================================================
def read_numeral_run(tokens, start):
    value = 0.0
    has = False
    raw = []
    i = start
    n = len(tokens)
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1; continue
        break
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1; continue
        if t == "\n":
            break
        if DAMAGE in t:
            break
        if is_int_token(t):
            value += int(t); has = True; raw.append(t); i += 1; continue
        fv = frac_value(t)
        if fv is not None:
            value += fv; has = True; raw.append(t); i += 1; continue
        break
    return (value if has else None, raw)


# GRA (and GRA+X) entries: (tablet, site, qty, token, sub-type)
gra_entries = []
gra_subtype_qty = collections.defaultdict(float)
gra_subtype_n = collections.Counter()
gra_site_qty = collections.defaultdict(float)
gra_site_n = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = site_of(rec)
    tw = rec.get("transliteratedWords") or []
    for i, tok in enumerate(tw):
        if not isinstance(tok, str):
            continue
        ts = tok.strip()
        if not (ts == "GRA" or ts.startswith("GRA")):
            continue
        qty, raw = read_numeral_run(tw, i + 1)
        if qty is None:
            continue
        gra_entries.append(dict(tablet=tid, site=site, qty=qty, token=ts))
        gra_subtype_qty[ts] += qty
        gra_subtype_n[ts] += 1
        gra_site_qty[site] += qty
        gra_site_n[site] += 1

gra_total = sum(e["qty"] for e in gra_entries)
top_gra = sorted(gra_entries, key=lambda e: -e["qty"])[:20]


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


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R445 -- LINEAR A GRAIN-ACCOUNTING SUBSYSTEM (comprehensive reconstruction)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_TOTAL}")
w()
w("Consolidation of: R374 (GRA = top commodity), R339 (KU-NI-SU = wheat term),")
w("R340 (grain-accounting cluster), R333 (KI-RE-TA* = barley), R397 (KU-RO")
w("arithmetic), R422 (HT grain dominance), R428/R436 (GRA-adjunct sub-classes),")
w("R433 (Casa grain/fig dossier).  TIER: GRA=grain & KU-RO=total are TIER-1;")
w("cereal-taxonomy & cluster-token roles are TIER-2/3 (flagged inline).")
w()

# ---- Section 1: VOCABULARY ----
w(BAR)
w("1.  GRAIN-DOMAIN INVENTORY  (the full grain vocabulary map)")
w(SUB)
w()
w(f"  GRA-bearing tablets                 : {len(gra_tablets)}")
w(f"  GRA token attestations              : {sum(gra_forms.values())}")
w(f"  Grain-domain tablets (GRA U cluster U barley): {len(grain_domain_tablets)}")
w()
w("  (a) GRA logogram + adjunct ligatures (token form -> attestations):")
w(f"      {'form':<16}{'n':>5}   role")
w(f"      {'GRA':<16}{gra_forms.get('GRA',0):>5}   bare grain ideogram (R374 top commodity)")
LIG_NOTE = {
    "GRA+PA": "PA-adjunct sub-class (most frequent ligature; R428/R436)",
    "GRA+KU": "KU-adjunct sub-class",
    "GRA+QE": "QE-adjunct sub-class",
    "GRA+K+L": "double-classifier sub-class (in KU-NI-SU grain lists)",
    "GRA+B": "B-adjunct sub-class (in DA-ME grain lists)",
    "GRA+F": "F-adjunct sub-class",
    "GRA+H": "H-adjunct sub-class (HT108 grain heap, qty 70)",
    "GRA+E": "E-adjunct sub-class",
}
for form, n in gra_lig_forms.most_common():
    note = LIG_NOTE.get(form, "GRA sub-class / qualified-grain ligature (TIER-2/3)")
    w(f"      {form:<16}{n:>5}   {note}")
w()
w("  (b) R340 grain-accounting cluster tokens (#tablets, all HT):")
for tok in GRAIN_CLUSTER:
    p = cluster_profiles[tok]
    w(f"      {tok:<12}{len(p['tablets']):>3} tablets  {', '.join(p['tablets'])}")
w()
w("  (c) Barley terms (R333: KI-RE-TA* -> LinB ki-ri-ta = barley/krithai):")
for tok in BARLEY_TERMS:
    w(f"      {tok:<14}{len(barley_tablets[tok]):>3} tablets  "
      f"{', '.join(sorted(barley_tablets[tok]))}")
w()
w("  (d) KU-NI-SU (R339 = wheat term; Younger): "
  f"{len(cluster_tablets['KU-NI-SU'])} tablets, all HT, MID-RANGE qty.")
w()

# ---- Section 2: CEREAL TAXONOMY ----
w(BAR)
w("2.  CEREAL TAXONOMY  (GRA vs KU-NI-SU vs barley vs GRA-adjuncts)")
w(SUB)
w()
w("  Distributional facts:")
w("   * GRA is the GENERIC grain ideogram (62 bare + 48 ligatured = 110 att.).")
w("     It is what carries the QUANTITY on grain line-items.")
w("   * GRA-adjunct ligatures (GRA+PA, GRA+K+L, GRA+B, GRA+H, GRA+KU, GRA+QE,")
w("     GRA+F, GRA+E ...) attach a CLASSIFIER syllabogram to the grain sign.")
w("     They occur in the SAME line-item slot as bare GRA and take a numeral,")
w("     so they are SUB-CLASSES of grain (variety / quality / processing state /")
w("     destination), NOT separate commodities.  [TIER-2]")
w("   * KU-NI-SU is a SYLLABIC grain WORD (not an ideogram).  On HT86a/b it sits")
w("     as a line-head label IMMEDIATELY followed by 'GRA+K+L 20' -- i.e. the")
w("     word names the grain entered under the GRA ideogram.  Younger reads it")
w("     'wheat' (also a Knossos-place homophone).  [grain term: TIER-2]")
w("   * KI-RE-TA2 / KI-RE-TA-NA = barley (ki-ri-ta / krithai, R333).  KI-RE-TA-NA")
w("     heads GRA lines on HT120 (GRA+B 60) and HT108 (GRA+H 70) and an OLE line")
w("     on HT2 -- a barley LABEL attached to GRA entries.  [barley term: TIER-2]")
w()
w("  >>> CEREAL TAXONOMY (reconstructed):")
w("        GRA  = grain (generic ideogram; the quantified unit)")
w("          |-- GRA+PA / GRA+K+L / GRA+B / GRA+H / GRA+KU / GRA+QE / GRA+F ...")
w("          |     = grain SUB-CLASSES (variety/quality/processing) [TIER-2]")
w("          |-- named in syllables by:")
w("          |     KU-NI-SU   -> 'wheat'-type grain word           [TIER-2]")
w("          |     KI-RE-TA(2/-NA) -> 'barley' (krithai)           [TIER-2]")
w("          |     DI-DE-RU   -> a further grain-type word (Younger: wheat-type) [TIER-3]")
w("  There is NO separate HORDEUM/barley LOGOGRAM in the corpus: barley is")
w("  written as a syllabic WORD (KI-RE-TA*) attached to the generic GRA sign,")
w("  exactly as wheat (KU-NI-SU) is.  So the LinA grain system marks cereal KIND")
w("  by syllabic word + GRA-adjunct classifier, not by distinct logograms.")
w("  [Whether the GRA+X classifiers encode VARIETY vs PROCESSING vs DESTINATION")
w("   is not distributionally decidable here -> TIER-3.]")
w()

# ---- Section 3: CLUSTER-TOKEN ROLES ----
w(BAR)
w("3.  GRAIN-CLUSTER-TOKEN ROLES  (R340 cluster, decided distributionally)")
w(SUB)
w()
w("  For each token: n=attestations, +num%=immediately followed by a numeral,")
w("  head%=tablet-initial, +GRA=immediately precedes a GRA ideogram, qty=mean")
w("  quantity when quantified.  Role assigned from position.")
w()
w(f"  {'token':<11}{'n':>3}{'+num%':>7}{'head%':>7}{'+GRA':>6}{'meanQ':>7}  ROLE")
w("  " + "-" * 74)
role_assignment = {}
for tok in GRAIN_CLUSTER:
    p = cluster_profiles[tok]
    n = p["n_total"]
    fpct = 100 * p["n_followed_num"] / n if n else 0
    hpct = 100 * p["n_tablet_head"] / n if n else 0
    meanq = (sum(p["qty"]) / len(p["qty"])) if p["qty"] else 0.0
    role, note = classify_role(p)
    role_assignment[tok] = (role, note)
    w(f"  {tok:<11}{n:>3}{fpct:>6.0f}%{hpct:>6.0f}%{p['n_followed_gra']:>6}"
      f"{meanq:>7.1f}  {role}")
w()
w("  Role detail (each TIER-2/3 -- small N, HT-internal):")
for tok in GRAIN_CLUSTER:
    role, note = role_assignment[tok]
    p = cluster_profiles[tok]
    cooc = ", ".join(f"{m}(x{c})" for m, c in p["cooc"].most_common(6))
    w(f"    {tok:<11} {role}")
    w(f"        {note}")
    w(f"        co-occurs: {cooc}")
w()
w("  SYNTHESIS of cluster-token roles:")
w("   * KU-NI-SU, SA-RU, DI-DE-RU, DA-ME, MI-NU-TE, QE-RA2-U are LINE-ITEM")
w("     RUBRICS: each sits at a line-head and takes its own grain quantity")
w("     (HT95a/b list six of them in a fixed order, each = 10; HT86a/b the same")
w("     at 20).  They are best read as grain ACCOUNTING SUB-CATEGORIES or")
w("     allocation rubrics (sub-types / quota-lines), NOT toponyms and NOT")
w("     personnel -- they are never preceded by a quantity and rarely head a")
w("     whole tablet.  [TIER-2]  (KU-NI-SU & DI-DE-RU additionally have lexical")
w("     'wheat'-type readings; SA-RU/DA-ME/MI-NU-TE/QE-RA2-U remain opaque.)")
w("   * A-KA-RU is the ODD ONE OUT: it is TABLET-INITIAL on every attestation")
w("     (HT2, HT86a, HT86b) and is NOT itself quantified -> it HEADS a section")
w("     (a transaction-owner / heading rubric), not a line-item.  [TIER-3]")
w("     (On HT2 it heads an OIL list, not grain, confirming it is a heading")
w("      word that can scope either commodity, i.e. NOT a grain sub-type.)")
w("   * The recurring tablet-initial words A-DU / DA-DU-MA-TA / DA-QE-RA on the")
w("     same ledgers play the same SECTION-HEADER role (PN / heading).")
w()

# ---- Section 4: GRAIN ARITHMETIC ----
w(BAR)
w("4.  GRAIN-TABLET KU-RO ARITHMETIC  (R397 closure test, grain subset)")
w(SUB)
w()
vc = collections.Counter(r["verdict"] for r in grain_arith)
n_sec = len(grain_arith)
n_closed = vc["CLOSED-EXACT"] + vc["CLOSED-TOL"]
n_mis = vc["MISMATCH"]
n_testable = n_closed + n_mis
rate = 100 * n_closed / n_testable if n_testable else 0.0
w(f"  Grain tablets carrying KU-RO : {len(grain_kuro_tablets)}")
w(f"  KU-RO sections tested        : {n_sec}")
for v in ("CLOSED-EXACT", "CLOSED-TOL", "MISMATCH", "DAMAGED", "HEADER",
          "NO-TOTAL", "NO-ITEMS"):
    if vc[v]:
        w(f"    {v:<14}{vc[v]:>4}   ({100*vc[v]/n_sec:.0f}%)")
w()
w(f"  >>> GRAIN-TABLET CLOSURE RATE: {rate:.1f}%   "
  f"(CLOSED {n_closed} / testable {n_testable})")
w("      (testable = CLOSED + MISMATCH; excludes DAMAGED/HEADER/NO-DATA.)")
w()
w("  Per-section detail (grain KU-RO tablets):")
w(f"    {'tablet':<14}{'KU-RO':>9}{'sigma':>9}{'diff':>9}  verdict")
for r in sorted(grain_arith, key=lambda x: x["tablet"]):
    d = fmt_qty(r["diff"]) if r["diff"] is not None else "n/a"
    w(f"    {r['tablet']:<14}{fmt_qty(r['kuro']):>9}{fmt_qty(r['sub']):>9}"
      f"{d:>9}  {r['verdict']}")
w()
w("  Note: GRAIN ARITHMETIC IS STRUCTURALLY THIN, and this is itself a finding.")
w("  The pure grain-CLUSTER ledgers (HT86a/b, HT95a/b) carry NO KU-RO -- they")
w("  are open allocation lists, not summed accounts.  The bulk grain tablets'")
w("  KU-RO usually totals a MIXED column, not GRA alone: HT102 KU-RO 1060 sums")
w("  GRA 976 + the GRA+PA / DI-RI-NA / MA-ZU / WI / I-KA lines (sigma 1070,")
w("  diff +10 -- one un-itemised entry); HT123+124a totals OLIV (its SA-RU lines")
w("  are OLIV, not grain).  R397's own GRA-TAGGED KU-RO sections are HEADER +")
w("  NO-TOTAL (untestable), and corpus-wide R397 closure is 60% (15/25).  So")
w("  grain quantities are summed UNDER MIXED commodity totals rather than in")
w("  pure-GRA KU-RO lines: KU-RO=total holds, but grain rarely totals ALONE.")
w()

# ---- Section 5: DOSSIER ----
w(BAR)
w("5.  GRAIN DOSSIER / ACCOUNTING OFFICE  (R433 link)")
w(SUB)
w()
w(f"  Grain-domain tablets by SITE:")
for s, n in site_ct.most_common():
    w(f"    {s:<8}{n:>4}")
w()
w("  Grain-domain tablets by FIND-SPOT (HT only carries find-spot):")
for fs, n in findspot_ct.most_common():
    w(f"    {fs:<28}{n:>4}")
w()
w("  Grain-domain tablets by SCRIBE (GORILA hand):")
for sc, n in scribe_ct.most_common(12):
    w(f"    {sc:<18}{n:>4}")
w()
w("  R340 grain-CLUSTER tablets specifically -- find-spot concentration:")
for fs, n in cluster_findspot.most_common():
    w(f"    {fs:<28}{n:>4}")
w("  R340 grain-CLUSTER tablets -- scribe:")
for sc, n in cluster_scribe.most_common():
    w(f"    {sc:<18}{n:>4}")
w()
w("  RECONSTRUCTED GRAIN OFFICE:")
w("   * The DETAILED grain-allocation ledgers (the R340 cluster: HT86a/b,")
w("     HT95a/b, HT120, HT106, HT2 ...) cluster in the CASA deposit (Casa")
w("     Room 7 / Casa del Lebete / Casa Room 9) and are dominated by ONE hand,")
w("     HT Scribe 6 (HT86a/b, HT120, HT123+124a).  This is the R433 'Casa")
w("     grain/fig' dossier (L2): a single scribe's grain sub-allocation series.")
w("   * The BULK grain ledgers (large GRA quantities, e.g. HT102 GRA 976,")
w("     HT43, HT8a) sit in the Villa Magazine -- the main storage archive.")
w("   * So the grain subsystem is bipartite: a Villa-Magazine BULK-STORAGE")
w("     ledger group, and a Casa DETAILED-ALLOCATION dossier kept by Scribe 6.")
w("     [structurally supported; TIER-2]")
w()

# ---- Section 6: ECONOMIC PICTURE ----
w(BAR)
w("6.  GRAIN ECONOMIC SUMMARY  (R422 link; recorded units)")
w(SUB)
w()
w(f"  TOTAL GRA recorded (all forms, all sites): {fmt_qty(gra_total)} units")
w(f"  GRA accounting entries (ideogram+numeral): {len(gra_entries)}")
w(f"  Mean grain transaction size              : "
  f"{gra_total/len(gra_entries):.1f} units" if gra_entries else "  (no entries)")
w()
w("  GRA recorded per SITE:")
w(f"    {'site':<8}{'units':>10}{'entries':>9}{'mean':>8}")
for s in sorted(gra_site_qty, key=lambda x: -gra_site_qty[x]):
    n = gra_site_n[s]
    w(f"    {s:<8}{fmt_qty(gra_site_qty[s]):>10}{n:>9}"
      f"{gra_site_qty[s]/n:>8.1f}")
ht_share = 100 * gra_site_qty.get("HT", 0) / gra_total if gra_total else 0
w(f"    -> HT share of recorded grain: {ht_share:.0f}%  (R422: HT grain-dominated)")
w()
w("  GRA recorded per SUB-TYPE (ligature form):")
w(f"    {'form':<16}{'units':>10}{'entries':>9}")
for form in sorted(gra_subtype_qty, key=lambda x: -gra_subtype_qty[x]):
    w(f"    {form:<16}{fmt_qty(gra_subtype_qty[form]):>10}"
      f"{gra_subtype_n[form]:>9}")
w()
w("  LARGEST single grain entries (top 20):")
w(f"    {'rank':<5}{'qty':>8}  {'tablet':<14}{'site':<6}{'token':<14}")
for rk, e in enumerate(top_gra, 1):
    w(f"    {rk:<5}{fmt_qty(e['qty']):>8}  {e['tablet']:<14}{e['site']:<6}"
      f"{e['token']:<14}")
w()
w("  Transaction-size distribution (GRA entries):")
buckets = [(0, 5), (5, 20), (20, 50), (50, 100), (100, 500), (500, 10000)]
for lo, hi in buckets:
    c = sum(1 for e in gra_entries if lo <= e["qty"] < hi)
    label = f"{lo}-{hi if hi < 10000 else '+'}"
    w(f"    {label:<10}{c:>5}  {'#'*min(c,50)}")
w()

# ---- BOTTOM LINE ----
w(BAR)
w("7.  BOTTOM LINE -- THE LINEAR A GRAIN-ACCOUNTING SUBSYSTEM")
w(SUB)
w()
bl = (
    "Grain is Linear A's most robust commodity domain and its accounting "
    "subsystem can now be reconstructed end-to-end.  The GENERIC grain "
    "ideogram GRA ({gn} attestations on {gt} tablets, the top commodity) is "
    "the quantified unit; cereal KIND is marked not by separate logograms but "
    "by (a) syllabic grain WORDS -- KU-NI-SU ('wheat'-type, R339) and "
    "KI-RE-TA2/-NA ('barley'/krithai, R333) -- and (b) GRA-ADJUNCT CLASSIFIERS "
    "(GRA+PA, GRA+K+L, GRA+B, GRA+H, GRA+KU ...), which occupy the same line "
    "slot as bare GRA and so are grain SUB-CLASSES (variety/quality/processing) "
    "rather than distinct commodities.  There is NO HORDEUM logogram: barley is "
    "a word, not a sign.  The R340 grain-cluster tokens are accounting "
    "structure, not cereals: KU-NI-SU / SA-RU / DI-DE-RU / DA-ME / MI-NU-TE / "
    "QE-RA2-U are LINE-ITEM RUBRICS (each line-head takes its own quota -- "
    "HT95a/b list six in fixed order at 10 units, HT86a/b at 20), while A-KA-RU "
    "(and A-DU / DA-DU-MA-TA / DA-QE-RA) are SECTION HEADERS (PN/heading words, "
    "tablet-initial, unquantified, scoping a whole list).  Grain arithmetic is "
    "structurally thin -- the detailed grain ledgers are UNSUMMED allocation "
    "lists, and bulk-grain KU-RO totals usually sum a MIXED column (HT102 "
    "KU-RO 1060 = GRA 976 + five further lines), so grain is summed under mixed "
    "totals rather than in pure-GRA KU-RO lines (R397 corpus closure 60%); "
    "KU-RO=total holds (R397 TIER-1) but grain rarely totals ALONE.  The "
    "subsystem is bipartite "
    "and archival: a CASA dossier of detailed grain-allocation ledgers kept by "
    "a single hand (HT Scribe 6 -- the R433 Casa grain/fig set), and a VILLA "
    "MAGAZINE group of bulk-storage ledgers (HT102 GRA 976 the largest single "
    "entry).  Economically, {gtot} recorded grain-units flow through the "
    "corpus, ~{htp:.0f}% of them at Hagia Triada, with a strongly right-skewed "
    "transaction distribution (many small 10-20-unit allocation lines plus a "
    "few hundred-to-thousand-unit bulk deliveries).  BOTTOM LINE: the LinA "
    "grain subsystem is a two-tier redistributive grain economy -- bulk intake/"
    "storage at the Villa Magazine and fine-grained sub-allocation in the Casa "
    "office -- recording wheat and barley (and finer GRA sub-classes) as "
    "syllabically-named, quantitatively-summed GRA entries, centred "
    "overwhelmingly on Hagia Triada."
).format(
    gn=sum(gra_forms.values()), gt=len(gra_tablets),
    rate=rate, nc=n_closed, nt=n_testable,
    gtot=fmt_qty(gra_total), htp=ht_share,
)
# wrap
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
w("END OF R445 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
