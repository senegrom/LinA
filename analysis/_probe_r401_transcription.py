"""Probe transcription field for *301 nodules: maybe quantities are in transcription/parsedInscription."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(CORPUS_PATH, encoding="utf-8") as f:
    data = json.load(f)

ht_wa = {k: v for k, v in data.items() if k.startswith("HTWa")}
star301 = {k: v for k, v in ht_wa.items() if "*301" in (v.get("transliteratedWords", []) or [])}

# Survey transcription length distribution
print("===== TRANSCRIPTION FIELD =====")
trans_len = Counter()
trans_nonempty = 0
for k, v in star301.items():
    trans = v.get("transcription", "") or ""
    trans_len[len(trans)] += 1
    if trans.strip():
        trans_nonempty += 1
print(f"Records with non-empty transcription: {trans_nonempty}/225")
print("Length distribution (chars):")
for l, c in sorted(trans_len.items()):
    print(f"  len={l}: {c}")

# Sample non-empty transcriptions
print("\n===== SAMPLE NON-EMPTY TRANSCRIPTIONS =====")
shown = 0
for k, v in star301.items():
    trans = v.get("transcription", "") or ""
    if trans.strip() and len(trans) > 1:
        print(f"  {k}: transcription={trans!r}")
        print(f"          parsedInscription={v.get('parsedInscription')!r}")
        print(f"          words={v.get('words')!r}")
        shown += 1
        if shown >= 20:
            break

# Cross-check ALL HTWa: how many have numbers in transliteratedWords?
print("\n===== HTWa NODULES WITH NUMBERS =====")
import re
num_pat = re.compile(r"\d")
nodules_with_nums = 0
sample_with_nums = []
for k, v in ht_wa.items():
    tw = v.get("transliteratedWords", []) or []
    has_num = any(num_pat.search(t) for t in tw if isinstance(t, str))
    if has_num:
        nodules_with_nums += 1
        if len(sample_with_nums) < 30:
            sample_with_nums.append((k, tw))
print(f"HTWa nodules with any digit in transliteratedWords: {nodules_with_nums}/{len(ht_wa)}")
for k, tw in sample_with_nums:
    print(f"  {k}: {tw}")

# Aegean numeral chars in transliteratedWords?
print("\n===== AEGEAN NUMERAL CHARS IN HTWa =====")
DAMAGE_MARK = "\U0001076b"
aegean_nodules = 0
sample_aegean = []
for k, v in ht_wa.items():
    tw = v.get("transliteratedWords", []) or []
    has_aegean = any(any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE_MARK for c in t) for t in tw if isinstance(t, str))
    if has_aegean:
        aegean_nodules += 1
        if len(sample_aegean) < 20:
            sample_aegean.append((k, tw))
print(f"HTWa nodules with Aegean numeral chars (U+10740..U+1077F): {aegean_nodules}/{len(ht_wa)}")
for k, tw in sample_aegean:
    print(f"  {k}: tw={tw}")

# Check parsedInscription / transcription for ANY numeric content on *301 nodules
print("\n===== *301: ANY NUMERIC CONTENT IN OTHER FIELDS? =====")
import re
num_in_trans = 0
for k, v in star301.items():
    pi = v.get("parsedInscription", "") or ""
    trans = v.get("transcription", "") or ""
    if any(c.isdigit() for c in pi) or any(c.isdigit() for c in trans):
        num_in_trans += 1
        if num_in_trans < 20:
            print(f"  {k}: pi={pi!r}  trans={trans!r}")
print(f"\n*301 nodules with ANY digit anywhere in transcription/parsedInscription: {num_in_trans}/225")

# Are there *301 noduli (not Wa) with quantities?
print("\n===== OTHER *301 OCCURRENCES (NON-HTWa) =====")
non_htwa_301 = {}
for k, v in data.items():
    if k.startswith("HTWa"):
        continue
    tw = v.get("transliteratedWords", []) or []
    if "*301" in tw:
        non_htwa_301[k] = v
print(f"Non-HTWa records containing *301: {len(non_htwa_301)}")
shown = 0
for k, v in non_htwa_301.items():
    print(f"  {k} support={v.get('support')!r} site={v.get('site')!r}")
    print(f"       tw={v.get('transliteratedWords')}")
    shown += 1
    if shown >= 25:
        break
