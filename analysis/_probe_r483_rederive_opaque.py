"""
_probe_r483 -- RE-DERIVE the current opaque recurring lexical set, FRESH.

Goal: confirm JSON fields, then independently re-derive the recurring (>=3x and
also report >=2x) MULTI-sign syllabic types that are NOT:
  - commodity logograms,
  - the chancery operators (R477),
  - securely-read names/toponyms (curated),
  - given a TIER-2 role by R452.
Cross-check against R446's emitted UNCLASSIFIED-LEXICAL/opaque list and R452's
14-target deep-dive set, so R483 starts from a re-verified list (NOT inherited).

NB: this is a throwaway probe.  Final logic goes in r483_*.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


# ---- structural / numeral guards (R464-safe) ----
DAMAGE = "\U0001076b"
NEWLINE = "\n"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", " ", "\n"} | DIVIDERS
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
NUM_RE = re.compile(r"^\d+$")


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(ch.isalpha() for ch in s):
        return False
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    return (not s) or s in SEP or (s and all(c == DAMAGE for c in s))


# A token is "syllabic multi-sign" if it is a >=2 unit hyphenated word, OR a
# syllabic-mixed token containing a *NNN among syllabic parts (e.g. U-*325-ZA,
# *324-DI-RA, QA-*310-I).  We DON'T require pure AB here -- R446's opaque set
# includes *NNN-bearing forms; we just exclude pure logograms / numerals.
def is_pure_logogram(t: str) -> bool:
    """A bare logogram or a +ligature with NO hyphen (GRA, OLE+U, VIR+KA)."""
    s = norm(t).strip()
    if not s:
        return False
    if "-" in s:
        return False
    if "+" in s:
        return True
    if s.startswith("*"):
        return True
    # bare uppercase sign(s) with optional subscript digit: a logogram / sign id
    if re.fullmatch(r"[A-Z]{1,5}\d?", s):
        return True
    return False


def signs(t: str):
    return [p for p in norm(t).split("-") if p]


def is_candidate_multisign(t: str) -> bool:
    """Syllabic-ish multi-sign lexical token: >=2 hyphen units, not a numeral,
    not a pure logogram/ligature, not purely structural."""
    if is_structural(t) or is_numeral(t):
        return False
    s = norm(t).strip()
    if "+" in s:                     # ligature logogram
        return False
    if "-" not in s:                 # single unit -> excluded (single sign)
        return False
    return len(signs(t)) >= 2


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = [v for v in data.values() if isinstance(v, dict)]
    print("N inscriptions:", len(data), "  dict records:", len(vals))
    # fields
    fields = Counter()
    for v in vals:
        for k in v.keys():
            fields[k] += 1
    print("fields (count present):", dict(fields.most_common()))
    print()

    # document-frequency of each candidate multi-sign type
    doc_freq = Counter()        # number of DISTINCT documents the type appears in
    occ_freq = Counter()        # raw occurrences
    type_sites = defaultdict(Counter)
    type_supports = defaultdict(Counter)
    for v in vals:
        tw = v.get("transliteratedWords") or []
        site = (v.get("site") or "").strip()
        sup = (v.get("support") or "").strip()
        seen = set()
        for t in tw:
            if not isinstance(t, str):
                continue
            if is_candidate_multisign(t):
                nt = norm(t)
                occ_freq[nt] += 1
                if nt not in seen:
                    seen.add(nt)
        for nt in seen:
            doc_freq[nt] += 1
            type_sites[nt][site] += 1
            type_supports[nt][sup] += 1

    rec3 = sorted([t for t, c in doc_freq.items() if c >= 3], key=lambda t: -doc_freq[t])
    rec2 = sorted([t for t, c in doc_freq.items() if c == 2], key=lambda t: -doc_freq[t])
    print(f"candidate multi-sign types with doc-freq>=3 : {len(rec3)}")
    print(f"candidate multi-sign types with doc-freq==2 : {len(rec2)}")
    print()

    # R446's emitted UNCLASSIFIED-LEXICAL set (18) for cross-check
    R446_OPAQUE = {"I-RA2", "SI-KA", "QA-*310-I", "A-SE", "JA-SA", "PA3-NI-NA",
                   "TE-TU", "PA-DE", "*324-DI-RA", "U-*325-ZA", "RE-ZA",
                   "U-*34-SI", "A-RA", "TE-RI", "A-RI", "A-MA", "SI-PI-KI",
                   "DU-RE-ZA-SE"}
    R452_TIER2 = {"I-RA2", "*324-DI-RA", "PA-DE", "U-*325-ZA", "TE-TU", "SI-PI-KI"}
    R452_TIER3 = {"A-SE", "JA-SA", "U-*34-SI", "PA3-NI-NA", "TE-RI", "RE-ZA",
                  "A-RA", "A-RI"}

    print("=== doc-freq for R446 opaque set (re-verified) ===")
    for t in sorted(R446_OPAQUE, key=lambda x: -doc_freq.get(x, 0)):
        df = doc_freq.get(t, 0)
        of = occ_freq.get(t, 0)
        in3 = "Y" if t in {x for x in rec3} else ("2" if df == 2 else "n")
        tag = ("TIER2" if t in R452_TIER2 else "TIER3" if t in R452_TIER3 else "n/a")
        print(f"  {t:<14} docfreq={df:<3} occ={of:<3} >=3?{in3:<2} R452={tag:<6} "
              f"sites={dict(type_sites.get(t, {}))} supp={dict(type_supports.get(t, {}))}")
    print()
    # any R446 opaque token whose doc-freq we compute < 3 (mismatch alert)
    mism = [t for t in R446_OPAQUE if doc_freq.get(t, 0) < 3]
    print("R446-opaque tokens with my doc-freq<3 (NB R446 counts OCCURRENCES, "
          "not docs):", mism)
    print()

    print("=== TOP candidate multi-sign types doc-freq>=3 (for context) ===")
    for t in rec3:
        print(f"  {t:<16} docfreq={doc_freq[t]:<3} occ={occ_freq[t]:<3} "
              f"sites={dict(type_sites[t])}")


if __name__ == "__main__":
    main()
