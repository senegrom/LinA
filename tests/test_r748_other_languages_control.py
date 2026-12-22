"""R748, before its run: the spelling rules give spellings that stand in Linear B's own list for words whose sounds are
known; a sound without a rule stops the script; the surrogates are R701's and R704's, written as distributions, and
Linear A's published values come out with them; vocabularies made up from a model are told apart (without a layer few of
their samples reach Linear A's z, with a planted fifth of Linear B names many do); the calibration, the planted layers
and the contrast inside Linear A are tried on small inputs; every branch of the verdict rule is taken by made-up rows;
and main() runs through on invented word lists. No test opens the word lists of the other languages before the run;
after it the report is held to its own arithmetic, and three languages are run again where the lists are at hand."""
import collections
import hashlib
import importlib.util
import io
import itertools
import json
import os
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r748" / "other_languages_control.json"
RESULTS = ROOT / "analysis" / "r748_other_languages_control_results.txt"
R704 = ROOT / "reports" / "r704" / "onomastic_bridge_calibration.json"
# the sounds of Greek words, and a spelling that the tablets have (each is looked up in Linear B's list below)
KNOWN = {"t r i p o s": "ti-ri-po", "kʰ a l k o s": "ka-ko", "a m n i s o s": "a-mi-ni-so", "k n o s o s": "ko-no-so",
         "p a n t e s": "pa-te", "pʰ a i s t o s": "pa-i-to", "w r i dz a": "wi-ri-za", "k o r w a": "ko-wa",
         "kʷ a s i l e u s": "qa-si-re-u", "kʷ a s i l e w s": "qa-si-re-u", "kʰ r u s o s": "ku-ru-so",
         "h i j e r e u s": "i-je-re-u", "s t a tʰ m o s": "ta-to-mo", "d o s m o s": "do-so-mo",
         "p e r u s i n w o s": "pe-ru-si-nu-wo", "k e r a h a": "ke-ra-a"}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class OtherLanguages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load("r748_for_test", "analysis/r748_other_languages_control.py")
        cls.r701 = cls.m._load("r701_for_r748_test", "analysis/r701_formant_transfer_crossfit.py")
        cls.value, cls.names, cls.words = cls.m.linear_b_values(cls.r701)
        cls.baseline = cls.r701.r692.CORPUS

    def spelled(self, text, **kw):
        return "-".join(self.m.spell([s for x in text.split() for s in self.m.sounds(x)], **kw)).lower()

    # --------------------------------------------------------------------------------------------------- the spelling
    def test_known_words(self):
        lexicon = {w.lower() for w in self.r701.r692.load_lb()[0]}
        for sounds, want in KNOWN.items():
            self.assertEqual(self.spelled(sounds), want, sounds)
            self.assertIn(want, lexicon)
        self.assertEqual(self.spelled("e l a i w o n", second_i=False), "e-ra-wo")
        self.assertIn("e-ra-wo", lexicon)
        self.assertEqual(self.spelled("i a"), "i-a")                     # an i that begins a word is no second vowel
        self.assertEqual(self.spelled("k a t t a"), "ka-ta")             # a doubled sound once
        self.assertEqual(self.spelled("a j j a"), "a-ja")                # a doubled glide too, before it can close
        self.assertEqual(self.spelled("t j a d w o"), "ti-ja-du-wo")
        self.assertEqual(self.spelled("j i w u"), "i-u")                 # no JI, no WU
        self.assertEqual(self.spelled("s t k"), "")                      # no vowel, no sign

    def test_silent_sounds_and_glides(self):
        """A silent sound parts two vowels and nothing else; a glide that closes a syllable is written like the second
        vowel of a diphthong, whichever of the two the source writes."""
        words = "s a h a t a", "s a ʔ h a t a", "k h a t a", "a t h a", "h a t a h"
        self.assertEqual([self.spelled(x) for x in words], ["sa-a-ta", "sa-a-ta", "ka-ta", "a-ta", "a-ta"])
        for a, b in (("a w t o", "a u t o"), ("s a j t a", "s a i t a"), ("k e w", "k e u"), ("t a j", "t a i")):
            self.assertEqual(self.spelled(a), self.spelled(b), a)
            self.assertEqual(self.spelled(a, second_i=False), self.spelled(b, second_i=False), a)
        self.assertEqual(self.spelled("s a j t a", second_i=False), "sa-ta")
        self.assertEqual(self.spelled("r a h i", second_i=False), "ra-i")           # two syllables, no diphthong

    def test_sounds(self):
        s = self.m.sounds
        self.assertEqual(
            [s(x) for x in ("aː", "ai", "uɔ", "ỹː", "tʃʼ", "dz", "tɬ", "kʷ", "qʷʼ", "kʲ", "ʔ", "h", "⁵¹")],
            [["a"], ["a", "i"], ["u", "o"], ["u"], *[["Z"]] * 3, ["Q"], ["Q"], ["K"], ["-"], ["-"], []])
        self.assertEqual([s("ʁ"), s("ʁ", "K"), s("ʁʷ", "K"), s("ʀ", "K")], [["R"], ["K"], ["Q"], ["R"]])
        for bad in ("ǃ", "x1", "%"):
            with self.assertRaises(SystemExit, msg=bad):
                s(bad)

    def test_language_words(self):
        """Forms are cut at '+'; the uvular fricative is R where the language has no other r-sound or a uvular trill."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "forms.csv").write_text(
                "ID,Language_ID,Segments\n1,aaa,k a t o + m e\n2,aaa,k a t o\n3,bbb,t a l u n a\n4,bbb,a\n"
                "5,ccc,ʁ a t a\n6,ddd,ʁ a t a\n7,ddd,r a\n8,eee,ʁ a t a\n9,eee,r a\n10,eee,ʀ a\n",
                encoding="utf-8")
            self.assertEqual(self.m.language_words(Path(tmp)), {
                "aaa": [("KA", "TO")], "bbb": [("TA", "RU", "NA")], "ccc": [("RA", "TA")], "ddd": [("KA", "TA")],
                "eee": [("RA", "TA")]})

    # ---------------------------------------------------------------------------------------------- the test of a set
    def chance(self, theirs, a, b):
        total, smooth = theirs.totals.get(a, 0), theirs.alpha * len(theirs.inv)
        return (smooth / len(theirs.inv) + (theirs.counts[a][b] if total else 0)) / (total + smooth)

    def test_the_surrogates_are_r701s(self):
        """The weights are proportional to the chance that R701's sampler proposes a pair."""
        words = [("KA", "RU", "TA"), ("KA", "RU"), ("TA", "KA", "KA", "MI"), ("MI", "TA", "RU")]
        signs = sorted({s for w in words for s in w})
        first = collections.Counter(w[0] for w in words if len(w) >= 3)
        theirs = self.r701.TransitionModel(words, set(signs), self.m.ALPHA)
        ours = self.m.model(first, words)
        self.assertEqual(set(ours), {(a, b) for a in first for b in signs})
        for (a, b), w in ours.items():
            self.assertAlmostEqual(w, first[a] * self.chance(theirs, a, b), places=12, msg=(a, b))

    def test_linear_as_three_models(self):
        """F1, F2 and F3 of the baseline corpus against R701's and R704's own samplers, pair by pair."""
        r692 = self.r701.r692
        r704 = self.m._load("r704_for_r748_test", "analysis/r704_onomastic_bridge_calibration.py")
        self.assertEqual(self.m.PRIOR, r704.POS_PRIOR)
        records = r692.load_la_layout()
        entries = {t for r in records for t in r["entries"]}
        words = {t for r in records for t in r["words"]}
        inventory = {s for t in words for s in r692.signs_of(t) if self.r701.plain(s)}
        first = collections.Counter(s[0] for s in map(r692.signs_of, entries)
                                    if len(s) >= 3 and self.r701.plain(s[0]))
        t1 = self.r701.TransitionModel([r692.signs_of(t) for t in words], inventory, self.r701.ALPHA)
        t2 = self.r701.TransitionModel([r692.signs_of(t) for t in words - entries], inventory, self.r701.ALPHA)
        t3 = r704.PositionalModel([r692.signs_of(t) for t in words - entries], t2, self.m.PRIOR)
        initials, models = self.m.linear_a(self.r701, self.baseline)
        self.assertEqual(initials, self.r701.initials(entries))
        self.assertEqual({len(w) for w in models.values()}, {len(first) * len(inventory)})
        rng = random.Random(5)
        for a, b in rng.sample(sorted(models["F1"]), 400):
            n = t3.totals.get(a, 0)
            f3 = ((t3.counts[a][b] if n else 0) + t3.prior * self.chance(t2, a, b)) / (n + t3.prior)
            for name, want in (("F1", self.chance(t1, a, b)), ("F2", self.chance(t2, a, b)), ("F3", f3)):
                self.assertAlmostEqual(models[name][(a, b)], first[a] * want, places=12, msg=(name, a, b))

    def test_draw_and_one_set(self):
        pairs = [("A", str(i)) for i in range(12)]
        cum = list(itertools.accumulate([1] * 11 + [30]))
        rng = random.Random(1)
        sets = [self.m.draw(pairs, cum, 3, rng) for _ in range(2000)]
        self.assertEqual({len(s) for s in sets}, {3})
        self.assertGreater(sum(11 in s for s in sets) / 2000, 0.95)              # thirty of 41 at every draw
        self.assertEqual(self.m.draw(pairs, cum, 12, rng), set(range(12)))
        with self.assertRaises(SystemExit):
            self.m.draw(pairs, cum, 13, rng)
        # the attested pairs are in no surrogate set: with the value 1 for the attested alone d is 1 and the mean 0
        weights, attested = {p: 1.0 for p in pairs}, set(pairs[:3])
        value = {p: 1 for p in attested} | {pairs[5]: -1}
        got = self.m.one_set(attested, weights, value, 400, random.Random(2))
        self.assertEqual(got["d"], 1.0)
        self.assertAlmostEqual(got["null_mean"], -1 / 9, delta=0.02)
        self.assertAlmostEqual(got["surplus"], got["d"] - got["null_mean"])
        self.assertAlmostEqual(got["p"], 1 / 401)

    def test_the_bank_is_the_same_test(self):
        """A set against a bank and the same set against surrogates of its own: the same mean and the same spread; a
        set's own pairs count in no row; a row that is too short stops the script."""
        m = self.m
        weights = m.linear_a(self.r701, self.baseline)[1]["F1"]
        pairs, rng = list(weights), random.Random(6)
        cum = list(itertools.accumulate(weights.values()))
        chosen = {pairs[i] for i in m.draw(pairs, cum, 176, rng)}
        alone = m.one_set(chosen, weights, self.value, 1500, rng)
        rows = m.bank(pairs, cum, self.value, 352, 1500, rng)
        self.assertEqual({len(dict(r)) for r in rows}, {352})
        surplus, p = m.against(chosen, rows, self.value)
        self.assertAlmostEqual(surplus, alone["surplus"], delta=0.005)
        self.assertAlmostEqual(p, alone["p"], delta=0.06)
        small = [[(("A", "1"), 5), (("A", "2"), 1), (("A", "3"), 0)]] * 4
        self.assertEqual(m.against({("A", "1")}, small, {("A", "1"): 5}), (4.0, 1 / 5))        # d 5, surrogates 1
        with self.assertRaises(SystemExit):
            m.against({("A", "1"), ("A", "2"), ("A", "3")}, small, {})

    def test_linear_as_published_values(self):
        """R704's committed numbers for the baseline corpus: 176 initials, +0.091; the surrogates' mean within 0.004.
        And the row that decides, on the current corpus, as the registration states it."""
        r704 = json.loads(R704.read_text(encoding="utf-8"))
        initials, models = self.m.linear_a(self.r701, self.baseline)
        la = self.m.one_set(initials, models["F1"], self.value, 2000, random.Random(3))
        self.assertEqual(len(initials), r704["observed"]["initials"])
        self.assertAlmostEqual(la["d"], r704["observed"]["difference"], places=12)
        self.assertAlmostEqual(la["null_mean"], r704["c1"]["null_mean"], delta=0.004)
        self.assertLess(la["p"], 0.01)
        self.assertEqual(self.baseline, ROOT / "data" / "lineara.xyz" / "inscriptions.json")
        self.assertEqual(self.r701.r692.CORPUS, self.baseline)                                              # put back
        self.assertEqual(len(self.m.linear_a(self.r701, self.baseline, "others")[0]), 129)
        initials, models = self.m.linear_a(self.r701, self.m.CURRENT)
        la = self.m.one_set(initials, models["F1"], self.value, 2000, random.Random(3))
        self.assertEqual((len(initials), round(la["d"], 4)), (175, 0.1029))
        self.assertAlmostEqual(la["surplus"], 0.1146, delta=0.004)
        self.assertAlmostEqual(la["z"], 3.93, delta=0.25)

    # ------------------------------------------------------------------------------- R704's test again, the contrast
    def test_the_calibration_and_the_planted_layers(self):
        """Small numbers. A set that is drawn as the model has it is no more than one in a hundred beyond the line; a
        layer of three tenths is far more often; a surplus beyond every set has the smallest p."""
        initials, models = self.m.linear_a(self.r701, self.baseline)
        got = self.m.r704_again(initials, dict.fromkeys(("F1", "F2", "F3"), models["F1"]), self.value,
                                sorted(self.names), "test", sets=20, planted=20, part=20, n_null=60, n_la=100,
                                n_plain=100, sets_f1=40)
        self.assertEqual(({f: x["sets"] for f, x in got["models"].items()}, set(got["power_at_that_line"])),
                         ({"F1": 40, "F2": 20, "F3": 20}, {str(x) for x in self.m.LAYERS}))
        self.assertEqual(got["largest_calibrated_p"], max(x["calibrated_p"] for x in got["models"].values()))
        power = got["power_at_that_line"]
        self.assertGreater(power["0.3"], power["0.15"] - 0.3)
        self.assertGreaterEqual(power["0.3"], 0.4)
        jobs = (models["F1"], 176, self.value, 6, 60, "seed", 0.0, ())
        self.assertEqual(self.m.tested_sets(jobs), self.m.tested_sets(jobs))                      # the seed fixes it
        planted = self.m.tested_sets((models["F1"], 176, self.value, 12, 60, "seed", 0.9, tuple(sorted(self.names))))
        self.assertGreater(sum(x for x, _ in planted) / 12, 0.25)        # nine tenths of name initials: a strong lean

    def test_r704s_rule(self):
        """The label that R704's rule gives, by the calibrated p of the three models and the power."""
        m, real = self.m, (self.m.one_set, self.m.sets_of)
        pairs = {("A", str(i)): 1.0 for i in range(30)}

        def label(p1, p3, strong):
            """200 sets with surpluses 0 to 199; Linear A's surplus is set so that p = share of sets as high."""
            at = iter((200 - 201 * p1 + 1, 200 - 201 * p1 + 1, 200 - 201 * p3 + 1))
            m.one_set = lambda *a: {"surplus": next(at), "z": 0, "p": 0}
            m.sets_of = lambda w, s, v, name, *a: (
                [(500 if strong else 0, 0)] * 20 if name.startswith("planted") else [(k, 0.5) for k in range(200)])
            try:
                got = m.r704_again({("A", "1")}, dict.fromkeys(("F1", "F2", "F3"), pairs), {}, [], "x", sets=200,
                                   planted=20, n_plain=10, sets_f1=200)
                self.assertEqual(got["line_of_one_in_a_hundred"], 198)
                return got["r704s_rule_gives"]
            finally:
                m.one_set, m.sets_of = real
        self.assertEqual([label(0.005, 0.005, True), label(0.02, 0.005, True), label(0.02, 0.06, True),
                          label(0.005, 0.005, False)],
                         ["FORMANT_LINK_CALIBRATED", "INDETERMINATE", "POSITIONAL_NULL_EXPLAINS", "CONTROL_FAIL"])

    def test_the_contrast_by_hand(self):
        """Four entry words that begin like names and four others that begin like words: 1 less -1, and a relabelling is
        as high once in 70 deals."""
        m, real = self.m, self.m.linear_a_words
        good = {("KA", s, "TA") for s in ("RU", "MI", "TE", "SI")}
        bad = {("TU", s, "TA") for s in ("RU", "MI", "TE", "SI")}
        value = {w[:2]: 1 for w in good} | {w[:2]: -1 for w in bad}
        m.linear_a_words = lambda r701, corpus, fold=False: (good, bad)
        try:
            got = m.contrast(self.r701, Path("x.json"), value, 20000)
        finally:
            m.linear_a_words = real
        self.assertEqual((got["words_in_entries"], got["other_words"], got["difference"]), (4, 4, 2.0))
        self.assertAlmostEqual(got["p"], 1 / 70, delta=0.004)

    def test_the_contrast_counts_different_pairs(self):
        """Two entry words that begin alike count once: 1/2 less -1/2, and not 2/3 less -1/2."""
        m, real = self.m, self.m.linear_a_words
        entries = {("KA", "RU", "TA"), ("KA", "RU", "MI"), ("KA", "TE", "TA")}
        others = {("TU", "RU", "TA"), ("TU", "MI", "TA")}
        m.linear_a_words = lambda r701, corpus, fold=False: (entries, others)
        try:
            got = m.contrast(self.r701, Path("x.json"), {("KA", "RU"): 1, ("TU", "RU"): -1}, 10)
        finally:
            m.linear_a_words = real
        self.assertEqual((got["words_in_entries"], got["difference"]), (3, 1.0))

    def test_signs_with_a_2_or_a_3_are_folded(self):
        """RA2, PA3 and the like become the plain sign, a word that is then an entry word leaves the others."""
        fold = lambda w: tuple(x[:-1] if x[-1] in "23" else x for x in w)
        entries, others = self.m.linear_a_words(self.r701, self.m.CURRENT)
        got = self.m.linear_a_words(self.r701, self.m.CURRENT, True)
        letters = lambda ws: {w for w in ws if all(self.r701.plain(x) for x in w)}
        for digit in "23":
            self.assertTrue(any(x.endswith(digit) for w in letters(entries) for x in w), digit)
        self.assertEqual(letters(got[0]), {fold(w) for w in letters(entries)})
        self.assertEqual(letters(got[1]), {fold(w) for w in letters(others)} - letters(got[0]))

    # ---------------------------------------------------------------------------------------------- made-up languages
    def made_up(self, layer, rng, n=700):
        """A vocabulary from Linear A's own sign patterns; a share `layer` of its words begins like a Linear B name."""
        weights = self.m.linear_a(self.r701, self.baseline)[1]["F1"]
        pairs = list(weights)
        cum = list(itertools.accumulate(weights.values()))
        names = sorted(self.names)
        signs = sorted({p[1] for p in pairs})
        out = set()
        while len(out) < n:
            p = rng.choice(names) if rng.random() < layer else pairs[rng.choices(range(len(pairs)), cum_weights=cum)[0]]
            out.add(p + tuple(rng.choice(signs) for _ in range(rng.choice((1, 2)))))
        return sorted(out)

    def test_made_up_languages(self):
        """Eight vocabularies without a layer and eight with a fifth: Linear A's z on the baseline corpus (3.36) is
        reached by few samples of the first and by many of the second, and the mean surplus tells them apart; their
        initials meet Linear B's lists above the line, those of a vocabulary of random signs below it."""
        m = self.m
        got = {}
        for layer in (0.0, 0.20):
            rows = [m.run_language(f"{layer} {k}", self.made_up(layer, random.Random(f"{layer}{k}")), self.value,
                                   samples=3, n_null=200) for k in range(8)]
            samples = [s for r in rows for s in r["samples"]]
            got[layer] = {k: sum(map(fn, samples)) / len(samples) for k, fn in (
                ("reach", lambda s: s["z"] >= 3.36), ("surplus", lambda s: s["surplus"]),
                ("meet", lambda s: s["meet"]))}
        self.assertLess(got[0.0]["reach"], 0.15)
        self.assertGreater(got[0.20]["reach"], 0.25)
        self.assertLess(got[0.0]["surplus"], 0.04)
        self.assertGreater(got[0.20]["surplus"], 0.06)
        self.assertTrue(all(x["meet"] > m.MEET_LINE + 0.03 for x in got.values()), got)
        signs, rng = sorted({s for p in self.value for s in p}), random.Random(8)
        noise = sorted({tuple(rng.choice(signs) for _ in range(3)) for _ in range(700)})
        row = m.run_language("noise", noise, self.value, samples=1, n_null=50)["samples"][0]
        self.assertLess(row["meet"], m.MEET_LINE)
        self.assertIsNone(m.run_language("short", [("KA", "RU", "TA")] * 5, self.value))

    def test_a_language_by_its_own_words(self):
        """The surrogates' first signs are those of the sample, their transitions those of all words of the language;
        the samples differ and each is fixed by its seed."""
        m = self.m
        words = self.made_up(0.0, random.Random(4))
        seen, real = [], m.model
        m.model = lambda first, all_words, signs=None: seen.append((first, all_words)) or real(first, all_words, signs)
        try:
            got = m.run_language("x", words, self.value, samples=2, n_null=50)
        finally:
            m.model = real
        self.assertEqual([sum(first.values()) for first, _ in seen], [s["words"] for s in got["samples"]])
        self.assertTrue(all(w is words for _, w in seen))
        self.assertNotEqual(got["samples"][0], got["samples"][1])
        self.assertEqual(got, m.run_language("x", words, self.value, samples=2, n_null=50))
        self.assertGreater(len(words), max(s["words"] for s in got["samples"]))             # a sample is not the whole

    # ---------------------------------------------------------------------------------------------------- the verdict
    def test_the_verdict_rule(self):
        m, la = self.m, {"surplus": 0.12, "z": 4.0}

        def rows(z_share, surplus, meet=0.45, n=40, families=10):
            """n languages over the families, each with ten samples, a share of them at Linear A's z."""
            k = round(10 * z_share)
            sample = lambda i: {"z": 4.0 if i < k else 0.0, "surplus": surplus, "meet": meet}
            return ({f"l{i}": {"samples": [sample(j) for j in range(10)]} for i in range(n)},
                    {f"l{i}": f"f{i % families}" for i in range(n)})

        for want, (r, f) in (("OTHER_LANGUAGES_DO_NOT_LEAN", rows(0.0, 0.03)), ("INDETERMINATE", rows(0.0, 0.031)),
                             ("INDETERMINATE", rows(0.1, 0.0)), ("OTHER_LANGUAGES_LEAN_TOO", rows(0.2, 0.0)),
                             ("OTHER_LANGUAGES_LEAN_TOO", rows(0.0, 0.06)), ("INDETERMINATE", rows(0.0, 0.059)),
                             ("CONTROL_FAIL", rows(0.0, 0.0, meet=0.369)), ("CONTROL_FAIL", rows(0.0, 0.03, meet=0.2)),
                             ("OTHER_LANGUAGES_LEAN_TOO", rows(0.5, 0.2, meet=0.2)),             # a lean that is found
                             ("INDETERMINATE", rows(0.1, 0.0, meet=0.2)), ("INDETERMINATE", rows(0.0, 0.04, meet=0.2)),
                             ("OTHER_LANGUAGES_DO_NOT_LEAN", rows(0.0, 0.0, meet=0.371))):
            self.assertEqual(m.verdict(la, r, f)["verdict"], want)
        self.assertEqual([round(m.verdict(la, *rows(0.0, x))["size"], 3) for x in (0.0, -0.05, 0.0951)],
                         [0.252, 0.252, 0.052])                            # M below zero does not raise Linear A's size
        r, f = rows(0.0, 0.0)
        r[m.GREEK] = {"samples": [{"z": 9, "surplus": 9, "meet": 9}]}                            # Greek does not count
        f[m.GREEK] = "f0"
        r["few"], f["few"] = None, "f1"                                      # nor does a language of too few initials
        v = m.verdict(la, r, f)
        self.assertEqual((v["languages"], v["families"], v["mean_surplus"]), (40, 10, 0.0))
        self.assertEqual(v["verdict"], "OTHER_LANGUAGES_DO_NOT_LEAN")

    def test_a_family_counts_once(self):
        """Thirty relatives that lean and one language of another family that does not: half, not thirty of 31; and the
        numbers without Indo-European leave that family out."""
        lean, flat = ({"samples": [{"z": z, "surplus": s, "meet": 0.5}]} for z, s in ((5, 0.1), (0, 0)))
        rows = {f"l{i}": lean for i in range(30)} | {"x": flat}
        family = {f"l{i}": "Indo-European" for i in range(30)} | {"x": "alone"}
        v = self.m.verdict({"surplus": 0.12, "z": 4.0}, rows, family)
        self.assertAlmostEqual(v["share_with_linear_as_z"], 0.5)
        self.assertAlmostEqual(v["mean_surplus"], 0.05)
        self.assertEqual(v["without_indo_european"]["mean_surplus"], 0.0)

    # ------------------------------------------------------------------------------------ the whole, on invented lists
    def test_main_on_invented_lists(self):
        """main() with small numbers on six invented word lists: another file than the registered one stops it; the row
        of the current corpus decides and the baseline's stands beside it; the second i is left out in its own run."""
        m = self.m
        small = {"SIZE": 60, "SAMPLES": 2, "N_NULL": 30, "N_NULL_LA": 60, "CAL_PART": 10,
                 "N_NULL_CAL": 20, "PLANTED": 10, "N_PLAIN": 30, "N_LABELS": 30}
        keep = {k: getattr(m, k) for k in (*small, "HASHES", "OUT_JSON", "OUT_RESULTS")}
        defaults = {f: f.__defaults__ for f in (m.run_language, m.r704_again, m.contrast)}
        rng = random.Random(3)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            names = [m.GREEK, "l1", "l2", "l3", "l4", "few"]
            with (folder / "forms.csv").open("w", encoding="utf-8", newline="") as fh:
                fh.write("ID,Language_ID,Segments\n")
                for k, name in enumerate(names):
                    for i in range(12 if name == "few" else 260):
                        word = " ".join(f"{rng.choice('ptkmnrsw')} {rng.choice(['a', 'e', 'i', 'o', 'u', 'ai'])}"
                                        for _ in range(3))
                        fh.write(f"{k}-{i},{name},{word}\n")
            (folder / "languages.csv").write_text("ID,Name,Family\n" + "".join(
                f"{x},Name {x},{f}\n" for x, f in zip(names, ("Indo-European", "Indo-European", "A", "B", "B", "C"))),
                encoding="utf-8")
            env, out = os.environ.get("LINA_NORTHEURALEX"), sys.stdout
            os.environ["LINA_NORTHEURALEX"], sys.stdout = tmp, io.StringIO()
            try:
                m.OUT_JSON, m.OUT_RESULTS = folder / "r" / "o.json", folder / "o.txt"
                for k, v in small.items():
                    setattr(m, k, v)
                m.run_language.__defaults__ = (60, 2, 30)
                m.r704_again.__defaults__ = (1, 20, 10, 10, 20, 60, 30, 30)
                m.contrast.__defaults__ = (30,)
                with self.assertRaises(SystemExit) as stop:
                    m.main([])
                self.assertIn("is not the registered file", str(stop.exception))
                right = {f: hashlib.sha256((folder / f).read_bytes()).hexdigest() for f in keep["HASHES"]}
                for f in right:
                    m.HASHES = right | {f: keep["HASHES"][f]}
                    with self.assertRaises(SystemExit) as stop:
                        m.main([])
                    self.assertIn(f"{f} is not the registered file", str(stop.exception))
                m.HASHES = right
                d = m.main([])
                text = m.OUT_RESULTS.read_text(encoding="utf-8")
            finally:
                sys.stdout = out
                for k, v in keep.items():
                    setattr(m, k, v)
                for f, v in defaults.items():
                    f.__defaults__ = v
                os.environ.pop("LINA_NORTHEURALEX")
                if env is not None:
                    os.environ["LINA_NORTHEURALEX"] = env
        la = d["linear_a"]
        self.assertEqual((d["verdict"]["linear_as_z"], d["by_the_baseline"]["linear_as_z"]),
                         (la["entry words, the current corpus"]["z"], la["entry words, the baseline corpus"]["z"]))
        self.assertEqual((d["verdict"]["languages"], d["verdict"]["families"]), (4, 3))            # no Greek, no 'few'
        self.assertIsNone(d["languages"]["few"]["result"])
        self.assertNotEqual(d["second_i_left_out"]["mean_surplus"], d["verdict"]["mean_surplus"])
        self.assertIn("not counted", next(x for x in text.split("\n") if f"Name {m.GREEK}" in x))
        self.assertEqual(set(d["r704_again"]), {"the baseline corpus", "the current corpus"})
        self.assertIn(f"VERDICT: {d['verdict']['verdict']}", text)

    def test_the_registered_files(self):
        """The registration and the script are the ones that were fixed before the run."""
        for rel, want in (("docs/R748_OTHER_LANGUAGES_CONTROL_REGISTRATION.md",
                           "f9be8092a62c1ef995a8c386eba26aa67955213c35c71703f6bacb740da5bb32"),
                          ("analysis/r748_other_languages_control.py",
                           "94112d2ce098cf48dd54a258e0daddb441002bd31bf253ba3a43b0f624986e37")):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), want, rel)

    # -------------------------------------------------------------------------------------------------- after the run
    def test_the_report(self):
        if not REPORT.exists():
            self.skipTest("the registered run has not been made")
        m, d = self.m, json.loads(REPORT.read_text(encoding="utf-8"))
        rows = {k: v["result"] for k, v in d["languages"].items()}
        family = {k: v["family"] for k, v in d["languages"].items()}
        decides, base = (d["linear_a"][f"entry words, the {x} corpus"] for x in ("current", "baseline"))
        self.assertEqual(json.loads(json.dumps(m.verdict(decides, rows, family))), d["verdict"])
        self.assertEqual(json.loads(json.dumps(m.verdict(base, rows, family))), d["by_the_baseline"])
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(d)) + "\n")
        self.assertEqual((len(rows), d["seed"], d["linear_b"], d["input_sha256"]),
                         (107, m.SEED, {"names": len(self.names), "words": len(self.words)}, m.HASHES["forms.csv"]))
        for k, r in rows.items():
            for s in (r["samples"] if r else ()):
                self.assertAlmostEqual(s["d"] - s["null_mean"], s["surplus"], places=12, msg=k)
        self.assertEqual({len(r["samples"]) for r in rows.values() if r}, {m.SAMPLES})
        folder = os.environ.get("LINA_NORTHEURALEX")
        if folder and (Path(folder) / "forms.csv").is_file():
            words = m.language_words(Path(folder))
            for k in ("fin", "eus", "jpn"):
                got = m.run_language(k, words[k], self.value)
                self.assertEqual(json.loads(json.dumps(got)), rows[k], k)

    def test_nothing_is_said_beyond_the_ceiling(self):
        """No line of the results names a relation of Linear A to a language."""
        if not RESULTS.exists():
            self.skipTest("the registered run has not been made")
        text = RESULTS.read_text(encoding="utf-8")
        for rx in (r"related to", r"cognate", r"candidate", r"affiliat", r"descend"):
            self.assertIsNone(re.search(rx, text, re.I), rx)


if __name__ == "__main__":
    unittest.main()
