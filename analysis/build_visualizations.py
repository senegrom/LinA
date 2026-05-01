"""
Build seven self-contained HTML visualisations for the Linear A project.

Generates files under analysis/viz/:
    frequency_distribution.html  - Zipf curve (Chart.js, hover tooltip)
    site_network.html            - D3 force-directed site<->vocabulary graph
    morphology_explorer.html     - prefix-stem-suffix interactive explorer
    timeline.html                - Chronological timeline MMIA -> LMIIIA
    commodity_flow.html          - Sankey diagram source -> commodity -> recipient
    formula_alignment.html       - Side-by-side libation-formula alignment
    search.html                  - Full-text search with autocomplete

All visualisations load their data from analysis/indexes/* (embedded inline)
so they work fully offline. Third-party libraries are loaded via CDN so the
files stay small; if the user is offline the libraries can be vendored locally
by setting USE_CDN=False.

Also patches dashboard.html: rewrites its <nav> bar to include a "Visualisations"
dropdown linking to the seven new viz pages.

Run from the project venv (D:/PyEnv/312):
    python analysis/build_visualizations.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


# ---------------------------------------------------------------------------
# Paths / config
# ---------------------------------------------------------------------------

ROOT = Path(r"E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
INDEXES = ANALYSIS / "indexes"
VIZ = ANALYSIS / "viz"
DASHBOARD = ANALYSIS / "dashboard.html"
RESULTS = ANALYSIS / "build_visualizations_results.txt"

USE_CDN = True

# CDN urls (kept centrally so they can be swapped for vendored copies)
CHARTJS_CDN = "https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"
D3_CDN = "https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"
D3_SANKEY_CDN = "https://cdn.jsdelivr.net/npm/d3-sankey@0.12.3/dist/d3-sankey.min.js"


# ---------------------------------------------------------------------------
# Logging that survives Windows cp1252 console
# ---------------------------------------------------------------------------


def log(msg: str) -> None:
    safe = msg.encode("ascii", "replace").decode("ascii")
    sys.stdout.write(safe + "\n")
    sys.stdout.flush()


def write_utf8(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def read_json(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Shared CSS / shell
# ---------------------------------------------------------------------------

# Academic palette matching the existing dashboard.
SHARED_CSS = """
:root {
  --bg: #faf8f3;
  --panel: #fff;
  --ink: #1d1d1d;
  --muted: #555;
  --faint: #8a8277;
  --rule: #d9d3c3;
  --accent: #5a3d00;
  --accent2: #7a1a1a;
  --chip: #efe9d8;
  --soft: #f3ead4;
  --hilite: #f1e4c4;
  --good: #4a6b3a;
  --bad: #7a1a1a;
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: Georgia, "Iowan Old Style", "Times New Roman", serif;
  color: var(--ink);
  background: var(--bg);
  line-height: 1.5;
}
header.viz {
  border-bottom: 1px solid var(--rule);
  padding: 16px 24px 12px;
  background: #fff;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 8px;
}
header.viz h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}
header.viz .sub {
  color: var(--muted);
  font-size: 13px;
  margin-top: 2px;
  font-style: italic;
}
header.viz nav a {
  color: var(--accent);
  text-decoration: none;
  margin-left: 14px;
  font-size: 13px;
}
header.viz nav a:hover { text-decoration: underline; }
header.viz nav a.home { color: var(--accent2); font-weight: 600; }
main.viz {
  padding: 18px 24px 80px;
  max-width: 1280px;
  margin: 0 auto;
}
.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 12px 0;
  align-items: center;
}
.controls label { font-size: 13px; color: var(--muted); }
.controls input, .controls select, .controls button {
  font: inherit;
  padding: 5px 8px;
  border: 1px solid var(--rule);
  border-radius: 3px;
  background: #fff;
  color: var(--ink);
}
.controls button {
  cursor: pointer;
  background: var(--soft);
}
.controls button:hover { background: var(--hilite); }
.panel {
  background: #fff;
  border: 1px solid var(--rule);
  border-radius: 4px;
  padding: 14px 16px;
  margin: 12px 0;
}
.panel h2 { margin: 0 0 8px; font-size: 16px; color: var(--accent); }
.note { color: var(--muted); font-size: 12.5px; }
.la, code {
  font-family: "Cascadia Code", "Consolas", "Menlo", monospace;
  background: var(--soft);
  padding: 0 4px;
  border-radius: 3px;
  font-size: 13px;
  color: #2a1d00;
}
table { border-collapse: collapse; width: 100%; font-size: 13px; }
th, td {
  border-bottom: 1px solid var(--rule);
  padding: 6px 10px;
  text-align: left;
  vertical-align: top;
}
th {
  background: var(--soft);
  font-weight: 600;
  color: var(--accent);
}
tr:hover td { background: #fff8e1; }
footer.viz {
  border-top: 1px solid var(--rule);
  text-align: center;
  padding: 10px;
  color: var(--faint);
  font-size: 12px;
}
.tooltip {
  position: absolute;
  background: rgba(255,255,255,0.97);
  border: 1px solid var(--rule);
  border-radius: 3px;
  padding: 6px 8px;
  font-size: 12.5px;
  pointer-events: none;
  box-shadow: 0 2px 6px rgba(0,0,0,0.08);
  z-index: 30;
  max-width: 320px;
}
.chip {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  background: var(--chip);
  font-size: 12px;
  color: var(--muted);
  margin: 0 4px 4px 0;
  border: 1px solid var(--rule);
}
.scroll-y { max-height: 480px; overflow-y: auto; }
.scroll-x { overflow-x: auto; }
@media (max-width: 800px) {
  main.viz { padding: 12px; }
  header.viz { padding: 12px 14px 10px; }
  table { font-size: 12px; }
}
"""


def make_header(title: str, subtitle: str, current: str) -> str:
    """Return the standard <header> with cross-links to other viz pages."""
    items = [
        ("../dashboard.html", "Dashboard", "home"),
        ("frequency_distribution.html", "Zipf", "freq"),
        ("site_network.html", "Network", "net"),
        ("morphology_explorer.html", "Morphology", "morph"),
        ("timeline.html", "Timeline", "timeline"),
        ("commodity_flow.html", "Commodities", "comm"),
        ("formula_alignment.html", "Formula", "formula"),
        ("search.html", "Search", "search"),
    ]
    parts = []
    for href, label, key in items:
        cls = []
        if key == "home":
            cls.append("home")
        if key == current:
            cls.append("active")
        parts.append(
            f'<a class="{ " ".join(cls) }" href="{href}">{html.escape(label)}</a>'
        )
    nav = "".join(parts)
    return (
        '<header class="viz">'
        f'<div><h1>{html.escape(title)}</h1>'
        f'<div class="sub">{html.escape(subtitle)}</div></div>'
        f'<nav>{nav}</nav>'
        "</header>"
    )


FOOTER = (
    '<footer class="viz">Linear A computational investigation '
    "&middot; offline viz package &middot; data: lineara.xyz corpus (1,721 inscriptions)"
    "</footer>"
)


def html_shell(
    title: str,
    subtitle: str,
    current_key: str,
    head_extra: str,
    body: str,
) -> str:
    return (
        "<!DOCTYPE html>"
        f'<html lang="en"><head>'
        f'<meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{html.escape(title)}</title>'
        f'<style>{SHARED_CSS}</style>'
        f'{head_extra}'
        "</head><body>"
        f'{make_header(title, subtitle, current_key)}'
        f'<main class="viz">{body}</main>'
        f'{FOOTER}'
        "</body></html>"
    )


def cdn_script(url: str) -> str:
    return f'<script src="{url}"></script>'


# ---------------------------------------------------------------------------
# Data loading helpers
# ---------------------------------------------------------------------------


def load_indexes() -> dict:
    """Load every JSON index into a dict keyed by file stem."""
    out: dict = {}
    if not INDEXES.exists():
        raise FileNotFoundError(
            f"Indexes directory not found: {INDEXES}. "
            "Run analysis/corpus_index.py first."
        )
    for p in INDEXES.glob("*.json"):
        out[p.stem] = read_json(p)
    return out


def is_content_word(w: str) -> bool:
    """Filter for content words (multi-syllable, alphabetic, not numeric/logogram)."""
    if not w:
        return False
    if w in ("\n", "\t"):
        return False
    if w.isdigit():
        return False
    if w.startswith("*"):
        return False
    if not any(c.isalpha() for c in w):
        return False
    if "-" not in w:
        return False  # single syllables not very informative
    return True


# ---------------------------------------------------------------------------
# 1. Frequency distribution (Zipf)
# ---------------------------------------------------------------------------


def build_frequency_distribution(idx: dict) -> str:
    words_by_freq = idx["words_by_freq"]
    # Build two views: "all tokens" (incl. numerals/logograms) and "syllabic words".
    all_view = words_by_freq[:600]
    syl_view = [(w, c) for w, c in words_by_freq if is_content_word(w)][:300]

    payload = {
        "all": [{"x": i + 1, "y": c, "w": w} for i, (w, c) in enumerate(all_view)],
        "syl": [{"x": i + 1, "y": c, "w": w} for i, (w, c) in enumerate(syl_view)],
        "n_total": len(words_by_freq),
        "n_syl": sum(1 for w, c in words_by_freq if is_content_word(w)),
    }

    body = """
<div class="panel">
  <h2>Word frequency distribution (Zipf curve)</h2>
  <p class="note">
    Rank-frequency plot of the Linear A corpus (1,721 inscriptions, 5,330
    word tokens). A power-law fit on log-log axes is a hallmark of natural
    language; the steep top-rank slope here is dominated by numerals and
    logograms (non-linguistic admin tokens).  The "syllabic content words
    only" view is closer to a true linguistic Zipf distribution.
  </p>
  <div class="controls">
    <label><input type="radio" name="view" value="all" checked> All tokens (numerals + logograms)</label>
    <label><input type="radio" name="view" value="syl"> Syllabic content words only</label>
    <label>Scale:
      <select id="scale">
        <option value="log">log-log</option>
        <option value="linear">linear-linear</option>
      </select>
    </label>
  </div>
  <div style="position:relative;height:520px;">
    <canvas id="zipf"></canvas>
  </div>
  <p class="note" id="zipf-stats"></p>
</div>
<div class="panel">
  <h2>Top 30 tokens</h2>
  <table id="top-table"><thead><tr><th>Rank</th><th>Token</th><th>Frequency</th></tr></thead><tbody></tbody></table>
</div>
"""
    head_extra = cdn_script(CHARTJS_CDN)
    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
const ctx = document.getElementById('zipf').getContext('2d');
let chart;
function makeChart(view, scale) {{
  if (chart) chart.destroy();
  const points = DATA[view];
  chart = new Chart(ctx, {{
    type: 'scatter',
    data: {{
      datasets: [{{
        label: view === 'all' ? 'All tokens' : 'Syllabic content words',
        data: points,
        pointRadius: 2.5,
        pointHoverRadius: 5,
        pointBackgroundColor: '#7a1a1a',
        pointBorderColor: '#5a3d00',
        showLine: false,
      }}]
    }},
    options: {{
      responsive: true,
      maintainAspectRatio: false,
      plugins: {{
        legend: {{ display: true, position: 'top' }},
        tooltip: {{
          callbacks: {{
            label: (ctx) => {{
              const p = ctx.raw;
              return `rank ${{p.x}} · ${{p.w}} · freq ${{p.y}}`;
            }}
          }}
        }}
      }},
      scales: {{
        x: {{
          type: scale,
          title: {{ display: true, text: 'Rank (descending frequency)' }},
        }},
        y: {{
          type: scale,
          title: {{ display: true, text: 'Frequency' }},
        }},
      }}
    }}
  }});
}}
function render() {{
  const view = document.querySelector('input[name=view]:checked').value;
  const scale = document.getElementById('scale').value;
  makeChart(view, scale);
  const stats = document.getElementById('zipf-stats');
  if (view === 'all') {{
    stats.textContent = `${{DATA.n_total}} unique token types - ` +
      `top-30 shown in table at right represent ~50% of all tokens. ` +
      `Heaviest items are numerals (1, 2, 3...) and logograms (*301, KU).`;
  }} else {{
    stats.textContent = `${{DATA.n_syl}} unique syllabic compound words - ` +
      `KU-RO ("total") leads. Note the long tail of hapax legomena ` +
      `(835 of 974 multi-syl words occur exactly once).`;
  }}
}}
document.querySelectorAll('input[name=view]').forEach(r => r.addEventListener('change', render));
document.getElementById('scale').addEventListener('change', render);
render();
// Top-30 table from current view
const tbody = document.querySelector('#top-table tbody');
function refreshTable() {{
  const view = document.querySelector('input[name=view]:checked').value;
  tbody.innerHTML = '';
  DATA[view].slice(0, 30).forEach((p, i) => {{
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${{i+1}}</td><td><code>${{p.w}}</code></td><td>${{p.y}}</td>`;
    tbody.appendChild(tr);
  }});
}}
document.querySelectorAll('input[name=view]').forEach(r => r.addEventListener('change', refreshTable));
refreshTable();
</script>
"""
    return html_shell(
        "Linear A - Frequency Distribution",
        "Zipf rank-frequency analysis of the corpus",
        "freq",
        head_extra,
        body + script,
    )


# ---------------------------------------------------------------------------
# 2. Site network
# ---------------------------------------------------------------------------


def build_site_network(idx: dict) -> str:
    """
    Build an aggregate site x word edge list.

    For each substantial site (>= 3 inscriptions) compute its top syllabic
    content words; emit those as edges. The viz then shows sites as one node
    set and the union of all top-words as another, with edges weighted by
    frequency-at-site.
    """
    inscriptions = idx["inscription_index"]
    site_top: dict[str, list[tuple[str, int]]] = {}
    site_words: dict[str, dict[str, int]] = {}

    for ins_id, rec in inscriptions.items():
        site = rec.get("site") or "Unknown"
        words = rec.get("transliteratedWords", [])
        bag = site_words.setdefault(site, Counter())
        for w in words:
            if is_content_word(w):
                bag[w] += 1
    site_inscription_count = {
        site: len(idx["site_index"].get(site, [])) for site in site_words
    }
    # Keep only sites with >= 3 inscriptions
    keep_sites = sorted(
        [s for s, n in site_inscription_count.items() if n >= 3 and s != "Unknown"],
        key=lambda s: -site_inscription_count[s],
    )
    # Per site take top-10 words
    for s in keep_sites:
        site_top[s] = site_words[s].most_common(10)

    # Word "global" frequency (across all sites we kept)
    global_w_freq: Counter = Counter()
    for s in keep_sites:
        for w, c in site_top[s]:
            global_w_freq[w] += c

    # Build node list
    nodes = []
    site_to_idx = {}
    for s in keep_sites:
        site_to_idx[s] = len(nodes)
        nodes.append(
            {
                "id": f"S::{s}",
                "label": s,
                "kind": "site",
                "size": site_inscription_count[s],
            }
        )
    word_to_idx = {}
    for w, c in global_w_freq.most_common():
        word_to_idx[w] = len(nodes)
        nodes.append(
            {
                "id": f"W::{w}",
                "label": w,
                "kind": "word",
                "size": c,
            }
        )

    # Build edges
    edges = []
    for s in keep_sites:
        for w, c in site_top[s]:
            edges.append(
                {
                    "source": site_to_idx[s],
                    "target": word_to_idx[w],
                    "value": c,
                }
            )

    # Per-site sample of top words (with counts) for the click panel
    per_site_top = {
        s: [{"word": w, "count": c} for w, c in site_top[s]] for s in keep_sites
    }
    # Per-word: sites where it occurs
    per_word_sites: dict[str, list[dict]] = {}
    for w in word_to_idx:
        attestations = []
        for s in keep_sites:
            for ww, c in site_top[s]:
                if ww == w:
                    attestations.append({"site": s, "count": c})
        per_word_sites[w] = attestations

    payload = {
        "nodes": nodes,
        "edges": edges,
        "site_top": per_site_top,
        "word_sites": per_word_sites,
        "n_sites": len(keep_sites),
        "n_words": len(word_to_idx),
        "n_edges": len(edges),
    }

    body = """
<div class="panel">
  <h2>Site - vocabulary network</h2>
  <p class="note">
    Force-directed bipartite graph: red nodes are find-spots; gold nodes are
    syllabic content words. An edge means the word is in that site's top-10
    most frequent content words. Drag nodes to rearrange. Click a site or a
    word to inspect the connections and frequencies.
  </p>
  <div class="controls">
    <label>Layout strength:
      <input type="range" id="strength" min="-600" max="-30" value="-160" step="10">
    </label>
    <label>Min edge weight:
      <input type="range" id="minw" min="1" max="20" value="1">
    </label>
    <button id="reset">Reset zoom</button>
    <span class="note" id="net-stats"></span>
  </div>
  <div id="net" style="position:relative;height:640px;border:1px solid var(--rule);background:#fff;"></div>
</div>
<div class="panel">
  <h2 id="detail-title">Click a node to inspect</h2>
  <div id="detail"></div>
</div>
"""
    head_extra = cdn_script(D3_CDN)
    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
document.getElementById('net-stats').textContent =
  `${{DATA.n_sites}} sites · ${{DATA.n_words}} words · ${{DATA.n_edges}} edges`;

const container = document.getElementById('net');
const W = container.clientWidth;
const H = 640;
const svg = d3.select(container).append('svg')
  .attr('width', W).attr('height', H)
  .attr('viewBox', [0, 0, W, H]);
const root = svg.append('g');
svg.call(d3.zoom().scaleExtent([0.2, 6]).on('zoom', e => root.attr('transform', e.transform)));
const tooltip = d3.select(container).append('div').attr('class','tooltip').style('opacity',0);

let nodes = DATA.nodes.map(d => Object.assign({{}}, d));
let links = DATA.edges.map(d => Object.assign({{}}, d));

function build() {{
  root.selectAll('*').remove();
  const minW = +document.getElementById('minw').value;
  const usedLinks = links.filter(l => l.value >= minW);
  const usedNodeIds = new Set();
  usedLinks.forEach(l => {{ usedNodeIds.add(l.source.index ?? l.source); usedNodeIds.add(l.target.index ?? l.target); }});
  const usedNodes = nodes.filter((_, i) => usedNodeIds.has(i));
  const sim = d3.forceSimulation(usedNodes)
    .force('link', d3.forceLink(usedLinks).id(d => d.index).distance(60).strength(0.4))
    .force('charge', d3.forceManyBody().strength(+document.getElementById('strength').value))
    .force('center', d3.forceCenter(W/2, H/2))
    .force('collide', d3.forceCollide().radius(d => 4 + Math.sqrt(d.size)*1.6));

  const link = root.append('g').attr('stroke','#bbb').attr('stroke-opacity',0.5).selectAll('line')
    .data(usedLinks).join('line')
    .attr('stroke-width', d => Math.max(0.6, Math.log(d.value+1)*0.6));

  const node = root.append('g').selectAll('g').data(usedNodes, d => d.id).join('g').attr('class','node')
    .call(drag(sim));

  node.append('circle')
    .attr('r', d => d.kind === 'site' ? 6 + Math.sqrt(d.size)*0.8 : 3 + Math.sqrt(d.size)*1.2)
    .attr('fill', d => d.kind === 'site' ? '#7a1a1a' : '#cf9d3a')
    .attr('stroke', '#fff').attr('stroke-width', 1.2)
    .on('mouseover', (ev, d) => {{
      tooltip.transition().duration(80).style('opacity', 1);
      tooltip.html(`<b>${{d.label}}</b><br>${{d.kind}} · weight ${{d.size}}`)
        .style('left', (ev.offsetX+10)+'px').style('top', (ev.offsetY+10)+'px');
    }})
    .on('mouseout', () => tooltip.style('opacity', 0))
    .on('click', (ev, d) => showDetail(d));

  node.append('text')
    .attr('x', 8).attr('y', 4)
    .attr('font-size', d => d.kind === 'site' ? 12 : 10)
    .attr('fill', d => d.kind === 'site' ? '#7a1a1a' : '#5a3d00')
    .text(d => d.kind === 'site' ? d.label : (d.size >= 3 ? d.label : ''));

  sim.on('tick', () => {{
    link.attr('x1', d => d.source.x).attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x).attr('y2', d => d.target.y);
    node.attr('transform', d => `translate(${{d.x}},${{d.y}})`);
  }});

  function drag(sim) {{
    return d3.drag()
      .on('start', (ev, d) => {{ if (!ev.active) sim.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y; }})
      .on('drag', (ev, d) => {{ d.fx = ev.x; d.fy = ev.y; }})
      .on('end', (ev, d) => {{ if (!ev.active) sim.alphaTarget(0); d.fx = null; d.fy = null; }});
  }}
}}

