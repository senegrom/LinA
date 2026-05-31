"""Probe: inspect the 3 weak SUBSTITUTION-CAND flags (OLE-KA, VIN-SA-RO, CYP-KU-PA)."""
from __future__ import annotations
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def flat(rec):
    return " ".join("/" if str(t).strip() == "\n" else str(t).strip()
                    for t in (rec.get("transliteratedWords") or [])
                    if str(t).strip() != "")


def find_pairs(logo_base, word):
    print(f"\n=== Inscriptions with both {logo_base} and {word} ===")
    n = 0
    for tid, rec in inscr.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
        bases = {t.split("+")[0] for t in toks}
        if logo_base in bases and word in toks:
            print(f"  [{tid}] ({rec.get('site')}): {flat(rec)}")
            n += 1
    print(f"  -> {n} inscriptions")


find_pairs("OLE", "KA")
find_pairs("VIN", "SA-RO")
find_pairs("CYP", "KU-PA")
