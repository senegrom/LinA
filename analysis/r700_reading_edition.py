"""
R700 -- READING EDITION (EDITION 5, SEPTEMBER 2026): A BEST-EFFORT PROSE TRANSLATION OF THE CORPUS
===================================================================================================

What this generates. `CORPUS_TRANSLATION_2026_09.md`: for every one of the
1,721 inscriptions, a plain-English *reading* composed from the programme's
evidence-tiered rendering (edition 4, `CORPUS_TRANSLATION.md`, r573 + r653),
followed by that tagged rendering as apparatus and by the annotation layers
added since (R687-R699). It is a generated surface over frozen, hash-recorded
inputs; it never edits edition 4 or the R573 control, and it can be rerun.

What "translation" means here. Linear A is not deciphered. What the programme
can read is the FUNCTION of the documents: numerals (exactly), commodity
logograms (by depiction, through Linear B), the ledger operators KU-RO /
PO-TO-KU-RO / KI-RO (by arithmetic), five toponym anchors, the divine title
JA-SA-SA-RA-ME (title status only), and the slot structure of the libation
formula (r462). Words are rendered as names for their form (r490) and then for
their place (r573; corrected in edition 5.5, r747), not because any is read.
Everything else is carried as written and marked opaque. The prose says things
like "the entry headed by RE-ZA carries 5 1/2" and never "Reza gives five and
a half jars of wine".

What is new in edition 5 (the September 2026 reevaluation):
  * the negative reading batteries are relabelled UNTESTED at two syllables
    (R688), so short-word glosses stay absent as *unsupported*, not as *refuted*;
    the long-word no-matches (JA-SA-SA-RA-ME != Asherah, KU-NI-SU != ko-no-so)
    stand;
  * name-slot words whose initial two-sign element occurs in Linear B only in
    names carry a dagger (R692; the set-level excess over LB common words and
    over a cross-fitted phonotactic null is R701's, calibrated by R704's (and R748's)
    planted-layer control and positional null; R693's control was defective
    and is superseded; descriptive per word);
  * the eight name-slot words that open a Linear B name at stem level carry a
    double dagger with the Linear B word (R696; no measure of chance: R750);
  * the word-final alternants (KI-RO / KI-RA / KI-RU ...) are rendered as
    distinct words, because Linear A shows none of Linear B's inflectional
    signature (R690, R692 Q6);
  * no numbered sign receives a value: two routes to one are closed with
    controls (R669, R697); the third (R691), first judged with a wrong null,
    fails its control with the right one as well (R750, R752).

Standard library only; deterministic; idempotent.
"""
from __future__ import annotations

import ast
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITION4 = ROOT / "CORPUS_TRANSLATION.md"
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
R573 = ROOT / "analysis" / "r573_corpus_translation_v3.py"
R693_TSV = ROOT / "reports" / "r693" / "shared_formants.tsv"
R696_TSV = ROOT / "reports" / "r696" / "stem_equations.tsv"
R708_JSON = ROOT / "reports" / "r708" / "collation.json"
R709_JSON = ROOT / "reports" / "r709" / "plate_collation_errata.json"
OUT_MD = ROOT / "CORPUS_TRANSLATION_2026_09.md"
OUT_DIR = ROOT / "reports" / "r700"
OUT_JSON = OUT_DIR / "reading_edition_ledger.json"
OUT_RESULTS = ROOT / "analysis" / "r700_reading_edition_results.txt"

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ----------------------------------------------------------------------------
# canonical tables, extracted from the r573 source without importing it
# ----------------------------------------------------------------------------

def r573_tables():
    tree = ast.parse(R573.read_text(encoding="utf-8"))
    wanted = {"OPERATOR_GLOSS", "TOPONYM_GLOSS", "COMM_GLOSS", "GENRE_DESC", "SLOT_NAME"}
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in wanted:
                try:
                    out[name] = ast.literal_eval(node.value)
                except (ValueError, SyntaxError):
                    pass
    missing = wanted - set(out)
    if missing:
        raise RuntimeError(f"r573 tables not found: {missing}")
    return out


