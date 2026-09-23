"""
R706 -- GENRE-MATCHED CONTROLS FOR THE TYPOLOGY CONTRASTS (R692 Q6, R705): POST-HOC DIAGNOSTICS
===============================================================================================

Why. The Linear A lexicon is about nine-tenths personal names in lists; the
Linear B lexicon used as comparator spans every genre. Any Linear A / Linear B
typology contrast can therefore confuse language with genre. After R705 was
scored (UNDERPOWERED; Linear A's right tilt +0.116, p = 0.080), this round
splits Linear B into NAMES and NON-NAMES (the name-slot table of R692; a
dependent digitisation, R679) and re-runs the two contrasts on each half:

  D1  R705's edge-addition direction (length-matched Markov null, N_SURR
      surrogate lexicons) on Linear B names only and non-names only.
  D2  R692 Q6's directional conditional entropy, H(final | penult) minus
      H(initial | second), with R692's within-word shuffle null, on Linear B
      names, Linear B non-names, Linear A name-slot (entry) types and Linear A
      non-entry types.
  D3  Power of D2 at Linear A's name-slot size: N_POWER random subsets of the
      Linear B names, each the size of the Linear A name-slot set, each with
      SHUF_POWER shuffles; detection = p_less <= 0.01.

Status. POST-HOC DIAGNOSTICS: designed after R705's result, run once, reported
in full. They do not change any registered verdict (R692 Q6 NOT_DETECTED for a
Linear A signature, R705 UNDERPOWERED). They change the interpretation, and the
labels below say how:
  Q6_GENRE_ROBUST     if Linear B names show the Q6 signature (p_less < 0.01),
                      D3 power >= 0.80, and Linear A name-slot types show none
                      (p_less >= 0.01): the Q6 contrast survives a
                      names-against-names comparison with a positive control;
  Q6_GENRE_CONFOUNDED if Linear B names show no signature;
  Q6_UNRESOLVED       otherwise.
  R705_GENRE_LIMITED  if Linear B non-names show the right-edge bias (p_right
                      < 0.01) but Linear B names do not: the direction test
                      measures common vocabulary, which Linear A barely attests;
  R705_GENRE_ROBUST   if Linear B names show it too.

Claim ceiling. Typological properties of attested lexicons by genre; no value,
reading, affix function or affiliation. Standard library only; deterministic.
"""
from __future__ import annotations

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


r705 = _load("r705", "analysis/r705_edge_addition_direction.py")
r692 = r705.r692

