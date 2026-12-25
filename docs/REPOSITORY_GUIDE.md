# Repository guide

## Preserve the scientific ledger; remove only genuine cruft

The flat `analysis/` archive is also the project's citation system. Historical
`rNNN_*` paths are referenced by current prose, generated outputs, and saved
results, so they remain stable. This does not mean every unnumbered scratch file
must survive: obsolete run logs, duplicate corpus text dumps, and
workstation-specific converters may be deleted once a maintained replacement
exists. On 25 September 2026 481 older scripts that no current statement rests on
were removed (R714); git's history has them, before commit 364c7df.

Current structure:

```text
/
├── PAPER.md                                       what holds today
├── STATE.md, FINDINGS.md                          the state at length, the findings by strength
├── PAPER_admin_system.md                          long paper of June 2026, a record
├── CORPUS_TRANSLATION_2026_09.md                  the newest reading edition (5)
├── CORPUS_TRANSLATION.md                          edition 4 of August 2026, a record
├── START_HERE.md, CONTRIBUTING.md                 operational entry points
├── docs/                                          governance and research status
├── analysis/                                      numbered experiment ledger
├── data/
│   ├── corpus_2026_12_25/                         the corrected texts: new work reads these
│   ├── corpus_current/                            the version before, kept for the tests made on it
│   ├── lineara.xyz/                               frozen baseline snapshot, before our corrections
│   ├── external/, sigla/                          tables and a database made by others
│   ├── provenance/                                sources and id crosswalks
│   ├── intake/                                    small permitted inputs/templates
│   └── allographs/                                generated sign mapping layer
├── tools/                                         reusable repo-relative utilities
├── tests/                                         the test suite (START_HERE.md says what it needs)
└── reports/                                       deterministic secondary outputs
```

## Source-of-truth hierarchy

When surfaces disagree, use this order:

1. identified source snapshot (since R710 the corrected corpus,
   `data/corpus_current/`) plus numbered analysis script;
2. sibling numbered `_results.txt` and machine-readable report;
3. for translation-facing questions on the text of August 2026, before our
   corrections: the source-critical apparatus (`r664`, with its snapshot status
   resolved by `r675`), the `r679` source-family/lineation calibration, the
   R684-on-R682 evidence-first semantic interface, the standalone R683
   orthographic companion, the standalone R685 site-conditioned companion,
   and the standalone R686 deployment-transport audit;
4. `PAPER.md`, which says what holds today;
5. `STATE.md`;
6. `FINDINGS.md`, then the older `PAPER_admin_system.md`;
7. the legacy corpus translation; and
8. git history.

A commit message or presentation page cannot promote a claim.

## Numbering and commits

Historical science runs through `r573`; the maintenance-only project interval
574–616 is followed by evidence-intake and controlled follow-up science
`r617`–`r686` and the 2026 reevaluation rounds `r687`–`r764`
([`REEVALUATION_2026_09.md`](REEVALUATION_2026_09.md)). The missing `r622`
address is intentional; `r671`–`r673` and `r722` are also unused, and no
record says why. `r625`–`r628` contain parallel registered scripts rather
than a forced renumbering of work that was independently queued. The last number
is not a count: `analysis/` holds files of 270 rounds.

Use:

- `Analysis rNNN: ...` for a new scientific method and saved result;
- `Maintenance: ...` for tools, docs, portability, and generated surfaces; and
- `Correction: ...` when revising an adjudicated claim.

The repository is public and has one maintainer, who commits to `master`.
Everybody else: an issue, or a pull request against `master`; the audit runs on
it.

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
not add them. `python tools/run_here.py <script>` runs such an old script on the
checkout that it stands in. Started directly it stops on another computer, and
on the maintainer's it reads and overwrites the first checkout.

## Generated outputs

Generated files should identify their generator, input snapshot, and whether
manual edits will be overwritten. Research outputs are regenerated locally and
committed by hand (`START_HERE.md`, "Maintained commands"). The `r617`–`r621`
Actions workflow that used to download the pinned public candidate snapshot,
run that sequence, and commit the outputs directly to `master`
(`.github/workflows/research-rounds.yml`) was removed in a1661ca (2026-08-13).
The only workflow left, `repo-audit.yml`, makes the numbers of `PAPER.md`
again and runs the unit tests and the structural audit. R623–R634 consume
committed derived manifests and rights-aware source metadata; protected PDFs,
photographs, drawings, RTI files, and 3D datasets never become generated
repository outputs.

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

