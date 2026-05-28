"""Look at MISMATCH tablets in detail to understand parser limits."""
import json

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

problematic = ['HT110a', 'HT39', 'HT122b', 'HT11a', 'HT118', 'HT127b',
                'HT100', 'HT123+124b', 'HT102', 'HT119', 'HT94a']

out = []
for k in problematic:
    out.append('=== ' + k + ' ===')
    v = data[k]
    tw = v['transliteratedWords']
    pw = v.get('parsedInscription', '')
    out.append('parsedInscription:')
    out.append(pw)
    out.append('translit (line-by-line):')
    cur = []
    for t in tw:
        if t == '\n':
            out.append('  ' + repr(cur))
            cur = []
        else:
            cur.append(t)
    if cur:
        out.append('  ' + repr(cur))
    out.append('')

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_problematics_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Done')
