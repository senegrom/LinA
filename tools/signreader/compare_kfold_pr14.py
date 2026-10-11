"""PR #14 comparison, step 3 (the registered test): does training the reader on lineara.xyz PR #14's corrected image
maps and pictures change its held-out accuracy?

Registered in the commit that adds this file. At that point no arm had been trained. The data of both arms had been
built and their differences counted (build_pr14.py).

Why. PR #14 (mwenge/lineara.xyz#14, draft) corrects lineara.xyz's sign maps:
- wrong labels on boxes (e.g. RO where the sign is KI);
- maps whose labels run one box off (e.g. HT 123+124a, photograph);
- boxes in the wrong place, numerals and fractions;
- ruling lines stored as the numeral 10 (relabelled '—');
- MA+RU ligatures numbered per occurrence as in GORILA ('*558' to '*562' instead of '*560'), and A319 as '*319'
  instead of '*904';
- pictures that show another nodule (HT Wa 1002-1005, KH Wa 1017, 1018 and 1020) or cut through a sign (the PH 3a
  facsimile), replaced together with their boxes.
The reader learns from these maps, and its collation checks (collation_kfold.py) read against them. The question is
whether the corrections change what a reader trained on them gets right on tablets it never saw.

Arms (build_pr14.py; the inputs are pinned by SHA-256 in build_pr14.PINNED):
  a  lineara.xyz upstream master 9c81beb: its items_image_map.js and its 3,481 pictures (the local copies are
     blob-identical to 9c81beb's tree);
  b  PR #14's final state on top of 9c81beb: its items_image_map.js, and the 12 pictures it replaces. Ten of them
     carry sign boxes: HT Wa 1002-1005, the PH 3a facsimile, KH Wa 1017 and KH Wa 1018.
Everything else is equal:
- the SigLA and Linear B indexes;
- arm a's split of every tablet;
- the five folds by tablet of the kbase and kren runs (train_classifier_kfold.fold_of_stems, seed 7140; the 1,463
  tablets are the same, so the folds are identical);
- one class list: the 213 classes of the kbase run, plus '—' and '*561', which only arm b has enough examples of;
- the recipe of train_classifier_kfold_pr14.py, which is kbase's code: ConvNeXt-Tiny at 224 px on v3's canvases and
  augmentation, stage 1 with Linear B (12 epochs), stage 2 without (8 epochs), seeds 7140 + fold, no model selection.
Noise control a2: arm a again, with seeds 7140 + 100 + fold. It measures how far two runs on the same data differ.

What differs (build_pr14.py; the list is <WORK>/pr14/crop_diff.tsv). 127 of the 3,065 images that have classifier
crops differ. Arm a has 15,581 classifier crops and arm b 15,590; 271 of arm a's and 280 of arm b's have no
identical crop in the other arm. That makes 313 changes (a pair of crops, a removed crop or an added crop):
- 174 label changes on the same box, 81 of them ruling lines ('10' -> '—');
- 16 box changes and 20 box-and-label changes;
- 28 crops on replaced pictures;
- 33 boxes removed and 42 added.
Of the 313, 228 lie in the fixed split's train tablets, 53 in val and 32 in the held-out documents. In the k-fold
design every crop is held out once.

Evaluation. Every fold's model reads only tablets it never saw, and the crops are identical in every run:
  new  every classifier crop of arm b's index (PR #14's boxes, labels and pictures): the corrected labels;
  old  every classifier crop of arm a's index: the old labels.
Metric: top-1 on the Linear A classes (Linear B classes masked), photographs and drawings pooled. The difference is
B - A.
Test: compare_kfold_v3r.tablet_tests.
- p: two-sided, from a tablet-level sign-flip test. Each tablet's difference in correct crops is flipped as a block:
  exactly when at most 16 tablets differ, otherwise with 200,000 random flips.
- Interval: 95 % percentile interval from 10,000 tablet bootstrap resamples.
- Each group draws from its own generator, seeded with 20261011 and the CRC-32 of the group's name, so a group's
  numbers do not depend on which other groups are computed.

Groups:
  PRIMARY    new|unchanged|both: the crops identical in both arms (same picture, box and label), hence the same under
             both label sets: 15,310 crops. Neither arm is right on them by construction. The group asks whether
             training on the corrected maps changes what the reader gets right beyond the crops the corrections touch.
  secondary  new|all|both: every crop of the corrected set. Its vocabulary crops (below) favour arm b by
               construction, so it is reported and does not enter the verdict;
             new|all per view; old|all|both and old|all per view: the old labels;
             new|changed|both: the corrected set's 280 changed crops;
             new|vocab|both: labels that only arm b learns as a class ('—' 89 crops, '*561' 6). Arm a has no or too
               few examples of them, so on the corrected labels it is wrong on them by construction;
             new|changed_other|both: the other changed crops;
             old|changed|both, and old|vocab|both: labels that only arm a learns ('*' and '*560', 16 crops), which
               favour arm a on the old labels by construction;
             new|heldout|both: the 24 held-out documents of config.HELDOUT_DOCS;
             new|<site>|both: every site with at least 100 crops.
             Secondary groups are not corrected for their number and do not enter the verdict.
An earlier draft of this design took every crop of the corrected set as the primary. It was set aside before any arm
was trained, because its 95 vocabulary crops alone would make arm b better.

Decision rule (alpha 0.05, two-sided), on the primary:
1. If p >= 0.05, the verdict is NO_MEASURABLE_CHANGE, and the interval bounds the effect.
2. A p < 0.05 counts only if the noise control (a against a2 on the same crops) has p >= 0.05 and a smaller absolute
   difference. Otherwise the verdict is NOT_DECIDABLE (PENDING_NOISE_CONTROL until a2 has run).
3. A difference that counts is a GAIN (B > A) or a HARM (B < A).
The changed crops are described, not decided: on them the two label sets disagree, and each arm is right by
construction where only it learns the label.

Expectation, stated before any run:
- the unchanged crops are not expected to move: the corrections change about 2 % of the lineara.xyz training crops,
  and in the kbase / kren comparison the tablet-bootstrap interval was about +-0.5 points on 13,238 crops;
- on the corrected set, the vocabulary crops alone could make all crops up to 0.6 points better for arm b (95 of
  15,590 crops).

Claim ceiling. The comparison measures agreement with lineara.xyz's labels (PR #14's or 9c81beb's) for the
classifier given the true boxes. It says nothing about:
- the detector, word breaks or the end-to-end reader;
- whether PR #14's readings are right; that rests on the PR's own evidence (crops of the printed GORILA pages and
  overlays of the maps on the site's pictures).
One run per arm, plus the noise control, cannot separate small data effects from run-to-run variation. Differences
under about half a point are not resolvable.

Usage: compare_kfold_pr14.py [A B [A2]]   (default: a b; the noise control A2 defaults to a2 when A is a, and is
used once its results exist)
Output: <WORK>/pr14/results/compare_kfold_pr14_<A>_vs_<B>.json
"""
import json
import re
import sys
import zlib
from collections import defaultdict

