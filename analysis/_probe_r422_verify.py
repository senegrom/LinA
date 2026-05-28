"""Probe: verify VIR and HIDE big entries are genuine quantities; check run extents."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(CORPUS, encoding='utf-8') as f:
    d = json.load(f)

for tid in ['HT105', 'HT102', 'HT92', 'HT15', 'MA6a', 'MA6b', 'KH25', 'HT11a', 'HT94a', 'HT94b']:
    if tid in d:
        print(f"\n=== {tid} (support={d[tid].get('support')}) ===")
        print("  ", d[tid].get('transliteratedWords'))
