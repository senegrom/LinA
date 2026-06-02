#!/usr/bin/env python3
r"""Probe: identify OPAQUE but RECURRING / structurally-interesting LA tokens
for the R508 curated candidate set.  Reuse R421's parser/sign tables.

We want tokens that are:
  - FULLY READABLE under the LB transfer (all signs shared) -- so a phonetic
    string CAN be proposed;
  - OPAQUE = NOT already in the program's claimed/decipherment set;
  - RECURRING (freq>=2) OR structurally interesting (multi-site, libation
    formula, long).
Print freq, #sites, sites, support-types, status, and the proposed reading.
"""
import io, sys, importlib.util
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

corpus = m.load_corpus()
freq, sites, supports = m.extract_tokens(corpus)

# Already-claimed / decipherment tokens to EXCLUDE from "opaque".
CLAIMED = set(m.CLAIMED.keys()) | {
    "KU-RO", "KI-RO", "PO-TO-KU-RO",      # totals (admin numerals R350 etc.)
    "JA-SA-SA-RA-ME", "JA-SA-SA-RA",       # libation theonym
    "A-SA-SA-RA-ME", "A-SA-SA-RA",
    "I-DA-MA-TE", "DA-MA-TE", "A-TA-NA", "MA-TE-RE",  # cult forms tested R421
}

print("=== ALL fully-readable multi-sign tokens by frequency (top 60) ===")
rows = []
for tok in freq:
    signs = tok.split("-")
    if len(signs) < 2:
        continue
    st = m.token_signs_status(signs)
    if st == "PARTIAL":
        continue
    rows.append((freq[tok], len(signs), tok, st,
                 len(sites.get(tok, [])), sorted(sites.get(tok, [])),
                 sorted(supports.get(tok, []))))
rows.sort(key=lambda r: (-r[0], -r[1]))
for f, n, tok, st, nsite, sl, sup in rows[:60]:
    claimed = " [CLAIMED]" if tok in CLAIMED else ""
    rdg = m.read_token(tok.split("-"))
    print(f"  f={f:2d} n={n} nsite={nsite} {tok:20s} /{rdg:22s}/ {st:8s}{claimed}")
    print(f"        sites={sl}")
    if sup:
        print(f"        support={sup}")

print("\n=== OPAQUE recurring (freq>=2, NOT claimed), fully readable ===")
opaque = [r for r in rows if r[0] >= 2 and r[2] not in CLAIMED]
for f, n, tok, st, nsite, sl, sup in opaque:
    rdg = m.read_token(tok.split("-"))
    print(f"  f={f:2d} n={n} nsite={nsite} {tok:20s} /{rdg}/ {st}")

print(f"\nTotal opaque recurring fully-readable tokens: {len(opaque)}")

# Structurally-interesting: multi-site opaque (geographic spread) even if low freq
print("\n=== OPAQUE multi-site (nsite>=2, NOT claimed) ===")
multisite = [r for r in rows if r[4] >= 2 and r[2] not in CLAIMED]
for f, n, tok, st, nsite, sl, sup in sorted(multisite, key=lambda r: -r[4]):
    rdg = m.read_token(tok.split("-"))
    print(f"  f={f:2d} n={n} nsite={nsite} {tok:20s} /{rdg}/  sites={sl}")
