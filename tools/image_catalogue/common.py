"""Shared helpers for the LinA research image catalogue.

Polite HTTP (per-host min interval, descriptive UA, retries with backoff,
honours Retry-After), hashing, image-size probing, TSV manifest rows.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
import threading
import time
import urllib.parse
import urllib.robotparser
from pathlib import Path

import requests

ROOT = Path(os.environ.get("LINA_IMAGE_CATALOGUE",
                           Path(__file__).resolve().parents[2] / "data" / "intake" / "local" / "image_catalogue"))
WORK = ROOT / "_work"
UA = "LinA-research-catalogue/1.0 (non-commercial academic research)"
MIN_INTERVAL = 1.1  # seconds between requests to the same host

COLUMNS = [
    "id", "script", "siglum", "kind", "source", "page_url", "file_url",
    "license", "credit", "width", "height", "bytes", "sha256", "local_path",
    "notes",
]

_session = requests.Session()
_session.headers.update({"User-Agent": UA, "Accept-Encoding": "gzip, deflate"})
_last_hit: dict[str, float] = {}
_lock = threading.Lock()
_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _wait_host(host: str, interval: float = MIN_INTERVAL):
    with _lock:
        now = time.monotonic()
        last = _last_hit.get(host, 0.0)
        wait = last + interval - now
        if wait > 0:
            time.sleep(wait)
        _last_hit[host] = time.monotonic()


def robots_ok(url: str) -> bool:
    """Check robots.txt for our UA (cached per host). Unknown/unreachable => True
    only if robots.txt is 404; network errors => True but logged."""
    p = urllib.parse.urlsplit(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            _wait_host(p.netloc)
            r = _session.get(base + "/robots.txt", timeout=30)
            if r.status_code == 200:
                rp.parse(r.text.splitlines())
                _robots[base] = rp
            else:
                _robots[base] = None  # no robots => allowed
        except Exception as e:  # noqa: BLE001
            log("robots fetch failed", base, e)
            _robots[base] = None
    rp = _robots[base]
    if rp is None:
        return True
    return rp.can_fetch(UA, url)


def get(url: str, *, params=None, stream=False, timeout=60, interval=MIN_INTERVAL,
        max_tries=6, check_robots=False, headers=None) -> requests.Response:
    if check_robots and not robots_ok(url):
        raise PermissionError(f"robots.txt disallows {url}")
    host = urllib.parse.urlsplit(url).netloc
    delay = 5.0
    last_exc = None
    for attempt in range(max_tries):
        _wait_host(host, interval)
        try:
            r = _session.get(url, params=params, stream=stream, timeout=timeout,
                             headers=headers)
        except requests.RequestException as e:
            last_exc = e
            log("net error", url, e, "retry in", delay)
            time.sleep(delay)
            delay = min(delay * 2, 120)
            continue
        if r.status_code in (429, 503, 502, 504):
            if attempt == max_tries - 1:
                return r  # caller decides; never sleep after the final attempt
            ra = r.headers.get("Retry-After")
            try:
                w = float(ra) if ra else delay
            except ValueError:
                w = delay
            w = max(w, delay)
            log("HTTP", r.status_code, url[:120], "backing off", w)
            r.close()
            time.sleep(w)
            delay = min(delay * 2, 300)
            continue
        return r
    if last_exc:
        raise last_exc
    raise RuntimeError(f"gave up on {url}")


def get_json(url, params=None, **kw):
    r = get(url, params=params, **kw)
    r.raise_for_status()
    return r.json()


def download(url: str, dest: Path, *, interval=MIN_INTERVAL, max_bytes=None,
             check_robots=False) -> tuple[int, str]:
    """Download to dest (atomic). Returns (bytes, sha256). Skips if exists."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        h = hashlib.sha256(dest.read_bytes()).hexdigest()
        return dest.stat().st_size, h
    r = get(url, stream=True, timeout=180, interval=interval, check_robots=check_robots)
    r.raise_for_status()
    tmp = dest.with_suffix(dest.suffix + ".part")
    h = hashlib.sha256()
    n = 0
    with open(tmp, "wb") as f:
        for chunk in r.iter_content(1 << 16):
            if not chunk:
                continue
            f.write(chunk)
            h.update(chunk)
            n += len(chunk)
            if max_bytes and n > max_bytes:
                f.close()
                tmp.unlink(missing_ok=True)
                raise ValueError(f"exceeds max_bytes {max_bytes}: {url}")
    os.replace(tmp, dest)
    return n, h.hexdigest()


def image_size(path: Path) -> tuple[str, str]:
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(path) as im:
            return str(im.width), str(im.height)
    except Exception:  # noqa: BLE001
        return "", ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(s) -> str:
    if s is None:
        return ""
    s = str(s)
    return " ".join(s.replace("\t", " ").replace("\r", " ").replace("\n", " ").split())


def write_tsv(path: Path, rows: list[dict]):
    """Plain TSV: no quoting; tabs/newlines inside fields are collapsed by clean()."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(COLUMNS) + "\n")
        for r in rows:
            f.write("\t".join(clean(r.get(k, "")) for k in COLUMNS) + "\n")
    os.replace(tmp, path)


def read_tsv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")
    hdr = lines[0].split("\t")
    out = []
    for ln in lines[1:]:
        if not ln:
            continue
        parts = ln.split("\t")
        parts += [""] * (len(hdr) - len(parts))
        out.append(dict(zip(hdr, parts)))
    return out


def jdump(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def jload(path: Path, default=None):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


if __name__ == "__main__":
    print(robots_ok(sys.argv[1]) if len(sys.argv) > 1 else "ok")
