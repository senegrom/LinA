# Candidate corpus intake

This directory is reserved for candidate corpus snapshots that have not yet
become the project's baseline.

A committed candidate file must include:

- source edition and page/figure references;
- transcription uncertainty exactly as published;
- a statement that redistribution is permitted;
- snapshot date and SHA-256;
- schema description; and
- the corresponding artefact crosswalk in `data/provenance/`.

When source rights do not permit redistribution, keep the transcription outside
the repository and commit only provenance, crosswalk metadata, a hash, and
reproducible instructions for an authorised user to supply the local file.

Do not add inferred glosses to intake data. The corpus delta and analysis rounds
operate on transcription, layout, support, date, context, and sign metadata.
