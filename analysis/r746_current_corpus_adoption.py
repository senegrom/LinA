"""
R746 -- STEP G13 AND R746'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES, BY KIND OF CHANGE
=========================================================================================================

Why. analysis/r746_dates_sites_phaistos_errata.py records as step G13 (after G12 and before H) the layer round that
was decided on the user's side on 2026-12-20, on the lead's recommendations, after the user's own words 'Lina: you
decide.', with the lead's own decisions inside it (the module's DECISIONS): the field context of the records to which
R744's dating table gives a period that the module's rule lets it write (its RULES and CONTEXT_HELD say which rows
are held back), the field site of the records named ARKH and of ARG Zg 1, and the text of a few records of Phaistos,
with their open variants, notes, replaced flags and new flags. R710's build gains step G13 and R746's annotation pass
behind build(with_r746), and the current corpus is regenerated. The baseline stays frozen. This script shows what the
new layer moves in everything that reads the current corpus, and attributes every moved value that it follows to the
KIND of change at which it moves.

The kinds and the path of test layers (post hoc). The kinds are defined from the module's rows by record and field
(kinds(), never by hand): the contexts (every row of the field context), the sites (every row of the field site), and
the text kinds that the module's own table TEXT_KINDS names for the records whose text the step edits, in the order
of their first appearance there. A record that has a context row and text edits gives its field context to the
contexts and its five text fields to its text kind. A row of another field and a text record that TEXT_KINDS does
not name stop the script. PATH is R743's layer, then one test layer for each kind that carries, cumulatively, the
fields of the kinds so far as the new layer has them (a text kind carries the record's five text fields, with step
H's marks as the new layer has them; annotations as R743's), then the new layer: the step from the last test layer
to the new layer is 'the rest', R746's annotations (corrections, the variants, the notes, the flags). No script run
on the layer names them (annotation_readers(), by the scripts' own text); one counts them without a name: R555
prints a census of the keys of the records, and the count for the key 'r710' is the number of records that carry
an annotation. A value that the script follows and that moves at 'the rest' stops the run. So does a line that a
result holds otherwise on the new layer than on the last test layer and that the table REST_LINES does not name:
lines_at_the_rest() compares R711's rounds under seed 0, R712's sources, R713's two and the KU-RO rounds as wholes
on those two layers, numbers and all, the hashes of inputs masked (this round's run met one such line, R555's
census; R711's rounds under their other seeds, R727 and the sign reader's rescoring are held at 'the rest' by their
followed values alone). Everything that R743's adoption runs on its last path layer runs here on the last path
layer (every record as G13 has it), and with it, under seed 0, the rounds of R711 that do not move; on the layers
before it run only the rounds, sources and probes whose followed values differ between R743's layer and the new
one. For every moved value the report records the values along PATH and the kinds at which it moves ('moves back'
where it returns to an earlier value).

What is followed (each, the function that does it; R741's, R742's and R743's runners are imported):
- R711's seed-0 lists, labels and post-hoc R703 diagnostic; R712's claims, statuses and diagnostics D1, D2 and D5 to
  D8 (the snapshot of 90fa2d2 holds all of them); R713's X values; R714's column, mark and counts (its code does not
  change in this round: the column's moves are R741's two classes, by the marks alone or with the values);
- that R711's, R712's and R713's reports do not say 'carried forward' of rows that the commit at HEAD does not hold
  (R742's guard, unchanged: the commit is looked at, and named, only where one of the three says the sentence);
- the KU-RO rounds; R525's inputs under R733's parsers, and along the path where they move; R699; R727 and its
  pairs; the sign reader's gold;
- the readers of annotations and of glosses, the word census, R717's check, the invariants;
- changed words: the lines of the results of R711's rounds, of R712's sources and of R713's two that differ on R743's
  layer and on the new one once every number and every hash of an input is masked. A result that neither layer has
  is not compared and is named with its reason (NOT_COMPARED; the report's key not_compared); one that a single
  layer lacks stops the run. That table counts lines and does not see their order: R743's lines_in_another_order()
  lists the lines that the two texts hold the same number of times at another place;
- p-values across a line (0.05 or 0.01) in the same files, in lines whose words are the same, AS PRINTED (a value
  printed on a line counts as not below it); a source of R712 that has one runs along the path. The values printed
  on a line are listed apart (R743's p_on_a_line()), and for a source whose p stands on a known grid (P_GRIDS: R528's
  is (1 + k) / 2001, tested with '<') the sides are decided by the exact fractions (R743's p_across_exact()). What
  the pattern reads as a p is a number under a name with p, q or P: a few are no p-values (a base rate named 'P');
- the numbers from 0 to 1 that the pattern does not read and that stand on opposite sides of a line in the same
  lines, as printed, and those that are printed on a line, across it or not (R743's numbers_unread_across() and
  numbers_unread_on_a_line()). Neither is taken on trust: a number under another name must be in NAMED_NUMBERS, one
  with no name in UNNAMED_NUMBERS, each of which says what the number is and, for a p, the grid of its source, by
  which its sides are then decided, or the run stops and says which table lacks the number; such a p of a source of
  R712 runs along the path. Both tables are this round's own and hold the numbers that its run on the new layer
  met, and no other: one that R743's run met too (R559's) and one that is new (R538's). Not seen: what R743's
  docstring lists (a number printed without a decimal point or an exponent; one with a minus sign directly before
  it; a line that the two texts hold a different number of times; a number that is from 0 to 1 on one layer alone;
  any line but 0.05 and 0.01; two lines with the same words that changed places);
- what moves, said by kind of selection: carriers(). A text kind can move whatever reads the tokens, which every
  script run on the layer does; the contexts can move a reader of the field context and the sites a reader of the
  field site (R742's tables CONTEXT_READERS and SITE_READERS, by the script's own text); 'not established' where the
  script's own text shows no such code, with the local modules that it names and that read the field.
  field_readers() recounts both tables from the code of the scripts that are run on the layer (the site's by R742's
  own recount, the context's by a search of this round), and the run stops where a table is not the recount;
- R744's commodity mix by date, RECOUNTED (post hoc; no weight; reported beside the registered result, which
  stands): r744_recount(). R744's registered script and its dating table are pinned, and the script stops on any
  layer but R743's. Here its own functions (documents(), margins(), the registered statistic and bins) and the exact
  count of analysis/r744_after_the_run.py (exact_test(): every arrangement of the early label within the registered
  bins) are called on layers held in memory; neither script's main() nor load_inputs() is run. The periods, the
  sites and the find spots are the pinned table's; a layer gives the tokens alone. The control is R743's layer: it
  must give the margins, the early documents, the mixes, the statistic and the exact p of the whole stratum and of
  each registered leave-out as R744's two committed reports have them, number for number, or the script stops. Then
  every layer of PATH (the tests are counted again where a document's commodity tokens are not those of the layer
  before), and one made-up reading on the new layer: GORILA I's tabular copy of the one record whose old token
  joined two commodity signs in one sign group (gorila_reading(): the last of them a logogram of its own, the first
  inside a group whose head R458's reader does not name). For each: the margins, the documents with a token by
  site, the mixes, the statistic with its exact p for the whole stratum and for every leave-out that the registered
  rule makes ON THAT LAYER (each early document with a token; each early find spot of more than one), the weakest
  leave-out, and the call at 0.05 by the exact p. Where a layer's leave-outs are not the registered run's, the
  report says so. Three margins of the registered script do not read what their names say on a layer other than
  R743's; the report counts and says each and mends none (r744_beside_the_margins(), the report's notes): the
  commodity tokens 'written with a lost element' are those with a '[' in their label, which the site's names of
  some signs hold ('+[?]'); the sites are the pinned table's column, which keeps R743's value where step G13
  changes a site; and 'by the layer's field alone' is taken by the table's column of R743's field. No verdict is
  re-issued: the checks of the instrument and the positive control are not run again; the registered run estimated
  each p from 1,000,000 permutations, and these are exact counts;
- R745's second reading of C13, RECOUNTED (post hoc; no weight; reported beside the registered result, which
  stands): r745_residue_recount(), added by the lead after the adoption had first run to its end. The
  open-and-opaque residue with the core's words with a lost sign written '[?]' set aside from the residue and from
  everything written is the reading that the user decided for on 2026-12-19; R745's registered script pins R743's
  layer and stops on any other, so that it does not say what the reading is on a later layer. Here its own function
  notation_side() is called on the file of every layer of PATH; it reads R742's capture of R572's run on that
  file, which R742's script makes in a run of its own, and which is used only if that run ended without an error
  and outside the repository (r745_sides(): the stops of R745's post hoc script). Neither script's main() is run.
  The control is R743's layer: it must give C13's notation side of R745's committed report, number for number, or
  the script stops, and the legacy reader's count by the capture must be R712's D6 on R743's layer and on the new
  one. For each layer: the words set aside, the residue and everything written without them, the legacy reader's
  residue; from layer to layer the slots that leave the core, enter it or stay in it with another token (compared
  by record and position: the function's docstring says what that cannot tell, and where it stops). The words set
  aside are listed as slots of the core, so that they can be held against the layers: what holds the count on a
  layer other than R743's is that list, the legacy reader's count (R712's D6 on the new layer) and the difference
  of the two. No status is re-issued.
Library. The runners, parsers and comparisons that R741's, R742's and R743's adoptions wrote are imported from
analysis/r743_current_corpus_adoption.py (which imports R742's, which imports R741's), with their run cache and
test-layer folder pointed at this round's, and R743's two tables of numbers pointed at this round's; no main() of
theirs is called (each stops with a message since the layer moved on).

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The changes were decided on the user's
side on 2026-12-20, on the lead's recommendations, and by the lead within the round (the errata module's DECISIONS).
No reading, value, name or affiliation, and no date is established. Post hoc.
Usage: r746_current_corpus_adoption.py [--snapshot-before REV]. Run caches under LINA_R746_RUNS (default
data/intake/local/r746_runs, gitignored; this script's own runs in its folder 'adoption'), R712's own runs under
LINA_R712_RUNS; both must lie outside the repository where R712's sandbox is to take a source's writes. R742's
captures for the recount of the residue are kept under LINA_R742_RUNS. R727 needs
LINA_DAVIS_TABLES and LINA_LINEARB_JS, the rescoring LINA_SIGNREADER_WORK (and LINA_SIGNREADER_DEFAULT). Where a
local input of one of the two is missing, the values of this script's own report as found on disk are kept, if that
report was made on the same layer (R742's kept_from_disk()); the transcript says for each what is kept, or why
nothing is, and the report's key kept_from_the_report_on_disk names them.
Run every job at the lowest CPU priority.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r746"
BEFORE = OUT_DIR / "before_r746.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r746_current_corpus_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R743_R727 = ROOT / "reports" / "r743" / "r727_on_corrected_layer.json"
R714_CLASSIFICATION = "reports/r714/cited_rounds_classification.tsv"
RUNS_ROOT = Path(os.environ.get("LINA_R746_RUNS", ROOT / "data" / "intake" / "local" / "r746_runs"))
RUNS = RUNS_ROOT / "adoption"
TEST_LAYERS = ROOT / "data" / "intake" / "local" / "r746_layers"       # inside the repository: R741's write_layer()
PRE_R746_SHA = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"      # R743's layer (a268e57)
PRE_R746_LOG_SHA = "3bb7e176f113028cc72f43adcb7aba86976ed8433e06d5da455ae1e7d2e729b2"  # its changelog
SNAPSHOT_REV = "90fa2d2686bf54133c9135c778703af38b966698"       # 90fa2d2: the layer and R711-R714 as R743 left them
LA_PIN = "data/corpus_current/linear_a_current.json"
R711 = "analysis/r711_current_corpus_reruns.py"
R712 = "analysis/r712_synopsis_recheck.py"
R714 = "analysis/r714_round_inventory.py"
R746_MODULE = "analysis/r746_dates_sites_phaistos_errata.py"
R744_AFTER = "analysis/r744_after_the_run.py"
R744_REPORT = ROOT / "reports" / "r744" / "commodity_mix_by_date.json"
R744_AFTER_REPORT = ROOT / "reports" / "r744" / "after_the_run.json"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_B = _load("r743_adoption_for_r746", "analysis/r743_current_corpus_adoption.py")   # R743's functions, as a library
_C = _B._B                                                                         # ... R742's, the same instance
_A = _B._A                                                                         # ... and R741's
_A.RUNS, _A.TEST_LAYERS = RUNS, TEST_LAYERS
_A.R525_LAYERS = ("pre_r746", "current")
_C.RUNS = RUNS
SCRIPTS, R713_CURRENT = _A.SCRIPTS, _A.R713_CURRENT
R525_PARSERS, R525_TESTS, R525_COUNTS = _A.R525_PARSERS, _A.R525_TESTS, _A.R525_COUNTS
D_SOURCES, P_LINES, P_RX = _C.D_SOURCES, _C.P_LINES, _C.P_RX
_R710 = _load("r710_for_r746_adoption", "analysis/r710_current_corpus.py")         # the generator, with R746's module

sha, text_sha, layer_text, log_text, content = _A.sha, _A.text_sha, _A.layer_text, _A.log_text, _A.content

# ---------------------------------------------------------------------------- the kinds and the path
# the two kinds of a field outside the text: (tag, the step's name, the field); the text kinds come from the module's
# own table TEXT_KINDS (kinds()), and no record of a kind is named in this script
FIELD_KINDS = (("contexts", "the contexts", "context"), ("sites", "the sites", "site"))
TEXT_OF = "the text"
REST = "the rest"


def tag_of(step: str) -> str:
    """The tag of a text kind's path layer, from the step's name as the module has it: "PH 12 a's text" gives
    'ph_12_a_text'."""
    return re.sub(r"[^a-z0-9]+", "_", step.replace("'s ", " ").lower()).strip("_")


def kinds(r746) -> dict:
    """Step G13's rows by kind, from the module's tables: {kind: [(record, field)]}, in the path's order. Every row
    of the field context is of the kind 'contexts' and every row of the field site of the kind 'sites' (a field kind
    without a row is no kind of the path). A record whose text the step edits gives its five text fields to the text
    kind that the module's TEXT_KINDS names for it; the text kinds follow the field kinds in the order of their first
    appearance in TEXT_KINDS. Every row is of exactly one kind. A row of another field, a text record that
    TEXT_KINDS does not name, a record that TEXT_KINDS names and whose text the step does not edit, and a text kind
    whose tag is another kind's raise."""
    field_tag = {field: tag for tag, _, field in FIELD_KINDS}
    out = {tag: [] for tag, _, _ in FIELD_KINDS}
    text_tag, step_of = {}, {tag: step for tag, step, _ in FIELD_KINDS}
    for rid, step in r746.TEXT_KINDS.items():
        tag = tag_of(step)
        if not tag or step_of.setdefault(tag, step) != step:
            raise AssertionError(f"{rid}: the text kind {step!r} has no tag of its own ({tag!r})")
        text_tag[rid] = tag
        out.setdefault(tag, [])
    edited = sorted(rid for rid, spec in r746.TEXT.items() if spec.get("edits"))
    if sorted(text_tag) != edited:
        raise AssertionError(f"TEXT_KINDS names {sorted(text_tag)}; the records whose text step G13 edits are "
                             f"{edited}: a text record of no kind, or a kind of a record that is not edited")
    for rid, spec in sorted(r746.TEXT.items()):
        if spec.get("edits"):
            out[text_tag[rid]] += [(rid, f) for f in r746.TEXT_FIELDS]
        for m in spec.get("metadata", []):
            if m[1] not in field_tag:
                raise AssertionError(f"{rid}: a row of no kind ({m[1]})")
            out[field_tag[m[1]]].append((rid, m[1]))
    return {tag: rows for tag, rows in out.items() if rows}


