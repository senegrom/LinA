"""
build_dashboard_v2.py
=====================

Generates a comprehensive, self-contained interactive HTML dashboard for the
Linear A decipherment project.

Sources:
  - data/lineara.xyz/inscriptions.json   - the 1,721-inscription corpus
  - analysis/indexes/stats.json          - top-level corpus statistics
  - analysis/indexes/*_index.json        - sites, supports, periods, words, signs
  - analysis/comprehensive_glossary_results.txt - the 71-entry glossary
  - analysis/MASTER_INDEX.md             - the catalogue of analyses
  - FINDINGS.md, analysis/CONCLUSIONS.md, analysis/FINAL_REPORT.md
  - analysis/MINOAN_GRAMMAR.md           - the formal grammar reference

Output:
  E:/OneDrive/Coding/LinA/dashboard.html  (single-file, no external deps)

Activate venv first:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/build_dashboard_v2.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(r"E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
DATA = ROOT / "data"
INDEXES = ANALYSIS / "indexes"
OUT = ROOT / "dashboard.html"


# ---------------------------------------------------------------------------
# Source loaders
# ---------------------------------------------------------------------------


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def read_json(path: Path):
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {}


def log(msg: str) -> None:
    safe = msg.encode("ascii", "replace").decode("ascii")
    sys.stdout.write(safe + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# Glossary parsing
# ---------------------------------------------------------------------------


def parse_glossary(raw: str) -> list:
    tiers: list[dict] = []
    current: dict | None = None
    in_summary = False
    for line in raw.splitlines():
        if line.startswith("TIER:"):
            m = re.match(r"TIER:\s*(\w+)\s*\((\d+)\s*entries\)", line)
            if m:
                current = {
                    "name": m.group(1).title(),
                    "count": int(m.group(2)),
                    "entries": [],
                }
                tiers.append(current)
                in_summary = False
            continue
        if "GLOSSARY SUMMARY" in line or "USAGE:" in line:
            current = None
            in_summary = True
            continue
        if current is None or in_summary:
            continue
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("="):
            continue
        if set(stripped) <= {"-"} and len(stripped) >= 10:
            continue
        if stripped.startswith("Form ") and "Meaning" in stripped:
            continue
        if len(line) < 2:
            continue
        form = line[:21].rstrip()
        rest = line[21:]
        if len(rest) >= 46:
            meaning = rest[:46].rstrip()
            evidence = rest[46:].rstrip()
        else:
            meaning = rest.rstrip()
            evidence = ""
        if form and not form.startswith(" "):
            current["entries"].append({
                "form": form,
                "meaning": meaning,
                "evidence": evidence,
            })
    return tiers


# ---------------------------------------------------------------------------
# MASTER_INDEX parsing
# ---------------------------------------------------------------------------


MASTER_ROW_RE = re.compile(
    r"^\|\s*`([^`]+)`\s*(?:\[[^\]]+\])?\s*\|\s*([^|]+)\|\s*([^|]+)\|"
)


def parse_master_index(raw: str) -> list:
    rows = []
    seen = {}
    for line in raw.splitlines():
        m = MASTER_ROW_RE.match(line)
        if not m:
            continue
        name = m.group(1).strip()
        purpose = m.group(2).strip()
        finding = m.group(3).strip()
        if name in seen:
            idx = seen[name]
            if len(finding) > len(rows[idx]["finding"]):
                rows[idx]["purpose"] = purpose
                rows[idx]["finding"] = finding
            continue
        seen[name] = len(rows)
        rows.append({"name": name, "purpose": purpose, "finding": finding})
    return rows


# ---------------------------------------------------------------------------
# Corpus extraction (slim down for browser)
# ---------------------------------------------------------------------------


def extract_corpus(full: dict) -> dict:
    out = {}
    for key, rec in full.items():
        trans = rec.get("transliteratedWords") or []
        translated = rec.get("translatedWords") or []
        words_only = [w for w in trans if isinstance(w, str) and w.strip() and w != "\n"]
        out[key] = {
            "name": rec.get("name") or key,
            "site": rec.get("site", "") or "Unknown",
            "support": rec.get("support", "") or "Unknown",
            "context": rec.get("context", "") or "Unknown",
            "scribe": rec.get("scribe", "") or "",
            "findspot": rec.get("findspot", "") or "",
            "trans": words_only[:80],  # cap to keep HTML lean
            "n_signs": len([w for w in trans if isinstance(w, str) and w.strip() and w != "\n"]),
        }
    return out


# ---------------------------------------------------------------------------
# Geographic data (manually curated coordinates for major sites)
# ---------------------------------------------------------------------------

# Approximate longitude / latitude for Crete (and overseas) sites.
# Used by the SVG map (we project these into a simple plate-carrée image).
SITE_COORDS = {
    # Crete
    "Haghia Triada": (24.79, 35.07),
    "Phaistos":       (24.81, 35.05),
    "Knossos":        (25.16, 35.30),
    "Khania":         (24.02, 35.51),
    "Zakros":         (26.26, 35.10),
    "Palaikastro":    (26.27, 35.20),
    "Malia":          (25.49, 35.30),
    "Iouktas":        (25.16, 35.23),
    "Arkhalkhori":    (25.31, 35.16),
    "Petras":         (26.07, 35.20),
    "Syme":           (25.52, 35.05),
    "Tylissos":       (25.02, 35.30),
    "Gournia":        (25.79, 35.11),
    "Pyrgos":         (25.01, 35.04),
    "Mokhilos":       (25.91, 35.20),
    "Crete":          (25.0, 35.2),
    "Apodoulou":      (24.69, 35.16),
    "Sklavokambos":   (25.00, 35.27),
    "Vrysinas":       (24.50, 35.30),
    "Vathypetro":     (25.18, 35.20),
    "Prassa":         (25.16, 35.30),
    "Poros Heraklion":(25.16, 35.34),
    "Niou Khorio":    (24.50, 35.30),
    "Kastelos":       (24.20, 35.40),
    "Chersonisos":    (25.39, 35.32),
    "Lasithi":        (25.50, 35.20),
    "Karphi":         (25.45, 35.20),
    "Plati":          (25.50, 35.20),
    "Psychro":        (25.45, 35.16),
    "Kannia":         (24.85, 35.05),
    "Trapeza":        (25.45, 35.20),
    "Profitis Ilias": (25.30, 35.20),
    # Aegean overseas
    "Thera":          (25.40, 36.40),  # Akrotiri
    "Kea":            (24.34, 37.62),
    "Milos":          (24.45, 36.69),
    "Naxos":          (25.50, 37.10),
    "Samothrace":     (25.50, 40.45),
    "Aegina":         (23.50, 37.74),
    "Kythera":        (22.99, 36.20),
    "Miletos":        (27.27, 37.52),
    "Mycenae":        (22.75, 37.73),
    "Tiryns":         (22.80, 37.60),
    # Levant
    "Tel Haror":      (34.62, 31.39),
    "Tel Lakhish":    (34.85, 31.56),
    "Tel Lachish":    (34.85, 31.56),
    "Lakhish":        (34.85, 31.56),
    "Israel":         (35.00, 31.50),
    # Egypt
    "Egypt":          (31.20, 30.04),
    # Anatolia (other)
    "Anatolia":       (32.00, 39.00),
}


def cretan(name: str) -> bool:
    coords = SITE_COORDS.get(name)
    if not coords:
        return False
    lon, lat = coords
    return 23.0 <= lon <= 27.0 and 34.7 <= lat <= 35.8


# ---------------------------------------------------------------------------
# HTML assembly: CSS
# ---------------------------------------------------------------------------


CSS = r"""
:root {
  --bg: #f7f4ec;
  --bg-2: #ece5d3;
  --panel: #ffffff;
  --panel-2: #fbf8f0;
  --ink: #1a1a1a;
  --muted: #555;
  --faint: #8a8277;
  --rule: #d3cdba;
  --rule-strong: #aea895;
  --accent: #6b3a00;
  --accent2: #8b1a1a;
  --accent3: #1d4d3b;
  --accent4: #1a3a6b;
  --chip: #ede6d2;
  --chip-strong: #ddd0a8;
  --good: #1d6d3b;
  --bad: #8b1a1a;
  --neutral: #6b6b6b;
  --warn: #a06000;
  --shadow: 0 1px 3px rgba(0,0,0,.06), 0 4px 18px rgba(0,0,0,.04);
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Iowan Old Style", Georgia, "Times New Roman", serif;
  color: var(--ink);
  background: var(--bg);
  line-height: 1.55;
  font-size: 15px;
}
code, .mono, .sign {
  font-family: "JetBrains Mono", "SF Mono", Consolas, "Liberation Mono", monospace;
  font-size: 0.92em;
}

/* Layout */
.app {
  display: grid;
  grid-template-columns: 240px 1fr;
  min-height: 100vh;
}
@media (max-width: 880px) {
  .app { grid-template-columns: 1fr; }
  aside { border-right: 0 !important; border-bottom: 1px solid var(--rule); }
}

