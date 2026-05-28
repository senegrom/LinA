"""Probe per-sanctuary inscriptions and formula tokens for R400."""
import json
from collections import Counter, defaultdict

DATA = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'

with open(DATA, encoding='utf-8') as f:
    corpus = json.load(f)

PEAK = {
    "Iouktas": "IO", "Palaikastro": "PK", "Syme": "SY",
    "Arkhalkhori": "ARKH", "Psykhro": "PS", "Apodoulou": "AP",
    "Vrysinas": "VRY", "Kophinas": "KO", "Troullos": "TL",
    "Traostalos": "TRA", "Skoteino Cave": "SKO", "Zominthos": "ZO",
    "Prophitis Ilias": "PR",
}

# All site names that appear in the corpus
sites_seen = Counter()
for k, e in corpus.items():
    s = (e.get('site') or '').strip()
    sites_seen[s] += 1

out = []
out.append('=== ALL SITES IN CORPUS ===')
for s, n in sites_seen.most_common():
    out.append(f'  {n:>4d}  {s!r}')

# Show one peak sanctuary inscription
sample_keys = []
for k, e in corpus.items():
    site = (e.get('site') or '').strip()
    if site == 'Iouktas':
        sample_keys.append(k)
out.append('')
out.append(f'Iouktas inscription count = {len(sample_keys)}')
out.append('Sample Iouktas keys: ' + repr(sample_keys[:5]))
if sample_keys:
    out.append('')
    out.append('SAMPLE IOUKTAS:')
    out.append(json.dumps(corpus[sample_keys[0]], indent=2, ensure_ascii=False))

# Search for formula-bearing inscriptions
FORMULA_HEADS = ['A-TA-I-*301-WA-JA', 'A-TA-I-*301-WA-E',
                 'JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME',
                 'U-NA-KA-NA-SI', 'I-PI-NA-MA', 'SI-RU-TE']
formula_ins = defaultdict(list)
for k, e in corpus.items():
    site = (e.get('site') or '').strip()
    tw = e.get('transliteratedWords') or []
    if not isinstance(tw, list):
        continue
    matched = []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t in FORMULA_HEADS:
            matched.append(t)
    if matched:
        formula_ins[site].append((k, matched, tw))

out.append('')
out.append('=== FORMULA-BEARING INSCRIPTIONS BY SITE ===')
for site, recs in sorted(formula_ins.items(), key=lambda x: -len(x[1])):
    out.append(f'  {site!r:35s}  n_formula_ins={len(recs)}')
    for k, m, tw in recs[:3]:
        out.append(f'    {k:<15s} formula={m}  full_tokens={tw[:15]}')

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r400_site_inscriptions_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))

print('Wrote probe; sites=', len(sites_seen), ' formula sites=', len(formula_ins))
