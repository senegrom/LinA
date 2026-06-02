"""R470 probe: confirm support vocabulary, tablet restriction, the raw
commodity-logogram token forms in THIS dataset, and print a few
multi-commodity tablet token streams so we can eyeball logogram-vs-numeral
separation (R464 pitfall) before building the co-occurrence matrix.

Stdlib only. Windows: E:/ forward-slash paths.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
raw = json.loads(DATA.read_text(encoding="utf-8"))

print("type(raw) =", type(raw).__name__, " len =", len(raw))
print()

# ---- support distribution (the tablet restriction) ----
support = collections.Counter()
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    support[str(rec.get("support") or "").strip() or "(none)"] += 1
print("=== support distribution ===")
for s, n in support.most_common():
    print(f"  {n:>5}  {s!r}")
print()

# ---- field keys of a known multi-commodity tablet ----
rec = raw.get("HT14")
print("=== HT14 field keys ===")
print(sorted(rec.keys()))
print()
print("=== HT14 support / site / name ===")
print("support:", repr(rec.get("support")), " site:", repr(rec.get("site")),
      " name:", repr(rec.get("name")))
print()

# ---- R449 commodity inventory (rolled-up base classes) ----
BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG",
    "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE",
    "TELA": "TELA", "TEL": "TELA", "*164": "TELA", "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "BOSm": "LIVESTOCK", "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK", "OVISm": "LIVESTOCK", "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK", "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK", "SUSm": "LIVESTOCK", "SUSf": "LIVESTOCK",
    "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x", "*308": "*30x",
}

# Inventory of EVERY raw token whose split("+")[0] maps to a commodity class,
# restricted to Tablet/Lames supports. Also collect the *bare* tokens that look
# like uppercase ideograms but are NOT in BASE_CLASS, so we don't miss a
# commodity sign R449 omitted.
TABLET_SUPPORTS = {"Tablet", "Lames (short thin tablet)"}
NUM_RE = re.compile(r"^\d+$")

raw_commodity_tokens = collections.Counter()      # raw token -> count (on tablets)
unmapped_upper = collections.Counter()            # uppercase-ish, not a commodity
example_tok_for_class = collections.defaultdict(collections.Counter)

# A loose "looks like an ideogram / sign label" detector: contains an ASCII
# uppercase letter OR starts with '*' followed by digits. This is ONLY for
# discovery in the probe (to surface candidate commodity signs); the real
# pipeline uses the positive BASE_CLASS whitelist.
def looks_ideogramish(tok: str) -> bool:
    if not isinstance(tok, str):
        return False
    t = tok.strip()
    if not t:
        return False
    if t.startswith("*") and t[1:].split("+")[0].rstrip("FMmf").isdigit():
        return True
    base = t.split("+")[0]
    return base.isupper() and base.isascii() and any(c.isalpha() for c in base)

for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if str(rec.get("support") or "").strip() not in TABLET_SUPPORTS:
        continue
    tw = rec.get("transliteratedWords") or []
    for tok in tw:
        if not isinstance(tok, str):
            continue
        base = tok.split("+")[0]
        cls = BASE_CLASS.get(base)
        if cls is not None:
            raw_commodity_tokens[tok] += 1
            example_tok_for_class[cls][tok] += 1
        elif looks_ideogramish(tok) and not NUM_RE.match(tok.strip()):
            unmapped_upper[tok] += 1

print("=== raw commodity tokens on Tablet/Lames (mapped via BASE_CLASS) ===")
for tok, n in raw_commodity_tokens.most_common(80):
    print(f"  {n:>5}  {tok!r:20} -> {BASE_CLASS[tok.split('+')[0]]}")
print()

print("=== example raw tokens per rolled-up class (top 6 each) ===")
for cls in sorted(example_tok_for_class):
    items = example_tok_for_class[cls].most_common(6)
    print(f"  {cls:<11}: " + ", ".join(f"{t!r}({n})" for t, n in items))
print()

print("=== 'ideogram-ish' tokens NOT in BASE_CLASS (candidate missed commodities) ===")
print("    (manually inspect; many will be SYLLABOGRAM clusters or sign IDs,")
print("     NOT commodities -- this is the discovery net, not the whitelist)")
for tok, n in unmapped_upper.most_common(60):
    print(f"  {n:>5}  {tok!r}")
print()

# ---- token streams of a few multi-commodity tablets (eyeball numeral split) ----
print("=== token streams of sample multi-commodity tablets ===")
for tid in ("HT14", "HT30", "HT27a", "HT100", "KH5", "KH7a"):
    rec = raw.get(tid)
    if not rec:
        continue
    tw = rec.get("transliteratedWords") or []
    print(f"--- {tid} (support={rec.get('support')!r} site={rec.get('site')!r}) ---")
    # show tokens with their classification verdict
    pretty = []
    for tok in tw:
        if tok == "\n":
            pretty.append("|NL|")
            continue
        base = tok.split("+")[0] if isinstance(tok, str) else tok
        cls = BASE_CLASS.get(base) if isinstance(tok, str) else None
        if cls:
            pretty.append(f"[{tok}=>{cls}]")
        elif isinstance(tok, str) and NUM_RE.match(tok.strip()):
            pretty.append(f"<{tok}>")  # integer numeral
        else:
            pretty.append(repr(tok))
    print("   " + " ".join(pretty))
    print()
