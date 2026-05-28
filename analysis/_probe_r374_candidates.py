"""Probe R374 - find all candidate logograms with high numeral adjacency."""
import json
import sys
import collections
import re
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))

NUM_RE = re.compile(r"^\d+$")
FRAC_TOKENS = {"¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₈", "¹⁄₁₆", "³⁄₄", "³⁄₈", "²⁄₃", "²⁄₅"}


def is_numeral_token(s):
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if s in FRAC_TOKENS:
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    return False


# For EVERY token base, compute adjacency rate
token_count = collections.Counter()
token_adj_count = collections.Counter()

for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for i, w in enumerate(tw):
        s = str(w).strip()
        if not s or s == "\n" or s == "𐄁":
            continue
        if is_numeral_token(s):
            continue
        base = s.split("+")[0]
        token_count[base] += 1
        left = tw[i-1].strip() if i > 0 else ""
        right = tw[i+1].strip() if i+1 < len(tw) else ""
        if is_numeral_token(left) or is_numeral_token(right):
            token_adj_count[base] += 1

# Print tokens with high adjacency and >= 10 attestations
print(f"{'Token':<16} {'N':>5} {'Adj':>5} {'Adj%':>5}")
print("-" * 40)
results = []
for tok, cnt in token_count.most_common():
    if cnt < 10:
        continue
    adj = token_adj_count[tok]
    pct = 100 * adj / cnt
    results.append((tok, cnt, adj, pct))

# Sort by adj pct descending
results.sort(key=lambda x: (-x[3], -x[1]))
for tok, cnt, adj, pct in results[:80]:
    print(f"{tok:<16} {cnt:>5} {adj:>5} {pct:>5.0f}%")
