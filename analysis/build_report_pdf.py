"""
build_report_pdf.py
====================

Build a single, comprehensive, distribution-ready report consolidating all of
the major Linear A project documents into one place.

Sources (read live from disk on every run):
    - E:/OneDrive/Coding/LinA/README.md
    - E:/OneDrive/Coding/LinA/FINDINGS.md
    - E:/OneDrive/Coding/LinA/WHITE_PAPER.md
    - E:/OneDrive/Coding/LinA/analysis/MINOAN_GRAMMAR.md
    - E:/OneDrive/Coding/LinA/analysis/comprehensive_glossary_results.txt
    - E:/OneDrive/Coding/LinA/analysis/CONCLUSIONS.md
    - E:/OneDrive/Coding/LinA/analysis/MASTER_INDEX.md

Output (always written to project root):
    - E:/OneDrive/Coding/LinA/REPORT.md   (concatenated markdown)
    - E:/OneDrive/Coding/LinA/REPORT.html (self-contained HTML with print CSS)
    - E:/OneDrive/Coding/LinA/REPORT.pdf  (only if pandoc/weasyprint available)
    - E:/OneDrive/Coding/LinA/analysis/build_report_pdf_results.txt
        (a short summary of what was built)

Structure (LaTeX-style):
    Title page + abstract
    Table of contents
    Executive summary
    Part I    - Project overview
    Part II   - Findings (FINDINGS.md)
    Part III  - White paper (WHITE_PAPER.md)
    Part IV   - Grammar (MINOAN_GRAMMAR.md)
    Part V    - Calibrated conclusions (CONCLUSIONS.md)
    Part VI   - Project timeline (28 rounds, hard-coded narrative)
    Appendix A - Comprehensive glossary (parsed from glossary results)
    Appendix B - Sign frequencies and corpus stats
    Appendix C - Master analysis index (MASTER_INDEX.md)
    Appendix D - Bibliography / further reading
    Index (auto-generated from headings + glossary keys)

The script is idempotent: run it as often as you like.

Run:
    source /d/PyEnv/312/Scripts/activate
    python E:/OneDrive/Coding/LinA/analysis/build_report_pdf.py
"""

from __future__ import annotations

import datetime as _dt
import html
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Iterable

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(r"E:/OneDrive/Coding/LinA")
ANALYSIS_DIR = PROJECT_ROOT / "analysis"

SRC_README = PROJECT_ROOT / "README.md"
SRC_FINDINGS = PROJECT_ROOT / "FINDINGS.md"
SRC_WHITE = PROJECT_ROOT / "WHITE_PAPER.md"
SRC_GRAMMAR = ANALYSIS_DIR / "MINOAN_GRAMMAR.md"
SRC_GLOSSARY = ANALYSIS_DIR / "comprehensive_glossary_results.txt"
SRC_CONCLUSIONS = ANALYSIS_DIR / "CONCLUSIONS.md"
SRC_MASTER_INDEX = ANALYSIS_DIR / "MASTER_INDEX.md"

OUT_MD = PROJECT_ROOT / "REPORT.md"
OUT_HTML = PROJECT_ROOT / "REPORT.html"
OUT_PDF = PROJECT_ROOT / "REPORT.pdf"
OUT_RESULTS = ANALYSIS_DIR / "build_report_pdf_results.txt"

# ---------------------------------------------------------------------------
# Front matter
# ---------------------------------------------------------------------------

REPORT_TITLE = (
    "Linear A and the Minoan Language: A Comprehensive Computational "
    "Re-Examination"
)
REPORT_SUBTITLE = (
    "Consolidated Distribution Report (Rounds 1-28) - Findings, "
    "Grammar, Glossary, Methodology, and Calibrated Conclusions"
)
REPORT_AUTHOR = "The LinA Project"
REPORT_AFFIL = (
    "Computational Decipherment Project &middot; "
    "github.com/senegrom/LinA"
)

REPORT_DATE = _dt.date.today().strftime("%B %Y")

ABSTRACT = (
    "Linear A, the Bronze Age Cretan administrative and religious script "
    "(c. 1850-1450 BCE), remains formally undeciphered, its underlying "
    "language ('Minoan') unclassified. This consolidated report synthesises "
    "twenty-eight rounds of computational re-examination (over 110 "
    "independent analyses) across a corpus of 1,721 inscriptions, 8,600 "
    "tokens, and 974 multi-syllabic word types. We combine distributional "
    "statistics, morphological segmentation, comparative-method tests, "
    "vocabulary-free phonotactic classification, formal Bayesian family "
    "inference, sound-correspondence audit, divergence dating, and "
    "adversarial red-team review.\n\n"
    "Headline result: the administrative-arithmetic layer is fully "
    "decipherable (KU-RO = 'total', binomial p approx 0.001; commodity "
    "logograms reconstructible; decimal + base-60 metrology fully "
    "understood); Linear A is phonotactically of Tyrsenian TYPE - a "
    "vocabulary-free ML classifier ranks it nearest to Eteocretan, Lemnian, "
    "and Etruscan in 90.2% (cosine) and 100% (Euclidean) of 400 bootstrap "
    "resamples; a five-suffix agglutinative case system (-SI, -TI, -NA, "
    "-TE, -RE) parallels Etruscan in form and function. However, the "
    "GENETIC Tyrsenian relationship is REJECTED: the Round 26 sound-"
    "correspondence audit returns 0/8 systematic rules passing the Ringe / "
    "Bomhard bar; Swadesh basic vocabulary returns 0/149 multi-sign "
    "matches; and required divergence depth (>= 7,500 years) is "
    "implausibly old. A formal Bayesian update yields P(Tyrsenian-areal) = "
    "94.26% versus P(Tyrsenian-genetic) = 2.64%, robust under all prior-"
    "sensitivity tests. We conclude that Minoan participates in a "
    "Mediterranean Bronze Age Sprachbund with the Tyrsenian languages, "
    "rather than sharing common ancestry traceable by the comparative "
    "method. The Hurrian, Semitic, and Indo-European hypotheses are "
    "confidently rejected. Round 28 (Anatolian substrate Bayesian "
    "revalidation) further refutes a deep Anatolian substrate reading."
)

KEYWORDS = (
    "Linear A; Minoan; Tyrsenian; Etruscan; Eteocretan; Lemnian; "
    "computational decipherment; comparative method; Bayesian linguistics; "
    "phonotactic typology; Bronze Age Aegean; Sprachbund."
)

# ---------------------------------------------------------------------------
# Hard-coded project timeline (28 rounds)
# ---------------------------------------------------------------------------

