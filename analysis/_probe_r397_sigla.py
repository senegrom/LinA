"""Probe Linear A sigla and section dividers."""
import json
import unicodedata

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

# Check what \U0001076b looks like
sigla = '\U0001076b'
out = []
out.append('Sigla 1076b: ' + repr(sigla))
out.append('  unicode name: ' + unicodedata.name(sigla, '?'))

# Frequency of this in transliteratedWords
freq = 0
tablets_with = 0
for k, v in data.items():
    tw = v.get('transliteratedWords', [])
    if sigla in tw:
        tablets_with += 1
        freq += tw.count(sigla)
out.append('Tablets containing 1076b: ' + str(tablets_with))
out.append('Total occurrences: ' + str(freq))

# Check KI-RO frequency in KU-RO tablets
kuro_tablets = [k for k, v in data.items() if 'KU-RO' in v.get('transliteratedWords', [])]
out.append('\nKU-RO tablets with KI-RO too:')
for k in kuro_tablets:
    tw = data[k].get('transliteratedWords', [])
    if 'KI-RO' in tw:
        out.append('  ' + k + ' has KI-RO at index(es): ' + repr([i for i, t in enumerate(tw) if t == 'KI-RO']))

# Check PO-TO-KU-RO occurrences
out.append('\nPO-TO-KU-RO occurrences:')
for k, v in data.items():
    tw = v.get('transliteratedWords', [])
    if 'PO-TO-KU-RO' in tw:
        out.append('  ' + k + ': ' + repr(tw))

# How many bullet-1076b tablets actually have parseable line items?
# Let's check a few specific ones
for k in ['HT67', 'HT74', 'HT46a', 'HT109', 'HT130']:
    out.append('\n' + k + ' translit:')
    out.append('  ' + repr(data[k].get('transliteratedWords', [])))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_sigla_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Done')
