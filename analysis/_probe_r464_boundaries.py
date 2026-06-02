import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

wa = {rid: rec for rid, rec in raw.items() if rid.startswith("HTWa")}

def parse_num(rid):
    m = re.match(r"HTWa(\d+)", rid)
    return int(m.group(1)) if m else None

def content_tokens(rec):
    return [w for w in rec.get("transliteratedWords", [])
            if w != "\n" and isinstance(w, str) and w.strip() != ""]

def tag(rec):
    ct = content_tokens(rec)
    if len(ct) == 1:
        return ct[0]
    if len(ct) == 0:
        return None
    return "|".join(ct)

rows = []
for rid, rec in wa.items():
    rows.append((parse_num(rid), rid, tag(rec), rec.get("scribe", "") or ""))
rows.sort(key=lambda r: (r[0] if r[0] is not None else 99999, r[1]))

# Print the full block map: collapse consecutive identical tags into blocks
print("=== FULL BLOCK MAP (consecutive identical single-token tags collapsed) ===")
i = 0
blocks = []
while i < len(rows):
    n, rid, tg, sc = rows[i]
    j = i
    while j + 1 < len(rows) and rows[j+1][2] == tg:
        j += 1
    n0, rid0 = rows[i][0], rows[i][1]
    n1, rid1 = rows[j][0], rows[j][1]
    hands = collections.Counter(rows[k][3] for k in range(i, j+1) if rows[k][3].strip())
    nrec = j - i + 1
    blocks.append((tg, n0, n1, nrec, dict(hands)))
    i = j + 1

for tg, n0, n1, nrec, hands in blocks:
    span = f"{n0}" if n0 == n1 else f"{n0}-{n1}"
    print(f"  tag={str(tg):22s} ids={span:12s} count={nrec:4d} hands={hands}")

print(f"\nN blocks (maximal runs): {len(blocks)}")

# Where exactly is TE? (it appeared scattered across small hands)
print("\n=== TE-tagged nodules in catalogue order ===")
for n, rid, tg, sc in rows:
    if tg == "TE":
        print(f"  {rid:16s} n={n} scribe={sc}")

# Multi-token (non-single) nodules: the 4 messy ones
print("\n=== Non-single-token nodules (the 4 'messy' records) ===")
for rid, rec in sorted(wa.items(), key=lambda kv: parse_num(kv[0]) or 0):
    ct = content_tokens(rec)
    if len(ct) != 1:
        print(f"  {rid:16s} n={parse_num(rid)} ntok={len(ct)} scribe={rec.get('scribe','')!r}")
        print(f"      content={ct}")
        print(f"      raw transliteratedWords={rec.get('transliteratedWords')}")

# Did the two SI-KA runs really split? show both runs
print("\n=== SI-KA nodules in catalogue order (why 2 runs?) ===")
for n, rid, tg, sc in rows:
    if tg == "SI-KA":
        print(f"  {rid:16s} n={n} scribe={sc}")
