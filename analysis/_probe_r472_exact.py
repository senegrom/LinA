import json, re, sys
from collections import defaultdict
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
data = json.loads(open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', encoding='utf-8').read())
pat = re.compile(r'^(.*?\d)([a-zA-Z]+)$')
sided = defaultdict(dict)
for k, v in data.items():
    if not isinstance(v, dict):
        continue
    m = pat.match(k)
    if m:
        sided[m.group(1)][m.group(2)] = k

exact_ab = []
multi = []
for stem, d in sided.items():
    ks = set(d.keys())
    if ks >= {'a', 'b'} and data[d['a']].get('support') == 'Tablet' and data[d['b']].get('support') == 'Tablet':
        if ks == {'a', 'b'}:
            exact_ab.append(stem)
        else:
            multi.append((stem, sorted(ks)))
print('exact {a,b} two-sided TABLET stems:', len(exact_ab))
print('multi-fragment (a,b + extra) TABLET stems:', len(multi))
for s, ks in multi:
    print('   ', s, ks)
print()
print('HT123/124 ids present:', [k for k in data if 'HT123' in k or 'HT124' in k])
m = pat.match('HT123+124a')
print('stem detected for HT123+124a:', m.groups() if m else 'NO MATCH')
# r/v stems both tablet
rv = [stem for stem, d in sided.items() if set(d.keys()) >= {'r', 'v'}
      and data[d['r']].get('support') == 'Tablet' and data[d['v']].get('support') == 'Tablet']
print('r/v two-sided TABLET stems:', rv)
