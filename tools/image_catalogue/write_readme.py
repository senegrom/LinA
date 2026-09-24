"""Generate README.md for the catalogue from catalogue.tsv + annotation stats."""
import csv
import json
import re
from collections import Counter
from pathlib import Path
from common import ROOT, WORK, read_tsv

TODAY = "2026-09-24"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def lic_short(s):
    s = s.split(" <")[0]
    if s.startswith("no licence stated"):
        return "no licence stated (UNCERTAIN)"
    if s.startswith("none stated in repository"):
        return "none stated (UNCERTAIN)"
    if s.startswith("Public domain (Evans"):
        return "Public domain (1909 book)"
    return s[:40]


def main():
    cat = read_tsv(ROOT / "catalogue.tsv")
    have = [r for r in cat if r["local_path"]]
    missing = [r for r in cat if not r["local_path"]]
    total_bytes = sum(int(r["bytes"] or 0) for r in have)

    by_src = Counter(r["source"] for r in have)
    by_src_script_kind = Counter((r["source"], r["script"], r["kind"]) for r in have)
    by_src_lic = Counter((r["source"], lic_short(r["license"])) for r in have)
    by_script_kind = Counter((r["script"], r["kind"]) for r in have)

    # annotation stats
    sig_boxes = sig_docs = sig_cats = 0
    sig_roles = Counter()
    p = ROOT / "sigla" / "sigla_sign_boxes.csv"
    if p.exists():
        with open(p, encoding="utf-8") as f:
            rr = list(csv.DictReader(f))
        sig_boxes = len(rr)
        sig_docs = len({x["doc_id"] for x in rr})
        sig_cats = len({x["sign_code"] for x in rr})
        sig_roles = Counter(x["role"] for x in rr)
    ncrops = sum(1 for _ in (ROOT / "sigla" / "crops").rglob("*.png")) if (ROOT / "sigla" / "crops").exists() else 0
    lb_boxes = lb_imgs = 0
    p = ROOT / "linearb_xyz" / "linearb_xyz_sign_boxes.csv"
    if p.exists():
        with open(p, encoding="utf-8") as f:
            rr = list(csv.DictReader(f))
        lb_boxes = len(rr)
        lb_imgs = len({x["image"] for x in rr})

    t = []
    t.append("# Linear A / Linear B research image catalogue\n")
    t.append(f"Built {TODAY} for non-commercial scientific research (sign-recognition model, "
             "LinA project, Germany). Local copies only, kept outside OneDrive and outside every "
             "git repository. Legal basis for local copies: §§ 44b, 60c, 60d UrhG, and § 68 UrhG "
             "for faithful reproductions of public-domain objects. Do not redistribute material "
             "marked non-commercial (NC), 'no licence stated' or 'UNCERTAIN'.\n")
    t.append("**RILA-S1 (Del Freo & Zurbach 2024) was not sought, downloaded or used.** See the "
             "PKZa28 note under *Data quirks*.\n")
    t.append("## Files\n")
    t.append("- `catalogue.tsv`: one row per file (UTF-8, tab-separated; the columns are the ones "
             "you specified). Rows with an empty `local_path` are **listed, not downloaded**; "
             "`notes` gives the reason.")
    t.append("- `commons/<script>/`: Wikimedia Commons files, named `<pageid>_<title>`.")
    t.append("- `sigla/drawings/`: SigLA document drawings (tracings), one PNG per document face. "
             "`sigla/html/`: raw SigLA pages. `sigla/sigla_documents.json`: parsed metadata. "
             "`sigla/sigla_sign_boxes.csv` and `sigla/sigla_coco.json`: sign boxes with labels. "
             "`sigla/crops/<sign>/`: crops cut locally from the drawings. The crops are not "
             "listed in the catalogue.")
    t.append("- `linearb_xyz/`: sparse copy of the LinearBExplorer repository: `images/photos`, "
             "`images/facsimiles`, `imagemaps.js`, `LinearBInscriptions.js` and so on. "
             "`linearb_xyz_sign_boxes.csv` holds the sign boxes extracted from `imagemaps.js`. "
             "`_SOURCE.txt` records the commit.")
    t.append("- `lineara_xyz_meta/`: `imagemaps.js`, `items_image_map.js`, `annotations.js`, "
             "`LinearAInscriptions.js` and `README.md` from github.com/mwenge/lineara.xyz. These "
             "are the sign boxes for the lineara.xyz images you already have. No images were "
             "fetched.")
    t.append("- `ashmolean_evans/`: Knossos Linear B tablet photos from the Ashmolean 'Sir Arthur "
             "Evans' website gallery.")
    t.append("- `internet_archive/`: A. J. Evans, *Scripta Minoa* I (1909), public domain, as a "
             "PDF and as JP2 page images.")
    t.append("- `scripts/`: every script used. `_work/`: logs, raw API dumps, QA contact sheets "
             "and excluded files.\n")
    t.append(f"Downloaded: **{len(have)} files, {total_bytes / 1e9:.2f} GB**. Listed but not "
             f"downloaded: {len(missing)}.\n")

    t.append("## Counts\n")
    t.append("### By source\n")
    t.append(md_table(["source", "files"], sorted(by_src.items(), key=lambda x: -x[1])) + "\n")
    t.append("### By script and kind (all sources)\n")
    t.append(md_table(["script", "kind", "files"],
                      [(s, k, n) for (s, k), n in sorted(by_script_kind.items())]) + "\n")
    t.append("### By source, script and kind\n")
    t.append(md_table(["source", "script", "kind", "files"],
                      [(a, b, c, n) for (a, b, c), n in sorted(by_src_script_kind.items())]) + "\n")
    t.append("### By source and licence\n")
    t.append(md_table(["source", "licence", "files"],
                      [(a, b, n) for (a, b), n in sorted(by_src_lic.items())]) + "\n")

    t.append("## Sign-level annotations (most useful for training a recogniser)\n")
    t.append(md_table(
        ["resource", "script", "images", "boxes", "labels", "licence", "where"],
        [["SigLA (sigla.phis.me)", "LA", f"802 drawings (tracings); {sig_docs} have at least one box", sig_boxes,
          f"explicit: {sig_cats} sign codes, plus reading, certainty and role",
          "CC BY-NC-SA 4.0", "`sigla/sigla_sign_boxes.csv`, `sigla/sigla_coco.json`, "
          f"`sigla/crops/` ({ncrops} crops)"],
         ["lineara.xyz `items_image_map.js`", "LA",
          "3,086 of the 3,481 already-local lineara.xyz images (photos and GORILA-derived "
          "facsimiles)", "16,594",
          "explicit, per box ('ideogram' field; 343 distinct labels)",
          "the JS data carries the author's public-domain disclaimer; the images are © EFA "
          "(GORILA) and others, per their `imageRights`", "`lineara_xyz_meta/`"],
         ["lineara.xyz `imagemaps.js`", "LA", "3,529 image entries", "16,669",
          "none (boxes only)", "as above", "`lineara_xyz_meta/imagemaps.js`"],
         ["linearb.xyz `imagemaps.js`", "LB", f"{lb_imgs} of 3,511 images", lb_boxes,
          "none per box: presumably in reading order against `LinearBInscriptions.js` "
          "(UNVERIFIED)",
          "no licence stated (UNCERTAIN)", "`linearb_xyz/linearb_xyz_sign_boxes.csv`"],
         ]) + "\n")
    t.append(f"SigLA roles: {dict(sig_roles.most_common())}.\n")
    t.append("Wikimedia Commons also has about 60 single-sign or sign-sequence extracts. The sign "
             "label is in the file title or description. Most are redrawings by Commons users, "
             "and `notes` flags them.\n")

    t.append("## Already local (not re-downloaded)\n")
    t.append("- 3,481 lineara.xyz images (photos and GORILA-derived drawings) in "
             "`data/intake/upstream/lineara_files/images/`.")
    t.append("- GORILA PDFs in `data/intake/upstream/lineara_files/papers/`.")
    t.append("- Only the lineara.xyz sign-box and metadata JS files were added, in "
             "`lineara_xyz_meta/`. They key on the same image names as the local images "
             "(`HT1-Inscription`, `HT1-Facsimile`, …).\n")

    t.append("## Tried and not used, or only listed\n")
    notes = [
        ("Wikimedia Commons, originals", "upload.wikimedia.org answered HTTP 429 (Retry-After 600) "
         "and asked clients to 'use thumbnail images in sizes listed on https://w.wiki/GHai'. "
         "Only 8 files had arrived as originals by then. Every other image is the largest "
         "standard thumbnail (3840/1920/1280/960/500/330/250 px) no wider than the original, "
         "obtained through the imageinfo API; `notes` gives the original size. Images under "
         "250 px (single-sign extracts) need the original. One pass at 15 s spacing, run after "
         "the Retry-After window, fetched 11 of 31 and stopped at the next 429. The other 20 "
         "are listed with empty `local_path`."),
        ("British Museum collection online", "www.britishmuseum.org did not resolve from this "
         "machine (DNS failure, 2026-09-24), so nothing was checked or downloaded. Published "
         "policy: images are CC BY-NC-SA 4.0 at up to 750 px on the web. Larger images need "
         "registration, which is a login, so it is excluded."),
        ("Louvre (collections.louvre.fr)", "robots.txt blocks AI crawlers, including anthropic-ai "
         "and ClaudeBot, from every .jpg/.png/.webp. That intent was respected and nothing was "
         "downloaded. The Louvre's Cypro-Minoan objects (AM 2336, AM 2226, AM 2235, the cylinder "
         "seals) are covered by Commons photos."),
        ("Metropolitan Museum (Open Access API, CC0)", "The API was queried for Linear A/B, "
         "Minoan, Mycenaean, Cypro-Minoan, Cretan hieroglyphic and similar terms. No relevant "
         "inscribed objects came back; the hits were unrelated full-text matches."),
        ("Cleveland Museum of Art (CC0 API), Art Institute of Chicago API",
         "Queried; no relevant objects."),
        ("Harvard Art Museums, Europeana", "An API key is required, so they were skipped as "
         "instructed."),
        ("Ashmolean collections online (collections.ashmolean.org)", "robots.txt on "
         "www.ashmolean.org disallows /search/ (Crawl-delay 10), so it was not crawled. The "
         "Picture Library terms were not reviewed. The Ashmolean's Linear B tablets were taken from the Sir Arthur Evans "
         "microsite gallery instead (44 images). That site has no robots.txt, and its terms "
         "page states only '© 2012 University of Oxford'. Licence: UNCERTAIN."),
        ("LiBER (liber.cnr.it, CNR)", "About 6,000 Linear B documents with photographs. The "
         "photos are credited as 'courtesy of' third parties (CoMIK/CNR, PA-I-TO RTI, Palace of "
         "Nestor Excavations and Pylos Tablets Digital Project at the University of Cincinnati, "
         "and others), and the site says 'All rights reserved'. It was listed, not downloaded: "
         "no permission for bulk download is stated, and it would take ≥12k requests. Asking the "
         "LiBER team for research access is the right route."),
        ("Pylos Tablets Digital Project (Cincinnati/Toronto/UT Austin)", "Its RTI and 3D imagery "
         "has not been released openly."),
        ("PA-I-TO project (paitoproject.it, Knossos Linear B RTI and 3D)", "The site offers "
         "viewing only and states 'Reproduction, publication or commercial use of these "
         "2D+3D-datasets is strictly prohibited without prior written permission'. Not used; "
         "the contact for permission is on the site."),
        ("BOTHROS (github.com/jmacdonald263/bothros, HF JMacD263/linear-a-linear-b-bothros, "
         "Zenodo 10.5281/zenodo.20746759)",
         "A YOLO11 sign detector with ConvNeXt classifiers for Linear A and Linear B photographs. "
         "The code is MIT and the weights are CC BY-NC-SA 4.0. **No training data is released.** "
         "It was trained on lineara.xyz and SigLA boxes (LA) and on linearb.xyz boxes plus LiBER "
         "photos (LB), which confirms that the box sources collected here are the usable ones. "
         "Not downloaded (weights only); consider it as a baseline."),
        ("Navarre-AI/linear-a (GitHub)", "A Linear A corpus in JSON: code and data CC BY 4.0, "
         "SigLA-derived parts CC BY-NC-SA 4.0. No images; its sign boxes come from SigLA, which "
         "is already covered here. Not downloaded."),
        ("ryanpavlicek/linearaworkbench (GitHub 467 MB; Zenodo 21180157)", "From its size and "
         "description it probably redistributes the lineara.xyz images, which are already local "
         "(not verified). Not downloaded."),
        ("linearb.xyz `papers/`", "Seven PDFs of copyrighted books (Documents in Mycenaean Greek, "
         "Palace of Nestor I–II, Companion to Linear B, …). They were deliberately left out of "
         "the sparse checkout."),
        ("Hugging Face, figshare and Zenodo APIs, GitHub search; web search only for Kaggle and Roboflow; the OSF search API returned 404", "No openly licensed "
         "image datasets with Linear A/B sign crops or boxes were found. There are text-only "
         "datasets (Zenodo 7404653 'Mycenaean Linear B sequences – series D', CC BY 4.0; HF "
         "Nacryos/ancient-scripts-datasets), which are not image data."),
        ("Srivatsan et al. 2021, 'Neural representation learning for scribal hands of Linear B' "
         "(ICDAR-WS)", "They built a Linear B glyph dataset annotated by scribe and sign, but a "
         "quick search found no public download."),
        ("Internet Archive, second Scripta Minoa scan (scriptaminoawrit02evanuoft)",
         "Two attempts returned HTTP 500. Not downloaded; volume 01 is complete."),
        ("Flickr", "The API needs a key and the terms forbid scraping. Not used. Many CC-licensed "
         "Flickr photos of these tablets are already mirrored on Commons (e.g. Gary Todd, CC0)."),
    ]
    for a, b in notes:
        t.append(f"- **{a}**: {b}")
    t.append("")

    t.append("## Data quirks\n")
    quirks = [
        "**Commons `kind`**: set from EXIF camera tags, title keywords and a visual check of "
        "contact sheets (`_work/cs_*.jpg`). Five Commons files that turned out not to be "
        "inscriptions (a syllabary chart, a numeral-glyph rendering, two museum text panels, a "
        "modern gravestone) were moved to `_work/excluded_commons/` (see "
        "`_work/excluded_commons.tsv`). One single-sign extract (Cretan hieroglyph 057) stays "
        "`unknown`: it may be a photo of an impression or a shaded drawing.",
        "**Exact duplicates**: 33 groups of byte-identical files inside linearb.xyz (the same "
        "image under two names) are flagged 'EXACT DUPLICATE (sha256)' in `notes`. The Phaistos "
        "disc photos on Commons are many different photos of one object (near-duplicates).",
        "**Commons `siglum`**: parsed automatically from titles and descriptions (for example "
        "`PY Ta 641`, `KN Fp 13`, `HT 86a`). Parsed values are flagged in `notes`. Many museum "
        "photos show several tablets and have no siglum.",
        "**Commons scripts**: `other` covers the Phaistos disc (about 80 photos of one object, so "
        "heavy near-duplication), the Arkalochori axe (script disputed), copper ingots with "
        "incised marks, and multi-script photos (`notes` gives the category scripts). Copies and "
        "replicas are flagged 'COPY/replica' in `notes`.",
        "**Commons images credited to SigLA** (HT 86a, PH Wa 32, PS Za 2): the uploader chose CC "
        "BY-SA 4.0 or CC BY 4.0, but SigLA itself licenses its drawings CC BY-NC-SA 4.0. Treat "
        "them as BY-NC-SA.",
        "**SigLA drawings are PNGs with a transparent background**: composite them on white "
        "before training. Box coordinates are in drawing pixel space (the SVG viewBox equals the "
        "PNG size, checked per document). A document face such as `HT 13` or `ARKH 1a` is one "
        "image. `sign_code` is the SigLA reading pattern (e.g. `AB77`), `reading` is the "
        "displayed value, and `reading_certainty` is the SigLA CSS class ('sure-reading' and "
        "so on).",
        "**SigLA crops**: `sigla/crops/` is cut locally from the drawings with the boxes. "
        "SigLA's own per-occurrence crop PNGs (`sigla_crop_url`) were *not* fetched, to save "
        "about 9k requests.",
        "**lineara.xyz boxes**: `items_image_map.js` carries labels. `imagemaps.js` carries "
        "boxes only. Image keys match the local file names without the extension.",
        "**linearb.xyz boxes** carry no labels. Their order presumably follows the transcription "
        "in `LinearBInscriptions.js` (field `transliteratedWords`), but that is unverified. "
        "`-Corpus` facsimiles look like scans from printed corpus volumes. The `photos/` are "
        "mostly half-tone scans of printed photographic plates (plate numbers are visible), not "
        "born-digital museum photos. File names such as `Kn1002` map to full sigla through the "
        "`label` field (e.g. 'KN Xd <304>'), which fills the `siglum` column. A visual check "
        "showed the boxes sitting on the signs, but the box order is not strictly left to "
        "right.",
        "**SigLA numerals** (unit and ten strokes) are generally *not* boxed. Word dividers are "
        "not boxed either. SigLA occurrences without a sign code are labelled `UNIDENTIFIED` "
        "(SigLA shows '[?]') or `ERASURE`.",
        "**Ashmolean gallery images** are small (640×427 px).",
        "**PKZa28**: in the lineara.xyz data (and your local lineara images) this entry carries "
        "`imageRights` '© J Zurbach and M Del Freo'. Its provenance was deliberately not "
        "investigated. If the project rule on RILA-S1 could apply, exclude PKZa28 (it has 2 "
        "entries in lineara `imagemaps.js`).",
        "**Ashmolean gallery**: the captions give only inventory numbers (AN1910.211 …, "
        "AN1938.704 …, AE2031), so KN sigla were left blank rather than guessed.",
        "**Scripta Minoa**: whole-book scans, not split into inscriptions. The plates mix CH, LA "
        "and LB drawings and photos, so the script is recorded as `other`.",
    ]
    for q in quirks:
        t.append(f"- {q}")
    t.append("")
    t.append("## Attribution reminders\n")
    t.append("- SigLA: Ester Salgarella & Simon Castellan, *SigLA – The Signs of Linear A: a "
             "palaeographical database*, https://sigla.phis.me/ (CC BY-NC-SA 4.0).")
    t.append("- Wikimedia Commons: per-file author and licence are in `credit` and `license`, "
             "and the file page is `page_url`.")
    t.append("- lineara.xyz / linearb.xyz: Linear A Explorer / LinearBExplorer by GitHub user "
             "mwenge. The underlying images come from GORILA (© EFA) and other published corpora "
             "(see `imageRights` in the inscription JS files).")
    (ROOT / "README.md").write_text("\n".join(t) + "\n", encoding="utf-8")
    print("README written", len("\n".join(t)))


if __name__ == "__main__":
    main()
