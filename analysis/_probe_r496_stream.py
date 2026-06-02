"""R496 probe: verify the syllabic sign-stream tokenizer before the main run.

Checks:
  - token classification counts (TOKEN / LOGO / INT / FRAC / SEP / OTHER)
  - that subscript syllables (RA2 etc.) are NOT eaten as numerals (R464 pitfall)
  - that *NNN, +-ligatures, commodity logos are excluded
  - the per-inscription token-sequence (for across-word boundary handling)
  - register (admin vs cult) tagging by support/site/id-series
  - unigram sign inventory + total stream length (within-word adjacency budget)
"""
from __future__ import annotations
import json, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/_probe_r496_stream_out.txt"

L = []
def p(*a): L.append(" ".join(str(x) for x in a))

# ---- classification (R418/R411 idiom) -------------------------------------
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾≈")
COMMODITY_LOGOS = {
    "GRA","VIN","OLE","CYP","OLIV","VIR","FIC","VAS","TEL","BOS","OVIS",
    "SUS","CAP","EQU","FAR","LANA","AROM","CROC","RICE","GRA-S","HIDE","MUL",
}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")
TOKEN_WHITELIST = {
    "A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","A-NA-TI-*301-WA-JA",
    "*301-WA","*28B-NU-MA-RE",
}
def is_lina_num_char(s): return any(0x10740 <= ord(c) <= 0x1077F for c in s)
def is_logogram(s):
    if s in COMMODITY_LOGOS: return True
    if s in TOKEN_WHITELIST: return False
    if s.startswith("*"): return True
    if "+" in s: return True
    if re.search(r"\*\d", s): return True
    if "[" in s or "]" in s: return True   # VIR+[?] etc
    if "AROM" in s and "-" in s: return True
    return False
def looks_token(s):
    if s in TOKEN_WHITELIST: return True
    if is_logogram(s): return False
    if "-" in s:
        return all(re_syl.fullmatch(x) for x in s.split("-"))
    return bool(re_syl.fullmatch(s))
def classify(s):
    if s in SEP_CHARS: return "SEP"
    if not s.strip() or s == "None": return "SEP"
    if re_int.fullmatch(s): return "INT"
    if re_frac_only.fullmatch(s): return "FRAC"
    if s.startswith("≈"): return "FRAC"
    if is_lina_num_char(s): return "INT"
    if is_logogram(s): return "LOGO"
    if looks_token(s): return "TOKEN"
    return "OTHER"

with open(INSCR, encoding="utf-8") as f:
    data = json.load(f)

cls = Counter()
other = Counter()
tok_types = Counter()
for rec in data.values():
    if not isinstance(rec, dict): continue
    for w in rec.get("transliteratedWords") or []:
        s = str(w).strip()
        if not s: continue
        c = classify(s)
        cls[c] += 1
        if c == "OTHER": other[s] += 1
        if c == "TOKEN": tok_types[s] += 1

p("records:", len(data))
p("entry classification:", dict(cls.most_common()))
p("OTHER (top 30):")
for t,c in other.most_common(30):
    p("   ", repr(t), c)

# R464 sanity: subscript syllables must be TOKEN, *NNN must be LOGO/INT
p("\n--- R464 pitfall checks ---")
for probe in ["QE-RA₂-U","RA₂","SA-RA₂","KU-PA₃-NU","*301","*304","*301+*311","17","¹⁄₂","≈ ¹⁄₆"]:
    p("   ", repr(probe), "->", classify(probe))

# unigram inventory over within-token signs
sign_uni = Counter()
n_tokens = 0
n_sign_positions = 0
for rec in data.values():
    if not isinstance(rec, dict): continue
    for w in rec.get("transliteratedWords") or []:
        s = str(w).strip()
        if classify(s) == "TOKEN":
            n_tokens += 1
            parts = s.split("-")
            n_sign_positions += len(parts)
            for sg in parts: sign_uni[sg] += 1
p("\nTOKEN occurrences:", n_tokens)
p("within-token sign positions (stream length):", n_sign_positions)
p("distinct signs:", len(sign_uni))
p("top 30 signs:", sign_uni.most_common(30))
# within-word bigram positions: sum(len-1) over multi-sign tokens
bg_positions = sum((len(t.split("-"))-1) for t in
                   (str(w).strip() for rec in data.values() if isinstance(rec,dict)
                    for w in (rec.get("transliteratedWords") or []))
                   if classify(t)=="TOKEN")
p("within-word bigram positions:", bg_positions)

# register tagging probe
def support_of(rec): return (rec.get("support") or "").strip()
sup_counter = Counter()
for rec in data.values():
    if isinstance(rec, dict): sup_counter[support_of(rec)] += 1
p("\nsupport types:", dict(sup_counter.most_common()))

with open(OUT,"w",encoding="utf-8") as f: f.write("\n".join(L))
print("probe done;", len(L), "lines ->", OUT)
