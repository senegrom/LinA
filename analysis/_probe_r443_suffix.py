"""Probe: final-syllable (suffix) distribution by site, restricted to multi-sign
tokens. Compare HT, KH, ZA, PK, IO. Look at -E/-JE (Theran R342), -ZA-SE (Zakros
R363), and general suffix frequency. Also count how cult-formula stems inflate
each site's lexicon."""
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

d = json.load(open(INSCR, encoding="utf-8"))
site_final = defaultdict(Counter)   # site -> final-syllable counter (multi-sign tokens, by OCCURRENCE)
site_multi_n = Counter()
for rec in d.values():
    if not isinstance(rec, dict): continue
    site = (rec.get("site") or "").strip()
    for w in (rec.get("transliteratedWords") or []):
        s = str(w).strip()
        if classify(s)=="TOKEN" and "-" in s:
            parts = s.split("-")
            site_final[site][parts[-1]] += 1
            site_multi_n[site] += 1

for site in ["Haghia Triada","Khania","Zakros","Palaikastro","Iouktas"]:
    n = site_multi_n[site]
    print(f"\n{site} (n_multi_tok={n}) top finals:")
    for fin, c in site_final[site].most_common(12):
        print(f"   -{fin:6s} {c:4d}  {100*c/max(1,n):5.1f}%")

# specific: -E, -JE, final E / JA, and -ZA-SE 2-syll suffix
print("\n--- -E and -JE final by site (Theran R342 hypothesis) ---")
for site in ["Haghia Triada","Khania","Zakros","Palaikastro","Iouktas","Thera"]:
    n=site_multi_n[site]
    e=site_final[site].get("E",0); je=site_final[site].get("JE",0); ja=site_final[site].get("JA",0)
    print(f"  {site:16s} n={n:4d}  -E={e}({100*e/max(1,n):.1f}%) -JE={je} -JA={ja}")
