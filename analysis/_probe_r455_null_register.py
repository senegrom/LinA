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
    if "-" in s: return all(re_syl.fullmatch(p) for p in s.split("-"))
    return bool(re_syl.fullmatch(s))
def signs(t): return [p for p in t.split("-") if p]

freq = Counter()
for k, e in d.items():
    if not isinstance(e, dict): continue
    for w in (e.get("transliteratedWords") or []):
        s = str(w).strip()
        if not s or s in SEP: continue
        if looks_token(s): freq[s] += 1

# initial-sign distribution among multi-sign types (type-based) and token-based
multi = [t for t in freq if len(signs(t)) >= 2]
init_type = Counter(signs(t)[0] for t in multi)
init_tok = Counter()
for t in multi: init_tok[signs(t)[0]] += freq[t]
# also count DA occurrences as a SIGN anywhere
sign_occ = Counter()
for t, c in freq.items():
    for s in signs(t): sign_occ[s] += c
total_sign_occ = sum(sign_occ.values())

print("multi-sign types:", len(multi))
print("DA as initial-sign of multi types:", init_type["DA"], f"({100*init_type['DA']/len(multi):.1f}% of multi types)")
print("DA overall sign-occurrence share:", sign_occ["DA"], f"/{total_sign_occ} = {100*sign_occ['DA']/total_sign_occ:.2f}%")
# expected number of multi-types starting with DA if first-sign ~ overall sign freq
# proportion of first-sign positions that are DA under unigram null:
first_signs = Counter(signs(t)[0] for t in multi)
print("\nTop-12 initial signs of multi types (type count):")
for s, c in init_type.most_common(12):
    print(f"  {s:<3} {c:>3} types  ({100*c/len(multi):.1f}%)  overall-sign-share={100*sign_occ[s]/total_sign_occ:.2f}%")

# Register inference per inscription: admin if has numeral+commodity-logo; cult if site/support cultic or has cult tokens
LINA_NUM = lambda s: any(0x10740 <= ord(ch) <= 0x1077F for ch in s) or s.isdigit()
CULT_SUPPORTS = {"Libation Table","Ladle","Stone Vessel","Offering Table","Vessel","Cup","Pithos"}
CULT_TOKENS = {"JA-SA-SA-RA-ME","A-SA-SA-RA-ME","SA-SA-RA-ME","I-DA-SA-SA-RA-ME","A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","JA-DI-KI-TU","I-PI-NA-MA","I-DA-MA-TE","DA-MA-TE","U-NA-KA-NA-SI","SI-RU-TE","DU-PU2-RE"}

# per-token register: aggregate over inscriptions it appears in
tok_admin = defaultdict(int); tok_cult = defaultdict(int); tok_sites = defaultdict(set); tok_supports=defaultdict(Counter)
for k, e in d.items():
    if not isinstance(e, dict): continue
    tw = e.get("transliteratedWords") or []
    raw = [str(w).strip() for w in tw if str(w).strip()]
    toks = [s for s in raw if looks_token(s)]
    has_num = any(LINA_NUM(s) for s in raw)
    has_logo = any(is_logo(s) for s in raw)
    is_admin = has_num and has_logo
    sup = (e.get("support") or "").strip()
    site = (e.get("site") or "").strip()
    has_cult = bool(set(toks) & CULT_TOKENS) or sup in CULT_SUPPORTS
    for t in set(toks):
        if is_admin: tok_admin[t]+=1
        if has_cult: tok_cult[t]+=1
        if site: tok_sites[t].add(site)
        if sup: tok_supports[t][sup]+=1

da = sorted([t for t in multi if signs(t)[0]=="DA"], key=lambda t:-freq[t])
print("\n=== DA-token register/role ===")
for t in da:
    print(f"  {t:<16} cnt={freq[t]:>2} admin={tok_admin[t]} cult={tok_cult[t]} sites={sorted(tok_sites[t])} sup={dict(tok_supports[t])}")

# support distribution overall to design cult detector
print("\n=== support value frequencies (top 20) ===")
sc = Counter()
for k,e in d.items():
    if isinstance(e,dict):
        sc[(e.get('support') or '').strip()] += 1
for s,c in sc.most_common(20):
    print(f"  {s!r:<28} {c}")
