"""Probe: learn exact field names + integer encoding (Aegean cps vs decimal).
Confirm additive decode against editor integers. Inspect a few quantified records.
"""
from __future__ import annotations
import json, sys
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

print("type(data) =", type(data).__name__, "  len =", len(data))
keys = list(data.keys())
print("first 5 keys:", keys[:5])

# field names on a sample record
sample = data[keys[0]]
print("\nfields on a record:", sorted(sample.keys()) if isinstance(sample, dict) else type(sample))

# Aegean integer codepoint table (from r468)
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

def is_decimal_str(s):
    return isinstance(s, str) and s.isdecimal() and s != ""

# Find records that have a `words` and `transliteratedWords` field, parallel length
nwords = 0; npar = 0; nmismatch = 0
has_words = Counter()
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    w = rec.get("words"); tw = rec.get("transliteratedWords")
    has_words[("words" in rec, "transliteratedWords" in rec)] += 1
    if w is not None: nwords += 1
    if w is not None and tw is not None:
        npar += 1
        if len(w) != len(tw): nmismatch += 1
print("\nrecords with words:", nwords, " with both words+tw:", npar,
      " length-mismatch:", nmismatch)
print("presence (has_words, has_tw):", dict(has_words))

# ---- Show 6 quantified records: aligned (transliteratedWords, words codepoints) ----
print("\n" + "="*70)
print("SAMPLE QUANTIFIED RECORDS (tw token | words glyph | codepoints)")
print("="*70)
shown = 0
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    w = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
    if len(w) != len(tw) or not tw: continue
    # has at least one decimal-integer token in tw?
    if not any(is_decimal_str(t) for t in tw): continue
    print(f"\n--- {k}  site={rec.get('site')!r} support={rec.get('support')!r}")
    for ti, (tok, gl) in enumerate(zip(tw, w)):
        if tok == "\n":
            continue
        cps = " ".join("U+%05X" % ord(c) for c in gl) if isinstance(gl, str) else repr(gl)
        # decode glyph as integer if all cps are aegean nums (strip damage)
        deco = None
        if isinstance(gl, str):
            bare = gl.replace(DAMAGE, "")
            if bare and all(ord(c) in AEGEAN_NUM for c in bare):
                deco = sum(AEGEAN_NUM[ord(c)] for c in bare)
        flag = ""
        if is_decimal_str(tok):
            flag = "  <DECIMAL-INT tw=%s>" % tok
            if deco is not None:
                flag += " glyph-decode=%d %s" % (deco, "OK" if deco == int(tok) else "MISMATCH!")
            else:
                flag += " glyph NOT-all-aegean-num"
        print("   [%2d] tw=%-10r glyph=%-6r cps=%-30s%s" % (ti, tok, gl, cps, flag))
    shown += 1
    if shown >= 6:
        break

# ---- CORPUS-WIDE additive-decode verification ----
print("\n" + "="*70)
print("CORPUS-WIDE: decimal-int tw token vs Aegean-glyph additive decode")
print("="*70)
n_match = 0; n_mismatch = 0; n_glyph_not_num = 0; n_decimal_tokens = 0
mismatches = []
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    w = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
    if len(w) != len(tw): continue
    for tok, gl in zip(tw, w):
        if not is_decimal_str(tok): continue
        n_decimal_tokens += 1
        if not isinstance(gl, str):
            n_glyph_not_num += 1; continue
        bare = gl.replace(DAMAGE, "")
        if bare and all(ord(c) in AEGEAN_NUM for c in bare):
            deco = sum(AEGEAN_NUM[ord(c)] for c in bare)
            if deco == int(tok):
                n_match += 1
            else:
                n_mismatch += 1
                if len(mismatches) < 25:
                    mismatches.append((k, tok, deco, gl))
        else:
            n_glyph_not_num += 1
print("decimal-int tw tokens:", n_decimal_tokens)
print("  glyph additive-decode == tw int :", n_match)
print("  glyph decode MISMATCH           :", n_mismatch)
print("  glyph not all-Aegean-num        :", n_glyph_not_num)
if mismatches:
    print("\n  sample mismatches (k, tw, glyphdecode, glyph):")
    for m in mismatches:
        print("   ", m[0], "tw=%s decode=%s" % (m[1], m[2]),
              "cps=", " ".join("U+%05X"%ord(c) for c in m[3]))

# ---- What do glyph-not-num tw-decimal tokens look like? (the *NNN / subscript pitfalls?) ----
print("\n" + "="*70)
print("DECIMAL tw tokens whose glyph is NOT all-Aegean-num (inspect for *NNN/subscript)")
print("="*70)
examples = []
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    w = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
    if len(w) != len(tw): continue
    for tok, gl in zip(tw, w):
        if not is_decimal_str(tok): continue
        if not isinstance(gl, str):
            continue
        bare = gl.replace(DAMAGE, "")
        if not (bare and all(ord(c) in AEGEAN_NUM for c in bare)):
            if len(examples) < 30:
                examples.append((k, tok, gl))
for k, tok, gl in examples:
    cps = " ".join("U+%05X"%ord(c) for c in gl)
    print("   %-12s tw=%-6s glyph=%-8r cps=%s" % (k, tok, gl, cps))

# ---- Also check: are there integer glyphs in `words` whose tw is NOT decimal? ----
print("\n" + "="*70)
print("Aegean-num glyphs in words whose tw token is NOT a plain decimal (context)")
print("="*70)
weird = []
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    w = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
    if len(w) != len(tw): continue
    for tok, gl in zip(tw, w):
        if not isinstance(gl, str): continue
        bare = gl.replace(DAMAGE, "")
        if bare and all(ord(c) in AEGEAN_NUM for c in bare):
            if not is_decimal_str(tok):
                if len(weird) < 25:
                    weird.append((k, tok, gl, sum(AEGEAN_NUM[ord(c)] for c in bare)))
for k, tok, gl, dec in weird:
    print("   %-12s glyph-int=%-5d tw=%r" % (k, dec, tok))
print("  (count shown:", len(weird), ")")
