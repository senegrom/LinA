"""
R702 -- THE ZAKROS SUPPORT MISTAG RE-ENTERED R692 / R695 / R696: CORRECTED RE-RUNS
==================================================================================

Found while reading the whole corpus end to end (2026-09-22). lineara.xyz tags
the Kato Zakros tablets ZA 1 - ZA 33 (44 records) and three Zakros clay vessels
(ZAZb3, ZAZb34, ZAZb39) as 'Stone vessel'. R529 found the mistag, R534 gated
Zakros by inscription series, and R617 / R654 adopted a 53-change metadata
overlay (analysis/r654_consensus_translation_data.py, METADATA_CHANGES).

R692's layout loader (analysis/r692_language_typology_probes.py, load_la_layout)
read the RAW support field, so:
  (i)   R692 Q5 (register sub-inventory) counted the 44 Zakros account tablets
        as LIBATION texts (rule: support == 'Stone vessel' or 'Za' in the id);
  (ii)  R695, which reuses the loader, inherited (i);
  (iii) R692 Q2 (phonological ordering of list entries) excluded the Zakros
        tablets from its tablet population (rule: support == 'Tablet');
  (iv)  R696 T4 (a descriptive replication on non-tablet words) excluded the
        Zakros clay vessels (rule: support not in {'Tablet', 'Stone vessel'}).
R692 Q1/Q3/Q4/Q6, R693, R694, R697-R699 and R701 never read the support or
register fields (they use entry / non-entry / all words), so they are not
affected; R700 renders from the frozen R573 labels, which carry the correction.

Design (pre-registered, mechanical):
  1. REPRODUCE the published numbers with the raw metadata: same code (the
     rounds' own functions), same seeds, same permutation counts. Any mismatch
     against the committed JSON -> verdict REPRODUCTION_FAIL, nothing else scored.
  2. CORRECT: apply the adopted R654 overlay (all 53 changes; each change's
     'before' value must equal the raw field), recompute register and tablet
     status with R692's own rule, and rerun Q2, Q5, R695 T1-T3 and R696 T4 with
     the original seeds and permutation counts.
  3. SCORE each corrected statistic with its round's ORIGINAL verdict rule:
       R692 Q2/Q5  DETECTED iff p < 0.01 (gates: >= 30 tablets / >= 25 libation-only types);
       R695        ROBUST iff T1-T3 all p < 0.01; NOT_ROBUST iff any p >= 0.05;
                   INDETERMINATE otherwise; UNDERPOWERED below 20 libation families;
       R696 T4     descriptive (it never entered R696's verdict).
Round verdict: CORRECTED_VERDICTS_UNCHANGED if every verdict-bearing label keeps
its value, else CORRECTED_VERDICTS_CHANGED with the list of changes.

Claim ceiling. A data-hygiene correction: it adds no claim about the language,
and the original rounds' claim ceilings apply unchanged to the corrected numbers.
Standard library only; deterministic (the original seeds).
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
    sys.modules[name] = mod  # dataclass modules need registration before exec
    spec.loader.exec_module(mod)
    return mod


r692 = _load("r692", "analysis/r692_language_typology_probes.py")
r695 = _load("r695", "analysis/r695_register_subinventory_collapsed.py")
r696 = _load("r696", "analysis/r696_onomastic_stem_equations.py")
r654d = _load("r654_consensus_translation_data", "analysis/r654_consensus_translation_data.py")

OUT_DIR = ROOT / "reports" / "r702"
OUT_JSON = OUT_DIR / "zakros_mistag_correction.json"
OUT_TSV = OUT_DIR / "register_changes.tsv"
OUT_RESULTS = ROOT / "analysis" / "r702_zakros_mistag_correction_results.txt"
PUBLISHED = {
    "r692": ROOT / "reports" / "r692" / "typology_probes.json",
    "r695": ROOT / "reports" / "r695" / "register_subinventory_collapsed.json",
    "r696": ROOT / "reports" / "r696" / "stem_equations.json",
}
ALPHA = 0.01

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


# ----------------------------------------------------------------------------
# metadata
# ----------------------------------------------------------------------------

def register_of(key: str, support: str) -> str:
    """R692's own rule (load_la_layout), applied to whatever support value it is given."""
    return "LIBATION" if (support == "Stone vessel" or "Za" in key) else ("ADMIN" if support == "Tablet" else "OTHER")


