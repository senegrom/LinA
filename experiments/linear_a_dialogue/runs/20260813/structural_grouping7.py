# -*- coding: utf-8 -*-
"""Pass 4: unsupervised average-linkage clustering on structural features only,
run twice -- with and without the lacuna feature -- to check it isn't driving anything."""
import collections, io, math, re

SRC = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/corpus25.txt"
OUT = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/structural_grouping7_results.txt"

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
NUMVAL = {}
for base, mult in ((0x10107, 1), (0x10110, 10), (0x10119, 100), (0x10122, 1000)):
    for i in range(9): NUMVAL[chr(base + i)] = (i + 1) * mult

def feats(k):
    lines = [l for l in texts[k] if l != RULE]
    body = "".join(lines)
    sign = [ch for ch in body if (0x10600 <= ord(ch) <= 0x1077F)]
    n = max(len(sign), 1)
    nsep = body.count(SEP)
    nums = [NUMVAL[ch] for ch in body if ch in NUMVAL]
    nfrac = sum(1 for ch in body if 0x10740 <= ord(ch) <= 0x10755)
    nlac = body.count(LAC)
    nrule = sum(1 for l in texts[k] if l == RULE)
    real = [ch for ch in sign if ch != LAC and not (0x10740 <= ord(ch) <= 0x10755)]
    rep = collections.Counter(real).most_common(1)
    maxrep = rep[0][1] / max(len(set(real)), 1) if rep else 0
    # how often the top sign is directly followed by a quantity
    colsign = 0
    if rep:
        ch0 = rep[0][0]
        colsign = sum(1 for i, x in enumerate(body[:-1]) if x == ch0 and
                      (body[i+1] in NUMVAL or 0x10740 <= ord(body[i+1]) <= 0x10755)) / rep[0][1]
    endnum = sum(1 for l in lines if l and (l[-1] in NUMVAL or 0x10740 <= ord(l[-1]) <= 0x10755)) / max(len(lines), 1)
    return {
        "sep_rate":  100.0 * nsep / n,
        "num_rate":  100.0 * len(nums) / n,
        "frac_rate": 100.0 * nfrac / n,
        "rule_rate": 100.0 * nrule / max(len(lines), 1),
        "mag":       math.log10(sum(nums) / len(nums)) if nums else -1.0,
        "colsign":   colsign,
        "endnum":    endnum,
        "maxrep":    maxrep,
        "lac_rate":  100.0 * nlac / n,
    }

F = {k: feats(k) for k in sorted(texts)}
o = io.open(OUT, "w", encoding="utf-8"); w = lambda s="": o.write(s + "\n")

KEYS_ALL = ["sep_rate", "num_rate", "frac_rate", "rule_rate", "mag", "colsign", "endnum", "maxrep"]

w("=" * 100)
w("J. FEATURE TABLE (lacuna listed but EXCLUDED from clustering)")
w("=" * 100)
w("%-4s " % "id" + "".join("%-10s" % kk for kk in KEYS_ALL) + "%-10s" % "lac_rate")
for k in sorted(F):
    w("%-4d " % k + "".join("%-10.2f" % F[k][kk] for kk in KEYS_ALL) + "%-10.1f" % F[k]["lac_rate"])

def cluster(keys, label):
    ids = sorted(F)
    mu = {kk: sum(F[i][kk] for i in ids) / len(ids) for kk in keys}
    sd = {kk: (sum((F[i][kk] - mu[kk]) ** 2 for i in ids) / len(ids)) ** .5 or 1.0 for kk in keys}
    V = {i: [(F[i][kk] - mu[kk]) / sd[kk] for kk in keys] for i in ids}
    def d(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) ** .5
    clus = {i: [i] for i in ids}
    merges = []
    while len(clus) > 1:
        best = None
        ks = sorted(clus)
        for a in range(len(ks)):
            for b in range(a + 1, len(ks)):
                ca, cb = clus[ks[a]], clus[ks[b]]
                dist = sum(d(V[x], V[y]) for x in ca for y in cb) / (len(ca) * len(cb))
                if best is None or dist < best[0]: best = (dist, ks[a], ks[b])
        dist, a, b = best
        merges.append((dist, sorted(clus[a]), sorted(clus[b])))
        clus[a] = clus[a] + clus[b]; del clus[b]
    w()
    w("=" * 100)
    w("K. AVERAGE-LINKAGE MERGE SEQUENCE (%s)" % label)
    w("=" * 100)
    for dist, A, B in merges:
        w("  d=%.2f   %s  +  %s" % (dist, A, B))
    # cut to give k clusters
    for kcut in (2, 3, 4, 5):
        cl = {i: [i] for i in ids}
        for dist, A, B in merges[:len(ids) - kcut]:
            root = min(A); other = min(B)
            tgt = None
            for key, mem in cl.items():
                if root in mem: tgt = key
            src = None
            for key, mem in cl.items():
                if other in mem: src = key
            if tgt != src:
                cl[tgt] = cl[tgt] + cl[src]; del cl[src]
        w("  cut@k=%d -> %s" % (kcut, sorted([sorted(v) for v in cl.values()], key=lambda x: x[0])))

cluster(KEYS_ALL, "structural features only, NO lacuna")
cluster(KEYS_ALL + ["lac_rate"], "structural features PLUS lacuna (contamination check)")

o.close(); print("written:", OUT)
