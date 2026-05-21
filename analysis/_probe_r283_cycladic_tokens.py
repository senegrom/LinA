"""Extract tokens from Cycladic-Aegean LinA tablets (Thera, Kea, Kythera, Milos)."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

p = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.loads(Path(p).read_text(encoding='utf-8'))

# True Cycladic sites:
CYC_SITES = {'Thera', 'Kea', 'Kythera', 'Milos'}
# Distinguish Miletos (Anatolian coast, not Cycladic)

out = []
add = out.append

# Group by site
groups = {s: [] for s in CYC_SITES}
for k, e in d.items():
    site = (e.get('site') or '').strip()
    if site in CYC_SITES:
        name = e.get('name', k) or k
        sup = e.get('support', '')
        words = e.get('transliteratedWords') or []
        # filter content tokens
        content = []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if (len(w) >= 3 and '-' in w
                    and '*' not in w and '+' not in w
                    and w not in ('None', 'double mina')
                    and 'AROM' not in w
                    and not any(c in w for c in '⁄')):
                    parts = w.split('-')
                    ok = True
                    for prt in parts:
                        if not prt:
                            ok = False; break
                        for c in prt:
                            if not ((c.isalpha() and c.isupper()) or c in '₀₁₂₃₄₅₆₇₈₉0123456789'):
                                ok = False; break
                        if not ok: break
                    if ok:
                        content.append(w)
        groups[site].append((name, sup, content))

add('== Cycladic LinA tablets summary ==\n')
total_tokens = []
for site, recs in groups.items():
    add(f'\n--- {site} (n={len(recs)} inscriptions) ---')
    site_tokens = Counter()
    for name, sup, content in recs:
        add(f'  {name:<14s} sup={sup:<20s} tokens={content}')
        for t in content:
            site_tokens[t] += 1
            total_tokens.append((site, name, t))
    add(f'  -- {site} unique tokens: {sorted(site_tokens.keys())}')

add('\n== ALL CYCLADIC CONTENT TOKENS (combined unique set) ==')
all_tokens = Counter()
for s, n, t in total_tokens:
    all_tokens[t] += 1
add(f'Total unique tokens across Cycladic: {len(all_tokens)}')
add(f'Total occurrences: {sum(all_tokens.values())}')
add('\nUnique tokens (alpha sort):')
for t in sorted(all_tokens.keys()):
    add(f'  {t} (freq={all_tokens[t]})')

# Also: identify tablet vs vessel/seal Cycladic
add('\n== Cycladic by support type ==')
sup_counts = Counter()
for site, recs in groups.items():
    for name, sup, content in recs:
        sup_counts[(site, sup)] += 1
for k in sorted(sup_counts):
    add(f'  {k}: {sup_counts[k]}')

# Tablet-only vs Z-class
add('\n== Cycladic TABLETS only (admin-relevant): ==')
tabs = []
for site, recs in groups.items():
    for name, sup, content in recs:
        if sup == 'Tablet':
            tabs.append((site, name, content))
add(f'Total Cycladic tablets: {len(tabs)}')
tab_tokens = Counter()
for s, n, c in tabs:
    for t in c:
        tab_tokens[t] += 1
add(f'Tablet token unique: {len(tab_tokens)}')
add('Tablet tokens: ' + ', '.join(sorted(tab_tokens.keys())))

add('\n== Cycladic Z-CLASS (vessel/seal -- libation-relevant): ==')
zclass = []
for site, recs in groups.items():
    for name, sup, content in recs:
        if 'Z' in name[2:5]:
            zclass.append((site, name, sup, content))
add(f'Total Z-class records: {len(zclass)}')
z_tokens = Counter()
for s, n, sup, c in zclass:
    for t in c:
        z_tokens[t] += 1
add(f'Z-class token unique: {len(z_tokens)}')
add('Z-class tokens: ' + ', '.join(sorted(z_tokens.keys())))

# Compare libation/admin to Cycladic specifically
LIBATION_TOKENS_ALL = [
    "A-TA-I-WA-JA", "A-TA-I-DE-KA", "A-NA-TI-WA-JA", "JA-TA-I-U-JA",
    "TA-NA-I-U-TI-NU", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "SI-RU-TE",
    "I-DA", "I-DA-A", "I-DA-MI", "SE-TO-I-JA",
    "KU-PA-NU", "KU-NI-SU", "PA-I-TO", "TU-RU-SA",
    "DA-WA", "DU-WA-TO", "DI-DI-KA-SE", "RI-QE-TI",
    "WI-TE-JA-MU", "U-QE-TI", "PI-TE-RI", "A-KO-A-NE", "JA-PA-QA",
    "DU-PU₂-RE", "PA₃-NI-WI", "O-SU-QA-RE", "RI-SU-MA",
    "KA-PO-RU", "PA-TA-DA-DU-PU₂-RE", "RU-DI", "TI-TI-KU",
    "A-RE-PI-RE-NA", "PI-PI-NA", "DI-RI-NA",
]

ADMIN_TOKENS_TOP50 = [
    "KU-RO", "SA-RA₂", "KI-RO", "KU-PA₃-NU", "A-DU", "KA-PA",
    "SA-RU", "MA-DI", "DA-RE", "DI-NA-U", "KU-NI-SU", "KI-RE-TA-NA",
    "TA-NA-TI", "JE-DI", "SA-RO", "DA-RI-DA", "DA-ME", "MI-NU-TE",
    "QE-RA₂-U", "A-KA-RU", "DA-QE-RA", "SA-MA", "PA₃-NI-NA",
    "TE-TU", "PA-JA-RE", "PA-DE", "MA-RU-ME", "A-SE", "DI-DE-RU",
    "QA-QA-RU", "MU-RU", "WA-DU-NI-MI", "QE-PU", "A-RU", "ME-ZA",
    "RE-ZA", "TE-KI", "KU-ZU-NI", "PU-VIN", "SI-DA-RE", "PA-SE",
    "KA-NA", "TA-TI", "A-SI-JA-KA", "U-MI-NA-SI", "PU-RA₂",
    "RU-MA-TA", "KA-KI", "KU-RE-JU", "KU-RE",
]

add('\n== Overlap of Cycladic tokens with LIBATION register ==')
lib_set = set(LIBATION_TOKENS_ALL)
adm_set = set(ADMIN_TOKENS_TOP50)
cyc_set = set(all_tokens.keys())
lib_overlap = lib_set & cyc_set
adm_overlap = adm_set & cyc_set
add(f'Cycladic tokens in LIBATION register: {sorted(lib_overlap)}')
add(f'Cycladic tokens in ADMIN top-50: {sorted(adm_overlap)}')

# Specifically Akrotiri-tagged tokens (Thera)
add('\n== Thera (Akrotiri-region) tokens specifically ==')
thera_tokens = Counter()
for name, sup, content in groups.get('Thera', []):
    for t in content:
        thera_tokens[t] += 1
add(f'Thera unique tokens: {len(thera_tokens)}')
add('Thera tokens: ' + ', '.join(sorted(thera_tokens.keys())))

out_path = 'E:/OneDrive/Coding/LinA/analysis/_probe_r283_cycladic_tokens_out.txt'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Wrote', out_path)
