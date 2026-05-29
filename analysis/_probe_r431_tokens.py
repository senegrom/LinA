"""Probe: inspect numeral & fraction tokens in the corpus, and commodity context."""
import json
import sys
import collections
import re

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    inscr = json.load(f)

print("N inscriptions:", len(inscr))

NUM_RE = re.compile(r"^\d+$")
WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"

# Collect all tokens, count integers and fraction-like tokens
int_counter = collections.Counter()
frac_like = collections.Counter()
contains_slash = collections.Counter()  # superscript fraction slash
all_tok = collections.Counter()

for tablet, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for tok in tw:
        if not isinstance(tok, str):
            continue
        ts = tok.strip()
        all_tok[ts] += 1
        if NUM_RE.match(ts):
            int_counter[ts] += 1
        if "⁄" in ts:  # fraction slash
            contains_slash[ts] += 1
        # any token with superscript/subscript digits
        if any(c in ts for c in "¹²³⁴⁵⁶⁷⁸⁹⁰₀₁₂₃₄₅₆₇₈₉"):
            frac_like[ts] += 1

print("\n=== Integer tokens (top 40 by freq) ===")
for t, n in int_counter.most_common(40):
    print(f"  {t:>6}  x{n}")
print("\nTotal distinct integer tokens:", len(int_counter))
print("Total integer token occurrences:", sum(int_counter.values()))
print("Max integer value:", max((int(t) for t in int_counter), default=None))

print("\n=== Fraction-slash tokens (all) ===")
for t, n in contains_slash.most_common():
    print(f"  {repr(t):>20}  x{n}")

print("\n=== Superscript/subscript-digit tokens (all, top 60) ===")
for t, n in frac_like.most_common(60):
    print(f"  {repr(t):>22}  x{n}")
print("\nTotal distinct frac-like tokens:", len(frac_like))
