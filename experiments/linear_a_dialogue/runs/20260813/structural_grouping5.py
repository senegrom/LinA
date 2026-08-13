# -*- coding: utf-8 -*-
"""Pass 2: delimiter regime, header behaviour, recurring column-signs,
numeric magnitude, and wildcard-aware formula alignment."""
import unicodedata, collections, io, re

SRC = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/corpus25.txt"
OUT = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/structural_grouping5_results.txt"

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
for i in range(9):  NUMVAL[chr(0x10107 + i)] = i + 1
for i in range(9):  NUMVAL[chr(0x10110 + i)] = (i + 1) * 10
for i in range(9):  NUMVAL[chr(0x10119 + i)] = (i + 1) * 100
for i in range(9):  NUMVAL[chr(0x10122 + i)] = (i + 1) * 1000

def cls(ch):
    cp = ord(ch)
    if ch == SEP: return "SEP"
    if ch == RULE: return "RULE"
    if ch == LAC: return "LAC"
    if ch in NUMVAL: return "NUM"
    if 0x10740 <= cp <= 0x10755: return "FRAC"
    if 0x10600 <= cp <= 0x1073F: return "SYLL"
    if 0x10760 <= cp <= 0x10767: return "SYLL"
    return "OTH"

o = io.open(OUT, "w", encoding="utf-8"); w = lambda s="": o.write(s + "\n")

w("=" * 96)
w("A. DELIMITER REGIME  (what actually chops the sign-stream into units?)")
w("=" * 96)
w("%-4s %-9s %-9s %-10s %-10s %-9s %-9s %s" % (
    "id", "delim=SEP", "delim=NUM", "SEP-in-L1", "seg.len", "%segs w/ number", "meanNum", "allNumEq1?"))
prof = {}
for k in sorted(texts):
    body = "".join(l for l in texts[k] if l != RULE)
    nsep = body.count(SEP)
    nums = [ch for ch in body if ch in NUMVAL]
    nfrac = sum(1 for ch in body if cls(ch) == "FRAC")
    sep_l1 = texts[k][0].count(SEP) if texts[k] else 0
    # segments: split whole text at SEP and at numeral runs
    seg = re.split("[" + SEP + "]|[" + "".join(NUMVAL) + "]+", body)
    seg = [s for s in seg if s]
    seglen = sum(len(s) for s in seg) / max(len(seg), 1)
    # how many SEP-delimited units contain a numeral (i.e. are quantified)
    units = [u for u in body.split(SEP) if u]
    qu = sum(1 for u in units if any(c in NUMVAL or cls(c) == "FRAC" for c in u))
    vals = [NUMVAL[c] for c in nums]
    prof[k] = dict(nsep=nsep, nnum=len(nums), nfrac=nfrac, sep_l1=sep_l1, seglen=seglen)
    w("%-4d %-9d %-9d %-10s %-10.1f %-9s %-9s %s" % (
        k, nsep, len(nums), "%d/%d" % (sep_l1, nsep) if nsep else "-",
        seglen, "%d/%d" % (qu, len(units)),
        "%.1f" % (sum(vals) / len(vals)) if vals else "-",
        ("yes" if set(vals) == {1} else "no") if vals else "-"))

w()
w("=" * 96)
w("B. RECURRING SIGN INSIDE A TEXT  (column-head / commodity behaviour):")
w("   most-repeated syllabic sign, its count, and how often it is immediately followed by a quantity")
w("=" * 96)
for k in sorted(texts):
    body = "".join(l for l in texts[k] if l != RULE)
    c = collections.Counter(ch for ch in body if cls(ch) == "SYLL")
    if not c: w("%-4d -" % k); continue
    top = c.most_common(3)
    out = []
    for ch, n in top:
        if n < 2: continue
        fol = sum(1 for i, x in enumerate(body[:-1]) if x == ch and (body[i+1] in NUMVAL or cls(body[i+1]) == "FRAC"))
        out.append("U+%05X x%d (->qty %d/%d)" % (ord(ch), n, fol, n))
    w("%-4d %s   | frac-signs=%d" % (k, "  ".join(out) if out else "no sign repeats", prof[k]["nfrac"]))

w()
w("=" * 96)
w("C. RULING LINES (em dash) -- layout regime")
w("=" * 96)
for k in sorted(texts):
    idx = [i for i, l in enumerate(texts[k]) if l == RULE]
    if idx:
        w("%-4d n=%d at line idx %s of %d lines" % (k, len(idx), idx, len(texts[k])))

w()
w("=" * 96)
w("D. WILDCARD-AWARE FORMULA ALIGNMENT (lacuna = wildcard), texts 16-25")
w("=" * 96)
MOTIFS = {
    "OPEN  ": "\U00010607\U00010633\U0001061A\U00010655\U0001062E",       # a-ta-i-*301-wa
    "M2    ": "\U00010631\U0001061E\U0001061E\U00010634\U0001060B",       # -na-si-si-... cluster
    "M3    ": "\U00010609\U00010605\U0001063E\U00010605",                 # ja-sa-ra-sa-like
    "M4    ": "\U0001061A\U00010622\U00010605\U00010641",                 # i-... group
    "M5    ": "\U00010624\U00010618\U00010603",                           # trailing triad
    "CLOSE ": "\U0001061A\U00010605\U00010631",                           # closing triad
}
def wmatch(hay, needle):
    """positions where needle matches hay, lacuna in hay matching anything"""
    hits = []
    for i in range(len(hay) - len(needle) + 1):
        if all(hay[i+j] == needle[j] or hay[i+j] == LAC for j in range(len(needle))):
            hits.append(i)
    return hits
for k in sorted(texts):
    body = "".join(ch for ch in "".join(texts[k]) if cls(ch) in ("SYLL", "LAC"))
    row = []
    for name, m in MOTIFS.items():
        h = wmatch(body, m)
        if h: row.append("%s@%s" % (name.strip(), h[0]))
    if row: w("%-4d len=%-3d %s" % (k, len(body), "  ".join(row)))

w()
w("=" * 96)
w("E. ORDER CHECK: sequence of matched motifs per text (16-25)")
w("=" * 96)
for k in range(16, 26):
    body = "".join(ch for ch in "".join(texts[k]) if cls(ch) in ("SYLL", "LAC"))
    ev = []
    for name, m in MOTIFS.items():
        for p in wmatch(body, m):
            ev.append((p, name.strip()))
    ev.sort()
    seen, ordered = set(), []
    for p, n in ev:
        if n not in seen: seen.add(n); ordered.append(n)
    w("%-4d %s" % (k, " > ".join(ordered) if ordered else "(no motif)"))

o.close(); print("written:", OUT)
