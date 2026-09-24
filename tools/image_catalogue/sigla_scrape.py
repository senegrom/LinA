"""SigLA (https://sigla.phis.me, Salgarella & Castellan, CC BY-NC-SA 4.0).

Downloads, for every document listed on browse.html:
  * the static document page (HTML, kept raw for re-parsing),
  * the document drawing  document/<ID>/<ID>.png,
and parses the per-sign bounding boxes (<rect> in the page SVG) together with
the sign readings / sign codes / roles from the occurrence pop-ups.
The ~7k per-occurrence crop PNGs are NOT fetched (they can be cut locally from
the drawing with the boxes); their SigLA URLs are recorded.
No robots.txt on the host (404) - checked 2026-09-24.
"""
import html as htmlmod
import json
import re
import sys
import urllib.parse
from pathlib import Path

from common import get, download, image_size, log, write_tsv, ROOT, WORK, clean, jdump

BASE = "https://sigla.phis.me/"
OUT = ROOT / "sigla"
LICENSE = "CC BY-NC-SA 4.0 <https://creativecommons.org/licenses/by-nc-sa/4.0/>"
CREDIT = ("SigLA: The Signs of Linear A, a palaeographical database, by Ester Salgarella and "
          "Simon Castellan (https://sigla.phis.me/); drawings/dataset CC BY-NC-SA 4.0")

RE_DOC = re.compile(r'href="document/([^"/]+)/"')
RE_RECT = re.compile(r'<a href="[^"]*/index-(\d+)\.html">\s*<rect[^>]*?class="([^"]*)"[^>]*?'
                     r'x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', re.S)
RE_POPUP = re.compile(r'<span[^>]*class="popup[^"]*"[^>]*id="occ-(\d+)">(.*?)'
                      r'alt="Image of the occurrence"', re.S)
RE_PATTERN = re.compile(r"reading-pattern:\(([^,()]+), (true|false)\)")
RE_READING = re.compile(r'<span class="([a-z-]*reading[a-z-]*)">(.*?)</span>', re.S)
RE_ROLE = re.compile(r'<span class="role">(.*?)</span>', re.S)
RE_IMG = re.compile(r'<img src="([^"]+)" alt="Image of the occurrence"')
RE_VIEWBOX = re.compile(r'viewBox="0 0 ([\d.]+) ([\d.]+)"')
RE_IMAGE = re.compile(r'<image x="0" y="0" width="([\d.]+)" height="([\d.]+)" href="([^"]+)"')
RE_KIND = re.compile(r'href="\.\./\.\./kind/([^"/]+)/"')
RE_LOC = re.compile(r'href="\.\./\.\./location/([^"/]+)/"')
RE_PERIOD = re.compile(r'href="\.\./\.\./period/([^"/]+)/"')
RE_CORPUS = re.compile(r'<a href="([^"]+)">Link to corpus</a>')
RE_DIMS = re.compile(r"\(([\d.]+ cm[^)]*)\)")
RE_COUNTS = re.compile(r"(\d+) signs? / (\d+) words?")


GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "ε": "epsilon"}


def safe(s):
    for g, n in GREEK.items():
        s = s.replace(g, "_" + n)
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


def doc_url(doc_id):
    return BASE + "document/" + urllib.parse.quote(doc_id, safe="") + "/"


