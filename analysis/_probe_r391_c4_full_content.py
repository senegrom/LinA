"""Full content of the 4 core C4 inscriptions + the broader extended set."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(INSCR_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

CORE_4 = ["ZA10b", "ARKH2", "HT29", "ZA20"]
EXT = ["ZA10a", "ARKH3a", "ARKH5", "HT8b", "HT88", "HT99b", "HT6b", "HT10a", "HT52a"]

print("=" * 70)
print("CORE 4 (>= 2 C4-tokens)")
print("=" * 70)
for tid in CORE_4:
    rec = data.get(tid, {})
    print(f"\n--- {tid} ---")
    print(f"  site: {rec.get('site')}")
    print(f"  support: {rec.get('support')}")
    print(f"  findspot: {rec.get('findspot')}")
    print(f"  scribe: {rec.get('scribe')}")
    print(f"  period: {rec.get('period')}")
    print(f"  transliteratedWords: {rec.get('transliteratedWords')}")
    print(f"  Fields available: {list(rec.keys()) if isinstance(rec, dict) else 'NOT DICT'}")

print("\n" + "=" * 70)
print("EXT 9 (=1 C4-token)")
print("=" * 70)
for tid in EXT:
    rec = data.get(tid, {})
    print(f"\n--- {tid} ---")
    print(f"  site: {rec.get('site')}")
    print(f"  support: {rec.get('support')}")
    print(f"  findspot: {rec.get('findspot')}")
    print(f"  transliteratedWords: {rec.get('transliteratedWords')}")
