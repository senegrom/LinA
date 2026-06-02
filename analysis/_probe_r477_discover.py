"""Probe for R477: DISCOVER closed-class candidates.

Apply a "neither name-like, nor commodity-logogram, nor numeral, nor divider"
filter (borrowed from the R471 name profile + R459 commodity/numeral guards) to
the whole corpus, and rank the RESIDUAL recurring tokens.  These residuals are
the candidate chancery / function-word inventory.  We print them with their
attestation so we can set an inclusion threshold.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

# ----- numeral / separator guards (from R471, R464-safe) -----
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WS_SEP = {"", "\n", "𐄁", "—", "–", "·", "・", "[", "]", "?", ":", "|",
          "\U00010101", "\U00010100", "\U00010102"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


# AB syllabary core (R471).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

# commodity logograms (R471 inventory).
RATION_COMMODITIES = {"CYP", "OLE", "OLIV", "GRA", "FAR", "NI", "VIN", "AROM",
                      "FIC", "VINa", "GRA+PA", "GRA+QE"}
PERSON_LOGO = {"VIR", "MUL"}
COUNT_UNITS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "SUSm", "SUSf", "EQU"}
OTHER_LOGOS = {"HIDE", "TELA", "TEL", "TE-LA", "LANA", "*164", "AES", "AUR",
               "GAL", "VS", "*118", "*86", "*47", "*54", "LABRYS"}
COMMODITY_LOGOS = (RATION_COMMODITIES | PERSON_LOGO | COUNT_UNITS | LIVESTOCK
                   | OTHER_LOGOS)


def commodity_base(tok: str):
    t = norm_sub(tok).strip()
    if t in COMMODITY_LOGOS:
        return t
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS:
        return base
    parts = re.split(r"[\-\+]", t)
    for p in parts:
        if p in COMMODITY_LOGOS:
            return p
    return None


def looks_logogram(tok: str) -> bool:
    """A '*'-prefixed id, a '+'-ligature, or a known commodity base."""
    t = tok.strip()
    if "*" in t:
        return True
    if "+" in t:
        return True
    if commodity_base(t) is not None:
        return True
    # bracketed / VS-style category tags
    if t.endswith("-VS") or t == "VS":
        return True
    return False


def is_pn_like(tok: str) -> bool:
    """R471 strict PN shape (without the chancery/known-non-PN exclusions, so
    we can SEE which residuals would be screened as names)."""
    t = norm_sub(tok).strip()
    if not t or "+" in t or "*" in t:
        return False
    if commodity_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


# ----- harvest token -> docs, and classify -----
tok_docs = collections.defaultdict(set)
tok_count = collections.Counter()
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s:
            continue
        tok_count[s] += 1
        tok_docs[s].add(tid)


def classify(tok: str) -> str:
    s = tok.strip()
    if s in WS_SEP or s == DAMAGE:
        return "SEP/DMG"
    if is_numeral(s):
        return "NUMERAL"
    if looks_logogram(s):
        return "LOGOGRAM"
    # single bare syllabogram (KU, KA, SI...) -> often a unit/abbrev, ambiguous
    if norm_sub(s) in AB_SYLL:
        return "BARE-SYLL"
    if is_pn_like(s):
        return "NAME-LIKE"
    return "RESIDUAL"   # multi-unit but contains a non-AB unit, OR other shape


# RESIDUAL recurring tokens are the function-word candidates of interest, but we
# ALSO want NAME-LIKE high-frequency tokens (to separate operators from names)
# and BARE-SYLL (abbreviation candidates).
print("=== category counts over distinct token TYPES ===")
cat_types = collections.Counter(classify(t) for t in tok_count)
for c, n in cat_types.most_common():
    print("  %-12s %d types" % (c, n))

print("\n=== RESIDUAL tokens (non-name, non-commodity, non-numeral, multi-char), docs>=2 ===")
res = [(t, len(tok_docs[t]), tok_count[t]) for t in tok_count
       if classify(t) == "RESIDUAL" and len(tok_docs[t]) >= 2]
res.sort(key=lambda x: -x[1])
for t, d, c in res:
    print("  %-22r docs=%-3d occ=%-3d" % (t, d, c))

print("\n=== NAME-LIKE tokens with docs>=5 (frequent name-shaped; some may be operators/toponyms) ===")
nm = [(t, len(tok_docs[t]), tok_count[t]) for t in tok_count
      if classify(t) == "NAME-LIKE" and len(tok_docs[t]) >= 5]
nm.sort(key=lambda x: -x[1])
for t, d, c in nm:
    print("  %-22r docs=%-3d occ=%-3d" % (t, d, c))

print("\n=== BARE-SYLL tokens with docs>=10 (single syllabograms; unit/abbrev candidates) ===")
bs = [(t, len(tok_docs[t]), tok_count[t]) for t in tok_count
      if classify(t) == "BARE-SYLL" and len(tok_docs[t]) >= 10]
bs.sort(key=lambda x: -x[1])
for t, d, c in bs:
    print("  %-22r docs=%-3d occ=%-3d" % (t, d, c))
