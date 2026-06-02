"""Probe: confirm corpus structure + field names for r489 robustness audit."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

P = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(P, encoding="utf-8"))
print("type:", type(data).__name__, "len:", len(data))
# raw[0] should KeyError per task note
try:
    _ = data[0]
    print("data[0] OK (unexpected)")
except KeyError:
    print("data[0] -> KeyError (dict keyed by id, as expected)")

keys = list(data.keys())
print("first 5 keys:", keys[:5])
v0 = data[keys[0]]
print("record fields:", sorted(v0.keys()))
# field presence counts
fields = ("transliteratedWords", "words", "glyph", "site", "support", "scribe")
from collections import Counter
fc = Counter()
for v in data.values():
    if not isinstance(v, dict):
        continue
    for f in fields:
        if f in v:
            fc[f] += 1
print("field presence:", dict(fc))

# sample a HT tablet, a Wa nodule, a Z-series, a libation
for probe in ("HT13", "HTWa1006", "IOZa2", "HT122b", "HT131b", "HT127b"):
    if probe in data:
        v = data[probe]
        tw = v.get("transliteratedWords", [])
        print(f"\n{probe}: support={v.get('support')!r} site={v.get('site')!r} "
              f"scribe={v.get('scribe')!r} ntw={len(tw)}")
        print("  tw[:25]:", tw[:25])
