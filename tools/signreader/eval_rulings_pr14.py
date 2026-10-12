"""PR #14 comparison of the default reader, step 3 (reading, after an arm's reader.py eval): what the arm's default
reader makes of the ruling lines, and the further readings that compare_default_pr14.py scores. Torch is needed at run
time only; the analysis helpers are torch-free (tests/test_signreader_pr14_default.py).

Why. PR #14 relabels the ruling lines that lineara.xyz stores as the numeral 10 ('10' -> '—'). The reader adds up
numeral components (layout.to_tokens: 90 + 7 -> 97), so a ruling line read as 10 can raise a total or stand as a
numeral of its own. A '—' is a token of its own: it ends a numeral, and scoring.pred_tokens ignores it, so a '—' read
on a numeral stroke between two numerals splits a total ('90', '—', '7' instead of 97). In the k-fold comparison the
classifier trained on PR #14's maps read ruling lines as '—', and the one trained on 9c81beb's maps as 10
(describe_pr14.py). This script records what the whole reader of one arm does with them.

Ruling lines: the boxes labelled '—' in the common index (arm b's, i.e. PR #14's map) on the held-out images:
- on the 45 images that reader.py eval reads and scores (the photograph and the drawing of each document in
  config.HELDOUT_DOCS): 12, on HT 117a, HT 86a and TY 3a;
- on the other faces of the held-out tablets (test split, not read by reader.py eval): 7 more, on HT 9b, TY 3b and
  ZA 15b.

Images read: the 45 images of reader.py eval, and the other 26 test-split images of the held-out tablets (13 faces,
each a photograph and a drawing; 186 gold signs and 70 gold numerals per view). Two box sources:
  detected      the arm's detector;
  common_boxes  the true boxes of the common index, the same for every arm (each arm's own index boxes differ on six
                held-out images, which would favour arm b by construction).
The arm's default reader reads exactly as reader.py eval does (reader.read_modes): the classifier set and v3 windows
chosen on validation (results/classifier_choice.json), the sequence model at the weight that reader.py eval chose on
validation (read from results/reader_eval_<tag>.json, not tuned again), and the word-break model.

Matching a ruling line to detections (registered before any arm was trained). A ruling line is long and thin (11-39 px
high, 249-555 px wide), and IoU fails for such boxes: a detection twice as tall as the line, or over half of its width
only, falls below 0.5. The current default's detector (models of the main work directory, read on the CPU while this
rule was designed) boxes 8 of the 12 scored ruling lines, all 8 read as 10, and only 2 of the 8 reach IoU 0.5 (0.33 to
0.59); a rule on the share of the detection inside the line box would miss 5 of them. A detection therefore matches a
ruling line (`thin_match`) when
  - its vertical span contains the line's vertical centre,
  - it is at least THIN_ASPECT (3) times as wide as it is high, and
  - it spans at least THIN_COVER (25 %) of the line's width.
On the current default's detections this matches the 8 and both ZA 15b lines, which are 4.7 to 17.4 times as wide as
high and span 42-100 % of their line. It matches none of the 49 sign boxes whose span crosses a line's centre (at
most 0.83 times as wide as high, at most 20 % of the line's width). Every matching detection is recorded: a line found
in pieces gives several, and pieces read as 10 add up to 20 or 30. The number of lines whose best IoU is at least 0.5
(the usual rule) is reported beside it.

Per ruling line and box source: the label read at each piece (sequence model and word breaks), the classifier's own
first choice, and one outcome:
  unmatched       no detection matches (detected boxes only);
  numeral_merged  a piece read as a numeral that layout.to_tokens adds to a numeral which is not part of the line
                  (it changes a total; the token with and without the line's pieces is recorded);
  numeral_alone   a piece read as a numeral that stands as a token of its own (alone, or added up only with other
                  pieces of the same line);
  ruling          read as '—';
  other           read as another label.
'—' elsewhere: every element read as '—' that is not at a ruling line (a detection that matches no ruling line; a true
box whose label is not '—'), with its true label (for a detection: the true box it overlaps with IoU >= 0.5, if any),
its neighbours in its line, and whether it stands between two numerals (it splits a total) or next to one.

Readings, stored like reader.py eval's ('<mode>/<image>' -> tokens per line) in results/readings_pr14_<tag>.json:
  common_boxes, common_boxes+lm, common_boxes+lm+wb   the 45 images, common true boxes (the true-box secondary);
  detected+lm+wb                                      the 45 images, this run's own (checked against reader_eval);
  <mode>|rulings_as_dash                              the same readings (detected+lm+wb, common_boxes+lm+wb) with
                                                      every numeral read at a ruling line relabelled '—', as arm b's
                                                      class reads it, and tokenised again with the same word breaks:
                                                      the numerals without the ruling lines' contribution;
  fixed:detected+lm+wb, fixed:common_boxes+lm+wb      the 45 images read with one configuration for every arm (FIXED:
                                                      v1 + v3, v3 window margin 0.12, sequence-model weight 0.4, the
                                                      current default's), to tell a change of classifier set or weight
                                                      between the arms apart from the models;
  other:<mode>                                        the other held-out faces, in detected+lm+wb and
                                                      common_boxes+lm+wb, each also |rulings_as_dash.
Consistency: the detected+lm+wb readings of the 45 images made here are compared with the arm's reader_eval_<tag>.json;
the images that differ are listed (none expected). Both outputs record the repository's code state
(build_default_pr14.code_state).

Usage: eval_rulings_pr14.py --common-index PATH [--unpinned]
  with LINA_SIGNREADER_WORK=<an arm's work directory>; PATH is arm b's data/index.json, whose hash is
  build_default_pr14.PINNED's index of arm b
Outputs: <WORK>/results/rulings_pr14_<tag>.json, <WORK>/results/readings_pr14_<tag>.json
"""
import argparse
import copy
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import build_default_pr14
from build_pr14 import iou
from config import HELDOUT_DOCS, WORK, stem
from layout import NUMERAL, to_tokens

