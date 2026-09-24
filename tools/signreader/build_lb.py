"""Build the linearb.xyz (Linear B) sign-box dataset in the index.json schema.

Evidence for the box <-> sign correspondence (see lb_align_stats.py, lb_count_variants.py, lb_tiny.py,
lb_candidates.py, lb_ink_anchor.py and the overlays in overlays/lb_check/):
  * no per-box labels anywhere (imagemap areas = coords only; annotations.js is the Linear A file);
  * area i <-> grapheme i of the inscription's `words` (LB syllabograms + ideograms, Aegean numeral components,
    Aegean weight/measure signs), with 0x0 areas as placeholders for graphemes not visible in the image;
  * images whose area count equals the grapheme count ('exact') are labelled; all other images keep their boxes
    with label 'LB:UNLABELLED'. Py39_PN_0 is left unlabelled (one row looked shifted in the visual check).

Output: <WORK>/data/index_lb.json. Images are referenced in place (no copies).
"""
import json
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from lb_labels import build_char_labels, grapheme_labels, is_placeholder  # noqa: E402
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

sys.stdout.reconfigure(encoding="utf-8")
ROOT = WORK
LB = LINEARB_DIR
C = LB_CACHE
SEED = 20260924
VAL_FRAC = 0.05
EXCLUDE_FROM_LABELLING = {"images/photos/Py39_PN_0.jpg": "row 4 appears shifted by one box in the visual check"}


def siglum(label, key):
    s = re.split(r"\s+\[?\+\]?\s*", label.strip())[0]  # drop joined fragments ('+ 7530', '[+] 1354')
    s = re.sub(r"\([^)]*\)", "", s)  # drop '(1)', '(Ciii)', '(124-M)'
    s = s.replace(" ", "")
    return s if re.match(r"^[A-Z]{2,3}[A-Za-z]*<?\d", s) else key