def parse_doc(doc_id, page):
    d = {"doc_id": doc_id}
    m = RE_VIEWBOX.search(page)
    d["viewbox"] = [float(m.group(1)), float(m.group(2))] if m else None
    m = RE_IMAGE.search(page)
    d["image_href"] = htmlmod.unescape(m.group(3)) if m else None
    d["kind"] = [htmlmod.unescape(x) for x in RE_KIND.findall(page)][:1]
    d["location"] = [htmlmod.unescape(x) for x in RE_LOC.findall(page)][:1]
    d["period"] = [htmlmod.unescape(x) for x in RE_PERIOD.findall(page)][:1]
    m = RE_CORPUS.search(page)
    d["corpus_link"] = htmlmod.unescape(m.group(1)) if m else ""
    meta = page.split('class="document-metadata"', 1)[-1][:1500]
    m = RE_DIMS.search(meta)
    d["dimensions"] = m.group(1) if m else ""
    m = RE_COUNTS.search(meta)
    d["n_signs_stated"], d["n_words_stated"] = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    rects = {}
    for occ, cls, x, y, w, h in RE_RECT.findall(page):
        rects[int(occ)] = {"occ": int(occ), "rect_class": cls, "x": float(x), "y": float(y),
                           "w": float(w), "h": float(h)}
    for occ, body in RE_POPUP.findall(page):
        occ = int(occ)
        r = rects.setdefault(occ, {"occ": occ})
        r["sign_codes"] = [p[0].strip() for p in RE_PATTERN.findall(body)]
        r["readings"] = [(c, clean(htmlmod.unescape(re.sub(r"<[^>]+>", "", t))))
                         for c, t in RE_READING.findall(body)]
        m = RE_ROLE.search(body)
        r["role"] = clean(htmlmod.unescape(m.group(1))) if m else ""
    # crop image per occurrence (SigLA URL only; not downloaded)
    for m in re.finditer(r'id="occ-(\d+)">.*?<img src="([^"]+)" alt="Image of the occurrence"',
                         page, re.S):
        occ = int(m.group(1))
        if occ in rects:
            rel = htmlmod.unescape(m.group(2))
            rects[occ]["crop_url"] = urllib.parse.urljoin(doc_url(doc_id), urllib.parse.quote(rel, safe="/.%"))
    d["occurrences"] = [rects[k] for k in sorted(rects)]
    return d


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "html").mkdir(exist_ok=True)
    (OUT / "drawings").mkdir(exist_ok=True)
    r = get(BASE + "browse.html", timeout=120)
    r.raise_for_status()
    r.encoding = "utf-8"
    (OUT / "html" / "browse.html").write_text(r.text, encoding="utf-8")
    doc_ids = []
    for x in RE_DOC.findall(r.text):
        x = htmlmod.unescape(x)
        if x not in doc_ids:
            doc_ids.append(x)
    log("documents:", len(doc_ids))
    for extra in ("about.html", "paper.html", "help.html"):
        try:
            rr = get(BASE + extra)
            rr.encoding = "utf-8"
            if rr.status_code == 200:
                (OUT / "html" / extra).write_text(rr.text, encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            log("extra fail", extra, e)
    docs = []
    rows = []
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    for i, doc_id in enumerate(doc_ids[:limit], 1):
        hp = OUT / "html" / (safe(doc_id) + ".html")
        if hp.exists() and hp.stat().st_size > 0:
            page = hp.read_text(encoding="utf-8")
        else:
            try:
                rr = get(doc_url(doc_id))
            except Exception as e:  # noqa: BLE001
                log("page fail", doc_id, e)
                continue
            if rr.status_code != 200:
                log("page status", rr.status_code, doc_id)
                continue
            rr.encoding = "utf-8"
            page = rr.text
            hp.write_text(page, encoding="utf-8")
        d = parse_doc(doc_id, page)
        img_href = d.get("image_href")
        local = ""
        nbytes = sha = w = h = ""
        furl = ""
        if img_href:
            furl = urllib.parse.urljoin(doc_url(doc_id), urllib.parse.quote(img_href, safe="/.%"))
            ext = img_href.rsplit(".", 1)[-1].lower()
            dest = OUT / "drawings" / (safe(doc_id) + "." + ext)
            try:
                nbytes, sha = download(furl, dest)
                w, h = image_size(dest)
                local = str(dest).replace("\\", "/")
            except Exception as e:  # noqa: BLE001
                log("img fail", doc_id, e)
        d["drawing_url"] = furl
        d["drawing_local"] = local
        d["drawing_size"] = [w, h]
        docs.append(d)
        nocc = len(d["occurrences"])
        notes = [f"SigLA document drawing (tracing) with {nocc} annotated sign boxes "
                 f"(see sigla/sigla_sign_boxes.csv)",
                 "kind=" + ",".join(d["kind"]), "site=" + ",".join(d["location"]),
                 "period=" + ",".join(d["period"]), "dims=" + d["dimensions"]]
        if d["viewbox"] and w and (abs(float(w) - d["viewbox"][0]) > 1 or abs(float(h) - d["viewbox"][1]) > 1):
            notes.append(f"NOTE svg viewBox {d['viewbox']} != png size {w}x{h}")
        if d["corpus_link"]:
            notes.append("corpus_link=" + d["corpus_link"])
        rows.append({"id": "sigla:" + doc_id, "script": "LA", "siglum": doc_id.replace("`", ""),
                     "kind": "drawing", "source": "sigla", "page_url": doc_url(doc_id),
                     "file_url": furl, "license": LICENSE, "credit": CREDIT, "width": w,
                     "height": h, "bytes": nbytes, "sha256": sha, "local_path": local,
                     "notes": " | ".join(notes)})
        if i % 25 == 0:
            log(f"{i}/{len(doc_ids)} docs")
            jdump(docs, OUT / "sigla_documents.json")
            write_tsv(WORK / "manifest_sigla.tsv", rows)
    jdump(docs, OUT / "sigla_documents.json")
    write_tsv(WORK / "manifest_sigla.tsv", rows)
    log("done docs", len(docs), "occurrences", sum(len(d["occurrences"]) for d in docs))


if __name__ == "__main__":
    main()
