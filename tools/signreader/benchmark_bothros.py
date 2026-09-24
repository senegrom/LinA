"""Benchmark against BOTHROS (github.com/jmacdonald263/bothros) on BOTHROS's own held-out Linear A oracle set.

BOTHROS ships ground-truth boxes for 52 held-out tablets (`eval/heldout/la_oracle.json`, 88 boxes, 87 of non-zero
size) and documents its benchmark weights as trained without those tablets. Ours are compared only when trained without
them too: a WORK directory whose indexes put those tablets in split 'bench' (see README.md).

Classifier oracle: every non-degenerate box is cropped and classified; BOTHROS's AB codes are mapped to our labels
through the Unicode sign table (la_code_labels.json). Top-1 / top-5 with Wilson intervals, overall and per stratum:

  lineara_imagemap  the box coincides (IoU >= 0.9, same sign) with a lineara.xyz image-map box, i.e. an independent
                    annotation confirms it;
  checked           no image-map box exists, but the box frames the sign (inspected by eye at full resolution);
  misregistered     the box frames no sign (inspected by eye at full resolution; see MISREGISTERED).

With --bothros-records (the per-item JSON written by BOTHROS's eval/eval_classifier_oracle.py) BOTHROS's own
results are scored on the same strata, and both models are compared sign for sign (exact McNemar) on the like-for-like
stratum: a confirmed box whose label is the same in both annotations and names a sign our classifiers can output.

Usage: BOTHROS_DIR=<clone> BOTHROS_IMAGES=<root> python benchmark_bothros.py [--cls v1,v2] [--bothros-records F]
"""
from __future__ import annotations

import json
import math
import os
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from statistics import median

from PIL import Image, ImageOps

from config import WORK, work

BOTHROS_DIR = Path(os.environ.get("BOTHROS_DIR", "bothros"))
IMAGES = Path(os.environ.get("BOTHROS_IMAGES", "."))
SUB = str.maketrans({"₂": "2", "₃": "3"})

# Manual registration audit, 2026-09-24 (images rendered with the boxes at full resolution).
MISREGISTERED = {
    "PSZa2-Inscription.jpg": "all 16 boxes lie on blank stone or on the paper background (the inscription runs down the "
                             "right edge and across the lower fragment); lineara.xyz boxes only PSZa2-Facsimile",
}
CHECKED = {
    "HTWa1148-Inscription.jpg": "one box around the single sign of the roundel",
    "HTWa1150-Inscription.jpg": "one box around the single sign of the roundel",
}


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - r) / d, (c + r) / d)


def code_to_label():
    table = json.loads((WORK / "la_code_labels.json").read_text(encoding="utf-8"))
    return {k: max(v.items(), key=lambda kv: kv[1])[0].translate(SUB) for k, v in table.items()}


def map_gold(code: str, table: dict) -> str:
    if code.startswith("AB") and code[2:].isdigit():
        return table.get(f"AB{int(code[2:]):03d}", code)
    if len(code) == 1 and unicodedata.name(code, "").startswith("AEGEAN NUMBER"):
        return str(unicodedata.numeric(code)).rstrip("0").rstrip(".")
    return code.translate(SUB)


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def registration(name, box, imagemap):
    """(stratum, label of the coinciding image-map box or None). Only the box decides the stratum: rare signs are
    spelled differently in the two annotations (e.g. *411 / *411-VS)."""
    if name in MISREGISTERED:
        return "misregistered", None
    for b in imagemap.get(Path(name).stem, []):
        if iou(box, b[:4]) >= 0.9:
            return "lineara_imagemap", b[4]
    return ("checked" if name in CHECKED else "unverified"), None


def summary(rows, key_top1="top1_ok", key_top5="top5_ok"):
    out = {}
    strata = defaultdict(list)
    for r in rows:
        strata["all"].append(r)
        strata[r["registration"]].append(r)
        if r["registration"] != "misregistered":
            strata["registered"].append(r)
            if r["gold_in_label_space"]:
                strata["registered_in_our_label_space"].append(r)
        if r["registration"] == "lineara_imagemap" and r.get("imagemap_label") == r.get("gold"):
            strata["lineara_imagemap_same_label"].append(r)
            if r["gold_in_label_space"]:
                strata["lineara_imagemap_same_label_in_our_label_space"].append(r)
    for s, rs in strata.items():
        n, k1, k5 = len(rs), sum(r[key_top1] for r in rs), sum(r[key_top5] for r in rs)
        out[s] = {"n": n, "top1": k1 / n, "top1_wilson": wilson(k1, n), "top5": k5 / n, "top5_wilson": wilson(k5, n)}
    return out


