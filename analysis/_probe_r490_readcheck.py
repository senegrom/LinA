"""Check: (1) the 'None' opaque token origin; (2) genuinely distinct lexical
READS (chancery+toponym+title) vs commodity-logogram graphic variants."""
import sys; sys.path.insert(0,"E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R
from collections import Counter

data=R.load()
type_occ=Counter()
for v in data.values():
    for ww in (v.get("transliteratedWords") or []):
        if not isinstance(ww,str) or R.is_structural(ww): continue
        if R.is_numeral(ww): continue
        type_occ[R.norm(ww)]+=1
td=Counter()
for v in data.values():
    seen=set()
    for ww in (v.get("transliteratedWords") or []):
        if isinstance(ww,str) and not R.is_structural(ww) and not R.is_numeral(ww):
            seen.add(R.norm(ww))
    for nt in seen: td[nt]+=1

read=[t for t in type_occ if R.type_tier(t,type_occ[t],td[t])[0]=="READ"]
# split: lexical-reads (chancery+toponym+title) vs commodity-logogram heads/variants
lexical_read=[t for t in read if t in R.READ_TYPES]
commod=[t for t in read if t not in R.READ_TYPES]
import re
heads=Counter(re.split(r"[\-\+]",t)[0] for t in commod)
print(f"Total READ types: {len(read)}")
print(f"  genuine LEXICAL reads (chancery/toponym/title): {len(lexical_read)} -> {sorted(lexical_read)}")
print(f"  commodity-logogram types: {len(commod)} across {len(heads)} distinct heads")
print(f"    heads: {dict(heads)}")
print(f"  => distinct READ 'meanings' ~ {len(lexical_read)} lexical + {len(heads)} commodity classes = {len(lexical_read)+len(heads)}")

# 'None' token check
print("\n'None' token present in type_occ:", "None" in type_occ, "occ:", type_occ.get("None"))
for rid,v in data.items():
    tw=v.get("transliteratedWords") or []
    if any((not isinstance(t,str)) or (isinstance(t,str) and t.strip()=="None") for t in tw):
        bad=[t for t in tw if (not isinstance(t,str)) or t.strip()=="None"]
        print(f"  {rid}: bad tokens {bad[:3]}  (support={v.get('support')})")
        break
# how many tokens are literally None or 'None'?
cnt=0
for v in data.values():
    for t in (v.get("transliteratedWords") or []):
        if (not isinstance(t,str)) or (isinstance(t,str) and t.strip()=="None"): cnt+=1
print("  total None-ish tokens in corpus:", cnt)