import numpy as np

from build_pr14 import PR14
from compare_v3r import mcnemar, site
from config import HELDOUT_DOCS, stem

ALPHA = 0.05
SEED = 20261011
PRIMARY, ALL_NEW = "new|unchanged|both", "new|all|both"
NOISE_GROUPS = (PRIMARY, ALL_NEW, "old|all|both")
FIELDS = ("set", "key", "pos", "doc", "kind", "label", "top1", "top5")


# ----------------------------------------------------------------------------- the decision rule (torch-free)

def counts(h: dict, noise: dict | None) -> bool:
    """A significant difference counts only if the noise control on the same group is not significant and smaller."""
    return noise is not None and noise["signflip_p"] >= ALPHA and abs(noise["diff_top1"]) < abs(h["diff_top1"])


def verdict(primary: dict, noise_primary: dict | None = None) -> dict:
    """The registered decision rule. primary: {'diff_top1': B - A, 'signflip_p': p} on the unchanged crops;
    noise_primary: A against A2 on the same crops (None until the noise control has run)."""
    if primary["signflip_p"] >= ALPHA:
        v = "NO_MEASURABLE_CHANGE"
    elif noise_primary is None:
        v = "PENDING_NOISE_CONTROL"
    elif not counts(primary, noise_primary):
        v = "NOT_DECIDABLE"
    else:
        v = "GAIN" if primary["diff_top1"] > 0 else "HARM"
    return {"verdict": v}


