"""PR #14 comparison of the default reader, step 1 (data; nothing is trained here): one arm's work directory.

Why. compare_default_pr14.py registers a test of whether the whole default reader, retrained on lineara.xyz PR #14's
corrected image maps, becomes the default. The default scripts (train_detector.py, train_classifier.py,
train_classifier_v2.py, train_classifier_v3.py, select_classifiers.py, build_boundaries.py, train_boundary.py,
boundary_combo.py, reader.py, rescore.py) read everything from one work directory (config.WORK, which
LINA_SIGNREADER_WORK sets). This script prepares that directory for one arm, from the data build_pr14.py built for the
k-fold comparison and from the main work directory, before any arm is trained.

Arms (each in its own work directory, <ARMS>/<arm>; compare_default_pr14.py's --root names ARMS):
  a   lineara.xyz upstream master 9c81beb: <MAIN>/pr14/data/index_a.json and <MAIN>/pr14/items_image_map_a.json;
  b   PR #14's final state: index_b.json and items_image_map_b.json. index_b.json points at the 10 replaced pictures
      that carry boxes, which stay in <MAIN>/pr14/images_b;
  a2  arm a's data again. It is trained with LINA_SEED_OFFSET=100, as the noise control.
Shared by every arm: the SigLA and Linear B indexes of the main work directory, and build_pr14.py's splits (arm b keeps
arm a's split of every tablet; the 24 held-out documents are test in both).

Written into DEST:
  data/index.json          byte copy of the arm's pr14 index (build_dataset.py's format)
  items_image_map.json     byte copy of the arm's parsed map. It has the format of extract_imagemaps.py's output, which
                           build_boundaries.py reads: image name -> [{word, ideogram, coords}, ...]
  data/index_sigla.json, data/index_lb.json   byte copies of the main work directory's
  models/, results/, cache/                   empty, for the trainers
  image_hashes.tsv         the SHA-256 of every picture the three indexes reference
  manifest.json            the arm, its seed offset, every input with its SHA-256, the checks
The pictures are not copied. The indexes hold absolute paths: the lineara.xyz pictures in the repository's intake tree,
arm b's replacements in <MAIN>/pr14/images_b, the SigLA tracings in <MAIN>/data/sigla_img and the Linear B pictures in
the catalogue. Each must exist, and their hashes are pinned. Nothing else is needed by the default scripts: lb_cache/
and la_code_labels.json are read only by the dataset builders and the BOTHROS benchmark.

Pins (PINNED; a mismatch is refused unless --unpinned is given):
- the two pr14 indexes, whose hashes <MAIN>/pr14/manifest.json also records (it must agree);
- the two parsed maps, as build_pr14.py wrote them (2026-10-11);
- the SigLA and Linear B indexes, and arm b's replaced pictures, as in build_pr14.PINNED;
- for each index, a digest of every picture it references (`image_digest`);
- the baseline corpus (config.CORPUS, data/lineara.xyz/inscriptions.json, stored byte-exact by .gitattributes): it
  scores every arm and trains each arm's sequence model.
Checks: every image of the index is in the map with the same boxes, so build_boundaries.py pairs the right boxes; the
index's held-out documents are config.HELDOUT_DOCS, and all their images are test; DEST lies outside the main work
directory. An existing DEST is left as it is when its files equal the inputs, and refused otherwise. The main work
directory and its pr14 build are only read.

`code_state` records the repository's state for compare_default_pr14.py and eval_rulings_pr14.py: HEAD, the tree of
tools/signreader at HEAD, its uncommitted changes, and the blob of each decisive file (DECISIVE) as it is on disk.

Usage: build_default_pr14.py ARM DEST [--main DIR] [--check] [--unpinned]
  --main   the main work directory (default: config.WORK)
  --check  verify an existing arm directory against the inputs and its manifest, and write nothing (the driver runs
           this before an arm's training steps, in the arm's environment); it also refuses an environment whose
           LINA_SEED_OFFSET (config.seed_offset) is not the arm's
"""
import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import build_pr14
from build_dataset import norm_label
from config import CORPUS, HELDOUT_DOCS, REPO, WORK, seed_offset, stem

