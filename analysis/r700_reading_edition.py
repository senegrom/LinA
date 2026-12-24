"""
R700 -- READING EDITION (EDITION 5, SEPTEMBER 2026): A BEST-EFFORT PROSE TRANSLATION OF THE CORPUS
===================================================================================================

What this generates. `CORPUS_TRANSLATION_2026_09.md`: for every one of the
1,721 inscriptions, a plain-English *reading* composed from the programme's
evidence-tiered rendering (edition 4, `CORPUS_TRANSLATION.md`, r573 + r653),
followed by that tagged rendering as apparatus and by the annotation layers
added since (R687-R699). It is a generated surface over frozen, hash-recorded
inputs; it never edits edition 4 or the R573 control, and it can be rerun.

Which text it gives. Every line comes from edition 4, that is from the digital
text as it stood before its correction. Since edition 5.9 the script holds that
text against the corrected corpus (`data/corpus_current/`) and says at each
record where the two differ: a whole number, the find place, signs that are
erased on the clay, a piece that was entered twice. So it has to be run again
whenever the corrected corpus changes (tests/test_r700 notices it). An edition
of the corrected text needs more than another path here: the renderer of edition
2 (r573) would have to run on the corrected corpus.

What "translation" means here. Linear A is not deciphered. What can be followed
is the form of the accounts: numerals (the whole numbers exactly; of the
fractions only 1/2 is borne out by a total), the signs for goods and people (by
depiction, through Linear B) and the words for totals, KU-RO and PO-TO-KU-RO (by
arithmetic). KI-RO as *owed*, JA-SA-SA-RA-ME as a divine name or title and the
names of places are usual or probable, not proved; the parts of the libation
formula stand in a fixed order (r462). Words are rendered as names for their
form (r490) and then for their place (r573; corrected in edition 5.5, r747), not
because any is read. Everything else is carried as written. The prose says
things like "the entry headed by RE-ZA carries 5 1/2" and never "Reza gives five
and a half jars of wine".

What is new in edition 5 (the September 2026 reevaluation), as it stands since
edition 5.9 (R757):
  * the tests of proposed readings could hardly have confirmed one (R688: five
    of 66 cases could pass at all), so short-word glosses stay absent as
    *unsupported*, not as *refuted*; whether JA-SA-SA-RA-ME is Asherah is
    untested, since the same test lets only one of nine gods pass whose names are
    known (R724); KU-NI-SU is not written like ko-no-so, which does not settle
    whether it is Knossos, since a like test turns away U-MI-NA-SI as Amnisos too
    (R688);
  * name-slot words whose initial two-sign element occurs in Linear B only in
    names carry a dagger (R692; descriptive per word). Whether the words as a set
    begin like Linear B's names is open (R701, R704, R748, R757); R693's control
    was defective and is superseded;
  * the eight name-slot words that open a Linear B name at stem level carry a
    double dagger with the Linear B word (R696; a hint and no more: R750, R757);
  * the word-final alternants (KI-RO / KI-RA / KI-RU ...) are rendered as
    distinct words, because Linear A's words do not end the way names in Linear B
    do (R690, R692 Q6, R706);
  * no numbered sign receives a value: none of the ways that were tried leads to
    one (R669, R691, R697, R752).

Standard library only; deterministic; idempotent.
"""
from __future__ import annotations

