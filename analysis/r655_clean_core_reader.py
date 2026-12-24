"""R655 -- THE CLEAN-CORE READER: the corpus's whole linguistic frontier
          on one page.

r646 quality-typed the 210-token open-and-opaque residue and isolated a
CLEAN hard core of 93 tokens (~1.77% of everything written): open
(corpus-unrepeated), opaque (no recovered role), and sitting on neither a
source-contested document nor a damage-adjacent line.  These 93 tokens
are the ENTIRE remaining place in the corpus where genuinely new
linguistic content could hide -- everything else is formula, names,
numbers, recovered roles, contested transcriptions, or damage.

This round renders them as a single human-readable target list,
`CLEAN_CORE.md`: per token, the full ledger/pericope line it sits on
(so its administrative context is visible), its shape (sign count,
whether pure-syllabic or logogram/*NNN-bearing), its line position, and
its host record's genre/register.  Grouped by site, then record.

It is a READING TARGET LIST, not a set of readings: every token is
untranslated by construction (that is what OPAQUE means).  The value is
that the corpus's open problem is now enumerable on one page, each item
carrying everything the programme already knows about its shape and
context -- exactly what a future bilingual or find would need to attack.

Reproduction gate: the CLEAN set is read from reports/r646/
residue_tokens.tsv and its count is checked against r646's published 93.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: enumeration and shape description only; every token stays
OPAQUE -- no reading, gloss, role, or affiliation is asserted.

Since R757 (2026-12-24) the script also writes the note of corrections at
the head of the page (NOTE).  It had been put in by hand, so that every
new run took it out.  The page's title changed with it; the results file
and the report did not.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
RESIDUE = REPO / "reports/r646/residue_tokens.tsv"
OUT = REPO / "CLEAN_CORE.md"
OUT_RESULTS = REPO / "analysis/r655_clean_core_reader_results.txt"
OUT_JSON = REPO / "reports/r655/clean_core.json"

SEG_RE = re.compile(r"^[A-Z]{1,2}[₂₃₄]?$")
DAMAGE = "\U0001076b"
DIVIDERS = {"𐄁", "\U00010100", "\U00010101", "\U00010102"}
# r646's TSV renders editorial subscripts as ASCII digits (TA2); the
# corpus stream uses subscripts (TA₂).  Normalize both to ASCII for
# matching.
_SUBS = {"₂": "2", "₃": "3", "₄": "4"}


def norm(tok: str) -> str:
    for k, v in _SUBS.items():
        tok = tok.replace(k, v)
    return tok

SITE_ORDER = ["HT", "PH", "KH", "ZA", "REST"]
SITE_FULL = {"HT": "Haghia Triada", "PH": "Phaistos", "KH": "Khania",
             "ZA": "Zakros", "REST": "minor sites / off-island"}


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def lines_of(tw: list[str]) -> list[list[str]]:
    out, cur = [], []
    for t in tw:
        if t == "\n":
            out.append(cur)
            cur = []
        else:
            cur.append(t)
    out.append(cur)
    return out


NUM_GLYPH_RE = re.compile(r"[\U00010107-\U00010133]")   # Aegean numbers


def shape_class(tok: str) -> str:
    """One of: WORD-CANDIDATE (>=2 signs, all syllabic), ISOLATED-SIGN
    (one syllabic sign), STAR-BEARING (contains a *NNN uncatalogued
    sign), NUMERAL-BEARING (contains an Aegean number glyph), OTHER."""
    segs = tok.split("-")
    if any("*" in s for s in segs):
        return "STAR-BEARING"
    if any(NUM_GLYPH_RE.search(s) for s in segs):
        return "NUMERAL-BEARING"
    pure = all(SEG_RE.fullmatch(s) for s in segs)
    if pure:
        return "WORD-CANDIDATE" if len(segs) >= 2 else "ISOLATED-SIGN"
    return "OTHER"


SHAPE_LABEL = {
    "WORD-CANDIDATE": "multi-sign pure-syllabic word candidate",
    "ISOLATED-SIGN": "isolated syllabic sign",
    "STAR-BEARING": "contains an uncatalogued *NNN sign",
    "NUMERAL-BEARING": "numeral-glyph-bearing",
    "OTHER": "complex/other",
}


# What later rounds found wrong in this page; written at its head.
NOTE = [
    "> **What holds today is told in [`PAPER.md`](PAPER.md). This page is a "
    "record of August 2026, and five things in it are wrong (R656–R669, "
    "R747, R757):**",
    ">",
    "> 1. **\"occurs once — corpus-unrepeated\" is wrong.** R559's "
    "recurrence flag is frequency **≥ 3**, so \"open\" means *below the "
    "registered recurrence threshold*, not *hapax*. The 93 occurrences are "
    "**85 exact types**: 77 hapax and 8 of frequency 2. Seven of the eight "
    "had been counted as coming back on another object; five of these are "
    "left ([`CLEAN_CORE_RECURRENCE.md`](CLEAN_CORE_RECURRENCE.md)).",
    "> 2. **\"uncatalogued `*NNN` sign\" is wrong.** The signs are "
    "**unvalued, not uncatalogued**: r620 already codepoint-maps 48 of the "
    "55 sign IDs and 86 of 93 sign occurrences, so **77 of the 84 "
    "star-bearing tokens are fully mapped**; only seven singleton signs "
    "(`*347`, `*356`, `*357`, `*359`, `*360`, `*801`, `*809`) are true "
    "crosswalk gaps (r658, [`SIGN_PRIORITY.md`](SIGN_PRIORITY.md)).",
    "> 3. **Context and the sounds of Linear B do not unlock the list.** "
    "R667's target-masked role classifier fails its preregistered "
    "effect-size and per-class gates and abstains on all 93 occurrences. "
    "R669's frozen value procedure searches all 22 eligible numbered signs "
    "and promotes none. Only `*301` could have passed: the rule asks for "
    "support from 16 words, and the other 21 signs stand in 2 to 14 usable "
    "ones. For `*118` see [`STAR118_DOSSIER.md`](STAR118_DOSSIER.md).",
    "> 4. **\"The whole of where genuinely new linguistic content could "
    "still be hiding\" is wrong.** The coverage count that this page starts "
    "from gives every word in plain signs a function for its spelling "
    "alone, most of them as personal names. So 731 unread word types of the "
    "baseline corpus (930 tokens) were taken out beforehand, and that the "
    "frontier is \"barely lexical\" follows from it (R747).",
    "> 5. **\"Clean\" is wrong for twenty of them, and the text is the "
    "uncorrected one.** R646 looked for marks of damage in the "
    "transliteration only; in the corpus's own glyph field 20 of the 93 are "
    "marked as broken. In the corrected corpus (`data/corpus_current/`) 28 "
    "of the 93 no longer stand as clean, whole tokens: 14 are broken, two "
    "are gone, and twelve read otherwise (three of them only in the way the "
    "signs are joined). Among these are PR Za 1, whose `A-SA-SA-*802-ME` is "
    "`A-SA-SA-RA-ME`, a word of the libation formula, and GO Wc 3 and "
    "HT Zb 162, where a number had been taken for signs. Of the other 65 "
    "four stand beside a lost sign, so that 61 are whole (R757).",
    ">",
    "> The script writes this note with the page since R757 (2026-12-24). "
    "The text below it is R655's.",
]


def shape(tok: str) -> str:
    cls = shape_class(tok)
    n = len([s for s in tok.split("-") if s])
    return "%d-element, %s" % (n, SHAPE_LABEL[cls])


def line_position(line: list[str], tok: str) -> str:
    content = [t for t in line if t.strip() and t not in DIVIDERS]
    ncontent = [norm(t) for t in content]
    if norm(tok) not in ncontent:
        return "?"
    idx = ncontent.index(norm(tok))
    if idx == 0:
        return "line-initial"
    if idx == len(content) - 1:
        return "line-final"
    return "line-medial"


def render_line(line: list[str], target: str) -> str:
    parts = []
    nt = norm(target)
    for t in line:
        if norm(t) == nt:
            parts.append("**%s**" % t)
        elif t in DIVIDERS:
            parts.append("·")
        elif t == DAMAGE:
            parts.append("[dmg]")
        else:
            parts.append(t)
    return " ".join(parts).strip()


def main() -> None:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    rows = [r for r in load_tsv(RESIDUE) if r["class"] == "CLEAN"]
    if len(rows) != 93:
        raise SystemExit("ABORT: expected 93 CLEAN residue tokens per r646, "
                         "found %d." % len(rows))

    # enrich each token with its line context + shape
    items = []
    for r in rows:
        rec_id, tok = r["record"], r["type"]
        rec = data.get(rec_id) or {}
        tw = rec.get("transliteratedWords") or []
        lines = lines_of(tw)
        try:
            li = int(r["line"])
        except (TypeError, ValueError):
            li = None
        line = lines[li] if (li is not None and li < len(lines)) else []
        if norm(tok) not in [norm(t) for t in line]:
            line = next((L for L in lines
                         if norm(tok) in [norm(t) for t in L]), line)
        items.append({
            "token": tok, "record": rec_id, "site": r["site"],
            "support": rec.get("support") or "?",
            "period": rec.get("context") or "no period stamp",
            "shape": shape(tok),
            "shape_class": shape_class(tok),
            "position": line_position(line, tok) if line else "?",
            "context": render_line(line, tok) if line else "(context "
                       "unavailable)",
        })

    by_site = defaultdict(list)
    for it in items:
        by_site[it["site"]].append(it)
    for site in by_site:
        by_site[site].sort(key=lambda x: (x["record"], x["token"]))

    # shape tally
    cls_count = defaultdict(int)
    for it in items:
        cls_count[it["shape_class"]] += 1
    word_cand = cls_count["WORD-CANDIDATE"]
    isolated = cls_count["ISOLATED-SIGN"]
    star = cls_count["STAR-BEARING"]
    numeral = cls_count["NUMERAL-BEARING"]
    other = cls_count["OTHER"]
    pos = defaultdict(int)
    for it in items:
        pos[it["position"]] += 1

    # ------------------------------------------------------------------
    # CLEAN_CORE.md
    # ------------------------------------------------------------------
    M: list[str] = []
    w = M.append
    w("# CLEAN CORE — 93 signs and words that the coverage count of August "
      "2026 had left without a function")
    w("")
    w("**Generated by `analysis/r655_clean_core_reader.py` (deterministic, "
      "stdlib only). Do not edit by hand — rerun the script.**")
    w("")
    M.extend(NOTE)
    w("")
    w("## What this is")
    w("")
    w("These **93 tokens** are the entire open-and-opaque *clean core* of "
      "the corpus (r646): every one is **open** (occurs once — corpus-"
      "unrepeated), **opaque** (no recovered role or value), and sits on "
      "**neither a source-contested document nor a damage-adjacent line**. "
      "They are ~**1.77% of everything written** in Linear A. Everything "
      "else in the corpus is formula, personal names, place names, "
      "numbers, recovered administrative roles, contested transcriptions, "
      "or damage (r559/r572/r646). So this one page is the whole of where "
      "genuinely new linguistic content could still be hiding.")
    w("")
    w("**This is a reading-target list, not a set of readings.** Every "
      "token below is untranslated by construction — that is what OPAQUE "
      "means. What each entry adds is *context and shape*: the full ledger "
      "or pericope line the token sits on, its position, its sign count, "
      "and its host record's genre — everything the programme already "
      "knows about the item, so a future bilingual, join, or new find has "
      "the problem enumerated and framed. The structural ceiling still "
      "holds: no within-corpus method promotes any of these (r572); "
      "movement needs external text.")
    w("")
    w("## Shape of the frontier — and what it means")
    w("")
    w("| composition | count |")
    w("|---|---:|")
    w("| clean-core tokens | %d |" % len(items))
    w("| **contains an uncatalogued `*NNN` sign** | %d |" % star)
    w("| multi-sign pure-syllabic **word candidate** | %d |" % word_cand)
    w("| isolated single syllabic sign | %d |" % isolated)
    w("| numeral-glyph-bearing | %d |" % numeral)
    w("| complex / other | %d |" % other)
    w("| line-initial / medial / final | %d / %d / %d |"
      % (pos.get("line-initial", 0), pos.get("line-medial", 0),
         pos.get("line-final", 0)))
    for s in SITE_ORDER:
        if s in by_site:
            w("| at %s | %d |" % (SITE_FULL[s], len(by_site[s])))
    w("")
    w("**The headline of the frontier is that it is barely lexical.** Of "
      "the 93 clean-core tokens, **%d bear an uncatalogued `*NNN` sign** — "
      "they are blocked on *sign-catalogue / palaeography*, not on "
      "translation — and only **%d are multi-sign pure-syllabic word "
      "candidates**. The corpus's readable syllabic word-content was "
      "almost entirely absorbed into names and recovered roles; what "
      "survives clean and opaque is overwhelmingly rare or unique *signs* "
      "(the `*NNN` series), plus a few isolated single signs and "
      "numeral-adjacent fragments. So a bilingual would help less here "
      "than a **completed sign catalogue with secure `*NNN` identities** "
      "(the RILA-S1 palaeographic tables are the standing unlock). Line "
      "position is given because an administrative slot is a standing hint "
      "about an unknown's class — a hint, not a reading." % (star, word_cand))
    w("")
    w("---")
    w("")

    for site in SITE_ORDER:
        if site not in by_site:
            continue
        group = by_site[site]
        w("## %s — %d clean-core token(s)" % (SITE_FULL[site], len(group)))
        w("")
        cur_rec = None
        for it in group:
            if it["record"] != cur_rec:
                if cur_rec is not None:
                    w("")
                cur_rec = it["record"]
                w("**%s** · %s · %s" % (cur_rec, it["support"], it["period"]))
            # the star of a sign without a sound is no mark of emphasis
            w("- **%s** — %s, %s" % (it["token"].replace("*", "\\*"), it["shape"],
                                     it["position"]))
            w("  `%s`" % it["context"])
        w("")

    w("---")
    w("")
    w("*Companion to `CORPUS_TRANSLATION.md` (edition 4), which marks each "
      "of these tokens' host records in place; the source of the clean/soft "
      "split is `reports/r646/residue_tokens.tsv` (r646). Firewall: "
      "enumeration and shape only — no token here carries a reading, gloss, "
      "role, or language-affiliation claim.*")

    OUT.write_text("\n".join(M) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------
    # results + json
    # ------------------------------------------------------------------
    R: list[str] = []
    a = R.append
    bar = "=" * 78
    a(bar)
    a("R655 -- THE CLEAN-CORE READER (CLEAN_CORE.md)")
    a(bar)
    a("")
    a("Reproduction gate: 93 CLEAN residue tokens (matches r646).")
    a("")
    a("Rendered %d tokens across %d records and %d site groups."
      % (len(items), len({it["record"] for it in items}), len(by_site)))
    a("  *NNN sign-catalogue-blocked: %d" % star)
    a("  multi-sign word candidate: %d" % word_cand)
    a("  isolated sign / numeral-bearing / other: %d / %d / %d"
      % (isolated, numeral, other))
    a("  KEY FINDING: the clean frontier is barely lexical -- %d/%d are"
      % (star, len(items)))
    a("  blocked on the *NNN sign catalogue, only %d are word candidates."
      % word_cand)
    a("  position: %d initial / %d medial / %d final"
      % (pos.get("line-initial", 0), pos.get("line-medial", 0),
         pos.get("line-final", 0)))
    a("  by site: " + ", ".join("%s=%d" % (s, len(by_site[s]))
                                for s in SITE_ORDER if s in by_site))
    a("")
    a("Output: CLEAN_CORE.md -- the whole remaining linguistic frontier of")
    a("the corpus on one page, each token with its full administrative line")
    a("context and shape.  A reading-TARGET list; every token stays OPAQUE.")
    a("")
    a("FIREWALL: enumeration and shape description only; no reading, gloss,")
    a("role, or affiliation is asserted for any token.")
    a("")
    a(bar)
    a("END OF R655 RESULTS")
    a(bar)
    OUT_RESULTS.write_text("\n".join(R) + "\n", encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r655",
        "clean_core_count": len(items),
        "composition": dict(cls_count),
        "positions": dict(pos),
        "by_site": {s: len(by_site[s]) for s in by_site},
        "tokens": items,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    sys.stdout.write("\n".join(R) + "\n")


if __name__ == "__main__":
    main()
