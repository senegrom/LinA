"""Verify the GRA+QE vs GRA+KU tablet-size confound: are GRA+QE host tablets
longer / more multi-commodity than GRA+KU host tablets?  If yes, the
secondary-basket co-occurrence signal is a tablet-size artefact."""
from __future__ import annotations
import collections
import json
import re
from pathlib import Path

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
BR = re.compile(r"[\[\]\(\)'\"]")
COMM = {"GRA": "grain", "OLE": "oil", "OLIV": "olive", "VIN": "wine", "NI": "fig",
        "CYP": "aromatic", "VIR": "personnel", "MUL": "personnel"}


def ns(t):
    return "".join(SUB.get(c, c) for c in t)


def cl(p):
    return BR.sub("", p).strip()


def adjs(tok, base):
    for ch in ns(tok).split("-"):
        if "+" not in ch:
            continue
        pr = [cl(p) for p in ch.split("+")]
        if pr and pr[0] == base:
            return pr[1:]
    return None


def bof(tok):
    return COMM.get(cl(ns(tok).split("+")[0].split("-")[0]))


data = json.loads(DATA.read_text(encoding="utf-8"))
for target in ("KU", "QE"):
    print(f"--- GRA+{target} host tablets: #commodity-classes & #content-tokens ---")
    seen = set()
    ncls, ntoks = [], []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        if not any(adjs(t, "GRA") == [target] for t in toks):
            continue
        if tid in seen:
            continue
        seen.add(tid)
        classes = set(c for t in toks if (c := bof(t)))
        ntok = sum(1 for t in toks if ns(t).strip() and ns(t).strip() != "\n")
        ncls.append(len(classes))
        ntoks.append(ntok)
        print(f"  {tid:<8} commodclasses={len(classes)} {sorted(classes)} "
              f"contenttokens={ntok}")
    if ncls:
        print(f"  >> mean #classes={sum(ncls)/len(ncls):.2f}, "
              f"mean #tokens={sum(ntoks)/len(ntoks):.1f}")
