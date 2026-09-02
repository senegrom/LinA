"""
R695 -- REGISTER SUB-INVENTORY AFTER COLLAPSING VARIANT FAMILIES
=================================================================

R692 Q5 found that libation-only word types use a different sign
sub-inventory from administrative types (G = 162 vs null 110, p = 0.0006).
The libation vocabulary is dominated by a few formula words attested in many
variants (JA-SA-SA-RA-ME / -MA / A-SA-SA-RA-ME ...; U-NA-KA-NA-SI /
U-NA-RU-KA-NA-TI ...), and every variant counted as a separate type, so the
formula's signs were counted many times over. This round collapses variants
into families before testing.

Design. Word types are linked when their edit distance (sign-level insertion,
deletion or substitution) is <= 1; connected components are families; each
family contributes one representative (its most frequent type). Then:
  T1  the R692 G-statistic on family representatives, register labels permuted
      over families (10,000);
  T2  a presence/absence version: for each sign, the number of libation-only
      families containing it vs admin-only families, G over the presence
      table, same permutation;
  T3  length control: the same T2 restricted to families whose representative
      has 3-5 signs (libation formula words are long; sign counts scale with
      length).
Power gate: >= 20 libation-only families.
Verdict rule (mechanical):
  REGISTER_SUBINVENTORY_ROBUST      if T1, T2 and T3 all p < 0.01;
  REGISTER_SUBINVENTORY_NOT_ROBUST  if any of T1-T3 has p >= 0.05;
  INDETERMINATE                     otherwise; UNDERPOWERED if the gate fails.

Claim ceiling. A sub-inventory difference between registers is a fact about
which signs the scribes used for which texts; it does not by itself identify a
different language, dialect, or period, and it assigns no value or reading.
Standard library only; deterministic.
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
_spec = importlib.util.spec_from_file_location("r692", ROOT / "analysis" / "r692_language_typology_probes.py")
r692 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r692)

OUT_DIR = ROOT / "reports" / "r695"
OUT_JSON = OUT_DIR / "register_subinventory_collapsed.json"
OUT_FAMILIES = OUT_DIR / "variant_families.tsv"
OUT_RESULTS = ROOT / "analysis" / "r695_register_subinventory_collapsed_results.txt"
SEED = 69520260902
N_PERM = 10000

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def edit_distance_le1(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(1 for x, y in zip(a, b) if x != y) <= 1
    if len(a) > len(b):
        a, b = b, a
    i = j = 0
    skipped = False
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        elif not skipped:
            skipped = True
            j += 1
        else:
            return False
    return True


def families(types, counts):
    parent = {t: t for t in types}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    signs = {t: r692.signs_of(t) for t in types}
    by_len = collections.defaultdict(list)
    for t in types:
        by_len[len(signs[t])].append(t)
    for L, group in by_len.items():
        cands = group + by_len.get(L + 1, [])
        for i, a in enumerate(group):
            for b in cands[i + 1:] if cands is group else cands:
                if a != b and edit_distance_le1(signs[a], signs[b]):
                    ra, rb = find(a), find(b)
                    if ra != rb:
                        parent[rb] = ra
    fams = collections.defaultdict(list)
    for t in types:
        fams[find(t)].append(t)
    out = []
    for members in fams.values():
        rep = max(members, key=lambda t: (counts[t], -len(t), t))
        out.append((rep, sorted(members)))
    return out


def g_from_tables(lib_counts, adm_counts):
    n_lib, n_adm = sum(lib_counts.values()), sum(adm_counts.values())
    tot = n_lib + n_adm
    g = 0.0
    for s in set(lib_counts) | set(adm_counts):
        row = lib_counts[s] + adm_counts[s]
        for obs, n in ((lib_counts[s], n_lib), (adm_counts[s], n_adm)):
            exp = row * n / tot if tot else 0
            if obs > 0 and exp > 0:
                g += 2 * obs * math.log(obs / exp)
    return g


def perm_test(items, labels, feature_fn, rng):
    """items: list of representatives; labels: 1 libation / 0 admin; feature_fn(rep) -> Counter of sign features."""
    feats = [feature_fn(r) for r in items]

    def g_for(lab):
        lib, adm = collections.Counter(), collections.Counter()
        for f, l in zip(feats, lab):
            (lib if l else adm).update(f)
        return g_from_tables(lib, adm)

    g_obs = g_for(labels)
    lab = list(labels)
    ge = 0
    s = 0.0
    for _ in range(N_PERM):
        rng.shuffle(lab)
        g = g_for(lab)
        ge += g >= g_obs
        s += g
    return {"g_obs": g_obs, "null_mean": s / N_PERM, "p": (ge + 1) / (N_PERM + 1), "n_items": len(items)}


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R695 -- REGISTER SUB-INVENTORY AFTER COLLAPSING VARIANT FAMILIES")
    w("=" * 78)
    w()
    w("CLAIM CEILING: which signs the scribes used for which texts; no language, dialect,")
    w("period, value, or reading claim.")
    w(f"Seed={SEED}; permutations={N_PERM}; stdlib only.")
    w()
    records = r692.load_la_layout()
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
    fam_lib = families(sorted(lib_only), counts)
    fam_adm = families(sorted(adm_only), counts)
    w(f"CENSUS: libation-only types {len(lib_only)} -> families {len(fam_lib)}; admin-only types {len(adm_only)} -> families {len(fam_adm)}; shared types {len(both)}")
    biggest = sorted(fam_lib, key=lambda f: -len(f[1]))[:5]
    w("  largest libation families: " + "; ".join(f"{rep} [{len(m)}]" for rep, m in biggest))
    w()
    with OUT_FAMILIES.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("register\trepresentative\tsize\tmembers\n")
        for reg, fams in (("LIBATION", fam_lib), ("ADMIN", fam_adm)):
            for rep, members in sorted(fams, key=lambda f: (-len(f[1]), f[0])):
                fh.write(f"{reg}\t{rep}\t{len(members)}\t{' '.join(members)}\n")

    reps = [rep for rep, _ in fam_lib] + [rep for rep, _ in fam_adm]
    labels = [1] * len(fam_lib) + [0] * len(fam_adm)
    t1 = perm_test(reps, labels, lambda r: collections.Counter(r692.signs_of(r)), random.Random(SEED + 1))
    t2 = perm_test(reps, labels, lambda r: collections.Counter(set(r692.signs_of(r))), random.Random(SEED + 2))
    sel = [(r, l) for r, l in zip(reps, labels) if 3 <= len(r692.signs_of(r)) <= 5]
    t3 = perm_test([r for r, _ in sel], [l for _, l in sel], lambda r: collections.Counter(set(r692.signs_of(r))), random.Random(SEED + 3))
    n_lib3 = sum(l for _, l in sel)
    w("TESTS (register labels permuted over FAMILIES)")
    w(f"  T1 sign counts on representatives        G={t1['g_obs']:.1f} null={t1['null_mean']:.1f} p={t1['p']:.4f} (families {t1['n_items']})")
    w(f"  T2 sign presence/absence                 G={t2['g_obs']:.1f} null={t2['null_mean']:.1f} p={t2['p']:.4f}")
    w(f"  T3 presence, representatives of 3-5 signs G={t3['g_obs']:.1f} null={t3['null_mean']:.1f} p={t3['p']:.4f} (families {t3['n_items']}, libation {n_lib3})")
    w()
    # which signs
    lib_pres, adm_pres = collections.Counter(), collections.Counter()
    for r, l in zip(reps, labels):
        (lib_pres if l else adm_pres).update(set(r692.signs_of(r)))
    nl, na = len(fam_lib), len(fam_adm)
    enriched = sorted(((s, lib_pres[s], adm_pres[s]) for s in lib_pres if lib_pres[s] >= 3),
                      key=lambda x: -((x[1] / nl) / ((x[2] + 0.5) / na)))[:10]
    w("  libation-enriched signs (families containing the sign: libation : admin): "
      + ", ".join(f"{s}({a}:{b})" for s, a, b in enriched))
    w()
    power_ok = len(fam_lib) >= 20
    ps = [t1["p"], t2["p"], t3["p"]]
    if not power_ok:
        verdict = "UNDERPOWERED"
    elif all(p < 0.01 for p in ps):
        verdict = "REGISTER_SUBINVENTORY_ROBUST"
    elif any(p >= 0.05 for p in ps):
        verdict = "REGISTER_SUBINVENTORY_NOT_ROBUST"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: power gate >=20 libation families [{len(fam_lib)}]; ROBUST iff T1,T2,T3 all p<0.01 [{', '.join(f'{p:.4f}' for p in ps)}];")
    w("        NOT_ROBUST iff any p>=0.05; else INDETERMINATE.")
    w("  A robust difference would mean the libation texts draw on a different sign sub-inventory than the")
    w("  ledgers even after variant collapsing -- a register fact, not a language identification.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS)}
    w("INPUT HASHES")
    w(f"  corpus: {hashes['corpus']}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_FAMILIES):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r695", "seed": SEED, "permutations": N_PERM,
              "census": {"libation_only_types": len(lib_only), "libation_families": len(fam_lib),
                         "admin_only_types": len(adm_only), "admin_families": len(fam_adm), "shared_types": len(both)},
              "t1_counts": t1, "t2_presence": t2, "t3_presence_len3to5": t3, "libation_families_len3to5": n_lib3,
              "enriched_signs": [{"sign": s, "lib": a, "adm": b} for s, a, b in enriched],
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