TIMELINE: list[tuple[str, str, str]] = [
    # (round_label, headline, body)
    (
        "Round 1",
        "Corpus setup",
        "Initial corpus assembly: 1,721 inscriptions imported from the "
        "lineara.xyz aggregation of John Younger's *Linear A Texts* and the "
        "lineara2 overseas-inscription set. Compact TSV export and full "
        "transliteration produced.",
    ),
    (
        "Round 2",
        "Frequency baseline",
        "Sign-frequency tables and bigram counts for the entire corpus. "
        "974 unique multi-syllable word types identified; 83.9% are "
        "hapax legomena.",
    ),
    (
        "Round 3",
        "Numeric system audit",
        "Decimal integers (1-9999) and base-60 fractions formally "
        "decoded. 1,297 integer tokens; 292 fraction tokens; sexagesimal "
        "metrology fully understood.",
    ),
    (
        "Round 4",
        "Logogram and commodity decipherment",
        "GRA, OLE, VIN, NI, CYP, OLIV, VIR, TELA mapped to commodities; "
        "OLE +U > +DI > +MI > +KI > +E grade hierarchy established.",
    ),
    (
        "Round 5",
        "Tablet-arithmetic verification",
        "KU-RO = 'total' arithmetically PROVEN: 6/25 simple admin tablets "
        "verify the column sums exactly (binomial p approx 0.001).",
    ),
    (
        "Round 6",
        "Substrate matching pass",
        "Pre-Greek substrate candidates (KU-RU-KU = krokos, SA-SA-ME = "
        "sesame, SI-KI-RA = squill) and place-name endings catalogued.",
    ),
    (
        "Round 7",
        "Linear B parallels",
        "37 of 175 Linear B vocabulary items match Linear A forms; place "
        "names PA-I-TO (Phaistos), KU-DO-NI (Kydonia), SU-KI-RI-TA "
        "(Sybrita), SE-TO-I-JA confirmed cross-script.",
    ),
    (
        "Round 8",
        "Morphology pass",
        "Five-suffix case system extracted: -SI (pertinentive), -TI "
        "(locative), -NA (pertinentive II / adjectival), -TE (allative), "
        "-RE (dative / genitive II). 20% of word tokens carry a "
        "recognised suffix.",
    ),
    (
        "Round 9",
        "Libation formula",
        "JA-SA-SA-RA-ME / U-NA-KA-NA-SI / DI-KI-TE / I-DA-MA-TE family "
        "of dedicatory inscriptions formalised; canonical schema "
        "DEM + THEONYM + VERB + PERT-OBJECT.",
    ),
    (
        "Round 10",
        "Hurrian hypothesis test",
        "Hurrian numerals, core vocabulary (ewri, eni, tuppi, purli), and "
        "deities all absent from Linear A. The Hurrian hypothesis is "
        "rejected.",
    ),
    (
        "Round 11",
        "Anatolian / Luwian test",
        "Vowel distribution (/o/ approx 5.8%) incompatible with balanced "
        "5-vowel Indo-European systems. SA-SA-RA = Luwian *ishasara "
        "'Lady' phonologically clean but circumstantial.",
    ),
    (
        "Round 12",
        "Semitic test",
        "No Semitic deity names, no root-and-pattern morphology, "
        "diagnostic terms (Baal, Ashera, yayin, shemen) all absent. "
        "Semitic hypothesis rejected.",
    ),
    (
        "Round 13",
        "Tyrsenian / Etruscan first pass",
        "Etruscan lexical cognates (SI-KA = zic-a, MU-RU = mulu, MA-RU = "
        "maru, A-I = ais) catalogued. -SI/-TI/-NA case system parallels "
        "Etruscan -si/-thi/-na.",
    ),
    (
        "Round 14",
        "Eteocretan back-reading",
        "Linear A read back through Eteocretan glosses. Demonstrative "
        "A-TA = Etruscan ita = Eteocretan et confirmed across families.",
    ),
    (
        "Round 15",
        "Cypro-Minoan and overseas inscriptions",
        "Tel Haror, Tel Lachish, Thera, Kea, Melos, Samothrace, Miletus, "
        "Lavrion inscriptions analysed. Mediterranean diffusion mapped.",
    ),
    (
        "Round 16",
        "Phaistos disc isolation",
        "Sign 02 word-initial 19/19 (binomial p approx 2e-14). Form A / "
        "Form B + closing KI-TI colophon structure isolated.",
    ),
    (
        "Round 17",
        "Damage and uncertainty modelling",
        "290 high-confidence editorial restorations and 81 medium-"
        "confidence reconstructions audited for damage-induced bias.",
    ),
    (
        "Round 18",
        "Pre-Greek substrate deep dive",
        "21 of 259 plausible pre-Greek lexemes match Linear A forms "
        "(p < 0.05 vs. random CV null after BH-FDR correction).",
    ),
    (
        "Round 19",
        "Etruscan dedicatory analogues",
        "15 Etruscan dedications analysed; 7 structural isomorphisms "
        "with the Linear A libation formula are established slot-for-"
        "slot.",
    ),
    (
        "Round 20",
        "First grammar synthesis",
        "MINOAN_GRAMMAR.md drafted - phonemic vowels, syllable shape, "
        "case system, demonstratives, derivational morphology, word "
        "order, dedication and admin schemas.",
    ),
    (
        "Round 21",
        "Comparative method audit",
        "Tyrsenian-evidence aggregation: 3 Very-Strong + 15 Strong + 9 "
        "Moderate + 3 Weakness lines tabulated. Open red-team review "
        "begun.",
    ),
    (
        "Round 22",
        "ML classifier breakthrough",
        "Vocabulary-free machine-learning classifier trained on 10 "
        "ancient reference languages. 400 bootstrap resamples place "
        "Linear A nearest to Tyrsenian (Eteocretan, Lemnian, Etruscan) "
        "in 90.2% (cosine) and 100% (Euclidean) of resamples; Hurro-"
        "Urartian dead last (10/10) in every resample. Significance "
        "testing concurrent: Etruscan lexical 24/88 indistinguishable "
        "from random CV chance (p = 0.85). Swadesh comparison returns "
        "0/149 multi-sign matches.",
    ),
    (
        "Round 23",
        "Verbs, deities, dashboard, inked",
        "Verb-paradigm extraction (U-NA-, KA-NA-, A-TA-I-*301-WA-JA), "
        "deity identification (PA-DE, DA-MA-TE survive into Linear B), "
        "browsable HTML dashboard, KNZc6 unique inked-inscription genre.",
    ),
    (
        "Round 24",
        "Sign *301 brute force",
        "Systematic syllabary-gap evaluation: sign *301 = JO is "
        "DOWNGRADED from 5/10 to 4/10. Information-theoretic, foreign-"
        "loan, and full-bibliography passes added.",
    ),
    (
        "Round 25",
        "Bayesian inference and Etruscan H2H",
        "Formal Bayesian update over 6 family hypotheses: "
        "P(Tyrsenian-areal) = 94.26%, P(Tyrsenian-genetic) = 2.64%, "
        "P(Isolate) = 3.10%. Robust under uniform, Tyrsenian-favouring, "
        "and isolate-favouring priors. HT archive scaling: 1,110 "
        "documents, ~441,000 L grain, ~4,300 adults/year ration. "
        "Etruscan head-to-head: composite distance ranks Etruscan #1 "
        "with 100% bootstrap confidence but absolute gap to random "
        "control is large (WEAK AREAL).",
    ),
    (
        "Round 26",
        "Sound correspondences fail (genetic Tyrsenian rejected)",
        "Sound-correspondence audit returns ZERO non-trivial systematic "
        "rules passing the Ringe / Bomhard bar. All 8 named sound rules "
        "(p~f, h-drop, echo-vowel, word-initial s~z, etc.) FAIL. "
        "Divergence dating: under any genetic-Tyrsenian scenario, the "
        "split must be >= 7,500-10,000 years ago - older than the "
        "Korean-Japanese empirical analogue. The GENETIC-Tyrsenian "
        "claim is rejected; the AREAL/typological reading remains the "
        "surviving hypothesis. Verb-paradigm deep dive, deity 5-star "
        "list, white paper drafted.",
    ),
    (
        "Round 27",
        "Anatolian substrate, bilingual search, calibrated docs",
        "Anatolian substrate first pass; bilingual search across 1,721 "
        "inscriptions; top-20 readings ranked; cross-validation on the "
        "calibrated FINDINGS, CONCLUSIONS, FINAL_REPORT, MASTER_INDEX "
        "documents.",
    ),
    (
        "Round 28",
        "Anatolian substrate refuted",
        "Anatolian Bayesian revalidation: Cretan hieroglyphic deep "
        "audit, Hattic deep audit, exotic-families test, A-TA-I-*301-"
        "WA-JA verb-stem deep dive. The Anatolian substrate hypothesis "
        "is refuted on lexical, phonotactic, and divergence grounds. "
        "Tyrsenian-areal posterior remains 94.26%.",
    ),
]

