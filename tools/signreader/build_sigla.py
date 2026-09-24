"""Build the SigLA (Linear A tracings, CC BY-NC-SA 4.0) sign-box dataset in the index.json schema.

Output:
  <WORK>/data/sigla_img/<drawing>.png   drawing composited on white, grayscale, long side <= 2048
  <WORK>/data/index_sigla.json          {classes, blind_test_docs, images: {name: {path, kind,
                                                            doc, split, width, height, boxes: [[x0,y0,x1,y1,label]]}}}
Labels: sigla_labels.label_for (lineara.xyz convention, cross-checked by sigla_align.py). Erasures are dropped.
Splits (by document stem, all faces together):
  test  = stem matches the stem of a blind_test_docs entry (checked on the SigLA name, its join components and the
          resolved corpus key)
  val   = stem is a val stem in index.json, or (stems not in index.json) a seeded 8% sample
  train = the rest (stems that are train in index.json stay train)
"""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

from sigla_labels import CorpusResolver, clean_doc, join_components, label_for, stem, stem_ext  # noqa: E402
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

sys.stdout.reconfigure(encoding="utf-8")
ROOT = WORK
CSV = SIGLA_CSV
OUT_DIR = ROOT / "data" / "sigla_img"
MAX_SIDE = 2048
SEED = 20260924
VAL_FRAC = 0.08
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma"}


def safe_name(stem_name: str) -> str:
    s = "".join(GREEK.get(c, c) for c in stem_name)
    return re.sub(r"[^A-Za-z0-9_+.\-]", "", s)


