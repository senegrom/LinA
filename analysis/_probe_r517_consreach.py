#!/usr/bin/env python3
r"""Probe: which COMPARAND consonants are reachable from an LA-reading onset
under the imported r421 CONS_CLASS, and confirm the per-comparand null fires
for a non-LinB CV-skeleton.  Determines how I must express Anatolian/Semitic/
Hurrian comparands (glides as j/w; h-/codas unrepresentable) so matches are not
silently impossible (false NULL) NOR artificially loosened.
"""
import importlib.util
import sys
import random
from collections import defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# For every comparand consonant c, which LA-reading onsets ca admit it
# (c in CONS_CLASS[ca])?  An empty list = c is UNREACHABLE = comparands with
# that consonant can NEVER match any LA reading (structurally unmatchable).
all_comp_cons = ["", "d", "t", "th", "k", "g", "kh", "q", "p", "b", "ph",
                 "r", "l", "m", "n", "s", "z", "j", "w", "y", "h", "x"]
reach = defaultdict(list)
for ca, vals in m.CONS_CLASS.items():
    for cb in vals:
        reach[cb].append(ca)
print("=== comparand-consonant reachability (cb <- which LA onsets ca) ===")
for c in all_comp_cons:
    src = sorted(reach.get(c, []))
    tag = "UNREACHABLE" if not src else ""
    print(f"  cb={c!r:5s} reachable from ca in {src} {tag}")

print()
# confirm the per-comparand null fires for representative non-LinB skeletons,
# and is small (these are the numbers R517 will report)
random.seed(517)
corpus = m.load_corpus()
freq, _, _ = m.extract_tokens(corpus)
bag = m.build_sign_distribution(freq)

def per_comparand_null(comparand, strict, n_draws=20000):
    sb = m.syllabify(comparand)
    if not sb:
        return float("nan"), 0
    n = len(sb)
    cmp = m._syl_strict_ok if strict else m._syl_skeleton_ok
    hits = 0
    for _ in range(n_draws):
        sa = m.syllabify(m.read_token([random.choice(bag) for _ in range(n)]))
        if sa and len(sa) == n and cmp(sa, sb):
            hits += 1
    return hits / n_draws, n

print("=== per-comparand null for representative non-LinB CV-skeletons ===")
for comp in ["ta-ru", "ti-wa", "te-su", "te-su-pa", "ku-pa-pa", "ka-ru",
             "ku-mi-nu", "ma-li-ku", "sa-ma", "ja-mu", "ki-ja", "hu-ra",
             "se-ri", "da-ga-na", "a-ru-na", "ti-wa-ta", "ma-ru-wa"]:
    pl, n = per_comparand_null(comp, False)
    ps, _ = per_comparand_null(comp, True)
    print(f"  /{comp:10s}/ n={n}  null LOOSE={pl:.4f}  STRICT={ps:.4f}")
