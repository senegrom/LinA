"""R763, places by region: the rules of the lists on names whose spelling is known, the count on small lists, the
committed tables held against the rules, a shorter run beside the report, and the numbers in the documents
(analysis/r763_lists_by_region.py, analysis/r763_places_by_region.py)."""
import importlib.util
import json
import os
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"test_{name}", ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"test_{name}"] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class TheLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("r763_lists_by_region")
        cls.rows, cls.groups = cls.m.table("lists_by_region.tsv"), cls.m.elements()

    def test_the_spelling(self):
        for name, signs in {"knossos": "ko-no-so", "phaistos": "pa-i-to", "amnisos": "a-mi-ni-so", "kissa": "ki-sa",
                            "eretria": "e-re-ti-ri-ja", "korinthos": "ko-ri-to", "leuktron": "re-u-ko-to-ro",
                            "kydonia": "ku-do-ni-ja", "xanthos": "ka-sa-to", "arkaseia": "a-ka-se-ja",
                            "aigaion": "a-i-ka-jo", "eua": "e-wa", "thebai": "te-pa", "tiryns": "ti-ru"}.items():
            self.assertEqual(self.m.spell(name), signs, name)

    def test_names_that_a_speaker_of_greek_would_have_understood(self):
        for name, language in {"neapolis": "Greek", "olynthos": "Greek", "heraion": "Greek",
                               "iuliana": "Latin"}.items():
            self.assertEqual(self.m.understood(self.m.greek_letters(name), self.groups)[0], language, name)
        for name in ("knossos", "hymettos", "larissa", "tiryns"):
            self.assertIsNone(self.m.understood(name, self.groups), name)
        for name, greek in {"tarracium": "tarrakion", "caeno": "kaino", "chios": "chios"}.items():
            self.assertEqual(self.m.greek_letters(name), greek)

    def test_which_records_count_and_in_which_order(self):
        record = lambda text, periods="classical", language="", by="": {
            "nameTransliterated": text, "timePeriodsKeys": periods, "nameLanguage": language, "creators": by}
        some = [record("Latina", language="la"), record("Einatos, *Inatos?"), record("Modern", "modern"),
                record("wi-na-to", language="grc-Linb"), record("Tsoutsouros", "", "el"), record("Two Words"),
                record("Pr. Undated", "", by="J. Bennet"), record("Undated elsewhere", "")]
        self.assertEqual(self.m.names_of({"title": "Inatos/Einatos"}, some), ["inatos", "einatos", "undated", "latina"])

    def test_regions(self):
        drawn = self.m.regions()
        for (number, lat, long), region in {
                ("1", "35.298", "25.163"): "Crete", ("1", "37.97", "23.72"): "Central Greece and Thessaly",
                ("1", "36.4", "25.4"): "Aegean islands", ("1", "41.9", "12.5"): None, ("594123", "", ""): "Crete",
                ("5941234", "", ""): None, ("999123", "", ""): None}.items():
            self.assertEqual(self.m.region_of({"id": number, "reprLat": lat, "reprLong": long}, drawn), region)

    def test_an_eta_read_as_an_a(self):
        records = [{"nameLanguage": "el", "nameAttested": "Υμηττός"},
                   {"nameLanguage": "grc", "nameAttested": "Ὑμηττὸς ὄρος"}]
        greek, latin = self.m.in_greek("hymettos", records)
        self.assertEqual((greek, self.m.with_a("hymettos", latin)), ("Ὑμηττὸς", "hymattos"))
        self.assertEqual(self.m.in_greek("brilessos", records), ("", ""))
        self.assertEqual(self.m.with_a("alipheira", "alipEra"), "alipheira")                       # its ei is no eta

    def test_the_committed_tables_follow_the_rules(self):
        self.assertEqual(self.m.fixed_part([list(r.values()) for r in self.rows]), self.m.FIXED)
        self.assertEqual(len({(r["region"], self.m.front(r["written"])) for r in self.rows}), len(self.rows))
        for r in self.rows:
            self.assertEqual(self.m.spell(r["name"]), r["written"])
            self.assertIsNone(self.m.understood(r["name"], self.groups), r["name"])
        for r in self.m.table("taken_out.tsv"):
            self.assertEqual(self.m.understood(r["name"], self.groups), (r["language"], r["meaning"]))
            self.assertEqual(self.m.spell(r["name"]), r["written"])

    def test_the_source_is_named(self):
        for name in ("lists_by_region.tsv", "taken_out.tsv", "README.md"):
            text = (self.m.FOLDER / name).read_text(encoding="utf-8")
            self.assertIn("pleiades.stoa.org", text)
            self.assertIn("CC BY 3.0", text)

    @unittest.skipUnless(os.environ.get("LINA_PLEIADES"), "needs LINA_PLEIADES, the two tables of the gazetteer")
    def test_made_again_from_the_gazetteer(self):
        rows, taken, fate = self.m.build(Path(os.environ["LINA_PLEIADES"]))
        for path, head, some in ((self.m.OUT_LISTS, self.m.LISTS_HEAD, rows),
                                 (self.m.OUT_TAKEN, self.m.TAKEN_HEAD, taken)):
            self.assertEqual("\n".join([head, *map("\t".join, some)]) + "\n", path.read_text(encoding="utf-8"))
        self.assertEqual(self.m.text(rows, taken, fate, self.m.trial_of_the_spelling()),
                         self.m.OUT_RESULTS.read_text(encoding="utf-8"))


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("r763_places_by_region")
        cls.later, cls.rows = cls.m.later_names()
        cls.lists = cls.m.tablets(cls.later)
        cls.d = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))


