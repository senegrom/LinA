"""Probe: inspect corpus structure and fraction-glyph representation."""
import json
import collections
import sys

sys.stdout.reconfigure(encoding='utf-8')

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.load(open(CORPUS, encoding='utf-8'))
print('entries', len(d))
k = next(iter(d))
print('sample key:', k)
print('keys of entry:', list(d[k].keys()))
print()
# find a tablet with KU-RO and fractions to see token forms
for kk, vv in d.items():
    tw = vv.get('transliteratedWords', [])
    if 'KU-RO' in tw and any(('⁄' in str(t)) for t in tw):
        print('=== example tablet with KU-RO + fraction:', kk)
        print(repr(tw[:60]))
        break

print()
# Collect all tokens that look like fractions (contain U+2044 fraction slash,
# or subscript/superscript digits, or are non-ASCII single glyphs near numbers)
FRACTION_SLASH = '⁄'
frac_counter = collections.Counter()
for kk, vv in d.items():
    tw = vv.get('transliteratedWords', [])
    for t in tw:
        if not isinstance(t, str):
            continue
        if FRACTION_SLASH in t:
            frac_counter[t] += 1
print('Tokens containing fraction slash U+2044 (top 40):')
for t, c in frac_counter.most_common(40):
    print('  {:5d}  {!r}'.format(c, t))
