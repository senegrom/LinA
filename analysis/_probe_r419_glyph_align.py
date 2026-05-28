"""Probe: align raw fraction glyphs (words) with decimal forms (translatedWords).

For each tablet, walk transliteratedWords (decimal) and words (raw glyphs) which
should be positionally parallel, and build a map raw-glyph -> set(decimal-token).
Also report the Linear A fraction block U+10740..U+10755 inventory & the
conventional Younger/Unicode metrogram letters (J E F K L etc.).
"""
import json
import collections
import sys
import unicodedata

sys.stdout.reconfigure(encoding='utf-8')

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.load(open(CORPUS, encoding='utf-8'))

# Linear A fraction sign block per Unicode: U+10740..U+10755 (LINEAR A SIGN A701..A726 region)
FRAC_BLOCK_LO = 0x10740
FRAC_BLOCK_HI = 0x10755

glyph_to_decimal = collections.defaultdict(collections.Counter)
glyph_freq = collections.Counter()

# Walk parallel arrays. transliteratedWords and words have same length? check.
mismatched = 0
for kk, vv in d.items():
    tlw = vv.get('transliteratedWords', [])
    wds = vv.get('words', [])
    if len(tlw) != len(wds):
        mismatched += 1
        continue
    for dec, raw in zip(tlw, wds):
        if not isinstance(raw, str):
            continue
        # is raw a single fraction-block glyph (or composed of them)?
        if all(FRAC_BLOCK_LO <= ord(c) <= FRAC_BLOCK_HI for c in raw) and raw:
            glyph_freq[raw] += 1
            glyph_to_decimal[raw][dec] += 1

print('tablets with len(transliteratedWords)!=len(words):', mismatched, 'of', len(d))
print()
print('RAW FRACTION GLYPH  ->  DECIMAL interpretation(s) used by lineara.xyz')
print('=' * 70)
for g, c in glyph_freq.most_common():
    cps = ' '.join('U+{:05X}'.format(ord(ch)) for ch in g)
    try:
        names = ' / '.join(unicodedata.name(ch) for ch in g)
    except ValueError:
        names = '?'
    decs = glyph_to_decimal[g].most_common()
    print('  {!r:8}  [{}]  freq={}'.format(g, cps, c))
    print('       unicode-name: {}'.format(names))
    print('       decimal forms: {}'.format(decs))
