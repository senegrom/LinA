import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

# --- Support-type vocabulary ---
print("=== SUPPORT types ===")
supports = collections.Counter(rec.get("support","") for rec in raw.values())
for s, c in supports.most_common():
    print(f"   {s!r}: {c}")

# --- Sites ---
print("\n=== SITES (top 15) ===")
sites = collections.Counter(rec.get("site","") for rec in raw.values())
for s, c in sites.most_common(15):
    print(f"   {s!r}: {c}")

# --- Hunt for I-RA2 variants in transliteratedWords across whole corpus ---
print("\n=== Token spellings containing 'RA2'/'RA₂' with I- prefix ===")
tok_counter = collections.Counter()
for rec in raw.values():
    for w in rec.get("transliteratedWords", []):
        tok_counter[w] += 1

# any token whose uppercased form mentions IRA2 / I-RA2 / I-RA₂
cands = collections.Counter()
for tok, c in tok_counter.items():
    t = tok.upper()
    # normalise subscript 2
    norm = t.replace("₂","2")
    if "I-RA2" in norm or norm == "IRA2" or norm.startswith("I-RA2"):
        cands[tok] += c
print("Tokens normalising to I-RA2*:")
for tok, c in cands.most_common():
    print(f"   {tok!r}  (raw count {c})")

print("\n=== Broader: any token containing 'RA2' or 'RA₂' (to see naming convention) ===")
ra2 = collections.Counter()
for tok, c in tok_counter.items():
    norm = tok.upper().replace("₂","2")
    if "RA2" in norm:
        ra2[tok] += c
for tok, c in ra2.most_common(40):
    print(f"   {tok!r}  ({c})")

print("\n=== Star-form *NNN tokens (logogram numbering) sample ===")
star = collections.Counter()
for tok, c in tok_counter.items():
    if "*" in tok:
        star[tok] += c
for tok, c in star.most_common(30):
    print(f"   {tok!r}  ({c})")
