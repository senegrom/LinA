"""Probe token-level structure for R423: logograms, syllabic tokens, separators, numerals."""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
recs = list(json.loads(DATA.read_text(encoding="utf-8")).values())

SEP = {"𐄁", "—", "≈", "", "·", "|", ":", "\n", " ", "𐄂"}
NUM_RE = re.compile(r"^[\d\s./]+$")

def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s or s.startswith("≈") or "½" in s or "¼" in s:
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    return False

def is_sep(s: str) -> bool:
    return s.strip() in SEP or s == "\n"

# Categorise every transliterated token across corpus
all_tok = Counter()
logo_like = Counter()      # contain '+' or are short uppercase logograms
syllabic = Counter()       # contain '-' (multi-sign words) OR single CV
weird = Counter()
for r in recs:
    for t in r.get("transliteratedWords", []):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if not s or is_sep(s) or is_num(s):
            continue
        all_tok[s] += 1

print("TOTAL distinct non-num non-sep tokens:", len(all_tok))
print("TOP 40 tokens:")
for t, c in all_tok.most_common(40):
    print(f"   {c:5d}  {t!r}")
print()

# Logograms = tokens with '+' or in known logogram families (single uppercase word, or like VIN, GRA)
plus_toks = [t for t in all_tok if "+" in t]
print("TOKENS WITH '+':", len(plus_toks))
print("  sample:", sorted(plus_toks)[:40])
print()

# tokens that are all-uppercase ascii, no hyphen-lowercase => possible logograms
def looks_logo(t):
    base = t.split("+")[0]
    # Known: VIN GRA OLE FIC NI CYP *123 etc. Many logograms are *NNN form or short caps
    return bool(re.match(r"^\*?\d+[A-Z]*$", t)) or bool(re.match(r"^[A-Z]{2,}$", base.replace("-", "")))

# Show distribution of *NNN star-tokens (logograms/rare signs)
star_toks = [t for t in all_tok if t.startswith("*") or "*" in t]
print("TOKENS containing '*' (numbered signs):", len(star_toks))
sc = Counter()
for t in star_toks:
    for m in re.findall(r"\*\d+[A-Za-z₀-₉]*", t):
        sc[m] += all_tok[t]
print("  star-sign frequency (top 40):")
for s, c in sc.most_common(40):
    print(f"     {c:5d}  {s}")
print()

# support distribution detail
supp = Counter(r.get("support") for r in recs)
print("SUPPORT distribution:")
for s, c in supp.most_common():
    print(f"   {c:5d}  {s}")
print()

# context (period)
ctx = Counter(r.get("context") for r in recs)
print("CONTEXT/PERIOD distribution:")
for s, c in ctx.most_common():
    print(f"   {c:5d}  {s}")
