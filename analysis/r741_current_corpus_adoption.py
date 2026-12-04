"""
R741 -- STEP G10 AND R741'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES
======================================================================================

Why. analysis/r741_first_editions_errata.py records the user's answers of 2026-11-29 to the decisions that closed
R740's report, the lead's decisions on them (its DECISIONS says which is which), and what four editions newly read
show (Pelon 1995, Maffre 1972, Hallager 2012, Michailidou 2000-2001). Seven changes make step G10 (after G9 and
before H; eight records, change ids R741-01 to R741-07, 14 rows of the change log, which the layer counts as its
corrections): LACH Za 1 token 0's gloss 'liquid?' -> MI
(translatedWords alone); DRA Zg 1 token 0 DA-DU-*301 -> DA-DU-*301-[?]-[?] (a second lacuna in its glyph; both glyph
strings); THE Zb 15 token 0 RE-SA -> SE-*332 (glyphs, transliteration and gloss; both glyph strings); PE Zb 7 .b
JA-WA-PI -> JA-WA-VIR+[?] and the numeral 1 -> one unread sign, [?] (both glyph strings); PE Zg 6 a divider after
each of its two words and a lost line after the second ruling (both glyph strings); THE Zb 5 token 0's gloss '3/4' ->
JE (translatedWords alone); and the text of PE Zg 5, OLE | *307 | 1 | ¹⁄₂, moves to the record PEWy5, whose token
lists were empty since R734, and PEZg5's token lists are emptied (R741-07; the glyph strings of both stay the site's).
The module's TEXT has the forms. R741-07 moves a text between records whose other fields differ: PEWy5 had the site's
support 'Tablet', no context and a W name, PEZg5 'Stone object', LMIB and a Z name. Step G10 also sets PEWy5's support
to 'Nodule' (its TEXT entry's 'metadata'; one change-log row of kind support_metadata), the one field outside the five
text fields that R741 changes (the layer's other support changes are step M's 53); PEZg5's fields and PEWy5's empty
context stay. A script that reads support, context or the name class sees the four tokens under PEWy5's fields on the
new layer ('Nodule', no context, a W name). The
others are annotations: the inherited variants that step G10 settles (R740's on DRA Zg 1, THE Zb 15 and PE Zg 6,
R737's on PE Zb 7 .b) resolved, new open variants, an inherited variant replaced in place (MA Zb 15), an inherited
variant moved with the text (R734's, PEZg5 -> PEWy5), a note on an inherited variant (HT 97b), an inherited flag
withdrawn (MA Zb 15's), inherited flag texts replaced (two with a new kind) and a new flag (PE Zg 5's
duplicate_record); their numbers are the errata report's. R732's step H runs
unchanged: its row on DRA Zg 1's token 0 (DA-DU-*301 -> DA-DU-*301[) goes, since a token that ends with its lost
signs' [?] takes no break mark, and none comes (H_ROWS_GONE / H_ROWS_ADDED; the edge marks and the withheld marks do
not move). R710's build gains step G10 and R741's annotation pass behind build(with_r741), and the current corpus
(data/corpus_current/linear_a_current.json) is regenerated. The baseline stays frozen.
Step G10 moves the word census (the words that it rewrites, G10_WORDS; the counts are the report's). The adoption
shows what moves and attributes each move that it follows to the text or to the annotations (below).

What is re-run.
- Everything pinned to the current corpus is regenerated on the new layer before this script runs:
  - R711, the programme's verdict rounds (its fingerprint includes the layer's text sha);
  - R712, the synopsis claims;
  - R713, the inventory corrections;
  - R714's corrections column (analysis/r714_round_inventory.py --refresh-corrections r741). The refresh keeps R714's
    mark on R525's downgrade (a notation artefact, citing R733's registered verdict; the user's decision of 2026-10-26)
    where R712's regenerated C22 row has the status and labels of the row R733 examined, and refuses to write anything
    otherwise. The mark is R714's, not a correction of R741's: the comparison below splits the rounds whose correction
    text moves into those that move by R714's marks alone and those that move with R712 / R713's values on the new
    layer.
- R714's mark, checked on the new layer (post hoc). R714 checks only R712's C22 row. R734's review of the mark asked
  every later adoption that keeps the mark to repeat the check of R525's inputs under R733's parser L. Here R525's
  inputs (the pools of its tests, built by R733's load_r525 and pools_of) are compared test by test and tablet by tablet
  between R740's layer and the new layer, under R525's committed parser (the inputs R712's C22 row reads) and under
  parser L; R733's guards refuse its registered targets' layers, by name and by their bytes, and neither layer is one.
  R525's four labelled tests then run under L on both layers with R733's engine and fresh seeds, at R525's own shuffle
  counts (20,000; H3 50,000) or, for a test whose calls over p +/- 2 SE are not decided on one of the layers, at R733's
  registered 1,000,000: the calls, and C22's status under L on each layer, beside R733's registered statuses (HOLDS on
  R731's and R732's layers). A test run at the registered count on pools equal to R732's reproduces R733's registered
  result exactly; the comparison is recorded. R525's test pools hold tablets of several sites, Petras among them,
  and none of step G10's eight records is in a pool on either layer under either parser (the round's test computes
  it); but R525 also counts the administrative documents with entries (n_admin: its is_admin admits
  tablets, roundels, bars, nodules and sealings) and the grain lead, and R741-07 puts a text under another record,
  PEWy5, and changes its support (R525_COUNTS: with the site's 'Tablet' the first chain saw n_admin move, and with
  'Nodule' it moves as well, since the test admits nodules; the check holds either way). The script computes whether the
  pools or those counts
  move, names the tests and tablets that move, and where anything moves computes R525's inputs on the test layer too,
  where they must move (the test layer's inputs, counts included, equal the new layer's).
- The KU-RO and KI-RO rounds R716 ran in R712's sandbox (R397, R459, R533, R558) run on three corpora:
  - the baseline;
  - the current corpus as it stood before this round (R710 without R741: R740's layer, rebuilt byte for byte);
  - the new layer.
- The other readers of the current corpus (CONSUMERS: every tracked script in analysis/ and tools/ that names it):
  - R727 is registered on the layer before F, whose hash it pins. It runs again, unchanged, on the new layer, as in
    R728-R740: a fresh interpreter loads its module and points its Linear A input, and that input's pin, at the new
    layer. Its draws stay in the run cache and its report is kept as reports/r741/r727_on_corrected_layer.json. It is
    compared with R727's registered report and with R740's re-run (reports/r740/r727_on_corrected_layer.json); the arms
    that do not read the Linear A corpus must reproduce in both comparisons (A_LB_to_LA_repo reads it through its
    benchmark, the corpus's attested sign pairs, which are compared directly and attributed to the records that move
    them). Where anything moves against R740's re-run, R727 runs on the test layer too.
  - The sign reader's rescoring (tools/signreader/rescore.py): the stored held-out readings are scored against the
    baseline, the layer before R741, the test layer and the new layer; the held-out documents whose gold moves are
    reported, and so is the gold of step G10's eight records on both layers (and on the test layer), with the gold signs
    that are new or gone in them and whether the readers' class lists hold the new ones.
  - R716's and R728-R740's adoption scripts stop with a message if run again: their layers rebuild byte for byte (R710
    with with_r728=False, with_r729=False, with_r730=False, with_r731=False, with_r732=False, with_r734=False,
    with_r735=False, with_r737=False, with_r738=False, with_r740=False and with_r741=False). R729's to R740's errata
    modules read R710's default build() and must not be re-run after R741: their censuses describe their own layers,
    which their tests rebuild. R736's census rebuilds the layer it describes (R710 with with_r737=False) and still runs;
    so does R739's census of R738's layer (R710 with with_r740=False), which R741's errata module runs again from its
    tables on the new layer. R717 reads TY 2's transliteratedWords only: its check (84 read, 82 gone) is repeated on the
    new layer.
- The word census: the standard damage filter (R687/R692/R698) and R705's lexicon on the layer before R741 and on the
  new layer, the types each loses and gains and the tokens that move, and R727's Linear A word count.
- Where the moves come from (post hoc): one test layer splits R741's change. It is R740's layer with step G10's eight
  records, DRA Zg 1, LACH Za 1, PE Wy 5, PE Zb 7, PE Zg 5, PE Zg 6, THE Zb 15 and THE Zb 5, carrying the new layer's
  text and support and R740's annotations (every field but 'r710' is the new layer's: PE Wy 5 with the four tokens and
  the support 'Nodule', PE Zg 5 with empty lists). Step G10 changes the five text fields and PEWy5's support and no
  other field, and the test layer carries all of them, so it has every record's support, context and name as the new
  layer has them (invariants() checks that no other field moves; the test compares the two layers outside 'r710' for
  every record), and a value that moves because the four tokens now stand under PEWy5's support, context or name moves
  at the test layer too. The new layer differs from it only in annotations: the corrections, variants and resolutions of
  those eight records and every other annotation that R741 adds, resolves, replaces, moves, notes, withdraws or rewords,
  which no token reader reads (ANNOTATIONS, below: none of the scripts run on the layer names the annotations' key or
  its lists). So a value that moves should move at the test layer ('the tokens'), and none between the test layer and
  the new layer ('the rest'); for the values that it follows, the script records, value by value, where each moves, and
  it stops if any moves at 'the rest'. On the test layer run: R711's rounds whose current-corpus labels or seed-0 values
  move (R709's single-round runner, each round's own string-hash seeds, its dependencies run on the test layer first, as
  R711 runs them; the baseline run is read from R709's job cache where R711 left it, and run here otherwise); R711's
  post-hoc R703 diagnostic where it moves (R703 with R711's stand-in for its L4 lead, run by R709's run_round under
  string-hash seed 0, as R711 runs it); R699 where its value moves (R709's single-round runner, string-hash seed 0, as
  in R711); R712's source rounds (R712's runner) where an R712 claim or one of its diagnostics D1, D2 and D5 moves;
  R713's R476 and R479 where their values move; the KU-RO rounds where their results files differ; R727 where it moves.
  Not run there: R714's column, which quotes R712's and R713's values. A permutation p-value can move at the test layer
  with the random draw alone, where a script draws all its shuffles from one generator and the corpus changes how many
  draws come before a test (R533 does): the script attributes such a move to the step, not to that test's samples, and
  the differing lines of the results files show whether the samples moved.
  The word census, R727's repository pairs and the sign reader's gold are computed on every layer and, for the records
  of the step that moves them, record by record (each record added alone to the layer before R741).
This script parses the outputs, reports what moves, and compares R711-R714 with their values before this round
(reports/r741/before_r741.json, taken from the reports committed at 8effb49: --snapshot-before with SNAPSHOT_REV,
the commit's full hash; R740's recipe, with each report's input hashes). Where a KU-RO round's results file differs
between the layer before R741 and the new layer, every differing line is recorded, aligned by difflib. It also lists
the scripts run on the current corpus and checks that none of them names translatedWords, itself or in a local module
it names (and that R733's script, whose functions the parser-L check calls, does not name it itself), and lists those
that name the words that step G10 rewrites (G10_WORDS: the old and new labels of its changed word tokens; recorded,
not a guard), and those that name the records' annotations, the key 'r710' or its lists open_variants and
resolved_variants (recorded; none does, and that is the ground on which a move at the test layer is read as a move of
the tokens). R735's translated_words_residue, which knows no step G8, G9 or G10, is not called here: R741's errata
module runs it on R740's layer and on the new one and records both (its report's translated_words).

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The seven changes, the open variants,
the replaced and withdrawn annotations and the flags are the user's answers of 2026-11-29 and the lead's decisions on
them (the errata module's DECISIONS says which is which), each sourced to a first edition, to the record's own cited
edition or to the last state of Younger's pages (R741's errata module). No reading, value, name or affiliation. Post
hoc: nothing in this round was pre-registered.
Usage: r741_current_corpus_adoption.py [--snapshot-before REV]. Sandbox, R699, R711-round, R727 and parser-L runs are
cached under LINA_R741_RUNS (default data/intake/local/r741_runs, gitignored). R727 needs its local inputs
(LINA_DAVIS_TABLES, LINA_LINEARB_JS), and the rescoring the sign reader's stored readings (LINA_SIGNREADER_WORK; the
current default reader's work folder in LINA_SIGNREADER_DEFAULT, where given). Where a local input is missing, the
committed values are carried forward and the transcript says so. The parser-L check reads R525's code from the git
object database (R733's pinned blob). Run every job at the lowest CPU priority.
Since R742 (step G11) the current corpus is no longer the layer this round produced. Both of its layers still rebuild
byte for byte (R710 with with_r742=False, with and without R741), and its committed outputs stand; the round does not
run again, because R711-R714 now describe the later layer. R741's errata module, like R729's to R740's, reads R710's
default build() and must not be re-run after R742.
"""
from __future__ import annotations

import collections
import csv
import difflib
import hashlib
import importlib.util
import inspect
import io
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r741"
BEFORE = OUT_DIR / "before_r741.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r741_current_corpus_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R740_R727 = ROOT / "reports" / "r740" / "r727_on_corrected_layer.json"
R733_REPORT = ROOT / "reports" / "r733" / "notation_retest.json"
RUNS = Path(os.environ.get("LINA_R741_RUNS", ROOT / "data" / "intake" / "local" / "r741_runs"))
TEST_LAYERS = ROOT / "data" / "intake" / "local" / "r741_layers"       # inside the repository: see write_layer()
PRE_R741_SHA = "48ddd0cb1e95c6ab01281137d58d7b84521dcad5812358c1643b2d7b7de90f0e"      # R740's layer (8effb49)
PRE_R741_LOG_SHA = "77b8aa796f5002fb979aa039084bf37d54843857bd0eeeac082cce014ebf0846"  # its changelog
POST_R741_SHA = "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1"     # R741's layer (8202301)
SNAPSHOT_REV = "8effb491c4bcd3f711f43e7770e7fabf8dd370ee"       # 8effb49
LA_PIN = "data/corpus_current/linear_a_current.json"
LACUNA = "\U0001076B"
SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")     # R687, R692, R698 and R705's sign test
# step H's rows that step G10 moves, as (record, locus): R732's rule is unchanged; step G10 writes DRA Zg 1's two
# unread signs, DA-DU-*301-[?]-[?], and a token that ends with its lost signs' [?] takes no break mark, so step H's
# row on its token 0 (DA-DU-*301 -> DA-DU-*301[) goes; none comes
# (reports/r741/first_editions_errata.json, step_h; the module's H_GONE and H_ADDED).
H_ROWS_GONE: list = [("DRAZg1", "token 0")]
H_ROWS_ADDED: list = []
SCRIPTS = {"r397": "r397_gra_arithmetic_verification.py", "r459": "r459_total_hierarchy_arithmetic.py",
           "r533": "r533_archive_flow_reconciliation.py", "r558": "r558_kiro_debtor_prosopography.py"}
