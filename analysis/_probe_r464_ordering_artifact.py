import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

wa = {rid: rec for rid, rec in raw.items() if rid.startswith("HTWa")}

def parse_num(rid):
    m = re.match(r"HTWa(\d+)", rid)
    return int(m.group(1)) if m else None

# Is the catalogue number possibly just a re-sort BY tag (which would make the
# contiguity finding circular)? Check whether other record fields that are
# independent of the tag (findspot, context, name/transcription metadata) also
# vary along the number axis -- if numbers tracked find-context not tag, the
# contiguity is a genuine ancient/deposit signal.

print("=== Distinct values of metadata fields across the Wa series ===")
for field in ["findspot", "context", "name"]:
    vals = collections.Counter(str(r.get(field)) for r in wa.values())
    print(f"\n{field}: {len(vals)} distinct")
    for v, c in vals.most_common(10):
        print(f"   {v[:80]!r}: {c}")

# Does findspot/context partition the catalogue into contiguous ranges too?
# (If the SAME nodule-number ranges share a findspot, the numbering is find-based.)
rows = sorted(wa.items(), key=lambda kv: parse_num(kv[0]) or 0)
print("\n=== findspot as a function of catalogue number (sampled boundaries) ===")
prev_fs = None
for rid, rec in rows:
    fs = rec.get("findspot")
    if fs != prev_fs:
        print(f"   n={parse_num(rid):5d} {rid:14s} findspot-> {str(fs)[:70]!r}")
        prev_fs = fs

# Also: is 'name' or 'transcription' carrying an independent SGI/GORILA reference
# number that we could check is NOT tag-sorted? show a few raw records' name field
print("\n=== Sample raw 'name' / 'transcription' for 6 nodules across the range ===")
for rid in ["HTWa1001", "HTWa1100", "HTWa1300", "HTWa1500", "HTWa1700", "HTWa1854"]:
    if rid in wa:
        r = wa[rid]
        print(f"   {rid}: name={r.get('name')!r} transcription={str(r.get('transcription'))[:60]!r}")
