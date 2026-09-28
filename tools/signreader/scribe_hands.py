"""Scribal hands from SigLA's sign drawings: per-document style similarities for R720.

For every SigLA document drawing with at least MIN_SIGNS identified signs (numerals, fractions and UNIDENTIFIED
dropped), each sign is cropped, padded square, resized to SIZE and embedded two ways:
  primary    VGG19 (ImageNet) block-4 features, global-average-pooled, L2-normalised; each sign class's mean is
             then subtracted, so what is left is how this instance differs from the average instance of its sign;
  secondary  the binarised silhouette at SIL x SIL (shape overlap, no learned features).
Two documents are compared only on the sign classes both contain:
  primary    mean over shared classes of the cosine between the documents' class-mean residuals;
  secondary  mean over shared classes of the mean silhouette IoU between their instances.
The output is the document x document similarity table (with the number of shared classes), written to
reports/r720/scribe_doc_similarity.json; the statistics are in analysis/r720_scribe_hands.py (standard library).
SigLA's drawings (CC BY-NC-SA 4.0) stay local; only these derived numbers are written. Deterministic (no training).

    python tools/signreader/scribe_hands.py    (torch environment; reads <WORK>/data/index_sigla.json, WORK as in
                                               config.py, i.e. LINA_SIGNREADER_WORK)
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
import torchvision
from PIL import Image, ImageOps

from config import WORK

ROOT = Path(__file__).resolve().parents[2]
SIGLA_INDEX = WORK / "data" / "index_sigla.json"
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
VGG_WEIGHTS = Path.home() / ".cache" / "torch" / "hub" / "checkpoints" / "vgg19-dcbb9e9d.pth"
OUT = ROOT / "reports" / "r720" / "scribe_doc_similarity.json"
LOCAL = ROOT / "data" / "intake" / "local" / "r720_features.npz"      # gitignored: per-sign features
MIN_SIGNS, SIZE, SIL, MARGIN = 15, 112, 48, 0.12
DROP = re.compile(r"^(UNIDENTIFIED|[0-9]+|.*⁄.*|≈.*|\.3)$")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tablet_of(doc: str) -> str:
    """The physical object: faces a/b/... of one tablet share it (HT8a, HT8b -> HT8)."""
    return re.sub(r"(?<=\d)[a-z]$", "", doc)


def square_crop(im: Image.Image, box) -> Image.Image:
    x0, y0, x1, y1 = box
    side = max(x1 - x0, y1 - y0) * (1 + 2 * MARGIN)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return im.crop((int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2)))


def main(min_signs: int = MIN_SIGNS, out_path: Path = OUT, local: Path = LOCAL, tag: str = "r720") -> None:
    sig = json.loads(SIGLA_INDEX.read_text(encoding="utf-8"))
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    docs = []
    for key, v in sorted(sig["images"].items()):
        boxes = [b for b in v["boxes"] if not DROP.match(b[4])]
        if len(boxes) >= min_signs:
            docs.append((v["doc"], v["path"], boxes))
    # --- crops
    meta, sil, crops = [], [], []
    for doc, path, boxes in docs:
        im = ImageOps.grayscale(Image.open(path))
        for i, b in enumerate(boxes):
            c = square_crop(im, b[:4]).resize((SIZE, SIZE), Image.BILINEAR)
            crops.append(np.asarray(c, dtype=np.float32) / 255.0)
            s = np.asarray(c.resize((SIL, SIL), Image.BILINEAR), dtype=np.float32) / 255.0
            sil.append(s < 0.5)
            meta.append((doc, b[4], i))
    x = torch.from_numpy(np.stack(crops))[:, None].repeat(1, 3, 1, 1)
    mean = torch.tensor([0.485, 0.456, 0.406])[None, :, None, None]
    std = torch.tensor([0.229, 0.224, 0.225])[None, :, None, None]
    x = (x - mean) / std
    # --- VGG19 block-4 features (conv4_4 + ReLU), global average pooled
    vgg = torchvision.models.vgg19()
    vgg.load_state_dict(torch.load(VGG_WEIGHTS, map_location="cpu", weights_only=True))
    body = vgg.features[:27].eval()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    body = body.to(dev)
    feats = []
    with torch.no_grad():
        for i in range(0, len(x), 256):
            f = body(x[i:i + 256].to(dev)).mean(dim=(2, 3))
            feats.append(torch.nn.functional.normalize(f, dim=1).cpu())
    f = torch.cat(feats).numpy().astype(np.float64)
    labels = np.array([m[1] for m in meta])
    docs_arr = np.array([m[0] for m in meta])
    # --- class-centred residuals; per document and class, the mean residual
    resid = f.copy()
    for lab in np.unique(labels):
        idx = labels == lab
        resid[idx] -= f[idx].mean(axis=0)
    per = defaultdict(dict)          # doc -> class -> (mean residual, list of silhouette indices)
    for d in np.unique(docs_arr):
        for lab in np.unique(labels[docs_arr == d]):
            idx = np.where((docs_arr == d) & (labels == lab))[0]
            per[d][lab] = (resid[idx].mean(axis=0), idx)
    names = sorted(per)
    sils = np.stack(sil).reshape(len(sil), -1)

    def iou(i, j):
        a, b = sils[i], sils[j]
        u = np.logical_or(a, b).sum()
        return float(np.logical_and(a, b).sum() / u) if u else 0.0

    n = len(names)
    sim = np.full((n, n), np.nan)
    sim_iou = np.full((n, n), np.nan)
    shared = np.zeros((n, n), dtype=int)
    for a in range(n):
        for b in range(a + 1, n):
            common = sorted(set(per[names[a]]) & set(per[names[b]]))
            shared[a, b] = shared[b, a] = len(common)
            if not common:
                continue
            cs, ious = [], []
            for lab in common:
                ra, ia = per[names[a]][lab]
                rb, ib = per[names[b]][lab]
                na, nb = np.linalg.norm(ra), np.linalg.norm(rb)
                cs.append(float(ra @ rb / (na * nb)) if na and nb else 0.0)
                ious.append(float(np.mean([iou(i, j) for i in ia for j in ib])))
            sim[a, b] = sim[b, a] = float(np.mean(cs))
            sim_iou[a, b] = sim_iou[b, a] = float(np.mean(ious))
    info = {d: {"scribe": corpus.get(d, {}).get("scribe", ""), "site": corpus.get(d, {}).get("site", ""),
                "tablet": tablet_of(d), "n_signs": int((docs_arr == d).sum()), "n_classes": len(per[d])}
            for d in names}
    local.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(local, feats=f.astype(np.float32), docs=docs_arr, labels=labels)
    out = {"tool": "tools/signreader/scribe_hands.py", "for_round": tag,
           "params": {"min_signs": min_signs, "size": SIZE, "silhouette": SIL, "margin": MARGIN,
                      "features": "VGG19 ImageNet, features[:27] (conv4_4+ReLU), GAP, L2, class-centred",
                      "dropped_labels": DROP.pattern},
           "inputs": {"sigla_index_sha256": sha(SIGLA_INDEX), "vgg19_sha256": sha(VGG_WEIGHTS),
                      "corpus_sha256": sha(CORPUS)},
           "source": "SigLA - The Signs of Linear A (Salgarella & Castellan), https://sigla.phis.me/, CC BY-NC-SA 4.0; "
                     "only derived similarities are recorded here",
           "docs": names, "info": info,
           "sim": [[None if np.isnan(v) else round(float(v), 4) for v in row] for row in sim],
           "sim_iou": [[None if np.isnan(v) else round(float(v), 4) for v in row] for row in sim_iou],
           "shared": shared.tolist()}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{n} documents, {len(meta)} signs, {len(np.unique(labels))} sign classes -> {out_path}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "--r721":
        main(8, ROOT / "reports" / "r721" / "scribe_doc_similarity_min8.json",
             ROOT / "data" / "intake" / "local" / "r721_features.npz", "r721")
    else:
        main()
