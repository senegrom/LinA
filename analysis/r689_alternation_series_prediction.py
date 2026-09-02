"""
R689 -- CONSONANT-SERIES HYPOTHESES FOR UNVALUED SIGNS FROM THEIR ALTERNATION
        PARTNERS, CALIBRATED BY LEAVE-ONE-SIGN-OUT ON LINEAR B AND LINEAR A
==============================================================================

Question. R687 showed that Linear A minimal pairs (undamaged, purely syllabic
word types of equal length differing in exactly one sign) keep the transferred
consonant series about 1.85x more often than a label-permutation null
(word-final ~2.0x; Linear B through the same pipeline ~1.7-1.8x). R687 left
162 pairs UNCLASSIFIABLE because one sign has no plain CV/V label (numbered
*NNN signs and the subscript forms RA2, TA2, PA3, PU2). This round turns the
R687 enrichment into an inference: if alternation preserves the series, an
unvalued sign X that stands in minimal pairs with labelled signs Y1, Y2, ...
inherits a SERIES hypothesis from the majority series of its partners
(Kober-triplet logic applied to the masked-sign problem). R669 (context
similarity under the frozen R668 procedure) abstained on all 22 eligible
numbered signs; this is an independent, alternation-based route.

Pre-registered design (fixed before the run; no exploratory pass preceded it)
-----------------------------------------------------------------------------
Inputs: R687's own loaders and minimal-pair enumerator are imported (module
hashed). The plain-sign set is R687's regex-defined set (53 LA signs, 62 LB
signs). Its regex quirks are retained for comparability and disclosed, never
repaired post hoc: LA AU, GRA, NWA, OLE parse as singleton series A, GR, NW,
OL; LB ai/au parse as a two-member series A.

1. Likelihood model. For a target sign X with labelled partner multiset {Y}
   (one entry per minimal pair; position stratum final / non-final recorded):
       P(c | partners)  ~  prior(c) * PROD_partners ( r_s  if series(Y) = c else 1 )
   prior(c) = share of plain signs in series c within the label pool; r_s = the
   R687 same-consonant enrichment ratio observed/null for the partner's position
   stratum s. The "r_c" of the design note is read as the stratum ratio applied
   to whichever hypothesis c matches the partner; ratios are NOT series-specific.
   Null means are the exact expectation of R687's label-permutation null
   (per pair: sum_c n_c(n_c-1) / (N(N-1))), which equals R687's Monte Carlo
   means to <0.2% and is re-verified by a seeded in-script permutation check.
   Separate r_final / r_nonfinal are used when both strata hold >= 20
   same-consonant pairs in the calibration set, else the pooled ratio.
   Vowel class (secondary, reported but weighted lower): the identical model
   with prior(v) = share of plain signs carrying vowel v and r_s = same-vowel
   enrichment under R687's within-series null (exact expectation).
   Abstain unless labelled partners >= 2 and max posterior >= T = 0.60.
   Abstention reasons: TOO_FEW_PARTNERS; BELOW_THRESHOLD (partners unanimous);
   CONFLICTING_PARTNERS (partners span >= 2 classes).

2. Positive control / calibration. Leave-one-sign-out over all plain signs:
   mask S, drop it from the label pool and every pair involving it from the
   calibration set, recompute ratios and priors, predict S from its partners,
   compare with truth. Run on Linear B (values known) and on Linear A's plain
   signs. Metrics: top-1 accuracy overall (abstention counts as wrong),
   accuracy among non-abstained predictions, abstention rate, calibration by
   posterior bin (0.6-0.7, 0.7-0.8, 0.8-0.9, 0.9-1.0). Baselines: majority-
   series guess (evaluated on the same signs) and random-series guess (uniform
   over series; prior-weighted). Singleton-series signs are unrecoverable by
   construction (prior 0 once masked); they are counted as errors, not dropped.

3. Application. Every Linear A sign without a plain label that occurs in the
   R687 word-type set. A PROVISIONAL_SERIES_HYPOTHESIS requires: the control
   passed; max posterior >= T; and, in the target's posterior bin, LB
   leave-one-out accuracy among non-abstained predictions >= 0.80 AND LA
   plain-sign leave-one-out accuracy >= 0.70, each bin holding >= 5 predictions
   in that corpus (an empty or thinly populated bin is uncalibrated). Above T
   but failing the gate -> SERIES_LEAN_UNCALIBRATED. Otherwise ABSTAIN + reason.

4. R669 cross-check (descriptive only): the consonant class of R669's
   diagnostic winner (column top_candidate) versus the R689 top series.

Verdict rule (mechanical). The control passes iff LB accuracy among
non-abstained predictions >= 0.80 AND it exceeds the majority-series baseline
on the same signs by >= 0.20.
  POSITIVE_CONTROL_FAIL                      if the control fails;
  POSITIVE_CONTROL_PASS_WITH_<N>_HYPOTHESES  if N >= 1 PROVISIONAL rows;
  POSITIVE_CONTROL_PASS_ALL_ABSTAIN          otherwise.

Claim ceiling. A series hypothesis is a consonant CLASS, never a phonetic
value; nothing is promoted. Series leans and vowel-class leans are separate
outputs with separate calibration and must not be combined into a syllable.
No sign value, reading, baseline, or affiliation claim follows. Standard
library only; deterministic (the inference is closed-form; the seed governs
only the permutation cross-checks).

Post-hoc addendum (written AFTER the pre-registered run; disclosed, not
pre-registered). The positive control failed, with the wrong predictions
concentrated on the series whose signs are most frequent as partners. A
diagnostic block was then added. It changes no pre-registered gate, no Linear
A decision, and not the verdict. It (i) decomposes R687's label-permutation
enrichment into a series-level frequency-concentration factor (P_freq / p_sc:
frequent signs clustering in few series) and a pair-level residual
(observed / P_freq), (ii) tests the residual under a seeded endpoint
re-pairing null, and (iii) re-runs the leave-one-out control under the exact
likelihood of which the pre-registered form is the b_c -> 0 limit
(P(Y in c | X in c) = r*b_c; P(Y in c' | X in c) = b_c'(1 - r*b_c)/(1 - b_c)).
The exact likelihood is NOT applied to any unlabelled Linear A sign here; a
successor round must pre-register it before any application.
"""
from __future__ import annotations

