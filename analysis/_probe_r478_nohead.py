"""Probe 5: characterise the QUANTIFIED entries that have NO head (no PN, no
COM, no hoisted COM) -- are they bare-NUM continuations, OTH-NUM, or CLF-NUM?"""
from __future__ import annotations
import json
import sys
import importlib.util
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r478", "E:/OneDrive/Coding/LinA/analysis/r478_admin_entry_template.py")
r478 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r478)

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

all_entries = []
for tid, rec in data.items():
    if not isinstance(rec, dict) or not r478.is_admin(tid, rec):
        continue
    tw = rec.get("transliteratedWords") or []
    ents = r478.build_entries(tid, tw)
    if not ents:
        continue
    for i, e in enumerate(ents):
        if "COM" not in e.slots and "PN" in e.slots and "NUM" in e.slots:
            e.hoisted_com = r478.section_header_commodity(ents, i)
    all_entries.extend(ents)

content = [e for e in all_entries if "TOTAL" not in e.slots]
quant = [e for e in content if "NUM" in e.slots]

nohead = [e for e in quant
          if "PN" not in e.slots and "COM" not in e.slots and e.hoisted_com is None]
print(f"quantified entries: {len(quant)}")
print(f"head-less quantified entries: {len(nohead)}")
print()
sig = Counter(tuple(e.types) for e in nohead)
print("Type-signatures of head-less quantified entries:")
for s, c in sig.most_common(20):
    print(f"  {c:5d}  {'-'.join(s)}")
print()
# how many head-less are bare-NUM only (just numerals) vs carry CLF/OTH?
bare = sum(1 for e in nohead if set(e.types) <= {"NUM", "PUNCT"})
has_clf = sum(1 for e in nohead if "CLF" in e.types)
has_oth = sum(1 for e in nohead if "OTH" in e.types)
print(f"  bare-NUM only (numerals, no other content): {bare}")
print(f"  carry a CLF: {has_clf}")
print(f"  carry an OTH (uncatalogued sign): {has_oth}")
print()
# show some OTH-NUM head-less examples
print("Sample head-less OTH-NUM (what are the OTH tokens?):")
shown = 0
for e in nohead:
    if "OTH" in e.types and shown < 20:
        toks = " ".join(r478.norm(t) for t in e.raw if not r478.is_punct(t))
        print(f"  {e.tid:12} {'-'.join(e.types):<18} | {toks[:45]}")
        shown += 1
