"""
R697 -- MASKED-SIGN RECOVERY THROUGH THE ONOMASTIC BRIDGE (POSITIVE-CONTROLLED)
===============================================================================

R669 tried to recover values for numbered Linear A signs from their Linear A
contexts and abstained everywhere; R691 closed the alternation-partner route.
R693 opened a third route: Linear A name-slot words and Linear B names share
their beginnings. If a Linear A entry word containing a numbered sign has
Linear B name counterparts that agree on every OTHER sign, the Linear B sign in
the gap is a value hypothesis for the numbered sign -- the classical
gap-filling-from-a-cognate method, here run with a control.

Positive control (pre-registered). For every Linear A entry word of n >= 3
plain signs and every position i, mask sign i and collect Linear B names of
length >= n whose first n signs agree with the word at every position but i.
Predict the majority Linear B sign in the gap (ties -> abstain). Accuracy
among cases with >= 1 match, and with >= 2 agreeing matches, against two
baselines: chance over the LB sign inventory and the majority LB sign at that
position among names of that length. Reported by n (3, 4, >= 5) and by gap
position (initial / medial / final).

Application. For every Linear A word (any slot) containing exactly one
numbered or subscript sign among >= 3 signs, mask it and collect matches the
same way. A PROVISIONAL_VALUE_HYPOTHESIS is emitted only if the positive-
control accuracy for that (n-class, position-class) is >= 0.50 with >= 20
control cases, AND >= 2 LB names agree in the gap, AND no more than one third
of the matches disagree. Otherwise VALUE_LEAN_UNCALIBRATED (>= 2 agreeing
matches but an uncalibrated cell) or ABSTAIN (no or conflicting matches). A
surrogate check (unattested Markov words with a masked position) reports how
often chance alone yields >= 2 agreeing matches.

Verdict: CONTROL_PASS_WITH_N_HYPOTHESES / CONTROL_PASS_ALL_ABSTAIN /
CONTROL_FAIL (control passes iff overall accuracy among >= 2-agreeing cases
>= 0.50 and exceeds the positional-majority baseline by >= 0.25).

Claim ceiling. A value hypothesis names the Linear B sign that fills the gap
in matching names; it is not a reading, is never written into any edition or
baseline, and the LB list is a dependent digitisation. Standard library only;
deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("r692", ROOT / "analysis" / "r692_language_typology_probes.py")
r692 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r692)
_spec2 = importlib.util.spec_from_file_location("r696", ROOT / "analysis" / "r696_onomastic_stem_equations.py")
r696 = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(r696)

OUT_DIR = ROOT / "reports" / "r697"
OUT_JSON = OUT_DIR / "bridge_masked_recovery.json"
OUT_CONTROL = OUT_DIR / "positive_control_cases.tsv"
OUT_APPLY = OUT_DIR / "numbered_sign_hypotheses.tsv"
OUT_RESULTS = ROOT / "analysis" / "r697_bridge_masked_recovery_results.txt"
SEED = 69720260905
N_SURR = 2000
MIN_CELL = 20
ACC_GATE = 0.50

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def n_class(n):
    return "3" if n == 3 else ("4" if n == 4 else "5+")


def pos_class(i, n):
    return "initial" if i == 0 else ("final" if i == n - 1 else "medial")


def gap_matches(word_signs, i, lb_by_len):
    """LB names (len >= n) agreeing with word_signs at all positions except i; returns Counter of gap signs."""
    n = len(word_signs)
    gap = collections.Counter()
    for L, names in lb_by_len.items():
        if L < n:
            continue
        for lb_word, lb_s in names:
            ok = True
            for j in range(n):
                if j != i and lb_s[j] != word_signs[j]:
                    ok = False
                    break
            if ok:
                gap[lb_s[i]] += 1
    return gap


def decide(gap):
    if not gap:
        return None, 0, 0
    total = sum(gap.values())
    (top, k), = gap.most_common(1)
    ties = sum(1 for _, v in gap.items() if v == k)
    if ties > 1:
        return None, total, k
    return top, total, k


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R697 -- MASKED-SIGN RECOVERY THROUGH THE ONOMASTIC BRIDGE (POSITIVE-CONTROLLED)")
    w("=" * 78)
    w()
    w("CLAIM CEILING: a value hypothesis is the LB sign filling the gap in matching names; not a reading,")
    w("never written into an edition or baseline; LB list is a dependent digitisation.")
    w(f"Seed={SEED}; surrogate words={N_SURR}; cell gate >= {MIN_CELL} cases and accuracy >= {ACC_GATE}; stdlib only.")
    w()
    records = r692.load_la_layout()
    lb_lex, lb_names_all = r692.load_lb()
    lb_names = sorted(lb_names_all & set(lb_lex))
    lb_by_len = collections.defaultdict(list)
    for wd in lb_names:
        s = r692.signs_of(wd)
        lb_by_len[len(s)].append((wd, s))
    pos_majority = collections.defaultdict(collections.Counter)
    for L, names in lb_by_len.items():
        for _, s in names:
            for j, sg in enumerate(s):
                pos_majority[(L, j)][sg] += 1
    inventory = {sg for names in lb_by_len.values() for _, s in names for sg in s}

    entry_types = sorted({t for rec in records for t in rec["entries"]})
    control_words = [(t, r692.signs_of(t)) for t in entry_types]
    control_words = [(t, ws) for t, ws in control_words if len(ws) >= 3 and all(r696.is_plain(s) for s in ws)]

    # positive control
    cases = []
    for t, ws in control_words:
        n = len(ws)
        for i in range(n):
            gap = gap_matches(ws, i, lb_by_len)
            pred, total, k = decide(gap)
            base_counter = collections.Counter()
            for L in lb_by_len:
                if L >= n:
                    base_counter.update(pos_majority[(L, i)])
            base = base_counter.most_common(1)[0][0] if base_counter else None
            cases.append({"word": t, "n": n, "i": i, "n_class": n_class(n), "pos_class": pos_class(i, n), "truth": ws[i],
                          "matches": total, "agreeing": k, "pred": pred, "correct": (pred == ws[i]) if pred else None,
                          "baseline_correct": base == ws[i]})
    with_match = [c for c in cases if c["matches"] >= 1 and c["pred"]]
    with_two = [c for c in cases if c["agreeing"] >= 2 and c["pred"]]

    def acc(cs):
        return (sum(1 for c in cs if c["correct"]) / len(cs)) if cs else None

    def base_acc(cs):
        return (sum(1 for c in cs if c["baseline_correct"]) / len(cs)) if cs else None

    w("POSITIVE CONTROL (mask one known sign of an LA entry word; predict it from LB names agreeing elsewhere)")
    w(f"  control words={len(control_words)}; (word, position) cases={len(cases)}; with >=1 match and a prediction={len(with_match)}; with >=2 agreeing={len(with_two)}")
    w(f"  accuracy: >=1 match {acc(with_match) if acc(with_match) is None else round(acc(with_match), 3)} "
      f"(positional-majority baseline {round(base_acc(with_match), 3) if with_match else None}); "
      f">=2 agreeing {round(acc(with_two), 3) if with_two else None} (baseline {round(base_acc(with_two), 3) if with_two else None}); "
      f"chance ~ 1/{len(inventory)}")
    cells = {}
    for nc in ("3", "4", "5+"):
        for pc in ("initial", "medial", "final"):
            cs = [c for c in with_two if c["n_class"] == nc and c["pos_class"] == pc]
            cells[f"{nc}|{pc}"] = {"cases": len(cs), "accuracy": acc(cs), "baseline": base_acc(cs),
                                   "calibrated": len(cs) >= MIN_CELL and (acc(cs) or 0) >= ACC_GATE}
            if cs:
                w(f"    cell n={nc:<2} {pc:<7} cases={len(cs):>4} accuracy={acc(cs):.3f} baseline={base_acc(cs):.3f} -> {'CALIBRATED' if cells[f'{nc}|{pc}']['calibrated'] else 'uncalibrated'}")
    with OUT_CONTROL.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("word\tn\tposition\ttruth\tmatches\tagreeing\tpredicted\tcorrect\n")
        for c in cases:
            if c["matches"]:
                fh.write(f"{c['word']}\t{c['n']}\t{c['i']}\t{c['truth']}\t{c['matches']}\t{c['agreeing']}\t{c['pred'] or ''}\t{'' if c['correct'] is None else int(c['correct'])}\n")
    overall = acc(with_two)
    overall_base = base_acc(with_two)
    control_pass = bool(with_two) and overall >= ACC_GATE and (overall - overall_base) >= 0.25
    w()

    # surrogate chance of >=2 agreeing matches
    model = r696.markov_model([ws for _, ws in control_words])
    attested = {tuple(ws) for _, ws in control_words}
    rng = random.Random(SEED)
    surr = r696.sample_words(model, N_SURR, rng, exclude=attested)
    surr_two = 0
    for ws in surr:
        i = rng.randrange(len(ws))
        pred, total, k = decide(gap_matches(ws, i, lb_by_len))
        surr_two += (k >= 2 and pred is not None)
    w(f"SURROGATE CHANCE: {surr_two}/{len(surr)} unattested Markov words ({surr_two / len(surr):.3f}) obtain >= 2 agreeing LB matches at a random masked position")
    w()

    # application to numbered / subscript signs
    all_types = sorted({t for rec in records for t in rec["words"]})
    hyps = []
    for t in all_types:
        ws = r692.signs_of(t)
        if len(ws) < 3:
            continue
        unl = [i for i, s in enumerate(ws) if not r696.is_plain(s)]
        if len(unl) != 1:
            continue
        i = unl[0]
        gap = gap_matches(ws, i, lb_by_len)
        pred, total, k = decide(gap)
        cell = cells.get(f"{n_class(len(ws))}|{pos_class(i, len(ws))}", {"calibrated": False})
        if pred is None or k < 2:
            decision = "ABSTAIN_NO_OR_CONFLICTING_MATCHES"
        elif (total - k) > total / 3:
            decision = "ABSTAIN_DISAGREEMENT"
        elif cell["calibrated"] and control_pass:
            decision = "PROVISIONAL_VALUE_HYPOTHESIS"
        else:
            decision = "VALUE_LEAN_UNCALIBRATED"
        hyps.append({"word": t, "sign": ws[i], "n": len(ws), "i": i, "matches": total, "agreeing": k, "pred": pred,
                     "gap_counter": dict(gap.most_common(5)), "decision": decision})
    with OUT_APPLY.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("word\tsign\tn\tposition\tmatches\tagreeing\tpredicted_lb_sign\tgap_signs\tdecision\n")
        for h in hyps:
            fh.write(f"{h['word']}\t{h['sign']}\t{h['n']}\t{h['i']}\t{h['matches']}\t{h['agreeing']}\t{h['pred'] or ''}\t{json.dumps(h['gap_counter'], ensure_ascii=False)}\t{h['decision']}\n")
    w(f"APPLICATION: LA words with exactly one numbered/subscript sign among >= 3 signs = {len(hyps)}")
    by_dec = collections.Counter(h["decision"] for h in hyps)
    w("  decisions: " + ", ".join(f"{k}={v}" for k, v in by_dec.items()))
    for h in hyps:
        if h["matches"]:
            w(f"    {h['word']:<24} sign={h['sign']:<6} matches={h['matches']} agreeing={h['agreeing']} gap={h['gap_counter']} -> {h['decision']}")
    w()
    n_hyp = by_dec.get("PROVISIONAL_VALUE_HYPOTHESIS", 0)
    if not control_pass:
        verdict = "CONTROL_FAIL"
    else:
        verdict = f"CONTROL_PASS_WITH_{n_hyp}_HYPOTHESES" if n_hyp else "CONTROL_PASS_ALL_ABSTAIN"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  control: accuracy among >=2-agreeing cases {None if overall is None else round(overall, 3)} (gate {ACC_GATE}), "
      f"margin over positional-majority baseline {None if overall is None else round(overall - overall_base, 3)} (gate 0.25) -> {'PASS' if control_pass else 'FAIL'}")
    w("  No value hypothesis is a reading; nothing is written into any edition or baseline.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON), "lb_names": r692.r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_CONTROL, OUT_APPLY):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r697", "seed": SEED, "control": {"words": len(control_words), "cases": len(cases), "with_match": len(with_match),
                                                          "with_two_agreeing": len(with_two), "accuracy_ge1": acc(with_match), "baseline_ge1": base_acc(with_match),
                                                          "accuracy_ge2": overall, "baseline_ge2": overall_base, "pass": control_pass, "cells": cells,
                                                          "lb_inventory": len(inventory)},
              "surrogate": {"words": len(surr), "ge2_agreeing": surr_two, "rate": surr_two / len(surr) if surr else None},
              "application": {"words": len(hyps), "decisions": dict(by_dec), "rows": hyps},
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