ARMS = {"a": "a", "b": "b", "a2": "a"}            # arm -> the pr14 data it trains on
SEED_OFFSETS = {"a": 0, "b": 0, "a2": 100}         # LINA_SEED_OFFSET of each arm's training runs
# index_sha256: build_pr14.py's manifest; map_sha256: the maps it wrote, which are byte for byte the parse of the pinned
# items_image_map.js sources (build_pr14.PINNED a_map_sha256 / b_map_sha256); image_digest: `digest` of each index's
# pictures as they were on 2026-10-12; baseline_corpus_sha256: config.CORPUS, unchanged since 80353c7 (2026-04-12).
PINNED = {
    "index_sha256": {"a": "f9a16375dadeda0c412a6c68903dfc6f1b11357105e6a8b19dd31f2ec72c635d",
                     "b": "bacf4e6135c16593059e1b893b0d985500bf2afc0f2d3a975fe610018c2ac93d"},
    "map_sha256": {"a": "7ec1718f265e82d53800f379670e2e8304bdb2bfb9b0eac825f4d4b543f6112b",
                   "b": "1b784952a14abf54bdbd52933007b1775576af1c6ca5be75d635c5fa4144ff82"},
    "sigla_index_sha256": build_pr14.PINNED["sigla_index_sha256"],
    "lb_index_sha256": build_pr14.PINNED["lb_index_sha256"],
    "b_pictures_sha256": build_pr14.PINNED["b_pictures_sha256"],
    "image_digest": {"index_a": "068979c614203daefa170e5b28b1f34b84ce48777764e913d0b7db193ec7cd8d",
                     "index_b": "726936fc7e2761150dce0a888892317476a645ce2cbd2124af11b632fe365ab4",
                     "index_sigla": "66b4588f608fd828891e5b83600b57b9c12b593f5d8d8aeb0af74200d24b614e",
                     "index_lb": "ddeba71b2d036da180beabff8bc60ddf2778e7094cbd503d3d5a7f59ee6abab0"},
    "baseline_corpus_sha256": "630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4",
}
# The code that turns the arms' stored outputs into the verdict (compare_default_pr14.py and what it imports);
# compare_default_pr14.py checks that these files are those of the tree the driver recorded at its first start. The
# training and reading code is covered by the driver, which checks the whole of tools/signreader before every step.
DECISIVE = ("compare_default_pr14.py", "build_default_pr14.py", "eval_rulings_pr14.py", "build_pr14.py",
            "build_dataset.py", "extract_imagemaps.py", "scoring.py", "layout.py", "seqlm.py", "rescore.py",
            "config.py")


# ----------------------------------------------------------------------------- pure helpers (tested without torch)

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(*args: str) -> str | None:
    """The output of a git command in the repository, or None if git fails."""
    try:
        r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.rstrip() if r.returncode == 0 else None


def code_state(files=DECISIVE) -> dict:
    """HEAD, the tree of tools/signreader at HEAD, the uncommitted changes under tools/signreader (git status
    --porcelain; None if git fails) and each decisive file's blob as it is on disk (git hash-object)."""
    status = git("status", "--porcelain", "--", "tools/signreader")
    return {"head": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD:tools/signreader"),
            "uncommitted": None if status is None else status.splitlines(),
            "blobs": {f: git("hash-object", f"tools/signreader/{f}") for f in files}}


def input_paths(arm: str, main: Path) -> dict:
    d = ARMS[arm]
    pr14 = main / "pr14"
    return {"index": pr14 / "data" / f"index_{d}.json", "map": pr14 / f"items_image_map_{d}.json",
            "index_sigla": main / "data" / "index_sigla.json", "index_lb": main / "data" / "index_lb.json",
            "pr14_manifest": pr14 / "manifest.json"}


def picture_hashes(images: dict) -> tuple:
    """{path: sha256} of the pictures an index's images reference, and the paths that do not exist."""
    hashes, missing = {}, []
    for path in sorted({im["path"] for im in images.values()}):
        p = Path(path)
        if p.is_file():
            hashes[path] = sha256(p.read_bytes())
        else:
            missing.append(path)
    return hashes, missing


