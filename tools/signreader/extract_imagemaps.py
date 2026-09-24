"""Step 1: extract the sign-level image maps from the local lineara.xyz clone.

lineara.xyz ships `items_image_map.js`: for most inscription photographs and facsimiles, one box per sign with the
sign's label (author's dedication: "The author disclaims copyright to this source code"). Output:
<WORK>/items_image_map.json. The images themselves are expected in data/intake/upstream/lineara_files/images/
(extracted from the same clone; see README.md).
"""
import json
import subprocess
import sys

from config import LINEARA_CLONE, work


def main():
    src = subprocess.run(["git", "-C", str(LINEARA_CLONE), "show", "HEAD:items_image_map.js"], capture_output=True,
                         check=True).stdout.decode("utf-8")
    body = src[src.index("{", src.index("const coordinates")):]
    body = body[: body.rindex("}") + 1]
    data = json.loads(body)
    out = work("items_image_map.json")
    out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    n = sum(len(v) for v in data.values())
    print(f"{len(data)} images, {n} map entries -> {out}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
