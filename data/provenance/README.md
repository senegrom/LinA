# Data provenance

This directory records where corpus data came from and how source-specific
identifiers map to physical artefacts.

- `corpus_sources.tsv` is the source register.
- `rila_s1_crosswalk.tsv` is the template for reconciling the current baseline
  against RILA Supplement 1 and later authoritative publications.

A source record, inscription face, fragment, joined object, and physical
document are not interchangeable units. Analyses that resample documents must
use `canonical_artifact_id`, not raw row count.

Do not place copyrighted scans or full transcriptions here unless their licence
or explicit permission allows redistribution. Record page-level citations even
when the source file itself remains local.
