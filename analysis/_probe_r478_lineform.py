"""Probe 2: across HT/admin tablets, classify each \n-delimited LINE by the
sequence of token-types it contains (PN / COMMODITY / NUMERAL / CLASSIFIER /
TOTAL / DIVIDER / OTHER) to learn (a) whether a line == an entry and (b) the
within-line slot order. Throwaway."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
DAMAGE = "\U0001076b"
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

CHANCERY = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RA₂", "KU-RO-TU",
            "TO-SO", "PO-TO-KU-RO"}
COMMODITY_HEADS = ("GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL",
                   "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE",
                   "LANA", "AROM", "CROC", "FAR", "NI", "FIG", "TI+A", "TI",
                   "KI", "GRA+K", "GRA+B")
COUNT_UNITS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311",
               "*86", "*318", "*324", "*334", "*313"}
AB = {"A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
      "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
      "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
      "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
      "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
      "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU"}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


def is_numeral(s):
    s = (s or "").strip()
    if not s:
        return False
    # GUARD: a token with an ASCII letter or '*' is a sign-name, never a numeral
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
    if "mina" in s:  # 'double mina' weight token
        return True
    return False


def commodity_of(tok):
    t = norm(tok).strip()
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_HEADS or t in COMMODITY_HEADS:
        return base if base in COMMODITY_HEADS else t
    if t.startswith("*"):
        # *NNN that is a count-unit?
        head = t.split("+")[0].split("-")[0]
        if head in COUNT_UNITS:
            return None  # treat as classifier, handled separately
        return head
    return None


def classifier_of(tok):
    t = norm(tok).strip()
    head = t.split("+")[0].split("-")[0]
    if head in COUNT_UNITS:
        return head
    return None


def is_pn(tok):
    t = norm(tok).strip()
    if t in CHANCERY or "+" in t:
        return False
    if commodity_of(tok) or classifier_of(tok):
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB for u in units)


def tok_type(tok):
    t = norm(tok).strip()
    if t in (WORDDIV, WORDDIV2) or tok in ("\n", ""):
        return "DIV"
    if t == "—":
        return "RULE"
    if DAMAGE in t and len(t.replace(DAMAGE, "")) == 0:
        return "DMG"
    if t in CHANCERY:
        return "TOTAL"
    if is_numeral(t):
        return "NUM"
    if classifier_of(tok):
        return "CLF"
    if commodity_of(tok):
        return "COM"
    if is_pn(tok):
        return "PN"
    return "OTH"


ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")


def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()
            or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            lines.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


# Classify line-type-signatures across admin tablets.
sig_counter = Counter()
n_lines = 0
n_admin = 0
examples = {}
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec):
        continue
    n_admin += 1
    tw = rec.get("transliteratedWords") or []
    for ln in split_lines(tw):
        types = [tok_type(t) for t in ln]
        # collapse DIV / DMG out for the SIGNATURE (they're punctuation)
        core = [x for x in types if x not in ("DIV", "DMG")]
        if not core:
            continue
        n_lines += 1
        sig = "-".join(core)
        sig_counter[sig] += 1
        if sig not in examples:
            examples[sig] = (tid, " ".join(norm(t) for t in ln if t not in ("\n",)))

print(f"admin tablets: {n_admin}   non-empty lines: {n_lines}")
print()
print("Top 40 line-type SIGNATURES (token-type sequence per line, DIV/DMG removed):")
for sig, c in sig_counter.most_common(40):
    tid, ex = examples[sig]
    print(f"  {c:5d}  {sig:<28} e.g. {tid}: {ex[:50]}")
