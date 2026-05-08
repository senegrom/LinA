"""build_geo_chronology_viz.py

Build a four-file interactive visualisation suite for the Linear A
corpus.  All output is self-contained (data inlined as JSON literals
inside the HTML), needs no external network/CDN, and is mobile
responsive.

Output:
  analysis/viz/interactive_map.html       - Aegean/Levant map of 53 sites
  analysis/viz/interactive_timeline.html  - 2100 -> 1100 BCE timeline
  analysis/viz/inscription_browser.html   - all 1721 inscriptions browser
  analysis/viz/commodity_explorer.html    - commodity Sankey

Run:
  source /d/PyEnv/312/Scripts/activate
  python analysis/build_geo_chronology_viz.py
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# -----------------------------------------------------------------------
# Paths
# -----------------------------------------------------------------------
ROOT          = Path(__file__).resolve().parent.parent
INSCRIPTIONS  = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
INDEX_DIR     = ROOT / "analysis" / "indexes"
OUT_DIR       = ROOT / "analysis" / "viz"
RESULTS       = ROOT / "analysis" / "build_geo_chronology_viz_results.txt"

OUT_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------------------------------------------------
# Site geography  (lat/lon plus typology)
# -----------------------------------------------------------------------
# Coordinates: BCE archaeological sites; sourced from standard references
# (Pleiades, GeoNames). For sub-Cretan sites whose excavated location is
# uncertain we use the modern village centroid.
#
# kind: palace | town | peak | cave | sanctuary | tomb | overseas | other
SITES: dict[str, dict[str, Any]] = {
    "Haghia Triada":    {"lat": 35.0640, "lon": 24.7960, "kind": "palace"},
    "Knossos":          {"lat": 35.2980, "lon": 25.1630, "kind": "palace"},
    "Phaistos":         {"lat": 35.0510, "lon": 24.8140, "kind": "palace"},
    "Malia":            {"lat": 35.2940, "lon": 25.4920, "kind": "palace"},
    "Zakros":           {"lat": 35.0980, "lon": 26.2620, "kind": "palace"},
    "Khania":           {"lat": 35.5160, "lon": 24.0190, "kind": "palace"},
    "Gournia":          {"lat": 35.1090, "lon": 25.7920, "kind": "town"},
    "Palaikastro":      {"lat": 35.2010, "lon": 26.2640, "kind": "town"},
    "Petras":           {"lat": 35.2080, "lon": 26.1100, "kind": "town"},
    "Tylissos":         {"lat": 35.3060, "lon": 25.0150, "kind": "town"},
    "Pyrgos":           {"lat": 35.0010, "lon": 25.2160, "kind": "town"},
    "Sitia":            {"lat": 35.2080, "lon": 26.1020, "kind": "town"},
    "Apodoulou":        {"lat": 35.1820, "lon": 24.6030, "kind": "town"},
    "Nerokurou":        {"lat": 35.4670, "lon": 24.0860, "kind": "town"},
    "Mokhilos":         {"lat": 35.1910, "lon": 25.8900, "kind": "town"},
    "Kannia":           {"lat": 35.0420, "lon": 25.0900, "kind": "town"},
    "Selakanos":        {"lat": 35.1080, "lon": 25.6860, "kind": "town"},
    "Skhinia":          {"lat": 35.1170, "lon": 25.4050, "kind": "town"},
    "Trypiti":          {"lat": 35.0490, "lon": 24.8780, "kind": "town"},
    "Larani":           {"lat": 35.2060, "lon": 25.7280, "kind": "town"},
    "Papourou":         {"lat": 35.0820, "lon": 24.7910, "kind": "town"},
    "Iouktas":          {"lat": 35.2300, "lon": 25.1490, "kind": "peak"},
    "Kophinas":         {"lat": 35.0270, "lon": 25.0900, "kind": "peak"},
    "Vrysinas":         {"lat": 35.3030, "lon": 24.4670, "kind": "peak"},
    "Traostalos":       {"lat": 35.1130, "lon": 26.2580, "kind": "peak"},
    "Prassa":           {"lat": 35.3320, "lon": 25.1680, "kind": "peak"},
    "Pyrgos (peak)":    {"lat": 35.0010, "lon": 25.2160, "kind": "peak"},
    "Troullos":         {"lat": 35.3140, "lon": 25.1390, "kind": "peak"},
    "Zominthos":        {"lat": 35.2520, "lon": 25.0610, "kind": "sanctuary"},
    "Syme":             {"lat": 35.0840, "lon": 25.4830, "kind": "sanctuary"},
    "Kalo Chorafi":     {"lat": 35.3820, "lon": 24.5880, "kind": "sanctuary"},
    "Psykhro":          {"lat": 35.1700, "lon": 25.4500, "kind": "cave"},
    "Skoteino Cave":    {"lat": 35.2500, "lon": 25.3260, "kind": "cave"},
    "Arkhalkhori":      {"lat": 35.1530, "lon": 25.4390, "kind": "cave"},
    "Kamilari":         {"lat": 35.0290, "lon": 24.7880, "kind": "tomb"},
    "Platanos":         {"lat": 35.0930, "lon": 24.7970, "kind": "tomb"},
    "Fourni":           {"lat": 35.2900, "lon": 25.1310, "kind": "tomb"},
    "Armenoi":          {"lat": 35.3050, "lon": 24.4760, "kind": "tomb"},
    "Poros Herakleiou": {"lat": 35.3450, "lon": 25.1490, "kind": "town"},
    "Kardamoutsa":      {"lat": 35.2050, "lon": 25.4570, "kind": "other"},
    "Haghios Stehanos": {"lat": 35.2300, "lon": 24.5510, "kind": "other"},
    # Overseas / off-Crete sites
    "Thera":            {"lat": 36.4070, "lon": 25.4540, "kind": "overseas"},
    "Kea":              {"lat": 37.6160, "lon": 24.3380, "kind": "overseas"},
    "Milos":            {"lat": 36.6900, "lon": 24.4400, "kind": "overseas"},
    "Kythera":          {"lat": 36.2380, "lon": 22.9930, "kind": "overseas"},
    "Mycenae":          {"lat": 37.7300, "lon": 22.7570, "kind": "overseas"},
    "Tiryns":           {"lat": 37.5990, "lon": 22.7990, "kind": "overseas"},
    "Miletos":          {"lat": 37.5300, "lon": 27.2780, "kind": "overseas"},
    "Samothrace":       {"lat": 40.4870, "lon": 25.5290, "kind": "overseas"},
    "Troy":             {"lat": 39.9570, "lon": 26.2390, "kind": "overseas"},
    "Tel Haror":        {"lat": 31.3810, "lon": 34.6240, "kind": "overseas"},
    "Margiana":         {"lat": 37.7000, "lon": 62.1500, "kind": "overseas"},
    # Catch-alls
    "Crete":            {"lat": 35.2400, "lon": 24.8090, "kind": "other"},
    "Unknown":          {"lat": None,    "lon": None,    "kind": "other"},
}

# -----------------------------------------------------------------------
# Period chronology (BCE midpoints)
# -----------------------------------------------------------------------
# Standard high chronology (Manning 2010, Driessen / Macdonald)
PERIOD_DATES: dict[str, tuple[int, int]] = {
    "MMIA":     (-2100, -1925),
    "MMIB":     (-1925, -1875),
    "MMII":     (-1875, -1750),
    "MMIIA":    (-1875, -1800),
    "MMIIB":    (-1800, -1750),
    "MMIII":    (-1750, -1675),
    "MMIIIA":   (-1750, -1700),
    "MMIIIB":   (-1700, -1675),
    "LMI":      (-1675, -1450),
    "LMIA":     (-1675, -1525),
    "LMIB":     (-1525, -1450),
    "LMII":     (-1450, -1400),
    "LMIIIA":   (-1400, -1300),
    "LMIIIB":   (-1300, -1200),
    "LBI":      (-1675, -1525),
    "Geometric":(-900,   -700),
    "Unknown":  (None,   None),
}

PERIOD_BARS = [
    {"label": "Cretan Hieroglyphic", "start": -2100, "end": -1700, "color": "#a45a52"},
    {"label": "Linear A",           "start": -1800, "end": -1450, "color": "#3b6e8f"},
    {"label": "Linear B",           "start": -1450, "end": -1200, "color": "#6b8e23"},
    {"label": "Eteocretan",         "start":  -700,  "end":  -300,  "color": "#8a6d3b"},
]

EVENTS = [
    {"date": -1628, "label": "Thera eruption",         "color": "#cc3333"},
    {"date": -1450, "label": "LMIB destructions",      "color": "#993333"},
    {"date": -1700, "label": "MMIIB destructions",     "color": "#996633"},
    {"date": -1200, "label": "LBA collapse",           "color": "#663300"},
]

# -----------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------
def load_json(p: Path) -> Any:
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def pick_period_bin(context: str | None) -> str:
    if not context:
        return "Unknown"
    c = context.strip()
    if c in PERIOD_DATES:
        return c
    # try first matching prefix
    for k in sorted(PERIOD_DATES.keys(), key=len, reverse=True):
        if c.startswith(k):
            return k
    return "Unknown"


def html_escape(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
         .replace('"', "&quot;")
         .replace("'", "&#39;")
    )


def write_html(path: Path, html: str) -> None:
    path.write_text(html, encoding="utf-8")
    print(f"  wrote {path.name}: {path.stat().st_size:,} bytes")


# -----------------------------------------------------------------------
# Build aggregated data structures
# -----------------------------------------------------------------------
print("Loading data...")
inscriptions_raw = load_json(INSCRIPTIONS)             # dict[id] -> rec
inscription_idx  = load_json(INDEX_DIR / "inscription_index.json")
site_idx         = load_json(INDEX_DIR / "site_index.json")
support_idx      = load_json(INDEX_DIR / "support_index.json")
period_idx       = load_json(INDEX_DIR / "period_index.json")
scribe_idx       = load_json(INDEX_DIR / "scribe_index.json")
logogram_idx     = load_json(INDEX_DIR / "logogram_index.json")
site_commodity   = load_json(INDEX_DIR / "site_commodity.json")
words_by_freq    = load_json(INDEX_DIR / "words_by_freq.json")
stats            = load_json(INDEX_DIR / "stats.json")

# unify inscriptions with site/support/period
records: list[dict[str, Any]] = []
for iid, raw in inscriptions_raw.items():
    site    = (raw.get("site") or "Unknown").strip() or "Unknown"
    support = (raw.get("support") or "").strip() or "Unknown"
    scribe  = (raw.get("scribe") or "").strip() or "—"
    context = (raw.get("context") or "").strip()
    period  = pick_period_bin(context)
    translit = raw.get("transliteratedWords") or []
    transl   = raw.get("translatedWords") or []
    findspot = (raw.get("findspot") or "").strip()
    transcription = raw.get("transcription") or raw.get("parsedInscription") or ""

    # libation formula heuristic = co-occurrence of TA-NA-I-*301-TI / JA-SA-SA-RA-ME / U-NA-KA-NA-SI / I-NA-JA-PA-QA
    formula_markers = {"TA-NA-I-*301-TI", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI", "I-NA-JA-PA-QA",
                       "JA-DI-KI-TU", "A-TA-I-*301-WA-JA", "TA-NU-MU-TI", "JA-PA-TI-TI"}
    has_libation = any(w in formula_markers for w in translit)
    has_kuro     = "KU-RO" in translit
    has_total    = has_kuro or "PO-TO-KU-RO" in translit

    rec = {
        "id":       iid,
        "site":     site,
        "support":  support,
        "scribe":   scribe,
        "context":  context,
        "period":   period,
        "findspot": findspot,
        "translit": translit,
        "translated": transl,
        "raw":      transcription,
        "n_words":  len(translit),
        "libation": has_libation,
        "kuro":     has_kuro,
        "total":    has_total,
    }
    records.append(rec)

# Sort for stable output
records.sort(key=lambda r: r["id"])

# Site aggregates
site_agg: dict[str, dict[str, Any]] = {}
for s, ids in site_idx.items():
    geo = SITES.get(s, {"lat": None, "lon": None, "kind": "other"})
    recs_at = [r for r in records if r["site"] == s]
    # top words
    word_count: Counter = Counter()
    for r in recs_at:
        for w in r["translit"]:
            if w in ("\n", "—", "") or w.isdigit():
                continue
            word_count[w] += 1
    top_vocab = word_count.most_common(15)

    # scribes
    scribe_count: Counter = Counter(r["scribe"] for r in recs_at if r["scribe"] != "—")
    # supports
    support_count: Counter = Counter(r["support"] for r in recs_at)
    # periods
    period_count: Counter = Counter(r["period"] for r in recs_at)
    # commodities
    com = site_commodity.get(s, {})

    site_agg[s] = {
        "name":       s,
        "lat":        geo["lat"],
        "lon":        geo["lon"],
        "kind":       geo["kind"],
        "count":      len(ids),
        "top_vocab":  top_vocab,
        "scribes":    scribe_count.most_common(8),
        "supports":   support_count.most_common(8),
        "periods":    period_count.most_common(8),
        "commodities": sorted(com.items(), key=lambda kv: -kv[1])[:15],
        "ids":        sorted(ids)[:200],   # cap for inline payload
        "ids_total":  len(ids),
    }

print(f"Loaded {len(records)} inscriptions across {len(site_agg)} sites")

# -----------------------------------------------------------------------
# Common HTML head / footer fragments
# -----------------------------------------------------------------------
COMMON_CSS = """
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  background: #f4f1ea;
  color: #2b2b2b;
  line-height: 1.45;
}
header {
  background: #2b2b2b;
  color: #f4f1ea;
  padding: 14px 22px;
  border-bottom: 4px solid #b8860b;
}
header h1 { margin: 0; font-size: 18px; font-weight: 600; letter-spacing: 0.4px; }
header .crumb { font-size: 12px; color: #c9b27e; margin-top: 4px; }
nav.tools { display: flex; flex-wrap: wrap; gap: 8px; padding: 10px 22px; background: #ece4d3; border-bottom: 1px solid #d6cba8; }
nav.tools a { font-size: 12px; color: #5b3a18; text-decoration: none; padding: 4px 10px; border-radius: 12px; background: rgba(0,0,0,0.04); }
nav.tools a:hover { background: rgba(184,134,11,0.2); }
.controls { padding: 12px 22px; background: #fff; border-bottom: 1px solid #d6cba8; display: flex; flex-wrap: wrap; gap: 14px; align-items: center; }
.controls label { font-size: 12px; color: #555; }
.controls select, .controls input[type=text] {
  font-size: 12px; padding: 5px 8px; border: 1px solid #c9b27e; border-radius: 4px; background: #fff;
}
button {
  font-size: 12px; padding: 5px 10px; border: 1px solid #b8860b; background: #fffbe6;
  border-radius: 4px; cursor: pointer; color: #5b3a18;
}
button:hover { background: #fff3bf; }
.legend { font-size: 11px; color: #555; }
.legend span { display: inline-block; padding: 2px 8px; margin-right: 6px; border-radius: 10px; color: #fff; }
footer { padding: 14px 22px; background: #2b2b2b; color: #c9b27e; font-size: 11px; }
"""

# -----------------------------------------------------------------------
# 1. interactive_map.html
# -----------------------------------------------------------------------
print("Building interactive_map.html ...")

# Mercator-ish projection bounds: cover Crete + Greek mainland + Anatolia + Levant + (extreme) Margiana.
MAP_LON_MIN, MAP_LON_MAX =   21.5, 36.0
MAP_LAT_MIN, MAP_LAT_MAX =   30.5, 41.5

map_sites_payload = []
for s, agg in site_agg.items():
    if agg["lat"] is None or agg["lon"] is None:
        continue
    map_sites_payload.append({
        "name": s,
        "lat":  agg["lat"],
        "lon":  agg["lon"],
        "kind": agg["kind"],
        "count": agg["count"],
        "top_vocab": agg["top_vocab"][:8],
        "scribes":   agg["scribes"][:5],
        "supports":  agg["supports"][:5],
        "periods":   agg["periods"][:6],
        "commodities": agg["commodities"][:10],
        "ids":       agg["ids"][:80],
        "ids_total": agg["ids_total"],
    })

# Crete and overseas trade routes (anchor = Knossos and Khania for west, Zakros for east)
TRADE_ROUTES = [
    ("Knossos", "Thera"),
    ("Knossos", "Kea"),
    ("Knossos", "Milos"),
    ("Knossos", "Kythera"),
    ("Knossos", "Mycenae"),
    ("Knossos", "Tiryns"),
    ("Khania", "Kythera"),
    ("Zakros", "Miletos"),
    ("Zakros", "Troy"),
    ("Zakros", "Samothrace"),
    ("Zakros", "Tel Haror"),
    ("Knossos", "Tel Haror"),
]
# Filter routes whose endpoints we actually have
trade_payload = []
for a, b in TRADE_ROUTES:
    if a in site_agg and b in site_agg and site_agg[a]["lat"] and site_agg[b]["lat"]:
        trade_payload.append({"from": a, "to": b})

# build commodity & period & support filter universes
commodities_universe = sorted({c for s in site_agg.values() for c, _ in s["commodities"]})
periods_universe     = [k for k in PERIOD_DATES.keys() if k in period_idx]
supports_universe    = sorted(support_idx.keys())

map_payload = {
    "sites":      map_sites_payload,
    "routes":     trade_payload,
    "commodities":commodities_universe,
    "periods":    periods_universe,
    "supports":   supports_universe,
    "bounds": {
        "lon_min": MAP_LON_MIN, "lon_max": MAP_LON_MAX,
        "lat_min": MAP_LAT_MIN, "lat_max": MAP_LAT_MAX,
    },
}

# The site-color theme
SITE_COLORS = {
    "peak": "#cc3333",
    "palace": "#3b6e8f",
    "cave":  "#3e8a4e",
    "overseas": "#dd8833",
    "town": "#7a5b40",
    "sanctuary": "#a05acb",
    "tomb": "#566c8e",
    "other": "#888",
}

map_payload["site_colors"] = SITE_COLORS

map_html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear A - Interactive Geographic Map</title>
<style>
__COMMON_CSS__
.layout { display: grid; grid-template-columns: 1fr 360px; min-height: calc(100vh - 140px); }
@media (max-width: 900px) { .layout { grid-template-columns: 1fr; } }
.mapwrap { background: #f4f1ea; padding: 0; overflow: hidden; position: relative; }
svg.map { width: 100%; height: 100%; min-height: 480px; display: block; }
svg.map .sea  { fill: #cfe2ee; }
svg.map .land { fill: #f1e7c8; stroke: #b09a6a; stroke-width: 0.5; }
svg.map .grat { stroke: #c9b27e; stroke-width: 0.4; fill: none; opacity: 0.5; }
svg.map .lab  { fill: #6b522a; font-size: 9px; font-family: serif; pointer-events: none; }
svg.map .route{ stroke: #b8860b; stroke-width: 0.7; opacity: 0.55; fill: none; stroke-dasharray: 3 2; }
svg.map circle.site { stroke: #2b2b2b; stroke-width: 0.6; cursor: pointer; }
svg.map circle.site:hover { stroke-width: 1.5; }
svg.map circle.site.selected { stroke: #fff; stroke-width: 2.5; }
.sidebar {
  background: #fffaf0; border-left: 1px solid #d6cba8;
  overflow-y: auto; max-height: calc(100vh - 140px);
}
.sidebar h2 { margin: 14px 14px 6px; font-size: 16px; color: #5b3a18; }
.sidebar h3 { margin: 14px 14px 4px; font-size: 12px; color: #5b3a18; text-transform: uppercase; letter-spacing: 0.5px; }
.sidebar .panel { padding: 10px 14px 14px; border-bottom: 1px solid #ece4d3; }
.sidebar table { width: 100%; font-size: 12px; border-collapse: collapse; }
.sidebar td { padding: 2px 6px; vertical-align: top; }
.sidebar td.k { color: #777; width: 38%; }
.sidebar .vocab { font-family: 'Cascadia Mono', Consolas, monospace; font-size: 11px; }
.sidebar a { color: #5b3a18; }
.sidebar .pill { display: inline-block; font-size: 10px; padding: 1px 7px; border-radius: 8px; background: #ece4d3; color: #5b3a18; margin: 1px 2px; }
.tooltip {
  position: absolute; pointer-events: none;
  background: rgba(40,30,20,0.94); color: #fff; font-size: 11px;
  padding: 4px 8px; border-radius: 4px; opacity: 0; transition: opacity 80ms;
}
</style>
</head>
<body>
<header>
  <h1>Linear A Corpus - Interactive Map</h1>
  <div class="crumb">53 sites &middot; 1,721 inscriptions &middot; click a dot to inspect</div>
</header>
<nav class="tools">
  <a href="interactive_map.html">Map</a>
  <a href="interactive_timeline.html">Timeline</a>
  <a href="inscription_browser.html">Inscriptions</a>
  <a href="commodity_explorer.html">Commodities</a>
</nav>
<div class="controls">
  <label>Period
    <select id="f-period"><option value="">all</option></select>
  </label>
  <label>Support
    <select id="f-support"><option value="">all</option></select>
  </label>
  <label>Commodity
    <select id="f-com"><option value="">all</option></select>
  </label>
  <label>Min count <input id="f-min" type="text" size="4" value="1"></label>
  <button id="reset">reset</button>
  <span class="legend">
    <span style="background:#3b6e8f">palace</span>
    <span style="background:#cc3333">peak</span>
    <span style="background:#3e8a4e">cave</span>
    <span style="background:#dd8833">overseas</span>
    <span style="background:#a05acb">sanctuary</span>
    <span style="background:#566c8e">tomb</span>
    <span style="background:#7a5b40">town</span>
  </span>
</div>
<div class="layout">
  <div class="mapwrap">
    <svg class="map" id="map" viewBox="0 0 1000 760" preserveAspectRatio="xMidYMid meet">
      <rect class="sea" x="0" y="0" width="1000" height="760"/>
      <g id="grat"></g>
      <g id="land"></g>
      <g id="routes"></g>
      <g id="dots"></g>
      <g id="labels"></g>
    </svg>
    <div class="tooltip" id="tt"></div>
  </div>
  <aside class="sidebar" id="sidebar">
    <div class="panel">
      <h2>Welcome</h2>
      <p style="font-size:12px;color:#555;margin:0 0 6px">
        Click any dot on the map to load site details, scribal hands, top
        vocabulary, period mix and a list of inscription identifiers.
      </p>
      <p style="font-size:11px;color:#888;margin:6px 0 0">
        Trade routes shown as dashed gold lines. Dot size scales with
        log(inscription count).
      </p>
    </div>
  </aside>
</div>
<footer>Generated by build_geo_chronology_viz.py - Linear A decipherment project</footer>
<script>
const DATA = __DATA__;
__JS__
</script>
</body>
</html>
"""

# JS for the map
MAP_JS = r"""
// project lon/lat -> SVG x/y. Mercator with margin
const W = 1000, H = 760, PAD = 30;
function project(lon, lat) {
  const lonMin = DATA.bounds.lon_min, lonMax = DATA.bounds.lon_max;
  const latMin = DATA.bounds.lat_min, latMax = DATA.bounds.lat_max;
  // mercator y-mapping
  function mercY(l){ return Math.log(Math.tan(Math.PI/4 + l*Math.PI/360)); }
  const my0 = mercY(latMin), my1 = mercY(latMax);
  const x = PAD + (W - 2*PAD) * (lon - lonMin) / (lonMax - lonMin);
  const y = H - PAD - (H - 2*PAD) * (mercY(lat) - my0) / (my1 - my0);
  return [x, y];
}

// ------------------------------------------------------------------
// Schematic land masses (rough polygons, no external map tiles)
// ------------------------------------------------------------------
const LAND = [
  { // Crete (rough)
    name: "Crete",
    coords: [[23.4,35.5],[24.0,35.7],[25.0,35.5],[26.4,35.4],[26.4,35.0],[24.7,34.9],[23.4,35.2]]
  },
  { // Peloponnese / mainland Greece
    name: "Mainland",
    coords: [[21.5,36.6],[22.2,36.6],[22.6,37.0],[23.5,37.5],[23.5,38.5],[22.5,38.7],[21.5,38.5]]
  },
  { // Attica + Boeotia
    name: "Attica",
    coords: [[23.3,37.7],[24.0,38.1],[24.0,38.6],[23.0,38.7],[23.0,38.0]]
  },
  { // Cyclades = several blobs
    name: "Cyc1", coords: [[24.3,37.5],[24.5,37.7],[24.8,37.5],[24.5,37.4]]
  },
  { name: "Cyc2", coords: [[25.3,36.4],[25.6,36.6],[25.5,36.3]]
  },
  { // Anatolia (W coast)
    name: "Anatolia",
    coords: [[26.0,40.5],[27.5,40.5],[29.5,40.0],[30.0,39.0],[29.0,37.5],[27.5,36.7],[26.5,37.8],[26.3,39.0]]
  },
  { // Samothrace
    name: "Samothrace",
    coords: [[25.4,40.4],[25.6,40.5],[25.6,40.4],[25.5,40.4]]
  },
  { // Cyprus area is off-frame; skipping
];
// fix unterminated array
LAND.length = LAND.length;
"""
# We need to be careful: above has a bug due to multi-line string. Switch to embedding LAND as a JS array generated from python:

LAND_POLYS = [
    # Crete
    [[23.4,35.5],[24.0,35.7],[25.0,35.5],[26.4,35.4],[26.4,35.0],[24.7,34.9],[23.4,35.2]],
    # Mainland Greece (Peloponnese + central)
    [[21.5,36.6],[22.2,36.6],[22.6,37.0],[23.0,37.5],[23.6,37.7],[24.0,38.0],[23.5,38.5],[22.5,38.7],[21.5,38.5]],
    # Euboea/Attica blob
    [[23.3,37.8],[24.2,38.1],[24.2,38.7],[23.0,38.7],[23.0,38.0]],
    # Cyclades blob 1 (Kea / Andros)
    [[24.3,37.5],[24.5,37.7],[24.8,37.5],[24.5,37.4]],
    # Cyclades blob 2 (Naxos / Paros)
    [[25.0,37.0],[25.4,37.2],[25.6,37.0],[25.3,36.8]],
    # Thera / Santorini
    [[25.35,36.36],[25.5,36.5],[25.55,36.35],[25.4,36.3]],
    # Anatolia (W)
    [[26.0,40.5],[27.5,40.5],[29.5,40.0],[30.0,39.0],[29.0,37.5],[27.5,36.7],[26.5,37.8],[26.3,39.0]],
    # Samothrace
    [[25.4,40.45],[25.65,40.55],[25.65,40.4],[25.45,40.4]],
    # Lemnos
    [[25.1,39.85],[25.4,39.95],[25.4,39.8],[25.1,39.8]],
    # Lesbos
    [[26.1,39.4],[26.6,39.4],[26.6,39.0],[26.1,39.0]],
    # Rhodes
    [[27.7,36.45],[28.25,36.45],[28.3,36.0],[27.8,35.9]],
    # Karpathos
    [[27.0,35.7],[27.25,35.7],[27.25,35.4],[27.0,35.4]],
    # Kythera
    [[22.95,36.30],[23.10,36.35],[23.15,36.20],[22.97,36.18]],
    # Cyprus would be ~32-34, beyond bounds - skip
]

LAND_LIST_JS = json.dumps(LAND_POLYS)

MAP_JS = r"""
// ----- projection -----
const W = 1000, H = 760, PAD = 30;
function project(lon, lat) {
  const lonMin = DATA.bounds.lon_min, lonMax = DATA.bounds.lon_max;
  const latMin = DATA.bounds.lat_min, latMax = DATA.bounds.lat_max;
  function mercY(l){ return Math.log(Math.tan(Math.PI/4 + l*Math.PI/360)); }
  const my0 = mercY(latMin), my1 = mercY(latMax);
  const x = PAD + (W - 2*PAD) * (lon - lonMin) / (lonMax - lonMin);
  const y = H - PAD - (H - 2*PAD) * (mercY(lat) - my0) / (my1 - my0);
  return [x, y];
}

// ----- draw landmasses -----
const LAND = __LAND__;
const landG = document.getElementById('land');
LAND.forEach(poly => {
  const pts = poly.map(([lo,la]) => project(lo, la).join(',')).join(' ');
  const el = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
  el.setAttribute('points', pts);
  el.setAttribute('class', 'land');
  landG.appendChild(el);
});

// ----- graticule -----
const grat = document.getElementById('grat');
for (let lon = Math.ceil(DATA.bounds.lon_min); lon <= DATA.bounds.lon_max; lon += 2) {
  const [x0,y0] = project(lon, DATA.bounds.lat_min);
  const [x1,y1] = project(lon, DATA.bounds.lat_max);
  const ln = document.createElementNS('http://www.w3.org/2000/svg','line');
  ln.setAttribute('x1', x0); ln.setAttribute('y1', y0);
  ln.setAttribute('x2', x1); ln.setAttribute('y2', y1);
  ln.setAttribute('class','grat');
  grat.appendChild(ln);
}
for (let lat = Math.ceil(DATA.bounds.lat_min); lat <= DATA.bounds.lat_max; lat += 2) {
  const [x0,y0] = project(DATA.bounds.lon_min, lat);
  const [x1,y1] = project(DATA.bounds.lon_max, lat);
  const ln = document.createElementNS('http://www.w3.org/2000/svg','line');
  ln.setAttribute('x1', x0); ln.setAttribute('y1', y0);
  ln.setAttribute('x2', x1); ln.setAttribute('y2', y1);
  ln.setAttribute('class','grat');
  grat.appendChild(ln);
}

// ----- routes -----
const routesG = document.getElementById('routes');
const siteByName = {};
DATA.sites.forEach(s => { siteByName[s.name] = s; });
DATA.routes.forEach(r => {
  const a = siteByName[r.from], b = siteByName[r.to];
  if (!a || !b) return;
  const [x0,y0] = project(a.lon, a.lat);
  const [x1,y1] = project(b.lon, b.lat);
  // curve via control point bowed toward sea
  const mx = (x0+x1)/2, my = (y0+y1)/2 - 40;
  const path = document.createElementNS('http://www.w3.org/2000/svg','path');
  path.setAttribute('class','route');
  path.setAttribute('d', `M ${x0} ${y0} Q ${mx} ${my} ${x1} ${y1}`);
  routesG.appendChild(path);
});

// ----- dots -----
const dotsG = document.getElementById('dots');
const labelsG = document.getElementById('labels');
const tooltip = document.getElementById('tt');
function radiusForCount(n) { return 3 + Math.sqrt(n) * 1.4; }

function renderDots(filterFn) {
  dotsG.innerHTML = '';
  labelsG.innerHTML = '';
  DATA.sites.forEach(s => {
    if (filterFn && !filterFn(s)) return;
    const [x,y] = project(s.lon, s.lat);
    const c = document.createElementNS('http://www.w3.org/2000/svg','circle');
    c.setAttribute('cx', x); c.setAttribute('cy', y);
    c.setAttribute('r', radiusForCount(s.count));
    c.setAttribute('fill', DATA.site_colors[s.kind] || '#888');
    c.setAttribute('class','site'); c.setAttribute('data-site', s.name);
    c.addEventListener('click', () => selectSite(s.name));
    c.addEventListener('mouseenter', e => {
      tooltip.textContent = `${s.name} (${s.count})`;
      tooltip.style.left = (e.pageX + 8) + 'px';
      tooltip.style.top  = (e.pageY + 8) + 'px';
      tooltip.style.opacity = 1;
    });
    c.addEventListener('mousemove', e => {
      tooltip.style.left = (e.pageX + 8) + 'px';
      tooltip.style.top  = (e.pageY + 8) + 'px';
    });
    c.addEventListener('mouseleave', () => { tooltip.style.opacity = 0; });
    dotsG.appendChild(c);
    if (s.count >= 16 || s.kind === 'overseas') {
      const t = document.createElementNS('http://www.w3.org/2000/svg','text');
      t.setAttribute('x', x + radiusForCount(s.count) + 2);
      t.setAttribute('y', y + 3);
      t.setAttribute('class','lab');
      t.textContent = s.name;
      labelsG.appendChild(t);
    }
  });
}

function selectSite(name) {
  const s = siteByName[name];
  if (!s) return;
  document.querySelectorAll('circle.site').forEach(c => c.classList.remove('selected'));
  const me = document.querySelector(`circle.site[data-site="${CSS.escape(name)}"]`);
  if (me) me.classList.add('selected');
  const sb = document.getElementById('sidebar');
  let html = `<div class="panel">
    <h2>${esc(s.name)} <small style="color:#888;font-weight:normal">(${s.count})</small></h2>
    <table>
      <tr><td class="k">Type</td><td>${esc(s.kind)}</td></tr>
      <tr><td class="k">Lat / Lon</td><td>${s.lat.toFixed(3)}, ${s.lon.toFixed(3)}</td></tr>
      <tr><td class="k">Inscriptions</td><td>${s.count} (${s.ids_total} indexed)</td></tr>
    </table>
  </div>`;
  if (s.periods.length) {
    html += `<div class="panel"><h3>Periods</h3>` +
      s.periods.map(([p,c]) => `<span class="pill">${esc(p)} &times; ${c}</span>`).join(' ') +
      `</div>`;
  }
  if (s.supports.length) {
    html += `<div class="panel"><h3>Supports</h3>` +
      s.supports.map(([t,c]) => `<span class="pill">${esc(t)} &times; ${c}</span>`).join(' ') +
      `</div>`;
  }
  if (s.scribes.length) {
    html += `<div class="panel"><h3>Scribal hands</h3>` +
      s.scribes.map(([t,c]) => `<span class="pill">${esc(t)} (${c})</span>`).join(' ') +
      `</div>`;
  }
  if (s.commodities.length) {
    html += `<div class="panel"><h3>Commodities</h3>` +
      s.commodities.map(([t,c]) => `<span class="pill">${esc(t)} &middot; ${c}</span>`).join(' ') +
      `</div>`;
  }
  if (s.top_vocab.length) {
    html += `<div class="panel"><h3>Top vocabulary</h3><div class="vocab">` +
      s.top_vocab.map(([w,c]) => `<span class="pill">${esc(w)} &middot; ${c}</span>`).join(' ') +
      `</div></div>`;
  }
  if (s.ids.length) {
    const lim = s.ids.slice(0,80);
    html += `<div class="panel"><h3>Inscription IDs (${lim.length}${s.ids_total>lim.length?' of '+s.ids_total:''})</h3><div class="vocab">` +
      lim.map(id => `<a href="inscription_browser.html?id=${encodeURIComponent(id)}">${esc(id)}</a>`).join(' ') +
      `</div></div>`;
  }
  sb.innerHTML = html;
}

function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
                  .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

// ----- filters -----
const fp = document.getElementById('f-period');
DATA.periods.forEach(p => { const o=document.createElement('option'); o.value=p; o.text=p; fp.appendChild(o); });
const fs = document.getElementById('f-support');
DATA.supports.forEach(p => { const o=document.createElement('option'); o.value=p; o.text=p; fs.appendChild(o); });
const fc = document.getElementById('f-com');
DATA.commodities.forEach(p => { const o=document.createElement('option'); o.value=p; o.text=p; fc.appendChild(o); });

function applyFilter() {
  const period  = fp.value;
  const support = fs.value;
  const com     = fc.value;
  const minN    = parseInt(document.getElementById('f-min').value || '1', 10);
  renderDots(s => {
    if (s.count < minN) return false;
    if (period && !s.periods.some(([p]) => p === period)) return false;
    if (support && !s.supports.some(([p]) => p === support)) return false;
    if (com && !s.commodities.some(([p]) => p === com)) return false;
    return true;
  });
}
fp.addEventListener('change', applyFilter);
fs.addEventListener('change', applyFilter);
fc.addEventListener('change', applyFilter);
document.getElementById('f-min').addEventListener('input', applyFilter);
document.getElementById('reset').addEventListener('click', () => {
  fp.value=''; fs.value=''; fc.value='';
  document.getElementById('f-min').value='1';
  applyFilter();
});

renderDots();
"""

map_js_filled = MAP_JS.replace("__LAND__", LAND_LIST_JS)
map_html_filled = (
    map_html.replace("__COMMON_CSS__", COMMON_CSS)
            .replace("__DATA__", json.dumps(map_payload, ensure_ascii=False))
            .replace("__JS__", map_js_filled)
)
write_html(OUT_DIR / "interactive_map.html", map_html_filled)


# -----------------------------------------------------------------------
# 2. interactive_timeline.html
# -----------------------------------------------------------------------
print("Building interactive_timeline.html ...")

# Per-50-year bins for Linear A period
bin_size = 50
bin_start = -2150
bin_end   = -1100
bins = list(range(bin_start, bin_end + bin_size, bin_size))

# inscriptions per bin: spread over period
period_to_count = {p: len(period_idx.get(p, [])) for p in PERIOD_DATES}

bin_counts: dict[int, int] = {b: 0 for b in bins[:-1]}
for p, count in period_to_count.items():
    pmin, pmax = PERIOD_DATES[p]
    if pmin is None:
        continue
    span = max(pmax - pmin, bin_size)
    nbin = max(1, span // bin_size)
    per_bin = count / nbin
    for b in bins[:-1]:
        if pmin <= b < pmax:
            bin_counts[b] += per_bin

# Per-period inscription samples
period_samples = {}
for p, ids in period_idx.items():
    period_samples[p] = sorted(ids)[:60]

timeline_payload = {
    "bars":   PERIOD_BARS,
    "events": EVENTS,
    "bins":   [{"start": b, "end": b + bin_size, "count": round(bin_counts[b], 1)} for b in bins[:-1]],
    "periods": [
        {
            "key": p,
            "start": PERIOD_DATES[p][0],
            "end":   PERIOD_DATES[p][1],
            "count": period_to_count.get(p, 0),
            "samples": period_samples.get(p, []),
        }
        for p in PERIOD_DATES if p in period_idx
    ],
    "min": -2200, "max": -1000,
}

timeline_html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear A - Chronological Timeline</title>
<style>
__COMMON_CSS__
.tlwrap { padding: 14px 22px; background: #fffaf0; border-bottom: 1px solid #d6cba8; }
svg.tl { width: 100%; height: 380px; display: block; }
svg.tl .axis { stroke: #5b3a18; stroke-width: 1; }
svg.tl .gridx { stroke: #d6cba8; stroke-width: 0.5; }
svg.tl .ticklab { font-size: 10px; fill: #5b3a18; }
svg.tl .barlab { font-size: 11px; fill: #fff; font-weight: 600; }
svg.tl .barlab2 { font-size: 11px; fill: #5b3a18; font-weight: 600; }
svg.tl .ev { stroke: #cc3333; stroke-width: 1; stroke-dasharray: 3 2; }
svg.tl .evlab { font-size: 10px; fill: #cc3333; }
svg.tl .bin { fill: #b8860b; opacity: 0.55; }
svg.tl .bin:hover { opacity: 0.9; }
svg.tl .pbar { cursor: pointer; }
.detail { padding: 10px 22px; background: #fffaf0; }
.detail h3 { margin: 0 0 6px; font-size: 14px; color: #5b3a18; }
.detail .ids a { font-family: 'Cascadia Mono', Consolas, monospace; font-size: 11px; padding: 1px 6px; margin: 2px; display: inline-block; background: #ece4d3; color: #5b3a18; text-decoration: none; border-radius: 4px; }
.detail .ids a:hover { background: #b8860b; color: #fff; }
</style>
</head>
<body>
<header>
  <h1>Linear A - Chronological Timeline 2100&ndash;1100 BCE</h1>
  <div class="crumb">click a period bar to see inscriptions in that period</div>
</header>
<nav class="tools">
  <a href="interactive_map.html">Map</a>
  <a href="interactive_timeline.html">Timeline</a>
  <a href="inscription_browser.html">Inscriptions</a>
  <a href="commodity_explorer.html">Commodities</a>
</nav>
<div class="tlwrap">
  <svg class="tl" id="tl" viewBox="0 0 1100 380" preserveAspectRatio="xMidYMid meet"></svg>
</div>
<div class="detail" id="detail">
  <h3>Period detail</h3>
  <p style="font-size:12px;color:#777;margin:0">Click a colored bar above to load inscriptions of that period.</p>
</div>
<footer>Generated by build_geo_chronology_viz.py</footer>
<script>
const DATA = __DATA__;
__JS__
</script>
</body>
</html>
"""

TIMELINE_JS = r"""
const SVG_W = 1100, SVG_H = 380;
const M = { left: 70, right: 30, top: 30, bottom: 60 };
const xMin = DATA.min, xMax = DATA.max;
function xs(t) { return M.left + (SVG_W - M.left - M.right) * (t - xMin) / (xMax - xMin); }

const svg = document.getElementById('tl');
function el(tag, attrs, text) {
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k,v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text != null) e.textContent = text;
  return e;
}

// ----- axis -----
const baseY = SVG_H - M.bottom;
const ax = el('line', {class:'axis', x1:M.left, y1:baseY, x2:SVG_W-M.right, y2:baseY});
svg.appendChild(ax);
for (let t = -2100; t <= -1100; t += 100) {
  const x = xs(t);
  svg.appendChild(el('line',{class:'gridx', x1:x, y1:M.top, x2:x, y2:baseY}));
  const lab = (-t) + ' BCE';
  svg.appendChild(el('text',{class:'ticklab', x:x, y:baseY+14, 'text-anchor':'middle'}, lab));
}

// ----- per-50-yr bin histogram (above axis) -----
const maxBin = Math.max(1, ...DATA.bins.map(b => b.count));
const binMaxH = 80;
DATA.bins.forEach(b => {
  const x0 = xs(b.start), x1 = xs(b.end);
  const h  = (b.count / maxBin) * binMaxH;
  const r = el('rect',{class:'bin', x:x0+0.5, y:baseY-h, width:Math.max(0,x1-x0-1), height:h});
  r.appendChild(el('title',{},`${-b.start}-${-b.end} BCE: ~${b.count} inscriptions`));
  svg.appendChild(r);
});

// ----- bars (period rows) -----
const ROW_H = 26, ROW_GAP = 8;
DATA.bars.forEach((bar, i) => {
  if (bar.start == null || bar.end == null) return;
  const x0 = xs(bar.start), x1 = xs(bar.end);
  const y = M.top + i * (ROW_H + ROW_GAP);
  const r = el('rect',{class:'pbar', x:x0, y:y, width:x1-x0, height:ROW_H,
                       fill:bar.color, rx:4, ry:4, opacity:0.85});
  r.appendChild(el('title',{},`${bar.label}: ${-bar.start} to ${-bar.end} BCE`));
  svg.appendChild(r);
  svg.appendChild(el('text',{class:'barlab', x:x0+8, y:y+ROW_H*0.65}, bar.label));
});

// ----- detailed sub-period bars (clickable) -----
const subY = M.top + DATA.bars.length * (ROW_H + ROW_GAP) + 6;
DATA.periods.forEach((p, i) => {
  if (p.start == null) return;
  const x0 = xs(p.start), x1 = xs(p.end);
  const y = subY + Math.floor(i/3)*16;
  const w = Math.max(2, x1-x0);
  const r = el('rect',{class:'pbar', x:x0, y:y, width:w, height:12,
                       fill:'#5b3a18', opacity:0.55, rx:2, ry:2,
                       'data-key':p.key});
  r.appendChild(el('title',{},`${p.key} (${p.count} inscriptions)`));
  r.addEventListener('click', () => showPeriod(p.key));
  r.addEventListener('mouseenter', () => r.setAttribute('opacity','0.9'));
  r.addEventListener('mouseleave', () => r.setAttribute('opacity','0.55'));
  svg.appendChild(r);
  if (w > 26) svg.appendChild(el('text',{class:'barlab', x:x0+3, y:y+10}, p.key));
});

// ----- events -----
DATA.events.forEach(ev => {
  const x = xs(ev.date);
  svg.appendChild(el('line',{class:'ev', x1:x, y1:M.top-4, x2:x, y2:baseY,
                             stroke:ev.color}));
  svg.appendChild(el('text',{class:'evlab', x:x, y:M.top-8, 'text-anchor':'middle',
                             fill:ev.color}, `${ev.label} (${-ev.date})`));
});

// ----- y-axis label for histogram -----
svg.appendChild(el('text',{class:'ticklab', x:M.left-6, y:baseY-binMaxH/2,
                           transform:`rotate(-90 ${M.left-12} ${baseY-binMaxH/2})`,
                           'text-anchor':'middle'},
                  'inscriptions per 50yr'));

// ----- click handler -----
function showPeriod(key) {
  const p = DATA.periods.find(x => x.key === key);
  if (!p) return;
  const det = document.getElementById('detail');
  let html = `<h3>${esc(p.key)} (${-p.start} to ${-p.end} BCE) &middot; ${p.count} inscriptions</h3>`;
  html += `<div class="ids">`;
  html += p.samples.slice(0,80).map(id =>
    `<a href="inscription_browser.html?id=${encodeURIComponent(id)}">${esc(id)}</a>`
  ).join(' ');
  if (p.count > p.samples.length) {
    html += ` <span style="color:#888;font-size:11px">(+${p.count - p.samples.length} more)</span>`;
  }
  html += `</div>`;
  det.innerHTML = html;
}

function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
                  .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}
"""

timeline_html_filled = (
    timeline_html.replace("__COMMON_CSS__", COMMON_CSS)
                 .replace("__DATA__", json.dumps(timeline_payload, ensure_ascii=False))
                 .replace("__JS__", TIMELINE_JS)
)
write_html(OUT_DIR / "interactive_timeline.html", timeline_html_filled)


# -----------------------------------------------------------------------
# 3. inscription_browser.html
# -----------------------------------------------------------------------
print("Building inscription_browser.html ...")

# Compact records for inline payload
ins_compact = []
# Pre-build glossary lookups so the browser can show short hints
GLOSS = {
    "KU-RO":            "total / sum (cf. Hattic kuruh, Hurr. kuru)",
    "PO-TO-KU-RO":      "grand total",
    "KI-RO":            "deficit / owed",
    "TA-NA-I-*301-TI":  "libation formula 'gives'",
    "JA-SA-SA-RA-ME":   "ritual epithet 'Lady'?",
    "U-NA-KA-NA-SI":    "libation formula 'this dedication'",
    "I-NA-JA-PA-QA":    "libation formula 'in offering'",
    "JA-DI-KI-TU":      "Mt. Dikte / dedicatory phrase",
    "A-TA-I-*301-WA-JA":"divine epithet (Iouktas)",
    "JA-PA-TI-TI":      "ritual marker",
    "TA-NU-MU-TI":      "ritual marker",
    "RE-I-KE":          "personal name (Psykhro libation)",
    "SI-MA":            "marker / sign",
    "I-DA":             "Mt. Ida / 'idol'?",
    "DA-MA":            "domos / household",
    "RA":               "particle / ending",
}

for r in records:
    ins_compact.append({
        "id":       r["id"],
        "site":     r["site"],
        "support":  r["support"],
        "scribe":   r["scribe"],
        "period":   r["period"],
        "context":  r["context"],
        "findspot": r["findspot"][:140],
        "tw":       r["translit"],
        "n":        r["n_words"],
        "lib":      r["libation"],
        "k":        r["kuro"],
        "t":        r["total"],
    })

browser_payload = {
    "ins": ins_compact,
    "sites":    sorted(site_idx.keys()),
    "supports": sorted(support_idx.keys()),
    "periods":  sorted(period_idx.keys()),
    "scribes":  sorted(scribe_idx.keys()),
    "gloss":    GLOSS,
    "stats":    stats,
}

browser_html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear A - Inscription Browser</title>
<style>
__COMMON_CSS__
.layout { display: grid; grid-template-columns: 380px 1fr; min-height: calc(100vh - 140px); }
@media (max-width: 900px) { .layout { grid-template-columns: 1fr; } }
.list {
  border-right: 1px solid #d6cba8; overflow-y: auto; max-height: calc(100vh - 200px);
  background: #fffaf0;
}
.list table { width: 100%; border-collapse: collapse; font-size: 12px; }
.list th, .list td { text-align: left; padding: 4px 8px; border-bottom: 1px solid #ece4d3; }
.list th { position: sticky; top: 0; background: #ece4d3; color: #5b3a18; font-weight: 600; }
.list tr.row { cursor: pointer; }
.list tr.row:hover { background: #fff3bf; }
.list tr.row.active { background: #b8860b; color: #fff; }
.list .badge { display: inline-block; padding: 0 5px; font-size: 10px; border-radius: 3px; background: #cc3333; color: #fff; margin-right: 2px; }
.list .badge.b { background: #3b6e8f; }
.list .badge.k { background: #5b3a18; }
.detail-pane { padding: 14px 22px; overflow-y: auto; max-height: calc(100vh - 200px); background: #fffaf0; }
.detail-pane h2 { margin: 0 0 8px; font-size: 18px; color: #5b3a18; }
.detail-pane table.meta { font-size: 12px; border-collapse: collapse; }
.detail-pane table.meta td { padding: 2px 8px; vertical-align: top; }
.detail-pane table.meta td.k { color: #777; width: 110px; }
.detail-pane .panel { margin: 12px 0; padding: 10px; background: #fff; border: 1px solid #ece4d3; border-radius: 6px; }
.detail-pane .word {
  display: inline-block; padding: 2px 8px; margin: 2px;
  background: #ece4d3; color: #5b3a18; font-family: 'Cascadia Mono', Consolas, monospace;
  font-size: 12px; border-radius: 4px;
}
.detail-pane .word.gloss { background: #fff3bf; border: 1px solid #b8860b; cursor: help; }
.detail-pane .word.kuro  { background: #b8860b; color: #fff; }
.detail-pane .word.lib   { background: #cc3333; color: #fff; }
.detail-pane .nl { display: block; height: 4px; }
.count { padding: 6px 22px; font-size: 12px; color: #777; background: #fffaf0; border-bottom: 1px solid #d6cba8; }
.controls input { width: 130px; }
</style>
</head>
<body>
<header>
  <h1>Linear A - Inscription Browser</h1>
  <div class="crumb">1,721 inscriptions &middot; 53 sites &middot; click a row for full detail</div>
</header>
<nav class="tools">
  <a href="interactive_map.html">Map</a>
  <a href="interactive_timeline.html">Timeline</a>
  <a href="inscription_browser.html">Inscriptions</a>
  <a href="commodity_explorer.html">Commodities</a>
</nav>
<div class="controls">
  <input id="q" type="text" placeholder="search transliteration..." />
  <label>Site <select id="f-site"><option value="">all</option></select></label>
  <label>Support <select id="f-sup"><option value="">all</option></select></label>
  <label>Period <select id="f-per"><option value="">all</option></select></label>
  <label><input type="checkbox" id="f-lib"> libation formula</label>
  <label><input type="checkbox" id="f-kuro"> KU-RO</label>
  <button id="reset">reset</button>
</div>
<div class="count" id="count"></div>
<div class="layout">
  <div class="list">
    <table id="tbl">
      <thead><tr><th>ID</th><th>Site</th><th>Sup.</th><th>Per.</th><th>n</th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </div>
  <div class="detail-pane" id="detail">
    <h2>Pick an inscription</h2>
    <p style="font-size:12px;color:#777">Use the filters or search to narrow the list, then click any row to see its full transliteration, translation, period, scribal hand and findspot.</p>
  </div>
</div>
<footer>Generated by build_geo_chronology_viz.py</footer>
<script>
const DATA = __DATA__;
__JS__
</script>
</body>
</html>
"""

BROWSER_JS = r"""
const fs = document.getElementById('f-site');
DATA.sites.forEach(s => { const o=document.createElement('option'); o.value=s; o.text=s; fs.appendChild(o); });
const fp = document.getElementById('f-per');
DATA.periods.forEach(s => { const o=document.createElement('option'); o.value=s; o.text=s; fp.appendChild(o); });
const fu = document.getElementById('f-sup');
DATA.supports.forEach(s => { const o=document.createElement('option'); o.value=s; o.text=s; fu.appendChild(o); });

const tbody = document.getElementById('rows');
const counter = document.getElementById('count');

function applyFilter() {
  const q     = (document.getElementById('q').value||'').trim().toUpperCase();
  const site  = fs.value;
  const sup   = fu.value;
  const per   = fp.value;
  const onlyLib  = document.getElementById('f-lib').checked;
  const onlyKuro = document.getElementById('f-kuro').checked;

  let n = 0;
  const out = [];
  DATA.ins.forEach(r => {
    if (site && r.site !== site) return;
    if (sup && r.support !== sup) return;
    if (per && r.period !== per) return;
    if (onlyLib  && !r.lib) return;
    if (onlyKuro && !r.k)   return;
    if (q) {
      const j = r.tw.join(' ').toUpperCase() + ' ' + r.id.toUpperCase();
      if (j.indexOf(q) < 0) return;
    }
    n++;
    if (out.length < 800) out.push(r);
  });
  counter.textContent = `${n.toLocaleString()} matching inscriptions${n>800?' (showing first 800)':''}`;
  tbody.innerHTML = out.map(r => {
    const flags = [];
    if (r.lib) flags.push('<span class="badge">L</span>');
    if (r.k)   flags.push('<span class="badge b">K</span>');
    return `<tr class="row" data-id="${esc(r.id)}">
      <td>${esc(r.id)} ${flags.join('')}</td>
      <td>${esc(r.site)}</td>
      <td>${esc(r.support)}</td>
      <td>${esc(r.period)}</td>
      <td>${r.n}</td>
    </tr>`;
  }).join('');
  document.querySelectorAll('tr.row').forEach(tr => {
    tr.addEventListener('click', () => loadDetail(tr.getAttribute('data-id')));
  });
}

function loadDetail(id) {
  const r = DATA.ins.find(x => x.id === id);
  if (!r) return;
  document.querySelectorAll('tr.row').forEach(tr => tr.classList.remove('active'));
  const sel = document.querySelector(`tr.row[data-id="${CSS.escape(id)}"]`);
  if (sel) sel.classList.add('active');

  const det = document.getElementById('detail');
  let html = `<h2>${esc(r.id)}</h2>
    <table class="meta">
      <tr><td class="k">Site</td><td>${esc(r.site)}</td></tr>
      <tr><td class="k">Support</td><td>${esc(r.support)}</td></tr>
      <tr><td class="k">Scribe</td><td>${esc(r.scribe)}</td></tr>
      <tr><td class="k">Context</td><td>${esc(r.context)} (${esc(r.period)})</td></tr>
      <tr><td class="k">Findspot</td><td>${esc(r.findspot||'-')}</td></tr>
      <tr><td class="k">Tokens</td><td>${r.n}</td></tr>
    </table>`;
  html += `<div class="panel"><h3 style="margin:0 0 6px;font-size:12px;color:#5b3a18">Transliteration</h3>`;
  html += r.tw.map(w => {
    if (w === '\n') return '<span class="nl"></span>';
    let cls = 'word';
    if (w === 'KU-RO' || w === 'PO-TO-KU-RO' || w === 'KI-RO') cls += ' kuro';
    if (DATA.gloss[w]) cls += ' gloss';
    if (['TA-NA-I-*301-TI','JA-SA-SA-RA-ME','U-NA-KA-NA-SI','I-NA-JA-PA-QA','JA-DI-KI-TU','A-TA-I-*301-WA-JA'].includes(w))
      cls += ' lib';
    const t = DATA.gloss[w] ? ` title="${esc(DATA.gloss[w])}"` : '';
    return `<span class="${cls}"${t}>${esc(w)}</span>`;
  }).join(' ');
  html += `</div>`;

  // glossed words list
  const seen = new Set();
  const glosses = r.tw.filter(w => DATA.gloss[w] && !seen.has(w) && (seen.add(w), true));
  if (glosses.length) {
    html += `<div class="panel"><h3 style="margin:0 0 6px;font-size:12px;color:#5b3a18">Glossary lookups</h3>`;
    html += glosses.map(w => `<div><b>${esc(w)}</b> &mdash; ${esc(DATA.gloss[w])}</div>`).join('');
    html += `</div>`;
  }

  html += `<div class="panel" style="font-size:11px;color:#777">Filter the corpus by this inscription's attributes:
    <a href="#" data-flt="site" data-val="${esc(r.site)}">site=${esc(r.site)}</a> &middot;
    <a href="#" data-flt="support" data-val="${esc(r.support)}">support=${esc(r.support)}</a> &middot;
    <a href="#" data-flt="period" data-val="${esc(r.period)}">period=${esc(r.period)}</a>
  </div>`;
  det.innerHTML = html;

  det.querySelectorAll('a[data-flt]').forEach(a => {
    a.addEventListener('click', e => {
      e.preventDefault();
      const f = a.getAttribute('data-flt'), v = a.getAttribute('data-val');
      if (f === 'site') fs.value = v;
      if (f === 'support') fu.value = v;
      if (f === 'period') fp.value = v;
      applyFilter();
    });
  });
}

['q','f-site','f-sup','f-per','f-lib','f-kuro'].forEach(id => {
  document.getElementById(id).addEventListener('input', applyFilter);
  document.getElementById(id).addEventListener('change', applyFilter);
});
document.getElementById('reset').addEventListener('click', () => {
  document.getElementById('q').value = '';
  fs.value=''; fu.value=''; fp.value='';
  document.getElementById('f-lib').checked=false;
  document.getElementById('f-kuro').checked=false;
  applyFilter();
});

function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
                  .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

// initial render
applyFilter();

// allow ?id=... deep link
const params = new URLSearchParams(window.location.search);
const presetId = params.get('id');
if (presetId) {
  loadDetail(presetId);
  const r = DATA.ins.find(x => x.id === presetId);
  if (r) {
    fs.value = r.site;
    applyFilter();
    setTimeout(() => loadDetail(presetId), 80);
  }
}
"""

browser_html_filled = (
    browser_html.replace("__COMMON_CSS__", COMMON_CSS)
                .replace("__DATA__", json.dumps(browser_payload, ensure_ascii=False))
                .replace("__JS__", BROWSER_JS)
)
write_html(OUT_DIR / "inscription_browser.html", browser_html_filled)


# -----------------------------------------------------------------------
# 4. commodity_explorer.html
# -----------------------------------------------------------------------
print("Building commodity_explorer.html ...")

# build site -> commodity counts (already in site_commodity)
all_coms: Counter = Counter()
for s, d in site_commodity.items():
    for c, n in d.items():
        all_coms[c] += n

# Recipients - we approximate "recipients" as the common content words that
# co-occur with each commodity in the same inscription (top 5 each).
# This avoids having to invent a non-existent third dimension.
def commodity_recipients(com: str, top: int = 6) -> list[tuple[str, int]]:
    ids = logogram_idx.get(com, [])
    word_count: Counter = Counter()
    for iid in ids:
        rec = inscriptions_raw.get(iid)
        if not rec:
            continue
        for w in (rec.get("transliteratedWords") or []):
            if w == com or w.isdigit() or w in ("\n", ""):
                continue
            if len(w) <= 1:
                continue
            word_count[w] += 1
    return word_count.most_common(top)


# Sankey layout: 3 columns
# Col 1 = sites (top N by total commodity volume)
# Col 2 = commodities (top M)
# Col 3 = recipients (top K co-occurring words per commodity)
TOP_COMS = [c for c, _ in all_coms.most_common(20)]
TOP_SITES = sorted(site_commodity.keys(),
                   key=lambda s: -sum(site_commodity[s].values()))[:14]

flows_a = []  # site -> commodity
for s in TOP_SITES:
    for c, n in site_commodity[s].items():
        if c in TOP_COMS:
            flows_a.append({"src": s, "dst": c, "v": n})

flows_b = []  # commodity -> recipient
recipients_set: set[str] = set()
for c in TOP_COMS:
    for w, n in commodity_recipients(c, top=6):
        flows_b.append({"src": c, "dst": w, "v": n})
        recipients_set.add(w)
TOP_RECIPS = sorted(recipients_set,
                    key=lambda w: -sum(f["v"] for f in flows_b if f["dst"] == w))[:24]
flows_b = [f for f in flows_b if f["dst"] in TOP_RECIPS]

# also: per-commodity inscription list
com_inscr: dict[str, list[str]] = {}
for c in TOP_COMS:
    com_inscr[c] = sorted(logogram_idx.get(c, []))[:80]

commodity_payload = {
    "sites":      TOP_SITES,
    "commodities":TOP_COMS,
    "recipients": TOP_RECIPS,
    "flows_a":    flows_a,
    "flows_b":    flows_b,
    "com_total":  {c: all_coms[c] for c in TOP_COMS},
    "com_inscr":  com_inscr,
    "all_com_total": dict(all_coms),
}

commodity_html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Linear A - Commodity Flow</title>
<style>
__COMMON_CSS__
.layout { display: grid; grid-template-columns: 1fr 360px; min-height: calc(100vh - 140px); }
@media (max-width: 900px) { .layout { grid-template-columns: 1fr; } }
.svgwrap { background: #fffaf0; padding: 0; overflow-x: auto; }
svg.sk { width: 100%; min-height: 700px; display: block; background: #fffaf0; }
svg.sk text { font-size: 11px; fill: #2b2b2b; font-family: Helvetica, Arial, sans-serif; }
svg.sk text.title { font-size: 12px; font-weight: 600; fill: #5b3a18; }
svg.sk rect.node { stroke: #5b3a18; stroke-width: 0.6; cursor: pointer; }
svg.sk rect.node:hover { stroke-width: 2; }
svg.sk path.flow { fill: none; opacity: 0.4; }
svg.sk path.flow:hover { opacity: 0.8; }
svg.sk path.flow.muted { opacity: 0.07; }
.sidebar { background: #fffaf0; border-left: 1px solid #d6cba8; overflow-y: auto; max-height: calc(100vh - 140px); }
.sidebar .panel { padding: 10px 14px; border-bottom: 1px solid #ece4d3; }
.sidebar h2 { margin: 14px 14px 6px; font-size: 16px; color: #5b3a18; }
.sidebar h3 { margin: 8px 14px 4px; font-size: 11px; color: #5b3a18; text-transform: uppercase; }
.sidebar .pill { display: inline-block; padding: 2px 8px; font-size: 11px; background: #ece4d3; color: #5b3a18; border-radius: 8px; margin: 2px; }
.sidebar .pill a { color: #5b3a18; text-decoration: none; }
.legend2 { padding: 8px 22px; font-size: 11px; color: #555; background: #fffaf0; border-bottom: 1px solid #d6cba8; }
</style>
</head>
<body>
<header>
  <h1>Linear A - Commodity Flow</h1>
  <div class="crumb">sites &rarr; commodities (logograms) &rarr; co-occurring vocabulary &middot; click a node</div>
</header>
<nav class="tools">
  <a href="interactive_map.html">Map</a>
  <a href="interactive_timeline.html">Timeline</a>
  <a href="inscription_browser.html">Inscriptions</a>
  <a href="commodity_explorer.html">Commodities</a>
</nav>
<div class="legend2">
  Width of each ribbon = number of attestations.
  Sites column shows the 14 sites with greatest commodity attestation;
  commodities column shows the top 20 logograms in the corpus;
  right column shows the most-frequent words co-occurring with each commodity (proxy for "recipients" / qualifiers).
</div>
<div class="layout">
  <div class="svgwrap">
    <svg class="sk" id="sk" viewBox="0 0 1200 760" preserveAspectRatio="xMidYMid meet"></svg>
  </div>
  <aside class="sidebar" id="sb">
    <div class="panel">
      <h2>Pick a node</h2>
      <p style="font-size:12px;color:#777;margin:0">Click any rectangle in the diagram to load its details and inscription list.</p>
    </div>
  </aside>
</div>
<footer>Generated by build_geo_chronology_viz.py</footer>
<script>
const DATA = __DATA__;
__JS__
</script>
</body>
</html>
"""

COMMODITY_JS = r"""
const SVG_W = 1200, SVG_H = 760;
const COL_X = [80, 480, 880];
const NODE_W = 140, NODE_PAD = 6;
const TOP_PAD = 50, BOT_PAD = 30;
const usableH = SVG_H - TOP_PAD - BOT_PAD;

const svg = document.getElementById('sk');
function el(tag, attrs, text) {
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k,v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text != null) e.textContent = text;
  return e;
}
function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
                  .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

// node weights
function nodeWeight(name, type) {
  if (type === 'site')      return DATA.flows_a.filter(f => f.src === name).reduce((a,f)=>a+f.v, 0);
  if (type === 'commodity') return DATA.flows_a.filter(f => f.dst === name).reduce((a,f)=>a+f.v, 0)
                                + DATA.flows_b.filter(f => f.src === name).reduce((a,f)=>a+f.v, 0);
  if (type === 'recip')     return DATA.flows_b.filter(f => f.dst === name).reduce((a,f)=>a+f.v, 0);
}

const sites = DATA.sites.map(s => ({name:s, type:'site',     w:nodeWeight(s,'site')}));
const coms  = DATA.commodities.map(s => ({name:s, type:'commodity', w:nodeWeight(s,'commodity')}));
const recs  = DATA.recipients.map(s => ({name:s, type:'recip',     w:nodeWeight(s,'recip')}));

function layout(arr, x) {
  const total = arr.reduce((a,n)=>a+n.w, 0) || 1;
  let cur = TOP_PAD;
  arr.forEach((n,i) => {
    n.x = x;
    n.h = Math.max(8, (n.w / total) * (usableH - arr.length * NODE_PAD));
    n.y = cur;
    cur += n.h + NODE_PAD;
  });
}
layout(sites, COL_X[0]);
layout(coms,  COL_X[1]);
layout(recs,  COL_X[2]);

// column titles
svg.appendChild(el('text',{class:'title', x:COL_X[0]+NODE_W/2, y:30,'text-anchor':'middle'}, 'Sites'));
svg.appendChild(el('text',{class:'title', x:COL_X[1]+NODE_W/2, y:30,'text-anchor':'middle'}, 'Commodities'));
svg.appendChild(el('text',{class:'title', x:COL_X[2]+NODE_W/2, y:30,'text-anchor':'middle'}, 'Co-occurring vocabulary'));

// color map
function colorFor(name, type) {
  if (type === 'site') return '#3b6e8f';
  if (type === 'recip') return '#7a5b40';
  // commodity: by category
  if (name === 'GRA') return '#cdaa3b';        // grain
  if (name === 'OLE') return '#6b8e23';        // olive oil
  if (name === 'OLIV') return '#6b8e23';
  if (name === 'VIN') return '#8a3a3a';        // wine
  if (name === 'NI')  return '#458f7c';        // figs
  if (name === 'CYP') return '#cd853f';        // cyperus
  if (name === 'AROM') return '#a05acb';
  if (name === 'VIR') return '#aa6633';
  return '#b8860b';
}

// flows
function pathFor(x0,y0,x1,y1,h0,h1) {
  // bezier ribbon top edge
  const cx1 = x0 + (x1-x0)*0.45, cx2 = x0 + (x1-x0)*0.55;
  const top = `M ${x0} ${y0} C ${cx1} ${y0} ${cx2} ${y1} ${x1} ${y1}`;
  const bot = `L ${x1} ${y1+h1} C ${cx2} ${y1+h1} ${cx1} ${y0+h0} ${x0} ${y0+h0} Z`;
  return top + ' ' + bot;
}

const sitesByName = {}; sites.forEach(n => sitesByName[n.name] = n);
const comsByName  = {}; coms.forEach(n => comsByName[n.name]  = n);
const recsByName  = {}; recs.forEach(n => recsByName[n.name]  = n);

// for each node, track running offset of out- and in-flows
sites.forEach(n => { n.outOff = 0; });
coms.forEach(n  => { n.inOff = 0; n.outOff = 0; });
recs.forEach(n  => { n.inOff = 0; });

// site -> commodity flows
const flowsLayer = document.createElementNS('http://www.w3.org/2000/svg','g');
svg.appendChild(flowsLayer);

DATA.flows_a.forEach(f => {
  const a = sitesByName[f.src], b = comsByName[f.dst];
  if (!a || !b) return;
  const wTotalA = sites.find(n=>n.name===a.name).w || 1;
  const wTotalB = b.w || 1;
  const hA = (f.v / wTotalA) * a.h;
  const hB = (f.v / wTotalB) * b.h;
  const yA = a.y + a.outOff; a.outOff += hA;
  const yB = b.y + b.inOff;  b.inOff += hB;
  const p = el('path',{
    class:'flow', d: pathFor(a.x+NODE_W, yA, b.x, yB, hA, hB),
    fill: colorFor(b.name,'commodity'),
    'data-src': a.name, 'data-dst': b.name, 'data-tag': 'a',
  });
  p.appendChild(el('title',{},`${a.name} -> ${b.name}: ${f.v}`));
  flowsLayer.appendChild(p);
});

// commodity -> recipient flows
DATA.flows_b.forEach(f => {
  const a = comsByName[f.src], b = recsByName[f.dst];
  if (!a || !b) return;
  const wTotalA = a.w || 1;
  const wTotalB = b.w || 1;
  const hA = (f.v / wTotalA) * a.h;
  const hB = (f.v / wTotalB) * b.h;
  const yA = a.y + a.outOff; a.outOff += hA;
  const yB = b.y + b.inOff;  b.inOff += hB;
  const p = el('path',{
    class:'flow', d: pathFor(a.x+NODE_W, yA, b.x, yB, hA, hB),
    fill: colorFor(a.name,'commodity'),
    'data-src': a.name, 'data-dst': b.name, 'data-tag':'b',
  });
  p.appendChild(el('title',{},`${a.name} -> ${b.name}: ${f.v}`));
  flowsLayer.appendChild(p);
});

// nodes
function drawNodes(arr, type) {
  arr.forEach(n => {
    const r = el('rect',{
      class:'node', x:n.x, y:n.y, width:NODE_W, height:n.h,
      fill: colorFor(n.name, type),
      'data-name': n.name, 'data-type': type,
    });
    r.appendChild(el('title',{},`${n.name}: ${n.w} attestations`));
    r.addEventListener('click', () => selectNode(n.name, type));
    svg.appendChild(r);
    const tx = el('text',{
      x: type==='recip' ? n.x - 4 : n.x + NODE_W + 4,
      y: n.y + Math.min(12, n.h/2 + 4),
      'text-anchor': type==='recip' ? 'end' : 'start',
    }, `${n.name} (${n.w})`);
    svg.appendChild(tx);
  });
}
drawNodes(sites, 'site');
drawNodes(coms,  'commodity');
drawNodes(recs,  'recip');

function selectNode(name, type) {
  // highlight related flows
  document.querySelectorAll('path.flow').forEach(p => {
    let related = false;
    if (type === 'site')      related = p.getAttribute('data-src') === name;
    else if (type === 'recip') related = p.getAttribute('data-dst') === name;
    else                       related = p.getAttribute('data-src') === name || p.getAttribute('data-dst') === name;
    p.classList.toggle('muted', !related);
  });
  const sb = document.getElementById('sb');
  let html = `<div class="panel"><h2>${esc(name)} <small style="color:#888">[${type}]</small></h2>`;
  if (type === 'commodity') {
    html += `<table style="font-size:12px"><tr><td style="color:#777">Total attestations</td><td>${DATA.com_total[name]||0}</td></tr></table>`;
    html += `</div>`;
    // sites contributing
    const fs = DATA.flows_a.filter(f => f.dst === name).sort((a,b)=>b.v-a.v);
    if (fs.length) {
      html += `<div class="panel"><h3>Sites attesting</h3>` +
        fs.map(f=>`<span class="pill">${esc(f.src)} &middot; ${f.v}</span>`).join(' ') +
        `</div>`;
    }
    const fr = DATA.flows_b.filter(f => f.src === name).sort((a,b)=>b.v-a.v);
    if (fr.length) {
      html += `<div class="panel"><h3>Top co-occurring words</h3>` +
        fr.map(f=>`<span class="pill">${esc(f.dst)} &middot; ${f.v}</span>`).join(' ') +
        `</div>`;
    }
    const ids = (DATA.com_inscr[name]||[]).slice(0, 60);
    if (ids.length) {
      html += `<div class="panel"><h3>Inscriptions (sample)</h3>` +
        ids.map(id => `<a class="pill" href="inscription_browser.html?id=${encodeURIComponent(id)}">${esc(id)}</a>`).join(' ') +
        `</div>`;
    }
  } else if (type === 'site') {
    const fs = DATA.flows_a.filter(f => f.src === name).sort((a,b)=>b.v-a.v);
    html += `<table style="font-size:12px"><tr><td style="color:#777">Total commodity attestations</td><td>${fs.reduce((a,f)=>a+f.v,0)}</td></tr></table></div>`;
    if (fs.length) {
      html += `<div class="panel"><h3>Commodities at this site</h3>` +
        fs.map(f=>`<span class="pill">${esc(f.dst)} &middot; ${f.v}</span>`).join(' ') +
        `</div>`;
    }
  } else { // recipient (co-occurring word)
    const fr = DATA.flows_b.filter(f => f.dst === name).sort((a,b)=>b.v-a.v);
    html += `<table style="font-size:12px"><tr><td style="color:#777">Total commodity co-occurrences</td><td>${fr.reduce((a,f)=>a+f.v,0)}</td></tr></table></div>`;
    if (fr.length) {
      html += `<div class="panel"><h3>Commodities co-occurring with</h3>` +
        fr.map(f=>`<span class="pill">${esc(f.src)} &middot; ${f.v}</span>`).join(' ') +
        `</div>`;
    }
  }
  sb.innerHTML = html;
}
"""

commodity_html_filled = (
    commodity_html.replace("__COMMON_CSS__", COMMON_CSS)
                  .replace("__DATA__", json.dumps(commodity_payload, ensure_ascii=False))
                  .replace("__JS__", COMMODITY_JS)
)
write_html(OUT_DIR / "commodity_explorer.html", commodity_html_filled)


# -----------------------------------------------------------------------
# Summary
# -----------------------------------------------------------------------
print("\nDone.")

with RESULTS.open("w", encoding="utf-8") as f:
    f.write("Linear A - Geographic / Chronological Visualisation Suite\n")
    f.write("=========================================================\n\n")
    f.write(f"Source corpus      : {INSCRIPTIONS}\n")
    f.write(f"Indexes            : {INDEX_DIR}\n")
    f.write(f"Output directory   : {OUT_DIR}\n\n")
    f.write(f"Inscriptions       : {len(records):,}\n")
    f.write(f"Distinct sites     : {len(site_idx)}\n")
    f.write(f"Distinct supports  : {len(support_idx)}\n")
    f.write(f"Distinct scribes   : {len(scribe_idx)}\n")
    f.write(f"Distinct periods   : {len(period_idx)}\n")
    f.write(f"Distinct logograms : {len(logogram_idx)}\n\n")
    f.write("Top 12 sites by inscription count\n")
    for s, n in sorted({k: len(v) for k, v in site_idx.items()}.items(), key=lambda kv: -kv[1])[:12]:
        f.write(f"  {s:24s}  {n:5d}\n")
    f.write("\nFiles produced\n")
    for name in ("interactive_map.html", "interactive_timeline.html",
                 "inscription_browser.html", "commodity_explorer.html"):
        p = OUT_DIR / name
        f.write(f"  {p}  ({p.stat().st_size:,} bytes)\n")
    f.write("\nMap site coverage\n")
    placed = sum(1 for s in site_agg.values() if s["lat"] is not None)
    f.write(f"  {placed} of {len(site_agg)} sites have lat/lon coordinates plotted.\n")
    missing = [s for s, v in site_agg.items() if v["lat"] is None]
    if missing:
        f.write(f"  Unplotted (no coords): {', '.join(missing)}\n")
    f.write("\nTrade routes drawn\n")
    for r in TRADE_ROUTES:
        f.write(f"  {r[0]} <-> {r[1]}\n")
    f.write("\nCommodity totals (top 20)\n")
    for c, n in all_coms.most_common(20):
        f.write(f"  {c:8s}  {n:5d}\n")
    f.write("\nPeriod inscription totals\n")
    for p in sorted(period_idx.keys(),
                    key=lambda x: PERIOD_DATES.get(x, (0,0))[0] or 0):
        f.write(f"  {p:12s}  {len(period_idx[p]):5d}\n")
    f.write("\nNotes\n")
    f.write("  - All four HTML files are self-contained: no CDNs, no fetch().\n")
    f.write("  - Site coordinates use standard published locations\n")
    f.write("    (Pleiades / GeoNames / GORILA tabulae). Catch-alls 'Crete'\n")
    f.write("    and 'Unknown' are unmapped (Unknown excluded entirely).\n")
    f.write("  - Commodity explorer column 3 ('recipients') is operationalised\n")
    f.write("    as the top co-occurring transliterated tokens per logogram in\n")
    f.write("    the same inscription. This is a corpus-driven proxy, not a\n")
    f.write("    direct attestation of recipients in the texts.\n")
    f.write("  - Period bin counts are smeared evenly over each period span,\n")
    f.write("    so a period with 1310 inscriptions in 75 yr (LMIB) yields\n")
    f.write("    ~870 per 50-yr bin while one with 27 in 125 yr (MMII)\n")
    f.write("    yields ~11.\n")

print(f"Wrote summary -> {RESULTS}")
