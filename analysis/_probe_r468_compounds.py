"""R468 probe 5: harvest COMPOUND / LIGATURE fraction glyphs.

A multi-codepoint fraction token (after stripping U+1076B damage) such as
'𐝃𐝄' (1/4-sign + 1/8-sign) that the editor reads as a single value (3/8)
is an ADDITIVITY CONSTRAINT among single-sign unknowns:
    val(𐝃) + val(𐝄) == editor_value(compound)
IF the LinA fraction system is additive (signs juxtaposed = summed), these are
strong internal equations independent of KU-RO closure.

We:
  - list every compound glyph, its component single-signs, its editor reading,
  - and whether component single-signs ALSO appear standalone (so the constraint
    actually couples to the standalone unknowns).
This tells us how much extra constraint the ligatures contribute.
"""
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
sys.stdout.reconfigure(encoding="utf-8")
raw=json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",encoding="utf-8"))
DAMAGE="\U0001076b"
AEGEAN_NUM=set(range(0x10107,0x1012B))
def is_frac_cp(cp): return 0x10740<=cp<=0x1075F
def norm(w): return w.replace(DAMAGE,"")
FRAC_VALUE={"¹⁄₂":Fraction(1,2),"¹⁄₄":Fraction(1,4),"³⁄₄":Fraction(3,4),"¹⁄₃":Fraction(1,3),
    "¹⁄₅":Fraction(1,5),"¹⁄₆":Fraction(1,6),"¹⁄₈":Fraction(1,8),"¹⁄₁₆":Fraction(1,16),
    "³⁄₈":Fraction(3,8),"⅝":Fraction(5,8),"13/20":Fraction(13,20),".3":Fraction(3,10),
    "1/2":Fraction(1,2)}
def editor_val(reading):
    r=reading.replace("≈","").strip()
    return FRAC_VALUE.get(r,None)

# collect every fraction token (pure fraction, possibly multi-codepoint) + reading
tok_reading=defaultdict(Counter)
single_signs=Counter()
for k,v in raw.items():
    words=v.get("words") or []; tw=v.get("transliteratedWords") or []
    if len(words)!=len(tw): continue
    for w,t in zip(words,tw):
        if not isinstance(w,str) or not isinstance(t,str): continue
        bare=norm(w)
        if not bare: continue
        cps=[ord(c) for c in bare]
        if all(is_frac_cp(c) for c in cps) and cps:
            tok_reading[bare][t]+=1
            if len(bare)==1:
                single_signs[bare]+=1

print("=== SINGLE fraction signs (standalone), with editor reading + value ===")
for g,c in single_signs.most_common():
    rd=tok_reading[g].most_common(1)[0][0]
    print(f"  {g} U+{ord(g):05X}  x{c:<4} reading={rd!r:<10} editor_val={editor_val(rd)}")
print()
print("=== COMPOUND (multi-sign) fraction glyphs => additivity constraints ===")
for g,rc in sorted(tok_reading.items(),key=lambda kv:-sum(kv[1].values())):
    if len(g)<=1: continue
    rd=rc.most_common(1)[0][0]
    comps=" + ".join(f"{ch}(U+{ord(ch):05X})" for ch in g)
    comp_readings=[]
    for ch in g:
        cr=tok_reading.get(ch)
        comp_readings.append(cr.most_common(1)[0][0] if cr else "STANDALONE-ABSENT")
    ev=editor_val(rd)
    # check additivity under editor values
    comp_sum=None
    if all(editor_val(r) is not None for r in comp_readings):
        comp_sum=sum(editor_val(r) for r in comp_readings)
    add_ok = (comp_sum==ev) if (comp_sum is not None and ev is not None) else None
    print(f"  {g}  [{comps}]  x{sum(rc.values())}")
    print(f"      editor reading={rd!r} (val={ev}); components read {comp_readings}")
    print(f"      sum(component editor vals)={comp_sum}  additive_match={add_ok}")
