"""Probe: learn the exact VIN / FIG encoding in the LinA corpus before the R484
census.  Print every record whose transliteratedWords contain a token whose
base looks like wine (VIN*) or figs (NI / FIC / FIG), with site/support/context.
Also dump the raw field names of one record.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


print("TOTAL records:", len(data))
# field names of a representative record
first = next(iter(data.values()))
print("FIELD NAMES of one record:", sorted(first.keys()) if isinstance(first, dict) else type(first))
print("Sample record keys/values (truncated):")
for k, v in (first.items() if isinstance(first, dict) else []):
    s = repr(v)
    print(f"   {k}: {s[:120]}")
print("=" * 78)

# Collect every token whose normalised form contains VIN / NI / FIC / FIG.
vin_tokens = collections.Counter()
fig_tokens = collections.Counter()
support_ct = collections.Counter()
site_ct = collections.Counter()

# We want to be careful: 'NI' as a bare AB-syllabogram is ALSO the syllable ni.
# Print every record that has a token == NI (bare) or *contains* NI as a base,
# plus FIC/FIG, plus VIN* -- with context so we can see whether NI is the fig
# ideogram (followed by a numeral) or the syllabogram (inside a word).

def base_of(tok):
    return norm_sub(tok).split("+")[0].split("-")[0]


vin_recs = []
fig_recs = []
ni_bare_recs = []

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    site = (rec.get("site") or "").strip()
    support = (rec.get("support") or "").strip()
    name = rec.get("name") or tid
    toks = [t for t in tw if isinstance(t, str)]
    norm = [norm_sub(t) for t in toks]
    has_vin = any("VIN" in t for t in norm)
    has_fic = any(re.search(r"\bFIC\b|\bFIG\b", t) or t.startswith("FIC")
                  or t.startswith("FIG") for t in norm)
    # NI bare token OR ligature with NI base
    has_ni = any(norm_sub(t).strip() == "NI" or base_of(t) == "NI" for t in toks)
    for t in toks:
        nt = norm_sub(t)
        if "VIN" in nt:
            vin_tokens[t.strip()] += 1
        if nt.startswith("FIC") or nt.startswith("FIG") or "FIC" in nt or "FIG" in nt:
            fig_tokens[t.strip()] += 1
    if has_vin:
        vin_recs.append((name, site, support, toks))
        support_ct[support] += 1
        site_ct[site] += 1
    if has_fic:
        fig_recs.append((name, site, support, toks, "FIC/FIG"))
    if has_ni:
        ni_bare_recs.append((name, site, support, toks))


def show_context(toks, target_pred, before=2, after=2):
    """Return short context windows around tokens matching target_pred."""
    out = []
    for i, t in enumerate(toks):
        if target_pred(t):
            lo = max(0, i - before)
            hi = min(len(toks), i + after + 1)
            out.append(toks[lo:hi])
    return out


print("\n### VIN-bearing tokens (raw -> count):")
for tok, n in vin_tokens.most_common():
    print(f"   {tok!r:<20} {n}")
print(f"\nVIN-bearing records: {len(vin_recs)}")
print("VIN support distribution:", dict(support_ct))
print("VIN site distribution:", dict(site_ct))

print("\n### FIC/FIG-bearing tokens (raw -> count):")
if fig_tokens:
    for tok, n in fig_tokens.most_common():
        print(f"   {tok!r:<20} {n}")
else:
    print("   NONE -- there is NO 'FIC'/'FIG' token in the corpus.")
print(f"FIC/FIG-bearing records: {len(fig_recs)}")

print(f"\n### 'NI' (bare or NI-based ligature) records: {len(ni_bare_recs)}")
print("Showing NI context windows to decide ideogram vs syllabogram:")
shown = 0
for name, site, support, toks in ni_bare_recs:
    ctxs = show_context(
        toks,
        lambda t: norm_sub(t).strip() == "NI" or base_of(t) == "NI")
    print(f"   {name:<10} {site[:12]:<12} {support[:14]:<14} {ctxs}")
    shown += 1
    if shown >= 60:
        print("   ... (truncated)")
        break

print("\n### First 25 VIN records with context:")
for name, site, support, toks in vin_recs[:25]:
    ctxs = show_context(toks, lambda t: "VIN" in norm_sub(t))
    print(f"   {name:<10} {site[:12]:<12} {support[:14]:<14} {ctxs}")

print("\n### All FIC/FIG records with context:")
for name, site, support, toks, tag in fig_recs:
    ctxs = show_context(
        toks, lambda t: norm_sub(t).startswith("FIC")
        or norm_sub(t).startswith("FIG") or "FIC" in norm_sub(t)
        or "FIG" in norm_sub(t))
    print(f"   {name:<10} {site[:12]:<12} {support[:14]:<14} {ctxs}")

# Distinct supports overall (to confirm tablet labels)
all_support = collections.Counter()
for rec in data.values():
    if isinstance(rec, dict):
        all_support[(rec.get("support") or "").strip()] += 1
print("\n### All support values (corpus-wide):")
for s, n in all_support.most_common():
    print(f"   {s!r:<40} {n}")