# ----------------------------------------------------------------------------
# edition-4 parser
# ----------------------------------------------------------------------------

def parse_edition4(text: str):
    records = collections.OrderedDict()
    cur = None
    in_code = False
    for line in text.splitlines():
        if line.startswith("### "):
            cur = line[4:].strip()
            records[cur] = {"header": "", "bullets": [], "lines": []}
            in_code = False
            continue
        if cur is None:
            continue
        rec = records[cur]
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            if "│" in line:
                num, _, content = line.partition("│")
                rec["lines"].append((num.strip(), content.strip()))
            continue
        if line.startswith("**") and not rec["header"]:
            rec["header"] = line.strip("* ").strip()
        elif line.startswith("- "):
            rec["bullets"].append(line[2:].strip())
    return records


# ----------------------------------------------------------------------------
# tag tokenizer for edition-4 lines
# ----------------------------------------------------------------------------

BRACKETS = {"{": "}", "[[": "]]", "⟨": "⟩", "«": "»", "‹": "›", "<": ">"}


def tokenize(content: str):
    """Split an edition-4 line into bracketed units and bare tokens."""
    toks = []
    i = 0
    n = len(content)
    while i < n:
        ch = content[i]
        if ch.isspace():
            i += 1
            continue
        if content.startswith("[[", i):
            j = content.find("]]", i + 2)
            j = n if j < 0 else j + 2
            toks.append(content[i:j])
            i = j
            continue
        if ch in "{⟨«‹<":
            close = BRACKETS[ch]
            depth = 0
            j = i
            while j < n:
                if content[j] == ch:
                    depth += 1
                elif content[j] == close:
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            toks.append(content[i:j + 1])
            i = j + 1
            continue
        j = i
        while j < n and not content[j].isspace():
            if content[j] == "{":  # in-token adjunct brace, e.g. PERSONNEL{gang-total +KA | r513}
                k = content.find("}", j)
                j = n if k < 0 else k + 1
                continue
            j += 1
        toks.append(content[i:j])
        i = j
    return toks


SLOT_PROSE = {
    "S1": "invocation-word", "S2": "place/dedicand-word", "S3": "divine-title / vocative",
    "S4": "predicate-word", "S5": "petition-word", "S6": "closing-word", "S7": "extended close",
}
LABEL_PROSE = {
    "PN": "name", "PN?": "name?", "PN dedicant?": "dedicant name?",
    "WHO-tag": "identity tag", "WHO-tag°": "identity tag, unvalidated", "WHAT-label": "object label",
    "WHAT-label°": "object label, unvalidated", "disbursement-header": "disbursement header",
    "measure-unit": "measure unit", "measure-unit(prob.)": "measure unit, probable", "head-count": "head-count unit",
    "classifier": "classifier", "count-unit": "count unit", "count-unit; lead-entry": "count unit, lead entry",
    "label-sign": "label sign", "livestock-class": "livestock class", "vessel-class": "vessel class",
    "vessel-class head": "vessel-class head", "muster-category head": "muster-category head",
    "commodity-class*": "commodity-class word", "commodity-class**": "commodity-class word",
    "gang-total +KA": "gang total", "header": "header word",
}


