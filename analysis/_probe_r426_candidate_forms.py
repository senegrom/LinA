"""R426 probe: survey candidate LA forms for Kom el-Hetan Cretan toponyms.

Look at what place-name-ish tokens actually exist in lineara.xyz so the
main cross-reference script targets the right strings. We check exact tokens
and substring presence for the syllabic skeletons of each toponym.
"""
import json
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
raw = json.loads(DATA.read_text(encoding="utf-8"))
recs = list(raw.values()) if isinstance(raw, dict) else list(raw)


def tokens_of(rec):
    out = []
    v = rec.get("transliteratedWords")
    if isinstance(v, list):
        for w in v:
            if isinstance(w, str):
                out.append(w)
    return out


tokctr = Counter()
for rec in recs:
    for t in tokens_of(rec):
        tokctr[t] += 1

# Skeletons to look for (substring search across all tokens)
skeletons = [
    "PA-I-TO", "PA-I",            # Phaistos
    "KU-NI-SU", "KO-NO-SO", "KO-NO",  # Knossos tangle
    "U-MI-NA", "A-MI-NI", "MI-NA",    # Amnisos
    "KU-DO-NI", "KU-DO", "KU-TU",     # Kydonia
    "RU-KI-TO", "RU-KI",              # Lyktos
]
print("=== SUBSTRING SURVEY (tokens containing each skeleton) ===")
for sk in skeletons:
    matches = sorted({tk for tk in tokctr if sk in tk})
    total = sum(tokctr[m] for m in matches)
    print(f"\n[{sk}]  ({len(matches)} distinct token-forms, {total} total occurrences)")
    for m in matches[:30]:
        flag = "  <-- EXACT" if m == sk else ""
        print(f"    {m!r}  x{tokctr[m]}{flag}")

# Also dump all tokens that begin with KU / KO / PA / RU / A-MI / U-MI to spot variants
print("\n=== tokens starting KU-DO / KU-TU / KU-NI / KO-NO ===")
for pref in ("KU-DO", "KU-TU", "KU-NI", "KO-NO"):
    ms = sorted({tk for tk in tokctr if tk.startswith(pref)})
    print(f"  {pref}: {ms}")
