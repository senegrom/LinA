"""Probe: inspect data structure + find tokens relevant to R441."""
from __future__ import annotations
import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print("N inscriptions:", len(inscr))
# sample a record
for tid, rec in inscr.items():
    print("Sample tid:", tid)
    print("keys:", list(rec.keys()))
    print("transliteratedWords:", rec.get("transliteratedWords"))
    print("support:", rec.get("support"))
    print("site:", rec.get("site"))
    break

# Frequency of all tokens (base, split on +)
tok_freq = collections.Counter()
base_freq = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s:
            continue
        tok_freq[s] += 1
        base_freq[s.split("+")[0]] += 1

print("\n--- Tokens containing KU-NI-SU ---")
for t, c in tok_freq.most_common():
    if "KU-NI-SU" in t or "KU-NI" in t:
        print(f"  {t!r}: {c}")

print("\n--- Tokens starting with NI (and bare NI) ---")
for t, c in sorted(tok_freq.items()):
    if t == "NI" or t.startswith("NI-") or t.startswith("NI+"):
        print(f"  {t!r}: {c}")

print("\n--- FIC tokens ---")
for t, c in tok_freq.most_common():
    if "FIC" in t:
        print(f"  {t!r}: {c}")

print("\n--- Bare GRA / OLE / VIN / CYP / OLIV counts ---")
for lg in ["GRA", "OLE", "VIN", "CYP", "OLIV", "NI", "FIC"]:
    print(f"  {lg}: base_freq={base_freq.get(lg,0)}  exact_token={tok_freq.get(lg,0)}")

print("\n--- Top 40 multi-syllable hyphenated tokens (potential commodity words) ---")
hyph = collections.Counter()
for t, c in tok_freq.items():
    if "-" in t and "+" not in t and not t.startswith("*"):
        hyph[t] += c
for t, c in hyph.most_common(40):
    print(f"  {t!r}: {c}")