def group_keys(rec: dict, changed: bool, vocab: bool, heldout_stems: set) -> list:
    """The groups one evaluation record belongs to (rec: set, doc, kind)."""
    s, kind = rec["set"], rec["kind"]
    keys = [f"{s}|all|{kind}", f"{s}|all|both", f"{s}|{'changed' if changed else 'unchanged'}|both"]
    if vocab:
        keys.append(f"{s}|vocab|both")
    if s == "new":
        if changed and not vocab:
            keys.append("new|changed_other|both")
        if stem(rec["doc"]) in heldout_stems:
            keys.append("new|heldout|both")
        keys.append(f"new|{site(rec['doc'])}|both")
    return keys


# ----------------------------------------------------------------------------- loading and testing

def load(tag: str, k: int) -> dict:
    """Evaluation records of one run: {(set, key, pos): record}."""
    out = {}
    for f in range(k):
        d = np.load(PR14 / "results" / f"kfold_{tag}" / f"probs_f{f}.npz")
        cols = {c: d[c].tolist() for c in FIELDS}
        for i in range(len(cols["set"])):
            r = {c: cols[c][i] for c in FIELDS}
            out[(r["set"], r["key"], int(r["pos"]))] = r
    return out


def compare(A: dict, B: dict, groups: dict, tablet_tests) -> dict:
    res = {}
    for g, ids in sorted(groups.items()):
        n = len(ids)
        a1 = [A[i]["top1"] for i in ids]; b1 = [B[i]["top1"] for i in ids]
        only_a = sum(x and not y for x, y in zip(a1, b1)); only_b = sum(y and not x for x, y in zip(a1, b1))
        r = {"n": n, "top1_a": sum(a1) / n, "top1_b": sum(b1) / n,
             "top5_a": sum(A[i]["top5"] for i in ids) / n, "top5_b": sum(B[i]["top5"] for i in ids) / n,
             "diff_top1": (sum(b1) - sum(a1)) / n, "only_a": only_a, "only_b": only_b,
             "mcnemar_p": mcnemar(only_a, only_b)}
        if n >= 30:
            rng = np.random.default_rng([SEED, zlib.crc32(g.encode("utf-8"))])
            r.update(tablet_tests([(stem(A[i]["doc"]), A[i]["top1"], B[i]["top1"]) for i in ids], rng))
        res[g] = r
    return res


