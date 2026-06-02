"""R469 probe -- confirm KI-RO encoding, field names, and dump every KI-RO record.

Goal: learn exact field names, confirm KI-RO spelling/encoding, and see the raw
lines of every KI-RO-bearing inscription BEFORE the census. Also guard against
look-alikes (KI-RO-... compounds, KI-RA-... etc.) and the subscript-numeral bug.
"""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(CORPUS, encoding="utf-8"))

print("Total records:", len(raw))
# 1. field-name survey on a few records
sample = next(iter(raw.values()))
print("\nField names on a sample record:", sorted(sample.keys()))

# 2. confirm the transliteration field name everywhere
field_counter = Counter()
for v in raw.values():
    if isinstance(v, dict):
        for k in v.keys():
            field_counter[k] += 1
print("\nField presence counts (top):")
for k, c in field_counter.most_common():
    print("   %-28s %d" % (k, c))

# 3. KI-RO exact-token tablets + any KI-RO* look-alikes
def tw(v):
    return v.get("transliteratedWords") or []

exact = []
lookalikes = Counter()
for tid, v in raw.items():
    if not isinstance(v, dict):
        continue
    toks = tw(v)
    if "KI-RO" in toks:
        exact.append(tid)
    for t in toks:
        if isinstance(t, str) and t.startswith("KI-R") and t != "KI-RO":
            lookalikes[t] += 1
        if isinstance(t, str) and t.startswith("KI-") and t.endswith("RO") and t != "KI-RO":
            lookalikes[t] += 1

print("\nExact 'KI-RO' token tablets (n=%d):" % len(exact), exact)
print("\nKI-R* / KI-...RO look-alike tokens (guard against conflation):")
for t, c in lookalikes.most_common():
    print("   %r  x%d" % (t, c))

# also scan for any token *containing* 'KI-RO' as substring (compounds)
containing = Counter()
for v in raw.values():
    if not isinstance(v, dict):
        continue
    for t in tw(v):
        if isinstance(t, str) and "KI-RO" in t and t != "KI-RO":
            containing[t] += 1
print("\nTokens CONTAINING 'KI-RO' (compounds, not the bare word):")
for t, c in containing.most_common():
    print("   %r  x%d" % (t, c))

# 4. dump lines of every exact KI-RO tablet
def lines(toks):
    L, c = [], []
    for t in toks:
        if t == "\n":
            if c:
                L.append(c); c = []
        else:
            c.append(t)
    if c:
        L.append(c)
    return L

print("\n" + "=" * 70)
print("RAW LINES OF EVERY KI-RO TABLET")
print("=" * 70)
for tid in exact:
    v = raw[tid]
    print("\n#### %s   site=%r support=%r  (KU-RO present: %s)"
          % (tid, v.get("site"), v.get("support"), "KU-RO" in tw(v)))
    for i, ln in enumerate(lines(tw(v))):
        print("   L%-2d %s" % (i, " ".join(repr(x) if not x.isprintable() else x for x in ln)))

# 5. show numeral-token zoo around KI-RO to confirm parsing (subscript bug guard)
print("\n" + "=" * 70)
print("NUMERAL-ADJACENT TOKEN ZOO (tokens that follow KI-RO within a line)")
print("=" * 70)
adj = Counter()
for tid in exact:
    for ln in lines(tw(raw[tid])):
        for j, t in enumerate(ln):
            if t == "KI-RO":
                for nxt in ln[j+1:j+4]:
                    adj[nxt] += 1
for t, c in adj.most_common():
    printable = t if t.isprintable() else repr(t)
    print("   %r  isdigit=%s  x%d" % (printable, (isinstance(t, str) and t.isdigit()), c))