/* Sidebar */
aside.nav {
  background: var(--bg-2);
  border-right: 1px solid var(--rule);
  padding: 24px 0 24px 0;
  position: sticky;
  top: 0;
  height: 100vh;
  overflow-y: auto;
}
aside .brand {
  padding: 0 22px 16px 22px;
  border-bottom: 1px solid var(--rule);
}
aside .brand .title {
  font-size: 18px; font-weight: 700; letter-spacing: 0.02em;
  color: var(--accent);
}
aside .brand .sub { font-size: 12px; color: var(--muted); margin-top: 2px; }
aside ul.nav-list { list-style: none; padding: 0; margin: 12px 0 0 0; }
aside ul.nav-list li a {
  display: block;
  padding: 7px 22px;
  text-decoration: none;
  color: var(--ink);
  font-size: 14px;
  border-left: 3px solid transparent;
  transition: background .12s, border-left-color .12s;
}
aside ul.nav-list li a:hover {
  background: rgba(107,58,0,.06);
}
aside ul.nav-list li a.active {
  background: var(--panel);
  border-left-color: var(--accent);
  color: var(--accent);
  font-weight: 600;
}
aside .nav-group {
  padding: 14px 22px 4px 22px;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: .14em;
  color: var(--faint);
}

/* Main */
main { padding: 24px 36px 48px 36px; max-width: 1280px; }
main h1 { margin: 0 0 4px; font-size: 26px; letter-spacing: .01em; font-weight: 700; }
main h2 { margin: 28px 0 8px; font-size: 19px; color: var(--accent); }
main h3 { margin: 18px 0 8px; font-size: 16px; }
main .lead { color: var(--muted); margin-bottom: 18px; font-size: 15px; }

.page { display: none; }
.page.active { display: block; animation: fadein .15s ease-out; }
@keyframes fadein { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }

/* Card / panel */
.panel {
  background: var(--panel);
  border: 1px solid var(--rule);
  border-radius: 6px;
  padding: 18px 20px;
  box-shadow: var(--shadow);
  margin-bottom: 20px;
}
.panel h3 { margin-top: 0; }

/* Stats grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 14px;
  margin-bottom: 20px;
}
.stat {
  background: var(--panel);
  border: 1px solid var(--rule);
  border-radius: 6px;
  padding: 14px 16px;
  box-shadow: var(--shadow);
}
.stat .num { font-size: 26px; font-weight: 700; color: var(--accent); line-height: 1; }
.stat .lbl { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; margin-top: 4px; }

/* Confidence bars */
.conf-row { display: grid; grid-template-columns: minmax(180px, 1fr) 60px 240px; align-items: center; gap: 10px; padding: 4px 0; font-size: 14px; }
.conf-row .lbl { color: var(--ink); }
.conf-row .val { color: var(--muted); text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }
.conf-bar { background: var(--bg-2); height: 10px; border-radius: 5px; overflow: hidden; }
.conf-bar .fill { height: 100%; background: linear-gradient(90deg, var(--bad), var(--warn) 50%, var(--good)); }

/* Tables */
table { width: 100%; border-collapse: collapse; background: var(--panel); margin: 6px 0 14px; }
table th, table td { padding: 7px 10px; border-bottom: 1px solid var(--rule); text-align: left; font-size: 14px; vertical-align: top; }
table thead th { background: var(--bg-2); font-weight: 600; cursor: pointer; user-select: none; position: sticky; top: 0; z-index: 1; }
table thead th:hover { background: var(--chip); }
table tbody tr:hover { background: var(--panel-2); }
table.compact th, table.compact td { padding: 5px 8px; font-size: 13px; }

