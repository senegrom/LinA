"""
R760, THE LISTS OF LINEAR B: which words stand together in the entries of one tablet (no Linear A here)
========================================================================================================

What for. R760 (docs/R760_WORDS_OF_ONE_TABLET_DESIGN.md) asks whether the words of one tablet of Linear A end alike.
Its known cases are the tablets of Linear B from Knossos, Pylos, Mycenae and Thebes. This script takes their lists from
a local copy of linearb.xyz and writes reports/r760/linear_b_lists.tsv, from which the known cases are made. The table
is not in the repository (.gitignore); what it found stands in analysis/r760_linear_b_lists_results.txt.

No text is given. linearb.xyz has no licence and is not in the repository. The table says which words stand together on
a tablet, and it writes every sign as a number, the same sign always by the same number. So one can see which words
begin or end alike, and not what they are. Whoever has the local copy can print the words of a tablet (--show).

The rule is the one that the round has for Linear A. A row is what stands before one number, or before one amount in
measures, on one line. A word counts if it is the only word of a row with a number, has two signs or more, is whole,
does not stand beside a break, and is no word of accounts or formulae (R747's list: to-so, o-pe-ro, pa-ro ...). What
stands in an erasure is passed over. A row with a second word, also a damaged one, gives nothing. A word that comes back
on a tablet counts once there.
"p" behind a word: the site's own lexicon calls it the name of a person in its first entry. These glosses are rough;
of 14 drawn at random all 14 say so. They serve for one known negative only, the lists of names of persons.

Usage: LINA_LINEARB_JS=<folder>/LinearBInscriptions.js r760_linear_b_lists.py [--show LABEL ...]
       (standard library only; lexicon.js stands in the same folder; some seconds)
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_TSV = ROOT / "reports" / "r760" / "linear_b_lists.tsv"
OUT_RESULTS = ROOT / "analysis" / "r760_linear_b_lists_results.txt"
HASHES = {"LinearBInscriptions.js": "5c19300f81cffb3b83b5c79b6a7b8f565b8e895ae3365f293cccac58990a6119",
          "lexicon.js": "35f7f940c8f85de3ced3f10bff84c60767da829bd20b565cb860152ca5e262fd"}
ARCHIVES = {"KN": "Knossos", "PY": "Pylos", "MY": "Mycenae", "TH": "Thebes"}
UNITS = set("TVZSLMNPQ")
# remarks of the editors and marks that are no text
REMARKS = set("mut. vac. inf. sup. vest. vacat deest supra lat. sigillum vestigia pars sine regulis reliqua fragmentum "
              "v.↓ v.→ v. α β γ • •~• // / , ⌞ ⌟".split()) | {""}
SIGN = r"(?:\*\d+[a-zA-Z]*|[a-z]{1,3}\d?)"
WORD = re.compile(rf"(?:\*\d+|[a-z]{{1,3}}\d?)(?:-{SIGN})+")
PART = re.compile(r"-.*|.*-|[a-z*0-9-]+-[a-z0-9*-]*")                                       # a piece of a word
ETHNIC = re.compile(r"ethnic|inhabitant|(man|woman|men|women|people|person)s? (of|from) [A-Z‘']", re.I)
PERSON = re.compile(r"man's? ?name|personal name|name of (a )?man|male name|woman's name|shepherd's name|smith's name",
                    re.I)


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def source(name: str) -> list:
    """The pairs of a file of the local copy, which has to be the one with which the table was made."""
    raw = Path(os.environ["LINA_LINEARB_JS"]).with_name(name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[name]:
        raise SystemExit(f"R760: {name} is not the file with which the table was made")
    text = re.search(r"new Map\(\s*(\[.*\])\s*\)", raw.decode("utf-8"), re.S)[1]
    return json.loads(re.sub(r",(\s*[\]}])", r"\1", text))


def entries(tokens: list, formulae: set) -> list:
    """The words of a document that count, each once."""
    lines, erased, out = [[]], False, []
    for t in tokens:
        if t == "\n":
            lines.append([])
        elif t.strip() not in REMARKS:
            lines[-1].append(t.strip())
    for line in lines:
        words, number, unit = [], False, False                              # None among the words: a damaged one

        def close() -> None:
            if number and len(words) == 1 and words[0] and words[0] not in formulae:
                out.append(words[0])

        for i, t in enumerate(line):
            if t in "⟦⟧":
                erased = t == "⟦"
            elif erased or "[" in t or "]" in t:
                continue
            elif t.isdigit():
                if number and not unit:                                     # a second number: another row
                    close()
                    words = []
                number, unit = True, False
            elif t in UNITS:
                unit = True
            else:
                if number:
                    close()
                    words, number = [], False
                beside_a_break = line[i - 1:i] == ["]"] or line[i + 1:i + 2] == ["["]
                if WORD.fullmatch(t) and not beside_a_break:
                    words.append(t)
                elif PART.fullmatch(t):
                    words.append(None)
        close()
    return list(dict.fromkeys(out))


def persons() -> set:
    first = {}
    for _, e in source("lexicon.js"):
        word, gloss = (e.get("transcription") or "").strip(), (e.get("translation") or "").replace("’", "'")
        if word and gloss:
            first.setdefault(word, bool(PERSON.search(gloss)) and not ETHNIC.search(gloss))
    return {w for w, yes in first.items() if yes}


def lists() -> list:
    """[(archive, label, series, hand, [words])] of all tablets with a word that counts."""
    formulae = set(_load("r747_for_r760", "analysis/r747_headline_claims_reread.py").VOCABULARY)
    out = []
    for _, e in source("LinearBInscriptions.js"):
        archive, *rest = e["label"].split()
        words = entries(e["transliteratedWords"], formulae) if archive in ARCHIVES else []
        if words:
            out.append((archive, e["label"], re.sub(r"[(\[].*", "", rest[0]) if rest else "", e["scribe"] or "", words))
    return sorted(out, key=lambda x: (list(ARCHIVES).index(x[0]), x[1]))


def table(some: list, named: set) -> str:
    code = {}
    coded = lambda w: ("-".join(str(code.setdefault(s, len(code) + 1)) for s in w.split("-"))
                       + "p" * (w in named))
    head = ["# Linear B: which words stand together in the entries of one tablet, for the known cases of R760. Made by",
            "# analysis/r760_linear_b_lists.py from a local copy of linearb.xyz (commit 84e0b00) by the rule in its",
            "# head: the only whole word of a row with a number, words of accounts and formulae left out. Every sign",
            "# is a number, the same sign always the same, so that no text is given. p: the name of a person by the",
            "# site's lexicon (rough). hand: the scribe, where the site names one (at Knossos only).",
            "archive\ttablet\tseries\thand\twords"]
    return "\n".join(head + ["\t".join((a, label, series, hand, " ".join(map(coded, words))))
                             for a, label, series, hand, words in some]) + "\n"


def account(some: list, named: set) -> list:
    out = ["R760 -- THE LISTS OF LINEAR B (for the known cases)", ""]
    for a, name in ARCHIVES.items():
        mine = [words for archive, *_, words in some if archive == a]
        every = {w for words in mine for w in words}
        out.append(f"{name}: {len(mine)} tablets with a word that counts, {sum(len(w) > 1 for w in mine)} with two or "
                   f"more; {len(every)} different words, {sum(w.count('-') == 1 for w in every)} of two signs, "
                   f"{len(every & named)} names of persons by the lexicon; pairs of words on one tablet "
                   f"{sum(len(w) * (len(w) - 1) // 2 for w in mine)}")
    return out


def main(args: list) -> None:
    if not os.environ.get("LINA_LINEARB_JS"):
        sys.exit("R760: LINA_LINEARB_JS has to name LinearBInscriptions.js of a local copy of linearb.xyz. The table "
                 "that is made from it stands in reports/r760/linear_b_lists.tsv.")
    some, named = lists(), persons()
    if args[:1] == ["--show"]:
        for _, label, series, hand, words in some:
            if label.startswith(tuple(args[1:])):
                print(f"{label} ({series}, {hand or 'hand not given'}): " + ", ".join(words))
        return
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    OUT_TSV.write_bytes(table(some, named).encode("utf-8"))
    text = "\n".join(account(some, named)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
