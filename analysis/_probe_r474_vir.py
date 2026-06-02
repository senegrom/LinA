"""R474 PROBE -- learn VIR/*313 encoding on the CURRENT corpus before census.

Checks:
  1. field names + record count.
  2. Every VIR-bearing token (raw), with its host id, site, support.
  3. The token IMMEDIATELY following each VIR token (raw repr + ord dump) so we
     can SEE whether a "numeral" is a plain integer, an Aegean numeral, a
     fraction, a subscript, or a *NNN id (the R464 pitfall).
  4. All distinct *313-bearing tokens (anywhere, not just on VIR).
  5. MUL search (R442 re-verify): any token whose sign-set includes MUL.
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
data = json.loads(DATA.read_text(encoding="utf-8"))

N = sum(1 for r in data.values() if isinstance(r, dict))
print("N records:", len(data), "dict-records:", N)
fk = next(iter(data))
print("first key:", fk)
print("first record keys:", list(data[fk].keys()))
print()

SIGN_SPLIT = re.compile(r"[\-\+]")
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def signs_of(tok):
    return [p.strip("[]()") for p in SIGN_SPLIT.split(norm_sub(tok))]


def is_vir(tok):
    return "VIR" in signs_of(tok) or norm_sub(tok).startswith("VIR")


WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}


def seq(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


# ---- 1: dump VIR-bearing records, token + next-token raw -----------------
print("=== VIR tokens with NEXT-token raw repr + ord dump ===")
vir_forms = collections.Counter()
n_vir_inscr = 0
nexts = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    s = seq(rec)
    has = False
    for j, tok in enumerate(s):
        if tok == "\n" or not is_vir(tok):
            continue
        has = True
        vir_forms[tok] += 1
        # next real token
        nxt = ""
        for k in range(j + 1, len(s)):
            if s[k] != "\n":
                nxt = s[k]
                break
        nexts[nxt] += 1
    if has:
        n_vir_inscr += 1

print(f"VIR-bearing inscriptions: {n_vir_inscr}")
print(f"distinct VIR forms: {len(vir_forms)}  total attest: {sum(vir_forms.values())}")
print()
print("--- VIR forms (raw repr) ---")
for f, c in vir_forms.most_common():
    print(f"  {c:3d}  {f!r}")
print()
print("--- NEXT-token after VIR (raw repr + ords) -- INSPECT for R464 pitfall ---")
for nx, c in nexts.most_common():
    ords = [hex(ord(ch)) for ch in nx]
    print(f"  {c:3d}  {nx!r:18s} ords={ords}")
print()

# ---- 4: all *313-bearing tokens anywhere -----------------------------------
print("=== ALL *313-bearing tokens (anywhere in corpus) ===")
t313 = collections.Counter()
t313_inscr = collections.defaultdict(set)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for tok in seq(rec):
        if "*313" in tok:
            t313[tok] += 1
            t313_inscr[tok].add(tid)
for f, c in t313.most_common():
    print(f"  {c:3d}  {f!r:24s} inscr={sorted(t313_inscr[f])}")
print()

# ---- 5: MUL re-verify ------------------------------------------------------
print("=== MUL search (R442 re-verify) ===")
mul = collections.Counter()
for rec in data.values():
    if not isinstance(rec, dict):
        continue
    for tok in seq(rec):
        sg = signs_of(tok)
        if "MUL" in sg or norm_sub(tok) == "MUL" or norm_sub(tok).startswith("MUL"):
            mul[tok] += 1
print(f"MUL tokens: {dict(mul)}  (total {sum(mul.values())})")
print()

# ---- support field distribution for VIR inscriptions -----------------------
print("=== support values among VIR inscriptions ===")
sup = collections.Counter()
for rec in data.values():
    if not isinstance(rec, dict):
        continue
    if any(is_vir(t) for t in seq(rec)):
        sup[(rec.get("support") or "(none)")] += 1
for v, c in sup.most_common():
    print(f"  {c:3d}  {v!r}")
