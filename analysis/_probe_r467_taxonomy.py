import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

def recs_with_support(*words):
    out = []
    for rid, rec in raw.items():
        sup = str(rec.get("support","")).lower()
        if any(w in sup for w in words):
            out.append((rid, rec))
    return out

roundels = recs_with_support("round")
nodules  = recs_with_support("nodul")
print(f"Roundels: {len(roundels)}   Nodules: {len(nodules)}")

# --- Roundel sites ---
print("\n=== ROUNDEL sites ===")
rs = collections.Counter(rec.get("site","") for _, rec in roundels)
for s, c in rs.most_common():
    print(f"   {s!r}: {c}")

# --- Roundel id-prefixes (HTWc, KHWc, etc) ---
print("\n=== ROUNDEL id prefixes (letters before digits) ===")
def prefix(rid):
    m = re.match(r"^([A-Za-z]+)", rid)
    return m.group(1) if m else rid
rp = collections.Counter(prefix(rid) for rid, _ in roundels)
for p, c in rp.most_common():
    print(f"   {p!r}: {c}")

print("\n=== NODULE id prefixes ===")
npfx = collections.Counter(prefix(rid) for rid, _ in nodules)
for p, c in npfx.most_common(15):
    print(f"   {p!r}: {c}")

# --- Token taxonomy: classify each token in roundels & nodules ---
# We'll print the FULL distinct token inventory for roundels with counts,
# so we can hand-verify what is a logogram / numeral / fraction / PN.
print("\n=== ALL distinct ROUNDEL transliteratedWords tokens (with counts) ===")
rtok = collections.Counter()
for _, rec in roundels:
    for w in rec.get("transliteratedWords", []):
        rtok[w] += 1
for tok, c in rtok.most_common():
    print(f"   {tok!r}  ({c})")

# --- numeral/fraction characters: collect unique non-letter tokens ---
print("\n=== Tokens with NO ascii letters (numerals/fractions/marks) across BOTH ===")
nonalpha = collections.Counter()
for _, rec in roundels + nodules:
    for w in rec.get("transliteratedWords", []):
        if not re.search(r"[A-Za-z]", w):
            nonalpha[w] += 1
for tok, c in nonalpha.most_common():
    print(f"   {tok!r}  ({c})  codepoints={[hex(ord(ch)) for ch in tok]}")

# --- single-sign syllabic tokens (one syllable, no hyphen, has letters) ---
print("\n=== SINGLE-sign-ish tokens (letters, no hyphen) in ROUNDELS ===")
single = collections.Counter()
for _, rec in roundels:
    for w in rec.get("transliteratedWords", []):
        if re.search(r"[A-Za-z]", w) and "-" not in w:
            single[w] += 1
for tok, c in single.most_common():
    print(f"   {tok!r}  ({c})")

# --- how many tokens per roundel (token count distribution) ---
print("\n=== Token-count per roundel (transliteratedWords length) ===")
tc = collections.Counter(len(rec.get("transliteratedWords", [])) for _, rec in roundels)
for n in sorted(tc):
    print(f"   {n} tokens: {tc[n]} roundels")
