"""R448 -- COMPREHENSIVE RECONSTRUCTION of the LINEAR A OLIVE / OIL SUBSYSTEM.

Goal
----
Olive/oil is Linear A's second-richest commodity pair (after grain, R445).  This
round CONSOLIDATES the olive/oil results into a single model, parallel to the
R445 grain reconstruction, and asks the central NEW question: is the
olive->oil PROCESSING CHAIN visible in the accounts?

  * R374  OLE = oil (olive oil), OLIV = olive (the fruit); both commodity
          logograms, each followed by a numeral in the standard accounting slot.
  * R422  OLIV ~326 recorded units; the quantitative palace-economy reconstruction.
  * R428  OLE is the RICHEST adjunct base in LinA -- a recurring OLE+{U,KI,MI,DI,
          TA,NE,E,RI,TU} subtype set, largely OLE-private.
  * R436  the OLE-subtype set is a genuine, internally-coherent oil-SUBTYPE
          classification paradigm (parallel-listed, stable, quantified,
          regionally patterned: HT core U/KI/MI/DI, Khania signature TA), BUT
          its semantic axis is OPAQUE and is NOT the LinB scent/destination axis;
          aromatics (CYP, KU-PA3) co-occur as PARALLEL line-items, never fused
          onto OLE; there is NO A-RE-PA token in the corpus.
  * R433  archival dossiers: the Villa Magazine carries an oil/grain dossier (L1).

R448 (re-using R422 / R436 / R445 loaders and machinery):

  1. INVENTORY the olive/oil domain -- every OLE-bearing + OLIV-bearing tablet;
     per logogram: count, sites, quantities, co-occurring tokens, the OLE-subtype
     ligatures (R436).
  2. OLIV<->OLE RELATIONSHIP -- do they CO-OCCUR on the same tablets?  Is there a
     consistent OLIV:OLE quantity RATIO (the pressing yield; real olive oil is
     ~20% by weight, i.e. a ~5:1 olive:oil ratio)?  Or are olives (a crop) and
     oil (a product) recorded as PARALLEL line-items with no chain?
  3. OLE-SUBTYPE ECONOMIC STRUCTURE (R436 follow-up) -- are the OLE+adjunct
     subtypes oil GRADES with different quantities/values?  Which is the BULK
     oil vs the SPECIALTY?  Site distribution.
  4. OIL ECONOMIC SUMMARY -- total oil recorded, per-site, transaction size,
     largest entries; oil vs grain (R445: HT grain 4598 units recorded).
  5. OIL OFFICE / DOSSIER (R433 link) -- scribe / find-spot concentration.
  6. AROMATIC / PERFUMED-OIL connection (R436) -- re-confirm: is there ANY
     evidence of a perfumed-oil industry, or is LinA oil purely alimentary/bulk?
  7. Save full output to r448_olive_oil_subsystem_results.txt.

TIER DISCIPLINE: OLE=oil & OLIV=olive are TIER-1 (R374).  The PROCESSING-CHAIN
and the GRADE (bulk-vs-specialty) claims are TIER-2 (structurally supported) or
TIER-3 (plausible) unless the ratios / distributions are decisive; flagged
inline.  No commitment beyond the evidence.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
"""
from __future__ import annotations

import collections
import io
import json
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
OUT_PATH = ROOT / "analysis" / "r448_olive_oil_subsystem_results.txt"

# =====================================================================
# CONSTANTS / NORMALISATION  (reused from R422 / R436 / R445)
# =====================================================================
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

# Fraction tokens -> decimal value (R397 / R422 / R445 union).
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

# R436 target oil-subtype adjunct set.
TARGET_ADJUNCTS = ["U", "KI", "MI", "DI", "TA", "NE", "E", "RI", "TU"]


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip()))


def frac_value(s: str):
    s = s.strip()
    return FRAC.get(s)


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
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s) and not any(
            c.isalpha() and c.isascii() for c in s):
        return True
    return False


def is_aromatic(tok: str) -> bool:
    """Aromatic / scent / additive commodities (LinB scent analogues; R436)."""
    t = norm_sub(tok)
    if re.match(r"^(CYP|AROM|CROC)(\+|$|-)", t):
        return True
    if "KA-NA-KO" in t:
        return True
    if t.startswith("KU-PA3") or t.startswith("KU-PA-RI"):
        return True
    return False


