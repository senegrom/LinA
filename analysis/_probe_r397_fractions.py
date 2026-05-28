"""Look for fractional numerals and full KU-RO tablet structures."""
import json

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

kuro_tablets = ['HT9a', 'HT9b', 'HT11a', 'HT11b', 'HT13', 'HT25b', 'HT27a', 'HT39', 'HT40', 'HT46a',
                'HT67', 'HT74', 'HT85a', 'HT88', 'HT89', 'HT94a', 'HT94b', 'HT100', 'HT102', 'HT104',
                'HT109', 'HT110a', 'HT116b', 'HT117a', 'HT118', 'HT119', 'HT122a', 'HT122b',
                'HT123+124a', 'HT123+124b', 'HT127b', 'HT130', 'HT131b', 'PH(?)31a', 'ZA15b']

out = []
for k in kuro_tablets:
    if k not in data:
        out.append(k + ' NOT IN CORPUS')
        continue
    out.append('\n=== ' + k + ' ===')
    out.append('support: ' + data[k].get('support', ''))
    out.append('site: ' + data[k].get('site', ''))
    tw = data[k].get('transliteratedWords', [])
    out.append('translit: ' + repr(tw))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_fractions_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))

print('Done. Wrote details for', len(kuro_tablets), 'KU-RO tablets.')
