"""
R733 -- R525'S ENTRY-ORDERING TESTS WITH A NOTATION-AWARE PARSER
================================================================

The registered script. docs/R733_R525_NOTATION_REGISTRATION.md, committed before it, fixes the design: the parser and
its sensitivity variant, the inputs, the controls and gates, the Monte Carlo computation, the outcome labels and their
readings, and the files the run writes. This script implements that document; where they differ, the document governs.
The parsers, pools, engine, label rules, gates, readings, census and rendering are the design-phase prototype's
(LINA_R733_INPUTS, r733_prototype.py; its sha256 is in the document's file table), which ran every control and the
synthetic pipeline before registration.

Why. R732's adoption found that R712's C22, R525's entry-ordering claim, fails on R732's layer, and traced the failure
to R732's notation meeting R525's parser: R525 marks a line damaged only when one of its tokens holds the lacuna glyph
U+1076B, and its commodity lexicon names OVIS but not QI, the sheep sign R732 writes at HT 38. The user's decision of
2026-10-23: re-test R525 with a notation-aware parser on R731's and R732's layers, registered before running.

The parsers. R525's module is executed from its pinned blob under a fixed module name, with two of its functions
wrapped: build_entries (the damage flag is recomputed by the parser's rule; R525's own U+1076B flag is kept) and
commodity_base (a token that is exactly QI after R525's norm and strip is answered first, as OVIS). main() and every
helper look both names up in the module, so nothing else changes: the seed, the shuffle counts, the order of the tests,
the pools, the statistics, the labels and their thresholds, the report writer.
  original  R525 as committed: a line is damaged when one of its tokens holds U+1076B (the reference)
  L         also when a token without '+' holds '[?]'; QI is the commodity OVIS. L's label is R733's verdict.
  LB        L, and also when a token without '+' holds '[' or ']' outside a '[?]': a registered sensitivity with no
            weight in the verdict
A damaged line is skipped, as before, from H1, H2, the hoisted control and H4; H3 and the grain lead do not read it.

The run, in the registered order. A gate that fails stops the run, and no label under an arm is written unless every
gate passes; the results file then records the gate and its mismatch.
  1. The notation census of the three layers (line features only; no pool, mean or p).
  2. The controls (gates 1 to 6): G1, every pinned file read from the object database by its blob, with its sha256 and
     its blob at the pinned path and revision checked, and the committed reports holding the registered labels and
     design; R712's evaluate against R733's status function; the unit checks (the rules on fabricated values, the two
     damage predicates on the README's forms, the document's Registered constants and Inputs tables against the
     script); PC1, R525's main() under every parser on the baseline reproduces R525's committed results file (the
     corpus line excepted) and the arms' pools equal the original's; PC2, the positive control, the baseline written in
     the current layers' notation (S_L with lost signs, S_B with breaks, both with CAP written QI); ENGINE, the fresh
     stream's engine replays R525's own stream on the baseline's pools. A failure of PC1, PC2 or ENGINE is
     CONTROL_FAILS; a failure of another gate is RUN_STOPPED (<gate>).
  3. Only when every control passes, the target section (R731's and R732's layers): the original parser's own stream
     (G6: R712's C22 labels and R732's recorded quantities) and R732's stream (G7); the arms' pools, with G8 (H3's pairs
     and taus identical under the three parsers) and G9 (H2's pools equal up to a renaming of commodities with HT 38
     the only relabelled tablet, H4's pools equal, H1's differing only in the listed records) checked before any
     statistic under an arm; the registered fresh stream (one Random per test, FRESH's seeds, 1,000,000 shuffles) on
     the baseline once (its pools are the same under the three parsers; asserted) and on both layers under every
     parser, with G8 and G9 asserted on its results (a G9 failure under L stops the run; under LB it only withholds
     LB's label); only then the arms' own streams and R732's stream under the arms; the calls (each with its branch of
     R525's rule, and every label it takes over p +/- 2 SE and effect +/- 2 SE), C22's statuses, L's label and LB's,
     the verdict, its qualifiers and the readings (the document's, verbatim); A1 (the baseline with the damage L reads
     on R731's layer) and A2 (single-tablet removals for H2 and H4), reported only.
R525's own stream: every main() runs unchanged in a fresh interpreter under PYTHONHASHSEED=0, 16 runs (PC1's three,
PC2's six, the two layers under the three parsers, A1). Where an own-stream call differs from the fresh-stream call, the
fresh call is the registered one and the difference is reported.

Usage: r733_r525_notation_retest.py [--synthetic [--nperm fresh=N,r732=N,fragility=N]] [--jobs N]
  (no flag)    The registered run, on the targets. Its first run is the registered run, committed whatever it gives.
               Outputs, UTF-8 with LF line ends: analysis/r733_r525_notation_retest_results.txt (the transcript,
               rendered from the report alone), reports/r733/notation_retest.json, reports/r733/notation_census.json and
               R525's results file of each own-stream run in reports/r733/r525_runs/ (16 files, with R525's corpus line,
               a machine path, replaced by a portable one). A second run reproduces every output byte for byte.
  --synthetic  Every gate but G6 and G7 (they read the targets' committed values), G9 reported without stopping, and
               the whole target section with S_L and S_B standing in for R731's and R732's layers, at the registered
               shuffle counts or at the reduced ones --nperm gives (R525's own stream always runs at its own counts).
               The guard refuses R731's and R732's layers outside the registered run, by name and by their bytes (see
               guard()). Outputs go to the run cache's folder synthetic_run (file names prefixed synthetic_), never to
               reports/r733/ or the transcript's path.
  --jobs N     The fresh-stream tasks (one test of one state; A2 one test of one pool) and the own-stream runs go to
               child interpreters under PYTHONHASHSEED=0, N at a time. Each test draws from its own seeded Random, so no
               output depends on N; with --jobs 1 (the default) the tasks run in this process. Every child checks that
               it runs the code the run started with (the script's LF sha256, which the report records); an own-stream
               child also checks its data file's sha256.
Exit status: 0 when the run reaches a verdict; 1 for CONTROL_FAILS or RUN_STOPPED (<gate>); 2 when the run does not
complete (an error that is not a gate's). In every case the report and the transcript are written: a stopped or
unfinished run records the phase it reached and the gate or error, with no machine path, and its outputs keep only the
own-stream files of the gates' runs (PC1, PC2, the original parser on both layers), never an arm's or A1's.
Run cache: LINA_R733_RUNS (default data/intake/local/r733_runs, gitignored) holds the layers' bytes as the files R525's
main() reads, the synthetic layers (their sha256 in the report), R525's raw results files (R525's OUT_PATH lies in the
run cache and is never R525's committed results file; asserted), the child tasks, the census as text, the timings, the
logs (logs/run_<mode>.log, appended as the run goes, and each child's stderr) and the --synthetic outputs. Run every job
at the lowest CPU priority; the children inherit it.

Firewall. R733 re-measures R525's own statistics with a parser that reads one more damage notation and names one more
sign. It names no value, reading, language or affiliation, and it does not test whether entries are sorted beyond what
R525's tests measure.
"""
from __future__ import annotations

import argparse
import ast
import collections
import concurrent.futures
import contextlib
import functools
import hashlib
import io
import itertools
import json
import math
import os
import platform
import random
import re
import subprocess
import sys
import threading
import time
import traceback
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = "docs/R733_R525_NOTATION_REGISTRATION.md"
DOC = ROOT / DOC_PATH
DOC_SHA256_LF = "c35ae8513d0ed4375cf365121b46ee6619af49be5941c08c7351f261486a1dde"   # as committed in 36f22b1
SCRIPT_PATH = "analysis/r733_r525_notation_retest.py"
# the code this process runs (read as it starts): the report records it, and every child interpreter checks it
SCRIPT_SHA256_LF = hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
OUT_DIR = ROOT / "reports" / "r733"
OUT_JSON = OUT_DIR / "notation_retest.json"
OUT_CENSUS = OUT_DIR / "notation_census.json"
OUT_R525_RUNS = OUT_DIR / "r525_runs"
OUT_RESULTS = ROOT / "analysis" / "r733_r525_notation_retest_results.txt"
RUNS = Path(os.environ.get("LINA_R733_RUNS", ROOT / "data" / "intake" / "local" / "r733_runs"))
SYNTHETIC_RUN = "synthetic_run"        # the --synthetic outputs, in the run cache

REV_R731 = "55d2e7aadc95d5d75a6c5b49ec36041aef476e45"
REV_R732 = "394ce8551dee35e3e0b9690046a9f9da783bba34"

# the three layers, pinned by git blob and sha256 (the bytes as committed; the corpus files are -text)
LAYERS = {
    "baseline": {"path": "data/lineara.xyz/inscriptions.json", "rev": REV_R732,
                 "blob": "6ff14f80409d03216b77dcb6d54a6f2a35443fe7",
                 "sha256": "630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4"},
    "r731": {"path": "data/corpus_current/linear_a_current.json", "rev": REV_R731,
             "blob": "1c8002192f8fdbe10cbd2adf063c23b02ef76265",
             "sha256": "6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e"},
    "r732": {"path": "data/corpus_current/linear_a_current.json", "rev": REV_R732,
             "blob": "2d2cbf13d0bd91df8ac60a8b922cdd8d14fa0dc4",
             "sha256": "1300f4e619e7641e101a1ccbb578af4feb2131905d723e78b095a5b9b29b5232"},
}
# code and committed results, read by blob (their blobs are LF, so the sha256 of the blob is the LF text sha256)
CODE = {
    "r525": {"path": "analysis/r525_entry_ordering_conventions.py", "rev": REV_R732,
             "blob": "80f41c81745a980dddbc9f5dbde04eafc2e558b6",
             "sha256": "a787ada75a8969cd574eff2d1f449f30311784d6d7c60afa288acc8cfa452738"},
    "r525_results": {"path": "analysis/r525_entry_ordering_conventions_results.txt", "rev": REV_R732,
                     "blob": "10c234ec2867e9d37a6abdf29282e08c9069d227",
                     "sha256": "2b2c35b4043ee151e871544cbb56e96e4b64bc4f4a3bd2e1bcba6a3058883aad"},
    "r712": {"path": "analysis/r712_synopsis_recheck.py", "rev": REV_R732,
             "blob": "919cb1ec01228f5cb7cb3755b30f2446f0223ed1",
             "sha256": "2ab93b7b433f3b79e37f92135ccce7c834f8559d3eaad2806da6b509b01be7bd"},
}
# the committed values G6 and G7 compare with
REPORTS = {
    "r712_on_r731": {"path": "reports/r712/synopsis_recheck.json", "rev": REV_R731,
                     "blob": "6c07525d641c83d6c157b64354d137abf9f3272e",
                     "sha256": "e4a30f4dce41a37bcea8f2184c954a2365424a6af98d1245250cd6a5cf75e8bb"},
    "r712_on_r732": {"path": "reports/r712/synopsis_recheck.json", "rev": REV_R732,
                     "blob": "40204d319aae729a483e50e8941844c0216fe586",
                     "sha256": "977a1c8ab06c01531bbae145d9da0ff0ca6a367c3936be97f58c6d060054f69c"},
    "r732_adoption": {"path": "reports/r732/current_corpus_adoption.json", "rev": REV_R732,
                      "blob": "1bcb09e22eb30c976df8d934069655d6d0aea9e7",
                      "sha256": "dc20606c1cc1a8c2db656462461a55b7f672b617ee8e365caa4c06d18cf0b08a"},
}
TARGETS = ("r731", "r732")          # the registered targets: scored only by the registered run

LACUNA = "\U0001076B"
LEXICON = {"QI": "OVIS"}            # the lexicon addition (L and LB)
PARSERS = ("original", "L", "LB")
ARMS = ("L", "LB")
DECIDING_ARM = "L"                  # the verdict is L's label; LB is a sensitivity
TESTS = ("H1", "H2", "H2_hoisted", "H4", "H3")
LABELLED = ("H1", "H2", "H4", "H3")  # R525 labels these; the hoisted control has no label
# R525's own stream: random.seed(525) at import, then H1, H2, the hoisted control and H4 at 20,000 shuffles and the
# roster null (H3) at 50,000, in that order, from one stream
OWN = {"seed": 525, "nperm": {"H1": 20000, "H2": 20000, "H2_hoisted": 20000, "H4": 20000, "H3": 50000}}
# the registered fresh stream: one Random per test, the same seeds on every layer and for every parser
FRESH = {"nperm": 1000000, "seeds": {"H1": 7330001, "H2": 7330002, "H2_hoisted": 7330003, "H4": 7330004, "H3": 7330005}}
# R732's post-hoc fresh stream (H2, H4), replayed (G7: the original parser reproduces R732's values)
R732_FRESH = {"nperm": 100000, "seeds": {"H2": 7320002, "H4": 7320004}}
# A2, fragility: single-tablet removals for H2 and H4 (reported only)
FRAGILITY = {"nperm": 100000, "seeds": {"H2": 7330002, "H4": 7330004}}
THRESHOLDS = {"n_min": 8, "p_supported": 0.01, "effect_supported": 0.10, "p_rejected": 0.05, "effect_rejected": 0.05,
              "tau_supported": 0.2}
SE_WIDTH = 2
COMMITTED_LABELS = {"H1": "REJECTED", "H2": "SUPPORTED", "H3": "UNDETERMINED", "H4": "UNDETERMINED"}
# G9: the records whose H1 quantities may differ between R731's and R732's layers under each arm (from the census)
G9_H1_RECORDS = {"L": ["HT6b", "HT10a", "HT17", "HT49a", "HT115b", "TY2", "ZA22"],
                 "LB": ["HT6b", "HT10a", "HT17", "HT49a", "TY2", "ZA22"]}
G9_H2_RELABEL = ["HT38"]            # CAP on R731's layer, QI (OVIS) on R732's: the only literal H2 difference allowed
SHEEP_GOAT = ("QI", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "*21F", "*21M", "*22F", "*22M", "*23M", "BOS",
              "BOSm", "SUS", "SUSm", "*85", "*21", "*22", "*23")
WORDDIV = "\U00010101"
# the census's token kinds, printed for every layer with zero counts included
TOKEN_KINDS = ("U+1076B only", "U+1076B in a token", "[?] outside '+'", "[?] inside '+'", "[ ] outside '+'",
               "[ ] inside '+'", "break or restoration bracket outside '+'", "edge bracket inside '+'",
               "'?' alone (R525: punctuation)", "'?' outside '[?]', bare '?' excepted")
ARM_LABELS = ("NOTATION_ARTEFACT", "FAILS_UNDER_NOTATION", "MOVED_BY_CORRECTIONS", "UNDECIDED")
LB_WITHHELD = "not computed (G9)"   # LB's label when G9 fails under LB (LB has no weight in the verdict)
STOP_NOTE = "no label under an arm was computed"
# The run's phases, in order: logged as the run goes, and recorded with a stop or an unfinished run. From the registered
# fresh stream on, the arms' fresh-stream results may exist in the run cache (--jobs N keeps each task's result there),
# so a stop or an error there says so beside STOP_NOTE (FRESH_STARTED_NOTE). From the arms' own streams on, R525's
# results files under an arm (each with its VERDICT lines) may exist there too, so a stop or an error there cannot
# state STOP_NOTE; it states ARMS_STARTED_NOTE instead.
PHASES = ("census", "controls", "target section: the original parser's own stream and R732's stream (G6, G7)",
          "target section: the arms' pools (G8, G9)", "target section: the registered fresh stream (G8, G9)",
          "target section: the arms' own streams, R732's stream under the arms, A1 and A2",
          "target section: the calls, statuses, labels and readings", "outputs")
FRESH_PHASE = PHASES[4]
ARM_LABEL_PHASES = PHASES[5:]
FRESH_STARTED_NOTE = (STOP_NOTE + "; the arms' fresh-stream results may exist in the run cache, and they are not in "
                                  "the outputs")
ARMS_STARTED_NOTE = ("the arms' own streams had started: R525's results files under an arm may exist in the run cache, "
                     "and they are not in the outputs")