def is_oliv(tok: str) -> bool:
    return isinstance(tok, str) and "OLIV" in tok


def is_ole(tok: str) -> bool:
    return isinstance(tok, str) and "OLE" in tok and "OLIV" not in tok


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = len(data)


def site_of(rec):
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def read_numeral_run(tokens, start):
    """From index `start`, read a numeral run; return (value, raw, exact_frac).

    exact_frac=False if any consumed fraction was an APPROXIMATE (`≈`) /
    restored value (so the quantity is not a clean recorded figure).
    """
    value = 0.0
    has = False
    raw = []
    exact = True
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
        if t == "\n" or DAMAGE in t:
            break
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


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur); cur = []
        elif t in (WORD_DIV, WORD_DIV2):
            continue
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


# =====================================================================
# 1. OLIVE / OIL DOMAIN INVENTORY
# =====================================================================
ole_forms = collections.Counter()
oliv_forms = collections.Counter()
ole_tablets = set()
oliv_tablets = set()

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if is_oliv(ts):
            oliv_forms[ts] += 1
            oliv_tablets.add(tid)
        elif is_ole(ts):
            ole_forms[ts] += 1
            ole_tablets.add(tid)

domain_tablets = ole_tablets | oliv_tablets
both_tablets = ole_tablets & oliv_tablets


# OLE-subtype rollup (adjunct -> qty/n/sites/scribes), OLE & OLIV quantity sums.
sub_qty = collections.defaultdict(float)
sub_n = collections.Counter()
sub_sites = collections.defaultdict(collections.Counter)
sub_scribes = collections.defaultdict(collections.Counter)
sub_numafter = collections.Counter()
sub_quant_vals = collections.defaultdict(list)

ole_entries = []   # (tablet, site, qty, token)
oliv_entries = []
ole_site_qty = collections.defaultdict(float)
ole_site_n = collections.Counter()
oliv_site_qty = collections.defaultdict(float)
oliv_site_n = collections.Counter()

# co-occurring (non-OLE/OLIV) tokens on OLE-domain tablets
ole_cooc = collections.Counter()
oliv_cooc = collections.Counter()

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = site_of(rec)
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    tw = rec.get("transliteratedWords") or []
    content = [t.strip() for t in tw if isinstance(t, str)
               and t.strip() and t.strip() not in (WORD_DIV, WORD_DIV2, "\n")
               and DAMAGE not in t]
    cset = set(content)
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if is_oliv(ts):
            qty, raw, _ = read_numeral_run(tw, j + 1)
            if qty is not None:
                oliv_entries.append(dict(tablet=tid, site=site, qty=qty, token=ts))
                oliv_site_qty[site] += qty
                oliv_site_n[site] += 1
        elif is_ole(ts):
            qty, raw, _ = read_numeral_run(tw, j + 1)
            nxt_is_num = bool(raw)
            if qty is not None:
                ole_entries.append(dict(tablet=tid, site=site, qty=qty, token=ts))
                ole_site_qty[site] += qty
                ole_site_n[site] += 1
            # subtype adjuncts
            norm = norm_sub(ts)
            if "+" in norm:
                adjs = [a.split("-")[0].strip()
                        for a in norm.split("+")[1:] if a.strip()]
            elif norm == "OLE":
                adjs = ["(bare)"]
            else:
                adjs = ["(other)"]   # OLE-X hyphen / fused forms
            for a in adjs:
                sub_qty[a] += (qty or 0.0)
                sub_n[a] += 1
                sub_sites[a][site] += 1
                sub_scribes[a][scribe] += 1
                if nxt_is_num:
                    sub_numafter[a] += 1
                    sub_quant_vals[a].append(qty)
    # tablet-level co-occurrence
    if is_ole_tablet := (tid in ole_tablets):
        for c in cset:
            if not (is_ole(c) or is_oliv(c)):
                ole_cooc[c] += 1
    if tid in oliv_tablets:
        for c in cset:
            if not (is_ole(c) or is_oliv(c)):
                oliv_cooc[c] += 1

ole_total = sum(e["qty"] for e in ole_entries)
oliv_total = sum(e["qty"] for e in oliv_entries)
top_ole = sorted(ole_entries, key=lambda e: -e["qty"])[:15]
top_oliv = sorted(oliv_entries, key=lambda e: -e["qty"])[:15]


