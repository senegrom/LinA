"""
R707 -- THE REMAINING LINEAR A / LINEAR B CONTRASTS, GENRE-MATCHED: R690'S VOWEL-OPPOSITION SIGNATURE AND R687'S BENCHMARK
=========================================================================================================================

Why. R706 adopted a rule: Linear A / Linear B typology compares Linear A
name-slot words with Linear B NAMES, because the Linear A lexicon is about
nine-tenths names in lists while the Linear B comparator spans every genre.
Two earlier contrasts used the whole Linear B lexicon as reference:
  R690  word-final same-consonant alternations: Linear A's vowel oppositions
        are flat (G p = 0.65, 34 pairs) while Linear B's are sharply structured
        (A~O; p = 0.0001) -> ORTHOGRAPHIC_VARIATION_FAVOURED for Linear A;
  R687  Linear A's minimal pairs keep the consonant series 1.85x (word-final
        2.02x) against Linear B's own 1.70x / 1.80x.
If Greek NAMES lacked the structured final oppositions, R690's contrast would
be genre, not language. This round re-runs both on Linear B names (the R692
name-slot table; a dependent digitisation, R679), with R690's and R687's own
functions, before any Linear B name statistic of this kind has been looked at.

Design (pre-registered):
  0  REPRODUCE R690's four published strata exactly (same functions, seeds and
     stratum groupings). Any mismatch -> REPRODUCTION_FAIL.
  G1 GENRE-MATCHED CONTROL. Minimal pairs among Linear B NAME types; word-final
     same-consonant pairs; R690's within-series vowel-label permutation null
     (N_PERM permutations). Pass iff n >= 30 and p(G) < 0.001 (R690's S2).
  G2 POWER AT LINEAR A'S SIZE. R690's lb_strength_power with the Linear B NAME
     word-final opposition distribution, at Linear A's 34 pairs, against the
     Linear A null's 95th percentile of concentration. Pass iff >= 0.80.
  D  Descriptive: Linear B non-names; Linear A name-slot (entry) types only;
     R687's full-null consonant-series ratios on Linear B names (all and
     word-final minimal pairs), set beside Linear A's and all of Linear B's.
Verdict (mechanical):
  REPRODUCTION_FAIL        step 0 fails;
  R690_GENRE_CONFOUNDED    G1 fails (Greek names show no structured final oppositions);
  R690_GENRE_ROBUST        G1 and G2 pass;
  R690_GENRE_UNDERPOWERED  G1 passes, G2 fails.

Claim ceiling. Script-level statements about which vowel oppositions word-final
alternations prefer, by genre. No case, number, gender, function, value,
reading or affiliation. Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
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


r690 = _load("r690", "analysis/r690_vowel_opposition_signature.py")
r687 = r690.r687
r692 = _load("r692", "analysis/r692_language_typology_probes.py")

OUT_DIR = ROOT / "reports" / "r707"
OUT_JSON = OUT_DIR / "genre_matched_vowel_oppositions.json"
OUT_RESULTS = ROOT / "analysis" / "r707_genre_matched_vowel_oppositions_results.txt"
R690_JSON = ROOT / "reports" / "r690" / "vowel_opposition_signature.json"
R687_JSON = ROOT / "reports" / "r687" / "grid_consistency.json"
SEED = 70720260923

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def same(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)
    return a == b


def table(name, res):
    w(f"  {name} (n={res['n_pairs']}): " + ", ".join(f"{k} {v}" for k, v in res["observed"].items() if v))
    w(f"      G={res['g_obs']:.2f} p(G)={res['p_g']:.4f}; concentration(top2) {res['concentration_top2']:.3f} "
      f"(null {res['concentration_null_mean']:.3f}, 95th {res['concentration_null_p95']:.3f})")


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R707 -- THE REMAINING LINEAR A / LINEAR B CONTRASTS, GENRE-MATCHED (R690, R687)")
    w("=" * 78)
    w()
    w("CLAIM CEILING: which vowel oppositions word-final alternations prefer, by genre; no case, number,")
    w("gender, function, value, reading or affiliation. LB name list: dependent digitisation (R679).")
    w(f"Seed={SEED}; permutations={r690.N_PERM}; R690/R687 functions imported unchanged; stdlib only.")
    w()

    # --- step 0: reproduce R690 exactly
    _, la_counts, _ = r687.load_la()
    la_pairs = r687.minimal_pairs(la_counts)
    la_values = r687.plain_values(sorted({s for t in la_counts for s in t.split("-")}), r687.LA_PLAIN_RE)
    lb_counts = r687.load_lb()
    lb_pairs = r687.minimal_pairs(lb_counts)
    lb_values = r687.plain_values(sorted({s for t in lb_counts for s in t.split("-")}), r687.LB_PLAIN_RE)
    la_strata = {"la_final": r690.same_consonant_pairs(la_pairs, la_values, True),
                 "la_nonfinal": r690.same_consonant_pairs(la_pairs, la_values, False)}
    lb_strata = {"lb_final": r690.same_consonant_pairs(lb_pairs, lb_values, True),
                 "lb_nonfinal": r690.same_consonant_pairs(lb_pairs, lb_values, False)}
    la_res = r690.within_series_null(la_strata, la_values, random.Random(r690.SEED))
    lb_res = r690.within_series_null(lb_strata, lb_values, random.Random(r690.SEED + 1))
    pub = json.loads(R690_JSON.read_text(encoding="utf-8"))
    bad = []
    for side, res in (("linear_a", la_res), ("linear_b", lb_res)):
        for s, r in res.items():
            for f in ("n_pairs", "g_obs", "p_g", "concentration_top2", "concentration_null_p95"):
                if not same(r[f], pub[side][s][f]):
                    bad.append(f"{s}.{f}: {r[f]!r} != {pub[side][s][f]!r}")
    w("STEP 0 -- REPRODUCTION OF R690: " + ("exact (4 strata)" if not bad else "FAILED: " + "; ".join(bad)))
    w()

    # --- genre split of Linear B
    _, names_upper = r692.load_lb()
    names = {n.lower() for n in names_upper}
    lb_name_counts = collections.Counter({t: c for t, c in lb_counts.items() if t in names})
    lb_non_counts = collections.Counter({t: c for t, c in lb_counts.items() if t not in names})
    lbn_pairs = r687.minimal_pairs(lb_name_counts)
    lbx_pairs = r687.minimal_pairs(lb_non_counts)
    g_strata = {"lb_names_final": r690.same_consonant_pairs(lbn_pairs, lb_values, True),
                "lb_names_nonfinal": r690.same_consonant_pairs(lbn_pairs, lb_values, False)}
    x_strata = {"lb_nonnames_final": r690.same_consonant_pairs(lbx_pairs, lb_values, True),
                "lb_nonnames_nonfinal": r690.same_consonant_pairs(lbx_pairs, lb_values, False)}
    g_res = r690.within_series_null(g_strata, lb_values, random.Random(SEED))
    x_res = r690.within_series_null(x_strata, lb_values, random.Random(SEED + 1))
    # Linear A name-slot types only (descriptive)
    entry = {t for rec in r692.load_la_layout() for t in rec["entries"]}
    la_entry_counts = collections.Counter({t: c for t, c in la_counts.items() if t in entry})
    lae_pairs = r687.minimal_pairs(la_entry_counts)
    e_strata = {"la_name_slot_final": r690.same_consonant_pairs(lae_pairs, la_values, True)}
    e_res = r690.within_series_null(e_strata, la_values, random.Random(SEED + 2))

    w(f"LEXICONS: Linear B names {len(lb_name_counts)} types, non-names {len(lb_non_counts)}; Linear A all {len(la_counts)}, "
      f"name-slot {len(la_entry_counts)}")
    w("WORD-FINAL AND NON-FINAL SAME-CONSONANT OPPOSITIONS (R690 within-series null)")
    table("Linear A, all types, final [R690]", la_res["la_final"])
    table("Linear A, name-slot types, final", e_res["la_name_slot_final"])
    table("Linear B, all types, final [R690]", lb_res["lb_final"])
    table("Linear B NAMES, final", g_res["lb_names_final"])
    table("Linear B NAMES, non-final", g_res["lb_names_nonfinal"])
    table("Linear B non-names, final", x_res["lb_nonnames_final"])
    w()

    g1_n = g_res["lb_names_final"]["n_pairs"]
    g1 = g1_n >= 30 and g_res["lb_names_final"]["p_g"] < 0.001
    n_la = la_res["la_final"]["n_pairs"]
    crit = la_res["la_final"]["concentration_null_p95"]
    g2_power = r690.lb_strength_power(g_res["lb_names_final"]["observed"], n_la, crit, random.Random(SEED + 3))
    g2_all = pub["post_hoc_power_lb_strength"]
    g2 = g2_power >= 0.80
    w(f"G1  Linear B names, word-final: n={g1_n}, p(G)={g_res['lb_names_final']['p_g']:.4f} -> {'PASS' if g1 else 'FAIL'} "
      f"(threshold p < 0.001, n >= 30)")
    w(f"G2  power at Linear A's {n_la} pairs against its null 95th percentile {crit:.3f}: Linear B names {g2_power:.3f} "
      f"(all of Linear B, R690: {g2_all:.3f}) -> {'PASS' if g2 else 'FAIL'} (threshold 0.80)")
    w()

    # --- R687 benchmark on Linear B names (descriptive)
    keys, strata, _ = r687.build_strata(lbn_pairs, lb_values, lb_name_counts, None, "lbn_")
    bench = r687.permutation_test([strata["all_L2"], strata["final_L2"]], keys, lb_values, random.Random(SEED + 4), "full")
    r687_pub = json.loads(R687_JSON.read_text(encoding="utf-8"))
    la_all, la_fin = r687_pub["la_full_null"]["la_all_L2"], r687_pub["la_full_null"]["la_final_L2"]
    lb_all, lb_fin = r687_pub["lb_full_null"]["lb_all_L2"], r687_pub["lb_full_null"]["lb_final_L2"]
    b_all, b_fin = bench["lbn_all_L2"], bench["lbn_final_L2"]
    w("R687 BENCHMARK (consonant-series agreement of minimal pairs, full label-permutation null; descriptive)")
    w(f"    Linear A (R687):        all {la_all['ratio_sc']:.2f}x (n={la_all['n']}), word-final {la_fin['ratio_sc']:.2f}x (n={la_fin['n']})")
    w(f"    Linear B all (R687):    all {lb_all['ratio_sc']:.2f}x (n={lb_all['n']}), word-final {lb_fin['ratio_sc']:.2f}x (n={lb_fin['n']})")
    w(f"    Linear B NAMES:         all {b_all['ratio_sc']:.2f}x (n={b_all['n']}, p={b_all['p_sc']:.4f}), "
      f"word-final {b_fin['ratio_sc']:.2f}x (n={b_fin['n']}, p={b_fin['p_sc']:.4f})")
    w()

    if bad:
        verdict = "REPRODUCTION_FAIL"
    elif not g1:
        verdict = "R690_GENRE_CONFOUNDED"
    elif g2:
        verdict = "R690_GENRE_ROBUST"
    else:
        verdict = "R690_GENRE_UNDERPOWERED"
    w("VERDICT")
    w(f"  {verdict}")
    w("  rule: REPRODUCTION_FAIL if R690 does not reproduce; CONFOUNDED if Greek names show no structured final")
    w("        oppositions (G1); ROBUST if they do and Linear A's size could detect them (G2 >= 0.80); else UNDERPOWERED.")
    w()
    hashes = {"corpus": r687.sha256(r687.CORPUS), "lb_lexicon": r687.sha256(r687.LB_LEXICON), "lb_names": r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    out = {"round": "r707", "seed": SEED, "permutations": r690.N_PERM, "reproduction": {"ok": not bad, "mismatches": bad},
           "strata": {"la_final": la_res["la_final"], "la_name_slot_final": e_res["la_name_slot_final"], "lb_final": lb_res["lb_final"],
                      "lb_names_final": g_res["lb_names_final"], "lb_names_nonfinal": g_res["lb_names_nonfinal"],
                      "lb_nonnames_final": x_res["lb_nonnames_final"], "lb_nonnames_nonfinal": x_res["lb_nonnames_nonfinal"]},
           "g1": {"n": g1_n, "p_g": g_res["lb_names_final"]["p_g"], "pass": g1},
           "g2": {"power_lb_names": g2_power, "power_lb_all_r690": g2_all, "n_la": n_la, "crit": crit, "pass": g2},
           "r687_benchmark": {"la_all": la_all["ratio_sc"], "la_final": la_fin["ratio_sc"], "lb_all": lb_all["ratio_sc"],
                              "lb_final": lb_fin["ratio_sc"], "lb_names_all": b_all, "lb_names_final": b_fin},
           "lexicons": {"lb_names": len(lb_name_counts), "lb_non_names": len(lb_non_counts), "la_all": len(la_counts),
                        "la_name_slot": len(la_entry_counts)},
           "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