RULING = "—"
IOU_MATCH = 0.5                    # the usual rule, reported beside the thin-box match
THIN_ASPECT, THIN_COVER = 3.0, 0.25
SOURCES = ("detected", "common_boxes")
WB = {"detected": "detected+lm+wb", "common_boxes": "common_boxes+lm+wb"}      # the read of each source at a line
COMMON_MODES = ("common_boxes", "common_boxes+lm", "common_boxes+lm+wb")
MODES = ("detected", "detected+lm+wb") + COMMON_MODES
DASH = "|rulings_as_dash"
OTHER, FIXED_PREFIX = "other:", "fixed:"
FIXED = {"versions": ("v1", "v3"), "tta_margins": (0.12,), "lm_weight": 0.4}  # the current default's configuration
FIXED_MODES = ("detected+lm+wb", "common_boxes+lm+wb")
OUTCOMES = ("unmatched", "numeral_merged", "numeral_alone", "ruling", "other")


# ----------------------------------------------------------------------------- pure helpers (tested without torch)

def evaluated_images(images: dict) -> list:
    """The images reader.py eval reads, in its order: the photograph and the drawing of each held-out document."""
    return [f"{d}-{s}" for d in HELDOUT_DOCS for s in ("Inscription", "Facsimile") if f"{d}-{s}" in images]


def other_faces(images: dict) -> list:
    """The other test-split images of the held-out tablets: faces that reader.py eval does not read."""
    read = set(evaluated_images(images))
    return sorted(n for n, im in images.items() if im["split"] == "test" and n not in read)


def ruling_lines(images: dict) -> list:
    """Every '—' box of an index on a held-out image, with whether reader.py eval reads that image."""
    held = {stem(d) for d in HELDOUT_DOCS}
    read = set(evaluated_images(images))
    out = []
    for name in sorted(images):
        im = images[name]
        if stem(im["doc"]) in held:
            out += [{"image": name, "doc": im["doc"], "kind": im["kind"], "pos": p, "box": list(b[:4]),
                     "evaluated": name in read} for p, b in enumerate(im["boxes"]) if b[4] == RULING]
    return out


def best_match(box, candidates) -> tuple:
    """(position of the candidate box with the largest IoU, that IoU); (None, 0.0) when no candidate overlaps."""
    best, at = 0.0, None
    for i, c in enumerate(candidates):
        v = iou(box, c)
        if v > best:
            best, at = v, i
    return at, best


