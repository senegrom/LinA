# R733: R525's entry-ordering tests with a notation-aware parser (registration)

> **Registered before any target is scored.** This document fixes R733's design: the parser and its sensitivity
> variant, the inputs, the controls and gates, the Monte Carlo computation, the outcome labels and their readings, and
> the files the run writes. The script that runs it (`analysis/r733_r525_notation_retest.py`) implements this document;
> where they differ, this document governs. It is committed before the script and is not edited after that commit
> (the round's test pins its text).
>
> Not computed: any R525 pool, statistic or label under `L` or `LB` on R731's or R732's layer; the registered
> 1,000,000-shuffle stream there under any parser; A1, and A2 on R731's layer (A2's baseline half ran at 1,000
> shuffles in the synthetic pipeline, below). Already seen: the original parser's own stream on both layers (R712,
> R732), R732's 100,000-shuffle stream for H2 and H4, and a census of the three layers' notation (all listed below).

## Why

R732's adoption (394ce85) found that R712's C22 fails on R732's layer. C22 is R525's entry-ordering claim: no
within-tablet entry sort; quantity sort rejected; commodity grouping supported. R712 evaluates it on R525's four
labels, which are H1 REJECTED, H2 SUPPORTED, H3 UNDETERMINED and H4 UNDETERMINED as committed. On R732's layer H2 is
UNDETERMINED and H4 REJECTED, so C22 FAILS and R714 lists R525 as qualified.

R732's post-hoc decomposition (`analysis/r732_current_corpus_adoption_results.txt`, DECOMPOSITION;
`reports/r732/current_corpus_adoption.json`, `sources_of_moves.decomposition.r712.C22`) traced the failure to R732's
notation meeting R525's parser:
- R525 marks a line damaged only when one of its tokens holds the lacuna glyph U+1076B. Step G4 joined HT 128b's bare
  lacuna token into `RU-[?]-[?]`, so R525 counts a line that still has two lost signs, and the tablet enters H2 and H4
  as an interleaved GRA VIR GRA. TY 3a .8 is the same case.
- HT 38's sheep sign, corrected from CAP (goat), is written QI. R525's commodity lexicon does not name QI; it lists
  OVIS, which no layer writes. The token therefore drops out of the commodity tests instead of moving from CAP to OVIS.
- R525 draws every p from one seeded stream of 20,000 shuffles per test (50,000 for H3's roster null), and several
  calls sit within 2 Monte Carlo SE of its lines.

The user's decision of 2026-10-23, recorded with R732's local inputs (`LINA_R732_INPUTS`,
`S_synthesis/user_decisions_2026-10-23.json`), verbatim: "Re-test R525 with a notation-aware parser: a new registered
round that reruns R525's tests with a damage test that reads [?] and a lexicon that names QI, on both layers (R731's
and R732's). Register before running."

## What the run can still decide

Lines are numbered as R525 splits a record's token list, from 1 (R732's convention), not as the editions number them.

Determined before registration from line features alone (the census below; no pool, mean or p):
- Under `L`, the only lines with a commodity whose inputs to H2 and H4 differ between R731's and R732's layers are:
  - HT 38 .5 and KH Wc 2063 .1, where CAP is written QI and `L` reads OVIS. HT 38's change renames one commodity
    inside one record (CAP TELA TELA becomes OVIS TELA TELA), so neither its grouping index nor its
    personnel/commodity sequence changes. KH Wc 2063 is a one-line roundel and enters neither test.
  - HT 62+73 .1 (`]SA-RA 𐄁 TE 𐄁 VIN` becomes `[?]-[?]-SA-RA 𐄁 TE 𐄁 VIN`), which `L` reads as damaged on R732's layer
    only. HT 62+73 has no H2 index on either layer (its commodity lines hold VIN, GRA and VIR, each once), and no H4
    index under `L` on either, because its .2 (`[?]-NA GRA 15 ¹⁄₄`) is damaged on both.
- Every record that R525 analyses on both layers has the same entry lines there, and the records come in the same
  order. KH Wc 2123, analysed only on R731's layer (R732 removes its erased text), holds no commodity, numeral or
  total.
- Under `LB` the same holds without HT 62+73 .1, which `LB` reads as damaged on both layers.

So under either arm H2's and H4's tablets and sequences are the same on both layers, and the fresh stream, with the
same seeds, gives identical H2 and H4 results there. The other inputs that differ between the layers:
- H1: 10 lines in 7 records under `L`, 9 in 6 under `LB`. They are the six lost signs that G4 adds where both editions
  print one (HT 6b .3, HT 49a .12, TY 2 .3, .9, .10 and .11); HT 115b .6 (`A-I[ 1` becomes `A-I-[?]-[?] 1`; under
  `L` only); and three numerals that G4 corrects (HT 10a .7, 14 to 10; HT 17 .1, 37 to 38; ZA 22 .6, 6 to 7).
- H3: no parser changes its inputs (G8), but three lines' names differ between the layers under every parser: HT 6b .3
  (MA-RI-RE-I becomes MA-RI-[?]-I, which R525 no longer reads as a name), TY 2 .5 (PA-DA-RU becomes PA-DA-RU-JU-KI)
  and TY 2 .6 (RI-JU, new).
- The hoisted control, which has no label: 12 lines under `L`, 9 under `LB`.

**R732's move in H2 and H4 therefore cannot survive either arm.** That half of the question needs no run: once the
notation is read, R732's corrections do not reach H2 or H4. What the run decides is `L`'s level, that is whether
R525's committed calls hold on the current corpus once its parser reads the lost-sign notation and names QI. For H2
and H4 that is one computation for both layers, not a replication; H1 is computed on each layer; H3 is as under the
original parser. Gate G9 asserts these facts in the run.

## Inputs (pinned; the run stops on a mismatch)

| Name | Path at revision | Git blob | sha256 |
|---|---|---|---|
| `baseline` | `data/lineara.xyz/inscriptions.json` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `6ff14f80409d03216b77dcb6d54a6f2a35443fe7` | `630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4` |
| `r731` | `data/corpus_current/linear_a_current.json` at `55d2e7aadc95d5d75a6c5b49ec36041aef476e45` | `1c8002192f8fdbe10cbd2adf063c23b02ef76265` | `6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e` |
| `r732` | `data/corpus_current/linear_a_current.json` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `2d2cbf13d0bd91df8ac60a8b922cdd8d14fa0dc4` | `1300f4e619e7641e101a1ccbb578af4feb2131905d723e78b095a5b9b29b5232` |
| `r525` | `analysis/r525_entry_ordering_conventions.py` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `80f41c81745a980dddbc9f5dbde04eafc2e558b6` | `a787ada75a8969cd574eff2d1f449f30311784d6d7c60afa288acc8cfa452738` |
| `r525_results` | `analysis/r525_entry_ordering_conventions_results.txt` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `10c234ec2867e9d37a6abdf29282e08c9069d227` | `2b2c35b4043ee151e871544cbb56e96e4b64bc4f4a3bd2e1bcba6a3058883aad` |
| `r712` | `analysis/r712_synopsis_recheck.py` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `919cb1ec01228f5cb7cb3755b30f2446f0223ed1` | `2ab93b7b433f3b79e37f92135ccce7c834f8559d3eaad2806da6b509b01be7bd` |
| `r712_on_r731` | `reports/r712/synopsis_recheck.json` at `55d2e7aadc95d5d75a6c5b49ec36041aef476e45` | `6c07525d641c83d6c157b64354d137abf9f3272e` | `e4a30f4dce41a37bcea8f2184c954a2365424a6af98d1245250cd6a5cf75e8bb` |
| `r712_on_r732` | `reports/r712/synopsis_recheck.json` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `40204d319aae729a483e50e8941844c0216fe586` | `977a1c8ab06c01531bbae145d9da0ff0ca6a367c3936be97f58c6d060054f69c` |
| `r732_adoption` | `reports/r732/current_corpus_adoption.json` at `394ce8551dee35e3e0b9690046a9f9da783bba34` | `1bcb09e22eb30c976df8d934069655d6d0aea9e7` | `dc20606c1cc1a8c2db656462461a55b7f672b617ee8e365caa4c06d18cf0b08a` |