import ast
import collections
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITION4 = ROOT / "CORPUS_TRANSLATION.md"
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"                # the digital text, which this edition gives
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"        # the corrected corpus, held against it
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
    """The hash of a text file with plain line ends, so that a checkout on Windows gives the same."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# ----------------------------------------------------------------------------
# canonical tables, extracted from the r573 source without importing it
# ----------------------------------------------------------------------------

def r573_tables():
    tree = ast.parse(R573.read_text(encoding="utf-8"))
    wanted = {"OPERATOR_GLOSS", "COMM_GLOSS"}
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


# ----------------------------------------------------------------------------
# the words of this edition for edition 4's labels, all in this place (new in edition 5.9, R757).
# A label says how a sign or word was classed and never more than PAPER.md does. The apparatus keeps edition 4's own.
# ----------------------------------------------------------------------------

KIND = {   # edition 4's class of a document -> what kind of text it is; for sealings and objects see kind_of()
    "LEDGER": "quantified multi-entry account", "NAMED_ALLOC": "list of words with numbers",
    "MUSTER": "list with the sign for people", "ARREARS": "account with KI-RO", "MIXED": "account with KI-RO",
    "TOTAL_ONLY": "word of account only", "LABEL_TAG": "small label/tag",
    "UNCLASSIFIABLE": "unclassifiable (empty/fragmentary/opaque)",
}
SLOT_PROSE = {f"S{i}": f"formula, part {i}" for i in range(1, 7)} | {"S7": "after the formula"}
LABEL_PROSE = {
    "PN": "name", "PN?": "name?", "PN dedicant?": "word", "cult-formula word": "word",
    "divine-title": "word; by custom taken for a divine name or title",
    "measure-unit": "measure unit", "measure-unit(prob.)": "measure unit, probable", "head-count": "head-count unit",
    "classifier": "classifier", "count-unit": "count unit", "count-unit; lead-entry": "count unit, lead entry",
    "label-sign": "label sign", "livestock-class": "livestock class", "vessel-class": "vessel class",
    "vessel-class head": "vessel-class head", "muster-category head": "head of the entry",
    "commodity-class*": "commodity-class word", "commodity-class**": "commodity-class word",
}
# the signs on sealings and roundels: "(single sign)", "(signs)", or "(number signs)" where the digital text took
# Aegean numerals for a sign (GO Wc 3)
ON_A_SEALING = {"WHO-tag", "WHO-tag°", "WHAT-label", "WHAT-label°"}
NUMBER_SIGN = re.compile("[\U00010107-\U00010133]")
OPERATOR_PROSE = {"TOTAL": "TOTAL", "GRAND-TOTAL": "GRAND TOTAL", "OWED/DEFICIT": "KI-RO (owed?)"}
SARA2_PROSE = "SA-RA₂ (heading of an account; its meaning is not known)"
ADU_PROSE = "A-DU (header word: place-name or operator, unresolved; r544)"
GOODS_PROSE = {"personnel": "people"}            # every other sign for goods keeps edition 4's word
PLACE_PROSE = {   # edition 4's gloss -> the word as it is written, and the place that it is taken for
    "Phaistos": ("PA-I-TO", "place: Phaistos?"), "Sybrita": ("SU-KI-RI-TA", "place: Sybrita?"),
    "Sybritan(ethnikon)": ("SU-KI-RI-TE-I-JA", "a form of the name Sybrita?"),
    "Setoia(?)": ("SE-TO-I-JA", "place: Setoia?"), "Amnisos": ("U-MI-NA-SI", "place: Amnisos?"),
    "Ida(?)": ("I-DA", "word"),
}
# 1/8 rests on a wall and on no total, so it is marked like 1/4, and 5/8 (1/2 and 1/8) with it; the sign that edition 4
# calls Y is X (A711)
FRACTION_PROSE = {"1/8": "~1/8?", "5/8": "~5/8?", "Y[ed.3/10?]": "X[ed.3/10?]"}


def goods(gloss: str) -> str:
    return GOODS_PROSE.get(gloss.lower(), gloss.lower())


def label_and_word(tok: str) -> tuple[str, str]:
    """The label and the word of a bracketed unit of edition 4; the word is '' where there is only a label."""
    label, _, word = re.sub(r"\s*\|\s*r\d+[^}]*$", "", tok[1:-1]).partition(":")
    return label.strip(), word.strip()


def prose_token(tok: str, tables: dict, dagger: dict, ddagger: dict, stats: collections.Counter) -> str:
    op = tables["OPERATOR_GLOSS"]
    comm_values = set(tables["COMM_GLOSS"].values())
    if tok.startswith("[[") and tok.endswith("]]"):
        stats["opaque"] += 1
        return f"{tok[2:-2]} (opaque)"
    if tok.startswith("⟨") and tok.endswith("⟩"):
        label, word = label_and_word(tok)
        m = re.match(r"(S\d)", label)
        if m:
            stats["formula_part"] += 1
            return f"[{SLOT_PROSE[m.group(1)]}] {word}"
        if label in LABEL_PROSE:
            stats["word"] += 1
            return f"{word} ({LABEL_PROSE[label]})"
        stats["adopted_correction"] += 1
        return f"[{label}] {word}"
    if tok.startswith("«") and tok.endswith("»"):
        word, taken_for = PLACE_PROSE[tok[1:-1].partition(":")[2].strip()]
        stats["word" if taken_for == "word" else "place"] += 1
        return f"{word} ({taken_for})"
    if tok.startswith("{") and tok.endswith("}"):
        label, word = label_and_word(tok)
        if label == "disbursement-header":
            stats["header_word"] += 1
            return SARA2_PROSE
        if label == "header" and word.startswith("toponym-or-operator"):
            stats["header_word"] += 1
            return ADU_PROSE
        if label in ON_A_SEALING:
            stats["sign_on_a_sealing"] += 1
            what = "number signs" if NUMBER_SIGN.search(word) else "signs" if "-" in word else "single sign"
            return f"{word} ({what})"
        prose_label = LABEL_PROSE.get(label, label.replace("-", " "))
        if word == "*118" and label.startswith("count-unit"):
            prose_label = "unit, perhaps of weight"      # in Linear B the talent; so J. Younger, with a question mark
        if label.startswith("PN"):
            stats["name" if prose_label.startswith("name") else "word"] += 1
            marks = ""
            if word in dagger:
                marks += "†"
                stats["dagger"] += 1
            if word in ddagger:
                marks += "‡"
                stats["ddagger"] += 1
            return f"{word}{marks} ({prose_label})"
        return f"{word} ({prose_label})" if word else f"({prose_label})"
    if tok in op.values():
        stats["operator"] += 1
        return OPERATOR_PROSE[tok]
    # PERSONNEL{gang-total +KA | r513}, PERSONNEL{occupation-class *313b | r513}: the sign for people with another sign
    m = re.match(r"PERSONNEL\{[a-z -]+ \+?(\S+) \| r\d+\}(.*)$", tok)
    if m:
        stats["commodity"] += 1
        return f"{goods('PERSONNEL')}(+{m.group(1)}){m.group(2)}"
    if tok.endswith("{commodity-slot}"):
        stats["group_with_goods"] += 1
        parts = tok[:-len("{commodity-slot}")].split("-")
        return "-".join(goods(p) if p in comm_values else p for p in parts) + " (group with a sign for goods)"
    base = re.match(r"([A-Z/]+(?:\([a-z]\))?)(.*)$", tok)
    if base and base.group(1) in comm_values:
        stats["commodity"] += 1
        return goods(base.group(1)) + base.group(2)
    if re.match(r"^\d", tok) or re.match(r"^[~≈]?\d", tok) or "/" in tok and re.search(r"\d", tok):
        stats["numeral"] += 1
        return FRACTION_PROSE.get(tok, tok)
    return tok


def closure_sentence(bullets):
    for b in bullets:
        if b.startswith("Closure"):
            body = b.split(":", 1)[1].strip() if ":" in b else b
            body = body.replace("; counted as closing in the 61.5% headline", "; within one unit")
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


# ----------------------------------------------------------------------------
# this text against the corrected corpus (since edition 5.9, R757)
# ----------------------------------------------------------------------------
LOST = "\U0001076b"                              # the mark of a lost sign
MARK = re.compile(r"\+\[[? ]\]|-\[[? ]\]|\[[? ]\]-|\[[? ]\]|[\[\]" + LOST + "]")     # any mark of loss, as in R750
CORRECTED_HERE = {"HT119"}                       # 67 -> 68, in edition 4 since R654
ERASED = {"HT86b", "KHWc2123", "MA4b"}           # records with nothing but erased signs
ENTERED_TWICE = {   # the record that the corrected corpus leaves empty -> the one that keeps the text
    "HTWa1733": "HTWa1845+1733", "KH79": "KH79+89", "KHWc2091": "KHWc2059", "KHWc2092": "KHWc2059",
    "KHWc2096": "KHWc2044", "KNWb50": "KNWa50", "MYZf1": "MYZf2", "PEZg5": "PEWy5", "FOZc1": "ARKHZc8",
}
OTHER_SCRIPT = {"SAMWa1": "JA-SA SA-RA is the Hieroglyphic inscription of the seal and not Linear A; the corrected "
                          "corpus leaves it out (R732)."}
SUMS = {   # what R527's check, which takes one side at a time, leaves out; the numbers stand in R750's report
    "HT34": "100 less 70 is 30, the number of KI-RO in the corrected corpus (J. Younger; R757).",
    "HT116b": "The totals belong to side a: its 12 and 3 of *304 make the 15 here, its oil makes 18, where 17 stands "
              "here, and the total of its grain is broken (J. Younger; R757).",
    "HT118": "There are two columns. The words have 15, 6, 4 and 10, together 35, where KU-RO has 30; the numbers of "
             "KI, 10, 4 and 1, make the 15 that stands with KI after the total. KI is perhaps short for KI-RO (J. "
             "Younger; R757).",
    "HT122b": "The grand total, 97, is this total, 65, with the total of side a, 31, and the 1 that stands after it "
              "(J. Younger; R757).",
    "HT127b": "The entry of 14 is erased on the clay. The total, 292 in the corrected corpus, is too large by just "
              "this 14 (J. Younger; R757).",
    "ZA15b": "With side a the sums fit: its first five entries make 78 1/2, its last three and the 3 of KA-DI make 17, "
             "and KU-RO has 78 and 17 (J. Younger; R757).",
}
DIVIDERS = {   # R709's notes on these records hold no longer, or hold for one of two dividers only
    "HT27b": "Taken back (R730): the divider is one.", "HT140": "Taken back (R730): the divider is one.",
    "HTW231c": "Taken back (R731): the divider is one.",
    "HT62+73": "Taken back for the divider on line 15 (R731): it is one.",
    "IOZa2": "Taken back for the divider before I-PI-NA-MA (R730): it is one, and partly preserved.",
    "APZa2": "Taken back (R730): both stand for open gaps between two fragments.",
}


def whole_numbers(tokens) -> list:
    return [t for t in tokens if re.fullmatch(r"\d+", t)]


def number_note(old: list, new: list) -> str:
    """The whole numbers of the corrected corpus and of this text, with those that differ in bold. `old` and `new` are
    the whole texts: where one of several equal numbers is struck out (ARKH 3a), only the signs around it tell which."""
    def sides(a, b):
        """The numbers of both texts, each with whether it stands in a stretch that is the same in both."""
        blocks = difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()
        same = [{i for x in blocks for i in range(x[k], x[k] + x.size)} for k in (0, 1)]
        return [[(t, i in same[k]) for i, t in enumerate(ts) if re.fullmatch(r"\d+", t)] for k, ts in enumerate((a, b))]
    by_text, by_numbers = sides(old, new), sides(whole_numbers(old), whole_numbers(new))
    differ = lambda pair: [sum(not same for _, same in side) for side in pair]
    pair = by_text if differ(by_text) == differ(by_numbers) else by_numbers
    here, there = ([t if same else f"**{t}**" for t, same in side] for side in pair)
    has = f"the whole number{'s' * (len(there) > 1)} {', '.join(there)}" if there else "no whole number"
    return f"The corrected corpus has {has}; this text has {', '.join(here) or 'none'}."


def since_corrected(rid: str, rec: dict, digital: dict, current: dict) -> tuple[str, list]:
    """How the corrected corpus reads a record: '' (as here), 'damage' (as here but for marks of a break or a lost sign)
    or 'text' (otherwise); and the notes that this edition prints."""
    old, new = digital["transliteratedWords"], current["transliteratedWords"]
    bare = lambda ts: [t for t in (MARK.sub("", t) for t in ts) if t]
    how = "" if old == new else "damage" if bare(old) == bare(new) else "text"
    notes = []
    if rid in ERASED:
        notes.append("The corrected corpus has no text here: the signs are erased on the clay.")
    elif rid in ENTERED_TWICE:
        notes.append("The corrected corpus has no text here: the piece was entered twice, and "
                     f"{ENTERED_TWICE[rid]} keeps the text.")
    elif whole_numbers(t for _, content in rec["lines"] for t in tokenize(content)) != whole_numbers(new):
        notes.append(number_note(old, new))
    if rid in OTHER_SCRIPT:
        notes.append(OTHER_SCRIPT[rid])
    if digital["site"] != current["site"]:
        notes.append(f"The find place is {current['site']} in the corrected corpus, not {digital['site']}."
                     if digital["site"] else
                     f"The find place, which is missing here, is {current['site']} in the corrected corpus.")
    return how, notes


def at_a_break(marked: list, tokens: list) -> collections.Counter:
    """Of the words marked here as names or as words, those that stand at a break or hold a lost sign in the corrected
    corpus. `marked` are pairs of a label and a word, `tokens` the corrected text of the same record."""
    left = {side: collections.Counter() for side in (False, True)}
    for t in tokens:
        plain = re.sub(r"-+", "-", re.sub(r"\[[? ]\]|[\[\]]", "", t)).strip("-+")
        left["[" in t or "]" in t][plain] += 1
    out = collections.Counter()
    for label, word in marked:
        side = next((s for s in (False, True) if left[s][word] > 0), None)       # a whole one first
        if side is not None:
            left[side][word] -= 1
            out[label] += side
    return out


# ----------------------------------------------------------------------------
# lead and record
# ----------------------------------------------------------------------------

def kind_of(genre: str, support: str, toks: list, comm_values: set) -> str:
    """What kind of text it is. What a sealing, a roundel or an object was for is not known."""
    toks = [t for t in toks if t != "·"]
    if genre == "LIBATION":
        return ("inscription with words of the libation formula" if any(re.match(r"⟨S\d", t) for t in toks) else
                "inscription on a vessel, a wall or another object; what it was for is not known")
    if genre == "SEAL_WHO":
        one = sum(t.startswith("{PN") for t in toks) == 1
        return support + (" with a word; what it names is not known" if one else
                          " with two words; what they name is not known")
    if genre == "SEAL_WHAT":
        base = [re.match(r"[A-Z/]+(?:\([a-z]\))?", t) for t in toks]
        known = (any(m and m.group(0) in comm_values for m in base)
                 or any(t.startswith(("{vessel-class", "{livestock-class")) for t in toks))
        return support + (" with a sign for goods, animals, people or vessels" if known else
                          " with a sign that is not understood")
    if genre in ("SEAL_TAG", "SEAL_OTHER"):
        if any(t.startswith("«") for t in toks):
            return f"{support} with a word"
        one = len(toks) == 1 and "-" not in re.sub(r"\s*\|.*|^\{[^:]*:", "", toks[0])
        return support + (" with a single sign; its meaning is not known" if one else
                          " with signs; their meaning is not known")
    return KIND.get(genre, genre.lower().replace("_", " ") if genre else "inscription")


def lead_sentence(genre: str, support: str, toks: list, summary: str, n_lines: int, comm_values: set) -> str:
    s = kind_of(genre, support, toks, comm_values)
    comms = [goods(c) for c in commodities_of(summary)]
    if genre == "MUSTER":
        comms = [c for c in comms if c != "people"]
    s = s[0].upper() + s[1:]
    if comms:
        s += " concerning " + ", ".join(comms)
    if n_lines > 1:
        s += f" ({n_lines} lines)"
    return s + "."


def render_record(rid: str, rec: dict, tables: dict, dagger: dict, ddagger: dict, meta: dict,
                  stats: collections.Counter):
    genre = genre_of(rec["header"])
    summary = summary_bullet(rec["bullets"])
    lines_prose, marked, all_toks = [], [], []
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
            m = re.match(r"([A-Z/]+(?:\([a-z]\))?)", prev[-1]) if prev else None
            if m and m.group(1) in comm_values and re.match(r"^\d", nxt):
                words[k] = words[k].replace(
                    "(name)", "(name-slot word after the commodity sign: name or commodity qualifier)")
                stats["commodity_qualifier_hedge"] += 1
                meta["qualifier_hedges"].append((rid, num, label_and_word(t)[1]))
        shown = [re.fullmatch(r"(\S+?)[†‡]* \((name|word)\b.*\)", x) for x in words]
        marked += [(m.group(2), m.group(1)) for m in shown if m]
        all_toks += toks
        lines_prose.append((num, " ".join(words).replace(" ·", " ·")))
    # edition 4's codes for the class of a document stay in the ledger: they said "libation" of a bronze ingot
    fields = [f for f in rec["header"].split(" · ") if not f.startswith(("genre: ", "register: "))]
    how, corrected = since_corrected(rid, rec, meta["digital"][rid], meta["current"][rid])
    if how:
        fields.append("corrected since, and here too" if rid in CORRECTED_HERE else f"corrected since ({how})")
    meta["at_a_break"] += at_a_break(marked, meta["current"][rid]["transliteratedWords"])
    lead = lead_sentence(genre, fields[1].split(" [")[0], all_toks, summary, len(rec["lines"]), comm_values)
    closure = closure_sentence(rec["bullets"])
    out = [f"### {rid}", f"**{' · '.join(fields)}**", ""]
    out.append(f"**Reading.** {lead}")
    if len(lines_prose) == 1:
        out.append(f"> {lines_prose[0][1]}")
    else:
        for num, p in lines_prose:
            out.append(f"> {num}. {p}")
    if closure:
        out.append(f"> *{closure}*")
    own = lambda table: [table[rid]] if rid in table else []
    notes = corrected + own(SUMS)
    for num, content in rec["lines"]:
        for t in tokenize(content):
            word = label_and_word(t)[1] if t.startswith("{PN") else ""
            if word in ddagger:
                notes.append(f"‡ {word} opens the Linear B name {ddagger[word]} at stem level "
                             "(R696: one of 8 such matches; not an identification)")
    for n in meta["collation_notes"].get(rid, []):
        notes.append(n)
        stats["collation_note"] += 1
    notes += own(DIVIDERS)
    stats["note_of_edition_5.9"] += len(corrected + own(SUMS) + own(DIVIDERS))
    if notes:
        out.append("")
        out.extend(f"- {n}" for n in dict.fromkeys(notes))
    # R646's note on "the corpus's hard linguistic frontier" is left out since edition 5.9: R747 withdrew it
    src = [b for b in rec["bullets"] if b.startswith("Source status") and "hard linguistic frontier" not in b]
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
    return out, {"genre": genre, "lines": len(rec["lines"])} | ({"corrected_since": how} if how else {})


HEADER = """# CORPUS TRANSLATION — Reading Edition (Edition 5, September 2026; state {edition} of December 2026)

