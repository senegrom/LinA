"""Probe coverage: how many KU-RO tablets carry fraction glyphs, and how many
are lost to the strict parallel-length gate? Quantify what we can/can't use."""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
d = json.load(open(CORPUS, encoding='utf-8'))

FRAC_LO = 0x10740
FRAC_HI = 0x10755


def is_frac_glyph(t):
    return isinstance(t, str) and t != '' and all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)


def split_lines(s):
    lines, cur = [], []
    for t in s:
        if t == '\n':
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


kuro_tablets = 0
kuro_with_frac_anywhere = 0
len_mismatch_token = 0
len_mismatch_line = 0
usable = 0
lost_examples = []
for kk, vv in d.items():
    tlw = vv.get('transliteratedWords', [])
    if 'KU-RO' not in tlw:
        continue
    kuro_tablets += 1
    wds = vv.get('words', [])
    has_frac = any(is_frac_glyph(t) for t in wds)
    if not has_frac:
        continue
    kuro_with_frac_anywhere += 1
    if len(tlw) != len(wds):
        len_mismatch_token += 1
        lost_examples.append((kk, 'token-len', len(tlw), len(wds)))
        continue
    if len(split_lines(tlw)) != len(split_lines(wds)):
        len_mismatch_line += 1
        lost_examples.append((kk, 'line-len', len(split_lines(tlw)), len(split_lines(wds))))
        continue
    usable += 1

print('KU-RO tablets total                        :', kuro_tablets)
print('  ...carrying >=1 fraction glyph anywhere  :', kuro_with_frac_anywhere)
print('  ...LOST to token-length mismatch          :', len_mismatch_token)
print('  ...LOST to line-count mismatch            :', len_mismatch_line)
print('  ...USABLE (parallel arrays aligned)       :', usable)
print()
print('Lost tablets (would-be fraction constraints we cannot align):')
for kk, why, a, b in lost_examples:
    print('  {:<16} {:<10} {} vs {}'.format(kk, why, a, b))
