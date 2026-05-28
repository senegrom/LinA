"""Probe R376 - inspect QA2/E/DI inscription positions and contents."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))


def find_inscriptions_with(target):
    out = []
    for tid, rec in d.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        positions = []
        for i, w in enumerate(tw):
            s = str(w).strip()
            base = s.split("+")[0]
            if base == target or s == target:
                positions.append(i)
        if positions:
            out.append((tid, rec.get("site"), rec.get("support"), positions, len(tw), tw))
    return out


for tgt in ["QA2", "E", "DI"]:
    rows = find_inscriptions_with(tgt)
    print(f"=== {tgt}: {len(rows)} inscriptions ===")
    for tid, site, sup, positions, ntw, tw in rows[:25]:
        # Header/body/footer ratio
        positions_pct = [p / max(ntw - 1, 1) for p in positions]
        positions_pct_str = ", ".join(f"{p:.2f}" for p in positions_pct)
        print(f"  {tid} site={site!r} sup={sup!r} N={ntw} positions={positions} pct=[{positions_pct_str}]")
    print()

# Total sample sizes for HT12 inspection
print("HT12 full token stream:")
r = d["HT12"]
print(r.get("transliteratedWords"))
print()
print("HT23a full token stream:")
r = d["HT23a"]
print(r.get("transliteratedWords"))
print()
print("HT34 full (E + GRA):")
r = d["HT34"]
print(r.get("transliteratedWords"))
