#!/usr/bin/env python3
r"""Probe: for the curated R508 candidates, show the proposed LB-transfer
reading, its CV-skeleton, and check which (if any) reference comparands it
hits under loose vs strict matchers.  This tells us which candidates even
have a comparand to test against the null.
"""
import io, sys, importlib.util
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Curated candidates: opaque, recurring/structurally-interesting LA words,
# each with a SPECIFIC phonetic-reading hypothesis that has been floated in
# the literature (Younger, Davis, Duhoux, Schoep, Valerio, Steele) OR is the
# obvious comparand a naive transfer would propose.
CANDS = [
    "SA-RA2", "KU-PA3-NU", "I-RA2", "A-DU", "DA-RE", "SI-RU-TE",
    "I-PI-NA-MA", "U-NA-KA-NA-SI", "KI-RE-TA-NA", "PA-JA-RE", "DA-KU-SE-NE",
    "MA-KA-RI-TE", "DI-NA-U", "KI-RE-TA2", "KI-RI-TA2", "KU-PA3-NA-TU",
    "DA-RI-DA", "MI-NU-TE", "TA-NA-TI", "A-KA-RU", "KA-PA", "KU-NI-SU",
    "SA-MA", "TI-TI-KU", "QE-RA2-U", "A-RI-NI-TA", "MA-KA-I-TA",
]

for tok in CANDS:
    signs = tok.split("-")
    rdg = m.read_token(signs)
    syl = m.syllabify(rdg)
    strict = m.best_reference_hit(rdg, m.strict_match)
    loose = m.best_reference_hit(rdg, m.skeleton_match)
    print(f"{tok:16s} /{rdg:18s}/ syl={syl}")
    if strict:
        for rn, ref, gl in strict:
            onm = "NAME" if ref in m.ONOMASTIC_REFS else "common"
            print(f"    STRICT: {rn}:{ref} ({gl}) [{onm}]")
    else:
        print("    STRICT: (none)")
    if loose:
        print(f"    LOOSE ({len(loose)}): " +
              ", ".join(f"{ref}" for _, ref, _ in loose[:8]))
    else:
        print("    LOOSE: (none)")