def prose_token(tok: str, tables: dict, dagger: dict, ddagger: dict, stats: collections.Counter) -> str:
    op = tables["OPERATOR_GLOSS"]
    comm_values = set(tables["COMM_GLOSS"].values())
    if tok.startswith("[[") and tok.endswith("]]"):
        stats["opaque"] += 1
        return f"{tok[2:-2]} (opaque)"
    if tok.startswith("⟨") and tok.endswith("⟩"):
        inner = tok[1:-1]
        label, _, word = inner.partition(":")
        word = word.strip()
        label = label.strip()
        m = re.match(r"(S\d)", label)
        if m:
            stats["libation_slot"] += 1
            return f"[{SLOT_PROSE.get(m.group(1), label)}] {word}"
        stats["divine_title"] += 1
        return f"[{label}] {word}"
    if tok.startswith("«") and tok.endswith("»"):
        inner = tok[1:-1]
        label, _, word = inner.partition(":")
        stats["toponym"] += 1
        return f"{word.strip()} ({label.strip()})"
    if tok.startswith("{") and tok.endswith("}"):
        inner = tok[1:-1]
        inner = re.sub(r"\s*\|\s*r\d+[^}]*$", "", inner)
        label, sep, word = inner.partition(":")
        label = label.strip()
        word = word.strip()
        prose_label = LABEL_PROSE.get(label, label.replace("-", " "))
        if label == "disbursement-header":
            stats["header_word"] += 1
            return "SA-RA2 (account-category heading; r506 reads it as disbursement, direction unresolved)"
        if label == "header" and word.startswith("toponym-or-operator"):
            stats["header_word"] += 1
            return "A-DU (header word: place-name or operator, unresolved; r544)"
        if not sep:
            return f"({prose_label})"
        if label.startswith("PN"):
            stats["name"] += 1
            marks = ""
            if word in dagger:
                marks += "†"
                stats["dagger"] += 1
            if word in ddagger:
                marks += "‡"
                stats["ddagger"] += 1
            return f"{word}{marks} ({prose_label})"
        return f"{word} ({prose_label})"
    if tok in op.values():
        stats["operator"] += 1
        return {"TOTAL": "TOTAL", "GRAND-TOTAL": "GRAND TOTAL", "OWED/DEFICIT": "OWED/DEFICIT"}.get(tok, tok)
    base = re.match(r"([A-Z/]+(?:\([a-z]\))?)(.*)$", tok)
    if base and base.group(1) in comm_values:
        stats["commodity"] += 1
        rest = base.group(2)
        if rest.startswith("{") and rest.endswith("}"):
            adjunct = re.sub(r"\s*\|\s*r\d+[^}]*$", "", rest[1:-1]).strip().replace("-", " ")
            return f"{base.group(1).lower()} ({adjunct})"
        return base.group(1).lower() + rest
    if re.match(r"^\d", tok) or re.match(r"^[~≈]?\d", tok) or "/" in tok and re.search(r"\d", tok):
        stats["numeral"] += 1
        return tok
    return tok


def closure_sentence(bullets):
    for b in bullets:
        if b.startswith("Closure"):
            body = b.split(":", 1)[1].strip() if ":" in b else b
            return "Arithmetic: " + body.replace(" — ", ": ").replace("KU-RO", "total (KU-RO)")
    return ""


def summary_bullet(bullets):
    for b in bullets:
        if b.startswith("Summary:"):
            return b[len("Summary:"):].strip()
    return ""


def genre_of(header: str):
    m = re.search(r"genre: ([A-Z_]+)", header)
    return m.group(1) if m else ""


def commodities_of(summary: str):
    m = re.search(r"commodities: ([A-Z+()a-z/]+)", summary)
    if not m:
        return []
    return [c.strip().lower() for c in m.group(1).split("+") if c.strip()]


def lead_sentence(genre: str, tables: dict, summary: str, n_lines: int) -> str:
    desc = tables["GENRE_DESC"].get(genre, genre.lower().replace("_", " ") if genre else "inscription")
    comms = commodities_of(summary)
    s = desc[0].upper() + desc[1:]
    if comms:
        s += " concerning " + ", ".join(comms)
    if n_lines > 1:
        s += f" ({n_lines} lines)"
    return s + "."


