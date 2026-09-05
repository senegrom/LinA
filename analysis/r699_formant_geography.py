"""
R699 -- GEOGRAPHY OF THE SHARED FORMANTS: KNOSSOS VERSUS THE MAINLAND
=====================================================================

R692/R693 showed that the beginnings of Linear A entry words recur as the
beginnings of Linear B names beyond phonotactics; R696/R697 showed the sharing
stops at the formant -- whole stems and single signs do not carry over. One
discriminating question remains open with the data in hand. If the shared
formants are a MINOAN onomastic layer, Linear B names recorded at KNOSSOS
(Crete, the Minoan heartland, the earliest Mycenaean archive) should carry
them more than names recorded only on the MAINLAND (Pylos, Thebes, Mycenae).
If the sharing is generic name-ness, geography should not matter.

Design. Linear B name-slot words are partitioned by attestation site from the
name table's series column: KN-only names vs mainland-only names (PY/TH/MY,
never KN); names attested at both are dropped. Statistic: share of Linear A
entry-word initial two-sign elements found among KN-only name initials minus
the share found among mainland-only name initials. Null: permute the site
labels among the partitioned names (set sizes preserved), 10,000 times. The
same for final elements (expected null; a control on the statistic) and for
Linear A NON-entry words (expected null; a control on the word class).

Verdict rule (mechanical):
  KNOSSOS_GRADIENT_SUPPORTED   if initial-element difference > 0 with p < 0.01
                               for entry words, and p >= 0.05 for non-entry words;
  NO_GEOGRAPHIC_GRADIENT       if the entry-word initial p >= 0.20;
  INDETERMINATE                otherwise.

Claim ceiling. A geographic gradient in shared name-formants is evidence about
where the shared onomastic layer was current; it identifies no name, reads no
word, and bears on no language affiliation. The LB list is a dependent
digitisation (R679). Standard library only; deterministic.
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

OUT_DIR = ROOT / "reports" / "r699"
OUT_JSON = OUT_DIR / "formant_geography.json"
OUT_RESULTS = ROOT / "analysis" / "r699_formant_geography_results.txt"
SEED = 69920260905
N_PERM = 10000
MAINLAND = {"PY", "TH", "MY"}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def name_sites():
    out = {}
    with r692.LB_NAMES.open(encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 4:
                continue
            sites = {x.strip().split(" ")[0] for x in parts[3].split(",") if x.strip()}
            out[parts[0].upper()] = sites
    return out


def elements(types, final=False):
    out = set()
    for t in types:
        s = r692.signs_of(t)
        if len(s) >= 3:
            out.add(tuple(s[-2:]) if final else tuple(s[:2]))
    return out


def share_diff(la_elems, group_a, group_b, final=False):
    ea = {(tuple(r692.signs_of(n)[-2:]) if final else tuple(r692.signs_of(n)[:2])) for n in group_a if len(r692.signs_of(n)) >= 3}
    eb = {(tuple(r692.signs_of(n)[-2:]) if final else tuple(r692.signs_of(n)[:2])) for n in group_b if len(r692.signs_of(n)) >= 3}
    if not la_elems:
        return 0.0, 0.0, 0.0
    a = sum(1 for e in la_elems if e in ea) / len(la_elems)
    b = sum(1 for e in la_elems if e in eb) / len(la_elems)
    return a - b, a, b


def test(la_elems, kn, ml, rng, final=False):
    d, a, b = share_diff(la_elems, kn, ml, final)
    pool = list(kn) + list(ml)
    k = len(kn)
    ge = 0
    s = 0.0
    for _ in range(N_PERM):
        rng.shuffle(pool)
        pd, _, _ = share_diff(la_elems, pool[:k], pool[k:], final)
        ge += pd >= d
        s += pd
    return {"elements": len(la_elems), "share_kn": a, "share_mainland": b, "difference": d, "null_mean": s / N_PERM, "p": (ge + 1) / (N_PERM + 1)}


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R699 -- GEOGRAPHY OF THE SHARED FORMANTS: KNOSSOS VERSUS THE MAINLAND")
    w("=" * 78)
    w()
    w("CLAIM CEILING: where a shared onomastic layer was current; no name, reading, or affiliation claim;")
    w("LB list is a dependent digitisation.")
    w(f"Seed={SEED}; permutations={N_PERM}; stdlib only.")
    w()
    records = r692.load_la_layout()
    lb_lex, lb_names_all = r692.load_lb()
    sites = name_sites()
    names = sorted(n for n in lb_names_all if n in lb_lex and n in sites)
    kn_only = [n for n in names if "KN" in sites[n] and not (sites[n] & MAINLAND)]
    ml_only = [n for n in names if (sites[n] & MAINLAND) and "KN" not in sites[n]]
    both = [n for n in names if "KN" in sites[n] and (sites[n] & MAINLAND)]
    w(f"CENSUS: LB names with site data={len(names)}; KN-only={len(kn_only)}; mainland-only (PY/TH/MY)={len(ml_only)}; both (dropped)={len(both)}")
    entry_types = {t for rec in records for t in rec["entries"]}
    non_entry = {t for rec in records for t in rec["non_entries"]} - entry_types
    w(f"        LA entry types={len(entry_types)}; non-entry types={len(non_entry)}")
    w()
    res = {
        "entry_initial": test(elements(entry_types), kn_only, ml_only, random.Random(SEED)),
        "entry_final": test(elements(entry_types, final=True), kn_only, ml_only, random.Random(SEED + 1), final=True),
        "non_entry_initial": test(elements(non_entry), kn_only, ml_only, random.Random(SEED + 2)),
    }
    w("SHARE OF LA ELEMENTS FOUND AMONG KN-ONLY NAMES MINUS AMONG MAINLAND-ONLY NAMES (site labels permuted)")
    for k, r in res.items():
        w(f"  {k:<18} elements={r['elements']:>4}  KN {r['share_kn']:.3f}  mainland {r['share_mainland']:.3f}  diff={r['difference']:+.3f} (null {r['null_mean']:+.3f})  p={r['p']:.4f}")
    w()
    # descriptive: LA entry initials found only in KN names / only in mainland names
    ei = elements(entry_types)
    kn_el = {tuple(r692.signs_of(n)[:2]) for n in kn_only if len(r692.signs_of(n)) >= 3}
    ml_el = {tuple(r692.signs_of(n)[:2]) for n in ml_only if len(r692.signs_of(n)) >= 3}
    kn_excl = sorted("-".join(e) for e in ei if e in kn_el and e not in ml_el)
    ml_excl = sorted("-".join(e) for e in ei if e in ml_el and e not in kn_el)
    w(f"  LA entry initials found in KN-only names but not mainland-only names ({len(kn_excl)}): {', '.join(kn_excl)}")
    w(f"  LA entry initials found in mainland-only names but not KN-only names ({len(ml_excl)}): {', '.join(ml_excl)}")
    w()
    e, ne = res["entry_initial"], res["non_entry_initial"]
    if e["difference"] > 0 and e["p"] < 0.01 and ne["p"] >= 0.05:
        verdict = "KNOSSOS_GRADIENT_SUPPORTED"
    elif e["p"] >= 0.20:
        verdict = "NO_GEOGRAPHIC_GRADIENT"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: SUPPORTED iff entry-initial diff>0 & p<0.01 [{e['difference']:+.3f}, {e['p']:.4f}] & non-entry p>=0.05 [{ne['p']:.4f}]; NO_GRADIENT iff entry-initial p>=0.20.")
    w("  A Knossos gradient would place the shared formant layer on Crete; its absence would favour generic")
    w("  name-formation over a Minoan substrate. Neither identifies a name or bears on affiliation.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON), "lb_names": r692.r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    result = {"round": "r699", "seed": SEED, "permutations": N_PERM,
              "census": {"names_with_sites": len(names), "kn_only": len(kn_only), "mainland_only": len(ml_only), "both_dropped": len(both),
                         "la_entry_types": len(entry_types), "la_non_entry_types": len(non_entry)},
              "results": res, "kn_exclusive_initials": kn_excl, "mainland_exclusive_initials": ml_excl,
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
