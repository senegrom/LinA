"""R506 PROBE -- confirm SA-RA2 / A-DU spellings, A-DU-X derivatives, and pull
the full attestation set with line structure, neighbours, and numerals.

Read-only.  Stdlib.  Python 3.14.  Prints to stdout (also saved by caller via
redirect if desired).
"""
from __future__ import annotations

import collections
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)

NL = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d", "\U0001076e"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", DAMAGE} | DIVIDERS

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


# ---- 1. confirm exact spellings of SA-RA2 / A-DU and any subscript variants
print("=" * 70)
print("1. SPELLING CENSUS: tokens whose normalised form starts SA-RA or A-DU")
print("=" * 70)
spell = collections.Counter()
adu_deriv = collections.Counter()   # A-DU-* multi-unit derivatives
for v in DATA.values():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s:
            continue
        ns = norm_sub(s)
        if ns.startswith("SA-RA") or ns == "SA-RA2" or s.startswith("SA-RA"):
            spell[("SARA-fam", s)] += 1
        if ns == "A-DU" or ns.startswith("A-DU"):
            spell[("ADU-fam", s)] += 1
            if ns != "A-DU":
                adu_deriv[s] += 1
for (fam, s), c in sorted(spell.items()):
    print(f"   {fam:10s} {repr(s):30s} x{c}  (norm={norm_sub(s)})")
print()
print("   A-DU-* derivative types (norm != 'A-DU'):")
for s, c in adu_deriv.most_common():
    print(f"      {repr(s):30s} x{c}")
print()


# ---- 2. line-structure harvest for the two target tokens ----
def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NL:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content(line):
    return [t for t in line if str(t).strip() not in SEP and str(t).strip() != ""]


def content_lines(tw):
    out = []
    for ln in split_lines(tw):
        c = content(ln)
        if c:
            out.append(c)
    return out


def harvest(target_norm):
    rows = []
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        norm_tw = [norm_sub(str(t).strip()) for t in tw]
        if target_norm not in norm_tw:
            continue
        cls = content_lines(tw)
        n = len(cls)
        for li, cl in enumerate(cls):
            ncl = [norm_sub(str(t).strip()) for t in cl]
            for ci, nt in enumerate(ncl):
                if nt != target_norm:
                    continue
                left = cl[ci - 1] if ci > 0 else "^"
                right = cl[ci + 1] if ci + 1 < len(cl) else "$"
                slot = ("STANDALONE" if n <= 1 else
                        "DOC-INIT" if li == 0 else
                        "DOC-FINAL" if li == n - 1 else "DOC-MED")
                lpos = ("L-INIT" if ci == 0 else
                        "L-FINAL" if ci + 1 == len(cl) else "L-MED")
                rows.append({
                    "tid": tid,
                    "site": (v.get("site") or "?").strip(),
                    "support": (v.get("support") or "?").strip(),
                    "slot": slot, "lpos": lpos,
                    "left": str(left), "right": str(right),
                    "line": " ".join(str(t) for t in cl),
                    "nlines": n,
                    "full": " | ".join(" ".join(str(t) for t in c) for c in cls),
                })
    return rows


for tgt in ("SA-RA2", "A-DU"):
    print("=" * 70)
    print(f"2. FULL ATTESTATIONS of {tgt}")
    print("=" * 70)
    rows = harvest(tgt)
    print(f"   N occ = {len(rows)}; N docs = {len({r['tid'] for r in rows})}")
    print(f"   sites    : {dict(collections.Counter(r['site'] for r in rows))}")
    print(f"   supports : {dict(collections.Counter(r['support'] for r in rows))}")
    print(f"   doc-slot : {dict(collections.Counter(r['slot'] for r in rows))}")
    print(f"   line-pos : {dict(collections.Counter(r['lpos'] for r in rows))}")
    print(f"   rights   : {dict(collections.Counter(r['right'] for r in rows).most_common(12))}")
    print(f"   lefts    : {dict(collections.Counter(r['left'] for r in rows).most_common(8))}")
    print("   per-occurrence (tid | site | slot | lpos | line):")
    for r in rows:
        print(f"      {r['tid']:12s} {r['site'][:4]:4s} {r['slot']:10s} "
              f"{r['lpos']:7s} | {r['line'][:55]}")
    print("   FULL DOCS (all content lines):")
    seen = set()
    for r in rows:
        if r["tid"] in seen:
            continue
        seen.add(r["tid"])
        print(f"      {r['tid']:12s}: {r['full'][:110]}")
    print()
