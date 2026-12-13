"""R742: metadata fields changed or filled on sources read in this round, and seven glosses of broken lone signs:
step G11 as data.
build(with_r742=False) is R741's layer and change log byte for byte; each metadata row asserts its field's old value and
each gloss row its token's glyph and label, and a broken record raises; a wrong list of earlier steps stops the build;
step G11 moves exactly the records of its table, each field as the table gives it, and undoing its rows gives R741's
content back; step H writes the same rows; the inherited annotations are R741's but for the flag texts replaced in
place, and R742's variant and flags are where the tables put them; the annotation pass reproduces the layer and its
guards raise; the new values' counts and the headline numbers of the layer are pinned; the recount of the scripts that
read the field support holds against their code; the round's papers are the pinned files (where LINA_R742_INPUTS holds
them); the report records the module it was made from.

Since R743 the layer has moved on: the tests rebuild R742's layer with build(with_r743=False) and read the manifest's
values as R742 left them from R742_MANIFEST (the manifest committed with R742 at f6ee3ad)."""
import collections
import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r742" / "metadata_errata.json"
R742_COMMIT = "f6ee3add6721b6699a8dbae1671356ccb1e90d0b"         # R742's commit: the manifest as R742 left it
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
R741_LAYER = "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1"
R741_LOG = "193313f3682ae4d4248ec36b635ba93f1725c8df856487bc0d35f14672dc66d8"
R742_LAYER = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"
R742_LOG = "a6db861b3d6d64389dbdfd48a3d08accd03ef89fdc6436c0c3e0ea0ba8883ae7"
R742_MANIFEST = {                       # the manifest's values as R742 left them (R743 moved the layer on)
    "outputs": {"linear_a_current.json": R742_LAYER, "changelog.tsv": R742_LOG},
    "changed_records": 471,
    "corrections": {"A": 69, "B": 6, "B2": 4, "C": 10, "D": 1, "E": 13, "F": 17, "G": 21, "G10": 14, "G11": 22,
                    "G2": 95, "G3": 46, "G4": 200, "G5": 24, "G6": 18, "G7": 2, "G8": 4, "G9": 9, "H": 607, "M": 53,
                    "T": 72},
    "open_variant_records": 158, "open_variants": 209, "resolved_variant_records": 17}
META = {"DRAZg1": {"support": ("Stone object", "Clay object"), "site": ("", "Drama")},
        "LACHZa1": {"site": ("Larani", "Tel Lachish")}, "MAZb15": {"context": ("", "MMIII")},
        "PEWs": {"support": ("Tablet", "Nodule")}, "PEWy5": {"context": ("", "LMIB")},
        "PEZg6": {"support": ("Stone object", "Clay object"), "context": ("", "MMIII")},
        "PHWy42": {"support": ("Tablet", "Nodule")}, "THEZg5": {"support": ("Stone object", "Clay object")},
        "TROZg1": {"support": ("Stone object", "Clay object")}, "TROZg2": {"support": ("Stone object", "Clay object")},
        "KYZg1": {"support": ("Stone object", "Clay object")}, "PETSWc": {"site": ("Petras", "Petsophas")},
        "TYZg1": {"support": ("Stone object", "Clay object")}}
# sentences that earlier texts of step G11 had and that were replaced, and that no string of the layer may still carry
# (the rows of the change
# log of steps before G11 aside: a row speaks as of its step)
STALE = ("PE Ws and PH Wy 42 keep 'Tablet'", "The record's context field is empty", "221-235",
         "which no source held by R741", "is not what the edition says, Michailidou", "without Hallager's query",
         "the supports, sites and contexts that the sources contradict", "All three have clay",
         "the site's site", "holds rooms of Haghia Triada", "take 'Nodule' for a sealing, and",
         "for 19 of the 26 records whose own name has Zg", "16 of the 26 records",
         # replaced later
         "in the second build", "costs one more chain", "which reclassified them", "no list of classes knows",
         "what the sources share", "the sources read in this round say", "on the round's rule", "Minos 27-28",
         "the ten that R741's question 3 named", "recounted from the chain's scripts",
         "its edition and its reading are not established",
         # replaced later still
         "has no source held", "No source held has stone", "no source held has stone",
         "the one source held that names the material)", "the support stood beside it",
         "Tsipopoulou and Hallager 1996 (SMEA 37), is not held", "the first edition was not consulted (R731's words",
         "a pithos handle, the same as PK Zb 24's", "'[ ]MU['", "The second build follows",
         "the first edition not consulted and none cited", "and the first edition is not held (decision Q4 A)",
         "THE Zg 5 ('ostracon')", "which the site's supports follow word for word", "The edition counts four signs",
         "the layer writes no underdots", "the alternative, OLE+*307, has no source", "is R731's)",
         "(PK Za 8 and PK Za 20, 'lower slope", "the first edition, Tsipopoulou and Hallager 1996, the first edition",
         "for 13 of the 26 records whose own name has Zg", "fourteen fields in twelve records",
         "the eleven others were not examined", "in its fourth round", "set the gloss aside at PE Zg 6",
         "The one other statement held", "Their other pages do not keep the doubt up",
         "p. 7 counts the document among", "carry their class's gloss word for word",
         "which this step changes too")
