"""Probe: learn the exact textile-sign encoding in inscriptions.json.

Find every record whose transliteratedWords contain a textile candidate:
TELA, TEL, LANA, *164, *54, *54x, plus print the glyph `words` field and
support/site so we can see how cloth signs are encoded BEFORE the census.
Stdlib only.  No PYTHONIOENCODING.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

data = json.loads(DATA.read_text(encoding="utf-8"))
print(f"records: {len(data)}")

# first: dump the field keys of one record
for tid, rec in data.items():
    if isinstance(rec, dict):
        print("FIELD KEYS:", sorted(rec.keys()))
        break

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


# Textile candidate substrings (uppercased, subscripts normalised).
# TELA = GORILA cloth ideogram; *54 / *54x = cloth-type signs; LANA = wool;
# *164 was flagged a 'textile' in R378.  We cast WIDE here to LEARN, then
# narrow in the census.
CANDS = ["TELA", "TEL", "LANA", "*164", "*54", "*53", "*146", "MA-RU"]


def hit(tok: str):
    n = norm_sub(tok).upper()
    out = []
    for c in CANDS:
        if c in n:
            out.append(c)
    return out


tela_records = []
form_counter = collections.Counter()
support_counter = collections.Counter()
cand_form_counter = collections.defaultdict(collections.Counter)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    matched = []
    for t in tw:
        if not isinstance(t, str):
            continue
        cs = hit(t)
        if cs:
            matched.append((t, cs))
    if matched:
        tela_records.append((tid, rec, matched))
        for t, cs in matched:
            form_counter[t.strip()] += 1
            for c in cs:
                cand_form_counter[c][t.strip()] += 1
        support_counter[(rec.get("support") or "?").strip()] += 1

print(f"\nrecords with a textile candidate: {len(tela_records)}")
print("\n=== textile-candidate FORMS (token -> count) ===")
for f, n in form_counter.most_common():
    print(f"  {n:>4}  {f!r}")

print("\n=== which candidate substring drives each (cand -> forms) ===")
for c in CANDS:
    if cand_form_counter[c]:
        print(f"  [{c}] " + ", ".join(f"{f}({n})"
              for f, n in cand_form_counter[c].most_common(12)))

print("\n=== support distribution of textile-candidate records ===")
for s, n in support_counter.most_common():
    print(f"  {n:>4}  {s}")

print("\n=== first 25 textile-candidate records (id | site | support | glyph | tw-context) ===")
for tid, rec, matched in tela_records[:25]:
    site = (rec.get("site") or "?").strip()
    sup = (rec.get("support") or "?").strip()
    glyph = rec.get("words")
    glyph_s = glyph if isinstance(glyph, str) else (
        "".join(glyph) if isinstance(glyph, list) else repr(glyph))
    # show codepoints of glyph chars that are not ASCII
    cps = []
    if isinstance(glyph_s, str):
        for ch in glyph_s:
            if ord(ch) > 0x7F:
                cps.append(f"U+{ord(ch):05X}")
    tw = rec.get("transliteratedWords") or []
    # show a compact context window around the textile token
    toks = [str(x).strip() for x in tw]
    print(f"\n  {tid} | {site} | {sup}")
    print(f"    matched: {[m[0] for m in matched]}")
    print(f"    glyph(words): {glyph_s!r}")
    if cps:
        print(f"    glyph non-ASCII cps: {cps[:30]}")
    print(f"    tw: {toks}")