def main():
    from compare_kfold_v3r import tablet_tests   # imports torch (through train_classifier_kfold); runtime only
    args = sys.argv[1:]
    a_tag, b_tag = (args[0], args[1]) if len(args) >= 2 else ("a", "b")
    c_tag = args[2] if len(args) >= 3 else ("a2" if a_tag == "a" else None)
    read = lambda name: json.loads((PR14 / name).read_text(encoding="utf-8"))  # noqa: E731
    k = read("folds.json")["k"]
    cl, ev, man = read("classes.json"), read("eval_sets.json"), read("manifest.json")
    A, B = load(a_tag, k), load(b_tag, k)
    if A.keys() != B.keys() or any((A[i]["label"], A[i]["doc"], A[i]["kind"]) != (B[i]["label"], B[i]["doc"],
                                                                                  B[i]["kind"]) for i in A):
        raise SystemExit("the two runs scored different crops")
    n_new = sum(1 for i in A if i[0] == "new"); n_old = sum(1 for i in A if i[0] == "old")
    if (n_new, n_old) != (man["classifier_crops"]["b"], man["classifier_crops"]["a"]):
        raise SystemExit(f"evaluation sets of {n_new} / {n_old} crops, the indexes have "
                         f"{man['classifier_crops']['b']} / {man['classifier_crops']['a']}")
    changed = {("new", k_, p) for k_, p in ev["changed_new"]} | {("old", k_, p) for k_, p in ev["changed_old"]}
    vocab = {"new": set(cl["only_in_b"]), "old": set(cl["only_in_a"])}
    heldout_stems = {stem(d) for d in HELDOUT_DOCS}
    groups = defaultdict(list)
    for i in sorted(A):
        for g in group_keys(A[i], i in changed, A[i]["label"] in vocab[i[0]], heldout_stems):
            groups[g].append(i)
    groups = {g: ids for g, ids in groups.items() if not re.fullmatch(r"new\|[A-Z]+\|both", g) or len(ids) >= 100}
    res = compare(A, B, groups, tablet_tests)
    # The unchanged crops are the same crops in both sets. On a changed image their two records come from two rows
    # with identical canvases, read in different batches, so a near tie may rarely flip; report any difference.
    gap = {t: abs(res[PRIMARY][f"top1_{t}"] - res["old|unchanged|both"][f"top1_{t}"]) * res[PRIMARY]["n"]
           for t in ("a", "b")}
    if res[PRIMARY]["n"] != res["old|unchanged|both"]["n"] or max(gap.values()) > 0.5:
        print(f"note: the unchanged crops read differently in the two sets: {res[PRIMARY]['n']} vs "
              f"{res['old|unchanged|both']['n']} crops, correct-count gaps {gap}")
    noise = None
    if c_tag and (PR14 / "results" / f"kfold_{c_tag}").exists():
        C = load(c_tag, k)
        if C.keys() != A.keys():
            raise SystemExit("the noise control scored different crops")
        noise = compare(A, C, {g: groups[g] for g in NOISE_GROUPS}, tablet_tests)
    dec = verdict(res[PRIMARY], noise[PRIMARY] if noise else None)
    net = {g: res[g]["only_b"] - res[g]["only_a"] for g in (PRIMARY, "new|vocab|both", "new|changed_other|both",
                                                             "old|vocab|both") if g in res}
    out = {"a": a_tag, "b": b_tag, "noise_control": c_tag if noise else None, "primary": PRIMARY, **dec,
           "net_correct_b_minus_a": net, "groups": res, "noise": noise}
    path = PR14 / "results" / f"compare_kfold_pr14_{a_tag}_vs_{b_tag}.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    order = [PRIMARY, ALL_NEW, "new|all|photo", "new|all|drawing", "new|changed|both", "new|vocab|both",
             "new|changed_other|both", "new|heldout|both", "old|all|both", "old|all|photo", "old|all|drawing",
             "old|changed|both", "old|vocab|both"]
    rows = [(g, res[g]) for g in order if g in res] + [(g, r) for g, r in sorted(res.items()) if g not in order
                                                       and g.startswith("new|")]
    rows += [(f"noise {g}", r) for g, r in (noise or {}).items()]
    for g, r in rows:
        extra = (f"  tablets {r['tablets']:>4} sign-flip p {r['signflip_p']:.4f}  diff {r['diff_top1']:+.4f} "
                 f"[{r['diff_ci95'][0]:+.4f}, {r['diff_ci95'][1]:+.4f}]") if "signflip_p" in r else ""
        print(f"{g:<26} n {r['n']:>5}  top1 {r['top1_a']:.4f} -> {r['top1_b']:.4f}  only A {r['only_a']:>4} "
              f"only B {r['only_b']:>4}  McNemar p {r['mcnemar_p']:.4f}" + extra)
    print(f"verdict ({PRIMARY}): {dec['verdict']}; net correct crops B - A: {net}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
