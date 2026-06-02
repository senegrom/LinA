"""Probe: distributional position of grain-cluster tokens.

For each cluster token, determine: header vs line-item, numeral adjacency,
co-occurrence with GRA / KU-RO / other commodities, position in line.
"""
import collections
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")

CLUSTER = ["DI-DE-RU", "DA-ME", "MI-NU-TE", "QE-RA2-U", "KU-NI-SU", "SA-RU", "A-KA-RU"]

def is_num(t):
    s = t.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() and c.isascii() for c in s):
        return True
    if s.startswith("≈"):
        return True
    return False

def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines

for tok in CLUSTER:
    print("=" * 60)
    print(f"TOKEN: {tok}")
    print("=" * 60)
    n_total = 0
    n_followed_num = 0       # token immediately followed by numeral (=> like a commodity/measure)
    n_preceded_num = 0       # token preceded by a numeral (=> line-item label after qty)
    n_line_head = 0          # first token on its line
    n_tablet_head = 0        # first content token on tablet (header)
    cooc_commod = collections.Counter()
    cooc_struct = collections.Counter()
    tablets = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        norm = [t.strip() for t in tw if isinstance(t, str)]
        if tok not in [t for t in norm]:
            continue
        tablets.append(tid)
        lines = split_lines([t for t in norm if t not in (WORD_DIV,)])
        # content tokens only (for tablet-head detection)
        content = [t for t in norm if t and t not in (WORD_DIV, "\n")]
        for i, t in enumerate(norm):
            if t != tok:
                continue
            n_total += 1
            # find next/prev meaningful (skip word-div)
            j = i + 1
            while j < len(norm) and norm[j] in (WORD_DIV,):
                j += 1
            nxt = norm[j] if j < len(norm) and norm[j] != "\n" else None
            k = i - 1
            while k >= 0 and norm[k] in (WORD_DIV,):
                k -= 1
            prv = norm[k] if k >= 0 and norm[k] != "\n" else None
            if nxt and is_num(nxt):
                n_followed_num += 1
            if prv and is_num(prv):
                n_preceded_num += 1
            # co-occurrence: any GRA / commodity / chancery on same tablet
        # line-head / tablet-head
        for ln in lines:
            if ln and ln[0] == tok:
                n_line_head += 1
        if content and content[0] == tok:
            n_tablet_head += 1
        # co-occurrence with key markers on tablet
        cset = set(content)
        for m in ["KU-RO", "KI-RO", "GRA"] + [c for c in CLUSTER if c != tok]:
            if m in cset:
                cooc_commod[m] += 1
        # any GRA+ ligature
        for c in content:
            if c.startswith("GRA") and c != "GRA":
                cooc_commod[c] += 1
    print(f"  attestations: {n_total}  on {len(tablets)} tablets")
    print(f"  tablets: {sorted(tablets)[:20]}")
    if n_total == 0:
        print("  (no attestations -- check spelling variants)\n")
        continue
    print(f"  followed-by-numeral : {n_followed_num}  ({100*n_followed_num/n_total:.0f}%)  [commodity/measure-like]")
    print(f"  preceded-by-numeral : {n_preceded_num}  ({100*n_preceded_num/n_total:.0f}%)  [post-qty label]")
    print(f"  line-head occurrences: {n_line_head}")
    print(f"  tablet-head (1st content tok): {n_tablet_head}")
    print(f"  co-occurs with: " + ", ".join(f"{m}(x{c})" for m, c in cooc_commod.most_common(12)))
    print()
