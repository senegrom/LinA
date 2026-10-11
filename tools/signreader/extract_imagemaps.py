"""Step 1: extract the sign-level image maps from the local lineara.xyz clone.

lineara.xyz ships `items_image_map.js`: for most inscription photographs and facsimiles, one box per sign with the
sign's label (author's dedication: "The author disclaims copyright to this source code"). Output:
<WORK>/items_image_map.json. The images themselves are expected in data/intake/upstream/lineara_files/images/
(extracted from the same clone; see README.md).

The current <WORK>/items_image_map.json was extracted from the clone at lineara.xyz 43fe7cf (2026-08-03). build_pr14.py
reads the maps of other revisions with the same parser (`parse_map`, `map_source`).
"""
import json
import subprocess
import sys

from config import LINEARA_CLONE, work


def map_source(clone=LINEARA_CLONE, rev: str = "HEAD") -> bytes:
    """items_image_map.js as stored at REV in the git clone CLONE."""
    return subprocess.run(["git", "-C", str(clone), "show", f"{rev}:items_image_map.js"], capture_output=True,
                          check=True).stdout


def parse_map(src: str) -> dict:
    """The `coordinates` object of items_image_map.js: {image name: [{word, ideogram, coords}, ...]}."""
    body = src[src.index("{", src.index("const coordinates")):]
    body = body[: body.rindex("}") + 1]
    return json.loads(body)


def main():
    data = parse_map(map_source().decode("utf-8"))
    out = work("items_image_map.json")
    out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    n = sum(len(v) for v in data.values())
    print(f"{len(data)} images, {n} map entries -> {out}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