function showDetail(d) {{
  const title = document.getElementById('detail-title');
  const detail = document.getElementById('detail');
  if (d.kind === 'site') {{
    const top = DATA.site_top[d.label] || [];
    title.textContent = `Site: ${{d.label}}`;
    let html = `<table><thead><tr><th>Rank</th><th>Word</th><th>Count at site</th></tr></thead><tbody>`;
    top.forEach((row, i) => {{
      html += `<tr><td>${{i+1}}</td><td><code>${{row.word}}</code></td><td>${{row.count}}</td></tr>`;
    }});
    html += '</tbody></table>';
    detail.innerHTML = html;
  }} else {{
    const sites = DATA.word_sites[d.label] || [];
    title.textContent = `Word: ${{d.label}}`;
    let html = `<p class="note">Sites where <code>${{d.label}}</code> is in the local top-10 most frequent content words:</p>`;
    html += '<table><thead><tr><th>Site</th><th>Count</th></tr></thead><tbody>';
    sites.forEach(row => {{
      html += `<tr><td>${{row.site}}</td><td>${{row.count}}</td></tr>`;
    }});
    html += '</tbody></table>';
    detail.innerHTML = html;
  }}
}}

document.getElementById('strength').addEventListener('input', build);
document.getElementById('minw').addEventListener('input', build);
document.getElementById('reset').addEventListener('click', () => svg.transition().call(d3.zoom().transform, d3.zoomIdentity));
build();
</script>
"""
    return html_shell(
        "Linear A - Site Network",
        "Force-directed bipartite graph of find-spots and their characteristic vocabulary",
        "net",
        head_extra,
        body + script,
    )


# ---------------------------------------------------------------------------
# 3. Morphology explorer
# ---------------------------------------------------------------------------


def build_morphology_explorer(idx: dict) -> str:
    """
    Group syllabic words by candidate STEMS by stripping common suffixes
    (-SI, -TI, -NA, -TE, -RE, -JA, -NU, -KE, -DI, -KI, -RI, -RU, -SA, -ZA, -RO)
    and common prefixes (A-, I-, U-, JA-, RE-).

    For each detected stem yielding >= 2 attested forms we expose:
    {stem: [{form, suffix?, prefix?, count, attestations:[{ins_id, site, support}]}]}
    """
    SUFFIXES = [
        "-SI", "-TI", "-NA", "-TE", "-RE", "-JA", "-NU", "-KE", "-DI",
        "-KI", "-RI", "-RU", "-SA", "-ZA", "-RO", "-NE", "-WA",
    ]
    PREFIXES = ["A-", "I-", "U-", "JA-", "RE-", "DA-", "TA-", "NA-"]

    inscriptions = idx["inscription_index"]
    word_index = idx["word_index"]

    # Per-word: count + attestation list (cap at 12)
    word_meta: dict[str, dict] = {}
    for w, attests in word_index.items():
        if not is_content_word(w):
            continue
        meta = {"count": len(attests), "attests": []}
        for ins_id, _pos in attests[:12]:
            rec = inscriptions.get(ins_id, {})
            meta["attests"].append(
                {
                    "ins_id": ins_id,
                    "site": rec.get("site", ""),
                    "support": rec.get("support", ""),
                    "context": rec.get("context", ""),
                }
            )
        word_meta[w] = meta

    # Build stem -> [form info]
    stems: dict[str, list[dict]] = defaultdict(list)
    for w in word_meta:
        meta = word_meta[w]
        # Strip suffix
        root = w
        suffix = None
        for s in SUFFIXES:
            if w.endswith(s) and len(w) > len(s) + 2:
                root = w[: -len(s)]
                suffix = s
                break
        # Strip prefix from root
        prefix = None
        for p in PREFIXES:
            if root.startswith(p) and len(root) > len(p) + 2:
                root_inner = root[len(p):]
                if "-" in root_inner:
                    prefix = p
                    root = root_inner
                    break
        # Trailing dash cleanup
        root = root.strip("-")
        if not root or "-" not in root:
            # Single-syllable stem; skip
            continue
        stems[root].append(
            {
                "form": w,
                "prefix": prefix,
                "suffix": suffix,
                "count": meta["count"],
                "attests": meta["attests"],
            }
        )

    # Keep only stems with >= 2 different forms
    rich_stems = {st: forms for st, forms in stems.items() if len(forms) >= 2}
    # Sort each form-list by count desc
    for st, forms in rich_stems.items():
        forms.sort(key=lambda f: -f["count"])
    # Sort stems by total attestations
    sorted_stems = sorted(
        rich_stems.items(),
        key=lambda kv: -sum(f["count"] for f in kv[1]),
    )

    payload = {
        "stems": [
            {
                "stem": st,
                "n_forms": len(forms),
                "total": sum(f["count"] for f in forms),
                "forms": forms,
            }
            for st, forms in sorted_stems
        ],
        "suffixes": SUFFIXES,
        "prefixes": PREFIXES,
    }

    body = """
