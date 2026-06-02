"""R481 field probe -- confirm inscriptions.json structure before building the comparison."""
import json
import sys
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))
print("type:", type(raw).__name__, " n_records:", len(raw))
ks = list(raw.keys())
print("first 5 keys:", ks[:5])

# raw[0] should KeyError (per task note)
try:
    raw[0]
    print("raw[0] DID NOT KeyError (unexpected)")
except KeyError:
    print("raw[0] -> KeyError (expected; dict keyed by tablet id)")

for tid in ("HT13", "HT88", "KH11", "ZA22", "HTWa1006"):
    if tid not in raw:
        print(f"\n{tid}: ABSENT")
        continue
    r = raw[tid]
    print(f"\n=== {tid} ===  fields:", list(r.keys()))
    for f in ("site", "support"):
        print(f"  {f} = {r.get(f)!r}")
    for f in ("transliteratedWords", "words", "translatedWords"):
        v = r.get(f)
        if isinstance(v, list):
            print(f"  {f} (n={len(v)}): {v[:18]}")
        else:
            print(f"  {f}: {v!r}")
