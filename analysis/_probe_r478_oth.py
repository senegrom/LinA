"""Probe 3: what are the 'OTH' single-token lines and OTH heads?  And: is NUM
ever NOT last within a filled entry?  And: do lines ever carry >1 entry
(multiple PN/COM heads separated by a divider)? Throwaway."""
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


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


def is_numeral(s):
    s = (s or "").strip()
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
    if "mina" in s:
        return True
    return False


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


def is_punct(t):
    return t in (WORDDIV, WORDDIV2, "\n", "", "—") or (DAMAGE in t and len(t.replace(DAMAGE, "")) == 0)


# (1) Collect all single-content-token lines that aren't NUM/known and tally heads
single_heads = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec):
        continue
    tw = rec.get("transliteratedWords") or []
    for ln in split_lines(tw):
        content = [norm(t) for t in ln if not is_punct(t)]
        if len(content) == 1 and not is_numeral(content[0]):
            single_heads[content[0]] += 1
print("Top 50 single-token (head-only) line contents:")
for h, c in single_heads.most_common(50):
    print(f"  {c:4d}  {h}")
print()

# (2) Within filled lines, is a NUM ever followed by a non-NUM non-punct token?
#     (i.e. NUMERAL not in tail position)  -> count violations
num_then_nonnum = 0
examples_violation = []
total_filled = 0
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec):
        continue
    tw = rec.get("transliteratedWords") or []
    for ln in split_lines(tw):
        content = [norm(t) for t in ln if not is_punct(t)]
        if not any(is_numeral(c) for c in content):
            continue
        total_filled += 1
        seen_num = False
        for c in content:
            if is_numeral(c):
                seen_num = True
            elif seen_num:
                # a non-numeral AFTER a numeral within the same line
                num_then_nonnum += 1
                if len(examples_violation) < 25:
                    examples_violation.append((tid, " ".join(content)))
                break
print(f"Lines with a numeral: {total_filled}")
print(f"Lines where a NON-numeral follows a numeral (num-not-tail): {num_then_nonnum}")
print("Examples of num-not-tail lines:")
for tid, ex in examples_violation:
    print(f"  {tid}: {ex[:60]}")
