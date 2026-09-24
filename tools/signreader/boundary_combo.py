"""Choose how the reader decides word breaks between adjacent syllabic signs: the spacing rule, the boundary model, or
'rule OR model >= t'. The choice and t are made on the validation pairs; the test pairs are scored once.
Output: results/boundary_combo.json (read by reader.py)."""
import json
import sys
from collections import defaultdict

import numpy as np
import torch

from config import WORK
from layout import WORD_GAP
from train_boundary import Net, by_kind, probs, prf


def main():
    data = json.loads((WORK / "data" / "boundaries.json").read_text(encoding="utf-8"))["pairs"]
    split = defaultdict(list)
    for p in data:
        split[p["split"]].append(p)
    ck = torch.load(WORK / "models" / "boundary_resnet18.pt", map_location="cpu", weights_only=False)
    device = torch.device("cuda")
    model = Net(pretrained=False).to(device)
    model.load_state_dict(ck["state_dict"])
    pv, pt = probs(model, split["val"], device), probs(model, split["test"], device)
    rule_v = [p["gap_rel"] > WORD_GAP for p in split["val"]]
    rule_t = [p["gap_rel"] > WORD_GAP for p in split["test"]]
    gold_v = [p["label"] for p in split["val"]]
    options = {("rule", None): rule_v}
    for t in np.arange(0.3, 0.96, 0.05):
        options[("model", round(float(t), 2))] = [q >= t for q in pv]
        options[("rule_or_model", round(float(t), 2))] = [r or q >= t for r, q in zip(rule_v, pv)]
    scored = {k: prf(v, gold_v)["f1"] for k, v in options.items()}
    best = max(scored, key=scored.get)
    mode, t = best
    if mode == "rule":
        pred_t = rule_t
    elif mode == "model":
        pred_t = [q >= t for q in pt]
    else:
        pred_t = [r or q >= t for r, q in zip(rule_t, pt)]
    out = {"choice": {"mode": mode, "threshold": t}, "val_f1": scored[best], "test": by_kind(split["test"], pred_t),
           "test_rule": by_kind(split["test"], rule_t)}
    (WORK / "results" / "boundary_combo.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("choice on val:", best, "val F1", round(scored[best], 3))
    for k in ("photo", "drawing", "all"):
        a, b = out["test"][k], out["test_rule"][k]
        print(f"TEST {k:<7} chosen P {a['precision']:.3f} R {a['recall']:.3f} F1 {a['f1']:.3f} | rule F1 {b['f1']:.3f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
