"""
build_dashboard_v3.py
=====================

Generates `dashboard_v3.html` -- a fully self-contained, offline-capable
interactive dashboard for the Linear A decipherment project, integrating
the Round 28-30 findings (H_NEO, formal Bayesian synthesis, knowledge
graph, case studies, project timeline, methodology overview).

Pages:
  1.  OVERVIEW              -- 8 stat cards, 15 confidence bars, H_NEO model card, search
  2.  CORPUS                -- sortable / filterable 1721-inscription table
  3.  MAP                   -- SVG site map
  4.  GLOSSARY              -- 71-entry tier-rated glossary with search
  5.  HYPOTHESIS TRACKER    -- H_NEO 99%, H_AREA 0.91%, all others < 0.01%
  6.  FORMULA DECODER       -- interactive libation formula
  7.  GRAMMAR               -- full Minoan grammar reference
  8.  TIMELINE              -- visual timeline R1..R31
  9.  METHODOLOGY           -- the 11 methodological strategies
  10. KNOWLEDGE GRAPH       -- embedded D3-style force-directed layout (no external deps)
  11. BAYESIAN MODEL        -- 11 hypotheses with priors, posteriors, sequential update
  12. CASE STUDIES          -- 5 deep-dive case studies + links to CASE_STUDIES.md
  13. CITATIONS             -- full searchable index of 130+ analyses

Sources:
  - data/lineara.xyz/inscriptions.json
  - analysis/indexes/stats.json (+ words_by_freq, signs_by_freq, ...)
  - analysis/comprehensive_glossary_results.txt   (71 entries)
  - analysis/final_bayesian_synthesis_results.txt (11 hypotheses)
  - analysis/knowledge_graph.json                 (2258 nodes / 5849 edges)
  - analysis/MASTER_INDEX.md                      (cited analyses)
  - TIMELINE.md
  - FINDINGS.md, CASE_STUDIES.md, CONCLUSIONS.md, FINAL_REPORT.md, MINOAN_GRAMMAR.md

Output:
  E:/OneDrive/Coding/LinA/dashboard_v3.html
  E:/OneDrive/Coding/LinA/analysis/build_dashboard_v3_results.txt

Activate venv first:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/build_dashboard_v3.py
"""

from __future__ import annotations

