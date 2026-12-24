# Evidence-first semantic-frame edition v3 schema

> **A record of August 2026, not for use (added on 2026-12-24, R757).** The
> editions that follow this contract were made from the uncorrected text, and
> the pattern for numbers that they have from R665 cuts a fraction that stands
> alone into two whole numbers (½ into 1 and 2): 146 of the 342 fractions.
> "Current" on this page means August 2026. New work starts from
> `data/corpus_current/linear_a_current.json`; what holds today is told in
> [`PAPER.md`](../PAPER.md).

> **Current base contract.** R681 v3 remains the reversible semantic-frame base.
> The current translation-facing interface is the
> [R684 typed opaque frontier](R684_TYPED_OPAQUE_FRONTIER.md), validated by its
> own closed
> [R684 schema](schemas/r684_semantic_frame_v3_frontier.schema.json). R684
> overlays R682 directly. The
> [R683 onomastic-selectivity calibration](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
> is a standalone orthographic companion, validated by its closed
> [report schema](schemas/r683_onomastic_selectivity_calibration.schema.json).
> The later standalone site-conditioned companion is
> [R685 site-conditioned support recalibration](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md),
> validated by a closed
> [report schema](schemas/r685_site_conditioned_support_recalibration.schema.json).
> The latest standalone round is the post-discovery
> [R686 artifact/site deployment-transport audit](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
> validated by its closed
> [report schema](schemas/r686_artifact_site_deployment_transport.schema.json).
> None adds semantic-frame fields or supersedes R684.

Schema `r681-1` is an additive/reversible interface migration over the final
R680 augmented R678 edition. It is not a translation or decipherment schema.
The closed machine-readable contract is
`docs/schemas/r681_semantic_frame_v3.schema.json`; every generated object is
validated with unknown properties rejected.

## Root fields

- `round`: `r681`.
- `schema_version`: `r681-1`.
- `status`: `EVIDENCE_FIRST_SEMANTIC_FRAME_V3_NOT_DECIPHERMENT`.
- `r681_manifest`: pinned direct inputs, the R680 augmented projection hash,
  generator, Python version, and `r679_science_recomputed: false`.
- `source_layer_context.source_ancestry`: an exact copy of checked R679
  ancestry.
- `source_layer_context.source_layer_dependence`: an exact copy of checked
  R679 dependence results.
- `source_layer_context.restricted_permutation_feeds_line_confidence`: always
  `false`. The diagnostic p-value is never a line-confidence input.
- `legacy_r680_overlay_identity`: the three root identity values needed for
  exact reversal to the R680 augmented projection.

The root context states that aligned layers are not independent epigraphic
witnesses and that zero independent epigraphic witnesses were directly
inspected.

## Active lineation axis

`line.confidence.physical_line_placement` is not active in v3. Its replacement
is:

```json
"encoded_ordinal_lineation": "HIGH | MEDIUM | NONE"
```

Its typed `line.confidence_basis.encoded_ordinal_lineation` contains:

- `source_round` and `r679_id`;
- `construct` and `policy`;
- `evidence_class` and `migration_class`;
- exact R679 construct description, prior R678 label, and R679 recommended
  interface action;
- `artifact_id`, integer event/source-pair counts, source pairs, line
  relations, and event IDs;
- explicit false/zero independent-witness fields;
- `restricted_permutation_diagnostic_used_for_line_confidence: false`;
- `content_and_damage_fields_consulted: false` and `automatic_change: false`;
- a meaning limited to encoded ordinal line indexes, not direct physical
  placement.

Every line preserves the removed R678 value and basis exactly:

```json
"legacy_r678_interface": {
  "source_round": "r678",
  "status": "PROVENANCE_ONLY_SUPERSEDED_CONSTRUCT",
  "confidence": {"physical_line_placement": "..."},
  "confidence_basis": {"physical_line_placement": {}}
}
```

## Slot review overlay

Only the exact 157 R677 `REVIEW_TRANSCRIPTION` slot keys have
`slot.r679_review`. Each object contains:

- `review_id`, `source_round`, and `review_class`;
- `raw_layer_pattern`, `nuisance_class`, and
  `known_spine_residual_pattern`;
- `alias_candidates` as a list;
- `vs_suffix_candidate` as a boolean and
  `vs_suffix_candidate_label` as a string or `null`;
- an ordered two-item `event_ids` list and an event map keyed by aligned
  source pair;
- `artifact_id`;
- `scope: TRANSCRIPTION_OR_APPARATUS_REVIEW_ONLY`;
- `status: REVIEW_ONLY_NO_AUTOMATIC_CHANGE`;
- `automatic_change: false` and `semantic_mutation_allowed: false`.

Role, surface, artifact, and event IDs are validated against both R677 and the
R680 edition before attachment. Slots outside the 157-key set do not carry the
field.

## Preserved fields and reversal

All final `display_source_refs`, including ordered
`r664_event_match_kinds`, remain byte-equivalent. Sign content, structure,
attachment, lexical semantics, completeness, diplomatic data, structural
roles/surfaces, evidence rendering, R677 annotations, hypotheses, and all
other scientific fields remain equivalent under the registered projection.

Removing R681 fields and restoring the provenance-only R678 axis reproduces
the exact R680 augmented canonical JSON hash. Removing
`slot.display_source_refs` after that reproduces the exact rebuilt R678 hash.
