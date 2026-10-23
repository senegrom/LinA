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

Three benchmark photographs are also lineara.xyz images of other tablets, and those copies are training images of our
benchmark classifiers (IN_TRAINING; make_bench_work.py moves images by document). The strata ending in
'_not_in_training' leave them out, and the sign-by-sign comparison is repeated on the like-for-like stratum without
them. The other strata are those of the 2026-09 runs.

Usage: BOTHROS_DIR=<clone> BOTHROS_IMAGES=<root> python benchmark_bothros.py [--cls v1,v2] [--tta M[,M...]]
       [--strata-index F] [--bothros-records F]
       python benchmark_bothros.py --resummarise RESULT.json [--versus OTHER.json ...]
  --tta           v3's test-time window margins; default: those chosen on val (results/classifier_choice.json), as
                  reader.py reads. --tta 0.12 is a single window, as in the 2026-09 runs.
  --strata-index  the index.json whose lineara.xyz image maps define the strata (default <WORK>/data/index.json).
                  The default reader's index holds PR #14's maps and the picture PR #14 puts in place of the HTWa1005
                  photograph BOTHROS boxed, whose two boxes then count as unverified; an index of the upstream maps
                  (43fe7cf or 9c81beb) keeps the strata of the 2026-09 runs.
  --resummarise   scores a stored result again from its rows (no torch, no images; each row keeps the registration
                  stored with it) with today's stratum definitions and writes RESULT.resummarised.json next to
                  RESULT.json, which is left as it is. Every stratum and comparison stored in RESULT.json must come
                  out unchanged, or the exit code is 1.
  --versus        with --resummarise: RESULT's rows against another stored configuration's on the same boxes, sign
                  by sign (how many first choices differ, and which configuration alone is right).
Without --resummarise every run writes <WORK>/results/benchmark_bothros.json, replacing the previous run's.
"""
from __future__ import annotations

import hashlib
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
# Benchmark photographs that lineara.xyz also files under another tablet: the same photograph, cropped differently.
# make_bench_work.py moves images by document, so those copies stayed in the training split of the 2026-09 and 2026-10
# benchmark classifiers. Found 2026-10-21 by comparing each benchmark photograph with the photographs of its own series
# (normalised cross-correlation of the inscribed region over scale, NCC, against the series' next-best photograph) and
# checked by eye (the same outline, chips and strokes). A screen of all lineara.xyz pictures on 2026-10-23 (local
# features over every series, verified by alignment and by eye) found no other benchmark photograph among the training
# images, and GORILA's plates show which tablet each of the three photographs is. Photograph: (the training image it
# duplicates, provenance).
IN_TRAINING = {
    "HTWa1005-Inscription.jpg": ("HTWa1018-Inscription", "shows HT Wa 1018 (R715; GORILA II 68); HT Wa 1018's map has "
                                 "SI, KA; NCC 0.914, next 0.794"),
    "KHWc2034-Inscription.jpg": ("KHWc2035-Inscription", "shows KH Wc 2035 (GORILA III 127); O in both maps; "
                                 "NCC 0.868, next 0.839"),
    "KHWc2110-Inscription.jpg": ("KHWc2109-Inscription", "shows KH Wc 2110 (GORILA III 145); KH Wc 2109's map has "
                                 "*86+*188; NCC 0.930, next 0.623"),
}
NOT_IN_TRAINING = "_not_in_training"
LIKE_FOR_LIKE = "lineara_imagemap_same_label_in_our_label_space"
LIKE_FOR_LIKE_CLEAN = LIKE_FOR_LIKE + NOT_IN_TRAINING
STRATUM_WIDTH = len(LIKE_FOR_LIKE_CLEAN)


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


def in_training(r) -> bool:
    """The row's photograph is in IN_TRAINING: our classifiers trained on a copy filed under another tablet."""
    return Path(r["image"]).name in IN_TRAINING


def like_for_like(r, clean=False) -> bool:
    """A confirmed box whose label is the same in both annotations and names a sign we can output; clean: and its
    photograph is not in IN_TRAINING."""
    return (r["registration"] == "lineara_imagemap" and r.get("imagemap_label") == r.get("gold")
            and r["gold_in_label_space"] and not (clean and in_training(r)))


def summary(rows, key_top1="top1_ok", key_top5="top5_ok"):
    out = {}
    strata = defaultdict(list)
    for r in rows:
        strata["all"].append(r)
        if not in_training(r):
            strata["all" + NOT_IN_TRAINING].append(r)
        strata[r["registration"]].append(r)
        if r["registration"] != "misregistered":
            strata["registered"].append(r)
            if r["gold_in_label_space"]:
                strata["registered_in_our_label_space"].append(r)
        if r["registration"] == "lineara_imagemap" and r.get("imagemap_label") == r.get("gold"):
            strata["lineara_imagemap_same_label"].append(r)
        if like_for_like(r):
            strata[LIKE_FOR_LIKE].append(r)
            if not in_training(r):
                strata[LIKE_FOR_LIKE_CLEAN].append(r)
    for s, rs in strata.items():
        n, k1, k5 = len(rs), sum(r[key_top1] for r in rs), sum(r[key_top5] for r in rs)
        out[s] = {"n": n, "top1": k1 / n, "top1_wilson": wilson(k1, n), "top5": k5 / n, "top5_wilson": wilson(k5, n)}
    return out