def apply_overlay(records: list[dict], changes: dict) -> tuple[list[dict], list[dict]]:
    corrected, log = [], []
    for rec in records:
        new = dict(rec)
        if rec["id"] in changes:
            before, after, reason = changes[rec["id"]]
            if rec["support"] != before:
                raise AssertionError(f"overlay 'before' mismatch for {rec['id']}: raw={rec['support']!r} overlay={before!r}")
            new["support"] = after
            new["register"] = register_of(rec["id"], after)
            if rec["register"] != register_of(rec["id"], rec["support"]):
                raise AssertionError(f"raw register of {rec['id']} does not follow R692's rule")
            log.append({"id": rec["id"], "support_raw": before, "support_corrected": after, "reason": reason,
                        "register_raw": rec["register"], "register_corrected": new["register"],
                        "words": len(rec["words"]), "entries": len(rec["entries"])})
        corrected.append(new)
    return corrected, log


def load_la_layout_corrected() -> list[dict]:
    """R692's layout with the adopted R654 support overlay applied; use this for any support- or register-gated work."""
    corrected, _ = apply_overlay(r692.load_la_layout(), dict(r654d.METADATA_CHANGES))
    return corrected


# ----------------------------------------------------------------------------
# the affected computations, each through its round's own functions and seeds
# ----------------------------------------------------------------------------

def run_q2(records):
    return r692.ordering_probe(records, random.Random(r692.SEED + 3))


def run_q5(records):
    return r692.register_probe(records, random.Random(r692.SEED + 6))


def run_r695(records):
    counts = collections.Counter()
    lib, adm = set(), set()
    for rec in records:
        for t in rec["words"]:
            counts[t] += 1
        if rec["register"] == "LIBATION":
            lib.update(rec["words"])
        elif rec["register"] == "ADMIN":
            adm.update(rec["words"])
    both = lib & adm
    lib_only, adm_only = lib - both, adm - both
    fam_lib = r695.families(sorted(lib_only), counts)
    fam_adm = r695.families(sorted(adm_only), counts)
    reps = [rep for rep, _ in fam_lib] + [rep for rep, _ in fam_adm]
    labels = [1] * len(fam_lib) + [0] * len(fam_adm)
    signs = r695.r692.signs_of
    t1 = r695.perm_test(reps, labels, lambda r: collections.Counter(signs(r)), random.Random(r695.SEED + 1))
    t2 = r695.perm_test(reps, labels, lambda r: collections.Counter(set(signs(r))), random.Random(r695.SEED + 2))
    sel = [(r, l) for r, l in zip(reps, labels) if 3 <= len(signs(r)) <= 5]
    t3 = r695.perm_test([r for r, _ in sel], [l for _, l in sel], lambda r: collections.Counter(set(signs(r))),
                        random.Random(r695.SEED + 3))
    ps = [t1["p"], t2["p"], t3["p"]]
    if len(fam_lib) < 20:
        verdict = "UNDERPOWERED"
    elif all(p < 0.01 for p in ps):
        verdict = "REGISTER_SUBINVENTORY_ROBUST"
    elif any(p >= 0.05 for p in ps):
        verdict = "REGISTER_SUBINVENTORY_NOT_ROBUST"
    else:
        verdict = "INDETERMINATE"
    biggest = sorted(fam_lib, key=lambda f: (-len(f[1]), f[0]))[:5]
    return {"census": {"libation_only_types": len(lib_only), "libation_families": len(fam_lib),
                       "admin_only_types": len(adm_only), "admin_families": len(fam_adm), "shared_types": len(both)},
            "t1_counts": t1, "t2_presence": t2, "t3_presence_len3to5": t3,
            "libation_families_len3to5": sum(l for _, l in sel), "verdict": verdict,
            "largest_libation_families": [[rep, len(m)] for rep, m in biggest]}


