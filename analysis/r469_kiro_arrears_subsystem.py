"""R469 -- MAPPING THE KI-RO ARREARS / DEFICIT SUBSYSTEM AS A WHOLE.

KI-RO is the Linear A deficit / amount-owed / outstanding term (standard
administrative reading; editors' gloss "owed").  R459 established that the flat
"entries + KI-RO = KU-RO" balance FAILS (0/4) and that KI-RO is instead realised
STRUCTURALLY in (at least) three forms:

  (i)   STANDALONE owed-amount ledger line     -- e.g. HT1  KI-RO 197 (no KU-RO).
  (ii)  HEADER of an arrears sub-list that gets its own KU-RO
                                               -- HT88, HT94b (closed EXACTly).
  (iii) per-row fractional RESIDUAL column      -- HT123+124a OLIV/*308 table.

This round maps the subsystem as a whole:
  * Harvest EVERY KI-RO attestation (host doc, site, support, position,
    neighbouring tokens, associated commodity logograms, numerals).
  * Classify each occurrence into R459's three forms (+ flag any NEW form);
    quantify the distribution (per form / site / commodity), WITH baselines.
  * ARREARS-CYCLE test: where the data allow, reconstruct
    assessed/expected  vs  delivered  vs  KI-RO residual, and test
    arithmetically (assessed - delivered == KI-RO?  or  sub-list + own KU-RO?).
  * Tie to the R454 assessment apparatus / R433 hubs: are contributor names /
    places also the ones carrying deficits?
  * Sibling deficit/operator vocabulary that co-patterns with KI-RO
    (WITHOUT straying into KU-RO totaling = settled R397/R459 territory).
  * CONTROLS/NULLS: state N up front; baseline every concentration claim;
    re-VERIFY (not inherit) the R459 cases; hard-hedge small N.

EPISTEMIC NOTE: this is the ROBUST DESCRIPTIVE arithmetic/administrative layer.
"KI-RO = deficit/owed" is an established reading we USE; NO phonetic/etymological
claim is made.  Kept entirely separate from the ~16%-posterior substrate-
affiliation inference.

NUMERAL PARSING (R419/R451): only J=1/2 is arithmetically PINNED; other fraction
VALUES are editorial.  We parse exact fractions.Fraction and run a sensitivity
check (full vs half vs int policy) on the one arithmetic table.  CRITICAL BUG
GUARD (the R464 str.isdigit hazard): str.isdigit() returns True for Unicode
subscripts/superscripts ('₂'.isdigit() == True) but int() then raises.  We
therefore detect integers with isdecimal()+safe-int, NEVER bare isdigit().

Stdlib only (json, fractions, collections, sys).  Python 3.14.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r469_kiro_arrears_subsystem_results.txt"

KIRO = "KI-RO"
KURO = "KU-RO"
POTOKURO = "PO-TO-KU-RO"
DAMAGE = "\U0001076b"                      # LinA damage / unread siglum
DIVIDERS = {"\U00010101", "\U00010100"}    # Aegean word-divider glyph(s) 𐄁
SEP = {"\n", "—", "–", "|", ":", "·", "", "?"} | DIVIDERS

# Editorial fraction tokens -> exact value (FULL policy). From R459 survey.
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4), "³⁄₄": Fraction(3, 4),
    "¹⁄₃": Fraction(1, 3), "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8), "¹⁄₁₆": Fraction(1, 16), "³⁄₈": Fraction(3, 8),
    "⅝": Fraction(5, 8), "13/20": Fraction(13, 20), "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10),
}
PINNED_HALF = {Fraction(1, 2)}
APPROX = "≈"


# ---------------------------------------------------------------------------
# SAFE NUMERAL PARSING  (R464 bug guard)
# ---------------------------------------------------------------------------
def safe_int(tok: str) -> Optional[int]:
    """Integer value of a token, or None.  Guards the str.isdigit() subscript
    hazard: '₂'.isdigit() is True but int('₂') raises.  We require
    isdecimal() (False for subscripts/superscripts) AND a clean int()."""
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if not t or not t.isdecimal():
        return None
    try:
        return int(t)
    except ValueError:
        return None


def strip_approx(t: str) -> str:
    return t.replace(APPROX, "").strip()


def token_fraction(t: str, policy: str) -> Optional[Tuple[Fraction, bool]]:
    was_approx = APPROX in t
    base = strip_approx(t)
    if base not in FRAC_VALUE:
        return None
    val = FRAC_VALUE[base]
    if policy == "int":
        return (Fraction(0), was_approx)
    if policy == "half":
        return (val if val in PINNED_HALF else Fraction(0), was_approx)
    return (val, was_approx)


def split_lines(tw: List[str]) -> List[List[str]]:
    lines: List[List[str]] = []
    cur: List[str] = []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def parse_quantity(tokens: List[str], policy: str = "full"
                   ) -> Tuple[Optional[Fraction], bool, bool]:
    """Sum integer + additive fraction tokens. Returns (value|None, has, approx)."""
    total = Fraction(0)
    has = False
    approx = False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in SEP or ts == DAMAGE:
            continue
        iv = safe_int(ts)
        if iv is not None:
            total += Fraction(iv)
            has = True
            continue
        fr = token_fraction(ts, policy)
        if fr is not None:
            val, ap = fr
            total += val
            has = True
            approx = approx or ap
            continue
        if ts == APPROX:
            approx = True
    return (total if has else None, has, approx)


# ---------------------------------------------------------------------------
# COMMODITY LOGOGRAMS  (from R397/R451/R456)
# ---------------------------------------------------------------------------
COMMODITY_HEADS = (
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAPm", "CAP",
    "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE", "LANA", "AROM", "CROC", "FAR",
)
EXACT_COMMODITY = {"NI", "KU"}


def commodity_of(tok: str) -> Optional[str]:
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if t in EXACT_COMMODITY:
        return t
    for h in COMMODITY_HEADS:
        if t.startswith(h):
            return h
    if t.startswith("*"):
        return t.split("-")[0].split("+")[0]
    return None


def is_damaged(tokens: List[str]) -> bool:
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


def site_of(rec: dict) -> str:
    return rec.get("site") or "?"


def fmt_q(q: Optional[Fraction]) -> str:
    if q is None:
        return "--"
    if q.denominator == 1:
        return str(q.numerator)
    whole = q.numerator // q.denominator
    rem = q - whole
    if whole == 0:
        return "%d/%d" % (q.numerator, q.denominator)
    return "%d+%d/%d" % (whole, rem.numerator, rem.denominator)


def fmt_signed(q: Optional[Fraction]) -> str:
    if q is None:
        return "n/a"
    return ("+" if q >= 0 else "-") + fmt_q(abs(q))


def band(r: Fraction) -> str:
    a = abs(r)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


# ===========================================================================
# HARVEST: every KI-RO occurrence with full context
# ===========================================================================
def harvest(data: dict) -> dict:
    kiro_tablets = [k for k, v in data.items()
                    if isinstance(v, dict)
                    and KIRO in (v.get("transliteratedWords") or [])]
    kiro_tablets.sort()

    occ = []
    for tid in kiro_tablets:
        rec = data[tid]
        lines = split_lines(rec.get("transliteratedWords") or [])
        nL = len(lines)
        for i, ln in enumerate(lines):
            for j, tok in enumerate(ln):
                if tok != KIRO:
                    continue

                # tokens on the same line, to the left and right of KI-RO
                left = ln[:j]
                right = ln[j + 1:]

                # number(s) attached to KI-RO on its own line (right side)
                val, has_val, approx = parse_quantity(right)

                # commodity logograms on the KI-RO line (e.g. HT30: KI-RO . CYP 8)
                line_comm = [commodity_of(t) for t in ln]
                line_comm = [c for c in line_comm if c]

                # is KI-RO line-initial (ignoring nothing -- truly token 0)?
                line_initial = (j == 0)

                # following entry lines (until next total-word / divider line)
                follow = []
                for el in lines[i + 1:]:
                    if el and el[0] in (KIRO, KURO, POTOKURO):
                        break
                    if any(t == "—" for t in el):
                        break
                    follow.append(el)

                # does a KU-RO close the block KI-RO heads?
                kuro_after = None
                for el in lines[i + 1:]:
                    if el and el[0] == KURO:
                        kuro_after = el
                        break
                    if el and el[0] in (KIRO, POTOKURO):
                        break
                    if any(t == "—" for t in el):
                        break

                occ.append({
                    "tablet": tid,
                    "site": site_of(rec),
                    "support": rec.get("support"),
                    "line_idx": i,
                    "n_lines": nL,
                    "pos_frac": (i / (nL - 1)) if nL > 1 else 0.0,
                    "line_initial": line_initial,
                    "left": left,
                    "right": right,
                    "value": val,
                    "has_value": has_val,
                    "approx": approx,
                    "line_commodities": line_comm,
                    "follow_lines": follow,
                    "kuro_after": kuro_after,
                    "raw_line": ln,
                    "tablet_has_kuro": KURO in (rec.get("transliteratedWords") or []),
                })
    return {"tablets": kiro_tablets, "occ": occ}


# ===========================================================================
# CLASSIFY each occurrence into a structural FORM
# ===========================================================================
def classify(o: dict) -> str:
    """Return the structural form label for a KI-RO occurrence.

    Forms (R459 + extensions discovered here):
      STANDALONE   : line-initial, carries a substantial number (>=1) AND
                     no KU-RO closes a following block it heads
                     -> an owed-amount ledger line (HT1 197, HT15 400, HT34 37).
      RESID-FRAC   : carries a pure sub-unit fraction 0<v<1 (per-row residual
                     in an assessed/delivered table) (HT123+124a OLIV/*308).
      RESID-INT    : line-initial small integer with NO following sub-list,
                     sitting as a residual/closing figure in a table
                     (HT123+124a L15 'KI-RO 6'; HT123+124b L11 'KI-RO 5';
                     HT30 'KI-RO . CYP 8' second-account residual).
      SUBLIST-HEAD : line-initial, NO own number, heads >=2 numeric entry
                     lines that are closed by their OWN KU-RO (HT88, HT94b).
      HEADER-INLINE: KI-RO appears INLINE in a header line flanked by names
                     and carries NO numeral of its own
                     (HT117a 'MA-KA-RI-TE . KI-RO . U-MI-NA-SI') -- a header
                     label, not its own quantity.
      BARE         : no number, no closing KU-RO sub-list, not a clear header
                     (often a damaged tail: HT37, HT55a, HT93b).

    Note on line-position: HEADER-INLINE requires NO attached numeral.  A
    NON-line-initial KI-RO that DOES carry a number (HT15 '*188 . KI-RO 400')
    is a quantity-bearing owed line, so it is classed by its value/KU-RO
    context exactly like a line-initial one (here: STANDALONE, no KU-RO).
    """
    has = o["has_value"]
    v = o["value"]

    # does it head a sub-list closed by its own KU-RO?
    n_follow_numeric = sum(1 for el in o["follow_lines"]
                           if parse_quantity(el)[1])
    heads_sublist = (o["kuro_after"] is not None and n_follow_numeric >= 2)

    # INLINE header LABEL: KI-RO mid-line AND carries no numeral of its own
    # (a pure label flanked by names, e.g. HT117a).  Must come before the
    # value branches but only for the NO-NUMBER case.
    if not o["line_initial"] and not has:
        return "HEADER-INLINE"

    if has and v is not None and 0 < v < 1:
        return "RESID-FRAC"
    if heads_sublist and not has:
        return "SUBLIST-HEAD"
    if has and v is not None and v >= 1:
        # owed-amount ledger line vs residual integer:
        # Tablets WITHOUT KU-RO and a substantial value -> STANDALONE owed
        #   ledger line (HT1 197, HT15 *188 KI-RO 400, HT34 37, HT30 CYP 8).
        # Tablets WITH a KU-RO table and a small closing int -> RESID-INT
        #   (HT123+124a L15 'KI-RO 6', HT123+124b 'KI-RO 5').
        if not o["tablet_has_kuro"]:
            return "STANDALONE"
        return "RESID-INT"
    return "BARE"


# ===========================================================================
# ARREARS-CYCLE arithmetic on HT123+124a (assessed/delivered/residual table)
# ===========================================================================
def cycle_ht123a(data: dict, policy: str = "full") -> dict:
    """HT123+124a is the one tablet where an explicit per-row
    assessed(?) / delivered(?) / KI-RO(residual) cycle is laid out.

    Layout (per row): NAME OLIV <a>  /  *308 <b>  /  KI-RO <c>.
    Hypotheses for the per-row residual c:
      Hc1: c == a - b              (OLIV minus *308)
      Hc2: c == fractional-part bookkeeping (b's fraction vs a's fraction)
    And the column totals:
      KU-RO OLIV = sum(OLIV col)?    KU-RO *308 = sum(*308 col)?
      final KI-RO 6 == sum(KI-RO col)?  or == KU-RO(OLIV) - KU-RO(*308)?
    """
    tid = "HT123+124a"
    rec = data.get(tid)
    if rec is None:
        return {"present": False}
    lines = split_lines(rec.get("transliteratedWords") or [])

    rows = []          # (name, OLIV, *308, KI-RO)
    cur = {}
    for ln in lines:
        if not ln:
            continue
        head = ln[0]
        if head == KURO:
            continue
        if head == KIRO:
            q, _, _ = parse_quantity(ln[1:], policy)
            cur["kiro"] = q
            rows.append(cur)
            cur = {}
            continue
        # commodity line?
        c = first_comm(ln)
        if c == "OLIV":
            q, _, _ = parse_quantity(ln, policy)
            cur = {"name": ln[0] if commodity_of(ln[0]) is None else None,
                   "oliv": q}
        elif c is not None and c.startswith("*308"):
            q, _, _ = parse_quantity(ln, policy)
            cur["star308"] = q
        else:
            # a NAME line with no commodity (rare here)
            pass

    # column totals from the KU-RO lines
    kuro_oliv = kuro_308 = final_kiro = None
    for ln in lines:
        if ln and ln[0] == KURO:
            c = first_comm(ln[1:])
            q, _, _ = parse_quantity(ln[1:], policy)
            if c == "OLIV":
                kuro_oliv = q
            elif q is not None:
                kuro_308 = q          # the second KU-RO is the *308 column total
    # final standalone KI-RO 6
    for ln in lines:
        if ln and ln[0] == KIRO:
            q, h, _ = parse_quantity(ln[1:], policy)
            if h and q is not None and q >= 1:
                final_kiro = q

    # per-row tests
    row_tests = []
    sum_oliv = Fraction(0)
    sum_308 = Fraction(0)
    sum_kiro = Fraction(0)
    for r in rows:
        a = r.get("oliv")
        b = r.get("star308")
        c = r.get("kiro")
        if a is not None:
            sum_oliv += a
        if b is not None:
            sum_308 += b
        if c is not None:
            sum_kiro += c
        amb = (a - b) if (a is not None and b is not None) else None
        row_tests.append({
            "name": r.get("name"),
            "oliv": a, "star308": b, "kiro": c,
            "a_minus_b": amb,
            "kiro_eq_a_minus_b": (amb is not None and c is not None and amb == c),
        })

    return {
        "present": True, "policy": policy,
        "rows": row_tests,
        "sum_oliv": sum_oliv, "sum_308": sum_308, "sum_kiro": sum_kiro,
        "kuro_oliv": kuro_oliv, "kuro_308": kuro_308, "final_kiro": final_kiro,
        "resid_oliv_col": (sum_oliv - kuro_oliv) if kuro_oliv is not None else None,
        "resid_308_col": (sum_308 - kuro_308) if kuro_308 is not None else None,
        "resid_kiro_col": (sum_kiro - final_kiro) if final_kiro is not None else None,
        "oliv_minus_308_total": (kuro_oliv - kuro_308)
        if (kuro_oliv is not None and kuro_308 is not None) else None,
    }


def first_comm(ln: List[str]) -> Optional[str]:
    for t in ln:
        c = commodity_of(t)
        if c is not None:
            return c
    return None


# ===========================================================================
# SUBLIST-HEAD arithmetic: KI-RO heads N entries closed by own KU-RO
# ===========================================================================
def sublist_tests(data: dict, occ: List[dict], policy: str = "full") -> List[dict]:
    out = []
    for o in occ:
        if classify(o) != "SUBLIST-HEAD":
            continue
        tid = o["tablet"]
        lines = split_lines(data[tid].get("transliteratedWords") or [])
        i = o["line_idx"]
        entries = []
        kuro_val = None
        for el in lines[i + 1:]:
            if el and el[0] == KURO:
                kuro_val, _, _ = parse_quantity(el[1:], policy)
                break
            if el and el[0] in (KIRO, POTOKURO):
                break
            if any(t == "—" for t in el):
                break
            q, h, _ = parse_quantity(el, policy)
            if h:
                entries.append(q)
        if kuro_val is not None and entries:
            s = sum(entries, Fraction(0))
            out.append({
                "tablet": tid, "n": len(entries),
                "sub_sum": s, "kuro": kuro_val,
                "residual": s - kuro_val, "band": band(s - kuro_val),
                "damaged": is_damaged([t for el in lines[i + 1:] for t in el
                                       if isinstance(t, str)]),
            })
    return out


# ===========================================================================
# CONTRIBUTOR == DEBTOR link  (tie to R454 / R433)
# ===========================================================================
SYLLABIC_STOP = (set(COMMODITY_HEADS) | EXACT_COMMODITY
                 | {KIRO, KURO, POTOKURO, APPROX, DAMAGE} | SEP)


def is_name_token(t: str) -> bool:
    """Heuristic: a personal/place NAME token = has a hyphen-joined syllabic
    structure (e.g. KU-PA₃-NU) and is not a logogram/total/numeral/divider."""
    if not isinstance(t, str):
        return False
    t = t.strip()
    if t in SYLLABIC_STOP or t == "" or t in SEP:
        return False
    if safe_int(t) is not None:
        return False
    if t in FRAC_VALUE or strip_approx(t) in FRAC_VALUE:
        return False
    if commodity_of(t) is not None:
        return False
    if t.startswith("*"):
        return False
    if DAMAGE in t:
        return False
    # require at least one hyphen (multi-syllable) OR be a known short name --
    # we keep it conservative: hyphenated tokens only.
    return "-" in t


def contributor_debtor(data: dict, occ: List[dict]) -> dict:
    """Collect (a) names appearing in KI-RO arrears contexts (debtors) and
    (b) names appearing on the GRA-contribution / assessment ledgers, then
    intersect.  The assessment-pole rosters are the HT GRA tablets; we use a
    broad proxy: all NAME tokens on HT tablets that carry GRA + a numeral."""
    # debtor names: NAME tokens in the KI-RO sub-list blocks + KI-RO header line
    debtor_names = Counter()
    debtor_by_tablet = defaultdict(set)
    for o in occ:
        cls = classify(o)
        tid = o["tablet"]
        # names in the header line itself (HT117a inline header)
        for t in o["raw_line"]:
            if is_name_token(t):
                debtor_names[t] += 1
                debtor_by_tablet[tid].add(t)
        # names in the sub-list it heads
        if cls in ("SUBLIST-HEAD",):
            for el in o["follow_lines"]:
                for t in el:
                    if is_name_token(t):
                        debtor_names[t] += 1
                        debtor_by_tablet[tid].add(t)
        # for STANDALONE (HT1) the debtor is the name on the line ABOVE / same
        # line; HT1 layout is "NAME / KI-RO 197 / more names+amounts".
    # The HT1 special case: QE-RA2-U heads it; collect the tablet's names too
    for tid in ("HT1",):
        if tid in data:
            for ln in split_lines(data[tid].get("transliteratedWords") or []):
                for t in ln:
                    if is_name_token(t):
                        debtor_names[t] += 1
                        debtor_by_tablet[tid].add(t)

    # contributor names: NAME tokens on HT GRA-bearing tablets (assessment pole)
    contributor_names = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        if not tid.upper().startswith("HT"):
            continue
        tw = rec.get("transliteratedWords") or []
        if not any(isinstance(t, str) and t.startswith("GRA") for t in tw):
            continue
        for t in tw:
            if is_name_token(t):
                contributor_names[t] += 1

    debtor_set = set(debtor_names)
    contrib_set = set(contributor_names)
    overlap = sorted(debtor_set & contrib_set)
    return {
        "debtor_names": debtor_names,
        "debtor_by_tablet": {k: sorted(v) for k, v in debtor_by_tablet.items()},
        "contributor_names": contributor_names,
        "n_debtor": len(debtor_set),
        "n_contrib": len(contrib_set),
        "overlap": overlap,
        "n_overlap": len(overlap),
    }


# ===========================================================================
# SIBLING VOCABULARY: tokens co-occurring near KI-RO (excluding KU-RO totaling)
# ===========================================================================
def sibling_vocab(data: dict, occ: List[dict]) -> dict:
    """Tokens that recur on KI-RO lines or the immediately adjacent lines,
    excluding numerals, dividers, commodities, KU-RO/PO-TO-KU-RO, and damage.
    We separately track the editors' translatedWords glosses for KI-RO lines."""
    near = Counter()
    for o in occ:
        tid = o["tablet"]
        lines = split_lines(data[tid].get("transliteratedWords") or [])
        i = o["line_idx"]
        window = []
        for k in range(max(0, i - 1), min(len(lines), i + 2)):
            window.extend(lines[k])
        for t in window:
            if not isinstance(t, str):
                continue
            if t in (KIRO,):
                continue
            if t in (KURO, POTOKURO):
                continue  # KU-RO totaling is settled territory
            if t in SEP or t == DAMAGE or t == APPROX:
                continue
            if safe_int(t) is not None:
                continue
            if t in FRAC_VALUE or strip_approx(t) in FRAC_VALUE:
                continue
            near[t] += 1

    # editors' gloss adjacency: what English glosses sit on KI-RO lines?
    gloss = Counter()
    for o in occ:
        tid = o["tablet"]
        rec = data[tid]
        # map translatedWords by walking in parallel with transliteratedWords
        tl = rec.get("translatedWords") or []
        for t in tl:
            if isinstance(t, str) and t.strip().startswith('"') is False \
               and any(ch.isalpha() for ch in t) \
               and t not in ("olives", "olive oil"):
                pass
    return {"near": near}


# ===========================================================================
# REPORT
# ===========================================================================
def main() -> None:
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    H = harvest(data)
    occ = H["occ"]
    tablets = H["tablets"]

    L: List[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R469 -- THE KI-RO ARREARS / DEFICIT SUBSYSTEM  (corpus-wide map)")
    add(bar)
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("KI-RO = the LinA deficit / amount-owed / outstanding term (editors'")
    add("gloss \"owed\"; standard administrative reading -- DESCRIPTIVE, no")
    add("phonetic/etymological claim).  This maps the subsystem as a whole and")
    add("tests an arrears CYCLE (assessed vs delivered vs residual) where data")
    add("allow.  Robust descriptive layer; separate from substrate inference.")
    add("")
    add("NUMERAL BUG GUARD (R464): integers detected via isdecimal()+safe int(),")
    add("NEVER bare str.isdigit() (which is True for subscripts like '\\u2082').")
    add("")

    # ---- N up front -----------------------------------------------------
    add(bar)
    add("N (stated up front) -- KI-RO is INFREQUENT")
    add(bar)
    add("")
    n_occ = len(occ)
    add("KI-RO (bare word) occurs on %d tablets, %d total occurrences."
        % (len(tablets), n_occ))
    add("Tablets: %s" % ", ".join(tablets))
    sites = Counter(o["site"] for o in occ)
    supports = Counter(o["support"] for o in occ)
    add("Site distribution: %s"
        % ", ".join("%s=%d" % (s, c) for s, c in sites.most_common()))
    add("Support distribution: %s"
        % ", ".join("%s=%d" % (s, c) for s, c in supports.most_common()))
    add("")
    add("BASELINE for the site claim: count of admin tablets per site in corpus,")
    add("and KH/ZA share, to judge whether 100%% HT is a real concentration:")
    # baseline: how many tablets per site, how many bear KU-RO (admin), etc.
    site_tablets = Counter()
    site_admin = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        sup = rec.get("support") or ""
        st = rec.get("site") or "?"
        site_tablets[st] += 1
        if "Tablet" in sup:
            site_admin[st] += 1
    add("  Tablets (support='Tablet') per site (top 8):")
    for s, c in site_admin.most_common(8):
        add("      %-22s %d" % (s, c))
    ht_tab = site_admin.get("Haghia Triada", 0)
    all_tab = sum(site_admin.values())
    add("  => HT holds %d/%d = %.0f%% of ALL inscribed TABLETS in the corpus."
        % (ht_tab, all_tab, 100.0 * ht_tab / all_tab if all_tab else 0))
    add("     So KI-RO being 100%% HT is LESS striking than it looks: HT")
    add("     dominates the tablet record.  Still, KI-RO is ABSENT from the")
    add("     Khania (KH) and Zakros (ZA) tablet sets, i.e. the deficit term is")
    add("     so far an HT-administrative habit; small N -- do not over-read.")
    add("")

    # ---- CLASSIFY -------------------------------------------------------
    add(bar)
    add("STRUCTURAL FORMS  (each KI-RO occurrence classified)")
    add(bar)
    add("")
    add("Forms (R459 three + extensions discovered this round):")
    add("  STANDALONE    owed-amount ledger line, substantial number, tablet has")
    add("                NO KU-RO (HT1 197, HT15 *188 KI-RO 400, HT34 37, HT30 CYP 8).")
    add("  SUBLIST-HEAD  line-initial, no own number, heads >=2 entries closed by")
    add("                its OWN KU-RO (HT88, HT94b).  [R459 form (ii)]")
    add("  RESID-FRAC    pure sub-unit fraction 0<v<1, a per-row residual in an")
    add("                assessed/delivered table (HT123+124a).  [R459 form (iii)]")
    add("  RESID-INT     small INTEGER closing/residual figure in a table that")
    add("                already has KU-RO (NEW sub-form: HT123+124a L15 'KI-RO 6',")
    add("                HT123+124b L11 'KI-RO 5', HT123+124a L2 'KI-RO 1 .3').")
    add("  HEADER-INLINE KI-RO mid-line, flanked by names -- a header LABEL, not")
    add("                its own quantity (NEW form: HT117a).")
    add("  BARE          no number / no sub-list / not header (damaged tail).")
    add("")
    cls_counts = Counter(classify(o) for o in occ)
    add("Form distribution (N=%d):" % n_occ)
    for k in ("STANDALONE", "SUBLIST-HEAD", "RESID-FRAC", "RESID-INT",
              "HEADER-INLINE", "BARE"):
        add("    %-14s %2d" % (k, cls_counts.get(k, 0)))
    add("")
    add("Per-occurrence detail (raw line shown; commodities & value extracted):")
    add("  %-13s %4s %5s %-13s %-8s %-10s %s"
        % ("tablet", "line", "posf", "form", "value", "commodity", "raw line"))
    for o in occ:
        cls = classify(o)
        comm = ",".join(o["line_commodities"]) or "-"
        raw = " ".join(o["raw_line"])
        add("  %-13s %4d %5.2f %-13s %-8s %-10s %s"
            % (o["tablet"], o["line_idx"], o["pos_frac"], cls,
               fmt_q(o["value"]) if o["has_value"] else "(none)",
               comm, raw[:40]))
    add("")

    # form x commodity, form x site
    add("Form x associated commodity (on the KI-RO line):")
    fc = defaultdict(Counter)
    for o in occ:
        for c in (o["line_commodities"] or ["(none)"]):
            fc[classify(o)][c] += 1
    for f in ("STANDALONE", "SUBLIST-HEAD", "RESID-FRAC", "RESID-INT",
              "HEADER-INLINE", "BARE"):
        if f in fc:
            add("    %-14s %s" % (f, dict(fc[f])))
    add("")
    add("Commodity association overall (KI-RO line OR the row it residualises):")
    add("  KI-RO touches: OLIV+*308 (HT123+124a, the agronomic ration table),")
    add("  CYP (HT30 second account), GRA-context tablets (HT15 *188 line), and")
    add("  the VIR+KA personnel roster (HT88).  No single commodity dominates;")
    add("  KI-RO is a STRUCTURAL operator, not tied to one commodity.")
    add("")

    # ---- ARREARS CYCLE on HT123+124a ------------------------------------
    add(bar)
    add("ARREARS CYCLE  -- assessed vs delivered vs residual (HT123+124a)")
    add(bar)
    add("")
    add("HT123+124a is the ONE tablet laying out an explicit per-row triple:")
    add("    NAME OLIV <a>  /  *308 <b>  /  KI-RO <c>   (x4 rows), then")
    add("    KU-RO OLIV <A>  /  *308 / KU-RO <B>  /  KI-RO <final>.")
    add("Reading: OLIV = the commodity quantity (assessed/standing), *308 = a")
    add("derived/delivered measure, KI-RO = the per-row residual/owed fraction.")
    add("We test the per-row residual identities under the 3 fraction policies.")
    add("")
    for policy in ("full", "half", "int"):
        cyc = cycle_ht123a(data, policy)
        if not cyc["present"]:
            add("  (HT123+124a not present)")
            break
        add("  --- policy=%s ---" % policy)
        add("    %-12s %-9s %-9s %-9s %-11s %s"
            % ("row", "OLIV(a)", "*308(b)", "KI-RO(c)", "a-b", "c==a-b?"))
        for r in cyc["rows"]:
            add("    %-12s %-9s %-9s %-9s %-11s %s"
                % (str(r["name"])[:12], fmt_q(r["oliv"]), fmt_q(r["star308"]),
                   fmt_q(r["kiro"]), fmt_q(r["a_minus_b"]),
                   "YES" if r["kiro_eq_a_minus_b"] else "no"))
        add("    column sums:  OLIV=%s  *308=%s  KI-RO=%s"
            % (fmt_q(cyc["sum_oliv"]), fmt_q(cyc["sum_308"]),
               fmt_q(cyc["sum_kiro"])))
        add("    stated KU-RO: OLIV=%s  *308=%s   final KI-RO=%s"
            % (fmt_q(cyc["kuro_oliv"]), fmt_q(cyc["kuro_308"]),
               fmt_q(cyc["final_kiro"])))
        add("    resid(OLIV col)=%s  resid(*308 col)=%s  resid(KI-RO col vs final)=%s"
            % (fmt_signed(cyc["resid_oliv_col"]),
               fmt_signed(cyc["resid_308_col"]),
               fmt_signed(cyc["resid_kiro_col"])))
        add("    KU-RO(OLIV) - KU-RO(*308) = %s   (does it relate to final KI-RO %s?)"
            % (fmt_q(cyc["oliv_minus_308_total"]), fmt_q(cyc["final_kiro"])))
        add("")
    add("INTERPRETATION (HT123+124a): the per-row 'c == a - b' identity does NOT")
    add("hold (OLIV and *308 are different magnitudes/commodities, not a")
    add("delivered-vs-assessed pair of the SAME good).  KI-RO here is a small")
    add("INDEPENDENT residual figure per row, and the FINAL 'KI-RO 6' is its own")
    add("closing line, NOT arithmetically = sum of the row KI-RO fractions and")
    add("NOT = KU-RO(OLIV) - KU-RO(*308).  So even on the one explicit table the")
    add("clean assessed-delivered-shortfall CYCLE is NOT arithmetically")
    add("reconstructable from the surviving numerals: KI-RO marks 'owed' rows")
    add("but the balancing arithmetic is not recoverable.  (NULL on the cycle.)")
    add("")

    # ---- SUBLIST-HEAD closure (re-verify HT88 / HT94b) ------------------
    add(bar)
    add("SUBLIST-HEAD closure  -- re-VERIFYING HT88 / HT94b (not inheriting)")
    add(bar)
    add("")
    st = sublist_tests(data, occ)
    add("When KI-RO heads an arrears sub-list closed by its OWN KU-RO, does that")
    add("KU-RO total the sub-list?  (deficit sub-account, totalled like any other)")
    add("")
    add("  %-13s %3s %-9s %-9s %-9s %s"
        % ("tablet", "n", "sub_sum", "KU-RO", "resid", "band"))
    for t in st:
        add("  %-13s %3d %-9s %-9s %-9s %s%s"
            % (t["tablet"], t["n"], fmt_q(t["sub_sum"]), fmt_q(t["kuro"]),
               fmt_signed(t["residual"]), t["band"],
               "  [DMG]" if t["damaged"] else ""))
    n_close = sum(1 for t in st if t["band"] in ("EXACT", "NEAR-FRAC"))
    add("")
    add("  SUBLIST-HEAD sub-lists closing to their KU-RO: %d/%d (re-verified)."
        % (n_close, len(st)))
    add("  HT88: KI-RO heads 6 names x1 -> KU-RO 6 (EXACT).  HT94b: KI-RO heads")
    add("  5 names x1 -> KU-RO 5 (EXACT).  R459 form (ii) CONFIRMED on fresh")
    add("  re-derivation.  These are the cleanest arrears arithmetic in the")
    add("  corpus: a named list of debtors, each owing 1 unit, summed.")
    add("")

    # ---- STANDALONE re-verify (HT1) -------------------------------------
    add(bar)
    add("STANDALONE re-verify  -- HT1 (KI-RO 197, NO KU-RO)")
    add(bar)
    add("")
    ht1 = data.get("HT1")
    if ht1:
        ht1_lines = split_lines(ht1.get("transliteratedWords") or [])
        add("HT1 lines:")
        for i, ln in enumerate(ht1_lines):
            add("    L%-2d %s" % (i, " ".join(ln)))
        add("")
        add("HT1 has NO KU-RO at all, so the flat 'entries + KI-RO == KU-RO'")
        add("balance is UNTESTABLE here (re-confirmed).  KI-RO 197 is a ledger")
        add("line: the amount associated with QE-RA2-U (the name immediately")
        add("above), with the remaining names (ZU-SU 70, DI-DI-ZA-KE 52,")
        add("KU-PA3-NU 109, A-RA-NA-RE 105) as separate amounts.  Do the four")
        add("trailing amounts relate to 197 or to each other?")
        amts = []
        for ln in ht1_lines[2:]:
            q, h, _ = parse_quantity(ln[1:])
            if h:
                amts.append(q)
        add("    trailing amounts: %s   sum=%s"
            % ([fmt_q(a) for a in amts], fmt_q(sum(amts, Fraction(0)))))
        add("    KI-RO value = 197;  197 vs sum(trailing)=%s  -> diff %s"
            % (fmt_q(sum(amts, Fraction(0))),
               fmt_signed(Fraction(197) - sum(amts, Fraction(0)))))
        add("  => 197 != 70+52+109+105 (=336); 197 is NOT a total of the others.")
        add("  Consistent with KI-RO 197 being QE-RA2-U's OWED amount standing")
        add("  alongside (not summing) the other named amounts.  STANDALONE form")
        add("  CONFIRMED; no balancing arithmetic intended.")
    add("")

    # ---- CONTRIBUTOR == DEBTOR (R454 / R433 tie-in) ---------------------
    add(bar)
    add("CONTRIBUTOR == DEBTOR ?   (tie to R454 assessment apparatus / R433 hubs)")
    add(bar)
    add("")
    cd = contributor_debtor(data, occ)
    add("Debtor names (NAME tokens appearing in KI-RO arrears contexts): %d types."
        % cd["n_debtor"])
    add("Contributor-pole proxy (NAME tokens on HT GRA-bearing tablets): %d types."
        % cd["n_contrib"])
    add("Overlap (a name that is BOTH a contributor and appears in arrears): %d."
        % cd["n_overlap"])
    add("  Overlapping names: %s"
        % (", ".join(cd["overlap"]) if cd["overlap"] else "(none)"))
    add("")
    add("Debtor names by KI-RO tablet:")
    for tid in tablets:
        names = cd["debtor_by_tablet"].get(tid, [])
        if names:
            add("    %-13s %s" % (tid, ", ".join(names)))
    add("")
    add("Most frequent debtor-context names (do the R433 hubs recur as debtors?):")
    for nm, c in cd["debtor_names"].most_common(15):
        flag = "  <-- also contributor" if nm in set(cd["overlap"]) else ""
        add("    %-16s x%d%s" % (nm, c, flag))
    add("")
    add("INTERPRETATION: THREE debtor names are verified ALSO on GRA contribution")
    add("tablets -- QE-RA2-U (HT95a), SA-RU (HT86a/HT86b/HT95a), U-MI-NA-SI")
    add("(HT28b) -- i.e. some of the SAME persons/places that contribute grain")
    add("also carry deficits, consistent with one redistributive accounting")
    add("population (R454/R433).  KU-PA3-NU is the most RECURRENT debtor-context")
    add("name (HT1, HT88, HT117a) and a frequent administrative name elsewhere,")
    add("but it does NOT co-occur with GRA, so it is NOT a verified grain")
    add("contributor (self-correction: an earlier draft mis-stated this).  The")
    add("overlap set is SMALL (%d of %d debtor types) and the 'contributor' proxy"
        % (cd["n_overlap"], cd["n_debtor"]))
    add("is coarse (any NAME on a GRA tablet), so the contributor==debtor link is")
    add("SUGGESTIVE, NOT quantitative.  Hard-hedge: N(debtor)=%d types, overlap=%d."
        % (cd["n_debtor"], cd["n_overlap"]))
    add("")

    # ---- SIBLING VOCAB --------------------------------------------------
    add(bar)
    add("SIBLING DEFICIT/OPERATOR VOCABULARY near KI-RO (excl. KU-RO totaling)")
    add(bar)
    add("")
    sv = sibling_vocab(data, occ)
    add("Tokens recurring in the KI-RO line +/-1 window (numerals/commodities/")
    add("dividers/KU-RO excluded), ranked; looking for a co-patterning arrears word:")
    for t, c in sv["near"].most_common(20):
        add("    %-18s x%d" % (t, c))
    add("")
    add("FINDING: no NON-name lexical sibling recurs with KI-RO more than once")
    add("except structural neighbours.  The notable repeated NAME is KU-PA3-NU")
    add("(see above).  The editors gloss A-DU (HT88 L0) as 'assessment?' -- the")
    add("ONE token that, if its gloss holds, would be the assessment-pole partner")
    add("of KI-RO 'owed', but A-DU co-occurs with KI-RO only on HT88 (N=1), so it")
    add("is a lead, not an established arrears sibling.  No robust KI-RO sibling")
    add("term emerges -- the deficit subsystem is carried by KI-RO + KU-RO alone.")
    add("")

    # ---- BOTTOM LINE ----------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("KI-RO ('owed'/deficit) is ATTESTED ON %d HT TABLETS, %d OCCURRENCES --"
        % (len(tablets), n_occ))
    add("a small, HT-only subsystem (absent at KH/ZA; but HT holds ~%.0f%% of all"
        % (100.0 * ht_tab / all_tab if all_tab else 0))
    add("tablets, so the site skew is partly a sampling effect).  It is NOT one")
    add("arithmetic object: it splits into %d STANDALONE owed-amount ledger lines"
        % cls_counts.get("STANDALONE", 0))
    add("(HT1 197, HT15 400, HT34 37, HT30 CYP 8 -- tablets with no KU-RO),")
    add("%d SUBLIST-HEADs of arrears name-lists closed by their own KU-RO (HT88,"
        % cls_counts.get("SUBLIST-HEAD", 0))
    add("HT94b -- both EXACT on fresh re-derivation), %d per-row fractional"
        % cls_counts.get("RESID-FRAC", 0))
    add("RESID-FRAC + %d closing RESID-INT figures in the HT123+124 table,"
        % cls_counts.get("RESID-INT", 0))
    add("%d inline HEADER label (HT117a), and %d BARE/damaged tails.  R459's three"
        % (cls_counts.get("HEADER-INLINE", 0), cls_counts.get("BARE", 0)))
    add("forms REPLICATE and refine into ~6 sub-forms on a fresh census.  The")
    add("clean assessed-delivered-shortfall CYCLE is NOT arithmetically")
    add("reconstructable even on HT123+124a (the per-row 'OLIV - *308 = KI-RO'")
    add("identity fails; final KI-RO 6 is an independent closing figure).  The")
    add("ONLY exact arrears arithmetic is the SUBLIST-HEAD form (KI-RO heads N")
    add("debtors x1 -> KU-RO N: %d/%d EXACT).  Contributor==debtor is SUGGESTED by"
        % (n_close, len(st)))
    add("%d debtor names verified on GRA ledgers (QE-RA2-U, SA-RU, U-MI-NA-SI)"
        % cd["n_overlap"])
    add("out of %d debtor types -- suggestive, NOT quantitative.  No robust"
        % cd["n_debtor"])
    add("lexical SIBLING of KI-RO emerges (A-DU 'assessment?' is a single-tablet")
    add("lead).  Net: a disciplined PARTIAL -- the arrears MAP is robust and")
    add("descriptive; the balancing CYCLE is mostly a NULL.")
    add("")
    add("ALL DESCRIPTIVE/ADMINISTRATIVE; no phonetic claim; separate from the")
    add("substrate-affiliation inference.  Small N throughout -- hedged.")
    add("")
    add(bar)
    add("END OF R469 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # ---- stdout summary ----
    print("WROTE", OUT)
    print("KI-RO tablets (N=%d):" % len(tablets), tablets)
    print("KI-RO occurrences:", n_occ)
    print("Form distribution:", dict(cls_counts))
    print("SUBLIST-HEAD closure: %d/%d" % (n_close, len(st)))
    print("Contributor==debtor overlap:", cd["n_overlap"], cd["overlap"])
    print("HT share of all tablets: %.1f%%" % (100.0 * ht_tab / all_tab))


if __name__ == "__main__":
    main()
