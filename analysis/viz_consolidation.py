"""
viz_consolidation.py
====================

Consolidates the 11 interactive HTML visualisations under ``analysis/viz/``
into a single landing page (``viz/index.html``) and audits them.

Performs four jobs:

1. **Generates** ``analysis/viz/index.html`` from a manifest of all viz pages
   (description, kind, category, library) - so that adding a new viz only
   requires appending a row to ``MANIFEST`` below.
2. **Verifies self-containment**: every ``<script src=...>`` and
   ``<link rel=stylesheet href=...>`` must point either to a relative
   sibling file or be wholly absent. No remote CDNs allowed - the viz
   pages must render offline.
3. **Reports the directory size**: per-file and total size in bytes,
   plus an embedded-data heuristic (does the file include ``const DATA =``
   or a similar JSON literal so the page works without a running server).
4. **Emits a cross-link table**: a Markdown matrix indicating which viz
   page links to which siblings via its in-page ``<nav>``.

Output is appended to ``analysis/viz_consolidation_results.txt``.

Usage
-----
::

    source /d/PyEnv/312/Scripts/activate
    python analysis/viz_consolidation.py

The script is deterministic and idempotent: re-running overwrites
``viz/index.html`` and ``viz_consolidation_results.txt`` with the
current state of the directory.
"""

from __future__ import annotations

import html
import io
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # E:/OneDrive/Coding/LinA
ANALYSIS = ROOT / "analysis"
VIZ_DIR = ANALYSIS / "viz"
INDEX_HTML = VIZ_DIR / "index.html"
RESULTS_TXT = ANALYSIS / "viz_consolidation_results.txt"

# ---------------------------------------------------------------------------
# Manifest of every viz page we own. Order is the index-page presentation
# order. ``file`` must exist under ``VIZ_DIR``; the script will fail loudly
# if it doesn't.
# ---------------------------------------------------------------------------

