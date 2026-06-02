#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R494 probe: coverage of non-empty scribe by support x site; scribe-id forms."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)
vals = [r for r in raw.values() if isinstance(r, dict)]

def has_scribe(r):
    s = (r.get("scribe") or "").strip()
    return s != ""

n = len(vals)
n_attr = sum(1 for r in vals if has_scribe(r))
print(f"N records = {n}; non-empty scribe = {n_attr} ({100*n_attr/n:.1f}%)")

# Coverage by support
print("\nATTRIBUTION RATE BY SUPPORT:")
by_sup_tot = collections.Counter((r.get('support') or '(none)') for r in vals)
by_sup_att = collections.Counter((r.get('support') or '(none)') for r in vals if has_scribe(r))
for sup, tot in by_sup_tot.most_common():
    a = by_sup_att.get(sup, 0)
    print(f"  {sup!r:30s} {a:4d}/{tot:4d}  ({100*a/tot:5.1f}%)")

# Coverage by site
print("\nATTRIBUTION RATE BY SITE (top 15 by total):")
by_site_tot = collections.Counter((r.get('site') or '(none)') for r in vals)
by_site_att = collections.Counter((r.get('site') or '(none)') for r in vals if has_scribe(r))
for site, tot in by_site_tot.most_common(15):
    a = by_site_att.get(site, 0)
    print(f"  {site!r:22s} {a:4d}/{tot:4d}  ({100*a/tot:5.1f}%)")

# Distinct scribe strings
scribes = collections.Counter((r.get('scribe') or '').strip() for r in vals if has_scribe(r))
print(f"\nDISTINCT scribe strings = {len(scribes)}")
print("All scribe strings (sorted), with doc counts:")
for s, c in sorted(scribes.items()):
    print(f"  {c:4d}  {s!r}")

# Parse scribe-id structure: site-prefix + series + 'Scribe N'
print("\nSCRIBE-ID STRUCTURE ANALYSIS:")
pat = re.compile(r"^([A-Za-z]+)\s*(W[a-z]?)?\s*Scribe\s*(\d+)$")
forms = collections.Counter()
unparsed = []
for s in scribes:
    m = pat.match(s)
    if m:
        forms[(m.group(1), m.group(2) or "")] += 1
    else:
        unparsed.append(s)
print("  parsed (site-prefix, series) -> #distinct scribe-ids:")
for key, c in sorted(forms.items()):
    print(f"    {key} -> {c}")
print(f"  UNPARSED scribe strings ({len(unparsed)}):")
for s in unparsed:
    print(f"    {s!r}")

# Cross-tab: does the same numeric "Scribe N" appear under different prefixes?
# (sanity check that "HT Scribe 10" and "HT Wa Scribe 10" are DIFFERENT hands)
print("\nSAMPLE: HT-prefixed scribe families:")
fam = collections.Counter()
for s in scribes:
    if s.startswith("HT"):
        # family = everything up to 'Scribe'
        head = s.split("Scribe")[0].strip()
        fam[head] += 1
for h, c in sorted(fam.items()):
    print(f"    prefix {h!r:12s} -> {c} distinct scribe numbers")
