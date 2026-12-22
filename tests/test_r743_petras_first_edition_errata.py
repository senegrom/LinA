"""R743: the first edition of the Petras inscriptions read whole, and three fields outside the text: step G12 as data.
build(with_r743=False) is R742's layer and change log byte for byte; each text edit asserts the tokens it replaces and
each glyph-string fragment occurs once, each row of a field outside the text asserts the field's old value, and a
broken record raises; a wrong list of earlier steps stops the build; step G12 moves exactly the records of its table,
each field as the table gives it; PE Zb 3 has two sign groups and a ligature; PE Zc 4 has one word, and the token '≈'
of its own stays in five records; step H moves PE Zc 4's rows alone; PE 1 and PE 2 keep their text: R654's variant on
PE 1's first line is settled by the first edition with the reading that step F wrote, whole and with its 'layer'
entry, and the edition's dividers, signs and sign groups against Younger are open variants; every 'layer' entry of the
new layer holds; the inherited annotations are R742's but for the five flag texts replaced in place and the notes on
PE 2's, PE Wy 5's and CR Zg 3's variants, and R743's variants and flags are where the tables put them: a flag of a
kind '_resolved' directly after the older flag that it marks, a flag context_kept_empty on each of the six records
whose empty context was examined; the annotation pass reproduces the layer and its guards raise; the sentences that
R743's tables replace stand in no string of the layer, the four that stand by design are marked, and a sweep by nine
names of publications that R743 holds or read (HELD_IN_R743; GORILA IV and V and Karnava 2005, which the round holds
too, are not swept) finds no string of the layer that says of one of them that it is not held, read or consulted,
unmarked; the counts that the texts state are pinned, the like places recounted; the
round's local inputs are the pinned files (where they are on the machine); the report records the module it was made
from.

Since R746 the layer has moved on: the tests rebuild R743's layer with build(with_r746=False) and read the manifest's
values as R743 left them from R743_MANIFEST (the manifest committed with R743 at a268e57)."""
import collections
import copy
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r743" / "petras_first_edition_errata.json"
R743_COMMIT = "a268e577c7b54949a1c27dcbe1b493a61ad82693"         # R743's commit: the manifest as R743 left it
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
R742_LAYER = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"
R742_LOG = "a6db861b3d6d64389dbdfd48a3d08accd03ef89fdc6436c0c3e0ea0ba8883ae7"
R743_LAYER = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"
R743_LOG = "3bb7e176f113028cc72f43adcb7aba86976ed8433e06d5da455ae1e7d2e729b2"
R743_MANIFEST = {                       # the manifest's values as R743 left them (R746 moved the layer on)
    "outputs": {"linear_a_current.json": R743_LAYER, "changelog.tsv": R743_LOG},
    "changed_records": 474,
    "corrections": {"A": 69, "B": 6, "B2": 4, "C": 10, "D": 1, "E": 13, "F": 17, "G": 21, "G10": 14, "G11": 22,
                    "G12": 6, "G2": 95, "G3": 46, "G4": 200, "G5": 24, "G6": 18, "G7": 2, "G8": 4, "G9": 9, "H": 606,
                    "M": 53, "T": 72},
    "open_variant_records": 161, "open_variants": 213, "resolved_variant_records": 18}
NL, DIV, LAC, ALT = "\n", "\U00010101", "\U0001076B", "≈"
G12_RECORDS = ["ANZb1", "INZb1", "PEZb3", "PEZc4", "PKZg22"]
NAMED = ["ANZb1", "CRZg3", "INZb1", "PE1", "PE2", "PEWy5", "PEZb3", "PEZc4", "PEZg5", "PHWy42", "PKZb24", "PKZg22",
         "SAMWe4"]
META = {"ANZb1": ("site", "", "Anemospilia"), "INZb1": ("site", "", "Inatos"),
        "PKZg22": ("support", "Stone object", "Clay object")}
# sentences that R743 makes false and that no string of the layer may carry (the rows of the change log of steps
# before G12 aside: a row speaks as of its step). The last two are the second review's find: R743 holds CMS XI and
# XII, and read CMS XI no. 311
STALE = ("has not been read for this text", "12 of the 26 records whose own name has Zg",
         "Not in GORILA (V 128); CMS XI is not held", "not among the doubtful documents; CMS is not held")
# sentences of the layer before R743 that stand by design, each marked by what follows it: R729's note on the
# variant that R743 resolves, R742's words in the flag that a flag of the kind '_resolved' follows, R742's sentence
# on PE Wy 5's variant, which R743's note calls too broad, and R737's sentence in the source of CR Zg 3's variant,
# which R743's note on the variant calls overtaken
KEPT_AND_MARKED = ("has not been consulted, so the variant stays open",
                   "it is left until it is settled which object the record is",
                   "for want of a form that settles a variant with the record's text standing",
                   "and print no reading; CMS XI is not held")
# the publications that R743 holds or read, by a name that a string of the layer would use, and the words that would
# say of one that it is not there (the sweep of the last test): a sweep by names finds what it is given to look for
HELD_IN_R743 = ("CMS XI", "CMS XII", "CMS is", "Platon", "Schoep 1998", "Perna 2011", "Archanes", "Tsipopoulou",
                "first edition of the Petras")
NOT_THERE = ("not held", "not read", "not been read", "not consulted", "not been consulted", "not seen",
             "not at hand")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def log_text(rows):
    return "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
        "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in rows)