OUT_DIR = ROOT / "reports" / "r706"
OUT_JSON = OUT_DIR / "genre_matched_typology.json"
OUT_RESULTS = ROOT / "analysis" / "r706_genre_matched_typology_results.txt"
SEED = 70620260923
N_SURR = 300
N_POWER = 30
SHUF_POWER = 199

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R706 -- GENRE-MATCHED CONTROLS FOR THE TYPOLOGY CONTRASTS (R692 Q6, R705): POST-HOC DIAGNOSTICS")
    w("=" * 78)
    w()
    w("STATUS: post-hoc diagnostics, designed after R705 was scored; no registered verdict changes.")
    w("CLAIM CEILING: typological properties of attested lexicons by genre; no value, reading, affix function or affiliation.")
    w(f"Seed={SEED}; D1 surrogates={N_SURR}; D2 shuffles={r692.N_PERM_SHUFFLE}; D3 {N_POWER} subsets x {SHUF_POWER} shuffles; stdlib only.")
    w()
    lex, names = r692.load_lb()
    lb_words = sorted(lex)
    lb_names = [tuple(r692.signs_of(x)) for x in lb_words if x in names]
    lb_non = [tuple(r692.signs_of(x)) for x in lb_words if x not in names]
    records = r692.load_la_layout()
    entry = sorted({t for rec in records for t in rec["entries"]})
    entry_set = set(entry)
    allw = sorted({t for rec in records for t in rec["words"]})
    la_entry = [r692.signs_of(t) for t in entry]
    la_non = [r692.signs_of(t) for t in allw if t not in entry_set]

    rng = random.Random(SEED)
    d1 = {}
    w(f"D1  R705 EDGE-ADDITION DIRECTION BY GENRE (length-matched Markov null, {N_SURR} surrogate lexicons)")
    for label, L in (("LB names", sorted(lb_names)), ("LB non-names", sorted(lb_non))):
        res = r705.score(L, "primary", N_SURR, rng)
        lc, rc = r705.added_signs(L)
        d1[label] = {"types": len(L), **res, "added_right": rc.most_common(8), "added_left": lc.most_common(8)}
        w(f"    {label:<13} {len(L):>5} types: L {res['left']:>4} R {res['right']:>4}; obs/null L {res['left_obs_over_null']:.2f} "
          f"R {res['right_obs_over_null']:.2f}; delta rho {res['delta']:+.3f}; p_right {res['p_right']:.4f}")
        w(f"                  added right: {', '.join(f'{s} {c}' for s, c in rc.most_common(8))}")
    r705_json = json.loads((ROOT / "reports" / "r705" / "edge_addition_direction.json").read_text(encoding="utf-8"))
    la_r705 = r705_json["results"]["LA"]["primary"]
    w(f"    (R705, Linear A all types: delta rho {la_r705['delta']:+.3f}; p_right {la_r705['p_right']:.4f})")
    w()

    d2 = {}
    w(f"D2  R692 Q6 DIRECTIONAL ENTROPY BY GENRE (within-word shuffle null, {r692.N_PERM_SHUFFLE} shuffles)")
    for i, (label, W) in enumerate((("LB names", [list(x) for x in lb_names]), ("LB non-names", [list(x) for x in lb_non]),
                                     ("LA name-slot types", la_entry), ("LA non-entry types", la_non))):
        r = r692.shuffle_probes(W, random.Random(SEED + 10 + i), label)
        e = r["entropy"]
        d2[label] = {"words": r["words"], **e}
        w(f"    {label:<19} words {r['words']:>5}: H(final|penult) {e['h_final_given_penult']:.3f}, H(initial|second) "
          f"{e['h_initial_given_second']:.3f}; asymmetry {e['asymmetry_final_minus_initial']:+.3f} "
          f"(null {e['null_mean_asymmetry']:+.3f}; p_less {e['p_less']:.4f})")
    w()

    saved = r692.N_PERM_SHUFFLE
    r692.N_PERM_SHUFFLE = SHUF_POWER
    size = d2["LA name-slot types"]["words"]
    pool = [list(x) for x in lb_names if len(x) >= 2]
    rng3 = random.Random(SEED + 3)
    det, asyms = 0, []
    for i in range(N_POWER):
        sub = rng3.sample(pool, size)
        e = r692.shuffle_probes(sub, random.Random(SEED + 100 + i), "LB names subset")["entropy"]
        asyms.append(e["asymmetry_final_minus_initial"])
        det += e["p_less"] <= 0.01
    r692.N_PERM_SHUFFLE = saved
    asyms.sort()
    power = det / N_POWER
    la_asym = d2["LA name-slot types"]["asymmetry_final_minus_initial"]
    w(f"D3  POWER AT LINEAR A'S NAME-SLOT SIZE ({size} words): Linear B name subsets detect the signature in {det}/{N_POWER} = {power:.2f}; "
      f"asymmetry median {asyms[N_POWER // 2]:+.3f} (range {asyms[0]:+.3f} to {asyms[-1]:+.3f}); Linear A name-slot types {la_asym:+.3f}")
    w()

    lbn, lan = d2["LB names"], d2["LA name-slot types"]
    if lbn["p_less"] >= 0.01:
        q6 = "Q6_GENRE_CONFOUNDED"
    elif power >= 0.80 and lan["p_less"] >= 0.01:
        q6 = "Q6_GENRE_ROBUST"
    else:
        q6 = "Q6_UNRESOLVED"
    if d1["LB non-names"]["p_right"] < 0.01 and d1["LB names"]["p_right"] >= 0.01:
        r705_label = "R705_GENRE_LIMITED"
    elif d1["LB names"]["p_right"] < 0.01:
        r705_label = "R705_GENRE_ROBUST"
    else:
        r705_label = "R705_UNRESOLVED"
    w("LABELS (post hoc; interpretation only)")
    w(f"  {q6}: LB names p_less {lbn['p_less']:.4f}; D3 power {power:.2f}; LA name-slot p_less {lan['p_less']:.4f}")
    w(f"  {r705_label}: LB non-names p_right {d1['LB non-names']['p_right']:.4f}; LB names p_right {d1['LB names']['p_right']:.4f}")
    w("  Registered verdicts unchanged: R692 Q6 (no Linear A signature) and R705 UNDERPOWERED.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON),
              "lb_names": r692.r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    out = {"round": "r706", "status": "POST_HOC_DIAGNOSTIC", "seed": SEED, "d1_edge_direction": d1, "d2_entropy": d2,
           "d3_power": {"size": size, "subsets": N_POWER, "shuffles": SHUF_POWER, "detected": det, "power": power,
                        "asymmetries_sorted": asyms, "la_name_slot_asymmetry": la_asym},
           "labels": {"q6": q6, "r705": r705_label}, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
