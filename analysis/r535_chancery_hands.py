#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R535 -- CHANCERY HANDS: within Hagia Triada, is the operator chancery a
        scribal SUB-OFFICE (a few specialist hands) or GENERAL PRACTICE
        (spread across the tablet-writing population)?
==============================================================================

CONTEXT.  R529/R533 established that the operator system (KU-RO /
PO-TO-KU-RO / KI-RO / SA-RA2; A-DU ambiguous) is evidentially a Hagia
Triada house system: 0 non-HT docs for KI-RO/SA-RA2/PO-TO-KU-RO, 2 for
KU-RO.  R494 established the hand demographics (the `scribe` field, ~34%
coverage corpus-wide, HT-biased; ~75 attributed hands at HT; output Gini
0.60).  R420 found document-class (office-level) specialization and even
counted 40 attributed chancery-bearing inscriptions in its register mix --
but NOBODY has crossed HANDS x OPERATORS.

NEW IN THIS ROUND (never run before):
  (a) attribution-coverage audit RESTRICTED to HT tablets, with the
      selection confound quantified: is hand attribution itself biased
      toward operator-bearing documents (raw + length-stratified)?
  (b) the first hand x operator-bearing cross-tab over attributed HT
      tablets, tested against a permutation null that reassigns
      operator-bearing status across attributed docs PRESERVING each
      hand's document count (>=5000 perms; + a length-stratified variant;
      + per-hand hypergeometrics; + Gini/entropy concentration with
      bootstrap CIs).
  (c) specialist profile: do operator-using hands differ on document
      length, lines, commodity diversity, fraction usage, template
      strictness, multi-commodity share?  (hand-level Mann-Whitney
      permutation tests; sensitivity excluding the operator docs
      themselves.)
  (d) operator x operator HAND overlap: do the same hands use KU-RO and
      SA-RA2 and KI-RO (Jaccard vs a combo-preserving shuffle null)?
  (e) the A-DU contrast: A-DU-bearing docs' hands vs the chancery hands.
  (f) verdict: CHANCERY-OFFICE / GENERAL-PRACTICE /
      CONFOUNDED-BY-ATTRIBUTION-BIAS, with (a) deciding how hard the
      verdict may be stated.

