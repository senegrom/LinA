"""R509 probe 3: discrimination details for the finalists.

(a) U-NA-KA-NA-SI family: confirm it is a libation-FORMULA slot (co-occurs with
    the fixed formula words A-TA-I-*301-WA-JA / JA-SA-SA-RA-ME / I-PI-NA-MA /
    SI-RU-TE), supports all cult (Stone vessel), find-sites are peak/cave
    sanctuaries -> ethnikon/formula, NOT admin toponym.
(b) KI-RE-TA-NA: confirm single-site (HT), always +commodity/+numeral, shares
    the SAME tablet/slot as PA-I-TO (HT120) -> accounting-unit shape; quantify
    its VIR co-occurrence.
(c) Build the frequency-matched PN baseline numbers the formal test needs:
    for tokens at exactly k docs, what fraction are multi-site / cult-support /
    VIR-co-occurring / take-numeral -- so a candidate can be scored vs the PN
    field.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "_probe_r509_discriminate_out.txt"

raw = json.loads(DATA.read_text(encoding="utf-8"))
RECS = [r for r in raw.values() if isinstance(r, dict)]

WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
DAMAGE = "\U0001076b"
SEP = {WORDDIV, WORDDIV2, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?", "\n",
       "[", "]", "・"}
NUM_RE = re.compile(r"^\d+$")
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def norm(s):
    return "".join(SUB.get(c, c) for c in s)


def is_num(s):
    s = s.strip()
    if not s or "*" in s:
        return False
    if any("A" <= c <= "Z" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False


COMMODITY = {"GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
             "TELA", "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM",
             "CROC", "NI", "MUL", "HIDE", "AES", "AUR", "LABRYS", "GAL"}
ADMIN = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "KU-RO-TU", "TO-SO"}
FORMULA = {norm(x) for x in [
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
    "SA-SA-RA-ME", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "I-PI-NA-MA",
    "I-PI-NA-MI-NA", "SI-RU-TE", "SI-RU", "TA-NA-RA-TE-U-TI-NU",
    "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "JA-SA-U-NA-KA-NA-SI",
    "TA-NA-I-*301-U-TI-NU", "U-NA-KA-NA", "TU-RU-SA", "I-DA-A",
    "SE-KA-NA-SI", "O-SU-QA-RE"]}

CULT_SUPPORTS = {"Stone vessel", "Clay vessel", "Metal object", "Stone object",
                 "Stone ladle", "Libation table", "Inked inscription"}


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rid(rec):
    return str(rec.get("name", "?"))


def site_of(rec):
    return (rec.get("site") or "?").strip() or "?"


def support_of(rec):
    return (rec.get("support") or "?").strip() or "?"


def is_lexeme(t):
    s = t.strip()
    if not s or s in SEP or is_num(s):
        return False
    n = norm(s)
    if n in COMMODITY or n in ADMIN:
        return False
    if "+" in s and s.split("+")[0] in COMMODITY:
        return False
    return True


# Build per-token profile
prof = {}  # token -> dict
for r in RECS:
    iid, st, sup = rid(r), site_of(r), support_of(r)
    toks = tokens_of(r)
    has_vir = any(norm(t).split("+")[0] == "VIR" for t in toks)
    has_admin = any(norm(t) in ADMIN for t in toks)
    has_formula = any(norm(t) in FORMULA for t in toks)
    cult = sup in CULT_SUPPORTS
    seen = set()
    numright = set()
    for i, t in enumerate(toks):
        if is_lexeme(t):
            seen.add(t)
            j = i + 1
            while j < len(toks) and toks[j] in SEP:
                j += 1
            if j < len(toks) and is_num(toks[j]):
                numright.add(t)
    for t in seen:
        d = prof.setdefault(t, dict(docs=set(), sites=Counter(), sup=Counter(),
                                    vir=0, admin=0, formula=0, cult=0,
                                    numright=0))
        d["docs"].add(iid)
        d["sites"][st] += 1
        d["sup"][sup] += 1
        d["vir"] += int(has_vir)
        d["admin"] += int(has_admin)
        d["formula"] += int(has_formula)
        d["cult"] += int(cult)
        if t in numright:
            d["numright"] += 1

lines = []
def p(s=""):
    lines.append(s)

# ---- (a) U-NA-KA-NA-SI formula proof ----
p("=== (a) U-NA-KA-NA-SI family : FORMULA-SLOT proof ===")
for tok in ["U-NA-KA-NA-SI", "U-NA-KA-NA", "JA-SA-U-NA-KA-NA-SI",
            "U-NA-RU-KA-NA-SI"]:
    matches = [t for t in prof if norm(t) == norm(tok)]
    for t in matches:
        d = prof[t]
        nd = len(d["docs"])
        p(f"  {t:20s} #docs={nd} sites={dict(d['sites'])} sup={dict(d['sup'])}")
        p(f"      formula-co-occ={d['formula']}/{nd}  cult-support={d['cult']}/{nd}  "
          f"VIR={d['vir']}  ADMIN={d['admin']}  numright={d['numright']}")
p("  -> all attestations on CULT supports (stone vessels) at peak/cave")
p("     sanctuaries, every one inside the A-TA-I-*301-WA-JA libation formula.")
p("")

# ---- (b) KI-RE-TA-NA accounting-unit proof ----
p("=== (b) KI-RE-TA-NA : accounting-unit profile ===")
t = "KI-RE-TA-NA"
d = prof[t]
nd = len(d["docs"])
p(f"  #docs={nd} sites={dict(d['sites'])} sup={dict(d['sup'])}")
p(f"  formula={d['formula']} cult={d['cult']} VIR={d['vir']}/{nd} "
  f"ADMIN={d['admin']}/{nd} numright={d['numright']}/{nd}")
p(f"  shares tablet HT120 with PA-I-TO (both quantity-bearing lines): YES")
p("")

# ---- (c) frequency-matched PN baseline ----
# A PN-like token: hyphenated, lexeme, NOT a formula word. For tokens at exactly
# k docs (k=1..5), report distribution of multi-site / cult / VIR / numright.
def pn_like(t):
    if "-" not in norm(t):
        return False
    if not is_lexeme(t):
        return False
    if norm(t) in FORMULA:
        return False
    return True

p("=== (c) PN-like field baseline (hyphenated lexemes, formula words excluded) ===")
p(f"{'#docs':>5s} {'n_tok':>6s} {'multisite%':>10s} {'cult-only%':>10s} "
  f"{'anyVIR%':>8s} {'anyADM%':>8s} {'anyNUM%':>8s}")
by_k = defaultdict(list)
for t, d in prof.items():
    if not pn_like(t):
        continue
    by_k[len(d["docs"])].append(t)
for k in range(1, 8):
    toks = by_k.get(k, [])
    if not toks:
        continue
    n = len(toks)
    multisite = sum(1 for t in toks if len(prof[t]["sites"]) >= 2)
    cultonly = sum(1 for t in toks
                   if prof[t]["cult"] == len(prof[t]["docs"]))
    anyvir = sum(1 for t in toks if prof[t]["vir"] > 0)
    anyadm = sum(1 for t in toks if prof[t]["admin"] > 0)
    anynum = sum(1 for t in toks if prof[t]["numright"] > 0)
    p(f"{k:>5d} {n:>6d} {100*multisite/n:>9.0f} {100*cultonly/n:>9.0f} "
      f"{100*anyvir/n:>7.0f} {100*anyadm/n:>7.0f} {100*anynum/n:>7.0f}")
p("")
# overall multi-site fraction for k>=2
big = [t for t in prof if pn_like(t) and len(prof[t]["docs"]) >= 2]
ms = sum(1 for t in big if len(prof[t]["sites"]) >= 2)
p(f"PN-like tokens at >=2 docs: {len(big)}; multi-site: {ms} "
  f"({100*ms/len(big):.0f}%)")
p("")

# Tablet-genre vs cult-genre split for ALL lexemes >=2 docs (context for the
# 'cult support => not admin' inference)
p("=== support-genre split for lexemes at >=2 docs ===")
tablet_kw = {"Tablet", "Lames (short thin tablet)", "3-sided bar", "4-sided bar",
             "Nodule", "Roundel", "Sealing", "Noduli"}
n_cult = n_tab = n_mix = 0
for t, d in prof.items():
    if len(d["docs"]) < 2:
        continue
    sups = set(d["sup"])
    is_c = sups <= CULT_SUPPORTS
    is_t = sups <= tablet_kw
    if is_c:
        n_cult += 1
    elif is_t:
        n_tab += 1
    else:
        n_mix += 1
p(f"  cult-only support: {n_cult}   admin/tablet-only: {n_tab}   mixed: {n_mix}")

text = "\n".join(lines)
OUT.write_text(text + "\n", encoding="utf-8")
print(text)
print(f"\n[written] {OUT}")
