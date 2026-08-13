"""Decode the four-line Linear A message received in-session.

Pure Unicode work: no corpus, no protocol files consulted.
Writes results to decode_msg_results.txt (UTF-8) -- never prints glyphs to
the Windows console, which cannot encode plane-1 characters.
"""

import unicodedata
from collections import Counter

MSG = [
    "\U00010641\U0001063E\U0001062D\U00010603\U00010101\U00010638\U00010601\U00010101\U00010609\U0001063B",
    "\U00010605\U00010624\U00010101\U00010609\U00010632\U00010107\U0001063B\U00010639\U00010107\U00010642",
    "\U00010634\U00010615\U00010107\U00010641\U00010618\U00010107\U00010642\U00010630\U0001062F\U00010107\U00010639",
    "\U00010636\U00010641\U00010107\U00010609\U00010606\U0001063B\U00010107\U0001063B\U00010618\U00010633",
]

OUT = []


def w(s=""):
    OUT.append(s)


def name(ch):
    try:
        return unicodedata.name(ch)
    except ValueError:
        return "<unnamed U+%04X>" % ord(ch)


def short(ch):
    """Strip the 'LINEAR A SIGN ' prefix down to e.g. 'AB041 SI'."""
    n = name(ch)
    for pfx in ("LINEAR A SIGN ", "AEGEAN "):
        if n.startswith(pfx):
            return n[len(pfx):]
    return n


SEP_DOT = "\U00010101"   # AEGEAN WORD SEPARATOR DOT
SEP_ONE = "\U00010107"   # AEGEAN NUMBER ONE

w("=" * 72)
w("PER-SIGN DECODE")
w("=" * 72)
for i, line in enumerate(MSG, 1):
    w("")
    w("LINE %d  (%d codepoints)" % (i, len(line)))
    for j, ch in enumerate(line):
        w("  %2d  U+%05X  %s" % (j, ord(ch), name(ch)))

w("")
w("=" * 72)
w("TOKENISATION")
w("=" * 72)
w("")
w("Two distinct separators appear: U+10101 (word-separator dot) and")
w("U+10107 (AEGEAN NUMBER ONE). Splitting on BOTH:")
w("")
all_tokens = []
for i, line in enumerate(MSG, 1):
    toks = []
    cur = []
    seps = []
    for ch in line:
        if ch in (SEP_DOT, SEP_ONE):
            toks.append("".join(cur))
            cur = []
            seps.append("DOT" if ch == SEP_DOT else "ONE")
        else:
            cur.append(ch)
    toks.append("".join(cur))
    all_tokens.append(toks)
    w("LINE %d:  %d tokens, separators = %s" % (i, len(toks), "/".join(seps)))
    for t in toks:
        w("     [%d] %s" % (len(t), "  ".join(short(c) for c in t)))
    w("")

w("=" * 72)
w("TOKEN-LENGTH PROFILE")
w("=" * 72)
w("")
lens = [len(t) for line in all_tokens for t in line]
w("token lengths in order: %s" % lens)
w("length histogram:       %s" % dict(sorted(Counter(lens).items())))
w("tokens per line:        %s" % [len(l) for l in all_tokens])

w("")
w("=" * 72)
w("SIGN INVENTORY / FREQUENCY")
w("=" * 72)
w("")
signs = [c for line in MSG for c in line if c not in (SEP_DOT, SEP_ONE)]
freq = Counter(signs)
w("total sign tokens (excl. separators): %d" % len(signs))
w("distinct signs:                       %d" % len(freq))
w("type/token ratio:                     %.3f" % (len(freq) / len(signs)))
w("")
for ch, n in freq.most_common():
    w("  %-3d  U+%05X  %s" % (n, ord(ch), short(ch)))

w("")
w("=" * 72)
w("POSITIONAL BEHAVIOUR OF REPEATED SIGNS")
w("=" * 72)
w("")
for ch, n in freq.most_common():
    if n < 2:
        continue
    slots = []
    for li, line in enumerate(all_tokens, 1):
        for ti, tok in enumerate(line):
            for pi, c in enumerate(tok):
                if c == ch:
                    where = "initial" if pi == 0 else (
                        "final" if pi == len(tok) - 1 else "medial")
                    slots.append("L%d.t%d.p%d(%s)" % (li, ti, pi, where))
    w("  %-12s x%d : %s" % (short(ch), n, ", ".join(slots)))

w("")
w("=" * 72)
w("SEPARATOR GRAMMAR")
w("=" * 72)
w("")
w("Per line, which separator type is used:")
for i, line in enumerate(MSG, 1):
    d = line.count(SEP_DOT)
    o = line.count(SEP_ONE)
    w("  LINE %d:  DOT x%d   ONE x%d" % (i, d, o))
w("")
w("-> the two separators are in complementary distribution by line:")
w("   line 1 uses only DOT; lines 2-4 use ONE (line 2 also opens with DOT).")

with open("decode_msg_results.txt", "w", encoding="utf-8") as fh:
    fh.write("\n".join(OUT) + "\n")

print("wrote decode_msg_results.txt (%d lines)" % len(OUT))
