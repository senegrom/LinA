# Frozen interpretive source payload

`r653_interpretive_records.json` is the complete 1,721-record best-effort English source used by R654. It is committed as a frozen input in plain JSON (converted losslessly from the original base64/xz payload; byte-identical content, same SHA-256), not as an asserted decipherment and not as a replacement for the conservative rendering. R654 applies the consensus transcription and explicit variant apparatus on top of it.

- Uncompressed SHA-256: `0e0420f0cc96de9823dcf4dbbd581d0831a5124bc906c0ae19d2ce29ec0b170a`
- Records: 1721
- Frozen R573 transcription blob referenced by the payload: `fdce171f47fd321a7c6ea883f47e88080f1a4f78`

The payload already contains the old function-level line, the interpretive English, confidence, speculative items and opaque items per record. Its generation history predates the committed R654 consensus post-processor; therefore R654 hash-locks the file rather than pretending to regenerate the original English choices.