def oracle(versions):
    from reader import Reader
    reader = Reader(versions)
    table = code_to_label()
    index = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))
    imagemap = {k: v.get("boxes", []) for k, v in index["images"].items()}
    gt = json.loads((BOTHROS_DIR / "eval" / "heldout" / "la_oracle.json").read_text(encoding="utf-8"))
    rows, degenerate = [], 0
    for rel, e in gt.items():
        if rel.startswith("_"):
            continue
        name = Path(rel).name
        gray = ImageOps.grayscale(Image.open(IMAGES / rel))
        items = []
        for i, (code, b) in enumerate(zip(e["gt_signs"], e.get("gt_bboxes") or [])):
            if not b:
                continue
            if b["width"] <= 0 or b["height"] <= 0:  # BOTHROS's n=87 skips these too
                degenerate += 1
                continue
            items.append((i, code, (b["x"], b["y"], b["x"] + b["width"], b["y"] + b["height"])))
        for (i, code, box), cands in zip(items, reader.classify(gray, [box for _, _, box in items])):
            gold = map_gold(code, table)
            labels = [l for l, _ in cands]
            stratum, lx_label = registration(name, box, imagemap)
            rows.append({"image": rel, "gt_idx": i, "code": code, "gold": gold, "top5": labels,
                         "top1_ok": labels[0] == gold, "top5_ok": gold in labels,
                         "gold_in_label_space": gold in reader.cls.labels,
                         "registration": stratum, "imagemap_label": lx_label})
    return rows, degenerate


def bothros_rows(path, ours):
    """BOTHROS's per-item records joined to our rows on (image, gt_idx)."""
    rec = json.loads(Path(path).read_text(encoding="utf-8"))
    by = {(r["tablet"], r["gt_idx"]): r for r in rec["records"]}
    out = []
    for r in ours:
        b = by.get((r["image"], r["gt_idx"]))
        if b is None:
            continue
        out.append({**{k: r[k] for k in ("image", "gt_idx", "code", "gold", "registration", "imagemap_label",
                                         "gold_in_label_space")},
                    "top5": b["top5"], "top5_probs": b["top5_probs"], "top1_ok": b["correct1"],
                    "top5_ok": b["correct5"]})
    return out, rec.get("meta", {})


def fmt(s):
    lo, hi = s["top1_wilson"]
    return f"n={s['n']:>3} top-1 {s['top1']:.3f} [{lo:.3f}, {hi:.3f}] top-5 {s['top5']:.3f}"


STRATUM_WIDTH = 48
LIKE_FOR_LIKE = "lineara_imagemap_same_label_in_our_label_space"


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p from the discordant counts b and c."""
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def paired(ours, both):
    """Sign-by-sign comparison on the like-for-like stratum (confirmed box, same label, a sign we can name)."""
    by = {(r["image"], r["gt_idx"]): r for r in both}
    keys = [(r["image"], r["gt_idx"]) for r in ours if r["registration"] == "lineara_imagemap"
            and r["imagemap_label"] == r["gold"] and r["gold_in_label_space"] and (r["image"], r["gt_idx"]) in by]
    mine = {(r["image"], r["gt_idx"]): r for r in ours}
    out = {"n": len(keys)}
    for key in ("top1_ok", "top5_ok"):
        b = sum(1 for k in keys if by[k][key] and not mine[k][key])
        c = sum(1 for k in keys if mine[k][key] and not by[k][key])
        out[key] = {"bothros_only": b, "ours_only": c, "mcnemar_exact_p": mcnemar_exact(b, c)}
    return out


def main():
    versions = ("v1", "v2")
    if "--cls" in sys.argv:
        versions = tuple(sys.argv[sys.argv.index("--cls") + 1].split(","))
    rows, degenerate = oracle(versions)
    res = {"classifiers": list(versions), "work": str(WORK), "degenerate_boxes_skipped": degenerate,
           "misregistered": MISREGISTERED, "checked": CHECKED,
           "ours": {"summary": summary(rows), "rows": rows}}
    disagree = [(Path(r["image"]).stem, r["code"], r["gold"], r["imagemap_label"]) for r in rows
                if r["registration"] == "lineara_imagemap" and r["imagemap_label"] != r["gold"]]
    res["label_disagreements"] = disagree
    print(f"same box, different label (BOTHROS gold vs lineara.xyz): {len(disagree)}")
    for d in disagree:
        print("  ", *d)
    print(f"ours ({'+'.join(versions)}), degenerate boxes skipped: {degenerate}")
    for s, v in res["ours"]["summary"].items():
        print(f"  {s:<{STRATUM_WIDTH}} {fmt(v)}")
    if "--bothros-records" in sys.argv:
        brows, meta = bothros_rows(sys.argv[sys.argv.index("--bothros-records") + 1], rows)
        res["bothros"] = {"summary": summary(brows), "meta": meta, "rows": brows}
        print(f"BOTHROS ({meta.get('classifier', '?')}), joined {len(brows)} of {len(rows)} signs")
        for s, v in res["bothros"]["summary"].items():
            print(f"  {s:<{STRATUM_WIDTH}} {fmt(v)}")
        mis = [r for r in brows if r["registration"] == "misregistered"]
        if mis:
            conf = [r["top5_probs"][0] for r in mis if r["top1_ok"]]
            print(f"  BOTHROS on boxes that frame no sign: {sum(r['top1_ok'] for r in mis)}/{len(mis)} named correctly"
                  + (f", median confidence of the correct ones {median(conf):.2f}" if conf else ""))
        res["paired"] = pr = paired(rows, brows)
        print(f"paired, {LIKE_FOR_LIKE} (n={pr['n']}):")
        for key in ("top1_ok", "top5_ok"):
            v = pr[key]
            print(f"  {key[:4]}: BOTHROS-only {v['bothros_only']}, ours-only {v['ours_only']}, "
                  f"exact McNemar p={v['mcnemar_exact_p']:.4f}")
    work("results", "benchmark_bothros.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
