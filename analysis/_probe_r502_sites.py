"""
_probe_r502_sites.py -- inspect the Z-series + cult-support sub-corpus,
its find-sites, and the specific token endings the task flags (Theran
-(J)E, Zakros -SE, Palaikastro heads). EXPLORATORY only; results -> stdout.
"""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
corpus = json.loads(DATA.read_text(encoding="utf-8"))
print(f"total records: {len(corpus)}")

Z_RE = re.compile(r"Z[a-g]")

# --- field shape on one Z record ---
for k, e in corpus.items():
    if Z_RE.search(k):
        print("\nSAMPLE Z RECORD KEY:", k)
        print("  fields:", sorted(e.keys()))
        for f in ("transliteratedWords", "words", "site", "support", "context"):
            print(f"  {f!r}:", repr(e.get(f))[:200])
        break

# --- all Z-series records: site + support distribution ---
z_recs = {k: e for k, e in corpus.items() if Z_RE.search(k)}
print(f"\nZ-series records: {len(z_recs)}")

site_ct = Counter((e.get("site") or "?").strip() for e in z_recs.values())
print("\nZ-series SITE distribution:")
for s, c in site_ct.most_common():
    print(f"  {c:3d}  {s}")

sup_ct = Counter((e.get("support") or "?").strip() for e in z_recs.values())
print("\nZ-series SUPPORT distribution:")
for s, c in sup_ct.most_common():
    print(f"  {c:3d}  {s}")

# --- Z infix subtype distribution (Za/Zb/Zc/Zd/Ze/Zf/Zg) ---
inf = Counter()
for k in z_recs:
    m = Z_RE.search(k)
    if m:
        inf[m.group(0)] += 1
print("\nZ infix subtype:")
for s, c in inf.most_common():
    print(f"  {c:3d}  {s}")

# --- the prefix code (site abbreviation) of each Z key ---
PREFIX_RE = re.compile(r"^([A-Z]+)Z")
pref_ct = Counter()
pref_to_site = defaultdict(Counter)
for k, e in z_recs.items():
    m = PREFIX_RE.match(k)
    if m:
        pref_ct[m.group(1)] += 1
        pref_to_site[m.group(1)][(e.get("site") or "?").strip()] += 1
print("\nZ key-PREFIX (site code) -> count and site label:")
for p, c in pref_ct.most_common():
    sites = ", ".join(f"{s}({n})" for s, n in pref_to_site[p].most_common())
    print(f"  {p:<6s} n={c:<3d}  [{sites}]")

# --- look for Thera / Akrotiri / Zakros explicitly ---
print("\n--- Records whose SITE mentions Thera/Akrotiri/Zakros/Kythera (any series) ---")
for k, e in corpus.items():
    site = (e.get("site") or "").strip()
    if re.search(r"(?i)(thera|akrotiri|zakr|kyther)", site):
        z = "Z" if Z_RE.search(k) else " "
        print(f"  [{z}] {k:<10s} site={site:<22s} sup={(e.get('support') or '?').strip():<14s} "
              f"tw={' '.join(t for t in (e.get('transliteratedWords') or []) if isinstance(t,str))[:60]}")

# --- THE TOKEN ENDINGS the task flags ---
# Theran -(J)E, Zakros -SE: scan Z-series formula-bearing tokens for these tails.
print("\n--- Token tails -E / -JE / -SE among Z-series tokens (by site) ---")
tail_je = defaultdict(list); tail_e = defaultdict(list); tail_se = defaultdict(list)
for k, e in z_recs.items():
    site = (e.get("site") or "?").strip()
    for t in (e.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if not s or not any("A" <= c <= "Z" or c == "*" for c in s):
            continue
        if s.endswith("-JE") or s.endswith("JE"):
            tail_je[site].append((k, s))
        if s.endswith("-E"):
            tail_e[site].append((k, s))
        if s.endswith("-SE") or s.endswith("SE"):
            tail_se[site].append((k, s))
for label, d in (("-JE", tail_je), ("-E (incl -JE)", tail_e), ("-SE", tail_se)):
    print(f"  endings {label}:")
    for site in sorted(d):
        print(f"     {site:<16s} " + "; ".join(f"{kk}:{ss}" for kk, ss in d[site]))
