"""
R691 -- ALTERNATION-PARTNER SERIES INFERENCE, CORRECTED LIKELIHOOD (SUPERSEDES R689)
=====================================================================================

Why a second round. R689 pre-registered a partner-based series predictor for
unvalued signs and FAILED its Linear B positive control (non-abstained accuracy
0.146 vs a 0.104 majority baseline). A failed positive control is what the
control is for: the instrument is developed here against Linear B (values
known) and only the final model is applied to Linear A. Every iteration is
disclosed; R689 stays on record as the failed first attempt.

Model iterations on the Linear B control (all recorded in this header):
  v1 (R689)  posterior ~ prior x r^(same-series partners): no normalisation, so
             the most frequent partner series wins by default. LB 0.146.
  v2 (R691a) LLR against the ENDPOINT-weighted series expectation: that
             expectation absorbs the enrichment itself (LA ratio 1.85 -> 1.02),
             leaving no signal. LB abstained on 89% of signs.
  v2' (R691b) LLR against the SIGN-level permutation null (R687's null; ratios
             1.84 / 1.70 reproduced exactly) with uniform partner draws: LB
             0.373 non-abstained, errors flowing to the largest series, because
             partners are drawn from the endpoint frequency distribution, not
             uniformly from the sign inventory.
  v3 (this file)  TILT model. Partners of a sign in series c are drawn from the
             endpoint frequency distribution f(Y) tilted by a factor rho toward
             series c:  P(Y | c) = f(Y) * (rho if series(Y)=c else 1) / Z_c,
             Z_c = 1 + (rho-1) F_c, F_c the endpoint share of series c. rho is
             FITTED by bisection so that the model reproduces the observed
             same-series pair count (not R687's ratio, which is measured
             against a different null). Then
                 LLR(c) = n_c ln(rho) - n ln(1 + (rho-1) F_c),
             posterior ~ prior(c) exp(LLR(c)), prior = sign share of series c.
             Under the null E[LLR] <= 0 (Jensen); under H_c E[LLR] > 0.
             Two partner-counting variants are evaluated on LB -- WITH
             multiplicity (each word pair counts) and DISTINCT (each partner
             sign once); the variant with the higher LB non-abstained accuracy
             is selected automatically (rule fixed before running) and is the
             only one applied to Linear A.

Decisions. PREDICT iff n >= N_MIN (5), LLR(top) > 0 and posterior >= T (0.60);
else ABSTAIN with reason. Vowel class analogously with its own fitted tilt
(secondary; never combined with the series into a syllable).

Pre-registration for the application (fixed before this run):
  Control  LB leave-one-sign-out over all plain signs (tilt, F and prior refit
           without the held-out sign): PASS iff accuracy among non-abstained
           predictions >= 0.80 AND exceeds the majority-series baseline on the
           same signs by >= 0.20 AND abstention rate <= 0.50.
  Second   LA plain-sign leave-one-out (reported; expected weak at ~24 partners
           per sign against LB's ~379).
  Apply    LA unlabelled signs (numbered / subscript forms) present in R687's
           word-type set. PROVISIONAL_SERIES_LEAN only if the LB control passed
           AND the sign's posterior bin has LB accuracy >= 0.80 with >= 5 LB
           predictions; else SERIES_LEAN_UNCALIBRATED or ABSTAIN.
  Data gap For each abstaining unlabelled sign, the additional partners at the
           observed same-series share needed to reach T.
Verdict (mechanical): CONTROL_PASS_WITH_N_LEANS / CONTROL_PASS_ALL_ABSTAIN /
  CONTROL_FAIL; R669 diagnostic-winner series agreement reported descriptively.

Claim ceiling. A series lean is a consonant CLASS hypothesis, never a phonetic
value; nothing is promoted; no reading, baseline, or affiliation claim.
Standard library only; deterministic (analytic; no sampling).
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("r687", ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py")
r687 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r687)

OUT_DIR = ROOT / "reports" / "r691"
OUT_JSON = OUT_DIR / "series_likelihood.json"
OUT_LB = OUT_DIR / "lb_leave_one_out.tsv"
OUT_LA = OUT_DIR / "la_plain_leave_one_out.tsv"
OUT_UNL = OUT_DIR / "unlabelled_sign_leans.tsv"
OUT_RESULTS = ROOT / "analysis" / "r691_alternation_series_likelihood_results.txt"
R669_TSV = ROOT / "reports" / "r669" / "numbered_sign_masked_recovery.tsv"

N_MIN = 5
T = 0.60
BINS = [(0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01)]

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


# ----------------------------------------------------------------------------
# structure
# ----------------------------------------------------------------------------

def partner_table(pairs):
    """sign -> Counter(partner sign) over all minimal pairs (both directions)."""
    partners = collections.defaultdict(collections.Counter)
    for _, _, _, _, x, y in pairs:
        partners[x][y] += 1
        partners[y][x] += 1
    return partners


def series_of(values):
    return {s: (v[0] if v[0] else "VOWEL") for s, v in values.items()}


def vowel_of(values):
    return {s: v[1].upper() for s, v in values.items()}


def tilt_fit(pairs, values, label_fn, exclude=None):
    """Fit the tilt rho so that the model reproduces the observed same-class pair
    count. Returns (rho, F, prior, n, same, expected_null) where F is the endpoint
    class share and prior the sign class share (both excluding `exclude`)."""
    lab = label_fn(values)
    comp = collections.Counter(lab[s] for s in values if s != exclude)
    S = sum(comp.values())
    prior = {c: k / S for c, k in comp.items()}
    endpoint = collections.Counter()
    n = same = 0
    for _, _, _, _, x, y in pairs:
        if x == exclude or y == exclude or x not in values or y not in values:
            continue
        n += 1
        endpoint[lab[x]] += 1
        endpoint[lab[y]] += 1
        same += lab[x] == lab[y]
    tot = sum(endpoint.values())
    F = {c: k / tot for c, k in endpoint.items()}
    expected_null = n * sum(v * v for v in F.values())

    def predicted(rho):
        return n * sum(Fc * (rho * Fc / (1 + (rho - 1) * Fc)) for Fc in F.values())

    lo, hi = 1.0, 200.0
    if same <= predicted(lo):
        rho = 1.0
    else:
        for _ in range(100):
            mid = (lo + hi) / 2
            if predicted(mid) < same:
                lo = mid
            else:
                hi = mid
        rho = (lo + hi) / 2
    return rho, F, prior, n, same, expected_null


def infer(counts: collections.Counter, F: dict, rho: float, prior: dict):
    """Posterior over classes under the tilt model."""
    n = sum(counts.values())
    llr = {}
    for c in prior:
        Fc = F.get(c, 0.0)
        if Fc <= 0.0:
            llr[c] = float("-inf")
            continue
        nc = counts.get(c, 0)
        llr[c] = nc * math.log(rho) - n * math.log(1 + (rho - 1) * Fc) if rho > 1 else 0.0
    finite = [v for v in llr.values() if v != float("-inf")]
    m = max(finite) if finite else 0.0
    weights = {c: (prior[c] * math.exp(v - m) if v != float("-inf") else 0.0) for c, v in llr.items()}
    z = sum(weights.values())
    post = {c: (wt / z if z else 0.0) for c, wt in weights.items()}
    top = max(post, key=post.get)
    return top, post[top], llr[top], post


def decide(n, top, p_top, llr_top):
    if n < N_MIN:
        return "ABSTAIN_TOO_FEW_PARTNERS"
    if llr_top <= 0:
        return "ABSTAIN_NO_POSITIVE_EVIDENCE"
    if p_top < T:
        return "ABSTAIN_BELOW_THRESHOLD"
    return "PREDICT"


def partner_counts(sign, partners, values, labels, distinct):
    counts = collections.Counter()
    for y, k in partners.get(sign, {}).items():
        if y in values and y != sign:
            counts[labels[y]] += 1 if distinct else k
    return counts


def leave_one_out(pairs, values, partners, label_fn, name, distinct):
    labels = label_fn(values)
    rows = []
    for s in sorted(values):
        rho, F, prior, *_ = tilt_fit(pairs, values, label_fn, exclude=s)
        counts = partner_counts(s, partners, values, labels, distinct)
        n = sum(counts.values())
        top, p_top, llr_top, post = infer(counts, F, rho, prior)
        dec = decide(n, top, p_top, llr_top)
        rows.append({"sign": s, "truth": labels[s], "n_partners": n, "top": top, "posterior": p_top,
                     "llr": llr_top, "decision": dec, "correct": (top == labels[s]) if dec == "PREDICT" else None,
                     "rho": rho, "counts": dict(counts)})
    predicted = [x for x in rows if x["decision"] == "PREDICT"]
    acc = (sum(1 for x in predicted if x["correct"]) / len(predicted)) if predicted else 0.0
    comp = collections.Counter(labels.values())
    majority = max(comp, key=comp.get)
    maj_acc = (sum(1 for x in predicted if x["truth"] == majority) / len(predicted)) if predicted else 0.0
    bins = {}
    for lo, hi in BINS:
        inbin = [x for x in predicted if lo <= x["posterior"] < hi]
        bins[f"{lo:.1f}-{min(hi, 1.0):.1f}"] = {"n": len(inbin),
                                                 "acc": (sum(1 for x in inbin if x["correct"]) / len(inbin)) if inbin else None}
    summary = {"name": name, "distinct_partners": distinct, "signs": len(rows), "predicted": len(predicted),
               "abstained": len(rows) - len(predicted),
               "abstention_rate": (len(rows) - len(predicted)) / len(rows) if rows else None,
               "accuracy_non_abstained": acc, "top1_overall": sum(1 for x in rows if x["top"] == x["truth"]) / len(rows),
               "majority_class": majority, "majority_acc_non_abstained": maj_acc, "bins": bins,
               "abstention_reasons": dict(collections.Counter(x["decision"] for x in rows if x["decision"] != "PREDICT"))}
    return rows, summary


def r669_winners():
    out = {}
    if not R669_TSV.exists():
        return out
    with R669_TSV.open(encoding="utf-8") as fh:
        header = next(fh).rstrip("\n").split("\t")
        i_sign, i_top = header.index("sign"), header.index("top_candidate")
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) > i_top and parts[i_top]:
                out[parts[i_sign]] = parts[i_top]
    return out


def show(sm):
    w(f"  {sm['name']} [{'distinct' if sm['distinct_partners'] else 'multiplicity'}]: signs={sm['signs']} "
      f"predicted={sm['predicted']} abstained={sm['abstained']} (rate {sm['abstention_rate']:.3f}); "
      f"accuracy non-abstained={sm['accuracy_non_abstained']:.3f}; top-1 overall={sm['top1_overall']:.3f}; "
      f"majority '{sm['majority_class']}' non-abstained={sm['majority_acc_non_abstained']:.3f}")
    w("    bins: " + "; ".join(f"{k} n={v['n']} acc={'n/a' if v['acc'] is None else format(v['acc'], '.3f')}"
                               for k, v in sm["bins"].items()))
    w("    abstentions: " + (", ".join(f"{k}={v}" for k, v in sm["abstention_reasons"].items()) or "none"))


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R691 -- ALTERNATION-PARTNER SERIES INFERENCE, CORRECTED LIKELIHOOD (SUPERSEDES R689)")
    w("=" * 78)
    w()
    w("CLAIM CEILING: a series lean is a consonant CLASS hypothesis, never a phonetic value;")
    w("nothing is promoted; no reading, baseline, or affiliation claim. Model developed on")
    w("the Linear B control (iterations v1-v3 disclosed in the header); only v3 touches Linear A.")
    w(f"N_MIN={N_MIN}; T={T}; deterministic (analytic; no sampling); stdlib only.")
    w()

    _, la_counts, _ = r687.load_la()
    la_pairs = r687.minimal_pairs(la_counts)
    la_signs = sorted({s for t in la_counts for s in t.split("-")})
    la_values = r687.plain_values(la_signs, r687.LA_PLAIN_RE)
    lb_counts = r687.load_lb()
    lb_pairs = r687.minimal_pairs(lb_counts)
    lb_signs = sorted({s for t in lb_counts for s in t.split("-")})
    lb_values = r687.plain_values(lb_signs, r687.LB_PLAIN_RE)
    la_partners, lb_partners = partner_table(la_pairs), partner_table(lb_pairs)

    rho_la, F_la, prior_la, n_la, same_la, exp_la = tilt_fit(la_pairs, la_values, series_of)
    rho_lb, F_lb, prior_lb, n_lb, same_lb, exp_lb = tilt_fit(lb_pairs, lb_values, series_of)
    w("TILT FIT (rho reproduces the observed same-series pair count against the endpoint expectation)")
    w(f"  Linear A: labelled pairs={n_la} same-series={same_la} endpoint-expected={exp_la:.1f} rho={rho_la:.3f}")
    w(f"  Linear B: labelled pairs={n_lb} same-series={same_lb} endpoint-expected={exp_lb:.1f} rho={rho_lb:.3f}")
    mean_part_la = sum(sum(v.values()) for s, v in la_partners.items() if s in la_values) / len(la_values)
    mean_part_lb = sum(sum(v.values()) for s, v in lb_partners.items() if s in lb_values) / len(lb_values)
    w(f"  mean partners per plain sign (with multiplicity): LA {mean_part_la:.1f}, LB {mean_part_lb:.1f}")
    w()

    w("LEAVE-ONE-SIGN-OUT, LINEAR B (positive control; both partner-counting variants)")
    lb_mult_rows, lb_mult = leave_one_out(lb_pairs, lb_values, lb_partners, series_of, "LB series", False)
    lb_dist_rows, lb_dist = leave_one_out(lb_pairs, lb_values, lb_partners, series_of, "LB series", True)
    show(lb_mult); show(lb_dist)
    distinct = lb_dist["accuracy_non_abstained"] > lb_mult["accuracy_non_abstained"]
    lb_rows, lb_sum = (lb_dist_rows, lb_dist) if distinct else (lb_mult_rows, lb_mult)
    w(f"  selected variant (higher LB non-abstained accuracy): {'distinct' if distinct else 'multiplicity'}")
    wrong = [f"{x['sign']}({x['truth']}->{x['top']} {x['posterior']:.2f})" for x in lb_rows if x["decision"] == "PREDICT" and not x["correct"]]
    w("  LB wrong series predictions: " + (", ".join(wrong) if wrong else "none"))
    w()
    w("LEAVE-ONE-SIGN-OUT, LINEAR A plain signs (second calibration; selected variant)")
    la_rows, la_sum = leave_one_out(la_pairs, la_values, la_partners, series_of, "LA series", distinct)
    show(la_sum)
    w()
    w("VOWEL CLASS (secondary; selected variant)")
    lb_vrows, lb_vsum = leave_one_out(lb_pairs, lb_values, lb_partners, vowel_of, "LB vowel", distinct)
    la_vrows, la_vsum = leave_one_out(la_pairs, la_values, la_partners, vowel_of, "LA vowel", distinct)
    show(lb_vsum); show(la_vsum)
    w()

    control_pass = (lb_sum["accuracy_non_abstained"] >= 0.80
                    and lb_sum["accuracy_non_abstained"] - lb_sum["majority_acc_non_abstained"] >= 0.20
                    and lb_sum["abstention_rate"] <= 0.50)
    calibrated_bins = {k for k, v in lb_sum["bins"].items() if v["n"] >= 5 and v["acc"] is not None and v["acc"] >= 0.80}

    # application to unlabelled Linear A signs (selected variant, full-corpus fit)
    ser_la = series_of(la_values)
    winners = r669_winners()
    unl_rows = []
    for s in la_signs:
        if s in la_values or s not in la_partners:
            continue
        counts = partner_counts(s, la_partners, la_values, ser_la, distinct)
        partner_list = [f"{y}x{k}" if (k > 1 and not distinct) else y for y, k in sorted(la_partners[s].items()) if y in la_values]
        n = sum(counts.values())
        top, p_top, llr_top, post = infer(counts, F_la, rho_la, prior_la)
        dec = decide(n, top, p_top, llr_top)
        if dec == "PREDICT":
            b = next((k for k, (lo, hi) in zip(lb_sum["bins"], BINS) if lo <= p_top < hi), None)
            dec = "PROVISIONAL_SERIES_LEAN" if (control_pass and b in calibrated_bins) else "SERIES_LEAN_UNCALIBRATED"
        need = None
        if dec.startswith("ABSTAIN") and n > 0 and counts.get(top, 0) > 0:
            share = counts[top] / n
            for m in range(max(n + 1, N_MIN), 400):
                cts = collections.Counter({top: round(share * m)})
                rest = m - cts[top]
                others = {c: F_la[c] for c in F_la if c != top}
                zo = sum(others.values())
                for c, Fc in others.items():
                    cts[c] = round(rest * Fc / zo)
                t2, p2, l2, _ = infer(cts, F_la, rho_la, prior_la)
                if t2 == top and p2 >= T and l2 > 0:
                    need = m - n
                    break
        r669_top = winners.get(s, "")
        r669_cons = (r669_top[:-1].upper() or "VOWEL") if r669_top else ""
        unl_rows.append({"sign": s, "n_partners": n, "partners": " ".join(partner_list),
                         "counts": dict(counts), "top": top, "posterior": p_top, "llr": llr_top, "decision": dec,
                         "partners_needed_at_observed_share": need,
                         "r669_winner": r669_top, "r669_series_agrees": (r669_cons == top) if r669_top else None})

    w("LINEAR A UNLABELLED SIGNS (numbered / subscript forms with minimal-pair partners)")
    w(f"  {'sign':<8}{'n':>4}  {'top':<6}{'post':>6}{'LLR':>7}  decision                          needed  r669")
    for x in sorted(unl_rows, key=lambda x: -x["n_partners"]):
        need = "" if x["partners_needed_at_observed_share"] is None else str(x["partners_needed_at_observed_share"])
        agree = "" if x["r669_series_agrees"] is None else (" agree" if x["r669_series_agrees"] else " differ")
        w(f"  {x['sign']:<8}{x['n_partners']:>4}  {x['top']:<6}{x['posterior']:>6.2f}{x['llr']:>7.2f}  {x['decision']:<32} {need:>5}  {x['r669_winner']}{agree}")
    leans = [x for x in unl_rows if x["decision"] == "PROVISIONAL_SERIES_LEAN"]
    uncal = [x for x in unl_rows if x["decision"] == "SERIES_LEAN_UNCALIBRATED"]
    agree_n = sum(1 for x in unl_rows if x["r669_series_agrees"] is True)
    compared = sum(1 for x in unl_rows if x["r669_series_agrees"] is not None)
    w()
    if control_pass:
        verdict = f"CONTROL_PASS_WITH_{len(leans)}_LEANS" if leans else "CONTROL_PASS_ALL_ABSTAIN"
    else:
        verdict = "CONTROL_FAIL"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  LB control ({'distinct' if distinct else 'multiplicity'}): accuracy {lb_sum['accuracy_non_abstained']:.3f} (>=0.80), "
      f"margin over majority {lb_sum['accuracy_non_abstained'] - lb_sum['majority_acc_non_abstained']:.3f} (>=0.20), "
      f"abstention {lb_sum['abstention_rate']:.3f} (<=0.50) -> {'PASS' if control_pass else 'FAIL'}")
    w(f"  calibrated LB bins (n>=5, acc>=0.80): {sorted(calibrated_bins) if calibrated_bins else 'none'}")
    w(f"  unlabelled signs examined={len(unl_rows)}; provisional leans={len(leans)}; uncalibrated leans={len(uncal)}; "
      f"R669 diagnostic-winner series agreement {agree_n}/{compared} (descriptive)")
    w("  A series lean is a consonant class, never a value; nothing is promoted.")
    w()
    hashes = {"corpus": r687.sha256(r687.CORPUS), "lb_lexicon": r687.sha256(r687.LB_LEXICON),
              "r687_module": hashlib.sha256((ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py").read_bytes()).hexdigest()}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_LB, OUT_LA, OUT_UNL):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    def dump(path, rows):
        with path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("sign\ttruth\tn_partners\ttop\tposterior\tllr\tdecision\tcorrect\tcounts\n")
            for x in rows:
                fh.write(f"{x['sign']}\t{x['truth']}\t{x['n_partners']}\t{x['top']}\t{x['posterior']:.4f}\t{x['llr']:.3f}\t"
                         f"{x['decision']}\t{'' if x['correct'] is None else int(x['correct'])}\t{json.dumps(x['counts'], sort_keys=True)}\n")
    dump(OUT_LB, lb_rows)
    dump(OUT_LA, la_rows)
    with OUT_UNL.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("sign\tn_partners\tpartners\tcounts\ttop\tposterior\tllr\tdecision\tpartners_needed\tr669_winner\tr669_series_agrees\n")
        for x in sorted(unl_rows, key=lambda x: -x["n_partners"]):
            fh.write(f"{x['sign']}\t{x['n_partners']}\t{x['partners']}\t{json.dumps(x['counts'], sort_keys=True)}\t{x['top']}\t"
                     f"{x['posterior']:.4f}\t{x['llr']:.3f}\t{x['decision']}\t"
                     f"{'' if x['partners_needed_at_observed_share'] is None else x['partners_needed_at_observed_share']}\t"
                     f"{x['r669_winner']}\t{'' if x['r669_series_agrees'] is None else int(x['r669_series_agrees'])}\n")
    result = {
        "round": "r691", "n_min": N_MIN, "threshold": T, "selected_variant": "distinct" if distinct else "multiplicity",
        "tilt": {"la": {"rho": rho_la, "pairs": n_la, "same": same_la, "endpoint_expected": exp_la, "mean_partners": mean_part_la},
                 "lb": {"rho": rho_lb, "pairs": n_lb, "same": same_lb, "endpoint_expected": exp_lb, "mean_partners": mean_part_lb}},
        "lb_series_multiplicity": lb_mult, "lb_series_distinct": lb_dist,
        "lb_series": lb_sum, "la_series": la_sum, "lb_vowel": lb_vsum, "la_vowel": la_vsum,
        "control_pass": control_pass, "calibrated_bins": sorted(calibrated_bins),
        "unlabelled": unl_rows, "verdict": verdict, "input_hashes": hashes,
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