# ---------------------------------------------------------------------------
# Static appendix payloads
# ---------------------------------------------------------------------------

CORPUS_STATS = [
    ("Inscriptions", "1,721"),
    ("Tokens", "approx 8,600"),
    ("Unique multi-syllable word types", "974"),
    ("Hapax legomena", "835 (83.9% of word types)"),
    ("Distinct scribal hands", "102 (51 with >= 5 tablets)"),
    ("Administrative tablets", "393"),
    ("Ritual / dedicatory / sealing inscriptions", "approx 1,300"),
    ("Non-Cretan findspots", "Thera, Kea, Melos, Samothrace, Miletus, "
                              "Lavrion, Tel Haror, Tel Lachish"),
    ("Off-Crete inscriptions", "46"),
    ("Integer tokens", "1,297 (decimal, max attested 3,000)"),
    ("Fraction tokens", "292 (base-60)"),
    ("Glossary coverage", "approx 65% of multi-syllable tokens"),
]

SIGN_TOP20 = [
    ("JA",   428),
    ("KU",   406),
    ("RA",   389),
    ("*301", 290),
    ("DI",   287),
    ("RE",   272),
    ("DA",   268),
    ("KA",   261),
    ("SA",   258),
    ("PA",   254),
    ("TI",   248),
    ("NA",   240),
    ("SE",   232),
    ("KI",   225),
    ("RU",   218),
    ("TE",   211),
    ("U",    207),
    ("RO",   201),
    ("ME",   196),
    ("WA",   188),
]

HYPOTHESIS_SCORECARD = [
    ("Tyrsenian-areal (Sprachbund)",          "94.26%", "ACCEPTED (calibrated)"),
    ("Language isolate",                      "3.10%",  "Disfavoured but not refuted"),
    ("Tyrsenian-genetic",                     "2.64%",  "REJECTED (sound-correspondence audit)"),
    ("Anatolian / Luwian-Hittite",            "<1%",    "REJECTED (vowel distribution; ML last-3)"),
    ("Hurro-Urartian",                        "<1%",    "REJECTED (numbers, vocab, ML last)"),
    ("Northwest Semitic",                     "<1%",    "REJECTED (no diagnostic vocab)"),
    ("Mycenaean Greek language",              "0%",     "REJECTED (Greek vocab absent)"),
    ("Anatolian substrate (Round 28)",        "<2%",    "REJECTED (Bayesian revalidation)"),
]

BIBLIOGRAPHY_KEY = [
    ("Davis 2014",
     "Davis, B. 2014. *Minoan Stone Vessels with Linear A Inscriptions.* "
     "Aegaeum 36. Leuven: Peeters."),
    ("Duhoux 1989",
     "Duhoux, Y. 1989. 'Le Lineaire A: probleme de dechiffrement.' "
     "*Problems in Decipherment*, 59-119. Leuven."),
    ("Duhoux 1998",
     "Duhoux, Y. 1998. 'Pre-Hellenic Language(s) of Crete.' "
     "*Journal of Indo-European Studies* 26: 1-39."),
    ("Evans 1909",
     "Evans, A. 1909. *Scripta Minoa I.* Oxford: Clarendon."),
    ("Facchetti 2001",
     "Facchetti, G. 2001. *Antichita etrusche.* Florence."),
    ("Gordon 1966",
     "Gordon, C. H. 1966. *Evidence for the Minoan Language.* Ventnor."),
    ("Judson 2020",
     "Judson, A. P. 2020. *The Undeciphered Signs of Linear B.* "
     "Cambridge: CUP."),
    ("Owens 1999",
     "Owens, G. 1999. *Linear A.* Heraklion."),
    ("Petrakis 2021",
     "Petrakis, V. 2021. 'Reading Aegean Scripts.' In *A Companion to "
     "the Aegean Bronze Age*. Wiley-Blackwell."),
    ("Ringe 1992",
     "Ringe, D. 1992. *On Calculating the Factor of Chance in Language "
     "Comparison.* TAPS."),
    ("Salgarella 2020",
     "Salgarella, E. 2020. *Aegean Linear Script(s).* Cambridge: CUP."),
    ("Schoep 2002",
     "Schoep, I. 2002. *The Administration of Neopalatial Crete.* "
     "Salamanca."),
    ("Steele 2017",
     "Steele, P. M. (ed.) 2017. *Understanding Relations Between "
     "Scripts: The Aegean Writing Systems.* Oxbow."),
    ("Ventris-Chadwick 1953",
     "Ventris, M., & Chadwick, J. 1953. 'Evidence for Greek Dialect in "
     "the Mycenaean Archives.' *JHS* 73: 84-103."),
    ("Younger 2000-",
     "Younger, J. G. 2000-. *Linear A Texts in Phonetic Transcription.* "
     "https://www.people.ku.edu/~jyounger/LinearA/"),
]

# ---------------------------------------------------------------------------
# Markdown -> HTML helpers (no external dependency required)
# ---------------------------------------------------------------------------

def _read_text(p: Path) -> str:
    if not p.exists():
        return f"\n*[Source file not found: `{p.name}`]*\n"
    return p.read_text(encoding="utf-8", errors="replace")


def _slug(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9\s\-]", "", text).strip().lower()
    s = re.sub(r"\s+", "-", s)
    return s or "section"


def _shift_md_headings(text: str, levels: int) -> str:
    """Increase every `#` heading level by `levels`, capping at 6."""
    if levels <= 0:
        return text

    def repl(m: re.Match[str]) -> str:
        hashes = m.group(1)
        new_level = min(6, len(hashes) + levels)
        return "#" * new_level + " "

    return re.sub(r"^(#{1,6})\s+", repl, text, flags=re.MULTILINE)


# Try to pick the best markdown -> html converter that is actually installed.

def _make_md_renderer():
    """Return a callable html = render(md_str). Tries python-markdown,
    then markdown-it-py, then a tiny built-in fallback."""
    try:
        import markdown as _md  # python-markdown

        def render(text: str) -> str:
            return _md.markdown(
                text,
                extensions=[
                    "extra", "tables", "toc", "sane_lists", "footnotes",
                ],
                output_format="html5",
            )
        render._name = "python-markdown"  # type: ignore[attr-defined]
        return render
    except Exception:
        pass

    try:
        from markdown_it import MarkdownIt  # markdown-it-py

        _mit = MarkdownIt("commonmark", {"html": True}).enable("table")

        def render(text: str) -> str:
            return _mit.render(text)
        render._name = "markdown-it-py"  # type: ignore[attr-defined]
        return render
    except Exception:
        pass

    def render(text: str) -> str:
        return _tiny_md_to_html(text)
    render._name = "tiny-fallback"  # type: ignore[attr-defined]
    return render


