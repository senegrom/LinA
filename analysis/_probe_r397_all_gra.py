"""List ALL GRA-bearing tablets, not just those with KU-RO."""
import json

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

out = []
gra_tablets = []
for key, val in data.items():
    tw = val.get('transliteratedWords', [])
    if any(t == 'GRA' or (isinstance(t, str) and t.startswith('GRA')) for t in tw):
        gra_tablets.append(key)

out.append('GRA-bearing tablets: ' + str(len(gra_tablets)))
out.append(repr(sorted(gra_tablets)))

# Also count tablets with bare numeric line items (general KU-RO arithmetic test scope)
admin_codes = ('HT', 'KH', 'ZA', 'KN', 'PH', 'PE', 'SY')
admin_kuro = []
for key, val in data.items():
    tw = val.get('transliteratedWords', [])
    if 'KU-RO' not in tw:
        continue
    support = val.get('support', '')
    # accept Tablet, Bar, etc.
    site_ok = any(key.upper().startswith(c) for c in admin_codes)
    if site_ok:
        admin_kuro.append(key)
out.append('\nAdmin KU-RO tablets: ' + str(len(admin_kuro)))
out.append(repr(sorted(admin_kuro)))

# Show every KU-RO tablet support type
out.append('\nSupports of KU-RO tablets:')
for key in admin_kuro:
    out.append('  ' + key + ': ' + data[key].get('support', '') + ' / site=' + data[key].get('site', ''))

# Find all numeric-string and fractional tokens
all_toks = set()
for k, v in data.items():
    for t in v.get('transliteratedWords', []):
        all_toks.add(t)

# All non-letter tokens
fractional_or_numeric = []
for t in all_toks:
    # If contains a digit or fraction char
    if any(c.isdigit() for c in t) or any(c in t for c in '¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄./'):
        fractional_or_numeric.append(t)
out.append('\nFractional/numeric tokens (' + str(len(fractional_or_numeric)) + '):')
out.append(repr(sorted(fractional_or_numeric)))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_all_gra_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Done')