DID_NOT_COMPLETE = "none, the run did not complete"     # the printed verdict of a run an error ended (no verdict)
GATE_FAILURE_EXCEPTIONS = ("G1", "G6")   # gates that can also fail as a raised check (a pin, a committed report's hash)
EXIT = {"verdict": 0, "stopped": 1, "did not complete": 2}
# the document's Readings, verbatim (its lines as written), printed with the verdict; the round's test compares them
# with the document (test 2)
READING_SECTION = "## Readings (printed with the verdict)"
READINGS = {
    'NOTATION_ARTEFACT': """\
**NOTATION_ARTEFACT.**
- *What it means*: with the lost-sign notation read as damage and QI named, R525's committed calls hold on the current
  corpus, on R731's and R732's layers. Under `L`, R732's corrections do not reach H2 or H4 (G9). So the failure of
  R712's C22 on R732's layer, and with it R714's downgrade of R525, came from R525's parser not reading R732's
  notation, not from R732's corrections. For H2 and H4 that half was fixed by the census; the run decided only that C22
  holds at `L`'s level. For H2 and H4 the two layers are one computation (G9), so their agreement is not a
  replication.
- *What it does not mean*:
  - That C22 is robust: its calls turn on few records (PC2, R732's decomposition; A2 counts them).
  - That entries are free-order: R525's tests have never had a positive control (no planted ordering signal was put
    through them; R688's rule), so their REJECTED and UNDETERMINED labels are not evidence of absence.
  - That R712's FAILS row is wrong as a record of what R525's committed code reads. R733 edits no other round's
    output; whether R714 marks the downgrade as a parser artefact is the user's call.
  - That R525 reads the current corpus as it reads the baseline otherwise: the readings under (c) are part of the
    label, as they are of the original parser's HOLDS on R731's layer.
""",
    'FAILS_UNDER_NOTATION': """\
**FAILS_UNDER_NOTATION.**
- *What it means*: with `[?]` read as damage and QI named, R525's committed calls fail on the current corpus, on both
  layers alike. R732's move is not the cause: under `L` its corrections do not reach H2 or H4. When the original
  parser's registered-stream status on R731's layer is HOLDS, the cause is the lines that `L` reads as damaged and
  R525's committed run read as intact (on R731's layer `L` and the original parser differ only there). On R731's layer
  they are 37 lines: 33 aligned with a baseline line whose damage the baseline keeps in its glyph field or writes as a
  divider (29 dividers, 4 of them on the commodity lines HT 62+73 .2, HT 68 .1, KH 7a .10 and KH 11 .1; 3 lost signs
  kept only in the glyph field; HT 29 .2), and 4 in records the baseline run does not analyse or splits differently.
  R732's layer has the same 37 and 15 more (the six Q1 joins, which R525 read as damaged on R731's layer and three of
  them on the baseline; the six lost signs G4 adds; the three breaks G4 rewrites as lost signs). When that status is
  FAILS or UNDECIDED (ORIGINAL_NOT_REPLICATED is printed), R525's calls already fail or sit on the line on R731's
  layer without the notation read, and the run does not attribute the failure to those lines. Either way R714's
  downgrade stands. Whether the failure bears on R525's baseline result is A1's question: if A1 FAILS, the baseline's
  own content fails once the damage it keeps at those 33 lines in its glyph field or as a divider is read; if A1
  HOLDS, the failure also needs the current layers' other content; if A1 is UNDECIDED, it says neither. For H2 and H4
  the two layers are one computation (G9), so their agreement is not a replication.
- *What it does not mean*:
  - That R731's or R732's corrections moved R525.
  - That entries are, or are not, sorted (R688).
  - That `L` is a better damage test for ordering. It applies R525's own rule that any damaged token removes its line,
    so it also removes lines whose commodity (and on three of the four the quantity) is legible: on all four commodity
    lines that `L` adds, the `[?]` sits in the name.
  - That the calls moved far. R525's H2 and H4 calls sit near its lines (under the original parser on R731's layer, H2
    p 0.00762 against 0.01 on R732's fresh stream; H4 moved by single tablets in R732's decomposition), so a reading
    that removes a few lines can move them. A2 counts how many single tablets each call turns on.
""",
    'MOVED_BY_CORRECTIONS': """\
**MOVED_BY_CORRECTIONS.**
- *What it means*: under `L`, C22's status differs between R731's and R732's layers, both decided. By G9 this can come
  only from H1 or H3. H1's inputs differ at the lost signs G4 adds where both editions print one (HT 6b .3, HT 49a .12,
  TY 2 .3, .9, .10 and .11), at HT 115b .6 (a break that G4 rewrites as two lost signs) and at three numerals G4
  corrects (HT 10a .7, HT 17 .1, ZA 22 .6); H3's names differ at HT 6b .3 and TY 2 .5–.6, under every parser. The
  direction is printed: if C22 holds on R731's layer and fails on R732's, R714's downgrade rests on these corrections;
  if the reverse, they restore the committed calls.
- *What it does not mean*: that the corrections are wrong, or that the absence of entry ordering is shown. The calls
  that move are R525's calls near its own lines.
""",
    'UNDECIDED': """\
**UNDECIDED.** A status that would decide the label sits within 2 Monte Carlo SE of R525's thresholds at 1,000,000
shuffles. R525's C22 is then on its lines on the current corpus with the notation read, and neither label is evidence
(R699's precedent).
""",
    'CONTROL_FAILS': """\
**CONTROL_FAILS.** A control failed, so the parser does not do what this registration says; no arm is read.
""",
    'RUN_STOPPED': """\
**RUN_STOPPED.** The inputs, the machinery or the census are not the registered ones; no arm is read.
""",
    '`LB` (sensitivity)': """\
**`LB` (sensitivity).** `LB` reads 464 lines more than `L` on R731's layer and 461 on R732's. Every aligned one keeps
its damage on the baseline only in the glyph field (390 and 386; 74 are in records not aligned, and on R732's layer
one, KH 79 .2, is flagged by R525 on the baseline). Its label measures R525 with the glyph field's damage read, a
question this registration does not ask, and no control calibrates it. `L`'s break and lost-sign asymmetry, the
reason for `LB`, has no input to H2 or H4 (G9). When `L` and `LB` differ, the difference is reported, not resolved.
""",
    'R731_MOVED (per arm)': """\
**R731_MOVED (per arm).** The arm moves R525's calls on R731's layer through lines that R525's committed run also
read as intact (for `L`, the 37 lines above). It does not mean that R731's corrections were wrong.
""",
    'A HOLDS by starvation': """\
**A HOLDS by starvation.** A HOLDS in which H4 is UNDETERMINED because it has fewer than 8 tablets is printed as such:
that is not the committed reason for H4 (p 0.0224 with 14 tablets). H3's committed UNDETERMINED is itself the n < 8
branch (6 pairs).
""",
    'ORIGINAL_NOT_REPLICATED': """\
**ORIGINAL_NOT_REPLICATED.** R712's rows came from R525's one stream. If the registered stream does not repeat them,
the qualifier says so; the labels above still use the registered stream.
""",
}
# how the transcript's first line names the mode
MODE_TITLES = {"registered": "the registered run",
               "synthetic": "--synthetic: S_L and S_B stand in for R731's and R732's layers; not the registered run",
               "dev": "development"}
# scheduling only (--jobs starts the costliest tasks first; no result depends on it): microseconds per shuffle of each
# test on the baseline's pools at the lowest priority (the design phase's fresh stream), and one R525 main()
SHUFFLE_US = {"H1": 924, "H2_hoisted": 203, "H2": 129, "H4": 35, "H3": 14}
OWN_RUN_US = 35e6

# The process's role. Only the registered run (main() without --synthetic) and the child interpreters it starts with
# --registered score R731's and R732's layers; --synthetic, the tests and any other import leave "registered" False,
# and guard() refuses the targets.
RUN = {"registered": False, "jobs": 1, "mode": "dev", "phase": None}
TIMINGS: dict = {}                  # seconds per task and phase: written to the run cache only
_LOG = {"fh": None, "lock": threading.Lock()}   # the run's log in the run cache (open while run() runs)


class GateFailure(Exception):
    def __init__(self, gate: str, detail: str):
        super().__init__(f"{gate}: {detail}")
        self.gate, self.detail = gate, detail


def log(msg: str) -> None:
    """A progress line on stdout and, during a run, appended (LF) to the run cache's log."""
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    with _LOG["lock"]:
        print(line, flush=True)
        if _LOG["fh"] is not None:
            _LOG["fh"].write(line + "\n")
            _LOG["fh"].flush()


def set_phase(name: str) -> None:
    assert name in PHASES, name
    RUN["phase"] = name
    log(f"R733 ({RUN['mode']}): {name}")


# ---------------------------------------------------------------------------------------------------- inputs, pins

def git(*args: str, text: bool = False):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True, text=text).stdout


def blob_bytes(spec: dict) -> bytes:
    """A pinned file read from the object database by its blob, with its sha256 and its path at the pinned revision
    checked (G1). A blob or revision git cannot read is a G1 failure too; git's own message (it can name machine paths)
    is left out of the detail."""
    try:
        raw = git("cat-file", "blob", spec["blob"])
        at = git("rev-parse", f"{spec['rev']}:{spec['path']}", text=True).strip()
    except subprocess.CalledProcessError as e:
        raise GateFailure("G1", f"{spec['rev'][:12]}:{spec['path']}: blob {spec['blob']} or its revision is not in the "
                                f"object database (git exit {e.returncode})") from None
    except OSError as e:
        raise GateFailure("G1", f"{spec['rev'][:12]}:{spec['path']}: git could not be run "
                                f"({type(e).__name__})") from None
    if hashlib.sha256(raw).hexdigest() != spec["sha256"]:
        raise GateFailure("G1", f"{spec['path']}: blob {spec['blob']} does not hash to {spec['sha256']}")
    if at != spec["blob"]:
        raise GateFailure("G1", f"{spec['rev'][:12]}:{spec['path']} is blob {at}, not {spec['blob']}")
    return raw


def check_pins(include_reports: bool = False) -> dict:
    out = {}
    groups = [("layer", LAYERS), ("code", CODE)] + ([("report", REPORTS)] if include_reports else [])
    for kind, specs in groups:
        for name, spec in specs.items():
            blob_bytes(spec)
            out[f"{kind} {name}"] = f"{spec['rev'][:12]}:{spec['path']} blob {spec['blob']} sha256 {spec['sha256']}"
    return out


def write_lf(path: Path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def json_text(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def write_json(path: Path, obj) -> None:
    write_lf(path, json_text(obj))


def sha_lf(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def lexical(path) -> Path:
    """An absolute, normalized path, computed without touching the filesystem. Path.resolve() is not used for the run
    cache: on Windows a non-strict resolve() of a path whose folder another thread is creating can come back with a
    '\\\\?\\' prefix, which a containment check then rejects (the --jobs threads create the run cache's folders)."""
    return Path(os.path.abspath(path))


def in_run_cache(path) -> bool:
    return lexical(RUNS) in lexical(path).parents


def cache_path(*parts: str) -> Path:
    """A path in the run cache (asserted to lie in it; the check is lexical, so that --jobs threads can ask for paths
    while others create the folders)."""
    path = lexical(lexical(RUNS) / Path(*parts))
    assert in_run_cache(path), f"{path.name}: outside the run cache"
    return path


def layer_file(name: str) -> Path:
    """The layer's committed bytes as the file R525's main() reads, in the run cache."""
    path = cache_path("layers", f"{name}.json")
    raw = blob_bytes(LAYERS[name])
    if not path.exists() or path.read_bytes() != raw:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return path


_LAYERS: dict = {}


def layer_data(name: str) -> dict:
    """One pinned layer, read by blob (G1), once per process."""
    if name not in _LAYERS:
        _LAYERS[name] = json.loads(blob_bytes(LAYERS[name]).decode("utf-8"))
    return _LAYERS[name]


def load_layers() -> dict:
    """The three layers, read by blob (G1), once per process."""
    return {k: layer_data(k) for k in LAYERS}


def guard(layer: str) -> None:
    """The design phase's guard, kept: no R525 pool or statistic on a registered target outside the registered run
    (main() without --synthetic, or a child interpreter it starts with --registered); --synthetic, the tests and any
    other import are refused. It checks the layer's name (pools_of, run_main, the own-run child, source_data,
    a1_flags); guard_data() checks the bytes, so that a target's layer cannot be scored under another name."""
    if layer in TARGETS and not RUN["registered"]:
        raise SystemExit(f"refused: {layer} is a registered target; only the registered run scores it")


def guard_data(layer: str, sha: str) -> None:
    """The guard on the data: bytes with a target's pinned sha256 are scored only as that target (and so only by the
    registered run), and a pinned layer's name only with its pinned bytes."""
    for t in TARGETS:
        if sha == LAYERS[t]["sha256"]:
            guard(t)
            if layer != t:
                raise SystemExit(f"refused: the data scored as {layer} are {t}'s layer")
    if layer in LAYERS and sha != LAYERS[layer]["sha256"]:
        raise GateFailure("G1", f"{layer}: the data do not hash to its pinned sha256 {LAYERS[layer]['sha256']}")


def corpus_line(name: str, sha: str | None = None) -> str:
    """The portable line that replaces R525's 'Corpus: <machine path>'."""
    if name in LAYERS:
        s = LAYERS[name]
        return f"Corpus: {name} = {s['rev'][:12]}:{s['path']} blob {s['blob']} sha256 {s['sha256']}"
    return f"Corpus: {name} (a synthetic layer written by R733) sha256 {sha}"


def exec_blob_module(spec: dict, name: str) -> types.ModuleType:
    """A module executed from a pinned blob under a fixed name, registered in sys.modules, with __file__ set to its
    repository path (R712's ROOT is read from it). The caller's global random state is kept (R525 seeds it at
    import)."""
    src = blob_bytes(spec).decode("utf-8")
    mod = types.ModuleType(name)
    mod.__file__ = str(ROOT / spec["path"])
    sys.modules[name] = mod
    state = random.getstate()
    try:
        exec(compile(src, mod.__file__, "exec"), mod.__dict__)
    finally:
        random.setstate(state)
    return mod


# ---------------------------------------------------------------------------------------------------- the parsers

def lost_sign(tok) -> bool:
    """L: a token that holds no '+' and holds '[?]' (the layer's illegible or lost sign)."""
    return isinstance(tok, str) and "+" not in tok and "[?]" in tok


def break_mark(tok) -> bool:
    """LB adds: a token that holds no '+' and holds '[' or ']' outside a '[?]' (a break at the word's edge, a
    restoration edge, a damaged space)."""
    if not isinstance(tok, str) or "+" in tok:
        return False
    rest = tok.replace("[?]", "")
    return "[" in rest or "]" in rest


DAMAGE_RULES = {"original": (), "L": (lost_sign,), "LB": (lost_sign, break_mark)}
_MODULES: dict = {}


def load_r525(parser: str, extra: frozenset = frozenset(), tag: str | None = None) -> types.ModuleType:
    """R525's module from its blob under the fixed name r733_r525_<tag or parser>, with the parser's two changes.
    `extra` (A1 only) flags further (record, line index) pairs as damaged."""
    assert parser in PARSERS
    name = f"r733_r525_{tag or parser}"
    if name in _MODULES:
        return _MODULES[name]
    m = exec_blob_module(CODE["r525"], name)
    m.R733_PARSER = tag or parser
    m.R733_BASE, m.R733_EXTRA = parser, frozenset(extra)      # what a child interpreter needs to rebuild this module
    rules = DAMAGE_RULES[parser]
    if rules or extra:
        orig_build = m.build_entries

        def build_entries(tid, tw):
            ents = orig_build(tid, tw)          # R525's entries; its damage flag holds the U+1076B lines
            for e in ents:
                if not e.damaged and (any(rule(t) for rule in rules for t in e.raw) or (tid, e.line_idx) in extra):
                    e.damaged = True
            return ents
        m.build_entries = build_entries
    if parser != "original":
        orig_cb = m.commodity_base

        def commodity_base(tok):
            if isinstance(tok, str) and m.norm(tok).strip() in LEXICON:
                return LEXICON[m.norm(tok).strip()]
            return orig_cb(tok)
        m.commodity_base = commodity_base
    _MODULES[name] = m
    return m


def flags(raw: list, damaged_by_r525: bool) -> dict:
    """A line's damage flag under each parser."""
    toks = [t for t in raw if isinstance(t, str)]
    return {p: damaged_by_r525 or any(rule(t) for rule in DAMAGE_RULES[p] for t in toks) for p in PARSERS}


# ---------------------------------------------------------------------------------------------------- R525's own run

_OWN_CACHE: dict = {}
OWN_OUTPUTS: dict = {}                   # each own-stream run's results file as the run writes it, by file name
OWN_RUN_GATE_EXIT = 3                    # a child's exit code for a GateFailure (its JSON on stderr)


def r525_out_path(name: str) -> Path:
    """R525's OUT_PATH for one main(): in the run cache, never R525's committed results file (asserted)."""
    path = cache_path("r525_out", RUN["mode"], name)
    assert path != lexical(ROOT / CODE["r525_results"]["path"]), "never R525's committed results file"
    return path


def child(cmd: list, what: str, name: str) -> None:
    """A child interpreter of this script under PYTHONHASHSEED=0, told the code the run started with (it checks it);
    its stderr is kept in the run cache (logs/<mode>/<name>.err); a GateFailure in it is raised here."""
    cmd = cmd + ["--script-sha", SCRIPT_SHA256_LF] + (["--registered"] if RUN["registered"] else [])
    proc = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), *cmd],
                          env=dict(os.environ, PYTHONHASHSEED="0"), capture_output=True, text=True, encoding="utf-8")
    err = cache_path("logs", RUN["mode"], f"{name}.err")
    write_lf(err, proc.stderr or "")
    if proc.returncode == OWN_RUN_GATE_EXIT:
        g = json.loads(proc.stderr.strip().splitlines()[-1])
        raise GateFailure(g["gate"], g["detail"])
    if proc.returncode != 0:
        raise RuntimeError(f"{what} exited {proc.returncode}; its stderr is in the run cache "
                           f"(logs/{RUN['mode']}/{err.name})")


def run_main(m, layer: str, data_path: Path, data_sha: str, name: str, line: str) -> str:
    """R525's main() unchanged on data_path (whose sha256 must be data_sha), in a fresh interpreter under
    PYTHONHASHSEED=0 (the registered setting), from R525's own seed: its own stream exactly. The child rebuilds m
    (parser, A1's flags, tag) from R525's blob, checks the data's sha256 again and writes R525's results file in the run
    cache; its corpus line is replaced here by the portable one, and the text is kept, LF, as the run's output
    `name`."""
    guard(layer)
    sha = hashlib.sha256(Path(data_path).read_bytes()).hexdigest()
    if sha != data_sha:
        raise GateFailure("G1", f"{layer}: the run cache's copy does not hash to {data_sha}")
    guard_data(layer, sha)
    key = (sha, m.R733_PARSER, tuple(sorted(m.R733_EXTRA)))
    if key not in _OWN_CACHE:
        out_path = r525_out_path(name)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        child(["own-run", "--layer", layer, "--parser", m.R733_BASE, "--tag", m.R733_PARSER,
               "--data", str(Path(data_path).resolve()), "--data-sha", data_sha, "--out", str(out_path),
               "--extra", json.dumps(sorted([r, i] for r, i in m.R733_EXTRA))], f"own-run ({layer}, {m.R733_PARSER})",
              f"own-run_{Path(name).stem}")
        TIMINGS[f"own-run {name}"] = round(time.time() - t0, 1)
        _OWN_CACHE[key] = out_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    rows = _OWN_CACHE[key].split("\n")
    hits = [i for i, x in enumerate(rows) if x.startswith("Corpus: ")]
    assert len(hits) == 1, "R525's results file has one corpus line"
    rows[hits[0]] = line
    text = "\n".join(rows)
    OWN_OUTPUTS[name] = text
    return text


def child_checks(a) -> None:
    """Every child interpreter: PYTHONHASHSEED=0; the registered run's role only when its parent passed it; and the
    code the parent started with (an edit of the script during the run stops it: the report records one sha256)."""
    if os.environ.get("PYTHONHASHSEED") != "0" or sys.flags.hash_randomization:
        raise SystemExit(f"{a.command}: runs only in an interpreter under PYTHONHASHSEED=0")
    RUN["registered"] = bool(a.registered)
    if a.script_sha != SCRIPT_SHA256_LF:
        raise GateFailure("G1", f"the script changed during the run: the run started with {str(a.script_sha)[:12]}, "
                                f"a child interpreter read {SCRIPT_SHA256_LF[:12]}")


def own_run_child(a) -> None:
    """The own-run child: one R525 main() in this fresh interpreter. R525's module is rebuilt from its blob with the
    parser's changes (and A1's flags); random.seed(525) is R525's own seed at import (exec_blob_module keeps the
    caller's state, so it is set here, as a fresh import of R525 would)."""
    try:
        child_checks(a)
        guard(a.layer)
        sha = hashlib.sha256(Path(a.data).read_bytes()).hexdigest()
        if sha != a.data_sha:
            raise GateFailure("G1", f"{a.layer}: the data file does not hash to {a.data_sha}")
        guard_data(a.layer, sha)
        out = lexical(a.out)
        assert in_run_cache(out), "R525's OUT_PATH lies in the run cache"
        assert out != lexical(ROOT / CODE["r525_results"]["path"]), "never R525's committed results file"
        m = load_r525(a.parser, extra=frozenset((r, int(i)) for r, i in json.loads(a.extra)), tag=a.tag)
        m.DATA, m.OUT_PATH = Path(a.data), out
        random.seed(OWN["seed"])
        with contextlib.redirect_stdout(io.StringIO()):
            m.main()
    except GateFailure as e:
        print(json.dumps({"gate": e.gate, "detail": e.detail}), file=sys.stderr)
        raise SystemExit(OWN_RUN_GATE_EXIT)


def without_corpus_line(text: str) -> list:
    return [x for x in text.replace("\r\n", "\n").split("\n") if not x.startswith("Corpus: ")]


# ---------------------------------------------------------------------------------------------------- pools and nulls

def tablets_of(m, data: dict) -> list:
    out = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not m.is_admin(tid, rec):
            continue
        ents = m.build_entries(tid, rec.get("transliteratedWords") or [])
        if ents:
            out.append({"tid": tid, "entries": ents})
    return out


