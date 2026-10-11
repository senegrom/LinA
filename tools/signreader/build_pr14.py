"""PR #14 comparison, step 1 (data; nothing is trained here): the lineara.xyz datasets of the two arms, the folds and
classes both arms share, and the crop-level differences between the arms.

Why. lineara.xyz pull request #14 (mwenge/lineara.xyz#14) corrects labels and boxes in items_image_map.js and replaces
12 pictures, 10 of which carry sign boxes. compare_kfold_pr14.py registers a test of whether training the reader on
the corrected maps and pictures changes its held-out accuracy. This script fixes the data of both arms before either
arm is trained.

Arms:
  a  upstream master 9c81beb. Its items_image_map.js is read from a git clone that has the commit (--clone). Its
     pictures are the local copies in data/intake/upstream/lineara_files/images; each file is checked against the blob
     of 9c81beb's tree.
  b  PR #14's final state (the built tree, --pr-state). Its items_image_map.js is used, and so is each of its pictures
     whose blob differs from 9c81beb's. Those pictures are copied to <WORK>/pr14/images_b; the local pictures are never
     overwritten.
The inputs are pinned by SHA-256 (PINNED). Other inputs are refused unless --unpinned is given.

Everything else is shared by both arms:
- splits: arm b keeps arm a's split of every tablet (build_dataset.default_splits of arm a's map);
- folds: train_classifier_kfold.fold_of_stems (seed 7140, five folds) over arm a's lineara.xyz tablets that have a
  box the classifier uses;
- classes: the labels with at least MIN_TRAIN train canvases in either arm, counted as v3 and v3r count them (the
  lineara.xyz train split, plus SigLA and Linear B train boxes);
- the SigLA and Linear B indexes (<WORK>/data/index_sigla.json and index_lb.json), also pinned.

Crop differences. Within each image, the kept boxes of the two arms are aligned by `align_boxes`:
1. identical boxes (same coordinates and label);
2. the same box with another label;
3. overlapping boxes (IoU >= 0.3, best overlap first);
4. the rest are removed (arm a only) or added (arm b only).
Where the picture was replaced, the boxes are paired by position, since their coordinates refer to different pictures.
Every crop on a replaced picture counts as changed.

Outputs, all under <WORK>/pr14/ (nothing else in <WORK> is written):
  items_image_map_a.json, items_image_map_b.json  the parsed maps
  images_b/                                        arm b's replaced pictures
  data/index_a.json, data/index_b.json             build_dataset.py's format
  folds.json, classes.json                         shared by every run
  eval_sets.json                                   the changed images, and the changed crops of each evaluation set
  crop_diff.tsv                                    one row per crop that differs between the arms
  crop_diff_images.tsv                             one row per changed image: counts by kind of change
  manifest.json                                    input hashes, checks and counts
Usage: build_pr14.py --clone DIR --pr-state DIR [--unpinned]
"""
import argparse
import hashlib
import json
import random
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from build_dataset import build_index, default_splits, doc_of, image_path
from config import LINEARA_IMAGES, WORK, stem
from extract_imagemaps import map_source, parse_map

PR14 = WORK / "pr14"
# The same constants as train_classifier_v2 (EXCLUDE, MIN_TRAIN) and train_classifier_kfold (K, SEED); they are copied
# so that this module stays importable without torch. train_classifier_kfold_pr14.py asserts that they agree.
EXCLUDE = {"UNIDENTIFIED", "LB:UNLABELLED", "LB:OTHER"}
MIN_TRAIN = 8
K, FOLD_SEED = 5, 7140
IOU_MIN = 0.3

