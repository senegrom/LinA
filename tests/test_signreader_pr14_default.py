"""Torch-free checks of the default-reader PR #14 comparison: the registered decision rule, the per-document test and
the positive control, the arm preparation on a synthetic main work directory, the ruling-line helpers, the whole path
from stored readings to the verdict on synthetic arms, and the trainers' seed offset
(tools/signreader/compare_default_pr14.py, build_default_pr14.py, eval_rulings_pr14.py, config.py)."""
import importlib
import itertools
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "signreader"
TRAINERS = ("train_detector", "train_classifier", "train_classifier_v2", "train_classifier_v3", "train_boundary")


def _import(name):
    if str(TOOL) not in sys.path:
        sys.path.insert(0, str(TOOL))
    return importlib.import_module(name)


def _snapshot(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): (p.read_bytes() if p.is_file() else None) for p in sorted(root.rglob("*"))}


def _no_seed_offset():
    env = mock.patch.dict(os.environ)
    env.start()
    os.environ.pop("LINA_SEED_OFFSET", None)
    return env


class DefaultPr14DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cmp = _import("compare_default_pr14")

    def test_decision_rule(self):
        self.assertEqual((self.cmp.PRIMARY, self.cmp.PRIMARY_MODE), ("sign_recall", "detected+lm+wb"))

        def v(delta, p, noise, noise_p=None):
            return {"delta": delta, "p": p, "noise_delta": noise, "noise_p": noise_p}

        def d(photo, drawing):
            return self.cmp.decide({"photo": photo, "drawing": drawing})["verdict"]

        ok = v(2, 0.40, -1, 0.6)
        self.assertEqual(d(v(-5, 0.30, None), v(15, 0.001, None)), "ADOPT")         # a significant gain is no harm
        self.assertEqual(d(v(-5, 0.30, 0), v(0, 1.0, 5)), "ADOPT")
        self.assertEqual(d(v(-15, 0.01, 5), ok), "KEEP")                             # harm on photographs
        self.assertEqual(d(ok, v(-15, 0.01, -5)), "KEEP")                            # harm on drawings only
        self.assertEqual(d(v(-15, 0.01, 15), ok), "ADOPT")                           # a tie with the noise control
        self.assertEqual(d(v(-15, 0.01, -15), ok), "ADOPT")
        self.assertEqual(d(v(-15, 0.01, -20), ok), "ADOPT")                          # no larger than the noise control
        self.assertEqual(d(v(-15, 0.05, 0), ok), "ADOPT")                            # p of exactly 0.05
        self.assertEqual(d(v(-15, 0.01, None), v(0, 1.0, None)), "PENDING_NOISE_CONTROL")
        self.assertEqual(d(v(0, 1.0, None), v(-10, 0.04, None)), "PENDING_NOISE_CONTROL")
        res = self.cmp.decide({"photo": v(-15, 0.01, 5), "drawing": v(-15, 0.01, 25)})
        self.assertEqual({k: (x["candidate_harm"], x["harm_counts"]) for k, x in res["views"].items()},
                         {"photo": (True, True), "drawing": (True, False)})
        self.assertIsNone(res["qualifier"])
        noisy = self.cmp.decide({"photo": v(-15, 0.01, 5, 0.03), "drawing": ok})
        self.assertEqual((noisy["verdict"], noisy["qualifier"]), ("KEEP", "noise control significant"))
        with self.assertRaises(TypeError):                                           # whole signs, never ratios
            self.cmp.decide({"photo": v(-0.03, 0.01, 0.01), "drawing": ok})

    def test_a_tie_built_from_counts_is_not_a_harm(self):
        """b loses one sign on nine documents and a2 gains one on the same nine: as ratios the two differences differ
        in their last bits (|b - a| > |a2 - a| in floating point); in whole signs they tie."""
        gold = [23] * 22
        gold[0] += 7
        ma = [15] * 22
        ma[0] -= 9                                                                   # 321 of 513 matched
        mb, ma2 = list(ma), list(ma)
        for i in range(1, 10):
            mb[i] -= 1
            ma2[i] += 1
        tb = self.cmp.paired_test([(ma[i], gold[i], mb[i], gold[i]) for i in range(22)], "tie_b")
        t2 = self.cmp.paired_test([(ma[i], gold[i], ma2[i], gold[i]) for i in range(22)], "tie_a2")
        self.assertGreater(abs(tb["diff"]), abs(t2["diff"]))                         # the float trap
        self.assertLess(tb["p"], 0.05)
        views = {"photo": {"delta": tb["counts_b"][0] - tb["counts_a"][0], "p": tb["p"],
                           "noise_delta": t2["counts_b"][0] - t2["counts_a"][0], "noise_p": t2["p"]},
                 "drawing": {"delta": 0, "p": 1.0, "noise_delta": 0, "noise_p": 1.0}}
        self.assertEqual((views["photo"]["delta"], views["photo"]["noise_delta"]), (-9, 9))
        self.assertEqual(self.cmp.decide(views)["verdict"], "ADOPT")

    def test_paired_test_exact_sign_flip_and_ratio_estimate(self):
        rows = [(5, 10, 8, 10), (3, 10, 4, 10), (4, 10, 6, 10), (7, 10, 7, 10)]   # differences +3, +1, +2, 0
        r = self.cmp.paired_test(rows, "small")
        self.assertTrue(r["exact"])
        self.assertEqual(r["documents_differing"], 3)
        self.assertAlmostEqual(r["p"], 2 / 8)       # sums of +-3 +-1 +-2: |sum| >= 6 only for all + and all -
        self.assertAlmostEqual(r["diff"], 6 / 40)   # sum of the differences / sum of gold
        self.assertAlmostEqual(r["a"], 19 / 40)
        self.assertAlmostEqual(r["b"], 25 / 40)
        self.assertEqual(self.cmp.signflip_p([3, 1, 2, 0]), r["p"])
        one = self.cmp.paired_test([(5, 10, 6, 10), (5, 10, 5, 10)], "one")
        self.assertEqual((one["p"], one["documents_differing"]), (1.0, 1))

    def test_signflip_p_is_the_exact_p_for_shared_gold(self):
        import random
        rnd = random.Random(7)
        for k in range(60):
            n = rnd.randint(1, 10)
            gold = [rnd.randint(0, 30) for _ in range(n)]
            ma = [rnd.randint(0, g) for g in gold]
            mb = [min(g, max(0, m + rnd.randint(-3, 3))) for g, m in zip(gold, ma)]
            t = self.cmp.paired_test([(ma[i], gold[i], mb[i], gold[i]) for i in range(n)], f"r{k}")
            if t["p"] is None:
                continue
            d = [b - a for a, b in zip(ma, mb) if b != a]
            brute = (sum(abs(sum(s * x for s, x in zip(signs, d))) >= abs(sum(d))
                         for signs in itertools.product((-1, 1), repeat=len(d))) / 2 ** len(d)) if d else 1.0
            self.assertEqual(self.cmp.signflip_p([b - a for a, b in zip(ma, mb)]), t["p"])
            self.assertEqual(t["p"], brute)
        self.assertEqual(self.cmp.signflip_p([]), 1.0)

    def test_paired_test_ratio_statistic_against_brute_force(self):
        rows = [(5, 9, 6, 8), (2, 4, 2, 6), (7, 10, 9, 10), (1, 3, 0, 2), (4, 4, 4, 4)]   # precision-like
        r = self.cmp.paired_test(rows, "precision")

        def diff(rs):
            return sum(x[2] for x in rs) / sum(x[3] for x in rs) - sum(x[0] for x in rs) / sum(x[1] for x in rs)

        obs = diff(rows)
        hits = 0
        for swap in itertools.product((0, 1), repeat=len(rows)):
            rs = [(c, e, a, b) if s else (a, b, c, e) for s, (a, b, c, e) in zip(swap, rows)]
            hits += abs(diff(rs)) >= abs(obs) - 1e-12
        self.assertAlmostEqual(r["diff"], obs)
        self.assertAlmostEqual(r["p"], hits / 2 ** len(rows))

    def test_paired_test_interval_and_random_patterns(self):
        same = self.cmp.paired_test([(5, 10, 5, 10)] * 6, "same")
        self.assertEqual((same["diff"], same["p"], same["ci95"], same["documents_differing"]),
                         (0.0, 1.0, [0.0, 0.0], 0))
        up = [(10, 20, 14, 20)] * 5 + [(10, 20, 12, 20)] * 5
        r = self.cmp.paired_test(up, "up")
        self.assertAlmostEqual(r["p"], 2 / 2 ** 10)
        self.assertTrue(0 < r["ci95"][0] <= r["diff"] <= r["ci95"][1])
        self.assertEqual(self.cmp.paired_test(up, "up"), r)                     # each test has its own generator
        many = self.cmp.paired_test([(3, 10, 4, 10)] * 30, "many")              # more than EXACT_MAX documents
        self.assertFalse(many["exact"])
        self.assertAlmostEqual(many["p"], 1 / (self.cmp.FLIPS + 1))
        self.assertIsNone(self.cmp.paired_test([(0, 0, 0, 0)], "empty")["diff"])

    def test_positive_control(self):
        quiet = [(20, 30, 20)] * 10                                               # no run-to-run noise at all
        pc = self.cmp.positive_control(quiet, "quiet", harms=(1, 20), sims=200)
        self.assertEqual((pc["noise_delta"], pc["gold"], pc["sims"]), (0, 300, 200))
        self.assertEqual(pc["rates"]["20"], 1.0)                                  # 20 points on every document
        self.assertEqual(pc["min_detected_80"], 20)
        self.assertAlmostEqual(pc["mean_loss_points"]["20"], 20, delta=2)
        self.assertEqual(self.cmp.positive_control(quiet, "quiet", harms=(1, 20), sims=200), pc)   # seeded
        loud = [(20, 30, 20 + (6 if i % 2 else -6)) for i in range(10)]             # noise delta 0, large per document
        pl = self.cmp.positive_control(loud, "loud", harms=(1, 20), sims=200)
        self.assertLess(pl["rates"]["1"], pc["rates"]["20"])
        big_noise = [(20, 30, 26)] * 10                                           # a2 - a = +60 signs: a harm must
        pb = self.cmp.positive_control(big_noise, "big", harms=(10,), sims=200)   # beat it (condition 3)
        pq = self.cmp.positive_control(quiet, "quiet10", harms=(10,), sims=200)
        self.assertGreater(pq["rates"]["10"], 0.95)
        self.assertLess(pb["rates"]["10"], 0.2)
        self.assertIsNone(pb["min_detected_80"])

    def test_document_scores_reproduce_the_stored_summary_and_count_predicted_numerals(self):
        sc = _import("scoring")
        readings = {"detected+lm+wb/HT1-Inscription": [["QE-RA2-U", "10"], ["KU-RO", "—", "97"]],
                    "detected+lm+wb/HT1-Facsimile": [["QE-RA2", "1"]], "detected/HT1-Inscription": [["KU"]]}
        s = self.cmp.doc_scores(readings, "detected+lm+wb")
        self.assertEqual(s["photo"]["HT1"]["pred_nums"], 2)                    # '—' is not a numeral
        self.assertEqual(sorted(s["drawing"]), ["HT1"])
        summary = {v: {"reader": sc.pooled([{k: x for k, x in s[v]["HT1"].items() if k != "pred_nums"}])}
                   for v in ("photo", "drawing")}
        self.assertTrue(self.cmp.reproduces({"summary": {"detected+lm+wb": summary}}, s))
        row = self.cmp.metric_rows(s["photo"], s["photo"], "numeral_precision")[0]
        self.assertEqual(row[1], 2)
        self.assertEqual(self.cmp.numeral_counts(s["photo"])["pred_nums"], 2)


