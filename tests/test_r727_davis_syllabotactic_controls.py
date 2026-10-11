"""R727: Davis 2024's syllabotactic test against known answers. The script that ran is the one registered in
fb559de; its repository inputs are unchanged; the engine is checked on synthetic data; the Linear A reading recomputes;
every summary, rate, verdict and qualifier follows from the committed draws, and the results file from the report; no
Linear B word form, Aegean character or Davis pair list is in the outputs. Checks that need the local copies (Davis's
decoded tables, linearb.xyz) run only where those copies exist.
R728 later added step F to the current corpus. R727's Linear A input is the layer before it, which R710 rebuilds byte
for byte (build(with_r728=False)); the input and the reading checks use that rebuilt layer."""
import functools
import hashlib
import importlib.util
import itertools
import json
import random
import re
import statistics
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r727_davis_syllabotactic_controls.py"
REGISTERED_SHA256_LF = "5460dd82f7697eafa926e23269047b89c5c1570ff4ef80bd8d5ed068f414cd1d"   # as committed in fb559de
HAVE_NUMPY = importlib.util.find_spec("numpy") is not None
REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
DRAWS = ROOT / "reports" / "r727" / "davis_syllabotactic_controls_draws.json"
RESULTS = ROOT / "analysis" / "r727_davis_syllabotactic_controls_results.txt"
LA_PIN = "data/corpus_current/linear_a_current.json"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _lf_sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


@functools.lru_cache(maxsize=1)
def _registered_layer() -> str:
    """The current corpus as R727 read it: R710's build without R728's step F, in R710's serialisation."""
    r710 = _load("r710_for_r727_test", "analysis/r710_current_corpus.py")
    return json.dumps(r710.build(with_r728=False)[1], ensure_ascii=False, indent=0) + "\n"