PINNED = {
    "a_rev": "9c81beba669a4ffec3f5b29d4e7748d02c060eff",
    "a_map_sha256": "162b1a0e8a32b5dbde24adb0cc8140109490f33f6a9968894ceea9f22c131b21",
    "b_map_sha256": "b4f1e120dd8b01a7551c33aec8c5c747eb842ea8ac60869911aa45b81260c7eb",
    "b_pictures_sha256": {
        "HTWa1002-Facsimile.jpg": "4d4735ad06cf10ebad8edfd5ad88b7e485b0095c73dce3ee449f334ff40482f3",
        "HTWa1003-Facsimile.jpg": "d9372123b3df19c3ae3e2f0c3ff63e51869a5c6eb1ebe787ccc3c05302b1d690",
        "HTWa1004-Facsimile.jpg": "6dfa1d6b8bdd7579769aa9ff12c1e96933b6e308a042bfae86c0c089d63a54d0",
        "HTWa1005-Facsimile.jpg": "ed90391a4b5099f1b2b75d9f7d426740bda83209b500196f0c3b282777c78fcf",
        "HTWa1005-Inscription.jpg": "cfba7617a45f41dbf42d5ad2b8b101cddf5bb5b3417d567d0b5437940a3d16f8",
        "KHWa1017-Facsimile.jpg": "a30490f90b136f9cc8f85de9bd19bfdd2bccb2350fbdc2d02f41f14327c28642",
        "KHWa1017-Inscription.jpg": "b52491b7002d989b48aed9bb6048c37063ced6270ff0c44813903708d65a50f2",
        "KHWa1018-Facsimile.jpg": "f40ac560ab6d2cad5d7ea8a6fdf8e419abc7b9a6c6754888d1eb7c5e5dba36f8",
        "KHWa1018-Inscription.jpg": "2f305c962d9b0648c77f93b8cb5e5fee503dc613ce53c05f4eb4d00dfc78a6e5",
        "KHWa1020-Facsimile.jpg": "deed7141a20aca29a91fdc2d0e5cac86e7db63364cd9b1b0f52c899c7ff05dac",
        "KHWa1020-Inscription.jpg": "cd9bd366b64623bdc727cf35e43a9970e33f025d85738ecb06cdd76830ba315d",
        "PH3a-Facsimile.jpg": "ee539f180e97c2766ed74d5b60f23732b46ea2ab8c4d43928f351771b82d1a62",
    },
    "sigla_index_sha256": "104f31b635695b17412387de2d19d3b1011624a851510bf92b3a8515dba01d80",
    "lb_index_sha256": "241968c622e1f459f6fce1297b238ccc7dff1624dd77114b318dd0c5cfbf6662",
}
CHANGED_NEW = {"added", "label", "box", "box+label", "picture", "picture+label"}   # arm b positions that changed
CHANGED_OLD = {"removed", "label", "box", "box+label", "picture", "picture+label"}  # arm a positions that changed


# ----------------------------------------------------------------------------- pure helpers (tested without torch)

