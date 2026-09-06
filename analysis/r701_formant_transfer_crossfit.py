"""
R701 -- ONOMASTIC FORMANT TRANSFER, CROSS-FITTED PHONOTACTIC CONTROL (SUPERSEDES R693'S VERDICT)
=================================================================================================

Why. R693 tested whether the sharing of Linear A name-slot initials with
Linear B names (R692 Q1) exceeds what Linear A phonotactics alone would
produce, using "unattested" surrogate initials drawn from a bigram model. The
Astra review (ASTRA.md, A07) showed, and instrumentation on the real corpus
confirmed (204 attested initials = the conditional model's entire support; all
45,942 accepted proposals came from the marginal fallback), that those
surrogates were independent-marginal draws P(s1)P(s2) conditioned on novelty,
not phonotactic draws. R693's p = 0.0075 therefore compared attested initials
against sign-frequency combinations, which is a weaker null than claimed. This
round replaces the control; R693 stays on record with its verdict superseded.

Surrogate model (cross-fitted, with support beyond the attested initials):
  s1 ~ P(first sign) of Linear A entry words (the initial-position marginal);
  s2 | s1 ~ a TRANSITION model estimated from every adjacent sign pair in every
  Linear A syllabic word of >= 2 signs, at every position, with add-alpha
  smoothing over the plain-sign inventory (alpha = 0.1), so that phonotactically
  plausible but never-attested initial pairs have positive probability while
  attested transitions dominate. Proposals equal to an attested entry initial
  are rejected. Every proposal is tagged by branch (observed transition vs
  smoothing mass) and every accepted proposal is counted by branch; set
  completion and cap hits are reported. Family F2 (sensitivity) estimates the
  transition model from NON-entry words only, so no entry-word information
  enters it except the initial-sign marginal.

Statistic (unchanged from R692/R693): share of a set's initial elements found
among Linear B NAME initials minus the share found among Linear B NON-name
initials, with the real labels. Observed: the 204 attested entry initials.
Null: 2,000 surrogate sets of 204 unattested elements per family.

Positive control (same-language reference). Linear B names are split into
halves (10 seeded splits); the statistic for half A against half-B names vs
non-names measures how much a genuinely shared onomasticon exceeds its own
cross-fitted phonotactic surrogate (transition model from all LB words;
exclusion = half-A initials; 300 surrogate sets per split). The method must
detect this same-language sharing (p < 0.01 in >= 8 of 10 splits) to be
considered powered; its effect size is the reference against which the Linear
A difference is read.

Verdict rule (mechanical):
  CONTROL_FAIL                          if the LB-internal control is not detected;
  FORMANT_TRANSFER_SUPPORTED_REVISED    if F1 p < 0.01 and F2 p < 0.01;
  PHONOTACTIC_EXPLANATION_FAVOURED      if F1 p >= 0.20;
  INDETERMINATE                         otherwise.

Claim ceiling. Shared name-formants are a property of two sign inventories;
no name is identified, no word read, nothing follows for affiliation; the LB
name list is a dependent digitisation. Standard library only; deterministic.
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

OUT_DIR = ROOT / "reports" / "r701"
OUT_JSON = OUT_DIR / "formant_transfer_crossfit.json"
OUT_RESULTS = ROOT / "analysis" / "r701_formant_transfer_crossfit_results.txt"
SEED = 70120260906
N_SURR = 2000
ALPHA = 0.1
LB_SPLITS = 10
LB_SURR = 300
MAX_TRIES = 400000

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def plain(sign):
    return r692.cv(sign) is not None


def initials(types):
    out = set()
    for t in types:
        s = r692.signs_of(t)
        if len(s) >= 3 and plain(s[0]) and plain(s[1]):
            out.add((s[0], s[1]))
    return out


class TransitionModel:
    """P(s2 | s1) from adjacent pairs of the given words, add-alpha smoothed over inventory."""

    def __init__(self, words, inventory, alpha):
        self.inv = sorted(inventory)
        self.alpha = alpha
        self.counts = collections.defaultdict(collections.Counter)
        for s in words:
            for a, b in zip(s, s[1:]):
                if a in inventory and b in inventory:
                    self.counts[a][b] += 1
        self.totals = {a: sum(c.values()) for a, c in self.counts.items()}

    def sample(self, s1, rng):
        c = self.counts.get(s1)
        tot = self.totals.get(s1, 0)
        smooth_mass = self.alpha * len(self.inv)
        if c and rng.random() < tot / (tot + smooth_mass):
            keys, wts = zip(*c.items())
            return rng.choices(keys, weights=wts)[0], "observed_transition"
        return rng.choice(self.inv), "smoothing"


def sample_set(first_keys, first_w, model, k, exclude, rng, instrument):
    out = set()
    tries = 0
    while len(out) < k and tries < MAX_TRIES:
        tries += 1
        s1 = rng.choices(first_keys, weights=first_w)[0]
        s2, branch = model.sample(s1, rng)
        instrument["proposed"][branch] += 1
        if (s1, s2) in exclude:
            continue
        if (s1, s2) not in out:
            instrument["accepted"][branch] += 1
        out.add((s1, s2))
    instrument["sets"] += 1
    if len(out) < k:
        instrument["incomplete_sets"] += 1
    return out


def share_diff(elems, name_set, non_set):
    if not elems:
        return 0.0, 0.0, 0.0
    a = sum(1 for e in elems if e in name_set) / len(elems)
    b = sum(1 for e in elems if e in non_set) / len(elems)
    return a - b, a, b


def new_instrument():
    return {"proposed": collections.Counter(), "accepted": collections.Counter(), "sets": 0, "incomplete_sets": 0}


def instrument_json(ins):
    return {"proposed": dict(ins["proposed"]), "accepted": dict(ins["accepted"]), "sets": ins["sets"], "incomplete_sets": ins["incomplete_sets"]}


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R701 -- ONOMASTIC FORMANT TRANSFER, CROSS-FITTED PHONOTACTIC CONTROL (SUPERSEDES R693'S VERDICT)")
    w("=" * 78)
    w()
    w("CLAIM CEILING: a property of two sign inventories; no name identified, no word read, no affiliation;")
    w("LB list is a dependent digitisation. R693's sampler is replaced (Astra A07 confirmed on the real corpus).")
    w(f"Seed={SEED}; surrogate sets={N_SURR} per family; alpha={ALPHA}; LB control: {LB_SPLITS} splits x {LB_SURR} sets; stdlib only.")
    w()
    records = r692.load_la_layout()
    lb_lex, lb_names_all = r692.load_lb()
    lb_words = sorted(lb_lex)
    lb_names = sorted(lb_names_all & set(lb_words))
    lb_non = sorted(set(lb_words) - set(lb_names))
    name_set = initials(lb_names)
    non_set = initials(lb_non)

    entry_types = {t for rec in records for t in rec["entries"]}
    all_types = {t for rec in records for t in rec["words"]}
    non_entry_types = all_types - entry_types
    E = initials(entry_types)
    inventory = {s for t in all_types for s in r692.signs_of(t) if plain(s)}
    la_words_all = [[s for s in r692.signs_of(t)] for t in all_types]
    la_words_non = [[s for s in r692.signs_of(t)] for t in non_entry_types]
    first = collections.Counter(s[0] for s in (r692.signs_of(t) for t in entry_types) if len(s) >= 3 and plain(s[0]))
    f_keys, f_w = zip(*sorted(first.items()))
    d_obs, sh_n, sh_x = share_diff(E, name_set, non_set)
    w(f"CENSUS: attested entry initials={len(E)}; LA plain-sign inventory={len(inventory)}; LB name initials={len(name_set)}; LB non-name initials={len(non_set)}")
    w(f"OBSERVED: share vs names {sh_n:.3f} vs non-names {sh_x:.3f}; difference {d_obs:+.3f}")
    w()

    families = {}
    for fam, words, label in (("F1", la_words_all, "transitions from ALL LA words"), ("F2", la_words_non, "transitions from NON-entry LA words only")):
        model = TransitionModel(words, inventory, ALPHA)
        supp = sum(len(c) for c in model.counts.values())
        rng = random.Random(SEED + (1 if fam == "F1" else 2))
        ins = new_instrument()
        diffs = []
        for _ in range(N_SURR):
            s = sample_set(f_keys, f_w, model, len(E), E, rng, ins)
            diffs.append(share_diff(s, name_set, non_set)[0])
        p = (sum(1 for d in diffs if d >= d_obs) + 1) / (N_SURR + 1)
        mean = sum(diffs) / N_SURR
        diffs.sort()
        families[fam] = {"label": label, "transition_pairs_in_model": supp, "mean_difference": mean,
                         "p95": diffs[int(0.95 * N_SURR)], "p99": diffs[int(0.99 * N_SURR)], "p": p, "instrument": instrument_json(ins)}
        acc = ins["accepted"]
        tot_acc = sum(acc.values())
        w(f"{fam}  {label}: model pairs={supp}; surrogate mean diff {mean:+.3f} (95th {diffs[int(0.95 * N_SURR)]:+.3f}, 99th {diffs[int(0.99 * N_SURR)]:+.3f}); "
          f"P(surrogate >= observed) = {p:.4f}")
        w(f"     accepted proposals by branch: observed-transition {acc['observed_transition']} ({acc['observed_transition'] / tot_acc:.1%}), "
          f"smoothing {acc['smoothing']} ({acc['smoothing'] / tot_acc:.1%}); sets complete {ins['sets'] - ins['incomplete_sets']}/{ins['sets']}")
    w()

    # LB-internal positive control
    lb_inv = {s for wd in lb_words for s in r692.signs_of(wd) if plain(s)}
    lb_model = TransitionModel([r692.signs_of(wd) for wd in lb_words], lb_inv, ALPHA)
    names_long = [n for n in lb_names if len(r692.signs_of(n)) >= 3 and plain(r692.signs_of(n)[0]) and plain(r692.signs_of(n)[1])]
    control = []
    rng_c = random.Random(SEED + 3)
    ins_c = new_instrument()
    for split in range(LB_SPLITS):
        names_shuf = list(names_long)
        rng_c.shuffle(names_shuf)
        half = len(names_shuf) // 2
        A, B = names_shuf[:half], names_shuf[half:]
        EA = initials(A)
        B_set = initials(B)
        dA, a_n, a_x = share_diff(EA, B_set, non_set)
        fA = collections.Counter(r692.signs_of(n)[0] for n in A)
        fk, fw = zip(*sorted(fA.items()))
        diffs = []
        for _ in range(LB_SURR):
            s = sample_set(fk, fw, lb_model, len(EA), EA, rng_c, ins_c)
            diffs.append(share_diff(s, B_set, non_set)[0])
        p = (sum(1 for d in diffs if d >= dA) + 1) / (LB_SURR + 1)
        control.append({"split": split, "half_a_initials": len(EA), "difference": dA, "share_names": a_n, "share_non": a_x,
                        "surrogate_mean": sum(diffs) / LB_SURR, "p": p})
    detected = sum(1 for c in control if c["p"] < 0.01)
    mean_effect = sum(c["difference"] for c in control) / LB_SPLITS
    mean_surr = sum(c["surrogate_mean"] for c in control) / LB_SPLITS
    w(f"LB-INTERNAL POSITIVE CONTROL (half-A name initials vs half-B names minus non-names; {LB_SPLITS} splits)")
    w(f"  mean same-language difference {mean_effect:+.3f} vs surrogate mean {mean_surr:+.3f}; splits detected at p<0.01: {detected}/{LB_SPLITS}; "
      f"accepted branch mix observed-transition {ins_c['accepted']['observed_transition']} / smoothing {ins_c['accepted']['smoothing']}")
    for c in control[:3]:
        w(f"    split {c['split']}: diff {c['difference']:+.3f} (surrogate {c['surrogate_mean']:+.3f}) p={c['p']:.4f}")
    control_pass = detected >= 8
    w()
    p1, p2 = families["F1"]["p"], families["F2"]["p"]
    if not control_pass:
        verdict = "CONTROL_FAIL"
    elif p1 < 0.01 and p2 < 0.01:
        verdict = "FORMANT_TRANSFER_SUPPORTED_REVISED"
    elif p1 >= 0.20:
        verdict = "PHONOTACTIC_EXPLANATION_FAVOURED"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: control detected in >= 8/10 splits [{detected}]; SUPPORTED_REVISED iff F1 p<0.01 [{p1:.4f}] & F2 p<0.01 [{p2:.4f}]; "
      f"PHONOTACTIC iff F1 p>=0.20; else INDETERMINATE.")
    w(f"  reading aid: LA difference {d_obs:+.3f} against a same-language (LB half vs half) reference of {mean_effect:+.3f}.")
    w("  R693's FORMANT_TRANSFER_SUPPORTED is superseded by this verdict; no name is identified either way.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON), "lb_names": r692.r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    result = {"round": "r701", "seed": SEED, "surrogate_sets": N_SURR, "alpha": ALPHA,
              "census": {"attested_initials": len(E), "la_inventory": len(inventory), "lb_name_initials": len(name_set), "lb_non_name_initials": len(non_set)},
              "observed": {"difference": d_obs, "share_names": sh_n, "share_non": sh_x},
              "families": families, "lb_control": {"splits": control, "detected": detected, "mean_effect": mean_effect, "mean_surrogate": mean_surr,
                                                    "pass": control_pass, "instrument": instrument_json(ins_c)},
              "verdict": verdict, "supersedes": "r693 verdict", "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