class DefaultPr14RulingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.er = _import("eval_rulings_pr14")
        cls.layout = _import("layout")

    def test_reading_at_ruling_lines(self):
        line = [((0, 0, 9, 9), "10"), ((10, 0, 19, 9), "KU"), ((20, 0, 29, 9), "RO"), ((30, 0, 39, 9), "90"),
                ((40, 0, 49, 9), "10"), ((50, 0, 59, 9), "7"), ((60, 0, 69, 9), "—")]
        self.assertEqual(self.layout.to_tokens([line]), [["10", "KU-RO", "107", "—"]])
        alone = self.er.reading_at([line], 0, 0)
        self.assertEqual((alone["class"], alone["numeral"], alone["token"]), ("numeral", "alone", "10"))
        merged = self.er.reading_at([line], 0, 4)
        self.assertEqual((merged["numeral"], merged["token"], merged["token_without"], merged["merged_with"]),
                         ("merged", "107", "97", ["90", "7"]))
        self.assertEqual(self.er.reading_at([line], 0, 6)["class"], "ruling")
        self.assertEqual(self.er.locate([line[:3], line[3:]], (40, 0, 49, 9)), (1, 1))

    def test_thin_box_match(self):
        """Geometry of the current default's detections on PR #14's ruling lines (eval_rulings_pr14's docstring)."""
        m = self.er.thin_match
        self.assertTrue(m((0.0, 427.3, 401.0, 450.9), (4, 442, 394, 454)))        # HT 117a drawing: IoU 0.33
        self.assertTrue(m((182.2, 276.0, 354.4, 312.6), (8, 279, 339, 311)))      # HT 86a photograph: half the line
        self.assertFalse(m((137.1, 443.3, 187.7, 520.0), (4, 442, 394, 454)))     # a sign box crossing the centre
        self.assertFalse(m((10, 440, 40, 452), (4, 442, 394, 454)))               # a short stroke: 8 % of the line
        self.assertFalse(m((0, 400, 400, 430), (4, 442, 394, 454)))               # above the line
        self.assertEqual(self.er.matching((4, 442, 394, 454), [(137, 443, 188, 520), (0, 440, 150, 452),
                                                               (200, 441, 390, 453)]), [1, 2])
        self.assertLess(self.er.best_match((4, 442, 394, 454), [(0.0, 427.3, 401.0, 450.9)])[1], self.er.IOU_MATCH)
        g = self.er.geometry((0.0, 427.3, 401.0, 450.9), (4, 442, 394, 454))
        self.assertEqual((g["coverage"], g["centre_inside"]), (1.0, True))
        self.assertGreater(g["aspect"], 16)

    def test_line_outcomes_with_pieces(self):
        b = [(0, 0, 9, 9), (10, 0, 19, 9), (20, 0, 29, 9), (30, 0, 39, 9)]
        top1 = [[(b[0], "KU"), (b[1], "10"), (b[2], "10"), (b[3], "5")]]
        pieces = [[(b[0], "KU"), (b[1], "10"), (b[2], "10"), (b[3], "RO")]]
        r = self.er.describe_line(pieces, top1, [b[1], b[2]])                     # two pieces, summed to 20
        self.assertEqual(r["outcome"], "numeral_alone")
        self.assertEqual([p["token"] for p in r["pieces"]], ["20", "20"])
        self.assertEqual(r["pieces"][0]["top1"], "10")
        merged = [[(b[0], "KU"), (b[1], "10"), (b[2], "RO"), (b[3], "5")]]
        self.assertEqual(self.er.describe_line([[(b[0], "5"), (b[1], "10"), (b[2], "RO"), (b[3], "KU")]], top1,
                                               [b[1]])["outcome"], "numeral_merged")
        self.assertEqual(self.er.describe_line(merged, top1, [b[2]])["outcome"], "other")
        self.assertEqual(self.er.describe_line([[(b[0], "KU"), (b[1], "—")]], [[(b[0], "KU"), (b[1], "10")]],
                                               [b[1]])["outcome"], "ruling")
        self.assertEqual(self.er.describe_line(merged, top1, [])["outcome"], "unmatched")

    def test_ruling_lines_and_summaries(self):
        box = lambda lab: [0, 0, 100, 5, lab]  # noqa: E731
        images = {"HT9a-Inscription": {"doc": "HT9a", "kind": "photo", "split": "test", "boxes": [box("KU"), box("—")]},
                  "HT9b-Inscription": {"doc": "HT9b", "kind": "photo", "split": "test", "boxes": [box("—")]},
                  "X1-Facsimile": {"doc": "X1", "kind": "drawing", "split": "train", "boxes": [box("—")]}}
        rul = self.er.ruling_lines(images)
        self.assertEqual([(r["image"], r["pos"], r["evaluated"]) for r in rul],
                         [("HT9a-Inscription", 1, True), ("HT9b-Inscription", 0, False)])
        self.assertEqual(self.er.other_faces(images), ["HT9b-Inscription"])
        rul[0].update(detected={"iou_best": 0.33, "pieces": [{}, {}], "outcome": "numeral_alone"},
                      common_boxes={"pieces": [{}], "outcome": "ruling"})
        rul[1].update(detected={"iou_best": 0.6, "pieces": [], "outcome": "unmatched"},
                      common_boxes={"pieces": [{}], "outcome": "numeral_merged"})
        s = self.er.summarise(rul)
        self.assertEqual(s["evaluated"]["photo"]["detected"], {"n": 1, "numeral_alone": 1, "fragmented": 1, "iou50": 0})
        self.assertEqual(s["all"]["both"]["common_boxes"], {"n": 2, "ruling": 1, "numeral_merged": 1})
        self.assertEqual(s["other_faces"]["photo"]["detected"], {"n": 1, "unmatched": 1, "fragmented": 0, "iou50": 1})

    def test_relabelled_readings_and_dash_elsewhere(self):
        b = [(i * 10, 0, i * 10 + 9, 9) for i in range(7)]
        decoded = [[(b[0], "KU"), (b[1], "RO"), (b[2], "90"), (b[3], "10"), (b[4], "7"), (b[5], "—"), (b[6], "3")]]
        self.assertEqual(self.layout.to_tokens(decoded), [["KU-RO", "107", "—", "3"]])
        dashed = self.er.relabel(decoded, [b[3], b[0]])                         # only numerals are relabelled
        self.assertEqual(self.layout.to_tokens(dashed), [["KU-RO", "90", "—", "7", "—", "3"]])
        recs = self.er.dash_elsewhere(decoded, decoded, [], lambda box: "10" if box == b[5] else None)
        self.assertEqual(len(recs), 1)
        self.assertEqual((recs[0]["prev"], recs[0]["next"], recs[0]["between_numerals"], recs[0]["true_numeral"]),
                         ("7", "3", True, True))
        self.assertEqual(self.er.dash_elsewhere(decoded, decoded, [b[5]], lambda box: None), [])
        s = self.er.summarise_dash([{**recs[0], "evaluated": True, "kind": "photo", "source": "detected"}])
        self.assertEqual(s["evaluated"]["photo"]["detected"],
                         {"n": 1, "between_numerals": 1, "next_to_numeral": 1, "true_numeral": 1})


