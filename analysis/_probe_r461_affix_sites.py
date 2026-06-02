"""Probe: site spread of the strong 2-sign edge-affix families, to check the
'shared name-formation system, pan-Cretan' affix-level claim."""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(INSCR, encoding="utf-8"))
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")
SUB = {"₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6", "₇": "7",
       "₈": "8", "₉": "9", "₀": "0", "₁": "1"}
def norm(t): return "".join(SUB.get(c, c) for c in t)
FUNC = {norm(x) for x in {"KU-RO","PO-TO-KU-RO","KI-RO","SA-RA2","A-DU","JE-DI",
        "KU-PA","PO-TO","DA-QE-RA","PI-TA-KA-SE","KA-U-DE-TA","MA-KA-RI-TE","DA-KA"}}
GRP = {"Haghia Triada":"HT","Khania":"KH","Phaistos":"PH","Knossos":"KN","Zakros":"ZA"}
def sl(s): return GRP.get(s,"OTHER")
def signs(t): return [p for p in t.split("-") if p]
def part_ok(p): return bool(re_syl.fullmatch(p)) or (p.startswith("*") and re.fullmatch(r"\*[0-9A-F]+",p))

# build full pool (pure-syl multi + *NNN name-like)
sites_of = defaultdict(Counter)
freq = Counter()
for k,e in data.items():
    if not isinstance(e,dict): continue
    site = sl((e.get("site") or "?").strip() or "?")
    seen=set()
    for ww in (e.get("transliteratedWords") or []):
        s=str(ww).strip()
        if not s: continue
        sg=signs(s)
        if len(sg)<2: continue
        if "+" in s or "[" in s or "'" in s: continue
        if not all(part_ok(p) for p in sg): continue
        if norm(s) in FUNC: continue
        freq[s]+=1
        if s not in seen:
            sites_of[s][site]+=1; seen.add(s)

def is_real(p): return bool(re_syl.fullmatch(p))
def edge(t,k,end):
    sg=signs(t)
    if len(sg)<k: return None
    seg = sg[:k] if end=="initial" else sg[-k:]
    if not all(is_real(p) for p in seg): return None
    return tuple(seg)

fams = [("initial",("A","TA")),("initial",("U","NA")),("initial",("JA","SA")),
        ("initial",("A","RA")),("initial",("TA","NA")),
        ("final",("NA","SI")),("final",("MI","NA")),("final",("DA","RA")),
        ("final",("RI","JA"))]
for end,seq in fams:
    members=[t for t in freq if edge(t,len(seq),end)==seq]
    sc=Counter()
    for t in members:
        for s in sites_of[t]: sc[s]+=1
    seqs="-".join(seq)
    tag = (seqs+"-") if end=="initial" else ("-"+seqs)
    print(f"{tag:<10} n_types={len(members):<3} sites(types)={dict(sc.most_common())}")
    print("     members:", sorted(members)[:14])
