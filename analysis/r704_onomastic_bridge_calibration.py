"""
R704 -- THE ONOMASTIC BRIDGE CALIBRATED: A PLANTED-LAYER POSITIVE CONTROL, A POSITIONAL NULL, A GREEK REFERENCE
================================================================================================================

Why. R701 showed that the initial two-sign elements of Linear A entry (name-slot)
words recur among Linear B NAME initials more than among Linear B common-word
initials (difference +0.091), beyond a cross-fitted Linear A phonotactic null
(p = 0.0010 / 0.0005). Its registered positive control -- Linear B names split
in half, half A tested against half B -- failed (mean -0.177), and R701 recorded
CONTROL_FAIL. The diagnosis was design: half-B names were compared with ALL
common words (size mismatch), and Greek names are built from Greek words, so a
same-language name layer is barely distinct at the initial level. R701's
registered next steps were a planted-signal calibration and a size-matched
benchmark. R701's verdict stands as recorded; this is a new round with its own
rules, written after a control-side scout that is disclosed below.

Disclosure. Before this file was written, the planted-layer curve and the
size-matched Greek reference were scouted on the CONTROL SIDE ONLY (surrogate
sets from the R701 model and Linear B names; the Linear A observed statistic,
already public from R701, was not re-scored). Scout: planted name layers were
detected at 63% (f = 0.20) and 95% (f = 0.30); planted common-word layers never;
the size-matched Greek half-vs-half reference was +0.021. The pass rules below
do not use a single hand-picked f.

Components (seed fixed; statistic unchanged from R692/R701: share of a set's
initial elements among LB NAME initials minus the share among LB NON-name
initials):
  C1  PLANTED-LAYER POSITIVE CONTROL. Null sets: the R701 F1 surrogate model
      (s1 from the entry-word initial marginal; s2 | s1 from all adjacent sign
      pairs of all LA words, add-0.1 smoothing; attested entry initials
      rejected), |set| = number of attested entry initials. Threshold = 99th
      percentile of N_NULL null sets. False-positive rate = share of a fresh
      N_FPR null sets above it. Planted replicates: a fresh null set in which
      round(f * n) elements, chosen at random, are replaced by initials drawn
      uniformly (without replacement) from the LB NAME initials ('name layer')
      or from the LB NON-name initials ('word layer'); f in F_GRID; R_PLANT
      replicates per f and layer. Pass iff FPR <= 0.02, the name layer reaches
      power >= 0.80 at some f in F_GRID (f80 = the smallest such f), and the
      word layer is 'detected' in <= 5% of replicates at every f.
  C2  EQUIVALENT PLANTED FRACTION of the observed Linear A statistic: f_eq by
      linear interpolation of the mean planted-name statistic over F_GRID
      (f = 0 is the null mean); f-range = the grid values whose planted-name
      5th-95th percentile band contains the observed statistic.
  C3  POSITIONAL NULL (F3, stricter). s1 as in F1; s2 | s1 from the word-INITIAL
      sign pairs of NON-entry Linear A words where s1 has such a record (with
      probability n / (n + 5), n = its count), otherwise from R701's F2
      transition model (non-entry words, all positions, add-0.1 smoothing). No
      entry-word information enters s2. Attested entry initials rejected;
      N_F3 sets; every proposal instrumented by branch.
  C4  SIZE-MATCHED GREEK REFERENCE (descriptive). Ten seeded splits of the LB
      names (>= 3 signs, two plain initial signs) into halves A/B, with a
      random non-name subset N_B of |B| words: difference for half-A initials
      (B names minus N_B); the Linear A initials scored against the same B and
      N_B for a like-for-like comparison.
  C5  EXCLUSIVE-INITIALS DECOMPOSITION (descriptive). Shares of the Linear A
      initials among LB initials that occur ONLY in names vs ONLY in common
      words, with half-A LB names as the reference.

Verdict rule (mechanical):
  CONTROL_FAIL               if C1 fails;
  FORMANT_LINK_CALIBRATED    if C1 passes, R701's F1 and F2 p < 0.01, and F3 p < 0.01;
  POSITIONAL_NULL_EXPLAINS   if C1 passes and F3 p >= 0.05;
  INDETERMINATE              otherwise.

Claim ceiling. A calibrated statement about two sign inventories: the
pipeline's sensitivity, and how large the observed sharing is in units of a
planted layer. No name is identified, no word read, no inheritance direction or
affiliation follows; the LB name list is a dependent digitisation (R679).
Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r701 = _load("r701", "analysis/r701_formant_transfer_crossfit.py")
r692 = r701.r692

OUT_DIR = ROOT / "reports" / "r704"
OUT_JSON = OUT_DIR / "onomastic_bridge_calibration.json"
OUT_TSV = OUT_DIR / "planted_layer_curve.tsv"
OUT_RESULTS = ROOT / "analysis" / "r704_onomastic_bridge_calibration_results.txt"
R701_JSON = ROOT / "reports" / "r701" / "formant_transfer_crossfit.json"
SEED = 70420260923
N_NULL = 2000
N_FPR = 1000
N_F3 = 2000
R_PLANT = 300
F_GRID = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
POS_PRIOR = 5.0
SPLITS = 10

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def pct(xs, q):
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


class PositionalModel:
    """s2 | s1 from word-initial pairs of the given words, backing off to a TransitionModel."""

    def __init__(self, words, backoff, prior):
        self.backoff = backoff
        self.prior = prior
        self.counts = collections.defaultdict(collections.Counter)
        for s in words:
            if len(s) >= 2 and r701.plain(s[0]) and r701.plain(s[1]):
                self.counts[s[0]][s[1]] += 1
        self.totals = {a: sum(c.values()) for a, c in self.counts.items()}

    def sample(self, s1, rng):
        n = self.totals.get(s1, 0)
        if n and rng.random() < n / (n + self.prior):
            keys, wts = zip(*self.counts[s1].items())
            return rng.choices(keys, weights=wts)[0], "positional_initial"
        s2, branch = self.backoff.sample(s1, rng)
        return s2, f"backoff_{branch}"


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R704 -- THE ONOMASTIC BRIDGE CALIBRATED: PLANTED-LAYER CONTROL, POSITIONAL NULL, GREEK REFERENCE")
    w("=" * 78)
    w()
    w("CLAIM CEILING: sensitivity of the pipeline and the size of the observed sharing in units of a planted")
    w("layer; no name identified, no word read, no direction of inheritance or affiliation; LB list dependent (R679).")
    w("DISCLOSURE: the planted curve and the Greek reference were scouted on the control side before this")
    w("file was written (name layer 63% at f=0.20, 95% at f=0.30; word layer 0%; Greek reference +0.021).")
    w(f"Seed={SEED}; null sets={N_NULL} (+{N_FPR} for FPR); planted replicates={R_PLANT} per f and layer; "
      f"F3 sets={N_F3}; stdlib only.")
    w()

    records = r692.load_la_layout()
    lb_lex, lb_names_all = r692.load_lb()
    lb_words = sorted(lb_lex)
    lb_names = sorted(lb_names_all & set(lb_words))
    lb_non = sorted(set(lb_words) - set(lb_names))
    name_set = r701.initials(lb_names)
    non_set = r701.initials(lb_non)
    entry_types = {t for rec in records for t in rec["entries"]}
    all_types = {t for rec in records for t in rec["words"]}
    non_entry_types = all_types - entry_types
    E = r701.initials(entry_types)
    inventory = {s for t in all_types for s in r692.signs_of(t) if r701.plain(s)}
    first = collections.Counter(s[0] for s in (r692.signs_of(t) for t in entry_types) if len(s) >= 3 and r701.plain(s[0]))
    f_keys, f_w = zip(*sorted(first.items()))
    d_obs, sh_n, sh_x = r701.share_diff(E, name_set, non_set)
    pub = json.loads(R701_JSON.read_text(encoding="utf-8"))
    if abs(d_obs - pub["observed"]["difference"]) > 1e-12 or len(E) != pub["census"]["attested_initials"]:
        raise AssertionError("observed statistic does not reproduce R701")
    p_f1, p_f2 = pub["families"]["F1"]["p"], pub["families"]["F2"]["p"]
    w(f"OBSERVED (reproduces R701): {len(E)} attested entry initials; share vs LB names {sh_n:.3f} vs non-names {sh_x:.3f}; "
      f"difference {d_obs:+.3f}; R701 F1 p={p_f1:.4f}, F2 p={p_f2:.4f}")
    w()

    # C1 planted-layer positive control
    f1_model = r701.TransitionModel([r692.signs_of(t) for t in all_types], inventory, r701.ALPHA)
    rng = random.Random(SEED)
    ins = r701.new_instrument()

    def null_set():
        return r701.sample_set(f_keys, f_w, f1_model, len(E), E, rng, ins)

    null = [r701.share_diff(null_set(), name_set, non_set)[0] for _ in range(N_NULL)]
    thr = pct(null, 0.99)
    fpr = sum(1 for _ in range(N_FPR) if r701.share_diff(null_set(), name_set, non_set)[0] > thr) / N_FPR
    pools = {"name": sorted(name_set), "word": sorted(non_set)}
    curve = []
    for f in F_GRID:
        for layer, pool in pools.items():
            ds = []
            for _ in range(R_PLANT):
                s = sorted(null_set())
                rng.shuffle(s)
                k = round(f * len(s))
                kept = set(s[k:])
                cand = [x for x in pool if x not in kept]
                planted = kept | set(rng.sample(cand, k))
                ds.append(r701.share_diff(planted, name_set, non_set)[0])
            curve.append({"f": f, "layer": layer, "mean": sum(ds) / R_PLANT, "p05": pct(ds, 0.05), "p95": pct(ds, 0.95),
                          "power": sum(1 for d in ds if d > thr) / R_PLANT})
    name_curve = [c for c in curve if c["layer"] == "name"]
    word_curve = [c for c in curve if c["layer"] == "word"]
    f80 = next((c["f"] for c in name_curve if c["power"] >= 0.80), None)
    word_max = max(c["power"] for c in word_curve)
    c1_pass = fpr <= 0.02 and f80 is not None and word_max <= 0.05
    w("C1  PLANTED-LAYER POSITIVE CONTROL (R701 F1 surrogates; detection = statistic above the null 99th percentile)")
    w(f"    null mean {sum(null) / N_NULL:+.3f}; threshold (99th) {thr:+.3f}; false-positive rate on {N_FPR} fresh null sets {fpr:.3f}")
    w("    f      name layer: mean  [p05, p95]        power | word layer: mean  power")
    for cn, cw in zip(name_curve, word_curve):
        w(f"    {cn['f']:.2f}   {cn['mean']:+.3f} [{cn['p05']:+.3f}, {cn['p95']:+.3f}]   {cn['power']:.2f} |   {cw['mean']:+.3f}  {cw['power']:.2f}")
    w(f"    f80 (name layer) = {f80}; max word-layer detection = {word_max:.3f} -> control {'PASSES' if c1_pass else 'FAILS'}")
    w()
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("f\tlayer\tmean\tp05\tp95\tpower\n")
        for c in curve:
            fh.write(f"{c['f']}\t{c['layer']}\t{c['mean']:.6f}\t{c['p05']:.6f}\t{c['p95']:.6f}\t{c['power']:.4f}\n")

    # C2 equivalent planted fraction
    pts = [(0.0, sum(null) / N_NULL)] + [(c["f"], c["mean"]) for c in name_curve]
    f_eq = None
    for (fa, ma), (fb, mb) in zip(pts, pts[1:]):
        if ma <= d_obs <= mb and mb > ma:
            f_eq = fa + (d_obs - ma) / (mb - ma) * (fb - fa)
            break
    band = [c["f"] for c in name_curve if c["p05"] <= d_obs <= c["p95"]]
    w("C2  EQUIVALENT PLANTED FRACTION")
    w(f"    the observed {d_obs:+.3f} equals a planted LB-name layer of f_eq = {f_eq:.3f}" if f_eq is not None
      else f"    the observed {d_obs:+.3f} lies outside the planted curve")
    w(f"    grid values whose 5th-95th band contains it: {band}")
    w()

    # C3 positional null
    f2_model = r701.TransitionModel([r692.signs_of(t) for t in non_entry_types], inventory, r701.ALPHA)
    pos_model = PositionalModel([r692.signs_of(t) for t in non_entry_types], f2_model, POS_PRIOR)
    rng3 = random.Random(SEED + 3)
    ins3 = r701.new_instrument()
    f3 = [r701.share_diff(r701.sample_set(f_keys, f_w, pos_model, len(E), E, rng3, ins3), name_set, non_set)[0] for _ in range(N_F3)]
    p_f3 = (sum(1 for d in f3 if d >= d_obs) + 1) / (N_F3 + 1)
    acc = ins3["accepted"]
    tot = sum(acc.values())
    w("C3  POSITIONAL NULL F3 (s2 from word-initial pairs of NON-entry words; back-off to R701 F2)")
    w(f"    surrogate mean {sum(f3) / N_F3:+.3f} (95th {pct(f3, 0.95):+.3f}, 99th {pct(f3, 0.99):+.3f}); P(surrogate >= observed) = {p_f3:.4f}")
    w("    accepted proposals by branch: " + ", ".join(f"{k} {v} ({v / tot:.1%})" for k, v in sorted(acc.items()))
      + f"; sets complete {ins3['sets'] - ins3['incomplete_sets']}/{ins3['sets']}")
    w()

    # C4 size-matched Greek reference
    long_names = [n for n in lb_names if len(r692.signs_of(n)) >= 3 and r701.plain(r692.signs_of(n)[0]) and r701.plain(r692.signs_of(n)[1])]
    long_non = [n for n in lb_non if len(r692.signs_of(n)) >= 3 and r701.plain(r692.signs_of(n)[0]) and r701.plain(r692.signs_of(n)[1])]
    rng4 = random.Random(SEED + 4)
    ref = []
    for split in range(SPLITS):
        nm = list(long_names)
        rng4.shuffle(nm)
        half = len(nm) // 2
        A, B = nm[:half], nm[half:]
        nn = list(long_non)
        rng4.shuffle(nn)
        NB = nn[:len(B)]
        EB, EN = r701.initials(B), r701.initials(NB)
        dA = r701.share_diff(r701.initials(A), EB, EN)[0]
        dLA = r701.share_diff(E, EB, EN)[0]
        ref.append({"split": split, "greek_half_a": dA, "linear_a": dLA, "b_initials": len(EB), "nb_initials": len(EN)})
    g_mean = sum(r["greek_half_a"] for r in ref) / SPLITS
    la_mean = sum(r["linear_a"] for r in ref) / SPLITS
    w("C4  SIZE-MATCHED GREEK REFERENCE (half-B LB names vs a size-matched non-name set; 10 splits)")
    w(f"    Greek names (half A) favour other Greek names over Greek words by {g_mean:+.3f}; "
      f"Linear A initials against the same sets: {la_mean:+.3f}")
    w(f"    Linear A exceeds the Greek reference in {sum(1 for r in ref if r['linear_a'] > r['greek_half_a'])}/{SPLITS} splits")
    w()

    # C5 exclusive-initials decomposition
    name_only, word_only = name_set - non_set, non_set - name_set
    la_no = sum(1 for e in E if e in name_only) / len(E)
    la_wo = sum(1 for e in E if e in word_only) / len(E)
    rngs = random.Random(SEED + 5)
    g_no, g_wo = [], []
    for _ in range(SPLITS):
        nm = list(long_names)
        rngs.shuffle(nm)
        half = len(nm) // 2
        A, B = nm[:half], nm[half:]
        nb_only = r701.initials(B) - non_set
        wo = non_set - r701.initials(B)
        EA = r701.initials(A)
        g_no.append(sum(1 for e in EA if e in nb_only) / len(EA))
        g_wo.append(sum(1 for e in EA if e in wo) / len(EA))
    w("C5  EXCLUSIVE-INITIALS DECOMPOSITION")
    w(f"    LB initials only in names: {len(name_only)}; only in common words: {len(word_only)}; in both: {len(name_set & non_set)}")
    w(f"    Linear A initials in name-only {la_no:.3f} vs word-only {la_wo:.3f} (difference {la_no - la_wo:+.3f})")
    w(f"    reference, half-A Greek names against half-B name-only / word-only initials: {sum(g_no) / SPLITS:.3f} vs "
      f"{sum(g_wo) / SPLITS:.3f} (difference {(sum(g_no) - sum(g_wo)) / SPLITS:+.3f})")
    w()

    if not c1_pass:
        verdict = "CONTROL_FAIL"
    elif p_f1 < 0.01 and p_f2 < 0.01 and p_f3 < 0.01:
        verdict = "FORMANT_LINK_CALIBRATED"
    elif p_f3 >= 0.05:
        verdict = "POSITIONAL_NULL_EXPLAINS"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: C1 passes iff FPR <= 0.02 [{fpr:.3f}], f80 exists [{f80}], word layer <= 0.05 at every f [{word_max:.3f}];")
    w(f"        CALIBRATED iff F1, F2, F3 all p < 0.01 [{p_f1:.4f}, {p_f2:.4f}, {p_f3:.4f}]; POSITIONAL_NULL_EXPLAINS iff F3 p >= 0.05.")
    w("  R701's CONTROL_FAIL stays on record; this round supplies the control R701 registered as its next step.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON),
              "lb_names": r692.r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r704", "seed": SEED, "observed": {"difference": d_obs, "share_names": sh_n, "share_non": sh_x, "initials": len(E)},
              "r701_p": {"F1": p_f1, "F2": p_f2},
              "c1": {"null_mean": sum(null) / N_NULL, "threshold_99": thr, "fpr": fpr, "curve": curve, "f80": f80,
                     "word_layer_max_detection": word_max, "pass": c1_pass, "instrument": r701.instrument_json(ins)},
              "c2": {"f_eq": f_eq, "band": band},
              "c3": {"mean": sum(f3) / N_F3, "p95": pct(f3, 0.95), "p99": pct(f3, 0.99), "p": p_f3, "instrument": r701.instrument_json(ins3)},
              "c4": {"splits": ref, "greek_mean": g_mean, "linear_a_mean": la_mean},
              "c5": {"name_only_initials": len(name_only), "word_only_initials": len(word_only), "la_name_only": la_no,
                     "la_word_only": la_wo, "greek_name_only": sum(g_no) / SPLITS, "greek_word_only": sum(g_wo) / SPLITS},
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