def geometry(det, line) -> dict:
    """How a detection lies on a ruling line: IoU, the share of the detection inside the line box (IoA), its width /
    height, the share of the line's width it spans, and whether its vertical span contains the line's centre."""
    ix = max(0.0, min(det[2], line[2]) - max(det[0], line[0]))
    iy = max(0.0, min(det[3], line[3]) - max(det[1], line[1]))
    w, h = det[2] - det[0], det[3] - det[1]
    yc = (line[1] + line[3]) / 2
    return {"iou": round(iou(line, det), 3), "ioa": round(ix * iy / (w * h), 3) if w * h > 0 else 0.0,
            "aspect": round(w / h, 2) if h > 0 else None, "coverage": round(ix / (line[2] - line[0]), 3),
            "centre_inside": det[1] <= yc <= det[3]}


def thin_match(det, line) -> bool:
    """The registered match of a detection to a ruling line: its vertical span contains the line's centre, it is at
    least THIN_ASPECT times as wide as high, and it spans at least THIN_COVER of the line's width."""
    w, h = det[2] - det[0], det[3] - det[1]
    yc = (line[1] + line[3]) / 2
    cover = max(0.0, min(det[2], line[2]) - max(det[0], line[0]))
    return det[1] <= yc <= det[3] and w >= THIN_ASPECT * h and cover >= THIN_COVER * (line[2] - line[0])


def matching(line, dets) -> list:
    """Positions of the detections that match a ruling line (`thin_match`)."""
    return [i for i, d in enumerate(dets) if thin_match(d, line)]


def locate(decoded: list, box) -> tuple:
    """(line, position) of the element whose box is `box`, in decoded lines of (box, label)."""
    for li, line in enumerate(decoded):
        for k, (b, _) in enumerate(line):
            if tuple(b) == tuple(box):
                return li, k
    raise ValueError(f"box {box} is not in the reading")


def reading_at(decoded: list, li: int, k: int, own=None) -> dict:
    """What a reading makes of element k of line li: its label, the label's class (numeral, ruling or other) and, for
    a numeral, whether layout.to_tokens adds it to a numeral outside `own` (positions in the line that belong to the
    same ruling line; default {k}): 'merged' (it changes a total; the token with and without the own pieces) or
    'alone' (a token of its own, possibly the sum of several pieces of the same line)."""
    own = set(own or ()) | {k}
    line = [lab for _, lab in decoded[li]]
    lab = line[k]
    out = {"label": lab, "class": "numeral" if NUMERAL.match(lab) else ("ruling" if lab == RULING else "other"),
           "line": line}
    if out["class"] == "numeral":
        i = j = k
        while i > 0 and NUMERAL.match(line[i - 1]):
            i -= 1
        while j + 1 < len(line) and NUMERAL.match(line[j + 1]):
            j += 1
        total = sum(int(x) for x in line[i:j + 1])
        mine = sum(int(line[p]) for p in range(i, j + 1) if p in own)
        partners = [line[p] for p in range(i, j + 1) if p not in own]
        out.update({"numeral": "merged" if partners else "alone", "token": str(total),
                    "token_without": str(total - mine) if partners else None, "merged_with": partners})
    return out


def describe_line(decoded: list, top1: list, boxes: list) -> dict:
    """The record of one box source at one ruling line. boxes: the elements at the line (the matching detections, or
    the true box); decoded / top1: the source's readings with and without the sequence model (lines of (box, label)).
    Returns the pieces (each its reading_at and top-1) and the line's outcome (see OUTCOMES)."""
    if not boxes:
        return {"pieces": [], "outcome": "unmatched"}
    where = [locate(decoded, b) for b in boxes]
    own = defaultdict(set)
    for li, k in where:
        own[li].add(k)
    pieces = []
    for b, (li, k) in zip(boxes, where):
        l0, k0 = locate(top1, b)
        r = reading_at(decoded, li, k, own[li])
        pieces.append({"box": [round(x, 1) for x in b], **{key: v for key, v in r.items() if key != "line"},
                       "line": r["line"], "top1": top1[l0][k0][1]})
    classes = [(p["class"], p.get("numeral")) for p in pieces]
    if ("numeral", "merged") in classes:
        outcome = "numeral_merged"
    elif any(c == "numeral" for c, _ in classes):
        outcome = "numeral_alone"
    elif any(c == "ruling" for c, _ in classes):
        outcome = "ruling"
    else:
        outcome = "other"
    return {"pieces": pieces, "outcome": outcome}


