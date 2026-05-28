"""Probe: do raw Linear A metrogram glyphs survive anywhere, or only decimal forms?

Linear A fraction signs are in Unicode block 'Linear A' U+10600..U+1077F.
The fraction/metrogram signs (Younger/Unicode names) include e.g.:
  U+10760 LINEAR A SIGN A701  ... actually fractions are AB-style.
We look at the 'transcription', 'parsedInscription', 'words' fields for HT9a
and scan for any glyphs in the Linear A Unicode range that are NOT syllabic.
"""
import json
import collections
import sys

sys.stdout.reconfigure(encoding='utf-8')

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.load(open(CORPUS, encoding='utf-8'))

v = d['HT9a']
for field in ('transcription', 'parsedInscription', 'words', 'translatedWords'):
    val = v.get(field)
    print('=== HT9a field:', field)
    print(repr(val)[:800])
    print()

# Scan whole corpus for codepoints in Linear A block and tally those that
# co-occur in a 'numeric/fraction' role.  Print the codepoint inventory.
cp_counter = collections.Counter()
for kk, vv in d.items():
    tw = vv.get('transliteratedWords', [])
    for t in tw:
        if not isinstance(t, str):
            continue
        for ch in t:
            o = ord(ch)
            if 0x10600 <= o <= 0x1077F:
                cp_counter[ch] += 1
print('Linear A block codepoints in transliteratedWords (top 30):')
for ch, c in cp_counter.most_common(30):
    print('  U+{:05X}  {:6d}  name-ish={!r}'.format(ord(ch), c, ch))