def oracle(versions, tta=None, strata_index=None):
    """Our rows, the number of degenerate boxes skipped, and the v3 window margins used (None without v3)."""
    from reader import Reader
    reader = Reader(versions, tta_margins=tta)
    table = code_to_label()
    index = json.loads(Path(strata_index or WORK / "data" / "index.json").read_text(encoding="utf-8"))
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
    return rows, degenerate, (list(reader.cls.tta) if "v3" in versions else None)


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


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p from the discordant counts b and c."""
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def paired(ours, both, clean=False):
    """Sign-by-sign comparison on the like-for-like stratum (confirmed box, same label, a sign we can name); clean: on
    that stratum without the photographs in IN_TRAINING."""
    by = {(r["image"], r["gt_idx"]): r for r in both}
    keys = [(r["image"], r["gt_idx"]) for r in ours if like_for_like(r, clean) and (r["image"], r["gt_idx"]) in by]
    mine = {(r["image"], r["gt_idx"]): r for r in ours}
    out = {"n": len(keys)}
    for key in ("top1_ok", "top5_ok"):
        b = sum(1 for k in keys if by[k][key] and not mine[k][key])
        c = sum(1 for k in keys if mine[k][key] and not by[k][key])
        out[key] = {"bothros_only": b, "ours_only": c, "mcnemar_exact_p": mcnemar_exact(b, c)}
    return out


def versus(ours, other):
    """Our rows against another configuration's rows on the same boxes, per stratum of ours (all boxes and the
    like-for-like strata, each with and without IN_TRAINING): how many first choices differ, and how often each
    configuration alone is right (exact McNemar)."""
    by = {(r["image"], r["gt_idx"]): r for r in other}
    out = {}
    for s, keep in (("all", lambda r: True), ("all" + NOT_IN_TRAINING, lambda r: not in_training(r)),
                    (LIKE_FOR_LIKE, like_for_like), (LIKE_FOR_LIKE_CLEAN, lambda r: like_for_like(r, True))):
        pairs = [(r, by[(r["image"], r["gt_idx"])]) for r in ours if keep(r) and (r["image"], r["gt_idx"]) in by]
        out[s] = {"n": len(pairs), "first_choice_differs": sum(a["top5"][0] != o["top5"][0] for a, o in pairs)}
        for key in ("top1_ok", "top5_ok"):
            c = sum(1 for a, o in pairs if a[key] and not o[key])
            b = sum(1 for a, o in pairs if o[key] and not a[key])
            out[s][key] = {"this_only": c, "other_only": b, "mcnemar_exact_p": mcnemar_exact(c, b)}
    return out


def in_training_record():
    return {k: {"training_image": t, "provenance": p} for k, (t, p) in IN_TRAINING.items()}


def show_summary(summ):
    for s, v in summ.items():
        print(f"  {s:<{STRATUM_WIDTH}} {fmt(v)}")


def show_bothros(res):
    """Print BOTHROS's summary, its answers on the boxes that frame no sign and both sign-by-sign comparisons."""
    brows, meta = res["bothros"]["rows"], res["bothros"]["meta"]
    print(f"BOTHROS ({meta.get('classifier', '?')}), joined {len(brows)} of {len(res['ours']['rows'])} signs")
    show_summary(res["bothros"]["summary"])
    mis = [r for r in brows if r["registration"] == "misregistered"]
    if mis:
        conf = [r["top5_probs"][0] for r in mis if r["top1_ok"]]
        print(f"  BOTHROS on boxes that frame no sign: {sum(r['top1_ok'] for r in mis)}/{len(mis)} named correctly"
              + (f", median confidence of the correct ones {median(conf):.2f}" if conf else ""))
    for name, stratum in (("paired", LIKE_FOR_LIKE), ("paired" + NOT_IN_TRAINING, LIKE_FOR_LIKE_CLEAN)):
        pr = res[name]
        print(f"paired, {stratum} (n={pr['n']}):")
        for key in ("top1_ok", "top5_ok"):
            v = pr[key]
            print(f"  {key[:4]}: BOTHROS-only {v['bothros_only']}, ours-only {v['ours_only']}, "
                  f"exact McNemar p={v['mcnemar_exact_p']:.4f}")