def roster_pairs_of(m, tablets: list) -> list:
    """R525's main(), H3 block: tablet pairs sharing >= 2 recurring names, with k and Kendall tau."""
    order = {}
    for t in tablets:
        seen = []
        for e in t["entries"]:
            for p in e.pns:
                if p not in seen:
                    seen.append(p)
        if seen:
            order[t["tid"]] = seen
    pn_tablets = collections.defaultdict(set)
    for tid, pns in order.items():
        for p in pns:
            pn_tablets[p].add(tid)
    recurring = {p for p, ts in pn_tablets.items() if len(ts) >= 2}
    pairs = []
    for a, b in itertools.combinations(sorted(order), 2):
        sa = [p for p in order[a] if p in recurring]
        sb = [p for p in order[b] if p in recurring]
        common = set(sa) & set(sb)
        if len(common) >= 2:
            pa = {p: i for i, p in enumerate(order[a])}
            pb = {p: i for i, p in enumerate(order[b])}
            names = sorted(common, key=lambda p: pa[p])
            pairs.append({"a": a, "b": b, "k": len(common),
                          "tau": m.kendall_tau([pa[p] for p in names], [pb[p] for p in names])})
    return pairs


def pools_of(m, layer: str, data: dict) -> dict:
    """R525's pools as its main() builds them, in its record order, with the tablets behind each, and its grain-lead
    counts."""
    guard(layer)
    tabs = tablets_of(m, data)
    h1, h1_t = [], []
    for t in tabs:
        qs = [e.qty for e in t["entries"] if not (e.is_rule or e.is_total or e.is_sara2 or e.damaged)
              and e.has_num and e.qty is not None]
        if len(qs) >= 3:
            h1.append(qs)
            h1_t.append(t["tid"])
    g = m.grouping_index
    h2, h2_t, hh, h4, h4_t = [], [], [], [], []
    for t in tabs:
        s = m.literal_commodity_sequence(t["entries"])
        if g(s) is not None:
            h2.append(s)
            h2_t.append(t["tid"])
        s = m.entry_commodity_sequence(t["entries"])
        if g(s) is not None:
            hh.append(s)
        s = m.entry_personnel_commodity_sequence(t["entries"], hoist=False)
        if "P" in s and "C" in s and g(s) is not None:
            h4.append(s)
            h4_t.append(t["tid"])
    multi = gra_present = gra_lead = 0
    for t in tabs:
        seq = []
        for e in t["entries"]:
            for c in e.commodities:
                if not seq or seq[-1] != c:
                    seq.append(c)
        if len(set(seq)) >= 2:
            multi += 1
            if "GRA" in seq:
                gra_present += 1
                gra_lead += seq[0] == "GRA"
    return {"n_admin": len(tabs), "H1": h1, "H2": h2, "H2_hoisted": hh, "H4": h4, "H3": roster_pairs_of(m, tabs),
            "grain_lead": [multi, gra_present, gra_lead], "tablets": {"H1": h1_t, "H2": h2_t, "H4": h4_t}}


def roster_null(m, pairs: list, rnd, nperm: int) -> dict:
    """R525's main(), H3 null, line for line, on the stream rnd."""
    taus = [rp["tau"] for rp in pairs if rp["tau"] is not None]
    obs = sum(taus) / len(taus) if taus else float("nan")
    if not taus:
        return {"obs_mean": obs, "null_mean": float("nan"), "null_sd": float("nan"), "p": float("nan"),
                "n_units": len(pairs), "nperm": nperm}
    ge, nmeans = 0, []
    for _ in range(nperm):
        vals = []
        for rp in pairs:
            if rp["tau"] is None:
                continue
            k = rp["k"]
            xr, yr = list(range(k)), list(range(k))
            rnd.shuffle(yr)
            tv = m.kendall_tau(xr, yr)
            if tv is not None:
                vals.append(tv)
        if vals:
            nm = sum(vals) / len(vals)
            nmeans.append(nm)
            if nm >= obs:
                ge += 1
    mu = sum(nmeans) / len(nmeans)
    sd = (sum((x - mu) ** 2 for x in nmeans) / len(nmeans)) ** 0.5
    return {"obs_mean": obs, "null_mean": mu, "null_sd": sd, "p": (ge + 1) / (nperm + 1), "n_units": len(pairs),
            "nperm": nperm}


def run_test(m, test: str, pools: dict, rnd, nperm: int, pool=None) -> dict:
    """One of R525's tests on the stream rnd: R525's own perm_pvalue_mean for H1, H2, the hoisted control and H4 (on
    `pool` when given: A2's single-tablet removals); the roster null for H3."""
    if test == "H3":
        return roster_null(m, pools["H3"], rnd, nperm)
    fn = m.monotonicity if test == "H1" else m.grouping_index
    pool = pools[test] if pool is None else pool
    m.random = rnd                          # the name perm_pvalue_mean shuffles with
    try:
        return m.perm_pvalue_mean([fn(s) for s in pool], pool, fn, nperm=nperm, direction="greater")
    finally:
        m.random = random


def replay_own_stream(m, pools: dict) -> dict:
    """R525's single stream through this engine: Random(525), its tests in its order and at its shuffle counts."""
    rnd = random.Random(OWN["seed"])
    return {t: run_test(m, t, pools, rnd, OWN["nperm"][t]) for t in TESTS}


# ---------------------------------------------------------------------------------------------------- labels

def r525_label(n: int, p: float, effect: float) -> str:
    """R525's verdict_quant (H1, H2, H4; n = the test's tablets)."""
    if n < THRESHOLDS["n_min"]:
        return "UNDETERMINED"
    if p < THRESHOLDS["p_supported"] and effect >= THRESHOLDS["effect_supported"]:
        return "SUPPORTED"
    if p >= THRESHOLDS["p_rejected"] or abs(effect) < THRESHOLDS["effect_rejected"]:
        return "REJECTED"
    return "UNDETERMINED"


def h3_label(npairs: int, p: float, tau: float) -> str:
    """R525's H3 rule."""
    if npairs < THRESHOLDS["n_min"]:
        return "UNDETERMINED"
    if p < THRESHOLDS["p_supported"] and tau > THRESHOLDS["tau_supported"]:
        return "SUPPORTED"
    if p >= THRESHOLDS["p_rejected"]:
        return "REJECTED"
    return "UNDETERMINED"


def label_of(test: str, r: dict) -> str:
    if test == "H3":
        return h3_label(r["n_units"], r["p"], r["obs_mean"])
    return r525_label(r["n_units"], r["p"], r["obs_mean"] - r["null_mean"])


def branch(test: str, r: dict) -> str:
    """Which branch of R525's rule gives the point label (printed with every call)."""
    n, p = r["n_units"], r["p"]
    if n < THRESHOLDS["n_min"]:
        return f"n {n} < 8"
    if test == "H3":
        if p < 0.01 and r["obs_mean"] > 0.2:
            return "p < 0.01 and tau > 0.2"
        return "p >= 0.05" if p >= 0.05 else "p < 0.05, not (p < 0.01 and tau > 0.2)"
    eff = r["obs_mean"] - r["null_mean"]
    if p < 0.01 and eff >= 0.10:
        return "p < 0.01 and effect >= 0.10"
    rej = [w for w, c in (("p >= 0.05", p >= 0.05), ("|effect| < 0.05", abs(eff) < 0.05)) if c]
    if rej:
        return " and ".join(rej)
    return "p < 0.01 and effect < 0.10" if p < 0.01 else "0.01 <= p < 0.05"


def calls(test: str, r: dict) -> list:
    """The labels R525's rule gives over p +/- 2 Monte Carlo SE and (H1, H2, H4) the effect +/- 2 SE of the null mean
    (one label: decided; two or more: on the line). The hoisted control has no label."""
    assert test in LABELLED
    n, p, nperm = r["n_units"], r["p"], r["nperm"]
    if p != p:
        return ["UNDETERMINED"]
    se_p = math.sqrt(p * (1 - p) / nperm)
    out = set()
    if test == "H3":
        for dp in (-SE_WIDTH, 0, SE_WIDTH):
            out.add(h3_label(n, min(1.0, max(0.0, p + dp * se_p)), r["obs_mean"]))
        return sorted(out)
    se_e = (r["null_sd"] / math.sqrt(nperm)) if r["null_sd"] == r["null_sd"] else 0.0
    eff = r["obs_mean"] - r["null_mean"]
    for dp, de in itertools.product((-SE_WIDTH, 0, SE_WIDTH), repeat=2):
        out.add(r525_label(n, min(1.0, max(0.0, p + dp * se_p)), eff + de * se_e))
    return sorted(out)


def c22_status(labels: dict) -> str:
    """R712's evaluate for C22 (criterion True; labels only): HOLDS iff the four labels equal R525's committed ones."""
    return "HOLDS" if all(labels[h] == COMMITTED_LABELS[h] for h in COMMITTED_LABELS) else "FAILS"


def c22_statuses(call_sets: dict) -> list:
    """The statuses over every combination of the four calls' labels."""
    hs = sorted(COMMITTED_LABELS)
    return sorted({c22_status(dict(zip(hs, combo))) for combo in itertools.product(*(call_sets[h] for h in hs))})


def decided(statuses: list) -> str:
    return statuses[0] if len(statuses) == 1 else "UNDECIDED"


def arm_label(s731: str, s732: str) -> str:
    """An arm's label from C22's fresh-stream status under it on R731's and R732's layers."""
    if "UNDECIDED" in (s731, s732):
        return "UNDECIDED"
    if s731 == s732 == "HOLDS":
        return "NOTATION_ARTEFACT"
    if s731 == s732 == "FAILS":
        return "FAILS_UNDER_NOTATION"
    return "MOVED_BY_CORRECTIONS"          # both decided and different: through H1 or H3 (G9); the direction is printed


def printed_label(label: str, s731: str | None = None, s732: str | None = None) -> str:
    """An arm's label as printed: MOVED_BY_CORRECTIONS with its direction, 'MOVED_BY_CORRECTIONS (R731 <S731> ->
    R732 <S732>)'."""
    if label == "MOVED_BY_CORRECTIONS":
        return f"{label} (R731 {s731} -> R732 {s732})"
    return label


def holds_by_starvation(status: str, h4_units: int) -> bool:
    """A HOLDS in which H4 is UNDETERMINED because it has fewer than 8 tablets (printed as such)."""
    return status == "HOLDS" and h4_units < THRESHOLDS["n_min"]


def own_vs_fresh(own_labels: dict, fresh_calls: dict) -> list:
    """The calls of one state whose own-stream label is not among its fresh-stream calls (the fresh call is the
    registered one; the difference is reported)."""
    return [{"test": t, "own": own_labels.get(t), "fresh": list(fresh_calls[t])} for t in LABELLED
            if own_labels.get(t) not in fresh_calls[t]]


CONTROL_GATES = ("PC1", "PC2", "ENGINE")


def verdict(first_failed_gate: str | None, label_l: str | None) -> str:
    """R733's verdict: L's label once every gate passes."""
    if first_failed_gate in CONTROL_GATES:
        return "CONTROL_FAILS"
    if first_failed_gate is not None:
        return f"RUN_STOPPED ({first_failed_gate})"
    return label_l


def lb_qualifier(printed_l: str, printed_lb: str) -> str:
    """LB's label beside the verdict (the printed labels, MOVED_BY_CORRECTIONS with its direction); when G9 withholds
    LB's label, L and LB are not compared."""
    if printed_lb == LB_WITHHELD:
        return f"LB (sensitivity, no weight in the verdict): {printed_lb}; L and LB not compared"
    return (f"LB (sensitivity, no weight in the verdict): {printed_lb}; "
            f"L and LB {'agree' if printed_l == printed_lb else 'differ'}")


def r731_question(arm_calls: dict, original_calls: dict) -> str:
    """Does the arm move R525's calls on R731's layer (fresh stream), against the original parser's?"""
    pairs = [(arm_calls[t], original_calls[t]) for t in LABELLED]
    if any(len(a) == 1 and len(o) == 1 and a != o for a, o in pairs):
        return "R731_MOVED"
    if all(len(a) == 1 and len(o) == 1 for a, o in pairs):
        return "R731_UNMOVED"
    return "R731_UNDECIDED"


def original_replicated(s731: str, s732: str) -> bool:
    """The original parser's fresh-stream statuses repeat R712's rows (HOLDS on R731's layer, FAILS on R732's)."""
    return (s731, s732) == ("HOLDS", "FAILS")


README_FORMS = [  # token, lost_sign, break_mark (the README's damage forms)
    ("RU-[?]-[?]", True, False), ("]NE-[?]-KI", True, True), ("JA-SA-SA-RA[-ME", False, True), ("]SI[", False, True),
    ("DI-DI-KO-RA-ME[-]TA₂", False, True), ("NE+KI+[ ]", False, False), ("QA+[?]+PU", False, False),
    ("*304+[ ]", False, False), ("]TU+RO", False, False), ("?", False, False), ("[?]", True, False),
    (LACUNA, False, False)]


def unit_checks() -> dict:
    """The label rules, the verdict rule and the damage predicates on fabricated values (no corpus)."""
    out = {}
    out["r525_label"] = [r525_label(7, 0.001, 0.5) == "UNDETERMINED", r525_label(41, 0.00355, 0.1426) == "SUPPORTED",
                         r525_label(14, 0.0224, 0.14) == "UNDETERMINED", r525_label(178, 0.00065, 0.0361) == "REJECTED",
                         r525_label(15, 0.14594, 0.0821) == "REJECTED", r525_label(47, 0.02375, 0.1052) == "UNDETERMINED"]
    out["h3_label"] = [h3_label(6, 0.0001, 0.9) == "UNDETERMINED", h3_label(9, 0.005, 0.3) == "SUPPORTED",
                       h3_label(9, 0.2, 0.3) == "REJECTED", h3_label(9, 0.02, 0.3) == "UNDETERMINED"]
    near = {"n_units": 46, "p": 0.01022, "obs_mean": 0.66, "null_mean": 0.54, "null_sd": 0.055, "nperm": 100000}
    out["calls"] = [calls("H2", near) == ["SUPPORTED", "UNDETERMINED"],
                    calls("H2", dict(near, nperm=1000000)) == ["UNDETERMINED"],
                    calls("H3", {"n_units": 6, "p": 0.73, "obs_mean": -0.17, "null_mean": 0.0, "null_sd": 0.4,
                                 "nperm": 50000}) == ["UNDETERMINED"],
                    calls("H2", {"n_units": 40, "p": 0.003, "obs_mean": 0.6401, "null_mean": 0.54, "null_sd": 0.055,
                                 "nperm": 20000}) == ["SUPPORTED", "UNDETERMINED"]]   # the effect within 2 SE of 0.10
    out["branch"] = [branch("H4", {"n_units": 7, "p": 0.001, "obs_mean": 0.9, "null_mean": 0.6}) == "n 7 < 8",
                     branch("H4", {"n_units": 14, "p": 0.0224, "obs_mean": 0.8286, "null_mean": 0.6886})
                     == "0.01 <= p < 0.05",
                     branch("H1", {"n_units": 178, "p": 0.00065, "obs_mean": 0.7349, "null_mean": 0.6988})
                     == "|effect| < 0.05",
                     branch("H3", {"n_units": 6, "p": 0.73, "obs_mean": -0.17}) == "n 6 < 8"]
    base = {h: [COMMITTED_LABELS[h]] for h in COMMITTED_LABELS}
    out["c22"] = [c22_statuses(base) == ["HOLDS"],
                  c22_statuses(dict(base, H2=["SUPPORTED", "UNDETERMINED"])) == ["FAILS", "HOLDS"],
                  c22_statuses(dict(base, H4=["REJECTED"])) == ["FAILS"]]
    out["arm_label"] = [arm_label("HOLDS", "HOLDS") == "NOTATION_ARTEFACT",
                        arm_label("HOLDS", "FAILS") == "MOVED_BY_CORRECTIONS",
                        arm_label("FAILS", "HOLDS") == "MOVED_BY_CORRECTIONS",
                        arm_label("FAILS", "FAILS") == "FAILS_UNDER_NOTATION",
                        arm_label("FAILS", "UNDECIDED") == "UNDECIDED", arm_label("UNDECIDED", "HOLDS") == "UNDECIDED",
                        arm_label("HOLDS", "UNDECIDED") == "UNDECIDED", arm_label("UNDECIDED", "UNDECIDED") == "UNDECIDED",
                        printed_label("MOVED_BY_CORRECTIONS", "HOLDS", "FAILS")
                        == "MOVED_BY_CORRECTIONS (R731 HOLDS -> R732 FAILS)",
                        printed_label("NOTATION_ARTEFACT", "HOLDS", "HOLDS") == "NOTATION_ARTEFACT",
                        holds_by_starvation("HOLDS", 7), not holds_by_starvation("HOLDS", 14),
                        not holds_by_starvation("FAILS", 7)]
    out["verdict"] = [verdict(None, "NOTATION_ARTEFACT") == "NOTATION_ARTEFACT",
                      verdict(None, "UNDECIDED") == "UNDECIDED",
                      verdict("PC2", "NOTATION_ARTEFACT") == "CONTROL_FAILS",
                      verdict("G9", "FAILS_UNDER_NOTATION") == "RUN_STOPPED (G9)",
                      verdict("G1", None) == "RUN_STOPPED (G1)",
                      lb_qualifier("NOTATION_ARTEFACT", "FAILS_UNDER_NOTATION").endswith("L and LB differ"),
                      lb_qualifier("NOTATION_ARTEFACT", "NOTATION_ARTEFACT").endswith("L and LB agree"),
                      lb_qualifier("MOVED_BY_CORRECTIONS (R731 HOLDS -> R732 FAILS)",
                                   "MOVED_BY_CORRECTIONS (R731 FAILS -> R732 HOLDS)").endswith("L and LB differ"),
                      lb_qualifier("NOTATION_ARTEFACT", LB_WITHHELD)
                      == "LB (sensitivity, no weight in the verdict): not computed (G9); L and LB not compared"]
    out["own_vs_fresh"] = [own_vs_fresh(COMMITTED_LABELS, {t: [COMMITTED_LABELS[t]] for t in LABELLED}) == [],
                           own_vs_fresh(COMMITTED_LABELS, dict({t: [COMMITTED_LABELS[t]] for t in LABELLED},
                                                               H2=["SUPPORTED", "UNDETERMINED"])) == [],
                           own_vs_fresh(dict(COMMITTED_LABELS, H2="UNDETERMINED"),
                                        {t: [COMMITTED_LABELS[t]] for t in LABELLED})
                           == [{"test": "H2", "own": "UNDETERMINED", "fresh": ["SUPPORTED"]}]]
    one = {t: [COMMITTED_LABELS[t]] for t in LABELLED}
    out["r731_question"] = [r731_question(one, one) == "R731_UNMOVED",
                            r731_question(dict(one, H4=["REJECTED"]), one) == "R731_MOVED",
                            r731_question(dict(one, H2=["SUPPORTED", "UNDETERMINED"]), one) == "R731_UNDECIDED",
                            r731_question(dict(one, H2=["SUPPORTED", "UNDETERMINED"], H4=["REJECTED"]), one)
                            == "R731_MOVED"]
    out["original_replicated"] = [original_replicated("HOLDS", "FAILS"), not original_replicated("HOLDS", "HOLDS")]
    out["predicates"] = [lost_sign(t) == ls and break_mark(t) == bm for t, ls, bm in README_FORMS]
    out["all_pass"] = all(all(v) for v in out.values())
    return out