def main():
    imagemaps = json.load(open(C / "imagemaps.json", encoding="utf-8"))
    ins = json.load(open(C / "inscriptions.json", encoding="utf-8"))
    sizes = json.load(open(C / "sizes.json", encoding="utf-8"))
    idx = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    table = build_char_labels(ins)
    img2ins = defaultdict(list)
    for k, v in ins.items():
        for f in ("images", "facsimileImages"):
            for path in v.get(f, []):
                img2ins[path].append(k)

    images = {}
    stat = Counter()
    dropped = Counter()
    kinds_of_labels = Counter()
    for img, areas in sorted(imagemaps.items()):
        if not areas:
            continue
        if img not in sizes:
            stat["image file missing"] += 1
            continue
        W, H = sizes[img]
        ks = img2ins.get(img, [])
        key = ks[0] if len(ks) == 1 else None
        if key is None:  # unreferenced image: guess the key from the file name, never label it
            guess = re.sub(r"(-Corpus|_PN_\d+|[a-z])$", "", Path(img).stem)
            key_for_doc = guess if guess in ins else Path(img).stem
            g = None
            status = "no-inscription"
        else:
            key_for_doc = key
            g = grapheme_labels(ins[key], table)
            status = "exact" if len(g) == len(areas) else "mismatch"
            if status == "exact" and img in EXCLUDE_FROM_LABELLING:
                status = "excluded"
        stat[status] += 1
        real = [a["coords"] for a in areas if not is_placeholder(a["coords"])]
        mw = statistics.median([c["width"] for c in real]) if real else 0
        mh = statistics.median([c["height"] for c in real]) if real else 0
        boxes = []
        for i, a in enumerate(areas):
            c = a["coords"]
            if is_placeholder(c):
                dropped["placeholder (w or h <= 2 px)"] += 1
                continue
            if c["width"] < 4 or c["height"] < 4 or c["width"] < 0.15 * mw or c["height"] < 0.15 * mh:
                dropped["tiny (< 4 px or < 15% of the image's median box side)"] += 1
                continue
            x0, y0 = max(0, c["x"]), max(0, c["y"])
            x1, y1 = min(W, c["x"] + c["width"]), min(H, c["y"] + c["height"])
            if status == "exact":
                lab, kind = g[i][0], g[i][1]
            else:
                lab, kind = "LB:UNLABELLED", "unlabelled"
            kinds_of_labels[kind] += 1
            boxes.append([x0, y0, x1, y1, lab])
        if not boxes:
            stat["no real boxes"] += 1
            continue
        doc = siglum(ins[key_for_doc]["label"], key_for_doc) if key_for_doc in ins else key_for_doc
        name = "LB-" + img.replace("images/", "").replace("/", "-").rsplit(".", 1)[0]
        images[name] = {"path": str(LB / img).replace("\\", "/"),
                        "kind": "photo" if "/photos/" in img else "drawing",
                        "doc": doc, "split": None, "width": W, "height": H, "boxes": boxes,
                        "lb_key": key_for_doc, "alignment": status,
                        "n_areas": len(areas), "n_graphemes": len(g) if g is not None else None}

    # split: all train except a seeded 5% of documents in val
    docs = sorted({im["doc"] for im in images.values()})
    val_docs = set(random.Random(SEED).sample(docs, k=round(VAL_FRAC * len(docs))))
    for im in images.values():
        im["split"] = "val" if im["doc"] in val_docs else "train"

    labels = Counter(b[4] for im in images.values() for b in im["boxes"])
    out = {
        "classes": sorted(labels),
        "blind_test_docs": idx["blind_test_docs"],
        "source": "linearb.xyz / LinearBExplorer (github.com/mwenge/linearb.xyz @84e0b00): imagemaps.js boxes, "
                  "LinearBInscriptions.js transcriptions; images in <CATALOGUE>/linearb_xyz/",
        "licence": "none stated (all rights reserved by default); local research copy only, do not redistribute",
        "notes": [
            "classes = distinct labels in this file (boxes carry no class_idx).",
            "Boxes come unlabelled from imagemaps.js; area i corresponds to grapheme i of the inscription's "
            "`words` (LB signs, Aegean numeral components, Aegean weight/measure signs); 0x0 areas are "
            "placeholders and were dropped. Only images whose area count equals the grapheme count are labelled "
            "(alignment='exact'); other images keep their boxes labelled 'LB:UNLABELLED' (detector use only).",
            "Syllabograms with a Linear A AB counterpart carry the index.json / lineara.xyz name (DA, RA2, PA3 for "
            "*56, ZU for *79, JU for *65, NWA, TWE, *34, *47, *82, *86, CAP for *22); LB-only syllabograms "
            "'LB:<VALUE>' (LB:JO, LB:WO, LB:RA3, LB:*18 ...).",
            "Numeral components are digit strings as in index.json (one box per component). Shared AB ideograms "
            "*120/*122/*123/*131 -> GRA/OLIV/AROM/VIN; other ideograms 'LB:<name>' (LB:VIR, LB:OVIS:m, LB:*146, "
            "and LB:OVIS/LB:BOS/LB:SUS/LB:CROC/LB:FAR where linearb.xyz writes the ideogram with a syllabogram "
            "character); weight/measure signs LB:M, LB:N, LB:P, LB:L, LB:T, LB:S, LB:V, LB:Z; every sign of a "
            "ligature word containing an ideogram (TELA+KU, TUN+QE, *212VAS+U) -> LB:OTHER.",
            "Word dividers are not boxed (as in index.json). kind: images/photos -> photo (mostly half-tone scans "
            "of printed plates), images/facsimiles (incl. -Corpus) -> drawing.",
            "doc = siglum from the inscription label without joins/parenthesised notes/spaces (e.g. "
            "'KN Vf 1005 + 7530 + fr.' -> 'KNVf1005'); lb_key = linearb.xyz inscription key.",
            "split: all train, except a seeded 5% of docs (seed 20260924) in val.",
        ],
        "excluded_from_labelling": EXCLUDE_FROM_LABELLING,
        "dropped_boxes": dict(dropped),
        "images": images,
    }
    (ROOT / "data" / "index_lb.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")

    # ---- report
    print("image status:", dict(stat))
    print("dropped boxes:", dict(dropped))
    print("label kinds:", dict(kinds_of_labels))
    by = Counter((im["split"], im["kind"], im["alignment"]) for im in images.values())
    nb = Counter()
    for im in images.values():
        nb[(im["split"], im["kind"], im["alignment"])] += len(im["boxes"])
    for k in sorted(by):
        print(f"  {k[0]:<5} {k[1]:<7} {k[2]:<14} images {by[k]:>4} boxes {nb[k]:>6}")
    print("total images", len(images), "boxes", sum(nb.values()), "| docs", len(docs), "val docs", len(val_docs))
    lab_only = Counter(b[4] for im in images.values() if im["alignment"] == "exact" for b in im["boxes"])
    idx_classes = set(idx["classes"])
    tr = Counter(b[4] for im in images.values() if im["alignment"] == "exact" and im["split"] == "train"
                 for b in im["boxes"])
    tr_in = {l: n for l, n in tr.items() if l in idx_classes}
    print(f"labelled boxes: {sum(lab_only.values())}; in index.json classes: "
          f"{sum(n for l, n in lab_only.items() if l in idx_classes)}")
    print(f"train split: {len(tr_in)} index.json classes get extra examples ({sum(tr_in.values())} boxes)")
    print("top 40 labels (labelled images, all splits):", lab_only.most_common(40))
    print("LB: labels:", sorted(((l, n) for l, n in lab_only.items() if l.startswith("LB:")), key=lambda x: -x[1]))
    print("sample docs:", [(im["lb_key"], im["doc"]) for im in list(images.values())[:: max(1, len(images) // 25)]])


if __name__ == "__main__":
    main()
