"""Probe: count syllabic TOKENs by site, support-type distribution, and how
many tokens carry the cult-formula stems. Decide site qualification + register tag."""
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
    if s.startswith("*"): return True
    if "+" in s: return True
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
    if re_frac_only.fullmatch(s): return "FRAC"
    if s.startswith("≈"): return "FRAC"
    if is_linA_number_char(s): return "INT"
    if is_logogram(s): return "LOGO"
    if looks_like_token(s): return "TOKEN"
    return "OTHER"

d = json.load(open(INSCR, encoding="utf-8"))
site_tok = defaultdict(Counter)        # site -> token-type counter
site_support = defaultdict(Counter)
site_ntok = Counter()
for rec in d.values():
    if not isinstance(rec, dict): continue
    site = (rec.get("site") or "").strip()
    supp = (rec.get("support") or "").strip()
    site_support[site][supp] += 1
    for w in (rec.get("transliteratedWords") or []):
        s = str(w).strip()
        if classify(s) == "TOKEN":
            site_tok[site][s] += 1
            site_ntok[site] += 1

print("SITE | n_token_occ | n_distinct_token")
for site, n in site_ntok.most_common(15):
    print(f"  {site:18s} {n:6d}  {len(site_tok[site]):5d}")

print("\nSupport types per major site:")
for site in ["Haghia Triada","Khania","Zakros","Palaikastro","Iouktas","Phaistos","Knossos","Thera"]:
    print(f"  {site}: {dict(site_support[site].most_common(6))}")
