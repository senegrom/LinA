"""Second pass: raster (non-font) files inside the Commons *sign* categories.
These are single-sign or sequence extracts that carry a sign label via the
category (e.g. 'Unicode 10600-1077F Linear A' -> U+106xx subcats).
Adds them to _work/commons_candidates.json with via=['signcat:<cat>']."""
import re
from common import get_json, jdump, jload, WORK, log

API = "https://commons.wikimedia.org/w/api.php"
ROOTS = {
    "Linear A signs": "LA", "Linear A ideograms": "LA", "Unicode Linear A": "LA",
    "Linear B signs": "LB", "Unicode Linear B": "LB",
    "Cypro-Minoan signs": "CM", "Cretan hieroglyphs": "CH", "Aegean numerals": "LA",
}
FONTISH = re.compile(r"(GNU Unifont|^File:LINEAR [AB] |^File:CYPRO-MINOAN SIGN|Noto|UCB |"
                     r"symbol \(fixed width\)|Unicode|font)", re.I)
RASTER = re.compile(r"\.(jpe?g|png|gif|tiff?|webp)$", re.I)
DENY_SUB = re.compile(r"(symbols$|fonts?$|Unifont|Noto)", re.I)


def members(cat):
    out = []
    params = {"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat,
              "cmlimit": "500", "cmtype": "file|subcat", "format": "json"}
    while True:
        d = get_json(API, params=params)
        out.extend(d["query"]["categorymembers"])
        if "continue" in d:
            params.update(d["continue"])
        else:
            break
    return out


def main():
    data = jload(WORK / "commons_candidates.json")
    files = data["files"]
    new = {}
    seen = set()
    queue = [(c, s, 0) for c, s in ROOTS.items()]
    while queue:
        cat, script, depth = queue.pop(0)
        if cat in seen:
            continue
        seen.add(cat)
        try:
            mem = members(cat)
        except Exception as e:  # noqa: BLE001
            log("fail", cat, e)
            continue
        for m in mem:
            t = m["title"]
            if m["ns"] == 14:
                sub = t.removeprefix("Category:")
                if not DENY_SUB.search(sub) and depth < 3:
                    queue.append((sub, script, depth + 1))
            elif m["ns"] == 6 and RASTER.search(t) and not FONTISH.search(t):
                rec = new.setdefault(t, {"title": t, "cats_walk": [], "scripts_walk": [],
                                         "via": []})
                rec["cats_walk"].append(cat)
                rec["scripts_walk"].append(script)
                rec["via"].append("signcat:" + cat)
    log("sign-category raster files:", len(new), "categories walked:", len(seen))
    titles = sorted(new)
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
                if t not in new:
                    continue
                rec = new[t]
                if "imageinfo" in p:
                    ii = p["imageinfo"][0]
                    ii["commonmetadata"] = {c["name"]: c["value"] for c in
                                            ii.get("commonmetadata", [])
                                            if c.get("name") in ("Make", "Model", "Software")}
                    rec["ii"] = ii
                if "categories" in p:
                    rec.setdefault("cats", []).extend(
                        c["title"].removeprefix("Category:") for c in p["categories"])
            if "continue" in d:
                params.update(d["continue"])
            else:
                break
    for t, rec in new.items():
        if t in files:
            files[t]["via"].extend(rec["via"])
            files[t]["cats_walk"].extend(rec["cats_walk"])
            files[t]["scripts_walk"].extend(rec["scripts_walk"])
        else:
            files[t] = rec
    jdump(data, WORK / "commons_candidates.json")
    for t in titles:
        ii = new[t].get("ii", {})
        print(t, ii.get("width"), ii.get("height"), "|", ";".join(new[t]["cats_walk"])[:80])


if __name__ == "__main__":
    main()