MANIFEST: list[dict[str, str]] = [
    # --- Round-32 geo / chronology / browser tools (build_geo_chronology_viz.py)
    {
        "file": "interactive_map.html",
        "title": "Interactive geographic map",
        "category": "Geography",
        "kind": "Map",
        "library": "Hand-rolled SVG",
        "description": (
            "53 sites across Crete and the eastern Mediterranean, rendered on a "
            "stylised SVG basemap. Click any dot to inspect that site's "
            "inscription count, top vocabulary, and supports. Filter by period, "
            "support, commodity logogram, or minimum inscription count."
        ),
    },
    {
        "file": "interactive_timeline.html",
        "title": "Interactive chronological timeline",
        "category": "Chronology",
        "kind": "Timeline",
        "library": "Hand-rolled SVG",
        "description": (
            "2100-1100 BCE timeline with the four script bands (Cretan "
            "Hieroglyphic, Linear A, Linear B, Eteocretan) and major events "
            "(Thera eruption, MMIIB and LMIB destructions, LBA collapse). "
            "Click a period bar to see the inscriptions attributed to that "
            "period."
        ),
    },
    {
        "file": "inscription_browser.html",
        "title": "Inscription browser",
        "category": "Corpus",
        "kind": "Table",
        "library": "Plain JS",
        "description": (
            "All 1,721 inscriptions in a sortable, filterable table. Click a "
            "row for full transliteration with libation-formula and KU-RO "
            "highlighting, glossary lookup on every word, and per-tablet "
            "metadata (site, support, period, scribe)."
        ),
    },
    {
        "file": "commodity_explorer.html",
        "title": "Commodity flow explorer",
        "category": "Economy",
        "kind": "Sankey",
        "library": "Hand-rolled SVG",
        "description": (
            "Three-column sankey: top-14 sites &rarr; top-20 commodity "
            "logograms (OLE, GRA, CYP, NI, VIN, VIR, OLIV, ...) &rarr; "
            "co-occurring vocabulary (recipients/qualifiers). Click any node "
            "to load its details and inscription list."
        ),
    },
    # --- Round-30 build_visualizations.py output
    {
        "file": "search.html",
        "title": "Full-text search",
        "category": "Corpus",
        "kind": "Search",
        "library": "Plain JS",
        "description": (
            "Autocomplete search across the whole corpus. Type a sign sequence "
            "(KU-RO, JA-SA-SA-RA-ME) or a fragment of a tablet number to "
            "jump straight to the relevant inscriptions and concordance lines."
        ),
    },
    {
        "file": "site_network.html",
        "title": "Site &harr; vocabulary network",
        "category": "Geography",
        "kind": "Network",
        "library": "D3 force",
        "description": (
            "Force-directed graph. Sites and content words sit on the same "
            "canvas; an edge means the word is in that site's local top-10. "
            "Click a node to see the corresponding ranking on the right."
        ),
    },
    {
        "file": "morphology_explorer.html",
        "title": "Morphology explorer",
        "category": "Linguistics",
        "kind": "Browser",
        "library": "Plain JS",
        "description": (
            "Prefix-stem-suffix decomposition of every Linear A word. Pick a "
            "stem to see all its inflected variants, or a suffix (-SI, -TI, "
            "-NA, -TE, -RE) to see every word it attaches to."
        ),
    },
    {
        "file": "frequency_distribution.html",
        "title": "Sign-frequency distribution (Zipf)",
        "category": "Statistics",
        "kind": "Plot",
        "library": "Chart.js",
        "description": (
            "Log-log Zipf curve over the 497 attested signs. Hover any point "
            "for sign id, rank, and corpus count. The shape closely matches "
            "the canonical Zipf-Mandelbrot prediction."
        ),
    },
    {
        "file": "timeline.html",
        "title": "Period bar timeline",
        "category": "Chronology",
        "kind": "Bars",
        "library": "Hand-rolled SVG",
        "description": (
            "MMIA &rarr; LMIIIA bar chart of inscription count per "
            "Aegean period. Companion to the interactive timeline; rendered "
            "at print resolution for static inclusion in the white paper."
        ),
    },
    {
        "file": "commodity_flow.html",
        "title": "Commodity Sankey (static)",
        "category": "Economy",
        "kind": "Sankey",
        "library": "Hand-rolled SVG",
        "description": (
            "Older static sankey produced by build_visualizations.py - "
            "kept for reference. The interactive successor is "
            "<code>commodity_explorer.html</code>."
        ),
    },
    {
        "file": "formula_alignment.html",
        "title": "Libation-formula alignment",
        "category": "Linguistics",
        "kind": "Alignment",
        "library": "Plain JS",
        "description": (
            "Side-by-side alignment of the canonical Minoan libation formula "
            "across IOZa2, PKZb24, ARKHZf9, KOZa1 and other ritual objects. "
            "Form A vs Form B markers are colour-coded."
        ),
    },
]

# Sanity: every file in the manifest must exist on disk.
def _validate_manifest() -> None:
    missing = [m["file"] for m in MANIFEST if not (VIZ_DIR / m["file"]).exists()]
    if missing:
        raise FileNotFoundError(
            "Manifest references missing files: " + ", ".join(missing)
        )


# ---------------------------------------------------------------------------
# Self-containment check.
#
# A viz page is "self-contained" when:
#   * every <script src="X"> uses a relative URL (no scheme, no leading /)
#     pointing to a sibling that exists, OR is absent (inline <script>),
#   * the same is true for <link rel="stylesheet" href="X"> and <img src="X">,
#   * and the page contains some embedded data block (a heuristic - we
#     accept ``const DATA``, ``var DATA``, ``window.DATA``, JSON inside
#     <script id="..." type="application/json">, or a sufficiently large
#     <table>).
#
# Anything pointing at https://, http://, //cdn..., etc. is reported.
# ---------------------------------------------------------------------------

_SCRIPT_SRC = re.compile(
    r"<script[^>]+\bsrc\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE
)
_LINK_HREF = re.compile(
    r"<link[^>]+\bhref\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE
)
_IMG_SRC = re.compile(
    r"<img[^>]+\bsrc\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE
)
_NAV_HREFS = re.compile(
    r'<nav[^>]*class="tools"[^>]*>(.*?)</nav>', re.IGNORECASE | re.DOTALL
)
_HREF_IN_NAV = re.compile(r'href\s*=\s*"([^"]+\.html)"', re.IGNORECASE)
_DATA_HEURISTICS = (
    re.compile(r"\bconst\s+DATA\s*=", re.IGNORECASE),
    re.compile(r"\bvar\s+DATA\s*=", re.IGNORECASE),
    re.compile(r"\bwindow\.DATA\s*=", re.IGNORECASE),
    re.compile(r'<script[^>]+type=["\']application/json["\']', re.IGNORECASE),
    re.compile(r"\bconst\s+ROWS\s*=", re.IGNORECASE),
    re.compile(r"\bconst\s+INSCRIPTIONS\s*=", re.IGNORECASE),
    re.compile(r"\bconst\s+ENTRIES\s*=", re.IGNORECASE),
    re.compile(r"\bconst\s+CORPUS\s*=", re.IGNORECASE),
)


