import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

def norm(t):
    return t.upper().replace("₂","2").replace("₃","3").replace("₄","4")

TARGET = "I-RA₂"

# 1. Does I-RA2 (exact, or normalised) appear ANYWHERE outside HT Wa nodules?
print("=== I-RA₂ outside HT Wa-nodule series? ===")
for rid, rec in raw.items():
    tw = rec.get("transliteratedWords", [])
    if any(norm(w) == "I-RA2" for w in tw):
        if not rid.startswith("HTWa"):
            print("  OUTSIDE HIT:", rid, rec.get("support"), rec.get("site"), [w for w in tw if norm(w)=="I-RA2"])
print("  (none above = I-RA₂ is 100% HT Wa-nodule-internal)")

# 2. Scribe-attribution sanity for the whole Wa series
wa = {rid:rec for rid,rec in raw.items() if rid.startswith("HTWa")}
sc = collections.Counter(r.get("scribe","") for r in wa.values())
n_attrib = sum(c for s,c in sc.items() if s.strip())
n_unattr = sc.get("",0)
print(f"\nWa nodules: total={len(wa)} attributed={n_attrib} unattributed(blank scribe)={n_unattr}")

# 3. For each I-RA2 nodule, is the scribe field genuinely an I-RA2-only hand?
print("\n=== Scribes who wrote I-RA₂, and ALL their nodules ===")
ira2_scribes = set()
for rid, rec in wa.items():
    if TARGET in rec.get("transliteratedWords", []):
        ira2_scribes.add(rec.get("scribe",""))
print("I-RA₂ scribes:", ira2_scribes)
for s in sorted(ira2_scribes):
    if not s.strip():
        print(f"  [blank scribe] -> can't profile")
        continue
    toks = collections.Counter()
    ids=[]
    for rid, rec in wa.items():
        if rec.get("scribe","")==s:
            ids.append(rid)
            for w in rec.get("transliteratedWords", []):
                if w not in ("\n",) and w.strip():
                    toks[w]+=1
    print(f"  {s}: nodules={sorted(ids)}  tokens={dict(toks)}")

# 4. Sibling seal-PN scribe profiles (SI-KA, DA-KA) for contrast
print("\n=== Sibling seal-PN scribe profiles ===")
for tgt in ["SI-KA","DA-KA"]:
    scr=set()
    for rid, rec in wa.items():
        if tgt in rec.get("transliteratedWords", []):
            scr.add(rec.get("scribe",""))
    print(f" {tgt}: scribes={scr}")
    for s in sorted(x for x in scr if x.strip()):
        toks=collections.Counter(); ids=[]
        for rid, rec in wa.items():
            if rec.get("scribe","")==s:
                ids.append(rid)
                for w in rec.get("transliteratedWords", []):
                    if w not in ("\n",) and w.strip(): toks[w]+=1
        print(f"    {s}: nodules={sorted(ids)} tokens={dict(toks)}")

# 5. ID contiguity: list HTWa ids sorted to see if I-RA2 forms a block
print("\n=== HTWa id ordering around I-RA₂ (1000-1030) ===")
def keyf(rid):
    m=re.match(r"HTWa(\d+)(\w*)", rid)
    return (int(m.group(1)), m.group(2)) if m else (0,rid)
for rid in sorted(wa, key=keyf):
    n=keyf(rid)[0]
    if 1000<=n<=1030:
        ct=[w for w in wa[rid]["transliteratedWords"] if w not in("\n",) and w.strip()]
        print(f"   {rid:14s} scribe={wa[rid].get('scribe',''):20s} tokens={ct}")
