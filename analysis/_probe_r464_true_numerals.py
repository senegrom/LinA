import sys, json, collections, unicodedata
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

wa = {rid: rec for rid, rec in raw.items() if rid.startswith("HTWa")}

def content_tokens(rec):
    return [w for w in rec.get("transliteratedWords", [])
            if w != "\n" and isinstance(w, str) and w.strip() != ""]

# Enumerate EVERY distinct content token + its unicode breakdown, so we can
# decide which are genuine numerals/fractions vs syllabograms/logograms.
toks = collections.Counter()
for r in wa.values():
    for t in content_tokens(r):
        toks[t] += 1

print("=== All distinct Wa content tokens (count) + codepoint names ===")
for t, c in toks.most_common():
    names = []
    for ch in t:
        try:
            nm = unicodedata.name(ch)
        except ValueError:
            nm = "?"
        names.append(f"{ch}={hex(ord(ch))}({nm})")
    print(f"  {t!r:30s} x{c:4d}   {' '.join(names)}")
