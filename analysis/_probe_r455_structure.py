import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
ks = list(d.keys())
print("N=", len(ks))
e = d[ks[0]]
print("keys=", list(e.keys()))
print("sample id=", ks[0])
print("tw=", e.get("transliteratedWords"))
# look at a few more fields commonly present
for k in ks[:5]:
    e = d[k]
    print("---", k)
    for fld in ("site","findspot","provenance","location","support","type","category","corpus"):
        if fld in e:
            print("  ", fld, "=", e.get(fld))
