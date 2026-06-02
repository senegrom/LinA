"""R466 probe: learn exact field names, how find-site is encoded, and verify
the anchor-toponym attestation counts/IDs/sites BEFORE building the gazetteer.

Checks:
 1. one record's keys + samples
 2. distribution of `site` values and ID-prefix codes (HT/ZA/KH/PH/PE/...)
 3. relationship between ID-prefix and `site` field (is prefix == find-site?)
 4. exact-token attestation (count, IDs, sites, supports) for the claimed
    anchors PA-I-TO, U-MI-NA-SI, SE-TO-I-JA, SU-KI-RI-TA, plus RU-KI-TO
    (must be ABSENT) and a few look-alike controls.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

raw = json.loads(DATA.read_text(encoding="utf-8"))
print("top-level type:", type(raw).__name__, "len:", len(raw))
recs = list(raw.values()) if isinstance(raw, dict) else list(raw)

# how are keys structured?
print("\nfirst 8 dict keys:", list(raw.keys())[:8] if isinstance(raw, dict) else "(list)")

sample = recs[0]
print("\nrecord keys:", list(sample.keys()))
for k in ("name", "site", "support", "context", "findspot"):
    print(f"  sample[{k!r}] = {sample.get(k)!r}")


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rec_id(rec):
    return str(rec.get("name", rec.get("id", "?")))


# ---- site field distribution ----
site_ctr = Counter((r.get("site") or "?") for r in recs)
print("\n=== `site` field distribution ===")
for s, c in site_ctr.most_common():
    print(f"   {c:4d}  {s!r}")

# ---- ID-prefix distribution (leading letters before first digit) ----
PREFIX_RE = re.compile(r"^([A-Z]+)")
pref_ctr = Counter()
pref_site = defaultdict(Counter)
for r in recs:
    rid = rec_id(r)
    m = PREFIX_RE.match(rid)
    p = m.group(1) if m else "?"
    pref_ctr[p] += 1
    pref_site[p][(r.get("site") or "?")] += 1
print("\n=== ID-prefix distribution (alpha prefix of `name`) ===")
for p, c in pref_ctr.most_common():
    sites = ", ".join(f"{s}({n})" for s, n in pref_site[p].most_common(3))
    print(f"   {p:4s} x{c:<4d}  -> sites: {sites}")

# ---- anchor + control attestation ----
TARGETS = [
    "PA-I-TO", "U-MI-NA-SI", "SE-TO-I-JA", "SU-KI-RI-TA",   # claimed anchors
    "RU-KI-TO",                                              # must be ABSENT
    "KU-NI-SU", "KO-NO-SO",                                  # Knossos tangle
    "PA-I", "PA-I-KU", "SE-TO-I", "SU-KI-RI",                # look-alike controls
]
tokctr = Counter()
tok_attest = defaultdict(list)   # token -> list of (id, site, support)
for r in recs:
    rid, site, sup = rec_id(r), (r.get("site") or "?"), (r.get("support") or "?")
    for t in tokens_of(r):
        tokctr[t] += 1
    # per-record exact counts
    toks = tokens_of(r)
    for tgt in TARGETS:
        c = toks.count(tgt)
        if c:
            tok_attest[tgt].append((rid, site, sup, c))

print("\n=== ANCHOR + CONTROL exact-token attestation ===")
for tgt in TARGETS:
    rows = tok_attest.get(tgt, [])
    tot = sum(r[3] for r in rows)
    print(f"\n{tgt}:  exact occurrences = {tot} across {len(rows)} inscription(s)")
    for rid, site, sup, c in rows:
        print(f"    {rid:10s} site={site:18s} support={sup:12s} x{c}")
    # substring-in-compound forms
    subs = sorted({tk for tk in tokctr if tgt in tk and tk != tgt})
    if subs:
        print(f"    substring-in-compound forms ({len(subs)}): " +
              ", ".join(f"{s}(x{tokctr[s]})" for s in subs[:10]))

# ---- does ID-prefix always agree with a single site? (mis-encoding check) ----
print("\n=== prefix<->site consistency (prefixes mapping to >1 site) ===")
for p, sc in sorted(pref_site.items()):
    if len(sc) > 1:
        print(f"   {p}: {dict(sc)}")
