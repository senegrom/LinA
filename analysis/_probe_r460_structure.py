import sys, json, collections
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

print("TYPE:", type(raw))
print("N records:", len(raw))
keys = list(raw.keys())
print("First 10 ids:", keys[:10])

# one full record
rid = "HT1"
print("\n=== Record", rid, "keys:", list(raw[rid].keys()))
for k, v in raw[rid].items():
    s = repr(v)
    print(f"  {k!r}: {s[:300]}")

# Look at a nodule record if findable, and a Wa record
print("\n=== Scan for support-type fields / values ===")
# gather candidate field names that look like support/type
fieldnames = collections.Counter()
for rec in raw.values():
    for k in rec.keys():
        fieldnames[k] += 1
print("All field names (count of records having them):")
for k, c in fieldnames.most_common():
    print(f"   {k}: {c}")
