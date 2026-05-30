"""Probe: full token context around each anchor + variant forms."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)

# anchors + toponym candidates, normalized form
ANCHORS = ["PA-I-TO", "U-MI-NA-SI", "SE-TO-I-JA", "SU-KI-RI-TA",
           "KU-NI-SU", "SU-KI-RI-TE-I-JA"]

def toks(rec):
    tw = rec.get("transliteratedWords") or []
    return [norm_sub(t.strip()) if isinstance(t, str) else "" for t in tw]

# Print full token list for each tablet containing an anchor
keys_for = {
    "PA-I-TO": ["HT97a", "HT120"],
    "U-MI-NA-SI": ["HT28b", "HT117a"],
    "SE-TO-I-JA": ["PRZa1"],
    "SU-KI-RI-TA": ["PHWa32"],
    "KU-NI-SU": ["HT10a", "HT86a", "HT86b", "HT95a", "HT95b"],
    "SU-KI-RI-TE-I-JA": ["HTZb158b"],
}

seen_keys = set()
for anc, keys in keys_for.items():
    for k in keys:
        if k in seen_keys:
            continue
        seen_keys.add(k)
        rec = data[k]
        print("=" * 70)
        print(f"{k}  site={rec.get('site')}  support={rec.get('support')}  "
              f"findspot={rec.get('findspot')}  scribe={rec.get('scribe')}")
        tw = toks(rec)
        # show as indexed list
        print("  tokens:", [t for t in tw if t and t != "\n"])
        print("  raw transliteratedWords:")
        print("   ", rec.get("transliteratedWords"))
        print()

# Also search for any token CONTAINING these strings (variants / ligatures)
print("\n=== SUBSTRING / VARIANT SEARCH ===")
roots = ["PA-I-TO", "MI-NA-SI", "SE-TO-I", "SU-KI-RI", "KU-NI-SU", "KU-DO"]
for root in roots:
    found = {}
    for k, rec in data.items():
        if not isinstance(rec, dict):
            continue
        for t in toks(rec):
            if root in t and t not in ("", "\n"):
                found.setdefault(t, []).append(k)
    print(f"\n'{root}' appears in tokens:")
    for tk, ks in sorted(found.items()):
        print(f"    {tk:<20} {len(ks)}x  {ks[:8]}")