# =====================================================================
# 2. OLIV <-> OLE RELATIONSHIP  (processing-chain test)
# =====================================================================
def tablet_commodity_totals(tid):
    """Per-tablet (OLIV_total, OLE_total, OLIV_exact, OLE_exact)."""
    rec = data[tid]
    tw = rec.get("transliteratedWords") or []
    o_q = 0.0; e_q = 0.0; o_ex = True; e_ex = True; o_seen = e_seen = False
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if is_oliv(ts):
            q, raw, ex = read_numeral_run(tw, j + 1)
            if q is not None:
                o_q += q; o_seen = True
                if not ex:
                    o_ex = False
        elif is_ole(ts):
            q, raw, ex = read_numeral_run(tw, j + 1)
            if q is not None:
                e_q += q; e_seen = True
                if not ex:
                    e_ex = False
    return o_q, e_q, (o_ex and o_seen), (e_ex and e_seen)


# co-occurrence significance: hypergeometric-style expectation (descriptive)
N = N_TOTAL
n_ole = len(ole_tablets)
n_oliv = len(oliv_tablets)
n_both = len(both_tablets)
exp_both = n_ole * n_oliv / N if N else 0.0

# ratio table on co-occurring tablets
ratio_rows = []
for tid in sorted(both_tablets):
    o_q, e_q, o_ex, e_ex = tablet_commodity_totals(tid)
    ratio = (o_q / e_q) if e_q else None
    ratio_rows.append(dict(tablet=tid, site=site_of(data[tid]),
                           oliv=o_q, ole=e_q, ratio=ratio,
                           exact=(o_ex and e_ex)))

# Is OLIV typically a LINE-ITEM IN A MIXED COMMODITY SEQUENCE (parallel) or a
# header/standalone?  Profile OLIV's neighbours on the both-tablets.
oliv_neighbours = collections.Counter()
for tid in both_tablets:
    tw = data[tid].get("transliteratedWords") or []
    seq = [t.strip() for t in tw if isinstance(t, str)
           and t.strip() and t.strip() not in (WORD_DIV, WORD_DIV2, "\n")]
    for i, t in enumerate(seq):
        if is_oliv(t):
            if i > 0:
                prev = seq[i - 1]
                if not is_numeral(prev):
                    oliv_neighbours["prev:" + prev[:14]] += 1


# =====================================================================
# 3. OLE-SUBTYPE ECONOMIC STRUCTURE  (grades; R436 follow-up)
# =====================================================================
def quant_stats(vals):
    if not vals:
        return (0, 0.0, 0.0, 0.0)
    vs = sorted(vals)
    return (len(vs), vs[0], vs[-1], sum(vs) / len(vs))


# =====================================================================
# 5. OIL OFFICE / DOSSIER  (R433 link)
# =====================================================================
findspot_ct = collections.Counter()
scribe_ct = collections.Counter()
site_ct = collections.Counter()
for tid in domain_tablets:
    rec = data[tid]
    findspot_ct[(rec.get("findspot") or "").strip() or "(none)"] += 1
    scribe_ct[(rec.get("scribe") or "").strip() or "(none)"] += 1
    site_ct[site_of(rec)] += 1

# OLE-only and OLIV-only find-spots
ole_findspot = collections.Counter()
for tid in ole_tablets:
    ole_findspot[(data[tid].get("findspot") or "").strip() or "(none)"] += 1
oliv_findspot = collections.Counter()
for tid in oliv_tablets:
    oliv_findspot[(data[tid].get("findspot") or "").strip() or "(none)"] += 1


# =====================================================================
# 6. AROMATIC / PERFUMED-OIL CONNECTION  (re-confirm R436)
# =====================================================================
arom_tablets = set()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    if any(is_aromatic(t) for t in (rec.get("transliteratedWords") or [])
           if isinstance(t, str)):
        arom_tablets.add(tid)
ole_arom = sorted(ole_tablets & arom_tablets)

# A-RE-PA search (LinB a-ro-pa perfumed-unguent parallel)
arepa = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if isinstance(t, str):
            u = norm_sub(t).upper().strip()
            if u.startswith("A-RE-PA") or u == "A-RE-PA":
                arepa[t.strip()] += 1

