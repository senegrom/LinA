"""Confirm the Linear A 0x107xx glyphs are Unicode LETTERS (Lo), explaining the
isalpha() short-circuit, and quantify glyph-only tokens in admin/cult."""
import json, sys, unicodedata as ud
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

for cp in (0x10740, 0x10749, 0x10755, 0x1076B, 0x10602, 0x10000, 0x10107, 0x10133):
    c = chr(cp)
    print(f"  U+{cp:05X} {c!r} category={ud.category(c)} isalpha={c.isalpha()}")

# A glyph-only token = no ASCII letters at all, only Linear A / Aegean glyphs.
INSCR = json.loads(Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
                   .read_text(encoding="utf-8"))
import re
def glyph_only(t):
    return bool(t) and not re.search(r"[A-Za-z]", t) and any(ord(c) >= 0x10000 for c in t) \
           and not any(0x10107 <= ord(c) <= 0x10133 for c in t)  # exclude pure Aegean numerals

n_admin_glyph = n_cult_glyph = 0
ADMIN = {"Tablet","Nodule","Roundel","Sealing","Label","Lames (short thin tablet)",
         "3-sided bar","4-sided bar"}
gtypes = set()
for r in INSCR.values():
    if not isinstance(r, dict): continue
    for t in (r.get("transliteratedWords") or []):
        s = str(t).strip()
        if glyph_only(s) and s not in ("𐄁","\U0001076b"):
            gtypes.add(s)
print(f"\nglyph-only TYPES (untransliterated Linear-A/Cretan-hieroglyph clusters): {len(gtypes)}")
