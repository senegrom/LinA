#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 3 for R516: build the NULL. Are the Wa category-tag signs ENRICHED for
commodity-classifier behaviour relative to the syllabary baseline?

For EVERY syllabogram sign in the corpus, compute:
  - n_fused_commod  : occurrences as a part of an OLE+X / GRA+X / VIR+X /
                      TELA+X / CYP+X / VIN+X commodity-ligature token
  - n_bare_numadj   : bare-token occurrences immediately followed by a numeral
                      on a ledger
  - n_word_member   : occurrences as a constituent of a hyphen-word

Then rank the Wa tags within that distribution. If Wa tags are NOT special (sit
in the middle of the syllabary distribution), the 'commodity classifier' reading
is just the generic fact that MANY syllabograms abbreviate commodity subtypes,
not a denotation property of the tag-as-seal.

Also: tabulate the COMMODITY-LIGATURE SYSTEM itself (which logograms take which
syllabic modifier) so we can see if a Wa tag's fusion partner is a real subtype.
"""
import sys, json, re, unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUB = set("₀₁₂₃₄₅₆₇₈₉")
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
def _aeg(c):
    if not (0x10740 <= ord(c) <= 0x1077F): return False
    try: unicodedata.numeric(c); return True
    except (ValueError, TypeError): return False
def is_numeral(s):
    s=(s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s) or "*" in s: return False
    if NUM_RE.match(s): return True
    if any(_aeg(c) for c in s): return True
    if any(c in FRAC for c in s) or "⁄" in s: return True
    if re.match(r"^\.\d+$", s): return True
    if s and all(c in SUB for c in s): return True
    return False
def norm(s): return "".join(SUBMAP.get(c,c) for c in s)
def toks(rec): return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
def split_signs(tok):
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok) if p.strip("[]()?'\" ")]

AB = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
 "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
 "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU",
 "SA","SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO",
 "ZA","ZE","ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","NWA","TWE","TWO",
 "DWE","DWO","RAI","SU2","TE2","AU","A2","AI"}

COMMOD_HEADS = ("OLE","GRA","VIN","TELA","CYP","OLIV","FIC","VIR","VAS","MUL",
                "BOS","OVIS","CAP","SUS","AROM","NI","HORD","FAR","LANA")
def is_commod_part(p):
    n = norm(p)
    return any(n == h or n.startswith(h) for h in COMMOD_HEADS)

WA_TAGS = ["*301","KU","KA","SI","RO","ZE","TE","I","TA","A","O","DA"]

# per-sign tallies over the WHOLE corpus (we want generic behaviour)
fused = Counter()      # sign -> # times it is the non-commodity part of a commod ligature
bare_num = Counter()   # sign -> # bare+numeral (ledger)
word_mem = Counter()   # sign -> # word-constituent occurrences
bare_any = Counter()
fuse_partners = defaultdict(Counter)  # sign -> Counter(commodity head it fuses with)

for tid, rec in raw.items():
    if not isinstance(rec, dict): continue
    tk = toks(rec)
    sup = (rec.get("support") or "").lower()
    is_ledger = ("tablet" in sup or "roundel" in sup or "lames" in sup or "bar" in sup)
    for i,t in enumerate(tk):
        if t in SEP: continue
        n = norm(t)
        if n in AB:
            bare_any[n]+=1
            j=i+1
            while j<len(tk) and (not tk[j] or tk[j] in SEP): j+=1
            nxt=tk[j] if j<len(tk) else ""
            if is_ledger and is_numeral(nxt):
                bare_num[n]+=1
            continue
        if "+" in t:
            parts=split_signs(t)
            commod_parts=[p for p in parts if is_commod_part(p)]
            syl_parts=[p for p in parts if norm(p) in AB]
            if commod_parts and syl_parts:
                for sp in syl_parts:
                    fused[norm(sp)]+=1
                    for cp in commod_parts:
                        fuse_partners[norm(sp)][norm(cp).split("+")[0][:4]]+=1
        # word constituents (hyphen or plus, count syllabic parts)
        if "-" in t or "+" in t:
            for p in split_signs(t):
                if norm(p) in AB:
                    word_mem[norm(p)]+=1

# distribution stats helper
def pct_rank(counter, key):
    vals = sorted(counter.values())
    v = counter.get(key,0)
    below = sum(1 for x in vals if x < v)
    return 100.0*below/len(vals) if vals else 0.0

print("="*78)
print("COMMODITY-LIGATURE ENRICHMENT: Wa tags vs the full syllabary baseline")
print("="*78)
allsigns=sorted(set(list(fused)+list(bare_num)+list(word_mem)+list(bare_any)))
print(f"syllabogram signs observed: {len(allsigns)}")
tot_fused=sum(fused.values()); tot_bn=sum(bare_num.values())
print(f"total commodity-ligature syllabic-part occurrences: {tot_fused}")
print(f"total bare+numeral(ledger) occurrences            : {tot_bn}")

print(f"\n{'sign':6s} {'fused':>5s} {'fpct':>5s} | {'b+num':>5s} {'bnpct':>5s} | {'word':>5s} | partners")
for T in WA_TAGS:
    n=norm(T)
    fp=pct_rank(fused,n); bp=pct_rank(bare_num,n)
    part=dict(fuse_partners[n].most_common(5))
    print(f"{T:6s} {fused.get(n,0):5d} {fp:5.0f} | {bare_num.get(n,0):5d} {bp:5.0f} | {word_mem.get(n,0):5d} | {part}")

print("\n-- top-15 syllabograms by COMMODITY-LIGATURE count (the real classifier set) --")
for s,c in fused.most_common(15):
    print(f"   {s:5s} {c:4d}  partners={dict(fuse_partners[s].most_common(4))}")

print("\n-- top-15 syllabograms by BARE+NUMERAL-on-ledger count --")
for s,c in bare_num.most_common(15):
    print(f"   {s:5s} {c:4d}")
