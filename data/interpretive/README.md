# Frozen interpretive source payload

`r653_interpretive_records.json` is the complete 1,721-record best-effort English source used by R654. It is committed as a frozen input in plain JSON (converted losslessly from the original base64/xz payload), not as an asserted decipherment and not as a replacement for the conservative rendering. R654 applies the consensus transcription and explicit variant apparatus on top of it.

**Revision 1** (`analysis/r654_interpretive_gloss_revision.py`): the legacy formula ≈-glosses — value-semantic readings of libation-formula words, the class the canonical programme tested and refused to promote (r518) — are neutralized; canonical slot vocabulary, role-class hedged glosses and carried-heading inferences are kept. Removal ledger: `analysis/r654_interpretive_gloss_revision_results.txt`.

- Uncompressed SHA-256: `4059b7a1e7435b60c8a4a3e445e85dd5a90158e3adeebc41525732db64626823`
- As-delivered payload SHA-256 (pre-revision): `0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a`
- Records: 1721
- Frozen R573 transcription blob referenced by the payload: `fdce171f47fd321a7c6ea883f47e88080f1a4f78`

The payload already contains the old function-level line, the interpretive English, confidence, speculative items and opaque items per record. Its generation history predates the committed R654 consensus post-processor; therefore R654 hash-locks the file rather than pretending to regenerate the original English choices.
