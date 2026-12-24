# R678 evidence-first semantic-frame edition v2

> **A record of August 2026, not for use (added on 2026-12-24, R757).** This
> edition was made from the uncorrected text, and its pattern for numbers cuts
> a fraction that stands alone into two whole numbers (½ into 1 and 2): 146 of
> the 342 fractions. The later editions of the series, up to R684, have both
> faults too. "Current" on this page means August 2026. New work starts from
> `data/corpus_current/linear_a_current.json`; what holds today is told in
> [`PAPER.md`](../PAPER.md).

> **Historical interface.** This page documents the frozen R678 v2 edition.
> The current claim-safe interface is
> [R684 typed opaque frontier](R684_TYPED_OPAQUE_FRONTIER.md), validated by its
> closed [R684 schema](schemas/r684_semantic_frame_v3_frontier.schema.json).
> It overlays R682 and inherits the
> [semantic-frame v3 base](SEMANTIC_FRAME_EDITION_V3.md). The
> [R683 onomastic-selectivity calibration](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
> is a standalone orthographic companion, validated by its closed
> [report schema](schemas/r683_onomastic_selectivity_calibration.schema.json).
> The later standalone site-conditioned companion is
> [R685 site-conditioned support recalibration](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md),
> validated by its closed
> [report schema](schemas/r685_site_conditioned_support_recalibration.schema.json).
> The latest standalone round is the post-discovery
> [R686 artifact/site deployment-transport audit](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
> validated by its closed
> [report schema](schemas/r686_artifact_site_deployment_transport.schema.json).
> None adds edition fields or supersedes R684.
> R678's checked
> outputs and measurements remain part of the ledger and are not rewritten.

R678 was a rebuild-only companion edition for inspecting the inherited R653
functional rendering, not a decipherment and not a replacement for
`CORPUS_TRANSLATION.md`.

The first edition (R665) prevented cross-line hypotheses from leaking into
fluent prose. R678 adds two controls found necessary by the detailed source
alignment:

1. agreement about sign content is separated from what R678 called placement
   on a physical line—subsequently classified by R679/R681 as encoded ordinal
   lineation, not direct physical placement; and
2. inherited English terms are classified as display labels, never silently
   treated as translated lexemes.

## Build

```bash
python analysis/r678_semantic_frame_v2.py
```

The full JSON and Markdown builds go to `artifacts/r678/`, which is ignored.
To refresh the checked audit and change ledger, run:

```bash
python analysis/r678_semantic_frame_v2.py --write-reports
```

The generator pins R665, R674, R676 and R677 by SHA-256 and rebuilds R665 from
its frozen R653, lineara.xyz and R664 inputs. It refuses partial, duplicate,
missing, role-mismatched or surface-mismatched R677 tables. The canonical
translation file is a read-only hash sentinel.

## Confidence contract

Each physical line has six separately reported axes. They are not collapsed
into one score, and no statistical independence is implied:

- `sign_content`: the inherited R665 label capped by R676's content-only
  aligned-source ceiling;
- `physical_line_placement`: a separate, now-legacy assessment from R664
  `line_relation` fields; it does not inspect sign conflict, damage, inherited
  grade, or `sign_content`. R679 later established that the measured construct
  is encoded ordinal lineation, not direct physical placement;
- `structure`: the unpromoted R665 structural label;
- `attachment`: the unpromoted R665 same-line/cross-line scope label;
- `lexical_semantics`: `NONE` until a typed lexical-evidence reference is
  present and reviewed; and
- `completeness`: the unpromoted R665 completeness label.

The split preserves all 139/1,124/2,650 HIGH/MEDIUM/LOW sign-content labels.
The legacy v2 physical-placement label is HIGH on 343 lines with explicit
`SAME_INDEX` evidence, MEDIUM on 829 lines with at least one lineation difference, and
NONE/not assessed on 2,741 lines with no informative placement comparison.
R664 assigns `WORD_BOUNDARY_DIFFERENCE` before comparing line indices, so that
relation alone is non-informative for placement. Exactly 80
legacy HIGH lines combine HIGH sign content with MEDIUM placement because their
sign sequence is exact while source-layer lineation differs. A placement HIGH
beside LOW sign content is not a promotion: the axes answer different
questions.

R679's detailed source-family method, dependence diagnostic, and claim ceiling
are in [`R679_SOURCE_FAMILY_ALIGNMENT.md`](R679_SOURCE_FAMILY_ALIGNMENT.md).

`HIGH` on `sign_content` therefore means agreement among the available aligned
transcription/source layers. Those layers are not asserted to be independent
epigraphic witnesses. HIGH does not mean epigraphic certainty, decipherment, a
reading, or a meaning.

## Display-label contract

Every structural slot retains its inherited `surface`, but R678 adds a
`display_class` and an empty `lexical_evidence_refs` list. The classes are:

- `CONVENTIONAL_SIGN_LABEL_REQUIRES_SOURCE_LINK`;
- `FUNCTIONAL_OPERATOR_LABEL_NOT_LEXEME`;
- `STRUCTURAL_CATEGORY_LABEL_NOT_LEXEME`; and
- `NON_LEXICAL_DISPLAY_SURFACE`.

Thus `OIL` remains visible as a conventional catalogue label and `TOTAL`
remains visible as a functional operator. Neither is represented as a proven
Linear A word. Generic round citations record lineage; R664 event identifiers
record transcription alignment. Neither evidence type is accepted as lexical
proof.

The default `evidence_first_rendering` prints typed slots. R665's inherited
functional rendering and conservative paraphrase remain available only under
`legacy_r665_interface`, marked `PROVENANCE_ONLY_NOT_DEFAULT_TRANSLATION`.

## R677 review overlay

R677's 3,913 line rows and 5,290 slot rows are copied as advisory metadata.
The 175 line and 157 slot `REVIEW_TRANSCRIPTION` actions can initiate source
checking only. They cannot change a surface, role, meaning, confidence,
attachment, hypothesis, or translation. Removing all R677 fields produces the
same semantic projection byte-for-byte.

This restriction matters because the directly linked structural set failed
R677's strong source-invariance gate and was dominated by ENTITY/HEADING
slots. Stable witness spelling is not independent semantic validation.

## Preserved invariants

- all 1,721 records, 3,913 physical lines and 5,290 slots retain their order;
- all 5,045 R664 alignment events, including source-only events, remain
  reachable;
- all 73 source-only events remain quarantined from baseline lines;
- all 610 hypotheses remain disabled;
- carried cross-line context remains empty;
- the 849 formerly non-NONE lexical-axis lines become `NONE`/not assessed;
- no transliteration, reading, value, gloss, grammar, scope, translation or
  language affiliation is promoted; and
- `CORPUS_TRANSLATION.md` and all source datasets are never written.

The machine-readable contract is
[`schemas/r678_semantic_frame_v2.schema.json`](schemas/r678_semantic_frame_v2.schema.json).
