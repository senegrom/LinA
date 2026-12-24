# R679: source-family and alignment-apparatus calibration

> **Added on 2026-12-24 (R757).** The table of this round says what R677's 157
> "substitutions" are: 54 are only marks of doubt, 48 hang on two signs that
> our table of codes does not translate (PA₃ and ZU), seven are word divisions,
> and 48 have other signs or another number of signs. Without the first 109 the
> layers agree in 733 of 781 slots, 94%, where R677 gives 80%. All of it was
> made on the uncorrected text. What holds today: [`PAPER.md`](../PAPER.md).

R679 is a deterministic, outcome-inspected exploratory audit of the R664
alignment and the R677 review queue. It does not decipher Linear A, adjudicate
an epigraphic reading, or change R678. The physical artefact is the unit of
independence; aligned source layers are never counted as independent
observations.

## Pinned method and source ancestry

The generator pins the R664 apparatus, both R677 alignment tables, the frozen
1,721-record baseline, the Zolden source manifest, and the R636 AB21/AB22
overlay by SHA-256. Its mechanical controls require all 18 R636 overlay IDs to
remain traceable, HT9a to remain represented by boundary events, and all 34
corpus `-VS` glyph-cardinality checks to pass.

The three aligned layers are computational layers, not three independent
epigraphic witnesses. The Zolden layer at commit
`e4d7a256f2ee6c646ebe8090f1bc00fe99b6bff6` declares Younger uncertainty
marks, SigLA, GORILA/lineara.xyz reconciliation, and two Linear B
digitizations among its upstream sources. R679 therefore classifies it as
`DERIVED_COMPILATION_NOT_INDEPENDENT_EPIGRAPHIC_WITNESS`. Independent
epigraphic witnesses directly inspected in this round: **0**.

## Computational-layer dependence diagnostic

The primary population is 1,138 one-to-one baseline token loci that are
exact/overlay/substitution-comparable in both baseline-source pairs, grouped in
318 physical artefacts. The token contingency is:

- neither layer adverse: 921;
- SigLA-current only adverse: 85;
- Zolden-derived only adverse: 0; and
- both adverse: 132, of which 114 have identical source sign sequences.

At artefact level the corresponding counts are 186 / 44 / 0 / 88.

R679 also runs 10,000 restricted permutations with seed 679. Zolden adverse
labels are shuffled within physical-artefact × current-layer-damage ×
Zolden-layer-damage × sign-span strata. The exchangeable subset contains 267
rows, 62 strata, and 49 artefacts; observed same-locus adverse overlap is 77
against conditional expectation 28.5738 and simulated mean 28.5518 (range
13–46; one-sided `p = 0.00009999`).

This is an **exploratory dependence diagnostic**, not a test of which
transcription is epigraphically correct. Its p-value is not a line-confidence
input and cannot support a transcription, sign value, or reading.

## R677 review queue

All 157 `REVIEW_TRANSCRIPTION` rows are retained, with zero automatic changes.
Their fixed review classes are:

- 54 `REVIEW_UNCERTAINTY_COVERAGE_MARKER_ONLY`;
- 48 `REVIEW_ENCODING_ALIAS_CANDIDATE`;
- 45 `REVIEW_SOURCE_FAMILY_CONSENSUS_VS_BASELINE`;
- 7 `REVIEW_WORD_BOUNDARY_ONLY`;
- 2 `REVIEW_APPARATUS_PARSER_SUFFIX_CANDIDATE`; and
- 1 `REVIEW_THREE_WAY_SOURCE_DIVERGENCE`.

The known-sign spine converges in 102 rows. The 48 residual rows comprise 47
source-layer-consensus-versus-baseline patterns and one three-way divergence.

The supplied mappings `TXT:PA3 -> AB056` and `TXT:ZU -> AB079` pass their
exploratory support-sensitivity gates with no determinate contradictions, but
both remain `COMPUTATIONAL_ENCODING_ALIAS_CANDIDATE_NOT_ADOPTED`. The two
`-VS` rows on KHWC2008 and KHWC2009 remain an
`APPARATUS_PARSER_RULE_CANDIDATE_NOT_BASELINE_MUTATION`: the parser rule is
**NOT_ADOPTED**, and neither the baseline nor the source apparatus changes.

## Strict encoded ordinal lineation

R678's legacy label recomputes as HIGH 343 / MEDIUM 829 / NONE 2,741 across all
3,913 lines. R679 names the measured construct correctly—**encoded ordinal
lineation agreement, not direct physical placement**—and applies the stricter
evidence gate:

- HIGH 192: all events have the same ordinal index in both aligned layers;
- MEDIUM 829: an encoded ordinal lineation conflict is present;
- MEDIUM 151: same-index evidence is partial or available from only one layer;
  and
- NONE 2,741: no informative encoded-ordinal comparison exists.

The resulting totals are HIGH 192 / MEDIUM 980 / NONE 2,741. The 151 legacy
HIGH-to-strict-MEDIUM rows are construct/evidence-gate recommendations, not
corrections or downgrades of a physical fact. R679 performs zero automatic
changes and writes neither R678 nor source data.

## Claim ceiling and outputs

R679 may claim dependent computational source layers, typed alignment nuisance,
review candidates, and encoded-ordinal lineation evidence under its fixed
rules. It may not choose an epigraphically correct witness, adopt an alias or
parser rule, change a transcription or sign identity, promote a structural
role or meaning, or alter a reading, translation, hypothesis, or language
affiliation.

Checked outputs are:

- `reports/r679/source_family_alignment_calibration.json`;
- `reports/r679/transcription_review_queue.tsv`;
- `reports/r679/encoded_lineation_audit.tsv`; and
- `analysis/r679_source_family_alignment_calibration_results.txt`.

Reproduce them and run the focused regression suite with:

```bash
python analysis/r679_source_family_alignment_calibration.py --write-reports
python -m unittest tests.test_r679_source_family_alignment_calibration -v
```
