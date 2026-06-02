import sys, json, collections
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

# --- Characterise the HT Wa-nodule series ---
wa = {rid:rec for rid,rec in raw.items() if rid.startswith("HTWa")}
print("N HTWa* records:", len(wa))
print("Wa supports:", collections.Counter(r.get("support") for r in wa.values()))
print("Wa sites:", collections.Counter(r.get("site") for r in wa.values()))

# Length distribution of Wa nodules (content tokens, excluding newline & dividers)
def content_tokens(rec):
    out = []
    for w in rec.get("transliteratedWords", []):
        if w == "\n" or w.strip()=="":
            continue
        out.append(w)
    return out

print("\n=== HT Wa-nodule content-length distribution ===")
lens = collections.Counter()
for rid, rec in wa.items():
    lens[len(content_tokens(rec))] += 1
for L in sorted(lens):
    print(f"   {L} content-tokens: {lens[L]} nodules")

# What single-token words appear on Wa nodules (these are the candidate seal-tag PNs)?
print("\n=== Tokens appearing as the SOLE content on a single Wa nodule (whole-record types) ===")
sole = collections.Counter()
for rid, rec in wa.items():
    ct = content_tokens(rec)
    if len(ct) == 1:
        sole[ct[0]] += 1
print("N Wa nodules with exactly 1 content token:", sum(sole.values()))
print("Distinct sole-token types:", len(sole))
for tok, c in sole.most_common(40):
    print(f"   {tok!r}: {c}")

# I-RA2 rank among them
print("\nI-RA₂ count as sole token:", sole.get("I-RA₂"))
