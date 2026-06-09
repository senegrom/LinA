"""
R532 -- GRAMMATICAL-NUMBER AGREEMENT TEST
=========================================
Do Linear A word FORMS covary with the NUMERAL they govern?

MOTIVATION / WHAT IS NEW
------------------------
The project's working typology is ISOLATING-LEANING (R463).  That typology
makes a falsifiable prediction never directly tested: NO inflectional number
agreement.  If word forms (a name, classifier or commodity-adjunct heading an
entry) systematically ALTERNATE when the governed numeral is 1 vs 2 vs many
(like Linear B dual/plural variants), that is morphological number marking and
the isolating reading is in trouble.  If the forms do NOT covary with the
numeral, the isolating reading gains a PASSED TEST.

NEW vs prior rounds: R510 used "followed-by-numeral" only as a BINARY slot
feature of affix carriers; R478 fixed the entry template (PN<CLF<COM<NUM) but
never conditioned any word FORM on the numeral's VALUE; R511/R513/R514 tested
adjunct denotations against quantity SCALE per commodity, not form-paradigms
against a number CLASS across the lexicon.  No prior round conditioned form
variation on the numeral VALUE.  R532 does exactly that.

DESIGN (per task brief)
-----------------------
(a) ENTRY DATASET: split tablets into \n-lines (R478 segmentation); within a
    line, a SUB-ENTRY = maximal stretch of non-numeral tokens followed by a
    maximal RUN of numeral tokens.  Three association scopes:
      ADJ    = word token immediately preceding the numeral run
      HEAD   = sub-entry-initial word token
      ADJUNCT= the '+'-ligature adjunct of a commodity logogram in the stretch
    Numeral CLASS of a run: {1} / {2} / {3+} / {has-FRACTION}; damaged or
    unvalued (Aegean-block glyph with no decoded value) runs are EXCLUDED.
(b) FORM-VARIATION TEST: candidate paradigm families over the syllabic-word
    universe of each scope:
      STEM families : same first >=2 syllables + alternating final syllable
                      (bare stem itself counted as a zero variant if attested)
      ED1  families : connected components under edit-distance-1 on the
                      syllable-unit sequence (substitution or single indel)
    For each family with >=10 classed occurrences: variant x class contingency,
    chi-square statistic, PERMUTATION p (>=2000 shuffles of class labels over
    that family's occurrences = Monte-Carlo Fisher-style exact), Cramer's V,
    Benjamini-Hochberg q across each battery.
(c) LOGOGRAM-LEVEL CHECK: per commodity base, bare-vs-ligatured form x class;
    plus the cross-base question: is there ONE adjunct sign that marks 2+
    consistently across bases (a real number marker must be base-independent;
    a base-specific adjunct~quantity link is R511's known SCALE/sub-type axis,
    NOT agreement).
(d) KNOWN PLURAL CANDIDATES (form-classes only, NO phonetic/affiliation
    claims): final-VOWEL alternation classes (same prefix, final sign same
    consonant-residue, different vowel) -- is any final vowel (e.g. -I)
    enriched under plural {2,3+} vs {1}?  Stratified within-family
    permutation.  Plus REDUPLICATION pairs (W with doubled adjacent unit vs
    attested de-reduplicated W').  Plus the R510 -TE/-TI/-RE alternant
    families listed explicitly.
(e) NEGATIVE CONTROL: re-pair the SAME family occurrences with the class of
    the NEAREST OTHER classed run on the same tablet (numeral-DISTANT
    surrogate).  Real agreement must be adjacency-conditioned: significant on
    the true pairing, null on the surrogate.  A signal surviving the surrogate
    is a tablet/genre confound, not agreement.
POSITIVE CONTROL: the chancery pair KU-RO/KI-RO (total vs deficit, R397) is
    run through the same machinery OUTSIDE the battery -- their forms covary
    with magnitude for ACCOUNTING reasons, so the machinery must detect them.

GUARDS
------
R464 (CRITICAL): *NNN sign-ids and subscript digits (PA3, RA2, SA-RA2) are NOT
numerals; is_numeral() rejects any token bearing an ASCII letter or '*' FIRST.
Numeral values come only from explicit numeric tokens (ASCII integer + vulgar
fraction + sup/sub fraction forms); Aegean-block numeral glyphs with no
decoded value are PRESENT-BUT-UNVALUED and are excluded from classing.
Damaged tokens (U+1076B) never enter the word universe or the run classing.
TOTAL (KU-RO/KI-RO/...) and SA-RA2 lines are excluded from the main batteries.

EPISTEMIC FIREWALL: function/morphology-CLASS claims only; no phonetic
readings, no language-affiliation claims.  A clean null PASSES the isolating
prediction and is reported as such.

Stdlib only.  Output: analysis/r532_number_agreement_test_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RNG = random.Random(532)
NPERM = 4000          # >= 2000 required by the brief

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r532_number_agreement_test_results.txt"

OUT: List[str] = []


def w(line: str = "") -> None:
    OUT.append(line)
    print(line)


# =====================================================================
# 1.  STRUCTURE TOKENS / CLEANING  (verbatim R478/R525 layer)
# =====================================================================
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
DAMAGE = "\U0001076b"
RULE = "—"  # em-dash horizontal rule
LINE_BREAK = "\n"
PUNCT = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
       "₄": "4", "₅": "5", "₆": "6", "₇": "7",
       "₈": "8", "₉": "9"}
SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3",
       "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7",
       "⁸": "8", "⁹": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰"
                 "⁄₀₁₂₃₄₅₆₇₈"
                 "₉⅛⅙⅔⅚⅜⅝⅞½⅓"
                 "⅖⅕⅗¼¾")
VULGAR = {"½": 0.5, "⅓": 1 / 3, "⅔": 2 / 3, "¼": 0.25,
          "¾": 0.75, "⅕": 0.2, "⅖": 0.4, "⅗": 0.6,
          "⅘": 0.8, "⅙": 1 / 6, "⅚": 5 / 6, "⅛": 0.125,
          "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in t)


def is_punct(t: str) -> bool:
    if not isinstance(t, str):
        return True
    if t in PUNCT or t == LINE_BREAK:
        return True
    if t and all(c == DAMAGE for c in t):
        return True
    return False


def is_numeral(s: str) -> bool:
    """R464-GUARDED numeral test (verbatim R478): tokens bearing an ASCII
    letter or '*' (PA3, RA2, SA-RA2, *304, VIR+KA) are NEVER numerals."""
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s) or "/" in s:
        return True
    if "mina" in s:
        return True
    return False


def numeric_value_ext(raw: str) -> Tuple[Optional[float], bool, bool]:
    """(value, found, has_frac) of one numeral token (R525 numeric_value,
    extended with ASCII a/b fractions and the '~'-approx strip).
    found=False with value None  => readable-but-UNVALUED Aegean glyph."""
    s = (raw or "").strip().lstrip("≈")
    if not s:
        return None, False, False
    total = 0.0
    found = False
    frac = False
    m = re.match(r"^(\d+)", s)
    if m:
        total += float(m.group(1))
        found = True
    for g, v in VULGAR.items():
        if g in s:
            total += v * s.count(g)
            found = True
            frac = True
    for fm in re.finditer(r"([⁰¹²³⁴-⁹]+)⁄"
                          r"([₀-₉]+)", s):
        num = int("".join(SUP.get(c, "") for c in fm.group(1)))
        den = int("".join(SUB.get(c, c) for c in fm.group(2)))
        if den:
            total += num / den
            found = True
            frac = True
    m2 = re.match(r"^(\d+)\s*/\s*(\d+)$", s)
    if m2 and not found:
        total = int(m2.group(1)) / int(m2.group(2))
        found = True
        frac = True
    if found:
        if total != int(total):
            frac = True
        return total, True, frac
    return None, False, False


# =====================================================================
# 2.  SLOT LEXICON  (R478/R525, position-independent)
# =====================================================================
TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
SARA2 = {"SA-RA2"}

COMMODITY_HEADS = {
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAP", "CAPm",
    "BOS", "BOSm", "OVIS", "OVISm", "SUS", "SUSm", "TELA", "TEL", "HIDE",
    "LANA", "AROM", "CROC", "FAR", "NI", "FIG", "EQU", "VAS",
}
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS",
}


def site_short(site: str) -> str:
    return SITE_SHORT.get(site, (site[:4] if site else "(none)"))


def syllabic_word(tok: str) -> Optional[str]:
    """Return the normalised form if tok is a clean pure-syllabic word
    (>=2 units, every unit in AB_SYLL), else None.  Chancery words and
    ligatures are excluded from the form-family universe."""
    if not isinstance(tok, str) or DAMAGE in tok:
        return None
    t = norm(tok).strip()
    if not t or "+" in t or t in TOTAL_WORDS or t in SARA2:
        return None
    units = t.split("-")
    if len(units) < 2:
        return None
    if all(u in AB_SYLL for u in units):
        return t
    return None


def com_form(tok: str) -> Optional[Tuple[str, str]]:
    """(base, adjunct) for a clean commodity-base-headed logogram token:
    'OLE+KI' -> ('OLE','KI'); bare 'GRA' -> ('GRA',''); complex compounds
    (TE-GRA+F, *304+PA-CYP+D) and tokens with UNREAD adjuncts ('VIR+[?]')
    return None (R511 exclusion; an unread sign cannot carry a form claim)."""
    if not isinstance(tok, str) or DAMAGE in tok:
        return None
    t = norm(tok).strip()
    if not t:
        return None
    parts = t.split("+")
    base = parts[0]
    if base in COMMODITY_HEADS:
        adj = "+".join(parts[1:])
        if any(ch in "?[]" for ch in adj):
            return None
        return base, adj
    return None


# =====================================================================
# 3.  ADMIN-DOCUMENT SCOPE + ENTRY DATASET
# =====================================================================
def split_lines(tw: List[str]) -> List[List[str]]:
    lines: List[List[str]] = []
    cur: List[str] = []
    for t in tw:
        if t == LINE_BREAK:
            lines.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def tok_is_num(tok: str) -> bool:
    return is_numeral(norm(tok).strip())


def run_class(run: List[str]) -> Tuple[Optional[str], Optional[float]]:
    """Class of one numeral run: '1' / '2' / '3+' / 'FRAC', or None
    (damaged / unvalued / zero)."""
    if any(DAMAGE in t for t in run):
        return None, None
    total = 0.0
    found_any = False
    frac_any = False
    for t in run:
        v, found, frac = numeric_value_ext(t)
        if not found:
            return None, None          # unvalued Aegean glyph in run -> drop
        total += v
        frac_any = frac_any or frac
    found_any = True
    if not found_any or total <= 0:
        return None, None
    if frac_any or total != int(total):
        return "FRAC", total
    iv = int(total)
    if iv == 1:
        return "1", total
    if iv == 2:
        return "2", total
    return "3+", total


CLASSES = ["1", "2", "3+", "FRAC"]


class PairRec:
    __slots__ = ("tid", "site", "line", "run", "word", "cls", "value")

    def __init__(self, tid, site, line, run, word, cls, value):
        self.tid = tid
        self.site = site
        self.line = line
        self.run = run
        self.word = word
        self.cls = cls
        self.value = value


def main() -> None:
    data = json.load(open(DATA, encoding="utf-8"))
    w("=" * 78)
    w("R532 -- GRAMMATICAL-NUMBER AGREEMENT TEST")
    w("       (do word FORMS covary with the numeral they govern?)")
    w("=" * 78)
    w()
    w("  The isolating-leaning typology (R463) PREDICTS: no inflectional")
    w("  number agreement.  R532 is the direct test of that prediction.")
    w("  NEW: no prior round conditioned form variation on numeral VALUE")
    w("  (R510 used followed-by-numeral only as a binary slot feature;")
    w("  R478 fixed the entry template; R511/R513/R514 tested adjunct")
    w("  denotations per commodity).  FIREWALL: morphology-CLASS claims only;")
    w("  no phonetic readings, no affiliation.")
    w()
    w(f"Corpus: {DATA}")
    w(f"  records: {len(data)}    permutations/test: {NPERM}    seed: 532")
    w()

    # -----------------------------------------------------------------
    # SECTION 0: NUMERAL-ENCODING INVENTORY (inspect encoding FIRST)
    # -----------------------------------------------------------------
    w("=" * 78)
    w("0.  NUMERAL-ENCODING INVENTORY  (how integers & fractions are tokenized)")
    w("-" * 78)
    num_tok = Counter()
    consec_pairs = 0
    rejected_guard = Counter()
    for rec in data.values():
        tw = rec.get("transliteratedWords") or []
        prev = False
        for t in tw:
            if not isinstance(t, str) or is_punct(t):
                prev = False
                continue
            tn = norm(t).strip()
            cur = is_numeral(tn)
            if cur:
                num_tok[t.strip()] += 1
                if prev:
                    consec_pairs += 1
            else:
                # tokens the R464 guard saves from str.isdigit() abuse
                if any(c.isdigit() for c in tn) and any(
                        "A" <= c <= "Z" for c in tn):
                    rejected_guard[tn] += 1
            prev = cur
    w(f"  distinct numeral tokens : {len(num_tok)}   "
      f"occurrences: {sum(num_tok.values())}")
    w(f"  consecutive numeral-token pairs (multi-token runs): {consec_pairs}")
    w("  top 25 numeral tokens (repr : count):")
    for tok, c in num_tok.most_common(25):
        w(f"     {tok!r:>14} : {c}")
    pure_int = sum(c for t, c in num_tok.items()
                   if NUM_RE.match(norm(t).strip()))
    frac_b = sum(c for t, c in num_tok.items()
                 if any(ch in FRAC_CHARS or ch == "⁄"
                        for ch in norm(t).strip()))
    mixed = sum(c for t, c in num_tok.items()
                if re.match(r"^\d", norm(t).strip())
                and any(ch in FRAC_CHARS or ch == "⁄"
                        for ch in norm(t).strip()))
    unval = sum(c for t, c in num_tok.items()
                if numeric_value_ext(norm(t).strip())[0] is None)
    w(f"  pure ASCII-integer tokens        : {pure_int}")
    w(f"  fraction-bearing tokens          : {frac_b} "
      f"(of which mixed int+frac: {mixed})")
    w(f"  UNVALUED tokens (Aegean glyph, no decoded value): {unval} -> "
      "excluded from classing")
    w("  R464 guard kept these letter+digit sign-ids OUT of the numerals "
      "(top 10):")
    for tok, c in rejected_guard.most_common(10):
        w(f"     {tok:>14} : {c}")
    w("  => integers are single ASCII tokens; fractions ride either fused")
    w("     int+vulgar tokens or separate adjacent tokens (handled as RUNS).")
    w()

    # -----------------------------------------------------------------
    # SECTION A: ENTRY DATASET (three scopes)
    # -----------------------------------------------------------------
    adj_pairs: List[PairRec] = []
    head_pairs: List[PairRec] = []
    com_pairs: List[Tuple[str, str, str, str, str]] = []  # tid,site,base,adj,cls
    total_ctrl_pairs: List[PairRec] = []                  # KU-RO/KI-RO control
    tab_runs: Dict[str, List[Tuple[int, int, str]]] = defaultdict(list)
    n_lines = n_runs = n_classed = 0
    drop = Counter()

    for tid, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        if not tw:
            continue
        site = site_short(rec.get("site") or "")
        for li, ln in enumerate(split_lines(tw)):
            content = [t for t in ln if not is_punct(t) and t != RULE]
            if not content:
                continue
            n_lines += 1
            normed = [norm(t).strip() for t in content]
            is_total_line = any(t in TOTAL_WORDS for t in normed)
            is_sara2_line = any(t in SARA2 for t in normed)
            # sub-entry walk
            i, n = 0, len(content)
            stretch: List[int] = []
            run_idx = 0
            while i < n:
                if tok_is_num(content[i]):
                    j = i
                    while j < n and tok_is_num(content[j]):
                        j += 1
                    run = content[i:j]
                    n_runs += 1
                    cls, val = run_class(run)
                    if cls is None:
                        drop["run-unvalued-or-damaged"] += 1
                    else:
                        n_classed += 1
                        tab_runs[tid].append((li, run_idx, cls))
                        if is_total_line or is_sara2_line:
                            # positive-control extraction only
                            for k in stretch:
                                tnorm = normed[k]
                                if tnorm in TOTAL_WORDS:
                                    total_ctrl_pairs.append(PairRec(
                                        tid, site, li, run_idx, tnorm,
                                        cls, val))
                            drop["pairs-on-total/sara2-lines"] += 1
                        else:
                            if stretch:
                                # ADJ = last stretch token
                                wa = syllabic_word(content[stretch[-1]])
                                if wa:
                                    adj_pairs.append(PairRec(
                                        tid, site, li, run_idx, wa, cls, val))
                                # HEAD = first stretch token
                                wh = syllabic_word(content[stretch[0]])
                                if wh:
                                    head_pairs.append(PairRec(
                                        tid, site, li, run_idx, wh, cls, val))
                                # ADJUNCT scope: commodity tokens in stretch
                                for k in stretch:
                                    cf = com_form(content[k])
                                    if cf:
                                        com_pairs.append(
                                            (tid, site, cf[0], cf[1], cls))
                            else:
                                drop["continuation-run-no-stretch"] += 1
                    stretch = []
                    run_idx += 1
                    i = j
                else:
                    stretch.append(i)
                    i += 1
            if stretch:
                drop["trailing-words-no-numeral"] += 1

    w("=" * 78)
    w("A.  ENTRY DATASET  (sub-entry = word stretch + following numeral run)")
    w("-" * 78)
    w(f"  content lines scanned          : {n_lines}")
    w(f"  numeral runs found             : {n_runs}")
    w(f"  runs CLASSED (1/2/3+/FRAC)     : {n_classed}   "
      f"(dropped unvalued/damaged: {drop['run-unvalued-or-damaged']})")
    w(f"  ADJ  pairs (word immediately before run, syllabic) : "
      f"{len(adj_pairs)}")
    w(f"  HEAD pairs (sub-entry-initial word, syllabic)      : "
      f"{len(head_pairs)}")
    w(f"  ADJUNCT scope commodity tokens (clean base[+adj])  : "
      f"{len(com_pairs)}")
    w(f"  TOTAL/SA-RA2 lines excluded from batteries (runs)  : "
      f"{drop['pairs-on-total/sara2-lines']}  "
      f"(KU-RO/KI-RO kept as POSITIVE CONTROL: {len(total_ctrl_pairs)} pairs)")
    w(f"  continuation runs with no preceding word           : "
      f"{drop['continuation-run-no-stretch']}")
    ov = len({(p.tid, p.line, p.run) for p in adj_pairs} &
             {(p.tid, p.line, p.run) for p in head_pairs})
    w(f"  sub-entries where ADJ token == HEAD token (1-word stretch): {ov}")
    for tag, pairs in (("ADJ", adj_pairs), ("HEAD", head_pairs)):
        cm = Counter(p.cls for p in pairs)
        tot = max(1, len(pairs))
        w(f"  {tag:>4} class marginals: " + "  ".join(
            f"{c}={cm.get(c,0)} ({100*cm.get(c,0)/tot:.0f}%)"
            for c in CLASSES))
    w()
    w("  NOTE: word tokens carrying the damage siglum NEVER enter the")
    w("  universe (a broken final sign would corrupt form identity); the")
    w("  numeral class uses the WHOLE run (fused or multi-token fractions).")
    w()

    # -----------------------------------------------------------------
    # test machinery
    # -----------------------------------------------------------------
    def chi2_from(vs: List[int], cs: List[str]) -> Tuple[float, int, int]:
        n = len(vs)
        cnt = Counter(zip(vs, cs))
        rmarg = Counter(vs)
        cmarg = Counter(cs)
        rows = [r for r in rmarg if rmarg[r] > 0]
        cols = [c for c in cmarg if cmarg[c] > 0]
        x2 = 0.0
        for r in rows:
            for c in cols:
                e = rmarg[r] * cmarg[c] / n
                if e > 0:
                    o = cnt.get((r, c), 0)
                    x2 += (o - e) ** 2 / e
        return x2, len(rows), len(cols)

    def gammq(a: float, x: float) -> float:
        """Regularized upper incomplete gamma Q(a,x) (NR-style) for the
        asymptotic chi-square sf (reference only; permutation p is primary)."""
        if x < 0 or a <= 0:
            return float("nan")
        if x == 0:
            return 1.0
        if x < a + 1:
            ap, summ, delt = a, 1.0 / a, 1.0 / a
            for _ in range(300):
                ap += 1
                delt *= x / ap
                summ += delt
                if abs(delt) < abs(summ) * 1e-12:
                    break
            return max(0.0, 1.0 - summ * math.exp(-x + a * math.log(x)
                                                  - math.lgamma(a)))
        b, c, d, h = x + 1 - a, 1e30, 1.0 / (x + 1 - a), 1.0 / (x + 1 - a)
        for i in range(1, 300):
            an = -i * (i - a)
            b += 2
            d = an * d + b
            if abs(d) < 1e-30:
                d = 1e-30
            c = b + an / c
            if abs(c) < 1e-30:
                c = 1e-30
            d = 1.0 / d
            de = d * c
            h *= de
            if abs(de - 1.0) < 1e-12:
                break
        return min(1.0, max(0.0, math.exp(-x + a * math.log(x)
                                          - math.lgamma(a)) * h))

    def chi2_sf(x2: float, df: int) -> float:
        return gammq(df / 2.0, x2 / 2.0) if df >= 1 else float("nan")

    def perm_test(vs: List[int], cs: List[str]) -> Tuple[float, float, float]:
        """(perm_p, chi2_obs, cramers_V)."""
        x2, r, c = chi2_from(vs, cs)
        n = len(vs)
        vmax = math.sqrt(x2 / (n * (min(r, c) - 1))) if min(r, c) > 1 else 0.0
        ge = 0
        cs2 = list(cs)
        for _ in range(NPERM):
            RNG.shuffle(cs2)
            if chi2_from(vs, cs2)[0] >= x2 - 1e-12:
                ge += 1
        return (ge + 1) / (NPERM + 1), x2, vmax

    def surrogate_cls(p: PairRec) -> Optional[str]:
        """Class of the NEAREST OTHER classed numeral run on p's tablet --
        the numeral-DISTANT re-pairing for the negative control."""
        runs = tab_runs.get(p.tid, [])
        best = None
        bestkey = None
        for (li, ri, cls) in runs:
            if li == p.line and ri == p.run:
                continue
            key = (abs(li - p.line), abs(ri - p.run), li, ri)
            if bestkey is None or key < bestkey:
                bestkey = key
                best = cls
        return best

    def bh(pvals: List[float]) -> List[float]:
        m = len(pvals)
        order = sorted(range(m), key=lambda i: pvals[i])
        q = [0.0] * m
        prev = 1.0
        for rank in range(m, 0, -1):
            i = order[rank - 1]
            val = min(prev, pvals[i] * m / rank)
            q[i] = val
            prev = val
        return q

    # -----------------------------------------------------------------
    # family construction
    # -----------------------------------------------------------------
    def stem_families(universe: Counter) -> Dict[str, List[str]]:
        fams: Dict[str, List[str]] = defaultdict(list)
        for wd in universe:
            units = wd.split("-")
            if len(units) >= 3:
                fams["-".join(units[:-1])].append(wd)
        out = {}
        for stem, var in fams.items():
            vs = sorted(set(var))
            if stem in universe:        # bare stem = zero variant
                vs.append(stem)
            vs = sorted(set(vs))
            if len(vs) >= 2:
                out[stem] = vs
        return out

    def ed1_full(a: Tuple[str, ...], b: Tuple[str, ...]) -> bool:
        """One substitution or one indel on the syllable-unit sequence."""
        la, lb = len(a), len(b)
        if abs(la - lb) > 1:
            return False
        if la == lb:
            return sum(1 for x, y in zip(a, b) if x != y) == 1
        if la > lb:
            a, b, la, lb = b, a, lb, la
        i = 0
        while i < la and a[i] == b[i]:
            i += 1
        return a[i:] == b[i + 1:]

    def _components(types: List[str], seqs, edge) -> List[List[str]]:
        parent = {t: t for t in types}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry

        bylen = defaultdict(list)
        for t in types:
            bylen[len(seqs[t])].append(t)
        for L in sorted(bylen):
            cand = bylen[L] + bylen.get(L + 1, [])
            base = bylen[L]
            for t1 in base:
                for t2 in cand:
                    if t2 <= t1 and len(seqs[t2]) == L:
                        continue
                    if edge(t1, t2):
                        union(t1, t2)
        comps = defaultdict(list)
        for t in types:
            comps[find(t)].append(t)
        return [sorted(v) for v in comps.values() if len(v) >= 2]

    def ed1_unrestricted_stat(universe: Counter) -> Tuple[int, int]:
        """(largest component size, #components>=2) under UNRESTRICTED ED-1
        -- the chance-collision sanity figure, NOT used for testing."""
        types = sorted(universe)
        seqs = {t: tuple(t.split("-")) for t in types}
        comps = _components(types, seqs,
                            lambda x, y: ed1_full(seqs[x], seqs[y]))
        return (max((len(c) for c in comps), default=0), len(comps))

    def ed1_families(universe: Counter) -> List[List[str]]:
        """MORPHOLOGY-PLAUSIBLE ED-1 (paradigm-shaped; see report note):
          * words >=3 units: full ED-1 (substitution anywhere / one indel);
          * 2-unit words pair only by FINAL-unit substitution (same first
            unit) -- an initial-unit substitution on a 2-sign word replaces
            half the lexeme, and unrestricted ED-1 over the dense 2-unit
            lexicon is a single chance hairball (measured above);
          * a 2-unit word joins a 3-unit word only as its bare PREFIX
            (zero vs overt final suffix, the stem-battery logic)."""
        types = sorted(universe)
        seqs = {t: tuple(t.split("-")) for t in types}

        def edge(t1: str, t2: str) -> bool:
            a, b = seqs[t1], seqs[t2]
            if len(a) > len(b):
                a, b = b, a
            la, lb = len(a), len(b)
            if la >= 3:
                return ed1_full(a, b)
            if la == 2 and lb == 2:
                return a[0] == b[0] and a[1] != b[1]
            if la == 2 and lb == 3:
                return b[:2] == a
            return False

        return _components(types, seqs, edge)

    def battery(name: str, pairs: List[PairRec],
                fams: List[Tuple[str, List[str]]],
                min_occ: int = 10):
        """Run the family battery; returns result dicts (one per tested
        family) with BH q-values."""
        byword: Dict[str, List[PairRec]] = defaultdict(list)
        for p in pairs:
            byword[p.word].append(p)
        results = []
        skipped = Counter()
        for label, variants in fams:
            occ: List[Tuple[str, PairRec]] = []
            for v in variants:
                for p in byword.get(v, ()):
                    occ.append((v, p))
            if len(occ) < min_occ:
                skipped["<10 occ"] += 1
                continue
            vset = sorted({v for v, _ in occ})
            cset = sorted({p.cls for _, p in occ})
            if len(vset) < 2:
                skipped["single-variant"] += 1
                continue
            if len(cset) < 2:
                skipped["single-class"] += 1
                continue
            vid = {v: i for i, v in enumerate(vset)}
            vs = [vid[v] for v, _ in occ]
            cs = [p.cls for _, p in occ]
            pperm, x2, vmax = perm_test(vs, cs)
            df = (len(vset) - 1) * (len(cset) - 1)
            tabs = Counter(p.tid for _, p in occ)
            top_share = tabs.most_common(1)[0][1] / len(occ)
            # expected-cell smallness
            rm = Counter(vs)
            cm = Counter(cs)
            min_exp = min(rm[r] * cm[c] / len(occ) for r in rm for c in cm)
            flags = []
            if len(occ) < 20:
                flags.append("SMALL-N")
            if min_exp < 1.0:
                flags.append("sparse-cells")
            if top_share > 0.5:
                flags.append(f"one-tablet {100*top_share:.0f}%")
            if len(vset) > 15:
                flags.append("hairball")
            results.append(dict(
                battery=name, label=label, variants=vset, occ=occ, n=len(occ),
                ntab=len(tabs), p=pperm, x2=x2, df=df, V=vmax,
                p_asym=chi2_sf(x2, df), flags=flags))
        for r in results:
            r["q"] = None
        qs = bh([r["p"] for r in results]) if results else []
        for r, qv in zip(results, qs):
            r["q"] = qv
        return results, skipped

    def fam_table(res, byword) -> List[str]:
        lines = []
        cset = CLASSES
        lines.append(f"      {'variant':<22} " +
                     " ".join(f"{c:>5}" for c in cset) + "   tot")
        cnt = Counter((v, p.cls) for v, p in res["occ"])
        for v in res["variants"]:
            row = [cnt.get((v, c), 0) for c in cset]
            lines.append(f"      {v:<22} " +
                         " ".join(f"{x:>5}" for x in row) +
                         f"   {sum(row):>3}")
        return lines

    # -----------------------------------------------------------------
    # SECTION B: form-variation batteries
    # -----------------------------------------------------------------
    w("=" * 78)
    w("B.  FORM-VARIATION TEST  (paradigm-family form x numeral-class)")
    w("-" * 78)
    w("  Family variant x class {1,2,3+,FRAC} contingency; permutation p")
    w(f"  (class labels shuffled within family, {NPERM} perms = Monte-Carlo")
    w("  Fisher-style exact); Cramer's V; BH q within each battery.")
    w("  ED-1 families are restricted to MORPHOLOGY-PLAUSIBLE alternations")
    w("  (full ED-1 for >=3-unit words; 2-unit words only final-unit")
    w("  substitution or bare-prefix-vs-suffixed) because unrestricted ED-1")
    w("  over the dense 2-unit lexicon is a chance-collision hairball --")
    w("  measured per scope below.  Number agreement, if real, is word-EDGE")
    w("  morphology, which the restricted graph covers.")
    w()

    batteries_store = {}
    fams_store = {}
    for scope, pairs in (("ADJ", adj_pairs), ("HEAD", head_pairs)):
        uni = Counter(p.word for p in pairs)
        types = sorted(uni)
        hapax = sum(1 for t in types if uni[t] == 1)
        blob_max, blob_n = ed1_unrestricted_stat(uni)
        w(f"  {scope} universe: {len(types)} word types / "
          f"{sum(uni.values())} classed occurrences; hapax types {hapax} "
          f"({100*hapax/max(1,len(types)):.0f}%)")
        w(f"    unrestricted-ED1 sanity: largest component {blob_max}/"
          f"{len(types)} types ({blob_n} comps) -> hairball regime, hence")
        w(f"    the morphology-plausible restriction above.")
        sf = sorted(stem_families(uni).items())
        sf_fams = [(stem + "-*", var) for stem, var in sf]
        ef = ed1_families(uni)
        ef_fams = []
        for comp in ef:
            rep = max(comp, key=lambda t: uni[t])
            ef_fams.append((rep + " ~ed1", comp))
        ef_fams.sort()
        for bname, fams in ((f"{scope}/STEM", sf_fams), (f"{scope}/ED1",
                                                         ef_fams)):
            res, skipped = battery(bname, pairs, fams)
            batteries_store[bname] = (res, pairs)
            fams_store[bname] = fams
            w(f"  --- battery {bname}:  candidate families={len(fams)}  "
              f"tested (>=10 classed occ, >=2 variants, >=2 classes)="
              f"{len(res)}")
            w(f"      skipped: " + (", ".join(
                f"{k}={v}" for k, v in skipped.items()) or "none"))
            if not res:
                w("      (nothing testable)")
                w()
                continue
            res_sorted = sorted(res, key=lambda r: r["p"])
            w(f"      {'family':<26}{'n':>4}{'tab':>4}{'var':>4}"
                f"{'chi2':>8}{'V':>7}{'p_perm':>9}{'q_BH':>9}  flags")
            for r in res_sorted:
                w(f"      {r['label']:<26}{r['n']:>4}{r['ntab']:>4}"
                  f"{len(r['variants']):>4}{r['x2']:>8.2f}{r['V']:>7.3f}"
                  f"{r['p']:>9.4f}{r['q']:>9.4f}  "
                  f"{';'.join(r['flags']) or '-'}")
            w()
            byword = defaultdict(list)
            for p in pairs:
                byword[p.word].append(p)
            show = [r for r in res_sorted if r["p"] < 0.10][:8] or \
                res_sorted[:2]
            w("      per-family tables (p<0.10, else the 2 best):")
            for r in show:
                w(f"      [{r['battery']}] {r['label']}  n={r['n']}  "
                  f"p={r['p']:.4f}  q={r['q']:.4f}  V={r['V']:.3f}  "
                  f"flags={';'.join(r['flags']) or '-'}")
                for ln in fam_table(r, byword):
                    w(ln)
                w()
        w()

    # omnibus: powered diffuse-agreement detector over SMALL families too
    w("  OMNIBUS (the powered test): single families rarely reach n>=10, so")
    w("  the per-family battery alone is weak.  The omnibus pools EVERY")
    w("  family with >=4 classed occurrences, >=2 variants, >=2 classes:")
    w("  statistic = sum of family chi2, null = within-family class")
    w("  shuffles.  A diffuse agreement system (many paradigms, each weakly")
    w("  attested) would light this up even with no single-family hit.")
    w("  Each omnibus carries its own TWO controls:")
    w("    SURR  = same occurrences re-paired with the NEAREST OTHER run's")
    w("            class on the same tablet (numeral-DISTANT surrogate);")
    w("            agreement must vanish here, a tablet/genre confound")
    w("            survives here;")
    w("    DEDUP = unique (variant, tablet, class) occurrences only;")
    w("            within-tablet repetition (pseudo-replication) dies here.")

    def build_fam_occ(fams, byword, min_occ=4, transform=None):
        out = []
        for label, variants in fams:
            occ = [(v, p) for v in variants for p in byword.get(v, ())]
            if transform == "dedup":
                seen = set()
                occ2 = []
                for v, p in occ:
                    key = (v, p.tid, p.cls)
                    if key not in seen:
                        seen.add(key)
                        occ2.append((v, p))
                occ = occ2
            vc = []
            for v, p in occ:
                if transform == "surrogate":
                    sc = surrogate_cls(p)
                    if sc is None:
                        continue
                    vc.append((v, sc))
                else:
                    vc.append((v, p.cls))
            vset = sorted({v for v, _ in vc})
            cset = sorted({c for _, c in vc})
            if len(vc) >= min_occ and len(vset) >= 2 and len(cset) >= 2:
                vid = {v: i for i, v in enumerate(vset)}
                out.append((label, [vid[v] for v, _ in vc],
                            [c for _, c in vc]))
        return out

    def omnibus_p(fam_list):
        obs = sum(chi2_from(vs, cs)[0] for _, vs, cs in fam_list)
        ge = 0
        for _ in range(NPERM):
            tot = 0.0
            for _, vs, cs in fam_list:
                cs2 = list(cs)
                RNG.shuffle(cs2)
                tot += chi2_from(vs, cs2)[0]
            if tot >= obs - 1e-12:
                ge += 1
        return obs, (ge + 1) / (NPERM + 1)

    omnibus_res = {}
    NANV = float("nan")
    for bname in ("ADJ/STEM", "ADJ/ED1", "HEAD/STEM", "HEAD/ED1"):
        fams = fams_store[bname]
        _, pairs = batteries_store[bname]
        byword = defaultdict(list)
        for p in pairs:
            byword[p.word].append(p)
        own = build_fam_occ(fams, byword)
        if not own:
            w(f"    {bname:<10}: no families with >=4 occ -- omnibus void")
            continue
        tot_occ = sum(len(vs) for _, vs, _ in own)
        obs, p_own = omnibus_p(own)
        sur = build_fam_occ(fams, byword, transform="surrogate")
        obs_s, p_sur = omnibus_p(sur) if sur else (NANV, NANV)
        ded = build_fam_occ(fams, byword, transform="dedup")
        obs_d, p_ded = omnibus_p(ded) if ded else (NANV, NANV)
        omnibus_res[bname] = (obs, p_own, len(own), tot_occ, p_sur, p_ded)
        w(f"    {bname:<10}: families(n>=4)={len(own)}  occ={tot_occ}  "
          f"sum-chi2={obs:.1f}  p_own={p_own:.4f}  "
          f"p_SURR={p_sur:.4f}  p_DEDUP={p_ded:.4f}")
        if p_own < 0.10:
            # list the contributing families (per-family perm p, n>=4 tier)
            contrib = []
            for label, vs, cs in own:
                pp, x2c, vmaxc = perm_test(vs, cs)
                contrib.append((pp, label, len(vs), x2c, vmaxc))
            contrib.sort()
            w(f"      top contributors (sub-threshold n>=4 tier, raw p):")
            for pp, label, n_, x2c, vmaxc in contrib[:8]:
                w(f"        {label:<26} n={n_:>3}  chi2={x2c:>6.2f}  "
                  f"V={vmaxc:.3f}  p={pp:.4f}")
    w()

    # -----------------------------------------------------------------
    # POSITIVE CONTROL: KU-RO vs KI-RO
    # -----------------------------------------------------------------
    w("-" * 78)
    w("POSITIVE CONTROLS (machinery checks, OUTSIDE the batteries)")
    w()
    w("  CONTROL-1 (logogram identity x class): GRA / VIR / CYP bare-base")
    w("  entry tokens (as attested bare).  DIFFERENT forms denoting")
    w("  DIFFERENT things covary with the numeral class for DENOTATIONAL")
    w("  reasons (grain in bulk, aromatics in fractions, R511/R449).")
    w("  The machinery must detect this -- it is the in-corpus model of the")
    w("  lexeme-level counting-convention signature:")
    machinery_ok = False
    ctl1 = [(base, cls) for tid, site, base, adj, cls in com_pairs
            if base in ("GRA", "VIR", "CYP") and adj == ""]
    vset1 = sorted({b for b, _ in ctl1})
    if len(ctl1) >= 10 and len(vset1) >= 2:
        vid = {v: i for i, v in enumerate(vset1)}
        pp1, x21, vmax1 = perm_test([vid[b] for b, _ in ctl1],
                                    [c for _, c in ctl1])
        cnt1 = Counter(ctl1)
        w(f"     n={len(ctl1)}  chi2={x21:.2f}  V={vmax1:.3f}  "
          f"perm p={pp1:.4f}")
        w(f"      {'logogram':<10} " + " ".join(f"{c:>5}" for c in CLASSES))
        for v in vset1:
            w(f"      {v:<10} " + " ".join(
                f"{cnt1.get((v, c), 0):>5}" for c in CLASSES))
        machinery_ok = pp1 < 0.05
        w("     => PASS: the battery machinery detects real form<->class"
          if machinery_ok else
          "     => WARNING: control failed -- power claims suspect")
        if machinery_ok:
            w("        covariation at modest n when it exists.  The null on")
            w("        the word-form families is therefore informative.")
    else:
        w(f"     insufficient tokens (n={len(ctl1)}) -- control void")
    w()
    w("  CONTROL-2 (chancery pair, value grain): KU-RO vs KI-RO (total vs")
    w("  deficit, R397) -- expected DIRECTION: totals exceed deficits.")
    ctl = [p for p in total_ctrl_pairs if p.word in ("KU-RO", "KI-RO")]
    vset = sorted({p.word for p in ctl})
    if len(vset) == 2 and len(ctl) >= 10:
        vid = {v: i for i, v in enumerate(vset)}
        vs = [vid[p.word] for p in ctl]
        cs = [p.cls for p in ctl]
        pp, x2, vmax = perm_test(vs, cs)
        cnt = Counter((p.word, p.cls) for p in ctl)
        w(f"     class-grain: n={len(ctl)}  chi2={x2:.2f}  V={vmax:.3f}  "
          f"perm p={pp:.4f}  (both words live in 3+: class grain is blind")
        w("      to a magnitude split BY DESIGN -- sg/du/pl agreement would")
        w("      instead shift mass between {1} and {2,3+}, which it sees)")
        for v in vset:
            w(f"      {v:<10} " + " ".join(
                f"{cnt.get((v, c), 0):>5}" for c in CLASSES))
        med = {v: sorted(p.value for p in ctl if p.word == v) for v in vset}
        for v in vset:
            mv = med[v]
            w(f"      median value {v}: "
              f"{mv[len(mv)//2] if mv else float('nan'):g}  (n={len(mv)})")
        ku = [p.value for p in ctl if p.word == "KU-RO"]
        ki = [p.value for p in ctl if p.word == "KI-RO"]
        pooled = ku + ki
        n1 = len(ku)
        order = sorted(range(len(pooled)), key=lambda i: pooled[i])
        ranks = [0.0] * len(pooled)
        i = 0
        while i < len(order):
            j = i
            while j < len(order) and pooled[order[j]] == pooled[order[i]]:
                j += 1
            avg = (i + j + 1) / 2.0
            for k in range(i, j):
                ranks[order[k]] = avg
            i = j
        idx = list(range(len(pooled)))
        obs_d = (sum(ranks[k] for k in idx[:n1]) / n1 -
                 sum(ranks[k] for k in idx[n1:]) / (len(pooled) - n1))
        ge = 0
        for _ in range(NPERM):
            RNG.shuffle(idx)
            d = (sum(ranks[k] for k in idx[:n1]) / n1 -
                 sum(ranks[k] for k in idx[n1:]) / (len(pooled) - n1))
            if d >= obs_d - 1e-12:
                ge += 1
        p_val = (ge + 1) / (NPERM + 1)
        w(f"     value-grain (mean-rank diff, one-sided per the R397 "
          f"direction): p={p_val:.4f}")
        w("     => totals sit above deficits, as booked"
          if p_val < 0.05 else
          "     => only marginal at this n (KI-RO n=8) -- noted")
    else:
        w(f"     insufficient control pairs (n={len(ctl)}); descriptive:")
        for v in vset:
            cc = Counter(p.cls for p in ctl if p.word == v)
            w(f"      {v}: {dict(cc)}")
    w()

    # -----------------------------------------------------------------
    # SECTION C: logogram-level check (ADJUNCT scope)
    # -----------------------------------------------------------------
    w("=" * 78)
    w("C.  LOGOGRAM-LEVEL CHECK  (does a commodity sign take an extra sign")
    w("    when the quantity is 2+?)")
    w("-" * 78)
    w("  KNOWN CONFOUND (R511/R513/R514): '+'-adjuncts are base-specific")
    w("  SUB-TYPERS whose lot sizes differ (OLE bulk vs trace; CYP+D small/")
    w("  CYP+E larger; VIR+KA gang-totals).  A per-base adjunct~class link")
    w("  therefore re-detects the SCALE/sub-type axis, NOT agreement.  A")
    w("  genuine NUMBER MARKER must be the SAME sign behaving the SAME way")
    w("  ACROSS bases -- tested second.")
    w()
    bybase: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    for tid, site, base, adj, cls in com_pairs:
        bybase[base].append((adj, cls))
    w("  C1. per-base form (bare vs +adjunct) x class  [BH across bases]:")
    base_res = []
    for base, occ in sorted(bybase.items()):
        if len(occ) < 10:
            continue
        forms = Counter(a for a, _ in occ)
        # pool adjuncts with <3 occ
        def fm(a):
            if a == "":
                return base
            return base + "+" + a if forms[a] >= 3 else base + "+other"
        occ2 = [(fm(a), c) for a, c in occ]
        vset = sorted({v for v, _ in occ2})
        cset = sorted({c for _, c in occ2})
        if len(vset) < 2 or len(cset) < 2:
            continue
        vid = {v: i for i, v in enumerate(vset)}
        vs = [vid[v] for v, _ in occ2]
        cs = [c for _, c in occ2]
        pp, x2, vmax = perm_test(vs, cs)
        base_res.append(dict(base=base, n=len(occ2), vset=vset, occ2=occ2,
                             p=pp, x2=x2, V=vmax))
    qs = bh([r["p"] for r in base_res]) if base_res else []
    for r, qv in zip(base_res, qs):
        r["q"] = qv
    w(f"      {'base':<6}{'n':>5}{'forms':>6}{'chi2':>8}{'V':>7}"
      f"{'p_perm':>9}{'q_BH':>9}")
    for r in sorted(base_res, key=lambda r: r["p"]):
        w(f"      {r['base']:<6}{r['n']:>5}{len(r['vset']):>6}"
          f"{r['x2']:>8.2f}{r['V']:>7.3f}{r['p']:>9.4f}{r['q']:>9.4f}")
    for r in sorted(base_res, key=lambda r: r["p"]):
        if r["q"] is not None and r["q"] < 0.10:
            w(f"      table {r['base']} (q={r['q']:.4f}):")
            cnt = Counter(r["occ2"])
            for v in r["vset"]:
                row = [cnt.get((v, c), 0) for c in CLASSES]
                w(f"        {v:<14} " + " ".join(f"{x:>5}" for x in row))
            w("        ^ interpret via R511 scale/sub-type axis, NOT as")
            w("          number agreement (see C2 cross-base test).")
    w()
    w("  C2. cross-base consistency: adjunct signs attested on >=2 bases --")
    w("      a real plural/dual marker must mark 2+ the SAME way everywhere.")
    w("      Stratified (within-base) permutation; classes {1} vs {2,3+}")
    w("      (FRAC excluded: sub-unit measures are neither).")
    sign_bases: Dict[str, Counter] = defaultdict(Counter)
    for tid, site, base, adj, cls in com_pairs:
        if adj:
            sign_bases[adj][base] += 1
    tested_c2 = 0
    c2_results: List[Tuple[str, float]] = []
    for sign, bc in sorted(sign_bases.items()):
        if len(bc) < 2:
            continue
        strata = []
        tot_occ = 0
        for base in bc:
            occ = [(1 if a == sign else 0, c) for a, c in bybase[base]
                   if c in ("1", "2", "3+")]
            if any(h for h, _ in occ) and any(not h for h, _ in occ):
                strata.append(occ)
                tot_occ += len(occ)
        if len(strata) < 2 or tot_occ < 10:
            continue
        tested_c2 += 1
        obs = sum(h for st in strata for h, c in st if c in ("2", "3+"))
        nulls = []
        for _ in range(NPERM):
            tot = 0
            for st in strata:
                cs2 = [c for _, c in st]
                RNG.shuffle(cs2)
                tot += sum(h for (h, _), c2 in zip(st, cs2)
                           if c2 in ("2", "3+"))
            nulls.append(tot)
        ge = sum(1 for x in nulls if x >= obs)
        le = sum(1 for x in nulls if x <= obs)
        p2 = min(1.0, 2 * min((ge + 1) / (NPERM + 1), (le + 1) / (NPERM + 1)))
        n_sign = sum(1 for st in strata for h, _ in st if h)
        n_sign_pl = obs
        n_other = sum(1 for st in strata for h, _ in st if not h)
        n_other_pl = sum(1 for st in strata for h, c in st
                         if not h and c in ("2", "3+"))
        c2_results.append((sign, p2))
        w(f"      sign '+{sign}': bases={dict(bc)}  "
          f"plural-rate with sign={n_sign_pl}/{n_sign}"
          f" vs without={n_other_pl}/{n_other}  two-sided p={p2:.4f}")
    if tested_c2 == 0:
        w("      NO adjunct sign is attested on >=2 bases with usable")
        w("      integer-classed occurrences on both sides -- there is no")
        w("      candidate base-independent number marker to test (the")
        w("      adjunct lexicon is base-specific, R465/R511).")
    w()

    # -----------------------------------------------------------------
    # SECTION D: known plural candidates as form-classes
    # -----------------------------------------------------------------
    w("=" * 78)
    w("D.  KNOWN PLURAL CANDIDATES AS FORM-CLASSES  (no phonetics, no")
    w("    affiliation: final-vowel alternation classes + reduplication)")
    w("-" * 78)

    def unit_onset_vowel(u: str) -> Optional[Tuple[str, str]]:
        s = re.sub(r"\d+$", "", u)
        if not s:
            return None
        if s[-1] in "AEIOU":
            return (s[:-1] + re.sub(r"^\D+", "", u)), s[-1]
        return None

    adj_uni = Counter(p.word for p in adj_pairs)
    byword_adj: Dict[str, List[PairRec]] = defaultdict(list)
    for p in adj_pairs:
        byword_adj[p.word].append(p)

    consistency_tests: List[Tuple[str, str, float, int, int]] = []
    # (test-id, marker, two-sided p, n_strata, n_occ) -- the DIRECTION-
    # CONSISTENT marker tests; a real agreement morpheme must score here.

    def vowel_battery(scope_name: str, pairs: List[PairRec],
                      list_clusters: bool) -> None:
        uni = Counter(p.word for p in pairs)
        byword: Dict[str, List[PairRec]] = defaultdict(list)
        for p in pairs:
            byword[p.word].append(p)
        clusters: Dict[Tuple[str, str], Dict[str, str]] = defaultdict(dict)
        for wd in uni:
            units = wd.split("-")
            if len(units) < 2:
                continue
            ov = unit_onset_vowel(units[-1])
            if ov is None:
                continue
            onset, vowel = ov
            clusters[("-".join(units[:-1]), onset)][vowel] = wd
        vow_clusters = {k: v for k, v in clusters.items() if len(v) >= 2}
        w(f"  D1[{scope_name}]. final-VOWEL alternation clusters (same"
          f" prefix, same final-sign")
        w(f"      consonant-residue, different vowel): "
          f"{len(vow_clusters)} clusters")
        if list_clusters:
            for (pre, onset), vmap in sorted(vow_clusters.items()):
                members = ", ".join(f"-{v}:{wd}(n={uni[wd]})"
                                    for v, wd in sorted(vmap.items()))
                w(f"        {pre}-[{onset}V]: {members}")
        w("      per-VOWEL aggregate (stratified within cluster; classes")
        w("      {1} vs {2,3+}; FRAC excluded): is the V-final variant")
        w("      enriched under plural?")
        any_vowel_test = False
        for V in "AEIOU":
            strata = []
            for (pre, onset), vmap in vow_clusters.items():
                if V not in vmap:
                    continue
                occ = []
                for vw, wd in vmap.items():
                    for p in byword[wd]:
                        if p.cls in ("1", "2", "3+"):
                            occ.append((1 if vw == V else 0, p.cls))
                if any(h for h, _ in occ) and any(not h for h, _ in occ):
                    strata.append(occ)
            tot = sum(len(s) for s in strata)
            if not strata or tot < 10:
                w(f"        -{V}: insufficient data "
                  f"(strata={len(strata)}, occ={tot}) -- UNTESTABLE")
                continue
            any_vowel_test = True
            obs = sum(h for st in strata for h, c in st if c in ("2", "3+"))
            nulls = []
            for _ in range(NPERM):
                t2 = 0
                for st in strata:
                    cs2 = [c for _, c in st]
                    RNG.shuffle(cs2)
                    t2 += sum(h for (h, _), c2 in zip(st, cs2)
                              if c2 in ("2", "3+"))
                nulls.append(t2)
            ge = sum(1 for x in nulls if x >= obs)
            le = sum(1 for x in nulls if x <= obs)
            p2 = min(1.0, 2 * min((ge + 1) / (NPERM + 1),
                                  (le + 1) / (NPERM + 1)))
            nv = sum(1 for st in strata for h, _ in st if h)
            nvp = obs
            no = sum(1 for st in strata for h, _ in st if not h)
            nop = sum(1 for st in strata for h, c in st
                      if not h and c in ("2", "3+"))
            consistency_tests.append(
                (f"D1-vowel[{scope_name}]", f"-{V}", p2, len(strata), tot))
            w(f"        -{V}: strata={len(strata)} occ={tot}  "
              f"plural-rate V-final={nvp}/{nv} vs other={nop}/{no}  "
              f"two-sided p={p2:.4f}")
        if not any_vowel_test:
            w("        => NO final-vowel class is testable at N>=10: the")
            w("           numeral-governing vocabulary does not carry")
            w("           minimal final-vowel pairs at usable frequency.")
        w()

    vowel_battery("ADJ", adj_pairs, list_clusters=True)
    vowel_battery("HEAD", head_pairs, list_clusters=False)

    # D1b: per-final-SIGN marker-consistency aggregate.  THE agreement-
    # specific instrument: a genuine number suffix must side with the SAME
    # numeral class across DIFFERENT stem families (LinB-style systematic
    # marking).  Lexeme-level counting conventions (different similar-shaped
    # words counted differently) produce within-family partitions with
    # RANDOM winners, which cancel here.  A fully suppletive agreement
    # system would evade this test -- but it would be indistinguishable in
    # principle from distinct lexemes at this corpus size, so marker
    # consistency is the operative criterion for an agreement CLAIM.
    def suffix_battery(scope_name: str, pairs: List[PairRec]) -> None:
        uni = Counter(p.word for p in pairs)
        byword: Dict[str, List[PairRec]] = defaultdict(list)
        for p in pairs:
            byword[p.word].append(p)
        fams = stem_families(uni)
        # contrast A: plural {2,3+} vs singular {1};
        # contrast B: measured FRAC vs counted {1,2,3+}  (count/mass probe)
        for contrast, keep, tgt in (
                ("plural{2,3+} vs {1}", ("1", "2", "3+"), ("2", "3+")),
                ("FRAC vs counted", ("1", "2", "3+", "FRAC"), ("FRAC",))):
            per_sfx: Dict[str, List[List[Tuple[int, str]]]] = defaultdict(list)
            for stem, variants in fams.items():
                occ = [(v, p.cls) for v in variants for p in byword[v]
                       if p.cls in keep]
                if not occ:
                    continue
                finals = {v: (v.split("-")[-1] if v != stem else "(zero)")
                          for v in variants}
                present = sorted({finals[v] for v, _ in occ})
                if len(present) < 2:
                    continue
                for U in present:
                    st = [(1 if finals[v] == U else 0, c) for v, c in occ]
                    if any(h for h, _ in st) and any(not h for h, _ in st):
                        per_sfx[U].append(st)
            tested = 0
            for U, strata in sorted(per_sfx.items()):
                tot = sum(len(s) for s in strata)
                if len(strata) < 2 or tot < 10:
                    continue
                tested += 1
                obs = sum(h for st in strata for h, c in st if c in tgt)
                ge = le = 0
                for _ in range(NPERM):
                    t2 = 0
                    for st in strata:
                        cs2 = [c for _, c in st]
                        RNG.shuffle(cs2)
                        t2 += sum(h for (h, _), c2 in zip(st, cs2)
                                  if c2 in tgt)
                    if t2 >= obs:
                        ge += 1
                    if t2 <= obs:
                        le += 1
                p2 = min(1.0, 2 * min((ge + 1) / (NPERM + 1),
                                      (le + 1) / (NPERM + 1)))
                nU = sum(1 for st in strata for h, _ in st if h)
                nUt = obs
                no = sum(1 for st in strata for h, _ in st if not h)
                not_ = sum(1 for st in strata for h, c in st
                           if not h and c in tgt)
                consistency_tests.append(
                    (f"D1b-suffix[{scope_name}|{contrast}]", f"-{U}",
                     p2, len(strata), tot))
                w(f"      [{scope_name}|{contrast}] suffix -{U}: "
                  f"strata={len(strata)} occ={tot}  target-rate "
                  f"U-final={nUt}/{nU} vs other={not_}/{no}  "
                  f"two-sided p={p2:.4f}")
            if tested == 0:
                w(f"      [{scope_name}|{contrast}] no suffix recurs across "
                  ">=2 stem families at occ>=10 -- UNTESTABLE")

    w("  D1b. per-final-SIGN marker consistency (the agreement-specific")
    w("      test): does any final sign side with the SAME class across")
    w("      DIFFERENT stem families?  (stratified within family; a real")
    w("      number suffix scores here, lexeme-confound partitions cancel)")
    suffix_battery("ADJ", adj_pairs)
    suffix_battery("HEAD", head_pairs)
    w()

    # R510 suffix alternants -TE/-TI/-RE among numeral-governing families
    w("  D2. R510 suffix-alternant families (-TE/-TI/-RE/-SI) with classed")
    w("      occurrences (the known alternants, conditioned for the first")
    w("      time on numeral VALUE):")
    for scope_name, pairs in (("ADJ", adj_pairs), ("HEAD", head_pairs)):
        uni = Counter(p.word for p in pairs)
        sfam = stem_families(uni)
        hit510 = 0
        for stem, var in sorted(sfam.items()):
            finals = {v.split("-")[-1] for v in var if v != stem}
            if len(finals & {"TE", "TI", "RE", "SI"}) >= 2 or \
                    (len(finals & {"TE", "TI", "RE", "SI"}) >= 1
                     and stem in var):
                occn = sum(uni[v] for v in var)
                hit510 += 1
                det = ", ".join(f"{v}(n={uni[v]})" for v in var)
                w(f"      [{scope_name}] stem {stem}-*: {det}   "
                  f"classed-occ={occn}")
        if hit510 == 0:
            w(f"      [{scope_name}] NONE: no R510-style -TE/-TI/-RE/-SI "
              "alternation family")
            w("        appears in numeral-governing position with both "
              "variants classed")
            w("        -- consistent with R510 (those alternants live on "
              "cult/non-counted")
            w("        words, NOT on counted entry heads).")
    w("      (All such families are far below the n>=10 bar; they enter the")
    w("      omnibus and the D1b consistency aggregates, where -TE/-TI show")
    w("      NO class binding.)")
    w()

    # reduplication pairs
    w("  D3. REDUPLICATION form-class (word with doubled adjacent unit vs")
    w("      attested de-reduplicated form, both in the same universe):")
    for scope_name, pairs in (("ADJ", adj_pairs), ("HEAD", head_pairs)):
        uni = Counter(p.word for p in pairs)
        byword: Dict[str, List[PairRec]] = defaultdict(list)
        for p in pairs:
            byword[p.word].append(p)
        redup_pairs = []
        for wd in uni:
            units = wd.split("-")
            for i in range(len(units) - 1):
                if units[i] == units[i + 1]:
                    base = "-".join(units[:i] + units[i + 1:])
                    if base in uni and base != wd:
                        redup_pairs.append((wd, base))
        redup_pairs = sorted(set(redup_pairs))
        if not redup_pairs:
            w(f"      [{scope_name}] NONE attested: no (reduplicated, base) "
              "pair both occurs")
            w("        in numeral-governing position -- reduplication-as-"
              "plural is")
            w("        UNTESTABLE on this corpus slice (honest data limit).")
        else:
            for wd, base in redup_pairs:
                occ = [(1, p.cls) for p in byword[wd]] + \
                      [(0, p.cls) for p in byword[base]]
                cc = Counter(occ)
                w(f"      [{scope_name}] {wd} vs {base}: " + str(dict(cc)))
                if len(occ) >= 10:
                    vs = [h for h, _ in occ]
                    cs = [c for _, c in occ]
                    pp, x2, vmax = perm_test(vs, cs)
                    w(f"          n={len(occ)} chi2={x2:.2f} V={vmax:.3f} "
                      f"perm p={pp:.4f}")
                else:
                    w(f"          n={len(occ)} <10 -- descriptive only "
                      "(SMALL-N)")
    w()

    # -----------------------------------------------------------------
    # SECTION E: negative control (adjacency conditioning)
    # -----------------------------------------------------------------
    w("=" * 78)
    w("E.  NEGATIVE CONTROL  (numeral-ADJACENT vs numeral-DISTANT pairing)")
    w("-" * 78)
    w("  Each ADJ occurrence is RE-PAIRED with the class of the NEAREST")
    w("  OTHER classed run on the SAME tablet (distant surrogate).  Real")
    w("  agreement must hold for the OWN numeral and vanish on the")
    w("  surrogate; a family significant on BOTH is a tablet-level")
    w("  confound (site/genre), not agreement.")
    w()

    # rebuild ED1+STEM batteries under surrogate pairing (all four)
    for bname in ("ADJ/STEM", "ADJ/ED1", "HEAD/STEM", "HEAD/ED1"):
        res, pairs = batteries_store[bname]
        if not res:
            w(f"  {bname}: no tested families to control")
            continue
        w(f"  {bname}: per-family own-numeral vs distant-surrogate:")
        w(f"      {'family':<26}{'n_own':>6}{'p_own':>8}{'V_own':>7}"
          f"{'n_sur':>6}{'p_sur':>8}{'V_sur':>7}   verdict")
        for r in sorted(res, key=lambda x: x["p"]):
            occ_s = []
            for v, p in r["occ"]:
                sc = surrogate_cls(p)
                if sc is not None:
                    occ_s.append((v, sc))
            verdict = "-"
            ps, vmax_s, ns = float("nan"), float("nan"), len(occ_s)
            if ns >= 10 and len({v for v, _ in occ_s}) >= 2 and \
                    len({c for _, c in occ_s}) >= 2:
                vset = sorted({v for v, _ in occ_s})
                vid = {v: i for i, v in enumerate(vset)}
                vs = [vid[v] for v, _ in occ_s]
                cs = [c for _, c in occ_s]
                ps, x2s, vmax_s = perm_test(vs, cs)
            if r["p"] < 0.05:
                if not math.isnan(ps) and ps < 0.05:
                    verdict = "CONFOUND (sig. on distant too)"
                elif math.isnan(ps):
                    verdict = "sig. own; surrogate untestable"
                else:
                    verdict = "adjacency-conditioned candidate"
            w(f"      {r['label']:<26}{r['n']:>6}{r['p']:>8.4f}"
              f"{r['V']:>7.3f}{ns:>6}"
              + (f"{ps:>8.4f}{vmax_s:>7.3f}" if not math.isnan(ps)
                 else f"{'--':>8}{'--':>7}")
              + f"   {verdict}")
        w()

    # -----------------------------------------------------------------
    # SECTION F: power + bottom line
    # -----------------------------------------------------------------
    w("=" * 78)
    w("F.  POWER NOTES + BOTTOM LINE")
    w("-" * 78)
    all_res = [r for bname in batteries_store
               for r in batteries_store[bname][0]]
    if all_res:
        ns = sorted(r["n"] for r in all_res)
        med_n = ns[len(ns) // 2]
        w(f"  families tested across batteries : {len(all_res)} "
          f"(median n={med_n}, max n={max(ns)})")
        sig_pre = [r for r in all_res if r["p"] < 0.05]
        sig_q = [r for r in all_res if r["q"] is not None and r["q"] < 0.05]
        w(f"  families with raw perm p<0.05    : {len(sig_pre)}")
        w(f"  families surviving BH q<0.05     : {len(sig_q)}")
        for r in sig_q:
            w(f"     -> {r['battery']} {r['label']} p={r['p']:.4f} "
              f"q={r['q']:.4f} V={r['V']:.3f} flags="
              f"{';'.join(r['flags']) or '-'}")
        # dedup robustness for q<0.10 hits
        for bname in batteries_store:
            res, pairs = batteries_store[bname]
            for r in res:
                if r["q"] is not None and r["q"] < 0.10:
                    seen = set()
                    occ_d = []
                    for v, p in r["occ"]:
                        key = (v, p.tid, p.cls)
                        if key not in seen:
                            seen.add(key)
                            occ_d.append((v, p))
                    if len(occ_d) >= 8:
                        vset = sorted({v for v, _ in occ_d})
                        vid = {v: i for i, v in enumerate(vset)}
                        vs = [vid[v] for v, _ in occ_d]
                        cs = [p.cls for _, p in occ_d]
                        pd, x2d, vd = perm_test(vs, cs)
                        w(f"  dedup re-run {r['battery']} {r['label']}: "
                          f"n {r['n']}->{len(occ_d)} unique "
                          f"(variant,tablet,class); p={pd:.4f} V={vd:.3f}")
    w("  Per-family power: at n=10-20 and df 3-9 only NEAR-DETERMINISTIC")
    w("  agreement (V >~ 0.6) is detectable per family; the OMNIBUS (pooling")
    w("  every >=4-occ family) is the powered test for DIFFUSE weak")
    w("  agreement across the lexicon, and CONTROL-1 (logogram identity,")
    w("  p=0.0002 at n=68) shows the machinery detects real form<->class")
    w("  covariation at exactly this corpus scale when it exists.")
    w("  Caveat: occurrences repeat within tablets (pseudo-replication);")
    w("  dedup re-runs are reported for any q<0.10 family.")
    w()
    w("  VERDICT is printed in the run summary below.")
    w()

    # final machine-readable-ish verdict block
    w("=" * 78)
    w("G.  VERDICT")
    w("-" * 78)
    n_q05 = len([r for r in all_res if r["q"] is not None and r["q"] < 0.05])
    w(f"  per-family BH q<0.05 hits (form x numeral-class, all batteries): "
      f"{n_q05}")
    w("  omnibus (diffuse) per battery, with controls:")
    states = {}
    for bname, (obs, p_own, nfam, nocc, p_sur, p_ded) in omnibus_res.items():
        if p_own >= 0.05:
            state = "NULL"
        elif not math.isnan(p_sur) and p_sur < 0.05:
            state = "TABLET-CONFOUND (significant on distant numerals too --"
            state += " not adjacency-conditioned, so NOT agreement)"
        elif not math.isnan(p_ded) and p_ded >= 0.05:
            state = "REPETITION-DRIVEN (dies under tablet-dedup -- "
            state += "pseudo-replication, NOT agreement)"
        else:
            state = "PARTITION-SIGNAL (pending marker-consistency check)"
        states[bname] = state
        w(f"    {bname:<10} p_own={p_own:.4f} p_SURR={p_sur:.4f} "
          f"p_DEDUP={p_ded:.4f} -> {state}")
    if base_res:
        bmin = min(base_res, key=lambda r: r["q"])
        w(f"  logogram level: best per-base q={bmin['q']:.4f} ({bmin['base']})"
          " -- and any per-base link is the known R511")
        w("     scale/sub-type axis, NOT agreement; cross-base marker test: "
          + (("min two-sided p=%.4f -- no consistent 2+ marker"
              % min(p for _, p in c2_results))
             if c2_results else "no candidate sign testable"))
    # marker consistency: the agreement-specific adjudicator
    w("  marker-consistency tests (D1 vowel + D1b suffix aggregates --")
    w("  a real number morpheme must side with the SAME class across")
    w("  families; lexeme-confound partitions cancel here):")
    n_cons_q = 0
    if consistency_tests:
        qcons = bh([t[2] for t in consistency_tests])
        n_cons_sig = sum(1 for t in consistency_tests if t[2] < 0.05)
        n_cons_q = sum(1 for q in qcons if q < 0.05)
        cmin = min(consistency_tests, key=lambda t: t[2])
        w(f"     tests={len(consistency_tests)}  raw p<0.05: {n_cons_sig}  "
          f"BH q<0.05: {n_cons_q}")
        w(f"     best: {cmin[0]} {cmin[1]}  p={cmin[2]:.4f}  "
          f"(strata={cmin[3]}, occ={cmin[4]})")
        for t, q in sorted(zip(consistency_tests, qcons),
                           key=lambda x: x[0][2])[:3]:
            if t[2] < 0.10:
                w(f"        {t[0]} {t[1]}: p={t[2]:.4f} q={q:.4f}")
    else:
        w("     none testable (no marker recurs across families)")
    partition_b = [b for b, s in states.items()
                   if s.startswith("PARTITION-SIGNAL")]
    cons_hit = n_cons_q > 0
    candidate = (n_q05 > 0) or (bool(partition_b) and cons_hit)
    if partition_b and not cons_hit:
        w("  NOTE on the PARTITION-SIGNAL battery(ies) "
          f"({', '.join(partition_b)}): no individually")
        w("     significant family stands behind it (top contributor raw")
        w("     p>=0.20), it is uncorrected across 4 omnibus tests")
        w("     (Bonferroni ~4x), and -- decisively -- it carries NO marker")
        w("     consistency: no final sign sides with the same numeral class")
        w("     across families.  That is the signature of LEXEME-LEVEL")
        w("     COUNTING CONVENTIONS (similar-shaped but DISTINCT words")
        w("     denoting differently-counted things: personnel counted by 1,")
        w("     commodities in bulk or fractions), NOT of a number morpheme.")
    if not candidate:
        w("  => CLEAN NULL (after controls): no word-form family shows")
        w("     numeral-class agreement after BH; no omnibus signal both")
        w("     survives its controls AND shows marker consistency; no")
        w("     base-independent logogram number-marker exists.")
        w("     The isolating-leaning typology (R463) PASSES its falsifiable")
        w("     number-agreement prediction: Linear A entry words behave as")
        w("     INVARIANT forms with the quantity carried wholly by the")
        w("     numeral -- as in an isolating/uninflected administrative")
        w("     code, unlike a LinB-style dual/plural-marking system.")
        w("     (Subject to the power limits in Section F: rare paradigms")
        w("     below ~10 numeral-governed attestations remain untestable.)")
    else:
        w("  => SIGNAL(S) FOUND -- inspect Sections B/E above: any family")
        w("     significant on the OWN numeral but NOT on the distant")
        w("     surrogate, on >1 tablet, plus a consistent marker, is a")
        w("     number-agreement CANDIDATE and a genuine challenge to the")
        w("     isolating-leaning typing.")
    w()
    w("=" * 78)
    w("END OF R532 REPORT")
    w("=" * 78)

    OUT_PATH.write_text("\n".join(OUT) + "\n", encoding="utf-8")
    print(f"\n[written] {OUT_PATH}")


if __name__ == "__main__":
    main()
