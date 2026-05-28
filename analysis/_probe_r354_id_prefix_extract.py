"""Probe: extract site-prefix from inscription IDs and cross-tab with site/support."""
import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding='utf-8')

INSCR_PATH = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Regex to extract the leading alphabetic site prefix (e.g. HT, KH, ZA, IO, PK, SY)
RE_PREFIX = re.compile(r'^([A-Z]+)')

prefix_to_sites = defaultdict(Counter)
prefix_to_supports = defaultdict(Counter)
for tid, rec in data.items():
    m = RE_PREFIX.match(tid)
    if not m:
        continue
    p = m.group(1)
    site = (rec.get('site') or '').strip()
    sup  = (rec.get('support') or '').strip()
    prefix_to_sites[p][site] += 1
    prefix_to_supports[p][sup] += 1

out_lines = []
for p in sorted(prefix_to_sites.keys(), key=lambda k: -sum(prefix_to_sites[k].values())):
    total = sum(prefix_to_sites[p].values())
    out_lines.append(f'{p:8s}  total={total:5d}  sites={dict(prefix_to_sites[p].most_common(3))}  supports={dict(prefix_to_supports[p].most_common(3))}')

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r354_id_prefix_extract_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines))

print('Done.', len(prefix_to_sites), 'distinct prefixes')
