"""
R687 -- INTERNAL GRID-CONSISTENCY TEST OF THE TRANSFERRED SYLLABARY VALUES
==========================================================================

Question. The programme reads Linear A syllabograms with consonant/vowel values
transferred from Linear B (the R486 scaffold). That scaffold has been calibrated
CROSS-script (R683: exact LA<->LB homography under label permutation) but never
tested INTERNALLY: do Linear A's OWN spelling alternations respect the grid?
No prior round joins a minimal-pair enumerator (R532 built one, tested only
against numeral class) with a value-permutation null (R683 built one, applied
only to cross-script homography).

Design. Enumerate minimal pairs -- distinct, undamaged, purely syllabic word
types of equal length differing in exactly one sign position. Classify the
differing sign pair under the standard values as same-consonant (SC),
same-vowel (SV), or neither. Null: the sign->label map is arbitrary -- labels
are permuted among the plain CV/V signs (10,000 permutations, fixed seed) while
the pair structure is held fixed. Linear B (values known correct; Greek
inflection guarantees grid-respecting word-final alternations) is the positive
control, run through the identical pipeline on the pinned Zolden LB lexicon.

Pre-registration (fixed before this formal run; an exploratory scratch run on
2026-09-01 of the L>=2 statistics preceded it and is disclosed here):
  Primary    P1  SC share among classifiable pairs, all positions, L>=2  (alpha 0.025)
             P2  SC share at word-final position, L>=2                    (alpha 0.025)
  Secondary  S1  SV share under the full-permutation null and under the
                 within-consonant-series null (isolates vowel structure)
             S2  L>=3 stratum of P1/P2
             S3  held-out replication: HT-only word types vs non-HT-only word types
             S4  within-vowel-class null for P1 (isolates consonant structure, R683-style)
  Robustness R1  pairs whose two word types are both attested >= 2 times
             R2  leave-one-sign-pair-out worst case for P1
  Control    LB must show P1 and P2 enrichment at p < 0.001 or the test is unpowered.

Verdict rule (mechanical):
  CONSONANT_SERIES_INTERNALLY_SUPPORTED  if P1 p<0.025 and P2 p<0.025 and S4 p<0.05
      and both S3 halves p<0.05 on P1 and R2 worst-case p<0.05 and the LB control passes;
  + VOWEL_CLASSES_NOT_DETECTED  appended if S1 (within-series null) p>=0.05;
  otherwise UNDERPOWERED_OR_NULL (or CONTROL_FAILED if LB does not pass).

Claim ceiling. Script-level only. A positive result says the transferred
CONSONANT series are not arbitrary relative to Linear A's own alternation
structure, and that Linear A exhibits word-final vowel alternation (morphological
or orthographic -- this test cannot tell the two apart). It assigns no value to
any sign, promotes no reading, changes no baseline, and says nothing about
language affiliation. Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import hashlib
import itertools
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LB_LEXICON = ROOT / "data" / "external" / "zolden" / "lb_lexicon.tsv"
OUT_DIR = ROOT / "reports" / "r687"
OUT_JSON = OUT_DIR / "grid_consistency.json"
OUT_PAIRS = OUT_DIR / "minimal_pairs_la.tsv"
OUT_CONTRIB = OUT_DIR / "consonant_series_contributions.tsv"
OUT_RESULTS = ROOT / "analysis" / "r687_grid_consistency_minimal_pairs_results.txt"

SEED = 68720260901
N_PERM = 10000
LACUNA = "\U0001076B"
HT_SITE = "Haghia Triada"

LA_SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")
LA_PLAIN_RE = re.compile(r"([A-Z]*)([AEIOU])")
LB_WORD_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)+")
LB_PLAIN_RE = re.compile(r"([a-z]*)([aeiou])")

_out_lines: list[str] = []


def w(line: str = "") -> None:
    _out_lines.append(line)
    print(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ----------------------------------------------------------------------------
# corpora
# ----------------------------------------------------------------------------

def load_la():
    """Undamaged, purely syllabic multi-sign word types with token counts and site sets."""
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    counts: collections.Counter[str] = collections.Counter()
    sites: dict[str, set[str]] = collections.defaultdict(set)
    n_records = 0
    for rec in data.values():
        n_records += 1
        tw = rec.get("transliteratedWords") or []
        gw = rec.get("words") or []
        if len(tw) != len(gw):
            continue
        for t, g in zip(tw, gw):
            if "-" not in t:
                continue
            if LACUNA in g or "[" in t or "]" in t or "?" in t or "+" in t:
                continue
            signs = t.split("-")
            if any(not s or not LA_SIGN_RE.fullmatch(s) for s in signs):
                continue
            counts[t] += 1
            sites[t].add(rec.get("site", ""))
    return n_records, counts, sites


def load_lb():
    counts: collections.Counter[str] = collections.Counter()
    with LB_LEXICON.open(encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 2 or not LB_WORD_RE.fullmatch(parts[0]):
                continue
            counts[parts[0]] += int(parts[1])
    return counts


def plain_values(signs, plain_re):
    vals = {}
    for s in signs:
        m = plain_re.fullmatch(s)
        if m:
            vals[s] = (m.group(1), m.group(2))
    return vals


# ----------------------------------------------------------------------------
# minimal pairs
# ----------------------------------------------------------------------------

def minimal_pairs(types):
    """All unordered pairs of distinct word types (same length L>=2) at Hamming distance 1."""
    by_len = collections.defaultdict(list)
    for t in types:
        signs = tuple(t.split("-"))
        by_len[len(signs)].append((t, signs))
    pairs = []
    for L, items in by_len.items():
        if L < 2:
            continue
        for pos in range(L):
            buckets = collections.defaultdict(list)
            for t, signs in items:
                buckets[signs[:pos] + signs[pos + 1:]].append((t, signs))
            for bucket in buckets.values():
                for (ta, sa), (tb, sb) in itertools.combinations(bucket, 2):
                    pairs.append((ta, tb, L, pos, sa[pos], sb[pos]))
    return pairs


class Stratum:
    """A weighted multiset of unordered plain-sign pairs; the permutation statistic
    is sum(weight * [labels agree on consonant (or vowel)])."""

    def __init__(self, name, sign_index):
        self.name = name
        self.sign_index = sign_index
        self.weights: collections.Counter[tuple[int, int]] = collections.Counter()

    def add(self, x, y):
        i, j = self.sign_index[x], self.sign_index[y]
        if i > j:
            i, j = j, i
        self.weights[(i, j)] += 1

    def finalize(self):
        self.items = list(self.weights.items())
        self.n = sum(self.weights.values())

    def score(self, cons_of, vow_of):
        sc = sv = 0
        for (i, j), wt in self.items:
            if cons_of[i] == cons_of[j]:
                sc += wt
            if vow_of[i] == vow_of[j]:
                sv += wt
        return sc, sv


def permutation_test(strata, keys, values, rng, mode="full"):
    """Return per-stratum observed/null statistics.
    mode: full = permute labels among all plain signs; within_vowel = permute only
    among signs sharing a vowel; within_cons = permute only among signs sharing a
    consonant series."""
    cons = [values[k][0] for k in keys]
    vow = [values[k][1] for k in keys]
    obs = {s.name: s.score(cons, vow) for s in strata}
    if mode == "full":
        groups = [list(range(len(keys)))]
    elif mode == "within_vowel":
        g = collections.defaultdict(list)
        for i, v in enumerate(vow):
            g[v].append(i)
        groups = list(g.values())
    elif mode == "within_cons":
        g = collections.defaultdict(list)
        for i, c in enumerate(cons):
            g[c].append(i)
        groups = list(g.values())
    else:
        raise ValueError(mode)
    ge_sc = collections.Counter()
    ge_sv = collections.Counter()
    sum_sc = collections.Counter()
    sum_sv = collections.Counter()
    perm_cons = list(cons)
    perm_vow = list(vow)
    for _ in range(N_PERM):
        for grp in groups:
            if len(grp) < 2:
                continue
            shuffled = list(grp)
            rng.shuffle(shuffled)
            for src, dst in zip(grp, shuffled):
                perm_cons[dst] = cons[src]
                perm_vow[dst] = vow[src]
        for s in strata:
            sc, sv = s.score(perm_cons, perm_vow)
            ge_sc[s.name] += sc >= obs[s.name][0]
            ge_sv[s.name] += sv >= obs[s.name][1]
            sum_sc[s.name] += sc
            sum_sv[s.name] += sv
    out = {}
    for s in strata:
        osc, osv = obs[s.name]
        mean_sc = sum_sc[s.name] / N_PERM
        mean_sv = sum_sv[s.name] / N_PERM
        out[s.name] = {
            "n": s.n,
            "obs_sc": osc,
            "obs_sv": osv,
            "null_mean_sc": mean_sc,
            "null_mean_sv": mean_sv,
            "p_sc": (ge_sc[s.name] + 1) / (N_PERM + 1),
            "p_sv": (ge_sv[s.name] + 1) / (N_PERM + 1),
            "ratio_sc": (osc / mean_sc) if mean_sc else None,
            "ratio_sv": (osv / mean_sv) if mean_sv else None,
        }
    return out


def build_strata(pairs, values, counts, sites=None, name_prefix=""):
    keys = sorted(values)
    idx = {k: i for i, k in enumerate(keys)}
    names = ["all_L2", "final_L2", "all_L3", "final_L3", "freq2_all_L2"]
    if sites is not None:
        names += ["ht_only_all_L2", "nonht_only_all_L2"]
    strata = {n: Stratum(name_prefix + n, idx) for n in names}
    classified = []
    for ta, tb, L, pos, x, y in pairs:
        if x not in values or y not in values:
            classified.append((ta, tb, L, pos, x, y, "UNCLASSIFIABLE"))
            continue
        cx, cy = values[x], values[y]
        if cx[0] == cy[0] and cx[1] == cy[1]:
            cls = "IDENTICAL_LABEL"
        elif cx[0] == cy[0]:
            cls = "SAME_CONSONANT"
        elif cx[1] == cy[1]:
            cls = "SAME_VOWEL"
        else:
            cls = "NEITHER"
        classified.append((ta, tb, L, pos, x, y, cls))
        final = pos == L - 1
        strata["all_L2"].add(x, y)
        if final:
            strata["final_L2"].add(x, y)
        if L >= 3:
            strata["all_L3"].add(x, y)
            if final:
                strata["final_L3"].add(x, y)
        if counts[ta] >= 2 and counts[tb] >= 2:
            strata["freq2_all_L2"].add(x, y)
        if sites is not None:
            sa, sb = sites[ta], sites[tb]
            if sa == {HT_SITE} and sb == {HT_SITE}:
                strata["ht_only_all_L2"].add(x, y)
            elif HT_SITE not in sa and HT_SITE not in sb:
                strata["nonht_only_all_L2"].add(x, y)
    for s in strata.values():
        s.finalize()
    return keys, strata, classified


def leave_one_pair_out(strata_all, keys, values, rng_seed):
    """Worst-case P1 p-value after removing, in turn, each of the five most-contributing
    same-consonant sign pairs (all minimal pairs on that sign pair dropped)."""
    cons = {k: values[k][0] for k in keys}
    contrib = collections.Counter()
    for (i, j), wt in strata_all.items:
        if cons[keys[i]] == cons[keys[j]]:
            contrib[(i, j)] += wt
    worst = None
    for (i, j), _ in contrib.most_common(5):
        s = Stratum("loo", strata_all.sign_index)
        s.weights = collections.Counter({k: v for k, v in strata_all.weights.items() if k != (i, j)})
        s.finalize()
        res = permutation_test([s], keys, values, random.Random(rng_seed), "full")["loo"]
        cand = (res["p_sc"], keys[i], keys[j], res["obs_sc"], res["null_mean_sc"])
        if worst is None or cand[0] > worst[0]:
            worst = cand
    return worst


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def row(label, r, key="sc"):
    obs, mean, p, ratio = r[f"obs_{key}"], r[f"null_mean_{key}"], r[f"p_{key}"], r[f"ratio_{key}"]
    share = obs / r["n"] if r["n"] else float("nan")
    ratio_s = "n/a" if ratio is None else f"{ratio:.2f}"
    return f"  {label:<50} n={r['n']:>5}  obs={obs:>4} ({share:.3f})  null={mean:7.1f}  ratio={ratio_s:>5}  p={p:.4f}"


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R687 -- INTERNAL GRID-CONSISTENCY TEST OF THE TRANSFERRED SYLLABARY VALUES")
    w("=" * 78)
    w()
    w("CLAIM CEILING: script-level consistency of the transferred consonant/vowel")
    w("labels with Linear A's own minimal-pair structure. No sign value, reading,")
    w("baseline, or affiliation claim. Positive control: Linear B (known values).")
    w(f"Seed={SEED}; permutations={N_PERM}; stdlib only; deterministic.")
    w()

    n_records, la_counts, la_sites = load_la()
    la_pairs = minimal_pairs(la_counts)
    la_signs = sorted({s for t in la_counts for s in t.split("-")})
    la_values = plain_values(la_signs, LA_PLAIN_RE)
    la_keys, la_strata, la_classified = build_strata(la_pairs, la_values, la_counts, la_sites, "la_")

    lb_counts = load_lb()
    lb_pairs = minimal_pairs(lb_counts)
    lb_signs = sorted({s for t in lb_counts for s in t.split("-")})
    lb_values = plain_values(lb_signs, LB_PLAIN_RE)
    lb_keys, lb_strata, _ = build_strata(lb_pairs, lb_values, lb_counts, None, "lb_")

    w("CENSUS")
    w(f"  Linear A: records={n_records}; eligible word types={len(la_counts)}; signs={len(la_signs)} "
      f"(plain CV/V with labels={len(la_values)}); minimal pairs={len(la_pairs)}; "
      f"classifiable={la_strata['all_L2'].n}; word-final={la_strata['final_L2'].n}; L>=3={la_strata['all_L3'].n}")
    w(f"  Linear B (control): word types={len(lb_counts)}; signs={len(lb_signs)} (plain={len(lb_values)}); "
      f"minimal pairs={len(lb_pairs)}; classifiable={lb_strata['all_L2'].n}; word-final={lb_strata['final_L2'].n}")
    w()

    la_full = permutation_test(list(la_strata.values()), la_keys, la_values, random.Random(SEED), "full")
    la_wv = permutation_test([la_strata["all_L2"], la_strata["final_L2"]], la_keys, la_values,
                             random.Random(SEED + 1), "within_vowel")
    la_wc = permutation_test([la_strata["all_L2"], la_strata["final_L2"]], la_keys, la_values,
                             random.Random(SEED + 2), "within_cons")
    lb_full = permutation_test([lb_strata["all_L2"], lb_strata["final_L2"], lb_strata["all_L3"], lb_strata["final_L3"]],
                               lb_keys, lb_values, random.Random(SEED + 3), "full")
    lb_wv = permutation_test([lb_strata["all_L2"]], lb_keys, lb_values, random.Random(SEED + 4), "within_vowel")
    lb_wc = permutation_test([lb_strata["all_L2"]], lb_keys, lb_values, random.Random(SEED + 5), "within_cons")
    loo = leave_one_pair_out(la_strata["all_L2"], la_keys, la_values, SEED + 6)

    w("PRIMARY (Linear A, full label-permutation null)")
    w(row("P1 same-consonant, all positions, L>=2", la_full["la_all_L2"]))
    w(row("P2 same-consonant, word-final, L>=2", la_full["la_final_L2"]))
    w()
    w("SECONDARY (Linear A)")
    w(row("S1 same-vowel, all positions (full null)", la_full["la_all_L2"], "sv"))
    w(row("S1 same-vowel, all positions (within-series null)", la_wc["la_all_L2"], "sv"))
    w(row("S1 same-vowel, word-final (within-series null)", la_wc["la_final_L2"], "sv"))
    w(row("S2 same-consonant, all positions, L>=3", la_full["la_all_L3"]))
    w(row("S2 same-consonant, word-final, L>=3", la_full["la_final_L3"]))
    w(row("S3 P1 on HT-only word types", la_full["la_ht_only_all_L2"]))
    w(row("S3 P1 on non-HT-only word types", la_full["la_nonht_only_all_L2"]))
    w(row("S4 P1 under within-vowel-class null", la_wv["la_all_L2"]))
    w(row("S4 P2 under within-vowel-class null", la_wv["la_final_L2"]))
    w()
    w("ROBUSTNESS (Linear A)")
    w(row("R1 P1 restricted to types attested >=2", la_full["la_freq2_all_L2"]))
    w(f"  R2 leave-one-sign-pair-out worst case: drop {loo[1]}~{loo[2]} -> obs={loo[3]} null={loo[4]:.1f} p={loo[0]:.4f}")
    w()
    w("POSITIVE CONTROL (Linear B, known values, identical pipeline)")
    w(row("LB P1 same-consonant, all positions, L>=2", lb_full["lb_all_L2"]))
    w(row("LB P2 same-consonant, word-final, L>=2", lb_full["lb_final_L2"]))
    w(row("LB same-consonant, all positions, L>=3", lb_full["lb_all_L3"]))
    w(row("LB same-vowel, all positions (full null)", lb_full["lb_all_L2"], "sv"))
    w(row("LB same-vowel (within-series null)", lb_wc["lb_all_L2"], "sv"))
    w(row("LB P1 under within-vowel-class null", lb_wv["lb_all_L2"]))
    w()

    # contributions
    cons_of = {k: la_values[k][0] for k in la_keys}
    series = collections.Counter()
    sign_pairs = collections.Counter()
    final_examples = []
    for ta, tb, L, pos, x, y, cls in la_classified:
        if cls == "SAME_CONSONANT":
            series[cons_of[x] or "(vowel-only)"] += 1
            sign_pairs[tuple(sorted((x, y)))] += 1
            if pos == L - 1:
                final_examples.append((ta, tb))
    w("SAME-CONSONANT CONTRIBUTIONS (Linear A, all positions)")
    for c, k in series.most_common():
        w(f"  series {c:<12} {k}")
    w("  top sign pairs: " + ", ".join(f"{a}~{b}:{k}" for (a, b), k in sign_pairs.most_common(8)))
    shown = sorted(final_examples)[:24]
    w(f"  word-final same-consonant word pairs ({len(final_examples)}): "
      + "; ".join(f"{a}/{b}" for a, b in shown) + (" ..." if len(final_examples) > 24 else ""))
    w()

    # verdict
    control_pass = lb_full["lb_all_L2"]["p_sc"] < 0.001 and lb_full["lb_final_L2"]["p_sc"] < 0.001
    p1, p2 = la_full["la_all_L2"]["p_sc"], la_full["la_final_L2"]["p_sc"]
    s3a, s3b = la_full["la_ht_only_all_L2"]["p_sc"], la_full["la_nonht_only_all_L2"]["p_sc"]
    s4 = la_wv["la_all_L2"]["p_sc"]
    s1_within = la_wc["la_all_L2"]["p_sv"]
    if not control_pass:
        verdict = "CONTROL_FAILED"
    elif p1 < 0.025 and p2 < 0.025 and s4 < 0.05 and s3a < 0.05 and s3b < 0.05 and loo[0] < 0.05:
        verdict = "CONSONANT_SERIES_INTERNALLY_SUPPORTED"
        if s1_within >= 0.05:
            verdict += "+VOWEL_CLASSES_NOT_DETECTED"
    else:
        verdict = "UNDERPOWERED_OR_NULL"
    w("VERDICT")
    w(f"  {verdict}")
    w("  Rule: P1<0.025 & P2<0.025 & S4<0.05 & both S3 halves<0.05 & R2<0.05 & LB control (P1,P2<0.001);")
    w("        VOWEL_CLASSES_NOT_DETECTED appended when S1 within-series p>=0.05.")
    w("  Meaning: the transferred consonant series are not arbitrary relative to Linear A's own")
    w("  alternations; word-final vowel alternation exists (morphology vs orthography undecidable here).")
    w("  No sign value is assigned; no reading, baseline, or affiliation claim follows.")
    w()
    hashes = {"corpus": sha256(CORPUS), "lb_lexicon": sha256(LB_LEXICON)}
    w("INPUT HASHES")
    w(f"  corpus: {hashes['corpus']}  data/lineara.xyz/inscriptions.json")
    w(f"  lb_lexicon: {hashes['lb_lexicon']}  data/external/zolden/lb_lexicon.tsv")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_PAIRS, OUT_CONTRIB):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    with OUT_PAIRS.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("word_a\tword_b\tlength\tposition\tsign_a\tsign_b\tclass\tcount_a\tcount_b\n")
        for ta, tb, L, pos, x, y, cls in sorted(la_classified):
            fh.write(f"{ta}\t{tb}\t{L}\t{pos}\t{x}\t{y}\t{cls}\t{la_counts[ta]}\t{la_counts[tb]}\n")
    with OUT_CONTRIB.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("kind\tkey\tsame_consonant_pairs\n")
        for c, k in series.most_common():
            fh.write(f"series\t{c}\t{k}\n")
        for (a, b), k in sign_pairs.most_common():
            fh.write(f"sign_pair\t{a}~{b}\t{k}\n")
    result = {
        "round": "r687",
        "seed": SEED,
        "permutations": N_PERM,
        "census": {
            "la_records": n_records, "la_word_types": len(la_counts), "la_signs": len(la_signs),
            "la_plain_signs": len(la_values), "la_minimal_pairs": len(la_pairs),
            "lb_word_types": len(lb_counts), "lb_signs": len(lb_signs), "lb_plain_signs": len(lb_values),
            "lb_minimal_pairs": len(lb_pairs),
        },
        "la_full_null": la_full, "la_within_vowel_null": la_wv, "la_within_series_null": la_wc,
        "lb_full_null": lb_full, "lb_within_vowel_null": lb_wv, "lb_within_series_null": lb_wc,
        "leave_one_pair_out_worst": {"p_sc": loo[0], "dropped_pair": [loo[1], loo[2]],
                                     "obs_sc": loo[3], "null_mean_sc": loo[4]},
        "contributions": {"series": dict(series),
                          "top_sign_pairs": [[a, b, k] for (a, b), k in sign_pairs.most_common(20)]},
        "control_pass": control_pass,
        "verdict": verdict,
        "input_hashes": hashes,
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out_lines) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
