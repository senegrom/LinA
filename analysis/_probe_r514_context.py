"""R514 probe 2: quantity availability + co-occurrence context per adjunct, and
the NI-TE adjacency (R484 mentioned 'NI+TE' / 'NI|TE').  Stdlib only."""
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

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC = {"¹⁄₂": 0.5, "¹⁄₃": 1/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1/6,
        "¹⁄₈": 0.125, "²⁄₃": 2/3, "³⁄₄": 0.75, "1/2": 0.5}
BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")
COMMODITY = {"GRA": "grain", "OLE": "oil", "OLIV": "olive", "VIN": "wine",
             "NI": "fig", "CYP": "aromatic", "VIR": "personnel", "MUL": "personnel"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def clean(p):
    return BRACKET_RE.sub("", p).strip()


def base_adjuncts(tok, base):
    for chunk in norm_sub(tok).split("-"):
        if "+" not in chunk:
            continue
        parts = [clean(p) for p in chunk.split("+")]
        if parts and parts[0] == base:
            return [a if a else "?" for a in parts[1:]]
    return None


def is_int(s):
    return bool(NUM_RE.match(s.strip()))


def read_qty(toks, start):
    val, has, frac = 0.0, False, False
    i = start
    n = len(toks)
    while i < n:
        t = toks[i].strip() if isinstance(toks[i], str) else ""
        if t in WORD_DIV:
            i += 1
            continue
        break
    while i < n:
        t = toks[i].strip() if isinstance(toks[i], str) else ""
        if t in WORD_DIV:
            i += 1
            continue
        if t == "\n" or t == "" or DAMAGE in t:
            break
        if is_int(t):
            val += int(t); has = True; i += 1; continue
        if t in FRAC:
            val += FRAC[t]; has = True; frac = True; i += 1; continue
        if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in t):
            has = True; i += 1; continue
        break
    return (val if has else None), frac


def base_of(tok):
    n = clean(norm_sub(tok).split("+")[0].split("-")[0])
    return COMMODITY.get(n)


data = json.loads(DATA.read_text(encoding="utf-8"))

# quantity availability per adjunct for each base
for base in ("GRA", "VIN"):
    print(f"\n=== {base} adjunct quantity + tablet co-occurrence ===")
    rows = collections.defaultdict(lambda: {"n": 0, "q": [], "frac": 0,
                                            "cooc": collections.Counter()})
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        tab = set(c for t in toks if (c := base_of(t)))
        for i, tok in enumerate(toks):
            adjs = base_adjuncts(tok, base)
            if adjs is None:
                continue
            adj = "+".join(adjs)
            q, fr = read_qty(toks, i + 1)
            r = rows[adj]
            r["n"] += 1
            if q is not None:
                r["q"].append(q)
            if fr:
                r["frac"] += 1
            for c in tab:
                if c != COMMODITY.get(base):
                    r["cooc"][c] += 1
    for adj in sorted(rows, key=lambda a: -rows[a]["n"]):
        r = rows[adj]
        qs = sorted(r["q"])
        med = qs[len(qs)//2] if qs else None
        print(f"  {base}+{adj:<8} n={r['n']:<3} qN={len(qs):<3} "
              f"med={med if med is None else round(med,2)} frac={r['frac']} "
              f"cooc={dict(r['cooc'])}")

# NI followed by TE? bare-NI then look at next content token
print("\n=== bare-NI: what follows it (next content token)? ===")
follow = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for i, t in enumerate(toks):
        if norm_sub(t).strip() != "NI":
            continue
        # next non-divider token
        j = i + 1
        while j < len(toks):
            nx = norm_sub(toks[j]).strip()
            if nx in WORD_DIV or nx == "":
                j += 1
                continue
            break
        nxt = norm_sub(toks[j]).strip() if j < len(toks) else "(end)"
        if is_int(nxt) or nxt in FRAC:
            follow["<numeral>"] += 1
        elif any(0x10740 <= ord(c) <= 0x1077F for c in nxt):
            follow["<aegean-num>"] += 1
        else:
            follow[nxt[:10]] += 1
for k, n in follow.most_common(20):
    print(f"  {k:<14} {n}")
