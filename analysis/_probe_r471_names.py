"""R471 probe 2: sanity-check name detection + guard against pitfalls.
Verify: (a) subscript-digit syllabograms NOT flagged as numerals,
        (b) *NNN-id tokens handled, (c) which tokens my PN filter accepts/rejects
        on real HT tablets. Throwaway."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

SUB_TO_PLAIN = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm_sub(t): return "".join(SUB_TO_PLAIN.get(c, c) for c in t)

DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

def is_numeral(s):
    s = (s or "").strip()
    if not s: return False
    if NUM_RE.match(s): return True
    # Aegean numbers block (NOT separators at 0x10100-0x1013F)
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s): return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s): return True
    if "⁄" in s: return True
    if s.startswith("≈"): return True
    # a token made purely of fraction chars (superscript/subscript/vulgar)
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s): return True
    return False

# Collect ALL distinct tokens on HT tablets, classify, to eyeball the syllabary
toks = collections.Counter()
for rid, rec in raw.items():
    if not isinstance(rec, dict): continue
    if (rec.get("site") or "").strip() != "Haghia Triada": continue
    if (rec.get("support") or "").strip() != "Tablet": continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\n", "𐄁", DAMAGE): continue
        toks[norm_sub(s)] += 1

# verify subscript-digit syllabograms are NOT numerals
print("PITFALL CHECK: subscript-digit syllabograms (RA2, PA3, etc.) classified:")
for t in ["RA2", "RA3", "PA3", "QE-RA2-U", "KU-PA3-NU", "SI-TU-RA2-RE", "PA3-NI-NA"]:
    print(f"  {t:16s} is_numeral={is_numeral(t)} (norm_sub of original)")
print("\nPITFALL CHECK: *NNN id tokens:")
for t in ["*301", "*306", "*306-TU", "*306-TI-KA-A-RE", "*321", "*47"]:
    print(f"  {t:18s} is_numeral={is_numeral(t)}")
print("\nPITFALL CHECK: actual numerals:")
for t in ["197", "70", "5", "³⁄₄", "¹⁄₂", "20"]:
    # note: need original superscript/subscript forms - test raw
    print(f"  {t!r:10s} is_numeral={is_numeral(t)}")

# AB syllabary check: what 'units' appear in hyphenated multi-sign tokens that
# are NOT commodities/numerals? Build the actual unit inventory.
print("\n\nHYPHEN-UNIT inventory (units appearing in multi-sign non-numeral tokens):")
unit_ct = collections.Counter()
multi_tokens = []
for t, n in toks.items():
    if is_numeral(t): continue
    if "+" in t: continue  # ligature-with-logogram
    units = t.split("-")
    if len(units) >= 2:
        multi_tokens.append((t, n))
        for u in units:
            unit_ct[u] += 1
print("  units (top 60):")
for u, n in unit_ct.most_common(60):
    print(f"    {u:8s} {n}")

# tokens with a leading *NNN unit (e.g. *306-TU): are these names?
print("\n\nMULTI-SIGN tokens containing a *NNN unit:")
for t, n in sorted(multi_tokens, key=lambda x:-x[1]):
    if any(u.startswith("*") for u in t.split("-")):
        print(f"  {t:24s} x{n}")
