"""R506 PROBE 2 -- comparison anchors for the A-DU operator-vs-toponym test and
the SA-RA2 disbursement/total tests.

(a) TOPONYM baseline: distribution/slot of secure toponyms PA-I-TO, KU-NI-SU,
    SE-TO-I-JA, SU-KI-RI-TA -- multi-site? productive (X-base derivatives)?
    doc-slot?  This calibrates what a TOPONYM looks like vs an OPERATOR.
(b) A-DU vs KU-RO ordering: on docs with both, does A-DU precede the entries
    and KU-RO?  Does A-DU ever TAKE a total (numeral immediately right)?
(c) SA-RA2 vs KU-RO ordering & arithmetic: when a doc has both, does SA-RA2
    come BEFORE or AFTER KU-RO?  If a disbursement total, does SA-RA2's value
    relate to following entries; if it follows KU-RO it is NOT the entries'
    subtotal.  Also: does SA-RA2 ever appear with NO commodity and NO numeral
    (pure header) vs always introduce a quantified commodity?

Read-only.  Stdlib.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)

NL = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d", "\U0001076e"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", DAMAGE} | DIVIDERS
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUP_TO_PLAIN = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
                "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
VULGAR = {"½": Fraction(1, 2), "⅓": Fraction(1, 3), "⅔": Fraction(2, 3),
          "¼": Fraction(1, 4), "¾": Fraction(3, 4), "⅕": Fraction(1, 5),
          "⅖": Fraction(2, 5), "⅗": Fraction(3, 5), "⅘": Fraction(4, 5),
          "⅙": Fraction(1, 6), "⅚": Fraction(5, 6), "⅛": Fraction(1, 8),
          "⅜": Fraction(3, 8), "⅝": Fraction(5, 8), "⅞": Fraction(7, 8)}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s):
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def numeric_value(s):
    """Countable value as a Fraction; None if unreadable.  R464 guard: '*' ->
    logogram, not a quantity; subscript-2 in SA-RA2 never reaches here."""
    raw = (s or "").strip()
    if "*" in raw:
        return None
    total = Fraction(0)
    found = False
    m = re.match(r"^(\d+)", raw)
    if m:
        total += Fraction(int(m.group(1)))
        found = True
    for g, val in VULGAR.items():
        if g in raw:
            total += val
            found = True
    for fm in re.finditer(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)⁄([₀₁₂₃₄₅₆₇₈₉]+)", raw):
        num = int("".join(SUP_TO_PLAIN.get(c, "") for c in fm.group(1)))
        den = int(norm_sub(fm.group(2)))
        if den:
            total += Fraction(num, den)
            found = True
    return total if found else None


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NL:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content_lines(tw):
    out = []
    for ln in split_lines(tw):
        c = [t for t in ln if str(t).strip() not in SEP and str(t).strip() != ""]
        if c:
            out.append(c)
    return out


def has(tok_norm, tw):
    return tok_norm in [norm_sub(str(t).strip()) for t in tw]


# ---- (a) TOPONYM baseline ----
print("=" * 70)
print("(a) TOPONYM BASELINE: secure place-names, slot + multi-site + productivity")
print("=" * 70)
TOPONYMS = ["PA-I-TO", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA", "PA-I-TO-NA"]
for top in TOPONYMS:
    docs = []
    slots = collections.Counter()
    sites = collections.Counter()
    rights = collections.Counter()
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        if not has(top, tw):
            continue
        cls = content_lines(tw)
        n = len(cls)
        for li, cl in enumerate(cls):
            ncl = [norm_sub(str(t).strip()) for t in cl]
            for ci, nt in enumerate(ncl):
                if nt != top:
                    continue
                slot = ("STAND" if n <= 1 else "INIT" if li == 0 else
                        "FINAL" if li == n - 1 else "MED")
                slots[slot] += 1
                sites[(v.get("site") or "?").strip()[:4]] += 1
                rights[str(cl[ci + 1]) if ci + 1 < len(cl) else "$"] += 1
                docs.append(tid)
    print(f"   {top:14s} Nocc={len(docs):2d} docs={len(set(docs)):2d} "
          f"sites={dict(sites)} slot={dict(slots)}")
    print(f"        rights={dict(rights.most_common(6))}")
print()

# productive bases: count derivative TYPES for each toponym base and for A-DU
print("   PRODUCTIVITY (distinct multi-unit derivative TYPES sharing a base):")
all_types = collections.Counter()
for v in DATA.values():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        s = norm_sub(str(t).strip())
        if s:
            all_types[s] += 1
for base in ["A-DU", "PA-I-TO", "KU-NI-SU", "DA-RE", "SA-RA2", "KU-RO", "KI-RO"]:
    derivs = sorted(t for t in all_types
                    if t.startswith(base + "-") and t != base)
    print(f"      {base:10s}: {len(derivs)} derivative type(s): {derivs}")
print()


# ---- (b) A-DU operator tests ----
print("=" * 70)
print("(b) A-DU OPERATOR-READING tests")
print("=" * 70)
adu_docs = [tid for tid, v in DATA.items()
            if isinstance(v, dict) and has("A-DU", v.get("transliteratedWords") or [])]
print(f"   A-DU docs (N={len(adu_docs)}): {adu_docs}")
# Does A-DU ever take a numeral as a TOTAL (numeral immediately right)?
adu_num_right = 0
adu_with_kuro = []
for tid in adu_docs:
    tw = DATA[tid].get("transliteratedWords") or []
    cls = content_lines(tw)
    if has("KU-RO", tw):
        adu_with_kuro.append(tid)
    for cl in cls:
        ncl = [norm_sub(str(t).strip()) for t in cl]
        for ci, nt in enumerate(ncl):
            if nt == "A-DU" and ci + 1 < len(cl) and is_numeral(str(cl[ci + 1])):
                adu_num_right += 1
print(f"   A-DU with numeral IMMEDIATELY right (total-taking) : {adu_num_right}/10")
print(f"   A-DU docs also carrying KU-RO                      : {adu_with_kuro}")
# A-DU position relative to KU-RO and to entries
print("   A-DU+KU-RO docs -- line order (does A-DU OPEN, KU-RO CLOSE?):")
for tid in adu_with_kuro:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    adu_li = kuro_li = None
    for li, cl in enumerate(cls):
        ncl = [norm_sub(str(t).strip()) for t in cl]
        if "A-DU" in ncl and adu_li is None:
            adu_li = li
        if "KU-RO" in ncl and kuro_li is None:
            kuro_li = li
    print(f"      {tid:10s} A-DU@line {adu_li}, KU-RO@line {kuro_li}, "
          f"n_lines={len(cls)}  order={'A-DU<KU-RO' if (adu_li is not None and kuro_li is not None and adu_li<kuro_li) else 'other'}")
print()


# ---- (c) SA-RA2 disbursement/total tests ----
print("=" * 70)
print("(c) SA-RA2 DISBURSEMENT/TOTAL tests")
print("=" * 70)
sara_docs = [tid for tid, v in DATA.items()
             if isinstance(v, dict) and has("SA-RA2", v.get("transliteratedWords") or [])]
sara_with_kuro = [tid for tid in sara_docs
                  if has("KU-RO", DATA[tid].get("transliteratedWords") or [])]
print(f"   SA-RA2 docs N={len(sara_docs)}; co-hosting KU-RO: {sara_with_kuro}")
print()
print("   TEST 1: SA-RA2 vs KU-RO line order (if SA-RA2 were the section total")
print("           it should CLOSE; if a disbursement header it can sit anywhere).")
for tid in sara_with_kuro:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    sara_lis = [li for li, cl in enumerate(cls)
                if "SA-RA2" in [norm_sub(str(t).strip()) for t in cl]]
    kuro_lis = [li for li, cl in enumerate(cls)
                if "KU-RO" in [norm_sub(str(t).strip()) for t in cl]]
    print(f"      {tid:10s} n={len(cls):2d}  SA-RA2@{sara_lis}  KU-RO@{kuro_lis}  "
          f"{'SA-RA2 AFTER KU-RO' if (sara_lis and kuro_lis and min(sara_lis)>max(kuro_lis)) else 'SA-RA2 before/around KU-RO'}")
print()
print("   TEST 2: does SA-RA2 ever CLOSE a multi-line doc (DOC-FINAL)?")
sara_final = 0
sara_med = 0
for tid in sara_docs:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    n = len(cls)
    for li, cl in enumerate(cls):
        if "SA-RA2" in [norm_sub(str(t).strip()) for t in cl]:
            if n > 1 and li == n - 1:
                sara_final += 1
            elif n > 1 and 0 < li < n - 1:
                sara_med += 1
print(f"      SA-RA2 DOC-FINAL (closing): {sara_final}/20 ; DOC-MEDIAL: {sara_med}/20")
print()
print("   TEST 3: right-neighbour profile -- commodity vs numeral vs nothing.")
rc = rn = rnone = 0
for tid in sara_docs:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    for cl in cls:
        ncl = [norm_sub(str(t).strip()) for t in cl]
        for ci, nt in enumerate(ncl):
            if nt != "SA-RA2":
                continue
            if ci + 1 >= len(cl):
                rnone += 1
            else:
                rt = str(cl[ci + 1])
                if is_numeral(rt):
                    rn += 1
                elif "*" in rt or "+" in rt or norm_sub(rt) in {
                        "GRA", "CYP", "OLE", "NI", "VIN", "VIR", "FIC", "OLIV"}:
                    rc += 1
                else:
                    rnone += 1
print(f"      right = commodity/logogram : {rc}/20")
print(f"      right = numeral            : {rn}/20")
print(f"      right = none/other         : {rnone}/20")
print()
print("   TEST 4 (numeral arithmetic): on the ONE doc where SA-RA2 takes a bare")
print("           numeral (HT93a 'SA-RA2 20'), is 20 a plausible subtotal of the")
print("           other entries on the tablet?")
for tid in ["HT93a"]:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    print(f"      {tid} lines:")
    other_vals = []
    for cl in cls:
        ncl = [norm_sub(str(t).strip()) for t in cl]
        line_s = " ".join(str(t) for t in cl)
        # collect first numeral on each non-SA-RA2 line
        if "SA-RA2" not in ncl:
            for t in cl:
                v = numeric_value(str(t))
                if v is not None:
                    other_vals.append((line_s[:30], v))
                    break
        print(f"         {line_s[:60]}")
    s = sum(v for _, v in other_vals)
    print(f"      sum of first-numeral on non-SA-RA2 lines = {float(s):.3f} "
          f"(SA-RA2 value = 20); entries={[(l, float(v)) for l, v in other_vals]}")
print()
print("   TEST 5: bare SA-RA2 (no commodity, no numeral) = pure header?")
for tid in sara_docs:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    for cl in cls:
        ncl = [norm_sub(str(t).strip()) for t in cl]
        if ncl == ["SA-RA2"] or (len(ncl) >= 1 and ncl[0] == "SA-RA2" and len(cl) == 1):
            print(f"      {tid:10s} bare SA-RA2 line: {' '.join(str(t) for t in cl)}")
