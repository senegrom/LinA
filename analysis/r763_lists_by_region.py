"""
R763, THE LISTS -- OLD NAMES OF PLACES ROUND THE AEGEAN BY REGION, WRITTEN AS A SCRIBE OF LINEAR B WOULD WRITE THEM
===================================================================================================================

Makes two tables in reports/r763/ from the gazetteer Pleiades (pleiades.stoa.org, CC BY 3.0; its tables of names and of
places as they stood on 25 December 2026): lists_by_region.tsv, the names that count, and taken_out.tsv, those that are
plainly Greek or Latin. analysis/r763_places_by_region.py counts on them; it needs neither this program nor the
gazetteer. The names, their spelling and their regions were fixed before any two lists were compared (the hash FIXED).

THE RULES
1. Places: settlements, forts, ports, demes, islands, mountains, rivers, springs, lakes, capes and places of unknown
   kind; no sanctuaries, seas, roads, peoples and provinces. Thirteen regions by coordinates (regions.tsv). A place
   without coordinates counts if its number belongs to a map of the Barrington Atlas that shows one region alone; there
   are such maps for seven of the thirteen.
2. Names: the forms in Latin letters that were in use between 750 BC and AD 300, or that the compilers of the Atlas give
   without a date (mostly rivers, capes and mountains). One word, no name from a tablet, no modern one.
3. One name for each place: the first that is not plainly Greek or Latin, Greek forms before Latin ones, then in the
   order of the title. "Plainly" means that a speaker of Greek would have understood it: elements.tsv has 151 groups of
   elements, made from all names in alphabetical order, without their regions. So Kyparissos is out, and Olynthos.
4. The spelling is that of Linear B's scribes, by the rules of R748 in short: spell(). Names of one region that differ
   in the last sign only count once, as in R761. A known flaw: ae and oe of Latin forms are read as two vowels if the
   name has no other mark of Latin (plataea, euboea; some 20 names).
5. greek: the name in Greek letters, where the gazetteer has it and it agrees but for the ending. eta_as_a: the signs if
   every eta of that form were an a, to see how much of the e can be the dialect of the later writers.

The results file has the sizes, and the trial of the spelling on 52 names that are known from tablets and from later
writing (pairs.tsv).

Usage: r763_lists_by_region.py     needs LINA_PLEIADES, the folder with pleiades-names-latest.csv.gz and
                                   pleiades-places-latest.csv.gz of that day; standard library; some seconds
"""
from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import os
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r763"
OUT_LISTS, OUT_TAKEN = FOLDER / "lists_by_region.tsv", FOLDER / "taken_out.tsv"
OUT_RESULTS = ROOT / "analysis" / "r763_lists_by_region_results.txt"
NAMES, PLACES = "pleiades-names-latest.csv.gz", "pleiades-places-latest.csv.gz"
GAZETTEER = {NAMES: "16466262d952482e8b14a132c07810e7153a392157d12f8bfb73977c8543e8e3",
             PLACES: "93ac865dd766dc68214d589f589956bbd5a89016fa619fe9dd921c2d95116a0d"}
FIXED = "28511fa8c2b6fbc2a3677e728aeae0f927dd88a1409ffb8febf495c736047847"                          # see fixed_part()

OLD = {"archaic", "classical", "hellenistic-republican", "roman"}                                  # 750 BC to AD 300
KINDS = {"settlement", "urban", "fortified-settlement", "fort", "fort-2", "station", "port", "acropolis", "deme-attic",
         "island", "archipelago", "mountain", "hill", "river", "spring", "lake", "cape", "peninsula", "unknown",
         "unlocated"}
NEVER = {"people", "road", "province", "province-2", "false toponym", "church", "church-2", "villa", "aqueduct",
         "sanctuary", "water-open"}
LANGUAGES = {"", "grc", "grc-Latn", "la", "akk", "el", "en", "hbo"}          # as marked there; some marks are wrong
COMPILERS = re.compile(r"\b(Bennet|Reger|Camp|Fossey|Morin|Borza|Foss|Mitchell|Traill|Bagnall|Wilkes|Rupp|Siewert|Kopp"
                       r"|Gatier|Sinclair|Murray|Wilson|Drew Bear|Isaac|Parker|Meyers)\b")
KIND_OF_PLACE = re.compile(r"\b(pr|m|mons|ins|inss|insula|insulae|fl|fluvius|sinus|l|lacus|promunturium|promontorium"
                           r"|promonturium)\b\.?")


def table(name: str) -> list:
    with (FOLDER / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))


