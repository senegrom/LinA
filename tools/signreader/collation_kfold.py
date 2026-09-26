"""Collation over the whole lineara.xyz image set, from the cross-validated readers (train_classifier_kfold.py): every
box is read by a model that never saw its tablet. Two checks, each with a positive control.

1. Misregistered image maps. The labels of an image map follow the transcription order. If the boxes of a stretch sit
   one sign off (box k on sign k-1), the reader's readings fit the shifted labels better than the given ones. For each
   image and offset o in {-1, +1}, the evidence of box k is log p_k(label_{k+o}) - log p_k(label_k). It is summed over
   every run of W = 4 consecutive boxes, and the image's score is its best run. Control: in images the check leaves
   alone, a random run of 6 to 12 boxes is shifted by one and the image scored again (recall); the unshifted images
   give the false-alarm rate.
2. Transcription errors. A wrong transcribed label is wrong in every image of the tablet, while a reader error or a
   misplaced box usually shows in one image only. For paired signs (the tablet's one photograph and one drawing, same
   label sequence), a box pair is flagged when both views prefer the same other sign by a log-probability margin of at
   least THETA. Single-view flags (margin >= THETA in one image) are reported too. Control: labels are corrupted at 5 %
   (random frequent sign, or 'near': numeral one stroke off / same consonant series). The same wrong label goes into
   both views, as a real error would.
Outputs (results/kfold/): collation_kfold.json (control curves, counts), misregistration.tsv (images by score),
collation_flags.tsv (flagged paired signs, strongest first).
"""
import json
import random
import sys
from collections import Counter, defaultdict

import numpy as np

from collation_control import NUMERAL_STEPS, consonant, corrupt
from config import WORK

KDIR = WORK / "results" / "kfold"
W = 4
THETAS = (0.5, 1.0, 1.5, 2.0, 3.0)
SHIFT_THRESHOLDS = (4.0, 6.0, 8.0, 10.0, 14.0)
SEED = 715


def load():
    parts = [np.load(p, allow_pickle=False) for p in sorted(KDIR.glob("probs_f*.npz"))]
    classes = [str(c) for c in parts[0]["classes"]]
    cols = {k: np.concatenate([p[k] for p in parts]) for k in ("key", "pos", "label", "kind", "doc")}
    logp = np.concatenate([p["logp"].astype(np.float32) for p in parts])
    return classes, cols, logp


def run_score(ev: np.ndarray) -> float:
    """Best sum of W consecutive evidence values (the whole sequence if shorter)."""
    if len(ev) == 0:
        return float("-inf")
    if len(ev) < W:
        return float(ev.sum())
    c = np.concatenate([[0.0], np.cumsum(ev)])
    return float((c[W:] - c[:-W]).max())


def shift_score(lp: np.ndarray, lab_idx: list) -> tuple:
    """(best score over o = -1, +1, offset). lab_idx: class index per box (None if outside the classes)."""
    best = (float("-inf"), 0)
    n = len(lab_idx)
    for o in (-1, 1):
        ev = []
        for k in range(n):
            j = k + o
            if 0 <= j < n and lab_idx[k] is not None and lab_idx[j] is not None and lab_idx[j] != lab_idx[k]:
                ev.append(lp[k, lab_idx[j]] - lp[k, lab_idx[k]])
            else:
                ev.append(0.0)
        best = max(best, (run_score(np.asarray(ev)), o))
    return best


