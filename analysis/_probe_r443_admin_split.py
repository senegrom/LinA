"""Probe: split each site's tokens into ADMIN-register vs CULT-register by
support type. Report admin token counts per site (determines HT vs KH admin
dialect testability) and chancery-term attestation by site."""
import json, re, sys
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {"GRA","VIN","OLE","CYP","OLIV","VIR","FIC","VAS","TEL","BOS","OVIS","SUS","CAP","EQU","FAR","LANA","AROM","CROC","RICE","GRA-S"}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")
WL = {"A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","A-NA-TI-*301-WA-JA","*301-WA","*28B-NU-MA-RE"}
def is_linA_number_char(s): return any(0x10740<=ord(c)<=0x1077F for c in s)
def is_logogram(s):
    if s in COMMODITY_LOGOS: return True
    if s in WL: return False
    if s.startswith("*") or "+" in s: return True
    if re.search(r"\*\d", s): return True
    if "AROM" in s and "-" in s: return True
    return False
def looks_like_token(s):
    if s in WL: return True
    if is_logogram(s): return False
    if "-" in s: return all(re_syl.fullmatch(p) for p in s.split("-"))
    return bool(re_syl.fullmatch(s))
def classify(s):
    if s in SEP_CHARS or not s.strip() or s=="None": return "SEP"
    if re_int.fullmatch(s): return "INT"
    if re_frac_only.fullmatch(s) or s.startswith("≈"): return "FRAC"
    if is_linA_number_char(s): return "INT"
    if is_logogram(s): return "LOGO"
    if looks_like_token(s): return "TOKEN"
    return "OTHER"

ADMIN_SUPPORT = {"Tablet","Nodule","Roundel","Sealing","Label","Lames (short thin tablet)","4-sided bar","Inked inscription","Metal object","Architecture"}
CULT_SUPPORT = {"Stone vessel","Clay vessel","Triton","Loom weight","Stone object","Libation table","Ladle","Lamp","Pithos"}

CHANCERY = {"KU-RO","KI-RO","SA-RA2","SA-RA₂","PO-TO-KU-RO","KU-PA3-NU"}

d = json.load(open(INSCR, encoding="utf-8"))
site_admin = defaultdict(Counter)
site_cult = defaultdict(Counter)
site_admin_n = Counter(); site_cult_n = Counter()
chancery_by_site = defaultdict(Counter)
unk_support = Counter()
for rec in d.values():
    if not isinstance(rec, dict): continue
    site = (rec.get("site") or "").strip()
    supp = (rec.get("support") or "").strip()
    if supp in ADMIN_SUPPORT: reg="ADMIN"
    elif supp in CULT_SUPPORT: reg="CULT"
    else:
        reg="UNK"; unk_support[supp]+=1
    for w in (rec.get("transliteratedWords") or []):
        s = str(w).strip()
        if classify(s)=="TOKEN":
            if reg=="ADMIN": site_admin[site][s]+=1; site_admin_n[site]+=1
            elif reg=="CULT": site_cult[site][s]+=1; site_cult_n[site]+=1
            for ch in CHANCERY:
                if s==ch: chancery_by_site[ch][site]+=1

print("ADMIN-register token occ / distinct, and CULT-register, per site:")
print(f"  {'site':18s} {'adm_occ':>7s} {'adm_dist':>8s} {'cult_occ':>8s} {'cult_dist':>9s}")
sites = ["Haghia Triada","Khania","Zakros","Palaikastro","Iouktas","Phaistos","Knossos","Arkhalkhori","Syme","Malia","Petras","Thera"]
for site in sites:
    print(f"  {site:18s} {site_admin_n[site]:7d} {len(site_admin[site]):8d} {site_cult_n[site]:8d} {len(site_cult[site]):9d}")

print("\nUNKNOWN support types (not classified admin/cult):", dict(unk_support.most_common(12)))

print("\nChancery-term attestation by site (occurrences):")
for ch in ["KU-RO","KI-RO","SA-RA2","SA-RA₂","PO-TO-KU-RO"]:
    print(f"  {ch:12s} {dict(chancery_by_site[ch].most_common(10))}")