GLOSS = {"HT56a": (3, "SA[", "flax", "SA"), "HT108": (18, "JU[", "flour", "JU"),
         "HT113ter": (0, "]MI[", "liquid?", "MI"),
         "IOZa3": (3, "AU[", "pig", "AU"), "KH1": (0, "]JE", "3/4", "JE"), "KH50": (5, "]JE", "3/4", "JE"),
         "KNZb4": (0, "]JU", "flour", "JU")}
KEPT = {"HT135a": (14, "]MI", "liquid?"), "KH9": (9, "MI[", "liquid?"), "ZA20": (3, "]MI[", "liquid?"),
        "HT23b": (10, "]MU[", "bovine")}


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


class R742MetadataErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r742_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r742
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r743=False)        # R742's layer (R743 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r742=False)[1:3]                # R741's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.manifest = dict(R742_MANIFEST)                                         # as R742 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_r741_layer_rebuilds_byte_for_byte(self):
        self.assertEqual(layer_sha(self.pre), R741_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R741_LOG)
        self.assertEqual((self.mod.PRE_R742_SHA256, self.mod.PRE_R742_LOG_SHA256), (R741_LAYER, R741_LOG))
        self.assertEqual((self.data["layer"]["r741_sha256"], self.data["layer"]["r741_changelog_sha256"]),
                         (R741_LAYER, R741_LOG))
        r741_report = json.loads((ROOT / "reports" / "r741" / "first_editions_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(r741_report["layer"]["sha256"], R741_LAYER)                  # R741's own report
        with self.assertRaises(ValueError):                     # R742 is defined on top of R741
            self.r710.build(with_r741=False, with_r742=True)

    def test_the_manifest_values_are_those_committed_with_r742(self):
        """R742_MANIFEST, from which these tests read the manifest's values as R742 left them, is the manifest that
        was committed with R742 (read from git; skipped where the history is not available)."""
        try:
            raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{R742_COMMIT}:data/corpus_current/manifest.json"],
                                 capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        committed = json.loads(raw.decode("utf-8"))
        for key, want in R742_MANIFEST.items():
            self.assertEqual(committed[key], want, key)
        self.assertEqual((committed["outputs"]["linear_a_current.json"], committed["outputs"]["changelog.tsv"]),
                         (R742_LAYER, R742_LOG))

    def test_the_layer_and_its_headline_numbers(self):
        """The new layer and change log (pinned), the manifest's G11 and totals, the annotation counts."""
        self.assertEqual(layer_sha(self.layer), R742_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R742_LOG)
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R742_LAYER)     # R743 moved the layer on
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1307, 471))
        # R742_MANIFEST is held to R742's layer, rebuilt (and to the manifest committed with R742 in the test below)
        by_class = dict(collections.Counter(r[1] for r in self.log.rows))
        self.assertEqual(by_class, self.manifest["corrections"])
        self.assertEqual((by_class["G11"], by_class["H"], "G12" in by_class), (22, 607, False))
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)),          # R742's layer, rebuilt
                         (sum(self.manifest["corrections"].values()), self.manifest["changed_records"]))
        counts = self.r710.r735.annotation_counts(self.layer)
        self.assertEqual((counts["open_variant_records"], counts["open_variants"], counts["resolved_variant_records"]),
                         (self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]))
        self.assertEqual(counts, {"open_variants": 209, "open_variant_records": 158, "resolved_variants": 17,
                                  "resolved_variant_records": 17, "flags": 91, "flag_records": 78})
        self.assertEqual(counts, self.data["annotations"]["r742"])
        self.assertEqual(self.data["corrections"], {"r741": [1285, 465], "r742": [1307, 471]})

    def test_the_guards(self):
        m = self.mod
        for rid, spec in m.TEXT.items():                          # no earlier step: the baseline's fields hold
            if not spec["after_steps"]:
                self.assertEqual(m.record_guards(rid, self.base[rid]), [], rid)
        self.assertTrue(m.record_guards("HT56a", self.pre["HT56a"]))          # step H's SA[: not G11's input
        self.assertTrue(m.record_guards("PHWy42", self.layer["PHWy42"]))      # the support is 'Nodule' already
        broken = copy.deepcopy(self.base["THEZg5"])
        broken["support"] = "Clay vessel"                                     # a metadata row asserts its old value
        self.assertEqual(m.record_guards("THEZg5", broken), ["THEZg5.support is not 'Stone object' ('Clay vessel')"])
        broken = copy.deepcopy(self.base["KH1"])
        broken["words"][0] = "\U00010755"                                     # a gloss row guards its glyph
        self.assertEqual(m.record_guards("KH1", broken), [f"KH1.words[0] is not {chr(0x1076B) + chr(0x10627)!r}"])
        broken = copy.deepcopy(self.base["IOZa3"])
        broken["translatedWords"][3] = "AU"                                  # ... and the gloss it replaces
        with self.assertRaises(AssertionError) as cm:
            m.apply_record("IOZa3", broken)
        self.assertIn("expected ['pig']", str(cm.exception))
        done = copy.deepcopy(self.layer["MAZb15"])                           # the row does not run twice
        with self.assertRaises(AssertionError):
            m.apply_record("MAZb15", done)

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r742_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("PEZg6", ["A", "T"]), ("THEZg5", ["G10"]), ("KH50", []), ("HT56a", ["H"])):
            spec = r710.r742.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g11_moves_exactly_its_records(self):
        changed = {r: sorted(k for k in set(self.layer[r]) | set(self.pre[r]) if k != "r710"
                             and self.layer[r].get(k) != self.pre[r].get(k)) for r in self.layer}
        changed = {r: v for r, v in changed.items() if v}
        self.assertEqual(changed, {**{r: sorted(f) for r, f in META.items()},
                                   **{r: ["translatedWords"] for r in GLOSS}})
        for rid, fields in META.items():
            for f, (old, new) in fields.items():
                self.assertEqual((self.pre[rid][f], self.layer[rid][f], self.base[rid][f]), (old, new, old), (rid, f))
        for rid, (i, tok, old, new) in GLOSS.items():
            self.assertEqual((self.pre[rid]["transliteratedWords"][i], self.pre[rid]["translatedWords"][i],
                              self.layer[rid]["translatedWords"][i]), (tok, old, new), rid)
            self.assertEqual(self.layer[rid]["translatedWords"][i], tok.strip("[]"), rid)
        for rid, (i, tok, gloss) in KEPT.items():                          # the four that keep the site's gloss
            self.assertEqual((self.layer[rid]["transliteratedWords"][i], self.layer[rid]["translatedWords"][i]),
                             (tok, gloss), rid)
            self.assertEqual(content(self.layer[rid]), content(self.pre[rid]), rid)
            self.assertEqual([self.mod._kind(f) for f in self.mod.FLAGS[rid]], ["site_gloss_kept"], rid)
            self.assertIn(f", {tok}, keeps the site's gloss '{gloss}'", self.mod.FLAGS[rid][0], rid)
        rows = [r for r in self.log.rows if r[1] == "G11"]
        self.assertEqual([list(r) for r in rows], self.data["g11_rows"])
        self.assertEqual(len(rows), 22)
        self.assertEqual(sorted((r[0], r[3], r[4], r[5]) for r in rows if r[2].endswith("_metadata")),
                         sorted((rid, f, o, n) for rid, fs in META.items() for f, (o, n) in fs.items()))
        self.assertEqual({r[2] for r in rows}, {"support_metadata", "site_metadata", "context_metadata",
                                                "gloss_as_the_reading"})
        self.assertEqual({r[2] for r in self.pre_log.rows if r[1] == "M"}, {"support_metadata"})   # step M's kind
        self.assertTrue(self.mod.g11_edit(self.pre, self.layer)["holds"])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        self.assertEqual({rid: self.layer[rid]["r710"]["corrections"] for rid in ("PEZg6", "THEZg5", "KH50", "PEWy5")},
                         {"PEZg6": ["A", "T", "G10", "G11"], "THEZg5": ["G11"], "KH50": ["A", "T", "G11", "H"],
                          "PEWy5": ["G3", "G5", "G10", "G11"]})

    def test_reversible_to_r741s_layer(self):
        """Undoing G11's rows on the new layer gives R741's content in every record, and build(with_r742=False) is
        R741's layer by sha256 (test above)."""
        undone = copy.deepcopy(self.layer)
        for rid, _, kind, locus, before, after, _ in [r for r in self.log.rows if r[1] == "G11"]:
            if kind.endswith("_metadata"):
                self.assertEqual(undone[rid][locus], after)
                undone[rid][locus] = before
            else:
                i = int(locus.rsplit(" ", 1)[1])
                self.assertEqual(undone[rid]["translatedWords"][i], after)
                undone[rid]["translatedWords"][i] = before
        self.assertEqual({r: content(v) for r, v in undone.items()}, {r: content(v) for r, v in self.pre.items()})

    def test_step_h(self):
        hr = self.mod.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held)
        self.assertEqual(hr, {"r741_rows": 607, "r742_rows": 607, "rows_equal": True, "withheld": [111, 111],
                              "withheld_equal": True})
        self.assertEqual(hr, self.data["step_h"])

    def test_annotations(self):
        m = self.mod
        moves = m.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(len(moves["records"]), 28)
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])
        for rid, ((old, new),) in m.FLAGS_REPLACED.items():
            self.assertEqual(ann(self.pre, rid, "flags").count(old), 1, rid)
            self.assertEqual(ann(self.layer, rid, "flags")[0], new, rid)            # in place
        self.assertEqual(m.FLAGS_REPLACED["PEWy5"][0][0], self.r710.r741.FLAGS_REPLACED["PEWy5"][0][1])
        self.assertEqual(m.FLAGS_REPLACED["PEZg5"][0][0], self.r710.r741.FLAGS["PEZg5"][0])
        pk_old, pk_new = m.FLAGS_REPLACED["PKZg22"][0]
        self.assertEqual(pk_old, self.r710.r741._R740.FLAGS["PKZg22"][0])
        self.assertTrue(pk_new.startswith(pk_old) and "is right for neither object" in pk_new)
        wy = m.FLAGS_REPLACED["PEWy5"][0][1]
        self.assertNotIn("take 'Nodule' for a sealing, and", wy)
        self.assertIn("6 put 'Nodule' into a class of sealing supports", wy)
        self.assertIn("12 admit a nodule in their test of an administrative support", wy)
        self.assertNotIn("PE Ws and PH Wy 42 keep 'Tablet'", wy)
        self.assertNotIn("The record's context field is empty", wy)
        self.assertIn("12 of the 26 records whose own name has Zg", m.FLAGS_REPLACED["PEZg5"][0][1])
        kinds = {}
        for rid, fl in m.FLAGS.items():
            self.assertEqual(ann(self.layer, rid, "flags")[-len(fl):], fl, rid)
            for f in fl:
                kinds[m._kind(f)] = kinds.get(m._kind(f), 0) + 1
                self.assertTrue(f.endswith(m.STRIKES), rid)
        self.assertEqual(kinds, {"support_changed": 9, "site_changed": 3, "context_changed": 3,
                                 "site_gloss_kept": 4, "concordance_uncertain": 1, "attribution_disputed": 1})
        self.assertTrue(m.FLAGS["PEWy5"][-1].startswith("attribution_disputed: at the entry the first editors")
                        and m.FLAGS["PEWy5"][-1].endswith(m._STRIKE_ED))
        self.assertFalse(any("chain" in f or "second build" in f for fl in m.FLAGS.values() for f in fl))
        self.assertEqual(ann(self.layer, "KH50", "open_variants"), m.OPEN_VARIANTS["KH50"])
        self.assertEqual(self.layer["KH50"]["transliteratedWords"][5:7], ["]JE", "2"])   # the variant's locus
        for rid in self.layer:
            self.assertEqual(ann(self.layer, rid, "resolved_variants"), ann(self.pre, rid, "resolved_variants"), rid)

    def _inherited(self):
        v = {rid: copy.deepcopy(rec["r710"]["open_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("open_variants")}
        r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("resolved_variants")}
        f = {rid: list(rec["r710"]["flags"]) for rid, rec in self.pre.items() if rec.get("r710", {}).get("flags")}
        return v, r, f

    def test_the_pass_reproduces_and_its_guards_raise(self):
        dec = self.r710.r654d.DECISIONS
        kw = dict(r729=self.r710.r729, r730=self.r710.r730, r731=self.r710.r731, r732=self.r710.r732,
                  r734=self.r710.r734, r735=self.r710.r735, r737=self.r710.r737, r738=self.r710.r738,
                  r740=self.r710.r740, r741=self.r710.r741)
        v, r, f = self._inherited()
        out = self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **kw)
        for i, key in enumerate(("open_variants", "resolved_variants", "flags")):
            self.assertEqual(out[i], {rid: rec["r710"][key] for rid, rec in self.layer.items()
                                      if key in rec.get("r710", {})}, key)
        self.assertEqual((v, r, f), self._inherited())

        def raises(text, layer=None, flags=None, rows=None):
            with self.assertRaises(AssertionError) as cm:
                self.mod.annotate(layer or self.layer, v, r, flags or f,
                                  rows if rows is not None else self.log.rows, self.log.held, dec, **kw)
            self.assertIn(text, str(cm.exception))
        for n, change in ((0, lambda fl: fl["PEZg5"].clear()), (2, lambda fl: fl["PEZg5"].append(fl["PEZg5"][0]))):
            flags = copy.deepcopy(f)
            change(flags)
            raises(f"R742 PEZg5: the flag to replace occurs {n} times among the inherited flags", flags=flags)
        moved = copy.deepcopy(self.layer)
        moved["PEWy5"]["transliteratedWords"][1] = "*308"            # R740's note, moved with the text by R741
        raises("does not point at its tokens on PEWy5", layer=moved)
        rows = [x for x in self.log.rows if not (x[0] == "HT154." and x[1] == "G9" and x[3] == "token 3")]
        raises("an inherited resolution fails on the new layer", rows=rows)

    def test_the_tables(self):
        m = self.mod
        m._check_tables()
        self.assertEqual(m.G11_CHANGES, tuple(f"R742-{i:02d}" for i in range(1, 15)))  # PE Zb: a flag only
        self.assertEqual(sorted(m.TEXT), sorted(set(META) | set(GLOSS)))
        self.assertEqual(sorted(m.LONE_SIGNS), sorted(self.r710.r741.NEW_LAYER_FACTS["lone_signs_with_site_gloss"]))
        self.assertEqual(sorted(r for r, x in m.LONE_SIGNS.items() if not x[3]), sorted(KEPT))
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                  # every record a note names is a record

        def raises(change, undo):
            change()
            try:
                with self.assertRaises(AssertionError):
                    m._check_tables()
            finally:
                undo()
        saved = list(m.FLAGS["MAZb15"])
        raises(lambda: m.FLAGS.update(MAZb15=["site_changed: " + saved[0].split(": ", 1)[1]]),
               lambda: m.FLAGS.update(MAZb15=saved))                     # a flag of another kind than its field
        raises(lambda: m.FLAGS.update(MAZb15=saved + saved), lambda: m.FLAGS.update(MAZb15=saved))   # two for one
        spec = m.TEXT["HT56a"]
        saved_check = spec["check"]
        raises(lambda: spec.update(check={"words": saved_check["words"], "transliteratedWords": {3: "SA["}}),
               lambda: spec.update(check=saved_check))                   # the gloss is not the guarded label
        note = m.NOTES["step G11 (R742)"]
        saved_rec = list(note["records"])
        raises(lambda: note.update(records=saved_rec[::-1]), lambda: note.update(records=saved_rec))
        meta = m.TEXT["PEWs"]
        saved_meta = meta["metadata"]
        raises(lambda: meta.update(metadata=[("site_metadata",) + saved_meta[0][1:]]),
               lambda: meta.update(metadata=saved_meta))                 # the kind is the field's
        m._check_tables()

    def test_the_count_of_z_records_in_the_layers_strings(self):
        """The layer's strings at TRO Zg 1 and TRO Zg 2 say 'for 195 of the 205 records of the site's snapshot whose
        name has a class Z the support is the gloss of their class in the singular, capitals aside': counted on
        the snapshot (z_class_supports), with planted records, and the report holds the count."""
        f = self.mod.z_class_supports
        planted = {"XXZa1": {"support": "Stone vessel"}, "XXZb2": {"support": "clay vessel"},
                   "XXZd3": {"support": "Graffito"}, "XXZg4": {"support": "Label"}, "XX5": {"support": "Tablet"},
                   "XXZg6": {"support": ""}}
        self.assertEqual(f(planted), {"records": 5, "letter_for_letter": 2, "capitals_aside": 3,
                                      "others": ["XXZg4", "XXZg6"]})
        zc = f(self.base)
        self.assertEqual((zc["records"], zc["letter_for_letter"], zc["capitals_aside"], len(zc["others"])),
                         (205, 193, 195, 10))
        self.assertIn(f"for {zc['capitals_aside']} of the {zc['records']} records", self.mod._ZG_GLOSS)
        self.assertEqual(self.data["z_class_supports"], zc)
        for rid in ("TROZg1", "TROZg2"):                                    # the string is in the layer's flags
            self.assertTrue(any("for 195 of the 205 records" in x for x in self.layer[rid]["r710"]["flags"]), rid)

    def test_the_new_values(self):
        facts = self.mod.new_facts(self.layer)
        self.assertEqual(facts, self.mod.NEW_FACTS)
        self.assertEqual(json.loads(json.dumps(facts)), self.data["facts"]["r742"])
        before = self.mod.new_facts(self.pre)
        key = "zg_stone_object_other_than_pezg5_pkzg22"       # named for what it computes: 17 on R741's layer, the
        self.assertEqual((len(before[key]), len(facts[key])), (17, 10))        # seven clay objects among them
        self.assertEqual(set(before[key]) - set(facts[key]), set(facts["clay_object"]))
        self.assertEqual((before["clay_object"], before["drama"], before["tel_lachish"], before["zg_stone_object"],
                          before["w_class_tablets"]), ([], [], [], 19, ["PEWs", "PHWy42"]))
        self.assertEqual(before["larani"], ["LACHZa1", "LAZb1(bis)"])
        voc = self.mod.vocabulary(self.layer)
        self.assertEqual((voc["support"]["Clay object"], voc["support"]["Stone object"], voc["site"]["Drama"],
                          voc["site"]["Tel Lachish"], voc["context"]["MMIII"]), (7, 12, 1, 1, 10))
        self.assertEqual(voc["site"]["Petsophas"], 1)
        self.assertEqual(sum(1 for r in self.layer if self.layer[r].get("support") != self.base[r].get("support")), 63)
        self.assertIn("Tel Haror", voc["site"])                         # the form the new site names follow
        for v in ("Stone object", "Metal object", "ivory object"):       # the form 'Clay object' follows
            self.assertIn(v, voc["support"])

    def test_the_scripts_and_nodules(self):
        sn = self.mod.scripts_and_nodules()
        self.assertTrue(sn["holds"], sn)
        self.assertEqual((len(sn["sealing_class"]), len(sn["admin_nodule"]), len(sn["nodule_other"]),
                          len(sn["cult_stone_object"]), len(sn["context_readers"]), len(sn["name_classers"])),
                         (6, 12, 2, 4, 3, 2))
        self.assertEqual((sn["readers"], sn["readers_equal_r741_report"]), (28, True))   # recounted, as R741 had it
        self.assertEqual(json.loads(json.dumps(sn)), self.data["scripts_and_nodules"])

    def test_a_table_holds_a_script_by_what_its_fragment_does(self):
        """Positive and negative controls of the tables' membership: a script moved to another table, with a fragment
        that occurs in it, fails the table's test of what the fragment does; a script outside the 28 fails too."""
        m = self.mod
        readers = m.readers_28()
        self.assertTrue(m.scripts_and_nodules(readers)["holds"])
        rel = "analysis/r522_calendar_temporal_test.py"
        saved = dict(m.CULT_STONE_OBJECT)
        try:
            m.CULT_STONE_OBJECT[rel] = m.SEALING_CLASS[rel]          # a sealing class filed as a cult class
            got = m.scripts_and_nodules(readers)
            self.assertFalse(got["holds"])
            self.assertIn(f"CULT_STONE_OBJECT: {rel}", got["fragments_failing"])
        finally:
            m.CULT_STONE_OBJECT.clear()
            m.CULT_STONE_OBJECT.update(saved)
        saved = dict(m.NAME_CLASSERS)
        try:
            m.NAME_CLASSERS["analysis/r710_current_corpus.py"] = 'if klass.startswith("W"):'   # not one of the 28
            self.assertIn("NAME_CLASSERS: analysis/r710_current_corpus.py",
                          m.scripts_and_nodules(readers)["fragments_failing"])
        finally:
            m.NAME_CLASSERS.clear()
            m.NAME_CLASSERS.update(saved)
        self.assertTrue(m.scripts_and_nodules(readers)["holds"])

    def test_the_three_tables_of_nodule_by_what_the_fragment_does(self):
        """SEALING_CLASS, ADMIN_NODULE and NODULE_OTHER are told apart by nodule_role(): a sealing class is a class
        other than the administrative one, or a count of the sealing supports; an administrative test admits
        'Nodule'; the
        others do neither. Each table's fragments have its role, and a fragment moved to either other table fails
        there (controls each way)."""
        m = self.mod
        names = ("SEALING_CLASS", "ADMIN_NODULE", "NODULE_OTHER")
        for name in names:
            for rel, frag in m.table_map()[name].items():
                self.assertEqual(m.nodule_role(rel, frag), name, (name, rel))
        readers = m.readers_28()
        moves = (("SEALING_CLASS", "ADMIN_NODULE", "analysis/r522_calendar_temporal_test.py"),
                 ("SEALING_CLASS", "NODULE_OTHER", "analysis/r458_diachronic_axis.py"),
                 ("ADMIN_NODULE", "SEALING_CLASS", "analysis/r459_total_hierarchy_arithmetic.py"),
                 ("ADMIN_NODULE", "NODULE_OTHER", "analysis/r528_vowel_harmony_ocp.py"),
                 ("NODULE_OTHER", "ADMIN_NODULE", "analysis/r397_gra_arithmetic_verification.py"),
                 ("NODULE_OTHER", "SEALING_CLASS", "analysis/r703_reading_leads_audit.py"))
        for src, dst, rel in moves:
            table = getattr(m, dst)
            saved = dict(table)
            try:
                self.assertNotIn(rel, table)
                table[rel] = getattr(m, src)[rel]
                got = m.scripts_and_nodules(readers)
                self.assertFalse(got["holds"], (src, dst))
                self.assertIn(f"{dst}: {rel}", got["fragments_failing"])
            finally:
                table.clear()
                table.update(saved)
        self.assertTrue(m.scripts_and_nodules(readers)["holds"])
        self.assertEqual(m.scripts_and_nodules(readers)["name_parsers"], list(m.NAME_PARSERS))
        self.assertEqual(len(m.NAME_PARSERS), 6)
        self.assertLessEqual(set(m.NAME_CLASSERS), set(m.NAME_PARSERS))

    def test_the_readers_of_site(self):
        """SITE_READERS is the recount of the chain's scripts that read the key 'site' (27 of 46), each fragment in its
        script; R458's early bin holds 'Petras' and not 'Petsophas'; a script that does not read the key fails."""
        m = self.mod
        sr = m.site_readers()
        self.assertTrue(sr["holds"], sr)
        self.assertEqual((sr["chain_scripts"], len(sr["readers"])), (46, 27))
        self.assertEqual(json.loads(json.dumps(sr)), self.data["site_readers_check"])
        r458 = (ROOT / "analysis/r458_diachronic_axis.py").read_text(encoding="utf-8")
        self.assertIn(m.SITE_READERS["analysis/r458_diachronic_axis.py"][0], r458)
        self.assertNotIn("Petsophas", r458)
        self.assertEqual(sorted(r for r, (_, d) in m.SITE_READERS.items() if d != "not read"), sr["read_for_r742"])
        self.assertEqual(len(sr["read_for_r742"]), 9)
        rel = "analysis/r489_robustness_audit.py"                     # a script of the chain that does not read site
        self.assertIn(rel, m.chain_scripts())
        m.SITE_READERS[rel] = ("def ", "not read")
        try:
            self.assertFalse(m.site_readers()["holds"])
        finally:
            del m.SITE_READERS[rel]
        self.assertTrue(m.site_readers()["holds"])

    def test_no_string_of_the_layer_carries_a_replaced_sentence(self):
        """Every flag, open and resolved variant (with its resolution and note) of the layer and every row of the change
        log, but for the rows of steps before G11 (a row speaks as of its step: the named exception is step G10's row
        on PEWy5), is free of the sentences that earlier texts of step G11 had and that were replaced (STALE)."""
        def strings(x):
            if isinstance(x, str):
                yield x
            elif isinstance(x, dict):
                for v in x.values():
                    yield from strings(v)
            elif isinstance(x, list):
                for v in x:
                    yield from strings(v)
        hits = [(rid, s[:80]) for rid, rec in self.layer.items() for x in strings(rec.get("r710") or {})
                for s in STALE if s in x]
        hits += [(r[0], r[1], s) for r in self.log.rows if r[1] == "G11" for s in STALE if s in "\t".join(map(str, r))]
        self.assertEqual(hits, [])
        old = [(r[0], r[1]) for r in self.log.rows if r[1] != "G11"
               and any(s in "\t".join(map(str, r)) for s in STALE)]
        self.assertEqual(old, [("PEWy5", "G10")])                     # the named exception, R741's row
        planted = [s for s in STALE if s in "x PE Ws and PH Wy 42 keep 'Tablet' x"]
        self.assertEqual(len(planted), 1)                             # the scan finds a planted sentence

    def test_the_lone_signs(self):
        ls = self.mod.lone_signs(self.pre, self.layer)
        self.assertTrue(all(v["as_recorded"] for v in ls.values()))
        self.assertEqual(sorted(r for r, v in ls.items() if v["gloss"][0] != v["gloss"][1]), sorted(GLOSS))
        self.assertEqual(self.r710.r741.new_layer_facts(self.layer)["lone_signs_with_site_gloss"], sorted(KEPT))

    def test_the_first_edition_of_pe_wy_5(self):
        """The first edition is in PE Wy 5's strings where they said it was not held; its open variant carries R742's
        note and stays open; PE Ws's, PE Zb's and PE Zg 5's flags name the edition; PETRAS_DATES quote pp. 7 and 42."""
        m = self.mod
        wy = self.layer["PEWy5"]["r710"]
        self.assertFalse(any("is not held" in f and "Tsipopoulou" in f for f in wy["flags"]))
        self.assertIn("1. A 302, A 307 1 A707.", wy["flags"][0])
        self.assertIn("'PE Wy 5' (Tsipopoulou and Hallager 1996, the first edition", wy["flags"][0])
        self.assertIn("A fire from the kitchen area may have baked the «nodulus»", wy["flags"][1])
        self.assertEqual([v["status"] for v in wy["open_variants"]], ["OPEN_CONVENTION"])
        self.assertTrue(wy["open_variants"][0]["note"].endswith(m.VARIANT_NOTES["PEWy5"][0][1]))
        self.assertEqual(self.pre["PEWy5"]["r710"]["open_variants"][0]["note"] + "." + m.VARIANT_NOTES["PEWy5"][0][1],
                         wy["open_variants"][0]["note"])
        row = [r for r in self.log.rows if r[0] == "PEWy5" and r[1] == "G11"][0]
        self.assertIn("It came to light in Room K", row[6])
        self.assertNotIn("not held", row[6])
        for rid in ("PEWs", "PEZb"):
            self.assertIn("PE Wy 5 and the hieroglyphic medallion PE H 1", self.layer[rid]["r710"]["flags"][-1], rid)
        self.assertIn("PE Zg 5 is Younger's number of 2019 alone", self.layer["PEZg5"]["r710"]["flags"][-1])
        self.assertEqual([(s, pg) for s, pg, _ in m.PETRAS_DATES], [("Tsipopoulou and Hallager 1996", "7"),
                                                                   ("Tsipopoulou and Hallager 1996", "42")])
        with self.assertRaises(AssertionError):                       # the note is appended once
            m._noted("PEWy5", wy["open_variants"])

    def test_the_first_edition_where_present(self):
        pins = self.mod.article_pins()
        if pins is None:
            self.skipTest("the first edition of the Petras inscriptions is a local input (LINA_R742_ARTICLE)")
        self.assertEqual(pins, {"tsipopoulou_hallager_1996_smea37.pdf": True})

    def test_the_rounds_papers_where_present(self):
        pins = self.mod.input_pins()
        if pins is None:
            self.skipTest("the round's papers are a local input (LINA_R742_INPUTS)")
        self.assertEqual(len(pins), 8)
        self.assertTrue(all(pins.values()), pins)

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["r742_module"],
                         self.mod.text_sha(ROOT / "analysis" / "r742_metadata_errata.py"))
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["layer"]["sha256"], layer_sha(self.layer))            # R742's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], R742_LAYER)     # (the manifest's: held to f6ee3ad's, above)
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R742_LOG)
        self.assertEqual(self.data["layer"]["changelog_sha256"], self.manifest["outputs"]["changelog.tsv"])
        self.assertTrue(self.data["layer"]["committed"])
        for key in ("decisions", "rules", "text", "glosses", "lone_signs", "open_variants", "flags_replaced", "flags",
                    "new_facts", "input_pins", "sealing_class", "admin_nodule", "nodule_other", "notes",
                    "article_pins", "variant_notes"):
            self.assertEqual(json.loads(json.dumps(getattr(self.mod, key.upper()), ensure_ascii=False)),
                             self.data[key], key)
        self.assertEqual(self.data["layer_strings"], json.loads(json.dumps(
            self.mod.layer_strings(self.layer, self.log.rows), ensure_ascii=False)))
        self.assertEqual(self.manifest_now["inputs"]["r742_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r742_metadata_errata.py"))


if __name__ == "__main__":
    unittest.main()