def resummarise(path, versus_paths=()):
    """Score a stored result again from its rows with today's stratum definitions (no torch, no images; each row keeps
    its stored registration). Writes
    <stem>.resummarised.json next to it, leaving the stored file as it is, and checks that every stratum and comparison
    stored there comes out unchanged. Returns (output path, whether they all did)."""
    src = Path(path)
    out = src.with_name(src.stem + ".resummarised.json")
    d = json.loads(src.read_text(encoding="utf-8"))
    if "resummarised_from" in d:
        sys.exit(f"{src} is a re-summarised result: pass the stored result it came from")
    rows = d["ours"]["rows"]
    res = {**d, "resummarised_from": {"path": str(src), "sha256": hashlib.sha256(src.read_bytes()).hexdigest()},
           "in_training": in_training_record(), "ours": {"summary": summary(rows), "rows": rows}}
    stored, new = {"ours": d["ours"]["summary"]}, {"ours": res["ours"]["summary"]}
    if "bothros" in d:
        brows = d["bothros"]["rows"]
        res["bothros"] = {**d["bothros"], "summary": summary(brows)}
        res["paired"] = paired(rows, brows)
        res["paired" + NOT_IN_TRAINING] = paired(rows, brows, clean=True)
        stored.update(bothros=d["bothros"]["summary"], paired=d.get("paired", {}))
        new.update(bothros=res["bothros"]["summary"], paired=res["paired"])
        if "paired" + NOT_IN_TRAINING in d:          # results written since 2026-10-21 carry the second comparison
            stored["paired" + NOT_IN_TRAINING] = d["paired" + NOT_IN_TRAINING]
            new["paired" + NOT_IN_TRAINING] = res["paired" + NOT_IN_TRAINING]
    new = json.loads(json.dumps(new))
    unchanged = {k: all(new[k].get(s) == v for s, v in stored[k].items()) for k in stored}
    res["stored_strata_unchanged"] = unchanged
    if versus_paths:
        res["versus"] = []
        for p in versus_paths:
            o = json.loads(Path(p).read_text(encoding="utf-8"))
            res["versus"].append({"path": str(p), "sha256": hashlib.sha256(Path(p).read_bytes()).hexdigest(),
                                  "classifiers": o.get("classifiers"), "tta_margins": o.get("tta_margins"),
                                  "strata": versus(rows, o["ours"]["rows"])})
    assert out != src
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    win = f", v3 windows {d['tta_margins']}" if d.get("tta_margins") else ""
    print(f"{src} -> {out}\nours ({'+'.join(d['classifiers'])}{win}), work {d.get('work')}")
    show_summary(res["ours"]["summary"])
    if "bothros" in res:
        show_bothros(res)
    for v in res.get("versus", []):
        print(f"versus {v['path']} ({'+'.join(v['classifiers'] or [])}), top-1 sign by sign:")
        for s, x in v["strata"].items():
            t = x["top1_ok"]
            print(f"  {s:<{STRATUM_WIDTH}} n={x['n']:>3} first choices differ {x['first_choice_differs']:>2}, "
                  f"this-only {t['this_only']}, other-only {t['other_only']}, "
                  f"exact McNemar p={t['mcnemar_exact_p']:.4f}")
    print(f"stored strata and comparisons unchanged: {unchanged}")
    return out, all(unchanged.values())


def main():
    if "--resummarise" in sys.argv:
        versus_paths = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--versus"]
        _, unchanged = resummarise(sys.argv[sys.argv.index("--resummarise") + 1], versus_paths)
        sys.exit(0 if unchanged else 1)
    versions = ("v1", "v2")
    if "--cls" in sys.argv:
        versions = tuple(sys.argv[sys.argv.index("--cls") + 1].split(","))
    tta = tuple(float(m) for m in sys.argv[sys.argv.index("--tta") + 1].split(",")) if "--tta" in sys.argv else None
    strata = Path(sys.argv[sys.argv.index("--strata-index") + 1] if "--strata-index" in sys.argv
                  else WORK / "data" / "index.json")
    rows, degenerate, margins = oracle(versions, tta, strata)
    res = {"classifiers": list(versions), "tta_margins": margins, "work": str(WORK),
           "strata_index": {"path": str(strata), "sha256": hashlib.sha256(strata.read_bytes()).hexdigest()},
           "degenerate_boxes_skipped": degenerate, "misregistered": MISREGISTERED, "checked": CHECKED,
           "in_training": in_training_record(), "ours": {"summary": summary(rows), "rows": rows}}
    disagree = [(Path(r["image"]).stem, r["code"], r["gold"], r["imagemap_label"]) for r in rows
                if r["registration"] == "lineara_imagemap" and r["imagemap_label"] != r["gold"]]
    res["label_disagreements"] = disagree
    print(f"same box, different label (BOTHROS gold vs lineara.xyz): {len(disagree)}")
    for d in disagree:
        print("  ", *d)
    win = f", v3 windows {margins}" if margins else ""
    print(f"ours ({'+'.join(versions)}{win}), strata from {strata}, degenerate boxes skipped: {degenerate}")
    show_summary(res["ours"]["summary"])
    if "--bothros-records" in sys.argv:
        brows, meta = bothros_rows(sys.argv[sys.argv.index("--bothros-records") + 1], rows)
        res["bothros"] = {"summary": summary(brows), "meta": meta, "rows": brows}
        res["paired"] = paired(rows, brows)
        res["paired" + NOT_IN_TRAINING] = paired(rows, brows, clean=True)
        show_bothros(res)
    work("results", "benchmark_bothros.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
