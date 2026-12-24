# Private RILA-S1 intake

This directory holds the *manifest* for RILA-S1 source intake — never the
text itself. `rila_s1_frontmatter_source.json` records the publisher's
publicly distributed frontmatter/concordance PDF (École française
d'Athènes catalogue download) with its exact URL and hash, so the source
is refetchable and verifiable without being redistributed here.

Policy (repository-wide): no edition is copied. Readings are quoted
briefly, with the page, where a correction rests on them; plates, page
dumps and whole apparatuses are never committed, not even from publicly
distributed samples. For this edition, which we do not have, the
extracted text products (page dumps, heading lists) live outside git, and
the committed outputs are limited to the source manifest and factual
siglum-to-artefact mappings with page citations
(`reports/rila_s1_private/`, `data/provenance/rila_s1_crosswalk.tsv`).
Any full-edition or secondary transcription consulted later must be
acquired through licensed channels, kept in the gitignored
`data/intake/local/`, and enter the repository only as siglum mappings
with page-level provenance.

The concordance is an artefact-identity source, not automatically a
trustworthy machine transcription. Candidate sigla are parsed broadly
and require reconciliation against the committed corpus before they can
change document counts or scientific claims.