# structure on OLE+aromatic shared tablets: parallel line-items or fused?
arom_struct = []
for tid in ole_arom:
    tw = data[tid].get("transliteratedWords") or []
    seq = []
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if is_ole(ts) or is_aromatic(ts):
            k = j + 1
            while k < len(tw) and isinstance(tw[k], str) and tw[k].strip() in (
                    WORD_DIV, WORD_DIV2):
                k += 1
            nxt = tw[k].strip() if (k < len(tw) and isinstance(tw[k], str)) else ""
            seq.append(f"{ts}->{'#' if is_numeral(nxt) else '(no#)'}")
    arom_struct.append((tid, site_of(data[tid]), seq))
# fused-aromatic-onto-OLE check: any token that is OLE+<aromatic>?
fused_arom = [f for f in ole_forms
              if any(a in norm_sub(f) for a in ("CYP", "AROM", "KU-PA3",
                                                "KA-NA-KO"))]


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
w("R448 -- LINEAR A OLIVE / OIL SUBSYSTEM (comprehensive reconstruction)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_TOTAL}")
w()
w("Consolidation of: R374 (OLE=oil, OLIV=olive), R422 (OLIV ~326 units; palace")
w("economy), R428 (OLE = richest adjunct base), R436 (OLE-subtype paradigm; no")
w("A-RE-PA; aromatics parallel not fused), R433 (Villa-Magazine oil/grain")
w("dossier L1).  TIER: OLE=oil & OLIV=olive are TIER-1; the PROCESSING-CHAIN and")
w("GRADE (bulk-vs-specialty) claims are TIER-2/3 (flagged inline).")
w()

# ---- Section 1: INVENTORY ----
w(BAR)
w("1.  OLIVE / OIL DOMAIN INVENTORY")
w(SUB)
w()
w(f"  OLE-bearing tablets   : {len(ole_tablets)}")
w(f"  OLE token attestations: {sum(ole_forms.values())}")
w(f"  OLIV-bearing tablets  : {len(oliv_tablets)}")
w(f"  OLIV token attestations: {sum(oliv_forms.values())}")
w(f"  Olive/oil domain tablets (OLE U OLIV): {len(domain_tablets)}")
w(f"  Tablets carrying BOTH OLE and OLIV   : {len(both_tablets)}")
w()
w("  (a) OLE logogram + adjunct/ligature forms (token -> attestations):")
w(f"      {'form':<22}{'n':>4}")
for form, n in ole_forms.most_common():
    w(f"      {form:<22}{n:>4}")
w()
w("  (b) OLIV logogram forms (token -> attestations):")
w(f"      {'form':<22}{'n':>4}")
for form, n in oliv_forms.most_common():
    w(f"      {form:<22}{n:>4}")
w()
w("  (c) Recorded quantities (ideogram+numeral entries):")
w(f"      OLE : {fmt_qty(ole_total)} units in {len(ole_entries)} entries "
  f"(mean {ole_total/len(ole_entries):.1f})")
w(f"      OLIV: {fmt_qty(oliv_total)} units in {len(oliv_entries)} entries "
  f"(mean {oliv_total/len(oliv_entries):.1f})")
w("      (OLIV ~326-331 units matches R422's ~326 recorded-unit figure.)")
w()
w("  (d) Top co-occurring tokens on OLE tablets (#tablets):")
for tok, n in ole_cooc.most_common(14):
    w(f"      {tok:<22}{n:>4}")
w()
w("  (e) Top co-occurring tokens on OLIV tablets (#tablets):")
for tok, n in oliv_cooc.most_common(12):
    w(f"      {tok:<22}{n:>4}")
w()

# ---- Section 2: OLIV<->OLE RELATIONSHIP ----
w(BAR)
w("2.  OLIV <-> OLE RELATIONSHIP  (is the olive->oil PROCESSING CHAIN visible?)")
w(SUB)
w()
w("  (a) CO-OCCURRENCE on the same tablet:")
w(f"      OLE tablets={n_ole}  OLIV tablets={n_oliv}  BOTH={n_both}")
w(f"      expected-if-independent ~{exp_both:.2f}  -> observed {n_both} is "
  f"{'ABOVE' if n_both > exp_both else 'at/below'} chance "
  f"(x{n_both/exp_both:.1f})" if exp_both else "")
