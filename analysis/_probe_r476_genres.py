#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 2: inspect libation formula tokens, the Za/Zb series, bars, labels,
metal/stone objects, sealings, and the KH-roundel vs HT-nodule support split,
to finalise genre features for R476."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    RAW = json.load(f)

DAMAGE = "\U0001076b"
DIV = {"\U00010101", "\U00010100", "\U00010102", "\n", "", "𐄁", "—", "–", "·"}

def content(rec):
    return [t for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t not in DIV and DAMAGE not in t]

# 1. Libation formula tokens. The Z-series cult formula has recurrent words
#    (A-TA-I-*301-WA-JA, JA-DI-KI-TU, (J)A-SA-SA-RA-ME, U-NA-KA-NA-SI, etc.)
print("=" * 78)
print("1. Z-SERIES (Za/Zb/Zf/Zg) -- libation/cult inscriptions")
print("=" * 78)
zseries = {rid: r for rid, r in RAW.items()
           if re.search(r"Z[abfg]", rid)}
print(f"N Z-series records: {len(zseries)}")
sup = collections.Counter(r.get("support") for r in zseries.values())
print("supports:", dict(sup))
site = collections.Counter(r.get("site") for r in zseries.values())
print("sites:", dict(site.most_common()))
# most common tokens across Z-series
tok = collections.Counter()
for r in zseries.values():
    tok.update(content(r))
print("\ntop 30 Z-series tokens (libation formula vocabulary):")
for t, c in tok.most_common(30):
    print(f"   {t!r:30s} {c}")

# 2. translatedWords glosses census -- which English glosses appear (the editors'
#    function words: owed/total/assessment etc.)
print("\n" + "=" * 78)
print("2. translatedWords GLOSSES that are quoted (editorial function words)")
print("=" * 78)
gloss = collections.Counter()
for r in RAW.values():
    for t in (r.get("translatedWords") or []):
        if isinstance(t, str) and t.strip().startswith('"'):
            gloss[t.strip()] += 1
for g, c in gloss.most_common(30):
    print(f"   {g:28s} {c}")

# 3. KU-RO / KI-RO / SA-RA2 / PO-TO-KU-RO census across corpus
print("\n" + "=" * 78)
print("3. CONTROL-WORD census (totals/deficits/transaction terms)")
print("=" * 78)
def norm(t):
    return t.replace("₂", "2").replace("₃", "3").replace("₄", "4").replace("₂","2")
ctrl = ["KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "SA-RA₂", "KU-RO-TU", "TO-SO", "A-DU"]
cnt = collections.Counter()
for r in RAW.values():
    toks = set(content(r))
    for c in ctrl:
        if c in toks:
            cnt[c] += 1
for c in ctrl:
    print(f"   {c:14s} on {cnt.get(c,0):4d} records")

# 4. Per-support quick feature profile: token-count, has-numeral, has-commodity
print("\n" + "=" * 78)
print("4. SUPPORT x quick-feature profile")
print("=" * 78)
SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def is_num(t):
    s = "".join(SUB.get(c,c) for c in t).strip()
    if not s: return False
    if re.fullmatch(r"\d+", s): return True
    if "⁄" in t: return True
    if any(c in "½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for c in t): return True
    if any(0x10107 <= ord(c) <= 0x10133 for c in t): return True  # aegean numerals
    if t.startswith(".") and re.fullmatch(r"\.\d+", t): return True
    return False
COMMOD = ("GRA","OLE","OLIV","VIN","FIC","CYP","NI","AROM","TELA","VIR","MUL",
          "BOS","OVIS","CAP","SUS","HORD","LANA","FAR")
def has_commod(toks):
    for t in toks:
        b = t.split("+")[0].split("-")[0]
        if b in COMMOD or t in ("NI","KU"): return True
        if t.startswith("*"): return True
    return False
bysup = collections.defaultdict(lambda: [0,0,0,0,[]])  # n, sum_tok, n_num, n_commod, sample_ids
for rid, r in RAW.items():
    supp = r.get("support") or "?"
    toks = content(r)
    d = bysup[supp]
    d[0] += 1
    d[1] += len(toks)
    if any(is_num(t) for t in toks): d[2] += 1
    if has_commod(toks): d[3] += 1
    if len(d[4]) < 2: d[4].append(rid)
print(f"  {'support':28s} {'N':>5s} {'mTok':>6s} {'%num':>6s} {'%comm':>6s}  samples")
for supp, d in sorted(bysup.items(), key=lambda kv:-kv[1][0]):
    n=d[0]
    print(f"  {supp:28s} {n:5d} {d[1]/n:6.2f} {100*d[2]/n:6.1f} {100*d[3]/n:6.1f}  {d[4]}")

# 5. Sealing vs Nodule split + KH vs HT for nodules/roundels
print("\n" + "=" * 78)
print("5. NODULE site split + SEALING inspection")
print("=" * 78)
nod = [(rid,r) for rid,r in RAW.items() if r.get("support")=="Nodule"]
nod_site = collections.Counter(r.get("site") for _,r in nod)
print("Nodule sites:", dict(nod_site.most_common()))
seal = [(rid,r) for rid,r in RAW.items() if r.get("support")=="Sealing"]
print(f"\nSealing N={len(seal)}; samples:")
for rid,r in seal[:6]:
    print(f"   {rid:14s} site={r.get('site'):14s} toks={content(r)}")

# 6. multi-line vs single-line: how many tablets have >1 line
print("\n" + "=" * 78)
print("6. LINE structure for Tablets/Lames/bars (account supports)")
print("=" * 78)
for supp in ("Tablet","Lames (short thin tablet)","3-sided bar","4-sided bar"):
    recs=[r for r in RAW.values() if r.get("support")==supp]
    nlines=[]
    for r in recs:
        nl = sum(1 for t in (r.get("transliteratedWords") or []) if t=="\n")+1
        nlines.append(nl)
    if nlines:
        ml = sum(1 for x in nlines if x>=2)
        print(f"  {supp:28s} N={len(recs):4d}  multi-line(>=2)={ml} ({100*ml/len(recs):.0f}%)  meanlines={sum(nlines)/len(nlines):.1f}")

# 7. metal/stone objects -- what do they carry (often cult dedications or single signs)
print("\n" + "=" * 78)
print("7. Metal / Stone object samples")
print("=" * 78)
for supp in ("Metal object","Stone object","Stone vessel"):
    recs=[(rid,r) for rid,r in RAW.items() if r.get("support")==supp][:4]
    print(f"\n  -- {supp} --")
    for rid,r in recs:
        print(f"   {rid:14s} site={str(r.get('site')):12s} toks={content(r)[:8]}")
