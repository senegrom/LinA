"""Transliterate the received four-line Linear A message and align it.

Method (order matters, for provenance):
  1. Unicode codepoints -> AB sign numbers (unicodedata names).
  2. AB numbers -> syllabic values via the public Linear B homomorphic
     readings of the shared AB series. Table inlined below; nothing read
     from the experiment directory.
  3. Re-flow: the received line breaks are NOT tablet line breaks, so the
     sign stream is reconstructed continuously and re-segmented on the
     genuine dividers (word-separator dot) and numerals.

KEY_DO_NOT_SHOW.md was not opened.
"""

import unicodedata

MSG = [
    "\U00010641\U0001063E\U0001062D\U00010603\U00010101\U00010638\U00010601\U00010101\U00010609\U0001063B",
    "\U00010605\U00010624\U00010101\U00010609\U00010632\U00010107\U0001063B\U00010639\U00010107\U00010642",
    "\U00010634\U00010615\U00010107\U00010641\U00010618\U00010107\U00010642\U00010630\U0001062F\U00010107\U00010639",
    "\U00010636\U00010641\U00010107\U00010609\U00010606\U0001063B\U00010107\U0001063B\U00010618\U00010633",
]

# AB series -> syllabic value (public Linear B readings of the shared signs)
AB = {
    2: "ro", 4: "te", 6: "na", 7: "di", 10: "u", 23: "mu", 26: "ru",
    41: "si", 53: "ri", 55: "nu", 56: "pa3", 58: "su", 59: "ta", 60: "ra",
    65: "ju", 67: "ki", 69: "tu", 73: "mi", 77: "ka", 80: "ma", 81: "ku",
}

SEP_DOT = "\U00010101"   # genuine Linear A word divider
NUM_ONE = "\U00010107"   # AEGEAN NUMBER ONE -- a numeral, not a divider

OUT = []
w = OUT.append


def ab_of(ch):
    n = unicodedata.name(ch)
    assert n.startswith("LINEAR A SIGN AB"), n
    return int(n[len("LINEAR A SIGN AB"):].split()[0])


def val(ch):
    return AB[ab_of(ch)]


# ---- 1. flatten: discard the artificial line breaks -------------------------
stream = "".join(MSG)

# ---- 2. segment on dividers and numerals -----------------------------------
units, cur = [], []
for ch in stream:
    if ch == SEP_DOT:
        if cur:
            units.append(("word", "".join(cur)))
        cur = []
        units.append(("div", None))
    elif ch == NUM_ONE:
        if cur:
            units.append(("word", "".join(cur)))
        cur = []
        units.append(("num", 1))
    else:
        cur.append(ch)
if cur:
    units.append(("word", "".join(cur)))

w("=" * 74)
w("TRANSLITERATION  (AB numbers -> Linear B syllabic values)")
w("=" * 74)
w("")
w("  sign    AB     value")
seen = {}
for ch in stream:
    if ch in (SEP_DOT, NUM_ONE):
        continue
    seen.setdefault(ab_of(ch), val(ch))
for n in sorted(seen):
    w("  U+%05X  AB%03d   %s" % (0x10600 + 0, n, seen[n]))

w("")
w("=" * 74)
w("CONTINUOUS READING  (received line breaks discarded)")
w("=" * 74)
w("")
parts = []
for kind, payload in units:
    if kind == "word":
        parts.append("-".join(val(c) for c in payload).upper().replace("PA3", "PA₃"))
    elif kind == "div":
        parts.append("·")
    else:
        parts.append("1")
w("  " + " ".join(parts))

w("")
w("=" * 74)
w("STRUCTURAL PARSE")
w("=" * 74)
w("")
words = [p for p in parts if p not in ("·", "1")]
header = words[:3]
entries = words[3:]
w("HEADER (3 words, separated by genuine word dividers ·):")
for x in header:
    w("    %s" % x)
w("")
w("ENTRY LIST (each name followed by numeral 1):")
for i, x in enumerate(entries, 1):
    tail = " 1" if i < len(entries) else "  <-- no numeral: text cut here"
    w("    %2d. %-16s%s" % (i, x, tail))

w("")
w("=" * 74)
w("WHERE THE RECEIVED LINE BREAKS FELL")
w("=" * 74)
w("")
w("The message was re-flowed to ~10 codepoints per line, which splits")
w("words across line ends. Words broken by the re-flow:")
w("    line 1/2 :  U-MI  +  NA-SI   ->  U-MI-NA-SI")
w("    line 2/3 :  KU    +  RA-MU   ->  KU-RA-MU")
w("    line 3/4 :  TU    +  JU-MA   ->  TU-JU-MA")
w("")
w("So the four received lines are NOT the tablet's lines. Any analysis")
w("that treats them as records will mis-segment three of the entries.")

with open("decode_msg_align_results.txt", "w", encoding="utf-8") as fh:
    fh.write("\n".join(OUT) + "\n")

print("wrote decode_msg_align_results.txt (%d lines)" % len(OUT))
