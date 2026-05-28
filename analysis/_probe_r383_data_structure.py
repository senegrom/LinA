"""Probe data structure for r383."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
print('Total inscriptions:', len(data))
sample_tids = list(data.keys())[:5]
for tid in sample_tids:
    rec = data[tid]
    if isinstance(rec, dict):
        print(f'--- {tid} ---')
        print('  site:', rec.get('site'))
        print('  support:', rec.get('support'))
        print('  findspot:', rec.get('findspot'))
        print('  transliteratedWords:', rec.get('transliteratedWords'))
