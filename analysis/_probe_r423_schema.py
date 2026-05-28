"""Probe the inscriptions.json schema + key field distributions for R423."""
from __future__ import annotations
import json, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

recs = json.loads(DATA.read_text(encoding="utf-8"))
print("TYPE:", type(recs), "LEN:", len(recs))
if isinstance(recs, dict):
    recs = list(recs.values())
print("first record keys:", sorted(recs[0].keys()))
print()
# Show 3 sample records fully
for r in recs[:3]:
    print("=" * 60)
    for k, v in r.items():
        vs = repr(v)
        if len(vs) > 300:
            vs = vs[:300] + "...<trunc>"
        print(f"  {k}: {vs}")
print()

# Field coverage
keys = Counter()
for r in recs:
    for k in r.keys():
        keys[k] += 1
print("FIELD COVERAGE (count of records with field):")
for k, c in keys.most_common():
    print(f"  {k:20s} {c}")
print()

# Site field?
for cand in ("site", "findspot", "place", "location", "provenance"):
    if cand in keys:
        c = Counter(str(r.get(cand)) for r in recs)
        print(f"SITE-CANDIDATE '{cand}' top:", c.most_common(20))
        print()

# Support field?
for cand in ("support", "supportType", "objectType", "type", "medium", "material", "object"):
    if cand in keys:
        c = Counter(str(r.get(cand)) for r in recs)
        print(f"SUPPORT-CANDIDATE '{cand}' top:", c.most_common(30))
        print()

# Transcription/token field?
for cand in ("transcription", "transliteration", "text", "tokens", "words", "signs", "wordsInInscription", "content"):
    if cand in keys:
        print(f"TOKEN-CANDIDATE '{cand}' sample types:")
        for r in recs[:5]:
            v = r.get(cand)
            print("   ", type(v), repr(v)[:200])
        print()