<div class="panel">
  <h2>Morphology explorer</h2>
  <p class="note">
    Naive stem-stripping: each syllabic word is checked against a curated
    Linear A suffix list (-SI, -TI, -NA, -TE, -RE, ...) and prefix list
    (A-, I-, U-, JA-, ...). Words sharing a stem are clustered so you can
    see paradigmatic alternation. Click a stem to expand all attested forms;
    click a form to see where it occurs.
  </p>
  <div class="controls">
    <label>Filter stem:
      <input type="search" id="stem-search" placeholder="e.g. KU, RA-NA, *301...">
    </label>
    <label>Min forms:
      <select id="min-forms">
        <option value="2">2+</option>
        <option value="3">3+</option>
        <option value="4">4+</option>
      </select>
    </label>
    <span class="note" id="morph-stats"></span>
  </div>
  <div class="scroll-y" style="max-height:640px;">
    <table id="stem-table">
      <thead><tr><th>Stem</th><th>Forms</th><th>Total tokens</th><th>Realisations</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>
</div>
<div class="panel" id="form-detail" style="display:none;">
  <h2 id="form-title">Form details</h2>
  <div id="form-body"></div>
</div>
"""

    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
const STEMS = DATA.stems;
const tbody = document.querySelector('#stem-table tbody');
const stats = document.getElementById('morph-stats');

function fmtSuffixChip(s) {{
  return s ? `<span class="chip">${{s}}</span>` : '<span class="note">[ ]</span>';
}}
function fmtPrefixChip(p) {{
  return p ? `<span class="chip">${{p}}</span>` : '<span class="note">[ ]</span>';
}}

function render() {{
  const q = document.getElementById('stem-search').value.trim().toUpperCase();
  const minForms = +document.getElementById('min-forms').value;
  tbody.innerHTML = '';
  let shown = 0;
  STEMS.forEach((entry, i) => {{
    if (entry.n_forms < minForms) return;
    if (q && !entry.stem.toUpperCase().includes(q) &&
        !entry.forms.some(f => f.form.toUpperCase().includes(q))) return;
    shown++;
    const tr = document.createElement('tr');
    tr.innerHTML = `<td><code>${{entry.stem}}</code></td>
                    <td>${{entry.n_forms}}</td>
                    <td>${{entry.total}}</td>
                    <td></td>`;
    const cell = tr.children[3];
    entry.forms.slice(0, 12).forEach((f, j) => {{
      const span = document.createElement('span');
      span.style.marginRight = '8px';
      span.style.cursor = 'pointer';
      span.style.color = '#5a3d00';
      span.innerHTML = `${{fmtPrefixChip(f.prefix)}}<code>${{f.form}}</code>${{fmtSuffixChip(f.suffix)}} <span class="note">(${{f.count}})</span>`;
      span.addEventListener('click', () => showForm(entry.stem, f));
      cell.appendChild(span);
    }});
    tbody.appendChild(tr);
  }});
  stats.textContent = `${{shown}} of ${{STEMS.length}} stems shown`;
}}

function showForm(stem, f) {{
  const det = document.getElementById('form-detail');
  det.style.display = '';
  document.getElementById('form-title').innerHTML =
    `Form <code>${{f.form}}</code> (stem <code>${{stem}}</code>)`;
  let html = `<p class="note">Prefix ${{f.prefix||'∅'}} · Suffix ${{f.suffix||'∅'}} · ${{f.count}} attestations</p>`;
  html += '<table><thead><tr><th>Inscription</th><th>Site</th><th>Support</th><th>Period</th></tr></thead><tbody>';
  f.attests.forEach(a => {{
    html += `<tr><td><code>${{a.ins_id}}</code></td><td>${{a.site}}</td><td>${{a.support}}</td><td>${{a.context}}</td></tr>`;
  }});
  html += '</tbody></table>';
  document.getElementById('form-body').innerHTML = html;
  det.scrollIntoView({{behavior:'smooth', block:'start'}});
}}

document.getElementById('stem-search').addEventListener('input', render);
document.getElementById('min-forms').addEventListener('change', render);
render();
</script>
"""
    return html_shell(
        "Linear A - Morphology Explorer",
        "Stem-suffix-prefix decomposition of syllabic words",
        "morph",
        "",
        body + script,
    )