GUARDS / DISCIPLINE
  * R464: *NNN sign-ids and subscript digits (PA3, RA2, SA-RA2-the-word)
    are NOT numerals.  Numeral parsing uses str.isdecimal() ONLY.
  * Operator matching is EXACT-token after subscript normalization
    (SA-RA(sub2) -> SA-RA2); near-misses (A-KI-RO, A-SA-RA2, KI-RA) are
    NOT counted.  Probed: zero damage-attached operator token variants
    exist in the corpus; the damage-stripped match is reported as a
    sensitivity delta anyway.
  * Hand attributions are SCHOLARLY METADATA (GORILA/Younger via
    lineara.xyz `scribe`), reported as such with coverage rates -- never
    as ground truth.  Every result is a statement about the ATTRIBUTED
    SUBSET of the surviving archive.
  * FIREWALL: administrative-organization claims only.  No phonetic
    readings; operator glosses are the editors' administrative slots.
  * STDLIB ONLY.  Permutations >= 5000.  Small-N flagged everywhere.

Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output     : E:/OneDrive/Coding/LinA/analysis/r535_chancery_hands_results.txt
==============================================================================
"""
import io
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r535_chancery_hands_results.txt"
SEED = 535
N_PERM = 5000
N_BOOT = 2000
RNG = random.Random(SEED)

HT_SITE = "Haghia Triada"           # exact match per R529
DAMAGE = "\U0001076b"
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}
STRUCTURAL = {"", " ", "\n", "—", "≈", "?", "\U00010101", "\U00010100"}

CORE_OPS = ("KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2")   # secure operators (R477)
ADU = "A-DU"                                             # ambiguous (R477/R506)
ALL_OPS = CORE_OPS + (ADU,)

# editor fraction-token forms (R533 FRAC table keys) + structural detectors
FRAC_TOKENS = {"¹⁄₂", "¹⁄₃", "¹⁄₄",
               "¹⁄₅", "¹⁄₆", "¹⁄₇",
               "¹⁄₈", "¹⁄₁₆",
               "²⁄₃", "²⁄₅",
               "³⁄₄", "³⁄₈", "³⁄₅",
               "⁴⁄₅", "⁵⁄₈",
               ".3", "13/20", "1/2"}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

# commodity logogram set -- verbatim from R494 (which unified R420/R464)
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "*21F", "*21M", "*22F", "*22M", "CAP", "CAPm", "CAPf", "*23M",
    "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS", "SUSm", "SUSf",
    "EQU", "HIDE", "VIR", "MUL", "GAL",
    "TE-LA", "TELA", "TEL", "*164", "LANA", "*54",
    "AES", "AUR", "AES+", "LABRYS",
    "*400-VS", "*401-VS", "*402-VS", "*403-VS", "*404-VS", "*405-VS",
    "*406-VS", "*407-VS", "*408-VS", "*409-VS", "*410-VS", "*411-VS",
    "*412-VS", "*413-VS", "*414-VS", "*415-VS", "*416-VS", "*417-VS",
    "*418-VS",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*131B", "*131C", "*180", "*188", "*47", "*86",
    "MA-RU", "ME-ZA", "KA-PA", "TE",
}

SIDE_RE = re.compile(r"^(.*\d)([ab])$")


# ---------------------------------------------------------------- helpers --
def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in (t or ""))


def normalize_scribe(s):
    """R381/R420 typo fix: 'H Wc Scribe 54' is 'KH Wc Scribe 54'."""
    s = (s or "").strip()
    return "KH Wc Scribe 54" if s == "H Wc Scribe 54" else s


def base_id(tid):
    """Physical-tablet id: strip a trailing side letter a/b when preceded
    by a digit (HT9a -> HT9, HT123+124b -> HT123+124, HT42+59 unchanged)."""
    m = SIDE_RE.match(tid)
    return m.group(1) if m else tid


def is_numeral(s):
    return s.isdecimal()                      # R464: NEVER .isdigit()


def is_fraction(s):
    if s in FRAC_TOKENS or "⁄" in s:
        return True
    return any(FRAC_LO <= ord(c) <= FRAC_HI for c in s)


def is_quantity(s):
    return is_numeral(s) or is_fraction(s)


def commodity_of(tok):
    """R494 conservative commodity mapping (R464 guard: bare *NNN ids not
    in the curated set are NOT commodities)."""
    raw = norm_sub(tok.strip())
    if raw in COMMODITY_LOGOS:
        return raw
    base = raw.split("+")[0]
    if base in COMMODITY_LOGOS:
        return base
    m = re.match(r"^(\*\d+)(?:-VS)?$", base)
    if m:
        if (m.group(1) + "-VS") in COMMODITY_LOGOS:
            return m.group(1) + "-VS"
        if m.group(1) in COMMODITY_LOGOS:
            return m.group(1)
    return None


def doc_lines(tokens):
    """Token stream -> list of lines of content tokens (damage char
    stripped from tokens; pure-structural tokens dropped)."""
    lines, cur = [], []
    for t in tokens:
        if not isinstance(t, str):
            t = str(t)
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
            continue
        s = t.replace(DAMAGE, "").strip()
        if not s or s in STRUCTURAL:
            continue
        cur.append(s)
    if cur:
        lines.append(cur)
    return lines


def gini(values):
    xs = sorted(v for v in values if v >= 0)
    n = len(xs)
    if n == 0:
        return 0.0
    s = sum(xs)
    if s == 0:
        return 0.0
    cum = sum(i * x for i, x in enumerate(xs, 1))
    return (2.0 * cum) / (n * s) - (n + 1.0) / n


def hyper_pmf(N, K, n, i):
    return math.comb(K, i) * math.comb(N - K, n - i) / math.comb(N, n)


def hyper_p_ge(N, K, n, k):
    hi = min(K, n)
    return sum(hyper_pmf(N, K, n, i) for i in range(k, hi + 1))


def fisher_two_sided(N, K, n, k):
    lo, hi = max(0, n - (N - K)), min(K, n)
    pk = hyper_pmf(N, K, n, k)
    tot = 0.0
    for i in range(lo, hi + 1):
        p = hyper_pmf(N, K, n, i)
        if p <= pk * (1 + 1e-9):
            tot += p
    return min(1.0, tot)


def odds_ratio(a, b, c, d):
    """a=op&attr  b=op&unattr  c=nonop&attr  d=nonop&unattr.
    Haldane 0.5 correction if any cell is zero (flagged by caller)."""
    if min(a, b, c, d) == 0:
        a, b, c, d = a + .5, b + .5, c + .5, d + .5
    return (a * d) / (b * c)


def midranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        for t in range(i, j + 1):
            ranks[order[t]] = r
        i = j + 1
    return ranks


def mw_perm(xs, ys, B=N_PERM):
    """Two-sided permutation Mann-Whitney on mean-rank difference."""
    nx, ny = len(xs), len(ys)
    if nx == 0 or ny == 0:
        return None
    ranks = midranks(list(xs) + list(ys))
    obs = sum(ranks[:nx]) / nx - sum(ranks[nx:]) / ny
    tot = sum(ranks)
    idx = list(range(nx + ny))
    cnt = 0
    for _ in range(B):
        RNG.shuffle(idx)
        sx = sum(ranks[i] for i in idx[:nx])
        s = sx / nx - (tot - sx) / ny
        if abs(s) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (B + 1)


def quintile_strata(values):
    """Index sets of 5 near-equal strata by value (doc length)."""
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    n = len(order)
    strata = []
    for q in range(5):
        lo, hi = (q * n) // 5, ((q + 1) * n) // 5
        if hi > lo:
            strata.append(order[lo:hi])
    return strata


def fmt_p(p):
    return f"{p:.4f}" if p >= 1e-4 else f"{p:.1e}"


def wrap(s, width=76, indent=""):
    words, out, line = s.split(), [], ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            out.append(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        out.append(indent + line)
    return out


# ------------------------------------------------------------------- main --
def main():
    with open(PATH, encoding="utf-8") as f:
        raw = json.load(f)

    buf = io.StringIO()

    def w(s=""):
        buf.write(s + "\n")

    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R535 -- CHANCERY HANDS AT HAGIA TRIADA")
    w("        is the operator chancery a scribal SUB-OFFICE or GENERAL PRACTICE?")
    w(BAR)
    w("")
    w(f"Corpus      : {PATH}  ({len(raw)} records)")
    w(f"RNG seed    : {SEED}   permutations: {N_PERM}   bootstrap: {N_BOOT}")
    w("Operators   : core = KU-RO / PO-TO-KU-RO / KI-RO / SA-RA2 (R477 secure);")
    w("              A-DU handled separately (operator-vs-toponym UNRESOLVED,")
    w("              R477/R506).  Exact-token match after subscript")
    w("              normalization; A-KI-RO / A-SA-RA2 / KI-RA etc. excluded.")
    w("Hand field  : `scribe` (GORILA/Younger attributions via lineara.xyz --")
    w("              SCHOLARLY METADATA, not ground truth; R494).")
    w("NEW         : the hands x operators cross has never been run.  R494 did")
    w("              hand demographics, R420 stylometry (it counted 40 attributed")
    w("              chancery docs but never tested hand concentration), R477 the")
    w("              operator inventory, R529/R533 the HT-house-system result --")
    w("              none crossed the two fields.")
    w("FIREWALL    : administrative-organization claims only; no phonetics.")
    w("")

    # =====================================================================
    # 0. DATA & UNIT AUDIT  (records -> physical tablets)
    # =====================================================================
    w(BAR)
    w("0.  DATA & UNIT AUDIT  (records -> physical tablets; side merge)")
    w(SUB)
    w("")

    # HT tablet records
    ht_tab_recs = {}
    for tid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get("site") or "").strip() != HT_SITE:
            continue
        if "Tablet" not in (rec.get("support") or ""):
            continue
        ht_tab_recs[tid] = rec

    # operator detection per record (exact + damage-stripped sensitivity)
    def ops_of_record(rec):
        exact, stripped = set(), set()
        for t in (rec.get("transliteratedWords") or []):
            if not isinstance(t, str):
                continue
            nt = norm_sub(t).strip()
            ntd = nt.replace(DAMAGE, "").strip()
            if nt in ALL_OPS:
                exact.add(nt)
            if ntd in ALL_OPS:
                stripped.add(ntd)
        return exact, stripped

    rec_ops_exact, rec_ops = {}, {}
    delta_docs = []
    for tid, rec in ht_tab_recs.items():
        e, s = ops_of_record(rec)
        rec_ops_exact[tid], rec_ops[tid] = e, s
        if e != s:
            delta_docs.append((tid, sorted(s - e)))

    # merge sides into tablets
    tablets = {}
    for tid, rec in ht_tab_recs.items():
        b = base_id(tid)
        t = tablets.setdefault(b, {"sides": [], "scribes": set(), "ops": set(),
                                   "tokens": []})
        t["sides"].append(tid)
        sc = normalize_scribe(rec.get("scribe"))
        if sc:
            t["scribes"].add(sc)
        t["ops"] |= rec_ops[tid]
        if t["tokens"]:
            t["tokens"].append("\n")
        t["tokens"].extend(rec.get("transliteratedWords") or [])

    n_multi = sum(1 for t in tablets.values() if len(t["sides"]) > 1)
    multi_hand = {b: t for b, t in tablets.items() if len(t["scribes"]) > 1}
    mixed_attr = []
    for b, t in tablets.items():
        if len(t["sides"]) > 1 and len(t["scribes"]) == 1:
            per_side = [bool(normalize_scribe(ht_tab_recs[s].get("scribe")))
                        for s in t["sides"]]
            if any(per_side) and not all(per_side):
                mixed_attr.append(b)

    w(f"  HT tablet records (site='{HT_SITE}', support contains 'Tablet'): "
      f"{len(ht_tab_recs)}")
    w(f"  Physical tablets after side merge (a/b stripped when digit-preceded): "
      f"{len(tablets)}")
    w(f"    multi-side tablets                  : {n_multi}")
    w(f"    sides DISAGREE on (non-empty) hand  : {len(multi_hand)}"
      + ("  -> EXCLUDED from hand-level tests, listed:" if multi_hand else ""))
    for b, t in sorted(multi_hand.items()):
        w(f"        {b:<12} {sorted(t['scribes'])}")
    w(f"    one side attributed, other blank    : {len(mixed_attr)} "
      f"(tablet takes the attributed hand)")
    w(f"  Damage-stripped vs exact operator-token match: "
      f"{len(delta_docs)} doc(s) differ"
      + (f" {delta_docs}" if delta_docs else "  (none -- matching is clean)"))
    w("")
    w("  Unit decision: the PHYSICAL TABLET (sides merged) is the headline")
    w("  unit -- sides of one tablet are not independent operator draws.  A")
    w("  record-level sensitivity is reported in Section 2.")
    w("")

    # tablet-level fields
    for b, t in tablets.items():
        t["scribe"] = next(iter(t["scribes"])) if len(t["scribes"]) == 1 else None
        t["core"] = bool(set(CORE_OPS) & t["ops"])
        t["adu"] = ADU in t["ops"]
        t["lines"] = doc_lines(t["tokens"])
        ctoks = [tok for ln in t["lines"] for tok in ln]
        t["len"] = len(ctoks)
        t["comms"] = {c for tok in ctoks if (c := commodity_of(tok))}
        t["frac"] = any(is_fraction(tok) for tok in ctoks)
        t["numlines"] = sum(1 for ln in t["lines"]
                            if any(is_quantity(tok) for tok in ln))
        t["e2"] = sum(1 for ln in t["lines"] if len(ln) >= 2)
        t["e2end"] = sum(1 for ln in t["lines"]
                         if len(ln) >= 2 and is_quantity(ln[-1]))

    all_tabs = sorted(tablets)
    op_census = Counter()
    for b in all_tabs:
        for op in tablets[b]["ops"]:
            op_census[op] += 1
    w("  HT tablet-level operator census (cross-check vs R477/R533 doc counts):")
    for op in ALL_OPS:
        recs = sum(1 for tid in ht_tab_recs if op in rec_ops[tid])
        w(f"    {op:<12} tablets={op_census.get(op, 0):>3}   (records={recs})")
    core_tabs = [b for b in all_tabs if tablets[b]["core"]]
    w(f"    ANY core op  tablets={len(core_tabs):>3}")
    w("")

    # =====================================================================
    # 1. (a) ATTRIBUTION-COVERAGE AUDIT + THE SELECTION CONFOUND
    # =====================================================================
    w(BAR)
    w("1.  (a) ATTRIBUTION COVERAGE among HT tablets + the SELECTION CONFOUND")
    w(SUB)
    w("")
    N_pop = len(all_tabs)
    attr_tabs = [b for b in all_tabs if tablets[b]["scribes"]]
    K_op = len(core_tabs)
    a_cell = sum(1 for b in core_tabs if tablets[b]["scribes"])
    b_cell = K_op - a_cell
    c_cell = len(attr_tabs) - a_cell
    d_cell = N_pop - K_op - c_cell
    rate_all = len(attr_tabs) / N_pop
    rate_op = a_cell / K_op if K_op else float("nan")
    rate_non = c_cell / (N_pop - K_op) if N_pop > K_op else float("nan")

    w(f"  HT tablets                       : {N_pop}")
    w(f"  ... with a hand attribution      : {len(attr_tabs)}  "
      f"({100 * rate_all:.1f}%)")
    w(f"  ... operator-bearing (core 4)    : {K_op}")
    w("")
    w("  2x2  attribution x operator-bearing (tablet level):")
    w(f"                      attributed   unattributed   attr-rate")
    w(f"    operator-bearing  {a_cell:>10} {b_cell:>14}   {100 * rate_op:>6.1f}%")
    w(f"    no operator       {c_cell:>10} {d_cell:>14}   {100 * rate_non:>6.1f}%")
    orx = odds_ratio(a_cell, b_cell, c_cell, d_cell)
    p1 = hyper_p_ge(N_pop, K_op, len(attr_tabs), a_cell)
    p2 = fisher_two_sided(N_pop, K_op, len(attr_tabs), a_cell)
    ratio = rate_op / rate_non if rate_non else float("inf")
    w("")
    w(f"  attribution-rate ratio (op/non-op) : {ratio:.2f}")
    w(f"  odds ratio                         : {orx:.2f}"
      + ("  [Haldane 0.5: zero cell]" if min(a_cell, b_cell, c_cell, d_cell) == 0
         else ""))
    w(f"  Fisher exact  one-sided (op docs MORE attributed) p = {fmt_p(p1)}")
    w(f"                two-sided                           p = {fmt_p(p2)}")
    w("")
    # per-operator attribution rates
    w("  per-operator attribution rates (tablet level; small N flagged):")
    for op in ALL_OPS:
        tb = [b for b in all_tabs if op in tablets[b]["ops"]]
        at = sum(1 for b in tb if tablets[b]["scribes"])
        flag = "  [SMALL-N]" if len(tb) < 10 else ""
        w(f"    {op:<12} {at:>2}/{len(tb):<3} attributed "
          f"({100 * at / len(tb) if tb else 0:5.1f}%){flag}")
    w("")

    # length confound: attribution and operators both track document size?
    lens = [tablets[b]["len"] for b in all_tabs]
    med_op = sorted(tablets[b]["len"] for b in core_tabs)[len(core_tabs) // 2] \
        if core_tabs else 0
    non_op_tabs = [b for b in all_tabs if not tablets[b]["core"]]
    med_non = sorted(tablets[b]["len"] for b in non_op_tabs)[len(non_op_tabs) // 2]
    w("  LENGTH LAYER of the confound (operators live on long tablets;")
    w("  attribution may track length/preservation rather than operators):")
    w(f"    median content tokens: operator tablets={med_op}  "
      f"non-operator={med_non}")
    strata = quintile_strata(lens)
    w(f"    {'len-quintile':<14}{'range':>12}{'n':>5}{'attr%':>8}{'op%':>7}"
      f"{'attr%|op':>10}{'attr%|non':>11}")
    for qi, st in enumerate(strata, 1):
        vs = [lens[i] for i in st]
        ids = [all_tabs[i] for i in st]
        na = sum(1 for b in ids if tablets[b]["scribes"])
        no = sum(1 for b in ids if tablets[b]["core"])
        ao = sum(1 for b in ids if tablets[b]["core"] and tablets[b]["scribes"])
        an = na - ao
        nn = len(ids) - no
        w(f"    Q{qi:<13}{f'{min(vs)}-{max(vs)}':>12}{len(ids):>5}"
          f"{100 * na / len(ids):>7.1f}%{100 * no / len(ids):>6.1f}%"
          f"{(100 * ao / no if no else float('nan')):>9.1f}%"
          f"{(100 * an / nn if nn else float('nan')):>10.1f}%")
    # stratified permutation: shuffle attribution labels within length strata
    attr_flags = [1 if tablets[b]["scribes"] else 0 for b in all_tabs]
    op_flags = [1 if tablets[b]["core"] else 0 for b in all_tabs]

    def attr_rate_diff(attr_vec):
        ao = sum(a for a, o in zip(attr_vec, op_flags) if o)
        an = sum(a for a, o in zip(attr_vec, op_flags) if not o)
        no = sum(op_flags)
        return ao / no - an / (len(op_flags) - no)

    obs_diff = attr_rate_diff(attr_flags)
    cnt = 0
    vec = attr_flags[:]
    for _ in range(N_PERM):
        for st in strata:
            sub = [vec[i] for i in st]
            RNG.shuffle(sub)
            for i, v in zip(st, sub):
                vec[i] = v
        if abs(attr_rate_diff(vec)) >= abs(obs_diff) - 1e-12:
            cnt += 1
    p_strat = (cnt + 1) / (N_PERM + 1)
    w("")
    w(f"    attr-rate difference op-minus-non : {100 * obs_diff:+.1f} pts")
    w(f"    LENGTH-STRATIFIED permutation (attribution shuffled within length")
    w(f"    quintiles, {N_PERM}x), two-sided p = {fmt_p(p_strat)}")
    w("")
    confound_strong = (p1 < 0.01 and ratio >= 1.5)
    confound_present = (p1 < 0.05 and ratio >= 1.2)
    resid_after_len = (p_strat < 0.05)
    for line in wrap(
            f"CONFOUND READING: operator-bearing tablets are attributed at "
            f"{100 * rate_op:.0f}% vs {100 * rate_non:.0f}% for operator-less "
            f"tablets (ratio {ratio:.2f}, Fisher one-sided p={fmt_p(p1)}). "
            f"After stratifying on document length the residual "
            f"operator-targeting of attribution is "
            f"{'still significant' if resid_after_len else 'no longer significant'} "
            f"(p={fmt_p(p_strat)}) -- i.e. the attribution bias is "
            f"{'specifically operator-linked' if resid_after_len else 'largely a length/preservation bias that operators ride'}. "
            f"Consequence: every hand-level result below describes the "
            f"ATTRIBUTED subset, which over-represents operator documents; "
            f"unattributed operator tablets ({b_cell} of {K_op}) could belong "
            f"to any hands.", 74, "  "):
        w(line)
    w("")

    # =====================================================================
    # 2. (b) HAND x OPERATOR CONCENTRATION
    # =====================================================================
    w(BAR)
    w("2.  (b) HAND x OPERATOR-BEARING CROSS-TAB + CONCENTRATION NULL")
    w(SUB)
    w("")
    # pool: attributed single-hand tablets
    pool = [b for b in all_tabs if tablets[b]["scribe"]]
    excl = [b for b in attr_tabs if b not in pool]
    hand_of = {b: tablets[b]["scribe"] for b in pool}
    hands = sorted({hand_of[b] for b in pool})
    hand_docs = Counter(hand_of[b] for b in pool)
    op_pool = [b for b in pool if tablets[b]["core"]]
    K = len(op_pool)
    N = len(pool)
    w(f"  Pool: attributed single-hand HT tablets : {N}")
    if excl:
        w(f"  (excluded multi-hand tablets            : {len(excl)} {excl})")
    w(f"  Distinct hands in pool                  : {len(hands)}")
    w(f"  Operator-bearing tablets in pool        : {K}")
    if K == 0 or len(hands) < 2:
        w("  !! pool degenerate -- concentration test impossible.")
    w("")

    # observed cross-tab
    op_by_hand = Counter(hand_of[b] for b in op_pool)
    w("  PER-HAND cross-tab (all hands in pool; hypergeometric enrichment")
    w("  p = P(X >= k | N,K,n_h); NOTE unstratified -- long-doc hands are")
    w(f"  structurally favoured; Bonferroni alpha = 0.05/{len(hands)} = "
      f"{0.05 / max(1, len(hands)):.4f}):")
    w(f"    {'hand':<22}{'docs':>5}{'op-docs':>8}{'exp':>7}{'p_hyper':>9}"
      f"   operators used")
    hand_ops_detail = defaultdict(lambda: defaultdict(list))
    for b in pool:
        for op in tablets[b]["ops"]:
            if op in CORE_OPS:
                hand_ops_detail[hand_of[b]][op].append(b)
    for h in sorted(hands, key=lambda x: (-op_by_hand.get(x, 0), -hand_docs[x])):
        n_h = hand_docs[h]
        k_h = op_by_hand.get(h, 0)
        exp = K * n_h / N
        p = hyper_p_ge(N, K, n_h, k_h)
        det = " ".join(f"{op}x{len(v)}" for op, v in
                       sorted(hand_ops_detail[h].items())) or "-"
        flag = " [n<4]" if n_h < 4 else ""
        w(f"    {h:<22}{n_h:>5}{k_h:>8}{exp:>7.2f}{fmt_p(p):>9}   {det}{flag}")
    w("")

    # concentration statistics + nulls
    H = len(hands)

    def conc_stats(op_ids):
        c = Counter(hand_of[b] for b in op_ids)
        kk = len(op_ids)
        m = len(c)
        desc = sorted(c.values(), reverse=True)
        top1 = desc[0] / kk
        top3 = sum(desc[:3]) / kk
        g = gini([c.get(h, 0) for h in hands])
        ent = -sum((v / kk) * math.log2(v / kk) for v in c.values())
        entn = ent / math.log2(H) if H > 1 else 0.0
        return m, top1, top3, g, entn

    obs = conc_stats(op_pool)
    labels = ("hands-with-op (m)", "top-1 hand share", "top-3 hand share",
              "Gini over hands", "norm. entropy")
    # null A: prescribed -- operator status reassigned over attributed docs
    nulls = [[] for _ in obs]
    for _ in range(N_PERM):
        samp = RNG.sample(pool, K)
        st = conc_stats(samp)
        for i, v in enumerate(st):
            nulls[i].append(v)
    # null B: length-stratified within attributed pool
    pool_lens = [tablets[b]["len"] for b in pool]
    pstrata = quintile_strata(pool_lens)
    strat_ids = [[pool[i] for i in st] for st in pstrata]
    strat_k = [sum(1 for b in ids if tablets[b]["core"]) for ids in strat_ids]
    nullsB = [[] for _ in obs]
    for _ in range(N_PERM):
        samp = []
        for ids, kk in zip(strat_ids, strat_k):
            if kk:
                samp.extend(RNG.sample(ids, kk))
        st = conc_stats(samp)
        for i, v in enumerate(st):
            nullsB[i].append(v)

    w("  CONCENTRATION vs PERMUTATION NULLS")
    w("  null A (PRESCRIBED): operator-bearing status reassigned uniformly")
    w("         across attributed docs, hand doc-counts preserved")
    w("  null B (ROBUSTNESS): same, but reassigned within doc-LENGTH quintiles")
    w("         (controls 'operators need long tablets')")
    w(f"    {'statistic':<20}{'obs':>8}{'nullA_mu':>10}{'p_conc(A)':>11}"
      f"{'nullB_mu':>10}{'p_conc(B)':>11}")
    p_conc = {}
    for i, lab in enumerate(labels):
        arrA, arrB = nulls[i], nullsB[i]
        muA = sum(arrA) / len(arrA)
        muB = sum(arrB) / len(arrB)
        # concentrated direction: fewer hands, higher top shares, higher gini,
        # lower entropy
        if lab in ("hands-with-op (m)", "norm. entropy"):
            pA = (sum(1 for v in arrA if v <= obs[i]) + 1) / (N_PERM + 1)
            pB = (sum(1 for v in arrB if v <= obs[i]) + 1) / (N_PERM + 1)
        else:
            pA = (sum(1 for v in arrA if v >= obs[i]) + 1) / (N_PERM + 1)
            pB = (sum(1 for v in arrB if v >= obs[i]) + 1) / (N_PERM + 1)
        p_conc[lab] = (pA, pB)
        w(f"    {lab:<20}{obs[i]:>8.3f}{muA:>10.3f}{fmt_p(pA):>11}"
          f"{muB:>10.3f}{fmt_p(pB):>11}")
    w("")
    w("    (p_conc = one-sided toward CONCENTRATION; the spread direction is")
    w("     1-p with the +1/B+1 convention -- values near 1 mean MORE spread")
    w("     than the null, i.e. operator use is over-dispersed across hands.)")
    w("")

    # bootstrap CIs for gini and entropy (resample docs with replacement)
    gs, es = [], []
    for _ in range(N_BOOT):
        bs = [pool[RNG.randrange(N)] for _ in range(N)]
        ops_bs = [b for b in bs if tablets[b]["core"]]
        if not ops_bs:
            continue
        c = Counter(hand_of[b] for b in ops_bs)
        kk = len(ops_bs)
        hands_bs = sorted({hand_of[b] for b in bs})
        gs.append(gini([c.get(h, 0) for h in hands_bs]))
        ent = -sum((v / kk) * math.log2(v / kk) for v in c.values())
        es.append(ent / math.log2(len(hands_bs)) if len(hands_bs) > 1 else 0.0)
    gs.sort()
    es.sort()

    def ci(arr):
        return arr[int(0.025 * len(arr))], arr[min(len(arr) - 1,
                                                   int(0.975 * len(arr)))]

    if gs:
        glo, ghi = ci(gs)
        elo, ehi = ci(es)
        w(f"  bootstrap 95% CI ({N_BOOT} doc-resamples; descriptive):")
        w(f"    Gini over hands : {obs[3]:.3f}  [{glo:.3f}, {ghi:.3f}]")
        w(f"    norm. entropy   : {obs[4]:.3f}  [{elo:.3f}, {ehi:.3f}]")
    w("")

    # record-level sensitivity (sides not merged)
    rec_pool = [tid for tid in ht_tab_recs
                if normalize_scribe(ht_tab_recs[tid].get("scribe"))]
    rec_hand = {tid: normalize_scribe(ht_tab_recs[tid].get("scribe"))
                for tid in rec_pool}
    rec_op_pool = [tid for tid in rec_pool if set(CORE_OPS) & rec_ops[tid]]
    rhands = sorted({rec_hand[t] for t in rec_pool})

    def conc_stats_rec(ids):
        c = Counter(rec_hand[t] for t in ids)
        kk = len(ids)
        desc = sorted(c.values(), reverse=True)
        ent = -sum((v / kk) * math.log2(v / kk) for v in c.values())
        return (len(c), desc[0] / kk, sum(desc[:3]) / kk,
                gini([c.get(h, 0) for h in rhands]),
                ent / math.log2(len(rhands)) if len(rhands) > 1 else 0.0)

    if rec_op_pool:
        obs_r = conc_stats_rec(rec_op_pool)
        nullm = []
        for _ in range(N_PERM):
            nullm.append(conc_stats_rec(RNG.sample(rec_pool, len(rec_op_pool))))
        pm = (sum(1 for s in nullm if s[0] <= obs_r[0]) + 1) / (N_PERM + 1)
        pg = (sum(1 for s in nullm if s[3] >= obs_r[3]) + 1) / (N_PERM + 1)
        w(f"  RECORD-LEVEL sensitivity (sides unmerged): N={len(rec_pool)} "
          f"records, K={len(rec_op_pool)} operator-bearing,")
        w(f"    hands m={obs_r[0]} (null mu={sum(s[0] for s in nullm) / N_PERM:.2f},"
          f" p_conc={fmt_p(pm)});  Gini={obs_r[3]:.3f} (p_conc={fmt_p(pg)})")
    w("")

    # =====================================================================
    # 3. (c) SPECIALIST PROFILE of operator-using hands
    # =====================================================================
    w(BAR)
    w("3.  (c) SPECIALIST PROFILE -- do operator-using hands differ?")
    w(SUB)
    w("")
    op_hands = sorted(h for h in hands if op_by_hand.get(h, 0) > 0)
    non_hands = sorted(h for h in hands if op_by_hand.get(h, 0) == 0)
    w(f"  operator hands (>=1 core-op tablet) : {len(op_hands)}  {op_hands}")
    w(f"  non-operator hands                  : {len(non_hands)}  {non_hands}")
    small = min(len(op_hands), len(non_hands)) < 10
    if small:
        w("  [SMALL-N] one group has <10 hands -- treat all p below as fragile.")
    w("")

    def hand_features(h, doc_subset):
        docs = [b for b in doc_subset if hand_of[b] == h]
        if not docs:
            return None
        ts = [tablets[b] for b in docs]
        nl = sum(len(t["lines"]) for t in ts)
        e2 = sum(t["e2"] for t in ts)
        return {
            "n": len(docs),
            "len_mean": sum(t["len"] for t in ts) / len(ts),
            "lines_mean": sum(len(t["lines"]) for t in ts) / len(ts),
            "comm_mean": sum(len(t["comms"]) for t in ts) / len(ts),
            "comm_total": len(set().union(*(t["comms"] for t in ts))
                              if ts else set()),
            "frac_share": sum(1 for t in ts if t["frac"]) / len(ts),
            "multi_share": sum(1 for t in ts if len(t["comms"]) >= 2) / len(ts),
            "numline_rate": (sum(t["numlines"] for t in ts) / nl) if nl else 0.0,
            "endnum_rate": (sum(t["e2end"] for t in ts) / e2) if e2 else None,
        }

    feats_all = {h: hand_features(h, pool) for h in hands}
    FEATS = [("len_mean", "mean content tokens/tablet"),
             ("lines_mean", "mean lines/tablet"),
             ("comm_mean", "mean distinct commodities/tablet"),
             ("comm_total", "distinct commodities (hand total)"),
             ("frac_share", "share of tablets with a fraction"),
             ("multi_share", "share multi-commodity (>=2)"),
             ("numline_rate", "share of lines carrying a numeral"),
             ("endnum_rate", "template strictness (>=2-tok lines end in qty)")]

    w("  PER-HAND PROFILE (operator hands first; * = operator hand):")
    w(f"    {'hand':<22}{'docs':>5}{'op':>4}{'len':>7}{'lines':>7}{'com/d':>7}"
      f"{'comT':>6}{'frac':>6}{'mult':>6}{'numl':>6}{'endq':>6}")
    for h in op_hands + non_hands:
        f0 = feats_all[h]
        star = "*" if h in op_hands else " "
        en = f"{f0['endnum_rate']:.2f}" if f0["endnum_rate"] is not None else "  -"
        w(f"   {star}{h:<22}{f0['n']:>5}{op_by_hand.get(h, 0):>4}"
          f"{f0['len_mean']:>7.1f}{f0['lines_mean']:>7.1f}"
          f"{f0['comm_mean']:>7.2f}{f0['comm_total']:>6}"
          f"{f0['frac_share']:>6.2f}{f0['multi_share']:>6.2f}"
          f"{f0['numline_rate']:>6.2f}{en:>6}")
    w("")

    w("  HAND-LEVEL Mann-Whitney permutation tests (operator vs non-operator")
    w("  hands; two-sided; unit = hand):")
    w(f"    {'feature':<46}{'op_med':>8}{'non_med':>8}{'p':>9}")

    def med(xs):
        s = sorted(xs)
        return s[len(s) // 2] if s else float("nan")

    for key, lab in FEATS:
        xs = [feats_all[h][key] for h in op_hands
              if feats_all[h][key] is not None]
        ys = [feats_all[h][key] for h in non_hands
              if feats_all[h][key] is not None]
        if not xs or not ys:
            w(f"    {lab:<46}{'-':>8}{'-':>8}{'n/a':>9}")
            continue
        r = mw_perm(xs, ys)
        _, p = r
        w(f"    {lab:<46}{med(xs):>8.2f}{med(ys):>8.2f}{fmt_p(p):>9}")
    w("")

    # sensitivity: operator hands' NON-operator tablets only
    nonop_docs = [b for b in pool if not tablets[b]["core"]]
    feats_nonop = {h: hand_features(h, nonop_docs) for h in hands}
    dropped = [h for h in op_hands if feats_nonop[h] is None]
    w("  SENSITIVITY -- is the profile the HAND or just its operator docs?")
    w("  Same tests on operator hands' NON-operator tablets only"
      + (f" (dropped, no such tablets: {dropped})" if dropped else "") + ":")
    w(f"    {'feature':<46}{'op_med':>8}{'non_med':>8}{'p':>9}")
    for key, lab in FEATS:
        xs = [feats_nonop[h][key] for h in op_hands
              if feats_nonop[h] is not None and feats_nonop[h][key] is not None]
        ys = [feats_all[h][key] for h in non_hands
              if feats_all[h][key] is not None]
        if not xs or not ys:
            w(f"    {lab:<46}{'-':>8}{'-':>8}{'n/a':>9}")
            continue
        r = mw_perm(xs, ys)
        _, p = r
        w(f"    {lab:<46}{med(xs):>8.2f}{med(ys):>8.2f}{fmt_p(p):>9}")
    w("")

    # =====================================================================
    # 4. (d) OPERATOR x OPERATOR HAND OVERLAP
    # =====================================================================
    w(BAR)
    w("4.  (d) OPERATOR x OPERATOR -- same hands or distinct sub-offices?")
    w(SUB)
    w("")
    op_hand_sets = {}
    op_doc_counts = {}
    for op in ALL_OPS:
        ids = [b for b in pool if op in tablets[b]["ops"]]
        op_doc_counts[op] = len(ids)
        op_hand_sets[op] = {hand_of[b] for b in ids}
    w("  attributed docs + hands per operator (pool = attributed single-hand")
    w("  HT tablets; verbatim -- hands are scholarly attributions):")
    for op in ALL_OPS:
        hs = sorted(op_hand_sets[op])
        flag = "  [SMALL-N]" if op_doc_counts[op] < 5 else ""
        w(f"    {op:<12} docs={op_doc_counts[op]:>2}  hands={len(hs)}: "
          f"{hs}{flag}")
    w("")

    # combo-preserving shuffle null (keeps per-doc operator combinations,
    # randomizes which docs -- hence which hands -- get them)
    combos = [frozenset(tablets[b]["ops"]) for b in pool]
    pool_hands_list = [hand_of[b] for b in pool]

    def hand_sets_from(perm_combos):
        sets = {op: set() for op in ALL_OPS}
        for hd, cb in zip(pool_hands_list, perm_combos):
            for op in cb:
                sets[op].add(hd)
        return sets

    def jac(a, b):
        u = a | b
        return (len(a & b) / len(u)) if u else float("nan")

    pairs = [(x, y) for i, x in enumerate(CORE_OPS) for y in CORE_OPS[i + 1:]
             if op_doc_counts[x] > 0 and op_doc_counts[y] > 0]
    obs_j = {pr: jac(op_hand_sets[pr[0]], op_hand_sets[pr[1]]) for pr in pairs}
    obs_i = {pr: len(op_hand_sets[pr[0]] & op_hand_sets[pr[1]]) for pr in pairs}
    multi_op_hands = sorted(h for h in hands
                            if sum(1 for op in CORE_OPS
                                   if h in op_hand_sets[op]) >= 2)
    null_j = {pr: [] for pr in pairs}
    null_multi = []
    null_adu_int = []
    adu_hands = op_hand_sets[ADU]
    core_hand_union = set().union(*(op_hand_sets[op] for op in CORE_OPS)) \
        if any(op_doc_counts[op] for op in CORE_OPS) else set()
    pc = combos[:]
    for _ in range(N_PERM):
        RNG.shuffle(pc)
        s = hand_sets_from(pc)
        for pr in pairs:
            null_j[pr].append(jac(s[pr[0]], s[pr[1]]))
        null_multi.append(sum(1 for h in hands
                              if sum(1 for op in CORE_OPS if h in s[op]) >= 2))
        cu = set().union(*(s[op] for op in CORE_OPS))
        null_adu_int.append(len(s[ADU] & cu))

    w("  PAIRWISE hand-set Jaccard vs combo-preserving shuffle null")
    w(f"  ({N_PERM}x; per-doc operator combinations preserved, doc->hand")
    w("  assignment fixed, combos shuffled over docs):")
    w(f"    {'pair':<24}{'inter':>6}{'Jaccard':>9}{'null_mu':>9}"
      f"{'p_ge':>8}{'p_le':>8}")
    for pr in pairs:
        arr = null_j[pr]
        mu = sum(arr) / len(arr)
        pge = (sum(1 for v in arr if v >= obs_j[pr] - 1e-12) + 1) / (N_PERM + 1)
        ple = (sum(1 for v in arr if v <= obs_j[pr] + 1e-12) + 1) / (N_PERM + 1)
        flag = " [SMALL-N]" if min(op_doc_counts[pr[0]],
                                   op_doc_counts[pr[1]]) < 5 else ""
        w(f"    {pr[0] + ' x ' + pr[1]:<24}{obs_i[pr]:>6}{obs_j[pr]:>9.3f}"
          f"{mu:>9.3f}{fmt_p(pge):>8}{fmt_p(ple):>8}{flag}")
    w("")
    mu_m = sum(null_multi) / len(null_multi)
    p_ge_m = (sum(1 for v in null_multi if v >= len(multi_op_hands)) + 1) \
        / (N_PERM + 1)
    p_le_m = (sum(1 for v in null_multi if v <= len(multi_op_hands)) + 1) \
        / (N_PERM + 1)
    w(f"  hands using >=2 distinct core operators: {len(multi_op_hands)} "
      f"{multi_op_hands}")
    w(f"    null mu={mu_m:.2f}   p_ge={fmt_p(p_ge_m)}   p_le={fmt_p(p_le_m)}")
    w("")
    w("    (p_ge small => the SAME hands run multiple operators MORE than")
    w("     chance: one integrated chancery.  p_le small => operators have")
    w("     DISJOINT hands: sub-offices within the chancery.)")
    w("")

    # =====================================================================
    # 5. (e) THE A-DU CONTRAST
    # =====================================================================
    w(BAR)
    w("5.  (e) A-DU CONTRAST (operator-vs-toponym UNRESOLVED -- R477/R506)")
    w(SUB)
    w("")
    adu_tabs = [b for b in all_tabs if tablets[b]["adu"]]
    adu_attr = [b for b in adu_tabs if tablets[b]["scribe"]]
    w(f"  A-DU HT tablets: {len(adu_tabs)} {sorted(adu_tabs)}")
    w(f"  ... attributed (single hand): {len(adu_attr)}")
    for b in sorted(adu_attr):
        also = sorted(set(CORE_OPS) & tablets[b]["ops"])
        w(f"    {b:<12} hand={hand_of[b]:<18} core-ops on same tablet: "
          f"{also if also else '-'}")
    if adu_hands:
        inter = adu_hands & core_hand_union
        mu_a = sum(null_adu_int) / len(null_adu_int)
        pge_a = (sum(1 for v in null_adu_int if v >= len(inter)) + 1) \
            / (N_PERM + 1)
        ple_a = (sum(1 for v in null_adu_int if v <= len(inter)) + 1) \
            / (N_PERM + 1)
        w("")
        w(f"  A-DU hands ({len(adu_hands)}): {sorted(adu_hands)}")
        w(f"  chancery (core-op) hands ({len(core_hand_union)}): "
          f"{sorted(core_hand_union)}")
        w(f"  overlap: {len(inter)} {sorted(inter)}   "
          f"Jaccard={jac(adu_hands, core_hand_union):.3f}")
        w(f"  combo-shuffle null for the overlap: mu={mu_a:.2f}  "
          f"p_ge={fmt_p(pge_a)}  p_le={fmt_p(ple_a)}   [SMALL-N: "
          f"{len(adu_attr)} attributed A-DU docs]")
    else:
        w("")
        w("  No attributed A-DU tablet at HT -- contrast UNTESTABLE on hands.")
    w("")
    w("  (Hedge: with single-digit attributed A-DU docs, this contrast is")
    w("   descriptive only; A-DU's operator status is itself unresolved.)")
    w("")

    # =====================================================================
    # 6. (f) VERDICT
    # =====================================================================
    w(BAR)
    w("6.  (f) VERDICT")
    w(SUB)
    w("")
    pA_m, pB_m = p_conc["hands-with-op (m)"]
    pA_g, pB_g = p_conc["Gini over hands"]
    conc_sig = (pA_m <= 0.05) or (pA_g <= 0.05)
    conc_sig_strat = (pB_m <= 0.05) or (pB_g <= 0.05)
    spread_sig = (pA_m >= 0.95 and pA_g >= 0.95)
    exp_m = sum(nulls[0]) / len(nulls[0])

    if conc_sig and conc_sig_strat:
        verdict = "CHANCERY-OFFICE (within the attributed subset)"
        detail = (f"operator docs concentrate on fewer hands than the null "
                  f"predicts (m={obs[0]} vs null {exp_m:.1f}, p={fmt_p(pA_m)}; "
                  f"Gini p={fmt_p(pA_g)}), and the concentration survives "
                  f"length-stratification (p={fmt_p(pB_m)}/{fmt_p(pB_g)})")
    elif conc_sig and not conc_sig_strat:
        verdict = ("WEAK-CHANCERY / LENGTH-EXPLAINED (concentration does not "
                   "survive the length-stratified null)")
        detail = (f"raw concentration (m={obs[0]} vs null {exp_m:.1f}, "
                  f"p={fmt_p(pA_m)}) is absorbed once operator status is "
                  f"reassigned within doc-length quintiles "
                  f"(p={fmt_p(pB_m)}/{fmt_p(pB_g)}): the 'office' reduces to "
                  f"'whoever writes the long ledgers'")
    elif spread_sig:
        verdict = "GENERAL-PRACTICE (operator use OVER-dispersed across hands)"
        detail = (f"operator docs are spread across MORE hands than the null "
                  f"predicts (m={obs[0]} vs null {exp_m:.1f})")
    else:
        verdict = ("GENERAL-PRACTICE (proportional spread; no concentration "
                   "beyond the hands' unequal output)")
        detail = (f"operator docs land on m={obs[0]} hands vs {exp_m:.1f} "
                  f"expected under proportional reassignment (p={fmt_p(pA_m)}); "
                  f"Gini {obs[3]:.3f} vs null {sum(nulls[3]) / N_PERM:.3f} "
                  f"(p={fmt_p(pA_g)})")
    if confound_strong:
        qualifier = ("STATED SOFTLY: attribution coverage itself is strongly "
                     "operator-biased, so the attributed subset is not a "
                     "random window on the archive")
        if not conc_sig and not spread_sig:
            verdict += "  [CONFOUNDED-BY-ATTRIBUTION-BIAS qualifier]"
    elif confound_present:
        qualifier = ("stated with care: attribution coverage is moderately "
                     "operator-biased")
    else:
        qualifier = ("attribution coverage shows no strong operator bias, so "
                     "the verdict may be stated at face value for the "
                     "attributed subset")

    w(f"  VERDICT : {verdict}")
    w("")
    for line in wrap("BASIS: " + detail + ".", 74, "  "):
        w(line)
    w("")
    for line in wrap(
            f"CONFOUND CARRY-THROUGH: {qualifier}. Operator tablets are "
            f"attributed at {100 * rate_op:.0f}% vs {100 * rate_non:.0f}% "
            f"(ratio {ratio:.2f}, Fisher p={fmt_p(p1)}; length-stratified "
            f"residual p={fmt_p(p_strat)}). {b_cell} operator tablet(s) have "
            f"no hand at all and could redistribute any observed "
            f"concentration.", 74, "  "):
        w(line)
    w("")

    # ---------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(SUB)
    summary = (
        f"Among {N_pop} HT tablets, {len(attr_tabs)} ({100 * rate_all:.0f}%) "
        f"carry a GORILA/Younger hand attribution; operator-bearing tablets "
        f"are attributed at {100 * rate_op:.0f}% vs {100 * rate_non:.0f}% for "
        f"the rest (ratio {ratio:.2f}, Fisher one-sided p={fmt_p(p1)}; after "
        f"length stratification p={fmt_p(p_strat)}). Within the attributed "
        f"single-hand pool (N={N}, {len(hands)} hands), the {K} operator "
        f"tablets fall on m={obs[0]} hands (null A expectation "
        f"{exp_m:.1f}, p_conc={fmt_p(pA_m)}; length-stratified null B "
        f"p={fmt_p(pB_m)}); Gini over hands {obs[3]:.3f} "
        f"(pA={fmt_p(pA_g)}, pB={fmt_p(pB_g)}). "
        f"Hands using >=2 distinct operators: {len(multi_op_hands)} "
        f"(null {mu_m:.1f}, p_ge={fmt_p(p_ge_m)}). VERDICT: {verdict}. "
        f"All hand-level claims describe the attributed subset only; hand "
        f"attributions are scholarly metadata, and {b_cell} operator "
        f"tablet(s) remain unattributed. Administrative-organization claims "
        f"only; no phonetic readings."
    )
    for line in wrap(summary, 76):
        w(line)
    w("")
    w(BAR)
    w("END R535")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