def render_record(rid: str, rec: dict, tables: dict, dagger: dict, ddagger: dict, meta: dict, stats: collections.Counter):
    genre = genre_of(rec["header"])
    summary = summary_bullet(rec["bullets"])
    lines_prose = []
    comm_values = set(tables["COMM_GLOSS"].values())
    for num, content in rec["lines"]:
        toks = tokenize(content)
        words = [prose_token(t, tables, dagger, ddagger, stats) for t in toks]
        # Astra A01: a name-slot word standing between a commodity sign and its quantity
        # (COM [·] WORD NUM) may be a commodity qualifier rather than a name -- hedge the label.
        for k, t in enumerate(toks):
            if not t.startswith("{PN"):
                continue
            prev = [x for x in toks[:k] if x != "·"]
            nxt = toks[k + 1] if k + 1 < len(toks) else ""
            prev_base = re.match(r"([A-Z/]+(?:\([a-z]\))?)", prev[-1]).group(1) if prev and re.match(r"[A-Z/]", prev[-1]) else ""
            if prev and prev_base in comm_values and re.match(r"^\d", nxt):
                words[k] = words[k].replace("(name)", "(name-slot word after the commodity sign: name or commodity qualifier)")
                stats["commodity_qualifier_hedge"] += 1
                meta.setdefault("qualifier_hedges", []).append((rid, num, t[1:-1].partition(":")[2].strip()))
        lines_prose.append((num, " ".join(words).replace(" ·", " ·")))
    lead = lead_sentence(genre, tables, summary, len(rec["lines"]))
    closure = closure_sentence(rec["bullets"])
    out = [f"### {rid}", f"**{rec['header']}**", ""]
    out.append(f"**Reading.** {lead}")
    if len(lines_prose) == 1:
        out.append(f"> {lines_prose[0][1]}")
    else:
        for num, p in lines_prose:
            out.append(f"> {num}. {p}")
    if closure:
        out.append(f"> *{closure}*")
    notes = []
    for num, content in rec["lines"]:
        for t in tokenize(content):
            if t.startswith("{PN"):
                word = t[1:-1].partition(":")[2].strip()
                if word in ddagger:
                    notes.append(f"‡ {word} opens the Linear B name {ddagger[word]} at stem level (R696: one of 8 such matches; not an identification)")
    for n in meta.get("collation_notes", {}).get(rid, []):
        notes.append(n)
        stats["collation_note"] += 1
    if notes:
        out.append("")
        out.extend(f"- {n}" for n in dict.fromkeys(notes))
    src = [b for b in rec["bullets"] if b.startswith("Source status")]
    if src:
        out.append("")
        out.extend(f"- {b}" for b in src)
    out.append("")
    out.append("<details><summary>Apparatus: edition-4 evidence-tier rendering (r573/r653)</summary>")
    out.append("")
    out.append("```")
    for num, content in rec["lines"]:
        out.append(f"{num:>4} │ {content}")
    out.append("```")
    out.append("</details>")
    out.append("")
    return out, {"genre": genre, "lines": len(rec["lines"])}


