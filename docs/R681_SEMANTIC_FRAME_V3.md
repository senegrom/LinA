# R681 semantic-frame v3 contract

> **A record of August 2026 (added on 2026-12-24, R757).** The edition that it
> describes was made from the uncorrected text, and 146 of its 342 fractions
> stand as two whole numbers. "Current" on this page means August 2026. What
> holds today is told in [`PAPER.md`](../PAPER.md).

R681 exposes checked R679 alignment-apparatus results in an evidence-first
interface while preserving the final R680 display-span provenance overlay.
R679 science is loaded from its pinned JSON and two TSVs; it is not rerun.
The complete edition conforms to the closed
`docs/schemas/r681_semantic_frame_v3.schema.json` contract.

## Fixed populations

The lineation table and R680 edition form an exact 3,913-key bijection on
`(inscription_id, int(line_no))`. The active encoded ordinal lineation counts
are `HIGH=192`, `MEDIUM=980`, and `NONE=2741`. The provenance-only R678
physical-placement counts remain `HIGH=343`, `MEDIUM=829`, and `NONE=2741`.

Exactly 151 lines move from legacy `HIGH` under the R678 construct to active
`MEDIUM` under the stricter R679 construct. These are construct/evidence-gate
migrations. They do not assert a changed source transcription, role, meaning,
or physical fact.

The R679 queue and R677 advisory overlay form an exact 157-key slot bijection.
Review-class counts are:

- 54 uncertainty-coverage reviews;
- 48 encoding-alias reviews;
- 45 source-family-consensus reviews;
- 7 word-boundary reviews;
- 2 apparatus-parser `VS` candidate reviews;
- 1 three-way source-divergence review.

Every annotation remains transcription/apparatus-review-only. Alias and parser
candidates are not adopted.

## R680 and scientific firewalls

All 897 final R680 display-source references are preserved exactly. Their R664
status counts remain 91 exact, 3 boundary review, 48 variant review, 662
baseline-only not assessed, and 93 without a comparison. Their exclusive
match-granularity counts remain 800 whole-token, 3 boundary-span, 1 mixed, and
93 none, including the ordered per-event match kinds on ZA4a line 4 `SE`.

The edition remains 1,721 records, 3,913 lines, and 5,290 slots. It retains
5,045 R664 events, with 73 source-only events quarantined. Lexical semantics
remain `NONE` on all 3,913 lines, lexical evidence references remain empty,
and all 610 hypotheses remain disabled.

R679 ancestry and dependence context are copied exactly. The aligned layers
are dependent computational layers, not independent epigraphic witnesses;
zero independent epigraphic witnesses were directly inspected. The restricted
permutation is a dependence diagnostic only and never contributes to a line
confidence label.

## Claim ceiling

R681 may claim only a reversible interface migration, encoded-ordinal
lineation labels under the fixed R679 evidence gate, renderer lineage, and
typed review provenance. It promotes no sign value, reading, lexeme, gloss,
grammar, scope, attachment, translation, hypothesis, source transcription, or
language affiliation. It writes neither canonical translation nor source data.

Rebuild checked outputs and ignored full artifacts with:

```bash
python analysis/r681_semantic_frame_v3.py --write-reports --write-artifacts
python -m unittest tests.test_r681_semantic_frame_v3 -v
```