The last interface of this series is the reversible R684 typed opaque-frontier
overlay, the semantic edition of August 2026, made from the text before our
corrections. It is documented in
[`R684_TYPED_OPAQUE_FRONTIER.md`](R684_TYPED_OPAQUE_FRONTIER.md) and validated by
the closed
[`r684_semantic_frame_v3_frontier.schema.json`](schemas/r684_semantic_frame_v3_frontier.schema.json).
It overlays the R682 typed onomastic edition directly, inherits the R681 v3
base documented in
[`SEMANTIC_FRAME_EDITION_V3.md`](SEMANTIC_FRAME_EDITION_V3.md), and reverses to
R682 exactly. Its full rebuild-only edition is
`artifacts/r684/semantic_frame_v3_frontier.json`. R684 adds typed evidence and
blockers at all 93 clean-frontier occurrences while retaining OPAQUE/ABSTAIN
and zero semantic mutations. None of these interfaces may promote a reading or
rewrite the canonical translation.

R683 is a standalone orthography-preserving companion, not an interface
edition. It
rebuilds R682 exactly and writes only a standalone report and 13-type audit
table. The total-homograph excess (13 versus null mean 2.438690,
`p = 0.000019999800`) calibrates the conventional orthographic map; union and
both-digitization name selectivity are not detected (`p = 0.115698843012` /
`0.141268587314`). The source-specific split is non-robust, 12 exact-name
references occupy 11 artifacts, and cross-site validation is 0/6. Read
[`R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md);
the checked JSON is closed by
[`r683_onomastic_selectivity_calibration.schema.json`](schemas/r683_onomastic_selectivity_calibration.schema.json).
R683 promotes nothing and is not in the R682 → R684 edition chain.

R685 is a standalone site-conditioned companion, also not an interface edition. It
rebuilds the 7-type / 14-artifact R657 population from R684's checked occurrence
ledger and enumerates site-conditioned nulls. The post-discovery controlling
exact-site-pair-stratum exact/broad/joint tail is **3/15 = 0.2**. The named
sensitivities are **9/1575 = 1/175**, **15/1575 = 1/105**, and
**15/105 = 1/7**; they must not be selected by minimum p-value or combined.
R657's **45/135135 = 1/3003** is historical global-pairing arithmetic only.
R685's status is
`SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`; R684
remains the last edition of the series, and P38 unchanged and unevaluated. (Two
of the seven types have fallen away since: `*306-TA-JE` was one object entered
twice, and PU₂ at PK Za 16 is the beginning of a longer word.) Read
[`R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md);
the checked JSON is closed by
[`r685_site_conditioned_support_recalibration.schema.json`](schemas/r685_site_conditioned_support_recalibration.schema.json).

R686 is the latest standalone deployment-transport audit, not an interface edition and
not a replacement for R685's distinct R657 recalibration. It tests whether
R662's historical global syllabogram-control-like deployment description for
`*118` transports across artifacts, sites, and supports. Its primary method
control passes (minimum balanced accuracy **0.887804878049**; **0/100000**
joint label permutations; add-one **p = 0.000009999900**; Wilson upper
**0.000038413113**), but the strict 42-control support panel fails
named-logogram recall at **1/3**. (It took the tablets of Zakros for stone
vessels and says nothing of `*118`: R757.) The controlling status is
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`; the historical R662 description
is not robustly promoted/current. No sign class, value, reading, function, or
translation is promoted, the five linked R684 references remain
`OPAQUE`/`ABSTAIN`, and R684 remains the last edition of the series. Read
[`R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md);
the checked JSON is closed by
[`r686_artifact_site_deployment_transport.schema.json`](schemas/r686_artifact_site_deployment_transport.schema.json).

## Corrections

A correction must state the superseded claim, failure mode, corrected method,
affected downstream surfaces, and dependency impact. Old evidence remains in
the historical ledger but must be marked retired on current-state surfaces. What
has been withdrawn is listed at the end of [`../FINDINGS.md`](../FINDINGS.md).

R632 is such a correction layer for r629's provisional P12/P34 `SUPPORT`
labels. It preserves r629's text-only measurements, identifies the omitted
metadata scope and exact-trigger failure, and reclassifies the scores as
sensitivities. The original r629 result and r630 source adjudication remain in
place as cited evidence rather than being rewritten.
