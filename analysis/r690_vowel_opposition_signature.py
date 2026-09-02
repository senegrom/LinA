"""
R690 -- VOWEL-OPPOSITION SIGNATURE OF WORD-FINAL ALTERNATIONS
=============================================================

Question. R687 established that Linear A's minimal pairs preserve the
transferred consonant series about twice as often as chance, i.e. the script
shows word-final vowel alternation (KI-RO/KI-RA/KI-RU, A-DA/A-DE/A-DU ...) at
Linear B's rate. R687 could not say whether that alternation is MORPHOLOGY
(an inflecting language alternates a specific, small set of vowel oppositions,
as Linear B does with -o/-a/-e) or ORTHOGRAPHIC VARIATION (no preferred
oppositions). This round asks: among same-consonant alternations, is the
distribution of vowel oppositions (A~E, A~U, O~A, ...) structured beyond what
the sign->label map and vowel frequencies predict, and is that structure
stronger at word-final position than elsewhere?

Design. Reuse R687's enumerator and label tables (imported; R687's main() is
guarded). For each stratum (LA word-final, LA non-final, LB word-final, LB
non-final) take the same-consonant pairs and tabulate the unordered vowel
opposition of each. Two nulls:
  N1 within-series label permutation (R687's within_cons null): vowel labels
     are permuted among the signs of each consonant series, so every pair
     stays same-consonant but its opposition is scrambled. Statistic: the
     G-statistic of the observed opposition histogram against its null mean
     (10,000 permutations, fixed seed). Tests whether the SPECIFIC oppositions
     are tied to the true labels.
  N2 frequency expectation: expected opposition shares proportional to
     2*f(u)*f(v) with f the vowel frequencies of the stratum's signs
     (descriptive; reported alongside).
Concentration index: share of the two most frequent oppositions.

Pre-registration (fixed before the run):
  Primary   P1  LA word-final same-consonant pairs: N1 G-statistic p < 0.01
  Secondary S1  concentration(LA final) > concentration(LA non-final)
            S2  LB word-final: N1 p < 0.001 (positive control; Greek inflection)
            S3  per-series opposition tables (descriptive only)
  Power     the LA word-final stratum must contain >= 30 same-consonant pairs,
            else UNDERPOWERED regardless of p.
Verdict rule (mechanical):
  MORPHOLOGICAL_SIGNATURE_CANDIDATE  if power gate met, P1 < 0.01, S1 true, S2 pass
  ORTHOGRAPHIC_VARIATION_FAVOURED     if power gate met, S2 pass, P1 >= 0.20
  INDETERMINATE                       otherwise (S2 pass); CONTROL_FAILED if S2 fails
  UNDERPOWERED                        if the power gate fails

Claim ceiling. Script-level. A morphological-signature candidate is a
statement about which vowel oppositions the script prefers at word end; it
names no case, number, gender, or function, assigns no value, and bears on no
language affiliation. Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
_spec = importlib.util.spec_from_file_location("r687", ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py")
r687 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r687)

OUT_DIR = ROOT / "reports" / "r690"
OUT_JSON = OUT_DIR / "vowel_opposition_signature.json"
OUT_TSV = OUT_DIR / "opposition_tables.tsv"
OUT_RESULTS = ROOT / "analysis" / "r690_vowel_opposition_signature_results.txt"
SEED = 69020260902
N_PERM = 10000
VOWELS = ("A", "E", "I", "O", "U")
OPPOSITIONS = [(a, b) for i, a in enumerate(VOWELS) for b in VOWELS[i + 1:]]

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def opposition(v1: str, v2: str) -> tuple[str, str]:
    a, b = v1.upper(), v2.upper()
    return (a, b) if VOWELS.index(a) < VOWELS.index(b) else (b, a)


def same_consonant_pairs(pairs, values, final: bool):
    """(x, y) plain-sign pairs from minimal pairs of the requested position class
    whose labels share a consonant series (and differ in vowel)."""
    out = []
    for ta, tb, L, pos, x, y in pairs:
        if x not in values or y not in values:
            continue
        if final != (pos == L - 1):
            continue
        cx, cy = values[x], values[y]
        if cx[0] == cy[0] and cx[1] != cy[1]:
            out.append((x, y))
    return out


def histogram(sign_pairs, values):
    h = collections.Counter()
    for x, y in sign_pairs:
        h[opposition(values[x][1], values[y][1])] += 1
    return h


def g_stat(obs: collections.Counter, expected: dict) -> float:
    g = 0.0
    for k, e in expected.items():
        o = obs.get(k, 0)
        if o > 0 and e > 0:
            g += 2.0 * o * math.log(o / e)
    return g


def within_series_null(all_pairs_by_stratum, values, rng):
    """Permute vowel labels within each consonant series; return per stratum the
    null mean histogram, the G-statistic p-value, and the null concentration."""
    keys = sorted(values)
    cons = {k: values[k][0] for k in keys}
    groups = collections.defaultdict(list)
    for k in keys:
        groups[cons[k]].append(k)
    obs_hist = {s: histogram(p, values) for s, p in all_pairs_by_stratum.items()}
    sums = {s: collections.Counter() for s in all_pairs_by_stratum}
    perm_hists = {s: [] for s in all_pairs_by_stratum}
    perm_values = dict(values)
    for _ in range(N_PERM):
        for grp in groups.values():
            if len(grp) < 2:
                continue
            shuffled = list(grp)
            rng.shuffle(shuffled)
            for src, dst in zip(grp, shuffled):
                perm_values[dst] = (values[dst][0], values[src][1])
        for s, p in all_pairs_by_stratum.items():
            h = histogram(p, perm_values)
            sums[s].update(h)
            perm_hists[s].append(h)
    result = {}
    for s, p in all_pairs_by_stratum.items():
        n = len(p)
        mean = {k: sums[s][k] / N_PERM for k in OPPOSITIONS}
        exp = {k: v for k, v in mean.items() if v > 0}
        g_obs = g_stat(obs_hist[s], exp)
        ge = sum(1 for h in perm_hists[s] if g_stat(h, exp) >= g_obs)
        conc_obs = concentration(obs_hist[s])
        null_conc = sorted(concentration(h) for h in perm_hists[s])
        conc_null = sum(null_conc) / N_PERM
        ge_conc = sum(1 for c in null_conc if c >= conc_obs)
        result[s] = {
            "n_pairs": n, "observed": {f"{a}~{b}": obs_hist[s].get((a, b), 0) for a, b in OPPOSITIONS},
            "null_mean": {f"{a}~{b}": round(mean[(a, b)], 3) for a, b in OPPOSITIONS},
            "g_obs": g_obs, "p_g": (ge + 1) / (N_PERM + 1),
            "concentration_top2": conc_obs, "concentration_null_mean": conc_null,
            "concentration_null_p95": null_conc[int(0.95 * N_PERM)],
            "p_concentration": (ge_conc + 1) / (N_PERM + 1),
        }
    return result


def lb_strength_power(lb_observed: dict, n: int, crit: float, rng, draws: int = 10000) -> float:
    """POST-HOC diagnostic (added after the pre-registered run; does not enter the
    verdict rule): probability that a stratum of n pairs drawn from Linear B's
    word-final opposition distribution would exceed the Linear A null's 95th
    percentile of concentration, i.e. the power of the LA stratum to detect an
    LB-strength inflectional signature."""
    keys = list(lb_observed)
    weights = [lb_observed[k] for k in keys]
    hits = 0
    for _ in range(draws):
        sample = collections.Counter(rng.choices(keys, weights=weights, k=n))
        hits += concentration(sample) >= crit
    return hits / draws


def concentration(h: collections.Counter) -> float:
    n = sum(h.values())
    if n == 0:
        return 0.0
    top = sorted(h.values(), reverse=True)[:2]
    return sum(top) / n


def frequency_expectation(sign_pairs, values, stratum_signs):
    """Expected opposition shares from vowel frequencies among the stratum's signs."""
    f = collections.Counter(values[s][1].upper() for s in stratum_signs)
    tot = sum(f.values())
    if tot == 0:
        return {}
    raw = {(a, b): 2 * (f[a] / tot) * (f[b] / tot) for a, b in OPPOSITIONS}
    z = sum(raw.values())
    n = len(sign_pairs)
    return {f"{a}~{b}": round(n * raw[(a, b)] / z, 2) for a, b in OPPOSITIONS}


