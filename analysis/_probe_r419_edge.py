"""Probe edge cases: HT123+124a L7 '≈ ¹⁄₆' w/o fraction glyph; the X/'.3' glyph;
and confirm integer tokens parse. Also list which decimal-fraction tokens never
correspond to a fraction-block glyph (i.e. editorial-only)."""
import json
import sys
import collections

sys.stdout.reconfigure(encoding='utf-8')
CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.load(open(CORPUS, encoding='utf-8'))

FRAC_LO = 0x10740
FRAC_HI = 0x10755


def is_frac_glyph(t):
    return isinstance(t, str) and t != '' and all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)


# HT123+124a raw around L7
v = d['HT123+124a']
print('HT123+124a transliteratedWords around *308 4 1/6:')
tlw = v['transliteratedWords']
wds = v['words']
for i, (a, b) in enumerate(zip(tlw, wds)):
    if a in ('≈ ¹⁄₆',) or (b and any(ch in b for ch in '𐝅𐝀')):
        cps = ' '.join('U+{:05X}'.format(ord(c)) for c in b) if isinstance(b, str) else ''
        print('  idx', i, 'dec=', repr(a), 'raw=', repr(b), cps)

print()
# Which decimal-fraction-ish tokens appear with NO frac-block glyph partner?
dec_with_glyph = collections.Counter()
dec_without_glyph = collections.Counter()
for kk, vv in d.items():
    tlw = vv.get('transliteratedWords', [])
    wds = vv.get('words', [])
    if len(tlw) != len(wds):
        continue
    for a, b in zip(tlw, wds):
        if not isinstance(a, str):
            continue
        looks_frac = ('⁄' in a) or a in ('double mina', '.3', '13/20', '1/2') or ('/' in a)
        if not looks_frac:
            continue
        if is_frac_glyph(b):
            dec_with_glyph[a] += 1
        else:
            dec_without_glyph[a] += 1

print('Decimal-fraction tokens WITH a frac-block glyph partner:')
for t, c in dec_with_glyph.most_common():
    print('  {:5d}  {!r}'.format(c, t))
print()
print('Decimal-fraction tokens WITHOUT a frac-block glyph partner (editorial / other glyph):')
for t, c in dec_without_glyph.most_common():
    print('  {:5d}  {!r}'.format(c, t))
