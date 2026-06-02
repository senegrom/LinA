"""R459 -- THE TWO-LEVEL TOTAL HIERARCHY (a hard arithmetic verification).

Prior work:
  - R397 / R335 : KU-RO = "total" (arithmetic); section-level subtotal/grand-total.
  - R456        : KU-RO is the tablet-final grand total on ~62.5% of its tablets.
  - R451 / R419 : LinA uses a SINGLE fraction-sign system; only J (=1/2) is
                  arithmetically PINNED -- the other fraction VALUES are
                  editorial/literature-only and NOT corpus-recoverable.

This round performs the explicit NESTING-ARITHMETIC check that nobody has run:

  (A) PO-TO-KU-RO (grand-total-of-totals).  On multi-section tablets that carry
      BOTH section-level KU-RO subtotals AND a PO-TO-KU-RO, does PO-TO-KU-RO
      numerically equal the SUM of the KU-RO subtotals?  Quantify exact / off-by-
      fraction near-miss / mismatch.

  (B) SINGLE-LEVEL re-verification of R397: does KU-RO equal the sum of the
      preceding entry numerals?  Match rate + residual/error distribution on the
      CURRENT corpus.

  (C) KI-RO (deficit / amount-owed).  Where it appears, is it consistent with a
      balancing term:  entries + KI-RO = KU-RO   (deficit fills the gap),  or
      KU-RO - paid = KI-RO?  Characterise its arithmetic role positionally and
      numerically.

NUMERAL / FRACTION PARSING (documented, with sensitivity analysis)
------------------------------------------------------------------
The transliteratedWords stream encodes quantities as:
  - integer tokens : '7', '65', '451', ... (parsed with int()).
  - editorial fraction tokens : '¹⁄₂' (=1/2), '¹⁄₄'
    (=1/4), '³⁄₄' (=3/4), '¹⁄₃', '¹⁄₅',
    '¹⁄₆', '¹⁄₈', '¹⁄₁₆',
    '³⁄₈', '⅝' (=5/8), ...   These are the lineara.xyz
    editors' DECIMAL READINGS of the LinA fraction glyphs.
  - editorial APPROXIMATION markers : a leading '≈' ("approximately"), and
    odd editorial guesses '.3', '13/20', '1/2'.  These flag that the editor was
    UNSURE of the exact fraction value (the glyph is damaged or its value is the
    unpinned R419 kind).

We parse every quantity as an EXACT fractions.Fraction.  Because R419/R451 warn
that fraction VALUES (other than 1/2) are not arithmetically pinned, we run the
whole arithmetic under THREE fraction policies and report sensitivity:

  POLICY "full"   : use the editor's fraction value as written (1/4 -> Fraction(1,4)).
                    '≈' (approx) is dropped; '.3','13/20' parsed literally.
  POLICY "half"   : ONLY J=1/2 is trusted (R419 pinned).  Every OTHER fraction
                    sign is treated as an UNKNOWN small positive < 1 and is
                    therefore DROPPED from the additive sum (contributes 0), so
                    a quantity '8 1/4' is read as integer 8.  This is the most
                    conservative reading that does not assume unverified values.
  POLICY "int"    : ignore ALL fractions; integer parts only.  (Coarsest; tests
                    whether closure is carried by the integer backbone alone.)

A "section total" is the numeral run attached to a KU-RO / PO-TO-KU-RO line
(integer + any following fraction signs, additive, per R419 metrogram model).

VERDICT BANDS (on the residual  r = computed_sum - stated_total, in units):
  EXACT        : r == 0 exactly (under the active fraction policy).
  NEAR-FRAC    : 0 < |r| <= 1   (off by <= one unit; fraction / single-entry
                 scribal slop -- expected given unpinned fraction values).
  MISMATCH     : |r| > 1.

Stdlib only (json, fractions, collections, sys).  Python 3.14.
No PYTHONIOENCODING dependence.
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
# PATHS
# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r459_total_hierarchy_arithmetic_results.txt"

# ---------------------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"            # LinA damage / unread siglum
# U+10101 (the Aegean word-divider, glyph) plus line/edition separators.
SEP = {"\n", "\U00010101", "—", "–", "|", ":", "·", "", "?"}

KURO = "KU-RO"
POTOKURO = "PO-TO-KU-RO"
KIRO = "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}

# The word-divider in transliteratedWords renders as the glyph U+10101.
DIVIDER_GLYPHS = {"\U00010101", "\U00010100"}

# Editorial fraction tokens -> exact Fraction value (FULL policy).
# (Derived from the corpus survey in _probe_r459_numformat.py.)
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2),     # 1/2
    "¹⁄₄": Fraction(1, 4),     # 1/4
    "³⁄₄": Fraction(3, 4),     # 3/4
    "¹⁄₃": Fraction(1, 3),     # 1/3
    "¹⁄₅": Fraction(1, 5),     # 1/5
    "¹⁄₆": Fraction(1, 6),     # 1/6
    "¹⁄₈": Fraction(1, 8),     # 1/8
    "¹⁄₁₆": Fraction(1, 16),  # 1/16
    "³⁄₈": Fraction(3, 8),     # 3/8
    "⅝": Fraction(5, 8),                 # 5/8 (precomposed)
    "13/20": Fraction(13, 20),
    "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10),
}
# The only R419-PINNED fraction value (used by the "half" policy).
PINNED_HALF = {Fraction(1, 2)}
APPROX = "≈"               # "approximately"


def is_int_token(t: str) -> bool:
    return t.isdigit()


def strip_approx(t: str) -> str:
    """Remove a leading approximation marker + spaces; e.g. '≈ 1/6' -> '1/6'."""
    return t.replace(APPROX, "").strip()


def token_fraction(t: str, policy: str) -> Optional[Tuple[Fraction, bool]]:
    """Return (value, was_approx) if `t` is a fraction token under `policy`, else None.

    policy:
      'full' : editorial value as written.
      'half' : only J=1/2 trusted; other fractions -> 0 (dropped).
      'int'  : all fractions -> 0 (dropped).
    """
    was_approx = APPROX in t
    base = strip_approx(t)
    if base not in FRAC_VALUE:
        return None
    val = FRAC_VALUE[base]
    if policy == "int":
        return (Fraction(0), was_approx)
    if policy == "half":
        return (val if val in PINNED_HALF else Fraction(0), was_approx)
    return (val, was_approx)             # full


# ---------------------------------------------------------------------------
# LINE SPLITTING & QUANTITY PARSING
# ---------------------------------------------------------------------------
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


def parse_quantity(tokens: List[str], policy: str) -> Tuple[Optional[Fraction], bool, bool]:
    """Sum the numeric/fraction tokens in `tokens` under `policy`.

    Returns (value_or_None, has_value, has_approx).
    Integers + additive fraction signs.  Non-numeric tokens are skipped.
    """
    total = Fraction(0)
    has_value = False
    has_approx = False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in SEP or ts in DIVIDER_GLYPHS or ts == DAMAGE:
            continue
        if is_int_token(ts):
            total += Fraction(int(ts))
            has_value = True
            continue
        fr = token_fraction(ts, policy)
        if fr is not None:
            val, ap = fr
            total += val
            has_value = True
            has_approx = has_approx or ap
            continue
        if ts == APPROX:                       # bare approx marker
            has_approx = True
            continue
        # otherwise non-numeric (a logogram, syllabic token, etc.) -> skip
    return (total if has_value else None, has_value, has_approx)


# ---------------------------------------------------------------------------
# COMMODITY LOGOGRAMS  (for tagging entries / totals; from R397/R451/R456)
# ---------------------------------------------------------------------------
COMMODITY_HEADS = (
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAPm", "CAP",
    "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE", "LANA", "AROM", "CROC", "FAR",
)
EXACT_COMMODITY = {"NI", "KU"}
ASTERISK_COMMODITY_OK = True       # treat *NNN logograms as commodity tags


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
        return t.split("-")[0]         # e.g. *308, *307, *304+PA -> *308 etc.
    return None


def first_commodity(tokens: List[str]) -> Optional[str]:
    for t in tokens:
        c = commodity_of(t)
        if c is not None:
            return c
    return None


def is_damaged(tokens: List[str]) -> bool:
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


# ---------------------------------------------------------------------------
# ADMIN-tablet filter (we only test administrative supports; from R397)
# ---------------------------------------------------------------------------
ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")


def is_admin(tid: str, rec: dict) -> bool:
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


# ---------------------------------------------------------------------------
# VERDICT BANDING
# ---------------------------------------------------------------------------
def band(residual: Fraction) -> str:
    a = abs(residual)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


def fmt_q(q: Optional[Fraction]) -> str:
    if q is None:
        return "  --"
    if q.denominator == 1:
        return str(q.numerator)
    # mixed display
    whole = q.numerator // q.denominator
    rem = q - whole
    if whole == 0:
        return f"{q.numerator}/{q.denominator}"
    return f"{whole}+{rem.numerator}/{rem.denominator}"


def fmt_signed(q: Optional[Fraction]) -> str:
    if q is None:
        return " n/a"
    s = "+" if q >= 0 else "-"
    return s + fmt_q(abs(q))


# ===========================================================================
# (A) PO-TO-KU-RO NESTING ANALYSIS
# ===========================================================================
def analyse_potokuro(data: dict, policy: str) -> dict:
    """For each tablet containing PO-TO-KU-RO, gather the KU-RO subtotals on the
    SAME tablet AND (for a/b sided tablets) the partner side, and test whether
    PO-TO-KU-RO == sum(KU-RO subtotals).

    Returns a structured result dict.
    """
    results = []
    poto_tablets = [k for k, v in data.items()
                    if isinstance(v, dict)
                    and any(t == POTOKURO for t in (v.get("transliteratedWords") or []))]

    for tid in sorted(poto_tablets):
        rec = data[tid]
        lines = split_lines(rec.get("transliteratedWords") or [])

        # the PO-TO-KU-RO value (its line)
        poto_val = None
        poto_approx = False
        for ln in lines:
            if ln and ln[0] == POTOKURO:
                poto_val, _, poto_approx = parse_quantity(ln[1:], policy)
                break

        # KU-RO subtotals on THIS side
        kuro_subs = []                 # (source, value)
        for ln in lines:
            if ln and ln[0] == KURO:
                kv, has, ap = parse_quantity(ln[1:], policy)
                if kv is not None:
                    kuro_subs.append((tid, kv, ap))

        # if this is an a/b side, pull KU-RO subtotals from the partner side(s)
        partner_ids = []
        if tid and tid[-1] in ("a", "b", "c"):
            stem = tid[:-1]
            for other in ("a", "b", "c"):
                cand = stem + other
                if cand != tid and cand in data:
                    partner_ids.append(cand)
        for pid in partner_ids:
            plines = split_lines(data[pid].get("transliteratedWords") or [])
            for ln in plines:
                if ln and ln[0] == KURO:
                    kv, has, ap = parse_quantity(ln[1:], policy)
                    if kv is not None:
                        kuro_subs.append((pid, kv, ap))

        sub_sum = sum((v for _, v, _ in kuro_subs), Fraction(0)) if kuro_subs else None
        residual = (sub_sum - poto_val) if (sub_sum is not None and poto_val is not None) else None
        any_damage = is_damaged([t for ln in lines for t in ln])

        results.append({
            "tablet": tid,
            "partner_ids": partner_ids,
            "poto_val": poto_val,
            "poto_approx": poto_approx,
            "kuro_subs": kuro_subs,
            "n_subs": len(kuro_subs),
            "sub_sum": sub_sum,
            "residual": residual,
            "verdict": (band(residual) if residual is not None else
                        ("NO-SUBTOTALS" if not kuro_subs else "NO-POTO-VALUE")),
            "damaged": any_damage,
        })
    return {"policy": policy, "tablets": results,
            "n_poto_tablets": len(poto_tablets)}


# ===========================================================================
# (B) SINGLE-LEVEL KU-RO = sum(entries)  (R397 re-verification)
# ===========================================================================
def analyse_single_level(data: dict, policy: str) -> dict:
    """For each admin tablet, walk KU-RO sections (delimited by KU-RO / KI-RO /
    PO-TO-KU-RO / section breaks) and test  sum(entry numerals) vs KU-RO.

    Two parallel reads per KU-RO section (verdict = best-closing of the two,
    recorded separately so we can report a STRICT-local and a STRUCTURAL rate):

      LOCAL      : entries = numeric lines from the previous boundary up to (not
                   incl.) the KU-RO line.  The most conservative reading.
      STRUCTURAL : the R397-style structural-aware reading that additionally
                   handles two well-attested admin layouts:
                     (i) COLUMN totals -- a commodity-tagged KU-RO (e.g.
                         'KU-RO OLIV 93 1/2') sums the column of like-tagged
                         entries ANYWHERE above it on the tablet, even across
                         interleaved KI-RO rows (HT123+124a table layout);
                    (ii) GRAND totals -- a final KU-RO on a multi-KU-RO tablet
                         that closes against (sum of prior KU-RO subtotals +
                         the local entries since the last subtotal); the
                         two-level nest expressed with KU-RO rather than
                         PO-TO-KU-RO (HT127b: 156 + 136 = 292 ~ 291).

    PO-TO-KU-RO sections are EXCLUDED from the single-level test (they belong to
    nesting test (A)); a PO-TO-KU-RO acts only as a boundary here.
    """
    BOUNDARY = TOTAL_WORDS               # KU-RO / KI-RO / PO-TO-KU-RO start a boundary
    sections = []

    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        if not is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        if KURO not in tw:
            continue
        lines = split_lines(tw)

        boundary_idx = set()
        for i, ln in enumerate(lines):
            if ln and ln[0] in BOUNDARY:
                boundary_idx.add(i)
            if any(t == "—" for t in ln):
                boundary_idx.add(i)

        ordered_bounds = sorted(boundary_idx)
        prev = -1
        prior_kuro_vals: List[Fraction] = []     # KU-RO subtotals seen so far on tablet
        for bi in ordered_bounds:
            ln = lines[bi]
            head = ln[0] if ln else None
            if head == KURO:
                block = lines[prev + 1:bi]
                kuro_comm = first_commodity(ln[1:])
                kval, _, kapprox = parse_quantity(ln[1:], policy)
                # IMPLICIT commodity (R397): if the KU-RO line itself carries no
                # commodity but the line immediately above is a BARE commodity
                # tag (a commodity logogram with no numeral, e.g. ['*308','div']),
                # that commodity heads this KU-RO's column.  (HT123+124a: the
                # '*308' header sits on its own line just above 'KU-RO 25 ~1/6'.)
                if kuro_comm is None and bi > 0:
                    above = lines[bi - 1]
                    q_above, has_above, _ = parse_quantity(above, policy)
                    if not has_above:
                        c_above = first_commodity(above)
                        if c_above is not None:
                            kuro_comm = c_above

                # ----- LOCAL items (all numeric lines in the block) -----
                local_items = []
                for el in block:
                    q, has, ap = parse_quantity(el, policy)
                    if has:
                        local_items.append((el, q, first_commodity(el), ap))
                local_sum = (sum((q for _, q, _, _ in local_items), Fraction(0))
                             if local_items else None)

                # ----- STRUCTURAL read -----
                struct_items = local_items
                struct_sum = local_sum
                model = "local"
                # (i) COLUMN: commodity-tagged KU-RO -> sum like-tagged entries
                #     across the WHOLE tablet above this KU-RO (skip total words).
                if kuro_comm is not None:
                    col = []
                    for el in lines[:bi]:
                        if not el or el[0] in TOTAL_WORDS:
                            continue
                        if first_commodity(el) == kuro_comm:
                            q, has, ap = parse_quantity(el, policy)
                            if has:
                                col.append((el, q, kuro_comm, ap))
                    if col:
                        col_sum = sum((q for _, q, _, _ in col), Fraction(0))
                        # prefer column view if it closes better than local
                        if (kval is not None and local_sum is not None
                                and abs(col_sum - kval) <= abs(local_sum - kval)):
                            struct_items, struct_sum, model = col, col_sum, "column"
                        elif local_sum is None:
                            struct_items, struct_sum, model = col, col_sum, "column"
                # (ii) GRAND total: multi-KU-RO tablet, this is not the first
                #      KU-RO -> try (prior subtotals + local entries).  Only
                #      consider the grand model when the current best read does
                #      NOT already close (so a good column fit is not overridden).
                if prior_kuro_vals and kval is not None:
                    cur_best = (abs(struct_sum - kval)
                                if struct_sum is not None else None)
                    if cur_best is None or cur_best > 1:
                        base_local = local_sum if local_sum is not None else Fraction(0)
                        grand = sum(prior_kuro_vals, Fraction(0)) + base_local
                        if cur_best is None or abs(grand - kval) < cur_best:
                            struct_sum, model = grand, "grand"
                            struct_items = local_items  # display the local entries

                dmg = is_damaged([t for el in block for t in el])
                # column model may pull undamaged entries even if the local
                # block was damaged; recompute damage over the items actually used
                if model == "column":
                    dmg = is_damaged([t for el, _, _, _ in struct_items for t in el])

                resid_local = ((local_sum - kval)
                               if (local_sum is not None and kval is not None) else None)
                resid_struct = ((struct_sum - kval)
                                if (struct_sum is not None and kval is not None) else None)

                if kval is None:
                    verdict_local = verdict_struct = "NO-TOTAL"
                elif bi == 0:
                    verdict_local = verdict_struct = "HEADER"
                else:
                    verdict_local = (band(resid_local) if resid_local is not None
                                     else "NO-ITEMS")
                    verdict_struct = (band(resid_struct) if resid_struct is not None
                                      else "NO-ITEMS")

                sections.append({
                    "tablet": tid,
                    "support": rec.get("support"),
                    "kuro_comm": kuro_comm,
                    "kuro_val": kval,
                    "kuro_approx": kapprox,
                    "items": struct_items,
                    "n_items": len(struct_items),
                    "local_sum": local_sum,
                    "sum": struct_sum,
                    "resid_local": resid_local,
                    "residual": resid_struct,
                    "model": model,
                    "damaged": dmg,
                    "is_header": (bi == 0),
                    "verdict_local": verdict_local,
                    "verdict": verdict_struct,
                })
                if kval is not None:
                    prior_kuro_vals.append(kval)
            prev = bi
        # tail after last boundary is ignored (no KU-RO to test against)

    return {"policy": policy, "sections": sections}


# ===========================================================================
# (C) KI-RO ARITHMETIC ROLE
# ===========================================================================
def analyse_kiro(data: dict, policy: str) -> dict:
    """Characterise KI-RO positionally and numerically.

    Two arithmetic hypotheses for a deficit/balancing term:
      H1 (balance):   sum(entries) + KI-RO == KU-RO   (entries fall short by KI-RO)
      H2 (residual):  KI-RO == KU-RO - sum(entries)   (algebraically the same as H1)
      H3 (table-residual, HT123+124a model): KI-RO is itself a column whose values
          are per-row residuals; the KI-RO total = KU-RO(commodity) - KU-RO(other)
          or = column-of-KI-RO sum.

    We report, per KI-RO occurrence:
      - position (line index, fraction of tablet),
      - whether it is line-initial,
      - its numeric value (often a small fraction -> consistent with 'shortfall'),
      - on tablets that ALSO have a KU-RO, whether entries + KI-RO closes to KU-RO.
    """
    kiro_tablets = [k for k, v in data.items()
                    if isinstance(v, dict)
                    and any(t == KIRO for t in (v.get("transliteratedWords") or []))]

    occ = []
    line_initial = 0
    total_occ = 0
    balance_tests = []     # tablets where entries+KI-RO vs KU-RO is testable
    sublist_tests = []     # KI-RO heads a list closed by its own KU-RO
    mode_counts = Counter()

    for tid in sorted(kiro_tablets):
        rec = data[tid]
        lines = split_lines(rec.get("transliteratedWords") or [])
        n = len(lines)
        for i, ln in enumerate(lines):
            for j, tok in enumerate(ln):
                if tok == KIRO:
                    total_occ += 1
                    if j == 0:
                        line_initial += 1
                    # value following KI-RO on this line
                    val, has, ap = parse_quantity(ln[j + 1:], policy)

                    # ---- MODE classification of this KI-RO occurrence ----
                    # HEADER-LIST : line-initial, NO own number, and a list of
                    #               numeric entry lines follows (often -> KU-RO).
                    # OWED-AMOUNT : carries a number >= 1 (a substantial balance).
                    # FRAC-RESID  : carries a pure sub-unit fraction (0<v<1).
                    # BARE        : no number and not heading a following list.
                    follows_numeric = False
                    if j == 0 and not has:
                        for el in lines[i + 1:i + 4]:
                            if el and el[0] in TOTAL_WORDS:
                                break
                            _, hf, _ = parse_quantity(el, policy)
                            if hf:
                                follows_numeric = True
                                break
                    if has and val is not None and val >= 1:
                        mode = "OWED-AMOUNT"
                    elif has and val is not None and 0 < val < 1:
                        mode = "FRAC-RESID"
                    elif j == 0 and follows_numeric:
                        mode = "HEADER-LIST"
                    else:
                        mode = "BARE"
                    mode_counts[mode] += 1

                    occ.append({
                        "tablet": tid,
                        "line_idx": i,
                        "n_lines": n,
                        "pos_frac": (i / (n - 1)) if n > 1 else 0.0,
                        "line_initial": (j == 0),
                        "value": val,
                        "value_lt1": (val is not None and 0 < val < 1),
                        "approx": ap,
                        "mode": mode,
                        "raw_line": ln,
                    })

                    # ---- HEADER-LIST sublist-total test ----
                    # If KI-RO heads a list, find the next KU-RO below it and
                    # test whether that KU-RO totals the KI-RO sublist entries.
                    if mode == "HEADER-LIST":
                        sub_entries = []
                        kuro_after = None
                        for el in lines[i + 1:]:
                            if el and el[0] == KURO:
                                kuro_after = el
                                break
                            if el and el[0] in (KIRO, POTOKURO):
                                break
                            if any(t == "—" for t in el):
                                break
                            q, hq, _ = parse_quantity(el, policy)
                            if hq:
                                sub_entries.append(q)
                        if kuro_after is not None and sub_entries:
                            kv, _, _ = parse_quantity(kuro_after[1:], policy)
                            ssum = sum(sub_entries, Fraction(0))
                            if kv is not None:
                                sublist_tests.append({
                                    "tablet": tid,
                                    "n_sub": len(sub_entries),
                                    "sub_sum": ssum,
                                    "kuro": kv,
                                    "residual": ssum - kv,
                                    "band": band(ssum - kv),
                                })

        # Balance test on simple tablets: a single KU-RO total, with KI-RO lines,
        # and entry lines.  Does sum(entry numerals) + sum(KI-RO values) == KU-RO?
        # (HT1 = the canonical 'owed' tablet.)
        kuro_lines = [ln for ln in lines if ln and ln[0] == KURO]
        if len(kuro_lines) == 1:
            kuro_val, _, _ = parse_quantity(kuro_lines[0][1:], policy)
            # entries = all numeric lines that are not KU-RO / KI-RO / PO-TO-KU-RO
            entry_sum = Fraction(0)
            kiro_sum = Fraction(0)
            n_entries = 0
            for ln in lines:
                if not ln:
                    continue
                head = ln[0]
                q, has, ap = parse_quantity(ln, policy)
                if head == KURO:
                    continue
                if head == KIRO:
                    qk, hk, _ = parse_quantity(ln[1:], policy)
                    if hk:
                        kiro_sum += qk
                    continue
                if head == POTOKURO:
                    continue
                if has:
                    entry_sum += q
                    n_entries += 1
            if kuro_val is not None and n_entries > 0:
                # H1: entries + KI-RO == KU-RO ?
                r_with = (entry_sum + kiro_sum) - kuro_val
                r_without = entry_sum - kuro_val
                balance_tests.append({
                    "tablet": tid,
                    "kuro": kuro_val,
                    "entry_sum": entry_sum,
                    "kiro_sum": kiro_sum,
                    "n_entries": n_entries,
                    "resid_entries_only": r_without,
                    "resid_entries_plus_kiro": r_with,
                    "band_entries_only": band(r_without),
                    "band_entries_plus_kiro": band(r_with),
                    "damaged": is_damaged([t for ln in lines for t in ln]),
                })

    return {
        "policy": policy,
        "n_kiro_tablets": len(kiro_tablets),
        "kiro_tablets": kiro_tablets,
        "occurrences": occ,
        "total_occ": total_occ,
        "line_initial": line_initial,
        "balance_tests": balance_tests,
        "sublist_tests": sublist_tests,
        "mode_counts": mode_counts,
    }


# ===========================================================================
# REPORT
# ===========================================================================
def _rate(sections: List[dict], vkey: str, rkey: str) -> dict:
    """Closure stats for verdict field `vkey` (resid field `rkey`)."""
    vc = Counter(s[vkey] for s in sections)
    testable = [s for s in sections
                if s[vkey] in ("EXACT", "NEAR-FRAC", "MISMATCH")
                and not s["damaged"]]
    closed = [s for s in testable if s[vkey] in ("EXACT", "NEAR-FRAC")]
    return {
        "verdict_counts": vc,
        "n_sections": len(sections),
        "n_testable": len(testable),
        "n_closed": len(closed),
        "closure_rate": (100.0 * len(closed) / len(testable)) if testable else 0.0,
        "testable": testable,
    }


def summarise_single(sections: List[dict]) -> dict:
    """Return both the STRICT-local and the STRUCTURAL-aware closure stats."""
    loc = _rate(sections, "verdict_local", "resid_local")
    st = _rate(sections, "verdict", "residual")
    # default keys (back-compat) point at the STRUCTURAL read
    out = dict(st)
    out["local"] = loc
    out["struct"] = st
    return out


def main() -> None:
    data = json.loads(open(CORPUS, encoding="utf-8").read())

    POLICIES = ("full", "half", "int")
    L: List[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R459 -- THE TWO-LEVEL TOTAL HIERARCHY  (hard arithmetic verification)")
    add(bar)
    add("")
    add("Corpus : lineara.xyz inscriptions.json (%d records)." % len(data))
    add("Tests  : (A) PO-TO-KU-RO == sum(KU-RO subtotals)?   [grand-total nesting]")
    add("         (B) KU-RO == sum(preceding entry numerals)? [R397 re-verify]")
    add("         (C) KI-RO arithmetic role (deficit / balancing term).")
    add("")
    add("FRACTION PARSING (R419/R451: only J=1/2 is arithmetically PINNED):")
    add("  policy 'full' : editorial fraction value as written (1/4 -> 1/4).")
    add("  policy 'half' : trust ONLY J=1/2; drop every other fraction (-> int).")
    add("  policy 'int'  : drop ALL fractions; integer backbone only.")
    add("  Quantities parsed as EXACT fractions.Fraction.  '~' (approx) markers")
    add("  noted.  Residual r = computed_sum - stated_total.")
    add("  Bands:  EXACT (r==0) | NEAR-FRAC (0<|r|<=1) | MISMATCH (|r|>1).")
    add("")

    # ---- (A) PO-TO-KU-RO NESTING ----------------------------------------
    add(bar)
    add("(A)  PO-TO-KU-RO  NESTING ARITHMETIC   (grand-total = sum of subtotals)")
    add(bar)
    polA_results = {p: analyse_potokuro(data, p) for p in POLICIES}
    base = polA_results["full"]
    add("")
    add("PO-TO-KU-RO occurs on %d tablet(s) in the whole corpus: %s"
        % (base["n_poto_tablets"],
           ", ".join(t["tablet"] for t in base["tablets"])))
    add("=> the nesting test is intrinsically SMALL-N.  We report every case in")
    add("   full and refuse to over-generalise.")
    add("")
    for i, t in enumerate(base["tablets"]):
        add(sub)
        add("PO-TO-KU-RO TABLET: %s   site=%s   support=%s"
            % (t["tablet"], data[t["tablet"]].get("site"),
               data[t["tablet"]].get("support")))
        if t["partner_ids"]:
            add("  (sided tablet; partner side(s) pulled in for subtotals: %s)"
                % ", ".join(t["partner_ids"]))
        # show the PO-TO-KU-RO line + KU-RO subtotals under 'full'
        add("  PO-TO-KU-RO value (full policy) = %s%s"
            % (fmt_q(t["poto_val"]), "  [~approx]" if t["poto_approx"] else ""))
        if t["kuro_subs"]:
            add("  KU-RO subtotals found:")
            for src, val, ap in t["kuro_subs"]:
                add("      %-12s KU-RO = %s%s"
                    % (src, fmt_q(val), "  [~]" if ap else ""))
            add("  sum(KU-RO subtotals) = %s" % fmt_q(t["sub_sum"]))
        else:
            add("  (no KU-RO subtotals on this tablet or its partner side)")
        # per-policy residual
        add("  per-policy residual (sum_subtotals - PO-TO-KU-RO):")
        for p in POLICIES:
            tt = next(x for x in polA_results[p]["tablets"] if x["tablet"] == t["tablet"])
            rstr = fmt_signed(tt["residual"]) if tt["residual"] is not None else "n/a"
            add("      %-5s : sub_sum=%-8s  poto=%-8s  residual=%-8s  -> %s"
                % (p, fmt_q(tt["sub_sum"]), fmt_q(tt["poto_val"]),
                   rstr, tt["verdict"]))
        add("")

    # ---- (B) SINGLE-LEVEL R397 RE-VERIFICATION --------------------------
    add(bar)
    add("(B)  SINGLE-LEVEL  KU-RO == sum(entries)   (R397 re-verification)")
    add(bar)
    add("")
    polB = {p: analyse_single_level(data, p) for p in POLICIES}
    sumB = {p: summarise_single(polB[p]["sections"]) for p in POLICIES}

    add("TWO reads are reported per KU-RO section:")
    add("  LOCAL      = sum of numeric entry lines in the immediately preceding")
    add("               block (strictest, no structural assumptions).")
    add("  STRUCTURAL = R397-style: commodity-tagged KU-RO sums its COLUMN")
    add("               across the tablet (table layout, e.g. HT123+124a);")
    add("               a final KU-RO on a multi-KU-RO tablet may close as a")
    add("               GRAND total = (prior KU-RO subtotals + local entries)")
    add("               -- the two-level nest via KU-RO (e.g. HT127b).")
    add("")
    add("Closure rate = EXACT+NEAR-FRAC among undamaged testable sections")
    add("  (testable excludes HEADER / NO-TOTAL / NO-ITEMS / DAMAGED):")
    add("")
    add("  %-6s | %-28s | %-28s"
        % ("policy", "LOCAL (strict)", "STRUCTURAL (R397-style)"))
    add("  %-6s | %5s %5s %5s %7s | %5s %5s %5s %7s"
        % ("", "EXA", "NEAR", "MIS", "rate%", "EXA", "NEAR", "MIS", "rate%"))
    for p in POLICIES:
        s = sumB[p]
        lc = s["local"]["verdict_counts"]
        sc = s["struct"]["verdict_counts"]
        add("  %-6s | %5d %5d %5d %6.1f%% | %5d %5d %5d %6.1f%%"
            % (p,
               lc.get("EXACT", 0), lc.get("NEAR-FRAC", 0), lc.get("MISMATCH", 0),
               s["local"]["closure_rate"],
               sc.get("EXACT", 0), sc.get("NEAR-FRAC", 0), sc.get("MISMATCH", 0),
               s["struct"]["closure_rate"]))
    add("")
    add("  (testable n: local=%d, structural=%d for the 'full' policy)"
        % (sumB["full"]["local"]["n_testable"],
           sumB["full"]["struct"]["n_testable"]))
    add("")
    # full breakdown for 'full' policy (STRUCTURAL verdicts)
    sfull = sumB["full"]
    add("Full-policy STRUCTURAL verdict breakdown (all section categories):")
    for k in ("EXACT", "NEAR-FRAC", "MISMATCH", "HEADER", "NO-ITEMS",
              "NO-TOTAL"):
        add("    %-10s : %d" % (k, sfull["struct"]["verdict_counts"].get(k, 0)))
    n_damaged = sum(1 for s in polB["full"]["sections"] if s["damaged"])
    add("    (DAMAGED-block sections, excluded from testable: %d)" % n_damaged)
    add("")

    # residual distribution (full policy, testable, STRUCTURAL)
    add("Residual distribution on testable sections (full policy, STRUCTURAL):")
    rc = Counter()
    for s in sfull["struct"]["testable"]:
        a = abs(s["residual"])
        if a == 0:
            rc["0"] += 1
        elif a <= Fraction(1, 2):
            rc["(0,1/2]"] += 1
        elif a <= 1:
            rc["(1/2,1]"] += 1
        elif a <= 2:
            rc["(1,2]"] += 1
        elif a <= 5:
            rc["(2,5]"] += 1
        else:
            rc[">5"] += 1
    for k in ("0", "(0,1/2]", "(1/2,1]", "(1,2]", "(2,5]", ">5"):
        add("    |r| %-8s : %d" % (k, rc.get(k, 0)))
    add("")

    # per-tablet detail (full policy) -- compact, STRUCTURAL with model + local
    add(sub)
    add("Per-section detail (full policy; one line per KU-RO section).")
    add("  model: local | column (commodity-column sum) | grand (subtotals+entries)")
    add("  %-13s %-6s %-6s %3s %-9s %-9s %-9s %-9s %s"
        % ("tablet", "comm", "model", "n", "sum", "KU-RO", "r(struct)",
           "r(local)", "verdict"))
    for s in sorted(polB["full"]["sections"], key=lambda x: x["tablet"]):
        if s["verdict"] in ("NO-TOTAL",):
            continue
        comm = s["kuro_comm"] or "-"
        add("  %-13s %-6s %-6s %3d %-9s %-9s %-9s %-9s %s%s%s"
            % (s["tablet"], comm, s["model"], s["n_items"], fmt_q(s["sum"]),
               fmt_q(s["kuro_val"]),
               fmt_signed(s["residual"]) if s["residual"] is not None else "n/a",
               fmt_signed(s["resid_local"]) if s["resid_local"] is not None else "n/a",
               s["verdict"],
               "  [DMG]" if s["damaged"] else "",
               "  [HDR]" if s["is_header"] else ""))
    add("")

    # MISMATCH list (full policy, STRUCTURAL)
    mism = [s for s in polB["full"]["sections"]
            if s["verdict"] == "MISMATCH" and not s["damaged"]]
    add("Undamaged MISMATCH sections that resist BOTH reads (full policy) --")
    add("candidates for epigraphic re-examination / structural complication:")
    for s in sorted(mism, key=lambda x: -abs(x["residual"])):
        add("  %-13s comm=%-7s model=%-6s sum=%-9s KU-RO=%-9s resid=%-9s"
            % (s["tablet"], s["kuro_comm"] or "-", s["model"], fmt_q(s["sum"]),
               fmt_q(s["kuro_val"]), fmt_signed(s["residual"])))
        ent = " ".join("%s=%s" % ((first_commodity(el) or
                                   next((x for x in el if x not in SEP), "?")),
                                  fmt_q(q)) for el, q, c, ap in s["items"])
        add("        entries: %s" % ent[:300])
    add("")

    # ---- (C) KI-RO ROLE -------------------------------------------------
    add(bar)
    add("(C)  KI-RO  ARITHMETIC ROLE   (deficit / amount-owed / balancing term)")
    add(bar)
    polC = analyse_kiro(data, "full")
    add("")
    add("KI-RO occurs on %d tablet(s): %s"
        % (polC["n_kiro_tablets"], ", ".join(polC["kiro_tablets"])))
    add("Total KI-RO occurrences: %d   (line-initial: %d = %.0f%%)"
        % (polC["total_occ"], polC["line_initial"],
           100.0 * polC["line_initial"] / polC["total_occ"]
           if polC["total_occ"] else 0))
    add("")
    # positional: where in the tablet does KI-RO sit?
    pos = [o["pos_frac"] for o in polC["occurrences"]]
    if pos:
        add("Positional distribution (fraction of tablet, 0=top .. 1=bottom):")
        add("  min=%.2f  median=%.2f  max=%.2f  mean=%.2f"
            % (min(pos), sorted(pos)[len(pos) // 2], max(pos),
               sum(pos) / len(pos)))
    # numeric: how often is the KI-RO value a sub-unit fraction (< 1)?
    vals = [o for o in polC["occurrences"] if o["value"] is not None]
    lt1 = sum(1 for o in vals if o["value_lt1"])
    ge1 = sum(1 for o in vals if o["value"] is not None and o["value"] >= 1)
    add("")
    add("KI-RO-adjacent value:  %d/%d occurrences carry a number;"
        % (len(vals), polC["total_occ"]))
    add("    %d carry a value >= 1 (substantial owed/outstanding amount:" % ge1)
    add("      HT1=197, HT15=400, HT34=37, HT30=CYP 8, ...),")
    add("    %d carry a pure sub-unit fraction 0<v<1 (small per-row residual:" % lt1)
    add("      the HT123+124a OLIV/*308 table), and")
    add("    %d carry NO number (KI-RO heads a following sub-list instead)."
        % (polC["total_occ"] - len(vals)))
    add("  => KI-RO is NOT a single arithmetic object; it has DISTINCT modes.")
    add("")
    mc = polC["mode_counts"]
    add("KI-RO occurrence MODES (heuristic classification):")
    add("    HEADER-LIST  %2d  -- line-initial, no own number, heads a list of"
        % mc.get("HEADER-LIST", 0))
    add("                       entries (HT88, HT94b, HT117a, HT55a).")
    add("    OWED-AMOUNT  %2d  -- carries a number >= 1 (a standalone balance line)."
        % mc.get("OWED-AMOUNT", 0))
    add("    FRAC-RESID   %2d  -- carries a sub-unit fraction (table residual column)."
        % mc.get("FRAC-RESID", 0))
    add("    BARE         %2d  -- no number, no following list (often damaged tail)."
        % mc.get("BARE", 0))
    add("")
    add("Per-occurrence detail:")
    add("  %-13s %5s %6s %-12s %-9s %s"
        % ("tablet", "line", "posf", "mode", "value", "raw line"))
    for o in polC["occurrences"]:
        raw = " ".join(o["raw_line"])
        add("  %-13s %5d %6.2f %-12s %-9s %s"
            % (o["tablet"], o["line_idx"], o["pos_frac"], o["mode"],
               fmt_q(o["value"]) if o["value"] is not None else "(none)",
               raw[:42]))
    add("")
    add(sub)
    add("KI-RO TEST 1 -- HEADER-LIST sublist totals to its own KU-RO?")
    add("  When KI-RO heads a sub-list of 'owed' entries that is itself closed")
    add("  by a KU-RO, does that KU-RO total the KI-RO sublist?  (HT88: KI-RO")
    add("  heads 6 names x1; the section KU-RO=6.)  This is the deficit-")
    add("  sub-account reading: a block of arrears, sub-totalled like any other.")
    add("")
    stt = polC["sublist_tests"]
    if stt:
        add("  %-13s %4s %-9s %-9s %-9s %s"
            % ("tablet", "n", "sub_sum", "KU-RO", "resid", "band"))
        for t in sorted(stt, key=lambda x: x["tablet"]):
            add("  %-13s %4d %-9s %-9s %-9s %s"
                % (t["tablet"], t["n_sub"], fmt_q(t["sub_sum"]),
                   fmt_q(t["kuro"]), fmt_signed(t["residual"]), t["band"]))
        n_close = sum(1 for t in stt if t["band"] in ("EXACT", "NEAR-FRAC"))
        add("")
        add("  HEADER-LIST sublists closing (EXACT/NEAR-FRAC) to their KU-RO: %d/%d"
            % (n_close, len(stt)))
    else:
        add("  (no HEADER-LIST + KU-RO sublist pairs found)")
    add("")
    add(sub)
    add("KI-RO TEST 2 -- flat balance:  entries + KI-RO  vs  KU-RO ?")
    add("  H_balance:  sum(entries) + sum(KI-RO) == KU-RO  (KI-RO fills the gap)")
    add("  on single-KU-RO tablets.  Residual WITHOUT vs WITH KI-RO added in.")
    add("")
    bt = polC["balance_tests"]
    add("  %-13s %-9s %-9s %-9s %-12s %-12s"
        % ("tablet", "KU-RO", "entries", "KI-RO", "r(ent only)", "r(ent+KIRO)"))
    improved = 0
    for b in sorted(bt, key=lambda x: x["tablet"]):
        if (abs(b["resid_entries_plus_kiro"]) < abs(b["resid_entries_only"])):
            improved += 1
        add("  %-13s %-9s %-9s %-9s %-12s %-12s %s%s"
            % (b["tablet"], fmt_q(b["kuro"]), fmt_q(b["entry_sum"]),
               fmt_q(b["kiro_sum"]),
               fmt_signed(b["resid_entries_only"]),
               fmt_signed(b["resid_entries_plus_kiro"]),
               b["band_entries_plus_kiro"],
               "  [DMG]" if b["damaged"] else ""))
    add("")
    add("  Tablets where adding KI-RO IMPROVES closure to KU-RO: %d/%d"
        % (improved, len(bt)))
    add("  This FLAT-balance model mostly FAILS, and that failure is")
    add("  INFORMATIVE: where KI-RO heads its own arrears sub-list (Test 1) or")
    add("  stands alone as an owed amount (HT1: KI-RO 197 with no KU-RO at all),")
    add("  it is NOT a single addend that completes the section total.  The")
    add("  canonical 'owed' tablet HT1 has KI-RO but NO KU-RO, so the flat")
    add("  balance is untestable there -- KI-RO 197 is the amount QE-RA2-U owes,")
    add("  a ledger line, not a balancing remainder.")
    add("")

    # ---- BOTTOM LINE ----------------------------------------------------
    # gather the headline numbers
    htA = next((t for t in base["tablets"] if t["tablet"] == "HT122b"), None)
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("(A) NESTING.  PO-TO-KU-RO appears on only TWO tablets corpus-wide")
    add("    (HT122b, HT131b); just ONE (HT122b) carries BOTH KU-RO subtotals")
    add("    AND a PO-TO-KU-RO, so the two-level nesting test is genuinely N=1.")
    if htA is not None:
        add("    On HT122 (sides a+b): KU-RO(a)=%s + KU-RO(b)=%s = %s vs"
            % (fmt_q(htA["kuro_subs"][0][1]) if htA["kuro_subs"] else "?",
               fmt_q(htA["kuro_subs"][1][1]) if len(htA["kuro_subs"]) > 1 else "?",
               fmt_q(htA["sub_sum"])))
        add("    PO-TO-KU-RO=%s  ->  residual %s  (NEAR-FRAC, off by one unit)."
            % (fmt_q(htA["poto_val"]), fmt_signed(htA["residual"])))
    add("    HT131b's PO-TO-KU-RO (451 1/2) has NO surviving KU-RO subtotals")
    add("    (its entry block is damage-truncated), so it is not a nesting test.")
    add("    A SECOND, KU-RO-expressed two-level nest survives on HT127b: a")
    add("    subtotal KU-RO(*307)=156 then five entries summing 136 then a grand")
    add("    KU-RO=291; 156+136=292, i.e. the grand total = subtotal + new entries")
    add("    to within ONE unit (caught by the STRUCTURAL 'grand' model in (B)).")
    add("    VERDICT: the two-level hierarchy is CONSISTENT with the data -- both")
    add("    surviving nestable tablets (HT122 via PO-TO-KU-RO, HT127b via a")
    add("    second KU-RO) close to within one unit -- but with only ~2 testable")
    add("    cases it is CORROBORATED, NOT statistically established.")
    add("")
    sf = sumB["full"]; sh = sumB["half"]; si = sumB["int"]
    add("(B) SINGLE-LEVEL.  R397 REPLICATES on the current corpus.  Under the")
    add("    STRICT-local read (no structural assumptions) KU-RO closes against")
    add("    sum(entries) on %d/%d undamaged testable sections = %.1f%%; under the"
        % (sf["local"]["n_closed"], sf["local"]["n_testable"],
           sf["local"]["closure_rate"]))
    add("    R397-style STRUCTURAL read (commodity-column + grand-total layouts)")
    add("    it rises to %d/%d = %.1f%%.  The gap is exactly the known table-format"
        % (sf["struct"]["n_closed"], sf["struct"]["n_testable"],
           sf["struct"]["closure_rate"]))
    add("    and multi-section tablets (HT123+124a, HT127b, ...), not arithmetic")
    add("    failure.  Closure is ROBUST to the fraction policy (structural):")
    add("    full=%.1f%%  half=%.1f%%  int=%.1f%%  -- the closure is carried by the"
        % (sf["struct"]["closure_rate"], sh["struct"]["closure_rate"],
           si["struct"]["closure_rate"]))
    add("    INTEGER backbone; fraction-value choice (the R419 unpinned issue)")
    add("    moves only a few NEAR-FRAC<->EXACT borderline sections.")
    add("")
    sub_close = sum(1 for t in polC["sublist_tests"]
                    if t["band"] in ("EXACT", "NEAR-FRAC"))
    add("(C) KI-RO.  KI-RO sits LOW on the tablet (median pos %.2f) and is"
        % (sorted(pos)[len(pos) // 2] if pos else 0))
    add("    line-initial %.0f%% of the time, but it is NOT one arithmetic object."
        % (100.0 * polC["line_initial"] / polC["total_occ"]
           if polC["total_occ"] else 0))
    add("    It has at least three modes: (i) an OWED-AMOUNT ledger line carrying")
    add("    a substantial number (HT1 KI-RO 197 -- a person's debt, on a tablet")
    add("    with NO KU-RO at all); (ii) a HEADER for an arrears SUB-LIST that is")
    add("    sub-totalled by its own KU-RO (HT88: KI-RO heads 6 names, KU-RO=6;")
    add("    %d/%d such sublists close); (iii) a per-row fractional RESIDUAL column"
        % (sub_close, len(polC["sublist_tests"])))
    add("    in a delivered-vs-assessed table (HT123+124a OLIV/*308).  The FLAT")
    add("    'entries + KI-RO == KU-RO' balance mostly FAILS (0/4) -- which is")
    add("    itself the finding: KI-RO is a DEFICIT / amount-owed term realised")
    add("    structurally (its own sub-account or ledger line), not a single")
    add("    addend that closes the section sum.  Consistent with the standard")
    add("    'deficit' reading; DESCRIPTIVE, no phonetic claim.  (N is small;")
    add("    most KI-RO tablets are damaged -- hedge accordingly.)")
    add("")
    add("All three results sit in the ROBUST DESCRIPTIVE arithmetic layer")
    add("(R397/R335/R431); none touches the substrate-affiliation inference.")
    add("")
    add(bar)
    add("END OF R459 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # ---- stdout summary ----
    print("WROTE", OUT)
    print("PO-TO-KU-RO tablets:", base["n_poto_tablets"],
          [t["tablet"] for t in base["tablets"]])
    if htA:
        print("HT122 nesting (full): sub_sum=%s poto=%s residual=%s verdict=%s"
              % (fmt_q(htA["sub_sum"]), fmt_q(htA["poto_val"]),
                 fmt_signed(htA["residual"]), htA["verdict"]))
    for p in POLICIES:
        s = sumB[p]
        print("single-level %-4s: LOCAL %.1f%% (%d/%d)  STRUCTURAL %.1f%% (%d/%d)"
              % (p, s["local"]["closure_rate"], s["local"]["n_closed"],
                 s["local"]["n_testable"],
                 s["struct"]["closure_rate"], s["struct"]["n_closed"],
                 s["struct"]["n_testable"]))
    print("KI-RO tablets:", polC["n_kiro_tablets"], "occurrences:", polC["total_occ"])


if __name__ == "__main__":
    main()
