"""
R525 -- WITHIN-DOCUMENT ENTRY-ORDERING CONVENTIONS  (is there sorting?)
=======================================================================

Position in the programme
-------------------------
R478 established the WITHIN-ENTRY slot order (PN < CLF < COM < NUM): the
internal grammar of ONE ledger line.  R449 established the BETWEEN-ENTRY
COMMODITY order: on a multi-commodity tablet, GRA leads its agricultural chain
(CYP leads the aromatic chain).  Both are settled.

R525 asks the orthogonal, still-open question: what governs the SEQUENCE of
ENTRIES (lines) within a single multi-entry tablet?  Is there SORTING?  Four
competing hypotheses, each tested against a SHUFFLED-ENTRY null with an effect
size (the discipline: an ordering claim needs a null + a quantified signal):

  H1  QUANTITY-SORT.  Are the quantified entries ordered by amount -- a
      monotone (descending or ascending) run of the numerals?
        statistic: monotonicity M = max(#non-increasing adjacent steps,
        #non-decreasing adjacent steps) / #adjacent steps, per tablet; observed
        mean M vs the mean M of randomly-permuted entry orders.

  H2  COMMODITY-GROUPING.  On a multi-commodity tablet, are entries of the same
      commodity contiguous (all GRA lines together, then all OLE), versus
      interleaved?
        statistic: run-count R = number of maximal same-commodity runs in the
        entry commodity-sequence; PERFECT grouping => R = (#distinct
        commodities); fully interleaved => R near the sequence length.  We
        report the normalised grouping G = 1 - (R - k)/(L - k) in [0,1]
        (1 = perfectly grouped, 0 = maximally interleaved for that multiset),
        observed vs shuffled-entry null.  (Hypergeometric/permutation null
        handles the multiset composition automatically.)  TWO variants: LITERAL
        (PRIMARY, only entries overtly naming a commodity -- a confound-free
        test of whether free-standing commodity entries are blocked) and HOISTED
        (a bare PN+NUM body line inherits its section-header commodity, R478) --
        the hoisted version is contiguous BY CONSTRUCTION of the header-led
        column layout and so is reported only as a CONTROL, never for the
        verdict.

  H3  ROSTER-ORDER.  Does the R454 stable recurring-name roster recur in the
      SAME entry sequence across the tablets that share it?
        statistic: Kendall rank-correlation tau of the shared names' positions
        between each tablet-pair that shares >=2 recurring names; vs a null of
        randomly relabelled positions.  (Data-availability is the headline
        here -- see the result.)

  H4  PERSONNEL/COMMODITY BLOCKING.  When a tablet carries BOTH a personnel
      (VIR) sub-ledger and a consumable-commodity sub-ledger, are the two kept
      in separate contiguous BLOCKS (as on HT100: a VIR census, KU-RO, then a
      SA-RA2 commodity block) or interleaved line-by-line?
        statistic: the same run/grouping G over a 2-symbol (VIR-block vs
        OTHER-commodity-block) entry sequence, observed vs shuffled null.

VERDICT per hypothesis: SUPPORTED / REJECTED / UNDETERMINED.  The honest NULL
("entries are free-order; only the grain-first commodity LEAD of R449 holds")
is an acceptable outcome and is stated where the data warrant it.

Segmentation (REUSED from R478, deliberately non-circular)
----------------------------------------------------------
transliteratedWords is index-aligned with `words` (glyph) and carries explicit
structure tokens: "\n" = LINE break (the primary ENTRY delimiter -- one line is
one entry), U+10101 = word-divider (entry-internal punctuation), "—" = section
RULE (paragraphos), U+1076B = damage siglum.  We split a tablet on "\n" into
ENTRIES, strip dividers/damage, and tag each entry's tokens by an INDEPENDENT
lexicon (commodity logograms, *NNN count-units, chancery totals KU-RO/KI-RO,
SA-RA2 header, a strict PN-shape filter) -- never by position.  The TOTAL line
(KU-RO/KI-RO) and the SA-RA2 header are entry DELIMITERS / block markers, not
content entries; H4 uses them to find block boundaries.

R464 NUMERAL GUARD (reused verbatim from R478): is_numeral() FIRST rejects any
token bearing an ASCII letter or '*' (PA3, RA2, *304, VIR+KA are never
numerals), then accepts ASCII digit runs, Aegean numeral/fraction code points,
super/subscript fractions, '≈'-approx and the 'double mina' weight.  Quantities
are summed with an R449/R454-style numeral-run reader.

EPISTEMIC DISCIPLINE
--------------------
DESCRIPTIVE structural module.  No phonetic claim (PN = personal-name-SHAPED
token, COM = commodity logogram, ...).  Every ordering claim carries N
(tablets / entries / pairs), a SHUFFLED-ENTRY permutation null and an effect
size; we control for tablet size (each tablet is its own null) and never
confuse the within-entry order R478 with the entry SEQUENCE tested here.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(525)

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r525_entry_ordering_conventions_results.txt"

# =====================================================================
# 1.  STRUCTURE TOKENS / CLEANING  (reused from R478)
# =====================================================================
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
DAMAGE = "\U0001076b"
RULE = "—"
LINE_BREAK = "\n"
PUNCT = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
       "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
VULGAR = {"½": 0.5, "⅓": 1/3, "⅔": 2/3, "¼": 0.25, "¾": 0.75, "⅕": 0.2,
          "⅖": 0.4, "⅗": 0.6, "⅘": 0.8, "⅙": 1/6, "⅚": 5/6, "⅛": 0.125,
          "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in t)


def is_punct(t: str) -> bool:
    if not isinstance(t, str):
        return True
    if t in PUNCT or t == LINE_BREAK:
        return True
    if t and all(c == DAMAGE for c in t):
        return True
    return False


def is_numeral(s: str) -> bool:
    """R464-GUARDED numeral test (verbatim from R478)."""
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s) or "/" in s:
        return True
    if "mina" in s:
        return True
    return False


def numeric_value(s: str) -> Optional[float]:
    """Best-effort numeric value of a single quantity token (R454 logic):
    leading integer + vulgar fractions + Aegean super/subscript fraction form.
    Returns None if nothing countable; 0.0 for readable-but-uncountable glyphs
    (Aegean numeral block we do not decode).  Used only for H1 ranking, so an
    uncountable 0.0 is conservatively folded in."""
    raw = (s or "").strip()
    if not raw:
        return None
    total = 0.0
    found = False
    m = re.match(r"^(\d+)", raw)
    if m:
        total += float(m.group(1))
        found = True
    for g, v in VULGAR.items():
        if g in raw:
            total += v
            found = True
    for fm in re.finditer(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)⁄([₀₁₂₃₄₅₆₇₈₉]+)", raw):
        num = int("".join(SUP.get(c, "") for c in fm.group(1)))
        den = int("".join(SUB.get(c, c) for c in fm.group(2)))
        if den:
            total += num / den
            found = True
    if found:
        return total
    if is_numeral(raw):
        return 0.0
    return None


# =====================================================================
# 2.  SLOT LEXICON  (commodities, classifiers, totals, PN shape) -- INDEPENDENT
#     of position; reused from R478 / R454.
# =====================================================================
TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
SARA2 = {"SA-RA2"}

COMMODITY_HEADS = {
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAP", "CAPm",
    "BOS", "BOSm", "OVIS", "OVISm", "SUS", "SUSm", "TELA", "TEL", "HIDE",
    "LANA", "AROM", "CROC", "FAR", "NI", "FIG", "EQU", "VAS",
}
COUNT_UNITS = {
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311", "*86",
    "*318", "*324", "*334", "*313", "*316", "*326", "*328", "*348", "*188",
    "*387", "*325", "*306-TU",
}
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE", "KU-PA3-NU",
    "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME", "DI-DE-RU", "QA-QA-RU",
    "A-KA-RU", "DA-QE-RA", "MI-NU-TE", "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU",
    "DA-KU-SE-NE", "A-PA-RA-NE", "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA",
    "RI-SU-MA", "KU-ZU-NI", "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA",
    "PA-RA-NE", "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA",
    "RA-TI-SE", "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE", "SA-RO", "A-DU", "DA-RE", "DA-ME",
}
R433_R435_PN = {"QA-*310-I", "JE-DI", "*306-TU", "DI-NA-U"}
CURATED_PN = R332_PN | R433_R435_PN
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "SA-RU", "PA-TA-NE", "SI-KA",
    "DA-KA", "I-RA2", "MA-DI", "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME", "WA-JA-PI",
}


def commodity_base(tok: str) -> Optional[str]:
    """Return the commodity-logogram base a token heads, else None.  Rolls
    subtype suffixes up (OLE+U->OLE, VIR+*313b->VIR, GRA+K+L->GRA).

    R525 TIGHTENING of the inherited R478 helper: the 'any segment is a
    commodity' fallback fires ONLY for LOGOGRAM COMPOUNDS (a token containing
    '+' or '*', e.g. TE-GRA+F, *348-CYP, *304+PA-CYP+D).  A purely hyphenated
    syllabic word (KU-NI-SU, PA3-NI, WA-DU-NI-MI, SA-VIN) is a NAME/lexeme whose
    last syllable merely collides with a one/two-letter commodity head (NI fig,
    VIN, CYP, AROM) -- the old fallback mis-tagged ~67 such tokens as
    commodities.  Such bare words are NOT commodity entries."""
    t = norm(tok).strip()
    base = re.split(r"[\-+]", t)[0]
    if base in COMMODITY_HEADS:
        return base
    if t in COMMODITY_HEADS:
        return t
    if t.startswith("*") and base.lstrip("*") in COMMODITY_HEADS:
        return base.lstrip("*")
    # segment fallback: only for genuine logogram compounds (contain + or *).
    if "+" in t or "*" in t:
        for p in re.split(r"[\-+]", t):
            if p in COMMODITY_HEADS:
                return p
    return None


def classifier_base(tok: str) -> Optional[str]:
    t = norm(tok).strip()
    if commodity_base(t) is not None:
        return None
    head = t.split("+")[0]
    if head in COUNT_UNITS or t in COUNT_UNITS:
        return head if head in COUNT_UNITS else t
    if re.match(r"^\*\d{2,3}([+\-].*)?$", t):
        return t.split("+")[0].split("-")[0]
    return None


def is_pn(tok: str) -> bool:
    t = norm(tok).strip()
    if not t or t in TOTAL_WORDS or t in SARA2 or t in KNOWN_NON_PN:
        return False
    if t in CURATED_PN:
        return True
    if "+" in t:
        return False
    if commodity_base(t) is not None or classifier_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


# =====================================================================
# 3.  ADMIN-TABLET FILTER  (R397/R459/R478 standard)
# =====================================================================
ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS",
}


def site_short(site: str) -> str:
    return SITE_SHORT.get(site, (site[:4] if site else "(none)"))


def is_admin(tid: str, rec: dict) -> bool:
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()
            or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


# =====================================================================
# 4.  LINE / ENTRY SEGMENTATION  (reused from R478)
# =====================================================================
def split_lines(tw: List[str]) -> List[List[str]]:
    lines: List[List[str]] = []
    cur: List[str] = []
    for t in tw:
        if t == LINE_BREAK:
            lines.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


class Entry:
    """One \\n-line of a tablet, tagged by INDEPENDENT token types."""
    __slots__ = ("tid", "line_idx", "raw", "content", "types", "is_rule",
                 "is_total", "is_sara2", "damaged", "commodities", "pns",
                 "qty", "has_num", "head_type")

    def __init__(self, tid, line_idx, raw):
        self.tid = tid
        self.line_idx = line_idx
        self.raw = raw                       # raw tokens (incl punct)
        self.content: List[str] = []         # non-punct tokens
        self.types: List[str] = []           # per-content-token type
        self.is_rule = False                 # the line carried a section RULE
        self.is_total = False                # a KU-RO/KI-RO total line
        self.is_sara2 = False                # a SA-RA2 header/marker line
        self.damaged = False
        self.commodities: List[str] = []     # commodity bases on this line (order)
        self.pns: List[str] = []             # PN tokens on this line (order)
        self.qty: Optional[float] = None     # summed numeric quantity, if any
        self.has_num = False
        self.head_type: Optional[str] = None  # first content token's type


def tok_type(tok: str) -> str:
    t = norm(tok).strip()
    if is_punct(tok):
        return "PUNCT"
    if tok == RULE or t == RULE:
        return "RULE"
    if t in TOTAL_WORDS:
        return "TOTAL"
    if t in SARA2:
        return "SARA2"
    if is_numeral(t):
        return "NUM"
    if commodity_base(tok) is not None:
        return "COM"
    if classifier_base(tok) is not None:
        return "CLF"
    if is_pn(tok):
        return "PN"
    return "OTH"


def sum_quantity(content_tokens: List[str]) -> Tuple[Optional[float], bool]:
    """Sum all numeral tokens on a line into one quantity (R449/R454 style:
    a line is one entry, its number is the total of its numeral run)."""
    total = 0.0
    has = False
    for t in content_tokens:
        if is_numeral(t):
            v = numeric_value(t)
            if v is not None:
                total += v
                has = True
    return (total if has else None), has


def build_entries(tid: str, tw: List[str]) -> List[Entry]:
    entries: List[Entry] = []
    for li, ln in enumerate(split_lines(tw)):
        dmg = any(isinstance(t, str) and DAMAGE in t for t in ln)
        had_rule = any((t == RULE) for t in ln)
        content = [t for t in ln if not is_punct(t) and t != RULE]
        if not content and not had_rule:
            continue
        e = Entry(tid, li, ln)
        e.content = content
        e.types = [tok_type(t) for t in content]
        e.is_rule = had_rule and not content   # a pure RULE line
        e.damaged = dmg
        e.commodities = [commodity_base(t) for t in content
                         if commodity_base(t) is not None]
        e.pns = [norm(t).strip() for t in content if is_pn(t)]
        e.is_total = any(x == "TOTAL" for x in e.types)
        e.is_sara2 = any(x == "SARA2" for x in e.types)
        e.qty, e.has_num = sum_quantity(content)
        e.head_type = next((x for x in e.types if x != "PUNCT"), None)
        entries.append(e)
    return entries


# =====================================================================
# 5.  PERMUTATION-NULL HELPERS
# =====================================================================
def monotonicity(values: List[float]) -> float:
    """M = max(non-increasing steps, non-decreasing steps) / #adjacent steps.
    1.0 => perfectly sorted (either direction); ~0.5 => unsorted.  Needs >=2."""
    n = len(values)
    if n < 2:
        return float("nan")
    steps = n - 1
    noninc = sum(1 for i in range(steps) if values[i] >= values[i + 1])
    nondec = sum(1 for i in range(steps) if values[i] <= values[i + 1])
    return max(noninc, nondec) / steps


def grouping_index(seq: List[str]) -> Optional[float]:
    """G = 1 - (R - k)/(L - k), where R = #maximal same-symbol runs, k =
    #distinct symbols, L = sequence length.  G=1 perfectly grouped (k runs);
    G=0 maximally interleaved (L runs).  None if L==k (degenerate: each symbol
    once, no grouping question)."""
    L = len(seq)
    if L < 2:
        return None
    k = len(set(seq))
    if k < 2 or L == k:
        return None
    runs = 1
    for i in range(1, L):
        if seq[i] != seq[i - 1]:
            runs += 1
    denom = (L - k)
    return 1.0 - (runs - k) / denom if denom > 0 else None


def perm_pvalue_mean(per_unit_obs: List[float],
                     per_unit_pool: List[List],
                     stat_fn,
                     nperm: int,
                     direction: str = "greater") -> dict:
    """Generic shuffled-entry null over a set of units (tablets).  For each
    permutation we reshuffle EACH unit's own sequence (so tablet size is
    controlled per unit) and recompute the unit statistic, then take the mean
    across units.  p = P(null mean is at least as extreme as observed mean).
      per_unit_obs : observed per-unit statistic (already computed, for the mean)
      per_unit_pool: per-unit raw sequences to be shuffled (parallel list)
      stat_fn      : maps a (shuffled) sequence -> statistic or None
      direction    : 'greater' (signal = high stat) | 'less' (signal = low)."""
    obs_vals = [v for v in per_unit_obs if v == v]   # drop nan
    obs_mean = sum(obs_vals) / len(obs_vals) if obs_vals else float("nan")
    null_means: List[float] = []
    ge = 0
    for _ in range(nperm):
        vals = []
        for seq in per_unit_pool:
            s = list(seq)
            random.shuffle(s)
            v = stat_fn(s)
            if v is not None and v == v:
                vals.append(v)
        if vals:
            nm = sum(vals) / len(vals)
            null_means.append(nm)
            if direction == "greater":
                if nm >= obs_mean:
                    ge += 1
            else:
                if nm <= obs_mean:
                    ge += 1
    nmu = sum(null_means) / len(null_means) if null_means else float("nan")
    nsd = ((sum((x - nmu) ** 2 for x in null_means) / len(null_means)) ** 0.5
           if null_means else float("nan"))
    p = (ge + 1) / (nperm + 1)
    return {"obs_mean": obs_mean, "null_mean": nmu, "null_sd": nsd,
            "p": p, "n_units": len(obs_vals), "nperm": nperm}


# =====================================================================
# 6.  KENDALL TAU  (for the roster-order test)
# =====================================================================
def kendall_tau(x: List[int], y: List[int]) -> Optional[float]:
    """Kendall tau-a over paired ranks (no ties expected: positions are
    distinct within a tablet).  None if <2 pairs."""
    n = len(x)
    if n < 2:
        return None
    conc = disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            s = (x[i] - x[j]) * (y[i] - y[j])
            if s > 0:
                conc += 1
            elif s < 0:
                disc += 1
    denom = conc + disc
    if denom == 0:
        return None
    return (conc - disc) / denom


# =====================================================================
# 7.  BUILD CORPUS
# =====================================================================
def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    N_TOTAL = len(data)

    tablets: List[dict] = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        ents = build_entries(tid, tw)
        if not ents:
            continue
        tablets.append({"tid": tid, "site": site_short((rec.get("site") or "")),
                        "support": (rec.get("support") or ""), "entries": ents})
    N_ADMIN = len(tablets)

    # =================================================================
    # H1.  QUANTITY-SORT  (are quantified entries amount-ordered?)
    # =================================================================
    # A quantified CONTENT entry = a non-total, non-sara2, undamaged line with a
    # numeral.  We take, per tablet, the ordered list of its entry quantities
    # and ask whether it is monotone (M) vs shuffles of the same multiset.
    h1_obs: List[float] = []
    h1_pool: List[List[float]] = []
    h1_detail = []
    for t in tablets:
        qs = []
        for e in t["entries"]:
            if e.is_rule or e.is_total or e.is_sara2 or e.damaged:
                continue
            if e.has_num and e.qty is not None:
                qs.append(e.qty)
        if len(qs) >= 3:                          # need a real run to sort
            m = monotonicity(qs)
            h1_obs.append(m)
            h1_pool.append(qs)
            h1_detail.append((t["tid"], qs, m))
    h1 = perm_pvalue_mean(h1_obs, h1_pool, monotonicity, nperm=20000,
                          direction="greater")
    # also: how many tablets are PERFECTLY monotone (M==1) vs null expectation
    h1_perfect = sum(1 for _t, _q, m in h1_detail if m == 1.0)

    # =================================================================
    # H2.  COMMODITY-GROUPING  (same-commodity entries contiguous?)
    # =================================================================
    # PRIMARY test = LITERAL per-ENTRY commodity sequence (only entries that
    # OVERTLY name a commodity).  This is confound-free: it asks whether
    # free-standing commodity entries are blocked.  The HOISTED variant (a bare
    # PN+NUM body line inherits its section-header commodity, R478) is reported
    # alongside as a CONTROL, but it is contiguous BY CONSTRUCTION of the
    # header-led column layout and so cannot test an independent sort decision.
    h2_obs: List[float] = []
    h2_pool: List[List[str]] = []
    h2_detail = []
    for t in tablets:
        seq = literal_commodity_sequence(t["entries"])
        g = grouping_index(seq)
        if g is not None:
            h2_obs.append(g)
            h2_pool.append(seq)
            h2_detail.append((t["tid"], seq, g))
    h2 = perm_pvalue_mean(h2_obs, h2_pool, grouping_index, nperm=20000,
                          direction="greater")
    h2_perfect = sum(1 for _t, _s, g in h2_detail if g == 1.0)
    # HOISTED control (confounded by the header layout)
    h2h_obs: List[float] = []
    h2h_pool: List[List[str]] = []
    for t in tablets:
        seq = entry_commodity_sequence(t["entries"])
        g = grouping_index(seq)
        if g is not None:
            h2h_obs.append(g)
            h2h_pool.append(seq)
    h2_hoist = perm_pvalue_mean(h2h_obs, h2h_pool, grouping_index, nperm=20000,
                                direction="greater")

    # =================================================================
    # H4.  PERSONNEL vs COMMODITY BLOCKING
    # =================================================================
    # Per tablet, a 2-symbol entry sequence: 'P' if the entry's commodity is the
    # personnel unit VIR (or carries a VIR head), 'C' if it is any consumable
    # commodity.  Tablets carrying BOTH symbols enter the test.  Same grouping G.
    # PRIMARY = LITERAL (only overt-commodity entries; confound-free).
    h4_obs: List[float] = []
    h4_pool: List[List[str]] = []
    h4_detail = []
    for t in tablets:
        seq = entry_personnel_commodity_sequence(t["entries"], hoist=False)
        if "P" in seq and "C" in seq:
            g = grouping_index(seq)
            if g is not None:
                h4_obs.append(g)
                h4_pool.append(seq)
                h4_detail.append((t["tid"], "".join(seq), g))
    h4 = perm_pvalue_mean(h4_obs, h4_pool, grouping_index, nperm=20000,
                          direction="greater")
    h4_perfect = sum(1 for _t, _s, g in h4_detail if g == 1.0)

    # =================================================================
    # H3.  ROSTER-ORDER  (do shared names recur in the same sequence?)
    # =================================================================
    # Per tablet, ordered list of DISTINCT PN tokens by first occurrence.
    tablet_pn_order: Dict[str, List[str]] = {}
    for t in tablets:
        seen: List[str] = []
        for e in t["entries"]:
            for p in e.pns:
                if p not in seen:
                    seen.append(p)
        if seen:
            tablet_pn_order[t["tid"]] = seen
    pn_tablets: Dict[str, set] = defaultdict(set)
    for tid, pns in tablet_pn_order.items():
        for p in pns:
            pn_tablets[p].add(tid)
    recurring = {p for p, ts in pn_tablets.items() if len(ts) >= 2}

    # tablet pairs sharing >=2 recurring names -> Kendall tau of shared positions
    roster_pairs = []
    for a, b in combinations(sorted(tablet_pn_order), 2):
        sa = [p for p in tablet_pn_order[a] if p in recurring]
        sb = [p for p in tablet_pn_order[b] if p in recurring]
        common = set(sa) & set(sb)
        if len(common) >= 2:
            # positions (ranks) of the shared names in each tablet
            pa = {p: i for i, p in enumerate(tablet_pn_order[a])}
            pb = {p: i for i, p in enumerate(tablet_pn_order[b])}
            names = sorted(common, key=lambda p: pa[p])
            xr = [pa[p] for p in names]
            yr = [pb[p] for p in names]
            tau = kendall_tau(xr, yr)
            roster_pairs.append({"a": a, "b": b, "names": names,
                                 "tau": tau, "k": len(common),
                                 "seq_a": [p for p in tablet_pn_order[a] if p in common],
                                 "seq_b": [p for p in tablet_pn_order[b] if p in common]})

    # roster permutation null: for each pair, fix tablet-a order, randomly permute
    # tablet-b's shared-name order, recompute tau; mean tau over pairs vs null.
    roster_taus = [rp["tau"] for rp in roster_pairs if rp["tau"] is not None]
    roster_obs_mean = (sum(roster_taus) / len(roster_taus)) if roster_taus else float("nan")
    roster_null = float("nan")
    roster_p = float("nan")
    if roster_taus:
        NPERM_R = 50000
        ge = 0
        nmeans = []
        for _ in range(NPERM_R):
            vals = []
            for rp in roster_pairs:
                if rp["tau"] is None:
                    continue
                k = rp["k"]
                xr = list(range(k))
                yr = list(range(k))
                random.shuffle(yr)
                tv = kendall_tau(xr, yr)
                if tv is not None:
                    vals.append(tv)
            if vals:
                nm = sum(vals) / len(vals)
                nmeans.append(nm)
                if nm >= roster_obs_mean:
                    ge += 1
        roster_null = sum(nmeans) / len(nmeans) if nmeans else float("nan")
        roster_p = (ge + 1) / (NPERM_R + 1)

    # =================================================================
    # H1b.  R449 GRAIN-LEAD CONTROL  (the one ordering convention known to hold)
    # =================================================================
    # On multi-commodity tablets: is GRA the FIRST commodity?  (Re-confirm R449's
    # grain-first lead as the baseline ordering signal, without re-deriving it.)
    multi_com_tabs = 0
    gra_lead = 0
    gra_present_multi = 0
    for t in tablets:
        seq = []
        for e in t["entries"]:
            for c in e.commodities:
                if not seq or seq[-1] != c:
                    seq.append(c)
        classes = set(seq)
        if len(classes) >= 2:
            multi_com_tabs += 1
            if "GRA" in classes:
                gra_present_multi += 1
                if seq[0] == "GRA":
                    gra_lead += 1

    # =================================================================
    # REPORT
    # =================================================================
    write_report(N_TOTAL, N_ADMIN, tablets,
                 h1, h1_detail, h1_perfect,
                 h2, h2_hoist, h2_detail, h2_perfect,
                 h4, h4_detail, h4_perfect,
                 roster_pairs, roster_obs_mean, roster_null, roster_p,
                 recurring, pn_tablets,
                 multi_com_tabs, gra_present_multi, gra_lead)


# ---- entry commodity sequence (with R478 header-hoisting) ----
def entry_commodity_sequence(entries: List[Entry]) -> List[str]:
    """Per-ENTRY commodity-class sequence.  A content entry naming exactly one
    commodity contributes that class.  A bare PN+NUM body line inherits the
    nearest preceding header commodity within its section (sections bounded by a
    RULE or a TOTAL line).  Entries with no resolvable commodity are skipped.
    Consecutive duplicate classes from the SAME multi-mention line collapse, but
    distinct ENTRIES are kept (that is what we are sequencing)."""
    # precompute section-header commodity per index
    seq: List[str] = []
    cur_header: Optional[str] = None
    for e in entries:
        if e.is_rule or e.is_total:
            cur_header = None            # section boundary resets the header
            continue
        if e.damaged:
            continue
        # a header line = commodity present, NO numeral (bare declaration)
        com_classes = []
        for c in e.commodities:
            if not com_classes or com_classes[-1] != c:
                com_classes.append(c)
        if com_classes and not e.has_num:
            cur_header = com_classes[0]
            # also counts as an entry of that commodity (the header row)
            seq.append(com_classes[0])
            continue
        if com_classes:
            # quantified commodity line: contributes its (first) commodity class
            seq.append(com_classes[0])
            cur_header = com_classes[0]   # running header for following bare rows
            continue
        # bare PN+NUM (or NUM) body line: inherit header commodity if any
        if e.has_num and cur_header is not None:
            seq.append(cur_header)
    return seq


def literal_commodity_sequence(entries: List[Entry]) -> List[str]:
    """Per-ENTRY commodity-class sequence, LITERAL (NO header-hoisting): only an
    entry that OVERTLY names a commodity contributes (its first commodity class).
    This is the CONFOUND-FREE test of whether free-standing commodity entries
    are grouped -- the hoisted version replicates a header commodity across its
    body rows and is contiguous BY CONSTRUCTION, so it cannot test an
    independent sort."""
    seq: List[str] = []
    for e in entries:
        if e.is_rule or e.is_total or e.damaged:
            continue
        cc: List[str] = []
        for c in e.commodities:
            if not cc or cc[-1] != c:
                cc.append(c)
        if cc:
            seq.append(cc[0])
    return seq


def entry_personnel_commodity_sequence(entries: List[Entry],
                                       hoist: bool = False) -> List[str]:
    """Per-ENTRY 2-symbol sequence: 'P' if the entry's commodity is the VIR
    personnel unit, 'C' if any consumable commodity.  LITERAL by default (only
    overt-commodity entries); hoist=True uses the header-hoisted sequence (the
    confounded variant)."""
    raw = (entry_commodity_sequence(entries) if hoist
           else literal_commodity_sequence(entries))
    out = []
    for c in raw:
        out.append("P" if c in ("VIR", "MUL") else "C")
    return out


# =====================================================================
# 8.  REPORT WRITER
# =====================================================================
def write_report(N_TOTAL, N_ADMIN, tablets,
                 h1, h1_detail, h1_perfect,
                 h2, h2_hoist, h2_detail, h2_perfect,
                 h4, h4_detail, h4_perfect,
                 roster_pairs, roster_obs_mean, roster_null, roster_p,
                 recurring, pn_tablets,
                 multi_com_tabs, gra_present_multi, gra_lead) -> None:
    L: List[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    def wrap(s, width=76, indent="  "):
        words, line = s.split(), ""
        for wd in words:
            if len(line) + len(wd) + 1 > width:
                add(indent + line); line = wd
            else:
                line = (line + " " + wd) if line else wd
        if line:
            add(indent + line)

    def verdict_quant(res, perfect, n_detail, label_signal):
        """Decide SUPPORTED/REJECTED/UNDETERMINED for a grouping/monotone test."""
        if res["n_units"] < 8:
            return "UNDETERMINED"
        eff = res["obs_mean"] - res["null_mean"]
        if res["p"] < 0.01 and eff >= 0.10:
            return "SUPPORTED"
        if res["p"] >= 0.05 or abs(eff) < 0.05:
            return "REJECTED"
        return "UNDETERMINED"

    add(bar)
    add("R525 -- WITHIN-DOCUMENT ENTRY-ORDERING CONVENTIONS  (is there sorting?)")
    add(bar)
    add("")
    wrap("DESCRIPTIVE structural module. R478 fixed the WITHIN-ENTRY slot order "
         "(PN<CLF<COM<NUM); R449 the BETWEEN-ENTRY commodity order (grain-first). "
         "R525 tests what governs the SEQUENCE of ENTRIES (lines) within one "
         "multi-entry tablet. Four sorting hypotheses, each vs a SHUFFLED-ENTRY "
         "null with an effect size; each tablet is its own null so tablet SIZE "
         "is controlled. No phonetic claim (PN=name-shaped token, COM=commodity "
         "logogram). Segmentation REUSED from R478 (split on \\n; tag tokens by "
         "an INDEPENDENT lexicon, never by position); R464 numeral guard.")
    add("")
    add(f"Corpus: {DATA}")
    add(f"  total inscriptions          : {N_TOTAL}")
    add(f"  ADMIN tablets analysed      : {N_ADMIN}")
    add("")
    add("HYPOTHESES:")
    add("  H1  QUANTITY-SORT       entries ordered by amount (monotone run)?")
    add("  H2  COMMODITY-GROUPING  same-commodity entries contiguous (not interleaved)?")
    add("  H3  ROSTER-ORDER        recurring names recur in the SAME sequence?")
    add("  H4  PERSONNEL/COMMODITY VIR census vs commodity kept in separate blocks?")
    add("  [baseline] R449 grain-LEAD: GRA the first commodity on multi-com tablets.")
    add("")

    # ---- H1 ----
    add(bar)
    add("H1.  QUANTITY-SORT  (are quantified entries amount-ordered?)")
    add(sub)
    wrap("Per tablet with >=3 quantified content entries (non-total, non-SA-RA2, "
         "undamaged), take the entry quantities IN TABLET ORDER and score "
         "monotonicity M = max(non-increasing steps, non-decreasing steps)/steps "
         "(1.0 = perfectly sorted either direction; ~0.5+ for short runs by "
         "chance). NULL = reshuffle each tablet's OWN quantity multiset (size "
         "controlled), recompute mean M.")
    add("")
    add(f"  tablets with >=3 quantified entries : {h1['n_units']}")
    add(f"  observed mean M    = {h1['obs_mean']:.4f}")
    add(f"  shuffled null mean = {h1['null_mean']:.4f} (sd {h1['null_sd']:.4f})")
    add(f"  one-sided p (M>=obs) = {h1['p']:.5f}")
    add(f"  effect size (obs-null) = {h1['obs_mean']-h1['null_mean']:+.4f}")
    add(f"  tablets PERFECTLY monotone (M=1.0): {h1_perfect}/{h1['n_units']}")
    add("")
    add("  Examples (tablet : quantities in order : M):")
    for tid, qs, m in sorted(h1_detail, key=lambda r: -r[2])[:6]:
        shown = ", ".join(f"{q:g}" for q in qs[:10]) + ("..." if len(qs) > 10 else "")
        add(f"     {tid:9s} [{shown}]  M={m:.2f}")
    for tid, qs, m in sorted(h1_detail, key=lambda r: r[2])[:4]:
        shown = ", ".join(f"{q:g}" for q in qs[:10]) + ("..." if len(qs) > 10 else "")
        add(f"     {tid:9s} [{shown}]  M={m:.2f}")
    v1 = verdict_quant(h1, h1_perfect, h1_detail, "monotone")
    h1_eff = h1["obs_mean"] - h1["null_mean"]
    add("")
    add(f"  VERDICT H1 (quantity-sort): {v1}")
    if v1 == "REJECTED" and h1["p"] < 0.05:
        wrap(f"Entries are NOT meaningfully sorted by amount. The observed "
             f"monotonicity sits only {h1_eff:+.3f} above the shuffled null -- "
             f"a negligible effect (the p={h1['p']:.4f} merely reflects the large "
             f"N={h1['n_units']}, not a real ordering). The short-run baseline is "
             f"already ~0.70 by chance (a length-3 run is monotone two-thirds of "
             f"the time). Only {h1_perfect} tablets are perfectly monotone. "
             f"Quantities track the WHO/WHAT of each line, NOT a numeric sort.",
             indent="     ")
    elif v1 == "REJECTED":
        wrap("Entries are NOT sorted by amount: observed monotonicity is at or "
             "below the shuffled-entry null.", indent="     ")
    add("")

    # ---- H2 ----
    add(bar)
    add("H2.  COMMODITY-GROUPING  (same-commodity entries contiguous?)")
    add(sub)
    wrap("Grouping G = 1-(R-k)/(L-k) over the per-ENTRY commodity sequence, where "
         "R=#same-commodity runs, k=#distinct commodities, L=length: G=1 "
         "perfectly grouped (one block per commodity), G=0 maximally interleaved. "
         "NULL = reshuffle each tablet's OWN commodity multiset.")
    add("")
    wrap("TWO measurements are reported. (1) LITERAL (PRIMARY, confound-free): "
         "only entries that OVERTLY name a commodity contribute -- this asks "
         "whether free-standing commodity entries are blocked. (2) HOISTED "
         "(CONTROL): a bare PN+NUM body line inherits its section-header "
         "commodity (R478). The HOISTED number is contiguous BY CONSTRUCTION of "
         "the header-led column layout (a commodity declared once and inherited "
         "by the rows beneath it is trivially one run), so it CANNOT test an "
         "independent sort -- it merely re-describes the layout. The verdict "
         "rests on the LITERAL measurement.")
    add("")
    add("  (1) LITERAL (free-standing commodity entries; PRIMARY):")
    add(f"      tablets with >=2 literal-commodity entries : {h2['n_units']}")
    add(f"      observed mean G    = {h2['obs_mean']:.4f}")
    add(f"      shuffled null mean = {h2['null_mean']:.4f} (sd {h2['null_sd']:.4f})")
    add(f"      one-sided p (G>=obs) = {h2['p']:.5f}")
    add(f"      effect size (obs-null) = {h2['obs_mean']-h2['null_mean']:+.4f}")
    add(f"      tablets PERFECTLY grouped (G=1.0): {h2_perfect}/{h2['n_units']}")
    add("")
    add("  (2) HOISTED control (confounded by the header layout -- NOT a sort):")
    add(f"      tablets with >=2-commodity hoisted seq : {h2_hoist['n_units']}")
    add(f"      observed mean G    = {h2_hoist['obs_mean']:.4f}")
    add(f"      shuffled null mean = {h2_hoist['null_mean']:.4f}")
    add(f"      effect size (obs-null) = {h2_hoist['obs_mean']-h2_hoist['null_mean']:+.4f}")
    add("")
    add("  Examples (tablet : LITERAL commodity entry-sequence : G):")
    for tid, seq, g in sorted(h2_detail, key=lambda r: -r[2])[:5]:
        shown = " ".join(seq[:14]) + ("..." if len(seq) > 14 else "")
        add(f"     {tid:9s} [{shown}]  G={g:.2f}")
    for tid, seq, g in sorted(h2_detail, key=lambda r: r[2])[:5]:
        shown = " ".join(seq[:14]) + ("..." if len(seq) > 14 else "")
        add(f"     {tid:9s} [{shown}]  G={g:.2f}")
    v2 = verdict_quant(h2, h2_perfect, h2_detail, "grouped")
    add("")
    add(f"  VERDICT H2 (commodity-grouping): {v2}")
    h2_eff = h2["obs_mean"] - h2["null_mean"]
    if v2 == "SUPPORTED":
        wrap(f"Even on the confound-free LITERAL measurement (free-standing "
             f"commodity entries only, NO hoisting), same-commodity entries are "
             f"contiguous above chance: mean G {h2['obs_mean']:.2f} vs shuffled "
             f"null {h2['null_mean']:.2f} (effect {h2_eff:+.2f}, p={h2['p']:.4f}, "
             f"N={h2['n_units']}); {h2_perfect}/{h2['n_units']} tablets are "
             f"PERFECTLY grouped. This is a MODERATE tendency, not a rigid sort: "
             f"a substantial minority interleave (HT30 CYP NI VIN OLE NI VIN OLE "
             f"and HT90 GRA NI OLE GRA NI OLE at G=0 cycle through commodities "
             f"instead of blocking them). It is consistent with -- and partly a "
             f"reflection of -- the R449/R478 header-led column layout (a "
             f"commodity declared and then listed), so it is best read as a "
             f"COMMODITY-BLOCKING tendency of that layout rather than proof of an "
             f"independent 'sort entries by commodity' rule; the inflated HOISTED "
             f"figure (G~{h2_hoist['obs_mean']:.2f}) shows how strong the pure "
             f"layout effect is.", indent="     ")
    else:
        wrap(f"On the confound-free LITERAL measurement the grouping signal is "
             f"weak (mean G {h2['obs_mean']:.2f} vs null {h2['null_mean']:.2f}, "
             f"effect {h2_eff:+.2f}): many genuinely multi-commodity tablets are "
             f"INTERLEAVED (e.g. HT30 CYP NI VIN OLE NI VIN OLE, G=0; HT90 GRA NI "
             f"OLE GRA NI OLE, G=0). The strong HOISTED number "
             f"(G~{h2_hoist['obs_mean']:.2f}) is an artefact of the header-led "
             f"column layout, NOT an entry-sort rule. Same-commodity blocking is "
             f"therefore at most a TENDENCY of the header/paragraphos layout, not "
             f"a governing sort of free entries.", indent="     ")
    add("")

    # ---- H4 ----
    add(bar)
    add("H4.  PERSONNEL vs COMMODITY BLOCKING  (VIR block vs consumable block)")
    add(sub)
    wrap("Per tablet carrying BOTH a personnel (VIR) commodity and a consumable "
         "commodity (LITERAL overt-commodity entries only, confound-free), build "
         "the 2-symbol entry sequence (P=VIR, C=other) and score the same "
         "grouping G. SUPPORTED would mean VIR and consumables sit in separate "
         "contiguous blocks (HT100: a VIR census, KU-RO, then a SA-RA2 commodity "
         "block). NULL = reshuffle the P/C multiset per tablet.")
    add("")
    add(f"  tablets with BOTH a VIR and a consumable entry : {h4['n_units']}")
    if h4["n_units"] >= 1:
        add(f"  observed mean G    = {h4['obs_mean']:.4f}")
        add(f"  shuffled null mean = {h4['null_mean']:.4f} (sd {h4['null_sd']:.4f})")
        add(f"  one-sided p (G>=obs) = {h4['p']:.5f}")
        add(f"  effect size (obs-null) = {h4['obs_mean']-h4['null_mean']:+.4f}")
        add(f"  tablets PERFECTLY blocked (G=1.0): {h4_perfect}/{h4['n_units']}")
        add("")
        add("  Cases (tablet : P/C entry-sequence : G):")
        for tid, seq, g in sorted(h4_detail, key=lambda r: -r[2]):
            add(f"     {tid:9s} [{seq}]  G={g:.2f}")
    v4 = verdict_quant(h4, h4_perfect, h4_detail, "blocked") if h4["n_units"] >= 8 else "UNDETERMINED"
    add("")
    add(f"  VERDICT H4 (personnel/commodity blocking): {v4}")
    if v4 == "UNDETERMINED":
        wrap("Too few tablets carry BOTH a VIR sub-ledger and a consumable "
             "sub-ledger for a powered null; the cases that exist (listed above) "
             "are reported descriptively.", indent="     ")
    add("")

    # ---- H3 ----
    add(bar)
    add("H3.  ROSTER-ORDER  (do recurring names recur in the SAME sequence?)")
    add(sub)
    wrap("Take the recurring-name roster (PN tokens on >=2 admin tablets, the "
         "R454/R433 stable-roster notion) and, for every tablet PAIR sharing >=2 "
         "recurring names, measure Kendall rank-correlation tau of those names' "
         "ENTRY positions between the two tablets (+1 same order, -1 reversed). "
         "NULL = randomly permute one tablet's shared-name order.")
    add("")
    n_recur = len(recurring)
    add(f"  recurring PN tokens (on >=2 admin tablets) : {n_recur}")
    add(f"  tablet PAIRS sharing >=2 recurring names   : {len(roster_pairs)}")
    add("")
    if roster_pairs:
        add("  Per-pair shared-name sequences and tau:")
        for rp in roster_pairs:
            tau = rp["tau"]
            add(f"     {rp['a']:7s} {rp['b']:7s}  k={rp['k']}  tau={tau:+.2f}"
                if tau is not None else
                f"     {rp['a']:7s} {rp['b']:7s}  k={rp['k']}  tau=n/a")
            add(f"        {rp['a']}: {rp['seq_a']}")
            add(f"        {rp['b']}: {rp['seq_b']}")
        add("")
        add(f"  observed mean tau  = {roster_obs_mean:+.4f}")
        add(f"  shuffled null mean = {roster_null:+.4f}")
        add(f"  one-sided p (tau>=obs) = {roster_p:.5f}")
    else:
        add("  (no qualifying pairs)")
    add("")
    # verdict for H3: data-availability dominated
    if len(roster_pairs) < 8:
        v3 = "UNDETERMINED"
    elif roster_p < 0.01 and roster_obs_mean > 0.2:
        v3 = "SUPPORTED"
    elif roster_p >= 0.05:
        v3 = "REJECTED"
    else:
        v3 = "UNDETERMINED"
    add(f"  VERDICT H3 (roster-order): {v3}")
    wrap("The roster-ORDER hypothesis is DATA-STARVED: only a handful of tablet "
         "pairs share two or more recurring names, far too few for a powered "
         "rank-correlation null. The qualifying pairs are MIXED (some keep the "
         "shared names in the same relative order, others reverse them), so even "
         "descriptively there is no stable cross-tablet name sequence. The R454 "
         "roster is a stable SET of regulars, NOT a stable ORDER.", indent="     ")
    add("")

    # ---- baseline R449 grain-lead ----
    add(bar)
    add("BASELINE.  R449 GRAIN-LEAD  (the one ordering convention known to hold)")
    add(sub)
    pct = 100.0 * gra_lead / gra_present_multi if gra_present_multi else 0.0
    add(f"  multi-commodity tablets                 : {multi_com_tabs}")
    add(f"  ...with GRA present                     : {gra_present_multi}")
    add(f"  ...where GRA is the FIRST commodity     : {gra_lead}  ({pct:.0f}%)")
    wrap("This re-confirms (does not re-derive) R449: when grain is on a "
         "multi-commodity tablet it leads the commodity sequence. This is the "
         "ONE robust between-entry ordering convention; it is a COMMODITY lead, "
         "not an entry-SORT.", indent="  ")
    add("")

    # ---- BOTTOM LINE ----
    add(bar)
    add("BOTTOM LINE")
    add(sub)
    add("")
    tally = {"H1 quantity-sort": v1, "H2 commodity-grouping": v2,
             "H3 roster-order": v3, "H4 personnel/commodity blocking": v4}
    sup = [k for k, v in tally.items() if v == "SUPPORTED"]
    rej = [k for k, v in tally.items() if v == "REJECTED"]
    und = [k for k, v in tally.items() if v == "UNDETERMINED"]
    wrap(f"Within a multi-entry Linear A ledger there is NO entry-SORT: the "
         f"sequence of entries is not ranked by quantity, not keyed to a fixed "
         f"name order, and personnel/commodity blocks are not reliably separated. "
         f"The ONE entry-level regularity is a moderate COMMODITY-CONTIGUITY "
         f"tendency that follows the R449/R478 commodity-block-then-list layout, "
         f"not a fresh sorting rule. Testing four hypotheses against shuffled-"
         f"entry nulls (each tablet its own null, so size is controlled): "
         f"QUANTITY-SORT is {v1} (mean monotonicity {h1['obs_mean']:.2f} vs null "
         f"{h1['null_mean']:.2f}, p={h1['p']:.3f}, N={h1['n_units']} tablets; the "
         f"significant p merely reflects N -- the effect is a negligible "
         f"{h1['obs_mean']-h1['null_mean']:+.2f}) -- amounts track each line's "
         f"named party, not a numeric ranking; COMMODITY-GROUPING is {v2} on the "
         f"confound-free LITERAL test (mean grouping {h2['obs_mean']:.2f} vs null "
         f"{h2['null_mean']:.2f}, effect {h2['obs_mean']-h2['null_mean']:+.2f}, "
         f"p={h2['p']:.4f}, N={h2['n_units']}) -- same-commodity entries are "
         f"contiguous more often than chance, a MODERATE tendency (a sizeable "
         f"minority still interleave, HT30/HT90 at G=0) that mirrors the "
         f"header-led column layout rather than an independent sort, as the "
         f"inflated hoisted grouping (G~{h2_hoist['obs_mean']:.2f}) underlines; "
         f"ROSTER-ORDER is {v3} (only {len(roster_pairs)} tablet-pairs share >=2 "
         f"recurring names -- data-starved, and those pairs are MIXED in "
         f"direction with a slightly NEGATIVE mean tau, so the R454 roster is a "
         f"stable SET, not a stable ORDER); PERSONNEL/COMMODITY BLOCKING is {v4} "
         f"(only {h4['n_units']} tablets carry both a VIR census and a consumable "
         f"sub-ledger -- underpowered; the clean cases like HT100 PPCCCCCC do "
         f"block, but PE1/KH7a interleave). The clearest ordering convention "
         f"remains R449's grain-LEAD ({pct:.0f}% of GRA-bearing multi-commodity "
         f"tablets open on GRA) -- a commodity LEAD inherited by a header, NOT an "
         f"entry sort. CONCLUSION: entries are essentially FREE-ORDER; the only "
         f"structure on the entry SEQUENCE is the R449 grain-first lead and the "
         f"R478 commodity-header-then-rows layout (which produces the moderate "
         f"H2 contiguity), neither of which is a sort of free-standing entries. "
         f"Verdict tally -- SUPPORTED: {', '.join(sup) if sup else 'none'}; "
         f"REJECTED: {', '.join(rej) if rej else 'none'}; UNDETERMINED: "
         f"{', '.join(und) if und else 'none'}. DESCRIPTIVE; no phonetic claim.")
    add("")
    wrap("CAVEATS: (i) one \\n-line = one entry is the R478 segmentation "
         "assumption; multi-head lines are rare. (ii) the HOISTED grouping number "
         "is reported but is NOT used for the verdict: a commodity declared once "
         "in a header and inherited by the rows beneath it is contiguous BY "
         "CONSTRUCTION of the R478/R449 column layout, so it re-describes the "
         "layout rather than testing an independent sort -- the verdict uses the "
         "LITERAL free-standing-commodity measurement. (iii) the monotonicity "
         "baseline for short runs is well above 0.5 (a length-3 run is monotone "
         "~2/3 of the time by chance), which the per-tablet shuffle null absorbs. "
         "(iv) quantities use the R464-guarded summed numeral run; uncountable "
         "Aegean glyphs fold to 0. (v) H3/H4 are data-limited (few qualifying "
         "tablets), reported descriptively and marked UNDETERMINED, not forced.")
    add("")
    add(bar)
    add("END OF R525 REPORT")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")

    # stdout summary
    print("WROTE", OUT_PATH)
    print(f"admin tablets={N_ADMIN}")
    print(f"H1 quantity-sort : obs M={h1['obs_mean']:.4f} null={h1['null_mean']:.4f} "
          f"p={h1['p']:.4f} N={h1['n_units']} -> {v1}")
    print(f"H2 commodity-grp : obs G={h2['obs_mean']:.4f} null={h2['null_mean']:.4f} "
          f"p={h2['p']:.4f} N={h2['n_units']} -> {v2}")
    print(f"H3 roster-order  : pairs={len(roster_pairs)} obs tau={roster_obs_mean:+.4f} "
          f"null={roster_null:+.4f} p={roster_p:.4f} -> {v3}")
    print(f"H4 P/C blocking  : obs G={h4['obs_mean']:.4f} null={h4['null_mean']:.4f} "
          f"p={h4['p']:.4f} N={h4['n_units']} -> {v4}")
    print(f"baseline grain-lead: {gra_lead}/{gra_present_multi} = {pct:.0f}%")


if __name__ == "__main__":
    main()