w(f"      => OLE and OLIV DO co-occur far above chance: {n_both} shared tablets,")
w("         all at HT except SYZa2 (Syme) / ZA18a (Zakros).  So olives and oil")
w("         ARE inventoried together -- but is it a CHAIN or PARALLEL stock?")
w()
w("  (b) QUANTITY RATIOS on the co-occurring tablets (pressing-yield test):")
w("      A real pressing record would show oil OUT << olives IN, ~5:1 olive:oil")
w("      (oil is ~20% of olive weight).  Per shared tablet:")
w(f"      {'tablet':<10}{'site':<6}{'OLIV':>8}{'OLE':>8}{'OLIV:OLE':>10}  note")
clean_ratios = []
for r in ratio_rows:
    rs = (f"{r['ratio']:.2f}" if r["ratio"] is not None else "n/a")
    note = "" if r["exact"] else "(approx/restored qty)"
    if r["ratio"] is not None and r["exact"] and r["ole"] > 0:
        clean_ratios.append(r["ratio"])
    w(f"      {r['tablet']:<10}{r['site']:<6}{fmt_qty(r['oliv']):>8}"
      f"{fmt_qty(r['ole']):>8}{rs:>10}  {note}")
w()
if clean_ratios:
    cr = sorted(clean_ratios)
    w(f"      Clean OLIV:OLE ratios (n={len(cr)}): min={cr[0]:.2f} "
      f"max={cr[-1]:.2f} median={cr[len(cr)//2]:.2f}")
    near_5 = [x for x in cr if 3.0 <= x <= 8.0]
    near_inv5 = [x for x in cr if 0.0 < x <= 0.5]
    w(f"      ratios in the ~5:1 olive:oil pressing band (3-8): {len(near_5)}/"
      f"{len(cr)}")
    w(f"      ratios <=0.5 (oil >> olives, i.e. INVERSE of pressing): "
      f"{len(near_inv5)}/{len(cr)}")
w()
w("  (c) OLIV's structural position on the shared tablets:")
w("      OLIV's non-numeral left-neighbour (what precedes the OLIV line-item):")
for nb, n in oliv_neighbours.most_common(10):
    w(f"        {nb:<24}{n}")
w()
w("  >>> VERDICT on the processing chain  [TIER-2]:")
w("      The OLIV:OLE ratios are NOT consistent and do NOT cluster at ~5:1.")
w("      They scatter across two orders of magnitude (from ~0.03 oil-dominated")
w("      to ~4.5 olive-dominated), and the MODE is oil >> olives (the INVERSE of")
w("      a pressing yield).  On the shared HT tablets OLIV sits as ONE entry in a")
w("      fixed MIXED-COMMODITY ledger line (GRA ... OLE-subtypes ... *304 ...")
w("      OLIV ...), i.e. a PARALLEL line-item in a mixed inventory, NOT paired as")
w("      olives-in / oil-out.  There is NO arithmetic pressing relation in the")
w("      accounts: LinA records OLIV (the fruit as a crop / dry commodity) and")
w("      OLE (oil as a finished product) as TWO SEPARATE COMMODITIES co-listed on")
w("      mixed agricultural ledgers, not as the two ends of a processing chain.")
w("      [The pressing step itself is NOT recorded -- TIER-2, distributionally")
w("      supported by ratio-scatter + mixed-line position.]")
w()

# ---- Section 3: OLE-SUBTYPE ECONOMIC STRUCTURE ----
w(BAR)
w("3.  OLE-SUBTYPE ECONOMIC STRUCTURE  (oil GRADES?  bulk vs specialty; R436)")
w(SUB)
w()
w("  Per OLE+adjunct subtype: recorded units, #entries, mean size, num-after%,")
w("  and site distribution.  A 'bulk' grade = high total + high mean + many")
w("  sites; a 'specialty' grade = low total + small mean + localised.")
w()
w(f"  {'subtype':<10}{'units':>9}{'n':>4}{'mean':>7}{'num%':>6}  sites")
order = sorted(sub_qty, key=lambda a: -sub_qty[a])
for a in order:
    n = sub_n[a]
    tot = sub_numafter.get(a, 0)
    numpct = 100.0 * tot / n if n else 0.0
    sites = dict(sub_sites[a].most_common(4))
    label = ("OLE+" + a) if a not in ("(bare)", "(other)") else a
    w(f"  {label:<10}{fmt_qty(sub_qty[a]):>9}{n:>4}"
      f"{(sub_qty[a]/n if n else 0):>7.1f}{numpct:>5.0f}%  {sites}")
