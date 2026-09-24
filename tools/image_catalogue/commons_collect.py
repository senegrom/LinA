"""Walk relevant Wikimedia Commons categories + file searches, collect file
metadata (imageinfo + extmetadata + categories) into _work/commons_candidates.json.
No downloading here."""
import re
from common import get_json, jdump, jload, WORK, log

API = "https://commons.wikimedia.org/w/api.php"

# Roots discovered by commons_discover.py (real names).
ROOTS = {
    # Linear A
    "Linear A": "LA",
    "Linear A inscriptions": "LA",
    "Linear A texts": "LA",
    "Linear A inscriptions by inventory number": "LA",
    "Linear A discovered at Akrotiri": "LA",
    "Linear A inscriptions from Hagia Triada": "LA",
    "Linear A inscriptions from Phaistos": "LA",
    "Linear A inscriptions from Petras in the Archaeological Museum of Sitia": "LA",
    "Linear A inscriptions from Zakros in the Archaeological Museum of Sitia": "LA",
    "Linear A inscriptions in Archaeological Museum of Heraklion": "LA",
    "Linear A inscriptions in the Archaeological Museum of Chania": "LA",
    "Linear A inscriptions in the Archaeological Museum of Sitia": "LA",
    "Linear A inscriptions in the Prehistoric Museum of Thira": "LA",
    "KH 5": "LA",
    "Minoan inscriptions": "mixed",
    "Minoan inscriptions in AM Heraklion": "mixed",
    "Minoan inscriptions in the Archaeological Museum of Sitia": "mixed",
    "Inscription of Palace of Malia": "mixed",
    "Arkalochori glyphs": "other",
    # Linear B
    "Linear B": "LB",
    "Linear B inscriptions": "LB",
    "Linear B tablets": "LB",
    "Linear B tablets from Knossos": "LB",
    "Linear B tablets from Mycenae": "LB",
    "Linear B tablets from Pylos": "LB",
    "Linear B tablets from Thebes": "LB",
    "Linear B tablets in the Archaeological Museum of Heraklion": "LB",
    "Linear B tablets in the Archaeological Museum of Mycenae": "LB",
    "Linear B tablets in the Archaeological Museum of Thebes": "LB",
    "Linear B tablets in the Epigraphical Museum in Athens": "LB",
    "Linear B tablets in the National Archaeological Museum of Athens": "LB",
    "Linear B and diagrams in Mycenaean Collections in the National Archaeological Museum of Athens": "LB",
    "Linear B inscriptions in Archaeological Museum of Thebes": "LB",
    "Linear B inscriptions in the Archaeological Museum of Mycenae": "LB",
    "Plaques in Linear B": "LB",
    "Mycenaean amphora with Linear B script, Eleusis": "LB",
    "PY Ta 641": "LB",
    # Cretan hieroglyphic
    "Cretan hieroglyphs": "CH",
    "Cretan hieroglyphic inscriptions in AM Heraklion": "CH",
    "Cretan hieroglyphic inscriptions in AM Sitia": "CH",
    # Cypro-Minoan
    "Cypro-Minoan inscriptions": "CM",
    "Ball with inscription - Louvre AM 2226": "CM",
    "Ball with inscription - Louvre AM 2235": "CM",
    "Tablet with inscription - Louvre AM 2336": "CM",
}

# Subcategories we never descend into (glyph charts / fonts / people / unrelated).
DENY = re.compile(
    r"(font|unicode|\bsigns?\b|sign AB|ideogram|numeral|researcher|Ventris|Evans|Kober|"
    r"Chadwick|symbols|adjunct|vase shapes|characters|punctuation|Noto Sans|Unifont|"
    r"SVG|Phaistos disc sign|stamps of|postage|coins?\b|replica|souvenir|"
    r"Tablets from Gallica|people|portrait|Blegen)",
    re.I)
MAX_DEPTH = 4

