"""R468 probe: understand how LinA fraction SIGNS are encoded.

Key question: does inscriptions.json preserve the IDENTITY of each LinA fraction
glyph (so we can treat 'sign X' as one unknown), or only the editor's decimal
value-guess?  We need a STABLE TOKEN per fraction sign to set up unknowns.

We look at several fields per record, and at the raw 'word' / 'transliteration'
fields (not just transliteratedWords) to see if the Aegean fraction codepoints
(U+10180..U+1018F region, the actual Linear A/B fraction signs) appear anywhere.
"""
import json, sys
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

# 1. What are ALL the fields on a record?
sample = next(iter(raw.values()))
print("=== RECORD FIELDS ===")
for k in sample.keys():
    print("  ", k, "->", type(sample[k]).__name__)
print()

# 2. Find a KU-RO tablet with fractions and dump EVERY field, raw.
print("=== FULL DUMP: first few HT KU-RO tablets carrying fraction tokens ===")
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
def has_frac(tw):
    return any(isinstance(t, str) and any(ch in FRAC_CHARS for ch in t) for t in (tw or []))

shown = 0
for k, v in raw.items():
    tw = v.get("transliteratedWords") or []
    if "KU-RO" in tw and has_frac(tw) and str(k).upper().startswith("HT"):
        print("-" * 70)
        print("ID:", k)
        for fld in v.keys():
            val = v[fld]
            if isinstance(val, list):
                # show as repr list (so we see exact tokens incl codepoints)
                print(f"  [{fld}] (list, {len(val)} items):")
                print("     ", val)
            else:
                print(f"  [{fld}]: {val!r}")
        shown += 1
        if shown >= 3:
            break
print()

# 3. Scan the WHOLE corpus for Aegean-fraction-region codepoints anywhere in any
#    string field -- to see if the true glyph identity is preserved somewhere.
print("=== AEGEAN FRACTION-REGION CODEPOINTS (U+10180..U+101FF) anywhere ===")
aegean_frac = Counter()
def walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for x in obj:
            yield from walk_strings(x)
    elif isinstance(obj, dict):
        for x in obj.values():
            yield from walk_strings(x)

for k, v in raw.items():
    for s in walk_strings(v):
        for ch in s:
            cp = ord(ch)
            if 0x10180 <= cp <= 0x101FF:
                aegean_frac[ch] += 1
if aegean_frac:
    for ch, c in aegean_frac.most_common():
        print(f"   U+{ord(ch):05X}  x{c}")
else:
    print("   (none found -- fraction glyph identity is NOT preserved as Aegean codepoints)")
print()

# 4. Which fields might carry the raw transliteration with letter-names (J/E/F..)?
print("=== Searching string fields for standalone fraction-letter tokens (J,E,F,K,L,etc.) ===")
# In Linear A scholarship the fraction signs are conventionally named with letters.
# Check if any field uses them. Look at non-transliteratedWords text fields.
letter_frac_fields = Counter()
for k, v in raw.items():
    for fld, val in v.items():
        if fld == "transliteratedWords":
            continue
        if isinstance(val, str):
            # crude: a lone uppercase letter J/E/F/K/L/X/W token? unlikely but check
            pass
# Instead, just print the distinct VALUES of any 'word'/'transliteration'-type field
text_fields = [f for f in sample.keys() if isinstance(sample.get(f), str)]
print("   string fields present:", text_fields)
