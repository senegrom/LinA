"""R495 probe 4: design the token classifier (WORD vs NUMERAL vs FRACTION vs
LOGOGRAM vs MARKER) honouring the R464 pitfall: subscript digits (PA3/RA2) and
*NNN sign-ids are NOT numerals; only pure ASCII-digit tokens are numerals."""
import io
import json
import sys
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

c = Counter()
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        c[str(t)] += 1

puredig = [k for k in c if k.strip() and all(ch in "0123456789" for ch in k.strip())]
print("pure-ASCII-digit token TYPES (NUMERALS):", len(puredig))
print("   sample:", sorted(puredig, key=lambda x: int(x))[:25])

sub = [k for k in c if any(ch in "₀₁₂₃₄₅₆₇₈₉" for ch in k)]
print("subscript-bearing TYPES (WORDS, e.g. PA3/RA2 -- NOT numerals):", len(sub))
print("   sample:", sub[:20])

frac = [k for k in c if any(ch in k for ch in "⁄¹²³≈") or "/" in k]
print("fraction/approx TYPES:", len(frac))
print("   sample:", frac[:20])

star = [k for k in c if k.strip().startswith("*")]
print("*-prefixed (sign-id) TYPES:", len(star))
print("   sample:", star[:15])

weird = [k for k in c if "mina" in k.lower() or "double" in k.lower()]
print("weight-word tokens (mina etc):", weird)

# marker tokens
markers = [k for k in c if k in ("\n", "\U00010101", "\U0001076b", "—", "≈", "|", "None")
           or "\U0001076b" in k]
print("MARKER-ish token types present:", [repr(m) for m in markers][:20])

# Logogram heuristic: ALL-CAPS latin token (GRA, OLE, VIN, CYP, FIC, VIR, TELA,
# VAS, OLIV, AROM...) possibly with +X / +[?] modifiers, no lowercase, not a name.
# Names/lexemes use Title-case syllable groups joined by '-' (KU-RO, A-DU) and may
# carry subscripts. We'll classify in the main script; here just eyeball.
import re
allcap = [k for k in c if re.fullmatch(r"[A-Z][A-Z0-9]*([+\[\]?'A-Z0-9-]*)?", k) and "-" not in k]
print("\nALL-CAPS no-dash tokens (LOGOGRAM candidates), top 30 by freq:")
for k, n in sorted(((k, c[k]) for k in allcap), key=lambda x: -x[1])[:30]:
    print(f"   {n:>4}  {k!r}")
