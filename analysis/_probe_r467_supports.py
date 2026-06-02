import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

print(f"=== TOTAL RECORDS: {len(raw)} ===")

# --- Keys present on records (union + per-record count distribution) ---
keyc = collections.Counter()
for rec in raw.values():
    for k in rec.keys():
        keyc[k] += 1
print("\n=== KEYS across records (key: how many records have it) ===")
for k, c in keyc.most_common():
    print(f"   {k!r}: {c}")

# --- Support-type vocabulary ---
print("\n=== SUPPORT types (full) ===")
supports = collections.Counter(rec.get("support","<MISSING>") for rec in raw.values())
for s, c in supports.most_common():
    print(f"   {s!r}: {c}")

# --- Sites ---
print("\n=== SITES (top 25) ===")
sites = collections.Counter(rec.get("site","<MISSING>") for rec in raw.values())
for s, c in sites.most_common(25):
    print(f"   {s!r}: {c}")

# --- Hunt for any support value mentioning roundel/nodule/sealing ---
print("\n=== SUPPORT values matching seal/round/nodul/tablet/vessel ===")
for s, c in supports.most_common():
    sl = str(s).lower()
    if any(w in sl for w in ("round","nodul","seal","tablet","vessel","bar","disc","weight","cup","pot")):
        print(f"   {s!r}: {c}")

# --- Print a few ROUNDEL records in full ---
def support_matches(rec, *words):
    sup = str(rec.get("support","")).lower()
    return any(w in sup for w in words)

print("\n=== SAMPLE ROUNDEL RECORDS (up to 6, full dict) ===")
shown = 0
for rid, rec in raw.items():
    if support_matches(rec, "round"):
        print(f"\n--- id={rid!r} ---")
        for k, v in rec.items():
            print(f"   {k}: {v!r}")
        shown += 1
        if shown >= 6:
            break
print(f"(roundel records shown: {shown})")

print("\n=== SAMPLE NODULE RECORDS (up to 6, full dict) ===")
shown = 0
for rid, rec in raw.items():
    if support_matches(rec, "nodul"):
        print(f"\n--- id={rid!r} ---")
        for k, v in rec.items():
            print(f"   {k}: {v!r}")
        shown += 1
        if shown >= 6:
            break
print(f"(nodule records shown: {shown})")
