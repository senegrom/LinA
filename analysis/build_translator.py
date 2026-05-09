"""
build_translator.py
===================

Generates `translator.html` -- a single-file, fully self-contained interactive
Linear A translation tool that runs entirely in the browser.

Features
--------
1. Input panel for pasting Linear A transliteration (e.g.
   "A-TA-I-*301-WA-JA JA-SA-SA-RA-ME U-NA-KA-NA-SI").
2. Morphological parser that strips known prefixes / suffixes and shows all
   plausible decompositions.
3. Lexical lookup against the embedded ~100-entry tier-rated glossary
   (Tiers 1-5) compiled from comprehensive_glossary_results.txt and
   new_lexical_hypotheses_results.txt.
4. Functional interpretation: detects libation formula slots (alpha-zeta),
   admin entries (Name + Logogram + Number), and dedicatory formulas.
5. Visual display: per-word card showing morphology, meaning, tier colour,
   and corpus attestations.
6. Comparison mode: nearest neighbours by Levenshtein edit-distance against
   every attested word (1437 unique forms).
7. Examples menu: pre-loaded libation formula, HT 13 wine, HT 31 vessels,
   KNZf31 silver pin, plus a few admin tablets.
8. JSON / text export of the analysis.
9. Pure HTML/CSS/JS with NO external dependencies.
10. Mobile-responsive, dark mode by default with a light-mode toggle.
11. Ctrl+Enter (or Cmd+Enter) keyboard shortcut to translate.

Inputs
------
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  E:/OneDrive/Coding/LinA/analysis/indexes/word_index.json
  E:/OneDrive/Coding/LinA/analysis/comprehensive_glossary_results.txt
  E:/OneDrive/Coding/LinA/analysis/new_lexical_hypotheses_results.txt

Outputs
-------
  E:/OneDrive/Coding/LinA/translator.html
  E:/OneDrive/Coding/LinA/analysis/build_translator_results.txt

Activate venv first:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/build_translator.py
"""

from __future__ import annotations

