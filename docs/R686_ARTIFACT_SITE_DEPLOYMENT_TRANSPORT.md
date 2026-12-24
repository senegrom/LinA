# R686: artifact/site-conditioned deployment transport

> **A record of August 2026 (added on 2026-12-24, R757).** It was made from the
> uncorrected text and took the 44 tablets of Zakros for stone vessels, as the
> digital text has them. So the table of supports below is wrong (24 of the 26
> places of `*118` are on tablets), and the panel that failed compared tablets
> partly with tablets. With the right supports `*118` stands on two other
> objects outside Haghia Triada, where the round asks for five: that panel can
> say nothing of it (counted afterwards). "Current" on this page means August
> 2026. What holds today is told in [`PAPER.md`](../PAPER.md).

> **Standalone post-discovery falsification audit.** R686 is not a semantic
> edition, an edition overlay, a decipherment, or a sign-class assignment.
> [`R684`](R684_TYPED_OPAQUE_FRONTIER.md) remains the current semantic
> interface. R686 asks only whether the historical R662 deployment description
> of `*118` transports across artifact-independent site and support domains
> under a newly specified model.

The checked outcome is
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`. The primary tablet-only
Haghia-Triada/non-Haghia-Triada control diagnostic passes, as do three named
comparators; the fourth, the strict non-Haghia-Triada Tablet/non-Tablet
sensitivity, fails its known-control gate. R686 is deliberately fail-closed:
that support sensitivity is enough to withhold even the maximum
deployment-compatibility description. It neither establishes nor rules out an
intrinsic sign class, because R686 never makes such an assignment.

## Lineage and question

R686 is a report-only companion to the current interface:

```text
R682 semantic edition -> R684 typed opaque-frontier interface

