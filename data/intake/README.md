# Candidate corpus intake

This directory stores small, redistribution-permitted evidence tables and input
templates. Large generated snapshots and rights-restricted source files remain
untracked.

Committed inputs in the `r617`–`r621` programme:

- `anetaki_constraints.json` — only aggregate/qualitative facts explicitly
  published for KN Zg 57 and KN Zg 58;
- `knzg58_fraction_sequence.tsv` — six-slot template, intentionally marked
  `UNPUBLISHED` until the exact edition appears;
- `fraction_anchors.tsv` — robust internal numerical anchors;
- `lexical_hypotheses.tsv` — empty-by-default six-gate register for any future
  lexical proposal.

Generated public upstream data are downloaded to ignored
`data/intake/upstream/` from the exact commit recorded in
`data/provenance/corpus_sources.tsv`.

A committed candidate source must include edition/page references, uncertainty,
redistribution terms, snapshot hash/commit, schema, and an artefact crosswalk.
Do not reconstruct missing signs from prose descriptions and do not add glosses
to intake data.
