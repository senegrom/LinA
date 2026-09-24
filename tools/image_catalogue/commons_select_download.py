"""Select the Commons files that show inscribed objects (or labelled sign
extracts), classify script/kind/siglum, download them and write
_work/manifest_commons.tsv."""
import html
import re
import sys
from pathlib import Path
from common import (jload, jdump, WORK, ROOT, clean, download, image_size, log,
                    write_tsv)

TAG = re.compile(r"<[^>]+>")
OUT = ROOT / "commons"
MAX_ORIG = 15 * 1024 * 1024

# ---- explicit exclusions (reviewed by hand from commons_review.tsv) -------
EXCLUDE_PAT = re.compile("|".join(re.escape(x) for x in [
    "Phaistos Archiv", "Phaistos 65.jpg", "Phaistos secteur", "Phaistos Disc Souvenir",
    "Overlege Wingesvei", "Lines of the Phaestos", "Tracés disque", "Phaistos-A23",
    "PhaistosCooking", "PhaistosDisk1", "PhaistosDisk2", "05-Pismo",
    "J'ai acheter", "Objet inconnu", "Nea Tiryntha", "Kreta-Malia09", "Palace of Malia-14",
    "Palace of Malia-15", "Seals and sealings, religious motifs", "Seals from Zakros",
    "Seals, Epiphany", "Seals, Priests", "Sceaux minoens", "Siegel aus der Vorpalastzeit",
    "P1010631 CROP", "Museu arqueologic de Creta14", "Vase 14 276 Cnossos",
    "Praisos Inschrift", "Earliest Eteocretan", "Aiguptios", "Akero.png", "Kuruso.png",
    "Kupirijo.png", "Text-gmy-me-za-na", "Linearb.png", "ΤΟ ΠΛΗΡΕΣ ΣΥΛΛΑΒΑΡΙΟ",
    "БСЭ1", "Ascertained.JPG", "Uncertain.JPG", "Maritime motifs", "Sequence KA NA NI TI",
    "Sequence PU NI KA", "Sequence QA TI JU", "Tablet MI 2.jpg", "Linear AB 0",
    "Linear glyph", "B240-B243", "Test LineaireB", "Not displaying", "Aegean num 1986",
    "Cyprominoansyllabaryconsensus", "Bronze age boat", "Bronze age fisherman",
    "Water carrying bucket", "Linearschrift Laut i", "Linear B 62 evolution",
    "Archaeological site of Akrotiri - Santorini", "Large Minoan jar",
    "The House of the Oil Merchant Group", "Cretan hieroglyph 37.jpg",
    "Phaistos disk discovery site",
]))
# search-only hits that were reviewed and are real inscribed objects / sign extracts
INCLUDE_SEARCH = [
    "AM Agios Nikolaos 066 Malia", "AM Agios Nikolaos 067 Malia",
    "Linear B tablet from Nestor's Palace.jpg", "Minoan Pithos with Rope Decoration",
    "Mitsotakis Collection 03", "Mitsotakis Collection 04", "Mitsotakis Collection 05",
    "The Palace at Pylos Linear B Tablets (28178250990)", "Gelidonya ingot 02.jpg",
    "Linear A ideogram A312.jpg", "Linear A sign 60.jpg", "Phaistos tablet PH 13 c.jpg",
    "Tablet ZA 26.jpg", "A vase with an overscore sign.jpg", "Cypro Minoan sign 69.jpg",
]

SITE = r"(HT|PH|ZA|KH|KN|PY|MY|TH|TI|MA|PE|AR|PS|MI|TY|PK|IO|SY|IK|EL|MID|ARKH|THE|AP|KE|KO|PL|PR|SKH|VRY|GO|ZA)"
SIG1 = re.compile(r"(?<![A-Za-z])" + SITE + r"[ _-]?(?:([A-Z][a-z]{0,2})[ _-]?)?(\d{1,4}[a-z]?)\b")
SIG_LB_SERIES = re.compile(r"\b(An|Aq|Cn|Ea|Eb|Ep|Eq|Er|Es|Fn|Fr|Jn|Ma|Na|Ta|Tn|Ub|Un|Vn|Xa|Oe|Ue|Ge|Fp|Ra|Ca|Sd|Sc|Fh|Ft|Wu|Of|Gp|Ai|Ak|Ld|Le|Lc|Od|So|Sf|Sg|Uf|Ws|Wv)[ _-]?(\d{1,4}[a-z]?)\b")


def em_get(em, k):
    return clean(html.unescape(TAG.sub(" ", em.get(k, {}).get("value", ""))))


