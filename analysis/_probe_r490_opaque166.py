"""Inspect the 'other' opaque bucket (166) to confirm it's genuinely opaque,
not mis-sorted real tokens."""
import sys, re; sys.path.insert(0,"E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R
from collections import Counter

data=R.load()
type_occ=Counter(); td=Counter()
for v in data.values():
    seen=set()
    for ww in (v.get("transliteratedWords") or []):
        if not isinstance(ww,str) or R.is_structural(ww) or R.is_numeral(ww): continue
        nt=R.norm(ww); type_occ[nt]+=1; seen.add(nt)
    for nt in seen: td[nt]+=1

opaque=[t for t in type_occ if R.type_tier(t,type_occ[t],td[t])[0]=="OPAQUE"]
op_single=[t for t in opaque if "-" not in t and "*" not in t and t in R.AB_SYLL]
op_star=[t for t in opaque if R.tok_class(t)=="STAR"]
op_other=[t for t in opaque if t not in op_single and t not in op_star]
print(f"OPAQUE={len(opaque)} single={len(op_single)} star={len(op_star)} other={len(op_other)}")

# categorize 'other'
cats=Counter()
samples={}
for t in op_other:
    # has any Aegean glyph / private use?
    has_glyph = any(ord(c)>=0x10000 for c in t)
    has_latin = bool(re.search(r"[A-Za-z]",t))
    if has_glyph and not has_latin: cat="pure-Aegean-glyph(damage/klasma residue)"
    elif has_glyph and has_latin: cat="mixed glyph+latin (garbled)"
    elif "-" in t: cat="hyphenated non-AB"
    elif re.fullmatch(r"[A-Z]+[0-9]?",t): cat="bare-alpha sign (supp/logo-siglum)"
    else: cat="misc"
    cats[cat]+=1
    samples.setdefault(cat,[]).append(t)
print("\n'other' categories:")
for c,n in cats.most_common():
    print(f"  {c}: {n}")
    print("     e.g.", samples[c][:12])

# Are any of these bare syllabograms missed by AB_SYLL? (supplementary)
bare_alpha=[t for t in op_other if re.fullmatch(r"[A-Z]+[0-9]?",t)]
print("\nbare-alpha opaque 'other':", sorted(bare_alpha))
