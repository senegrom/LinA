"""R424 probe: verify corpus attestation of the contested TIER-1 anchors.

R421 claims RU-KI-TO is "entirely absent from this edition" and that
JA-DI-KI-TE / DI-KI-TE appear only inside longer libation strings. R349
earlier noted RU-KI-TO absent from lineara.xyz but present in broader
GORILA. This probe checks the actual lineara.xyz corpus the analysis
scripts load, to fold the R421 downgrade HONESTLY (and not over- or
under-state it).
"""
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

raw = json.loads(DATA.read_text(encoding="utf-8"))
recs = list(raw.values()) if isinstance(raw, dict) else list(raw)
print(f"records loaded: {len(recs)}")
sample = recs[0]
print("record type:", type(sample).__name__)
print("record keys:", list(sample.keys()) if isinstance(sample, dict) else sample)

# Collect every token string across plausible token fields.
def tokens_of(rec):
    out = []
    for key in ("transliteratedWords", "words", "tokens", "transliteration"):
        v = rec.get(key)
        if isinstance(v, list):
            for w in v:
                if isinstance(w, str):
                    out.append(w)
                elif isinstance(w, dict):
                    for kk in ("text", "word", "value", "transliterated"):
                        if isinstance(w.get(kk), str):
                            out.append(w[kk]); break
        elif isinstance(v, str):
            out.extend(v.split())
    return out

# Build inscription-id -> joined token text, and a global token multiset.
all_text = []
id_field = None
for cand in ("id", "name", "inscriptionId", "siteId", "displayName"):
    if cand in sample:
        id_field = cand; break
print("id field:", id_field)

from collections import Counter
tokctr = Counter()
hits = {}
TARGETS = ["RU-KI-TO", "RU-KI", "JA-DI-KI-TE", "DI-KI-TE", "A-DI-KI-TE",
           "JA-DI-KI-TU", "I-DA", "I-DA-MA-TE", "KU-NI-SU", "PA-I-TO",
           "SE-TO-I-JA", "SU-KI-RI-TA", "DA-WA", "*307"]
for rec in recs:
    rid = str(rec.get(id_field, "?"))
    toks = tokens_of(rec)
    joined = " | ".join(toks)
    for t in toks:
        tokctr[t] += 1
    for tgt in TARGETS:
        # exact token match
        if tgt in toks:
            hits.setdefault(tgt, {"exact": [], "substring": []})["exact"].append(rid)
        # substring within any token (catches compounds)
        elif any(tgt in tk for tk in toks):
            hits.setdefault(tgt, {"exact": [], "substring": []})["substring"].append(rid)

print("\n=== ANCHOR ATTESTATION IN lineara.xyz/inscriptions.json ===")
for tgt in TARGETS:
    h = hits.get(tgt, {"exact": [], "substring": []})
    ex, sub = h["exact"], h["substring"]
    print(f"\n{tgt}:")
    print(f"   EXACT token attestations: {len(ex)}  {ex[:8]}")
    print(f"   substring-in-compound:    {len(sub)}  {sub[:8]}")

# Also show the compound forms containing DI-KI-TE / *307 for context
print("\n=== compound forms containing 'DI-KI-TE' ===")
comp = sorted({tk for tk in tokctr if "DI-KI-TE" in tk})
for c in comp:
    print(f"   {c}   x{tokctr[c]}")
print("\n=== tokens containing 'RU-KI' ===")
for c in sorted({tk for tk in tokctr if "RU-KI" in tk}):
    print(f"   {c}   x{tokctr[c]}")
print("\n=== tokens containing 'I-DA' ===")
for c in sorted({tk for tk in tokctr if "I-DA" in tk}):
    print(f"   {c}   x{tokctr[c]}")