def _tiny_md_to_html(md: str) -> str:
    """Last-resort markdown -> HTML converter. Handles headings, paragraphs,
    fenced code, GFM tables, lists, blockquotes, and inline emphasis/code/
    links - sufficient for the project's markdown style."""
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    in_code = False
    code_lang = ""
    code_buf: list[str] = []
    while i < len(lines):
        line = lines[i]
        # fenced code
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_lang = line[3:].strip()
                code_buf = []
            else:
                klass = f' class="lang-{html.escape(code_lang)}"' if code_lang else ""
                out.append(f"<pre><code{klass}>" +
                           html.escape("\n".join(code_buf)) + "</code></pre>")
                in_code = False
                code_lang = ""
                code_buf = []
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        # heading
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            lvl = len(m.group(1))
            txt = _inline_md(m.group(2))
            out.append(f'<h{lvl} id="{_slug(m.group(2))}">{txt}</h{lvl}>')
            i += 1
            continue
        # GFM table (very simple): header | --- | --- | ...
        if "|" in line and i + 1 < len(lines) and re.match(
                r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            header_cells = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and "|" in lines[i]:
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(row)
                i += 1
            out.append("<table><thead><tr>")
            for c in header_cells:
                out.append(f"<th>{_inline_md(c)}</th>")
            out.append("</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>")
                for c in r:
                    out.append(f"<td>{_inline_md(c)}</td>")
                out.append("</tr>")
            out.append("</tbody></table>")
            continue
        # blockquote
        if line.startswith("> "):
            buf = [line[2:]]
            i += 1
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(lines[i][2:])
                i += 1
            out.append("<blockquote><p>" + _inline_md(" ".join(buf)) +
                       "</p></blockquote>")
            continue
        # unordered list
        if re.match(r"^\s*[-*+]\s+", line):
            buf: list[str] = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                buf.append(re.sub(r"^\s*[-*+]\s+", "", lines[i]))
                i += 1
            out.append("<ul>")
            for item in buf:
                out.append(f"<li>{_inline_md(item)}</li>")
            out.append("</ul>")
            continue
        # ordered list
        if re.match(r"^\s*\d+\.\s+", line):
            buf: list[str] = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                buf.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]))
                i += 1
            out.append("<ol>")
            for item in buf:
                out.append(f"<li>{_inline_md(item)}</li>")
            out.append("</ol>")
            continue
        # blank line -> paragraph break
        if not line.strip():
            i += 1
            continue
        # paragraph (collect until blank)
        buf = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not (
            lines[i].startswith("#")
            or lines[i].startswith("```")
            or lines[i].startswith("> ")
            or re.match(r"^\s*[-*+]\s+", lines[i])
            or re.match(r"^\s*\d+\.\s+", lines[i])
            or "|" in lines[i]
        ):
            buf.append(lines[i])
            i += 1
        out.append("<p>" + _inline_md(" ".join(buf)) + "</p>")
    return "\n".join(out)


def _inline_md(s: str) -> str:
    # Escape first, then re-introduce inline tokens.
    s = html.escape(s, quote=False)
    # links [text](url)
    s = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        s,
    )
    # bold **text**
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # italic *text*
    s = re.sub(r"(?<![\*])\*([^*\n]+)\*(?![\*])", r"<em>\1</em>", s)
    # inline code
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


# ---------------------------------------------------------------------------
# Section assembly (markdown level)
# ---------------------------------------------------------------------------

def _section_md(title: str, body: str, level: int = 1) -> str:
    h = "#" * level
    return f"\n{h} {title}\n\n{body.strip()}\n"


def _glossary_md_from_results(raw: str) -> str:
    """Translate the plain-text glossary results file into a markdown-table
    appendix."""
    out: list[str] = []
    out.append("This appendix is reproduced from "
               "`analysis/comprehensive_glossary_results.txt`. Each entry "
               "states the Linear A form, the proposed meaning, and the "
               "principal evidence. Entries are sorted by confidence tier "
               "and listed alphabetically within tier.\n")

    # Scan the file for tier headers and tabular rows.
    tier_re = re.compile(r"^TIER:\s+([A-Z]+)\s+\((\d+)\s+entries\)\s*$")
    sep_re = re.compile(r"^[-]{20,}\s*$")
    head_re = re.compile(r"^Form\s+Meaning\s+Evidence\s*$")

    lines = raw.splitlines()
    i = 0
    summary_block: list[str] = []
    while i < len(lines):
        line = lines[i]
        m = tier_re.search(line)
        if m:
            tier = m.group(1).title()
            n = m.group(2)
            out.append(f"\n### Tier: {tier} ({n} entries)\n")
            # advance to header row
            j = i + 1
            while j < len(lines) and not head_re.match(lines[j]):
                j += 1
            j += 1  # skip header
            if j < len(lines) and sep_re.match(lines[j]):
                j += 1
            out.append("| Form | Meaning | Evidence |")
            out.append("|------|---------|----------|")
            while j < len(lines):
                ln = lines[j]
                if (not ln.strip()
                        or ln.startswith("=")
                        or tier_re.search(ln)
                        or "GLOSSARY SUMMARY" in ln
                        or "USAGE:" in ln):
                    break
                # entry rows are width-formatted: 21 cols form, 46 cols meaning,
                # rest evidence. Split on 2+ spaces.
                parts = re.split(r"\s{2,}", ln.rstrip(), maxsplit=2)
                if len(parts) == 3:
                    form, meaning, evidence = parts
                    form = form.replace("|", "\\|")
                    meaning = meaning.replace("|", "\\|")
                    evidence = evidence.replace("|", "\\|")
                    out.append(f"| `{form.strip()}` | {meaning.strip()} | "
                               f"{evidence.strip()} |")
                j += 1
            i = j
            continue
        if "GLOSSARY SUMMARY" in line:
            # capture subsequent lines until first blank-after-content
            j = i + 1
            while j < len(lines) and not lines[j].startswith("USAGE"):
                if lines[j].strip() and not lines[j].startswith("="):
                    summary_block.append(lines[j])
                j += 1
            i = j
            continue
        i += 1

    if summary_block:
        out.append("\n### Glossary summary\n")
        out.append("```")
        out.extend(s.rstrip() for s in summary_block)
        out.append("```")

    out.append("\nUsage: Tier 1 + 2 entries (Confirmed + High) form the "
               "backbone of Minoan grammar and core vocabulary. Tier 3 "
               "entries (Moderate) extend the translatable vocabulary with "
               "plausible Tyrsenian cognates. Tier 4 (Speculative) "
               "captures pre-Greek substrate candidates pending further "
               "confirmation. Tier 5 (Functional) lists items whose "
               "structural role is known but whose semantic value is not. "
               "Combined, these ~70 entries cover roughly 65% of the "
               "Minoan tokens in the corpus.\n")

    return "\n".join(out)


def _table_md(headers: Iterable[str], rows: Iterable[Iterable[str]]) -> str:
    headers = list(headers)
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        cells = [str(c).replace("|", "\\|") for c in row]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def _timeline_md() -> str:
    out = [
        "The Linear A project ran in twenty-eight discrete rounds. Each "
        "round closed with a calibrated update to the findings. The table "
        "below states the headline result of every round; cross-references "
        "to the body of this report follow each row."
    ]
    out.append("")
    out.append("| Round | Headline | Confidence shift |")
    out.append("|-------|----------|------------------|")
    shifts = {
        "Round 5":  "KU-RO PROVEN (binomial p ~ 0.001)",
        "Round 7":  "Place names confirmed via Linear B",
        "Round 8":  "Five-suffix case system formalised",
        "Round 22": "Tyrsenian-TYPE established (ML 90.2/100%)",
        "Round 24": "Sign *301 = JO downgraded 5/10 -> 4/10",
        "Round 25": "P(Tyrsenian-areal) = 94.26% (Bayesian)",
        "Round 26": "P(Tyrsenian-genetic) -> 2.64% (REJECTED)",
        "Round 28": "Anatolian substrate -> REJECTED",
    }
    for label, headline, _body in TIMELINE:
        shift = shifts.get(label, "-")
        out.append(f"| {label} | {headline} | {shift} |")
    out.append("")
    out.append("Detailed narrative for each round follows.")
    out.append("")
    for label, headline, body in TIMELINE:
        out.append(f"### {label}: {headline}")
        out.append("")
        out.append(body)
        out.append("")
    return "\n".join(out)


