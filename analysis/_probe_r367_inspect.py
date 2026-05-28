"""Inspect inscription record structure for R367."""
import json
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json',
          'r', encoding='utf-8') as f:
    data = json.load(f)

keys = list(data.keys())[:5]
for k in keys:
    print('=== ', k, ' ===')
    rec = data[k]
    if isinstance(rec, dict):
        for kk, vv in rec.items():
            if kk == 'transliteratedWords':
                print(' ', kk, ': (', len(vv) if vv else 0, 'items)',
                      vv[:6] if vv else None)
            else:
                print(' ', kk, ':', repr(vv)[:160])
    print()

# Find one with 'site' field
print('Looking at distinct field names across 200 records:')
field_names = set()
for k in list(data.keys())[:200]:
    rec = data[k]
    if isinstance(rec, dict):
        for kk in rec.keys():
            field_names.add(kk)
print(sorted(field_names))

# Sample one with site info
print()
print('Looking for HT record:')
for k, rec in data.items():
    if isinstance(rec, dict) and 'HT' in str(k):
        for kk, vv in rec.items():
            if kk == 'transliteratedWords':
                print(' ', kk, ': (', len(vv) if vv else 0, 'items)',
                      vv[:10] if vv else None)
            else:
                print(' ', kk, ':', repr(vv)[:160])
        print()
        break