import collections
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r687_grid_consistency_minimal_pairs as R687  # noqa: E402

CORPUS = R687.CORPUS
LB_LEXICON = R687.LB_LEXICON
R687_MODULE = Path(R687.__file__).resolve()
R669_TSV = ROOT / "reports" / "r669" / "numbered_sign_masked_recovery.tsv"
OUT_DIR = ROOT / "reports" / "r689"
OUT_LB_LOO = OUT_DIR / "lb_leave_one_out.tsv"
OUT_LA_LOO = OUT_DIR / "la_plain_leave_one_out.tsv"
OUT_PRED = OUT_DIR / "unlabeled_sign_predictions.tsv"
OUT_JSON = OUT_DIR / "series_prediction.json"
OUT_RESULTS = ROOT / "analysis" / "r689_alternation_series_prediction_results.txt"

SEED = 68920260902
N_PERM_CHECK = 2000
N_PERM_PAIRING = 1000
T = 0.60
MIN_STRATUM_PAIRS = 20
BINS = (("0.6-0.7", 0.6, 0.7), ("0.7-0.8", 0.7, 0.8), ("0.8-0.9", 0.8, 0.9), ("0.9-1.0", 0.9, 1.0 + 1e-9))
BIN_MIN_N = 5
GATE_LB_ACC = 0.80
GATE_LA_ACC = 0.70
CONTROL_ACC = 0.80
CONTROL_MARGIN = 0.20
RATIO_FLOOR = 1e-6
CONS, VOW = 0, 1
KIND_NAME = {CONS: "series", VOW: "vowel"}
LB_CAND_RE = re.compile(r"([a-z]*)([aeiou])\d*")

_out_lines: list[str] = []


def w(line: str = "") -> None:
    _out_lines.append(line)
    print(line)


