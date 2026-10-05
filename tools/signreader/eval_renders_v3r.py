"""How well do classifiers read INSCRIBE renders of tablets they never saw? (INSCRIBE-derived statistics; models and
renders stay local.)

Usage: eval_renders_v3r.py MODEL [MODEL ...]   (file names under <WORK>/models, e.g. cls_v3.pt cls_v3r_base.pt)
Reads the render test split of <WORK>/data/index_inscribe.json (the held-out tablets KH5 and PH6, every light) with
ground-truth boxes. Reports top-1 and top-5 over all canvases and per light, and two per-sign scores: read right under
at least one light ("any light", an upper bound), and read right from the mean of the logits over all lights ("all
lights"). An object can be relit at will; a photograph cannot.
Output: <WORK>/results/renders_eval.json (one entry per model).
"""
import json
import sys
from collections import defaultdict

import numpy as np
import torch

from config import WORK
from train_classifier import build_model
from train_classifier_v2 import EXCLUDE
from train_classifier_v3r import Split, build_store


@torch.no_grad()
def logits_of(model, split: Split, mask) -> torch.Tensor:
    model.eval()
    out = []
    for s in range(0, len(split), 128):
        x, _ = split.batch(np.arange(s, min(s + 128, len(split))), False)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            out.append(model(x).float())
    lg = torch.cat(out)
    lg[:, ~mask.to(lg.device)] = -1e9
    return lg


def main():
    index = json.loads((WORK / "data" / "index_inscribe.json").read_text(encoding="utf-8"))
    test = {k: im for k, im in index["images"].items() if im["split"] == "test"}
    meta = build_store({"test": [(test, "inscribe", {"test"})]}, "evalrenders")["test"]
    light, sign = [], []          # per canvas, in build_store's order: light number and (face, box number)
    for k, im in test.items():
        boxes = [b for b in im["boxes"] if b[4] not in EXCLUDE and b[2] - b[0] >= 3 and b[3] - b[1] >= 3]
        for j in range(len(boxes)):
            light.append(int(k.rsplit("-", 1)[1])); sign.append((im["doc"], j))
    if len(light) != meta["n"]:
        raise SystemExit(f"canvas count {meta['n']} differs from the index's {len(light)}")
    groups = defaultdict(list)
    for i, s in enumerate(sign):
        groups[s].append(i)
    device = torch.device("cuda")
    path = WORK / "results" / "renders_eval.json"
    res = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for name in sys.argv[1:]:
        ck = torch.load(WORK / "models" / name, map_location="cpu", weights_only=False)
        cidx = {c: i for i, c in enumerate(ck["classes"])}
        model = build_model(len(ck["classes"]), ck["arch"]).to(device).to(memory_format=torch.channels_last)
        model.load_state_dict(ck["state_dict"])
        sp = Split(meta, cidx, device)
        lg = logits_of(model, sp, torch.tensor(ck["la_mask"]))
        top1 = (lg.argmax(1) == sp.y).cpu().numpy()
        top5 = (lg.topk(5, 1).indices == sp.y[:, None]).any(1).cpu().numpy()
        per_light = defaultdict(lambda: [0, 0, 0])
        for li, a, b in zip(light, top1, top5):
            per_light[li][0] += 1; per_light[li][1] += int(a); per_light[li][2] += int(b)
        ids = list(groups.values())
        any_light = float(np.mean([top1[ix].any() for ix in ids]))
        mean_lg = torch.stack([lg[ix].mean(0) for ix in ids])
        all_lights = float((mean_lg.argmax(1) == torch.stack([sp.y[ix[0]] for ix in ids])).float().mean())
        res[name] = {"inscribe_derived_model": bool(ck.get("inscribe_derived", False)), "signs": len(ids),
                     "canvases": len(light), "top1": float(top1.mean()), "top5": float(top5.mean()),
                     "any_light_top1": any_light, "all_lights_top1": all_lights,
                     "per_light": {str(li): {"az_el": index["lights"][li], "n": n, "top1": a / n, "top5": b / n}
                                   for li, (n, a, b) in sorted(per_light.items())}}
        print(f"{name}: {len(ids)} signs, {len(light)} canvases; top-1 {top1.mean():.3f}, top-5 {top5.mean():.3f}; "
              f"any light {any_light:.3f}; all lights {all_lights:.3f}", flush=True)
        del model
        torch.cuda.empty_cache()
    path.write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
