import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

# Identify the set of COMMODITY logograms used on TABLETS (the canonical accounting docs),
# so we have a data-driven commodity-logogram lexicon rather than guessing.
# A "logogram token" heuristic: all-uppercase letters / digits / + / [ ] / * with NO lowercase
# and NOT a pure numeral/fraction, and length-by-syllable not hyphen-joined-lowercase.

SYLL = re.compile(r"^[A-Z]{1,3}[0-9]?$")  # single syllabogram like KA, RA2->RA₂ handled sep
NUMER = re.compile(r"^[0-9]+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞")
DIVIDERS = {"\n", "\U0001076b", "\U00010101", "𐄁", "—", "≈", "?", "≈ ¹⁄₆"}

# Collect commodity-logogram-looking tokens that co-occur with numerals on tablets
tablet_logos = collections.Counter()
for rid, rec in raw.items():
    if rec.get("support") != "Tablet":
        continue
    toks = rec.get("transliteratedWords", [])
    for i, t in enumerate(toks):
        if not isinstance(t, str): continue
        # candidate commodity logogram: contains an uppercase logogram name (>=3 caps or known)
        # We'll just collect tokens that look like LOGOGRAMS: have uppercase letters, not hyphenated lowercase-syllabic
        if re.search(r"[A-Z]", t) and not re.search(r"[a-z]", t):
            # exclude pure numerals/dividers
            if t in DIVIDERS or NUMER.match(t): continue
            if all(ch in FRAC_CHARS for ch in t): continue
            tablet_logos[t] += 1

print("=== Most common LOGOGRAM-form tokens on TABLETS (top 60) ===")
for t, c in tablet_logos.most_common(60):
    print(f"   {t!r}  ({c})")

# Known Linear A commodity logograms (GORILA standard set), as a reference lexicon
COMMODITY = {"GRA","OLE","OLIV","VIN","NI","FIC","CYP","AROM","TELA","LANA","HORD",
             "OVIS","CAP","SUS","BOS","VIR","MUL","GRA+","OLE+","*","CAPm","CAPf",
             "OVISm","OVISf","SUSm","SUSf","BOSm","BOSf","HIDE","VAS","GAL","KU-RO"}
def base(tok):
    # take logogram base before + or - or digit
    m = re.match(r"^([A-Z]+)", tok)
    return m.group(1) if m else tok

print("\n=== Base-logogram frequency on TABLETS (commodity classes) ===")
bc = collections.Counter()
for t,c in tablet_logos.items():
    bc[base(t)] += c
for b,c in bc.most_common(40):
    flag = "  <-COMMODITY" if b in {"GRA","OLE","OLIV","VIN","NI","FIC","CYP","AROM","TELA","LANA","HORD","OVIS","CAP","SUS","BOS","VIR","MUL","HIDE","VAS","GAL"} else ""
    print(f"   {b!r}  ({c}){flag}")

# Now: how many TABLET records contain >=1 numeral, vs roundels vs nodules (quick preview)
def feats(rec):
    toks = [t for t in rec.get("transliteratedWords", []) if isinstance(t,str)]
    content = [t for t in toks if t not in DIVIDERS]
    has_num = any(NUMER.match(t) or all(ch in FRAC_CHARS for ch in t) for t in content if t)
    return len(content), has_num

for sup in ("Tablet","Roundel","Nodule","Sealing"):
    recs = [r for r in raw.values() if r.get("support")==sup]
    n = len(recs)
    nnum = sum(1 for r in recs if feats(r)[1])
    print(f"\n{sup}: N={n}, has-numeral={nnum} ({100*nnum/n:.1f}%)")
