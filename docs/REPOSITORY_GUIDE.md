# Repository guide

## Preserve the scientific ledger; remove only genuine cruft

The flat `analysis/` archive is also the project's citation system. Historical
`rNNN_*` paths are referenced by current prose, generated outputs, and saved
results, so they remain stable. This does not mean every unnumbered scratch file
must survive: obsolete run logs, duplicate corpus text dumps, and
workstation-specific converters may be deleted once a maintained replacement
exists.

Current structure:

```text
/
├── STATE.md, FINDINGS.md, PAPER_admin_system.md   canonical science
├── CORPUS_TRANSLATION.md, dashboard_v3.html      legacy/generated reference outputs
├── START_HERE.md, CONTRIBUTING.md                 operational entry points
├── docs/                                          governance and research status
├── analysis/                                      numbered experiment ledger
├── data/
│   ├── lineara.xyz/                               frozen baseline snapshot
│   ├── provenance/                                sources and id crosswalks
│   ├── intake/                                    small permitted inputs/templates
│   └── allographs/                                generated sign mapping layer
├── tools/                                         reusable repo-relative utilities
├── tests/                                         standard-library regressions
└── reports/                                       deterministic secondary outputs
```

## Source-of-truth hierarchy

When surfaces disagree, use this order:

1. identified source snapshot plus numbered analysis script;
2. sibling numbered `_results.txt` and machine-readable report;
3. source-critical apparatus (`r664`, with its snapshot status resolved by
   `r675`), the `r679` source-family/lineation calibration, the current
   R682-on-v3 evidence-first semantic interface, and the standalone R683
   onomastic-selectivity calibration for translation-facing questions;
4. `STATE.md`;
5. `FINDINGS.md`;
6. `PAPER_admin_system.md`;
7. legacy corpus translation, dashboards, and visualisations; and
8. git history.

A commit message or presentation page cannot promote a claim.

## Numbering and commits

Historical science runs through `r573`; the maintenance-only project interval
574–616 is followed by evidence-intake and controlled follow-up science
`r617`–`r683`. The missing `r622` address is intentional, and `r625`–`r628`
contain parallel registered scripts rather than a forced renumbering of work
that was independently queued.

Use:

- `Analysis rNNN: ...` for a new scientific method and saved result;
- `Maintenance: ...` for tools, docs, portability, and generated surfaces; and
- `Correction: ...` when revising an adjudicated claim.

The repository is currently single-maintainer. Changes may therefore be
committed directly to `master` after local/Actions validation; no pull-request
ritual is required. Reintroduce review branches when collaboration begins.

## New-round contract

A minimal round consists of:

```text
analysis/rNNN_descriptive_name.py
analysis/rNNN_descriptive_name_results.txt
```

The script must declare inputs, unit of independence, primary test, null,
multiple-testing treatment, damage/register policy, output files, and promotion
rule. Additional JSON/TSV belongs in `reports/` or a clearly named generated
data directory.

Every maintained script derives paths from its own location with `pathlib`.
Historical absolute paths remain only inside the frozen ledger; new code must
not add them.

## Generated outputs

Generated files should identify their generator, input snapshot, and whether
manual edits will be overwritten. The `r617`–`r621` Actions workflow downloads
the pinned public candidate snapshot, runs that sequence, uploads an artifact,
and commits changed deterministic outputs directly to `master` using a
`[skip research]` loop guard. R623–R634 consume committed derived manifests and
rights-aware source metadata; protected PDFs, photographs, drawings, RTI files,
and 3D datasets never become generated repository outputs.

R665's full semantic-frame JSON/Markdown is rebuild-only under
`artifacts/r665/`. The checked scientific surface is the generator, schema,
small audit/report files, and deterministic tests. Generated translation
surfaces must never overwrite `CORPUS_TRANSLATION.md`; that legacy flagship
changes only through an explicit, separately reviewed edition decision.

R665 remains the frozen first-edition contract. R678 is the frozen historical
v2 contract, documented in
[`SEMANTIC_FRAME_EDITION_V2.md`](SEMANTIC_FRAME_EDITION_V2.md), with its full
rebuild-only JSON/Markdown under ignored `artifacts/r678/`. Its legacy
physical-placement construct is 343 HIGH / 829 MEDIUM / 2,741 NONE; it clears
849 unsupported legacy lexical-axis labels and retains the 80
exact-sign/lineation-split cases explicitly.

R679 establishes that the aligned computational layers are dependent rather
than independent epigraphic witnesses and measures encoded ordinal lineation,
not direct physical placement. Its full method and claim ceiling are in
[`R679_SOURCE_FAMILY_ALIGNMENT.md`](R679_SOURCE_FAMILY_ALIGNMENT.md). R680 then attaches typed display-to-diplomatic
span provenance to 897 slots on 849 lines. R681 publishes the v3 base contract,
with active encoded ordinal lineation at 192 HIGH / 980 MEDIUM / 2,741 NONE,
the R678 placement construct preserved only as legacy provenance, and all 157
R677-derived annotations restricted to transcription/apparatus review.

The current translation-facing interface is the reversible R682 typed
onomastic-provenance overlay documented in
[`R682_TYPED_ONOMASTIC_EVIDENCE.md`](R682_TYPED_ONOMASTIC_EVIDENCE.md), validated
by the closed
[`r682_semantic_frame_v3_onomastic.schema.json`](schemas/r682_semantic_frame_v3_onomastic.schema.json).
It inherits the R681 v3 base documented in
[`SEMANTIC_FRAME_EDITION_V3.md`](SEMANTIC_FRAME_EDITION_V3.md). Its full
rebuild-only edition is `artifacts/r682/semantic_frame_v3_onomastic.json`. R682
adds 29 typed references on 19 exact token spans under the controlling R644
null; it resolves no person/place class and creates no lexical evidence. None
of these interfaces may promote a reading or rewrite the canonical
translation.

R683 is the latest scientific calibration but not a new interface edition. It
rebuilds R682 exactly and writes only a standalone report and 13-type audit
table. The total-homograph excess (13 versus null mean 2.438690,
`p = 0.000019999800`) calibrates the conventional orthographic map; union and
both-digitization name selectivity are not detected (`p = 0.115698843012` /
`0.141268587314`). The source-specific split is non-robust, 12 exact-name
references occupy 11 artifacts, and cross-site validation is 0/6. Read
[`R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md);
the checked JSON is closed by
[`r683_onomastic_selectivity_calibration.schema.json`](schemas/r683_onomastic_selectivity_calibration.schema.json).
R682 remains the current semantic edition/schema, and R683 promotes nothing.

## Corrections

A correction must state the superseded claim, failure mode, corrected method,
affected downstream surfaces, and dependency impact. Old evidence remains in
the historical ledger but must be marked retired on current-state surfaces.

R632 is such a correction layer for r629's provisional P12/P34 `SUPPORT`
labels. It preserves r629's text-only measurements, identifies the omitted
metadata scope and exact-trigger failure, and reclassifies the scores as
sensitivities. The original r629 result and r630 source adjudication remain in
place as cited evidence rather than being rewritten.
