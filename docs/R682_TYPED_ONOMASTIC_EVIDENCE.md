# R682: typed onomastic evidence overlay

> **A record of August 2026 (added on 2026-12-24, R757).** The edition that it
> describes was made from the uncorrected text, and the lists of names behind
> it hold entries that name no person (R757). "Current" on this page means
> August 2026. What holds today is told in [`PAPER.md`](../PAPER.md).

> **Reversible predecessor to the current R684 interface.** R682 remains a
> closed semantic-frame overlay, but the current semantic edition/interface is
> [`R684 typed opaque frontier`](R684_TYPED_OPAQUE_FRONTIER.md), validated by
> the closed
> [`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json). The
> [`R683 onomastic-selectivity calibration`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md),
> validated by its closed
> [`report schema`](schemas/r683_onomastic_selectivity_calibration.schema.json),
> is a standalone orthographic companion. The later standalone site-conditioned
> companion is
> [`R685 site-conditioned support recalibration`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md),
> validated by its closed
> [`report schema`](schemas/r685_site_conditioned_support_recalibration.schema.json).
> The latest standalone round is the post-discovery
> [`R686 artifact/site deployment-transport audit`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
> validated by its closed
> [`report schema`](schemas/r686_artifact_site_deployment_transport.schema.json).
> None adds edition fields or promotes a claim.

R682 adds a reversible provenance overlay to the R681 semantic-frame v3
edition. It does not decipher Linear A and does not change a transcription,
reading, sign value, gloss, grammatical analysis, translation, entity class,
or language affiliation.

## Controlling null screen

The overlay must be read under the R644 inventory-wide null screen. Of 482
eligible Linear A types, 13 had an exact conventional-transliteration
homograph in a 4,166-word Linear B pool; six of those 13 were in the
1,722-word name-slot subset. The one-sided enrichment probability was
0.4651395189560219. Neither length stratum detected enrichment (three-sign
types, 0.43210530689384674; four-or-more-sign types,
0.7886773048218927).

Exact homography is therefore provenance for review, not a reading, cognate,
or person/place result. The two Linear B indexes used here are digitizations
of the same Linear B corpus and are not independent epigraphic witnesses.

R683 subsequently strengthens that negative control. It observes 13 total
homographs against a restricted permutation mean of 2.438690
(`p = 0.000019999800`), but total overlap calibrates only the conventional
orthographic map. Union and both-digitization name selectivity remain
undetected (`p = 0.115698843012` / `0.141268587314`); the digitization-1/2
split (`0.009059909401` / `0.695043049570`) is non-robust. The 12 exact-name
references occupy 11 physical artifacts and 0/6 types have cross-site
validation. No R682 status or semantic field changes.

## Four separate evidence types

R682 never collapses the following types into one score:

1. `EXACT_LB_NAME_SLOT_HOMOGRAPHY`: six exact type homographs and 12 Linear A
   references. The catalogue records which digitization carries the typed
   name-slot row.
2. `REGISTERED_PRIOR_ANCHOR`: four labels already registered upstream and six
   Linear A references. These are imported priors, not R682 validations.
3. `R645_PROFILE_DOSSIER`: five legacy descriptive profiles and 11 Linear A
   references. Every dossier remains `LEGACY_PROFILE_REVIEW_ONLY`.
4. Optional person/place bundles: four root-level objects, all
   `OPTIONAL_NOT_ADOPTED` and disabled.

The first three types generate 29 references on 19 exact token spans and 11
surfaces. A token can have more than one typed reference; this is overlap of
provenance categories, not independent replication.

## Exact joins

Every reference starts from the committed baseline and joins by
`inscription_id` plus the global zero-based baseline word index. The generator
then verifies the derived one-based line number, local one-based token index,
transliteration token, and sign token against the R681 line. Surface-only joins
are forbidden. Each line has an `onomastic_evidence_refs` array, including an
empty array where no reference applies.

The checked TSV is a flattened index of the same 29 line-reference objects.
Its `lexical_evidence`, `semantic_mutation`, and `hypothesis_enabled` columns
are always `false`.

## Typed Linear B provenance

Name-slot and dossier support is read directly from these four committed TSVs:

- `data/external/zolden/lb_name_slots.tsv`
- `data/external/zolden/lb2_name_slots.tsv`
- `data/external/zolden/lb_lexicon.tsv`
- `data/external/zolden/lb2_lexicon.tsv`

The catalogue retains the source path and row key plus the source-appropriate
typed fields. R645 dossier prose is preserved only as legacy context and is
explicitly not used as typed source evidence.

The canonical hashes come from the committed Zolden manifest at commit
`e4d7a256f2ee6c646ebe8090f1bc00fe99b6bff6`. A hydrated external TSV is
accepted only when its bytes equal the manifest hash or when removing exactly
one terminal line feed produces that hash. Both accepted hydrations are
canonicalized to the same bytes and must generate the same checked audit.
The generator itself verifies these local canonical bytes and the committed
manifest. Remote Git blob identity was reported by the task's out-of-band
preflight and is recorded as such; the generator does not repeat a network
verification or use that report in an inference chain.

## Profile and damage firewalls

R645's corpus calibration is preserved as 318 counted-entry occurrences of
594 (0.5353535353535354). Its profiles cannot discriminate a person from a
place. `PA-I-TO`, a registered toponym prior, is the positive control showing
that a Linear A counted-entry profile is not an entity-class discriminator.

For `KN32a` `A-KA-TA`, R682 preserves
`r645_transliteration_damage_flag: false` and separately derives
`diplomatic_sign_damage: true` from the sign-token layer. The two fields refer
to different representations and must not be pooled.

For the `ZA8` and `ZA10a` dossiers, baseline support remains `Stone vessel`.
The R654 `Tablet` metadata correction is attached in a separate typed object
with its own source path and row key; it does not overwrite baseline support.

## Promotion firewall and reversibility

All 3,913 active lexical-semantic confidence values remain `NONE`, and all
structural-slot `lexical_evidence_refs` remain empty. The 610 inherited line
hypotheses remain disabled. The four optional R682 person/place bundles also
remain disabled, for a clearly separated combined inventory of 614 total and
zero enabled.

Removing the R682 root fields and every line's
`onomastic_evidence_refs` must reproduce the R681 edition byte-for-byte under
canonical JSON serialization. R682 performs no canonical translation write,
source-data write, or automatic promotion.

## Reproduction

```bash
python analysis/r682_typed_onomastic_evidence.py --write-reports --write-artifacts
python -m unittest tests.test_r682_typed_onomastic_evidence
```

Checked outputs are under `reports/r682/` and the compact console result is
`analysis/r682_typed_onomastic_evidence_results.txt`. The closed R682 machine
contract is
[`schemas/r682_semantic_frame_v3_onomastic.schema.json`](schemas/r682_semantic_frame_v3_onomastic.schema.json);
it inherits the R681 v3 base while requiring the typed R682 overlay fields. The
full generated edition, Markdown rendering, and audit are reproducible ignored
artifacts under `artifacts/r682/`.