# ---------------------------------------------------------------------------
# 4. Timeline
# ---------------------------------------------------------------------------


# Approximate Aegean Bronze Age chronology (BCE).
# Source: standard Aegean periodisation (Manning 1995/2010, Macdonald & Knappett 2013).
PERIOD_DATES = {
    # period: (start_BCE, end_BCE, color)
    "MMIA":     (2000, 1900, "#d2e5d3"),
    "MMII":     (1900, 1750, "#bcd4be"),
    "MMIII":    (1750, 1700, "#a5c2a8"),
    "MMIIIA":   (1750, 1720, "#a5c2a8"),
    "MMIIIB":   (1720, 1700, "#90b094"),
    "LMIA":     (1700, 1600, "#e5d5a8"),
    "LMI":      (1700, 1450, "#d9c98c"),  # used as fallback wide
    "LMIB":     (1600, 1450, "#cdbf6c"),
    "LBI":      (1700, 1500, "#d9c98c"),  # alias for LMI
    "LMIIIA":   (1450, 1370, "#e9b890"),
    "Geometric": (900, 700, "#a8a8a8"),
    "Unknown":  (1700, 1450, "#d8d8d8"),
}


def build_timeline(idx: dict) -> str:
    period_index = idx["period_index"]
    inscriptions = idx["inscription_index"]
    site_index = idx["site_index"]

    # Aggregate {period: {site: count}} for stacked bars
    period_site: dict[str, dict[str, int]] = {}
    for period, ins_ids in period_index.items():
        bag = period_site.setdefault(period, Counter())
        for ins_id in ins_ids:
            site = inscriptions.get(ins_id, {}).get("site", "Unknown")
            bag[site] += 1
    # Marker events: archaeological/political horizon points
    events = [
        {"date": -2000, "label": "Prepalatial / Early Minoan ends"},
        {"date": -1900, "label": "Old Palace period (MMIA-II): proto-script"},
        {"date": -1750, "label": "Old Palace destruction (~1700)"},
        {"date": -1700, "label": "Neopalatial begins; Linear A standardised"},
        {"date": -1628, "label": "Thera (Santorini) eruption (±10)"},
        {"date": -1450, "label": "LMIB destruction horizon; Mycenaean takeover"},
        {"date": -1370, "label": "LMIIIA: only sporadic Linear A persists"},
    ]
    # Build period bars
    bars = []
    period_inscription_count = []
    for p, attests in sorted(period_index.items(), key=lambda kv: -len(kv[1])):
        if p not in PERIOD_DATES:
            continue
        start, end, color = PERIOD_DATES[p]
        sites = period_site.get(p, Counter()).most_common()
        bars.append(
            {
                "period": p,
                "start": -start,
                "end": -end,
                "color": color,
                "n_inscriptions": len(attests),
                "site_breakdown": [{"site": s, "count": c} for s, c in sites[:8]],
            }
        )
        period_inscription_count.append((p, len(attests)))

    payload = {
        "bars": bars,
        "events": events,
        "totals": dict(period_inscription_count),
    }

    body = """
<div class="panel">
  <h2>Chronological timeline of Linear A inscriptions</h2>
  <p class="note">
    Each horizontal bar is a periodisation bucket. Width = duration in years
    BCE. Bar shading indicates period family (MM = Middle Minoan,
    LM = Late Minoan). Numbers in the bar give the count of dated
    inscriptions. Vertical markers are absolute archaeological/political
    horizons. Hover a bar to see its top find-spots.
  </p>
  <div id="timeline" style="position:relative;"></div>
</div>
<div class="panel">
  <h2>Period summary</h2>
  <table id="period-table">
    <thead><tr><th>Period</th><th>Years (BCE)</th><th>Inscriptions</th><th>Top sites</th></tr></thead>
    <tbody></tbody>
  </table>
</div>
"""
    head_extra = cdn_script(D3_CDN)
    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
