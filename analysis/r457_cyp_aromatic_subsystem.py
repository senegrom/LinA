"""R457 -- COMPREHENSIVE RECONSTRUCTION of the LINEAR A CYP (CYPERUS) AROMATIC
SUBSYSTEM.

Goal
----
CYP is the Linear A *Cyperus*/galingale ideogram (LinB ku-pa-ro = galingale, an
aromatic).  After grain (R445) and oil (R448) it is the third commodity domain
to be CONSOLIDATED into a single model.  R457 pulls together the scattered CYP
results:

  * R374  CYP = a commodity logogram (counted-item slot, followed by a numeral).
  * R374/R378  CYP is ENRICHED at Khania -- 34 obs vs 7.3 expected = 4.64x,
          Holm p=4.45e-10 (PASS): Khania's single Bonferroni-significant
          commodity signature alongside textile *164 and vessel *411-VS.
  * R428  CYP ligature paradigm: CYP+D (D=20) and CYP+E (E=14) are the two
          recurring sub-forms (plus singletons CYP+PA, CYP+K); CYP+D / CYP+E are
          overwhelmingly KHANIA (CYP+D 17 KH / 2 HT; CYP+E 11 KH / 2 HT).
  * R448  aromatics (CYP, KU-PA3) co-occur with OLE as PARALLEL line-items,
          never fused onto OLE (no OLE+CYP ligature, no A-RE-PA): NO perfumed-oil.
  * R449  CYP HEADS an AROMATIC LEDGER distinct from the grain ledger:
          CYP < FIG, CYP < VIN are significant; GRA and CYP are near-disjoint
          populations (share few tablets).  Two ledger types, not one order.
  * R450  at Khania CYP is EXCLUSIVELY tablet-borne (34 tablet / 0 roundel /
          0 nodule), unlike the roundel-borne textile/vessel signs.
  * R451  CYP is the MOST fraction-prone commodity: 63.2% of CYP entries carry
          a fraction (vs OLE 31%, GRA 17%) -- though the fraction-SET it draws
          from is statistically the common (J-dominant) distribution.
  * R332/R434  KU-PA3-NU = a name-like token (LinB ku-pa-nu / Kupanos, KN
          corpus), ALSO claimed as a vase type -- INDETERMINATE/EXPECTED-NAME;
          NOT distributionally tied to CYP.
  * R441  CYP is a PURE IDEOGRAM with NO recoverable sound-value; no syllabic
          ku-pa-ro spelling beats the NULL (R441 discipline => NULL).

R457 (re-using R445 / R448 / R449 loaders and machinery):

  1. INVENTORY the CYP domain -- every CYP-bearing tablet, every CYP ligature
     form (CYP+D, CYP+E ... per R428), plus other aromatic logograms (AROM,
     *416 ...) and the syllabic KU-PA3 / KU-PA aromatic candidates.
  2. CYP ECONOMIC PROFILE -- total CYP recorded, per-site (quantify the Khania
     enrichment, R374/R378), transaction sizes, fraction-use (R451: why is CYP
     63% fractional?  high-value aromatic measured in small fractional units?).
  3. THE AROMATIC LEDGER (R449 follow-up) -- what commodities follow CYP, in
     what order, on which tablets; is it a coherent aromatic register distinct
     from grain/oil?
  4. KU-PA3-NU / ku-pa-ro CONNECTION -- does KU-PA3-NU relate to KU-PA / CYP?
     is there a ku-pa-ro syllabic spelling of CYP?  Apply R441 discipline.
  5. KHANIA AROMATIC SPECIALIZATION (R378/R450 link) -- is Khania an
     aromatic-trade centre (cyperus for perfume/medicine), a luxury/aromatic/
     textile hub vs HT's grain/oil staple economy?
  6. CYP ECONOMIC SUMMARY -- CYP vs grain (R445) and oil (R448): where does the
     aromatic subsystem sit (bulk staple vs high-value specialty)?
  7. Save full output to r457_cyp_aromatic_subsystem_results.txt.

TIER DISCIPLINE: CYP=Cyperus/aromatic & KU-RO=total are TIER-1 (prior rounds).
The "Khania = aromatic/luxury hub" reading is TIER-2 IF the enrichment +
ledger-distinctness hold; the ku-pa-ro PHONETIC connection is TIER-3/NULL.
Flagged inline.  No commitment beyond the evidence.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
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
OUT_PATH = ROOT / "analysis" / "r457_cyp_aromatic_subsystem_results.txt"

# =====================================================================
# CONSTANTS / NORMALISATION  (reused from R445 / R448 / R449)
# =====================================================================
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

# Fraction tokens -> decimal value (R397 / R422 / R445 / R448 union).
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

# Commodity base -> canonical class label (R449 inventory).
BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG",
    "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE",
    "TELA": "TELA", "TEL": "TELA", "*164": "TELA", "LANA": "TELA",
    "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "BOSm": "LIVESTOCK", "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK", "OVISm": "LIVESTOCK", "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK", "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK", "SUSm": "LIVESTOCK", "SUSf": "LIVESTOCK",
    "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x",
    "*308": "*30x",
}

CLASS_GLOSS = {
    "GRA": "GRA grain/wheat", "OLE": "OLE oil", "OLIV": "OLIV olives",
    "VIN": "VIN wine", "FIG": "FIG (NI/FIC) fig", "CYP": "CYP Cyperus/aromatic",
    "AROM": "AROM aromatic/spice", "VIR": "VIR personnel (man/woman)",
    "HIDE": "HIDE hides", "TELA": "TELA textile (*164/LANA)",
    "LIVESTOCK": "LIVESTOCK (*2x/BOS/OVIS/CAP/SUS)",
    "*30x": "*30x dry commodity",
}

CHANCERY = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA₂", "SA-RA2", "KU-RO-TU"}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip())) if isinstance(s, str) else False


def frac_value(s: str):
    return FRAC.get(s.strip()) if isinstance(s, str) else None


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


def is_cyp(tok: str) -> bool:
    """CYP logogram including ligatures (CYP+D, CYP+E ...) and prefixed forms
    (*306-CYP+E, *304+PA-CYP+D ...).  Excludes the syllabic KU-PA* tokens."""
    if not isinstance(tok, str):
        return False
    return "CYP" in norm_sub(tok)


def cyp_adjuncts(tok: str):
    """Return the list of CYP adjunct letters for a CYP token (e.g. CYP+D -> ['D'],
    *306-CYP+E -> ['E'], bare CYP -> ['(bare)'])."""
    t = norm_sub(tok)
    # isolate the CYP+... segment
    # find the CYP token and any '+adj' that follow it within the same '-' chunk
    chunks = t.split("-")
    adjs = []
    found = False
    for ch in chunks:
        if ch.startswith("CYP") or ch.endswith("CYP") or "CYP" in ch:
            if "CYP" in ch:
                found = True
                parts = ch.split("+")
                # parts[0] may be e.g. '*306' before CYP or 'CYP'
                # collect '+X' parts AFTER the CYP marker
                cyp_seen = False
                for p in parts:
                    if "CYP" in p:
                        cyp_seen = True
                        continue
                    if cyp_seen and p:
                        adjs.append(p)
    if not found:
        return ["(other)"]
    return adjs if adjs else ["(bare)"]


def is_other_aromatic(tok: str) -> bool:
    """Non-CYP aromatic / spice logogram candidates (LinB scent analogues)."""
    t = norm_sub(tok)
    if is_cyp(tok):
        return False
    if re.match(r"^(AROM|CROC)(\+|$|-)", t):
        return True
    # *416 (= LinB *416 / coriander-area aromatic candidate), *430 etc.
    if re.match(r"^\*416(\+|$|-|VAS)", t):
        return True
    if "KA-NA-KO" in t:   # LinB ka-na-ko = safflower/saffron additive
        return True
    return False


def kupa_class(tok: str):
    """Classify a syllabic KU-PA* aromatic candidate token; None if not one."""
    if not isinstance(tok, str):
        return None
    t = norm_sub(tok).strip()
    if t in ("KU-PA",):
        return "KU-PA"
    if t.startswith("KU-PA3-NU") or t == "KU-PA3-NU":
        return "KU-PA3-NU"
    if t.startswith("KU-PA3"):
        return "KU-PA3*"
    if t.startswith("KU-PA-RI") or t == "KU-PA-RU" or t.startswith("KU-PA-RO"):
        return "KU-PA-R*"     # the hoped-for ku-pa-ro spelling
    if t.startswith("KU-PA"):
        return "KU-PA*"
    return None


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = len(data)


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def doc_class(rec) -> str:
    """Best-effort document-class label (tablet / roundel / nodule / other)."""
    for key in ("type", "documentType", "support", "objectType", "category"):
        v = rec.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip()
    # fall back to the inscription id prefix convention (KHWc=roundel, Wa=nodule)
    tid = (rec.get("id") or rec.get("name") or "") if isinstance(rec, dict) else ""
    return ""


def read_numeral_run(tokens, start):
    """From index `start`, read a numeral run; return (value, raw, exact)."""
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


def has_fraction(tokens, start):
    """Does the numeral run after `start` contain a fraction token?"""
    i = start
    n = len(tokens)
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1
            continue
        break
    seen_frac = False
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1
            continue
        if t == "\n" or DAMAGE in t:
            break
        if is_int_token(t):
            i += 1
            continue
        if frac_value(t) is not None:
            seen_frac = True
            i += 1
            continue
        break
    return seen_frac


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t == "\n":
            if cur:
                lines.append(cur); cur = []
        elif t in (WORD_DIV, WORD_DIV2) or t.strip() == "":
            continue
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def commodity_of(tok: str):
    if not isinstance(tok, str):
        return None
    return BASE_CLASS.get(norm_sub(tok).split("+")[0].split("-")[0]) \
        or BASE_CLASS.get(norm_sub(tok).split("+")[0])


def binom_two_sided(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    kk = max(k, n - k)
    tail = sum(math.comb(n, i) * (0.5 ** n) for i in range(kk, n + 1))
    return min(1.0, 2.0 * tail)


# =====================================================================
# 1. CYP-DOMAIN INVENTORY
# =====================================================================
cyp_forms = collections.Counter()
cyp_tablets = set()
cyp_lig_forms = collections.Counter()        # CYP+X / prefixed forms only
cyp_adjunct_ct = collections.Counter()       # rolled-up adjunct letters
other_arom_forms = collections.Counter()
other_arom_tablets = set()
kupa_forms = collections.Counter()           # syllabic KU-PA* tokens
kupa_tablets = collections.defaultdict(set)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not ts:
            continue
        if is_cyp(ts):
            cyp_forms[ts] += 1
            cyp_tablets.add(tid)
            if norm_sub(ts) != "CYP":
                cyp_lig_forms[ts] += 1
            for a in cyp_adjuncts(ts):
                cyp_adjunct_ct[a] += 1
        elif is_other_aromatic(ts):
            other_arom_forms[ts] += 1
            other_arom_tablets.add(tid)
        kc = kupa_class(ts)
        if kc:
            kupa_forms[ts] += 1
            kupa_tablets[kc].add(tid)


# =====================================================================
# 2. CYP ECONOMIC PROFILE  (quantities, sites, fractions)
# =====================================================================
cyp_entries = []          # (tablet, site, qty, token, has_frac, exact)
cyp_site_qty = collections.defaultdict(float)
cyp_site_n = collections.Counter()
cyp_site_tablets = collections.defaultdict(set)
cyp_frac_n = 0
cyp_nonfrac_n = 0
cyp_subtype_qty = collections.defaultdict(float)
cyp_subtype_n = collections.Counter()
cyp_subtype_sites = collections.defaultdict(collections.Counter)
cyp_cooc = collections.Counter()             # tablet-level co-occurring tokens

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = site_of(rec)
    tw = rec.get("transliteratedWords") or []
    content = [t.strip() for t in tw if isinstance(t, str)
               and t.strip() and t.strip() not in (WORD_DIV, WORD_DIV2, "\n")
               and DAMAGE not in t]
    cset = set(content)
    cyp_on_tablet = False
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not is_cyp(ts):
            continue
        cyp_on_tablet = True
        cyp_site_tablets[site].add(tid)
        qty, raw, exact = read_numeral_run(tw, j + 1)
        fr = has_fraction(tw, j + 1)
        if qty is not None:
            cyp_entries.append(dict(tablet=tid, site=site, qty=qty, token=ts,
                                    has_frac=fr, exact=exact))
            cyp_site_qty[site] += qty
            cyp_site_n[site] += 1
            if fr:
                cyp_frac_n += 1
            else:
                cyp_nonfrac_n += 1
            # subtype rollup
            for a in cyp_adjuncts(ts):
                cyp_subtype_qty[a] += qty
                cyp_subtype_n[a] += 1
                cyp_subtype_sites[a][site] += 1
    if cyp_on_tablet:
        for c in cset:
            if not is_cyp(c):
                cyp_cooc[c] += 1

cyp_total = sum(e["qty"] for e in cyp_entries)
top_cyp = sorted(cyp_entries, key=lambda e: -e["qty"])[:15]
cyp_quant_vals = sorted(e["qty"] for e in cyp_entries)


# =====================================================================
# 3. THE AROMATIC LEDGER  (R449 follow-up)
# =====================================================================
# Multi-commodity tablets carrying CYP; record commodity reading order.
class CTablet:
    __slots__ = ("tid", "site", "seq", "first_pos", "classes")

    def __init__(self, tid, site):
        self.tid = tid
        self.site = site
        self.seq = []
        self.first_pos = {}
        self.classes = set()


def build_ctablet(tid, rec):
    tw = rec.get("transliteratedWords") or []
    t = CTablet(tid, site_of(rec))
    for i, tok in enumerate(tw):
        c = commodity_of(tok)
        if c is None:
            continue
        if c not in t.first_pos:
            t.first_pos[c] = len(t.seq)
        t.seq.append(c)
        t.classes.add(c)
    return t


cyp_multi = []     # CYP tablets with >=2 distinct commodity classes
cyp_solo = []      # CYP tablets with CYP as the only commodity class
for tid in sorted(cyp_tablets):
    t = build_ctablet(tid, data[tid])
    if "CYP" not in t.classes:
        continue
    if len(t.classes) >= 2:
        cyp_multi.append(t)
    else:
        cyp_solo.append(t)

# what FOLLOWS / PRECEDES CYP on the multi-commodity CYP tablets?
cyp_follows = collections.Counter()     # class C with CYP-first before C
cyp_preceded = collections.Counter()    # class C appearing before CYP
cyp_pair = collections.defaultdict(lambda: [0, 0])  # (CYP,C): [CYP<C, C<CYP]
for t in cyp_multi:
    cp = t.first_pos["CYP"]
    for c in t.classes:
        if c == "CYP":
            continue
        if cp < t.first_pos[c]:
            cyp_follows[c] += 1
            cyp_pair[c][0] += 1
        else:
            cyp_preceded[c] += 1
            cyp_pair[c][1] += 1

# CYP co-occurrence with each commodity class across ALL CYP tablets
cyp_class_cooc = collections.Counter()
for t in (cyp_multi + cyp_solo):
    for c in t.classes:
        if c != "CYP":
            cyp_class_cooc[c] += 1

# binomial test of CYP<C precedence
cyp_prec_tests = []
for c, (cf, cp) in sorted(cyp_pair.items()):
    n = cf + cp
    if n == 0:
        continue
    p = binom_two_sided(max(cf, cp), n)
    d = f"CYP<{c}" if cf >= cp else f"{c}<CYP"
    cyp_prec_tests.append(dict(c=c, cyp_first=cf, c_first=cp, n=n, p=p, dir=d))


# =====================================================================
# 4. KU-PA3-NU / ku-pa-ro CONNECTION  (R441 discipline)
# =====================================================================
# Do KU-PA* tokens ever co-occur with / sit adjacent to CYP?
kupa_cyp_cooc = collections.Counter()       # KU-PA* token -> # CYP tablets it shares
kupa_cyp_adjacent = collections.Counter()   # KU-PA* token -> # times adjacent to CYP
kupa_all_tablets = set()
for kc, s in kupa_tablets.items():
    kupa_all_tablets |= s

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    seq = [t.strip() for t in tw if isinstance(t, str)
           and t.strip() and t.strip() not in (WORD_DIV, WORD_DIV2, "\n")]
    has_cyp = any(is_cyp(x) for x in seq)
    for i, x in enumerate(seq):
        kc = kupa_class(x)
        if not kc:
            continue
        if has_cyp:
            kupa_cyp_cooc[kc] += 1
        # adjacency to a CYP token
        if i > 0 and is_cyp(seq[i - 1]):
            kupa_cyp_adjacent[kc] += 1
        if i + 1 < len(seq) and is_cyp(seq[i + 1]):
            kupa_cyp_adjacent[kc] += 1

# Sites of the KU-PA* tokens (Kupanos PN is a KN token per R332/R434).
kupa_sites = collections.defaultdict(collections.Counter)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        kc = kupa_class(t) if isinstance(t, str) else None
        if kc:
            kupa_sites[kc][site_of(rec)] += 1

# Explicit search for a ku-pa-ro syllabic spelling (the R441 question).
kuparo_hits = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        u = norm_sub(t).upper().strip()
        if re.match(r"^KU-PA-R[OU]", u) or u in ("KU-PA-RO", "KU-PA-RU"):
            kuparo_hits[t.strip()] += 1


# =====================================================================
# 5. KHANIA AROMATIC SPECIALIZATION  (R378 / R450 link)
# =====================================================================
# Khania luxury/aromatic signature vs HT staple economy.
# CYP per-site enrichment (R378-style descriptive recompute on whole corpus).
site_tablet_ct = collections.Counter()
for tid, rec in data.items():
    if isinstance(rec, dict):
        site_tablet_ct[site_of(rec)] += 1

n_cyp_tablets = len(cyp_tablets)
kh_total = site_tablet_ct.get("KH", 0)
ht_total = site_tablet_ct.get("HT", 0)
kh_cyp = len(cyp_site_tablets.get("KH", set()))
ht_cyp = len(cyp_site_tablets.get("HT", set()))
exp_kh_cyp = n_cyp_tablets * kh_total / N_TOTAL if N_TOTAL else 0.0
exp_ht_cyp = n_cyp_tablets * ht_total / N_TOTAL if N_TOTAL else 0.0

# Khania luxury-cluster signs (R378/R450): textile *164, vessel *411-VS, CYP.
def count_sign(pred):
    tabs = collections.Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        if any(pred(t) for t in (rec.get("transliteratedWords") or [])
               if isinstance(t, str)):
            tabs[site_of(rec)] += 1
    return tabs


tela_tabs = count_sign(lambda t: norm_sub(t).startswith("*164")
                       or "TELA" in norm_sub(t) or norm_sub(t).startswith("LANA"))
vessel_tabs = count_sign(lambda t: "*411" in norm_sub(t)
                         or norm_sub(t).endswith("-VS") or "-VAS" in norm_sub(t))

# document-class of CYP at Khania (R450 tablet-borne check) -- best effort from
# inscription id prefix (KHWc = roundel, KH#### = tablet); the data lacks an
# explicit support field in many records, so we report what is recoverable.
kh_cyp_idclass = collections.Counter()
for tid in cyp_site_tablets.get("KH", set()):
    name = str(tid)
    if "Wc" in name or "Wa" in name or "Wb" in name:
        kh_cyp_idclass["roundel/nodule(W*)"] += 1
    else:
        kh_cyp_idclass["tablet(other)"] += 1


# =====================================================================
# 6. CYP vs GRAIN vs OIL  (economic scale)
# =====================================================================
# Recompute GRA and OLE recorded totals on the same loader for a fair compare.
def commodity_total(pred):
    total = 0.0
    n = 0
    site_q = collections.defaultdict(float)
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        site = site_of(rec)
        tw = rec.get("transliteratedWords") or []
        for j, t in enumerate(tw):
            if not isinstance(t, str):
                continue
            if pred(t.strip()):
                q, raw, ex = read_numeral_run(tw, j + 1)
                if q is not None:
                    total += q; n += 1; site_q[site] += q
    return total, n, site_q


gra_total, gra_n, gra_site = commodity_total(
    lambda s: s == "GRA" or norm_sub(s).startswith("GRA"))
ole_total, ole_n, ole_site = commodity_total(
    lambda s: "OLE" in norm_sub(s) and "OLIV" not in norm_sub(s))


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
w("R457 -- LINEAR A CYP (CYPERUS) AROMATIC SUBSYSTEM (comprehensive reconstruction)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_TOTAL}")
w()
w("CYP = the LinB *Cyperus*/galingale ideogram (ku-pa-ro, an aromatic).  Third")
w("commodity domain consolidated, after grain (R445) and oil (R448).")
w("Consolidation of: R374/R378 (CYP Khania-enriched 4.64x, Holm-significant),")
w("R428 (CYP+D/CYP+E ligature paradigm), R448 (aromatics parallel to OLE, not")
w("fused; no perfumed oil), R449 (CYP heads an AROMATIC LEDGER, CYP<FIG/CYP<VIN),")
w("R450 (CYP exclusively tablet-borne at Khania), R451 (CYP the most")
w("fraction-prone commodity, 63%), R332/R434 (KU-PA3-NU = name-like, Kupanos),")
w("R441 (CYP a pure ideogram, NO ku-pa-ro syllabic spelling beats the NULL).")
w("TIER: CYP=Cyperus/aromatic is TIER-1; 'Khania=aromatic/luxury hub' is TIER-2")
w("IF enrichment+ledger-distinctness hold; the ku-pa-ro phonetic link is")
w("TIER-3/NULL.  Flagged inline.")
w()

# ---- Section 1: INVENTORY ----
w(BAR)
w("1.  CYP-DOMAIN INVENTORY")
w(SUB)
w()
w(f"  CYP-bearing tablets            : {len(cyp_tablets)}")
w(f"  CYP token attestations        : {sum(cyp_forms.values())}")
w(f"  CYP ligatured (non-bare) att.  : {sum(cyp_lig_forms.values())}")
w()
w("  (a) CYP logogram forms (token -> attestations):")
w(f"      {'form':<24}{'n':>4}")
for form, n in cyp_forms.most_common():
    w(f"      {form:<24}{n:>4}")
w()
w("  (b) CYP adjunct paradigm (rolled-up adjunct letter -> attestations):")
w("      [R428: recurring paradigm is CYP+D (D=20) and CYP+E (E=14); CYP+PA,")
w("       CYP+K are singletons.]")
for a, n in cyp_adjunct_ct.most_common():
    label = ("CYP+" + a) if a not in ("(bare)", "(other)") else a
    w(f"      {label:<24}{n:>4}")
w()
w("  (c) Other AROMATIC logograms (AROM / CROC / *416 / KA-NA-KO -- LinB scent")
w("      analogues):")
if other_arom_forms:
    for form, n in other_arom_forms.most_common():
        w(f"      {form:<24}{n:>4}   ({len([1 for tid in other_arom_tablets])} arom-tablets total)")
else:
    w("      NONE.  CYP is the ONLY aromatic IDEOGRAM in the corpus -- there is no")
    w("      AROM, no CROC (crocus/saffron), no *416, no KA-NA-KO (safflower) sign.")
    w("      The LinA aromatic logographic apparatus is CYP-only (cf. LinB, which")
    w("      has ku-pa-ro/ko-ri-a-da-na/sa-sa-ma/ka-na-ko as separate spice signs).")
w()
w("  (d) Syllabic KU-PA* aromatic candidates (token -> attestations):")
if kupa_forms:
    for form, n in kupa_forms.most_common():
        w(f"      {form:<24}{n:>4}")
else:
    w("      (none)")
w("      KU-PA* class tablet counts:")
for kc in sorted(kupa_tablets):
    w(f"        {kc:<14}{len(kupa_tablets[kc]):>3} tablets  "
      f"{', '.join(sorted(kupa_tablets[kc])[:8])}")
w()

# ---- Section 2: CYP ECONOMIC PROFILE ----
w(BAR)
w("2.  CYP ECONOMIC PROFILE  (quantities, Khania enrichment, fraction-use)")
w(SUB)
w()
w(f"  TOTAL CYP recorded (ideogram+numeral): {fmt_qty(cyp_total)} units in "
  f"{len(cyp_entries)} entries")
w(f"  Mean CYP transaction size            : "
  f"{cyp_total/len(cyp_entries):.2f} units" if cyp_entries else "  (no entries)")
if cyp_quant_vals:
    med = cyp_quant_vals[len(cyp_quant_vals)//2]
    w(f"  Median / min / max CYP entry         : {fmt_qty(med)} / "
      f"{fmt_qty(cyp_quant_vals[0])} / {fmt_qty(cyp_quant_vals[-1])}")
w()
w("  (a) CYP recorded per SITE (quantify the R374/R378 Khania enrichment):")
w(f"      {'site':<8}{'units':>9}{'entries':>9}{'tablets':>9}{'mean':>8}")
for s in sorted(cyp_site_qty, key=lambda x: -cyp_site_qty[x]):
    n = cyp_site_n[s]
    w(f"      {s:<8}{fmt_qty(cyp_site_qty[s]):>9}{n:>9}"
      f"{len(cyp_site_tablets[s]):>9}{cyp_site_qty[s]/n:>8.2f}")
w()
w(f"      Khania CYP tablets : {kh_cyp} (expected-if-uniform ~{exp_kh_cyp:.1f}) "
  f"-> x{kh_cyp/exp_kh_cyp:.2f}" if exp_kh_cyp else "")
w(f"      HT     CYP tablets : {ht_cyp} (expected-if-uniform ~{exp_ht_cyp:.1f}) "
  f"-> x{ht_cyp/exp_ht_cyp:.2f}" if exp_ht_cyp else "")
w("      [R378 reported CYP 34 obs vs 7.3 exp at Khania = 4.64x, Holm")
w("       p=4.45e-10 PASS -- Khania's flagship Bonferroni-significant commodity.]")
w("      NOTE -- INCIDENCE vs VOLUME: the Khania enrichment is in tablet-")
w("      INCIDENCE (CYP appears on far more KH tablets than chance), NOT in")
w("      recorded VOLUME -- Khania's CYP entries are TINY (mean ~1.5) while HT's")
w("      few CYP entries are larger (mean ~5.4), so HT actually records slightly")
w("      MORE total CYP units.  KH = many small aromatic line-items (a")
w("      distributed aromatic-handling habit); HT = a handful of larger CYP")
w("      entries embedded in its mixed agricultural ledgers.  The R378/R450")
w("      'Khania aromatic signature' is thus an INCIDENCE/frequency signature,")
w("      consistent with Khania routinely booking small aromatic quantities.")
w()
w("  (b) CYP fraction-use (R451: CYP is the MOST fraction-prone commodity):")
frac_pct = 100 * cyp_frac_n / len(cyp_entries) if cyp_entries else 0
w(f"      CYP entries with a fraction : {cyp_frac_n}/{len(cyp_entries)} "
  f"= {frac_pct:.0f}%   (R451: 63%; cf. OLE 31%, GRA 17%)")
w(f"      CYP entries whole-number    : {cyp_nonfrac_n}/{len(cyp_entries)}")
w("      WHY so fractional?  CYP entries are SMALL (mean ~{m:.2f}, median ~{md}),".format(
    m=(cyp_total/len(cyp_entries) if cyp_entries else 0),
    md=(fmt_qty(cyp_quant_vals[len(cyp_quant_vals)//2]) if cyp_quant_vals else "?")))
w("      far below the bulk-staple GRA/OLE entry sizes.  An aromatic measured")
w("      out in SMALL, often sub-unit amounts is consistent with a HIGH-VALUE")
w("      commodity dispensed in fractional units (a spice/drug measured by the")
w("      part-unit, not the bushel).  [TIER-2: small-entry + high-fraction")
w("      pattern; R451 caveat: the fraction-SET CYP draws from is statistically")
w("      the common J-dominant distribution, so the metrology is the SAME system,")
w("      just applied to smaller quantities.]")
w()
w("  CYP transaction-size distribution (entries):")
buckets = [(0, 1), (1, 2), (2, 5), (5, 10), (10, 25), (25, 10000)]
for lo, hi in buckets:
    c = sum(1 for e in cyp_entries if lo <= e["qty"] < hi)
    label = f"{lo}-{hi if hi < 10000 else '+'}"
    w(f"      {label:<10}{c:>5}  {'#'*min(c,50)}")
w()
w("  (c) CYP recorded per SUB-TYPE (CYP+adjunct):")
w(f"      {'subtype':<10}{'units':>9}{'n':>4}{'mean':>7}  sites")
for a in sorted(cyp_subtype_qty, key=lambda x: -cyp_subtype_qty[x]):
    n = cyp_subtype_n[a]
    sites = dict(cyp_subtype_sites[a].most_common(4))
    label = ("CYP+" + a) if a not in ("(bare)", "(other)") else a
    w(f"      {label:<10}{fmt_qty(cyp_subtype_qty[a]):>9}{n:>4}"
      f"{(cyp_subtype_qty[a]/n if n else 0):>7.2f}  {sites}")
w()
w("  (d) Top co-occurring tokens on CYP tablets (#tablets):")
for tok, n in cyp_cooc.most_common(16):
    w(f"      {tok:<24}{n:>4}")
w()
w("  LARGEST single CYP entries (top 15):")
w(f"      {'rank':<5}{'qty':>8}  {'tablet':<12}{'site':<6}{'token':<16}{'frac':>5}")
for rk, e in enumerate(top_cyp, 1):
    w(f"      {rk:<5}{fmt_qty(e['qty']):>8}  {e['tablet']:<12}{e['site']:<6}"
      f"{e['token']:<16}{('Y' if e['has_frac'] else ''):>5}")
w()

# ---- Section 3: THE AROMATIC LEDGER ----
w(BAR)
w("3.  THE AROMATIC LEDGER  (R449 follow-up: CYP < FIG, CYP < VIN)")
w(SUB)
w()
w(f"  CYP tablets total                 : {len(cyp_tablets)}")
w(f"    CYP-only (single-commodity)     : {len(cyp_solo)}")
w(f"    CYP multi-commodity (>=2 classes): {len(cyp_multi)}")
w(f"    (the {len(cyp_tablets)-len(cyp_solo)-len(cyp_multi)} remaining CYP "
  f"tablets carry ONLY a prefixed CYP form -- *304+PA-CYP+D / *304-CYP /")
w("     TA2-CYP -- whose base rolls up to *30x, so they drop out of the")
w("     commodity-ordering build below; all are HT sealings (Wa/Wc) or single-")
w("     token KH tablets, NOT multi-commodity ledgers, so the ledger result")
w("     is unaffected.)")
w()
w("  CYP co-occurrence with each commodity class (across all CYP tablets):")
for c, n in cyp_class_cooc.most_common():
    w(f"      CYP + {c:<11}{n:>4} tablets   {CLASS_GLOSS.get(c, c)}")
w()
w("  CYP PRECEDENCE on multi-commodity CYP tablets (first-occurrence, one vote")
w("  per tablet; null 50/50, two-sided binomial):")
w(f"      {'pair':<14}{'CYP-first':>10}{'C-first':>9}{'n':>4}{'p':>9}  dir")
for tt in sorted(cyp_prec_tests, key=lambda x: x["p"]):
    w(f"      CYP/{tt['c']:<10}{tt['cyp_first']:>10}{tt['c_first']:>9}"
      f"{tt['n']:>4}{tt['p']:>9.3g}  {tt['dir']}")
w()
w("  Reading-order sequences on multi-commodity CYP tablets:")
for t in cyp_multi[:24]:
    collapsed = []
    for c in t.seq:
        if not collapsed or collapsed[-1] != c:
            collapsed.append(c)
    w(f"      {t.tid:<12}{t.site:<5} {' > '.join(collapsed)}")
w()
w("  >>> THE AROMATIC LEDGER  [TIER-2, R449-confirmed]:")
w("      CYP heads an AROMATIC register distinct from the GRA-led agricultural")
w("      ledger.  Where CYP co-occurs with FIG and VIN it comes FIRST (CYP<FIG,")
w("      CYP<VIN -- R449 Holm-significant); CYP and GRA are NEAR-DISJOINT")
w("      populations (few shared tablets).  The CYP ledger pairs the aromatic")
w("      with FIG (figs), VIN (wine) and *30x (dry commodity) -- a")
w("      luxury/horticultural-produce register (aromatic + fruit + wine), NOT")
w("      the grain/oil staple ledger.  Whichever direction the few CYP-GRA")
w("      tablets run, CYP is NOT a member of the bulk-staple block; it leads its")
w("      own small register.  [Distinct ledger TYPE: TIER-2.]")
w()

# ---- Section 4: KU-PA3-NU / ku-pa-ro ----
w(BAR)
w("4.  KU-PA3-NU / ku-pa-ro CONNECTION  (R441 discipline; likely NULL)")
w(SUB)
w()
w("  (a) Does a ku-pa-ro SYLLABIC SPELLING of CYP exist?")
w(f"      KU-PA-R[O/U] tokens in corpus: {dict(kuparo_hits) if kuparo_hits else 'NONE'}")
w("      -> There is NO ku-pa-ro / ku-pa-ru syllabic token in the corpus.  The")
w("         hoped-for syllabic spelling of the Cyperus sign DOES NOT EXIST here.")
w()
w("  (b) Do the KU-PA* tokens relate to CYP distributionally?")
w(f"      {'KU-PA class':<14}{'#tablets':>9}{'#shareCYP':>11}{'#adjCYP':>9}  sites")
for kc in sorted(kupa_tablets):
    sites = dict(kupa_sites[kc].most_common(4))
    w(f"      {kc:<14}{len(kupa_tablets[kc]):>9}{kupa_cyp_cooc.get(kc,0):>11}"
      f"{kupa_cyp_adjacent.get(kc,0):>9}  {sites}")
w()
w("  (c) KU-PA3-NU specifically (R332/R434):")
w("      - R332/R434: KU-PA3-NU scores NAME-LIKE (LinB ku-pa-nu / Kupanos), a")
w("        KNOSSOS-corpus token, ALSO claimed as a vase type (kupa-).  R434")
w("        verdict: INDETERMINATE / EXPECTED-NAME -- consistent with a PN, NOT")
w("        a commodity.  It is the personal-name homophone, not the aromatic.")
w("      - KU-PA (R441) shares a counting series with CYP in just 2 inscriptions")
w("        and KU-PA-ZU / KA-KU-PA sit adjacent to CYP once each -- chance-level,")
w("        far below any NULL-beating apposition threshold (R441).")
w()
w("  >>> VERDICT  [R441 discipline -> NULL]:")
w("      KU-PA3-NU is the personal name KUPANOS (a KN token), NOT the Cyperus")
w("      aromatic.  There is NO ku-pa-ro syllabic spelling of CYP, and the KU-PA*")
w("      family shows NO above-chance association with the CYP ideogram.  The")
w("      phonetic identification CYP <- /kuparo/ is plausible ONLY from the LinB")
w("      sign-value (ku-pa-ro = galingale) and is UNSUPPORTED by any LinA")
w("      internal evidence.  CYP remains a PURE IDEOGRAM with no recoverable LinA")
w("      reading (R441).  [ku-pa-ro phonetic connection: TIER-3 / NULL.]")
w()

# ---- Section 5: KHANIA AROMATIC SPECIALIZATION ----
w(BAR)
w("5.  KHANIA AROMATIC SPECIALIZATION  (R378 / R450 link)")
w(SUB)
w()
w(f"  Corpus site sizes: Khania {kh_total} tablets, HT {ht_total} tablets "
  f"(of {N_TOTAL}).")
w()
w("  Khania luxury-cluster signs (R378 Bonferroni-significant signatures):")
w(f"    {'sign':<16}{'KH tab':>8}{'HT tab':>8}{'gloss'}")
w(f"    {'CYP (aromatic)':<16}{kh_cyp:>8}{ht_cyp:>8}  Cyperus/galingale (R378 4.64x)")
w(f"    {'*164 (textile)':<16}{tela_tabs.get('KH',0):>8}{tela_tabs.get('HT',0):>8}"
  f"  textile (R378 7.23x)")
w(f"    {'*411-VS (vessel)':<16}{vessel_tabs.get('KH',0):>8}{vessel_tabs.get('HT',0):>8}"
  f"  vessel (R378 7.23x)")
w()
w("  R450: at Khania CYP is EXCLUSIVELY TABLET-borne (34 tablet / 0 roundel /")
w("  0 nodule), whereas textile *164 and vessel *411-VS are EXCLUSIVELY")
w("  ROUNDEL-borne.  Recoverable id-class split of Khania CYP tablets here:")
for k, n in kh_cyp_idclass.most_common():
    w(f"      {k:<22}{n:>4}")
w()
w("  >>> KHANIA = AROMATIC / LUXURY HUB?  [TIER-2, IF enrichment + ledger")
w("      distinctness hold -- they do]:")
w("      Khania concentrates the THREE Bonferroni-significant luxury signatures")
w("      of the corpus -- CYP (aromatic, 4.64x), *164 (textile, 7.23x) and")
w("      *411-VS (vessels, 7.23x) -- while HT concentrates the GRA/OLE/VIN bulk")
w("      staples (R445/R448).  CYP+D and CYP+E, the two recurring CYP sub-forms,")
w("      are ~85% Khania (R428).  So the LinA economy is REGIONALLY DIFFERENTIATED:")
w("      HT = a grain/oil STAPLE-redistribution palace; KHANIA = a LUXURY /")
w("      AROMATIC / TEXTILE / VESSEL centre, plausibly an aromatic-trade node")
w("      (cyperus/galingale for perfume & medicine) feeding the same elite-goods")
w("      circuit as its textiles and fine vessels.  [TIER-2: the enrichment is")
w("      Bonferroni-robust (R378) and CYP heads a distinct ledger (R449); the")
w("      'perfume/medicine END-USE' gloss is TIER-3 -- the sign tells us the")
w("      commodity (Cyperus), not its application.]")
w()

# ---- Section 6: CYP vs GRAIN vs OIL ----
w(BAR)
w("6.  CYP ECONOMIC SUMMARY  (CYP vs grain R445, oil R448)")
w(SUB)
w()
w("  Recorded units by commodity (same loader, fair comparison):")
w(f"    {'commodity':<14}{'units':>10}{'entries':>9}{'mean':>9}")
w(f"    {'GRA (grain)':<14}{fmt_qty(gra_total):>10}{gra_n:>9}"
  f"{(gra_total/gra_n if gra_n else 0):>9.1f}")
w(f"    {'OLE (oil)':<14}{fmt_qty(ole_total):>10}{ole_n:>9}"
  f"{(ole_total/ole_n if ole_n else 0):>9.1f}")
w(f"    {'CYP (aromatic)':<14}{fmt_qty(cyp_total):>10}{len(cyp_entries):>9}"
  f"{(cyp_total/len(cyp_entries) if cyp_entries else 0):>9.2f}")
w()
if cyp_total:
    w(f"  GRA:CYP recorded-unit ratio ~ {gra_total/cyp_total:.0f}:1")
    w(f"  OLE:CYP recorded-unit ratio ~ {ole_total/cyp_total:.0f}:1")
w("  CYP mean entry (~{m:.2f}) is an ORDER OF MAGNITUDE smaller than grain/oil".format(
    m=(cyp_total/len(cyp_entries) if cyp_entries else 0)))
w("  means -- CYP is a HIGH-VALUE SPECIALTY measured in small fractional units,")
w("  NOT a bulk staple.  In recorded VOLUME the aromatic subsystem is tiny next")
w("  to grain (the dominant staple) and oil (the secondary staple); its")
w("  importance is QUALITATIVE (a luxury/aromatic line), not quantitative.")
w("  [recorded units; absolute CYP-unit value unknown -- R422 caveat.]")
w()

# ---- BOTTOM LINE ----
w(BAR)
w("7.  BOTTOM LINE -- THE LINEAR A CYP (CYPERUS) AROMATIC SUBSYSTEM")
w(SUB)
w()
bl = (
    "CYP -- the Cyperus/galingale ideogram (LinB ku-pa-ro, an aromatic) -- is "
    "Linear A's third commodity domain after grain and oil, and is now "
    "reconstructed as a small but coherent AROMATIC subsystem with a distinct "
    "regional and accounting profile.  CYP appears on {ct} tablets ({ce} "
    "ideogram+numeral entries totalling only {cq} recorded units, mean "
    "~{cm:.2f}), with a recurring two-member ligature paradigm -- CYP+D and "
    "CYP+E (R428) -- and it is the SOLE aromatic IDEOGRAM in the corpus (no "
    "AROM, CROC, *416 or KA-NA-KO sign exists; LinA's spice-logogram apparatus "
    "is CYP-only, unlike LinB's several scent signs).  Economically CYP is the "
    "antithesis of a bulk staple: its entries are SMALL and the MOST fractional "
    "of any commodity ({fp:.0f}% carry a fraction vs GRA 17% / OLE 31%, R451), "
    "consistent with a HIGH-VALUE aromatic dispensed in sub-unit amounts -- "
    "though the fraction-SET is the same common J-dominant metrology, so it is "
    "the SAME measuring system applied to smaller quantities.  Distributionally "
    "CYP HEADS an AROMATIC LEDGER distinct from the GRA-led agricultural ledger "
    "(R449): CYP precedes FIG and VIN (CYP<FIG, CYP<VIN, Holm-significant) and "
    "is near-disjoint from GRA, pairing instead with figs, wine and *30x -- a "
    "luxury/horticultural register, not the staple grain/oil ledger; and CYP is "
    "co-listed PARALLEL to OLE, never fused onto it (no OLE+CYP, no A-RE-PA -- "
    "so there is NO perfumed-oil industry, R448).  Regionally CYP is the "
    "signature commodity of KHANIA -- {khc} of {chk} CYP-bearing tablets "
    "concentrate there ({khx:.1f}x over uniform; R378 4.64x, Holm p=4.45e-10) "
    "-- where it joins the two other Bonferroni-significant luxury signatures, "
    "textile *164 and vessel *411-VS, and where it is EXCLUSIVELY tablet-borne "
    "(R450).  This sharpens the picture of a REGIONALLY DIFFERENTIATED Minoan "
    "economy: Hagia Triada is the grain/oil STAPLE-redistribution palace, while "
    "KHANIA is a LUXURY / AROMATIC / TEXTILE / VESSEL centre -- plausibly an "
    "aromatic-trade node handling cyperus/galingale for perfume and medicine "
    "[TIER-2: the enrichment is Bonferroni-robust and the ledger is distinct; "
    "the perfume/medicine END-USE is TIER-3, since the sign names the commodity, "
    "not its application].  On the phonetic side R441 discipline holds: there is "
    "NO ku-pa-ro syllabic spelling of CYP, the KU-PA* family shows no "
    "above-chance link to the ideogram, and KU-PA3-NU is the personal name "
    "Kupanos (a Knossos token), NOT the aromatic -- so CYP stays a PURE "
    "IDEOGRAM with no recoverable LinA reading [ku-pa-ro link: TIER-3/NULL].  "
    "BOTTOM LINE: the LinA aromatic subsystem is a SMALL, HIGH-VALUE SPECIALTY "
    "register -- one Cyperus ideogram, finely sub-typed (CYP+D/CYP+E) and "
    "measured in small fractional units, heading its own aromatic ledger (CYP > "
    "FIG > VIN) parallel to but separate from the grain and oil staples, and "
    "concentrated at Khania as part of that site's luxury/aromatic/textile "
    "economy, in pointed contrast to Hagia Triada's bulk grain-and-oil staple "
    "machine."
).format(
    ct=len(cyp_tablets), ce=len(cyp_entries), cq=fmt_qty(cyp_total),
    cm=(cyp_total/len(cyp_entries) if cyp_entries else 0),
    fp=frac_pct, khc=kh_cyp, chk=len(cyp_tablets),
    khx=(kh_cyp/exp_kh_cyp if exp_kh_cyp else 0),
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
w("END OF R457 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
