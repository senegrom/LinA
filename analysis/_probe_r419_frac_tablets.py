"""Probe: which KU-RO tablets carry fraction glyphs in line items AND/OR total,
and what the whole-number residual looks like (which constrains fraction sum).

For each KU-RO section, compute:
  W_items = sum of integer parts of line items
  F_items = multiset of fraction glyphs in line items
  W_kuro  = integer part of KU-RO total
  F_kuro  = fraction glyphs on KU-RO total
The arithmetic constraint is:
  W_items + sum(value(f) for f in F_items) == W_kuro + sum(value(f) for f in F_kuro)
=> sum(value f in F_items) - sum(value f in F_kuro) == (W_kuro - W_items)
The RHS is an exact integer-difference observable independent of fraction values.
"""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'E:/OneDrive/Coding/LinA/analysis')

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.load(open(CORPUS, encoding='utf-8'))

FRAC_LO = 0x10740
FRAC_HI = 0x10755
DAMAGE = '\U0001076b'


def is_frac_glyph(t):
    return isinstance(t, str) and t != '' and all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)


def is_int_tok(t):
    if not isinstance(t, str):
        return False
    try:
        int(t)
        return True
    except ValueError:
        return False


def split_lines_words(words):
    lines = []
    cur = []
    for t in words:
        if t == '\n':
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


# Use the RAW glyph stream 'words' for KU-RO detection we need the syllabic KU-RO
# glyph. KU-RO in raw = 𐘙𐘑? Let's instead align: use transliteratedWords for
# structure (has 'KU-RO') and words for fraction glyphs, positionally parallel.
n_frac_sections = 0
examples = []
for kk, vv in d.items():
    tlw = vv.get('transliteratedWords', [])
    wds = vv.get('words', [])
    if 'KU-RO' not in tlw or len(tlw) != len(wds):
        continue
    # build parallel lines
    lt = split_lines_words(tlw)
    lw = split_lines_words(wds)
    if len(lt) != len(lw):
        continue
    # find KU-RO lines
    for li, line in enumerate(lt):
        if not line or line[0] != 'KU-RO':
            continue
        # does this tablet have ANY fraction glyph?
        has_frac = any(is_frac_glyph(t) for t in wds)
        if not has_frac:
            continue
        n_frac_sections += 1
        if len(examples) < 12:
            examples.append((kk, li, lt, lw))
        break

print('KU-RO sections (1 per tablet) with >=1 fraction glyph somewhere:', n_frac_sections)
print()
for kk, li, lt, lw in examples[:12]:
    print('=== {}  (KU-RO at line {})'.format(kk, li))
    for j, (dt, dw) in enumerate(zip(lt, lw)):
        fr = [t for t in dw if is_frac_glyph(t)]
        mark = ' <<KURO' if dt and dt[0] == 'KU-RO' else ''
        print('   L{:<2} dec={!s:40} fracglyphs={}{}'.format(j, dt, fr, mark))
    print()