def classify_script(rec, title, text):
    t = text.lower()
    ws = set(rec.get("scripts_walk", []))
    if "enkomi" in t or "cypro" in t or "cipro-minoico" in t or "gelidonya" in t:
        return "CM"
    if "phaist" in t and ("disk" in t or "disc" in t or "diskos" in t or "disque" in t
                          or "disco" in t or "festos" in t) and "linear a" not in title.lower():
        return "other"
    if "phaistos dis" in t or "festos" in t or "disque de phaistos" in t or "diskos" in t:
        if "linear a" not in title.lower():
            return "other"
    if "arkalochori" in t or "arkalohori" in t:
        # Minoan Labrys1 (MFA Boston gold axe) is explicitly Linear A
        return "LA" if "linear a" in t and "labrys1" in title.lower() else "other"
    if "copper ingot" in t:
        return "other"
    multi = [s for s in ("CH", "LA", "LB") if s in ws]
    if len(multi) > 1:
        return "other"
    if ws & {"LA"}:
        return "LA"
    if ws & {"LB"}:
        return "LB"
    if ws & {"CH"}:
        return "CH"
    if ws & {"CM"}:
        return "CM"
    if "linear b" in t or "linéaire b" in t or "linear-b" in t or "lineare b" in t:
        return "LB"
    if "linear a" in t or "linéaire a" in t or "linear-a" in t or "lineare a" in t:
        return "LA"
    if "hieroglyph" in t:
        return "CH"
    return "other"


def classify_kind(title, desc, ii):
    tl = title.lower()
    dl = desc.lower()
    exif = ii.get("commonmetadata") or {}
    if "photo and tablet drawing" in tl:
        return "photo+drawing"
    if "(photo)" in tl:
        return "photo"
    if any(k in tl for k in ("zeichnung", "drawing", "umzeichnung")):
        return "drawing"
    if exif.get("Make") or exif.get("Model"):
        return "photo"
    if any(k in dl for k in ("redrawn", "drawing", "drawn", "scripta minoa", "tracing",
                             "facsimile")):
        return "drawing"
    return "unknown"


def find_siglum(title, desc, script, cats=""):
    text = title + " " + desc
    m = SIG1.search(text)
    if m and script in ("LA", "LB", "CH", "other"):
        site, series, num = m.group(1), m.group(2), m.group(3)
        # avoid inventory numbers like 'AM 2226', dates, 'MA 10a' fine
        return " ".join(x for x in (site, series, num) if x)
    if script == "LB":
        m = SIG_LB_SERIES.search(text)
        if m:
            site = ""
            tl = (text + " " + cats).lower()
            if "pylos" in tl or "nestor" in tl:
                site = "PY"
            elif "knossos" in tl:
                site = "KN"
            elif "mycenae" in tl or "mykene" in tl:
                site = "MY"
            elif "thebes" in tl:
                site = "TH"
            return " ".join(x for x in (site, m.group(1), m.group(2)) if x)
    return ""


def safe_name(s, maxlen=110):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", s)
    s = re.sub(r"\s+", "_", s).strip("._")
    if len(s) > maxlen:
        stem, dot, ext = s.rpartition(".")
        s = stem[:maxlen - len(ext) - 1] + "." + ext if dot else s[:maxlen]
    return s