def iou(p, q) -> float:
    ix = max(0, min(p[2], q[2]) - max(p[0], q[0]))
    iy = max(0, min(p[3], q[3]) - max(p[1], q[1]))
    inter = ix * iy
    union = (p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - inter
    return inter / union if union > 0 else 0.0


def align_boxes(boxes_a: list, boxes_b: list, same_picture: bool = True) -> list:
    """Pair the kept boxes ([x0, y0, x1, y1, label, ...]) of one image in arms a and b. Returns
    (i, j, category, iou) rows, i / j being positions in boxes_a / boxes_b or None, sorted by j then i. Categories:
    same, label, box, box+label, removed, added; on a replaced picture: picture, picture+label, removed, added."""
    rows = []
    if not same_picture:
        n = min(len(boxes_a), len(boxes_b))
        for p in range(n):
            rows.append((p, p, "picture" if boxes_a[p][4] == boxes_b[p][4] else "picture+label", None))
        rows += [(i, None, "removed", None) for i in range(n, len(boxes_a))]
        rows += [(None, j, "added", None) for j in range(n, len(boxes_b))]
        return rows
    free_a, free_b = set(range(len(boxes_a))), set(range(len(boxes_b)))
    for key_len, cat in ((5, "same"), (4, "label")):
        pool = defaultdict(list)
        for i in sorted(free_a):
            pool[tuple(boxes_a[i][:key_len])].append(i)
        for j in sorted(free_b):
            cand = pool.get(tuple(boxes_b[j][:key_len]))
            if cand:
                i = cand.pop(0)
                free_a.discard(i); free_b.discard(j)
                rows.append((i, j, cat, 1.0))
    pairs = sorted(((iou(boxes_a[i], boxes_b[j]), i, j) for i in free_a for j in free_b), key=lambda t: (-t[0], t[1], t[2]))
    for v, i, j in pairs:
        if v < IOU_MIN:
            break
        if i in free_a and j in free_b:
            free_a.discard(i); free_b.discard(j)
            rows.append((i, j, "box" if boxes_a[i][4] == boxes_b[j][4] else "box+label", round(v, 3)))
    rows += [(i, None, "removed", None) for i in sorted(free_a)]
    rows += [(None, j, "added", None) for j in sorted(free_b)]
    return sorted(rows, key=lambda r: (r[1] if r[1] is not None else 10 ** 9, r[0] if r[0] is not None else -1))


def fold_of_stems(stems) -> dict:
    """train_classifier_kfold.fold_of_stems: sorted tablets, shuffled with seed 7140, dealt into five folds."""
    order = sorted(stems)
    random.Random(FOLD_SEED).shuffle(order)
    return {s: i % K for i, s in enumerate(order)}


def classifier_boxes(im: dict) -> list:
    """Positions of an image's boxes that v3's canvas store keeps (label not excluded, at least 3 px each way)."""
    return [p for p, b in enumerate(im["boxes"]) if b[4] not in EXCLUDE and b[2] - b[0] >= 3 and b[3] - b[1] >= 3]


def train_label_counts(*indexes) -> Counter:
    """Labels of the train-split boxes v3's store keeps, over the given index image dicts."""
    out = Counter()
    for images in indexes:
        for im in images.values():
            if im["split"] == "train":
                out.update(im["boxes"][p][4] for p in classifier_boxes(im))
    return out


# ----------------------------------------------------------------------------- inputs

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def tree_blobs(clone: Path, rev: str) -> dict:
    out = subprocess.run(["git", "-C", str(clone), "ls-tree", "-r", rev, "images/"], capture_output=True, check=True,
                         text=True, encoding="utf-8").stdout
    blobs = {}
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        blobs[path] = meta.split()[2]
    return blobs


def blob_ids(paths: list) -> list:
    if not paths:
        return []
    out = subprocess.run(["git", "hash-object", "--no-filters", "--stdin-paths"], input="\n".join(str(p) for p in paths),
                         capture_output=True, check=True, text=True).stdout.split()
    if len(out) != len(paths):
        raise SystemExit("git hash-object returned the wrong number of ids")
    return out


def check(ok: bool, what: str, unpinned: bool, problems: list) -> None:
    if not ok:
        problems.append(what)
        if not unpinned:
            raise SystemExit(f"input check failed: {what} (use --unpinned to build anyway)")


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", required=True, type=Path, help="a lineara.xyz git clone that has commit 9c81beb")
    ap.add_argument("--pr-state", required=True, type=Path, help="PR #14's built tree (items_image_map.js, images/)")
    ap.add_argument("--unpinned", action="store_true", help="build even if an input differs from PINNED")
    a = ap.parse_args()
    problems = []

    # arm a: the map at 9c81beb; the local pictures must be 9c81beb's
    src_a = map_source(a.clone, PINNED["a_rev"])
    check(sha256(src_a) == PINNED["a_map_sha256"], "arm a items_image_map.js differs from the pinned hash", a.unpinned,
          problems)
    raw_a = parse_map(src_a.decode("utf-8"))
    tree = tree_blobs(a.clone, PINNED["a_rev"])
    path_map = {}
    for line in (LINEARA_IMAGES.parent / "_path_map.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        orig, san, _ = line.split("\t")
        if orig.startswith("images/"):
            path_map[orig] = LINEARA_IMAGES.parent / san
    local = sorted(path_map)
    local_ids = dict(zip(local, blob_ids([path_map[p] for p in local])))
    mismatch = sorted(p for p in set(tree) | set(local_ids) if tree.get(p) != local_ids.get(p))
    check(not mismatch, f"{len(mismatch)} local pictures differ from 9c81beb's tree, e.g. {mismatch[:3]}", a.unpinned,
          problems)

    # arm b: the PR's map, and its pictures that differ from 9c81beb's
    src_b = (a.pr_state / "items_image_map.js").read_bytes()
    check(sha256(src_b) == PINNED["b_map_sha256"], "arm b items_image_map.js differs from the pinned hash", a.unpinned,
          problems)
    raw_b = parse_map(src_b.decode("utf-8"))
    pr_pics = sorted((a.pr_state / "images").glob("*.jpg"))
    pr_ids = dict(zip(pr_pics, blob_ids(pr_pics)))
    replaced = {}
    for p in pr_pics:
        if pr_ids[p] != tree.get(f"images/{p.name}"):
            replaced[p.stem] = p
    pic_hashes = {p.name: sha256(p.read_bytes()) for p in pr_pics}
    check(pic_hashes == PINNED["b_pictures_sha256"], "arm b pictures differ from the pinned set", a.unpinned, problems)
    out_img = PR14 / "images_b"
    out_img.mkdir(parents=True, exist_ok=True)
    for name, p in sorted(replaced.items()):
        shutil.copyfile(p, out_img / p.name)

    def find_b(name: str):
        return out_img / f"{name}.jpg" if name in replaced else image_path(name)

    # shared sources
    sigla_bytes = (WORK / "data" / "index_sigla.json").read_bytes()
    lb_bytes = (WORK / "data" / "index_lb.json").read_bytes()
    check(sha256(sigla_bytes) == PINNED["sigla_index_sha256"], "index_sigla.json differs from the pinned hash",
          a.unpinned, problems)
    check(sha256(lb_bytes) == PINNED["lb_index_sha256"], "index_lb.json differs from the pinned hash", a.unpinned,
          problems)
    sigla, lb = json.loads(sigla_bytes)["images"], json.loads(lb_bytes)["images"]

    # indexes: arm b keeps arm a's split of every tablet
    splits = default_splits(raw_a)
    new_stems = sorted({stem(doc_of(n)) for n in raw_b} - set(splits))
    if new_stems:
        raise SystemExit(f"arm b has tablets arm a's map lacks, which have no registered split: {new_stems[:5]}")
    index_a = build_index(raw_a)
    index_b = build_index(raw_b, find_image=find_b, splits=splits)
    ia, ib = index_a["images"], index_b["images"]

    # folds over arm a's classifier tablets
    stems_a = {stem(im["doc"]) for im in ia.values() if classifier_boxes(im)}
    stems_b = {stem(im["doc"]) for im in ib.values() if classifier_boxes(im)}
    if stems_b - stems_a:
        raise SystemExit(f"arm b has classifier tablets arm a lacks, which have no fold: {sorted(stems_b - stems_a)[:5]}")
    folds = fold_of_stems(stems_a)

    # classes: >= MIN_TRAIN train canvases in either arm
    counts_a, counts_b = train_label_counts(ia, sigla, lb), train_label_counts(ib, sigla, lb)
    cls_a = {l for l, n in counts_a.items() if n >= MIN_TRAIN}
    cls_b = {l for l, n in counts_b.items() if n >= MIN_TRAIN}
    classes = sorted(cls_a | cls_b) + ["RARE"]

    # crop differences
    diff_rows, image_rows, changed_images = [], [], []
    changed_new, changed_old = [], []
    for key in sorted(set(ia) | set(ib)):
        A, B = ia.get(key), ib.get(key)
        ba, bb = (A["boxes"] if A else []), (B["boxes"] if B else [])
        same_pic = bool(A and B and A["path"] == B["path"])
        if same_pic and [x[:5] for x in ba] == [x[:5] for x in bb]:
            continue
        im = A or B
        changed_images.append(key)
        rows = align_boxes(ba, bb, same_picture=same_pic) if (A and B) else \
            [(i, None, "removed", None) for i in range(len(ba))] + [(None, j, "added", None) for j in range(len(bb))]
        cls_pos_a = set(classifier_boxes(A)) if A else set()
        cls_pos_b = set(classifier_boxes(B)) if B else set()
        cnt = Counter()
        for i, j, cat, v in rows:
            in_a, in_b = i in cls_pos_a, j in cls_pos_b
            if cat != "same":
                diff_rows.append({"image": key, "doc": im["doc"], "kind": im["kind"], "split": im["split"],
                                  "fold": folds.get(stem(im["doc"]), ""), "change": cat,
                                  "pos_a": "" if i is None else i, "pos_b": "" if j is None else j,
                                  "label_a": "" if i is None else ba[i][4], "label_b": "" if j is None else bb[j][4],
                                  "box_a": "" if i is None else ",".join(str(x) for x in ba[i][:4]),
                                  "box_b": "" if j is None else ",".join(str(x) for x in bb[j][:4]),
                                  "iou": "" if v is None else v, "classifier_a": int(in_a), "classifier_b": int(in_b)})
            if cat in CHANGED_NEW and in_b:
                changed_new.append([key, j])
            if cat in CHANGED_OLD and in_a:
                changed_old.append([key, i])
            if in_a or in_b:
                cnt[cat] += 1
        image_rows.append({"image": key, "doc": im["doc"], "kind": im["kind"], "split": im["split"],
                           "fold": folds.get(stem(im["doc"]), ""), "picture_file": "same" if same_pic else
                           ("replaced" if A and B else ("arm a only" if A else "arm b only")),
                           "crops_a": len(cls_pos_a), "crops_b": len(cls_pos_b),
                           **{c: cnt[c] for c in ("same", "label", "box", "box+label", "picture", "picture+label",
                                                  "removed", "added")}})

    # write
    (PR14 / "data").mkdir(parents=True, exist_ok=True)
    for name, obj in (("items_image_map_a.json", raw_a), ("items_image_map_b.json", raw_b)):
        (PR14 / name).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    idx_bytes = {}
    for arm, idx in (("a", index_a), ("b", index_b)):
        data = json.dumps(idx, ensure_ascii=False).encode("utf-8")
        (PR14 / "data" / f"index_{arm}.json").write_bytes(data)
        idx_bytes[arm] = sha256(data)
    (PR14 / "folds.json").write_text(json.dumps({"k": K, "seed": FOLD_SEED, "rule": "train_classifier_kfold."
                                                 "fold_of_stems over arm a's classifier tablets", "fold": folds},
                                                indent=1), encoding="utf-8")
    (PR14 / "classes.json").write_text(json.dumps({
        "rule": f"labels with >= {MIN_TRAIN} train canvases (lineara.xyz train split + SigLA + Linear B) in arm a or b",
        "classes": classes, "la_mask": [not c.startswith("LB:") for c in classes],
        "only_in_a": sorted(cls_a - cls_b), "only_in_b": sorted(cls_b - cls_a),
        "train_counts_a": {l: counts_a[l] for l in sorted(cls_a ^ cls_b)},
        "train_counts_b": {l: counts_b[l] for l in sorted(cls_a ^ cls_b)}}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    (PR14 / "eval_sets.json").write_text(json.dumps({"changed_images": changed_images, "changed_new": changed_new,
                                                    "changed_old": changed_old}, ensure_ascii=False), encoding="utf-8")
    cols = ["image", "doc", "kind", "split", "fold", "change", "pos_a", "pos_b", "label_a", "label_b", "box_a", "box_b",
            "iou", "classifier_a", "classifier_b"]
    with open(PR14 / "crop_diff.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in diff_rows:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")
    icols = ["image", "doc", "kind", "split", "fold", "picture_file", "crops_a", "crops_b", "same", "label", "box",
             "box+label", "picture", "picture+label", "removed", "added"]
    with open(PR14 / "crop_diff_images.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(icols) + "\n")
        for r in image_rows:
            fh.write("\t".join(str(r[c]) for c in icols) + "\n")

    # summary: classifier crops by kind of change, split and view
    summ = defaultdict(Counter)
    for r in diff_rows:
        if r["classifier_a"] or r["classifier_b"]:
            summ["all"][r["change"]] += 1
            summ[r["split"]][r["change"]] += 1
            summ[r["kind"]][r["change"]] += 1
    n_a = sum(len(classifier_boxes(im)) for im in ia.values())
    n_b = sum(len(classifier_boxes(im)) for im in ib.values())
    # vocabulary crops: a label one arm learns as a class and the other does not (compare_kfold_pr14.py)
    vocab_new = Counter(im["boxes"][p][4] for im in ib.values() for p in classifier_boxes(im)
                        if im["boxes"][p][4] in cls_b - cls_a)
    vocab_old = Counter(im["boxes"][p][4] for im in ia.values() for p in classifier_boxes(im)
                        if im["boxes"][p][4] in cls_a - cls_b)
    manifest = {
        "pinned": PINNED, "unpinned": a.unpinned, "problems": problems,
        "inputs": {"clone": str(a.clone), "pr_state": str(a.pr_state), "a_map_sha256": sha256(src_a),
                   "b_map_sha256": sha256(src_b), "pictures_b_sha256": pic_hashes,
                   "replaced_pictures": sorted(replaced),
                   "replaced_pictures_with_boxes": sorted(n for n in replaced if n in ib),
                   "local_pictures_checked": len(local_ids),
                   "local_pictures_differing_from_9c81beb": mismatch},
        "index_sha256": idx_bytes,
        "images": {"a": len(ia), "b": len(ib), "changed": len(changed_images),
                   "changed_with_classifier_crops": sum(1 for r in image_rows if r["crops_a"] or r["crops_b"])},
        "classifier_crops": {"a": n_a, "b": n_b, "changed_new": len(changed_new), "changed_old": len(changed_old)},
        "changes": {k: dict(v) for k, v in sorted(summ.items())},
        "tablets": {"folds": len(folds), "per_fold": dict(sorted(Counter(folds.values()).items()))},
        "classes": {"n": len(classes), "only_in_a": sorted(cls_a - cls_b), "only_in_b": sorted(cls_b - cls_a)},
        "vocabulary_crops": {"corrected_set_label_only_in_b": dict(vocab_new),
                             "old_set_label_only_in_a": dict(vocab_old)},
    }
    (PR14 / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"arm a: {len(ia)} images, {n_a} classifier crops; arm b: {len(ib)} images, {n_b} classifier crops")
    used = sorted(n for n in replaced if n in ib)
    print(f"replaced pictures: {len(replaced)}, {len(used)} of them with boxes in arm b: {used}")
    print(f"changed images: {len(changed_images)} ({manifest['images']['changed_with_classifier_crops']} with "
          f"classifier crops); changed crops: corrected set {len(changed_new)}, old set {len(changed_old)}")
    print(f"tablets {len(folds)} in {K} folds {manifest['tablets']['per_fold']}; classes {len(classes)} "
          f"(only in a {manifest['classes']['only_in_a']}, only in b {manifest['classes']['only_in_b']})")
    print(f"vocabulary crops: corrected set, label a class only in b: {dict(vocab_new)} ({sum(vocab_new.values())}); "
          f"old set, label a class only in a: {dict(vocab_old)} ({sum(vocab_old.values())})")
    order = ["label", "box", "box+label", "picture", "picture+label", "removed", "added"]
    print(f"{'classifier crops':<16} " + " ".join(f"{c:>13}" for c in order))
    for k in ("all", "train", "val", "test", "photo", "drawing"):
        print(f"{k:<16} " + " ".join(f"{summ[k][c]:>13}" for c in order))
    if problems:
        print("PROBLEMS:", problems)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