How they are read:
- Every pinned file is read from the object database by its blob (`git cat-file blob`). The run checks its sha256,
  and that the blob is the one at the pinned path and revision (`git rev-parse <revision>:<path>`). It reads nothing
  from the working tree, so a later edit of R525's or R712's files (R712's script has been edited by R714 and R732),
  a path cleanup of R525's archive script (it names a machine path), or a later change to the current corpus does not
  move R733's inputs. The next data round plans one such change: emptying KH 79's token lists, by the user's decision
  of 2026-10-23.
- The baseline's blob is the same at 55d2e7a. The `.py` and `_results.txt` blobs are LF, so their sha256 is also the
  LF text sha256 that earlier rounds pin.
- R525's and R712's modules are executed from their blobs under fixed module names registered in `sys.modules`, with
  `__file__` set to their repository paths (R712 reads its ROOT from it). R525's `DATA` and `OUT_PATH` are set before
  each run, and its committed results file is never written (asserted).
- R710's `build(with_r732=False)` rebuilds R731's layer byte for byte; R733 reads the blob instead.
- R712's two reports and R732's report supply the values G6 and G7 compare with (below).

## The parser

R525's module, executed from its blob, has two of its functions wrapped:
- `build_entries`: after R525 builds a line, its damage flag is recomputed by the parser's rule (R525's own U+1076B
  flag is kept).
- `commodity_base`: a token that is exactly `QI` after R525's `norm` and `strip` is answered first, as `OVIS`.

`main()` and every helper look both names up in the module (`tok_type`, `classifier_base` and `is_pn` call
`commodity_base`; `main()` calls `build_entries`), so they use the wrapped versions. Nothing else changes: the seed,
the shuffle counts and the order of the tests; the pools and the statistics (monotonicity, grouping index, Kendall
tau); the labels and their thresholds; the report writer.

**`L` decides R733's verdict**: it is the decision's parser, a damage test that reads `[?]` and a lexicon that names
QI. **`LB` is a registered sensitivity with no weight in the verdict.** The original parser runs beside both.

| Parser | A line is damaged when one of its tokens… | Lexicon | Role |
|---|---|---|---|
| `original` | holds U+1076B (R525 as committed) | R525's | reference |
| `L` | holds U+1076B, or holds no `+` and holds `[?]` | R525's, and `QI` = `OVIS` | the verdict |
| `LB` | is damaged under `L`, or holds no `+` and holds `[` or `]` outside a `[?]` | as `L` | sensitivity |

A damaged line is skipped, as before, from H1 (the quantities), H2 (the literal commodity sequence), the hoisted
control (without resetting its header) and H4. H3 (the roster) and the grain-lead count do not read the flag. They
change only through the lexicon, and H3 not at all: QI is not name-shaped either way.

### (a) The damage test: which token forms count, and why

- **U+1076B anywhere in a token**: damaged under every parser, as R525 reads it. The baseline writes 552 bare lacuna
  tokens and 31 tokens with an attached lacuna (R731's layer 554 and 31, R732's 543 and 30).
