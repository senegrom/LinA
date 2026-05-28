"""Probe R342 -(J)E variants and formula-variant distribution."""
import json
from collections import Counter, defaultdict

DATA = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'

with open(DATA, encoding='utf-8') as f:
    corpus = json.load(f)

# R342 -(J)E forms (Theran Akrotiri variant set)
JE_FORMS = ['A-JE', 'A-RE', 'A-TA-NA-JE', 'A-RE-SA-NA']

# All possible formula variants
ALL_FORMULA_VARIANTS = [
    # Atai-301-waja heads
    'A-TA-I-*301-WA-JA', 'A-TA-I-*301-WA-E', 'TA-NA-I-*301-U-TI-NU',
    'TA-NA-I-*301-TI', 'JA-TA-I-U-JA', 'A-TA-I-U-JA', 'JA-TA-I-*301-U-JA',
    'A-NA-TI-*301-WA-JA', '*301-WA',
    # Asasaramene
    'JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME', 'I-DA-SA-SA-RA-ME',
    'JA-SA-SA-RA', 'JA-SA-SA', 'SA-SA-RA',
    # U-NA-KA-NA-SI
    'U-NA-KA-NA-SI', 'U-NA-KA-NA', 'KA-NA-SI', 'U-NA-KA',
    'U-NA-RU-KA-NA-SI', 'U-NA-RU-KA-NA-TI', 'U-NA-RU-KA-JA-SI',
    'U-NA-KA-NA-SI-OLE', 'JA-SA-U-NA-KA-NA-SI',
    # I-PI-NA-MA
    'I-PI-NA-MA', 'I-PI-NA-MI-NA', 'PI-PI-TU-NA', 'I-PI',
    # SI-RU-TE
    'SI-RU-TE', 'SI-RU',
    # TA-NA-RA-TE-U-TI-NU
    'TA-NA-RA-TE-U-TI-NU',
    # Diktean Zeus
    'JA-DI-KI-TU', 'DI-KI-TU', 'DI-KI-TE', 'A-DI-KI-TE', 'A-DI-KI-TE-TE',
    # I-DA-MA-TE (Mater Idaia)
    'I-DA-MA-TE', 'DA-MA-TE', 'I-DA-MI', 'I-DA',
]

# Count occurrences of each variant
variant_sites = defaultdict(lambda: defaultdict(int))
je_form_sites = defaultdict(list)

for k, e in corpus.items():
    site = (e.get('site') or '').strip()
    tw = e.get('transliteratedWords') or []
    if not isinstance(tw, list):
        continue
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in ALL_FORMULA_VARIANTS:
            variant_sites[ts][site] += 1
        if ts in JE_FORMS:
            je_form_sites[ts].append((k, site))

out = []
out.append('=== FORMULA VARIANT SITE DISTRIBUTION ===')
for v in ALL_FORMULA_VARIANTS:
    sites = variant_sites.get(v, {})
    if not sites:
        continue
    total = sum(sites.values())
    site_str = ', '.join(f'{s}({n})' for s, n in sorted(sites.items(), key=lambda x: -x[1]))
    out.append(f'  {v:<28s}  tot={total:>3d}   {site_str}')

out.append('')
out.append('=== R342 -(J)E FORMS (Akrotiri/Thera signature) ===')
for jf in JE_FORMS:
    recs = je_form_sites.get(jf, [])
    out.append(f'  {jf:<20s}  n={len(recs)}')
    for k, s in recs:
        out.append(f'    {k:<15s}  site={s!r}')

# Also: find any token ending in -JE at peak sanctuary sites on Crete
PEAK_CRETE = {'Iouktas', 'Palaikastro', 'Syme', 'Arkhalkhori', 'Psykhro',
              'Apodoulou', 'Vrysinas', 'Kophinas', 'Troullos', 'Traostalos',
              'Skoteino Cave', 'Zominthos'}
out.append('')
out.append('=== ALL -JE-ENDING TOKENS AT CRETAN PEAK SANCTUARIES ===')
je_at_peak = defaultdict(list)
for k, e in corpus.items():
    site = (e.get('site') or '').strip()
    if site not in PEAK_CRETE:
        continue
    tw = e.get('transliteratedWords') or []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t.endswith('-JE') or t == 'JE':
            je_at_peak[t].append((k, site))
for tok, recs in sorted(je_at_peak.items(), key=lambda x: -len(x[1])):
    out.append(f'  {tok:<22s}  n={len(recs)}  sites={[s for _, s in recs]}')

# Also -E-ending non-JE
out.append('')
out.append('=== ALL -E-ENDING (non-JE) FORMULA-HEAD TOKENS AT CRETAN PEAK SANCTUARIES ===')
e_at_peak = defaultdict(list)
for k, e in corpus.items():
    site = (e.get('site') or '').strip()
    if site not in PEAK_CRETE:
        continue
    tw = e.get('transliteratedWords') or []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t.endswith('-E') and not t.endswith('-JE'):
            e_at_peak[t].append((k, site))
for tok, recs in sorted(e_at_peak.items(), key=lambda x: -len(x[1])):
    if len(recs) >= 1:
        out.append(f'  {tok:<28s}  n={len(recs)}  sites={[s for _, s in recs]}')

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r400_variants_and_je_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Wrote variants+JE probe.')
