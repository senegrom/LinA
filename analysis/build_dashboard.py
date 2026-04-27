"""
Build a single self-contained static HTML dashboard summarising the Linear A
project.  Reads the project's markdown / txt / json source files and emits
a browser-openable offline dashboard at analysis/dashboard.html.
"""

from __future__ import annotations

import html
import io
import json
import os
import re
import sys
from pathlib import Path


ROOT = Path(r"E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT = ANALYSIS / "dashboard.html"


# ---------------------------------------------------------------------------
# source loaders
# ---------------------------------------------------------------------------


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_json(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def log(msg: str) -> None:
    # ASCII-only: never print unicode to the Windows console.
    safe = msg.encode("ascii", "replace").decode("ascii")
    sys.stdout.write(safe + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# glossary parsing
# ---------------------------------------------------------------------------


def parse_glossary(raw: str):
    """Parse comprehensive_glossary_results.txt into tiered entries."""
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
        # Skip the underline rules that are ALL dashes (length >= 40 and only
        # hyphens / spaces); but keep lines that begin with "-" followed by
        # a letter (e.g. "-SI", "-TI").
        if set(stripped) <= {"-"} and len(stripped) >= 10:
            continue
        if stripped.startswith("Form "):
            continue
        # entry line: fixed-width columns, form ~21 chars, meaning ~46 chars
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
# libation formula parsing
# ---------------------------------------------------------------------------


FORMULA_RE = re.compile(r"^([A-Z0-9]+)\s+\[([^|]+)\|([^|]+)\|([^\]]*)\]\s*$")


def parse_formula_attestations(raw: str):
    """Parse c_results.txt -> list of {id, site, support, context, text}."""
    lines = raw.splitlines()
    results = []
    i = 0
    in_attest = False
    while i < len(lines):
        line = lines[i]
        if "ALL LIBATION FORMULA ATTESTATIONS" in line:
            in_attest = True
            i += 1
            continue
        if in_attest and line.startswith("=========="):
            break
        if in_attest:
            m = FORMULA_RE.match(line)
            if m:
                ident = m.group(1)
                site = m.group(2).strip()
                support = m.group(3).strip()
                context = m.group(4).strip()
                # next non-empty line is text
                j = i + 1
                text = ""
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines):
                    text = lines[j].strip()
                    i = j
                results.append({
                    "id": ident,
                    "site": site,
                    "support": support,
                    "context": context,
                    "text": text,
                })
        i += 1
    return results


# ---------------------------------------------------------------------------
# MASTER_INDEX parsing
# ---------------------------------------------------------------------------


MASTER_ROW_RE = re.compile(r"^\|\s*`([^`]+)`\s*(?:\[[^\]]+\])?\s*\|\s*([^|]+)\|\s*([^|]+)\|")


def parse_master_index(raw: str):
    """Parse the analyses table into a list of rows."""
    rows = []
    seen = set()
    for line in raw.splitlines():
        m = MASTER_ROW_RE.match(line)
        if not m:
            continue
        name = m.group(1).strip()
        purpose = m.group(2).strip()
        finding = m.group(3).strip()
        if name in seen:
            # duplicate rows in the index: prefer longer finding
            for r in rows:
                if r["name"] == name and len(finding) > len(r["finding"]):
                    r["purpose"] = purpose
                    r["finding"] = finding
            continue
        seen.add(name)
        rows.append({"name": name, "purpose": purpose, "finding": finding})
    return rows


# ---------------------------------------------------------------------------
# tyrsenian evidence parsing
# ---------------------------------------------------------------------------


def parse_tyrsenian_evidence(raw: str):
    """Parse the evidence aggregation file into tiered bullets."""
    tiers = []
    current = None
    buffer: list[str] = []
    buf_sources = ""

    def flush():
        nonlocal buffer, buf_sources
        if buffer and current is not None:
            current["items"].append({
                "text": " ".join(buffer).strip(),
                "sources": buf_sources,
            })
        buffer = []
        buf_sources = ""

    stop_sections = ("SUMMARY", "CONCLUSION:")
    for line in raw.splitlines():
        s = line.rstrip()
        # new tier header?
        m = re.match(r"^(VERY STRONG|STRONG|MODERATE|SUGGESTIVE|SUPPORTING|WEAKNESS)\s*\((\d+)\s*entries\)", s)
        if m:
            flush()
            current = {
                "name": m.group(1),
                "count": int(m.group(2)),
                "items": [],
            }
            tiers.append(current)
            continue
        # stop markers at the file end
        if any(stop in s for stop in stop_sections):
            flush()
            current = None
            continue
        if current is None:
            continue
        if s.lstrip().startswith("•"):
            flush()
            buffer.append(s.lstrip().lstrip("•").strip())
        elif s.lstrip().startswith("Sources:"):
            buf_sources = s.lstrip()[len("Sources:"):].strip()
        elif set(s.strip()) == {"="}:
            # tier-boundary ruler; don't reset current (the next tier header
            # comes later, not now)
            continue
        elif s.strip() and buffer:
            buffer.append(s.strip())
    flush()
    return tiers


# ---------------------------------------------------------------------------
# corpus extraction (strip down JSON for browser)
# ---------------------------------------------------------------------------


def extract_corpus(full):
    # Only keep the fields we need so the HTML stays lean.
    out = {}
    for key, rec in full.items():
        trans = rec.get("transliteratedWords") or []
        out[key] = {
            "name": rec.get("name") or key,
            "site": rec.get("site", ""),
            "support": rec.get("support", ""),
            "context": rec.get("context", ""),
            "scribe": rec.get("scribe", ""),
            "findspot": rec.get("findspot", ""),
            "words": [w for w in trans if isinstance(w, str)],
        }
    return out


# ---------------------------------------------------------------------------
# HTML assembly
# ---------------------------------------------------------------------------


STYLE = r"""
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
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: Georgia, "Iowan Old Style", "Times New Roman", serif;
  color: var(--ink);
  background: var(--bg);
  line-height: 1.5;
}
header {
  border-bottom: 1px solid var(--rule);
  padding: 18px 28px 14px;
  background: #fff;
}
header h1 {
  margin: 0;
  font-size: 24px;
  letter-spacing: 0.02em;
  font-weight: 600;
}
header .sub {
  color: var(--muted);
  font-size: 14px;
  margin-top: 4px;
  font-style: italic;
}
nav {
  border-bottom: 1px solid var(--rule);
  padding: 0 18px;
  background: #fff;
  display: flex;
  flex-wrap: wrap;
  gap: 0;
  position: sticky;
  top: 0;
  z-index: 10;
}
nav button {
  background: transparent;
  border: 0;
  border-bottom: 2px solid transparent;
  padding: 10px 16px;
  font: inherit;
  font-size: 14px;
  cursor: pointer;
  color: var(--muted);
}
nav button:hover { color: var(--ink); }
nav button.active {
  color: var(--accent);
  border-bottom-color: var(--accent);
}
main {
  padding: 24px 28px 80px;
  max-width: 1280px;
  margin: 0 auto;
}
section.tab { display: none; }
section.tab.active { display: block; }
h2 { font-size: 20px; margin-top: 0; }
h3 { font-size: 16px; color: var(--accent); margin: 1.2em 0 0.4em; }
p { margin: 0.4em 0; }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 14px;
  margin: 16px 0;
}
.card {
  background: var(--panel);
  border: 1px solid var(--rule);
  border-radius: 4px;
  padding: 14px 16px;
}
.card .stat {
  font-size: 28px;
  font-weight: 600;
  color: var(--accent2);
  font-family: Georgia, serif;
}
.card .label {
  font-size: 12px;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-top: 4px;
}
.card .note {
  font-size: 13px;
  color: var(--muted);
  margin-top: 6px;
}
table { border-collapse: collapse; width: 100%; font-size: 13.5px; }
table th, table td {
  border-bottom: 1px solid var(--rule);
  padding: 6px 10px;
  text-align: left;
  vertical-align: top;
}
table th {
  background: #f1ecdd;
  font-weight: 600;
  color: var(--accent);
}
code, .la {
  font-family: "Cascadia Code", "Consolas", "Menlo", monospace;
  background: #f3ead4;
  padding: 0 4px;
  border-radius: 3px;
  font-size: 13px;
  color: #2a1d00;
}
pre {
  background: #f3ead4;
  border: 1px solid var(--rule);
  padding: 10px 12px;
  border-radius: 3px;
  overflow-x: auto;
  font-size: 13px;
  line-height: 1.4;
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
.chip.tier-confirmed { background: #d9ebd4; color: #204b1a; }
.chip.tier-high { background: #e0e8e0; color: #294229; }
.chip.tier-moderate { background: #f1e4c4; color: #5a3d00; }
.chip.tier-speculative { background: #f0d9c4; color: #6b3300; }
.chip.tier-functional { background: #e6e0d1; color: #3c362a; }
.chip.ev-very_strong { background: #cfe4cf; color: #1f4b1f; }
.chip.ev-strong { background: #d9e8c4; color: #274e1b; }
.chip.ev-moderate { background: #f1e4c4; color: #5a3d00; }
.chip.ev-suggestive { background: #f0d9c4; color: #6b3300; }
.chip.ev-supporting { background: #dfe5ec; color: #304561; }
.chip.ev-weakness { background: #efd3d3; color: #5a1a1a; }
.tiered { margin: 1em 0; }
.tier-heading {
  font-family: Georgia, serif;
  color: var(--accent);
  margin: 18px 0 8px;
  font-size: 16px;
  border-bottom: 1px solid var(--rule);
  padding-bottom: 4px;
}
input[type="search"], select {
  font: inherit;
  padding: 5px 8px;
  border: 1px solid var(--rule);
  border-radius: 3px;
  background: #fff;
}
.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 12px 0;
  align-items: center;
}
.controls label {
  font-size: 13px;
  color: var(--muted);
}
.small { font-size: 12px; color: var(--muted); }
.hidden { display: none !important; }
.corpus-list {
  max-height: 560px;
  overflow-y: auto;
  border: 1px solid var(--rule);
  background: #fff;
}
.corpus-row {
  padding: 8px 12px;
  border-bottom: 1px solid var(--rule);
  cursor: pointer;
}
.corpus-row:hover { background: #f6eecf; }
.corpus-row.active { background: #f1e4c4; }
.corpus-id { font-weight: 600; color: var(--accent); }
.corpus-meta { color: var(--muted); font-size: 12px; }
.corpus-detail {
  background: #fff;
  border: 1px solid var(--rule);
  padding: 16px 18px;
  border-radius: 3px;
  min-height: 200px;
}
.map-wrap {
  border: 1px solid var(--rule);
  background: #fff;
  padding: 8px;
  margin: 12px 0;
  overflow: auto;
}
.map-svg { display: block; margin: 0 auto; }
.map-site { fill: #7a1a1a; stroke: #fff; stroke-width: 1; cursor: pointer; }
.map-site:hover { fill: #5a3d00; }
.map-label { font-size: 10px; fill: #333; font-family: Georgia, serif; }
.two-col {
  display: grid;
  grid-template-columns: 1fr 1.6fr;
  gap: 16px;
}
@media (max-width: 900px) {
  .two-col { grid-template-columns: 1fr; }
}
blockquote {
  margin: 0.5em 0;
  border-left: 3px solid var(--accent);
  padding: 2px 12px;
  color: var(--muted);
  background: #fbf3d8;
  font-style: italic;
}
ul { padding-left: 22px; }
li { margin: 3px 0; }
footer {
  border-top: 1px solid var(--rule);
  text-align: center;
  padding: 12px;
  color: var(--faint);
  font-size: 12px;
}
.tag-list {
  margin: 8px 0 16px;
}
.prog {
  height: 8px;
  background: #eadfc2;
  border-radius: 4px;
  overflow: hidden;
  margin: 4px 0;
}
.prog > span {
  display: block;
  height: 100%;
  background: linear-gradient(to right, #7a1a1a, #5a3d00);
}
"""


def esc(s: str) -> str:
    return html.escape(str(s or ""))


def chipify_tier(tier: str) -> str:
    key = tier.lower()
    return f'<span class="chip tier-{key}">{esc(tier)}</span>'


def chipify_ev(tier: str) -> str:
    key = tier.lower().replace(" ", "_")
    return f'<span class="chip ev-{key}">{esc(tier)}</span>'


def render_overview(stats: dict, family_table: list[tuple[str, str]]) -> str:
    cards = [
        ("1,721", "Inscriptions", "lineara.xyz + lineara2 corpora"),
        ("8,600", "Tokens", "syllabograms + logograms + numerals"),
        ("974", "Unique multi-syl words", "835 hapax (83.9%)"),
        ("66%", "Token coverage", "assigned a meaning or function"),
        ("102", "Scribal hands", "51 substantive (5+ tablets each)"),
        ("46", "Overseas inscriptions", "12 non-Cretan sites"),
        ("53", "Cretan find-spots", "Haghia Triada dominant"),
        ("71", "Glossary entries", "across 5 confidence tiers"),
    ]
    card_html = "\n".join(
        f'<div class="card"><div class="stat">{esc(a)}</div>'
        f'<div class="label">{esc(b)}</div>'
        f'<div class="note">{esc(c)}</div></div>'
        for a, b, c in cards
    )
    bullets = [
        "Arithmetic / logogram / admin structure fully parsed (KU-RO = total, verified on HT 85a, HT 9a-b, HT 117, HT 13).",
        "Five place names confirmed via Linear B parallel: PA-I-TO (Phaistos), KU-NI-SU (Knossos?), KU-DO-NI (Kydonia), SU-KI-RI-TA (Sybrita), SE-TO-I-JA (Seteia).",
        "Decimal integers + base-60 fraction metrology fully understood (Corazza et al. 2020).",
        "Tyrsenian hypothesis leads: ML phonotactic classifier picks Tyrsenian in 90.2% of bootstrap resamples; morphology (-SI, -TI, -NA, -TE, -RE) matches Etruscan paradigm.",
        "Libation formula is a Pyrgi-tablet-style dedication: DEM + THEONYM + VERB + PERTINENTIVE-OBJECT.",
        "Hurrian, Semitic and IE / Mycenaean Greek hypotheses all refuted by diagnostic absences.",
        "The comparative-method standard is NOT met — no bilingual exists; lexical cognates do not exceed chance.",
    ]
    fam_rows = "\n".join(
        f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>"
        for a, b in family_table
    )
    verdict = (
        "<p><strong>Our best current model.</strong> Minoan is a language sharing "
        "morphological machinery with Tyrsenian (Etruscan / Lemnian / Rhaetic), with "
        "administrative metrology borrowed from the Near East and religious vocabulary "
        "showing Anatolian influence. Whether the Tyrsenian alignment is genetic or "
        "areal cannot be determined from the corpus alone.</p>"
    )
    return f"""
<section id="overview" class="tab active">
  <h2>Project overview</h2>
  <p>Computational investigation of Linear A across 80+ analyses, calibrated after
     adversarial red-team review. Confidence levels below are tagged honestly
     — this is not a sensational decipherment claim.</p>
  <div class="grid">{card_html}</div>

  <h3>Headline findings</h3>
  <ul>{''.join(f'<li>{esc(b)}</li>' for b in bullets)}</ul>

  <h3>Calibrated confidence</h3>
  <table>
    <thead><tr><th>Claim</th><th>Confidence</th></tr></thead>
    <tbody>{fam_rows}</tbody>
  </table>

  <h3>Language-family classifier verdict</h3>
  <p>A typologically-neutral, vocabulary-free ML classifier trained on nine
     reference corpora — Etruscan, Lemnian, Eteocretan, Hittite, Luwian, Hurrian,
     Ugaritic, Mycenaean Greek, Egyptian, Sumerian — produced the following
     bootstrap winner frequencies (family-level):</p>
  <table>
    <thead><tr><th>Family</th><th>Cosine winner</th><th>Euclid winner</th></tr></thead>
    <tbody>
      <tr><td>Tyrsenian (Etruscan, Lemnian)</td><td>90.2%</td><td>4.5%</td></tr>
      <tr><td>Tyrsenian? (Eteocretan)</td><td>9.8%</td><td>95.5%</td></tr>
      <tr><td>Anatolian (Hittite, Luwian)</td><td>0.0%</td><td>0.0%</td></tr>
      <tr><td>Hurro-Urartian</td><td>0.0%</td><td>0.0%</td></tr>
      <tr><td>Semitic</td><td>0.0%</td><td>0.0%</td></tr>
      <tr><td>Indo-European (Greek)</td><td>0.0%</td><td>0.0%</td></tr>
      <tr><td>Afroasiatic (Egyptian)</td><td>0.0%</td><td>0.0%</td></tr>
    </tbody>
  </table>
  {verdict}
</section>
"""


def render_corpus_tab(sites: list[str], supports: list[str]) -> str:
    site_opts = "\n".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in sites)
    sup_opts = "\n".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in supports)
    return f"""
<section id="corpus" class="tab">
  <h2>Corpus browser</h2>
  <p>1,721 inscriptions from the lineara.xyz corpus.  Filter by site or support
     and click a row to see the full transliteration plus the words we can
     currently read.  The glossary lookup is applied automatically and marks
     confirmed/high-confidence words in colour.</p>
  <div class="controls">
    <label>Site:
      <select id="f-site"><option value="">(all)</option>{site_opts}</select>
    </label>
    <label>Support:
      <select id="f-support"><option value="">(all)</option>{sup_opts}</select>
    </label>
    <label>Search:
      <input type="search" id="f-text" placeholder="any word / ID" />
    </label>
    <span class="small" id="corpus-count"></span>
  </div>
  <div class="two-col">
    <div class="corpus-list" id="corpus-list"></div>
    <div class="corpus-detail" id="corpus-detail">
      <em class="small">Click an inscription on the left.</em>
    </div>
  </div>
</section>
"""