def kind_order(r746) -> tuple:
    """((tag, the step's name, the kind's records), ...) in the path's order, from kinds(). No step's name may stand
    inside another's (carriers() looks for a step's name in the steps of a move)."""
    names = {tag: step for tag, step, _ in FIELD_KINDS}
    names.update({tag_of(step): step for step in r746.TEXT_KINDS.values()})
    order = tuple((tag, names[tag], tuple(sorted({r for r, _ in rows}))) for tag, rows in kinds(r746).items())
    steps = [s for _, s, _ in order] + [REST]
    if any(a != b and a in b for a in steps for b in steps):
        raise AssertionError(f"a step's name stands inside another's: {steps}")
    return order


KIND_ORDER = kind_order(_R710.r746)
PATH = ("pre_r746",) + tuple(k for k, _, _ in KIND_ORDER) + ("current",)
STEPS = tuple(s for _, s, _ in KIND_ORDER) + (REST,)
LAST = KIND_ORDER[-1][0]                     # the last path layer before 'the rest': every record as G13 has it
FIELD_OF = {step: field for _, step, field in FIELD_KINDS}
# which kinds of selection a kind of change can move (carriers()): a text kind is read by whatever reads the tokens;
# the contexts by a reader of the field context; the sites by a reader of the field site
KIND_SELECTIONS = {step: ((FIELD_OF[step],) if step in FIELD_OF else (TEXT_OF,)) for _, step, _ in KIND_ORDER}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def path_layers(before: dict, after: dict, r746) -> dict:
    """The path's test layers' texts: R743's layer with, cumulatively, the fields of the kinds so far as the new layer
    has them; every record keeps R743's annotations and its key order."""
    k, lay, out = kinds(r746), dict(before), {}
    for tag, rows in k.items():
        for rid, field in rows:
            lay[rid] = {key: (after[rid][field] if key == field else v) for key, v in lay[rid].items()}
        out[tag] = layer_text(lay)
    last = json.loads(out[list(k)[-1]])
    if any(content(last[r]) != content(after[r]) for r in after):
        raise AssertionError("the last path layer does not carry every field of step G13")
    return out


def steps_of_move(*values) -> str:
    """The steps along PATH at which a value moves, joined with ' + ' ('unchanged' where it moves at none), and
    ' (moves back)' where it returns to a value it had before."""
    moved = [s for s, a, b in zip(STEPS, values, values[1:]) if a != b]
    if not moved:
        return "unchanged"
    runs = [v for i, v in enumerate(values) if i == 0 or v != values[i - 1]]
    back = any(runs[j] == runs[i] for i in range(len(runs)) for j in range(i + 2, len(runs)))
    return " + ".join(moved) + (" (moves back)" if back else "")


def follow(values: list) -> dict:
    return {"values": values, "steps": steps_of_move(*values)}


def carriers(rel: str, steps: str, r742) -> dict:
    """For a moved value of `rel` and the kinds at which it moves: the selections of the script's code that the kind
    can move ({step: [selections]}). A text kind's carrier is the text itself (every script run on the layer reads
    its tokens); for the contexts and the sites, R742's tables of the scripts whose own text reads the field
    (selections_of()), or 'not established' where the script's own text shows none, followed by the local modules
    that the script names and that are in the table (R741's _local_modules(), over-inclusive on purpose: a name in a
    docstring counts)."""
    sels = dict(_C.selections_of(rel, r742))
    sels[TEXT_OF] = "the tokens and glyph strings"
    tables = {"context": r742.CONTEXT_READERS, "site": r742.SITE_READERS}
    out = {}
    for step in STEPS[:-1]:
        if step in steps:
            got = [s for s in KIND_SELECTIONS[step] if s in sels]
            if not got and step in FIELD_OF:
                seen: set = set()
                _A._local_modules(rel, seen)
                named = sorted(m for m in seen if m != rel and m in tables[FIELD_OF[step]])
                out[step] = "not established" + (
                    f"; the script names a reader of the field {FIELD_OF[step]}: {', '.join(named)}" if named else "")
            else:
                out[step] = got or "not established"
    return out


# the scripts of the chain that read the field context, by their own text: a search of this round, of the form of
# R742's key for the field site (SITE_KEY)
CONTEXT_KEY = re.compile(r"""\[\s*["']context["']\s*\]|\.get\(\s*["']context["']""")


def field_readers(r742, r709=None) -> dict:
    """The scripts run on the layer (R741's translated_words_readers(): R711's rounds, R712's sources, R713's two,
    the KU-RO rounds and the other readers) that read the field context or the field site, recounted from their own
    text and held against R742's two tables. For site, R742's own recount (site_readers(): the key 'site', each
    fragment in its script). For context, this round's search by the same form of key (CONTEXT_KEY), each fragment
    of CONTEXT_READERS in its script and, with the lines around it, reading the field (R742's TABLE_TESTS). Beside
    them, the scripts that are no reader by their own text and name a local module that is one (by_a_named_module).
    'holds' where both tables are exactly the recounts."""
    scripts = _A.translated_words_readers(r709)["scripts"]
    text = {s: (ROOT / s).read_text(encoding="utf-8", errors="replace") for s in scripts if (ROOT / s).exists()}
    own, around = r742.TABLE_TESTS["CONTEXT_READERS"]
    found = sorted(s for s, x in text.items() if CONTEXT_KEY.search(x))
    bad = sorted(rel for rel, (frag, _) in r742.CONTEXT_READERS.items()
                 if rel not in text or frag not in text[rel] or not re.search(own, frag)
                 or not re.search(around, r742.fragment_window(rel, frag) or ""))
    site = r742.site_readers(scripts)
    out = {"chain_scripts": len(scripts),
           "context": {"readers": found, "table": sorted(r742.CONTEXT_READERS), "fragments_failing": bad,
                       "holds": not bad and found == sorted(r742.CONTEXT_READERS)},
           "site": {"readers": site["readers"], "table": sorted(r742.SITE_READERS),
                    "fragments_failing": site["fragments_failing"], "holds": site["holds"]}}
    for field in ("context", "site"):
        named = {}
        for s in scripts:
            if s not in out[field]["readers"]:
                seen: set = set()
                _A._local_modules(s, seen)
                hit = sorted(m for m in seen if m != s and m in out[field]["readers"])
                if hit:
                    named[s] = hit
        out[field]["by_a_named_module"] = named
    out["holds"] = out["context"]["holds"] and out["site"]["holds"]
    return out


def readers_line(fr: dict) -> str:
    """The results text's line for field_readers()."""
    ctx, site = fr["context"], fr["site"]
    return (f"READERS  of the {fr['chain_scripts']} scripts run on the layer, by their own text: the field context "
            f"{len(ctx['readers'])} ({', '.join(Path(s).stem.split('_')[0].upper() for s in ctx['readers'])}), the "
            f"field site {len(site['readers'])}; R742's two tables are these recounts: {fr['holds']}; no reader by "
            f"their own text, and naming a local module that is one: context {len(ctx['by_a_named_module'])}, site "
            f"{len(site['by_a_named_module'])}")


def snapshot_before(rev: str) -> dict:
    """R711-R714's values and the layer's manifest as committed at `rev` (R741's recipe, as R743's adoption took it),
    and R714's classification file as committed there."""
    snap = _B.snapshot_before(rev)
    snap["source"] = snap["source"].replace("before R743", "before R746")
    return snap


# ---------------------------------------------------------------------------- the sign reader's rescoring

