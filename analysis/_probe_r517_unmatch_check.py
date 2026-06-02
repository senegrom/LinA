#!/usr/bin/env python3
r"""Probe: confirm that h-initial comparands (a) syllabify into a non-empty
CV-skeleton (so they are counted as 'matchable entries' by family_refs_by_len)
yet (b) are flagged structurally_unmatchable() (onset h unreachable), and so
NEVER contribute a pooled-null hit.  This decides how to phrase the bottom line
and the per-family 'matchable entries' header accurately.
"""
import importlib.util
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r517", "E:/OneDrive/Coding/LinA/analysis/r517_nonlinb_comparand_tests.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

for cv in ["ha-pa-la", "hu-wa", "ha-da", "he-pa", "hu-ri",
           "sa-ma", "te-su-pa", "ta-ru"]:
    sy = m.syllabify(cv)
    print(f"{cv:10s} syllabify_ok={bool(sy)} "
          f"unmatchable={m.structurally_unmatchable(cv)}")

# Count, per family: total entries, syllabify-ok entries, and TRULY-matchable
# entries (syllabify-ok AND not structurally unmatchable).
print()
for fam, entries in m.FAMILIES.items():
    tot = len(entries)
    syl_ok = sum(1 for cv, *_ in entries if m.syllabify(cv))
    truly = sum(1 for cv, *_ in entries
                if m.syllabify(cv) and not m.structurally_unmatchable(cv))
    unr = [cv for cv, *_ in entries if m.structurally_unmatchable(cv)]
    print(f"{fam:10s} total={tot} syllabify_ok={syl_ok} truly_matchable={truly} "
          f"unreachable={unr}")