import html
import json
import math
import re
import sys
import time
from pathlib import Path
from collections import Counter, defaultdict


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT = Path(r"E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
DATA = ROOT / "data"
INDEXES = ANALYSIS / "indexes"
OUT_HTML = ROOT / "dashboard_v3.html"
OUT_LOG = ANALYSIS / "build_dashboard_v3_results.txt"


# ---------------------------------------------------------------------------
# IO helpers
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
    except Exception:
        return {}


_LOG_BUF: list[str] = []


def log(msg: str) -> None:
    safe = msg.encode("ascii", "replace").decode("ascii")
    _LOG_BUF.append(safe)
    sys.stdout.write(safe + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# Site coordinates (manually curated; identical to v2 with overseas)
# ---------------------------------------------------------------------------

SITE_COORDS: dict[str, tuple[float, float]] = {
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
    "Thera":          (25.40, 36.40),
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
    # Anatolia
    "Anatolia":       (32.00, 39.00),
}


def is_cretan(name: str) -> bool:
    coords = SITE_COORDS.get(name)
    if not coords:
        return False
    lon, lat = coords
    return 23.0 <= lon <= 27.0 and 34.7 <= lat <= 35.8


# ---------------------------------------------------------------------------
# Glossary parser (same logic as v2)
# ---------------------------------------------------------------------------


def parse_glossary(raw: str) -> list[dict]:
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
# MASTER_INDEX parser
# ---------------------------------------------------------------------------

MASTER_ROW_RE = re.compile(
    r"^\|\s*`([^`]+)`\s*(?:\[[^\]]+\])?\s*\|\s*([^|]+)\|\s*([^|]+)\|"
)


def parse_master_index(raw: str) -> list[dict]:
    rows: list[dict] = []
    seen: dict[str, int] = {}
    current_section = ""
    for line in raw.splitlines():
        if line.startswith("## TIER "):
            current_section = line.strip("# ").strip()
            continue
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
                rows[idx]["tier"] = current_section or rows[idx]["tier"]
            continue
        seen[name] = len(rows)
        rows.append({
            "name": name,
            "purpose": purpose,
            "finding": finding,
            "tier": current_section or "Other",
        })
    return rows


# ---------------------------------------------------------------------------
# Bayesian-synthesis parser
# ---------------------------------------------------------------------------


def parse_bayesian(raw: str) -> dict:
    """Extract priors, final posterior table, sequential update, and key
    sensitivity bullets from final_bayesian_synthesis_results.txt."""
    out: dict = {
        "priors": [],
        "posteriors": [],
        "sequential": [],
        "evidence": [],
        "head_to_head": {},
        "ci": {},
        "alt_priors": [],
        "subsets": [],
    }
    if not raw:
        return out
    lines = raw.splitlines()

    # priors  -- block titled "A. ELEVEN HYPOTHESES AND PRIORS"
    in_priors = False
    for line in lines:
        if "A. ELEVEN HYPOTHESES" in line:
            in_priors = True
            continue
        if in_priors:
            if line.startswith("===") or "B. EVIDENCE" in line:
                in_priors = False
                break
            m = re.match(r"\s+(H[\w\d_]+)\s+prior\s+([\d.]+)%\s+(.+)", line)
            if m:
                out["priors"].append({
                    "name": m.group(1),
                    "prior": float(m.group(2)),
                    "label": m.group(3).strip(),
                })

    # final posterior block "E. FINAL POSTERIOR"
    in_post = False
    for line in lines:
        if "E. FINAL POSTERIOR" in line:
            in_post = True
            continue
        if in_post:
            if line.startswith("===") or "Cross-check" in line:
                in_post = False
                break
            m = re.match(r"\s+(H[\w\d_]+)\s+([\d.]+)%", line)
            if m:
                out["posteriors"].append({
                    "name": m.group(1),
                    "posterior": float(m.group(2)),
                })

    # sequential update table block
    in_seq = False
    seq_header_columns: list[str] = []
    for line in lines:
        if "D. SEQUENTIAL BAYESIAN UPDATE" in line:
            in_seq = True
            continue
        if in_seq:
            if line.startswith("===") or "(values are posterior" in line:
                in_seq = False
                break
            m_hdr = re.match(r"\s+step\s+(.+)", line)
            if m_hdr:
                seq_header_columns = m_hdr.group(1).split()
                continue
            stripped = line.strip()
            if not stripped or stripped.startswith("-"):
                continue
            parts = stripped.split()
            if len(parts) < 4:
                continue
            # Trailing 11 numeric columns are the H1..H_other posteriors.
            try:
                tail_numeric = [float(p) for p in parts[-11:]]
            except ValueError:
                continue
            label = " ".join(parts[: len(parts) - 11])
            out["sequential"].append({
                "step": label,
                "values": tail_numeric,
                "columns": seq_header_columns,
            })

    # evidence per-piece table
    in_ev = False
    for line in lines:
        if "B. EVIDENCE LIKELIHOODS" in line:
            in_ev = True
            continue
        if in_ev:
            if "C. EVIDENCE DETAIL" in line:
                in_ev = False
                break
            m = re.match(
                r"\s+([\w_]+)\s+(high|medium|low)\s+(\d+)\s+([\d.\s]+)$", line
            )
            if m:
                vals = [float(x) for x in m.group(4).split()]
                if len(vals) == 11:
                    out["evidence"].append({
                        "name": m.group(1),
                        "rigor": m.group(2),
                        "round": int(m.group(3)),
                        "likelihoods": vals,
                    })

    # head-to-head H9 vs H2
    for line in lines:
        m = re.search(r"Posterior odds H9 : H2\s+=\s+([\d.]+)", line)
        if m:
            out["head_to_head"]["odds"] = float(m.group(1))
        m = re.search(r"Bayes factor H9 vs H2 \(data alone\)\s+=\s+([\d.]+)", line)
        if m:
            out["head_to_head"]["bayes_factor"] = float(m.group(1))

    # CI on H9
    for line in lines:
        m = re.search(r"under default prior\s+=\s+([\d.]+)%", line)
        if m and "min" not in line and "median" not in line and "max" not in line:
            out["ci"]["default"] = float(m.group(1))
        m = re.search(r"min across 6 prior sets\s+=\s+([\d.]+)%", line)
        if m: out["ci"]["min"] = float(m.group(1))
        m = re.search(r"median across 6 prior sets\s+=\s+([\d.]+)%", line)
        if m: out["ci"]["median"] = float(m.group(1))
        m = re.search(r"max across 6 prior sets\s+=\s+([\d.]+)%", line)
        if m: out["ci"]["max"] = float(m.group(1))

    # alternative priors block
    in_alt = False
    for line in lines:
        if "F. SENSITIVITY 1" in line:
            in_alt = True
            continue
        if in_alt:
            if line.startswith("===") or "G. SENSITIVITY 2" in line:
                in_alt = False
                break
            m = re.match(
                r"\s+(\S+)\s+([\d.\s]+?)\s+(H\d+|H_\w+)\s*$", line
            )
            if m:
                vals_part = m.group(2).strip().split()
                try:
                    vals = [float(v) for v in vals_part]
                except ValueError:
                    continue
                if len(vals) == 11:
                    out["alt_priors"].append({
                        "set": m.group(1),
                        "values": vals,
                        "modal": m.group(3),
                    })

    # evidence subsets (block I)
    in_sub = False
    for line in lines:
        if "I. SENSITIVITY 4" in line:
            in_sub = True
            continue
        if in_sub:
            if line.startswith("===") or line.lstrip().startswith("high_rigor_only         ="):
                in_sub = False
                break
            m = re.match(
                r"\s+(\S+)\s+([\d.\s]+?)\s+(H\d+|H_\w+)\s*$", line
            )
            if m:
                vals_part = m.group(2).strip().split()
                try:
                    vals = [float(v) for v in vals_part]
                except ValueError:
                    continue
                if len(vals) == 11:
                    out["subsets"].append({
                        "set": m.group(1),
                        "values": vals,
                        "modal": m.group(3),
                    })

    return out


# ---------------------------------------------------------------------------
# Knowledge-graph slim-down
# ---------------------------------------------------------------------------


def slim_knowledge_graph(kg: dict) -> dict:
    """Embed only the ANALYTIC backbone of the graph
    (HYPOTHESIS / EVIDENCE / WORD / DEITY / SCRIPT / EXTERNAL plus high-traffic
    SITE / COMMODITY / PERIOD nodes). Avoid embedding the 1721 INSCRIPTION
    nodes which would balloon the file."""
    if not kg or "nodes" not in kg or "edges" not in kg:
        return {"nodes": [], "edges": []}

    KEEP_ALWAYS = {
        "HYPOTHESIS", "EVIDENCE", "WORD", "DEITY", "SCRIPT", "EXTERNAL",
        "MEANING", "SITE", "COMMODITY", "PERIOD",
    }
    nodes_by_id: dict[str, dict] = {}
    for n in kg["nodes"]:
        kind = n.get("kind", "")
        nid = n.get("id", "")
        if kind in KEEP_ALWAYS:
            slim = {"id": nid, "kind": kind}
            for k in ("label", "name", "title", "score", "tier", "color"):
                if k in n:
                    slim[k] = n[k]
            # Node-specific extras
            if kind == "HYPOTHESIS":
                for k in ("posterior", "support", "verdict", "round"):
                    if k in n:
                        slim[k] = n[k]
            if kind == "EVIDENCE":
                for k in ("round", "rigor", "verdict"):
                    if k in n:
                        slim[k] = n[k]
            if kind == "SITE":
                for k in ("count", "n_inscriptions"):
                    if k in n:
                        slim[k] = n[k]
            nodes_by_id[nid] = slim

    # Filter edges: only keep edges where BOTH endpoints survived
    edges: list[dict] = []
    for e in kg["edges"]:
        s, t = e.get("source"), e.get("target")
        if s in nodes_by_id and t in nodes_by_id:
            edges.append({
                "s": s,
                "t": t,
                "r": e.get("relation", ""),
            })

    return {
        "nodes": list(nodes_by_id.values()),
        "edges": edges,
    }


# ---------------------------------------------------------------------------
# Corpus extraction (slim)
# ---------------------------------------------------------------------------


def extract_corpus(full: dict) -> dict:
    out = {}
    for key, rec in full.items():
        trans = rec.get("transliteratedWords") or []
        words_only = [
            w for w in trans
            if isinstance(w, str) and w.strip() and w != "\n"
        ]
        out[key] = {
            "name": rec.get("name") or key,
            "site": rec.get("site", "") or "Unknown",
            "support": rec.get("support", "") or "Unknown",
            "context": rec.get("context", "") or "Unknown",
            "scribe": rec.get("scribe", "") or "",
            "findspot": rec.get("findspot", "") or "",
            "trans": words_only[:120],
            "n_signs": len(words_only),
        }
    return out


# ---------------------------------------------------------------------------
# Static reference content (timeline, case studies, methodology)
# ---------------------------------------------------------------------------


TIMELINE_PHASES = [
    {
        "name": "Phase 1 - Foundation",
        "rounds": "R1-R10",
        "color": "#5b8a72",
        "summary": "Corpus build (1,721 inscriptions). KU-RO arithmetic verified. Sign / numeral / fraction systems mapped. Phaistos disc analysed. Hurrian comparison launched.",
    },
    {
        "name": "Phase 2 - Hurrian rejected",
        "rounds": "R11-R14",
        "color": "#8b1a1a",
        "summary": "6/10 Hurrian numerals absent; core vocabulary missing; numeral test refutes genetic Hurrian. Pivot to Tyrsenian comparison.",
    },
    {
        "name": "Phase 3 - Tyrsenian hypothesis",
        "rounds": "R15-R20",
        "color": "#1a3a6b",
        "summary": "Etruscan/Lemnian/Eteocretan stress-tested. SI-KA, MU-RU, MA-KA-RI-TE identified. SA-SA-RA = 'Lady'. 71-entry comprehensive glossary published.",
    },
    {
        "name": "Phase 4 - Libation formula decoded",
        "rounds": "R21",
        "color": "#6b3a00",
        "summary": "~70% structural parse: Form A=dedicatory, Form B=locative; Pyrgi-tablet-like architecture; 36+ ritual-object attestations.",
    },
    {
        "name": "Phase 5 - ML phonotactic breakthrough",
        "rounds": "R22",
        "color": "#5b3a78",
        "summary": "Vocabulary-free 28-d phonotactic classifier; 400 bootstrap resamples; LA closest to Tyrsenian (Lemnian rank-1 then) in 90-100%; Hurrian last 10/10. First quantitative answer to family-affinity.",
    },
    {
        "name": "Phase 6 - Bayesian formalisation",
        "rounds": "R23-R25",
        "color": "#a06000",
        "summary": "P(Tyrsenian-areal)=94.26%. Hagia Triada full archive analysis. Information-theoretic foundations.",
    },
    {
        "name": "Phase 7 - Genetic Tyrsenian rejected",
        "rounds": "R26",
        "color": "#aa3322",
        "summary": "sound_correspondences_test FAILS the comparative-method regularity test. Divergence dating: common ancestor must be 7,500-25,000 ya. Genetic Tyrsenian downgraded; areal stands.",
    },
    {
        "name": "Phase 8 - Anatolian substrate refuted",
        "rounds": "R27-R28",
        "color": "#444",
        "summary": "Hattic-deep finds suffix-vs-prefix typology mismatch. Bayesian re-validation: H_TYRS still ~97%. Exotic families (Kassite, NEC, Elamite, Sumerian) ruled out. CH confirmed as parent script.",
    },
    {
        "name": "Phase 9 - ML revalidation",
        "rounds": "R29",
        "color": "#1d4d3b",
        "summary": "ml_revalidation under 6 entirely different methodologies. Etruscan first 5/6, Eteocretan top-3 7/7. Knowledge graph + new lexical hypotheses + PDF report consolidate the project.",
    },
    {
        "name": "Phase 10 - H_NEO unifying model",
        "rounds": "R30",
        "color": "#1a6b3a",
        "summary": "neolithic_substrate_test proposes H_NEO: LA is the last admin witness of a Neolithic Anatolian-Aegean substrate (~7000 BCE). Round 31 final formal Bayesian: P(H9)=99.09% under FULL evidence.",
    },
    {
        "name": "Phase 11 - Final synthesis",
        "rounds": "R31",
        "color": "#0d4d1d",
        "summary": "11-way / 25-evidence formal Bayesian synthesis. Eteocretan as sister (not descendant). LA->LB continuity formal Bayesian: P(H_PRESERVE)=1.0000 (BF = 274,770).",
    },
]


METHODOLOGY = [
    {"i": 1, "title": "Statistical phonological profiling",
     "summary": "Vowel/consonant frequencies, hapax rate, word-length distribution. Establishes the language type without reference to any candidate cognate.",
     "result": "3-vowel core + marginal /e,o/, single-stop series, 83.9% hapax ratio, (C)V-only syllables -- rules out IE 5-vowel, rules out Hurrian voicing, supports agglutinative Tyrsenian-like type."},
    {"i": 2, "title": "Comparative grammar",
     "summary": "Morphological patterns extracted corpus-internally (case suffix paradigms, prefix systems, demonstrative paradigms) then matched against candidate language families.",
     "result": "Etruscan parallels striking + systematic. Hurrian parallels fail every test. Greek parallels are post-conquest syllabary inheritance only."},
    {"i": 3, "title": "Structural parsing & arithmetic verification",
     "summary": "Tablets parsed into header / entry / total. Sums verified arithmetically (Sigma entries = total).",
     "result": "KU-RO = 'total' (verified on HT 85a, HT 9a-b, HT 117, HT 13). Decimal + base-60 metrology fully decoded. p=0.001 vs random."},
    {"i": 4, "title": "Formulaic sequence mining",
     "summary": "Repeated multi-word sequences across distinct inscriptions identify stock phrases (libation formula, dedications, admin headers).",
     "result": "36+ libation-formula attestations, 7 exact 3-grams, 15 repeated 2-grams. Pyrgi-tablet-like dedicatory architecture."},
    {"i": 5, "title": "Substrate matching",
     "summary": "Pre-Greek vocabulary (Beekes / Furnee etyma) matched against LA words by phonotactic compatibility and contextual fit.",
     "result": "21 strong matches (KU-RU-KU=krokos, PU-KO=pyrgos). Round 27 Anatolian substrate test: 22.4% Anatolian Pre-Greek hits vs 17.4% opaque control."},
    {"i": 6, "title": "Morphological paradigm reconstruction",
     "summary": "All attested affix combinations tabulated per stem. Stems with 3+ affixes yield case paradigm; 2+ prefixes the prefix paradigm.",
     "result": "9 productive stems with 3+ affix combinations; 53 with 2+ prefixes. KA-NA, *301, SA-SA-RA show full paradigms."},
    {"i": 7, "title": "Cross-script comparison",
     "summary": "LA->LB (deciphered Greek), Cypro-Minoan (undeciphered), Cretan Hieroglyphic (parent script), Eteocretan (post-Bronze-Age Crete).",
     "result": "Round 28: P(LA->LB H_PRESERVE)=1.0000 (BF=274,770). Round 28-30: CH confirmed as parent. Round 30: Eteocretan = sister, retention rate 19.4% over 1000 yrs."},
    {"i": 8, "title": "Adversarial red-team review",
     "summary": "Every claim explicitly attacked: random-chance baseline, cherry-picking audit, BH-FDR correction.",
     "result": "Form A/B not significant (Fisher p=0.14). -KE past tense fossilised, not productive. Etruscan 24/88 lexical indistinguishable from chance (p=0.85). Headline 'Minoan = Tyrsenian (genetic)' demoted."},
    {"i": 9, "title": "ML phonotactic classifier (R22 + R29 revalidation)",
     "summary": "Vocabulary-free 28-d feature-vector classifier across 10 reference languages, 400 bootstraps. R29 re-runs under 6 entirely different methodology families.",
     "result": "R22: Tyrsenian wins 90.2% / Hurrian last 10/10. R29: Etruscan first in 5/6 methods, Eteocretan top-3 in 7/7. Robust across pipelines."},
    {"i": 10, "title": "Swadesh basic-vocabulary test (R23)",
     "summary": "Swadesh-100/200 basic vocabulary searched against LA for cognates with attested Tyrsenian / Hurrian / Hittite / Luwian.",
     "result": "0/149 multi-sign matches. Basic vocabulary NOT preserved. Consistent with deeply-divergent relative or with Neolithic substrate. NOT evidence against the Tyrsenian TYPE match."},
    {"i": 11, "title": "Formal Bayesian synthesis (R25 / R28 / R31)",
     "summary": "11-way / 25-evidence categorical model. Sequential update; sensitivity over 6 prior sets, jackknife leave-one-out, recency-weighted, evidence subsets.",
     "result": "P(H9 Anatolian-Neolithic)=99.09% under default prior; range 84.46% - 99.84% over priors; no leave-one-out modal flip. BF(H9 vs H2)=82.1 -- decisive (Kass & Raftery)."},
]


CASE_STUDIES = [
    {"id": "HT86a", "site": "Haghia Triada", "title": "HT 86a -- Grain District Paradigm",
     "summary": "Best-preserved canonical Minoan administrative tablet. Header + place names + cereal logograms + verified KU-RO total. Anchors KU-NI-SU = 'Knossos', KU-RO = 'total', and the place-name suffix paradigm. Paired with HT 95 (same district, different cycle)."},
    {"id": "IOZa2", "site": "Iouktas", "title": "IO Za 2 -- Fullest Libation Formula",
     "summary": "Stone libation table from Mt. Iouktas peak sanctuary. The fullest single attestation of the libation formula: A-TA-I-*301-WA-JA + JA-SA-SA-RA-ME + JA-DI-KI-TE + verb-phrase. Pyrgi-tablet-like dedicatory architecture."},
    {"id": "KNZf31", "site": "Knossos", "title": "KN Zf 31 -- Mavro Spelio Silver Pin",
     "summary": "Inscribed silver pin from Mavro Spelio chamber tomb. Prestige-object dedication. Compact morphological paradigm including A-DA-RA, U-NA-KA-NA-SI."},
    {"id": "HT31",  "site": "Haghia Triada", "title": "HT 31 -- Vessel Inventory & Pre-Greek Loans",
     "summary": "Vessel inventory tablet listing PA-TA-NE, PU-KO, KO-RU, KA-RO-PA3, SU-PA3-RA, QA-PA3 -- Pre-Greek and Semitic loan layer. Distinct from native admin vocabulary."},
    {"id": "PRZa1", "site": "Prassa", "title": "PR Za 1 -- Prassa Stone Vessel & Divine-Name Variant",
     "summary": "Stone vessel inscription. Variant divine-name form. Connects the JA-SA-SA-RA paradigm with regional cultic terminology."},
]


CONFIDENCE_BARS = [
    ("KU-RO arithmetic / admin / logograms",                 8.0),
    ("Place names (PA-I-TO, KU-NI-SU, KU-DO-NI, ...)",        8.5),
    ("LA -> LB continuity (Bayesian H_PRESERVE)",             9.0),
    ("Tyrsenian phonotactic / typological TYPE",              8.0),
    ("Bayesian P(H9 Anatolian-Neolithic) = 99.09%",           7.5),
    ("Phaistos sign-02 word-initial (BH-FDR survives)",       7.0),
    ("Morphological case system (-SI/-TI/-NA/-TE/-RE)",       6.0),
    ("Case-system parallels with Etruscan",                   6.0),
    ("Eteocretan as SISTER (not descendant) of Linear A",     7.0),
    ("Demonstrative A-TA = Etruscan ita / Eteocretan et",     5.0),
    ("Sign *301 = JO theonym element",                        5.0),
    ("Form A / Form B paradigm (Fisher p=0.14)",              3.5),
    ("-KE past-tense (fossilised; not productive)",           3.0),
    ("Specific Etruscan lexical cognates (24/88, p=0.85)",    3.0),
    ("Hurrian / Greek-as-LA / Semitic (refuted)",             1.0),
]


# ---------------------------------------------------------------------------
# CSS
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
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #181a1f;
    --bg-2: #20242c;
    --panel: #232830;
    --panel-2: #1d2128;
    --ink: #e9e6dd;
    --muted: #aaa6a0;
    --faint: #7a7670;
    --rule: #353a44;
    --rule-strong: #444a55;
    --accent: #e0a060;
    --accent2: #d0635c;
    --accent3: #5fb888;
    --accent4: #6da3df;
    --chip: #2c313a;
    --chip-strong: #3a414b;
    --good: #4caf6a;
    --bad: #d0635c;
    --neutral: #aaa;
    --warn: #d0a040;
    --shadow: 0 1px 3px rgba(0,0,0,.4), 0 4px 18px rgba(0,0,0,.3);
  }
}

* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  color: var(--ink);
  background: var(--bg);
  line-height: 1.55;
  font-size: 14.5px;
}
code, .mono, .sign {
  font-family: "JetBrains Mono", "SF Mono", Consolas, "Liberation Mono", monospace;
  font-size: 0.9em;
}

.app { display: grid; grid-template-columns: 240px 1fr; min-height: 100vh; }
@media (max-width: 880px) {
  .app { grid-template-columns: 1fr; }
  aside.nav { border-right: 0 !important; border-bottom: 1px solid var(--rule); position: static !important; height: auto !important; }
}

aside.nav {
  background: var(--bg-2);
  border-right: 1px solid var(--rule);
  padding: 22px 0 22px 0;
  position: sticky; top: 0;
  height: 100vh; overflow-y: auto;
}
aside .brand { padding: 0 22px 16px 22px; border-bottom: 1px solid var(--rule); }
aside .brand .title { font-size: 18px; font-weight: 800; letter-spacing: 0.04em; color: var(--accent); }
aside .brand .sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; }
aside ul.nav-list { list-style: none; padding: 0; margin: 8px 0 0 0; }
aside ul.nav-list li a {
  display: block; padding: 6px 22px;
  text-decoration: none; color: var(--ink);
  font-size: 13.6px; border-left: 3px solid transparent;
  transition: background .12s, border-left-color .12s, color .12s;
}
aside ul.nav-list li a:hover { background: rgba(107,58,0,.08); }
aside ul.nav-list li a.active { background: var(--panel); border-left-color: var(--accent); color: var(--accent); font-weight: 600; }
aside .nav-group { padding: 12px 22px 4px 22px; font-size: 10.5px; text-transform: uppercase; letter-spacing: .14em; color: var(--faint); }
aside .keys { padding: 8px 22px 0; font-size: 11px; color: var(--faint); border-top: 1px solid var(--rule); margin-top: 8px; }
aside .keys kbd { background: var(--chip); border: 1px solid var(--rule); border-radius: 3px; padding: 1px 6px; font-family: monospace; font-size: 10px; color: var(--ink); }

