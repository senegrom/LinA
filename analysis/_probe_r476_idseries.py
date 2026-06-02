#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 3: extract the Godart-Olivier ID-series code (Wa/Wb/Wc/Za..Zg/etc.)
from inscription ids, cross-tabulate with support, and confirm the formula-token
set + numeral pitfall guards for R476."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    RAW = json.load(f)

# ID format: <SITE><SERIES?><number><suffix?>, e.g. HTWa1006, KHWc2001, IOZa2,
# HT1 (no series letter => plain tablet), MA10b, KN22a, ZA10b.
# Series letter-pairs of interest: Wa Wb Wc Wd  Za Zb Zc Zd Ze Zf Zg  (and none).
SERIES_RE = re.compile(r"^([A-Z]{2,4}?)(W[a-z]|Z[a-z])?(\d|<)")
def series_of(rid):
    m = SERIES_RE.match(rid)
    if m and m.group(2):
        return m.group(2)
    # fallback: scan for a two-letter Wx/Zx token embedded
    m2 = re.search(r"(W[a-z]|Z[a-z])\d", rid)
    if m2:
        return m2.group(1)
    return "(plain)"

print("=" * 78)
print("ID-SERIES code x SUPPORT cross-tab")
print("=" * 78)
ser_sup = collections.defaultdict(collections.Counter)
for rid, r in RAW.items():
    ser_sup[series_of(rid)][r.get("support")] += 1
for ser, sc in sorted(ser_sup.items(), key=lambda kv:-sum(kv[1].values())):
    tot = sum(sc.values())
    print(f"  {ser:10s} N={tot:5d}  {dict(sc.most_common())}")

# sample a few of each series to sanity check
print("\n" + "=" * 78)
print("SAMPLE ids per series")
print("=" * 78)
byser = collections.defaultdict(list)
for rid in RAW:
    byser[series_of(rid)].append(rid)
for ser in sorted(byser):
    print(f"  {ser:10s}: {byser[ser][:6]}")

# Confirm the numeral pitfall guard on real tokens:
print("\n" + "=" * 78)
print("NUMERAL-PITFALL audit: tokens flagged by naive isdigit() vs safe parser")
print("=" * 78)
DAMAGE = "\U0001076b"
DIV = {"\U00010101","\U00010100","\U00010102","\n","","𐄁","—","–","·"}
SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def safe_is_num(t):
    s = "".join(SUB.get(c,c) for c in t).strip()
    if not s: return False
    if "*" in t: return False           # *NNN sign-ids
    if re.fullmatch(r"\d+", s): return True
    if "⁄" in t: return True
    if any(c in "½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for c in t): return True
    if any(0x10107 <= ord(c) <= 0x10133 for c in t): return True
    if re.fullmatch(r"\.\d+", t): return True
    return False
# find tokens that naive isdigit() flags but contain subscripts / stars
naive_only = collections.Counter()
star_tokens = collections.Counter()
for r in RAW.values():
    for t in (r.get("transliteratedWords") or []):
        if not isinstance(t,str): continue
        if t in DIV or DAMAGE in t: continue
        naive = any(ch.isdigit() for ch in t)   # the trap
        safe = safe_is_num(t)
        if "*" in t and naive:
            star_tokens[t]+=1
        if naive and not safe and "*" not in t:
            naive_only[t]+=1
print("Tokens with a digit-char that are NOT genuine numerals (subscripts in PNs etc.):")
for t,c in naive_only.most_common(25):
    print(f"   {t!r:24s} x{c}")
print("\n*NNN sign-id tokens that naive isdigit() would catch (must NOT count as numerals):")
for t,c in star_tokens.most_common(15):
    print(f"   {t!r:24s} x{c}")

# How many records have ANY PN-shaped multi-syllable token?
print("\n" + "=" * 78)
print("PN-shape token prevalence sanity (hyphenated AB-syllabic, >=2 units)")
print("=" * 78)
AB = set("A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
         "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
         "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU".split())
def norm(t): return "".join(SUB.get(c,c) for c in t)
def is_pn(t):
    n=norm(t)
    if "+" in n or "*" in n: return False
    parts=n.split("-")
    if len(parts)<2: return False
    return all(p in AB for p in parts)
npn=sum(1 for r in RAW.values() if any(is_pn(t) for t in (r.get("transliteratedWords") or []) if isinstance(t,str)))
print(f"records with >=1 PN-shaped token: {npn}/{len(RAW)}")
# show a sample of PN tokens to sanity check the filter
pns=collections.Counter()
for r in RAW.values():
    for t in (r.get("transliteratedWords") or []):
        if isinstance(t,str) and is_pn(t): pns[t]+=1
print("top 20 PN-shaped tokens:", [t for t,_ in pns.most_common(20)])
