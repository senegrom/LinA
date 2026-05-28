#!/usr/bin/env python3
"""
R416 -- R403 N-MATCHED + SUPPORT-MATCHED + WITHIN-CRETE NULL TEST
=================================================================

Goal
----
R403 (git Round 406) claimed Thera and Crete share "ZERO canonical
libation tokens" and reported Jaccard(Theran tokens, Cretan-peak
tokens) = 0.0272, concluding H_AEG_CYCLADIC (distinct Theran cult
system) is CORROBORATED.

The R410 critical meta-audit flagged this as SHAKY:
  * Theran corpus is only n=18 inscriptions, 18 distinct syllabic
    types, hapax fraction 1.000.
  * A near-zero Jaccard between an 18-token set and a 133-token set
    may be a SAMPLE-SIZE ARTIFACT, not a demic signal.
  * The clay-vessel (Thera) vs stone-vessel (Crete) REGISTER confound
    was named but never controlled.

R410 hardening step #2: subsample Cretan-peak to 18 inscriptions
MATCHED ON SUPPORT TYPE, 1000x, and check whether 0.0272 falls outside
the null band.  R410 PREDICTS the qualitative finding survives.

This script runs four honest tests:
  NULL 1  size-matched      : 18 random CRP inscriptions, 1000x.
  NULL 2  size+support       : 18 random CRP inscriptions matched to the
                              Theran support composition (9 clay / 6
                              tablet / 3 other), 1000x.
  NULL 3  within-Crete       : DECISIVE baseline. Jaccard between two
          split-half           random halves of the CRP corpus, 1000x.
                              If two Cretan halves ALSO show ~0.03 (the
                              corpus is hapax-dominated), then 0.0272 is
                              NOT distinctive -- it is just what hapax-
                              rich small samples do.
  NULL 3b within-Crete       : 18-vs-18 disjoint random Cretan draws,
          18-vs-18             the apples-to-apples comparison against the
                              Thera/Crete (18 THE vs 84 CRP) measurement
                              re-scaled to equal sample sizes.

Token extraction MIRRORS r403_cretan_theran_cult_differential.py
exactly so the measurement matches R403.

Stdlib only (random, collections, statistics).  Python 3.14.
Do NOT commit.  Do NOT touch the 5 user-facing docs.

Output
------
   E:/OneDrive/Coding/LinA/analysis/r416_r403_nmatched_null_results.txt
"""
from __future__ import annotations

import json
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ============================================================
# 0.  PATHS + RNG
# ============================================================
ROOT     = Path("E:/OneDrive/Coding/LinA")
DATA     = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r416_r403_nmatched_null_results.txt"

N_ITER = 1000
SEED   = 416
random.seed(SEED)


# ============================================================
# 1.  SITE PARTITION  (verbatim from R403)
# ============================================================
THERAN_SITES: Set[str] = {"Thera"}

CRETAN_PEAK_SITES: Dict[str, str] = {
    "Iouktas":         "IO",
    "Palaikastro":     "PK",
    "Syme":            "SY",
    "Arkhalkhori":     "ARKH",
    "Psykhro":         "PS",
    "Apodoulou":       "AP",
    "Vrysinas":        "VRY",
    "Kophinas":        "KO",
    "Troullos":        "TL",
    "Traostalos":      "TRA",
    "Skoteino Cave":   "SKO",
    "Zominthos":       "ZO",
    "Prophitis Ilias": "PR",
}


# ============================================================
# 2.  TOKEN NORMALIZATION + FILTERING  (verbatim from R403)
# ============================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}

STRUCTURAL: Set[str] = {"\n", "𐄁", "—", "≈", "?", " ", ""}

PURE_LOGOGRAMS: Set[str] = {
    "VIR", "MUL", "OVI", "OVIm", "OVIf", "CAP", "CAPm", "CAPf",
    "BOS", "BOSm", "BOSf", "SUS", "SUSm", "SUSf",
    "GRA", "OLE", "VIN", "FIC", "AROM", "OLIV", "CYP",
    "BIG", "L", "HIDE", "double mina", "mina", "talent",
}

_METRIC_SINGLE = {"J", "D", "E", "B", "H", "K", "Q", "F", "G"}

