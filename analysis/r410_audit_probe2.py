import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
d = json.load(open(r"E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
recs = list(d.values())
# find a known *301 record
for k, r in d.items():
    if "301" in json.dumps(r.get("transcription", "")) and "Iouktas" in str(r.get("site", "")):
        print("KEY", k, "site", r.get("site"), "support", r.get("support"))
        for f in ("transcription", "words", "transliteratedWords", "parsedInscription"):
            print("  ", f, "=>", repr(r.get(f))[:300])
        break
# count Theran via site, and *301 via transcription string
thera = [r for r in recs if "thera" in str(r.get("site", "")).lower() or "akrotiri" in str(r.get("site", "")).lower()]
print("\nTheran/Akrotiri by site:", len(thera), "sites:", sorted({str(r.get("site")) for r in thera}))
def tx(r):
    t = r.get("transcription")
    return t if isinstance(t, str) else json.dumps(t)
h301 = [r for r in recs if "*301" in tx(r)]
print("inscriptions with *301 in transcription:", len(h301))
nod = sum(1 for r in h301 if "nodule" in str(r.get("support", "")).lower())
print("  of which on nodules:", nod)
