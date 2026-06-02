"""Why does the glyph token survive is_numeral? Dump its exact codepoints as
seen by content_types, and test is_numeral on it directly."""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

INSCR = json.loads(Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
                   .read_text(encoding="utf-8"))

SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def normsub(t): return "".join(SUB.get(c, c) for c in (t or ""))

# find the surviving 'other' glyph token from KH7a / ZA18b
for rid in ("KH7a", "ZA18b"):
    r = INSCR[rid]
    for t in r["transliteratedWords"]:
        if any(0x10740 <= ord(c) <= 0x1077f for c in t) and len(t) >= 2:
            n = normsub(t)
            print(f"[{rid}] raw={t!r}")
            print(f"        codepoints raw : {[hex(ord(c)) for c in t]}")
            print(f"        normsub        : {n!r}")
            print(f"        codepoints norm: {[hex(ord(c)) for c in n]}")
            core = n.replace(",", "").replace(" ", "")
            print(f"        core           : {core!r} cps={[hex(ord(c)) for c in core]}")
            print(f"        all in 10740-1076F? {core and all(0x10740 <= ord(c) <= 0x1076F for c in core)}")
            print()
