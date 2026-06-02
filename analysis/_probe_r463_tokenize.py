"""R463 probe: learn exact tokenization of transliteratedWords stream.

Goal: determine
  - the word-divider encoding (the တ1 glyph?)
  - what numerals / fractions look like
  - what logograms look like
  - what *NNN signs look like
  - what compound logogram tokens look like (GRA+...)
  - distribution of token shapes so we can write robust classifiers
"""
import json, sys, re
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(CORPUS, "r", encoding="utf-8") as f:
    data = json.load(f)

out = []
def p(*a):
    out.append(" ".join(str(x) for x in a))

p("N records:", len(data))

# 1. Inventory every distinct token in transliteratedWords + its codepoints for short/odd ones
all_tokens = Counter()
divider_like = Counter()
for k, e in data.items():
    tw = e.get("transliteratedWords") or []
    for w in tw:
        if isinstance(w, str):
            all_tokens[w] += 1

p("\nTotal token occurrences (raw transliteratedWords):", sum(all_tokens.values()))
p("Distinct raw tokens:", len(all_tokens))

# 2. Classify token shapes
# Show the rarest "weird" short tokens with their codepoints
p("\n--- Non-alphabetic / structural tokens (with codepoints) ---")
shown = 0
for tok, c in all_tokens.most_common():
    # a token is "structural/weird" if it has no A-Z letters
    if not re.search(r"[A-Za-z]", tok):
        cps = " ".join(f"U+{ord(ch):04X}" for ch in tok)
        p(f"  freq={c:5d}  repr={tok!r:30s}  cps=[{cps}]")
        shown += 1
        if shown > 40:
            break

# 3. What does \n look like, and the divider?
p("\n--- Specific known structural tokens ---")
for probe in ["\n", "𐄁", "\U00010101"]:
    p(f"  probe={probe!r} -> freq in tokens = {all_tokens.get(probe,0)}")

# 4. Numerals / fractions: tokens that are purely digits or contain fraction glyphs
p("\n--- Numeral-like tokens (digits, slashes, fraction chars) ---")
num_like = Counter()
for tok, c in all_tokens.items():
    if re.fullmatch(r"[0-9.,/]+", tok) or "⁄" in tok or "½" in tok:
        num_like[tok] += c
for tok, c in num_like.most_common(30):
    cps = " ".join(f"U+{ord(ch):04X}" for ch in tok)
    p(f"  freq={c:5d}  repr={tok!r:18s}  cps=[{cps}]")
p("  total numeral-like token TYPES:", len(num_like), "occurrences:", sum(num_like.values()))

# 5. Logogram tokens (uppercase, no lowercase, may contain + and digits, no hyphen-lowercase)
p("\n--- Uppercase 'logogram-ish' tokens (top 60 by freq) ---")
def looks_logogram(tok):
    # all letters uppercase, allow + * digits
    letters = [c for c in tok if c.isalpha()]
    if not letters:
        return False
    return all(c.isupper() for c in letters)
logo = Counter()
for tok, c in all_tokens.items():
    if looks_logogram(tok):
        logo[tok] += c
for tok, c in logo.most_common(60):
    p(f"  freq={c:5d}  {tok!r}")
p("  total logogram-ish TYPES:", len(logo))

# 6. Tokens containing '*' (unidentified signs *NNN)
p("\n--- Tokens containing '*' (top 40) ---")
star = Counter()
for tok, c in all_tokens.items():
    if "*" in tok:
        star[tok] += c
for tok, c in star.most_common(40):
    p(f"  freq={c:5d}  {tok!r}")
p("  total '*'-containing TYPES:", len(star))

# 7. 'Clean syllabic' words: only uppercase syllabogram units joined by '-',
#    where each unit is a CV-ish ascii string (letters + optional subscript digit/₂ etc.)
p("\n--- Sample 'clean' multi-syllable words ---")
def syllable_units(tok):
    return tok.split("-")
clean = Counter()
SUB = "₂₃₄₅₆"
def is_clean_syllabic(tok):
    if "-" not in tok:
        # single syllabogram word -- could still be syllabic (e.g. 'I', 'A')
        pass
    if "*" in tok or "+" in tok:
        return False
    units = tok.split("-")
    for u in units:
        # unit should be letters possibly + a subscript digit or trailing ascii digit
        core = u.rstrip("0123456789" + SUB)
        if not core:
            return False
        if not re.fullmatch(r"[A-Za-z]+", core):
            return False
    return True
for tok, c in all_tokens.items():
    if tok in ("\n",):
        continue
    if is_clean_syllabic(tok):
        clean[tok] += c
sample = [t for t in clean if "-" in t][:25]
for t in sample:
    p(f"  {t!r}  (units={t.split('-')})")
p("  total clean-syllabic word TYPES:", len(clean), " occurrences:", sum(clean.values()))

# 8. distribution of '-'-unit length among clean syllabic words
lens = Counter(len(t.split("-")) for t in clean)
p("  clean-syllabic word length (in syllabograms) distribution:", dict(sorted(lens.items())))

# 9. Sample a couple of full records' transliteratedWords to see sequencing
p("\n--- Two full transliteratedWords sequences ---")
cnt = 0
for k, e in data.items():
    tw = e.get("transliteratedWords") or []
    if len(tw) > 8:
        p(f"  [{k}] ({e.get('support','?')}):")
        p("    " + repr(tw[:30]))
        cnt += 1
        if cnt >= 3:
            break

with open("E:/OneDrive/Coding/LinA/analysis/_probe_r463_tokenize_out.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("wrote probe out;", len(out), "lines")