def registered_constants(doc_text: str) -> dict:
    """The document's 'Registered constants' table: | `NAME` | `python literal or expression` |."""
    out = {}
    for name, val in re.findall(r"^\| `([A-Z][A-Z0-9_]*)` \| `(.+)` \|\s*$", doc_text, flags=re.M):
        out[name] = val
    return out


def constants_check(doc_text: str) -> dict:
    """Gate 3's document checks: the document's constants equal the script's; its two predicates, evaluated as
    written, agree with the script's functions on the README forms; its Inputs table equals the script's pins."""
    reg = registered_constants(doc_text)
    script = {"LEXICON": LEXICON, "OWN": OWN, "FRESH": FRESH, "R732_FRESH": R732_FRESH, "FRAGILITY": FRAGILITY,
              "THRESHOLDS": THRESHOLDS, "SE_WIDTH": SE_WIDTH, "COMMITTED_LABELS": COMMITTED_LABELS,
              "DECIDING_ARM": DECIDING_ARM, "G9_H1_RECORDS": G9_H1_RECORDS, "G9_H2_RELABEL": G9_H2_RELABEL}
    res = {k: (k in reg and ast.literal_eval(reg[k]) == v) for k, v in script.items()}
    for name, fn in (("LOST_SIGN", lost_sign), ("BREAK_MARK", break_mark)):
        expr = reg.get(name)
        res[name] = bool(expr) and all(
            (isinstance(t, str) and bool(eval(expr, {"__builtins__": {}}, {"t": t}))) == fn(t)  # noqa: S307
            for t, _, _ in README_FORMS)
    rows = {name: {"path": path, "rev": rev, "blob": blob, "sha256": sha}
            for name, path, rev, blob, sha in re.findall(
                r"^\| `([a-z0-9_]+)` \| `([^`]+)` at `([0-9a-f]{40})` \| `([0-9a-f]{40})` \| `([0-9a-f]{64})` \|\s*$",
                doc_text, flags=re.M)}
    pins = {**LAYERS, **CODE, **REPORTS}
    res["inputs_table"] = rows == pins
    res["all_pass"] = all(res.values())
    return res


def readings_from_doc(doc_text: str) -> dict:
    """The document's Readings section: each **<name>.** block's lines, verbatim (blank lines dropped)."""
    sec = doc_text.replace("\r\n", "\n").split("\n" + READING_SECTION + "\n", 1)[1].split("\n## ", 1)[0]
    out, name = {}, None
    for line in sec.split("\n"):
        hit = re.match(r"^\*\*(.+?)\.\*\*", line)
        if hit:
            name = hit.group(1)
            out[name] = []
        if name is not None and line.strip():
            out[name].append(line)
    return {k: "\n".join(v) + "\n" for k, v in out.items()}


def readings_check(doc_text: str) -> dict:
    """READINGS against the document's Readings section, block by block (the round's test 2 holds it)."""
    doc = readings_from_doc(doc_text)
    res = {k: doc.get(k) == v for k, v in READINGS.items()}
    res["same blocks"] = list(doc) == list(READINGS)
    res["all_pass"] = all(res.values())
    return res


# ---------------------------------------------------------------------------------------------------- census

def line_indices(tw: list, lb: str) -> list:
    """R525's split_lines, keeping each token's index."""
    lines, cur = [], []
    for i, t in enumerate(tw):
        if t == lb:
            lines.append(cur)
            cur = []
        else:
            cur.append(i)
    if cur:
        lines.append(cur)
    return lines


def _toks(e) -> str:
    return " ".join(t for t in e.raw if isinstance(t, str))


def census(layers: dict) -> dict:
    """Notation counts on every layer (line features only; no R525 pool, mean or p): token marks, damage flags per
    parser, the facts G9 asserts, where each arm's added lines come from, the '+' forms R525 reads as commodities, the
    names the marks hide from H3, and the logogram forms each lexicon reads."""
    mods = {p: load_r525(p) for p in PARSERS}
    mo = mods["original"]
    ent, glyph, order = {}, {}, {}
    out = {"layers": {}}
    for name, lay in layers.items():
        # every token kind is counted for every layer, zeros included (a zero is a census fact, e.g. no token holds
        # '?' outside '[?]' but the bare '?')
        tok = collections.Counter({f"{scope}: {k}": 0 for scope in ("all", "admin") for k in TOKEN_KINDS})
        lines = collections.Counter()
        added = {"L": [], "LB": []}
        forms = collections.defaultdict(collections.Counter)
        order[name] = []
        for rid, rec in lay.items():
            if not isinstance(rec, dict):
                continue
            admin = mo.is_admin(rid, rec)
            tw = rec.get("transliteratedWords") or []
            ws = rec.get("words") or []
            for t in tw:
                if not isinstance(t, str):
                    continue
                kinds = []
                if LACUNA in t:
                    kinds.append("U+1076B only" if not t.strip(LACUNA) else "U+1076B in a token")
                if "[?]" in t:
                    kinds.append("[?] outside '+'" if "+" not in t else "[?] inside '+'")
                if "[ ]" in t:
                    kinds.append("[ ] inside '+'" if "+" in t else "[ ] outside '+'")
                if break_mark(t):
                    kinds.append("break or restoration bracket outside '+'")
                elif "+" in t and re.search(r"[\[\]]", t.replace("[?]", "").replace("[ ]", "")):
                    kinds.append("edge bracket inside '+'")
                if t == "?":
                    kinds.append("'?' alone (R525: punctuation)")
                elif "?" in t.replace("[?]", ""):
                    kinds.append("'?' outside '[?]', bare '?' excepted")
                for k in kinds:
                    assert k in TOKEN_KINDS, k
                    tok[f"all: {k}"] += 1
                    if admin:
                        tok[f"admin: {k}"] += 1
            if not admin:
                continue
            es = {p: mods[p].build_entries(rid, tw) for p in PARSERS}
            if not es["original"]:
                continue
            assert len({tuple(e.line_idx for e in es[p]) for p in PARSERS}) == 1, "lines are the same under every parser"
            for p in PARSERS:
                ent[(name, p, rid)] = es[p]
            order[name].append(rid)
            gl = {}
            for li, idxs in enumerate(line_indices(tw, mo.LINE_BREAK)):
                gl[li] = {"hidden": any(i < len(ws) and isinstance(ws[i], str) and LACUNA in ws[i]
                                        and not (isinstance(tw[i], str) and LACUNA in tw[i]) for i in idxs),
                          "dividers": sum(1 for i in idxs if tw[i] == WORDDIV)}
            glyph[(name, rid)] = gl
            lines["records (R525's admin tablets with entries)"] += 1
            for i, eo in enumerate(es["original"]):
                el, eb = es["L"][i], es["LB"][i]
                lines["lines (entries)"] += 1
                f = {"original": eo.damaged, "L": el.damaged, "LB": eb.damaged}
                for p in PARSERS:
                    lines[f"damaged: {p}"] += f[p]
                for arm, prev, e in (("L", "original", el), ("LB", "L", eb)):
                    if f[arm] and not f[prev]:
                        com = bool(e.commodities)
                        lines[f"{arm} adds over {prev}: lines"] += 1
                        lines[f"{arm} adds over {prev}: with a commodity"] += com
                        lines[f"{arm} adds over {prev}: with a numeral"] += e.has_num
                        added[arm].append({"line": f"{rid}.{e.line_idx + 1}",
                                           "marked": [t for t in e.raw if lost_sign(t) or break_mark(t)],
                                           "commodity": com, "numeral": e.has_num})
                for t in eo.content:
                    tt = mo.norm(t).strip()
                    if tt in SHEEP_GOAT:
                        forms[tt]["tokens"] += 1
                        forms[tt]["on a line L reads as damaged"] += el.damaged
                        forms[tt][f"original reads: {mo.tok_type(t)} {mo.commodity_base(t)}"] += 1
                        forms[tt][f"L and LB read: {mods['L'].tok_type(t)} {mods['L'].commodity_base(t)}"] += 1
                        if tt == "QI":
                            forms[tt][f"record {rid}"] += 1
        out["layers"][name] = {"tokens": dict(sorted(tok.items())), "lines": dict(lines), "L_adds": added["L"],
                               "LB_adds_with_a_commodity": [x for x in added["LB"] if x["commodity"]],
                               "sheep_goat_forms": {k: dict(v) for k, v in sorted(forms.items())}}

    def entries(name, p, rid):
        return ent.get((name, p, rid))

    def aligned(a, b):
        return a is not None and b is not None and [e.line_idx for e in a] == [e.line_idx for e in b]

    # records R525 analyses on each layer, against the baseline's
    recs = {}
    for name in TARGETS:
        only_layer = [r for r in order[name] if entries("baseline", "original", r) is None]
        only_base = [r for r in order["baseline"] if entries(name, "original", r) is None]
        not_al = [r for r in order[name] if entries("baseline", "original", r) is not None
                  and not aligned(entries("baseline", "original", r), entries(name, "original", r))]
        recs[name] = {"analysed on the layer, not on the baseline": only_layer,
                      "analysed on the baseline, not on the layer": only_base,
                      "on both, entry lines differ (not aligned)": not_al}
    out["records_against_baseline"] = recs
    # the baseline's damage flags carried onto the current layers
    carry = {}
    for name in TARGETS:
        c = collections.Counter()
        lost = collections.defaultdict(list)
        for rid in order["baseline"]:
            a, b = entries("baseline", "original", rid), entries(name, "original", rid)
            if b is None:
                c["baseline records not analysed on the layer"] += 1
                continue
            if not aligned(a, b):
                c["records whose entry lines differ (not aligned)"] += 1
                c["baseline lines R525 flags in records not aligned"] += sum(e.damaged for e in a)
                continue
            for i, ea in enumerate(a):
                if not ea.damaged:
                    continue
                c["baseline lines R525 flags (aligned)"] += 1
                for p in PARSERS:
                    eb = entries(name, p, rid)[i]
                    c[f"carried by {p}"] += eb.damaged
                    if not eb.damaged:
                        lost[p].append(f"{rid}.{ea.line_idx + 1}: {_toks(ea)} -> {_toks(eb)}")
        carry[name] = {"counts": dict(c), "not carried": dict(lost)}
    out["carry_over_of_baseline_flags"] = carry
    # R731 -> R732: records on one side, records not aligned, and aligned lines whose flag changes under some parser
    one_sided = {"only on R731's layer": [r for r in order["r731"] if entries("r732", "original", r) is None],
                 "only on R732's layer": [r for r in order["r732"] if entries("r731", "original", r) is None],
                 "on both, not aligned": [r for r in order["r731"] if entries("r732", "original", r) is not None
                                          and not aligned(entries("r731", "original", r),
                                                          entries("r732", "original", r))]}
    common = [r for r in order["r731"] if entries("r732", "original", r) is not None]
    same_order = common == [r for r in order["r732"] if entries("r731", "original", r) is not None]
    trans = collections.Counter()
    detail = collections.defaultdict(list)
    for rid in common:
        a, b = entries("r731", "original", rid), entries("r732", "original", rid)
        if not aligned(a, b):
            continue
        for i, ea in enumerate(a):
            fa = {p: entries("r731", p, rid)[i].damaged for p in PARSERS}
            fb = {p: entries("r732", p, rid)[i].damaged for p in PARSERS}
            if fa != fb:
                key = ", ".join(f"{p} {fa[p]}->{fb[p]}" for p in PARSERS)
                trans[key] += 1
                detail[key].append(f"{rid}.{ea.line_idx + 1}: {_toks(ea)} -> {_toks(b[i])}")
    out["r731_to_r732_flag_changes"] = {"counts": dict(trans), "lines": dict(detail), "records": one_sided,
                                        "common records in the same order": same_order}

    # G9's facts: per parser, aligned R731 -> R732 lines whose test inputs differ
    def f_h24(e):
        return [e.damaged, list(e.commodities), e.is_total, e.is_rule]

    def f_h1(e):
        return [e.damaged, e.has_num, e.qty, e.is_total, e.is_sara2, e.is_rule]

    def f_hoist(e):
        return [e.damaged, list(e.commodities), e.has_num, e.is_total, e.is_rule]

    g9 = {}
    pos = {}
    for r in order["r731"] + order["r732"]:
        pos.setdefault(r, len(pos))
    for p in PARSERS:
        rows = {"H2/H4 (lines with a commodity on either layer)": [], "H1 (lines with a numeral or total on either layer)": [],
                "hoisted control (any line)": [], "H3 names (any line)": []}
        one = []
        for rid in sorted(pos, key=pos.get):
            a, b = entries("r731", p, rid), entries("r732", p, rid)
            if not aligned(a, b):
                for side, es in (("R731", a), ("R732", b)):
                    if es and any(e.commodities or e.has_num or e.is_total for e in es):
                        one.append(f"{rid} ({side}'s side): " + " | ".join(
                            f".{e.line_idx + 1} {_toks(e)}" for e in es if e.commodities or e.has_num or e.is_total))
                continue
            for ea, eb in zip(a, b):
                where = f"{rid}.{ea.line_idx + 1}: {_toks(ea)} -> {_toks(eb)}"
                if (ea.commodities or eb.commodities) and f_h24(ea) != f_h24(eb):
                    rows["H2/H4 (lines with a commodity on either layer)"].append(f"{where} | {f_h24(ea)} -> {f_h24(eb)}")
                if (ea.has_num or eb.has_num or ea.is_total or eb.is_total) and f_h1(ea) != f_h1(eb):
                    rows["H1 (lines with a numeral or total on either layer)"].append(f"{where} | {f_h1(ea)} -> {f_h1(eb)}")
                if f_hoist(ea) != f_hoist(eb):
                    rows["hoisted control (any line)"].append(where)
                if ea.pns != eb.pns:
                    rows["H3 names (any line)"].append(f"{where} | {ea.pns} -> {eb.pns}")
        rows["records not aligned, or on one side only, with a commodity, numeral or total line"] = one
        rows["H1 records"] = sorted({x.split(".")[0] for x in rows["H1 (lines with a numeral or total on either layer)"]})
        g9[p] = rows
    out["g9_facts"] = g9

    # where each arm's added lines come from, by their state on the baseline
    def origin(name, rid, e_layer):
        base = entries("baseline", "original", rid)
        cur = entries(name, "original", rid)
        if not aligned(base, cur):
            return "record not analysed on the baseline, or its entry lines differ", None
        i = [x.line_idx for x in cur].index(e_layer.line_idx)
        be = base[i]
        g = glyph[("baseline", rid)][be.line_idx]
        gone = g["dividers"] > glyph[(name, rid)][e_layer.line_idx]["dividers"]
        if be.damaged:
            return "R525 flags the baseline line", be
        if g["hidden"]:
            return ("baseline: R525 intact, its glyph field holds a lacuna; a divider there stands for the lost sign"
                    if gone else "baseline: R525 intact, its glyph field holds a lacuna"), be
        return ("baseline: no lacuna in either field; a divider there stands for the lost sign" if gone
                else "baseline: no lacuna in either field"), be

    orig = {}
    for name in TARGETS:
        res = {}
        for arm, prev in (("L", "original"), ("LB", "L")):
            c = collections.Counter()
            rows = []
            for rid in order[name]:
                for i, e in enumerate(entries(name, arm, rid)):
                    if not e.damaged or entries(name, prev, rid)[i].damaged:
                        continue
                    kind, be = origin(name, rid, e)
                    c[kind] += 1
                    if e.commodities:
                        c[kind + " [with a commodity]"] += 1
                    if arm == "L":
                        rows.append(f"{rid}.{e.line_idx + 1}: {kind}{' [commodity]' if e.commodities else ''}"
                                    f"{' [numeral]' if e.has_num else ''} | baseline: {_toks(be) if be else '-'} | "
                                    f"{name}: {_toks(e)}")
            res[f"{arm} over {prev}"] = {"counts": dict(sorted(c.items())), "lines": rows}
        orig[name] = res
    base_state = collections.Counter()
    for rid in order["baseline"]:
        for e in entries("baseline", "original", rid):
            if e.damaged:
                base_state["R525 flags the line"] += 1
            elif glyph[("baseline", rid)][e.line_idx]["hidden"]:
                base_state["R525 intact, its glyph field holds a lacuna"] += 1
                base_state["  ... with a commodity"] += bool(e.commodities)
                base_state["  ... with a numeral"] += e.has_num
            else:
                base_state["R525 intact, no lacuna in either field"] += 1
    out["origin_of_added_lines"] = orig
    out["baseline_lines_by_damage_state"] = dict(base_state)

    # '+' forms R525 reads as commodities only through its segment fallback, and lines whose commodities differ from
    # the baseline's under the original parser (same record and line; records aligned)
    plus = {}
    for name in TARGETS:
        rows, diff = [], []
        for rid in order[name]:
            cur = entries(name, "original", rid)
            base = entries("baseline", "original", rid)
            al = aligned(base, cur)
            for i, e in enumerate(cur):
                for t in e.content:
                    nt = mo.norm(t).strip()
                    first = re.split(r"[\-+]", nt)[0]
                    if "+" in nt and mo.commodity_base(t) is not None and first not in mo.COMMODITY_HEADS \
                            and nt not in mo.COMMODITY_HEADS and not (nt.startswith("*") and first.lstrip("*") in mo.COMMODITY_HEADS):
                        hy = nt.replace("+", "-")
                        bt = None
                        if al:
                            bt = next((x for x in base[i].content if mo.norm(x).strip() in (hy, nt)), None)
                        rows.append(f"{rid}.{e.line_idx + 1}: {t} reads {mo.commodity_base(t)}; baseline "
                                    + ("record not analysed or not aligned" if not al else
                                       f"{bt} reads {mo.tok_type(bt)} {mo.commodity_base(bt)}" if bt else
                                       f"line: {_toks(base[i])}")
                                    + (" [numeral line]" if e.has_num else ""))
                if al and sorted(e.commodities) != sorted(base[i].commodities):
                    diff.append(f"{rid}.{e.line_idx + 1}: {base[i].commodities} -> {e.commodities} | {_toks(base[i])}"
                                f" -> {_toks(e)}")
        plus[name] = {"'+' tokens read as a commodity through the segment fallback": rows,
                      "aligned lines whose commodities (original parser) differ from the baseline's": diff}
    out["plus_forms"] = plus

    # names the marks hide from H3 (R525 types every marked token OTH): bracketed exact-spelling words, bracketed
    # name-shaped words, and words with a joined [?] whose other parts form a curated or name-shaped word
    exact = mo.TOTAL_WORDS | mo.SARA2 | mo.CURATED_PN

    def bare(t):
        return t.replace("[?]", "").replace("[-]", "").replace("[", "").replace("]", "")

    hidden = {}
    for name in layers:
        c = collections.Counter()
        for rid in order[name]:
            for e in entries(name, "original", rid):
                for t in e.content:
                    nt = mo.norm(t).strip()
                    if "+" in nt:
                        continue
                    if nt != bare(nt) and mo.norm(bare(nt)) in exact:
                        b = mo.norm(bare(nt))
                        kind = "total" if b in mo.TOTAL_WORDS else "SA-RA2" if b in mo.SARA2 else "curated name"
                        c[f"bracketed {kind} (R525 types it {mo.tok_type(t)})"] += 1
                        if kind != "curated name":
                            c[f"bracketed {kind}: lines with a numeral"] += e.has_num
                    elif nt != bare(nt):
                        parts = mo.norm(bare(nt)).split("-")
                        if len(parts) >= 2 and all(u in mo.AB_SYLL for u in parts):
                            c["bracketed name-shaped word (>= 2 syllabic signs)"] += 1
                    if "[?]" in nt:
                        w = "-".join(u.strip("[]") for u in nt.split("-") if u != "[?]")
                        if w and w in mo.CURATED_PN:
                            c[f"curated name with a joined [?]: {t} ({rid}.{e.line_idx + 1})"] += 1
                        elif w and len(w.split("-")) >= 2 and all(u in mo.AB_SYLL for u in w.split("-")):
                            c["name-shaped word (>= 2 syllabic signs) with a joined [?]"] += 1
        hidden[name] = dict(sorted(c.items()))
    out["names_hidden_from_H3"] = hidden
    return out


