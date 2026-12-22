"""R732: R731's open leads and the two censuses, adopted into the current corpus. The layer before the adoption and its
change log rebuild byte for byte; the text moves in exactly step G4's records and the records whose step H rows change
(R732-04's edge marks); the change log moves only by G4 and H rows, every lost H row a row of a G4 record and every
gained one a G4 record's or an edge mark; the annotations move only where R732 changes them, and no record loses its
'r710' key; the word census and R717's TY 2 check hold; every reader of the current corpus is accounted for; the
snapshot of the values before this round reproduces from git; the post-hoc test layer differs from the new layer in
exactly the edge marks. The adoption's report (reports/r732/current_corpus_adoption.json) must exist and its results
file must be the real transcript, not a placeholder; the recorded KU-RO / KI-RO outcomes, the R711-R714 values, R727's
re-run, the rescoring and the sources of the moves agree with the committed reports, and none of the scripts run on the
current corpus names translatedWords. The recorded values are asserted: the verdicts of R711, R712 and R713 hold; R712's
13 moved claims (C22 HOLDS -> FAILS by H2 and H4 and C16 HOLDS -> HOLDS_MOVED, both at G4; C15 HOLDS_MOVED -> HOLDS at
R732-04's edge marks; R564's run fails at G4); R714 downgrades R525; R699's label moves at G4; R727's verdicts hold
while its benchmark loses four pairs; no held-out gold moves; and the decomposition of the verdict-level moves names its
records and change groups, the calls that R525's and R699's Monte Carlo error decides, R525's tests on a fresh stream,
and the mechanism behind C22 and C16 (R525's damage test and R525's and R458's commodity lexicons meeting R732's
notation). The sandbox, R699 and R727 re-runs are not repeated here.
Since R734 added step G5, R732's own layer is R710's build without R734 (it rebuilds byte for byte), and its R711-R714
values and manifest are those R734 found before regenerating them (reports/r734/before_r734.json)."""
import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# R742's scripts (its errata module, its claims script and its adoption), which read the layer and are classified
# by R742's adoption round: taken out of the scan here
R742_SCRIPTS = {"analysis/r742_metadata_errata.py", "analysis/r742_claims_examined.py",
                "analysis/r742_current_corpus_adoption.py"}