**Generated by `analysis/r700_reading_edition.py` from edition 4 (`CORPUS_TRANSLATION.md`, r573 + r653), the digital text, the corrected corpus and the R693/R696 onomastic tables. Do not edit by hand; rerun r700. Edition 4 and the frozen R573 control are untouched.**

**This edition gives the digital text as it stood before its correction.** The project took that text over in April 2026. The corrected corpus (`data/corpus_current/`), which the paper uses, reads {changed} of the {n_records:,} records otherwise, {damage} of them only by a break or a lost sign that is not shown here; the line under the name of a record then says *corrected since*. In {numbers} records a whole number differs, and a note gives the corrected one: HT 34 has KI-RO 37 here and 30 there. (Only HT 119 is corrected here too.) Besides, {places} find places are wrong or missing, {empty} records hold nothing but erased signs or a piece that was entered twice, {dates} dates are missing, and {kinds} objects are of another kind there. For the text of a record use the corrected corpus, for what holds today [`PAPER.md`](PAPER.md).

## Read this first

**What this is.** A plain-English *reading* of all {n_records:,} Linear A inscriptions, one paragraph each, made from the project's rendering of August 2026 (edition 4). Linear A is not deciphered.
- What can be followed: the numbers (the whole numbers exactly; of the fractions only ½ is borne out by a total), the signs for goods, animals and people (they are pictures, or Linear B uses them too), and the words for totals, KU-RO *total* and PO-TO-KU-RO *grand total*. In the corrected corpus 23 totals close a list that can be added up; 13 of them agree with it within one unit, nine exactly, and eight of the ten others have a damaged list (R750, R757).
- What is usual or probable, and not proved: KI-RO as *owed* (three tablets fit; R757); JA-SA-SA-RA-ME, often taken for the name or the title of a goddess; three names of places, one of them in two forms, none read for certain; and U-MI-NA-SI as Amnisos, which Linear B writes otherwise.
- What has a fixed order and no known meaning: the parts of the libation formula (R462, R750).
- Everything else is carried as written.

