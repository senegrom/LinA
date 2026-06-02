"""Quantify the fraction/klasmatogram glyph leak into the OPAQUE word-type tier,
and the commodity-juxtaposition tokens. These are R464-class artifacts to fix."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter
sys.path.insert(0,"E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R

data=R.load()
type_occ=Counter()
for v in data.values():
    for ww in (v.get("transliteratedWords") or []):
        if not isinstance(ww,str) or R.is_structural(ww): continue
        if R.is_numeral(ww): continue
        type_occ[R.norm(ww)]+=1

# Klasmatogram (fraction) Unicode glyphs live in U+10740..U+1077F.
# Editorial fraction WORDS: "double mina", ".3", "13/20", bar glyphs |||
def looks_fraction_or_measure(t):
    s=t.strip()
    if not s: return False
    # bar tallies
    if set(s) <= set("|"): return True
    # editorial fraction/measure words
    low=s.lower()
    if "mina" in low or "double" in low: return True
    # decimal .3 / 1.5
    if re.fullmatch(r"\.?\d+([./]\d+)?", s): return True
    # any klasmatogram glyph (U+10740..1077F) present and no Latin letters
    if any(0x10740<=ord(c)<=0x1077F for c in s) and not re.search(r"[A-Za-z]", s): return True
    # fraction chars
    if any(c in R.FRAC_CHARS for c in s) and not re.search(r"[A-Za-z]", s): return True
    return False

leak=[(t,c) for t,c in type_occ.items() if looks_fraction_or_measure(t)]
print(f"Fraction/measure glyph word-types leaking as lexical: {len(leak)}  (occ sum={sum(c for _,c in leak)})")
for t,c in sorted(leak,key=lambda x:-x[1])[:40]:
    print(f"   {repr(t):<30} occ={c}")

# commodity-juxtaposition: hyphenated token containing a READ commodity head as a unit
def has_commodity_unit(t):
    nt=R.norm(t)
    if "+" in nt: return False  # already LOGOGRAM-classed
    units=nt.split("-")
    if len(units)<2: return False
    return any(u in R.READ_LOGOGRAM_HEADS for u in units)
comm=[(t,c) for t,c in type_occ.items() if has_commodity_unit(t) and not looks_fraction_or_measure(t)]
# of these, how many currently OPAQUE?
import collections
td=Counter()
for v in data.values():
    seen=set()
    for ww in (v.get("transliteratedWords") or []):
        if isinstance(ww,str) and not R.is_structural(ww) and not R.is_numeral(ww):
            seen.add(R.norm(ww))
    for nt in seen: td[nt]+=1
comm_op=[(t,c) for t,c in comm if R.type_tier(t,c,td[t])[0]=="OPAQUE"]
print(f"\nCommodity-juxtaposition hyphenated types: {len(comm)}; currently OPAQUE: {len(comm_op)}")
for t,c in sorted(comm_op,key=lambda x:-x[1])[:30]:
    print(f"   {t:<24} occ={c}")
