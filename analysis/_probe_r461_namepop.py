"""Probe for R461: confirm separator/numeral chars, build a draft NAME population
(multi-sign syllabic word-tokens, no logograms/numerals/function-words), and
print site distribution + a few candidate word-edge sequences."""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(INSCR, encoding="utf-8"))

# Inventory of all distinct "tokens" + char codepoints of the weird ones
all_tok = Counter()
weird_chars = Counter()
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")

def signs(t): return [p for p in t.split("-") if p]

for k, e in data.items():
    if not isinstance(e, dict):
        continue
    tw = e.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        all_tok[s] += 1
        for ch in s:
            o = ord(ch)
            if not (ch.isascii() and (ch.isalpha() or ch.isdigit() or ch in "-+*.,?")):
                weird_chars[ch] += 1

print("distinct raw tokens:", len(all_tok), " total occ:", sum(all_tok.values()))
print("\nNON-ascii / special chars seen (char U+hex count):")
for ch, n in weird_chars.most_common():
    print(f"  {ch!r}  U+{ord(ch):05X}  {n}")

# How many tokens fully match re_syl per part (pure syllabic)?
pure_syl = [t for t in all_tok if all(re_syl.fullmatch(p) for p in signs(t)) and signs(t)]
print("\npure-syllabic types (all parts match [A-Z]{1,3} + subscripts):", len(pure_syl))
multi = [t for t in pure_syl if len(signs(t)) >= 2]
print("multi-sign (>=2) pure-syllabic types:", len(multi))

# show some tokens that have '*' or '+' (mixed) - count
star_tok = [t for t in all_tok if "*" in t]
plus_tok = [t for t in all_tok if "+" in t]
print("\ntokens containing '*':", len(star_tok), " containing '+':", len(plus_tok))
print("sample '*':", star_tok[:15])
print("sample '+':", plus_tok[:15])

# site labels
sites = Counter()
for k, e in data.items():
    if isinstance(e, dict):
        sites[(e.get("site") or "?").strip()] += 1
print("\nsites:", dict(sites.most_common(12)))
