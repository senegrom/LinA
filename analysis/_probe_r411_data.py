import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

d = json.load(open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', encoding='utf-8'))
print('records', len(d))
ks = list(d.keys())[:5]
for k in ks:
    r = d[k]
    if isinstance(r, dict):
        print('---', k, sorted(r.keys()))
        print('   support:', repr(r.get('support')))
        print('   tw[:12]:', (r.get('transliteratedWords') or [])[:12])

# Check for any Linear B data file
import os
for p in ['E:/OneDrive/Coding/LinA/data/linear_b_corpus.json',
          'E:/OneDrive/Coding/LinA/data/linb.json']:
    print('exists', p, os.path.exists(p))
