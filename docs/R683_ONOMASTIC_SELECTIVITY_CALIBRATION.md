# R683: orthography-preserving onomastic-selectivity calibration

> **Added on 2026-12-24 (R757).** R644 and R683 asked about names of persons
> alone; the names of places stand on the other side of their tests. On the
> corrected corpus eleven words of three or more signs are written alike in
> both scripts. Three of them are names of places (PA-I-TO, SE-TO-I-JA,
> SU-KI-RI-TA), although place-like words are 45 of the 1,835 compared (p =
> 0.002, counted afterwards). For names of persons nothing is shown. Six of the
> other eight stand in the slots of names, but two of the rules behind those
> slots were written after *da-i-pi-ta* and *ki-da-ro* had been found missing
> (Zolden 2026); by the rules before that it is four of eight, about as many as
> chance gives. The verdict below is written into the script and not computed.
> "Current" on this page means August 2026, and the text is the uncorrected
> one. What holds today: [`PAPER.md`](../PAPER.md).

R683 asks whether the exact Linear A/Linear B homographs exposed by R682 are
selectively concentrated in Linear B name slots. It is a standalone calibration
report, not a new semantic-frame overlay. The current semantic edition/interface
is the later
[`R684 typed opaque frontier`](R684_TYPED_OPAQUE_FRONTIER.md), validated by its
closed
[`schema`](schemas/r684_semantic_frame_v3_frontier.schema.json). The latest
site-conditioned standalone companion is
[`R685 site-conditioned support recalibration`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md),
validated by its closed
[`schema`](schemas/r685_site_conditioned_support_recalibration.schema.json).
The latest standalone round is the post-discovery
[`R686 artifact/site deployment-transport audit`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
validated by its closed
[`schema`](schemas/r686_artifact_site_deployment_transport.schema.json).
R683 remains the orthography-preserving companion and changes no transcription,
reading, sign value, gloss, entity class, translation, hypothesis, or
language-affiliation claim.

The result has two deliberately separate parts:

1. **Total homography calibration:** the conventional Linear A sign-label map
   produces more exact Linear B homographs than the restricted remapping null.
   Thirteen are observed against a permutation mean of 2.438690
   (`p = 0.000019999800`). This is evidence about the conventional orthographic
   map only; it is not lexical or semantic evidence.
2. **Name-slot selectivity:** the excess does not preferentially concentrate in
   the Linear B name-slot pool. The union-name density contrast has
   `p = 0.115698843012`, and the stricter both-digitization contrast has
   `p = 0.141268587314`. R683 therefore detects no robust onomastic
   selectivity.

## Frozen populations and exact rebuild

The eligible Linear A population is the unchanged R644 population: 482 distinct
types of at least three conventional syllabic labels, using 54 normalized signs.
The union Linear B lexicon contains 4,166 words of at least three signs. R683
restricts this to the 1,835 words whose every segment is expressible with those
54 Linear A labels; 2,331 words are excluded as unavailable comparison
opportunities.

The 1,835-word pool contains 758 words present in at least one name-slot
digitization, 493 present in both, 265 whose name-slot status differs between
digitizations, and 1,077 stable-neither words. The observed 13 homographs split
as follows:

- six occur in the union name pool;
- four occur in both name-slot digitizations;
- two occur only in digitization 1;
- none occurs only in digitization 2; and
- seven are stable-neither.

The four both-digitization forms are `I-JA-TE`, `I-TA-JA`, `KI-DA-RO`, and
`PA-RA-NE`. `DA-I-PI-TA` and `TA-NA-TI` are digitization-1-only.

Before calibration, the generator hash-checks and rebuilds R682. Its checked
audit, catalogue, reference TSV, and result text reproduce exactly. The rebuilt
edition still has lexical semantics `NONE` on all 3,913 lines, zero lexical
evidence references, 614 hypotheses with zero enabled, and the same 29 R682
references. R683 adds zero edition fields.

## Orthography-preserving permutation null

The restricted null randomizes the conventional non-vowel label assignments
without destroying the most obvious written-form constraints. The five vowel
signs `A`, `E`, `I`, `O`, and `U` remain fixed. The other 49 signs are uniformly
permuted within their written-vowel classes:

- CV-A: 15 signs;
- CV-E: 9 signs;
- CV-I: 9 signs;
- CV-O: 4 signs; and
- CV-U: 12 signs.

Each replicate therefore preserves word length, vowel sequence, repeated-sign
pattern, the complete type and token populations, and the allocation of tokens
to records, physical artifacts, and sites. It does not assume that the
conventional labels are true Minoan phonetic values. It asks only how unusual
the observed conventional-label overlap is among maps with the same coarse
orthographic structure.

The checked run uses 100,000 replicates, seed `682683`, a specified SplitMix64
stream, rejection-sampled `randbelow`, and Fisher-Yates shuffling. This avoids a
runtime-owned randomization stream. Density contrasts are compared as exact
integer cross-products, so floating-point ordering cannot change exceedance
counts.

For every one-sided test, if `b` of `B = 100000` replicates are at least as
large as the observed statistic, the reported Monte Carlo value is
`(b + 1) / (B + 1)`. The interval is a Wilson 95% interval on that add-one
binomial sample. It describes Monte Carlo uncertainty at the fixed null and
seed, not uncertainty about historical identity or meaning.

| statistic | observed | null mean | null 2.5% / 50% / 97.5% | exceedances | add-one p | Wilson 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| total homographs `H` | 13 | 2.438690 | 0 / 2 / 6 | 1 | 0.000019999800 | [0.000005484684, 0.000072926108] |
| union-name selectivity | 0.001416031535 | -0.000429956502 | -0.003714020427 / -0.000537748999 / 0.003029278534 | 11,569 | 0.115698843012 | [0.113731100380, 0.117696109756] |
| both-digitization selectivity | 0.001614054516 | -0.000430710033 | -0.003714020427 / -0.000928505107 / 0.004056795132 | 14,126 | 0.141268587314 | [0.139123639277, 0.143441095056] |

The union contrast is the observed union-name match density minus the
stable-neither density: `6/758 - 7/1077`. The both-digitization contrast is
`4/493 - 7/1077`. The detected excess in `H` must not be substituted for either
selectivity result.

## Expressible-pool hypergeometric sensitivities

The exact hypergeometric screens condition on the 13 observed homographs and
ask whether their name-slot count is enriched relative to different declared
pools. Restricting the comparison to expressible words does not change the R644
null result.

| sensitivity | N | name K | homograph n | name k | one-sided p |
|---|---:|---:|---:|---:|---:|
| R644 full-pool union | 4,166 | 1,722 | 13 | 6 | 0.465139518956 |
| expressible union | 1,835 | 758 | 13 | 6 | 0.464325001644 |
| both digitizations, discordant treated as other | 1,835 | 493 | 13 | 4 | 0.478351027100 |
| both digitizations versus stable-neither | 1,570 | 493 | 11 | 4 | 0.471634056613 |
| digitization 1 | 1,835 | 610 | 13 | 6 | 0.238376626108 |
| digitization 2 | 1,835 | 641 | 13 | 4 | 0.720822993601 |

The both-versus-stable-neither sensitivity excludes the 265 discordant pool
words and their two observed homographs before testing. None of these exact
conditional screens detects name-slot enrichment.

## Paired digitizations

The two Linear B name tables are alternative digitizations of the same corpus,
not independent epigraphic witnesses. Agreement between them measures
extraction robustness only. Accordingly, R683 does not multiply their evidence
or describe four both-digitization matches as four independently replicated
readings.

The source-specific permutation views are:

| sensitivity | observed | null mean | exceedances | add-one p | Wilson 95% interval |
|---|---:|---:|---:|---:|---:|
| digitization 1 | 0.004121779859 | -0.000330512881 | 905 | 0.009059909401 | [0.008491214786, 0.009666320713] |
| digitization 2 | -0.001297438832 | -0.000435090089 | 69,504 | 0.695043049570 | [0.692182147324, 0.697888967544] |

The digitization-1 result is not reproduced in the second digitization, while
the union and both-digitization endpoints are negative. These source-specific
views are sensitivities, not independent confirmation or promotion endpoints.

## Physical-artifact and site holdout

The six exact name-slot types contribute 12 Linear A token references on 11
physical-artifact instances. The artifact rule strips a terminal `a` or `b`
only when it follows a digit, so `HT115a` and `HT115b` count as one physical
artifact. Three of the six name types recur on multiple artifacts. The seven
stable-neither types occupy eight artifact instances, with one type recurring
on multiple artifacts.

No exact homograph in either class occurs at more than one Linear A site. Thus
cross-site validation is 0/6 for the exact name-slot types and 0/13 overall.
These recurrence and holdout counts are descriptive because the sample is small
and post-selected; they are not additional independent hypothesis tests.

## Claim ceiling

R683's maximum claim is that the conventional mapping has a detectable overall
orthographic signal under its restricted remapping null, while no selective
concentration in Linear B name slots is detected. In particular:

- total homography is not lexical-semantic evidence;
- a Linear B name-slot label is positional evidence, not proof of a person or
  place;
- digitization agreement is not independent epigraphic replication;
- no exact name homograph has cross-site Linear A validation; and
- no reading, gloss, cognate, entity class, sign value, translation,
  hypothesis, or language affiliation is promoted.

The run performs zero canonical or source writes, zero semantic mutations, zero
entity resolutions, and zero hypothesis enablements. Its output contract is
`STANDALONE_REPORT_ONLY_NO_SEMANTIC_FRAME_OVERLAY`.

## Outputs and reproduction

The checked outputs are:

- `reports/r683/onomastic_selectivity_calibration.json`;
- `reports/r683/onomastic_selectivity_types.tsv`; and
- `analysis/r683_onomastic_selectivity_calibration_results.txt`.

The JSON report is validated with unknown properties rejected by the closed
[`R683 report schema`](schemas/r683_onomastic_selectivity_calibration.schema.json).

Rebuild them with:

```bash
python analysis/r683_onomastic_selectivity_calibration.py --write-reports
python -m unittest tests.test_r683_onomastic_selectivity_calibration
```