def render_census(c: dict) -> str:
    L = ["R733: notation census (line features only; no R525 pool, mean or p on any layer)",
         "parsers: original = R525 (U+1076B); L = original + a '[?]' in a token without '+', and QI = OVIS; "
         "LB = L + '[' or ']' outside '[?]' in a token without '+'", ""]
    for name, v in c["layers"].items():
        s = LAYERS[name]
        L.append(f"[{name}] {s['rev'][:12]}:{s['path']} blob {s['blob']} sha256 {s['sha256']}")
        for scope, title in (("all", "tokens, all records"), ("admin", "tokens, R525's admin records")):
            L.append(f"  {title}: " + "; ".join(f"{k}: {v['tokens'][f'{scope}: {k}']}" for k in TOKEN_KINDS))
        L.append("  R525's admin lines: " + "; ".join(f"{k} {n}" for k, n in v["lines"].items()))
        L.append("  names hidden from H3: " + ("; ".join(f"{k} {n}" for k, n in c["names_hidden_from_H3"][name].items())
                                               or "none"))
        L.append("  sheep and goat forms on R525's entry lines:")
        for f, d in v["sheep_goat_forms"].items():
            L.append(f"    {f}: " + "; ".join(f"{k} {n}" for k, n in d.items()))
        L.append(f"  lines L flags and R525 does not ({len(v['L_adds'])}):")
        for x in v["L_adds"]:
            L.append(f"    {x['line']}: {' '.join(x['marked'])}" + (" [commodity]" if x["commodity"] else "")
                     + (" [numeral]" if x["numeral"] else ""))
        L.append(f"  lines with a commodity that LB flags and L does not ({len(v['LB_adds_with_a_commodity'])}): "
                 + ", ".join(x["line"] for x in v["LB_adds_with_a_commodity"]))
        L.append("")
    L.append("Records R525 analyses, against the baseline's:")
    for name, v in c["records_against_baseline"].items():
        for k, xs in v.items():
            L.append(f"  {name}: {k}: {len(xs)}: {', '.join(xs)}")
    L.append("")
    L.append("Carry-over of the baseline's damage flags onto the current layers:")
    for name, v in c["carry_over_of_baseline_flags"].items():
        L.append(f"  {name}: " + "; ".join(f"{k} {n}" for k, n in v["counts"].items()))
        for r, xs in v["not carried"].items():
            L.append(f"    not carried by {r}: " + " | ".join(xs))
    L.append("")
    t = c["r731_to_r732_flag_changes"]
    L.append("R731 -> R732: " + "; ".join(f"{k}: {len(v)} {v}" for k, v in t["records"].items())
             + f"; common records in the same order: {t['common records in the same order']}")
    for k, n in t["counts"].items():
        L.append(f"  {k}: {n}")
        for x in t["lines"][k]:
            L.append(f"     {x}")
    L.append("")
    L.append("G9's facts: aligned R731 -> R732 lines whose test inputs differ, per parser:")
    for p, rows in c["g9_facts"].items():
        L.append(f"  [{p}]")
        for k, xs in rows.items():
            if k == "H1 records":
                L.append(f"    H1 records: {xs}")
                continue
            L.append(f"    {k}: {len(xs)}")
            for x in xs:
                L.append(f"       {x}")
    L.append("")
    L.append("Where the arms' added lines come from (state of the aligned baseline line):")
    for name, res in c["origin_of_added_lines"].items():
        for k, v in res.items():
            L.append(f"  {name}, {k}: " + "; ".join(f"{kk} {n}" for kk, n in v["counts"].items()))
            for x in v["lines"]:
                L.append(f"     {x}")
    L.append("  baseline entry lines by damage state: " + "; ".join(
        f"{k} {n}" for k, n in c["baseline_lines_by_damage_state"].items()))
    L.append("")
    L.append("'+' forms and commodity readings against the baseline (original parser):")
    for name, v in c["plus_forms"].items():
        for k, xs in v.items():
            L.append(f"  {name}: {k}: {len(xs)}")
            for x in xs:
                L.append(f"     {x}")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------------------------------- PC2 synthetic

def _lines(tw: list, lb: str) -> list:
    lines, cur = [], []
    for t in tw:
        if t == lb:
            lines += [cur, None]
            cur = []
        else:
            cur.append(t)
    return lines + [cur]


def _bare_lacuna(t) -> bool:
    return isinstance(t, str) and bool(t) and not t.strip(LACUNA)


def synthetic(base: dict, mo, mode: str) -> tuple:
    """The baseline re-written in the current layers' notation, content unchanged for R525 (entries, records, sections,
    token types). On every line R525 builds into an entry with content:
      mode 'L': each bare lacuna token becomes a separate '[?]' token (R732 joins such a lacuna into its word, as in
                RU-[?]-[?]; this layer does not);
      mode 'B': each bare lacuna token beside a word without '+' that R525 types OTH, and still types OTH with the
                bracket, becomes a break on that word (the nearest such word before it takes '[' at its end, else the
                nearest after it takes ']' at its start) and the token goes; other lacuna tokens stay.
    Both modes write each standalone CAP as QI (R732-02's spelling of the logogram at HT 38). Lines without content keep
    their tokens."""
    lay = json.loads(json.dumps(base, ensure_ascii=False))
    n = collections.Counter()
    where = []
    for rid, rec in lay.items():
        if not isinstance(rec, dict) or not mo.is_admin(rid, rec):
            continue
        out = []
        idx = 0
        for ln in _lines(rec.get("transliteratedWords") or [], mo.LINE_BREAK):
            if ln is None:
                out.append(mo.LINE_BREAK)
                idx += 1
                continue
            ln = list(ln)
            before = list(ln)
            content = [t for t in ln if not mo.is_punct(t) and t != mo.RULE]
            if content and any(_bare_lacuna(t) for t in ln):
                only = not any(isinstance(t, str) and LACUNA in t and t.strip(LACUNA) for t in ln)
                if mode == "L":
                    n["entry lines re-written"] += 1
                    n["of them, lines whose only R525 damage was a bare lacuna token"] += only
                    ln = ["[?]" if _bare_lacuna(t) else t for t in ln]
                else:
                    drop, moved = set(), False
                    for i, t in enumerate(ln):
                        if not _bare_lacuna(t):
                            continue

                        def ok(j, mark):
                            w = ln[j]
                            return (isinstance(w, str) and not mo.is_punct(w) and w != mo.RULE and "+" not in w
                                    and "[" not in w and "]" not in w and mo.tok_type(w) == "OTH"
                                    and mo.tok_type(mark(w)) == "OTH")
                        left = next((j for j in range(i - 1, -1, -1) if not (mo.is_punct(ln[j]) or ln[j] == mo.RULE)), None)
                        right = next((j for j in range(i + 1, len(ln)) if not (mo.is_punct(ln[j]) or ln[j] == mo.RULE)), None)
                        if left is not None and ok(left, lambda w: w + "["):
                            ln[left] += "["
                        elif right is not None and ok(right, lambda w: "]" + w):
                            ln[right] = "]" + ln[right]
                        else:
                            continue
                        drop.add(i)
                        moved = True
                    if moved:
                        n["entry lines re-written"] += 1
                        n["of them, lines whose only R525 damage was the re-written lacuna tokens"] += (
                            only and not any(_bare_lacuna(t) for i, t in enumerate(ln) if i not in drop))
                        n["lacuna tokens written as breaks"] += len(drop)
                    ln = [t for i, t in enumerate(ln) if i not in drop]
            for t in ln:
                if isinstance(t, str) and mo.norm(t).strip() == "CAP":
                    n["CAP written QI"] += 1
                    t = "QI"
                out.append(t)
            if out[len(out) - len(ln):] != before:
                where.append(f"{rid}.{idx + 1}: {' '.join(x for x in before if isinstance(x, str))} -> "
                             f"{' '.join(x for x in out[len(out) - len(ln):] if isinstance(x, str))}")
        rec["transliteratedWords"] = out
    return lay, {**dict(n), "lines": where}


_SYN: dict = {}


def synthetic_layers(layers: dict) -> dict:
    """S_L and S_B, written once (LF) to the run cache, as R525's main() reads its corpus."""
    if not _SYN:
        mo = load_r525("original")
        for mode in ("L", "B"):
            syn, changes = synthetic(layers["baseline"], mo, mode)
            path = cache_path("synthetic", f"pc2_{mode}_baseline_renotated.json")
            write_lf(path, json.dumps(syn, ensure_ascii=False, indent=0) + "\n")
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            _SYN[mode] = {"name": f"synthetic_{mode}", "data": syn, "path": path, "sha256": sha, "changes": changes,
                          "corpus_line": corpus_line(f"synthetic_{mode}", sha)}
    return _SYN


# ---------------------------------------------------------------------------------------------------- committed values

def printed_numbers(text: str) -> dict:
    """The numbers and labels R525's results file prints (as printed: rounded strings)."""
    t = text.replace("\r\n", "\n")
    pats = {
        "H1": r"tablets with >=3 quantified entries : (\d+)\n\s+observed mean M\s+= ([\d.]+)\n\s+shuffled null mean = "
              r"([\d.]+) \(sd ([\d.]+)\)\n\s+one-sided p \(M>=obs\) = ([\d.]+)",
        "H2": r"tablets with >=2 literal-commodity entries : (\d+)\n\s+observed mean G\s+= ([\d.]+)\n\s+shuffled null "
              r"mean = ([\d.]+) \(sd ([\d.]+)\)\n\s+one-sided p \(G>=obs\) = ([\d.]+)",
        "H2_hoisted": r"tablets with >=2-commodity hoisted seq : (\d+)\n\s+observed mean G\s+= ([\d.]+)\n\s+shuffled "
                      r"null mean = ([\d.]+)",
        "H4": r"tablets with BOTH a VIR and a consumable entry : (\d+)\n\s+observed mean G\s+= ([\d.]+)\n\s+shuffled "
              r"null mean = ([\d.]+) \(sd ([\d.]+)\)\n\s+one-sided p \(G>=obs\) = ([\d.]+)",
        "H3": r"tablet PAIRS sharing >=2 recurring names\s+: (\d+)[\s\S]*?observed mean tau\s+= ([-+\d.]+)\n\s+shuffled "
              r"null mean = ([-+\d.]+)\n\s+one-sided p \(tau>=obs\) = ([\d.]+)",
        "N_ADMIN": r"ADMIN tablets analysed\s+: (\d+)",
        "grain_lead": r"multi-commodity tablets\s+: (\d+)\n\s+\.\.\.with GRA present\s+: (\d+)\n\s+\.\.\.where GRA is the "
                      r"FIRST commodity\s+: (\d+)",
        "H2_effect_perfect": r"\(1\) LITERAL[\s\S]*?effect size \(obs-null\) = ([-+\d.]+)\n\s+tablets PERFECTLY grouped "
                             r"\(G=1\.0\): (\d+)/",
        "H4_effect_perfect": r"tablets with BOTH[\s\S]*?effect size \(obs-null\) = ([-+\d.]+)\n\s+tablets PERFECTLY "
                             r"blocked \(G=1\.0\): (\d+)/"}
    nums = {k: (re.search(p, t).groups() if re.search(p, t) else None) for k, p in pats.items()}
    labels = {h: (re.search(rf"VERDICT {h} \([^)]*\): (\S+)", t) or [None, None])[1] for h in ("H1", "H2", "H3", "H4")}
    return {"numbers": nums, "labels": labels}


def as_printed(test: str, r: dict) -> tuple:
    """A result as R525 prints it (the same formats)."""
    if test == "H3":
        return (str(r["n_units"]), f"{r['obs_mean']:+.4f}", f"{r['null_mean']:+.4f}", f"{r['p']:.5f}")
    if test == "H2_hoisted":
        return (str(r["n_units"]), f"{r['obs_mean']:.4f}", f"{r['null_mean']:.4f}")
    return (str(r["n_units"]), f"{r['obs_mean']:.4f}", f"{r['null_mean']:.4f}", f"{r['null_sd']:.4f}", f"{r['p']:.5f}")


def labels_of(results: dict) -> dict:
    return {h: label_of(h, results[h]) for h in LABELLED}


_R712 = {}


def r712_status(labels: dict) -> str:
    """C22 'as R712 evaluates it': R712's own evaluate (from its blob) on a set of four labels."""
    if "m" not in _R712:
        _R712["m"] = exec_blob_module(CODE["r712"], "r733_r712")
        _R712["claim"] = next(c for c in _R712["m"].CLAIMS if c["id"] == "C22")
    return _R712["m"].evaluate(_R712["claim"], COMMITTED_LABELS, COMMITTED_LABELS, dict(labels), [])["status"]


# ---------------------------------------------------------------------------------------------------- tasks (--jobs)

def source_spec(layer: str, parser: str, blob: str | None = None, path: Path | None = None, sha: str | None = None,
                extra: frozenset = frozenset(), tag: str | None = None) -> dict:
    """What a fresh-stream task scores: R525's module under `parser` (with A1's flags as `extra`) on `layer`, whose
    data is a pinned layer read by blob or a synthetic layer read from the run cache with its sha256 checked."""
    return {"layer": layer, "parser": parser, "tag": tag or parser, "extra": sorted([r, i] for r, i in extra),
            "blob": blob, "file": None if path is None else str(path), "sha256": sha}


def stand_in_source(s: dict, parser: str) -> dict:
    if s["name"] in LAYERS:
        return source_spec(s["name"], parser, blob=s["name"])
    return source_spec(s["name"], parser, path=s["path"], sha=s["sha256"])


def source_data(spec: dict) -> dict:
    """A source's layer: a pinned layer read by blob, or a synthetic layer from the run cache with its sha256 checked;
    either way guarded by name and by its bytes before it is read or scored."""
    guard(spec["layer"])
    if spec["blob"] is not None:
        guard(spec["blob"])
        if spec["blob"] in TARGETS and spec["layer"] != spec["blob"]:
            raise SystemExit(f"refused: the data scored as {spec['layer']} are {spec['blob']}'s layer")
        return layer_data(spec["blob"])
    raw = Path(spec["file"]).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != spec["sha256"]:
        raise GateFailure("G1", f"{spec['layer']}: the run cache's copy does not hash to {spec['sha256']}")
    guard_data(spec["layer"], sha)
    return json.loads(raw.decode("utf-8"))


_POOLS: dict = {}


def source_pools(spec: dict) -> tuple:
    """R525's module and pools for a source, once per process (pools_of applies the guard)."""
    key = json.dumps(spec, sort_keys=True)
    if key not in _POOLS:
        m = load_r525(spec["parser"], extra=frozenset((r, int(i)) for r, i in spec["extra"]), tag=spec["tag"])
        _POOLS[key] = (m, pools_of(m, spec["layer"], source_data(spec)))
    return _POOLS[key]


def fragility_one(m, pools: dict, t: str, nperm: int, seed: int) -> dict:
    """A2 for one test: how many single-tablet removals change the call (the same fresh seed for every removal; calls
    at nperm). Every removal's result is kept, so that the counts recompute from the report."""
    full_r = run_test(m, t, pools, random.Random(seed), nperm)
    full = calls(t, full_r)
    full_branch = branch(t, full_r)
    moved, line, rows, results = 0, 0, [], []
    for i, tid in enumerate(pools["tablets"][t]):
        pool = pools[t][:i] + pools[t][i + 1:]
        r = run_test(m, t, pools, random.Random(seed), nperm, pool=pool)
        c = calls(t, r)
        results.append(dict(r, tablet=tid))
        if c != full:
            if len(c) == 1 and len(full) == 1:
                moved += 1
            else:
                line += 1
            rows.append(f"{tid}: {'/'.join(c)}")
    return {"tablets": len(pools[t]), "full pool": full, "removals with another decided label": moved,
            "removals on the line (or the full call on the line)": line, "those removals": rows,
            "full pool result": full_r, "removal results": results, "full pool branch": full_branch}


def task_result(task: dict) -> dict:
    """One task in this process: one test of one state on the fresh stream (its own Random), or A2 for one test."""
    m, pools = source_pools(task["source"])
    if task["kind"] == "fresh":
        return run_test(m, task["test"], pools, random.Random(task["seed"]), task["nperm"])
    return fragility_one(m, pools, task["test"], task["nperm"], task["seed"])


def run_task(task: dict) -> dict:
    """A task in this process (--jobs 1) or in a child interpreter under PYTHONHASHSEED=0 (--jobs N > 1)."""
    t0 = time.time()
    if RUN["jobs"] <= 1:
        out = task_result(task)
    else:
        name = re.sub(r"[^A-Za-z0-9_.-]+", "_", task["key"])
        spec = cache_path("tasks", RUN["mode"], f"{name}.json")
        res = cache_path("tasks", RUN["mode"], f"{name}.out.json")
        write_json(spec, task)
        if res.exists():
            res.unlink()
        child(["fresh-task", "--spec", str(spec), "--out", str(res)], f"fresh-task {task['key']}", f"fresh-task_{name}")
        out = json.loads(res.read_text(encoding="utf-8"))["result"]
    TIMINGS[task["key"]] = round(time.time() - t0, 1)
    return out


def fresh_task_child(a) -> None:
    """The fresh-task child: one task, its result written as JSON (floats round-trip exactly) in the run cache."""
    try:
        child_checks(a)
        task = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        out = lexical(a.out)
        assert in_run_cache(out), "a task's result lies in the run cache"
        t0 = time.time()
        result = task_result(task)
        write_json(out, {"key": task["key"], "result": result, "seconds": round(time.time() - t0, 1)})
    except GateFailure as e:
        print(json.dumps({"gate": e.gate, "detail": e.detail}), file=sys.stderr)
        raise SystemExit(OWN_RUN_GATE_EXIT)


def task_cost(task: dict, units: int = 1) -> float:
    """A scheduling estimate in microseconds (A2: units = the pool's tablets + 1)."""
    return SHUFFLE_US[task["test"]] * task["nperm"] * (units if task["kind"] == "fragility" else 1)