# ----------------------------------------------------------------------------------------- the places and their regions
def regions() -> dict:
    """{region: (the maps that show it alone, its outlines)}, in the order in which they are tried"""
    points = lambda text: [tuple(map(float, p.split())) for p in text.split(", ")]
    return {r["region"]: (r["maps"].split(), [points(x) for x in r["outlines"].split("; ")])
            for r in table("regions.tsv")}


def inside(x: float, y: float, outline: list) -> bool:
    hit = False
    for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def region_of(place: dict, drawn: dict) -> str | None:
    number, lat, long = place["id"], place["reprLat"], place["reprLong"]
    for name, (maps, outlines) in drawn.items():
        if lat and any(inside(float(long), float(lat), x) for x in outlines):
            return name
        if not lat and len(number) == 6 and number[:3] in maps:
            return name
    return None


# ------------------------------------------------------------------------------------------------------------ the names
def plain(text: str) -> str:
    """Small letters without accents."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def forms(record: dict) -> list:
    """The forms of one record of a name: parts set off by a comma or a stroke, without 'Pr.', 'M.', 'Ins.' and the
    like."""
    out = []
    for part in re.split(r"[,/;]", record["nameTransliterated"]):
        text = re.sub(r"\s+", " ", re.sub(r"[?*'’]", "", KIND_OF_PLACE.sub(" ", plain(part))))
        out.append(re.sub(r"\((\w+)\)", r"\1", text).strip(" ."))
    return [x for x in out if re.fullmatch(r"[a-z]+", x)]


def ancient(record: dict) -> bool:
    if record["nameLanguage"] not in LANGUAGES:
        return False
    if record["timePeriodsKeys"]:
        return bool(OLD & set(record["timePeriodsKeys"].split(",")))
    return record["nameLanguage"] in ("", "grc", "la") and bool(COMPILERS.search(record["creators"]))


def names_of(place: dict, records: list) -> list:
    """The ancient names of a place in the order in which they are tried."""
    title, found = re.sub(r"[*?()]", "", plain(place["title"])), {}
    for record in filter(ancient, records):
        for name in forms(record):
            at = title.find(name)
            key = (record["nameLanguage"] == "la", at if at >= 0 else 999)
            found[name] = min(found.get(name, key), key)
    return sorted(found, key=found.get)


def greek_letters(name: str) -> str:
    """Latin letters and endings turned into those for Greek ones."""
    if re.search(r"c(?!h)|(us|um|ae)$", name):
        name = re.sub(r"(?<![aeo])us$", "os", name.replace("ae", "ai").replace("oe", "oi"))
        name = re.sub(r"um$", "on", name)
    name = re.sub(r"c(?!h)", "k", name)
    for a, b in (("sh", "s"), ("q", "k"), ("j", "i"), ("f", "ph"), ("v", "u"), ("kh", "ch")):
        name = name.replace(a, b)
    return name


def elements() -> list:
    return [(re.compile(r["pattern"]), r["language"], r["meaning"]) for r in table("elements.tsv")]


def understood(name: str, groups: list) -> tuple | None:
    """(language, meaning) of the first element by which a name counts as plainly Greek or Latin"""
    return next(((language, meaning) for pattern, language, meaning in groups if pattern.search(name)), None)


# --------------------------------------------------------------------------------------------------------- the spelling
VOWELS, STOPS = "aeiou", "ptkdqz"                                      # z is written like a stop before a consonant
WRITTEN = {("m", "n"), ("w", "r"), ("s", "m"), ("n", "w")}                             # a-mi-ni-so, wi-ri-za, do-so-mo


def sounds(name: str) -> list:
    """The name as vowels (a e i o u) and consonants (p t k d q z s m n r w j)."""
    for a, b in (("rrh", "r"), ("rh", "r"), ("ph", "p"), ("th", "t"), ("ch", "k"), ("x", "ks"), ("b", "p"), ("g", "k"),
                 ("l", "r"), ("h", "")):
        name = name.replace(a, b)
    out, i = [], 0
    while i < len(name):
        two = name[i:i + 2]
        if two == "ou":                                                                         # one vowel, written u
            out.append("u")
        elif two == "ei":                                     # one vowel, written e; before a vowel its i is heard as j
            out += ["e", "j"] if name[i + 2:i + 3] in tuple("aeiouy") else ["e"]
        else:
            out.append("u" if name[i] == "y" else name[i])
        i += 2 if two in ("ou", "ei") else 1
    return [x for k, x in enumerate(out) if x in VOWELS or not k or x != out[k - 1]]           # double consonants once


def spell(name: str) -> str:
    """The signs of Linear B, joined by hyphens. A consonant before a vowel gives one sign. A stop before a consonant is
    written with the next vowel of the word, and so are m before n, w before r, s before m and n before w; other
    consonants before a consonant, and every consonant at the end, are not written. After i before a vowel comes j,
    after u w (e-re-ti-ri-ja). A second vowel has a sign of its own (pa-i-to), but the i of the plurals in -ai and -oi
    has none (te-qa, Thebes)."""
    heard, seq = sounds(re.sub(r"(?<=[a-z][ao])i$", "", name)), []
    for i, x in enumerate(heard):
        glide = x in "iu" and i + 1 < len(heard) and heard[i + 1] in VOWELS and heard[i + 1] != x
        if not (glide and i and heard[i - 1] in VOWELS):                                 # -aia is -a-ja, but -ia -i-ja
            seq.append(x)
        if glide:
            seq.append("j" if x == "i" else "w")
    out = []
    for i, x in enumerate(seq):
        after = seq[i + 1:]
        if x in VOWELS:
            if not i or seq[i - 1] in VOWELS:
                out.append(x)
        elif any(y in VOWELS for y in after):
            if after[0] in VOWELS:
                vowel = after[0]
            elif x in STOPS or (x, after[0]) in WRITTEN:
                vowel = {"j": "i", "w": "u"}.get(after[0]) or next(y for y in after if y in VOWELS)
            else:
                continue
            out.append(vowel if x + vowel in ("ji", "wu") else x + vowel)
    return "-".join(out)


def front(word: str):
    """What makes two names one: all signs but the last; of two signs both."""
    return tuple(word.split("-")[:-1]) if word.count("-") > 1 else word


# ------------------------------------------------------------------------------------------- the forms in Greek letters
LATIN = {**dict(zip("αβγδεζηικλμνοπρσςτυωϝ", "abgdezEiklmnoprsstuow")), "θ": "t", "ξ": "ks", "φ": "p", "χ": "k",
         "ψ": "ps"}


def bare(name: str) -> str:
    """What the two alphabets have in common: no h, double letters once, y as u, g before g and k as n."""
    for a, b in (("ch", "k"), ("x", "ks"), ("h", ""), ("y", "u")):
        name = name.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", re.sub(r"g(?=[gk])", "n", name))


def in_greek(name: str, records: list) -> tuple:
    """(the word in Greek letters, the same in Latin ones with E for eta) of the first record that agrees with the name
    in all but the last three letters; two empty ones if there is none"""
    want = bare(name)
    same = max(3, len(want) - 3)
    for record in records:
        if record["nameLanguage"] != "el":                                                               # modern Greek
            for word in record["nameAttested"].split():
                latin = "".join(LATIN.get(c, "") for c in plain(word))
                if latin and bare(latin.lower())[:same] == want[:same]:
                    return word, latin
    return "", ""


def with_a(name: str, latin: str) -> str:
    """The name with a for every eta of the Greek form; the vowels of the two are gone through side by side, as long as
    they agree (an ei of the name is no eta)."""
    out, places = list(name), [i for i, c in enumerate(name) if c in "aeiouy"]
    for i, vowel in zip(places, (c for c in latin if c in "aeiouE")):
        if vowel.lower() != name[i].replace("y", "u") or vowel == "E" and name[i:i + 2] == "ei":
            break
        if vowel == "E":
            out[i] = "a"
    return "".join(out)


# ----------------------------------------------------------------------------------------------------------- the tables
def read(folder: Path, name: str) -> list:
    path = folder / name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != GAZETTEER[name]:
        raise SystemExit(f"R763: {name} is not there, or not the file of 25 December 2026")
    csv.field_size_limit(10 ** 7)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build(folder: Path) -> tuple:
    """(the rows that count, the rows taken out, {region: what became of its places})"""
    drawn, groups, records = regions(), elements(), collections.defaultdict(list)
    for r in read(folder, NAMES):
        records[r["pid"]].append(r)
    kept, taken, fate = {k: {} for k in drawn}, set(), {k: collections.Counter() for k in drawn}
    for place in read(folder, PLACES):
        kinds = {k.strip() for k in place["featureTypes"].split(",")}
        region = region_of(place, drawn)
        if not region or not kinds & KINDS or kinds & NEVER or place["title"].startswith("Withdrawn"):
            continue
        mine, what = records[place["path"]], "no ancient name of one word"
        for name in map(greek_letters, names_of(place, mine)):
            plainly, written = understood(name, groups), spell(name)
            if plainly:
                taken.add((region, name, written, place["id"], *plainly))
                what = "plainly Greek or Latin"
            elif "-" in written:
                greek, latin = in_greek(name, mine)
                at = [f"{float(x):.4f}" if x else "" for x in (place["reprLat"], place["reprLong"])]
                row = (region, name, written, place["id"], ",".join(sorted(kinds & KINDS)), *at, greek,
                       spell(with_a(name, latin)) if greek else "")
                what = "counts" if kept[region].setdefault(front(written), row) is row else "written like another"
                break
        fate[region][what] += 1
    return [r for k in kept for r in sorted(kept[k].values())], sorted(taken), fate


def fixed_part(rows: list) -> str:
    """The hash of what was fixed before the first comparison: region, name, written, pleiades and kinds of all rows."""
    return hashlib.sha256("".join("\t".join(r[:5]) + "\n" for r in rows).encode("utf-8")).hexdigest()


def trial_of_the_spelling() -> dict:
    """How many signs of the names in pairs.tsv come out as the scribes have them, without the last one, which does not
    count. Of an adjective (ku-pi-ri-jo, of Cyprus) only the name in it is compared, without its last vowel."""
    out = {}
    for r in table("pairs.tsv"):
        want, got = r["base"].split("-"), spell(r["greek"]).split("-")
        if r["base"] == r["tablet"]:
            want, got = want[:-1], got[:-1]
        else:
            got = got[:len(want)]
            if len(got) == len(want):
                got[-1] = got[-1][:-1] + want[-1][-1]
        both = [(a.rstrip("23"), b) for a, b in zip(want, got)]
        for place in ("all", "Knossos" if r["site"] == "KN" else "the mainland"):
            out.setdefault(place, collections.Counter()).update(
                names=1, signs=max(len(want), len(got)), same=sum(a == b for a, b in both),
                consonant=sum(a[:-1] == b[:-1] for a, b in both), vowel=sum(a[-1] == b[-1] for a, b in both))
    return out


HEAD = """# Old names of places by region, for R763 (analysis/r763_lists_by_region.py has the rules). The names and the
# coordinates are taken from Pleiades, a gazetteer of past places, pleiades.stoa.org, licence CC BY 3.0
# (creativecommons.org/licenses/by/3.0), as it stood on 25 December 2026; the page pleiades.stoa.org/places/(number)
# names those who worked on a place. Changed here: """
LISTS_HEAD = HEAD + """one name is chosen for each place, in small Latin letters
# without accents. written: the name as a scribe of Linear B would write it. greek: the name in Greek letters, where the
# gazetteer has it. eta_as_a: the signs if every eta of that form were an a.
region\tname\twritten\tpleiades\tkinds\tlat\tlong\tgreek\teta_as_a"""
TAKEN_HEAD = HEAD + """the names that elements.tsv takes for plainly Greek or Latin, which
# do not count; language and meaning are those of the first element that a name has.
region\tname\twritten\tpleiades\tlanguage\tmeaning"""


