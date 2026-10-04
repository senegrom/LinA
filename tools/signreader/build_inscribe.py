"""Build the INSCRIBE render source: relit renders of registered tablet faces with their sign boxes
(INSCRIBE-derived; the renders, this index and every model trained on them stay local -- see README.md, "Data").

Input: the registration (default <WORK>/inscribe/boxes.json, env LINA_INSCRIBE_REG) made by registering lineara.xyz's
GORILA facsimile image maps -- or SigLA's tracings where a face has no usable facsimile -- onto each face's relief grid
(inscribe3d.face_raster's grid; boxes in relief pixels, labels in the reader's label space), and the PLYs (env
LINA_INSCRIBE_PLY, default <CATALOGUE>/inscribe_3d/work/ply).
Output: <WORK>/data/inscribe_img/<face>-INSCRIBE-<k>.png (8-bit grayscale, one per light in inscribe3d.LIGHTS) and
<WORK>/data/index_inscribe.json in the index schema, kind 'render', with n_views = len(LIGHTS) so a trainer can count
each physical sign once. Only faces accepted at registration, and only their kept boxes, are used.
Splits follow the tablet: index.json's split for the same stem (KH5 and PH6 are held-out test documents, KH18 and
PH25 validation documents); a stem index.json lacks takes index_sigla.json's split, else 'train', and a held-out stem
is always 'test'.
"""
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

import inscribe3d as I3
from config import CATALOGUE, HELDOUT_DOCS, REPO, WORK, stem, work

REG = Path(os.environ.get("LINA_INSCRIBE_REG", WORK / "inscribe" / "boxes.json"))
PLY_DIR = Path(os.environ.get("LINA_INSCRIBE_PLY", CATALOGUE / "inscribe_3d" / "work" / "ply"))


def split_of(face: str, la: dict, sg: dict) -> str:
    s = stem(face)
    if s in {stem(d) for d in HELDOUT_DOCS}:
        return "test"
    for index in (la, sg):
        hits = {im["split"] for im in index["images"].values() if stem(im["doc"]) == s}
        if hits:
            return "test" if "test" in hits else ("val" if "val" in hits else "train")
    return "train"


def main():
    if REPO.resolve() in WORK.resolve().parents or WORK.resolve() == REPO.resolve():
        raise SystemExit(f"WORK ({WORK}) is inside the repository; INSCRIBE renders must stay outside it")
    reg = json.loads(REG.read_text(encoding="utf-8"))
    la = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))
    sg = json.loads((WORK / "data" / "index_sigla.json").read_text(encoding="utf-8"))
    out_dir = WORK / "data" / "inscribe_img"
    out_dir.mkdir(parents=True, exist_ok=True)
    by_ply = defaultdict(list)
    for face, r in reg.items():
        if str(r.get("decision", "")).upper().startswith("ACCEPT"):
            by_ply[r["ply"]].append(face)
    images, t0 = {}, time.time()
    for ply, faces in sorted(by_ply.items()):
        verts, tris, colour = I3.read_ply(PLY_DIR / f"{ply}.ply")
        for face in faces:
            r = reg[face]
            h, alb, info = I3.face_raster(verts, tris, int(r["side"]), colour)
            if (info["H"], info["W"]) != (r["frame"]["H"], r["frame"]["W"]):
                raise SystemExit(f"{face}: render grid {info['H']}x{info['W']} differs from the registration's")
            boxes = [[int(round(b[0])), int(round(b[1])), int(round(b[2])), int(round(b[3])), b[4]]
                     for b in r["boxes"] if (len(b) < 8 or b[7]) and b[2] - b[0] >= 3 and b[3] - b[1] >= 3]
            if not boxes:
                continue
            split = split_of(face, la, sg)
            for k, (az, el) in enumerate(I3.LIGHTS):
                name = f"{face}-INSCRIBE-{k:02d}"
                path = out_dir / f"{name}.png"
                Image.fromarray(I3.render(h, alb, az, el)).save(path)
                images[name] = {"path": str(path).replace("\\", "/"), "kind": "render", "doc": face, "split": split,
                                "width": info["W"], "height": info["H"], "boxes": boxes,
                                "n_views": len(I3.LIGHTS), "light": {"az": az, "el": el}, "tablet": ply,
                                "side": int(r["side"]), "ann_source": r.get("source"), "reg_fit": r.get("fit"),
                                "colour": alb is not None}
            print(f"{face}: {len(boxes)} boxes, split {split}, colour {alb is not None} ({time.time() - t0:.0f}s)",
                  flush=True)
    work("data", "index_inscribe.json").write_text(json.dumps({"lights": I3.LIGHTS, "images": images},
                                                              ensure_ascii=False), encoding="utf-8")
    faces = {im["doc"]: im for im in images.values()}
    by = Counter(im["split"] for im in faces.values())
    nb = Counter(im["split"] for im in faces.values() for _ in im["boxes"])
    print("faces by split:", dict(by), "| physical signs by split:", dict(nb),
          f"| renders: {len(images)} ({len(I3.LIGHTS)} lights)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
