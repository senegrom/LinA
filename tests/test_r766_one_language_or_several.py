"""R766, one language or several: the count, the trials and the chains on small lists worked out by hand, beside the
programs of the earlier rounds whose numbers they use; the sizes of Linear A's lists; the table of the local trials; a
shorter run beside the report; and the numbers in the documents (analysis/r766_one_language_or_several.py)."""
import collections
import importlib.util
import json
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"test_{name}", ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"test_{name}"] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("r766_one_language_or_several")
        cls.greek = cls.m.once(cls.m.R765.linear_b()["words"])
        cls.pylos = cls.m.once(cls.m.R765.words_at("Pylos"))


class TheCount(Base):
    def test_no_word_of_linear_a_is_read(self):
        """Of Linear A the program has sizes and printed numbers; the Cretan places stand beside Knossos alone."""
        source = Path(self.m.__file__).read_text(encoding="utf-8")
        for name in ("corpus_", "CURRENT", "account_words", "R761.usable", "R761.count", "R761.build", "R761.held"):
            self.assertNotIn(name, source)
        local = source[source.index("LOCAL_HEAD = "):source.index("def build(")]
        for name in ("towns", "names of Knossos", "linear_b()", "words_at"):
            self.assertNotIn(name, local)

    def test_the_sizes_of_linear_a(self):
        """How many words of which length stand on stone and metal, and how many are forms of others: lengths alone."""
        m = self.m
        corpus = json.loads((ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json").read_text("utf-8"))
        with mock.patch.object(m.R761, "TABLETS", ("Stone vessel", "Stone object", "Metal object")):
            words = [w for w in m.R761.account_words(corpus) if m.signs(w) <= 10]    # not the groups of 16 and 19 signs
        words = dict.fromkeys(words, frozenset())
        self.assertEqual(m.R761.lengths(m.R761.usable(words, m.R765.linear_b())), m.STONE)
        words = m.R761.once(words)
        self.assertEqual(len(words) - len(m.one_of_each(words)), sum(m.FORMS) - len(m.FORMS))
        self.assertEqual((sum(m.STONE.values()), sum(m.FORMS), m.SIZE), (64, 14, 382))

    def test_forms_of_one_word(self):
        """di-ka-ta-ra goes with ma-di-ka-ta and with ka-ta-ra-no, which have only two signs in common themselves."""
        self.assertEqual(self.m.one_of_each(["a-ka-ta", "ka-ta", "ma-di-ka-ta", "di-ka-ta-ra", "ka-ta-ra-no", "ko-ta"]),
                         ["di-ka-ta-ra", "a-ka-ta", "ka-ta", "ko-ta"])
        self.assertEqual(self.m.one_of_each(["ka-ta-ra", "ka-ta-no"]), ["ka-ta-no", "ka-ta-ra"])

    def test_a_vowel_at_the_beginning(self):
        for word, left in (("a-ta-no", "ta-no"), ("a2-ta-no", "ta-no"), ("ai-ka", "ka"), ("ja-ta-no", "ja-ta-no"),
                           ("*47-ta", "*47-ta"), ("wa-to", "wa-to")):
            self.assertEqual(self.m.bare(word), left)

    def test_the_rule(self):
        m, words, others = self.m, ["a-ka-ta-ra", "ka-ta-ra-no-so", "pi-ta-no", "u-ko-ro", "pi-ko"], self.greek[:90]
        left = [m.bare(w) for w in m.one_of_each(others)]
        self.assertAlmostEqual(m.by_the_rule(words, others), m.distance(
            ["ka-ta-ra-no-so", "pi-ta-no", "ko-ro", "pi-ko"], left), delta=0.001)
        self.assertAlmostEqual(m.distance(self.greek[::2], self.pylos[:200]), m.R761.distance(
            self.greek[::2], self.pylos[:200], random.Random(1), 1500), delta=25)
        self.assertEqual(m.labels([400, 401, 999, 1000]), {"NEAR": 25, "OPEN": 50, "FAR": 25})
        self.assertEqual(m.middle_90(range(101)), [5, 50, 95])


class TheTrials(Base):
    def test_words_that_leave_the_accounts(self):
        self.assertEqual(self.m.others(["ka-ta-no", "ka-ta-ra", "ka-ta", "ka-to", "ka-ta-no-so", "pi-ta"],
                                       ["ka-ta-ro", "ka-ti", "pi-ta"]), ["ka-ta", "ka-to", "ka-ta-no-so"])

    def test_a_front_repeats_itself_as_the_formula_does(self):
        """64 words, some fewer if two differ in the last sign alone; as long as the words on stone and metal; five
        words with four, two, one, one and one other forms."""
        m, sizes, long = self.m, collections.Counter(), 0
        for i in range(40):
            rng = random.Random(i)
            front = m.with_forms(m.R761.drawn(self.greek, m.STONE, rng), rng)
            self.assertTrue(61 <= len(front) <= 64 and len(set(front)) == len(front))
            sizes[len(front) - len(m.one_of_each(front))] += 1
            long += sum(m.signs(w) - 1 for w in front) / len(front)
        self.assertTrue(8 <= sizes.most_common(1)[0][0] <= 11, sizes)
        self.assertAlmostEqual(long / 40, 3.03, delta=0.2)                     # Linear A's words on stone and metal
        plain = m.R761.drawn(self.greek, m.STONE, random.Random(5))
        self.assertGreaterEqual(len(set(plain) & set(m.with_forms(plain, random.Random(5)))), 53)

    def test_signs_misread_alike(self):
        one, other = self.m.misread(random.Random(3), self.greek[:80], self.pylos[:300])
        change = collections.defaultdict(set)
        for before, after in zip(self.greek[:80] + self.pylos[:300], one + other):
            for a, b in zip(before.split("-"), after.split("-")):
                change[a].add(b)
        self.assertTrue(all(len(x) == 1 for x in change.values()))
        wrong = sum(a != b for w, v in zip(self.pylos, other) for a, b in zip(w.split("-")[:-1], v.split("-")[:-1]))
        self.assertTrue(0.04 < wrong / sum(self.m.signs(w) - 1 for w in self.pylos[:300]) < 0.2)

    def test_a_trial(self):
        """The accounts lose the front's words, but these are counted."""
        m, seen = self.m, []
        with mock.patch.object(m, "by_the_rule", lambda a, b: seen.append((len(a), len(b))) or 7.0), \
                mock.patch.object(m, "with_forms", lambda front, rng: front):
            far, both = m.trial(self.greek[:64], self.greek[:30] + self.pylos, random.Random(1))
            found = m.rates(lambda rng: (self.greek[:64], self.greek[:20]), "x", 3)
        self.assertEqual((far, seen[0][0]), (7.0, 64))
        self.assertTrue(0 < both < 40 and seen[0][1] <= 382 - both)
        self.assertEqual(found, {"trials": 3, "NEAR": 100, "OPEN": 0, "FAR": 0, "distance": [7, 7, 7],
                                 "words on both sides": [20, 20, 20]})

    def test_made_up_accounts(self):
        m, names = self.m, [f"mi-mi-{i}" for i in range(400)]
        for part, size, want in ((0.75, 382, 286), (0.25, 382, 96), (0, 80, 0), (1, 382, 382), (0.5, 382, 192)):
            some = m.archive(self.pylos, names, random.Random(2), part, size)
            self.assertAlmostEqual(sum(w.startswith("mi-mi") for w in some), want, delta=1)
            self.assertAlmostEqual(len(some), size, delta=2)

    def test_the_lengths_of_a_list_with_few_long_words(self):
        m, short = self.m, [f"{a}-{b}" for a in ("ka", "ta", "pa", "ra") for b in ("ka", "ta", "pa", "ra", "na")]
        short += [f"{w}-so" for w in short] + [f"{w}-so-to" for w in short[:6]] + ["ka-ta-pa-ra-na-so"] * 20
        some = m.as_long_as(short[:46], self.greek, random.Random(1))
        self.assertEqual(m.R761.lengths(some), {2: 20, 3: 20, 4: 6})
        self.assertLessEqual(set(some), set(self.greek))


class TheChains(Base):
    def test_groups_are_those_of_r695(self):
        r695, words = load("r695_register_subinventory_collapsed"), self.pylos[:500]
        theirs = r695.families(words, collections.Counter(words))
        self.assertEqual(sorted(self.m.groups(words)), sorted(word for word, _ in theirs))
        self.assertLess(len(theirs), 450)
        self.assertEqual(sorted(self.m.groups(["ka-ta", "ka-ta-ra", "ki-ta-ra", "ki-to-ra", "mo-no-so"])),
                         ["ka-ta", "mo-no-so"])

    def test_the_count_is_that_of_r695(self):
        m, r695, rng = self.m, load("r695_register_subinventory_collapsed"), random.Random(4)
        a, b = m.groups(self.greek[:60]), m.groups(self.pylos[200:500])
        signs = lambda w: collections.Counter(w.split("-"))
        with mock.patch.object(r695, "N_PERM", 1500):
            t = r695.perm_test(a + b, [1] * len(a) + [0] * len(b), signs, rng)
        self.assertAlmostEqual(m.signs_apart(self.greek[:60], self.pylos[200:500], rng, 1500),
                               m.on_the_scale(t["g_obs"], t["null_mean"], len(a), len(b)), delta=40)

    def test_what_had_been_counted(self):
        """R702's number on the scale of the distance; number 1 stands in section 58, number 3 in section 62."""
        found = self.m.counted_before()
        self.assertEqual(list(found.values()), [782, 37, 1057, [126.1, 92.6, 37, 222], 705, 576, [45, 1]])
        self.assertEqual(round(self.m.on_the_scale(126.1, 92.6, 37, 222)), 1056)              # from the printed figures
        self.assertIn("Linear A's own words on stone and metal at 782 (the review's counts)",
                      flat("docs/REEVALUATION_2026_09.md"))

    def test_a_chain(self):
        """What is held against what: 64 words, 77 as long as the places and drawn first, 382 or what is left."""
        m, seen = self.m, []
        look = lambda what, value: lambda one, other, *_: seen.append((what, sorted(one), sorted(other))) or value
        with mock.patch.object(m, "distance", look("distance", 100)), mock.patch.object(
                m, "signs_apart", look("signs", 5)), mock.patch.object(m, "by_the_rule", look("rule", 6)), \
                mock.patch.object(m, "misread", lambda rng, *lists: lists):
            self.assertEqual(m.chain(self.greek, self.pylos, random.Random(1)), (100, 5, 100, 6))
            (_, accounts, places), (_, front, again), (_, vessels, others), third, (_, *rule) = seen
            self.assertEqual((len(places), again, others, rule), (77, places, accounts, [front, accounts]))
            self.assertEqual(third, ("distance", front, accounts))
            self.assertEqual((m.R761.lengths(places), m.R761.lengths(accounts)), (m.like_the_places(), m.ACCOUNTS))
            self.assertEqual((len(vessels), set(accounts) & {*places, *front}), (44, set()))
            self.assertLessEqual(set(vessels), set(front))
            self.assertEqual(m.R761.lengths(vessels), m.VESSELS)
            self.assertIsNone(m.chain(self.greek, self.pylos[:200], random.Random(1)))           # the pool is too small
            local = [f"mi-mi-{i}" for i in range(80)]
            m.chain(self.greek, self.pylos, random.Random(1), local, foreign=0.5)
            self.assertEqual(sum(w.startswith("mi-mi") for w in seen[-1][1]), 32)
        with mock.patch.object(m, "distance", lambda one, other: 100), mock.patch.object(
                m, "signs_apart", lambda *_: 5), mock.patch.object(m, "by_the_rule", lambda *_: 6), \
                mock.patch.object(m, "misread", side_effect=lambda rng, *lists: lists) as damage:
            m.chain(self.greek, self.pylos, random.Random(1))
        self.assertEqual([len(x) for x in damage.call_args.args[1:]], [len(front), 382, 77])           # all are misread
        with mock.patch.object(m, "distance", lambda one, other: 131):
            self.assertIsNone(m.chain(self.greek, self.pylos, random.Random(1)))          # the 77 words lie too far off

    def test_what_a_class_says(self):
        m, some = self.m, [(650, 700, 9, 400), (910, 1400, 705, 1000), (782, 1401, 706, 500), (783, 1057, 800, 500),
                           (649, 1058, 900, 1500)]
        self.assertEqual(m.told(some), {
            "chains": 5, "both": 60.0, "1 as low": 60.0, "2 as low": 40.0, "3 as low": 40.0, "middle of 1": 782,
            "middle of 2": 1058, "middle of 3": 706, "NEAR": 20, "OPEN": 40, "FAR": 40})
        given = iter([some[0], None, some[2], some[0], some[0], some[2]])
        pairs = {"x": lambda rng: (["x"], ["y"]), "y": lambda rng: (["x"], ["y"], ["z"])}
        with mock.patch.object(m, "chain", lambda front, pool, rng, *local, **how: next(given)):
            found = m.class_of(pairs, 6, "a class")
        self.assertEqual((found["chains"], found["both"], found["both, each"]), (5, 60.0, "x 67, y 50"))


class WhatIsHeldAgainstWhat(Base):
    """The pairs behind the rows and the classes, on words that carry the name of their list."""

    @staticmethod
    def marked(name: str, size: int = 400) -> list:
        return [f"{name}-{k}" + "-x" * (k % 4) for k in range(size)]

    @classmethod
    def own(cls, *names, way="way_k") -> list:
        """In the place of the class Local."""
        return [w for name in names for w in cls.marked(name if way == "way_k" else f"{name}+{way}")]

    @staticmethod
    def lists(words) -> dict:
        return dict(collections.Counter(w.split("-")[0] for w in words))

    def classes(self, some) -> dict:
        """{class: (its pairs, the number of its chains, how else)}; `some` calls class_of() for every class."""
        seen = {}
        with mock.patch.object(self.m, "class_of", lambda pairs, times, name, **how: seen.update(
                {name: (pairs, times, how)}) or {}):
            some()
        return seen

    def test_living_languages_and_linear_b(self):
        m, rng = self.m, random.Random(1)
        words = lambda x: {"nouns": [self.marked(f"{x}.n")], "other words": [self.marked(f"{x}.o", 200)]}
        living = {x: (x[0], words(x)) for x in ("Xa", "Xb", "Ya", "Yb", "Za")}
        with mock.patch.object(m.R765, "living", lambda: living), mock.patch.object(m, "once", list):
            seen = self.classes(lambda: m.chains_from_the_repository(100))
            for name, (pairs, times, how) in seen.items():
                for make in list(pairs.values()) * 10 if name not in ("Homer", "places") else ():
                    front, pool, *local = make(rng)
                    (of_the_front,), (y,) = self.lists(front), {w.split(".")[0] for w in pool}
                    x, kind = of_the_front.split(".")
                    self.assertTrue({"one living": x == y, "related": x != y and x[0] == y[0]}.get(
                        name, x[0] != y[0]), (name, x, y))
                    self.assertEqual((kind, times), ("o", 100), name)
                    nouns = {w for some in local for w in some}
                    self.assertEqual(len(nouns), 100 if "foreign" in how else 0)
                    self.assertTrue(nouns <= set(self.marked(f"{y}.n")) and not nouns & set(pool))
        self.assertEqual({k: how for k, (_, _, how) in seen.items() if how},
                         {"unrelated/0.67": {"foreign": 0.67}, "unrelated/0.5": {"foreign": 0.5}})
        self.assertEqual([list(seen[k][0]) for k in ("Homer", "places")], [["Knossos", "Pylos"], [""]])
        front, pool = seen["places"][0][""](rng)
        self.assertEqual((set(front) <= set(m.R765.linear_b()["towns"]), set(pool)), (True, m.R765.words_at("Knossos")))

    def test_made_up_accounts_beside_a_language(self):
        m, rng = self.m, random.Random(1)
        cases = {f"{accounts} | {front}": make for front, accounts, make in m.archives(self.own)}
        self.assertEqual(len(cases), len(m.archives(self.own)))
        words, names = "akkadian_words", "akkadian_names_of_persons"
        hittite, persons, second = "hittite_words", "names_in_hittite_texts", "hittite_words_wiktionary"
        for name, front, accounts in (
                ("Akkadian, 75% names | Sumerian (ePSD2)", "sumerian_words", {words: 96, names: 286}),
                ("Akkadian, 25% names | Sumerian (Wiktionary)", "sumerian_words_wiktionary", {words: 286, names: 96}),
                ("Akkadian, names alone | Akkadian of scholars", "akkadian_words_1st_millennium", {names: 382}),
                ("Hittite, 75% names | Hattic", "hattic_words", {hittite: 96, persons: 286}),
                ("Hittite, words alone, 80 words | Hattic", "hattic_words", {hittite: 80}),
                ("Hittite, 75% names, words of Wiktionary | Hittite (Sturtevant)", hittite, {second: 96, persons: 286}),
                ("Hittite, 75% names, the hooked h not written | Hattic", "hattic_words+way_0",
                 {f"{hittite}+way_0": 96, f"{persons}+way_0": 286})):
            some, others = cases[name](rng)
            self.assertEqual(set(self.lists(some)), {front}, name)
            found = self.lists(others)
            self.assertEqual(list(found), list(accounts), name)
            for k, n in accounts.items():
                self.assertAlmostEqual(found[k], n, delta=1, msg=name)
        # in Hattic's lengths: as many words, and as many of each length, as a front drawn from Hattic has
        with mock.patch.object(self, "own", lambda *names, way="way_k": ["a-b"] * 40 + ["a-b-c"] * 60 if names == (
                "hattic_words",) else self.marked(names[0])):
            make, = (make for front, accounts, make in m.archives(self.own)
                     if f"{accounts} | {front}" == "Hittite, 75% names | Hittite (Wiktionary), in Hattic's lengths")
            some, _ = make(rng)
        self.assertEqual((set(self.lists(some)), max(map(m.signs, some)), len(some)), ({second}, 3, 64))
        of = {v: k for k, (_, v, _) in m.LANGUAGES.items()} | {"akkadian_words_1st_millennium": "Akkadian"} | {
            v: k for k, (_, _, some) in m.LANGUAGES.items() for v in some}
        for name, own_words, own_names in (("its own words and its own names", True, True),
                                           ("its own words and names of another", True, False),
                                           ("words of another and its own names", False, True),
                                           ("words of another and names of another", False, False)):
            for _ in range(20):
                front, accounts = cases[f"accounts with {name} | a language"](rng)
                (x,), found = {of[k] for k in self.lists(front)}, self.lists(accounts)
                by = {kind: {of[k] for k in found if (k in {v for _, v, _ in m.LANGUAGES.values()}) == kind}
                      for kind in (True, False)}
                self.assertEqual((by[True] == {x}, by[False] == {x}), (own_words, own_names), name)
                for y in {*by[True], *by[False]} - {x}:
                    self.assertNotEqual(m.LANGUAGES[x][0], m.LANGUAGES[y][0])

    def test_inflected_words(self):
        """One form of every other headword; the accounts lose these headwords and forms."""
        rows = [f"{head}{form}\t{head}\t{head}-{form}-x\t\t{head}-x\t" for head in "abcdef" for form in "uia"]
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "akkadian_forms_in_the_texts.tsv").write_text(
                "\n".join(["form\tgloss\tway_k\tway_0\thead_k\thead_0", *rows]) + "\n", encoding="utf-8")
            own = mock.Mock(side_effect=lambda name: [f"{head}-x" for head in "abcdef"], folder=Path(folder))
            with mock.patch.object(self.m, "once", sorted):
                front, accounts = self.m.inflected(own, random.Random(2))
        self.assertEqual(len(front), 3)
        self.assertEqual({w[0] for w in front} | {w[0] for w in accounts}, set("abcdef"))
        self.assertEqual({w[0] for w in front} & {w[0] for w in accounts}, set())

    def test_the_ancient_pairs(self):
        m, rng = self.m, random.Random(1)
        seen = self.classes(lambda: m.chains_of_ancient_lists(self.own, 100))
        family = lambda x: m.LANGUAGES[x][0]
        named = lambda name: {tuple(p.split(" -> ")) for p in seen[name][0]}
        self.assertEqual(set(seen["one ancient language"][0]), {"Akkadian", "Hittite", "Hebrew", "Lycian", "Etruscan"})
        self.assertEqual(named("two languages of one land"), set(m.ONE_LAND))
        self.assertEqual(named("two related languages of one land"), {m.SISTER})
        kin, abroad = named("two related languages of different lands"), named(m.FOREIGN)
        self.assertTrue(all(x != y and family(x) == family(y) and (x, y) != m.SISTER for x, y in kin))
        self.assertTrue(all(family(x) != family(y) for x, y in abroad) and not abroad & set(m.ONE_LAND))
        self.assertEqual(len(kin) + len(abroad) + 4 + 5, 12 * 5)                     # every language beside every land
        self.assertEqual(len(abroad), 42)                                            # as section 62 and FINDINGS.md say
        for name, (_, its_words, names) in m.LANGUAGES.items():                             # each has a list of its own
            self.assertTrue(its_words.startswith(name.lower().replace(" ", "_")), name)
            self.assertTrue(all(x.startswith(name.lower()) or name == "Hittite" for x in names), name)
        shares = {how["foreign"]: named(name) for name, (_, _, how) in seen.items() if how}
        self.assertEqual((list(shares), {len(x) for x in shares.values()}),
                         ([0.9, 0.8, 0.67, 0.5, 0.33], {len(abroad)}))
        words = lambda x: "akkadian_words_1st_millennium" if x == "Akkadian" else m.LANGUAGES[x][1]
        for name, (pairs, _, how) in seen.items():
            for pair, make in list(pairs.items())[::3]:
                x, y = (pair.split(" -> ") * 2)[:2] if " -> " not in pair else pair.split(" -> ")
                front, accounts, local = make(rng)
                found, names = self.lists(accounts), set(m.LANGUAGES[y][2])
                own_names = sum(found[k] for k in names)
                self.assertEqual(set(self.lists(front)), {words(x)}, name)
                self.assertAlmostEqual(found[m.LANGUAGES[y][1]] / own_names, 1 / 3, delta=0.08, msg=name)
                self.assertTrue(set(self.lists(local)) <= names and not set(local) & set(accounts))
                self.assertEqual(len(local), 400 * len(names) // 6 if how else 0)
                theirs = sum(v for k, v in found.items() if k in m.LANGUAGES[x][2] and x != y)
                self.assertAlmostEqual(theirs / len(accounts), float(name[5:]) if name.startswith("left/") else 0,
                                       delta=0.01, msg=name)


class TheTable(Base):
    """reports/r766/local_trials.tsv: what the program wrote with lists that are not here."""

    def test_the_rows(self):
        m, rows = self.m, self.m.R765.table(self.m.LOCAL_TSV)
        self.assertEqual(tuple(rows[0]), m.COLUMNS)
        self.assertTrue(m.LOCAL_TSV.read_text(encoding="utf-8").startswith(m.LOCAL_HEAD))
        for r in rows:
            self.assertAlmostEqual(sum(int(r[k]) for k in ("NEAR", "OPEN", "FAR")), 100, delta=1, msg=str(r))
            self.assertGreaterEqual(int(r["trials"]), 150)
        self.assertEqual({r["part"] for r in rows}, {"archives", "chains"})
        self.assertEqual({int(r["trials"]) for r in rows if r["part"] == "archives"}, {m.TRIALS})
        self.assertEqual(len({(r["words"], r["accounts"]) for r in rows}), len(rows))
        self.assertEqual(sum(map(len, m.local_trials().values())), len(rows))

    @unittest.skipUnless(os.environ.get("LINA_R765_LISTS"), "needs LINA_R765_LISTS")
    def test_made_again_with_fewer_trials(self):
        m, own = self.m, self.m.Local(Path(os.environ["LINA_R765_LISTS"]))
        readme = flat("reports/r766/README.md")
        self.assertIn("Hattic has {} words that count, Hurrian {} and {}, Sumerian in Wiktionary {}.".format(
            *(len(own(m.FRONTS[x])) for x in ("Hattic", *m.HURRIAN, m.SUMERIAN[1]))), readme)
        table = m.local_trials()["archives"]
        cases = m.archives(own)
        self.assertEqual([f"{accounts} | {front}" for front, accounts, _ in cases], list(table))
        for front, accounts, make in cases[::6]:
            far = m.rates(make, "again", 25)["distance"][1]
            self.assertLess(abs(far - table[f"{accounts} | {front}"]["distance"][1]), 220, (front, accounts))


class TheReport(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.d = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))
        cls.archives, cls.chains = (cls.d["local trials"][k] for k in ("archives", "chains"))
        cls.knossos, cls.here = cls.d["knossos as it stands"], cls.d["chains from the repository"]

    def test_the_results_file_is_the_report(self):
        self.assertEqual(self.m.text(self.d), self.m.OUT_RESULTS.read_text(encoding="utf-8"))

    def test_a_shorter_run_gives_the_same_picture(self):
        got = json.loads(json.dumps(self.m.build(25, 60)))
        for part in ("counted before", "names in the archives", "local trials"):                 # nothing is drawn here
            self.assertEqual(got[part], self.d[part])
        self.assertEqual([list(got[k]) for k in got if isinstance(got[k], dict)],
                         [list(self.d[k]) for k in self.d if isinstance(self.d[k], dict)])
        for k, x in self.knossos.items():
            self.assertEqual(x["words"], got["knossos as it stands"][k]["words"])
            self.assertLess(abs(x["distance"][1] - got["knossos as it stands"][k]["distance"][1]), 170, k)
        for k, x in got["chains from the repository"].items():
            self.assertLess(abs(x["2 as low"] - self.here[k]["2 as low"]), 25, k)

    def land(self, name: str, *fronts: str) -> list:
        """The rows of made-up accounts, "Akkadian, 75% names" and so on."""
        return [self.archives[f"{name} | {front}"] for front in fronts]

    def foreign(self) -> dict:
        """The chains with a language that has left no names in the accounts, by its share of the vessels' words."""
        return {100: self.chains[self.m.FOREIGN], **{
            k: self.chains[f"the same for {k}% of the words, the rest names of the land"]
            for k in (90, 80, 67, 50, 33)}}

    def test_what_the_round_says(self):
        """The order that the text gives, whatever the exact numbers."""
        m, near = self.m, lambda some: [x["NEAR"] for x in some]
        hittite = [f"{x}, in Hattic's lengths" for x in m.HITTITE]
        akkadian, sumerian = (self.land("Akkadian, 75% names", *x) for x in ((m.SCHOLARS, m.INFLECTED), m.SUMERIAN))
        self.assertGreater(min(near(sumerian)), 0.65 * max(near(akkadian)))                           # nearly as near
        own, (hattic, *hurrian) = (self.land("Hittite, 75% names", *x) for x in (hittite, ("Hattic", *m.HURRIAN)))
        self.assertTrue(min(near(own)) < hattic["NEAR"] and max(near(own)) < hattic["NEAR"] + 8)       # as near as
        for x in (*sumerian, hattic, *hurrian, self.knossos["all words | names of Cretan places"]):
            self.assertLessEqual(x["FAR"], 3)                                               # another one of the land
        luwian, = self.land("Akkadian, 75% names", "Luwian")
        others = self.land("Hittite, 75% names", m.SCHOLARS, m.SUMERIAN[0])
        self.assertLess(max(near([luwian, *others])), 10)                         # a foreign one is hardly ever NEAR,
        self.assertTrue(others[0]["FAR"] < 50 < min(luwian["FAR"], others[1]["FAR"]))             # but not always FAR
        # the names bring the other language near at Knossos and in Hittite texts, but not in the Akkadian accounts
        kinds = ("without the names of persons", "all words", "the names of persons alone")
        places, greek = (near(self.knossos[f"{k} | {x}"] for k in kinds) for x in (
            "names of Cretan places", "Greek words, in the lengths of the places"))
        self.assertTrue(places == sorted(places) and places[0] < 12 and places[2] > 50 and min(greek) > places[2])
        self.assertLess(self.knossos["all words | Greek words cited from Homer"]["NEAR"], places[1])
        self.assertGreater(near(self.land("Hittite, names alone", "Hattic"))[0], 25 + max(
            near(self.land("Hittite, names alone", *hittite))))
        self.assertLess(near(self.land("Hittite, words alone", "Hattic"))[0], 25)
        self.assertGreater(min(near(self.land("Akkadian, names alone", *m.SUMERIAN))), max(
            near(self.land("Akkadian, names alone", m.SCHOLARS, m.INFLECTED))))
        exchanged = [self.archives[f"accounts with {x} | a language"]["NEAR"] for x in (
            "its own words and its own names", "words of another and its own names",
            "its own words and names of another", "words of another and names of another")]
        self.assertEqual(exchanged, sorted(exchanged, reverse=True))
        # R702's number: hardly all of a foreign language; half of it as one language
        one, foreign = self.chains["one ancient language"], self.foreign()
        low = [x["2 as low"] for x in foreign.values()]
        self.assertTrue(low == sorted(low) and low[0] < 1 and low[2] < 12 and abs(low[4] - one["2 as low"]) < 10)
        self.assertLess(abs(foreign[50]["NEAR"] - one["NEAR"]), 10)
        for x in (self.here["two unrelated living languages"], self.chains["two related languages of different lands"]):
            self.assertLess(x["2 as low"], 1)
        self.assertGreater(self.here["one living language"]["2 as low"], one["2 as low"])

    @staticmethod
    def about(x: float) -> str:
        """As the text rounds: to five, but for numbers below 3."""
        return str(round(x)) if x < 3 else str(5 * round(x / 5))

    def cell(self, *some: dict) -> str:
        return " and ".join(f"{self.about(x['NEAR'])}/{self.about(x['FAR'])}" for x in some)

    def near(self, *some: dict) -> str:
        return " and ".join(self.about(x["NEAR"]) for x in some)

    def test_section_62_has_the_numbers(self):
        m, land, cell, near = self.m, self.land, self.cell, self.near
        text = flat("docs/REEVALUATION_2026_09.md")
        section = text[text.index("## 62. "):]
        section = section[:section.index("## 63. ")] if "## 63. " in section else section
        k = lambda which, front: self.knossos[f"{which} | {front}"]
        greek, places, bare = ("Greek words, in the lengths of the places", "names of Cretan places",
                               "without the names of persons")
        own = [f"{x}, in Hattic's lengths" for x in m.HITTITE]
        akkadian, hittite = "Akkadian, 75% names", "Hittite, 75% names"
        shared = lambda some: sorted(int(x["words on both sides"].split(" ")[0]) for x in some)
        one = shared([*land(akkadian, m.SCHOLARS, m.INFLECTED), *land(hittite, *own)])        # the rows of the table
        two = shared([*land(akkadian, *m.SUMERIAN), *land(hittite, "Hattic", *m.HURRIAN)])
        words = self.d["counted before"]["words on stone vessels, and how many of them stand in the accounts too"]
        names = self.d["names in the archives"]
        in_lists = [names[x]["names of persons"] + names[x]["names of places"] for x in ("Knossos", "Pylos")]
        eighty = [land(f"{x}, words alone, 80 words", *y) for x, y in (
            ("Akkadian", (m.SCHOLARS, *m.SUMERIAN)), ("Hittite", (*own, "Hattic")))]
        foreign = [x for part, x in self.foreign().items() if part != 90]
        ancient, living, another = (self.chains["one ancient language"], self.here["one living language"],
                                    self.chains["two languages of one land"])
        whole = lambda some, key, by: by.join(f"{x[key]:.0f}" for x in some)
        row = lambda some, by: " | ".join(whole(some, key, by) for key in ("2 as low", "3 as low", "NEAR", "FAR"))
        printed = self.d["counted before"]["2, as printed: G, by chance, groups"]
        for words_of_it in (
                f"| Knossos (without names of persons) | Greek, of accounts {cell(k('all words', greek))} "
                f"({cell(k(bare, greek))}), of Homer {cell(k('all words', 'Greek words cited from Homer'))} | "
                f"Cretan places {cell(k('all words', places))} ({cell(k(bare, places))}) | |",
                f"| Akkadian | of scholars {cell(*land(akkadian, m.SCHOLARS))}, inflected "
                f"{cell(*land(akkadian, m.INFLECTED))} | Sumerian {cell(*land(akkadian, *m.SUMERIAN))} | Luwian "
                f"{cell(*land(akkadian, 'Luwian'))} |",
                f"| Hittite | {cell(*land(hittite, *own))} | Hattic {cell(*land(hittite, 'Hattic'))}, Hurrian "
                f"{cell(*land(hittite, *m.HURRIAN))} | Akkadian {cell(*land(hittite, m.SCHOLARS))}, Sumerian "
                f"{cell(*land(hittite, m.SUMERIAN[0]))} |",
                f"beside names alone Cretan places are NEAR in {near(k('the names of persons alone', places))}, Hattic "
                f"words in {near(*land('Hittite, names alone', 'Hattic'))}, beside Hittite words in "
                f"{near(*land('Hittite, words alone', 'Hattic'))}.",
                f"beside these names it is NEAR in {near(*land('Akkadian, names alone', *m.SUMERIAN))}, Akkadian in "
                f"{near(*land('Akkadian, names alone', m.SCHOLARS, m.INFLECTED))}.",
                f"With half names Sumerian has {near(*land('Akkadian, 50% names', *m.SUMERIAN))}, Hattic "
                f"{near(*land('Hittite, 50% names', 'Hattic'))}; with a quarter "
                f"{near(*land('Akkadian, 25% names', *m.SUMERIAN))}, Hattic "
                f"{near(*land('Hittite, 25% names', 'Hattic'))}.",
                f"R702 has {words[1]} of {words[0]}, made-up accounts {one[0]} to {one[-1]} of 64 for one language, "
                f"{two[0]} to {two[-1]} for two.",
                f"lie at 1,057 from those of the accounts ({printed[0]} where chance gives {printed[1]}).",
                f"in which one language lies at about {round(ancient['middle of 2'], -2):,} and a foreign one at "
                f"{round(foreign[0]['middle of 2'], -2):,}.",
                f"| the accounts' language: ancient; living | {row((ancient, living), '; ')} |",
                f"| another one of the land | {row((another,), '')} |",
                f"| a foreign one: 100, 80, 67, 50, 33% | {row(foreign, ', ')} |",
                f"none of {foreign[0]['chains']} trials with 42 pairs of languages would give so low a number, if "
                "four fifths were, "
                f"{foreign[1]['2 as low']:.0f} of 100; if half were, and the rest names of the land, "
                f"{foreign[3]['2 as low']:.0f}, as in one language",
                f"beside 80 of them Akkadian is NEAR in {near(eighty[0][0])} and Sumerian in {near(*eighty[0][1:])}, "
                f"Hittite in {near(*eighty[1][:2])}, Hattic in {near(eighty[1][2])};",
                f"by R761's lists {in_lists[0]}% of the different ones at Knossos, {in_lists[1]}% at Pylos",
                "R761's review had already counted the distance: for stone and metal 705, without a plain vowel at the "
                "beginning 576 (forms not merged): OPEN. Stone vessels alone: 1,180 (merged 722), with the vowel.",
                # the rule and the sentences that carry the section
                f"NEAR is up to {m.NEAR}, FAR from {m.FAR:,}. In a trial {sum(m.STONE.values())} other words,",
                f"stand beside {m.SIZE} of accounts, a tenth misread alike in both.",
                "*So NEAR would prove nothing.* A foreign one is hardly ever NEAR",
                "**the words on stone vessels are hardly all of a language that has left no names in the accounts:**",
                "So the language of the formula stays open.",
                "Hattic, Hurrian and the second Sumerian list have 130 to 300 words"):
            self.assertIn(words_of_it, section)
        self.assertEqual(foreign[0]["2 as low"], 0)                                                         # "none of"

    def test_the_other_documents(self):
        """PAPER.md says it without a number; STATE.md and FINDINGS.md have some."""
        m, k, foreign = self.m, self.knossos, self.foreign()
        near = lambda *some: " and ".join(str(x["NEAR"]) for x in some)
        akkadian, hittite = "Akkadian, 75% names", "Hittite, 75% names"
        own = [f"{x}, in Hattic's lengths" for x in m.HITTITE]
        self.assertIn("beside made-up Akkadian accounts full of names Sumerian words lie nearly as near as Akkadian "
                      "ones, beside Hittite ones Hattic words as near as Hittite.†", flat("PAPER.md"))
        for words in (
                f"Sumerian words are near in {near(*self.land(akkadian, *m.SUMERIAN))} of 100 trials (two sources) and "
                f"Akkadian ones in {near(*self.land(akkadian, m.SCHOLARS, m.INFLECTED))}, beside Hittite ones Hattic "
                f"words in {near(*self.land(hittite, 'Hattic'))} and Hittite ones in "
                f"{near(*self.land(hittite, *own))};",
                f"at Knossos the names of Cretan places in {near(k['all words | names of Cretan places'])} and Greek "
                f"words in {near(k['all words | Greek words, in the lengths of the places'])} (Hittite and Greek "
                "words in the lengths of the others,"):
            self.assertIn(words, flat("STATE.md"))
        self.assertIn("by the review of R761's run: 705, and 576 without a plain vowel at the beginning (the forms of "
                      "a word not merged), which is neither near nor far; for stone vessels alone 1,180, with the "
                      "forms merged 722 (both with the vowel).", flat("STATE.md"))
        self.assertIn("the words on stone vessels are hardly all of a language that has left no names in the accounts, "
                      "but half of them could be, if the rest are names of the land", flat("STATE.md"))
        self.assertIn(f"none of {foreign[100]['chains']} trials with 42 pairs of languages has so low a number then, "
                      "but "
                      f"{foreign[50]['2 as low']:.0f} of 100 if half of the words are names of the land",
                      flat("FINDINGS.md"))


if __name__ == "__main__":
    unittest.main()