def outcome(r: dict) -> str:
    """One word for what a box source made of a ruling line (see OUTCOMES)."""
    return r.get("outcome") or "unmatched"


def summarise(records: list) -> dict:
    """Counts of the outcomes per scope (the 45 evaluated images, the other held-out faces, all), view and box source;
    for detected boxes also the lines matched by several detections ('fragmented') and those whose best IoU reaches
    IOU_MATCH ('iou50')."""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    for rec in records:
        for scope in ("evaluated" if rec["evaluated"] else "other_faces", "all"):
            for view in (rec["kind"], "both"):
                for src in SOURCES:
                    if src in rec:
                        c = out[scope][view][src]
                        c["n"] += 1
                        c[outcome(rec[src])] += 1
                        if src == "detected":
                            c["fragmented"] += int(len(rec[src]["pieces"]) > 1)
                            c["iou50"] += int(rec[src].get("iou_best", 0.0) >= IOU_MATCH)
    return {s: {v: {src: dict(c) for src, c in d2.items()} for v, d2 in d1.items()} for s, d1 in out.items()}


def relabel(decoded: list, boxes) -> list:
    """Decoded lines with every numeral at one of `boxes` relabelled '—' (as a reader with the '—' class reads a
    ruling line); everything else unchanged."""
    boxes = {tuple(b) for b in boxes}
    return [[(b, RULING if tuple(b) in boxes and NUMERAL.match(lab) else lab) for b, lab in line] for line in decoded]


def dash_elsewhere(decoded: list, top1: list, at_rulings, true_label) -> list:
    """Every element read as '—' that is not at a ruling line: its box, true label (true_label(box), None if unknown),
    first choice, neighbours, and whether it stands between two numerals of its line (it splits a total) or next to
    one."""
    at_rulings = {tuple(b) for b in at_rulings}
    first = {tuple(b): lab for line in top1 for b, lab in line}
    out = []
    for line in decoded:
        labs = [lab for _, lab in line]
        for k, (b, lab) in enumerate(line):
            if lab != RULING or tuple(b) in at_rulings:
                continue
            prev, nxt = (labs[k - 1] if k else None), (labs[k + 1] if k + 1 < len(labs) else None)
            num = [x is not None and bool(NUMERAL.match(x)) for x in (prev, nxt)]
            t = true_label(b)
            out.append({"box": [round(x, 1) for x in b], "true_label": t, "top1": first.get(tuple(b)), "prev": prev,
                        "next": nxt, "between_numerals": all(num), "next_to_numeral": any(num),
                        "true_numeral": t is not None and bool(NUMERAL.match(t))})
    return out


def summarise_dash(records: list) -> dict:
    """Counts of '—' read elsewhere per scope, view and box source: all, between two numerals, next to one, and on a
    true numeral."""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    for rec in records:
        for scope in ("evaluated" if rec["evaluated"] else "other_faces", "all"):
            for view in (rec["kind"], "both"):
                c = out[scope][view][rec["source"]]
                c["n"] += 1
                for key in ("between_numerals", "next_to_numeral", "true_numeral"):
                    c[key] += int(rec[key])
    return {s: {v: {src: dict(c) for src, c in d2.items()} for v, d2 in d1.items()} for s, d1 in out.items()}


