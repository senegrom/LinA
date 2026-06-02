"""Probe 4: -DI-RA family (ZU-DI-RA, DI-RA-DI-NA) contexts + neighbour-set
comparison of *324-DI-RA vs chancery set vs line-item set."""
from __future__ import annotations
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SUBSCRIPT_MAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm_sign(s): return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
def clean(rec):
    return [norm_sign(str(t).strip()) for t in (rec.get("transliteratedWords") or [])
            if norm_sign(str(t).strip()) and norm_sign(str(t).strip()) not in SEP]
def is_num(s):
    s = (s or "").strip()
    if not s or s in SEP: return False
    if re.search(r"[A-Za-z]", s): return False
    if re.match(r"^\d+$", s): return True
    for c in s:
        if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
            try: unicodedata.numeric(c); return True
            except (ValueError, TypeError): pass
    if any(c in "¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾" for c in s): return True
    return False

# contexts of ZU-DI-RA and DI-RA-DI-NA
print("=" * 70)
print("-DI-RA FAMILY CONTEXTS")
print("=" * 70)
for tgt in ["ZU-DI-RA", "DI-RA-DI-NA"]:
    print(f"\n{tgt}:")
    for k, e in INSCR.items():
        toks = clean(e)
        if tgt in toks:
            print(f"   {k} [{e.get('site')}/{e.get('support')}]: {toks}")

# build per-inscription word-set (non-numeral) and compute neighbour sets
inscr_words = {}
for k, e in INSCR.items():
    toks = clean(e)
    words = {t for t in toks if not is_num(t)}
    inscr_words[k] = words

def neighbour_counter(tgt):
    c = Counter()
    docs = 0
    for k, words in inscr_words.items():
        if tgt in words:
            docs += 1
            for w in words:
                if w != tgt:
                    c[w] += 1
    return c, docs

print("\n" + "=" * 70)
print("NEIGHBOUR SETS (same-inscription co-occurring word-tokens)")
print("=" * 70)
for tgt in ["*324-DI-RA", "KU-RO", "KI-RO", "SA-RA2", "A-DU"]:
    c, docs = neighbour_counter(tgt)
    top = c.most_common(12)
    print(f"\n{tgt} (in {docs} inscriptions); top co-occurring words:")
    print("   " + ", ".join(f"{w}({n})" for w, n in top))

# Jaccard of neighbour SETS between *324-DI-RA and each chancery term
def jacc(a, b):
    A, B = set(a), set(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0
n324 = set(neighbour_counter("*324-DI-RA")[0])
print("\n" + "=" * 70)
print("Jaccard of *324-DI-RA neighbour-set vs others")
print("=" * 70)
for tgt in ["KU-RO", "KI-RO", "SA-RA2", "A-DU", "PA-DE", "*306-TU", "QE-PU",
            "DI-NA-U", "TA-I-AROM"]:
    ns = set(neighbour_counter(tgt)[0])
    shared = sorted(n324 & ns)
    print(f"   vs {tgt:12}: J={jacc(n324, ns):.3f}  shared={shared}")

# Does *324-DI-RA's numeral pattern look like a quantity (commodity/recipient)?
print("\n" + "=" * 70)
print("NUMERAL VALUES attached to *324-DI-RA (commodity-like quantities?)")
print("=" * 70)
for k, e in INSCR.items():
    toks = clean(e)
    for j, t in enumerate(toks):
        if t == "*324-DI-RA":
            # gather following numeric tokens
            nums = []
            jj = j + 1
            while jj < len(toks) and is_num(toks[jj]):
                nums.append(toks[jj]); jj += 1
            print(f"   {k}: *324-DI-RA -> {nums}")