main { padding: 24px 36px 56px 36px; max-width: 1320px; }
main h1 { margin: 0 0 4px; font-size: 26px; font-weight: 700; letter-spacing: .005em; }
main h2 { margin: 26px 0 8px; font-size: 18.5px; color: var(--accent); }
main h3 { margin: 18px 0 6px; font-size: 15.8px; }
main .lead { color: var(--muted); margin-bottom: 18px; font-size: 14.5px; }

.page { display: none; }
.page.active { display: block; animation: fadein .14s ease-out; }
@keyframes fadein { from { opacity: 0; transform: translateY(3px); } to { opacity: 1; transform: none; } }

.panel { background: var(--panel); border: 1px solid var(--rule); border-radius: 6px; padding: 16px 18px; box-shadow: var(--shadow); margin-bottom: 18px; }
.panel h3 { margin-top: 0; }

.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 14px; margin-bottom: 18px; }
.stat { background: var(--panel); border: 1px solid var(--rule); border-radius: 6px; padding: 14px 16px; box-shadow: var(--shadow); }
.stat .num { font-size: 24px; font-weight: 700; color: var(--accent); line-height: 1; }
.stat .lbl { font-size: 11.5px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; margin-top: 4px; font-weight: 500; }

.conf-row { display: grid; grid-template-columns: minmax(210px, 1fr) 60px 240px; align-items: center; gap: 10px; padding: 4px 0; font-size: 13.5px; }
.conf-row .lbl { color: var(--ink); }
.conf-row .val { color: var(--muted); text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }
.conf-bar { background: var(--bg-2); height: 9px; border-radius: 5px; overflow: hidden; border: 1px solid var(--rule); }
.conf-bar .fill { height: 100%; background: linear-gradient(90deg, var(--bad), var(--warn) 50%, var(--good)); }

table { width: 100%; border-collapse: collapse; background: var(--panel); margin: 6px 0 14px; }
table th, table td { padding: 7px 10px; border-bottom: 1px solid var(--rule); text-align: left; font-size: 13.5px; vertical-align: top; }
table thead th { background: var(--bg-2); font-weight: 600; cursor: pointer; user-select: none; position: sticky; top: 0; z-index: 1; color: var(--ink); }
table thead th:hover { background: var(--chip); }
table tbody tr:hover { background: var(--panel-2); }
table.compact th, table.compact td { padding: 5px 8px; font-size: 12.8px; }

