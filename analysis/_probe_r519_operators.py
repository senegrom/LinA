"""R519 PROBE -- confirm the exact spellings, attestation counts, and sign
decomposition of the chancery OPERATORS we will etymology-test.

We must (a) confirm the corpus spelling (subscript-2 of SA-RA2!), (b) count
docs/occ, (c) decompose each into its AB sign-labels so we can read them with
the LB transfer values (KU-RO -> ku-ro etc.), and (d) confirm which signs are
TRANSFER-SECURE vs UNCERTAIN (so the etymology test inherits the R421 caveats).
Read-only.  Stdlib.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


# Look for every token whose normalised form is one of the operators, and
# record EXACT raw spelling so we know what string to harvest on.
TARGETS_NORM = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "PO-TO-KU-RO-TU",
                "KU-RO-TU"}

raw_forms = collections.defaultdict(collections.Counter)   # norm -> raw -> count
docs = collections.defaultdict(set)                        # norm -> set(tid)

for tid, v in DATA.items():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        s = str(t).strip()
        ns = norm_sub(s)
        if ns in TARGETS_NORM:
            raw_forms[ns][s] += 1
            docs[ns].add(tid)

print("=" * 72)
print("OPERATOR SPELLINGS + ATTESTATION (normalised -> raw forms)")
print("=" * 72)
for ns in sorted(TARGETS_NORM):
    if ns not in raw_forms:
        print(f"  {ns:16s}  ABSENT")
        continue
    total = sum(raw_forms[ns].values())
    print(f"  {ns:16s}  {total:3d} occ on {len(docs[ns]):3d} docs")
    for raw, c in sorted(raw_forms[ns].items()):
        print(f"        raw={raw!r:24s} x{c}")
print()

# Sign decomposition under the LB transfer (verbatim value table from R421).
SECURE_VALUES = {
    "DA": "da", "RO": "ro", "PA": "pa", "TE": "te", "TO": "to", "NA": "na",
    "DI": "di", "A": "a", "SE": "se", "U": "u", "PO": "po", "ME": "me",
    "MU": "mu", "NE": "ne", "RU": "ru", "RE": "re", "I": "i", "NI": "ni",
    "SA": "sa", "TI": "ti", "E": "e", "PI": "pi", "SI": "si", "KE": "ke",
    "DE": "de", "JE": "je", "PU": "pu", "DU": "du", "RI": "ri", "NU": "nu",
    "JA": "ja", "SU": "su", "TA": "ta", "RA": "ra", "O": "o", "KI": "ki",
    "TU": "tu", "KO": "ko", "MI": "mi", "ZE": "ze", "WE": "we", "KA": "ka",
    "QE": "qe", "MA": "ma", "KU": "ku",
    "ZA": "za", "ZO": "zo", "QA": "qa", "QI": "qi", "WI": "wi", "WA": "wa",
}
UNCERTAIN = {"RA2", "PA3", "TA2", "PU2", "JU", "ZU", "AU", "RA3", "A2",
             "ZA", "ZO", "QA", "QI", "WI", "WA", "ZE", "WE", "QE"}

print("=" * 72)
print("SIGN DECOMPOSITION + LB-TRANSFER READING")
print("=" * 72)
for op in ["KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2"]:
    signs = op.split("-")
    reading = "-".join(SECURE_VALUES.get(s, "?" + s) for s in signs)
    unc = [s for s in signs if s in UNCERTAIN]
    print(f"  {op:14s} signs={signs}  reading={reading!r}  "
          f"uncertain-signs={unc if unc else 'NONE (all transfer-secure)'}")
print()
print("  NOTE: SA-RA2's final sign RA2 is a TRANSFER-UNCERTAIN palatal sign;")
print("        its '2' is a syllabogram disambiguator, NEVER a numeral (R464/R500).")
