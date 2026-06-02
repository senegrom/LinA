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

# What does U+1076B look like, and where does it appear?
print("=== Records using U+1076B (\\U0001076b) ===")
for rid, rec in raw.items():
    if any("\U0001076b" in str(w) for w in rec.get("transliteratedWords", [])):
        print(f"   {rid}  support={rec.get('support')!r}  tlw={rec.get('transliteratedWords')!r}  trans={rec.get('transcription')!r}")

# Linear A logogram unicode block check: 0x10600-0x1077F is Linear A.
# Show the KHANIA roundels specifically (full token lists)
print("\n=== KHANIA roundels (transliteratedWords) — first 40 ===")
kh = [(rid,rec) for rid,rec in roundels if rec.get("site")=="Khania"]
for rid, rec in kh[:40]:
    print(f"   {rid}: {rec.get('transliteratedWords')!r}  scribe={rec.get('scribe')!r}")
print(f"(total Khania roundels: {len(kh)})")

# Compare parsedInscription vs words vs transliteratedWords lengths for roundels
print("\n=== Do 'words'/'parsedInscription' carry MORE than transliteratedWords? (roundels) ===")
moreinfo = 0
for rid, rec in roundels:
    tlw = rec.get("transliteratedWords", [])
    words = rec.get("words", [])
    if len(words) != len(tlw):
        moreinfo += 1
        if moreinfo <= 12:
            print(f"   {rid}: tlw={tlw!r}  words={words!r}")
print(f"(roundels where len(words)!=len(tlw): {moreinfo})")

# The '*NNN-VS' suffix — what is VS? Show all VS tokens with context
print("\n=== '-VS' suffixed tokens (any support) ===")
vs = collections.Counter()
for rid, rec in raw.items():
    for w in rec.get("transliteratedWords", []):
        if isinstance(w,str) and w.endswith("-VS"):
            vs[w]+=1
for tok,c in vs.most_common():
    print(f"   {tok!r}  ({c})")
# show 3 example records carrying a -VS token and their support
print("   -- example records with -VS --")
shown=0
for rid, rec in raw.items():
    if any(isinstance(w,str) and w.endswith("-VS") for w in rec.get("transliteratedWords",[])):
        print(f"      {rid} support={rec.get('support')!r} tlw={rec.get('transliteratedWords')!r}")
        shown+=1
        if shown>=6: break