def run_r696_t4(records, lb):
    lb_names, lb_non, idx_names, idx_non = lb
    entry_types = sorted({t for rec in records for t in rec["entries"]})
    rep_types = sorted({t for rec in records if rec["support"] not in ("Tablet", "Stone vessel") for t in rec["words"]}
                       - set(entry_types))
    rep_words = [r692.signs_of(t) for t in rep_types]
    rep_words = [ws for ws in rep_words if len(ws) >= 3 and all(r696.is_plain(s) for s in ws)]
    a, b, rn, rx = r696.matched_share(rep_words, idx_names, idx_non)
    rng4 = random.Random(r696.SEED + 3)
    all_lb = lb_names + lb_non
    flags = [True] * len(lb_names) + [False] * len(lb_non)
    ge4 = 0
    s4 = 0.0
    for _ in range(r696.N_PERM):
        rng4.shuffle(flags)
        names_p = [wd for wd, f in zip(all_lb, flags) if f]
        non_p = [wd for wd, f in zip(all_lb, flags) if not f]
        pa, pb, _, _ = r696.matched_share(rep_words, r696.build_index(names_p), r696.build_index(non_p))
        ge4 += (pa - pb) >= (a - b)
        s4 += pa - pb
    return {"n_words": len(rep_words), "share_names": a, "share_non": b, "matched_names": rn, "matched_non": rx,
            "null_mean_difference": s4 / r696.N_PERM, "p": (ge4 + 1) / (r696.N_PERM + 1)}


# ----------------------------------------------------------------------------
# scoring
# ----------------------------------------------------------------------------

def label_r692(p: float, n_ok: bool) -> str:
    if not n_ok:
        return "UNDERPOWERED"
    return "DETECTED" if p < ALPHA else "NOT_DETECTED"


def labels_for(q2, q5, r695res):
    return {
        "R692_Q2_ordering_initial_sign": label_r692(q2["same_initial_sign"]["p"], q2["tablets"] >= 30),
        "R692_Q2_ordering_initial_series": label_r692(q2["same_initial_series"]["p"], q2["tablets"] >= 30),
        "R692_Q5_register_subinventory": label_r692(q5["p"], q5["libation_only_types"] >= 25),
        "R695_verdict": r695res["verdict"],
    }


def _same(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)
    return a == b


