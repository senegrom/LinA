"""Identify tablets containing GRA + KU-RO, look at structure for arithmetic."""
import json

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

# Find tablets with both GRA (or "wheat" logogram) and KU-RO
out = []

# Look at transliteratedWords list — what tokens look like
all_tokens = set()
for key, val in data.items():
    if 'transliteratedWords' in val:
        for tok in val['transliteratedWords']:
            all_tokens.add(tok)

# What "logogram-style" tokens do we see?
log_tokens = [t for t in all_tokens if '*' in t or t.startswith('GRA') or t.startswith('OLE') or t.startswith('VIN') or t.startswith('FIC') or t.startswith('OLIV') or t.startswith('VINUM') or 'GRA' in t or 'OLE' in t or 'VIN' in t]
out.append('LOGOGRAM-LIKE tokens (sample 80):')
out.append(repr(sorted(log_tokens)[:80]))

# Find tablets with both GRA-like tokens and KU-RO
gra_kuro = []
ole_kuro = []
vin_kuro = []
fic_kuro = []
for key, val in data.items():
    if 'transliteratedWords' not in val:
        continue
    tokens = val['transliteratedWords']
    has_kuro = 'KU-RO' in tokens
    if not has_kuro:
        continue
    if 'GRA' in tokens:
        gra_kuro.append(key)
    if 'OLE' in tokens:
        ole_kuro.append(key)
    if 'VIN' in tokens:
        vin_kuro.append(key)
    if 'FIC' in tokens:
        fic_kuro.append(key)

out.append('\n=== GRA + KU-RO tablets ===')
out.append('count: ' + str(len(gra_kuro)))
out.append(repr(gra_kuro))

out.append('\n=== OLE + KU-RO tablets ===')
out.append('count: ' + str(len(ole_kuro)))
out.append(repr(ole_kuro))

out.append('\n=== VIN + KU-RO tablets ===')
out.append('count: ' + str(len(vin_kuro)))
out.append(repr(vin_kuro))

out.append('\n=== FIC + KU-RO tablets ===')
out.append('count: ' + str(len(fic_kuro)))
out.append(repr(fic_kuro))

# Look at HT9a and HT11a (both have GRA + KU-RO likely)
for key in gra_kuro[:5]:
    out.append('\n\n=== ' + key + ' transliteratedWords ===')
    out.append(repr(data[key]['transliteratedWords']))

# Also let's see what tokens look like numerically
out.append('\n\n=== Sample tokens (numeric-looking) ===')
nums = []
fracs = []
for t in all_tokens:
    try:
        float(t)
        nums.append(t)
    except ValueError:
        # fractional?
        if any(c in t for c in '/.JK'):  # fractional signs
            fracs.append(t)
out.append('Numeric tokens count: ' + str(len(nums)))
out.append('Numeric sample: ' + repr(sorted(nums, key=lambda x: float(x))[:50]))
out.append('Largest numbers: ' + repr(sorted(nums, key=lambda x: float(x))[-30:]))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_gra_kuro_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))

print('GRA+KU-RO:', len(gra_kuro), 'OLE+KU-RO:', len(ole_kuro), 'VIN+KU-RO:', len(vin_kuro), 'FIC+KU-RO:', len(fic_kuro))