# R743's scripts (its errata module and its adoption), classified by R743's adoption round: taken out too
R743_SCRIPTS = {"analysis/r743_petras_first_edition_errata.py", "analysis/r743_current_corpus_adoption.py"}
# R744's two scripts (its dating table and its test of the commodity mix by date) read the layer as R743 left it;
# R746's adoption round classifies them: taken out of the scan here
R744_SCRIPTS = {"analysis/r744_dating_table.py", "analysis/r744_commodity_mix_by_date.py"}
# R745's script (the synopsis on computed quantities) reads the layer as R743 left it, through R712's sandbox and,
# for R525 under parser L, directly; R746's adoption round classifies it: taken out of the scan here
R745_SCRIPTS = {"analysis/r745_synopsis_on_computed_quantities.py"}
# R746's scripts (its errata module and its adoption), classified by R746's adoption round: taken out too
R746_SCRIPTS = {"analysis/r746_dates_sites_phaistos_errata.py", "analysis/r746_current_corpus_adoption.py"}
REPORT = ROOT / "reports" / "r732"
# R733 (a registered round) names the current corpus's path only to read R731's and R732's layers from git blobs
# at pinned revisions: it reads no current corpus and has no adoption round of its own to classify it.
NOT_CONSUMERS = {"analysis/r733_r525_notation_retest.py"}
ADOPTION = REPORT / "current_corpus_adoption.json"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R732CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r732_adoption_test", "analysis/r732_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r732_adoption_test", "analysis/r710_current_corpus.py")
        cls.prev = json.loads((REPORT / "before_r732.json").read_text(encoding="utf-8"))
        cls.prev734 = json.loads((ROOT / "reports" / "r734" / "before_r734.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8"))     # the adoption has run: its report is committed
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r732=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r734=False)          # R732's layer (R734 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r710.r732)

    def need_report(self):
        self.assertIsNotNone(self.data)

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        self.need_report()
        text = (ROOT / "analysis" / "r732_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R732 -- R731'S OPEN LEADS AND THE TWO CENSUSES, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES",
                      text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)

    def test_pre_r732_layer_and_change_log_rebuild_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R732_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R732_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R732_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R732_LOG_SHA)

    def test_text_annotations_and_change_log_move_as_expected(self):
        inv, r732 = self.inv, self.r710.r732
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(len(inv["changed_records"]), 92)
        self.assertEqual(sorted(set(inv["changed_records"]) - set(r732.TEXT)),
                         ["HT79+83", "IOZa13", "KH90", "PKZa9", "ZA4a"])        # R732-04's edge marks alone
        self.assertTrue(inv["annotations_move_as_expected"])
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        self.assertEqual((log["gained_by_class"], log["lost_by_class"]), ({"G4": 200, "H": 31}, {"H": 23}))
        self.assertEqual(self.prev["layer"]["corrections"]["H"] - 23 + 31, 615)
        self.assertEqual(inv["r710_key_dropped"], [])
        self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_adoption_records(self):
        self.need_report()
        manifest = self.prev734["layer"]                       # the manifest as R732 left it, before R734
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G4"], self.data["corrections_H"]),
                         (manifest["corrections"]["G4"], manifest["corrections"]["H"]))
        self.assertEqual((self.data["corrections_G4"], self.data["corrections_H"], self.data["edge_marks"]), (200, 615, 10))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])      # 607
        self.assertEqual(self.data["withheld_h_marks"], [107, 110])
        text = self.mod.layer_text(self.after).encode("utf-8")                     # R732's layer, rebuilt
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.POST_R732_SHA)
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R732_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R732_SHA)
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))

    def test_word_census_and_r717(self):
        wc = self.mod.word_census(self.before, self.after)
        for name in ("standard", "r705"):
            self.assertEqual(wc[name]["types"], [602, 594], name)
            self.assertEqual(wc[name]["types_lost"], ["*309-JU-KI", "*309-RI-WA-JU", "*309B-KI-PU", "*309C-DA-JU",
                                                      "*309C-RU-KA", "*323-*317", "*323-*344",
                                                      "*34-TI-RI-A-DI-DA-KI-TI-PA-KU", "*810-PI-KA", "A-SA-SA-*802-ME",
                                                      "JA-SA", "MA-RI-RE-I", "PA-DA-RU", "SA-RA", "WI-JA-SU-MA-TI-TI"],
                             name)
            self.assertEqual(wc[name]["types_gained"], ["*34-TI-RI", "A-DI-DA-KI-TI-PA-KU", "A-NE", "PA-DA-RU-JU-KI",
                                                        "RI-JU", "TI-DU", "WI-JA-SU-MA-TI-TI-*319"], name)
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        self.assertEqual(self.data["word_census"], wc)
        lex = self.data["r711"]["r705_lexicon_current"][1]          # R711's own R705 run on the new layer agrees
        self.assertEqual([lex["LA_types"], lex["LA_tokens"]], [wc["r705"]["types"][1], wc["r705"]["tokens"][1]])
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))

    def test_kuro_outcomes(self):
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual(sorted(diff), sorted(r for r, same in self.data["kuro_kiro_results_identical_pre_vs_current"]
                                              .items() if not same))
        for rnd, d in diff.items():                           # every differing line is recorded, aligned
            self.assertEqual(d["removed"], sum(len(b["before"]) for b in d["blocks"]), rnd)
            self.assertEqual(d["added"], sum(len(b["after"]) for b in d["blocks"]), rnd)
            self.assertTrue(all(b["op"] in ("replace", "insert", "delete") for b in d["blocks"]), rnd)

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        self.need_report()
        rec = self.data["translated_words_readers"]
        self.assertEqual(rec, self.mod.translated_words_readers())
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R732's values are those R711-R714 committed until R734 regenerated them on its own layer."""
        self.need_report()
        prev = self.prev734
        self.assertEqual(self.data["r711"]["verdict"], [self.prev["r711"]["verdict"], prev["r711"]["verdict"]])
        self.assertEqual(self.data["r712"]["verdict"], [self.prev["r712"]["verdict"], prev["r712"]["verdict"]])
        self.assertEqual(prev["layer"]["sha256"], self.data["layer_sha256"]["current"])
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], prev["r712"]["claims"][cid]["status"], cid)
            self.assertEqual(m["current"][1], prev["r712"]["claims"][cid]["current"], cid)
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], prev["r714"]["important_results_that_hold"])
        self.assertEqual(prev["r714"]["corrections_refreshed_by"], "r732")

    def test_verdicts_hold_and_what_moves(self):
        """R711's and R712's verdicts and R713's re-runs hold; R711 moves R699's label only (and, among its numbers,
        R705's power); R712 moves 13 claims, three in status (C22 by H2 and H4 and C16 by its permutation p, both at step
        G4; C15 by its formula share, whose status moves at R732-04's edge marks: with G4 alone the share prints 94.4,
        still HOLDS_MOVED), and R564's run fails from step G4 on; R714 downgrades R525 as well."""
        d = self.data
        self.assertEqual(d["r711"]["verdict"], ["CURRENT_CORPUS_RUN_FAIL"] * 2)
        self.assertEqual(d["r711"]["labels_moved"], ["r699"])
        self.assertEqual(d["r711"]["numbers_moved"]["r705"]["values"][".power.power"], [0.425, 0.675])
        self.assertEqual(d["r712"]["verdict"], ["SYNOPSIS_REVISED"] * 2)
        self.assertEqual(d["r713"]["moved"], {})
        r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
        self.assertTrue(r713["X1_retract_1_87x"])
        moved = d["r712"]["claims_moved"]
        self.assertEqual(sorted(moved), ["C01", "C07", "C10", "C11", "C13", "C14", "C15", "C16", "C17", "C22", "C23",
                                         "C25", "C28"])
        self.assertEqual({cid: m["status"] for cid, m in moved.items() if m["status"][0] != m["status"][1]},
                         {"C15": ["HOLDS_MOVED", "HOLDS"], "C16": ["HOLDS", "HOLDS_MOVED"], "C22": ["HOLDS", "FAILS"]})
        c22 = moved["C22"]["current"]
        self.assertEqual({k: [c22[0][k], c22[1][k]] for k in c22[0] if c22[0][k] != c22[1][k]},
                         {"H2": ["SUPPORTED", "UNDETERMINED"], "H4": ["UNDETERMINED", "REJECTED"]})
        self.assertEqual([moved["C16"]["current"][i]["time_perm_p"] for i in (0, 1)], [0.1239, 0.0989])
        self.assertEqual([moved["C15"]["current"][i]["formula_pct"] for i in (0, 1)], [94.3, 94.5])
        self.assertEqual(moved["C28"]["current"], [{"label": None}, None])
        s = d["sources_of_moves"]
        self.assertEqual(s["r712_runs"], {"C28": {"source": "r564_target_309family", "states": ["runs", "fails", "fails"],
                                                  "steps": "G4"}})
        for cid, key, steps in (("C22", "H2", "G4"), ("C22", "H4", "G4"), ("C16", "time_perm_p", "G4"),
                                ("C15", "formula_pct", "G4 + edge marks")):
            self.assertEqual(s["r712_claims"][cid][key]["steps"], steps, (cid, key))
        self.assertEqual(s["r712_status"], {"C15": {"states": ["HOLDS_MOVED", "HOLDS_MOVED", "HOLDS"], "steps": "edge marks"},
                                            "C16": {"states": ["HOLDS", "HOLDS_MOVED", "HOLDS_MOVED"], "steps": "G4"},
                                            "C22": {"states": ["HOLDS", "FAILS", "FAILS"], "steps": "G4"}})
        for cid, v in s["r712_status"].items():
            self.assertEqual(v["states"][::2], moved[cid]["status"], cid)
            self.assertEqual(v["steps"], self.mod.steps_of_move(*v["states"]), cid)
        self.assertEqual(s["decomposition"]["status_steps"], {cid: v["steps"] for cid, v in s["r712_status"].items()})
        down = d["r714"]["downgraded"]
        self.assertEqual(down[0], self.prev["r714"]["downgraded"])
        self.assertEqual(down[1], sorted(down[0] + ["R525"]))
        self.assertEqual(d["r714"]["important_results_that_hold"], [136, 136])

    def test_r699_label_moves_at_g4(self):
        """R699's current-corpus label NO_GEOGRAPHIC_GRADIENT -> INDETERMINATE: six entry-initial elements go and the
        seeded p falls below the rule's 0.20 line, at step G4 (the edge marks move nothing)."""
        s = self.data["sources_of_moves"]["r699"]
        self.assertEqual([s[k]["label"] for k in self.mod.PATH],
                         ["NO_GEOGRAPHIC_GRADIENT", "INDETERMINATE", "INDETERMINATE"])
        self.assertEqual([s[k]["elements"] for k in self.mod.PATH], [204, 198, 198])
        self.assertEqual([round(s[k]["p"], 3) for k in self.mod.PATH], [0.218, 0.151, 0.151])
        self.assertEqual(self.mod.steps_of_move(*(s[k] for k in self.mod.PATH)), "G4")

    def test_sources_of_moves(self):
        """Post hoc: one test layer (the new layer with R732-04's edge marks withheld) splits R732's change into step G4
        and the edge marks; it differs from the new layer in exactly the edge marks, and every recorded step of a moved
        value is what its values give."""
        r732 = self.r710.r732
        test = self.mod.edge_marks_off(self.after, self.after_log.rows, r732.EDGE_REF)
        layer = json.loads(test)
        differ = sorted((rid, i) for rid, rec in self.after.items()
                        for i, (a, b) in enumerate(zip(rec.get("transliteratedWords") or [],
                                                       layer[rid].get("transliteratedWords") or [])) if a != b)
        self.assertEqual(differ, sorted(r732.EDGE_ROWS))
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        self.assertEqual(s["edge_marks_withheld"], 10)
        self.assertEqual(hashlib.sha256(test.encode("utf-8")).hexdigest(), s["layers_sha256"]["edge_marks_off"])
        self.assertEqual(sorted(s["r712_claims"]), sorted(self.data["r712"]["claims_moved"]))
        for cid, vals in s["r712_claims"].items():
            for key, v in vals.items():
                self.assertEqual(v["steps"], self.mod.steps_of_move(*v["values"]), (cid, key))
        self.assertEqual(len(s["r699"]), 3)

    def test_decomposition(self):
        """Post hoc, the verdict-level moves record by record: one test layer per G4 record (the new layer with that
        record as before R732) and the add-one layer of each record whose revert restores a value (the layer before R732
        with only that record's R732 form). R525's H4 comes back with HT 128b alone (R732-11 joins the lacuna token that
        R525's damage test keys on, so R525 counts the still-damaged line .3: a C P C tablet), R458's three values with
        HT 38 alone (CAP -> QI, which R458 reads as a syllabic token, so its only late CAP leaves the commodity table;
        read as OVIS, the name in its lexicon, nothing moves), R564's run with TY 2 alone, and each of R727's four lost
        pairs with one record; every one of these is sufficient. R525's H2 has no single record: HT 38 drops a
        perfectly grouped tablet from its literal set and HT 128b adds an interleaved one (TY 3a nudges the mean G); its
        calls near 0.01 are decided by R525's one random stream, so the fresh stream carries the reading (HT 128b and HT
        38 reverted together restore H2; TY 3a is not needed). R699's label comes back with HT 6b alone (MA-RI-RE-I read
        MA-RI-[?]-I, both editions' lost sign; MA-RI begins one mainland-only Linear B name), at a p within 2 SE of its
        0.20 line; its exact value only with TY 2 as well (change group R732-03 carries both); R559's printed share moves
        with no single record and no single edge mark, and its status at the edge marks."""
        dec = self.data["sources_of_moves"]["decomposition"]
        r732 = self.r710.r732
        self.assertEqual((dec["records"], dec["complete"]), (len(r732.TEXT), True))
        self.assertEqual(dec["groups"], self.mod.change_groups(r732))

        def single(res, key):          # the records whose revert alone restores the value, and their add-one verdicts
            r = res["keys"][key]
            return r["records"]["restore"], {x: r["add_one"][x]["sufficient"] for x in r["records"]["restore"]}
        c22, c16, c15, c28 = (dec["r712"][c] for c in ("C22", "C16", "C15", "C28"))
        for key in ("H4", "H4_n", "H4_G"):
            self.assertEqual(single(c22, key), (["HT128b"], {"HT128b": True}), key)
        self.assertEqual(single(c22, "H2_perfect"), (["HT38"], {"HT38": True}))
        self.assertEqual(c22["keys"]["H2_G"]["records"]["move"], ["HT128b", "HT38", "TY3a"])
        h2 = c22["keys"]["H2"]
        self.assertEqual((h2["records"]["restore"], h2["records"]["move"]), ([], []))
        # R525's registered stream: HT 128b's R732 form alone moves H2 (its add-one); its revert alone leaves p 0.0107
        # and HT 38's add-one gives 0.00965, each about 1 SE from the 0.01 line, so these two calls are the stream's
        self.assertEqual({x: v["sufficient"] for x, v in h2["add_one"].items()}, {"HT128b": True, "HT38": False})
        self.assertEqual(c22["states"]["rev HT128b"]["H2_p"], 0.0107)
        self.assertEqual(h2["groups"]["restore"], ["R732-11"])
        for key in ("H2", "H2_G", "status"):
            t = c22["keys"][key]["together"]
            self.assertEqual(t["records"], ["HT128b", "HT38", "TY3a"], key)
            self.assertEqual((t["restores"], t["sufficient"]), (True, True), key)
        self.assertEqual(sorted(c22["keys"]), ["H2", "H2_G", "H2_perfect", "H4", "H4_G", "H4_n", "status"])
        self.assertEqual(dec["edge_mark_records"], ["HT135b", "HT49a", "IOZa11", "KH7a", "KN22c"])
        self.assertEqual(dec["edge_mark_records"], sorted(set(r732.TEXT) & {r for r, _ in r732.EDGE_ROWS}))
        # R525's Monte Carlo error: the registered-stream calls within 2 SE (at its 20,000 shuffles) of its lines
        nl = c22["near_lines"]
        self.assertEqual(nl, {"H2": ["add HT38", "rev HT128b", "rev HT128b + HT38", "rev HT128b + TY3a", "rev R732-11"],
                              "H4": []})
        for name in nl["H2"]:
            p = c22["states"][name]["H2_p"]
            self.assertLess(abs(p - 0.01), 2 * self.mod.mc_se(p, self.mod.R525_NPERM), name)
        # the minimality of the joint revert under that stream ('HT 38 and TY 3a not needed') rests on two such calls
        for key in ("H2", "status"):
            self.assertEqual(c22["keys"][key]["together"]["left_in"]["not_needed"], ["HT38", "TY3a"], key)
        # the fresh stream (one seed per test, the same on every layer) carries the reading: H4 follows HT 128b; H2 and
        # the status come back when HT 128b and HT 38 are both reverted (TY 3a is not needed), are on the line when HT
        # 128b alone of the two is reverted, and stay moved whenever HT 128b has its R732 form
        fr, defs = c22["fresh_stream"], c22["state_defs"]
        self.assertEqual((fr["nperm"], sorted(fr["states"])), (100000, sorted(c22["states"])))

        def form(name, rid):
            kind, rids = defs[name]
            return "pre" if (rid in rids) == (kind == "rev") else "new"
        rd = fr["reading"]
        self.assertEqual((sorted(rd["H4"]["pre"]), rd["H4"]["on_line"], rd["H4"]["other"]),
                         (sorted(n for n in defs if form(n, "HT128b") == "pre"), [], []))
        self.assertEqual(sorted(rd["H2"]["pre"]), sorted(n for n in defs if form(n, "HT128b") == form(n, "HT38") == "pre"))
        self.assertEqual(sorted(rd["H2"]["on_line"]),
                         sorted(n for n in defs if (form(n, "HT128b"), form(n, "HT38")) == ("pre", "new")))
        self.assertEqual(sorted(rd["H2"]["new"]), sorted(n for n in defs if form(n, "HT128b") == "new"))
        self.assertEqual({k: rd["status"][k] for k in ("pre", "new", "on_line", "other")},
                         {k: rd["H2"][k] for k in ("pre", "new", "on_line", "other")})
        for key in ("H2", "status"):
            lt = rd[key]["left_in"]
            self.assertEqual((lt["not_needed"], lt["needed"], lt["on_line"]), (["TY3a"], ["HT128b"], ["HT38"]), key)
        # the mechanism: R525's damage test and lexicon meet R732's notation (recomputed in the next tests)
        mech = c22["mechanism"]
        self.assertEqual((sorted(mech["records"]), sorted(c22["p_shift_only"])),
                         (["HT128b", "HT38", "TY3a", "ZA22", "ZA9"], ["ZA22", "ZA9"]))
        ht128 = mech["records"]["HT128b"]
        self.assertEqual([(i, a[0], b[0]) for i, a, b in ht128["lines"]], [(3, True, False)])
        self.assertEqual({k: (t["seq"], t["pool"]) for k, t in ht128["tests"].items() if k in ("H2", "H4")},
                         {"H2": ([["GRA", "VIR"], ["GRA", "VIR", "GRA"]], [False, True]),
                          "H4": ([["C", "P"], ["C", "P", "C"]], [False, True])})
        self.assertEqual(ht128["tests"]["H1"]["pool"], [False, True])        # H1's pool too: R525's stream shifts
        ht38 = mech["records"]["HT38"]
        self.assertEqual((ht38["tests"]["H2"]["seq"], ht38["tests"]["H2"]["pool"]),
                         ([["CAP", "TELA", "TELA"], ["TELA", "TELA"]], [True, False]))
        self.assertEqual(ht38["token_types"], {"CAP": "COM", "QI": "OTH"})
        for rid in ("ZA22", "ZA9"):              # their reverts move R525's p only through H1's pool, the stream
            self.assertEqual(sorted(mech["records"][rid]["tests"]), ["H1"], rid)
        self.assertEqual(mech["commodity_heads"], {"OVIS": True, "QI": False, "CAP": True})
        self.assertEqual(mech["damage"], {"pre_r732": {"damaged": 52, "undamaged_marked": 576, "undamaged_marked_commodity": 83},
                                          "current": {"damaged": 45, "undamaged_marked": 588, "undamaged_marked_commodity": 85}})
        m16 = c16["mechanism"]
        self.assertEqual(m16["records"]["HT38"]["comm"], [["CAP", "TELA", "TELA"], ["TELA", "TELA"]])
        self.assertEqual(m16["records"]["HT38"]["tokens"], {"CAP": ["LOGO", "CAP"], "QI": ["TOKEN", None]})
        self.assertEqual([[m16["layers"][k]["LATE"][x] for x in ("tokens", "CAP", "OVIS")] for k in ("pre_r732", "current")],
                         [[469, 1, 0], [468, 0, 0]])
        self.assertEqual([m16["layers"][k]["OVIS_tokens"] for k in ("pre_r732", "current")], [0, 0])
        lp = c16["lexicon_probe"]                # HT 38's QI written OVIS: R458 gives its values before R732
        self.assertEqual((lp["record"], lp["token"], lp["as"]), ("HT38", "QI", "OVIS"))
        q = ("place_chi2", "time_chi2", "time_perm_p", "status")
        self.assertEqual({k: lp["state"][k] for k in q}, {k: c16["states"]["pre_r732"][k] for k in q})
        for key in ("time_perm_p", "status", "time_chi2"):
            self.assertEqual(single(c16, key), (["HT38"], {"HT38": True}), key)
            self.assertEqual(c16["keys"][key]["records"]["move"], ["HT38"], key)
        self.assertEqual(single(c28, "run"), (["TY2"], {"TY2": True}))
        f = c15["keys"]["formula_pct"]
        self.assertEqual((f["records"]["restore"], f["records"]["move"]), ([], []))
        self.assertEqual(c15["keys"]["status"]["records"]["restore"], [])
        self.assertEqual((c15["edge_marks"]["formula_pct"]["move"], c15["edge_marks"]["status"]["move"]), ([], []))
        self.assertEqual([c15["states"][k]["share_exact"] for k in ("pre_r732", "current")], [94.3441, 94.5005])
        g4 = c15["states"]["all edge marks withheld"]          # with G4 alone the share prints 94.4: HOLDS_MOVED
        self.assertEqual((g4["formula_pct"], g4["status"], c15["states"]["current"]["status"]),
                         (94.4, "HOLDS_MOVED", "HOLDS"))
        self.assertEqual(c15["edge_mark_rows"], [f"{r} {i}" for r, i in r732.EDGE_ROWS])
        self.assertEqual((g4["content_tokens"] - c15["states"]["current"]["content_tokens"],
                          g4["open_residue"] - c15["states"]["current"]["open_residue"]), (10, 7))
        pairs = dec["r727_pairs"]
        self.assertEqual((pairs["lost"], pairs["gained"]), (["RE-A", "RI-A", "RI-RE", "RI-WA"], []))
        self.assertEqual({p: single(pairs, p) for p in pairs["lost"]},
                         {"RE-A": (["KH97a"], {"KH97a": True}), "RI-A": (["KNZc6"], {"KNZc6": True}),
                          "RI-RE": (["HT6b"], {"HT6b": True}), "RI-WA": (["TY2"], {"TY2": True})})
        d = dec["r699"]
        self.assertEqual((d["groups"]["restore"], d["groups"]["move"]), (["R732-03"], ["R732-03", "R732-10", "R732-14"]))
        self.assertEqual((d["records"]["restore"], d["records"]["move"]), ([], ["HT6b", "TY2"]))
        self.assertEqual(d["records_within"], sorted(set(dec["groups"]["R732-03"]) | set(dec["groups"]["R732-10"])))
        t = d["together"]
        self.assertEqual((t["records"], t["restores"], t["sufficient"]), (["HT6b", "TY2"], True, True))
        lab = d["label"]                       # the label alone: HT 6b's MA-RI is enough, TY 2's five elements are not
        self.assertEqual((lab["restored_by_records"], lab["restored_by_groups"]), (["HT6b"], ["R732-03", "R732-10"]))
        self.assertEqual({n: v["sufficient"] for n, v in lab["add_one"].items() if n in ("HT6b", "TY2")},
                         {"HT6b": True, "TY2": False})
        self.assertEqual(d["records"]["values"]["TY2"][0], "INDETERMINATE")
        self.assertIn("KHWc2123", dec["changes"])            # named by R699's inputs: its erased *810-PI-KA goes
        self.assertEqual(dec["changes"]["KHWc2123"]["tokens"], [["*810-PI-KA", "(none)"]])
        self.assertEqual(d["add_one"]["R732-03"]["sufficient"], True)
        self.assertTrue(d["checks_hold"])
        self.assertEqual(d["pre_minus_new"]["entry_initial"], ["*309-JU", "*309-RI", "*309B-KI", "*309C-DA", "*309C-RU",
                                                              "MA-RI"])
        self.assertEqual(d["new_minus_pre"]["entry_initial"], [])
        self.assertEqual(d["inputs_by_record"]["TY2"]["entry_initial"]["back"], d["pre_minus_new"]["entry_initial"][:5])
        self.assertEqual(d["inputs_by_record"]["HT6b"]["entry_initial"]["back"], ["MA-RI"])
        self.assertEqual(sorted(r for r, v in d["inputs_by_record"].items() if "entry_initial" in v), ["HT6b", "TY2"])
        # R699's Monte Carlo error: the layers at 199 elements (HT 6b reverted, or TY 2 alone in its R732 form) sit
        # within 2 SE of its 0.20 line; its permutations are the same on every layer
        self.assertEqual(d["nperm"], 10000)
        self.assertEqual(sorted(d["near_line"]), ["add R732-14", "add TY2", "rev HT6b", "rev R732-10"])
        for name, p in d["near_line"].items():
            self.assertLess(abs(p - 0.20), 2 * self.mod.mc_se(p, d["nperm"]), name)
        # MA-RI begins one mainland-only Linear B name; the five *309 elements begin none
        self.assertEqual(d["lb_names"]["MA-RI"], {"kn_only": [], "mainland_only": ["MA-RI-TA"]})
        self.assertEqual(sorted(e for e, x in d["lb_names"].items() if not any(x.values())),
                         ["*309-JU", "*309-RI", "*309B-KI", "*309C-DA", "*309C-RU"])
        self.assertEqual(d["lb_matches"], {"pre_r732": {"kn_only": 57, "mainland_only": 40, "elements": 204},
                                           "current": {"kn_only": 57, "mainland_only": 39, "elements": 198}})
        ch = dec["changes"]
        self.assertEqual((ch["HT38"]["groups"], ch["HT38"]["tokens"]), (["R732-02"], [["CAP", "QI"]]))
        self.assertEqual(ch["HT128b"]["groups"], ["R732-11"])
        self.assertEqual(ch["HT6b"]["tokens"], [["MA-RI-RE-I", "MA-RI-[?]-I"]])
        self.assertEqual(ch["KH97a"]["tokens"], [["]RE-A-JA[", "]RE A-JA["]])
        self.assertEqual(ch["KNZc6"]["tokens"], [["*34-TI-RI-A-DI-DA-KI-TI-PA-KU", "*34-TI-RI A-DI-DA-KI-TI-PA-KU"]])
        self.assertEqual(ch["TY2"]["groups"], ["R732-03", "R732-14"])
        text = (ROOT / "analysis" / "r732_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertIn("  DECOMPOSITION (post hoc) of the verdict-level moves (step G4's; C15's status moves at R732-04's "
                      "edge marks), record", text)
        self.assertEqual(text.count("\n".join(self.mod.decomposition_lines(dec))), 1)

    def test_decomposition_recomputes(self):
        """R727's pairs and R699's element sets, recomputed with their own functions (no run) on the revert layers of the
        records the decomposition names: each lost pair returns with its record and nothing else moves, and TY 2 and HT
        6b bring back R699's six entry-initial elements."""
        import tempfile
        named = {"HT6b": "RI-RE", "KH97a": "RE-A", "KNZc6": "RI-A", "TY2": "RI-WA"}
        measure = self.mod.r727_measure()
        m699 = _load("r699_for_r732_adoption_test", self.mod.R699)
        with tempfile.TemporaryDirectory() as td:
            paths = {"current": Path(td) / "current.json"}
            paths["current"].write_bytes(self.mod.layer_text(self.after).encode("utf-8"))
            for rid in named:
                paths[rid] = Path(td) / f"rev_{self.mod.safe_tag(rid)}.json"
                paths[rid].write_bytes(self.mod.swapped(self.after, self.before, [rid]).encode("utf-8"))
            pairs = measure(paths)
            sets = {k: self.mod.r699_inputs(m699, p) for k, p in paths.items()}
        cur = set(pairs["current"])
        for rid, pair in named.items():
            self.assertEqual((set(pairs[rid]) - cur, cur - set(pairs[rid])), ({pair}, set()), rid)
        back = {rid: sorted("-".join(e) for e in sets[rid]["entry_initial"] - sets["current"]["entry_initial"])
                for rid in named}
        self.assertEqual(back, {"HT6b": ["MA-RI"], "KH97a": [], "KNZc6": [],
                                "TY2": ["*309-JU", "*309-RI", "*309B-KI", "*309C-DA", "*309C-RU"]})
        lb = self.mod.r699_lb_initials(m699)            # R699's Linear B name sets, as the report records them
        d = self.data["sources_of_moves"]["decomposition"]["r699"]
        self.assertEqual({e: {k: v.get(e, []) for k, v in lb.items()} for e in d["lb_names"]}, d["lb_names"])

    def test_decomposition_mechanism_recomputes(self):
        """The mechanism behind C22 and C16, recomputed with R525's and R458's own functions (no run): R525 flags a line
        as damaged only for a U+1076B token, so HT 128b's line 3 and TY 3a's line 8 count once R732-11 joins their
        lacuna tokens into [?]; HT 38's sheep logogram QI is in neither commodity lexicon (both list OVIS, which neither
        layer writes), so its CAP entry leaves R525's literal set and R458's late commodities; the screens recorded in
        the report are what the rounds' functions give; and the pools rebuilt from each C22 state's definition give
        what R525 printed on that layer."""
        state = random.getstate()                       # R525 seeds the global stream when it loads
        m525 = _load("r525_for_r732_adoption_test", "analysis/r525_entry_ordering_conventions.py")
        random.setstate(state)
        m458 = _load("r458_for_r732_adoption_test", "analysis/r458_diachronic_axis.py")
        mod, before, after = self.mod, self.before, self.after
        for rid, line in (("HT128b", 3), ("TY3a", 8)):
            flags = [{x[0]: x[1] for x in mod.r525_reading(m525, rid, layer[rid])["lines"]}[line]
                     for layer in (before, after)]
            self.assertEqual(flags, [True, False], rid)
            raw = [{x[0]: x[2] for x in mod.r525_reading(m525, rid, layer[rid])["lines"]}[line] for layer in (before, after)]
            self.assertTrue(any(mod.LACUNA in t for t in raw[0]) and not any(mod.LACUNA in t for t in raw[1]), rid)
        self.assertEqual((m525.commodity_base("QI"), m525.commodity_base("CAP"), "OVIS" in m525.COMMODITY_HEADS),
                         (None, "CAP", True))
        self.assertEqual((m458.classify("QI"), m458.commodity_base("QI"), m458.classify("CAP"),
                          m458.commodity_base("CAP"), "OVIS" in m458.COMMODITY_BASES), ("TOKEN", None, "LOGO", "CAP", True))
        for layer in (before, after):
            self.assertFalse(any("OVIS" in t for r in layer.values() if isinstance(r, dict)
                                 for t in r.get("transliteratedWords") or [] if isinstance(t, str)))
        dec = self.data["sources_of_moves"]["decomposition"]
        c22, c16 = dec["r712"]["C22"], dec["r712"]["C16"]
        mech = c22["mechanism"]
        self.assertEqual(json.loads(json.dumps(mod.r525_screen(m525, before, after, list(mech["records"])))),
                         mech["records"])
        self.assertEqual(json.loads(json.dumps(mod.r458_screen(m458, before, after, list(c16["mechanism"]["records"])))),
                         c16["mechanism"])
        memo = {}
        for name, (kind, rids) in c22["state_defs"].items():
            lay = dict(after if kind == "rev" else before)
            for r in rids:
                lay[r] = (before if kind == "rev" else after)[r]
            printed = mod.r525_printed(m525, mod.r525_pools(m525, lay, memo))
            self.assertEqual(printed, {k: c22["states"][name][k] for k in printed}, name)

    def test_r727_rerun(self):
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r731 = json.loads(self.mod.R731_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r731_rerun", r731)):
            c = cmp[name]
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
            self.assertEqual(c["verdict_A"], ["UNRELIABLE"] * 2, name)                       # R727's verdicts hold
            self.assertEqual(c["verdict_B"], ["DEGREE_NULL_UNPOWERED"] * 2, name)
            self.assertEqual(c["qualifiers"], [["CH_LA_INTERMEDIATE"]] * 2, name)
        # the repository benchmark is the corpus's attested sign pairs: step G4 removes four (see test_decomposition)
        self.assertEqual(cmp["vs_r731_rerun"]["repo_LA_pairs"], [143, 139])
        self.assertEqual(cmp["repo_pairs_vs_r731_layer"], {"lost": ["RE-A", "RI-A", "RI-RE", "RI-WA"], "gained": []})
        self.assertIn("A_LB_to_LA_repo", cmp["vs_r731_rerun"]["arms_moved"])
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R732_SHA)  # R732's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        """No held-out document's gold moves: R732 touches four held-out documents (HT 122a, TY 3a, ZA 4a, ZA 10a), but
        a lost-sign count, a joined bracket token, an edge mark and a transcription glyph keep their legible signs and
        numerals (tools/signreader/scoring.py), so every reader scores as before."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["baseline"].keys(), resc["readers"][tag]["current"].keys(), tag)
            self.assertEqual(resc["readers"][tag]["pre_r732"], resc["readers"][tag]["current"], tag)
        if resc.get("default_reader"):
            self.assertEqual(resc["default_reader"]["pre_r732"], resc["default_reader"]["current"])

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """R732's readers, and the scripts R733-R741 added (R734's, R735's, R737's, R738's, R740's and R741's classified
        by their adoption rounds, R736's census by R737's, R739's by R740's; R733's is none)."""
        cons = self.mod.consumers()
        r734 = _load("r734_adoption_for_r732_test", "analysis/r734_current_corpus_adoption.py")
        r735 = _load("r735_adoption_for_r732_test", "analysis/r735_current_corpus_adoption.py")
        r737 = _load("r737_adoption_for_r732_test", "analysis/r737_current_corpus_adoption.py")
        r738 = _load("r738_adoption_for_r732_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r732_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r732_test", "analysis/r741_current_corpus_adoption.py")
        new = ((set(r734.CONSUMERS) | set(r735.CONSUMERS) | set(r737.CONSUMERS) | set(r738.CONSUMERS)
                | set(r740.CONSUMERS) | set(r741.CONSUMERS)) - set(self.mod.CONSUMERS))
        new |= NOT_CONSUMERS | R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - new, set())
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(sorted(set(cons["found"]) - new), self.data["consumers"]["found"])

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(snap, self.prev)

    def test_recorded_inputs(self):
        self.need_report()
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R732 left it, before R734 regenerated it
                self.assertEqual(self.prev734["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r732.json": REPORT / "before_r732.json",
                    "r732_module": ROOT / "analysis" / "r732_fields_round_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
