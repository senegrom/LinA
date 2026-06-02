import sys, json
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
print("TYPE:", type(raw))
print("NUM RECORDS:", len(raw))
vals = list(raw.values())
print("---SAMPLE RECORD KEYS---")
print(list(vals[0].keys()))
print("---8 SAMPLE RECORDS---")
for v in vals[:8]:
    print("SITE:", repr(v.get("site")), "| SUPPORT:", repr(v.get("support")))
    print("  transliteratedWords:", repr(v.get("transliteratedWords"))[:300])
    print("  words:", repr(v.get("words"))[:120])
    print()

# How are syllabograms vs logograms vs *NNN distinguished?
# Collect all distinct sign tokens from transliteratedWords
from collections import Counter
sign_counter = Counter()
sep_set = set()
n_with_tlw = 0
for v in vals:
    tlw = v.get("transliteratedWords")
    if not tlw:
        continue
    n_with_tlw += 1
    # tlw could be list or string
    if isinstance(tlw, list):
        words = tlw
    else:
        words = [tlw]
    for w in words:
        if not isinstance(w, str):
            continue
        # signs separated by "-"
        for ch in w:
            if not (ch.isalnum() or ch in "-"):
                sep_set.add(ch)
        for sign in w.split("-"):
            sign_counter[sign] += 1

print("RECORDS WITH transliteratedWords:", n_with_tlw)
print("NON-ALNUM-NONHYPHEN CHARS seen in words:", sorted(sep_set))
print("DISTINCT SIGN TOKENS:", len(sign_counter))
print("---TOP 60 SIGN TOKENS---")
for s, c in sign_counter.most_common(60):
    print(f"  {c:6d}  {s!r}")