class TheCount(Base):
    def test_no_word_of_linear_a_is_read(self):
        source = Path(self.m.__file__).read_text(encoding="utf-8")
        for name in ("corpus_", "CURRENT", "account_words", "R761.usable", "R761.count", "R761.build"):
            self.assertNotIn(name, source)

    def test_what_the_alphabet_has_no_letter_for(self):
        for a, b in {"wi-na-to": "i-na-to", "qa-ra-i-so": "pa-ra-i-so", "qe-re-to": "te-re-to"}.items():
            self.assertEqual(self.m.cells(a), self.m.cells(b), a)
            self.assertNotEqual(self.m.cells(a, folded=False), self.m.cells(b, folded=False), a)
        self.assertEqual(self.m.cells("da-pe-to", one_row="ae td"), self.m.cells("ta-pa-to"))
        self.assertEqual(self.m.cells("qa-no-so", folded=False), list(self.m.R761.cells("qa-no-so")))

    def test_adding_up(self):
        x = self.m.counts(sum(self.m.counted(["ko-no-so", "*47-so", "ko-to", "a-mi-ni-so"])))
        self.assertEqual((sum(x), x[self.m.ROW["k"]], x[13 + self.m.ROW["n"]]), (2 * 6, 2, 2))

    def test_the_distance_is_that_of_r761(self):
        rng, m = random.Random(1), self.m
        words, places = (m.counted(self.lists[k], folded=False) for k in (m.GREEK, m.PLACES))
        self.assertAlmostEqual(m.distance(words, places, rng, 1500), 1171, delta=25)          # reports/r761/ has 1171
        rng.shuffle(words)                                                           # two halves of one list: about 0
        self.assertAlmostEqual(m.distance(words[:233], words[233:], rng, 1500), 0, delta=200)

    def test_nearer_to_which(self):
        rng, m = random.Random(2), self.m
        crete, mainland = (m.counted(self.later[g]) for g in (m.CRETE, m.MAINLAND))
        for x in (crete, mainland):                                            # they stand in the order of the alphabet
            rng.shuffle(x)
        self.assertLess(m.p_nearer(crete[:70], crete[70:], mainland, rng, 400), 0.02)
        self.assertGreater(m.p_nearer(crete[:70], mainland, crete[70:], rng, 400), 0.9)
        got = m.between(mainland[:200], crete, mainland[200:], rng, 200)
        self.assertEqual((got["names"], got["nearer"]), (200, m.MAINLAND))

    def test_the_label(self):
        rng, m = random.Random(3), self.m
        names = {g: m.counted(w) for g, w in self.later.items()}
        label = lambda some: m.label(some, names, rng, 1000, 300)
        for g in (m.CRETE, m.MAINLAND):
            self.assertEqual(label(names[g]), g)
        coast = names[m.WEST] + names[m.MAINLAND][::4]
        self.assertEqual(label(coast), "NOT_DECIDED")                                         # another group is nearer
        self.assertEqual(label(m.counted(self.lists[m.PYLOS])), "NOT_DECIDED")                         # p is not small
        greek = m.counted(m.R761.linear_b()["names of Knossos, Greek beyond doubt"])
        self.assertEqual(label(greek), "NOT_DECIDED")                                      # both lie farther than 600

    def test_look_alikes(self):
        for a, b, same in (("ko-no-so", "ko-na-to", True), ("ko-no-so", "ko-ma-so", False), ("wa-to", "a-to", True),
                           ("ku-do-ni-ja", "ku-to-ni-ja", True), ("ku-do-ni-ja", "ku-to-ri-ja", False),
                           ("a-ku-na-i", "ku-na-i", False), ("a-ka-ta-ra-to", "ka-ta-ra-to", True)):
            self.assertEqual(self.m.alike(a, b), same, (a, b))

    def test_etas_and_areas(self):
        row = lambda written, eta, greek="x": {"greek": greek, "written": written, "eta_as_a": eta}
        self.assertEqual(self.m.etas([row("ke-me-re", "ke-ma-ra"), row("te-no", "ta-no"), row("pe-to", "", "")]),
                         [[1, 2], [1, 1]])
        read = lambda r, first, inner: self.m.with_a(r, [[first, 1], [inner, 1]], random.Random(5))
        self.assertEqual(read(row("ke-me-re", "ke-ma-re"), 1, 1), "ke-ma-re")                    # its form is known
        self.assertEqual([read(row("ke-me-re", "", ""), *x) for x in ((1, 1), (1, 0), (0, 0))],
                         ["ka-ma-re", "ka-me-re", "ke-me-re"])
        parts = self.m.halved([{"north": n, "east": 3 * e} for n in range(10) for e in range(10)], 30)
        self.assertEqual([len(p) for p in parts], [25] * 4)
        self.assertEqual({r["east"] < 15 for r in parts[0]}, {True})                   # cut first along the longer side

    def test_made_up_lists_have_the_size_of_linear_a(self):
        some, lengths = self.m.made_up([1 / 13] * 26 + [1 / 4] * 8, random.Random(4)), self.m.R761.LENGTHS
        self.assertEqual(len(some), sum(lengths.values()))
        self.assertEqual(sum(self.m.counts(sum(some))[:26]), sum((n - 1) * k for n, k in lengths.items()))


