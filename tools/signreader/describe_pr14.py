"""PR #14 comparison, step 4 (descriptive, written after the registered test had run): where the secondary differences
of compare_kfold_pr14.py come from. Nothing here enters the verdict.

- the ruling lines that 9c81beb stores as the numeral 10 ('10' -> '—'), apart from the other changed crops, on both
  label sets;
- what arm b calls '—', and the unchanged crops labelled '10' (does the new class take genuine tens?);
- every site's unchanged crops, arm a against arm b and against the noise control a2.
The tests are compare_kfold_v3r.tablet_tests; each group draws from its own generator (compare_kfold_pr14.SEED and the
CRC-32 of the group's name). The site rows are uncorrected for their number.

Usage: describe_pr14.py [A B A2]   (default: a b a2)
Output: <WORK>/pr14/results/describe_pr14_<A>_vs_<B>.json
"""
import json
import sys
import zlib
from collections import Counter, defaultdict

import numpy as np

from build_pr14 import PR14
from compare_kfold_pr14 import SEED, load
from compare_v3r import site
from config import stem


def preds(tag: str, k: int) -> dict:
    """Arm `tag`'s top-1 label per evaluation record."""
    out = {}
    for f in range(k):
        d = np.load(PR14 / "results" / f"kfold_{tag}" / f"probs_f{f}.npz")
        for s, key, pos, p in zip(d["set"].tolist(), d["key"].tolist(), d["pos"].tolist(), d["pred"].tolist()):
            out[(s, key, int(pos))] = p
    return out


def row(name: str, ids: list, X: dict, Y: dict, tablet_tests) -> dict:
    n = len(ids)
    x = sum(X[i]["top1"] for i in ids); y = sum(Y[i]["top1"] for i in ids)
    r = {"n": n, "correct": [x, y], "only": [sum(X[i]["top1"] and not Y[i]["top1"] for i in ids),
                                            sum(Y[i]["top1"] and not X[i]["top1"] for i in ids)]}
    if n:
        r["diff_top1"] = (y - x) / n
    if n >= 30:
        r.update(tablet_tests([(stem(X[i]["doc"]), X[i]["top1"], Y[i]["top1"]) for i in ids],
                              np.random.default_rng([SEED, zlib.crc32(name.encode("utf-8"))])))
    test = (f"  p {r['signflip_p']:.4f} [{r['diff_ci95'][0]:+.4f}, {r['diff_ci95'][1]:+.4f}]"
            if "signflip_p" in r else "")
    print(f"{name:<36} n {n:>5}  correct {x:>5} -> {y:>5}  net {y - x:+4d}" + test)
    return r


def main():
    from compare_kfold_v3r import tablet_tests   # imports torch (through train_classifier_kfold); runtime only
    a_tag, b_tag, c_tag = sys.argv[1:4] if len(sys.argv) >= 4 else ("a", "b", "a2")
    read = lambda name: json.loads((PR14 / name).read_text(encoding="utf-8"))  # noqa: E731
    k = read("folds.json")["k"]
    ev = read("eval_sets.json")
    A, B, C = load(a_tag, k), load(b_tag, k), load(c_tag, k)
    PB = preds(b_tag, k)
    changed = {("new", k_, p) for k_, p in ev["changed_new"]} | {("old", k_, p) for k_, p in ev["changed_old"]}
    diff = [ln.split("\t") for ln in (PR14 / "crop_diff.tsv").read_text(encoding="utf-8").splitlines()]
    rows = [dict(zip(diff[0], r)) for r in diff[1:]]
    relabelled = [r for r in rows if r["label_a"] == "10" and r["label_b"] == "—"]   # one of them also moves its box
    ruling = {("old", r["image"], int(r["pos_a"])) for r in relabelled}
    ruling |= {("new", r["image"], int(r["pos_b"])) for r in relabelled}
    out = {"a": a_tag, "b": b_tag, "noise_control": c_tag, "groups": {}, "sites_unchanged": {}}
    g = out["groups"]
    for s in ("new", "old"):
        ch = [i for i in sorted(A) if i[0] == s and i in changed]
        g[f"{s}|changed|ruling"] = row(f"{s}|changed|ruling", [i for i in ch if i in ruling], A, B, tablet_tests)
        g[f"{s}|changed|other"] = row(f"{s}|changed|other", [i for i in ch if i not in ruling], A, B, tablet_tests)
    new = [i for i in sorted(A) if i[0] == "new"]
    unch = [i for i in new if i not in changed]
    called = Counter(A[i]["label"] for i in new if PB[i] == "—")
    out["b_calls_ruling"] = {"total": sum(called.values()), "by_label": dict(called.most_common())}
    print(f"arm {b_tag} reads '—' on {sum(called.values())} crops of the corrected set: {dict(called.most_common())}")
    tens = [i for i in unch if A[i]["label"] == "10"]
    g["new|unchanged|10"] = row("new|unchanged|10", tens, A, B, tablet_tests)
    g["new|unchanged|10 noise"] = row("new|unchanged|10 noise", tens, A, C, tablet_tests)
    by_site = defaultdict(list)
    for i in unch:
        by_site[site(A[i]["doc"])].append(i)
    for s, ids in sorted(by_site.items(), key=lambda x: -len(x[1])):
        if len(ids) >= 100:
            out["sites_unchanged"][s] = {
                "b": row(f"new|{s}|unchanged", ids, A, B, tablet_tests),
                "noise": row(f"new|{s}|unchanged noise", ids, A, C, tablet_tests),
                "b_by_view": {v: row(f"new|{s}|unchanged|{v}", [i for i in ids if A[i]["kind"] == v], A, B,
                                     tablet_tests) for v in ("photo", "drawing")}}
    path = PR14 / "results" / f"describe_pr14_{a_tag}_vs_{b_tag}.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