def render_glossary_tab(tiers) -> str:
    def row(e):
        return (
            f"<tr><td><code>{esc(e['form'])}</code></td>"
            f"<td>{esc(e['meaning'])}</td>"
            f"<td class=\"small\">{esc(e['evidence'])}</td></tr>"
        )

    blocks = []
    for t in tiers:
        rows = "\n".join(row(e) for e in t["entries"])
        blocks.append(
            f"<div class=\"tier-heading\">{chipify_tier(t['name'])} "
            f"<span class=\"small\">({t['count']} entries)</span></div>"
            "<table><thead><tr><th>Form</th><th>Meaning</th><th>Evidence</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
        )
    return f"""
<section id="glossary" class="tab">
  <h2>Glossary</h2>
  <p>71-entry tiered vocabulary.  Tier 1 = directly verified or bilingually anchored;
     Tier 2 = grammatical morphemes with strong internal and comparative support;
     Tier 3 = plausible Tyrsenian lexical cognates; Tier 4 = Pre-Greek substrate
     candidates; Tier 5 = functional roles (position known, meaning opaque).</p>
  <div class="controls">
    <label>Search glossary:
      <input type="search" id="gloss-search" placeholder="form, meaning, evidence" />
    </label>
  </div>
  {''.join(blocks)}
</section>
"""


