"""Probe why r488 additive decode != R475's 99.6%. Inspect disagreements."""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
DAMAGE = "\U0001076b"
raw = json.load(open(PATH, encoding="utf-8"))
recs = list(raw.values())

def aegean_value(ch):
    o = ord(ch)
    if 0x10107 <= o <= 0x1010F: return o - 0x10107 + 1
    if 0x10110 <= o <= 0x10118: return (o - 0x10110 + 1) * 10
    if 0x10119 <= o <= 0x10121: return (o - 0x10119 + 1) * 100
    if 0x10122 <= o <= 0x1012A: return (o - 0x10122 + 1) * 1000
    return None

dec=ok=0
not_all_num=0
mismatch=0
examples=[]
for r in recs:
    tw = r.get("transliteratedWords") or []
    wd = r.get("words") or []
    m = min(len(tw), len(wd))
    for i in range(m):
        t = tw[i].replace(DAMAGE,"").strip()
        if t.isdigit():
            dec+=1
            g = wd[i]
            vals=[aegean_value(c) for c in g]
            if vals and all(v is not None for v in vals):
                if sum(vals)==int(t): ok+=1
                else:
                    mismatch+=1
                    if len(examples)<8: examples.append((r.get("name"),t,[hex(ord(c)) for c in g],sum(vals)))
            else:
                not_all_num+=1
                # show what non-num chars look like
                if len(examples)<16: examples.append(("NONNUM",r.get("name"),t,[hex(ord(c)) for c in g]))
print(f"dec={dec} ok={ok} ({100*ok/dec:.1f}%) mismatch={mismatch} not_all_num={not_all_num}")
for e in examples: print(e)