# R716's patterns (what the corrections could move), read from each round's own results file
PATTERNS = {
    "r397": {"closure": r"CLOSURE RATE: ([\d.]+)%\s+\((\d+)/(\d+)\)"},
    "r459": {"closure_full_half_int": r"full=([\d.]+)%\s+half=([\d.]+)%\s+int=([\d.]+)%",
             "closing_sections": r"it rises to (\d+)/(\d+) = ([\d.]+)%",
             "HT127b": r"HT127b\s+-\s+grand\s+\d+\s+(\d+)\s+(\d+)\s+([+-]\d+)\s+\S+\s+(\S+)",
             "HT131b_potokuro": r"PO-TO-KU-RO TABLET: HT131b[^\n]*\n[^\n]*\n  PO-TO-KU-RO value \(full policy\) = ([\d+/]+)"},
    "r533": {"kiro_median": r"KIRO\s+n=(\d+)\s+median=([\d.]+)", "kuro_median": r"KURO\s+n=(\d+)\s+median=([\d.]+)",
             "kiro_vs_kuro": r"KI-RO vs KU-RO\s+n=\d+ vs \d+\s+med [\d.]+ vs [\d.]+\s+z=([-+\d.]+)\s+p_perm=([\d.]+)",
             "mass_ratio": r"archive KI-RO/KU-RO mass ratio: full=([\d.]+)"},
    "r558": {"HT34_kiro": r"HT34\s+\(untagged\)\s+UNTAGGED\s+val=(\d+)", "verdict_e": r"VERDICT \(e\): ([^\n]+)"},
}
R558_EXCLUSIONS = r"token exclusions: ([^\n]+)"      # R558's five exclusion counts, in its own order
R558_FIELDS = ("damaged or not clean", "not PN-shape", "ligature", "function words", "glyph lacuna")
# every tracked script in analysis/ and tools/ that names the current corpus, and what this round does with it
CONSUMERS = {
    "analysis/r710_current_corpus.py": "the generator (step G10 and R741's annotation pass added behind build(with_r741))",
    "analysis/r711_current_corpus_reruns.py": "regenerated",
    "analysis/r712_synopsis_recheck.py": "regenerated",
    "analysis/r713_inventory_corrections.py": "regenerated (reads the corpus through R712's paths)",
    "analysis/r716_current_corpus_r715_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r728=False)",
    "analysis/r717_collation_followup.py": "not re-run: reads TY 2's transliteratedWords only; its check is repeated on "
                                           "the new layer here",
    "analysis/r727_davis_syllabotactic_controls.py": "registered on the layer before F; run again on the new layer (its "
                                                     "report: reports/r741/r727_on_corrected_layer.json)",
    "analysis/r728_current_corpus_pr14_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r729=False)",
    "analysis/r728_pr14_errata.py": "step F's data; its census describes R728's layer, which its test rebuilds with "
                                    "build(with_r729=False)",
    "analysis/r729_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r730=False)",
    "analysis/r729_open_items_errata.py": "step G's data; its census describes R729's layer, which its tests rebuild with "
                                          "build(with_r730=False); its main() reads build(), so it is not re-run after "
                                          "R730",
    "analysis/r730_complex_signs_errata.py": "step G2's data; its census describes R730's layer, which its tests rebuild "
                                             "with build(with_r731=False); its main() reads build(), so it is not re-run "
                                             "after R731",
    "analysis/r730_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r731=False)",
    "analysis/r731_open_leads_errata.py": "steps T and G3's data and R731's step H rule; its census describes R731's "
                                          "layer, which its tests rebuild with build(with_r732=False); its main() reads "
                                          "build(), so it is not re-run after R732",
    "analysis/r731_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r732=False)",
    "analysis/r732_fields_round_errata.py": "step G4's data and R732's step H edge marks; its census describes R732's "
                                            "layer, which its tests rebuild with build(with_r734=False); its main() reads "
                                            "build(), so it is not re-run after R734",
    "analysis/r732_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r734=False)",
    "analysis/r733_r525_notation_retest.py": "registered round R733: reads R731's and R732's layers from git blobs at "
                                             "REV_R731/REV_R732, not the current corpus; not re-run (its parsers and "
                                             "engine are applied here, post hoc, to R740's layer and the new layer)",
    "analysis/r734_corrigenda_duplicates_errata.py": "step G5's data and R734's annotation pass; its census describes "
                                                     "R734's layer, which its tests rebuild with build(with_r735=False); "
                                                     "its main() reads build(), so it is not re-run after R735",
    "analysis/r734_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r735=False)",
    "analysis/r735_pr14_final_errata.py": "step G6's data and R735's annotation pass; its census describes R735's layer, "
                                          "which its tests rebuild with build(with_r737=False); its main() reads "
                                          "build(), so it is not re-run after R737",
    "analysis/r735_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r737=False)",
    "analysis/r736_younger_bullets_census.py": "a census of R735's layer, which it rebuilds itself (R710 with "
                                               "with_r737=False) and pins by its sha256: it still runs, and R737's and "
                                               "R738's errata modules run its functions on their layers",
    "analysis/r737_younger_census_errata.py": "step G7's data and R737's annotation pass; its census describes R737's "
                                              "layer, which its tests rebuild with build(with_r738=False); its main() "
                                              "reads build(), so it is not re-run after R738",
    "analysis/r737_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r738=False)",
    "analysis/r738_lost_elements_errata.py": "step G8's data and R738's annotation pass; its census describes R738's "
                                             "layer, which its tests rebuild with build(with_r740=False); its main() "
                                             "reads build(), so it is not re-run after R740",
    "analysis/r738_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r740=False)",
    "analysis/r739_younger_later_pages_census.py": "a census of R738's layer, which it rebuilds itself (R710 with "
                                                   "with_r740=False) and pins by its sha256: it still runs, and R740's "
                                                   "and R741's errata modules move its outcomes on their layers",
    "analysis/r740_younger_later_text_errata.py": "step G9's data and R740's annotation pass; its census describes "
                                                  "R740's layer, which its tests rebuild with build(with_r741=False); "
                                                  "its main() reads build(), so it is not re-run after R741",
    "analysis/r740_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r741=False)",
    "analysis/r741_first_editions_errata.py": "this round's data; its censuses read the regenerated layer",
    "analysis/r741_current_corpus_adoption.py": "this round",
    "tools/signreader/rescore.py": "rescored here on the four corpora",
}
TAGS = ("v1+v3", "v1+v2")          # the previous readers whose rescoring tools/signreader/README.md quotes
# the current default reader (adopted in 3f69b04): its work folder (build_default_pr14.py's arm b), whose
# results/reader_eval_v3.json holds its held-out readings; scored only where the folder is given
DEFAULT_READER = os.environ.get("LINA_SIGNREADER_DEFAULT")
DEFAULT_TAG = "v3"
# R713's re-runs on the current corpus (its X1, R433, runs on the baseline only), and the other scripts run on it
R713_CURRENT = ("analysis/r476_document_genre_typology.py", "analysis/r479_livestock_gender_subsystem.py")
# R713's X2 values (R476's genre map) and X3 values (R479's livestock on cult supports), with R713's patterns
R476_X2 = {"zakros": r"^\s*Zakros\s+N=(\d+\s+.*)$", "libation_total": r"^\s*LIBATION\s+(\d+)\s+[0-9.]+%",
           "ledger_total": r"^\s*LEDGER\s+(\d+)\s+[0-9.]+%"}
R479_X3 = {"cult_head": r"counted on CULT supports \(stone vessels etc\): (\d+) head",
           "cult_entries": r"counted on CULT supports \(stone vessels etc\): \d+ head in (\d+) entries"}
R479_ZA_ROWS = r"^\s+ZA\S+\s+\[cult/"
# R699 (the round whose current-corpus label R731 and R732 moved) and the runner R711 runs it with
R699 = "analysis/r699_formant_geography.py"
R709 = "analysis/r709_plate_collation_errata.py"
R711 = "analysis/r711_current_corpus_reruns.py"
R699_KEYS = ("elements", "share_kn", "share_mainland", "difference", "p")
# R733's script: its parsers (R525 as committed, and L), pools and engine, for the check of R714's mark
R733 = "analysis/r733_r525_notation_retest.py"
R525_PARSERS = ("original", "L")
R525_TESTS = ("H1", "H2", "H2_hoisted", "H4", "H3")
R525_LAYERS = ("pre_r741", "current")
# the counts that inputs_moved records beside the pools: since R741-07 put a text under a record whose support is
# 'Tablet' (PEWy5; since R741's revision 4 'Nodule'), a count can move while no pool does, and it is followed on the
# test layer as a pool would be
R525_COUNTS = ("grain_lead", "n_admin")
# where the moves come from (post hoc): step G10's records by kind (their change groups), the layers in order, and the
# step between each and the next. Step G10 has eight records and one kind; 'the rest' is R741's annotations (the
# corrections, variants and resolutions of G10's records, and every other variant and flag that R741 adds, resolves,
# replaces, moves, notes, withdraws or rewords), which no token reader reads: a value that moves at 'the rest' stops
# the run
KINDS = {"the tokens": ("R741-01", "R741-02", "R741-03", "R741-04", "R741-05", "R741-06", "R741-07")}
PATH = ("pre_r741", "tokens", "current")
STEPS = ("the tokens", "the rest")
REST = STEPS[1]
OTHER_READERS = ("analysis/r717_collation_followup.py", "analysis/r727_davis_syllabotactic_controls.py",
                 "tools/signreader/rescore.py")
# the words that step G10 rewrites: the old and new labels of its changed word tokens (the transliterations of its
# edits in TEXT that hold a hyphen and are not in both; the errata report's word census moves RE-SA, JA-WA-PI and
# SE-*332); the scripts that name one of them exactly are listed, not guarded. The tokens that R741-07 moves from
# PEZg5 to PEWy5 (OLE, *307, 1, ¹⁄₂) and the glosses that R741-01 and R741-06 change are not in the set: their forms do
# not change, none is a word (no hyphen), and the move is followed by record (the test layer carries both records)
G10_WORDS = ("DA-DU-*301", "DA-DU-*301-[?]-[?]", "RE-SA", "SE-*332", "JA-WA-PI", "JA-WA-VIR+[?]")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def layer_text(corpus: dict) -> str:
    return json.dumps(corpus, ensure_ascii=False, indent=0) + "\n"     # R710's serialisation