def render_grammar_tab() -> str:
    return r"""
<section id="grammar" class="tab">
  <h2>Minoan grammar</h2>
  <p>Approx. 65% of the grammatical framework is reconstructed with high confidence.
     The lexicon is largely opaque; the grammar is recognisably parallel to
     Etruscan / Tyrsenian.</p>

  <h3>Grammar at a glance</h3>
  <table>
    <thead><tr><th>Domain</th><th>Reconstruction</th><th>Tier</th></tr></thead>
    <tbody>
      <tr><td>Phonemic vowels</td><td>/a, i, u/ core; /e, o/ marginal</td><td>T1</td></tr>
      <tr><td>Phonemic consonants</td><td>p, t, k, q, s, z, m, n, l/r, w, j (single-stop series)</td><td>T2</td></tr>
      <tr><td>Syllable shape</td><td>(C)V only; no codas or complex onsets</td><td>T1</td></tr>
      <tr><td>Nominal case</td><td>Abs -&Oslash;, Pert <code>-SI</code>, Loc <code>-TI</code>, PertII/Adj <code>-NA</code>, Allative <code>-TE</code>, Dat/GenII <code>-RE</code></td><td>T2</td></tr>
      <tr><td>Definiteness</td><td>Prefix <code>JA-</code> / <code>A-</code> on theonyms; possible <code>-NE</code> suffix</td><td>T3</td></tr>
      <tr><td>3sg enclitic</td><td><code>-ME</code> / <code>-MA</code></td><td>T2</td></tr>
      <tr><td>Demonstratives</td><td><code>A-TA</code> (this) / <code>TA-NA</code> (that)</td><td>T2</td></tr>
      <tr><td>Past-tense marker</td><td><code>-KE</code> (Tyrsenian cognate; single firm example)</td><td>T4</td></tr>
      <tr><td>Word order (ritual)</td><td>VSO (Davis 2014)</td><td>T3</td></tr>
      <tr><td>Dedication schema</td><td>[DEM] + [THEONYM] + [VERB] + [PERT-OBJ]</td><td>T2</td></tr>
      <tr><td>Admin entry schema</td><td>[NAME] + [COMMODITY-LOGOGRAM] + [QUANTITY]</td><td>T1</td></tr>
      <tr><td>Integer system</td><td>Decimal, 1–9999 attested</td><td>T1</td></tr>
      <tr><td>Fraction system</td><td>Base-60 (sexagesimal), 17+ signs</td><td>T1</td></tr>
    </tbody>
  </table>

  <h3>Case system (the backbone)</h3>
  <table>
    <thead><tr><th>#</th><th>Case</th><th>Suffix</th><th>Function</th><th>Tokens</th><th>Etruscan</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>Absolutive / Nominative</td><td><code>-&Oslash;</code></td><td>subject; citation form</td><td>baseline</td><td>-&Oslash;</td></tr>
      <tr><td>2</td><td>Pertinentive</td><td><code>-SI</code></td><td>"for / belonging to"; dedicatee</td><td>~36</td><td>-si</td></tr>
      <tr><td>3</td><td>Locative</td><td><code>-TI</code></td><td>"at / in"; static location</td><td>~45</td><td>-thi</td></tr>
      <tr><td>4</td><td>Pertinentive II / adjectival</td><td><code>-NA</code></td><td>"of / pertaining to"</td><td>~54</td><td>-na</td></tr>
      <tr><td>5</td><td>Allative</td><td><code>-TE</code></td><td>"to / toward"</td><td>~44</td><td>-te</td></tr>
      <tr><td>6</td><td>Dative / Genitive II</td><td><code>-RE</code></td><td>"to / of"</td><td>~44</td><td>-e / -ra</td></tr>
    </tbody>
  </table>

  <h3>Form A vs Form B alternation</h3>
  <p>The libation formula attests two coherent inflectional forms with 100%
     correlation across positions and zero exceptions in the attested triples.
     <strong>Caveat:</strong> n = 4 triple-observations, Fisher exact p = 0.14 —
     suggestive but not statistically significant.</p>
  <table>
    <thead><tr><th>Position</th><th>Form A (dedicatory)</th><th>Form B (locative)</th></tr></thead>
    <tbody>
      <tr><td>Theonymic case</td><td><code>-JA</code></td><td><code>-E</code></td></tr>
      <tr><td>Dedicatory case</td><td><code>-SI</code></td><td><code>-TI</code></td></tr>
      <tr><td>Closing clitic</td><td><code>-MA</code></td><td><code>-MI-NA</code></td></tr>
    </tbody>
  </table>

  <h3>Prefixes</h3>
  <table>
    <thead><tr><th>Prefix</th><th>Function</th><th>Example</th></tr></thead>
    <tbody>
      <tr><td><code>A-TA-</code></td><td>demonstrative "this-"</td><td><code>A-TA-I-*301-WA-JA</code></td></tr>
      <tr><td><code>TA-NA-</code></td><td>demonstrative variant "that-"</td><td><code>TA-NA-I-*301-...</code></td></tr>
      <tr><td><code>JA-</code></td><td>article/vocative on theonyms</td><td><code>JA-SA-SA-RA</code></td></tr>
      <tr><td><code>A-</code></td><td>article variant</td><td><code>A-SA-SA-RA</code></td></tr>
      <tr><td><code>I-</code></td><td>preposition "in / to"</td><td><code>I-DA-MA-TE</code></td></tr>
      <tr><td><code>U-</code></td><td>directional / verbal prefix</td><td><code>U-MI-NA-SI</code></td></tr>
      <tr><td><code>U-NA-</code></td><td>ritual / verbal prefix</td><td><code>U-NA-KA-NA-SI</code></td></tr>
      <tr><td><code>SE-</code></td><td>derivational</td><td><code>SE-TO-I-JA</code></td></tr>
      <tr><td><code>MI-</code></td><td>derivational / diminutive (?)</td><td><code>MI-NU-TE</code></td></tr>
    </tbody>
  </table>

  <h3>Worked examples</h3>

  <h4>Libation formula (IOZa2, fullest attestation)</h4>
  <pre>A-TA-I-*301-WA-JA   JA-DI-KI-TU   JA-SA-SA-RA-ME   U-NA-KA-NA-SI   I-PI-NA-MA   SI-RU-TE</pre>
  <table>
    <thead><tr><th>Slot</th><th>Form</th><th>Morphology</th><th>Gloss</th></tr></thead>
    <tbody>
      <tr><td>&alpha;</td><td><code>A-TA-I-*301-WA-JA</code></td><td>DEM + <code>I-</code> PREP + theonym + Form A <code>-JA</code></td><td>"This deity *301-WA (dedicated-to)"</td></tr>
      <tr><td>&beta;</td><td><code>JA-DI-KI-TU</code></td><td>ART + Mt.Dikte + oblique <code>-TU</code></td><td>"of Dikte"</td></tr>
      <tr><td>&gamma;</td><td><code>JA-SA-SA-RA-ME</code></td><td>ART + Lady + 3sg <code>-ME</code></td><td>"the Lady, she"</td></tr>
      <tr><td>&delta;</td><td><code>U-NA-KA-NA-SI</code></td><td>prefix <code>U-NA-</code> + root <code>KA-NA</code> + Pert <code>-SI</code></td><td>"dedicated-for-KA-NA"</td></tr>
      <tr><td>&epsilon;</td><td><code>I-PI-NA-MA</code></td><td><code>I-</code> PREP + <code>PI-NA</code> + enclitic <code>-MA</code></td><td>"in PI-NA, her-"</td></tr>
      <tr><td>&zeta;</td><td><code>SI-RU-TE</code></td><td>stem <code>SI-RU</code> + Allative <code>-TE</code></td><td>"to / at SI-RU"</td></tr>
    </tbody>
  </table>
  <blockquote>"(This is the offering for) the deity *301-WA of Dikte; the Lady,
     (this is) she; [the dedicator] dedicated-for-KA-NA in PI-NA at SI-RU."</blockquote>

  <h4>Administrative tablet (HT 86, first entries)</h4>
  <pre>KU-NI-SU  GRA  5
SA-RU     GRA  3
DI-DE-RU  GRA  2
  ...
KU-RO     GRA  N</pre>
  <p>Slots: <code>NAME</code> + commodity logogram + quantity; closing entry
     <code>KU-RO</code> = "total" is arithmetically verifiable on HT 85a,
     HT 9a-b, HT 117, HT 13.</p>

  <h4>Metal dedication (ARZf1, Arkalochori axe)</h4>
  <pre>I-DA-MA-TE   ...</pre>
  <p>Minimalist: <code>I-</code> PREP + <code>DA-MA-TE</code> (Mother-Goddess) =
     "to Mother-Ida", a bronze votive axe.  Compare Etruscan
     <code>fler</code>-style offerings.</p>

  <h3>Caveats</h3>
  <ol>
    <li>Form A / Form B paradigm is <em>statistically underpowered</em>
        (Fisher p = 0.14, n = 4 triples).</li>
    <li>Case assignments are by Etruscan analogy, not by direct semantic proof.</li>
    <li>Many stems remain opaque — the single largest lacuna.</li>
    <li>No bilingual text exists.  All interpretations rely on structural
        convergence with Etruscan and Pre-Greek substrate reflexes.</li>
    <li>Sign *301 value unconfirmed; "JO" is best candidate (sign301 analyses).</li>
    <li>Genetic vs areal debate unresolved from the corpus alone.</li>
    <li>Verb morphology is the weakest subsystem.</li>
  </ol>
</section>
"""


