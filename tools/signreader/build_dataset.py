"""Step 2: build the main dataset index from the lineara.xyz sign maps.

Output: <WORK>/data/index.json with
  classes          class names (normalised labels with >= MIN_TRAIN training examples; the rest -> 'RARE')
  blind_test_docs  the held-out documents (config.HELDOUT_DOCS)
  images           {name: {path, kind, doc, split, width, height, boxes: [[x0, y0, x1, y1, label, class_idx], ...]}}
Splits are by document stem (all faces of a tablet together): test = the held-out documents; val = a seeded 8% of the
remaining stems; train = the rest. '*900' entries and entries without coordinates are placeholders and are dropped.
build_pr14.py builds the indexes of its two arms with `build_index` (arm b keeps arm a's split of every tablet).
"""
import json
import random
import re
import sys
from collections import Counter

from PIL import Image

from config import HELDOUT_DOCS, LINEARA_IMAGES, WORK, stem, work

MIN_TRAIN = 8
SUB = str.maketrans({"₂": "2", "₃": "3"})


def norm_label(lab: str) -> str:
    return lab.translate(SUB).strip()


def image_path(name: str):
    """The local file of a lineara.xyz image. The extraction saved names containing '?', '<' or '>' under escaped
    names (lineara_files/_path_map.tsv: '?' -> '_3f_', '<' -> '_3c_', '>' -> '_3e_'); before this lookup those 27
    images (235 sign boxes, among them all four views of PH(?)31a/b) were skipped as missing."""
    path = LINEARA_IMAGES / f"{name}.jpg"
    if path.exists():
        return path
    escaped = LINEARA_IMAGES / (name.replace("?", "_3f_").replace("<", "_3c_").replace(">", "_3e_") + ".jpg")
    return escaped if escaped.exists() else None


def doc_of(name: str) -> str:
    return re.sub(r"-(Inscription|Facsimile)$", "", name)


def default_splits(raw: dict) -> dict:
    """Tablet stem -> split for every image name of the map: the held-out documents' tablets are test, a seeded 8% of
    the other tablets val, the rest train."""
    test_stems = {stem(d) for d in HELDOUT_DOCS}
    stems = sorted({stem(doc_of(n)) for n in raw})
    rng = random.Random(20260924)
    pool = [s for s in stems if s not in test_stems]
    val_stems = set(rng.sample(pool, k=round(0.08 * len(pool))))
    return {s: "test" if s in test_stems else ("val" if s in val_stems else "train") for s in stems}


def build_index(raw: dict, find_image=image_path, splits: dict | None = None) -> dict:
    """The index of one map. find_image(name) -> local picture or None (skipped); splits: stem -> split (default:
    `default_splits(raw)`)."""
    splits = default_splits(raw) if splits is None else splits
    images = {}
    for name, items in raw.items():
        path = find_image(name)
        if path is None:
            continue
        boxes = [it for it in items if it.get("coords") and it.get("ideogram") not in (None, "*900")]
        if not boxes:
            continue
        doc = doc_of(name)
        kind = "photo" if name.endswith("-Inscription") else "drawing"
        split = splits[stem(doc)]
        w, h = Image.open(path).size
        bl = []
        for it in boxes:
            c = it["coords"]
            x0, y0 = max(0, c["x"]), max(0, c["y"])
            x1, y1 = min(w, c["x"] + c["width"]), min(h, c["y"] + c["height"])
            if x1 - x0 < 3 or y1 - y0 < 3:
                continue
            bl.append([x0, y0, x1, y1, norm_label(it["ideogram"])])
        if bl:
            images[name] = {"path": str(path).replace("\\", "/"), "kind": kind, "doc": doc, "split": split,
                            "width": w, "height": h, "boxes": bl}
    train_counts = Counter(b[4] for im in images.values() if im["split"] == "train" for b in im["boxes"])
    classes = sorted(l for l, n in train_counts.items() if n >= MIN_TRAIN) + ["RARE"]
    cidx = {c: i for i, c in enumerate(classes)}
    for im in images.values():
        for b in im["boxes"]:
            b.append(cidx.get(b[4], cidx["RARE"]))
    return {"classes": classes, "min_train": MIN_TRAIN, "blind_test_docs": HELDOUT_DOCS, "images": images}


def describe(index: dict) -> None:
    images = index["images"]
    by = Counter((im["split"], im["kind"]) for im in images.values())
    nb = Counter((im["split"], im["kind"]) for im in images.values() for _ in im["boxes"])
    print("classes:", len(index["classes"]), "(incl. RARE)")
    for k in sorted(by):
        print(f"  {k[0]:<5} {k[1]:<7} images {by[k]:>5} boxes {nb[k]:>6}")


def main():
    raw = json.loads((WORK / "items_image_map.json").read_text(encoding="utf-8"))
    out = build_index(raw)
    work("data", "index.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    describe(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
