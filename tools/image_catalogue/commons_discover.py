"""Discover real Wikimedia Commons category names relevant to Aegean scripts."""
import sys
from common import get_json, jdump, WORK, log

API = "https://commons.wikimedia.org/w/api.php"

PREFIXES = [
    "Linear A", "Linear B", "Cypro-Minoan", "Cypro Minoan", "Cretan hieroglyph",
    "Cretan Hieroglyph", "Hagia Triada", "Agia Triada", "Ayia Triada", "Pylos tablet",
    "Knossos tablet", "Mycenae tablet", "Tablets from", "Minoan inscriptions",
    "Mycenaean inscriptions", "Minoan script", "Aegean script", "Phaistos Disc",
    "Phaistos disc", "Arkalochori", "Clay tablets", "Inscriptions in Linear",
    "Mycenaean tablets", "Palace of Nestor", "Thebes tablet", "Linear-A", "Linear-B",
]
SEARCHES = [
    "Linear A", "Linear B", "Linear B tablets", "Linear A tablets", "Cypro-Minoan",
    "Cretan hieroglyphs", "Hagia Triada tablets", "Pylos tablets", "Knossos tablets",
    "Mycenae tablets", "Mycenaean script", "Minoan script", "Linear A inscriptions",
    "Linear B inscriptions", "Linear A Heraklion", "Linear B National Archaeological Museum",
    "Zakros Linear A", "Phaistos Linear A", "Khania Linear A", "Knossos Linear B",
    "Thebes Linear B", "Tiryns Linear B",
]


def main():
    found = {}
    for p in PREFIXES:
        d = get_json(API, params={"action": "query", "list": "allcategories", "acprefix": p,
                                  "aclimit": "500", "acprop": "size", "format": "json"})
        for c in d.get("query", {}).get("allcategories", []):
            name = c["*"]
            found.setdefault(name, {"size": c.get("size"), "files": c.get("files"),
                                    "subcats": c.get("subcats"), "via": []})["via"].append("prefix:" + p)
    for s in SEARCHES:
        d = get_json(API, params={"action": "query", "list": "search", "srsearch": s,
                                  "srnamespace": "14", "srlimit": "100", "format": "json"})
        for c in d.get("query", {}).get("search", []):
            name = c["title"].removeprefix("Category:")
            found.setdefault(name, {"size": None, "via": []})["via"].append("search:" + s)
    jdump(found, WORK / "commons_categories_found.json")
    for k in sorted(found):
        v = found[k]
        print(f"{k}\tfiles={v.get('files')}\tsubcats={v.get('subcats')}\tvia={';'.join(v['via'][:3])}")


if __name__ == "__main__":
    main()
