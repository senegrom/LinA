import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
import unicodedata
for ch in ["𐄁","𐄂","𐝫","𐝈","𐝉","𐄀"]:
    print(repr(ch), hex(ord(ch)), unicodedata.name(ch, "?"))
print()
# Aegean numbers block 10740-1077F ; check word separator
print("𐄁 in 0x10100-0x1013F?", 0x10100 <= ord("𐄁") <= 0x1013F)
print("𐄁 in 0x10740-0x1077F?", 0x10740 <= ord("𐄁") <= 0x1077F)
# the fraction-looking glyphs 𐝫 𐝈 𐝉
for ch in ["𐝫","𐝈","𐝉"]:
    print(repr(ch), hex(ord(ch)), "in metrical block 0x10760-0x1077F?", 0x10760<=ord(ch)<=0x1077F)