HYPOTHESES = [
    {
        "name": "Tyrsenian (Etruscan / Lemnian / Rhaetic)",
        "verdict": "LEADING",
        "for": [
            "ML phonotactic classifier: 90.2% Tyrsenian / 9.8% Eteocretan (cosine); 95.5% Eteocretan / 4.5% Tyrsenian (euclid). Every other family = 0%.",
            "Case system (-SI pertinentive, -TI locative, -NA pert. II, -TE allative, -RE dative) matches Etruscan paradigm exactly.",
            "Demonstratives A-TA / TA-NA = Etruscan ita / Eteocretan et.",
            "3V-base phonology, single-stop series, (C)V syllable — all Tyrsenian traits.",
            "Libation formula structure = Pyrgi tablet: [DEM] + [deity] + [verb] + [recipient-PERT].",
            "Specific cognates: SI-KA = zic-a, MU-RU = mulu, MA-RU = maru, A-I = ais.",
            "Eteocretan I-NA-I-DA appears on IOZa11 (Mt Iouktas Linear A stone vessel) — direct textual bridge between Linear A and the known descendant.",
            "Cypro-Minoan (derived from Linear A) shows -TI 35%, -SI 19%, -NA 16%."
        ],
        "against": [
            "Lexical cognate count is modest (~15–20) — does not individually exceed chance for short forms.",
            "7 of 10 Etruscan multi-syllable numerals absent from Linear A.",
            "No Etruscan deity names found.",
            "Comparative-method standard (Ringe / Campbell) not met; sound-correspondence rules applied ad-hoc.",
            "Whether genetic or areal (contact-induced convergence) cannot be determined from the corpus alone."
        ],
    },
    {
        "name": "Hurrian (Hurro-Urartian)",
        "verdict": "REFUTED",
        "for": [
            "Some admin vocabulary has tentative Hurrian lookalikes (DA-RI-DA = tari-ta, TI-SA = tisa, KA-SI = kazi).",
            "Geographic plausibility (Hurrian present in late-MBA northern Syria)."
        ],
        "against": [
            "6 of 10 Hurrian numbers ABSENT from the corpus.",
            "Core Hurrian vocabulary missing: ewri (lord), eni (god), tuppi (tablet), purli (temple), tamgari (merchant).",
            "No Hurrian deity names in Linear A.",
            "No Suffixaufnahme detected.",
            "Hurrian's 3-way stop contrast incompatible with Linear A's single-stop series."
        ],
    },
    {
        "name": "Semitic",
        "verdict": "REFUTED",
        "for": [
            "Some vessel-name loanwords plausibly Semitic (KA-RO-PA3 ~ karpu, SU-PA3-RA ~ spl)."
        ],
        "against": [
            "No Semitic deity names (no Baal, Ashera, El, Anat).",
            "No root-and-pattern morphology — the hallmark of Semitic.",
            "Diagnostic lexemes absent: shemen \"oil\" (in oil-heavy corpus!), yayin \"wine\", melek \"king\".",
            "No Semitic numbers.",
            "Agglutinative suffix chains incompatible with Semitic templatic morphology."
        ],
    },
    {
        "name": "Indo-European / Mycenaean Greek",
        "verdict": "REFUTED (as language of Linear A)",
        "for": [
            "Some loanwords pass from Linear A into later Greek (pre-Greek substrate — see Beekes).",
            "Shared syllabary between Linear A and Linear B."
        ],
        "against": [
            "Vowel distribution (a=40%, o=6%) incompatible with a balanced 5V IE system.",
            "Greek admin vocabulary absent: WA-NA-KA (king), RA-WA-KE-TA (leader).",
            "Greek content vocabulary absent: WI-NO (wine), PO-SE-DA-O, PO-ME (shepherd).",
            "Fusional ablaut patterns absent; Linear A is agglutinative (83% hapax).",
            "Case system bears no resemblance to IE nominal paradigm."
        ],
    },
    {
        "name": "Anatolian (Hittite / Luwian)",
        "verdict": "REFUTED",
        "for": [
            "SA-SA-RA matches Luwian ishasara \"Lady\" (religious vocabulary only).",
            "Geographic adjacency; Minoan trade with Anatolia attested."
        ],
        "against": [
            "Anatolian IE phonology incompatible with Linear A 3V base.",
            "Anatolian numeral system absent.",
            "No Hittite / Luwian administrative vocabulary.",
            "Bootstrap winner-frequency for Anatolian: 0.0% in the phonotactic classifier."
        ],
    },
    {
        "name": "Language isolate",
        "verdict": "UNFALSIFIABLE",
        "for": [
            "Trivially compatible with any data.",
            "Scored highest (30/35) in the hypothesis scorecard — but only because it makes no predictions."
        ],
        "against": [
            "Does not HELP us read the corpus.",
            "Ignores the systematic morphological parallels with Etruscan.",
            "Not a working hypothesis: contributes no testable prediction."
        ],
    },
]


