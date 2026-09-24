"""Word-boundary dataset: for every pair of horizontally adjacent syllabic signs on one line, is there a word break
between them? The lineara.xyz sign maps give each box the index of its word in the transliteration ('word'), and a
divider occupies a word index of its own ('*900' entries without coordinates), so two neighbours with different word
indices are separated by a break (with a visible divider when the skipped index is a '*900' entry).

Output: <WORK>/data/boundaries.json  {pairs: [{image, split, kind, left, right, gap, label, divider}], ...}
Splits come from <WORK>/data/index.json (held-out documents stay 'test').
"""
import json
import re
import sys
from statistics import median

from config import WORK, work
from layout import order_lines

SIGN = re.compile(r"^(?:[A-Z]+[AEIOU][₂₃23]?|[AEIOU][₂₃23]?|\*\d+[A-Z]?)$")


def main():
    raw = json.loads((WORK / "items_image_map.json").read_text(encoding="utf-8"))
    index = json.loads((WORK / "data" / "index.json").read_text(encoding="utf-8"))["images"]
    pairs = []
    for name, im in index.items():
        items = raw.get(name, [])
        dividers = {int(it["word"]) for it in items if it.get("ideogram") == "*900" and str(it.get("word", "")).isdigit()}
        boxes, meta = [], []
        for it in items:
            c = it.get("coords") or {}
            if not c or it.get("ideogram") == "*900" or not str(it.get("word", "")).isdigit():
                continue
            x0, y0 = max(0, c["x"]), max(0, c["y"])
            x1, y1 = min(im["width"], c["x"] + c["width"]), min(im["height"], c["y"] + c["height"])
            if x1 - x0 < 3 or y1 - y0 < 3:
                continue
            boxes.append((x0, y0, x1, y1))
            meta.append((it["ideogram"], int(it["word"])))
        if len(boxes) < 2:
            continue
        med_w = median(b[2] - b[0] for b in boxes)
        for line in order_lines(boxes, meta):
            for (bl, (ll, wl)), (br, (lr, wr)) in zip(line, line[1:]):
                if not (SIGN.match(ll) and SIGN.match(lr)):
                    continue  # numerals and logograms already split words in the reader
                pairs.append({"image": name, "split": im["split"], "kind": im["kind"], "path": im["path"],
                              "left": list(bl), "right": list(br), "gap_rel": (br[0] - bl[2]) / med_w,
                              "label": int(wl != wr),
                              "divider": int(wl != wr and any(k in dividers for k in range(min(wl, wr) + 1, max(wl, wr))))})
    out = {"pairs": pairs, "note": "adjacent syllabic signs on one line; label 1 = word break (from the sign maps' word "
                                   "indices); divider 1 = a '*900' divider entry sits between the two words"}
    work("data", "boundaries.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    from collections import Counter
    c = Counter((p["split"], p["kind"], p["label"]) for p in pairs)
    for k in sorted(c):
        print(k, c[k])
    print("with divider:", sum(p["divider"] for p in pairs), "of", sum(p["label"] for p in pairs), "breaks")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
