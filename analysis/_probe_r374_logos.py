"""Probe R374 - enumerate all possible logogram tokens in transliteratedWords."""
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))

# Enumerate all unique tokens in transliteratedWords
token_count = collections.Counter()
asterisk_tokens = collections.Counter()
base_tokens = collections.Counter()

for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if not s or s == "\n":
            continue
        token_count[s] += 1
        # Base part before plus
        base = s.split("+")[0]
        base_tokens[base] += 1
        if s.startswith("*"):
            asterisk_tokens[s] += 1

# Look for likely logogram tokens
# Heuristic: tokens that are ALLCAPS short (1-5 chars) and not punctuation/digit
# Plus tokens that start with '*' (untranslated logogram identifiers)
candidates = collections.Counter()
for tok, cnt in base_tokens.items():
    if not tok:
        continue
    # All ascii uppercase or starts with *
    if tok.startswith("*"):
        candidates[tok] = cnt
        continue
    if all(c.isupper() or c.isdigit() or c in "+-₁₂₃₄₅₆₇₈₉₀" for c in tok):
        # Multi-letter or known logogram convention
        if len(tok) >= 3 and tok.isalpha():  # GRA, VIN, OLE, OLIV etc.
            candidates[tok] = cnt
        # 2-letter potential like 'JA' would be syllabogram, skip

# Print all bases that occur 5+ times
print("All TRANSLIT base tokens (>= 5 attest) - top 200:")
for tok, cnt in base_tokens.most_common(200):
    print(f"  {cnt:6d}  {tok!r}")

print()
print(f"Total unique transliterated base tokens: {len(base_tokens)}")
print(f"Total unique asterisk tokens: {len(asterisk_tokens)}")
print()
print("Top asterisk tokens:")
for tok, cnt in asterisk_tokens.most_common(50):
    print(f"  {cnt:6d}  {tok!r}")
