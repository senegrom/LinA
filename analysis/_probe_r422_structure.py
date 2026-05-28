"""Probe: inspect corpus structure for R422 palace-economy reconstruction."""
import json
import collections
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(CORPUS, encoding='utf-8') as f:
    d = json.load(f)

print("N inscriptions:", len(d))

# Keys present
sample = d[list(d.keys())[0]]
print("Record keys:", list(sample.keys()))

# Site values distribution
sites = collections.Counter()
supports = collections.Counter()
for k, v in d.items():
    sites[(v.get('site') or '').strip()] += 1
    supports[(v.get('support') or '').strip()] += 1
print("\nTop sites:")
for s, c in sites.most_common(20):
    print(f"  {s!r:30} {c}")
print("\nTop supports:")
for s, c in supports.most_common(25):
    print(f"  {s!r:40} {c}")

# Show a few HT tablets with GRA/OLE and how numerals attach
print("\n\n=== Sample HT tablets with transliteratedWords ===")
shown = 0
for k, v in d.items():
    tw = v.get('transliteratedWords') or []
    site = (v.get('site') or '').strip()
    if site != 'Haghia Triada':
        continue
    has_comm = any(isinstance(t, str) and (t.startswith('GRA') or t.startswith('OLE') or t.startswith('VIN') or t.startswith('OLIV')) for t in tw)
    if not has_comm:
        continue
    print(f"\n--- {k}  support={v.get('support')!r} ---")
    print("  tw:", tw)
    shown += 1
    if shown >= 8:
        break
