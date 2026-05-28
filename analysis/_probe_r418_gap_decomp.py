"""Probe: decompose the R418 structural-gap signal.
Is the significant excess of forbidden adjacencies driven SOLELY by the
'pure-vowel sign only appears token-initially' orthographic rule, or does it
survive after removing pure-vowel signs from the SECOND (right) slot?
Re-run the gap-rate-vs-null test (a) on all signs and (b) excluding any
high-expected pair whose RIGHT member is a pure-vowel sign (A/E/I/O/U/AU).
Stdlib only.  Mirrors r418 loader + null exactly."""
from __future__ import annotations
import io, json, math, random, re, statistics, sys
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
random.seed(418)

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
EXP_THRESHOLD = 3.0
N = 1000
PURE_VOWEL = {"A", "E", "I", "O", "U", "AU"}

SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {"GRA","VIN","OLE","CYP","OLIV","VIR","FIC","VAS","TEL","BOS","OVIS","SUS","CAP","EQU","FAR","LANA","AROM","CROC","RICE","GRA-S"}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$"); re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")
WL = {"A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","A-NA-TI-*301-WA-JA","*301-WA","*28B-NU-MA-RE"}

def is_num(s): return any(0x10740 <= ord(c) <= 0x1077F for c in s)
def is_logo(s):
    if s in COMMODITY_LOGOS: return True
    if s in WL: return False
    if s.startswith("*") or "+" in s: return True
    if re.search(r"\*\d", s): return True
    if "AROM" in s and "-" in s: return True
    return False
def is_tok(s):
    if s in WL: return True
    if is_logo(s): return False
    if "-" in s: return all(re_syl.fullmatch(p) for p in s.split("-"))
    return bool(re_syl.fullmatch(s))
def classify(s):
    if s in SEP_CHARS or not s.strip() or s == "None": return "SEP"
    if re_int.fullmatch(s): return "INT"
    if re_frac_only.fullmatch(s) or s.startswith("≈"): return "FRAC"
    if is_num(s): return "INT"
    if is_logo(s): return "LOGO"
    if is_tok(s): return "TOKEN"
    return "OTHER"

with open(INSCR_PATH, encoding="utf-8") as f:
    data = json.load(f)
toks = []
for _t, rec in data.items():
    if not isinstance(rec, dict): continue
    for word in (rec.get("transliteratedWords") or []):
        s = str(word).strip()
        if s and classify(s) == "TOKEN":
            toks.append(s.split("-"))
multi = [t for t in toks if len(t) >= 2]
slot_uni = Counter(s for t in multi for s in t)
total = sum(slot_uni.values()); p = {s: c/total for s, c in slot_uni.items()}
signs = list(slot_uni.keys())
bg = [(a, b) for t in multi for a, b in zip(t[:-1], t[1:])]
npairs = len(bg); obs = Counter(bg)

def rate(observed, npairs_, exclude_vowel_right):
    nh = ng = 0
    for a in signs:
        pa = p[a]
        for b in signs:
            if exclude_vowel_right and b in PURE_VOWEL: continue
            e = pa * p[b] * npairs_
            if e >= EXP_THRESHOLD:
                nh += 1
                if observed.get((a, b), 0) == 0: ng += 1
    return (ng/nh if nh else 0.0), nh, ng

def null_rates(exclude_vowel_right):
    lens = [len(t) for t in multi]; pool = [s for t in multi for s in t]
    out = []
    for _ in range(N):
        random.shuffle(pool); b2 = []; i = 0
        for L in lens:
            ch = pool[i:i+L]; i += L
            b2 += list(zip(ch[:-1], ch[1:]))
        r, _, _ = rate(Counter(b2), len(b2), exclude_vowel_right)
        out.append(r)
    return out

for excl in (False, True):
    label = "EXCLUDING pure-vowel RIGHT slot" if excl else "ALL signs (full R418)"
    ro, nh, ng = rate(obs, npairs, excl)
    nl = null_rates(excl); nl.sort()
    mu, sd = statistics.fmean(nl), statistics.pstdev(nl)
    hi = nl[int(0.975*(len(nl)-1))]
    z = (ro-mu)/sd if sd else float("inf")
    pp = (sum(1 for v in nl if v >= ro)+1)/(len(nl)+1)
    print(f"\n[{label}]")
    print(f"  high-exp pairs={nh}  gaps={ng}  gap-rate={ro:.4f}")
    print(f"  null mean+-sd={mu:.4f}+-{sd:.4f}  95%hi={hi:.4f}  z={z:+.2f}  p={pp:.4f}")
    print(f"  above 95% band: {ro > hi}")
