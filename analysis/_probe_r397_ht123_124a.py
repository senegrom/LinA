"""Debug HT123+124a *308 GLOBAL view."""
import json
import sys
sys.path.insert(0, 'E:/OneDrive/Coding/LinA/analysis')
import r397_gra_arithmetic_verification as r397

path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

tw = data['HT123+124a']['transliteratedWords']
lines = r397.split_lines(tw)

buf = []
buf.append('All lines:')
for i, ln in enumerate(lines):
    buf.append('  {} {}'.format(i, repr(ln)))

buf.append('\nKU-RO lines:')
kuro_idx = [i for i, ln in enumerate(lines) if ln and ln[0] == 'KU-RO']
buf.append('  ' + repr(kuro_idx))

buf.append('\nFor each KU-RO, what is the commodity:')
for i in kuro_idx:
    buf.append('  {} {} -> {}'.format(i, repr(lines[i]),
        repr(r397.classify_kuro_section(lines[i]))))

buf.append('\nGLOBAL items for *308 KU-RO:')
target = '*308'
for ln in lines:
    if not ln or ln[0] == 'KU-RO':
        continue
    tag = r397.find_first_commodity_tag(ln)
    norm = r397.normalize_commodity(tag)
    qty = r397.parse_qty(ln)
    buf.append('  {} first tag={} norm={} qty={} match-308={}'.format(
        repr(ln), repr(tag), repr(norm), qty, norm == target))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_ht123_124a_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(buf))
print('Done')
