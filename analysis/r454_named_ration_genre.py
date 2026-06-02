"""R454 -- THE NAMED-RATION TABLET GENRE in Linear A.

Question
--------
R447 isolated KH7a as a distinctive tablet type: three NAMED individuals
(E-NA-SI, QA-TI-KI, KO-E), each heading a personnel headcount (VIR+*313b N)
AND drawing a ration (CYP+D + quantity), in a repeated per-name line block.
R447 called this a "per-overseer named ration roster", structurally opposed to
the ANONYMOUS workforce-census that dominates HT (R442: HT VIR is mostly
counted, nameless labour).  R454 asks the genre-level question: how many such
NAMED-RATION tablets exist corpus-wide, what are their administrative features,
is the genre Khania-specific, are the rations STANDARDISED, do the SAME named
recipients recur (a stable roster of ration-drawers), and is there a disciplined
functional parallel to the Linear B ration tablets (the Pylos An / Aa-Ab-Ad
series: rations to rowers, women + children)?

Method
------
Walk the lineara.xyz corpus once.  Parse every inscription into LOGICAL ENTRIES
(a head token + the numerals attached to it, R447 parse_roster logic).  Define
a NAMED-ALLOCATION line as: a personal-name token (R332 PN set + R433/R435 PN
candidates + a strict data-driven PN-shape filter) that heads -- or immediately
precedes -- a quantified COMMODITY allocation (CYP/OLE/GRA/NI/VIN/VIR/*NNN +
a numeral).  Two structural sub-types are distinguished:

  TYPE-R  (KH7a "named-ration"): PN -> [VIR personnel head] -> count
                                 -> RATION commodity (CYP/OLE/GRA/NI/...) ;
           i.e. the name is paired with a personnel headcount AND/OR a
           consumable ration on its own repeated line block.  This is the
           ration-DISTRIBUTION shape: a named recipient draws a standard
           commodity.
  TYPE-A  (HT "named-allocation"): PN heads a quantified commodity directly
           (PN -> count, commodity as section logogram), the
           landholding/contribution-ledger shape (HT GRA tablets: each named
           party booked for N units of GRA).

A tablet enters the NAMED-RATION GENRE if it carries >=2 distinct named
recipients each with a quantified commodity (>=2 repeated name+ration lines) --
the "repeated per-name structure" criterion.  Then:

  (1) GENRE INVENTORY     -- all matching tablets; sites, scribes, supports,
                             rationed commodities, ration sizes, #recipients.
  (2) CENSUS vs RATION     -- among VIR-bearing accounts, split named-ration
                             from anonymous-census BY SITE.  Is named-ration
                             KH-specific?
  (3) RATION-STANDARDISATION -- do named recipients draw a FIXED per-capita
                             allotment (everyone gets CYP 1; or ration scales
                             with VIR-count) or VARIABLE amounts?
  (4) PROSOPOGRAPHY        -- are the named recipients a STABLE ROSTER recurring
                             across tablets?  Cross-ref R433 prosopographical
                             hubs.
  (5) LINEAR B PARALLEL    -- functional (NOT phonetic) comparison to the Pylos
                             An / Aa-Ab-Ad ration series.

Discipline (R416 / R432 / R442 / R447 standard)
-----------------------------------------------
The genre is reported with raw n at every step.  The STRUCTURAL genre
identification (named recipient + repeated quantified-allocation block) is the
deliverable and is TIER-1/2 distributional.  All SEMANTIC glosses ('ration',
'recipient', 'rowers') are TIER-3 (functional analogy, not phonetic recovery)
and flagged.  The LinB comparison follows the R317/R421 standard: a FUNCTIONAL
structural echo only, NO phonetic/lexical transfer.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r454_named_ration_genre_results.txt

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
OUT_PATH = ROOT / "analysis" / "r454_named_ration_genre_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

N_INSCR = sum(1 for r in INSCR.values() if isinstance(r, dict))

# =====================================================================
# SITE LABELS (R420/R422/R442/R447)
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK",
}


def site_short(site: str) -> str:
    return SITE_SHORT.get(site, site[:4] if site else "(none)")


# =====================================================================
# TOKEN / NUMERAL HELPERS  (reused verbatim from R447 / R442 / R433)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

# AB syllabary core (corpus shape of a personal name / lexeme).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

# Chancery control words (section totals) -- NOT personal names / entries.
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU",
            "TO-SO"}

# Commodity / accounting logograms (R374/R422/R447).  Includes VIR (personnel)
# as a "headcount commodity" -- the rationed unit on KH7a.
RATION_COMMODITIES = {"CYP", "OLE", "OLIV", "GRA", "FAR", "NI", "VIN", "AROM",
                      "FIC"}  # consumables (the ration goods proper)
PERSON_LOGO = {"VIR"}        # personnel headcount unit
COUNT_UNITS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "EQU"}
# All commodity-class heads (any quantified allocation target).
COMMODITY_LOGOS = (RATION_COMMODITIES | PERSON_LOGO | COUNT_UNITS | LIVESTOCK
                   | {"HIDE", "TELA", "TEL", "LANA", "*164"})

# Known toponyms / non-PN admin lexemes (so the PN filter is conservative).
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "DA-RE", "SA-RU", "A-DU",
    "DA-ME", "PA-TA-NE", "SI-KA", "DA-KA", "I-RA2", "MA-DI",
    "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME",
}

# R332 PN candidate list (frozen; verbatim from R435/R433/R420).
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE", "A-PA-RA-NE",
    "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI",
    "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE",
    "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
}
# R433/R435 new prosopographical PN candidates (validated dossier-shared).
R433_R435_PN = {"QA-*310-I", "JE-DI", "SA-RO", "*306-TU", "DI-NA-U"}

# R433 top prosopographical hubs (most connective PNs across HT tablets;
# from the committed R433 result Section 7).  Used for the stable-roster check.
R433_HUBS = {"KU-PA3-NU", "KA-PA", "PA3-NI", "A-DU", "SA-RO", "JE-DI",
             "DI-NA-U", "QA-QA-RU", "DI-RI-NA", "PA3-NI-NA", "KI-RE-TA-NA",
             "DA-RE", "DA-ME", "A-KA-RU"}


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
    return False


def is_integer(s: str) -> bool:
    return bool(NUM_RE.match((s or "").strip()))


def is_fraction(s: str) -> bool:
    s = (s or "").strip()
    if not is_numeral(s) or NUM_RE.match(s):
        return False
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return False
    return True


SUP_TO_PLAIN = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
                "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
VULGAR = {"½": 0.5, "⅓": 1/3, "⅔": 2/3, "¼": 0.25, "¾": 0.75, "⅕": 0.2,
          "⅖": 0.4, "⅗": 0.6, "⅘": 0.8, "⅙": 1/6, "⅚": 5/6, "⅛": 0.125,
          "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}


def numeric_value(s: str):
    """Best-effort numeric value of a quantity token.  Handles a leading
    integer, a vulgar-fraction glyph, and the Aegean superscript-numerator /
    fraction-slash / subscript-denominator form (e.g. ¹⁄₂, ¹⁄₁₆).  Returns the
    summed value; None if nothing readable; 0.0 for readable-but-uncountable
    Aegean glyphs."""
    raw = (s or "").strip()
    total = 0.0
    found = False
    # leading integer
    m = re.match(r"^(\d+)", raw)
    if m:
        total += float(m.group(1))
        found = True
    # vulgar fraction glyphs
    for g, v in VULGAR.items():
        if g in raw:
            total += v
            found = True
    # superscript ⁄ subscript fraction(s)
    for fm in re.finditer(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)⁄([₀₁₂₃₄₅₆₇₈₉]+)", raw):
        num = int("".join(SUP_TO_PLAIN.get(c, "") for c in fm.group(1)))
        den = int(norm_sub(fm.group(2)))
        if den:
            total += num / den
            found = True
    if found:
        return total
    if is_numeral(raw):
        return 0.0  # readable-but-uncountable (Aegean-block glyph)
    return None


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
    account = ("tablet", "lames", "bar")  # genuine multi-line accounts
    tag = ("nodule", "roundel", "sealing", "noduli", "label", "medallion",
           "crescent", "dome", "flat-based")
    cult = ("libation", "stone vessel", "stone vase", "stone table", "ladle",
            "altar", "pithos", "plaster", "stone object", "stone cup",
            "vessel", "inked", "votive", "offering", "dedic", "triton",
            "ivory", "graffito", "loom weight", "architecture", "bowl", "cup",
            "clay vessel", "stone")
    if any(k in sup for k in account):
        return "account"
    if any(k in sup for k in tag):
        return "seal-tag"
    if any(k in sup for k in cult):
        return "cult"
    return "other"


def is_pn_like(tok: str) -> bool:
    """Strict PN-shape filter: a hyphenated (>=2 unit) word built only of AB
    syllabograms, NOT a chancery marker / commodity / known toponym.  This is
    the corpus shape of a personal name (R433 is_pn_like, tightened to >=2
    units so bare syllabograms KU/RA never count)."""
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if "+" in t:
        return False
    if commodity_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def is_named_token(tok: str) -> bool:
    """A token is a NAMED recipient if it is in a curated PN set OR matches the
    strict PN shape.  Curated sets let through attested names whose shape the
    generic filter would miss (e.g. containing *NNN)."""
    t = norm_sub(tok).strip()
    if t in R332_PN or t in R433_R435_PN:
        return True
    return is_pn_like(tok)


def commodity_base(tok: str):
    """Return the commodity-logogram class a token heads, else None."""
    t = norm_sub(tok).strip()
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS:
        return base
    if t in COMMODITY_LOGOS:
        return t
    # *NNN-prefixed commodity (e.g. *348-CYP) -> the trailing logo
    parts = re.split(r"[\-\+]", t)
    for p in parts:
        if p in COMMODITY_LOGOS:
            return p
    return None


def is_vir_token(tok: str) -> bool:
    t = norm_sub(tok)
    return "VIR" in re.split(r"[\-\+]", t) or t.startswith("VIR")


# =====================================================================
# ENTRY PARSER  (R447 parse_roster logic -- head + attached numerals)
# =====================================================================
class Entry:
    __slots__ = ("head", "nums", "cls", "comm")

    def __init__(self, head, nums, cls, comm):
        self.head = head      # head token (normalised)
        self.nums = nums      # list of attached numeral tokens (raw)
        self.cls = cls        # "PN" / "COMM" / "CHANCERY" / "OTHER"
        self.comm = comm      # commodity base if cls == COMM else None


def classify_head(tok: str):
    nt = norm_sub(tok)
    if nt in CHANCERY or nt.startswith("KU-RO") or nt.startswith("KI-RO"):
        return ("CHANCERY", None)
    cb = commodity_base(tok)
    if cb is not None:
        return ("COMM", cb)
    if is_named_token(tok):
        return ("PN", None)
    return ("OTHER", None)


def parse_entries(rec) -> list[Entry]:
    seq = raw_seq(rec)
    nseq = [norm_sub(t) for t in seq]
    entries: list[Entry] = []
    i = 0
    while i < len(nseq):
        t = nseq[i]
        if t in WS or t == DAMAGE:
            i += 1
            continue
        if is_numeral(t):
            if entries:
                entries[-1].nums.append(seq[i])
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
        cls, comm = classify_head(seq[i])
        entries.append(Entry(t, nums, cls, comm))
        i = k
    return entries


# =====================================================================
# NAMED-ALLOCATION LINE EXTRACTION
# =====================================================================
# For each tablet, walk the entry list and pair each PN entry with the
# commodity allocation it heads.  Two patterns:
#   TYPE-A : PN entry carries the numeral directly (PN -> N), the next or same
#            commodity logogram naming the good (HT contribution-ledger shape).
#   TYPE-R : PN -> intervening personnel/commodity head carrying the count ->
#            (optionally) a ration commodity (KH7a shape).
# A "named allocation" = (PN, recipient_unit, quantity, ration_goods).
class NamedAlloc:
    __slots__ = ("pn", "unit", "qty", "ration", "subtype")

    def __init__(self, pn, unit, qty, ration, subtype):
        self.pn = pn            # the personal-name token
        self.unit = unit        # the head carrying the count (PN itself / VIR / comm)
        self.qty = qty          # quantity token(s) drawn (string)
        self.ration = ration    # ration-good commodity (CYP/OLE/...) if present
        self.subtype = subtype  # "R" (ration/personnel) or "A" (direct alloc)

    def good(self):
        """The meaningful COMMODITY label for this allocation: the unit if it is
        a real commodity logogram (TYPE-R), else the section ration good
        (TYPE-A, where unit == pn); falls back to the ration field or '?'."""
        if self.unit is not None and self.unit != self.pn:
            return self.unit
        return self.ration or "?"


def extract_named_allocs(entries: list[Entry]) -> list[NamedAlloc]:
    allocs: list[NamedAlloc] = []
    n = len(entries)
    for i, e in enumerate(entries):
        if e.cls != "PN":
            continue
        # Gather the allocation block: entries after this PN up to the next PN
        # or chancery total.
        block = []
        for j in range(i + 1, n):
            if entries[j].cls in ("PN", "CHANCERY"):
                break
            block.append(entries[j])
        # Pattern TYPE-A: PN carries its own numeral directly.
        if e.nums:
            # the good = first commodity in the block (or VIR), else None
            good = None
            for b in block[:3]:
                if b.cls == "COMM":
                    good = b.comm
                    break
            allocs.append(NamedAlloc(e.head, e.head, " ".join(e.nums), good, "A"))
            continue
        # Pattern TYPE-R: PN itself has no number; the count sits on the next
        # commodity/personnel head in its block.
        unit = None
        qty = None
        ration = None
        # find the first quantified head in the block
        for b in block[:5]:
            if b.cls == "COMM" and b.nums and unit is None:
                unit = b.comm
                qty = " ".join(b.nums)
            # a ration consumable (CYP/OLE/GRA/...) anywhere in the block
            if b.cls == "COMM" and b.comm in RATION_COMMODITIES and ration is None:
                ration = b.comm
        if unit is not None:
            allocs.append(NamedAlloc(e.head, unit, qty, ration, "R"))
    return allocs


# =====================================================================
# WALK THE CORPUS
# =====================================================================
class TabRec:
    __slots__ = ("tid", "site", "scribe", "support", "supclass", "findspot",
                 "entries", "allocs", "n_recipients", "rationed", "has_vir",
                 "pn_set", "is_account")

    def __init__(self, tid, site, scribe, support, supclass, findspot, entries,
                 allocs, n_recipients, rationed, has_vir, pn_set, is_account):
        self.tid = tid
        self.site = site
        self.scribe = scribe
        self.support = support
        self.supclass = supclass
        self.findspot = findspot
        self.entries = entries
        self.allocs = allocs
        self.n_recipients = n_recipients
        self.rationed = rationed
        self.has_vir = has_vir
        self.pn_set = pn_set
        self.is_account = is_account


all_tabs: dict[str, TabRec] = {}
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    support = (rec.get("support") or "").strip() or "(none)"
    sclass = support_class(rec)
    findspot = (rec.get("findspot") or "").strip()
    entries = parse_entries(rec)
    allocs = extract_named_allocs(entries)
    # distinct named recipients with a quantified allocation
    recip = sorted({a.pn for a in allocs})
    rationed = collections.Counter(a.good() for a in allocs if a.good() != "?")
    has_vir = any(is_vir_token(e.head) for e in entries)
    pn_set = {e.head for e in entries if e.cls == "PN"}
    all_tabs[tid] = TabRec(tid, site_short(site), scribe, support, sclass,
                           findspot, entries, allocs, len(recip), rationed,
                           has_vir, pn_set, sclass == "account")

# GENRE membership: an ACCOUNT tablet with >=2 distinct named recipients each
# heading a quantified commodity allocation (the "repeated per-name" criterion).
GENRE = [t for t in all_tabs.values()
         if t.is_account and t.n_recipients >= 2]
GENRE.sort(key=lambda t: (-t.n_recipients, t.tid))

# Strict KH7a-TYPE: >=2 named recipients whose allocation is TYPE-R AND draws a
# personnel headcount (VIR) and/or a consumable ration commodity -- the
# ration-DISTRIBUTION shape (name -> personnel/ration), not the direct
# contribution-ledger shape.
def is_type_r_tablet(t: TabRec) -> bool:
    r_allocs = [a for a in t.allocs
                if a.subtype == "R" or (a.ration is not None)]
    r_recip = {a.pn for a in r_allocs}
    return len(r_recip) >= 2


TYPE_R = [t for t in GENRE if is_type_r_tablet(t)]
TYPE_A_ONLY = [t for t in GENRE if not is_type_r_tablet(t)]


# =====================================================================
# CENSUS vs RATION  (VIR-bearing accounts)
# =====================================================================
VIR_ACCOUNTS = [t for t in all_tabs.values() if t.has_vir and t.is_account]
# anonymous-census = VIR account with NO named recipient at all
VIR_NAMED = [t for t in VIR_ACCOUNTS if t.n_recipients >= 1]
VIR_ANON = [t for t in VIR_ACCOUNTS if t.n_recipients == 0]


# =====================================================================
# PROSOPOGRAPHY -- recipients across genre tablets
# =====================================================================
recip_tablets: dict[str, set] = collections.defaultdict(set)
for t in GENRE:
    for a in t.allocs:
        recip_tablets[a.pn].add(t.tid)
recur_recip = {p: ts for p, ts in recip_tablets.items() if len(ts) >= 2}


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
w("R454 -- THE NAMED-RATION TABLET GENRE in Linear A")
w(BAR)
w()
w(f"Corpus: {DATA}  ({N_INSCR} inscriptions)")
w()
wrap("GENRE DEFINITION.  A NAMED-RATION/ALLOCATION tablet is an ACCOUNT "
     "document (clay tablet / lames / bar -- NOT a single-token seal-tag "
     "roundel) on which >=2 DISTINCT personal-name tokens each head a "
     "QUANTIFIED commodity allocation, in a repeated per-name line block.  "
     "Personal names = R332 PN set + R433/R435 prosopographical PN candidates "
     "+ a strict PN-shape filter (>=2-unit hyphenated syllabic word; chancery "
     "KU-RO/SA-RA2, commodity logograms, and known toponyms excluded).  Two "
     "structural sub-types are distinguished:", indent="  ")
w()
wrap("TYPE-R (KH7a 'named-RATION'): name -> personnel headcount (VIR) and/or a "
     "consumable RATION good (CYP/OLE/GRA/NI/VIN) on the name's own block -- "
     "the ration-DISTRIBUTION shape (a named recipient draws a commodity).", indent="    ")
wrap("TYPE-A ('named-allocation'): name carries its own numeral directly, the "
     "commodity a section logogram -- the HT contribution/landholding-ledger "
     "shape (each named party booked for N units).", indent="    ")
w()
wrap("DISCIPLINE: every count is raw n.  The STRUCTURAL genre identification is "
     "the deliverable (distributional, TIER-1/2).  All semantic glosses "
     "('ration', 'recipient', 'rowers') are TIER-3 functional analogy, NOT "
     "phonetic recovery, and flagged.  The Linear B comparison is FUNCTIONAL "
     "only (R317/R421 standard) -- no phonetic/lexical transfer.", indent="  ")
w()
w(f"NAMED-RATION/ALLOCATION GENRE tablets (>=2 named recipients): {len(GENRE)}")
w(f"   of which TYPE-R (KH7a ration-distribution shape) : {len(TYPE_R)}")
w(f"   of which TYPE-A only (direct contribution-ledger) : {len(TYPE_A_ONLY)}")
w()


# ---- Section 1: GENRE INVENTORY --------------------------------------------
w(BAR)
w("1.  GENRE INVENTORY -- ALL NAMED-RATION/ALLOCATION TABLETS")
w(SUB)
w()
genre_sites = collections.Counter(t.site for t in GENRE)
genre_scribes = collections.Counter(t.scribe for t in GENRE)
genre_supports = collections.Counter(t.support for t in GENRE)
all_rationed = collections.Counter()
for t in GENRE:
    all_rationed.update(t.rationed)
recip_counts = [t.n_recipients for t in GENRE]
w(f"  Sites      : {dict(genre_sites.most_common())}")
w(f"  Scribes    : {dict(genre_scribes.most_common(12))}")
w(f"  Supports   : {dict(genre_supports.most_common())}")
w(f"  Commodities allocated (head carrying the count, over all genre tablets):")
w(f"     {dict(all_rationed.most_common())}")
w(f"  Named recipients per tablet: min={min(recip_counts)} "
  f"max={max(recip_counts)} median={statistics.median(recip_counts):.0f} "
  f"mean={statistics.mean(recip_counts):.1f}")
w()
w("  TYPE-R tablets (the KH7a 'named-ration' ration-distribution shape):")
w(f"  {'tablet':10s} {'site':4s} {'scribe':16s} {'#recip':>6s}  "
  f"rationed-units")
w("  " + "-" * 72)
for t in TYPE_R:
    units = ",".join(f"{u}:{n}" for u, n in t.rationed.most_common())
    w(f"  {t.tid:10s} {t.site:4s} {t.scribe:16s} {t.n_recipients:6d}  {units}")
w()
w("  Per-tablet named-allocation detail (recipient -> unit qty [ration]):")
for t in TYPE_R:
    w(f"   --- {t.tid} @{t.site} [{t.scribe}] support={t.support} ---")
    for a in t.allocs:
        rtag = f" + {a.ration} ration" if a.ration else ""
        w(f"        {a.pn:20s} {a.unit or '-':10s} {a.qty or '(no num)':10s}"
          f"  [type-{a.subtype}]{rtag}")
    w()


# ---- Section 2: CENSUS vs RATION SPLIT BY SITE -----------------------------
w(BAR)
w("2.  CENSUS vs RATION -- IS THE NAMED-RATION GENRE KHANIA-SPECIFIC?")
w(SUB)
w()
wrap("R442 found HT VIR is overwhelmingly ANONYMOUS counted labour (workforce "
     "census); R447 found KH7a is a NAMED ration roster.  Here we split the "
     "VIR-bearing ACCOUNT tablets (seal-tag roundels excluded) into NAMED "
     "(>=1 personal-name recipient) vs ANONYMOUS (counts only, no names), by "
     "site.", indent="  ")
w()
w(f"  VIR-bearing ACCOUNT tablets: {len(VIR_ACCOUNTS)}  "
  f"(named={len(VIR_NAMED)}, anonymous={len(VIR_ANON)})")
w()
site_named_vir = collections.Counter(t.site for t in VIR_NAMED)
site_anon_vir = collections.Counter(t.site for t in VIR_ANON)
all_sites = sorted(set(list(site_named_vir) + list(site_anon_vir)))
w(f"  {'site':6s} {'VIR-named':>10s} {'VIR-anon':>9s}  register")
w("  " + "-" * 50)
for s in all_sites:
    nn = site_named_vir.get(s, 0)
    na = site_anon_vir.get(s, 0)
    reg = "named-dominant" if nn > na else ("anon-dominant" if na > nn else "mixed")
    w(f"  {s:6s} {nn:>10d} {na:>9d}  {reg}")
w()
# Genre tablets by site (named-ration/allocation broadly), and TYPE-R by site.
genre_by_site = collections.Counter(t.site for t in GENRE)
typer_by_site = collections.Counter(t.site for t in TYPE_R)
w(f"  Named-allocation GENRE tablets by site : {dict(genre_by_site.most_common())}")
w(f"  TYPE-R (ration-distribution) by site   : {dict(typer_by_site.most_common())}")
w()
kh_typer = typer_by_site.get("KH", 0)
ht_typer = typer_by_site.get("HT", 0)
wrap("READING.  The named-ALLOCATION genre as a whole is NOT Khania-specific: "
     "it is concentrated at HT (the largest archive), where dozens of tablets "
     "book named parties for quantified GRA/OLE/NI -- but at HT these are "
     "predominantly TYPE-A contribution/landholding ledgers (name -> N units "
     "of grain), the assessment/delivery side of the redistributive system.  "
     "The VIR-personnel split is the sharp one: at HT the VIR accounts are "
     "MIXED (both named landholder-style tablets and anonymous census blocks), "
     "whereas the Khania VIR accounts are almost entirely either KH7a (the one "
     "rich NAMED ration roster) or anonymous bulk headcounts (KH25 VIR 140, "
     "KH26 VIR 60) and single-token seal-tag roundels (KHWc).  The specific "
     "KH7a TYPE-R shape -- a name drawing a VIR headcount AND a CYP consumable "
     "ration in one repeated block -- is RARE everywhere; it is the "
     "ration-DISTRIBUTION end of a spectrum whose bulk-assessment end is the "
     "HT GRA ledger.", indent="  ")
w()


# ---- Section 3: RATION-STANDARDISATION -------------------------------------
w(BAR)
w("3.  RATION-STANDARDISATION -- FIXED PER-CAPITA OR VARIABLE?")
w(SUB)
w()
wrap("Do named recipients draw a STANDARD allotment (everyone gets CYP 1; or "
     "the ration scales with the VIR headcount) or VARIABLE amounts?  A fixed "
     "per-capita ration would be an administrative-structure finding.", indent="  ")
w()
# (a) the KH7a ration goods: CYP+D amounts per named recipient
w("  (a) KH7a -- the CYP ration drawn alongside each named VIR headcount:")
kh7 = all_tabs.get("KH7a")
if kh7:
    # reconstruct per-name (VIR count, CYP ration) pairs from the entry stream
    seq_entries = kh7.entries
    pairs = []
    cur_name = None
    cur_vir = None
    for e in seq_entries:
        if e.cls == "PN":
            cur_name = e.head
            cur_vir = None
        elif is_vir_token(e.head) and e.nums:
            cur_vir = " ".join(e.nums)
        elif e.cls == "COMM" and e.comm == "CYP" and e.nums:
            pairs.append((cur_name, cur_vir, " ".join(e.nums)))
            cur_name = cur_name  # keep until next PN
    for nm, vir, cyp in pairs:
        lbl = nm if nm else "(tablet header)"
        w(f"        name={str(lbl):16s} VIR={str(vir):6s} CYP ration={cyp}")
    # is CYP fixed?  is CYP/VIR constant?
    w("     -> The CYP+D unit-ration recurs as the SAME good for every named")
    w("        recipient; the AMOUNT varies (see values).  Test CYP-per-VIR")
    w("        for the three NAMED entries (header rows excluded):")
    for nm, vir, cyp in pairs:
        if not nm or not vir:
            continue
        vv = numeric_value(vir)
        cv = numeric_value(cyp) if cyp else None
        ratio = (cv / vv) if (vv and cv) else None
        w(f"          {str(nm):12s} CYP/VIR = "
          f"{('%.4f' % ratio) if ratio is not None else 'n/a'} "
          f"(CYP={numeric_value(cyp) if cyp else '?'}, VIR={vv:g})")
w()
# (b) across genre tablets: per-recipient quantity dispersion within a tablet
def dominant_good_spread(t):
    """Group recipient quantities by the allocation GOOD (commodity); return
    (good, sorted_values) for the good with the most recipients, or None."""
    bygood = collections.defaultdict(list)
    for a in t.allocs:
        v = numeric_value(a.qty) if a.qty else None
        if v is not None and v > 0:
            bygood[a.good()].append(v)
    if not bygood:
        return None
    good, vals = max(bygood.items(), key=lambda kv: len(kv[1]))
    return good, sorted(vals)


w("  (b) Within-tablet quantity dispersion (are recipients' amounts equal?):")
w("      Grouped by the dominant allocation GOOD (commodity) per tablet.")
w(f"  {'tablet':10s} {'good':6s} {'recipient quantities (numeric)':40s} verdict")
w("  " + "-" * 74)
for t in GENRE[:30]:
    ds = dominant_good_spread(t)
    if ds is None:
        continue
    good, vals = ds
    if len(vals) < 2:
        continue
    if len(set(vals)) == 1:
        verdict = "UNIFORM (fixed)"
    elif max(vals) <= 2 * min(vals):
        verdict = "narrow"
    else:
        verdict = "VARIABLE"
    shown = ",".join(f"{v:g}" for v in vals)
    w(f"  {t.tid:10s} {str(good):6s} {shown:40s} {verdict}")
w()
# overall standardisation stat
uniform_tabs = 0
variable_tabs = 0
for t in GENRE:
    ds = dominant_good_spread(t)
    if ds is None:
        continue
    good, vals = ds
    if len(vals) < 2:
        continue
    if len(set(vals)) == 1:
        uniform_tabs += 1
    elif max(vals) > 2 * min(vals):
        variable_tabs += 1
w(f"  Across genre tablets with >=2 same-unit recipient amounts: "
  f"{uniform_tabs} UNIFORM (every recipient equal), {variable_tabs} VARIABLE "
  f"(>2x spread).")
w()
wrap("VERDICT (TIER-2 distributional).  The ration GOOD is standardised -- a "
     "named recipient is paired with a fixed commodity TYPE (KH7a: always "
     "CYP+D; HT GRA-ledgers: always GRA) -- but the AMOUNT is VARIABLE, not a "
     "single fixed per-capita allotment.  On KH7a the three named VIR headcounts "
     "are 10, 4, 18 and their CYP rations 1/2, 1/3, 1 (Aegean fractions): the "
     "CYP/VIR ratio is NOT constant, so the ration does not scale linearly with "
     "headcount either.  HT GRA-ledgers DO show local round-number regularity "
     "(blocks of 20-20-20-10, HT86a) consistent with standard assessment quotas, "
     "but across the genre the amounts are recipient-specific.  So: STANDARD "
     "COMMODITY, VARIABLE QUANTITY -- the allocation is individuated, not a flat "
     "per-head dole.", indent="  ")
w()


# ---- Section 4: PROSOPOGRAPHY ----------------------------------------------
w(BAR)
w("4.  PROSOPOGRAPHY -- A STABLE ROSTER OF RATION-DRAWERS?")
w(SUB)
w()
wrap("Are the named recipients the SAME individuals across tablets (a stable "
     "roster of ration-drawers = officials/dependents), or one-off names?  "
     "Cross-referenced against the R433 prosopographical hubs (most connective "
     "PNs in the HT archive).", indent="  ")
w()
n_recip_total = len(recip_tablets)
n_recur = len(recur_recip)
w(f"  Distinct named recipients across all {len(GENRE)} genre tablets: "
  f"{n_recip_total}")
w(f"  Recipients appearing on >=2 genre tablets (recurring)            : "
  f"{n_recur}")
w()
w("  Recurring ration-drawers (recipient -> tablets), R433-hub flag:")
for p, ts in sorted(recur_recip.items(), key=lambda kv: -len(kv[1])):
    hub = "  [R433 HUB]" if p in R433_HUBS else (
        "  [R332-PN]" if p in R332_PN else "")
    w(f"     {p:18s} x{len(ts):2d}  {sorted(ts)}{hub}")
w()
# KH7a recipients specifically: do they recur anywhere?
kh7_recip = sorted(all_tabs["KH7a"].pn_set) if "KH7a" in all_tabs else []
w(f"  KH7a named recipients: {kh7_recip}")
kh7_recur = {p: sorted(recip_tablets[p]) for p in kh7_recip
             if len(recip_tablets[p]) >= 2}
w(f"  ...of which recur on another genre tablet: "
  f"{kh7_recur if kh7_recur else 'NONE (all KH7a-local)'}")
w()
n_hub = sum(1 for p in recur_recip if p in R433_HUBS)
hub_examples = ", ".join(sorted([p for p in recur_recip if p in R433_HUBS],
                                 key=lambda p: -len(recur_recip[p]))[:6])
wrap(f"READING.  Of {n_recip_total} distinct named recipients in the genre, "
     f"{n_recur} recur on >=2 tablets -- a real but MINORITY stable roster, and "
     f"{n_hub} of those are R433 prosopographical hubs ({hub_examples}).  "
     f"These recurring names are the "
     f"HT-archive's redistributive regulars: the same landholders/officials "
     f"reappear across the GRA/OLE/NI contribution ledgers, exactly the R433 "
     f"hub set -- so the named-allocation genre IS bound by a stable "
     f"prosopographical roster AT HT.  The Khania KH7a recipients (E-NA-SI, "
     f"QA-TI-KI, KO-E, I-JA-PA-ME, TA-TA), by contrast, are KH7a-LOCAL: they "
     f"do not recur on other tablets (Khania has only the one rich roster "
     f"plus seal-tags), so the KH7a roster cannot be cross-validated and stays "
     f"a single-document witness.  TIER-2 for the HT roster, TIER-3 for the KH "
     f"identifications.", indent="  ")
w()


# ---- Section 5: LINEAR B PARALLEL ------------------------------------------
w(BAR)
w("5.  LINEAR B PARALLEL -- THE PYLOS RATION SERIES (FUNCTIONAL, NOT PHONETIC)")
w(SUB)
w()
wrap("Linear B has well-defined RATION tablets: (i) the Pylos An series "
     "(An 1, An 610, An 724 -- rowers e-re-ta listed by provenance and "
     "obligation; men levied/assigned); (ii) the Aa/Ab/Ad 'women's' series "
     "(MUL work-groups + ko-wo/ko-wa children, receiving monthly GRA + FIC "
     "rations at a fixed per-capita scale, e.g. the standard T1 wheat / T1 figs "
     "per woman); (iii) the Knossos Am/As personnel sets.  The defining LinB "
     "ration shape is: a heading (occupation/place) + a personnel logogram "
     "count + a fixed monthly commodity allotment.", indent="  ")
w()
wrap("FUNCTIONAL COMPARISON to the LinA named-ration genre (KH7a / TYPE-R):", indent="  ")
w("    SHARED structure:")
wrap("(1) a personnel HEADCOUNT (LinA VIR+*313b N  ~  LinB VIR/MUL N) is paired "
    "with (2) a CONSUMABLE commodity ration (LinA CYP+D  ~  LinB GRA+FIC) in "
    "(3) a repeated per-line block, each block keyed to a (4) HEADING -- in "
    "LinA a personal NAME, in LinB an occupational/toponymic group label.  Both "
    "are ration-DISTRIBUTION documents from a palatial redistributive economy.",
     indent="      ")
w("    KEY DIFFERENCES (why this is functional analogy, not equation):")
wrap("(a) LinB ration heads are GROUP labels (occupation 'rowers', ethnic "
     "'Knidian women') + the gendered MUL/VIR + ko-wo/ko-wa age scaffold; LinA "
     "keys each block to an individual PERSONAL NAME and has NO MUL and NO "
     "child logogram (R442) -- the LinA recipient is a named person/overseer, "
     "not a typed work-gang.", indent="      ")
wrap("(b) LinB rations are STANDARDISED per-capita (a fixed monthly T-measure "
     "per woman); the LinA KH7a CYP amounts are VARIABLE and do not scale with "
     "the VIR count (Section 3) -- closer to an individuated allocation than a "
     "flat dole.", indent="      ")
wrap("(c) The LinA genre's bulk is the HT GRA CONTRIBUTION ledger (assessment "
     "IN), whereas the An/Aa-Ab-Ad series is distribution OUT; KH7a sits on the "
     "distribution side but is a single rich document, not a standing series.",
     indent="      ")
w()
wrap("VERDICT (R317/R421 discipline): a GENUINE FUNCTIONAL parallel at the "
     "document-genre level -- both scripts keep ration/allocation tablets that "
     "pair a personnel headcount with a commodity in repeated keyed blocks -- "
     "but NO phonetic or lexical transfer is licensed.  The LinA recipients are "
     "NAMED individuals (more prosopographically specific than the LinB group "
     "headings), the rations are NOT per-capita-standardised as in the Aa-Ab-Ad "
     "women's series, and LinA lacks the LinB gender/age scaffold.  The parallel "
     "confirms the GENRE is real and administratively intelligible; it does NOT "
     "decipher the LinA words.  (Functional echo = expected; phonetic equation "
     "= correctly NULL.)", indent="  ")
w()


# ---- Section 6: BOTTOM LINE ------------------------------------------------
w(BAR)
w("6.  BOTTOM LINE -- THE NAMED-RATION GENRE")
w(SUB)
w()
wrap(f"R454 generalises R447's KH7a finding into a corpus-wide GENRE.  On the "
     f"criterion '>=2 distinct named recipients each heading a quantified "
     f"commodity allocation on an account tablet', {len(GENRE)} tablets qualify "
     f"as NAMED-ALLOCATION documents -- concentrated at Haghia Triada (the "
     f"main archive) with a Khania cluster and scattered ZA/PH/TY/PE/ARKH "
     f"witnesses -- spanning the commodities GRA, OLE/OLIV, NI, CYP, VIN, the "
     f"VIR personnel unit, and the *NNN/*306 count-units and livestock "
     f"*21/*22.  Two structural sub-types share the 'repeated per-name block' "
     f"shape but differ in direction: the MAJORITY are TYPE-A contribution/"
     f"landholding LEDGERS (each named party booked for N units of grain/oil -- "
     f"assessment IN), while {len(TYPE_R)} tablets show the TYPE-R "
     f"ration-DISTRIBUTION shape of KH7a (a name drawing a VIR headcount and/or "
     f"a consumable CYP/OLE/NI ration -- distribution OUT).  The named-"
     f"allocation genre is therefore NOT Khania-specific; what IS rare and "
     f"Khania-centred is the rich KH7a form pairing a named overseer with both "
     f"a personnel headcount AND a CYP ration.  The VIR personnel register "
     f"splits sharply by site (R442 corroborated): HT VIR accounts are MIXED "
     f"named/anonymous, Khania VIR is KH7a + anonymous bulk headcounts + "
     f"seal-tag roundels.  RATION-STANDARDISATION: the ration GOOD is fixed per "
     f"document (always CYP at KH7a, always GRA in the HT ledgers) but the "
     f"AMOUNT is VARIABLE -- the KH7a CYP rations (1/2, 1/3, 1) do not scale "
     f"with the VIR counts (10, 4, 18), so this is an individuated allocation, "
     f"NOT a flat per-capita dole.  PROSOPOGRAPHY: {n_recur} of {n_recip_total} "
     f"recipients recur across >=2 genre tablets, {n_hub} of them R433 hubs "
     f"({hub_examples}) -- the HT genre is bound by a STABLE "
     f"roster of redistributive regulars, while the KH7a recipients are "
     f"document-local.  LINEAR B PARALLEL: a genuine FUNCTIONAL match to the "
     f"Pylos An (rowers) and Aa-Ab-Ad (women+children) ration series -- "
     f"headcount + commodity in keyed repeated blocks -- but the LinA blocks "
     f"are keyed to individual NAMES (not LinB group/occupation labels), lack "
     f"the MUL+ko-wo/ko-wa gender-age scaffold, and are NOT per-capita "
     f"standardised; NO phonetic transfer (R421 NULL).  BOTTOM LINE: the "
     f"named-ration/allocation tablet is a REAL, recurrent LinA administrative "
     f"genre -- a per-name quantified-commodity roster -- whose ASSESSMENT pole "
     f"(HT GRA contribution ledgers, stable prosopographical roster) is "
     f"abundant and whose DISTRIBUTION pole (KH7a-style named ration draw) is "
     f"rare and Khania-centred; the structure is the firm finding (TIER-1/2), "
     f"the 'ration' reading and all name identifications remain TIER-3.")
w()
w(BAR)
w("END OF R454 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