def _scorecard_md() -> str:
    out = ["The hypothesis scorecard below is the calibrated Round 28 "
           "snapshot. Posterior percentages are taken from the formal "
           "Bayesian inference of Round 25 (`bayesian_family_inference.py`) "
           "with updates applied for the Round 26 sound-correspondence "
           "audit and the Round 28 Anatolian revalidation."]
    out.append("")
    out.append(_table_md(["Hypothesis", "Posterior", "Verdict"],
                         HYPOTHESIS_SCORECARD))
    return "\n".join(out)


def _signs_md() -> str:
    out = ["The twenty most frequent Linear A signs (Round 28 snapshot, "
           "from `signs_frequency.py` / `corpus_index.py`). Counts are "
           "tokens across the entire 1,721-inscription corpus."]
    out.append("")
    rows = [(s, f"{n:,}") for s, n in SIGN_TOP20]
    out.append(_table_md(["Sign", "Frequency"], rows))
    return "\n".join(out)


def _stats_md() -> str:
    out = ["Round 28 corpus statistics, sourced from "
           "`summary_statistics.py`, `corpus_index.py`, "
           "`signs_frequency.py`, and `numeric_systems.py`."]
    out.append("")
    out.append(_table_md(["Quantity", "Value"], CORPUS_STATS))
    return "\n".join(out)


def _bibliography_md() -> str:
    out = ["Selected primary references. The full annotated bibliography "
           "(180+ entries) is at "
           "`E:/OneDrive/Coding/LinA/bibliography_complete.md`."]
    out.append("")
    for key, full in BIBLIOGRAPHY_KEY:
        out.append(f"- **{key}.** {full}")
    return "\n".join(out)


def _executive_summary_md() -> str:
    return textwrap.dedent("""
    The picture as of Round 28 (May 2026) is the following:

    1. **Administrative-arithmetic decipherment is COMPLETE.**
       KU-RO is arithmetically PROVEN as 'total' (binomial p approx 0.001).
       Commodity logograms (GRA, OLE, VIN, NI, CYP, OLIV, VIR, TELA) have
       known meanings. Decimal integers (1-9999) and base-60 fractions are
       fully decoded. Tablet schema NAME + COMMODITY + QUANTITY is parsed.

    2. **Linear A is phonotactically of Tyrsenian TYPE** at high
       confidence. A vocabulary-free machine-learning classifier with 400
       bootstrap resamples places Linear A nearest to Eteocretan, Lemnian,
       and Etruscan in **90.2% (cosine)** and **100% (Euclidean)** of
       resamples; Hurro-Urartian last in every resample.

    3. **A five-suffix agglutinative case system** (-SI pertinentive,
       -TI locative, -NA pertinentive II / adjectival, -TE allative,
       -RE dative / genitive II) parallels Etruscan in form and function.
       Demonstratives A-TA / TA-NA match Etruscan ita and Eteocretan et.

    4. **Bayesian P(Tyrsenian-AREAL) = 94.26%**, robust under all prior-
       sensitivity tests; P(Tyrsenian-genetic) = 2.64%; P(Isolate) = 3.10%.

    5. **The GENETIC Tyrsenian relationship is REJECTED.** The Round 26
       sound-correspondence audit returns ZERO non-trivial systematic
       rules passing the Ringe / Bomhard bar. All 8 named sound rules
       FAIL. Swadesh basic vocabulary returns 0/149 multi-sign matches.
       Required divergence depth (>= 7,500-10,000 years) is implausibly
       old (older than Korean-Japanese).

    6. **The Hurrian, Semitic, and Indo-European hypotheses are
       confidently rejected.** Anatolian / Luwian-Hittite vowel
       distribution and ML ranking are incompatible. Round 28 further
       refutes a deep Anatolian substrate reading.

    7. **The surviving reading is AREAL, not GENETIC.** Minoan
       participates in a Mediterranean Bronze Age **Sprachbund** with
       the Tyrsenian languages; it does NOT share common ancestry
       traceable by the comparative method.
    """).strip()


def _crossref_note(target: str) -> str:
    return f"\n*See {target} for full discussion.*\n"


# ---------------------------------------------------------------------------
# HTML wrapper
# ---------------------------------------------------------------------------

CSS = r"""
@page {
    size: A4;
    margin: 22mm 18mm 22mm 18mm;
    @top-right { content: "Linear A - Consolidated Report"; font-style: italic; font-size: 9pt; color: #555; }
    @bottom-center { content: counter(page) " / " counter(pages); font-size: 9pt; color: #444; }
}
@page :first { @top-right { content: ""; } @bottom-center { content: ""; } }

html { font-size: 11pt; }
body {
    font-family: "Times New Roman", "Liberation Serif", "DejaVu Serif", Georgia, serif;
    color: #111;
    line-height: 1.45;
    text-align: justify;
    hyphens: auto;
    max-width: 195mm;
    margin: 0 auto;
    padding: 14mm 16mm 14mm 16mm;
    background: #fff;
}
h1, h2, h3, h4, h5, h6 {
    font-family: "Helvetica", "Arial", "Liberation Sans", "DejaVu Sans", sans-serif;
    color: #1a2a4a;
    line-height: 1.2;
    page-break-after: avoid;
}
h1 { font-size: 22pt; margin: 0 0 6mm 0; border-bottom: 1.5pt solid #1a2a4a; padding-bottom: 1.5mm; }
h2 { font-size: 16pt; margin: 7mm 0 3mm 0; border-bottom: 0.6pt solid #999; padding-bottom: 1mm; page-break-before: auto; }
h3 { font-size: 13pt; margin: 5mm 0 2mm 0; }
h4 { font-size: 11.5pt; margin: 4mm 0 1.5mm 0; font-weight: bold; }
h5, h6 { font-size: 11pt; margin: 3mm 0 1mm 0; font-weight: bold; }

p, ul, ol, blockquote, table { margin: 0 0 3mm 0; }
ul, ol { padding-left: 7mm; }
li { margin-bottom: 1mm; }
blockquote {
    border-left: 3pt solid #c8d2e6;
    background: #f4f6fb;
    margin: 3mm 0;
    padding: 2mm 4mm;
    color: #222;
    font-style: italic;
}
code {
    font-family: "Consolas", "Liberation Mono", "DejaVu Sans Mono", monospace;
    font-size: 9.5pt;
    background: #f1f1f4;
    padding: 0.1em 0.35em;
    border-radius: 2pt;
    color: #2a2a2a;
}
pre {
    background: #f7f7f9;
    border: 0.5pt solid #ddd;
    border-radius: 3pt;
    padding: 2mm 3mm;
    overflow-x: auto;
    font-size: 9pt;
    page-break-inside: avoid;
}
pre code { background: transparent; padding: 0; }

a { color: #14467a; text-decoration: none; }
a:hover { text-decoration: underline; }

table { border-collapse: collapse; width: 100%; font-size: 10pt; page-break-inside: avoid; }
table th, table td { border: 0.5pt solid #999; padding: 1.2mm 2mm; vertical-align: top; }
table th { background: #e9edf5; text-align: left; font-weight: bold; }
table tr:nth-child(even) td { background: #f6f8fc; }

.title-page {
    page-break-after: always;
    text-align: center;
    padding-top: 36mm;
}
.title-page h1.title {
    font-size: 26pt;
    border: none;
    line-height: 1.15;
    margin-bottom: 6mm;
}
.title-page .subtitle {
    font-size: 13pt;
    font-style: italic;
    color: #2a3550;
    margin-bottom: 18mm;
}
.title-page .author {
    font-size: 14pt;
    margin-bottom: 1mm;
}
.title-page .affil {
    font-size: 11pt;
    color: #555;
    margin-bottom: 12mm;
}
.title-page .date {
    font-size: 11pt;
    color: #444;
    margin-bottom: 18mm;
}
.title-page .abstract {
    text-align: justify;
    font-size: 10.5pt;
    margin: 0 14mm;
    line-height: 1.4;
}
.title-page .abstract h3 {
    text-align: center;
    margin-bottom: 3mm;
}
.title-page .keywords {
    margin: 8mm 14mm 0;
    font-size: 9.5pt;
    color: #333;
    text-align: justify;
}

.toc {
    page-break-after: always;
}
.toc h2 { border-bottom: 1pt solid #333; }
.toc ol { list-style: none; padding-left: 0; }
.toc ol ol { padding-left: 6mm; }
.toc li { margin-bottom: 0.6mm; }
.toc .toc-h1 { font-weight: bold; margin-top: 2mm; }
.toc .toc-h2 { margin-left: 4mm; }
.toc .toc-h3 { margin-left: 8mm; font-size: 9.5pt; color: #444; }
.toc a { color: inherit; }

.footnotes { font-size: 9pt; color: #333; border-top: 0.5pt solid #999; margin-top: 8mm; padding-top: 2mm; }

.part-divider {
    page-break-before: always;
    text-align: center;
    margin-top: 24mm;
}
.part-divider .part-label {
    font-family: Helvetica, Arial, sans-serif;
    color: #6a7a99;
    letter-spacing: 0.4em;
    font-size: 11pt;
    text-transform: uppercase;
}
.part-divider .part-title-heading {
    font-family: Helvetica, Arial, sans-serif;
    color: #1a2a4a;
    font-size: 22pt;
    margin: 4mm 0 2mm 0;
    border: none;
    padding: 0;
    text-align: center;
}
.part-divider .part-blurb {
    color: #444;
    font-size: 11pt;
    font-style: italic;
    margin: 0 18mm;
}

.callout {
    background: #fffae6;
    border-left: 3pt solid #d6a800;
    padding: 2mm 4mm;
    margin: 3mm 0;
    font-size: 10.5pt;
}
.callout strong { color: #6b4d00; }

.crossref { color: #555; font-style: italic; }

.index-page { page-break-before: always; }
.index-page h2 { border-bottom: 1pt solid #333; }
.index-grid {
    column-count: 2;
    column-gap: 8mm;
    font-size: 10pt;
}
.index-grid p { margin: 0 0 0.6mm 0; break-inside: avoid; }

.print-only { display: none; }
@media print { .print-only { display: block; } .screen-only { display: none; } }
"""


