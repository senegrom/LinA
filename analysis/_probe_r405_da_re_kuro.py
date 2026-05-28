"""Probe whether DA-RE sits immediately before KU-RO and check GRA on KH104."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(INSCR, "r", encoding="utf-8") as f:
    data = json.load(f)

# look at KH104 raw
rec = data.get("KH104", {})
print("=== KH104 ===")
print("All keys:", list(rec.keys()))
print("raw:", rec.get('raw', ''))
print("inscription:", rec.get('inscription', ''))
print("Lin A signs:", rec.get('signs', ''))
print()

# DA-RE neighbour profile -- specifically check if KU-RO/PO-TO-KU-RO follows
target_tids = ['HT7a', 'HT10a', 'HT10b', 'HT85a', 'HT122b', 'PK3', 'KH104']
print("=== DA-RE: token-only sequence + neighbour relative-position to KU-RO ===")
for tid in target_tids:
    rec = data.get(tid, {})
    tw = rec.get('transliteratedWords') or []
    # extract sequence of (kind, value) excluding seps
    seq = []
    for w in tw:
        s = str(w).strip()
        if not s or s in {'\n', '𐄁'}:
            continue
        seq.append(s)
    # find DA-RE index
    if 'DA-RE' not in seq:
        continue
    i = seq.index('DA-RE')
    print(f"{tid}: full token+number sequence (separators removed):")
    print(f"  {seq}")
    has_kuro = 'KU-RO' in seq
    if has_kuro:
        j = seq.index('KU-RO')
        print(f"  KU-RO at index {j}, DA-RE at index {i}, distance = {j-i}")
    print()

# Also: which other tokens have similar "before-KU-RO" pattern? Compare DA-RE
# to a reference of ALL tokens-before-KU-RO.
print("=== Distribution: which tokens are immediately preceding KU-RO? ===")
from collections import Counter
before_kuro = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    cleaned = [str(w).strip() for w in tw
               if str(w).strip() and str(w).strip() not in {'\n', '𐄁'}]
    for i, t in enumerate(cleaned):
        if t == 'KU-RO' and i > 0:
            prev = cleaned[i - 1]
            # skip pure numerics
            if prev.replace('.', '').isdigit():
                # find token before the numeric
                if i >= 2:
                    prev2 = cleaned[i - 2]
                    if not prev2.replace('.', '').isdigit():
                        before_kuro[prev2] += 1
            else:
                before_kuro[prev] += 1
print(f"Top tokens preceding KU-RO (skipping numerals):")
for t, c in before_kuro.most_common(15):
    print(f"  {t:<25} {c}")
