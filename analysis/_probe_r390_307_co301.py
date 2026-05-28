"""Cross-check *307 / *301 co-occurrence and position in *307-bearing inscriptions."""
from __future__ import annotations
import json
import sys
import re
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

NUM_RE = re.compile(r"^\d+$")
WS = {"", "\n", "𐄁", "—"}


def is_numeral(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False


def is_punct(s):
    return (s or "").strip() in WS


def tokens_of(rec):
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok):
    parts = re.split(r"[\-\+]", tok)
    return [p.strip("[]") for p in parts]


# Walk all *307-bearing inscriptions and capture position + adjacency
print("=== POSITIONAL + ADJACENCY ANALYSIS OF *307 IN ITS INSCRIPTIONS ===")
print()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    # Filter purely whitespace
    cleaned = [(i, t) for i, t in enumerate(tw) if t.strip() not in WS]
    if not any("*307" in t for _, t in cleaned):
        continue
    site = rec.get("site") or ""
    sup = rec.get("support") or ""
    n_real = len(cleaned)
    has301 = any("*301" in t for _, t in cleaned)
    print(f"-- {tid} ({site}, {sup}) | {n_real} non-blank tokens, has_*301={has301}")
    for j, (i, t) in enumerate(cleaned):
        if "*307" not in t:
            continue
        pos_frac = j / max(n_real - 1, 1)
        if j == 0:
            region = "INITIAL"
        elif j == n_real - 1:
            region = "FINAL"
        else:
            region = "MEDIAL"
        # next token
        nxt = cleaned[j + 1][1] if j + 1 < n_real else ""
        prv = cleaned[j - 1][1] if j - 1 >= 0 else ""
        nxt_is_num = is_numeral(nxt)
        # Look at the broader inscription context (logograms)
        all_str = " | ".join(t for _, t in cleaned)
        print(f"     token={t!r:35s} pos={j}/{n_real - 1} ({pos_frac:.2f}) region={region}")
        print(f"        prev={prv!r:25s}  next={nxt!r:15s} next_is_num={nxt_is_num}")
    print()


# Also: list inscriptions with both *301 and *307
print()
print("=== INSCRIPTIONS WITH BOTH *301 AND *307 ===")
both = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    has301 = any("*301" in t for t in tw)
    has307 = any("*307" in t for t in tw)
    if has301 and has307:
        both.append((tid, rec.get("site") or "", rec.get("support") or "", tw))

for tid, site, sup, tw in both:
    print(f" {tid} | {site} | {sup}")
    print(f"   tokens: {tw}")
    print()


# *307 co-occurrence with classic admin logograms in same inscription
print("=== *307 INSCRIPTIONS: CO-OCCURRING LOGOGRAMS ===")
ADMIN_LOGOS = ["VIR", "OLE", "GRA", "OLIV", "VIN", "CYP", "FIC", "NI", "JE",
               "KU-RO", "KI-RO", "TO-SO", "PO-NI-KI"]
co = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    if not any("*307" in t for t in tw):
        continue
    for t in tw:
        for lg in ADMIN_LOGOS:
            if lg in t:
                co[lg] += 1
                break  # one count per token
print("Admin-logogram occurrences in *307 inscriptions:")
for lg, c in co.most_common():
    print(f"  {c:4d}  {lg}")


# Numerical adjacency for *307 standalone
print()
print("=== STANDALONE '*307' numeral adjacency ===")
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    for i, t in enumerate(tw):
        if t.strip() != "*307":
            continue
        # find next non-blank token
        j = i + 1
        while j < len(tw) and is_punct(tw[j]):
            j += 1
        nxt = tw[j].strip() if j < len(tw) else ""
        # previous non-blank
        k = i - 1
        while k >= 0 and is_punct(tw[k]):
            k -= 1
        prv = tw[k].strip() if k >= 0 else ""
        print(f"  {tid:12s} prev={prv!r:25s} STAR307 next={nxt!r:15s} num={is_numeral(nxt)}")
