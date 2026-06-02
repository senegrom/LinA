"""Probe: confirm lineara.xyz fields + quick CH-data inventory + LinA sign census.
Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r488_fields.py
"""
import sys, json, re, os
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))
recs = list(raw.values())
print("records:", len(recs))
r0 = recs[0]
print("keys:", sorted(r0.keys()))
print("sample transliteratedWords:", (r0.get("transliteratedWords") or [])[:12])
print("sample words:", (r0.get("words") or [])[:12])
print("sample support/site/name:", r0.get("support"), "|", r0.get("site"), "|", r0.get("name"))

# raw[0] KeyError check
try:
    _ = raw[0]
    print("raw[0] OK (unexpected)")
except KeyError:
    print("raw[0] -> KeyError confirmed (use .values())")

# Quick scan for any CH data files in repo data/
print("\n-- data/ tree (files) --")
for dp, dn, fn in os.walk("E:/OneDrive/Coding/LinA/data"):
    for f in fn:
        print(os.path.join(dp, f).replace("\\", "/"))

# LinA syllabogram / logogram / star census from transliteratedWords sign tokens
SUBS = {"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6"}
def norm(s): return "".join(SUBS.get(c, c) for c in s)
sign = {}
for v in recs:
    tlw = v.get("transliteratedWords") or []
    for w in tlw:
        if not isinstance(w, str): continue
        for s in w.split("-"):
            sign[s] = sign.get(s, 0) + 1
ab_re = re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')
star = [s for s in sign if "*" in s]
plus = [s for s in sign if "+" in s]
alpha = [s for s in sign if ab_re.match(s)]
print("\ndistinct sign-tokens:", len(sign))
print("  *NNN-bearing distinct:", len(star))
print("  '+'-ligature distinct:", len(plus))
print("  pure-ALPHA distinct:", len(alpha))
