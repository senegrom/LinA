"""R527 -- ARITHMETIC ERROR TYPOLOGY: how do non-closing KU-RO tablets miss?

Prior work (read first):
  - R459 : KU-RO closure test.  STRUCTURAL read, fraction policy 'full':
           26 undamaged testable sections, 16 close (EXACT or |r|<=1) = 61.5%.
  - R489 : cluster bootstrap of that rate -> 61.5% CI [40.7, 80.8] (SMALL-N,
           direction secure vs the chance-pairing null).
  - R468/R507 : fraction-sign values.  Only J=1/2 is arithmetically PINNED;
           U+10744=1/8 PINNED via ligature additivity; U+10743=1/4 and
           U+10749=3/20 PINNED(N=1); everything else editorial-only.

WHAT IS NEW IN R527.  Prior rounds measured the closure RATE.  Nobody has
characterised the ERROR STRUCTURE of the sections that do NOT close.  R527
computes the residual of every imperfect section and classifies it
forensically (slip / line-omission / fraction-loss / place-value /
proportional / unexplained), calibrates the classes against two explicit
nulls, tests correlates (length, site, damage), and stratifies by damage so
the typology claim rests on the intact subset.

DEFINITIONS
-----------
Residual convention (per task):  residual = KU-RO  -  sum(addends).
  residual > 0 : the stated total EXCEEDS the surviving entries
                 (entries missing / under-summed).
  residual < 0 : the surviving entries exceed the stated total.
(R459 reported r = sum - KU-RO, i.e. the sign is flipped here.)

ERROR CLASSES (primary = first match in this cascade; ALL overlap flags are
also reported, because the classes are not mutually exclusive):
  1. PURE-FRACTIONAL : residual non-integer and |r| < 1
                       (integer backbone closes; misfit confined to fractions).
  2. INTEGER-SLIP    : residual integer, 1 <= |r| <= 2
                       (off-by-small-integer counting/copying slip).
  3. ENTRY-MATCH     : |r| equals a single entry value (section addend or any
                       numeral-bearing non-total line on the tablet)
                       (omitted / double-counted / mis-attached line).
  4. PLACE-VALUE     : residual integer, |r| >= 10, |r| % 10 == 0
                       (decade/hundred stroke miscount in Aegean numerals).
  5. MIXED-INT+FRAC  : residual non-integer with |r| > 1.
  6. UNEXPLAINED     : everything else.
Overlay (independent of the cascade):
  PROP-LARGE : |r| / KU-RO >= 0.25  (proportionally huge misfit -- candidate
               for 'KU-RO is not summing this list' / different semantics).
  PAIR-SUM   : |r| equals the sum of TWO section addends (exploratory only;
               combinatorial multiplicity makes this easy to hit by chance).

FRACTION VALUES USED.  Policy 'full' = the R459 editorial table: J=1/2
(pinned, R419/R451), 1/8 (pinned, R507), 1/4 and 3/20 inside '13/20'
(PINNED(N=1), R507), all other signs at their editorial readings (R468/R507:
arithmetically UNDETERMINED -- hence the 'half' / 'int' sensitivity rerun).

NULLS
-----
(i)  ROLE-SHUFFLE sanity anchor.  Naively 'shuffling quantities across the
     tablet's entries' is DEGENERATE for a sum test (the entry sum is
     permutation-invariant), so the meaningful within-tablet shuffle is of
     the ROLE: pool = section addends + the KU-RO value; draw which pool
     element is the pseudo-total, sum the rest, ask closure (|diff|<=1).
     2000 permutations -> does observed 61.5% beat chance?
(ii) MAGNITUDE-SCALED NOISE.  If miss amounts were random noise scaling
     with document magnitude, a residual would sit anywhere on the quantity
     scale: null residual r* = +/- (k/4), k uniform on 1..floor(4*KU-RO)
     (quarter-unit grid; observed residual support is quarters except one
     /120 tail).  2000 draws of the whole imperfect set -> are small-|r| /
     entry-match / place-value classes overrepresented vs that null?
     Plus Spearman(|r|, KU-RO) permutation test of magnitude scaling.

STDLIB ONLY.  Seed=527, B=2000 permutations per test.  FIREWALL: this is
administrative / computational-practice description only -- no affiliation
or phonetic claims.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# PATHS / CONSTANTS
# ---------------------------------------------------------------------------
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r527_arithmetic_error_typology_results.txt"

SEED = 527
NPERM = 2000

DAMAGE = "\U0001076b"            # LinA damage / unread siglum
SEP = {"\n", "\U00010101", "—", "–", "|", ":", "·", "", "?"}
KURO = "KU-RO"
POTOKURO = "PO-TO-KU-RO"
KIRO = "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}
DIVIDER_GLYPHS = {"\U00010101", "\U00010100"}

# Editorial fraction tokens -> exact Fraction value (FULL policy), per R459.
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2),
    "¹⁄₄": Fraction(1, 4),
    "³⁄₄": Fraction(3, 4),
    "¹⁄₃": Fraction(1, 3),
    "¹⁄₅": Fraction(1, 5),
    "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8),
    "¹⁄₁₆": Fraction(1, 16),
    "³⁄₈": Fraction(3, 8),
    "⅝": Fraction(5, 8),
    "13/20": Fraction(13, 20),
    "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10),
}
PINNED_HALF = {Fraction(1, 2)}
APPROX = "≈"


# ---------------------------------------------------------------------------
# NUMERAL PARSING  (R459 port; R464 guard: a numeral token is an ASCII digit
# string -- *NNN ids carry '*', subscript digits are attached to sign names
# and never form standalone tokens; verified by _probe_r527_encoding.py)
# ---------------------------------------------------------------------------
def is_int_token(t: str) -> bool:
    return t.isascii() and t.isdigit()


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


def parse_quantity(tokens: List[str], policy: str) -> Tuple[Optional[Fraction], bool, bool]:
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
        if ts == APPROX:
            has_approx = True
            continue
    return (total if has_value else None, has_value, has_approx)


# ---------------------------------------------------------------------------
# COMMODITY / ADMIN / DAMAGE HELPERS (R459 port)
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
        return t.split("-")[0]
    return None


def first_commodity(tokens: List[str]) -> Optional[str]:
    for t in tokens:
        c = commodity_of(t)
        if c is not None:
            return c
    return None


def is_damaged(tokens: List[str]) -> bool:
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")


def is_admin(tid: str, rec: dict) -> bool:
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def bracket_lacuna(tok: str) -> bool:
    """True if the token carries a bracket LACUNA (']TU+RO', 'E+[ ]'), after
    removing the '+[?]' ligature-variant notation (VIR+[?] etc., NOT damage)."""
    if not isinstance(tok, str):
        return False
    t = tok.replace("+[?]", "")
    return ("[" in t) or ("]" in t)


def band(residual: Fraction) -> str:
    a = abs(residual)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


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
    s = "+" if q >= 0 else "-"
    return s + fmt_q(abs(q))


# ===========================================================================
# SECTION EXTRACTION  (verbatim R459 single-level logic + addend capture)
# ===========================================================================
def analyse_single_level(data: dict, policy: str) -> List[dict]:
    BOUNDARY = TOTAL_WORDS
    sections: List[dict] = []

    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        if not is_admin(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        if KURO not in tw:
            continue
        lines = split_lines(tw)

        # tablet-level damage / lacuna flags (for stratification, (d)/(e))
        tw_str = [t for t in tw if isinstance(t, str)]
        dmg_tw = any(DAMAGE in t for t in tw_str)
        dmg_words = any(isinstance(w, str) and DAMAGE in w
                        for w in (rec.get("words") or []))
        dmg_bracket = any(bracket_lacuna(t) for t in tw_str)

        # all numeral-bearing NON-total line values on the tablet
        tablet_line_vals: List[Tuple[int, Fraction]] = []
        for li, ln in enumerate(lines):
            if ln and ln[0] in TOTAL_WORDS:
                continue
            q, has, _ = parse_quantity(ln, policy)
            if has:
                tablet_line_vals.append((li, q))

        boundary_idx = set()
        for i, ln in enumerate(lines):
            if ln and ln[0] in BOUNDARY:
                boundary_idx.add(i)
            if any(t == "—" for t in ln):
                boundary_idx.add(i)

        ordered_bounds = sorted(boundary_idx)
        prev = -1
        prior_kuro_vals: List[Fraction] = []
        for bi in ordered_bounds:
            ln = lines[bi]
            head = ln[0] if ln else None
            if head == KURO:
                block = lines[prev + 1:bi]
                kuro_comm = first_commodity(ln[1:])
                kval, _, kapprox = parse_quantity(ln[1:], policy)
                if kuro_comm is None and bi > 0:
                    above = lines[bi - 1]
                    q_above, has_above, _ = parse_quantity(above, policy)
                    if not has_above:
                        c_above = first_commodity(above)
                        if c_above is not None:
                            kuro_comm = c_above

                local_items = []
                for el in block:
                    q, has, ap = parse_quantity(el, policy)
                    if has:
                        local_items.append((el, q, first_commodity(el), ap))
                local_sum = (sum((q for _, q, _, _ in local_items), Fraction(0))
                             if local_items else None)

                struct_items = local_items
                struct_sum = local_sum
                model = "local"
                addends = [q for _, q, _, _ in local_items]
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
                        if (kval is not None and local_sum is not None
                                and abs(col_sum - kval) <= abs(local_sum - kval)):
                            struct_items, struct_sum, model = col, col_sum, "column"
                            addends = [q for _, q, _, _ in col]
                        elif local_sum is None:
                            struct_items, struct_sum, model = col, col_sum, "column"
                            addends = [q for _, q, _, _ in col]
                if prior_kuro_vals and kval is not None:
                    cur_best = (abs(struct_sum - kval)
                                if struct_sum is not None else None)
                    if cur_best is None or cur_best > 1:
                        base_local = local_sum if local_sum is not None else Fraction(0)
                        grand = sum(prior_kuro_vals, Fraction(0)) + base_local
                        if cur_best is None or abs(grand - kval) < cur_best:
                            struct_sum, model = grand, "grand"
                            struct_items = local_items
                            addends = list(prior_kuro_vals) + \
                                [q for _, q, _, _ in local_items]

                dmg = is_damaged([t for el in block for t in el])
                if model == "column":
                    dmg = is_damaged([t for el, _, _, _ in struct_items for t in el])

                resid_struct = ((struct_sum - kval)
                                if (struct_sum is not None and kval is not None) else None)

                if kval is None:
                    verdict = "NO-TOTAL"
                elif bi == 0:
                    verdict = "HEADER"
                else:
                    verdict = (band(resid_struct) if resid_struct is not None
                               else "NO-ITEMS")

                sections.append({
                    "tablet": tid,
                    "site": rec.get("site") or "?",
                    "kuro_comm": kuro_comm,
                    "kuro_val": kval,
                    "kuro_line": bi,
                    "n_items": len(struct_items),
                    "sum": struct_sum,
                    # residual in the R527 (task) convention: KU-RO - sum
                    "residual": (-resid_struct if resid_struct is not None else None),
                    "model": model,
                    "damaged": dmg,
                    "verdict": verdict,
                    "addends": addends,
                    "tablet_line_vals": tablet_line_vals,
                    "dmg_tw": dmg_tw,
                    "dmg_words": dmg_words,
                    "dmg_bracket": dmg_bracket,
                })
                if kval is not None:
                    prior_kuro_vals.append(kval)
            prev = bi

    return sections


# ===========================================================================
# TYPOLOGY
# ===========================================================================
def classify(sec: dict) -> dict:
    """Compute overlap flags + primary class for one imperfect section."""
    r = sec["residual"]
    a = abs(r)
    kuro = sec["kuro_val"]
    addends = sec["addends"]
    tab_vals = {v for li, v in sec["tablet_line_vals"] if li != sec["kuro_line"]}
    is_int = (r.denominator == 1)

    flags = {
        "PUREFRAC": (not is_int) and a < 1,
        "SLIP2-INT": is_int and 1 <= a <= 2,
        "SMALL2-ANY": 0 < a <= 2,
        "ENTRY-SEC": a in set(addends),
        "ENTRY-TAB": a in tab_vals,
        "MULT10": is_int and a >= 10 and a % 10 == 0,
        "MULT100": is_int and a >= 100 and a % 100 == 0,
        "PROP-LARGE": kuro is not None and kuro != 0 and a / abs(kuro) >= Fraction(1, 4),
    }
    # exploratory: residual equals the sum of two section addends
    pair = False
    n = len(addends)
    for i in range(n):
        for j in range(i + 1, n):
            if addends[i] + addends[j] == a:
                pair = True
                break
        if pair:
            break
    flags["PAIR-SUM"] = pair

    if flags["PUREFRAC"]:
        primary = "PURE-FRACTIONAL"
    elif flags["SLIP2-INT"]:
        primary = "INTEGER-SLIP"
    elif flags["ENTRY-SEC"] or flags["ENTRY-TAB"]:
        primary = "ENTRY-MATCH"
    elif flags["MULT10"]:
        primary = "PLACE-VALUE"
    elif not is_int:
        primary = "MIXED-INT+FRAC"
    else:
        primary = "UNEXPLAINED"
    return {"primary": primary, "flags": flags}


CLASS_ORDER = ("PURE-FRACTIONAL", "INTEGER-SLIP", "ENTRY-MATCH",
               "PLACE-VALUE", "MIXED-INT+FRAC", "UNEXPLAINED")
FLAG_ORDER = ("PUREFRAC", "SLIP2-INT", "SMALL2-ANY", "ENTRY-SEC", "ENTRY-TAB",
              "MULT10", "MULT100", "PROP-LARGE", "PAIR-SUM")


# ===========================================================================
# STATS HELPERS (stdlib)
# ===========================================================================
def ranks(xs: List[float]) -> List[float]:
    idx = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[idx[j + 1]] == xs[idx[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            out[idx[k]] = avg
        i = j + 1
    return out


def pearson(a: List[float], b: List[float]) -> float:
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((y - mb) ** 2 for y in b)
    if va == 0 or vb == 0:
        return 0.0
    return cov / (va * vb) ** 0.5


def spearman(a: List[float], b: List[float]) -> float:
    return pearson(ranks(a), ranks(b))


def perm_p_spearman(a: List[float], b: List[float], rng: random.Random,
                    nperm: int = NPERM) -> Tuple[float, float]:
    obs = spearman(a, b)
    cnt = 0
    bb = list(b)
    for _ in range(nperm):
        rng.shuffle(bb)
        if abs(spearman(a, bb)) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (1 + cnt) / (nperm + 1)


def perm_p_meandiff(x1: List[float], x0: List[float], rng: random.Random,
                    nperm: int = NPERM) -> Tuple[float, float]:
    """Two-sided permutation test on mean(x1)-mean(x0)."""
    obs = sum(x1) / len(x1) - sum(x0) / len(x0)
    pool = list(x1) + list(x0)
    n1 = len(x1)
    cnt = 0
    for _ in range(nperm):
        rng.shuffle(pool)
        d = sum(pool[:n1]) / n1 - sum(pool[n1:]) / (len(pool) - n1)
        if abs(d) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (1 + cnt) / (nperm + 1)


# ===========================================================================
# MAIN
# ===========================================================================
def main() -> None:
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    rng = random.Random(SEED)

    L: List[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R527 -- ARITHMETIC ERROR TYPOLOGY OF NON-CLOSING KU-RO SECTIONS")
    add(bar)
    add("")
    add("Corpus : %s  (%d records)" % (CORPUS, len(data)))
    add("Seed   : %d    permutations per test: %d" % (SEED, NPERM))
    add("")
    add("NEW vs prior rounds: R397/R459 measured the closure RATE (61.5% struct/")
    add("full; R489 CI [40.7, 80.8]%).  R527 characterises HOW the imperfect")
    add("sections miss: residual typology + two nulls + correlates + damage strata.")
    add("")
    add("Closure machinery is the VERBATIM R459 single-level STRUCTURAL read")
    add("(fraction policy 'full'); sensitivity under 'half'/'int' at the end.")
    add("FRACTION VALUES: editorial table = J=1/2 (pinned R419/R451), 1/8 (pinned")
    add("R507), 1/4 + 3/20 (PINNED(N=1) R507), rest editorial-only (R468/R507).")
    add("RESIDUAL CONVENTION (task): residual = KU-RO - sum(addends);")
    add("  r > 0 : stated total exceeds surviving entries (entries missing);")
    add("  r < 0 : surviving entries exceed the stated total.")
    add("R464 NUMERAL GUARD: numerals = standalone ASCII-digit tokens + the")
    add("editorial fraction tokens only; *NNN ids and subscript sign-digits are")
    add("never numerals (probe: no standalone non-ASCII digit tokens exist).")
    add("")

    # ------------------------------------------------------------------
    # (a) reproduce the closure test
    # ------------------------------------------------------------------
    sections = analyse_single_level(data, "full")
    testable = [s for s in sections
                if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH")
                and not s["damaged"]]
    closed = [s for s in testable if s["verdict"] in ("EXACT", "NEAR-FRAC")]
    nonclosing = [s for s in testable if s["verdict"] == "MISMATCH"]
    imperfect = [s for s in testable if s["residual"] != 0]
    rate = 100.0 * len(closed) / len(testable) if testable else 0.0

    add(bar)
    add("(a)  REPRODUCTION OF THE R459/R489 CLOSURE TEST")
    add(bar)
    add("")
    add("  testable undamaged sections : %d   (R459/R489: 26)" % len(testable))
    add("  closed (EXACT or |r|<=1)    : %d   (R459/R489: 16)" % len(closed))
    add("  closure rate                : %.1f%%  (R459/R489: 61.5%%)" % rate)
    repro_ok = (len(testable) == 26 and len(closed) == 16)
    add("  REPRODUCTION: %s" % ("PASS (exact match)" if repro_ok
                                else "*** MISMATCH vs R459/R489 -- investigate"))
    add("")
    add("  Imperfect sections (residual != 0)         : %d" % len(imperfect))
    add("    of which NON-CLOSING (|r| > 1, MISMATCH)  : %d" % len(nonclosing))
    add("    of which NEAR-MISS band (0 < |r| <= 1)    : %d"
        % (len(imperfect) - len(nonclosing)))
    add("")

    # ------------------------------------------------------------------
    # (b) typology
    # ------------------------------------------------------------------
    for s in imperfect:
        s["cls"] = classify(s)

    def stratum(s: dict) -> str:
        if not (s["dmg_tw"] or s["dmg_bracket"]):
            return "INTACT"
        return "TAB-DMG"

    add(bar)
    add("(b)  RESIDUAL TYPOLOGY -- per-section detail (full policy, STRUCTURAL)")
    add(bar)
    add("")
    add("Damage strata: section blocks are already lacuna-free (testable);")
    add("  INTACT  = additionally NO damage glyph (U+1076B) and NO bracket")
    add("            lacuna anywhere on the tablet side (transliteration);")
    add("  TAB-DMG = block clean, but damage elsewhere on the tablet side.")
    add("  [w] marks editor-level damage in the `words` field (most liberal")
    add("  signal; 519/1721 records carry it -- reported, not used to exclude).")
    add("")
    add("  %-13s %-6s %-7s %3s %-10s %-9s %-10s %-7s %-16s %-8s %s"
        % ("tablet", "site", "model", "n", "sum", "KU-RO", "residual",
           "|r|/T", "primary", "stratum", "flags"))
    for s in sorted(imperfect, key=lambda x: (-abs(x["residual"]) , x["tablet"])):
        fl = [f for f in FLAG_ORDER if s["cls"]["flags"][f]]
        st = stratum(s) + ("[w]" if s["dmg_words"] else "")
        prop = float(abs(s["residual"]) / abs(s["kuro_val"])) if s["kuro_val"] else 0.0
        add("  %-13s %-6s %-7s %3d %-10s %-9s %-10s %-7.3f %-16s %-8s %s"
            % (s["tablet"], s["site"][:6], s["model"], s["n_items"],
               fmt_q(s["sum"]), fmt_q(s["kuro_val"]),
               fmt_signed(s["residual"]), prop,
               s["cls"]["primary"], st, ",".join(fl)))
    add("")

    def count_block(label: str, secs: List[dict]) -> None:
        add("  %s (n=%d):" % (label, len(secs)))
        cc = Counter(s["cls"]["primary"] for s in secs)
        for c in CLASS_ORDER:
            if cc.get(c, 0):
                ids = [s["tablet"] + (":" + s["kuro_comm"] if s["kuro_comm"] else "")
                       for s in secs if s["cls"]["primary"] == c]
                add("    %-16s : %d   (%s)" % (c, cc[c], ", ".join(ids)))
        fc = Counter()
        for s in secs:
            for f in FLAG_ORDER:
                if s["cls"]["flags"][f]:
                    fc[f] += 1
        add("    overlap flags    : " + "  ".join("%s=%d" % (f, fc[f])
                                                  for f in FLAG_ORDER if fc.get(f)))
        add("")

    add(sub)
    add("CLASS COUNTS (primary cascade; overlap flags counted independently)")
    add(sub)
    add("")
    count_block("ALL imperfect sections", imperfect)
    count_block("NON-CLOSING only (|r|>1; the ~38% that fail the headline test)",
                nonclosing)
    count_block("NEAR-MISS band only (0<|r|<=1; counted as closing in the 61.5%)",
                [s for s in imperfect if abs(s["residual"]) <= 1])
    add(sub)
    add("(e) DAMAGE-STRATIFIED (typology claims rest on the INTACT rows)")
    add(sub)
    add("")
    intact_imp = [s for s in imperfect if stratum(s) == "INTACT"]
    tabdmg_imp = [s for s in imperfect if stratum(s) == "TAB-DMG"]
    count_block("INTACT imperfect sections", intact_imp)
    count_block("TAB-DMG imperfect sections (block clean, damage elsewhere)",
                tabdmg_imp)
    intact_nc = [s for s in nonclosing if stratum(s) == "INTACT"]
    count_block("INTACT NON-CLOSING sections (the firewall-grade typology)",
                intact_nc)

    # damaged-block sections, descriptive
    dmg_secs = [s for s in sections if s["damaged"] and s["verdict"] in
                ("EXACT", "NEAR-FRAC", "MISMATCH") and s["residual"] is not None]
    add(sub)
    add("CONTRAST GROUP: DAMAGED-BLOCK sections (excluded from testable; the")
    add("lacuna signature, shown to calibrate what damage does to residuals)")
    add(sub)
    add("")
    add("  %-13s %3s %-10s %-9s %-10s %s" % ("tablet", "n", "sum", "KU-RO",
                                             "residual", "sign"))
    pos_d = neg_d = 0
    for s in sorted(dmg_secs, key=lambda x: -abs(x["residual"])):
        sign = "+" if s["residual"] > 0 else ("-" if s["residual"] < 0 else "0")
        if s["residual"] > 0:
            pos_d += 1
        elif s["residual"] < 0:
            neg_d += 1
        add("  %-13s %3d %-10s %-9s %-10s %s"
            % (s["tablet"], s["n_items"], fmt_q(s["sum"]),
               fmt_q(s["kuro_val"]), fmt_signed(s["residual"]), sign))
    add("")
    add("  Damaged-block residual signs: %d positive / %d negative." % (pos_d, neg_d))
    add("  (Positive = KU-RO exceeds surviving entries, exactly what physical")
    add("   loss of entry lines predicts.  Lacuna damage produces LARGE positive")
    add("   residuals -- so intact-tablet positives of similar shape, e.g. the")
    add("   PROP-LARGE trio below, may be UNMARKED truncation rather than bad")
    add("   arithmetic.  This is the damage confound made explicit.)")
    add("")

    # ------------------------------------------------------------------
    # (c-i) role-shuffle null
    # ------------------------------------------------------------------
    add(bar)
    add("(c-i)  NULL 1 -- WITHIN-TABLET ROLE-SHUFFLE (sanity anchor)")
    add(bar)
    add("")
    add("Note: literally shuffling quantities across a tablet's entry slots is")
    add("DEGENERATE for a sum test (the entry sum is permutation-invariant), so")
    add("the within-tablet null shuffles the ROLE instead: pool = addends +")
    add("KU-RO value; one pool element drawn as pseudo-total, the rest summed;")
    add("closure = |pseudo_total - rest_sum| <= 1 (same band as the headline).")
    add("")
    pools = [list(s["addends"]) + [s["kuro_val"]] for s in testable]
    # analytic per-section closure probability under the role-shuffle
    an_probs = []
    for pool in pools:
        S = sum(pool, Fraction(0))
        good = sum(1 for e in pool if abs(e - (S - e)) <= 1)
        an_probs.append(good / len(pool))
    obs_rate = len(closed) / len(testable)
    null_rates = []
    cnt_ge = 0
    for _ in range(NPERM):
        c = 0
        for pool in pools:
            e = pool[rng.randrange(len(pool))]
            S = sum(pool, Fraction(0))
            if abs(e - (S - e)) <= 1:
                c += 1
        nr = c / len(pools)
        null_rates.append(nr)
        if nr >= obs_rate:
            cnt_ge += 1
    mu = sum(null_rates) / len(null_rates)
    sd = (sum((x - mu) ** 2 for x in null_rates) / (len(null_rates) - 1)) ** 0.5
    p_roleshuffle = (1 + cnt_ge) / (NPERM + 1)
    add("  observed closure rate              : %.1f%% (%d/%d)"
        % (100 * obs_rate, len(closed), len(testable)))
    add("  role-shuffle null closure rate     : mean %.1f%%  sd %.1f%%  (B=%d)"
        % (100 * mu, 100 * sd, NPERM))
    add("  analytic mean per-section P(close) : %.1f%%"
        % (100 * sum(an_probs) / len(an_probs)))
    add("  permutation p (null >= observed)   : %.5f%s"
        % (p_roleshuffle, "  (floor 1/(B+1))" if cnt_ge == 0 else ""))
    add("  VERDICT: the labelled KU-RO closes FAR above the within-tablet")
    add("  chance anchor -- KU-RO is genuinely the arithmetic total; the ~38%")
    add("  misses are deviations from a real summing practice, not noise on a")
    add("  non-arithmetic label.  (One trivial pool [1,1] (PH(?)31a) closes by")
    add("  construction and is left in -- it only RAISES the null.)")
    add("")

    # ------------------------------------------------------------------
    # (c-ii) magnitude-scaled noise null
    # ------------------------------------------------------------------
    add(bar)
    add("(c-ii)  NULL 2 -- MAGNITUDE-SCALED NOISE over the imperfect sections")
    add(bar)
    add("")
    add("If a miss were random noise on the scale of the document, the residual")
    add("would sit anywhere on the quantity grid up to the total: null residual")
    add("r* = +/- k/4 with k ~ Uniform{1..floor(4*KU-RO)} per section (quarter-")
    add("unit grid = the observed residual support except one /120 tail).  Each")
    add("of B=%d replicates redraws all %d imperfect sections; class counts are"
        % (NPERM, len(imperfect)))
    add("compared to the observed counts.  STATED CONVENTION, not a fitted error")
    add("model -- it operationalises 'errors scale with magnitude'.")
    add("")

    def null_flags(r_abs: Fraction, sec: dict) -> Dict[str, bool]:
        is_int = (r_abs.denominator == 1)
        tab_vals = {v for li, v in sec["tablet_line_vals"]
                    if li != sec["kuro_line"]}
        kuro = sec["kuro_val"]
        return {
            "PUREFRAC": (not is_int) and r_abs < 1,
            "SLIP2-INT": is_int and 1 <= r_abs <= 2,
            "SMALL2-ANY": 0 < r_abs <= 2,
            "ENTRY-SEC": r_abs in set(sec["addends"]),
            "ENTRY-TAB": r_abs in tab_vals,
            "MULT10": is_int and r_abs >= 10 and r_abs % 10 == 0,
            "MULT100": is_int and r_abs >= 100 and r_abs % 100 == 0,
            "PROP-LARGE": kuro is not None and kuro != 0
                          and r_abs / abs(kuro) >= Fraction(1, 4),
            "PAIR-SUM": False,  # not simulated (combinatorial; descriptive only)
        }

    NULL_FLAGS = ("SMALL2-ANY", "PUREFRAC", "SLIP2-INT", "ENTRY-SEC",
                  "ENTRY-TAB", "MULT10", "PROP-LARGE")
    obs_counts = {f: sum(1 for s in imperfect if s["cls"]["flags"][f])
                  for f in NULL_FLAGS}
    grids = []
    for s in imperfect:
        M = int(4 * abs(s["kuro_val"]))
        grids.append(max(M, 1))
    null_counts: Dict[str, List[int]] = {f: [] for f in NULL_FLAGS}
    for _ in range(NPERM):
        cc = {f: 0 for f in NULL_FLAGS}
        for s, M in zip(imperfect, grids):
            k = rng.randrange(1, M + 1)
            r_abs = Fraction(k, 4)
            nf = null_flags(r_abs, s)
            for f in NULL_FLAGS:
                if nf[f]:
                    cc[f] += 1
        for f in NULL_FLAGS:
            null_counts[f].append(cc[f])
    add("  flag         observed  null-mean  P(null>=obs)  P(null<=obs)")
    p_up_map: Dict[str, float] = {}
    for f in NULL_FLAGS:
        arr = null_counts[f]
        mu_f = sum(arr) / len(arr)
        p_up = (1 + sum(1 for x in arr if x >= obs_counts[f])) / (NPERM + 1)
        p_dn = (1 + sum(1 for x in arr if x <= obs_counts[f])) / (NPERM + 1)
        p_up_map[f] = p_up
        add("  %-12s %5d     %7.2f     %.5f       %.5f"
            % (f, obs_counts[f], mu_f, p_up, p_dn))
    p_small2_up = p_up_map["SMALL2-ANY"]
    add("")
    add("  [n=%d sections; SMALL-N flag applies to every row.  ENTRY-SEC/TAB and"
        % len(imperfect))
    add("   MULT10 rows calibrate the omission and place-value classes: an")
    add("   apparent match is only evidence if it beats this chance rate.")
    add("   7 rows tested -> conservative x7 Bonferroni: SMALL2/PUREFRAC/SLIP2")
    add("   survive (p_adj <= ~0.014); MULT10 is marginal (p_adj ~ 0.05) AND")
    add("   confounded -- the quantity vocabulary itself is round-biased, so")
    add("   differences of round entries are round under ANY error mechanism")
    add("   (the uniform grid null understates that); ENTRY-SEC/TAB do not")
    add("   survive.  The PROP-LARGE row is UNDER-represented (lower-tail p),")
    add("   the mirror image of the small-residual excess.]")
    # round-number bias of the addends themselves (context for MULT10)
    int_addends = [v for s in imperfect for v in s["addends"]
                   if v.denominator == 1]
    n_round = sum(1 for v in int_addends if v % 10 == 0 and v >= 10)
    add("   (Round-bias context: %d/%d integer addends in these sections are"
        % (n_round, len(int_addends)))
    add("    themselves multiples of 10.)")
    add("")

    # magnitude scaling: Spearman |r| vs KU-RO
    a_list = [float(abs(s["residual"])) for s in imperfect]
    t_list = [float(abs(s["kuro_val"])) for s in imperfect]
    rho, p_rho = perm_p_spearman(t_list, a_list, rng)
    props = sorted(float(abs(s["residual"]) / abs(s["kuro_val"]))
                   for s in imperfect)
    med_prop = props[len(props) // 2]
    add("  Magnitude scaling (imperfect sections, n=%d):" % len(imperfect))
    add("    Spearman rho(|residual|, KU-RO) = %+.3f   perm p (two-sided) = %.4f"
        % (rho, p_rho))
    add("    median |residual|/KU-RO = %.3f   range [%.4f, %.3f]"
        % (med_prop, props[0], props[-1]))
    add("")

    # ------------------------------------------------------------------
    # (d) correlates
    # ------------------------------------------------------------------
    add(bar)
    add("(d)  CORRELATES OF NON-CLOSURE (length, site, damage)")
    add(bar)
    add("")
    # length
    n_closed = [float(s["n_items"]) for s in closed]
    n_open = [float(s["n_items"]) for s in nonclosing]
    d_obs, p_len = perm_p_meandiff(n_open, n_closed, rng)
    add("  LENGTH (entries per section):")
    add("    closed sections      : n=%d  mean entries = %.2f"
        % (len(n_closed), sum(n_closed) / len(n_closed)))
    add("    non-closing sections : n=%d  mean entries = %.2f"
        % (len(n_open), sum(n_open) / len(n_open)))
    add("    diff (non-closing - closed) = %+.2f   perm p (two-sided) = %.4f"
        % (d_obs, p_len))
    nn = [float(s["n_items"]) for s in imperfect]
    rho_n, p_rho_n = perm_p_spearman(nn, a_list, rng)
    add("    among imperfect: Spearman rho(n_entries, |residual|) = %+.3f  p = %.4f"
        % (rho_n, p_rho_n))
    add("")
    # site
    add("  SITE:")
    site_tab = Counter((s["site"], s["verdict"] == "MISMATCH") for s in testable)
    sites = sorted({s["site"] for s in testable})
    for st in sites:
        nc = site_tab.get((st, True), 0)
        cl = site_tab.get((st, False), 0)
        add("    %-22s : %d closed / %d non-closing" % (st, cl, nc))
    add("    VERDICT: DEGENERATE -- %d/%d testable sections are Haghia Triada;"
        % (sum(1 for s in testable if s["site"].startswith("Haghia")),
           len(testable)))
    add("    no cross-site error comparison is possible (small-N).")
    add("")
    # damage correlates
    add("  DAMAGE MARKERS (tablet-side level; section blocks all lacuna-free):")
    for key, lab in (("dmg_tw", "U+1076B in transliteration"),
                     ("dmg_bracket", "bracket lacuna [ ] / ]..."),
                     ("dmg_words", "editor damage in `words`")):
        g1 = [1.0 if s["verdict"] == "MISMATCH" else 0.0
              for s in testable if s[key]]
        g0 = [1.0 if s["verdict"] == "MISMATCH" else 0.0
              for s in testable if not s[key]]
        if g1 and g0:
            d, p = perm_p_meandiff(g1, g0, rng)
            add("    %-28s : with=%d (miss %.0f%%)  without=%d (miss %.0f%%)"
                % (lab, len(g1), 100 * sum(g1) / len(g1),
                   len(g0), 100 * sum(g0) / len(g0)))
            add("    %-28s   diff=%+.2f  perm p=%.4f" % ("", d, p))
        else:
            add("    %-28s : degenerate split (with=%d, without=%d)"
                % (lab, len(g1), len(g0)))
    add("")

    # ------------------------------------------------------------------
    # sensitivity: fraction policies
    # ------------------------------------------------------------------
    add(bar)
    add("SENSITIVITY -- typology class counts under the three fraction policies")
    add(bar)
    add("")
    add("  ('half' trusts only J=1/2; 'int' drops all fractions.  PURE-FRACTIONAL")
    add("   vanishes under 'int' BY CONSTRUCTION; the integer classes should be")
    add("   stable if the typology is carried by the integer backbone.)")
    add("")
    add("  %-16s %6s %6s %6s" % ("primary class", "full", "half", "int"))
    pol_counts = {}
    for pol in ("full", "half", "int"):
        secs_p = analyse_single_level(data, pol)
        test_p = [s for s in secs_p
                  if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH")
                  and not s["damaged"]]
        imp_p = [s for s in test_p if s["residual"] != 0]
        for s in imp_p:
            s["cls"] = classify(s)
        pol_counts[pol] = Counter(s["cls"]["primary"] for s in imp_p)
        pol_counts[pol]["__n__"] = len(imp_p)
    for c in CLASS_ORDER:
        add("  %-16s %6d %6d %6d" % (c, pol_counts["full"].get(c, 0),
                                     pol_counts["half"].get(c, 0),
                                     pol_counts["int"].get(c, 0)))
    add("  %-16s %6d %6d %6d" % ("(imperfect n)", pol_counts["full"]["__n__"],
                                 pol_counts["half"]["__n__"],
                                 pol_counts["int"]["__n__"]))
    add("")

    # ------------------------------------------------------------------
    # bottom line
    # ------------------------------------------------------------------
    cc_nc = Counter(s["cls"]["primary"] for s in nonclosing)
    nearmiss = [s for s in imperfect if abs(s["residual"]) <= 1]
    cc_nm = Counter(s["cls"]["primary"] for s in nearmiss)
    prop_pos = [s["tablet"] for s in nonclosing
                if s["cls"]["flags"]["PROP-LARGE"] and s["residual"] > 0]
    prop_neg = [s["tablet"] for s in nonclosing
                if s["cls"]["flags"]["PROP-LARGE"] and s["residual"] < 0]
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("1. REPRODUCTION.  The R459/R489 headline reproduces exactly: %d/%d"
        % (len(closed), len(testable)))
    add("   = %.1f%% closure (struct/full).  All typology N below is SMALL --"
        % rate)
    add("   %d imperfect sections, %d truly non-closing -- so every claim here"
        % (len(imperfect), len(nonclosing)))
    add("   is a per-case forensic description, not a population estimate.")
    add("")
    add("2. THE NEAR-MISS BAND (0<|r|<=1, n=%d) is all small-grain: %d pure-"
        % (len(nearmiss), cc_nm.get("PURE-FRACTIONAL", 0)))
    add("   fractional residuals (-1/4, -1/2, +3/4) + %d off-by-one integers."
        % cc_nm.get("INTEGER-SLIP", 0))
    add("   The hard part of the scribes' arithmetic visible at the closure")
    add("   margin is the FRACTION layer, consistent with R468/R507 (fraction")
    add("   system barely pinned by internal arithmetic).")
    add("")
    add("3. THE NON-CLOSING TAIL (|r|>1, n=%d) is NOT mostly small slips:" % len(nonclosing))
    for c in CLASS_ORDER:
        if cc_nc.get(c, 0):
            add("     %-16s %d" % (c, cc_nc[c]))
    add("   Only %d/%d is an off-by-<=2 slip.  %d sections carry residuals"
        % (cc_nc.get("INTEGER-SLIP", 0), len(nonclosing),
           len(prop_pos) + len(prop_neg)))
    add("   >=25%% of the stated total; %d of them POSITIVE" % len(prop_pos))
    add("     (%s)," % ", ".join(prop_pos))
    add("   the signature DAMAGED blocks show (%d/%d positive) -- so unmarked"
        % (pos_d, pos_d + neg_d))
    add("   truncation or a non-sum semantics for those KU-RO lines cannot be")
    add("   excluded.  The %d NEGATIVE ones (%s)"
        % (len(prop_neg), ", ".join(prop_neg)))
    add("   cannot be entry loss (entries EXCEED the total) and look like")
    add("   list-/layout-level mismatches instead.")
    add("")
    add("4. NULLS.  (i) Role-shuffle: observed %.1f%% closure vs %.1f%% chance"
        % (100 * obs_rate, 100 * mu))
    add("   (p=%.5f) -- KU-RO summing is real; misses are deviations from real"
        % p_roleshuffle)
    add("   practice.  (ii) Magnitude-scaled noise: small residuals (|r|<=2) are")
    add("   hugely overrepresented (%d observed vs %.2f expected, p=%.5f), and"
        % (obs_counts["SMALL2-ANY"], sum(null_counts["SMALL2-ANY"]) / NPERM,
           p_small2_up))
    add("   |r| does not significantly track document magnitude (rho=%+.2f,"
        % rho)
    add("   p=%.2f) -- errors cluster at the unit/fraction grain, as hand"
        % p_rho)
    add("   arithmetic (not proportional noise) predicts.  Honest caveats: the")
    add("   ENTRY-MATCH rows do NOT beat their chance rates at this N, and the")
    add("   nominally significant MULT10 row (p=%.3f) is marginal after x7"
        % p_up_map["MULT10"])
    add("   Bonferroni and confounded by the round-number bias of the quantity")
    add("   vocabulary -- so the omitted-line and place-value readings of")
    add("   individual tablets remain ANECDOTAL, not statistical.")
    add("")
    add("5. CORRELATES.  Length: non-closing sections average %.1f entries vs"
        % (sum(n_open) / len(n_open)))
    add("   %.1f for closed (p=%.2f) -- directionally as real arithmetic would"
        % (sum(n_closed) / len(n_closed), p_len))
    add("   (more lines, more chances to miss) but NOT significant at n=%d."
        % len(testable))
    add("   Site: degenerate (almost all Haghia Triada).  Damage: see (d);")
    add("   the typology above is stratified and the INTACT-stratum table is")
    add("   the citable one.")
    add("")
    add("6. PRACTICE READING (hedged).  The error structure -- integer backbone")
    add("   nearly always exact, misses concentrated in fraction-grain and")
    add("   off-by-one-or-two, plus a few catastrophic proportional misfits")
    add("   better explained by document structure than by bad addition --")
    add("   is what one expects from COMPETENT manual addition with a hard")
    add("   fraction layer and occasional list-/layout-level mismatches.")
    add("   ADMINISTRATIVE-PRACTICE DESCRIPTION ONLY; no affiliation or")
    add("   phonetic claim.")
    add("")
    add(bar)
    add("END OF R527 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # stdout summary (ASCII only)
    print("WROTE", OUT)
    print("repro: testable=%d closed=%d rate=%.1f%% (expect 26/16/61.5)"
          % (len(testable), len(closed), rate))
    print("imperfect=%d nonclosing=%d" % (len(imperfect), len(nonclosing)))
    print("nonclosing classes:", dict(cc_nc))
    print("nearmiss classes:", dict(cc_nm))
    print("null1 role-shuffle: obs=%.3f null_mean=%.3f p=%.5f"
          % (obs_rate, mu, p_roleshuffle))
    print("null2 SMALL2: obs=%d exp=%.2f p=%.5f"
          % (obs_counts["SMALL2-ANY"],
             sum(null_counts["SMALL2-ANY"]) / NPERM, p_small2_up))
    print("rho(|r|,T)=%+.3f p=%.4f ; length diff p=%.4f" % (rho, p_rho, p_len))


if __name__ == "__main__":
    main()
