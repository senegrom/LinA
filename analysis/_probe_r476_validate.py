#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final validation: spot-check specific genre assignments + numeral guard."""
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location("r476","E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r476)
sys.stdout.reconfigure(encoding="utf-8")
with open(r476.CORPUS, encoding="utf-8") as f: RAW=json.load(f)

def g(rid):
    f=r476.features(rid,RAW[rid]); gen,mix,reason=r476.classify(f)
    return gen,mix,reason,f

print("SPOT-CHECKS (id -> genre):")
checks = [
    ("KH7a","named-ration tablet (expect NAMED_ALLOC)"),
    ("HT1","KI-RO+names (expect MIXED arrears+alloc)"),
    ("HT88","VIR+KI-RO sublist (expect MIXED)"),
    ("HT93b","bare KI-RO tail (expect ARREARS)"),
    ("HTWa1006","I-RA2 nodule (expect SEAL_WHO -- name-shaped)"),
    ("HTWa1001","nodule single sign (expect SEAL_TAG)"),
    ("KHWc2001","roundel 'O' (expect SEAL_WHAT)"),
    ("HTWc3001","HT Wc roundel PN (expect SEAL_WHO)"),
    ("IOZa2","Iouktas libation formula (expect LIBATION)"),
    ("HTZb158b","clay vessel SU-KI-RI-TE-I-JA (expect LIBATION)"),
    ("HT25a","VIR census? "),
    ("HT13","KU-RO wine ledger (expect LEDGER or MIXED)"),
]
for rid,note in checks:
    if rid not in RAW: print(f"   {rid:12s} NOT FOUND"); continue
    gen,mix,reason,f=g(rid)
    extra=("+"+"+".join(mix)) if mix else ""
    print(f"   {rid:12s} -> {gen}{extra:16s}  [{note}]")
    print(f"                 toks={f['toks'][:10]}")

# numeral guard: confirm I-RA2 '2' and *301 not numerals; 13/20 and .3 are
print("\nNUMERAL GUARD:")
for t in ["I-RA₂","KU-PA₃-NU","*301","*188","SA-RA₂","13/20",".3","¹⁄₂","30","¼","2"]:
    print(f"   is_numeral({t!r:12s}) = {r476.is_numeral(t)}")

# Distinct PN excludes chancery?
print("\nPN filter (should be False for chancery, True for names):")
for t in ["KU-RO","KI-RO","SA-RA₂","A-DU","KU-PA₃-NU","E-NA-SI","JA-SA-SA-RA-ME","PA-I-TO"]:
    print(f"   is_pn_like({t!r:14s}) = {r476.is_pn_like(t)}")