def render_hypotheses_tab() -> str:
    rows = []
    for h in HYPOTHESES:
        for_html = "".join(f"<li>{esc(x)}</li>" for x in h["for"])
        against_html = "".join(f"<li>{esc(x)}</li>" for x in h["against"])
        rows.append(
            f"<div class=\"card\"><h3 style=\"margin-top:0\">{esc(h['name'])} "
            f"<span class=\"chip\">{esc(h['verdict'])}</span></h3>"
            "<div class=\"two-col\">"
            f"<div><strong style=\"color:#204b1a\">For</strong><ul>{for_html}</ul></div>"
            f"<div><strong style=\"color:#7a1a1a\">Against</strong><ul>{against_html}</ul></div>"
            "</div></div>"
        )
    return f"""
<section id="hypotheses" class="tab">
  <h2>Language-family hypotheses</h2>
  <p>Every plausible affiliation has been scored.  The Tyrsenian hypothesis
     alone survives the hypothesis-scorecard and ML-classifier stages.
     "Isolate" is unfalsifiable and is not a usable working hypothesis.</p>
  {''.join(rows)}
</section>
"""


def render_analyses_tab(rows) -> str:
    # group by theme, where possible
    rendered = "\n".join(
        f"<tr><td><code>{esc(r['name'])}</code></td>"
        f"<td>{esc(r['purpose'])}</td><td>{esc(r['finding'])}</td></tr>"
        for r in rows
    )
    return f"""
<section id="analyses" class="tab">
  <h2>Analyses index</h2>
  <p>All {len(rows)} Python analysis scripts with their purpose and key finding.
     Scripts live in <code>analysis/</code>; each has a companion
     <code>*_results.txt</code>.</p>
  <div class="controls">
    <label>Search:
      <input type="search" id="analyses-search" placeholder="name, finding, keyword" />
    </label>
    <span class="small" id="analyses-count"></span>
  </div>
  <table id="analyses-table">
    <thead><tr><th>Script</th><th>Purpose</th><th>Key finding</th></tr></thead>
    <tbody>{rendered}</tbody>
  </table>
</section>
"""


# Site coordinates (approximate, in degrees).  Only sites that appear in the
# corpus are useful for the map.
SITE_COORDS = {
    "Haghia Triada": (35.058, 24.797),
    "Khania": (35.512, 24.018),
    "Phaistos": (35.050, 24.814),
    "Knossos": (35.298, 25.163),
    "Zakros": (35.097, 26.264),
    "Palaikastro": (35.200, 26.260),
    "Malia": (35.295, 25.498),
    "Thera": (36.416, 25.426),
    "Iouktas": (35.226, 25.150),
    "Arkhalkhori": (35.159, 25.275),
    "Petras": (35.194, 26.104),
    "Syme": (35.149, 25.625),
    "Apodoulou": (35.206, 24.628),
    "Kophinas": (34.991, 25.016),
    "Troullos": (35.290, 25.370),
    "Psykhro": (35.157, 25.445),
    "Vrysinas": (35.305, 24.534),
    "Pyrgos": (34.990, 25.192),
    "Platanos": (35.068, 24.804),
    "Poros Herakleiou": (35.344, 25.158),
    "Prasa": (35.320, 25.180),
    "Sklavokambos": (35.335, 25.025),
    "Tylissos": (35.310, 25.030),
    "Archanes": (35.239, 25.163),
    "Gournia": (35.109, 25.795),
    "Samothrace": (40.484, 25.525),
    "Miletus": (37.530, 27.278),
    "Tel Haror": (31.386, 34.575),
    "Lachish": (31.566, 34.848),
    "Kea": (37.618, 24.340),
    "Kythera": (36.160, 23.010),
    "Melos": (36.740, 24.430),
    "Chalcis": (38.464, 23.595),
    "Nafplion": (37.567, 22.800),
}