SEARCHES = [
    "Linear A tablet", "Linear B tablet", "Hagia Triada tablet", "Phaistos Linear A",
    "Zakros Linear A", "Knossos Linear B tablet", "Pylos tablet", "Linear A inscription",
    "Linear B inscription", "Mycenae tablet Linear B", "Thebes Linear B", "Linear A roundel",
    "Linear A nodule", "Linear A libation table", "Linear B stirrup jar",
    "Cretan hieroglyphic seal", "Cypro-Minoan tablet", "Linear A Heraklion museum",
    "Linear B National Archaeological Museum", "Khania Linear A", "Akrotiri Linear A",
    "Linear A Sitia", "Pylos Linear B", "Knossos tablet", "Linear B clay tablet",
    "Linear A clay tablet", "Minoan inscription", "Mycenaean tablet", "Tiryns Linear B",
    "inscribed stirrup jar", "Linear A pithos", "Linear A ladle", "Enkomi tablet",
]


def cat_members(cat: str):
    out = []
    params = {"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat,
              "cmlimit": "500", "cmtype": "file|subcat", "format": "json"}
    while True:
        d = get_json(API, params=params)
        out.extend(d.get("query", {}).get("categorymembers", []))
        if "continue" in d:
            params.update(d["continue"])
        else:
            break
    return out


def main():
    files: dict[str, dict] = {}
    seen_cats: dict[str, dict] = {}
    denied: list[str] = []
    queue = [(c, s, 0, c) for c, s in ROOTS.items()]
    while queue:
        cat, script, depth, root = queue.pop(0)
        if cat in seen_cats:
            continue
        seen_cats[cat] = {"script": script, "depth": depth, "root": root}
        try:
            mem = cat_members(cat)
        except Exception as e:  # noqa: BLE001
            log("cat fail", cat, e)
            continue
        nf = 0
        for m in mem:
            t = m["title"]
            if m["ns"] == 14:
                sub = t.removeprefix("Category:")
                if DENY.search(sub):
                    denied.append(f"{cat} -> {sub}")
                    continue
                if depth + 1 <= MAX_DEPTH:
                    queue.append((sub, script, depth + 1, root))
            elif m["ns"] == 6:
                nf += 1
                rec = files.setdefault(t, {"title": t, "cats_walk": [], "scripts_walk": [],
                                           "via": []})
                rec["cats_walk"].append(cat)
                rec["scripts_walk"].append(script)
                rec["via"].append("cat")
        seen_cats[cat]["nfiles"] = nf
        log(f"cat d{depth} [{script}] {cat}: {nf} files")
    # file searches
    for s in SEARCHES:
        params = {"action": "query", "list": "search", "srsearch": s, "srnamespace": "6",
                  "srlimit": "200", "format": "json"}
        d = get_json(API, params=params)
        hits = d.get("query", {}).get("search", [])
        log(f"search '{s}': {len(hits)} hits")
        for h in hits:
            t = h["title"]
            rec = files.setdefault(t, {"title": t, "cats_walk": [], "scripts_walk": [],
                                       "via": []})
            rec["via"].append("search:" + s)
    log("total unique files", len(files))
    # imageinfo in batches of 50
    titles = sorted(files)
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        params = {"action": "query", "titles": "|".join(batch), "prop": "imageinfo|categories",
                  "iiprop": "url|size|mime|sha1|extmetadata|commonmetadata",
                  "iiurlwidth": "3000", "cllimit": "500", "clshow": "!hidden",
                  "format": "json", "iiextmetadatalanguage": "en"}
        while True:
            d = get_json(API, params=params)
            for p in d.get("query", {}).get("pages", {}).values():
                t = p.get("title")
                if t not in files:
                    # normalized titles
                    for n in d["query"].get("normalized", []):
                        if n["to"] == t:
                            t = n["from"]
                if t not in files:
                    continue
                rec = files[t]
                if "imageinfo" in p:
                    ii = p["imageinfo"][0]
                    cm = {c["name"]: c["value"] for c in ii.get("commonmetadata", [])
                          if c.get("name") in ("Make", "Model", "DateTimeOriginal",
                                               "Software")}
                    ii["commonmetadata"] = cm
                    rec["ii"] = ii
                    rec["pageid"] = p.get("pageid")
                if "categories" in p:
                    rec.setdefault("cats", [])
                    rec["cats"].extend(c["title"].removeprefix("Category:")
                                       for c in p["categories"])
            if "continue" in d:
                params.update(d["continue"])
            else:
                break
        log(f"imageinfo {i + len(batch)}/{len(titles)}")
    jdump({"files": files, "cats": seen_cats, "denied": denied},
          WORK / "commons_candidates.json")
    log("done")


if __name__ == "__main__":
    main()
