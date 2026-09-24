"""Internet Archive: A. J. Evans, Scripta Minoa I (Oxford 1909) - public domain
(author d. 1941; IA marks scriptaminoawrit01evanuoft NOT_IN_COPYRIGHT).
Downloads the text PDF and the page-image JP2 zip of the two University of Toronto scans."""
from common import download, log, write_tsv, ROOT, WORK

OUT = ROOT / "internet_archive"
ITEMS = ["scriptaminoawrit01evanuoft", "scriptaminoawrit02evanuoft"]


def main():
    rows = []
    for ident in ITEMS:
        for fname, what in ((f"{ident}.pdf", "text PDF"), (f"{ident}_jp2.zip", "page images (JPEG 2000, zip)")):
            url = f"https://archive.org/download/{ident}/{fname}"
            dest = OUT / ident / fname
            try:
                n, sha = download(url, dest, interval=2.0)
            except Exception as e:  # noqa: BLE001
                log("fail", url, e)
                continue
            rows.append({
                "id": f"ia:{ident}/{fname}", "script": "other", "siglum": "",
                "kind": "photo+drawing", "source": "internet_archive",
                "page_url": f"https://archive.org/details/{ident}", "file_url": url,
                "license": "Public domain (Evans d. 1941; published 1909); IA status NOT_IN_COPYRIGHT for 01evanuoft",
                "credit": "A. J. Evans, Scripta Minoa: the written documents of Minoan Crete, vol. I (Oxford 1909); scan: University of Toronto / Internet Archive",
                "width": "", "height": "", "bytes": n, "sha256": sha,
                "local_path": str(dest).replace("\\", "/"),
                "notes": f"book scan ({what}); plates/figures of Cretan hieroglyphic, Linear A and Knossos Linear B "
                         f"inscriptions (drawings and photos); not split into per-inscription images; mixed scripts",
            })
            log("ok", fname, n)
    write_tsv(WORK / "manifest_ia.tsv", rows)


if __name__ == "__main__":
    main()