# ----------------------------------------------------------------------------- main (torch)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--common-index", required=True, type=Path, help="arm b's data/index.json")
    ap.add_argument("--unpinned", action="store_true", help="accept a common index other than the pinned one")
    a = ap.parse_args()
    from PIL import Image, ImageOps
    import scoring as sc
    from reader import Ensemble, Reader, default_choice, read_modes   # torch, at run time only
    from train_classifier_v3 import EVAL_MARGIN

    if FIXED["tta_margins"] != (EVAL_MARGIN,):
        raise SystemExit(f"FIXED's v3 margin is not train_classifier_v3.EVAL_MARGIN ({EVAL_MARGIN})")
    blob = a.common_index.read_bytes()
    common_sha = build_default_pr14.sha256(blob)
    if common_sha != build_default_pr14.PINNED["index_sha256"]["b"] and not a.unpinned:
        raise SystemExit(f"{a.common_index} is not the pinned index of arm b (use --unpinned to read it anyway)")
    common = json.loads(blob)["images"]
    own = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))["images"]
    versions, tta = default_choice()
    tag = "+".join(versions)
    ev_path = WORK / "results" / f"reader_eval_{tag}.json"
    if not ev_path.exists():
        raise SystemExit(f"{ev_path} is missing: run reader.py eval first")
    ev = json.loads(ev_path.read_text(encoding="utf-8"))
    if ev["classifiers"] != list(versions) or ev["detector"] != "det_frcnn.pt":
        raise SystemExit(f"{ev_path.name} was read with {ev['classifiers']} / {ev['detector']}, not the default reader")
    w = ev["lm_weight"]
    reader = Reader(versions)
    if reader.det is None or reader.boundary is None:
        raise SystemExit("the arm needs its detector and its word-break model (train_detector.py, train_boundary.py, "
                         "boundary_combo.py)")
    same_config = (tuple(versions), tuple(tta), w) == (FIXED["versions"], FIXED["tta_margins"], FIXED["lm_weight"])
    fixed = copy.copy(reader)
    if not same_config:
        fixed.cls = (reader.cls if (tuple(versions), tuple(tta)) == (FIXED["versions"], FIXED["tta_margins"])
                     else Ensemble(FIXED["versions"], FIXED["tta_margins"]))
    evaluated = evaluated_images(common)
    if evaluated != evaluated_images(own):
        raise SystemExit("the arm's index and the common index have different held-out images")
    others = other_faces(common)
    rulings = ruling_lines(common)
    by_image = defaultdict(list)
    for r in rulings:
        by_image[r["image"]].append(r)
    if not {r["image"] for r in rulings} <= set(evaluated) | set(others):
        raise SystemExit("a ruling line lies on an image that is neither evaluated nor another held-out face")
    names = evaluated + others
    readings, differing, dashes = {}, [], []
    rows = {m: defaultdict(list) for m in COMMON_MODES}
    for name in names:
        im = common[name]
        if name not in own or own[name]["path"] != im["path"]:
            raise SystemExit(f"{name}: the arm's picture is not the common index's")
        gray = ImageOps.grayscale(Image.open(im["path"]))
        src = {"detected": reader.detect(gray), "common_boxes": [tuple(b[:4]) for b in im["boxes"]]}
        breaks = {}
        res = read_modes(reader, gray, src, MODES, w, breaks)
        at = {s: set() for s in SOURCES}                       # the elements at ruling lines, per box source
        hits = Counter()
        for r in by_image[name]:
            pos = matching(r["box"], src["detected"])
            hits.update(pos)
            _, best = best_match(r["box"], src["detected"])
            frags = [tuple(src["detected"][i]) for i in pos]
            r["detected"] = {"iou_best": round(best, 3), **describe_line(res[WB["detected"]][0], res["detected"][0],
                                                                         frags)}
            for piece, i in zip(r["detected"]["pieces"], pos):
                piece.update(geometry(src["detected"][i], r["box"]), shared=None)
            r["common_boxes"] = describe_line(res[WB["common_boxes"]][0], res["common_boxes"][0], [tuple(r["box"])])
            at["detected"] |= set(frags)
            at["common_boxes"].add(tuple(r["box"]))
        for r in by_image[name]:                               # one detection matching two ruling lines
            for piece, i in zip(r["detected"]["pieces"], matching(r["box"], src["detected"])):
                piece["shared"] = hits[i] > 1
        prefix = "" if name in evaluated else OTHER
        for s in SOURCES:
            mode = WB[s]
            readings[f"{prefix}{mode}/{name}"] = res[mode][1]
            readings[f"{prefix}{mode}{DASH}/{name}"] = to_tokens(relabel(res[mode][0], at[s]), breaks[mode])
        truth = {tuple(b[:4]): b[4] for b in im["boxes"]}

        def true_label(box, source):
            if source == "common_boxes":
                return truth.get(tuple(box))
            p, v = best_match(box, [tuple(b[:4]) for b in im["boxes"]])
            return im["boxes"][p][4] if p is not None and v >= IOU_MATCH else None

        for s in SOURCES:
            dashes += [{"image": name, "kind": im["kind"], "evaluated": name in evaluated, "source": s, **d}
                       for d in dash_elsewhere(res[WB[s]][0], res[s][0], at[s], lambda b, s=s: true_label(b, s))]
        if name in evaluated:
            doc, suffix = name.rsplit("-", 1)
            kind = "photo" if suffix == "Inscription" else "drawing"
            for mode in COMMON_MODES:
                readings[f"{mode}/{name}"] = res[mode][1]
                rows[mode][kind].append(sc.score(sc.gold_tokens(doc), sc.pred_tokens(res[mode][1])))
            if res["detected+lm+wb"][1] != ev["readings"].get(f"detected+lm+wb/{name}"):
                differing.append(name)
            resf = res if same_config else read_modes(fixed, gray, src, FIXED_MODES, FIXED["lm_weight"])
            for mode in FIXED_MODES:
                readings[f"{FIXED_PREFIX}{mode}/{name}"] = resf[mode][1]
    common_rec = {"path": a.common_index.resolve().as_posix(), "sha256": common_sha}
    code = build_default_pr14.code_state()
    base = {"classifiers": list(versions), "tta_margins": list(tta), "detector": "det_frcnn.pt", "lm_weight": w,
            "word_breaks": reader.boundary_rule, "common_index": common_rec,
            "fixed": {k: list(v) if isinstance(v, tuple) else v for k, v in FIXED.items()},
            "fixed_same_as_default": same_config, "code": code}
    summary = {m: {k: {"reader": sc.pooled(rows[m][k])} for k in rows[m]} for m in COMMON_MODES}
    (WORK / "results" / f"readings_pr14_{tag}.json").write_text(json.dumps(
        {**base, "held_out_docs": ev["held_out_docs"], "images": {"evaluated": evaluated, "other_faces": others},
         "summary": summary, "readings": readings}, ensure_ascii=False, indent=1), encoding="utf-8")
    match_rule = {"thin_aspect": THIN_ASPECT, "thin_cover": THIN_COVER, "iou_reported": IOU_MATCH}
    out = {**base, "match_rule": match_rule, "images_read": names,
           "consistency": {"images": len(evaluated), "differing_from_reader_eval": differing},
           "rulings": rulings, "summary": summarise(rulings), "dash_elsewhere": dashes,
           "dash_summary": summarise_dash(dashes)}
    (WORK / "results" / f"rulings_pr14_{tag}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                                encoding="utf-8")
    for r in rulings:
        d, c = r["detected"], r["common_boxes"]
        det = ", ".join(f"{p['label']} (top-1 {p['top1']}, IoU {p['iou']:.2f})" for p in d["pieces"]) or "-"
        tb = c["pieces"][0]
        print(f"{r['image']:<20} {'eval ' if r['evaluated'] else 'other'} box {r['pos']:>3}  detected: "
              f"{outcome(d):<15} {det:<44} true box: {outcome(c):<15} {tb['label']:<6} (top-1 {tb['top1']})")
    for scope, d1 in out["summary"].items():
        for view, d2 in d1.items():
            print(f"{scope:<12} {view:<8} " + "  ".join(f"{src}: {dict(sorted(c.items()))}" for src, c in d2.items()))
    for scope, d1 in out["dash_summary"].items():
        for view, d2 in d1.items():
            print(f"'—' elsewhere {scope:<12} {view:<8} " + "  ".join(f"{src}: {dict(sorted(c.items()))}"
                                                                      for src, c in d2.items()))
    print(f"consistency with {ev_path.name}: {len(differing)} of {len(evaluated)} images differ {differing}")
    for m in COMMON_MODES:
        print(f"{m:<20} " + "  ".join(f"{k} signs {summary[m][k]['reader']['sign_recall']:.3f}" for k in summary[m]))
    print(f"code: HEAD {code['head']}, tools/signreader tree {code['tree']}, uncommitted {code['uncommitted']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