def log_text(rows: list) -> str:
    """R710's changelog serialisation."""
    lines = ["record\tcorrection\tkind\tlocus\tbefore\tafter\tref"]
    lines += ["\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) for row in rows]
    return "\n".join(lines) + "\n"


def content(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "r710"}


# ---------------------------------------------------------------------------- the snapshot before this round

def _show(rev: str, rel: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{rel}"], capture_output=True, check=True).stdout


def snapshot_before(rev: str) -> dict:
    """R711-R714's values and the layer's manifest as committed at `rev` (R732's before_r732.json recipe, as R734 to
    R740 took it), with R713's X1 retraction and R714's marks (inventory.json's downgrades_marked and the results file's
    MARKED lines), which exist before this round, and each report's input hashes (added in R738, so that the earlier
    round's tests can read them once the reports are regenerated)."""
    r711 = json.loads(_show(rev, "reports/r711/current_corpus_reruns.json"))
    r712 = json.loads(_show(rev, "reports/r712/synopsis_recheck.json"))
    r713 = json.loads(_show(rev, "reports/r713/inventory_corrections.json"))
    r714 = json.loads(_show(rev, "reports/r714/inventory.json"))
    man_b = _show(rev, "data/corpus_current/manifest.json")
    man = json.loads(man_b)
    layer = _show(rev, "data/corpus_current/linear_a_current.json")
    tsv = _show(rev, "reports/r714/current_results.tsv").decode("utf-8")
    col = {row["round"]: row["corrected_by_r712_r713"]
           for row in csv.DictReader(io.StringIO(tsv, newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}
    marked = [x for x in _show(rev, "analysis/r714_round_inventory_results.txt").decode("utf-8").replace(
        "\r\n", "\n").split("\n") if x.startswith("MARKED ")]
    return {
        "r711": {"verdict": r711["verdict"],
                 "labels_current": {r["round"]: r["labels_current"] for r in r711["rows"]},
                 "moved_p_or_power": {r["round"]: r["moved_p_or_power"] for r in r711["rows"]},
                 "n_moved": {r["round"]: r["n_moved"] for r in r711["rows"]},
                 "lexicons_r705": next(r.get("lexicons") for r in r711["rows"] if r["round"] == "r705"),
                 "post_hoc_r703": {k: r711["post_hoc_r703"][k] for k in ("labels_current", "labels_equal",
                                                                         "moved_p_or_power", "pk_pairs")},
                 "fingerprint": r711["fingerprint"], "input_hashes": r711.get("input_hashes")},
        "r712": {"verdict": r712["verdict"],
                 "claims": {r["id"]: {"status": r["status"], "current": r["current"]} for r in r712["rows"]},
                 "post_hoc": r712["post_hoc"], "fingerprint": r712["fingerprint"],
                 "input_hashes": r712.get("input_hashes")},
        "r713": {"X1_w_findspot_0": r713["X1"]["w_findspot_0"], "X2_current": r713["X2"]["current"],
                 "X3_current": r713["X3"]["current"], "X1_retract_1_87x": r713["X1_retract_1_87x"],
                 "fingerprint": r713["fingerprint"], "input_hashes": r713.get("input_hashes")},
        "r714": {"important_results_that_hold": r714["important_results_that_hold"],
                 "corrected_rounds": r714["corrected_rounds"], "downgraded": r714["downgraded"],
                 "corrected_by_r712_r713": col, "corrections_refreshed_by": r714.get("corrections_refreshed_by"),
                 "downgrades_marked": r714.get("downgrades_marked", []), "marked_lines": marked,
                 "input_hashes": r714.get("input_hashes")},
        "layer": {"sha256": hashlib.sha256(layer).hexdigest(), "manifest_text_sha256": hashlib.sha256(
            man_b.replace(b"\r\n", b"\n")).hexdigest(), "corrections": man["corrections"],
            "changed_records": man["changed_records"],
            "open_variant_records": man["open_variant_records"], "open_variants": man["open_variants"],
            "resolved_variant_records": man["resolved_variant_records"],
            "changelog_sha256": man["outputs"]["changelog.tsv"]},
        "source": f"reports/r711, r712, r713, r714, analysis/r714_round_inventory_results.txt and "
                  f"data/corpus_current/manifest.json as committed at {rev} (before R741 regenerated them)"}


# ---------------------------------------------------------------------------- R712's sandbox (R716's runner)

def sandbox_run(script: str, corpus: Path, tag: str, strict: bool = True) -> str:
    """The script's results file after a run in R712's sandbox on `corpus` (cached by script and corpus hash). With
    `strict` (the KU-RO rounds, as R716 ran them) a run that reads other outputs than the corpus and analysis scripts
    stops; R713's re-runs (R476, R479) are read as R713 reads them, without that check."""
    key = hashlib.sha256(f"{sha(ROOT / 'analysis' / script)}|{sha(corpus)}".encode()).hexdigest()[:16]
    out = RUNS / f"{Path(script).stem}_{tag}_{key}"
    res = out / "files" / "analysis" / (Path(script).stem + "_results.txt")
    if not res.exists():
        out.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "analysis" / "r712_synopsis_recheck.py"), "--sandbox",
                        str(ROOT / "analysis" / script), str(corpus), str(out)], cwd=ROOT, env=env, check=False,
                       capture_output=True)
        man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        if man.get("error") or not res.exists():
            raise RuntimeError(f"{script} on {tag}: {man.get('error')}")
        other = [r for r in man["reads"] if not r.endswith("inscriptions.json") and not r.startswith("analysis/r")]
        if other and strict:
            raise RuntimeError(f"{script} reads other outputs: {other}")
    return res.read_text(encoding="utf-8")


def parse(rnd: str, text: str) -> dict:
    out = {}
    for key, pat in PATTERNS[rnd].items():
        m = re.search(pat, text)
        out[key] = list(m.groups()) if m else None
    return out


def results_diff(before: str, after: str) -> dict:
    """Two results files' differing lines, aligned by difflib: every changed block, with the number of its first line
    on each side (1-based) and its lines without their indentation; and the counts of lines removed and added."""
    a, b = before.splitlines(), after.splitlines()
    blocks = [{"op": op, "before_from": i1 + 1, "after_from": j1 + 1,
               "before": [x.strip() for x in a[i1:i2]], "after": [x.strip() for x in b[j1:j2]]}
              for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
              if op != "equal"]
    return {"removed": sum(len(x["before"]) for x in blocks), "added": sum(len(x["after"]) for x in blocks),
            "blocks": blocks}


# ---------------------------------------------------------------------------- where the moves come from (post hoc)

def kinds(r741) -> dict:
    """Step G10's records by kind, from their change groups (KINDS): the tokens (R741-01 to R741-07: LACH Za 1, DRA Zg
    1, THE Zb 15, PE Zb 7, PE Zg 6, THE Zb 5, and PE Wy 5 and PE Zg 5 under R741-07). Every G10 record is of exactly one
    kind."""
    out = {k: sorted(rid for rid, spec in r741.TEXT.items() if set(spec["changes"]) <= set(groups))
           for k, groups in KINDS.items()}
    if sorted(r for v in out.values() for r in v) != sorted(r741.TEXT):
        raise AssertionError("a step G10 record is of no kind, or of two")
    return out


def token_swapped(base: dict, donor: dict, rids) -> str:
    """The text of `base` with the records `rids` carrying `donor`'s text and `base`'s own annotations (the 'r710'
    key), as R710 writes a layer: every field but 'r710' is the donor's, in the base record's key order."""
    lay = dict(base)
    for rid in rids:
        if set(base[rid]) - {"r710"} != set(donor[rid]) - {"r710"}:
            raise AssertionError(f"{rid}: the two layers' records do not have the same fields")
        lay[rid] = {key: (v if key == "r710" else donor[rid][key]) for key, v in base[rid].items()}
    return layer_text(lay)


def test_layers(before: dict, after: dict, r741) -> dict:
    """The post-hoc test layer's text: the layer before R741 with step G10's eight records carrying the new layer's
    text and R740's annotations (the token changes alone, the move of R741-07 included: both records take their new
    text). What it lacks of the new layer is R741's annotations: the corrections, variants and resolutions of those
    records, and every other variant and flag that R741 adds, resolves, replaces, moves, notes, withdraws or rewords."""
    k = kinds(r741)
    return {"tokens": token_swapped(before, after, k["the tokens"])}


def write_layer(tag: str, text: str) -> Path:
    """A test layer's file (rewritten only when its text differs). It is written inside the repository, in the
    gitignored folder TEST_LAYERS, and not under the run cache, where R738's adoption wrote its test layer: R689's
    main() prints its corpus's path relative to the repository and stops on a file outside it. R738's adoption was the
    first to run R711's rounds on the test layer, for the rounds whose values move, and none moved there; in R740
    thirteen did, R689 among them, and the first run of R740's adoption stopped on it. The run caches are keyed by the
    file's bytes, not by its path."""
    TEST_LAYERS.mkdir(parents=True, exist_ok=True)
    path = TEST_LAYERS / f"linear_a_current_{tag}.json"
    data = text.encode("utf-8")
    if not (path.exists() and path.read_bytes() == data):
        path.write_bytes(data)
    return path


def _r699_out(corpus: Path, tag: str) -> Path:
    key = hashlib.sha256(f"{sha(ROOT / R699)}|{sha(ROOT / R709)}|{sha(corpus)}".encode()).hexdigest()[:16]
    return RUNS / f"r699_{tag}_{key}.json"


def _r699_cmd(corpus: Path, tag: str) -> list:
    return [sys.executable, "-X", "utf8", str(ROOT / R709), "--single", "r699", f"{tag}0", str(corpus),
            str(_r699_out(corpus, tag))]


def r699_run(corpus: Path, tag: str) -> dict:
    """R699's label and entry-initial comparison on `corpus`: R709's single-round runner under string-hash seed 0, as
    R711 runs it (cached by the two scripts and the corpus hash)."""
    out = _r699_out(corpus, tag)
    if not out.exists():
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run(_r699_cmd(corpus, tag), cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if proc.returncode != 0 or not out.exists():
            raise RuntimeError(f"R699 on {corpus.name}: {proc.stderr[-2000:]}")
    res = json.loads(out.read_text(encoding="utf-8"))
    ei = res["result"]["results"]["entry_initial"]
    return {"label": res["labels"]["verdict"], **{k: ei[k] for k in R699_KEYS}}


def _r711_round_out(r709, rnd: str, corpus: Path | None, tag: str, seed: int, patches: dict) -> Path:
    parts = [rnd, tag, str(seed), sha(ROOT / R709), sha(ROOT / dict(r709.RERUN_ROUNDS)[rnd]),
             "baseline" if corpus is None else sha(corpus)] + [f"{a}={sha(p)}" for a, p in sorted(patches.items())]
    key = hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]
    return RUNS / "r711_rounds" / f"{rnd}_{tag}{seed}_{key}.json"


def r711_round_run(r709, rnd: str, corpus: Path | None, tag: str, seed: int, patches: dict) -> dict:
    """One of R711's rounds on `corpus` (None: the baseline) with R709's single-round runner under string-hash seed
    `seed` and the dependency files `patches`, as R711 runs it ({'labels', 'result', 'seconds'}, or {'error'} where the
    run fails, as R711 records a failed run); cached under LINA_R741_RUNS by R709's and the round's code, the corpus,
    the seed and the patch files."""
    out = _r711_round_out(r709, rnd, corpus, tag, seed, patches)
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".part")
        env = dict(os.environ, PYTHONHASHSEED=str(seed), PYTHONIOENCODING="utf-8")
        cmd = [sys.executable, "-X", "utf8", str(ROOT / R709), "--single", rnd, f"{tag}{seed}",
               "-" if corpus is None else str(corpus), str(tmp)] + [f"{a}={p}" for a, p in patches.items()]
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        if proc.returncode != 0 or not tmp.exists():
            return {"error": proc.stderr[-2000:]}
        tmp.replace(out)
    return json.loads(out.read_text(encoding="utf-8"))


def r709_job_cache(r709) -> dict:
    """R709's job cache, where R711 leaves its runs (keyed as R711's run_jobs keys them); empty when it is absent."""
    try:
        return json.loads((r709.RERUN_TMP_PARENT / "jobs_cache.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def r711_baseline(r709, rnd: str, seed: int, cache: dict) -> dict:
    """A round's baseline run under `seed`: R711's own, from R709's job cache (R711's key for a baseline job), or run
    here where the cache does not hold it."""
    key = "|".join([rnd, "raw", str(seed), "baseline", sha(BASELINE), sha(ROOT / dict(r709.RERUN_ROUNDS)[rnd]),
                    f"harness={r709.HARNESS_VERSION}"])
    return cache[key] if key in cache else r711_round_run(r709, rnd, None, "raw", seed, {})


def r711_test_row(r709, r711, rnd: str, corpus: Path, tag: str, cache: dict) -> dict:
    """R711's row values for one round on a test layer, computed as R711 computes them on the current corpus: the labels
    on each of the round's seeds (a dependency, R704 <- R701 and R707 <- R690, R687, runs on the same layer and seed
    first and is handed over as a patch file; a failed run gives None, as in R711), and the seed-0 p-values and powers
    that move against the round's baseline run (R709's numeric_changes; the first 40, and their number)."""
    seeds = r711.seeds_of(rnd)
    labels, first = [], None
    for s in seeds:
        patches, failed = {}, False
        for attr, dep in r709.DEPENDS.get(rnd, []):
            res = r711_round_run(r709, dep, corpus, tag, s, {})
            if "error" in res:
                failed = True
                break
            p = RUNS / "r711_rounds" / f"{dep}_{tag}{s}_for_{rnd}.json"
            text = json.dumps(res["result"], ensure_ascii=False)
            if not (p.exists() and p.read_text(encoding="utf-8") == text):
                p.write_text(text, encoding="utf-8")
            patches[attr] = p
        cur = {"error": "a dependency failed"} if failed else r711_round_run(r709, rnd, corpus, tag, s, patches)
        labels.append(cur.get("labels"))
        if first is None:
            first = cur
    base = r711_baseline(r709, rnd, seeds[0], cache)
    moved = r709.numeric_changes(base["result"], first["result"]) if "error" not in base and "error" not in first \
        else []
    return json.loads(json.dumps({"labels_current": labels, "moved_p_or_power": [[p, a, b] for p, a, b in moved[:40]],
                                  "n_moved": len(moved)}, ensure_ascii=False))


def _r703_diagnostic_cli(corpus: str, out_path: str) -> None:
    """Subprocess entry point (run under PYTHONHASHSEED 0): R711's post-hoc R703 diagnostic on `corpus`, that is, R703
    with R711's stand-in for its L4 lead, run by R709's run_round as R711's own entry point runs it on the current
    corpus."""
    r711 = _load("r711_for_r741_diagnostic_cli", R711)
    r709 = r711.r709
    r703 = _load("r703_for_r741_diagnostic_cli", r711.R703_REL)
    r709.RERUN_TMP_PARENT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=r709.RERUN_TMP_PARENT) as td:
        res, _, _ = r709.run_round("r741diag0", r711.R703_REL, Path(corpus), Path(td),
                                   {"lead_pk": r711._r703_stand_in(r703)})
    Path(out_path).write_text(json.dumps({"labels": r709.labels_of(res), "result": res}, ensure_ascii=False),
                              encoding="utf-8")


def r703_diagnostic_on(r709, r711, corpus: Path, tag: str) -> dict:
    """R711's post-hoc R703 diagnostic on a test layer, as R711's r703_diagnostic computes it on the current corpus: the
    labels, the p-values and powers that differ from R703's committed report (R709's numeric_changes; the first 40)
    and the L4 pairs. Cached under LINA_R741_RUNS by R709's, R711's and R703's code, the corpus and the source text
    of the entry point above, which makes the run. (R727's cache, like those of the adoptions since R728, is keyed
    by R727's script and the corpus alone: an edit of _r727_cli needs its cached runs removed.)"""
    entry = hashlib.sha256(inspect.getsource(_r703_diagnostic_cli).encode("utf-8")).hexdigest()
    key = hashlib.sha256("|".join([sha(ROOT / R709), sha(ROOT / R711), sha(ROOT / r711.R703_REL), sha(corpus),
                                   entry]).encode()).hexdigest()[:16]
    out = RUNS / "r711_rounds" / f"r703diag_{tag}_{key}.json"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".part")
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--r703-diagnostic",
                               str(corpus), str(tmp)], cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if proc.returncode != 0 or not tmp.exists():
            raise RuntimeError(f"R711's R703 diagnostic on {corpus.name}: {proc.stderr[-2000:]}")
        tmp.replace(out)
    diag = json.loads(out.read_text(encoding="utf-8"))
    committed = json.loads(r709.committed_json_path("r703").read_text(encoding="utf-8"))
    moved = r709.numeric_changes(committed, diag["result"])
    pairs = diag["result"]["L4_pk_two_witness"]["aligned"]
    return json.loads(json.dumps({
        "labels_current": diag["labels"], "moved_p_or_power": [[p, a, b] for p, a, b in moved[:40]],
        "pk_pairs": [{k: p[k] for k in ("PKZa11", "PKZa12", "confidence", "where", "differs", "current_PKZa11",
                                        "current_PKZa12", "damage_PKZa11", "damage_PKZa12")} for p in pairs]},
        ensure_ascii=False))


def r712_sources_run(corpus: Path, tag: str) -> dict:
    """R712's source rounds on `corpus`, with R712's runner (its sandbox, string-hash seed and parallel jobs; no source
    reads another's output, as R712's report records), cached under LINA_R741_RUNS: each claim's values as R712 reads
    them, and R712's post-hoc D1 (coverage over the actual lexical universe), D2 (the types that R572's ceiling is
    claimed on, against that universe) and D5 (that universe). A source may fail
    here only if its run on the new layer fails in R712's report too; its claims then have no values, as in R712."""
    m = _load("r712_for_r741_sources", "analysis/r712_synopsis_recheck.py")
    rep = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    if any(v["reads_source_rounds"] for v in rep["runs"].values()):
        raise AssertionError("an R712 source reads another source's output")
    m.RUNS_DIR = RUNS / "r712_sources"
    got = {s: r for (s, _), r in m.run_batch([(s, tag, corpus, {}) for s in rep["sources"]]).items()}
    errors = {s: r["error"][-300:] for s, r in got.items() if r.get("error")}
    failing_now = {row["source"] for row in rep["rows"] if row["current"] is None and row["run_errors"]}
    if set(errors) - failing_now:
        raise RuntimeError(f"R712's sources on {corpus.name}: {errors}")
    diag = m.post_hoc({s: {"current_dir": r["dir"]} for s, r in got.items()})
    return {"claims": {c["id"]: None if c["source"] in errors else m.values(c, m.results_text(got[c["source"]],
                                                                                               c["source"]))
                       for c in m.CLAIMS},
            "failed": sorted(errors),
            "D1": diag["D1_coverage_actual_denominators"], "D2": diag["D2_ceiling"],
            "D5": diag["D5_lexical_universe"]["current"]}


def r476_x2(text: str) -> dict:
    """R713's X2 values (R476's genre map), read as R713 reads them."""
    out = {}
    for k, pat in R476_X2.items():
        m = re.search(pat, text, re.M)
        out[k] = None if not m else m.group(1) if k == "zakros" else float(m.group(1))
    return out


def r479_x3(text: str) -> dict:
    """R713's X3 values (R479's livestock on cult supports), read as R713 reads them."""
    out = {}
    for k, pat in R479_X3.items():
        m = re.search(pat, text, re.M)
        out[k] = float(m.group(1)) if m else None
    out["za_cult_rows"] = len(re.findall(R479_ZA_ROWS, text, re.M))
    return out


def steps_of_move(*values) -> str:
    """The steps at which a value moves along PATH (the layer before R741, the test layer, the new layer), joined with
    ' + '; 'unchanged' where it moves at none."""
    return " + ".join(s for s, a, b in zip(STEPS, values, values[1:]) if a != b) or "unchanged"


