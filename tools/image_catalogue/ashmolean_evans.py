"""Ashmolean 'Sir Arthur Evans' microsite: Gallery of Linear B tablets (Knossos).
https://sirarthurevans.ashmus.ox.ac.uk/collection/linearb/images.html
robots.txt: none served (HTTP 403 from S3 = unavailable -> no restriction, RFC 9309).
Terms-of-use page states only '(c) 2012 University of Oxford, Ashmolean Museum';
no licence, no prohibition of downloading. ~44 images, fetched at 2 s spacing."""
import re
import urllib.parse
from common import get, download, image_size, log, write_tsv, ROOT, WORK

BASE = "https://sirarthurevans.ashmus.ox.ac.uk/collection/linearb/images.html"
OUT = ROOT / "ashmolean_evans"


def main():
    r = get(BASE, interval=2.0)
    r.raise_for_status()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "images.html").write_text(r.text, encoding="utf-8")
    hi = []
    for m in re.finditer(r'src="([^"]*images/high/([^"/]+\.jpg))"', r.text):
        if m.group(1) not in [h[0] for h in hi]:
            hi.append((m.group(1), m.group(2)))
    log("images", len(hi))
    rows = []
    for rel, name in hi:
        url = urllib.parse.urljoin(BASE, rel)
        dest = OUT / name
        try:
            n, sha = download(url, dest, interval=2.0)
        except Exception as e:  # noqa: BLE001
            log("fail", url, e)
            continue
        w, h = image_size(dest)
        inv = name.rsplit(".", 1)[0]
        m = re.match(r"(An|Ae)(\d{4})_(\d+)_([or])", inv, re.I)
        invno = f"{m.group(1).upper()}{m.group(2)}.{m.group(3)}" if m else inv
        face = {"o": "obverse", "r": "reverse"}.get(m.group(4).lower(), "") if m else ""
        rows.append({
            "id": "ashm:" + inv, "script": "LB" if not name.startswith("Ae") else "LB",
            "siglum": "", "kind": "photo", "source": "ashmolean_evans_site",
            "page_url": BASE, "file_url": url,
            "license": "no licence stated; (c) 2012 University of Oxford, Ashmolean Museum - "
                       "local research copy only (UrhG 60c/60d; 68 for faithful reproductions); UNCERTAIN",
            "credit": "Ashmolean Museum, University of Oxford (Sir Arthur Evans website, Linear B gallery)",
            "width": w, "height": h, "bytes": n, "sha256": sha,
            "local_path": str(dest).replace("\\", "/"),
            "notes": f"Knossos Linear B tablet, Ashmolean inv. {invno} {face}; KN siglum not given "
                     f"on the page (not guessed); image likely an RTI/flat snapshot",
        })
    write_tsv(WORK / "manifest_ashmolean.tsv", rows)
    log("done", len(rows))


if __name__ == "__main__":
    main()
