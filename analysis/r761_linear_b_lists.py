"""
R761, THE LISTS OF LINEAR B: the towns of Crete, the names of persons and the words of the accounts (no Linear A here)
=====================================================================================================================

What for. The registered round R761 (docs/R761_WORDS_AND_TOWNS_REGISTRATION.md) holds the words of Linear A's accounts
against three lists of Linear B. This script makes them from a local copy of linearb.xyz (commit 84e0b00; it has no
licence and is not in the repository) and writes two small tables, so that the round itself needs no local file:
  reports/r761/towns_of_crete.tsv    79 places on the tablets of Knossos, each with its source
  reports/r761/linear_b_lists.tsv    names of persons (Knossos, Pylos, Thebes, Mycenae), words of the accounts, places
                                     on the tablets of Pylos
and an account of them in analysis/r761_linear_b_lists_results.txt. The tables hold words alone, no text and no gloss.
The rules were fixed on the lexicon, without a look at Linear A.

What a word is. Every entry of the lexicon has a short gloss, and notes that quote the literature ("Chadwick & Ventris
1973: anthroponym cf. ..."). Of a note only the head counts, up to "cf.", a tablet or a quotation. By these a word is a
person, a place, a people, a god, a common word, or not clear.

NAMES OF PERSONS at a place:
  R1  the gloss of every entry says so, and no head of a note says anything else;
  R2  at least one occurrence there that is neither beside a break nor erased;
  R3  no place and no adjective of a place by its form (a place, or a place with -jo or -ja);
  R4  never with several people: no VIR or MUL with a number above the count of the words that share it;
  R5  one name once: -qe is cut, a genitive in -o-jo or -a-o is cut to the name, a name with one ending more goes, and
      of names of three signs or more that differ in the last sign alone one is kept.
GREEK BEYOND DOUBT is a name that has one of the elements of Greek compounds in BEGIN and END or stands in PLAIN. The
author of the design made this list by reading the names, before any score of a name had been seen; no specialist has
judged it. Two names that an element had brought in by mistake, or perhaps so, are out again (NOT_SURE).
WORDS OF THE ACCOUNTS: gloss and heads name nothing but a common word; no place by its form; R2, and the last part of
R5. A few are loan-words (sesame, cumin); the list stands for what is written in Greek accounts beside the names.
By eye: of 60 of these words, drawn at random, none is a person or a place by its gloss (one is a month, one a feast);
of 60 names of Knossos and 45 of Pylos three are none (a town, a goddess, the ground of an allotment, all at Pylos).

THE TOWNS OF CRETE. A head says toponym and none says anthroponym, or no head says either and the gloss says place; R2;
the last part of R5; -de and -qe are cut. That gave 80. A reviewer found that a gloss "place" had been taken over from
another form of the word: six are no places at Knossos (OUT), and five places were missing (IN). The list is therefore
fixed by hand here, and every place has its source. Firth's table 11 (after Wilson 1977) and Jiménez Delgado's pages
were read; McArthur 1993, Documents 2 (Chadwick and Ventris 1973) and Ruijgh 1967 are named as the lexicon quotes them.

Usage: LINA_LINEARB_JS=<folder>/LinearBInscriptions.js r761_linear_b_lists.py
       (lexicon.js stands in the same folder; some seconds)
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r761"
TOWNS_TSV, LISTS_TSV = FOLDER / "towns_of_crete.tsv", FOLDER / "linear_b_lists.tsv"
OUT_RESULTS = ROOT / "analysis" / "r761_linear_b_lists_results.txt"
HASHES = {"LinearBInscriptions.js": "5c19300f81cffb3b83b5c79b6a7b8f565b8e895ae3365f293cccac58990a6119",
          "lexicon.js": "35f7f940c8f85de3ced3f10bff84c60767da829bd20b565cb860152ca5e262fd"}
ALL_PLACES = ("KN", "PY", "MY", "TH")

# ------------------------------------------------------------------------------------------ what a gloss or a note says
PERSON = re.compile(r"man's? ?name|personal name|name of (a )?man|male name|woman's name|shepherd's name|smith's name",
                    re.I)
PLACE = re.compile(r"place[- ]?name|toponym|name of (a )?(town|place)|\btown\b.*name", re.I)
PEOPLE = re.compile(r"ethnic|inhabitant|(man|woman|men|women|people|person)s? (of|from) [A-Z‘']", re.I)
GOD = re.compile(r"\bgod|deity|goddess", re.I)
WORD = re.compile(r"(\*\d+|[a-z][a-z0-9]*)(-(\*\d+|[a-z][a-z0-9]*))+")
NUMBER = re.compile(r"\d+")
CUT = re.compile(r"\s(cf\.|KN\b|PY\b|TH\b|MY\b|TI\b|Appears|OVIS|AES|VIR|MUL|OLE|CROC|LANA|GRA|HORD|FAR|DA:|TELA|BOS|"
                 r"SUS|CAP|TUN|BIG|EQU|Chadwick|McArthur|Ilievski|Ruijgh|\(see)|\"\"|\[\[")
LEAD = re.compile(r"^(?:[\s\"'(]|\d\.|\(?(?:KN|PY|TH|MY) ?\w*\)?|possibly|probably|perhaps|uncertain|plausible|"
                  r"doubtful|likely|male|female|masculine|feminine|an?\b|the\b|name\b(?= of a (?:man|woman)))+", re.I)
FIRST = re.compile(r"(anthroponym|antrop[oó]nimo|personal name|proper name|collector)|(toponym|place[- ]name)|"
                   r"(theonym|\bgod|\bdeity|divine)|(ethnic|patronymic)|(obscure|description|epithet|\btitle)", re.I)
FORM = re.compile(r"(genitive|dative|locative|allative|ablative|nominative|instrumental|accusative|variant|plural|"
                  r"singular|defective|incorrect|spelling|error|feminine|not a variant|recipient)", re.I)
KINDS = ("person", "place", "god", "people", "unclear")
ENDINGS = set("jo o ne no ni te to ti e i we wo wi qe ta de do di ke ko re ro me mo".split())
VOWEL_OF = {"a2": "a", "a3": "i", "ai": "i", "au": "u", "pu2": "u", "ra2": "a", "ra3": "i", "ro2": "o", "ta2": "a",
            "pa3": "a", "sa2": "a"}

# ------------------------------------------------------------------------------------ names that are Greek beyond doubt
BEGIN = tuple("a-pi- e-u- e-u-ru- pe-ri- po-ru- pi-ro- ra-wo- wa-tu- ma-na-si- a-re-ki- a-re-ke- a-ko-ro- o-ku-na- "
              "na-u- te-o- ki-ri-jo-".split())
END = tuple("-me-de -da-mo -ra-wo -qo-ta -ke-re-we -na-wo -to-wo -no-o -do-to -me-no -me-ne -we-ko -wo-ko -o-ko -do-ko "
            "-po-to-re-mo -ke-ne -pa-mo -ti-ja-no -ti-ja-no-re -re-ma-wo".split())
PLAIN = set(
    "a-ko-to a-ni-ja-to a-ta-no a3-ta-ro-we a3-ta-ro a3-to da-i-qo-ta e-ru-to-ro ka-ri-se-u ka-ri-si-jo ka-ro-qo ka-to "
    "ke-ra-me-ja ke-sa-do-ro ke-sa-da-ra ko-ma-we-te ko-ma-we pa-di-jo pe-re-qo-ta po-ri-wo ta-su we-we-si-jo zo-wi-jo "
    "ku-pe-se-ro o-pi-ri-mi-ni-jo me-to-re me-to-re-i o-na-se-u ka-sa-to ka-ra-u-ko e-ko-to de-u-ka-ri-jo te-se-u "
    "po-ro-te-u o-re-ta ka-ra-u-ja e-ki-no pe-ta-ro ru-ko-ro ta-mi-je-u ta-ti-qo-we-u ko-so-u-to ke-re-te-u e-pi-ja-ta "
    "i-do-me-ne-ja i-do-me-ni-jo a-ka-ta-jo a-ke-ta a-no-ra-ta ne-o-ta o-te-se-u ta-ra-ma-ta pu-ra-ta di-wo di-u-ja-wo "
    "di-wi-ja a-mu-ta-wo a-te-mi-to e-u-me-ta pe-ri-te-u te-ra-po-ti re-u-ka-ta a-re-ko-to-re a-ne-mo-i-je-re-ja "
    "me-ri-wa-ta te-wa-jo a-no-ke-we a-ti-ja-wo ma-ka-ta ku-ke-re-u mo-re-u to-ke-u wo-ne-wa a-pe-ri-ta-wo e-ke-ra2-wo "
    "e-ta-wo-ne-u e-te-wa a-ma-ru-ta ko-ki-jo wi-ti-mi-jo pu2-si-ja-ko pu2-ke-qi-ri pu2-ke-qi-ri-ne-ja di-du-mo "
    "na-su-to si-mi-te-u ka-u-no".split())
NOT_SURE = {"sa-ke-re-u": "its dative sa-ke-re-we (PY Ea 56, Ea 304) only looks like a name in -ke-re-we",
            "a-ke-re-we": "perhaps a dative like it (PY Un 1193)"}

# ------------------------------------------------------------------------------------------------ the towns, from print
FIRTH, JIMENEZ = "Firth 2016, 389, table 11", "Jiménez Delgado 2024"
OUT = {"a3-ki-po": "a person at Knossos (KN U 4478); the place a3-ki-po-de stands at Pylos (PY Mb 1397)",
       "e-ra-to": "a person at Knossos (KN Dc 1359); the place e-ra-to-de stands at Pylos (PY Vn 20)",
       "te-ko-to-ne": "carpenters (KN Am 826)", "o-no": "ass, or payment", "ri-no": "flax",
       "a-ta-na-po-ti-ni-ja": "to the Mistress of Athana, a goddess (KN V 52)"}
IN = ("a-ka", "e-ra", "su-ki-ri-ta", "ti-ri-to", "wi-na-to")
TABLE_11 = set("da-wo da-*22-to e-ko-so e-ra pa-i-to su-ri-mo pu-na-so ra-ja ra-su-to ra-to ri-jo-no do-ti-ja a-ka "
               "pu-so qa-mo qa-ra ru-ki-to ti-ri-to u-ta-no o-du-ru-we *56-ko-we si-ra-ro wa-to a-mi-ni-so ko-no-so "
               "se-to-i-ja ku-ta-to tu-ni-ja tu-ri-so".split())             # its o-du-ru-wo is o-du-ru-we on KN C 902
BY_JIMENEZ = {**dict.fromkeys("ku-ta-to ku-ta-i-to pa-i-to qa-na-no-to ra-to ru-ki-to sa-na-to ti-ri-to wa-to "
                              "wi-na-to".split(), "437, table 1"),
              "da-*22-to": "434", "ra-su-to": "434", "su-ki-ri-ta": "438"}
OTHER_PRINT = {"ku-do-ni-ja": "Montecchi 2019, 331", "di-ka-ta": "Davis 2025, 50"}
QUOTED = (("McArthur 1993", re.compile(r"(?<!as )McArthur 1993")),                 # not "as McArthur 1993 notes"
          ("Documents 2", re.compile(r"Chadwick & Ventris 19(?:73|59): (?:\d\. )?(?:\(KN \w+\) )?"
                                     r"(?:perhaps |possibly a )?toponym")),
          ("Documents 2", re.compile(r"Chadwick & Ventris 1973: 1\. (?:anthroponym 2\. toponym|toponym)")),
          ("Ruijgh 1967", re.compile(r"Ruijgh 1967: toponym")))
REMARK = {"*47-da": "plausible (McArthur 1993)",
          "a-ka-wi-ja": "Achaia, a Greek name; the lexicon's note: name of a feast",
          "da-te-we-ja": "uncertain (McArthur 1993); perhaps a trade (Documents 2)",
          "e-sa-re-we": "no printed source at hand", "ka-so": "Documents 2 for Knossos: name of a material?",
          "ka-u-da": "doubtful (McArthur 1993)", "ku-ta-i-to": "another spelling of ku-ta-to",
          "me-ra": "plausible (McArthur 1993)", "o-na": "plausible (McArthur 1993)",
          "sa-pa-ka-te-ri-ja": "or: animals for sacrifice", "si-pe-we": "uncertain (McArthur 1993)",
          "to-ni": "uncertain (McArthur 1993); meaning obscure (Documents 2)"}


# ------------------------------------------------------------------------------------------------- the two local files
def js_map(path: Path) -> list:
    m = re.search(r"new Map\(\s*(\[.*\])\s*\)", path.read_text(encoding="utf-8"), re.S)
    return json.loads(re.sub(r",(\s*[\]}])", r"\1", m[1]))


def documents(folder: Path) -> list:
    """[(place, label, lines of tokens)]"""
    out = []
    for _, e in js_map(folder / "LinearBInscriptions.js"):
        lines = [[]]
        for t in e["transliteratedWords"]:
            if t == "\n":
                lines.append([])
            elif t.strip() and t.strip() not in ("/", ","):
                lines[-1].append(t.strip())
        out.append((e["label"].split()[0], e["label"], lines))
    return out


def heads(note: str) -> set:
    """The designations at the head of a note. One that weighs two ("toponym or anthroponym?") gives both. A part that
    has no word for a kind is a common word, if it says anything at all."""
    t = note.strip()
    t = t.split(": ", 1)[1] if ": " in t[:80] else t
    if t.startswith("(as "):                                                             # only how the word is written
        return set()
    out = set()
    for part in re.split(r"\s\d\.\s|^1\.\s|\bor\b|;", CUT.split(t)[0] if CUT.search(t) else t):
        s = LEAD.sub("", (part or "").strip()).strip(" .,?\"'")
        if not re.search(r"\b[a-z]{3,}", s) or FORM.match(s) and "toponym" not in s:      # a scholar, a year, a case
            continue
        m = FIRST.search(s)
        out.add(KINDS[m.lastindex - 1] if m else "other")
    return out


def gloss(entry: dict):
    t = (entry.get("translation") or "").replace("’", "'").strip()
    if not t or ": " in t[:40] and re.match(r"[A-Z]", t):                             # none, or one that repeats a note
        return None
    return next((k for k, r in (("people", PEOPLE), ("person", PERSON), ("place", PLACE), ("god", GOD)) if r.search(t)),
                "other")


def lexicon(folder: Path) -> tuple:
    """({word: (kinds by the glosses, kinds by the heads of the notes)}, {word: its notes})"""
    kinds, notes = collections.defaultdict(lambda: (set(), set())), collections.defaultdict(list)
    for _, e in js_map(folder / "lexicon.js"):
        w = (e.get("transcription") or "").strip()
        if w:
            kinds[w][0].update({gloss(e)} - {None})
            for n in e.get("interpretations") or []:
                kinds[w][1].update(heads(str(n)))
                notes[w].append(str(n))
    return dict(kinds), notes


def occurrences(docs: list) -> dict:
    """{word: [(place, whole, with several people)]}; an occurrence is whole if it is neither beside a break nor
    erased."""
    out = collections.defaultdict(list)
    for place, _, lines in docs:
        for line in lines:
            erased, since = False, 0
            for i, x in enumerate(line):
                if x in ("⟦", "⟧"):
                    erased = x == "⟦"
                elif NUMBER.fullmatch(x):
                    since = 0
                if not WORD.fullmatch(x):
                    continue
                since += 1
                before, after = line[i - 1] if i else "", line[i + 1] if i + 1 < len(line) else ""
                broken = (before.endswith("]") or after.startswith("[") or after.startswith("-") and len(after) > 1
                          or before.endswith("-") and len(before) > 1)
                number = line[i + 2] if i + 2 < len(line) else ""
                several = (after in ("VIR", "MUL") and NUMBER.fullmatch(number) is not None and int(number) > since
                           and "]" not in line[max(0, i - since):i])
                out[x].append((place, not broken and not erased, several))
    return out


# ----------------------------------------------------------------------------------------------------------- the lists
def vowel(sign: str) -> str:
    return VOWEL_OF.get(sign) or (sign[-1] if sign[-1] in "aeiou" else "")


def bare(sign: str) -> str:
    return re.sub(r"[aeiou]\d?$", "", sign)


def base(word: str) -> str:
    """A name without -qe and without the ending of a genitive in -o-jo or -a-o."""
    p = word.split("-")
    if len(p) > 2 and p[-1] == "qe":
        p = p[:-1]
    if len(p) > 2 and (p[-1] == "jo" and vowel(p[-2]) == "o" or p[-1] == "o" and vowel(p[-2]) == "a"):
        p = p[:-1]
    return "-".join(p)


def once(words) -> list:
    """Of words of three signs or more with the same signs but the last, the first in the order of the alphabet."""
    front = {}
    for w in sorted(words):
        p = tuple(w.split("-"))
        front.setdefault(p[:-1] if len(p) >= 3 else (p,), w)
    return sorted(front.values())


def greek_beyond_doubt(forms) -> bool:
    return not NOT_SURE.keys() & set(forms) and any(
        w in PLAIN or w.startswith(BEGIN) and w.count("-") >= 3 or w.endswith(END) and w.count("-") >= 2 for w in forms)


class Lists:
    """The lists by the rules in the head of this file."""

    def __init__(self, folder: Path):
        self.kinds, self.notes = lexicon(folder)
        self.at = occurrences(documents(folder))
        places = {re.sub(r"-(de|qe)$", "", w) for w, (g, h) in self.kinds.items() if WORD.fullmatch(w)
                  and "person" not in h and ("place" in h or "place" in g and not h & {"god", "people"})}
        self.by_rule = {w for w in places if WORD.fullmatch(w)}
        self.places = self.by_rule | set(IN)
        self.fronts = collections.defaultdict(set)
        for t in self.places:
            *front, last = t.split("-")
            self.fronts[tuple(front)].add(last)

    def whole(self, word: str, places) -> bool:
        return any(p in places and whole for p, whole, _ in self.at.get(word, ()))

    def of_a_place(self, word: str) -> bool:
        """Whether a word is a place, or a place with -jo or -ja after its last sign or that sign with the vowel i."""
        if word in self.places:
            return True
        p = word.split("-")
        for cut in (1, 2):
            if len(p) - cut < 2 or p[-1] not in ("jo", "ja", "i") or cut == 2 and p[-2] not in ("jo", "ja"):
                continue
            stem, last = tuple(p[:-cut - 1]), p[-cut - 1]
            if any(last == b or vowel(last) == "i" and bare(last) == bare(b) for b in self.fronts.get(stem, ())):
                return True
        return False

    def names(self, place: str) -> dict:
        """{name: all its forms}"""
        kept = [w for w, (g, h) in sorted(self.kinds.items()) if g == {"person"} and not h - {"person"}
                and self.whole(w, (place,)) and not self.of_a_place(w) and not self.of_a_place(base(w))
                and not any(several for _, _, several in self.at[w])]
        forms, have = collections.defaultdict(list), {base(w) for w in kept}
        for w in kept:
            forms[base(w)].append(w)
        for b in sorted(forms, key=lambda b: (-b.count("-"), b)):
            *front, last = b.split("-")
            if len(front) > 1 and last in ENDINGS and "-".join(front) in have:
                forms["-".join(front)] += forms.pop(b)
        left = once(forms)
        for b in sorted(set(forms) - set(left)):
            forms[next(x for x in left if x.count("-") > 1 and x.split("-")[:-1] == b.split("-")[:-1])] += forms.pop(b)
        return dict(sorted(forms.items()))

    def towns_by_rule(self, place: str) -> list:
        return once({t for t in self.by_rule if any(self.whole(t + e, (place,)) for e in ("", "-de", "-qe"))})

    def words(self) -> list:
        return once({re.sub(r"(-[^-]+-[^-]+)-qe$", r"\1", w) for w, (g, h) in self.kinds.items() if WORD.fullmatch(w)
                     and g == {"other"} and h <= {"other"} and self.whole(w, ALL_PLACES) and not self.of_a_place(w)})

    def towns_of_crete(self) -> dict:
        """{place: (sources, remark)}"""
        by_rule = self.towns_by_rule("KN")
        if not set(OUT) <= set(by_rule) or set(IN) & set(by_rule):
            raise SystemExit("R761: the rule no longer gives the list that the reviewer corrected")
        out = {}
        for t in sorted(set(by_rule) - set(OUT) | set(IN)):
            notes = " | ".join(n for e in ("", "-de", "-qe") for n in self.notes.get(t + e, ()))
            quoted = list(dict.fromkeys(name for name, r in QUOTED if r.search(notes)))
            sources = ([FIRTH] if t in TABLE_11 else []) + ([f"{JIMENEZ}, {BY_JIMENEZ[t]}"] if t in BY_JIMENEZ else [])
            sources += [OTHER_PRINT[t]] if t in OTHER_PRINT else []
            sources += ["the lexicon after " + ", ".join(quoted)] if quoted else []
            out[t] = ("; ".join(sources) or "the lexicon's gloss alone", REMARK.get(t, ""))
        return out


# ----------------------------------------------------------------------------------------------------------- the tables
def tables(folder: Path) -> tuple:
    """The text of the two tables."""
    x = Lists(folder)
    towns = x.towns_of_crete()
    out = ["# Places of Crete on the tablets of Knossos, for R761. Made by analysis/r761_linear_b_lists.py: the places",
           "# in linearb.xyz's lexicon (commit 84e0b00) that stand whole on a tablet of Knossos, without six that are",
           "# no places there and with five that the rule had missed. -de ('to') and -qe ('and') are cut.",
           "town\tsource\tremark", *("\t".join((t, *v)) for t, v in towns.items())]
    rows = [(f"name, {full}", w, "yes" if greek_beyond_doubt((w, *forms)) else "")
            for place, full in (("KN", "Knossos"), ("PY", "Pylos"), ("TH", "Thebes"), ("MY", "Mycenae"))
            for w, forms in x.names(place).items()]
    rows += [("word of the accounts", w, "") for w in x.words()]
    rows += [("place, Pylos", w, "") for w in x.towns_by_rule("PY") if w not in towns]
    lists = ["# Lists of Linear B for R761, made by analysis/r761_linear_b_lists.py from linearb.xyz (commit 84e0b00)",
             "# by the rules in its head: names of persons at four places, words of the accounts of all four, and",
             "# places on the tablets of Pylos. greek_beyond_doubt: the name has an element of a Greek compound or is",
             "# a plain Greek name, as the author of the design judged by eye; no specialist has gone over the list.",
             "list\tword\tgreek_beyond_doubt", *map("\t".join, rows)]
    return "\n".join(out) + "\n", "\n".join(lists) + "\n"


def account(towns: str, lists: str) -> str:
    """What the tables hold, and what was changed by hand."""
    read = lambda text: [x.split("\t") for x in text.splitlines() if not x.startswith("#")][1:]
    rows, number, sure = read(towns), collections.Counter(), collections.Counter()
    for name, _, greek in read(lists):
        number[name] += 1
        sure[name] += bool(greek)
    having = lambda what: [t for t, source, _ in rows if what in source]
    return "\n".join([
        "R761 -- THE LISTS OF LINEAR B (made from linearb.xyz, commit 84e0b00; no Linear A here)", "",
        *(f"{name}: {n}" + (f", of them Greek beyond doubt {sure[name]}" if sure[name] else "")
          for name, n in number.items()),
        "not taken for Greek beyond doubt, though an element had brought them in:",
        *(f"   {name}: {why}" for name, why in NOT_SURE.items()), "",
        f"TOWNS OF CRETE: {len(rows)}. By the rule there were {len(rows) - len(IN) + len(OUT)}.", "taken out by hand:",
        *(f"   {t}: {why}" for t, why in OUT.items()),
        "put in by hand: " + ", ".join(IN), "sources (a town can have several):",
        *(f"   {name}: {len(having(what))}" for name, what in (
            ("Firth 2016, table 11, after Wilson 1977", FIRTH), ("Jiménez Delgado 2024", JIMENEZ),
            ("Montecchi 2019", "Montecchi"), ("Davis 2025", "Davis"),
            ("McArthur 1993, as the lexicon quotes it", "McArthur"),
            ("Documents 2, as the lexicon quotes it", "Documents 2"),
            ("Ruijgh 1967, as the lexicon quotes it", "Ruijgh"))),
        f"   the lexicon's gloss alone: {', '.join(having('alone'))}",
        "with a doubt or a remark: " + "; ".join(f"{t} ({remark})" for t, _, remark in rows if remark)]) + "\n"


def folder_of_the_files() -> Path:
    path = os.environ.get("LINA_LINEARB_JS")
    if not path or not Path(path).is_file():
        raise SystemExit("R761: LINA_LINEARB_JS must name the file LinearBInscriptions.js of linearb.xyz (lexicon.js "
                         "beside it)")
    folder = Path(path).parent
    for name, want in HASHES.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != want:
            raise SystemExit(f"R761: {name} is not the file of commit 84e0b00")
    return folder


def main() -> None:
    towns, lists = tables(folder_of_the_files())
    text = account(towns, lists)
    FOLDER.mkdir(parents=True, exist_ok=True)
    for path, content in ((TOWNS_TSV, towns), (LISTS_TSV, lists), (OUT_RESULTS, text)):
        path.write_bytes(content.encode("utf-8"))
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
