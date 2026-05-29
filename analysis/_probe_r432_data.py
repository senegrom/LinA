import json, sys, pprint
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
print(type(d), len(d))
k = list(d.keys())[0]
print("first key:", repr(k))
v = list(d.values())[0]
print("keys:", list(v.keys()))
pprint.pprint({kk: vv for kk, vv in v.items() if kk in ("transliteratedWords", "site", "support", "context")})