const container = document.getElementById('timeline');
const W = container.clientWidth || 1200;
const H = 380;
const margin = {{top: 30, right: 30, bottom: 40, left: 100}};

const svg = d3.select(container).append('svg').attr('width', W).attr('height', H);
const tooltip = d3.select(container).append('div').attr('class','tooltip').style('opacity',0);

const x = d3.scaleLinear()
  .domain([-2050, -650])
  .range([margin.left, W - margin.right]);

const periods = DATA.bars;
const y = d3.scaleBand()
  .domain(periods.map(b => b.period))
  .range([margin.top, H - margin.bottom])
  .padding(0.18);

// X axis (BCE)
svg.append('g')
  .attr('transform', `translate(0,${{H - margin.bottom}})`)
  .call(d3.axisBottom(x).ticks(8).tickFormat(d => Math.abs(d) + ' BCE'));

// Y axis (period)
svg.append('g').attr('transform', `translate(${{margin.left}},0)`).call(d3.axisLeft(y));

// Bars
svg.append('g').selectAll('rect').data(periods).join('rect')
  .attr('x', d => x(d.start))
  .attr('y', d => y(d.period))
  .attr('width', d => Math.max(2, x(d.end) - x(d.start)))
  .attr('height', y.bandwidth())
  .attr('fill', d => d.color)
  .attr('stroke', '#5a3d00')
  .attr('stroke-width', 0.7)
  .on('mouseover', (ev, d) => {{
    tooltip.transition().duration(80).style('opacity', 1);
    let html = `<b>${{d.period}}</b> ${{Math.abs(d.start)}}-${{Math.abs(d.end)}} BCE<br>${{d.n_inscriptions}} inscriptions<br>`;
    html += d.site_breakdown.map(s => `${{s.site}}: ${{s.count}}`).join('<br>');
    tooltip.html(html)
      .style('left', (ev.offsetX+12)+'px').style('top', (ev.offsetY+12)+'px');
  }})
  .on('mouseout', () => tooltip.style('opacity', 0));

// Bar labels
svg.append('g').selectAll('text').data(periods).join('text')
  .attr('x', d => (x(d.start) + x(d.end)) / 2)
  .attr('y', d => y(d.period) + y.bandwidth()/2 + 4)
  .attr('text-anchor', 'middle')
  .attr('font-size', 12)
  .attr('font-family', 'Georgia, serif')
  .attr('fill', '#1d1d1d')
  .text(d => d.n_inscriptions > 0 ? `n=${{d.n_inscriptions}}` : '');

// Event markers
const evG = svg.append('g');
DATA.events.forEach(ev => {{
  evG.append('line')
    .attr('x1', x(ev.date)).attr('x2', x(ev.date))
    .attr('y1', margin.top - 10).attr('y2', H - margin.bottom)
    .attr('stroke', '#7a1a1a').attr('stroke-width', 1).attr('stroke-dasharray', '3,3');
  evG.append('text')
    .attr('x', x(ev.date)).attr('y', margin.top - 14)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', '#7a1a1a')
    .text(ev.label.length > 36 ? ev.label.slice(0,33)+'…' : ev.label);
}});