HEADER = """# CORPUS TRANSLATION — Reading Edition (Edition 5, September 2026)

**Generated by `analysis/r700_reading_edition.py` from edition 4 (`CORPUS_TRANSLATION.md`, r573 + r653), the corpus, and the R693/R696 onomastic tables. Do not edit by hand; rerun r700. Edition 4 and the frozen R573 control are untouched.**

## Read this first

**What this is.** A plain-English *reading* of all {n_records} Linear A inscriptions, one paragraph each, composed from the programme's evidence-tiered rendering. Linear A is not deciphered. What can be read is the **function** of each document: numerals (exactly; fractions where pinned), commodity logograms (by depiction, through Linear B), the ledger operators KU-RO *total* and PO-TO-KU-RO *grand total* (by arithmetic: 61.5% of the testable totals close within one unit, and 42% close exactly, r459/r527), KI-RO *owed, deficit* (the usual reading; the sums do not decide it, r750), five toponym anchors, the divine title JA-SA-SA-RA-ME (its status as a title, not its meaning), and the six-slot structure of the libation formula (r462). Words are marked *(name)* in two steps. The first looks at their form alone: two or more ordinary signs, on none of the lists of operators, places and formula words (r490). The second looks at their place (at the head of a counted line, directly before a quantity, or in a document classed as a list of names or a personal sealing, which goes by the same form) or asks whether the word occurs at least twice; the others are marked *(name?)*. In a counted line something is entered under the word. Whether it names a person, a place or a thing the mark does not show (r747), and none of these words is read. The *order* of an entry is well attested (r485: 296 of 298 held-out entries predicted, against 293 by the majority order; most of that is the number coming last, r747). Everything else is carried as written and marked *opaque*.

**How to read a line.** "RE-ZA (name) 5 1/2" means: *the entry headed by the name-shaped word RE-ZA carries the quantity 5 1/2 of the heading commodity*. "TOTAL 130 1/2" is the scribe's own KU-RO line, and the italic arithmetic note says whether the entries add up to it. A libation line reads slot by slot — "[invocation-word] A-TA-I-*301-WA-JA · [place/dedicand-word] JA-DI-KI-TU …" — because the *order* of the formula is secure and the *meaning* of its words is not.

**What changed in edition 5 (the September 2026 reevaluation, R687–R699).**
- The negative reading batteries were found to have no power for two-syllable words (R688), so short-word glosses are absent as *unsupported*, not as *refuted*; the long-word no-matches (JA-SA-SA-RA-ME ≠ Asherah; KU-NI-SU ≠ ko-no-so) stand.
- **†** marks a name-slot word whose initial two-sign element occurs in Linear B **only in names** (R692). As a set, Linear A name-slot initials recur among Linear B name initials more than among Linear B common-word initials, and more than cross-fitted and positional Linear A phonotactic models produce (R701, R704; as calibrated by R748 the largest p is 0.009 on the current corpus, where R704's label stands, and 0.025 on the baseline, where its rule gives INDETERMINATE; the 0.001 of earlier editions was too small; R693's earlier control was defective and is superseded). The common words of 92 other languages, written in Linear B's spelling, do not lean to Linear B's names in this way (R748). Whether their names would is not known, wrong spellings work towards that result, and Greek words did not lean to Linear B's common words as they should have. A planted-layer positive control shows that the test detects a layer of Linear B name initials (a quarter in 63 to 65 of 100 cases, R748) and never mistakes a layer of common-word initials for one (R704). On the current corpus the sharing equals a planted layer of about a quarter of the name-slot initials (0.24; on the baseline 0.20, range 0.10–0.30). It sits in the part of the Linear B onomasticon that Greek words lack: against size-matched sets, Linear A initials favour Linear B names over Greek words about four times as strongly as Greek names themselves do (+0.110 vs +0.027). Whether the shared layer passed from one script's world to the other or goes back to an older common stratum is not decided. Per word the mark is descriptive; no name is identified and nothing follows for affiliation.
- **‡** marks the eight name-slot words that open a Linear B name at stem level (R696), five of them whole. Listed for completeness, never an equation; how many such matches chance gives has to be measured again (R750).
- Word-final alternants (KI-RO / KI-RA / KI-RU; A-DA / A-DE / A-DU) stay distinct words: Linear A alternates final vowels at Linear B's rate but shows none of Linear B's inflectional signature (R687, R690, R692 Q6), and the contrast holds names against names: Greek names carry the signature even at Linear A's sample size, while Linear A's name-slot words do not (R706).
- No numbered sign receives a value. Two routes to one are closed with positive controls (context R669; Linear B name gap-filling R697). The third, the partners of alternation (R691), had been judged with a null that cannot occur (R750); with the right one its control on Linear B fails as well (R752).

**Edition 5.1 (after the Astra review, 2026-09-06).** Three changes of form, none of value: the one name-slot word that stands between a commodity sign and its quantity (HT88, `FIGS · KI-KI-NA 7`) is labelled *name or commodity qualifier*, because the classifier's slot label cannot exclude a commodity designation there (the *keikyne* comparison in the literature is a hypothesis this edition does not render); SA-RA2 is labelled an *account-category heading* rather than a disbursement, since no directional cue has been tested; and the † text above states R701's status. The MA-RU words stay name-slot words, never wool vocabulary; HT31's *815-family labels stay vessel-class heads with their counts, never "cups".

**Edition 5.2 (2026-09-23).** Two changes of form, none of value. The † text above states R704's calibration of the onomastic link (a planted-layer positive control, a positional phonotactic null and a size-matched Greek reference). The note on word-final alternants now says that the contrast holds names against names (R706). No reading changes. A full reading of the corpus (R703) registered one candidate apparatus note, QA-RA₂-WA (HT 86) as a possible spelling of QE-RA₂-U (HT 95). It is withheld until HT 95b's damaged second line is collated.

**Edition 5.3 (2026-09-23).** Collation notes, none of value (R708). HT 95b's damaged second line was checked against the printed edition (GORILA I 154–155). It holds a single hardly legible sign without a quantity, not QA-RA₂-WA, so the registered falsifier of the QA-RA₂-WA / QE-RA₂-U lead did not fire. The lead now appears as a note on HT 86a and HT 95a. The same pages show two errors in the digital transcription, noted where they occur. The word divider in HT 95b's damaged line is an artefact of GORILA's one-illegible-sign notation. HT 86b is an erased first draft of HT 86a's opening, not an independent text. The tagged apparatus below each reading is edition 4, unchanged.

**Edition 5.4 (2026-09-24).** Collation notes, none of value (R709). The digital transcription turns an illegible sign printed in square brackets into lacuna, word divider, lacuna. The divider is not in the source, and the words on either side of it may be one damaged word. This happens 69 times in 57 inscriptions, each noted where it occurs. Seven cases, covering every kind, were checked on GORILA's pages and all seven confirm it: KH 11 prints A-DU-[·]-ZA where the transcription has A-DU · ZA, and PK 1 prints SI-[·]-NE-TI where it has SI · NE-TI. Five more inscriptions carry signs printed between erasure brackets as live text: HT 115a, ARKH 1b, ARKH 3a, ZA 21b and ZA Wc 2, whose text the transcription also duplicates. Two sign labels contradict the stored glyph: *904 is A319 and *560 is A559. No reading changes. The tagged apparatus below each reading is edition 4, unchanged.

**Edition 5.5 (2026-12-22).** Two sentences of this preface are corrected (R747): what share of the totals closes exactly, and how words come to be marked as names. No reading changes.

**Edition 5.6 (2026-12-22).** The † text above has the calibrated p-values and the control with other languages (R748). No reading changes.

**Edition 5.7 (2026-12-22).** The line on calibration has the project's new headline; *owed* for KI-RO is given as the usual reading, which the sums do not decide; and the route to values by the partners of alternation is no longer called closed. The false-discovery rate that earlier editions gave with ‡ is taken out: it came from made-up words that copy the beginnings of the tested ones (R750). No reading changes.

**Edition 5.8 (2026-12-22).** The sentence on the third route to sign values has R752's result. No reading changes.

**Coverage.** {coverage}

**Symbols.** `(opaque)` no value and no recovered function · `‹dmg›`, `<…>`, `…` damage and lacunae as in edition 4 · `·` the scribe's word divider · `~1/4?`, `JE[ed.3/4?]` weakly pinned or editorial fraction values (r507/r521). The tagged edition-4 line is kept under each reading as *apparatus*.

**Calibration in one line.** {calibration}

---
"""


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tables = r573_tables()
    ed4 = parse_edition4(EDITION4.read_text(encoding="utf-8"))
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    dagger = {}
    with R693_TSV.open(encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            element, in_non, la_words, _ = line.rstrip("\n").split("\t")
            if in_non == "0":
                for wd in la_words.split():
                    dagger[wd] = element
    ddagger = {}
    with R696_TSV.open(encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            la_word, lb_name, lcp, kind, _, _ = line.rstrip("\n").split("\t")
            ddagger.setdefault(la_word, lb_name.lower())
    w("=" * 78)
    w("R700 -- READING EDITION (EDITION 5, SEPTEMBER 2026)")
    w("=" * 78)
    w()
    w(f"edition-4 records parsed={len(ed4)}; corpus records={len(corpus)}; dagger words={len(dagger)}; double-dagger words={len(ddagger)}")
    missing = [k for k in corpus if k not in ed4]
    extra = [k for k in ed4 if k not in corpus]
    w(f"records in corpus but not edition 4: {len(missing)} {missing[:5]}; in edition 4 but not corpus: {len(extra)} {extra[:5]}")
    stats = collections.Counter()
    body = []
    ledger = {}
    genre_counts = collections.Counter()
    closure_counts = collections.Counter()
    current_site = None
    notes708 = json.loads(R708_JSON.read_text(encoding="utf-8"))["edition_notes"]
    notes709 = json.loads(R709_JSON.read_text(encoding="utf-8"))["edition_notes"]
    meta = {"collation_notes": {k: list(notes708.get(k, [])) + list(notes709.get(k, []))
                                for k in sorted(set(notes708) | set(notes709))}}
    for rid, rec in ed4.items():
        site = rec["header"].split("·")[0].strip() if rec["header"] else ""
        if site != current_site:
            current_site = site
            body.append(f"## {site}")
            body.append("")
        block, info = render_record(rid, rec, tables, dagger, ddagger, meta, stats)
        body.extend(block)
        ledger[rid] = info
        genre_counts[info["genre"]] += 1
        for b in rec["bullets"]:
            if b.startswith("Closure"):
                body_text = b.split(":", 1)[1].strip() if ":" in b else b
                if body_text.startswith("CLOSES"):
                    closure_counts["CLOSES"] += 1
                elif body_text.startswith("NEAR-MISS"):
                    closure_counts["NEAR-MISS"] += 1
                elif body_text.lower().startswith("does not close"):
                    closure_counts["OPEN"] += 1
                elif body_text.lower().startswith("untestable"):
                    closure_counts["UNTESTABLE"] += 1
                else:
                    closure_counts["OTHER"] += 1
    coverage = (f"{len(ed4)} inscriptions; {stats['name']} name-slot renderings ({stats['dagger']} marked †, {stats['ddagger']} marked ‡); "
                f"{stats['operator']} operator lines; {stats['commodity']} commodity glosses; {stats['libation_slot']} libation-slot renderings; "
                f"{stats['opaque']} opaque tokens. Closure outcomes of KU-RO documents (r527): "
                + ", ".join(f"{k} {v}" for k, v in sorted(closure_counts.items(), key=lambda kv: -kv[1])) + ".")
    calibration = ("The accounts can be followed; most words cannot be read. About 16% of the lexical tokens carry a read value, most of them signs for goods "
                   "and people, and those collapse to roughly 28 meanings; the rest is put into a class or left unread. Nothing in this edition assigns a sound "
                   "value to a numbered sign, promotes a reading, or bears on language affiliation.")
    text = HEADER.format(n_records=len(ed4), coverage=coverage, calibration=calibration) + "\n".join(body)
    OUT_MD.write_text(text, encoding="utf-8", newline="\n")
    hashes = {"edition4": sha256(EDITION4), "corpus": sha256(CORPUS), "r573_source": sha256(R573),
              "r693_shared_formants": sha256(R693_TSV), "r696_stem_equations": sha256(R696_TSV),
              "r708_collation": sha256(R708_JSON), "r709_collation": sha256(R709_JSON)}
    w()
    w("RENDERING STATS")
    for k, v in sorted(stats.items()):
        w(f"  {k:<16} {v}")
    w("  genres: " + ", ".join(f"{k or 'NONE'} {v}" for k, v in genre_counts.most_common()))
    w("  closure: " + ", ".join(f"{k} {v}" for k, v in closure_counts.most_common()))
    w("  commodity-qualifier hedges (COM [·] name-slot word NUM): " + (", ".join(f"{r} line {n}: {wd}" for r, n, wd in meta.get("qualifier_hedges", [])) or "none"))
    w()
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w(f"Output: {OUT_MD.relative_to(ROOT).as_posix()} ({len(text.encode('utf-8'))} bytes); ledger: {OUT_JSON.relative_to(ROOT).as_posix()}")
    result = {"round": "r700", "records": len(ed4), "stats": dict(stats), "genres": dict(genre_counts), "closure": dict(closure_counts),
              "dagger_words": len(dagger), "double_dagger_words": len(ddagger), "output_bytes": len(text.encode("utf-8")),
              "edition": "5.8", "commodity_qualifier_hedges": meta.get("qualifier_hedges", []),
              "output_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "input_hashes": hashes, "ledger": ledger}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