R683 standalone orthographic calibration
R685 standalone site-conditioned support calibration
R686 standalone artifact/site deployment-transport audit
```

R662 historically separated **57 known syllabograms** from **9 named
logograms** in a global sign-type deployment classifier and described `*118`
as syllabogram-control-like in that global feature space. R684 records the
essential limit: the global inventory-label statistic validates separation of
the control sets, not a per-sign replication for `*118`. The target was also
selected after that result was observed.

R686 therefore treats the R662 result as historical motivation, not a result
to reproduce or confirm. The R662 generator and feature ledger are not present
in the repository. The frozen report preserves its 57/9 control inventories,
seven target signs, 17 historical feature names, and target occurrence
headlines, but the exact historical extractor, scaling, folds, and feature
construction cannot be rerun byte-for-byte. R686 specifies a new nine-feature
transport model from source and labels it accordingly.

The seven frozen targets are all carried through every panel:

```text
*301  *306  *118  *314  *47  *333  *805
```

An underpowered target is reported as an abstention; it is never dropped from
the output. No minimum target result is selected and no p-values are combined.

## Exact frozen inputs

The checked manifest requires exact bytes for every input and for the
canonical-corpus sentinel:

| Input | SHA-256 |
|---|---|
| `data/lineara.xyz/LinearAInscriptions.json` | `cb3353688126f77f7f7af3059afed7cd582920fc03926b332057c639c333e660` |
| `reports/r661/priority_sign_deployment_modes.json` | `da216c82dff27532df3436fc2107618c38d930d555df6fc77c9b3235c091bc69` |
| `reports/r662/sign_deployment_classifier.json` | `28b87f4c76ff1f627296c42622dd1fb75ec096f445b3cbaa6e352ca8fb69143c` |
| `reports/r663/star118_function_dossier.json` | `66a347783371b288b9a4a81bec8d8479598416c312469fbabffbbbd26e41a0fd` |
| `analysis/r669_la_numbered_sign_masked_recovery.py` | `f821e2c312ebcd0e61a451615cf3f081efd02b0222a2f92c39801a2670b35605` |
| `reports/r679/transcription_review_queue.tsv` | `d79aa0f4bd225c785ffd40bd622b0d34ad33379f9cdd1730646f591a2b76a1e7` |
| `reports/r684/semantic_frame_v3_frontier_audit.json` | `954fd9d12580a9e38cb3da4c3c60a43ce1689a1fd1b1e4477d29d0f7ec084777` |
| `reports/r684/opaque_frontier_refs.tsv` | `462904bbb7706d0418492d91ddbaee08003242f70c905a024cd649b3b45215ed` |
| `CORPUS_TRANSLATION.md` | `71d0240b7e9113e80c3b53825894d0c2910718c5318602fac91c9c02b8fb2383` |

Generation hashes those inputs before and after evaluation. The canonical
translation file is only a read-only sentinel.

## Source alignment without the semantic translation layer

R686 reads the baseline's diplomatic transliteration tokens, parallel sign
tokens, record identity, site, and support. It never indexes
`translatedWords`; the checked report records **zero semantic translation-layer
accesses**. This separation is material rather than cosmetic: inherited
semantic replacements in that layer must not become features or target
identities in a deployment audit.

The baseline contains 1,721 records. Exactly one record-array exception is
known: `KNZg57b` has zero transliteration tokens and ten sign tokens. R686 does
not zip, infer, or manufacture transliterations from that unmatched array; it
records `NO_TRANSLITERATION_LAYER_ROWS_EXACT_AUDITED_SKIP`. Every other record
has aligned transliteration/sign-token arrays.

The rebuilt control-and-target occurrence ledger contains **6,051 rows**:

- **5,923** components preserve a `RAW_EXACT` source surface; and
- **128** use only the declared Unicode-subscript-to-ASCII identity mapping:
  `RA₂ -> RA2` (52), `PA₃ -> PA3` (45), `TA₂ -> TA2` (17), and
  `PU₂ -> PU2` (14).

The source surface is segmented before normalization, so those 128 rows cannot
be mislabeled as raw-exact. No fuzzy, edit-distance, damage-repair, or
decoration-stripping join is admitted.

The new raw-exact plus-component target counts are:

| Target | R686 occurrences | Frozen R662 headline |
|---|---:|---:|
| `*301` | 289 | 290 |
| `*306` | 23 | 23 |
| `*118` | 26 | 26 |
| `*314` | 6 | 6 |
| `*47` | 9 | 9 |
| `*333` | 3 | 3 |
| `*805` | 4 | 4 |

The sole difference is localized to KH42, baseline word index 2,
`*307+*301[`. R686 excludes the decorated component `*301[`; admitting that
near-match would restore the historical total of 290. Because the R662
generator is absent, R686 reports
`HISTORICAL_EXTRACTION_MECHANISM_NOT_BYTE_REPRODUCIBLE` rather than claiming to
have reconstructed the historical parser.

## The `*118` population

The exact `*118` inventory contains **26 occurrences in 24 records and 24
face-collapsed physical artifacts**, across seven sites and three exact support
labels. Its frozen position split is **3 standalone, 2 initial, 3 medial, and
18 final** occurrences.

| Site | Occurrences | Artifacts |
|---|---:|---:|
| Haghia Triada | 14 | 12 |
| Khania | 3 | 3 |
| Zakros | 3 | 3 |
| Arkhalkhori | 2 | 2 |
| Knossos | 2 | 2 |
| Papourou | 1 | 1 |
| Sitia | 1 | 1 |

| Exact support | Occurrences | Artifacts |
|---|---:|---:|
| Tablet | 21 | 19 |
| Stone vessel | 4 | 4 |
| Stone object | 1 | 1 |

These counts reproduce only the safe R663 census metadata. R686 does not
import the R663 function, suffix, candidate, or verdict fields.

## R669 physical-artifact semantics and domain separation

R686 imports the physical-object helper from the exact pinned R669 generator.
Its terminal-face rule collapses identifiers such as `HT9a` and `HT9b` to
`HT9` without damaging series identifiers such as `HTWa1001`. Across the full
baseline this gives **1,595 physical artifacts**, of which **104** combine
more than one record.

There are zero face-collapsed artifacts with heterogeneous site labels. There
is one artifact with heterogeneous support labels: `MA1a` and `MA1b` are
Malia three-sided-bar records, while `MA1c` is a Malia Tablet record. R686
therefore excludes the whole `MA1` artifact from every support-conditioned
panel. Before exclusion it is the sole physical-artifact overlap between the
strict Tablet and non-Tablet domains; after exclusion all transport panels
have **zero shared artifacts and zero shared `(sign, artifact)` scoring
units**. The full-corpus comparator deliberately reuses its one corpus pool and
is explicitly marked non-transport.

Within a sign and domain, occurrence vectors are first averaged within each
R669 physical artifact. Those artifact vectors then receive equal weight in
the sign-domain mean. Repeated tokens or multiple faces therefore cannot give
one object more total weight than another.

## R679 source-exposure sensitivity

The R679 review queue has **157 rows representing 111 unique inscription
records**. The named conservative sensitivity removes every occurrence from
all 111 records, symmetrically for controls and targets, before rebuilding the
primary panel's eligibility and scores. It is not an independent replication.

The exclusion join uses exact `inscription_id`, not the queue's `artifact_id`.
That distinction is required: 21 queue rows across 18 records have an
`artifact_id` spelling that differs from the exact R669-derived physical
artifact key. The queue field removes punctuation or changes case in examples
such as `HT123124` versus `HT123+124`; it is not a contracted artifact join for
R686.

Six of the 24 `*118` records occur somewhere in the queue:

```text
ARKH1a  HT122a  HT13  HT85a  HT99b  KH99
```

Those six are only the target-exposed subset, not the exclusion population.
None of their exact `*118`-bearing lines is itself queued. Whole-record removal
is therefore an intentionally conservative source-exposure analysis, not a
claim that those six target readings conflict. After all 111 records are
removed, the primary sensitivity contains **38 controls = 33 syllabograms + 5
named logograms**, while `*118` retains 8 Haghia-Triada Tablet artifacts and 5
non-Haghia-Triada Tablet artifacts.

## Nine-feature contract

Every occurrence contributes nine binary, fully specified features:

1. `standalone`;
2. `plus_compound`;
3. `initial_multi`;
4. `medial_multi`;
5. `final_multi`;
6. `followed_numeral`;
7. `preceded_numeral`;
8. `line_initial`; and
9. `line_final`.

`standalone` requires one hyphen segment containing one plus component.
Initial, medial, and final refer to the position of the target-bearing segment
inside a multi-segment hyphenated token. `plus_compound` is **segment-local**:
the target component must occur inside a plus-separated segment. A plus sign
elsewhere in the token does not set it. Thus `*118` in HT24b
`SI+ME-KI-*118` is not counted as a plus compound merely because the earlier
`SI+ME` segment contains `+`.

Numeral adjacency tests the immediate whole token on the same reconstructed
line. The pinned numeral census contains **1,667 tokens / 161 unique
surfaces**:

- 1,304 ASCII integers or simple fractions;
- 320 Unicode superscript fractions;
- 41 Linear A fraction sequences in `U+10740–U+1075F`;
- 1 Unicode vulgar fraction; and
- 1 Aegean number sequence in `U+10107–U+10133`.

There are no observed Aegean fraction-sequence tokens in `U+10140–U+1018F`,
though that class is defined. The audit also asserts that control identities
such as `PA3` and `TA2` are not numerals. Relative to an ASCII-only proxy, the
full policy changes 286 ledger rows, 50 signs, and 229 sign-artifact units;
the expanded classes are therefore analytically consequential. No support
indicator is included among the nine controlling features.

## Panels and eligibility

Known controls must occur on at least five face-collapsed artifacts in every
domain required by a panel. Target directions use the same five-artifact test
threshold. The checked panels are:

| Panel | Domains | Eligible controls | `*118` artifacts | Control result | `*118` result |
|---|---|---:|---:|---|---|
| `PRIMARY_TABLET_ONLY_HT_NON_HT_TRANSPORT` | HT Tablet / non-HT Tablet | 46 = 41/5 | 12 / 7 | pass | pass |
| `SENSITIVITY_ALL_SUPPORT_HT_NON_HT_TRANSPORT` | HT all supports / non-HT all supports | 59 = 53/6 | 12 / 12 | pass | pass |
| `SENSITIVITY_STRICT_NON_HT_TABLET_NON_TABLET_TRANSPORT` | non-HT Tablet / non-HT non-Tablet | 42 = 39/3 | 7 / 5 | **fail closed** | abstain |
| `SENSITIVITY_FULL_CORPUS_ARTIFACT_EQUAL_LOO_NON_TRANSPORT` | full corpus | 64 = 56/8 | 24 | pass | pass |
| `SENSITIVITY_R679_RECORD_EXCLUSION_PRIMARY_TRANSPORT` | primary domains after 111-record exclusion | 38 = 33/5 | 8 / 5 | pass | pass |

The strict panel is genuinely site-restricted: both support domains exclude
Haghia Triada. A rejected provisional construction compared non-Haghia-Triada
Tablets with non-Tablets from all sites and produced 43 controls = 39/4; its
extra named-logogram eligibility was site-confounded. R686 records the
rejection and uses only the strict 42-control panel.

The full-corpus panel is a historical artifact-equal comparator, not a
transport test. Its two displayed domains are the same pool by construction:
1,453 ledger artifacts and 4,698 sign-artifact units overlap. That intentional
identity must not be presented as cross-domain replication.

## Fold-wise fitting and the primary permutation gate

For a transport direction, R686 trains on one domain and tests the matched
sign vector in the other. Each held-out known control sign is excluded from
the training-only population-SD scaling fit and from both class centroids.
Scaling and centroids are therefore refit within every leave-one-sign-out fold;
the test-domain vector never helps fit them. Zero-variance training features
occur in no checked fold.

The primary control diagnostic uses the minimum of the two directional
balanced accuracies. The observed directions are:

| Direction | Balanced accuracy | Syllabogram recall | Named-logogram recall |
|---|---:|---:|---:|
| HT Tablet -> non-HT Tablet | 0.887804878049 | 0.975609756098 | 0.8 |
| non-HT Tablet -> HT Tablet | 0.939024390244 | 0.878048780488 | 1.0 |

The observed primary statistic is therefore **0.887804878049**. Its null is a
joint fixed-class-count label permutation over the paired domain vectors:
every permutation assigns the same permuted inventory label to a sign in both
directions, preserves 41 syllabogram and 5 named-logogram labels, and refits
the fold-wise scaling and centroids. The checked deterministic SplitMix64 run
uses **100,000 permutations**.

No permutation reached the observed minimum directional balanced accuracy:
**0/100,000 exceedances**. The report applies the add-one correction to the
Monte Carlo p-value only, giving
`1/100001 = 0.00000999990000099999`. The raw-exceedance Wilson 95% interval is
`[0, 0.00003841311258303963]`.

This is a positive-control separation diagnostic, not a target-specific
p-value for `*118`. The primary positive-control gate requires all four of:

- minimum bidirectional balanced accuracy strictly greater than 0.5;
- each class recall at least 0.5 in each direction;
- add-one label-permutation p-value at most 0.05; and
- raw-exceedance Wilson 95% upper bound at most 0.05.

All four primary requirements pass. The Monte Carlo p-value and interval are
not selected from the sensitivities and are not combined with a target rank.
The analysis remains post-discovery and non-confirmatory.

## Empirical fold-matched LOO compatibility ranks

Target compatibility is assessed separately from the control-label
permutation. For each held-out control fold, the target is rescored using the
same training fit with that control sign excluded. The held-out control's
nonconformity is then compared with the fold-matched target nonconformity.
R686 reports add-one empirical ranks for the syllabogram class, named-logogram
class, and the minimum distance to either class.

These are **post-selection empirical leave-one-out compatibility ranks, not
formal exchangeable conformal p-values**. The controls are sign types rather
than independent exchangeable observations, and `*118` was selected after the
historical R662 result. The five primary named-logogram controls also impose a
minimum named-logogram rank of `1/6`; that class can never be excluded.

For `*118`, the primary results are:

| Direction | Test artifacts | Point prediction | Syllabogram rank | Named-logogram rank | Overall rank | Gate |
|---|---:|---|---:|---:|---:|---|
| HT Tablet -> non-HT Tablet | 7 | syllabogram-control-like | 0.285714285714 | 0.5 | 0.297872340426 | pass |
| non-HT Tablet -> HT Tablet | 12 | syllabogram-control-like | 0.142857142857 | 0.5 | 0.148936170213 | pass |

Passing means only that the observed vector is compatible with the fitted
syllabogram-control geometry in that panel. It is not an intrinsic class,
sound value, reading, or lexical role.

## Why the final status is abstention

The maximum R686 status requires every named panel's known-control diagnostic
and both eligible `*118` directions to pass. The strict non-Haghia-Triada
support panel does not meet that requirement. In the Tablet-to-non-Tablet
direction its balanced accuracy is 2/3, but named-logogram recall is only
`1/3`, below the required 0.5. The reverse direction passes. R686 does not
average away, select around, or override the failed direction.

The strict panel therefore has `CONTROL_DIAGNOSTIC_FAIL_CLOSED`, its `*118`
result is an abstention, and the overall status is
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`. The passing primary result
cannot promote the historical R662 description through that failure.

## R684 frontier impact and claim ceiling

R686 rejoins exactly five R684 frontier references by inscription ID plus the
exact baseline global-word locator:

```text
R684-R000014
R684-R000040
R684-R000051
R684-R000064
R684-R000085
```

For all five, the physical artifact, site, support, line, token, transliteration
token, sign token, raw-exact surface status, baseline source path, and declared
join rule are checked. The resulting frontier-impact rows record the R686
abstention only. They do not write an R684 overlay or change the existing
`OPAQUE`/`ABSTAIN` interface state.

R686 permits no promotion of a sign class, sound value, function, structural
role, reading, gloss, morpheme, translation, or language affiliation. It
imports no R663 candidate dossier or semantic verdict, selects no minimum
p-value, combines no p-values, and performs zero source, corpus, canonical, or
semantic-edition writes. Even a hypothetical fully passing transport result
could establish only compatibility with a control deployment geometry, never
an intrinsic sign class or decipherment.

## Outputs and reproduction

The checked standalone outputs are:

- `reports/r686/artifact_site_deployment_transport.json`;
- `reports/r686/deployment_occurrence_ledger.tsv`;
- `reports/r686/control_transport_scores.tsv`;
- `reports/r686/target_transport_scores.tsv`;
- `reports/r686/frontier_impact.tsv`; and
- `analysis/r686_artifact_site_deployment_transport_results.txt`.

They are generated by:

```bash
python analysis/r686_artifact_site_deployment_transport.py --write-reports
```

Checked writes require at least 100,000 deterministic permutations. Smaller
`--allow-smoke` evaluations cannot write reports. Generation must leave every
pinned input, R684, and the canonical corpus byte-identical.
