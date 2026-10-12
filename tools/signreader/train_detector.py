"""Sign detector: Faster R-CNN (ResNet-50 FPN v2, COCO weights) fine-tuned to find sign boxes (one class, 'sign')
on photographs and drawings. Train split for training, val split for the score threshold, test split scored once.
The seed is SEED plus LINA_SEED_OFFSET (config.seed_offset; 0 when unset, recorded in the results when set).
Outputs: models/det_frcnn.pt, results/detector_results.json.
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torchvision
from PIL import Image, ImageOps
from torch.utils.data import DataLoader, Dataset
from torchvision import tv_tensors
from torchvision.models.detection import fasterrcnn_resnet50_fpn_v2, FasterRCNN_ResNet50_FPN_V2_Weights
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.transforms import v2 as T
from config import WORK, seed_offset  # noqa: E402

ROOT = WORK
EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 24
SEED = 709


class Pages(Dataset):
    def __init__(self, items, train):
        self.items, self.train = items, train
        self.aug = T.Compose([T.RandomHorizontalFlip(0.5),
                              T.RandomApply([T.ColorJitter(brightness=0.3, contrast=0.3)], p=0.8),
                              T.RandomApply([T.GaussianBlur(5, sigma=(0.2, 1.2))], p=0.2)])

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        name, im = self.items[i]
        img = ImageOps.autocontrast(ImageOps.grayscale(Image.open(im["path"])), cutoff=1).convert("RGB")
        boxes = torch.tensor([b[:4] for b in im["boxes"]], dtype=torch.float32)
        t = T.functional.to_image(img)
        bb = tv_tensors.BoundingBoxes(boxes, format="XYXY", canvas_size=(im["height"], im["width"]))
        if self.train:
            t, bb = self.aug(t, bb)
        t = T.functional.to_dtype(t, torch.float32, scale=True)
        target = {"boxes": bb.as_subclass(torch.Tensor), "labels": torch.ones(len(boxes), dtype=torch.int64)}
        return t, target, name


def collate(batch):
    return tuple(zip(*batch))


def build(num_classes=2):
    m = fasterrcnn_resnet50_fpn_v2(weights=FasterRCNN_ResNet50_FPN_V2_Weights.COCO_V1, min_size=640,
                                   max_size=1024, box_detections_per_img=200)
    m.roi_heads.box_predictor = FastRCNNPredictor(m.roi_heads.box_predictor.cls_score.in_features, num_classes)
    return m


def iou_matrix(a, b):
    return torchvision.ops.box_iou(a, b)


@torch.no_grad()
def predict(model, loader, device):
    model.eval()
    out = {}
    for imgs, targets, names in loader:
        preds = model([x.to(device) for x in imgs])
        for p, t, n in zip(preds, targets, names):
            out[n] = {"boxes": p["boxes"].cpu(), "scores": p["scores"].cpu(), "gt": t["boxes"]}
    return out


def match_stats(preds, index_images, thr):
    res = {}
    for kind in ("photo", "drawing", "all"):
        tp = fp = fn = 0
        for n, p in preds.items():
            if kind != "all" and index_images[n]["kind"] != kind:
                continue
            keep = p["scores"] >= thr
            pb, gb = p["boxes"][keep], p["gt"]
            if len(pb) == 0:
                fn += len(gb); continue
            if len(gb) == 0:
                fp += len(pb); continue
            iou = iou_matrix(pb, gb)
            matched_g = set()
            for pi in torch.argsort(p["scores"][keep], descending=True).tolist():
                gi = int(iou[pi].argmax())
                if iou[pi, gi] >= 0.5 and gi not in matched_g:
                    matched_g.add(gi); tp += 1
                else:
                    fp += 1
            fn += len(gb) - len(matched_g)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        res[kind] = {"tp": tp, "fp": fp, "fn": fn, "precision": prec, "recall": rec,
                     "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0}
    return res


def main():
    """Usage: train_detector.py [EPOCHS] [--with-lb] -- --with-lb adds the Linear B images whose boxes are complete
    (index_lb.json alignment 'exact', train split) to the training set and writes det_frcnn_v2.pt instead."""
    with_lb = "--with-lb" in sys.argv
    tag = "_v2" if with_lb else ""
    offset = seed_offset()
    seed = SEED + offset
    if offset:
        print(f"seed {seed} (LINA_SEED_OFFSET {offset})", flush=True)
    random.seed(seed); torch.manual_seed(seed)
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    imgs = index["images"]
    split = {s: [(n, im) for n, im in imgs.items() if im["split"] == s] for s in ("train", "val", "test")}
    if with_lb:
        lb = json.loads((ROOT / "data" / "index_lb.json").read_text(encoding="utf-8"))["images"]
        extra = [(f"LB/{n}", im) for n, im in lb.items() if im["split"] == "train" and im.get("alignment") == "exact"]
        split["train"] = split["train"] + extra
        print(f"training images: {len(split['train'])} ({len(extra)} Linear B)", flush=True)
    dl_train = DataLoader(Pages(split["train"], True), batch_size=2, shuffle=True, num_workers=4, collate_fn=collate,
                          persistent_workers=True)
    dl_val = DataLoader(Pages(split["val"], False), batch_size=4, num_workers=2, collate_fn=collate)
    dl_test = DataLoader(Pages(split["test"], False), batch_size=4, num_workers=2, collate_fn=collate)
    device = torch.device("cuda")
    model = build().to(device)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.SGD(params, lr=0.01, momentum=0.9, weight_decay=1e-4)
    steps = EPOCHS * len(dl_train)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=0.01, total_steps=steps, pct_start=0.05)
    t0 = time.time()
    best, best_state, hist = -1, None, []
    for ep in range(EPOCHS):
        model.train()
        tot = 0.0
        for it_i, (images, targets, _) in enumerate(dl_train):
            images = [x.to(device) for x in images]
            targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
            with torch.autocast("cuda", dtype=torch.bfloat16):
                losses = model(images, targets)
            loss = sum(v.float() for v in losses.values())
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 10.0)
            opt.step(); sched.step()
            tot += loss.item()
            if it_i % 200 == 0:
                print(f"   ep {ep+1} it {it_i}/{len(dl_train)} loss {loss.item():.3f} ({time.time()-t0:.0f}s)", flush=True)
        if (ep + 1) % 3 == 0 or ep + 1 == EPOCHS:
            vp = predict(model, dl_val, device)
            vs = max((match_stats(vp, imgs, thr)["all"]["f1"], thr) for thr in (0.3, 0.4, 0.5, 0.6, 0.7))
            hist.append({"epoch": ep + 1, "loss": tot / len(dl_train), "val_best_f1": vs[0], "thr": vs[1]})
            print(f"ep {ep+1:>2} loss {tot/len(dl_train):.3f} val F1 {vs[0]:.3f} @ {vs[1]} ({time.time()-t0:.0f}s)", flush=True)
            if vs[0] > best:
                best, best_state = vs[0], {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            print(f"ep {ep+1:>2} loss {tot/len(dl_train):.3f} ({time.time()-t0:.0f}s)", flush=True)
    model.load_state_dict(best_state)
    vp = predict(model, dl_val, device)
    thr = max((match_stats(vp, imgs, t)["all"]["f1"], t) for t in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8))[1]
    tp = predict(model, dl_test, device)
    tres = match_stats(tp, imgs, thr)
    (ROOT / "models").mkdir(exist_ok=True)
    torch.save({"state_dict": best_state, "threshold": thr}, ROOT / "models" / f"det_frcnn{tag}.pt")
    out = {"epochs": EPOCHS, "with_lb": with_lb, "threshold": thr, "val_best_f1": best, "test": tres, "history": hist}
    if offset:
        out["seed_offset"] = offset
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / f"detector{tag}_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("TEST:", json.dumps(tres), flush=True)


if __name__ == "__main__":
    main()
