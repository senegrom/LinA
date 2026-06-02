"""Probe ARMZg1 and the *301+*311 ligature context to frame it honestly."""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
raw = json.loads(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8").read())
for tid in ("ARMZg1", "KHWc2046", "DRAZg1"):
    rec = raw.get(tid)
    if not rec:
        print(f"{tid}: NOT FOUND"); continue
    print(f"=== {tid} ===")
    for k in ("site","support","context","findspot","scribe","transliteratedWords","words","translatedWords"):
        print(f"  {k}: {rec.get(k)}")
    print()
