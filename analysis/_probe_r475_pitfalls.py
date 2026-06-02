"""Probe 2: nail the pitfalls + commodity tagging for the census.
 - Confirm *NNN sign-ids and subscript-digit tokens are NOT isdecimal().
 - Inspect the 5 glyph/editor mismatch tablets.
 - Tally which Aegean powers-of-ten codepoints are actually attested.
 - Survey commodity logograms that carry quantities.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
DAMAGE = "\U0001076b"

# ---- 1. Pitfall check: tokens that LOOK numeric but are sign-ids / subscripts ----
print("="*70)
print("PITFALL AUDIT: tokens with '*' or subscript digits -- are they isdecimal()?")
print("="*70)
star_toks = Counter(); sub_toks = Counter()
SUBS = "₀₁₂₃₄₅₆₇₈₉"
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str): continue
        if t.startswith("*"):
            star_toks[t] += 1
        if any(c in SUBS for c in t):
            sub_toks[t] += 1
print("\n*NNN sign-id tokens (top 20):", star_toks.most_common(20))
print("  any *NNN token .isdecimal()? ->",
      any(t.isdecimal() for t in star_toks))
print("  e.g. '*306'.isdecimal() =", "*306".isdecimal(),
      "  '306'.isdecimal() =", "306".isdecimal())
print("\nsubscript-digit tokens (top 20):", sub_toks.most_common(20))
print("  any subscript token .isdecimal()? ->",
      any(t.isdecimal() for t in sub_toks))
print("  e.g. 'PA₃'.isdecimal() =", "PA₃".isdecimal(),
      "  'RA₂'.isdecimal() =", "RA₂".isdecimal())

# ---- 2. The 5 editor/glyph mismatch tablets ----
print("\n" + "="*70)
print("EDITOR/GLYPH MISMATCH TABLETS (off-by-small; editorial reconstruction)")
print("="*70)
for tid in ("HT67","HT107","HT127b","HT131b","TY2"):
    rec = data.get(tid)
    if not rec: continue
    w = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
    print(f"\n--- {tid}")
    for tok, gl in zip(tw, w):
        if not isinstance(tok, str) or not tok.isdecimal(): continue
        if not isinstance(gl, str): continue
        bare = gl.replace(DAMAGE, "")
        if bare and all(ord(c) in AEGEAN_NUM for c in bare):
            deco = sum(AEGEAN_NUM[ord(c)] for c in bare)
            if deco != int(tok):
                dmg = DAMAGE in gl
                print("   tw=%-6s glyph-decode=%-6d  damaged=%s  cps=%s"
                      % (tok, deco, dmg, " ".join("U+%05X"%ord(c) for c in gl)))

# ---- 3. Which Aegean powers-of-ten codepoints are ATTESTED in words ----
print("\n" + "="*70)
print("ATTESTED Aegean numeral codepoints (sign repertoire actually used)")
print("="*70)
cp_count = Counter()
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    for gl in (rec.get("words") or []):
        if not isinstance(gl, str): continue
        for c in gl:
            if ord(c) in AEGEAN_NUM:
                cp_count[ord(c)] += 1
def power_class(v):
    if v < 10: return "unit (1-9)"
    if v < 100: return "ten (10-90)"
    if v < 1000: return "hundred (100-900)"
    return "thousand (1000+)"
by_class = defaultdict(lambda: [0,0])  # class -> [distinct signs, total occ]
for cp, n in cp_count.items():
    cls = power_class(AEGEAN_NUM[cp])
    by_class[cls][0] += 1
    by_class[cls][1] += n
for cls in ("unit (1-9)","ten (10-90)","hundred (100-900)","thousand (1000+)"):
    d,t = by_class[cls]
    print("  %-20s distinct-signs-attested=%d  total-occurrences=%d" % (cls, d, t))
print("\n  per-sign occurrence (value: count):")
for cp in sorted(cp_count, key=lambda c: AEGEAN_NUM[c]):
    print("    %-5d (U+%05X): %d" % (AEGEAN_NUM[cp], cp, cp_count[cp]))
print("\n  HIGHEST single Aegean sign attested:",
      max(AEGEAN_NUM[c] for c in cp_count), "(value)")

# ---- 4. Commodity logograms that carry quantities ----
print("\n" + "="*70)
print("COMMODITY/TOTAL tokens (which tw tokens precede numbers)")
print("="*70)
# token immediately *before* a decimal int (the likely commodity/entry-head)
preceders = Counter()
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    tw = rec.get("transliteratedWords") or []
    for i in range(1, len(tw)):
        if isinstance(tw[i], str) and tw[i].isdecimal():
            j = i-1
            # skip word-divider glyph and newline
            while j >= 0 and isinstance(tw[j], str) and (tw[j] in ("\n","\U00010101","\U00010100") or tw[j]==""):
                j -= 1
            if j >= 0 and isinstance(tw[j], str):
                preceders[tw[j]] += 1
print("\ntop 40 tokens that immediately precede a number:")
for t,n in preceders.most_common(40):
    print("    %-18r %d" % (t, n))
