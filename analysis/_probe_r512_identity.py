"""R512 probe 4: identity / company detail for the borderline candidates --
*22F (integer-only, COUNT company: is it a head-count?), the *131 vessel series
(*131B/*131C), and the gender-marked *2x series (livestock vs the head-count
null).  Confirms which signs are genuine NEW measure-class targets vs which are
already-null livestock signs."""
from __future__ import annotations
import json, sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
data = json.loads(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8").read())


def lines_for(tid):
    rec = data.get(tid)
    if not rec:
        return []
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    out = []; cur = []
    for t in tw:
        if t == "\n":
            if cur:
                out.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        out.append(cur)
    return out


print("=== *22F full lines ===")
for tid in ["HT132", "HT136a", "KN28a", "PH(?)31a", "PH(?)31b", "HT88", "HT99"]:
    for l in lines_for(tid):
        if any("*22F" in t for t in l):
            print(tid, (data[tid].get("site") or "?"), "::", " ".join(l))

print("\n=== *131 series: all distinct *131* forms ===")
forms = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        ts = str(t).strip()
        if "*131" in ts:
            forms[ts] += 1
print(" ", dict(forms.most_common(20)))

print("\n=== gender-marked *2x series forms (livestock/personnel?) ===")
for pat in ["*21F", "*21M", "*22F", "*22M", "*23M", "*23F"]:
    forms = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        for t in (rec.get("transliteratedWords") or []):
            ts = str(t).strip()
            if ts == pat or ts.startswith(pat):
                forms[ts] += 1
    print("  %-6s" % pat, dict(forms.most_common(8)))

print("\n=== *312 all corpus bare+context ===")
for tid in ["HT49a", "HT123+124b", "KH8", "ARKH3a"]:
    for l in lines_for(tid):
        if any(t == "*312" for t in l):
            print(tid, "::", " ".join(l))

print("\n=== *131B / *131C full lines ===")
for tid in ["KH18", "KH60", "KN54", "PH7b", "ARKH2", "ARKH3a", "ARKH5"]:
    for l in lines_for(tid):
        if any(("*131B" in t or "*131C" in t) for t in l):
            print(tid, (data[tid].get("site") or "?"), "::", " ".join(l))
