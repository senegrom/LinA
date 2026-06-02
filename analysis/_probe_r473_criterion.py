#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 3: pin the inclusion criterion + numeral/word behaviour.

  - The *4NN block (400-499): is it a distinct sign-range?  list all *4NN tokens.
  - Does 'VS' attach only to *4NN bases, or others?
  - For candidate object signs (*4NN-VS bases, *164, *322, O, VAS), measure:
      numeral-adjacency (sign immediately + numeral), sole-token rate,
      word-building (inside hyphen word), ligature.
  - Cross-check against R440 count-unit list to ensure DISJOINT modules.
"""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102", "—", "–",
       "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")

def norm(s): return "".join(SUBMAP.get(c, c) for c in s)

def is_num(s):
    s = (s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s): return False
    if re.fullmatch(r"\d+", s): return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        # crude: any assigned aegean numeral char
        import unicodedata
        for c in s:
            if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
                try:
                    unicodedata.numeric(c); return True
                except Exception: pass
    if any(c in FRAC for c in s): return True
    if re.fullmatch(r"\.\d+", s): return True
    return False

def clean(rec):
    return [norm(t.strip()) for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t.strip() not in SEP]

# 1. the *4NN block
print("="*72)
print("1. The *4NN sign block (numbers 400-499): all distinct tokens")
print("="*72)
star4 = collections.Counter()
for r in RAW.values():
    for t in clean(r):
        for m in re.findall(r"\*4\d\d", t):
            star4[m] += 1
print("distinct *4NN signs (as substrings):", sorted(set(star4)))
print()
# full tokens that contain a *4NN
tok4 = collections.Counter()
for r in RAW.values():
    for t in clean(r):
        if re.search(r"\*4\d\d", t):
            tok4[t] += 1
for t, c in tok4.most_common():
    print(f"   {t!r:<22} {c}")

# 2. does VS attach to non-*4NN bases?
print("\n" + "="*72)
print("2. 'VS' segment: what bases does it attach to?")
print("="*72)
vs_bases = collections.Counter()
for r in RAW.values():
    for t in clean(r):
        segs = re.split(r"[-+]", t)
        if "VS" in segs:
            idx = segs.index("VS")
            base = segs[idx-1] if idx>0 else "(initial)"
            vs_bases[base] += 1
for b, c in vs_bases.most_common():
    print(f"   base before VS: {b!r:<12} n={c}")

# 3. behaviour of candidate object signs
print("\n" + "="*72)
print("3. Behaviour profile: candidate object signs")
print("="*72)
# Candidate set per provisional criterion:
#   (i) tokens whose terminal/standalone form is *4NN-VS or *4NNVAS (vessel class)
#   (ii) *164, *322 (bare numbered roundel labels)
#   (iii) O, GAL, VAS
def profile(predicate_name, matcher):
    sole = 0; total = 0; num_adj = 0; in_word = 0; ligature = 0
    supports = collections.Counter(); sites = collections.Counter()
    examples = []
    for rid, r in RAW.items():
        toks = clean(r)
        for j, t in enumerate(toks):
            if matcher(t):
                total += 1
                supports[r.get("support")] += 1
                sites[r.get("site")] += 1
                if len(toks)==1: sole += 1
                nxt = toks[j+1] if j+1 < len(toks) else ""
                if is_num(nxt): num_adj += 1
                if len(examples) < 4: examples.append((rid, r.get("support"), t))
    return dict(name=predicate_name, total=total, sole=sole, num_adj=num_adj,
                supports=dict(supports), sites=dict(sites), examples=examples)

cands = [
    ("*411-VS", lambda t: t=="*411-VS"),
    ("any *4NN-VS standalone", lambda t: bool(re.fullmatch(r"\*4\d\d-VS", t))),
    ("any *4NN-VS-... (compound)", lambda t: t.startswith("*4") and "-VS" in t),
    ("*164 (bare)", lambda t: t=="*164"),
    ("*322 (bare)", lambda t: t=="*322"),
    ("O (bare)", lambda t: t=="O"),
    ("GAL (bare)", lambda t: t=="GAL"),
    ("VAS (any)", lambda t: "VAS" in t),
]
for name, m in cands:
    p = profile(name, m)
    print(f"\n[{p['name']}]  total={p['total']} sole={p['sole']} num_adj={p['num_adj']}")
    print(f"   supports={p['supports']}")
    print(f"   sites={p['sites']}")
    print(f"   ex={p['examples']}")

# 4. R440 count-unit cross-check: do any *4NN behave as count-units (standalone+num)?
print("\n" + "="*72)
print("4. Do *4NN signs EVER stand alone + numeral (R440 count-unit test)?")
print("="*72)
star_sa_num = collections.Counter()
star_sa = collections.Counter()
for r in RAW.values():
    toks = clean(r)
    for j, t in enumerate(toks):
        if re.fullmatch(r"\*\d+[A-Za-z]?", t):
            star_sa[t] += 1
            nxt = toks[j+1] if j+1<len(toks) else ""
            if is_num(nxt):
                star_sa_num[t] += 1
print("*4NN signs that EVER stand alone:")
for t, c in star_sa.most_common():
    if re.match(r"\*4", t):
        print(f"   {t!r:<10} standalone={c}  standalone+num={star_sa_num.get(t,0)}")
print("\n*164 / *322 standalone+numeral?")
for t in ("*164","*322"):
    print(f"   {t}: standalone={star_sa.get(t,0)} standalone+num={star_sa_num.get(t,0)}")
print("\nNOTE: R440 count-units (CONFIRMED) were *301,*306,*305,*86,*118,*188,*21F,*312,*309 etc.")
print("Those are bare *NNN with standalone+numeral. Checking overlap with *4NN/VS bases:")
r440_confirmed = {"*301","*306","*305","*86","*118","*188","*21F","*312","*309","*307","*310","*311"}
vs_bases_set = {re.match(r"(\*\d+)", b).group(1) for b in vs_bases if re.match(r"\*\d+", b)}
print("   *NNN-VS bases:", sorted(vs_bases_set))
print("   overlap with R440 count-units:", sorted(vs_bases_set & r440_confirmed))
