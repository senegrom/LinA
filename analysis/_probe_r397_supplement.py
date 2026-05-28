"""Check supplement.json and confirm parsing strategy for line-item parsing."""
import json

# Supplement
with open('E:/OneDrive/Coding/LinA/data/lineara2-inscriptions/supplement.json', encoding='utf-8') as f:
    supp = json.load(f)

out = []
out.append('SUPPLEMENT type: ' + type(supp).__name__)
if isinstance(supp, dict):
    out.append('SUPPLEMENT count: ' + str(len(supp)))
    out.append('SUPPLEMENT keys sample: ' + repr(list(supp.keys())[:20]))
    k0 = list(supp.keys())[0]
    out.append('First entry: ' + json.dumps(supp[k0], indent=2, ensure_ascii=False)[:1500])

# Check HT 85a parsing manually
path = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

# Test parser logic on HT85a
tw = data['HT85a']['transliteratedWords']

# Strategy: split by newlines, each line is (PN/logogram) + (number + fraction). KU-RO line has the total.
lines = []
cur = []
for t in tw:
    if t == '\n':
        if cur:
            lines.append(cur)
            cur = []
    else:
        cur.append(t)
if cur:
    lines.append(cur)

out.append('\n\nHT85a lines:')
for ln in lines:
    out.append(repr(ln))

# How to parse a number?
# 12 -> 12
# 5 ¹⁄₂ -> 5.5
# .3 -> small fraction marker
# 13/20 -> 13/20
# ≈ ¹⁄₆ -> 1/6 approx

FRAC = {
    '¹⁄₂': 0.5, '¹⁄₃': 1.0/3, '¹⁄₄': 0.25, '¹⁄₅': 0.2, '¹⁄₆': 1.0/6, '¹⁄₈': 0.125, '¹⁄₁₆': 1.0/16,
    '²⁄₃': 2.0/3, '³⁄₄': 0.75, '³⁄₈': 0.375, '⁵⁄₈': 0.625,
    '≈ ¹⁄₄': 0.25, '≈ ¹⁄₆': 1.0/6,
    '13/20': 13.0/20, '1/2': 0.5,
    '.3': 0.3,
}

# Test parse HT85a line items
def parse_qty(tokens):
    """Take a list of remaining tokens after the PN; return numeric value or None."""
    total = 0.0
    has_value = False
    for t in tokens:
        if t in FRAC:
            total += FRAC[t]
            has_value = True
            continue
        try:
            total += float(t)
            has_value = True
        except ValueError:
            pass  # skip non-numeric (commodity logograms, dividers)
    return total if has_value else None

# Find each line item: lines split as (label tokens) + (numeric)
# Strategy: scan tokens after KU-RO and before KU-RO etc.
# For HT85a: lines are [PN, qty] mostly
# Last KU-RO line: ['KU-RO', '66']
# Sum line-items: 12+12+6+24+5+3+4 = 66

out.append('\n\nHT85a line totals:')
for ln in lines:
    qty = parse_qty(ln)
    out.append('  line=' + repr(ln) + ' qty=' + str(qty))

# Try HT9a (has VIN as commodity at top)
tw = data['HT9a']['transliteratedWords']
lines = []
cur = []
for t in tw:
    if t == '\n':
        if cur:
            lines.append(cur)
            cur = []
    else:
        cur.append(t)
if cur:
    lines.append(cur)
out.append('\n\nHT9a lines:')
for ln in lines:
    qty = parse_qty(ln)
    out.append('  ' + repr(ln) + ' qty=' + str(qty))

# HT102 — KA-PA header, then GRA / GRA+PA entries
tw = data['HT102']['transliteratedWords']
lines = []
cur = []
for t in tw:
    if t == '\n':
        if cur:
            lines.append(cur)
            cur = []
    else:
        cur.append(t)
if cur:
    lines.append(cur)
out.append('\n\nHT102 lines:')
for ln in lines:
    qty = parse_qty(ln)
    out.append('  ' + repr(ln) + ' qty=' + str(qty))

with open('E:/OneDrive/Coding/LinA/analysis/_probe_r397_supplement_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Done')
