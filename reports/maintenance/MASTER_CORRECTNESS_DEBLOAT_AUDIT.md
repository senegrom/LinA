# Master correctness and debloat audit

This maintenance pass reviews the live `master` tree after the R654–R663 integration and the two earlier cleanup passes.

## Changes applied

- Removed `reports/r654/BRANCH_HANDOFF.md` after the R654 work had been integrated into `master`.
- Removed `reports/r663/BRANCH_HANDOFF.md` after the R656–R663 work had been integrated into `master`.
- Added `tests/test_repository_hygiene.py` to prevent those branch-only artifacts and conventional cache/editor junk from returning.

The removed files described branch publication mechanics; they were not scientific evidence, source manifests, frozen inputs, result ledgers, prediction records, or executable methods.

## Correctness review

The audit distinguishes four classes that must not be conflated:

1. **Scientific evidence and frozen controls.** Keep source manifests, pinned corpus snapshots, R573/R653 control editions, per-round results, prediction ledgers, and authoritative correction apparatus.
2. **Deterministic but intentionally committed research surfaces.** Keep exact experiment stimuli and current corpus-rendering entry points when their byte identity is part of a registered protocol.
3. **Exact duplicate paths with one Git blob.** Do not delete stable historical addresses merely to reduce checkout size; Git already stores identical content once.
4. **Process-only branch/push artifacts.** Remove once the branch is merged or deleted and no scientific record depends on them.

No READ, FUNCTION, OPAQUE, phonetic, morphological, arithmetic, corpus-coverage, or language-affiliation result is changed by this pass.

## Debloat decisions

The following large-looking surfaces are retained deliberately:

- `CORPUS_TRANSLATION_R573.md`: frozen conservative control.
- `CORPUS_TRANSLATION_SOURCE_TRUST.md`: frozen source-trust interpretive control.
- current consensus/interpretive translation surfaces: current edition and comparison entry points.
- the two historical inscription JSON names that resolve to one Git blob: stable frozen addresses, not duplicate object storage.
- `experiments/linear_a_dialogue/` stimuli: exact registered experimental inputs, not disposable caches.

The repository should not be history-rewritten merely to remove already-deleted public-source derivatives. A history rewrite would invalidate commit identities and require coordinated force-pushes; it is disproportionate unless a rights holder or security concern requires it.

## Regression policy

The hygiene test fails when:

- either merged branch handoff is tracked again;
- Python bytecode/cache or common editor-junk files are committed;
- a maintenance bundle/archive is committed under the repository tree.

This is a conservative maintenance layer. Further deletion of research outputs requires a path-by-path dependency check and an explicit replacement source, hash, or generator.