import html
import json
import re
import sys
import time
from pathlib import Path
from collections import Counter

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(r"E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
DATA = ROOT / "data"
INDEXES = ANALYSIS / "indexes"

INSCRIPTIONS_PATH = DATA / "lineara.xyz" / "inscriptions.json"
WORD_INDEX_PATH = INDEXES / "word_index.json"
COMP_GLOSS_PATH = ANALYSIS / "comprehensive_glossary_results.txt"
NEW_HYP_PATH = ANALYSIS / "new_lexical_hypotheses_results.txt"

OUT_HTML = ROOT / "translator.html"
OUT_LOG = ANALYSIS / "build_translator_results.txt"


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
_LOG: list[str] = []


def log(msg: str) -> None:
    safe = msg.encode("ascii", "replace").decode("ascii")
    _LOG.append(safe)
    sys.stdout.write(safe + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# IO
# ---------------------------------------------------------------------------
def read_json(path: Path):
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        log(f"WARN: missing {path}")
        return {}
    except Exception as e:
        log(f"WARN: failed to read {path}: {e}")
        return {}


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        log(f"WARN: missing {path}")
        return ""


# ---------------------------------------------------------------------------
# Glossary parser
# ---------------------------------------------------------------------------
def parse_comprehensive_glossary(raw: str) -> list[dict]:
    """Parse Tier 1-5 glossary from comprehensive_glossary_results.txt."""
    out: list[dict] = []
    current_tier: str | None = None
    in_summary = False
    for line in raw.splitlines():
        if "GLOSSARY SUMMARY" in line:
            in_summary = True
            current_tier = None
            continue
        if in_summary:
            continue
        m = re.match(r"^TIER:\s*(\w+)\s*\((\d+)\s*entries\)", line)
        if m:
            current_tier = m.group(1).title()
            continue
        if current_tier is None:
            continue
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(("=", "-")):
            continue
        if stripped.startswith("Form ") and ("Meaning" in stripped or "Evidence" in stripped):
            continue
        if len(line) < 22:
            continue
        form = line[:21].rstrip()
        rest = line[21:]
        if not form or form.startswith(" "):
            continue
        if len(rest) >= 46:
            meaning = rest[:46].rstrip()
            evidence = rest[46:].rstrip()
        else:
            meaning = rest.rstrip()
            evidence = ""
        out.append(
            {
                "form": form,
                "meaning": meaning,
                "evidence": evidence,
                "tier": current_tier,
                "source": "comprehensive_glossary",
            }
        )
    return out


def parse_new_hypotheses(raw: str) -> list[dict]:
    """Pull hypothesis tier rows from new_lexical_hypotheses_results.txt.

    The 'consolidated tier-3 canonical' table block at the bottom is
    structured: Form, Gloss, Evidence -- separated by 2+ spaces.
    """
    out: list[dict] = []
    in_block = False
    current_tier: str | None = None
    in_database = False
    for line in raw.splitlines():
        if "CONSOLIDATED VOCABULARY DATABASE" in line:
            in_database = True
            continue
        if not in_database:
            continue
        if "DATABASE SUMMARY" in line or "METHODOLOGICAL APPENDIX" in line:
            break
        m = re.match(r"^TIER\s*:\s*(\w+)\s*\((\d+)\s*entries\)", line)
        if m:
            current_tier = m.group(1).title()
            in_block = True
            continue
        if not in_block or current_tier is None:
            continue
        if line.startswith(("-", "=")) or line.startswith("Form "):
            continue
        stripped = line.rstrip()
        if not stripped:
            continue
        # column structure: form col 1..23, gloss col 24..70, evidence col 71+
        if len(stripped) < 24:
            continue
        form = stripped[:22].rstrip()
        rest = stripped[22:]
        if len(rest) >= 47:
            gloss = rest[:47].rstrip()
            evidence = rest[47:].rstrip()
        else:
            gloss = rest.rstrip()
            evidence = ""
        if not form or form.startswith(" "):
            continue
        out.append(
            {
                "form": form,
                "meaning": gloss,
                "evidence": evidence,
                "tier": current_tier,
                "source": "new_hypotheses",
            }
        )
    return out


def merge_glossary(a: list[dict], b: list[dict]) -> list[dict]:
    """Merge with preference for higher-tier and longer evidence on duplicate forms."""
    rank = {
        "Confirmed": 5,
        "Strong": 4,
        "High": 4,
        "Moderate": 3,
        "Weak": 2,
        "Speculative": 1,
        "Functional": 2,
        "Rejected": 0,
    }
    seen: dict[str, dict] = {}
    for entry in a + b:
        f = entry["form"]
        if not f:
            continue
        key = f
        prev = seen.get(key)
        if prev is None:
            seen[key] = dict(entry)
            continue
        # prefer the higher tier; on tie keep the longer evidence string
        if rank.get(entry["tier"], 0) > rank.get(prev["tier"], 0):
            seen[key] = dict(entry)
        elif rank.get(entry["tier"], 0) == rank.get(prev["tier"], 0):
            if len(entry.get("evidence") or "") > len(prev.get("evidence") or ""):
                prev["evidence"] = entry["evidence"]
            if len(entry.get("meaning") or "") > len(prev.get("meaning") or ""):
                prev["meaning"] = entry["meaning"]
    return list(seen.values())


# ---------------------------------------------------------------------------
# Fallback / curated entries (for items the parser may miss)
# ---------------------------------------------------------------------------
EXTRA_ENTRIES: list[dict] = [
    # Libation formula building blocks
    {"form": "A-TA-I-*301-WA-JA", "meaning": "libation formula slot alpha (invocation)", "evidence": "16+ stone-vessel ritual texts (IOZa, PKZa, KOZa, SYZa)", "tier": "Confirmed", "source": "manual"},
    {"form": "JA-DI-KI-TU", "meaning": "vocative of Mt Dikte (slot beta)", "evidence": "Iouktas / Palaikastro libation vessels", "tier": "Strong", "source": "manual"},
    {"form": "JA-DI-KI-TE-TE", "meaning": "extended Mt Dikte vocative", "evidence": "Palaikastro PKZa15", "tier": "Strong", "source": "manual"},
    {"form": "I-PI-NA-MA", "meaning": "favour / blessing (libation slot delta)", "evidence": "Iouktas + libation paradigm", "tier": "Moderate", "source": "manual"},
    {"form": "SI-RU-TE", "meaning": "ritual title (libation slot epsilon)", "evidence": "IOZa2, IOZa9", "tier": "Moderate", "source": "manual"},
    {"form": "TA-NA-RA-TE-U-TI-NU", "meaning": "compound personal name (libation slot zeta)", "evidence": "IOZa2", "tier": "Functional", "source": "manual"},
    # admin headers
    {"form": "VIN", "meaning": "wine logogram", "evidence": "Linear B parallel; HT 9, HT 13, HT 19, HT 22 etc.", "tier": "Confirmed", "source": "manual"},
    {"form": "OLE", "meaning": "olive oil logogram", "evidence": "Linear B parallel; ubiquitous on HT", "tier": "Confirmed", "source": "manual"},
    {"form": "GRA", "meaning": "grain logogram", "evidence": "Linear B parallel; HT staple-grain accounts", "tier": "Confirmed", "source": "manual"},
    {"form": "VIR", "meaning": "man / personnel logogram", "evidence": "Linear B parallel", "tier": "Confirmed", "source": "manual"},
    {"form": "CAP", "meaning": "goat logogram", "evidence": "Linear B parallel", "tier": "Confirmed", "source": "manual"},
    {"form": "OLIV", "meaning": "olive (fruit) logogram", "evidence": "Linear B parallel", "tier": "Confirmed", "source": "manual"},
    {"form": "NI", "meaning": "fig logogram (NI = sukon)", "evidence": "Linear B parallel; HT fig accounts", "tier": "Confirmed", "source": "manual"},
    {"form": "AROM", "meaning": "aromatic / perfume logogram", "evidence": "Linear B aroma-tic series", "tier": "Confirmed", "source": "manual"},
    {"form": "TELA", "meaning": "cloth / textile logogram", "evidence": "Linear B parallel", "tier": "Confirmed", "source": "manual"},
    {"form": "CYP", "meaning": "cyperus / aromatic root logogram", "evidence": "GORILA volumetric study", "tier": "Strong", "source": "manual"},
    # admin connectives
    {"form": "TA", "meaning": "demonstrative / topic marker", "evidence": "Same paradigm as A-TA, TA-NA", "tier": "High", "source": "manual"},
    {"form": "DI", "meaning": "high-frequency particle / sign in admin lists", "evidence": "70+ admin attestations", "tier": "Functional", "source": "manual"},
    {"form": "RU", "meaning": "personal-name fragment / connector", "evidence": "frequent on HT lists", "tier": "Functional", "source": "manual"},
    {"form": "DA-TA-RA", "meaning": "personnel header (HT 117a)", "evidence": "HT 117a personnel column", "tier": "Functional", "source": "manual"},
    {"form": "SI-MA", "meaning": "frequent admin token", "evidence": "HT cross-tablet", "tier": "Functional", "source": "manual"},
    {"form": "DA-WE", "meaning": "place-name suffix", "evidence": "DA-WE-DA, DA-WE-RU", "tier": "Functional", "source": "manual"},
    {"form": "QE-RA2-U", "meaning": "owed (HT 1 entry)", "evidence": "HT 1 paired with KI-RO", "tier": "Functional", "source": "manual"},
    {"form": "PA-SE", "meaning": "frequent admin token", "evidence": "HT", "tier": "Functional", "source": "manual"},
    # vessel terms (HT 31)
    {"form": "*415-VS", "meaning": "vessel determinative", "evidence": "HT 31 inventory", "tier": "Strong", "source": "manual"},
    {"form": "*416-VS", "meaning": "vessel determinative variant", "evidence": "HT 31", "tier": "Strong", "source": "manual"},
    {"form": "QA-PA3", "meaning": "container (kappa-/qappu-)", "evidence": "HT 31 vessel inventory; Semitic qp", "tier": "Speculative", "source": "manual"},
]


# ---------------------------------------------------------------------------
# Inscription processing
# ---------------------------------------------------------------------------
def normalise_word(w: str) -> str:
    """Make a copy with no subscript digits / unicode quirks for matching."""
    if not w:
        return ""
    sub_map = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
    return w.translate(sub_map).strip().upper()


def is_word_token(s: str) -> bool:
    if not s:
        return False
    s = s.strip()
    if s in ("\n", "\\n"):
        return False
    if s in ("𒍁", "\U00010841"):  # word divider
        return False
    if s.startswith("\U00010000") or len(s) < 1:
        # any direct sign char (not transliteration)
        return False
    # likely a transliteration if it has uppercase Latin or *
    if re.search(r"[A-Z\*]", s):
        return True
    return False


def collect_inscriptions(raw: dict) -> list[dict]:
    """Return a list of light inscription objects with transliterated words."""
    out: list[dict] = []
    for ins_id, rec in raw.items():
        words = rec.get("transliteratedWords") or []
        cleaned_words: list[str] = []
        for w in words:
            if not isinstance(w, str):
                continue
            if w.strip() in ("", "\n"):
                continue
            cleaned_words.append(w.strip())
        out.append(
            {
                "id": ins_id,
                "site": rec.get("site", ""),
                "support": rec.get("support", ""),
                "context": rec.get("context", ""),
                "scribe": rec.get("scribe", ""),
                "words": cleaned_words,
            }
        )
    return out


def build_word_table(inscriptions: list[dict]) -> dict[str, dict]:
    """Map each transliterated word to {count, sites, inscriptions}."""
    table: dict[str, dict] = {}
    for ins in inscriptions:
        seen_local: set[str] = set()
        for w in ins["words"]:
            if not is_word_token(w):
                continue
            entry = table.setdefault(w, {"count": 0, "sites": Counter(), "inscriptions": []})
            entry["count"] += 1
            entry["sites"][ins["site"]] += 1
            if w not in seen_local:
                entry["inscriptions"].append(ins["id"])
                seen_local.add(w)
    # finalise -- truncate inscriptions list to top 12
    out: dict[str, dict] = {}
    for w, e in table.items():
        out[w] = {
            "count": e["count"],
            "sites": dict(e["sites"].most_common(8)),
            "inscriptions": e["inscriptions"][:12],
            "n_inscriptions": len(e["inscriptions"]),
        }
    return out


# ---------------------------------------------------------------------------
# Curated examples
# ---------------------------------------------------------------------------
EXAMPLES = [
    {
        "name": "Libation formula (Iouktas IOZa2)",
        "text": "A-TA-I-*301-WA-JA JA-DI-KI-TU JA-SA-SA-RA-ME U-NA-KA-NA-SI I-PI-NA-MA SI-RU-TE TA-NA-RA-TE-U-TI-NU",
        "note": "Canonical libation paradigm: invocation + Mt Dikte + the Lady + verb + favour + slot epsilon + slot zeta",
    },
    {
        "name": "HT 13 wine tablet",
        "text": "KA-U-DE-TA VIN TE RE-ZA TE-TU TE-KI KU-ZU-NI DA-SI-*118 I-DU-NE-SI KU-RO",
        "note": "Wine accounting: header KA-U-DE-TA, then commodity logogram VIN, then five entries, closing with KU-RO 'total'.",
    },
    {
        "name": "HT 31 vessel inventory",
        "text": "*415-VS-KA-RO-PA3 *815-PA-TA-QE *815-QA-PA3 *815-SU-PA3-RA",
        "note": "Vessel inventory with VS determinative + *815 weight unit. Semitic / Pre-Greek vessel-name candidates.",
    },
    {
        "name": "HT 1 ration list",
        "text": "QE-RA2-U KI-RO ZU-SU DI-DI-ZA-KE KU-PA3-NU A-RA-NA-RE",
        "note": "HT 1 personnel/ration list: QE-RA2-U owed-by + KI-RO 'balance' + four supplier names with totals.",
    },
    {
        "name": "KNZf31 silver pin",
        "text": "A-TA-I-*301-WA-JA DA-DU-MI-NE",
        "note": "Knossos silver pin: libation invocation + the dedicatory verb DA-DU-MI-NE ('dedicated her votive').",
    },
    {
        "name": "ARZf1 bronze axe (Mother Ida)",
        "text": "I-DA-MA-TE",
        "note": "The Arkalochori bronze axes ARZf1, ARZf2 read I-DA-MA-TE 'Mother Ida' = proto-Demeter dedication.",
    },
    {
        "name": "HT 117 grand total",
        "text": "MA-RU KI-DA-RO PO-TO-KU-RO KU-RO",
        "note": "Personnel + grand-total formula: MA-RU 'priest', KI-DA-RO PN, PO-TO-KU-RO 'grand total', KU-RO 'sub-total'.",
    },
]


# ---------------------------------------------------------------------------
# Morphology rules embedded in the front end
# ---------------------------------------------------------------------------
PREFIXES = [
    "A-TA-", "JA-DI-KI-TE-", "JA-DI-KI-", "JA-SA-SA-", "JA-SA-", "JA-",
    "U-NA-", "U-", "A-DI-", "A-SA-", "A-MI-", "A-KA-", "A-",
    "I-DA-", "I-PI-", "I-DU-", "I-NA-", "I-", "TA-NA-", "TE-", "DI-",
    "PA-I-", "PA-", "KI-DA-", "KI-RE-", "KI-", "MA-RU-", "MA-DI-", "MA-",
    "DA-DU-", "DA-MA-", "DA-RI-", "DA-RE-", "DA-", "MU-RU-", "MU-",
    "KU-PA3-", "KU-NI-", "KU-DO-", "KU-RU-", "KU-",
    "SU-KI-RI-", "SU-PA3-", "SU-", "SI-KI-", "SI-RU-", "SI-",
    "*415-VS-", "*416-VS-", "*815-",
]

SUFFIXES = [
    "-MA-TE", "-TE-TE", "-NA-SI", "-NA-MA",
    "-MI-NE", "-RI-TA", "-MA-TA", "-RA-TE",
    "-WI-TE", "-RA-ME", "-U-TI-NU",
    "-SI", "-TI", "-NA", "-TE", "-RE", "-ME", "-MA",
    "-JA", "-KE", "-RA", "-RU", "-NI", "-NE",
    "-WA-JA",
]


# ---------------------------------------------------------------------------
# HTML / JS template
# ---------------------------------------------------------------------------
HTML_TEMPLATE = """<!doctype html>
<html lang=\"en\">
<head>
<meta charset=\"utf-8\">
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>Linear A Translator</title>
<style>
:root {
  --bg: #0c1118;
  --bg-2: #141a23;
  --bg-3: #1c2330;
  --fg: #e7ecf3;
  --fg-dim: #93a1b3;
  --fg-mute: #5d6c80;
  --accent: #65a9ff;
  --accent-2: #8a78ff;
  --border: #28303d;
  --tier-confirmed: #39d97a;
  --tier-strong:    #39d97a;
  --tier-high:      #8fc26b;
  --tier-moderate:  #ffb74d;
  --tier-functional:#7cb6e0;
  --tier-weak:      #ffaa66;
  --tier-speculative:#ff7a8c;
  --tier-rejected:  #5d6c80;
  --tier-unknown:   #5d6c80;
  --warn: #ffaa55;
}
html.light {
  --bg: #f7f9fc;
  --bg-2: #ffffff;
  --bg-3: #eef2f7;
  --fg: #1a2230;
  --fg-dim: #4a5a70;
  --fg-mute: #8a98ad;
  --accent: #2a6fdb;
  --accent-2: #6952d6;
  --border: #d6dde6;
  --tier-confirmed: #1f8f4a;
  --tier-strong:    #1f8f4a;
  --tier-high:      #4d8a3a;
  --tier-moderate:  #c97f10;
  --tier-functional:#3878a8;
  --tier-weak:      #c97a40;
  --tier-speculative:#c2435c;
  --tier-rejected:  #6a7689;
  --tier-unknown:   #6a7689;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  background: var(--bg);
  color: var(--fg);
  line-height: 1.45;
}
header {
  background: linear-gradient(135deg, var(--bg-2), var(--bg-3));
  border-bottom: 1px solid var(--border);
  padding: 16px 24px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 18px;
}
header h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 0.02em;
}
header .sub {
  color: var(--fg-dim);
  font-size: 13px;
}
header .spacer { flex: 1 1 auto; }
header .actions { display: flex; gap: 8px; align-items: center; }

main {
  max-width: 1500px;
  margin: 0 auto;
  padding: 18px 22px 80px 22px;
  display: grid;
  grid-template-columns: minmax(320px, 1fr) minmax(0, 2.2fr);
  gap: 22px;
}
@media (max-width: 1000px) {
  main { grid-template-columns: 1fr; }
}

.panel {
  background: var(--bg-2);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
}
.panel h2 {
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--fg-dim);
  margin: 0 0 12px 0;
}
textarea#input {
  width: 100%;
  min-height: 140px;
  padding: 12px;
  border-radius: 8px;
  background: var(--bg-3);
  color: var(--fg);
  font-family: "JetBrains Mono", Consolas, "Courier New", monospace;
  font-size: 14px;
  border: 1px solid var(--border);
  resize: vertical;
}
.btn {
  background: var(--accent);
  color: #ffffff;
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: filter 0.15s;
}
.btn:hover { filter: brightness(1.1); }
.btn-secondary {
  background: transparent;
  color: var(--fg);
  border: 1px solid var(--border);
}
.btn-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
  align-items: center;
}
select#example {
  background: var(--bg-3);
  color: var(--fg);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 7px 10px;
  font-size: 13px;
}

.kbd {
  display: inline-block;
  padding: 1px 6px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--bg-3);
  color: var(--fg-dim);
  font-family: monospace;
  font-size: 12px;
}

.summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 10px;
  margin: 0 0 14px 0;
}
.summary .stat {
  background: var(--bg-3);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 12px;
}
.summary .stat .v {
  font-size: 22px;
  font-weight: 700;
}
.summary .stat .l {
  font-size: 11px;
  text-transform: uppercase;
  color: var(--fg-dim);
  letter-spacing: 0.06em;
}

.functional-banner {
  margin: 0 0 14px 0;
  padding: 12px 14px;
  border-radius: 8px;
  background: linear-gradient(135deg, rgba(101, 169, 255, 0.12), rgba(138, 120, 255, 0.12));
  border: 1px solid var(--border);
}
.functional-banner h3 {
  margin: 0 0 6px 0;
  font-size: 14px;
  color: var(--accent);
}
.functional-banner .gloss {
  font-size: 13px;
  color: var(--fg-dim);
}

.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 12px;
}
.card {
  background: var(--bg-3);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  position: relative;
}
.card .head {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.card .form {
  font-family: "JetBrains Mono", Consolas, monospace;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.02em;
}
.tier-pill {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  padding: 2px 7px;
  border-radius: 999px;
  border: 1px solid;
  background: transparent;
}
.tier-confirmed   { color: var(--tier-confirmed);   border-color: var(--tier-confirmed); }
.tier-strong      { color: var(--tier-strong);      border-color: var(--tier-strong); }
.tier-high        { color: var(--tier-high);        border-color: var(--tier-high); }
.tier-moderate    { color: var(--tier-moderate);    border-color: var(--tier-moderate); }
.tier-functional  { color: var(--tier-functional);  border-color: var(--tier-functional); }
.tier-weak        { color: var(--tier-weak);        border-color: var(--tier-weak); }
.tier-speculative { color: var(--tier-speculative); border-color: var(--tier-speculative); }
.tier-rejected    { color: var(--tier-rejected);    border-color: var(--tier-rejected); }
.tier-unknown     { color: var(--tier-unknown);     border-color: var(--tier-unknown); }

.card .pos {
  margin-left: auto;
  color: var(--fg-mute);
  font-size: 11px;
}
.card .meaning {
  font-size: 13px;
}
.card .meaning.unknown {
  color: var(--fg-mute);
  font-style: italic;
}
.card .evidence {
  font-size: 11.5px;
  color: var(--fg-dim);
}

.card .section {
  border-top: 1px dashed var(--border);
  padding-top: 6px;
  font-size: 12px;
}
.card .section .lbl {
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--fg-mute);
  margin-bottom: 3px;
}
.morph-row {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
  font-family: "JetBrains Mono", Consolas, monospace;
  font-size: 12px;
}
.morph-tag {
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid var(--border);
  background: var(--bg-2);
}
.morph-tag.prefix { color: #ffb74d; border-color: #ffb74d44; }
.morph-tag.stem   { color: var(--accent); border-color: var(--accent); font-weight: 700; }
.morph-tag.suffix { color: #c389ff; border-color: #c389ff44; }
.morph-tag.numeral { color: var(--tier-confirmed); border-color: var(--tier-confirmed); }
.morph-tag.logogram { color: var(--tier-moderate); border-color: var(--tier-moderate); }

.attest-list {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}
.attest {
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--bg-2);
  border: 1px solid var(--border);
  color: var(--fg-dim);
  font-family: monospace;
}

.neighbours {
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: 12px;
}
.neighbours .nb {
  display: flex;
  justify-content: space-between;
  font-family: monospace;
  color: var(--fg-dim);
}
.neighbours .nb strong { color: var(--fg); }

footer {
  text-align: center;
  color: var(--fg-mute);
  font-size: 11px;
  padding: 24px;
}
.gloss-look {
  margin-top: 10px;
}
.gloss-look input[type=text] {
  width: 100%;
  padding: 7px 10px;
  border-radius: 6px;
  background: var(--bg-3);
  color: var(--fg);
  border: 1px solid var(--border);
  font-family: monospace;
  font-size: 13px;
}
.gloss-look .results {
  margin-top: 8px;
  max-height: 320px;
  overflow-y: auto;
  border: 1px solid var(--border);
  border-radius: 6px;
}
.gloss-look .row {
  display: grid;
  grid-template-columns: 130px 1fr auto;
  gap: 8px;
  padding: 6px 10px;
  border-bottom: 1px solid var(--border);
  font-size: 12px;
}
.gloss-look .row:last-child { border-bottom: 0; }
.gloss-look .row .f {
  font-family: monospace;
  font-weight: 700;
  color: var(--fg);
}
.gloss-look .row .m { color: var(--fg-dim); }

.intro {
  font-size: 12px;
  color: var(--fg-dim);
  margin-top: 0;
  margin-bottom: 12px;
}

.empty {
  color: var(--fg-mute);
  font-style: italic;
  font-size: 13px;
}

.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}
.legend .tier-pill { cursor: help; }
</style>
</head>
<body>
<header>
  <div>
    <h1>Linear A Translator</h1>
    <div class=\"sub\">Interactive morphological + lexical analyser
    &mdash; corpus of __NUM_INSC__ inscriptions, __NUM_WORDS__ unique words, __NUM_GLOSS__ tier-rated glossary entries</div>
  </div>
  <div class=\"spacer\"></div>
  <div class=\"actions\">
    <button class=\"btn btn-secondary\" id=\"toggle-theme\">Light mode</button>
  </div>
</header>

<main>
  <section class=\"panel\">
    <h2>Input</h2>
    <p class=\"intro\">Paste a Linear A transliteration. Words separated by spaces or new lines. Use <span class=\"kbd\">-</span> to join syllables and <span class=\"kbd\">*NNN</span> for numbered signs.</p>
    <textarea id=\"input\" spellcheck=\"false\" placeholder=\"A-TA-I-*301-WA-JA JA-SA-SA-RA-ME U-NA-KA-NA-SI\"></textarea>
    <div class=\"btn-row\">
      <button class=\"btn\" id=\"translate\">Translate <span class=\"kbd\">Ctrl+Enter</span></button>
      <button class=\"btn btn-secondary\" id=\"clear\">Clear</button>
      <select id=\"example\">
        <option value=\"\">Examples...</option>
      </select>
      <button class=\"btn btn-secondary\" id=\"export-json\">Export JSON</button>
      <button class=\"btn btn-secondary\" id=\"export-text\">Export text</button>
    </div>

    <div class=\"gloss-look\">
      <h2 style=\"margin-top:18px\">Glossary lookup</h2>
      <input id=\"gloss-search\" type=\"text\" placeholder=\"Search form or meaning ...\">
      <div class=\"results\" id=\"gloss-results\"></div>
    </div>

    <h2 style=\"margin-top:18px\">Tier legend</h2>
    <div class=\"legend\">
      <span class=\"tier-pill tier-confirmed\" title=\"Direct arithmetic / comparative proof\">Confirmed</span>
      <span class=\"tier-pill tier-strong\" title=\"Strong cross-script identity\">Strong</span>
      <span class=\"tier-pill tier-high\" title=\"Strong morphological / cognate evidence\">High</span>
      <span class=\"tier-pill tier-moderate\" title=\"Plausible cognate + supporting context\">Moderate</span>
      <span class=\"tier-pill tier-weak\" title=\"Single line of evidence\">Weak</span>
      <span class=\"tier-pill tier-functional\" title=\"Structural role known but meaning opaque\">Functional</span>
      <span class=\"tier-pill tier-speculative\" title=\"Substring-only or unsupported\">Speculative</span>
      <span class=\"tier-pill tier-unknown\" title=\"Not in glossary\">Unknown</span>
    </div>
  </section>

  <section>
    <div class=\"panel\" id=\"output-panel\">
      <h2>Analysis</h2>
      <div class=\"summary\" id=\"summary\"></div>
      <div id=\"functional-banner\"></div>
      <div class=\"cards\" id=\"cards\"></div>
    </div>
  </section>
</main>

<footer>
  Linear A Translator &mdash; built __TIMESTAMP__ &mdash; corpus from lineara.xyz, glossary from comprehensive_glossary + new_lexical_hypotheses.
</footer>

<script>
const DATA = __DATA_JSON__;
const PREFIXES = __PREFIXES__;
const SUFFIXES = __SUFFIXES__;
const EXAMPLES = __EXAMPLES__;

// ---------------- glossary index ------------
const GLOSS_BY_FORM = {};
for (const e of DATA.glossary) {
  const f = e.form.toUpperCase();
  if (!GLOSS_BY_FORM[f] || tierRank(e.tier) > tierRank(GLOSS_BY_FORM[f].tier)) {
    GLOSS_BY_FORM[f] = e;
  }
}

const ALL_WORDS = Object.keys(DATA.word_table);
const ALL_WORDS_NORM = ALL_WORDS.map(w => normalise(w));

function tierRank(t) {
  const r = { Confirmed: 5, Strong: 4, High: 4, Moderate: 3, Functional: 2.5, Weak: 2, Speculative: 1, Rejected: 0 };
  return r[t] ?? 0;
}

function tierClass(tier) {
  if (!tier) return "tier-unknown";
  return "tier-" + tier.toLowerCase();
}

function normalise(w) {
  if (!w) return "";
  const sub = { "₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9" };
  let out = "";
  for (const ch of w) out += sub[ch] || ch;
  return out.trim().toUpperCase();
}

function isNumeral(w) {
  return /^[0-9¼-¾⅐-⅞¹⁰-⁹₀-₉]+$/.test(w) || /^\d+([\.,/]\d+)?$/.test(w);
}

function isLogogram(w) {
  return ["VIN","OLE","GRA","VIR","CAP","NI","AROM","TELA","CYP","OLIV","BOS"].includes(w.toUpperCase());
}

// ---------------- tokenisation -------------
function tokenise(text) {
  const lines = text.split(/\r?\n/);
  const tokens = [];
  for (const line of lines) {
    const parts = line.split(/[\s  \t,;]+/);
    for (let p of parts) {
      p = p.replace(/^[·•]+/, "").replace(/[·•]+$/, "");
      if (!p) continue;
      // strip word-divider glyphs
      p = p.replace(/[\\u{10841}\\u{10842}]/gu, "");
      if (!p) continue;
      tokens.push(p);
    }
  }
  return tokens;
}

// ---------------- morphology --------------
function decompose(form) {
  const F = normalise(form);
  const decompositions = [];
  const sortedPref = [...PREFIXES].sort((a,b) => b.length - a.length);
  const sortedSuf  = [...SUFFIXES].sort((a,b) => b.length - a.length);

  // bare stem
  if (F) decompositions.push({prefix:"", stem:F, suffix:""});

  for (const p of sortedPref) {
    if (F.startsWith(p) && F.length > p.length) {
      const remA = F.slice(p.length);
      decompositions.push({prefix: p.slice(0,-1), stem: remA, suffix: ""});
      for (const s of sortedSuf) {
        const sNoDash = s.startsWith("-") ? s.slice(1) : s;
        if (remA.endsWith(sNoDash) && remA.length > sNoDash.length + 1) {
          decompositions.push({prefix: p.slice(0,-1), stem: remA.slice(0, -sNoDash.length).replace(/-$/, ""), suffix: sNoDash});
        }
        // suffix beginning with - representing -X
        if (remA.endsWith("-" + sNoDash) && remA.length > sNoDash.length + 2) {
          decompositions.push({prefix: p.slice(0,-1), stem: remA.slice(0, -(sNoDash.length+1)), suffix: sNoDash});
        }
      }
    }
  }
  for (const s of sortedSuf) {
    const sNoDash = s.startsWith("-") ? s.slice(1) : s;
    if (F.endsWith("-" + sNoDash) && F.length > sNoDash.length + 2) {
      decompositions.push({prefix: "", stem: F.slice(0, -(sNoDash.length+1)), suffix: sNoDash});
    }
  }
  // de-dup
  const seen = new Set();
  const out = [];
  for (const d of decompositions) {
    const k = (d.prefix||"") + "|" + d.stem + "|" + (d.suffix||"");
    if (seen.has(k)) continue;
    seen.add(k);
    out.push(d);
  }
  return out;
}

// pick the decomposition whose STEM matches the glossary first
function pickPrimary(form, decomps) {
  let best = null;
  let bestRank = -1;
  for (const d of decomps) {
    const stemEntry = GLOSS_BY_FORM[d.stem];
    if (stemEntry) {
      const r = tierRank(stemEntry.tier) + (d.prefix ? 0.5 : 0) + (d.suffix ? 0.5 : 0);
      if (r > bestRank) { bestRank = r; best = d; }
    }
  }
  if (best) return best;
  // fallback: full form is in glossary
  if (GLOSS_BY_FORM[normalise(form)]) {
    return {prefix:"", stem: normalise(form), suffix:""};
  }
  return decomps[0] || {prefix:"", stem:normalise(form), suffix:""};
}

// ---------------- edit distance --------
function editDistance(a, b) {
  if (a === b) return 0;
  if (!a.length) return b.length;
  if (!b.length) return a.length;
  const dp = new Array(b.length + 1);
  for (let j = 0; j <= b.length; j++) dp[j] = j;
  for (let i = 1; i <= a.length; i++) {
    let prev = dp[0];
    dp[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const tmp = dp[j];
      dp[j] = (a[i-1] === b[j-1]) ? prev : 1 + Math.min(prev, dp[j], dp[j-1]);
      prev = tmp;
    }
  }
  return dp[b.length];
}

function nearestWords(form, k) {
  const F = normalise(form);
  if (!F) return [];
  const out = [];
  for (let i = 0; i < ALL_WORDS_NORM.length; i++) {
    const w = ALL_WORDS_NORM[i];
    if (w === F) continue;
    if (Math.abs(w.length - F.length) > 4) continue;
    const d = editDistance(F, w);
    if (d <= 3) out.push({word: ALL_WORDS[i], dist: d});
  }
  out.sort((a,b) => a.dist - b.dist || a.word.localeCompare(b.word));
  return out.slice(0, k);
}

// ---------------- functional interpretation -----
function interpretFunction(words) {
  const upper = words.map(w => normalise(w));
  // libation formula?
  const SLOTS = [
    {name: "alpha", form: "A-TA-I-*301-WA-JA", gloss: "invocation"},
    {name: "beta",  forms: ["JA-DI-KI-TU","JA-DI-KI-TE-TE","JA-DI-KI-TE","A-DI-KI-TE","A-DI-KI-TE-TE"], gloss: "Mt Dikte vocative"},
    {name: "gamma", forms: ["JA-SA-SA-RA-ME","A-SA-SA-RA","JA-SA-SA-RA","JA-SA-SA-RA-MA-NA"], gloss: "the Lady (theonym)"},
    {name: "delta", forms: ["U-NA-KA-NA-SI","U-NA-KA-NA","U-NA-RU-KA-NA-SI","JA-SA-U-NA-KA-NA-SI"], gloss: "verb 'dedicate-for'"},
    {name: "epsilon", forms: ["I-PI-NA-MA","SI-RU-TE"], gloss: "favour / blessing"},
    {name: "zeta", forms: ["TA-NA-RA-TE-U-TI-NU","TA-NA"], gloss: "personal name slot"},
  ];
  let libation_hits = 0;
  const matched_slots = [];
  for (const slot of SLOTS) {
    const set = slot.forms || [slot.form];
    for (const f of set) {
      if (upper.includes(f) || upper.some(u => u.startsWith(f))) {
        libation_hits++;
        matched_slots.push({slot: slot.name, form: f, gloss: slot.gloss});
        break;
      }
    }
  }
  if (libation_hits >= 2) {
    return {
      kind: "libation",
      title: "Libation formula detected",
      gloss: "Stone-vessel ritual paradigm. " + libation_hits + " of 6 canonical slots present (" +
        matched_slots.map(s => s.slot + "=" + s.form).join(", ") + ").",
      slots: matched_slots
    };
  }
  // admin entry: presence of logogram + numeral
  let n_log = 0, n_num = 0, n_total = 0;
  for (const w of upper) {
    if (isLogogram(w)) n_log++;
    if (isNumeral(w)) n_num++;
    if (w === "KU-RO" || w === "PO-TO-KU-RO" || w === "KI-RO") n_total++;
  }
  if ((n_log >= 1 && n_num >= 1) || n_total >= 1) {
    let label = "Administrative entry detected";
    let gloss = "Pattern: header / personal name + commodity logogram + numeral.";
    if (n_total >= 1) gloss += " Closes with KU-RO 'total', KI-RO 'deficit', or PO-TO-KU-RO 'grand total'.";
    return { kind: "admin", title: label, gloss: gloss, slots: [] };
  }
  // dedicatory? presence of TA-prefixed name + verb-like form
  if (upper.some(w => w.startsWith("TA-")) && upper.some(w => /MA-TE$|MI-NE$|MI-NA$/.test(w))) {
    return {
      kind: "dedication",
      title: "Dedicatory formula likely",
      gloss: "Pattern: TA-prefixed phrase + dedicatory verb stem (-MA-TE / -MI-NE).",
      slots: []
    };
  }
  return null;
}

// ---------------- rendering -----------
function escapeHtml(s) {
  return (s||"").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\\\"":"&quot;"}[c] || c));
}

function renderCard(token, idx, total) {
  const F = normalise(token);
  const tag = isNumeral(token) ? "numeral"
            : isLogogram(token) ? "logogram"
            : "syllabic";
  const decomps = decompose(token);
  const primary = pickPrimary(token, decomps);
  const stem = primary.stem;
  let entry = GLOSS_BY_FORM[normalise(token)] || GLOSS_BY_FORM[stem] || null;

  const tier = entry ? entry.tier : (tag === "numeral" ? "Confirmed" : (tag === "logogram" ? "Confirmed" : "Unknown"));
  const meaning = entry ? entry.meaning :
                 (tag === "numeral" ? "numeral / fraction" :
                  tag === "logogram" ? "commodity logogram" :
                  "(not in glossary)");
  const evidence = entry ? entry.evidence : "";

  const tableEntry = DATA.word_table[token] || DATA.word_table[F] || null;
  const att_list = tableEntry ? tableEntry.inscriptions.map(i => `<span class=\"attest\">${escapeHtml(i)}</span>`).join("") : "";
  const n_att = tableEntry ? tableEntry.n_inscriptions : 0;

  const morphRows = decomps.slice(0, 4).map(d => {
    const tags = [];
    if (d.prefix) tags.push(`<span class=\"morph-tag prefix\">${escapeHtml(d.prefix)}-</span>`);
    tags.push(`<span class=\"morph-tag stem\">${escapeHtml(d.stem)}</span>`);
    if (d.suffix) tags.push(`<span class=\"morph-tag suffix\">-${escapeHtml(d.suffix)}</span>`);
    return `<div class=\"morph-row\">${tags.join("")}</div>`;
  }).join("");

  const neighbours = nearestWords(token, 4);
  const nbHtml = neighbours.length
    ? neighbours.map(n => `<div class=\"nb\"><strong>${escapeHtml(n.word)}</strong><span>d=${n.dist}</span></div>`).join("")
    : `<div class=\"empty\">no near matches</div>`;

  const tagHtml = tag !== "syllabic" ? `<span class=\"morph-tag ${tag}\">${tag}</span>` : "";

  return `<div class=\"card\">
    <div class=\"head\">
      <span class=\"form\">${escapeHtml(token)}</span>
      <span class=\"tier-pill ${tierClass(tier)}\">${escapeHtml(tier || "Unknown")}</span>
      ${tagHtml}
      <span class=\"pos\">${idx+1}/${total}</span>
    </div>
    <div class=\"meaning ${entry ? '' : 'unknown'}\">${escapeHtml(meaning)}</div>
    ${evidence ? `<div class=\"evidence\">${escapeHtml(evidence)}</div>` : ""}
    <div class=\"section\">
      <div class=\"lbl\">Morphology (${decomps.length} decomp.)</div>
      ${morphRows || "<div class=\"empty\">no decomposition</div>"}
    </div>
    <div class=\"section\">
      <div class=\"lbl\">Attestations (${n_att})</div>
      <div class=\"attest-list\">${att_list || "<span class=\"empty\">none</span>"}</div>
    </div>
    <div class=\"section\">
      <div class=\"lbl\">Nearest neighbours</div>
      <div class=\"neighbours\">${nbHtml}</div>
    </div>
  </div>`;
}

function renderSummary(tokens, analysed) {
  const known = analysed.filter(a => a.entry).length;
  const total = analysed.length;
  const tiers = {};
  for (const a of analysed) {
    const t = a.entry ? a.entry.tier : (a.kind === "numeral" || a.kind === "logogram" ? "Confirmed" : "Unknown");
    tiers[t] = (tiers[t] || 0) + 1;
  }
  const cov = total ? ((known/total)*100).toFixed(0) : 0;
  const stats = [
    {l: "Words", v: total},
    {l: "Recognised", v: known},
    {l: "Coverage", v: cov + "%"},
    {l: "Confirmed", v: tiers["Confirmed"] || 0},
    {l: "Strong/High", v: (tiers["Strong"]||0) + (tiers["High"]||0)},
    {l: "Functional", v: tiers["Functional"] || 0},
    {l: "Unknown", v: tiers["Unknown"] || 0},
  ];
  return stats.map(s => `<div class=\"stat\"><div class=\"v\">${s.v}</div><div class=\"l\">${s.l}</div></div>`).join("");
}

// ---------------- driver ---------------
function translate(text) {
  const tokens = tokenise(text);
  if (!tokens.length) {
    document.getElementById("summary").innerHTML = "";
    document.getElementById("functional-banner").innerHTML = "";
    document.getElementById("cards").innerHTML = `<div class=\"empty\">Enter a transliteration above and click Translate.</div>`;
    return;
  }
  const analysed = tokens.map(t => {
    const F = normalise(t);
    const decomps = decompose(t);
    const primary = pickPrimary(t, decomps);
    const entry = GLOSS_BY_FORM[F] || GLOSS_BY_FORM[primary.stem] || null;
    const kind = isNumeral(t) ? "numeral" : isLogogram(t) ? "logogram" : "syllabic";
    return {token: t, decomposition: primary, entry, kind, decompositions: decomps};
  });
  const cardsHtml = analysed.map((a, i) => renderCard(a.token, i, analysed.length)).join("");
  document.getElementById("summary").innerHTML = renderSummary(tokens, analysed);

  const fn = interpretFunction(tokens);
  document.getElementById("functional-banner").innerHTML = fn
    ? `<div class=\"functional-banner\"><h3>${escapeHtml(fn.title)}</h3><div class=\"gloss\">${escapeHtml(fn.gloss)}</div></div>`
    : "";
  document.getElementById("cards").innerHTML = cardsHtml;
  window._lastAnalysis = {input: text, tokens, analysed, function: fn};
}

// ---------------- examples drop-down -----
function fillExamples() {
  const sel = document.getElementById("example");
  for (const e of EXAMPLES) {
    const opt = document.createElement("option");
    opt.value = e.text;
    opt.textContent = e.name;
    opt.title = e.note;
    sel.appendChild(opt);
  }
}

// ---------------- glossary search --------
function renderGlossSearch() {
  const q = (document.getElementById("gloss-search").value || "").trim().toUpperCase();
  const results = document.getElementById("gloss-results");
  let entries = DATA.glossary;
  if (q) {
    entries = entries.filter(e =>
      e.form.toUpperCase().includes(q) ||
      (e.meaning || "").toUpperCase().includes(q));
  }
  entries = entries.slice(0, 80);
  if (!entries.length) {
    results.innerHTML = `<div class=\"empty\" style=\"padding:10px\">no matches</div>`;
    return;
  }
  results.innerHTML = entries.map(e =>
    `<div class=\"row\"><span class=\"f\">${escapeHtml(e.form)}</span>
       <span class=\"m\">${escapeHtml(e.meaning)}</span>
       <span class=\"tier-pill ${tierClass(e.tier)}\">${escapeHtml(e.tier)}</span></div>`
  ).join("");
}

// ---------------- export ------------
function downloadFile(name, content, type) {
  const blob = new Blob([content], {type: type || "text/plain"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 300);
}
function exportJson() {
  const a = window._lastAnalysis;
  if (!a) return alert("Run a translation first");
  downloadFile("linear-a-analysis.json", JSON.stringify(a, null, 2), "application/json");
}
function exportText() {
  const a = window._lastAnalysis;
  if (!a) return alert("Run a translation first");
  const lines = [];
  lines.push("LINEAR A TRANSLATION ANALYSIS");
  lines.push("Input: " + a.input.replace(/\\n/g, " "));
  lines.push("");
  if (a.function) {
    lines.push("FUNCTIONAL INTERPRETATION: " + a.function.title);
    lines.push("  " + a.function.gloss);
    lines.push("");
  }
  lines.push("WORD-BY-WORD:");
  for (let i = 0; i < a.analysed.length; i++) {
    const w = a.analysed[i];
    const form = w.token;
    const dp = w.decomposition;
    const morph = (dp.prefix ? dp.prefix + "- " : "") + dp.stem + (dp.suffix ? " -" + dp.suffix : "");
    const meaning = w.entry ? w.entry.meaning : (w.kind === "numeral" ? "numeral" : w.kind === "logogram" ? "logogram" : "(unknown)");
    const tier = w.entry ? w.entry.tier : "Unknown";
    lines.push(`  ${(i+1).toString().padStart(2," ")}. ${form.padEnd(25," ")}  [${morph.padEnd(25," ")}]  ${tier.padEnd(12," ")} ${meaning}`);
  }
  downloadFile("linear-a-analysis.txt", lines.join("\\n"), "text/plain");
}

// ---------------- bindings -----------
function bind() {
  document.getElementById("translate").addEventListener("click", () => translate(document.getElementById("input").value));
  document.getElementById("clear").addEventListener("click", () => {
    document.getElementById("input").value = "";
    translate("");
  });
  document.getElementById("input").addEventListener("keydown", (ev) => {
    if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") {
      ev.preventDefault();
      translate(document.getElementById("input").value);
    }
  });
  document.getElementById("example").addEventListener("change", (ev) => {
    const v = ev.target.value;
    if (v) {
      document.getElementById("input").value = v;
      translate(v);
    }
  });
  document.getElementById("export-json").addEventListener("click", exportJson);
  document.getElementById("export-text").addEventListener("click", exportText);
  document.getElementById("gloss-search").addEventListener("input", renderGlossSearch);
  document.getElementById("toggle-theme").addEventListener("click", () => {
    document.documentElement.classList.toggle("light");
    const lt = document.documentElement.classList.contains("light");
    document.getElementById("toggle-theme").textContent = lt ? "Dark mode" : "Light mode";
    try { localStorage.setItem("lina-theme", lt ? "light" : "dark"); } catch(e) {}
  });
  // restore theme
  try {
    if (localStorage.getItem("lina-theme") === "light") {
      document.documentElement.classList.add("light");
      document.getElementById("toggle-theme").textContent = "Dark mode";
    }
  } catch(e) {}
}

document.addEventListener("DOMContentLoaded", () => {
  fillExamples();
  bind();
  renderGlossSearch();
  // pre-fill an example to make the page useful on first load
  const def = EXAMPLES[0];
  document.getElementById("input").value = def.text;
  translate(def.text);
});
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def main() -> int:
    t0 = time.time()
    log("=" * 70)
    log("BUILD TRANSLATOR")
    log("=" * 70)

    # 1. load data
    log("Loading inscriptions ...")
    insc_raw = read_json(INSCRIPTIONS_PATH)
    log(f"  {len(insc_raw)} inscriptions")

    log("Loading word index ...")
    word_idx = read_json(WORD_INDEX_PATH)
    log(f"  {len(word_idx)} unique words")

    log("Parsing comprehensive glossary ...")
    comp_raw = read_text(COMP_GLOSS_PATH)
    comp_entries = parse_comprehensive_glossary(comp_raw)
    log(f"  {len(comp_entries)} entries from comprehensive_glossary")

    log("Parsing new lexical hypotheses ...")
    new_raw = read_text(NEW_HYP_PATH)
    new_entries = parse_new_hypotheses(new_raw)
    log(f"  {len(new_entries)} entries from new_lexical_hypotheses")

    glossary = merge_glossary(comp_entries, new_entries)
    glossary = merge_glossary(glossary, EXTRA_ENTRIES)
    log(f"  merged glossary: {len(glossary)} entries")

    # tier tally
    tier_count: Counter = Counter()
    for e in glossary:
        tier_count[e["tier"]] += 1
    for tier, n in tier_count.most_common():
        log(f"    {tier:14s} {n:4d}")

    # 2. build word table from inscriptions
    log("Building word table ...")
    inscriptions = collect_inscriptions(insc_raw)
    word_table = build_word_table(inscriptions)
    log(f"  {len(word_table)} unique transliterated word forms (from inscriptions)")

    # 3. compose embedded JSON
    embedded = {
        "n_inscriptions": len(inscriptions),
        "n_words": len(word_table),
        "glossary": glossary,
        "word_table": word_table,
    }

    data_json = json.dumps(embedded, ensure_ascii=False)
    prefixes_json = json.dumps(PREFIXES, ensure_ascii=False)
    suffixes_json = json.dumps(SUFFIXES, ensure_ascii=False)
    examples_json = json.dumps(EXAMPLES, ensure_ascii=False)

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    html_out = (
        HTML_TEMPLATE
        .replace("__DATA_JSON__", data_json)
        .replace("__PREFIXES__", prefixes_json)
        .replace("__SUFFIXES__", suffixes_json)
        .replace("__EXAMPLES__", examples_json)
        .replace("__NUM_INSC__", f"{len(inscriptions):,}")
        .replace("__NUM_WORDS__", f"{len(word_table):,}")
        .replace("__NUM_GLOSS__", f"{len(glossary):,}")
        .replace("__TIMESTAMP__", timestamp)
    )

    log(f"Writing {OUT_HTML} ...")
    OUT_HTML.write_text(html_out, encoding="utf-8")
    bytes_written = OUT_HTML.stat().st_size
    log(f"  {bytes_written:,} bytes")

    # 4. results log
    summary_lines: list[str] = []
    summary_lines.append("=" * 78)
    summary_lines.append("BUILD TRANSLATOR -- RESULTS")
    summary_lines.append("=" * 78)
    summary_lines.append("")
    summary_lines.append(f"Generated:           {timestamp}")
    summary_lines.append(f"Output HTML:         {OUT_HTML}")
    summary_lines.append(f"HTML size:           {bytes_written:,} bytes")
    summary_lines.append(f"Build time:          {time.time() - t0:.2f} s")
    summary_lines.append("")
    summary_lines.append("Inputs")
    summary_lines.append(f"  inscriptions:      {INSCRIPTIONS_PATH} ({len(inscriptions)} records)")
    summary_lines.append(f"  word index:        {WORD_INDEX_PATH} ({len(word_idx)} words)")
    summary_lines.append(f"  comp. glossary:    {COMP_GLOSS_PATH} ({len(comp_entries)} entries)")
    summary_lines.append(f"  new hypotheses:    {NEW_HYP_PATH} ({len(new_entries)} entries)")
    summary_lines.append("")
    summary_lines.append(f"Total glossary (after merge + curated): {len(glossary)} entries")
    summary_lines.append("")
    summary_lines.append("Tier distribution")
    for tier, n in tier_count.most_common():
        summary_lines.append(f"  {tier:14s} {n:4d}")
    summary_lines.append("")
    summary_lines.append("Embedded data")
    summary_lines.append(f"  unique transliterated word forms (corpus): {len(word_table)}")
    summary_lines.append(f"  prefixes registered: {len(PREFIXES)}")
    summary_lines.append(f"  suffixes registered: {len(SUFFIXES)}")
    summary_lines.append(f"  pre-loaded examples: {len(EXAMPLES)}")
    summary_lines.append("")
    summary_lines.append("Features delivered")
    summary_lines.append("  [x] paste-and-translate input panel")
    summary_lines.append("  [x] morphological parser (prefix / stem / suffix)")
    summary_lines.append("  [x] glossary lookup with tier-coded confidence")
    summary_lines.append("  [x] functional interpretation (libation / admin / dedicatory)")
    summary_lines.append("  [x] visual cards with morphology + corpus attestations")
    summary_lines.append("  [x] nearest-neighbour comparison (Levenshtein) against full corpus")
    summary_lines.append("  [x] examples menu pre-loaded")
    summary_lines.append("  [x] JSON / text export")
    summary_lines.append("  [x] glossary search box")
    summary_lines.append("  [x] dark mode default + light-mode toggle persisted to localStorage")
    summary_lines.append("  [x] Ctrl+Enter shortcut")
    summary_lines.append("  [x] mobile-responsive grid layout")
    summary_lines.append("  [x] zero external runtime dependencies")
    summary_lines.append("")
    summary_lines.append("Open " + str(OUT_HTML).replace("\\", "/") + " in any modern browser.")

    summary = "\n".join(summary_lines)
    OUT_LOG.write_text(summary + "\n\n--- BUILD LOG ---\n" + "\n".join(_LOG) + "\n", encoding="utf-8")
    log(f"Wrote results log to {OUT_LOG}")
    log("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
