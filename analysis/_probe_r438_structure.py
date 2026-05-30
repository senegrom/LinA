"""Probe: inspect inscriptions.json structure for R438 toponym attestations."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))
print("N inscriptions:", len(data))

# Inspect a few records to see fields
keys_seen = {}
for k, rec in data.items():
    if isinstance(rec, dict):
        for fk in rec.keys():
            keys_seen[fk] = keys_seen.get(fk, 0) + 1
print("\nAll record fields and counts:")
for fk, n in sorted(keys_seen.items(), key=lambda x: -x[1]):
    print(f"  {fk:<28} {n}")

# Show one full record
print("\n--- sample record ---")
for k, rec in data.items():
    if isinstance(rec, dict) and rec.get("transliteratedWords"):
        print("key:", k)
        for fk, fv in rec.items():
            sv = repr(fv)
            if len(sv) > 200:
                sv = sv[:200] + "..."
            print(f"  {fk}: {sv}")
        break

# Now search for the secure anchors
ANCHORS = ["PA-I-TO", "U-MI-NA-SI", "SE-TO-I-JA", "SU-KI-RI-TA",
           "KU-DO-NI", "TU-RI-SA", "TU-RI-SO", "PA-I-TO-NA",
           "KU-NI-SU", "SU-KI-RI-TE-I-JA"]

WORD_DIV = "\U00010101"

def toks(rec):
    tw = rec.get("transliteratedWords") or []
    return [t.strip() for t in tw if isinstance(t, str)]

print("\n=== ANCHOR ATTESTATIONS (exact token match) ===")
for anc in ANCHORS:
    hits = []
    for k, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = toks(rec)
        norm = [t for t in tw]
        if anc in norm:
            site = (rec.get("site") or "").strip()
            sup = (rec.get("support") or "").strip()
            name = (rec.get("name") or k).strip()
            hits.append((name, site, sup, k))
    print(f"\n{anc}: {len(hits)} attestation(s)")
    for name, site, sup, k in hits:
        print(f"    {name:<14} site={site:<16} support={sup:<12} key={k}")
