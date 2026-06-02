"""R447 -- THE VIR + *313a/b/c GRADED ADJUNCT SERIES in Linear A.

Question
--------
R442 isolated a CLOSED graded *313a/b/c adjunct series that attaches ONLY to the
VIR ('man'/person) logogram and to nothing else in the corpus -- flagged as the
single best candidate for a graded personnel CATEGORY / STATUS / TIER set.
R428 had already called VIR's adjuncts a "graded man-classifier series."  R447
asks the concrete next question: WHAT do the three grades *313a, *313b, *313c
distinguish?  Status/rank tiers?  Age grades?  Occupation classes?  Collective
sizes?  Covert gender (LinA having no MUL)?  And is there a disciplined Linear-B
personnel-classification parallel?

Method
------
Walk the lineara.xyz corpus once.  Extract EVERY attestation of VIR+*313a,
VIR+*313b, VIR+*313c (and any bare *313a/b/c -- there are none).  Per grade
record: count, sites, scribes, find-spots, the attached quantity, the token that
PRECEDES it (named individual vs anonymous list-line vs section context), the
co-occurring tokens, and its position inside the inscription's entry list.
Then run four grade-distinguishing tests:

  (A) QUANTITY  -- do the three grades carry systematically different counts
                   (a status hierarchy: few high-status vs many low-status)?
  (B) CO-OCCURRENCE -- do the grades appear TOGETHER on one tablet (a roster
                   split into 3 tiers) or SEPARATELY (different documents/hands)?
  (C) SITE / SCRIBE -- are the grades site- or scribe-specific or pan-Cretan?
  (D) SEQUENCE  -- when (if) grades co-occur, is there a fixed a->b->c order?

then five HYPOTHESES (status/age/occupation/quantity/gender), a DISCIPLINED
Linear-B comparison (R317/R421 standard -- expect NULL), and a ROSTER
reconstruction for the tablets on which the grade sits inside a KU-RO-summed
entry list.

Discipline (R416 / R432 / R442 standard)
-----------------------------------------
The *313a/b/c series is VANISHINGLY THIN -- a total of 7 attestations across 5
inscriptions.  EVERY count below is reported with its raw n, every semantic
label (rank / age / occupation / collective / gender) is TIER-3 (exploratory)
and explicitly flagged THIN-DATA.  No quantitative-hierarchy or gender claim can
be load-bearing on 7 data points; this round MAPS the series and rules options
in/out, it does not decipher it.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r447_vir313_grade_series_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
Do NOT touch the 5 user-facing docs.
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
OUT_PATH = ROOT / "analysis" / "r447_vir313_grade_series_results.txt"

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
# TOKEN / NUMERAL HELPERS  (reused from R442 / R428)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

# The graded series under study.
GRADE_TOKENS = ["VIR+*313a", "VIR+*313b", "VIR+*313c"]
GRADE_LABEL = {"VIR+*313a": "a", "VIR+*313b": "b", "VIR+*313c": "c"}

# AB syllabary core (for spotting a personal-name prefix / a named bearer).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

# Chancery control words (section totals) -- NOT personal names / entries.
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU"}

# Commodity / accounting logograms (R374/R422) for co-occurrence labelling.
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "HIDE", "TELA", "TEL", "*164", "LANA",
    "*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm", "BOSf",
    "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311",
}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or re.match(r"^\.\d+$", s):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    if "mina" in s:
        return True
    return False


def is_integer(s: str) -> bool:
    return bool(NUM_RE.match((s or "").strip()))


def is_pn_like(tok: str) -> bool:
    """A multi-unit (or single-unit) hyphenated word built only of AB
    syllabograms -- the corpus shape of a personal name / lexeme."""
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY:
        return False
    units = t.split("-")
    return all(u in AB_SYLL for u in units) and len(units) >= 1


def raw_seq(rec) -> list[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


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


def neighbours(seq: list[str], j: int) -> tuple[str, str]:
    """Previous / next NON-divider tokens around index j (skip WS/breaks)."""
    prv = nxt = ""
    for k in range(j - 1, -1, -1):
        if seq[k] not in WS:
            prv = seq[k]
            break
    for k in range(j + 1, len(seq)):
        if seq[k] not in WS:
            nxt = seq[k]
            break
    return prv, nxt


# =====================================================================
# WALK THE CORPUS -- collect every *313-grade attestation
# =====================================================================
class GOcc:
    __slots__ = ("tid", "site", "scribe", "findspot", "support", "supclass",
                 "prev", "nxt", "qty", "named", "idx")

    def __init__(self, tid, site, scribe, findspot, support, supclass,
                 prev, nxt, qty, named, idx):
        self.tid = tid
        self.site = site
        self.scribe = scribe
        self.findspot = findspot
        self.support = support
        self.supclass = supclass
        self.prev = prev          # preceding non-divider token
        self.nxt = nxt            # following non-divider token
        self.qty = qty            # following integer count (None if absent)
        self.named = named        # True if preceded by a PN-like word
        self.idx = idx            # position index in raw_seq


grade_occ: dict[str, list[GOcc]] = collections.defaultdict(list)
tablet_grades: dict[str, set] = collections.defaultdict(set)   # tid -> {grades}
grade_cooc: dict[str, collections.Counter] = collections.defaultdict(
    collections.Counter)                                       # grade -> co-tokens
# also: any BARE *313a/b/c (no VIR)?
bare_313: collections.Counter = collections.Counter()

# Cache full inscription rows for the roster reconstruction.
INSCR_ROWS: dict[str, dict] = {}

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    short = SITE_SHORT.get(site, site[:4] if site else "(none)")
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    findspot = (rec.get("findspot") or "").strip()
    support = (rec.get("support") or "").strip() or "(none)"
    sclass = support_class(rec)
    seq = raw_seq(rec)
    nseq = [norm_sub(t) for t in seq]

    # bare *313 detection (a *313a/b/c sign NOT fused to VIR)
    for t in nseq:
        if re.fullmatch(r"\*?313[abc]", t):
            bare_313[t] += 1

    grades_here = set()
    for j, tok in enumerate(nseq):
        if tok in GRADE_TOKENS:
            grades_here.add(tok)
            prv, nxt = neighbours(seq, j)
            prvn = norm_sub(prv)
            qty = int(norm_sub(nxt)) if is_integer(norm_sub(nxt)) else None
            named = is_pn_like(prv)
            occ = GOcc(tid, short, scribe, findspot, support, sclass,
                       prvn, norm_sub(nxt), qty, named, j)
            grade_occ[tok].append(occ)
            # co-occurring tokens on the same inscription (logograms / entries)
            for o2 in nseq:
                if o2 in WS or o2 in GRADE_TOKENS:
                    continue
                if not is_numeral(o2):
                    grade_cooc[tok][o2] += 0  # ensure key set later
    if grades_here:
        tablet_grades[tid] = grades_here
        INSCR_ROWS[tid] = rec

# co-occurrence proper (per inscription, once each)
grade_cooc = collections.defaultdict(collections.Counter)
for tid in tablet_grades:
    rec = INSCR_ROWS[tid]
    nseq = [norm_sub(str(t).strip()) for t in (rec.get("transliteratedWords") or [])]
    present = tablet_grades[tid]
    seen = set(t for t in nseq if t not in WS and not is_numeral(t)
               and t not in GRADE_TOKENS)
    for g in present:
        for t in seen:
            grade_cooc[g][t] += 1

# tablet-base (sides merged: HT94a + HT94b -> HT94)
base_grades: dict[str, set] = collections.defaultdict(set)
for tid, gs in tablet_grades.items():
    base = re.sub(r"[ab]$", "", tid)
    base_grades[base] |= gs


# =====================================================================
# ROSTER PARSER -- (entry, attached-quantity) pairs for a KU-RO-summed list
# =====================================================================
def parse_roster(rec) -> list[tuple[str, str]]:
    """Walk the token stream as ENTRY <number(s)> pairs (an account list).
    Numbers/fractions following an entry token are its quantity."""
    seq = raw_seq(rec)
    nseq = [norm_sub(t) for t in seq]
    pairs: list[tuple[str, str]] = []
    i = 0
    while i < len(nseq):
        t = nseq[i]
        if t in WS or t == "" or t == DAMAGE:
            i += 1
            continue
        if is_numeral(t):
            # a number with no preceding entry (rare) -- attach to previous
            if pairs:
                ent, num = pairs[-1]
                pairs[-1] = (ent, (num + " " + seq[i]).strip())
            i += 1
            continue
        nums = []
        k = i + 1
        while k < len(nseq):
            if nseq[k] in WS or nseq[k] == DAMAGE:
                k += 1
                continue
            if is_numeral(nseq[k]):
                nums.append(seq[k])
                k += 1
            else:
                break
        pairs.append((t, " ".join(nums)))
        i = k
    return pairs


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

TOTAL_ATT = sum(len(grade_occ[g]) for g in GRADE_TOKENS)
TOTAL_INSCR = len(tablet_grades)

w(BAR)
w("R447 -- THE VIR + *313a/b/c GRADED ADJUNCT SERIES")
w(BAR)
w()
w(f"Corpus: {DATA}  ({N_INSCR} inscriptions)")
w(f"Total *313-grade attestations : {TOTAL_ATT}   in {TOTAL_INSCR} inscriptions")
for g in GRADE_TOKENS:
    w(f"   {g:14s} : {len(grade_occ[g])} attestation(s) in "
      f"{len(set(o.tid for o in grade_occ[g]))} inscription(s)")
w(f"   bare *313a/b/c (no VIR) : {dict(bare_313) if bare_313 else 'NONE'}")
w()
w("**** THIN-DATA WARNING ****")
wrap("The entire *313a/b/c series is 7 attestations across 5 inscriptions. "
     "Every count below is the raw n. NO quantitative-hierarchy, gender, or "
     "age claim can be load-bearing on this sample. This round MAPS the series "
     "and rules hypotheses in/out; all semantic labels are TIER-3 (exploratory) "
     "and flagged THIN-DATA. The series is genuinely CLOSED and VIR-EXCLUSIVE "
     "(R442) -- that structural fact is robust; its MEANING is not yet "
     "recoverable.", indent="  ")
w()


# ---- Section 1: PER-GRADE ATTESTATION DOSSIER ------------------------------
w(BAR)
w("1.  PER-GRADE ATTESTATION DOSSIER")
w(SUB)
w()
for g in GRADE_TOKENS:
    occs = grade_occ[g]
    if not occs:
        w(f"  {g}  [grade {GRADE_LABEL[g]}]  -- 0 attestations")
        w()
        continue
    qtys = [o.qty for o in occs if o.qty is not None]
    sites = collections.Counter(o.site for o in occs)
    scribes = collections.Counter(o.scribe for o in occs)
    findspots = collections.Counter(o.findspot for o in occs if o.findspot)
    supports = collections.Counter(o.support for o in occs)
    w(f"  {g}  [grade {GRADE_LABEL[g]}]  -- {len(occs)} attestation(s)")
    w(f"     sites      : {dict(sites)}")
    w(f"     scribes    : {dict(scribes)}")
    w(f"     find-spots : {dict(findspots) if findspots else '(none recorded)'}")
    w(f"     support    : {dict(supports)}")
    if qtys:
        mean = statistics.mean(qtys)
        w(f"     quantities (count following the grade): {sorted(qtys)}  "
          f"min={min(qtys)} max={max(qtys)} mean={mean:.1f} sum={sum(qtys)}")
    else:
        w(f"     quantities : (none directly following)")
    # per-occurrence context line
    w(f"     occurrences:")
    for o in occs:
        kind = "NAMED-by-PN" if o.named else "anon-list-line"
        w(f"        {o.tid:8s} @{o.site:3s} [{o.scribe}]: "
          f"prev={o.prev!r:14s} qty={o.qty}  ({kind})")
    w()


# ---- Section 2: GRADE-DISTINGUISHING ANALYSIS ------------------------------
w(BAR)
w("2.  GRADE-DISTINGUISHING ANALYSIS  (A quantity / B co-occurrence / C site / "
  "D sequence)")
w(SUB)
w()

# (A) QUANTITY
w("(A) QUANTITY -- do the grades carry systematically different counts?")
all_q = {g: [o.qty for o in grade_occ[g] if o.qty is not None]
         for g in GRADE_TOKENS}
for g in GRADE_TOKENS:
    qs = all_q[g]
    if qs:
        w(f"      {g} [{GRADE_LABEL[g]}] : {sorted(qs)}  "
          f"(mean {statistics.mean(qs):.1f}, range {min(qs)}-{max(qs)})")
    else:
        w(f"      {g} [{GRADE_LABEL[g]}] : (no counts)")
# rank-by-mean
means = [(g, statistics.mean(all_q[g])) for g in GRADE_TOKENS if all_q[g]]
means.sort(key=lambda x: x[1])
order_by_q = " < ".join(f"{GRADE_LABEL[g]}({m:.0f})" for g, m in means)
w(f"      ascending by mean count: {order_by_q}")
wrap("READING (THIN-DATA): the per-grade counts are a={13,16}, b={4,10,18,18}, "
     "c={24}. Ranges OVERLAP almost completely (b spans 4-18, straddling a; c's "
     "single value 24 is just above). There is NO clean monotone "
     "small->medium->large or few->many hierarchy, and with 1-4 points per "
     "grade no quantitative-tier reading is supportable. The counts are "
     "MODERATE for all three (single/low-double digits), unlike the LARGE "
     "round headcounts that VIR+KA carries (58, 62 -- the work-gang total). So "
     "*313-graded VIR entries are SMALL counted groups, not gang totals -- but "
     "the grade does NOT encode group SIZE in any monotone way. REJECT "
     "'quantity/collective-size' as the distinguishing axis.", indent="      ")
w()

# (B) CO-OCCURRENCE
w("(B) CO-OCCURRENCE -- do grades appear TOGETHER (roster tiering) or SEPARATELY?")
w()
w("    Grade x inscription matrix:")
for tid in sorted(tablet_grades):
    site = (INSCR_ROWS[tid].get("site") or "")
    w(f"        {tid:8s} @{SITE_SHORT.get(site, site[:4]):4s}: "
      f"{sorted(GRADE_LABEL[g] for g in tablet_grades[tid])}")
w()
w("    Grade x tablet-BASE (sides merged):")
multi = []
for base in sorted(base_grades):
    gs = sorted(GRADE_LABEL[g] for g in base_grades[base])
    flag = "  <== MULTIPLE GRADES" if len(gs) >= 2 else ""
    if len(gs) >= 2:
        multi.append(base)
    w(f"        {base:8s}: {gs}{flag}")
w()
w(f"    Tablets carrying >=2 DISTINCT grades: {multi if multi else 'NONE'}")
w()
wrap("DECISIVE RESULT: NO tablet carries two different grades. Each of the 5 "
     "inscriptions uses EXACTLY ONE grade throughout (HT89=a, HT100=a, "
     "HT94=b, KH7=b, HT127=c). The grades therefore do NOT tier a single "
     "workforce into a/b/c columns on one roster. The choice of grade is a "
     "DOCUMENT-LEVEL (and, see C, scribe-level) property: a given tablet's "
     "personnel are all booked under one grade. This RULES OUT the 'one roster "
     "split into 3 ranked tiers' model and points instead to the grade marking "
     "WHICH KIND OF PERSONNEL-DOCUMENT / which accounting context this is "
     "(TIER-3).", indent="      ")
w()

# (C) SITE / SCRIBE
w("(C) SITE / SCRIBE -- site- or scribe-specific, or pan-Cretan?")
w()
for g in GRADE_TOKENS:
    sites = collections.Counter(o.site for o in grade_occ[g])
    scribes = collections.Counter(o.scribe for o in grade_occ[g])
    w(f"      {g} [{GRADE_LABEL[g]}]: sites={dict(sites)}  scribes={dict(scribes)}")
w()
wrap("READING: grade-a is HT-only (HT89 = HT Scribe 2; HT100 = unattributed "
     "HT hand). grade-c is HT-only (HT127, unattributed). grade-b is the ONLY "
     "one that crosses sites: HT94 (HT Scribe 9) AND KH7 (KH Scribe 2). So the "
     "series is NOT a single pan-Cretan rank ladder used uniformly: a and c "
     "look HT-LOCAL, and even within HT three different hands (Scribe 2, Scribe "
     "9, unattributed) each use a different grade. This scribe/site patterning "
     "is more consistent with the grade being a CHANCERY/scribal classifier "
     "convention (which office or document-type books the men) than with a "
     "corpus-wide social-rank system. THIN-DATA: 1-2 hands per grade.",
     indent="      ")
w()

# (D) SEQUENCE
w("(D) SEQUENCE -- when grades co-occur, is there a fixed a->b->c order?")
wrap("Not applicable: no two grades EVER co-occur (see B), so there is no "
     "within-tablet ordering to read. The a/b/c labels are GORILA "
     "sign-variant indices (palaeographic sub-forms of base sign *313), not an "
     "observed ranking sequence in the data. Any 'a<b<c = junior<...<senior' "
     "reading would be imposed, not attested.", indent="      ")
w()


# ---- Section 3: HYPOTHESES --------------------------------------------------
w(BAR)
w("3.  HYPOTHESES FOR THE *313a/b/c DISTINCTION  (all TIER-3, THIN-DATA)")
w(SUB)
w()
named_b = sum(1 for o in grade_occ["VIR+*313b"] if o.named)
total_b = len(grade_occ["VIR+*313b"])
w(f"  Key discriminating observation -- the PRECEDING token:")
for g in GRADE_TOKENS:
    nm = sum(1 for o in grade_occ[g] if o.named)
    tot = len(grade_occ[g])
    w(f"     {g} [{GRADE_LABEL[g]}]: preceded by a PERSONAL NAME in {nm}/{tot} "
      f"occurrences")
w()
wrap("At KHANIA (KH7a) all three VIR+*313b entries are each preceded by a "
     "distinct PERSONAL NAME (E-NA-SI, QA-TI-KI, KO-E) and followed by a small "
     "count + a CYP+D ration -- i.e. grade-b there tags a NAMED INDIVIDUAL "
     "drawing a ration. At HT (HT89/HT100/HT94/HT127) every grade entry is an "
     "ANONYMOUS list-line preceded by a number, summed by KU-RO -- i.e. a "
     "headcount line in a census. So the SAME grade (b) is used both for named "
     "individuals (KH) and anonymous counted groups (HT). This register split "
     "is by SITE/scribe, not by grade.", indent="  ")
w()
w("  H1  STATUS / RANK tiers (senior/junior, free/dependent)")
wrap("WEAK. The decisive evidence against a single rank ladder is (B)+(C): the "
     "grades never co-occur to form a ranked column, and a/c are HT-local while "
     "b crosses sites. A genuine senior/junior tiering would be expected to "
     "appear TOGETHER on a roster (as LinB o-pa-wo-ta sub-totals do). Cannot be "
     "excluded as a per-document category, but the 'tiered rank' shape is "
     "absent. TIER-3 / disfavoured.", indent="      ")
w()
w("  H2  AGE grades (adult/adolescent/child)")
wrap("DISFAVOURED. R442 found NO dedicated child/junior person logogram and no "
     "ko-wo/ko-wa-style age scaffold anywhere in LinA. Three age bands on one "
     "'man' sign would again be expected to co-list on a household roster (as "
     "LinB MUL + ko-wa + ko-wo do); they never do here. No positive age signal. "
     "TIER-3 / disfavoured.", indent="      ")
w()
w("  H3  OCCUPATION / FUNCTION classes")
wrap("PLAUSIBLE. The document-level (not within-roster) use of a single grade, "
     "and the scribe/site patterning, fit a reading where each grade names a "
     "FUNCTION/category of men handled by a particular account (e.g. one "
     "tablet's men are all 'class-b'). At KH the class-b men are individually "
     "named ration-recipients; at HT class-a/b/c men are counted in commodity "
     "ledgers. An occupational/functional category that is fixed per document "
     "is consistent with the data, but UNDERDETERMINED -- we cannot name the "
     "functions. TIER-3 / the least-bad positive reading.", indent="      ")
w()
w("  H4  QUANTITY / collective SIZE (small/medium/large groups)")
wrap("REJECTED (see 2A). Counts overlap across grades with no monotone "
     "ordering; all are moderate (4-24), distinct from VIR+KA's large gang "
     "totals (58/62). The grade does not encode group size.", indent="      ")
w()
w("  H5  GENDER (covert m/f/mixed, given LinA has no MUL)")
wrap("DISFAVOURED. A three-way grade is a poor fit for a binary or "
     "binary-plus-mixed gender system, and R442 established that LinA marks sex "
     "on LIVESTOCK (*21M/F, *22M/F) but treats PEOPLE with the single "
     "sex-unmarked VIR. If gender were encoded one would expect a TWO-way "
     "(m/f) split, not a/b/c, and one would expect it on the high-frequency "
     "VIR+KA/VIR+[?] forms too. No gender signal. TIER-3 / disfavoured.",
     indent="      ")
w()
w("  BEST-SUPPORTED: H3 (per-document OCCUPATION/FUNCTION/category class), with "
  "H1 (status) not excludable. H2/H4/H5 are positively disfavoured by the data.")
w()


# ---- Section 4: LINEAR B COMPARISON (DISCIPLINED) --------------------------
w(BAR)
w("4.  LINEAR B PERSONNEL-CLASSIFICATION PARALLEL  (R317/R421 discipline)")
w(SUB)
w()
wrap("LinB personnel tablets (Pylos Aa/Ab/Ad, Knossos Ak) classify work-gangs "
     "by: (i) the MUL/VIR logograms + ko-wo/ko-wa (boy/girl) AGE-GRADE counts; "
     "(ii) an occupational/ethnic TITLE word (e-ke-ro-qo-no, ki-ni-di-ja, "
     "a-pu-ko-wo-ko); and (iii) status adjuncts such as TA/DA-style markers and "
     "o-pa / ne-wo (new) qualifiers. The closest formal analogue to a 'graded "
     "adjunct on the man-sign' would be a status/condition qualifier on a "
     "personnel count.", indent="  ")
w()
wrap("VERDICT: NULL / no specific equation. Applying the R317/R421 standard "
     "(reject unless form + position + function all align): (1) the LinB age "
     "scaffold is built from SYLLABIC words (ko-wo/ko-wa), not a graded "
     "logogram-adjunct, and LinA has no such words -- so *313a/b/c is NOT a "
     "ko-wo/ko-wa parallel. (2) LinB occupational titles are full syllabic "
     "words, not a closed 3-member sign series. (3) The one true structural "
     "echo is GENERIC, not specific: both scripts CLASSIFY a person-logogram by "
     "an adjunct rather than leaving it bare. That is a shared Aegean "
     "administrative habit, not a decipherable cognate. No phonetic or lexical "
     "LinB value can be transferred to *313a/b/c. (NULL is the expected and "
     "correct outcome under R421.)", indent="  ")
w()


# ---- Section 5: ROSTER RECONSTRUCTION --------------------------------------
w(BAR)
w("5.  ROSTER RECONSTRUCTION  (the *313 grade inside a KU-RO-summed list)")
w(SUB)
w()
wrap("Although the grades do not co-tier, each grade entry SITS INSIDE a "
     "personnel/commodity roster closed by a KU-RO total. Below, each tablet is "
     "parsed as ENTRY -> attached count, with the *313 grade line marked. This "
     "shows HOW a *313-graded line participates in an administrative list.",
     indent="  ")
w()

for tid in ["HT89", "HT94a", "HT127b", "HT100", "KH7a"]:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        continue
    pairs = parse_roster(rec)
    site = rec.get("site")
    w(f"  --- {tid} @{SITE_SHORT.get(site, site)} "
      f"(scribe={rec.get('scribe') or '(none)'}; support={rec.get('support')}) ---")
    # determine the personnel header section vs the commodity section
    running = 0
    for ent, num in pairs:
        is_grade = ent in GRADE_TOKENS
        is_kuro = ent in CHANCERY or ent.startswith("KU-RO") or ent.startswith("KI-RO")
        mark = ""
        if is_grade:
            mark = f"   <== *313 GRADE {GRADE_LABEL[ent]}"
        elif is_kuro:
            mark = "   <== SECTION TOTAL (KU-RO/SA-RA2)"
        w(f"        {ent:26s} {num:12s}{mark}")
    w()

w("  ROSTER READINGS:")
wrap("* HT89 (HT Scribe 2): a personnel-section list -- *305(23), JU+*317+QE(22), "
     "MA-I-MI(24), VIR+*313a(13), TA-RA(5) -- summed KU-RO 87 (=23+22+24+13+5), "
     "then a SEPARATE commodity tail (CYP/NI/VIN). So VIR+*313a is ONE class of "
     "men among several entry-types being counted and totalled; the 'a' men are "
     "13 of an 87-unit section.", indent="    ")
wrap("* HT94a (HT Scribe 9, the R433 personnel desk): VIR+[?](62), *86(20), "
     "TI+A(7), VIR+*313b(18), TA(4) -> KU-RO 110, then a commodity tail. The "
     "'b' men are 18 within a 110-unit personnel section headed by the large "
     "generic VIR+[?] gang (62) -- i.e. a sub-class beside an undifferentiated "
     "VIR block.", indent="    ")
wrap("* HT127b: ...NE(13) | KU-RO | *307(156), KU(72), VIR+*313c(24), "
     "KI+MU(15), *301(11), KI+MU(14) -> KU-RO 291. The 'c' men (24) are one "
     "line in a large mixed section (291) dominated by the *307 count-unit "
     "(156). Grade-c sits among *NNN count-units, not among named persons.",
     indent="    ")
wrap("* HT100: VIR+KA(58) heads the men, then ... VIR+*313a(16) -> KU-RO 97, "
     "commodity tail. NOTE the COLLECTIVE VIR+KA (58, a gang total) and the "
     "GRADED VIR+*313a (16) sit in the SAME section: the grade marks a distinct, "
     "smaller class of men separate from the big undifferentiated KA-gang.",
     indent="    ")
wrap("* KH7a (KH Scribe 2): NOT an anonymous census but a NAMED ration roster: "
     "[PN E-NA-SI] VIR+*313b 10 + CYP+D ; [PN QA-TI-KI] VIR+*313b 4 + CYP+D ; "
     "[PN KO-E] VIR+*313b 18 + CYP+D. Three named individuals, each with a "
     "headcount of grade-b men and a CYP+D (cyperus/spice or wine) ration. This "
     "is the clearest single document: at Khania the *313b classifier labels "
     "the men attached to a named overseer/recipient who draws rations for "
     "them.", indent="    ")
w()
wrap("SYNTHESIS of the rosters: a *313-graded VIR line is consistently a SINGLE "
     "personnel CLASS-LINE inside a KU-RO-summed account -- at HT an anonymous "
     "headcount among other entry-types (and alongside, but distinct from, the "
     "big VIR+KA gang and the *NNN count-units); at KH a per-overseer named "
     "ration allocation. The grade picks out WHICH class of men this line "
     "counts; the documents never juxtapose two grades, so the three grades are "
     "alternative class-labels used by different accounts/hands, not co-tiers "
     "of one workforce. (All TIER-3, THIN-DATA.)", indent="  ")
w()


# ---- Section 6: BOTTOM LINE ------------------------------------------------
w(BAR)
w("6.  BOTTOM LINE -- THE VIR + *313a/b/c SERIES")
w(SUB)
w()
wrap("The *313a/b/c series is a CLOSED, strictly VIR-exclusive set of three "
     "sign-variants (R442) -- but it is evidentially TINY: 7 attestations in 5 "
     "inscriptions (a=2, b=4, c=1; no bare *313). Mapping it yields four firm "
     "DISTRIBUTIONAL facts and one firm NEGATIVE. FACTS: (1) the grades NEVER "
     "co-occur -- each tablet uses exactly one grade, so they are document/"
     "scribe-level labels, NOT tiers of one roster; (2) grade-a and grade-c are "
     "HT-local, only grade-b crosses to Khania, and within HT three different "
     "hands each use a different grade -- the series patterns by office/scribe, "
     "not as a uniform pan-Cretan ladder; (3) the attached counts are all "
     "MODERATE (4-24) and OVERLAP across grades with no monotone ordering, "
     "unlike the large VIR+KA gang totals (58/62); (4) a *313-graded line is "
     "always a single personnel CLASS-LINE inside a KU-RO-summed account -- an "
     "anonymous headcount at HT, a per-overseer named ration roster at KH "
     "(KH7a: E-NA-SI / QA-TI-KI / KO-E each + VIR+*313b + CYP+D). NEGATIVE: "
     "the data positively DISFAVOUR the quantity-size (H4), gender (H5), and "
     "age (H2) readings, and the never-co-occurring pattern argues against a "
     "single senior/junior RANK ladder (H1). The least-bad positive reading is "
     "H3 -- a per-document OCCUPATION/FUNCTION/category class of men -- but it "
     "is UNDERDETERMINED and remains TIER-3. The Linear-B comparison is NULL: "
     "the only echo is the generic Aegean habit of CLASSIFYING the person-sign "
     "by an adjunct (LinB does it with ko-wo/ko-wa words and occupational "
     "titles, not a graded logogram series); no phonetic/lexical value "
     "transfers. BOTTOM LINE: *313a/b/c is a real, closed, VIR-exclusive "
     "personnel-CLASSIFIER series whose three grades are alternative, "
     "per-document/per-scribe CATEGORY labels for counted men (most plausibly "
     "functional/occupational classes), NOT age, gender, group-size, or a "
     "co-tiered rank hierarchy -- and on 7 attestations its precise semantics "
     "stay TIER-3 pending more text.")
w()
w(BAR)
w("END OF R447 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