def run_jobs(jobs: list) -> list:
    """(cost, thunk) pairs. Each thunk starts a child interpreter, or computes in this process with --jobs 1; they run
    --jobs at a time, the costliest first (scheduling only), and the results come back in the given order."""
    order = sorted(range(len(jobs)), key=lambda i: -jobs[i][0])
    out = [None] * len(jobs)
    if RUN["jobs"] <= 1 or len(jobs) <= 1:
        for i in order:
            out[i] = jobs[i][1]()
        return out
    ex = concurrent.futures.ThreadPoolExecutor(max_workers=RUN["jobs"])
    try:
        futs = {i: ex.submit(jobs[i][1]) for i in order}
        for i in order:
            out[i] = futs[i].result()
    finally:
        ex.shutdown(wait=True, cancel_futures=True)
    return out


# ---------------------------------------------------------------------------------------------------- controls

def compare(want: list, got: list, ovis_as_cap: bool) -> list:
    if ovis_as_cap:
        assert not any("OVIS" in x for x in want), "the committed results print no OVIS, so OVIS can stand for CAP"
    shown = [x.replace("OVIS", "CAP") for x in got] if ovis_as_cap else got
    diff = [[a, b] for a, b in zip(want, shown) if a != b]
    if len(want) != len(shown):
        diff.append(["(length)", f"{len(want)} vs {len(shown)}"])
    return diff


def controls(res: dict, layers: dict) -> None:
    """G1, R712's evaluate, the unit checks, PC1, PC2 and ENGINE, in the registered order, filling res in place (a
    GateFailure, a pin, leaves the gates so far in it). The first gate that fails is recorded; the caller stops."""
    res["G1"] = check_pins(include_reports=True)
    exp = expected_values()          # G6's and G7's expected values (committed reports; no corpus read)
    res["expected_G6_G7"] = exp
    res["expected_G6_G7_consistent"] = (
        exp["r731"]["labels"] == COMMITTED_LABELS and exp["r731"]["r712_status"] == "HOLDS"
        and exp["r732"]["labels"] == {"H1": "REJECTED", "H2": "UNDETERMINED", "H3": "UNDETERMINED", "H4": "REJECTED"}
        and exp["r732"]["r712_status"] == "FAILS" and exp["r732_fresh_design"] == R732_FRESH
        and all(exp[r]["labels"] == exp[r]["state_labels"] for r in TARGETS))
    probe = {"R525's committed labels": COMMITTED_LABELS,
             "R712's labels on R732's layer (original parser)":
                 {"H1": "REJECTED", "H2": "UNDETERMINED", "H3": "UNDETERMINED", "H4": "REJECTED"}}
    res["R712_evaluate"] = {k: {"r712": r712_status(v), "r733": c22_status(v)} for k, v in probe.items()}
    res["R712_evaluate_agrees"] = all(v["r712"] == v["r733"] for v in res["R712_evaluate"].values())
    res["unit_checks"] = unit_checks()
    doc_text = DOC.read_text(encoding="utf-8").replace("\r\n", "\n") if DOC.exists() else ""
    # reported, not a gate (gate 3 is the registered one: rules, predicates, constants and Inputs tables); the round's
    # test 1 pins the document's text
    res["registration_sha256_lf"] = sha_lf(DOC) if DOC.exists() else None
    res["registration_is_the_registered_text"] = res["registration_sha256_lf"] == DOC_SHA256_LF
    res["constants_check"] = constants_check(doc_text) if doc_text else None
    # reported, not a gate: the round's test 2 holds the same check
    res["readings_check"] = readings_check(doc_text) if doc_text else None
    committed = blob_bytes(CODE["r525_results"]).decode("utf-8")
    want = without_corpus_line(committed)
    mods = {p: load_r525(p) for p in PARSERS}
    base_path = layer_file("baseline")
    syn = synthetic_layers(layers)
    # PC1's three and PC2's six own-stream runs (child interpreters; --jobs at a time)
    texts = {}

    def own(key, p, layer, path, sha, out_name, line):
        texts[key] = run_main(mods[p], layer, path, sha, out_name, line)

    jobs = [(OWN_RUN_US, functools.partial(own, ("PC1", p), p, "baseline", base_path, LAYERS["baseline"]["sha256"],
                                           f"pc1_baseline_{p}_results.txt", corpus_line("baseline"))) for p in PARSERS]
    jobs += [(OWN_RUN_US, functools.partial(own, (mode, p), p, syn[mode]["name"], syn[mode]["path"],
                                            syn[mode]["sha256"], f"pc2_{mode}_synthetic_{p}_results.txt",
                                            syn[mode]["corpus_line"]))
             for mode in ("L", "B") for p in PARSERS]
    log("controls: PC1's and PC2's own-stream runs (9)")
    run_jobs(jobs)
    # PC1: every parser on the baseline, through R525's own main() (a reproduction gate; no input for the damage rules)
    pc1 = {}
    for p in PARSERS:
        pc1[p] = {"identical_except_corpus_line": without_corpus_line(texts[("PC1", p)]) == want}
    pools = {p: pools_of(mods[p], "baseline", layers["baseline"]) for p in PARSERS}
    pc1["pools_identical_to_original"] = {p: {k: pools[p][k] == pools["original"][k] for k in pools[p]} for p in ARMS}
    mo = mods["original"]
    tabs = tablets_of(mo, layers["baseline"])
    pc1["input_on_baseline"] = {
        "tokens without '+' holding [?]": sum(lost_sign(t) for r in layers["baseline"].values() if isinstance(r, dict)
                                               for t in (r.get("transliteratedWords") or [])),
        "tokens without '+' holding '[' or ']' outside [?]": sum(
            break_mark(t) for r in layers["baseline"].values() if isinstance(r, dict)
            for t in (r.get("transliteratedWords") or [])),
        "R525 entry lines an arm reads as damaged and R525 does not": {
            arm: sum(1 for t in tabs for e in t["entries"] if flags(e.raw, e.damaged)[arm] and not e.damaged)
            for arm in ARMS},
        "standalone QI on R525 entry lines (read as OVIS by L and LB)": [
            f"{t['tid']}.{e.line_idx + 1}" for t in tabs for e in t["entries"]
            if any(isinstance(x, str) and mo.norm(x).strip() == "QI" for x in e.content)]}
    pc1["passes"] = (all(pc1[p]["identical_except_corpus_line"] for p in PARSERS)
                     and all(all(v.values()) for v in pc1["pools_identical_to_original"].values()))
    res["PC1"] = pc1
    # PC2: the baseline in the current layers' notation (lost signs; breaks): the positive control
    pc2 = {}
    for mode in ("L", "B"):
        s = syn[mode]
        block = {"rewrites": s["changes"], "sha256": s["sha256"]}
        for p in PARSERS:
            text = texts[(mode, p)]
            diff = compare(want, without_corpus_line(text), ovis_as_cap=(p != "original"))
            pn = printed_numbers(text)
            block[p] = {"equals_committed" + ("" if p == "original" else " (OVIS read as CAP)"): not diff,
                        "differing_lines": len(diff), "first_differences": diff[:10],
                        "labels": pn["labels"], "c22_as_r712_evaluates_it": r712_status(pn["labels"]),
                        "numbers": pn["numbers"]}
        must = ("L", "LB") if mode == "L" else ("LB",)
        block["required_to_reproduce"] = list(must)
        block["power"] = block["original"]["c22_as_r712_evaluates_it"] == "FAILS"
        block["passes"] = all(block[p]["differing_lines"] == 0 for p in must) and block["power"]
        pc2[mode] = block
    res["PC2"] = pc2
    # ENGINE: R525's stream replayed by the fresh-stream engine on the baseline's pools
    log("controls: ENGINE")
    cn = printed_numbers(committed)
    rep = replay_own_stream(mo, pools["original"])
    eng = {t: {"committed": list(cn["numbers"][t]), "replayed": list(as_printed(t, rep[t]))} for t in rep}
    for t in list(eng):
        eng[t]["equal"] = eng[t]["committed"] == eng[t]["replayed"]
    eng["labels_equal"] = labels_of(rep) == cn["labels"] == COMMITTED_LABELS
    eng["passes"] = all(v["equal"] for v in eng.values() if isinstance(v, dict)) and eng["labels_equal"]
    res["ENGINE"] = eng
    order = [("G1", res["expected_G6_G7_consistent"]), ("R712_evaluate", res["R712_evaluate_agrees"]),
             ("unit_checks", res["unit_checks"]["all_pass"] and bool((res["constants_check"] or {}).get("all_pass"))),
             ("PC1", pc1["passes"]), ("PC2", all(b["passes"] for b in pc2.values())), ("ENGINE", eng["passes"])]
    res["first_failed_gate"] = next((g for g, ok in order if not ok), None)
    res["all_pass"] = res["first_failed_gate"] is None


def controls_detail(res: dict, gate: str) -> str:
    """What failed in a control gate (recorded with the verdict)."""
    if gate == "G1":
        return "the committed reports that G6 and G7 read do not hold the registered labels and design"
    if gate == "R712_evaluate":
        return f"R712's evaluate and R733's status function disagree: {json.dumps(res['R712_evaluate'])}"
    if gate == "unit_checks":
        bad = [k for k, v in res["unit_checks"].items() if k != "all_pass" and not all(v)]
        bad += [f"constants_check {k}" for k, v in (res["constants_check"] or {"(no document)": False}).items()
                if k != "all_pass" and not v]
        return "failing: " + ", ".join(bad)
    if gate == "PC1":
        pc1 = res["PC1"]
        bad = [p for p in PARSERS if not pc1[p]["identical_except_corpus_line"]]
        bad += [f"{p} pools {k}" for p, v in pc1["pools_identical_to_original"].items() for k, ok in v.items() if not ok]
        return "not reproduced: " + ", ".join(bad)
    if gate == "PC2":
        return "; ".join(f"{mode}: " + ", ".join(f"{p} differing lines {b[p]['differing_lines']}"
                                                 for p in b["required_to_reproduce"]) + f", power {b['power']}"
                         for mode, b in res["PC2"].items() if not b["passes"])
    if gate == "ENGINE":
        return "not reproduced: " + ", ".join(t for t, v in res["ENGINE"].items()
                                              if isinstance(v, dict) and not v["equal"]) + \
            ("" if res["ENGINE"]["labels_equal"] else ", labels")
    return gate


# ---------------------------------------------------------------------------------------------------- the target section

def pattern(seq: list) -> list:
    first = {}
    return [first.setdefault(x, len(first)) for x in seq]


def g9_relabel_ok(relabelled: list | None, exact: bool) -> bool:
    """G9's H2 clause on the tablets whose literal sequence differs. On the targets (exact) the census fact is that
    HT 38 is the only one, so it must differ (CAP on R731's layer, QI read as OVIS on R732's); on the stand-ins S_L and
    S_B, which both write QI, only the subset (no other tablet differs) applies."""
    if relabelled is None:
        return False
    return relabelled == sorted(G9_H2_RELABEL) if exact else set(relabelled) <= set(G9_H2_RELABEL)


def g9_pools(pools: dict, arm: str, exact: bool) -> dict:
    """G9 on the pools (before any statistic under the arm): H2's pools on the two layers are equal tablet by tablet up
    to a renaming of commodities, HT 38 is the only tablet whose literal sequence differs (exact: the registered run;
    see g9_relabel_ok), H4's pools are equal, and the records whose H1 quantities differ are among the listed ones."""
    a, b = pools["r731"][arm], pools["r732"][arm]
    h2a = list(zip(a["tablets"]["H2"], a["H2"]))
    h2b = list(zip(b["tablets"]["H2"], b["H2"]))
    h2_pattern_equal = [(t, pattern(s)) for t, s in h2a] == [(t, pattern(s)) for t, s in h2b]
    relabelled = sorted({t for (t, s), (u, v) in zip(h2a, h2b) if t == u and s != v}) if len(h2a) == len(h2b) else None
    h4_equal = list(zip(a["tablets"]["H4"], a["H4"])) == list(zip(b["tablets"]["H4"], b["H4"]))
    h1a, h1b = dict(zip(a["tablets"]["H1"], a["H1"])), dict(zip(b["tablets"]["H1"], b["H1"]))
    h1_diff = sorted(t for t in set(h1a) | set(h1b) if h1a.get(t) != h1b.get(t))
    out = {"H2 patterns equal": h2_pattern_equal, "H2 tablets whose literal sequence differs": relabelled,
           "H4 pools equal": h4_equal, "H1 records that differ": h1_diff}
    out["passes"] = (h2_pattern_equal and g9_relabel_ok(relabelled, exact) and h4_equal
                     and set(h1_diff) <= set(G9_H1_RECORDS[arm]))
    return out


def g9_fresh(fresh: dict, arm: str) -> dict:
    """G9 after the fresh stream: the arm's H2 and H4 results are identical on the two layers."""
    keys = ("n_units", "obs_mean", "null_mean", "null_sd", "p")
    same = {t: all(fresh["r731"][arm][t][k] == fresh["r732"][arm][t][k] for k in keys) for t in ("H2", "H4")}
    return {"fresh H2 and H4 identical": same, "passes": all(same.values())}


def a1_flags(layers: dict, source: str, data_source: dict) -> frozenset:
    """A1's flags: the lines L flags on the source layer and the original parser does not, in records whose entry
    lines are aligned with the baseline's, as (record, line index) on the baseline. A1 previews L's level, so the
    source is guarded by name and its data may not be a target's layer under another name."""
    guard(source)
    for t in TARGETS:
        if t != source and t in layers and data_source == layers[t]:
            raise SystemExit(f"refused: A1's source {source} holds {t}'s layer")
    mo, ml = load_r525("original"), load_r525("L")
    out = set()
    for rid, rec in data_source.items():
        if not isinstance(rec, dict) or not mo.is_admin(rid, rec):
            continue
        b = layers["baseline"].get(rid)
        if not isinstance(b, dict) or not mo.is_admin(rid, b):
            continue
        tw = rec.get("transliteratedWords") or []
        eo, el = mo.build_entries(rid, tw), ml.build_entries(rid, tw)
        eb = mo.build_entries(rid, b.get("transliteratedWords") or [])
        if not eo or [e.line_idx for e in eo] != [e.line_idx for e in eb]:
            continue
        out |= {(rid, x.line_idx) for x, y in zip(el, eo) if x.damaged and not y.damaged}
    return frozenset(out)


def expected_values() -> dict:
    """G6's and G7's expected values, read from the committed reports by blob (no corpus is read)."""
    out = {}
    for role, key in (("r731", "r712_on_r731"), ("r732", "r712_on_r732")):
        d = json.loads(blob_bytes(REPORTS[key]).decode("utf-8"))
        if d["input_hashes"]["current"] != LAYERS[role]["sha256"]:
            raise GateFailure("G6", f"{key}: input_hashes.current is not the sha256 of {role}'s layer")
        row = next(r for r in d["rows"] if r["id"] == "C22")
        out[role] = {"labels": row["current"], "r712_status": row["status"]}
    d = json.loads(blob_bytes(REPORTS["r732_adoption"]).decode("utf-8"))
    c22 = d["sources_of_moves"]["decomposition"]["r712"]["C22"]
    for role, state in (("r731", "pre_r732"), ("r732", "current")):
        st = c22["states"][state]
        out[role]["quantities"] = {k: st[k] for k in ("H2_n", "H2_G", "H2_null", "H2_p", "H2_effect", "H2_perfect",
                                                      "H4_n", "H4_G", "H4_null", "H4_p", "H4_effect", "H4_perfect")}
        out[role]["state_labels"] = {h: st[h] for h in ("H1", "H2", "H3", "H4")}
        out[role]["r732_fresh_p"] = {t: c22["fresh_stream"]["states"][state][t]["p"] for t in ("H2", "H4")}
    out["r732_fresh_design"] = {"nperm": c22["fresh_stream"]["nperm"], "seeds": c22["fresh_stream"]["seeds"]}
    return out


def _printed(groups, i: int, kind):
    """One number as R525 prints it, or None where R525 printed no such line."""
    return None if groups is None or groups[i] is None else kind(groups[i])


def g6_check(own: dict, expected: dict) -> dict:
    """G6 (registered run): the original parser's own stream repeats R712's labels and R732's recorded quantities.
    Every field is recorded with the value got and the value expected."""
    out = {}
    for role in TARGETS:
        n = own[role]["original"]["numbers"]
        got = {"H2_n": _printed(n["H2"], 0, int), "H2_G": _printed(n["H2"], 1, float),
               "H2_null": _printed(n["H2"], 2, float), "H2_p": _printed(n["H2"], 4, float),
               "H2_effect": _printed(n["H2_effect_perfect"], 0, float),
               "H2_perfect": _printed(n["H2_effect_perfect"], 1, int), "H4_n": _printed(n["H4"], 0, int),
               "H4_G": _printed(n["H4"], 1, float), "H4_null": _printed(n["H4"], 2, float),
               "H4_p": _printed(n["H4"], 4, float), "H4_effect": _printed(n["H4_effect_perfect"], 0, float),
               "H4_perfect": _printed(n["H4_effect_perfect"], 1, int)}
        e = expected[role]
        lab = own[role]["original"]["labels"]
        fields = {"labels (R712's row)": {"got": lab, "expected": e["labels"], "equal": lab == e["labels"]},
                  "labels (R732's state)": {"got": lab, "expected": e["state_labels"],
                                            "equal": lab == e["state_labels"]}}
        for k, v in got.items():
            fields[k] = {"got": v, "expected": e["quantities"][k], "equal": v == e["quantities"][k]}
        out[role] = {"fields": fields, "passes": all(f["equal"] for f in fields.values())}
    out["passes"] = all(out[r]["passes"] for r in TARGETS)
    return out


def g7_check(r732s: dict, expected: dict) -> dict:
    """G7 (registered run): R732's fresh stream, replayed with the original parser, repeats R732's values, compared as
    round(p, 6). Every field is recorded with the value got and the value expected."""
    out = {}
    for role in TARGETS:
        fields = {}
        for t in ("H2", "H4"):
            got, exp = round(r732s[role]["original"][t]["p"], 6), expected[role]["r732_fresh_p"][t]
            fields[f"{t} p"] = {"got": got, "expected": exp, "equal": got == exp}
        out[role] = {"fields": fields, "passes": all(f["equal"] for f in fields.values())}
    out["design"] = {"got": R732_FRESH, "expected": expected["r732_fresh_design"],
                     "equal": expected["r732_fresh_design"] == R732_FRESH}
    out["passes"] = out["design"]["equal"] and all(out[r]["passes"] for r in TARGETS)
    return out


def gate_detail(gate: str, result) -> str:
    """The mismatch behind a failed target-section gate (recorded with RUN_STOPPED)."""
    if gate in ("G6", "G7"):
        rows = [f"{role} {k}: got {json.dumps(f['got'])}, expected {json.dumps(f['expected'])}"
                for role in TARGETS for k, f in result[role]["fields"].items() if not f["equal"]]
        if gate == "G7" and not result["design"]["equal"]:
            rows.append(f"design: got {json.dumps(result['design']['got'])}, "
                        f"expected {json.dumps(result['design']['expected'])}")
        return "; ".join(rows)
    if gate == "G8":
        return "H3's pairs and taus differ under an arm on: " + ", ".join(r for r, ok in result.items() if not ok)
    if gate == "G9":
        return "under L: " + json.dumps({k: v for k, v in result.items() if k != "passes"}, ensure_ascii=False)
    return gate


