"""
R693 -- ONOMASTIC FORMANT TRANSFER: IS THE R692 Q1 SIGNAL NAMES OR PHONOTACTICS?
================================================================================

R692 Q1 found that the initial two-sign elements of Linear A entry (name-slot)
words occur among Linear B NAME initial elements more than among Linear B
common words (38.2% vs 30.4%; label-permutation p = 0.0006; nothing for final
elements or for non-entry words). Two explanations remain: (H1) a shared
onomasticon -- Minoan names surviving in Linear B with their beginnings intact;
(H2) name-like phonotactics -- names in both scripts simply begin with the same
kinds of syllable pairs, whatever the language. No etymological classification
of the Linear B names exists in this repository, so H2 is attacked directly.

Controls (all pre-registered):
  C1  PHONOTACTIC SURROGATES. Fit a bigram model to the first two signs of
      Linear A entry words (P(s1), P(s2|s1) with marginal fallback). Draw sets
      of pseudo-elements of the same size as the observed element set, using
      only elements NOT attested as Linear A entry initials, and compute the
      same names-minus-non-names sharing difference against the actual Linear
      B labels. 2,000 surrogate sets. If the surrogates share with LB names as
      much as the attested elements do, phonotactics explains the signal (H2);
      if the attested set stands above the surrogate distribution, the
      specific attested elements carry it (H1). A second surrogate variant
      allows attested elements (upper bound on what phonotactics can mimic).
  C2  FREQUENCY STRATA. Elements attested in one LA entry type only vs in >= 2
      types: an onomastic signal should not live only in frequent elements.
      Label-permutation p per stratum (10,000).
  C3  SITE REPLICATION. HT-only entry words vs entry words never at HT.
  C4  LENGTH STRATA. Entry words of exactly 3 signs vs >= 4 signs.
  D   DESCRIPTIVE. Every attested LA initial element found among LB names and
      the LB name words carrying it (reports/r693/shared_formants.tsv).

Verdict rule (mechanical):
  FORMANT_TRANSFER_SUPPORTED   if p_surrogate(unattested) < 0.01 AND both site
                               halves have a positive difference with at least
                               one p < 0.05 AND the singleton-element stratum
                               difference is positive;
  PHONOTACTIC_EXPLANATION_FAVOURED  if p_surrogate(unattested) >= 0.20;
  INDETERMINATE                otherwise.

Claim ceiling. Shared name-formants are a statistical property of two sign
inventories; the round identifies no name, reads no word, and says nothing
about language affiliation. Standard library only; deterministic.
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

OUT_DIR = ROOT / "reports" / "r693"
OUT_JSON = OUT_DIR / "formant_transfer.json"
OUT_TSV = OUT_DIR / "shared_formants.tsv"
OUT_RESULTS = ROOT / "analysis" / "r693_onomastic_formant_transfer_results.txt"
SEED = 69320260902
N_PERM = 10000
N_SURR = 2000
HT = "Haghia Triada"

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def initial_elements(types):
    return {tuple(r692.signs_of(t)[:2]) for t in types if len(r692.signs_of(t)) >= 3}


def lb_element_sets(lb_words, lb_names):
    names, non = set(), set()
    for wd in lb_words:
        s = r692.signs_of(wd)
        if len(s) >= 3:
            (names if wd in lb_names else non).add(tuple(s[:2]))
    return names, non


def sharing_diff(elements, names_set, non_set):
    if not elements:
        return 0.0, 0.0, 0.0
    a = sum(1 for e in elements if e in names_set) / len(elements)
    b = sum(1 for e in elements if e in non_set) / len(elements)
    return a - b, a, b


def bigram_model(types):
    first = collections.Counter()
    second_given = collections.defaultdict(collections.Counter)
    second_marg = collections.Counter()
    for t in types:
        s = r692.signs_of(t)
        if len(s) >= 3:
            first[s[0]] += 1
            second_given[s[0]][s[1]] += 1
            second_marg[s[1]] += 1
    return first, second_given, second_marg


def sample_elements(model, k, rng, exclude, max_tries=200000):
    first, second_given, second_marg = model
    f_keys, f_w = zip(*first.items())
    m_keys, m_w = zip(*second_marg.items())
    out = set()
    tries = 0
    while len(out) < k and tries < max_tries:
        tries += 1
        s1 = rng.choices(f_keys, weights=f_w)[0]
        cond = second_given.get(s1)
        if cond and rng.random() < 0.85:
            keys, wts = zip(*cond.items())
            s2 = rng.choices(keys, weights=wts)[0]
        else:
            s2 = rng.choices(m_keys, weights=m_w)[0]
        e = (s1, s2)
        if e in exclude:
            continue
        out.add(e)
    return out


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R693 -- ONOMASTIC FORMANT TRANSFER: NAMES OR PHONOTACTICS?")
    w("=" * 78)
    w()
    w("CLAIM CEILING: a statistical property of two sign inventories; no name identified,")
    w("no word read, no affiliation claim.")
    w(f"Seed={SEED}; label permutations={N_PERM}; surrogate sets={N_SURR}; stdlib only.")
    w()
    records = r692.load_la_layout()
    lb_lex, lb_names_all = r692.load_lb()
    lb_words = sorted(lb_lex)
    lb_names = lb_names_all & set(lb_words)
    names_set, non_set = lb_element_sets(lb_words, lb_names)

    entry_types = {t for rec in records for t in rec["entries"]}
    entry_sites = collections.defaultdict(set)
    for rec in records:
        for t in rec["entries"]:
            entry_sites[t].add(rec["id"][:2] if rec["id"][:2] != "HT" else HT)
    site_of_rec = {}
    for rec in records:
        for t in rec["entries"]:
            site_of_rec.setdefault(t, set()).add(HT if rec["id"].startswith("HT") else "OTHER")
    elements = initial_elements(entry_types)
    d_obs, share_n, share_x = sharing_diff(elements, names_set, non_set)
    w("OBSERVED (R692 Q1 recomputed)")
    w(f"  LA entry types={len(entry_types)}; attested initial elements={len(elements)}; LB name elements={len(names_set)}; LB non-name elements={len(non_set)}")
    w(f"  share vs names {share_n:.3f} vs non-names {share_x:.3f}  difference={d_obs:+.3f}")
    w()

    # C1 surrogates
    model = bigram_model(entry_types)
    rng = random.Random(SEED)
    surr_unatt = []
    surr_any = []
    for _ in range(N_SURR):
        s_u = sample_elements(model, len(elements), rng, exclude=elements)
        surr_unatt.append(sharing_diff(s_u, names_set, non_set)[0])
        s_a = sample_elements(model, len(elements), rng, exclude=set())
        surr_any.append(sharing_diff(s_a, names_set, non_set)[0])
    p_surr_u = (sum(1 for d in surr_unatt if d >= d_obs) + 1) / (N_SURR + 1)
    p_surr_a = (sum(1 for d in surr_any if d >= d_obs) + 1) / (N_SURR + 1)
    mean_u = sum(surr_unatt) / N_SURR
    mean_a = sum(surr_any) / N_SURR
    w("C1  PHONOTACTIC SURROGATES (bigram model of LA entry-word initials; same set size)")
    w(f"  unattested-only surrogates: mean diff {mean_u:+.3f}; P(surrogate >= observed) = {p_surr_u:.4f}")
    w(f"  attested-allowed surrogates: mean diff {mean_a:+.3f}; P(surrogate >= observed) = {p_surr_a:.4f}")
    w()

    # C2-C4 strata via r692.formant_probe (label permutation)
    def stratum(label, types, seed):
        q = r692.formant_probe(types, lb_words, lb_names, random.Random(seed), label)
        r = q["initial"]
        w(f"  {label:<44} types={q['la_types']:>4} elements={q['la_init_elements']:>4}  diff={r['difference']:+.3f} (null {r['null_mean_difference']:+.3f}) p={r['p']:.4f}")
        return {"types": q["la_types"], "elements": q["la_init_elements"], "difference": r["difference"],
                "null_mean": r["null_mean_difference"], "p": r["p"]}

    elem_count = collections.Counter(tuple(r692.signs_of(t)[:2]) for t in entry_types if len(r692.signs_of(t)) >= 3)
    single = {t for t in entry_types if len(r692.signs_of(t)) >= 3 and elem_count[tuple(r692.signs_of(t)[:2])] == 1}
    multi = {t for t in entry_types if len(r692.signs_of(t)) >= 3 and elem_count[tuple(r692.signs_of(t)[:2])] >= 2}
    w("C2  FREQUENCY STRATA (element attested in one entry type vs in >= 2)")
    c2s = stratum("singleton elements", single, SEED + 1)
    c2m = stratum("elements in >= 2 entry types", multi, SEED + 2)
    w()
    ht_only = {t for t in entry_types if site_of_rec.get(t) == {HT}}
    non_ht = {t for t in entry_types if HT not in site_of_rec.get(t, set())}
    w("C3  SITE REPLICATION")
    c3h = stratum("HT-only entry words", ht_only, SEED + 3)
    c3n = stratum("entry words never at HT", non_ht, SEED + 4)
    w()
    len3 = {t for t in entry_types if len(r692.signs_of(t)) == 3}
    len4 = {t for t in entry_types if len(r692.signs_of(t)) >= 4}
    w("C4  LENGTH STRATA")
    c4a = stratum("entry words of 3 signs", len3, SEED + 5)
    c4b = stratum("entry words of >= 4 signs", len4, SEED + 6)
    w()

    # D descriptive
    carriers = collections.defaultdict(list)
    for wd in lb_words:
        s = r692.signs_of(wd)
        if len(s) >= 3 and wd in lb_names:
            carriers[tuple(s[:2])].append(wd)
    la_by_elem = collections.defaultdict(list)
    for t in sorted(entry_types):
        s = r692.signs_of(t)
        if len(s) >= 3:
            la_by_elem[tuple(s[:2])].append(t)
    shared = sorted(e for e in elements if e in names_set)
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("element\tin_lb_nonnames\tla_entry_words\tlb_name_words\n")
        for e in shared:
            fh.write(f"{'-'.join(e)}\t{int(e in non_set)}\t{' '.join(la_by_elem[e])}\t{' '.join(sorted(carriers[e])[:12])}\n")
    w(f"D   {len(shared)} attested LA initial elements occur in LB names ({sum(1 for e in shared if e not in non_set)} of them in no LB common word); "
      f"table: reports/r693/shared_formants.tsv")
    w()

    supported = (p_surr_u < 0.01 and c3h["difference"] > 0 and c3n["difference"] > 0
                 and (c3h["p"] < 0.05 or c3n["p"] < 0.05) and c2s["difference"] > 0)
    if supported:
        verdict = "FORMANT_TRANSFER_SUPPORTED"
    elif p_surr_u >= 0.20:
        verdict = "PHONOTACTIC_EXPLANATION_FAVOURED"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: SUPPORTED iff p_surrogate(unattested) < 0.01 [{p_surr_u:.4f}] & both site halves positive "
      f"[{c3h['difference']:+.3f}, {c3n['difference']:+.3f}] with one p<0.05 [{c3h['p']:.4f}, {c3n['p']:.4f}] & singleton stratum positive [{c2s['difference']:+.3f}];")
    w("        PHONOTACTIC_EXPLANATION_FAVOURED iff p_surrogate >= 0.20; else INDETERMINATE.")
    w("  Meaning if SUPPORTED: the specific attested LA name-initials, not Linear A phonotactics in general,")
    w("  recur as the beginnings of Linear B names. No name is identified; no affiliation follows.")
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
    result = {"round": "r693", "seed": SEED, "label_permutations": N_PERM, "surrogate_sets": N_SURR,
              "observed": {"entry_types": len(entry_types), "elements": len(elements), "share_vs_names": share_n,
                           "share_vs_nonnames": share_x, "difference": d_obs},
              "c1_surrogates": {"unattested": {"mean_difference": mean_u, "p": p_surr_u},
                                "attested_allowed": {"mean_difference": mean_a, "p": p_surr_a}},
              "c2_frequency": {"singleton": c2s, "multi": c2m},
              "c3_site": {"ht_only": c3h, "non_ht": c3n},
              "c4_length": {"len3": c4a, "len4plus": c4b},
              "shared_elements": len(shared), "shared_elements_names_only": sum(1 for e in shared if e not in non_set),
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
