"""Probe inscriptions.json for Akrotiri/Thera/Cycladic-Aegean entries."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

p = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(p, 'r', encoding='utf-8') as f:
    d = json.load(f)

out = []
add = out.append

add('Total entries: ' + str(len(d)))

# Show schema
first_key = next(iter(d.keys()))
first = d[first_key]
add(f'\n== First entry: {first_key} ==')
add('Keys: ' + ', '.join(first.keys()))
for k, v in first.items():
    if isinstance(v, (str, int, float, bool, type(None))):
        add(f'  {k}: {v!r}')
    elif isinstance(v, list):
        add(f'  {k}: list len={len(v)} sample={v[:5]}')
    else:
        add(f'  {k}: type={type(v).__name__}')

# Names + prefixes
prefixes = {}
sites = {}
provenances = {}
for k, e in d.items():
    name = e.get('name', k) or k
    if len(name) >= 2:
        p2 = name[:2].upper()
        prefixes[p2] = prefixes.get(p2, 0) + 1
    s = (e.get('site') or '').strip()
    if s:
        sites[s] = sites.get(s, 0) + 1
    pr = (e.get('provenance') or '').strip() if 'provenance' in e else ''
    if pr:
        provenances[pr] = provenances.get(pr, 0) + 1

add('\n== Name prefixes (top 30) ==')
for p2 in sorted(prefixes, key=lambda x: -prefixes[x])[:30]:
    add(f'  {p2}: {prefixes[p2]}')

add('\n== Sites (top 30) ==')
for s in sorted(sites, key=lambda x: -sites[x])[:30]:
    add(f'  {s!r}: {sites[s]}')

# Find Cycladic-relevant entries
THERA_NAMES = ('TH', 'AKT')  # Thera prefix - some catalogs use AKR for Akrotiri but Thera uses TH
KEA_NAMES = ('KE',)
KYTH_NAMES = ('KY',)  # Kythera = KY
MIL_PHY_NAMES = ('PH', 'MI')  # Phylakopi might be PH; Melos = MI maybe
NAX_NAMES = ('NA',)  # Naxos = NA possibly

# Tag known cycladic site abbreviations
cycladic_groups = {
    'Thera (TH)': [],
    'Kea (KE)': [],
    'Kythera (KY)': [],
    'Phylakopi/Melos (PH/MI/PY/ME)': [],
    'Naxos (NA)': [],
    'Akrotiri (AK)': [],
    'Other-2letter-AS-DI-DE-SI etc.': [],
}

mainland_cretan_pfx = {'HT', 'KH', 'KN', 'PK', 'PR', 'PS', 'SY', 'ZA', 'AR', 'AP', 'CR', 'IO', 'KO', 'KP'}

for k, e in d.items():
    name = e.get('name', k) or k
    pfx = name[:2].upper()
    site = (e.get('site') or '').strip()
    sup = e.get('support', '')
    rec = (name, site, sup, pfx)
    if pfx == 'TH':
        cycladic_groups['Thera (TH)'].append(rec)
    elif pfx == 'KE':
        cycladic_groups['Kea (KE)'].append(rec)
    elif pfx == 'KY':
        cycladic_groups['Kythera (KY)'].append(rec)
    elif pfx in ('PH', 'MI', 'PY', 'ME'):
        cycladic_groups['Phylakopi/Melos (PH/MI/PY/ME)'].append(rec)
    elif pfx == 'NA':
        cycladic_groups['Naxos (NA)'].append(rec)
    elif pfx == 'AK':
        cycladic_groups['Akrotiri (AK)'].append(rec)

for g, recs in cycladic_groups.items():
    add(f'\n== {g} (n={len(recs)}) ==')
    for r in recs[:20]:
        add(f'  {r[0]:<14s} | site={r[1]:<30s} | sup={r[2]}')

# Check by site keywords
add('\n\n== Search by site keyword ==')
keywords = ['kytheri', 'thera', 'akrot', 'melos', 'phyla', 'kea', 'kean', 'naxos', 'paros', 'syros', 'amorgos', 'kythera']
for kw in keywords:
    hits = [(k, e.get('name', k), (e.get('site') or '').strip(), e.get('support')) for k, e in d.items() if kw in (e.get('site') or '').lower() or kw in (e.get('placement') or '').lower() if 'placement' in e or 'site' in e]
    if hits:
        add(f"\n-- '{kw}' ({len(hits)} hits) --")
        for h in hits[:15]:
            add(f"  {h[1]:<14s} | site={h[2]:<30s} | sup={h[3]}")

# Show all unique support values for Cycladic
add('\n\n== Cycladic support stats ==')
cyc_pfxs = {'TH', 'KE', 'KY', 'PH', 'MI', 'PY', 'NA', 'AK'}
cyc_n = 0
cyc_words = []
for k, e in d.items():
    name = e.get('name', k) or k
    pfx = name[:2].upper()
    if pfx in cyc_pfxs:
        cyc_n += 1
        ws = e.get('transliteratedWords') or []
        for w in ws:
            if isinstance(w, str) and len(w) > 2 and '-' in w:
                cyc_words.append((name, pfx, w))

add(f'Total Cycladic-prefix records: {cyc_n}')
add(f'Total content words: {len(cyc_words)}')
add('Sample first 60 words:')
for n, p2, w in cyc_words[:60]:
    add(f'  {n:<14s} {p2}  {w}')

out_path = 'E:/OneDrive/Coding/LinA/analysis/_probe_r283_cycladic_sites_out.txt'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Wrote', out_path)
