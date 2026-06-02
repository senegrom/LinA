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
        return None  # empty/illegible
    return "|".join(ct)  # multi-token: join, treat as compound for now

# Build ordered list by catalogue number (single-token only for the main map)
rows = []
for rid, rec in wa.items():
    n = parse_num(rid)
    rows.append((n, rid, tag(rec), rec.get("scribe", "") or ""))
rows.sort(key=lambda r: (r[0] if r[0] is not None else 99999, r[1]))

print("N rows:", len(rows))
print("N with tag=None (empty content):", sum(1 for r in rows if r[2] is None))

# Look at the first 60 in catalogue order to eyeball block structure
print("\n=== First 60 nodules in catalogue order ===")
for n, rid, tg, sc in rows[:60]:
    print(f"  {rid:16s} n={n}  tag={tg!r:14s} scribe={sc}")

# Contiguity: for each tag, compute the runs in the catalogue-number ordering.
# A "run" = maximal consecutive stretch (in the sorted-by-number sequence) of the same tag.
seq_tags = [r[2] for r in rows if r[2] is not None]
seq_ids = [r[1] for r in rows if r[2] is not None]

# Count runs per tag
def runs_of(seq):
    runs = collections.defaultdict(int)
    prev = object()
    for x in seq:
        if x != prev:
            runs[x] += 1
        prev = x
    return runs

runs = runs_of(seq_tags)
counts = collections.Counter(seq_tags)
print("\n=== Per-tag runs vs occurrences (sorted by occurrence) ===")
print(f"{'tag':16s} {'n':>4s} {'runs':>5s} {'n/runs':>7s}")
for tg, c in counts.most_common():
    r = runs[tg]
    print(f"  {str(tg):16s} {c:4d} {r:5d} {c/r:7.2f}")

# Total runs vs total tokens -> global contiguity index
total_tok = len(seq_tags)
total_runs = sum(runs.values())
n_types = len(counts)
print(f"\nGLOBAL: tokens={total_tok} runs={total_runs} types={n_types}")
print(f"  mean run length = {total_tok/total_runs:.3f}")
print(f"  minimum possible runs (perfect blocks) = {n_types}")
print(f"  maximum possible runs (fully alternating) ~ {total_tok}")

# Hand purity: per scribe, entropy of tags
print("\n=== Per-hand tag profiles (attributed hands) ===")
hand_tags = collections.defaultdict(collections.Counter)
for n, rid, tg, sc in rows:
    if sc and sc.strip() and tg is not None:
        hand_tags[sc][tg] += 1
import math
def entropy(counter):
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    h = 0.0
    for v in counter.values():
        p = v / tot
        h -= p * math.log2(p)
    return h
print(f"N attributed hands: {len(hand_tags)}")
pure = 0
for sc in sorted(hand_tags, key=lambda s: -sum(hand_tags[s].values())):
    c = hand_tags[sc]
    tot = sum(c.values())
    h = entropy(c)
    ndist = len(c)
    if ndist == 1:
        pure += 1
    print(f"  {sc:22s} n={tot:3d} distinct_tags={ndist} H={h:.3f}  {dict(c)}")
print(f"\nHands writing exactly ONE tag-type: {pure}/{len(hand_tags)}")
