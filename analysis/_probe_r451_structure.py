"""Probe: understand how raw fraction glyphs (U+10740-10755) sit next to
commodity ideograms in the transliteratedWords / words streams."""
import json
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
FRAC_LO = 0x10740
FRAC_HI = 0x10755
WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"

data = json.load(open(CORPUS, encoding="utf-8"))
print("entries:", len(data))


def is_frac_glyph(t):
    return isinstance(t, str) and t != "" and all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)


def is_int_tok(t):
    if not isinstance(t, str):
        return False
    try:
        int(t.strip())
        return True
    except ValueError:
        return False


# Look at a few inscriptions that have fraction glyphs in words
shown = 0
for kk, vv in data.items():
    tlw = vv.get("transliteratedWords", [])
    wds = vv.get("words", [])
    if len(tlw) != len(wds):
        continue
    has_frac = any(is_frac_glyph(w) for w in wds if isinstance(w, str))
    if not has_frac:
        continue
    if shown >= 6:
        break
    print("=" * 70)
    print("TABLET", kk)
    # print aligned tokens
    for i, (d, r) in enumerate(zip(tlw, wds)):
        dr = repr(d) if isinstance(d, str) else d
        rr = ""
        if isinstance(r, str):
            rr = " ".join("U+{:05X}".format(ord(c)) for c in r) if r and r != "\n" else repr(r)
        flag = ""
        if is_frac_glyph(r):
            flag = " <-- FRAC"
        elif is_int_tok(d):
            flag = " <-- INT"
        print("  [{:3}] dec={!r:30} raw={}{}".format(i, d, rr, flag))
    shown += 1

# Count how often a frac glyph token is preceded (in dec stream) by an int / commodity
print("\n" + "=" * 70)
print("FRACTION TOKEN frequency in 'words' stream:")
tokfreq = Counter()
for kk, vv in data.items():
    wds = vv.get("words", [])
    for w in wds:
        if is_frac_glyph(w):
            tokfreq[w] += 1
for t, c in tokfreq.most_common():
    label = " ".join("U+{:05X}".format(ord(ch)) for ch in t)
    print("  {:20} freq={}".format(label, c))
