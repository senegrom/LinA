# -*- coding: utf-8 -*-
"""Pass 3: strict motif alignment (<=1 lacuna, >=3 real signs matched),
motifs derived empirically from pass-1 exact shared n-grams; plus controls."""
import collections, io, re

SRC = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/corpus25.txt"
OUT = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/structural_grouping6_results.txt"

texts = {}
cur = None
for line in io.open(SRC, encoding="utf-8").read().split("\n"):
    if line.startswith("### "):
        cur = int(line[4:].strip()); texts[cur] = []
    elif cur is not None:
        texts[cur].append(line)
for k in texts:
    while texts[k] and texts[k][-1] == "":
        texts[k].pop()

SEP = "\U00010101"; RULE = "\u2014"; LAC = "\U0001076B"
NUM = set()
for base in (0x10107, 0x10110, 0x10119, 0x10122):
    NUM |= {chr(base + i) for i in range(9)}

def syl(k):
    return "".join(ch for ch in "".join(texts[k])
                   if (0x10600 <= ord(ch) <= 0x1073F) or ch == LAC)

# motifs taken verbatim from the exact (lacuna-free) shared n-grams of pass 1
MOTIFS = [
    ("OPEN",  "\U00010607\U00010633\U0001061A\U00010655\U0001062E"),  # 5 signs, in 16/18/19/21/24
    ("A",     "\U00010606\U00010638\U00010603"),                      # 16/19/22
    ("B",     "\U00010631\U0001061E\U0001061E\U00010634\U0001060B"),  # 18/23/24 (+16)
    ("C",     "\U00010609\U00010605\U0001063E\U00010605"),            # 18/21/22/24
    ("C'",    "\U00010609\U00010605\U00010618\U0001063E\U00010605"),  # 16/19 variant
    ("D",     "\U0001061A\U00010622\U00010605\U00010641"),            # 18/20/21 (+16 variant)
    ("E",     "\U00010624\U00010618\U00010603"),                      # 18/21 (+16/24 short)
    ("CLOSE", "\U0001061A\U00010605\U00010631"),                      # 16/20
]

def strict_hits(hay, needle, max_lac=1):
    hits = []
    n = len(needle)
    for i in range(len(hay) - n + 1):
        lac = 0; ok = True
        for j in range(n):
            if hay[i + j] == needle[j]: continue
            if hay[i + j] == LAC: lac += 1
            else: ok = False; break
        if ok and lac <= max_lac and (n - lac) >= 3:
            hits.append((i, lac))
    return hits

o = io.open(OUT, "w", encoding="utf-8"); w = lambda s="": o.write(s + "\n")

w("=" * 96)
w("F. STRICT MOTIF ALIGNMENT -- ALL 25 TEXTS (control included)")
w("   <=1 lacuna per match, >=3 literal signs matched")
w("=" * 96)
hitmap = {}
for k in sorted(texts):
    s = syl(k)
    found = []
    for name, m in MOTIFS:
        for pos, lac in strict_hits(s, m):
            found.append((pos, name, lac))
    found.sort()
    hitmap[k] = found
    lacpct = 100.0 * s.count(LAC) / max(len(s), 1)
    w("%-4d lac=%2.0f%%  %s" % (
        k, lacpct,
        " > ".join("%s@%d%s" % (n, p, "*" if l else "") for p, n, l in found) or "(none)"))

w()
w("=" * 96)
w("G. MOTIF COVERAGE MATRIX")
w("=" * 96)
names = [n for n, _ in MOTIFS]
w("id   " + "".join("%-7s" % n for n in names) + " nMotif")
for k in sorted(texts):
    got = {n for _, n, _ in hitmap[k]}
    w("%-4d " % k + "".join("%-7s" % ("X" if n in got else ".") for n in names)
      + " %d" % len(got))

w()
w("=" * 96)
w("H. ORDER CONSISTENCY: is the motif sequence the same wherever motifs co-occur?")
w("=" * 96)
canon = ["OPEN", "A", "B", "C", "C'", "D", "E", "CLOSE"]
rank = {n: i for i, n in enumerate(canon)}
for k in sorted(texts):
    seq = []
    for _, n, _ in hitmap[k]:
        if not seq or seq[-1] != n: seq.append(n)
    if len(seq) >= 2:
        inv = sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq))
                  if rank[seq[i]] > rank[seq[j]])
        w("%-4d %-45s inversions vs canonical order = %d" % (k, " > ".join(seq), inv))

w()
w("=" * 96)
w("I. TWO CANDIDATE PARTITIONS, AND HOW MUCH THEY CROSS-CUT")
w("=" * 96)
part_delim, part_lac = {}, {}
for k in sorted(texts):
    body = "".join(l for l in texts[k] if l != RULE)
    nnum = sum(1 for ch in body if ch in NUM or 0x10740 <= ord(ch) <= 0x10755)
    nsep = body.count(SEP)
    part_delim[k] = "QUANTIFIED" if nnum >= 4 else "SEP-CHAINED"
    s = syl(k)
    part_lac[k] = "heavy" if s.count(LAC) / max(len(s), 1) >= 0.20 else "light"
for name, p in (("delimiter regime", part_delim), ("lacuna load", part_lac)):
    g = collections.defaultdict(list)
    for k, v in p.items(): g[v].append(k)
    w("%-18s -> %s" % (name, dict(g)))
w()
w("cross-tab:")
ct = collections.Counter((part_delim[k], part_lac[k]) for k in texts)
for kk, v in sorted(ct.items()): w("   %-14s %-6s : %d" % (kk[0], kk[1], v))

o.close(); print("written:", OUT)
