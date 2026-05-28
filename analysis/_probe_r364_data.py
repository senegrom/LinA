"""Quick schema probe for R364."""
import json
from pathlib import Path

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))
ks = list(d.keys())
print(f"#inscriptions: {len(ks)}")
print(f"First keys: {ks[:5]}")
print()
print("Sample inscription record:")
print(json.dumps(d[ks[0]], indent=2)[:800])
print()
print("Inscription KNZf13 (19-syll metal object):")
for k in ks:
    if k == "KNZf13" or "KNZf13" in k:
        print(f"  Key {k}: {json.dumps(d[k], indent=2)[:1500]}")
        break