def render_map_tab(site_counts: dict[str, int]) -> str:
    # Build a crude SVG map of the eastern Mediterranean with site markers.
    min_lat, max_lat = 33.5, 41.5
    min_lon, max_lon = 22.0, 35.5
    W, H = 980, 560

    def project(lat: float, lon: float):
        x = (lon - min_lon) / (max_lon - min_lon) * W
        y = H - (lat - min_lat) / (max_lat - min_lat) * H
        return x, y

    # draw Crete as a rough rectangle; user wants a quick orientation.
    crete_x, crete_y = project(34.95, 23.5)
    crete_w = project(34.95, 26.3)[0] - crete_x
    crete_h = project(35.7, 23.5)[1] - crete_y

    pts = []
    for name, (lat, lon) in SITE_COORDS.items():
        n = site_counts.get(name, 0)
        x, y = project(lat, lon)
        r = 3 if n == 0 else min(3 + n ** 0.5, 14)
        color = "#5a3d00" if n == 0 else "#7a1a1a"
        title = f"{name} ({n} inscriptions)"
        pts.append(
            f'<g><circle class="map-site" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" '
            f'fill="{color}"><title>{esc(title)}</title></circle>'
            f'<text class="map-label" x="{x + r + 2:.1f}" y="{y + 3:.1f}">{esc(name)}</text></g>'
        )

    # Gazetteer identifications
    gaz_rows = [
        ("PA-I-TO", "Phaistos", "Linear B parallel", "Confirmed"),
        ("KU-DO-NI", "Kydonia / Chania", "Linear B parallel", "Confirmed"),
        ("KU-NI-SU", "Knossos (?)", "5 attestations at HT", "High"),
        ("SU-KI-RI-TA", "Sybrita", "Linear B parallel", "Confirmed"),
        ("SE-TO-I-JA", "Seteia / Siteia", "Linear B parallel", "Confirmed"),
        ("WI-NA-DU", "Inatos", "Linear B WI-NA-TO", "Moderate"),
        ("I-DA", "Mt. Ida", "Cult + Linear B", "Confirmed"),
        ("DI-KI-TE", "Mt. Dikte", "Formula epithet", "Confirmed"),
        ("DA-WA", "Daos (variant)", "HT", "Tentative"),
        ("KU-RA", "Kura (?)", "Two sites", "Tentative"),
        ("A-KA-NU", "Archanes", "Reference absent in corpus", "Not yet attested"),
        ("A-PA-TA-WA", "Aptara / Aptera", "Reference absent in corpus", "Not yet attested"),
    ]
    gaz = "\n".join(
        f"<tr><td><code>{esc(a)}</code></td><td>{esc(b)}</td>"
        f"<td>{esc(c)}</td><td>{chipify_tier(d) if d in ('Confirmed','High','Moderate') else esc(d)}</td></tr>"
        for a, b, c, d in gaz_rows
    )

    return f"""
<section id="map" class="tab">
  <h2>Minoan geography</h2>
  <p>Find-spots of Linear A inscriptions across Crete and the wider Aegean.
     Bubble size = count of inscriptions at each site.  Haghia Triada (1,110)
     dominates the archive; 46 inscriptions across 12 overseas sites demonstrate
     Minoan presence from Samothrace to Tel Haror.</p>
  <div class="map-wrap">
    <svg class="map-svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">
      <rect x="0" y="0" width="{W}" height="{H}" fill="#f1ecdd" stroke="#d9d3c3" />
      <!-- Crete guide -->
      <rect x="{crete_x:.1f}" y="{crete_y:.1f}" width="{crete_w:.1f}" height="{-crete_h:.1f}"
            fill="#e8dfc3" stroke="#7a1a1a" stroke-dasharray="3 2" opacity="0.35"/>
      <text x="{crete_x + 8:.1f}" y="{crete_y - 4:.1f}" font-size="11" fill="#5a3d00" font-family="Georgia,serif">Crete</text>
      {''.join(pts)}
    </svg>
  </div>
  <p class="small">Coordinates are approximate; the aim is orientation, not cartographic accuracy.
     Samothrace, Miletus, Tel Haror and Lachish (overseas finds) appear at the map edges.</p>

  <h3>Place-name gazetteer</h3>
  <table>
    <thead><tr><th>Linear A</th><th>Identification</th><th>Evidence</th><th>Status</th></tr></thead>
    <tbody>{gaz}</tbody>
  </table>

  <h3>Linear B Cretan toponyms (for reference)</h3>
  <p class="small">Linear B place names against which we test Linear A candidates:
     A-MI-NI-SO (Amnisos), A-PA-TA-WA (Aptara), DA-WO (Daos), KO-NO-SO (Knossos),
     KU-DO-NI-JA (Kydonia), KU-TA-TO (Kytaistos?), PA-I-TO (Phaistos),
     RU-KI-TO (Lyktos), SE-TO-I-JA (Seteia), SU-KI-RI-TA (Sybrita),
     TU-RI-SO (Tylissos), U-TA-NO (Itanos?), WI-NA-TO (Inatos).</p>

  <h3>Overseas inscriptions</h3>
  <p>46 inscriptions across 12 non-Cretan sites.  Pre-eruption Thera (18 finds)
     includes the candidate <code>KA-A-SI-TE</code> — possibly proto-Greek
     <em>kassiteros</em> "tin".  The Samothrace clay ball (MMII) is the earliest
     overseas attestation.  Miletus, Tel Haror and Lachish finds were locally
     manufactured, implying resident Minoan scribes abroad.</p>
</section>
"""


def render_formula_tab(attestations) -> str:
    rows = "\n".join(
        f"<tr><td><code>{esc(a['id'])}</code></td>"
        f"<td>{esc(a['site'])}</td>"
        f"<td>{esc(a['support'])}</td>"
        f"<td>{esc(a['context']) or '&mdash;'}</td>"
        f"<td><code>{esc(a['text'])}</code></td></tr>"
        for a in attestations
    )
    return f"""
<section id="formula" class="tab">
  <h2>The libation formula</h2>
  <p>A standardised dedicatory formula attested on ritual stone vessels (and a
     handful of metal and clay objects) from libation sanctuaries across Crete.
     {len(attestations)} formula-bearing inscriptions are tracked; the fullest
     attestation is IOZa2 from Mt. Iouktas.</p>

  <h3>Six-slot schema</h3>
  <table>
    <thead><tr><th>Slot</th><th>Canonical form</th><th>Meaning</th></tr></thead>
    <tbody>
      <tr><td>&alpha; (Demonstrative + theonym)</td><td><code>A-TA-I-*301-WA-JA</code></td><td>"This deity *301-WA"</td></tr>
      <tr><td>&beta; (epithet / mountain)</td><td><code>JA-DI-KI-TU</code></td><td>"of Dikte"</td></tr>
      <tr><td>&gamma; (Lady + 3sg)</td><td><code>JA-SA-SA-RA-ME</code></td><td>"O Lady, she"</td></tr>
      <tr><td>&delta; (verb)</td><td><code>U-NA-KA-NA-SI</code></td><td>"dedicated-for-KA-NA"</td></tr>
      <tr><td>&epsilon; (locative phrase)</td><td><code>I-PI-NA-MA</code></td><td>"in PI-NA, her-"</td></tr>
      <tr><td>&zeta; (closing allative)</td><td><code>SI-RU-TE</code></td><td>"to / at SI-RU"</td></tr>
    </tbody>
  </table>
  <p>Structural confidence: ~60–70%; specific-meaning confidence: ~20–25%.</p>

  <h3>Form A / Form B alternation</h3>
  <ul>
    <li><strong>Form A</strong> — dedicatory / pertinentive, markers
        <code>-JA</code> / <code>-SI</code> / <code>-MA</code>.</li>
    <li><strong>Form B</strong> — locative, markers
        <code>-E</code> / <code>-TI</code> / <code>-MI-NA</code>.</li>
    <li>100% coherence across all observed triple-attestations, zero exceptions.</li>
    <li><em>Caveat:</em> n = 4 triple-observations; Fisher exact p = 0.14 —
        statistically NOT significant at the &alpha; = 0.05 level.</li>
  </ul>

  <h3>All attestations ({len(attestations)})</h3>
  <div class="controls">
    <label>Filter:
      <input type="search" id="formula-search" placeholder="IOZa, Haghia, JA-SA..." />
    </label>
  </div>
  <table id="formula-table">
    <thead><tr><th>ID</th><th>Site</th><th>Support</th><th>Context</th><th>Inscription text</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</section>
"""


