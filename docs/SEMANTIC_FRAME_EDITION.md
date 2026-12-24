# R665 semantic-frame edition

> **A record of August 2026, not for use (added on 2026-12-24, R757).** This
> edition was made from the uncorrected text, and its pattern for numbers cuts
> a fraction that stands alone into two whole numbers (½ into 1 and 2): 146 of
> the 342 fractions. The later editions of the series, up to R684, have both
> faults too. "Current" on this page means August 2026. New work starts from
> `data/corpus_current/linear_a_current.json`; what holds today is told in
> [`PAPER.md`](../PAPER.md).

> **Historical interface.** This page documents the frozen R665 first edition.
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
> R665's checked outputs and invariants remain part of the scientific ledger;
> they are not rewritten in place.

R665 is a rebuild-only companion to the canonical whole-corpus translation. It
does **not** replace or rewrite `CORPUS_TRANSLATION.md`, and it makes no new
decipherment claim. Its purpose is to stop three evidentially different things
from collapsing into one fluent English sentence:

1. what is displayed by the inherited transcription/source apparatus;
2. what structural role the current programme actually supports; and
3. what remains a lexical or cross-line attachment hypothesis.

R678 later retained those protections and added detailed-alignment controls.
Its now-historical v2 contract reported six separate axes, including a legacy
physical-placement construct at 343 HIGH / 829 MEDIUM / 2,741 NONE; it cleared
849 unsupported lexical-axis labels and kept the 80
exact-sign/lineation-split cases visible. R679 showed that this construct
measures encoded ordinal lineation rather than direct physical placement, and
R681 made that stricter construct active in v3. R677's failed strong invariance
gate contributes a 157-slot transcription-review queue only. None of these
editions promotes a reading or rewrites `CORPUS_TRANSLATION.md`.
R679's full source-family method and claim ceiling are documented in
[`R679_SOURCE_FAMILY_ALIGNMENT.md`](R679_SOURCE_FAMILY_ALIGNMENT.md).

## Build

```bash
python analysis/r665_semantic_frame_edition.py
```

The full JSON and Markdown editions are written below `artifacts/r665/`. To
refresh the small checked audit files as part of a reviewed round, run:

```bash
python analysis/r665_semantic_frame_edition.py --write-reports
```

The generator reads the frozen R653 payload, the pinned
`data/lineara.xyz/LinearAInscriptions.json` baseline, and, when present,
`reports/r664/source_critical_alignment.json`. The R653 and baseline JSON values
are pinned by normalized SHA-256; harmless trailing whitespace in a connector
materialization does not defeat the content pin. The exact byte hash of the
R664 alignment is recorded at every run.

## Five confidence axes

Each line reports confidence independently for:

- `source_transcription`: sign identity, segmentation, and source agreement;
- `structure`: the displayed administrative or formulaic role;
- `attachment`: whether an entity or commodity governs this line;
- `lexical_semantics`: an actual word/logogram meaning, not merely a slot; and
- `completeness`: how much of the surviving line is represented.

These axes must not be collapsed into one number. A line can have a very stable
quantity-final frame and no supported lexical meaning; or a secure commodity
logogram inside an incomplete damaged line.

## Rendering rules

- The default entity label is `ENTITY/HEADING`. The inherited `{PN: ...}` tag is
  not carried into the structural or conservative surfaces because the slot can
  contain a person, place, office, or section heading.
- `conservative_paraphrase` is deliberately controlled rather than fluent. It
  never inserts *for* and never carries an entity or commodity from a preceding
  physical line.
- Every legacy `speculative_items` entry is copied to `hypotheses[]` with
  `enabled: false`.
- Legacy *Further entry for X* and *commodity carried from preceding entry?*
  clauses become separate disabled attachment hypotheses. `carried_context` is
  always empty in R665. R666 subsequently audited all 391 such lines and
  promoted none: its held-out entity carry test was 0/76, while commodity carry
  was 31/81 (0.383) and no better than its null. Future attachments therefore
  remain explicit, disabled hypotheses unless genuinely new evidence passes a
  new frozen test.
- `--include-hypotheses` adds the complete legacy hypothesis-inclusive prose in
  a separately named field. It never changes the conservative field or enables
  a hypothesis object.
- `diplomatic.transliteration` comes from the baseline record's actual
  `transliteratedWords`, split at `"\n"`; `diplomatic.sign_tokens` carries the
  corresponding sign sequence. The function-level R653 `old` value is never
  mislabeled as diplomatic: after its entity-label normalization it appears
  separately as `inherited_functional_rendering`.
- Damage marks, uncertain readings, opaque brackets, ligatures, numerals and
  word dividers remain visible. The renderer does not repair or normalize them.

## Source alignment contract

R665 auto-detects R664's `documents[]` / nested `alignments[]` contract as well
as common locus containers (`loci`, `entries`, `decisions`, `records`, and
nested `lines`). `baseline_ids`, `artifact_id`, and `baseline_refs` are resolved
to the matching inscription/line. Matching line- and record-level R665 fields
store stable `R664-E...` event identifiers. The manifest pins the authoritative
R664 apparatus path and byte SHA-256; the large apparatus is not duplicated in
the edition. R665 does not silently select among its witnesses. An R664 transliteration replaces
the baseline only when r664 supplies an explicit singular selected, consensus,
or preferred value; otherwise the pinned baseline transliteration remains.
All non-exact and variant-sensitive event IDs are retained, as are stable exact
event IDs. During generation the full r664 objects determine the source
confidence axis, but only resolvable identifiers enter the edition.
`source_change_alignments` is not traversed. Source-only events that have no
baseline identifier are preserved in top-level
`unmapped_source_critical_evidence`, never attached to a guessed line.

## No-promotion invariant

This is a deterministic edition round. There is no statistical test or held-out
claim. R665 cannot move OPAQUE to FUNCTION, FUNCTION to READ, a name-shaped slot
to *person*, or a transliterated form to an English word. The inherited grade is
preserved verbatim beside the five new interface-level confidence axes.

The machine-readable contract is
[`schemas/r665_semantic_frame.schema.json`](schemas/r665_semantic_frame.schema.json).
