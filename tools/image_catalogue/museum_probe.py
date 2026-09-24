"""Probe open-access museum APIs for Linear A / Linear B / Aegean-script objects.
Met (CC0 Open Access API, no key), Cleveland (CC0 Open Access API, no key),
Art Institute of Chicago (public API, no key). Prints candidate objects only."""
import json
from common import get_json, log, jdump, WORK

TERMS = ["Linear B", "Linear A", "Minoan inscription", "Mycenaean inscription",
         "Cypro-Minoan", "Cretan hieroglyphic", "Knossos tablet", "Pylos tablet",
         "inscribed stirrup jar", "Linear B tablet"]


def met():
    out = {}
    for q in TERMS:
        d = get_json("https://collectionapi.metmuseum.org/public/collection/v1/search",
                     params={"q": q, "hasImages": "true"})
        ids = d.get("objectIDs") or []
        log("met", q, len(ids))
        for oid in ids[:60]:
            if oid in out:
                continue
            try:
                o = get_json(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
            except Exception as e:  # noqa: BLE001
                log("met obj fail", oid, e)
                continue
            txt = " ".join(str(o.get(k, "")) for k in ("title", "objectName", "culture", "period",
                                                         "medium", "creditLine", "tags"))
            out[oid] = {k: o.get(k) for k in ("objectID", "title", "objectName", "culture",
                                              "period", "objectDate", "medium", "isPublicDomain",
                                              "primaryImage", "additionalImages", "objectURL",
                                              "department", "accessionNumber")}
            out[oid]["q"] = q
    return out


def cleveland():
    out = {}
    for q in TERMS:
        d = get_json("https://openaccess-api.clevelandart.org/api/artworks/",
                     params={"q": q, "has_image": 1, "limit": 50})
        for a in d.get("data", []):
            out[a["id"]] = {"title": a.get("title"), "culture": a.get("culture"),
                            "share_license_status": a.get("share_license_status"),
                            "url": a.get("url"), "images": (a.get("images") or {}).get("web"),
                            "q": q}
        log("cma", q, len(d.get("data", [])))
    return out


def aic():
    out = {}
    for q in TERMS:
        d = get_json("https://api.artic.edu/api/v1/artworks/search",
                     params={"q": q, "limit": 30,
                             "fields": "id,title,place_of_origin,is_public_domain,image_id,date_display,artwork_type_title"})
        for a in d.get("data", []):
            out[a["id"]] = dict(a, q=q)
        log("aic", q, len(d.get("data", [])))
    return out


if __name__ == "__main__":
    res = {"met": met(), "cleveland": cleveland(), "aic": aic()}
    jdump(res, WORK / "museum_probe.json")
    for src, objs in res.items():
        print("=====", src, len(objs))
        for k, v in objs.items():
            print(" ", k, "|", v.get("title"), "|", v.get("culture") or v.get("place_of_origin"),
                  "|", v.get("isPublicDomain", v.get("share_license_status", v.get("is_public_domain"))),
                  "|", v.get("q"))