def main():
    dry = "--dry" in sys.argv
    data = jload(WORK / "commons_candidates.json")
    files = data["files"]
    rows = []
    selected = []
    for t, rec in sorted(files.items()):
        ii = rec.get("ii")
        if not ii:
            continue
        mime = ii.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/tiff", "image/gif", "image/webp"):
            continue
        via = rec.get("via", [])
        via_cat = "cat" in via
        via_sign = any(v.startswith("signcat:") for v in via)
        incl = False
        if via_cat or via_sign:
            incl = True
        if any(p in t for p in INCLUDE_SEARCH):
            incl = True
        if EXCLUDE_PAT.search(t):
            incl = False
        cats = rec.get("cats", [])
        if any("Eteocretan" in c for c in cats) and not any("Linear" in c for c in cats):
            incl = False
        if not incl:
            continue
        em = ii.get("extmetadata", {})
        if em_get(em, "NonFree").lower() == "true":
            log("skip nonfree", t)
            continue
        selected.append((t, rec))
    log("selected", len(selected))
    # fill in missing pageids (sign-category pass did not record them)
    missing = [t for t, rec in selected if not rec.get("pageid")]
    from common import get_json
    for i in range(0, len(missing), 50):
        d = get_json("https://commons.wikimedia.org/w/api.php",
                     params={"action": "query", "titles": "|".join(missing[i:i + 50]),
                             "format": "json"})
        norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"].values():
            t = norm.get(p["title"], p["title"])
            if t in files and "pageid" in p:
                files[t]["pageid"] = p["pageid"]
    if missing:
        jdump(data, WORK / "commons_candidates.json")
    # upload.wikimedia.org answered HTTP 429 for originals ("use thumbnail images in
    # sizes listed on https://w.wiki/GHai"). So: largest *standard* thumbnail width
    # <= original width, URL obtained from the imageinfo API (as the FAQ asks);
    # originals only for tiny files (< 250 px wide), fetched slowly at the end.
    STD = [3840, 1920, 1280, 960, 500, 330, 250]
    by_w: dict[int, list[str]] = {}
    for t, rec in selected:
        w0 = int(rec["ii"].get("width") or 0)
        tw = next((s for s in STD if s < w0), 0)
        rec["_tw"] = tw
        if tw:
            by_w.setdefault(tw, []).append(t)
    for tw, titles in by_w.items():
        for i in range(0, len(titles), 50):
            d = get_json("https://commons.wikimedia.org/w/api.php",
                         params={"action": "query", "titles": "|".join(titles[i:i + 50]),
                                 "prop": "imageinfo", "iiprop": "url",
                                 "iiurlwidth": str(tw), "format": "json"})
            norm = {nn["to"]: nn["from"] for nn in d["query"].get("normalized", [])}
            for p in d["query"]["pages"].values():
                tt = norm.get(p["title"], p["title"])
                if tt in files and p.get("imageinfo"):
                    files[tt]["_thumb"] = p["imageinfo"][0].get("thumburl", "")
                    files[tt]["_thumbw"] = p["imageinfo"][0].get("thumbwidth", "")
    # thumbnails first, tiny originals last
    selected.sort(key=lambda x: 0 if x[1].get("_tw") else 1)
    total_bytes = 0
    for n, (t, rec) in enumerate(selected, 1):
        ii = rec["ii"]
        em = ii.get("extmetadata", {})
        desc = em_get(em, "ImageDescription")
        objname = em_get(em, "ObjectName")
        title = t.removeprefix("File:")
        text = " ".join([title, desc, objname, " ".join(rec.get("cats", []))])
        script = classify_script(rec, title, text)
        kind = classify_kind(title, desc, ii)
        siglum = find_siglum(title, desc, script, " ".join(rec.get("cats", [])))
        pageid = rec.get("pageid") or ii.get("sha1", "x")[:12]
        orig_ext = ii["url"].split("?", 1)[0].rsplit(".", 1)[-1].lower()
        base = safe_name(f"{pageid}_{title}").rsplit(".", 1)[0]
        dest_orig = OUT / script / f"{base}.{orig_ext}"
        interval = 1.1
        if dest_orig.exists() and dest_orig.stat().st_size > 0:
            furl = ii["url"]  # fetched as original before the 429s started
            dest = dest_orig
            size_note = "original file"
        elif rec.get("_thumb") and "/thumb/" in rec["_thumb"]:
            furl = rec["_thumb"]
            text_ext = furl.split("?", 1)[0].rsplit(".", 1)[-1].lower()
            dest = OUT / script / f"{base}.{text_ext}"
            size_note = (f"Wikimedia standard thumbnail w={rec.get('_thumbw')} of original "
                         f"{ii.get('width')}x{ii.get('height')} (originals throttled by HTTP 429; "
                         f"server asks for standard sizes)")
        else:
            furl = ii["url"]
            dest = dest_orig
            size_note = "original file (smaller than smallest useful standard thumbnail)"
            interval = 15.0
            if "--no-tiny" in sys.argv or globals().get("_ORIG_BLOCKED"):
                row_skip = True
            else:
                row_skip = False
            if row_skip:
                notes_skip = ("NOT DOWNLOADED: upload.wikimedia.org throttled original-file requests "
                              "(HTTP 429, Retry-After 600, 'use thumbnail images in sizes listed on "
                              "https://w.wiki/GHai'); image is smaller than the smallest useful "
                              "standard thumbnail, so only the original would do")
                em = ii.get("extmetadata", {})
                rows.append({
                    "id": f"commons:{pageid}", "script": script, "siglum": siglum, "kind": kind,
                    "source": "wikimedia_commons", "page_url": ii.get("descriptionurl", ""),
                    "file_url": furl,
                    "license": em_get(em, "LicenseShortName") + (" <" + em_get(em, "LicenseUrl") + ">" if em_get(em, "LicenseUrl") else ""),
                    "credit": ("Artist: " + em_get(em, "Artist"))[:400],
                    "width": ii.get("width", ""), "height": ii.get("height", ""),
                    "bytes": ii.get("size", ""), "sha256": "", "local_path": "",
                    "notes": notes_skip + " | desc=" + desc[:200],
                })
                continue
        if (ii.get("size") or 0) > MAX_ORIG and furl == ii["url"]:
            log("skip >15MB original without thumb", t)
            continue
        lic = em_get(em, "LicenseShortName")
        licurl = em_get(em, "LicenseUrl")
        artist = em_get(em, "Artist")
        credit = em_get(em, "Credit")
        attr = em_get(em, "Attribution")
        notes = []
        via = rec.get("via", [])
        vias = sorted({v.split(":")[0] for v in via})
        notes.append("via=" + "+".join(vias))
        if any(v.startswith("signcat:") for v in via) and "cat" not in via:
            notes.append("from sign category (single-sign/sequence extract)")
        tl = (title + " " + desc).lower()
        if "cop" in tl and ("copy" in tl or "copie" in tl or "copies" in tl or "kopi" in tl):
            notes.append("COPY/replica, not the original object (per description)")
        if "filt" in title.lower():
            notes.append("image-processed ('filt') version")
        if "sigla" in artist.lower():
            notes.append("image credited to SigLA (Salgarella & Castellan); licence here is "
                         "the Commons uploader's statement - SigLA site itself says CC BY-NC-SA 4.0")
        if "shlomokatzav" in artist.lower().replace(" ", ""):
            notes.append("user-made extract/redrawing (ShlomoKatzav); fidelity uncertain")
        if script == "other":
            if "phaist" in tl:
                notes.append("Phaistos disc")
            elif "arkalochori" in tl or "arkalohori" in tl:
                notes.append("Arkalochori axe; script disputed")
            elif "ingot" in tl:
                notes.append("incised signs on copper ingots (Cypriot or Minoan per description)")
            else:
                ws = sorted(set(rec.get("scripts_walk", [])))
                notes.append("mixed/uncertain script; category scripts=" + ",".join(ws))
        if siglum:
            notes.append("siglum parsed automatically from title/description")
        if size_note:
            notes.append(size_note)
        exif = ii.get("commonmetadata") or {}
        if exif.get("Make") or exif.get("Model"):
            notes.append("camera=" + clean(f"{exif.get('Make', '')} {exif.get('Model', '')}"))
        notes.append("desc=" + desc[:220])
        notes.append("cats=" + "; ".join(rec.get("cats", []))[:220])
        row = {
            "id": f"commons:{pageid}", "script": script, "siglum": siglum, "kind": kind,
            "source": "wikimedia_commons", "page_url": ii.get("descriptionurl", ""),
            "file_url": furl, "license": f"{lic} <{licurl}>" if licurl else lic,
            "credit": ("Artist: " + artist + ("; Credit: " + credit if credit else "")
                       + ("; Attribution: " + attr if attr else ""))[:400],
            "local_path": str(dest).replace("\\", "/"), "notes": " | ".join(notes),
        }
        if dry:
            rows.append(row)
            continue
        try:
            if interval >= 15.0:
                # slow single-attempt pass for tiny originals: stop at the first 429
                from common import get as _get
                import hashlib as _hl
                r = _get(furl, interval=interval, max_tries=1, timeout=120)
                if r.status_code == 429 or r.status_code >= 400:
                    globals()["_ORIG_BLOCKED"] = True
                    raise RuntimeError(f"HTTP {r.status_code} - stopping original-file requests")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(r.content)
                nbytes, sha = len(r.content), _hl.sha256(r.content).hexdigest()
            else:
                nbytes, sha = download(furl, dest, interval=interval)
        except Exception as e:  # noqa: BLE001
            log("FAIL", t, e)
            row["notes"] += f" | DOWNLOAD FAILED: {e}"
            row["local_path"] = ""
            rows.append(row)
            continue
        w, h = image_size(dest)
        row.update({"width": w, "height": h, "bytes": nbytes, "sha256": sha})
        rows.append(row)
        total_bytes += nbytes
        if n % 20 == 0:
            log(f"{n}/{len(selected)} downloaded, {total_bytes / 1e6:.1f} MB")
            write_tsv(WORK / "manifest_commons.tsv", rows)
    write_tsv(WORK / "manifest_commons.tsv", rows)
    from collections import Counter
    log("done", len(rows), f"{total_bytes / 1e6:.1f} MB")
    log(Counter((r["script"], r["kind"]) for r in rows))


if __name__ == "__main__":
    main()
