"""Pre-classify Commons candidates and dump a compact review table."""
import html
import re
import sys
from common import jload, jdump, WORK, clean

TAG = re.compile(r"<[^>]+>")

STRONG = re.compile(
    r"(linear[ _-]?a\b|linear[ _-]?b\b|linear-a|linear-b|lineara|linearb|lin\.? ?a\b|"
    r"cretan hieroglyph|hi[eé]roglyph\w* cr[eé]t|cypro-?minoan|kypro-?minoisch|"
    r"linear-?a-schrift|linear-?b-schrift|linéaire ?a|linéaire ?b|lineare ?a|lineare ?b|"
    r"γραμμικ|arkalochori|phaistos dis[ck]|\bgorila\b|minoan script|minoische schrift)",
    re.I)
OBJ = re.compile(r"(tablet|tablette|tafel|täfelchen|roundel|nodule|sealing|seal|libation|"
                 r"stirrup|jar|pithos|ladle|vessel|inscri|clay|axe|disc|disk|plaque|label|"
                 r"cup|pinakes|tavolett|πινακ|stone|bar\b|medallion|document|record)",
                 re.I)
NOT_OBJ = re.compile(r"(\.svg$|font|unicode|glyph chart|sign chart|syllabary chart|"
                     r"alphabet|map|diagram of|keyboard|table of signs|signary|"
                     r"stamp|coin|logo|flag|portrait|grave|tomb of|Ventris|Kober|"
                     r"Chadwick|Blegen|t-shirt|ring\b)", re.I)


def desc_of(rec):
    em = rec.get("ii", {}).get("extmetadata", {})
    d = em.get("ImageDescription", {}).get("value", "")
    return clean(html.unescape(TAG.sub(" ", d)))


def main():
    data = jload(WORK / "commons_candidates.json")
    files = data["files"]
    rows = []
    for t, rec in files.items():
        ii = rec.get("ii")
        if not ii:
            continue
        cats = rec.get("cats", [])
        catstr = " | ".join(cats)
        desc = desc_of(rec)
        em = ii.get("extmetadata", {})
        objname = clean(html.unescape(TAG.sub(" ", em.get("ObjectName", {}).get("value", ""))))
        via_cat = "cat" in rec["via"]
        text = " ".join([t, catstr, desc, objname])
        strong = bool(STRONG.search(text))
        obj = bool(OBJ.search(text))
        notobj = bool(NOT_OBJ.search(t))
        mime = ii.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/tiff", "image/gif", "image/webp"):
            status = "drop-mime"
        elif notobj:
            status = "drop-notobj"
        elif via_cat:
            status = "keep-cat"
        elif strong and obj:
            status = "maybe-search"
        else:
            status = "drop-search"
        rec["pre"] = status
        rows.append((status, t, mime, ii.get("width"), ii.get("height"), ii.get("size"),
                     ";".join(sorted(set(rec.get("scripts_walk", [])))), catstr[:300],
                     desc[:250], objname[:100]))
    jdump(data, WORK / "commons_candidates.json")
    from collections import Counter
    print(Counter(r[0] for r in rows))
    with open(WORK / "commons_review.tsv", "w", encoding="utf-8") as f:
        for r in sorted(rows):
            f.write("\t".join(clean(x) for x in r) + "\n")


if __name__ == "__main__":
    main()
