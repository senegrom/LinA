"""Linear A sign reader: detect sign boxes (Faster R-CNN), classify each (ResNet-34; ensemble of the v1 and v2
classifiers by default), order into lines, rescore each line with a sign-bigram model, merge numeral components.

Usage (from tools/signreader/, with the torch environment):
  python reader.py read IMAGE [IMAGE ...] [--cls v1,v2] [--lm-weight 0.2] [--overlay OUT_DIR]
  python reader.py eval [--cls v1,v2]        score on the held-out documents (photo and drawing), detected vs gold
                                             boxes, with and without the sequence model; writes <WORK>/results/
The models are read from <WORK>/models/ (train_detector.py, train_classifier.py, train_classifier_v2.py).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
import torchvision
from PIL import Image, ImageDraw, ImageOps
from torchvision.transforms import v2 as T

from config import HELDOUT_DOCS, WORK, stem, work
from layout import decode, order_lines, to_tokens
import scoring as sc
from seqlm import BigramLM, line_sequences
from train_detector import build as build_detector

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CLASSIFIERS = {"v1": "cls_resnet34.pt", "v2": "cls_v2.pt"}
TOPK = 5
SIZE = 112


class Ensemble:
    """One or more sign classifiers; probabilities averaged per label over the Linear A label space."""

    def __init__(self, versions):
        self.members = []
        for v in versions:
            ck = torch.load(WORK / "models" / CLASSIFIERS[v], map_location="cpu", weights_only=False)
            m = torchvision.models.resnet34()
            m.fc = torch.nn.Sequential(torch.nn.Dropout(0.2), torch.nn.Linear(m.fc.in_features, len(ck["classes"])))
            m.load_state_dict(ck["state_dict"])
            m.eval().to(DEVICE)
            mask = torch.tensor(ck.get("la_mask", [True] * len(ck["classes"])))
            self.members.append((m, ck["classes"], mask))
        self.labels = sorted({c for _, cl, mk in self.members for c, k in zip(cl, mk.tolist()) if k})
        lidx = {c: i for i, c in enumerate(self.labels)}
        self.maps = [torch.tensor([lidx.get(c, -1) for c in cl]) for _, cl, _ in self.members]

    @torch.no_grad()
    def probs(self, x):
        total = torch.zeros(x.shape[0], len(self.labels))
        for (m, _, mask), mp in zip(self.members, self.maps):
            with torch.autocast("cuda", dtype=torch.bfloat16, enabled=DEVICE.type == "cuda"):
                logits = m(x).float().cpu()
            logits[:, ~mask] = -1e9
            p = torch.softmax(logits, 1)
            keep = mp >= 0
            total[:, mp[keep]] += p[:, keep]
        return total / len(self.members)


class Reader:
    def __init__(self, versions=("v1", "v2")):
        self.cls = Ensemble(versions)
        dk = torch.load(WORK / "models" / "det_frcnn.pt", map_location="cpu", weights_only=False)
        self.det = build_detector()
        self.det.load_state_dict(dk["state_dict"])
        self.det.eval().to(DEVICE)
        self.thr = dk["threshold"]
        self.lm = BigramLM(list(line_sequences({stem(d) for d in HELDOUT_DOCS})))

    @staticmethod
    def crop_tensor(gray, box):
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        m = 0.12
        c = gray.crop((int(max(0, x0 - m * w)), int(max(0, y0 - m * h)), int(min(gray.width, x1 + m * w)),
                       int(min(gray.height, y1 + m * h))))
        c = ImageOps.autocontrast(c, cutoff=1)
        s = max(c.size)
        fill = int(np.median(np.asarray(c)[[0, -1], :]))
        canvas = Image.new("L", (s, s), fill)
        canvas.paste(c, ((s - c.width) // 2, (s - c.height) // 2))
        t = T.functional.to_dtype(T.functional.to_image(canvas.resize((SIZE, SIZE), Image.BILINEAR)), torch.float32,
                                  scale=True)
        return ((t - 0.5) / 0.25).expand(3, -1, -1)

    @torch.no_grad()
    def classify(self, gray, boxes, k=TOPK):
        if not boxes:
            return []
        x = torch.stack([self.crop_tensor(gray, b) for b in boxes]).to(DEVICE)
        conf, idx = self.cls.probs(x).topk(k, dim=1)
        return [[(self.cls.labels[i], float(c)) for i, c in zip(ii.tolist(), cc.tolist())] for ii, cc in zip(idx, conf)]

    @torch.no_grad()
    def detect(self, gray):
        rgb = ImageOps.autocontrast(gray, cutoff=1).convert("RGB")
        t = T.functional.to_dtype(T.functional.to_image(rgb), torch.float32, scale=True).to(DEVICE)
        out = self.det([t])[0]
        keep = out["scores"] >= self.thr
        return [tuple(b) for b in out["boxes"][keep].cpu().tolist()]

    def read(self, gray, weight=0.2, boxes=None):
        boxes = self.detect(gray) if boxes is None else boxes
        decoded = decode(order_lines(boxes, self.classify(gray, boxes)), self.lm, weight)
        return to_tokens(decoded), decoded


def tune_lm_weight(reader, index):
    """LM weight chosen on the VAL split with gold boxes (per-box label accuracy)."""
    cache = []
    for im in index["images"].values():
        if im["split"] != "val":
            continue
        gray = ImageOps.grayscale(Image.open(im["path"]))
        boxes = [tuple(b[:4]) for b in im["boxes"]]
        gold = {tuple(b[:4]): b[4] for b in im["boxes"]}
        cache.append((order_lines(boxes, reader.classify(gray, boxes)), gold))
    curve = {}
    for w in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        ok = n = 0
        for lines_c, gold in cache:
            for line in decode(lines_c, reader.lm, w):
                for b, l in line:
                    n += 1
                    ok += int(l == gold[b])
        curve[w] = ok / n
    return max(curve, key=curve.get), curve


def evaluate(versions):
    reader = Reader(versions)
    index = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))
    w_best, curve = tune_lm_weight(reader, index)
    print("LM weight on val (per-box accuracy, gold boxes):", {k: round(v, 4) for k, v in curve.items()}, "->", w_best)
    docs = [d for d in HELDOUT_DOCS if d in sc.corpus()]
    modes = ("detected", "detected+lm", "gold_boxes", "gold_boxes+lm")
    rows = {m: defaultdict(list) for m in modes}
    chance = {m: defaultdict(list) for m in modes}
    readings = {}
    for doc in docs:
        for kind, suffix in (("photo", "Inscription"), ("drawing", "Facsimile")):
            im = index["images"].get(f"{doc}-{suffix}")
            if im is None:
                continue
            gray = ImageOps.grayscale(Image.open(im["path"]))
            gold = sc.gold_tokens(doc)
            src = {"detected": reader.detect(gray), "gold_boxes": [tuple(b[:4]) for b in im["boxes"]]}
            cands = {k: reader.classify(gray, v) for k, v in src.items()}
            for mode in modes:
                base = mode.split("+")[0]
                lines = to_tokens(decode(order_lines(src[base], cands[base]), reader.lm,
                                         w_best if mode.endswith("+lm") else 0.0))
                pred = sc.pred_tokens(lines)
                rows[mode][kind].append(sc.score(gold, pred))
                readings[f"{mode}/{doc}-{suffix}"] = lines
                for other in docs:
                    if other != doc:
                        chance[mode][kind].append(sc.score(sc.gold_tokens(other), pred))
    summary = {m: {k: {"reader": sc.pooled(rows[m][k]), "chance": sc.pooled(chance[m][k])} for k in rows[m]} for m in modes}
    tag = "+".join(versions)
    out = {"classifiers": list(versions), "lm_weight": w_best, "lm_weight_curve": curve, "held_out_docs": docs,
           "summary": summary, "readings": readings}
    work("results", f"reader_eval_{tag}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for mode in modes:
        for kind in ("photo", "drawing"):
            r, c = summary[mode][kind]["reader"], summary[mode][kind]["chance"]
            print(f"{mode:<14} {kind:<7} signs {r['sign_recall']:.3f} (chance {c['sign_recall']:.3f}) precision "
                  f"{r['sign_precision']:.3f} numerals {r['numeral_recall']:.3f} words {r['word_recall']:.3f} "
                  f"(chance {c['word_recall']:.3f}) gold signs {r['gold_signs']}")


def overlay(path, decoded, out_dir):
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    for li, line in enumerate(decoded, 1):
        for b, l in line:
            d.rectangle(b, outline=(255, 0, 0), width=2)
            d.text((b[0] + 2, b[1] + 2), l, fill=(255, 255, 0))
    out = Path(out_dir) / (Path(path).stem + "_read.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["read", "eval"])
    ap.add_argument("images", nargs="*")
    ap.add_argument("--cls", default="v1,v2")
    ap.add_argument("--lm-weight", type=float, default=0.2)
    ap.add_argument("--overlay", default=None)
    a = ap.parse_args()
    versions = tuple(a.cls.split(","))
    if a.cmd == "eval":
        evaluate(versions)
        return
    reader = Reader(versions)
    for p in a.images:
        gray = ImageOps.grayscale(Image.open(p))
        lines, decoded = reader.read(gray, a.lm_weight)
        print(p)
        for i, l in enumerate(lines, 1):
            print(f"  .{i} {' '.join(l)}")
        if a.overlay:
            print("  overlay:", overlay(p, decoded, a.overlay))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
