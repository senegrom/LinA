"""R474 PROBE 2 -- validate VIR headcounts: inspect the high/suspicious counts
in their host-record context to rule out the R464 *NNN / subscript pitfall and
damaged-numeral inflation. Print each VIR occurrence as a windowed slice.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

SIGN_SPLIT = re.compile(r"[\-\+]")
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def signs_of(tok):
    return [p.strip("[]()") for p in SIGN_SPLIT.split(norm_sub(tok))]


def is_vir(tok):
    return "VIR" in signs_of(tok) or norm_sub(tok).startswith("VIR")


def seq(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


# windowed dump of every VIR occurrence: 2 before .. VIR .. 2 after
print("=== EVERY VIR occurrence, windowed (id @site/support: ..prev2 [VIR] next2..) ===")
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    s = [t for t in seq(rec) if t != "\n"]
    site = rec.get("site")
    sup = rec.get("support")
    for j, tok in enumerate(s):
        if not is_vir(tok):
            continue
        lo = max(0, j - 2)
        hi = min(len(s), j + 3)
        window = s[lo:j] + [f"<<{tok}>>"] + s[j + 1:hi]
        print(f"  {tid:10s} @{str(site)[:12]:12s}/{str(sup)[:8]:8s}: {window}")
print()

# Is there any token of the form bare-integer that is actually a *NNN sign id?
# Check: do tokens like '234','235','140' EVER appear elsewhere as '*234' etc.?
print("=== sanity: do bare-int next-tokens collide with *NNN sign-ids? ===")
allstar = set()
allbareint = set()
for rec in data.values():
    if not isinstance(rec, dict):
        continue
    for t in seq(rec):
        tn = norm_sub(t).strip()
        m = re.match(r"^\*(\d+)[a-z]?$", tn)
        if m:
            allstar.add(m.group(1))
        if re.match(r"^\d+$", tn):
            allbareint.add(tn)
suspicious = sorted(allbareint & allstar, key=lambda x: int(x))
print(f"bare integers that ALSO exist as *NNN ids: {suspicious[:40]}")
print("(this is expected overlap for small numbers; what matters is whether the")
print(" token AFTER VIR is written with or without the '*'. The windows above")
print(" show the '*' is present on sign-ids, absent on counts.)")