def digest(hashes: dict) -> str:
    """One SHA-256 over the sorted 'path<TAB>sha256' lines of a picture set."""
    return sha256("".join(f"{p}\t{h}\n" for p, h in sorted(hashes.items())).encode("utf-8"))


def map_mismatches(images: dict, raw: dict) -> list:
    """Index images whose boxes are not the map's (build_dataset.build_index's rule: entries with coordinates and a
    label other than '*900', clipped to the picture, at least 3 px each way)."""
    bad = []
    for name, im in sorted(images.items()):
        boxes = []
        for it in raw.get(name, []):
            c = it.get("coords")
            if not c or it.get("ideogram") in (None, "*900"):
                continue
            x0, y0 = max(0, c["x"]), max(0, c["y"])
            x1, y1 = min(im["width"], c["x"] + c["width"]), min(im["height"], c["y"] + c["height"])
            if x1 - x0 >= 3 and y1 - y0 >= 3:
                boxes.append([x0, y0, x1, y1, norm_label(it["ideogram"])])
        if boxes != [b[:5] for b in im["boxes"]]:
            bad.append(name)
    return bad


def heldout_problems(index: dict) -> list:
    """The index must hold out config.HELDOUT_DOCS, every face of them in the test split, and nothing else."""
    out = []
    if index.get("blind_test_docs") != HELDOUT_DOCS:
        out.append("blind_test_docs differ from config.HELDOUT_DOCS")
    held = {stem(d) for d in HELDOUT_DOCS}
    wrong = sorted(n for n, im in index["images"].items() if (stem(im["doc"]) in held) != (im["split"] == "test"))
    if wrong:
        out.append(f"{len(wrong)} images whose split does not follow the held-out documents, e.g. {wrong[:3]}")
    return out


def current_pins(main: Path) -> dict:
    """PINNED's values for the inputs under MAIN as they are now (to register PINNED, and for tests on synthetic
    inputs)."""
    out = {"index_sha256": {}, "map_sha256": {}, "image_digest": {}}
    for d in ("a", "b"):
        p = input_paths(d, main)
        out["index_sha256"][d] = sha256(p["index"].read_bytes())
        out["map_sha256"][d] = sha256(p["map"].read_bytes())
        images = json.loads(p["index"].read_text(encoding="utf-8"))["images"]
        out["image_digest"][f"index_{d}"] = digest(picture_hashes(images)[0])
    p = input_paths("a", main)
    for name, key in (("index_sigla", "sigla_index_sha256"), ("index_lb", "lb_index_sha256")):
        out[key] = sha256(p[name].read_bytes())
        out["image_digest"][name] = digest(picture_hashes(json.loads(p[name].read_text(encoding="utf-8"))["images"])[0])
    out["b_pictures_sha256"] = {f.name: sha256(f.read_bytes()) for f in sorted((main / "pr14" / "images_b").glob("*"))
                                if f.is_file()}
    out["baseline_corpus_sha256"] = sha256(CORPUS.read_bytes())
    return out


def inside(path: Path, root: Path) -> bool:
    path, root = path.resolve(), root.resolve()
    return path == root or root in path.parents


# ----------------------------------------------------------------------------- preparation

