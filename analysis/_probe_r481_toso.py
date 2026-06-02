"""Check the single TO-SO/TO-SA hit and the multi-commodity count gap."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
DAM = "\U0001076b"
hits = []
for tid, r in raw.items():
    for tok in (r.get("transliteratedWords") or []):
        t = tok.replace(DAM, "")
        if t in ("TO-SO", "TO-SA"):
            hits.append((tid, repr(tok), r.get("site"), r.get("support")))
        # also catch substring to see if it's TO-SO-* etc
print("exact TO-SO / TO-SA hits:", len(hits))
for h in hits:
    print("  ", h)

# broader: any token CONTAINING 'TO-SO'
broad = []
for tid, r in raw.items():
    for tok in (r.get("transliteratedWords") or []):
        if "TO-SO" in tok or "TO-SA" in tok:
            broad.append((tid, repr(tok)))
print("\ntokens containing TO-SO/TO-SA:", len(broad))
for b in broad[:20]:
    print("  ", b)