def fmt(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def cls_name(kind, label):
    """Series letter(s) or vowel class; the vowel-only series prints as VOWEL."""
    if kind == CONS and label == "":
        return "VOWEL"
    return label.upper()


def bin_of(p):
    for name, lo, hi in BINS:
        if lo <= p < hi:
            return name
    return ""


# ----------------------------------------------------------------------------
# pairs, calibration, posterior
# ----------------------------------------------------------------------------

def labelled_pairs(pairs, pool):
    return [(x, y, pos == L - 1) for _, _, L, pos, x, y in pairs if x in pool and y in pool]


def partners_of(sign, pairs, pool):
    """Labelled partners [(Y, final)], unlabelled partner signs, and the word pairs."""
    labelled, unlabelled, word_pairs = [], [], []
    for ta, tb, L, pos, x, y in pairs:
        if x != sign and y != sign:
            continue
        other = y if x == sign else x
        final = pos == L - 1
        word_pairs.append((ta, tb, other, final))
        if other in pool:
            labelled.append((other, final))
        else:
            unlabelled.append(other)
    return labelled, unlabelled, word_pairs


def calibrate(lpairs, pool):
    """R687's same-consonant / same-vowel enrichment on a labelled pair set with
    exact-expectation nulls (full label permutation; within-series permutation)."""
    n_total = len(pool)
    n_c = collections.Counter(c for c, _ in pool.values())
    vowels_by_series = collections.defaultdict(set)
    for c, v in pool.values():
        vowels_by_series[c].add(v)
    p_sc = sum(n * (n - 1) for n in n_c.values()) / (n_total * (n_total - 1))
    acc = {s: {"n": 0, "obs_sc": 0, "obs_sv": 0, "exp_sv": 0.0} for s in ("final", "nonfinal", "pooled")}
    for x, y, final in lpairs:
        (cx, vx), (cy, vy) = pool[x], pool[y]
        same_c, same_v = cx == cy, vx == vy
        if same_c:
            e_sv = 0.0  # distinct signs of one series carry distinct vowels
        else:
            vsx, vsy = vowels_by_series[cx], vowels_by_series[cy]
            e_sv = len(vsx & vsy) / (len(vsx) * len(vsy))
        for s in ("pooled", "final" if final else "nonfinal"):
            a = acc[s]
            a["n"] += 1
            a["obs_sc"] += same_c
            a["obs_sv"] += same_v
            a["exp_sv"] += e_sv
    for a in acc.values():
        a["exp_sc"] = a["n"] * p_sc
        a["r_sc"] = (a["obs_sc"] / a["exp_sc"]) if a["exp_sc"] else None
        a["r_sv"] = (a["obs_sv"] / a["exp_sv"]) if a["exp_sv"] else None
    return {
        "strata": acc,
        "p_sc": p_sc,
        "pool_size": n_total,
        "stratified_sc": acc["final"]["obs_sc"] >= MIN_STRATUM_PAIRS and acc["nonfinal"]["obs_sc"] >= MIN_STRATUM_PAIRS,
        "stratified_sv": acc["final"]["obs_sv"] >= MIN_STRATUM_PAIRS and acc["nonfinal"]["obs_sv"] >= MIN_STRATUM_PAIRS,
    }


def ratio(calib, kind, final):
    key = "r_sc" if kind == CONS else "r_sv"
    stratified = calib["stratified_sc"] if kind == CONS else calib["stratified_sv"]
    stratum = ("final" if final else "nonfinal") if stratified else "pooled"
    r = calib["strata"][stratum][key]
    return 1.0 if r is None else max(r, RATIO_FLOOR)


def posterior(partners, pool, calib, kind):
    """Ranked [(class, posterior)] under the pre-registered likelihood model."""
    n_total = len(pool)
    counts = collections.Counter(lab[kind] for lab in pool.values())
    logp = {c: math.log(n / n_total) for c, n in counts.items()}
    for y, final in partners:
        logp[pool[y][kind]] += math.log(ratio(calib, kind, final))
    m = max(logp.values())
    z = sum(math.exp(v - m) for v in logp.values())
    post = {cls_name(kind, c): math.exp(v - m) / z for c, v in logp.items()}
    return sorted(post.items(), key=lambda kv: (-kv[1], kv[0]))


def decide(partners, pool, ranked, kind):
    if len(partners) < 2:
        return "ABSTAIN_TOO_FEW_PARTNERS"
    if ranked[0][1] >= T:
        return "PREDICT"
    distinct = {pool[y][kind] for y, _ in partners}
    return "ABSTAIN_BELOW_THRESHOLD" if len(distinct) == 1 else "ABSTAIN_CONFLICTING_PARTNERS"


def mc_null_check(lpairs, pool, rng, n_perm):
    """Seeded Monte Carlo of R687's full label-permutation null (same-consonant count)."""
    keys = sorted(pool)
    idx = {k: i for i, k in enumerate(keys)}
    cons = [pool[k][0] for k in keys]
    weights = collections.Counter()
    for x, y, _ in lpairs:
        i, j = idx[x], idx[y]
        weights[(min(i, j), max(i, j))] += 1
    items = list(weights.items())
    perm = list(range(len(keys)))
    total = 0
    for _ in range(n_perm):
        rng.shuffle(perm)
        total += sum(wt for (i, j), wt in items if cons[perm[i]] == cons[perm[j]])
    return total / n_perm


# ----------------------------------------------------------------------------
# post-hoc diagnostic (added after the pre-registered run; see docstring addendum)
# ----------------------------------------------------------------------------

def in_stratum(stratum, final):
    return stratum == "pooled" or (stratum == "final") == final


def endpoint_stats(lpairs, pool, stratum):
    """Endpoint frequencies f_i within a stratum, series base rates b_c, and the exact
    same-series probability for two DISTINCT signs drawn from the endpoint distribution
    (the frequency-concentration null)."""
    f = collections.Counter()
    for x, y, final in lpairs:
        if in_stratum(stratum, final):
            f[x] += 1
            f[y] += 1
    total = sum(f.values())
    if not total:
        return {}, {}, None
    f = {k: v / total for k, v in f.items()}
    b = collections.defaultdict(float)
    f2_by_series = collections.defaultdict(float)
    for k, v in f.items():
        b[pool[k][0]] += v
        f2_by_series[pool[k][0]] += v * v
    sum_f2 = sum(v * v for v in f.values())
    p_freq = sum(b[c] ** 2 - f2_by_series[c] for c in b) / (1 - sum_f2)
    return f, dict(b), p_freq


def decompose_enrichment(lpairs, pool, calib, rng, n_perm):
    """ratio_R687 = (P_freq / p_sc) * (obs / P_freq); residual p from endpoint re-pairing."""
    out = {}
    for s in ("final", "nonfinal", "pooled"):
        a = calib["strata"][s]
        _, b, p_freq = endpoint_stats(lpairs, pool, s)
        obs_share = a["obs_sc"] / a["n"] if a["n"] else None
        ends = [(e, pool[e][0]) for x, y, final in lpairs if in_stratum(s, final) for e in (x, y)]
        ge = 0
        tot = 0.0
        for _ in range(n_perm):
            rng.shuffle(ends)
            left, right = ends[0::2], ends[1::2]
            distinct = sum(1 for (e1, _), (e2, _) in zip(left, right) if e1 != e2)
            same = sum(1 for (e1, s1), (e2, s2) in zip(left, right) if e1 != e2 and s1 == s2)
            share = same / distinct if distinct else 0.0
            tot += share
            ge += share >= obs_share
        out[s] = {
            "n": a["n"], "obs_sc": a["obs_sc"], "obs_share": obs_share,
            "p_sc_r687_null": calib["p_sc"], "p_freq_null": p_freq,
            "ratio_r687": a["r_sc"],
            "concentration_factor": (p_freq / calib["p_sc"]) if p_freq is not None else None,
            "residual_ratio": (obs_share / p_freq) if p_freq else None,
            "repairing_null_share_mc": tot / n_perm,
            "residual_p": (ge + 1) / (n_perm + 1),
            "base_rates": {cls_name(CONS, c): v for c, v in sorted(b.items())},
        }
    return out


def posterior_exact(partners, pool, ep, r_by, stratified):
    """Exact likelihood: P(Y in c | X in c) = r_s b_c; P(Y in c' | X in c) = b_c' (1 - r_s b_c) / (1 - b_c).
    Hypotheses are the series that occur as partner endpoints in the calibration set."""
    counts = collections.Counter(c for c, _ in pool.values())
    n_total = len(pool)
    hyps = [c for c in counts if ep["pooled"][1].get(c, 0.0) > 0]
    logp = {c: math.log(counts[c] / n_total) for c in hyps}
    for y, final in partners:
        s = ("final" if final else "nonfinal") if stratified else "pooled"
        b, r = ep[s][1], r_by[s]
        cy = pool[y][0]
        for c in hyps:
            bc = b.get(c, 0.0)
            p_same = min(r * bc, 0.999)
            if cy == c:
                logp[c] += math.log(p_same) if p_same > 0 else -1e9
            else:
                logp[c] += math.log(max(b.get(cy, 0.0), 1e-12) * (1 - p_same) / (1 - bc))
    m = max(logp.values())
    z = sum(math.exp(v - m) for v in logp.values())
    post = {cls_name(CONS, c): math.exp(v - m) / z for c, v in logp.items()}
    return sorted(post.items(), key=lambda kv: (-kv[1], kv[0]))


def loo_exact(pairs, values):
    rows = []
    for s in sorted(values):
        pool = {k: v for k, v in values.items() if k != s}
        lp = labelled_pairs(pairs, pool)
        calib = calibrate(lp, pool)
        ep = {st: endpoint_stats(lp, pool, st) for st in ("final", "nonfinal", "pooled")}
        r_by = {}
        for st in ep:
            a = calib["strata"][st]
            r_by[st] = (a["obs_sc"] / a["n"] / ep[st][2]) if a["n"] and ep[st][2] else 1.0
        partners, _, _ = partners_of(s, pairs, pool)
        ranked = posterior_exact(partners, pool, ep, r_by, calib["stratified_sc"])
        dec = decide(partners, pool, ranked, CONS)
        top, p = ranked[0]
        truth = cls_name(CONS, values[s][0])
        rows.append({"sign": s, "true_series": truth, "top_series": top, "posterior": p, "decision": dec,
                     "correct": int(top == truth) if dec == "PREDICT" else None, "bin": bin_of(p) if dec == "PREDICT" else ""})
    predicted = [r for r in rows if r["decision"] == "PREDICT"]
    correct = sum(r["correct"] for r in predicted)
    bins = {name: {"n": 0, "correct": 0} for name, _, _ in BINS}
    for r in predicted:
        bins[r["bin"]]["n"] += 1
        bins[r["bin"]]["correct"] += r["correct"]
    return {"signs": len(rows), "predicted": len(predicted), "correct": correct, "abstained": len(rows) - len(predicted),
            "accuracy_non_abstained": (correct / len(predicted)) if predicted else None, "bins": bins,
            "wrong": [f"{r['sign']}({r['true_series']}->{r['top_series']} {r['posterior']:.2f})" for r in predicted if not r["correct"]],
            "right": [f"{r['sign']}({r['true_series']} {r['posterior']:.2f})" for r in predicted if r["correct"]]}


# ----------------------------------------------------------------------------
# leave-one-sign-out
# ----------------------------------------------------------------------------

def leave_one_out(pairs, values):
    full_series = collections.Counter(c for c, _ in values.values())
    rows = []
    for s in sorted(values):
        pool = {k: v for k, v in values.items() if k != s}
        calib = calibrate(labelled_pairs(pairs, pool), pool)
        partners, _, _ = partners_of(s, pairs, pool)
        row = {
            "sign": s,
            "true_series": cls_name(CONS, values[s][0]),
            "true_vowel": cls_name(VOW, values[s][1]),
            "singleton_series": int(full_series[values[s][0]] == 1),
            "n_partners": len(partners),
            "n_final": sum(1 for _, f in partners if f),
            "n_nonfinal": sum(1 for _, f in partners if not f),
            "stratified_sc": int(calib["stratified_sc"]),
            "r_sc_final": calib["strata"]["final"]["r_sc"],
            "r_sc_nonfinal": calib["strata"]["nonfinal"]["r_sc"],
            "r_sc_pooled": calib["strata"]["pooled"]["r_sc"],
            "r_sv_pooled": calib["strata"]["pooled"]["r_sv"],
        }
        for kind in (CONS, VOW):
            key = KIND_NAME[kind]
            ranked = posterior(partners, pool, calib, kind)
            dec = decide(partners, pool, ranked, kind)
            top, p = ranked[0]
            second, p2 = ranked[1] if len(ranked) > 1 else ("", 0.0)
            row[f"top_{key}"] = top
            row[f"{key}_posterior"] = p
            row[f"second_{key}"] = second
            row[f"second_{key}_posterior"] = p2
            row[f"{key}_decision"] = dec
            row[f"{key}_bin"] = bin_of(p) if dec == "PREDICT" else ""
            row[f"{key}_correct"] = int(top == row[f"true_{key}"]) if dec == "PREDICT" else None
        rows.append(row)
    return rows


def loo_metrics(rows, values, kind):
    key = KIND_NAME[kind]
    n = len(rows)
    predicted = [r for r in rows if r[f"{key}_decision"] == "PREDICT"]
    correct = sum(r[f"{key}_correct"] for r in predicted)
    counts = collections.Counter(cls_name(kind, v[kind]) for v in values.values())
    majority = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    bins = {name: {"n": 0, "correct": 0} for name, _, _ in BINS}
    for r in predicted:
        bins[r[f"{key}_bin"]]["n"] += 1
        bins[r[f"{key}_bin"]]["correct"] += r[f"{key}_correct"]
    for b in bins.values():
        b["accuracy"] = (b["correct"] / b["n"]) if b["n"] else None
    return {
        "signs": n,
        "predicted": len(predicted),
        "correct": correct,
        "abstained": n - len(predicted),
        "abstention_rate": (n - len(predicted)) / n,
        "top1_overall": correct / n,
        "accuracy_non_abstained": (correct / len(predicted)) if predicted else None,
        "majority_class": majority,
        "majority_accuracy_all": counts[majority] / n,
        "majority_accuracy_non_abstained": (sum(1 for r in predicted if r[f"true_{key}"] == majority) / len(predicted))
        if predicted else None,
        "random_uniform_accuracy": 1 / len(counts),
        "random_prior_weighted_accuracy": sum((c / n) ** 2 for c in counts.values()),
        "singleton_series_signs": sum(r["singleton_series"] for r in rows) if kind == CONS else None,
        "bins": bins,
        "abstain_reasons": dict(collections.Counter(r[f"{key}_decision"] for r in rows if r[f"{key}_decision"] != "PREDICT")),
    }


def report_loo(title, rows, values):
    m = loo_metrics(rows, values, CONS)
    mv = loo_metrics(rows, values, VOW)
    w(title)
    w(f"  signs={m['signs']}; predicted={m['predicted']}; abstained={m['abstained']} (rate {m['abstention_rate']:.3f}); "
      f"top-1 overall={m['top1_overall']:.3f}; accuracy among non-abstained={fmt(m['accuracy_non_abstained'])}")
    w("  abstention reasons: " + (", ".join(f"{k}={v}" for k, v in sorted(m["abstain_reasons"].items())) or "none"))
    w(f"  baselines: majority series {m['majority_class']} all={m['majority_accuracy_all']:.3f} "
      f"non-abstained={fmt(m['majority_accuracy_non_abstained'])}; random uniform={m['random_uniform_accuracy']:.3f}; "
      f"random prior-weighted={m['random_prior_weighted_accuracy']:.3f}")
    w("  calibration by posterior bin: " + "; ".join(
        f"{b} n={v['n']} acc={fmt(v['accuracy'])}" for b, v in m["bins"].items()))
    w(f"  singleton-series signs (unrecoverable by construction, counted as errors): {m['singleton_series_signs']}")
    errs = [r for r in rows if r["series_decision"] == "PREDICT" and not r["series_correct"]]
    w("  wrong series predictions: " + (", ".join(
        f"{r['sign']}({r['true_series']}->{r['top_series']} {r['series_posterior']:.2f})" for r in errs) or "none"))
    w(f"  vowel class (secondary): predicted={mv['predicted']}; abstained={mv['abstained']}; "
      f"accuracy among non-abstained={fmt(mv['accuracy_non_abstained'])}; top-1 overall={mv['top1_overall']:.3f}; "
      f"majority {mv['majority_class']} non-abstained={fmt(mv['majority_accuracy_non_abstained'])}")
    w("  vowel calibration by bin: " + "; ".join(
        f"{b} n={v['n']} acc={fmt(v['accuracy'])}" for b, v in mv["bins"].items()))
    return m, mv


def write_loo(path, rows):
    cols = ["sign", "true_series", "true_vowel", "singleton_series", "n_partners", "n_final", "n_nonfinal",
            "stratified_sc", "r_sc_final", "r_sc_nonfinal", "r_sc_pooled", "r_sv_pooled",
            "top_series", "series_posterior", "second_series", "second_series_posterior", "series_decision",
            "series_bin", "series_correct",
            "top_vowel", "vowel_posterior", "second_vowel", "second_vowel_posterior", "vowel_decision",
            "vowel_bin", "vowel_correct"]
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            cells = []
            for c in cols:
                v = r[c]
                if v is None:
                    cells.append("")
                elif isinstance(v, float):
                    cells.append(f"{v:.6f}")
                else:
                    cells.append(str(v))
            fh.write("\t".join(cells) + "\n")


# ----------------------------------------------------------------------------
# R669 cross-check
# ----------------------------------------------------------------------------

def load_r669():
    out = {}
    with R669_TSV.open(encoding="utf-8") as fh:
        header = next(fh).rstrip("\n").split("\t")
        col = {h: i for i, h in enumerate(header)}
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < len(header):
                parts += [""] * (len(header) - len(parts))
            cand = parts[col["top_candidate"]]
            m = LB_CAND_RE.fullmatch(cand) if cand else None
            out[parts[col["sign"]]] = {
                "top_candidate": cand,
                "series": cls_name(CONS, m.group(1)) if m else "",
                "decision": parts[col["decision"]],
            }
    return out


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def calib_rows(tag, calib):
    for s in ("final", "nonfinal", "pooled"):
        a = calib["strata"][s]
        w(f"  {tag:<3} {s:<9} n={a['n']:>5}  same-cons obs={a['obs_sc']:>5} exp={a['exp_sc']:8.2f} r={fmt(a['r_sc'])}"
          f"  | same-vowel obs={a['obs_sv']:>5} exp(within-series)={a['exp_sv']:8.2f} r={fmt(a['r_sv'])}")
    w(f"  {tag:<3} stratified ratios in use: consonant={'yes' if calib['stratified_sc'] else 'no (pooled)'}; "
      f"vowel={'yes' if calib['stratified_sv'] else 'no (pooled)'}  (rule: both strata >= {MIN_STRATUM_PAIRS} same-class pairs)")


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R689 -- CONSONANT-SERIES HYPOTHESES FOR UNVALUED SIGNS FROM ALTERNATION PARTNERS")
    w("=" * 78)
    w()
    w("CLAIM CEILING: a series hypothesis is a consonant CLASS, never a phonetic value;")
    w("nothing is promoted. Series and vowel-class leans are separate outputs and must")
    w("not be combined into a syllable. No reading, baseline, or affiliation claim.")
    w(f"Seed={SEED} (permutation cross-check only); T={T:.2f}; bin gate LB>={GATE_LB_ACC:.2f} & LA>={GATE_LA_ACC:.2f}")
    w(f"with >={BIN_MIN_N} predictions per corpus per bin; control: LB non-abstained accuracy >={CONTROL_ACC:.2f}")
    w(f"and margin over the majority-series baseline >={CONTROL_MARGIN:.2f}. Stdlib only; deterministic.")
    w()

    n_records, la_counts, _ = R687.load_la()
    la_pairs = R687.minimal_pairs(la_counts)
    la_signs = sorted({s for t in la_counts for s in t.split("-")})
    la_values = R687.plain_values(la_signs, R687.LA_PLAIN_RE)
    la_unlabelled = [s for s in la_signs if s not in la_values]
    lb_counts = R687.load_lb()
    lb_pairs = R687.minimal_pairs(lb_counts)
    lb_signs = sorted({s for t in lb_counts for s in t.split("-")})
    lb_values = R687.plain_values(lb_signs, R687.LB_PLAIN_RE)
    lb_unlabelled = [s for s in lb_signs if s not in lb_values]

    la_lp = labelled_pairs(la_pairs, la_values)
    lb_lp = labelled_pairs(lb_pairs, lb_values)
    la_series = collections.Counter(c for c, _ in la_values.values())
    lb_series = collections.Counter(c for c, _ in lb_values.values())
    la_quirks = sorted(s for s, (c, _) in la_values.items() if len(c) > 1 or c in {"A", "E", "I", "O", "U"})
    lb_quirks = sorted(s for s, (c, _) in lb_values.items() if len(c) > 1 or c in {"a", "e", "i", "o", "u"})
    in_pairs = sorted({s for _, _, _, _, x, y in la_pairs for s in (x, y) if s not in la_values})

    w("CENSUS (R687 loaders; plain-sign set exactly as in R687)")
    w(f"  Linear A: records={n_records}; word types={len(la_counts)}; signs={len(la_signs)}; plain={len(la_values)} "
      f"in {len(la_series)} series; unlabelled={len(la_unlabelled)} (in minimal pairs: {len(in_pairs)}); "
      f"minimal pairs={len(la_pairs)}; labelled pairs={len(la_lp)}")
    w("  Linear A regex-quirk plain signs kept as in R687 (singleton series): "
      + ", ".join(f"{s}->{cls_name(CONS, la_values[s][0])}" for s in la_quirks))
    w(f"  Linear B: word types={len(lb_counts)}; signs={len(lb_signs)}; plain={len(lb_values)} in {len(lb_series)} series; "
      f"unlabelled={len(lb_unlabelled)} ({', '.join(lb_unlabelled)}); minimal pairs={len(lb_pairs)}; labelled pairs={len(lb_lp)}")
    w("  Linear B regex-quirk plain signs kept as in R687: "
      + ", ".join(f"{s}->{cls_name(CONS, lb_values[s][0])}" for s in lb_quirks))
    w()

    la_calib = calibrate(la_lp, la_values)
    lb_calib = calibrate(lb_lp, lb_values)
    w("ENRICHMENT RATIOS (R687 method; exact-expectation nulls; full labelled sets)")
    calib_rows("LA", la_calib)
    calib_rows("LB", lb_calib)
    rng = random.Random(SEED)
    la_mc = mc_null_check(la_lp, la_values, rng, N_PERM_CHECK)
    lb_mc = mc_null_check(lb_lp, lb_values, rng, N_PERM_CHECK)
    w(f"  permutation cross-check ({N_PERM_CHECK} seeded permutations, pooled same-consonant null mean): "
      f"LA analytic={la_calib['strata']['pooled']['exp_sc']:.2f} MC={la_mc:.2f}; "
      f"LB analytic={lb_calib['strata']['pooled']['exp_sc']:.2f} MC={lb_mc:.2f}")
    w()

    lb_rows = leave_one_out(lb_pairs, lb_values)
    la_rows = leave_one_out(la_pairs, la_values)
    lb_m, lb_mv = report_loo("LEAVE-ONE-SIGN-OUT: LINEAR B (positive control, values known)", lb_rows, lb_values)
    w()
    la_m, la_mv = report_loo("LEAVE-ONE-SIGN-OUT: LINEAR A plain signs (second calibration)", la_rows, la_values)
    w()

    # LB digit-suffixed signs: unlabelled under the regex, conventional class known (descriptive)
    lb_digit = []
    for s in lb_unlabelled:
        partners, _, _ = partners_of(s, lb_pairs, lb_values)
        ranked = posterior(partners, lb_values, lb_calib, CONS)
        dec = decide(partners, lb_values, ranked, CONS)
        lb_digit.append({"sign": s, "n_partners": len(partners), "top_series": ranked[0][0],
                         "posterior": ranked[0][1], "decision": dec, "conventional_class": "VOWEL"})
    w("LINEAR B DIGIT-SUFFIXED SIGNS (unlabelled under the R687 regex; conventional class VOWEL; descriptive)")
    for d in lb_digit:
        w(f"  {d['sign']:<4} partners={d['n_partners']:>4} top={d['top_series']:<6} posterior={d['posterior']:.3f} {d['decision']}")
    w()

    # gates
    acc = lb_m["accuracy_non_abstained"]
    maj = lb_m["majority_accuracy_non_abstained"]
    control_pass = acc is not None and acc >= CONTROL_ACC and (acc - maj) >= CONTROL_MARGIN
    gate = {}
    w(f"BIN GATE (LB acc >= {GATE_LB_ACC:.2f} & LA acc >= {GATE_LA_ACC:.2f}, each bin with >= {BIN_MIN_N} predictions)")
    for kind, m1, m2 in ((CONS, lb_m, la_m), (VOW, lb_mv, la_mv)):
        gate[KIND_NAME[kind]] = {}
        for name, _, _ in BINS:
            b1, b2 = m1["bins"][name], m2["bins"][name]
            ok = (b1["n"] >= BIN_MIN_N and b1["accuracy"] >= GATE_LB_ACC and b2["n"] >= BIN_MIN_N and b2["accuracy"] >= GATE_LA_ACC)
            gate[KIND_NAME[kind]][name] = ok
            w(f"  {KIND_NAME[kind]:<6} {name}: LB n={b1['n']:>3} acc={fmt(b1['accuracy'])} | LA n={b2['n']:>3} acc={fmt(b2['accuracy'])} -> {'OPEN' if ok else 'CLOSED'}")
    w(f"CONTROL: LB non-abstained accuracy={fmt(acc)} (>= {CONTROL_ACC:.2f}) and margin over majority baseline "
      f"{fmt(None if acc is None else acc - maj)} (>= {CONTROL_MARGIN:.2f}) -> {'PASS' if control_pass else 'FAIL'}")
    w()

    # application
    r669 = load_r669()
    pred_rows = []
    for s in la_unlabelled:
        partners, unl, word_pairs = partners_of(s, la_pairs, la_values)
        row = {"sign": s, "n_pairs": len(word_pairs), "n_labelled_partners": len(partners),
               "n_unlabelled_partners": len(unl),
               "partner_word_pairs": "; ".join(f"{ta}/{tb}" for ta, tb, _, _ in sorted(word_pairs)),
               "partner_signs": " ".join(f"{y}{'#' if f else ''}" for y, f in sorted(partners))}
        for kind in (CONS, VOW):
            key = KIND_NAME[kind]
            ranked = posterior(partners, la_values, la_calib, kind)
            dec = decide(partners, la_values, ranked, kind)
            top, p = ranked[0]
            row[f"partner_{key}_counts"] = " ".join(
                f"{c}:{k}" for c, k in sorted(collections.Counter(cls_name(kind, la_values[y][kind]) for y, _ in partners).items(),
                                               key=lambda kv: (-kv[1], kv[0])))
            row[f"{key}_posterior_by_class"] = " ".join(f"{c}:{v:.3f}" for c, v in ranked[:6])
            row[f"top_{key}"] = top
            row[f"{key}_posterior"] = p
            row[f"{key}_bin"] = bin_of(p) if p >= T else ""
            if kind == CONS:
                if dec == "PREDICT":
                    row["decision"] = ("PROVISIONAL_SERIES_HYPOTHESIS" if control_pass and gate["series"][bin_of(p)]
                                       else "SERIES_LEAN_UNCALIBRATED")
                else:
                    row["decision"] = dec
            else:
                if dec == "PREDICT":
                    row["vowel_decision"] = ("VOWEL_CLASS_LEAN" if control_pass and gate["vowel"][bin_of(p)]
                                             else "VOWEL_LEAN_UNCALIBRATED")
                else:
                    row["vowel_decision"] = "VOWEL_" + dec
        r = r669.get(s)
        row["r669_top_candidate"] = r["top_candidate"] if r else ""
        row["r669_series"] = r["series"] if r else ""
        row["r669_decision"] = r["decision"] if r else ""
        row["r669_agrees"] = ("" if not (r and r["series"]) or not partners
                              else int(r["series"] == row["top_series"]))
        pred_rows.append(row)

    w(f"APPLICATION: LINEAR A UNLABELLED SIGNS ({len(la_unlabelled)}; # marks a word-final partner)")
    w(f"  {'sign':<6} {'pairs':>5} {'lab':>3} {'unl':>3}  {'partner series counts':<34} {'top':<6} {'post':>5}  {'decision':<30} {'R669':<5} agree")
    for row in pred_rows:
        w(f"  {row['sign']:<6} {row['n_pairs']:>5} {row['n_labelled_partners']:>3} {row['n_unlabelled_partners']:>3}  "
          f"{row['partner_series_counts'][:34]:<34} {row['top_series'] if row['n_labelled_partners'] else '-':<6} "
          f"{row['series_posterior'] if row['n_labelled_partners'] else 0:>5.2f}  {row['decision']:<30} "
          f"{row['r669_series'] or '-':<5} {row['r669_agrees'] if row['r669_agrees'] != '' else '-'}")
    dec_counts = collections.Counter(r["decision"] for r in pred_rows)
    w("  decisions: " + ", ".join(f"{k}={v}" for k, v in sorted(dec_counts.items())))
    w("  partner detail for signs with >= 2 labelled partners:")
    for row in pred_rows:
        if row["n_labelled_partners"] >= 2:
            w(f"    {row['sign']:<6} {row['partner_signs']}  ->  {row['series_posterior_by_class']}")
    w()
    w("VOWEL CLASS (secondary; separate lean, not to be combined with the series column)")
    vdec = collections.Counter(r["vowel_decision"] for r in pred_rows)
    w("  decisions: " + ", ".join(f"{k}={v}" for k, v in sorted(vdec.items())))
    for row in pred_rows:
        if row["n_labelled_partners"] >= 2:
            w(f"    {row['sign']:<6} {row['partner_vowel_counts']:<24} top={row['top_vowel']:<2} posterior={row['vowel_posterior']:.3f} {row['vowel_decision']}")
    w()

    w("R669 CROSS-CHECK (descriptive: consonant class of R669's diagnostic winner vs R689 top series)")
    cross = [r for r in pred_rows if r["r669_series"] and r["n_labelled_partners"] >= 1]
    for row in cross:
        w(f"  {row['sign']:<6} R669 winner={row['r669_top_candidate']:<3} class={row['r669_series']:<6} "
          f"R689 top={row['top_series']:<6} ({row['decision']}) agree={row['r669_agrees']}")
    n_agree = sum(1 for r in cross if r["r669_agrees"] == 1)
    n_agree_hyp = sum(1 for r in cross if r["r669_agrees"] == 1 and r["decision"] == "PROVISIONAL_SERIES_HYPOTHESIS")
    n_hyp_cross = sum(1 for r in cross if r["decision"] == "PROVISIONAL_SERIES_HYPOTHESIS")
    w(f"  signs in both with >= 1 partner: {len(cross)}; class agreement={n_agree}; "
      f"among PROVISIONAL hypotheses: {n_agree_hyp}/{n_hyp_cross}. Agreement is descriptive only; R669 abstained on all.")
    w()

    w("POST-HOC DIAGNOSTIC (added after the pre-registered run; disclosed; no LA decision and not the verdict depends on it)")
    w("  Decomposition: ratio_R687 = (P_freq / p_sc) x (obs / P_freq). p_sc = R687 label-permutation null (sign shares);")
    w("  P_freq = same-series probability for two distinct signs drawn from the partner-endpoint frequency distribution")
    w("  (frequent signs clustering in few series = 'concentration'); obs / P_freq = residual pair-level same-series")
    w(f"  preference, with p from a seeded endpoint re-pairing null ({N_PERM_PAIRING} permutations).")
    decomp = {}
    for tag, lp, pool, calib, seed in (("LA", la_lp, la_values, la_calib, SEED + 1), ("LB", lb_lp, lb_values, lb_calib, SEED + 2)):
        decomp[tag.lower()] = decompose_enrichment(lp, pool, calib, random.Random(seed), N_PERM_PAIRING)
        for s, d in decomp[tag.lower()].items():
            w(f"  {tag} {s:<9} n={d['n']:>5} obs share={fmt(d['obs_share'])}  p_sc={d['p_sc_r687_null']:.4f}  P_freq={fmt(d['p_freq_null'], 4)}"
              f"  ratio_R687={fmt(d['ratio_r687'], 2)} = concentration {fmt(d['concentration_factor'], 2)} x residual {fmt(d['residual_ratio'], 2)}"
              f"  (re-pairing null share={d['repairing_null_share_mc']:.4f}, residual p={d['residual_p']:.4f})")
        w(f"  {tag} endpoint base rates (pooled): " + " ".join(
            f"{c}:{v:.3f}" for c, v in sorted(decomp[tag.lower()]["pooled"]["base_rates"].items(), key=lambda kv: (-kv[1], kv[0]))))
    exact = {"lb": loo_exact(lb_pairs, lb_values), "la": loo_exact(la_pairs, la_values)}
    for tag in ("lb", "la"):
        e = exact[tag]
        w(f"  exact-likelihood leave-one-out ({tag.upper()}, control only): signs={e['signs']} predicted={e['predicted']} "
          f"correct={e['correct']} abstained={e['abstained']} accuracy among non-abstained={fmt(e['accuracy_non_abstained'])}; "
          + "; ".join(f"{b} n={v['n']} acc={fmt(v['correct'] / v['n'] if v['n'] else None)}" for b, v in e["bins"].items()))
        w(f"    right: {', '.join(e['right']) or 'none'}; wrong: {', '.join(e['wrong']) or 'none'}")
    w("  Reading (descriptive): the pre-registered form omits the normalisation term and is therefore driven by partner")
    w("  base rates; the exact form is not, but the residual pair-level preference is too weak for per-sign inference.")
    w("  Consequence for R687: its label-permutation enrichment is mostly series-level frequency concentration; the")
    w("  pair-level residual is the quantity a successor round should pre-register and test. Not applied to Linear A here.")
    w()

    n_hyp = dec_counts.get("PROVISIONAL_SERIES_HYPOTHESIS", 0)
    if not control_pass:
        verdict = "POSITIVE_CONTROL_FAIL"
    elif n_hyp:
        verdict = f"POSITIVE_CONTROL_PASS_WITH_{n_hyp}_HYPOTHESES"
    else:
        verdict = "POSITIVE_CONTROL_PASS_ALL_ABSTAIN"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  Rule: control passes iff LB non-abstained accuracy >= {CONTROL_ACC:.2f} and beats the majority-series baseline")
    w(f"        on the same signs by >= {CONTROL_MARGIN:.2f}; PASS_WITH_N if N >= 1 PROVISIONAL_SERIES_HYPOTHESIS rows")
    w(f"        (posterior >= {T:.2f} in a bin with LB acc >= {GATE_LB_ACC:.2f} and LA acc >= {GATE_LA_ACC:.2f}, n >= {BIN_MIN_N} each);")
    w("        PASS_ALL_ABSTAIN otherwise.")
    w(f"  Provisional series hypotheses={n_hyp}; uncalibrated series leans={dec_counts.get('SERIES_LEAN_UNCALIBRATED', 0)}; "
      f"abstentions={sum(v for k, v in dec_counts.items() if k.startswith('ABSTAIN'))}.")
    w("  A series hypothesis is a consonant class; no phonetic value is assigned to any sign; nothing is promoted.")
    w()
    hashes = {"corpus": R687.sha256(CORPUS), "lb_lexicon": R687.sha256(LB_LEXICON),
              "r687_module": R687.sha256(R687_MODULE), "r669_tsv": R687.sha256(R669_TSV)}
    w("INPUT HASHES")
    w(f"  corpus: {hashes['corpus']}  {CORPUS.relative_to(ROOT).as_posix()}")
    w(f"  lb_lexicon: {hashes['lb_lexicon']}  {LB_LEXICON.relative_to(ROOT).as_posix()}")
    w(f"  r687_module: {hashes['r687_module']}  {R687_MODULE.relative_to(ROOT).as_posix()}")
    w(f"  r669_tsv: {hashes['r669_tsv']}  {R669_TSV.relative_to(ROOT).as_posix()}")
    w()
    w("Outputs:")
    for p in (OUT_LB_LOO, OUT_LA_LOO, OUT_PRED, OUT_JSON):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    write_loo(OUT_LB_LOO, lb_rows)
    write_loo(OUT_LA_LOO, la_rows)
    pred_cols = ["sign", "n_pairs", "n_labelled_partners", "n_unlabelled_partners", "partner_signs",
                 "partner_series_counts", "series_posterior_by_class", "top_series", "series_posterior", "series_bin",
                 "decision", "partner_vowel_counts", "vowel_posterior_by_class", "top_vowel", "vowel_posterior",
                 "vowel_bin", "vowel_decision", "r669_top_candidate", "r669_series", "r669_decision", "r669_agrees",
                 "partner_word_pairs"]
    with OUT_PRED.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(pred_cols) + "\n")
        for row in pred_rows:
            fh.write("\t".join(f"{row[c]:.6f}" if isinstance(row[c], float) else str(row[c]) for c in pred_cols) + "\n")

    result = {
        "round": "r689",
        "seed": SEED,
        "permutation_check": {"n_perm": N_PERM_CHECK, "la_mc_null_sc": la_mc, "lb_mc_null_sc": lb_mc},
        "parameters": {"T": T, "min_stratum_pairs": MIN_STRATUM_PAIRS, "bin_min_n": BIN_MIN_N, "gate_lb_acc": GATE_LB_ACC,
                       "gate_la_acc": GATE_LA_ACC, "control_acc": CONTROL_ACC, "control_margin": CONTROL_MARGIN},
        "census": {"la_records": n_records, "la_word_types": len(la_counts), "la_signs": len(la_signs),
                   "la_plain_signs": len(la_values), "la_series": len(la_series), "la_unlabelled_signs": len(la_unlabelled),
                   "la_unlabelled_in_pairs": len(in_pairs), "la_minimal_pairs": len(la_pairs), "la_labelled_pairs": len(la_lp),
                   "la_quirk_plain_signs": la_quirks,
                   "lb_word_types": len(lb_counts), "lb_signs": len(lb_signs), "lb_plain_signs": len(lb_values),
                   "lb_series": len(lb_series), "lb_unlabelled_signs": lb_unlabelled, "lb_minimal_pairs": len(lb_pairs),
                   "lb_labelled_pairs": len(lb_lp), "lb_quirk_plain_signs": lb_quirks},
        "calibration_full": {"la": la_calib, "lb": lb_calib},
        "lb_leave_one_out": {"series": lb_m, "vowel": lb_mv},
        "la_leave_one_out": {"series": la_m, "vowel": la_mv},
        "lb_digit_suffixed_signs": lb_digit,
        "bin_gate": gate,
        "control_pass": control_pass,
        "unlabelled_decisions": dict(dec_counts),
        "unlabelled_vowel_decisions": dict(vdec),
        "provisional_series_hypotheses": [
            {"sign": r["sign"], "top_series": r["top_series"], "posterior": r["series_posterior"]}
            for r in pred_rows if r["decision"] == "PROVISIONAL_SERIES_HYPOTHESIS"],
        "r669_crosscheck": {"signs_compared": len(cross), "class_agreement": n_agree,
                            "agreement_among_hypotheses": [n_agree_hyp, n_hyp_cross]},
        "post_hoc_diagnostic": {"pre_registered": False, "n_perm_pairing": N_PERM_PAIRING,
                                "enrichment_decomposition": decomp, "exact_likelihood_loo": exact,
                                "applied_to_linear_a_unlabelled": False},
        "verdict": verdict,
        "input_hashes": hashes,
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out_lines) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