def rescore_all(corpora: dict, r746) -> dict | None:
    """tools/signreader/rescore.py's scoring of the stored held-out readings against each corpus of `corpora` (the
    baseline and every layer of PATH), the held-out documents whose gold moves with R746, and the gold of step G13's
    records along PATH; None when the readings are not on this machine."""
    sys.path.insert(0, str(ROOT / "tools" / "signreader"))
    rs = _load("rescore_for_r746", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in _A.TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    default = os.environ.get("LINA_SIGNREADER_DEFAULT")
    path = Path(default) / "results" / f"reader_eval_{_A.DEFAULT_TAG}.json" if default else None
    if path is not None and path.exists():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["default_reader"] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r746", "current")] for d in sorted(docs)}
    out["gold_changed"] = {d: g for d, g in gold.items() if g[0] != g[1]}
    out["g13_gold"] = {d: {"moves": rs.sc.gold_tokens(d, data["pre_r746"]) != rs.sc.gold_tokens(d, data["current"]),
                           "held_out": d in docs} for d in sorted(r746.TEXT)}
    scores = {tag: [out["readers"][tag][c] for c in PATH] for tag in _A.TAGS}
    out["steps"] = {tag: steps_of_move(*v) for tag, v in scores.items()}
    if "default_reader" in out:
        out["steps"]["default"] = steps_of_move(*(out["default_reader"][c] for c in PATH))
    return json.loads(json.dumps(out, ensure_ascii=False))


# ---------------------------------------------------------------------------- consumers

_PINNED_STOP = "pins the layer as R743 left it by its sha256 and stops on any other"
CONSUMERS = dict(_B.CONSUMERS)
CONSUMERS.update({
    "analysis/r710_current_corpus.py": "the generator (step G13 and R746's annotation pass added behind "
                                       "build(with_r746))",
    "analysis/r743_petras_first_edition_errata.py": "step G12's data and R743's annotation pass; its census describes "
                                                    "R743's layer, which its tests rebuild with "
                                                    "build(with_r746=False); its main() reads build(), so it is not "
                                                    "re-run after R746",
    "analysis/r743_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r746=False); R746's adoption imports its functions",
    "analysis/r744_dating_table.py": "registered round R744's dating table: its main() reads the current corpus, "
                                     + _PINNED_STOP + " (and stops before that where Younger's pages are not at "
                                     "hand); not re-run: the committed table, which R744's registered script pins "
                                     "by its text, is the source of step G13's contexts",
    "analysis/r744_commodity_mix_by_date.py": "registered round R744: its registered run and its margins read the "
                                              "current corpus, and the script " + _PINNED_STOP + " (its self-test "
                                              "reads no corpus); not re-run, and its verdict stands on that layer; "
                                              "its functions are called here on layers held in memory, post hoc "
                                              "(the recount)",
    "analysis/r745_synopsis_on_computed_quantities.py": "registered round R745: its registered run reads the current "
                                                        "corpus through R712's path, and the script " + _PINNED_STOP
                                                        + "; every mode of it stops too once R712's report, which "
                                                        "it pins by its text, is regenerated on a later layer; not "
                                                        "re-run, and its verdict stands on that layer; its function "
                                                        "notation_side() is called here on the files of the path's "
                                                        "layers, post hoc (the recount of the residue)",
    "analysis/r742_claims_examined.py": "not re-run: it stops with a message; the examination describes R742's layer; "
                                        "its capture of R572's run is made here on the files of the path's layers, "
                                        "through R745's function (the recount of the residue)",
    R746_MODULE: "this round's data; its censuses read the regenerated layer",
    "analysis/r746_current_corpus_adoption.py": "this round",
})


def consumers() -> dict:
    """Tracked scripts in analysis/ and tools/ that name the current corpus, against CONSUMERS (R741's recipe)."""
    try:
        files = set(subprocess.run(["git", "-C", str(ROOT), "ls-files", "analysis", "tools"], capture_output=True,
                                   text=True, check=True).stdout.split())
    except (OSError, subprocess.CalledProcessError):
        files = {p.relative_to(ROOT).as_posix() for d in ("analysis", "tools") for p in (ROOT / d).rglob("*.py")}
    files |= {n for n in CONSUMERS if (ROOT / n).exists()}
    hits = sorted(f for f in files if f.endswith(".py") and (ROOT / f).exists() and re.search(
        r"corpus_current|linear_a_current|r712\.CURRENT", (ROOT / f).read_text(encoding="utf-8", errors="replace")))
    return {"found": hits, "unclassified": [f for f in hits if f not in CONSUMERS],
            "classified_not_found": sorted(n for n in CONSUMERS if n not in hits)}


# ---------------------------------------------------------------------------- invariants

def invariants(before: dict, after: dict, log_before, log_after, r746, edge_ref: str, r735) -> dict:
    """What moves between R743's layer and the new one: outside 'r710' exactly the records of step G13's table, each
    field as its rows give it (the module's g13_edit(), step H's marks set aside); the change log by G13's rows and
    by the rows of step H that the module names, with the withheld marks that it names (step_h(): they move in this
    round); the annotations in exactly the records that R746's tables name, each as its table says
    (annotation_moves()); no record loses its 'r710' key."""
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    edit = r746.g13_edit(before, after, r735.h_undo(log_before.rows), r735.h_undo(log_after.rows))
    hr = r746.step_h(log_before.rows, log_after.rows, log_before.held, log_after.held, edge_ref)
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    moves = r746.annotation_moves(before, after)
    dropped = sorted(r for r in after if "r710" in before[r] and "r710" not in after[r])
    return {"changed_records": changed, "fields_move_as_declared": edit["holds"] and changed == sorted(r746.TEXT),
            "other_fields": edit["other_fields"], "records_whose_text_moves": edit["records_whose_text_moves"],
            "annotated_records": sorted(moves["records"]), "annotations_move_as_named": moves["holds"],
            "step_h": {k: hr[k] for k in ("r743_rows", "r746_rows", "gone", "added", "changed", "as_recorded",
                                         "withheld", "withheld_gone", "withheld_added", "withheld_as_recorded")},
            "changelog": {"gained": len(gained), "lost": len(lost),
                          "gained_by_class": dict(sorted(collections.Counter(r[1] for r in gained).items())),
                          "lost_by_class": dict(sorted(collections.Counter(r[1] for r in lost).items())),
                          "holds": (hr["as_recorded"] and hr["withheld_as_recorded"]
                                    and all(r[1] in ("G13", "H") for r in gained)
                                    and all(r[1] == "H" for r in lost)
                                    and sum(1 for r in gained if r[1] == "G13")
                                    == sum(1 for r in log_after.rows if r[1] == "G13")
                                    and sum(1 for r in gained if r[1] == "H") == len(hr["added"]) + len(hr["changed"])
                                    and len(lost) == len(hr["gone"]) + len(hr["changed"]))},
            "r710_key_dropped": dropped}


# ---------------------------------------------------------------------------- what only a run on the new layer fills
# The four tables are this round's own (the run stops on a number or a result that they do not know, and says which
# table lacks it). The table of results and the table of grids are R743's, which the new layer leaves as they were:
# a result that neither layer has, with the reason; one that a single layer lacks stops the run
NOT_COMPARED = dict(_B.NOT_COMPARED)
# a source whose printed p is a whole number of parts of a known grid (R528's is (1 + k) / 2001, tested with '<')
P_GRIDS = dict(_B.P_GRIDS)
# The two tables of numbers hold what the chain's run on the new layer met, and no other (filled by the lead after
# the chain's first run, which stopped on R538's number). The numbers under another name than a p's, by file and
# name: this layer has none. The numbers without a name, by file, masked line, occurrence and index: what each is
# (R743's docstring of the two tables). R743's classify_unread() reads both here. Of R743's own entries the new
# layer meets one, R559's; the others are not carried (two z-scores of R528 and R704's rate and power, under names;
# R528's row of Phaistos and the standard error of R489's gap, without one).
_R559_ADMIN = ("r712 r559_formulaicity_index", "ADMIN #% | # +- # # # | # +- # # #", 0, 8)
NAMED_NUMBERS: dict = {}
UNNAMED_NUMBERS = {
    _R559_ADMIN: dict(_B.UNNAMED_NUMBERS[_R559_ADMIN]),         # the number that R743's run met too, in R743's words
    ("r712 r538_orthographic_standardization", "P(X>=# | Bin(# #)) = #", 1, 2): {
        "p": False,
        "what": "the chance of the binomial in R538's search for doublets of a base sign and its subscript variant, "
                "for the swap of PA for PA3 (the second such line of its results text): its control, the expected "
                "doublets under a random neighbour sign divided by the slots of the sign PA; R538's own p stands "
                "after the '=' and is 1.0000 on both layers, with no doublet"},
}


def not_compared_of(lacking: dict) -> dict:
    """{result: the layers that lack it} -> {result: the reason}, for the results that neither layer has and that
    NOT_COMPARED names. A result that one layer has and the other lacks, or one that the table does not name, raises
    (R743's rule: so a round fell out of R742's two tables without a word)."""
    out = {}
    for name, layers in sorted(lacking.items()):
        if sorted(layers) != ["current", "pre_r746"]:
            raise RuntimeError(f"{name} has a result on one layer and none on {layers}: not compared, and not said")
        if name not in NOT_COMPARED:
            raise RuntimeError(f"{name} has no result on either layer and NOT_COMPARED does not say why: add the "
                               "result with its reason to NOT_COMPARED of this script")
        out[name] = NOT_COMPARED[name]
    return out


# The lines that a result may hold otherwise on the new layer than on the last path layer, which differs from it in
# R746's annotations alone: this round's own table, of what its run met and no more. {(result, the line's first
# words): what the line is, and the pattern of the one number in it that may differ}; the number must be the count of
# the records that carry the key 'r710', which lines_at_the_rest() is given for both layers
REST_LINES = {
    ("r712 r555_khania_tablet_archive", "record fields (census):"): {
        "what": "R555's census of the keys of the records, which names none of them: the count for the key 'r710' is "
                "the number of records that carry an annotation",
        "number": r"\br710:(\d+)"},
}


def lines_at_the_rest(texts: dict, annotated: list, not_compared: dict) -> dict:
    """What moves at 'the rest' in a result as a whole, numbers and all. {result: (its text on the last path layer,
    on the new layer)} -> the results compared, those that are equal line by line, and for each of the others the
    lines that one text holds more often than the other. A line is taken without the blanks at its ends and with
    every string of 32 or more hexadecimal digits masked (the hash of an input). A result that differs must be one
    that REST_LINES names: each of its entries takes one such line of either side, which begin with the entry's
    words and are equal once the entry's number is masked, and the two numbers must be `annotated`, the number of
    records with the key 'r710' on the last path layer and on the new one. A line that no entry takes, an entry's
    line that is not as the table says, and two texts whose lines (the entries' numbers masked) stand in another
    order stop the run. `not_compared` ({result: reason}) names the results that neither layer has."""
    equal, differ = [], {}
    for f, (a, b) in sorted(texts.items()):
        la, lb = ([_C.HEX_RX.sub("#", x).strip() for x in t.splitlines()] for t in (a, b))
        if la == lb:
            equal.append(f)
            continue
        ca, cb = collections.Counter(la), collections.Counter(lb)
        only_a, only_b = sorted((ca - cb).elements()), sorted((cb - ca).elements())
        rows = []
        for (name, head), spec in REST_LINES.items():
            xs, ys = ([x for x in side if x.startswith(head)] for side in (only_a, only_b))
            if name != f or len(xs) != 1 or len(ys) != 1:
                continue
            rx = re.compile(spec["number"])
            ma, mb = rx.search(xs[0]), rx.search(ys[0])
            if ma and mb and rx.sub("#", xs[0]) == rx.sub("#", ys[0]) \
                    and [int(ma.group(1)), int(mb.group(1))] == list(annotated):
                rows.append({"what": spec["what"], "last_path_layer": xs[0], "new_layer": ys[0],
                             "numbers": list(annotated)})
                only_a.remove(xs[0])
                only_b.remove(ys[0])
                la, lb = ([rx.sub("#", x) if x == line else x for x in side]
                          for side, line in ((la, xs[0]), (lb, ys[0])))
        if only_a or only_b or la != lb:
            raise SystemExit(
                f"R746's adoption stops: {f} is not the same on the last path layer and on the new layer, which "
                "differ in R746's annotations alone, and REST_LINES does not name what differs"
                + (f" (on the last path layer alone: {only_a[:3]}; on the new layer alone: {only_b[:3]})"
                   if only_a or only_b else " (the same lines in another order)")
                + "; add the line to that table of analysis/r746_current_corpus_adoption.py, with what it is, if "
                  "it counts the annotations and nothing else")
        differ[f] = rows
    return {"compared": len(texts), "equal": equal, "differ": differ, "annotated_records": list(annotated),
            "not_compared": dict(sorted(not_compared.items()))}


def rest_lines(rest: dict) -> list:
    """The results text's block for lines_at_the_rest()."""
    a = rest["annotated_records"]
    out = ["REST     the results as wholes on the last path layer and on the new layer, which differ in R746's "
           "annotations alone (numbers and all; the hashes of inputs masked; R711's rounds under seed 0, R712's "
           f"sources, R713's two and the KU-RO rounds): {rest['compared']} compared, {len(rest['equal'])} equal; with "
           f"a line that differs: {len(rest['differ'])} ({', '.join(rest['differ']) or 'none'}), each such line named "
           f"by REST_LINES; the records that carry an annotation (the key 'r710'): {a[0]} -> {a[1]}; not compared, "
           f"having no result on either layer: {', '.join(rest['not_compared']) or 'none'}"]
    for f, rows in rest["differ"].items():
        for x in rows:
            out.append(f"  {f}: {x['what']}: '{x['last_path_layer']}' -> '{x['new_layer']}'")
    return out


def classify_unread(f: str, x: dict) -> dict:
    """R743's classify_unread() on this round's two tables (its module's names are pointed at them, as they stand at
    the call); where a table lacks the number, the stop says where to add it."""
    _B.NAMED_NUMBERS, _B.UNNAMED_NUMBERS = NAMED_NUMBERS, UNNAMED_NUMBERS
    try:
        return _B.classify_unread(f, x)
    except RuntimeError as exc:
        raise RuntimeError(f"{exc}; add it to that table of analysis/r746_current_corpus_adoption.py, with what the "
                           "number is and, for a p, the grid of its source") from None


# ---------------------------------------------------------------------------- R744's commodity mix by date, recounted
# (post hoc; no weight; beside the registered result, which stands)
# The label that stands, in the one made-up reading and for this count alone, for the first sign of GORILA I's
# tabular copy of the line: GORILA V's number of the sign that Younger reads as the fraction L twice, A 741 'L L'
# (V 322), written as the site writes a numbered sign. The layer has no such label.
GORILA_FIRST_SIGN = "*741"
GORILA = "gorila_tabular_copy"
R744_TEST_KEYS = ("test", "chi2", "p", "at_or_above", "arrangements", "early_documents", "late_documents")
# The site writes the name of some signs with '+[?]': there the bracket is part of the sign's name and marks no break
# in the token, but R744's registered reader counts every commodity token with a '[' as written with a lost element.
NAME_BRACKET = "+[?]"


def r744_modules() -> tuple:
    """R744's registered script, its post hoc script, R458's script and the rows of the pinned dating table. The post
    hoc script's own loader is used, so that the three modules are the instances that R744's scripts give each
    other. Nothing of them is run here: no main(), and no load_inputs(), which reads the layer on disk and stops on
    any layer but R743's."""
    after = _load("r744_after_the_run_for_r746", R744_AFTER)
    mix = after._load("r744_commodity_mix_by_date")
    return mix, after, mix._load("r458_diachronic_axis"), mix._load("r744_dating_table").read_table(mix.DATING)


def r744_pins(mix) -> dict:
    """The pinned inputs of R744's registered run but for the layer's file: the dating table, its script, R458's
    script and the registration are the pinned texts, and the layer that the script pins is R743's."""
    out = {name: mix.text_sha(path) == mix.PINS[name]
           for name, path in (("dating", mix.DATING), ("dating_script", mix.DATING_SCRIPT),
                              ("r458_script", mix.R458_SCRIPT), ("registration", mix.REGISTRATION))}
    out["the_pinned_layer_is_r743s"] = mix.LAYER_SHA256 == PRE_R746_SHA
    return out


def r744_call(mix, p: float) -> str:
    """The registered call of a p, without the band of three Monte Carlo standard errors (an exact count has no
    such error): DIFFERENT below ALPHA, SAME otherwise."""
    return "DIFFERENT" if p < mix.ALPHA else "SAME"


def r744_tests(mix, after, early: list, late: list) -> list:
    """The registered tests on two lists of documents with a commodity token, each counted exactly: the whole
    stratum, then each early document left out, then each early find spot that holds more than one of them left out,
    in the registered order (R744's leave_one_out(); a leave-out that leaves no early document is its row of
    p = 1)."""
    def exact(rest: list) -> dict:
        if not rest:
            return {"chi2": 0.0, "p": 1.0, "at_or_above": 1, "arrangements": 1, "early_documents": 0,
                    "late_documents": len(late)}
        return after.exact_test(mix, rest, late)

    rows = [{"test": "the whole stratum", "kind": "whole", "left_out": None, "documents": 0, "tokens": 0,
             **exact(early)}]
    for d in early:
        rows.append({"test": f"without document {d['id']}", "kind": "document", "left_out": d["id"], "documents": 1,
                     "tokens": len(d["tokens"]), **exact([x for x in early if x is not d])})
    spots = collections.OrderedDict()
    for d in early:
        spots.setdefault(d["spot"], []).append(d)
    for spot, ds in spots.items():
        if len(ds) > 1:
            rows.append({"test": f"without find spot {spot}", "kind": "find spot", "left_out": spot,
                         "documents": len(ds), "tokens": sum(len(x["tokens"]) for x in ds),
                         **exact([x for x in early if x["spot"] != spot])})
    for r in rows:
        r["call"] = r744_call(mix, r["p"])
    return rows


def r744_beside_the_margins(mix, r458, rows: list, layer: dict, docs: list, only: set) -> dict:
    """Three places where a margin of R744's registered script, taken on a layer other than R743's, does not read
    what its name says. Each is counted here and none is mended: the registered script and its table are pinned.
    - 'named tokens written with a lost element' counts a commodity token whose label holds a '[' (read_record()).
      By stratum: the tokens so counted, and those of them in which every '[' stands in NAME_BRACKET; by document,
      for the documents of `only`: the labels so counted. The count is held against the reader's own, document by
      document, and the script stops where they differ.
    - The sites are the table's column site: the rows whose value there is not the layer's field site, by the two
      values ('the table's -> the field's').
    - 'by the layer's field alone' takes the early records by the table's column layer_context, which is the field
      context as R743's layer has it: beside it, the early records by the field of THIS layer, and their commodity
      tokens."""
    labels = collections.defaultdict(list)
    for r in rows:
        for cls, v in r458.tokens_classified(layer[r["record"]].get("transliteratedWords") or []):
            base = r458.commodity_base(v) if cls == "LOGO" else (mix.QI_IS if v == "QI" else None)
            if base and "[" in v:
                labels[r["document"]].append(v)
    if any(len(labels.get(d["id"], [])) != d["lost_element"] for d in docs):
        raise SystemExit("R744's recount: the commodity tokens with a '[' in their label are not those that R744's "
                         "reader counts as written with a lost element")
    by_stratum = {s: {"tokens": 0, "of_them_every_bracket_in_the_signs_name": 0}
                  for s in (mix.EARLY, mix.LATE, mix.OTHER, mix.UNDATED)}
    for d in docs:
        cell = by_stratum[d["stratum"]]
        got = labels.get(d["id"], [])
        cell["tokens"] += len(got)
        cell["of_them_every_bracket_in_the_signs_name"] += sum("[" not in v.replace(NAME_BRACKET, "") for v in got)
    sites = collections.defaultdict(list)
    for r in rows:
        field = (layer[r["record"]].get("site") or "").strip()
        if field != r["site"]:
            sites[f"{r['site']} -> {field}"].append(r["record"])
    own = [r["record"] for r in rows if (layer[r["record"]].get("context") or "").strip() in mix.EARLY_PERIODS]
    return {"lost_element": {"by_stratum": by_stratum,
                             "by_document": {d: list(labels.get(d, [])) for d in sorted(only)}},
            "site_of_the_table_is_not_the_fields": dict(sorted(sites.items())),
            "early_by_the_field_of_this_layer": {
                "records": len(own), "commodity_tokens": sum(len(mix.commodity_tokens(layer[n])) for n in own)}}


def r744_reading(mix, after, r458, rows: list, layer: dict, records: tuple = (), earlier: dict | None = None,
                 count: bool = True) -> dict:
    """R744's registered tests on one layer held in memory. The documents, their strata, sites and find spots are
    the pinned table's; the layer gives the tokens, through R744's own reader. Returns the margins (R744's
    margins(), with its 'by the layer's field alone', which is taken by the table's column), what stands beside
    them (r744_beside_the_margins()), the early documents with a token and the two mixes as the registered report
    has them, the records of `records` as the reader sees them, their documents with their size bins, and the tests
    of r744_tests() with the weakest leave-out and whether every leave-out gives the call of the whole stratum.
    Where `earlier`, a reading of another layer, has the same documents, strata, find spots and commodity tokens
    (its 'signature') and holds tests, they are taken and not counted again. Without `count` no test is counted
    (the reading then holds none unless `earlier` gives them)."""
    docs = mix.documents(layer, rows)
    m = mix.margins(docs)
    m["by_the_layers_field_alone"] = mix.field_alone(layer, rows)
    early, late = mix.bearing(docs, mix.EARLY), mix.bearing(docs, mix.LATE)
    sizes = [len(d["tokens"]) for d in late]
    signature = [[d["id"], d["stratum"], d["spot"], d["tokens"]] for d in docs]
    taken = earlier is not None and earlier["signature"] == signature and bool(earlier["tests"])
    counted = count and not taken
    tests = earlier["tests"] if taken else r744_tests(mix, after, early, late) if count else []
    whole, loo = (tests[0], tests[1:]) if tests else (None, [])
    turned = [r["test"] for r in loo if r["call"] != whole["call"]]
    doc_of = {r["record"]: r["document"] for r in rows}
    by_id = {d["id"]: d for d in docs}
    as_written = {}
    for rid in records:
        toks = []
        for cls, v in r458.tokens_classified(layer[rid].get("transliteratedWords") or []):
            base = r458.commodity_base(v) if cls == "LOGO" else (mix.QI_IS if v == "QI" else None)
            toks.append({"as_written": v, "reader_class": cls, "counts_for": base})
        as_written[rid] = {"document": doc_of.get(rid), "tokens": toks}
    round_docs = {}
    for doc in sorted({doc_of[rid] for rid in records if rid in doc_of}):
        d = by_id[doc]
        round_docs[doc] = {"stratum": d["stratum"], "spot": d["spot"], "tokens": d["tokens"],
                           "size_bin": list(mix.BINS[mix.size_bin(len(d["tokens"]))]) if d["tokens"] else None}
    return {
        "margins": m,
        "beside_the_margins": r744_beside_the_margins(mix, r458, rows, layer, docs, set(round_docs)),
        "early": {"documents": [{"id": d["id"], "site": d["site"], "period": d["period"], "doubted": d["doubted"],
                                 "spot": d["spot"], "tokens": d["tokens"]} for d in early], "mix": mix.mix(early)},
        "late": {"documents": len(late), "mix": mix.mix(late),
                 "mix_by_site": {s: mix.mix([d for d in late if d["site"] == s])
                                 for s in sorted({d["site"] for d in late})}},
        "the_registered_bins_are_the_rules": bool(sizes) and mix.bins_by_rule(sizes, mix.BIN_MIN) == mix.BINS
        and mix.bins_by_rule(sizes, mix.WIDE_MIN) == mix.WIDE_BINS,
        "records_of_the_round": as_written, "documents_of_the_round": round_docs,
        "signature": signature, "tests_counted_on_this_layer": counted, "tests": tests,
        "whole": {k: whole[k] for k in ("chi2", "p", "at_or_above", "arrangements", "call")} if whole else None,
        "weakest_leave_out": max(loo, key=lambda r: r["p"]) if loo else None,
        "robust": (not turned) if tests else None, "turned_by": turned}


def leaves_that_move(a, b) -> dict:
    """{path: [the value in a, the value in b]} for every leaf (a number, a string, None) of two nested tables of
    dicts and lists that is not the same in both; a leaf that one of them lacks is None there."""
    def leaves(node, path: str = ""):
        if isinstance(node, dict):
            for key, v in node.items():
                yield from leaves(v, f"{path}.{key}" if path else str(key))
        elif isinstance(node, (list, tuple)):
            for i, v in enumerate(node):
                yield from leaves(v, f"{path}[{i}]")
        else:
            yield path, node

    la, lb = dict(leaves(a)), dict(leaves(b))
    return {p: [la.get(p), lb.get(p)] for p in sorted(set(la) | set(lb)) if la.get(p) != lb.get(p)}


def r744_control(reading: dict) -> list:
    """What of the control, the reading of R743's layer, is NOT as R744's two committed reports have it (an empty
    list: the control holds): the margins, the early documents with their tokens, the mixes, the statistic of the
    whole stratum and of each registered leave-out with the documents and tokens left out (the registered report),
    and the thirteen exact counts of the post hoc report, each number of them. And the table's two columns of the
    layer's fields are R743's layer: no row's site is another than the field's, and the early records by the field
    itself are the registered margin 'by the layer's field alone'."""
    rep = json.loads(R744_REPORT.read_text(encoding="utf-8"))
    aft = json.loads(R744_AFTER_REPORT.read_text(encoding="utf-8"))
    got = json.loads(json.dumps(reading, ensure_ascii=False))
    bad = []
    if got["margins"] != rep["margins"]:
        bad.append("the margins")
    beside = got["beside_the_margins"]
    if beside["site_of_the_table_is_not_the_fields"]:
        bad.append("the table's column site is not the field site in every row")
    if beside["early_by_the_field_of_this_layer"] != rep["margins"]["by_the_layers_field_alone"]:
        bad.append("the early records by the field context itself are not the registered margin by the field alone")
    if got["early"] != rep["early"]:
        bad.append("the early documents with their tokens, or the early mix")
    if got["late"] != rep["late"]:
        bad.append("the late documents or their mixes")
    if not got["the_registered_bins_are_the_rules"]:
        bad.append("the registered bins are not what the rule gives on the late stratum")
    tests, rows = got["tests"], rep["leave_one_out"]["rows"]
    if tests[0]["chi2"] != rep["test"]["chi2"]:
        bad.append("the statistic of the whole stratum")
    if [(t["kind"], t["left_out"], t["documents"], t["tokens"]) for t in tests[1:]] != [
            (r["kind"], r["left_out"], r["documents"], r["tokens"]) for r in rows]:
        bad.append("the registered leave-outs")
    elif [t["chi2"] for t in tests[1:]] != [r["chi2"] for r in rows]:
        bad.append("the statistic of a registered leave-out")
    exact = aft["part_b_post_hoc_tests"]["the_registered_tests_counted_exactly"]
    if len(exact) != len(tests):
        bad.append("the number of the tests that the post hoc report counts exactly")
    else:
        for t, y in zip(tests, exact):
            bad += [f"{y['test']}: {key}" for key in R744_TEST_KEYS if t[key] != y[key]]
    if (rep["test"]["call"], rep["leave_one_out"]["robust"]) != (got["whole"]["call"], got["robust"]):
        bad.append("the call of the whole stratum or its standing with each leave-out")
    return bad


def gorila_reading(mix, r458, before: dict, after: dict, r746) -> dict:
    """The one made-up reading: GORILA I's tabular copy of the record whose token, on R743's layer, joined two
    commodity signs in one group of three signs (the first and the last, by R458's reader: the reader counted the
    first, the head, and not the last). The record is found by that rule among the records whose text step G13
    edits, and there must be one. Read from the left, the copy has a group of three signs (the sign that the record
    has as its last token, written GORILA_FIRST_SIGN here; then the old group's first two signs), the old group's
    last sign as a logogram of its own, and the number. The made-up tokens are put, for this count alone, in the
    place of the record's transliteratedWords on a copy of the new layer (R744's reader reads no other field): the
    reader must name the last sign and nothing else in them, or the script stops."""
    hits = []
    for rid in r746.TEXT_RECORDS:
        for _, fields, i, old, _new in r746.TEXT[rid]["edits"]:
            signs = old[0][fields.index("transliteratedWords")].split("-") if len(old) == 1 else []
            named = [bool(r458.commodity_base(r458.norm_sub(s))) for s in signs]
            if named == [True, False, True]:
                hits.append((rid, i, signs))
    if len(hits) != 1:
        raise SystemExit(f"R744's recount: {len(hits)} records of step G13 had a token that joined two commodity signs "
                         "in one group of three; the made-up reading is defined for one")
    rid, i, signs = hits[0]
    was = list(before[rid].get("transliteratedWords") or [])
    if was[i] != "-".join(signs) or len(was) != i + 3 or r458.classify(r458.norm_sub(was[i + 1])) != "NUM":
        raise SystemExit(f"R744's recount: {rid} is not, on R743's layer, the group, a number and one more token")
    made = [f"{GORILA_FIRST_SIGN}-{signs[0]}-{signs[1]}", signs[2], was[i + 1]]
    read = mix.read_record({"transliteratedWords": made})
    classes = [[cls, v] for cls, v in r458.tokens_classified(made)]
    if read["tokens"] != [r458.commodity_base(r458.norm_sub(signs[2]))] or classes[0][0] != "LOGO":
        raise SystemExit(f"R744's recount: the reader does not read the made-up tokens of {rid} as meant ({read})")
    layer = dict(after)
    layer[rid] = {**after[rid], "transliteratedWords": made}
    return {"record": rid, "on_r743s_layer": was, "on_the_new_layer": list(after[rid].get("transliteratedWords") or []),
            "made_up_tokens": made, "as_the_reader_classes_them": classes, "the_reader_names": read["tokens"],
            "what": (f"GORILA I's tabular copy of the line, read from the left: a group of three signs (the sign that "
                     f"the record has as its last token, written {GORILA_FIRST_SIGN} here after GORILA V's number of "
                     f"it, A 741; {signs[0]}; {signs[1]}), the logogram {signs[2]}, the number {was[i + 1]}. R458's "
                     f"reader takes a token by its head: it names {signs[2]} and not the group, so that {signs[0]} "
                     "is not counted. The tokens are made up for this count alone; the layer does not have them."),
            "layer": layer}


def r744_notes(mix, first: dict, last: dict) -> list:
    """What three of the registered margins do not say by their names on the new layer, in sentences built from the
    counts of r744_beside_the_margins() on R743's layer (`first`) and on the new one (`last`). Said, not mended."""
    e = mix.EARLY
    a, b = (r["beside_the_margins"]["lost_element"] for r in (first, last))
    name = "of_them_every_bracket_in_the_signs_name"
    da, db = a["by_document"], b["by_document"]
    moved = [f"{d} ({' '.join(da.get(d, [])) or 'none'} -> {' '.join(db.get(d, [])) or 'none'})"
             for d in sorted(set(da) | set(db)) if da.get(d, []) != db.get(d, [])]
    sa, sb = (r["beside_the_margins"]["site_of_the_table_is_not_the_fields"] for r in (first, last))

    def column(s: dict) -> str:
        if not s:
            return "the column is the field site in every row"
        return "the column is not the field site in " + "; ".join(
            f"{len(v)} rows ({k}: {', '.join(v)})" for k, v in s.items())

    fa, fb = (r["margins"]["by_the_layers_field_alone"] for r in (first, last))
    oa, ob = (r["beside_the_margins"]["early_by_the_field_of_this_layer"] for r in (first, last))
    return [
        "the margin 'named tokens written with a lost element': R744's registered reader counts there a commodity "
        f"token whose label holds a '['. In the early stratum it counts {a['by_stratum'][e]['tokens']} tokens on "
        f"R743's layer and {b['by_stratum'][e]['tokens']} on the new one; in {a['by_stratum'][e][name]} and "
        f"{b['by_stratum'][e][name]} of them every '[' stands in '{NAME_BRACKET}', where the bracket is part of the "
        "site's name of the sign and marks no break in the token. Of the documents of the records whose text step "
        f"G13 edits, the labels so counted move in: {'; '.join(moved) or 'none'}. Said here and not mended: the "
        "registered script is pinned.",
        "the sites: R744's documents have the site of the pinned dating table's column, and the recount groups by "
        f"it as the registered script does. On R743's layer {column(sa)}; on the new layer {column(sb)}. In the "
        "margins by site a row stands under the table's value. The table is pinned and stays.",
        "the margin 'by the layer's field alone': R744's script takes the early records by the table's column "
        f"layer_context, which is the field context as R743's layer has it: {fa['records']} records with "
        f"{fa['commodity_tokens']} commodity tokens on R743's layer, and by the same column {fb['records']} with "
        f"{fb['commodity_tokens']} on the new one. By the field context of the layer itself the early records of "
        f"the table are {oa['records']} with {oa['commodity_tokens']} commodity tokens on R743's layer and "
        f"{ob['records']} with {ob['commodity_tokens']} on the new one: step G13 writes periods of the table into "
        "the field.",
    ]


def r744_recount(dicts: dict, r746) -> dict:
    """R744's registered tests, counted exactly, on every layer of PATH (`dicts`: {layer: the layer's records}) and
    on the made-up reading, with the control held against R744's committed reports (the script stops where it does
    not give them again, or where a pinned input of R744 is not the pinned text). See the docstring of the script."""
    mix, after, r458, rows = r744_modules()
    pins = r744_pins(mix)
    if not all(pins.values()):
        raise SystemExit("R744's recount: not as pinned by R744's registered script: "
                         + ", ".join(k for k, v in pins.items() if not v))
    rep = json.loads(R744_REPORT.read_text(encoding="utf-8"))
    records = tuple(r746.TEXT_RECORDS)
    readings, prev = {}, None
    for tag in PATH:
        readings[tag] = prev = r744_reading(mix, after, r458, rows, dicts[tag], records, prev)
    bad = r744_control(readings[PATH[0]])
    if bad:
        raise SystemExit("R744's recount: the control on R743's layer does not give R744's two committed reports "
                         "again: " + "; ".join(bad))
    made = gorila_reading(mix, r458, dicts[PATH[0]], dicts[PATH[-1]], r746)
    readings[GORILA] = r744_reading(mix, after, r458, rows, made.pop("layer"), records, readings[PATH[-1]])
    registered = {t["test"]: [t["documents"], t["tokens"]] for t in readings[PATH[0]]["tests"][1:]}
    for r in readings.values():
        here = {t["test"]: [t["documents"], t["tokens"]] for t in r["tests"][1:]}
        r["leave_outs_against_the_registered"] = {
            "here": len(here), "registered": len(registered),
            "here_and_not_registered": [t for t in here if t not in registered],
            "registered_and_not_here": [t for t in registered if t not in here],
            "with_other_documents_or_tokens": {t: {"registered": registered[t], "here": here[t]}
                                               for t in here if t in registered and here[t] != registered[t]}}
    steps = {}
    for step, a, b in zip(STEPS, PATH, PATH[1:]):
        ra, rb = readings[a], readings[b]
        ta, tb = ({s[0]: s[3] for s in r["signature"]} for r in (ra, rb))
        steps[step] = {"documents_whose_commodity_tokens_move": {d: [ta.get(d), tb.get(d)] for d in sorted(
                           set(ta) | set(tb)) if ta.get(d) != tb.get(d)},
                       "margins_that_move": leaves_that_move(ra["margins"], rb["margins"]),
                       "tests_counted_again": rb["tests_counted_on_this_layer"]}

    def along(fn) -> dict:
        return follow([fn(readings[t]) for t in PATH])

    values = {"the early documents with a token": along(lambda r: r["margins"]["total"][mix.EARLY][1]),
              "the early tokens": along(lambda r: r["margins"]["total"][mix.EARLY][2]),
              "the late tokens": along(lambda r: r["margins"]["total"][mix.LATE][2]),
              "the early mix": along(lambda r: r["early"]["mix"]),
              "the reader's reach": along(lambda r: r["margins"]["reach"]),
              "the statistic of the whole stratum": along(lambda r: r["whole"]["chi2"]),
              "the exact p of the whole stratum": along(lambda r: r["whole"]["p"]),
              "the leave-outs": along(lambda r: [t["test"] for t in r["tests"][1:]]),
              "the weakest leave-out": along(lambda r: [r["weakest_leave_out"]["test"], r["weakest_leave_out"]["p"]]),
              "the call and its standing with each leave-out": along(lambda r: [r["whole"]["call"], r["robust"]]),
              "the early tokens that R744's margin counts as written with a lost element": along(
                  lambda r: r["margins"]["reach"][mix.EARLY]["named_with_a_lost_element"]),
              "the rows whose site in the table is not the field's": along(lambda r: sum(
                  len(v) for v in r["beside_the_margins"]["site_of_the_table_is_not_the_fields"].values())),
              "the early records by the field of the layer itself, and their commodity tokens": along(
                  lambda r: [r["beside_the_margins"]["early_by_the_field_of_this_layer"][k]
                             for k in ("records", "commodity_tokens")])}
    notes = r744_notes(mix, readings[PATH[0]], readings[PATH[-1]])
    for r in readings.values():
        r["signature_sha256"] = hashlib.sha256(json.dumps(r.pop("signature"), ensure_ascii=False).encode(
            "utf-8")).hexdigest()
    return json.loads(json.dumps({
        "post_hoc": True, "weight": "none",
        "what": ("R744's registered tests on layers held in memory, each p an exact count of every arrangement of "
                 "the early label within the registered bins; the periods, sites and find spots are the pinned "
                 "dating table's and the layer gives the tokens; the checks of the instrument and the positive "
                 "control are not run again; no verdict is re-issued"),
        "registered": {"verdict": rep["verdict"], "report": R744_REPORT.relative_to(ROOT).as_posix(),
                       "layer_sha256": rep["inputs"]["layer_sha256"], "permutations": mix.N_MAIN,
                       "alpha": mix.ALPHA, "bins": [list(b) for b in mix.BINS],
                       "test": {k: rep["test"][k] for k in ("chi2", "p", "exceed", "n_perm", "call")},
                       "leave_one_out": [{k: r[k] for k in ("left_out", "kind", "p", "exceed", "n_perm", "call")}
                                         for r in rep["leave_one_out"]["rows"]],
                       "robust": rep["leave_one_out"]["robust"]},
        "pins": pins, "control": {"layer": PATH[0], "differences": bad, "holds": not bad},
        "readings": readings, "steps": steps, "along_the_path": values, "made_up_reading": made, "notes": notes,
        "sentence": (f"R744's registered verdict, {rep['verdict']}, stands: it was reached on R743's layer, on which "
                     "this count gives the registered numbers again. What the same tests read on the layers of the "
                     "path and on the made-up reading is listed beside it, post hoc and without weight; no verdict is "
                     "re-issued."),
    }, ensure_ascii=False))


def r744_block(name: str, r: dict) -> list:
    """The results text's lines for one reading of r744_recount()."""
    t, lo = r["margins"]["total"], r["leave_outs_against_the_registered"]
    out = [f"  {name}: EARLY {t['EARLY'][0]} documents, {t['EARLY'][1]} with a commodity token, {t['EARLY'][2]} "
           f"tokens; LATE {t['LATE'][0]}, {t['LATE'][1]}, {t['LATE'][2]}"]
    for s in ("EARLY", "LATE"):
        out.append(f"      {s} documents with a token by site (documents, tokens): " + "; ".join(
            f"{site} {c[1]}, {c[2]}" for site, c in sorted(r["margins"]["by_site"][s].items()) if c[1]))
    out.append("      early mix: " + ", ".join(f"{k} {n}" for k, n in r["early"]["mix"].items()) + "; late mix: "
               + ", ".join(f"{k} {n}" for k, n in r["late"]["mix"].items()))
    out.append("      the documents of the records whose text step G13 edits: " + "; ".join(
        f"{doc} ({v['stratum']}) " + (f"{' '.join(v['tokens'])}, size bin {_bin(v['size_bin'])}" if v["tokens"]
                                       else "no commodity token") for doc, v in r["documents_of_the_round"].items()))
    for x in r["tests"]:
        out.append(f"      {x['test']:<46} chi2 {x['chi2']:7.2f}  exact p = {x['p']:.3e} ({x['at_or_above']} of "
                   f"{x['arrangements']} arrangements): {x['call']}")
    wk = r["weakest_leave_out"]
    out.append(f"      the weakest leave-out: {wk['test']}, exact p = {wk['p']:.6f}; every leave-out gives the call of "
               f"the whole stratum ({r['whole']['call']}): {r['robust']}"
               + (f" (turned by {'; '.join(r['turned_by'])})" if r["turned_by"] else ""))
    other = ("; ".join(f"{name_} {v['registered'][0]}, {v['registered'][1]} -> {v['here'][0]}, {v['here'][1]}"
                       for name_, v in lo["with_other_documents_or_tokens"].items()) or "none")
    if lo["here_and_not_registered"] or lo["registered_and_not_here"]:
        out.append(f"      THE LEAVE-OUTS ARE NOT THE REGISTERED RUN'S: {lo['here']} here, {lo['registered']} "
                   f"registered; here and not registered: {', '.join(lo['here_and_not_registered']) or 'none'}; "
                   f"registered and not here: {', '.join(lo['registered_and_not_here']) or 'none'}; with other "
                   f"documents or tokens left out than registered (documents, tokens; registered -> here): {other}")
    else:
        out.append(f"      the leave-outs are the registered run's {lo['registered']}, name for name; of them leave "
                   f"out other documents or tokens than registered (documents, tokens; registered -> here): {other}")
    return out


def _bin(b: list) -> str:
    return f"{b[0]}" if b[0] == b[1] else f"{b[0]} or more" if b[1] >= 10 ** 9 else f"{b[0]}-{b[1]}"


def r744_lines(rc: dict) -> list:
    """The results text's block for r744_recount(): the control, each step of the path with what it moves (the whole
    reading where the tests were counted again), the values along the path, and the made-up reading."""
    reg, rd = rc["registered"], rc["readings"]
    out = ["R744     the commodity mix by date, RECOUNTED (post hoc; no weight; beside the registered result, which "
           "stands)",
           f"         registered: {reg['verdict']} on R743's layer ({reg['layer_sha256'][:16]}...); the whole stratum "
           f"chi2 {reg['test']['chi2']:.2f}, p = {reg['test']['p']:.6f} ({reg['test']['exceed']} of "
           f"{reg['test']['n_perm']} permutations), {reg['test']['call']}; it stands with each of its "
           f"{len(reg['leave_one_out'])} leave-outs: {reg['robust']}",
           "         here: the same tests on layers held in memory, each p an exact count of every arrangement (the "
           f"registered run estimated each from {reg['permutations']} permutations); the periods, sites and find "
           "spots are the pinned dating table's, a layer gives the tokens; the call is the exact p against "
           f"{reg['alpha']}; the checks of the instrument and the positive control are not run again",
           f"         the control, R743's layer, gives the margins, the early documents, the mixes, the statistic and "
           f"the exact p of the whole stratum and of each registered leave-out as R744's two committed reports have "
           f"them, number for number: {rc['control']['holds']}"]
    out += r744_block(f"{PATH[0]} (R743's layer, the control)", rd[PATH[0]])
    for step, tag in zip(STEPS, PATH[1:]):
        s = rc["steps"][step]
        moved = s["documents_whose_commodity_tokens_move"]
        margins = "; ".join(f"{p} {a} -> {b}" for p, (a, b) in s["margins_that_move"].items())
        head = f"  at {step} ({tag}): "
        if not moved:
            out.append(head + "no document's commodity tokens move, and the tests are those of the layer before; "
                       + (f"of the margins move: {margins}" if margins else "no margin moves"))
            continue
        out.append(head + "commodity tokens move in " + "; ".join(
            f"{d} ({' '.join(a) if a else 'none'} -> {' '.join(b) if b else 'none'})" for d, (a, b) in moved.items())
                   + f"; of the margins move: {margins or 'none'}")
        out += r744_block(f"{tag} (after {step})", rd[tag])
    out.append("  along the path (" + " | ".join(PATH) + "):")
    for name, v in rc["along_the_path"].items():
        if name in ("the early mix", "the reader's reach", "the leave-outs"):
            out.append(f"      {name}: moves at {v['steps']}")
        elif name == "the weakest leave-out":
            names = sorted({x[0] for x in v["values"]})
            out.append(f"      the exact p of the weakest leave-out ({'; '.join(names)}): "
                       + " | ".join((f"{x[1]:.4g}" if len(names) == 1 else f"{x[0]} {x[1]:.4g}") for x in v["values"])
                       + f" ({v['steps']})")
        else:
            out.append(f"      {name}: " + " | ".join(_fmt(x) for x in v["values"]) + f" ({v['steps']})")
    made = rc["made_up_reading"]
    out.append(f"  a made-up reading, {made['record']} on the new layer: {made['what']}")
    out.append(f"      the record's tokens on R743's layer: {' '.join(made['on_r743s_layer'])}; on the new layer: "
               f"{' '.join(made['on_the_new_layer'])}; made up: {' '.join(made['made_up_tokens'])} (the reader's "
               "classes: " + ", ".join(f"{v} {c}" for c, v in made["as_the_reader_classes_them"])
               + f"; it names {' '.join(made['the_reader_names'])})")
    out += r744_block(f"{GORILA} (the made-up reading, on the new layer)", rd[GORILA])
    out.append("  what three of R744's margins do not say by their names on a layer other than R743's (counted here, "
               "not mended):")
    out += [f"      {note}" for note in rc["notes"]]
    out.append("  " + rc["sentence"])
    return out


def _fmt(x) -> str:
    if isinstance(x, float):
        return f"{x:.4g}"
    if isinstance(x, list):
        return " ".join(_fmt(y) for y in x)
    return str(x)


# ---------------------------------------------------------------------------- R745's reading of the residue, recounted
# (post hoc; no weight; beside the registered result, which stands; added by the lead after the adoption had first run
# to its end)
R745 = "analysis/r745_synopsis_on_computed_quantities.py"
R742_CLAIMS = "analysis/r742_claims_examined.py"
R745_REPORT = ROOT / "reports" / "r745" / "synopsis_on_computed_quantities.json"
R745_LINE = 5.0            # the line of C13's criterion in R745's registration and in R712's D6: 'residue_pct < 5'


def r745_registered_c13() -> dict:
    """C13 in R745's committed report: the layer of the registration, the verdict, the claim's statuses and its
    second reading on that layer (the notation side: the words set aside, the residue and everything written without
    them, the legacy reader's count by the same capture)."""
    rep = json.loads(R745_REPORT.read_text(encoding="utf-8"))
    row = next(r for r in rep["rows"] if r["id"] == "C13")
    return {"report": R745_REPORT.relative_to(ROOT).as_posix(), "layer_sha256": rep["inputs"]["current_sha256"],
            "verdict": rep["verdict"], "status": row["status"], "legacy_status": row["legacy_status"],
            "notation_status": row["notation_status"], "criterion": row["criterion"],
            "c13": row["notation"]["current"]}


def _inside_the_repository(path) -> bool:
    try:
        Path(path).resolve().relative_to(ROOT.resolve())
    except ValueError:
        return False
    return True


def r745_sides(paths: dict) -> dict:
    """{layer: [C13's notation side by R745's own function notation_side(), the core's slots as {'record #position':
    token}, those of them that R742's notation rule sets aside]} for the layers of PATH (a position is the token's
    index in the record's list transliteratedWords). R745's function reads R742's capture of R572's run on the
    layer's file; R742's script makes that capture in a run of its own and keeps it under LINA_R742_RUNS. Neither
    script's main() is run (each stops on a layer other than its own). R742's capture has two stops of its own (its
    run left no dump, or one that holds an error); the others are those of R745's post hoc script, and are made
    here because the capture has none of them: the run cache must lie outside the repository (inside it
    R712's sandbox cannot take a source's writes, and R742 keeps the capture of the failed run); a capture is used
    only if the sandbox's manifest of its run records no error and the run's results text is there."""
    r745, m742 = _load("r745_for_r746", R745), _load("r742_claims_for_r746", R742_CLAIMS)
    if _inside_the_repository(m742.RUNS_DIR):
        raise SystemExit("R745's recount: R742's run cache lies inside the repository, where R712's sandbox cannot "
                         "take a source's writes: set LINA_R742_RUNS to a folder outside it")
    out = {}
    for t in PATH:
        tag = f"r746_{t}"
        try:
            cap = m742.capture(m742.S572, paths[t], tag)
        except (RuntimeError, OSError) as exc:        # R742's own stops, and a results text that is not there
            raise SystemExit(f"R745's recount: R742's capture of R572's run on {t} failed: "
                             f"{type(exc).__name__}: {exc}") from exc
        manifest = Path(cap["dir"]) / "manifest.json"
        if not manifest.exists():
            raise SystemExit(f"R745's recount: the capture of R572's run on {t} holds no manifest of R712's sandbox")
        failed = cap.get("error") or json.loads(manifest.read_text(encoding="utf-8"))["error"]
        if failed:
            raise SystemExit(f"R745's recount: R742's capture of R572 on {t} was made from a run that failed: "
                             + str(failed)[-600:])
        if not Path(cap["results"]).exists():
            raise SystemExit(f"R745's recount: R742's capture of R572 on {t} holds no results text of its run, which "
                             "R572 writes at its end")
        side = r745.notation_side(tag, paths[t])       # reads the same capture, of a run now known to have ended
        core = {f"{s['rid']} #{s['pos']}": s["raw"] for s in cap["slots"] if s["oo"]}
        out[t] = [side["c13"], core, {k: v for k, v in core.items() if m742.is_notation_word(v)}]
    return json.loads(json.dumps(out, ensure_ascii=False))


def _slot_moves(a: dict, b: dict) -> dict:
    """Two layers' slots, {'record #position': token}: those that leave, that enter, and that stay with another
    token."""
    return {"leave": {k: a[k] for k in sorted(a) if k not in b}, "enter": {k: b[k] for k in sorted(b) if k not in a},
            "another_token": {k: [a[k], b[k]] for k in sorted(a) if k in b and a[k] != b[k]}}


def _moved_by_place_alone(leave: dict, enter: dict, another: dict) -> dict:
    """{record: [tokens]}: the tokens that go from one position of a record and come at another position of it. A
    token goes where its slot leaves or gets another token, and comes where a slot enters or gets it; so two slots
    side by side that both move on by one place, of which the second position 'stays with another token', are found
    like a slot that moves alone."""
    gone, come = collections.defaultdict(set), collections.defaultdict(set)
    for side, slots in ((gone, leave), (come, enter), (gone, {k: v[0] for k, v in another.items()}),
                        (come, {k: v[1] for k, v in another.items()})):
        for key, token in slots.items():
            side[key.rsplit(" #", 1)[0]].add(token)
    return {rid: sorted(gone[rid] & come[rid]) for rid in sorted(gone) if gone[rid] & come[rid]}


def r745_residue_recount(paths: dict, sides: dict | None = None) -> dict:
    """R745's second reading of C13, counted again along PATH (post hoc; no weight): the open-and-opaque residue
    with the core's words with a lost sign written '[?]' set aside from the residue and from everything written,
    which is the reading that the user decided for on 2026-12-19. R745's registered script pins R743's layer and
    stops on any other, so that it does not say what the reading is once a layer round has moved the core. Here
    R745's own function gives it for every layer of PATH (r745_sides(); `sides` stands in for it in the tests). The
    control is R743's layer: it must give C13's notation side of R745's committed report, number for number, or the
    script stops. For each layer: the words set aside, the residue and everything written without them, the legacy
    reader's residue by the same capture, the share of each and whether it is under the line of C13's criterion,
    and how many of the words set aside stood in the legacy reader's residue (the others are among the tokens that
    R572 moves out of it); from each layer to the next, the slots that leave the core, enter it, or stay in it with
    another token. The words set aside are listed for R743's layer as slots of the core, and from layer to layer
    like the core's: on every layer they must be as many as R745's function counts, or the script stops. The slots
    are compared by record and position. In a record whose list of tokens changes its length, a slot that only moved
    to another position would be told as a change of the core: the script stops where, in one record, a token of the
    core goes from one position and comes at another (_moved_by_place_alone()). No status is re-issued."""
    reg = r745_registered_c13()
    sides = r745_sides(paths) if sides is None else sides
    if sides[PATH[0]][0] != reg["c13"]:
        raise SystemExit("R745's recount: the control on R743's layer does not give C13's notation side of R745's "
                         "committed report again: "
                         + json.dumps(leaves_that_move(reg["c13"], sides[PATH[0]][0]), ensure_ascii=False))
    layers = {}
    for t in PATH:
        c13, aside = sides[t][0], sides[t][2]
        if len(aside) != c13["notation_words"]:
            raise SystemExit(f"R745's recount: on {t} R742's rule sets aside {len(aside)} slots of the core, and "
                             f"R745's function counts {c13['notation_words']} words")
        leg = c13["legacy_by_the_capture"]
        pct, leg_pct = c13["q"]["residue_pct"], 100.0 * leg["residue"] / leg["everything_written"]
        layers[t] = {"words_set_aside": c13["notation_words"], "residue": int(c13["q"]["residue"]),
                     "everything_written": c13["everything_written"], "residue_pct": pct,
                     "under_the_line": pct < R745_LINE,
                     "set_aside_from_the_legacy_residue": leg["residue"] - int(c13["q"]["residue"]),
                     "legacy": {"core_tokens": leg["core_tokens"], "moved_by_r572": leg["oo_moved"],
                                "residue": leg["residue"], "everything_written": leg["everything_written"],
                                "residue_pct": leg_pct, "under_the_line": leg_pct < R745_LINE}}
    steps, aside_steps = {}, {}
    for step, a, b in zip(STEPS, PATH, PATH[1:]):
        core, words = _slot_moves(sides[a][1], sides[b][1]), _slot_moves(sides[a][2], sides[b][2])
        by_place = _moved_by_place_alone(core["leave"], core["enter"], core["another_token"])
        if by_place:
            raise SystemExit(f"R745's recount: at {step} a token of the core goes from one position of a record and "
                             "comes at another; the slots are compared by record and position, which cannot tell "
                             f"this from one slot at another place: {by_place}")
        steps[step] = {"leave_the_core": core["leave"], "enter_the_core": core["enter"],
                       "stay_with_another_token": core["another_token"]}
        aside_steps[step] = words

    def along(fn) -> dict:
        return follow([fn(layers[t]) for t in PATH])

    values = {"the words set aside": along(lambda x: x["words_set_aside"]),
              "the residue without them": along(lambda x: x["residue"]),
              "everything written without them": along(lambda x: x["everything_written"]),
              "the legacy reader's core": along(lambda x: x["legacy"]["core_tokens"]),
              "the legacy reader's residue": along(lambda x: x["legacy"]["residue"]),
              "everything written": along(lambda x: x["legacy"]["everything_written"]),
              "under the line (without the words, the legacy reader)": along(
                  lambda x: [x["under_the_line"], x["legacy"]["under_the_line"]])}
    return json.loads(json.dumps({
        "post_hoc": True, "weight": "none",
        "what": ("C13's second reading of R745, the open-and-opaque residue with the core's words with a lost sign "
                 "written '[?]' set aside from the residue and from everything written, by R745's own function on "
                 "the file of every layer of the path; no status is re-issued"),
        "line": R745_LINE, "registered": reg, "control": {"layer": PATH[0], "holds": True},
        "layers": layers, "steps": steps, "along_the_path": values,
        "words_set_aside": {
            "rule": "R742's is_notation_word(): a '[?]' in the token, no '+', no damage by R547's rule",
            "on_the_control": dict(sorted(sides[PATH[0]][2].items())), "steps": aside_steps,
            "the_same_slots_on_every_layer": not any(x for s in aside_steps.values() for x in s.values()),
            "all_in_the_legacy_residue_on_every_layer": all(
                x["set_aside_from_the_legacy_residue"] == x["words_set_aside"] for x in layers.values())},
        "sentence": (f"R745's registered verdict, {reg['verdict']}, and its status of C13, {reg['status']}, stand: "
                     "they were reached on R743's layer, on which this count gives the registered numbers again. What "
                     "the same reading gives on the layers of the path is listed beside them, post hoc and without "
                     "weight; no status is re-issued."),
    }, ensure_ascii=False))


def _r745_one(x: dict) -> str:
    leg = x["legacy"]
    return (f"{x['words_set_aside']} words set aside, residue {x['residue']} of {x['everything_written']}, "
            f"{x['residue_pct']:.2f}%; the legacy reader {leg['residue']} of {leg['everything_written']}, "
            f"{leg['residue_pct']:.2f}% (core {leg['core_tokens']}, moved by R572 {leg['moved_by_r572']})")


def r745_lines(rc: dict) -> list:
    """The results text's block for r745_residue_recount(): the control, the words set aside as slots of the core,
    each step of the path with the slots that it moves in the core (and among the words set aside) and the count
    after it, the new layer, and the values along the path."""
    reg, la, ws = rc["registered"], rc["layers"], rc["words_set_aside"]
    out = ["R745     the residue with the words with a lost sign set aside, RECOUNTED (post hoc; no weight; beside the "
           "registered result, which stands)",
           f"         registered: C13 {reg['status']} on R743's layer ({reg['layer_sha256'][:16]}...; the legacy "
           f"reader {reg['legacy_status']}, with the words set aside {reg['notation_status']}; criterion "
           f"{reg['criterion']}); "
           "here R745's own function on the file of every layer of the path; the control, R743's layer, gives C13's "
           f"second reading of R745's committed report again, number for number: {rc['control']['holds']}",
           f"  {PATH[0]} (R743's layer, the control): {_r745_one(la[PATH[0]])}",
           f"      the words set aside on that layer, {len(ws['on_the_control'])} slots of the core by {ws['rule']} "
           "(record #position token): " + ", ".join(f"{k} {v}" for k, v in ws["on_the_control"].items()),
           "      they are the same slots with the same tokens on every layer of the path: "
           f"{ws['the_same_slots_on_every_layer']}; on every layer all of them stand in the legacy reader's residue "
           f"and none among the tokens that R572 moves out of it: {ws['all_in_the_legacy_residue_on_every_layer']}"]
    for step, a, b in zip(STEPS, PATH, PATH[1:]):
        s, sw = rc["steps"][step], ws["steps"][step]
        moves = "; ".join(x for x in (
            "leave the core: " + ", ".join(f"{k} {v}" for k, v in s["leave_the_core"].items())
            if s["leave_the_core"] else "",
            "enter the core: " + ", ".join(f"{k} {v}" for k, v in s["enter_the_core"].items())
            if s["enter_the_core"] else "",
            "stay with another token: " + ", ".join(f"{k} {v[0]} -> {v[1]}"
                                                    for k, v in s["stay_with_another_token"].items())
            if s["stay_with_another_token"] else "",
            "of the words set aside, leave: " + ", ".join(f"{k} {v}" for k, v in sw["leave"].items())
            if sw["leave"] else "",
            "of the words set aside, enter: " + ", ".join(f"{k} {v}" for k, v in sw["enter"].items())
            if sw["enter"] else "",
            "of the words set aside, with another token: " + ", ".join(
                f"{k} {v[0]} -> {v[1]}" for k, v in sw["another_token"].items())
            if sw["another_token"] else "") if x)
        if not moves and la[a] == la[b]:
            out.append(f"  at {step} ({b}): the core and the count are those of the layer before")
        else:
            out.append(f"  at {step} ({b}): {moves or 'no slot of the core moves'}; {_r745_one(la[b])}")
    out.append("  along the path (" + " | ".join(PATH) + "):")
    for name, v in rc["along_the_path"].items():
        out.append(f"      {name}: " + " | ".join(_fmt(x) for x in v["values"]) + f" ({v['steps']})")
    out.append("  " + rc["sentence"])
    return out


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _R710
    r746, r742, r732, r735 = r710.r746, r710.r742, r710.r732, r710.r735
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    kept = {"r727": False, "rescore": False}   # what is kept from the report on disk where a local input is missing
    w("=" * 78)
    w("R746 -- STEP G13 AND R746'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES, BY KIND OF CHANGE")
    w("=" * 78)
    w()
    _, after, log_after, *_ = r710.build()
    _, before, log_before, *_ = r710.build(with_r746=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    # inside the repository, like the test layers: R689 prints its corpus's path relative to the repository and stops
    # on a file outside it (R743's adoption found that)
    pre = _A.write_layer("pre_r746", layer_text(before))
    assert sha(pre) == PRE_R746_SHA, "the pre-R746 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r746.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R746_LOG_SHA, "the pre-R746 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inv = invariants(before, after, log_before, log_after, r746, r732.EDGE_REF, r735)
    assert inv["fields_move_as_declared"], inv
    assert inv["annotations_move_as_named"], inv["annotated_records"]
    assert inv["changelog"]["holds"], inv["changelog"]
    assert not inv["r710_key_dropped"], inv["r710_key_dropped"]
    k = kinds(r746)
    w(f"LAYER    step G13 adopted (decided on the user's side on 2026-12-20, on the lead's recommendations, and by the "
      f"lead within the round: the errata module's DECISIONS): G13 {manifest['corrections'].get('G13')} rows in "
      f"{len(r746.TEXT)} records; H {inv['step_h']['r743_rows']} -> {manifest['corrections'].get('H')} rows; withheld "
      f"marks {inv['step_h']['withheld'][0]} -> {inv['step_h']['withheld'][1]}; the fields that move are those the "
      f"rows name: {inv['fields_move_as_declared']}")
    for tag, step, recs in KIND_ORDER:       # the fields that the kind carries on the path, and those that differ
        fields = sorted({f for _, f in k[tag]}, key=[f for _, f in k[tag]].index)
        differ = {r: [f for f in fields if (r, f) in k[tag] and before[r].get(f) != after[r].get(f)] for r in recs}
        w(f"         {step}: {len(recs)} records; the path carries {', '.join(fields)} of each; "
          + ("each differs from R743's layer in " + ("it" if len(fields) == 1 else "every one of them") + ": "
             + ", ".join(recs) if all(v == fields for v in differ.values())
             else "the fields that differ from R743's layer: "
             + "; ".join(f"{r} {', '.join(v) or 'none'}" for r, v in differ.items())))
    w(f"         annotations move in {len(inv['annotated_records'])} records, those R746's tables name; current corpus "
      f"sha256 {PRE_R746_SHA[:16]}... -> {sha(CURRENT)[:16]}...")
    prev = json.loads(BEFORE.read_text(encoding="utf-8"))
    w()
    # --- the path
    texts = path_layers(before, after, r746)
    paths = {"pre_r746": pre, **{t: _A.write_layer(t, x) for t, x in texts.items()}, "current": CURRENT}
    dicts = {"pre_r746": before, **{t: json.loads(x) for t, x in texts.items()}, "current": after}
    w("PATH     " + " | ".join(f"{t} {sha(p)[:12]}..." for t, p in paths.items()))
    rest_moves: list = []

    def note(what: str, steps: str) -> None:
        if REST in steps:
            rest_moves.append(f"{what} ({steps})")
    # --- the readers of the two fields, recounted (before anything is run on the path)
    fr = field_readers(r742, r710.r709)
    if not fr["holds"]:
        raise SystemExit(f"R742's tables of the readers of context and of site are not the recount: {fr}")
    w(readers_line(fr))
    # --- R744's commodity mix by date, recounted (post hoc): the control stops the run before anything else is run
    rc = r744_recount(dicts, r746)
    for name, v in rc["along_the_path"].items():
        note(f"R744's recount, {name}", v["steps"])
    for line in r744_lines(rc):
        w(line)
    w()
    # --- R745's reading of the residue, recounted (post hoc): its control, too, stops the run
    rc745 = r745_residue_recount(paths)
    for name, v in rc745["along_the_path"].items():
        note(f"R745's recount, {name}", v["steps"])
    if any(rc745["steps"][REST].values()) or any(rc745["words_set_aside"]["steps"][REST].values()):
        note("R745's recount, the slots of the core", REST)
    for line in r745_lines(rc745):
        w(line)
    w()
    # --- the word census and R717
    wc = _A.word_census(before, after)
    counts = {t: _A.word_counts(x) for t, x in dicts.items()}
    words = {name: {t: follow([counts[x][name].get(t, 0) for x in PATH]) for t in wc[name]["tokens_moved"]}
             for name in ("standard", "r705")}
    for name, v in words.items():
        for t, f in v.items():
            note(f"words {name} {t}", f["steps"])
    w(f"WORDS    standard damage filter: {wc['standard']['types']} types, {wc['standard']['tokens']} tokens; R705's "
      f"lexicon {wc['r705']['types']} / {wc['r705']['tokens']}; tokens that move: "
      + ("; ".join(f"{label}: " + ", ".join(f"{t} {f['steps']}" for t, f in words[name].items())
                   for name, label in (("standard", "by the standard filter"), ("r705", "by R705's lexicon"))
                   if words[name]) or "none"))
    ty2 = {"pre_r746": _A.r717_ty2(before), "current": _A.r717_ty2(after)}
    # --- R711-R714 before and after
    r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
    r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
    assert r711["input_hashes"]["current"] == r712["input_hashes"]["current"] == sha(CURRENT), "R711/R712 stale"
    assert r713["input_hashes"]["current"] == sha(CURRENT), "R713 not regenerated"
    assert r714.get("corrections_refreshed_by") == "r746", "R714 not regenerated (--refresh-corrections r746)"
    cf_reports = {"r711": r711, "r712": r712, "r713": r713}
    cf_texts = {key: (ROOT / res).read_text(encoding="utf-8") for key, (_rep, res) in _C.CARRIED.items()}
    # the commit that HEAD names at this run is looked at, and recorded, only where one of the three says the sentence
    head = (_C.commit_of("HEAD") if any(_C.says_carried_forward(cf_reports[x], cf_texts[x]) for x in cf_reports)
            else None)
    cf = _C.carried_forward(cf_reports, cf_texts, _C.committed_fingerprints(head) if head else {})
    if any(v["unborne"] for v in cf.values()):
        raise SystemExit(f"carried forward, and the commit at HEAD ({head[:7]}) does not hold the rows: "
                         f"{sorted(x for x, v in cf.items() if v['unborne'])}. Each of R711, R712 and R713 carries its "
                         "rows forward from the report that it finds; put the report committed at HEAD back (git show "
                         "HEAD:<report>) and run the round again before the adoption")
    w(_C.carried_line(cf, head))
    lab_now = {r["round"]: r["labels_current"] for r in r711["rows"]}
    lab_moved = sorted(x for x, v in lab_now.items() if prev["r711"]["labels_current"].get(x) != v)
    num_moved = {}
    for r in r711["rows"]:
        old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(r["round"], [])}
        new = {p: b for p, _, b in r["moved_p_or_power"]}
        d = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
        if d or prev["r711"]["n_moved"].get(r["round"]) != r["n_moved"]:
            num_moved[r["round"]] = {"n_moved": [prev["r711"]["n_moved"].get(r["round"]), r["n_moved"]], "values": d}
    diag_old, diag_new = prev["r711"]["post_hoc_r703"], r711["post_hoc_r703"]
    diag_moved = sorted(x for x in diag_old if diag_old[x] != diag_new.get(x))
    w(f"R711     verdict {prev['r711']['verdict']} -> {r711['verdict']}; labels that move: {lab_moved or 'none'}; "
      f"rounds whose seed-0 values move: {sorted(num_moved) or 'none'}; parts of its post-hoc diagnostic on R703 "
      f"that move: {diag_moved or 'none'}")
    claims = {}
    for row in r712["rows"]:
        old = prev["r712"]["claims"].get(row["id"], {})
        if old.get("status") != row["status"] or old.get("current") != row["current"]:
            claims[row["id"]] = {"status": [old.get("status"), row["status"]],
                                 "current": [old.get("current"), row["current"]]}
    d_pre, d_now = {}, {}
    for key in D_SOURCES:                    # D1 and D2 are one value each; the others have a 'current' half
        whole = key in ("D1_coverage_actual_denominators", "D2_ceiling")
        d_pre[key] = prev["r712"]["post_hoc"][key] if whole else prev["r712"]["post_hoc"][key]["current"]
        d_now[key] = r712["post_hoc"][key] if whole else r712["post_hoc"][key]["current"]
    d_moved = sorted(x for x in D_SOURCES if d_pre.get(x) != d_now.get(x))
    d_other = {x: prev["r712"]["post_hoc"].get(x) == v for x, v in r712["post_hoc"].items() if x not in D_SOURCES}
    for t, d6 in ((PATH[0], d_pre["D6_residue_own_core"]), (PATH[-1], d_now["D6_residue_own_core"])):
        leg = rc745["layers"][t]["legacy"]              # the capture's legacy count is R712's D6 on both layers
        if ([d6[x] for x in ("core_tokens", "oo_moved", "residue", "everything_written")]
                != [leg[x] for x in ("core_tokens", "moved_by_r572", "residue", "everything_written")]):
            raise SystemExit(f"R745's recount: on {t} the legacy reader's count by R742's capture is not R712's D6: "
                             f"{leg} against {d6}")
    w(f"R712     verdict {prev['r712']['verdict']} -> {r712['verdict']}; claims that move: {sorted(claims) or 'none'}; "
      f"diagnostics that move (D1, D2, D5 to D8): {d_moved or 'none'}; its other diagnostics, which the path does "
      f"not follow, equal the snapshot's: "
      + (", ".join(f"{x} {'yes' if same else 'NO'}" for x, same in sorted(d_other.items())) or "none"))
    x_moved = {x: [prev["r713"][x], v] for x, v in (("X1_w_findspot_0", r713["X1"]["w_findspot_0"]),
                                                    ("X2_current", r713["X2"]["current"]),
                                                    ("X3_current", r713["X3"]["current"])) if prev["r713"][x] != v}
    w(f"R713     values that move: {sorted(x_moved) or 'none'}")
    with (ROOT / "reports" / "r714" / "current_results.tsv").open(encoding="utf-8", newline="") as fh:
        cur714 = {row["round"]: row["corrected_by_r712_r713"]
                  for row in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}
    col714 = _A.r714_column_moves(prev["r714"]["corrected_by_r712_r713"], cur714, r714["downgrades_marked"])
    counts714 = {x: [prev["r714"][x], r714[x]] for x in ("important_results_that_hold", "downgraded")}
    counts714["corrected_rounds"] = [len(prev["r714"]["corrected_rounds"]), len(r714["corrected_rounds"])]
    classification_moved = prev["r714"]["classification_tsv_sha256"] != text_sha(ROOT / R714_CLASSIFICATION)
    w(f"R714     the column moves in {col714['moved'] or 'none'} (by the marks alone "
      f"{col714['by_marks_alone'] or 'none'}"
      f"; with the values {col714['with_values'] or 'none'}); the classification file moves: {classification_moved}; "
      "held / downgraded / corrected rounds "
      + "; ".join(f"{x} {v[0] if not isinstance(v[0], list) else len(v[0])} -> "
                  f"{v[1] if not isinstance(v[1], list) else len(v[1])}" for x, v in counts714.items())
      + f"; marks as before: {r714['downgrades_marked'] == prev['r714']['downgrades_marked']}")
    w()
    # --- what runs on the path layers: everything on the last, only what moved on the others
    sources = {}
    r709m = r710.r709
    r711m = _load("r711_for_r746", R711)
    cache = _A.r709_job_cache(r709m)
    rounds711 = sorted(set(lab_moved) | set(num_moved))
    for rnd in rounds711:
        rows_t = {t: _A.r711_test_row(r709m, r711m, rnd, paths[t], t, cache) for t, _, _ in KIND_ORDER}
        now = next(r for r in r711["rows"] if r["round"] == rnd)
        labels = [prev["r711"]["labels_current"].get(rnd), *(rows_t[t]["labels_current"] for t, _, _ in KIND_ORDER),
                  now["labels_current"]]
        n = [prev["r711"]["n_moved"].get(rnd), *(rows_t[t]["n_moved"] for t, _, _ in KIND_ORDER), now["n_moved"]]
        maps = [{p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])},
                *({p: b for p, _, b in rows_t[t]["moved_p_or_power"]} for t, _, _ in KIND_ORDER),
                {p: b for p, _, b in now["moved_p_or_power"]}]
        vals = {p: follow([m_.get(p) for m_ in maps]) for p in sorted(set(maps[0]) | set(maps[-1]))
                if maps[0].get(p) != maps[-1].get(p)}
        sources.setdefault("r711", {})[rnd] = {"labels": follow(labels), "n_moved": follow(n), "values": vals,
                                               "last_equals_new": {key: rows_t[LAST][key] == now[key]
                                                                   for key in ("labels_current", "moved_p_or_power",
                                                                               "n_moved")},
                                               "carriers": None}
        steps = " + ".join(sorted({v["steps"] for v in vals.values()} | {follow(labels)["steps"]}))
        sources["r711"][rnd]["carriers"] = carriers(dict(r709m.RERUN_ROUNDS)[rnd], steps, r742)
        for p, v in vals.items():
            note(f"R711 {rnd} {p}", v["steps"])
        note(f"R711 {rnd} labels", follow(labels)["steps"])
        w(f"  R711 {rnd}: labels {follow(labels)['steps']}; values moved " + " | ".join(str(x) for x in n)
          + f"; by value ({len(vals)}): " + ", ".join(f"{p} {v['steps']}" for p, v in vals.items()))
    if diag_moved:
        dg = {t: _C.r703_diagnostic_on(r709m, r711m, paths[t], t) for t, _, _ in KIND_ORDER}
        was = {p: b for p, _, b in diag_old["moved_p_or_power"]}
        now_ = {p: b for p, _, b in diag_new["moved_p_or_power"]}
        maps = [was, *({p: b for p, _, b in dg[t]["moved_p_or_power"]} for t, _, _ in KIND_ORDER), now_]
        sources["r711_r703_diagnostic"] = {p: follow([m_.get(p) for m_ in maps]) for p in sorted(set(was) | set(now_))
                                           if was.get(p) != now_.get(p)}
        for p, v in sources["r711_r703_diagnostic"].items():
            note(f"R711's R703 diagnostic {p}", v["steps"])
            w(f"  R711's diagnostic on R703 {p}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}")
    r699 = {t: _A.r699_run(paths[t], t) for t in ("pre_r746", "current")}
    if r699["pre_r746"] != r699["current"]:
        r699 = {t: _A.r699_run(p, t) for t, p in paths.items()}
        sources["r699"] = follow(list(r699.values()))
        note("R699", sources["r699"]["steps"])
    w(f"R699     its label and its entry-initial comparison on R743's layer and on the new one the same: "
      f"{'r699' not in sources}" + (f" ({sources['r699']['steps']})" if "r699" in sources else ""))
    # R712: every source on the last path layer where anything moved; on the layers before it only the moved ones
    src_last = None
    if claims or d_moved:
        src_last = _C.r712_sources_run(paths[LAST], LAST)
        m712 = _load("r712_for_r746_status", R712)
        source_of = {c["id"]: c["source"] for c in m712.CLAIMS}
        moved_sources = sorted({source_of[c] for c in claims} | {s for d in d_moved for s in D_SOURCES[d]})
        src = {t: _C.r712_sources_run(paths[t], t, moved_sources) for t, _, _ in KIND_ORDER[:-1]}
        src[LAST] = src_last
        by_claim = {}
        for cid, m in claims.items():
            vals = [m["current"][0] or {}, *((src[t]["claims"][cid] or {}) for t, _, _ in KIND_ORDER),
                    m["current"][1] or {}]
            by_claim[cid] = {x: follow([v.get(x) for v in vals]) for x in sorted(set(vals[0]) | set(vals[-1]))
                             if vals[0].get(x) != vals[-1].get(x)}
            for x, v in by_claim[cid].items():
                note(f"R712 {cid} {x}", v["steps"])
                v["carriers"] = carriers(f"analysis/{source_of[cid]}.py", v["steps"], r742)
                w(f"  R712 {cid} {x}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}; carried by "
                  f"{v['carriers'] or 'none'}")
        by_diag = {}
        for d in d_moved:
            vals = [d_pre.get(d), *(src[t]["diagnostics"].get(d) for t, _, _ in KIND_ORDER), d_now.get(d)]
            by_diag[d] = follow(vals)
            by_diag[d]["carriers"] = carriers(f"analysis/{D_SOURCES[d][0]}.py", by_diag[d]["steps"], r742)
            note(f"R712 {d}", by_diag[d]["steps"])
            w(f"  R712 {d} -> {by_diag[d]['steps']}")
        sources["r712"] = {"claims": by_claim, "diagnostics": by_diag, "sources_on_earlier_layers": moved_sources,
                           "last_layer_failed": src_last["failed"]}
    # R713
    for x, script, reader in (("X2_current", R713_CURRENT[0], _A.r476_x2), ("X3_current", R713_CURRENT[1], _A.r479_x3)):
        if x in x_moved:
            vals = [x_moved[x][0], *(reader(_A.sandbox_run(Path(script).name, paths[t], t, strict=False))
                                     for t, _, _ in KIND_ORDER), x_moved[x][1]]
            sources.setdefault("r713", {})[x] = {key: follow([v[key] for v in vals]) for key in vals[0]
                                                 if vals[0][key] != vals[-1][key]}
            for key, v in sources["r713"][x].items():
                note(f"R713 {x} {key}", v["steps"])
                v["carriers"] = carriers(script, v["steps"], r742)
                w(f"  R713 {x} {key}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}; carried by "
                  f"{v['carriers'] or 'none'}")
    # the KU-RO rounds
    ku_texts = {rnd: {t: _A.sandbox_run(s, paths[t], t) for t in ("pre_r746", "current")} for rnd, s in SCRIPTS.items()}
    ku_same = {rnd: v["pre_r746"] == v["current"] for rnd, v in ku_texts.items()}
    for rnd, same in ku_same.items():
        if not same:
            txts = [ku_texts[rnd]["pre_r746"], *(_A.sandbox_run(SCRIPTS[rnd], paths[t], t) for t, _, _ in KIND_ORDER),
                    ku_texts[rnd]["current"]]
            sources.setdefault("kuro", {})[rnd] = {"steps": steps_of_move(*txts),
                                                   "diff": _A.results_diff(txts[0], txts[-1])}
            note(f"{rnd.upper()}'s results file", sources["kuro"][rnd]["steps"])
    w("KU-RO    results files identical on R743's layer and on the new one: "
      + ", ".join(f"{rnd.upper()} {'yes' if same else 'NO'}" for rnd, same in ku_same.items()))
    for rnd, v in sources.get("kuro", {}).items():
        d = v["diff"]
        w(f"  {rnd.upper()}: {d['removed']} lines removed and {d['added']} added, in {len(d['blocks'])} places, at "
          f"{v['steps']} (aligned by difflib; before -> after):")
        for blk in d["blocks"]:
            if len(blk["before"]) == len(blk["after"]):
                for x, y in zip(blk["before"], blk["after"]):
                    w(f"    '{x}' -> '{y}'")
            else:
                for x in blk["before"]:
                    w(f"    removed: '{x}'")
                for y in blk["after"]:
                    w(f"    added: '{y}'")
    # R525 under R733's parsers
    r525 = _A.r525_parser_l({"pre_r746": before, "current": after})
    r525_moves = any(r525["inputs_moved"][p][t]["moved"] or not r525["inputs_moved"][p][t]["pool_equal"]
                     for p in R525_PARSERS for t in R525_TESTS) or any(
        r525["inputs_moved"][p][x][0] != r525["inputs_moved"][p][x][1] for p in R525_PARSERS for x in R525_COUNTS)
    if r525_moves:
        r733 = _load("r733_for_r746", _A.R733)
        mods = {p: r733.load_r525(p) for p in R525_PARSERS}
        keyed = {p: [] for p in R525_PARSERS}
        for t in PATH:
            s_ = hashlib.sha256(layer_text(dicts[t]).encode("utf-8")).hexdigest()
            for p in R525_PARSERS:
                inp = _A.r525_inputs(r733, mods[p], t, dicts[t], s_)
                keyed[p].append({**inp["keyed"], **{x: inp["pools"][x] for x in R525_COUNTS}})
        sources["r525"] = {p: {key: steps_of_move(*(v[key] for v in keyed[p])) for key in keyed[p][0]
                               if keyed[p][0][key] != keyed[p][-1][key]} for p in R525_PARSERS}
        for p, v in sources["r525"].items():
            for key, st in v.items():
                note(f"R525 {p} {key}", st)
    w(f"R525     R714's mark on the new layer: C22 under L {r525['c22_under_L']}; the premise holds: "
      f"{r525['mark_premise_holds']}; inputs move: {r525_moves}"
      + (f" ({'; '.join(f'{p}: {v}' for p, v in sources['r525'].items())})" if r525_moves else ""))
    # R727's pairs, and R727 itself
    m727 = _load("r727_pairs_for_r746", "analysis/r727_davis_syllabotactic_controls.py")
    pairs = {t: _A.r727_pairs_of(m727, x) for t, x in dicts.items()}
    pair_src = {"-".join(p): follow([p in pairs[t] for t in PATH])
                for p in sorted((pairs["pre_r746"] - pairs["current"]) | (pairs["current"] - pairs["pre_r746"]))}
    for q, v in pair_src.items():
        note(f"R727 pair {q}", v["steps"])
    rep = _C.r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": _A.r727_compare(json.loads(R727_REPORT.read_text(encoding="utf-8")), rep),
                  "vs_r743_rerun": _A.r727_compare(json.loads(R743_R727.read_text(encoding="utf-8")), rep),
                  "pairs": pair_src, "path": None}
        if _A.r727_moves(cmp727["vs_r743_rerun"]):
            reps = [json.loads(R743_R727.read_text(encoding="utf-8")),
                    *(_C.r727_rerun(paths[t]) for t, _, _ in KIND_ORDER), rep]
            cmp727["path"] = {"summary": steps_of_move(*(x["summary"] for x in reps)),
                              "rates": steps_of_move(*(x["rates"] for x in reps)),
                              "stage_c": steps_of_move(*(x["stage_c"] for x in reps))}
            for key, st in cmp727["path"].items():
                note(f"R727 {key}", st)
            # the census of Linear A words along the path: the same count on two layers need not be the same words
            cmp727["census_words_along_the_path"] = follow([x["census"]["linear_a"]["words"] for x in reps])
            note("R727's census of words", cmp727["census_words_along_the_path"]["steps"])
        c727 = cmp727["vs_r743_rerun"]             # R727's report is written at the end, with the two other outputs
        w(f"R727     against R743's re-run: verdict A {c727['verdict_A'][0]} -> {c727['verdict_A'][1]}; verdict B "
          f"{c727['verdict_B'][0]} -> {c727['verdict_B'][1]}; anything moves: {_A.r727_moves(c727)}"
          + (f" ({cmp727['path']})" if cmp727["path"] else "")
          + f"; attested sign pairs that enter or leave: "
          + (", ".join(f"{q} {v['steps']}" for q, v in pair_src.items()) or "none"))
        if "census_words_along_the_path" in cmp727:
            cw727 = cmp727["census_words_along_the_path"]
            w("         R727's census of Linear A words along the path: "
              + " | ".join(str(v) for v in cw727["values"]) + f" ({cw727['steps']})")
    else:
        cmp727, why = _C.kept_from_disk(prev_out, "r727", sha(CURRENT))
        kept["r727"] = why == _C.KEPT
        w("R727     local inputs absent: " + (
            "the comparison of this script's report as found on disk, made on this layer, is kept" if kept["r727"]
            else f"no comparison ({why})"))
    # the sign reader
    resc = rescore_all({"baseline": BASELINE, **paths}, r746)
    if resc is None:
        resc, why = _C.kept_from_disk(prev_out, "rescore", sha(CURRENT))
        kept["rescore"] = why == _C.KEPT
        w("RESCORE  the stored readings are not on this machine: " + (
            "the rescoring of this script's report as found on disk, made on this layer, is kept" if kept["rescore"]
            else f"no rescoring ({why})"))
    else:
        for key, st in resc["steps"].items():
            note(f"rescore {key}", st)
        w("RESCORE  held-out documents whose gold moves with R746: "
          f"{sorted(resc.get('gold_changed') or []) or 'none'}; the readers along the path: "
          + ", ".join(f"{key} {st}" for key, st in resc["steps"].items()))
    # changed words: R711's rounds (seed 0), R712's sources, R713's sources, on R743's layer and on the new one
    texts_cw, lacking = {}, {}
    for rnd, rel in r709m.RERUN_ROUNDS:
        a, b = (_C.r711_seed0(r709m, rnd, paths[t], t) for t in ("pre_r746", "current"))
        if a is not None and b is not None:
            texts_cw[f"r711 {rnd}"] = ("\n".join(_C.flat(a["result"])), "\n".join(_C.flat(b["result"])))
        else:
            lacking[f"r711 {rnd}"] = [t for t, x in (("pre_r746", a), ("current", b)) if x is None]
    dirs_pre, dirs_cur = _C.r712_own_runs(pre), _C.r712_own_runs(CURRENT)
    for s in r712["sources"]:
        a, b = (Path(x[s]) / "files" / "analysis" / f"{s}_results.txt" for x in (dirs_pre, dirs_cur))
        if a.exists() and b.exists():
            texts_cw[f"r712 {s}"] = (a.read_text(encoding="utf-8", errors="replace"),
                                     b.read_text(encoding="utf-8", errors="replace"))
        else:
            lacking[f"r712 {s}"] = [t for t, x in (("pre_r746", a), ("current", b)) if not x.exists()]
    not_compared = not_compared_of(lacking)
    for script in R713_CURRENT:
        texts_cw[f"r713 {Path(script).stem}"] = tuple(_A.sandbox_run(Path(script).name, paths[t], t, strict=False)
                                                      for t in ("pre_r746", "current"))
    cw = _C.changed_words(texts_cw)
    cw["not_compared"] = not_compared
    cw["lines_in_another_order"] = {f: v for f, (a, b) in sorted(texts_cw.items())
                                    if a != b and (v := _B.lines_in_another_order(a, b))}
    w(f"WORDS    results files compared once every number is masked: {cw['files']}; that differ at all: "
      f"{len(cw['files_that_differ'])}, of them in the hashes of their inputs alone "
      f"{len(cw['files_that_differ_in_hashes_alone'])}; with changed words: {cw['files_with_changed_words'] or 'none'}")
    w("         not compared, having no result on either layer: "
      + ("; ".join(f"{f} ({why})" for f, why in not_compared.items()) or "none"))
    w("         with the same lines at another place (the table above counts lines and does not see their order): "
      + (", ".join(f"{f} ({len(v)} lines)" for f, v in cw["lines_in_another_order"].items()) or "none"))
    for f, v in cw["lines_in_another_order"].items():
        for x in v:
            w(f"  {f}: at another place: '{(x['after'] or x['before'])[:110]}'")
    for f, lines in cw["lines"].items():
        for x in lines:
            if x["before"] is None:
                w(f"  {f}: on the new layer alone: '{x['after']}'")
            elif x["after"] is None:
                w(f"  {f}: on R743's layer alone: '{x['before']}'")
            else:
                w(f"  {f}: '{x['before']}' -> '{x['after']}'")
    # p-values across a line in lines whose words are the same; a source of R712 that has one runs along the path
    pa, pa_compared, pa_skipped, pa_on_line, pa_exact = {}, {}, 0, {}, {}
    for f, (a, b) in sorted(texts_cw.items()):
        if a != b:
            found, compared, skipped = _C.p_across(a, b)
            pa_skipped += skipped
            if compared:
                pa_compared[f] = compared
            if found:
                pa[f] = found
            if on := _B.p_on_a_line(a, b):
                pa_on_line[f] = on
            if f in P_GRIDS:
                pa_exact[f] = _B.p_across_exact(a, b, P_GRIDS[f])
    # numbers from 0 to 1 that the pattern does not read (another name, or none, as in a column of a table)
    un, un_compared, un_on = {}, {}, {}
    for f, (a, b) in sorted(texts_cw.items()):
        if a != b:
            found, compared = _B.numbers_unread_across(a, b)
            if compared:
                un_compared[f] = compared
            if found:
                un[f] = [classify_unread(f, x) for x in found]
            if on := _B.numbers_unread_on_a_line(a, b):      # printed on a line: the print does not say which side
                un_on[f] = [classify_unread(f, x) for x in on]
    along_cache: dict = {}

    def along_of(f: str) -> dict:
        """The results text of a source of R712 on every layer of the path (run where it is not cached)."""
        if f not in along_cache:
            s = f.split(" ", 1)[1]
            texts_along = {"pre_r746": texts_cw[f][0], "current": texts_cw[f][1]}
            for t, _, _ in KIND_ORDER:
                got = _C.r712_sources_run(paths[t], t, [s])
                if s in got["failed"]:
                    raise RuntimeError(f"{s} fails on the path layer {t}")
                texts_along[t] = (Path(got["dirs"][s]) / "files" / "analysis" / f"{s}_results.txt").read_text(
                    encoding="utf-8", errors="replace")
            along_cache[f] = texts_along
        return along_cache[f]

    for f in sorted(set(pa) | {g for g, ex in pa_exact.items() if ex["found"]}):
        found = pa.get(f, [])
        if not f.startswith("r712 "):
            continue
        s = f.split(" ", 1)[1]
        along = along_of(f)
        for x in found:
            x["path"] = follow([_C.p_at(along[t], x["masked"], x["occurrence"], x["p_index"]) for t in PATH])
            x["carriers"] = carriers(f"analysis/{s}.py", x["path"]["steps"], r742)
            note(f"the p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
        for x in pa_exact.get(f, {}).get("found", []):       # the same, for the values across by the fractions
            x["path"] = follow([_C.p_at(along[t], x["masked"], x["occurrence"], x["p_index"]) for t in PATH])
            note(f"the exact p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
    for f, x in [(f, x) for group in (un, un_on) for f, items in group.items() for x in items]:
        if x["p"] and f.startswith("r712 "):                 # a p among them, of a source of R712: along the path
            along = along_of(f)
            x["path"] = follow([_B.number_at(along[t], x["masked"], x["occurrence"], x["number_index"])
                                for t in PATH])
            note(f"the unread p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
    w(f"PVALUES  p-values on opposite sides of {' or of '.join(str(x) for x in P_LINES)} on the two layers in lines "
      f"whose words are the same (by pattern: a p is read where its name stands beside it; a p in a table column is "
      f"not seen by this table, and the last lines of this block list such numbers): "
      f"{sum(len(v) for v in pa.values())} in {len(pa)} files, of {sum(pa_compared.values())} values that the pattern "
      f"reads as a p (a name with p, q or P), compared in {len(pa_compared)} files; pairs skipped: {pa_skipped}")
    for f, found in pa.items():
        for x in found:
            w(f"  {f}: {x['before']} -> {x['after']}"
              + (f" [{x['path']['steps']}: " + " | ".join(str(v) for v in x["path"]["values"]) + "]"
                 if "path" in x else "")
              + f" '{x['text_after'][:100]}'")
    w(f"         printed on a line on one of the two layers (the print does not say on which side such a value "
      f"stands; the table above takes it as not below): {sum(len(v) for v in pa_on_line.values())} in "
      f"{len(pa_on_line)} files")
    for f, on in pa_on_line.items():
        for x in on:
            w(f"  {f}: {x['before']} -> {x['after']}, across as printed: {x['across_as_printed'] or 'no'} "
              f"'{x['text_after'][:100]}'")
    for f, ex in pa_exact.items():
        w(f"         {f}: its p stands on the grid k/{ex['grid']} (values off the grid: {ex['off_grid']}); "
          f"across a line by the exact fractions: {len(ex['found'])}, of them not in the table as printed: "
          f"{len(ex['not_in_the_printed_table'])}; in the table as printed and not across by the fractions: "
          f"{len(ex['printed_and_not_exact'])}")
        for x in ex["found"]:
            w(f"  {f}: {x['exact'][0]} -> {x['exact'][1]} (printed {x['before']} -> {x['after']})"
              + (f" [{x['path']['steps']}]" if "path" in x else "") + f" '{x['text_after'][:90]}'")
        for x in ex["printed_and_not_exact"]:
            w(f"  {f}: printed {x['before']} -> {x['after']} is {x['exact'][0]} -> {x['exact'][1]}, on one "
              f"side of every line: '{x['text_after'][:90]}'")
    w(f"         numbers from 0 to 1 that the pattern does not read (another name before them, or none, as in a column "
      f"of a table) and that stand on opposite sides of a line: {sum(len(v) for v in un.values())} in {len(un)} "
      f"files, of {sum(un_compared.values())} such numbers compared in {len(un_compared)} files; of them p-values: "
      f"{sum(x['p'] for v in un.values() for x in v)} (what each is, NAMED_NUMBERS and UNNAMED_NUMBERS say)")
    for f, items in un.items():
        for x in items:
            w(_B.unread_line(f, x))
    w(f"         such numbers printed on a line on one of the two layers (the print does not say on which side such a "
      f"value stands; the list above takes it as not below): {sum(len(v) for v in un_on.values())} in {len(un_on)} "
      f"files; of them p-values: {sum(x['p'] for v in un_on.values() for x in v)}")
    for f, items in un_on.items():
        for x in items:
            w(_B.unread_line(f, x) + f"; across as printed: {x['across'] or 'no'}")
    # --- 'the rest' in the results as wholes: the last path layer against the new layer, numbers and all
    rest_texts = {}
    for rnd, _rel in r709m.RERUN_ROUNDS:
        f = f"r711 {rnd}"
        if f in texts_cw:
            a = _C.r711_seed0(r709m, rnd, paths[LAST], LAST)
            if a is None:
                raise RuntimeError(f"{f} has a result on the new layer and none on the last path layer")
            rest_texts[f] = ("\n".join(_C.flat(a["result"])), texts_cw[f][1])
    rest_src = src_last or _C.r712_sources_run(paths[LAST], LAST)
    for s in r712["sources"]:
        f = f"r712 {s}"
        if f in texts_cw:
            a = Path(rest_src["dirs"][s]) / "files" / "analysis" / f"{s}_results.txt"
            if s in rest_src["failed"] or not a.exists():
                raise RuntimeError(f"{f} has a result on the new layer and none on the last path layer")
            rest_texts[f] = (a.read_text(encoding="utf-8", errors="replace"), texts_cw[f][1])
    for script in R713_CURRENT:
        f = f"r713 {Path(script).stem}"
        rest_texts[f] = (_A.sandbox_run(Path(script).name, paths[LAST], LAST, strict=False), texts_cw[f][1])
    for rnd, s in SCRIPTS.items():
        rest_texts[f"kuro {rnd}"] = (_A.sandbox_run(s, paths[LAST], LAST), ku_texts[rnd]["current"])
    annotated = [sum(1 for rec in x.values() if "r710" in rec) for x in (dicts[LAST], after)]
    rest = lines_at_the_rest(rest_texts, annotated, not_compared)
    for line in rest_lines(rest):
        w(line)
    w()
    if rest_moves:
        w("STOP     values move between the last path layer and the new layer, which differ only in R746's "
          "annotations:")
        for x in rest_moves:
            w(f"  {x}")
        raise SystemExit("R746's adoption stops: a value moves at 'the rest' (R746's annotations): "
                         + "; ".join(rest_moves))
    cons = consumers()
    twr = _A.translated_words_readers(r709m)
    ann = _A.annotation_readers(twr["scripts"])
    w(f"CONSUMERS of the current corpus: {len(cons['found'])}; unclassified: {cons['unclassified'] or 'none'}")
    w(f"TRANSLATEDWORDS scripts that name translatedWords: {twr['read_translatedWords'] or 'none'}; that name the "
      f"annotations: {ann or 'none'}")
    # the two other outputs of this run, by the hashes of their texts: the results text (nothing is printed after
    # this line) and R727's report on the new layer (where it is not made here, the hash that the report on disk
    # recorded, if that report was made on this layer)
    results_text = "\n".join(_out) + "\n"
    r727_text = None if rep is None else json.dumps(rep, ensure_ascii=False, indent=1) + "\n"
    outputs = {"results_text": hashlib.sha256(results_text.encode("utf-8")).hexdigest(),
               "r727_report": (hashlib.sha256(r727_text.encode("utf-8")).hexdigest() if r727_text is not None
                               else (prev_out.get("outputs_sha256") or {}).get("r727_report") if kept["r727"]
                               else None)}
    result = {"round": "r746", "post_hoc": True, "adopted": "r746_dates_sites_phaistos_errata",
              "decisions": r746.DECISIONS,
              "kinds": {t: [list(x) for x in v] for t, v in k.items()}, "invariants": inv,
              "layer_sha256": {"pre_r746": PRE_R746_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r746": PRE_R746_LOG_SHA},
              "path": {"layers": list(PATH), "steps": list(STEPS),
                       "layers_sha256": {t: sha(p) for t, p in paths.items()}},
              "field_readers": fr, "r744_recount": rc, "r745_residue_recount": rc745,
              "word_census": wc, "words_along_the_path": words, "r717_ty2": ty2,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved,
                       "numbers_moved": num_moved, "r703_diagnostic_moved": diag_moved},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": claims,
                       "diagnostics_moved": d_moved, "diagnostics": {"pre_r746": d_pre, "current": d_now},
                       "other_diagnostics_equal_the_snapshots": d_other},
              "carried_forward": cf, "carried_forward_held_against_the_commit": head,
              "kept_from_the_report_on_disk": kept,
              "r713": {"moved": x_moved},
              "r714": {"column": col714, "counts": counts714, "classification_file_moves": classification_moved,
                       "marks": r714["downgrades_marked"],
                       "marks_as_before": r714["downgrades_marked"] == prev["r714"]["downgrades_marked"]},
              "kuro_identical_pre_vs_current": ku_same, "r525_parser_l": r525, "r525_moves": r525_moves,
              "r727": cmp727, "rescore": resc, "changed_words": cw,
              "p_values_across": {"lines": list(P_LINES), "pattern": P_RX.pattern, "compared": pa_compared,
                                  "pairs_skipped": pa_skipped, "found": pa, "printed_on_a_line": pa_on_line,
                                  "grids": dict(P_GRIDS), "exact": pa_exact,
                                  "unread": {"compared": un_compared, "found": un, "printed_on_a_line": un_on}},
              "sources_of_moves": {**sources, "moves_at_the_rest": rest_moves},
              "lines_at_the_rest": rest, "outputs_sha256": outputs,
              "consumers": cons, "translated_words_readers": twr, "annotation_readers": ann,
              "input_hashes": {"before_r746.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r746_module": text_sha(ROOT / R746_MODULE),
                               "r744_report": text_sha(R744_REPORT),
                               "r744_after_the_run_report": text_sha(R744_AFTER_REPORT),
                               "r745_report": text_sha(R745_REPORT)}}
    result = json.loads(json.dumps(result, ensure_ascii=False))
    if r727_text is not None:                # R727's report on the new layer: with the two others, after every stop
        OUT_R727.write_text(r727_text, encoding="utf-8", newline="\n")
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(results_text, encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 2 and sys.argv[1] == "--snapshot-before":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        BEFORE.write_text(json.dumps(snapshot_before(sys.argv[2]), ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8", newline="\n")
        print(f"{BEFORE.relative_to(ROOT).as_posix()} written from the reports committed at {sys.argv[2]}")
    else:
        main()