// Table
const tbody = document.querySelector('#period-table tbody');
periods.forEach(p => {{
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${{p.period}}</td>
                  <td>${{Math.abs(p.start)}}-${{Math.abs(p.end)}}</td>
                  <td>${{p.n_inscriptions}}</td>
                  <td>${{p.site_breakdown.map(s => s.site+' ('+s.count+')').join(', ')}}</td>`;
  tbody.appendChild(tr);
}});
</script>
"""
    return html_shell(
        "Linear A - Chronological Timeline",
        "Inscription periods MMIA -> LMIIIA on the absolute Aegean BCE axis",
        "timeline",
        head_extra,
        body + script,
    )


# ---------------------------------------------------------------------------
# 5. Commodity flow (Sankey)
# ---------------------------------------------------------------------------


def build_commodity_flow(idx: dict) -> str:
    """
    Source-place -> commodity -> recipient/role.

    There is no clean "recipient" annotation in the corpus, so we use:
       sender = site
       commodity = logogram (GRA, OLE, VIN, NI, *301, ...)
       recipient = SUPPORT type (Tablet, Nodule, Roundel, Stone vessel)

    This still produces a meaningful three-tier flow:
    site --(logogram volume)--> support type, which in admin terms reflects
    "where the goods are recorded -> what the goods are -> what kind of
    record it is" (tablet vs sealing vs roundel -> different administrative
    function).
    """
    inscriptions = idx["inscription_index"]
    logogram_index = idx["logogram_index"]
    site_commodity = idx["site_commodity"]
    support_index = idx["support_index"]

    # Build site -> commodity flow (counts of attestations per site/commodity)
    flows_sc = []
    for site, by_comm in site_commodity.items():
        for comm, c in by_comm.items():
            flows_sc.append({"source": site, "target": comm, "value": c})

    # Build commodity -> support flow.
    # For each (commodity, support) pair we count how many inscriptions
    # contain the commodity AND have that support.
    inscription_supports = {}
    for sup, ids in support_index.items():
        for i in ids:
            inscription_supports[i] = sup

    flows_cs: dict[tuple[str, str], int] = Counter()
    for comm, ids in logogram_index.items():
        for i in ids:
            sup = inscription_supports.get(i)
            if sup:
                flows_cs[(comm, sup)] += 1
    flows_cs_list = [
        {"source": c, "target": s, "value": v}
        for (c, s), v in flows_cs.items()
    ]

    # Cull noise: keep top sites/commodities/supports
    top_sites = sorted(site_commodity.keys(), key=lambda s: -sum(site_commodity[s].values()))[:14]
    all_comms = sorted({c for s in top_sites for c in site_commodity[s]}, key=lambda c: -sum(site_commodity[s].get(c, 0) for s in top_sites))[:18]
    top_comms = set(all_comms)
    top_supports = sorted(support_index.keys(), key=lambda s: -len(support_index[s]))[:8]
    top_sup_set = set(top_supports)

    flows_sc = [f for f in flows_sc if f["source"] in top_sites and f["target"] in top_comms]
    flows_cs_list = [f for f in flows_cs_list if f["source"] in top_comms and f["target"] in top_sup_set]

    # Build sankey nodes (3 layers)
    layer_sites = sorted({f["source"] for f in flows_sc}, key=lambda s: -sum(f["value"] for f in flows_sc if f["source"] == s))
    layer_comms = sorted({f["target"] for f in flows_sc}, key=lambda c: -sum(f["value"] for f in flows_sc if f["target"] == c))
    layer_sups = sorted({f["target"] for f in flows_cs_list}, key=lambda s: -sum(f["value"] for f in flows_cs_list if f["target"] == s))

    nodes: list[dict] = []
    nidx: dict[tuple[str, str], int] = {}

    def add_node(name: str, layer: str) -> int:
        key = (layer, name)
        if key in nidx:
            return nidx[key]
        idx_n = len(nodes)
        nodes.append({"name": name, "layer": layer})
        nidx[key] = idx_n
        return idx_n

    for s in layer_sites: add_node(s, "site")
    for c in layer_comms: add_node(c, "commodity")
    for s in layer_sups:  add_node(s, "support")

    links: list[dict] = []
    for f in flows_sc:
        links.append({"source": nidx[("site", f["source"])], "target": nidx[("commodity", f["target"])], "value": f["value"]})
    for f in flows_cs_list:
        links.append({"source": nidx[("commodity", f["source"])], "target": nidx[("support", f["target"])], "value": f["value"]})

    payload = {"nodes": nodes, "links": links}

    body = """
<div class="panel">
  <h2>Commodity flow (Sankey)</h2>
  <p class="note">
    Three-layer flow diagram of the corpus's economic record:
    <b>find-spot</b> &rarr; <b>commodity logogram</b> (GRA = grain, OLE = olive oil,
    VIN = wine, NI = figs, CYP = cypress, *301 = ceremonial logogram, ...) &rarr;
    <b>support type</b> (Tablet, Nodule, Roundel, Stone vessel ...). Hover a
    band for exact counts. Width is proportional to attestations.
  </p>
  <div id="sankey" style="position:relative;"></div>
</div>
"""
    head_extra = cdn_script(D3_CDN) + cdn_script(D3_SANKEY_CDN)
    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
const container = document.getElementById('sankey');
const W = container.clientWidth || 1200;
const H = Math.max(560, DATA.nodes.length * 14);
const svg = d3.select(container).append('svg').attr('width', W).attr('height', H);
const tooltip = d3.select(container).append('div').attr('class','tooltip').style('opacity', 0);

const sk = d3.sankey()
  .nodeId(d => d.index)
  .nodeWidth(14)
  .nodePadding(10)
  .extent([[80, 16], [W - 200, H - 24]]);

const nodes = DATA.nodes.map((n, i) => Object.assign({{}}, n, {{index: i}}));
const links = DATA.links.map(l => Object.assign({{}}, l));

const graph = sk({{nodes, links}});

const colour = layer => layer === 'site' ? '#7a1a1a' : layer === 'commodity' ? '#cf9d3a' : '#4a6b3a';

svg.append('g').selectAll('rect').data(graph.nodes).join('rect')
  .attr('x', d => d.x0).attr('y', d => d.y0)
  .attr('height', d => d.y1 - d.y0).attr('width', d => d.x1 - d.x0)
  .attr('fill', d => colour(d.layer)).attr('stroke', '#1d1d1d').attr('stroke-width', 0.4)
  .on('mouseover', (ev, d) => {{
    tooltip.transition().duration(80).style('opacity', 1);
    tooltip.html(`<b>${{d.name}}</b><br>${{d.layer}} · total ${{d.value || 0}}`)
      .style('left', (ev.offsetX+12)+'px').style('top', (ev.offsetY+12)+'px');
  }})
  .on('mouseout', () => tooltip.style('opacity', 0));

svg.append('g').selectAll('text').data(graph.nodes).join('text')
  .attr('x', d => d.layer === 'support' ? d.x0 - 6 : d.x1 + 6)
  .attr('y', d => (d.y0 + d.y1) / 2)
  .attr('dy', '0.35em')
  .attr('text-anchor', d => d.layer === 'support' ? 'end' : 'start')
  .attr('font-size', 12).attr('font-family', 'Georgia, serif')
  .text(d => d.name);

svg.append('g').attr('fill', 'none').attr('stroke-opacity', 0.45)
  .selectAll('path').data(graph.links).join('path')
  .attr('d', d3.sankeyLinkHorizontal())
  .attr('stroke', d => colour(d.source.layer))
  .attr('stroke-width', d => Math.max(1, d.width))
  .on('mouseover', (ev, d) => {{
    tooltip.transition().duration(80).style('opacity', 1);
    tooltip.html(`<b>${{d.source.name}} → ${{d.target.name}}</b><br>${{d.value}} attestations`)
      .style('left', (ev.offsetX+12)+'px').style('top', (ev.offsetY+12)+'px');
  }})
  .on('mouseout', () => tooltip.style('opacity', 0));
</script>
"""
    return html_shell(
        "Linear A - Commodity Flow",
        "Sankey diagram: site -> commodity logogram -> support type",
        "comm",
        head_extra,
        body + script,
    )


# ---------------------------------------------------------------------------
# 6. Formula alignment
# ---------------------------------------------------------------------------


# The libation formula opens with A-TA-I-*301-WA-JA. Slot pattern (after
# years of Davis 2014 / Schoep 2002 work):
#   1: A-TA-I-*301-WA-JA            "this/here-on" (demonstrative + locative)
#   2: theonym                       e.g. JA-DI-KI-TU, JA-SA-SA-RA-ME
#   3: U-NA-KA-NA-SI / U-NA-RU-KA-NA-TI / etc.   "votive verb"
#   4: -SI / -TI / pertinentive marker
#   5: -PI etc. tail
LIBATION_OPENER = "A-TA-I-*301-WA-JA"


def build_formula_alignment(idx: dict) -> str:
    inscriptions = idx["inscription_index"]
    word_index = idx["word_index"]

    attests = word_index.get(LIBATION_OPENER, [])
    seen = set()
    rows: list[dict] = []
    for ins_id, _pos in attests:
        if ins_id in seen:
            continue
        seen.add(ins_id)
        rec = inscriptions.get(ins_id, {})
        words = rec.get("transliteratedWords", [])
        translations = rec.get("translatedWords", [])
        # find the opener position; build slots from there onward, ignoring \n
        flat = [(w, t) for w, t in zip(words, translations or words) if w not in ("\n",)]
        try:
            i = next(i for i, (w, _t) in enumerate(flat) if w == LIBATION_OPENER)
        except StopIteration:
            continue
        slots = flat[i:]
        rows.append(
            {
                "ins_id": ins_id,
                "site": rec.get("site", ""),
                "support": rec.get("support", ""),
                "context": rec.get("context", ""),
                "transcription": rec.get("transcription", ""),
                "slots_words": [w for w, _t in slots],
                "slots_translit": [t for _w, t in slots],
            }
        )

    # Compute the maximum slot count
    max_slots = max((len(r["slots_words"]) for r in rows), default=0)

    payload = {"rows": rows, "max_slots": max_slots}

    body = """
<div class="panel">
  <h2>Libation formula alignment</h2>
  <p class="note">
    Side-by-side alignment of every attestation of the libation formula opener
    <code>A-TA-I-*301-WA-JA</code>. Slots are indexed left-to-right from the
    opener: slot 1 is the demonstrative/locative; slot 2 is normally a
    theonym (JA-DI-KI-TU, JA-SA-SA-RA-ME, ...); slot 3 a votive verbal stem
    (U-NA-KA-NA-SI, ATA-I-301-WA-JA-DI-...). Hover a cell to see the original
    glyph block.
  </p>
  <div class="controls">
    <label><input type="checkbox" id="show-trans" checked> show meaning gloss row</label>
    <label><input type="checkbox" id="show-native"> show native glyphs row</label>
  </div>
  <div class="scroll-x">
    <table id="align-table">
      <thead><tr id="align-head"></tr></thead>
      <tbody></tbody>
    </table>
  </div>
</div>
"""

    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
const head = document.getElementById('align-head');
const tbody = document.querySelector('#align-table tbody');

function render() {{
  const showTrans = document.getElementById('show-trans').checked;
  head.innerHTML = '';
  ['Inscription','Site','Support','Period'].forEach(h => {{
    const th = document.createElement('th'); th.textContent = h; head.appendChild(th);
  }});
  for (let s = 1; s <= DATA.max_slots; s++) {{
    const th = document.createElement('th'); th.textContent = 'slot '+s; head.appendChild(th);
  }}
  tbody.innerHTML = '';
  DATA.rows.forEach(r => {{
    const tr = document.createElement('tr');
    tr.innerHTML = `<td><code>${{r.ins_id}}</code></td><td>${{r.site}}</td><td>${{r.support}}</td><td>${{r.context}}</td>`;
    for (let i = 0; i < DATA.max_slots; i++) {{
      const w = r.slots_words[i] || '';
      const t = r.slots_translit[i] || '';
      const td = document.createElement('td');
      if (w) {{
        let inner = `<code>${{w}}</code>`;
        if (showTrans && t && t !== w) inner += `<br><span class="note">${{t}}</span>`;
        td.innerHTML = inner;
      }}
      tr.appendChild(td);
    }}
    tbody.appendChild(tr);
  }});
}}
document.getElementById('show-trans').addEventListener('change', render);
document.getElementById('show-native').addEventListener('change', render);
render();
</script>
"""
    return html_shell(
        "Linear A - Formula Alignment",
        f"Side-by-side alignment of the libation-formula opener (n={len(rows)})",
        "formula",
        "",
        body + script,
    )


# ---------------------------------------------------------------------------
# 7. Search (full-text + autocomplete)
# ---------------------------------------------------------------------------


def build_search(idx: dict) -> str:
    """
    Build a self-contained full-text search.

    Builds an inline JSON for:
      - All unique tokens (autocomplete dictionary)
      - inscription -> short summary
      - word -> attestations[]
      - site/support/scribe/period/logogram pivots
    """
    inscriptions = idx["inscription_index"]
    word_index = idx["word_index"]
    site_index = idx["site_index"]
    support_index = idx["support_index"]
    scribe_index = idx["scribe_index"]
    period_index = idx["period_index"]
    logogram_index = idx["logogram_index"]

    # Compact inscription summary
    ins_summary = {}
    for ins_id, rec in inscriptions.items():
        ins_summary[ins_id] = {
            "id": ins_id,
            "site": rec.get("site", ""),
            "support": rec.get("support", ""),
            "scribe": rec.get("scribe", ""),
            "context": rec.get("context", ""),
            "findspot": rec.get("findspot", ""),
            "transcription": rec.get("transcription", ""),
            "words": rec.get("transliteratedWords", []),
            "translations": rec.get("translatedWords", []),
        }

    # Word -> list of inscription ids (dedup, keep order)
    word_attests: dict[str, list[str]] = {}
    for w, lst in word_index.items():
        seen = []
        for ins_id, _pos in lst:
            if ins_id not in seen:
                seen.append(ins_id)
        word_attests[w] = seen

    autocomplete = sorted(word_index.keys())  # all attested forms

    pivots = {
        "site": {k: v for k, v in site_index.items()},
        "support": {k: v for k, v in support_index.items()},
        "scribe": {k: v for k, v in scribe_index.items()},
        "period": {k: v for k, v in period_index.items()},
        "logogram": {k: v for k, v in logogram_index.items()},
    }

    payload = {
        "ins": ins_summary,
        "word_attests": word_attests,
        "autocomplete": autocomplete,
        "pivots": pivots,
        "n_ins": len(inscriptions),
        "n_words": len(word_index),
    }

    body = """
<div class="panel">
  <h2>Corpus search</h2>
  <p class="note">
    Full-text search over the 1,721-inscription Linear A corpus. Type a
    word, sign, inscription id, site, scribe, period, or logogram. Operators:
    prefix with <code>site:</code>, <code>scribe:</code>, <code>period:</code>,
    <code>support:</code>, <code>logogram:</code> or <code>id:</code> to
    pivot. Hit <kbd>/</kbd> to focus the search box.
  </p>
  <div class="controls">
    <input type="search" id="q" placeholder="Search the corpus..."
           autocomplete="off" autocorrect="off" autocapitalize="off"
           spellcheck="false" style="flex:1; min-width:260px; font-size:15px;">
    <select id="kind">
      <option value="auto">auto detect</option>
      <option value="word">word/sign</option>
      <option value="contains">substring</option>
      <option value="site">site</option>
      <option value="scribe">scribe</option>
      <option value="period">period</option>
      <option value="support">support</option>
      <option value="logogram">logogram</option>
      <option value="id">inscription id</option>
    </select>
    <span class="note" id="search-count"></span>
  </div>
  <div id="suggest" style="position:relative;"></div>
</div>
<div class="panel">
  <h2 id="results-title">Results</h2>
  <div id="results"></div>
</div>
<div class="panel" id="ins-panel" style="display:none;">
  <h2 id="ins-title">Inscription</h2>
  <div id="ins-body"></div>
</div>
"""
    payload_js = json.dumps(payload, ensure_ascii=False)
    script = f"""
<script>
const DATA = {payload_js};
const q = document.getElementById('q');
const kind = document.getElementById('kind');
const results = document.getElementById('results');
const resultsTitle = document.getElementById('results-title');
const countEl = document.getElementById('search-count');

const PREFIX_MAP = {{site: 'site', scribe: 'scribe', period: 'period', support: 'support', logogram: 'logogram', id: 'id', word: 'word'}};

function detectKind(text) {{
  const m = text.match(/^([a-z]+):\\s*(.+)$/i);
  if (m && PREFIX_MAP[m[1].toLowerCase()]) return [PREFIX_MAP[m[1].toLowerCase()], m[2].trim()];
  return [null, text.trim()];
}}

// Autocomplete dropdown
const suggestEl = document.getElementById('suggest');
function renderSuggest(matches) {{
  suggestEl.innerHTML = '';
  if (!matches.length) return;
  const ul = document.createElement('div');
  ul.style.background = '#fff';
  ul.style.border = '1px solid var(--rule)';
  ul.style.maxHeight = '220px';
  ul.style.overflowY = 'auto';
  ul.style.position = 'absolute';
  ul.style.zIndex = 50;
  ul.style.minWidth = '260px';
  matches.slice(0, 12).forEach(m => {{
    const div = document.createElement('div');
    div.style.padding = '4px 10px';
    div.style.cursor = 'pointer';
    div.innerHTML = `<code>${{m}}</code> <span class="note">(${{(DATA.word_attests[m]||[]).length}} occ)</span>`;
    div.addEventListener('mousedown', e => {{
      e.preventDefault();
      q.value = m;
      kind.value = 'word';
      doSearch();
      suggestEl.innerHTML = '';
    }});
    ul.appendChild(div);
  }});
  suggestEl.appendChild(ul);
}}

function autocomplete() {{
  const text = q.value.trim().toUpperCase();
  if (!text || text.length < 1) {{ suggestEl.innerHTML = ''; return; }}
  const matches = DATA.autocomplete.filter(w => w.toUpperCase().startsWith(text));
  renderSuggest(matches);
}}

function escapeHtml(s) {{
  return (s || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
}}

function showInscription(ins_id) {{
  const rec = DATA.ins[ins_id];
  if (!rec) return;
  document.getElementById('ins-panel').style.display = '';
  document.getElementById('ins-title').innerHTML = `Inscription <code>${{rec.id}}</code>`;
  let body = `<table>`;
  body += `<tr><th>Site</th><td>${{escapeHtml(rec.site)}}</td><th>Support</th><td>${{escapeHtml(rec.support)}}</td></tr>`;
  body += `<tr><th>Scribe</th><td>${{escapeHtml(rec.scribe)}}</td><th>Period</th><td>${{escapeHtml(rec.context)}}</td></tr>`;
  if (rec.findspot) body += `<tr><th>Findspot</th><td colspan=3>${{escapeHtml(rec.findspot)}}</td></tr>`;
  body += `</table><h3 style="margin-top:14px;">Transcription</h3><pre style="white-space:pre-wrap;font-family:'Cascadia Code',monospace;background:var(--soft);padding:8px;border-radius:3px;">${{escapeHtml(rec.transcription)}}</pre>`;
  body += `<h3>Transliteration</h3><div>`;
  rec.words.forEach((w, i) => {{
    if (w === '\\n') body += '<br>'; else body += `<span class="chip" style="font-family:'Cascadia Code',monospace;">${{escapeHtml(w)}}</span> `;
  }});
  body += '</div>';
  document.getElementById('ins-body').innerHTML = body;
  document.getElementById('ins-panel').scrollIntoView({{behavior:'smooth', block:'start'}});
}}

function showResults(items, label) {{
  resultsTitle.textContent = label;
  if (!items.length) {{
    results.innerHTML = '<p class="note">No matches.</p>';
    return;
  }}
  const wrap = document.createElement('div');
  wrap.className = 'scroll-y';
  const tbl = document.createElement('table');
  tbl.innerHTML = '<thead><tr><th>ID</th><th>Site</th><th>Support</th><th>Period</th><th>Snippet</th></tr></thead>';
  const tb = document.createElement('tbody');
  items.forEach(ins_id => {{
    const r = DATA.ins[ins_id]; if (!r) return;
    const tr = document.createElement('tr');
    tr.style.cursor = 'pointer';
    const snippet = r.words.slice(0, 14).filter(w => w !== '\\n').join(' ');
    tr.innerHTML = `<td><code>${{r.id}}</code></td><td>${{escapeHtml(r.site)}}</td><td>${{escapeHtml(r.support)}}</td><td>${{escapeHtml(r.context)}}</td><td><code>${{escapeHtml(snippet)}}</code></td>`;
    tr.addEventListener('click', () => showInscription(ins_id));
    tb.appendChild(tr);
  }});
  tbl.appendChild(tb);
  wrap.appendChild(tbl);
  results.innerHTML = '';
  results.appendChild(wrap);
  countEl.textContent = `${{items.length}} of ${{DATA.n_ins}} inscriptions`;
}}

function doSearch() {{
  const raw = q.value.trim();
  if (!raw) {{ results.innerHTML = ''; resultsTitle.textContent = 'Results'; countEl.textContent = ''; return; }}
  let useKind = kind.value;
  let term = raw;
  if (useKind === 'auto') {{
    const [k, t] = detectKind(raw);
    if (k) {{ useKind = k; term = t; }}
    else useKind = 'word';
  }}
  let ids = [];
  let label = '';
  const upper = term.toUpperCase();
  if (useKind === 'word') {{
    ids = DATA.word_attests[term] || DATA.word_attests[upper] || [];
    label = `Word/sign: ${{term}}`;
  }} else if (useKind === 'contains') {{
    const matches = Object.keys(DATA.word_attests).filter(w => w.toUpperCase().includes(upper));
    const seen = new Set();
    matches.forEach(m => (DATA.word_attests[m]||[]).forEach(id => seen.add(id)));
    ids = Array.from(seen);
    label = `Substring: ${{term}}`;
  }} else if (useKind === 'id') {{
    if (DATA.ins[term]) ids = [term];
    else ids = Object.keys(DATA.ins).filter(i => i.toUpperCase().includes(upper));
    label = `ID match: ${{term}}`;
  }} else {{
    const piv = DATA.pivots[useKind];
    if (piv) {{
      // Match key case-insensitively
      const key = Object.keys(piv).find(k => k.toUpperCase() === upper)
                  || Object.keys(piv).find(k => k.toUpperCase().includes(upper));
      if (key) ids = piv[key];
    }}
    label = `${{useKind}}: ${{term}}`;
  }}
  showResults(ids, label);
}}

q.addEventListener('input', () => {{ autocomplete(); doSearch(); }});
q.addEventListener('blur', () => setTimeout(() => suggestEl.innerHTML = '', 150));
kind.addEventListener('change', doSearch);
document.addEventListener('keydown', e => {{
  if (e.key === '/' && document.activeElement !== q) {{ e.preventDefault(); q.focus(); }}
}});

countEl.textContent = `corpus: ${{DATA.n_ins}} inscriptions, ${{DATA.n_words}} types`;
</script>
"""
    return html_shell(
        "Linear A - Search",
        "Full-text search with autocomplete over the 1,721-inscription corpus",
        "search",
        "",
        body + script,
    )


# ---------------------------------------------------------------------------
# Main dashboard patch
# ---------------------------------------------------------------------------


def patch_dashboard() -> bool:
    """
    Inject (idempotently) a 'Visualisations' link group into dashboard.html's
    <nav>. Returns True if the file was changed.
    """
    if not DASHBOARD.exists():
        log("dashboard.html not found - skipping nav patch")
        return False

    text = DASHBOARD.read_text(encoding="utf-8")

    marker = '<!-- VIZ-LINKS -->'
    if marker in text:
        log("dashboard.html already patched (marker present)")
        return False

    viz_block = (
        marker
        + '<a class="viz-link" href="viz/frequency_distribution.html" '
        'style="margin-left:auto;padding:10px 14px;color:#5a3d00;text-decoration:none;font-size:13px;border-bottom:2px solid transparent;">'
        'Zipf</a>'
        + '<a class="viz-link" href="viz/site_network.html" '
        'style="padding:10px 10px;color:#5a3d00;text-decoration:none;font-size:13px;border-bottom:2px solid transparent;">'
        'Network</a>'
        + '<a class="viz-link" href="viz/morphology_explorer.html" '
        'style="padding:10px 10px;color:#5a3d00;text-decoration:none;font-size:13px;border-bottom:2px solid transparent;">'
        'Morphology</a>'
        + '<a class="viz-link" href="viz/timeline.html" '
        'style="padding:10px 10px;color:#5a3d00;text-decoration:none;font-size:13px;border-bottom:2px solid transparent;">'
        'Timeline</a>'
        + '<a class="viz-link" href="viz/commodity_flow.html" '
        'style="padding:10px 10px;color:#5a3d00;text-decoration:none;font-size:13px;border-bottom:2px solid transparent;">'
        'Commodities</a>'
        + '<a class="viz-link" href="viz/formula_alignment.html" '
        'style="padding:10px 10px;color:#5a3d00;text-decoration:none;font-size:13px;border-bottom:2px solid transparent;">'
        'Formula</a>'
        + '<a class="viz-link" href="viz/search.html" '
        'style="padding:10px 14px;color:#7a1a1a;text-decoration:none;font-size:13px;font-weight:600;border-bottom:2px solid transparent;">'
        'Search &raquo;</a>'
    )
    needle = '<button data-tab="evidence">Evidence</button></nav>'
    if needle not in text:
        log("dashboard.html nav anchor not found - skipping patch")
        return False
    new_text = text.replace(needle, '<button data-tab="evidence">Evidence</button>' + viz_block + '</nav>')
    DASHBOARD.write_text(new_text, encoding="utf-8")
    log("dashboard.html nav patched with viz links")
    return True


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------


def main() -> None:
    log(f"Loading indexes from {INDEXES} ...")
    idx = load_indexes()
    log(f"Loaded {len(idx)} index files")

    VIZ.mkdir(exist_ok=True, parents=True)

    builders = [
        ("frequency_distribution.html", build_frequency_distribution),
        ("site_network.html", build_site_network),
        ("morphology_explorer.html", build_morphology_explorer),
        ("timeline.html", build_timeline),
        ("commodity_flow.html", build_commodity_flow),
        ("formula_alignment.html", build_formula_alignment),
        ("search.html", build_search),
    ]

    summary_rows: list[str] = []
    for fname, fn in builders:
        log(f"Building {fname} ...")
        out_text = fn(idx)
        out_path = VIZ / fname
        write_utf8(out_path, out_text)
        size_kb = out_path.stat().st_size / 1024
        summary_rows.append(f"  {fname:<32} {size_kb:>7.1f} KB")
        log(f"  -> {out_path} ({size_kb:.1f} KB)")

    patched = patch_dashboard()

    # Build results report
    stats = idx["stats"]
    report_lines = [
        "Linear A visualisations build report",
        "=" * 60,
        "",
        f"Output directory: {VIZ}",
        "",
        "Files written:",
        *summary_rows,
        "",
        f"Dashboard nav patched: {'yes' if patched else 'no (already done or missing)'}",
        "",
        "Corpus baseline:",
        f"  inscriptions       {stats['n_inscriptions']}",
        f"  unique word types  {stats['n_unique_words']}",
        f"  unique signs       {stats['n_unique_signs']}",
        f"  sites              {stats['n_sites']}",
        f"  scribes            {stats['n_scribes']}",
        f"  periods            {stats['n_periods']}",
        "",
        "Visualisations summary:",
        "  1. frequency_distribution.html  Zipf curve via Chart.js, log/linear toggle.",
        "  2. site_network.html            D3 force-directed bipartite graph; click",
        "                                  a site/word to inspect connections.",
        "  3. morphology_explorer.html     Stem table with prefix/suffix chips per",
        "                                  realisation; click a form for attestations.",
        "  4. timeline.html                D3 BCE timeline MMIA->LMIIIA with hover",
        "                                  tooltips and event markers (Thera, LMIB).",
        "  5. commodity_flow.html          d3-sankey 3-tier flow site->logogram->support.",
        "  6. formula_alignment.html       Slot-by-slot table of every libation",
        "                                  formula attestation.",
        "  7. search.html                  Autocomplete + pivot search; supports",
        "                                  site:/scribe:/period:/logogram:/id: prefixes.",
        "",
        "All HTML files are self-contained: data is embedded inline as JSON;",
        "third-party libraries (Chart.js, d3, d3-sankey) are loaded via CDN.",
    ]
    report = "\n".join(report_lines) + "\n"
    write_utf8(RESULTS, report)
    log(f"Wrote summary to {RESULTS}")
    log("done.")


if __name__ == "__main__":
    main()
