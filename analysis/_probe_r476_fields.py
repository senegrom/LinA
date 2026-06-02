#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe: learn exact field names + support-type vocabulary + varied samples
before building the R476 document-genre classifier."""
import sys, json, collections
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    RAW = json.load(f)

print("=" * 78)
print("TYPE of RAW:", type(RAW), "  len:", len(RAW))
# first few keys
keys = list(RAW.keys())
print("first 5 keys:", keys[:5])
print("raw[0] test -> KeyError expected; iterate .values()")

# field-name census
field_counter = collections.Counter()
field_types = {}
for rec in RAW.values():
    if not isinstance(rec, dict):
        print("NON-DICT VALUE:", type(rec), rec)
        continue
    for k, v in rec.items():
        field_counter[k] += 1
        field_types.setdefault(k, type(v).__name__)
print("\n--- FIELD NAMES (count present / total) + type ---")
N = len(RAW)
for k, c in field_counter.most_common():
    print(f"  {k:28s} {c:5d}/{N}  [{field_types[k]}]")

# support-type vocabulary
print("\n--- SUPPORT vocabulary (full census) ---")
sup = collections.Counter((r.get("support") if isinstance(r, dict) else None) for r in RAW.values())
for s, c in sup.most_common():
    print(f"  {str(s):32s} {c:5d}")

# site vocabulary
print("\n--- SITE vocabulary (full census) ---")
site = collections.Counter((r.get("site") if isinstance(r, dict) else None) for r in RAW.values())
for s, c in site.most_common():
    print(f"  {str(s):24s} {c:5d}")

# inspect specific representative samples
def show(rid):
    rec = RAW.get(rid)
    if rec is None:
        print(f"\n  [{rid}] NOT FOUND")
        return
    print(f"\n  [{rid}] site={rec.get('site')!r} support={rec.get('support')!r} "
          f"period={rec.get('period')!r} scribe={rec.get('scribe')!r}")
    tw = rec.get("transliteratedWords")
    w = rec.get("words")
    tl = rec.get("translatedWords")
    print(f"     transliteratedWords ({type(tw).__name__}, len="
          f"{len(tw) if tw else 0}): {tw}")
    if w is not None:
        print(f"     words ({type(w).__name__}, len={len(w) if w else 0}): {w}")
    if tl is not None:
        print(f"     translatedWords: {tl}")

print("\n" + "=" * 78)
print("REPRESENTATIVE SAMPLES")
print("=" * 78)
# a Khania roundel, an HT Wa nodule, an HT ledger tablet, a Z-series vessel
show("KH7a")           # named-ration tablet
show("HT1")            # KI-RO standalone ledger
show("HT88")           # KI-RO sublist head
show("HTWa1006")       # nodule (I-RA2 block)
show("KHWc2001")       # khania roundel (guess)

# find a libation / Z-series vessel
print("\n--- searching for Z-series / libation supports ---")
z_examples = [rid for rid in RAW if rid.startswith(("ZA Zb", "PK Za", "IO Za", "KO Za", "SY Za"))][:3]
# more robust: any id containing ' Za' or 'Za' libation series
libation_ids = [rid for rid in RAW if "Za" in rid or "Zb" in rid or "Zf" in rid or "Zg" in rid][:6]
print("ids matching Z-series pattern:", libation_ids[:10])
for rid in libation_ids[:4]:
    show(rid)

# show a few totally raw varied ids to see id format
print("\n--- 12 varied raw ids ---")
for rid in keys[::max(1, len(keys)//12)][:12]:
    print("  ", repr(rid), "support=", RAW[rid].get("support") if isinstance(RAW[rid], dict) else "?")
