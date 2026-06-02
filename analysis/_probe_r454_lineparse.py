"""Probe: parse candidate tablets into LOGICAL ENTRIES and classify entry types.

An ENTRY = a PN/logogram head + its attached numerals (the R447 parse_roster
logic). For each candidate tablet, print the entry list so we can see whether
PN heads DIRECTLY carry a ration (named-ration) or whether commodities are
the heads with PNs as section labels (census/commodity-list).
"""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU"}
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "HIDE", "TELA", "TEL", "*164", "LANA",
    "*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm", "BOSf",
    "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU", "VIR",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311",
}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s):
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


def is_pn_like(tok):
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY:
        return False
    if "+" in t:
        return False
    units = t.split("-")
    return all(u in AB_SYLL for u in units) and len(units) >= 2


def commodity_base(tok):
    t = norm_sub(tok).strip()
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS:
        return base
    if t in COMMODITY_LOGOS:
        return t
    return None


def raw_seq(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


def classify_tok(tok):
    if tok in WS or tok == DAMAGE:
        return "WS"
    nt = norm_sub(tok)
    if is_numeral(nt):
        return "NUM"
    if nt in CHANCERY or nt.startswith("KU-RO") or nt.startswith("KI-RO"):
        return "CHANCERY"
    cb = commodity_base(tok)
    if cb:
        return f"COMM:{cb}"
    if is_pn_like(tok):
        return "PN"
    return "OTHER"


def parse_entries(rec):
    """Entry = head token + following numerals (skip WS). Returns list of
    (head, [nums], head_class)."""
    seq = raw_seq(rec)
    nseq = [norm_sub(t) for t in seq]
    entries = []
    i = 0
    while i < len(nseq):
        t = nseq[i]
        if t in WS or t == DAMAGE:
            i += 1
            continue
        if is_numeral(t):
            if entries:
                entries[-1][1].append(seq[i])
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
        entries.append([seq[i], nums, classify_tok(seq[i])])
        i = k
    return entries


CANDIDATES = ["KH7a", "KH5", "KH6", "HT86a", "HT116a", "HT96a", "HT128a",
              "HT93a", "HT9a", "HT9b", "ZA11a", "TY3a", "PE1", "HT25b",
              "HT88", "HT35", "HT102", "HT115b"]

for tid in CANDIDATES:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        print(f"{tid}: NOT FOUND\n")
        continue
    entries = parse_entries(rec)
    print("=" * 72)
    print(f"{tid}  scribe={rec.get('scribe')!r} support={rec.get('support')!r}")
    # count entries whose head is a PN AND carries a numeral directly
    pn_with_num = sum(1 for h, n, c in entries if c == "PN" and n)
    pn_no_num = sum(1 for h, n, c in entries if c == "PN" and not n)
    comm_with_num = sum(1 for h, n, c in entries if c.startswith("COMM") and n)
    print(f"   PN-heads-with-numeral={pn_with_num}  PN-heads-no-numeral={pn_no_num}"
          f"  COMM-heads-with-numeral={comm_with_num}")
    for h, n, c in entries:
        mark = ""
        if c == "PN":
            mark = "  <-- PN"
        elif c.startswith("COMM"):
            mark = f"  <-- {c}"
        elif c == "CHANCERY":
            mark = "  <-- TOTAL"
        print(f"      {h:28s} {' '.join(n):10s} [{c}]{mark}")
    print()
