import sys, json, collections
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

TARGET = "I-RA₂"

def norm(t):
    return t.upper().replace("₂","2").replace("₃","3").replace("₄","4")

print("=== Every record containing exact token", repr(TARGET), "in transliteratedWords ===\n")
hits = []
for rid, rec in raw.items():
    tw = rec.get("transliteratedWords", [])
    if TARGET in tw:
        hits.append((rid, rec))

print("N records with at least one I-RA₂:", len(hits))
total_occ = 0
for rid, rec in hits:
    tw = rec.get("transliteratedWords", [])
    occ = tw.count(TARGET)
    total_occ += occ
    positions = [i for i,w in enumerate(tw) if w == TARGET]
    print(f"\n--- {rid}  occ={occ}  positions={positions}")
    print(f"    support : {rec.get('support')!r}")
    print(f"    site    : {rec.get('site')!r}")
    print(f"    scribe  : {rec.get('scribe')!r}")
    print(f"    findspot: {rec.get('findspot')!r}")
    print(f"    context : {rec.get('context')!r}")
    # co-text: full transliterated sequence
    seq = " ".join(w if w!="\n" else "/" for w in tw)
    print(f"    SEQ     : {seq}")
print("\nTOTAL I-RA₂ occurrences:", total_occ)
