"""R375 probe: inspect numerals adjacent to standalone NI."""
import json
import re
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

NUM_RE = re.compile(r"^\d+$")
FRAC_TOKENS = {
    "¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₇", "¹⁄₈", "¹⁄₁₆",
    "²⁄₃", "²⁄₅", "³⁄₄", "³⁄₈", "³⁄₅", "⁴⁄₅",
}

def is_numeral_token(s):
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if s in FRAC_TOKENS or "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False

def is_punct_or_blank(s):
    s = s.strip()
    return (not s) or s == "\n" or s == "𐄁" or s == "—"


# Find standalone NI (logogram-NI), collect adjacent numerals
quantities = []
contexts = collections.Counter()
total_standalone = 0
total_syllabo_token_positions = 0
syllabo_tokens = collections.Counter()

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    norm = [str(w).strip() for w in tw]
    for i, t in enumerate(norm):
        if is_punct_or_blank(t) or is_numeral_token(t):
            continue
        base = t.split("+")[0]
        # SYLLABOGRAM NI: multi-syllabographic token containing NI
        if base != "NI" and ("-NI" in base or "NI-" in base):
            total_syllabo_token_positions += 1
            syllabo_tokens[t] += 1
        # LOGOGRAM-candidate NI: standalone NI
        if base == "NI":
            total_standalone += 1
            # Look at right neighbour (the natural quantity position)
            right_num = None
            right_token = None
            for j in range(i + 1, len(norm)):
                tj = norm[j]
                if is_punct_or_blank(tj):
                    continue
                if is_numeral_token(tj):
                    right_num = tj
                else:
                    right_token = tj
                break
            quantities.append((tid, right_num, right_token, norm[max(0, i-2):min(len(norm), i+3)]))


print(f"Standalone NI tokens (logogram candidates): {total_standalone}")
print(f"Syllabographic NI token positions (NI within hyphen): {total_syllabo_token_positions}")
print()
print("Top 30 multi-syllabographic tokens containing NI:")
for t, c in syllabo_tokens.most_common(30):
    print(f"  {t}: {c}")
print()
print("Quantities adjacent to standalone NI (first 30):")
nums = []
for tid, right_num, _, _ in quantities:
    if right_num is not None:
        try:
            v = int(right_num)
            nums.append(v)
        except Exception:
            pass
nums.sort()
print(f"  N with integer-numeral adjacency: {len(nums)}/{total_standalone}")
if nums:
    print(f"  min={nums[0]} med={nums[len(nums)//2]} max={nums[-1]}")
    print(f"  hist of quantities: {sorted(collections.Counter(nums).items())[:30]}")
