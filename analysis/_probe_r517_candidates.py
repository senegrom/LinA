#!/usr/bin/env python3
r"""Probe for R517: identify the OPAQUE, recurring, fully-readable LA tokens
that are good substrate-candidate words to test against non-LinB lexica
(Anatolian/Luwian, Semitic, Hurrian), and verify their attestation/reading.

Reuses the r421 parser/reader.  Shows for each candidate: reading, freq,
#sites, sign-status (SECURE/READABLE), so I can curate the R517 list and
attach CITED comparands.  Also lists the top-frequency multi-sign opaque
tokens overall so the curation is grounded in the corpus, not invented.
"""
import importlib.util
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

corpus = m.load_corpus()
freq, sites, supports = m.extract_tokens(corpus)

# program-claimed toponyms etc to EXCLUDE from "opaque" curation
CLAIMED = set(m.CLAIMED)

# all fully-readable multi-sign tokens (SECURE or READABLE), >=2 signs
rows = []
for tok, f in freq.items():
    signs = tok.split("-")
    if len(signs) < 2:
        continue
    st = m.token_signs_status(signs)
    if st == "PARTIAL":
        continue
    rows.append((tok, f, len(sites.get(tok, [])), len(signs), st))

rows.sort(key=lambda r: (-r[1], -r[2]))

print(f"distinct fully-readable multi-sign tokens: {len(rows)}")
print(f"length buckets: {Counter(r[3] for r in rows)}")
print()
print("=== TOP 60 fully-readable multi-sign tokens by frequency ===")
print(f"{'token':18s} {'read':22s} {'f':>4s} {'#site':>5s} {'n':>2s} {'status':>8s} claimed")
for tok, f, ns, n, st in rows[:60]:
    rdg = m.read_token(tok.split("-"))
    cl = "CLAIMED" if tok in CLAIMED else ""
    print(f"{tok:18s} /{rdg:20s}/ {f:>4d} {ns:>5d} {n:>2d} {st:>8s} {cl}")

print()
# The specific R517 curated candidates (opaque, recurring, multi-site OR
# admin/libation-register).  Confirm each exists + reading + attestation.
CANDS = [
    # libation / cult-formula words (multi-site, the substrate cult register)
    "A-TA-I-301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-PI-NA-MA",
    "SI-RU-TE", "A-DI-KI-TE-TE", "TA-NA-RA-TE-U-TI-NU", "JA-DI-KI-TU-TE",
    # admin / commodity headers (HT, recurring)
    "KU-RO", "KI-RO", "KU-PA3-NU", "SA-RA2", "A-DU", "KA-PA", "SU-PU",
    "DA-RE", "MA-DI", "SA-RU", "PA-DE", "I-RA2", "DI-NA-U",
    # structurally-interesting opaque words floated as PNs/toponyms
    "KU-NI-SU", "TA-NA-TI", "A-KA-RU", "DA-RI-DA", "KI-RE-TA-NA",
    "DA-KU-SE-NE", "TI-TI-KU", "A-RI-NI-TA", "MA-KA-RI-TE", "QE-RA2-U",
    "KU-PA3-NA-TU", "SA-MA", "MI-NU-TE", "WA-DU-NI-MI", "DU-PU3-RE",
]
print("=== R517 CANDIDATE CHECK (existence / reading / attestation) ===")
for tok in CANDS:
    signs = tok.split("-")
    rdg = m.read_token(signs)
    inc = tok in freq
    f = freq.get(tok, 0)
    ns = len(sites.get(tok, []))
    st = m.token_signs_status(signs) if all(
        __import__("re").fullmatch(r"[A-Z][A-Za-z0-9]*", s) for s in signs) else "?"
    sl = ", ".join(sorted(sites.get(tok, [])))[:70]
    print(f"{tok:20s} /{rdg:24s}/ in={inc} f={f:>3d} sites={ns} {st:9s} [{sl}]")
