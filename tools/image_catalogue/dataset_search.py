"""Search open repositories (Zenodo, Hugging Face, GitHub, figshare, OSF) for
Linear A / Linear B / Aegean-script image or sign datasets. Prints hits."""
import json
import time
from common import get, get_json, log, jdump, WORK

QUERIES = ["Linear B", "Linear A", "Mycenaean tablet", "Minoan inscription", "Cypro-Minoan",
           "Cretan hieroglyphic", "Aegean script", "Linear B OCR", "Linear A sign",
           "Mycenaean sign", "Knossos tablets", "Pylos tablets"]


def zenodo():
    hits = {}
    for q in QUERIES:
        try:
            d = get_json("https://zenodo.org/api/records",
                         params={"q": f'"{q}"', "size": 50, "sort": "bestmatch"})
        except Exception as e:  # noqa: BLE001
            log("zenodo fail", q, e)
            continue
        for h in d.get("hits", {}).get("hits", []):
            md = h.get("metadata", {})
            rid = h.get("id")
            hits[rid] = {"title": md.get("title"), "type": (md.get("resource_type") or {}).get("id"),
                         "license": (md.get("license") or {}).get("id"),
                         "access": md.get("access_right"),
                         "files": [(f.get("key"), f.get("size")) for f in h.get("files", [])][:12],
                         "url": h.get("links", {}).get("self_html"), "q": q,
                         "date": md.get("publication_date")}
        log("zenodo", q, len(d.get("hits", {}).get("hits", [])))
    return hits


def hf():
    hits = {}
    for q in ["linear b", "linear a", "linear-b", "linear-a", "mycenaean", "minoan", "aegean",
              "cypro", "linearb", "lineara"]:
        for kind in ("datasets", "models"):
            try:
                d = get_json(f"https://huggingface.co/api/{kind}", params={"search": q, "limit": 100})
            except Exception as e:  # noqa: BLE001
                log("hf fail", q, e)
                continue
            for x in d:
                hits[kind + ":" + x["id"]] = {"id": x["id"], "kind": kind,
                                              "tags": x.get("tags", [])[:15], "q": q}
            log("hf", kind, q, len(d))
    return hits


def github():
    hits = {}
    for q in ["linear b ocr", "linear b dataset", "linear a dataset", "linear b tablets",
              "linear a tablets", "mycenaean linear b", "minoan linear a", "linear b recognition",
              "linear a signs", "aegean scripts", "cypro-minoan", "cretan hieroglyphic",
              "linearb", "lineara"]:
        try:
            r = get("https://api.github.com/search/repositories",
                    params={"q": q, "per_page": 50}, interval=7.0,
                    headers={"Accept": "application/vnd.github+json"})
            d = r.json()
        except Exception as e:  # noqa: BLE001
            log("gh fail", q, e)
            continue
        for x in d.get("items", []):
            hits[x["full_name"]] = {"desc": x.get("description"), "stars": x.get("stargazers_count"),
                                    "license": (x.get("license") or {}).get("spdx_id"),
                                    "url": x.get("html_url"), "size_kb": x.get("size"), "q": q,
                                    "updated": x.get("updated_at")}
        log("github", q, d.get("total_count"), d.get("message", ""))
    return hits


def figshare():
    hits = {}
    for q in ["Linear B", "Linear A", "Mycenaean", "Minoan script"]:
        try:
            r = get("https://api.figshare.com/v2/articles/search", params=None)
        except Exception:  # noqa: BLE001
            pass
        import requests
        from common import _session, _wait_host
        _wait_host("api.figshare.com")
        rr = _session.post("https://api.figshare.com/v2/articles/search",
                           json={"search_for": f'"{q}"', "page_size": 50}, timeout=60)
        if rr.status_code != 200:
            log("figshare", q, rr.status_code)
            continue
        for x in rr.json():
            hits[x["id"]] = {"title": x.get("title"), "url": x.get("url_public_html"),
                             "type": x.get("defined_type_name"), "q": q}
        log("figshare", q, len(rr.json()))
    return hits


def osf():
    hits = {}
    for q in ["Linear B", "Linear A", "Mycenaean", "Minoan"]:
        try:
            d = get_json("https://api.osf.io/v2/search/", params={"q": q})
        except Exception as e:  # noqa: BLE001
            log("osf fail", q, e)
            continue
        for x in d.get("data", [])[:50]:
            a = x.get("attributes", {})
            hits[x.get("id")] = {"title": a.get("title"), "type": x.get("type"), "q": q}
        log("osf", q, len(d.get("data", [])))
    return hits


if __name__ == "__main__":
    res = {}
    for name, fn in [("zenodo", zenodo), ("hf", hf), ("github", github), ("figshare", figshare),
                     ("osf", osf)]:
        try:
            res[name] = fn()
        except Exception as e:  # noqa: BLE001
            log("source failed", name, e)
            res[name] = {}
        jdump(res, WORK / "dataset_search.json")
    for name, hits in res.items():
        print("=====", name, len(hits))
        for k, v in hits.items():
            print(" ", k, "|", json.dumps(v, ensure_ascii=False)[:300])
