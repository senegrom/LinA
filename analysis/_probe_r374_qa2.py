"""Probe R374 - check what QA2, NI, DI, RE, E look like in context."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))


def find_samples(target, max_samples=15):
    samples = []
    for tid, rec in d.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        for i, w in enumerate(tw):
            s = str(w).strip()
            if s.split("+")[0] == target or s == target:
                # Build short window
                left = tw[i-2:i] if i >= 2 else tw[:i]
                right = tw[i+1:i+3]
                context = " | ".join(["..."] + [str(x).strip() for x in left] + [f"[{target}]"] + [str(x).strip() for x in right] + ["..."])
                samples.append((tid, context))
                if len(samples) >= max_samples:
                    return samples
    return samples


for tgt in ["QA2", "NI", "DI", "RE", "E", "*304", "OLE", "KI-RO"]:
    print(f"=== {tgt} ===")
    for tid, ctx in find_samples(tgt, 5):
        print(f"  {tid}: {ctx}")
    print()
