"""R468 probe 2: extract the TRUE LinA fraction-sign glyphs from the 'words'
field and align them with the editor's decimal reading in transliteratedWords.

Discovery from probe 1: the `words` list is a token-parallel mirror of
transliteratedWords, but with the ACTUAL Aegean script codepoints.  Numerals
live around U+10107..U+10133 (Aegean numbers); fraction signs appear to live in
the U+10740..U+1076B / U+1075x region (the Linear A fraction-sign block).

We need:
  (a) the set of distinct fraction-sign codepoints used,
  (b) for each, the editor's decimal reading(s) it lines up with (token-parallel),
  (c) confirm numerals: which codepoints are integers and their values.
"""
import json, sys
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

# Aegean number signs (Linear A/B), per Unicode block 10100-1013F:
#   10107..1010F : units 1..9 ; 10110..10118 : tens ; 10119..10121 hundreds; etc.
# Linear A fraction & measure signs: 10180-101CF region? Actually LinA-specific
# fraction signs were encoded in 10740-107BF (Linear A) -- but those are syllab.
# Let's just EMPIRICALLY bucket codepoints by Unicode block and by whether the
# parallel transliteration token is an integer or a fraction.

def cp_block(ch):
    cp = ord(ch)
    return f"U+{(cp >> 4) << 4:05X}"

# Build token-parallel alignment: for each record, zip words & transliteratedWords.
# They should be the same length (probe 1 showed equal lengths). Verify & align.
frac_glyph_to_reading = defaultdict(Counter)   # glyph-token -> Counter(editor reading)
reading_to_glyph = defaultdict(Counter)
int_glyph_to_val = defaultdict(Counter)
mismatched_lengths = 0
total = 0

FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
def is_frac_reading(t):
    return isinstance(t, str) and any(ch in FRAC_CHARS for ch in t) and not any(c.isalpha() and c.isascii() for c in t)
def is_int(t):
    try:
        int(t); return True
    except: return False

# Aegean numeral codepoints -> integer value (from Unicode names)
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}

for k, v in raw.items():
    words = v.get("words") or []
    tw = v.get("transliteratedWords") or []
    if len(words) != len(tw):
        mismatched_lengths += 1
        continue
    total += 1
    for w, t in zip(words, tw):
        if not isinstance(w, str) or not isinstance(t, str):
            continue
        if is_frac_reading(t):
            frac_glyph_to_reading[w][t] += 1
            reading_to_glyph[t][w] += 1
        elif is_int(t):
            int_glyph_to_val[w][t] += 1

print("Records with token-parallel words==transliteratedWords lengths:", total)
print("Records with MISMATCHED lengths (skipped):", mismatched_lengths)
print()

print("=" * 72)
print("FRACTION GLYPH -> editor reading(s)   [the unknowns we will solve for]")
print("=" * 72)
for glyph, rc in sorted(frac_glyph_to_reading.items(), key=lambda kv: -sum(kv[1].values())):
    cps = " ".join(f"U+{ord(ch):05X}" for ch in glyph)
    total_g = sum(rc.values())
    readings = ", ".join(f"{r!r}x{c}" for r, c in rc.most_common())
    print(f"  glyph {glyph!r:>6}  [{cps:<22}] x{total_g:<4} -> {readings}")
print()
print("Distinct fraction glyphs:", len(frac_glyph_to_reading))
print()

print("=" * 72)
print("EDITOR READING -> glyph(s)   (is the mapping 1-to-1?)")
print("=" * 72)
for reading, gc in sorted(reading_to_glyph.items(), key=lambda kv: -sum(kv[1].values())):
    glyphs = ", ".join(f"{g!r}(U+{ord(g[0]):05X})x{c}" if len(g)==1 else f"{g!r}x{c}" for g, c in gc.most_common())
    print(f"  reading {reading!r:>10} -> {glyphs}")
print()

# Sanity: do integer glyphs decode via AEGEAN_NUM additively to the editor int?
print("=" * 72)
print("INTEGER GLYPH sanity (sample of multi-codepoint integer glyphs)")
print("=" * 72)
shown = 0
for glyph, vc in sorted(int_glyph_to_val.items(), key=lambda kv: -sum(kv[1].values())):
    decoded = sum(AEGEAN_NUM.get(ord(ch), 0) for ch in glyph)
    editor_vals = list(vc.keys())
    match = all(str(decoded) == ev for ev in editor_vals)
    if len(glyph) > 1 or not match:
        cps = " ".join(f"U+{ord(ch):05X}" for ch in glyph)
        print(f"  glyph {glyph!r:>8} [{cps:<30}] decoded={decoded} editor={editor_vals} match={match}")
        shown += 1
        if shown >= 25:
            break
