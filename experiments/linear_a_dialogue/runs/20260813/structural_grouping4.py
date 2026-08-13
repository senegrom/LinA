# -*- coding: utf-8 -*-
"""Structural profiling of the 25 supplied texts, from internal composition only."""
import unicodedata, collections, io, itertools

SRC = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/corpus25.txt"
OUT = "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue/structural_grouping4_results.txt"

texts = {}
cur = None
for line in io.open(SRC, encoding="utf-8").read().split("\n"):
    if line.startswith("### "):
        cur = int(line[4:].strip()); texts[cur] = []
    elif cur is not None:
        if line.strip() != "" or True:
            texts[cur].append(line)
for k in texts:
    while texts[k] and texts[k][-1] == "":
        texts[k].pop()

o = io.open(OUT, "w", encoding="utf-8")
def w(s=""):
    o.write(s + "\n")

# ---------- 1. inventory of every non-syllabic mark ----------
allchars = collections.Counter()
for k, ls in texts.items():
    for l in ls:
        allchars.update(l)

def uname(ch):
    try:
        return unicodedata.name(ch)
    except ValueError:
        return "<UNASSIGNED / PRIVATE>"

w("=" * 78)
w("1. CHARACTER INVENTORY (all non-Linear-A-syllabary marks + top signs)")
w("=" * 78)
for ch, n in sorted(allchars.items(), key=lambda x: -x[1]):
    cp = ord(ch)
    if 0x10100 <= cp <= 0x1013F or cp < 0x10000 or not (0x10600 <= cp <= 0x1077F) or n >= 15:
        w("U+%05X  n=%3d  %s" % (cp, n, uname(ch)))

# ---------- 2. classify ----------
SEP = "\U00010101"          # AEGEAN WORD SEPARATOR LINE
RULE = "\u2014"             # em dash used as a horizontal ruling / divider line
def cls(ch):
    cp = ord(ch)
    if ch == SEP: return "SEP"
    if ch == RULE: return "RULE"
    if 0x10100 <= cp <= 0x10106: return "SEPOTHER"
    if 0x10107 <= cp <= 0x10133: return "NUM"
    if 0x10137 <= cp <= 0x1013F: return "MEAS"
    if 0x10600 <= cp <= 0x1073F: return "SYLL"      # AB + A3xx/A4xx/A5xx/A6xx signs
    if 0x10740 <= cp <= 0x10755: return "FRAC"      # A70x series (fraction signs)
    if 0x10760 <= cp <= 0x10767: return "A80x"
    if 0x10768 <= cp <= 0x1077F: return "GAP"       # unassigned -> lacuna placeholder
    return "OTHER"

w()
w("=" * 78)
w("2. PER-TEXT STRUCTURAL PROFILE")
w("=" * 78)
w("%-4s %5s %5s %6s %5s %5s %5s %6s %6s %7s %7s %8s" % (
    "id", "lines", "signs", "lacun%", "SEP", "NUM", "FRAC", "RULE", "ideo", "sep/100", "num/100", "meanword"))

prof = {}
for k in sorted(texts):
    body = "".join(texts[k])
    c = collections.Counter(cls(ch) for ch in body)
    signs = c["SYLL"] + c["FRAC"] + c["A80x"] + c["GAP"]
    lac = c["GAP"]
    # mean length of run between SEP marks (syllabic only, numerals stripped)
    sylonly = "".join(ch if cls(ch) in ("SYLL", "FRAC", "A80x", "GAP") else
                      ("|" if cls(ch) == "SEP" else " ") for ch in body)
    runs = [len(r) for r in sylonly.replace(" ", "").split("|") if r]
    meanrun = sum(runs) / len(runs) if runs else 0
    # ideogram-ish: signs >= U+106D0 (high AB/A numbers, commodity + measure signs)
    ideo = sum(1 for ch in body if 0x106D0 <= ord(ch) <= 0x1073F)
    prof[k] = dict(lines=len(texts[k]), signs=signs, lac=lac, sep=c["SEP"], num=c["NUM"],
                   frac=c["FRAC"], rule=c["RULE"], ideo=ideo, meanrun=meanrun)
    w("%-4d %5d %5d %5.0f%% %5d %5d %5d %6d %6d %7.1f %7.1f %8.1f" % (
        k, len(texts[k]), signs, 100.0 * lac / max(signs, 1), c["SEP"], c["NUM"], c["FRAC"],
        c["RULE"], ideo, 100.0 * c["SEP"] / max(signs, 1), 100.0 * c["NUM"] / max(signs, 1), meanrun))

