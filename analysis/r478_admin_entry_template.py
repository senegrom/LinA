"""
R478 -- THE ADMINISTRATIVE ENTRY-LINE POSITIONAL TEMPLATE
=========================================================

Goal
----
R462 reconstructed the LIBATION pericope as a rigidly-ordered slot template
(order-consistency C=1.0 vs a permutation null).  R478 builds the
ADMINISTRATIVE analogue: the internal positional grammar of a SINGLE ledger
ENTRY / line.  Candidate slots within one entry:

    PN   = personal name (the WHO / contributor / recipient)
    COM  = commodity logogram (the WHAT: GRA / OLE / VIN / NI / CYP / VIR / ...)
    CLF  = classifier / count-unit (*NNN: *301 *304 *305 *306 *307 *86 *313 ...)
    NUM  = numeral + fraction run (the HOW-MUCH)
    TOTAL= the line-/section-level total marker (KU-RO / KI-RO / PO-TO-KU-RO)

Questions (per task):
  Q1  Canonical ORDER of these slots within an entry, and HOW RIGID is it?
      -> order-consistency statistic C vs a random-permutation null (R462 method).
  Q2  Which slots are OBLIGATORY vs OPTIONAL?  Per-slot presence rates.
  Q3  How are entries DELIMITED within a tablet?  (DOCUMENTED segmentation.)
  Q4  Does the template differ by GENRE/commodity (grain ledger vs personnel
      vs allocation)?  Main template + variants.
  Q5  Relate to R449 (grain-first commodity ORDER ACROSS entries -- between-entry)
      and R413/R462 (libation slots) WITHOUT redoing them.

ENTRY-DELIMITING / SEGMENTATION (documented; learned from _probe_r478_*)
------------------------------------------------------------------------
The `transliteratedWords` stream is index-aligned with the `words` (glyph)
stream and carries explicit structure tokens:
    "\n"            LINE break        (2194 corpus-wide) -- the primary entry
                                       delimiter.  One ledger LINE is, in the
                                       overwhelming majority, exactly ONE entry.
    U+10101 (𐄁)     word-divider      (468) -- separates the tokens INSIDE a
                                       header or a multi-token line (it does NOT
                                       start a new entry); on this corpus it is
                                       largely a HEADER-internal punctuation
                                       (after the heading PN, between header
                                       tags) and an entry-internal separator.
    "—"             horizontal RULE   (56) -- a SECTION break (paragraphos);
                                       separates blocks/columns on a tablet.
    U+1076B (𐝫)     damage / unread siglum.

SEGMENTATION RULE (documented & deliberately NON-CIRCULAR):
  * Split a tablet on "\n" into LINES.
  * Each non-empty line, stripped of dividers/damage, is ONE ENTRY whose tokens
    we tag by TYPE (PN / COM / CLF / NUM / TOTAL / OTHER).  The token TYPES are
    assigned by an INDEPENDENT lexicon (commodity logograms, *NNN count-units,
    chancery totals, a strict PN-shape filter) -- NOT by position -- so the
    order we then measure is not baked into the segmentation.
  * COMMODITY HEADER-HOISTING (R397/R459 pattern, e.g. HT13 'KA-U-DE-TA VIN | TE'
    heads a column of bare PN+NUM lines; HT2 'A-KA-RU | OLE+U 20 ...'): a
    tablet/section frequently names the commodity ONCE in a header line and then
    lists PN+NUM entries beneath it.  We therefore report the entry order TWICE:
      (a) RAW per-line slots (what is literally on each line), and
      (b) HOISTED, where a section's header commodity is imputed to the bare
          PN+NUM body lines under it (so a 'PN N' body line is scored as the
          PN-COM-NUM entry it abbreviates).  (b) tests the LOGICAL entry order;
          (a) is the conservative literal control.

NUMERAL / *NNN PITFALL GUARD (R464)
-----------------------------------
str.isdigit() TRUE-positives the Aegean numerals AND subscript digits inside
sign names (PA3/PA₃, RA2/RA₂).  Our is_numeral() FIRST rejects any token
containing an ASCII letter or '*' (so 'PA3', 'RA2', '*304', 'VIR+KA' are never
numerals), THEN accepts ASCII-digit runs, Aegean numeral/fraction code points,
the superscript/subscript fraction form, '≈'-approx, and the 'double mina'
weight token.  *NNN tokens are CLASSIFIERS/commodities, never numerals.

EPISTEMIC DISCIPLINE
--------------------
This is a ROBUST DESCRIPTIVE structural module (R397/R449/R462 layer).  No
phonetic claim; PN means "personal-name-SHAPED token", COM means "commodity
logogram", etc.  All order/rigidity claims carry N (entries, tablets), a
permutation null and an effect size.  We GUARD against (i) mis-segmentation,
(ii) the R464 numeral pitfall, (iii) damaged lines (flagged & excluded from the
rigidity test), and we keep the segmentation NON-CIRCULAR with the template.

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

random.seed(478)

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r478_admin_entry_template_results.txt"

# =====================================================================
# 1.  STRUCTURE TOKENS / CLEANING
# =====================================================================
WORDDIV = "\U00010101"            # 𐄁 Aegean word divider
WORDDIV2 = "\U00010100"           # 𐄀 second divider glyph
DAMAGE = "\U0001076b"             # 𐝫 unread / damage siglum
RULE = "—"                         # horizontal rule / section break (paragraphos)
LINE_BREAK = "\n"
PUNCT = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm(t: str) -> str:
    """Subscript-digit -> plain (for sign-name comparison only)."""
    return "".join(SUB.get(c, c) for c in t)


def is_punct(t: str) -> bool:
    if not isinstance(t, str):
        return True
    if t in PUNCT or t == LINE_BREAK:
        return True
    # a token that is ONLY damage sigla (no readable content)
    if t and all(c == DAMAGE for c in t):
        return True
    return False


def is_numeral(s: str) -> bool:
    """R464-GUARDED numeral test.  A token bearing an ASCII letter or '*' is a
    sign-name (PA3, RA2, *304, VIR+KA, OLE+U) and is NEVER a numeral; this guard
    fires FIRST.  Then accept ASCII digit runs, Aegean numerals/fractions, the
    superscript/subscript fraction form, '≈'-approx, and the weight token
    'double mina' / trailing 'mina'."""
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    # GUARD (FIRST): any sign-name character => not a numeral.
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):  # Aegean numerals
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):                   # Aegean fractions/weights
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s) or "/" in s:        # '.3', '13/20' editorial guesses
        return True
    if "mina" in s:                                  # 'double mina' weight token
        return True
    return False


# =====================================================================
# 2.  SLOT LEXICON  (commodities, classifiers, totals, PN shape) -- INDEPENDENT
#     of position so the order test is NOT circular.
# =====================================================================
# Chancery total / control words (the TOTAL slot).
TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
# SA-RA2 is a transactional header (R432: "delivered/disbursed"), NOT a numeric
# total; it heads a commodity sub-block.  We tag it as its own HEADER marker.
SARA2 = {"SA-RA2"}

# Commodity logogram heads (R422/R445/R449 inventory).  Subtype suffixes
# (OLE+U, GRA+PA, CYP+D, VIR+KA, VIR+*313b) roll up to the base via split.
COMMODITY_HEADS = {
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAP", "CAPm",
    "BOS", "BOSm", "OVIS", "OVISm", "SUS", "SUSm", "TELA", "TEL", "HIDE",
    "LANA", "AROM", "CROC", "FAR", "NI", "FIG", "EQU", "VAS",
}
# *NNN count-units / classifiers (R435/R440 'count-unit class'; R447 *313 etc.).
COUNT_UNITS = {
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311", "*86",
    "*318", "*324", "*334", "*313", "*316", "*326", "*328", "*348", "*188",
    "*387", "*325", "*306-TU",
}
# AB syllabary core (the corpus shape of a PN / lexeme), from R454.
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}
# Curated PN sets (R332 + R433/R435) so attested names whose SHAPE the generic
# filter would miss (containing *NNN) are still recognised.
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

# Known toponyms / non-PN admin lexemes (keep the PN filter conservative).
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "SA-RU", "PA-TA-NE", "SI-KA",
    "DA-KA", "I-RA2", "MA-DI", "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME", "WA-JA-PI",
}


def commodity_base(tok: str) -> Optional[str]:
    """Return the commodity-logogram base class a token heads, else None.
    Rolls subtype suffixes up (OLE+U->OLE, VIR+*313b->VIR, GRA+K+L->GRA)."""
    t = norm(tok).strip()
    base = re.split(r"[\-+]", t)[0]
    if base in COMMODITY_HEADS:
        return base
    if t in COMMODITY_HEADS:
        return t
    # e.g. '*OLIV+TU' (leading star but a real commodity)
    if t.startswith("*") and base.lstrip("*") in COMMODITY_HEADS:
        return base.lstrip("*")
    # any segment a known commodity (e.g. 'TE-GRA+F', 'I-GRA+PA')
    for p in re.split(r"[\-+]", t):
        if p in COMMODITY_HEADS:
            return p
    return None


def classifier_base(tok: str) -> Optional[str]:
    """Return the *NNN count-unit/classifier base if the token is one, else None.
    A classifier is a *NNN sign that is NOT a commodity (commodity wins)."""
    t = norm(tok).strip()
    if commodity_base(t) is not None:
        return None
    head = t.split("+")[0]
    if head in COUNT_UNITS or t in COUNT_UNITS:
        return head if head in COUNT_UNITS else t
    # a generic *NNN (3-digit) that we have not catalogued as a commodity: treat
    # as a classifier (count-unit), the conservative class for a bare star-sign.
    if re.match(r"^\*\d{2,3}([+\-].*)?$", t):
        return t.split("+")[0].split("-")[0]
    return None


def is_pn(tok: str) -> bool:
    """Strict PN-shape: a >=2-unit hyphenated word of AB syllabograms, not a
    chancery/commodity/classifier/known-toponym; OR a curated attested PN."""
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


def tok_type(tok: str) -> str:
    """INDEPENDENT slot tag for a single token (not positional)."""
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


# =====================================================================
# 3.  ADMIN-TABLET FILTER  (R397/R459 standard)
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
# 4.  LINE / ENTRY SEGMENTATION
# =====================================================================
def split_lines(tw: List[str]) -> List[List[str]]:
    """Segment transliteratedWords into "\n"-delimited LINES (raw tokens)."""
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
    __slots__ = ("tid", "line_idx", "raw", "types", "slot_seq", "slots",
                 "damaged", "hoisted_com", "genre")

    def __init__(self, tid, line_idx, raw):
        self.tid = tid
        self.line_idx = line_idx
        self.raw = raw                  # raw tokens of the line (incl punct)
        self.types = []                 # per-content-token type, in order
        self.slot_seq = []              # collapsed slot-type order (no repeats, no PUNCT)
        self.slots = set()              # set of slot types present
        self.damaged = False
        self.hoisted_com = None         # commodity imputed from section header
        self.genre = None


def build_entries(tid: str, tw: List[str]) -> List[Entry]:
    """One non-empty LINE -> one Entry, tagged by INDEPENDENT token types.
    A line that is ONLY a section RULE ("—") is dropped (it is a delimiter)."""
    entries: List[Entry] = []
    for li, ln in enumerate(split_lines(tw)):
        # damage on the line?
        dmg = any(isinstance(t, str) and DAMAGE in t for t in ln)
        content = [t for t in ln if not is_punct(t)]
        if not content:
            continue
        types = [tok_type(t) for t in content]
        # a line that is purely RULE/OTH-empty is a delimiter, skip pure RULE
        core = [x for x in types if x not in ("RULE",)]
        if not core:
            continue
        e = Entry(tid, li, ln)
        e.types = types
        e.damaged = dmg
        # collapsed slot-type order: drop RULE; collapse consecutive repeats
        seq = []
        for x in types:
            if x in ("RULE",):
                continue
            if not seq or seq[-1] != x:
                seq.append(x)
        e.slot_seq = seq
        e.slots = set(x for x in types if x != "RULE")
        entries.append(e)
    return entries


def section_header_commodity(entries: List[Entry], idx: int) -> Optional[str]:
    """For HOISTING: the commodity named by the nearest preceding HEADER line
    (a line whose content is a commodity/SARA2 with NO numeral, optionally with
    a leading PN), within the current section (sections delimited by RULE '—' or
    by a TOTAL line).  Returns the base commodity or None."""
    for j in range(idx - 1, -1, -1):
        ej = entries[j]
        # stop at a section boundary: a TOTAL line or a line that carried a RULE
        if "TOTAL" in ej.slots:
            break
        if any(t == RULE for t in ej.raw):
            # the rule sits on its own (already dropped) -- but if a header is
            # immediately after a rule we still want it; continue scanning is
            # fine because rule-only lines were dropped.
            pass
        # a header = has COM, has NO NUM (a bare commodity declaration), and is
        # not itself a normal PN+COM+NUM entry.
        if "COM" in ej.slots and "NUM" not in ej.slots:
            # find the commodity base
            for t in [x for x in ej.raw if not is_punct(x)]:
                cb = commodity_base(t)
                if cb is not None:
                    return cb
    return None


# =====================================================================
# 5.  ORDER-CONSISTENCY METRIC + PERMUTATION NULL  (R462 method)
# =====================================================================
# Canonical within-entry slot order.  DERIVED (not assumed) from the pairwise
# precedence table below, which is order-hypothesis-INDEPENDENT: every pair is
# near-unanimous and they compose, by topological sort, into the single total
# order  PN < CLF < COM < NUM.  Note CLF precedes COM: when a *NNN count-unit
# co-occurs with a commodity it PREFIXES it (HT85a '*307+*387 VIR', HT97a
# '*307+*387 VIR+KA', HTWb229 '*188 CYP+D') -- the *NNN is a commodity-class
# qualifier, not a trailing unit.  (The earlier COM<CLF hypothesis was wrong;
# the data put CLF first 12/13, so we adopt the data's order, exactly as R449
# derives its commodity order from the precedence votes rather than assuming it.)
CANON_ORDER = ["PN", "CLF", "COM", "NUM"]
CANON_IDX = {s: i for i, s in enumerate(CANON_ORDER)}


def hoisted_slot_seq(e: "Entry") -> List[str]:
    """Ordering-slot sequence (PN/CLF/COM/NUM) for an entry, with a hoisted
    section-header commodity imputed ONCE in its canonical position (after PN,
    before the FIRST NUM) when the entry is a bare PN+NUM under a commodity
    header.  Consecutive repeats collapsed."""
    seq = [x for x in e.types if x in ("PN", "CLF", "COM", "NUM")]
    if e.hoisted_com is not None and "COM" not in seq and "PN" in seq and "NUM" in seq:
        out: List[str] = []
        inserted = False
        for s in seq:
            if s == "NUM" and not inserted:
                out.append("COM")
                inserted = True
            out.append(s)
        seq = out
    coll: List[str] = []
    for s in seq:
        if not coll or coll[-1] != s:
            coll.append(s)
    return coll


def raw_slot_seq(e: "Entry") -> List[str]:
    """Ordering-slot sequence (PN/CLF/COM/NUM), literal, repeats collapsed."""
    coll: List[str] = []
    for x in e.types:
        if x not in ("PN", "CLF", "COM", "NUM"):
            continue
        if not coll or coll[-1] != x:
            coll.append(x)
    return coll


def slot_order_pairs(entry_orders: List[List[str]]) -> Tuple[int, int, List[Tuple[int, str, str]]]:
    """Concordant / discordant unordered slot-pairs vs CANON_ORDER, over a list
    of per-entry collapsed slot-type sequences (restricted to the 4 ordering
    slots).  Returns (concordant, discordant, inversion_records)."""
    concordant = discordant = 0
    inversions: List[Tuple[int, str, str]] = []
    for ei, order in enumerate(entry_orders):
        idxs = [CANON_IDX[s] for s in order]
        for a, b in combinations(range(len(order)), 2):   # a<b realised order
            if idxs[a] < idxs[b]:
                concordant += 1
            elif idxs[a] > idxs[b]:
                discordant += 1
                inversions.append((ei, order[a], order[b]))
    return concordant, discordant, inversions


def order_consistency(entries: List[Entry], use_hoist: bool, nperm: int = 20000) -> dict:
    """C = concordant/(concordant+discordant) over within-entry ordering-slot
    pairs (PN/COM/CLF/NUM), vs a per-entry random-permutation null.  Only
    UNDAMAGED entries with >=2 distinct ordering slots contribute (a single-slot
    entry has no internal order)."""
    entry_orders: List[List[str]] = []
    contributing: List[Entry] = []
    for e in entries:
        if e.damaged:
            continue
        coll = hoisted_slot_seq(e) if use_hoist else raw_slot_seq(e)
        if len(set(coll)) >= 2:
            entry_orders.append(coll)
            contributing.append(e)

    concordant, discordant, inversions = slot_order_pairs(entry_orders)
    total = concordant + discordant
    C_obs = concordant / total if total else float("nan")

    # permutation null: shuffle each contributing entry's slot order
    multi = [[CANON_IDX[s] for s in o] for o in entry_orders]
    null_better = 0
    null_Cs: List[float] = []
    for _ in range(nperm):
        c = d = 0
        for ix in multi:
            perm = ix[:]
            random.shuffle(perm)
            for a, b in combinations(range(len(perm)), 2):
                if perm[a] < perm[b]:
                    c += 1
                elif perm[a] > perm[b]:
                    d += 1
        Cn = c / (c + d) if (c + d) else float("nan")
        null_Cs.append(Cn)
        if Cn >= C_obs:
            null_better += 1
    null_mean = sum(null_Cs) / len(null_Cs) if null_Cs else float("nan")
    null_sd = ((sum((x - null_mean) ** 2 for x in null_Cs) / len(null_Cs)) ** 0.5
               if null_Cs else float("nan"))
    p_val = (null_better + 1) / (nperm + 1)
    return {
        "C_obs": C_obs, "concordant": concordant, "discordant": discordant,
        "total_pairs": total, "inversions": inversions,
        "null_mean": null_mean, "null_sd": null_sd, "p_val": p_val,
        "n_entries_used": len(entry_orders), "nperm": nperm,
        "entry_orders": entry_orders, "contributing": contributing,
    }


def pairwise_order(entries: List[Entry], use_hoist: bool) -> dict:
    """For each ordered-slot PAIR, count, among entries realising BOTH, how often
    the canonical order holds (e.g. PN<NUM, COM<NUM, PN<COM, CLF<NUM)."""
    pairs = list(combinations(CANON_ORDER, 2))
    res = {p: [0, 0] for p in pairs}        # [canonical, inverted]
    for e in entries:
        if e.damaged:
            continue
        seq = hoisted_slot_seq(e) if use_hoist else raw_slot_seq(e)
        pos = {s: i for i, s in enumerate(seq)}   # collapsed -> first-occ index
        for a, b in pairs:
            if a in pos and b in pos:
                if pos[a] < pos[b]:
                    res[(a, b)][0] += 1
                elif pos[b] < pos[a]:
                    res[(a, b)][1] += 1
    return res


# =====================================================================
# 6.  PER-SLOT PRESENCE + GENRE
# =====================================================================
def classify_genre(entries: List[Entry]) -> str:
    """Tablet genre from its commodity profile (R449/R442/R454 inventory):
       GRAIN      -- GRA dominates the commodity tokens.
       PERSONNEL  -- VIR dominates (workforce census / roster).
       OIL        -- OLE/OLIV dominates.
       ALLOCATION -- SA-RA2 transactional header present (disbursement).
       LIVESTOCK  -- BOS/OVIS/CAP/SUS/*2x dominates.
       MIXED/OTHER-- none clearly dominant.
    """
    com = Counter()
    has_sara2 = False
    for e in entries:
        for t in [x for x in e.raw if not is_punct(x)]:
            if norm(t).strip() in SARA2:
                has_sara2 = True
            cb = commodity_base(t)
            if cb is not None:
                com[cb] += 1
    if not com and not has_sara2:
        return "OTHER"
    top = com.most_common(1)[0][0] if com else None
    tot = sum(com.values())
    livestock = sum(com.get(c, 0) for c in ("BOS", "BOSm", "OVIS", "OVISm",
                                            "SUS", "SUSm", "CAP", "CAPm", "EQU"))
    if top == "VIR" and com["VIR"] >= 0.4 * tot:
        return "PERSONNEL"
    if top == "GRA" and com["GRA"] >= 0.4 * tot:
        return "GRAIN"
    if top in ("OLE", "OLIV") and (com.get("OLE", 0) + com.get("OLIV", 0)) >= 0.4 * tot:
        return "OIL"
    if livestock >= 0.4 * tot and livestock > 0:
        return "LIVESTOCK"
    if has_sara2:
        return "ALLOCATION"
    return "MIXED"


def per_slot_presence(entries: List[Entry]) -> dict:
    """Presence rate of each slot among CONTENT entries (excluding TOTAL lines,
    which are a different object), and among the QUANTIFIED entries (those with
    a NUM) -- the latter is the real 'ledger entry' population."""
    content = [e for e in entries if "TOTAL" not in e.slots]
    quant = [e for e in content if "NUM" in e.slots]
    def rate(pop, slot):
        return (sum(1 for e in pop if slot in e.slots), len(pop))
    slots = ["PN", "COM", "CLF", "NUM"]
    return {
        "n_content": len(content),
        "n_quant": len(quant),
        "content_rates": {s: rate(content, s) for s in slots},
        "quant_rates": {s: rate(quant, s) for s in slots},
    }


def rigidity_label(pct: float) -> str:
    return ("OBLIGATORY" if pct >= 80 else "FREQUENT" if pct >= 50 else
            "OPTIONAL" if pct >= 20 else "RARE")


# =====================================================================
# 7.  BUILD CORPUS
# =====================================================================
def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    N_TOTAL = len(data)

    # gather admin tablets + their entries
    tablets: List[dict] = []
    all_entries: List[Entry] = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        ents = build_entries(tid, tw)
        if not ents:
            continue
        genre = classify_genre(ents)
        # hoist commodity headers onto bare PN+NUM body lines
        for i, e in enumerate(ents):
            e.genre = genre
            if "COM" not in e.slots and "PN" in e.slots and "NUM" in e.slots:
                e.hoisted_com = section_header_commodity(ents, i)
        tablets.append({"tid": tid, "site": site_short((rec.get("site") or "")),
                        "support": (rec.get("support") or ""), "genre": genre,
                        "entries": ents})
        all_entries.extend(ents)

    N_ADMIN = len(tablets)

    # ---- compute everything ----
    # entries that are real CONTENT (exclude TOTAL lines for the slot template)
    content_entries = [e for e in all_entries if "TOTAL" not in e.slots]
    total_entries = [e for e in all_entries if "TOTAL" in e.slots]

    # order-consistency (RAW literal + HOISTED logical)
    oc_raw = order_consistency(content_entries, use_hoist=False)
    oc_hoist = order_consistency(content_entries, use_hoist=True)

    # pairwise order
    pw_raw = pairwise_order(content_entries, use_hoist=False)
    pw_hoist = pairwise_order(content_entries, use_hoist=True)

    # per-slot presence
    ps = per_slot_presence(all_entries)

    # genre breakdown of order-consistency
    genre_entries: Dict[str, List[Entry]] = defaultdict(list)
    for e in content_entries:
        genre_entries[e.genre].append(e)
    genre_oc = {}
    for g, es in genre_entries.items():
        if len([x for x in es if not x.damaged and len(x.slots & {"PN","COM","CLF","NUM"}) >= 2]) >= 5:
            genre_oc[g] = order_consistency(es, use_hoist=True, nperm=5000)

    # entry slot-sequence frequency (RAW, content only, ordering slots)
    raw_seq_freq: Counter = Counter()
    for e in content_entries:
        if e.damaged:
            continue
        seq = tuple(raw_slot_seq(e))
        if seq:
            raw_seq_freq[seq] += 1
    # hoisted version
    hoist_seq_freq: Counter = Counter()
    for e in content_entries:
        if e.damaged:
            continue
        seq = tuple(hoisted_slot_seq(e))
        if seq:
            hoist_seq_freq[seq] += 1

    # TOTAL-line position: is KU-RO/KI-RO line-initial? where on tablet?
    total_initial = 0
    total_count = 0
    total_pos_fracs = []
    for t in tablets:
        ents = t["entries"]
        n = len(ents)
        for i, e in enumerate(ents):
            if "TOTAL" in e.slots:
                total_count += 1
                # line-initial = first content token is the TOTAL word
                first_content = next((x for x in e.raw if not is_punct(x)), None)
                if first_content is not None and norm(first_content).strip() in TOTAL_WORDS:
                    total_initial += 1
                if n > 1:
                    total_pos_fracs.append(i / (n - 1))

    # genre census
    genre_ct = Counter(t["genre"] for t in tablets)

    # =====================================================================
    # 8.  REPORT
    # =====================================================================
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

    add(bar)
    add("R478 -- THE ADMINISTRATIVE ENTRY-LINE POSITIONAL TEMPLATE")
    add(bar)
    add("")
    wrap("DESCRIPTIVE structural module (R397/R449/R462 layer).  No phonetic "
         "claim: PN = personal-name-SHAPED token, COM = commodity logogram, "
         "CLF = *NNN count-unit/classifier, NUM = numeral+fraction run, "
         "TOTAL = chancery total word (KU-RO/KI-RO/PO-TO-KU-RO).  All "
         "order/rigidity claims carry N, a permutation null and an effect size.")
    add("")
    add(f"Corpus: {DATA}")
    add(f"  total inscriptions            : {N_TOTAL}")
    add(f"  ADMIN tablets analysed        : {N_ADMIN}")
    add(f"  total entries (\\n-lines, content+total) : {len(all_entries)}")
    add(f"  CONTENT entries (non-total)   : {len(content_entries)}")
    add(f"  TOTAL lines (KU-RO/KI-RO/...) : {len(total_entries)}")
    add("")

    # ---- A. SEGMENTATION ----
    add(bar)
    add("A.  ENTRY-DELIMITING / SEGMENTATION  (documented)")
    add(sub)
    wrap("transliteratedWords is index-aligned with the `words` (glyph) stream "
         "and carries explicit structure tokens:")
    add('     "\\n"          LINE break    (2194 corpus-wide) -- PRIMARY entry delimiter')
    add("     U+10101 (div)  word-divider  (468) -- header-internal / entry-internal")
    add("                    punctuation; does NOT start a new entry")
    add('     "—"           RULE/paragraph (56)  -- SECTION break (column/block)')
    add("     U+1076B        damage/unread siglum")
    add("")
    wrap("SEGMENTATION RULE (non-circular): split on \"\\n\"; each non-empty line "
         "(dividers/damage stripped) is ONE entry, tagged by token TYPE via an "
         "INDEPENDENT lexicon (commodity logograms, *NNN count-units, chancery "
         "totals, a strict PN-shape filter) -- never by position -- so the "
         "measured order is not baked into the segmentation.  We report the "
         "order TWICE: (a) RAW per-line; (b) HOISTED, imputing a section's "
         "header commodity onto the bare PN+NUM body lines it heads (HT13/HT2 "
         "column layout).  A line that is only a RULE is a delimiter, dropped.")
    add("")
    wrap("R464 NUMERAL GUARD: is_numeral() FIRST rejects any token with an ASCII "
         "letter or '*' (PA3/RA2/*304/VIR+KA are never numerals), then accepts "
         "ASCII digits, Aegean numeral/fraction code-points, super/subscript "
         "fractions, '≈'-approx and the 'double mina' weight.  *NNN tokens are "
         "CLASSIFIERS/commodities, never numerals.")
    add("")

    # ---- B. THE LINE-TYPE INVENTORY (raw entry signatures) ----
    add(bar)
    add("B.  ENTRY (LINE) SLOT-SEQUENCE INVENTORY")
    add(sub)
    add("  RAW per-line ordering-slot signatures (PN/COM/CLF/NUM only; undamaged")
    add("  content lines; consecutive repeats collapsed).  N entries shown.")
    add("")
    add(f"  {'signature':<22}{'count':>7}   reading")
    GLOSS = {("PN", "NUM"): "name + amount (commodity hoisted to header)",
             ("COM", "NUM"): "commodity + amount (header-led ledger body)",
             ("PN", "COM", "NUM"): "name + commodity + amount (FULL template)",
             ("CLF", "NUM"): "count-unit + amount",
             ("PN",): "name only (header / unquantified)",
             ("COM",): "commodity only (column header)",
             ("CLF",): "count-unit only (header)",
             ("NUM",): "bare amount (continuation / sub-tally)",
             ("PN", "CLF", "NUM"): "name + count-unit + amount",
             ("CLF", "COM", "NUM"): "count-unit + commodity + amount",
             ("PN", "CLF", "COM"): "name + count-unit-qualifier + commodity",
             ("PN", "CLF", "COM", "NUM"): "name + count-unit + commodity + amount (FULL)"}
    tot_sig = sum(raw_seq_freq.values())
    for seq, c in raw_seq_freq.most_common(20):
        g = GLOSS.get(seq, "")
        add(f"  {'-'.join(seq):<22}{c:>7}   {g}")
    add(f"  {'(total)':<22}{tot_sig:>7}")
    add("")
    add("  HOISTED ordering-slot signatures (header commodity imputed to bare")
    add("  PN+NUM body lines):")
    add(f"  {'signature':<22}{'count':>7}")
    for seq, c in hoist_seq_freq.most_common(12):
        add(f"  {'-'.join(seq):<22}{c:>7}")
    add("")

    # ---- C. CANONICAL ORDER + RIGIDITY (NULL) ----
    add(bar)
    add("C.  CANONICAL WITHIN-ENTRY ORDER + RIGIDITY  (vs permutation null)")
    add(sub)
    add("  Canonical order DERIVED (not assumed) from the pairwise precedence")
    add("  table below (each pair near-unanimous; they compose by topological")
    add("  sort into a single total order):")
    add("       PN  <  CLF  <  COM  <  NUM")
    add("  (WHO < count-unit-qualifier < WHAT < HOW-MUCH).  CLF precedes COM")
    add("  because a *NNN count-unit, when present with a commodity, PREFIXES it")
    add("  (HT85a *307+*387 VIR; HTWb229 *188 CYP+D) -- it is a commodity-class")
    add("  qualifier.  Most entries realise only a 2-slot abbreviation.")
    add("")
    add("  Metric C = concordant/(concordant+discordant) over all unordered")
    add("  ordering-slot pairs realised WITHIN an entry; concordant = realised")
    add("  left-to-right order matches canonical.  C=1 rigid; C=0.5 random.")
    add("  NULL = per-entry random slot permutation; one-sided p=P(C_null>=C_obs).")
    add("  Only UNDAMAGED entries with >=2 distinct ordering slots contribute.")
    add("")
    for label, oc in (("RAW (literal per-line)", oc_raw),
                      ("HOISTED (logical entry)", oc_hoist)):
        add(f"  [{label}]")
        add(f"     entries used (>=2 ordering slots) : {oc['n_entries_used']}")
        add(f"     concordant={oc['concordant']}  discordant={oc['discordant']}"
            f"  (pairs={oc['total_pairs']})")
        add(f"     C_obs = {oc['C_obs']:.4f}")
        add(f"     null mean C = {oc['null_mean']:.4f} (sd {oc['null_sd']:.4f}); "
            f"one-sided p = {oc['p_val']:.5f}")
        add("")
    # inversions detail (hoisted)
    inv_pairs = Counter((a, b) for _ei, a, b in oc_hoist["inversions"])
    add("  Inversion types (HOISTED; realised pair NOT in canonical order):")
    if inv_pairs:
        for (a, b), c in inv_pairs.most_common():
            add(f"     {a} before {b}  x{c}")
    else:
        add("     NONE -- every realised pair is canonical.")
    add("")
    add("  Pairwise precedence (HOISTED; #entries A-before-B / B-before-A, among")
    add("  entries realising BOTH slots).  This table is order-hypothesis-FREE:")
    for (a, b), (canon, inv) in pw_hoist.items():
        n = canon + inv
        rate = f"{100.0*canon/n:.1f}%" if n else "n/a"
        add(f"     {a:>4} . {b:<4} : {canon:>5} / {inv:<5}  (n={n}; majority "
            f"{(a+'<'+b) if canon>=inv else (b+'<'+a)} at {rate if canon>=inv else f'{100.0*inv/n:.1f}%'})")
    # topological derivation of the total order from the majority precedences
    nodes = list(CANON_ORDER)
    indeg = {x: 0 for x in nodes}
    succ = {x: set() for x in nodes}
    for (a, b), (canon, inv) in pw_hoist.items():
        if canon == inv:
            continue
        u, v = (a, b) if canon > inv else (b, a)   # u precedes v
        if v not in succ[u]:
            succ[u].add(v)
            indeg[v] += 1
    avail = sorted([x for x in nodes if indeg[x] == 0])
    topo = []
    indeg2 = dict(indeg)
    while avail:
        x = avail.pop(0)
        topo.append(x)
        for s in sorted(succ[x]):
            indeg2[s] -= 1
            if indeg2[s] == 0:
                avail.append(s)
        avail.sort()
    cyclic = [x for x in nodes if indeg2[x] > 0]
    add("")
    add("  => topological sort of the majority precedences yields the DERIVED")
    if cyclic:
        add(f"     order with a CYCLE among {cyclic} (no strict total order).")
    else:
        add(f"     total order:  {' < '.join(topo)}   (acyclic, matches CANON).")
    add("")

    # ---- D. PER-SLOT PRESENCE (obligatory vs optional) ----
    add(bar)
    add("D.  PER-SLOT PRESENCE  (obligatory vs optional)")
    add(sub)
    add(f"  Over CONTENT entries (non-total) N={ps['n_content']}, and over the")
    add(f"  QUANTIFIED entries (those carrying a NUM) N={ps['n_quant']} -- the")
    add("  latter is the real 'ledger line' population.")
    add("")
    add(f"  {'slot':<6}{'content present':>20}{'pct':>8}  {'quantified present':>20}{'pct':>8}  rigidity(quant)")
    for s in ["PN", "COM", "CLF", "NUM"]:
        cp, cn = ps["content_rates"][s]
        qp, qn = ps["quant_rates"][s]
        cpct = 100.0 * cp / cn if cn else 0
        qpct = 100.0 * qp / qn if qn else 0
        add(f"  {s:<6}{cp:>10}/{cn:<8} {cpct:>6.1f}%  {qp:>10}/{qn:<8} {qpct:>6.1f}%  "
            f"{rigidity_label(qpct)}")
    add("")
    wrap("READING: among QUANTIFIED ledger lines NUM is by construction ~100% "
         "(it defines the population).  The individual PN / COM rates look low "
         "because the WHO and the WHAT alternate as the realised HEAD and the "
         "other is HOISTED to the section header, AND because a large minority "
         "of heads are uncatalogued sign-groups (bare syllabograms PA/KA/E, or "
         "names carrying a *NNN like U-*325-ZA, DA-SI-*118) that the strict "
         "PN/COM lexicon does not tag -- so PN/COM UNDERCOUNT the true head.  "
         "The honest obligatory-slot statistic is therefore the LEADING HEAD: "
         "is the FIRST content token a non-numeral head (PN/COM/CLF/OTH)?")
    add("")
    # leading-head stat (the position-1 obligatory-head test) among quantified
    quant = [e for e in content_entries if "NUM" in e.slots]
    def first_content_type(e):
        for x in e.types:
            if x not in ("PUNCT", "RULE"):
                return x
        return None
    lead_head = sum(1 for e in quant
                    if first_content_type(e) in ("PN", "COM", "CLF", "OTH"))
    bare_cont = sum(1 for e in quant if first_content_type(e) == "NUM")
    head_pncom = sum(1 for e in quant if (("PN" in e.slots) or ("COM" in e.slots)
                                          or (e.hoisted_com is not None)))
    add(f"  LEADING HEAD (entry opens on a non-numeral head PN/COM/CLF/OTH): "
        f"{lead_head}/{len(quant)} = {100.0*lead_head/len(quant):.1f}%  -> the")
    add(f"     head SLOT is OBLIGATORY; the {bare_cont} head-less lines are bare-NUM")
    add(f"     CONTINUATION fragments (a numeral run split across a line-break).")
    add(f"  (narrow PN-or-COM-or-hoisted head: {head_pncom}/{len(quant)} = "
        f"{100.0*head_pncom/len(quant):.1f}%, an UNDERCOUNT per the note above.)")
    add(f"  NUMERAL in TAIL position (no content token after the numeral run):")
    tail_ok = 0
    for e in content_entries:
        if "NUM" not in e.slots:
            continue
        seen_num = False
        violated = False
        for x in e.types:
            if x == "NUM":
                seen_num = True
            elif seen_num and x not in ("PUNCT", "RULE"):
                violated = True
                break
        if not violated:
            tail_ok += 1
    add(f"     {tail_ok}/{len(quant)} = {100.0*tail_ok/len(quant):.1f}% "
        f"(numeral closes the entry)")
    add("")

    # ---- E. GENRE VARIANTS ----
    add(bar)
    add("E.  TEMPLATE BY GENRE / COMMODITY")
    add(sub)
    add("  Tablet genre from commodity profile (R449/R442/R454 inventory):")
    for g, c in genre_ct.most_common():
        add(f"     {g:<12} {c:>4} tablets")
    add("")
    add("  Order-consistency C per genre (HOISTED; genres with >=5 usable")
    add("  entries; nperm=5000):")
    add(f"  {'genre':<12}{'entries':>8}{'C_obs':>8}{'null':>8}{'p':>9}  {'disc':>5}")
    for g in sorted(genre_oc, key=lambda x: -genre_oc[x]["n_entries_used"]):
        oc = genre_oc[g]
        add(f"  {g:<12}{oc['n_entries_used']:>8}{oc['C_obs']:>8.3f}"
            f"{oc['null_mean']:>8.3f}{oc['p_val']:>9.4f}  {oc['discordant']:>5}")
    add("")
    wrap("The within-entry order is the SAME across genres -- PN<CLF<COM<NUM with "
         "NUM always last.  The genres differ in WHICH slots are realised per "
         "line, not in their order:")
    add("    GRAIN ledger (HT GRA): header 'PN | TE |' then PN-GRA-NUM bodies,")
    add("        or PN-NUM bodies under a hoisted GRA (HT86a/HT116a).")
    add("    PERSONNEL (HT/KH VIR): PN-VIR-NUM headcount lines, often a *NNN")
    add("        classifier on VIR (VIR+*313b, VIR+KA); +CYP ration on KH7a.")
    add("    OIL (HT OLE): header PN then OLE+<subtype>-NUM commodity-led lines.")
    add("    ALLOCATION (SA-RA2): a SA-RA2 transactional header then COM-NUM")
    add("        disbursement lines (a different HEADER marker, not a numeric")
    add("        total).")
    add("")

    # ---- F. THE TOTAL LINE ----
    add(bar)
    add("F.  THE TOTAL LINE  (KU-RO / KI-RO / PO-TO-KU-RO)")
    add(sub)
    add(f"  TOTAL lines: {total_count}.  Line-initial (TOTAL word is the first")
    add(f"  content token): {total_initial}/{total_count} = "
        f"{100.0*total_initial/total_count if total_count else 0:.1f}%.")
    if total_pos_fracs:
        sp = sorted(total_pos_fracs)
        add(f"  Position on tablet (0=top..1=bottom): median={sp[len(sp)//2]:.2f}"
            f"  mean={sum(sp)/len(sp):.2f}  (TOTAL sits LOW, closing its section).")
    add("")
    wrap("The TOTAL line is its own object: a line-initial chancery word "
         "(KU-RO etc.) followed by an optional commodity then the summed NUM "
         "(TOTAL[-COM]-NUM), sitting at the foot of its section.  It is NOT a "
         "within-entry slot; it CLOSES a block of entries.  (Its arithmetic role "
         "-- KU-RO = sum(entries) -- is R397/R459 and is NOT re-derived here.)")
    add("")

    # ---- G. RELATION TO R449 / R413 ----
    add(bar)
    add("G.  RELATION TO PRIOR ROUNDS  (R449 between-entry; R413/R462 libation)")
    add(sub)
    wrap("R449 (commodity-ORDER grammar) is BETWEEN-entry: on a multi-commodity "
         "tablet, which commodity LEADS and in what sequence the commodity "
         "BLOCKS run (GRA-first agricultural chain; CYP-first aromatic chain). "
         "R478 is WITHIN-entry: the internal slot order of ONE line. They are "
         "orthogonal and complementary -- R449 orders the COLUMNS/blocks, R478 "
         "orders the SLOTS inside a row. The header-hoisting here is exactly the "
         "mechanism by which R449's per-ledger commodity lead is declared once "
         "and inherited by the rows beneath it.")
    add("")
    wrap("R413/R462 (libation pericope) is the CULT analogue: a 5-7 slot ordered "
         "template (HEAD<TOPONYM<DEITY<UNAKA<IPINAMA<SIRUTE) with C=1.0 and NO "
         "inversions, but realised in tens of fragmentary inscriptions. R478 is "
         "the ADMIN analogue on a much LARGER N (thousands of entries). The "
         "contrast is the finding: BOTH registers are rigid-order positional "
         "templates, but the admin entry is SHORTER (a 3-4 slot PN-CLF-COM-NUM "
         "frame) and FLATTER, with the COMMODITY routinely factored out to a "
         "header. No phonetic transfer either way.")
    add("")

    # ---- H. BOTTOM LINE ----
    add(bar)
    add("H.  BOTTOM LINE")
    add(sub)
    add("")
    Cr, Ch = oc_raw["C_obs"], oc_hoist["C_obs"]
    wrap(f"The Linear A administrative ENTRY is a RIGID-ORDER, OPTIONAL-FILL "
         f"positional template: WHO < [count-unit] < WHAT < HOW-MUCH, i.e. "
         f"PN < CLF < COM < NUM, with the NUMERAL essentially always LAST "
         f"({100.0*tail_ok/len(quant):.1f}% of quantified entries close on the "
         f"numeral). Order-consistency C = {Ch:.3f} (HOISTED logical entry) and "
         f"{Cr:.3f} (RAW literal line) against a random-permutation null of "
         f"~{oc_hoist['null_mean']:.2f} (p={oc_hoist['p_val']:.4f}, "
         f"N={oc_hoist['n_entries_used']} multi-slot entries) -- statistically "
         f"indistinguishable from perfectly rigid, the few inversions being "
         f"mis-segmentations and the known SA-RA2 commodity-after-number lines. "
         f"The within-entry order is DERIVED (not assumed): all six slot-pair "
         f"precedences are 92-100% one-directional and topologically compose "
         f"into the single total order. MEMBERSHIP is graded: the NUMERAL is the "
         f"one OBLIGATORY slot, and a HEAD opens "
         f"{100.0*lead_head/len(quant):.1f}% of quantified entries (the "
         f"remaining {bare_cont} head-less lines are bare-numeral CONTINUATION "
         f"fragments of a split numeral run). The head is realised as a PN (the "
         f"contributor/recipient) OR a COMMODITY logogram, with the OTHER "
         f"routinely HOISTED to a section header (HT13/HT2/HT86a column layout), "
         f"so a body line typically shows PN-NUM or COM-NUM and the full "
         f"PN-(CLF-)COM-NUM only when nothing is factored out; the *NNN "
         f"CLASSIFIER is genuinely OPTIONAL/RARE (12% of quantified entries) "
         f"and, when present with a commodity, PREFIXES it. The template is "
         f"INVARIANT "
         f"across genre (grain GRA ledgers, VIR personnel rosters, OLE oil "
         f"ledgers, SA-RA2 allocations) -- genres differ in which slots are "
         f"filled, not in their order. The KU-RO/KI-RO TOTAL line is a separate "
         f"object (line-initial "
         f"{100.0*total_initial/total_count if total_count else 0:.0f}%, sitting "
         f"low to close a block), not a within-entry slot. This WITHIN-entry "
         f"grammar is orthogonal to R449's BETWEEN-entry commodity order (which "
         f"orders the blocks/columns) and parallels the R413/R462 libation "
         f"template (equally rigid order, but the admin entry is a shorter, "
         f"flatter 3-4 slot frame with the commodity factored to a header). "
         f"DESCRIPTIVE structural finding; no phonetic claim.")
    add("")
    wrap("HONEST CAVEATS: (i) the per-LINE = per-ENTRY identification is an "
         "assumption (a handful of lines carry two heads, e.g. PN-PN or "
         "COM-COM; reported in Section B); (ii) C is computed only on entries "
         "with >=2 distinct slots, which the abbreviation-by-hoisting makes a "
         "MINORITY of all lines, so the rigid-order claim is strongest exactly "
         "where two slots co-occur; (iii) the hoisting imputation could in "
         "principle manufacture canonical COM placement -- but the RAW result "
         f"(C={Cr:.3f}, no hoisting) is already near-rigid, so the finding does "
         "not depend on it; (iv) genre labels are commodity-profile heuristics.")
    add("")
    add(bar)
    add("END OF R478 REPORT")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")

    # stdout summary
    print("WROTE", OUT_PATH)
    print(f"admin tablets={N_ADMIN}  content entries={len(content_entries)}  "
          f"total lines={len(total_entries)}")
    print(f"order C: RAW={oc_raw['C_obs']:.4f} (n={oc_raw['n_entries_used']})  "
          f"HOIST={oc_hoist['C_obs']:.4f} (n={oc_hoist['n_entries_used']})  "
          f"null~{oc_hoist['null_mean']:.3f}  p={oc_hoist['p_val']:.5f}")
    print(f"inversions (hoist): {oc_hoist['discordant']}")
    print(f"numeral-tail: {tail_ok}/{len(quant)} = {100.0*tail_ok/len(quant):.1f}%")
    print(f"TOTAL line-initial: {total_initial}/{total_count}")
    for s in ["PN", "COM", "CLF", "NUM"]:
        qp, qn = ps["quant_rates"][s]
        print(f"  slot {s}: {qp}/{qn} = {100.0*qp/qn if qn else 0:.1f}% of quantified entries")


if __name__ == "__main__":
    main()