def main():
    idx = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    blind = idx["blind_test_docs"]
    test_stems = {stem(d) for d in blind} | {stem_ext(d) for d in blind}
    index_split = {}
    for im in idx["images"].values():
        index_split.setdefault(stem(im["doc"]), set()).add(im["split"])
    assert all(len(v) == 1 for v in index_split.values())
    index_split = {k: next(iter(v)) for k, v in index_split.items()}

    rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
    by_doc = defaultdict(list)
    for r in rows:
        by_doc[r["doc_id"]].append(r)
    resolver = CorpusResolver()

    # ---- split assignment per document
    doc_info = {}
    for d in sorted(by_doc):
        cd = clean_doc(d)
        key, how = resolver.resolve(cd)
        cands = set()
        for n in [cd] + ([key] if key else []):
            for c in join_components(n):
                cands |= {stem(c), stem_ext(c)}
        group = stem(key) if key else stem_ext(cd)
        doc_info[d] = {"doc": cd, "corpus_key": key, "how": how, "is_test": bool(cands & test_stems),
                       "test_hit": sorted(cands & test_stems), "group": group}
    groups = sorted({v["group"] for v in doc_info.values() if not v["is_test"]})
    new_groups = [g for g in groups if g not in index_split]
    rng = random.Random(SEED)
    val_new = set(rng.sample(new_groups, k=round(VAL_FRAC * len(new_groups))))
    for v in doc_info.values():
        if v["is_test"]:
            v["split"] = "test"
        elif v["group"] in index_split:
            v["split"] = index_split[v["group"]]
            if v["split"] == "test":  # index test stems are exactly the blind stems; should not happen
                print("WARNING: index test stem not caught by blind stems:", v)
        else:
            v["split"] = "val" if v["group"] in val_new else "train"

    # ---- images and boxes
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    images = {}
    excluded = Counter()
    how_counts = Counter()
    rescaled = 0
    small_dropped = 0
    for d, rs in sorted(by_doc.items()):
        info = doc_info[d]
        rs = sorted(rs, key=lambda r: int(r["occ"]))
        kept = []
        for r in rs:
            lab, how = label_for(r["sign_code"], r["reading"], r["role"])
            how_counts[how] += 1
            if lab is None:
                excluded[how] += 1
                continue
            kept.append((lab, float(r["x"]), float(r["y"]), float(r["w"]), float(r["h"])))
        if not kept:
            excluded["image-without-kept-boxes"] += 1
            continue
        src = Path(rs[0]["drawing_local"])
        im = Image.open(src).convert("RGBA")
        W, H = im.size
        assert (W, H) == (int(rs[0]["drawing_w"]), int(rs[0]["drawing_h"])), src
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        g = Image.alpha_composite(bg, im).convert("L")
        s = min(1.0, MAX_SIDE / max(W, H))
        if s < 1.0:
            g = g.resize((round(W * s), round(H * s)), Image.LANCZOS)
            rescaled += 1
        w2, h2 = g.size
        out_path = OUT_DIR / f"{safe_name(src.stem)}.png"
        g.save(out_path, optimize=False, compress_level=6)
        boxes = []
        for lab, x, y, w, h in kept:
            x0, y0 = max(0, round(x * s)), max(0, round(y * s))
            x1, y1 = min(w2, round((x + w) * s)), min(h2, round((y + h) * s))
            if x1 - x0 < 3 or y1 - y0 < 3:
                small_dropped += 1
                continue
            boxes.append([x0, y0, x1, y1, lab])
        name = f"{info['doc']}-SigLA"
        assert name not in images, name
        images[name] = {"path": str(out_path).replace("\\", "/"), "kind": "drawing", "doc": info["doc"],
                        "split": info["split"], "width": w2, "height": h2, "boxes": boxes,
                        "scale": round(s, 6), "source_drawing": str(src).replace("\\", "/")}

    labels = Counter(b[4] for im in images.values() for b in im["boxes"])
    doc_corpus_key = {v["doc"]: {"corpus_key": v["corpus_key"], "how": v["how"]}
                      for v in doc_info.values() if v["how"] != "exact"}
    out = {
        "classes": sorted(labels),
        "blind_test_docs": blind,
        "source": "SigLA - The Signs of Linear A (Salgarella & Castellan), https://sigla.phis.me/ ; "
                  "<CATALOGUE>/sigla/sigla_sign_boxes.csv",
        "licence": "CC BY-NC-SA 4.0 (non-commercial research use; share-alike)",
        "notes": [
            "classes = the distinct labels present in this file (boxes carry no class_idx); map them onto "
            "index.json classes yourself (labels not in index.json classes -> RARE).",
            "labels follow lineara.xyz / index.json names per Unicode sign (e.g. AB30->NI, A303->CYP, A302->OLE, "
            "AB100->VIR+[?], AB180->HIDE+[?], A319->*904, A402VAS->*815, A559/A560->*560, fractions J->¹⁄2, "
            "B->¹⁄3, E->¹⁄₄, A and H->≈¹⁄₆); subscripts 2/3 are plain digits as in index.json.",
            "UNIDENTIFIED = SigLA occurrence without a sign code (SigLA shows [?]); a real sign box, unreadable.",
            "Erasures (role 'Erasure*' / code ERASURE) are excluded. Numerals and word dividers are NOT boxed in "
            "SigLA drawings, so they appear unannotated in these images.",
            "SigLA boxes the fraction compound JE as two boxes (J, E); lineara.xyz boxes it as one '³⁄₄'.",
            "width/height/boxes refer to the saved PNG (long side capped at 2048 px; 'scale' = saved/original).",
            "split: test = blind-test stems; val/train follow index.json's split for the same document stem; "
            "stems not in index.json: seeded 8% val (seed 20260924).",
        ],
        "doc_corpus_key": doc_corpus_key,
        "excluded": dict(excluded),
        "images": images,
    }
    (ROOT / "data" / "index_sigla.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")

    # ---- report
    print("label_for rule counts:", dict(how_counts))
    print("excluded:", dict(excluded), "| tiny boxes dropped:", small_dropped, "| images rescaled:", rescaled)
    by = Counter((im["split"], im["kind"]) for im in images.values())
    nb = Counter()
    for im in images.values():
        nb[(im["split"], im["kind"])] += len(im["boxes"])
    for k in sorted(by):
        print(f"  {k[0]:<5} {k[1]:<7} images {by[k]:>5} boxes {nb[k]:>6}")
    print("total images", len(images), "boxes", sum(nb.values()))
    test_docs = sorted({im["doc"] for im in images.values() if im["split"] == "test"})
    print("test docs:", test_docs)
    for v in doc_info.values():
        if v["is_test"]:
            print("   test:", v["doc"], "->", v["corpus_key"], "hit", v["test_hit"])
    grp_split = Counter()
    seen = set()
    for v in doc_info.values():
        if v["group"] not in seen:
            seen.add(v["group"])
            grp_split[(v["split"], v["group"] in index_split)] += 1
    print("groups by (split, in index.json):", dict(grp_split))
    print("new (SigLA-only) groups:", len(new_groups), "of which val:", len(val_new), sorted(val_new))
    idx_classes = set(idx["classes"])
    in_cls = {l: n for l, n in labels.items() if l in idx_classes}
    print(f"labels: {len(labels)} distinct; {len(in_cls)} are index.json classes, covering "
          f"{sum(in_cls.values())} of {sum(labels.values())} boxes")
    tr = Counter(b[4] for im in images.values() if im["split"] == "train" for b in im["boxes"])
    tr_in = {l: n for l, n in tr.items() if l in idx_classes}
    print(f"train split: {len(tr_in)} index.json classes get extra examples ({sum(tr_in.values())} boxes)")
    print("top 40 labels (all splits):", labels.most_common(40))
    print("top 40 labels (train):", tr.most_common(40))
    print("labels not in index.json classes (all splits):",
          sorted(((l, n) for l, n in labels.items() if l not in idx_classes), key=lambda x: -x[1]))


if __name__ == "__main__":
    main()
