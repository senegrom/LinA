# R685: site-conditioned support recalibration

> **A record of August 2026 (added on 2026-12-24, R757).** It was made from the
> uncorrected text. Of the seven repeats of unread signs that it tests five are
> left in the corrected corpus. "Current" on this page means August 2026. What
> holds today is told in [`PAPER.md`](../PAPER.md).

> **Standalone site-conditioned companion.** R684 remains the current semantic
> interface. The later and latest standalone round is the post-discovery
> [`R686 artifact/site deployment-transport audit`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
> validated by its closed
> [`report schema`](schemas/r686_artifact_site_deployment_transport.schema.json).
> R686 tests a different deployment-transport question and does not replace
> R685's controlling interpretation of the legacy R657 support null.

R685 is a standalone calibration of the seven independent frequency-two types
first analysed in R657. It is not an edition overlay, a decipherment, or a new
semantic interface. **R684 remains the current semantic interface**, and R685
adds no field to it. R685 instead asks a narrower methodological question: how
unusual is the observed support agreement after the null model is conditioned
on the strong site structure of this small sample?

The answer changes the inferential interpretation, not the historical record.
R657's frozen global-pairing arithmetic remains reproducible as
`45/135135 = 1/3003`, but R685 supersedes that global result as the controlling
interpretation because the R657 null did not preserve site/support dependence.
Under the primary exact-site-pair-stratum null, the exact- and broad-support
tails are both **3/15 = 0.2**. This is a post-discovery, non-confirmatory
recalibration and supplies no evidence for a reading or function.

## Lineage and firewalls

R685 is report-only. Its lineage is therefore:

```text
R682 semantic edition -> R684 typed opaque-frontier interface

R683 standalone onomastic calibration companion
R685 standalone site-conditioned calibration companion
R686 standalone artifact/site deployment-transport audit
```

R685 is not inserted between R682 and R684 and does not participate in the
R684 -> R682 reversal. It performs no canonical-corpus write, no R684 edition
write, no source transcription change, and no semantic mutation. It promotes
no reading, value, role, gloss, translation, hypothesis, language affiliation,
support-conditioned function, or class verdict.

The R657 `function_candidate` labels and class-level verdict are deliberately
not imported into R685. They are neither outcomes nor explanatory labels in
the recalibration. The seven surfaces remain exact opaque type identifiers;
support labels are observed conditioning variables, not word meanings.

## Frozen population and source alignment

The population is the complete R656 set of **7 exact frequency-two types that
repeat on independent face-collapsed physical artifacts**. Each type has two
occurrences, so the analysis contains **14 artifacts/endpoints**. It is not a
selected subset of those seven types.

R685 begins from the checked R684 occurrence ledger, selecting exactly the 14
rows in `reports/r684/opaque_frontier_refs.tsv` whose
`r657_exploratory_evidence_id` is nonempty. It projects the R684 reference ID
and keys the type crosswalk by that R657 evidence ID plus normalized surface.
Each endpoint independently rejoins its exact R655 index and its pinned
baseline `(inscription_id, baseline_word_index_0based)` locator. The resulting
unordered per-type record, artifact, site, and support aggregates must equal
the R656/R657 source aggregates. R685 never positionally zips R657 semicolon
fields. The resolved surface alignment is **12 raw-exact plus 2 declared
subscript-normalized endpoints**.

All 14 endpoints have `BASELINE_FINDSPOT` provenance and occupy distinct
face-collapsed artifacts. The checked inventory preserves the R684 reference,
clean-occurrence, and recurrence evidence IDs beside the R657 exploratory
evidence ID. R657 candidate labels and verdicts are discarded before the
calibration. The observed type-level scores remain:

- exact-support matches: **6/7**; and
- broad-support matches: **7/7**.

The seven observed unordered site-pair signatures form five strata:

- Haghia Triada–Haghia Triada: 1 type;
- Arkhalkhori–Fourni: 1 type;
- Khania–Khania: 3 types;
- Kea–Palaikastro: 1 type; and
- Khania–Phaistos: 1 type.

Four types are same-site pairs and three are cross-site pairs. The exact
support mismatch is the vessel pair, whose endpoints are clay and stone; it is
a broad-support match because both are in the frozen `VESSEL` class. No site,
support, or broad-support label is inferred by R685.

## Primary controlling null

The designated controlling diagnostic for this post-discovery recalibration is
`PRIMARY_EXACT_SITE_PAIR_STRATUM`. It was not preregistered and is not
confirmatory. It conditions on the observed exact
unordered site-pair stratum and enumerates perfect matchings of the support
endpoints **within each stratum**. Strata are combined only by the Cartesian
product of their allowed matchings. This keeps exact site-pair structure fixed
rather than allowing a support-rich site to exchange endpoints with unrelated
sites.

Four strata contain one type apiece, so each has only one possible matching and
forces **3 exact-support and 4 broad-support matches before permutation**.
Only the **Khania–Khania (KH–KH)** stratum is informative. Its three types
contribute six endpoints: four roundel endpoints and two nodule endpoints at
both the exact- and broad-support levels. Six labelled endpoints have 15
perfect matchings. Three matchings pair the two nodules together and split the
four roundels into two roundel pairs; the other 12 produce one homogeneous
roundel pair and two mixed roundel/nodule pairs.

The primary is therefore maximally conditioned on the observed
label-to-site-topology assignment. It is a conservative post-discovery
diagnostic, not a prespecified exchangeability model.

After adding the fixed singleton-stratum contributions, the complete exact
null distributions are:

| Endpoint | Score : matching count | Observed score | Favorable / total | Exact tail |
|---|---:|---:|---:|---:|
| Exact support | `4:12, 6:3` | 6 | 3 / 15 | 0.2 |
| Broad support | `5:12, 7:3` | 7 | 3 / 15 | 0.2 |
| Joint exact and broad | observed thresholds jointly | 6 and 7 | 3 / 15 | 0.2 |

These are finite exact enumerations, not Monte Carlo estimates; there is no
add-one simulation correction. The primary result is therefore
`SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`, not
support-conditioned lexical or functional evidence. The 0.2 tail is a failure
to detect association beyond the conditioned strata, not proof that no
association or effect exists.

## Named sensitivity nulls

R685 also reports three explicitly named sensitivity analyses. They answer
different conditional questions and do not replace the primary result.

### `SENSITIVITY_COARSENED_SAME_CROSS_POOLS`

This is **coarsened observed same-site/cross-site endpoint-pool matching**.
Each endpoint stays in the binary pool of its observed pair: the eight
same-site endpoints are matched among themselves, and the six cross-site
endpoints are matched among themselves. Exact site identities are ignored
within those pools, and the two perfect-matching spaces are combined by their
Cartesian product. Pool membership describes the observed pair: a rematched
edge inside the same-site pool need not itself join equal sites.

For exact support, broad support, and their joint threshold, the favorable
tail is **9/1575 = 1/175**.

### `SENSITIVITY_EXACTLY_FOUR_SAME_SITE_EDGES`

This is **occurrence-level matching conditioned on exactly four same-site
edges**. All 14 endpoints retain their observed site and support labels. R685
enumerates global perfect matchings and keeps only those containing exactly
four site-equal edges, matching the observed count; it does not require the
observed exact site-pair signature multiset.

For exact support, broad support, and their joint threshold, the favorable
tail is **15/1575 = 1/105**.

This sensitivity and the coarsened-pool sensitivity each contain 1,575
matchings, but they are not the same ensemble: only 225 configurations overlap.
Equal denominators do not make their conditioning rules interchangeable.

### `SENSITIVITY_EXACT_SITE_PAIR_MULTISET`

This is **occurrence-level matching conditioned on the observed exact-site-pair
multiset**. All endpoints again retain their site and support labels, and the
accepted global matchings reproduce the observed multiset of unordered
site-pair signatures. Unlike the primary stratum-local null, endpoint-to-
signature assignment may change; in particular, any eligible Khania endpoint
may occupy the Khania–Phaistos edge.

For exact support, broad support, and their joint threshold, the favorable
tail is **15/105 = 1/7**.

This is the cleaner aggregate-topology comparator: it preserves the observed
site-pair multiset without freezing the observed endpoint-to-stratum
assignment. It remains a sensitivity and cannot override the primary.

The equality of the exact, broad, and joint fractions within each sensitivity
is an arithmetic coincidence of this frozen support configuration. The three
sensitivities are not interchangeable estimates of one probability. R685
reports every one of them, never selects the smallest, never reports a minimum
p-value, and never combines their p-values or treats them as independent
evidence. None is confirmatory: the population, support pattern, and need for
site conditioning were all identified post-discovery.

## R657 interpretation superseded, arithmetic retained

R657's global null randomly paired the 14 observed support endpoints without
preserving site structure. That calculation remains pinned for provenance:
both support scores had 45 favorable matchings among 135,135, or 1/3003. R685
does not rewrite that output or suggest its arithmetic was erroneous.

What R685 supersedes is the inference drawn from that null. Once the exact
site-pair strata are controlled, only KH–KH supplies permutation freedom and
the controlling tail is 0.2. The frozen R657 p-value must therefore not be used
to describe these seven types as a non-random label system, nor can it be
combined with the R685 primary or sensitivity tails. R684's downgraded R657
status remains appropriate provenance; R685 adds the sharper site-conditioned
reason for the ceiling.

## P38 remains live

R685 does not evaluate, cancel, or revise P38. Its status remains
`LIVE_FUTURE_EVIDENCE`, and its unit remains the first newly published,
independently adjudicated exact-token occurrence. The frozen broad-support
target is scored only after excluding another face of an already counted
object, a duplicate record, a source-contested reading, or a damaged or
uncertain exact-token identity.

P38 is the prospective test. None of the R657 or R685 permutations substitutes
for that new observation. Even a future P38 success would stay within its
registered support-conditioned function ceiling and would never supply a sound
value or lexical meaning by itself.

## Outputs and reproduction

The checked standalone outputs are:

- `reports/r685/site_conditioned_support_recalibration.json`;
- `reports/r685/site_conditioned_pair_inventory.tsv`;
- `reports/r685/null_distributions.tsv`; and
- `analysis/r685_site_conditioned_support_recalibration_results.txt`.

They are generated by:

```bash
python analysis/r685_site_conditioned_support_recalibration.py --write-reports
```

Generation must leave R684, R657, P38, the canonical corpus, and every pinned
input byte-identical. The outputs are a calibration audit, not a semantic
edition, candidate list, translation, or decipherment.
