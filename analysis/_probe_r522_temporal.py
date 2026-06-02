"""Probe for R522: scout the corpus for any temporal/calendar apparatus.

Goals of this probe (NOT the final test):
  1. Reconfirm field access + record count.
  2. Build a frequency-ranked list of DOCUMENT-INITIAL tokens (first non-empty,
     non-divider transliteratedWords entry per record) -- the date-like slot.
  3. Subtract the known operators / commodity logograms / numerals / separators
     and see what RESIDUAL header tokens recur as openers.
  4. Look for any token whose SHAPE or distribution might pattern like a
     month-name list: a small closed set of related tokens each heading
     different documents, optionally co-occurring with a low ordinal.
  5. Quick check for LinB me-no ('month') shape and ordinal-like patterns.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

# ---- separators / damage ----
DIVIDER = "\U00010101"          # 𐄁 word-divider
RULE = "—"
DAMAGE = "\U0001076b"
WS_SEP = {"", "\n", DIVIDER, RULE, "–", "·", "・", "[", "]", "?", ":", "|",
          "\U00010100", "\U00010102", DAMAGE}

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


COMMODITY_LOGOS = {
    "GRA", "NI", "FIC", "OLE", "OLIV", "CYP", "VIN", "VINa", "FAR", "AROM",
    "VIR", "MUL", "TELA", "TEL", "LANA", "HIDE", "BOS", "BOSm", "BOSf", "OVIS",
    "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS", "SUSm", "SUSf", "EQU",
    "GAL", "AES", "AUR", "VS", "REC", "VAS", "FIG", "LABRYS", "*301", "*304",
    "*305", "*306", "*307", "*308", "*309", "*311",
}
SECURE_OPERATORS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "SA-RA2"}


def looks_logogram(tok: str) -> bool:
    t = tok.strip()
    if "*" in t or "+" in t:
        return True
    if norm_sub(t) in COMMODITY_LOGOS:
        return True
    base = norm_sub(t).split("-")[0].split("+")[0]
    if base in COMMODITY_LOGOS:
        return True
    return False


# ---- harvest ----
n_records = 0
opener_counter = collections.Counter()
opener_docs = collections.defaultdict(set)
tok_counter = collections.Counter()
tok_docs = collections.defaultdict(set)

for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    n_records += 1
    tw = [str(t).strip() for t in (v.get("transliteratedWords") or [])]
    # full token census
    for t in tw:
        if not t:
            continue
        tok_counter[t] += 1
        tok_docs[t].add(tid)
    # document-initial token (first non-separator, non-damage)
    for t in tw:
        if t and t not in WS_SEP:
            opener_counter[t] += 1
            opener_docs[t].add(tid)
            break

print("records:", n_records)
print("distinct tokens:", len(tok_counter))
print("records with an opener:", sum(opener_counter.values()))
print()

print("=== TOP 40 DOCUMENT-INITIAL TOKENS (all kinds) ===")
for t, c in opener_counter.most_common(40):
    print("  %-22s opens=%-4d totalocc=%-4d totaldocs=%-4d"
          % (repr(t), c, tok_counter[t], len(tok_docs[t])))
print()

print("=== TOP 40 OPENERS that are NOT numeral / logogram / known-operator ===")
shown = 0
for t, c in opener_counter.most_common():
    if t in SECURE_OPERATORS or is_numeral(t) or looks_logogram(t):
        continue
    print("  %-22s opens=%-4d totalocc=%-4d totaldocs=%-4d  open_share=%.2f"
          % (repr(t), c, tok_counter[t], len(tok_docs[t]),
             c / max(1, tok_counter[t])))
    shown += 1
    if shown >= 40:
        break
print()

# ---- LinB me-no ('month') shape + month-name shapes ----
print("=== tokens containing 'ME-NO' / 'ME-NA' substring (LinB 'month' shape) ===")
for t in sorted(tok_counter):
    nt = norm_sub(t).upper()
    if "ME-NO" in nt or "ME-NA" in nt:
        print("  %-22s occ=%-3d docs=%-3d" % (repr(t), tok_counter[t], len(tok_docs[t])))
print()

# ---- opener token followed immediately by a low ordinal-ish numeral ----
print("=== openers immediately followed by a numeral (date-like 'X <n>' header) ===")
hdr_num = collections.Counter()
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    tw = [str(t).strip() for t in (v.get("transliteratedWords") or [])]
    seq = [t for t in tw if t and t not in WS_SEP]
    if len(seq) >= 2 and not is_numeral(seq[0]) and is_numeral(seq[1]):
        hdr_num[seq[0]] += 1
for t, c in hdr_num.most_common(25):
    print("  %-22s  X-then-numeral count=%d" % (repr(t), c))
