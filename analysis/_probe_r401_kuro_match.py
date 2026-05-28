"""Examine HT110a and HT94a (the striking-match candidates)."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(CORPUS_PATH, encoding="utf-8") as f:
    data = json.load(f)

for k in ("HT110a", "HT110b", "HT94a", "HT94b", "HT11a", "HT11b"):
    if k not in data:
        print(f"{k}: NOT FOUND")
        continue
    v = data[k]
    print(f"\n===== {k} =====")
    print(f"  site={v.get('site')!r}")
    print(f"  support={v.get('support')!r}")
    print(f"  context={v.get('context')!r}")
    print(f"  findspot={v.get('findspot')!r}")
    print(f"  scribe={v.get('scribe')!r}")
    print(f"  tw={v.get('transliteratedWords')}")