/* Tier badges */
.tier { display: inline-block; padding: 2px 8px; border-radius: 11px; font-size: 11px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }
.tier.confirmed { background: #1d6d3b; color: #fff; }
.tier.high { background: #1a3a6b; color: #fff; }
.tier.moderate { background: #6b3a00; color: #fff; }
.tier.speculative { background: #8a6f1a; color: #fff; }
.tier.functional { background: #555; color: #fff; }

/* Hypothesis cards */
.hypo {
  display: grid; grid-template-columns: 1fr; gap: 12px;
  margin: 12px 0;
}
.hypo-card {
  background: var(--panel); border-left: 6px solid var(--rule); border-radius: 6px;
  padding: 16px 18px; box-shadow: var(--shadow);
}
.hypo-card.supported { border-left-color: var(--good); }
.hypo-card.partial { border-left-color: var(--warn); }
.hypo-card.refuted { border-left-color: var(--bad); }
.hypo-card .head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; flex-wrap: wrap; gap: 8px; }
.hypo-card .head .ttl { font-size: 17px; font-weight: 700; }
.hypo-card .head .verdict { font-size: 12px; padding: 3px 10px; border-radius: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
.verdict.supported { background: var(--good); color: #fff; }
.verdict.partial { background: var(--warn); color: #fff; }
.verdict.refuted { background: var(--bad); color: #fff; }
.hypo-card ul { margin: 4px 0 0 0; padding-left: 20px; }
.hypo-card li { margin-bottom: 4px; font-size: 14px; }
.hypo-score { display: flex; align-items: center; gap: 8px; margin-top: 6px; }
.hypo-score .bar { flex: 1; background: var(--bg-2); height: 12px; border-radius: 6px; overflow: hidden; }
.hypo-score .bar .fill { height: 100%; }
.hypo-score .bar .fill.good { background: var(--good); }
.hypo-score .bar .fill.warn { background: var(--warn); }
.hypo-score .bar .fill.bad { background: var(--bad); }
.hypo-score .num { font-weight: 700; min-width: 60px; text-align: right; }

/* Search box */
.search {
  width: 100%; padding: 10px 14px; border: 1px solid var(--rule);
  border-radius: 6px; font-size: 15px; font-family: inherit;
  background: var(--panel);
}
.search:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 2px rgba(107,58,0,.15); }

/* Filter row */
.filter-row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 10px 0 14px; }
.filter-row label { font-size: 13px; color: var(--muted); }
.filter-row select { padding: 6px 10px; border: 1px solid var(--rule); border-radius: 4px; background: var(--panel); font-family: inherit; font-size: 14px; }
.filter-row .count { margin-left: auto; color: var(--muted); font-size: 13px; }

/* Chip / tag */
.chip { display: inline-block; padding: 2px 9px; border-radius: 11px; background: var(--chip); font-size: 12px; color: var(--accent); margin: 0 3px 3px 0; font-family: monospace; }

/* Map */
.map-wrap { background: var(--panel); border: 1px solid var(--rule); border-radius: 6px; padding: 12px; box-shadow: var(--shadow); }
.map-svg { width: 100%; height: auto; display: block; background: #e5edf2; border-radius: 4px; }
.legend { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 10px; font-size: 13px; color: var(--muted); align-items: center; }
.legend .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; vertical-align: middle; background: var(--accent); }

/* Formula visualisation */
.formula-block {
  background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px;
  padding: 16px; margin: 12px 0; overflow-x: auto;
}
.formula-row { display: grid; grid-template-columns: 200px 220px 1fr; gap: 10px; padding: 8px 4px; border-bottom: 1px dashed var(--rule); align-items: center; }
.formula-row:last-child { border-bottom: 0; }
.formula-row .form { font-family: monospace; font-weight: 700; color: var(--accent); font-size: 14px; }
.formula-row .role { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
.formula-row .gloss { font-size: 14px; color: var(--ink); }

/* Inscription detail dialog */
dialog#detail-dialog {
  border: none; border-radius: 8px; padding: 0;
  max-width: 720px; width: 92vw;
  box-shadow: 0 8px 40px rgba(0,0,0,.25);
  background: var(--panel);
}
dialog#detail-dialog::backdrop { background: rgba(0,0,0,.4); }
dialog .d-head { padding: 16px 22px; background: var(--bg-2); border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; align-items: center; }
dialog .d-head .ttl { font-size: 18px; font-weight: 700; color: var(--accent); }
dialog .d-head button { border: 0; background: transparent; font-size: 20px; cursor: pointer; padding: 4px 10px; }
dialog .d-body { padding: 18px 22px; }
dialog .d-body table { background: transparent; }
dialog .d-body th { background: transparent; cursor: default; }
dialog .d-body th { width: 130px; color: var(--muted); font-weight: 500; }

/* Section divider */
.divider { border-top: 1px solid var(--rule); margin: 28px 0; }

/* Note */
.note { background: var(--panel-2); border-left: 3px solid var(--accent); padding: 10px 14px; margin: 8px 0; font-size: 14px; color: var(--muted); }
.note.warn { border-left-color: var(--warn); }
.note.bad { border-left-color: var(--bad); }

/* Citation list */
.cite-list { columns: 2; column-gap: 30px; }
@media (max-width: 760px) { .cite-list { columns: 1; } }
.cite-list a { display: block; padding: 4px 0; font-size: 13px; color: var(--accent4); text-decoration: none; break-inside: avoid; }
.cite-list a:hover { text-decoration: underline; }

/* Print */
@media print {
  aside.nav { display: none; }
  .page { display: block !important; }
  body { background: #fff; }
  main { padding: 18px; }
}
"""


# ---------------------------------------------------------------------------
# HTML assembly: page bodies
# ---------------------------------------------------------------------------


def page_overview(stats: dict, glossary: list) -> str:
    rows = [
        ("Inscriptions", stats.get("n_inscriptions", "–")),
        ("Tokens", stats.get("total_sign_tokens", "–")),
        ("Unique words", stats.get("n_unique_words", "–")),
        ("Unique signs", stats.get("n_unique_signs", "–")),
        ("Sites", stats.get("n_sites", "–")),
        ("Scribes", stats.get("n_scribes", "–")),
        ("Periods", stats.get("n_periods", "–")),
        ("Supports", stats.get("n_supports", "–")),
    ]
    stat_html = "".join(
        f'<div class="stat"><div class="num">{v:,}</div><div class="lbl">{html.escape(k)}</div></div>'
        if isinstance(v, int) else
        f'<div class="stat"><div class="num">{html.escape(str(v))}</div><div class="lbl">{html.escape(k)}</div></div>'
        for k, v in rows
    )
    # Confidence rows for headline claims
    confidence_rows = [
        ("Arithmetic / admin / logogram decipherment", 7.5),
        ("Place names (PA-I-TO, KU-NI-SU, ...)", 8.0),
        ("Tyrsenian phonotactic / typological match", 7.0),
        ("Phaistos sign-02 word-initial (BH-FDR survives)", 7.0),
        ("Morphological case system (-SI/-TI/-NA/-TE/-RE)", 6.0),
        ("Morphological match with Tyrsenian", 6.0),
        ("A-TA demonstrative = Etruscan ita", 5.0),
        ("Sign *301 = JO", 5.0),
        ("Form A/B case-alternation paradigm (Fisher p=0.14)", 3.5),
        ("Specific lexical cognates (SI-KA, MU-RU, MA-RU)", 3.0),
        ("-KE as productive past-tense marker", 3.0),
        ("Minoan = Tyrsenian (genetic, close sister)", 3.0),
        ("Hurrian hypothesis (REFUTED)", 1.0),
        ("Semitic hypothesis (REFUTED)", 1.0),
        ("Greek-as-Linear-A (REFUTED)", 1.0),
    ]
    conf_html = ""
    for lbl, score in confidence_rows:
        pct = score * 10
        conf_html += (
            f'<div class="conf-row">'
            f'<div class="lbl">{html.escape(lbl)}</div>'
            f'<div class="val">{score:.1f}/10</div>'
            f'<div class="conf-bar"><div class="fill" style="width:{pct:.0f}%"></div></div>'
            f'</div>'
        )

    # Tier summary table
    tier_summary_html = '<table class="compact"><thead><tr><th>Tier</th><th>Count</th><th>Description</th></tr></thead><tbody>'
    tier_descs = {
        "Confirmed": "Direct arithmetic / bilingual proof",
        "High": "Strong morphological / cognate evidence",
        "Moderate": "Plausible Tyrsenian cognate",
        "Speculative": "Pre-Greek substrate candidate",
        "Functional": "Structural role known, meaning opaque",
    }
    for tier in glossary:
        nm = tier["name"]
        tier_summary_html += (
            f'<tr><td><span class="tier {nm.lower()}">{html.escape(nm)}</span></td>'
            f'<td>{tier["count"]}</td>'
            f'<td>{html.escape(tier_descs.get(nm, ""))}</td></tr>'
        )
    tier_summary_html += "</tbody></table>"

    return f"""
<div id="page-overview" class="page active">
  <h1>Linear A — Project Dashboard</h1>
  <p class="lead">Computational decipherment of Minoan, the language of Bronze Age Crete (c. 1800–1450 BCE).
  93+ analyses, 1,721 inscriptions, 71-entry glossary, calibrated to Round 22 (April 2026).</p>

  <h2>Corpus statistics</h2>
  <div class="stats-grid">{stat_html}</div>

  <h2>The headline finding</h2>
  <div class="panel">
    <p><strong>Minoan is a language of Tyrsenian phonotactic and morphological TYPE</strong>
    (confidence 7/10, independently corroborated by a vocabulary-free ML classifier with 400 bootstrap
    resamples: Tyrsenian wins 90.2% cosine / 100% Euclidean; Hurrian last 10/10; Anatolian 8–9).</p>
    <p>However, <strong>basic vocabulary is not preserved</strong> from any attested Tyrsenian source
    (Swadesh test: 0/149 multi-sign matches), so whether this TYPE match reflects a common ancestor
    (genetic Tyrsenian) or long areal convergence cannot be decided from the corpus.</p>
    <p>Grammatical structure is approximately 65% understood; lexicon remains largely opaque.</p>
  </div>

  <h2>Calibrated confidence (Round 22)</h2>
  <div class="panel">{conf_html}</div>

  <h2>Glossary tiers (71 entries)</h2>
  <div class="panel">{tier_summary_html}
    <p style="margin-top:8px"><a href="#" data-nav="glossary">Browse the full glossary &rarr;</a></p>
  </div>

  <h2>Quick search</h2>
  <div class="panel">
    <input type="search" id="overview-search" class="search"
           placeholder="Search for a word, sign, place, or finding (e.g. KU-RO, SA-SA-RA, Phaistos)"
           autocomplete="off">
    <div id="overview-search-results" style="margin-top:10px"></div>
  </div>
</div>
"""


def page_corpus() -> str:
    return """
<div id="page-corpus" class="page">
  <h1>Corpus browser</h1>
  <p class="lead">All 1,721 inscriptions. Click a row for full transliteration and metadata.
  Sort by clicking column headers. Filter by site, support, period.</p>

  <div class="panel">
    <div class="filter-row">
      <input type="search" id="corpus-search" class="search" placeholder="Search inscription ID or word (e.g. HT1, KU-RO)" style="max-width: 360px;">
      <label>Site:
        <select id="filter-site"><option value="">All</option></select>
      </label>
      <label>Support:
        <select id="filter-support"><option value="">All</option></select>
      </label>
      <label>Period:
        <select id="filter-period"><option value="">All</option></select>
      </label>
      <span class="count" id="corpus-count">–</span>
    </div>
    <div style="max-height: 70vh; overflow: auto; border: 1px solid var(--rule); border-radius: 4px;">
      <table id="corpus-table" class="compact">
        <thead>
          <tr>
            <th data-sort="name">ID</th>
            <th data-sort="site">Site</th>
            <th data-sort="support">Support</th>
            <th data-sort="context">Period</th>
            <th data-sort="n_signs">Signs</th>
            <th data-sort="trans">First words</th>
          </tr>
        </thead>
        <tbody id="corpus-tbody"></tbody>
      </table>
    </div>
  </div>
</div>

<dialog id="detail-dialog">
  <div class="d-head">
    <div class="ttl" id="detail-title">–</div>
    <button onclick="document.getElementById('detail-dialog').close()" aria-label="Close">×</button>
  </div>
  <div class="d-body" id="detail-body"></div>
</dialog>
"""


def page_hypotheses() -> str:
    return """
<div id="page-hypotheses" class="page">
  <h1>Hypothesis tracker</h1>
  <p class="lead">Each candidate language family scored on falsifiable evidence.
  Confidence is calibrated through red-team review (Round 22).</p>

  <div class="hypo">
    <div class="hypo-card partial">
      <div class="head">
        <span class="ttl">Tyrsenian (Etruscan / Lemnian / Eteocretan family) — TYPE match</span>
        <span class="verdict partial">7/10 partial</span>
      </div>
      <div class="hypo-score"><div class="bar"><div class="fill warn" style="width:70%"></div></div><div class="num">7.0/10</div></div>
      <ul>
        <li><strong>Pro:</strong> ML phonotactic classifier (vocabulary-free, 400 resamples): Tyrsenian wins 90.2% cosine / 100% Euclidean</li>
        <li><strong>Pro:</strong> Hurrian ranks last 10/10 in 100% of resamples; Anatolian 8–9</li>
        <li><strong>Pro:</strong> Eteocretan, Lemnian, Etruscan always occupy top-3 rank-space</li>
        <li><strong>Pro:</strong> Five-case morphology (-SI, -TI, -NA, -TE, -RE) parallels Etruscan</li>
        <li><strong>Pro:</strong> Demonstrative A-TA / TA-NA matches Etruscan ita / Eteocretan et</li>
        <li><strong>Pro:</strong> Pyrgi-tablet-like dedicatory libation formula</li>
        <li><strong>Con:</strong> Swadesh basic vocabulary 0/149 multi-sign matches — basic vocab NOT preserved</li>
        <li><strong>Con:</strong> Etruscan lexical cognates 24/88 indistinguishable from CV chance (p=0.85)</li>
        <li><strong>Verdict:</strong> Phonotactic / morphological TYPE confirmed; close genetic sisterhood NOT supported.</li>
      </ul>
    </div>

    <div class="hypo-card refuted">
      <div class="head">
        <span class="ttl">Hurrian</span>
        <span class="verdict refuted">refuted</span>
      </div>
      <div class="hypo-score"><div class="bar"><div class="fill bad" style="width:10%"></div></div><div class="num">1.0/10</div></div>
      <ul>
        <li><strong>Con:</strong> 6/10 Hurrian numbers absent from the corpus</li>
        <li><strong>Con:</strong> Core vocabulary missing: ewri "lord", eni "god", tuppi "tablet", purli "temple", tamgari "merchant"</li>
        <li><strong>Con:</strong> No Hurrian deity names present</li>
        <li><strong>Con:</strong> No Suffixaufnahme detected anywhere in the morphology</li>
        <li><strong>Con:</strong> ML classifier ranks Hurrian DEAD LAST (10/10) in 100% of 400 bootstrap resamples</li>
      </ul>
    </div>

    <div class="hypo-card refuted">
      <div class="head">
        <span class="ttl">Indo-European (Mycenaean Greek / Anatolian)</span>
        <span class="verdict refuted">refuted</span>
      </div>
      <div class="hypo-score"><div class="bar"><div class="fill bad" style="width:10%"></div></div><div class="num">1.0/10</div></div>
      <ul>
        <li><strong>Con:</strong> Vowel distribution (/o/ = 5.8%) incompatible with balanced 5-vowel IE systems</li>
        <li><strong>Con:</strong> Greek admin vocabulary (WA-NA-KA, RA-WA-KE-TA) entirely absent</li>
        <li><strong>Con:</strong> Core Greek content words (WI-NO, PO-ME, PO-SE-DA-O) entirely absent</li>
        <li><strong>Con:</strong> Anatolian (Hittite, Luwian) ranks 8–9 in the ML classifier</li>
        <li><strong>Note:</strong> Mycenaean Greek phonotactic rank-2 is a Linear-A-inherited syllabary artefact, NOT evidence Linear A is Greek.</li>
      </ul>
    </div>

    <div class="hypo-card refuted">
      <div class="head">
        <span class="ttl">Semitic</span>
        <span class="verdict refuted">refuted</span>
      </div>
      <div class="hypo-score"><div class="bar"><div class="fill bad" style="width:10%"></div></div><div class="num">1.0/10</div></div>
      <ul>
        <li><strong>Con:</strong> No Semitic deity names (Baal, Ashera) present</li>
        <li><strong>Con:</strong> No root-and-pattern morphology detectable</li>
        <li><strong>Con:</strong> Diagnostic lexical items (yayin "wine", shemen "oil", melek "king") absent in an oil-heavy corpus</li>
        <li><strong>Note:</strong> A handful of admin terms (KA-RO-PA3, SU-PA3-RA, QA-PA3) appear to be NE loanwords for vessels — loan layer, not the language.</li>
      </ul>
    </div>

    <div class="hypo-card partial">
      <div class="head">
        <span class="ttl">Pre-Greek substrate (loanwords into Greek)</span>
        <span class="verdict partial">5/10 partial</span>
      </div>
      <div class="hypo-score"><div class="bar"><div class="fill warn" style="width:50%"></div></div><div class="num">5.0/10</div></div>
      <ul>
        <li><strong>Pro:</strong> 21 strong contextual matches found by substrate sweep (KU-RU-KU=krokos, PU-KO=pyrgos, KO-RU=korys, ...)</li>
        <li><strong>Pro:</strong> Place-name suffixes (-TO, -SU, -TA) match attested pre-Greek toponymic endings</li>
        <li><strong>Caveat:</strong> Each match is single-attestation and ad hoc; collective rate not significance-tested.</li>
      </ul>
    </div>

    <div class="hypo-card refuted">
      <div class="head">
        <span class="ttl">Language isolate</span>
        <span class="verdict refuted">unfalsifiable</span>
      </div>
      <ul>
        <li><strong>Con:</strong> Trivially compatible with any data — contributes no testable predictions</li>
        <li><strong>Con:</strong> Doesn't help us read the corpus</li>
      </ul>
    </div>
  </div>
</div>
"""


def page_formula() -> str:
    rows = [
        ("A-TA-I-*301-WA-JA", "DEM + theonym + case", "“This deity *301-Wa” (demonstrative + divine name in Form A)"),
        ("JA-DI-KI-TU",       "ART + place + GEN",   "“of Mt. Dikte” (article + sacred mountain epithet)"),
        ("JA-SA-SA-RA-ME",    "VOC + Lady + 3SG.PRON", "“O Lady, she” (Anatolian-style ishasara “Lady” + enclitic pronoun -ME)"),
        ("U-NA-KA-NA-SI",     "VERB + PERT.OBJ",     "“dedicated for KA-NA” (deictic prefix U- + verb stem + object in pertinentive -SI)"),
        ("I-PI-NA-MA",        "LOC.PHRASE",          "“in PI-NA” (locative preposition I- + place name)"),
        ("SI-RU-TE",          "LOC.CLOSING",         "“at SI-RU” (closing locative with allative -TE)"),
    ]
    rows_html = "".join(
        f'<div class="formula-row">'
        f'<div class="form">{html.escape(form)}</div>'
        f'<div class="role">{html.escape(role)}</div>'
        f'<div class="gloss">{html.escape(gloss)}</div>'
        f'</div>'
        for form, role, gloss in rows
    )
    return f"""
<div id="page-formula" class="page">
  <h1>Libation formula decoder</h1>
  <p class="lead">Best-available reading of the canonical Minoan libation formula
  (most fully attested on IOZa2 from Mount Iouktas). Confidence: structure ~60%, specific meanings ~20%.</p>

  <div class="panel">
    <h3>IOZa2 — canonical libation formula</h3>
    <div class="formula-block">{rows_html}</div>
    <div class="note">Each row shows the Linear A form, its grammatical role, and the best gloss.
    Reading order is top→bottom, mirroring the inscription's surface ordering on the stone vessel.</div>
  </div>

  <h2>Form A vs Form B alternation</h2>
  <div class="panel">
    <p>The formula's first slot alternates between two case-marker patterns. We read Form A as a
    <em>dedicatory</em> form (the deity is the dedicand) and Form B as a <em>locative</em> form
    (the place is the dedicand).</p>

    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 12px 0;">
      <div style="background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; padding: 14px;">
        <h3 style="margin:0; color: var(--accent3);">Form A — dedicatory</h3>
        <p style="margin: 6px 0;"><span class="chip">-JA</span> case marker</p>
        <p style="margin: 6px 0;">Pattern: <strong>DEM + THEONYM-JA + LADY + VERB-OBJ</strong></p>
        <p style="margin: 6px 0; font-size: 13px; color: var(--muted);">"this deity X dedicated for Y"</p>
      </div>
      <div style="background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; padding: 14px;">
        <h3 style="margin:0; color: var(--accent4);">Form B — locative</h3>
        <p style="margin: 6px 0;"><span class="chip">-E</span> case marker</p>
        <p style="margin: 6px 0;">Pattern: <strong>DEM + PLACE-E + LADY + VERB-OBJ</strong></p>
        <p style="margin: 6px 0; font-size: 13px; color: var(--muted);">"at this place X (we) dedicated for Y"</p>
      </div>
    </div>

    <div class="note warn">Caveat: the Form A / Form B alternation paradigm rests on only 4 triple-observations.
    Fisher exact p=0.14 — NOT statistically significant. The pattern is suggestive but not proven.</div>
  </div>

  <h2>Recurring formula vocabulary</h2>
  <div class="panel">
    <p>The libation formula is attested on 36+ ritual objects (stone vessels, libation tables, metal axes).
    Across attestations, certain words recur reliably:</p>
    <ul>
      <li><span class="chip">A-TA-I-*301-WA-JA</span> — the opening deity invocation (Form A)</li>
      <li><span class="chip">JA-SA-SA-RA-ME</span> — the divine title "O Lady" + 3SG enclitic <em>-ME</em></li>
      <li><span class="chip">JA-DI-KI-TE</span> / <span class="chip">JA-DI-KI-TU</span> — Mt. Dikte epithet</li>
      <li><span class="chip">I-DA-MA-TE</span> — Mother Ida (alternate goddess title, Arkalochori bronze axes)</li>
      <li><span class="chip">U-NA-KA-NA-SI</span> — "dedicated for KA-NA" (the verb-phrase core)</li>
    </ul>
  </div>
</div>
"""


def build_map_svg(site_counts: dict) -> str:
    """Build an SVG map with site dots scaled by inscription count."""
    # Plate-carrée: lon -> x, lat -> y
    # We show two regions: a wide overview (lon 22..36, lat 30..41) and a Crete inset.
    W, H = 980, 540
    # Map lon: 22..36 -> 0..W;  lat: 41..30 -> 0..H (south is down)
    lon_min, lon_max = 22.0, 36.0
    lat_min, lat_max = 30.0, 41.0

    def project(lon, lat):
        x = (lon - lon_min) / (lon_max - lon_min) * W
        y = (lat_max - lat) / (lat_max - lat_min) * H
        return x, y

    # Stylised land outlines (approximate). Just colour fills to give context.
    # Crete bounding box approximate:
    cx1, cy1 = project(23.5, 35.7)
    cx2, cy2 = project(26.3, 34.9)
    # Mainland Greece approximate:
    gx1, gy1 = project(22.0, 39.0)
    gx2, gy2 = project(24.2, 36.5)
    # Cyclades approximate (between Crete and mainland):
    yx1, yy1 = project(24.0, 38.0)
    yx2, yy2 = project(26.0, 36.6)
    # Anatolian coast approximate:
    ax1, ay1 = project(26.5, 41.0)
    ax2, ay2 = project(28.5, 36.5)
    # Levant approximate:
    lx1, ly1 = project(34.0, 33.0)
    lx2, ly2 = project(36.0, 30.0)

    landfills = []
    # Light blue background (sea) is in CSS. We just paint approximate land masses.
    for (x1, y1, x2, y2, label) in [
        (cx1, cy1, cx2, cy2, "Crete"),
        (gx1, gy1, gx2, gy2, "Mainland"),
        (yx1, yy1, yx2, yy2, "Cyclades"),
        (ax1, ay1, ax2, ay2, "Anatolia"),
        (lx1, ly1, lx2, ly2, "Levant"),
    ]:
        # ellipse for landmass, centered on bounding box
        ecx = (x1 + x2) / 2
        ecy = (y1 + y2) / 2
        rx = abs(x2 - x1) / 2 + 6
        ry = abs(y2 - y1) / 2 + 6
        landfills.append(
            f'<ellipse cx="{ecx:.1f}" cy="{ecy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#d8d2bd" stroke="#a0997f" stroke-width="0.5"/>'
            f'<text x="{ecx:.1f}" y="{ecy + ry + 14:.1f}" font-size="11" fill="#6b6b6b" text-anchor="middle" font-family="serif" font-style="italic">{label}</text>'
        )

    dots = []
    labels = []
    # Sort by count so big dots draw last (on top)
    items = sorted(site_counts.items(), key=lambda x: x[1])
    for site, n in items:
        coords = SITE_COORDS.get(site)
        if not coords:
            continue
        lon, lat = coords
        if not (lon_min <= lon <= lon_max and lat_min <= lat <= lat_max):
            continue
        x, y = project(lon, lat)
        # Dot radius: log scale, min 3, max 22
        import math
        r = max(3, min(22, 3 + math.sqrt(n) * 0.9))
        cretan_site = cretan(site)
        color = "#6b3a00" if cretan_site else "#8b1a1a"
        dots.append(
            f'<circle data-site="{html.escape(site)}" data-count="{n}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" '
            f'fill="{color}" fill-opacity="0.7" stroke="#333" stroke-width="0.7" '
            f'class="map-dot" style="cursor:pointer"><title>{html.escape(site)}: {n} inscriptions</title></circle>'
        )
        # Label only the top-N sites to avoid clutter
        if n >= 8:
            tx = x + r + 3
            ty = y + 3
            labels.append(
                f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="11" fill="#1a1a1a" font-family="serif">{html.escape(site)} ({n})</text>'
            )

    return f"""
<svg class="map-svg" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Linear A site map">
  <rect width="{W}" height="{H}" fill="#e5edf2"/>
  {''.join(landfills)}
  {''.join(dots)}
  {''.join(labels)}
  <!-- Scale legend -->
  <g transform="translate(20,{H-50})">
    <text x="0" y="0" font-size="11" fill="#1a1a1a" font-family="serif" font-weight="bold">Dot size = sqrt(inscription count)</text>
    <circle cx="20" cy="20" r="3" fill="#6b3a00" fill-opacity="0.7"/>
    <text x="32" y="24" font-size="11" fill="#1a1a1a">1</text>
    <circle cx="80" cy="20" r="9" fill="#6b3a00" fill-opacity="0.7"/>
    <text x="95" y="24" font-size="11" fill="#1a1a1a">~50</text>
    <circle cx="160" cy="20" r="22" fill="#6b3a00" fill-opacity="0.7"/>
    <text x="190" y="24" font-size="11" fill="#1a1a1a">1110 (Haghia Triada)</text>
  </g>
</svg>
"""


def page_map(site_counts: dict) -> str:
    svg = build_map_svg(site_counts)
    # Per-site list
    rows = []
    for site, n in sorted(site_counts.items(), key=lambda x: -x[1]):
        is_cretan = "Crete" if cretan(site) else "Overseas"
        rows.append(
            f'<tr><td>{html.escape(site)}</td><td>{n}</td><td>{is_cretan}</td></tr>'
        )
    table = (
        '<table class="compact"><thead><tr><th>Site</th><th>Inscriptions</th><th>Region</th></tr></thead><tbody>'
        + ''.join(rows) + '</tbody></table>'
    )
    return f"""
<div id="page-map" class="page">
  <h1>Site map — Cretan and overseas</h1>
  <p class="lead">Linear A inscriptions are concentrated in central and eastern Crete (Haghia Triada
  alone holds 1,110 inscriptions). 46+ inscriptions across 12 overseas sites attest Minoan presence
  abroad — Thera (pre-1628 BCE), Miletos (Anatolia), Tel Lakhish + Tel Haror (Israel), Samothrace.</p>

  <div class="map-wrap">
    {svg}
    <div class="legend">
      <span><span class="dot" style="background:#6b3a00"></span>Cretan site</span>
      <span><span class="dot" style="background:#8b1a1a"></span>Overseas site</span>
      <span style="margin-left:auto">Hover or click a dot for details.</span>
    </div>
  </div>

  <h2>Per-site totals</h2>
  <div class="panel" style="max-height: 60vh; overflow:auto">{table}</div>
</div>
"""


def page_grammar() -> str:
    return """
<div id="page-grammar" class="page">
  <h1>Minoan grammar — at a glance</h1>
  <p class="lead">Reconstructed from corpus-internal evidence + Tyrsenian comparison.
  Approximately 65% of the grammatical framework is recovered with high confidence.</p>

  <h2>Phonology</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Domain</th><th>Reconstruction</th><th>Tier</th></tr></thead>
      <tbody>
        <tr><td>Vowel inventory</td><td>/a/ 40%, /i/ 23%, /u/ 17%, /e/ 14%, /o/ 6% — core 3-vowel + marginal /e,o/</td><td><span class="tier confirmed">T1</span></td></tr>
        <tr><td>Consonant inventory</td><td>p, t, k, q, s, z, m, n, l/r (no contrast), w, j</td><td><span class="tier high">T2</span></td></tr>
        <tr><td>Syllable shape</td><td>(C)V only — no codas, no complex onsets</td><td><span class="tier confirmed">T1</span></td></tr>
        <tr><td>Voicing</td><td>Single-stop series — rules out Hurrian, compatible with Tyrsenian</td><td><span class="tier high">T2</span></td></tr>
        <tr><td>Hapax ratio</td><td>83.9% of vocabulary — extreme agglutinative signature</td><td><span class="tier confirmed">T1</span></td></tr>
      </tbody>
    </table>
  </div>

  <h2>Case system</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Case</th><th>Suffix</th><th>Meaning</th><th>Tokens</th><th>Tyrsenian parallel</th></tr></thead>
      <tbody>
        <tr><td>Absolutive</td><td>(zero)</td><td>nominative / direct</td><td>—</td><td>Etruscan zero-marked</td></tr>
        <tr><td>Pertinentive</td><td><span class="chip">-SI</span></td><td>"for / belonging to"</td><td>36</td><td>Etruscan -si</td></tr>
        <tr><td>Locative</td><td><span class="chip">-TI</span></td><td>"at / in"</td><td>45</td><td>Etruscan -thi</td></tr>
        <tr><td>Pertinentive II / Adj</td><td><span class="chip">-NA</span></td><td>"of / from / belonging to"</td><td>54</td><td>Etruscan, Eteocretan -na</td></tr>
        <tr><td>Allative</td><td><span class="chip">-TE</span></td><td>"to / toward"</td><td>44</td><td>Etruscan -te</td></tr>
        <tr><td>Dative / Genitive II</td><td><span class="chip">-RE</span></td><td>"to / of"</td><td>44</td><td>Etruscan -e/-ra</td></tr>
      </tbody>
    </table>
    <div class="note">Case-assignments are by analogy with Etruscan; positional/syntactic evidence is consistent
    with these readings, but direct semantic proof (a bilingual) is unavailable.</div>
  </div>

  <h2>Prefix system</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Prefix</th><th>Function</th><th>Examples</th></tr></thead>
      <tbody>
        <tr><td><span class="chip">JA-</span></td><td>article / vocative on theonyms</td><td>JA-SA-SA-RA, JA-DI-KI-TE</td></tr>
        <tr><td><span class="chip">A-</span></td><td>article variant</td><td>A-SA-SA-RA, A-TA-I-*301</td></tr>
        <tr><td><span class="chip">I-</span></td><td>preposition "in / to"</td><td>I-DA-MA-TE, I-PI-NA-MA</td></tr>
        <tr><td><span class="chip">U-</span> / <span class="chip">U-NA-</span></td><td>verbal / directional prefix</td><td>U-NA-KA-NA-SI</td></tr>
        <tr><td><span class="chip">A-TA-</span> / <span class="chip">TA-NA-</span></td><td>demonstrative</td><td>A-TA-I-*301-WA-JA, TA-NA-RA-TE-U-TI</td></tr>
        <tr><td><span class="chip">SE-</span> / <span class="chip">MI-</span></td><td>derivational (function unclear)</td><td>SE-TO-I-JA, MI-NU-TE</td></tr>
      </tbody>
    </table>
  </div>

  <h2>Verb root candidates</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Form</th><th>Meaning</th><th>Confidence</th><th>Evidence</th></tr></thead>
      <tbody>
        <tr><td><span class="chip">U-NA-KA-NA-SI</span></td><td>"dedicated for KA-NA"</td><td><span class="tier moderate">moderate</span></td><td>Verb-final position in formula; recurs in 5+ attestations</td></tr>
        <tr><td><span class="chip">TU-RU-SA</span></td><td>"gave"?</td><td><span class="tier moderate">moderate</span></td><td>KOZa1 closing position; Etruscan turuce "(s)he gave"</td></tr>
        <tr><td><span class="chip">MU-RU</span></td><td>"dedicated"</td><td><span class="tier moderate">moderate</span></td><td>HT3, HT46a; Etruscan mulu</td></tr>
        <tr><td><span class="chip">SI-KA</span></td><td>"inscribed/written"</td><td><span class="tier moderate">moderate</span></td><td>All 6× on HT nodules; Etruscan zic-a</td></tr>
        <tr><td><span class="chip">PA-RE</span></td><td>"offered"?</td><td><span class="tier speculative">speculative</span></td><td>HT4; Etruscan fler (p~f sound shift)</td></tr>
      </tbody>
    </table>
    <div class="note warn"><strong>-KE past tense — DOWNGRADED in Round 22.</strong> Only 7 distinct lexemes
    in the entire corpus carry -KE. Open-exploration analysis suggests these are fossilised forms rather than
    a productive past-tense morpheme. A true past-tense suffix would recur on dozens of distinct stems.
    Confidence: 3/10 (was 5–6/10).</div>
  </div>

  <h2>Canonical templates</h2>
  <div class="panel">
    <p><strong>Admin entry:</strong> <span class="chip">NAME + COMMODITY-LOGOGRAM + QUANTITY</span><br>
    Example: <code>KI-DA-RO GRA 20</code> = "KI-DA-RO, grain, 20 (units)"</p>
    <p><strong>Dedication schema:</strong> <span class="chip">DEM + THEONYM + VERB + PERT-OBJ</span><br>
    Example: <code>A-TA-I-*301-WA-JA JA-SA-SA-RA-ME U-NA-KA-NA-SI</code> = "this (deity) Lady (she) dedicated-for-X"</p>
  </div>
</div>
"""


def page_glossary(glossary: list) -> str:
    sections = []
    for tier in glossary:
        rows = []
        for entry in tier["entries"]:
            rows.append(
                f'<tr data-tier="{html.escape(tier["name"].lower())}">'
                f'<td><code>{html.escape(entry["form"])}</code></td>'
                f'<td>{html.escape(entry["meaning"])}</td>'
                f'<td style="font-size:12px; color: var(--muted);">{html.escape(entry["evidence"])}</td>'
                f'</tr>'
            )
        sections.append(
            f'<h3 style="margin-top:18px"><span class="tier {tier["name"].lower()}">{html.escape(tier["name"])}</span> '
            f'<span style="font-weight:400; color: var(--muted); margin-left:8px">{tier["count"]} entries</span></h3>'
            f'<table class="compact"><thead><tr><th style="width:170px">Form</th><th style="width:300px">Meaning</th><th>Evidence</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>'
        )
    return f"""
<div id="page-glossary" class="page">
  <h1>Minoan glossary — 71 entries</h1>
  <p class="lead">Every Linear A word/morpheme with evidence of meaning or function.
  Combined, these entries cover roughly 65% of the Minoan tokens in the corpus.</p>

  <div class="panel">
    <input type="search" id="glossary-search" class="search" placeholder="Search the glossary (e.g. KU-RO, demonstrative, Pertinentive, Dikte...)" autocomplete="off">
  </div>

  <div id="glossary-tables">{''.join(sections)}</div>
</div>
"""


def page_methodology() -> str:
    return """
<div id="page-methodology" class="page">
  <h1>Methodology</h1>
  <p class="lead">The decipherment uses eleven independent strategies, with explicit adversarial
  red-teaming and statistical significance testing. Round 22 (April 2026) added
  vocabulary-free ML classification, Swadesh basic-vocabulary testing, and BH-FDR-corrected significance.</p>

  <div class="panel">
    <h3>1. Statistical phonological profiling</h3>
    <p>Vowel frequencies, consonant distribution, hapax rate, word-length distribution. This establishes
    the language type without reference to any candidate cognate.</p>
    <p><strong>Result:</strong> 3-vowel core + marginal /e,o/, single-stop series, 83.9% hapax ratio,
    (C)V-only syllables — all rule out IE 5-vowel systems, rule out Hurrian voicing, support an
    agglutinative Tyrsenian-like type.</p>
  </div>

  <div class="panel">
    <h3>2. Comparative grammar</h3>
    <p>Morphological patterns extracted corpus-internally (case suffix paradigms, prefix systems,
    demonstrative paradigms) are then matched against candidate language families.</p>
    <p><strong>Result:</strong> Etruscan parallels are striking and systematic; Hurrian parallels
    fail every test; Greek parallels limited to post-conquest syllabary inheritance.</p>
  </div>

  <div class="panel">
    <h3>3. Structural parsing &amp; arithmetic verification</h3>
    <p>Tablets parsed into header / entry / total structure. Sums verified arithmetically (Σ entries = total)
    to confirm logogram readings and the metrology system.</p>
    <p><strong>Result:</strong> KU-RO = "total" (verified on HT 85a, HT 9a-b, HT 117, HT 13).
    Decimal integers + base-60 fraction system fully decoded.</p>
  </div>

  <div class="panel">
    <h3>4. Formulaic sequence mining</h3>
    <p>Repeated multi-word sequences across distinct inscriptions identify stock-phrases (libation
    formula, dedication patterns, admin headers).</p>
    <p><strong>Result:</strong> 36+ libation-formula attestations, 7 exact 3-grams, 15 repeated 2-grams.</p>
  </div>

  <div class="panel">
    <h3>5. Substrate matching</h3>
    <p>Pre-Greek vocabulary preserved in later Greek (the Beekes / Furnée etyma) is matched against
    Linear A words by phonotactic compatibility and contextual fit.</p>
    <p><strong>Result:</strong> 21 strong matches (KU-RU-KU=krokos, PU-KO=pyrgos, ...). Suggestive
    but each match is single-attestation.</p>
  </div>

  <div class="panel">
    <h3>6. Morphological paradigm reconstruction</h3>
    <p>For each productive stem, all attested affix combinations are tabulated. Stems with 3+ affixes
    yield the case paradigm. Stems with 2+ prefixes yield the prefix paradigm.</p>
    <p><strong>Result:</strong> 9 productive stems with 3+ affix combinations; 53 with 2+ prefixes.
    KA-NA, *301, SA-SA-RA show full paradigms.</p>
  </div>

  <div class="panel">
    <h3>7. Cross-script comparison</h3>
    <p>Linear A is related to Linear B (deciphered Greek), Cypro-Minoan (Cypriot Bronze Age, undeciphered),
    and Eteocretan (post-Bronze-Age Crete, written in Greek alphabet, undeciphered). Each comparison
    yields different evidence.</p>
    <p><strong>Result:</strong> Linear B reveals shared place names and the syllabary skeleton;
    Eteocretan provides a possible descendant grammar; Cypro-Minoan tests sister-script hypotheses.</p>
  </div>

  <div class="panel">
    <h3>8. Adversarial red-team review</h3>
    <p>Every claim is explicitly attacked: what would refute it? What's the random-chance baseline?
    Have we cherry-picked attestations? Confidence is calibrated DOWN where warranted.</p>
    <p><strong>Result:</strong> Several claims downgraded — Form A/B paradigm not statistically
    significant; -KE past tense fossilised, not productive; specific Etruscan cognates
    indistinguishable from CV chance.</p>
  </div>

  <div class="panel">
    <h3>9. ML phonotactic classifier (Round 22)</h3>
    <p>A vocabulary-free feature-vector model trained on 10 reference ancient languages (Eteocretan,
    Lemnian, Etruscan, Hurrian, Hittite, Luwian, Mycenaean Greek, ...) with 400 bootstrap resamples.
    Features: vowel frequencies, consonant frequencies, bigram entropy, mean word length, hapax rate,
    stem length, CV-ratio. NO candidate cognates used.</p>
    <p><strong>Result:</strong> Tyrsenian-family wins 90.2% (cosine) / 100% (Euclidean) of resamples.
    Hurrian rank 10/10 in 100% of resamples. Anatolian rank 8–9 in 100%. This is a typological,
    NOT a genetic, result — but it is the strongest typological evidence available.</p>
  </div>

  <div class="panel">
    <h3>10. Swadesh basic-vocabulary test (Round 22)</h3>
    <p>The Swadesh-100/200 list of basic vocabulary (body parts, pronouns, numbers, basic verbs)
    was searched against Linear A words for cognates with attested Tyrsenian languages
    (Etruscan, Lemnian) and others (Hurrian, Hittite, Luwian).</p>
    <p><strong>Result:</strong> 0/149 multi-sign matches. Basic vocabulary is NOT preserved.
    This is consistent with a deeply-divergent relative (older than Swadesh-100 retention windows),
    NOT with a close sister language. It is NOT evidence against the Tyrsenian TYPE match.</p>
  </div>

  <div class="panel">
    <h3>11. BH-FDR-corrected significance testing (Round 22)</h3>
    <p>Each hypothesis with quantitative claims was tested with appropriate randomisation /
    Fisher-exact / BH-FDR correction.</p>
    <p><strong>Result:</strong> Phaistos sign-02 word-initial test (19/19, p=2e-14) survives BH-FDR
    correction — that distributional signal is real. Etruscan lexical 24/88 indistinguishable from
    random CV (p=0.85). Form A/B alternation: Fisher p=0.14 (not significant).</p>
  </div>

  <h2>Honest limitations</h2>
  <div class="panel">
    <ol>
      <li>We cannot translate Linear A word-for-word — grammatical function recovered for most
      words, but specific lexical meanings remain opaque for 60%+ of content vocabulary.</li>
      <li>Lexical cognates do not exceed chance significantly. Only the morphological and
      phonotactic-type matches are strong.</li>
      <li>Basic-vocabulary retention is zero. Consistent with a deeply-divergent relative,
      not a close sister.</li>
      <li>The Form A/B case paradigm is not statistically significant at the sample size we have.</li>
      <li>-KE past tense is weak (7 distinct lexemes); most likely fossilised.</li>
      <li>No bilingual text exists. Without one, the language-family question cannot be definitively
      answered from the corpus alone.</li>
      <li>Sound-correspondence rules are not systematic. We apply p~f, h-drop, echo vowels ad hoc.
      The comparative-method standard (Ringe, Campbell) is not met.</li>
    </ol>
  </div>
</div>
"""


def page_citations(rows: list) -> str:
    # Sort alphabetically, deduplicate
    seen = set()
    items = []
    for r in rows:
        if r["name"] in seen:
            continue
        seen.add(r["name"])
        items.append(r)
    items.sort(key=lambda r: r["name"])
    body = ""
    for r in items:
        body += (
            f'<a href="analysis/{html.escape(r["name"])}.py" target="_blank" title="{html.escape(r["finding"])}">'
            f'<code>{html.escape(r["name"])}</code> — {html.escape(r["purpose"])}'
            f'</a>'
        )
    return f"""
<div id="page-citations" class="page">
  <h1>Citations — all analyses</h1>
  <p class="lead">{len(items)} computational analyses. Click any entry to open the source.
  Each .py script has a matching *_results.txt output file in <code>analysis/</code>.</p>

  <div class="panel">
    <input type="search" id="cite-search" class="search" placeholder="Filter analyses..." autocomplete="off">
    <div class="cite-list" id="cite-list" style="margin-top: 14px;">{body}</div>
  </div>

  <h2>Synthesis documents</h2>
  <div class="panel">
    <ul>
      <li><a href="FINDINGS.md" target="_blank"><code>FINDINGS.md</code></a> — Calibrated findings document</li>
      <li><a href="analysis/CONCLUSIONS.md" target="_blank"><code>CONCLUSIONS.md</code></a> — Executive summary</li>
      <li><a href="analysis/FINAL_REPORT.md" target="_blank"><code>FINAL_REPORT.md</code></a> — Comprehensive project report</li>
      <li><a href="analysis/MINOAN_GRAMMAR.md" target="_blank"><code>MINOAN_GRAMMAR.md</code></a> — Formal grammar reference</li>
      <li><a href="analysis/MASTER_INDEX.md" target="_blank"><code>MASTER_INDEX.md</code></a> — Browseable analysis index</li>
      <li><a href="bibliography_complete.md" target="_blank"><code>bibliography_complete.md</code></a> — External academic bibliography</li>
    </ul>
  </div>
</div>
"""


# ---------------------------------------------------------------------------
# Main HTML assembly
# ---------------------------------------------------------------------------


def build_html(stats, glossary, corpus_data, sites_in_corpus, supports_in_corpus,
               periods_in_corpus, analyses, top_words, top_signs, site_counts) -> str:
    # Sidebar nav
    nav = """
<aside class="nav">
  <div class="brand">
    <div class="title">LINEAR A</div>
    <div class="sub">Decipherment dashboard · Round 22</div>
  </div>
  <div class="nav-group">Browse</div>
  <ul class="nav-list">
    <li><a href="#" data-nav="overview" class="active">Overview</a></li>
    <li><a href="#" data-nav="corpus">Corpus browser</a></li>
    <li><a href="#" data-nav="map">Site map</a></li>
    <li><a href="#" data-nav="glossary">Glossary (71)</a></li>
  </ul>
  <div class="nav-group">Analysis</div>
  <ul class="nav-list">
    <li><a href="#" data-nav="hypotheses">Hypotheses</a></li>
    <li><a href="#" data-nav="formula">Libation formula</a></li>
    <li><a href="#" data-nav="grammar">Grammar</a></li>
    <li><a href="#" data-nav="methodology">Methodology</a></li>
    <li><a href="#" data-nav="citations">All analyses</a></li>
  </ul>
  <div class="nav-group">External</div>
  <ul class="nav-list">
    <li><a href="https://github.com/senegrom/LinA" target="_blank">GitHub repo</a></li>
    <li><a href="FINDINGS.md" target="_blank">FINDINGS.md</a></li>
  </ul>
</aside>
"""

    # Inline JSON data (kept lean — corpus is the biggest blob)
    data_blob = {
        "stats": stats,
        "glossary": glossary,
        "corpus": corpus_data,
        "sites": sorted(sites_in_corpus),
        "supports": sorted(supports_in_corpus),
        "periods": sorted(periods_in_corpus),
        "site_counts": site_counts,
        "top_words": top_words,
        "top_signs": top_signs,
    }
    data_json = json.dumps(data_blob, ensure_ascii=False, separators=(",", ":"))

    pages = [
        page_overview(stats, glossary),
        page_corpus(),
        page_map(site_counts),
        page_glossary(glossary),
        page_hypotheses(),
        page_formula(),
        page_grammar(),
        page_methodology(),
        page_citations(analyses),
    ]

    js = JS_BUNDLE  # defined below

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Linear A — Decipherment Dashboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Comprehensive computational decipherment of Linear A: 1721 inscriptions, 71 glossary entries, hypothesis tracking, libation formula decoder, sites map, and grammar.">
<style>{CSS}</style>
</head>
<body>
<div class="app">
{nav}
<main>
{''.join(pages)}
</main>
</div>
<script id="lina-data" type="application/json">{data_json}</script>
<script>{js}</script>
</body>
</html>
"""
    return html_doc


# ---------------------------------------------------------------------------
# JS bundle (embedded into final page)
# ---------------------------------------------------------------------------

JS_BUNDLE = r"""
(function () {
  'use strict';

  var DATA = JSON.parse(document.getElementById('lina-data').textContent);
  var qs = function (s, r) { return (r || document).querySelector(s); };
  var qsa = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // --- Navigation ---
  function showPage(name) {
    qsa('.page').forEach(function (p) { p.classList.remove('active'); });
    var page = qs('#page-' + name);
    if (page) page.classList.add('active');
    qsa('aside.nav a[data-nav]').forEach(function (a) {
      a.classList.toggle('active', a.getAttribute('data-nav') === name);
    });
    if (name && location.hash !== '#' + name) {
      try { history.replaceState(null, '', '#' + name); } catch (e) {}
    }
    window.scrollTo(0, 0);
  }
  qsa('a[data-nav]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      showPage(a.getAttribute('data-nav'));
    });
  });
  // initial page from hash
  if (location.hash) {
    var h = location.hash.replace('#', '');
    if (qs('#page-' + h)) showPage(h);
  }

  // --- Corpus browser ---
  function buildFilters() {
    function fill(id, vals) {
      var sel = qs(id);
      if (!sel) return;
      vals.forEach(function (v) {
        var o = document.createElement('option');
        o.value = v; o.textContent = v;
        sel.appendChild(o);
      });
    }
    fill('#filter-site', DATA.sites);
    fill('#filter-support', DATA.supports);
    fill('#filter-period', DATA.periods);
  }
  buildFilters();

  var sortKey = 'name';
  var sortAsc = true;

  function buildCorpus() {
    var search = (qs('#corpus-search').value || '').trim().toUpperCase();
    var fSite = qs('#filter-site').value;
    var fSup  = qs('#filter-support').value;
    var fPer  = qs('#filter-period').value;

    var rows = [];
    Object.keys(DATA.corpus).forEach(function (k) {
      var rec = DATA.corpus[k];
      rec._id = k;
      if (fSite && rec.site !== fSite) return;
      if (fSup && rec.support !== fSup) return;
      if (fPer && rec.context !== fPer) return;
      if (search) {
        var hay = (k + ' ' + (rec.trans || []).join(' ')).toUpperCase();
        if (hay.indexOf(search) === -1) return;
      }
      rows.push(rec);
    });
    rows.sort(function (a, b) {
      var av = a[sortKey], bv = b[sortKey];
      if (sortKey === 'trans') {
        av = (a.trans || []).join(' ');
        bv = (b.trans || []).join(' ');
      }
      if (sortKey === 'n_signs') {
        av = +av; bv = +bv;
      }
      if (av == null) av = '';
      if (bv == null) bv = '';
      if (av < bv) return sortAsc ? -1 : 1;
      if (av > bv) return sortAsc ? 1 : -1;
      return 0;
    });

    var tbody = qs('#corpus-tbody');
    tbody.innerHTML = '';
    var max = Math.min(rows.length, 600);  // limit DOM rows for perf
    for (var i = 0; i < max; i++) {
      var r = rows[i];
      var tr = document.createElement('tr');
      tr.style.cursor = 'pointer';
      tr.dataset.id = r._id;
      var firstWords = (r.trans || []).slice(0, 6).join(' / ');
      tr.innerHTML =
        '<td><code>' + escapeHtml(r._id) + '</code></td>' +
        '<td>' + escapeHtml(r.site) + '</td>' +
        '<td>' + escapeHtml(r.support) + '</td>' +
        '<td>' + escapeHtml(r.context) + '</td>' +
        '<td>' + (r.n_signs || (r.trans || []).length) + '</td>' +
        '<td style="font-family:monospace; font-size:12px;">' + escapeHtml(firstWords) + '</td>';
      tr.addEventListener('click', (function (id) {
        return function () { showDetail(id); };
      })(r._id));
      tbody.appendChild(tr);
    }
    qs('#corpus-count').textContent = rows.length + ' inscriptions' + (rows.length > max ? ' (showing ' + max + ')' : '');
  }

  function showDetail(id) {
    var rec = DATA.corpus[id];
    if (!rec) return;
    qs('#detail-title').textContent = id;
    var trans = (rec.trans || []).join(' ');
    var html = '<table class="compact"><tbody>'
      + '<tr><th>Site</th><td>' + escapeHtml(rec.site) + '</td></tr>'
      + '<tr><th>Support</th><td>' + escapeHtml(rec.support) + '</td></tr>'
      + '<tr><th>Period</th><td>' + escapeHtml(rec.context) + '</td></tr>'
      + '<tr><th>Scribe</th><td>' + escapeHtml(rec.scribe || '–') + '</td></tr>'
      + '<tr><th>Findspot</th><td>' + escapeHtml(rec.findspot || '–') + '</td></tr>'
      + '<tr><th>Tokens</th><td>' + (rec.n_signs || (rec.trans || []).length) + '</td></tr>'
      + '<tr><th>Transliteration</th><td style="font-family:monospace; font-size:13px; line-height: 1.7;">'
      + escapeHtml(trans) + '</td></tr>'
      + '</tbody></table>';
    html += '<p style="margin-top:14px"><a href="https://www.lineara.xyz/inscriptions/' + encodeURIComponent(id) + '.html" target="_blank">View on lineara.xyz &rarr;</a></p>';
    qs('#detail-body').innerHTML = html;
    var dlg = qs('#detail-dialog');
    if (typeof dlg.showModal === 'function') dlg.showModal();
    else { dlg.setAttribute('open', ''); }
  }

  // Sortable headers
  qsa('#corpus-table thead th').forEach(function (th) {
    th.addEventListener('click', function () {
      var k = th.getAttribute('data-sort');
      if (!k) return;
      if (sortKey === k) sortAsc = !sortAsc;
      else { sortKey = k; sortAsc = true; }
      buildCorpus();
    });
  });
  ['#corpus-search', '#filter-site', '#filter-support', '#filter-period'].forEach(function (s) {
    var el = qs(s);
    if (el) el.addEventListener('input', buildCorpus);
    if (el) el.addEventListener('change', buildCorpus);
  });
  buildCorpus();

  // --- Map dot click ---
  qsa('.map-dot').forEach(function (d) {
    d.addEventListener('click', function () {
      var site = d.getAttribute('data-site');
      qs('#filter-site').value = site;
      qs('#corpus-search').value = '';
      buildCorpus();
      showPage('corpus');
    });
  });

  // --- Glossary search ---
  qs('#glossary-search') && qs('#glossary-search').addEventListener('input', function (e) {
    var q = (e.target.value || '').toUpperCase();
    qsa('#glossary-tables tr[data-tier]').forEach(function (tr) {
      var txt = tr.textContent.toUpperCase();
      tr.style.display = (!q || txt.indexOf(q) !== -1) ? '' : 'none';
    });
  });

  // --- Citation list filter ---
  qs('#cite-search') && qs('#cite-search').addEventListener('input', function (e) {
    var q = (e.target.value || '').toLowerCase();
    qsa('#cite-list a').forEach(function (a) {
      a.style.display = (!q || a.textContent.toLowerCase().indexOf(q) !== -1) ? '' : 'none';
    });
  });

  // --- Overview search ---
  function escapeHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  qs('#overview-search') && qs('#overview-search').addEventListener('input', function (e) {
    var q = (e.target.value || '').trim().toUpperCase();
    var out = qs('#overview-search-results');
    if (!q || q.length < 2) { out.innerHTML = ''; return; }
    var hits = [];
    // search corpus
    Object.keys(DATA.corpus).forEach(function (k) {
      if (hits.length >= 30) return;
      var rec = DATA.corpus[k];
      var hay = (k + ' ' + rec.site + ' ' + (rec.trans || []).join(' ')).toUpperCase();
      if (hay.indexOf(q) !== -1) {
        hits.push({type: 'inscription', id: k, site: rec.site, summary: (rec.trans || []).slice(0, 5).join(' ')});
      }
    });
    // search glossary
    DATA.glossary.forEach(function (tier) {
      tier.entries.forEach(function (e) {
        if (hits.length >= 50) return;
        var hay = (e.form + ' ' + e.meaning + ' ' + e.evidence).toUpperCase();
        if (hay.indexOf(q) !== -1) {
          hits.push({type: 'glossary', form: e.form, meaning: e.meaning, tier: tier.name});
        }
      });
    });
    if (!hits.length) { out.innerHTML = '<div style="color: var(--muted)">No results.</div>'; return; }
    var html = '<table class="compact"><thead><tr><th style="width:80px">Type</th><th style="width:160px">Match</th><th>Detail</th></tr></thead><tbody>';
    hits.forEach(function (h) {
      if (h.type === 'inscription') {
        html += '<tr style="cursor:pointer" data-action="show-insc" data-id="' + escapeHtml(h.id) + '">'
          + '<td><span class="chip">inscription</span></td>'
          + '<td><code>' + escapeHtml(h.id) + '</code></td>'
          + '<td>' + escapeHtml(h.site) + ' — <span style="font-family:monospace; color:var(--muted); font-size:12px">' + escapeHtml(h.summary) + '</span></td></tr>';
      } else {
        html += '<tr>'
          + '<td><span class="tier ' + escapeHtml(h.tier.toLowerCase()) + '">' + escapeHtml(h.tier) + '</span></td>'
          + '<td><code>' + escapeHtml(h.form) + '</code></td>'
          + '<td>' + escapeHtml(h.meaning) + '</td></tr>';
      }
    });
    html += '</tbody></table>';
    out.innerHTML = html;
    qsa('#overview-search-results tr[data-action="show-insc"]').forEach(function (tr) {
      tr.addEventListener('click', function () {
        showDetail(tr.getAttribute('data-id'));
      });
    });
  });

})();
"""


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> int:
    log("Loading sources...")
    stats = read_json(INDEXES / "stats.json")
    if not stats:
        log("WARNING: stats.json missing — using defaults.")
        stats = {
            "n_inscriptions": 1721, "n_unique_words": 1437, "n_unique_signs": 497,
            "n_unique_bigrams": 1400, "n_sites": 53, "n_supports": 19,
            "n_scribes": 102, "n_periods": 12, "total_word_tokens": 5330,
            "total_sign_tokens": 7987,
        }

    glossary_raw = read_text(ANALYSIS / "comprehensive_glossary_results.txt")
    glossary = parse_glossary(glossary_raw) if glossary_raw else []
    log(f"Glossary: {sum(len(t['entries']) for t in glossary)} entries across {len(glossary)} tiers")

    master_raw = read_text(ANALYSIS / "MASTER_INDEX.md")
    analyses = parse_master_index(master_raw) if master_raw else []
    log(f"Analyses: {len(analyses)} catalogued")

    log("Loading corpus...")
    corpus_full = read_json(DATA / "lineara.xyz" / "inscriptions.json")
    corpus_data = extract_corpus(corpus_full)
    log(f"Corpus: {len(corpus_data)} inscriptions extracted")

    # Index helpers
    sites = set()
    supports = set()
    periods = set()
    site_counts = Counter()
    for rec in corpus_data.values():
        sites.add(rec["site"] or "Unknown")
        supports.add(rec["support"] or "Unknown")
        periods.add(rec["context"] or "Unknown")
        site_counts[rec["site"] or "Unknown"] += 1

    # Top words/signs
    top_words = read_json(INDEXES / "words_by_freq.json") or []
    top_signs = read_json(INDEXES / "signs_by_freq.json") or []
    if isinstance(top_words, list):
        top_words = top_words[:200]
    if isinstance(top_signs, list):
        top_signs = top_signs[:200]

    log("Building HTML...")
    html_doc = build_html(
        stats=stats,
        glossary=glossary,
        corpus_data=corpus_data,
        sites_in_corpus=sites,
        supports_in_corpus=supports,
        periods_in_corpus=periods,
        analyses=analyses,
        top_words=top_words,
        top_signs=top_signs,
        site_counts=dict(site_counts),
    )

    OUT.write_text(html_doc, encoding="utf-8")
    sz = OUT.stat().st_size
    log(f"Wrote {OUT} ({sz/1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