- **`[?]` in a token without `+`**: damaged under `L` and `LB`. The layer's README (`data/corpus_current/README.md`,
  damage conventions) defines `[?]` as "an illegible or lost sign inside or beside a word", and since R732 "a lacuna
  token that is only a bracket of a lost sign is no token (its glyph joins the `[?]` token)". No token without `+`
  holds `[?]` on the baseline, so the rule has no input there; R731's layer writes 75 such tokens and R732's 86. Where
  the lines that `L` adds come from, by the state of the aligned baseline line (an aligned line is one in a record
  that R525 analyses on the baseline and on the layer with the same entry lines):

  | Lines `L` flags and the original parser does not | R731's layer | R732's layer |
  |---|---|---|
  | all | 37 (4 with a commodity, 27 with a numeral) | 52 (7, 38) |
  | R525 flags the baseline line (a bare lacuna token, joined into `[?]` by R732's Q1 rule) | 0 | 3: HT 128b .3, KN 22c .1, TY 3a .8 |
  | the baseline's glyph field holds the lacuna, and the baseline writes the lost sign as a divider (steps A and G3) | 29 (4 with a commodity) | 29 (4) |
  | the baseline's glyph field holds the lacuna, no divider involved | 3: KH 94 .4, PE 2 .3, TY 2 .1 | 7: the same, HT 49a .6, HT 62+73 .1, HT 115b .6, TY 2 .9 |
  | no lacuna in either field; a divider that G3 reads as a lost sign | 1: HT 29 .2 | 1: HT 29 .2 |
  | no lacuna in either field; a lost sign G4 counts from the editions | 0 | 5: HT 6b .3, HT 49a .12, TY 2 .3, .10, .11 |
  | in a record the baseline run does not analyse, or whose entry lines differ | 4: ZA 4a .4, .8, ZA 9 .7, ZA Wc 2 .1 | 7: the same, HT 95b .3, ZA 9 .6, ZA 22 .5 |

  The four commodity lines that `L` adds on both layers are HT 62+73 .2, HT 68 .1, KH 7a .10 and KH 11 .1, all lines
  where the baseline writes the lost sign as a divider. In each, the `[?]` sits in the name and the commodity (and, on
  HT 62+73 .2, KH 7a .10 and KH 11 .1, the quantity) is legible: R525's rule removes a line with any damaged token.
- **`[?]`, `[ ]` and edge brackets inside a `+` token**: not damage, under every parser. The baseline writes 67 `[?]`,
  12 `[ ]` and 6 edge brackets inside complex signs (`VIR+[?]` 31 times, `HIDE+[?]` 9, `QA2+[?]+PU` and its variants
  19, `*304+[ ]`, `*401+[ ]`, `]TU+RO`, `TE+RO[` …) as parts of sign labels, and R525 reads them as commodities or
  signs, never as damage. `VIR+[?]` is H4's personnel entry: reading it as damage would take, for example, HT 94a's
  `KA-PA VIR+[?] 62` out of H4's sequence on the baseline. The README reads `+[ ]` as an element the editions print as
  lost and `+[?]+` as an unread element, and R732-04's edge-mark rule excludes `+` tokens for the same reason. So
  R730's `NE+KI+[ ]` (TY 3a) and `QA+[?]+PU` (KH 94) are read as R525 reads `*304+[ ]` and `QA2+[?]+PU` on the
  baseline. The current layers write 67, 13 and 6.
- **Breaks and restoration edges** in a token without `+`: `]` at the start, `[` at the end, `[` or `]` inside a word,
  `[-]`. None occurs on the baseline; R731's layer writes 600 such tokens and R732's 610.
  - **Under `L`: not damage.** These marks make explicit damage that the baseline records only in its glyph field,
    which R525 never reads (R709's hidden damage). Step H writes them for syllabic tokens only; numerals and logograms
    keep their damage in the glyph field (README).
  - **Under `LB`: damage**, the README's rule "A token with any of `[`, `]` or `?` is not a clean word". No token on
    any layer holds `?` outside `[?]` except the bare `?`, so the predicate leaves `?` out without changing anything.
- **A bare `?`**: punctuation, as R525 reads it (its `PUNCT`). Every layer writes 4.

The README's damage forms, as the two predicates read them (unit checks):

| Token | `[?]` rule (`L`) | break rule (`LB` adds) | damaged under `L` / `LB` |
|---|---|---|---|
| `RU-[?]-[?]` | yes | no | yes / yes |
| `]NE-[?]-KI` | yes | yes | yes / yes |
| `[?]` | yes | no | yes / yes |
| `JA-SA-SA-RA[-ME`, `]SI[`, `DI-DI-KO-RA-ME[-]TA₂` | no | yes | no / yes |
| `NE+KI+[ ]`, `QA+[?]+PU`, `*304+[ ]`, `]TU+RO` | no | no | no / no |
| `?` | no | no | no / no |
| a bare U+1076B token | no | no | yes / yes (R525's own flag) |

**Why `LB` is reported, and why it does not decide.** `L` has a known asymmetry. Three of R731's breaks are rewritten
by G4 as lost signs counted from the editions, which `L` reads as intact on R731's layer and as damaged on R732's: HT
49a .6 (`SU-KI[` becomes `SU-[?]`), HT 62+73 .1 (above) and HT 115b .6 (`A-I[ 1` becomes `A-I-[?]-[?] 1`). G4 also
transliterates KH 79 .2's glyph token as `]PA-DA[`, which `L` reads the other way round. `LB` reads both notations as
damage: under `LB` every R731 → R732 change of a damage flag on a line that R525's tests can read is a correction of
content, and `LB` carries all 44 of the baseline's aligned damage flags onto R732's layer (the original parser carries
40, `L` 43). The one other change under `LB`, TY 2 .6 (`*309-RI-JU[` becomes `RI-JU *309`), follows from the logogram
convention, because G4's split leaves the lacuna on the logogram; the line has no numeral or commodity, so its flag
enters no test. But the asymmetry has no input to H2 or H4 (G9), and everything `LB` adds beyond `L` is damage the
baseline keeps only in its glyph field:

| Lines `LB` flags and `L` does not | R731's layer | R732's layer |
|---|---|---|
| all | 464 (39 with a commodity, 179 with a numeral) | 461 (38, 178) |
| aligned with a baseline line whose glyph field holds the lacuna | 390 | 386 |
| R525 flags the baseline line | 0 | 1: KH 79 .2 |
| in a record the baseline run does not analyse, or whose entry lines differ | 74 | 74 |

Reading that damage means reading the glyph field's damage, which would change R525's results on the baseline too:
892 of the baseline's 2,909 entry lines hold a lacuna in the glyph field only (226 with a commodity, 546 with a
numeral). No control calibrates it (PC1 has no input for it, PC2's S_B two synthetic breaks), and the user's decision
names `[?]`. `LB`'s label is therefore printed beside the verdict with a fixed reading and no weight.

### (b) The lexicon

**One addition: the token `QI` is the commodity `OVIS`.** `OVIS` is R525's own label for the sheep (COMMODITY_HEADS).
The token is matched exactly, after R525's `norm` and `strip`; making QI a commodity head instead would read every
QI-initial word as a sheep. `QI+SI` (ZA 9), `GRA+QIf` and `OLE+QIf` are `+` tokens and keep R525's reading. The
evidence for the reading:
- Every standalone QI is glossed "sheep": by the site at KH Wc 2102 and PH Wc 44 (every layer), and since R732,
  following them, at HT 38, KH Wc 2063 and THE Zb 13 (where R732 sets QI apart from VIN+TE; not an administrative
  record).
- R732-02 rewrote HT 38's and KH Wc 2063's CAP (goat) as QI, following GORILA V 176–178 and Younger.

Tokens on R525's entry lines:

| Layer | QI | Records | CAP | OVIS |
|---|---|---|---|---|
| baseline | 2 | the one-line roundels KH Wc 2102 and PH Wc 44 | 3 | 0 |
| R731's layer | 2 | the same | 3 | 0 |
| R732's layer | 4 | HT 38, KH Wc 2063, KH Wc 2102, PH Wc 44 | 1 | 0 |

**Not added**: the sex-marked logograms `*21F`, `*21M` (ewe, ram), `*22F`, `*22M` (she-goat, he-goat) and `*23M`
(bull). Every layer writes them, the baseline included (4, 8, 7, 2 and 7 tokens on its entry lines), and R525 reads
them as OTH there. Naming them would change R525's results on the baseline, and so its test, not its reading of a
notation. R732's corrections among them (`*22F` to `*21F` and others) leave R525's reading at OTH.

### (c) What R525 reads differently on the current layers, under every parser (disclosed, not changed)

These are R525's readings of the current layers' corrections and notation. They are the same on R731's and R732's
layers except HT 38 and KH Wc 2063 (QI) and the names a joined `[?]` hides from H3 (22 and 29; of these only
HT 6b .3's MA-RI-[?]-I changes H3's input between the layers), and the same under `original` and `L` (under `LB` the
bracketed lines are damaged instead). Apart from HT 6b .3 they therefore cannot move the comparison between the
layers. They are part of every current-layer label, the original parser's HOLDS on R731's layer included.
- **Complex signs written with `+`.** R525 reads the baseline's hyphenated `SA-VIN` (HT 114b .1, a numeral line),
  `SI-CYP` (KH 11 .13) and `TA₂-CYP` (KH 60 .3) as words (OTH; its docstring calls SA-VIN a name or lexeme, "NOT
  commodity entries"), and R730's `SA+VIN`, `SI+CYP` and `TA2+CYP` as VIN and CYP through its segment fallback for
  logogram compounds. G2 also sets HT 130 .8's `SI-CYP` apart as `SI` and `CYP`, and splits HT 28a .10's
  `VIR+KA-VIN` into `VIR+KA` and `VIN` (a second commodity on a VIR line). Records that R525 analyses only on the
  current layers read the same way: ZA 15a `SA+VIN` and `ME+VIN`, ZA 11b `I+OLIV`, ZA 11a `QE+GRA+PA`. So, for
  example, KH 11's H2 sequence gains a CYP on both current layers. This follows R730's identification of these tokens
  as complex signs. R733 does not change it: it is R525's reading of a correction, not of a notation.
- **Step H's brackets on words R525 types by exact spelling.** A bracketed total, SA-RA₂ or curated name is OTH for
  R525: 10 totals (`]KU-RO`, `KU-RO[`, `]KI-RO`, `KI-RO[` …; 6 on lines with a numeral), one `]SA-RA₂` (HT 125a .6,
  `]SA-RA₂ GRA 2`), 13 curated names, and 211 other name-shaped words of two or more syllabic signs. The counts are the
  same on both current layers and zero on the baseline. Under `original` and `L` the six total lines with a numeral,
  none of which holds a commodity, enter H1 as content entries, and so does HT 125a .6, which R525 skips from H1 as a
  SA-RA₂ line when it is unbracketed. Under `LB` all seven are damaged and skipped. Step H's brackets also hide a
  commodity from R525 at PH 16a .3 (`]*358-NI[`) and ARKH 4a .2 (`]NI-TA[`), which it read as NI on the baseline.
- **A joined `[?]` hides a word from H3's names**: 22 name-shaped words on R731's layer and 29 on R732's, and the
  curated A-DU at TY 3a .8 (`A-DU-[?]`, `A-DU-[?]-[?]`). They are not in the bracketed count.
- **Records.** R525 analyses 43 records on the current layers that its baseline run does not (the 42 Zakros tablets
  whose support class M corrects, and KN Wc 43), and drops 5 (HT 86b, HT W 231d, HT W 231e, HT W 231f, MA 4b; on
  R732's layer also KH Wc 2123). Twelve records have other entry lines on the baseline than on the current layers (HT
  33, HT 36, HT 95b, HT 115a, HT 123+124b, HT 127b, KH 8, KH 85, KH 91, ZA Wc 2, ARKH 1b, ARKH 3a).
- **KH 79** duplicates KH 79+89 and stands on both layers as R731 and R732 left it. R733 reads both layers by blob,
  so the planned emptying of its token lists does not touch R733. Its .2 is one of `L`'s asymmetric lines but holds no
  commodity or numeral.

Reading words through their brackets, naming the sex-marked logograms or undoing the `+` readings would change
R525's tests beyond the decision (and, for the logograms, on the baseline). R733 does none of these.

## Controls and gates

The run executes its gates in this order and writes no label under an arm unless each passes. Gates 1 to 6 were
computed before registration (below); the registered script runs them again, unchanged.

1. **G1, pins.** Every pinned file matches its blob and sha256, and the blob is the one at the pinned path and
   revision. The committed reports that G6 and G7 read hold the labels and the design quoted below (R712's rows
   HOLDS and FAILS, R732's 100,000 shuffles and seeds).
2. **R712's evaluate.** R712's own `evaluate`, executed from its blob, agrees with R733's status function on R525's
   committed labels (HOLDS) and on R712's labels for R732's layer (FAILS).
3. **Unit checks.** The label, on-the-line, status, label-table, verdict and R731-question rules on fabricated
   values; the two damage predicates on the README's forms (above); and this document's Registered constants and
   Inputs tables against the script's constants and pins.
4. **PC1, reproduction on the baseline (a regression gate).** R525's `main()` with each of the three parsers on the
   baseline reproduces R525's committed results file line for line, the corpus line excepted (the committed file
   names a machine path, so it is byte-identical only in a checkout at that path). The arms' pools equal the
   original's on every test: H1, H2, the hoisted control, H4, H3's pairs, the administrative tablets and the
   grain-lead counts. The parsers' only input on the baseline is the lexicon's, two QI tokens on one-line roundels
   (KH Wc 2102 .1, PH Wc 44 .1) read as OVIS. No token without `+` holds `[?]`, `[` or `]`, so PC1 has no input for
   the damage rules and cannot show that they read the notation. PC2 does that.
5. **PC2, the positive control: synthetic re-notations of the baseline.** Their content is the baseline's, so a
   parser that reads the notation must return R525's committed results, and the original parser, which does not, must
   not.
   - **S_L (lost signs).** On every line that R525 builds into an entry with content, each bare lacuna token becomes
     a separate `[?]` token (16 lines; R732 joins such a token into its word, as in `RU-[?]-[?]`, and S_L does not),
     and each standalone CAP becomes QI (3 tokens: HT 38, HT Wc 3014, KH Wc 2063; R732 left HT Wc 3014 as CAP).
     `L` and `LB` must reproduce the committed file, with OVIS printed where it prints CAP (the committed file prints
     no OVIS; asserted).
   - **S_B (breaks).** Each bare lacuna token beside a word without `+` that R525 types OTH, and still types OTH with
     the bracket, becomes a break on that word: the nearest such word before it takes `[` at its end, otherwise the
     nearest after it takes `]` at its start, and the token goes. That writes HT 128b .3 `RU[` and KN 22c .1 `]NA`.
     CAP becomes QI as in S_L. `LB` must reproduce the committed file. `L`'s result is reported; it shows that `L` does
     not read breaks and is not a gate for `L`.
   - **Power.** On S_L and on S_B, C22 as R712 evaluates the original parser's printed labels must be FAILS.
   - **Computed before registration.** `L` and `LB` on S_L, and `LB` on S_B, reproduce every line. The original parser
     on S_L gives H1 REJECTED (179 tablets, p 0.00365), H2 UNDETERMINED (41 tablets, G 0.6531, p 0.01235) and H4
     REJECTED (15 tablets, G 0.7733, p 0.13274): C22 FAILS. On S_B it gives H2 UNDETERMINED (p 0.01345) and H4
     REJECTED (p 0.13314): FAILS. `L` on S_B gives H2 UNDETERMINED (42 tablets, p 0.01210) and H4 REJECTED (p
     0.13354). So on the baseline, where only the notation changes, writing the bare lacunae of 16 entry lines as
     `[?]` tokens (S_L), or HT 128b .3's and KN 22c .1's as breaks (S_B), together with its three CAP as QI, is enough
     for R525's committed code to print R712's failure pattern (own stream, 20,000 shuffles). Neither layer isolates
     HT 128b .3 and HT 38. On R731's layer, R732's add-one layer for HT 128b alone already gives it (fresh stream: H2
     p 0.01811, H4 p 0.142409).
   - **Scope.** PC2 validates reading `[?]` where it replaces a bare lacuna token that R525 read as damage: on R732's
     layer the six Q1 joins, on R731's layer none. It calibrates none of `L`'s other lines: on R731's layer all 37 (29
     where the baseline writes the lost sign as a divider, 3 where it keeps it only in the glyph field, HT 29 .2, and
     4 in records the baseline run does not analyse or splits differently); on R732's layer 46 of 52 (the same 37;
     HT 49a .6, HT 62+73 .1, HT 115b .6 and TY 2 .9, where G4 writes a lost sign whose lacuna the baseline keeps in
     its glyph field; and the five lost signs G4 counts from the editions where neither baseline field holds a
     lacuna). Nor does it calibrate `LB`'s breaks. On those lines the arms read damage that R525 never read on any
     layer.
6. **ENGINE.** The fresh-stream engine (R525's own `perm_pvalue_mean` with the module's `random` replaced, and R525's
   H3 null replicated line for line), run on the baseline's pools with one `Random(525)` in R525's order and at its
   shuffle counts, reproduces every committed number and label: H1 178, 0.7349, 0.6988, 0.0108, 0.00065; H2 41,
   0.6773, 0.5347, 0.0552, 0.00355; the hoisted control 60, 0.8598, 0.5523; H4 14, 0.8286, 0.6886, 0.0734, 0.02240;
   H3 6, −0.1667, +0.0003, 0.73073.

In the registered run only (they read the targets, with the original parser or on the pools):

7. **G6.** The original parser's own-stream runs on R731's and R732's layers reproduce R712's committed C22 labels and
   R732's recorded H2 and H4 quantities. The labels are read from `reports/r712/synopsis_recheck.json` at each
   revision (row C22, `current`; the report's `input_hashes.current` must equal the layer's sha256): REJECTED,
   SUPPORTED, UNDETERMINED, UNDETERMINED on R731's layer; REJECTED, UNDETERMINED, UNDETERMINED, REJECTED on R732's.
   The quantities are read from `reports/r732/current_corpus_adoption.json`,
   `sources_of_moves.decomposition.r712.C22.states`, `pre_r732` and `current` (tablets, mean G, null G, p, effect,
   perfect tablets for H2 and H4, and the four labels), and compared as R525 prints them.
8. **G7.** R732's fresh stream (100,000 shuffles; seeds H2 7320002, H4 7320004), replayed with the original parser,
   reproduces R732's values (`…C22.fresh_stream.states`, `pre_r732` and `current`, `H2.p` and `H4.p`), compared as
   `round(p, 6)`: 0.00762 and 0.02816 on R731's layer, 0.02336 and 0.142409 on R732's.
9. **G8.** On each layer, H3's pairs and taus are identical under the three parsers. This is checked on the pools,
   before any statistic under an arm; the identical fresh results are then asserted too.
10. **G9.** On the pools, before any statistic under an arm: under `L` and under `LB`, H2's pools on R731's and R732's
    layers are equal tablet by tablet up to a renaming of commodities, and the only tablet whose literal sequence
    differs is HT 38; H4's pools are equal; the records whose H1 quantities differ are among those listed above (7
    under `L`, 6 under `LB`). After the fresh stream, the arm's H2 and H4 results must be identical on the two
    layers. A failure under `L` stops the run; a failure under `LB` only withholds `LB`'s label (printed as `not
    computed (G9)`), since `LB` has no weight.

A failure of PC1, PC2 or ENGINE gives CONTROL_FAILS: no arm is read, and the parser specification is revised in a new
registration. A failure of G1, R712's evaluate, the unit checks, G6, G7, G8 or G9 (under `L`) gives RUN_STOPPED (with
the gate): the run's inputs, machinery or census are not the registered ones (for G9, the census was wrong). Either way
the results file records the gate and the mismatch, and states that no label under an arm was computed. Because no
such label exists after a RUN_STOPPED, the run may be repeated once the cause is fixed; the stopped run's results
file is kept, and the fix is listed in the run commit as post-registration.

## Monte Carlo

**R525's own stream (comparability).** `main()` runs unchanged: `random.seed(525)` as at its import, then H1, H2, the
hoisted control and H4 at 20,000 shuffles each and H3's roster null at 50,000, in that order, from one stream. Each
run uses a fresh interpreter under `PYTHONHASHSEED=0` (R525 iterates no set inside a random draw; R712's sandbox uses
the same setting). There are 16 runs: the baseline (PC1), S_L and S_B (PC2), R731's and R732's layers, each under the
three parsers, and A1. Their printed labels give C22 "as R712 evaluates it", R712's evaluate on R525's printed labels
against its committed ones.
- Under an arm, H2's and H4's tablets are the same on both layers (G9), but H1's pool, drawn first from the same
  stream, is not. So the own stream's H2 and H4 values can differ between the layers by stream position alone, as in
  the decomposition's ZA 22 revert. Such differences are reported as stream-position effects, and the own-stream
  status is not read for the comparison between the layers.
- Where an own-stream call differs from the fresh-stream call, the fresh call is the registered one, and the
  difference is reported.

**The registered fresh stream (decides every call).** For each test a separate `random.Random(seed)`: H1 7330001, H2
7330002, the hoisted control 7330003, H4 7330004, H3 7330005.
- 1,000,000 shuffles per test, with the same seeds on every layer and for every parser.
- The pools are built with R525's own functions under the parser.
- The statistics are R525's own `perm_pvalue_mean` and R525's H3 loop, validated by ENGINE.
- An estimate therefore depends neither on the tablets of R525's earlier tests nor on the stream position they leave.
- States: the baseline once (the three parsers' pools are identical there; asserted); R731's and R732's layers under
  `original`, `L` and `LB`; and A1. Each takes about 22 minutes at the lowest priority on an otherwise idle machine
  (the baseline took 1,306 s: 924 for H1, 129 for H2, 203 for the hoisted control, 35 for H4 and 14 for H3).

**R732's stream.** H2 and H4 at 100,000 shuffles, seeds 7320002 and 7320004, under every parser on both layers. The
original parser's values are G7; the arms' values are reported, comparable one for one with the decomposition's revert
layers.

**On the line.** A call is on the line when R525's rule gives more than one label over p ± 2 SE_p, with SE_p =
√(p(1−p)/nperm), and, for H1, H2 and H4, over the effect ± 2 SE_e, with SE_e = the null SD / √nperm. R525's rule:
- H1, H2 and H4 need at least 8 tablets: SUPPORTED if p < 0.01 and effect ≥ 0.10; REJECTED if p ≥ 0.05 or |effect| <
  0.05; UNDETERMINED otherwise.
- H3: UNDETERMINED below 8 pairs; SUPPORTED if p < 0.01 and the mean tau > 0.2; REJECTED if p ≥ 0.05; UNDETERMINED
  otherwise. Its on-the-line test uses p only.

How calls are printed and combined:
- Every call is printed with its tablets (or pairs) and the branch of the rule that gives its point label, for example
  `UNDETERMINED (n 7 < 8)`, `UNDETERMINED (0.01 <= p < 0.05)`, `REJECTED (|effect| < 0.05)`.
- An on-the-line call is printed with every label it takes, for example `SUPPORTED/UNDETERMINED`.
- C22's status on a layer is the set of R712's statuses over every combination of the four calls' labels: one status
  is decided, two are UNDECIDED.
- There is no escalation beyond 1,000,000 shuffles. At that size the band is ±0.0002 around 0.01 and ±0.00044 around
  0.05. At R732's 100,000 shuffles (2 SE about 0.00063 near 0.01), four of the decomposition's fresh-stream states
  were on the line for H2: HT 128b reverted (p 0.01022, SE 0.00032), and HT 38 added, R732-11 reverted and HT 128b +
  TY 3a reverted (p 0.00991 each).
- The hoisted control has no label, as in R525; its numbers are printed.

## Outcome labels (fixed now)

### Per layer and parser

R525's four fresh-stream calls, each with its branch and n, and C22's status as R712 evaluates it: HOLDS when the four
labels are H1 REJECTED, H2 SUPPORTED, H3 UNDETERMINED and H4 UNDETERMINED; FAILS when they differ, decided; UNDECIDED
otherwise. The own stream's labels and status, the hoisted control and the grain-lead counts are reported beside them;
by R525's design the last two enter no label.

### `L`'s label (the verdict) and `LB`'s (the sensitivity)

From C22's fresh-stream status under the parser on R731's layer (S731) and on R732's layer (S732):

| Label | Condition |
|---|---|
| NOTATION_ARTEFACT | S731 = HOLDS and S732 = HOLDS |
| FAILS_UNDER_NOTATION | S731 = FAILS and S732 = FAILS |
| MOVED_BY_CORRECTIONS | S731 and S732 decided and different (by G9 only through H1 or H3; the direction is printed) |
| UNDECIDED | S731 or S732 is UNDECIDED |

### R733's verdict

| Verdict | Condition |
|---|---|
| CONTROL_FAILS | PC1, PC2 or ENGINE fails |
| RUN_STOPPED (gate) | G1, R712's evaluate, the unit checks, G6, G7, G8 or G9 under `L` fails |
| `L`'s label | otherwise |

Printed with the verdict, with no weight in it:
- `LB (sensitivity, no weight in the verdict): <label>; L and LB agree` (or `differ`; the labels are compared as
  printed, MOVED_BY_CORRECTIONS with its direction; `not compared` when G9 withholds `LB`'s label, which is then
  printed as `not computed (G9)`).
- `original parser (registered stream): R731 <S731>, R732 <S732>`, C22's fresh-stream statuses under the original
  parser, which has no label.
- `ORIGINAL_NOT_REPLICATED`, when the original parser's fresh-stream status is not HOLDS on R731's layer and FAILS on
  R732's (R712's rows came from R525's one stream).
- The R731 question for each arm, from the arm's fresh-stream calls on R731's layer against the original parser's:
  R731_MOVED if some call is decided under both and differs; R731_UNMOVED if every call is decided under both and none
  differs; R731_UNDECIDED otherwise.
- A1 and A2.

### Reported analyses (no weight in any label; computed on the targets in the registered run only)

- **A1, the baseline with `L`'s damage.** The baseline with every line that `L` flags on R731's layer and the original
  parser does not, in records whose entry lines align with the baseline's, flagged as damaged: 33 lines (29 where the
  baseline writes the lost sign as a divider, 3 where it keeps it only in the glyph field, and HT 29 .2). It is read
  with `L` (whose own damage rule has no input on the baseline; its lexicon reads the two roundels' QI as OVIS) on the
  registered fresh stream and on R525's own stream. Its C22 status says whether `L`'s level on the current corpus
  belongs to the baseline's own content once its hidden damage at those lines is read, or needs the current layers'
  other content too. A1 is computed only in the registered run because it would preview `L`'s level.
- **A2, fragility.** For H2 and H4, the number of single-tablet removals that change the call (fresh seeds 7330002 and
  7330004, the same for every removal; 100,000 shuffles; calls with the rule above), on the baseline under the
  original parser and under `L` on R731's layer (the same pools as on R732's, by G9). It counts the single tablets
  each call turns on, the same way for HOLDS and FAILS.

## Readings (printed with the verdict)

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

**MOVED_BY_CORRECTIONS.**
- *What it means*: under `L`, C22's status differs between R731's and R732's layers, both decided. By G9 this can come
  only from H1 or H3. H1's inputs differ at the lost signs G4 adds where both editions print one (HT 6b .3, HT 49a .12,
  TY 2 .3, .9, .10 and .11), at HT 115b .6 (a break that G4 rewrites as two lost signs) and at three numerals G4
  corrects (HT 10a .7, HT 17 .1, ZA 22 .6); H3's names differ at HT 6b .3 and TY 2 .5–.6, under every parser. The
  direction is printed: if C22 holds on R731's layer and fails on R732's, R714's downgrade rests on these corrections;
  if the reverse, they restore the committed calls.
- *What it does not mean*: that the corrections are wrong, or that the absence of entry ordering is shown. The calls
  that move are R525's calls near its own lines.

**UNDECIDED.** A status that would decide the label sits within 2 Monte Carlo SE of R525's thresholds at 1,000,000
shuffles. R525's C22 is then on its lines on the current corpus with the notation read, and neither label is evidence
(R699's precedent).

**CONTROL_FAILS.** A control failed, so the parser does not do what this registration says; no arm is read.

**RUN_STOPPED.** The inputs, the machinery or the census are not the registered ones; no arm is read.

**`LB` (sensitivity).** `LB` reads 464 lines more than `L` on R731's layer and 461 on R732's. Every aligned one keeps
its damage on the baseline only in the glyph field (390 and 386; 74 are in records not aligned, and on R732's layer
one, KH 79 .2, is flagged by R525 on the baseline). Its label measures R525 with the glyph field's damage read, a
question this registration does not ask, and no control calibrates it. `L`'s break and lost-sign asymmetry, the
reason for `LB`, has no input to H2 or H4 (G9). When `L` and `LB` differ, the difference is reported, not resolved.

**R731_MOVED (per arm).** The arm moves R525's calls on R731's layer through lines that R525's committed run also
read as intact (for `L`, the 37 lines above). It does not mean that R731's corrections were wrong.

**A HOLDS by starvation.** A HOLDS in which H4 is UNDETERMINED because it has fewer than 8 tablets is printed as such:
that is not the committed reason for H4 (p 0.0224 with 14 tablets). H3's committed UNDETERMINED is itself the n < 8
branch (6 pairs).

**ORIGINAL_NOT_REPLICATED.** R712's rows came from R525's one stream. If the registered stream does not repeat them,
the qualifier says so; the labels above still use the registered stream.

## Already seen (listed because it bears on the expected answer)

**R525's committed results on the baseline** (`analysis/r525_entry_ordering_conventions_results.txt`).
- 1,423 administrative tablets.
- H1: M 0.7349 against 0.6988 (SD 0.0108), p 0.00065, effect +0.0361, 178 tablets: REJECTED.
- H2: G 0.6773 against 0.5347 (SD 0.0552), p 0.00355, effect +0.1426, 41 tablets, 20 perfectly grouped: SUPPORTED.
  Its examples include HT 38 [CAP TELA TELA], G 1.00.
- Hoisted control: 0.8598 against 0.5523, 60 tablets.
- H4: G 0.8286 against 0.6886 (SD 0.0734), p 0.02240, effect +0.1400, 14 tablets, 9 perfectly blocked: UNDETERMINED.
  Its cases include HT 62+73 [CCP] G 1.00, KH 9 [PCCCC] G 1.00 and KH 7a [CCPCPCP] G 0.20, tablets whose commodity
  lines the arms read as damaged on both current layers (`L`: HT 62+73 .2, KH 7a .10; `LB` adds KH 7a .3 and KH 9 .5).
- H3: 6 pairs, tau −0.1667 against +0.0003, p 0.73073: UNDETERMINED (fewer than 8 pairs).
- Grain lead: 75 multi-commodity tablets, 41 with GRA, 28 led by GRA.

**R712's C22 rows (original parser, R525's own stream).** R731's layer (55d2e7a): HOLDS, with the committed labels.
R732's layer (394ce85): FAILS, with H1 REJECTED, H2 UNDETERMINED, H3 UNDETERMINED and H4 REJECTED. The H1 and H3
numbers on those layers are in R712's run cache and were not read for this design.

**R732's decomposition of C22 (original parser), all 15 states.** Every state's H1 is REJECTED and its H3
UNDETERMINED. Own stream at 20,000 shuffles, for H2 and H4: tablets, mean G, null G, p, effect, perfect tablets.

| State | H2 | H4 | Status |
|---|---|---|---|
| before R732 (R731's layer) | 47, 0.6668, 0.5405, 0.0079, +0.1262, 22 | 14, 0.8226, 0.6862, 0.02955, +0.1364, 9 | HOLDS |
| after (R732's layer) | 47, 0.6456, 0.5405, 0.02375, +0.1052, 21 | 15, 0.7678, 0.6856, 0.14594, +0.0821, 9 | FAILS |
| HT 128b reverted | 46, 0.6597, 0.5385, 0.0107, +0.1212, 21 | 14, 0.8226, 0.6861, 0.0298, +0.1366, 9 | FAILS |
| HT 38 reverted | 48, 0.653, 0.5431, 0.0198, +0.11, 22 | 15, 0.7678, 0.6854, 0.14449, +0.0824, 9 | FAILS |
| TY 3a reverted | 47, 0.6455, 0.5403, 0.02375, +0.1052, 21 | 15, 0.7678, 0.6855, 0.14519, +0.0823, 9 | FAILS |
| HT 128b added | 48, 0.6529, 0.5431, 0.01785, +0.1098, 22 | 15, 0.7678, 0.6855, 0.14529, +0.0823, 9 | FAILS |
| HT 38 added | 46, 0.6595, 0.5371, 0.00965, +0.1224, 21 | 14, 0.8226, 0.6863, 0.02985, +0.1364, 9 | HOLDS |
| R732-02 reverted | 48, 0.653, 0.5431, 0.01975, +0.1099, 22 | 15, 0.7678, 0.6854, 0.14444, +0.0823, 9 | FAILS |
| R732-11 reverted | 46, 0.6595, 0.5371, 0.00965, +0.1224, 21 | 14, 0.8226, 0.6863, 0.02985, +0.1364, 9 | HOLDS |
| R732-11 added | 48, 0.653, 0.5431, 0.0198, +0.11, 22 | 15, 0.7678, 0.6854, 0.14449, +0.0824, 9 | FAILS |
| HT 128b + HT 38 + TY 3a reverted | 47, 0.6668, 0.5405, 0.00785, +0.1263, 22 | 14, 0.8226, 0.6861, 0.02955, +0.1365, 9 | HOLDS |
| HT 128b + HT 38 + TY 3a added | 47, 0.6456, 0.5404, 0.02375, +0.1052, 21 | 15, 0.7678, 0.6855, 0.14484, +0.0823, 9 | FAILS |
| HT 38 + TY 3a reverted | 48, 0.6529, 0.5432, 0.018, +0.1097, 22 | 15, 0.7678, 0.6855, 0.14469, +0.0823, 9 | FAILS |
| HT 128b + TY 3a reverted | 46, 0.6595, 0.537, 0.00945, +0.1225, 21 | 14, 0.8226, 0.6862, 0.02975, +0.1364, 9 | HOLDS |
| HT 128b + HT 38 reverted | 47, 0.6669, 0.5406, 0.0092, +0.1263, 22 | 14, 0.8226, 0.686, 0.0293, +0.1366, 9 | HOLDS |

On the line at 20,000 shuffles, so decided by R525's one stream: H2 with HT 38 added (0.00965), HT 128b reverted
(0.0107), HT 128b + HT 38 reverted (0.0092), HT 128b + TY 3a reverted (0.00945) and R732-11 reverted (0.00965); H4
none. Two single reverts that touch neither test (ZA 22, ZA 9) move the p-values through the stream.

R732's fresh stream (100,000 shuffles; seeds 7320002, 7320004), H2 p and H4 p with their calls, and the status:

| State | H2 | H4 | Status |
|---|---|---|---|
| before R732 | 0.00762 SUPPORTED | 0.02816 UNDETERMINED | HOLDS |
| after | 0.02336 UNDETERMINED | 0.142409 REJECTED | FAILS |
| HT 128b reverted | 0.01022 SUPPORTED/UNDETERMINED | 0.02816 UNDETERMINED | FAILS/HOLDS |
| HT 38 reverted | 0.01808 UNDETERMINED | 0.142409 REJECTED | FAILS |
| TY 3a reverted | 0.02386 UNDETERMINED | 0.142409 REJECTED | FAILS |
| HT 128b added | 0.01811 UNDETERMINED | 0.142409 REJECTED | FAILS |
| HT 38 added | 0.00991 SUPPORTED/UNDETERMINED | 0.02816 UNDETERMINED | FAILS/HOLDS |
| R732-02 reverted | 0.01808 UNDETERMINED | 0.142409 REJECTED | FAILS |
| R732-11 reverted | 0.00991 SUPPORTED/UNDETERMINED | 0.02816 UNDETERMINED | FAILS/HOLDS |
| R732-11 added | 0.01808 UNDETERMINED | 0.142409 REJECTED | FAILS |
| HT 128b + HT 38 + TY 3a reverted | 0.00762 SUPPORTED | 0.02816 UNDETERMINED | HOLDS |
| HT 128b + HT 38 + TY 3a added | 0.02336 UNDETERMINED | 0.142409 REJECTED | FAILS |
| HT 38 + TY 3a reverted | 0.01811 UNDETERMINED | 0.142409 REJECTED | FAILS |
| HT 128b + TY 3a reverted | 0.00991 SUPPORTED/UNDETERMINED | 0.02816 UNDETERMINED | FAILS/HOLDS |
| HT 128b + HT 38 reverted | 0.00805 SUPPORTED | 0.02816 UNDETERMINED | HOLDS |

What these say about `L`:
- For the three records R732 changed, `L` on R732's layer reads what the original parser reads on R731's layer: HT
  128b .3 and TY 3a .8 damaged, HT 38 as OVIS TELA TELA (G 1, as CAP TELA TELA). The joint reverts with HT 38 are the
  nearest already-seen analogue (H2 0.00762 and 0.00805 on the fresh stream, HOLDS); they do not include the other
  lines that `L` reads.
- HT 128b + TY 3a reverted puts back the two damage-only records and leaves HT 38's QI unread: it is the closest
  already-seen preview of `L`'s damage rule without its lexicon on R732's layer, and it is on the line on both streams.

The decomposition also recorded R525's reading of HT 128b, HT 38, TY 3a, ZA 22 and ZA 9 before and after R732; R525's
damage census (52 and 45 lines flagged before and after; 576 and 588 read as undamaged although a token holds `]`, `[`
or `[?]`, 83 and 85 with a commodity, `+` tokens included); that COMMODITY_HEADS has OVIS and CAP but not QI; and, for
R458 (C16), outside this round, that HT 38's QI written OVIS restores the values from before R732 (144.5, 21.85,
0.1239).

**The reviews' line census** (design phase; local copies in `LINA_R733_INPUTS`, `review_census/`). Both
pre-registration reviews read line features of the three layers (damage flags under each parser, commodity bases,
quantities, names), and built no pool, mean or p on R731's or R732's layer. The statistics review printed every line of
HT 38, HT 128b, TY 3a, HT 62+73, KH 7a, HT 68 and KH 11 on the three layers with its flag under each parser and its
commodities, so the H2 and H4 sequences of those tablets under `L` can be read from it: HT 62+73 has no H4 index under
`L` on either current layer (under the original parser on R731's layer it is [CCP], G 1.00, as on the baseline); KH
7a's .10, a VIR line, and KH 11's .1, a CYP line, are damaged under `L` on both; HT 68 has one commodity line. No mean,
null or p was computed from them. The code review reran the prototype's census and controls, and H2, H4 and H3 of the
fresh stream on the baseline, with identical results.

**Computed for this design** (local, not committed: `LINA_R733_INPUTS`, `precompute/`; sha256 in the last table).
- The notation census (`notation_census.txt`, `.json`): the token marks, every kind on every layer with its count,
  zeros included (`'?' outside '[?]', bare '?' excepted: 0` on all three); the lines each parser flags; the carry-over
  of the baseline's flags; the R731 → R732 flag changes; G9's facts; where each arm's added lines come from; the `+`
  forms and commodity readings against the baseline; the names hidden from H3; the sheep and goat forms.
- G1, R712's evaluate, the unit checks, PC1, PC2 and ENGINE, with the synthetic layers' full results under every
  parser (`controls.json`, the `pc1_*` and `pc2_*` results files, `synthetic/`).
- A seed-1 cost benchmark on the baseline's pools at 20,000 shuffles: p 0.00045 (H1), 0.00450 (H2), 0.00005
  (hoisted), 0.02490 (H4).
- The registered fresh stream on the baseline (`fresh_baseline.json`; 1,000,000 shuffles, R733's seeds). Every call is
  decided and C22 HOLDS:

  | Test | Units | Observed against null (SD) | Effect | p (SE) | Call |
  |---|---|---|---|---|---|
  | H1 | 178 | 0.7349 against 0.6987 (0.0108) | +0.0362 | 0.000502 (0.000022) | REJECTED (\|effect\| < 0.05) |
  | H2 | 41 | 0.6773 against 0.5351 (0.0549) | +0.1423 | 0.004085 (0.000064) | SUPPORTED |
  | hoisted control | 60 | 0.8598 against 0.5521 (0.0379) | +0.3077 | 0.000001 | (no label) |
  | H4 | 14 | 0.8286 against 0.6888 (0.0734) | +0.1397 | 0.023676 (0.000152) | UNDETERMINED (0.01 <= p < 0.05) |
  | H3 | 6 pairs | tau −0.1667 against +0.0001 | | 0.730628 | UNDETERMINED (n 6 < 8) |

- The revised prototype (`r733_prototype.py`, sha256 in the last table) reran the five tests of the registered fresh
  stream on the baseline and reproduced every value of `fresh_baseline.json` exactly (`fresh_check.json`), as the code
  review had for H2, H4 and H3 in another order.
- The target section on synthetic stand-ins, S_L for R731's layer and S_B for R732's, at 2,000 shuffles (A2 at
  1,000): every label, every gate but G6 and G7, A1 and A2 run, and the transcript renders from the report alone
  (`pipeline/`). `L`'s label there is MOVED_BY_CORRECTIONS and `LB`'s NOTATION_ARTEFACT, as they must be (`L` reads
  S_L's `[?]` and not S_B's breaks); G9 fails under `L` and passes under `LB` between these stand-ins, as it must; A1
  flags S_L's 16 rewritten lines, which the baseline already flags, and HOLDS. A2's baseline half is the real baseline
  under the original parser: at 1,000 shuffles, H2 0 single-tablet removals give another decided label and 22 are on
  the line (the full call is itself on the line at that size); H4 2 and 7. It scores no target.

## New in R733 (never computed)

- `L`'s level on the current corpus: H2 and H4 (one computation for both layers, G9), H1 on each layer, H3 as under
  the original parser (G8).
- `LB`'s level (the sensitivity).
- The registered 1,000,000-shuffle stream on R731's and R732's layers under every parser, the original parser
  included.
- R732's stream under the arms, and R525's own stream under the arms on both layers.
- A1, and A2 at its registered 100,000 shuffles (A2's baseline half ran at 1,000 in the synthetic pipeline, above).

## Not computed, not claimed

- No planted-signal power analysis of R525's tests (R688). R733's labels inherit R525's power.
- R525 on the glyph field's damage as such (R709's hidden damage): it would change R525's baseline results too, so it
  needs its own control. A1 reads only the 33 lines that `L` reads on R731's layer; `LB` reads step H's breaks, with no
  weight.
- R525 with the sex-marked livestock logograms named, with words read through their brackets, or with the `+`
  readings undone.
- R458 (C16), which has the same QI gap.
- Any edit to R712, R714 or the current corpus.

## Registered constants

The round's test parses this table and compares it with the script's constants.

| Name | Value |
|---|---|
| `LOST_SIGN` | `'+' not in t and '[?]' in t` |
| `BREAK_MARK` | `'+' not in t and ('[' in t.replace('[?]', '') or ']' in t.replace('[?]', ''))` |
| `LEXICON` | `{'QI': 'OVIS'}` |
| `DECIDING_ARM` | `'L'` |
| `OWN` | `{'seed': 525, 'nperm': {'H1': 20000, 'H2': 20000, 'H2_hoisted': 20000, 'H4': 20000, 'H3': 50000}}` |
| `FRESH` | `{'nperm': 1000000, 'seeds': {'H1': 7330001, 'H2': 7330002, 'H2_hoisted': 7330003, 'H4': 7330004, 'H3': 7330005}}` |
| `R732_FRESH` | `{'nperm': 100000, 'seeds': {'H2': 7320002, 'H4': 7320004}}` |
| `FRAGILITY` | `{'nperm': 100000, 'seeds': {'H2': 7330002, 'H4': 7330004}}` |
| `THRESHOLDS` | `{'n_min': 8, 'p_supported': 0.01, 'effect_supported': 0.1, 'p_rejected': 0.05, 'effect_rejected': 0.05, 'tau_supported': 0.2}` |
| `SE_WIDTH` | `2` |
| `COMMITTED_LABELS` | `{'H1': 'REJECTED', 'H2': 'SUPPORTED', 'H3': 'UNDETERMINED', 'H4': 'UNDETERMINED'}` |
| `G9_H1_RECORDS` | `{'L': ['HT6b', 'HT10a', 'HT17', 'HT49a', 'HT115b', 'TY2', 'ZA22'], 'LB': ['HT6b', 'HT10a', 'HT17', 'HT49a', 'TY2', 'ZA22']}` |
| `G9_H2_RELABEL` | `['HT38']` |

## Outputs and run

- Registration: this document, `docs/R733_R525_NOTATION_REGISTRATION.md`.
- Script: `analysis/r733_r525_notation_retest.py`. Its `--synthetic` mode keeps the design phase's guard: it runs every
  gate but G6 and G7, which read the targets' committed values, reports G9 without stopping, and runs the whole target
  section with S_L and S_B in place of R731's and R732's layers, optionally at reduced shuffle counts. Development
  uses only this mode, and the tests never score a target. The first run on the targets is the registered run, and it
  is committed whatever it gives. Any code change made after it is listed in the run commit as post-registration.
- Transcript: `analysis/r733_r525_notation_retest_results.txt`, rendered from the report alone.
- Reports: `reports/r733/notation_retest.json` (gates, states, labels, verdict, qualifiers, A1, A2),
  `reports/r733/notation_census.json`, and R525's results file of each own-stream run in `reports/r733/r525_runs/`
  (16 files).
- Run cache: `LINA_R733_RUNS` (default `data/intake/local/r733_runs`, gitignored): the layers' bytes as the files
  R525's `main()` reads, the synthetic layers (their sha256 in the report), timings and logs.
- Every output is written UTF-8 with LF line ends. After each `main()` the results file's corpus line, a machine path
  in R525's writer, is replaced by a portable one before the file is copied to `reports/r733/r525_runs/`, for example
  `Corpus: r731 = 55d2e7aadc95:data/corpus_current/linear_a_current.json blob 1c8002192f8fdbe10cbd2adf063c23b02ef76265
  sha256 6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e`, or the synthetic layer's name and sha256.
  `OUT_PATH` must lie in the run cache and is never R525's committed results file (asserted). Timings stay in the run
  cache.
- The run commit adds `reports/r733/*.json -text` and `reports/r733/r525_runs/*.txt -text` to `.gitattributes`.
- Every job runs at the lowest CPU priority.
- A second run must reproduce every output byte for byte.

## Tests (`tests/test_r733_r525_notation_retest.py`)

1. The LF sha256 of this document equals the value the test pins, and the commit that added it is an ancestor of the
   script's first commit.
2. The Registered constants table equals the script's constants; the two predicates, evaluated as written, agree with
   the script's functions on the README's forms; the Inputs table's blobs and sha256 values equal the script's pins;
   the Readings section's blocks equal, line for line, the readings the script prints.
3. `render(report)` equals the committed transcript (LF).
4. Every label, on-the-line call, status, arm label, R731 question, qualifier and the verdict is recomputed from the
   report's values (n, p, effect, null SD, shuffles).
5. Cheap controls only: the arms' pools equal the original's on the baseline; PC2 at the pool level (S_L's pools under
   `L` and `LB`, and S_B's under `LB`, equal the baseline's with OVIS for CAP); ENGINE. The own-stream runs that gates
   use (PC1's three, PC2's six, G6's two) stay in the script, and the test asserts that the report records those gates
   as passed.
6. `tools/repo_audit.py`'s `WINDOWS_ABS_RE` and `POSIX_HOME_RE` find nothing under `reports/r733/` or in
   `analysis/r733_*_results.txt`.

## Licensing boundary

Inputs are committed repository files only: the lineara.xyz baseline, R710's derived layers at two revisions, R525's
and R712's code and outputs, and R712's and R732's reports. R733 commits counts, statistics, labels and token strings
already in those layers. No GORILA, Younger or other edition page, image or text is read. The design-phase prototype
and its outputs (`LINA_R733_INPUTS`) and R732's decision file (`LINA_R732_INPUTS`) stay local; the decision is quoted
verbatim above.

## Firewall

R733 re-measures R525's own statistics with a parser that reads one more damage notation and names one more sign. It
names no value, reading, language or affiliation, and it does not test whether entries are sorted beyond what R525's
tests measure.

## Review before registration

Two pre-registration reviews (statistics; code and repository conventions) read the designer's draft and prototype
(sha256 `8ac68490e613075bfb6000e54fade6114566cd3e7604bb42742e6b06d85c8468`) and their outputs, and ran their own line
census. Their findings shaped this text:
- the census fact that R732's corrections cannot reach H2 or H4 under either arm, the section that states it, and
  G9;
- `L` alone decides, as the decision's parser, and `LB` is a sensitivity (the draft required the two arms to agree and
  printed PARSER_DEPENDENT otherwise);
- FAILS_BEFORE_R732 became FAILS_UNDER_NOTATION, read as R525's dependence on damage its committed run read as intact;
  the label table now covers every pair of statuses, a FAILS on one layer and a HOLDS on the other being
  MOVED_BY_CORRECTIONS;
- A1 and A2, reported only;
- PC1 as a regression gate, PC2's power on labels, its scope and its exact wording;
- the inputs read by blob at full revisions, the expected values of G6 and G7 read from the committed reports, LF
  outputs with a portable corpus line, the tests, the `--synthetic` mode, the RUN_STOPPED verdict and the licensing
  paragraph;
- the complete already-seen list: all 15 decomposition states on both streams, R525's case lists, the records
  analysed on each layer, the reviews' census;
- the disclosures under (c).
The revised census added one disclosure (step H's brackets hide NI at PH 16a .3 and ARKH 4a .2) and narrowed one
finding: the statistics review placed MOVED_BY_CORRECTIONS's only route in H1, but H3's names also differ between the
layers (HT 6b .3, TY 2 .5–.6, under every parser), so the route is H1 or H3. A fix-verification pass precedes the
registration commit; any change it makes is recorded in the commit message.

## Design-phase files (`LINA_R733_INPUTS`)

In `pipeline/`, `r731_*` and `r732_*` are R525's runs on the stand-ins S_L and S_B (their corpus lines name them).
`fresh_baseline.json` is the designer's file: its call for the hoisted control predates the rule that the control has
no label, and its seconds are timings.

| File | sha256 |
|---|---|
| `r733_prototype.py` | `0897da6a96ca99338efc5f82c4568bfbbb5256178cd4be2d1c9c3f6339cb3b5b` |
| `design_history/r733_prototype_designer.py` | `8ac68490e613075bfb6000e54fade6114566cd3e7604bb42742e6b06d85c8468` |
| `design_history/registration_draft_designer.md` | `e3431dbbb8c6fac9fda6c96ec0437af754b789e58787c277688f5f522707c38a` |
| `design_history/r733_prototype_reviser.py` | `8b67c2a2b047555e73e913c39162fca105ecccf8fddea7dd7127ec2146bcd41f` |
| `design_history/registration_draft_reviser.md` | `317aedb6b5631a03769de824b75a6cd8ccb7c8b7abd514d779116f98417332bb` |
| `precompute/notation_census.json` | `54c1785ed5766df4dc3293b80f0f5957abfec9417836820af604bd28181d2692` |
| `precompute/notation_census.txt` | `fb08c49051e931cbb69ac5d78afc2eb6fd74faf16985b851d54f4e9054d11a3e` |
| `precompute/controls.json` | `6779e8fd8a52b9ed97b0a5a37d33d520a8fb1ee5c856c44b89ae7bf8bff3c4b0` |
| `precompute/fresh_baseline.json` | `e2a24c3f91f3cd7b05b0cc7a036faebd4ec74e5a143eb764afb84d4a841913c4` |
| `precompute/fresh_check.json` | `e6da54e48d4f37a16ee6ae15b99e0ab38cd87fc42fc5fe1f1e4a9b3937a1e11e` |
| `precompute/pc1_baseline_original_results.txt` | `43de742f099494458d1b2847ce76e1bde113812554c88de6d483f353a819135d` |
| `precompute/pc1_baseline_L_results.txt` | `43de742f099494458d1b2847ce76e1bde113812554c88de6d483f353a819135d` |
| `precompute/pc1_baseline_LB_results.txt` | `43de742f099494458d1b2847ce76e1bde113812554c88de6d483f353a819135d` |
| `precompute/pc2_L_synthetic_original_results.txt` | `f65e8f6746742e760a6796b3aee82c8fefea2d52bf9c392ad8acac4f30165942` |
| `precompute/pc2_L_synthetic_L_results.txt` | `9d96622a4dc2d9712630a79026c8667bbe384a655d45c446a943bda5dce22057` |
| `precompute/pc2_L_synthetic_LB_results.txt` | `9d96622a4dc2d9712630a79026c8667bbe384a655d45c446a943bda5dce22057` |
| `precompute/pc2_B_synthetic_original_results.txt` | `b709822ba7a6a915e3428e0b0400c69e1d79aa1e4b2d836f6692700a456b6162` |
| `precompute/pc2_B_synthetic_L_results.txt` | `255c06348c7bda2fc246d3fcef5b15586f923be93eab626f007f7524dfc0850e` |
| `precompute/pc2_B_synthetic_LB_results.txt` | `41e83c619f4c25bf60e221304f12564178defef5c88a8ffb5bf1ee3b4c32fbf4` |
| `precompute/synthetic/pc2_L_baseline_renotated.json` | `117066f79b9a94b3ec6946b461d5f13be899d0772c96e9443691b09946e51b82` |
| `precompute/synthetic/pc2_B_baseline_renotated.json` | `a3310d97fb44fd4f640559c08194ac80361ae9d54a424c8b94fa947e6b3ec66b` |
| `precompute/pipeline/synthetic_report.json` | `772bcac0ad328c3c2629341b3104a7903c8dd1cb06e7fb494ad7015358830ef6` |
| `precompute/pipeline/synthetic_results.txt` | `4b497d9030e6d8253f2a8b9ed3e0ed51a0e6b458a9df2f2f9cd155b04c4c754c` |
| `precompute/pipeline/r525_runs/r731_original_results.txt` | `f65e8f6746742e760a6796b3aee82c8fefea2d52bf9c392ad8acac4f30165942` |
| `precompute/pipeline/r525_runs/r731_L_results.txt` | `9d96622a4dc2d9712630a79026c8667bbe384a655d45c446a943bda5dce22057` |
| `precompute/pipeline/r525_runs/r731_LB_results.txt` | `9d96622a4dc2d9712630a79026c8667bbe384a655d45c446a943bda5dce22057` |
| `precompute/pipeline/r525_runs/r732_original_results.txt` | `b709822ba7a6a915e3428e0b0400c69e1d79aa1e4b2d836f6692700a456b6162` |
| `precompute/pipeline/r525_runs/r732_L_results.txt` | `255c06348c7bda2fc246d3fcef5b15586f923be93eab626f007f7524dfc0850e` |
| `precompute/pipeline/r525_runs/r732_LB_results.txt` | `41e83c619f4c25bf60e221304f12564178defef5c88a8ffb5bf1ee3b4c32fbf4` |
| `precompute/pipeline/r525_runs/baseline_A1_results.txt` | `88f5cce0b075d3d8093532b1e8e06ab213ee6e45deac3ce4bafc8aec1799f4c3` |
| `review_census/lina_r733rev_align.out` | `330c2992b56120bb9191f39a0389ce5543e868b585d9bbb2be4b765e5b8ca38d` |
| `review_census/lina_r733rev_align.py` | `2d9070cc80a2d16182c516bf0abd8202fab6f21062216620260ed8b5fdf05f0d` |
| `review_census/lina_r733rev_fresh_part.out` | `902ccdab9025989a81eafb2872834548403ce9b8671f5ed039377fa863f93963` |
| `review_census/lina_r733rev_fresh_part.py` | `7a7c41da5041262ec33765816a4f1db88539947c573c5deeee0c17830202604d` |
| `review_census/lina_r733rev_marks.out` | `120d61196f611399bb276e0d7b653e4859f04fa69feb14b8dcd24bb34d441067` |
| `review_census/lina_r733rev_marks.py` | `b5528574cbb5025dae523a907f2f715eb8862315e669e55c9b1d61e03e737ef3` |
| `review_census/lina_r733rev_plusforms.out` | `10e924fc663143bc3a02eafd627a07809a901214df00e7a5baa35ea9473be7fd` |
| `review_census/lina_r733rev_plusforms.py` | `0d1d592e227f8b837acf5b9b2283f03d051dc4ac20a05da7146d42bee0aa7782` |
| `review_census/lina_r733rev_stats_h1lines.out` | `bb1b307fa3f6559807150a3931b30bf656d2974fbe1abc3ff729dd14f00d859b` |
| `review_census/lina_r733rev_stats_h1lines.py` | `6b1ef885631e6263a40fc47381877b127f82161ebac649b1d204a6afe8846836` |
| `review_census/lina_r733rev_stats_origin.out` | `0c9f5f776146952d5de44aff02f4497059b8b1f453c331073506361aaad81e26` |
| `review_census/lina_r733rev_stats_origin.py` | `46992a66564ab1122807703026c8e2ce5b1bb3247ba7998067c372e41e20fa08` |
| `review_census/lina_r733rev_stats_plus.out` | `9f488163a8fe6009b718a70b7d3d2121476ab8e0cd7d5dfed8aa1df6f7f85b4f` |
| `review_census/lina_r733rev_stats_plus.py` | `eca8e075919a27555ba6ee9ae3595130a9b05004cfbd3363f224c599cfb767ae` |
| `review_census/lina_r733rev_stats_transition.out` | `a343976bd5dbb5f214f548858159efaa24fb48517ba1a324ed16e8df6a34c065` |
| `review_census/lina_r733rev_stats_transition.py` | `2c6a358ea9d9fb62eb091aa614880e5b446cff9beba88f0a6fe42eaaf545cfe5` |
