"""From sigla/sigla_documents.json build:
  sigla/sigla_sign_boxes.csv  - one row per annotated sign occurrence
  sigla/sigla_coco.json       - COCO-style detection annotations (category = SigLA sign code)
  sigla/crops/<code>/<doc>_<occ>.png - crops cut locally from the drawings (derived data,
                                     same CC BY-NC-SA 4.0 licence; not in catalogue.tsv)"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from PIL import Image
from common import ROOT, jload, log

OUT = ROOT / "sigla"


GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "ε": "epsilon"}


def safe(s):
    for g, n in GREEK.items():
        s = s.replace(g, "_" + n)
    return re.sub(r"[^A-Za-z0-9._+-]", "_", s)


def main():
    make_crops = "--no-crops" not in sys.argv
    docs = jload(OUT / "sigla_documents.json")
    cats = {}
    coco = {"info": {"description": "SigLA sign boxes (Salgarella & Castellan, https://sigla.phis.me), "
                                     "CC BY-NC-SA 4.0; scraped 2026-09-24 for non-commercial research",
                     "version": "2026-09-24"},
            "licenses": [{"id": 1, "name": "CC BY-NC-SA 4.0",
                          "url": "https://creativecommons.org/licenses/by-nc-sa/4.0/"}],
            "images": [], "annotations": [], "categories": []}
    rows = []
    aid = 0
    ncrop = 0
    stats = Counter()
    for di, d in enumerate(docs, 1):
        local = d.get("drawing_local")
        w, h = d.get("drawing_size") or ["", ""]
        coco["images"].append({"id": di, "file_name": local, "width": int(w) if w else None,
                               "height": int(h) if h else None, "sigla_doc": d["doc_id"],
                               "license": 1})
        im = None
        if make_crops and local and Path(local).exists():
            try:
                im = Image.open(local)
                im.load()
            except Exception:  # noqa: BLE001
                im = None
        for o in d.get("occurrences", []):
            if "x" not in o:
                stats["occ_without_box"] += 1
                continue
            codes = o.get("sign_codes") or []
            readings = o.get("readings") or []
            if codes:
                code = "+".join(codes)
            elif "erasure" in (o.get("rect_class", "") + o.get("role", "")).lower():
                code = "ERASURE"
            else:
                code = "UNIDENTIFIED"  # SigLA pop-up shows '[?]'
            certainty = ";".join(sorted({c for c, _ in readings})) if readings else ""
            reading = " | ".join(r for _, r in readings)
            if code not in cats:
                cats[code] = len(cats) + 1
            aid += 1
            coco["annotations"].append({"id": aid, "image_id": di, "category_id": cats[code],
                                        "bbox": [o["x"], o["y"], o["w"], o["h"]],
                                        "area": o["w"] * o["h"], "iscrowd": 0,
                                        "sigla_occ": o["occ"], "role": o.get("role", ""),
                                        "reading": reading, "certainty": certainty})
            crop_path = ""
            if im is not None:
                x0, y0 = max(0, int(o["x"])), max(0, int(o["y"]))
                x1, y1 = min(im.width, int(o["x"] + o["w"])), min(im.height, int(o["y"] + o["h"]))
                if x1 > x0 and y1 > y0:
                    cp = OUT / "crops" / safe(code) / f"{safe(d['doc_id'])}_{o['occ']}.png"
                    cp.parent.mkdir(parents=True, exist_ok=True)
                    if not cp.exists():
                        im.crop((x0, y0, x1, y1)).save(cp)
                    crop_path = str(cp).replace("\\", "/")
                    ncrop += 1
            rows.append([d["doc_id"], o["occ"], code, reading, certainty, o.get("role", ""),
                         o.get("rect_class", ""), o["x"], o["y"], o["w"], o["h"], w, h, local,
                         o.get("crop_url", ""), crop_path])
            stats[o.get("role", "")] += 1
    coco["categories"] = [{"id": i, "name": c, "supercategory": "LinearA"} for c, i in cats.items()]
    (OUT / "sigla_coco.json").write_text(json.dumps(coco, ensure_ascii=False), encoding="utf-8")
    with open(OUT / "sigla_sign_boxes.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["doc_id", "occ", "sign_code", "reading", "reading_certainty", "role",
                     "rect_class", "x", "y", "w", "h", "drawing_w", "drawing_h", "drawing_local",
                     "sigla_crop_url", "local_crop"])
        wr.writerows(rows)
    log("docs", len(docs), "boxes", len(rows), "categories", len(cats), "crops", ncrop, dict(stats))


if __name__ == "__main__":
    main()
