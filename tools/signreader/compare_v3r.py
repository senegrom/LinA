"""Paired comparison of two v3r runs on the same test signs (train_classifier_v3r.py results files).

Usage: compare_v3r.py TAG_A TAG_B   (e.g. base r2)
For each test view (photo, drawing) and for the render test split: top-1 and top-5 of both runs on the same
ground-truth boxes, the signs only one run gets right, and an exact two-sided McNemar p (binomial on the discordant
pairs). Also split by site (the document's letter prefix) for the photo and drawing views.
"""
import json
import math
import re
import sys
from collections import defaultdict

from config import WORK


def mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def site(doc: str) -> str:
    m = re.match(r"[A-Z]+", doc)
    return m.group(0) if m else doc


def main():
    a_tag, b_tag = sys.argv[1], sys.argv[2]
    A = json.loads((WORK / "results" / f"classifier_v3r_{a_tag}.json").read_text(encoding="utf-8"))
    B = json.loads((WORK / "results" / f"classifier_v3r_{b_tag}.json").read_text(encoding="utf-8"))
    out = {"a": a_tag, "b": b_tag}
    for split in ("test", "test_render"):
        ia, ib = A.get(split + "_items"), B.get(split + "_items")
        if not ia or not ib:
            continue
        if [(x["doc"], x["label"]) for x in ia] != [(x["doc"], x["label"]) for x in ib]:
            raise SystemExit(f"{split}: the two runs scored different signs")
        groups = defaultdict(list)
        for x, y in zip(ia, ib):
            groups[x["kind"]].append((x, y))
            if split == "test":
                groups[f"{x['kind']}|{site(x['doc'])}"].append((x, y))
        res = {}
        for g, pairs in sorted(groups.items()):
            n = len(pairs)
            a1 = sum(x["top1"] for x, _ in pairs); b1 = sum(y["top1"] for _, y in pairs)
            only_a = sum(x["top1"] and not y["top1"] for x, y in pairs)
            only_b = sum(y["top1"] and not x["top1"] for x, y in pairs)
            res[g] = {"n": n, "top1_a": a1 / n, "top1_b": b1 / n,
                      "top5_a": sum(x["top5"] for x, _ in pairs) / n, "top5_b": sum(y["top5"] for _, y in pairs) / n,
                      "only_a": only_a, "only_b": only_b, "mcnemar_p": mcnemar(only_a, only_b)}
        out[split] = res
    path = WORK / "results" / f"compare_v3r_{a_tag}_vs_{b_tag}.json"
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    for split in ("test", "test_render"):
        for g, r in out.get(split, {}).items():
            if "|" in g and r["n"] < 20:
                continue
            print(f"{split:<11} {g:<14} n {r['n']:>5}  top1 {r['top1_a']:.3f} -> {r['top1_b']:.3f}  top5 "
                  f"{r['top5_a']:.3f} -> {r['top5_b']:.3f}  only A {r['only_a']:>3} only B {r['only_b']:>3}  "
                  f"McNemar p {r['mcnemar_p']:.4f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
