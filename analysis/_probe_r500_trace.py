"""Import the R500 module's functions and trace why the glyph type survives."""
import importlib.util, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location(
    "r500", "E:/OneDrive/Coding/LinA/analysis/r500_cross_register_lexical.py")
# We can't exec the whole module (it writes output); instead re-define the two
# functions by reading constants. Simpler: replicate via exec of just the defs.
# Easiest: import json data and copy is_numeral logic by execing the file up to
# the report. Instead, just call into a fresh subprocess-free copy:

import json, re
INSCR = json.loads(Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
                   .read_text(encoding="utf-8"))

SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
SUP = set("⁰¹²³⁴⁵⁶⁷⁸⁹")
VULGAR_FRAC = set("⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·", "𐄂", "|", ":"}
def normsub(t): return "".join(SUB.get(c, c) for c in (t or ""))

def is_numeral(tok):
    if not isinstance(tok, str): return False
    t = tok.strip()
    if not t: return False
    if t in SEP_CHARS: return False
    if all(ord(c) in (0x10100,0x10101,0x10102) for c in t): return False
    if "mina" in t.lower(): return True
    if t in ("≈","."): return True
    if t.startswith("≈"): return True
    if "*" in t: return False
    if t.isdecimal(): return True
    if re.fullmatch(r"\.\d+", t): return True
    if re.fullmatch(r"\d+[/⁄]\d+", t): return True
    if any(ch.isalpha() for ch in t): return False
    if "⁄" in t and all((c in SUP or c in SUB or c=="⁄") for c in t): return True
    if any(c in VULGAR_FRAC for c in t): return True
    core = t.replace(",","").replace(" ","")
    if core and all(0x10107 <= ord(c) <= 0x10133 for c in core): return True
    if core and all(0x10740 <= ord(c) <= 0x1076F for c in core): return True
    return False

def content_types(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS: continue
        if is_numeral(s): continue
        n = normsub(s)
        if is_numeral(n): continue
        out.append(n)
    return out

# Which tokens normalise to a 3-glyph Linear-A type that survives?
survivors = {}
for rid, rec in INSCR.items():
    if not isinstance(rec, dict): continue
    for t in content_types(rec):
        if any(0x10740 <= ord(c) <= 0x1077f for c in t):
            survivors.setdefault(t, []).append(rid)
print("Surviving Linear-A glyph TYPES after content_types:")
for t, ids in survivors.items():
    print(f"  type={t!r} cps={[hex(ord(c)) for c in t]} ids={ids[:6]} is_numeral={is_numeral(t)}")