def prepare(arm: str, dest: Path, main: Path = WORK, pinned: dict = PINNED, unpinned: bool = False,
            check_only: bool = False) -> dict:
    """Build (or with check_only, verify) one arm's work directory; returns its manifest. Raises SystemExit on a
    failed check."""
    if arm not in ARMS:
        raise SystemExit(f"unknown arm {arm!r} (one of {sorted(ARMS)})")
    dest, main = Path(dest), Path(main)
    if inside(dest, main) or inside(main, dest):
        raise SystemExit(f"DEST {dest} must lie outside the main work directory {main} (which is only read)")
    data_arm = ARMS[arm]
    problems = []

    def check(ok: bool, what: str) -> None:
        if not ok:
            problems.append(what)
            if not unpinned:
                raise SystemExit(f"input check failed: {what} (use --unpinned to build anyway)")

    def fatal(ok: bool, what: str) -> None:
        if not ok:
            raise SystemExit(f"check failed: {what}")

    paths = input_paths(arm, main)
    for name, p in paths.items():
        fatal(p.is_file(), f"missing input {p}")
    blobs = {name: paths[name].read_bytes() for name in ("index", "map", "index_sigla", "index_lb")}
    hashes = {name: sha256(b) for name, b in blobs.items()}
    pr14_manifest = json.loads(paths["pr14_manifest"].read_text(encoding="utf-8"))

    # pins: the pr14 build's own record, then the inputs
    check(pr14_manifest.get("index_sha256") == pinned["index_sha256"],
          "pr14/manifest.json records other index hashes than PINNED")
    check(pr14_manifest.get("pinned", {}).get("sigla_index_sha256") == pinned["sigla_index_sha256"]
          and pr14_manifest.get("pinned", {}).get("lb_index_sha256") == pinned["lb_index_sha256"],
          "pr14/manifest.json pins other SigLA / Linear B indexes than PINNED")
    check(hashes["index"] == pinned["index_sha256"][data_arm], f"index_{data_arm}.json differs from the pinned hash")
    check(hashes["map"] == pinned["map_sha256"][data_arm],
          f"items_image_map_{data_arm}.json differs from the pinned hash")
    check(hashes["index_sigla"] == pinned["sigla_index_sha256"], "index_sigla.json differs from the pinned hash")
    check(hashes["index_lb"] == pinned["lb_index_sha256"], "index_lb.json differs from the pinned hash")
    check(sha256(CORPUS.read_bytes()) == pinned["baseline_corpus_sha256"],
          f"the baseline corpus {CORPUS.name} differs from the pinned hash")
    if check_only:
        fatal(seed_offset() == SEED_OFFSETS[arm],
              f"LINA_SEED_OFFSET is {seed_offset()} here, but arm {arm} trains with {SEED_OFFSETS[arm]}")

    # pictures: every one must exist; each index's set is pinned by its digest; arm b's replacements one by one
    indexes = {name: json.loads(blobs[name]) for name in ("index", "index_sigla", "index_lb")}
    raw = json.loads(blobs["map"])
    pictures, image_rows, own_pictures = {}, [], {}
    for name, idx in indexes.items():
        hs, missing = picture_hashes(idx["images"])
        fatal(not missing, f"{len(missing)} pictures that {name} references do not exist, e.g. {missing[:3]}")
        key = "index_" + data_arm if name == "index" else name
        pictures[name] = {"n": len(hs), "digest": digest(hs)}
        check(pictures[name]["digest"] == pinned["image_digest"][key],
              f"the pictures of {key} differ from the pinned set")
        image_rows += [f"{name}\t{p}\t{h}" for p, h in sorted(hs.items())]
        if name == "index":
            own_pictures = hs
    replaced = {Path(p).name: h for p, h in own_pictures.items() if Path(p).parent.name == "images_b"}
    if data_arm == "b":
        check(bool(replaced) and all(pinned["b_pictures_sha256"].get(n) == h for n, h in replaced.items()),
              "arm b's replaced pictures differ from the pinned ones")
    else:
        fatal(not replaced, "arm a's index references replaced pictures")

    # consistency of the arm's data
    bad = map_mismatches(indexes["index"]["images"], raw)
    fatal(not bad, f"{len(bad)} index images whose boxes are not the map's, e.g. {bad[:3]}")
    held = heldout_problems(indexes["index"])
    fatal(not held, "; ".join(held))

    images = indexes["index"]["images"]
    reader_eval = [f"{d}-{s}" for d in HELDOUT_DOCS for s in ("Inscription", "Facsimile") if f"{d}-{s}" in images]
    tsv = ("index\tpath\tsha256\n" + "\n".join(image_rows) + "\n").encode("utf-8")
    out_bytes = {"data/index.json": blobs["index"], "items_image_map.json": blobs["map"],
                 "data/index_sigla.json": blobs["index_sigla"], "data/index_lb.json": blobs["index_lb"],
                 "image_hashes.tsv": tsv}
    manifest = {
        "arm": arm, "data_arm": data_arm, "seed_offset": SEED_OFFSETS[arm],
        "rule": "compare_default_pr14.py; the driver sets LINA_SEED_OFFSET to seed_offset for every training step",
        "main": main.resolve().as_posix(), "pinned": pinned, "unpinned": unpinned, "problems": problems,
        "inputs": {name: {"path": p.resolve().as_posix(), "sha256": hashes.get(name) or sha256(p.read_bytes())}
                   for name, p in paths.items()},
        "outputs": {name: sha256(b) for name, b in out_bytes.items()},
        "pictures": {**pictures, "replaced_pictures_used": dict(sorted(replaced.items()))},
        "counts": {"images": dict(sorted(Counter(im["split"] for im in images.values()).items())),
                   "boxes": sum(len(im["boxes"]) for im in images.values()),
                   "classes": len(indexes["index"]["classes"]), "images_reader_eval_reads": len(reader_eval)},
        "checks": {"map_matches_index": True, "heldout_documents": True, "pictures_exist": True},
        "not_copied": {"lb_cache/": "read only by the Linear B dataset builders (lb_parse, lb_sizes, build_lb)",
                       "la_code_labels.json": "read only by the SigLA / Linear B builders and benchmark_bothros.py"},
    }
    man_bytes = (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode("utf-8")

    # DEST: compare with what is there; write only what is missing (never in --check)
    differing, missing_out = [], []
    for rel, b in list(out_bytes.items()) + [("manifest.json", man_bytes)]:
        f = dest / rel
        if not f.exists():
            missing_out.append(rel)
        elif f.read_bytes() != b:
            differing.append(rel)
    old = dest / "manifest.json"
    if old.exists():
        try:
            old_arm = json.loads(old.read_text(encoding="utf-8")).get("arm")
        except ValueError:
            old_arm = None
        fatal(old_arm == arm, f"{dest} was prepared for arm {old_arm!r}, not {arm!r}")
    if check_only:
        fatal(not missing_out and not differing,
              f"{dest} does not match its inputs: missing {missing_out}, differing {differing}")
        return manifest
    data_diff = [rel for rel in differing if rel != "manifest.json"]
    fatal(not data_diff, f"{dest} already holds other data ({data_diff}); refusing to overwrite it")
    for rel in ("models", "results", "cache", "data"):
        (dest / rel).mkdir(parents=True, exist_ok=True)
    for rel, b in out_bytes.items():
        if rel in missing_out:
            (dest / rel).write_bytes(b)
    if "manifest.json" in missing_out or "manifest.json" in differing:
        (dest / "manifest.json").write_bytes(man_bytes)
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm", choices=sorted(ARMS))
    ap.add_argument("dest", type=Path)
    ap.add_argument("--main", type=Path, default=WORK, help="the main work directory (only read)")
    ap.add_argument("--check", action="store_true", help="verify an existing arm directory; write nothing")
    ap.add_argument("--unpinned", action="store_true", help="build even if an input differs from PINNED")
    a = ap.parse_args()
    man = prepare(a.arm, a.dest, a.main, unpinned=a.unpinned, check_only=a.check)
    print(f"arm {man['arm']} (data {man['data_arm']}, seed offset {man['seed_offset']}) -> {a.dest}: "
          f"{'verified' if a.check else 'ready'}")
    print(f"  images {man['counts']['images']}, boxes {man['counts']['boxes']}, classes {man['counts']['classes']}; "
          f"reader.py eval reads {man['counts']['images_reader_eval_reads']} held-out images")
    for name, p in man["pictures"].items():
        if name != "replaced_pictures_used":
            print(f"  pictures of {name}: {p['n']}, digest {p['digest'][:16]}")
    print(f"  replaced pictures used: {sorted(man['pictures']['replaced_pictures_used'])}")
    if man["problems"]:
        print("PROBLEMS:", man["problems"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
