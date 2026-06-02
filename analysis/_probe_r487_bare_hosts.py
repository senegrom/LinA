"""Probe 2: where does BARE *301 live, and is it numeral-adjacent?
Split bare-*301 occurrences by support, by HTWa-vs-other id, numeral adjacency.
Also reconcile with R464's HT Wa *301 block (expected ~225).
"""
import sys, json, re, unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(PATH, encoding="utf-8").read())
TARGET = "*301"

# --- numeral detector (R439/R440-correct: Latin or '*' -> never numeral) ---
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUB = set("₀₁₂₃₄₅₆₇₈₉")
LATIN = re.compile(r"[A-Za-z]")
NUM = re.compile(r"^\d+$")

def is_aeg_num(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c); return True
    except (ValueError, TypeError):
        return False

def is_numeral(s):
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:   # syllabogram/logogram-id, never a numeral
        return False
    if NUM.match(s):
        return True
    if any(is_aeg_num(c) for c in s):
        return True
    if any(c in FRAC for c in s) or "⁄" in s:
        return True
    if s and all(c in SUB for c in s):
        return True
    return False

def clean(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() and str(t).strip() not in SEP]

# bare *301 hosts
bare_by_support = Counter()
bare_by_idpfx = Counter()      # id prefix (HTWa, HT, KH, KN, ...)
bare_numadj = 0
bare_numadj_ids = []
bare_total = 0
htwa_bare = 0
n_records_bare = 0

def id_prefix(tid):
    m = re.match(r"([A-Za-z]+)", tid)
    return m.group(1) if m else "?"

def id_series(tid):
    # HTWa / HT<num> / KH / KN / etc.
    m = re.match(r"(HTWa|HT|KH|KN|ZA|PK|IO|PE|TY|AP|SY|TL|KO)", tid)
    return m.group(1) if m else id_prefix(tid)

for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    toks = clean(rec)
    if TARGET not in toks:
        # may still have bare *301 if cleaning dropped it? no -- *301 survives clean
        if not any(t == TARGET for t in toks):
            # check raw too
            pass
    # iterate with index for numeral adjacency
    raw_toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    has_bare = False
    for i, t in enumerate(raw_toks):
        if t != TARGET:
            continue
        has_bare = True
        bare_total += 1
        bare_by_support[(rec.get("support") or "?").strip()] += 1
        ser = id_series(tid)
        bare_by_idpfx[ser] += 1
        if ser == "HTWa":
            htwa_bare += 1
        # next non-sep token
        j = i + 1
        while j < len(raw_toks) and (not raw_toks[j] or raw_toks[j] in SEP):
            j += 1
        nxt = raw_toks[j] if j < len(raw_toks) else ""
        if is_numeral(nxt):
            bare_numadj += 1
            bare_numadj_ids.append((tid, nxt))
    if has_bare:
        n_records_bare += 1

print(f"BARE *301 total occurrences: {bare_total}")
print(f"  distinct records with bare *301: {n_records_bare}")
print(f"  on HTWa nodules: {htwa_bare}")
print()
print("=== bare *301 by support ===")
for s, c in bare_by_support.most_common():
    print(f"  {c:4d}  {s}")
print()
print("=== bare *301 by id-series ===")
for s, c in bare_by_idpfx.most_common():
    print(f"  {c:4d}  {s}")
print()
print(f"=== bare *301 IMMEDIATELY followed by a NUMERAL: {bare_numadj} ===")
for tid, nxt in bare_numadj_ids:
    print(f"  {tid:18s} -> {nxt!r}")
