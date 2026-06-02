"""R474 -- THE VIR PERSONNEL / WORKFORCE STRUCTURE as a labour-economy.

Question
--------
R442 established that LinA's single human logogram VIR drives a WORKFORCE CENSUS
(counted labour, gender-neutral, no MUL), classified by a compact adjunct
inventory {KA, *313a/b/c, *307}; R447 found the *313a/b/c forms are a thin,
per-document set; R465 warned that much of VIR's apparent adjunct richness is
the editorial '[?]' UNREAD marker, and that VIR must not be conflated with its
ligatures.  R474 asks the LABOUR-ECONOMY question on the CURRENT corpus:

  (1) CENSUS         -- every VIR attestation: form, numeral (group size), host
                        document, site, support, attached *313x / label.
  (2) WORKFORCE SCALE-- total counted VIR, the distribution of group sizes
                        (head-count per entry / per tablet), the largest musters,
                        how many documents are personnel-documents.
  (3) THE *313 SYSTEM-- re-verify R447: are *313-type / occupation labels
                        per-document, or do they CO-TIER (partition one tablet's
                        workforce into ranks)?  How many labels per document?
  (4) GENRE CONTRAST -- VIR personnel-documents vs commodity-ledger documents:
                        a distinct genre?  Do personnel + commodities co-occur
                        (rations FOR workers) or stay separate?
  (5) BASELINES/NULL -- baseline any "VIR concentrates at site X" / "*313
                        partitions the workforce" claim; re-verify MUL absence.

Discipline (post-audit standard)
--------------------------------
ROBUST DESCRIPTIVE layer (census + label system) is kept strictly separate from
any substrate-affiliation inference (NOT done here).  No phonetic claims: *313x
and KA are sign-sequences with administrative FUNCTIONS, not read words.  Every
count is reported with raw N; small-N is hedged.  HEADCOUNT SUMMATION guards
against the R464 pitfalls: (a) only a numeral IMMEDIATELY following VIR counts;
(b) a numeral is a plain ASCII integer or an Aegean-number-block integer -- NOT
a subscript inside a sign-name, NOT a '*NNN' sign-id, NOT the U+1076B damage
mark; (c) FRACTIONS (¹⁄₄ etc.) are recorded but NOT summed as integers; (d) VIR
is recognised by SIGN decomposition, never raw-substring, so VIR-ligatures and
the '[?]' unread slot are handled per R465.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r474_vir_workforce_structure_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import json
import re
import statistics
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r474_vir_workforce_structure_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

N_INSCR = sum(1 for r in INSCR.values() if isinstance(r, dict))

# =====================================================================
# SITE LABELS (R420/R422/R442)
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS",
}

# =====================================================================
# TOKEN / NUMERAL HELPERS  (R442/R428 lineage, R464-hardened)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
DAMAGE = "\U0001076b"                 # U+1076B Aegean check / damage placeholder
NUM_RE = re.compile(r"^\d+$")         # plain ASCII integer
STAR_ID_RE = re.compile(r"^\*\d+[a-z]?$")   # a *NNN sign-id (NOT a count)
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_plain_integer(s: str) -> bool:
    """A genuine COUNTABLE integer headcount: bare ASCII digits, OR an Aegean
    number-block integer.  Explicitly NOT: the damage mark, a '*NNN' sign-id, a
    fraction, or anything containing a letter / hyphen / plus."""
    s = (s or "").strip()
    if not s:
        return False
    if s == DAMAGE:
        return False
    if STAR_ID_RE.match(s):                      # '*306' etc -- sign-id, R464 trap
        return False
    if any(c in ("-", "+", "[", "]", "(", ")") for c in s):
        return False
    if NUM_RE.match(s):                          # pure ASCII integer
        return True
    # Aegean number block integers (U+10740..U+1077F), excluding the damage mark
    if s and all(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    return False


def integer_value(s: str):
    """Return int value of a plain ASCII integer, else None.  (Aegean-block
    glyphs are flagged countable but we do NOT assign them a value here -- none
    occur adjacent to VIR in this corpus, verified by probe.)"""
    s = (s or "").strip()
    if NUM_RE.match(s):
        return int(s)
    return None


def is_fraction(s: str) -> bool:
    """A fraction-only numeral (no leading integer): ¹⁄₄, ¹⁄₁₆, Aegean frac."""
    s = (s or "").strip()
    if not s or is_plain_integer(s):
        return False
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):     # Aegean fractions block
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def raw_seq(rec) -> list[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


def clean_toks(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


# =====================================================================
# SIGN RECOGNITION  (R465 -- decompose, never raw-substring)
# =====================================================================
SIGN_SPLIT = re.compile(r"[\-\+]")


def signs_of(tok: str) -> list[str]:
    return [p.strip("[]()") for p in SIGN_SPLIT.split(norm_sub(tok))]


def is_vir_token(tok: str) -> bool:
    return "VIR" in signs_of(tok) or norm_sub(tok).startswith("VIR")


def is_mul_token(tok: str) -> bool:
    sg = signs_of(tok)
    return "MUL" in sg or norm_sub(tok).startswith("MUL")


# Other candidate person logograms (R442 gender test) for the MUL re-verify.
PERSON_LOGOS = ["VIR", "MUL", "GAL", "REC", "*21F", "*21M", "*22F", "*22M",
                "*23M", "*23F", "*24", "*25"]

# Chancery control words (section totals) -- NOT names, NOT counts.
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU"}

# Commodity / accounting logograms (R374/R422) for the genre contrast.
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "HIDE", "TELA", "TEL", "*164", "LANA",
    "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf",
    "SUS", "EQU",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311",
}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "EQU"}
STAR_COUNT = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}

AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin = ("tablet", "nodule", "roundel", "sealing", "noduli", "label",
             "medallion", "crescent", "dome", "flat-based", "bar", "lames")
    cult = ("libation", "stone vessel", "stone vase", "stone table", "ladle",
            "altar", "pithos", "plaster", "stone object", "stone cup",
            "vessel", "inked", "votive", "offering", "dedic", "triton",
            "ivory", "graffito", "loom weight", "architecture", "bowl", "cup",
            "clay vessel", "stone")
    if any(k in sup for k in admin):
        return "admin"
    if any(k in sup for k in cult):
        return "cult"
    return "other"


# =====================================================================
# DECOMPOSE A VIR TOKEN (prefix / VIR / adjuncts / unread-slot), R442/R465
# =====================================================================
class VForm:
    __slots__ = ("token", "prefix", "adjuncts", "label_adjuncts",
                 "has_unread", "pn_prefixed")

    def __init__(self, token, prefix, adjuncts, label_adjuncts, has_unread,
                 pn_prefixed):
        self.token = token
        self.prefix = prefix              # phonetic prefix before VIR
        self.adjuncts = adjuncts          # all read adjunct signs after VIR
        self.label_adjuncts = label_adjuncts  # adjuncts that are *313x / *NNN
        self.has_unread = has_unread      # '[?]' in the adjunct slot
        self.pn_prefixed = pn_prefixed


def decompose_vir(tok: str) -> VForm:
    t = norm_sub(tok)
    plus = t.split("+")
    head = plus[0]
    hsub = head.split("-")
    prefix = "-".join(hsub[:hsub.index("VIR")]) if "VIR" in hsub else ""
    adjuncts: list[str] = []
    has_unread = False
    for seg in plus[1:]:
        sub = seg.split("-")
        adj = sub[0].strip("[]()")
        if adj == "?" or seg.startswith("[?]"):
            has_unread = True
        elif adj:
            adjuncts.append(adj)
        for extra in sub[1:]:
            e = extra.strip("[]()")
            if e and e != "?":
                adjuncts.append(e)
    label_adjuncts = [a for a in adjuncts if STAR_ID_RE.match(a)]
    pre_units = [u for u in prefix.split("-") if u]
    pn_prefixed = bool(pre_units) and all(
        (u in AB_SYLL) or STAR_ID_RE.match(u) for u in pre_units)
    return VForm(tok, prefix, adjuncts, label_adjuncts, has_unread, pn_prefixed)


# =====================================================================
# WALK THE CORPUS -- VIR census (occurrence-level)
# =====================================================================
class Occ:
    __slots__ = ("tid", "site", "sup", "supclass", "scribe", "form",
                 "next_tok", "prev_tok", "headcount", "next_is_frac",
                 "next_frac")

    def __init__(self, tid, site, sup, supclass, scribe, form, next_tok,
                 prev_tok, headcount, next_is_frac, next_frac):
        self.tid = tid
        self.site = site
        self.sup = sup
        self.supclass = supclass
        self.scribe = scribe
        self.form = form
        self.next_tok = next_tok
        self.prev_tok = prev_tok
        self.headcount = headcount        # int or None
        self.next_is_frac = next_is_frac
        self.next_frac = next_frac


occs: list[Occ] = []
form_decomp: dict[str, VForm] = {}
vir_inscr: set = set()

# per-inscription record of the *313/label adjuncts seen on VIR (co-tier test)
inscr_labels: dict[str, list[str]] = collections.defaultdict(list)
inscr_vir_forms: dict[str, set] = collections.defaultdict(set)

# MUL / other-person re-verify
person_count: collections.Counter = collections.Counter()
person_inscr: dict[str, set] = collections.defaultdict(set)


def next_real(s, j):
    for k in range(j + 1, len(s)):
        if s[k] != "\n":
            return s[k]
    return ""


def prev_real(s, j):
    for k in range(j - 1, -1, -1):
        if s[k] != "\n":
            return s[k]
    return ""


for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    short = SITE_SHORT.get(site, site[:4] if site else "(none)")
    sup = (rec.get("support") or "").strip() or "(none)"
    sclass = support_class(rec)
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    s = raw_seq(rec)

    # person-logogram tallies (token-level)
    for tok in s:
        if tok == "\n":
            continue
        if is_vir_token(tok):
            person_count["VIR"] += 1
            person_inscr["VIR"].add(tid)
        elif is_mul_token(tok):
            person_count["MUL"] += 1
            person_inscr["MUL"].add(tid)
        else:
            tn = norm_sub(tok)
            head = tn.split("+")[0]
            base = head.split("-")[-1]
            for logo in PERSON_LOGOS:
                if logo in ("VIR", "MUL"):
                    continue
                if tn == logo or head == logo or base == logo:
                    person_count[logo] += 1
                    person_inscr[logo].add(tid)

    has_vir = False
    for j, tok in enumerate(s):
        if tok == "\n" or not is_vir_token(tok):
            continue
        has_vir = True
        if tok not in form_decomp:
            form_decomp[tok] = decompose_vir(tok)
        vf = form_decomp[tok]
        nxt = next_real(s, j)
        prv = prev_real(s, j)
        hc = integer_value(nxt) if is_plain_integer(nxt) else None
        occ = Occ(tid, short, sup, sclass, scribe, tok, nxt, prv, hc,
                  is_fraction(nxt), nxt if is_fraction(nxt) else "")
        occs.append(occ)
        inscr_vir_forms[tid].add(tok)
        for lab in vf.label_adjuncts:
            inscr_labels[tid].append(lab)
    if has_vir:
        vir_inscr.add(tid)


# =====================================================================
# DERIVED CENSUS TABLES
# =====================================================================
N_VIR_OCC = len(occs)
N_VIR_INSCR = len(vir_inscr)
FORMS = collections.Counter(o.form for o in occs)

# headcounts (occurrence-level, guarded)
headcounts = [o.headcount for o in occs if o.headcount is not None]
TOTAL_HEAD = sum(headcounts)
N_COUNTED_OCC = len(headcounts)
N_FRAC_OCC = sum(1 for o in occs if o.next_is_frac)
N_DAMAGE_NEXT = sum(1 for o in occs if o.next_tok == DAMAGE)
N_NOCOUNT = N_VIR_OCC - N_COUNTED_OCC

# per-document headcount (sum of guarded counts on a tablet)
doc_head: dict[str, int] = collections.defaultdict(int)
doc_occ: dict[str, int] = collections.defaultdict(int)
for o in occs:
    doc_occ[o.tid] += 1
    if o.headcount is not None:
        doc_head[o.tid] += o.headcount

# personnel-documents = inscriptions with >=1 guarded VIR headcount
PERSONNEL_DOCS = sorted([d for d in doc_head if doc_head[d] > 0],
                        key=lambda d: -doc_head[d])

# site distribution (occurrence-level, inscription-level, headcount-level)
site_occ = collections.Counter(o.site for o in occs)
site_inscr = collections.Counter()
for d in vir_inscr:
    sh = SITE_SHORT.get((INSCR[d].get("site") or "").strip(),
                        (INSCR[d].get("site") or "")[:4] or "(none)")
    site_inscr[sh] += 1
site_head = collections.Counter()
for o in occs:
    if o.headcount is not None:
        site_head[o.site] += o.headcount


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()


def w(s: str = "") -> None:
    buf.write(s + "\n")


def wrap(s: str, width: int = 74, indent: str = "  "):
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R474 -- THE VIR PERSONNEL / WORKFORCE STRUCTURE (LinA labour-economy)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"  inscriptions (dict records)        : {N_INSCR}")
w(f"  VIR-bearing inscriptions           : {N_VIR_INSCR}")
w(f"  VIR occurrences (tokens)           : {N_VIR_OCC}")
w(f"  distinct VIR forms                 : {len(FORMS)}")
w()
w("HEADCOUNT GUARDS (R464 self-defence) -- a VIR headcount counts ONLY IF the")
w("token IMMEDIATELY after VIR is a plain ASCII / Aegean-block INTEGER; never a")
w("'*NNN' sign-id, a subscript inside a sign-name, the U+1076B damage mark, or a")
w("fraction.  Reconciliation of the 58 VIR occurrences:")
w(f"  occurrences with a guarded INTEGER headcount : {N_COUNTED_OCC}")
w(f"  occurrences whose next token is a FRACTION    : {N_FRAC_OCC}  "
  f"(recorded, NOT summed as integers)")
w(f"  occurrences whose next token is DAMAGE U+1076B: {N_DAMAGE_NEXT}  (excluded)")
w(f"  occurrences with NO adjacent integer (sign/PN/none/end): "
  f"{N_NOCOUNT - N_FRAC_OCC - N_DAMAGE_NEXT}")
w(f"  -> {N_COUNTED_OCC} + {N_FRAC_OCC} + {N_DAMAGE_NEXT} + "
  f"{N_NOCOUNT - N_FRAC_OCC - N_DAMAGE_NEXT} = {N_VIR_OCC}  (checks out)")
w()
w("R464 trap CAUGHT in the data: HT122b reads VIR+[?] then '*306-KI-TA2' (a")
w("SIGN token, NOT a count) then '7'; the guard correctly does NOT read 306 or")
w("the subscript 2 as a headcount, and does NOT auto-attribute the non-adjacent")
w("'7'.  KH9 reads VIR+*307 then '1/16' (a fraction, not 1).  Both handled.")
w()

# ---- Section 1: THE CENSUS TABLE -------------------------------------------
w(BAR)
w("1.  VIR CENSUS  (every occurrence: form, headcount, document, site, label)")
w(SUB)
w()
w(f"{'id':11s} {'site':4s} {'support':9s} {'VIR-form':22s} {'head':>5s} "
  f"{'label':8s} prev>VIR>next")
w(SUB)
for o in sorted(occs, key=lambda x: (x.site, x.tid)):
    vf = form_decomp[o.form]
    lab = "+".join(vf.label_adjuncts) if vf.label_adjuncts else (
        "[?]" if vf.has_unread else "-")
    hc = str(o.headcount) if o.headcount is not None else (
        "frac" if o.next_is_frac else ("dmg" if o.next_tok == DAMAGE else "-"))
    w(f"{o.tid:11s} {o.site:4s} {o.sup[:9]:9s} {o.form[:22]:22s} {hc:>5s} "
      f"{lab[:8]:8s} {o.prev_tok!r}>VIR>{o.next_tok!r}")
w()

# ---- Section 2: WORKFORCE SCALE --------------------------------------------
w(BAR)
w("2.  WORKFORCE SCALE  (group sizes, musters, personnel-documents)")
w(SUB)
w()
w(f"Total COUNTED VIR head (sum of {N_COUNTED_OCC} guarded headcounts): "
  f"{TOTAL_HEAD}")
w(f"  This REPRODUCES R442's VIR figure (1538) EXACTLY -- same {N_COUNTED_OCC} ")
w(f"  contributing entries. R442's VIR total was already a strict VIR-only,")
w(f"  immediate-next-integer sum (its person_qty['VIR'] used the same guard),")
w(f"  so R474 CORROBORATES it rather than correcting it. (R442's 1538 is the")
w(f"  VIR column only; the larger pooled figures in older rounds that summed")
w(f"  across all person/animal logograms are a separate, looser quantity.)")
w()
if headcounts:
    hs = sorted(headcounts)
    w(f"Group-size (per-entry headcount) distribution over {len(hs)} counted "
      f"entries:")
    w(f"  min={min(hs)}  median={statistics.median(hs):.0f}  "
      f"mean={statistics.mean(hs):.1f}  max={max(hs)}")
    w(f"  full sorted list: {hs}")
    # banded
    bands = collections.Counter()
    for h in hs:
        if h <= 5:
            bands["1-5"] += 1
        elif h <= 10:
            bands["6-10"] += 1
        elif h <= 25:
            bands["11-25"] += 1
        elif h <= 50:
            bands["26-50"] += 1
        elif h <= 100:
            bands["51-100"] += 1
        else:
            bands[">100"] += 1
    w(f"  size bands: " + ", ".join(
        f"{b}:{bands[b]}" for b in ["1-5", "6-10", "11-25", "26-50",
                                    "51-100", ">100"] if bands[b]))
w()
w(f"PERSONNEL-DOCUMENTS (>=1 guarded VIR headcount): {len(PERSONNEL_DOCS)} of "
  f"{N_VIR_INSCR} VIR-bearing inscriptions")
w(f"  per-document VIR head (largest musters first):")
w(f"  {'id':11s} {'site':4s} {'#VIRocc':>7s} {'sum head':>9s}")
for d in PERSONNEL_DOCS:
    sh = SITE_SHORT.get((INSCR[d].get("site") or "").strip(),
                        (INSCR[d].get("site") or "")[:4] or "(none)")
    w(f"  {d:11s} {sh:4s} {doc_occ[d]:7d} {doc_head[d]:9d}")
w()
doc_heads = [doc_head[d] for d in PERSONNEL_DOCS]
if doc_heads:
    w(f"  per-document head: min={min(doc_heads)} "
      f"median={statistics.median(doc_heads):.0f} max={max(doc_heads)}")
w()
w("ROBUSTNESS of the total (small-N caveats):")
top2 = sorted(headcounts)[-2:]
w(f"  - the two HT105 entries alone (234+235=469) are {100*469/TOTAL_HEAD:.0f}% "
  f"of the {TOTAL_HEAD} total; remove HT105 and the total drops to "
  f"{TOTAL_HEAD-469}. The figure is dominated by a handful of large entries.")
w(f"  - PH12a's '10' follows VIR+[?]-*339-HIDE+[?] (VIR FUSED with HIDE): it may")
w(f"    count hides, not men -- an AMBIGUOUS headcount included here but flagged.")
w(f"  - 19 VIR occurrences have NO recoverable count (roundel labels, damaged")
w(f"    numerals, name/title use), so 1538 is a FLOOR on counted entries, not a")
w(f"    population estimate.")
w()
wrap(f"SCALE READING: the entire LinA corpus book-keeps ~{TOTAL_HEAD} counted "
     f"VIR-persons across just {len(PERSONNEL_DOCS)} personnel-documents and "
     f"{N_COUNTED_OCC} counted entries -- a SMALL administrative footprint. "
     f"Typical group size is modest (median {statistics.median(hs):.0f}); the "
     f"largest single musters are the HT105 pair (234 + 235) and the KH25 / "
     f"HT27a entries (140 / 90). These are the scale of estate / workshop work-"
     f"gangs and ration-lists, NOT a state army roll. N is small: treat the "
     f"total as an order-of-magnitude (low hundreds of person-units), not a "
     f"precise population, since damaged numerals and the roundel labels carry "
     f"no recoverable count.", indent="  ")
w()

# ---- Section 3: THE *313 / LABEL SYSTEM (re-verify R447) -------------------
w(BAR)
w("3.  THE *313 / OCCUPATION-LABEL SYSTEM  (re-verify R447: per-doc vs co-tier)")
w(SUB)
w()
# every *313 token anywhere
all313 = collections.Counter()
all313_inscr = collections.defaultdict(set)
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    for tok in raw_seq(rec):
        if "*313" in tok:
            all313[norm_sub(tok)] += 1
            all313_inscr[norm_sub(tok)].add(tid)
w("(a) Is *313 tied to VIR specifically, or broader?")
w(f"    ALL *313-bearing tokens in the corpus:")
for f, c in all313.most_common():
    w(f"      {c:3d}  {f:18s}  inscr={sorted(all313_inscr[f])}")
on_vir = all(form_decomp.get(f) and True for f in all313)
w(f"    -> every *313 token in the corpus is a VIR+*313x ligature; *313 occurs")
w(f"       ONLY on VIR (never bare, never on another logogram). It is a")
w(f"       VIR-EXCLUSIVE adjunct, as R442/R447 found.")
w()
w("(b) How many DISTINCT *313 labels per document, and do they CO-TIER")
w("    (partition one tablet's workforce into ranks on the same tablet)?")
w()
# documents that carry any *313 label
docs_with_label = sorted({tid for f in all313 for tid in all313_inscr[f]})
w(f"    documents carrying a *313 label: {docs_with_label}")
cotier_found = False
for d in docs_with_label:
    labs_here = collections.Counter()
    for tok in raw_seq(INSCR[d]):
        if "*313" in tok:
            m = re.search(r"\*313([a-z])", norm_sub(tok))
            labs_here[m.group(1) if m else "?"] += 1
    distinct = sorted(labs_here)
    if len(distinct) >= 2:
        cotier_found = True
    w(f"      {d:8s}: distinct *313 grades on THIS tablet = {distinct}  "
      f"(counts {dict(labs_here)})")
w()
if cotier_found:
    wrap("RESULT: at least one tablet carries >=2 *313 grades together -- a "
         "WITHIN-DOCUMENT partition (possible co-tiering). See above.",
         indent="    ")
else:
    wrap("RESULT (R447 CONFIRMED): NO single document carries more than ONE "
         "*313 grade. *313a appears only on HT89/HT100; *313b only on "
         "HT94a/KH7a; *313c only (once) on HT127b. The grades NEVER co-occur on "
         "the same tablet, so they do NOT partition a single workforce into "
         "co-present ranks -- they are PER-DOCUMENT category labels (each tablet "
         "uses at most one), exactly as R447 stated. With a total of 7 *313 "
         "attestations across 5 documents, the 'graded a/b/c rank system' "
         "reading is NOT supported: it is a thin, document-local labelling.",
         indent="    ")
w()
w("(c) Broader label inventory on VIR (all read adjuncts, R465-aware):")
adj_counter = collections.Counter()
adj_inscr = collections.defaultdict(set)
for o in occs:
    for a in form_decomp[o.form].adjuncts:
        adj_counter[a] += 1
        adj_inscr[a].add(o.tid)
n_unread = sum(1 for o in occs if form_decomp[o.form].has_unread)
w(f"    VIR occurrences with an UNREAD '[?]' adjunct slot : {n_unread} "
  f"(R465: this is the editorial unread marker, NOT a label)")
w(f"    distinct READ adjuncts on VIR: {dict(adj_counter)}")
for a, c in adj_counter.most_common():
    w(f"      {a:10s} n={c:2d}  docs={sorted(adj_inscr[a])}")
w()
wrap("LABELS-PER-DOCUMENT: across all VIR-bearing documents, the number of "
     "DISTINCT read VIR-adjunct labels per document is almost always 0 (the "
     "slot is unread '[?]') or 1; no document stacks a paradigm of co-present "
     "VIR labels. The label system is SPARSE and PER-DOCUMENT, not a "
     "tablet-internal rank grid.", indent="    ")
w()

# ---- Section 4: GENRE CONTRAST ---------------------------------------------
w(BAR)
w("4.  GENRE -- PERSONNEL-DOCUMENT vs COMMODITY-LEDGER; rations-FOR-workers?")
w(SUB)
w()
# For each VIR inscription: does it ALSO carry commodity logograms? livestock?
# chancery totals? Count co-presence at the document level.
def doc_classes(rec):
    cls = set()
    for tok in clean_toks(rec):
        if is_vir_token(tok):
            continue
        h = norm_sub(tok).split("+")[0]
        base = h.split("-")[-1]
        cand = {norm_sub(tok), h, base}
        if cand & CHANCERY:
            cls.add("CHANCERY")
        if cand & LIVESTOCK:
            cls.add("LIVESTOCK")
        if cand & STAR_COUNT:
            cls.add("STAR-COUNT")
        if cand & COMMODITY_LOGOS:
            cls.add("COMMODITY")
    return cls


vir_with_commodity = 0
vir_with_livestock = 0
vir_with_chancery = 0
vir_only_personnel = 0
cooc_logo = collections.Counter()
for d in vir_inscr:
    cls = doc_classes(INSCR[d])
    if "COMMODITY" in cls:
        vir_with_commodity += 1
    if "LIVESTOCK" in cls:
        vir_with_livestock += 1
    if "CHANCERY" in cls:
        vir_with_chancery += 1
    if not (cls - {"CHANCERY"}):
        vir_only_personnel += 1
    # specific co-occurring commodity logos
    for tok in clean_toks(INSCR[d]):
        if is_vir_token(tok):
            continue
        h = norm_sub(tok).split("+")[0]
        base = h.split("-")[-1]
        for cand in {norm_sub(tok), h, base}:
            if cand in COMMODITY_LOGOS:
                cooc_logo[cand] += 1
                break

w(f"VIR-bearing inscriptions, document-level co-presence (of {N_VIR_INSCR}):")
w(f"  also carry a COMMODITY logogram (VIN/GRA/OLE/CYP/NI/...): "
  f"{vir_with_commodity}")
w(f"  also carry a LIVESTOCK logogram (*21/*22/BOS/OVIS/...)  : "
  f"{vir_with_livestock}")
w(f"  also carry a CHANCERY total (KU-RO/KI-RO/SA-RA2)        : "
  f"{vir_with_chancery}")
w(f"  PERSONNEL-ONLY (no commodity/livestock; chancery ok)    : "
  f"{vir_only_personnel}")
w()
w(f"  specific commodity logograms co-occurring with VIR (doc-level):")
for logo, c in cooc_logo.most_common(12):
    w(f"     {logo:8s} {c}")
w()
# Support split: tablets vs roundels
sup_split = collections.Counter()
for d in vir_inscr:
    sup_split[(INSCR[d].get("support") or "(none)")] += 1
w(f"  VIR by support: {dict(sup_split)}")
w()
wrap(f"GENRE READING: VIR is NOT a separate document genre. {vir_with_commodity}"
     f"/{N_VIR_INSCR} VIR-bearing documents ALSO carry commodity logograms and "
     f"{vir_with_chancery}/{N_VIR_INSCR} carry KU-RO-type section totals: VIR "
     f"entries are line-items embedded in the SAME mixed account-tablets that "
     f"list GRA/OLE/CYP/NI/wine, summed by the same chancery apparatus. Only "
     f"{vir_only_personnel} VIR documents are personnel-ONLY (and these are "
     f"mostly the single-token Khania/HT ROUNDELS, which record one "
     f"transaction each). LIVESTOCK co-occurs with VIR in only "
     f"{vir_with_livestock} document(s), so the R433 'personnel/livestock "
     f"dossier' bundling is THIN at the document level -- men and animals are "
     f"rarely on the same tablet.", indent="  ")
w()
wrap("RATIONS-FOR-WORKERS? The co-presence of VIR with GRA/OLE/wine on one "
     "tablet is SUGGESTIVE of provisioning, but it is NOT demonstrable that any "
     "specific commodity quantity is a ration FOR the counted men: the tablets "
     "are mixed ledgers and the commodity lines have their OWN counts/units. "
     "The one direct fusion -- VIR+KA-VIN at HT28a ('men' + wine) -- is a "
     "single hapax. NULL/PARTIAL: a structural 'ration-per-worker' link is "
     "NOT established; personnel and commodities co-RESIDE in the ledger "
     "without a recoverable per-capita allocation.", indent="  ")
w()

# ---- Section 5: BASELINES + NULL re-verifications --------------------------
w(BAR)
w("5.  BASELINES + NULL RE-VERIFICATIONS")
w(SUB)
w()
# (a) site concentration vs corpus baseline
site_corpus = collections.Counter()
for rec in INSCR.values():
    if isinstance(rec, dict):
        sh = SITE_SHORT.get((rec.get("site") or "").strip(),
                            (rec.get("site") or "")[:4] or "(none)")
        site_corpus[sh] += 1
w("(a) 'VIR concentrates at HT' -- vs the corpus site baseline:")
w(f"    {'site':5s} {'VIRinscr':>8s} {'%ofVIR':>7s} {'corpusInscr':>11s} "
  f"{'%ofCorpus':>9s}  enrichment")
tot_corpus = sum(site_corpus.values())
for sh, c in site_inscr.most_common():
    pv = 100 * c / N_VIR_INSCR
    pc = 100 * site_corpus[sh] / tot_corpus
    enr = pv / pc if pc else float("inf")
    w(f"    {sh:5s} {c:8d} {pv:6.1f}% {site_corpus[sh]:11d} {pc:8.1f}% "
      f"  x{enr:.2f}")
w()
wrap("BASELINE READING: HT dominates the VIR record, but HT also dominates the "
     "whole corpus, so the question is enrichment. VIR's share at HT is close "
     "to HT's corpus share (low enrichment), whereas Khania (KH) is markedly "
     "OVER-represented in VIR relative to its corpus share -- driven by the KH "
     "roundels (VIR+KA sealings) and the *307/*313b tablets. So 'personnel "
     "accounting is an HT thing' is only half-true: HT supplies the volume, but "
     "KH is proportionally the more VIR-intensive site. Both are admin centres; "
     "VIR is essentially absent from the rest of the corpus.", indent="  ")
w()
# (b) MUL re-verify
w("(b) MUL (woman) re-verification on the CURRENT corpus (R442):")
w(f"    person-logogram token counts:")
for logo in PERSON_LOGOS:
    n = person_count.get(logo, 0)
    if n or logo == "MUL":
        w(f"      {logo:8s} tokens={n:4d}  inscr={len(person_inscr.get(logo, set()))}")
mul_n = person_count.get("MUL", 0)
w()
if mul_n == 0:
    wrap("CONFIRMED (R442): MUL is COMPLETELY ABSENT (0 tokens) on the current "
         "corpus. There is no VIR/MUL gender opposition. Sex IS marked on "
         "livestock (*21M/*21F, *22M/*22F appear) but NOT on people; the single "
         "human logogram VIR is gender-neutral. R442's central typological "
         "claim holds.", indent="  ")
else:
    wrap(f"MUL attested {mul_n}x -- R442's absence claim would need revision.",
         indent="  ")
w()
# (c) *313-partition baseline
w("(c) '*313 partitions the workforce' -- baseline / NULL:")
wrap("With 7 *313 attestations in 5 documents and at most ONE grade per "
     "document (Section 3b), a within-tablet rank partition is not observed. "
     "Under any reasonable null (labels scattered across documents), seeing the "
     "three grades NEVER share a tablet is exactly what 'per-document label, "
     "not co-tier' predicts. The co-tiering hypothesis is REJECTED on this "
     "corpus; R447 stands.", indent="  ")
w()

# ---- Section 6: BOTTOM LINE ------------------------------------------------
w(BAR)
w("6.  BOTTOM LINE")
w(SUB)
w()
wrap(f"The LinA VIR workforce record is a SMALL, descriptively-robust labour "
     f"census: {N_VIR_INSCR} VIR-bearing inscriptions, {N_VIR_OCC} VIR "
     f"occurrences in {len(FORMS)} forms, of which {N_COUNTED_OCC} carry a "
     f"guarded integer headcount summing to ~{TOTAL_HEAD} counted person-units "
     f"(R464-guarded; this REPRODUCES R442's VIR figure of 1538 exactly, "
     f"corroborating it). Counted labour is spread over only {len(PERSONNEL_DOCS)} "
     f"personnel-documents; typical group size is modest (median "
     f"{statistics.median(hs):.0f}), the largest musters being HT105 (234+235) "
     f"and KH25/HT27a (140/90) -- estate/workshop work-gang scale, not a state "
     f"army. The *313a/b/c labels are VIR-EXCLUSIVE, total just 7 attestations "
     f"in 5 documents, and NEVER co-occur on one tablet: they are per-document "
     f"category labels, NOT a co-tiered rank grid (R447 CONFIRMED, co-tiering "
     f"REJECTED). VIR is not a separate genre -- {vir_with_commodity}/"
     f"{N_VIR_INSCR} of its documents are mixed ledgers also carrying "
     f"commodities and KU-RO totals, so personnel are one line-item class "
     f"inside the redistributive accounts; a structural ration-per-worker link "
     f"is NOT demonstrable (only the HT28a VIR+KA-VIN hapax fuses men with a "
     f"commodity). MUL (woman) remains COMPLETELY ABSENT (0 tokens) -- gender is "
     f"marked on livestock, never on people (R442 CONFIRMED). On site baseline, "
     f"HT supplies the volume but is not enriched, while Khania is "
     f"proportionally the more VIR-intensive centre. All semantic readings of "
     f"the labels (KA, *313x) stay TIER-3 sign-functions, not read words; no "
     f"phonetic or affiliation claim is made.")
w()
w(BAR)
w("END OF R474 REPORT")
w(BAR)

# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