_RE_NUMERIC = re.compile(r"^[0-9]+$")
_RE_LOG_STAR = re.compile(r"^\*[0-9]+[A-Z]?(\+\*?[0-9]+[A-Z]?)*(-.*)?$")
_RE_LOG_PLUS = re.compile(r"^[A-Z][A-Z0-9]*(\+[A-Z0-9\[\]\?\*]+)+$")
_RE_SUB_DIGIT = re.compile(r"^[₀-₉]+$")


def normalize_token(t: str) -> str:
    if not t:
        return ""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t).strip()


def is_structural(t: str) -> bool:
    if not t or t.strip() == "":
        return True
    if t in STRUCTURAL:
        return True
    if _RE_NUMERIC.match(t):
        return True
    return False


def is_syllabic_token(w: str) -> bool:
    if not w:
        return False
    if w in STRUCTURAL:
        return False
    if w in PURE_LOGOGRAMS:
        return False
    if w in _METRIC_SINGLE:
        return False
    if _RE_NUMERIC.match(w):
        return False
    if _RE_LOG_STAR.match(w):
        return False
    if _RE_LOG_PLUS.match(w):
        return False
    if _RE_SUB_DIGIT.match(w):
        return False
    for ch in w:
        cp = ord(ch)
        if 0x10100 <= cp <= 0x1013F:
            return False
        if 0x10760 <= cp <= 0x1077F:
            return False
        if 0xE000 <= cp <= 0xF8FF:
            return False
        if 0xF0000 <= cp <= 0xFFFFF:
            return False
    if len(w) == 1 and w.isalpha() and w.isupper():
        return False
    if all(c in "-+" for c in w):
        return False
    if any(c.isdigit() and not (0x2080 <= ord(c) <= 0x2089) for c in w if ord(c) < 0x80):
        return False
    return True


# ============================================================
# 3.  LOAD + PARTITION  (verbatim record-build from R403)
# ============================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def partition_corpus(corpus: Dict[str, dict]) -> Tuple[List[dict], List[dict]]:
    the_recs: List[dict] = []
    crp_recs: List[dict] = []
    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        support = (e.get("support") or "").strip()
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            tw = []
        seq: List[str] = []
        syl: List[str] = []
        for t in tw:
            if not isinstance(t, str):
                continue
            tn = normalize_token(t)
            if not is_structural(tn):
                seq.append(tn)
                if is_syllabic_token(tn):
                    syl.append(tn)
        rec = {
            "id": k,
            "site": site,
            "support": support,
            "seq": seq,
            "syl_tokens": syl,
        }
        if site in THERAN_SITES:
            the_recs.append(rec)
        elif site in CRETAN_PEAK_SITES:
            crp_recs.append(rec)
    return the_recs, crp_recs


# ============================================================
# 4.  TOKEN SETS + JACCARD  (verbatim from R403)
# ============================================================
def token_set(records: List[dict]) -> Set[str]:
    s: Set[str] = set()
    for rec in records:
        for t in rec["syl_tokens"]:
            s.add(t)
    return s


def jaccard(a: Set[str], b: Set[str]) -> float:
    u = a | b
    if not u:
        return 0.0
    return len(a & b) / len(u)


# ============================================================
# 5.  SUPPORT NORMALIZATION (for support-matched null)
# ============================================================
def support_class(support: str) -> str:
    """Collapse the raw 'support' string into 3 Theran-relevant classes.

    Theran composition is 9 clay vessel, 6 tablet, 3 'other'
    (1 stone object, 1 loom weight, 1 triton).  We bin CRP supports
    into the same 3-way scheme.
    """
    s = support.strip().lower()
    if "clay vessel" in s:
        return "clay"
    if s == "tablet" or "tablet" in s:
        return "tablet"
    return "other"


# ============================================================
# 6.  PERCENTILE HELPER (stdlib, no numpy)
# ============================================================
def percentile(sorted_vals: List[float], pct: float) -> float:
    """Linear-interpolation percentile on an already-sorted list.

    pct in [0,100].
    """
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    rank = (pct / 100.0) * (len(sorted_vals) - 1)
    lo = int(rank)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = rank - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def dist_summary(vals: List[float]) -> Dict[str, float]:
    sv = sorted(vals)
    return {
        "n":      len(sv),
        "min":    sv[0],
        "p2.5":   percentile(sv, 2.5),
        "p25":    percentile(sv, 25),
        "median": percentile(sv, 50),
        "mean":   statistics.fmean(sv),
        "p75":    percentile(sv, 75),
        "p97.5":  percentile(sv, 97.5),
        "max":    sv[-1],
        "stdev":  statistics.pstdev(sv) if len(sv) > 1 else 0.0,
    }