def layer_sha(layer):
    return hashlib.sha256((json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()


def content(rec):
    return {k: v for k, v in rec.items() if k != "r710"}


def ann(layer, rid, key):
    return (layer[rid].get("r710") or {}).get(key, [])


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


SENTENCE_END = re.compile(r";|\.\s+(?=[A-Z])|\.$")       # 'no. 311' and 'p. 86' end no sentence


def not_there_hits(layer):
    """The places of a layer's annotations that say of a publication of HELD_IN_R743 that it is not there: for every
    occurrence of one of the names, the rest of its sentence (to the next ';' or full stop before a capital, 240
    characters at most) holds one of NOT_THERE. Returns (record, name, the words from the name on), sorted and once
    each."""
    out = set()
    for rid, rec in layer.items():
        for x in strings(rec.get("r710") or {}):
            for name in HELD_IN_R743:
                for hit in re.finditer(re.escape(name) + r"(?![A-Za-z0-9])", x):      # 'CMS XI' is not 'CMS XII'
                    rest = x[hit.start():hit.start() + 240]
                    end = SENTENCE_END.search(rest, len(name))
                    rest = rest[:end.start()] if end else rest
                    if any(w in rest for w in NOT_THERE):
                        out.add((rid, name, rest))
    return sorted(out)


class R743PetrasFirstEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r743_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r743
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r746=False)        # R743's layer (R746 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r743=False)[1:3]                # R742's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.manifest = dict(R743_MANIFEST)                                         # as R743 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.kw = dict(r729=cls.r710.r729, r730=cls.r710.r730, r731=cls.r710.r731, r732=cls.r710.r732,
                      r734=cls.r710.r734, r735=cls.r710.r735, r737=cls.r710.r737, r738=cls.r710.r738,
                      r740=cls.r710.r740, r741=cls.r710.r741, r742=cls.r710.r742)
        cls.kw_res = {k: v for k, v in cls.kw.items() if k != "r742"}

    def test_r742_layer_rebuilds_byte_for_byte(self):
        self.assertEqual(layer_sha(self.pre), R742_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R742_LOG)
        self.assertEqual((self.mod.PRE_R743_SHA256, self.mod.PRE_R743_LOG_SHA256), (R742_LAYER, R742_LOG))
        self.assertEqual((self.data["layer"]["r742_sha256"], self.data["layer"]["r742_changelog_sha256"]),
                         (R742_LAYER, R742_LOG))
        r742_report = json.loads((ROOT / "reports" / "r742" / "metadata_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(r742_report["layer"]["sha256"], R742_LAYER)                  # R742's own report
        with self.assertRaises(ValueError):                     # R743 is defined on top of R742
            self.r710.build(with_r742=False, with_r743=True)

    def test_the_manifest_values_are_those_committed_with_r743(self):
        """R743_MANIFEST, from which these tests read the manifest's values as R743 left them, is the manifest that
        was committed with R743 (read from git; skipped where the history is not available)."""
        try:
            raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{R743_COMMIT}:data/corpus_current/manifest.json"],
                                 capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        committed = json.loads(raw.decode("utf-8"))
        for key, want in R743_MANIFEST.items():
            self.assertEqual(committed[key], want, key)
        self.assertEqual((committed["outputs"]["linear_a_current.json"], committed["outputs"]["changelog.tsv"]),
                         (R743_LAYER, R743_LOG))

    def test_the_layer_and_its_headline_numbers(self):
        """The new layer and change log (pinned), the manifest's G12 and totals, the annotation counts."""
        self.assertEqual(layer_sha(self.layer), R743_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R743_LOG)
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R743_LAYER)     # R746 moved the layer on
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1312, 474))
        # R743_MANIFEST is held to R743's layer, rebuilt (and to the manifest committed with R743 in the test above)
        by_class = dict(collections.Counter(r[1] for r in self.log.rows))
        self.assertEqual(by_class, self.manifest["corrections"])
        self.assertEqual((by_class["G12"], by_class["G11"], by_class["H"], "G13" in by_class), (6, 22, 606, False))
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)),          # R743's layer, rebuilt
                         (sum(self.manifest["corrections"].values()), self.manifest["changed_records"]))
        counts = self.r710.r735.annotation_counts(self.layer)
        self.assertEqual((counts["open_variant_records"], counts["open_variants"], counts["resolved_variant_records"]),
                         (self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]))
        self.assertEqual(counts, {"open_variants": 213, "open_variant_records": 161, "resolved_variants": 18,
                                  "resolved_variant_records": 18, "flags": 102, "flag_records": 80})
        self.assertEqual(counts, self.data["annotations"]["r743"])
        self.assertEqual(self.data["corrections"], {"r742": [1307, 471], "r743": [1312, 474]})

    def test_the_guards(self):
        m = self.mod
        for rid, spec in m.TEXT.items():                          # no earlier step: the baseline's fields hold
            if not spec["after_steps"]:
                self.assertEqual(m.record_guards(rid, self.base[rid]), [], rid)
        self.assertTrue(m.record_guards("PEZb3", self.layer["PEZb3"]))        # the token is split already
        self.assertTrue(m.record_guards("PEZc4", self.pre["PEZc4"]))          # step H's ]A-JA[: not G12's input
        broken = copy.deepcopy(self.base["PKZg22"])
        self.assertEqual(m.record_guards("PKZg22", broken), [])               # the support is the baseline's
        broken["support"] = "Clay vessel"                                     # a metadata row asserts its old value
        self.assertEqual(m.record_guards("PKZg22", broken), ["PKZg22.support is not 'Stone object' ('Clay vessel')"])
        broken = copy.deepcopy(self.base["PEZb3"])
        broken["words"][0] = broken["words"][0][:-1]                          # a text edit asserts its glyphs
        with self.assertRaises(AssertionError) as cm:
            m.apply_record("PEZb3", broken)
        self.assertIn("PEZb3.words[0:1] expected", str(cm.exception))
        broken = copy.deepcopy(self.base["PEZc4"])
        broken["transcription"] = broken["transcription"].replace(ALT, "~")   # a fragment must occur once
        with self.assertRaises(AssertionError) as cm:
            m.apply_record("PEZc4", broken)
        self.assertIn("PEZc4.transcription: the fragment", str(cm.exception))
        self.assertIn("occurs 0 times", str(cm.exception))
        done = copy.deepcopy(self.layer["ANZb1"])                            # the row does not run twice
        with self.assertRaises(AssertionError):
            m.apply_record("ANZb1", done)
        # the end of a record's edits: its three token lists in step, dividers and line breaks at the same indices
        # (planted: no record of the round ends so)
        broken = copy.deepcopy(self.base["PEZb3"])
        broken["translatedWords"] = broken["translatedWords"] + ["x"]
        self.assertEqual(m.record_guards("PEZb3", broken), ["PEZb3: the three token lists end out of step"])
        for mark, name in ((m.DIVIDER, "dividers"), (NL, "line breaks")):
            broken = copy.deepcopy(self.base["PEZb3"])
            broken["words"] = broken["words"] + [mark]
            for f in ("transliteratedWords", "translatedWords"):
                broken[f] = broken[f] + ["x"]
            self.assertEqual(m.record_guards("PEZb3", broken),
                             [f"PEZb3: {name} at different indices in the three token lists"])
        self.assertEqual(m.DIVIDER, DIV)

    def test_step_g12s_guards_on_the_state_before_it(self):
        """apply_r743()'s two guards for a record that no earlier step touched: it must not have been re-indexed, and
        its five text fields must still be the baseline's. Planted on AN Zb 1, the first record of the step; the
        build of setUpClass is the run in which neither raises."""
        import types
        m = self.mod
        self.assertEqual((sorted(m.TEXT)[0], m.TEXT["ANZb1"]["after_steps"]), ("ANZb1", []))
        log = types.SimpleNamespace(by_rec={rid: list(s["after_steps"]) for rid, s in m.TEXT.items()},
                                    add=lambda *a: None)
        corpus = {rid: copy.deepcopy(self.base[rid]) for rid in m.TEXT}
        with self.assertRaises(AssertionError) as cm:
            self.r710.apply_r743(corpus, self.base, log, {"ANZb1"})
        self.assertEqual(str(cm.exception), "G12 ANZb1: re-indexed by an earlier step")
        corpus["ANZb1"]["words"] = list(corpus["ANZb1"]["words"]) + ["x"]
        with self.assertRaises(AssertionError) as cm:
            self.r710.apply_r743(corpus, self.base, log, set())
        self.assertEqual(str(cm.exception), "G12 ANZb1: ['words'] differ from the baseline before step G12")

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r743_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("PEZb3", ["G11"]), ("PEZc4", ["F"]), ("PKZg22", ["E", "T"]), ("ANZb1", ["G4"])):
            spec = r710.r743.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g12_moves_exactly_its_records(self):
        changed = sorted(r for r in self.layer if content(self.layer[r]) != content(self.pre[r]))
        self.assertEqual(changed, G12_RECORDS)
        self.assertEqual(sorted(self.mod.TEXT), G12_RECORDS)
        for rid, (field, old, new) in META.items():
            moved = sorted(k for k in set(self.layer[rid]) | set(self.pre[rid]) if k != "r710"
                           and self.layer[rid].get(k) != self.pre[rid].get(k))
            self.assertEqual(moved, [field], rid)
            self.assertEqual((self.pre[rid][field], self.layer[rid][field], self.base[rid][field]),
                             (old, new, old), rid)
        rows = [r for r in self.log.rows if r[1] == "G12"]
        self.assertEqual([list(r) for r in rows], self.data["g12_rows"])
        self.assertEqual(sorted((r[0], r[2], r[3]) for r in rows),
                         [("ANZb1", "site_metadata", "site"), ("INZb1", "site_metadata", "site"),
                          ("PEZb3", "sign_groups_as_both_editions", "token 0"),
                          ("PEZc4", "one_reading_as_the_first_edition", "parsedInscription, transcription"),
                          ("PEZc4", "one_reading_as_the_first_edition", "tokens 0-2"),
                          ("PKZg22", "support_metadata", "support")])
        for r in rows:                                               # every row's ref ends with whose decision it is
            self.assertTrue(r[6].endswith(self.mod._ANSWER4), r[0])
        self.assertIn("'2-6: yes each'", self.mod._ANSWER4)
        self.assertIn(self.mod._QUESTION4, self.mod._ANSWER4)                 # the question, whole
        self.assertTrue(self.mod._QUESTION4.startswith("'A round that reads the first edition for PE 1, PE 2, PE Zb 3 "
                                                       "and PE Zc 4, and looks at the remaining metadata doubts (ten "
                                                       "other Zg records tagged 'Stone object', PK Zg 22, PH Wg 45, "
                                                       "KN Wy 43, two records without a site)? I recommend yes.'"))
        undo, pre_undo = self.r710.r735.h_undo(self.log.rows), self.r710.r735.h_undo(self.pre_log.rows)
        edit = self.mod.g12_edit(self.pre, self.layer, pre_undo, undo)
        self.assertTrue(edit["holds"])
        self.assertEqual(edit["records_whose_text_moves"], ["PEZb3", "PEZc4"])
        self.assertEqual(json.loads(json.dumps(edit)), self.data["g12_edit"])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        self.assertEqual({rid: self.layer[rid]["r710"]["corrections"] for rid in G12_RECORDS},
                         {"ANZb1": ["G12"], "INZb1": ["G12"], "PEZb3": ["G12"], "PEZc4": ["G12", "H"],
                          "PKZg22": ["E", "T", "G4", "G12"]})

    def test_pe1_and_pe2_keep_their_text(self):
        """Where the first edition and Younger differ the text stays (R731's rule): PE 1 has no divider token and
        no divider glyph, PE 2 its one token with one [?]; neither is a record of step G12."""
        for rid in ("PE1", "PE2"):
            self.assertEqual(content(self.layer[rid]), content(self.pre[rid]), rid)
            self.assertEqual(ann(self.layer, rid, "corrections"), ann(self.pre, rid, "corrections"), rid)
            self.assertNotIn(rid, self.mod.TEXT)
            self.assertEqual([r for r in self.log.rows if r[0] == rid and r[1] == "G12"], [], rid)
        pe1, pe2 = self.layer["PE1"], self.layer["PE2"]
        self.assertEqual(pe1["transliteratedWords"][:3], ["U-KA-RE", "A-SE-SI-NA", NL])
        for f in ("words", "transliteratedWords", "parsedInscription", "transcription"):
            self.assertNotIn(DIV, pe1[f], f)
        self.assertEqual(pe2["transliteratedWords"][5], "RU-PI-[?]-*305-MI")
        self.assertIn(("PE2", 5), self.r710.r735.UNCOUNTED_GAPS)           # R735's census: the [?] and the flag kind
        self.assertTrue(self.r710.r735.lost_sign_census(self.layer)["uncounted_gaps_hold"])
        self.assertEqual([self.mod._kind(f) for f in ann(self.layer, "PE2", "flags")],
                         ["uncounted_gap", "context_kept_empty"])

    def test_pe1s_variant_is_settled_by_the_first_edition(self):
        m = self.mod
        (old,) = ann(self.pre, "PE1", "open_variants")
        self.assertEqual((old["locus"], old["source"], old["status"], old["layer"]["round"], old["layer"]["step"]),
                         ("line 1 segmentation", "r635/r636", "OPEN_ADJUDICATION", "R729", "F"))
        dec = next(d for d in self.r710.r654d.DECISIONS if d.decision_id == "R635-PE1")
        self.assertEqual((dec.kind, dec.action_or_unlock), ("segmentation", "SigLA drawing or edition page"))
        self.assertIn("'SigLA drawing or edition page'", m.RESOLVED_VARIANTS["PE1"][0]["ref"])
        (res,) = ann(self.layer, "PE1", "resolved_variants")
        self.assertEqual({k: v for k, v in res.items() if k != "resolution"}, old)   # whole, with its 'layer' entry
        self.assertTrue(self.r710.r731._layer_holds("PE1", res["layer"], self.layer, self.log.rows))
        r = res["resolution"]
        self.assertEqual((r["round"], r["decision"], r["step"], r["reads"], r["reading"]),
                         ("R743", "R635-PE1", "F", "alternative_without_its_divider", "U-KA-RE A-SE-SI-NA"))
        self.assertEqual(r, m.resolution_of(m.RESOLVED_VARIANTS["PE1"][0]))
        self.assertEqual(r["translatedWords"],
                         "in step since R728's step F: 'U-KA-RE' for U-KA-RE; 'A-SE-SI-NA' for A-SE-SI-NA")
        self.assertIn("R729's 'layer' note above describes the state before R743", r["ref"])
        self.assertIn("R743's open variant on these lines", r["ref"])
        (row,) = m.RESOLVED_VARIANTS["PE1"][0]["rows"]
        self.assertIn(("PE1", *row), {tuple(x[:6]) for x in self.pre_log.rows})          # step F's row, R728's
        self.assertEqual([x for x in self.log.rows if x[0] == "PE1"], [x for x in self.pre_log.rows if x[0] == "PE1"])
        rows = {tuple(x[:6]) for x in self.log.rows}
        self.assertEqual(m.resolution_failures("PE1", r, self.layer, rows, **self.kw_res), [])
        moved = copy.deepcopy(self.layer)
        moved["PE1"]["transliteratedWords"][0:2] = ["U-KA-RE-A-SE-SI-NA"]
        self.assertTrue(m.resolution_failures("PE1", r, moved, rows, **self.kw_res))
        self.assertTrue(m.resolution_failures("PE1", r, self.layer, rows - {("PE1", *row)}, **self.kw_res))
        # the dividers are the open variant, and nothing of the record's text moves
        (v,) = ann(self.layer, "PE1", "open_variants")
        self.assertEqual((v["locus"], v["status"]), ("lines .1-.2 (after tokens 0 and 1)", "OPEN_EDITION_VS_YOUNGER"))
        self.assertTrue(v["baseline"].startswith("no divider") and "word divider (U+10101)" in v["alternative"])
        self.assertIn("R731's rule, as at KH 97a", v["source"])
        # the second divider stands on the tablet's line .2: the transcription breaks the line inside A-SE-SI-NA
        lines = self.layer["PE1"]["transcription"].split(NL)
        self.assertEqual((lines[0][-3:], lines[1][:1]), (m.A + m.SE + m.SI, m.NA))
        # an inherited resolution goes to its own round's check
        other = next((rid, x) for rid in self.layer for x in ann(self.layer, rid, "resolved_variants")
                     if x["resolution"]["round"] != "R743")
        self.assertEqual(m.resolution_failures(other[0], other[1]["resolution"], self.layer, rows, **self.kw_res), [])

    def test_every_layer_entry_of_the_new_layer_holds(self):
        """After the pass no open or resolved variant carries a 'layer' entry whose reading is no run of the tokens
        (a later pass re-checks every one of them)."""
        n = 0
        for rid in self.layer:
            for x in ann(self.layer, rid, "open_variants") + ann(self.layer, rid, "resolved_variants"):
                if "layer" in x:
                    n += 1
                    self.assertTrue(self.r710.r731._layer_holds(rid, x["layer"], self.layer, self.log.rows), rid)
        self.assertGreater(n, 30)

    def test_pezb3_has_two_sign_groups_and_a_ligature(self):
        rec, m = self.layer["PEZb3"], self.mod
        self.assertEqual(rec["transliteratedWords"], ["A-KA-RA", "KI-TA-NA-SI-JA-SE", "VIR+[?]+ZA"])
        self.assertEqual(rec["translatedWords"], rec["transliteratedWords"])
        self.assertEqual(rec["words"], [m.A + m.KA + m.RA, m.KI + m.TA + m.NA + m.SI + m.JA + m.SE, m.VIR + m.ZA])
        self.assertEqual("".join(rec["words"]), self.pre["PEZb3"]["words"][0])       # the same eleven glyphs
        for f in ("parsedInscription", "transcription"):
            self.assertEqual(rec[f], self.pre["PEZb3"][f], f)
        self.assertEqual(self.pre["PEZb3"]["transliteratedWords"], ["A-KA-RA-KI-TA-NA-SI-JA-SE-VIR+[?]-ZA"])
        # the layer's form of a complex sign with the site's name of A 100/102
        self.assertIn("VIR+[?]+[ ]", self.layer["KH8"]["transliteratedWords"])
        self.assertIn("GRA+TI+E", self.layer["PEWs"]["transliteratedWords"])
        (v,) = ann(self.layer, "PEZb3", "open_variants")
        self.assertEqual((v["locus"], v["status"]), ("line .1 (between tokens 0 and 1)", "OPEN_EDITION_VS_YOUNGER"))
        self.assertNotIn(DIV, rec["transliteratedWords"])                             # the divider is not written

    def test_pezc4_has_one_reading(self):
        rec, m = self.layer["PEZc4"], self.mod
        self.assertEqual((rec["transliteratedWords"], rec["translatedWords"]), (["]JA-SI["], ["JA-SI"]))
        self.assertEqual(rec["words"], [LAC + m.JA + m.SI + LAC])
        for f in ("parsedInscription", "transcription"):
            self.assertEqual(rec[f], LAC + m.JA + m.SI + LAC, f)
        self.assertEqual(self.pre["PEZc4"]["transliteratedWords"], ["]A-JA[", ALT, "]JA-SI["])
        (v,) = ann(self.layer, "PEZc4", "open_variants")
        self.assertEqual((v["locus"], v["status"]), ("token 0", "OPEN_EDITION"))
        self.assertTrue(v["baseline"].startswith("]JA-SI[") and v["alternative"].startswith("]A-JA["))

    def test_the_token_approx(self):
        m = self.mod
        before, after = m.approx_census(self.pre), m.approx_census(self.layer)
        self.assertEqual((sorted(before["own_token"]), sorted(after["own_token"])),
                         (sorted(m.APPROX), sorted(r for r in m.APPROX if r != "PEZc4")))
        self.assertEqual((before["in_a_label_records"], after["in_a_label_records"]), (17, 17))
        for rid, (tokens, *_rest) in m.APPROX.items():                # the table's tokens are R742's layer's
            self.assertEqual(before["own_token"][rid], tokens, rid)
        self.assertEqual(json.loads(json.dumps({"r742": before, "r743": after}, ensure_ascii=False)),
                         self.data["approx_census"])
        planted = {"X1": {"transliteratedWords": ["A", ALT, "B"]}, "X2": {"transliteratedWords": ["1", ALT + " ¹⁄₆"]},
                   "X3": {"transliteratedWords": ["A-B"]}}
        self.assertEqual(m.approx_census(planted), {"own_token": {"X1": f"A {ALT} B"}, "in_a_label_records": 1})

    def test_step_h(self):
        hr = self.mod.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held,
                             self.r710.r732.EDGE_REF)
        self.assertEqual((hr["r742_rows"], hr["r743_rows"], hr["withheld"], hr["withheld_equal"]),
                         (607, 606, [111, 111], True))
        self.assertEqual(hr["gone"], [["PEZc4", 2, "JA-SI", "]JA-SI["]])
        self.assertEqual(hr["added"], [])
        self.assertEqual(hr["changed"], [["PEZc4", 0, "A-JA", "]A-JA[", "JA-SI", "]JA-SI["]])
        self.assertTrue(hr["as_recorded"] and hr["edge_as_recorded"] and hr["inner_losses_as_recorded"])
        self.assertEqual(hr["class_gone"], [])
        self.assertEqual(json.loads(json.dumps(hr)), self.data["step_h"])
        self.assertEqual(self.layer["PE1"]["transliteratedWords"][11], "E-KA[")       # PE 1's row stands

    def test_annotations(self):
        m = self.mod
        moves = m.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(sorted(moves["records"]), NAMED)
        self.assertEqual(sorted(m._named()), NAMED)
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])
        self.assertEqual(sorted(m.FLAGS_REPLACED), ["CRZg3", "PE2", "PEZg5", "PHWy42", "SAMWe4"])
        # the two flags that said of CMS XI, or of CMS, that it is not held (the second review's find): the old
        # texts are R737's and R740's own, and the new ones say what is held and what CMS XI no. 311 has
        cr_old, cr_new = m.FLAGS_REPLACED["CRZg3"][0]
        sam_old, sam_new = m.FLAGS_REPLACED["SAMWe4"][0]
        self.assertEqual((cr_old, sam_old), (self.r710.r737.FLAGS["CRZg3"][0], self.r710.r740.FLAGS["SAMWe4"][0]))
        self.assertTrue(cr_old.endswith("Not in GORILA (V 128); CMS XI is not held"))
        self.assertTrue(cr_new.startswith(cr_old[:-len("; CMS XI is not held")] + ". R743: CMS XI is now held and was "
                                          "read for this record. Its no. 311 (326, signed M. A. V. Gill)"))
        # the entry gives no provenance, and the record's site, 'Crete', is not changed
        self.assertIn("of unknown provenance, acquired in 1865 from the Ross collection ('Unbek. Herkunft', '1865 aus "
                      "der Slg. Ross erworben'): the entry does not name Crete, the record's site", cr_new)
        self.assertEqual(sorted(r for r in self.layer if self.layer[r].get("site") == "Crete"),
                         ["CR(?)Zf1", "CRZf5", "CRZg3", "CRZg4"])
        self.assertIn("'a) Ornament. Ein Punkt und viele sich kreuzende Linien.' and 'b) Linienmotive. Drei parallele "
                      "Linien werden von zwei anderen Linien gekreuzt. Mehrere kleinere Linien und ein Zickzack.'; it "
                      "names no script and reads no sign", cr_new)
        # the volume's second place, its introduction, with the print's number and the lead's reading of it
        self.assertIn("'Die mehr oder weniger unregelmäßigen Linien auf den beiden Seiten des Kalkstein-Amygdaloids "
                      "Nr. 331 erscheinen für die angenommene Entstehungszeit (SM I?) nicht charakteristisch' (XXII)",
                      cr_new)
        self.assertIn("The print's 331 is, on the lead's reading, a misprint for 311", cr_new)
        self.assertIn("which carry the labels 'XI-311a-1', 'XI-311b-1', 'XI-311a-2' and 'XI-311b-2', are four of the "
                      "six pictures that the entry prints for this number", cr_new)
        self.assertIn("and, if its 331 is 311, finds them uncharacteristic of the date that it assumes for the seal",
                      cr_new)                                  # the closing sentence keeps the reading's condition
        self.assertTrue(cr_new.endswith("(the lead's decision of 2026-12-11: the flag's text alone; no field of the "
                                        "record changes)"))
        self.assertEqual(sam_new, sam_old.replace(
            "; CMS is not held.", "; CMS V Suppl. 3,2 is not held (R743: the flag said 'CMS is not held'; CMS XI and "
            "XII are held since R743, and not this volume)."))
        # the two volumes that the flag names as held are the round's pinned ones
        self.assertEqual(sorted(p.split("/")[0] for p in m.SOURCE_PINS if p.startswith("cms_")), ["cms_xi", "cms_xii"])
        self.assertEqual(sorted(p.split("/")[0] for p in m.SOURCE_PINS), ["cms_xi", "cms_xii", "platon_kretchron_1957"])
        for rid in ("CRZg3", "SAMWe4"):                               # no field and no token of either record moves
            self.assertEqual(content(self.layer[rid]), content(self.pre[rid]), rid)
        for rid, ((old, new),) in m.FLAGS_REPLACED.items():
            self.assertEqual(ann(self.pre, rid, "flags").count(old), 1, rid)
            at = ann(self.pre, rid, "flags").index(old)
            self.assertEqual(ann(self.layer, rid, "flags")[at], new, rid)             # in place
            self.assertEqual(m._kind(old), m._kind(new), rid)
        r742 = self.r710.r742
        self.assertEqual(m.FLAGS_REPLACED["PE2"][0][0], r742.FLAGS_REPLACED["PE2"][0][1])
        self.assertEqual(m.FLAGS_REPLACED["PEZg5"][0][0], r742.FLAGS_REPLACED["PEZg5"][0][1])
        self.assertEqual(m.FLAGS_REPLACED["PHWy42"][0][0], r742.FLAGS["PHWy42"][0])
        self.assertIn("11 of the 26 records whose own name has Zg", m.FLAGS_REPLACED["PEZg5"][0][1])
        pe2 = m.FLAGS_REPLACED["PE2"][0][1]
        self.assertIn("(R729's open variant) (decision Q4 A). R743: the first edition", pe2)   # R734's close stands
        self.assertIn("'RU-PI-[ .... ]-*305-MI', four points between the brackets", pe2)
        ph_old, ph_new = m.FLAGS_REPLACED["PHWy42"][0]
        self.assertTrue(ph_new.endswith(r742._STRIKE) and len(ph_new) > len(ph_old))   # R742's flag, one passage more
        self.assertIn("Another document of the class Wy, PK Wy 22, the record PKZg22, has 'Clay object' since step "
                      "G12 (R743-05)", ph_new)
        kinds = {}
        for rid, fl in m.FLAGS.items():
            self.assertEqual(ann(self.layer, rid, "flags")[-len(fl):], fl, rid)
            for f in fl:
                kinds[m._kind(f)] = kinds.get(m._kind(f), 0) + 1
                self.assertTrue(f.endswith(m._STRIKE), rid)
        self.assertEqual(kinds, {"site_changed": 2, "support_changed": 1, "concordance_uncertain_resolved": 2,
                                 "context_kept_empty": 6})
        # a flag of a kind '_resolved' stands directly after the older flag that it marks, which is unchanged; it
        # says 'the layer before R743' where step G12 changes the record and 'the state' where it does not
        self.assertEqual(m.RESOLVED_DESCRIBES, {"PKZg22": "the layer", "PKZb24": "the state"})
        for rid, older in m.RESOLVED_FLAG_OF.items():
            kinds_now = [m._kind(f) for f in ann(self.layer, rid, "flags")]
            at = kinds_now.index(older + "_resolved")
            self.assertEqual(kinds_now[at - 1], older, rid)
            self.assertEqual(ann(self.layer, rid, "flags")[:at], ann(self.pre, rid, "flags"), rid)
            self.assertIn(f"{older} flag above describes {m.RESOLVED_DESCRIBES[rid]} before R743",
                          ann(self.layer, rid, "flags")[at])
            self.assertEqual(content(self.layer[rid]) != content(self.pre[rid]),
                             m.RESOLVED_DESCRIBES[rid] == "the layer", rid)
        self.assertEqual([m._kind(f) for f in ann(self.layer, "PKZg22", "flags")],
                         ["concordance_uncertain", "concordance_uncertain_resolved", "support_changed",
                          "context_kept_empty"])
        # the six contexts examined and left empty: the flag is the record's last, the context is empty, and no
        # row of step G12 touches a context
        self.assertEqual(m.CONTEXT_KEPT_EMPTY, ("ANZb1", "INZb1", "PE1", "PE2", "PKZb24", "PKZg22"))
        self.assertEqual([m._kind(f) for f in ann(self.layer, "PKZb24", "flags")],
                         ["concordance_uncertain", "concordance_uncertain_resolved", "context_kept_empty"])
        for rid in m.CONTEXT_KEPT_EMPTY:
            self.assertEqual((self.layer[rid].get("context"), self.base[rid].get("context")), ("", ""), rid)
            self.assertEqual(m._kind(ann(self.layer, rid, "flags")[-1]), "context_kept_empty", rid)
        self.assertEqual(sorted(rid for rid in self.layer for f in ann(self.layer, rid, "flags")
                                if m._kind(f) == "context_kept_empty"), sorted(m.CONTEXT_KEPT_EMPTY))
        self.assertEqual(sorted(r for r in self.layer if self.layer[r].get("context") != self.pre[r].get("context")),
                         [])
        # R742 said the like inside other flags: a census by the kind does not find those three
        self.assertEqual(sorted(rid for rid in self.pre for f in ann(self.pre, rid, "flags")
                                if "context stays empty" in f), sorted(m.CONTEXT_KEPT_EMPTY_R742))
        self.assertEqual(self.data["context_kept_empty_r742"],
                         {"table": list(m.CONTEXT_KEPT_EMPTY_R742), "census": sorted(m.CONTEXT_KEPT_EMPTY_R742)})
        # the values that the flags of AN Zb 1 and IN Zb 1 name are the field's, and it has none for their dates
        values = m.new_facts(self.layer)["context_values"]
        an, inz = m.FLAGS["ANZb1"][1], m.FLAGS["INZb1"][1]
        self.assertIn("the field has MMII, MMIII, MMIIIA and MMIIIB, and no value for 'MM IIB-IIIA'", an)
        self.assertIn("the field has MMIII, MMIIIA, MMIIIB, LMI, LMIA and LMIB, and no value for the Neopalatial "
                      "period as a whole", inz)
        self.assertEqual([v for v in values if v.startswith("MMII")], ["MMII", "MMIII", "MMIIIA", "MMIIIB"])
        self.assertEqual([v for v in values if v.startswith(("MMIII", "LMI")) and v != "LMIIIA"],
                         ["LMI", "LMIA", "LMIB", "MMIII", "MMIIIA", "MMIIIB"])
        self.assertFalse(any("-" in v or "neopal" in v.lower() for v in values))
        # the rule that the five flags state: the layer's own context rows are step G11's three, and R742's flags
        # have the words that R743 quotes of them (MA Zb 15's date of the piece; KY Zg 1's later end of a span)
        rows = sorted((r[0], r[1], r[5]) for r in self.log.rows if r[2] == "context_metadata")
        self.assertEqual(rows, [("MAZb15", "G11", "MMIII"), ("PEWy5", "G11", "LMIB"), ("PEZg6", "G11", "MMIII")])
        self.assertTrue(m._VALUE_RULE.startswith(
            "The layer has written a context where a source gives, without reserve and in a value of the field, the "
            "date of the find context (step G11's PE Zg 6 and PE Wy 5) or of the piece by its find place (MA Zb 15"))
        for rid in ("ANZb1", "INZb1", "PE1", "PE2", "PKZb24"):       # the five whose source gives some date
            self.assertIn(m._VALUE_RULE + "Here ", ann(self.layer, rid, "flags")[-1], rid)
        self.assertIn("in no context that dates it", ann(self.layer, "PKZg22", "flags")[-1])
        self.assertNotIn(m._VALUE_RULE, ann(self.layer, "PKZg22", "flags")[-1])     # a surface find without a date
        self.assertTrue(any("The date rests on the sherd and the sounding, not on a stratum" in f
                            for f in ann(self.layer, "MAZb15", "flags")))
        self.assertIn("'rests on the sherd and the sounding, not on a stratum'", m._VALUE_RULE)
        ky = "".join(ann(self.layer, "KYZg1", "flags"))
        self.assertIn("The context, LMIA, is the site's and stays (Younger: MM IIIB-LM IA)", ky)
        self.assertIn("MM IIIB-LM IA context", ky)
        self.assertEqual(self.layer["KYZg1"]["context"], "LMIA")
        # the site's convention for a context across two periods, as the three flags name it: the later value
        pk = ann(self.layer, "PKZb24", "flags")[-1]
        for flag in (an, inz, pk):
            self.assertIn(m._LATER_VALUE, flag)
            self.assertIn(m._CLASS_QUESTION + ". " + m._STRIKE, flag)
        self.assertIn("(KY Zg 1: LMIA for his 'MM IIIB-LM IA context'; IO Za 7: LMI for 'MM III-LM I context')",
                      m._LATER_VALUE)
        self.assertEqual([self.layer[r]["context"] for r in ("KYZg1", "IOZa7", "IOZa8", "IOZa12")],
                         ["LMIA", "LMI", "LMI", "LMI"])
        self.assertIn("the field has LMIIIA and no value for LM II or for the two together", pk)
        self.assertIn("LMIIIA", values)
        self.assertNotIn("LMII", values)
        self.assertIn("By that convention the field would be LMIIIA. No value is written in this round", pk)
        self.assertIn("By that convention the finds of the rooms would be MMIIIA. No value is written", an)
        self.assertIn("would be LMI. No value is written in this round", inz)
        self.assertEqual(self.layer["PKZb24"]["context"], "")
        (pe2_old, pe2_new) = ann(self.layer, "PE2", "open_variants")
        (pe2_pre,) = ann(self.pre, "PE2", "open_variants")
        self.assertNotIn("note", pe2_pre)
        self.assertEqual(pe2_old["note"], m.VARIANT_NOTES["PE2"][0][1])
        self.assertEqual({k: v for k, v in pe2_old.items() if k != "note"}, pe2_pre)
        self.assertEqual((pe2_new["locus"], pe2_new["status"]), ("line .2 (token 5)", "OPEN_EDITION_VS_YOUNGER"))
        with self.assertRaises(AssertionError):                       # the note is appended once
            m._noted("PE2", ann(self.layer, "PE2", "open_variants"))
        # PE Wy 5: R742's sentence stands and R743's note follows it; the variant's other fields are R742's
        (wy_pre,), (wy,) = ann(self.pre, "PEWy5", "open_variants"), ann(self.layer, "PEWy5", "open_variants")
        self.assertEqual({k: v for k, v in wy.items() if k != "note"}, {k: v for k, v in wy_pre.items() if k != "note"})
        self.assertTrue(wy_pre["note"].endswith(KEPT_AND_MARKED[2]))
        self.assertEqual(wy["note"], wy_pre["note"] + ". " + m.VARIANT_NOTES["PEWy5"][0][1])
        self.assertTrue(m.VARIANT_NOTES["PEWy5"][0][1].startswith("R743: the last sentence above is too broad."))
        self.assertEqual(wy["status"], "OPEN_CONVENTION")                # the variant stays open
        # CR Zg 3: R737's variant keeps its fields, its source's sentence with them, and gains R743's note
        (cr_pre,), (cr,) = ann(self.pre, "CRZg3", "open_variants"), ann(self.layer, "CRZg3", "open_variants")
        self.assertNotIn("note", cr_pre)
        self.assertEqual({k: v for k, v in cr.items() if k != "note"}, cr_pre)
        self.assertIn(KEPT_AND_MARKED[3], cr["source"])
        self.assertEqual(cr["note"], m.VARIANT_NOTES["CRZg3"][0][1])
        self.assertTrue(cr["note"].startswith("R743: this variant's source says 'CMS XI is not held'; that is "
                                              "overtaken."))
        self.assertEqual(cr["status"], "OPEN_EDITION")
        self.assertEqual(sorted(m.VARIANT_NOTES), ["CRZg3", "PE2", "PEWy5"])
        # the six that R729 settled by rows of earlier steps, which R743's note names
        r729_own = sorted(rid for rid in self.pre for x in ann(self.pre, rid, "resolved_variants")
                          if x["resolution"]["round"] == "R729")
        self.assertEqual(r729_own, ["HT107", "HT127b", "HT131b", "HT67", "HT94b", "TY2"])
        self.assertTrue(all(x["resolution"]["step"] in ("A", "E") for rid in r729_own
                            for x in ann(self.pre, rid, "resolved_variants")))
        self.assertTrue(all(x["resolution"]["reads"].startswith(("alternative", "superseded")) for rid in self.layer
                            for x in ann(self.layer, rid, "resolved_variants")))   # none settles for its baseline
        new = {rid: [(v["locus"], v["status"]) for v in ann(self.layer, rid, "open_variants")
                     if v["source"].startswith("R743:")] for rid in m.OPEN_VARIANTS}
        self.assertEqual(new, {"PE1": [("lines .1-.2 (after tokens 0 and 1)", "OPEN_EDITION_VS_YOUNGER")],
                               "PE2": [("line .2 (token 5)", "OPEN_EDITION_VS_YOUNGER")],
                               "PEZb3": [("line .1 (between tokens 0 and 1)", "OPEN_EDITION_VS_YOUNGER")],
                               "PEZc4": [("token 0", "OPEN_EDITION")],
                               "PKZg22": [("token 0", "OPEN_EDITION_VS_YOUNGER")]})
        self.assertEqual(self.layer["PKZg22"]["transliteratedWords"], ["VIN"])        # the token does not change
        self.assertFalse(any("chain" in f for fl in m.FLAGS.values() for f in fl))

    def _inherited(self):
        v = {rid: copy.deepcopy(rec["r710"]["open_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("open_variants")}
        r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("resolved_variants")}
        f = {rid: list(rec["r710"]["flags"]) for rid, rec in self.pre.items() if rec.get("r710", {}).get("flags")}
        return v, r, f

    def test_the_pass_reproduces_and_its_guards_raise(self):
        dec = self.r710.r654d.DECISIONS
        v, r, f = self._inherited()
        out = self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
        for i, key in enumerate(("open_variants", "resolved_variants", "flags")):
            self.assertEqual(out[i], {rid: rec["r710"][key] for rid, rec in self.layer.items()
                                      if key in rec.get("r710", {})}, key)
        self.assertEqual((v, r, f), self._inherited())

        def raises(text, layer=None, variants=None, flags=None, rows=None):
            with self.assertRaises(AssertionError) as cm:
                self.mod.annotate(layer or self.layer, variants or v, r, flags or f,
                                  rows if rows is not None else self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn(text, str(cm.exception))
        for n, change in ((0, lambda fl: fl["PEZg5"].clear()), (2, lambda fl: fl["PEZg5"].append(fl["PEZg5"][0]))):
            flags = copy.deepcopy(f)
            change(flags)
            raises(f"R743 PEZg5: the flag to replace occurs {n} times among the inherited flags", flags=flags)
        gone = copy.deepcopy(v)
        del gone["PE1"]                                               # the variant to resolve is not open
        raises("R743 PE1: the variant to resolve is not open exactly once (0)", variants=gone)
        moved = copy.deepcopy(self.layer)
        moved["PE1"]["transliteratedWords"][0:2] = ["U-KA-RE-A-SE-SI-NA"]             # R729's 'layer' entry fails
        raises("R743: inherited 'layer' entries fail on the new layer", layer=moved)
        rows = [x for x in self.log.rows if not (x[0] == "PE1" and x[1] == "F")]
        raises("R743: inherited 'layer' entries fail on the new layer", rows=rows)   # ... and without step F's row
        glossed = copy.deepcopy(self.layer)
        glossed["PE1"]["translatedWords"][0] = "x"                    # the reading with its glosses
        raises("R743's reading does not occur once with its glosses", layer=glossed)
        noted = copy.deepcopy(v)
        noted["PE2"][0]["note"] = "R743: x"                          # the note is not appended twice
        raises("the open variant at whole surviving sequence to note is not there once, unnoted", variants=noted)
        gone = copy.deepcopy(v)
        del gone["PEWy5"]                                             # the variant to note is not there
        raises("R743 PEWy5: the open variant at tokens 0-1 to note is not there once, unnoted", variants=gone)
        flags = copy.deepcopy(f)
        flags["PKZb24"].append("younger_later_text: planted")         # the older flag is no longer the last one
        raises("R743 PKZb24: the record's last inherited flag is not the concordance_uncertain flag", flags=flags)
        dated = copy.deepcopy(self.layer)
        dated["PE1"]["context"] = "LMIB"                              # a context said to be empty
        raises("R743 PE1: the context said to be empty is 'LMIB'", layer=dated)

    def test_the_tables(self):
        m = self.mod
        m._check_tables()
        self.assertEqual(m.G12_CHANGES, ("R743-01", "R743-02", "R743-03", "R743-04", "R743-05"))
        self.assertEqual(sorted(m._named()), NAMED)
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                  # every record a note names is a record

        def raises(change, undo, text=None):
            change()
            try:
                with self.assertRaises(AssertionError) as cm:
                    m._check_tables()
            finally:
                undo()
            if text is not None:                                 # the guard that is meant, by its message
                self.assertIn(text, str(cm.exception))
        saved = list(m.FLAGS["ANZb1"])
        raises(lambda: m.FLAGS.update(ANZb1=["support_changed: " + saved[0].split(": ", 1)[1]]),
               lambda: m.FLAGS.update(ANZb1=saved))                      # a flag of another kind than its field
        raises(lambda: m.FLAGS.update(ANZb1=saved + saved), lambda: m.FLAGS.update(ANZb1=saved))     # two for one
        spec = m.TEXT["PKZg22"]
        saved_meta = spec["metadata"]
        raises(lambda: spec.update(metadata=[("site_metadata",) + saved_meta[0][1:]]),
               lambda: spec.update(metadata=saved_meta))                 # the kind is the field's
        res = m.RESOLVED_VARIANTS["PE1"][0]
        saved_rows = res["rows"]
        raises(lambda: res.update(rows=[]), lambda: res.update(rows=saved_rows))      # a resolution names its rows
        raises(lambda: res.update(rows=[["G12"] + saved_rows[0][1:]]),                # ... of an earlier step
               lambda: res.update(rows=saved_rows))
        note = m.NOTES["step G12 (R743)"]
        saved_rec = list(note["records"])
        raises(lambda: note.update(records=saved_rec[::-1]), lambda: note.update(records=saved_rec))
        saved_approx = m.APPROX["TRYZb1"]
        raises(lambda: m.APPROX.update(TRYZb1=saved_approx[:4] + (True,) + saved_approx[5:]),
               lambda: m.APPROX.update(TRYZb1=saved_approx))             # step G12 changes PE Zc 4 alone
        saved_pk = list(m.FLAGS["PKZb24"])
        raises(lambda: m.FLAGS.update(PKZb24=[saved_pk[0].replace("flag above describes", "flag describes"),
                                              saved_pk[1]]),
               lambda: m.FLAGS.update(PKZb24=saved_pk),                  # a '_resolved' flag names the older flag
               "comes first among the record's new flags and names the older flag that it follows")
        saved_pkz = list(m.FLAGS["PKZg22"])
        raises(lambda: m.FLAGS.update(PKZg22=saved_pkz[::-1]),           # ... and comes first among the new flags
               lambda: m.FLAGS.update(PKZg22=saved_pkz),
               "comes first among the record's new flags and names the older flag that it follows")
        raises(lambda: m.FLAGS.update(PKZg22=[saved_pkz[0], saved_pkz[2], saved_pkz[1]]),
               lambda: m.FLAGS.update(PKZg22=saved_pkz),                 # context_kept_empty is the last new flag
               "the flag context_kept_empty is the last of the record's new flags")
        raises(lambda: m.FLAGS.update(ANZb1=saved[::-1]), lambda: m.FLAGS.update(ANZb1=saved))
        saved_desc = dict(m.RESOLVED_DESCRIBES)                          # 'the layer' only where the record changes:
        raises(lambda: m.RESOLVED_DESCRIBES.update(PKZb24="the layer"),  # the table alone no longer fits the flag ...
               lambda: m.RESOLVED_DESCRIBES.update(saved_desc),
               "comes first among the record's new flags and names the older flag that it follows")

        def plant_both():                                                # ... and with the flag's words changed too
            m.RESOLVED_DESCRIBES.update(PKZb24="the layer")              # the guard that is meant is reached
            m.FLAGS.update(PKZb24=[saved_pk[0].replace("flag above describes the state before R743",
                                                       "flag above describes the layer before R743"), saved_pk[1]])

        def unplant_both():
            m.RESOLVED_DESCRIBES.update(saved_desc)
            m.FLAGS.update(PKZb24=saved_pk)
        self.assertIn("flag above describes the state before R743", saved_pk[0])
        raises(plant_both, unplant_both, "'the layer before R743' is said where step G12 changes the record")
        saved_kept = m.CONTEXT_KEPT_EMPTY
        raises(lambda: setattr(m, "CONTEXT_KEPT_EMPTY", ("PE1", "PE2")),  # every flag of the kind is in the table
               lambda: setattr(m, "CONTEXT_KEPT_EMPTY", saved_kept))
        m._check_tables()

    def test_the_new_values_and_the_counts(self):
        m = self.mod
        facts = m.new_facts(self.layer)
        self.assertEqual(facts, m.NEW_FACTS)
        self.assertEqual(json.loads(json.dumps(facts)), self.data["facts"]["r743"])
        before = m.new_facts(self.pre)
        self.assertEqual({k: before[k] for k in m.PRE_FACTS}, m.PRE_FACTS)
        self.assertEqual((before["anemospilia"], before["inatos"], len(before["clay_object"])), ([], [], 7))
        self.assertEqual((before["arkhalkhori_named_arkh"], facts["arkhalkhori_named_arkh"]), (12, 12))
        self.assertIn("the layer's twelve records named ARKH, the site's 'Arkhalkhori'", m.FLAGS["ANZb1"][0])
        self.assertEqual(sum(1 for r in self.layer if self.layer[r].get("site") == "Arkhalkhori"), 15)
        voc, voc_pre = m.vocabulary(self.layer), m.vocabulary(self.pre)
        self.assertEqual((voc["support"]["Clay object"], voc["support"]["Stone object"], voc["site"]["Anemospilia"],
                          voc["site"]["Inatos"]), (8, 11, 1, 1))
        self.assertEqual((voc_pre["support"]["Clay object"], voc_pre["support"]["Stone object"], voc_pre["site"][""]),
                         (7, 12, 2))
        self.assertNotIn("", voc["site"])                                # no record without a site
        zs = m.zg_stone(self.layer)
        self.assertTrue(zs["holds"])
        self.assertEqual(zs["read_on_an_edition"], ["CRZg3", "CRZg4", "HSZg1", "KNZg<21>", "SIZg1"])
        self.assertFalse(m.zg_stone(self.pre)["holds"])                  # R742's layer has PK Zg 22 among them
        wc = self.r710.r735.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([591, 593], [848, 850]), name)
            self.assertEqual((wc[name]["types_gained"], wc[name]["types_lost"]),
                             (["A-KA-RA", "KI-TA-NA-SI-JA-SE"], []), name)
        self.assertEqual(json.loads(json.dumps(wc)), self.data["word_census"])
        # no lost-sign token moves: 96 tokens in 76 records on both layers (R735's census)
        ls_pre, ls = self.r710.r735.lost_sign_census(self.pre), self.r710.r735.lost_sign_census(self.layer)
        self.assertEqual(((ls_pre["tokens"], ls_pre["records"]), (ls["tokens"], ls["records"])), ((96, 76), (96, 76)))
        self.assertEqual(ls_pre["by_position"], ls["by_position"])
        self.assertEqual(json.loads(json.dumps({"r742": ls_pre, "r743": ls}, ensure_ascii=False)),
                         self.data["lost_signs"])
        # the kinds' totals that the documents state: site_changed five, support_changed eleven
        by_kind = {}
        for rid in self.layer:
            for f in ann(self.layer, rid, "flags"):
                by_kind[m._kind(f)] = by_kind.get(m._kind(f), 0) + 1
        self.assertEqual((by_kind["site_changed"], by_kind["support_changed"], by_kind["context_kept_empty"],
                          by_kind["concordance_uncertain_resolved"], sum(by_kind.values()), len(by_kind)),
                         (5, 11, 6, 2, 102, 26))

    def test_the_like_places(self):
        """The places like PE 1's: open variants of the status OPEN_EDITION_VS_YOUNGER in which an edition has a word
        divider that Younger and the record's token lists lack. Sixteen records with seventeen such variants on
        R742's layer, the table's; R743 adds PE 1 and PE Zb 3. In four of the sixteen the variant says that the
        record's transcription has the divider, and those four are the ones whose transcription holds more divider
        glyphs than the token list; HT Wc 3017 holds a like variant of another status. Planted variants: the census
        takes an edition's divider and leaves Younger's."""
        m = self.mod
        before, after = m.like_places(self.pre), m.like_places(self.layer)
        self.assertEqual(before["records"], m.LIKE_PLACES)
        self.assertEqual((len(before["records"]), before["variants"], before["records"]["HT25b"]), (16, 17, 2))
        self.assertEqual((sorted(set(after["records"]) - set(before["records"])),
                          sorted(set(before["records"]) - set(after["records"])), after["variants"]),
                         (["PE1", "PEZb3"], [], 19))
        self.assertIn("KH97a", before["records"])
        self.assertEqual(before["in_transcription"], m.LIKE_IN_TRANSCRIPTION)
        more = sorted(rid for rid in before["records"]
                      if self.pre[rid]["transcription"].count(DIV) > self.pre[rid]["words"].count(DIV))
        self.assertEqual(more, m.LIKE_IN_TRANSCRIPTION)            # the four, counted on the records themselves
        self.assertEqual((before["other_status"], after["other_status"]), (m.LIKE_OTHER_STATUS, m.LIKE_OTHER_STATUS))
        self.assertEqual(m.LIKE_OTHER_STATUS, {"HTWc3017": "OPEN_EDITION"})
        self.assertEqual(self.data["like_places_check"], {"r742": before, "r743": after})
        self.assertIn("sixteen records hold an open variant in which an edition has a divider that Younger lacks, KH "
                      "97a among them", m.DECISIONS["what the step changes and what it leaves"])
        note = m.NOTES["the first edition against Younger (R743)"]["note"]
        self.assertIn("seventeen such variants, HT 25b having two", note)
        self.assertIn("(KH 88, KN 32b, MA 1a, MA 1b); HT Wc 3017 holds a like variant of the status OPEN_EDITION",
                      note)

        def rec(source, baseline="no divider", alternative="word divider (U+10101) after X",
                status="OPEN_EDITION_VS_YOUNGER"):
            return {"r710": {"open_variants": [{"locus": "x", "baseline": baseline, "alternative": alternative,
                                                "status": status, "source": source}]}}
        planted = {"A1": rec("R731: GORILA I 1 against Younger"), "A2": rec("R731: Younger (A 2) against GORILA"),
                   "A3": rec("R732: GORILA", baseline="X | DIVIDER", alternative="no divider"),
                   "A4": rec("R731: GORILA", status="OPEN_EDITION"), "A5": {},
                   "A6": rec("R731: GORILA (the transcription has it)")}
        planted["A1"]["r710"]["open_variants"] *= 2                # two such variants on one record
        self.assertEqual(m.like_places(planted), {"records": {"A1": 2, "A6": 1}, "variants": 3,
                                                  "in_transcription": ["A6"], "other_status": {"A4": "OPEN_EDITION"}})

    def test_the_replaced_sentences_are_gone_and_the_kept_ones_marked(self):
        """Every flag, open and resolved variant (with its resolution and note) of the layer and every row of step
        G12 is free of the sentences that R743's tables replace (STALE: literals, so the test finds these and no
        other); the rows of earlier steps speak as of their step and are not scanned. Four sentences of the layer
        before R743 stand by design, each marked: R729's note on the variant that R743 resolves (the resolution says
        that it describes the state before R743), R742's words in PK Zg 22's older flag, which the flag of the kind
        '_resolved' follows, R742's sentence on PE Wy 5's variant, which R743's note after it calls too broad, and
        R737's sentence in the source of CR Zg 3's variant, which R743's note calls overtaken. And a sweep by the
        nine names of HELD_IN_R743 (not by GORILA IV and V or Karnava 2005, which the round holds too: PH 9b's
        'GORILA V 314 was not read' stands, of a page that the round did not read): no string of the layer says of
        one of the nine that it is not held, not read or not consulted, but for the places that are marked or that
        quote such a sentence (not_there_hits(), pinned on both layers; it returns each record, name and wording
        once, so that on R742's layer CR Zg 3's two sentences, which have the same words, are one of its five
        tuples: the sentences on CMS at CR Zg 3 and SAM We 4 that the round's second review found, PE 2's flag,
        which R743 replaces, R729's note on PE 1, which the resolution marks, and PE Ws's flag, which quotes R731's
        'first edition not consulted')."""
        hits = [(rid, s) for rid, rec in self.layer.items() for x in strings(rec.get("r710") or {})
                for s in STALE if s in x]
        hits += [(r[0], r[1], s) for r in self.log.rows if r[1] == "G12" for s in STALE if s in "\t".join(map(str, r))]
        self.assertEqual(hits, [])
        on_pre = [s for s in STALE if any(s in x for rec in self.pre.values() for x in strings(rec.get("r710") or {}))]
        self.assertEqual(sorted(on_pre), sorted(STALE))                  # the scan finds each on R742's layer
        kept = {s: sorted({rid for rid, rec in self.layer.items() for x in strings(rec.get("r710") or {}) if s in x})
                for s in KEPT_AND_MARKED}
        self.assertEqual(kept, {KEPT_AND_MARKED[0]: ["PE1"], KEPT_AND_MARKED[1]: ["PKZg22"],
                                KEPT_AND_MARKED[2]: ["PEWy5"], KEPT_AND_MARKED[3]: ["CRZg3"]})
        (cr,) = ann(self.layer, "CRZg3", "open_variants")
        self.assertIn(KEPT_AND_MARKED[3], cr["source"])                  # R737's sentence, in the variant's source
        self.assertIn("this variant's source says 'CMS XI is not held'; that is overtaken", cr["note"])
        self.assertFalse(any("CMS XI is not held" in f for f in ann(self.layer, "CRZg3", "flags")))
        # the sweep by name, on R742's layer and on the new one
        self.assertEqual([(rid, name) for rid, name, _ in not_there_hits(self.pre)],
                         [("CRZg3", "CMS XI"), ("PE1", "Tsipopoulou"), ("PE2", "Tsipopoulou"),
                          ("PEWs", "first edition of the Petras"), ("SAMWe4", "CMS is")])
        self.assertEqual(not_there_hits(self.layer), [
            ("CRZg3", "CMS XI", "CMS XI is not held"),                   # R737's sentence, marked by R743's note
            ("CRZg3", "CMS XI", "CMS XI is not held'"),                  # ... and the note's quotation of it
            ("PE1", "Tsipopoulou", "Tsipopoulou & Hallager 1996, 25-30) has not been consulted, so the variant stays "
                                   "open"),                              # R729's note, marked by the resolution
            ("PEWs", "first edition of the Petras", "first edition of the Petras inscriptions does not have it, and "
             "R731's 'first edition not consulted', on this record's variant, supposes one that is not known"),
            ("SAMWe4", "CMS is", "CMS is not held'")])                   # the new flag's quotation of the old one
        planted = {"X1": {"r710": {"flags": ["x: see CMS XII no. 96, which is not held. Platon 1957 is read"]}},
                   "X2": {"r710": {"flags": ["x: Platon 1957 was read; Hallager 1996 is not held"]}}}   # another's
        self.assertEqual(not_there_hits(planted), [("X1", "CMS XII", "CMS XII no. 96, which is not held")])
        planted["X1"]["r710"]["flags"] = ["x: CMS XII (no. 96) is not at hand"]
        self.assertEqual(not_there_hits(planted), [("X1", "CMS XII", "CMS XII (no. 96) is not at hand")])
        (wy,) = ann(self.layer, "PEWy5", "open_variants")
        self.assertIn(KEPT_AND_MARKED[2] + ". R743: the last sentence above is too broad.", wy["note"])
        (res,) = ann(self.layer, "PE1", "resolved_variants")
        self.assertIn(KEPT_AND_MARKED[0], res["layer"]["note"])           # in the resolved variant's 'layer' note
        self.assertIn("describes the state before R743", res["resolution"]["ref"])
        self.assertFalse(any(KEPT_AND_MARKED[0] in x for v in ann(self.layer, "PE1", "open_variants")
                             for x in strings(v)))
        pk = ann(self.layer, "PKZg22", "flags")
        self.assertIn(KEPT_AND_MARKED[1], pk[0])                          # R742's flag, unchanged
        self.assertEqual(pk[0], ann(self.pre, "PKZg22", "flags")[0])
        self.assertIn("flag above describes the layer before R743", pk[1])

    def test_the_sites_convention_for_a_context_across_two_periods(self):
        """span_contexts(): planted files show what the census takes (two period names before the word
        'context' in the heading) and how it sorts the records; where the site's copy of Younger's commentary is
        on the machine, the census of the layer is the table's: 25 records, 22 with the later value."""
        import tempfile
        m = self.mod
        heads = {"X1": "<dt><b>X 1</b> (GORILA IV: 1), cup (room I, MM IIIB-LM IA context)</dt><dd>MM I-II</dd>",
                 "X2": "<dt><b>X 2</b> sherd (MM I-III context)</dt>", "X3": "<dt><b>X 3</b> (LM IB context)</dt>",
                 "X4": "<dt><b>X 4</b> plaque (MH III-LH I context)</dt>",
                 "X<5>": "<dt><b>X 5</b> (S.1; LM II/III A1-IIIA 1-2 context), seal, most likely MM II</dt>",
                 "X6": "<dt><b>X 6</b> ring (MM III/LM I context)</dt>", "X7": "<dt><b>X 7</b> no date</dt>",
                 "X9": "<dt><b>X 9</b> handle (well, LM II-III A1 context)</dt>"}
        planted = {"X1": {"context": "LMIA"}, "X2": {"context": "MMIII"}, "X3": {"context": "LMIB"},
                   "X4": {"context": ""}, "X<5>": {"context": "MMII"}, "X6": {"context": "LMI"}, "X7": {},
                   "X8": {"context": "LMIA"}, "X9": {"context": "LMIIIA"}}
        with tempfile.TemporaryDirectory() as d:
            for key, text in heads.items():
                name = "".join(c if c.isalnum() else f"_{ord(c):x}_" for c in key) + ".html"
                (Path(d) / name).write_text(text, encoding="utf-8")
            self.assertEqual(m.span_contexts(planted, d),
                             {"later": ["X1", "X2", "X6", "X9"], "empty": ["X4"], "other": {"X<5>": "MMII"}})
            self.assertIsNone(m.span_contexts(planted, Path(d) / "absent"))
        self.assertEqual((len(m.SPAN_CONTEXTS["later"]), m.SPAN_CONTEXTS["empty"], m.SPAN_CONTEXTS["other"]),
                         (22, ["HSZg1"], {"ARMZg1": "MMII", "HTZg163": "LMIB"}))
        for rid in ("KYZg1", "IOZa7", "IOZa8", "IOZa12"):         # the flags' examples are among the 22
            self.assertIn(rid, m.SPAN_CONTEXTS["later"])
        note = m.NOTES["the contexts (R743)"]["note"]
        self.assertIn("25 have such a context in their heading, and 22 of them hold the later value", note)
        for rid, rec_ctx in (("HSZg1", ""), ("HTZg163", "LMIB"), ("ARMZg1", "MMII")):
            self.assertEqual(self.layer[rid]["context"], rec_ctx, rid)
        self.assertEqual(self.data["span_contexts"]["table"], json.loads(json.dumps(m.SPAN_CONTEXTS)))
        # the committed report is written where the copy is, and holds the census (a report written without the
        # copy has null there, and this line fails on it)
        self.assertEqual(self.data["span_contexts"]["census"], json.loads(json.dumps(m.SPAN_CONTEXTS)))
        with self.subTest("the census on this machine"):
            census = m.span_contexts(self.layer)
            if census is None:
                self.skipTest("the site's copy of Younger's commentary (LINA_YOUNGER_COMMENTARY): a local input")
            self.assertEqual(census, m.SPAN_CONTEXTS)

    def test_the_local_inputs_where_present(self):
        m = self.mod
        for name, pins, n in (("the site's papers and pictures (LINA_R742_INPUTS)", m.paper_pins(), 10),
                              ("the round's own downloads (LINA_R743_SOURCES)", m.source_pins(), 3),
                              ("the first edition (LINA_R742_ARTICLE)", m.article_pins(), 1)):
            with self.subTest(name=name):
                if pins is None:
                    self.skipTest(f"{name}: a local input")
                self.assertEqual(len(pins), n)
                self.assertTrue(all(pins.values()), pins)
        self.assertEqual(sorted(m.SOURCE_URLS), sorted(m.SOURCE_PINS))
        self.assertTrue(all(u.startswith("https://web.archive.org/web/") for u in m.SOURCE_URLS.values()))

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["r743_module"],
                         self.mod.text_sha(ROOT / "analysis" / "r743_petras_first_edition_errata.py"))
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["layer"]["sha256"], layer_sha(self.layer))            # R743's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], R743_LAYER)     # (the manifest's: held to a268e57's, above)
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R743_LOG)
        self.assertEqual(self.data["layer"]["changelog_sha256"], self.manifest["outputs"]["changelog.tsv"])
        self.assertTrue(self.data["layer"]["committed"])
        for key in ("decisions", "rules", "text", "resolved_variants", "open_variants", "variant_notes",
                    "flags_replaced", "flags", "h_gone", "h_added", "h_changed", "approx", "zg_stone", "new_facts",
                    "pre_facts", "paper_pins", "source_pins", "source_urls", "article_pins", "notes", "like_places",
                    "like_in_transcription", "like_other_status", "resolved_flag_of", "resolved_describes",
                    "context_kept_empty"):
            self.assertEqual(json.loads(json.dumps(getattr(self.mod, key.upper()), ensure_ascii=False)),
                             self.data[key], key)
        self.assertEqual(self.data["layer_strings"], json.loads(json.dumps(
            self.mod.layer_strings(self.layer, self.log.rows), ensure_ascii=False)))
        self.assertEqual(self.manifest_now["inputs"]["r743_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r743_petras_first_edition_errata.py"))
        r742_report = json.loads((ROOT / "reports" / "r742" / "metadata_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(self.manifest_now["inputs"]["r742_module"],      # R742's module stays as R742 left it
                         r742_report["input_hashes"]["r742_module"])


if __name__ == "__main__":
    unittest.main()
