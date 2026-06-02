"""R458 self-audit: is the word-divider density difference (early low / late high)
a real scribal-convention signal or a pipeline/encoding artifact?
Check: (1) raw 𐄁 token counts per early vs late tablet; (2) is the divider ever
fused into a glyph string rather than a standalone token; (3) recount density
with denominator = ALL lexical units (tokens+logograms), not just syllabic tokens,
to make sure the early/late gap is not an artifact of the tokens-only denominator."""
import io
import json
import sys
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    raw = json.load(f)

WD = "\U00010101"   # 𐄁

EARLY = {'Phaistos', 'Petras'}
LATE = {'Haghia Triada', 'Khania'}   # tablet-bearing late sites

# 1. Per-group: how is the divider represented in transliteratedWords?
#    count standalone-divider tokens vs dividers embedded in a longer string.
for label, sites in [('EARLY', EARLY), ('LATE', LATE)]:
    standalone = 0
    embedded = 0
    n_tab = 0
    raw_tok = 0          # all non-sep raw tokens
    for iid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get('site') or '').strip() not in sites:
            continue
        if 'tablet' not in (rec.get('support') or '').lower():
            continue
        n_tab += 1
        for t in (rec.get('transliteratedWords') or []):
            s = str(t)
            if s.strip() == WD or s.strip() == '𐄁':
                standalone += 1
            elif WD in s and s.strip() not in (WD,):
                embedded += 1
            if s.strip() and s.strip() != '\n':
                raw_tok += 1
    print(f"{label}: tablets={n_tab}  standalone-divider tokens={standalone}  "
          f"embedded-divider strings={embedded}  raw non-sep tokens={raw_tok}")

print()
# 2. Show 6 early-tablet raw token streams so we can eyeball divider usage.
print("=== sample EARLY tablet token streams (look for 𐄁) ===")
shown = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if (rec.get('site') or '').strip() not in EARLY:
        continue
    if 'tablet' not in (rec.get('support') or '').lower():
        continue
    tw = [str(t).strip() for t in (rec.get('transliteratedWords') or [])
          if str(t).strip() and str(t).strip() != '\n']
    has_wd = any(t == WD or t == '𐄁' for t in tw)
    print(f"  {iid} (divider present={has_wd}): {tw[:18]}")
    shown += 1
    if shown >= 8:
        break

print()
# 3. Cross-check: does the 'parsedInscription' / 'transcription' field show
#    that early tablets actually use the divider sign in the glyph stream?
#    (the divider is U+10101 in the glyph fields too.)
print("=== glyph-field divider counts (transcription) early vs late ===")
for label, sites in [('EARLY', EARLY), ('LATE', LATE)]:
    gl_div = 0
    gl_signs = 0
    for iid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get('site') or '').strip() not in sites:
            continue
        if 'tablet' not in (rec.get('support') or '').lower():
            continue
        tr = rec.get('transcription') or ''
        gl_div += tr.count(WD)
        # count LinA syllabogram glyphs (U+10600-U+1077F region, excluding numbers/divider)
        for ch in tr:
            cp = ord(ch)
            if 0x10600 <= cp <= 0x1073F:   # LinA syllabograms/logograms block (approx)
                gl_signs += 1
    print(f"  {label}: glyph-field dividers={gl_div}  syllabogram-ish glyphs={gl_signs}  "
          f"ratio={gl_div/max(gl_signs,1):.3f}")
