"""R468 probe 3: harvest the EQUATION SYSTEM.

For each admin tablet, find KU-RO sections.  A section = entries (numeric lines)
preceding a KU-RO line.  Each line's quantity = integer-part (sum of Aegean
numeral codepoints) + a bag of fraction GLYPHS (each an unknown).

We want sections where:
  - KU-RO has a value (int + maybe fraction glyph), AND
  - at least one entry OR the KU-RO carries a fraction glyph.

Equation:  sum(entry_int) + sum(entry_fracglyphs) == kuro_int + kuro_fracglyphs
  => sum(entry_fracglyphs) - kuro_fracglyphs == kuro_int - sum(entry_int)
Left side is a linear combination of UNKNOWN fraction values with integer coeffs;
right side is a known integer (the integer residual R).

This probe just PRINTS such sections so we can eyeball the structure, the glyph
multiset per side, and the integer residual, BEFORE building the solver.

Parsing reuses the proven R459 approach but works on the `words` field so the
fraction-sign IDENTITY (codepoint) is preserved as the unknown's name.
"""
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

DAMAGE = "\U0001076b"
NEWLINE = "\n"
DIVIDERS = {"\U00010101", "\U00010100", "𐄁", "—", "–", "|", ":", "·", "?", ""}

AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
# Fraction-sign codepoints region (Linear A fraction/measure block 10740..1075F+).
def is_frac_cp(cp):
    return 0x10740 <= cp <= 0x1075F

KURO = "KU-RO"; POTOKURO = "PO-TO-KU-RO"; KIRO = "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}
ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")

def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def normalize_glyph(w):
    """Strip the U+1076B damage marker; return the bare glyph string."""
    return w.replace(DAMAGE, "")

def classify_word_token(w):
    """Return ('int', value) | ('frac', glyph_codepoints_tuple) | ('other', None).
    A token may mix numeral + fraction codepoints (rare); handle by splitting.
    """
    if not isinstance(w, str):
        return ("other", None)
    bare = normalize_glyph(w)
    if bare == "":
        return ("other", None)
    int_val = 0
    frac_cps = []
    other = False
    for ch in bare:
        cp = ord(ch)
        if cp in AEGEAN_NUM:
            int_val += AEGEAN_NUM[cp]
        elif is_frac_cp(cp):
            frac_cps.append(ch)
        else:
            other = True
    if frac_cps and int_val == 0 and not other:
        return ("frac", tuple(frac_cps))
    if int_val and not frac_cps and not other:
        return ("int", int_val)
    if frac_cps or int_val:
        # mixed token: numeral + fraction in one word-token
        return ("mixed", (int_val, tuple(frac_cps)))
    return ("other", None)

def split_lines_parallel(words, tw):
    """Split into lines using the transliteratedWords newlines (token-parallel)."""
    lines = []
    cur = []
    for w, t in zip(words, tw):
        if t == NEWLINE:
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append((w, t))
    if cur:
        lines.append(cur)
    return lines

def parse_line_quantity(line):
    """line = list of (word, translit). Return (int_part, Counter(frac_glyph), head_translit)."""
    int_part = 0
    fracs = Counter()
    for w, t in line:
        kind, payload = classify_word_token(w)
        if kind == "int":
            int_part += payload
        elif kind == "frac":
            fracs[payload] += 1
        elif kind == "mixed":
            iv, fcs = payload
            int_part += iv
            if fcs:
                fracs[fcs] += 1
    head = line[0][1] if line else None
    return int_part, fracs, head

def line_has_damage(line):
    return any(isinstance(w, str) and DAMAGE in w for w, t in line)

# Harvest equations
n_sections = 0
n_with_frac = 0
examples = []
for tid, rec in raw.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec):
        continue
    words = rec.get("words") or []
    tw = rec.get("transliteratedWords") or []
    if len(words) != len(tw) or KURO not in tw:
        continue
    lines = split_lines_parallel(words, tw)
    prev = -1
    for bi, line in enumerate(lines):
        head = line[0][1] if line else None
        if head in TOTAL_WORDS or any(t == "—" for w, t in line):
            if head == KURO:
                block = lines[prev+1:bi]
                kint, kfracs, _ = parse_line_quantity(line[1:])
                ents = []
                ent_frac_total = Counter()
                ent_int_total = 0
                dmg = False
                for el in block:
                    eint, efr, ehead = parse_line_quantity(el)
                    if eint or efr:
                        ents.append((ehead, eint, efr))
                        ent_int_total += eint
                        ent_frac_total += efr
                    if line_has_damage(el):
                        dmg = True
                has_any_frac = bool(kfracs) or bool(ent_frac_total)
                if ents and bi > 0:
                    n_sections += 1
                    if has_any_frac:
                        n_with_frac += 1
                        examples.append({
                            "tablet": tid, "site": rec.get("site"),
                            "kint": kint, "kfracs": kfracs,
                            "ent_int": ent_int_total, "ent_fracs": ent_frac_total,
                            "n_ent": len(ents), "dmg": dmg or line_has_damage(line),
                            "ents": ents,
                        })
            prev = bi

print("KU-RO sections (admin, with entries):", n_sections)
print("...of which carry >=1 fraction glyph (entries or KU-RO):", n_with_frac)
print()
def fmt_fc(fc):
    return "{" + ", ".join(f"{''.join(g)}x{c}" for g, c in fc.items()) + "}" if fc else "{}"

print("=" * 76)
print("FRACTION-BEARING KU-RO SECTIONS (the raw equations)")
print("=" * 76)
for e in examples:
    # equation: ent_int + sum(ent_fracs) == kint + sum(kfracs)
    # integer residual R = kint - ent_int ; frac side: ent_fracs - kfracs
    R = e["kint"] - e["ent_int"]
    net = Counter(e["ent_fracs"])
    net.subtract(e["kfracs"])
    net = Counter({g: c for g, c in net.items() if c != 0})
    print(f"{e['tablet']:<10} site={e['site'][:14]:<14} dmg={e['dmg']!s:<5} "
          f"ent_int={e['ent_int']:<5} ent_frac={fmt_fc(e['ent_fracs'])}  "
          f"KU-RO={e['kint']}{('+'+fmt_fc(e['kfracs'])) if e['kfracs'] else ''}")
    print(f"           => sum(unknown_frac * coeff) = R={R}  ; net glyph coeffs = "
          + ("{" + ", ".join(f"{''.join(g)}:{c:+d}" for g, c in net.items()) + "}" if net else "{}"))
