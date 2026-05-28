"""Probe what peak-sanctuary sites and inscription ID prefixes exist."""
import json
import sys
import io
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json',
          encoding='utf-8') as fh:
    d = json.load(fh)

print(f"Total inscriptions: {len(d)}")

# Sites by count
site_ct = Counter()
for k, v in d.items():
    s = (v.get('site') or '').strip() or '?'
    site_ct[s] += 1

print("\n--- All sites (n>=1) sorted by frequency ---")
for s, c in site_ct.most_common():
    print(f"  {s:<28s} n={c}")

# Now identify Za supports per site - cult inscriptions
print("\n--- 'Za' = stone vessels, 'Zb/Zc/Zd/Zf' = other stone supports ---")
za_per_site = defaultdict(int)
zx_per_site = defaultdict(int)
for k, v in d.items():
    s = (v.get('site') or '').strip()
    sup = (v.get('support') or '').strip()
    # Inscription names contain Za/Zb/Zc/Zd/Zf etc.
    if 'Za' in k:
        za_per_site[s] += 1
    elif any(t in k for t in ('Zb', 'Zc', 'Zd', 'Zf', 'Zg')):
        zx_per_site[s] += 1

print("\nSites with stone-vessel (Za) inscriptions:")
for s, c in sorted(za_per_site.items(), key=lambda kv: -kv[1]):
    print(f"  {s:<28s} Za={c}  Zb/c/d/f/g={zx_per_site.get(s, 0)}")

# Inspect supports
print("\n--- Support types ---")
sup_ct = Counter()
for k, v in d.items():
    sup_ct[(v.get('support') or '').strip()] += 1
for sup, c in sup_ct.most_common(20):
    print(f"  {sup:<32s} n={c}")