def field_steps(fields, *layers: dict) -> str:
    moved = [f"{f} {steps_of_move(*(x[f] for x in layers))}" for f in fields if layers[0][f] != layers[-1][f]]
    return ", ".join(moved) or "unchanged"


def shared_lines(before: str, after: str, test: str) -> dict:
    """Two layers' results files: the lines found in only one of them (counted with repeats), and how many of those
    the test layer's file has beyond the other layer's count of the same line."""
    b, a, t = (collections.Counter(x.splitlines()) for x in (before, after, test))
    ob, oa = b - a, a - b
    return {"only_before": sum(ob.values()), "only_before_on_test": sum((ob & (t - a)).values()),
            "only_after": sum(oa.values()), "only_after_on_test": sum((oa & (t - b)).values())}


def _v(x) -> str:
    return f"{x:g}" if isinstance(x, float) else str(x)


def by_record(measure, before: dict, after: dict, rids: list, key) -> dict:
    """For a deterministic measure (a function of a layer dict): the records among `rids` that move `key` (a function of
    the measure's value, e.g. one word's count) when each alone takes its R741 form on the layer before R741."""
    v0 = key(measure(before))
    out = {}
    for rid in rids:
        lay = dict(before)
        lay[rid] = after[rid]
        v = key(measure(lay))
        if v != v0:
            out[rid] = v
    return out


# ---------------------------------------------------------------------------- R714's mark: R525 under R733's parsers

def r525_inputs(r733, m, name: str, data: dict, data_sha: str) -> dict:
    """R525's inputs on a layer under one of R733's parsers (`m`, from R733's load_r525): R733's pools_of, and each
    test's pool keyed by its tablets (H3's by its tablet pairs, 'A | B'). The hoisted control's tablets are recomputed
    with R525's own functions, as pools_of builds that pool, and checked against it. R733's guards refuse its registered
    targets' layers, by name and by their bytes (`data_sha`, the layer's sha256 as R710 writes it)."""
    r733.guard_data(name, data_sha)
    pools = r733.pools_of(m, name, data)
    keyed = {t: dict(zip(pools["tablets"][t], pools[t])) for t in ("H1", "H2", "H4")}
    g, hoisted = m.grouping_index, {}
    for t in r733.tablets_of(m, data):
        s = m.entry_commodity_sequence(t["entries"])
        if g(s) is not None:
            hoisted[t["tid"]] = s
    if list(hoisted.values()) != pools["H2_hoisted"]:
        raise AssertionError(f"{name}: the hoisted control's tablets do not rebuild its pool")
    keyed["H2_hoisted"] = hoisted
    keyed["H3"] = {f"{p['a']} | {p['b']}": [p["k"], p["tau"]] for p in pools["H3"]}
    return {"pools": pools, "keyed": json.loads(json.dumps(keyed))}


def inputs_moved(a: dict, b: dict) -> dict:
    """R525's inputs on two layers under one parser: for each test, its units on each layer, whether the two pools are
    the same list, and the tablets (pairs) whose entry differs, enters or leaves, with their values on each layer (None
    where a tablet is not in the pool); and the grain lead's counts and the administrative tablets on each layer."""
    out = {}
    for t in R525_TESTS:
        x, y = a["keyed"][t], b["keyed"][t]
        out[t] = {"units": [len(x), len(y)], "pool_equal": a["pools"][t] == b["pools"][t],
                  "moved": {k: [x.get(k), y.get(k)] for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)}}
    out["grain_lead"] = [a["pools"]["grain_lead"], b["pools"]["grain_lead"]]
    out["n_admin"] = [a["pools"]["n_admin"], b["pools"]["n_admin"]]
    return out


def r525_probe(r733, m, pools: dict, test: str, nperm: int, data_sha: str) -> dict:
    """One of R525's labelled tests on a layer's pools under parser L: R733's engine (run_test) on its own Random with
    R733's fresh seed for the test, at `nperm` shuffles; with the point label, the branch of R525's rule that gives it
    and the calls over p +/- 2 Monte Carlo SE (and, for H1, H2 and H4, the effect +/- 2 SE). Cached under
    LINA_R741_RUNS by R733's and R525's code, the layer, the test, the seed and the count."""
    seed = r733.FRESH["seeds"][test]
    key = hashlib.sha256(f"{text_sha(ROOT / R733)}|{r733.CODE['r525']['sha256']}|{data_sha}|L|{test}|{seed}|{nperm}"
                         .encode()).hexdigest()[:16]
    path = RUNS / "r525_parser_l" / f"{test}_{nperm}_{key}.json"
    if not path.exists():
        res = r733.run_test(m, test, pools, random.Random(seed), nperm)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(res) + "\n", encoding="utf-8", newline="\n")
    res = json.loads(path.read_text(encoding="utf-8"))
    return {**res, "seed": seed, "label": r733.label_of(test, res), "branch": r733.branch(test, res),
            "calls": r733.calls(test, res)}


def _on_layers(statuses: dict) -> str:
    """{'r731': 'HOLDS', 'r732': 'HOLDS'} -> "HOLDS on R731's and R732's layers" (R714's wording)."""
    by = collections.defaultdict(list)
    for layer, status in sorted(statuses.items()):
        by[status].append(f"{layer.upper()}'s")
    return ", ".join(f"{s} on {' and '.join(ls)} layer{'s' if len(ls) > 1 else ''}" for s, ls in by.items())


def r525_parser_l(layers: dict) -> dict:
    """R714's mark on R525's downgrade, checked on the new layer (post hoc), as R734's review checked it on R734's: R525's
    inputs under R525's committed parser and under R733's parser L on the layer before R741 and on the new layer
    (`layers`: tag -> layer dict), compared test by test and tablet by tablet; R525's four labelled tests under L on
    both layers (R733's engine and fresh seeds, at R525's own shuffle counts, or at R733's registered count for a test
    whose calls are not decided on one of the layers); C22's status under L on each layer (R733's rule: every
    combination of the calls), beside R733's registered statuses; and, for a test run at the registered count, whether
    its result on a layer equals R733's registered result on R732's layer (equal pools give equal results)."""
    r733 = _load("r733_for_r741", R733)
    mods = {p: r733.load_r525(p) for p in R525_PARSERS}
    shas = {tag: hashlib.sha256(layer_text(lay).encode("utf-8")).hexdigest() for tag, lay in layers.items()}
    inputs = {p: {tag: r525_inputs(r733, mods[p], tag, lay, shas[tag]) for tag, lay in layers.items()}
              for p in R525_PARSERS}
    pre, cur = R525_LAYERS
    moved = {p: inputs_moved(inputs[p][pre], inputs[p][cur]) for p in R525_PARSERS}
    rep = json.loads(R733_REPORT.read_text(encoding="utf-8"))
    probes, nperm, equal_r733 = {}, {}, {}
    for t in r733.LABELLED:
        n = r733.OWN["nperm"][t]
        res = {tag: r525_probe(r733, mods["L"], inputs["L"][tag]["pools"], t, n, shas[tag]) for tag in layers}
        if any(len(r["calls"]) > 1 for r in res.values()):
            n = r733.FRESH["nperm"]
            res = {tag: r525_probe(r733, mods["L"], inputs["L"][tag]["pools"], t, n, shas[tag]) for tag in layers}
        probes[t], nperm[t] = res, n
        if n == r733.FRESH["nperm"]:
            ref = rep["states"]["r732"]["L"]["fresh"][t]
            equal_r733[t] = {tag: all(r[k] == ref[k] for k in ref) for tag, r in res.items()}
    c22 = {tag: r733.decided(r733.c22_statuses({t: probes[t][tag]["calls"] for t in r733.COMMITTED_LABELS}))
           for tag in layers}
    return {"parsers": list(R525_PARSERS), "tests": list(R525_TESTS), "layers_sha256": shas,
            "units": {p: {tag: {t: len(inputs[p][tag]["keyed"][t]) for t in R525_TESTS} for tag in layers}
                      for p in R525_PARSERS},
            "inputs_moved": moved, "nperm": nperm, "probes": probes, "c22_under_L": c22,
            "equal_to_r733_registered_on_r732": equal_r733, "mark_premise_holds": c22[cur] == "HOLDS",
            "r733_registered": {"verdict": rep["verdict"], "L": rep["label_statuses"]["L"],
                                "calls_L_on_r732": rep["states"]["r732"]["L"]["calls"]},
            "design": {"engine": "R733's run_test, one Random per test with R733's fresh seed", "seeds": r733.FRESH["seeds"],
                       "own_counts": r733.OWN["nperm"], "registered_count": r733.FRESH["nperm"]}}


def r525_on_test_layer(test: dict, after: dict) -> dict:
    """Where R525's inputs move between the two layers: its inputs on the test layer against the new layer's, under
    both parsers (they must be equal: the two layers differ only in annotations, which R525's parsers do not read)."""
    r733 = _load("r733_for_r741_test_layer", R733)
    mods = {p: r733.load_r525(p) for p in R525_PARSERS}
    layers = {"tokens": test, "current": after}
    shas = {tag: hashlib.sha256(layer_text(lay).encode("utf-8")).hexdigest() for tag, lay in layers.items()}
    moved = {}
    for p in R525_PARSERS:
        inp = {tag: r525_inputs(r733, mods[p], tag, lay, shas[tag]) for tag, lay in layers.items()}
        moved[p] = inputs_moved(inp["tokens"], inp["current"])
    equal = all(not moved[p][t]["moved"] and moved[p][t]["pool_equal"] for p in R525_PARSERS for t in R525_TESTS)
    equal = equal and all(moved[p][x][0] == moved[p][x][1] for p in R525_PARSERS for x in R525_COUNTS)
    return {"layers_sha256": shas, "inputs_moved_test_to_new": moved, "equal_to_new_layer": equal}


def r525_moved_tablets(moved: dict) -> dict:
    """From inputs_moved's result under each parser: the tests whose pool moves and, for each, the tablets (H3: tablet
    pairs) whose entry differs, enters or leaves (an empty list where the pool moves in order alone); parsers and tests
    where nothing moves are left out. R740 was the first adoption since R732 that could move them (HT 154 and HT 97b
    are Haghia Triada tablets); none of step G10's records is one."""
    out = {}
    for p, mv in moved.items():
        tests = {t: sorted(mv[t]["moved"]) for t in R525_TESTS if mv[t]["moved"] or not mv[t]["pool_equal"]}
        if tests:
            out[p] = tests
    return out


# ---------------------------------------------------------------------------- R727 on the new layer

def _r727_cli(corpus: str, outdir: str) -> None:
    """Subprocess entry point: R727's module, unchanged, with its Linear A input and that input's pin pointed at
    `corpus` and its outputs at `outdir`. Every other pin is checked as registered."""
    corpus_p, out = Path(corpus), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    m = _load("r727_for_r741", "analysis/r727_davis_syllabotactic_controls.py")
    registered = m.PINS_LF[LA_PIN]
    m.PINS_LF = {k: v for k, v in m.PINS_LF.items() if k != LA_PIN}
    manifest = out / "manifest_for_r727.json"
    manifest.write_text(json.dumps({"outputs": {"linear_a_current.json": sha(corpus_p)}}), encoding="utf-8")
    m.LA_CURRENT, m.LA_MANIFEST = corpus_p, manifest
    real_check = m.check_pins

    def check_pins():
        pins = real_check()
        pins["repository_lf"] = {LA_PIN: text_sha(corpus_p), **pins["repository_lf"]}
        pins["registered_linear_a_pin"] = registered
        return pins

    m.check_pins = check_pins
    m.OUT_DIR, m.OUT_JSON = out, out / "r727.json"
    m.OUT_DRAWS, m.OUT_RESULTS = out / "r727_draws.json", out / "r727_results.txt"
    sys.argv = [str(ROOT / "analysis" / "r727_davis_syllabotactic_controls.py")]
    m.main()


def r727_pairs_of(m727, layer: dict) -> set:
    """R727's repository Linear A benchmark for a layer dict: the attested sign pairs of its Linear A words on R727's
    21-sign grid (R727: la_repo = pairs_of(la21)), as label pairs (its own functions; no run)."""
    path = RUNS / "r727_pairs_layer.json"
    path.write_bytes(layer_text(layer).encode("utf-8"))
    m727.LA_CURRENT = path
    docs, _ = m727.la_documents()
    inv = {v: k for k, v in m727.IDX21.items()}
    return {(inv[a], inv[b]) for a, b in m727.pairs_of([m727.indexed(x, m727.IDX21) for x in docs])}


def r727_rerun(corpus: Path) -> dict | None:
    """R727's report on `corpus` (cached by R727's script and the corpus hash); None when its local inputs are absent."""
    m = _load("r727_probe_for_r741", "analysis/r727_davis_syllabotactic_controls.py")
    if not (m.DAVIS_TABLES.exists() and m.LB_JS.exists()):
        return None
    key = hashlib.sha256(f"{sha(ROOT / 'analysis' / 'r727_davis_syllabotactic_controls.py')}|{sha(corpus)}".encode()
                         ).hexdigest()[:16]
    out = RUNS / f"r727_{key}"
    if not (out / "r727.json").exists():
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--r727", str(corpus),
                               str(out)], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        if proc.returncode != 0 or not (out / "r727.json").exists():
            raise RuntimeError(f"R727 on {corpus.name}: {proc.stderr[-2000:]}")
    return json.loads((out / "r727.json").read_text(encoding="utf-8"))


def r727_compare(old: dict, new: dict) -> dict:
    # A_LB_to_LA_repo is not here: its benchmark, the repository's Linear A pairs, is built from the Linear A corpus
    # (R727: la_repo = pairs_of(la21)), so it moves when the corpus's attested sign pairs move (R731's finding).
    la_free = ("A_LB_to_LA", "A_NONAME_to_LA", "A_COMPLETE_to_LA", "A_PY_to_LA", "A_KN_to_LA",
               "A10_LB_to_LA", "PC_KN_to_PY", "PC_PY_to_KN")
    moved_arms = {k: {"before": old["summary"][k], "after": new["summary"][k]} for k in old["summary"]
                  if old["summary"][k] != new["summary"].get(k)}
    moved_c = {k: {"before": old["stage_c"][k], "after": new["stage_c"][k]} for k in old["stage_c"]
               if old["stage_c"][k] != new["stage_c"].get(k)}
    return {"verdict_A": [old["verdict_A"], new["verdict_A"]], "verdict_B": [old["verdict_B"], new["verdict_B"]],
            "qualifiers": [old["qualifiers"], new["qualifiers"]],
            "rates_moved": {k: [old["rates"][k], new["rates"][k]] for k in old["rates"]
                            if old["rates"][k] != new["rates"].get(k)},
            "census_linear_a": [old["census"]["linear_a"], new["census"]["linear_a"]],
            "repo_LA_pairs": [old["sizes"]["benchmarks"]["repo_LA"], new["sizes"]["benchmarks"]["repo_LA"]],
            "arms_moved": moved_arms, "stage_c_moved": moved_c,
            "linear_a_free_arms_reproduce": all(old["summary"][k] == new["summary"][k] for k in la_free)
            and old["davis_comparisons"] == new["davis_comparisons"] and old["stage0"] == new["stage0"]}