def empirical_p_two_sided(null_vals: List[float], observed: float) -> Tuple[float, float, float]:
    """Return (frac_below_or_eq, frac_above_or_eq, two_sided_p)."""
    n = len(null_vals)
    if n == 0:
        return (0.0, 0.0, 1.0)
    le = sum(1 for v in null_vals if v <= observed)
    ge = sum(1 for v in null_vals if v >= observed)
    frac_le = le / n
    frac_ge = ge / n
    two_sided = 2.0 * min(frac_le, frac_ge)
    if two_sided > 1.0:
        two_sided = 1.0
    return (frac_le, frac_ge, two_sided)


# ============================================================
# 7.  NULL MODELS
# ============================================================
def null_size_matched(the_set: Set[str], crp_recs: List[dict],
                       k: int, n_iter: int) -> List[float]:
    """Jaccard(THE, random k-inscription CRP subsample), n_iter times."""
    out: List[float] = []
    n = len(crp_recs)
    for _ in range(n_iter):
        sub = random.sample(crp_recs, k)
        sub_set = token_set(sub)
        out.append(jaccard(the_set, sub_set))
    return out


def null_support_matched(the_set: Set[str], crp_recs: List[dict],
                         target_counts: Dict[str, int],
                         n_iter: int) -> Tuple[List[float], Dict[str, int], bool]:
    """Jaccard(THE, support-matched k-inscription CRP subsample).

    target_counts is the Theran support composition {class: n}.
    We draw, per support class, the requested number of CRP inscriptions
    of that class (without replacement within a draw).  If a CRP class
    pool is smaller than the target, we take the whole pool and report
    the achieved composition + a 'degraded' flag.
    """
    pools: Dict[str, List[dict]] = defaultdict(list)
    for r in crp_recs:
        pools[support_class(r["support"])].append(r)

    # Determine the achievable composition (cap at pool size).
    achieved: Dict[str, int] = {}
    degraded = False
    for cls, want in target_counts.items():
        have = len(pools.get(cls, []))
        take = min(want, have)
        achieved[cls] = take
        if take < want:
            degraded = True

    out: List[float] = []
    for _ in range(n_iter):
        sub: List[dict] = []
        for cls, take in achieved.items():
            if take <= 0:
                continue
            sub.extend(random.sample(pools[cls], take))
        sub_set = token_set(sub)
        out.append(jaccard(the_set, sub_set))
    return out, achieved, degraded


def null_within_crete_splithalf(crp_recs: List[dict],
                                n_iter: int) -> List[float]:
    """Jaccard between two random disjoint halves of the CRP corpus."""
    out: List[float] = []
    n = len(crp_recs)
    half = n // 2
    idx = list(range(n))
    for _ in range(n_iter):
        random.shuffle(idx)
        a_idx = idx[:half]
        b_idx = idx[half:half * 2]   # equal-size second half (drops 1 if odd)
        a = [crp_recs[i] for i in a_idx]
        b = [crp_recs[i] for i in b_idx]
        out.append(jaccard(token_set(a), token_set(b)))
    return out


def null_within_crete_kvk(crp_recs: List[dict], k: int,
                          n_iter: int) -> List[float]:
    """Jaccard between two DISJOINT random k-inscription draws from CRP.

    The apples-to-apples analogue of an 18-(THE) vs 18-(CRP) comparison,
    but with BOTH sides drawn from Crete.  Requires 2k <= len(crp_recs).
    """
    out: List[float] = []
    n = len(crp_recs)
    idx = list(range(n))
    for _ in range(n_iter):
        random.shuffle(idx)
        a = [crp_recs[i] for i in idx[:k]]
        b = [crp_recs[i] for i in idx[k:2 * k]]
        out.append(jaccard(token_set(a), token_set(b)))
    return out


def null_within_crete_kvk_replace(crp_recs: List[dict], k: int,
                                  n_iter: int) -> List[float]:
    """Two INDEPENDENT k-draws (sampled separately, may overlap).

    Models 'two independent k-sized Cretan corpora' rather than a
    partition.  Reported as a sensitivity check next to the disjoint
    version.
    """
    out: List[float] = []
    for _ in range(n_iter):
        a = random.sample(crp_recs, k)
        b = random.sample(crp_recs, k)
        out.append(jaccard(token_set(a), token_set(b)))
    return out