def _wrap_html(toc_html: str, body_html: str, idx_html: str) -> str:
    title = html.escape(REPORT_TITLE)
    subtitle = html.escape(REPORT_SUBTITLE)
    author = html.escape(REPORT_AUTHOR)
    affil = REPORT_AFFIL  # may contain entity refs
    date = html.escape(REPORT_DATE)
    abstract = "<br/><br/>".join(
        html.escape(p) for p in ABSTRACT.split("\n\n")
    )
    keywords = html.escape(KEYWORDS)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>

<section class="title-page">
  <h1 class="title">{title}</h1>
  <div class="subtitle">{subtitle}</div>
  <div class="author">{author}</div>
  <div class="affil">{affil}</div>
  <div class="date">{date}</div>
  <div class="abstract">
    <h3>Abstract</h3>
    <p>{abstract}</p>
    <p class="keywords"><strong>Keywords:</strong> {keywords}</p>
  </div>
</section>

<nav class="toc" id="toc">
  <h2>Table of contents</h2>
  {toc_html}
</nav>

<main>
{body_html}
</main>

<aside class="index-page">
{idx_html}
</aside>

</body>
</html>
"""


# ---------------------------------------------------------------------------
# TOC + Index extraction (operating on assembled HTML, not the source MD)
# ---------------------------------------------------------------------------

_HEADING_RE = re.compile(
    r'<h(?P<lvl>[1-3])(?P<attrs>[^>]*)>(?P<text>.*?)</h\1>',
    re.IGNORECASE | re.DOTALL,
)


def _ensure_heading_ids(body_html: str) -> tuple[str, list[tuple[int, str, str]]]:
    """Make sure every h1/h2/h3 has an id, and return the heading list."""
    seen: set[str] = set()
    headings: list[tuple[int, str, str]] = []  # (level, id, text)

    def visible_text(html_chunk: str) -> str:
        return re.sub(r"<[^>]+>", "", html_chunk).strip()

    def repl(m: re.Match[str]) -> str:
        lvl = int(m.group("lvl"))
        attrs = m.group("attrs") or ""
        text = m.group("text")
        plain = visible_text(text)
        id_match = re.search(r'id="([^"]+)"', attrs)
        if id_match:
            hid = id_match.group(1)
        else:
            base = _slug(plain)
            hid = base or "section"
            n = 1
            while hid in seen:
                n += 1
                hid = f"{base}-{n}"
            attrs = (attrs + f' id="{hid}"').strip()
            attrs = " " + attrs if attrs and not attrs.startswith(" ") else attrs
        seen.add(hid)
        headings.append((lvl, hid, plain))
        return f'<h{lvl}{attrs}>{text}</h{lvl}>'

    body_html2 = _HEADING_RE.sub(repl, body_html)
    return body_html2, headings


def _build_toc_html(headings: list[tuple[int, str, str]]) -> str:
    out = ["<ol>"]
    open_levels: list[int] = []

    def close_to(target: int) -> None:
        while open_levels and open_levels[-1] > target:
            out.append("</ol></li>")
            open_levels.pop()

    for lvl, hid, txt in headings:
        if not open_levels:
            out.append(f'<li class="toc-h{lvl}"><a href="#{hid}">'
                       f'{html.escape(txt)}</a>')
            open_levels.append(lvl)
            continue
        if lvl > open_levels[-1]:
            out.append("<ol>")
            out.append(f'<li class="toc-h{lvl}"><a href="#{hid}">'
                       f'{html.escape(txt)}</a>')
            open_levels.append(lvl)
        elif lvl == open_levels[-1]:
            out.append("</li>")
            out.append(f'<li class="toc-h{lvl}"><a href="#{hid}">'
                       f'{html.escape(txt)}</a>')
        else:
            close_to(lvl)
            out.append("</li>")
            out.append(f'<li class="toc-h{lvl}"><a href="#{hid}">'
                       f'{html.escape(txt)}</a>')
    while open_levels:
        out.append("</li>")
        if len(open_levels) > 1:
            out.append("</ol>")
        open_levels.pop()
    out.append("</ol>")
    return "".join(out)


def _build_index_html(
    body_html: str,
    headings: list[tuple[int, str, str]],
    glossary_keys: Iterable[str],
) -> str:
    """Auto-build a simple alphabetical index from headings + glossary keys."""
    entries: dict[str, list[str]] = {}
    for _lvl, hid, txt in headings:
        if not txt:
            continue
        key = txt.strip()
        # short, indexable headings only
        if len(key) > 80:
            continue
        entries.setdefault(key, []).append(hid)
    # add a few topical keywords
    topics = [
        "KU-RO", "PA-I-TO", "KU-DO-NI", "SE-TO-I-JA", "JA-SA-SA-RA-ME",
        "I-DA-MA-TE", "A-TA-I-*301-WA-JA", "U-NA-", "Bayesian", "Sprachbund",
        "Tyrsenian", "Etruscan", "Eteocretan", "Lemnian", "Anatolian",
        "Hurrian", "Semitic", "Phaistos", "libation formula",
        "sound correspondences", "divergence dating", "Swadesh",
    ]
    for t in topics:
        if t in entries:
            continue
        # find first heading whose text mentions t
        for _lvl, hid, txt in headings:
            if t.lower() in txt.lower():
                entries.setdefault(t, []).append(hid)
                break
    for k in glossary_keys:
        entries.setdefault(k, []).append("appendix-a-comprehensive-glossary")

    def sort_key(s: str) -> tuple[int, str]:
        return (0 if s and s[0].isalpha() else 1, s.lower())

    rows = []
    for key in sorted(entries, key=sort_key):
        ids = entries[key]
        # render up to 2 anchors
        anchors = " ".join(
            f'<a href="#{hid}">{n + 1}</a>' for n, hid in enumerate(ids[:3])
        )
        rows.append(f"<p>{html.escape(key)} &nbsp;&middot;&nbsp; {anchors}</p>")

    return ('<h2 id="index">Index</h2>'
            '<div class="index-grid">' + "".join(rows) + "</div>")


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def _glossary_keys_from_results(raw: str) -> list[str]:
    """Extract just the Linear A forms from the glossary file."""
    keys: list[str] = []
    in_table = False
    for line in raw.splitlines():
        if "TIER:" in line:
            in_table = True
            continue
        if in_table:
            if line.startswith("=") or "GLOSSARY SUMMARY" in line:
                in_table = False
                continue
            parts = re.split(r"\s{2,}", line.rstrip(), maxsplit=2)
            if len(parts) == 3 and parts[0].strip() and not parts[0].startswith("Form") and not parts[0].startswith("-"):
                keys.append(parts[0].strip())
    return keys


def _part_divider_md(label: str, title: str, blurb: str) -> str:
    """Render a 'Part N' divider that is BOTH:
       - styled as a centred page-break divider in HTML, AND
       - registered as a top-level (H1) entry in the TOC, by including
         a heading inside the divider.
    """
    safe_label = html.escape(label)
    safe_title = html.escape(title)
    safe_blurb = html.escape(blurb)
    slug = _slug(f"{label} {title}")
    return (
        f'\n\n<div class="part-divider">\n'
        f'  <div class="part-label">{safe_label}</div>\n'
        f'  <h1 class="part-title-heading" id="{slug}">{safe_title}</h1>\n'
        f'  <div class="part-blurb">{safe_blurb}</div>\n'
        f'</div>\n\n'
    )


def assemble_markdown() -> tuple[str, list[str]]:
    """Build the master REPORT.md content and return (md, glossary_keys)."""

    parts: list[str] = []

    # Front matter (markdown only - HTML wraps separately)
    parts.append(f"# {REPORT_TITLE}\n")
    parts.append(f"*{REPORT_SUBTITLE}*\n")
    parts.append(f"**{REPORT_AUTHOR}**  ")
    parts.append(f"{REPORT_AFFIL}  ")
    parts.append(f"{REPORT_DATE}\n")
    parts.append("\n## Abstract\n")
    parts.append(ABSTRACT)
    parts.append(f"\n**Keywords:** {KEYWORDS}\n")
    parts.append("\n---\n")

    # Executive summary
    parts.append(_part_divider_md("Executive summary",
                                  "What the evidence supports",
                                  "A one-page calibrated headline."))
    parts.append("\n## Executive summary\n")
    parts.append(_executive_summary_md())
    parts.append("\n")
    parts.append(_crossref_note("Part II for full findings, Part V for "
                                "calibrated conclusions, Appendix B for the "
                                "scorecard"))

    # PART I - Project overview
    parts.append(_part_divider_md(
        "Part I", "Project overview",
        "Repository orientation, scope, and reading guide."))
    readme = _read_text(SRC_README)
    parts.append(_section_md("Project overview (README)",
                             _shift_md_headings(readme, 1), level=1))
    parts.append(_crossref_note(
        "Part II (Findings) and Part V (Calibrated conclusions) for the "
        "scientific synthesis; Appendix C (Master analysis index) for the "
        "full catalogue of 110+ analyses."))

    # PART II - Findings
    parts.append(_part_divider_md(
        "Part II", "Findings",
        "Calibrated findings across 110+ computational analyses, "
        "Rounds 1-28."))
    findings = _read_text(SRC_FINDINGS)
    parts.append(_shift_md_headings(findings, 1))
    parts.append(_crossref_note(
        "Part III (White paper) for the full publication-grade synthesis; "
        "Appendix B for the hypothesis scorecard."))

    # PART III - White paper
    parts.append(_part_divider_md(
        "Part III", "White paper",
        "Publication-grade synthesis of the project (Round 26 edition)."))
    white = _read_text(SRC_WHITE)
    parts.append(_shift_md_headings(white, 1))
    parts.append(_crossref_note(
        "Appendix D (Bibliography) for full citations referenced in this "
        "Part."))

    # PART IV - Grammar
    parts.append(_part_divider_md(
        "Part IV", "Minoan grammar",
        "Reconstructed grammar of the Minoan language as written in "
        "Linear A."))
    grammar = _read_text(SRC_GRAMMAR)
    parts.append(_shift_md_headings(grammar, 1))
    parts.append(_crossref_note(
        "Appendix A (Comprehensive glossary) for the lexicon backing this "
        "grammar."))

    # PART V - Calibrated conclusions
    parts.append(_part_divider_md(
        "Part V", "Calibrated conclusions",
        "Where the evidence stands as of Round 28 (May 2026)."))
    concl = _read_text(SRC_CONCLUSIONS)
    parts.append(_shift_md_headings(concl, 1))

    # PART VI - Project timeline (28 rounds)
    parts.append(_part_divider_md(
        "Part VI", "Project timeline",
        "The twenty-eight rounds: from corpus setup to final calibration."))
    parts.append("\n## Twenty-eight rounds\n")
    parts.append(_timeline_md())
    parts.append(_crossref_note(
        "Appendix C (Master analysis index) for per-round script "
        "inventories."))

    # APPENDIX A - Comprehensive glossary
    parts.append(_part_divider_md(
        "Appendix A", "Comprehensive glossary",
        "The 71-entry Minoan glossary (~65% corpus coverage)."))
    glossary_raw = _read_text(SRC_GLOSSARY)
    parts.append("\n## Appendix A. Comprehensive glossary\n")
    parts.append(_glossary_md_from_results(glossary_raw))

    # APPENDIX B - Sign frequencies and scorecard
    parts.append(_part_divider_md(
        "Appendix B", "Sign frequencies and hypothesis scorecard",
        "Corpus statistics, top-20 sign frequencies, and the calibrated "
        "scorecard."))
    parts.append("\n## Appendix B. Sign frequencies, corpus stats, scorecard\n")
    parts.append("\n### B.1 Corpus statistics\n")
    parts.append(_stats_md())
    parts.append("\n### B.2 Top-20 sign frequencies\n")
    parts.append(_signs_md())
    parts.append("\n### B.3 Hypothesis scorecard (Round 28)\n")
    parts.append(_scorecard_md())

    # APPENDIX C - Master analysis index
    parts.append(_part_divider_md(
        "Appendix C", "Master analysis index",
        "The full catalogue of 110+ Python analyses backing the report."))
    mindex = _read_text(SRC_MASTER_INDEX)
    parts.append(_shift_md_headings(mindex, 1))

    # APPENDIX D - Bibliography
    parts.append(_part_divider_md(
        "Appendix D", "Bibliography",
        "Selected primary references; full annotated bibliography is at "
        "bibliography_complete.md."))
    parts.append("\n## Appendix D. Bibliography\n")
    parts.append(_bibliography_md())

    # Footnote-style end note
    parts.append("\n\n---\n\n")
    parts.append("*This consolidated report was generated by "
                 "`analysis/build_report_pdf.py` from the live project "
                 "documents. Run the script again after any update to "
                 "FINDINGS.md, WHITE_PAPER.md, MINOAN_GRAMMAR.md, "
                 "CONCLUSIONS.md, MASTER_INDEX.md, or "
                 "comprehensive_glossary_results.txt to refresh the "
                 "report.*\n")

    md = "\n".join(parts)
    glossary_keys = _glossary_keys_from_results(glossary_raw)
    return md, glossary_keys


# ---------------------------------------------------------------------------
# PDF generation (best effort)
# ---------------------------------------------------------------------------

def try_make_pdf(html_path: Path, pdf_path: Path) -> tuple[bool, str]:
    """Try every available backend in order. Return (success, message)."""
    # 1. weasyprint
    try:
        import weasyprint  # type: ignore[import-not-found]
        weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return True, f"PDF built via weasyprint ({weasyprint.__version__})"
    except Exception as exc:  # noqa: BLE001
        weasy_err = f"weasyprint: {exc}"

    # 2. pandoc (markdown -> pdf via xelatex if installed)
    pandoc = shutil.which("pandoc")
    if pandoc:
        md_path = OUT_MD
        cmd = [pandoc, str(md_path), "-o", str(pdf_path),
               "--pdf-engine=xelatex", "--toc", "--toc-depth=3",
               "--variable=geometry:a4paper,margin=2.2cm"]
        try:
            r = subprocess.run(
                cmd, check=False, capture_output=True, text=True, timeout=300)
            if r.returncode == 0 and pdf_path.exists():
                return True, f"PDF built via pandoc ({pandoc})"
            err = (r.stderr or r.stdout or "").strip().splitlines()[-3:]
            pandoc_err = "pandoc: " + " | ".join(err)
        except Exception as exc:  # noqa: BLE001
            pandoc_err = f"pandoc: {exc}"
    else:
        pandoc_err = "pandoc: not on PATH"

    # 3. wkhtmltopdf
    wkhtml = shutil.which("wkhtmltopdf")
    if wkhtml:
        try:
            r = subprocess.run(
                [wkhtml, "-q", str(html_path), str(pdf_path)],
                check=False, capture_output=True, text=True, timeout=300)
            if r.returncode == 0 and pdf_path.exists():
                return True, f"PDF built via wkhtmltopdf ({wkhtml})"
            wk_err = "wkhtmltopdf: " + (r.stderr or r.stdout).strip().splitlines()[-1:][0]
        except Exception as exc:  # noqa: BLE001
            wk_err = f"wkhtmltopdf: {exc}"
    else:
        wk_err = "wkhtmltopdf: not on PATH"

    return False, " | ".join([weasy_err, pandoc_err, wk_err])


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    print(f"[build_report_pdf] writing report from sources at {PROJECT_ROOT}")
    md, glossary_keys = assemble_markdown()

    OUT_MD.write_text(md, encoding="utf-8")
    md_size = OUT_MD.stat().st_size
    md_lines = md.count("\n") + 1
    print(f"[build_report_pdf] wrote {OUT_MD} "
          f"({md_size:,} bytes, {md_lines:,} lines)")

    # markdown -> body html
    render = _make_md_renderer()
    print(f"[build_report_pdf] markdown renderer: {render._name}")  # type: ignore[attr-defined]
    body_html = render(md)

    # ensure heading ids and capture headings list for TOC + index
    body_html, headings = _ensure_heading_ids(body_html)
    toc_html = _build_toc_html([h for h in headings if h[0] <= 3])
    idx_html = _build_index_html(body_html, headings, glossary_keys)

    full_html = _wrap_html(toc_html, body_html, idx_html)
    OUT_HTML.write_text(full_html, encoding="utf-8")
    html_size = OUT_HTML.stat().st_size
    n_h1 = sum(1 for h in headings if h[0] == 1)
    n_h2 = sum(1 for h in headings if h[0] == 2)
    n_h3 = sum(1 for h in headings if h[0] == 3)
    print(f"[build_report_pdf] wrote {OUT_HTML} ({html_size:,} bytes, "
          f"{n_h1} H1, {n_h2} H2, {n_h3} H3 headings)")

    # PDF best effort
    pdf_ok, pdf_msg = try_make_pdf(OUT_HTML, OUT_PDF)
    pdf_size = OUT_PDF.stat().st_size if (pdf_ok and OUT_PDF.exists()) else 0
    print(f"[build_report_pdf] PDF: {'OK' if pdf_ok else 'skipped'} - {pdf_msg}")

    # Estimated page count (~ 350 words per A4 page of 11pt body text)
    word_count = len(re.findall(r"\b\w+\b", md))
    est_pages = max(1, round(word_count / 380))

    summary = textwrap.dedent(f"""
    Linear A consolidated report build summary
    ==========================================
    Built at: {_dt.datetime.now().isoformat(timespec='seconds')}

    Sources read
    ------------
      README.md                             {SRC_README}
      FINDINGS.md                           {SRC_FINDINGS}
      WHITE_PAPER.md                        {SRC_WHITE}
      analysis/MINOAN_GRAMMAR.md            {SRC_GRAMMAR}
      analysis/comprehensive_glossary_results.txt
                                            {SRC_GLOSSARY}
      analysis/CONCLUSIONS.md               {SRC_CONCLUSIONS}
      analysis/MASTER_INDEX.md              {SRC_MASTER_INDEX}

    Outputs written
    ---------------
      {OUT_MD}
        {md_size:,} bytes, {md_lines:,} lines, {word_count:,} words
        Estimated pages at 11pt body ~ {est_pages}

      {OUT_HTML}
        {html_size:,} bytes
        H1 headings: {n_h1}
        H2 headings: {n_h2}
        H3 headings: {n_h3}
        Renderer: {render._name}

      {OUT_PDF}
        {'built (' + str(pdf_size) + ' bytes)' if pdf_ok else 'skipped'}
        backend: {pdf_msg}

    Structure
    ---------
      Title page + abstract
      Table of contents
      Executive summary
      Part I    - Project overview (README)
      Part II   - Findings (FINDINGS.md)
      Part III  - White paper (WHITE_PAPER.md)
      Part IV   - Minoan grammar (MINOAN_GRAMMAR.md)
      Part V    - Calibrated conclusions (CONCLUSIONS.md)
      Part VI   - Project timeline (28 rounds, hard-coded narrative)
      Appendix A - Comprehensive glossary (parsed from glossary results)
      Appendix B - Sign frequencies and hypothesis scorecard
      Appendix C - Master analysis index (MASTER_INDEX.md)
      Appendix D - Bibliography
      Index (auto-generated)

    How to produce a PDF if none was built
    --------------------------------------
      Open {OUT_HTML} in any modern browser and use Print -> Save as PDF.
      The print stylesheet (@page rules) emits A4 with 22mm/18mm margins
      and "page X / Y" footers.

    Re-run
    ------
      source /d/PyEnv/312/Scripts/activate
      python {Path(__file__).resolve()}
    """).strip()
    OUT_RESULTS.write_text(summary + "\n", encoding="utf-8")
    print(f"[build_report_pdf] wrote {OUT_RESULTS}")
    print("[build_report_pdf] done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
