"""Quick probe of the LinA inscriptions data structure and counts for QA2, DI, E, PA."""
import json
import collections
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

data_path = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(data_path, "r", encoding="utf-8") as f:
    inscr = json.load(f)
print(f"Total inscriptions: {len(inscr)}")
sample_key = next(iter(inscr))
print(f"Sample key: {sample_key}")
sample_rec = inscr[sample_key]
print("Sample record keys:", list(sample_rec.keys()) if isinstance(sample_rec, dict) else type(sample_rec))
if isinstance(sample_rec, dict):
    for k, v in sample_rec.items():
        print(f"  {k}: {repr(v)[:80]}")

# Count QA2, DI, E, PA in various roles
targets = ["QA2", "QA₂", "DI", "E", "PA", "PA3", "PA₃"]
standalone_count = collections.Counter()
syllabogram_count = collections.Counter()
total_anywhere = collections.Counter()

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        s = str(t).strip()
        if not s:
            continue
        base = s.split("+")[0]
        # Standalone
        if base in targets:
            standalone_count[base] += 1
        # Syllabogram (sub-component)
        subs = base.split("-")
        for tgt in targets:
            if tgt in subs and base != tgt:
                syllabogram_count[tgt] += 1
                break
        # Anywhere
        for tgt in targets:
            if tgt in subs:
                total_anywhere[tgt] += 1
                break

print()
print("Standalone counts (token base equals target):")
for t in targets:
    print(f"  {t}: {standalone_count[t]}")
print()
print("Syllabogram counts (target inside hyphen-token):")
for t in targets:
    print(f"  {t}: {syllabogram_count[t]}")
print()
print("Total anywhere (anywhere as subcomponent):")
for t in targets:
    print(f"  {t}: {total_anywhere[t]}")
