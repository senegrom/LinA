"""Quick inspect of inscriptions.json fields."""
import json
import io
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
print('total entries:', len(data))
# Sample fields
sample_count = 0
for tid, rec in data.items():
    if isinstance(rec, dict):
        print('---', tid, '---')
        print('keys:', list(rec.keys()))
        print('support:', rec.get('support'))
        print('site:', rec.get('site'))
        print('findSpot:', rec.get('findSpot'))
        print('findspot:', rec.get('findspot'))
        print('transliteratedWords (first 10):', (rec.get('transliteratedWords') or [])[:10])
        sample_count += 1
        if sample_count >= 3:
            break

# Confirm presence of key tokens
print('\n-- Probe tokens --')
import re
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
target_tokens = {'I-DA', 'SI-PI-KI', 'DU-RE-ZA-SE', 'QE-SI-ZU-E', 'SA-MI-DA-E',
                 'DA-I-PI-TA', 'PU2', 'PU₂', 'NU-RO', 'RE-JA', 'A-NE',
                 '*28B-NU-MA-RE', 'ME', 'I-JA', 'SA-SA-RA-ME', 'I-SE',
                 'SI-TE', 'KA-DI', 'I-PI-NA-MI-NA', 'JA-JA', 'JA-SI', 'I-DA-MA-TE'}

# Search for these tokens
found = {t: [] for t in target_tokens}
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if s in target_tokens:
            found[s].append(tid)

for t in sorted(target_tokens):
    print(f'  {t}: {len(found[t])} attestations')