def text(rows: list, taken: list, fate: dict, trial: dict) -> str:
    share = lambda n, t: f"{100 * n / t['signs']:.0f}%"
    out = ["R763, THE LISTS -- OLD NAMES OF PLACES BY REGION, FROM THE GAZETTEER PLEIADES", "",
           f"{len(rows)} names that count, {len(taken)} taken out as plainly Greek or Latin", "",
           "WHAT BECAME OF THE PLACES"]
    out += [f"   {k}: " + ", ".join(f"{what} {n}" for what, n in sorted(c.items(), key=lambda x: (-x[1], x[0])))
            for k, c in fate.items()]
    out += ["", "NAMES IN GREEK LETTERS", "   " + ", ".join(
        f"{k} {sum(bool(r[7]) for r in rows if r[0] == k)}" for k in fate), "",
        "THE SPELLING TRIED on names known from tablets and from later writing (all signs but the last)"]
    out += [f"   {k}: {t['names']} names, {t['signs']} signs: the same sign {share(t['same'], t)}, the same consonant "
            f"{share(t['consonant'], t)}, the same vowel {share(t['vowel'], t)}" for k, t in trial.items()]
    return "\n".join(out) + "\n"


def main() -> None:
    folder = os.environ.get("LINA_PLEIADES")
    if not folder:
        raise SystemExit("R763: nothing was made. LINA_PLEIADES has to name the folder with the two tables of Pleiades "
                         f"({NAMES}, {PLACES}) of 25 December 2026.")
    rows, taken, fate = build(Path(folder))
    if fixed_part(rows) != FIXED:
        raise SystemExit("R763: these are not the lists that were fixed before the first comparison. Nothing written.")
    for path, head, some in ((OUT_LISTS, LISTS_HEAD, rows), (OUT_TAKEN, TAKEN_HEAD, taken)):
        path.write_text("\n".join([head, *map("\t".join, some)]) + "\n", encoding="utf-8", newline="\n")
    results = text(rows, taken, fate, trial_of_the_spelling())
    OUT_RESULTS.write_text(results, encoding="utf-8", newline="\n")
    print(results)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
