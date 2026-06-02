import json, sys
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
print("N records:", len(raw))
k = list(raw.keys())[0]
rec = raw[k]
print("key0:", repr(k))
print("record keys:", list(rec.keys()))
print()
for kk, vv in rec.items():
    s = repr(vv)
    if len(s) > 400:
        s = s[:400] + "...<trunc>"
    print(f"  {kk!r}: {s}")
