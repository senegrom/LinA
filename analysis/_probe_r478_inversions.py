"""Probe 4: dump the CLF-before-COM and COM-before-PN inversion entries, and
the PN+NUM entries that got a hoisted commodity, to (a) understand the CLF/COM
order and (b) verify hoisting. Reuses r478 module functions."""
from __future__ import annotations
import json
import sys
import importlib.util

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r478", "E:/OneDrive/Coding/LinA/analysis/r478_admin_entry_template.py")
r478 = importlib.util.module_from_spec(spec)
# prevent main() running
import builtins
_orig = builtins.__name__
spec.loader.exec_module(r478)

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

# rebuild entries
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


def render_line(e):
    toks = [r478.norm(t) for t in e.raw if not r478.is_punct(t)]
    return " ".join(toks)


print("=== CLF-before-COM entries (raw types contain CLF then COM) ===")
n = 0
for e in content:
    if e.damaged:
        continue
    # find first CLF and first COM position
    types = e.types
    if "CLF" in types and "COM" in types:
        ci = types.index("CLF")
        coi = types.index("COM")
        if ci < coi:
            n += 1
            print(f"  {e.tid:12} types={'-'.join(types):<24} | {render_line(e)[:55]}")
print(f"  total CLF<COM: {n}")
print()

print("=== COM-before-PN entries ===")
n = 0
for e in content:
    if e.damaged:
        continue
    types = e.types
    if "COM" in types and "PN" in types:
        coi = types.index("COM")
        pi = types.index("PN")
        if coi < pi:
            n += 1
            print(f"  {e.tid:12} types={'-'.join(types):<24} | {render_line(e)[:55]}")
print(f"  total COM<PN: {n}")
print()

print("=== PN+NUM entries that received a hoisted commodity (sample 25) ===")
n = 0
shown = 0
for e in content:
    if e.hoisted_com is not None and "COM" not in e.slots and "PN" in e.slots and "NUM" in e.slots:
        n += 1
        if shown < 25:
            print(f"  {e.tid:12} hoist={e.hoisted_com:<8} | {render_line(e)[:50]}")
            shown += 1
print(f"  total PN+NUM with hoisted COM: {n}")
print()

print("=== entries with >=2 NUM tokens (multi-amount lines) sample ===")
shown = 0
for e in content:
    if e.types.count("NUM") >= 2 and shown < 15:
        print(f"  {e.tid:12} types={'-'.join(e.types):<24} | {render_line(e)[:50]}")
        shown += 1
