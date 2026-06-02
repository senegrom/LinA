"""Probe: scan corpus for the named-ration signature and inspect HT/KH ration tablets.

Signature heuristic (line-based): within an inscription, find LINES where a
PN-like token is followed (same line OR adjacent line) by a commodity logogram
(+/- VIR) and a numeral. Count such lines per tablet; flag tablets with >=2
named-recipient lines.
"""
import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS",
}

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


# Count, per tablet, how many PN tokens are followed (within next 4 non-WS
# tokens, allowing newlines) by a commodity+numeral.
results = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    # strip pure damage/empty but KEEP \n as line marker
    seq = [t for t in tw if t and t != DAMAGE]
    named_lines = []
    for i, tok in enumerate(seq):
        if not is_pn_like(tok):
            continue
        # look ahead up to 6 tokens for a commodity then a numeral
        window = []
        for k in range(i + 1, min(i + 8, len(seq))):
            window.append(seq[k])
        # find first commodity and whether a numeral is near it
        comm = None
        has_num = False
        for w in window:
            cb = commodity_base(w)
            if cb and comm is None:
                comm = cb
            if is_numeral(norm_sub(w)):
                has_num = True
        if comm and has_num:
            named_lines.append((tok, comm))
    if len(named_lines) >= 2:
        site = (rec.get("site") or "").strip()
        results.append((tid, SITE_SHORT.get(site, site[:4]), rec.get("scribe") or "",
                        rec.get("support") or "", named_lines))

results.sort(key=lambda r: (-len(r[4]), r[0]))
print(f"Tablets with >=2 PN+commodity+numeral lines: {len(results)}")
print()
by_site = collections.Counter(r[1] for r in results)
print("By site:", dict(by_site))
print()
for tid, site, scribe, support, lines in results[:40]:
    print(f"{tid:10s} @{site:4s} [{scribe:14s}] {support:10s} n_named={len(lines)}")
    for pn, comm in lines:
        print(f"      {pn:18s} -> {comm}")