class TheReport(Base):
    def near(self, a, b, delta: int, where: str) -> None:
        """Two parts of a report say the same, but for the luck of the deals. How many names there are is no luck."""
        if isinstance(a, dict):
            self.assertEqual(list(a), list(b), where)
            for k in a:
                exact = k in ("names", "later_names_left", "names_with_a_greek_form", "eta_among_e", "with_an_eta")
                self.near(a[k], b[k], 1 if exact else delta, f"{where}, {k}")
        elif isinstance(a, list):
            for x, y in zip(a, b, strict=True):
                self.near(x, y, delta, where)
        elif isinstance(a, float) or isinstance(b, float):                                                        # a p
            self.assertLess(abs(a - b), 0.2, where)
        elif isinstance(a, int):
            self.assertLess(abs(a - b), delta, where)

    def test_the_results_file_is_the_report(self):
        self.assertEqual(self.m.text(self.d), self.m.OUT_RESULTS.read_text(encoding="utf-8"))

    def test_a_shorter_run_gives_the_same_picture(self):
        got = json.loads(json.dumps(self.m.build(deals=300, made=6)))
        self.assertEqual(list(got), list(self.d))
        for part in ("later_names", "features", "languages"):                                    # nothing is dealt here
            self.assertEqual(got[part], self.d[part], part)
        for part in ("known_cases", "choices", "later_dialect", "suffixes", "greek_or_not", "look_alikes"):
            self.near(self.d[part], got[part], 90, part)
        self.near(self.d["drawn_again"], got["drawn_again"], 200, "drawn again")
        for k, v in self.d["areas"].items():
            if isinstance(v, dict):
                self.near(v["separate"], got["areas"][k]["separate"], 90, k)
                self.near(v["nearest"][0], got["areas"][k]["nearest"][0], 90, k)
            else:
                self.assertEqual(v, got["areas"][k], k)
        for k, v in got["for_linear_a"].items():
            if isinstance(v, dict) and "wrong" in v:
                self.assertLess(v["wrong"], 40, k)

    def test_what_the_round_says(self):
        """The order that the text gives, whatever the exact numbers."""
        m, cases = self.m, self.d["known_cases"]
        for k in (m.PLACES, m.NOT_LATER):
            far, p = cases[k]["distance"], cases[k][f"p, rather {m.CRETE} than"]
            self.assertEqual(min(far, key=far.get), m.CRETE)
            self.assertLess(p[m.MAINLAND], 0.01)
            self.assertGreater(p[m.WEST], 0.05)                                         # this coast may be as near
            row = self.d["choices"][f"t and d in one row; {k}"]
            self.assertLess(row[m.SOUTH_WEST], row[m.CRETE])                             # hangs on d against t
        moved = [v["right"] for k, v in self.d["for_linear_a"].items() if "moved" in k]
        self.assertLess(max(moved), 80)                                                      # the power that was wanted

    def test_the_documents_have_the_numbers(self):
        text, m, d = flat("docs/REEVALUATION_2026_09.md"), self.m, self.d
        section, cases = text[text.index("## 60. "):], d["known_cases"]
        section = section[:section.index("## 61. ")] if "## 61. " in section else section
        n = lambda x: f"{x:,}"
        of = lambda k, g: n(cases[k]["distance"][g]).join(["**"] * 2 if g == m.HOME[k] else ["", ""])
        p = lambda k, g: next(v for q, v in cases[k].items() if q.startswith("p, "))[g]
        small = lambda x: f"{x:.4f}" if x < 0.001 else f"{x:.3f}" if x < 0.1 else f"{x:.2f}"
        for k, words in cases.items():
            other = m.MAINLAND if m.HOME[k] == m.CRETE else m.CRETE
            self.assertIn(f"| {words['names']} | {of(k, m.CRETE)} | {of(k, m.MAINLAND)} | {small(p(k, other))} | "
                          f"{of(k, m.WEST)}", section)
        plain, areas, made = d["choices"], d["areas"], d["for_linear_a"]
        moved = lambda g: [v["right"] for k, v in made.items() if k.startswith(f"{g}: moved")]
        for words in (
                *(f"{n(x[m.CRETE])} and {n(x[m.MAINLAND])} (p = {small(x['p'])})" for x in (
                    d["look_alikes"], *(plain[f"w, j and q not folded; {k}"] for k in (m.PLACES, m.NOT_LATER)))),
                f"consonants alone p is {plain[f'consonants alone; {m.PLACES}']['p']:.2f}",
                f"{d['later_dialect'][m.PLACES][m.MAINLAND]} (p = {d['later_dialect'][m.PLACES]['p']:.3f})",
                f"{n(areas['areas'])} areas", f"(nearest {areas[m.PLACES]['nearest'][0]})",
                f"({areas[m.PLACES]['separate'][0]}; Crete's",
                f"{n(d['suffixes']['as written'][m.PLACES]['distance'])} from the 77",
                f"{d['suffixes']['with a for the eta'][m.PLACES]['distance']} (p = "
                f"{d['suffixes']['with a for the eta'][m.PLACES]['p']:.3f})",
                *(f"{min(moved(g))} to {max(moved(g))}" for g in (m.CRETE, m.MAINLAND)),
                "between {} and {}".format(*d["drawn_again"][m.PLACES]["middle_95"]),
                f"lie at {d['languages']['modern_greek_nouns_to_crete']} from later Crete"):
            self.assertIn(words, section)
        places, few = (cases[k]["distance"] for k in (m.PLACES, m.NOT_LATER))
        self.assertIn(f"(distance {places[m.CRETE]} against {places[m.MAINLAND]}, p = "
                      f"{p(m.PLACES, m.MAINLAND):.4f}; the 56 without a later counterpart {few[m.CRETE]} against "
                      f"{few[m.MAINLAND]}, p = {p(m.NOT_LATER, m.MAINLAND):.4f})", flat("PAPER.md"))


if __name__ == "__main__":
    unittest.main()
