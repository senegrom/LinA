"""R463 probe 2: edge cases.
 - what is U+1076B in context?
 - the length-16 'clean syllabic' outlier
 - the '—' (U+2014) and '≈' tokens
 - how often does *301 appear INSIDE a hyphenated word (i.e. acts as a syllabogram)?
 - check 'words' (unicode) vs 'transliteratedWords' alignment count
"""
import json, sys, re
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(CORPUS, "r", encoding="utf-8") as f:
    data = json.load(f)

out = []
def p(*a): out.append(" ".join(str(x) for x in a))

# 1. U+1076B context: print a few records where it appears, in transliteratedWords
G = "\U0001076b"
p("=== Records containing U+1076B in transliteratedWords ===")
cnt = 0
for k, e in data.items():
    tw = e.get("transliteratedWords") or []
    if G in tw:
        # show the surrounding tokens
        idxs = [i for i, t in enumerate(tw) if t == G]
        p(f"[{k}] support={e.get('support')!r} count={len(idxs)} seq_head={tw[:12]!r}")
        cnt += 1
        if cnt >= 6: break
# Is U+1076B ever inside a hyphen token?
inside = 0
for k, e in data.items():
    for t in (e.get("transliteratedWords") or []):
        if isinstance(t, str) and G in t and t != G:
            inside += 1
            if inside <= 5: p("  U+1076B inside token:", repr(t))
p("U+1076B appears inside a larger token times:", inside)

# 2. length-16 clean syllabic outlier
p("\n=== Length-16 (and >=7) hyphen words ===")
for k, e in data.items():
    for t in (e.get("transliteratedWords") or []):
        if isinstance(t, str) and t.count("-") >= 6:
            p(f"[{k}] {t!r} units={len(t.split('-'))}")

# 3. '—' and '≈' tokens
p("\n=== Tokens with U+2014 (—) or U+2248 (≈) ===")
dash = Counter(); approx = Counter()
for k, e in data.items():
    for t in (e.get("transliteratedWords") or []):
        if isinstance(t, str):
            if "—" in t: dash[t]+=1
            if "≈" in t: approx[t]+=1
p("U+2014 tokens:", dash.most_common(10))
p("U+2248 tokens:", approx.most_common(10))

# 4. *301 usage: standalone vs inside hyphen word
star301_standalone = 0
star301_inword = 0
star301_words = Counter()
for k, e in data.items():
    for t in (e.get("transliteratedWords") or []):
        if isinstance(t, str) and "*301" in t:
            if t == "*301":
                star301_standalone += 1
            elif "-" in t:
                star301_inword += 1
                star301_words[t]+=1
p("\n=== *301 usage ===")
p("standalone '*301':", star301_standalone)
p("*301 inside a hyphen word occurrences:", star301_inword)
p("words containing *301 (top):", star301_words.most_common(12))

# 5. Count of records with non-empty transliteratedWords; and how many tokens are
#    structural vs content
p("\n=== Stream composition (whole corpus, transliteratedWords) ===")
NEWLINE="\n"; DIV="\U00010101"
total=0; nl=0; div=0; g=0
for k, e in data.items():
    for t in (e.get("transliteratedWords") or []):
        if not isinstance(t,str): continue
        total+=1
        if t==NEWLINE: nl+=1
        elif t==DIV: div+=1
        elif t==G: g+=1
p(f"total tokens={total} newline={nl} divider(U+10101)={div} U+1076B={g}")
p(f"records with transliteratedWords: {sum(1 for e in data.values() if e.get('transliteratedWords'))}")

with open("E:/OneDrive/Coding/LinA/analysis/_probe_r463_edge_out.txt","w",encoding="utf-8") as f:
    f.write("\n".join(out))
print("done", len(out), "lines")