def reproduction_check(q2, q5, r695res, t4) -> list[str]:
    pub692 = json.loads(PUBLISHED["r692"].read_text(encoding="utf-8"))
    pub695 = json.loads(PUBLISHED["r695"].read_text(encoding="utf-8"))
    pub696 = json.loads(PUBLISHED["r696"].read_text(encoding="utf-8"))
    bad = []

    def cmp(tag, got, exp):
        if not _same(got, exp):
            bad.append(f"{tag}: reproduced {got!r} != published {exp!r}")

    cmp("r692.q2.tablets", q2["tablets"], pub692["q2"]["tablets"])
    cmp("r692.q2.adjacent_pairs", q2["adjacent_pairs"], pub692["q2"]["adjacent_pairs"])
    for k in ("same_initial_sign", "same_initial_series", "same_initial_vowel", "same_final_sign"):
        for f in ("observed", "null_mean", "p"):
            cmp(f"r692.q2.{k}.{f}", q2[k][f], pub692["q2"][k][f])
    for f in ("libation_only_types", "admin_only_types", "shared_types", "g_obs", "null_mean_g", "p"):
        cmp(f"r692.q5.{f}", q5[f], pub692["q5"][f])
    for f, v in pub695["census"].items():
        cmp(f"r695.census.{f}", r695res["census"][f], v)
    for t in ("t1_counts", "t2_presence", "t3_presence_len3to5"):
        for f in ("g_obs", "null_mean", "p", "n_items"):
            cmp(f"r695.{t}.{f}", r695res[t][f], pub695[t][f])
    cmp("r695.verdict", r695res["verdict"], pub695["verdict"])
    for f in ("n_words", "share_names", "share_non", "p"):
        cmp(f"r696.t4.{f}", t4[f], pub696["t4"][f])
    return bad


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R702 -- THE ZAKROS SUPPORT MISTAG RE-ENTERED R692 / R695 / R696: CORRECTED RE-RUNS")
    w("=" * 78)
    w()
    w("CLAIM CEILING: data hygiene only; no new claim about the language. Original seeds, permutation")
    w("counts and verdict rules; the corrected metadata is the adopted R654 overlay (53 changes).")
    w()

    raw = r692.load_la_layout()
    changes = dict(r654d.METADATA_CHANGES)
    corrected, log = apply_overlay(raw, changes)
    present = {rec["id"] for rec in raw}
    missing = sorted(k for k in changes if k not in present)
    moved = [c for c in log if c["register_raw"] != c["register_corrected"]]
    w(f"OVERLAY: {len(changes)} adopted changes; {len(log)} apply to records in the R692 layout "
      f"({len(missing)} records not in the layout: {', '.join(missing) if missing else 'none'})")
    trans = collections.Counter((c["register_raw"], c["register_corrected"]) for c in log)
    w("  register transitions: " + "; ".join(f"{a} -> {b}: {n}" for (a, b), n in sorted(trans.items())))
    lib_raw = [rec for rec in raw if rec["register"] == "LIBATION"]
    lib_cor = [rec for rec in corrected if rec["register"] == "LIBATION"]
    tok_raw = sum(len(rec["words"]) for rec in lib_raw)
    tok_za = sum(len(rec["words"]) for rec in lib_raw if rec["id"] in changes)
    w(f"  LIBATION register: {len(lib_raw)} records / {tok_raw} word tokens raw -> {len(lib_cor)} records / "
      f"{sum(len(rec['words']) for rec in lib_cor)} corrected; {tok_za} of the raw libation word tokens "
      f"({tok_za / tok_raw:.1%}) came from mistagged Zakros records")
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("id\tsupport_raw\tsupport_corrected\tregister_raw\tregister_corrected\twords\tentries\treason\n")
        for c in sorted(log, key=lambda c: c["id"]):
            fh.write(f"{c['id']}\t{c['support_raw']}\t{c['support_corrected']}\t{c['register_raw']}\t"
                     f"{c['register_corrected']}\t{c['words']}\t{c['entries']}\t{c['reason']}\n")
    w()

    lb_lex, lb_names_all = r692.load_lb()
    lb_words = sorted(lb_lex)
    lb_names = sorted(lb_names_all & set(lb_words))
    lb_non = sorted(set(lb_words) - set(lb_names))
    lb = (lb_names, lb_non, r696.build_index(lb_names), r696.build_index(lb_non))

    w("STEP 1 -- REPRODUCTION WITH THE RAW METADATA (must equal the committed JSON)")
    q2_raw, q5_raw, r695_raw, t4_raw = run_q2(raw), run_q5(raw), run_r695(raw), run_r696_t4(raw, lb)
    bad = reproduction_check(q2_raw, q5_raw, r695_raw, t4_raw)
    if bad:
        w("  REPRODUCTION FAILED:")
        for b in bad:
            w("    " + b)
    else:
        w("  reproduced exactly: R692 Q2 (4 statistics), R692 Q5, R695 census/T1-T3/verdict, R696 T4")
    w()

    w("STEP 2 -- CORRECTED RE-RUNS (adopted overlay; original seeds and permutation counts)")
    q2_cor, q5_cor, r695_cor, t4_cor = run_q2(corrected), run_q5(corrected), run_r695(corrected), run_r696_t4(corrected, lb)
    w(f"  R692 Q2  tablets {q2_raw['tablets']} -> {q2_cor['tablets']}; adjacent entry pairs {q2_raw['adjacent_pairs']} -> {q2_cor['adjacent_pairs']}")
    for k in ("same_initial_sign", "same_initial_series", "same_initial_vowel", "same_final_sign"):
        a, b = q2_raw[k], q2_cor[k]
        w(f"    {k:<20} raw obs {a['observed']:>3} null {a['null_mean']:6.2f} p={a['p']:.4f}  |  "
          f"corrected obs {b['observed']:>3} null {b['null_mean']:6.2f} p={b['p']:.4f}")
    w(f"  R692 Q5  libation-only types {q5_raw['libation_only_types']} -> {q5_cor['libation_only_types']}; admin-only "
      f"{q5_raw['admin_only_types']} -> {q5_cor['admin_only_types']}; shared {q5_raw['shared_types']} -> {q5_cor['shared_types']}")
    w(f"    raw       G={q5_raw['g_obs']:.1f} null={q5_raw['null_mean_g']:.1f} p={q5_raw['p']:.4f}; libation-enriched: "
      + ", ".join(f"{e['sign']}({e['lib']}:{e['adm']})" for e in q5_raw["libation_enriched_signs"]))
    w(f"    corrected G={q5_cor['g_obs']:.1f} null={q5_cor['null_mean_g']:.1f} p={q5_cor['p']:.4f}; libation-enriched: "
      + ", ".join(f"{e['sign']}({e['lib']}:{e['adm']})" for e in q5_cor["libation_enriched_signs"]))
    c0, c1 = r695_raw["census"], r695_cor["census"]
    w(f"  R695     libation families {c0['libation_families']} -> {c1['libation_families']}; admin families "
      f"{c0['admin_families']} -> {c1['admin_families']}")
    for t, name in (("t1_counts", "T1 sign counts"), ("t2_presence", "T2 presence"), ("t3_presence_len3to5", "T3 presence 3-5 signs")):
        a, b = r695_raw[t], r695_cor[t]
        w(f"    {name:<22} raw G={a['g_obs']:6.1f} null={a['null_mean']:6.1f} p={a['p']:.4f}  |  "
          f"corrected G={b['g_obs']:6.1f} null={b['null_mean']:6.1f} p={b['p']:.4f} (items {b['n_items']})")
    w("    largest corrected libation families: " + "; ".join(f"{rep} [{n}]" for rep, n in r695_cor["largest_libation_families"]))
    w(f"  R696 T4  (descriptive) words {t4_raw['n_words']} -> {t4_cor['n_words']}; names-minus-non-names "
      f"{t4_raw['share_names'] - t4_raw['share_non']:+.3f} (p={t4_raw['p']:.4f}) -> "
      f"{t4_cor['share_names'] - t4_cor['share_non']:+.3f} (null {t4_cor['null_mean_difference']:+.3f}; p={t4_cor['p']:.4f})")
    w()

    labels_raw = labels_for(q2_raw, q5_raw, r695_raw)
    labels_cor = labels_for(q2_cor, q5_cor, r695_cor)
    changed = [k for k in labels_raw if labels_raw[k] != labels_cor[k]]
    if bad:
        verdict = "REPRODUCTION_FAIL"
    elif changed:
        verdict = "CORRECTED_VERDICTS_CHANGED"
    else:
        verdict = "CORRECTED_VERDICTS_UNCHANGED"
    w("STEP 3 -- ORIGINAL VERDICT RULES ON THE CORRECTED STATISTICS")
    for k in labels_raw:
        flag = "  <- CHANGED" if k in changed else ""
        w(f"  {k:<34} {labels_raw[k]:<34} -> {labels_cor[k]}{flag}")
    w()
    w("VERDICT")
    w(f"  {verdict}" + (f": {', '.join(changed)}" if changed else ""))
    w("  rule: REPRODUCTION_FAIL if the raw re-run differs from the committed JSON; otherwise CHANGED iff any")
    w("        verdict-bearing label (R692 Q2 x2, R692 Q5, R695) differs after the overlay; R696 T4 is descriptive.")
    w("  The corrected numbers supersede R692 Q5, R692 Q2 and R695 as published; R692 Q1/Q3/Q4/Q6 and the")
    w("  other rounds that reuse the loader never read support or register and stand as published.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON),
              "lb_names": r692.r687.sha256(r692.LB_NAMES),
              "overlay_module": r692.r687.sha256(ROOT / "analysis" / "r654_consensus_translation_data.py")}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    result = {"round": "r702", "overlay_changes": len(changes), "overlay_applied": len(log), "overlay_missing": missing,
              "register_transitions": {f"{a}->{b}": n for (a, b), n in sorted(trans.items())},
              "libation_word_tokens_raw": tok_raw, "libation_word_tokens_from_mistag": tok_za,
              "reproduction": {"ok": not bad, "mismatches": bad},
              "raw": {"q2": q2_raw, "q5": q5_raw, "r695": r695_raw, "r696_t4": t4_raw},
              "corrected": {"q2": q2_cor, "q5": q5_cor, "r695": r695_cor, "r696_t4": t4_cor},
              "labels_raw": labels_raw, "labels_corrected": labels_cor, "changed": changed,
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