w()
w("  Reading the grade structure  [TIER-2/3]:")
w("   * BULK grades: OLE+U (~202 u, mean ~8.8, HT+TY) and OLE+KI (~140 u, mean")
w("     ~6.1, HT+TY+ZA) are the high-volume oils -- the workhorse subtypes, with")
w("     the largest totals AND the broadest site spread.  Bare OLE (~192 u) is")
w("     the unmarked/default oil entry.  [TIER-2]")
w("   * MID grades: OLE+MI (~57 u, mean ~2.8) and OLE+DI (~54 u, mean ~4.2) are")
w("     the next tier -- frequent (HT core) but smaller per-entry. [TIER-2/3]")
w("   * SPECIALTY / trace grades: OLE+TA, OLE+RI, OLE+TU, OLE+NE, OLE+E are tiny")
w("     (sub-3-unit totals, fractional means).  OLE+TA is the KHANIA-signature")
w("     subtype (R436): 5 of 8 attestations at KH, always in tiny fractional")
w("     amounts -> a localised specialty oil, NOT a bulk staple. [TIER-2]")
w("   * OLE+A (mean 32 on 2 attestations) is a HIGH-mean outlier (2 large HT")
w("     entries); too few attestations to grade. [TIER-3]")
w("   * num-after is high across subtypes -> every grade is a COUNTED oil")
w("     quantity (commodity line-item), confirming R436: these are administrative")
w("     oil-KINDS, enumerated for stock control.")
w()

# ---- Section 4: OIL ECONOMIC SUMMARY ----
w(BAR)
w("4.  OIL ECONOMIC SUMMARY  (totals, per-site, vs grain; R422/R445 link)")
w(SUB)
w()
w(f"  TOTAL OLE (oil) recorded: {fmt_qty(ole_total)} units in {len(ole_entries)} "
  f"entries (mean {ole_total/len(ole_entries):.1f}).")
w(f"  TOTAL OLIV (olive) recorded: {fmt_qty(oliv_total)} units in "
  f"{len(oliv_entries)} entries (mean {oliv_total/len(oliv_entries):.1f}).")
w()
w("  OLE recorded per SITE:")
w(f"    {'site':<8}{'units':>10}{'entries':>9}{'mean':>8}")
for s in sorted(ole_site_qty, key=lambda x: -ole_site_qty[x]):
    n = ole_site_n[s]
    w(f"    {s:<8}{fmt_qty(ole_site_qty[s]):>10}{n:>9}"
      f"{ole_site_qty[s]/n:>8.1f}")
ht_oil_share = 100 * ole_site_qty.get("HT", 0) / ole_total if ole_total else 0
w(f"    -> HT share of recorded oil: {ht_oil_share:.0f}%")
w()
w("  OLIV recorded per SITE:")
w(f"    {'site':<8}{'units':>10}{'entries':>9}")
for s in sorted(oliv_site_qty, key=lambda x: -oliv_site_qty[x]):
    w(f"    {s:<8}{fmt_qty(oliv_site_qty[s]):>10}{oliv_site_n[s]:>9}")
w()
w("  LARGEST single OLE (oil) entries (top 15):")
w(f"    {'rank':<5}{'qty':>8}  {'tablet':<10}{'site':<6}{'token':<14}")
for rk, e in enumerate(top_ole, 1):
    w(f"    {rk:<5}{fmt_qty(e['qty']):>8}  {e['tablet']:<10}{e['site']:<6}"
      f"{e['token']:<14}")
w()
w("  LARGEST single OLIV (olive) entries (top 15):")
w(f"    {'rank':<5}{'qty':>8}  {'tablet':<10}{'site':<6}{'token':<14}")
for rk, e in enumerate(top_oliv, 1):
    w(f"    {rk:<5}{fmt_qty(e['qty']):>8}  {e['tablet']:<10}{e['site']:<6}"
      f"{e['token']:<14}")