def _is_external(url: str) -> bool:
    if not url:
        return False
    u = url.strip().lower()
    return (
        u.startswith("http://")
        or u.startswith("https://")
        or u.startswith("//")
        or u.startswith("ftp:")
        or u.startswith("file:")
    )


def audit_self_containment(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    external_refs: list[str] = []
    missing_local: list[str] = []
    for rx in (_SCRIPT_SRC, _LINK_HREF, _IMG_SRC):
        for m in rx.finditer(text):
            url = m.group(1)
            if _is_external(url):
                external_refs.append(url)
            elif url.startswith("#") or url.startswith("data:"):
                continue
            else:
                # Strip query string / fragment.
                clean = url.split("?")[0].split("#")[0]
                # Resolve relative to viz dir; absolute /foo not allowed offline.
                if clean.startswith("/"):
                    external_refs.append(url)
                else:
                    target = (path.parent / clean).resolve()
                    if not target.exists():
                        missing_local.append(url)

    has_data = any(rx.search(text) for rx in _DATA_HEURISTICS)

    nav_links: list[str] = []
    for nav_match in _NAV_HREFS.finditer(text):
        for href_match in _HREF_IN_NAV.finditer(nav_match.group(1)):
            nav_links.append(href_match.group(1))

    return {
        "size": path.stat().st_size,
        "external_refs": sorted(set(external_refs)),
        "missing_local": sorted(set(missing_local)),
        "has_embedded_data": has_data,
        "nav_links": nav_links,
    }


# ---------------------------------------------------------------------------
# Index-page generation.
# ---------------------------------------------------------------------------

INDEX_CSS = """
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  background: #f4f1ea;
  color: #2b2b2b;
  line-height: 1.5;
}
header {
  background: #2b2b2b;
  color: #f4f1ea;
  padding: 18px 28px;
  border-bottom: 4px solid #b8860b;
}
header h1 { margin: 0; font-size: 22px; font-weight: 600; letter-spacing: 0.4px; }
header .crumb { font-size: 12px; color: #c9b27e; margin-top: 4px; }
header a { color: #c9b27e; }
nav.breadcrumb {
  padding: 8px 28px; background: #ece4d3; border-bottom: 1px solid #d6cba8;
  font-size: 12px; color: #5b3a18;
}
nav.breadcrumb a { color: #5b3a18; }
main { padding: 22px 28px 60px; max-width: 1280px; margin: 0 auto; }
main p.lead { color: #555; font-size: 14px; margin-top: 0; }
section.cat { margin: 30px 0 8px; }
section.cat h2 {
  font-size: 16px; color: #5b3a18; margin: 0 0 10px; padding-bottom: 4px;
  border-bottom: 1px solid #d6cba8; text-transform: uppercase; letter-spacing: .08em;
}
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; }
.card {
  background: #fffaf0; border: 1px solid #d6cba8; border-radius: 6px;
  padding: 14px 16px; box-shadow: 0 1px 3px rgba(0,0,0,.04);
  display: flex; flex-direction: column; min-height: 180px;
}
.card h3 { margin: 0 0 4px; font-size: 14.5px; color: #5b3a18; }
.card h3 a { color: #5b3a18; text-decoration: none; }
.card h3 a:hover { text-decoration: underline; }
.card .meta { font-size: 11px; color: #8a7a55; margin-bottom: 8px; }
.card .pill {
  display: inline-block; font-size: 10.5px; padding: 1px 8px; border-radius: 8px;
  background: #ece4d3; color: #5b3a18; margin-right: 4px; margin-bottom: 2px;
}
.card .desc { font-size: 12.5px; color: #2b2b2b; flex: 1; }
.card .filemeta {
  font-size: 11px; color: #8a7a55; margin-top: 8px; padding-top: 6px;
  border-top: 1px dashed #d6cba8;
}
.card .filemeta code { font-family: Consolas, monospace; color: #5b3a18; }
table.summary {
  width: 100%; font-size: 12px; border-collapse: collapse; margin-top: 16px;
  background: #fffaf0; border: 1px solid #d6cba8; border-radius: 4px; overflow: hidden;
}
table.summary th, table.summary td { padding: 5px 10px; border-bottom: 1px solid #ece4d3; text-align: left; }
table.summary th { background: #ece4d3; color: #5b3a18; }
table.summary td.num { text-align: right; font-variant-numeric: tabular-nums; }
.kpi-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; margin: 12px 0 0; }
.kpi {
  background: #fffaf0; border: 1px solid #d6cba8; border-radius: 6px; padding: 10px 14px;
}
.kpi .v { font-size: 22px; color: #5b3a18; font-weight: 600; }
.kpi .l { font-size: 11px; color: #8a7a55; text-transform: uppercase; letter-spacing: .07em; }
footer {
  padding: 16px 28px; background: #2b2b2b; color: #c9b27e; font-size: 11px; text-align: center;
}
"""


def _human_bytes(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    for unit in ("KB", "MB", "GB"):
        n /= 1024
        if n < 1024:
            return f"{n:.1f} {unit}"
    return f"{n:.1f} TB"


def build_index_html(audits: dict[str, dict]) -> str:
    # Group by category in manifest order, preserving stable category order.
    cats: dict[str, list[dict]] = {}
    for entry in MANIFEST:
        cats.setdefault(entry["category"], []).append(entry)

    total_size = sum(a["size"] for a in audits.values())
    n_self_contained = sum(
        1
        for a in audits.values()
        if not a["external_refs"] and not a["missing_local"]
    )
    n_with_data = sum(1 for a in audits.values() if a["has_embedded_data"])
    n_total = len(MANIFEST)

    buf = io.StringIO()
    buf.write("<!doctype html>\n<html lang=\"en\">\n<head>\n")
    buf.write("<meta charset=\"utf-8\">\n")
    buf.write("<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n")
    buf.write("<title>Linear A - Interactive Visualisations</title>\n")
    buf.write("<style>")
    buf.write(INDEX_CSS)
    buf.write("</style>\n</head>\n<body>\n")
    buf.write("<header>\n")
    buf.write("<h1>Linear A &mdash; Interactive Visualisations</h1>\n")
    buf.write(
        '<div class="crumb">'
        f"{n_total} self-contained HTML pages "
        f"&middot; {_human_bytes(total_size)} total "
        f"&middot; <a href=\"../../dashboard_v3.html\">back to dashboard</a> "
        f"&middot; <a href=\"../../README.md\">README</a>"
        "</div>\n"
    )
    buf.write("</header>\n")
    buf.write(
        '<nav class="breadcrumb">'
        '<a href="../../dashboard_v3.html">Dashboard</a> &rsaquo; '
        '<a href="../">analysis/</a> &rsaquo; '
        "<strong>viz/</strong>"
        "</nav>\n"
    )
    buf.write("<main>\n")
    buf.write(
        "<p class=\"lead\">Every visualisation here is a single offline "
        "HTML file. Open it directly in a browser - no server, no CDN, no "
        "build step. Each page embeds its own data and can be archived as "
        "a stand-alone artefact.</p>\n"
    )

    # KPIs.
    buf.write("<div class=\"kpi-row\">\n")
    buf.write(f'<div class="kpi"><div class="v">{n_total}</div><div class="l">Visualisations</div></div>\n')
    buf.write(
        f'<div class="kpi"><div class="v">{_human_bytes(total_size)}</div>'
        f'<div class="l">Total size</div></div>\n'
    )
    buf.write(
        f'<div class="kpi"><div class="v">{n_self_contained}/{n_total}</div>'
        f'<div class="l">Self-contained</div></div>\n'
    )
    buf.write(
        f'<div class="kpi"><div class="v">{n_with_data}/{n_total}</div>'
        f'<div class="l">Embed data</div></div>\n'
    )
    buf.write("</div>\n")

    for category, entries in cats.items():
        buf.write(f'<section class="cat"><h2>{html.escape(category)}</h2>\n')
        buf.write('<div class="grid">\n')
        for e in entries:
            audit = audits[e["file"]]
            badges = (
                f'<span class="pill">{html.escape(e["kind"])}</span>'
                f'<span class="pill">{html.escape(e["library"])}</span>'
            )
            offline_pill = (
                '<span class="pill" style="background:#cfe7d3;color:#1d4d3b">offline</span>'
                if not audit["external_refs"] and not audit["missing_local"]
                else '<span class="pill" style="background:#f6d9d9;color:#8b1a1a">remote refs</span>'
            )
            data_pill = (
                '<span class="pill" style="background:#ddeaf6;color:#1a3a6b">data embedded</span>'
                if audit["has_embedded_data"]
                else '<span class="pill" style="background:#f5e9c8;color:#8a6d3b">no data marker</span>'
            )
            buf.write('<div class="card">\n')
            buf.write(
                f'<h3><a href="{html.escape(e["file"])}">{html.escape(e["title"])}</a></h3>\n'
            )
            buf.write(f'<div class="meta">{badges}{offline_pill}{data_pill}</div>\n')
            buf.write(f'<div class="desc">{e["description"]}</div>\n')
            buf.write(
                f'<div class="filemeta">'
                f'<code>{html.escape(e["file"])}</code> &middot; '
                f'{_human_bytes(audit["size"])}'
                "</div>\n"
            )
            buf.write("</div>\n")
        buf.write("</div></section>\n")

    # Cross-link table.
    buf.write('<section class="cat"><h2>Cross-link table</h2>\n')
    buf.write(
        '<p style="font-size:12px;color:#555">Each row lists the in-page '
        '<code>&lt;nav class="tools"&gt;</code> targets the file ships with. '
        'Empty cell = no built-in nav link to that sibling (still reachable '
        'via the index page).</p>\n'
    )
    buf.write('<table class="summary"><thead><tr><th>From</th>')
    for e in MANIFEST:
        buf.write(f'<th>{html.escape(e["file"].replace(".html",""))}</th>')
    buf.write("</tr></thead><tbody>\n")
    for src in MANIFEST:
        src_audit = audits[src["file"]]
        buf.write(f'<tr><td><code>{html.escape(src["file"])}</code></td>')
        for dst in MANIFEST:
            cell = "&#10003;" if dst["file"] in src_audit["nav_links"] else ""
            buf.write(f'<td class="num">{cell}</td>')
        buf.write("</tr>\n")
    buf.write("</tbody></table></section>\n")

    buf.write("</main>\n")
    buf.write(
        '<footer>Generated by '
        '<code>analysis/viz_consolidation.py</code> on '
        f'{datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")} '
        '&middot; Linear A computational decipherment'
        "</footer>\n"
    )
    buf.write("</body>\n</html>\n")
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Cross-link Markdown matrix (for the results txt).
# ---------------------------------------------------------------------------


def cross_link_table_md(audits: dict[str, dict]) -> str:
    files = [m["file"] for m in MANIFEST]
    short = {f: f.replace(".html", "") for f in files}
    out = io.StringIO()
    out.write("Cross-link matrix (in-page <nav class='tools'> targets)\n")
    out.write("=" * 60 + "\n")
    header = "| From \\\\ To".ljust(28)
    for f in files:
        header += " | " + short[f][:14].ljust(14)
    header += " |\n"
    out.write(header)
    sep = "|" + "-" * 27
    for _ in files:
        sep += "|" + "-" * 16
    sep += "|\n"
    out.write(sep)
    for src in files:
        nav = audits[src]["nav_links"]
        row = "| " + src[:25].ljust(26)
        for dst in files:
            mark = "  YES" if dst in nav else "   . "
            row += " | " + mark.ljust(14)
        row += " |\n"
        out.write(row)
    return out.getvalue()


# ---------------------------------------------------------------------------
# Results-file emission.
# ---------------------------------------------------------------------------


def write_results(audits: dict[str, dict], index_path: Path) -> None:
    files = [m["file"] for m in MANIFEST]
    total_size = sum(a["size"] for a in audits.values())
    out = io.StringIO()
    out.write("Linear A viz consolidation report\n")
    out.write("=" * 60 + "\n")
    out.write(f"Run at         : {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
    out.write(f"Viz directory  : {VIZ_DIR}\n")
    out.write(f"Index page     : {index_path}\n")
    out.write(f"Pages tracked  : {len(MANIFEST)}\n")
    out.write(f"Total size     : {total_size:,} bytes ({_human_bytes(total_size)})\n")
    out.write("\n")

    # Per-file table.
    out.write("Per-file audit\n")
    out.write("-" * 60 + "\n")
    out.write(f"{'file':40s}  {'size':>10s}  {'data':>5s}  {'offline':>8s}  refs\n")
    n_offline = 0
    n_data = 0
    for f in files:
        a = audits[f]
        offline = not a["external_refs"] and not a["missing_local"]
        if offline:
            n_offline += 1
        if a["has_embedded_data"]:
            n_data += 1
        marker = "yes" if a["has_embedded_data"] else "-"
        off_marker = "yes" if offline else "no"
        refs = ""
        if a["external_refs"]:
            refs = "EXT: " + "; ".join(a["external_refs"][:3])
            if len(a["external_refs"]) > 3:
                refs += f" (+{len(a['external_refs'])-3} more)"
        if a["missing_local"]:
            mref = "MISS: " + "; ".join(a["missing_local"][:3])
            refs = (refs + " / " + mref) if refs else mref
        out.write(f"{f:40s}  {a['size']:10d}  {marker:>5s}  {off_marker:>8s}  {refs}\n")
    out.write("\n")
    out.write(f"Self-contained pages : {n_offline} / {len(MANIFEST)}\n")
    out.write(f"Pages with embedded data marker : {n_data} / {len(MANIFEST)}\n")
    out.write("\n")

    out.write(cross_link_table_md(audits))
    out.write("\n")

    # Manifest description summary.
    out.write("Manifest categories and kinds\n")
    out.write("-" * 60 + "\n")
    for entry in MANIFEST:
        out.write(
            f"  {entry['file']:32s}  {entry['category']:14s}  "
            f"{entry['kind']:11s}  {entry['library']}\n"
        )
    out.write("\n")

    out.write("Index page generated\n")
    out.write("-" * 60 + "\n")
    out.write(f"  -> {index_path}\n")
    out.write(f"  size: {index_path.stat().st_size} bytes\n")
    out.write("\n")
    out.write("Notes\n")
    out.write("-" * 60 + "\n")
    out.write("  * 'data marker' is a heuristic - the absence of `const DATA =`\n")
    out.write("    or similar does not necessarily mean a page is data-less\n")
    out.write("    (e.g. inline tables qualify in practice).\n")
    out.write("  * 'offline' means no http/https/// references in <script>,\n")
    out.write("    <link> or <img>, AND every relative path resolves to an\n")
    out.write("    existing sibling under analysis/viz/.\n")
    out.write("  * The cross-link matrix only inspects the top-level\n")
    out.write("    `<nav class=\"tools\">` band; in-page links elsewhere\n")
    out.write("    (sidebars, dialogs, tooltips) are not counted.\n")

    RESULTS_TXT.write_text(out.getvalue(), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    if not VIZ_DIR.exists():
        sys.stderr.write(f"viz directory not found: {VIZ_DIR}\n")
        return 1

    _validate_manifest()

    # Audit each file.
    audits: dict[str, dict] = {}
    for entry in MANIFEST:
        audits[entry["file"]] = audit_self_containment(VIZ_DIR / entry["file"])

    # Generate the index page.
    index_html = build_index_html(audits)
    INDEX_HTML.write_text(index_html, encoding="utf-8")

    # Write results txt.
    write_results(audits, INDEX_HTML)

    # Console summary.
    n_total = len(MANIFEST)
    total_size = sum(a["size"] for a in audits.values())
    n_offline = sum(
        1 for a in audits.values()
        if not a["external_refs"] and not a["missing_local"]
    )
    n_data = sum(1 for a in audits.values() if a["has_embedded_data"])
    print(f"viz consolidation: {n_total} pages, {total_size:,} bytes")
    print(f"  index page : {INDEX_HTML.relative_to(ROOT)} ({INDEX_HTML.stat().st_size:,} bytes)")
    print(f"  results    : {RESULTS_TXT.relative_to(ROOT)}")
    print(f"  offline    : {n_offline}/{n_total}")
    print(f"  embed data : {n_data}/{n_total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
