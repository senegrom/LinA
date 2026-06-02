"""Probe 2: characterise *164 (the candidate cloth ideogram) and check whether
any other GORILA cloth signs (*54, *158, *160, *166, etc.) exist; and whether
*164 ever carries a numeral (logographic commodity use) vs only appears in
syllabic words.  Also baseline: how many roundels / tablets per site, to test
the R378/R457 'Khania textile hub' claim with a denominator.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s or s in WORD_DIV or s == "\n":
        return False
    if LATIN.search(s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s or any(c in FRAC_CHARS for c in s):
        return True
    return False


# 1. Does *164 ever take a following numeral? show every *164-bearing token in
#    context with what follows.
print("=== Every record bearing the bare '*164' sign, with following token ===")
n164_roundel_num = 0
n164_roundel_nonum = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(x) for x in (rec.get("transliteratedWords") or [])]
    for i, t in enumerate(tw):
        if norm_sub(t).strip() == "*164":
            sup = (rec.get("support") or "?").strip()
            site = (rec.get("site") or "?").strip()
            # find next non-divider token
            nxt = None
            j = i + 1
            while j < len(tw):
                s = tw[j].strip()
                if s in WORD_DIV or s == "" or s == "\n":
                    j += 1
                    continue
                nxt = s
                break
            hasnum = nxt is not None and is_numeral(nxt)
            if sup == "Roundel":
                if hasnum:
                    n164_roundel_num += 1
                else:
                    n164_roundel_nonum += 1
            print(f"  {tid:<12} {site:<14} {sup:<10} next={nxt!r} num={hasnum}")
print(f"\n  *164 roundels with following numeral: {n164_roundel_num}; without: {n164_roundel_nonum}")

# 2. Scan ALL tokens for any '*NNN' star sign in the GORILA cloth range and any
#    token containing TELA, to be sure we have not missed a cloth ideogram.
print("\n=== All distinct star-signs *NN(N) in 50-170 range, with counts (to spot cloth signs) ===")
star_re = re.compile(r"\*(\d+)")
star_counts = collections.Counter()
star_examples = collections.defaultdict(set)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        n = norm_sub(t)
        for m in star_re.finditer(n):
            num = int(m.group(1))
            if 50 <= num <= 170:
                star_counts[num] += 1
                if len(star_examples[num]) < 4:
                    star_examples[num].add(t.strip())
for num in sorted(star_counts):
    print(f"  *{num:<4} x{star_counts[num]:<4} e.g. {sorted(star_examples[num])}")

# 3. Baseline denominators: roundels per site, tablets per site (for the hub claim)
print("\n=== Support x Site denominators (top sites) ===")
sup_site = collections.defaultdict(collections.Counter)
site_total = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "?").strip()
    site = (rec.get("site") or "?").strip()
    sup_site[sup][site] += 1
    site_total[site] += 1
print("  Roundels by site:")
for site, n in sup_site.get("Roundel", collections.Counter()).most_common(12):
    print(f"    {site:<16}{n:>4}   (site total docs {site_total[site]})")
print("  Tablets by site:")
for site, n in sup_site.get("Tablet", collections.Counter()).most_common(12):
    print(f"    {site:<16}{n:>4}")

# 4. translatedWords gloss for *164 / TELA bearing records (does the DB gloss it?)
print("\n=== translatedWords / names gloss for key textile records ===")
for tid in ["KHWc2036", "HT38", "HT19", "HT24a", "THEZg15"]:
    rec = data.get(tid)
    if isinstance(rec, dict):
        print(f"  {tid}: translatedWords={rec.get('translatedWords')!r}")
        print(f"           names={rec.get('names')!r}")