def series_tables(sign_pairs, values):
    t = collections.defaultdict(collections.Counter)
    for x, y in sign_pairs:
        a, b = opposition(values[x][1], values[y][1])
        t[values[x][0] or "(vowel-only)"][f"{a}~{b}"] += 1
    return {k: dict(v) for k, v in t.items()}


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R690 -- VOWEL-OPPOSITION SIGNATURE OF WORD-FINAL ALTERNATIONS")
    w("=" * 78)
    w()
    w("CLAIM CEILING: which vowel oppositions the script prefers at word end; no case,")
    w("number, gender, function, value, reading, or affiliation claim.")
    w(f"Seed={SEED}; permutations={N_PERM}; stdlib only; deterministic; enumerator = R687.")
    w()

    _, la_counts, _ = r687.load_la()
    la_pairs = r687.minimal_pairs(la_counts)
    la_values = r687.plain_values(sorted({s for t in la_counts for s in t.split("-")}), r687.LA_PLAIN_RE)
    lb_counts = r687.load_lb()
    lb_pairs = r687.minimal_pairs(lb_counts)
    lb_values = r687.plain_values(sorted({s for t in lb_counts for s in t.split("-")}), r687.LB_PLAIN_RE)

    strata = {
        "la_final": same_consonant_pairs(la_pairs, la_values, True),
        "la_nonfinal": same_consonant_pairs(la_pairs, la_values, False),
    }
    strata_lb = {
        "lb_final": same_consonant_pairs(lb_pairs, lb_values, True),
        "lb_nonfinal": same_consonant_pairs(lb_pairs, lb_values, False),
    }
    w("CENSUS (same-consonant, vowel-differing pairs)")
    for s, p in list(strata.items()) + list(strata_lb.items()):
        w(f"  {s:<12} {len(p)}")
    w()

    la_res = within_series_null(strata, la_values, random.Random(SEED))
    lb_res = within_series_null(strata_lb, lb_values, random.Random(SEED + 1))
    freq = {
        "la_final": frequency_expectation(strata["la_final"], la_values, list(la_values)),
        "lb_final": frequency_expectation(strata_lb["lb_final"], lb_values, list(lb_values)),
    }

    def table(name, res, fexp=None):
        w(f"OPPOSITIONS -- {name} (n={res['n_pairs']})")
        w("  " + "".join(f"{k:>6}" for k in res["observed"]))
        w("  " + "".join(f"{v:>6}" for v in res["observed"].values()) + "   observed")
        w("  " + "".join(f"{v:>6.1f}" for v in res["null_mean"].values()) + "   within-series null mean")
        if fexp:
            w("  " + "".join(f"{v:>6.1f}" for v in fexp.values()) + "   vowel-frequency expectation")
        w(f"  G={res['g_obs']:.2f}  p(G)={res['p_g']:.4f}   concentration(top2)={res['concentration_top2']:.3f} "
          f"(null {res['concentration_null_mean']:.3f}, p={res['p_concentration']:.4f})")
        w()

    table("Linear A word-final", la_res["la_final"], freq["la_final"])
    table("Linear A non-final", la_res["la_nonfinal"])
    table("Linear B word-final (control)", lb_res["lb_final"], freq["lb_final"])
    table("Linear B non-final (control)", lb_res["lb_nonfinal"])

    st = series_tables(strata["la_final"], la_values)
    w("PER-SERIES OPPOSITIONS (Linear A word-final; descriptive)")
    for k in sorted(st, key=lambda c: -sum(st[c].values())):
        w(f"  {k:<12} " + ", ".join(f"{o}:{n}" for o, n in sorted(st[k].items(), key=lambda kv: -kv[1])))
    w()

    n_final = la_res["la_final"]["n_pairs"]
    power_ok = n_final >= 30
    post_hoc_power = lb_strength_power(lb_res["lb_final"]["observed"], n_final,
                                       la_res["la_final"]["concentration_null_p95"], random.Random(SEED + 2))
    w("POST-HOC POWER (added after the pre-registered run; not part of the verdict rule)")
    w(f"  P(LA word-final concentration >= its null 95th percentile {la_res['la_final']['concentration_null_p95']:.3f}"
      f" | LB-strength opposition structure at n={n_final}) = {post_hoc_power:.3f}")
    w("  Below ~0.8 the ORTHOGRAPHIC verdict is 'favoured', not 'established'.")
    w()
    p1 = la_res["la_final"]["p_g"]
    s1 = la_res["la_final"]["concentration_top2"] > la_res["la_nonfinal"]["concentration_top2"]
    s2 = lb_res["lb_final"]["p_g"] < 0.001
    if not power_ok:
        verdict = "UNDERPOWERED"
    elif not s2:
        verdict = "CONTROL_FAILED"
    elif p1 < 0.01 and s1:
        verdict = "MORPHOLOGICAL_SIGNATURE_CANDIDATE"
    elif p1 >= 0.20:
        verdict = "ORTHOGRAPHIC_VARIATION_FAVOURED"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  power gate n>=30: {n_final} -> {'met' if power_ok else 'NOT met'}; P1 p(G)={p1:.4f}; "
      f"S1 concentration final {la_res['la_final']['concentration_top2']:.3f} vs non-final "
      f"{la_res['la_nonfinal']['concentration_top2']:.3f} -> {s1}; S2 LB control p={lb_res['lb_final']['p_g']:.4f} -> {'pass' if s2 else 'FAIL'}")
    w("  Rule: MORPHOLOGICAL_SIGNATURE_CANDIDATE if power & P1<0.01 & S1 & S2; ORTHOGRAPHIC_VARIATION_FAVOURED")
    w("        if power & S2 & P1>=0.20; INDETERMINATE otherwise; CONTROL_FAILED / UNDERPOWERED as gated.")
    w()
    hashes = {"corpus": r687.sha256(r687.CORPUS), "lb_lexicon": r687.sha256(r687.LB_LEXICON),
              "r687_module": hashlib.sha256((ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py").read_bytes()).hexdigest()}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("stratum\topposition\tobserved\twithin_series_null_mean\n")
        for name, res in list(la_res.items()) + list(lb_res.items()):
            for k in res["observed"]:
                fh.write(f"{name}\t{k}\t{res['observed'][k]}\t{res['null_mean'][k]}\n")
    result = {
        "round": "r690", "seed": SEED, "permutations": N_PERM,
        "linear_a": la_res, "linear_b": lb_res, "frequency_expectation": freq,
        "per_series_la_final": st, "verdict": verdict,
        "gates": {"power_n_final": n_final, "power_ok": power_ok, "p1": p1, "s1_concentration_final_gt_nonfinal": s1,
                  "s2_lb_control_pass": s2},
        "post_hoc_power_lb_strength": post_hoc_power,
        "input_hashes": hashes,
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
