# Data provenance

This directory records where corpus data came from and how source-specific
identifiers map to physical artefacts.

- `corpus_sources.tsv` is the source register.
- `rila_s1_crosswalk.tsv` is the template for reconciling the current baseline
  against RILA Supplement 1 and later authoritative publications.
- `r636_recent_source_audit.tsv` and `r636_recent_results.tsv` register the
  August 2026 source sweep and its calibrated decisions.
- `r636_ab21_ab22_corrections.tsv` is an exact, codepoint-addressed
  sign-identity overlay; it does not rewrite the frozen corpus.
- `r636_kh101_adjudication.tsv` records why the populated `KH101` duplicate is
  source-supported while the parser must still fail closed on duplicate keys.

A source record, inscription face, fragment, joined object, and physical
document are not interchangeable units. Analyses that resample documents must
use `canonical_artifact_id`, not raw row count.

Do not place copyrighted scans or full transcriptions here unless their licence
or explicit permission allows redistribution. Record page-level citations even
when the source file itself remains local.
