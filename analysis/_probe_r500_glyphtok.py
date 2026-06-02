"""R500: identify the residual glyph token '𐝕𐝉𐝫' and where it occurs, and
check the 2 register-neutral candidates KU-PA / JA-SA in context."""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

INSCR = json.loads(Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
                   .read_text(encoding="utf-8"))

for c in "𐝕𐝉𐝫":
    print(f"  {c!r} U+{ord(c):05X}")
print("  -> Linear A 'fraction/ligature' block (0x1075x) = numeric/metrical glyphs\n")

# Find inscriptions where transliteratedWords contains this exact token, and
# show the KU-PA / JA-SA neutral candidates in their inscription context.
def show(rid):
    r = INSCR.get(rid)
    if not r:
        print(f"  [{rid}] not found"); return
    print(f"  [{rid}] site={r.get('site')} support={r.get('support')}")
    print(f"      tlw={r.get('transliteratedWords')}")

print("KU-PA occurrences:")
for rid, r in INSCR.items():
    if isinstance(r, dict) and "KU-PA" in (r.get("transliteratedWords") or []):
        show(rid)
print("\nJA-SA occurrences:")
for rid, r in INSCR.items():
    if isinstance(r, dict) and "JA-SA" in (r.get("transliteratedWords") or []):
        show(rid)
print("\n'𐝕𐝉𐝫' occurrences:")
for rid, r in INSCR.items():
    if isinstance(r, dict) and "𐝕𐝉𐝫" in (r.get("transliteratedWords") or []):
        show(rid)
