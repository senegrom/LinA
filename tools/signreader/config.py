"""Paths and constants for the Linear A sign reader.

Everything the reader derives (dataset indexes, crops, models, results) lives in WORK, and the downloaded image
catalogue in CATALOGUE. Both default to the gitignored ``data/intake/local/`` tree and can be moved with environment
variables, e.g. to a disk outside cloud sync: LINA_SIGNREADER_WORK=<dir>  LINA_IMAGE_CATALOGUE=<dir>
Nothing under WORK or CATALOGUE may be committed: images, drawings and weights stay local (see README.md).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CORPUS = REPO / "data" / "lineara.xyz" / "inscriptions.json"
LINEARA_CLONE = REPO / "data" / "intake" / "upstream" / "lineara.xyz"
LINEARA_IMAGES = REPO / "data" / "intake" / "upstream" / "lineara_files" / "images"
WORK = Path(os.environ.get("LINA_SIGNREADER_WORK", REPO / "data" / "intake" / "local" / "signreader"))
CATALOGUE = Path(os.environ.get("LINA_IMAGE_CATALOGUE", REPO / "data" / "intake" / "local" / "image_catalogue"))
SIGLA_CSV = CATALOGUE / "sigla" / "sigla_sign_boxes.csv"
LINEARB_DIR = CATALOGUE / "linearb_xyz"
LB_CACHE = WORK / "lb_cache"

# Held-out evaluation documents: never used for training, in any source (all faces of each tablet are held out).
HELDOUT_DOCS = ["HT1", "HT7a", "HT9a", "HT13", "HT28a", "HT85a", "HT88", "HT94a", "HT102", "HT104", "HT114a", "HT117a",
                "HT122a", "HT86a", "ZA4a", "ZA10a", "ZA15a", "KH5", "PH6", "PE1", "PK1", "KOZa1", "SYZa2", "TY3a"]


def stem(doc: str) -> str:
    """Document siglum without a trailing face letter (HT86a -> HT86)."""
    return doc[:-1] if re.fullmatch(r".*\d[a-z]", doc) else doc


def seed_offset() -> int:
    """LINA_SEED_OFFSET, added to the seed of every default trainer (train_detector.py, train_classifier.py,
    train_classifier_v2.py, train_classifier_v3.py, train_boundary.py) to repeat a run with other seeds, e.g. as a noise
    control. Unset, it is 0 and every trainer seeds exactly as before."""
    return int(os.environ.get("LINA_SEED_OFFSET", "0"))


def work(*parts: str) -> Path:
    p = WORK.joinpath(*parts)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p
