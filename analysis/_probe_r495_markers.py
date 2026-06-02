"""R495 probe: learn how dividers / line-breaks / section-markers are encoded
in the lineara.xyz records BEFORE building the layout-grammar analysis.

We inspect, across the corpus:
  1. The exact set of "marker-like" tokens in transliteratedWords / words
     (the word-divider U+10101, the bare '\n', and any other punctuation glyphs).
  2. Whether the divider is a STANDALONE list token or EMBEDDED inside a glyph
     string (encoding subtlety the task warns about).
  3. The full Unicode-codepoint inventory that appears in the `words` glyph
     field, bucketed by Unicode block, so we can identify every Linear-A
     "punctuation"/"number" codepoint (U+10100..U+1013F etc.).
  4. The relationship between `transcription` (raw glyph stream w/ physical line
     breaks) and the tokenised `words` list (which interleaves '\n' tokens).
  5. A handful of full records printed glyph+translit side by side.
"""
import io
import json
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    raw = json.load(f)

WD = "\U00010101"  # 𐄁 LINEAR A SIGN AB001? no -> AEGEAN WORD SEPARATOR LINE

print("type(raw)=", type(raw).__name__, "len=", len(raw))
print("WD codepoint:", hex(ord(WD)), unicodedata.name(WD, "<no name>"))
print()

# ---------------------------------------------------------------------------
# 1. marker-like tokens in transliteratedWords across the whole corpus.
#    A "marker-like" token = not a normal A-Z syllabic string; specifically
#    a token that is exactly the divider, exactly '\n', or contains the
#    divider codepoint, or is some other short punctuation.
# ---------------------------------------------------------------------------
translit_marker = Counter()
words_marker = Counter()
standalone_div = 0
embedded_div = 0           # divider codepoint inside a longer translit token
embedded_div_examples = []
newline_token = 0
records_with_translit = 0
records_with_words = 0

for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords")
    wd = rec.get("words")
    if isinstance(tw, list):
        records_with_translit += 1
        for t in tw:
            s = str(t)
            if s == "\n":
                newline_token += 1
                translit_marker["<NL>"] += 1
            elif s == WD or s.strip() == WD:
                standalone_div += 1
                translit_marker["<WD-standalone>"] += 1
            elif WD in s:
                embedded_div += 1
                translit_marker["<WD-embedded>"] += 1
                if len(embedded_div_examples) < 25:
                    embedded_div_examples.append((iid, s))
    if isinstance(wd, list):
        records_with_words += 1
        for t in wd:
            s = str(t)
            if s == "\n":
                words_marker["<NL>"] += 1
            elif s == WD or s.strip() == WD:
                words_marker["<WD-standalone>"] += 1
            elif WD in s:
                words_marker["<WD-embedded>"] += 1

print("records with transliteratedWords list:", records_with_translit)
print("records with words list:", records_with_words)
print()
print("transliteratedWords marker counts:", dict(translit_marker))
print("words(glyph)        marker counts:", dict(words_marker))
print()
print("standalone divider tokens:", standalone_div, " embedded-divider translit tokens:", embedded_div)
print("bare-newline tokens:", newline_token)
if embedded_div_examples:
    print("EMBEDDED-divider examples (iid, token):")
    for iid, s in embedded_div_examples:
        print("   ", iid, repr(s))
print()

# ---------------------------------------------------------------------------
# 2. Full codepoint inventory of the `words` glyph field, by Unicode block.
#    We want to find every non-syllabogram codepoint (separators, fractions,
#    numbers) that occurs.
# ---------------------------------------------------------------------------
def block(cp):
    if 0x10600 <= cp <= 0x1077F:
        return "LinearA(10600-1077F)"
    if 0x10100 <= cp <= 0x1013F:
        return "AegeanNumbers(10100-1013F)"
    if 0x10000 <= cp <= 0x100FF:
        return "LinearB(10000-100FF)"
    if cp == 0x0A:
        return "ASCII-newline"
    if cp < 0x80:
        return "ASCII(%r)" % chr(cp)
    return "OTHER"

cp_counter = Counter()
block_counter = Counter()
# only count codepoints that are NOT in the main Linear A syllabogram region
nonsyllabic_cp = Counter()
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    wd = rec.get("words")
    if not isinstance(wd, list):
        continue
    for t in wd:
        for ch in str(t):
            cp = ord(ch)
            cp_counter[cp] += 1
            block_counter[block(cp)] += 1
            if not (0x10600 <= cp <= 0x1077F):
                nonsyllabic_cp[cp] += 1

print("=== codepoint blocks present in `words` glyph field ===")
for b, n in block_counter.most_common():
    print(f"  {n:>8d}  {b}")
print()
print("=== NON-syllabogram codepoints in `words` (separators/numbers/etc), top 60 ===")
for cp, n in nonsyllabic_cp.most_common(60):
    try:
        name = unicodedata.name(chr(cp))
    except ValueError:
        name = "<no name>"
    glyph = chr(cp) if cp != 0x0A else "\\n"
    print(f"  {n:>7d}  U+{cp:05X}  {glyph!s:<3} {name}")
print()

# ---------------------------------------------------------------------------
# 3. transcription vs words-list: does the standalone '\n' token in the list
#    correspond to a physical line-break in `transcription`? And does the
#    `transcription` stream contain the divider codepoint embedded in glyphs?
# ---------------------------------------------------------------------------
print("=== transcription field: divider + newline counts (corpus) ===")
tr_div = 0
tr_nl = 0
recs_with_tr = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tr = rec.get("transcription")
    if not isinstance(tr, str):
        continue
    recs_with_tr += 1
    tr_div += tr.count(WD)
    tr_nl += tr.count("\n")
print(f"  records with transcription str: {recs_with_tr}")
print(f"  total divider glyphs in transcription: {tr_div}")
print(f"  total newline chars in transcription:  {tr_nl}")
print()

# ---------------------------------------------------------------------------
# 4. Print a few FULL records (glyph + translit side-by-side token lists).
# ---------------------------------------------------------------------------
def show(iid):
    rec = raw[iid]
    print(f"--- {iid}  site={rec.get('site')!r}  support={rec.get('support')!r}  context={rec.get('context')!r} ---")
    print("  transcription:", repr(rec.get("transcription")))
    print("  parsedInscription:", repr(rec.get("parsedInscription")))
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    print("  translit tokens (%d):" % len(tw))
    for i, t in enumerate(tw):
        g = wd[i] if i < len(wd) else "<none>"
        print(f"     [{i:2d}] translit={str(t)!r:30s} glyph={str(g)!r}")
    print()

for iid in ["HT1", "HT13", "HT31", "ZA1"]:
    if iid in raw:
        show(iid)

# a Phaistos tablet (early) and a roundel and a nodule and a libation vessel
def first_with(pred):
    for iid, rec in raw.items():
        if isinstance(rec, dict) and pred(rec):
            return iid
    return None

ph = first_with(lambda r: (r.get("site") or "") == "Phaistos" and "tablet" in (r.get("support") or "").lower())
roundel = first_with(lambda r: "roundel" in (r.get("support") or "").lower())
nodule = first_with(lambda r: "nodule" in (r.get("support") or "").lower())
vessel = first_with(lambda r: "vessel" in (r.get("support") or "").lower())
print("=== example by support-type ===")
for tag, iid in [("PHAISTOS-tablet", ph), ("ROUNDEL", roundel), ("NODULE", nodule), ("VESSEL", vessel)]:
    print("###", tag, "=", iid)
    if iid:
        show(iid)
