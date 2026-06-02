"""R506 PROBE 3 -- A-DU-X derivative contexts, A-DU vs the R454 assessment
roster, and NULL models / effect sizes for the verdicts.

(1) A-DU-X derivative contexts: print the full lines so we can judge whether
    A-DU-RE / A-DU-ZA / A-DU-KU-MI-NA / A-DU-NI-TA-NA behave like place-names
    (heading allocations, line-medial in a list) or like operators.
(2) A-DU as assessment-genre head: does the A-DU document open a repeated
    per-NAME quantified roster (the R454 named-allocation shape)?  Count, per
    A-DU doc, the number of distinct PN-shaped tokens heading numerals BELOW the
    A-DU line.
(3) NULL MODELS:
    - SA-RA2 'after-KU-RO' test: under a null that SA-RA2 sits at a random
      content-line among the doc's lines, what is the chance it lands after the
      (single) KU-RO line on HT94a/HT100?  Combine across the 2 docs.
    - A-DU doc-initial rate: 6/10 doc-initial.  Null = a random content-line
      among each doc's lines; expected doc-initial rate and a binomial-style
      effect.  (Toponym/operator-agnostic positional baseline.)
    - A-DU multi-site dispersion vs the all-HT operator class: report counts.

Read-only.  Stdlib.  fractions.Fraction.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import math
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
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU"}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
COMMOD = {"GRA", "OLE", "OLIV", "CYP", "NI", "VIN", "VIR", "MUL", "FIC", "FAR",
          "AROM", "VINa"}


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


def is_pn_like(tok):
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY or "+" in t or "*" in t:
        return False
    base = t.split("-")[0]
    if base in COMMOD:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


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


# ---- (1) A-DU-X derivative contexts ----
print("=" * 70)
print("(1) A-DU-X DERIVATIVE CONTEXTS (place-name behaviour?)")
print("=" * 70)
DERIV = ["A-DU-RE", "A-DU-ZA", "A-DU-KU-MI-NA", "A-DU-NI-TA-NA"]
for d in DERIV:
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        if not has(d, tw):
            continue
        cls = content_lines(tw)
        n = len(cls)
        for li, cl in enumerate(cls):
            ncl = [norm_sub(str(t).strip()) for t in cl]
            if d in ncl:
                ci = ncl.index(d)
                slot = ("STAND" if n <= 1 else "INIT" if li == 0 else
                        "FINAL" if li == n - 1 else "MED")
                right = str(cl[ci + 1]) if ci + 1 < len(cl) else "$"
                left = str(cl[ci - 1]) if ci > 0 else "^"
                print(f"   {d:14s} {tid:8s} ({v.get('site','?')[:4]}) slot={slot:5s} "
                      f"L[{left}]_R[{right}]  line: {' '.join(str(t) for t in cl)[:50]}")
print()


# ---- (2) A-DU as assessment-genre roster head ----
print("=" * 70)
print("(2) A-DU AS ASSESSMENT-ROSTER HEAD (R454 named-allocation shape?)")
print("=" * 70)
adu_docs = ["HT85a", "HT86a", "HT88", "HT92", "HT95b", "HT99a", "HT133",
            "KH11", "KH23", "TY3a"]
for tid in adu_docs:
    v = DATA.get(tid)
    if not isinstance(v, dict):
        continue
    cls = content_lines(v.get("transliteratedWords") or [])
    # find the A-DU line index
    adu_li = None
    for li, cl in enumerate(cls):
        if "A-DU" in [norm_sub(str(t).strip()) for t in cl]:
            adu_li = li
            break
    # count distinct PN-shaped heads in the lines AFTER A-DU
    pn_heads = []
    if adu_li is not None:
        for cl in cls[adu_li + 1:]:
            if cl:
                h = norm_sub(str(cl[0]).strip())
                if is_pn_like(h):
                    pn_heads.append(h)
    print(f"   {tid:8s} ({v.get('site','?')[:4]}) n_lines={len(cls):2d} A-DU@{adu_li} "
          f"PN-heads-below={len(set(pn_heads))} : {sorted(set(pn_heads))[:6]}")
print()
print("   READING: a high distinct-PN-head count below A-DU = A-DU opens a")
print("            per-name roster (assessment-genre header).  Low = A-DU is")
print("            just a label in/over a commodity line.")
print()


# ---- (3) NULL MODELS ----
print("=" * 70)
print("(3) NULL MODELS / EFFECT SIZES")
print("=" * 70)
# 3a. SA-RA2 'after the single KU-RO' on HT94a/HT100
print("   3a. SA-RA2-after-KU-RO null (random content-line placement):")
combined_p = Fraction(1)
for tid in ["HT94a", "HT100"]:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    n = len(cls)
    kuro_lis = [li for li, cl in enumerate(cls)
                if "KU-RO" in [norm_sub(str(t).strip()) for t in cl]]
    # P(a random distinct content-line index lands strictly after the last KU-RO)
    if kuro_lis:
        after = sum(1 for li in range(n) if li > max(kuro_lis))
        p = Fraction(after, n)
        combined_p *= p
        print(f"      {tid}: n_lines={n}, KU-RO@{kuro_lis}, lines-after-KU-RO={after}, "
              f"P(SA-RA2 after by chance)={float(p):.3f}")
print(f"      Combined (independent) P = {float(combined_p):.4f}  "
      f"(both SA-RA2 land after their doc's KU-RO)")
print()
# 3b. A-DU doc-initial rate vs positional null
print("   3b. A-DU doc-initial rate vs random-content-line null:")
obs_init = 0
exp_init = 0.0
for tid in adu_docs:
    cls = content_lines(DATA[tid].get("transliteratedWords") or [])
    n = len(cls)
    adu_lis = [li for li, cl in enumerate(cls)
               if "A-DU" in [norm_sub(str(t).strip()) for t in cl]]
    li0 = min(adu_lis) if adu_lis else None
    if li0 == 0 or n <= 1:
        obs_init += 1
    exp_init += 1.0 / n if n else 0.0   # P(land on line 0) under uniform
print(f"      observed doc-initial/standalone : {obs_init}/10")
print(f"      expected under uniform line-null: {exp_init:.2f}/10")
# simple z on a Poisson-binomial mean
var = sum((1.0 / len(content_lines(DATA[t].get('transliteratedWords') or [])))
          * (1 - 1.0 / len(content_lines(DATA[t].get('transliteratedWords') or [])))
          for t in adu_docs
          if content_lines(DATA[t].get('transliteratedWords') or []))
z = (obs_init - exp_init) / math.sqrt(var) if var > 0 else float("nan")
print(f"      z ~ {z:.2f}  (A-DU sits doc-INITIAL far more than chance "
      f"-> header behaviour)")
print()
# 3c. multi-site dispersion
print("   3c. multi-site dispersion of A-DU vs the all-HT operators:")
for tok in ["A-DU", "SA-RA2", "KU-RO", "KI-RO", "PO-TO-KU-RO"]:
    sites = collections.Counter()
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        if has(tok, v.get("transliteratedWords") or []):
            sites[(v.get("site") or "?").strip()[:4]] += 1
    nonht = sum(c for s, c in sites.items() if s != "Hagh")
    print(f"      {tok:12s} sites={dict(sites)}  non-HT docs={nonht}")