def main():
    classes, cols, logp = load()
    cidx = {c: i for i, c in enumerate(classes)}
    images = defaultdict(list)
    for r in range(len(logp)):
        images[str(cols["key"][r])].append(r)
    for k in images:
        images[k].sort(key=lambda r: int(cols["pos"][r]))
    rng = random.Random(SEED)
    out = {"boxes": int(len(logp)), "images": len(images), "window": W}

    # ---- 1. misregistration
    scores = {}
    for key, rows in images.items():
        lab = [cidx.get(str(cols["label"][r])) for r in rows]
        scores[key] = shift_score(logp[rows], lab)
    ranked = sorted(scores.items(), key=lambda kv: -kv[1][0])
    with (KDIR / "misregistration.tsv").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("image\tkind\tboxes\tscore\toffset\n")
        for key, (s, o) in ranked:
            r0 = images[key][0]
            fh.write(f"{key}\t{cols['kind'][r0]}\t{len(images[key])}\t{s:.2f}\t{o:+d}\n")
    clean = [k for k, (s, _) in scores.items() if s < min(SHIFT_THRESHOLDS) and len(images[k]) >= 8]
    ctrl = {str(t): [0, 0, 0] for t in SHIFT_THRESHOLDS}   # shifted images caught, total, false alarms among clean
    for key in clean:
        rows = images[key]
        lab = [cidx.get(str(cols["label"][r])) for r in rows]
        n = len(rows)
        L = rng.randint(6, min(12, n - 1))
        a = rng.randint(0, n - L)
        o = rng.choice((-1, 1))
        shifted = list(lab)
        for k in range(a, a + L):
            j = k - o                      # box k now carries the label of box k - o: the boxes sit one sign off
            if 0 <= j < n:
                shifted[k] = lab[j]
        s_shift = shift_score(logp[rows], shifted)[0]
        for t in SHIFT_THRESHOLDS:
            c = ctrl[str(t)]
            c[0] += int(s_shift >= t); c[1] += 1
    for t in SHIFT_THRESHOLDS:
        fa = sum(1 for k, (s, _) in scores.items() if len(images[k]) >= 8 and s >= t)
        ctrl[str(t)][2] = fa
    out["misregistration"] = {
        "control": {t: {"recall": c[0] / max(c[1], 1), "images_at_or_above": c[2]} for t, c in ctrl.items()},
        "clean_images_used": len(clean), "top": [(k, round(s, 2), o) for k, (s, o) in ranked[:40]]}

    # ---- 2. transcription collation on paired signs
    by_doc = defaultdict(dict)
    for key, rows in images.items():
        by_doc[str(cols["doc"][rows[0]])].setdefault(str(cols["kind"][rows[0]]), []).append(key)
    pairs = []                           # (photo row, drawing row)
    for doc, kinds in by_doc.items():
        if len(kinds.get("photo", [])) != 1 or len(kinds.get("drawing", [])) != 1:
            continue
        rp, rd = images[kinds["photo"][0]], images[kinds["drawing"][0]]
        if [str(cols["label"][r]) for r in rp] == [str(cols["label"][r]) for r in rd]:
            pairs += list(zip(rp, rd))
    top = logp.argmax(1)
    labels_all = [str(x) for x in cols["label"]]
    train_counts = Counter(labels_all)
    frequent = [l for l, _ in train_counts.most_common() if l in cidx and l != "RARE"][:40]
    by_series = defaultdict(list)
    for l in classes:
        c = consonant(l)
        if c is not None and train_counts.get(l, 0) >= 8:
            by_series[c].append(l)

    def margins(r: int, label: str):
        j = cidx.get(label)
        return None if j is None else float(logp[r, top[r]] - logp[r, j])

    def flagged(rp: int, rd: int, label: str, theta: float) -> tuple:
        mp, md = margins(rp, label), margins(rd, label)
        single = (mp is not None and mp >= theta) or (md is not None and md >= theta)
        both = (mp is not None and md is not None and mp >= theta and md >= theta and top[rp] == top[rd])
        return single, both

    readable = [(rp, rd) for rp, rd in pairs if labels_all[rp] in cidx]
    curves = {}
    for regime in ("random", "near"):
        tall = {t: [0, 0, 0, 0, 0, 0] for t in THETAS}  # planted, caught single, caught both, clean, ff single, ff both
        for draw in range(10):
            planted = set(rng.sample(range(len(readable)), max(1, round(0.05 * len(readable)))))
            for i, (rp, rd) in enumerate(readable):
                gold = labels_all[rp]
                if i in planted:
                    wrong = corrupt(gold, regime, frequent, by_series, rng)
                    for t in THETAS:
                        s, b = flagged(rp, rd, wrong, t)
                        tall[t][0] += 1; tall[t][1] += int(s); tall[t][2] += int(b)
                else:
                    for t in THETAS:
                        s, b = flagged(rp, rd, gold, t)
                        tall[t][3] += 1; tall[t][4] += int(s); tall[t][5] += int(b)
        curves[regime] = {str(t): {"recall_single": v[1] / v[0], "recall_both": v[2] / v[0],
                                    "false_per_1000_single": 1000 * v[4] / v[3],
                                    "false_per_1000_both": 1000 * v[5] / v[3]} for t, v in tall.items()}
    out["collation"] = {"paired_signs": len(pairs), "readable": len(readable), "curves": curves}
    natural = []
    for rp, rd in readable:
        gold = labels_all[rp]
        mp, md = margins(rp, gold), margins(rd, gold)
        if top[rp] == top[rd] and mp >= 1.0 and md >= 1.0:
            natural.append((min(mp, md), rp, rd))
    natural.sort(key=lambda x: -x[0])
    with (KDIR / "collation_flags.tsv").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("min_margin\tdoc\tposition\ttranscribed\treader\tphoto_image\tdrawing_image\tmargin_photo\tmargin_drawing\n")
        for m, rp, rd in natural:
            fh.write(f"{m:.2f}\t{cols['doc'][rp]}\t{int(cols['pos'][rp])}\t{labels_all[rp]}\t{classes[top[rp]]}\t"
                     f"{cols['key'][rp]}\t{cols['key'][rd]}\t{margins(rp, labels_all[rp]):.2f}\t"
                     f"{margins(rd, labels_all[rd]):.2f}\n")
    out["collation"]["natural_both_view_flags_theta_1"] = len(natural)
    (KDIR / "collation_kfold.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"boxes {out['boxes']} in {out['images']} images; paired signs {len(pairs)} ({len(readable)} readable)")
    print("misregistration control (recall of planted one-sign shifts | images at or above threshold):")
    for t, c in out["misregistration"]["control"].items():
        print(f"  score >= {t}: recall {c['recall']:.2f} | images {c['images_at_or_above']}")
    print("top misregistration scores:", out["misregistration"]["top"][:12])
    for regime, cv in curves.items():
        print(f"collation control, {regime}:")
        for t, c in cv.items():
            print(f"  theta {t}: single recall {c['recall_single']:.2f} false/1000 {c['false_per_1000_single']:.1f} | "
                  f"both recall {c['recall_both']:.2f} false/1000 {c['false_per_1000_both']:.1f}")
    print(f"natural both-view flags at theta 1.0: {len(natural)} (collation_flags.tsv)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