def phase_note(phase: str | None) -> str:
    """What a stopped or unfinished run states about the arms: STOP_NOTE before the registered fresh stream; during it,
    STOP_NOTE and that the arms' fresh-stream results may exist in the run cache; from the arms' own streams on, that
    R525's results files under an arm may exist in the run cache. Whatever exists there is not in the outputs."""
    if phase in ARM_LABEL_PHASES:
        return ARMS_STARTED_NOTE
    return FRESH_STARTED_NOTE if phase == FRESH_PHASE else STOP_NOTE


def stop(rep: dict, gate: str, detail: str) -> dict:
    """A failed gate, recorded: the verdict (CONTROL_FAILS or RUN_STOPPED (<gate>)), the mismatch, the phase the run
    had reached, the note that no label under an arm was computed (phase_note), and the verdict's reading."""
    v = verdict(gate, None)
    rep.update({"first_failed_gate": gate, "verdict": v, "verdict_printed": v, "detail": detail,
                "phase reached": RUN["phase"], "note": phase_note(RUN["phase"])})
    rep["readings"] = readings_printed(rep)
    return rep


_PATH_MASKS = (re.compile(r"(?<![A-Za-z0-9_])(?:[A-Za-z]:[\\/]|\\\\[A-Za-z0-9_.-]{2,}[\\/])[^\s'\"]*"),
               re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/[^\s'\"]*"))


def portable(text: str) -> str:
    """A message as the outputs may hold it: the run cache and the repository named, any other absolute path masked,
    and backslashes written '/' (a relative Windows path, JSON-escaped, would read as a UNC path), so that
    tools/repo_audit.py's path patterns find nothing in the report or the transcript; at most 1,000 characters."""
    for base, name in ((RUNS, "<run cache>"), (ROOT, "<repository>")):
        for form in sorted({str(base), str(base.resolve()), base.as_posix(), base.resolve().as_posix()}, key=len,
                           reverse=True):
            text = text.replace(form, name)
    for rx in _PATH_MASKS:
        text = rx.sub("<path>", text)
    return text.replace("\\", "/")[:1000]


def abort(rep: dict, exc: BaseException) -> dict:
    """A run that an error (not a gate's) ended, recorded so that it can be committed: the phase it reached and the
    error, without machine paths (the traceback is in the run cache's log), the note on the arms (phase_note), and no
    verdict, because the run gave none."""
    phase = RUN["phase"]
    rep.update({"verdict": None, "verdict_printed": DID_NOT_COMPLETE,
                "aborted": {"phase reached": phase, "error": f"{type(exc).__name__}: {portable(str(exc))}"},
                "note": phase_note(phase), "readings": []})
    return rep


def readings_printed(rep: dict) -> list:
    """The readings printed with the verdict, in the document's order: the verdict's; LB's, beside an arm label;
    ORIGINAL_NOT_REPLICATED's, R731_MOVED's and the HOLDS by starvation's where they apply. A run that did not
    complete has no verdict and so no reading."""
    if rep.get("aborted"):
        return []
    v = rep["verdict"]
    names = {"RUN_STOPPED" if v.startswith("RUN_STOPPED") else v}
    if v in ARM_LABELS:
        names.add("`LB` (sensitivity)")
        if "ORIGINAL_NOT_REPLICATED" in rep.get("qualifiers", []):
            names.add("ORIGINAL_NOT_REPLICATED")
        if "R731_MOVED" in rep.get("r731_question", {}).values():
            names.add("R731_MOVED (per arm)")
        if rep.get("holds_by_starvation"):
            names.add("A HOLDS by starvation")
    return [{"name": n, "text": t} for n, t in READINGS.items() if n in names]


def state_record(f: dict, own: dict, pools: dict, r732_stream: dict | None = None) -> dict:
    """One state: its fresh-stream calls (with branches) and C22's statuses, the own stream's labels and status,
    R732's stream (the layers only) and the grain-lead and admin counts."""
    cs = {t: calls(t, f[t]) for t in LABELLED}
    sts = c22_statuses(cs)
    st = {"fresh": f, "calls": cs, "branches": {t: branch(t, f[t]) for t in LABELLED}, "statuses": sts,
          "status": decided(sts), "holds_by_starvation": holds_by_starvation(decided(sts), f["H4"]["n_units"]),
          "own": own}
    if r732_stream is not None:
        st["r732_stream"] = {t: dict(r, calls=calls(t, r), branch=branch(t, r)) for t, r in r732_stream.items()}
    st["grain_lead"], st["n_admin"] = pools["grain_lead"], pools["n_admin"]
    return st


def target_section(layers: dict, stand_ins: dict, nperm: dict, synthetic_mode: bool, rep: dict) -> dict:
    """The target section, in the registered order: the baseline's pools (identical under the three parsers;
    asserted); the original parser's own stream (G6) and R732's stream (G7); the arms' pools, G8 and G9 on the pools
    (before any statistic under an arm); the registered fresh stream on the baseline once and on both layers under every
    parser, G8 and G9 on its results; only then the arms' own streams, R732's stream under the arms, A1 and A2; then the
    calls, statuses, labels, qualifiers and readings. stand_ins: role ('r731', 'r732') -> {'name', 'data', 'path',
    'sha256', 'corpus_line'}. In --synthetic mode G6 and G7 are skipped and G9 is reported, not gated. rep is filled in
    place; a gate that fails here is recorded by stop() with its mismatch."""
    rep.update({"mode": "synthetic" if synthetic_mode else "registered", "nperm": nperm, "stand_ins":
                {r: {"name": s["name"], "corpus_line": s["corpus_line"]} for r, s in stand_ins.items()}})
    gates = rep["gates"] = {}
    roles = list(stand_ins)
    fresh_design = {"nperm": nperm["fresh"], "seeds": FRESH["seeds"]}
    r732_design = {"nperm": nperm["r732"], "seeds": R732_FRESH["seeds"]}
    frag_design = {"nperm": nperm["fragility"], "seeds": FRAGILITY["seeds"]}
    src = {role: {p: stand_in_source(s, p) for p in PARSERS} for role, s in stand_ins.items()}
    base_src = source_spec("baseline", "original", blob="baseline")
    own, fresh, r732s, pools = ({r: {} for r in roles} for _ in range(4))

    def own_run(role, p):
        s = stand_ins[role]
        text = run_main(load_r525(p), s["name"], s["path"], s["sha256"], f"{role}_{p}_results.txt", s["corpus_line"])
        pn = printed_numbers(text)
        own[role][p] = {"labels": pn["labels"], "status": r712_status(pn["labels"]), "numbers": pn["numbers"]}

    def tasks_of(key, source, design, tests, kind="fresh"):
        return [{"key": f"{key}/{t}", "source": source, "kind": kind, "test": t, "nperm": design["nperm"],
                 "seed": design["seeds"][t]} for t in tests]

    def run_tasks(tasks, units=None, extra_jobs=()):
        """The tasks and any further (cost, thunk) jobs, --jobs at a time; the tasks' results by key."""
        units = units or {}
        jobs = list(extra_jobs) + [(task_cost(x, units.get(x["key"], 1)), functools.partial(run_task, x))
                                   for x in tasks]
        res = run_jobs(jobs)[len(extra_jobs):]
        return {x["key"]: r for x, r in zip(tasks, res)}

    # 1. the original parser: own stream (G6) and R732's stream (G7)
    set_phase(PHASES[2])
    # the baseline: its pools are the same under the three parsers (asserted); its fresh stream runs once, below
    base_pools = {p: source_pools(source_spec("baseline", p, blob="baseline"))[1] for p in PARSERS}
    assert all(base_pools[p] == base_pools["original"] for p in ARMS), "the parsers' pools differ on the baseline"
    for role in roles:
        pools[role]["original"] = source_pools(src[role]["original"])[1]
    tasks = [x for role in roles for x in tasks_of(f"r732/{role}/original", src[role]["original"], r732_design,
                                                   ("H2", "H4"))]
    got = run_tasks(tasks, extra_jobs=[(OWN_RUN_US, functools.partial(own_run, role, "original")) for role in roles])
    for role in roles:
        r732s[role]["original"] = {t: got[f"r732/{role}/original/{t}"] for t in ("H2", "H4")}
    failed = None
    if synthetic_mode:
        gates["G6"] = gates["G7"] = "skipped (synthetic stand-ins)"
    else:
        expected = expected_values()
        gates["G6"], gates["G7"] = g6_check(own, expected), g7_check(r732s, expected)
        failed = "G6" if not gates["G6"]["passes"] else "G7" if not gates["G7"]["passes"] else None
    # 2. the arms' pools; G8 and G9 on the pools, before any statistic under an arm
    set_phase(PHASES[3])
    for role in roles:
        for p in ARMS:
            pools[role][p] = source_pools(src[role][p])[1]
    gates["G8"] = {role: all(pools[role][p]["H3"] == pools[role]["original"]["H3"] for p in ARMS) for role in roles}
    gates["G9"] = {arm: g9_pools(pools, arm, exact=not synthetic_mode) for arm in ARMS}
    if failed is None and not all(gates["G8"].values()):
        failed = "G8"
    if failed is None and not synthetic_mode and not gates["G9"]["L"]["passes"]:
        failed = "G9"
    lb_withheld = not synthetic_mode and not gates["G9"]["LB"]["passes"]
    if failed is not None:
        return stop(rep, failed, gate_detail(failed, gates["G9"]["L"] if failed == "G9" else gates[failed]))
    # 3. the registered fresh stream: the baseline once, and both layers under every parser; G8 and G9 on its results
    set_phase(PHASES[4])
    tasks = tasks_of("fresh/baseline", base_src, fresh_design, TESTS)
    tasks += [x for role in roles for p in PARSERS for x in tasks_of(f"fresh/{role}/{p}", src[role][p], fresh_design,
                                                                     TESTS)]
    got = run_tasks(tasks)
    base_fresh = {t: got[f"fresh/baseline/{t}"] for t in TESTS}
    for role in roles:
        for p in PARSERS:
            fresh[role][p] = {t: got[f"fresh/{role}/{p}/{t}"] for t in TESTS}
    gates["G8 (fresh)"] = {role: all(fresh[role][p]["H3"] == fresh[role]["original"]["H3"] for p in ARMS)
                           for role in roles}
    gates["G9 (fresh)"] = {arm: g9_fresh(fresh, arm) for arm in ARMS}
    if not all(gates["G8 (fresh)"].values()):
        return stop(rep, "G8", gate_detail("G8", gates["G8 (fresh)"]))
    if not synthetic_mode and not gates["G9 (fresh)"]["L"]["passes"]:
        return stop(rep, "G9", gate_detail("G9", gates["G9 (fresh)"]["L"]))
    lb_withheld = lb_withheld or (not synthetic_mode and not gates["G9 (fresh)"]["LB"]["passes"])
    # 4. every gate passed: the arms' own streams, R732's stream under the arms, A1 and A2
    set_phase(PHASES[5])
    a1_src = stand_ins["r731"]
    guard(a1_src["name"])
    extra = a1_flags(layers, a1_src["name"], a1_src["data"])
    a1_tag = f"A1_{a1_src['name']}"
    m_a1 = load_r525("L", extra=extra, tag=a1_tag)
    a1_text = {}

    def a1_own():
        a1_text["text"] = run_main(m_a1, "baseline_A1", layer_file("baseline"), LAYERS["baseline"]["sha256"],
                                   "baseline_A1_results.txt",
                                   corpus_line("baseline") + f" (A1: {len(extra)} lines flagged from {a1_src['name']})")

    a2_names = {"baseline (original)": (base_src, base_pools["original"]),
                f"L on {a1_src['name']}": (src["r731"]["L"], pools["r731"]["L"])}
    tasks = [x for role in roles for p in ARMS for x in tasks_of(f"r732/{role}/{p}", src[role][p], r732_design,
                                                                 ("H2", "H4"))]
    tasks += tasks_of("A1", source_spec("baseline_A1", "L", blob="baseline", extra=extra, tag=a1_tag), fresh_design,
                      TESTS)
    a2_tasks = [x for k, (s, _) in a2_names.items() for x in tasks_of(f"A2/{k}", s, frag_design, ("H2", "H4"),
                                                                      kind="fragility")]
    units = {f"A2/{k}/{t}": len(pl["tablets"][t]) + 1 for k, (_, pl) in a2_names.items() for t in ("H2", "H4")}
    got = run_tasks(tasks + a2_tasks, units=units,
                    extra_jobs=[(OWN_RUN_US, functools.partial(own_run, role, p)) for role in roles for p in ARMS]
                    + [(OWN_RUN_US, a1_own)])
    for role in roles:
        for p in ARMS:
            r732s[role][p] = {t: got[f"r732/{role}/{p}/{t}"] for t in ("H2", "H4")}
    # the states: the baseline once (the three parsers' pools are identical there), then both layers under every parser
    set_phase(PHASES[6])
    base_own_text = run_main(load_r525("original"), "baseline", layer_file("baseline"), LAYERS["baseline"]["sha256"],
                             "pc1_baseline_original_results.txt", corpus_line("baseline"))   # PC1's run (cached)
    bpn = printed_numbers(base_own_text)
    states = {"baseline": {"every parser": state_record(
        base_fresh, {"labels": bpn["labels"], "status": r712_status(bpn["labels"]), "numbers": bpn["numbers"]},
        base_pools["original"])}}
    for role in roles:
        states[role] = {p: state_record(fresh[role][p], own[role][p], pools[role][p], r732s[role][p]) for p in PARSERS}
    # everything from here on is collected in res and enters the report in one step at the end, so that a run an error
    # ends in this phase holds no state, call or label (abort())
    res = {"states": states}
    # the labels: L's (the verdict) and LB's (the sensitivity); the original parser has no label, only its statuses
    s731 = {p: states["r731"][p]["status"] for p in PARSERS}
    s732 = {p: states["r732"][p]["status"] for p in PARSERS}
    lab = {arm: arm_label(s731[arm], s732[arm]) for arm in ARMS}
    shown = {arm: printed_label(lab[arm], s731[arm], s732[arm]) for arm in ARMS}
    if lb_withheld:
        lab["LB"] = shown["LB"] = LB_WITHHELD
    res["labels"] = lab
    res["label_statuses"] = {arm: {"r731": s731[arm], "r732": s732[arm]} for arm in ARMS}
    res["labels_printed"] = shown
    res["original_statuses"] = {"r731": s731["original"], "r732": s732["original"]}
    res["first_failed_gate"] = None
    res["verdict"] = verdict(None, lab[DECIDING_ARM])
    res["verdict_printed"] = shown[DECIDING_ARM]
    res["qualifiers"] = [lb_qualifier(shown[DECIDING_ARM], shown["LB"]),
                         f"original parser (registered stream): R731 {s731['original']}, R732 {s732['original']}"]
    if not original_replicated(s731["original"], s732["original"]):
        res["qualifiers"].append("ORIGINAL_NOT_REPLICATED")
    res["r731_question"] = {arm: r731_question(states["r731"][arm]["calls"], states["r731"]["original"]["calls"])
                            for arm in ARMS}
    # the own stream: calls whose own-stream label is not among the fresh-stream calls, per state; and, under an arm
    # whose pools are equal on the two layers (G9), H2's and H4's own-stream values that differ between the layers
    # (stream-position effects: H1's pool, drawn first from the same stream, is not equal)
    ovf = {f"{role} / {p}": own_vs_fresh(st["own"]["labels"], st["calls"]) for role, by in states.items()
           for p, st in by.items()}
    spe = {}
    for arm in ARMS:
        if not gates["G9"][arm]["passes"]:
            spe[arm] = "not applicable (G9: the arm's pools differ between the layers)"
            continue
        spe[arm] = {t: {"r731": list(own["r731"][arm]["numbers"][t]), "r732": list(own["r732"][arm]["numbers"][t])}
                    for t in ("H2", "H4") if own["r731"][arm]["numbers"][t] != own["r732"][arm]["numbers"][t]}
    res["own_stream_position_effects"] = spe
    # A1: the baseline with L's added flags of R731's layer (the stand-in S_L in --synthetic mode)
    a1_fresh = {t: got[f"A1/{t}"] for t in TESTS}
    a1_calls = {t: calls(t, a1_fresh[t]) for t in LABELLED}
    a1_statuses = c22_statuses(a1_calls)
    a1_status = decided(a1_statuses)
    a1_own = printed_numbers(a1_text["text"])["labels"]
    res["A1"] = {"lines flagged": len(extra), "flagged": sorted(f"{r}.{i + 1}" for r, i in extra),
                 "calls": a1_calls, "status": a1_status,
                 "holds_by_starvation": holds_by_starvation(a1_status, a1_fresh["H4"]["n_units"]),
                 "H4 tablets": a1_fresh["H4"]["n_units"], "own": {"labels": a1_own, "status": r712_status(a1_own)},
                 "statuses": a1_statuses, "branches": {t: branch(t, a1_fresh[t]) for t in LABELLED}, "fresh": a1_fresh}
    ovf["A1"] = own_vs_fresh(a1_own, a1_calls)
    res["own_stream_vs_fresh"] = {k: v for k, v in ovf.items() if v}
    res["holds_by_starvation"] = ([f"{role} / {p}" for role, by in states.items() for p, st in by.items()
                                   if st["holds_by_starvation"]] + (["A1"] if res["A1"]["holds_by_starvation"] else []))
    # A2: fragility on the baseline (original) and under L on R731's layer
    res["A2"] = {k: {t: got[f"A2/{k}/{t}"] for t in ("H2", "H4")} for k in a2_names}
    rep.update(res)
    rep["readings"] = readings_printed(rep)
    return rep


# ---------------------------------------------------------------------------------------------------- the transcript

def render_readings(L: list, rep: dict) -> None:
    L.append("Readings (printed with the verdict):")
    for r in rep["readings"]:
        L.extend(f"  {x}" for x in r["text"].rstrip("\n").split("\n"))


def render_controls(L: list, c: dict) -> None:
    """The controls as the transcript prints them; a run stopped inside them prints what it reached."""
    L.append("Controls (gates 1 to 6, in the registered order):")
    for k, v in c.get("G1", {}).items():
        L.append(f"  G1 pin, {k}: {v}")
    if "expected_G6_G7_consistent" in c:
        e = c["expected_G6_G7"]
        L.append("  G1, the committed reports G6 and G7 read: R712's C22 rows " + "; ".join(
            f"{r} {e[r]['r712_status']} {json.dumps(e[r]['labels'])}" for r in TARGETS)
            + f"; R732's fresh stream {json.dumps(e['r732_fresh_design'])}: as registered "
            f"{c['expected_G6_G7_consistent']}")
    if "R712_evaluate" in c:
        L.append("  R712's evaluate (from its blob) against R733's status function: " + "; ".join(
            f"{k}: R712 {v['r712']}, R733 {v['r733']}" for k, v in c["R712_evaluate"].items())
            + f"; agree {c['R712_evaluate_agrees']}")
    if "unit_checks" in c:
        u = c["unit_checks"]
        L.append("  unit checks on fabricated values and the README's forms: " + ", ".join(
            f"{k} {sum(v)}/{len(v)}" for k, v in u.items() if k != "all_pass") + f"; all pass {u['all_pass']}")
    if "registration_sha256_lf" in c:
        L.append(f"  the registration read: sha256 (LF) {c['registration_sha256_lf']}, the registered text "
                 f"{c['registration_is_the_registered_text']} (reported, not a gate; the round's test 1 pins it)")
        if c.get("constants_check") is not None:
            L.append("  its Registered constants and Inputs tables against the script: " + ", ".join(
                f"{k} {v}" for k, v in c["constants_check"].items()))
        if c.get("readings_check") is not None:
            r = c["readings_check"]
            blocks = [k for k in r if k not in ("same blocks", "all_pass")]
            L.append(f"  its Readings against the script's (test 2; not a gate): {sum(r[k] for k in blocks)} of "
                     f"{len(blocks)} blocks equal, the same blocks {r['same blocks']}")
    if "PC1" in c:
        pc1 = c["PC1"]
        L.append("  PC1, R525's main() on the baseline reproduces R525's committed results file (the corpus line "
                 "excepted): " + ", ".join(f"{p} {pc1[p]['identical_except_corpus_line']}" for p in PARSERS)
                 + "; the arms' pools equal the original's: " + ", ".join(
                     f"{a} {all(v.values())}" for a, v in pc1["pools_identical_to_original"].items())
                 + f"; passes {pc1['passes']}")
        L.append("    the parsers' input on the baseline: " + json.dumps(pc1["input_on_baseline"], ensure_ascii=False))
    for mode, b in c.get("PC2", {}).items():
        r = b["rewrites"]
        L.append(f"  PC2, S_{mode} (sha256 {b['sha256']}): "
                 + "; ".join(f"{k} {v}" for k, v in r.items() if k != "lines")
                 + f"; must reproduce: {', '.join(b['required_to_reproduce'])}; power (the original parser's C22 "
                 f"FAILS) {b['power']}; passes {b['passes']}")
        for x in r["lines"]:
            L.append(f"      {x}")
        for p in PARSERS:
            pb = b[p]
            eq = next(k for k in pb if k.startswith("equals_committed"))
            L.append(f"    {p}: {eq} {pb[eq]} ({pb['differing_lines']} differing lines); labels "
                     f"{json.dumps(pb['labels'])}; C22 as R712 evaluates it {pb['c22_as_r712_evaluates_it']}")
    if "ENGINE" in c:
        e = c["ENGINE"]
        L.append("  ENGINE, R525's stream replayed by the fresh-stream engine on the baseline's pools (replayed / "
                 "committed): " + "; ".join(f"{t} {' '.join(v['replayed'])} / {' '.join(v['committed'])}"
                                           for t, v in e.items() if isinstance(v, dict))
                 + f"; labels equal {e['labels_equal']}; passes {e['passes']}")
    if "first_failed_gate" in c:
        L.append(f"  first control that fails: {c['first_failed_gate'] or 'none'}")


def render_fresh(L: list, fresh: dict, calls_: dict, branches: dict) -> None:
    """One state's (or A1's) registered fresh stream: every call with its tablets (or pairs) and the branch of R525's
    rule that gives its point label, then the hoisted control's numbers (no label, as in R525)."""
    for t in LABELLED:
        r = fresh[t]
        eff = (r["obs_mean"] - r["null_mean"]) if t != "H3" else r["obs_mean"]
        L.append(f"    {t}: n {r['n_units']}, observed {r['obs_mean']:.4f} against {r['null_mean']:.4f} (sd "
                 f"{r['null_sd']:.4f}), {'effect' if t != 'H3' else 'tau'} {eff:+.4f}, p {r['p']:.6f}: "
                 f"{'/'.join(calls_[t])} ({branches[t]})")
    h = fresh["H2_hoisted"]
    L.append(f"    hoisted control (no label): n {h['n_units']}, observed {h['obs_mean']:.4f} against "
             f"{h['null_mean']:.4f} (sd {h['null_sd']:.4f}), effect {h['obs_mean'] - h['null_mean']:+.4f}, "
             f"p {h['p']:.6f}")


def render(rep: dict) -> str:
    """The transcript, rendered from the report alone (test 3: render(report) equals the results file)."""
    L = [f"R733 -- R525'S ENTRY-ORDERING TESTS WITH A NOTATION-AWARE PARSER ({MODE_TITLES[rep['mode']]})", "=" * 118]
    reg, scr = rep["registration"], rep["script"]
    L.append(f"Registration: {reg['path']} sha256 (LF) {reg['sha256_lf']}. Script: {scr['path']} sha256 (LF) "
             f"{scr['sha256_lf']}. Python {rep['python']}.")
    L.append("Parsers: original = R525 as committed (a token holds U+1076B); L = original + a token without '+' holds "
             "'[?]', and QI = OVIS (decides the verdict); LB = L + a token without '+' holds '[' or ']' outside '[?]' "
             "(a sensitivity, no weight in the verdict).")
    o = rep["own_stream"]
    L.append(f"R525's own stream (each main() in a fresh interpreter under PYTHONHASHSEED=0): seed {o['seed']}; "
             + ", ".join(f"{k} {v:,}" for k, v in o["nperm"].items()) + " shuffles, from one stream.")
    if "census" in rep:
        L.append(f"Census (line features only; no pool, mean or p): {rep['census']['file']} sha256 "
                 f"{rep['census']['sha256']}")
    if "controls" in rep:
        render_controls(L, rep["controls"])
    if "gates" in rep:
        L.append(f"R733 target section ({rep['mode']}); shuffles: "
                 + ", ".join(f"{k} {v:,}" for k, v in rep["nperm"].items()))
        for role, s in rep.get("stand_ins", {}).items():
            L.append(f"  {role}: {s['corpus_line']}")
        L.append("Gates:")
        for g, v in rep["gates"].items():
            L.append(f"  {g}: {v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)}")
    if rep.get("aborted"):
        a = rep["aborted"]
        L.append(f"VERDICT: {rep['verdict_printed']} ({rep['note']})")
        L.append(f"  phase reached: {a['phase reached']}")
        L.append(f"  error: {a['error']}")
        return "\n".join(L) + "\n"
    if rep.get("first_failed_gate"):
        L.append(f"VERDICT: {rep['verdict_printed']} ({rep['note']})")
        L.append(f"  detail: {rep['detail']}")
        L.append(f"  phase reached: {rep['phase reached']}")
        render_readings(L, rep)
        return "\n".join(L) + "\n"
    for role, by in rep["states"].items():
        for p, st in by.items():
            starved = f" by starvation (H4 n {st['fresh']['H4']['n_units']} < 8)" if st["holds_by_starvation"] else ""
            L.append(f"[{role} / {p}] C22 {st['status']}{starved} (statuses {'/'.join(st['statuses'])}); own stream "
                     f"{st['own']['status']} {json.dumps(st['own']['labels'])}")
            render_fresh(L, st["fresh"], st["calls"], st["branches"])
            tail = f"grain lead {st['grain_lead']}; admin tablets {st['n_admin']}"
            if "r732_stream" in st:
                L.append("    R732's stream: " + "; ".join(
                    f"{t} n {v['n_units']}, p {v['p']:.6f}: {'/'.join(v['calls'])} ({v['branch']})"
                    for t, v in st["r732_stream"].items()) + f"; {tail}")
            else:
                L.append(f"    {tail}")
    L.append(f"Labels: L {rep['labels_printed']['L']}; LB {rep['labels_printed']['LB']}")
    L.append(f"VERDICT: {rep['verdict_printed']}")
    for q in rep["qualifiers"]:
        L.append(f"  {q}")
    L.append("R731 question: " + "; ".join(f"{a} {v}" for a, v in rep["r731_question"].items()))
    L.append("Own-stream calls not among the fresh-stream calls (the fresh call is the registered one): " + (
        "; ".join(f"{state}: " + ", ".join(f"{d['test']} own {d['own']}, fresh {'/'.join(d['fresh'])}" for d in ds)
                  for state, ds in rep["own_stream_vs_fresh"].items()) or "none"))
    L.append("Own stream, stream-position effects (an arm's H2 or H4 values differ between the layers on equal pools): "
             + "; ".join(f"{arm} " + (v if isinstance(v, str) else json.dumps(v) if v else "none")
                         for arm, v in rep["own_stream_position_effects"].items()))
    a1 = rep["A1"]
    L.append(f"A1 (reported): {a1['lines flagged']} lines flagged; C22 {a1['status']}"
             + (f" by starvation (H4 n {a1['H4 tablets']} < 8)" if a1["holds_by_starvation"] else "")
             + f" (statuses {'/'.join(a1['statuses'])}); own stream {a1['own']['status']} "
             + json.dumps(a1["own"]["labels"]))
    render_fresh(L, a1["fresh"], a1["calls"], a1["branches"])
    for k, v in rep["A2"].items():
        L.append(f"A2 (reported), {k}: " + "; ".join(
            f"{t} {x['tablets']} tablets, full {'/'.join(x['full pool'])} ({x['full pool branch']}), "
            f"{x['removals with another decided label']} removals give another decided label, "
            f"{x['removals on the line (or the full call on the line)']} on the line"
            for t, x in v.items()))
    render_readings(L, rep)
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------------------------------- the run

# the own-stream runs that gates use (PC1's three, PC2's six, G6's two): the only ones a stopped or unfinished run
# writes
GATE_RUNS = tuple([f"pc1_baseline_{p}_results.txt" for p in PARSERS]
                  + [f"pc2_{m}_synthetic_{p}_results.txt" for m in ("L", "B") for p in PARSERS]
                  + [f"{r}_original_results.txt" for r in TARGETS])


def outputs(mode: str) -> dict:
    """Where the run writes: the registered outputs (only the registered run writes them), or (--synthetic) the run
    cache's synthetic_run folder, which is never reports/r733/ or the transcript's path (asserted)."""
    if mode == "registered":
        if not RUN["registered"]:
            raise SystemExit("refused: only the registered run writes the registered outputs")
        return {"report": OUT_JSON, "census": OUT_CENSUS, "runs": OUT_R525_RUNS, "transcript": OUT_RESULTS}
    d = cache_path(SYNTHETIC_RUN)
    out = {"report": d / "synthetic_notation_retest.json", "census": d / "synthetic_notation_census.json",
           "runs": d / "synthetic_r525_runs", "transcript": d / "synthetic_notation_retest_results.txt"}
    for p in out.values():
        q = p.resolve()
        assert q != OUT_RESULTS.resolve() and q != OUT_DIR.resolve() and OUT_DIR.resolve() not in q.parents, \
            "the --synthetic outputs never go to reports/r733/ or the transcript's path"
    return out


def keep_stopped_run() -> None:
    """A RUN_STOPPED run may be repeated once its cause is fixed, and the stopped run's results file is kept: before a
    repeat replaces them, the report and transcript of a stopped run (or of one that did not complete) are copied to
    the run cache (commit them first)."""
    if not OUT_JSON.exists():
        return
    old = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    v = old.get("verdict") or ""
    if old.get("aborted") or v.startswith("RUN_STOPPED") or v == "CONTROL_FAILS":
        d = cache_path("stopped_runs", hashlib.sha256(OUT_JSON.read_bytes()).hexdigest()[:12])
        d.mkdir(parents=True, exist_ok=True)
        for p in (OUT_JSON, OUT_RESULTS):
            if p.exists():
                (d / p.name).write_bytes(p.read_bytes())
        log(f"the earlier run's report and transcript ({v or DID_NOT_COMPLETE}) were copied to the run cache "
            f"(stopped_runs/{d.name})")


def write_outputs(rep: dict, census_text: str | None) -> str:
    """The report, the transcript (rendered from the report as written), the census and R525's results files of the
    own-stream runs, UTF-8 with LF line ends. A stopped or unfinished run writes only the gates' own-stream runs
    (GATE_RUNS): an arm's or A1's results file never reaches the outputs without a verdict. Results files of an earlier
    run that this run did not write are removed."""
    out = outputs(rep["mode"])
    if rep["mode"] == "registered":
        keep_stopped_run()
    if census_text is not None:
        write_lf(out["census"], census_text)
    complete = not rep.get("aborted") and not rep.get("first_failed_gate")
    runs = {name: text for name, text in OWN_OUTPUTS.items() if complete or name in GATE_RUNS}
    for name, text in sorted(runs.items()):
        write_lf(out["runs"] / name, text)
    if out["runs"].exists():
        for stale in out["runs"].glob("*_results.txt"):
            if stale.name not in runs:
                stale.unlink()
    write_json(out["report"], rep)
    text = render(json.loads(out["report"].read_text(encoding="utf-8")))
    write_lf(out["transcript"], text)
    return text


def open_log(mode: str) -> None:
    """The run's log in the run cache (logs/run_<mode>.log), appended: every progress line as it is printed, and the
    traceback of an error that ends the run."""
    path = cache_path("logs", f"run_{mode}.log")
    path.parent.mkdir(parents=True, exist_ok=True)
    _LOG["fh"] = open(path, "a", encoding="utf-8", newline="\n")      # noqa: SIM115 (closed by run())
    _LOG["fh"].write(f"=== R733 ({mode}) {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()}, script "
                     f"{SCRIPT_SHA256_LF}, jobs {RUN['jobs']} ===\n")


def close_log() -> None:
    with _LOG["lock"]:
        if _LOG["fh"] is not None:
            _LOG["fh"].close()
            _LOG["fh"] = None


def run(mode: str, nperm: dict) -> dict:
    """The run: the census, the controls and, when they pass, the target section; then the outputs. A gate failure is
    recorded (RUN_STOPPED (<gate>) or CONTROL_FAILS) with its mismatch, an error that is not a gate's as a run that did
    not complete (abort()), and either way the report and transcript are written. The log and the timings go to the run
    cache as the run goes, whatever ends it."""
    assert mode in ("registered", "synthetic")
    if mode == "registered" and not RUN["registered"]:
        raise SystemExit("refused: the registered mode runs only as the registered run (main() without --synthetic)")
    assert RUNS.resolve() != OUT_DIR.resolve() and OUT_DIR.resolve() not in RUNS.resolve().parents, \
        "the run cache is not in reports/r733/"
    RUN["mode"], RUN["phase"] = mode, None
    open_log(mode)
    t_start = time.time()
    rep = {"round": "R733", "mode": mode,
           "registration": {"path": DOC_PATH, "sha256_lf": sha_lf(DOC) if DOC.exists() else None},
           "script": {"path": SCRIPT_PATH, "sha256_lf": SCRIPT_SHA256_LF}, "python": platform.python_version(),
           "nperm": nperm, "own_stream": OWN}
    census_text = None
    try:
        try:
            set_phase(PHASES[0])
            layers = load_layers()
            c = census(layers)
            census_text = json_text(c)
            write_lf(cache_path("notation_census.txt"), render_census(c))
            rep["census"] = {"file": outputs(mode)["census"].name,
                             "sha256": hashlib.sha256(census_text.encode("utf-8")).hexdigest()}
            set_phase(PHASES[1])
            rep["controls"] = {}
            controls(rep["controls"], layers)
            gate = rep["controls"]["first_failed_gate"]
            if gate is not None:
                stop(rep, gate, controls_detail(rep["controls"], gate))
            else:
                if mode == "synthetic":
                    syn = synthetic_layers(layers)
                    stand_ins = {"r731": syn["L"], "r732": syn["B"]}
                else:
                    stand_ins = {r: {"name": r, "data": layers[r], "path": layer_file(r),
                                     "sha256": LAYERS[r]["sha256"], "corpus_line": corpus_line(r)} for r in TARGETS}
                target_section(layers, stand_ins, nperm, synthetic_mode=(mode == "synthetic"), rep=rep)
        except GateFailure as e:
            stop(rep, e.gate, e.detail)
        except Exception as e:      # an error that is not a gate's: the run did not complete, and that is recorded
            log(f"the run did not complete ({RUN['phase']}):\n{traceback.format_exc().rstrip()}")
            abort(rep, e)
        set_phase(PHASES[7])
        text = write_outputs(rep, census_text)
        if sha_lf(Path(__file__)) != SCRIPT_SHA256_LF:
            log(f"WARNING: the script file changed during the run (it now hashes to {sha_lf(Path(__file__))[:12]}). "
                f"Every child interpreter checked that it ran {SCRIPT_SHA256_LF[:12]}, the code the report names; "
                f"commit that version, or list the change as post-registration.")
        log(f"VERDICT: {rep['verdict_printed']} ({round(time.time() - t_start)} s; timings in the run cache)")
        for q in rep.get("qualifiers", []):
            log(f"  {q}")
        log(f"outputs: {', '.join(str(p) for p in outputs(mode).values())} ({len(text.splitlines())} transcript "
            f"lines)")
    except BaseException:           # the outputs could not be written, or the run was interrupted: logged, re-raised
        log(f"the run ended in '{RUN['phase']}' without its outputs:\n{traceback.format_exc().rstrip()}")
        raise
    finally:
        TIMINGS["run (s)"] = round(time.time() - t_start, 1)
        try:
            write_json(cache_path(f"timings_{mode}.json"), {"jobs": RUN["jobs"], "nperm": nperm,
                                                            "phase reached": RUN["phase"], "seconds": TIMINGS})
        except OSError as e:
            log(f"the timings were not written ({type(e).__name__})")
        close_log()
    return rep


def parse_nperm(spec: str) -> dict:
    out = {k: int(v) for k, v in (x.split("=") for x in spec.split(","))}
    if set(out) != {"fresh", "r732", "fragility"} or min(out.values()) < 1:
        raise SystemExit("--nperm takes fresh=N,r732=N,fragility=N")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="R733: R525's entry-ordering tests with a notation-aware parser "
                                             "(registered; docs/R733_R525_NOTATION_REGISTRATION.md governs)")
    ap.add_argument("command", nargs="?", default="run", choices=("run", "own-run", "fresh-task"),
                    help="run (the default); own-run and fresh-task are the child interpreters the run starts")
    ap.add_argument("--synthetic", action="store_true",
                    help="S_L and S_B stand in for R731's and R732's layers (every gate but G6 and G7; G9 reported "
                         "without stopping); outputs to the run cache's synthetic_run folder")
    ap.add_argument("--nperm", help="--synthetic only: reduced shuffle counts, fresh=N,r732=N,fragility=N")
    ap.add_argument("--jobs", type=int, default=1, help="child interpreters at a time (default 1: in this process)")
    ap.add_argument("--registered", action="store_true", help=argparse.SUPPRESS)
    for k in ("layer", "parser", "tag", "data", "data-sha", "out", "extra", "spec", "script-sha"):
        ap.add_argument(f"--{k}", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if a.command == "own-run":
        own_run_child(a)
        return 0
    if a.command == "fresh-task":
        fresh_task_child(a)
        return 0
    if a.registered or a.script_sha or a.data_sha:
        ap.error("--registered, --script-sha and --data-sha are set by the run on its child interpreters only")
    if a.nperm and not a.synthetic:
        ap.error("--nperm needs --synthetic: the registered run uses the registered shuffle counts")
    if a.jobs < 1:
        ap.error("--jobs takes a positive number")
    RUN["jobs"] = a.jobs
    RUN["registered"] = not a.synthetic
    nperm = (parse_nperm(a.nperm) if a.nperm else
             {"fresh": FRESH["nperm"], "r732": R732_FRESH["nperm"], "fragility": FRAGILITY["nperm"]})
    rep = run("synthetic" if a.synthetic else "registered", nperm)
    if rep.get("aborted"):
        return EXIT["did not complete"]
    return EXIT["stopped"] if rep.get("first_failed_gate") else EXIT["verdict"]


if __name__ == "__main__":
    raise SystemExit(main())
