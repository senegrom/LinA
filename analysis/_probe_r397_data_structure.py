"""Probe LinA corpus data structure for R397 arithmetic verification."""
import json

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

out_lines = []
out_lines.append('TYPE: ' + type(data).__name__)
if isinstance(data, dict):
    out_lines.append('TOP KEYS COUNT: ' + str(len(data)))
    out_lines.append('TOP KEYS SAMPLE: ' + repr(list(data.keys())[:30]))
    first_key = list(data.keys())[0]
    out_lines.append('FIRST KEY: ' + first_key)
    out_lines.append('FIRST VAL KEYS: ' + repr(list(data[first_key].keys())))
    out_lines.append('SAMPLE HT1 FULL:')
    out_lines.append(json.dumps(data[first_key], indent=2, ensure_ascii=False))

# Search for known HT 85a (canonical KU-RO + GRA test)
for key in ['HT85a', 'HT85', 'HT 85a']:
    if key in data:
        out_lines.append('\n=== ' + key + ' ===')
        out_lines.append(json.dumps(data[key], indent=2, ensure_ascii=False))
        break

# Search for all KU-RO tablets
out_lines.append('\n\n=== TABLETS CONTAINING KU-RO ===')
kuro_tablets = []
for key, val in data.items():
    inscr_str = json.dumps(val, ensure_ascii=False)
    if 'KU-RO' in inscr_str or 'ku-ro' in inscr_str:
        kuro_tablets.append(key)
out_lines.append('KU-RO tablet count: ' + str(len(kuro_tablets)))
out_lines.append('KU-RO tablets: ' + repr(kuro_tablets))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_data_structure_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines))

print('Wrote probe output. KU-RO tablet count:', len(kuro_tablets))