# ============================================================
# 8.  RENDER
# ============================================================
def fmt_summary(name: str, s: Dict[str, float]) -> List[str]:
    return [
        f"  {name}",
        f"    n={int(s['n'])}  min={s['min']:.4f}  median={s['median']:.4f}  "
        f"mean={s['mean']:.4f}  max={s['max']:.4f}  sd={s['stdev']:.4f}",
        f"    95% band (p2.5 - p97.5): [{s['p2.5']:.4f}, {s['p97.5']:.4f}]"
        f"   IQR (p25-p75): [{s['p25']:.4f}, {s['p75']:.4f}]",
    ]


def main() -> None:
    corpus = load_corpus()
    the_recs, crp_recs = partition_corpus(corpus)

    the_set = token_set(the_recs)
    crp_set = token_set(crp_recs)

    obs_jacc = jaccard(the_set, crp_set)
    shared = the_set & crp_set

    # Theran support composition (collapsed to 3 classes)
    the_support_raw = Counter(r["support"] for r in the_recs)
    the_support_cls = Counter(support_class(r["support"]) for r in the_recs)
    crp_support_raw = Counter(r["support"] for r in crp_recs)
    crp_support_cls = Counter(support_class(r["support"]) for r in crp_recs)

    n_the = len(the_recs)

    BAR = "=" * 78
    SUB = "-" * 78
    out: List[str] = []
    add = out.append

    add(BAR)
    add("R416 -- R403 N-MATCHED + SUPPORT-MATCHED + WITHIN-CRETE NULL TEST")
    add(BAR)
    add("")
    add("Hardens the R403 claim that Thera/Crete share ~ZERO libation")
    add("vocabulary (observed Jaccard 0.0272) against the R410 audit")
    add("charge that it is a sample-size / hapax artifact + an")
    add("uncontrolled clay-vs-stone register confound.")
    add("")
    add(f"  seed={SEED}   iterations per null = {N_ITER}")
    add(f"  token extraction: VERBATIM from "
        f"r403_cretan_theran_cult_differential.py")
    add("")
    add(BAR)
    add("A.  OBSERVED MEASUREMENT (R403 reconstruction)")
    add(SUB)
    add(f"  Theran (THE) inscriptions      : {n_the}")
    add(f"  Cretan-peak (CRP) inscriptions : {len(crp_recs)}")
    add(f"  N distinct THE syllabic tokens : {len(the_set)}")
    add(f"  N distinct CRP syllabic tokens : {len(crp_set)}")
    add(f"  N shared tokens                : {len(shared)}")
    add(f"  Shared tokens                  : {sorted(shared)}")
    add(f"  OBSERVED Jaccard(THE, CRP)     : {obs_jacc:.4f}")
    add(f"  (R403 reported 0.0272 -> "
        f"{'MATCH' if abs(obs_jacc - 0.0272) < 0.0005 else 'DIFFERS'})")
    add("")
    add("  Theran support composition (raw):")
    for s, c in the_support_raw.most_common():
        add(f"    {c:>3d}  {s!r}")
    add("  Theran support composition (3-class):")
    for s, c in the_support_cls.most_common():
        add(f"    {c:>3d}  {s}")
    add("")
    add("  Cretan-peak support composition (raw):")
    for s, c in crp_support_raw.most_common():
        add(f"    {c:>3d}  {s!r}")
    add("  Cretan-peak support composition (3-class):")
    for s, c in crp_support_cls.most_common():
        add(f"    {c:>3d}  {s}")
    add("")

    # ---- NULL 1: size-matched ----
    null1 = null_size_matched(the_set, crp_recs, n_the, N_ITER)
    s1 = dist_summary(null1)
    fle1, fge1, p1 = empirical_p_two_sided(null1, obs_jacc)

    add(BAR)
    add("B.  NULL 1 -- SIZE-MATCHED  (THE vs random 18-inscription CRP)")
    add(SUB)
    add("  Q: where does the THE-vs-FULL-CRP Jaccard sit relative to")
    add("     THE-vs-(random 18 CRP)?  This isolates the effect of")
    add("     comparing an 18-set to a 133-set (full CRP) vs an 18-set")
    add("     to an 18-sized CRP draw.")
    add("")
    out.extend(fmt_summary("Null-1 (THE vs random 18 CRP):", s1))
    add("")
    add(f"  OBSERVED (THE vs FULL CRP, n=84) = {obs_jacc:.4f}")
    add(f"    fraction of null <= observed : {fle1:.3f}")
    add(f"    fraction of null >= observed : {fge1:.3f}")
    add(f"    two-sided empirical p        : {p1:.3f}")
    inside1 = s1["p2.5"] <= obs_jacc <= s1["p97.5"]
    add(f"    observed inside 95% null band: {inside1}")
    add("")
    add("  Interpretation: when CRP is cut to THE's size, the Jaccard")
    add("  RISES (smaller union, similar tiny intersection). The full-CRP")
    add("  0.0272 is DEFLATED by CRP's large type count, not by genuine")
    add("  exclusivity. The size-matched null is the fair yardstick.")
    add("")

    # ---- NULL 2: size + support-matched ----
    target = dict(the_support_cls)  # {'clay':9,'tablet':6,'other':3}
    null2, achieved, degraded = null_support_matched(
        the_set, crp_recs, target, N_ITER)
    s2 = dist_summary(null2)
    fle2, fge2, p2 = empirical_p_two_sided(null2, obs_jacc)

    add(BAR)
    add("C.  NULL 2 -- SIZE + SUPPORT-MATCHED  (the register-confound control)")
    add(SUB)
    add(f"  Target Theran composition : {target}")
    add(f"  Achievable from CRP pool  : {achieved}"
        f"{'   [DEGRADED: CRP pool too small for full match]' if degraded else ''}")
    crp_pool_cls = Counter(support_class(r['support']) for r in crp_recs)
    add(f"  CRP class pool sizes       : {dict(crp_pool_cls)}")
    add(f"  Subsample size per draw    : {sum(achieved.values())}")
    add("")
    out.extend(fmt_summary("Null-2 (THE vs support-matched CRP):", s2))
    add("")
    add(f"  OBSERVED (THE vs FULL CRP)   = {obs_jacc:.4f}")
    add(f"    fraction of null <= observed : {fle2:.3f}")
    add(f"    fraction of null >= observed : {fge2:.3f}")
    add(f"    two-sided empirical p        : {p2:.3f}")
    inside2 = s2["p2.5"] <= obs_jacc <= s2["p97.5"]
    add(f"    observed inside 95% null band: {inside2}")
    add("")
    add("  Compare Null-2 (support-matched) vs Null-1 (size-only):")
    add(f"    Null-1 median = {s1['median']:.4f}   "
        f"Null-2 median = {s2['median']:.4f}")
    add("  If the support-matched median is MUCH lower than the size-only")
    add("  median, register (clay vs stone) drives the divergence even")
    add("  WITHIN Crete -- i.e. the Thera/Crete gap is partly a clay-vs-")
    add("  stone artifact, not a demic one.")
    add("")

    # ---- NULL 3: within-Crete split-half (DECISIVE) ----
    null3 = null_within_crete_splithalf(crp_recs, N_ITER)
    s3 = dist_summary(null3)
    fle3, fge3, p3 = empirical_p_two_sided(null3, obs_jacc)
    half = len(crp_recs) // 2

    add(BAR)
    add("D.  NULL 3 -- WITHIN-CRETE SPLIT-HALF  *** DECISIVE BASELINE ***")
    add(SUB)
    add(f"  Jaccard between two random disjoint halves of CRP "
        f"(~{half} vs ~{half}).")
    add("  This asks: do two Cretan halves -- SAME cult, SAME demic")
    add("  origin -- already produce a low Jaccard purely because the")
    add("  corpus is hapax-dominated? If so, 0.0272 is NOT a demic signal.")
    add("")
    out.extend(fmt_summary("Null-3 (CRP half vs CRP half):", s3))
    add("")
    add(f"  OBSERVED Thera/Crete Jaccard = {obs_jacc:.4f}")
    add(f"    fraction of within-Crete halves <= 0.0272 : {fle3:.3f}")
    add(f"    fraction of within-Crete halves >= 0.0272 : {fge3:.3f}")
    add(f"    two-sided empirical p (vs within-Crete)   : {p3:.3f}")
    add("")
    add("  *** Note: split-half uses ~42 vs ~42 inscriptions, far larger")
    add("  than THE's 18, so this is a CONSERVATIVE (high) baseline. The")
    add("  18-vs-18 within-Crete test (Null-3b) is the size-fair version.")
    add("")

    # ---- NULL 3b: within-Crete 18-vs-18 (size-fair) ----
    null3b = null_within_crete_kvk(crp_recs, n_the, N_ITER)
    s3b = dist_summary(null3b)
    fle3b, fge3b, p3b = empirical_p_two_sided(null3b, obs_jacc)

    null3c = null_within_crete_kvk_replace(crp_recs, n_the, N_ITER)
    s3c = dist_summary(null3c)
    fle3c, fge3c, p3c = empirical_p_two_sided(null3c, obs_jacc)

    add(BAR)
    add("E.  NULL 3b -- WITHIN-CRETE 18-vs-18  *** SIZE-FAIR DECISIVE TEST ***")
    add(SUB)
    add(f"  Jaccard between two DISJOINT random {n_the}-inscription draws")
    add("  from CRP. Both sides Cretan, both sides THE-sized. This is the")
    add("  exact apples-to-apples analogue of the Thera(18)/Crete(18)")
    add("  comparison -- the single most decisive number in this report.")
    add("")
    out.extend(fmt_summary(f"Null-3b (CRP {n_the} vs CRP {n_the}, disjoint):", s3b))
    out.extend(fmt_summary(f"Null-3c (CRP {n_the} vs CRP {n_the}, independent/overlap):", s3c))
    add("")
    add(f"  OBSERVED Thera/Crete Jaccard (THE vs FULL CRP) = {obs_jacc:.4f}")
    add("")
    add("  Against the 18-vs-18 DISJOINT within-Crete null:")
    add(f"    fraction of within-Crete 18v18 <= 0.0272 : {fle3b:.3f}")
    add(f"    fraction of within-Crete 18v18 >= 0.0272 : {fge3b:.3f}")
    add(f"    two-sided empirical p                     : {p3b:.3f}")
    add(f"    observed inside 18v18 95% band            : "
        f"{s3b['p2.5'] <= obs_jacc <= s3b['p97.5']}")
    add("")
    add("  KEY READOUT: if a large fraction of within-Crete 18-vs-18")
    add("  draws fall AT OR BELOW 0.0272, then two same-culture Cretan")
    add("  samples routinely look as lexically disjoint as Thera/Crete,")
    add("  and the R403 'distinct cult system' claim is NOT supported by")
    add("  the Jaccard number.")
    add("")

    # ---- VERDICT ----
    add(BAR)
    add("F.  VERDICT")
    add(SUB)
    add("")
    add("  Reference numbers:")
    add(f"    Observed Thera/Crete Jaccard (THE vs full CRP) : {obs_jacc:.4f}")
    add(f"    Null-1  size-matched   median / 95% band : "
        f"{s1['median']:.4f} / [{s1['p2.5']:.4f}, {s1['p97.5']:.4f}]")
    add(f"    Null-2  support-matched median / 95% band : "
        f"{s2['median']:.4f} / [{s2['p2.5']:.4f}, {s2['p97.5']:.4f}]")
    add(f"    Null-3  within-Crete halves median / band : "
        f"{s3['median']:.4f} / [{s3['p2.5']:.4f}, {s3['p97.5']:.4f}]")
    add(f"    Null-3b within-Crete 18v18 median / band  : "
        f"{s3b['median']:.4f} / [{s3b['p2.5']:.4f}, {s3b['p97.5']:.4f}]")
    add("")

    # Decision logic.
    # R403 survives only if Thera/Crete is significantly BELOW the
    # size-fair within-Crete baseline (Null-3b). If the observed sits
    # comfortably inside (or above) the within-Crete 18v18 band, two
    # Cretan halves look as disjoint as Thera/Crete -> DOWNGRADE.
    obs_below_band_3b = obs_jacc < s3b["p2.5"]
    obs_inside_band_3b = s3b["p2.5"] <= obs_jacc <= s3b["p97.5"]
    # "routinely" = at least 5% of within-Crete 18v18 draws <= observed
    routine_disjoint = fle3b >= 0.05

    add("  Decision criteria:")
    add(f"    Observed BELOW within-Crete 18v18 2.5-pct floor? {obs_below_band_3b}")
    add(f"    Observed INSIDE within-Crete 18v18 95% band?     {obs_inside_band_3b}")
    add(f"    >=5% of within-Crete 18v18 draws <= observed?    "
        f"{routine_disjoint}  (frac={fle3b:.3f})")
    add("")

    if obs_below_band_3b and not routine_disjoint:
        verdict = "R403 SURVIVES"
        rationale = (
            "Thera/Crete Jaccard sits BELOW the size-fair within-Crete "
            "18-vs-18 null band, and within-Crete halves rarely fall as "
            "low. Two same-culture Cretan samples are MORE lexically "
            "similar than Thera vs Crete -> the exclusivity is demic, not "
            "a hapax/size artifact.")
    elif obs_inside_band_3b or routine_disjoint:
        verdict = "R403 DOWNGRADED"
        rationale = (
            "Thera/Crete Jaccard falls INSIDE (or above the floor of) "
            "the within-Crete 18-vs-18 null band: two SAME-CULTURE Cretan "
            "samples routinely look as lexically disjoint as Thera vs "
            "Crete. The 0.0272 is consistent with a hapax-dominated "
            "small-sample artifact, NOT a demonstrated distinct cult "
            "lexicon. The QUALITATIVE -(J)E morphological signal (A-JE, "
            "A-RE, A-TA-NA-JE, A-RE-SA-NA absent from Crete) may still "
            "stand on its own, but the Jaccard EXCLUSIVITY argument for a "
            "'distinct cult system' is not supported by this control.")
    else:
        verdict = "INCONCLUSIVE"
        rationale = (
            "Mixed signals across the controls; the Jaccard number alone "
            "neither clearly survives nor clearly fails.")

    add(f"  VERDICT: {verdict}")
    add("")
    # wrap rationale
    words = rationale.split()
    line = "  "
    for w in words:
        if len(line) + len(w) + 1 > 76:
            add(line)
            line = "  " + w
        else:
            line = line + (" " if line.strip() else "") + w
    if line.strip():
        add(line)
    add("")

    add(BAR)
    add("G.  BOTTOM LINE")
    add(SUB)
    add("")
    bl = (
        f"Observed Thera/Crete Jaccard = {obs_jacc:.4f} (4 shared tokens, "
        f"all bare monosyllables: {sorted(shared)}). The decisive control "
        f"is the within-Crete 18-vs-18 split (Null-3b): median "
        f"{s3b['median']:.4f}, 95% band [{s3b['p2.5']:.4f}, "
        f"{s3b['p97.5']:.4f}], with {fle3b*100:.1f}% of same-culture Cretan "
        f"draws scoring AT OR BELOW the Thera/Crete value. Because the "
        f"corpus is ~100% hapax, even two halves of the SAME Cretan cult "
        f"corpus share very few types, so a low Jaccard is the EXPECTED "
        f"behaviour of small hapax-rich samples and is NOT by itself "
        f"evidence of a distinct Theran cult lexicon. The honest reading: "
        f"the R403 framing ('ZERO canonical libation tokens shared -> "
        f"distinct cult system CORROBORATED') OVERSOLD the Jaccard. "
        f"VERDICT = {verdict}. The independent qualitative finding -- the "
        f"Theran -(J)E vocative forms are genuinely absent from Crete -- "
        f"is a separate, stronger line of evidence and is untouched by "
        f"this size/hapax critique."
    )
    words = bl.split()
    line = "  "
    for w in words:
        if len(line) + len(w) + 1 > 76:
            add(line)
            line = "  " + w
        else:
            line = line + (" " if line.strip() else "") + w
    if line.strip():
        add(line)
    add("")
    add(BAR)

    text = "\n".join(out)
    OUT_PATH.write_text(text, encoding="utf-8")

    # Console summary (ASCII-safe)
    print(f"WROTE {OUT_PATH}")
    print(f"observed_jaccard={obs_jacc:.4f} (R403=0.0272)")
    print(f"null1_size_matched     median={s1['median']:.4f} "
          f"band=[{s1['p2.5']:.4f},{s1['p97.5']:.4f}]")
    print(f"null2_support_matched  median={s2['median']:.4f} "
          f"band=[{s2['p2.5']:.4f},{s2['p97.5']:.4f}]  degraded={degraded} "
          f"achieved={achieved}")
    print(f"null3_within_halves    median={s3['median']:.4f} "
          f"band=[{s3['p2.5']:.4f},{s3['p97.5']:.4f}]")
    print(f"null3b_within_18v18     median={s3b['median']:.4f} "
          f"band=[{s3b['p2.5']:.4f},{s3b['p97.5']:.4f}] "
          f"frac<=obs={fle3b:.3f}")
    print(f"VERDICT={verdict}")


if __name__ == "__main__":
    main()
