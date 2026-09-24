"""Check that linearb.xyz imagemap coordinates are in the images' native pixel space."""
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

sys.stdout.reconfigure(encoding="utf-8")
C = str(LB_CACHE) + "/"
ROOT = LINEARB_DIR
imagemaps = json.load(open(C + "imagemaps.json", encoding="utf-8"))
ratios = []
missing = []
oob = Counter()
sizes = {}
for img, areas in imagemaps.items():
    if not areas:
        continue
    p = ROOT / img
    if not p.exists():
        missing.append(img)
        continue
    W, H = Image.open(p).size
    sizes[img] = (W, H)
    mx = max(a["coords"]["x"] + a["coords"]["width"] for a in areas)
    my = max(a["coords"]["y"] + a["coords"]["height"] for a in areas)
    ratios.append((mx / W, my / H, img, W, H))
    for a in areas:
        c = a["coords"]
        if c["x"] < 0 or c["y"] < 0 or c["x"] + c["width"] > W + 2 or c["y"] + c["height"] > H + 2:
            oob[img] += 1
        if c["width"] <= 2 or c["height"] <= 2:
            oob["tiny:" + img] += 1
print("missing image files:", missing)
rx = sorted(r[0] for r in ratios)
ry = sorted(r[1] for r in ratios)
print("max-x/width quantiles:", [round(rx[int(q * (len(rx) - 1))], 3) for q in (0, .05, .5, .95, 1)])
print("max-y/height quantiles:", [round(ry[int(q * (len(ry) - 1))], 3) for q in (0, .05, .5, .95, 1)])
print("images with boxes beyond the image:", sum(1 for k in oob if not k.startswith("tiny:")),
      "boxes:", sum(n for k, n in oob.items() if not k.startswith("tiny:")))
print("worst:", sorted((r for r in ratios if r[0] > 1.01 or r[1] > 1.01), reverse=True)[:15])
print("tiny boxes:", {k: n for k, n in oob.items() if k.startswith("tiny:")})
ws = sorted(s[0] for s in sizes.values())
print("image width min/med/max:", ws[0], ws[len(ws) // 2], ws[-1])
json.dump(sizes, open(C + "sizes.json", "w"), indent=0)
