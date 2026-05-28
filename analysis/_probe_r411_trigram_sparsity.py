"""Check trigram-context sparsity and LinB count (self-contained)."""
import io, sys, json, re
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {"GRA","VIN","OLE","CYP","OLIV","VIR","FIC","VAS","TEL",
    "BOS","OVIS","SUS","CAP","EQU","FAR","LANA","AROM","CROC","RICE","GRA-S"}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")
WL = {"A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","A-NA-TI-*301-WA-JA",
      "*301-WA","*28B-NU-MA-RE"}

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
def cls(s):
    if s in SEP_CHARS or not s.strip() or s == "None": return "SEP"
    if re_int.fullmatch(s): return "INT"
    if re_frac_only.fullmatch(s) or s.startswith("≈"): return "FRAC"
    if is_num(s): return "INT"
    if is_logo(s): return "LOGO"
    if is_tok(s): return "TOKEN"
    return "OTHER"

d = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
token_streams = []
for _t, r in d.items():
    if not isinstance(r, dict): continue
    for wd in (r.get("transliteratedWords") or []):
        s = str(wd).strip()
        if s and cls(s) == "TOKEN":
            token_streams.append(s.split("-"))

stream = [s for toks in token_streams for s in toks]
print("stream len", len(stream))
bi_ctx = Counter(zip(stream[:-2], stream[1:-1]))
tri = Counter(zip(stream[:-2], stream[1:-1], stream[2:]))
print("distinct bigram contexts (a,b):", len(bi_ctx),
      "  once:", sum(1 for v in bi_ctx.values() if v == 1),
      f"({100*sum(1 for v in bi_ctx.values() if v==1)/len(bi_ctx):.1f}%)")
print("distinct trigrams:", len(tri), "of total", sum(tri.values()),
      "  once:", sum(1 for v in tri.values() if v == 1),
      f"({100*sum(1 for v in tri.values() if v==1)/len(tri):.1f}%)")
uni = Counter(stream[:-1])
print("distinct unigram contexts:", len(uni),
      "once:", sum(1 for v in uni.values() if v == 1))

# WITHIN-TOKEN trigram sparsity (the linguistically meaningful one)
wtri = Counter()
wctx = Counter()
for sg in token_streams:
    for a, b, c in zip(sg[:-2], sg[1:-1], sg[2:]):
        wtri[(a, b, c)] += 1
        wctx[(a, b)] += 1
print("WITHIN-token trigrams:", sum(wtri.values()),
      "distinct ctx:", len(wctx),
      "ctx once:", sum(1 for v in wctx.values() if v == 1))