**How to read a line.** "RE-ZA (name) 5 1/2" means: *under the word RE-ZA 5 1/2 of what the heading names are entered*. An entry runs word, sign for the goods, number; where a row of a tablet has both a word and such a sign, the word comes first in 112 of 113 (R750). "TOTAL 130 1/2" is the scribe's own KU-RO line. The note in italics is R527's check whether the entries add up to it, on this text and for one side at a time; notes on HT 116, HT 118, HT 122, HT 127 and ZA 15 say what it leaves out. The parts of the libation formula have numbers, "[formula, part 1] A-TA-I-*301-WA-JA · [formula, part 2] JA-DI-KI-TU …", because their *order* is secure and their *meaning* is not. Notes headed *Source status (ed.3)* are of August 2026; where they call a number pending, a note above them gives the corrected one if it was changed since.

**The labels.** The sentence after *Reading.* says what kind of text it is and no more: {objects} texts stand on vessels, walls and other objects, and only {formula} of these have a word of the libation formula. Round brackets say how a word or a sign was classed, not what it means:
- *(name)* and *(name?)* are given in two steps. The first looks at the form of a word alone: two or more ordinary signs, on none of the lists of operators, places and formula words (r490). The second looks at its place (at the head of a counted line, directly before a quantity, or in a document classed as a list of names or a personal sealing, which goes by the same form) or asks whether the word occurs at least twice; the others are marked *(name?)*. In a counted line something is entered under the word. Whether it names a person, a place or a thing the mark does not show (r747), and none of these words is read.
- *(word)* is any other unread word, above all on vessels and other objects. *(opaque)* is a sign or a word with no value and no known function.
- *(single sign)* stands on sealings and roundels. What the six signs mean that most nodules carry is not known.
- *vessel class*, *livestock class*, *measure unit*, *count unit*, *classifier*, *label sign*, *commodity-class word* and the like name the kind of thing that a list, the form of a sign or its place suggests; what it means is mostly not known.
- *people* is one sign where Linear B has two, *man* and *woman*; *cyperus* is the digital text's name for a sign that others take for a second grain.

