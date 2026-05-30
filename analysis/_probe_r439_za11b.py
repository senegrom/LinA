"""Probe ZA11b: why MIXED?"""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

data = json.loads((Path("E:/OneDrive/Coding/LinA") / "data" / "lineara.xyz" /
                   "inscriptions.json").read_text(encoding="utf-8"))
rec = data["ZA11b"]
print("support:", rec.get("support"))
raw = [str(t) for t in (rec.get("transliteratedWords") or [])]
print("raw tokens:")
for t in raw:
    cps = " ".join(f"U+{ord(c):04X}" for c in t)
    print(f"   {t!r:30}  {cps}")
