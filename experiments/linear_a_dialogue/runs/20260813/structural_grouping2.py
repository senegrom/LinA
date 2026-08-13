# -*- coding: utf-8 -*-
"""Pass 2: entry-template typing, numeral magnitude, unsupervised clustering."""
import sys, unicodedata, collections, math
sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue")
import io, contextlib


class _Quiet(io.StringIO):
    def reconfigure(self, **kw):
        pass


with contextlib.redirect_stdout(_Quiet()):               # suppress pass-1 report on import
    from structural_grouping import T, cls, name         # reuse the corpus + classifier

NUMVAL = {}
_words = {"ONE":1,"TWO":2,"THREE":3,"FOUR":4,"FIVE":5,"SIX":6,"SEVEN":7,"EIGHT":8,"NINE":9,
          "TEN":10,"TWENTY":20,"THIRTY":30,"FORTY":40,"FIFTY":50,"SIXTY":60,"SEVENTY":70,
          "EIGHTY":80,"NINETY":90,"ONEHUNDRED":100,"TWOHUNDRED":200,"THREEHUNDRED":300,
          "FOURHUNDRED":400,"FIVEHUNDRED":500,"SIXHUNDRED":600,"SEVENHUNDRED":700,
          "EIGHTHUNDRED":800,"NINEHUNDRED":900,"ONETHOUSAND":1000,"TWOTHOUSAND":2000,
          "THREETHOUSAND":3000,"FOURTHOUSAND":4000,"FIVETHOUSAND":5000,"SIXTHOUSAND":6000,
          "SEVENTHOUSAND":7000,"EIGHTTHOUSAND":8000,"NINETHOUSAND":9000,
          "TENTHOUSAND":10000,"THIRTYTHOUSAND":30000}
for cp in range(0x10107, 0x10134):
    try:
        n = unicodedata.name(chr(cp))
    except ValueError:
        continue
    if n.startswith("AEGEAN NUMBER "):
        NUMVAL[chr(cp)] = _words.get(n[14:].replace(" ", ""), None)


def numerals_of(txt):
    """merge adjacent numeral signs into single additive values"""
    vals, cur = [], 0
    for ch in txt:
        if cls(ch) == "NUM":
            v = NUMVAL.get(ch)
            cur += v if v else 0
        else:
            if cur:
                vals.append(cur)
            cur = 0
    if cur:
        vals.append(cur)
    return vals


print("=" * 108)
print("ENTRY TEMPLATE: what immediately follows each syllabic token, and numeral magnitudes")
print("=" * 108)
print("%4s %-34s %-30s %s" % ("id", "token-terminator profile", "numeral values", "max"))
feats = {}
for k in sorted(T):
    s = T[k].replace("\n", "")
    term = collections.Counter()
    cur = 0
    for ch in s:
        c = cls(ch)
        if c in ("SYL", "GAP"):
            cur += 1
        else:
            if cur:
                term[c] += 1
            cur = 0
    if cur:
        term["EOT"] += 1
    tot = max(sum(term.values()), 1)
    vals = numerals_of(s)
    prof = " ".join("%s=%.2f" % (a, term[a] / tot) for a in ("SEP", "NUM", "ALOG", "FRAC") if term[a])
    vs = ",".join(str(v) for v in vals) or "-"
    print("%4d %-34s %-30s %s" % (k, prof, vs[:29], max(vals) if vals else 0))

    body = s
    cc = collections.Counter(cls(ch) for ch in body)
    signs = max(cc["SYL"] + cc["ALOG"] + cc["FRAC"], 1)
    feats[k] = [
        cc["SEP"] / max(cc["SEP"] + cc["NUM"], 1),   # dot-vs-numeral delimitation
        cc["FRAC"] / signs,                           # fraction density
        cc["ALOG"] / signs,                           # A-only logogram density
        term["ALOG"] / tot,                           # logogram closes an entry
        math.log10(max(vals) + 1) / 3.5 if vals else 0.0,   # order of magnitude of counts
    ]

LBL = ["dot_delim", "frac_dens", "alog_dens", "alog_term", "num_magn"]

# ---- average-linkage agglomerative clustering on euclidean distance ----
ids = sorted(feats)
clusters = [[i] for i in ids]


def d(a, b):
    return math.dist(feats[a], feats[b])


def cdist(A, B):
    return sum(d(a, b) for a in A for b in B) / (len(A) * len(B))


merges = []
while len(clusters) > 1:
    best, bi, bj = None, 0, 1
    for i in range(len(clusters)):
        for j in range(i + 1, len(clusters)):
            x = cdist(clusters[i], clusters[j])
            if best is None or x < best:
                best, bi, bj = x, i, j
    merges.append((round(best, 3), sorted(clusters[bi]), sorted(clusters[bj])))
    clusters = [c for n, c in enumerate(clusters) if n not in (bi, bj)] + \
               [clusters[bi] + clusters[bj]]

print()
print("=" * 108)
print("AGGLOMERATIVE MERGE ORDER  (features: %s)" % ", ".join(LBL))
print("=" * 108)
for h, A, B in merges:
    print("  d=%-6s %-40s + %s" % (h, A, B))


def cut(kk):
    cl = [[i] for i in ids]
    for h, A, B in merges:
        if len(cl) <= kk:
            break
        ia = next(n for n, c in enumerate(cl) if sorted(c) == A)
        ib = next(n for n, c in enumerate(cl) if sorted(c) == B)
        m = cl[ia] + cl[ib]
        cl = [c for n, c in enumerate(cl) if n not in (ia, ib)] + [m]
    return [sorted(c) for c in cl]


print()
for kk in (2, 3, 4, 5):
    print("cut k=%d:" % kk)
    for c in sorted(cut(kk), key=lambda x: -len(x)):
        print("    ", c)