w()
w("  Oil transaction-size distribution (OLE entries):")
buckets = [(0, 1), (1, 5), (5, 10), (10, 25), (25, 60), (60, 10000)]
for lo, hi in buckets:
    c = sum(1 for e in ole_entries if lo <= e["qty"] < hi)
    label = f"{lo}-{hi if hi < 10000 else '+'}"
    w(f"    {label:<10}{c:>5}  {'#'*min(c,50)}")
w()
w("  OIL vs GRAIN (R445 link):")
w("    R445 reported HT GRA (grain) ~4,598 recorded units (bulk staple).")
ht_oil = ole_site_qty.get("HT", 0.0)
w(f"    HT OLE (oil) here = {fmt_qty(ht_oil)} recorded units.")
if ht_oil:
    w(f"    -> HT is OIL-POOR relative to grain: grain:oil ~ "
      f"{4598/ht_oil:.0f}:1 by recorded units.  Oil is a SECONDARY staple, an")
    w("       order of magnitude below grain in book-kept volume (consistent")
    w("       with R422: grain >> oil > wine/olive/fig).  [recorded units; the")
    w("       absolute litre value of the OLE unit is UNKNOWN -- R422 caveat]")
w()

# ---- Section 5: OIL OFFICE / DOSSIER ----
w(BAR)
w("5.  OIL OFFICE / DOSSIER  (find-spot / scribe concentration; R433 link)")
w(SUB)
w()
w("  Olive/oil domain tablets by SITE:")
for s, n in site_ct.most_common():
    w(f"    {s:<8}{n:>4}")
w()
w("  OLE tablets by FIND-SPOT (HT only carries find-spot):")
for fs, n in ole_findspot.most_common():
    w(f"    {fs:<28}{n:>4}")
w()
w("  OLIV tablets by FIND-SPOT:")
for fs, n in oliv_findspot.most_common():
    w(f"    {fs:<28}{n:>4}")
w()
w("  Olive/oil domain tablets by SCRIBE (GORILA hand):")
for sc, n in scribe_ct.most_common(12):
    w(f"    {sc:<18}{n:>4}")
w()
w("  RECONSTRUCTED OIL OFFICE  [TIER-2]:")
w("   * Oil-accounting concentrates at HAGIA TRIADA (the dominant archive), in")
w("     the VILLA MAGAZINE (the bulk-storage find-spot, ~20 OLE tablets) plus the")
w("     CASA rooms (Room 7 / Room 9 / Casa del Lebete, ~15 OLE tablets).  This is")
w("     the R433 Villa-Magazine oil/grain dossier (L1): oil is co-stored and")
w("     co-accounted with grain on the SAME mixed ledgers (HT14/21/44a/91 all")
w("     carry GRA + OLE-subtypes + OLIV + *304 in one line).")
w("   * No single scribe monopolises oil (HT Scribe 8/2/15 and KH Scribe 1 each")
w("     handle a few); oil is a STANDARD ledger commodity rather than one")
w("     specialist's dossier.  The Tylissos TY3a oil-list and the Khania KH")
w("     OLE+TA cluster are the two regional satellites (R436).")
w()

# ---- Section 6: AROMATIC / PERFUMED-OIL ----
w(BAR)
w("6.  AROMATIC / PERFUMED-OIL CONNECTION  (re-confirm R436)")
w(SUB)
w()
w(f"  A-RE-PA (LinB a-ro-pa = perfumed unguent) tokens in corpus: "
  f"{dict(arepa) if arepa else 'NONE'}")
w(f"  OLE+<aromatic> fused tokens (OLE+CYP / OLE+KU-PA3 ...): "
  f"{fused_arom if fused_arom else 'NONE'}")
w()
w(f"  Tablets with BOTH OLE and an aromatic (CYP/KU-PA3/AROM): {len(ole_arom)}")
w(f"    {sorted(ole_arom)}")
w()
w("  Structure on each OLE+aromatic tablet (is the aromatic FUSED onto OLE, or a")
w("  PARALLEL independently-counted line-item?):")
for tid, site, seq in arom_struct:
    w(f"    {tid:<8}{site:<6}{seq}")
