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
- **Out-of-policy interpretive glosses — RESOLVED (interpretive
  revision 1).** The review's sampling flagged IO Za 2 rendering
  `SI-RU-TE` as "ritual closing … perhaps 'sacred/divine closing'" — a
  speculative semantic gloss of a libation-formula word, which the
  canonical translation's own policy excludes (theonym/semantic readings
  fail their nulls, r518). The full sweep enabled by the plain-JSON
  conversion showed **the flag was an undercount**: the same
  value-semantic family — self-tagged `(legacy formula translation)`
  plus one legacy relational gloss — occurred **88 times across 26
  libation records** ('gives or dedicates', 'sacred/divine closing',
  'a favour or offering', 'requesting or presenting', 'at/from
  Dikte/Ida'). All 88 are neutralized by
  `analysis/r654_interpretive_gloss_revision.py` (ledger in its sibling
  results file); canonical r462 slot vocabulary, role-class hedged
  glosses on administrative header words, and the carried-heading
  inferences are kept. See addendum 2.
- **Carried-heading inference.** The interpretive renderer attributes
  follow-on lines to the last named party ("Further entry for X") as a
  LOW/MEDIUM-confidence structural reading. Reasonable as labeled
  speculation; readers should not treat it as a recovered role.
- **Stub landing pages — RESOLVED (stub refresh at revision 1).** The
  committed stubs described their monoliths as "stored losslessly" under
  `artifacts/r654/…`, though those artifacts are rebuild products. The
  pinned generator source already writes corrected wording ("rebuild
  only; running the generator materializes …") — the committed copies
  were stale output of an earlier branch build, kept stale by the test
  guard's snapshot/restore. The deliberate regeneration at interpretive
  revision 1 refreshed them.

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

## Addendum 2 — interpretive revision 1 + stub refresh

The frozen interpretive source is deliberately revised once and the
committed landing stubs refreshed; this closes the review's two remaining
content caveats.

- **What changed in the source.** 88 speculative-item entries across 26
  libation records — every `(legacy formula translation)` value-semantic
  gloss and the one `(toponym anchor plus legacy relational proposal)`
  entry — are removed together with their paired "— perhaps '…'"
  translation clauses. 19 distinct glosses; full ledger in
  `analysis/r654_interpretive_gloss_revision_results.txt`. Kept by
  design: the canonical r462 slot vocabulary (the flagship itself uses
  "deity-vocative" 36×), role-class hedged glosses on administrative
  header words ('entry heading; perhaps summary account?'), and the
  carried-heading inferences.
- **Why removal, not relabeling.** These are the semantic readings the
  canonical programme tested and refused to promote (r518-failed class).
  Repeating a tested-and-failed value claim under a speculation label is
  different in kind from labeled untested speculation; the latter stays.
- **Revision mechanics.** The revision script verifies byte-identical
  JSON round-trip before editing, is idempotent, stamps a top-level
  `revision` key, and aborts on any unmatched clause. Pin moved:
  as-delivered `0e0420f0…` → revision 1
  `4059b7a1e7435b60c8a4a3e445e85dd5a90158e3adeebc41525732db64626823`;
  the original remains recoverable from git history (`7b8df8d`).
- **Surfaces.** All R654 surfaces regenerated from the revised input;
  the canonical flagship restored (it is r573+r653 property, untouched
  by policy). Full suite: **69 tests pass**; audit clean.

## Canonical-surface statement

`CORPUS_TRANSLATION.md` remains the r573+r653 **edition 4** readable
flagship. The R654 material is apparatus beside it under explicit R654
names. The two agree on every adopted decision.