def render_evidence_tab(tiers) -> str:
    parts = []
    for t in tiers:
        items = "".join(
            f"<li>{esc(it['text'])}"
            + (f" <span class=\"small\">(sources: {esc(it['sources'])})</span>" if it.get('sources') else "")
            + "</li>"
            for it in t["items"]
        )
        parts.append(
            f"<div class=\"tier-heading\">{chipify_ev(t['name'])} "
            f"<span class=\"small\">({t['count']} entries)</span></div>"
            f"<ul>{items}</ul>"
        )
    return f"""
<section id="evidence" class="tab">
  <h2>Tyrsenian evidence aggregation</h2>
  <p>34 evidence entries from the dedicated aggregation run, graded from
     Very Strong to Weakness.  Methodological sources for each item are
     listed in small type.</p>
  {''.join(parts)}
</section>
"""


def render_footer() -> str:
    return (
        "<footer>Linear A dashboard · built from FINDINGS.md, CONCLUSIONS.md, "
        "MINOAN_GRAMMAR.md, MASTER_INDEX.md, comprehensive_glossary_results.txt, "
        "tyrsenian_evidence_aggregation_results.txt, and lineara.xyz/inscriptions.json.</footer>"
    )


# ---------------------------------------------------------------------------
# JavaScript (all vanilla, no frameworks)
# ---------------------------------------------------------------------------


SCRIPT_TEMPLATE = r"""
// Embedded data -------------------------------------------------------------
window.DASH_DATA = __DATA_JSON__;

// Tab switcher --------------------------------------------------------------
document.querySelectorAll('nav button').forEach(btn => {
  btn.addEventListener('click', () => {
    const target = btn.getAttribute('data-tab');
    document.querySelectorAll('nav button').forEach(b => b.classList.toggle('active', b === btn));
    document.querySelectorAll('section.tab').forEach(s => s.classList.toggle('active', s.id === target));
    if (target === 'corpus') renderCorpusList();
  });
});

// Glossary lookup (form -> meaning, tier)
const GLOSS = window.DASH_DATA.glossary_lookup;

function lookupWord(w) {
  if (!w) return null;
  const norm = w.replace(/\s+/g, '');
  if (GLOSS[norm]) return GLOSS[norm];
  const stripped = norm.replace(/[^A-Za-z0-9*\-₀-ₙ₂₃]/g, '');
  return GLOSS[stripped] || null;
}

// Corpus browser ------------------------------------------------------------
const CORPUS = window.DASH_DATA.corpus;
const CORPUS_IDS = Object.keys(CORPUS);

function renderCorpusList() {
  const list = document.getElementById('corpus-list');
  if (!list) return;
  const siteSel = document.getElementById('f-site').value;
  const supSel = document.getElementById('f-support').value;
  const textSel = document.getElementById('f-text').value.trim().toUpperCase();

  const filtered = CORPUS_IDS.filter(id => {
    const r = CORPUS[id];
    if (siteSel && r.site !== siteSel) return false;
    if (supSel && r.support !== supSel) return false;
    if (textSel) {
      const hay = (id + ' ' + (r.words || []).join(' ')).toUpperCase();
      if (!hay.includes(textSel)) return false;
    }
    return true;
  });

  const rows = filtered.slice(0, 500).map(id => {
    const r = CORPUS[id];
    return `<div class="corpus-row" data-id="${id}">
      <div class="corpus-id">${id}</div>
      <div class="corpus-meta">${r.site || ''} &middot; ${r.support || ''}${r.context ? ' &middot; ' + r.context : ''}</div>
    </div>`;
  });
  list.innerHTML = rows.join('');
  list.querySelectorAll('.corpus-row').forEach(row => {
    row.addEventListener('click', () => showInscription(row.getAttribute('data-id')));
  });

  const count = document.getElementById('corpus-count');
  if (count) count.textContent = `${filtered.length} inscription${filtered.length===1?'':'s'} match${filtered.length===1?'es':''} (showing ${Math.min(filtered.length, 500)})`;
}

function tierClass(t) {
  if (!t) return '';
  return 'chip tier-' + t.toLowerCase();
}

function showInscription(id) {
  document.querySelectorAll('#corpus-list .corpus-row').forEach(r => {
    r.classList.toggle('active', r.getAttribute('data-id') === id);
  });
  const r = CORPUS[id];
  if (!r) return;
  const d = document.getElementById('corpus-detail');
  const words = r.words || [];
  const wordHtml = words.map(w => {
    if (w === '\n' || w === '·' || w === ' ') return '<br/>';
    const g = lookupWord(w);
    if (g) {
      return `<span class="chip ${tierClass(g.tier)}" title="${(g.tier||'')}: ${(g.meaning||'').replace(/"/g,'&quot;')}">${escapeHtml(w)}</span>`;
    }
    if (/^\d/.test(w)) return `<span class="chip">${escapeHtml(w)}</span>`;
    return `<span class="chip" style="background:#fff">${escapeHtml(w)}</span>`;
  }).join(' ');

  let readings = [];
  for (const w of words) {
    const g = lookupWord(w);
    if (g) readings.push(`<tr><td><code>${escapeHtml(w)}</code></td><td><span class="chip ${tierClass(g.tier)}">${escapeHtml(g.tier||'')}</span></td><td>${escapeHtml(g.meaning||'')}</td></tr>`);
  }

  d.innerHTML = `
    <h3 style="margin-top:0">${escapeHtml(id)}</h3>
    <div class="small">Site: <strong>${escapeHtml(r.site||'')}</strong>
      &middot; Support: <strong>${escapeHtml(r.support||'')}</strong>
      ${r.context ? ' &middot; Context: <strong>' + escapeHtml(r.context) + '</strong>' : ''}
      ${r.scribe ? ' &middot; Scribe: <strong>' + escapeHtml(r.scribe) + '</strong>' : ''}
      ${r.findspot ? ' &middot; Findspot: ' + escapeHtml(r.findspot) : ''}
    </div>
    <h4>Transliteration</h4>
    <div>${wordHtml}</div>
    ${readings.length ? '<h4>Words we can read</h4><table><thead><tr><th>Form</th><th>Tier</th><th>Reading</th></tr></thead><tbody>' + readings.join('') + '</tbody></table>' : '<p class="small">No word in this inscription is currently in the glossary.</p>'}
  `;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

['f-site','f-support','f-text'].forEach(id => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('input', renderCorpusList);
});

// Glossary search -----------------------------------------------------------
const gs = document.getElementById('gloss-search');
if (gs) {
  gs.addEventListener('input', () => {
    const q = gs.value.trim().toUpperCase();
    document.querySelectorAll('#glossary table tbody tr').forEach(tr => {
      const hay = tr.textContent.toUpperCase();
      tr.classList.toggle('hidden', q && !hay.includes(q));
    });
  });
}

// Analyses search ----------------------------------------------------------
const as = document.getElementById('analyses-search');
if (as) {
  const tbody = document.querySelector('#analyses-table tbody');
  const allRows = Array.from(tbody.querySelectorAll('tr'));
  const update = () => {
    const q = as.value.trim().toUpperCase();
    let visible = 0;
    allRows.forEach(r => {
      const hay = r.textContent.toUpperCase();
      const show = !q || hay.includes(q);
      r.classList.toggle('hidden', !show);
      if (show) visible += 1;
    });
    const ct = document.getElementById('analyses-count');
    if (ct) ct.textContent = `${visible} of ${allRows.length} analyses shown`;
  };
  as.addEventListener('input', update);
  update();
}

// Formula search -----------------------------------------------------------
const fs = document.getElementById('formula-search');
if (fs) {
  fs.addEventListener('input', () => {
    const q = fs.value.trim().toUpperCase();
    document.querySelectorAll('#formula-table tbody tr').forEach(tr => {
      tr.classList.toggle('hidden', q && !tr.textContent.toUpperCase().includes(q));
    });
  });
}

// Initial list -----------------------------------------------------------------
renderCorpusList();
"""


