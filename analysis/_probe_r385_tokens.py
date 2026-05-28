"""Probe tokens & normalization for R385."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

# Look for JA-DI-KI-TE variants
target_tokens = [
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "DI-KI-TE",
    "RU-KI-TO", "U-MI-NA-SI", "I-DA",
    "JA-SA-SA-RA-ME", "SA-SA-RA-ME", "SA-RA-ME", "A-SA-SA-RA-ME",
    "I-PI-NA-MA", "A-TA-I-*301-WA-JA",
    "SI-RU-TE", "MI-NU-TE", "KA-NA-KO", "PA-TA-NE", "MA-RU",
    "KU-PA3-NU", "KI-RE-TA-NA", "KI-RE-TA2",
    "I-DA-MA-TE", "PA-RO-SU", "I-DU-NE-SI",
]
# normalize -> use unicode subscripts in actual corpus
def normalize_target(t):
    return t.replace("PA3", "PA₃").replace("RA2", "RA₂").replace("TA2", "TA₂")

normed = [normalize_target(t) for t in target_tokens]
print("Normalized target tokens:")
for t,n in zip(target_tokens, normed):
    if t != n:
        print(f"  {t} -> {n}")

# Check which appear in corpus
counts = {n: 0 for n in normed}
total_tokens = 0
sample_attest = {n: [] for n in normed}
for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        s = str(t).strip()
        if not s:
            continue
        total_tokens += 1
        if s in counts:
            counts[s] += 1
            if len(sample_attest[s]) < 3:
                sample_attest[s].append(tid)

print(f"\nTotal tokens scanned: {total_tokens}")
print("\nAttestation counts (normalized to corpus form):")
for orig, nrm in zip(target_tokens, normed):
    c = counts[nrm]
    sa = sample_attest[nrm]
    print(f"  {orig:30s} ({nrm:30s}): {c} attestations  sample={sa}")
