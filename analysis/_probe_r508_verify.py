#!/usr/bin/env python3
r"""Verify R508 matcher decisions: confirm each claimed STRICT / NO-MATCH is
real, that skeleton-failures are genuine length/consonant mismatches, and that
the per-comparand null behaves (a sanity check that I'm not fooling myself).
"""
import io, sys, importlib.util
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

PAIRS = [
    ("i-ra2", "e-ra"),        # claimed STRICT+LOOSE
    ("pa-de", "pa-de"),       # claimed STRICT+LOOSE (identity)
    ("pi-sa", "pi-sa"),       # claimed STRICT+LOOSE (identity)
    ("ku-pa3-nu", "ku-pa-ri-so"),   # claimed NO MATCH (3 vs 4 syll)
    ("ki-ri-ta2", "ko-ri-to"),      # claimed NO MATCH
    ("a-ri-ni-ta", "a-mi-ni-so"),   # claimed NO MATCH
    ("pa-ja-re", "pa-ja-wo"),       # claimed NO MATCH (re vs wo)
    ("da-ri-da", "ti-ri-to"),       # claimed NO MATCH
    ("ta-na-ti", "ta-na-to"),       # claimed NO MATCH (vowel i vs o, final)
    ("a-ka-ru", "a-ke-ro"),         # claimed NO MATCH
    ("ka-pa", "ka-ma"),             # claimed NO MATCH (p vs m)
    ("ki-re-ta2", "ko-re-te"),      # claimed NO MATCH
    ("ku-ni-su", "ko-no-so"),       # claimed NO MATCH (KU-NI-SU=Knossos DOWNGRADE)
    ("ma-ka-ri-te", "ma-ka-ro"),    # claimed NO MATCH (4 vs 3)
]
print(f"{'reading':14s} {'comparand':14s} {'syl_a':3s} {'syl_b':3s} LOOSE STRICT")
for a, b in PAIRS:
    sa, sb = m.syllabify(a), m.syllabify(b)
    print(f"{a:14s} {b:14s} {len(sa):3d} {len(sb):3d} "
          f"{str(m.skeleton_match(a,b)):5s} {str(m.strict_match(a,b))}")

# why TA-NA-TI != TA-NA-TO: vowel class of final syllable
print("\nVowel-class detail ta-na-ti vs ta-na-to (final syllable i vs o):")
print("  VOWEL_CLASS['i'] =", m.VOWEL_CLASS["i"], " contains 'o'? ", "o" in m.VOWEL_CLASS["i"])

# why KA-PA != KA-MA: p vs m consonant class
print("Cons-class detail ka-pa vs ka-ma (p vs m):")
print("  CONS_CLASS['p'] =", m.CONS_CLASS["p"], " contains 'm'? ", "m" in m.CONS_CLASS["p"])

# why KU-NI-SU != KO-NO-SO: all-vowel check (u vs o allowed? n consonant ok?)
print("ku-ni-su vs ko-no-so syllable-by-syllable strict:")
for (ca,va),(cb,vb) in zip(m.syllabify("ku-ni-su"), m.syllabify("ko-no-so")):
    cons_ok = cb in m.CONS_CLASS.get(ca, {ca})
    vow_ok = vb in m.VOWEL_CLASS.get(va, {va})
    print(f"  {ca}{va} ~ {cb}{vb}: cons_ok={cons_ok} vow_ok={vow_ok}")