# ---------------------------------------------------------------------------
# main build
# ---------------------------------------------------------------------------


def build():
    log("Loading source files...")
    findings = read_text(ROOT / "FINDINGS.md")
    conclusions = read_text(ANALYSIS / "CONCLUSIONS.md")
    _grammar_md = read_text(ANALYSIS / "MINOAN_GRAMMAR.md")  # rendered inline in code
    master = read_text(ANALYSIS / "MASTER_INDEX.md")
    glossary_raw = read_text(ANALYSIS / "comprehensive_glossary_results.txt")
    formula_raw = read_text(ANALYSIS / "c_results.txt")
    evidence_raw = read_text(ANALYSIS / "tyrsenian_evidence_aggregation_results.txt")
    inscriptions = read_json(ROOT / "data" / "lineara.xyz" / "inscriptions.json")

    log("Parsing glossary...")
    glossary = parse_glossary(glossary_raw)
    log(f"  glossary tiers: {[(t['name'], len(t['entries'])) for t in glossary]}")

    log("Parsing formula attestations...")
    formula = parse_formula_attestations(formula_raw)
    log(f"  formula attestations: {len(formula)}")

    log("Parsing master index...")
    master_rows = parse_master_index(master)
    log(f"  analysis rows: {len(master_rows)}")

    log("Parsing evidence aggregation...")
    evidence = parse_tyrsenian_evidence(evidence_raw)
    log(f"  evidence tiers: {[(t['name'], len(t['items'])) for t in evidence]}")

    log("Extracting corpus...")
    corpus = extract_corpus(inscriptions)
    sites = sorted({r["site"] for r in corpus.values() if r["site"]})
    supports = sorted({r["support"] for r in corpus.values() if r["support"]})
    site_counts: dict[str, int] = {}
    for r in corpus.values():
        s = r["site"]
        if s:
            site_counts[s] = site_counts.get(s, 0) + 1
    log(f"  inscriptions: {len(corpus)}; sites: {len(sites)}; supports: {len(supports)}")

    # Glossary lookup dict: form -> {tier, meaning, evidence}
    gloss_lookup: dict[str, dict] = {}
    for t in glossary:
        for e in t["entries"]:
            key = e["form"].replace(" ", "")
            gloss_lookup[key] = {
                "tier": t["name"],
                "meaning": e["meaning"],
                "evidence": e["evidence"],
            }
    # Also index common variants with subscript digits replaced by ASCII
    extra = {}
    for k, v in gloss_lookup.items():
        norm = (
            k.replace("₀", "0").replace("₁", "1").replace("₂", "2")
             .replace("₃", "3").replace("₄", "4").replace("₅", "5")
        )
        if norm != k:
            extra[norm] = v
    gloss_lookup.update(extra)
    log(f"  glossary lookup keys: {len(gloss_lookup)}")

    # Confidence table for overview
    family_table = [
        ("Arithmetic / admin / logogram decipherment", "7–8 / 10 (robust)"),
        ("Place names (PA-I-TO, KU-NI-SU, etc.)", "8 / 10"),
        ("Morphological system (-SI, -TI, -NA, -TE, -RE)", "6 / 10"),
        ("Tyrsenian typological match", "5–6 / 10"),
        ("A-TA demonstrative = Etruscan ita", "5 / 10"),
        ("Sign *301 = JO", "5 / 10"),
        ("Specific lexical cognates (SI-KA, MU-RU, MA-RU)", "3 / 10"),
        ("Minoan = Tyrsenian (genetic)", "3 / 10"),
        ("Form A/B case-alternation paradigm (Fisher p=0.14 on n=4)", "3–4 / 10"),
    ]

    log("Rendering HTML...")
    head = (
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        "<title>Linear A — Project Dashboard</title>"
        f"<style>{STYLE}</style></head><body>"
    )
    header = (
        "<header><h1>Linear A — Project Dashboard</h1>"
        "<div class=\"sub\">Computational investigation of Minoan across 80+ analyses "
        "(calibrated after red-team review).</div></header>"
    )
    nav = (
        "<nav>"
        "<button data-tab=\"overview\" class=\"active\">Overview</button>"
        "<button data-tab=\"corpus\">Corpus browser</button>"
        "<button data-tab=\"glossary\">Glossary</button>"
        "<button data-tab=\"grammar\">Grammar</button>"
        "<button data-tab=\"hypotheses\">Hypotheses</button>"
        "<button data-tab=\"analyses\">Analyses</button>"
        "<button data-tab=\"map\">Map</button>"
        "<button data-tab=\"formula\">Formula</button>"
        "<button data-tab=\"evidence\">Evidence</button>"
        "</nav>"
    )

    body = (
        "<main>"
        + render_overview({}, family_table)
        + render_corpus_tab(sites, supports)
        + render_glossary_tab(glossary)
        + render_grammar_tab()
        + render_hypotheses_tab()
        + render_analyses_tab(master_rows)
        + render_map_tab(site_counts)
        + render_formula_tab(formula)
        + render_evidence_tab(evidence)
        + "</main>"
    )

    data_payload = {
        "corpus": corpus,
        "glossary_lookup": gloss_lookup,
    }
    # embed as JSON with safe replacements so </script> can't appear inside
    data_json = json.dumps(data_payload, ensure_ascii=False)
    data_json = data_json.replace("</", "<\\/")
    script = SCRIPT_TEMPLATE.replace("__DATA_JSON__", data_json)
    script_tag = f"<script>{script}</script>"

    html_doc = head + header + nav + body + render_footer() + script_tag + "</body></html>"

    OUT.write_text(html_doc, encoding="utf-8")
    log(f"Wrote dashboard: {OUT} ({OUT.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    build()