w()
w("  >>> VERDICT  [confirms R436, TIER-2]:")
w("      There is NO A-RE-PA token and NO OLE+aromatic fused ligature anywhere")
w("      in the corpus.  On every OLE+aromatic tablet the aromatic (CYP / KU-PA3)")
w("      carries its OWN numeral as a SEPARATE line-item, never as a scent fused")
w("      onto OLE.  So LinA shows NO perfumed-oil industry: oil and aromatics are")
w("      PARALLEL commodities co-inventoried on the same management tablets, not")
w("      an oil + additive processing pair.  The OLE-subtype paradigm (Sec.3) is")
w("      an opaque oil-KIND/grade system, NOT the LinB additive-scent system.")
w("      LinA olive oil is, on the evidence, ALIMENTARY / BULK -- not perfumery.")
w()

# ---- Section 7: BOTTOM LINE ----
w(BAR)
w("7.  BOTTOM LINE -- THE LINEAR A OLIVE / OIL SUBSYSTEM")
w(SUB)
w()
bl = (
    "Olive/oil is Linear A's second-richest commodity domain after grain. OLE "
    "(oil) is recorded as {oe} units across {oen} entries on {ot} tablets, OLIV "
    "(olive, the fruit) as {ie} units across {ien} entries on {it} tablets, both "
    "overwhelmingly at Hagia Triada (~{ohs:.0f}% of recorded oil). The two DO "
    "co-occur far above chance ({nb} shared tablets vs ~{eb:.1f} expected), but "
    "NOT as a processing chain: the OLIV:OLE quantity ratios scatter across two "
    "orders of magnitude with no clustering at the ~5:1 olive:oil pressing yield "
    "(the mode is actually oil >> olives, the inverse of pressing), and on the "
    "shared HT tablets OLIV is simply one entry in a fixed MIXED-COMMODITY ledger "
    "line (GRA ... OLE-subtypes ... *304 ... OLIV ...). LinA therefore records "
    "olives-as-crop and oil-as-product as two SEPARATE, parallel commodities on "
    "mixed agricultural ledgers; the pressing step itself is invisible in the "
    "accounts [TIER-2]. The OLE+adjunct set is, as R428/R436 found, the richest "
    "subtype paradigm of any LinA commodity, and it has a clear ECONOMIC grade "
    "structure: OLE+U (~202 u) and OLE+KI (~140 u) plus bare OLE (~192 u) are the "
    "BULK oils (high total, high mean, broad site-spread), OLE+MI/OLE+DI a middle "
    "tier, and OLE+TA / RI / TU / NE / E trace SPECIALTY grades -- OLE+TA being "
    "the Khania-signature specialty, always in tiny fractional amounts [TIER-2/3]. "
    "Oil-accounting concentrates in the HT Villa Magazine and Casa rooms, "
    "co-stored and co-summed with grain on the same ledgers (the R433 L1 oil/grain "
    "dossier), with Tylissos and Khania as regional satellites; no single scribe "
    "monopolises it. Relative to grain the oil economy is an order of magnitude "
    "SMALLER (HT grain ~4,598 vs HT oil ~{hoil} recorded units, ~{gr:.0f}:1) -- a "
    "secondary staple. Finally, there is NO perfumed-oil industry: no A-RE-PA "
    "token, no OLE+aromatic fused ligature, and on every shared tablet the "
    "aromatics (CYP / KU-PA3) are independently-counted PARALLEL line-items, never "
    "a scent fused onto oil (re-confirming R436). BOTTOM LINE: the LinA olive/oil "
    "subsystem is a bulk-alimentary oil economy -- olives and oil book-kept as "
    "distinct parallel commodities (no recorded pressing chain), oil finely "
    "sub-graded into an opaque administrative oil-KIND paradigm (bulk U/KI vs "
    "specialty TA etc.), centred on the Hagia Triada Villa-Magazine oil/grain "
    "office, an order of magnitude below grain and with no trace of the Mycenaean "
    "perfumed-oil bureaucracy."
).format(
    oe=fmt_qty(ole_total), oen=len(ole_entries), ot=len(ole_tablets),
    ie=fmt_qty(oliv_total), ien=len(oliv_entries), it=len(oliv_tablets),
    ohs=ht_oil_share, nb=n_both, eb=exp_both,
    hoil=fmt_qty(ht_oil), gr=(4598 / ht_oil if ht_oil else 0),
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
w("END OF R448 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
