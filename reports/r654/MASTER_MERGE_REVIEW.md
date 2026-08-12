# R654 master merge review

Master fast-forwarded onto `agent/r654-consensus-edition` (`4b914a9`) after
a full comparison and payload-level inspection. This note records what was
verified, what was fixed at merge time, and the standing caveats.

## What was compared and verified

- The branch **contains master through r655** (fast-forwardable; no
  divergence) and **does not touch the canonical `CORPUS_TRANSLATION.md`**
  (edition 4, r573+r653). Its earlier staging commit (`2482e1b`) had
  replaced the flagship with a stub; the rebuilt merge commit withdrew
  that, per the handoff (`reports/r654/BRANCH_HANDOFF.md`).
- `CORPUS_TRANSLATION_SOURCE_TRUST.md` is the r653 edition-3 text
  **byte-identical** after newline normalization.
- The R654 decision set matches the master edition-4 policy exactly:
  **one adopted text change** (HT119 `67 → 68`, edition-anchored, r630),
  53 metadata corrections, 27 open variants, 4 partial-consensus items,
  9 candidate annotations, **0 grade moves**.
- The two hash-locked script payloads were **decoded and read without
  execution**: contents match the pinned SHA-256 constants
  (`6b6241ee…`, `0d9a75df…`); stdlib-only; no network, no subprocess;
  file writes confined to repository paths.
- The interpretive-records payload decodes to the pinned
  `0e0420f0…` (2,051,318 bytes, 1,721 records). Sampling shows the
  discipline holds overall: OPAQUE lines render as `unread [...]` with
  confidence `OPAQUE`; inferences (e.g. carried entry headings) are
  bracketed, question-marked, and confidence-tiered.

## Fixes applied at merge time (this commit)

1. **Frozen R573 control materialized.** The generator and tests require
   `CORPUS_TRANSLATION_R573.md`, which the branch pinned
   (SHA-256 `dc68d3c6…`, git blob `fdce171f…`) but did not commit. It is
   restored from that exact blob; both pins verify.
2. **Interpretive payload framing repaired (lossless).** As committed,
   parts 02–05 of `data/interpretive/r653_interpretive_records.json.xz`
   were raw bytes, not base64 — the round's own `read_base64_parts`
   loader could not read them (`UnicodeDecodeError`). All six parts are
   re-emitted in the writer's canonical base64 framing; the decompressed
   content hash is unchanged (`0e0420f0…`), loader round-trip verified.
3. **Test-suite surface guard.** `r654.generate()` rewrites top-level
   surfaces including the canonical flagship; running the tests clobbered
   `CORPUS_TRANSLATION.md` with the R654 landing stub. The test now
   snapshots and restores the six touched committed surfaces
   (`tests/test_r654_consensus_translation.py`), so `unittest discover`
   is safe on master. Full suite: **69 tests pass**.
4. **Rebuild-only derivatives gitignored** (`artifacts/r654/`,
   `data/consensus/`, `reports/consensus/`), matching the round's own
   commit policy; their sizes/hashes stay ledgered in
   `analysis/r654_consensus_translation_edition_results.txt`.
5. **Frozen-input documentation committed**: `data/interpretive/README.md`
   and `r653_interpretive_source_manifest.json` (small, generated,
   documented inputs).

## Standing caveats (recorded, not silently accepted)

- **Hash-locked `exec` shims — RESOLVED in the follow-up commit.** The
  two `analysis/r654_*.py` entry points originally decoded and `exec`ed
  their pinned payloads — packaging below the repository's
  readable-source convention even though the sources reviewed clean. The
  sources are now committed as plain readable Python and every `.b64`
  payload part is removed; see the addendum below.
- **One out-of-policy interpretive gloss.** In the interpretive surface,
  IO Za 2 renders `SI-RU-TE` as "ritual closing … perhaps
  'sacred/divine closing'" — a speculative semantic gloss of a
  libation-formula word, which the canonical translation's own policy
  excludes (theonym/semantic readings fail their nulls, r518). Confined
  to the explicitly interpretive surface and flagged here; the canonical
  edition-4 flagship is unaffected. Should be neutralized in an r654
  revision.
- **Carried-heading inference.** The interpretive renderer attributes
  follow-on lines to the last named party ("Further entry for X") as a
  LOW/MEDIUM-confidence structural reading. Reasonable as labeled
  speculation; readers should not treat it as a recovered role.
- **Stub landing pages** (`CORPUS_TRANSLATION_R654/`, `_CONSENSUS`,
  `_INTERPRETIVE`) describe their monoliths as "stored losslessly" under
  `artifacts/r654/…`; those artifacts are rebuild products, not committed
  files. Regenerate with the generator before following those pointers.

## Addendum — blob packaging removed (follow-up commit)

All nine committed `.b64` payload parts are gone; nothing in the
repository is `exec`'d from an encoded blob any more.

- `analysis/r654_consensus_translation_data.py` is now the **plain pinned
  source, byte-identical**: sha256 `0d9a75df…` equals the shim's source
  pin exactly.
- `analysis/r654_consensus_translation_edition.py` is the plain pinned
  source (`6b6241ee…`, recoverable from git history at `5c7bc6e`) with
  exactly one functional packaging change: the frozen interpretive input
  is read as plain JSON instead of base64 parts (plus the matching
  manifest/README wording and a docstring provenance note). Converted
  file sha256 `18a9c1c677eb2ae97e41b899dae8c1b9806384ed3805f2acc7f166759ef866c5`.
- `data/interpretive/r653_interpretive_records.json` is the decompressed
  payload committed verbatim: sha256 `0e0420f0…` **unchanged**, so the
  frozen-input pin and `test_frozen_inputs_are_hash_locked` carry over
  with no content change.
- `.gitattributes` (new) marks the byte-exact, hash-gated files `-text`:
  with `core.autocrlf=true`, a fresh clone would otherwise check out
  CRLF-rewritten copies and the sha256 gates would abort on first run.
- Rebuild products under `artifacts/r654/`, `data/consensus/` and
  `reports/consensus/` keep the round's internal parts framing; they are
  gitignored and regenerated deterministically.
- Full suite after conversion: **69 tests pass**; flagship verified
  intact.

`BRANCH_HANDOFF.md` still describes the original payload packaging; it is
kept verbatim as the historical delivery record and is superseded on
master by this addendum.

## Canonical-surface statement

`CORPUS_TRANSLATION.md` remains the r573+r653 **edition 4** readable
flagship. The R654 material is apparatus beside it under explicit R654
names. The two agree on every adopted decision.
