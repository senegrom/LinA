"""R509 probe: surface OPAQUE place-like candidate words for toponym testing.

Find recurring multi-sign lexemes whose SHAPE is toponym/ethnikon-like
(endings -I-JA, -SI, -NA, -TA, -TE, -RA) and profile their distribution:
attestation count, find-sites, supports, co-occurrence with VIR/personnel and
with KU-RO/KI-RO admin markers, and whether they take a following numeral.

This is exploratory -- it picks the candidate set the formal R509 test will run.
Stdlib only, Python 3.14.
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
OUT = ROOT / "analysis" / "_probe_r509_candidates_out.txt"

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


def norm(s: str) -> str:
    return "".join(SUB.get(c, c) for c in s)


def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if "*" in s:
        return False
    if any(("A" <= c <= "Z") for c in s):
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


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rid(rec):
    return str(rec.get("name", rec.get("id", "?")))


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


# Build indices
LEX_IDS = defaultdict(set)
LEX_SITES = defaultdict(Counter)
LEX_SUPPORTS = defaultdict(Counter)
TOKCTR = Counter()
# co-occurrence: which docs have VIR / admin marker
WITH_VIR = defaultdict(int)
WITH_ADMIN = defaultdict(int)
WITH_NUMRIGHT = defaultdict(int)  # token immediately followed by a numeral
DOCS_TOTAL = defaultdict(int)

for r in RECS:
    iid, st, sup = rid(r), site_of(r), support_of(r)
    toks = tokens_of(r)
    has_vir = any(norm(t).split("+")[0] == "VIR" for t in toks)
    has_admin = any(norm(t) in ADMIN for t in toks)
    seen = set()
    for i, t in enumerate(toks):
        TOKCTR[t] += 1
        if is_lexeme(t):
            seen.add(t)
            # numeral to the right (skip separators)
            j = i + 1
            while j < len(toks) and toks[j] in SEP:
                j += 1
            if j < len(toks) and is_num(toks[j]):
                WITH_NUMRIGHT[t] += 1
    for t in seen:
        LEX_IDS[t].add(iid)
        LEX_SITES[t][st] += 1
        LEX_SUPPORTS[t][sup] += 1
        DOCS_TOTAL[t] += 1
        if has_vir:
            WITH_VIR[t] += 1
        if has_admin:
            WITH_ADMIN[t] += 1


# Toponym-shaped endings
ENDINGS = ["-I-JA", "-SI", "-NA", "-TA", "-TE", "-RA", "-NE", "-SE", "-RI-TA"]


def shape_tags(tok):
    n = norm(tok)
    tags = []
    for e in ENDINGS:
        if n.endswith(e):
            tags.append(e)
    return tags


# Anchors (positive control) and things to keep visible
ANCHORS = {"PA-I-TO", "U-MI-NA-SI", "SU-KI-RI-TA", "SU-KI-RI-TE-I-JA",
           "SE-TO-I-JA"}

lines = []
def p(s=""):
    lines.append(s)

p("R509 PROBE -- opaque place-like candidate words")
p(f"records={len(RECS)} distinct tokens={len(TOKCTR)} distinct lexemes={len(LEX_IDS)}")
p("")

# All recurring lexemes (>=2 docs) with a toponym-like ending, ranked by #docs
cands = []
for t, ids in LEX_IDS.items():
    nd = len(ids)
    tags = shape_tags(t)
    if not tags:
        continue
    if "-" not in norm(t):  # require multi-sign
        continue
    cands.append((t, nd, tags))

cands.sort(key=lambda x: (-x[1], x[0]))

p("=== ALL toponym-shaped lexemes attested in >=2 docs (ranked by #docs) ===")
p(f"{'token':24s} {'#docs':>5s} {'#sites':>6s} {'VIR%':>5s} {'ADM%':>5s} "
  f"{'NUM%':>5s} {'shape':12s} sites")
for t, nd, tags in cands:
    if nd < 2:
        continue
    nsites = len(LEX_SITES[t])
    virp = 100 * WITH_VIR[t] / nd
    admp = 100 * WITH_ADMIN[t] / nd
    nump = 100 * WITH_NUMRIGHT.get(t, 0) / DOCS_TOTAL[t] if DOCS_TOTAL[t] else 0
    anchor = " <==ANCHOR" if norm(t) in {norm(a) for a in ANCHORS} else ""
    sites = dict(LEX_SITES[t].most_common(5))
    p(f"{t:24s} {nd:>5d} {nsites:>6d} {virp:>4.0f} {admp:>4.0f} "
      f"{nump:>4.0f}  {','.join(tags)[:11]:12s} {sites}{anchor}")
p("")

# Also: high-frequency opaque lexemes regardless of ending (to spot place-like
# words the ending filter misses), >=4 docs and multi-site
p("=== high-freq multi-site opaque lexemes (>=3 docs, >=2 sites) ===")
multi = []
for t, ids in LEX_IDS.items():
    nd = len(ids)
    ns = len(LEX_SITES[t])
    if nd >= 3 and ns >= 2 and "-" in norm(t):
        multi.append((t, nd, ns))
multi.sort(key=lambda x: (-x[2], -x[1]))
for t, nd, ns in multi[:40]:
    sites = dict(LEX_SITES[t].most_common())
    sup = dict(LEX_SUPPORTS[t].most_common(3))
    p(f"{t:24s} #docs={nd:<3d} #sites={ns}  sites={sites} sup={sup}")
p("")

# Specific anchor profiles for sanity
p("=== ANCHOR profiles (positive control) ===")
for a in sorted(ANCHORS):
    # find matching token (subscript-normalised)
    matches = [t for t in LEX_IDS if norm(t) == norm(a)]
    for t in matches:
        ids = sorted(LEX_IDS[t])
        p(f"{a}: #docs={len(ids)} sites={dict(LEX_SITES[t])} "
          f"sup={dict(LEX_SUPPORTS[t])} VIR={WITH_VIR[t]} ADMIN={WITH_ADMIN[t]} "
          f"NUMright={WITH_NUMRIGHT.get(t,0)} ids={ids}")
    if not matches:
        p(f"{a}: NOT FOUND as lexeme")
p("")

# Look at -SI and -I-JA families specifically (ethnikon/toponym hot endings)
for fam in ["-SI", "-I-JA", "-NA"]:
    p(f"=== {fam} family (all docs, incl hapax), top 25 by #docs ===")
    fam_c = [(t, len(LEX_IDS[t])) for t in LEX_IDS if norm(t).endswith(fam)
             and "-" in norm(t)]
    fam_c.sort(key=lambda x: (-x[1], x[0]))
    for t, nd in fam_c[:25]:
        p(f"   {t:24s} #docs={nd:<3d} sites={dict(LEX_SITES[t].most_common(4))}")
    p("")

text = "\n".join(lines)
OUT.write_text(text + "\n", encoding="utf-8")
print(text)
print(f"\n[written] {OUT}")
