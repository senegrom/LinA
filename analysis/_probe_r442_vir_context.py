"""Probe: VIR token context -- bare-VIR check, numeral adjacency, neighbours,
scribe attribution, support type, and full inscription dumps for the key forms.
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

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

WS = {"", "\n", "𐄁", "—", "\U00010101", "\U0001076b"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉½⅓⅔¼¾⅕")


def is_num(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


def raw_toks(rec):
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def clean_toks(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


# 1. Does a BARE 'VIR' token (exactly) ever occur?
bare_vir = 0
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    for t in clean_toks(rec):
        if t == "VIR":
            bare_vir += 1
print(f"Bare exact-'VIR' tokens: {bare_vir}")
print("(VIR+[?] = VIR with an UNREAD adjunct in the ligature slot, per GORILA "
      "transcription -- the bracket marks damage, not a separate sign.)")
print()

# 2. For each VIR form: numeral adjacency (next real token after the VIR token),
#    immediate previous token, scribe, support.
print("=== PER-FORM CONTEXT (numeral-adjacency, prev/next neighbours) ===")
forms = collections.defaultdict(lambda: {
    "n": 0, "numnext": 0, "numprev": 0, "scribes": collections.Counter(),
    "support": collections.Counter(), "nextc": collections.Counter(),
    "prevc": collections.Counter(), "examples": []})

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    support = (rec.get("support") or "").strip() or "(none)"
    site = (rec.get("site") or "").strip()
    ct = clean_toks(rec)
    for j, t in enumerate(ct):
        if "VIR" not in t:
            continue
        d = forms[t]
        d["n"] += 1
        d["scribes"][scribe] += 1
        d["support"][support] += 1
        nxt = ct[j + 1] if j + 1 < len(ct) else ""
        prv = ct[j - 1] if j - 1 >= 0 else ""
        if is_num(nxt):
            d["numnext"] += 1
        if is_num(prv):
            d["numprev"] += 1
        d["nextc"][nxt or "(end)"] += 1
        d["prevc"][prv or "(start)"] += 1
        if len(d["examples"]) < 3:
            d["examples"].append((tid, site, prv, t, nxt))

for t in sorted(forms, key=lambda x: -forms[x]["n"]):
    d = forms[t]
    print(f"\n  {t!r}  n={d['n']}  numNEXT={d['numnext']} numPREV={d['numprev']}")
    print(f"     scribes : {dict(d['scribes'].most_common(5))}")
    print(f"     support : {dict(d['support'].most_common(5))}")
    print(f"     next    : {dict(d['nextc'].most_common(6))}")
    print(f"     prev    : {dict(d['prevc'].most_common(6))}")
    for ex in d["examples"]:
        print(f"     ex {ex[0]} @{ex[1]}: ...{ex[2]!r} [{ex[3]!r}] {ex[4]!r}...")
