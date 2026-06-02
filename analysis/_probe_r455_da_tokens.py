import json, sys, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
SEP = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–", "𐄁", " "}
COMMODITY_LOGOS = {"GRA","VIN","OLE","CYP","OLIV","VIR","FIC","VAS","TEL","BOS","OVIS","SUS","CAP","EQU","FAR","LANA","AROM","CROC","RICE","GRA-S"}
WL = {"A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","A-NA-TI-*301-WA-JA","*301-WA","*28B-NU-MA-RE"}

def is_logo(s):
    if s in COMMODITY_LOGOS: return True
    if s in WL: return False
    if s.startswith("*"): return True
    if "+" in s: return True
    if re.search(r"\*\d", s): return True
    if "AROM" in s and "-" in s: return True
    return False

def looks_token(s):
    if s in WL: return True
    if is_logo(s): return False
    if "-" in s:
        return all(re_syl.fullmatch(p) for p in s.split("-"))
    return bool(re_syl.fullmatch(s))

freq = Counter()
for k, e in d.items():
    if not isinstance(e, dict): continue
    for w in (e.get("transliteratedWords") or []):
        s = str(w).strip()
        if not s or s in SEP: continue
        if looks_token(s):
            freq[s] += 1

def signs(t): return [p for p in t.split("-") if p]

# DA-initial multi-sign
da = sorted([t for t in freq if signs(t) and signs(t)[0] == "DA" and len(signs(t)) >= 2], key=lambda t: -freq[t])
print("=== DA-initial multi-sign tokens (count) ===")
print("N types:", len(da), "| total occ:", sum(freq[t] for t in da))
for t in da:
    rem = "-".join(signs(t)[1:])
    rem_att = rem in freq
    print(f"  {t:<18} {freq[t]:>3}  rem={rem:<14} rem_attested={rem_att} ({freq.get(rem,0)}x)")

# control initials
print("\n=== control initials: type counts (multi-sign) ===")
for init in ["DA","KU","A","SI","KI","TA","RA","PA","TI","TE","JA","DI","MA","NA","RE","RO","KA","SA","SU","NI","DU","WA"]:
    toks = [t for t in freq if signs(t) and signs(t)[0] == init and len(signs(t)) >= 2]
    if not toks: continue
    rem_ok = sum(1 for t in toks if "-".join(signs(t)[1:]) in freq)
    print(f"  {init:<3} types={len(toks):>3}  rem-attested={rem_ok:>3} ({100*rem_ok/len(toks):.0f}%)  occ={sum(freq[t] for t in toks)}")

print("\ntotal token types:", len(freq), "| total occ:", sum(freq.values()))
