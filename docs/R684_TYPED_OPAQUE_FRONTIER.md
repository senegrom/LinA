# R684: typed evidence for the opaque frontier

> **Known faults (added on 2026-12-24, R757).** 146 of the 342 fractions stand
> in this edition as two whole numbers (½ as 1 and 2), and the text is the
> uncorrected one. In the corrected corpus 28 of the 93 signs and words below
> do not stand so: 14 are broken, two are gone and twelve read otherwise
> ([`CLEAN_CORE.md`](../CLEAN_CORE.md)). Of the 15 signs that R669 searched
> only `*301` stood in enough words to pass. Kept as a record; not for use. New
> work starts from `data/corpus_current/linear_a_current.json`; what holds
> today is told in [`PAPER.md`](../PAPER.md).

> **The last semantic edition/interface of the series (August 2026).** R684 is
> the reversible semantic-frame endpoint. R683 is the standalone orthographic
> companion. The later site-conditioned companion is
> [`R685 site-conditioned support recalibration`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md),
> validated by its closed
> [`report schema`](schemas/r685_site_conditioned_support_recalibration.schema.json).
> The latest standalone round is the post-discovery
> [`R686 artifact/site deployment-transport audit`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
> validated by its closed
> [`report schema`](schemas/r686_artifact_site_deployment_transport.schema.json).
> Neither later report adds edition fields or supersedes R684.

R684 is an evidence/provenance interface for the 93 occurrences in the R655
clean opaque frontier. It is not a decipherment, translation, lexical edition,
or sign-value proposal. Its purpose is to show, at each exact corpus locus,
which downstream controls have already been run, why the item remains opaque,
and what genuinely new external evidence would be needed to change that
status. These are typed blockers and provenance links, never automatic
"unlocks" or sufficient conditions for a reading.

R684 overlays **directly on R682**. It rebuilds and hash-checks the R682 typed
onomastic semantic edition before attaching frontier evidence. R683 remains a
standalone onomastic-selectivity calibration companion: it contributes no
semantic-frame fields and is not an intermediate edition in the R682 → R684
reversal chain.

## Exact source alignment

The target population is fixed by R655, but R684 does not join by a displayed
surface alone. Stage 1 starts from the R655 record and source surface and
requires a unique record-scoped `RAW_EXACT` or declared subscript-normalized
surface locator in the pinned `data/lineara.xyz/LinearAInscriptions.json`
baseline. Stage 2 resolves and preserves that baseline occurrence's global
zero-based word index, then validates the derived one-based line number,
one-based local token index, exact baseline transliteration token, and
corresponding sign token against the rebuilt R682 line. The result therefore
contains no unresolved surface-only join.

The resulting overlay contains:

- **93** occurrence references;
- **89** distinct record/line loci;
- **84** face-collapsed physical artifacts; and
- **85** exact types: **77 hapax types plus 8 frequency-two types**.

Comparison back to the frozen R655 token labels gives **89 raw-exact joins**
and **4 subscript-normalized joins**. The latter accept only the declared
typographic equivalence between Unicode subscripts `₂`/`₃`/`₄` and ASCII
`2`/`3`/`4`. This is not fuzzy matching, edit-distance matching, or a licence
to normalize another sign, spelling, segmentation, record, or locus. All 93
R682 line/token/sign validations remain exact after the target has been
located. Each occurrence preserves the unmodified `r655_source_token`, its
`surface_alignment_status` (`RAW_EXACT` or
`DECLARED_SUBSCRIPT_NORMALIZED`), and the closed
`surface_normalization_policy`; the diplomatic `transliteration_token` and
`sign_token` remain separate exact baseline fields.

Findspot provenance is also kept distinct from grouping metadata. The baseline
supplies a findspot for **92** occurrences across **26** known site strata; the
remaining occurrence uses the R655 `REST` group as an explicit fallback, not
as a literal findspot. Dependence summaries therefore contain 27 strata only
when that fallback group is included and labelled as such.

R656 is the controlling recurrence correction. R684 verifies that the complete
normalized R655 type set equals R656's complete 85-type set and that its
frequency partition is exactly 77 + 8. Seven of the frequency-two types repeat
on independent face-collapsed artifacts; the eighth repeats on faces of the
same physical object. A face repeat is retained as provenance but is not
silently counted as independent recurrence.

The checked input manifest pins R682 and the R655–R669 evidence products.
Hydrated external inputs used by the R682 rebuild receive exact before/after
raw-byte guards, while R682 retains its declared canonical terminal-line-feed
policy. `CORPUS_TRANSLATION.md` is a read-only hash sentinel throughout.

## Separate evidence channels

R684 keeps the following evidence classes typed and separate. They are not
summed into a confidence score or treated as independent votes.

### Clean occurrence and recurrence

R655 supplies the occurrence inventory only. Its superseded descriptions such
as “uncatalogued” or undifferentiated “unrepeated” are not imported. R656
supplies the corrected exact-type census and face-collapsed recurrence classes.
Every occurrence remains `OPAQUE`; recurrence alone supplies no meaning or
function.

### R657 support association: historical arithmetic, recalibrated by R685

R657 is integrated only as a safely reduced, post-discovery exploratory
association for the **7 independent frequency-two types / 14 occurrences**.
Six of the seven pairs share the exact support label, and all seven share the
broad support class. The frozen pairing tails are:

```text
exact support: 6/7
broad support: 7/7
exact p: 45/135135 = 1/3003
```

Those arithmetic results are preserved, but their original interpretation is
strictly downgraded. The repeated forms and their support association were
identified in the same clean-core sample, so this is not a held-out
replication. The global permutation null is also not site-calibrated: site and
support regimes are entangled in this corpus. The small tail therefore cannot
be read as independent semantic or functional evidence.

R685 subsequently supplies the controlling site-conditioned interpretation.
Its maximally conditioned, post-discovery exact-site-pair-stratum diagnostic
has exact-, broad-, and joint-threshold tails **3/15 = 0.2**. The three named
sensitivities are **9/1575 = 1/175**, **15/1575 = 1/105**, and
**15/105 = 1/7**; all four nulls are same-sample calibrations, and no p-value
is selected or combined. R657's 1/3003 therefore remains historical
global-pairing arithmetic, not the current inferential headline. R685's status
is `SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`.

The aggregate and per-type status is
`LEGACY_EXPLORATORY_ASSOCIATION_NOT_SITE_CALIBRATED`, with replication status
`EXPLORATORY_POST_DISCOVERY_ASSOCIATION_AWAITING_P38` and
`inferential_promotion_allowed: false`. Per-type evidence retains only the
attested surface, records, sites, exact/broad supports, the two support-match
booleans, the `individual_promotion: NONE_FREQUENCY_TWO` ceiling, the actual
independently verified `r656_recurrence_class`, and the `OPAQUE`/`ABSTAIN`
statuses. `NONE_FREQUENCY_TWO` is not relabelled as a recurrence class.
Occurrence references carry `r657_exploratory_evidence_id` on exactly the 14
eligible occurrences and `null` on the other 79.

R684 deliberately imports no R657 `function_candidate`, class-level verdict,
lexical characterization, or non-random-system prose. **P38 remains live**: it
will score the first newly published, independently adjudicated exact-token
occurrence against the frozen broad-support target, excluding another face of
an existing object, duplicate records, contested readings, and damaged or
uncertain token identities. The present 14 occurrences do not score that
future-evidence prediction.

### R658 codepoint status

R658 contributes **55 distinct numbered signs and 93 numbered-sign occurrence
links**. Of these, **48 signs / 86 links** have an empirical codepoint mapping;
the true crosswalk-gap population is **7 signs / 7 links**. At token level,
**84** frontier occurrences contain a numbered `*NNN` sign and **9** do not.

A codepoint mapping identifies an encoded sign label. It is not a sound value,
lexical reading, logographic meaning, or proof that two palaeographic forms are
identical. Conversely, a gap is a next-evidence requirement for the
Unicode/R620 codepoint crosswalk only; it is not a value, role, or reading and
does not permit one to be guessed.

### R661–R663 deployment evidence

The deployment-only channel covers **7 priority signs**, producing **38 sign
occurrence links on 36 target tokens**. These rows preserve the tested
distributional/deployment status from R661–R663, including the held-out R662
classifier and the separate `*118` dossier, but import no intrinsic sign class,
morpheme, syllable, or meaning. Repeated evidence about the same signs in the
same corpus is dependency context, not independent replication.

R686 subsequently rebuilds the frozen R662 controls and all seven targets at
artifact/site-conditioned resolution. Its primary method-control diagnostic
passes (minimum bidirectional balanced accuracy **0.887804878049**;
**0/100,000** label-permutation exceedances; add-one
`p = 0.000009999900`; Wilson 95% upper **0.000038413113**), but that is global
control-set separation, not a target-specific p-value. The strict
non-Haghia-Triada Tablet/non-Tablet panel contains **42 controls = 39
syllabograms + 3 named logograms** and fails because named-logogram recall is
only **1/3** in one direction. R686 therefore fails closed at
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`: R662's historical
syllabogram-control-like description for `*118` is not robustly promoted as a
current intrinsic sign class. All five linked R684 `*118` references remain
`OPAQUE`/`ABSTAIN`; no class, value, function, reading, or translation changes.

### R667 role abstention

R667 contributes exactly **93 `ABSTAIN` decisions**. Its global model gate
failed, so a conditional or locally attractive score cannot backfill a
structural role. R684 imports the abstention and reason, never a guessed role:
all 93 occurrences retain role status `ABSTAIN`.

### R669 value-search abstention and ineligibility

Among the 55 numbered signs present in the frontier, **15 were searched** by
the frozen R669 procedure and **40 were ineligible** for that procedure. The
searched subset contributes **49 sign links on 47 target tokens**. R669's full
familywise search comprised **1,342 candidate tests** and produced **zero
provisional candidate syllables**.

R684 imports no candidate syllable, ranking, model score, or near-winner. A
searched sign is an abstention; an ineligible sign is untested, not negative.
At token level the value-search statuses are **42 searched-only**, **5 mixed
searched/ineligible**, **37 all-ineligible**, and **9 without a numbered-sign
channel**. These are abstention/eligibility descriptions, not candidate-value
votes. Across the occurrence interface, the numbered-sign channel is therefore
`numbered_sign_value_status: UNVALUED` on **84** tokens and
`NOT_APPLICABLE_NO_NUMBERED_SIGN` on the remaining **9**.

### Next-evidence blockers, not unlocks

R684 derives a typed next-evidence blocker for every numbered-sign link and a
separate no-numbered-sign requirement for every token outside that channel.
The token-level summary is **7 codepoint-gap**, **42 mapped searched-only**,
**5 mapped mixed searched/ineligible**, **30 mapped ineligible-only**, and
**9 no-numbered-sign-channel** occurrences. The detailed catalogue contains
**102 blocker links**: 93 numbered-sign occurrence links plus 9 no-numbered
token requirements. The 30 mapped-ineligible blocker count is smaller than the
37 all-ineligible value-status count because the other 7 tokens carry the
higher-priority codepoint-gap blocker.

The interface exposes these only through `next_blocker_evidence_ids`,
`next_blocker_classes`, and `token_blocker_summary_status`. A blocker describes
what evidence is missing. Resolving it is not sufficient for a reading and
never causes an automatic promotion. In particular, a codepoint-gap blocker
can be resolved only at the Unicode/R620 codepoint-crosswalk level, never as a
value, role, or reading; searched-value abstentions require new object-disjoint
support and an independent semantic anchor with familywise revalidation;
ineligible signs first require genuinely independent attestation; and role
review still requires new object-disjoint role evidence with grouped
revalidation.

## Dependency context and claim ceiling

R655, R656, R657, R658, R661–R663, R667, and R669 are linked analyses of the
same frozen corpus and, in several cases, the same selected frontier. Their
rows explain different aspects of the evidence state; they are not eight
independent confirmations. In particular:

- R656 corrects and types the R655 recurrence population;
- R657 is conditioned on the frequency-two subset discovered in that same
  population, uses a global label-pairing null that preserves neither site nor
  support dependence, includes four same-site pairs among seven, and awaits
  the genuinely prospective P38 observation;
- R658 and R669 address overlapping numbered-sign populations;
- R661–R663 and R669 reuse deployment information about some of the same
  signs, and R662's global sign-type statistic is not per-sign replication;
- R667's grouped folds use the same Linear A corpus and its occurrence
  decisions apply to the already selected 93 targets; and
- R669's two Linear B digitizations represent one corpus, not two independent
  witness populations.

The R657 tail, recurrence counts, codepoint links, deployment links, role
abstentions, value-search outcomes, and blocker links must therefore never be
multiplied, pooled, or counted as independent votes. R657's frequency-two
selection is post-discovery, its seven pairs come from the same frozen Linear A
baseline and R655/R656 sample, and its four same-site pairs make the lack of
site calibration material rather than cosmetic. P-values are not combined
across these channels.

R683 is also only a standalone companion calibration, not an independent vote
for an R684 token. No R684 evidence reference represents a newly inspected
independent epigraphic witness. A small p-value, codepoint mapping, repeated
form, deployment resemblance, or search ranking cannot cross the lexical,
role, or value firewall.

R685 is likewise a standalone post-discovery companion, not an independent
vote or an edition layer. It changes the interpretation of R657's global null,
not any R684 occurrence, status, or field. P38 remains live, unchanged, and
unevaluated.

## Reversal and promotion firewalls

R684 preserves the complete R682 interface and adds typed root context,
catalogue objects, and per-line `opaque_frontier_refs`. Removing those fields
and restoring the saved R682 identity reproduces the R682 canonical JSON
**exactly**: the R684 -> R682 reversal is byte-identical. R683 is absent from
this projection because it never created an edition overlay.

The rebuilt edition retains all upstream negative invariants:

- lexical semantics are `NONE` on all **3,913** lines;
- typed lexical-evidence references remain **0**;
- inherited line hypotheses remain **610 / 0 enabled**;
- optional R682 root hypotheses remain **4 / 0 enabled**;
- the combined inventory remains **614 / 0 enabled**;
- every frontier reading remains `OPAQUE`;
- every frontier role remains `ABSTAIN`;
- numbered-sign values remain `UNVALUED` on 84 targets and not applicable on
  9; and
- R657 function candidates/verdicts and R669 candidate syllables imported into
  the edition remain **0**.

Generation performs zero canonical-translation writes, zero source writes,
zero semantic mutations, and zero reading, role, value, gloss, translation,
hypothesis, transcription, or affiliation promotions.

## Safe rendering

The default R684 renderer is intentionally less expressive than the underlying
audit catalogue. Its frontier whitelist is `transliteration_token`,
`reading_status`, `role_status`, `numbered_sign_value_status`,
`next_blocker_classes`, and `next_evidence_requirements`. Thus it may show only
the exact attested token, `OPAQUE` reading status, `ABSTAIN` role status,
`UNVALUED`/not-applicable numbered-sign status, and typed next-evidence
requirements. It never
describes a blocker as sufficient for reading and never renders an R657
function label or verdict, an R669
candidate syllable or score, or a fluent conjectural paraphrase. The inherited
R682 diplomatic and evidence-first lines remain visible unchanged.

This makes R684 a navigable statement of ignorance: it tells a reader exactly
what is known about the remaining frontier without making the frontier appear
translated.

## Outputs and reproduction

Checked outputs are:

- `reports/r684/semantic_frame_v3_frontier_audit.json`;
- `reports/r684/typed_opaque_frontier_catalogue.json`;
- `reports/r684/opaque_frontier_refs.tsv`; and
- `analysis/r684_typed_opaque_frontier_results.txt`.

The full JSON edition, safe Markdown rendering, and audit mirror are
rebuild-only artifacts under `artifacts/r684/`.

```bash
python analysis/r684_typed_opaque_frontier.py --write-reports --write-artifacts
```

No output of this command should be described as a word-for-word translation
or decipherment of Linear A.

For the current inferential reading of the embedded R657 support-association
provenance, continue to
[`R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md).
