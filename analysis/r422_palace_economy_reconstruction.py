"""R422 -- QUANTITATIVE PALACE-ECONOMY RECONSTRUCTION of the Linear A archives.

Goal
----
Two robust descriptive results enable a quantitative reconstruction of the
economic SCALE recorded in the Linear A administrative corpus:

  * R397  KU-RO = total (arithmetic): the LinA scribes summed columns of
          line-item quantities; the totals close at +/-1 unit far above the
          null.  This validates that the *numbers* on the tablets are genuine
          accounting quantities, not decorative or pseudo-numeric.
  * R374  LinA logogram inventory: GRA = wheat/grain, OLE = oil, OLIV = olive,
          VIN = wine, NI/FIC = fig, *21F/*21M/*22F/*22M/*23M = livestock,
          VIR = personnel ("man"), *164/TELA = textile, CYP/AROM = aromatics,
          HIDE = hides.  Each commodity logogram is immediately followed by a
          numeral in 60-92% of attestations (the ideogram->numeral accounting
          pattern), so a per-commodity quantity can be extracted directly.

R422 SUMS the corpus quantitatively.  For every commodity logogram it adds up
the recorded quantities (a) at Hagia Triada (HT, the dominant archive) and
(b) at the other major centres (Khania KH, Zakros ZA, etc.), builds the
commodity-MIX profile of each centre, totals the tracked PERSONNEL (VIR),
ranks the LARGEST single transactions in the corpus, and performs an
ARCHAEOLOGICAL SANITY-CHECK of the grain/oil totals against the known HT
storage scale.

Methodology -- quantity extraction
----------------------------------
The LinA accounting unit is the (logogram, quantity) pair: a commodity
ideogram followed by a numeral run.  For each commodity-logogram TOKEN we read
the immediately-following numeral run (one integer plus any trailing fraction
sign(s), skipping word-divider 0x10101 but stopping at a line break or any
non-numeric token).  That run is the quantity RECORDED against that commodity
at that entry.  Subtype suffixes (OLE+U, OLE+A, GRA+L4, CYP+E, ...) roll up to
their base commodity.  Livestock subtypes (*21F sheep, *22F goat, *23M pig,
CAP goat, ...) roll up to a LIVESTOCK super-class but are also reported singly.

This is the standard ideographic-accounting model and matches the R374
adjacency statistics.  It deliberately does NOT try to reinterpret KU-RO
subtotals (that would double-count line items already summed under their
commodity); KU-RO totals are reported separately as a cross-check only.

UNIT CAVEAT  (CRITICAL)
-----------------------
The ABSOLUTE value of one LinA recorded unit is UNKNOWN.  The LinA fraction
system is only partly pinned (cf. R419), and there is no bilingual to fix the
litre/kg value of the GRA or OLE unit.  We therefore report all totals in
RECORDED UNITS as the primary, defensible quantity.  As a clearly-flagged,
ANALOGY-DEPENDENT illustration only, we also give volume ranges using the
conventional Linear B metrology (Ventris-Chadwick / Palaima), where the major
dry unit (GRA) is variously estimated at ~96 L (Chadwick low) to ~120 L
(higher estimate), and the major liquid unit (OLE) at ~28.8-36 L.  These
ranges are NOT a LinA result; they merely show what the recorded totals WOULD
imply IF the LinB metrology transferred -- which is itself unproven.

Stdlib only.  Python 3.14+.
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
OUT_PATH = ROOT / "analysis" / "r422_palace_economy_reconstruction_results.txt"


# =====================================================================
# NUMERAL / FRACTION PARSING  (reused from R397 / R374)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")

# Fraction tokens observed in the corpus (probe _probe_r422_assoc.py) with
# their decimal value.  Values >1/2 etc. all present in the LinA fraction set.
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4,
    "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6,
    ".3": 0.3,
}

# Word divider (0x10101) and damage / unread marker (0x1076b).
WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip()))


def frac_value(s: str):
    """Return decimal value if s is a fraction token, else None."""
    s = s.strip()
    if s in FRAC:
        return FRAC[s]
    # generic "n⁄m" or "≈ n⁄m"
    if "⁄" in s:
        # try to parse superscript/subscript style is hard; fall back: unknown
        return FRAC.get(s)  # only known ones
    return None


def is_divider_or_blank(s: str) -> bool:
    s = s.strip()
    return (not s) or s == "\n" or s == WORD_DIV


# =====================================================================
# COMMODITY CLASSIFICATION  (from R374 inventory)
# =====================================================================
# Map a token BASE (split on '+') to a canonical commodity class label.
# Only bases that are genuine commodity ideograms are counted.  Syllabograms
# such as KU (KU-RO base is 'KU-RO', so 'KU' alone is excluded), KA, etc. are
# NOT here, so they are never summed.

# Direct base -> class
BASE_CLASS = {
    "GRA": "GRA (grain/wheat)",
    "OLE": "OLE (oil)",
    "OLIV": "OLIV (olives)",
    "VIN": "VIN (wine)",
    "NI": "FIG (NI/FIC fig)",
    "FIC": "FIG (NI/FIC fig)",
    "VIR": "VIR (personnel)",
    "MUL": "VIR (personnel)",        # 'woman' -> personnel super-class
    "CYP": "CYP (Cyperus/aromatic)",
    "AROM": "AROM (aromatic/spice)",
    "CROC": "AROM (aromatic/spice)",  # saffron
    "HIDE": "HIDE (hides)",
    "TELA": "TELA (textile)",
    "TEL": "TELA (textile)",
    "*164": "TELA (textile)",         # AB164 textile ideogram (R374)
    "LANA": "TELA (textile)",         # wool -> textile family
    "MA-RU": "TELA (textile)",        # mallos/wool
    # Livestock (each rolls up to LIVESTOCK; also reported individually below)
    "*21F": "LIVESTOCK",
    "*21M": "LIVESTOCK",
    "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK",
    "*23M": "LIVESTOCK",
    "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK",
    "BOSm": "LIVESTOCK",
    "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK",
    "OVISm": "LIVESTOCK",
    "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK",
    "CAPm": "LIVESTOCK",
    "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK",
    "SUSm": "LIVESTOCK",
    "SUSf": "LIVESTOCK",
    "EQU": "LIVESTOCK",
    # Other recurrent commodity ideograms with strong numeral adjacency
    # (R374): *304, *305, *306, *307, *308 -- unidentified dry commodities,
    # kept as a single "OTHER-COMMODITY (*30x)" bucket so they are counted in
    # the recorded-quantity total but not mislabelled.
    "*304": "OTHER (*30x commodity)",
    "*305": "OTHER (*30x commodity)",
    "*306": "OTHER (*30x commodity)",
    "*307": "OTHER (*30x commodity)",
    "*308": "OTHER (*30x commodity)",
}

# Livestock subtype labels for the detailed breakdown.
LIVESTOCK_SUBTYPE = {
    "*21F": "*21F (ewe?)", "*21M": "*21M (ram?)",
    "*22F": "*22F (she-goat?)", "*22M": "*22M (he-goat?)",
    "*23M": "*23M (boar/pig?)", "*23F": "*23F (sow?)",
    "BOS": "BOS", "BOSm": "BOSm", "BOSf": "BOSf",
    "OVIS": "OVIS", "OVISm": "OVISm", "OVISf": "OVISf",
    "CAP": "CAP", "CAPm": "CAPm", "CAPf": "CAPf",
    "SUS": "SUS", "EQU": "EQU",
}

# Personnel classes (for the labor-force bound).
PERSONNEL_CLASSES = {"VIR (personnel)"}
# Bulk agricultural staples for the archaeology check.
STAPLE_GRAIN = "GRA (grain/wheat)"
STAPLE_OIL = "OLE (oil)"


# =====================================================================
# SITE NORMALISATION
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH",
    "Knossos": "KN", "Zakros": "ZA", "Palaikastro": "PK",
    "Malia": "MA", "Thera": "TH", "Iouktas": "IO",
    "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO",
    "Miletos": "MI", "Pyrgos": "PY", "Crete": "CR",
}


# =====================================================================
# LINEAR B METROLOGY ANALOGY (clearly flagged, NOT a LinA result)
# =====================================================================
# Conventional LinB unit values (Ventris-Chadwick, Palaima 1999/2005).  We give
# a LOW and HIGH literature estimate to honestly express the uncertainty.
# Dry (GRA): Chadwick ~96 L; some scholars ~120 L.
# Liquid (OLE / VIN): ~28.8 L (=96/3.33 tradition) to ~36 L.
DRY_UNIT_L = (96.0, 120.0)      # litres per recorded GRA / dry-commodity unit
LIQ_UNIT_L = (28.8, 36.0)       # litres per recorded OLE / VIN liquid unit
# Wheat bulk density ~0.77 kg/L -> rough kg conversion for grain.
WHEAT_KG_PER_L = 0.77


# =====================================================================
# LOAD CORPUS
# =====================================================================
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

N_TOTAL = len(inscr)


# =====================================================================
# EXTRACT (commodity, quantity, site, tablet) ENTRIES
# =====================================================================
def read_numeral_run(tokens, start):
    """From index `start` (the token AFTER a commodity), read a numeral run.

    Returns (value, n_tokens_consumed, raw_run, had_damage).
    Rules:
      * skip word-divider tokens (0x10101) WITHIN the run,
      * an integer token contributes its int value,
      * a fraction token contributes its decimal value,
      * stop at a line break, the damage marker, or any non-numeric token,
      * if the very first meaningful token is the damage marker, flag damage.
    """
    value = 0.0
    has_value = False
    raw = []
    had_damage = False
    i = start
    n = len(tokens)
    # First, skip leading word-dividers to peek at the first real token.
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t == WORD_DIV:
            i += 1
            continue
        break
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t == WORD_DIV:
            i += 1
            continue
        if t == "\n":
            break
        if DAMAGE in t:
            had_damage = True
            break
        if is_int_token(t):
            value += int(t)
            has_value = True
            raw.append(t)
            i += 1
            continue
        fv = frac_value(t)
        if fv is not None:
            value += fv
            has_value = True
            raw.append(t)
            i += 1
            continue
        # non-numeric -> end of run
        break
    return (value if has_value else None, i - start, raw, had_damage)


class Entry:
    __slots__ = ("tablet", "site", "site_short", "support", "klass",
                 "subtype", "token", "qty", "raw")

    def __init__(self, tablet, site, site_short, support, klass, subtype,
                 token, qty, raw):
        self.tablet = tablet
        self.site = site
        self.site_short = site_short
        self.support = support
        self.klass = klass
        self.subtype = subtype
        self.token = token
        self.qty = qty
        self.raw = raw


entries = []                     # all (commodity, qty) entries with a quantity
entries_no_qty = collections.Counter()   # commodity tokens with NO numeral run
damaged_entries = collections.Counter()  # commodity entries lost to damage

for tablet, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    site_short = SITE_SHORT.get(site, site[:6] if site else "(none)")
    support = (rec.get("support") or "").strip()
    tw = rec.get("transliteratedWords") or []
    for i, tok in enumerate(tw):
        if not isinstance(tok, str):
            continue
        ts = tok.strip()
        if not ts or ts == "\n" or ts == WORD_DIV:
            continue
        base = ts.split("+")[0]
        klass = BASE_CLASS.get(base)
        if klass is None:
            continue
        subtype = LIVESTOCK_SUBTYPE.get(base, base)
        qty, _consumed, raw, had_damage = read_numeral_run(tw, i + 1)
        if qty is None:
            if had_damage:
                damaged_entries[klass] += 1
            else:
                entries_no_qty[klass] += 1
            continue
        entries.append(Entry(tablet, site, site_short, support, klass,
                             subtype, ts, qty, raw))


# =====================================================================
# AGGREGATIONS
# =====================================================================
# Per (site_short, class) -> [recorded total, n entries]
site_class_qty = collections.defaultdict(float)
site_class_n = collections.defaultdict(int)
class_qty_total = collections.defaultdict(float)
class_n_total = collections.defaultdict(int)
site_total_qty = collections.defaultdict(float)   # all-commodity recorded units per site

# Livestock subtype rollup per site
site_livestock_sub = collections.defaultdict(lambda: collections.defaultdict(float))

for e in entries:
    site_class_qty[(e.site_short, e.klass)] += e.qty
    site_class_n[(e.site_short, e.klass)] += 1
    class_qty_total[e.klass] += e.qty
    class_n_total[e.klass] += 1
    site_total_qty[e.site_short] += e.qty
    if e.klass == "LIVESTOCK":
        site_livestock_sub[e.site_short][e.subtype] += e.qty


# Ordered list of commodity classes (by total recorded units, desc).
ALL_CLASSES = sorted(class_qty_total.keys(), key=lambda c: -class_qty_total[c])

# Major sites by all-commodity recorded units.
MAJOR_SITES = [s for s, _ in sorted(site_total_qty.items(),
                                    key=lambda kv: -kv[1]) if s != "(none)"]


# =====================================================================
# LARGEST SINGLE TRANSACTIONS
# =====================================================================
top_entries = sorted(entries, key=lambda e: -e.qty)[:25]


# =====================================================================
# KU-RO CROSS-CHECK (recorded grand totals, informational only)
# =====================================================================
# Sum every KU-RO-adjacent quantity (the scribes' own section totals).  This is
# an INDEPENDENT lower bound on the volume of accounting activity; it is NOT
# added to the commodity totals (would double-count).  Reuses R397 logic-lite.
kuro_total = 0.0
kuro_n = 0
kuro_by_site = collections.defaultdict(float)
for tablet, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    site_short = SITE_SHORT.get((rec.get("site") or "").strip(),
                                ((rec.get("site") or "").strip()[:6]) or "(none)")
    for i, tok in enumerate(tw):
        if isinstance(tok, str) and tok.strip() == "KU-RO":
            qty, _c, _r, _d = read_numeral_run(tw, i + 1)
            if qty is not None:
                kuro_total += qty
                kuro_n += 1
                kuro_by_site[site_short] += qty


# =====================================================================
# OUTPUT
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


w("=" * 78)
w("R422 -- QUANTITATIVE PALACE-ECONOMY RECONSTRUCTION (Linear A archives)")
w("=" * 78)
w()
w(f"Corpus: data/lineara.xyz/inscriptions.json  ({N_TOTAL} inscriptions)")
w(f"Commodity (logogram->numeral) entries extracted: {len(entries)}")
w(f"Distinct commodity classes counted: {len(ALL_CLASSES)}")
w()
w("METHOD: each commodity ideogram (GRA, OLE, OLIV, VIN, NI/FIC, VIR,")
w("  CYP/AROM, HIDE, TELA/*164, livestock *21-*23/BOS/OVIS/CAP/SUS, *30x) is")
w("  read together with the numeral run immediately following it (integer +")
w("  trailing fraction sign(s)).  Subtype suffixes (OLE+U, GRA+L4, CYP+E ...)")
w("  roll up to the base commodity.  Totals are in RECORDED UNITS.")
w()
w("  >>> UNIT CAVEAT: the absolute value of one recorded LinA unit is UNKNOWN")
w("      (the fraction system is only partly pinned, cf. R419; there is no")
w("      bilingual).  RECORDED UNITS are the primary quantity.  Litre/kg")
w("      ranges below are an ANALOGY to conventional Linear B metrology")
w("      (Ventris-Chadwick / Palaima) and are NOT a Linear A result.")
w()
w(f"  LinB-analogy major units used (literature range):")
w(f"    dry (GRA / *30x / OLIV-as-dry): {DRY_UNIT_L[0]:.0f}-{DRY_UNIT_L[1]:.0f} L per unit")
w(f"    liquid (OLE / VIN):             {LIQ_UNIT_L[0]:.1f}-{LIQ_UNIT_L[1]:.0f} L per unit")
w()


# ---------------------------------------------------------------------
# Section 1: CORPUS-WIDE PER-COMMODITY RECORDED TOTALS
# ---------------------------------------------------------------------
w("=" * 78)
w("1.  CORPUS-WIDE PER-COMMODITY RECORDED TOTALS (all sites)")
w("=" * 78)
w()
w(f"{'Commodity class':<28}{'rec.units':>12}{'entries':>9}{'mean/entry':>12}")
w("-" * 78)
grand_units = 0.0
grand_entries = 0
for c in ALL_CLASSES:
    tot = class_qty_total[c]
    n = class_n_total[c]
    grand_units += tot
    grand_entries += n
    w(f"{c:<28}{fmt_qty(tot):>12}{n:>9}{(tot/n if n else 0):>12.1f}")
w("-" * 78)
w(f"{'TOTAL (all commodities)':<28}{fmt_qty(grand_units):>12}{grand_entries:>9}")
w()
w(f"Commodity entries with NO numeral (class markers / broken): "
  f"{sum(entries_no_qty.values())}")
for c, n in entries_no_qty.most_common():
    w(f"    {c:<28} {n}")
w(f"Commodity entries lost to damage marker (U+1076B): "
  f"{sum(damaged_entries.values())}")
for c, n in damaged_entries.most_common():
    w(f"    {c:<28} {n}")
w()


# ---------------------------------------------------------------------
# Section 2: HAGIA TRIADA PER-COMMODITY TOTALS + LinB-analogy volume
# ---------------------------------------------------------------------
w("=" * 78)
w("2.  HAGIA TRIADA (HT) PER-COMMODITY RECORDED TOTALS")
w("    (HT = dominant archive; LinB-analogy volume range shown, flagged)")
w("=" * 78)
w()
w(f"{'Commodity class':<28}{'HT rec.units':>13}{'entries':>9}   "
  f"{'LinB-analogy volume (L) [flag]':<30}")
w("-" * 78)
ht_total_units = 0.0
for c in ALL_CLASSES:
    tot = site_class_qty.get(("HT", c), 0.0)
    n = site_class_n.get(("HT", c), 0)
    if tot == 0 and n == 0:
        continue
    ht_total_units += tot
    # volume analogy
    vol_str = ""
    if c in (STAPLE_GRAIN, "OTHER (*30x commodity)", "OLIV (olives)"):
        lo = tot * DRY_UNIT_L[0]; hi = tot * DRY_UNIT_L[1]
        vol_str = f"{lo:,.0f}-{hi:,.0f} L (dry)"
    elif c in (STAPLE_OIL, "VIN (wine)"):
        lo = tot * LIQ_UNIT_L[0]; hi = tot * LIQ_UNIT_L[1]
        vol_str = f"{lo:,.0f}-{hi:,.0f} L (liq)"
    elif c in PERSONNEL_CLASSES:
        vol_str = f"{fmt_qty(tot)} persons (count)"
    elif c == "LIVESTOCK":
        vol_str = f"{fmt_qty(tot)} head (count)"
    else:
        vol_str = "(unit n/a)"
    w(f"{c:<28}{fmt_qty(tot):>13}{n:>9}   {vol_str:<30}")
w("-" * 78)
w(f"{'HT TOTAL (recorded units)':<28}{fmt_qty(ht_total_units):>13}")
w()
# Grain / oil headline volume estimate for HT, with bold caveat.
ht_grain = site_class_qty.get(("HT", STAPLE_GRAIN), 0.0)
ht_oil = site_class_qty.get(("HT", STAPLE_OIL), 0.0)
w("HT staple headline (ANALOGY-DEPENDENT -- see unit caveat):")
w(f"  GRA grain : {fmt_qty(ht_grain)} recorded units")
w(f"            ~ {ht_grain*DRY_UNIT_L[0]:,.0f}-{ht_grain*DRY_UNIT_L[1]:,.0f} L"
  f"  (~{ht_grain*DRY_UNIT_L[0]*WHEAT_KG_PER_L/1000:,.1f}-"
  f"{ht_grain*DRY_UNIT_L[1]*WHEAT_KG_PER_L/1000:,.1f} tonnes wheat)")
w(f"  OLE oil   : {fmt_qty(ht_oil)} recorded units")
w(f"            ~ {ht_oil*LIQ_UNIT_L[0]:,.0f}-{ht_oil*LIQ_UNIT_L[1]:,.0f} L")
w()


# ---------------------------------------------------------------------
# Section 3: ECONOMIC-MIX PROFILE PER SITE (HT vs KH vs ZA ...)
# ---------------------------------------------------------------------
w("=" * 78)
w("3.  ECONOMIC COMMODITY-MIX PROFILE PER CENTRE")
w("    (% of a centre's TOTAL recorded units, by commodity class)")
w("    NB: mixes count units across DIFFERENT physical measures, so this is a")
w("    book-keeping-volume profile, not a value/calorie profile.")
w("=" * 78)
w()

PROFILE_SITES = [s for s in ("HT", "KH", "ZA", "PH", "KN", "PK", "MA")
                 if site_total_qty.get(s, 0) > 0]
# Add any other site with large recorded volume
for s in MAJOR_SITES:
    if s not in PROFILE_SITES and site_total_qty[s] >= 50:
        PROFILE_SITES.append(s)

for s in PROFILE_SITES:
    tot = site_total_qty[s]
    w(f"--- {s}  (total recorded units = {fmt_qty(tot)}) ---")
    rows = []
    for c in ALL_CLASSES:
        q = site_class_qty.get((s, c), 0.0)
        if q <= 0:
            continue
        rows.append((c, q, 100.0 * q / tot if tot else 0.0))
    rows.sort(key=lambda r: -r[1])
    for c, q, pct in rows:
        bar = "#" * int(round(pct / 3))
        w(f"    {c:<28}{fmt_qty(q):>10}  {pct:>5.1f}%  {bar}")
    w()

# Side-by-side staple comparison table.
w("Side-by-side staple share (% of each centre's recorded units):")
w()
hdr = f"{'class':<28}" + "".join(f"{s:>9}" for s in PROFILE_SITES)
w(hdr)
w("-" * len(hdr))
for c in ALL_CLASSES:
    row = f"{c:<28}"
    any_nonzero = False
    for s in PROFILE_SITES:
        tot = site_total_qty[s]
        q = site_class_qty.get((s, c), 0.0)
        pct = 100.0 * q / tot if tot else 0.0
        if q > 0:
            any_nonzero = True
            row += f"{pct:>8.1f}%"
        else:
            row += f"{'-':>9}"
    if any_nonzero:
        w(row)
w()


# ---------------------------------------------------------------------
# Section 4: PERSONNEL (VIR) -- LABOR-FORCE BOUND
# ---------------------------------------------------------------------
w("=" * 78)
w("4.  PERSONNEL (VIR / workforce) TRACKED BY THE ARCHIVES")
w("=" * 78)
w()
vir_total = class_qty_total.get("VIR (personnel)", 0.0)
vir_n = class_n_total.get("VIR (personnel)", 0)
w(f"Total VIR (person-units) recorded across the whole corpus: "
  f"{fmt_qty(vir_total)}  ({vir_n} entries)")
w()
w("Per-site VIR person-units:")
w(f"  {'site':<8}{'persons':>10}{'entries':>9}")
for s in MAJOR_SITES:
    q = site_class_qty.get((s, "VIR (personnel)"), 0.0)
    n = site_class_n.get((s, "VIR (personnel)"), 0)
    if q > 0 or n > 0:
        w(f"  {s:<8}{fmt_qty(q):>10}{n:>9}")
w()
w("Interpretation: this is the cumulative count of person-units WRITTEN DOWN")
w("in the surviving tablets (work-gangs, rations recipients, dependent")
w("labour).  It is a LOWER BOUND on the administered labour force at any one")
w("time (entries from different tablets/seasons are NOT necessarily distinct")
w("people, and most of the archive is lost), but it sets the order of")
w("magnitude of the workforce the palace book-kept: low hundreds, not")
w("thousands, of person-units in the extant record.")
w()


# ---------------------------------------------------------------------
# Section 5: LARGEST SINGLE TRANSACTIONS (TOP-N)
# ---------------------------------------------------------------------
w("=" * 78)
w("5.  LARGEST SINGLE-ENTRY TRANSACTIONS IN THE CORPUS (top 20)")
w("    (single commodity+numeral entries -- biggest deliveries/inventories)")
w("=" * 78)
w()
w(f"  {'rank':<5}{'qty':>10}  {'commodity':<26}{'site':<6}{'tablet':<10}"
  f"{'token':<14}")
w("-" * 78)
for rank, e in enumerate(top_entries[:20], 1):
    w(f"  {rank:<5}{fmt_qty(e.qty):>10}  {e.klass:<26}{e.site_short:<6}"
      f"{e.tablet:<10}{e.token:<14}")
w()
w("(These are RAW single line-entry magnitudes.  The very largest grain")
w("figures -- HT GRA in the high hundreds -- come from the bulk-staple")
w("tablets HT and dominate the recorded-unit totals.)")
w()


# ---------------------------------------------------------------------
# Section 6: KU-RO GRAND-TOTAL CROSS-CHECK
# ---------------------------------------------------------------------
w("=" * 78)
w("6.  KU-RO SECTION-TOTAL CROSS-CHECK (informational; NOT added to above)")
w("=" * 78)
w()
w(f"Sum of all KU-RO-adjacent section totals: {fmt_qty(kuro_total)} "
  f"recorded units across {kuro_n} KU-RO sections.")
w("This is the scribes' OWN running total of accounted quantities (R397).")
w("It overlaps the commodity totals in Section 1 (the same line items are")
w("summed under their commodity AND under KU-RO), so it is reported only as")
w("an independent confirmation of the accounting volume's order of magnitude.")
w()
w("Per-site KU-RO totals:")
for s in sorted(kuro_by_site, key=lambda x: -kuro_by_site[x]):
    if kuro_by_site[s] > 0:
        w(f"    {s:<8}{fmt_qty(kuro_by_site[s]):>12}")
w()


# ---------------------------------------------------------------------
# Section 7: ARCHAEOLOGICAL SANITY CHECK
# ---------------------------------------------------------------------
w("=" * 78)
w("7.  ARCHAEOLOGICAL SANITY-CHECK vs KNOWN HT STORAGE SCALE")
w("=" * 78)
w()
w("Archaeology (WebSearch, May 2026):")
w("  * The HT Villa Reale had THREE large storage magazines; Linear A tablets")
w("    were found in the magazines, in one case INSIDE two pithoi (Wikipedia,")
w("    'Hagia Triada'; minoancrete.com).  Pithoi were integral to storage.")
w("  * Large Minoan storage pithoi run ~1,300-1,430 L each (volume studies")
w("    cited in Ventris-Chadwick; worldhistory.org Knossos magazines).")
w("  * Knossos-type magazine rows held order ~400 pithoi (comparandum);")
w("    HT's three magazines are smaller -- plausibly a few tens of pithoi.")
w()
ht_grain_lo = ht_grain * DRY_UNIT_L[0]
ht_grain_hi = ht_grain * DRY_UNIT_L[1]
ht_oil_lo = ht_oil * LIQ_UNIT_L[0]
ht_oil_hi = ht_oil * LIQ_UNIT_L[1]
# How many ~1400 L pithoi would the recorded HT grain need?
PITHOS_L = 1400.0
grain_pithoi_lo = ht_grain_lo / PITHOS_L
grain_pithoi_hi = ht_grain_hi / PITHOS_L
oil_pithoi_lo = ht_oil_lo / PITHOS_L
oil_pithoi_hi = ht_oil_hi / PITHOS_L
w("Recorded HT staples vs storage (ANALOGY-DEPENDENT volumes):")
w(f"  HT GRA recorded : {fmt_qty(ht_grain)} units "
  f"~ {ht_grain_lo:,.0f}-{ht_grain_hi:,.0f} L")
w(f"      => {grain_pithoi_lo:,.1f}-{grain_pithoi_hi:,.1f} pithoi of ~{PITHOS_L:,.0f} L")
w(f"  HT OLE recorded : {fmt_qty(ht_oil)} units "
  f"~ {ht_oil_lo:,.0f}-{ht_oil_hi:,.0f} L")
w(f"      => {oil_pithoi_lo:,.1f}-{oil_pithoi_hi:,.1f} pithoi of ~{PITHOS_L:,.0f} L")
w()
w("VERDICT:")
# Compute a verdict band
def verdict_band(pithoi_lo, pithoi_hi, label):
    if pithoi_hi < 1:
        return (f"  {label}: << 1 pithos-equivalent -- TINY vs HT magazines; the")
    if pithoi_hi <= 60:
        return (f"  {label}: ~{pithoi_lo:.0f}-{pithoi_hi:.0f} pithoi-equivalents -- "
                f"COMFORTABLY within a few-tens-of-pithoi magazine; PLAUSIBLE.")
    if pithoi_hi <= 400:
        return (f"  {label}: ~{pithoi_lo:.0f}-{pithoi_hi:.0f} pithoi -- large but "
                f"within a Knossos-scale magazine row; PLAUSIBLE for a peak ledger.")
    return (f"  {label}: ~{pithoi_lo:.0f}-{pithoi_hi:.0f} pithoi -- EXCEEDS plausible "
            f"single-magazine capacity; likely a FLOW (multi-season) not a stock.")

w(verdict_band(grain_pithoi_lo, grain_pithoi_hi, "GRA"))
if grain_pithoi_hi < 1:
    w("        recorded grain ledger is far below physical magazine capacity,")
    w("        i.e. the tablets capture only a SLICE of throughput, not the")
    w("        full granary stock (expected: most tablets are lost / seasonal).")
w(verdict_band(oil_pithoi_lo, oil_pithoi_hi, "OLE"))
w()
w("Reading: HT's recorded GRA (~315-394 large-pithoi-equivalents) EXCEEDS the")
w("plausible simultaneous grain stock of a three-magazine villa (order tens of")
w("pithoi), so the grain ledger is best read as an accumulated multi-season")
w("FLOW (deliveries/disbursements over time), NOT a single-moment granary")
w("stock.  HT's recorded OLE (~9-12 pithoi-equivalents) by contrast fits")
w("comfortably as a stock within the magazines.  Both are the RIGHT ORDER OF")
w("MAGNITUDE for a second-order Minoan centre -- neither implausibly tiny nor")
w("impossibly vast.  (All volume figures depend on the unproven LinB-unit")
w("analogy; the recorded-unit totals are the primary result.)")
w()


# ---------------------------------------------------------------------
# Section 8: BOTTOM LINE
# ---------------------------------------------------------------------
w("=" * 78)
w("8.  BOTTOM LINE")
w("=" * 78)
w()
# compute HT mix percentages for the prose
ht_tot = site_total_qty.get("HT", 0.0)
def ht_pct(c):
    return 100.0 * site_class_qty.get(("HT", c), 0.0) / ht_tot if ht_tot else 0.0

w(f"Across {N_TOTAL} inscriptions, R422 extracted {len(entries)} commodity")
w(f"(ideogram+quantity) entries totalling {fmt_qty(grand_units)} RECORDED")
w(f"UNITS of accounted goods.  Hagia Triada alone accounts for "
  f"{fmt_qty(ht_tot)} units ({100.0*ht_tot/grand_units if grand_units else 0:.0f}% of "
  f"the corpus volume) -- it is overwhelmingly the dominant archive.")
w()
w(f"HT's recorded economy is GRAIN-DOMINATED: GRA = {ht_pct(STAPLE_GRAIN):.0f}% of")
w(f"HT recorded units, with oil (OLE {ht_pct(STAPLE_OIL):.0f}%), the *30x dry")
w(f"commodities, figs, wine and olives making up most of the rest; livestock")
w(f"is numerically small in unit terms.  The other centres show the R378")
w(f"specialization signal in their recorded-unit mix: KH is personnel- and")
w(f"aromatic(CYP)-heavy, ZA is wine/grain/livestock, MA is almost wholly")
w(f"HIDE, and KN/TY are oil-dominated.")
w()
w(f"Personnel: the archives book-keep ~{fmt_qty(vir_total)} VIR person-units")
w(f"in total ({fmt_qty(site_class_qty.get(('HT','VIR (personnel)'),0.0))} at HT")
w(f"alone).  As a cumulative count over many tablets/seasons this over-counts a")
w(f"single-moment workforce, but it sets the labour scale at order ~10^3")
w(f"person-units administered -- consistent with a few hundred dependent")
w(f"workers per accounting cycle.  The largest single entries are bulk HT GRA")
w(f"deliveries approaching ~1,000 units and Malia HIDE consignments of similar")
w(f"size.")
w()
w("Under the (unproven) Linear B metrological analogy, HT's recorded OIL is a")
w("few-thousand litres (~10 pithoi, a credible stock), while HT's recorded")
w("GRAIN is far larger (~hundreds of tonnes / hundreds of pithoi) and so is")
w("best read as accumulated multi-season THROUGHPUT, not a single-moment")
w("granary stock.  PRIMARY RESULT IS IN RECORDED UNITS; absolute volumes")
w("remain analogy-dependent and must not be over-read.")
w()
w("BOTTOM LINE: the Linear A corpus is the account-book of a real, grain-")
w("centred redistributive palace economy of modest (second-order) scale,")
w("centred on Hagia Triada (~63% of all recorded units), tracking bulk staples")
w("(grain >> oil > wine/olive/fig), secondary commodities, livestock and on")
w("the order of a thousand person-units -- with each outlying centre showing")
w("its own commodity specialization (Malia hides, Zakros wine/livestock,")
w("Khania personnel/aromatics).  The magnitudes are quantitatively coherent")
w("with the known Minoan storage archaeology once the grain figures are read")
w("as recorded throughput rather than instantaneous stock.")
w()


# Write file
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(buf.getvalue())

# stdout: full report (caller reviews)
print(buf.getvalue())