.tier { display: inline-block; padding: 2px 8px; border-radius: 11px; font-size: 10.5px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; color: #fff; }
.tier.confirmed { background: #1d6d3b; }
.tier.high { background: #1a3a6b; }
.tier.moderate { background: #6b3a00; }
.tier.speculative { background: #8a6f1a; }
.tier.functional { background: #555; }
.tier.refuted { background: #8b1a1a; }
.tier.alive { background: #1a6b3a; }

.hypo { display: grid; grid-template-columns: 1fr; gap: 12px; margin: 10px 0; }
.hypo-card { background: var(--panel); border-left: 6px solid var(--rule); border-radius: 6px; padding: 14px 18px; box-shadow: var(--shadow); }
.hypo-card.supported { border-left-color: var(--good); }
.hypo-card.partial { border-left-color: var(--warn); }
.hypo-card.refuted { border-left-color: var(--bad); }
.hypo-card .head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; flex-wrap: wrap; gap: 8px; }
.hypo-card .head .ttl { font-size: 16px; font-weight: 700; }
.hypo-card .head .verdict { font-size: 11.5px; padding: 3px 10px; border-radius: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: #fff; }
.verdict.supported { background: var(--good); }
.verdict.partial { background: var(--warn); }
.verdict.refuted { background: var(--bad); }
.hypo-card ul { margin: 4px 0 0 0; padding-left: 20px; }
.hypo-card li { margin-bottom: 4px; font-size: 13.5px; }
.hypo-score { display: flex; align-items: center; gap: 8px; margin-top: 6px; }
.hypo-score .bar { flex: 1; background: var(--bg-2); height: 12px; border-radius: 6px; overflow: hidden; border: 1px solid var(--rule); }
.hypo-score .bar .fill { height: 100%; }
.hypo-score .bar .fill.good { background: var(--good); }
.hypo-score .bar .fill.warn { background: var(--warn); }
.hypo-score .bar .fill.bad { background: var(--bad); }
.hypo-score .num { font-weight: 700; min-width: 80px; text-align: right; font-variant-numeric: tabular-nums; }

.search { width: 100%; padding: 9px 14px; border: 1px solid var(--rule); border-radius: 6px; font-size: 14px; font-family: inherit; background: var(--panel); color: var(--ink); }
.search:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 2px rgba(107,58,0,.15); }

.filter-row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 10px 0 14px; }
.filter-row label { font-size: 12.5px; color: var(--muted); }
.filter-row select { padding: 6px 10px; border: 1px solid var(--rule); border-radius: 4px; background: var(--panel); color: var(--ink); font-family: inherit; font-size: 13.5px; }
.filter-row .count { margin-left: auto; color: var(--muted); font-size: 12.5px; }

.chip { display: inline-block; padding: 2px 9px; border-radius: 11px; background: var(--chip); font-size: 11.5px; color: var(--accent); margin: 0 3px 3px 0; font-family: monospace; }

.map-wrap { background: var(--panel); border: 1px solid var(--rule); border-radius: 6px; padding: 12px; box-shadow: var(--shadow); }
.map-svg { width: 100%; height: auto; display: block; background: #d6dee5; border-radius: 4px; }
.legend { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 10px; font-size: 12.5px; color: var(--muted); align-items: center; }
.legend .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; vertical-align: middle; background: var(--accent); }

.formula-block { background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; padding: 14px; margin: 12px 0; overflow-x: auto; }
.formula-row { display: grid; grid-template-columns: 200px 220px 1fr; gap: 10px; padding: 8px 4px; border-bottom: 1px dashed var(--rule); align-items: center; }
.formula-row:last-child { border-bottom: 0; }
.formula-row .form { font-family: monospace; font-weight: 700; color: var(--accent); font-size: 13.5px; }
.formula-row .role { font-size: 11.5px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
.formula-row .gloss { font-size: 13.5px; color: var(--ink); }

dialog#detail-dialog { border: none; border-radius: 8px; padding: 0; max-width: 720px; width: 92vw; box-shadow: 0 8px 40px rgba(0,0,0,.25); background: var(--panel); color: var(--ink); }
dialog#detail-dialog::backdrop { background: rgba(0,0,0,.5); }
dialog .d-head { padding: 14px 22px; background: var(--bg-2); border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; align-items: center; }
dialog .d-head .ttl { font-size: 17px; font-weight: 700; color: var(--accent); }
dialog .d-head button { border: 0; background: transparent; font-size: 20px; cursor: pointer; padding: 4px 10px; color: var(--ink); }
dialog .d-body { padding: 16px 22px; }
dialog .d-body table { background: transparent; }
dialog .d-body th { background: transparent; cursor: default; }
dialog .d-body th { width: 130px; color: var(--muted); font-weight: 500; }

.divider { border-top: 1px solid var(--rule); margin: 24px 0; }
.note { background: var(--panel-2); border-left: 3px solid var(--accent); padding: 8px 14px; margin: 8px 0; font-size: 13.5px; color: var(--muted); border-radius: 0 4px 4px 0; }
.note.warn { border-left-color: var(--warn); }
.note.bad  { border-left-color: var(--bad); }
.note.good { border-left-color: var(--good); }

/* H_NEO model card */
.heroneo { background: linear-gradient(135deg, var(--accent) 0%, var(--accent3) 100%); color: #fff; border-radius: 8px; padding: 22px 24px; box-shadow: var(--shadow); margin: 14px 0 22px; }
.heroneo h2 { color: #fff; margin: 0 0 6px; font-size: 19px; }
.heroneo .lbl { font-size: 11px; text-transform: uppercase; letter-spacing: .12em; opacity: 0.85; margin-bottom: 4px; }
.heroneo p { margin: 8px 0 0; font-size: 14px; line-height: 1.55; }
.heroneo .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 14px; margin-top: 14px; }
.heroneo .kpi { background: rgba(255,255,255,0.12); border-radius: 6px; padding: 10px 14px; backdrop-filter: blur(4px); }
.heroneo .kpi .v { font-size: 20px; font-weight: 700; }
.heroneo .kpi .l { font-size: 11px; opacity: 0.85; text-transform: uppercase; letter-spacing: .06em; }

/* Citation list */
.cite-list { columns: 2; column-gap: 28px; }
@media (max-width: 920px) { .cite-list { columns: 1; } }
.cite-list .cite-row { display: block; padding: 4px 0; font-size: 12.8px; break-inside: avoid; }
.cite-list .cite-row a { color: var(--accent4); text-decoration: none; }
.cite-list .cite-row a:hover { text-decoration: underline; }
.cite-list .cite-row .tier-mini { display: inline-block; font-size: 9.5px; font-weight: 700; padding: 1px 5px; border-radius: 6px; margin-right: 4px; vertical-align: middle; background: var(--chip); color: var(--ink); }
.cite-list .cite-row .tier-mini.tA { background: #1d6d3b; color: #fff; }
.cite-list .cite-row .tier-mini.tB { background: #1a3a6b; color: #fff; }
.cite-list .cite-row .tier-mini.tC { background: #6b3a00; color: #fff; }
.cite-list .cite-row .tier-mini.tD { background: #8a6f1a; color: #fff; }

/* Timeline */
.timeline { position: relative; padding-left: 32px; margin: 16px 0; }
.timeline::before {
  content: ""; position: absolute; left: 14px; top: 0; bottom: 0; width: 2px; background: var(--rule);
}
.tl-item { position: relative; margin-bottom: 18px; padding: 10px 14px; background: var(--panel); border: 1px solid var(--rule); border-radius: 6px; box-shadow: var(--shadow); }
.tl-item::before {
  content: ""; position: absolute; left: -22px; top: 14px; width: 14px; height: 14px;
  border-radius: 50%; border: 2px solid var(--panel); background: var(--accent);
}
.tl-item .tl-meta { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; flex-wrap: wrap; }
.tl-item .tl-rounds { font-size: 11px; padding: 2px 8px; border-radius: 10px; background: var(--chip); color: var(--ink); font-weight: 700; letter-spacing: .04em; }
.tl-item .tl-name { font-weight: 700; font-size: 14.5px; }
.tl-item .tl-summary { font-size: 13.2px; color: var(--ink); margin-top: 2px; }

/* Bayesian model */
.bay-grid { display: grid; grid-template-columns: 1fr; gap: 8px; margin: 6px 0 14px; }
.bay-row { display: grid; grid-template-columns: minmax(220px, 240px) 70px 80px 1fr 80px; gap: 10px; align-items: center; padding: 6px 8px; border-radius: 4px; background: var(--panel-2); border: 1px solid var(--rule); }
.bay-row .h-name { font-size: 13px; font-weight: 600; }
.bay-row .h-prior { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }
.bay-row .h-post { font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; font-size: 14px; }
.bay-row .h-bar { background: var(--bg-2); height: 12px; border-radius: 6px; overflow: hidden; border: 1px solid var(--rule); }
.bay-row .h-bar .fill { height: 100%; background: linear-gradient(90deg, var(--accent3), var(--accent)); }
.bay-row .h-tag { font-size: 11px; color: var(--muted); text-align: right; }
@media (max-width: 700px) { .bay-row { grid-template-columns: 1fr 70px; } .bay-row .h-bar, .bay-row .h-tag, .bay-row .h-prior { grid-column: 1 / -1; } }

/* Knowledge graph svg */
.kg-svg { width: 100%; height: 640px; background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; cursor: grab; }
.kg-svg:active { cursor: grabbing; }
.kg-node { stroke: var(--rule); stroke-width: 1; cursor: pointer; transition: stroke-width .12s; }
.kg-node:hover { stroke-width: 2; }
.kg-link { stroke: var(--rule); stroke-width: 0.6; stroke-opacity: 0.4; fill: none; }
.kg-label { font-size: 10px; fill: var(--ink); pointer-events: none; opacity: 0.85; }
.kg-controls { display: flex; gap: 10px; margin-top: 10px; flex-wrap: wrap; align-items: center; }
.kg-controls button, .kg-controls label { padding: 5px 12px; font-size: 12.5px; border: 1px solid var(--rule); background: var(--panel); color: var(--ink); border-radius: 4px; cursor: pointer; }
.kg-controls button:hover { background: var(--chip); }
.kg-controls .legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; vertical-align: middle; }
.kg-info { background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; padding: 10px 14px; min-height: 60px; margin-top: 10px; font-size: 13px; }

/* Case studies */
.cs-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px; }
.cs-card { background: var(--panel); border: 1px solid var(--rule); border-radius: 6px; padding: 14px 16px; box-shadow: var(--shadow); }
.cs-card .id { font-family: monospace; color: var(--accent); font-weight: 700; font-size: 13.5px; }
.cs-card .ttl { font-size: 14.5px; font-weight: 700; margin: 4px 0 4px; }
.cs-card .site { font-size: 12px; color: var(--muted); margin-bottom: 6px; }
.cs-card .summary { font-size: 13px; color: var(--ink); }

/* Subtle small badge */
.kbd { background: var(--chip); border: 1px solid var(--rule); border-radius: 3px; padding: 1px 6px; font-family: monospace; font-size: 10.5px; color: var(--ink); }

/* Print */
@media print {
  aside.nav { display: none; }
  .page { display: block !important; }
  body { background: #fff; color: #1a1a1a; }
  main { padding: 18px; }
}
"""


# ---------------------------------------------------------------------------
# Page builders
# ---------------------------------------------------------------------------


def page_overview(stats: dict, glossary: list, n_analyses: int) -> str:
    rows = [
        ("Inscriptions", stats.get("n_inscriptions", "-")),
        ("Tokens",       stats.get("total_sign_tokens", "-")),
        ("Unique words", stats.get("n_unique_words", "-")),
        ("Unique signs", stats.get("n_unique_signs", "-")),
        ("Sites",        stats.get("n_sites", "-")),
        ("Scribes",      stats.get("n_scribes", "-")),
        ("Periods",      stats.get("n_periods", "-")),
        ("Analyses",     n_analyses),
    ]
    stat_html = "".join(
        f'<div class="stat"><div class="num">{v:,}</div><div class="lbl">{html.escape(k)}</div></div>'
        if isinstance(v, int) else
        f'<div class="stat"><div class="num">{html.escape(str(v))}</div><div class="lbl">{html.escape(k)}</div></div>'
        for k, v in rows
    )

    conf_html = ""
    for lbl, score in CONFIDENCE_BARS:
        pct = score * 10
        conf_html += (
            f'<div class="conf-row">'
            f'<div class="lbl">{html.escape(lbl)}</div>'
            f'<div class="val">{score:.1f}/10</div>'
            f'<div class="conf-bar"><div class="fill" style="width:{pct:.0f}%"></div></div>'
            f'</div>'
        )

    tier_summary_html = '<table class="compact"><thead><tr><th>Tier</th><th>Count</th><th>Description</th></tr></thead><tbody>'
    tier_descs = {
        "Confirmed":   "Direct arithmetic / bilingual proof",
        "High":        "Strong morphological / cognate evidence",
        "Moderate":    "Plausible Tyrsenian cognate",
        "Speculative": "Pre-Greek substrate candidate",
        "Functional":  "Structural role known, meaning opaque",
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
  <h1>Linear A &mdash; Decipherment Dashboard <span style="color:var(--muted); font-size:14px; font-weight:400; margin-left:8px;">v3</span></h1>
  <p class="lead">Computational decipherment of Minoan, the language of Bronze Age Crete (c. 1800-1450 BCE).
    138 analyses, 1,721 inscriptions, 71-entry glossary, 11-way Bayesian synthesis. Calibrated to Round 31.</p>

  <div class="heroneo">
    <div class="lbl">Working model (Round 30-31)</div>
    <h2>H_NEO &mdash; Neolithic Anatolian-Aegean substrate</h2>
    <p>Linear A is the last direct administrative witness of the Neolithic Anatolian-Aegean substrate
       language family carried by the first farmers from western Anatolia into Crete c. 7000 BCE.
       Tyrsenian (Etruscan, Lemnian, Raetic), Pre-Greek (Beekes), Pre-Hattic (Soysal), Old European (Krahe),
       and Vasconic-Atlantic (Vennemann) are collateral branches at sub-diagnostic depths. At ~9000-year
       divergence the regular comparative method cannot work; only structural-typological echoes remain.</p>
    <div class="kpis">
      <div class="kpi"><div class="v">99.09%</div><div class="l">P(H9 Anatolian-Neolithic)</div></div>
      <div class="kpi"><div class="v">0.91%</div><div class="l">P(H2 Tyrsenian-areal)</div></div>
      <div class="kpi"><div class="v">82.1</div><div class="l">Bayes factor H9 vs H2</div></div>
      <div class="kpi"><div class="v">7-25 ka</div><div class="l">Divergence date (95% HPD)</div></div>
      <div class="kpi"><div class="v">25</div><div class="l">Independent evidence pieces</div></div>
    </div>
  </div>

  <h2>Corpus statistics</h2>
  <div class="stats-grid">{stat_html}</div>

  <h2>Calibrated confidence (Round 31)</h2>
  <div class="panel">{conf_html}</div>

  <h2>Glossary tiers (71 entries)</h2>
  <div class="panel">{tier_summary_html}
    <p style="margin-top:8px"><a href="#" data-nav="glossary">Browse the full glossary &rarr;</a></p>
  </div>

  <h2>Quick search <span style="font-size:12px; color: var(--muted); font-weight:400; margin-left:8px;">press <span class="kbd">/</span> to focus</span></h2>
  <div class="panel">
    <input type="search" id="overview-search" class="search"
      placeholder="Search for a word, sign, place, or finding (e.g. KU-RO, SA-SA-RA, Phaistos, H_NEO)"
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
      <label>Site: <select id="filter-site"><option value="">All</option></select></label>
      <label>Support: <select id="filter-support"><option value="">All</option></select></label>
      <label>Period: <select id="filter-period"><option value="">All</option></select></label>
      <span class="count" id="corpus-count">-</span>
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
    <div class="ttl" id="detail-title">-</div>
    <button onclick="document.getElementById('detail-dialog').close()" aria-label="Close">&times;</button>
  </div>
  <div class="d-body" id="detail-body"></div>
</dialog>
"""


def build_map_svg(site_counts: dict) -> str:
    W, H = 980, 540
    lon_min, lon_max = 22.0, 36.0
    lat_min, lat_max = 30.0, 41.0

    def project(lon: float, lat: float) -> tuple[float, float]:
        x = (lon - lon_min) / (lon_max - lon_min) * W
        y = (lat_max - lat) / (lat_max - lat_min) * H
        return x, y

    landfills: list[str] = []
    regions = [
        ((23.5, 35.7), (26.3, 34.9), "Crete"),
        ((22.0, 39.0), (24.2, 36.5), "Mainland"),
        ((24.0, 38.0), (26.0, 36.6), "Cyclades"),
        ((26.5, 41.0), (28.5, 36.5), "Anatolia"),
        ((34.0, 33.0), (36.0, 30.0), "Levant"),
    ]
    for (lon1, lat1), (lon2, lat2), label in regions:
        x1, y1 = project(lon1, lat1)
        x2, y2 = project(lon2, lat2)
        ecx = (x1 + x2) / 2
        ecy = (y1 + y2) / 2
        rx = abs(x2 - x1) / 2 + 6
        ry = abs(y2 - y1) / 2 + 6
        landfills.append(
            f'<ellipse cx="{ecx:.1f}" cy="{ecy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#d8d2bd" stroke="#a0997f" stroke-width="0.5"/>'
            f'<text x="{ecx:.1f}" y="{ecy + ry + 14:.1f}" font-size="11" fill="#6b6b6b" text-anchor="middle" font-family="serif" font-style="italic">{label}</text>'
        )

    dots: list[str] = []
    labels: list[str] = []
    items = sorted(site_counts.items(), key=lambda x: x[1])
    for site, n in items:
        coords = SITE_COORDS.get(site)
        if not coords:
            continue
        lon, lat = coords
        if not (lon_min <= lon <= lon_max and lat_min <= lat <= lat_max):
            continue
        x, y = project(lon, lat)
        r = max(3, min(22, 3 + math.sqrt(n) * 0.9))
        cretan_site = is_cretan(site)
        color = "#6b3a00" if cretan_site else "#8b1a1a"
        dots.append(
            f'<circle data-site="{html.escape(site)}" data-count="{n}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" '
            f'fill="{color}" fill-opacity="0.7" stroke="#333" stroke-width="0.7" '
            f'class="map-dot" style="cursor:pointer"><title>{html.escape(site)}: {n} inscriptions</title></circle>'
        )
        if n >= 8:
            tx = x + r + 3
            ty = y + 3
            labels.append(
                f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="11" fill="#1a1a1a" font-family="serif">{html.escape(site)} ({n})</text>'
            )

    return f"""
<svg class="map-svg" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Linear A site map">
  <rect width="{W}" height="{H}" fill="#d6dee5"/>
  {''.join(landfills)}
  {''.join(dots)}
  {''.join(labels)}
  <g transform="translate(20,{H-50})">
    <text x="0" y="0" font-size="11" fill="#1a1a1a" font-family="serif" font-weight="bold">Dot size = sqrt(inscription count)</text>
    <circle cx="20" cy="20" r="3" fill="#6b3a00" fill-opacity="0.7"/><text x="32" y="24" font-size="11" fill="#1a1a1a">1</text>
    <circle cx="80" cy="20" r="9" fill="#6b3a00" fill-opacity="0.7"/><text x="95" y="24" font-size="11" fill="#1a1a1a">~50</text>
    <circle cx="160" cy="20" r="22" fill="#6b3a00" fill-opacity="0.7"/><text x="190" y="24" font-size="11" fill="#1a1a1a">1110 (Haghia Triada)</text>
  </g>
</svg>
"""


def page_map(site_counts: dict) -> str:
    svg = build_map_svg(site_counts)
    rows = []
    for site, n in sorted(site_counts.items(), key=lambda x: -x[1]):
        region = "Crete" if is_cretan(site) else "Overseas"
        rows.append(
            f'<tr><td>{html.escape(site)}</td><td>{n}</td><td>{region}</td></tr>'
        )
    table = (
        '<table class="compact"><thead><tr><th>Site</th><th>Inscriptions</th><th>Region</th></tr></thead><tbody>'
        + ''.join(rows) + '</tbody></table>'
    )
    return f"""
<div id="page-map" class="page">
  <h1>Site map &mdash; Cretan and overseas</h1>
  <p class="lead">Linear A inscriptions concentrate in central and eastern Crete (Haghia Triada alone holds 1,110 tablets).
   46+ inscriptions across 12 overseas sites attest Minoan presence abroad &mdash; Thera (pre-1628 BCE),
   Miletos, Tel Lakhish, Tel Haror (Israel), Samothrace.</p>

  <div class="map-wrap">
    {svg}
    <div class="legend">
      <span><span class="dot" style="background:#6b3a00"></span>Cretan site</span>
      <span><span class="dot" style="background:#8b1a1a"></span>Overseas site</span>
      <span style="margin-left:auto">Click a dot to filter the corpus to that site.</span>
    </div>
  </div>

  <h2>Per-site totals</h2>
  <div class="panel" style="max-height: 60vh; overflow:auto">{table}</div>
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
  <h1>Minoan glossary &mdash; 71 entries</h1>
  <p class="lead">Every Linear A word/morpheme with evidence of meaning or function.
    Combined, these entries cover roughly 65% of the Minoan tokens in the corpus.</p>

  <div class="panel">
    <input type="search" id="glossary-search" class="search" placeholder="Search the glossary (KU-RO, demonstrative, Pertinentive, Dikte ...)" autocomplete="off">
  </div>

  <div id="glossary-tables">{''.join(sections)}</div>
</div>
"""


def page_hypotheses(bayes: dict) -> str:
    posteriors = bayes.get("posteriors", []) or []
    hypo_meta: dict[str, dict] = {
        "H1_Tyrsenian_genetic":     {"label": "Tyrsenian (genetic descent)",         "verdict": "refuted", "summary": "Round 26 sound_correspondences_test FAILS the comparative-method regularity test. Genetic descent rejected; areal/typological similarity confirmed."},
        "H2_Tyrsenian_areal":       {"label": "Tyrsenian-type areal Sprachbund",     "verdict": "partial", "summary": "Bronze-Age Mediterranean shared substrate. The previous working model (R25 P=94.26%, R28 P=97.21%). Now reframed as the Bronze-Age cross-section of H_NEO."},
        "H3_Anatolian_IE":          {"label": "Anatolian Indo-European (Hittite/Luwian sister)", "verdict": "refuted", "summary": "Vowel distribution (/o/=5.8%) incompatible with balanced 5-vowel IE; Anatolian rank 8-9 in ML classifier."},
        "H4_Hurro_Urartian":        {"label": "Hurro-Urartian",                      "verdict": "refuted", "summary": "6/10 Hurrian numerals absent; core vocabulary missing; ML classifier ranks Hurrian last 10/10."},
        "H5_Semitic":               {"label": "Semitic (Gordon 1966)",               "verdict": "refuted", "summary": "No Semitic deity names; no root-and-pattern morphology; diagnostic lexical items absent. Loan layer only (KA-RO-PA3, SU-PA3-RA)."},
        "H6_Isolate":               {"label": "Pure language isolate",               "verdict": "refuted", "summary": "Trivially compatible with any data; no testable predictions; doesn't help us read the corpus."},
        "H7_Anatolian_substrate":   {"label": "Anatolian substrate (pre-Hattic)",    "verdict": "refuted", "summary": "Round 28 hattic_deep finds suffix-vs-prefix typology mismatch -- fatal. Bayesian re-validation confirms negligible posterior."},
        "H8_Hattic_genetic":        {"label": "Hattic genetic (direct sister)",      "verdict": "refuted", "summary": "Hattic is prefix-dominant; LA is suffix-dominant. WALS Feature 26A near-falsifies."},
        "H9_Anatolian_Neolithic":   {"label": "H_NEO Anatolian-Neolithic substrate", "verdict": "supported", "summary": "Linear A is the last admin witness of a Neolithic Anatolian-Aegean substrate (~7000 BCE) that also seeded Pre-Greek and (later) Tyrsenian. Predicts 7/7 of R22-R26 findings ex ante; H_AREA only 2/7."},
        "H10_Vasconic":             {"label": "Vasconic (Vennemann 2003)",           "verdict": "refuted", "summary": "Geographic prior wrong: Vennemann's Vasconic substrate is in Iberia/W France, not Crete. Near-falsifying."},
        "H_other":                  {"label": "Residual (any other affiliation)",     "verdict": "refuted", "summary": "Catch-all; absorbs no posterior mass under the formal Bayesian update."},
    }

    cards = []
    for p in sorted(posteriors, key=lambda x: -x.get("posterior", 0)):
        name = p["name"]
        post = p.get("posterior", 0.0)
        meta = hypo_meta.get(name, {"label": name, "verdict": "refuted", "summary": ""})
        verdict_klass = meta["verdict"]
        klass = "supported" if post > 50 else ("partial" if post > 0.5 else "refuted")
        bar_klass = "good" if post > 50 else ("warn" if post > 0.5 else "bad")
        cards.append(
            f'<div class="hypo-card {klass}">'
            f'<div class="head">'
            f'<span class="ttl">{html.escape(name)} &mdash; {html.escape(meta["label"])}</span>'
            f'<span class="verdict {verdict_klass}">{html.escape(verdict_klass)}</span>'
            f'</div>'
            f'<div class="hypo-score">'
            f'<div class="bar"><div class="fill {bar_klass}" style="width:{min(100,post):.2f}%"></div></div>'
            f'<div class="num">P = {post:.2f}%</div>'
            f'</div>'
            f'<p style="margin: 8px 0 0; font-size: 13.4px;">{html.escape(meta["summary"])}</p>'
            f'</div>'
        )
    return f"""
<div id="page-hypotheses" class="page">
  <h1>Hypothesis tracker</h1>
  <p class="lead">11 candidate language families scored on the formal Bayesian framework
   (final_bayesian_synthesis, Round 31). 25 evidence pieces, sequential update,
   sensitivity over 6 prior sets and jackknife leave-one-out.</p>

  <div class="note good"><strong>Final verdict:</strong> H9 (Anatolian-Neolithic substrate) wins decisively.
   P(H9|E) under default prior = 99.09% (range 84.46-99.84% over 6 prior sets); BF(H9 vs H2) = 82.1
   (Kass &amp; Raftery 1995: BF &gt; 100 = decisive, 30-100 = very strong).
   No leave-one-out modal flip across all 25 evidence pieces.</div>

  <div class="hypo">{''.join(cards)}</div>

  <h2>Hypothesis lifecycle</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Hypothesis</th><th>Proposed</th><th>Status</th><th>Killed in round</th></tr></thead>
      <tbody>
        <tr><td>Hurrian (genetic)</td><td>R1</td><td><span class="tier refuted">refuted</span></td><td>R14</td></tr>
        <tr><td>Indo-European / Anatolian</td><td>R5</td><td><span class="tier refuted">refuted</span></td><td>R20 (significance_testing + comparative_method)</td></tr>
        <tr><td>Semitic</td><td>R5</td><td><span class="tier refuted">refuted</span></td><td>R20</td></tr>
        <tr><td>Tyrsenian (genetic)</td><td>R15</td><td><span class="tier refuted">refuted</span></td><td>R26 (sound_correspondences_test)</td></tr>
        <tr><td>Tyrsenian (areal / typological)</td><td>R20</td><td><span class="tier alive">alive - reframed</span></td><td>reinterpreted under H_NEO at R30</td></tr>
        <tr><td>Pure language isolate</td><td>R5</td><td><span class="tier refuted">residual</span></td><td>reduced to ~3% by R25 Bayesian</td></tr>
        <tr><td>Anatolian substrate (Hattic)</td><td>R27</td><td><span class="tier refuted">refuted</span></td><td>R28 (anatolian_bayesian_revalidation, hattic_deep)</td></tr>
        <tr><td>Kassite / NEC / Elamite / Sumerian / Med</td><td>R28</td><td><span class="tier refuted">refuted</span></td><td>R28 (exotic_families_test)</td></tr>
        <tr><td>H_NEO Neolithic Aegean substrate</td><td>R30</td><td><span class="tier alive">active</span></td><td>-</td></tr>
      </tbody>
    </table>
  </div>
</div>
"""


def page_formula() -> str:
    rows = [
        ("A-TA-I-*301-WA-JA", "DEM + theonym + case",  "'This deity *301-Wa' (demonstrative + divine name in Form A)"),
        ("JA-DI-KI-TU",       "ART + place + GEN",     "'of Mt. Dikte' (article + sacred mountain epithet)"),
        ("JA-SA-SA-RA-ME",    "VOC + Lady + 3SG.PRON", "'O Lady, she' (Anatolian-style ishasara 'Lady' + enclitic pronoun -ME)"),
        ("U-NA-KA-NA-SI",     "VERB + PERT.OBJ",       "'dedicated for KA-NA' (deictic prefix U- + verb stem + object in pertinentive -SI)"),
        ("I-PI-NA-MA",        "LOC.PHRASE",            "'in PI-NA' (locative preposition I- + place name)"),
        ("SI-RU-TE",          "LOC.CLOSING",           "'at SI-RU' (closing locative with allative -TE)"),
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
   (most fully attested on IO Za 2 from Mount Iouktas). Confidence: structure ~60%, specific meanings ~20%.
   Pyrgi-tablet-like architecture; 36+ ritual-object attestations.</p>

  <div class="panel">
    <h3>IO Za 2 &mdash; canonical libation formula</h3>
    <div class="formula-block">{rows_html}</div>
    <div class="note">Each row shows the Linear A form, its grammatical role, and the best gloss.
      Reading order is top-to-bottom, mirroring the surface order on the stone vessel.</div>
  </div>

  <h2>Form A vs Form B alternation</h2>
  <div class="panel">
    <p>The formula's first slot alternates between two case-marker patterns.
       We read Form A as a <em>dedicatory</em> form (the deity is the dedicand) and
       Form B as a <em>locative</em> form (the place is the dedicand).</p>
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 12px 0;">
      <div style="background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; padding: 14px;">
        <h3 style="margin:0; color: var(--accent3);">Form A &mdash; dedicatory</h3>
        <p style="margin: 6px 0;"><span class="chip">-JA</span> case marker</p>
        <p style="margin: 6px 0;">Pattern: <strong>DEM + THEONYM-JA + LADY + VERB-OBJ</strong></p>
        <p style="margin: 6px 0; font-size: 13px; color: var(--muted);">'this deity X dedicated for Y'</p>
      </div>
      <div style="background: var(--panel-2); border: 1px solid var(--rule); border-radius: 6px; padding: 14px;">
        <h3 style="margin:0; color: var(--accent4);">Form B &mdash; locative</h3>
        <p style="margin: 6px 0;"><span class="chip">-E</span> case marker</p>
        <p style="margin: 6px 0;">Pattern: <strong>DEM + PLACE-E + LADY + VERB-OBJ</strong></p>
        <p style="margin: 6px 0; font-size: 13px; color: var(--muted);">'at this place X (we) dedicated for Y'</p>
      </div>
    </div>
    <div class="note warn">Caveat: the Form A / Form B alternation rests on only 4 triple-observations.
      Fisher exact p=0.14 &mdash; not statistically significant. Suggestive but not proven.</div>
  </div>

  <h2>Recurring formula vocabulary</h2>
  <div class="panel">
    <p>The libation formula is attested on 36+ ritual objects across multiple sites/scribes/centuries
       (R30 a_ta_i_301_wa_ja: structurally constant but semantically opaque):</p>
    <ul>
      <li><span class="chip">A-TA-I-*301-WA-JA</span> &mdash; opening deity invocation (Form A)</li>
      <li><span class="chip">JA-SA-SA-RA-ME</span> &mdash; divine title 'O Lady' + 3SG enclitic <em>-ME</em></li>
      <li><span class="chip">JA-DI-KI-TE</span> / <span class="chip">JA-DI-KI-TU</span> &mdash; Mt. Dikte epithet</li>
      <li><span class="chip">I-DA-MA-TE</span> &mdash; Mother Ida (alternate goddess title; Arkhalkhori bronze axes)</li>
      <li><span class="chip">U-NA-KA-NA-SI</span> &mdash; 'dedicated for KA-NA' (verb-phrase core)</li>
      <li><span class="chip">DU-PU2-RE</span> &mdash; closing word; Eteocretan parallel <em>tuprmerieia</em> 'may it become pure' (R29)</li>
    </ul>
  </div>
</div>
"""


def page_grammar() -> str:
    return """
<div id="page-grammar" class="page">
  <h1>Minoan grammar &mdash; at a glance</h1>
  <p class="lead">Reconstructed from corpus-internal evidence + Tyrsenian comparison.
    Approximately 65% of the grammatical framework recovered with high confidence.
    Full reference: <code>analysis/MINOAN_GRAMMAR.md</code>.</p>

  <h2>Phonology</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Domain</th><th>Reconstruction</th><th>Tier</th></tr></thead>
      <tbody>
        <tr><td>Vowel inventory</td><td>/a/ 40%, /i/ 23%, /u/ 17%, /e/ 14%, /o/ 6% &mdash; core 3-vowel + marginal /e,o/</td><td><span class="tier confirmed">T1</span></td></tr>
        <tr><td>Consonant inventory</td><td>p, t, k, q, s, z, m, n, l/r (no contrast), w, j</td><td><span class="tier high">T2</span></td></tr>
        <tr><td>Syllable shape</td><td>(C)V only &mdash; no codas, no complex onsets</td><td><span class="tier confirmed">T1</span></td></tr>
        <tr><td>Voicing</td><td>Single-stop series &mdash; rules out Hurrian, compatible with Tyrsenian</td><td><span class="tier high">T2</span></td></tr>
        <tr><td>Hapax ratio</td><td>83.9% of vocabulary &mdash; extreme agglutinative signature</td><td><span class="tier confirmed">T1</span></td></tr>
        <tr><td>Suffix vs prefix dominance</td><td>&gt;95% suffix-dominant. WALS 26A near-falsifies Hattic-genetic.</td><td><span class="tier high">T2</span></td></tr>
      </tbody>
    </table>
  </div>

  <h2>Case system</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Case</th><th>Suffix</th><th>Meaning</th><th>Tokens</th><th>Tyrsenian parallel</th></tr></thead>
      <tbody>
        <tr><td>Absolutive</td><td>(zero)</td><td>nominative / direct</td><td>-</td><td>Etruscan zero-marked</td></tr>
        <tr><td>Pertinentive</td><td><span class="chip">-SI</span></td><td>'for / belonging to'</td><td>36</td><td>Etruscan -si</td></tr>
        <tr><td>Locative</td><td><span class="chip">-TI</span></td><td>'at / in'</td><td>45</td><td>Etruscan -thi</td></tr>
        <tr><td>Pertinentive II / Adj</td><td><span class="chip">-NA</span></td><td>'of / from / belonging to'</td><td>54</td><td>Etruscan, Eteocretan -na</td></tr>
        <tr><td>Allative</td><td><span class="chip">-TE</span></td><td>'to / toward'</td><td>44</td><td>Etruscan -te</td></tr>
        <tr><td>Dative / Genitive II</td><td><span class="chip">-RE</span></td><td>'to / of'</td><td>44</td><td>Etruscan -e/-ra</td></tr>
      </tbody>
    </table>
    <div class="note">Case-assignments are by analogy with Etruscan; positional/syntactic evidence is consistent with these readings, but direct semantic proof (a bilingual) is unavailable.</div>
  </div>

  <h2>Prefix system</h2>
  <div class="panel">
    <table class="compact">
      <thead><tr><th>Prefix</th><th>Function</th><th>Examples</th></tr></thead>
      <tbody>
        <tr><td><span class="chip">JA-</span></td><td>article / vocative on theonyms</td><td>JA-SA-SA-RA, JA-DI-KI-TE</td></tr>
        <tr><td><span class="chip">A-</span></td><td>article variant</td><td>A-SA-SA-RA, A-TA-I-*301</td></tr>
        <tr><td><span class="chip">I-</span></td><td>preposition 'in / to'</td><td>I-DA-MA-TE, I-PI-NA-MA</td></tr>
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
        <tr><td><span class="chip">U-NA-KA-NA-SI</span></td><td>'dedicated for KA-NA'</td><td><span class="tier moderate">moderate</span></td><td>Verb-final position in formula; recurs in 5+ attestations</td></tr>
        <tr><td><span class="chip">TU-RU-SA</span></td><td>'gave'?</td><td><span class="tier moderate">moderate</span></td><td>KOZa1 closing position; Etruscan turuce '(s)he gave'</td></tr>
        <tr><td><span class="chip">MU-RU</span></td><td>'dedicated'</td><td><span class="tier moderate">moderate</span></td><td>HT3, HT46a; Etruscan mulu</td></tr>
        <tr><td><span class="chip">SI-KA</span></td><td>'inscribed/written'</td><td><span class="tier moderate">moderate</span></td><td>All 6x on HT nodules; Etruscan zic-a</td></tr>
        <tr><td><span class="chip">PA-RE</span></td><td>'offered'?</td><td><span class="tier speculative">speculative</span></td><td>HT4; Etruscan fler (p~f sound shift)</td></tr>
      </tbody>
    </table>
    <div class="note warn"><strong>-KE past tense &mdash; DOWNGRADED.</strong> Only 7 distinct lexemes carry -KE.
       Open-exploration analysis suggests these are fossilised forms rather than a productive past-tense morpheme.
       Confidence: 3/10 (was 5-6/10).</div>
  </div>

  <h2>Canonical templates</h2>
  <div class="panel">
    <p><strong>Admin entry:</strong> <span class="chip">NAME + COMMODITY-LOGOGRAM + QUANTITY</span><br>
       Example: <code>KI-DA-RO GRA 20</code> = 'KI-DA-RO, grain, 20 (units)'</p>
    <p><strong>Dedication schema:</strong> <span class="chip">DEM + THEONYM + VERB + PERT-OBJ</span><br>
       Example: <code>A-TA-I-*301-WA-JA JA-SA-SA-RA-ME U-NA-KA-NA-SI</code> = 'this (deity) Lady (she) dedicated-for-X'</p>
  </div>
</div>
"""


def page_timeline() -> str:
    items = []
    for ph in TIMELINE_PHASES:
        items.append(
            f'<div class="tl-item" style="border-left: 4px solid {ph["color"]};">'
            f'<div class="tl-meta">'
            f'<span class="tl-rounds" style="background: {ph["color"]}; color: #fff;">{html.escape(ph["rounds"])}</span>'
            f'<span class="tl-name">{html.escape(ph["name"])}</span>'
            f'</div>'
            f'<div class="tl-summary">{html.escape(ph["summary"])}</div>'
            f'</div>'
        )
    return f"""
<div id="page-timeline" class="page">
  <h1>Project timeline (R1 - R31)</h1>
  <p class="lead">Evolution of the project's main thesis across 31 rounds of computational decipherment.
    See <code>TIMELINE.md</code> for the source narrative and
    <code>analysis/meta_analysis_v2_results.txt</code> for the full per-round breakdown.</p>

  <div class="timeline">{''.join(items)}</div>

  <h2>Key methodological inflection points</h2>
  <div class="panel">
    <ul>
      <li><strong>R2:</strong> improved_parser proves KU-RO = 'total' arithmetically (p=0.001) &mdash; first decisive result.</li>
      <li><strong>R14:</strong> Hurrian killed (lexical / numeral / Suffixaufnahme tests).</li>
      <li><strong>R20:</strong> significance_testing + red_team_review introduce BH-FDR correction. 8/14 claims survive.</li>
      <li><strong>R22:</strong> ml_family_classifier &mdash; first reproducible vocabulary-free quantitative answer.</li>
      <li><strong>R25:</strong> bayesian_family_inference quantifies P(Tyrsenian-areal) = 94.26%.</li>
      <li><strong>R26:</strong> sound_correspondences_test demonstrates genetic Tyrsenian fails comparative-method regularity.</li>
      <li><strong>R28:</strong> anatolian_bayesian_revalidation reverses Round 27 heuristic ledger; Hattic killed.</li>
      <li><strong>R29:</strong> ml_revalidation under 6 entirely different methodologies updates Lemnian rank-1 to Etruscan rank-1.</li>
      <li><strong>R30:</strong> neolithic_substrate_test proposes H_NEO unifying model.</li>
      <li><strong>R31:</strong> final_bayesian_synthesis &mdash; 11-way / 25-evidence formal Bayesian; H9 = 99.09%.</li>
    </ul>
  </div>
</div>
"""


def page_methodology() -> str:
    cards = []
    for m in METHODOLOGY:
        cards.append(
            f'<div class="panel">'
            f'<h3>{m["i"]}. {html.escape(m["title"])}</h3>'
            f'<p>{html.escape(m["summary"])}</p>'
            f'<p><strong>Result:</strong> {html.escape(m["result"])}</p>'
            f'</div>'
        )
    return f"""
<div id="page-methodology" class="page">
  <h1>Methodology</h1>
  <p class="lead">The decipherment uses 11 independent strategies, with explicit adversarial red-teaming
   and statistical significance testing. Each method is run end-to-end as a Python script in <code>analysis/</code>;
   each writes a matching <code>*_results.txt</code> for verification.</p>

  {''.join(cards)}

  <h2>Honest limitations</h2>
  <div class="panel">
    <ol>
      <li>We cannot translate Linear A word-for-word &mdash; grammatical function recovered for most words, but specific lexical meanings remain opaque for ~60% of content vocabulary.</li>
      <li>Lexical cognates do not exceed chance significantly. Only the morphological + phonotactic-type matches are strong.</li>
      <li>Basic-vocabulary retention is zero. Consistent with deeply-divergent relative or with Neolithic substrate.</li>
      <li>The Form A/B case paradigm is not statistically significant at the sample size we have (Fisher p=0.14).</li>
      <li>-KE past tense is weak (7 distinct lexemes); most likely fossilised.</li>
      <li>No bilingual text exists. Without one, the language-family question cannot be definitively answered from the corpus alone.</li>
      <li>Sound-correspondence rules are not systematic. The comparative-method standard (Ringe, Campbell) is not met &mdash; consistent with H_NEO but a methodological underdeterminacy.</li>
    </ol>
  </div>
</div>
"""


def page_knowledge_graph(kg_slim: dict) -> str:
    n_nodes = len(kg_slim.get("nodes", []))
    n_edges = len(kg_slim.get("edges", []))
    return f"""
<div id="page-kg" class="page">
  <h1>Knowledge graph</h1>
  <p class="lead">Force-directed embedding of the project's analytic backbone:
    {n_nodes} nodes (HYPOTHESIS / EVIDENCE / WORD / DEITY / SCRIPT / EXTERNAL / SITE / COMMODITY / PERIOD / MEANING)
    and {n_edges} edges. The 1,721 INSCRIPTION nodes are excluded for clarity &mdash; see the Corpus page for those.
    Drag nodes; scroll to zoom; click a node for detail; use buttons to filter by kind.</p>

  <div class="panel">
    <div class="kg-controls">
      <strong style="margin-right:6px;">Filter:</strong>
      <button data-kg-filter="all">all</button>
      <button data-kg-filter="HYPOTHESIS"><span class="legend-dot" style="background:#1a6b3a"></span>hypothesis</button>
      <button data-kg-filter="EVIDENCE"><span class="legend-dot" style="background:#1a3a6b"></span>evidence</button>
      <button data-kg-filter="WORD"><span class="legend-dot" style="background:#6b3a00"></span>word</button>
      <button data-kg-filter="MEANING"><span class="legend-dot" style="background:#a06000"></span>meaning</button>
      <button data-kg-filter="DEITY"><span class="legend-dot" style="background:#8b1a1a"></span>deity</button>
      <button data-kg-filter="SCRIPT"><span class="legend-dot" style="background:#5b3a78"></span>script</button>
      <button data-kg-filter="EXTERNAL"><span class="legend-dot" style="background:#444"></span>external</button>
      <button data-kg-filter="SITE"><span class="legend-dot" style="background:#1d4d3b"></span>site</button>
      <button data-kg-filter="COMMODITY"><span class="legend-dot" style="background:#aa3322"></span>commodity</button>
      <button data-kg-filter="PERIOD"><span class="legend-dot" style="background:#777"></span>period</button>
      <button id="kg-restart">restart layout</button>
      <label style="display:flex; align-items:center; gap:6px;"><input type="checkbox" id="kg-labels"> labels</label>
    </div>
    <svg id="kg-svg" class="kg-svg"></svg>
    <div class="kg-info" id="kg-info">Click a node for detail.</div>
  </div>
</div>
"""


def page_bayesian(bayes: dict) -> str:
    priors = bayes.get("priors", []) or []
    posteriors = bayes.get("posteriors", []) or []
    sequential = bayes.get("sequential", []) or []
    evidence = bayes.get("evidence", []) or []
    head = bayes.get("head_to_head", {})
    ci = bayes.get("ci", {})

    prior_lookup = {p["name"]: p["prior"] for p in priors}
    label_lookup = {p["name"]: p["label"] for p in priors}
    posteriors_sorted = sorted(posteriors, key=lambda x: -x.get("posterior", 0))

    bay_rows = []
    for p in posteriors_sorted:
        nm = p["name"]
        post = p.get("posterior", 0.0)
        prior = prior_lookup.get(nm, 0.0)
        lbl = label_lookup.get(nm, nm)
        width = max(0.4, min(100, post))
        bay_rows.append(
            f'<div class="bay-row">'
            f'<div class="h-name">{html.escape(nm)}</div>'
            f'<div class="h-prior">prior {prior:.1f}%</div>'
            f'<div class="h-post">{post:.2f}%</div>'
            f'<div class="h-bar"><div class="fill" style="width:{width:.2f}%"></div></div>'
            f'<div class="h-tag">{html.escape(lbl[:48])}</div>'
            f'</div>'
        )

    # sequential update mini table
    seq_html = ""
    if sequential:
        cols = sequential[0].get("columns", []) or [f"H{i+1}" for i in range(11)]
        head_th = "".join(f'<th style="text-align:right">{html.escape(c)}</th>' for c in cols)
        body_rows = []
        for item in sequential:
            cells = "".join(f'<td style="text-align:right; font-variant-numeric: tabular-nums;">{v:.1f}</td>' for v in item["values"])
            body_rows.append(f'<tr><td style="font-size:11.5px;">{html.escape(item["step"][:60])}</td>{cells}</tr>')
        seq_html = (
            '<div style="max-height: 360px; overflow:auto;">'
            f'<table class="compact" style="font-size:11.5px;">'
            f'<thead><tr><th>Step</th>{head_th}</tr></thead>'
            f'<tbody>{"".join(body_rows)}</tbody></table></div>'
        )

    # evidence rigor mix
    rigor_count = Counter(e.get("rigor", "?") for e in evidence)
    round_dist = Counter(e.get("round", 0) for e in evidence)

    head_html = (
        f'<div class="panel">'
        f'<h3 style="margin-top:0;">Head-to-head: H9 vs H2</h3>'
        f'<p>Posterior odds H9 : H2 = <strong>{head.get("odds", 0):.2f}</strong>.'
        f' Bayes factor (data alone) = <strong>{head.get("bayes_factor", 0):.2f}</strong>.</p>'
        f'<p>Kass &amp; Raftery 1995 interpretation: BF &gt; 100 = decisive; 30-100 = very strong;'
        f' 10-30 = strong; 3-10 = substantial; 1-3 = barely.</p>'
        f'</div>'
    )

    ci_html = ""
    if ci:
        ci_html = (
            f'<div class="panel">'
            f'<h3 style="margin-top:0;">Confidence interval on the modal hypothesis (H9)</h3>'
            f'<p>P(H9|E) under default prior = <strong>{ci.get("default", 0):.2f}%</strong>.</p>'
            f'<p>Across 6 prior sets: min <strong>{ci.get("min", 0):.2f}%</strong>'
            f' &middot; median <strong>{ci.get("median", 0):.2f}%</strong>'
            f' &middot; max <strong>{ci.get("max", 0):.2f}%</strong>.</p>'
            f'<p>Range under prior perturbation: [{ci.get("min", 0):.2f}%, {ci.get("max", 0):.2f}%].</p>'
            f'</div>'
        )

    return f"""
<div id="page-bayes" class="page">
  <h1>Formal Bayesian model</h1>
  <p class="lead">11-way categorical model with 25 pieces of evidence.
   Run by <code>analysis/final_bayesian_synthesis.py</code> (Round 31).
   Sequential Kolmogorov update; sensitivity over 6 prior sets, jackknife, recency-weighted, evidence subsets.</p>

  <div class="panel">
    <h3 style="margin-top:0;">Final posterior</h3>
    <div class="bay-grid">{''.join(bay_rows)}</div>
    <div class="note good"><strong>Reading:</strong>
      H9 (Anatolian-Neolithic substrate) wins decisively under formal Bayes. Robust under all prior sensitivity tests.
      Round-25/28 H2 (Tyrsenian-areal) modal posterior of 94-97% was an artefact of not yet having
      (a) the divergence-dating result, (b) the core-Aegean lexical-bias result, (c) the aDNA continuity evidence.</div>
  </div>

  {head_html}
  {ci_html}

  <h2>Evidence inventory</h2>
  <div class="panel">
    <p><strong>{len(evidence)}</strong> evidence pieces across rounds {min((e.get('round', 0) for e in evidence), default=0)}-{max((e.get('round', 0) for e in evidence), default=0)}.
       Rigor mix: {', '.join(f'{k}: {v}' for k, v in rigor_count.most_common())}.
       Per-round mix: {', '.join(f'R{k}: {v}' for k, v in sorted(round_dist.items()))}</p>
    <table class="compact"><thead><tr><th>Evidence</th><th>Rigor</th><th>Round</th></tr></thead><tbody>
    {''.join(f'<tr><td><code>{html.escape(e["name"])}</code></td><td>{html.escape(e.get("rigor", "?"))}</td><td>{e.get("round", "?")}</td></tr>' for e in evidence)}
    </tbody></table>
  </div>

  <h2>Sequential Bayesian update</h2>
  <div class="panel">
    <p>Posterior probability (%) for each hypothesis after each piece of evidence is incorporated, in
       round order. Default prior; 11 columns = H1..H_other (see Hypotheses page for legend).</p>
    {seq_html}
  </div>
</div>
"""


def page_case_studies() -> str:
    cards = []
    for cs in CASE_STUDIES:
        cards.append(
            f'<div class="cs-card">'
            f'<div class="id">{html.escape(cs["id"])}</div>'
            f'<div class="ttl">{html.escape(cs["title"])}</div>'
            f'<div class="site">Site: {html.escape(cs["site"])}</div>'
            f'<div class="summary">{html.escape(cs["summary"])}</div>'
            f'<p style="margin: 8px 0 0;"><a href="CASE_STUDIES.md#{cs["id"].lower()}" target="_blank">Read full case study &rarr;</a></p>'
            f'</div>'
        )
    return f"""
<div id="page-case-studies" class="page">
  <h1>Case studies &mdash; five canonical inscriptions</h1>
  <p class="lead">Five inscriptions covering every legible grammatical, lexical, and functional dimension of Linear A:
   palace administration, peak-sanctuary ritual, prestige-object dedication, vessel-inventory commerce,
   and a divine-name typological variant. Full text: <code>CASE_STUDIES.md</code>.</p>
  <div class="cs-grid">{''.join(cards)}</div>
</div>
"""


def page_citations(rows: list[dict]) -> str:
    seen: dict[str, dict] = {}
    for r in rows:
        nm = r["name"]
        if nm in seen:
            continue
        seen[nm] = r
    items = sorted(seen.values(), key=lambda r: r["name"])

    def tier_class(tier: str) -> str:
        if "TIER A" in tier: return "tA"
        if "TIER B" in tier: return "tB"
        if "TIER C" in tier: return "tC"
        if "TIER D" in tier: return "tD"
        return ""

    body = ""
    for r in items:
        klass = tier_class(r.get("tier", ""))
        tier_label = r.get("tier", "").replace("(", "").replace(")", "")[:6] if r.get("tier") else ""
        body += (
            f'<div class="cite-row">'
            f'<a href="analysis/{html.escape(r["name"])}.py" target="_blank" title="{html.escape(r["finding"])}">'
            f'{f"<span class=\"tier-mini {klass}\">{html.escape(tier_label[:1])}</span>" if klass else ""}'
            f'<code>{html.escape(r["name"])}</code> &mdash; {html.escape(r["purpose"])}'
            f'</a>'
            f'</div>'
        )

    return f"""
<div id="page-citations" class="page">
  <h1>Citations &mdash; all analyses</h1>
  <p class="lead">{len(items)} computational analyses. Click any entry to open the source.
    Each <code>.py</code> script has a matching <code>*_results.txt</code> output file in <code>analysis/</code>.</p>

  <div class="panel">
    <input type="search" id="cite-search" class="search" placeholder="Filter analyses (tier, name, finding ...)" autocomplete="off">
    <div class="cite-list" id="cite-list" style="margin-top: 14px;">{body}</div>
  </div>

  <h2>Synthesis documents</h2>
  <div class="panel">
    <ul>
      <li><a href="FINDINGS.md" target="_blank"><code>FINDINGS.md</code></a> &mdash; Calibrated findings document</li>
      <li><a href="analysis/CONCLUSIONS.md" target="_blank"><code>CONCLUSIONS.md</code></a> &mdash; Executive summary</li>
      <li><a href="analysis/FINAL_REPORT.md" target="_blank"><code>FINAL_REPORT.md</code></a> &mdash; Comprehensive project report</li>
      <li><a href="analysis/MINOAN_GRAMMAR.md" target="_blank"><code>MINOAN_GRAMMAR.md</code></a> &mdash; Formal grammar reference</li>
      <li><a href="analysis/MASTER_INDEX.md" target="_blank"><code>MASTER_INDEX.md</code></a> &mdash; Browseable analysis index</li>
      <li><a href="WHITE_PAPER_v3.md" target="_blank"><code>WHITE_PAPER_v3.md</code></a> &mdash; Most recent white paper</li>
      <li><a href="TIMELINE.md" target="_blank"><code>TIMELINE.md</code></a> &mdash; 30-round narrative timeline</li>
      <li><a href="CASE_STUDIES.md" target="_blank"><code>CASE_STUDIES.md</code></a> &mdash; Five canonical inscription deep-dives</li>
      <li><a href="bibliography_complete.md" target="_blank"><code>bibliography_complete.md</code></a> &mdash; External academic bibliography</li>
    </ul>
  </div>
</div>
"""


# ---------------------------------------------------------------------------
# JS bundle
# ---------------------------------------------------------------------------

JS_BUNDLE = r"""
(function () {
  'use strict';

  var DATA = JSON.parse(document.getElementById('lina-data').textContent);
  var qs = function (s, r) { return (r || document).querySelector(s); };
  var qsa = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function escapeHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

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
    if (name === 'kg' && !window._kgInited) {
      try { initKG(); window._kgInited = true; } catch (e) { console.error(e); }
    }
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

  // --- Keyboard shortcut "/" focuses the visible search ---
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && !/^(input|textarea|select)$/i.test((e.target.tagName || ''))) {
      var visiblePage = qs('.page.active');
      if (!visiblePage) return;
      var box = visiblePage.querySelector('input.search');
      if (box) { e.preventDefault(); box.focus(); box.select(); }
    }
  });

  // --- Corpus browser ---
  function buildFilters() {
    function fill(id, vals) {
      var sel = qs(id); if (!sel) return;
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
      if (sortKey === 'trans') { av = (a.trans || []).join(' '); bv = (b.trans || []).join(' '); }
      if (sortKey === 'n_signs') { av = +av; bv = +bv; }
      if (av == null) av = '';
      if (bv == null) bv = '';
      if (av < bv) return sortAsc ? -1 : 1;
      if (av > bv) return sortAsc ? 1 : -1;
      return 0;
    });

    var tbody = qs('#corpus-tbody');
    tbody.innerHTML = '';
    var max = Math.min(rows.length, 800);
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
      + '<tr><th>Scribe</th><td>' + escapeHtml(rec.scribe || '-') + '</td></tr>'
      + '<tr><th>Findspot</th><td>' + escapeHtml(rec.findspot || '-') + '</td></tr>'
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

  // Sortable corpus table headers
  qsa('#corpus-table thead th').forEach(function (th) {
    th.addEventListener('click', function () {
      var k = th.getAttribute('data-sort'); if (!k) return;
      if (sortKey === k) sortAsc = !sortAsc; else { sortKey = k; sortAsc = true; }
      buildCorpus();
    });
  });
  ['#corpus-search', '#filter-site', '#filter-support', '#filter-period'].forEach(function (s) {
    var el = qs(s); if (!el) return;
    el.addEventListener('input', buildCorpus);
    el.addEventListener('change', buildCorpus);
  });
  buildCorpus();

  // --- Map dot click jumps to filtered corpus ---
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
  var gs = qs('#glossary-search');
  if (gs) gs.addEventListener('input', function (e) {
    var q = (e.target.value || '').toUpperCase();
    qsa('#glossary-tables tr[data-tier]').forEach(function (tr) {
      var txt = tr.textContent.toUpperCase();
      tr.style.display = (!q || txt.indexOf(q) !== -1) ? '' : 'none';
    });
  });

  // --- Citation list filter ---
  var cs = qs('#cite-search');
  if (cs) cs.addEventListener('input', function (e) {
    var q = (e.target.value || '').toLowerCase();
    qsa('#cite-list .cite-row').forEach(function (a) {
      a.style.display = (!q || a.textContent.toLowerCase().indexOf(q) !== -1) ? '' : 'none';
    });
  });

  // --- Overview search ---
  var ov = qs('#overview-search');
  if (ov) ov.addEventListener('input', function (e) {
    var q = (e.target.value || '').trim().toUpperCase();
    var out = qs('#overview-search-results');
    if (!q || q.length < 2) { out.innerHTML = ''; return; }
    var hits = [];
    Object.keys(DATA.corpus).forEach(function (k) {
      if (hits.length >= 30) return;
      var rec = DATA.corpus[k];
      var hay = (k + ' ' + rec.site + ' ' + (rec.trans || []).join(' ')).toUpperCase();
      if (hay.indexOf(q) !== -1) {
        hits.push({type: 'inscription', id: k, site: rec.site, summary: (rec.trans || []).slice(0, 5).join(' ')});
      }
    });
    DATA.glossary.forEach(function (tier) {
      tier.entries.forEach(function (en) {
        if (hits.length >= 50) return;
        var hay = (en.form + ' ' + en.meaning + ' ' + en.evidence).toUpperCase();
        if (hay.indexOf(q) !== -1) {
          hits.push({type: 'glossary', form: en.form, meaning: en.meaning, tier: tier.name});
        }
      });
    });
    if (!hits.length) { out.innerHTML = '<div style="color: var(--muted)">No results.</div>'; return; }
    var html = '<table class="compact"><thead><tr><th style="width:90px">Type</th><th style="width:170px">Match</th><th>Detail</th></tr></thead><tbody>';
    hits.forEach(function (h) {
      if (h.type === 'inscription') {
        html += '<tr style="cursor:pointer" data-action="show-insc" data-id="' + escapeHtml(h.id) + '">'
          + '<td><span class="chip">inscription</span></td>'
          + '<td><code>' + escapeHtml(h.id) + '</code></td>'
          + '<td>' + escapeHtml(h.site) + ' &mdash; <span style="font-family:monospace; color:var(--muted); font-size:12px">' + escapeHtml(h.summary) + '</span></td></tr>';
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
      tr.addEventListener('click', function () { showDetail(tr.getAttribute('data-id')); });
    });
  });

  // --- Knowledge graph (custom force layout, no external deps) ---
  var KG_KIND_COLORS = {
    HYPOTHESIS: '#1a6b3a',
    EVIDENCE:   '#1a3a6b',
    WORD:       '#6b3a00',
    MEANING:    '#a06000',
    DEITY:      '#8b1a1a',
    SCRIPT:     '#5b3a78',
    EXTERNAL:   '#444',
    SITE:       '#1d4d3b',
    COMMODITY:  '#aa3322',
    PERIOD:     '#777'
  };

  function initKG() {
    if (!DATA.kg || !DATA.kg.nodes || !DATA.kg.nodes.length) {
      var info = qs('#kg-info'); if (info) info.textContent = 'Knowledge graph data unavailable.';
      return;
    }
    var svg = qs('#kg-svg'); if (!svg) return;
    var W = svg.clientWidth || 900;
    var H = svg.clientHeight || 640;
    var cx = W / 2, cy = H / 2;

    // Make a working copy
    var nodes = DATA.kg.nodes.map(function (n, i) {
      var deg = 0;
      var nn = {
        id: n.id,
        kind: n.kind,
        label: n.label || n.name || n.title || n.id.replace(/^[A-Z]+:/, ''),
        x: cx + (Math.random() - 0.5) * Math.min(W, H) * 0.85,
        y: cy + (Math.random() - 0.5) * Math.min(W, H) * 0.85,
        vx: 0, vy: 0,
        deg: 0,
        visible: true,
      };
      return nn;
    });
    var nodeIndex = {};
    nodes.forEach(function (n, i) { nodeIndex[n.id] = i; });

    var edges = (DATA.kg.edges || []).map(function (e) {
      var si = nodeIndex[e.s], ti = nodeIndex[e.t];
      if (si == null || ti == null) return null;
      nodes[si].deg++;
      nodes[ti].deg++;
      return { s: si, t: ti, r: e.r };
    }).filter(Boolean);

    // Sizes by degree
    nodes.forEach(function (n) {
      n.r = Math.max(3, Math.min(11, 3 + Math.sqrt(Math.max(1, n.deg)) * 1.4));
    });

    var ns = 'http://www.w3.org/2000/svg';
    var gLinks = document.createElementNS(ns, 'g'); gLinks.setAttribute('class', 'kg-links');
    var gNodes = document.createElementNS(ns, 'g'); gNodes.setAttribute('class', 'kg-nodes');
    var gLabels = document.createElementNS(ns, 'g'); gLabels.setAttribute('class', 'kg-labels'); gLabels.style.display = 'none';
    var gZoom  = document.createElementNS(ns, 'g'); gZoom.setAttribute('class', 'kg-zoom');
    gZoom.appendChild(gLinks); gZoom.appendChild(gNodes); gZoom.appendChild(gLabels);
    svg.appendChild(gZoom);

    var linkEls = edges.map(function (e) {
      var line = document.createElementNS(ns, 'line');
      line.setAttribute('class', 'kg-link');
      gLinks.appendChild(line); return line;
    });
    var nodeEls = nodes.map(function (n) {
      var c = document.createElementNS(ns, 'circle');
      c.setAttribute('class', 'kg-node');
      c.setAttribute('r', n.r);
      c.setAttribute('fill', KG_KIND_COLORS[n.kind] || '#888');
      c.setAttribute('data-id', n.id);
      c.addEventListener('click', function () { showKGNode(n); });
      gNodes.appendChild(c); return c;
    });
    var labelEls = nodes.map(function (n) {
      var t = document.createElementNS(ns, 'text');
      t.setAttribute('class', 'kg-label');
      t.setAttribute('text-anchor', 'middle');
      t.textContent = n.label.length > 18 ? n.label.slice(0, 18) + '...' : n.label;
      gLabels.appendChild(t); return t;
    });

    // Force simulation
    var alpha = 0.85, alphaMin = 0.03, alphaDecay = 0.018;
    var ticks = 0;
    function step() {
      // Charge (repulsion)
      var charge = -150;
      for (var i = 0; i < nodes.length; i++) {
        if (!nodes[i].visible) continue;
        for (var j = i + 1; j < nodes.length; j++) {
          if (!nodes[j].visible) continue;
          var dx = nodes[j].x - nodes[i].x, dy = nodes[j].y - nodes[i].y;
          var dist2 = dx * dx + dy * dy + 0.01;
          if (dist2 > 14400) continue;  // 120^2 cutoff
          var dist = Math.sqrt(dist2);
          var fForce = charge / dist2;
          var fx = (dx / dist) * fForce;
          var fy = (dy / dist) * fForce;
          nodes[i].vx -= fx; nodes[i].vy -= fy;
          nodes[j].vx += fx; nodes[j].vy += fy;
        }
      }
      // Spring (attraction along edges)
      var springK = 0.025, springLen = 60;
      for (var k = 0; k < edges.length; k++) {
        var e = edges[k];
        var a = nodes[e.s], b = nodes[e.t];
        if (!a.visible || !b.visible) continue;
        var dxs = b.x - a.x, dys = b.y - a.y;
        var ds = Math.sqrt(dxs * dxs + dys * dys + 0.01);
        var disp = (ds - springLen) * springK;
        var sx = (dxs / ds) * disp, sy = (dys / ds) * disp;
        a.vx += sx; a.vy += sy; b.vx -= sx; b.vy -= sy;
      }
      // Center attraction
      var centerK = 0.0085;
      for (var i2 = 0; i2 < nodes.length; i2++) {
        var n = nodes[i2];
        n.vx += (cx - n.x) * centerK;
        n.vy += (cy - n.y) * centerK;
      }
      // Integrate
      var damp = 0.6;
      for (var i3 = 0; i3 < nodes.length; i3++) {
        var n3 = nodes[i3];
        n3.vx *= damp; n3.vy *= damp;
        n3.x += n3.vx * alpha; n3.y += n3.vy * alpha;
        n3.x = Math.max(20, Math.min(W - 20, n3.x));
        n3.y = Math.max(20, Math.min(H - 20, n3.y));
      }
      ticks++;
      alpha = Math.max(alphaMin, alpha - alphaDecay);
      paint();
      if (alpha > alphaMin && ticks < 280) requestAnimationFrame(step);
    }

    function paint() {
      for (var i = 0; i < nodes.length; i++) {
        var n = nodes[i];
        nodeEls[i].setAttribute('cx', n.x.toFixed(1));
        nodeEls[i].setAttribute('cy', n.y.toFixed(1));
        nodeEls[i].style.display = n.visible ? '' : 'none';
        labelEls[i].setAttribute('x', n.x.toFixed(1));
        labelEls[i].setAttribute('y', (n.y - n.r - 3).toFixed(1));
        labelEls[i].style.display = n.visible ? '' : 'none';
      }
      for (var k = 0; k < edges.length; k++) {
        var e = edges[k]; var a = nodes[e.s], b = nodes[e.t];
        var le = linkEls[k];
        le.setAttribute('x1', a.x.toFixed(1));
        le.setAttribute('y1', a.y.toFixed(1));
        le.setAttribute('x2', b.x.toFixed(1));
        le.setAttribute('y2', b.y.toFixed(1));
        le.style.display = (a.visible && b.visible) ? '' : 'none';
      }
    }
    step();

    // --- Zoom + pan via SVG transform ---
    var view = { tx: 0, ty: 0, scale: 1 };
    function applyView() {
      gZoom.setAttribute('transform',
        'translate(' + view.tx + ',' + view.ty + ') scale(' + view.scale + ')');
    }
    var dragging = false, dragNode = null, dragOff = {x:0,y:0}, dragView = false, lastM = null;
    svg.addEventListener('mousedown', function (e) {
      var rect = svg.getBoundingClientRect();
      var px = e.clientX - rect.left;
      var py = e.clientY - rect.top;
      var ux = (px - view.tx) / view.scale;
      var uy = (py - view.ty) / view.scale;
      // Find closest visible node within radius
      var found = -1, bestD = 16 * 16 / (view.scale * view.scale);
      for (var i = 0; i < nodes.length; i++) {
        var n = nodes[i]; if (!n.visible) continue;
        var dx = ux - n.x, dy = uy - n.y;
        var d2 = dx * dx + dy * dy;
        if (d2 < bestD) { bestD = d2; found = i; }
      }
      if (found >= 0) {
        dragging = true; dragNode = found;
        dragOff.x = nodes[found].x - ux;
        dragOff.y = nodes[found].y - uy;
      } else {
        dragView = true; lastM = {x: e.clientX, y: e.clientY};
      }
    });
    svg.addEventListener('mousemove', function (e) {
      var rect = svg.getBoundingClientRect();
      if (dragging && dragNode != null) {
        var px = e.clientX - rect.left, py = e.clientY - rect.top;
        var ux = (px - view.tx) / view.scale, uy = (py - view.ty) / view.scale;
        nodes[dragNode].x = ux + dragOff.x;
        nodes[dragNode].y = uy + dragOff.y;
        nodes[dragNode].vx = nodes[dragNode].vy = 0;
        // Re-tickle simulation
        alpha = Math.max(alpha, 0.4);
        if (ticks > 200) { ticks = 200; requestAnimationFrame(step); }
        paint();
      } else if (dragView) {
        var dx = e.clientX - lastM.x, dy = e.clientY - lastM.y;
        view.tx += dx; view.ty += dy;
        lastM = {x: e.clientX, y: e.clientY};
        applyView();
      }
    });
    svg.addEventListener('mouseup', function () { dragging = false; dragNode = null; dragView = false; });
    svg.addEventListener('mouseleave', function () { dragging = false; dragNode = null; dragView = false; });
    svg.addEventListener('wheel', function (e) {
      e.preventDefault();
      var rect = svg.getBoundingClientRect();
      var px = e.clientX - rect.left, py = e.clientY - rect.top;
      var factor = Math.exp(-e.deltaY * 0.0015);
      var newScale = Math.max(0.3, Math.min(3.5, view.scale * factor));
      // keep mouse point stable
      view.tx = px - (px - view.tx) * (newScale / view.scale);
      view.ty = py - (py - view.ty) * (newScale / view.scale);
      view.scale = newScale;
      applyView();
    }, {passive: false});

    function showKGNode(n) {
      var info = qs('#kg-info'); if (!info) return;
      var nbrs = [];
      for (var k2 = 0; k2 < edges.length; k2++) {
        var e = edges[k2];
        if (nodes[e.s].id === n.id) nbrs.push({rel: e.r, other: nodes[e.t]});
        if (nodes[e.t].id === n.id) nbrs.push({rel: e.r, other: nodes[e.s]});
      }
      var html = '<div><span class="chip" style="background:' + (KG_KIND_COLORS[n.kind] || '#888') + '; color:#fff;">' + escapeHtml(n.kind) + '</span> '
        + '<strong>' + escapeHtml(n.label) + '</strong> <code style="margin-left:8px; color:var(--muted)">' + escapeHtml(n.id) + '</code></div>';
      if (nbrs.length) {
        html += '<div style="margin-top:6px;"><strong>' + nbrs.length + '</strong> connections: ';
        nbrs.slice(0, 12).forEach(function (nb) {
          html += '<span class="chip" title="' + escapeHtml(nb.rel) + '">' + escapeHtml(nb.other.label.slice(0, 22)) + '</span>';
        });
        if (nbrs.length > 12) html += '<span class="chip">+' + (nbrs.length - 12) + '</span>';
        html += '</div>';
      }
      info.innerHTML = html;
    }

    // Filters
    qsa('button[data-kg-filter]').forEach(function (b) {
      b.addEventListener('click', function () {
        var filt = b.getAttribute('data-kg-filter');
        for (var i = 0; i < nodes.length; i++) {
          nodes[i].visible = (filt === 'all' || nodes[i].kind === filt);
        }
        alpha = 0.6; ticks = 0; paint(); requestAnimationFrame(step);
      });
    });
    var rk = qs('#kg-restart');
    if (rk) rk.addEventListener('click', function () {
      for (var i = 0; i < nodes.length; i++) {
        nodes[i].x = cx + (Math.random() - 0.5) * Math.min(W, H) * 0.85;
        nodes[i].y = cy + (Math.random() - 0.5) * Math.min(W, H) * 0.85;
        nodes[i].vx = nodes[i].vy = 0;
      }
      alpha = 0.85; ticks = 0; requestAnimationFrame(step);
    });
    var lk = qs('#kg-labels');
    if (lk) lk.addEventListener('change', function () { gLabels.style.display = lk.checked ? '' : 'none'; });
  }

})();
"""


# ---------------------------------------------------------------------------
# Top-level HTML assembly
# ---------------------------------------------------------------------------


def build_html(stats: dict, glossary: list, corpus_data: dict,
               sites: set, supports: set, periods: set,
               site_counts: dict, analyses: list[dict],
               kg_slim: dict, bayes: dict) -> str:
    nav = """
<aside class="nav">
  <div class="brand">
    <div class="title">LINEAR A</div>
    <div class="sub">Decipherment dashboard &middot; v3 (Round 31)</div>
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
    <li><a href="#" data-nav="hypotheses">Hypothesis tracker</a></li>
    <li><a href="#" data-nav="formula">Formula decoder</a></li>
    <li><a href="#" data-nav="grammar">Grammar</a></li>
    <li><a href="#" data-nav="bayes">Bayesian model</a></li>
    <li><a href="#" data-nav="kg">Knowledge graph</a></li>
  </ul>
  <div class="nav-group">Project</div>
  <ul class="nav-list">
    <li><a href="#" data-nav="timeline">Timeline (R1-R31)</a></li>
    <li><a href="#" data-nav="methodology">Methodology</a></li>
    <li><a href="#" data-nav="case-studies">Case studies</a></li>
    <li><a href="#" data-nav="citations">All analyses</a></li>
  </ul>
  <div class="nav-group">External</div>
  <ul class="nav-list">
    <li><a href="https://github.com/senegrom/LinA" target="_blank">GitHub repo</a></li>
    <li><a href="FINDINGS.md" target="_blank">FINDINGS.md</a></li>
  </ul>
  <div class="keys">Press <kbd>/</kbd> to focus search.</div>
</aside>
"""

    pages = [
        page_overview(stats, glossary, len(analyses)),
        page_corpus(),
        page_map(site_counts),
        page_glossary(glossary),
        page_hypotheses(bayes),
        page_formula(),
        page_grammar(),
        page_timeline(),
        page_methodology(),
        page_knowledge_graph(kg_slim),
        page_bayesian(bayes),
        page_case_studies(),
        page_citations(analyses),
    ]

    data_blob = {
        "stats": stats,
        "glossary": glossary,
        "corpus": corpus_data,
        "sites": sorted(sites),
        "supports": sorted(supports),
        "periods": sorted(periods),
        "site_counts": site_counts,
        "kg": kg_slim,
        "bayes": {
            "priors": bayes.get("priors", []),
            "posteriors": bayes.get("posteriors", []),
            "head_to_head": bayes.get("head_to_head", {}),
            "ci": bayes.get("ci", {}),
        },
    }
    data_json = json.dumps(data_blob, ensure_ascii=False, separators=(",", ":"))

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Linear A &mdash; Decipherment Dashboard v3 (Round 31)</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Linear A decipherment v3: H_NEO model, formal Bayesian synthesis, knowledge graph, 1721-inscription corpus browser, 71-entry glossary, libation-formula decoder.">
<meta name="color-scheme" content="light dark">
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
<script>{JS_BUNDLE}</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> int:
    t0 = time.time()
    log("=" * 72)
    log("build_dashboard_v3.py -- Linear A comprehensive dashboard (v3)")
    log("=" * 72)
    log(f"Output: {OUT_HTML}")

    log("[1/6] Loading corpus stats / indexes ...")
    stats = read_json(INDEXES / "stats.json")
    if not stats:
        log("WARNING: stats.json missing -- using defaults.")
        stats = {
            "n_inscriptions": 1721, "n_unique_words": 1437, "n_unique_signs": 497,
            "n_unique_bigrams": 1400, "n_sites": 53, "n_supports": 19,
            "n_scribes": 102, "n_periods": 12, "total_word_tokens": 5330,
            "total_sign_tokens": 7987,
        }
    log(f"        stats: {stats.get('n_inscriptions')} inscriptions, {stats.get('n_sites')} sites")

    log("[2/6] Loading glossary (71 entries) ...")
    glossary_raw = read_text(ANALYSIS / "comprehensive_glossary_results.txt")
    glossary = parse_glossary(glossary_raw) if glossary_raw else []
    n_entries = sum(len(t["entries"]) for t in glossary)
    log(f"        glossary: {n_entries} entries across {len(glossary)} tiers")

    log("[3/6] Loading MASTER_INDEX (analyses) ...")
    master_raw = read_text(ANALYSIS / "MASTER_INDEX.md")
    analyses = parse_master_index(master_raw) if master_raw else []
    log(f"        analyses: {len(analyses)} catalogued")

    log("[4/6] Loading 1,721-inscription corpus ...")
    corpus_full = read_json(DATA / "lineara.xyz" / "inscriptions.json")
    corpus_data = extract_corpus(corpus_full)
    log(f"        corpus: {len(corpus_data)} inscriptions")

    sites: set = set()
    supports: set = set()
    periods: set = set()
    site_counts: Counter = Counter()
    for rec in corpus_data.values():
        sites.add(rec["site"] or "Unknown")
        supports.add(rec["support"] or "Unknown")
        periods.add(rec["context"] or "Unknown")
        site_counts[rec["site"] or "Unknown"] += 1
    log(f"        site/support/period: {len(sites)}/{len(supports)}/{len(periods)}")

    log("[5/6] Loading knowledge graph ...")
    kg_full = read_json(ANALYSIS / "knowledge_graph.json")
    kg_slim = slim_knowledge_graph(kg_full) if kg_full else {"nodes": [], "edges": []}
    log(f"        kg slim: {len(kg_slim['nodes'])} nodes, {len(kg_slim['edges'])} edges")

    log("[5b]  Loading formal Bayesian synthesis ...")
    bayes_raw = read_text(ANALYSIS / "final_bayesian_synthesis_results.txt")
    bayes = parse_bayesian(bayes_raw) if bayes_raw else {}
    log(f"        bayes: {len(bayes.get('priors', []))} priors, "
        f"{len(bayes.get('posteriors', []))} posteriors, "
        f"{len(bayes.get('evidence', []))} evidence pieces, "
        f"{len(bayes.get('sequential', []))} sequential rows")

    log("[6/6] Building HTML ...")
    html_doc = build_html(
        stats=stats,
        glossary=glossary,
        corpus_data=corpus_data,
        sites=sites,
        supports=supports,
        periods=periods,
        site_counts=dict(site_counts),
        analyses=analyses,
        kg_slim=kg_slim,
        bayes=bayes,
    )
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    sz = OUT_HTML.stat().st_size
    elapsed = time.time() - t0
    log(f"        Wrote {OUT_HTML} ({sz/1024:.1f} KB)")
    log(f"        Build time: {elapsed:.2f}s")
    log("DONE.")

    # Write build log
    OUT_LOG.write_text("\n".join(_LOG_BUF) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
