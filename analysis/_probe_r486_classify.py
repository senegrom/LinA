import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
vals = list(raw.values())

# Build the ideogram value set from ideograms.js to know which Latin names are LOGOGRAMS
# Parse the JS map manually
idg_path = "E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js"
idg_txt = open(idg_path, encoding="utf-8").read()
# entries like ["glyph","VALUE"]
pairs = re.findall(r'\["([^"]*)","([^"]*)"\]', idg_txt)
print("ideograms.js pairs parsed:", len(pairs))
idg_values = set(v for k, v in pairs)

# Collect ALL distinct word-level tokens from transliteratedWords
tok_counter = Counter()
for v in vals:
    tlw = v.get("transliteratedWords")
    if not tlw:
        continue
    if isinstance(tlw, str):
        tlw = [tlw]
    for w in tlw:
        if isinstance(w, str):
            tok_counter[w] += 1

print("DISTINCT WORD-TOKENS:", len(tok_counter))

# Now break into SIGN tokens (split on -) and classify each sign
sign_counter = Counter()
for w, c in tok_counter.items():
    for sign in w.split("-"):
        sign_counter[sign] += c

print("DISTINCT SIGN-TOKENS:", len(sign_counter))
print()

# Classification heuristics
NUM_RE = re.compile(r'^[0-9]+$')
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉≈ .")
SYLL_RE = re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')  # pure CV value possibly with subscript

def classify(sign):
    s = sign.strip()
    if s == "" or s in ("\n",):
        return "SEP/EMPTY"
    # word divider / separator unicode
    if all(ch in "𐄁\U0001076b\U000fd1eb|," for ch in s):
        return "SEP/EMPTY"
    if s == "—":
        return "SEP/EMPTY"
    # numeral
    if NUM_RE.match(s):
        return "NUMERAL"
    # fraction (contains subscript/superscript fraction chars and no letters)
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰⁄≈" for ch in s) and not re.search(r'[A-Z]', s):
        return "FRACTION"
    # contains '*' -> *NNN unidentified (but could be compound logogram with +)
    if "+" in s:
        return "LOGOGRAM(compound)"
    if s.startswith("*") or re.search(r'\*\d', s):
        return "STAR-UNID"
    # bracket/uncertain junk
    if any(ch in "[]?" for ch in s):
        return "UNCERTAIN/BRACKET"
    # pure syllabogram form?
    if SYLL_RE.match(s):
        # but Latin logogram names also match (VIN, GRA, OLE, CYP, VIR, TELA, GAL, ...)
        return "ALPHA(check)"
    return "OTHER"

cls_counter = Counter()
examples = {}
for s, c in sign_counter.items():
    cl = classify(s)
    cls_counter[cl] += c
    examples.setdefault(cl, [])
    if len(examples[cl]) < 25:
        examples[cl].append((s, c))

print("=== CLASSIFICATION TALLY (by token occurrences) ===")
for cl, c in cls_counter.most_common():
    print(f"  {cl:24s} {c:8d}")
print()
for cl in cls_counter:
    print(f"--- {cl} examples ---")
    for s, c in sorted(examples[cl], key=lambda x: -x[1]):
        print(f"    {c:6d}  {s!r}")
    print()
