"""Probe: HT content-token richness by support type, PN frequency, and how
many tablet-pairs would share PNs / commodities. Calibrates the R433 graph."""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
STRUCTURAL = {"\n", "𐄁", "—", "≈", "?", " ", "", "\U00010101", "\U00010100"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_struct(t):
    s = (t or "").strip()
    return (not s) or s in STRUCTURAL or DAMAGE in s


def is_numeral(tok):
    s = (tok or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "-" in s or any(c.isascii() and c.isalpha() for c in s):
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def is_logo(tok):
    s = tok.strip()
    if "+" in s:
        return True
    if s.startswith("*") and "-" not in s:
        return True
    # bare uppercase commodity ideograms
    if re.fullmatch(r"[A-Z]{2,5}[mf]?[₀-₉]?", s) and "-" not in s:
        return True
    return False


def syllabic(tok):
    """A syllabic word token (potential PN/lexeme): hyphenated or single
    syllabogram, not numeral, not logogram."""
    s = tok.strip()
    if is_numeral(s) or is_logo(s):
        return False
    if s.startswith("*") and "-" not in s:
        return False
    if "-" in s:
        return True
    # single syllabogram like KU, RA -- too generic to be a PN alone
    return False


ht = {k: r for k, r in data.items()
      if isinstance(r, dict) and (r.get("site") or "").strip() == "Haghia Triada"}

# richness by support
by_sup = collections.defaultdict(list)
for k, r in ht.items():
    sup = (r.get("support") or "").strip()
    tw = r.get("transliteratedWords") or []
    content = [t.strip() for t in tw if isinstance(t, str) and not is_struct(t)]
    syl = [norm_sub(t) for t in content if syllabic(t)]
    by_sup[sup].append((len(content), len(syl)))

print("HT richness by support type:")
print(f"  {'support':<16} {'N':>5} {'mean_content':>13} {'mean_syllabic':>14}")
for sup, rows in sorted(by_sup.items(), key=lambda kv: -len(kv[1])):
    n = len(rows)
    mc = sum(a for a, _ in rows) / n
    ms = sum(b for _, b in rows) / n
    print(f"  {sup:<16} {n:>5} {mc:>13.1f} {ms:>14.2f}")

# Multi-token syllabic distribution among HT tablets
tablets = {k: r for k, r in ht.items() if (r.get("support") or "").strip() == "Tablet"}
print(f"\nHT tablets: {len(tablets)}")

# syllabic-token document frequency across HT tablets
syl_df = collections.Counter()
tablet_syl = {}
for k, r in tablets.items():
    tw = r.get("transliteratedWords") or []
    content = [t.strip() for t in tw if isinstance(t, str) and not is_struct(t)]
    sset = set(norm_sub(t) for t in content if syllabic(t))
    tablet_syl[k] = sset
    for s in sset:
        syl_df[s] += 1

print(f"distinct syllabic types on HT tablets: {len(syl_df)}")
print(f"types appearing on >=2 tablets: {sum(1 for v in syl_df.values() if v >= 2)}")
print(f"types appearing on >=3 tablets: {sum(1 for v in syl_df.values() if v >= 3)}")
print(f"types appearing on >=5 tablets: {sum(1 for v in syl_df.values() if v >= 5)}")

print("\ntop 40 most-shared syllabic tokens across HT tablets (connective hubs):")
for s, n in syl_df.most_common(40):
    print(f"  {s:<22} {n}")

# how many tablet-pairs share at least one syllabic token (excluding very common)
import itertools
COMMON_CUT = 0.25 * len(tablets)  # drop tokens on >25% of tablets as too generic
informative = {s for s, n in syl_df.items() if 2 <= n <= COMMON_CUT}
print(f"\ninformative syllabic types (2<=df<={COMMON_CUT:.0f}): {len(informative)}")
pairs_with_share = 0
tkeys = list(tablets.keys())
# index token->tablets
tok_tablets = collections.defaultdict(set)
for k, sset in tablet_syl.items():
    for s in sset & informative:
        tok_tablets[s].add(k)
pairset = set()
for s, ks in tok_tablets.items():
    for a, b in itertools.combinations(sorted(ks), 2):
        pairset.add((a, b))
print(f"tablet-pairs sharing >=1 informative syllabic token: {len(pairset)}")
total_pairs = len(tkeys) * (len(tkeys) - 1) // 2
print(f"total tablet-pairs: {total_pairs}  base-rate share = {100*len(pairset)/total_pairs:.2f}%")