**The marks, and what this edition does not say.**
- **†** marks a name-slot word whose initial two-sign element occurs in Linear B **only in names** (R692, by the first of two digital lists of names). It describes the beginning of a word and does not show that the word is a name. Whether Linear A's words as a set begin like Linear B's names more often than chance allows is **open** (R757). Our rule asks for p below 0.01 in each of three ways of counting. The largest p is 0.009 with the first list (0.025 on the uncorrected corpus, where R704's rule gives INDETERMINATE; R748), 0.001 with the second and 0.015 with both joined. If six entries of the first list that name no person are put among the other words, it is 0.16. Nor does the test recognise names that are new to it: those found only at Knossos are not like those of Pylos in this way, nor the other way round, in any of 32 samples. The common words of 92 other languages, in Linear B's spelling, do not lean to its names (R748), but wrong spellings work towards that result, and Greek words did not lean to Linear B's common words as they should have. A real likeness would be as strong as if about a quarter of the words began like names (0.24; on the uncorrected corpus 0.20).
- **‡** marks the eight name-slot words that open a Linear B name at stem level (R696), five of them whole. Of whole words alike chance would give about one; but the maker of the list of names wrote the rules that take in two of the five after seeing that they were missing, and by the rules before that it is three (p = 0.07, R757). So the mark is a hint and never an equation.
- Word-final alternants (KI-RO / KI-RA / KI-RU; A-DA / A-DE / A-DU) stay distinct words: the words of Linear A do not end the way names in Linear B do, which take Greek endings (R690, R706, R757).
- The older tests of proposed readings could hardly have confirmed one (of 66 cases only five could have passed at all, R688), so short-word glosses are absent as *unsupported*, not as *refuted*. Whether JA-SA-SA-RA-ME is Asherah is untested, since the same test lets only one of nine gods pass whose names are known (R724). KU-NI-SU is not written like ko-no-so, which does not settle whether it is Knossos, since a like test turns away U-MI-NA-SI as Amnisos too (R688).
- No numbered sign receives a value: none of the ways that were tried leads to one (R669, R691, R697, R752).

**Symbols.** `‹dmg›`, `<…>`, `…` damage and lacunae as in edition 4 · `·` the scribe's word divider · `~1/4?`, `~1/8?`, `B[ed.1/3?]` a fraction with a proposed value, which no total fixes · `[fraction]` fraction signs without a value. The proposed values are those of the digital text, the same as on J. Younger's page; for ¼ and ⅛ the best evidence is the wall graffito HT Zd 157+156 (after M. Pope 1960); Corazza and others (2021) give B ⅕, D ⅙ and K 1/10. Breaks at the edge of a word, and most single lost signs in a word, are not shown. In the corrected corpus, which marks them with [ ] and [?], {broken_names} of the {names} words marked as names and {broken_words} of the {words} marked as words stand at a break or hold a lost sign, so that they may be incomplete. The tagged edition-4 line is kept under each reading as *apparatus*, unchanged; its labels are those of August 2026, and some say more than is known.

**Coverage.** {coverage}

**Calibration in one line.** {calibration}

**Changes.**
- *Edition 5 (September 2026)*: made anew after the reevaluation of that month (R687–R699).
- *5.1 (2026-09-06, after the Astra review)*: KI-KI-NA on HT 88, between the sign for figs and its number, is labelled *name or commodity qualifier* (the *keikyne* comparison in the literature is a hypothesis this edition does not render); SA-RA2 is no longer called a disbursement, since no directional cue has been tested. The MA-RU words are never wool vocabulary, HT 31's *815-family labels never "cups".
- *5.2 (2026-09-23)*: the † text took in R704's calibration, the note on word-final alternants R706.
- *5.3 (2026-09-23)*: collation notes (R708). HT 95b's damaged second line holds a single hardly legible sign (GORILA I 154–155) and not QA-RA₂-WA, so that the lead QA-RA₂-WA / QE-RA₂-U stands as a note on HT 86a and HT 95a. HT 86b is an erased first draft of HT 86a's opening, not an independent text.
- *5.4 (2026-09-24)*: collation notes (R709). The digital text turns an illegible sign that the printed edition has in square brackets into lacuna, word divider, lacuna: A-DU · ZA on KH 11 is A-DU-[·]-ZA in print. This was found 69 times in 57 inscriptions; seven of the 69 have been taken back since (R730, R731). HT 115a, ARKH 1b, ARKH 3a, ZA 21b and ZA Wc 2 carry erased signs as live text, and ZA Wc 2's text is duplicated. *904 is A319 and *560 is A559.
- *5.5 to 5.8 (2026-12-22)*: sentences of this preface corrected (R747, R748, R750, R752).
- *5.9 (2026-12-24, R757)*, after a review of the whole project. The head says that this is the uncorrected text, records say where they were corrected since, and {notes} new notes give corrected whole numbers and find places, signs that are erased or entered twice, what R527's check leaves out, and dividers of R709 that were taken back. Labels that said more than is known are replaced: *cult/libation inscription*, *personal-name WHO tag*, *identity tag*, *commodity/object WHAT label*, *named-allocation roster*, *personnel muster*, *dedicant name?*, *gang total*, *occupation class*, *OWED/DEFICIT* and the names of the parts of the formula; the codes for genre and register no longer stand under the name of a record (the ledger in `reports/r700/` keeps the genre). Names of places have a question mark beside the word as it is written, and I-DA is an unread word. ⅛ and ⅝ are marked as proposed, and the fraction sign X (A711) is no longer called Y. The notes on "the corpus's hard linguistic frontier", which R747 withdrew, are gone. The preface follows the paper. Nothing else of the text is changed.

---
"""


EDITION = "5.9"


def build() -> tuple[str, dict]:
    """The edition and its ledger. Nothing is written or printed: a test holds the committed files to them."""
    tables = r573_tables()
    ed4 = parse_edition4(EDITION4.read_text(encoding="utf-8"))
    digital = json.loads(CORPUS.read_text(encoding="utf-8"))
    current = json.loads(CURRENT.read_text(encoding="utf-8"))
    if not (set(ed4) == set(digital) == set(current)):
        raise RuntimeError("edition 4, the digital text and the corrected corpus do not hold the same records")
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
    # every record that the corrected corpus leaves without a text has to be in one of the two lists, and no other
    text = lambda rec: [t for t in rec["transliteratedWords"] if t not in ("\n", "𐄁", LOST, "None")]
    emptied = {k for k in digital if text(digital[k]) and not current[k]["transliteratedWords"]}
    if emptied != ERASED | set(ENTERED_TWICE) or not all(text(current[k]) for k in ENTERED_TWICE.values()):
        raise RuntimeError(f"ERASED or ENTERED_TWICE does not fit: {sorted(emptied ^ (ERASED | set(ENTERED_TWICE)))}")
    stats, genre_counts, closure_counts, since = (collections.Counter() for _ in range(4))
    body = []
    ledger = {}
    current_site = None
    notes708 = json.loads(R708_JSON.read_text(encoding="utf-8"))["edition_notes"]
    notes709 = json.loads(R709_JSON.read_text(encoding="utf-8"))["edition_notes"]
    meta = {"collation_notes": {k: list(notes708.get(k, [])) + list(notes709.get(k, []))
                                for k in sorted(set(notes708) | set(notes709))},
            "digital": digital, "current": current, "at_a_break": collections.Counter(), "qualifier_hedges": []}
    for rid, rec in ed4.items():
        site, kind, period = rec["header"].split(" · ")[:3]
        if site != current_site:
            current_site = site
            body.append(f"## {site}")
            body.append("")
        block, info = render_record(rid, rec, tables, dagger, ddagger, meta, stats)
        body.extend(block)
        ledger[rid] = info
        genre_counts[info["genre"]] += 1
        old, new = digital[rid], current[rid]
        since[info.get("corrected_since", "as here")] += 1
        since["another whole number"] += (whole_numbers(old["transliteratedWords"])
                                          != whole_numbers(new["transliteratedWords"]))
        since["another find place"] += old["site"] != new["site"]
        since["no text there"] += rid in emptied
        since["a date there, none here"] += period == "no period stamp" and bool(new.get("context"))
        since["another kind of object"] += kind.split(" [")[0] != new["support"]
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
    objects = [k for k, v in ledger.items() if v["genre"] == "LIBATION"]
    formula = [k for k in objects if any("⟨S" in content for _, content in ed4[k]["lines"])]
    coverage = (f"{len(ed4):,} inscriptions; {stats['name']} words marked as names ({stats['dagger']} with †, "
                f"{stats['ddagger']} with ‡) and {stats['word']} as words; {stats['operator']} times KU-RO, "
                f"PO-TO-KU-RO or KI-RO; {stats['commodity']} signs for goods, animals and people, and "
                f"{stats['group_with_goods']} groups with one; {stats['formula_part']} parts of the libation formula; "
                f"{stats['sign_on_a_sealing']} signs on sealings and roundels; {stats['opaque']} opaque signs and "
                "words. KU-RO's documents by R527's check, on this text: "
                + ", ".join(f"{k} {v}" for k, v in sorted(closure_counts.items(), key=lambda kv: -kv[1])) + ".")
    calibration = ("The accounts can be followed; most words cannot be read. In the corrected corpus 47% of everything "
                   "written and not damaged (3,932 numbers, signs and words) can be followed: numbers, signs for "
                   "goods, animals, people and vessels, and the words for totals; on tablets it is 65%, on "
                   "nodules and other sealings 2%, on roundels 37% (`PAPER.md`, section 3). Nothing in this edition gives a sound to a numbered sign, "
                   "adds a reading or says which language it is.")
    out = HEADER.format(
        edition=EDITION, n_records=len(ed4), coverage=coverage, calibration=calibration,
        changed=since["text"] + since["damage"], damage=since["damage"], numbers=since["another whole number"],
        places=since["another find place"], empty=since["no text there"], dates=since["a date there, none here"],
        kinds=since["another kind of object"], objects=len(objects), formula=len(formula),
        names=stats["name"], broken_names=meta["at_a_break"]["name"], words=stats["word"],
        broken_words=meta["at_a_break"]["word"], notes=stats["note_of_edition_5.9"]) + "\n".join(body)
    hashes = {k: sha256(path) for k, path in (
        ("edition4", EDITION4), ("corpus", CORPUS), ("corpus_current", CURRENT), ("r573_source", R573),
        ("r693_shared_formants", R693_TSV), ("r696_stem_equations", R696_TSV), ("r708_collation", R708_JSON),
        ("r709_collation", R709_JSON))}
    result = {"round": "r700", "records": len(ed4), "stats": dict(sorted(stats.items())), "genres": dict(genre_counts),
              "closure": dict(closure_counts), "against_the_corrected_corpus": dict(sorted(since.items())),
              "at_a_break_there": dict(sorted(meta["at_a_break"].items())),
              "dagger_words": len(dagger), "double_dagger_words": len(ddagger),
              "output_bytes": len(out.encode("utf-8")), "edition": EDITION,
              "commodity_qualifier_hedges": [list(x) for x in meta["qualifier_hedges"]],
              "output_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(), "input_hashes": hashes,
              "ledger": ledger}
    return out, result


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    text, result = build()
    OUT_MD.write_text(text, encoding="utf-8", newline="\n")
    w("=" * 78)
    w("R700 -- READING EDITION (EDITION 5, SEPTEMBER 2026)")
    w("=" * 78)
    w()
    w(f"edition {result['edition']}; {result['records']} records, the same in edition 4, the digital text and the "
      f"corrected corpus; dagger words={result['dagger_words']}; double-dagger words={result['double_dagger_words']}")
    for title, block in (
            ("RENDERING STATS", "stats"),
            ("THIS TEXT AGAINST THE CORRECTED CORPUS (records)", "against_the_corrected_corpus"),
            ("MARKED AS A NAME OR A WORD, BUT AT A BREAK OR WITH A LOST SIGN THERE", "at_a_break_there")):
        w()
        w(title)
        for k, v in result[block].items():
            w(f"  {k:<26} {v}")
    w()
    w("  genres: " + ", ".join(f"{k or 'NONE'} {v}" for k, v in collections.Counter(result["genres"]).most_common()))
    w("  closure: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(result["closure"]).most_common()))
    w("  commodity-qualifier hedges (COM [·] name-slot word NUM): "
      + (", ".join(f"{r} line {n}: {wd}" for r, n, wd in result["commodity_qualifier_hedges"]) or "none"))
    w()
    w("INPUT HASHES (of the texts with plain line ends)")
    for k, v in result["input_hashes"].items():
        w(f"  {k}: {v}")
    w()
    w(f"Output: {OUT_MD.relative_to(ROOT).as_posix()} ({result['output_bytes']} bytes); "
      f"ledger: {OUT_JSON.relative_to(ROOT).as_posix()}")
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