def r727_moves(c: dict) -> bool:
    """Whether anything moves in one of r727_compare's comparisons: a verdict, a qualifier, a rate, an arm, a stage C
    value, the Linear A reading or the repository pairs."""
    return bool(c["rates_moved"] or c["arms_moved"] or c["stage_c_moved"]
                or any(x[0] != x[1] for x in (c["verdict_A"], c["verdict_B"], c["qualifiers"], c["census_linear_a"],
                                               c["repo_LA_pairs"])))


# ---------------------------------------------------------------------------- the sign reader's rescoring

def reader_classes(rs) -> dict:
    """The class lists of the readers whose readings are rescored (their work folders' data/index.json), where present."""
    out = {}
    for name, work in (("previous", rs.WORK), ("default", Path(DEFAULT_READER) if DEFAULT_READER else None)):
        idx = Path(work) / "data" / "index.json" if work is not None else None
        if idx is not None and idx.exists():
            out[name] = json.loads(idx.read_text(encoding="utf-8")).get("classes", [])
    return out


def rescore_all(corpora: dict, r741) -> dict | None:
    """tools/signreader/rescore.py's scoring of the stored held-out readings against each corpus (the baseline, the
    layer before R741, the test layer and the new layer), the held-out documents whose gold moves with R741, the gold of
    each step G10 record on the layer before R741, the test layer and the new layer (whether it moves or not), the gold
    signs that are new or gone in a G10 record, whether the readers' class lists hold the new ones, and whether the test
    layer's scores and gold are the new layer's; None when the readings are not on this machine."""
    sys.path.insert(0, str(ROOT / "tools" / "signreader"))
    rs = _load("rescore_for_r741", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    path = Path(DEFAULT_READER) / "results" / f"reader_eval_{DEFAULT_TAG}.json" if DEFAULT_READER else None
    if path is not None and path.exists():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["default_reader"] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r741", "current")] for d in sorted(docs)}
    out["gold_changed"] = {d: g for d, g in gold.items() if g[0] != g[1]}
    g9 = {d: [rs.sc.gold_tokens(d, data[c]) for c in PATH] for d in sorted(r741.TEXT)}
    out["g10_gold"] = {d: {"pre_r741": g[0], "tokens": g[1], "current": g[2], "moves": g[0] != g[2],
                          "held_out": d in docs} for d, g in g9.items()}
    new_signs = {d: sorted(set(g[2][0]) - set(g[0][0])) for d, g in g9.items()}
    gone_signs = {d: sorted(set(g[0][0]) - set(g[2][0])) for d, g in g9.items()}
    out["g10_new_gold_signs"] = {d: s for d, s in new_signs.items() if s}
    out["g10_gold_signs_gone"] = {d: s for d, s in gone_signs.items() if s}
    signs = sorted({s for v in out["g10_new_gold_signs"].values() for s in v})
    out["new_gold_signs_are_classes"] = {name: {s: s in cl for s in signs} for name, cl in reader_classes(rs).items()}
    scores_equal = all(out["readers"][tag]["tokens"] == out["readers"][tag]["current"] for tag in TAGS) and (
        "default_reader" not in out or out["default_reader"]["tokens"] == out["default_reader"]["current"])
    gold_equal = all(rs.sc.gold_tokens(d, data["tokens"]) == rs.sc.gold_tokens(d, data["current"])
                     for d in sorted(docs | set(r741.TEXT)))
    out["test_layer_equals_new_layer"] = scores_equal and gold_equal
    return json.loads(json.dumps(out, ensure_ascii=False))


# ---------------------------------------------------------------------------- consumers and translatedWords

def consumers() -> dict:
    """Tracked scripts in analysis/ and tools/ that name the current corpus (git ls-files; the file system if git is not
    available)."""
    try:
        files = set(subprocess.run(["git", "-C", str(ROOT), "ls-files", "analysis", "tools"], capture_output=True,
                                   text=True, check=True).stdout.split())
    except (OSError, subprocess.CalledProcessError):
        files = {p.relative_to(ROOT).as_posix() for d in ("analysis", "tools") for p in (ROOT / d).rglob("*.py")}
    files |= {n for n in CONSUMERS if (ROOT / n).exists()}          # this round's scripts, before they are committed
    hits = sorted(f for f in files if f.endswith(".py") and (ROOT / f).exists() and re.search(
        r"corpus_current|linear_a_current|r712\.CURRENT", (ROOT / f).read_text(encoding="utf-8", errors="replace")))
    return {"found": hits, "unclassified": [f for f in hits if f not in CONSUMERS],
            "classified_not_found": sorted(n for n in CONSUMERS if n not in hits)}


def _local_modules(rel: str, seen: set) -> None:
    """Add `rel` and, recursively, every local module it names to `seen`: a path under analysis/ or tools/, a module of
    those folders that it imports, or an analysis script named by its stem (as _load-style loaders do). Over-inclusive
    on purpose: a name in a docstring counts too."""
    if rel in seen or not (ROOT / rel).exists():
        return
    seen.add(rel)
    text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
    names = set(re.findall(r"(?:analysis|tools)/[\w/]+\.py", text))
    for mod in re.findall(r"^\s*(?:from|import)\s+(\w+)", text, re.M):
        names |= {f"{d}/{mod}.py" for d in ("analysis", "tools", "tools/signreader") if (ROOT / d / f"{mod}.py").exists()}
    names |= {f"analysis/{s}.py" for s in re.findall(r"\b(r\d{3}_\w+)\b", text) if (ROOT / "analysis" / f"{s}.py").exists()}
    for name in sorted(names):
        _local_modules(name, seen)


def translated_words_readers(r709=None) -> dict:
    """The scripts run on the current corpus: R711's rounds (R709's RERUN_ROUNDS), R712's sources (its committed
    report; R525 among them, which the parser-L check runs), R713's two re-runs on it, the KU-RO and KI-RO rounds, R717,
    R727 and the sign reader's rescoring. For each, the local modules it reaches (itself included) that name the field
    translatedWords; none is expected. R733's script, whose parsers and engine the parser-L check calls, is checked
    itself (whether its own text names the field; none is expected): the recursion above would follow every round its
    docstrings cite."""
    if r709 is None:
        r709 = _load("r709_for_r741_readers", "analysis/r709_plate_collation_errata.py")
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    lists = {"r711": [rel for _, rel in r709.RERUN_ROUNDS], "r712": [f"analysis/{s}.py" for s in r712["sources"]],
             "r713": list(R713_CURRENT), "kuro_kiro": [f"analysis/{s}" for s in SCRIPTS.values()],
             "other": list(OTHER_READERS)}
    scripts = sorted({s for v in lists.values() for s in v})
    reach = {}
    for s in scripts:
        seen: set = set()
        _local_modules(s, seen)
        hit = sorted(m for m in seen if "translatedWords" in (ROOT / m).read_text(encoding="utf-8", errors="replace"))
        if hit:
            reach[s] = hit
    harness = {R733: "translatedWords" in (ROOT / R733).read_text(encoding="utf-8", errors="replace")}
    return {"lists": {k: len(v) for k, v in lists.items()}, "n_scripts": len(scripts), "scripts": scripts,
            "missing": [s for s in scripts if not (ROOT / s).exists()], "read_translatedWords": reach,
            "harness_names_translatedWords": harness}


def label_readers(scripts: list) -> list:
    """Of the scripts run on the current corpus (translated_words_readers' list), those whose own text names one of the
    words that step G10 rewrites (G10_WORDS) exactly: the readers that can count those tokens differently after R741.
    Recorded, not a guard (the moves themselves are traced value by value)."""
    return [s for s in scripts if (ROOT / s).exists()
            and any(x in (ROOT / s).read_text(encoding="utf-8", errors="replace") for x in G10_WORDS)]


ANNOTATION_NEEDLES = (r"""["']r710["']""", r"open_variants|resolved_variants")


def annotation_readers(scripts: list) -> dict:
    """Of the scripts run on the current corpus (translated_words_readers' list), those that reach a local module
    (themselves included; _local_modules' recursion) whose text names the records' annotations: the key 'r710' in
    quotes, or its lists open_variants and resolved_variants. None is expected: it is the ground on which no re-run
    value should move between the test layer and the new layer, which differ in annotations alone. Recorded, not a
    guard: a value that did move there stops the run."""
    reach = {}
    for s in scripts:
        seen: set = set()
        _local_modules(s, seen)
        hit = sorted(m for m in seen if any(re.search(rx, (ROOT / m).read_text(encoding="utf-8", errors="replace"))
                                            for rx in ANNOTATION_NEEDLES))
        if hit:
            reach[s] = hit
    return reach


# ---------------------------------------------------------------------------- the word census and R717's check

def word_counts(corpus: dict) -> dict:
    """The standard damage filter's word counts (R687/R692/R698: a hyphen, every part a sign, no lacuna in the glyph,
    none of '[', ']', '?', '+'; the token and glyph lists in step) and R705's lexicon's (a hyphen, every part a sign)."""
    std, lex = collections.Counter(), collections.Counter()
    for rec in corpus.values():
        tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
        if len(tw) == len(gw):
            for t, g in zip(tw, gw):
                if "-" in t and LACUNA not in g and not any(ch in t for ch in "[]?+") and \
                        all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                    std[t] += 1
        for t in tw:
            if "-" in t and all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                lex[t] += 1
    return {"standard": std, "r705": lex}


def word_census(before: dict, after: dict) -> dict:
    """The standard damage filter's and R705's lexicon's types and tokens on the layer before R741 and on the new layer,
    with the types each loses and gains and the tokens that move (R732's adoption census)."""
    cb, ca = word_counts(before), word_counts(after)
    out = {}
    for name in ("standard", "r705"):
        a, b = cb[name], ca[name]
        out[name] = {"types": [len(a), len(b)], "tokens": [sum(a.values()), sum(b.values())],
                     "types_lost": sorted(set(a) - set(b)), "types_gained": sorted(set(b) - set(a)),
                     "tokens_moved": {t: [a.get(t, 0), b.get(t, 0)] for t in sorted(set(a) | set(b))
                                      if a.get(t, 0) != b.get(t, 0)}}
    return out


def r717_ty2(layer: dict) -> dict:
    """R717's check on TY 2, repeated on a layer: step E reads the numeral 84 where the baseline has 82."""
    tw = layer["TY2"]["transliteratedWords"]
    return {"84_read": "84" in tw, "82_gone": "82" not in tw, "holds": "84" in tw and "82" not in tw}


def invariants(before: dict, after: dict, log_before, log_after, r741) -> dict:
    """What moves between the layer before R741 and the new one. The text moves exactly in step G10's records, and
    outside the five text fields only the fields that a record's TEXT entry declares in 'metadata' move, with the
    declared values (R741-07: PEWy5's support, 'Tablet' -> 'Nodule'; its change-log row is a G10 row) (R732's step
    H is unchanged, so its rows move only in G10's records); the change log moves only by G10 rows and by the step H rows
    H_ROWS_GONE and H_ROWS_ADDED; the annotations move only in G10's records and in the records R741's tables annotate
    (its open variants, resolutions, notes on variants, variants replaced in place, variants moved (both records),
    withdrawn flags, reworded flags, flags whose kind changes and new flags), and every one of those moves; a record
    whose 'r710' key goes equals the baseline."""
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    annotated = sorted(r for r in after if after[r].get("r710") != before[r].get("r710"))

    def hrows(log, rid):
        return sorted((r[3], r[5]) for r in log.rows if r[0] == rid and r[1] == "H")
    h_moved = sorted(r for r in after if hrows(log_before, r) != hrows(log_after, r))
    expected = sorted(set(r741.TEXT) | set(h_moved))
    tables = (set(r741.OPEN_VARIANTS) | {u["record"] for u in r741.LAYER_UPDATES} | set(r741.RESOLVED_VARIANTS)
              | set(r741.RESOLUTION_UPDATES) | set(r741.FLAGS) | set(r741.FLAGS_REPLACED)
              | set(r741.VARIANTS_REPLACED) | set(r741.FLAGS_WITHDRAWN) | set(r741.KIND_CHANGES)
              | {m[x] for m in r741.VARIANTS_MOVED for x in ("from", "to")})
    # the fields outside 'r710' that move, record by record: the five text fields, and the fields that a record's TEXT
    # entry declares in 'metadata' (R741-07: PEWy5's support), with the declared old and new values
    fields = {r: {f: [before[r].get(f), after[r].get(f)] for f in sorted(set(before[r]) | set(after[r]))
                  if f != "r710" and before[r].get(f) != after[r].get(f)} for r in changed}
    declared = {r: {m[1]: [m[2], m[3]] for m in r741.TEXT[r].get("metadata", [])} for r in r741.TEXT}
    other_fields = {r: {f: v for f, v in fs.items() if f not in r741.TEXT_FIELDS} for r, fs in fields.items()}
    other_fields = {r: v for r, v in other_fields.items() if v}
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    bad_rows = [r for r in gained + lost if r[1] not in ("G10", "H")]
    h_lost = sorted((r[0], r[3]) for r in lost if r[1] == "H")
    h_gained = sorted((r[0], r[3]) for r in gained if r[1] == "H")
    dropped = sorted(r for r in after if "r710" in before[r] and "r710" not in after[r])
    return {"changed_records": changed, "expected_changed": expected,
            "text_moves_as_expected": changed == expected == sorted(r741.TEXT),
            "fields_outside_the_text": other_fields,
            "fields_move_as_expected": other_fields == {r: v for r, v in declared.items() if v},
            "h_moved_records": h_moved, "annotated_records": annotated,
            "annotations_move_as_expected": set(annotated) <= set(changed) | tables
            and (tables | set(r741.TEXT)) <= set(annotated),
            "changelog": {"gained": len(gained), "lost": len(lost),
                          "gained_by_class": dict(sorted(collections.Counter(r[1] for r in gained).items())),
                          "lost_by_class": dict(sorted(collections.Counter(r[1] for r in lost).items())),
                          "rows_of_other_classes": [list(r[:6]) for r in bad_rows],
                          "h_rows_lost": [list(x) for x in h_lost], "h_rows_gained": [list(x) for x in h_gained],
                          "holds": not bad_rows and h_lost == sorted(H_ROWS_GONE) and h_gained == sorted(H_ROWS_ADDED)
                          and len([r for r in gained if r[1] == "G10"]) == len([r for r in log_after.rows
                                                                               if r[1] == "G10"])},
            "r710_key_dropped": dropped,
            "r710_key_dropped_equal_baseline": all(content(after[r]) == base[r] for r in dropped)}


# ---------------------------------------------------------------------------- R714's corrections column

def r714_column_moves(before: dict, after: dict, marks: list) -> dict:
    """R714's corrections column (round -> text) before and after its refresh, with R714's marks (inventory.json's
    downgrades_marked): the rounds whose text moves; of them, those that move by the marks alone (the texts are equal
    once each mark's note is taken out of both) and those that move with R712 / R713's values. A mark is R714's own,
    written on a later registered round's verdict and the user's decision (since 2026-10-26: R525's downgrade, a
    notation artefact, citing R733), so a move by the marks alone is not a move of R741's corrections."""
    notes = collections.defaultdict(list)
    for m in marks:
        notes[m["round"]].append("; " + m["note"])

    def bare(rnd: str, text: str) -> str:
        for note in notes.get(rnd, ()):
            text = text.replace(note, "")
        return text
    moved = sorted(r for r in set(before) | set(after) if before.get(r) != after.get(r))
    alone = [r for r in moved if r in before and r in after and bare(r, before[r]) == bare(r, after[r])]
    return {"moved": moved, "by_marks_alone": alone, "with_values": [r for r in moved if r not in alone],
            "marks": list(marks)}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    if sha(CURRENT) != POST_R741_SHA:               # before anything is written or built
        raise SystemExit("the current corpus has moved on since R741 (R742 added step G11): R741's layers rebuild "
                         "with R710's build(with_r742=False), and its committed outputs stand")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r741_adoption", "analysis/r710_current_corpus.py")
    r741, r732 = r710.r741, r710.r732
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    w("=" * 78)
    w("R741 -- STEP G10 AND R741'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES")
    w("=" * 78)
    w()
    _, after, log_after, *_ = r710.build(with_r742=False)
    _, before, log_before, *_ = r710.build(with_r741=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r741.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R741_SHA, "the pre-R741 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r741.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R741_LOG_SHA, "the pre-R741 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inv = invariants(before, after, log_before, log_after, r741)
    assert inv["text_moves_as_expected"], (inv["changed_records"], inv["expected_changed"])
    assert inv["fields_move_as_expected"], inv["fields_outside_the_text"]
    assert inv["annotations_move_as_expected"], inv["annotated_records"]
    assert inv["changelog"]["holds"], inv["changelog"]
    assert inv["r710_key_dropped_equal_baseline"], inv["r710_key_dropped"]
    h_before = sum(1 for r in log_before.rows if r[1] == "H")
    edge = [sum(1 for r in lg.rows if r[1] == "H" and r[6] == r732.EDGE_REF) for lg in (log_before, log_after)]
    open_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("open_variants"))
    res_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("resolved_variants"))
    flags = [sum(len((r.get("r710") or {}).get("flags", [])) for r in lay.values()) for lay in (before, after)]
    k = kinds(r741)
    w(f"LAYER    step G10 adopted (the user's answers of 2026-11-29, and the lead's decisions on them; "
      f"{len(r741.DECISIONS)} entries of DECISIONS): G10 {manifest['corrections'].get('G10')} rows in "
      f"{len(r741.TEXT)} records ({', '.join(k['the tokens'])}: the tokens); H {h_before} -> "
      f"{manifest['corrections'].get('H')} "
      f"({len(log_after.held)} marks withheld, {len(log_before.held)} before; edge marks {edge[0]} -> {edge[1]})")
    w(f"         text moves in {len(inv['changed_records'])} records (step G10's); annotations move in "
      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: {len(inv['r710_key_dropped'])}")
    w("         fields outside the text that move (as TEXT's 'metadata' declares them: "
      f"{inv['fields_move_as_expected']}): " + ("; ".join(f"{r} {f} {a} -> {b}" for r, fs in
                                                        inv["fields_outside_the_text"].items()
                                                        for f, (a, b) in fs.items()) or "none"))
    w(f"         open variants in {open_recs} records (manifest {manifest.get('open_variant_records')}); variants "
      f"resolved in {res_recs} records (manifest {manifest.get('resolved_variant_records')}); flags {flags[0]} -> "
      f"{flags[1]} (R741's {sum(len(v) for v in r741.FLAGS.values())} new ones; "
      f"{sum(len(v) for v in r741.FLAGS_REPLACED.values())} reworded in place; "
      f"{sum(len(v) for v in r741.FLAGS_WITHDRAWN.values())} withdrawn; {len(r741.KIND_CHANGES)} of a new kind; "
      f"{sum(len(v) for v in r741.VARIANTS_REPLACED.values())} open variants replaced in place, "
      f"{len(r741.VARIANTS_MOVED)} moved with the text)")
    w(f"         change log: {inv['changelog']['gained']} rows gained ({inv['changelog']['gained_by_class']}), "
      f"{inv['changelog']['lost']} lost ({inv['changelog']['lost_by_class']}); only G10 and H rows move, the H rows "
      f"as R741's census found them: {inv['changelog']['holds']}")
    w("         step H rows gone: " + (", ".join(f"{r} {x}" for r, x in inv["changelog"]["h_rows_lost"]) or "none")
      + "; added: " + (", ".join(f"{r} {x}" for r, x in inv["changelog"]["h_rows_gained"]) or "none"))
    w(f"         current corpus sha256 {PRE_R741_SHA[:16]}... -> {sha(CURRENT)[:16]}... (the pre-R741 layer and its "
      f"change log rebuild byte for byte without R741)")
    ty2 = {"pre_r741": r717_ty2(before), "current": r717_ty2(after)}
    w(f"R717     TY 2 reads 84, not 82, on the new layer: {ty2['current']['holds']}")
    w("RESIDUE  R735's translated_words_residue knows no step G8, G9 or G10 and is not called here; R741's errata "
      "module runs it on R740's layer and the new one and records both (its report's translated_words)")
    w()
    # --- the test layer (post hoc) and the word census
    texts = test_layers(before, after, r741)
    tests = {tag: write_layer(tag, text) for tag, text in texts.items()}
    layer_dicts = {"pre_r741": before, **{t: json.loads(x) for t, x in texts.items()}, "current": after}
    rest_moves: list = []          # values that move between the test layer and the new layer: they stop the run

    def note(what: str, steps: str) -> None:
        if REST in steps:
            rest_moves.append(f"{what} ({steps})")
    wc = word_census(before, after)
    counts = {tag: word_counts(lay) for tag, lay in layer_dicts.items()}
    wc_steps = {}
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}")
        for t, (a, b) in c["tokens_moved"].items():
            vals = [counts[tag][name].get(t, 0) for tag in PATH]
            st = steps_of_move(*vals)
            note(f"words {name} {t}", st)
            recs = by_record(lambda lay: word_counts(lay)[name], before, after,
                             k[st] if st in k else sorted(r741.TEXT), lambda v, t=t: v.get(t, 0))
            wc_steps.setdefault(name, {})[t] = {"values": vals, "steps": st, "records": recs}
            w(f"         {t}: " + " | ".join(str(v) for v in vals) + f" -> {st}; records: "
              + (", ".join(f"{r} ({v})" for r, v in recs.items()) or "none alone"))
    w()
    # --- the KU-RO / KI-RO rounds in R712's sandbox
    corpora = {"baseline": BASELINE, "pre_r741": pre, "current": CURRENT}
    # the files handed to the sandbox: where no result moves, identical results alone could not tell a run on the new
    # layer from a second run on the old one (each run's cache key is derived from these bytes and its script's)
    ku_corpora = {tag: sha(path) for tag, path in corpora.items()}
    runs, same_text, text_diff, ku_texts = {}, {}, {}, {}
    for rnd, script in SCRIPTS.items():
        txts = ku_texts[rnd] = {tag: sandbox_run(script, path, tag) for tag, path in corpora.items()}
        runs[rnd] = {tag: parse(rnd, t) for tag, t in txts.items()}
        same_text[rnd] = txts["pre_r741"] == txts["current"]
        if not same_text[rnd]:
            text_diff[rnd] = results_diff(txts["pre_r741"], txts["current"])
    w("KU-RO / KI-RO ROUNDS on baseline | current before | current after:")
    w("  corpora handed to the sandbox (sha256): " + " | ".join(f"{v[:16]}..." for v in ku_corpora.values()))
    r397 = runs["r397"]
    w("  R397 closure rate: " + " | ".join(f"{v['closure'][0]}% ({v['closure'][1]}/{v['closure'][2]})"
                                          for v in r397.values()))
    r459 = runs["r459"]
    w("  R459 closing sections: " + " | ".join(f"{v['closing_sections'][0]}/{v['closing_sections'][1]} = "
                                               f"{v['closing_sections'][2]}%" for v in r459.values()))
    w("  R459 HT127b (sum, KU-RO, residual, status): " + " | ".join(" ".join(v["HT127b"]) for v in r459.values()))
    r533 = runs["r533"]
    w("  R533 KI-RO vs KU-RO medians and p: " + " | ".join(
        f"{v['kiro_median'][1]} vs {v['kuro_median'][1]}, p {v['kiro_vs_kuro'][1]}" for v in r533.values())
      + "; mass ratio " + " | ".join(v["mass_ratio"][0] for v in r533.values()))
    r558 = runs["r558"]
    w("  R558 HT34 KI-RO: " + " | ".join(v["HT34_kiro"][0] for v in r558.values())
      + "; verdict (e) unchanged: " + str(len({v["verdict_e"][0] for v in r558.values()}) == 1))
    w("  results file identical on the layer before R741 and the new layer: "
      + ", ".join(f"{x.upper()} {'yes' if v else 'NO'}" for x, v in same_text.items()))
    for rnd, d in text_diff.items():
        w(f"    {rnd.upper()}: {d['removed']} lines removed and {d['added']} added, in {len(d['blocks'])} places "
          "(aligned by difflib; before -> after):")
        for blk in d["blocks"]:
            if len(blk["before"]) == len(blk["after"]):
                for x, y in zip(blk["before"], blk["after"]):
                    w(f"      '{x}' -> '{y}'")
            else:
                for x in blk["before"]:
                    w(f"      removed: '{x}'")
                for y in blk["after"]:
                    w(f"      added: '{y}'")
    w()
    # --- R711-R714 before and after
    prev = json.loads(BEFORE.read_text(encoding="utf-8"))
    r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
    r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
    assert r711["input_hashes"]["current"] == r712["input_hashes"]["current"] == sha(CURRENT), "R711/R712 not regenerated"
    assert r713["input_hashes"]["current"] == sha(CURRENT), "R713 not regenerated"
    assert r714.get("corrections_refreshed_by") == "r741", "R714 not regenerated (--refresh-corrections r741)"
    lab_now = {r["round"]: r["labels_current"] for r in r711["rows"]}
    lab_moved = sorted(x for x, v in lab_now.items() if prev["r711"]["labels_current"].get(x) != v)
    w(f"R711     verdict {prev['r711']['verdict']} -> {r711['verdict']}; rounds whose current-corpus labels move: "
      f"{lab_moved or 'none'}")
    num_moved = {}
    for r in r711["rows"]:
        old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(r["round"], [])}
        new = {p: b for p, _, b in r["moved_p_or_power"]}
        d = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
        if d or prev["r711"]["n_moved"].get(r["round"]) != r["n_moved"]:
            num_moved[r["round"]] = {"n_moved": [prev["r711"]["n_moved"].get(r["round"]), r["n_moved"]], "values": d}
    w(f"         values of R711's seed-0 lists of p-values and powers that move: {sorted(num_moved) or 'none'}")
    w("           (the lists take every number whose key begins with p or holds 'power': some are counts, rates or "
      "percentiles; '= baseline': R711 lists no value there, because the current-corpus value equals the "
      "baseline's; at most four per round, the report has all)")
    for rnd, m in num_moved.items():
        vals = list(m["values"].items())
        for p, (a, b) in vals[:4]:
            w(f"           {rnd} {p}: {'= baseline' if a is None else f'{a:.4g}'} -> "
              f"{'= baseline' if b is None else f'{b:.4g}'}")
        if len(vals) > 4:
            w(f"           {rnd}: {len(vals) - 4} more of {len(vals)}")
    lex_old, lex_new = prev["r711"]["lexicons_r705"], next(r.get("lexicons") for r in r711["rows"] if r["round"] == "r705")
    w(f"         R705 Linear A lexicon on the current corpus: {lex_old['current']['LA_types']} types / "
      f"{lex_old['current']['LA_tokens']} tokens -> {lex_new['current']['LA_types']} / {lex_new['current']['LA_tokens']}")
    diag_old, diag_new = prev["r711"]["post_hoc_r703"], r711["post_hoc_r703"]
    diag_keys_moved = sorted(x for x in diag_old if diag_old[x] != diag_new.get(x))
    w(f"         R703 post-hoc diagnostic: labels equal the baseline's {diag_old['labels_equal']} -> "
      f"{diag_new['labels_equal']}; L4 pairs unchanged: {diag_old['pk_pairs'] == diag_new['pk_pairs']}")
    diag_was = {p: b for p, _, b in diag_old["moved_p_or_power"]}
    diag_is = {p: b for p, _, b in diag_new["moved_p_or_power"]}
    diag_vals = {p: [diag_was.get(p), diag_is.get(p)] for p in sorted(set(diag_was) | set(diag_is))
                 if diag_was.get(p) != diag_is.get(p)}
    w("           its p-values that move ('= committed': the value is that of R703's committed report, and R711 lists "
      "none): " + ("; ".join(f"{p} {'= committed' if a is None else f'{a:.4g}'} -> "
                              f"{'= committed' if b is None else f'{b:.4g}'}" for p, (a, b) in diag_vals.items())
                   or "none"))
    moved = {}
    for row in r712["rows"]:
        old = prev["r712"]["claims"].get(row["id"], {})
        if old.get("status") != row["status"] or old.get("current") != row["current"]:
            moved[row["id"]] = {"status": [old.get("status"), row["status"]], "current": [old.get("current"),
                                                                                           row["current"]]}
    w(f"R712     verdict {prev['r712']['verdict']} -> {r712['verdict']}; claims that move: {len(moved)}")
    for cid, m in moved.items():
        w(f"  {cid}: {m['status'][0]} -> {m['status'][1]}; {m['current'][0]} -> {m['current'][1]}")
    ph_moved = sorted(x for x, v in r712["post_hoc"].items() if prev["r712"]["post_hoc"].get(x) != v)
    w(f"         post-hoc diagnostics that move: {ph_moved or 'none'}")
    x_moved = {x: [prev["r713"][x], v] for x, v in (("X1_w_findspot_0", r713["X1"]["w_findspot_0"]),
                                                    ("X2_current", r713["X2"]["current"]),
                                                    ("X3_current", r713["X3"]["current"])) if prev["r713"][x] != v}
    w(f"R713     re-runs that move: {sorted(x_moved) or 'none'}")
    for x, (a, b) in x_moved.items():
        w(f"  {x}: {a} -> {b}")
    cur714 = {}
    with (ROOT / "reports" / "r714" / "current_results.tsv").open(encoding="utf-8", newline="") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            row = dict(zip(head, line.rstrip("\n").split("\t")))
            cur714[row["round"]] = row["corrected_by_r712_r713"]
    col = r714_column_moves(prev["r714"]["corrected_by_r712_r713"], cur714, r714["downgrades_marked"])
    col_moved = col["moved"]
    marks_before = prev["r714"].get("downgrades_marked") or []
    w(f"R714     important results that hold {prev['r714']['important_results_that_hold']} -> "
      f"{r714['important_results_that_hold']}; downgraded {prev['r714']['downgraded']} -> {r714['downgraded']}; "
      f"corrections column moves in: {col_moved or 'none'} (refreshed by {r714.get('corrections_refreshed_by')})")
    for m in col["marks"]:
        w(f"         R714 marks {m['round']}'s downgrade (R712 {m['claim']} {m['r712_status']}) as {m['mark']}, citing "
          f"{m['marked_by']}'s registered verdict {m['verdict']} ({m['decision']}): R714's mark, not a correction of "
          f"R741's; the same mark before this round: {m in marks_before}")
    w(f"         the column moves by R714's marks alone in: {col['by_marks_alone'] or 'none'}; with R712 / R713's values "
      f"on the new layer in: {col['with_values'] or 'none'}")
    # --- R714's mark, checked on the new layer: R525's inputs under R733's parsers
    r525 = r525_parser_l({"pre_r741": before, "current": after})
    w("R525     R714's mark, checked on the new layer (post hoc; R734's review asked it of every later adoption that "
      "keeps the mark):")
    w("         R525's inputs on the layer before R741 | the new layer (tablets per test; H3: tablet pairs), and the "
      "tablets whose entry moves:")
    for p in R525_PARSERS:
        mv = r525["inputs_moved"][p]
        w(f"  {p:<8} " + "; ".join(f"{t} {mv[t]['units'][0]} | {mv[t]['units'][1]}"
                                   + (f" (moves: {', '.join(mv[t]['moved'])})" if mv[t]["moved"] else "")
                                   for t in R525_TESTS))
    w("         R525's tests under L (R733's engine and fresh seeds; the calls over p +/- 2 SE, before | after): "
      + "; ".join(f"{t} {'/'.join(r525['probes'][t]['pre_r741']['calls'])} | "
                  f"{'/'.join(r525['probes'][t]['current']['calls'])} ({r525['nperm'][t]:,} shuffles)"
                  for t in r525["probes"]))
    w(f"         C22 under L: {r525['c22_under_L']['pre_r741']} | {r525['c22_under_L']['current']} (R733's registered "
      f"run: {_on_layers(r525['r733_registered']['L'])}); results equal to R733's registered ones on R732's layer: "
      + (", ".join(f"{t} {v['pre_r741']} | {v['current']}" for t, v in r525["equal_to_r733_registered_on_r732"].items())
         or "no test at the registered count"))
    w(f"         the premise of R714's mark holds on the new layer (C22 holds under L): {r525['mark_premise_holds']}")
    r525_moves = any(r525["inputs_moved"][p][t]["moved"] or not r525["inputs_moved"][p][t]["pool_equal"]
                     for p in R525_PARSERS for t in R525_TESTS) or any(   # or the counts beside the pools (R741-07)
        r525["inputs_moved"][p][x][0] != r525["inputs_moved"][p][x][1] for p in R525_PARSERS for x in R525_COUNTS)
    r525_where = r525_moved_tablets(r525["inputs_moved"])
    w("         R525's inputs that move (parser: test: tablets): " + ("; ".join(
        f"{p}: " + ", ".join(f"{t} {' / '.join(ts) or '(order only)'}" for t, ts in v.items())
        for p, v in r525_where.items()) or "none"))
    w("         R525's counts beside the pools (before | after): " + "; ".join(
        f"{p}: " + ", ".join(f"{x} {r525['inputs_moved'][p][x][0]} | {r525['inputs_moved'][p][x][1]}"
                             for x in R525_COUNTS) for p in R525_PARSERS))
    r525_tokens = r525_on_test_layer(layer_dicts["tokens"], after) if r525_moves else None
    if r525_tokens is not None:
        w(f"         R525's inputs move, so they are computed on the test layer too: equal to the new layer's under "
          f"both parsers: {r525_tokens['equal_to_new_layer']}")
        if not r525_tokens["equal_to_new_layer"]:
            rest_moves.append("R525's inputs (test layer -> new layer)")
    w()
    # --- where the moves come from (post hoc)
    layers = {"pre_r741": pre, **tests, "current": CURRENT}
    w("SOURCES  (post hoc): where the moves come from. Each moved value on three layers: the layer before R741 | with")
    w(f"         step G10's records, {', '.join(k['the tokens'])}, carrying the new layer's text and R740's annotations "
      f"({sha(tests['tokens'])[:16]}...) | the new layer.")
    w("         After '->', the steps at which the value (or an R712 claim's status) moves: the tokens, the rest (R741's "
      "annotations; a move there stops the run)")
    # R711's rounds whose labels or seed-0 values move, run on the test layer
    r711_src = {}
    rounds711 = sorted(set(lab_moved) | set(num_moved))
    if rounds711:
        r709m = r710.r709
        r711m = _load("r711_for_r741", R711)
        cache = r709_job_cache(r709m)
        rows_now = {r["round"]: r for r in r711["rows"]}
        for rnd in rounds711:
            row_t = r711_test_row(r709m, r711m, rnd, tests["tokens"], "tokens", cache)
            now = {key: rows_now[rnd][key] for key in ("labels_current", "moved_p_or_power", "n_moved")}
            labels = [prev["r711"]["labels_current"].get(rnd), row_t["labels_current"], now["labels_current"]]
            n = [prev["r711"]["n_moved"].get(rnd), row_t["n_moved"], now["n_moved"]]
            old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            tst = {p: b for p, _, b in row_t["moved_p_or_power"]}
            new = {p: b for p, _, b in now["moved_p_or_power"]}
            vals = {p: {"values": [old.get(p), tst.get(p), new.get(p)],
                        "steps": steps_of_move(old.get(p), tst.get(p), new.get(p))}
                    for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
            equal = row_t == now
            r711_src[rnd] = {"labels": {"values": labels, "steps": steps_of_move(*labels)},
                             "n_moved": {"values": n, "steps": steps_of_move(*n)}, "values": vals,
                             "test_row_equals_new_layer": equal, "seeds": list(r711m.seeds_of(rnd))}
            note(f"R711 {rnd} labels", r711_src[rnd]["labels"]["steps"])
            note(f"R711 {rnd} n_moved", r711_src[rnd]["n_moved"]["steps"])
            for p, v in vals.items():
                note(f"R711 {rnd} {p}", v["steps"])
            if not equal:
                rest_moves.append(f"R711 {rnd}: the test layer's row is not the new layer's")
            w(f"  R711 {rnd} labels -> {r711_src[rnd]['labels']['steps']}; values moved {n[0]} | {n[1]} | {n[2]} -> "
              f"{r711_src[rnd]['n_moved']['steps']}; the test layer's row equals the new layer's: {equal}")
            for p, v in list(vals.items())[:4]:
                w(f"           {p}: " + " | ".join("= baseline" if x is None else f"{x:.4g}" for x in v["values"])
                  + f" -> {v['steps']}")
            if len(vals) > 4:
                w(f"           {len(vals) - 4} more of {len(vals)} (the report has all)")
    else:
        w("  R711: no current-corpus label or seed-0 value moves, so no round runs on the test layer")
    diag_src = None
    if diag_keys_moved:
        diag_t = r703_diagnostic_on(r710.r709, _load("r711_for_r741_diagnostic", R711), tests["tokens"], "tokens")
        diag_tst = {p: b for p, _, b in diag_t["moved_p_or_power"]}
        vals = {p: {"values": [a, diag_tst.get(p), b], "steps": steps_of_move(a, diag_tst.get(p), b)}
                for p, (a, b) in diag_vals.items()}
        labels = [diag_old["labels_current"], diag_t["labels_current"], diag_new["labels_current"]]
        pairs = steps_of_move(diag_old["pk_pairs"], diag_t["pk_pairs"], diag_new["pk_pairs"])
        equal = all(diag_t[key] == diag_new[key] for key in ("labels_current", "moved_p_or_power", "pk_pairs"))
        diag_src = {"labels": {"values": labels, "steps": steps_of_move(*labels)}, "pk_pairs_steps": pairs,
                    "values": vals, "test_layer_equals_new_layer": equal}
        note("R711's R703 diagnostic labels", diag_src["labels"]["steps"])
        note("R711's R703 diagnostic L4 pairs", pairs)
        for p, v in vals.items():
            note(f"R711's R703 diagnostic {p}", v["steps"])
        if not equal:
            rest_moves.append("R711's R703 diagnostic: the test layer's values are not the new layer's")
        w(f"  R711's R703 diagnostic labels -> {diag_src['labels']['steps']}; L4 pairs -> {pairs}; the test layer's "
          f"values equal the new layer's: {equal}")
        for p, v in vals.items():
            w(f"           {p}: " + " | ".join("= committed" if x is None else f"{x:.4g}" for x in v["values"])
              + f" -> {v['steps']}")
    else:
        w("  R711's R703 diagnostic: nothing moves, so it is not run on the test layer")
    r699 = {tag: r699_run(path, tag) for tag, path in (("pre_r741", pre), ("current", CURRENT))}
    if r699["pre_r741"] != r699["current"]:
        r699 = {tag: r699_run(path, tag) for tag, path in layers.items()}
    else:
        r699 = {tag: r699["pre_r741" if tag != "current" else "current"] for tag in PATH}
    note("R699", steps_of_move(*r699.values()))
    w("  R699 label; entry-initial elements, Knossos and mainland shares, difference, p: " + " | ".join(
        f"{v['label']}; {v['elements']}, {v['share_kn']:.3f}, {v['share_mainland']:.3f}, {v['difference']:.3f}, "
        f"{v['p']:.3f}" for v in r699.values()) + " -> " + steps_of_move(*r699.values()))
    d1_moved = prev["r712"]["post_hoc"]["D1_coverage_actual_denominators"] != r712["post_hoc"][
        "D1_coverage_actual_denominators"]
    d5_moved = prev["r712"]["post_hoc"]["D5_lexical_universe"]["current"] != r712["post_hoc"]["D5_lexical_universe"][
        "current"]
    d2_moved = prev["r712"]["post_hoc"]["D2_ceiling"] != r712["post_hoc"]["D2_ceiling"]
    src712 = ({tag: r712_sources_run(path, tag) for tag, path in tests.items()}
              if moved or d1_moved or d2_moved or d5_moved else {})
    by_claim, runs712, status712 = {}, {}, {}
    m712 = _load("r712_for_r741_status", "analysis/r712_synopsis_recheck.py")
    claims712, rows712 = {c["id"]: c for c in m712.CLAIMS}, {row["id"]: row for row in r712["rows"]}
    source_of = {row["id"]: row["source"] for row in r712["rows"]}

    def status_of(cid: str, cur) -> str:
        row = rows712[cid]
        return m712.evaluate(claims712[cid], row["committed"], row["baseline_rerun"], cur,
                             [] if cur is not None else ["the run fails"])["status"]
    for cid, m in moved.items():
        vals = [m["current"][0] or {}, *(src712[t]["claims"][cid] or {} for t in tests), m["current"][1] or {}]
        by_claim[cid] = {x: {"values": [v.get(x) for v in vals], "steps": steps_of_move(*(v.get(x) for v in vals))}
                         for x in sorted(set(vals[0]) | set(vals[-1])) if vals[0].get(x) != vals[-1].get(x)}
        for x, v in by_claim[cid].items():
            note(f"R712 {cid} {x}", v["steps"])
            w(f"  R712 {cid} {x}: " + " | ".join(_v(y) for y in v["values"]) + f" -> {v['steps']}")
        states = ["fails" if m["current"][0] is None else "runs",
                  *("fails" if source_of[cid] in src712[t]["failed"] else "runs" for t in tests),
                  "fails" if m["current"][1] is None else "runs"]
        if len(set(states)) > 1:
            runs712[cid] = {"source": source_of[cid], "states": states, "steps": steps_of_move(*states)}
            note(f"R712 {cid} run", runs712[cid]["steps"])
            w(f"  R712 {cid} run of {source_of[cid]}: " + " | ".join(states) + f" -> {runs712[cid]['steps']}")
        assert [status_of(cid, m["current"][i]) for i in (0, 1)] == m["status"], (cid, m["status"])
        st = [m["status"][0], *(status_of(cid, src712[t]["claims"][cid]) for t in tests), m["status"][1]]
        if len(set(st)) > 1:
            status712[cid] = {"states": st, "steps": steps_of_move(*st)}
            note(f"R712 {cid} status", status712[cid]["steps"])
            w(f"  R712 {cid} status: " + " | ".join(st) + f" -> {status712[cid]['steps']}")
    d1 = d2 = d5 = None
    if src712:
        d1 = [prev["r712"]["post_hoc"]["D1_coverage_actual_denominators"], *(src712[t]["D1"] for t in tests),
              r712["post_hoc"]["D1_coverage_actual_denominators"]]
        for key in ("types", "tokens"):
            xs = [d[key] for d in d1]
            fs = field_steps(("read", "function", "opaque", "total"), *xs)
            note(f"R712 D1 {key}", fs)
            w(f"  R712 D1 {key}, read / function / opaque of all: " + " | ".join(
                f"{x['read']} / {x['function']} / {x['opaque']} of {x['total']}" for x in xs) + " -> " + fs)
        d5 = [prev["r712"]["post_hoc"]["D5_lexical_universe"]["current"], *(src712[t]["D5"] for t in tests),
              r712["post_hoc"]["D5_lexical_universe"]["current"]]
        fs = field_steps(("lexical_tokens", "types", "numerals", "damaged_lexical_dropped"), *d5)
        note("R712 D5", fs)
        w("  R712 D5 lexical tokens / types / numerals / damaged tokens dropped: " + " | ".join(
            f"{x['lexical_tokens']} / {x['types']} / {x['numerals']} / {x['damaged_lexical_dropped']}" for x in d5)
          + " -> " + fs)
        d2 = [prev["r712"]["post_hoc"]["D2_ceiling"], *(src712[t]["D2"] for t in tests),
              r712["post_hoc"]["D2_ceiling"]]
        fs = field_steps(("ceiling_types_claimed", "current_type_universe", "valid"), *d2)
        note("R712 D2", fs)
        w("  R712 D2 types that R572's ceiling is claimed on / the type universe / valid: " + " | ".join(
            f"{x['ceiling_types_claimed']} / {x['current_type_universe']} / {x['valid']}" for x in d2) + " -> " + fs)
    else:
        w("  R712: no claim, D1, D2 or D5 value moves, so its sources are not run on the test layer")
    x2 = x3 = None
    if "X2_current" in x_moved:
        x2 = [prev["r713"]["X2_current"], *(r476_x2(sandbox_run(Path(R713_CURRENT[0]).name, path, t, strict=False))
                                            for t, path in tests.items()), r713["X2"]["current"]]
        for x in R476_X2:
            if x2[0][x] != x2[-1][x]:
                note(f"R713 X2 {x}", steps_of_move(*(y[x] for y in x2)))
                w(f"  R713 X2 {x}: " + " | ".join(_v(y[x]) for y in x2) + " -> " + steps_of_move(*(y[x] for y in x2)))
    if "X3_current" in x_moved:
        x3 = [prev["r713"]["X3_current"], *(r479_x3(sandbox_run(Path(R713_CURRENT[1]).name, path, t, strict=False))
                                            for t, path in tests.items()), r713["X3"]["current"]]
        for x in (*R479_X3, "za_cult_rows"):
            if x3[0][x] != x3[-1][x]:
                note(f"R713 X3 {x}", steps_of_move(*(y[x] for y in x3)))
                w(f"  R713 X3 {x}: " + " | ".join(_v(y[x]) for y in x3) + " -> " + steps_of_move(*(y[x] for y in x3)))
    ku_test = {t: {rnd: sandbox_run(script, path, t) for rnd, script in SCRIPTS.items() if not same_text[rnd]}
               for t, path in tests.items()}
    ku = {rnd: {t: shared_lines(ku_texts[rnd]["pre_r741"], ku_texts[rnd]["current"], ku_test[t][rnd]) for t in tests}
          for rnd in SCRIPTS if not same_text[rnd]}
    ku_equal = {rnd: ku_test["tokens"][rnd] == ku_texts[rnd]["current"] for rnd in ku}
    for rnd, eq in ku_equal.items():
        if not eq:
            rest_moves.append(f"{rnd.upper()}'s results file (test layer -> new layer)")
    if ku:
        w("  KU-RO lines found in only one of the two layers' results files, and how many of them the test layer's file")
        w("        has beyond the other layer's count:")
        for r, v in ku.items():
            for t, a in v.items():
                w(f"        {r.upper()} on {t}: {a['only_before']} only before R741, {a['only_before_on_test']} of them "
                  f"on the test layer; {a['only_after']} only on the new layer, {a['only_after_on_test']}; the test "
                  f"layer's file is the new layer's: {ku_equal[r]}")
    excl = None
    if not same_text["r558"]:
        excl = []
        for t in (ku_texts["r558"]["pre_r741"], *(ku_test[x]["r558"] for x in tests), ku_texts["r558"]["current"]):
            mm = re.search(R558_EXCLUSIONS, t)
            excl.append(dict(zip(R558_FIELDS, (int(n) for n in re.findall(r"=(\d+)", mm.group(1))))) if mm else None)
        fs = field_steps(R558_FIELDS, *excl) if all(excl) else "?"
        note("R558 exclusions", fs)
        w("  R558 token exclusions (" + ", ".join(R558_FIELDS) + "): " + " | ".join(
            ", ".join(str(x[f]) for f in R558_FIELDS) if x else "?" for x in excl) + " -> " + fs)
    m727 = _load("r727_pairs_for_r741", "analysis/r727_davis_syllabotactic_controls.py")
    pairs = {tag: r727_pairs_of(m727, lay) for tag, lay in layer_dicts.items()}
    lost_p, gained_p = sorted(pairs["pre_r741"] - pairs["current"]), sorted(pairs["current"] - pairs["pre_r741"])
    pair_src = {}
    for p in lost_p + gained_p:
        vals = [p in pairs[tag] for tag in PATH]
        st = steps_of_move(*vals)
        note(f"R727 pair {'-'.join(p)}", st)
        recs = by_record(lambda lay: r727_pairs_of(m727, lay), before, after, k[st] if st in k else sorted(r741.TEXT),
                         lambda v, p=p: p in v)
        pair_src["-".join(p)] = {"present": vals, "steps": st, "records": sorted(recs)}
    w("  R727 repository benchmark pairs lost / gained against R740's layer: " + (
        "; ".join(f"{q} ({'lost' if q in ['-'.join(x) for x in lost_p] else 'gained'}) -> {v['steps']}, records "
                  f"{', '.join(v['records']) or 'none alone'}" for q, v in pair_src.items()) or "none"))
    marks714 = [{"round": m["round"], "claim": m["claim"], "marked_by": m["marked_by"], "verdict": m["verdict"],
                 "decision": m["decision"], "source": m["source"], "steps": "none"} for m in col["marks"]]
    for m in marks714:
        w(f"  R714 {m['round']}'s mark ({m['marked_by']}, {m['verdict']}) -> no step: R714 puts it on R712's {m['claim']} "
          f"row as regenerated on the new layer, from {m['marked_by']}'s registered verdict and {m['decision']} "
          f"({m['source']}), at none of R741's layer steps")
    w()
    # --- R727 on the new layer
    r727_old = json.loads(R727_REPORT.read_text(encoding="utf-8"))
    r727_r740 = json.loads(R740_R727.read_text(encoding="utf-8"))
    rep = r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": r727_compare(r727_old, rep), "vs_r740_rerun": r727_compare(r727_r740, rep)}
        cmp727["repo_pairs_vs_r740_layer"] = {"lost": ["-".join(p) for p in lost_p],
                                              "gained": ["-".join(p) for p in gained_p]}
        cmp727["test_layer_vs_new_layer"] = None
        if r727_moves(cmp727["vs_r740_rerun"]):              # it moves: R727 runs on the test layer too
            cmp727["test_layer_vs_new_layer"] = r727_compare(r727_rerun(tests["tokens"]), rep)
            if r727_moves(cmp727["test_layer_vs_new_layer"]):
                rest_moves.append("R727 (test layer -> new layer)")
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        cmp727 = prev_out.get("r727")
        w("R727     local inputs absent: the committed comparison is carried forward")
    if cmp727:
        for name, label in (("vs_registered", "R727's registered report (layer before F)"),
                            ("vs_r740_rerun", "R740's re-run (layer before R741)")):
            c = cmp727[name]
            w(f"R727     against {label}: verdict A {c['verdict_A'][0]} -> {c['verdict_A'][1]}; verdict B "
              f"{c['verdict_B'][0]} -> {c['verdict_B'][1]}; qualifiers {c['qualifiers'][0]} -> {c['qualifiers'][1]}")
            w(f"         Linear A reading: {c['census_linear_a'][0]} -> {c['census_linear_a'][1]}; repository "
              f"benchmark pairs (the corpus's attested sign pairs on the 21-sign grid) {c['repo_LA_pairs'][0]} -> "
              f"{c['repo_LA_pairs'][1]}")
            w(f"         arms that do not read the Linear A corpus reproduce exactly: {c['linear_a_free_arms_reproduce']} "
              f"(A_LB_to_LA_repo reads it through that benchmark)")
            w(f"         rates that move: {c['rates_moved'] or 'none'}")
            for x, v in list(c["arms_moved"].items()) + list(c["stage_c_moved"].items()):
                a, b = v["before"], v["after"]
                w(f"         {x}: fire {a['fire_present']:.3f} / {a['fire_21']:.3f} -> {b['fire_present']:.3f} / "
                  f"{b['fire_21']:.3f}; z_deg >= 2 {a['deg_fire']:.3f} -> {b['deg_fire']:.3f}")
        t727 = cmp727.get("test_layer_vs_new_layer")
        w("R727     against R740's re-run nothing moves, so it does not run on the test layer" if t727 is None else
          f"R727     on the test layer against the new layer: anything moves: {r727_moves(t727)}")
    w()
    # --- the sign reader's rescoring
    resc = rescore_all({"baseline": BASELINE, "pre_r741": pre, "tokens": tests["tokens"], "current": CURRENT}, r741)
    if resc is None:
        resc = prev_out.get("rescore")
        w("RESCORE  the stored readings are not on this machine: the committed values are carried forward")
    elif not resc["test_layer_equals_new_layer"]:
        rest_moves.append("the sign reader's scores or gold (test layer -> new layer)")
    if resc:
        w(f"RESCORE  held-out documents whose gold moves with R741: {sorted(resc['gold_changed']) or 'none'}")
        for d, (g0, g1) in resc["gold_changed"].items():
            w(f"  {d}: gold signs {len(g0[0])} -> {len(g1[0])}, numerals {len(g0[1])} -> {len(g1[1])}, words "
              f"{len(g0[2])} -> {len(g1[2])} (words lost: {', '.join(sorted(set(g0[2]) - set(g1[2]))) or 'none'})")
        w("         step G10's records' gold (before | after): " + "; ".join(
            f"{d}{' (held out)' if g['held_out'] else ''}: signs {len(g['pre_r741'][0])} | {len(g['current'][0])}, "
            f"numerals {len(g['pre_r741'][1])} | {len(g['current'][1])}, words {len(g['pre_r741'][2])} | "
            f"{len(g['current'][2])}; moves: {g['moves']}" for d, g in resc["g10_gold"].items()))
        w("         gold signs new in a step G10 record: " + (", ".join(
            f"{d} {', '.join(s)}" for d, s in resc["g10_new_gold_signs"].items()) or "none")
          + "; gone: " + (", ".join(f"{d} {', '.join(s)}" for d, s in resc["g10_gold_signs_gone"].items()) or "none")
          + f"; new ones a class of the readers: {resc['new_gold_signs_are_classes'] or 'none new, or no class lists'}")
        w(f"         the test layer scores and its gold are the new layer's: {resc['test_layer_equals_new_layer']}")
        for tag in TAGS:
            for kind in ("photo", "drawing"):
                vals = [resc["readers"][tag][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r741",
                                                                                           "current")]
                words = " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"], v["gold_words"]) for v in vals)
                nums = " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"], v["gold_nums"]) for v in vals)
                signs = " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"]) for v in vals)
                w(f"  {tag:<6} {kind:<7} words {words}")
                w(f"                 numerals {nums}; signs {signs}")
        if resc.get("default_reader"):
            for kind in ("photo", "drawing"):
                vals = [resc["default_reader"][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r741",
                                                                                            "current")]
                w(f"  default {kind:<7} words " + " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"],
                                                                               v["gold_words"]) for v in vals))
                w("                 numerals " + " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"],
                                                                             v["gold_nums"]) for v in vals)
                  + "; signs " + " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"])
                                            for v in vals))
        w("  (detected+lm+wb, baseline | current before | current after; tools/signreader/README.md quotes these cells)")
    w()
    if rest_moves:
        w("STOP     values move between the test layer and the new layer, which differ only in R741's annotations:")
        for x in rest_moves:
            w(f"  {x}")
        raise SystemExit("R741's adoption stops: a value moves between the test layer (step G10's tokens alone) and the "
                         "new layer, which differ only in annotations that no token reader reads: "
                         + "; ".join(rest_moves))
    w("SOURCES  each value that moves and is followed on the test layer moves there (step G10's tokens), and none moves "
      "between the test layer and the new layer. Followed, each where it moves: R711's rounds and its R703 diagnostic, "
      "R699, R712's claims and its diagnostics D1, D2 and D5, R713's X2 and X3, the KU-RO rounds' results files, "
      "R558's exclusions, R525's inputs, the word census, R727 and the sign reader's scores and gold. Not run there: "
      "R714's column, which quotes R712's and R713's values")
    w()
    cons = consumers()
    w(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): {len(cons['found'])}; "
      f"unclassified: {cons['unclassified'] or 'none'}")
    for f in cons["found"]:
        w(f"  {f}: {CONSUMERS.get(f, 'UNCLASSIFIED')}")
    twr = translated_words_readers(r710.r709)
    w()
    w(f"TRANSLATEDWORDS scripts run on the current corpus: {twr['n_scripts']} distinct ("
      + ", ".join(f"{x} {v}" for x, v in twr["lists"].items()) + "); missing: " + (", ".join(twr["missing"]) or "none"))
    w(f"         those that name translatedWords, themselves or in a local module they name: "
      f"{twr['read_translatedWords'] or 'none'}; R733's script (the parser-L check calls its functions) names it "
      f"itself: {twr['harness_names_translatedWords'][R733]}")
    lab = label_readers(twr["scripts"])
    w(f"LABELS   scripts run on the current corpus that name {' or '.join(G10_WORDS)} exactly, themselves or in a local "
      f"module they name: {len(lab)} (recorded, not a guard)" + (": " + ", ".join(lab) if lab else ""))
    ann = annotation_readers(twr["scripts"])
    w("ANNOTATIONS scripts run on the current corpus that name the records' annotations (the key 'r710', or "
      "open_variants or resolved_variants), themselves or in a local module they name: "
      + ("; ".join(f"{s} ({', '.join(v)})" for s, v in ann.items()) or "none") + " (recorded, not a guard)")
    result = {"round": "r741", "post_hoc": True, "adopted": "r741_first_editions_errata",
              "decisions": r741.DECISIONS,
              "changed_records": inv["changed_records"], "kinds": k,
              "annotated_records": inv["annotated_records"], "invariants": inv,
              "layer_sha256": {"pre_r741": PRE_R741_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r741": PRE_R741_LOG_SHA},
              "corrections_G10": manifest["corrections"].get("G10"), "corrections_H": manifest["corrections"].get("H"),
              "corrections_H_before": h_before, "withheld_h_marks": [len(log_before.held), len(log_after.held)],
              "edge_marks": edge, "open_variant_records": open_recs, "resolved_variant_records": res_recs,
              "flags": flags, "word_census": wc, "r717_ty2": ty2,
              "kuro_kiro_runs": runs, "kuro_kiro_corpora_sha256": ku_corpora,
              "kuro_kiro_results_identical_pre_vs_current": same_text,
              "kuro_kiro_results_diff": text_diff,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved,
                       "numbers_moved": num_moved, "r705_lexicon_current": [lex_old["current"], lex_new["current"]],
                       "r703_diagnostic_labels_equal": [diag_old["labels_equal"], diag_new["labels_equal"]],
                       "r703_diagnostic_moved": diag_keys_moved, "r703_diagnostic_values": diag_vals},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": moved,
                       "post_hoc_moved": ph_moved},
              "r713": {"moved": x_moved},
              "r714": {"important_results_that_hold": [prev["r714"]["important_results_that_hold"],
                                                       r714["important_results_that_hold"]],
                       "downgraded": [prev["r714"]["downgraded"], r714["downgraded"]], "column_moved": col_moved,
                       "column_moved_by_marks_alone": col["by_marks_alone"],
                       "column_moved_with_values": col["with_values"], "marks": col["marks"],
                       "marks_as_before": col["marks"] == marks_before},
              "r525_parser_l": r525, "r525_moved": r525_where, "r525_test_layer": r525_tokens,
              "sources_of_moves": {"path": list(PATH), "steps": list(STEPS),
                                   "layers_sha256": {x: sha(v) for x, v in tests.items()},
                                   "r711": r711_src, "r711_r703_diagnostic": diag_src, "r699": r699,
                                   "r712_claims": by_claim, "r712_runs": runs712,
                                   "r712_status": status712, "r712_D1": d1, "r712_D2": d2, "r712_D5": d5,
                                   "r713_X2": x2, "r713_X3": x3, "kuro_lines": ku, "kuro_test_equals_new": ku_equal,
                                   "r558_exclusions": excl, "words": wc_steps, "r727_pairs": pair_src,
                                   "r714_marks": marks714, "moves_at_the_rest": rest_moves},
              "r727": cmp727, "rescore": resc, "consumers": cons, "translated_words_readers": twr,
              "label_readers": lab, "annotation_readers": ann,
              "input_hashes": {"before_r741.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r741_module": text_sha(ROOT / "analysis" / "r741_first_editions_errata.py")}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--r727":
        _r727_cli(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 3 and sys.argv[1] == "--r703-diagnostic":
        _r703_diagnostic_cli(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 2 and sys.argv[1] == "--snapshot-before":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        BEFORE.write_text(json.dumps(snapshot_before(sys.argv[2]), ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8", newline="\n")
        print(f"{BEFORE.relative_to(ROOT).as_posix()} written from the reports committed at {sys.argv[2]}")
    else:
        main()