class R727Registration(unittest.TestCase):
    """Checks that need neither numpy nor the local copies."""

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.texts = {p.name: p.read_text(encoding="utf-8") for p in (REPORT, DRAWS, RESULTS)}

    def test_script_is_the_registered_one(self):
        self.assertEqual(_lf_sha(SCRIPT), REGISTERED_SHA256_LF)

    def test_inputs_unchanged(self):
        for rel, digest in self.data["local_inputs"]["repository_lf"].items():
            if rel == LA_PIN:            # the layer before R728's step F, rebuilt
                self.assertEqual(hashlib.sha256(_registered_layer().encode("utf-8")).hexdigest(), digest, rel)
                continue
            self.assertEqual(_lf_sha(rel), digest, rel)

    def test_parameters_are_the_registered_ones(self):
        p = self.data["parameters"]
        self.assertEqual({k: p[k] for k in ("TARGET_PAIRS", "SYN_BENCH_PAIRS", "D_A", "D_PC", "D_PC_LA", "S_SYN", "K_DEG",
                                             "K_SMALL", "K_SYN", "STEPS_PER_EDGE", "N_MC", "SEED", "FIRE_Z")},
                         {"TARGET_PAIRS": 60, "SYN_BENCH_PAIRS": 140, "D_A": 1000, "D_PC": 500, "D_PC_LA": 200,
                          "S_SYN": 400, "K_DEG": 10000, "K_SMALL": 2000, "K_SYN": 1000, "STEPS_PER_EDGE": 100,
                          "N_MC": 1000000, "SEED": 727, "FIRE_Z": 2.0})

    def test_stage0_reproduced_davis(self):
        s0 = self.data["stage0"]
        self.assertTrue(s0["all_ok"])
        self.assertEqual({k: s0[k]["score"] for k in ("CS_LB", "CS_LA", "CH_LB", "CH_LA")},
                         {"CS_LB": 52, "CS_LA": 30, "CH_LB": 40, "CH_LA": 32})

    def test_no_licensed_content_in_outputs(self):
        lb_form = re.compile(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])")
        aegean = re.compile("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]")
        for name, text in self.texts.items():
            self.assertIsNone(lb_form.search(text), name)
            self.assertIsNone(aegean.search(text), name)
            self.assertIsNone(re.search(r"\bAB\d\d\b", text), name)
            for canary in ("pa-ro", "ko-wo", "e-ke", "o-na-to", "PA-RO", "KO-WO"):
                self.assertNotIn(canary, text, name)
        self.assertFalse([k for k in self.data if "pairs" in k.lower() and k != "pairs_available"])


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the R727 engine")
class R727Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r727_test", SCRIPT)
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.draws = json.loads(DRAWS.read_text(encoding="utf-8"))

    def test_exact_moments_equal_enumeration(self):
        m = self.mod
        rng = random.Random(7)
        for n in (5, 6):
            for _ in range(5):
                bench = m.Benchmark({(rng.randrange(n), rng.randrange(n)) for _ in range(12)}, n)
                target = list({(rng.randrange(n), rng.randrange(n)) for _ in range(8)})
                mean, var = bench.moments(target)
                sc = [int(sum(bool(bench.B[p[a], p[b]]) for a, b in target)) for p in itertools.permutations(range(n))]
                self.assertAlmostEqual(mean, statistics.fmean(sc), places=9)
                self.assertAlmostEqual(var, statistics.pvariance(sc), places=9)

    def test_fixed_diagonal_tables(self):
        m = self.mod
        import numpy as np
        rng = random.Random(8)
        bench = m.Benchmark({(rng.randrange(m.N), rng.randrange(m.N)) for _ in range(120)}, m.N)
        g = m.fixed_diag_tables(bench.pairs, 20, 9, m.N)
        self.assertTrue((g.sum(axis=2) == bench.B.sum(axis=1)).all())
        self.assertTrue((g.sum(axis=1) == bench.B.sum(axis=0)).all())
        self.assertTrue((g[:, np.arange(m.N), np.arange(m.N)] == np.diag(bench.B)).all())
        self.assertGreater(float((g != bench.B[None]).any(axis=(1, 2)).mean()), 0.9)

    def test_readers(self):
        m = self.mod
        L = "\U0001076B"
        self.assertEqual(m.la_word("A-SA", "ab"), ["A", "SA"])
        self.assertEqual(m.la_word("A-[?]-SA", "a" + L + "b"), ["A", None, "SA"])
        self.assertEqual(m.la_word("]A-SA", "ab"), ["A", "SA"])
        self.assertEqual(m.la_word("A-SA[-RE", "abc"), ["A", "SA", None, "RE"])
        self.assertEqual(m.la_word("RA₂-TI", "ab"), ["RA2", "TI"])
        self.assertEqual(m.la_word("A-RE?-SA", "abc"), ["A", None, None, None, "SA"])
        self.assertIsNone(m.la_word("A", "a"))
        self.assertEqual(m.la_word("A-SA", "a" + L), "UNALIGNED")
        self.assertEqual([m.lb_canon(x) for x in ("*79", "*085", "nwa", "ra2", "*086", "•", "")],
                         ["ZU", "AU", "NWA", "RA2", "*86", None, None])
        rec = {"transliteratedWords": ["a-ra", "[", "ko-wo", "]", "-ti-ra", "\n", "]", "te-re", "⟦", "sa-ra", "⟧"]}
        words = m.lb_record_words(rec)
        self.assertEqual([(w[0], w[1]) for w in words],
                         [(["A", "RA"], False), ([None, "TI", "RA"], False), (["TE", "RE"], False),
                          (["SA", "RA"], False)])
        self.assertEqual(m.lb_site("KN Ai 63", {"label": "KN Ai 63"}), "KN")
        pairs, used = m.cut_target([[[0, 1, 2]], [[2, 3]]], limit=3)
        self.assertEqual((pairs, used), ([(0, 1), (1, 2), (2, 3)], 2))
        self.assertIsNone(m.cut_target([[[0, 1]]], limit=2)[1])

    def test_linear_a_side_recomputes(self):
        m = self.mod
        with tempfile.TemporaryDirectory() as td:
            layer = Path(td) / "linear_a_registered.json"
            layer.write_text(_registered_layer(), encoding="utf-8", newline="\n")
            saved, m.LA_CURRENT = m.LA_CURRENT, layer
            try:
                docs, census = m.la_documents()
            finally:
                m.LA_CURRENT = saved
        self.assertEqual(census, self.data["census"]["linear_a"])
        self.assertEqual(len(m.pairs_of([m.indexed(w, m.IDX21) for w in docs])), self.data["sizes"]["benchmarks"]["repo_LA"])

    def test_derived_from_draws(self):
        m = self.mod
        rows = {k: [dict(zip(v, vals)) for vals in zip(*v.values())] for k, v in self.draws.items()}
        syn = {k: rows.pop(k) for k in ("C1_LA_LA", "C2_LB_LA")}
        derived = m.derive(rows, syn, self.data["davis_comparisons"], self.data["stage0"])
        for key, value in derived.items():
            self.assertEqual(value, self.data[key], key)

    def test_results_file_follows_from_report(self):
        self.assertEqual(self.mod.render(self.data), RESULTS.read_text(encoding="utf-8").replace("\r\n", "\n"))

    def test_verdict_rules(self):
        m = self.mod
        self.assertEqual(m.verdict_a(0.5, 0.5, 0.0, 0.9, 0.0), "FAILS_SHARED_SCRIPT_CONTROL")
        self.assertEqual(m.verdict_a(0.5, 0.49, 0.5, 0.9, 1.0), "FAILS_ONLY_WITH_NAMES")
        self.assertEqual(m.verdict_a(0.5, 0.49, 0.49, 0.9, 1.0), "UNRELIABLE")
        self.assertEqual(m.verdict_a(0.0, 0.0, 0.0, 0.05, 0.8), "HOLDS_SHARED_SCRIPT_CONTROL")
        self.assertEqual(m.verdict_a(0.0, 0.0, 0.0, 0.05, 0.79), "UNPOWERED")
        self.assertEqual(m.verdict_a(0.49, 0.6, 0.6, 0.06, 1.0), "UNRELIABLE")
        self.assertEqual(m.qualifier_a(0.01, 0.01), "CH_LA_ABOVE_LINEAR_B_REFERENCE")
        self.assertEqual(m.qualifier_a(0.02, 0.0), "CH_LA_INTERMEDIATE")
        self.assertEqual(m.qualifier_a(0.0, 0.25), "CH_LA_WITHIN_LINEAR_B_RANGE")
        self.assertEqual(m.verdict_b([0.11, 0.0], 1.0, 3.0, 0.0, 0.0, 0.0), "DEGREE_NULL_MISCALIBRATED")
        self.assertEqual(m.verdict_b([0.1, 0.1], 0.79, 3.0, 0.0, 0.0, 0.0), "DEGREE_NULL_UNPOWERED")
        self.assertEqual(m.verdict_b([0.0, 0.0], 0.8, 1.99, 0.0, 0.0, 0.0), "NOT_BEYOND_SIGN_DEGREE")
        self.assertEqual(m.verdict_b([0.0, 0.0], 0.8, 2.0, 0.01, 0.01, 0.10), "BEYOND_DEGREE_AND_BEYOND_LINEAR_B")
        self.assertEqual(m.verdict_b([0.0, 0.0], 0.8, 2.0, 0.01, 0.01, 0.11), "BEYOND_DEGREE_SPECIFICITY_UNRESOLVED")
        self.assertEqual(m.verdict_b([0.0, 0.0], 0.8, 2.0, 0.02, 0.0, 0.0), "BEYOND_DEGREE_SPECIFICITY_UNRESOLVED")
        self.assertEqual(m.verdict_b([0.0, 0.0], 0.8, 2.0, 0.0, 0.25, 0.0), "BEYOND_DEGREE_NOT_LANGUAGE_SPECIFIC")
        self.assertEqual(m.verdict_b([0.0, 0.0], 0.8, 2.0, 0.0, 0.0, 0.5), "BEYOND_DEGREE_NOT_LANGUAGE_SPECIFIC")

    def test_draws_complete(self):
        p = self.data["parameters"]
        want = {"A_LB_to_LA": p["D_A"], "A_NONAME_to_LA": p["D_A"], "PC_KN_to_PY": p["D_PC"], "PC_PY_to_KN": p["D_PC"],
                "PC_LA_halves": p["D_PC_LA"], "C1_LA_LA": p["S_SYN"], "C2_LB_LA": p["S_SYN"]}
        for arm, n in want.items():
            self.assertEqual(len(self.draws[arm]["z21"]), n, arm)

    def test_local_davis_tables(self):
        m = self.mod
        if not m.DAVIS_TABLES.exists():
            self.skipTest("Davis's decoded tables are a local copy (set LINA_DAVIS_TABLES)")
        self.assertEqual(m.stage0(m.load_davis()), self.data["stage0"])

    def test_local_linear_b(self):
        m = self.mod
        if not m.LB_JS.exists():
            self.skipTest("linearb.xyz is a local research copy (set LINA_LINEARB_JS)")
        davis = m.load_davis() if m.DAVIS_TABLES.exists() else None
        lb_docs, census = m.lb_documents()
        self.assertEqual(census, self.data["census"]["linear_b"])
        if davis is None:
            return
        pool = [m.indexed([w for w, _, _ in words], m.IDX21) for _, words in lb_docs]
        b84 = m.Benchmark(davis["8.4"], m.N)
        col = self.draws["A_LB_to_LA"]
        for d in range(5):
            order = list(range(len(pool)))
            random.Random(f"R727/A_ALL/{d}").shuffle(order)
            target, _ = m.cut_target([pool[i] for i in order])
            self.assertEqual(b84.score(target), col["obs"][d])
            self.assertEqual(m.davis_z(target, b84), col["z21"][d])
            self.assertEqual(m.present_z(target, b84)[0], col["zp"][d])


if __name__ == "__main__":
    unittest.main()
