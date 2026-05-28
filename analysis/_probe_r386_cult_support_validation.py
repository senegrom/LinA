"""Probe: validate that cult tokens are CONCENTRATED in cult-bearing supports
(Zf, Zg) -- supporting the 'Verdict B is support-confounded' interpretation."""
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

CULT_TOKENS = {
    "JA-SA-SA-RA-ME", "A-TA-I-*301-WA-JA", "U-NA-KA-NA-SI",
    "I-PI-NA-MA", "I-DA-MA-TE", "I-DA", "(JA-)PA-DE",
    "JA-PA-DE", "PA-DE", "DI-DI-KA-SE", "QE-RA2-U", "TA-NA-I",
}

# Where are cult tokens found?  by support and by tid-pattern
support_ct = collections.Counter()
tidcode_ct = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        if str(t).strip() in CULT_TOKENS:
            sup = (rec.get("support") or "").strip()
            support_ct[sup] += 1
            # Try to extract Zf/Zg/Wb pattern from tid
            import re
            m = re.search(r'^[A-Z]{2,3}(Z[a-z]\d*|W[a-z]\d*|\d+)', tid or "")
            tidcode_ct[m.group(1) if m else "(other)"] += 1
            break

print("CULT-TOKEN OCCURRENCES (inscriptions containing >=1 cult token):")
print(f"  total: {sum(support_ct.values())}")
print()
print("  by SUPPORT:")
for s, n in sorted(support_ct.items(), key=lambda kv: -kv[1]):
    print(f"    {n:5d}  {s}")
print()
print("  by TID-CODE (Zf=libation table, Zg=stone cup, Wb=sealing, etc.):")
for c, n in sorted(tidcode_ct.items(), key=lambda kv: -kv[1])[:15]:
    print(f"    {n:5d}  {c}")