# ---------- 3. where do the SEP marks sit? ----------
w()
w("=" * 78)
w("3. POSITION OF SEP MARKS WITHIN THE LINE (frac of SEPs in first 40% of line)")
w("=" * 78)
for k in sorted(texts):
    pos = []
    for l in texts[k]:
        if not l: continue
        for i, ch in enumerate(l):
            if ch == SEP:
                pos.append(i / max(len(l) - 1, 1))
    if pos:
        w("%-4d nSEP=%2d  mean rel.pos=%.2f  frac<0.4 = %.2f" %
          (k, len(pos), sum(pos) / len(pos), sum(1 for p in pos if p < 0.4) / len(pos)))
    else:
        w("%-4d nSEP= 0" % k)

# ---------- 4. do numerals terminate groups? ----------
w()
w("=" * 78)
w("4. NUMERAL PLACEMENT: is every numeral preceded by a syllabic sign (entry+count)?")
w("   and how many lines END in a numeral")
w("=" * 78)
for k in sorted(texts):
    endnum = sum(1 for l in texts[k] if l and cls(l[-1]) in ("NUM", "FRAC"))
    nl = sum(1 for l in texts[k] if l.strip() and l.strip() != RULE)
    body = "".join(texts[k])
    runs = []
    curn = 0
    for ch in body:
        if cls(ch) == "NUM": curn += 1
        else:
            if curn: runs.append(curn)
            curn = 0
    if curn: runs.append(curn)
    w("%-4d lines=%2d  lines ending in NUM/FRAC=%2d (%.0f%%)  numeral-runs=%2d  max run=%d" %
      (k, nl, endnum, 100.0 * endnum / max(nl, 1), len(runs), max(runs) if runs else 0))

# ---------- 5. shared syllabic substrings across texts ----------
w()
w("=" * 78)
w("5. SHARED SIGN-SEQUENCES (len>=4 syllabic signs, no punctuation, in >=2 texts)")
w("=" * 78)
stripped = {}
for k in sorted(texts):
    # split at every non-syllabic mark; lacuna placeholder also breaks a sequence
    body = "".join(texts[k])
    toks, buf = [], []
    for ch in body:
        if cls(ch) == "SYLL":
            buf.append(ch)
        else:
            if buf: toks.append("".join(buf)); buf = []
    if buf: toks.append("".join(buf))
    stripped[k] = toks

grams = collections.defaultdict(set)
for k, toks in stripped.items():
    for t in toks:
        for L in range(4, min(len(t), 9) + 1):
            for i in range(len(t) - L + 1):
                grams[t[i:i + L]].add(k)
shared = {g: ks for g, ks in grams.items() if len(ks) >= 2}
# keep maximal ones
maximal = []
for g, ks in sorted(shared.items(), key=lambda x: (-len(x[0]), -len(x[1]))):
    if not any(g in h and ks <= hk for h, hk in maximal):
        maximal.append((g, ks))
for g, ks in maximal:
    if len(g) >= 4:
        w("len=%d  texts=%s   %s" % (len(g), sorted(ks), g))

# ---------- 6. sign-repertoire overlap between texts ----------
w()
w("=" * 78)
w("6. JACCARD OVERLAP OF SIGN REPERTOIRES (syllabic only), nearest neighbours")
w("=" * 78)
reps = {k: set(ch for ch in "".join(texts[k]) if cls(ch) == "SYLL") for k in texts}
for k in sorted(texts):
    sims = []
    for j in sorted(texts):
        if j == k: continue
        a, b = reps[k], reps[j]
        sims.append((len(a & b) / max(len(a | b), 1), j))
    sims.sort(reverse=True)
    w("%-4d top: %s" % (k, "  ".join("%02d(%.2f)" % (j, s) for s, j in sims[:5])))

o.close()
print("written:", OUT)
