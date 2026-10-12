"""Linear A sign reader: detect sign boxes (Faster R-CNN), classify each (an ensemble of the classifiers v1 / v2,
ResNet-34 at 112 px, and v3, ConvNeXt-Tiny at 224 px; by default the set chosen on the validation split), order into
lines, rescore each line with a sign-bigram model, split words (spacing rule and word-break model), merge numeral
components.

Usage (from tools/signreader/, with the torch environment):
  python reader.py read IMAGE [IMAGE ...] [--cls v1,v2,v3] [--lm-weight 0.2] [--overlay OUT_DIR] [--det det_frcnn.pt]
  python reader.py eval [--cls v1,v2,v3] [--det det_frcnn.pt]
                                             (--cls defaults to the set select_classifiers.py chose on val)
                                             score on the held-out documents (photo and drawing), detected vs gold
                                             boxes, with and without the sequence model and the word-break model;
                                             writes <WORK>/results/
The models are read from <WORK>/models/ (train_detector.py, train_classifier.py, train_classifier_v2.py,
train_boundary.py with results/boundary_combo.json). Without a word-break model, words are split by spacing only.
`read_modes` reads one image in every mode of `evaluate`; eval_rulings_pr14.py reads its images with it.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageOps
from torchvision.transforms import v2 as T

from config import HELDOUT_DOCS, WORK, stem, work
from layout import SYL, WORD_GAP, decode, order_lines, to_tokens
import scoring as sc
from seqlm import BigramLM, line_sequences
from train_boundary import Net as BoundaryNet, gap_crop
from train_classifier import build_model
from train_classifier_v3 import EVAL_MARGIN, context_canvas, windows
from train_detector import build as build_detector

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CLASSIFIERS = {"v1": "cls_resnet34.pt", "v2": "cls_v2.pt", "v3": "cls_v3.pt"}
CHOICE = WORK / "results" / "classifier_choice.json"   # written by select_classifiers.py (chosen on val)
TTA_MARGINS = (0.06, 0.12, 0.20)   # test-time windows for v3 members, when chosen on val
TOPK = 5
SIZE = 112


def default_choice() -> tuple:
    """(classifier set, v3 window margins) chosen on the validation split, if select_classifiers.py has run."""
    if CHOICE.exists():
        c = json.loads(CHOICE.read_text(encoding="utf-8"))
        return tuple(c["versions"]), tuple(c.get("tta_margins", (EVAL_MARGIN,)))
    return ("v1", "v2"), (EVAL_MARGIN,)


def default_versions() -> tuple:
    return default_choice()[0]


def crop_tensor(gray, box, size=SIZE):
    """v1 / v2 input: the box plus 12 % margin, autocontrast, square-padded with its edge median, size x size."""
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
    t = T.functional.to_dtype(T.functional.to_image(canvas.resize((size, size), Image.BILINEAR)), torch.float32,
                              scale=True)
    return ((t - 0.5) / 0.25).expand(3, -1, -1)


class Ensemble:
    """One or more sign classifiers; probabilities averaged per label over the Linear A label space. Each member
    prepares its own input as it was trained: v1 / v2 a padded crop (crop_tensor), v3 a context canvas and window
    (train_classifier_v3.context_canvas / windows), averaged over `tta_margins` window margins."""

    def __init__(self, versions, tta_margins=(EVAL_MARGIN,)):
        self.tta = tuple(tta_margins)
        self.members = []
        for v in versions:
            ck = torch.load(WORK / "models" / CLASSIFIERS[v], map_location="cpu", weights_only=False)
            m = build_model(len(ck["classes"]), ck.get("arch", "resnet34"), pretrained=False)
            m.load_state_dict(ck["state_dict"])
            m.eval().to(DEVICE)
            mask = torch.tensor(ck.get("la_mask", [True] * len(ck["classes"])))
            self.members.append({"model": m, "classes": ck["classes"], "mask": mask,
                                 "input": (ck.get("pipeline", "crop"), ck.get("size", SIZE))})
        self.labels = sorted({c for mb in self.members for c, k in zip(mb["classes"], mb["mask"].tolist()) if k})
        lidx = {c: i for i, c in enumerate(self.labels)}
        self.maps = [torch.tensor([lidx.get(c, -1) for c in mb["classes"]]) for mb in self.members]

    def inputs(self, gray, boxes, pipeline, size):
        """A list of input batches (views) for one member type; their probabilities are averaged."""
        if pipeline == "v3_canvas":
            canv, cb = zip(*(context_canvas(gray, b) for b in boxes))
            c = torch.from_numpy(np.stack(canv)).to(DEVICE)
            bx = torch.tensor(cb, dtype=torch.float32, device=DEVICE)
            return [windows(c, bx, False, m) for m in self.tta]
        return [torch.stack([crop_tensor(gray, b, size) for b in boxes]).to(DEVICE)]

    @torch.no_grad()
    def probs(self, gray, boxes):
        total = torch.zeros(len(boxes), len(self.labels))
        prepared = {}
        for mb, mp in zip(self.members, self.maps):
            if mb["input"] not in prepared:
                prepared[mb["input"]] = self.inputs(gray, boxes, *mb["input"])
            p = 0
            for x in prepared[mb["input"]]:
                with torch.autocast("cuda", dtype=torch.bfloat16, enabled=DEVICE.type == "cuda"):
                    logits = mb["model"](x).float().cpu()
                logits[:, ~mb["mask"]] = -1e9
                p = p + torch.softmax(logits, 1)
            p = p / len(prepared[mb["input"]])
            keep = mp >= 0
            total[:, mp[keep]] += p[:, keep]
        return total / len(self.members)


class Reader:
    def __init__(self, versions=None, detector="det_frcnn.pt", boundary="boundary_resnet18.pt", tta_margins=None):
        chosen, tta = default_choice()
        self.cls = Ensemble(versions or chosen, tta_margins or tta)
        self.det, self.thr = None, None
        if detector and (WORK / "models" / detector).exists():
            dk = torch.load(WORK / "models" / detector, map_location="cpu", weights_only=False)
            self.det = build_detector()
            self.det.load_state_dict(dk["state_dict"])
            self.det.eval().to(DEVICE)
            self.thr = dk["threshold"]
        self.boundary, self.boundary_rule = None, None
        combo = WORK / "results" / "boundary_combo.json"
        if boundary and (WORK / "models" / boundary).exists() and combo.exists():
            bk = torch.load(WORK / "models" / boundary, map_location="cpu", weights_only=False)
            self.boundary = BoundaryNet(pretrained=False)
            self.boundary.load_state_dict(bk["state_dict"])
            self.boundary.eval().to(DEVICE)
            self.boundary_rule = json.loads(combo.read_text(encoding="utf-8"))["choice"]
        self.lm = BigramLM(list(line_sequences({stem(d) for d in HELDOUT_DOCS})))

    @torch.no_grad()
    def word_breaks(self, gray, decoded):
        """Per line, per element: True when a word break lies before it (only between two syllabic signs), from
        the boundary model and the spacing rule as chosen on validation (results/boundary_combo.json)."""
        if self.boundary is None:
            return None
        widths = [b[2] - b[0] for line in decoded for b, _ in line]
        med_w = median(widths) if widths else 1.0
        mode, t = self.boundary_rule["mode"], self.boundary_rule["threshold"]
        out = []
        for line in decoded:
            flags = [False] * len(line)
            idx = [k for k in range(1, len(line)) if SYL.match(line[k - 1][1]) and SYL.match(line[k][1])]
            if idx:
                xs, gs = [], []
                for k in idx:
                    left, right = line[k - 1][0], line[k][0]
                    t_img = T.functional.to_dtype(T.functional.to_image(gap_crop(gray, left, right)), torch.float32,
                                                  scale=True)
                    xs.append(((t_img - 0.5) / 0.25).expand(3, -1, -1))
                    gs.append([(right[0] - left[2]) / med_w])
                with torch.autocast("cuda", dtype=torch.bfloat16, enabled=DEVICE.type == "cuda"):
                    p = torch.sigmoid(self.boundary(torch.stack(xs).to(DEVICE),
                                                    torch.tensor(gs, dtype=torch.float32, device=DEVICE)).float()).cpu()
                for k, q, g in zip(idx, p.tolist(), gs):
                    rule = g[0] > WORD_GAP
                    flags[k] = rule if mode == "rule" else (q >= t if mode == "model" else (rule or q >= t))
            out.append(flags)
        return out

    @torch.no_grad()
    def classify(self, gray, boxes, k=TOPK):
        if not boxes:
            return []
        conf, idx = self.cls.probs(gray, boxes).topk(k, dim=1)
        return [[(self.cls.labels[i], float(c)) for i, c in zip(ii.tolist(), cc.tolist())] for ii, cc in zip(idx, conf)]

    @torch.no_grad()
    def detect(self, gray):
        if self.det is None:
            raise FileNotFoundError(f"no detector model in {WORK / 'models'}: train one (train_detector.py) or pass boxes")
        rgb = ImageOps.autocontrast(gray, cutoff=1).convert("RGB")
        t = T.functional.to_dtype(T.functional.to_image(rgb), torch.float32, scale=True).to(DEVICE)
        out = self.det([t])[0]
        keep = out["scores"] >= self.thr
        return [tuple(b) for b in out["boxes"][keep].cpu().tolist()]

    def read(self, gray, weight=0.2, boxes=None, word_model=True):
        boxes = self.detect(gray) if boxes is None else boxes
        decoded = decode(order_lines(boxes, self.classify(gray, boxes)), self.lm, weight)
        breaks = self.word_breaks(gray, decoded) if word_model else None
        return to_tokens(decoded, breaks), decoded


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


def read_modes(reader, gray, src: dict, modes, w_best: float, breaks_out: dict | None = None) -> dict:
    """One image read in several modes, as `evaluate` reads each held-out image: src maps a box source ('detected',
    'gold_boxes', ...) to its boxes; a mode is a source, optionally with '+lm' (the sequence model at weight w_best)
    and '+wb' (the word-break model). Returns {mode: (decoded lines of (box, label), tokens per line)}; breaks_out,
    if given, receives each mode's word-break flags (None without '+wb'). eval_rulings_pr14.py reads with the same
    function."""
    cands = {k: reader.classify(gray, v) for k, v in src.items()}
    out = {}
    for mode in modes:
        base = mode.split("+")[0]
        decoded = decode(order_lines(src[base], cands[base]), reader.lm, w_best if "+lm" in mode else 0.0)
        breaks = reader.word_breaks(gray, decoded) if mode.endswith("+wb") else None
        out[mode] = decoded, to_tokens(decoded, breaks)
        if breaks_out is not None:
            breaks_out[mode] = breaks
    return out


def evaluate(versions, detector="det_frcnn.pt"):
    reader = Reader(versions, detector=detector)
    index = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))
    w_best, curve = tune_lm_weight(reader, index)
    print("LM weight on val (per-box accuracy, gold boxes):", {k: round(v, 4) for k, v in curve.items()}, "->", w_best)
    docs = [d for d in HELDOUT_DOCS if d in sc.corpus()]
    modes = ("detected", "detected+lm", "detected+lm+wb", "gold_boxes", "gold_boxes+lm", "gold_boxes+lm+wb")
    if reader.boundary is None:
        modes = tuple(m for m in modes if not m.endswith("+wb"))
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
            for mode, (_, lines) in read_modes(reader, gray, src, modes, w_best).items():
                pred = sc.pred_tokens(lines)
                rows[mode][kind].append(sc.score(gold, pred))
                readings[f"{mode}/{doc}-{suffix}"] = lines
                for other in docs:
                    if other != doc:
                        chance[mode][kind].append(sc.score(sc.gold_tokens(other), pred))
    summary = {m: {k: {"reader": sc.pooled(rows[m][k]), "chance": sc.pooled(chance[m][k])} for k in rows[m]} for m in modes}
    tag = "+".join(versions) + ("" if detector == "det_frcnn.pt" else "_" + Path(detector).stem)
    out = {"classifiers": list(versions), "detector": detector, "lm_weight": w_best, "lm_weight_curve": curve,
           "held_out_docs": docs, "summary": summary, "readings": readings}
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
    ap.add_argument("--cls", default=None, help="classifiers, e.g. v1,v2,v3 (default: the set chosen on val)")
    ap.add_argument("--lm-weight", type=float, default=0.2)
    ap.add_argument("--overlay", default=None)
    ap.add_argument("--det", default="det_frcnn.pt")
    a = ap.parse_args()
    versions = tuple(a.cls.split(",")) if a.cls else default_versions()
    if a.cmd == "eval":
        evaluate(versions, a.det)
        return
    reader = Reader(versions, detector=a.det)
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
