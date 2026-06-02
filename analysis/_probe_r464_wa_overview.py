import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

# All HT Wa records
wa = {rid: rec for rid, rec in raw.items() if rid.startswith("HTWa")}
print("N HTWa* records:", len(wa))

# Confirm keys on one
ex = next(iter(wa.items()))
print("\nExample id:", ex[0], "keys:", list(ex[1].keys()))

# support / site / period spread for the Wa series
print("\nWa supports:", dict(collections.Counter(r.get("support") for r in wa.values())))
print("Wa sites   :", dict(collections.Counter(r.get("site") for r in wa.values())))
print("Wa periods :", dict(collections.Counter(r.get("period") for r in wa.values())))

# catalogue-number parsing: how do HTWa ids look? any suffix letters?
def parse_id(rid):
    m = re.match(r"HTWa(\d+)([a-zA-Z]*)$", rid)
    if m:
        return int(m.group(1)), m.group(2)
    return None
ids_parsed = {rid: parse_id(rid) for rid in wa}
unparsed = [rid for rid, p in ids_parsed.items() if p is None]
print("\nUnparseable HTWa ids:", unparsed[:30], "...(", len(unparsed), "total )")

nums = sorted(p[0] for p in ids_parsed.values() if p)
print("catalogue-number range:", min(nums), "..", max(nums), " n_distinct_numbers=", len(set(nums)))
# suffixes present
suffixes = collections.Counter(p[1] for p in ids_parsed.values() if p)
print("id-suffix letters present:", dict(suffixes))

# content-token extraction (excluding newline & blanks)
def content_tokens(rec):
    out = []
    for w in rec.get("transliteratedWords", []):
        if w == "\n" or (isinstance(w, str) and w.strip() == ""):
            continue
        out.append(w)
    return out

# content-length distribution
lens = collections.Counter(len(content_tokens(r)) for r in wa.values())
print("\nContent-token length distribution:")
for L in sorted(lens):
    print(f"   {L} tokens: {lens[L]} nodules")

# How many distinct content tokens overall, and how many records are single-token?
all_toks = collections.Counter()
for r in wa.values():
    for t in content_tokens(r):
        all_toks[t] += 1
print("\nN distinct content tokens across Wa series:", len(all_toks))
print("Top 30 content tokens:")
for t, c in all_toks.most_common(30):
    print(f"   {t!r}: {c}")

# scribe field
sc = collections.Counter(r.get("scribe", "") for r in wa.values())
n_attrib = sum(c for s, c in sc.items() if s and s.strip())
print("\nScribe attribution: attributed=", n_attrib, " unattributed=", sc.get("", 0) + sc.get(None, 0))
print("N distinct scribe labels (non-blank):", len([s for s in sc if s and s.strip()]))
print("Sample scribe labels:", [s for s in list(sc)[:10]])
