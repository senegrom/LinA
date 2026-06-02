"""Probe: why does numeric_value fail on the KH7a fractions?"""
import re
import sys
import unicodedata
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


for s in ["¹⁄₂", "¹⁄₃", "¹⁄₁₆", "1"]:
    ns = norm_sub(s)
    print(f"raw={s!r}  norm_sub={ns!r}  codepoints={[hex(ord(c)) for c in s]}")
    print(f"  names: {[unicodedata.name(c, '?') for c in s]}")
# After norm_sub, ¹⁄₂ -> '¹⁄2' (superscript-1, fraction-slash, plain-2).
# My frac_map keys like '¹⁄₂' won't match because the subscript 2 became '2'.
