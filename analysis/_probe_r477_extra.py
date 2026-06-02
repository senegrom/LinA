"""Probe for R477: (a) editors' English glosses for the candidate tokens, via
translatedWords aligned with transliteratedWords; (b) check a few more possible
operators / religious-formula words; (c) the religious libation set; (d) confirm
SA-RA2 is NEVER head of a personal entry (always commodity-following).
Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

# ---- editors' glosses: align transliteratedWords <-> translatedWords ----
# they are parallel streams of equal length in this corpus (incl. \n markers).
def glosses_for(token):
    g = collections.Counter()
    misaligned = 0
    for tid, v in data.items():
        if not isinstance(v, dict):
            continue
        tl = v.get("transliteratedWords") or []
        en = v.get("translatedWords") or []
        if token not in tl:
            continue
        if len(tl) != len(en):
            misaligned += 1
            continue
        for a, b in zip(tl, en):
            if a == token and isinstance(b, str) and b.strip() and b != token:
                g[b.strip()] += 1
    return g, misaligned

for tok in ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "A-DU",
            "JA-SA-SA-RA-ME", "DA-RE", "DA-ME", "MA-DI", "PA₃-NI",
            "I-RA₂", "SI-KA"]:
    g, mis = glosses_for(tok)
    print("GLOSS %-16s misaligned-docs=%d  ->  %s"
          % (tok, mis, dict(g.most_common(6)) if g else "(no English gloss / blank)"))

# ---- alignment sanity: are the two streams equal length corpus-wide? ----
eq = neq = 0
for v in data.values():
    if not isinstance(v, dict):
        continue
    if len(v.get("transliteratedWords") or []) == len(v.get("translatedWords") or []):
        eq += 1
    else:
        neq += 1
print("\nstream length equal: %d docs ; unequal: %d docs" % (eq, neq))

# ---- religious / libation formula recurring words (Zatablet/stone-vessel) ----
# Restrict to non-administrative supports and find recurring multi-unit tokens.
RELIG_SUP = {"Stone vessel", "Metal object", "Stone ladle", "Clay vessel",
             "Rock crystal", "Gold pin", "Stone libation table", "Libation table"}
relig_docs = collections.defaultdict(set)
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    if (v.get("support") or "") not in RELIG_SUP:
        continue
    for t in (v.get("transliteratedWords") or []):
        s = str(t).strip()
        if "-" in s and s.replace("-", "").isalpha():   # multi-unit syllabic
            relig_docs[s].add(tid)
print("\n=== recurring tokens on RELIGIOUS supports (docs>=3) ===")
for t, ds in sorted(relig_docs.items(), key=lambda kv: -len(kv[1])):
    if len(ds) >= 3:
        print("  %-22r docs=%d" % (t, len(ds)))

# ---- a few more possible operators: search any token appearing line-initial
#      on TABLETS, followed >50% by a commodity-or-numeral, docs>=4, AB-syllabic
#      and NOT already a known commodity/name.  (Discovery net for missed ops.)
DAMAGE = "\U0001076b"
DIV = {"𐄁", "\U00010101", "\U00010100", "\U00010102", "—", "–", ""}
def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur: lines.append(cur); cur=[]
        else:
            cur.append(t)
    if cur: lines.append(cur)
    return lines
def content(line):
    return [t for t in line if str(t).strip() not in DIV and str(t).strip()!=""]

print("\n=== A-DU derivative tokens (A-DU-*) attestation (toponym-family check) ===")
adu = collections.defaultdict(set)
for tid, v in data.items():
    if not isinstance(v, dict): continue
    for t in (v.get("transliteratedWords") or []):
        s=str(t)
        if s.startswith("A-DU"):
            adu[s].add(tid)
for t, ds in sorted(adu.items(), key=lambda kv:-len(kv[1])):
    print("  %-20r docs=%d  %s" % (t, len(ds), sorted(ds)))

print("\n=== SA-RA2 right-neighbour inventory (is it ALWAYS commodity/numeral, never a PN?) ===")
rn = collections.Counter()
for tid, v in data.items():
    if not isinstance(v, dict): continue
    tw = v.get("transliteratedWords") or []
    if "SA-RA₂" not in tw: continue
    for ln in split_lines(tw):
        cl = content(ln)
        for i,t in enumerate(cl):
            if t=="SA-RA₂":
                rn[cl[i+1] if i+1<len(cl) else "$END"] += 1
for t,c in rn.most_common():
    print("  %-16r x%d" % (t,c))
