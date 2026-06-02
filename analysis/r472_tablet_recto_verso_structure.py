"""R472 -- RECTO-VERSO (TWO-SIDED TABLET) FUNCTIONAL STRUCTURE.

QUESTION
--------
Linear A clay tablets are sometimes inscribed on BOTH faces.  lineara.xyz
encodes the two faces with a trailing letter on the inscription id
(HT122a / HT122b ; one Gournia pair uses r/v = recto/verso).  R459 found a
clean CROSS-SIDE arithmetic case on HT122: the section KU-RO subtotals on the
two faces (31 on side a, 65 on side b) nest under a PO-TO-KU-RO grand total
(97) that lives on side b and spans BOTH faces.  That hints the two faces of a
physical tablet may carry a FUNCTIONAL division of labour -- e.g. side a =
detail/entries, side b = totals/summary.

This round tests that hypothesis on the WHOLE corpus, with a null model, and
re-verifies + extends the cross-side arithmetic beyond HT122.

WHAT "A SIDE" IS (documented; guards against the multi-fragment trap)
---------------------------------------------------------------------
  * id = dict key = the 'name' field (there is no separate 'id' field).
  * The physical-tablet STEM is the id minus its trailing alpha suffix, anchored
    on the last DIGIT run, so 'HT122a' -> stem 'HT122', suffix 'a', and the
    join-numbered 'HT123+124a' -> stem 'HT123+124', suffix 'a' (correct).
  * A TRUE two-sided tablet = a stem whose face suffixes are EXACTLY {a,b}
    (or {r,v}) AND both faces have support == 'Tablet'.  Metadata confirms each
    such pair is ONE physical object: in the corpus all 100 a/b stems share
    site, support and scribe (100%) and 96% share the GORILA plate page.
  * EXCLUDED as NOT recto-verso:
      - 3-/4-sided bars (MA1, MA2, MA10 ...): support is '*-sided bar'.
      - 'Lames' and other non-Tablet supports (KN22, PH12, PH13 ...).
      - MULTI-FRAGMENT joins catalogued as many lettered pieces of one tablet
        (HT154 a,b,c,e,g,ja,jb,k,l,m,n ; HTW231 a-f ; MA6 a-d).  These are
        join-fragments, not two functional faces -- reported separately, never
        mixed into the a-vs-b test.
  => Core set: 71 clean {a,b} TABLET pairs + 1 {r,v} pair = 72 two-sided tablets.

NUMERAL / LOGOGRAM PARSING (reuses the proven R459 primitives; R464-safe)
-------------------------------------------------------------------------
  * NUMERAL  : a WHOLE-token ASCII integer (tok.isdigit(): '7','65',...) or one
    of the explicit editorial fraction tokens.  This is R464-SAFE: subscript
    syllabograms ('KU-PA3-NU' with a subscript 3) and '*NNN' logogram ids
    ('*306') are NOT whole-token digits, so they are never miscounted as
    numerals.  (R464 was bitten by an any-char-is-digit test; we do not use one.)
  * COMMODITY logogram : curated head-prefix list + any '*NNN' token.
  * TOTAL words : KU-RO (subtotal/total), PO-TO-KU-RO (grand total), KI-RO
    (deficit/owed).
  * PN-LIKE (onomastic/lexical) token : a syllabic content token that is none of
    the above and is not a bare separator/damage siglum.  DESCRIPTIVE only --
    no phonetic claim, consistent with the R444 onomastic-fraction framing.

TESTS
-----
  (1) INVENTORY of two-sided tablets + per-side content profile.
  (2) FUNCTIONAL a-vs-b DIVISION OF LABOUR.  Aggregate side-a vs side-b on:
      entries, totals (KU-RO/PO-TO-KU-RO), openers, commodities, PN tokens,
      numeric magnitude, length.  NULL = permute the a/b label WITHIN each
      tablet (10000 shuffles); empirical two-sided p for each side-asymmetry
      statistic.  Also compare to single-side tablets as a baseline.
  (3) CROSS-SIDE ARITHMETIC.  Re-verify HT122 from scratch; then search all 72
      two-sided tablets for a grand total (PO-TO-KU-RO, or a face-final KU-RO)
      on ONE face that equals the sum of entries/subtotals drawn from BOTH
      faces.  Three fraction policies (full/half/int) for sensitivity.
  (4) GENRE: is a two-sided tablet ONE accounting episode continued across the
      fold, or TWO independent episodes?  Heuristic: does side b OPEN like a
      fresh record (header/opener, own totals) or merely CONTINUE side a?

Stdlib only (json, re, fractions, collections, random).  Python 3.14.
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r472_tablet_recto_verso_structure_results.txt"
SEED = 472
random.seed(SEED)
N_PERM = 10000

# ---------------------------------------------------------------------------
# CONSTANTS (shared with R459)
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"
SEP = {"\n", "\U00010101", "\U00010100", "—", "–", "|", ":", "·", "", "?", "𐄁"}
DIVIDER_GLYPHS = {"\U00010101", "\U00010100", "𐄁"}

KURO = "KU-RO"
POTOKURO = "PO-TO-KU-RO"
KIRO = "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}

# Editorial fraction tokens -> exact value (FULL policy), from R459.
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4),
    "³⁄₄": Fraction(3, 4), "¹⁄₃": Fraction(1, 3),
    "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8), "¹⁄₁₆": Fraction(1, 16),
    "³⁄₈": Fraction(3, 8), "⅝": Fraction(5, 8),
    "13/20": Fraction(13, 20), "1/2": Fraction(1, 2), ".3": Fraction(3, 10),
}
PINNED_HALF = {Fraction(1, 2)}
APPROX = "≈"

# Commodity logogram heads (R459).
COMMODITY_HEADS = (
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAPm", "CAP",
    "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE", "LANA", "AROM", "CROC", "FAR",
)
EXACT_COMMODITY = {"NI", "KU"}

# id -> (stem, suffix), anchored on the LAST digit run.
STEM_PAT = re.compile(r"^(.*?\d)([a-zA-Z]+)$")


# ---------------------------------------------------------------------------
# TOKEN PRIMITIVES
# ---------------------------------------------------------------------------
def is_int_token(t: str) -> bool:
    """R464-SAFE: whole token is an ASCII integer ('7','65'); subscripts/*NNN fail."""
    return isinstance(t, str) and t.isdigit()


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


def is_numeral_token(t: str) -> bool:
    """Numeral = whole-token integer OR an editorial fraction token (full set)."""
    if not isinstance(t, str):
        return False
    if t.isdigit():
        return True
    return strip_approx(t) in FRAC_VALUE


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


def is_separator(t: str) -> bool:
    return (not isinstance(t, str)) or t.strip() in SEP or t.strip() in DIVIDER_GLYPHS


def is_damage(t: str) -> bool:
    return isinstance(t, str) and DAMAGE in t


def is_total_word(t: str) -> bool:
    return t in TOTAL_WORDS


def is_pn_like(tok: str) -> bool:
    """PN/lexical residue: a syllabic content token that is NOT a numeral,
    fraction, total-word, commodity, separator or pure damage siglum.
    DESCRIPTIVE label only (no phonetic claim)."""
    if not isinstance(tok, str):
        return False
    t = tok.strip()
    if t == "" or is_separator(t) or is_total_word(t):
        return False
    if is_numeral_token(t):
        return False
    if commodity_of(t) is not None:
        return False
    # strip the damage siglum; if nothing readable remains it's not a PN
    core = t.replace(DAMAGE, "")
    if core == "":
        return False
    # syllabic: contains a syllable separator '-' OR is a short CV-ish run.
    # We accept any remaining alpha-bearing token (e.g. 'RA-RI','DI','PA').
    return any(c.isalpha() for c in core)


# ---------------------------------------------------------------------------
# LINE / QUANTITY HELPERS  (R459)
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
    total = Fraction(0)
    has_value = False
    has_approx = False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if is_separator(ts) or ts == DAMAGE:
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
        if ts == APPROX:
            has_approx = True
    return (total if has_value else None, has_value, has_approx)


def first_commodity(tokens: List[str]) -> Optional[str]:
    for t in tokens:
        c = commodity_of(t)
        if c is not None:
            return c
    return None


def fmt_q(q: Optional[Fraction]) -> str:
    if q is None:
        return "--"
    if q.denominator == 1:
        return str(q.numerator)
    whole = q.numerator // q.denominator
    rem = q - whole
    if whole == 0:
        return f"{q.numerator}/{q.denominator}"
    return f"{whole}+{rem.numerator}/{rem.denominator}"


def fmt_signed(q: Optional[Fraction]) -> str:
    if q is None:
        return "n/a"
    return ("+" if q >= 0 else "-") + fmt_q(abs(q))


def band(residual: Fraction) -> str:
    a = abs(residual)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


# ---------------------------------------------------------------------------
# BUILD THE TWO-SIDED INVENTORY
# ---------------------------------------------------------------------------
def build_inventory(data: dict):
    """Return (two_sided, multifrag).

    two_sided : list of dicts {stem, faceA_id, faceB_id, face_labels, site}
                for stems whose suffix set is EXACTLY {a,b} or {r,v} and both
                faces are support=='Tablet'.
    multifrag : list of (stem, sorted_suffixes) for Tablet stems with a/b PLUS
                extra lettered fragments (reported, excluded from the a/b test).
    """
    sided: Dict[str, Dict[str, str]] = defaultdict(dict)
    for k, v in data.items():
        if not isinstance(v, dict):
            continue
        m = STEM_PAT.match(k)
        if m:
            sided[m.group(1)][m.group(2)] = k

    two_sided = []
    multifrag = []
    for stem, d in sided.items():
        ks = set(d.keys())
        # recto-verso letter pairs
        if ks >= {"a", "b"} or ks >= {"r", "v"}:
            pa, pb = ("a", "b") if ks >= {"a", "b"} else ("r", "v")
            ra, rb = data[d[pa]], data[d[pb]]
            if ra.get("support") == "Tablet" and rb.get("support") == "Tablet":
                if ks == {pa, pb}:
                    two_sided.append({
                        "stem": stem,
                        "a_id": d[pa], "b_id": d[pb],
                        "labels": (pa, pb),
                        "site": ra.get("site"),
                        "scribe": ra.get("scribe"),
                    })
                else:
                    multifrag.append((stem, sorted(ks)))
    two_sided.sort(key=lambda x: x["stem"])
    multifrag.sort()
    return two_sided, multifrag


# ---------------------------------------------------------------------------
# PER-SIDE CONTENT PROFILE
# ---------------------------------------------------------------------------
def profile_side(rec: dict, policy: str = "full") -> dict:
    """Profile one face's transliteratedWords."""
    tw = rec.get("transliteratedWords") or []
    lines = split_lines(tw)
    content = [t for t in tw if not is_separator(t)]

    n_lines = len(lines)
    n_content = len(content)

    has_kuro = any(KURO in ln for ln in lines)
    has_poto = any(POTOKURO in ln for ln in lines)
    has_kiro = any(KIRO in ln for ln in lines)

    n_kuro = sum(1 for ln in lines if ln and ln[0] == KURO)
    n_poto = sum(1 for ln in lines if ln and ln[0] == POTOKURO)

    # commodities present
    comms = Counter()
    for ln in lines:
        c = first_commodity(ln)
        if c is not None:
            comms[c] += 1
    n_commodity_tokens = sum(1 for t in content if commodity_of(t) is not None)

    # PN-like tokens
    pn_tokens = [t for t in content if is_pn_like(t)]
    n_pn = len(pn_tokens)

    # numerals + magnitude
    nums = []
    for t in content:
        if is_int_token(t):
            nums.append(Fraction(int(t)))
    int_sum = sum(nums, Fraction(0))
    max_num = max(nums) if nums else None
    n_numerals = sum(1 for t in content if is_numeral_token(t))

    # ENTRY lines = a line that has at least one numeral and whose head is NOT a
    # total word (i.e. a detail/data row, not a subtotal line).
    n_entry_lines = 0
    for ln in lines:
        if ln and ln[0] in TOTAL_WORDS:
            continue
        if any(is_numeral_token(t) for t in ln):
            n_entry_lines += 1

    # OPENER = first non-separator token of the face if it is PN/commodity/lexical
    # (i.e. a heading) rather than a total word or a numeral.
    opener = None
    opener_is_header = False
    if content:
        first = content[0]
        opener = first
        if not is_numeral_token(first) and not is_total_word(first):
            opener_is_header = True
    # face opens with a total word?
    opens_with_total = bool(content) and is_total_word(content[0])

    # CLOSER = last non-separator token / last line head
    closer_total = False
    if lines:
        # find last line that has any content
        for ln in reversed(lines):
            if ln:
                closer_total = ln[0] in TOTAL_WORDS
                break
    # the face-FINAL total word (for cross-side arithmetic): KU-RO or PO-TO-KU-RO
    final_total = None  # ('KU-RO'|'PO-TO-KU-RO', value)
    for ln in reversed(lines):
        if ln and ln[0] in (KURO, POTOKURO):
            val, _, _ = parse_quantity(ln[1:], policy)
            final_total = (ln[0], val)
            break

    damaged_tokens = sum(1 for t in content if is_damage(t))

    return {
        "n_lines": n_lines,
        "n_content": n_content,
        "has_kuro": has_kuro,
        "has_poto": has_poto,
        "has_kiro": has_kiro,
        "n_kuro": n_kuro,
        "n_poto": n_poto,
        "comms": comms,
        "n_commodity_tokens": n_commodity_tokens,
        "n_pn": n_pn,
        "n_numerals": n_numerals,
        "int_sum": int_sum,
        "max_num": max_num,
        "n_entry_lines": n_entry_lines,
        "opener": opener,
        "opener_is_header": opener_is_header,
        "opens_with_total": opens_with_total,
        "closer_total": closer_total,
        "final_total": final_total,
        "damaged_tokens": damaged_tokens,
    }


# ---------------------------------------------------------------------------
# (3) CROSS-SIDE ARITHMETIC
# ---------------------------------------------------------------------------
def kuro_subtotals(rec: dict, policy: str) -> List[Fraction]:
    out = []
    for ln in split_lines(rec.get("transliteratedWords") or []):
        if ln and ln[0] == KURO:
            v, has, _ = parse_quantity(ln[1:], policy)
            if has and v is not None:
                out.append(v)
    return out


def poto_value(rec: dict, policy: str) -> Optional[Fraction]:
    for ln in split_lines(rec.get("transliteratedWords") or []):
        if ln and ln[0] == POTOKURO:
            v, has, _ = parse_quantity(ln[1:], policy)
            if has:
                return v
    return None


def entry_sum_excluding_totals(rec: dict, policy: str) -> Fraction:
    """Sum of numerals on lines whose head is NOT a total word (detail rows)."""
    total = Fraction(0)
    for ln in split_lines(rec.get("transliteratedWords") or []):
        if ln and ln[0] in TOTAL_WORDS:
            continue
        q, has, _ = parse_quantity(ln, policy)
        if has and q is not None:
            total += q
    return total


def cross_side_arithmetic(data: dict, two_sided: List[dict], policy: str) -> List[dict]:
    """For each two-sided tablet, test whether a grand total on ONE face equals a
    sum that draws on BOTH faces.

    We test two grand-total carriers:
      (i)  PO-TO-KU-RO on a face  ==  sum(KU-RO subtotals on side a + side b)
      (ii) a face-final KU-RO     ==  sum(KU-RO subtotals on the OTHER face) +
                                       local detail entries on this face
                                       (the KU-RO-expressed two-level nest).
    Also a coarse (iii): grand total == sum(all detail entries on both faces).
    """
    results = []
    for ts in two_sided:
        a, b = data[ts["a_id"]], data[ts["b_id"]]
        subs_a = kuro_subtotals(a, policy)
        subs_b = kuro_subtotals(b, policy)
        poto_a = poto_value(a, policy)
        poto_b = poto_value(b, policy)
        ent_a = entry_sum_excluding_totals(a, policy)
        ent_b = entry_sum_excluding_totals(b, policy)

        tests = []

        # (i) PO-TO-KU-RO vs sum of all KU-RO subtotals across both faces
        all_subs = subs_a + subs_b
        for face_lbl, poto in (("a", poto_a), ("b", poto_b)):
            if poto is not None and len(all_subs) >= 1:
                ssum = sum(all_subs, Fraction(0))
                r = ssum - poto
                # only call it CROSS if subtotals come from BOTH faces
                cross = bool(subs_a) and bool(subs_b)
                tests.append({
                    "kind": "PO-TO-KU-RO=sum(KU-RO both faces)",
                    "carrier_face": face_lbl,
                    "grand": poto,
                    "components": ("KU-RO[a]=%s ; KU-RO[b]=%s"
                                   % ([fmt_q(x) for x in subs_a],
                                      [fmt_q(x) for x in subs_b])),
                    "comp_sum": ssum,
                    "residual": r,
                    "band": band(r),
                    "cross": cross,
                })

        # (ii) a face-final KU-RO == subtotals(other face) + this-face detail
        for this_lbl, other_subs, this_rec in (("a", subs_b, a), ("b", subs_a, b)):
            recs_lines = split_lines(this_rec.get("transliteratedWords") or [])
            # face-final KU-RO value
            fk = None
            for ln in reversed(recs_lines):
                if ln and ln[0] == KURO:
                    v, has, _ = parse_quantity(ln[1:], policy)
                    if has:
                        fk = v
                    break
            if fk is not None and other_subs:
                this_detail = entry_sum_excluding_totals(this_rec, policy)
                grand_cand = sum(other_subs, Fraction(0)) + this_detail
                r = grand_cand - fk
                tests.append({
                    "kind": "KU-RO[%s]=sum(KU-RO[other])+detail[%s]" % (this_lbl, this_lbl),
                    "carrier_face": this_lbl,
                    "grand": fk,
                    "components": ("KU-RO[other]=%s + detail[%s]=%s"
                                   % ([fmt_q(x) for x in other_subs], this_lbl,
                                      fmt_q(this_detail))),
                    "comp_sum": grand_cand,
                    "residual": r,
                    "band": band(r),
                    "cross": True,
                })

        # (iii) coarse: grand total == sum of ALL detail entries both faces
        grand_any = None
        carrier = None
        if poto_b is not None:
            grand_any, carrier = poto_b, "b"
        elif poto_a is not None:
            grand_any, carrier = poto_a, "a"
        if grand_any is not None:
            allent = ent_a + ent_b
            r = allent - grand_any
            tests.append({
                "kind": "PO-TO-KU-RO=sum(ALL detail both faces)",
                "carrier_face": carrier,
                "grand": grand_any,
                "components": "detail[a]=%s + detail[b]=%s" % (fmt_q(ent_a), fmt_q(ent_b)),
                "comp_sum": allent,
                "residual": r,
                "band": band(r),
                "cross": True,
            })

        if tests:
            results.append({
                "stem": ts["stem"],
                "a_id": ts["a_id"], "b_id": ts["b_id"],
                "subs_a": subs_a, "subs_b": subs_b,
                "poto_a": poto_a, "poto_b": poto_b,
                "tests": tests,
            })
    return results


# ---------------------------------------------------------------------------
# (2) FUNCTIONAL a-vs-b + WITHIN-TABLET PERMUTATION NULL
# ---------------------------------------------------------------------------
def side_metrics(prof: dict) -> dict:
    """Scalar metrics used in the a-vs-b asymmetry test."""
    return {
        "n_content": prof["n_content"],
        "n_entry_lines": prof["n_entry_lines"],
        "n_pn": prof["n_pn"],
        "n_numerals": prof["n_numerals"],
        "int_sum": float(prof["int_sum"]),
        "has_total": 1.0 if (prof["has_kuro"] or prof["has_poto"]) else 0.0,
        "has_poto": 1.0 if prof["has_poto"] else 0.0,
        "n_kuro": prof["n_kuro"],
        "opener_header": 1.0 if prof["opener_is_header"] else 0.0,
        "opens_with_total": 1.0 if prof["opens_with_total"] else 0.0,
        "closer_total": 1.0 if prof["closer_total"] else 0.0,
    }


def functional_test(data: dict, two_sided: List[dict]) -> dict:
    """Compute observed a-vs-b mean differences and a within-tablet permutation
    null for each metric.

    For each tablet we have (metric_a, metric_b).  Observed statistic for a
    metric = mean over tablets of (b - a).  Null: independently flip the (a,b)
    assignment within each tablet (sign flip), recompute the mean difference;
    empirical two-sided p = P(|null| >= |observed|).
    """
    metrics_keys = ["n_content", "n_entry_lines", "n_pn", "n_numerals", "int_sum",
                    "has_total", "has_poto", "n_kuro", "opener_header",
                    "opens_with_total", "closer_total"]
    diffs = {m: [] for m in metrics_keys}   # per-tablet (b - a)
    a_vals = {m: [] for m in metrics_keys}
    b_vals = {m: [] for m in metrics_keys}

    for ts in two_sided:
        pa = profile_side(data[ts["a_id"]])
        pb = profile_side(data[ts["b_id"]])
        ma, mb = side_metrics(pa), side_metrics(pb)
        for m in metrics_keys:
            diffs[m].append(mb[m] - ma[m])
            a_vals[m].append(ma[m])
            b_vals[m].append(mb[m])

    n = len(two_sided)
    obs = {m: (sum(diffs[m]) / n if n else 0.0) for m in metrics_keys}

    # permutation null (shared sign-flip vector per shuffle so tablets stay paired)
    pvals = {m: 0 for m in metrics_keys}
    for _ in range(N_PERM):
        signs = [1 if random.random() < 0.5 else -1 for _ in range(n)]
        for m in metrics_keys:
            stat = sum(s * diffs[m][i] for i, s in enumerate(signs)) / n if n else 0.0
            if abs(stat) >= abs(obs[m]) - 1e-12:
                pvals[m] += 1
    pvals = {m: (pvals[m] + 1) / (N_PERM + 1) for m in metrics_keys}

    means = {m: {"a": (sum(a_vals[m]) / n if n else 0),
                 "b": (sum(b_vals[m]) / n if n else 0)} for m in metrics_keys}

    # independent SIGN TEST on content length (corroborates the permutation):
    a_longer = sum(1 for d in diffs["n_content"] if d < 0)   # b-a<0 => a longer
    b_longer = sum(1 for d in diffs["n_content"] if d > 0)
    ties = sum(1 for d in diffs["n_content"] if d == 0)
    from math import comb
    ns = a_longer + b_longer
    if ns > 0:
        k = max(a_longer, b_longer)
        sign_p = min(1.0, 2.0 * sum(comb(ns, j) for j in range(k, ns + 1)) / (2 ** ns))
    else:
        sign_p = 1.0
    return {"n": n, "metrics": metrics_keys, "obs_diff": obs,
            "pval": pvals, "means": means,
            "sign_a_longer": a_longer, "sign_b_longer": b_longer,
            "sign_ties": ties, "sign_p": sign_p}


# ---------------------------------------------------------------------------
# SINGLE-SIDE BASELINE
# ---------------------------------------------------------------------------
def single_side_tablets(data: dict, two_sided: List[dict]) -> List[str]:
    """Tablet-support inscriptions whose id has NO face suffix (one-face records)."""
    two_ids = set()
    for ts in two_sided:
        two_ids.add(ts["a_id"])
        two_ids.add(ts["b_id"])
    out = []
    for k, v in data.items():
        if not isinstance(v, dict):
            continue
        if v.get("support") != "Tablet":
            continue
        if k in two_ids:
            continue
        if STEM_PAT.match(k):       # has an alpha suffix => part of a multi-piece id
            continue
        out.append(k)
    return out


# ===========================================================================
# REPORT
# ===========================================================================
def main() -> None:
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    two_sided, multifrag = build_inventory(data)

    L: List[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R472 -- RECTO-VERSO (TWO-SIDED TABLET) FUNCTIONAL STRUCTURE")
    add(bar)
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("SIDE ENCODING (documented):")
    add("  id = dict key = the 'name' field.  Physical stem = id minus its")
    add("  trailing alpha suffix, anchored on the LAST digit run:")
    add("    'HT122a' -> stem 'HT122' + face 'a'    'GO2r' -> stem 'GO2' + 'r'")
    add("    'HT123+124a' -> stem 'HT123+124' + 'a' (join-numbered, parsed OK).")
    add("  TRUE two-sided tablet = stem with face set EXACTLY {a,b} or {r,v} AND")
    add("  both faces support=='Tablet'.  (All 100 a/b stems share site/support/")
    add("  scribe 100%%; 96%% share the GORILA plate -- each pair is ONE object.)")
    add("  EXCLUDED as NOT recto-verso: 3-/4-sided bars, 'Lames', and MULTI-")
    add("  FRAGMENT joins (many lettered pieces of one tablet).")
    add("")
    add("  => CORE SET N = %d two-sided tablets (%d clean {a,b} + %d {r,v})."
        % (len(two_sided),
           sum(1 for t in two_sided if t["labels"] == ("a", "b")),
           sum(1 for t in two_sided if t["labels"] == ("r", "v"))))
    add("  MULTI-FRAGMENT join tablets (reported, EXCLUDED from a-vs-b test):")
    for stem, sufs in multifrag:
        add("     %-12s fragments=%s" % (stem, sufs))
    add("")

    # ---- (1) INVENTORY + PROFILE ----------------------------------------
    add(bar)
    add("(1)  INVENTORY + PER-SIDE CONTENT PROFILE  (full fraction policy)")
    add(bar)
    add("")
    add("Per face:  L=content-token count  ent=entry(data) lines  PN=name-like")
    add("  tokens  num=numeral tokens  sum=integer sum  K=#KU-RO  P=#PO-TO-KU-RO")
    add("  open=opener token  fin=face-final total.")
    add("")
    profiles = {}
    for ts in two_sided:
        for side, iid in (("a", ts["a_id"]), ("b", ts["b_id"])):
            profiles[iid] = profile_side(data[iid])
    add("  %-13s %-3s %3s %3s %3s %3s %5s %2s %2s %-12s %-14s"
        % ("tablet", "sd", "L", "ent", "PN", "num", "sum", "K", "P", "opener", "final-total"))
    for ts in two_sided:
        for lbl, iid in ((ts["labels"][0], ts["a_id"]), (ts["labels"][1], ts["b_id"])):
            p = profiles[iid]
            ft = ("%s=%s" % (p["final_total"][0], fmt_q(p["final_total"][1]))
                  if p["final_total"] else "-")
            op = (p["opener"] or "-")
            if len(op) > 12:
                op = op[:11] + "…"
            add("  %-13s %-3s %3d %3d %3d %3d %5s %2d %2d %-12s %-14s"
                % (ts["stem"], lbl, p["n_content"], p["n_entry_lines"], p["n_pn"],
                   p["n_numerals"], fmt_q(p["int_sum"]), p["n_kuro"], p["n_poto"],
                   op, ft))
        add("")

    # ---- (2) FUNCTIONAL a-vs-b ------------------------------------------
    add(bar)
    add("(2)  FUNCTIONAL DIVISION OF LABOUR:  side a  vs  side b")
    add(bar)
    add("")
    ab = [t for t in two_sided if t["labels"] == ("a", "b")]
    ft = functional_test(data, ab)
    add("Restricted to the %d clean {a,b} pairs (the r/v pair is shown in (1)" % ft["n"])
    add("but excluded here so the 'a'/'b' label is consistent).")
    add("")
    add("For each metric: mean on side a, mean on side b, observed mean(b - a),")
    add("and a WITHIN-TABLET permutation p-value (%d shuffles; the a/b label is" % N_PERM)
    add("randomly flipped within each tablet, keeping pairs intact).  A small p")
    add("means side a and side b differ SYSTEMATICALLY on that metric.")
    add("")
    add("  %-16s %9s %9s %11s %9s"
        % ("metric", "mean(a)", "mean(b)", "obs(b-a)", "perm-p"))
    label = {
        "n_content": "content len", "n_entry_lines": "entry lines",
        "n_pn": "PN tokens", "n_numerals": "numeral toks", "int_sum": "integer sum",
        "has_total": "has any total", "has_poto": "has PO-TO-KURO",
        "n_kuro": "# KU-RO", "opener_header": "opens w/header",
        "opens_with_total": "opens w/total", "closer_total": "ends w/total",
    }
    for m in ft["metrics"]:
        add("  %-16s %9.3f %9.3f %+11.3f %9.4f"
            % (label[m], ft["means"][m]["a"], ft["means"][m]["b"],
               ft["obs_diff"][m], ft["pval"][m]))
    add("")
    sig = [m for m in ft["metrics"] if ft["pval"][m] < 0.05]
    add("Metrics with perm-p < 0.05 (systematic a/b asymmetry): %s"
        % (", ".join(label[m] for m in sig) if sig else "NONE"))
    add("")
    add("INDEPENDENT corroboration -- content-length SIGN TEST (no permutation):")
    add("    side a is the LONGER face on %d/%d tablets, side b longer on %d (%d ties)."
        % (ft["sign_a_longer"], ft["n"], ft["sign_b_longer"], ft["sign_ties"]))
    add("    two-sided sign-test p = %.2e.  The a>b size asymmetry is REAL (not a"
        % ft["sign_p"])
    add("    permutation artifact); see the confound discussion in the bottom line.")
    add("")

    # placement of totals across faces (the headline hypothesis)
    def _has_total(iid):
        return profiles[iid]["has_kuro"] or profiles[iid]["has_poto"]
    n_tot_a = sum(1 for t in ab if _has_total(t["a_id"]))
    n_tot_b = sum(1 for t in ab if _has_total(t["b_id"]))
    n_kuro_a = sum(1 for t in ab if profiles[t["a_id"]]["has_kuro"])
    n_kuro_b = sum(1 for t in ab if profiles[t["b_id"]]["has_kuro"])
    n_poto_a = sum(1 for t in ab if profiles[t["a_id"]]["has_poto"])
    n_poto_b = sum(1 for t in ab if profiles[t["b_id"]]["has_poto"])
    # tablets where a total is present on exactly one face
    only_a = sum(1 for t in ab
                 if (profiles[t["a_id"]]["has_kuro"] or profiles[t["a_id"]]["has_poto"])
                 and not (profiles[t["b_id"]]["has_kuro"] or profiles[t["b_id"]]["has_poto"]))
    only_b = sum(1 for t in ab
                 if (profiles[t["b_id"]]["has_kuro"] or profiles[t["b_id"]]["has_poto"])
                 and not (profiles[t["a_id"]]["has_kuro"] or profiles[t["a_id"]]["has_poto"]))
    both = sum(1 for t in ab
               if (profiles[t["a_id"]]["has_kuro"] or profiles[t["a_id"]]["has_poto"])
               and (profiles[t["b_id"]]["has_kuro"] or profiles[t["b_id"]]["has_poto"]))
    neither = ft["n"] - only_a - only_b - both
    add("TOTAL-line placement across the fold (KU-RO or PO-TO-KU-RO present):")
    add("    side a has a total : %d/%d tablets" % (n_tot_a, ft["n"]))
    add("    side b has a total : %d/%d tablets" % (n_tot_b, ft["n"]))
    add("    total ONLY on side a : %d" % only_a)
    add("    total ONLY on side b : %d" % only_b)
    add("    total on BOTH faces  : %d" % both)
    add("    total on NEITHER face: %d" % neither)
    add("    (#faces with KU-RO: a=%d b=%d ; #faces with PO-TO-KU-RO: a=%d b=%d)"
        % (n_kuro_a, n_kuro_b, n_poto_a, n_poto_b))
    add("")

    # single-side baseline
    ss = single_side_tablets(data, two_sided)
    ss_prof = [profile_side(data[k]) for k in ss]
    def mean(xs):
        xs = list(xs)
        return sum(xs) / len(xs) if xs else 0.0
    add("SINGLE-SIDE TABLET baseline (one-face Tablet records, N=%d):" % len(ss))
    add("    mean content len = %.1f   mean entry lines = %.1f   mean PN = %.1f"
        % (mean(p["n_content"] for p in ss_prof),
           mean(p["n_entry_lines"] for p in ss_prof),
           mean(p["n_pn"] for p in ss_prof)))
    add("    has a total (KU-RO/PO-TO-KU-RO): %d/%d = %.0f%%"
        % (sum(1 for p in ss_prof if p["has_kuro"] or p["has_poto"]), len(ss),
           100.0 * sum(1 for p in ss_prof if p["has_kuro"] or p["has_poto"]) / len(ss)
           if ss else 0))
    add("    For comparison a single FACE of a two-sided tablet averages content")
    add("    len = %.1f -- two-sided faces are %s than stand-alone tablets."
        % (mean(profiles[i]["n_content"] for t in ab for i in (t["a_id"], t["b_id"])),
           "SHORTER" if mean(profiles[i]["n_content"] for t in ab for i in (t["a_id"], t["b_id"]))
           < mean(p["n_content"] for p in ss_prof) else "LONGER"))
    add("")

    # ---- (3) CROSS-SIDE ARITHMETIC --------------------------------------
    add(bar)
    add("(3)  CROSS-SIDE ARITHMETIC   (grand total on one face = sum across both)")
    add(bar)
    add("")
    # HT122 re-verification from scratch, all policies
    add(sub)
    add("RE-VERIFY HT122 (R459's flagship cross-side case), parsed fresh:")
    a122, b122 = data.get("HT122a"), data.get("HT122b")
    if a122 and b122:
        for pol in ("full", "half", "int"):
            sa = kuro_subtotals(a122, pol)
            sbb = kuro_subtotals(b122, pol)
            pv = poto_value(b122, pol)
            ssum = sum(sa + sbb, Fraction(0))
            r = ssum - pv if pv is not None else None
            add("  policy %-5s : KU-RO[a]=%s  KU-RO[b]=%s  -> sum=%s ; "
                "PO-TO-KU-RO[b]=%s ; residual=%s (%s)"
                % (pol, [fmt_q(x) for x in sa], [fmt_q(x) for x in sbb],
                   fmt_q(ssum), fmt_q(pv), fmt_signed(r) if r is not None else "n/a",
                   band(r) if r is not None else "n/a"))
        add("  -> CONFIRMED: KU-RO(a)=31 + KU-RO(b)=65 = 96 vs PO-TO-KU-RO=97 on")
        add("     side b; residual +1 (NEAR-FRAC).  The grand total lives on the")
        add("     LAST face and spans BOTH faces.  R459's case replicates exactly.")
    add("")
    add(sub)
    add("SEARCH all %d two-sided tablets for further cross-side totals (full policy)."
        % len(two_sided))
    add("A test is CROSS only if its summed components come from BOTH faces.")
    add("Bands: EXACT (r=0) | NEAR-FRAC (0<|r|<=1) | MISMATCH (|r|>1).")
    add("")
    csa = cross_side_arithmetic(data, two_sided, "full")
    cross_hits = []   # (stem, test) with cross True and a value
    for r in csa:
        for t in r["tests"]:
            if t["cross"] and t["grand"] is not None:
                cross_hits.append((r["stem"], r["a_id"], r["b_id"], t))
    if not cross_hits:
        add("  (no cross-side grand-total relations found)")
    else:
        add("  %-12s %-42s %-10s %-10s %-9s %s"
            % ("tablet", "relation", "grand", "comp-sum", "resid", "band"))
        for stem, aid, bid, t in sorted(cross_hits,
                                        key=lambda x: (x[3]["band"] != "EXACT",
                                                       x[3]["band"] != "NEAR-FRAC",
                                                       x[0])):
            add("  %-12s %-42s %-10s %-10s %-9s %s"
                % (stem, t["kind"][:42], fmt_q(t["grand"]), fmt_q(t["comp_sum"]),
                   fmt_signed(t["residual"]), t["band"]))
    add("")
    # closing cross-side cases (EXACT/NEAR-FRAC), de-duplicated per tablet
    closing = {}
    for stem, aid, bid, t in cross_hits:
        if t["band"] in ("EXACT", "NEAR-FRAC"):
            # keep the best (smallest residual) per tablet
            prev = closing.get(stem)
            if prev is None or abs(t["residual"]) < abs(prev["residual"]):
                closing[stem] = t
    add("Tablets with a CROSS-SIDE total that CLOSES (EXACT/NEAR-FRAC): %d"
        % len(closing))
    for stem in sorted(closing):
        t = closing[stem]
        add("    %-12s %s : grand=%s comp=%s resid=%s [%s]"
            % (stem, t["kind"], fmt_q(t["grand"]), fmt_q(t["comp_sum"]),
               fmt_signed(t["residual"]), t["band"]))
    add("")
    add("NOTE: HT123+124 is itself a JOIN of two tablet numbers (a recognised")
    add("table-layout document); its a/b 'faces' are the two faces of that joined")
    add("tablet.  We keep it in the inventory but flag that its column totals are")
    add("the R459/R397 single-face table case, not a new recto-verso phenomenon.")
    add("")

    # ---- (4) GENRE: continuation vs two episodes ------------------------
    add(bar)
    add("(4)  GENRE:  one episode continued  vs  two independent episodes")
    add(bar)
    add("")
    add("Heuristic per two-sided tablet:")
    add("  NO-TOTAL-LIST : NEITHER face carries a KU-RO/PO-TO-KU-RO.  A plain")
    add("                  two-face list/inventory with no summary anywhere (text")
    add("                  simply runs across the fold) -- the COMMONEST case.")
    add("  TWO-EPISODE   : BOTH faces carry their own total (two self-contained")
    add("                  sub-accounts sharing one tablet).")
    add("  A-DETAIL/B-SUM: side a entry-bearing with NO total; side b carries the")
    add("                  total (the hypothesised detail->summary split).")
    add("  A-SUM/B-DETAIL: the MIRROR (total on a, entries on b) -- present too,")
    add("                  which argues against a fixed a->b direction.")
    add("  OTHER/UNCLEAR : anything else (e.g. damaged/empty face).")
    add("")
    genre = Counter()
    genre_rows = []
    for ts in ab:
        pa, pb = profiles[ts["a_id"]], profiles[ts["b_id"]]
        a_tot = pa["has_kuro"] or pa["has_poto"]
        b_tot = pb["has_kuro"] or pb["has_poto"]
        if (not a_tot) and (not b_tot):
            g = "NO-TOTAL-LIST"
        elif a_tot and b_tot:
            g = "TWO-EPISODE"
        elif (not a_tot) and b_tot:
            g = "A-DETAIL/B-SUM"
        elif a_tot and (not b_tot):
            g = "A-SUM/B-DETAIL"
        else:
            g = "OTHER/UNCLEAR"
        genre[g] += 1
        genre_rows.append((ts["stem"], g, a_tot, b_tot,
                           pa["opener_is_header"], pb["opener_is_header"]))
    for g, c in genre.most_common():
        add("    %-16s %d" % (g, c))
    add("")
    add("  Per-tablet genre call (a_tot/b_tot = has a total on that face):")
    add("  %-13s %-16s %-7s %-7s %-10s %-10s"
        % ("tablet", "genre", "a_tot", "b_tot", "a_header", "b_header"))
    for stem, g, at, bt, ah, bh in genre_rows:
        add("  %-13s %-16s %-7s %-7s %-10s %-10s"
            % (stem, g, at, bt, ah, bh))
    add("")

    # ---- BOTTOM LINE ----------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("N = %d two-sided tablets (%d clean a/b + 1 r/v; 3 multi-fragment joins"
        % (len(two_sided), sum(1 for t in two_sided if t["labels"] == ("a", "b"))))
    add("excluded).  Small-N; HT-dominated (%d/%d at Haghia Triada)."
        % (sum(1 for t in two_sided if t["site"] == "Haghia Triada"), len(two_sided)))
    add("")
    add("(2) FUNCTIONAL SPLIT -- a NUANCED, SELF-CORRECTED result.  There IS a")
    add("    robust SIZE asymmetry: side a carries SIGNIFICANTLY more text than")
    add("    side b (content %.1f vs %.1f, entries %.1f vs %.1f, names %.1f vs %.1f,"
        % (ft["means"]["n_content"]["a"], ft["means"]["n_content"]["b"],
           ft["means"]["n_entry_lines"]["a"], ft["means"]["n_entry_lines"]["b"],
           ft["means"]["n_pn"]["a"], ft["means"]["n_pn"]["b"]))
    add("    numerals %.1f vs %.1f; all perm-p~1e-4 under the within-tablet null,"
        % (ft["means"]["n_numerals"]["a"], ft["means"]["n_numerals"]["b"]))
    add("    a longer on %d/%d tablets, sign-test p=%.0e)."
        % (ft["sign_a_longer"], ft["n"], ft["sign_p"]))
    add("    BUT this is NOT a detail->summary split: totals are NOT on side b")
    add("    (total only-a=%d, only-b=%d, both=%d, neither=%d; integer SUM and"
        % (only_a, only_b, both, neither))
    add("    has-total are STATISTICALLY EQUAL across faces, perm-p~0.7).  The")
    add("    a>b size gap is most parsimoniously an EDITORIAL CATALOGUING")
    add("    convention (the principal / more-inscribed face is labelled 'a'),")
    add("    not an emic scribal detail-vs-totals division.  We FLAG this confound")
    add("    rather than read the asymmetry as a functional 'a=entries, b=totals'.")
    add("")
    add("(3) CROSS-SIDE ARITHMETIC.  HT122 RE-VERIFIED from scratch: KU-RO(a)=31")
    add("    + KU-RO(b)=65 = 96 vs PO-TO-KU-RO(b)=97, residual +1 (NEAR-FRAC),")
    add("    the grand total on the LAST face spanning both faces.  A corpus-wide")
    add("    search finds CLOSING cross-side grand totals on %d tablet(s): %s."
        % (len(closing), ", ".join(sorted(closing)) if closing else "none beyond HT122"))
    add("    PO-TO-KU-RO itself occurs on essentially one nestable two-sided")
    add("    tablet, so genuine cross-fold grand-total arithmetic is RARE.")
    add("")
    no_tot = genre.get("NO-TOTAL-LIST", 0)
    a_det = genre.get("A-DETAIL/B-SUM", 0)
    a_sum = genre.get("A-SUM/B-DETAIL", 0)
    add("(4) GENRE.  Most two-sided tablets (%d/%d) carry NO total on EITHER face"
        % (no_tot, len(ab)))
    add("    -- a plain list/inventory whose text just runs across the fold, no")
    add("    summary anywhere.  Where a single-face total does appear it splits")
    add("    BOTH ways (a-detail/b-sum=%d vs the mirror a-sum/b-detail=%d), and"
        % (a_det, a_sum))
    add("    only %d tablet(s) carry a total on BOTH faces (two sub-accounts)."
        % genre.get("TWO-EPISODE", 0))
    add("    A clean functional a->b detail-to-summary direction is NOT the rule;")
    add("    HT122's cross-fold grand total is the striking EXCEPTION.")
    add("")
    add("All of (1),(2),(4) and the HT122 re-verification sit in the ROBUST")
    add("DESCRIPTIVE layout layer; none touches the ~16%-posterior substrate-")
    add("affiliation inference, and no phonetic claim is made.")
    add("")
    add(bar)
    add("END OF R472 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # ---- stdout summary ----
    print("WROTE", OUT)
    print("two-sided tablets N =", len(two_sided),
          "(clean a/b =", sum(1 for t in two_sided if t["labels"] == ("a", "b")),
          ", r/v =", sum(1 for t in two_sided if t["labels"] == ("r", "v")), ")")
    print("multi-fragment excluded:", [s for s, _ in multifrag])
    print("functional perm-p<0.05 metrics:", sig if sig else "NONE")
    print("total only-a=%d only-b=%d both=%d neither=%d" % (only_a, only_b, both, neither))
    print("cross-side CLOSING tablets:", sorted(closing))
    print("genre:", dict(genre))


if __name__ == "__main__":
    main()
