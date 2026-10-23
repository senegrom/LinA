"""Create a work directory for the BOTHROS benchmark (benchmark_bothros.py): a copy of the three dataset indexes in
which every image of BOTHROS's held-out Linear A oracle tablets is moved from 'train'/'val' to a split 'bench', so
the classifiers retrained there have not seen those tablets either. Images are referenced, not copied, and moved by
document: three benchmark photographs that lineara.xyz also files under other tablets stay in training under those
numbers (benchmark_bothros.IN_TRAINING).

Usage: BOTHROS_DIR=<clone> python make_bench_work.py DEST [--labels FILE]
       then with LINA_SIGNREADER_WORK=DEST: train_classifier.py 30; train_classifier_v2.py 18 12; benchmark_bothros.py
--labels: the sign table benchmark_bothros.py maps BOTHROS's codes with (la_code_labels.py's output), copied to DEST;
default <WORK>/la_code_labels.json. The default reader's work directory has none: pass the main work directory's.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

from config import WORK

BOTHROS_DIR = Path(os.environ.get("BOTHROS_DIR", "bothros"))


def stem(doc: str) -> str:
    """Document id without its face letter (HT7a -> HT7), as in the held-out bookkeeping."""
    return doc[:-1] if re.fullmatch(r".*\d[a-z]", doc) else doc


def main():
    dst = Path(sys.argv[1])
    (dst / "data").mkdir(parents=True, exist_ok=True)
    oracle = json.loads((BOTHROS_DIR / "eval" / "heldout" / "la_oracle.json").read_text(encoding="utf-8"))
    bench = {stem(v["inscription"]) for k, v in oracle.items() if not k.startswith("_")}
    for name in ("index.json", "index_sigla.json", "index_lb.json"):
        d = json.loads((WORK / "data" / name).read_text(encoding="utf-8"))
        resolve = {k: v["corpus_key"] for k, v in d.get("doc_corpus_key", {}).items() if v.get("corpus_key")}
        moved = 0
        for im in d["images"].values():
            doc = im.get("doc", "")
            keys = {stem(doc), stem(re.sub(r"[^A-Za-z0-9]+$", "", doc))}
            if doc in resolve:
                keys.add(stem(resolve[doc]))
            if keys & bench and im["split"] in ("train", "val"):
                im["split"] = "bench"
                moved += 1
        d["bench_docs"] = sorted(bench)
        (dst / "data" / name).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        print(f"{name}: {moved} images moved to 'bench'")
    labels = Path(sys.argv[sys.argv.index("--labels") + 1]) if "--labels" in sys.argv else WORK / "la_code_labels.json"
    shutil.copy2(labels, dst / "la_code_labels.json")
    (dst / "bothros_heldout.json").write_text(json.dumps(sorted(bench)), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