class DefaultPr14PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bd = _import("build_default_pr14")
        cls.ds = _import("build_dataset")

    def setUp(self):
        self.addCleanup(_no_seed_offset().stop)

    def make_main(self, tmp: Path) -> Path:
        """A main work directory with a pr14 build: one held-out photograph with a ruling line ('10' in arm a, '—'
        in arm b) and one training drawing whose picture arm b replaces."""
        from PIL import Image
        main, pics = tmp / "main", tmp / "pictures"
        for d in (pics, main / "data" / "sigla_img", main / "pr14" / "data", main / "pr14" / "images_b"):
            d.mkdir(parents=True)
        for name, shade in (("HT1-Inscription", 200), ("X1-Facsimile", 180)):
            Image.new("L", (60, 40), shade).save(pics / f"{name}.png")
        Image.new("L", (60, 40), 90).save(main / "pr14" / "images_b" / "X1-Facsimile.png")
        Image.new("L", (60, 40), 250).save(main / "data" / "sigla_img" / "S1.png")
        c = lambda x, y, w, h: {"x": x, "y": y, "width": w, "height": h}  # noqa: E731
        raw_a = {"HT1-Inscription": [{"word": "0", "ideogram": "KU", "coords": c(2, 2, 10, 10)},
                                     {"word": "1", "ideogram": "10", "coords": c(0, 20, 60, 4)},
                                     {"word": "2", "ideogram": "*900"}],
                 "X1-Facsimile": [{"word": "0", "ideogram": "RO", "coords": c(5, 5, 12, 12)}]}
        raw_b = json.loads(json.dumps(raw_a))
        raw_b["HT1-Inscription"][1]["ideogram"] = "—"
        raw_b["X1-Facsimile"][0]["coords"] = c(8, 6, 12, 12)
        index_a = self.ds.build_index(raw_a, find_image=lambda n: pics / f"{n}.png")
        index_b = self.ds.build_index(raw_b, splits=self.ds.default_splits(raw_a), find_image=lambda n: (
            main / "pr14" / "images_b" / f"{n}.png" if n == "X1-Facsimile" else pics / f"{n}.png"))
        sigla = {"images": {"S1-SigLA": {"path": (main / "data" / "sigla_img" / "S1.png").as_posix(), "kind": "drawing",
                                         "doc": "S1", "split": "train", "width": 60, "height": 40,
                                         "boxes": [[1, 1, 20, 20, "KU"]]}}}
        lb = {"images": {"LB-1": {"path": (pics / "X1-Facsimile.png").as_posix(), "kind": "drawing", "doc": "KN1",
                                  "split": "train", "width": 60, "height": 40, "boxes": [[1, 1, 20, 20, "LB:X"]]}}}
        files = {main / "pr14" / "data" / "index_a.json": index_a, main / "pr14" / "data" / "index_b.json": index_b,
                 main / "pr14" / "items_image_map_a.json": raw_a, main / "pr14" / "items_image_map_b.json": raw_b,
                 main / "data" / "index_sigla.json": sigla, main / "data" / "index_lb.json": lb}
        for path, obj in files.items():
            path.write_bytes(json.dumps(obj, ensure_ascii=False).encode("utf-8"))
        sha = lambda p: self.bd.sha256(p.read_bytes())  # noqa: E731
        (main / "pr14" / "manifest.json").write_text(json.dumps({
            "index_sha256": {d: sha(main / "pr14" / "data" / f"index_{d}.json") for d in ("a", "b")},
            "pinned": {"sigla_index_sha256": sha(main / "data" / "index_sigla.json"),
                       "lb_index_sha256": sha(main / "data" / "index_lb.json")}}), encoding="utf-8")
        return main

    def test_prepare_copies_the_pinned_inputs_and_leaves_main_untouched(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            main = self.make_main(tmp)
            pinned = self.bd.current_pins(main)
            self.assertEqual(pinned["baseline_corpus_sha256"], self.bd.PINNED["baseline_corpus_sha256"])
            before = _snapshot(main)
            man = self.bd.prepare("b", tmp / "arms" / "b", main, pinned)
            self.assertEqual((man["arm"], man["data_arm"], man["seed_offset"]), ("b", "b", 0))
            self.assertEqual(sorted(man["pictures"]["replaced_pictures_used"]), ["X1-Facsimile.png"])
            for rel, src in (("data/index.json", main / "pr14" / "data" / "index_b.json"),
                             ("items_image_map.json", main / "pr14" / "items_image_map_b.json"),
                             ("data/index_sigla.json", main / "data" / "index_sigla.json"),
                             ("data/index_lb.json", main / "data" / "index_lb.json")):
                self.assertEqual((tmp / "arms" / "b" / rel).read_bytes(), src.read_bytes(), rel)
            self.assertTrue(all((tmp / "arms" / "b" / d).is_dir() for d in ("models", "results", "cache")))
            man2 = self.bd.prepare("a2", tmp / "arms" / "a2", main, pinned)
            self.assertEqual((man2["data_arm"], man2["seed_offset"]), ("a", 100))
            self.assertEqual((tmp / "arms" / "a2" / "data" / "index.json").read_bytes(),
                             (main / "pr14" / "data" / "index_a.json").read_bytes())
            arm = _snapshot(tmp / "arms" / "b")
            self.bd.prepare("b", tmp / "arms" / "b", main, pinned, check_only=True)   # verifies, writes nothing
            self.bd.prepare("b", tmp / "arms" / "b", main, pinned)                    # an equal arm is left as it is
            self.assertEqual(_snapshot(tmp / "arms" / "b"), arm)
            self.assertEqual(_snapshot(main), before)

    def test_check_refuses_the_wrong_seed_offset(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            main = self.make_main(tmp)
            pinned = self.bd.current_pins(main)
            self.bd.prepare("a2", tmp / "arms" / "a2", main, pinned)                  # preparing needs no offset
            with self.assertRaises(SystemExit):                                       # training without it does
                self.bd.prepare("a2", tmp / "arms" / "a2", main, pinned, check_only=True)
            os.environ["LINA_SEED_OFFSET"] = "100"
            self.bd.prepare("a2", tmp / "arms" / "a2", main, pinned, check_only=True)
            self.bd.prepare("b", tmp / "arms" / "b", main, pinned)
            with self.assertRaises(SystemExit):
                self.bd.prepare("b", tmp / "arms" / "b", main, pinned, check_only=True)

    def test_pins_are_checked(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            main = self.make_main(tmp)
            pinned = self.bd.current_pins(main)
            wrong = json.loads(json.dumps(pinned))
            wrong["map_sha256"]["a"] = "0" * 64
            with self.assertRaises(SystemExit):
                self.bd.prepare("a", tmp / "arms" / "a", main, wrong)
            self.assertFalse((tmp / "arms" / "a").exists())
            man = self.bd.prepare("a", tmp / "arms" / "a", main, wrong, unpinned=True)
            self.assertEqual(len(man["problems"]), 1)
            corpus = json.loads(json.dumps(pinned))
            corpus["baseline_corpus_sha256"] = "0" * 64                              # the corpus is pinned too
            with self.assertRaises(SystemExit):
                self.bd.prepare("b", tmp / "arms" / "b2", main, corpus)
            p = main / "data" / "index_lb.json"
            p.write_bytes(p.read_bytes() + b" ")                                    # an input changes after pinning
            with self.assertRaises(SystemExit):
                self.bd.prepare("b", tmp / "arms" / "b", main, pinned)
            with self.assertRaises(SystemExit):                                     # and the prepared arm no longer
                self.bd.prepare("a", tmp / "arms" / "a", main, pinned, check_only=True)   # passes its check

    def test_missing_picture_existing_other_arm_and_dest_inside_main_are_refused(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            main = self.make_main(tmp)
            pinned = self.bd.current_pins(main)
            with self.assertRaises(SystemExit):
                self.bd.prepare("a", main / "arm_a", main, pinned)                    # DEST inside the main directory
            self.bd.prepare("a", tmp / "arms" / "x", main, pinned)
            with self.assertRaises(SystemExit):
                self.bd.prepare("b", tmp / "arms" / "x", main, pinned)                # prepared for another arm
            (tmp / "pictures" / "HT1-Inscription.png").unlink()
            with self.assertRaises(SystemExit):
                self.bd.prepare("a", tmp / "arms" / "y", main, pinned, unpinned=True)

    def test_code_state(self):
        state = self.bd.code_state()
        self.assertEqual(set(state), {"head", "tree", "uncommitted", "blobs"})
        self.assertEqual(set(state["blobs"]), set(self.bd.DECISIVE))
        self.assertTrue(all((TOOL / f).exists() for f in self.bd.DECISIVE))


class DefaultPr14VerdictPathTests(unittest.TestCase):
    """compare_default_pr14.main on three synthetic arms: stored readings -> scores -> tests -> verdict."""
    DOCS = ("HT1", "HT7a", "HT9a", "HT13", "HT28a", "HT85a", "HT88", "HT94a")

    @classmethod
    def setUpClass(cls):
        cls.cmp = _import("compare_default_pr14")
        cls.bd = cls.cmp.bd
        cls.sc = _import("scoring")

    def setUp(self):
        self.addCleanup(_no_seed_offset().stop)
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        index = {"images": {f"{d}-{s}": {"path": "unused.png", "doc": d, "kind": k, "split": "test", "width": 100,
                                         "height": 100, "boxes": [[0, 0, 10, 10, "KU"]]}
                            for d in self.DOCS for s, k in (("Inscription", "photo"), ("Facsimile", "drawing"))},
                 "classes": ["KU", "RO"]}
        index["images"]["X1-Facsimile"] = {"path": "unused.png", "doc": "X1", "kind": "drawing", "split": "train",
                                           "width": 100, "height": 100,
                                           "boxes": [[0, 0, 10, 10, "KU"], [0, 0, 2, 2, "RO"]]}
        self.blobs = {"index.json": json.dumps(index).encode("utf-8"),
                      "index_sigla.json": json.dumps({"images": {}}).encode("utf-8"),
                      "index_lb.json": json.dumps({"images": {}, "lb": True}).encode("utf-8")}
        sha = self.bd.sha256
        pins = {"index_sha256": {"a": sha(self.blobs["index.json"]), "b": sha(self.blobs["index.json"])},
                "sigla_index_sha256": sha(self.blobs["index_sigla.json"]),
                "lb_index_sha256": sha(self.blobs["index_lb.json"])}
        self.enterContext(mock.patch.dict(self.bd.PINNED, pins))
        self.runs = 0

    def readings(self, lost: int = 0) -> dict:
        """Every gold sign and numeral of each document read, minus the first `lost` signs."""
        out = {}
        for d in self.DOCS:
            signs, nums, _ = self.sc.gold_tokens(d)
            for s in ("Inscription", "Facsimile"):
                out[f"detected+lm+wb/{d}-{s}"] = [signs[lost:] + [str(n) for n in nums]]
        return out

    def write(self, path: Path, obj) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")

    def reader_eval(self, readings: dict) -> dict:
        scores = self.cmp.doc_scores(readings, self.cmp.PRIMARY_MODE)
        summary = {v: {"reader": self.sc.pooled([{k: x for k, x in r.items() if k != "pred_nums"}
                                                 for r in scores[v].values()])} for v in self.cmp.VIEWS}
        return {"classifiers": ["v1", "v3"], "detector": "det_frcnn.pt", "lm_weight": 0.4, "lm_weight_curve": {},
                "held_out_docs": list(self.DOCS), "summary": {self.cmp.PRIMARY_MODE: summary}, "readings": readings}

    def make_arm(self, work: Path, arm: str, readings: dict, seed_offset=None, detector_epochs: int = 12) -> None:
        offset = self.bd.SEED_OFFSETS[arm] if seed_offset is None else seed_offset
        self.write(work / "manifest.json", {"arm": arm, "seed_offset": self.bd.SEED_OFFSETS[arm]})
        (work / "data").mkdir(parents=True, exist_ok=True)
        for name, blob in self.blobs.items():
            (work / "data" / name).write_bytes(blob)
        crops = self.cmp.train_crops(work)
        self.assertEqual(crops, {"lineara": 1, "sigla": 0, "lb": 0})               # the 2 px box is not a crop
        extra = {"seed_offset": offset} if offset else {}
        res = work / "results"
        self.write(res / "detector_results.json", {"epochs": detector_epochs, "with_lb": False, **extra})
        self.write(res / "classifier_results.json", {"epochs": 30, "classes": 2, **extra})
        for f, (s1, s2) in (("classifier_v2_results.json", (18, 12)), ("classifier_v3_results.json", (15, 10))):
            self.write(res / f, {"history": [{"stage": "stage1"}] * s1 + [{"stage": "stage2"}] * s2,
                                 "train_crops": crops, **extra})
        self.write(res / "boundary_results.json", {"epochs": 25, **extra})
        self.write(res / "boundary_combo.json", {"choice": {"mode": "rule_or_model", "threshold": 0.75}})
        self.write(res / "classifier_choice.json", {"versions": ["v1", "v3"], "tta_margins": [0.12],
                                                    "candidates": {}})
        self.write(res / "reader_eval_v1+v3.json", self.reader_eval(readings))

    def compare(self, base: Path) -> dict:
        argv = ["compare_default_pr14.py", "--root", str(base / "arms"), "--main", str(base / "main")]
        with mock.patch.object(sys, "argv", argv), mock.patch("builtins.print"):
            self.cmp.main()
        return json.loads((base / "arms" / "results" / "compare_default_pr14.json").read_text(encoding="utf-8"))

    def run_main(self, arms: dict) -> tuple:
        """A fresh root with the given arms, a main work directory (pr14 indexes, the current default's readings) and
        the verdict; returns (output, root)."""
        self.runs += 1
        base = self.tmp / f"run{self.runs}"
        for d in ("a", "b"):
            (base / "main" / "pr14" / "data").mkdir(parents=True, exist_ok=True)
            (base / "main" / "pr14" / "data" / f"index_{d}.json").write_bytes(self.blobs["index.json"])
        self.write(base / "main" / "results" / "reader_eval_v1+v3.json", self.reader_eval(self.readings()))
        for arm, kw in arms.items():
            self.make_arm(base / "arms" / arm, arm, **kw)
        return self.compare(base), base

    def test_a_planted_harm_gives_keep(self):
        out, _ = self.run_main({"a": {"readings": self.readings()}, "b": {"readings": self.readings(lost=2)},
                                "a2": {"readings": self.readings()}})
        self.assertEqual((out["verdict"], out["checks_failed"]), ("KEEP", []))
        self.assertEqual(out["primary"]["photo"]["delta"], -16)                  # 2 signs on each of 8 documents
        self.assertEqual(out["primary"]["photo"]["noise_delta"], 0)
        self.assertAlmostEqual(out["primary"]["photo"]["p"], 2 / 2 ** 8)
        self.assertTrue(out["checks"]["exact_p_is_signflip_p"] and out["checks"]["baseline_corpus_pinned"])
        self.assertIsNone(out["checks"]["code_registered"])                       # no driver record here
        self.assertEqual(set(out["positive_control"]), {"photo", "drawing"})
        self.assertLessEqual({"a_vs_current_default", "b_vs_current_default", "a2_vs_current_default"},
                             set(out["tables"]["headline"]))
        self.assertEqual(out["corpora"]["baseline"]["sha256"], self.bd.PINNED["baseline_corpus_sha256"])
        self.assertEqual(out["arms"]["b"]["tta_margins"], [0.12])

    def test_no_difference_gives_adopt_and_a_missing_noise_control_pending(self):
        out, _ = self.run_main({"a": {"readings": self.readings()}, "b": {"readings": self.readings()},
                                "a2": {"readings": self.readings(lost=1)}})
        self.assertEqual(out["verdict"], "ADOPT")
        self.assertEqual(out["primary"]["drawing"]["noise_delta"], -8)
        pending, _ = self.run_main({"a": {"readings": self.readings()}, "b": {"readings": self.readings(lost=2)}})
        self.assertEqual((pending["verdict"], pending["positive_control"]), ("PENDING_NOISE_CONTROL", None))

    def test_unreproduced_scores_fail_the_checks(self):
        out, base = self.run_main({"a": {"readings": self.readings()}, "b": {"readings": self.readings(lost=2)},
                                   "a2": {"readings": self.readings()}})
        self.assertEqual(out["verdict"], "KEEP")
        ev_path = base / "arms" / "b" / "results" / "reader_eval_v1+v3.json"
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        ev["readings"] = self.readings(lost=3)                                    # readings no longer match summary
        ev_path.write_text(json.dumps(ev), encoding="utf-8")
        out = self.compare(base)
        self.assertEqual((out["verdict"], out["rule_output"]["verdict"]), ("CHECKS_FAILED", "KEEP"))
        self.assertEqual(out["checks_failed"], ["b_scores_reproduce_reader_eval"])

    def test_arms_off_the_registered_recipe_are_refused(self):
        with self.assertRaises(SystemExit):                                       # a2 without its seed offset
            self.run_main({"a": {"readings": self.readings()}, "b": {"readings": self.readings()},
                           "a2": {"readings": self.readings(), "seed_offset": 0}})
        with self.assertRaises(SystemExit):                                       # the detector's default epochs
            self.run_main({"a": {"readings": self.readings(), "detector_epochs": 24},
                           "b": {"readings": self.readings()}})


class SeedOffsetTests(unittest.TestCase):
    def test_seed_offset_defaults_to_the_old_seeds(self):
        config = _import("config")
        with mock.patch.dict(os.environ):
            os.environ.pop("LINA_SEED_OFFSET", None)
            self.assertEqual(config.seed_offset(), 0)
            os.environ["LINA_SEED_OFFSET"] = "100"
            self.assertEqual(config.seed_offset(), 100)
        for name in TRAINERS:
            src = (TOOL / f"{name}.py").read_text(encoding="utf-8")
            self.assertIn("\nSEED = 709\n", src, name)
            self.assertIn("offset = seed_offset()\n    seed = SEED + offset\n", src, name)
            calls = re.findall(r"(?:random\.seed|np\.random\.seed|torch\.manual_seed)\((\w+)\)", src)
            self.assertTrue(calls and set(calls) == {"seed"}, name)
            self.assertRegex(src, r'if offset:\n\s+\w+\["seed_offset"\] = offset\n', name)   # recorded only when set


if __name__ == "__main__":
    unittest.main()
