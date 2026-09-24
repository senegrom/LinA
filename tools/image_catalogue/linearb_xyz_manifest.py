"""Build manifest rows + a sign-box CSV for the sparse linearb.xyz copy.
LinearBInscriptions.js -> per-inscription label (siglum), site, rights, images.
imagemaps.js -> per-image list of sign areas (x, y, width, height)."""
import csv
import json
import re
from collections import Counter
from pathlib import Path
from common import ROOT, WORK, image_size, sha256_file, write_tsv, log

BASE = ROOT / "linearb_xyz"
REPO = "https://github.com/mwenge/linearb.xyz"
RAW = "https://raw.githubusercontent.com/mwenge/linearb.xyz/84e0b00ec00292e7afd4f88315dd715b11666efb/"


def load_js_json(path, start_pat):
    t = path.read_text(encoding="utf-8")
    i = t.index(start_pat) + len(start_pat)
    body = t[i:].strip()
    body = re.sub(r"\)\s*;?\s*$", "", body) if start_pat.endswith("(") else re.sub(r";\s*$", "", body)
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        body = re.sub(r",\s*([\]}])", r"\1", body)  # JS trailing commas
        return json.JSONDecoder().raw_decode(body)[0]


def main():
    ins = load_js_json(BASE / "LinearBInscriptions.js", "var inscriptions = new Map(")
    ins = {k: v for k, v in ins}
    coords = load_js_json(BASE / "imagemaps.js", "var inscriptionCoordinates =")
    boxes_by_img = {}
    for c in coords:
        if c.get("areas"):
            boxes_by_img.setdefault(c["img"], []).extend(c["areas"])
    img2ins = {}
    for name, v in ins.items():
        for im in v.get("images", []):
            img2ins.setdefault(im, []).append((name, v, "photo"))
        for im in v.get("facsimileImages", []):
            img2ins.setdefault(im, []).append((name, v, "drawing"))
    rows = []
    box_rows = []
    kinds = Counter()
    for p in sorted((BASE / "images").rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        rel = p.relative_to(BASE).as_posix()
        if rel.startswith("images/noimage"):
            continue
        kind = "photo" if "/photos/" in rel else ("drawing" if "/facsimiles/" in rel else "unknown")
        links = img2ins.get(rel, [])
        labels = sorted({v.get("label", "") for _, v, _ in links if v.get("label")})
        sites = sorted({v.get("site", "") for _, v, _ in links if v.get("site")})
        rights = sorted({v.get("imageRights", "") for _, v, _ in links if v.get("imageRights")})
        nb = len(boxes_by_img.get(rel, []))
        w, h = image_size(p)
        notes = [f"LinearBExplorer {'photo' if kind == 'photo' else 'facsimile'}",
                 "site=" + ",".join(sites), f"sign_boxes_in_imagemaps.js={nb}"]
        if "-Corpus" in p.name:
            notes.append("'-Corpus' variant (probably scanned from a printed corpus edition)")
        if rights:
            notes.append("imageRights=" + "; ".join(rights))
        if not links:
            notes.append("image not referenced in LinearBInscriptions.js")
        rows.append({
            "id": "linearbxyz:" + rel.removeprefix("images/"), "script": "LB",
            "siglum": "; ".join(labels), "kind": kind, "source": "linearb.xyz (LinearBExplorer, GitHub)",
            "page_url": REPO, "file_url": RAW + rel,
            "license": "none stated in repository (all rights reserved by default); underlying photos/"
                       "facsimiles from published corpora - copyright status UNCERTAIN; local research copy only",
            "credit": "LinearBExplorer / linearb.xyz by mwenge (GitHub); original image sources not documented per file",
            "width": w, "height": h, "bytes": p.stat().st_size, "sha256": sha256_file(p),
            "local_path": str(p).replace("\\", "/"), "notes": " | ".join(notes),
        })
        kinds[kind] += 1
        for i, a in enumerate(boxes_by_img.get(rel, []), 1):
            c = a.get("coords", {})
            box_rows.append([rel, "; ".join(labels), i, c.get("x"), c.get("y"), c.get("width"),
                             c.get("height"), json.dumps({k: v for k, v in a.items() if k != "coords"},
                                                         ensure_ascii=False)])
    write_tsv(WORK / "manifest_linearbxyz.tsv", rows)
    with open(BASE / "linearb_xyz_sign_boxes.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["image", "inscription_labels", "area_index", "x", "y", "width", "height", "extra"])
        wr.writerows(box_rows)
    log("images", len(rows), kinds, "images with boxes", len({b[0] for b in box_rows}),
        "boxes", len(box_rows))
    # peek at area structure
    for c in coords:
        if c.get("areas"):
            print("example areas:", json.dumps(c, ensure_ascii=False)[:400])
            break


if __name__ == "__main__":
    main()
