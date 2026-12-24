# Translation status after R686

> **Overtaken (December 2026).** This page describes August 2026. What holds today is told in
> [`PAPER.md`](../PAPER.md). New work reads the corrected corpus,
> `data/corpus_current/linear_a_current.json`. The layers named below rest on the uncorrected text;
> in about a hundred of the 1,721 records the corrected corpus has other signs or numbers (HT 34:
> KI-RO 30, not 37). The newest edition in English is
> [`CORPUS_TRANSLATION_2026_09.md`](../CORPUS_TRANSLATION_2026_09.md), also made from the uncorrected
> text; [`TRANSLATION_EDITIONS.md`](TRANSLATION_EDITIONS.md) tells the editions apart.

## Current answer

The repository does not have a defensible word-for-word translation of Linear
A. It has an inherited whole-corpus functional rendering, a new source-critical
apparatus, and an evidence-first rebuild-only semantic-frame edition that keeps
sign content, encoded ordinal lineation, structure, attachment, lexical meaning,
and completeness separate. Display, review, and onomastic links are typed
provenance, not translations.

**These layers read the text as it stood in April 2026.** R664 to R686 were made
before the corrected corpus (R710). Of the 93 signs and words that R684 and
`CLEAN_CORE.md` list as undamaged and not understood, 28 are not so there: 14 are
broken, one was erased by the scribe, one had been entered twice, and twelve read
otherwise. For work on the older text use these layers in order:

1. `reports/r664/source_critical_alignment.json` for witness agreement and
   disagreement;
2. `reports/r679/source_family_alignment_calibration.json` and the detailed
   [`R679 source-family alignment note`](R679_SOURCE_FAMILY_ALIGNMENT.md) before
   treating computational-layer agreement as independent witness support or
   ordinal lineation as direct physical placement;
3. `reports/r680/display_span_provenance.tsv` before interpreting an English
   display label as source-linked;
4. `artifacts/r684/semantic_frame_v3_frontier.json` (rebuild locally) for the
   typed semantic edition/interface of August 2026, validated by
   [`schemas/r684_semantic_frame_v3_frontier.schema.json`](schemas/r684_semantic_frame_v3_frontier.schema.json);
   R684 overlays directly on R682, whose predecessor contract is
   [`schemas/r682_semantic_frame_v3_onomastic.schema.json`](schemas/r682_semantic_frame_v3_onomastic.schema.json),
   and reverses to it exactly;
5. [`R683's standalone orthographic calibration`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
   and its closed
   [`report schema`](schemas/r683_onomastic_selectivity_calibration.schema.json)
   before treating R682 homographs as name evidence; R683 is a companion, not
   an edition overlay;
6. [`R685's standalone site-conditioned recalibration`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md)
   and its closed
   [`report schema`](schemas/r685_site_conditioned_support_recalibration.schema.json)
   before using R657's support-association tail; R685 is a standalone
   site-conditioned companion, not an edition, and R657's 1/3003 is historical arithmetic rather than the
   current inferential headline;
7. [`R686's standalone deployment-transport audit`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md)
   and its closed
   [`report schema`](schemas/r686_artifact_site_deployment_transport.schema.json)
   before treating R662's historical `*118` deployment description as current;
   R686 is the latest standalone audit, not an edition;
8. `reports/r666/further_entry_audit.tsv` before asserting cross-line scope;
9. R667/R669 abstentions before assigning a clean-core role or numbered-sign
   value;
10. R670's material/domain failure before extrapolating structure across support
   types or scripts;
11. R674/R676/R677 before treating an English display label, source-confidence
   score, or cross-source stable spelling as a meaning; and
12. `CORPUS_TRANSLATION.md` only as the legacy inherited functional surface.

## What changed

| Round | Question | Result | Translation consequence |
|---|---|---|---|
| R664 | Do the committed witnesses align at sign, word, and line level? | Baseline↔SigLA 965/1,260 exact/boundary (76.59%); baseline↔Zolden 1,067/1,212 (88.04%); SigLA↔Zolden 1,062/1,175 (90.38%). In only some 30 to 40 of the 1,260 does SigLA read another sign; the rest of the difference is codes, unread signs and word divisions. | Cite apparatus events; do not silently choose a witness or turn boundary differences into sign substitutions. |
| R665 | Can the whole corpus be rendered without collapsing evidence types? | 1,721 records and 3,913 physical lines represented; diplomatic tokens are source-linked; inherited lexical and attachment conjectures are isolated and disabled. | Use five separate confidence axes and controlled structural paraphrases; no canonical rewrite. |
| R666 | Does an entity or commodity carry automatically into *Further entry for* lines? | Entity 0/76 held out; commodity 31/81 (0.383), no better than null; zero promotions. | Keep cross-line subjects and commodities empty unless separately evidenced. The test could not have found a carry-over: a scribe writes a name or a sign for goods when it changes. |
| R667 | Can target-free context assign broad roles in the clean core? | Macro-F1 gain 0.0021; balanced-accuracy gain 0.0025; TOTAL_OPERATOR recall 0; 93/93 abstain. | Do not backfill FUNCTION roles from surrounding layout. |
| R668 | Can the narrow masked-value method recover known Linear B values? | Held-out top-1 38/40; MRR 0.965; 38/38 selective accuracy; permutation p = 0.00009999. | The method has a positive control, but only within its narrow one-edit/overlapping-source domain. |
| R669 | Does the frozen method identify any Linear A numbered sign? | 22 signs × 61 candidates searched; zero provisional candidates after holdout, stability, and familywise gates. Only `*301` could have passed: the rule asks for support from 16 words, and the other 21 signs stand in 2 to 14 usable ones. | Diagnostic winners are not readings; every tested sign remains opaque/unvalued. |
| R670 | Does sign-blind administrative topology transfer across material or script? | Clay LOSO passes (gain 0.060), the transfer to sealings fails, that to vessels was not tested (24 of the 37 "vessels" with a number are the tablets of Zakros: R757); CH↔LA degree-preserving test abstains for missing exact-pair/domain metadata. | Do not generalize a clay structural model to other supports or treat the 32/60 aggregate as a rescorable same-language/role result. |
| R674 | Does each non-NONE lexical-confidence label carry typed lexical evidence? | 849 lines were non-NONE, but zero carry typed lexical-evidence references; 888 English trigger slots are display conventions or structural/function labels. | Set lexical semantics to NONE/not assessed; retain labels only with an explicit display class. |
| R675 | Is the 802/5,144 versus 772/4,942 SigLA discrepancy a decoder undercount? | No. The tracked 772/4,942 Marshal witness is structurally exhausted; the pinned extractor uses the same population definition for an absent 802/5,144 snapshot. Aggregate difference +30/+202; exact membership unreconstructable. | Treat the historical declaration as a superseded snapshot, not as missing rows or a reconstructed additive release. |
| R676 | Does R665 source confidence respect aligned-source evidence? | Sign-content sensitivity finds zero overstatements; 80 HIGH combined line-local labels have exact signs but non-invariant lineation and require HIGH→MEDIUM in the then-named placement construct. | Separate sign content from encoded lineation; never flatten exact signs and differing line indexes into one score. |
| R677 | Are R665 structural loci invariant across the directly linked source layers? | 624/781 exact-or-boundary (0.799); artefact-weighted 0.793; bootstrap 95% [0.751, 0.832]; substitutions 157/781. The strong gate fails. Of the 157 only 48 are other signs or another number of signs: 54 are marks of doubt, 48 two signs missing from the table of codes (PA₃, ZU), seven word divisions (R679). | The 157-slot queue is transcription review only (`NO_AUTOMATIC_CHANGE`), not role or meaning validation. |
| R678 | Can those controls be applied to the whole interface without rewriting science? | 1,721 records/3,913 lines/5,290 slots preserved. Sign content = 139/1,124/2,650 HIGH/MEDIUM/LOW; legacy placement construct = 343 HIGH, 829 MEDIUM, 2,741 NONE; 849 lexical labels reset to NONE/not assessed. | Historical v2 interface only; its placement construct is provenance in R681. The canonical translation remains untouched. |
| R679 | Are the aligned layers independent, and does placement terminology match the measured evidence? | They are dependent computational layers; Zolden is a derived compilation, not an independent epigraphic witness, and 0 independent witnesses were inspected. Strict encoded ordinal lineation = 192 HIGH / 980 MEDIUM / 2,741 NONE; 151 legacy HIGH→strict MEDIUM migrations are recommended. | R681 subsequently activates the axis and labels. Treat the dependence p-value as diagnostic only; do not infer epigraphic correctness or physical placement. |
| R680 | Can display labels be linked to exact diplomatic spans without becoming lexical evidence? | 897 refs on 849 lines: 91 exact / 3 boundary / 48 variant / 662 baseline-only / 93 no token-level comparison; 800 whole / 3 boundary / 1 mixed / 93 none. | Cite the typed span/status; aligned computational layers are not independent witnesses and lexical evidence remains zero. |
| R681 | Can the stricter apparatus become the active interface reversibly? | Semantic-frame v3 activates encoded ordinal lineation, preserves R678 placement as legacy provenance, attaches exactly 157 review-only annotations, and reverses exactly to R680/R678. | Use v3 for current lineation and review provenance; no alias, parser candidate, source reading, or semantic mutation is adopted. |
| R682 | Can onomastic material be exposed without creating readings or person/place decisions? | R644's screen detected no inventory-wide enrichment; 29 refs on 19 exact token spans / 11 surfaces keep 6 homograph types, 4 imported priors, 5 legacy dossiers, and 4 optional disabled bundles distinct. | Zero new person/place resolutions; registered anchors keep only upstream status. Lexical semantics NONE = 3,913; lexical refs = 0; 610 inherited + 4 optional = 614 total / 0 enabled. |
| R683 | Does the conventional label map's total homograph excess concentrate selectively in Linear B name slots? | In 100,000 orthography-preserving permutations, total homographs are 13 versus null mean 2.438690 (`p = 0.000019999800`), but union and both-digitization selectivity are not detected (`p = 0.115698843012` / `0.141268587314`). Digitization 1/2 split (`0.009059909401` / `0.695043049570`) is non-robust. 12 exact-name refs occupy 11 artifacts; cross-site validation is 0/6. | Standalone orthographic companion only: total overlap calibrates orthography, not meaning. It asked about names of persons alone; three of the shared words are names of places, which stand on the other side of its test. It adds no edition field. No reading, person/place class, sign value, translation, hypothesis, or affiliation is promoted. |
| R684 | Can the complete clean opaque frontier be exposed as exact, typed evidence without importing candidate labels or creating readings? | All 93 occurrences resolve to exact baseline loci: 85 types, 89 record/line loci, and 84 face-collapsed artifacts. Typed recurrence, support, codepoint, deployment, role/value-abstention, and blocker channels remain separate. Every frontier reading is `OPAQUE`, every role is `ABSTAIN`, and semantic mutations are zero. | At the end of August 2026 R684 is the current semantic edition/interface and overlays directly on R682; R683 remains outside the reversal chain. Typed blockers identify what evidence is missing, not sufficient conditions for a reading. |
| R685 | Does R657's support agreement remain unusual after preserving site/support dependence? | The post-discovery primary exact-site-pair-stratum exact, broad, and joint tails are all `3/15 = 0.2`. Named sensitivities are `9/1575 = 1/175 = 0.005714285714`, `15/1575 = 1/105 = 0.009523809524`, and `15/105 = 1/7 = 0.142857142857`; no p-values are selected or combined. | `SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`. Standalone calibration only; R684 remains the last edition of the series. R657's `45/135135 = 1/3003` remains historical arithmetic, not the current inferential headline. P38 stays live, unchanged, and unevaluated, but two of its seven types have fallen away since: `*306-TA-JE` was one object entered twice, and PU₂ at PK Za 16 is the beginning of a longer word. |
| R686 | Does R662's historical global `*118` deployment description transport across artifact, site, and support domains? | The primary method control passes: minimum balanced accuracy `0.887804878049`, `0/100000` joint label permutations, add-one `p = 0.000009999900`, Wilson upper `0.000038413113`. The strict non-HT Tablet-versus-non-Tablet panel has `42 = 39 syllabograms + 3 named logograms` controls and fails named-logogram recall at `1/3`. (R686 took the tablets of Zakros for stone vessels: the panel says nothing of `*118`, R757.) | `SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`. The primary result calibrates the method, not the target. R662's historical syllabogram-control-like description is not robustly promoted/current; no sign class, value, reading, function, or translation is promoted, and all five R684 references remain `OPAQUE`/`ABSTAIN`. |

## Source-critical limits

R664 directly decodes the committed `data/sigla/database.js` OCaml-Marshal
payload. R675 validates its complete balanced map and all canonical field-4
attestations: 772 documents and 4,942 sign occurrences (3,286 word-assigned).
Its canonical tracked SHA-256 is
`22902491c4edee9ebf7fb91edde8813c77c6d30237dff66a014b507fdf46f8e8`
(Git blob `d0787664fb0fb5a9cebdc311bf59d4d355467c29`). R664's frozen report called the
802/5,144 comparison `UNRESOLVED_SNAPSHOT_MISMATCH`; R675 supersedes that
classification with `HISTORICAL_SNAPSHOT_SUPERSEDED`. The historical raw
database (`cc624…`) and generated JSON (`7e215…`) are distinct absent
artefacts. The +30/+202 aggregate difference is therefore not an exact list of
additions: later derived tables only partially localize 30 absent IDs and 140
word-sign rows, leaving 62 signs and any edits unresolved under the
nested-addition sensitivity.

RILA Supplement 1 remains missing as a committed witness: the crosswalk has
zero rows. Its public totals must not be subtracted from the 1,721 database
records because the units and segmentation differ. A lawfully acquired edition
may contribute factual identifier mappings with page citations, but neither
edition text nor plates belong in git.

The open evidence requests are machine-readable in
`data/provenance/evidence_acquisition_queue.tsv`. It distinguishes ordinary
lawful acquisition from redistribution permission and records exactly which
factual, non-reconstructive derivatives may enter the repository. It also
tracks restricted INSCRIBE/pa-i-to surfaces and the exact CH↔Linear A pair
metadata required to rerun R670.

## Semantic-frame contract

Each line of the R684 semantic edition inherits six non-collapsed axes from
R681/R682 and may add typed opaque-frontier provenance. R683, R685, and R686 add no
line or root edition field:

- sign content;
- encoded ordinal lineation;
- structural role;
- cross-line attachment;
- lexical semantics; and
- completeness.

The active lineation axis reports agreement in encoded ordinal line indexes,
not direct physical placement. HIGH requires same-index evidence in both
aligned layers, MEDIUM covers a conflict or partial/single-layer same-index
evidence, and NONE means no informative ordinal comparison. It does not inspect
content or damage, and the R679 dependence p-value never feeds confidence. The
R678 physical-placement value survives only in `legacy_r678_interface`.
`HIGH` sign content is agreement among available aligned transcription/source
layers, which are dependent computational layers rather than independent
epigraphic witnesses.

The diplomatic surface is the actual baseline sign sequence, with damage,
uncertainty, ligatures, numerals, and dividers preserved. The inherited R653
functional prose is kept under a provenance-only legacy field. The default
renderer shows typed slots, not a fluent paraphrase. R680 display refs state
whether a label has an exact, boundary, variant, baseline-only, or unassessed
diplomatic relation. R682 onomastic refs point to exact token spans but are
explicitly non-lexical; imported anchors and legacy profiles do not resolve
person versus place. Name-shaped slots remain neutral `ENTITY/HEADING`
placeholders. Optional hypothesis-inclusive prose is always separately
named and cannot enable a hypothesis or change the conservative field.

## Promotion firewall

A future change may move:

- source uncertainty only through a cited witness or direct epigraphic audit;
- structural scope only through an object-grouped held-out test;
- a numbered sign toward a provisional value only after a frozen known-script
  positive control, support and margin thresholds, object/form-disjoint
  validation, stability checks, and familywise correction; and
- READ or lexical gloss only through independent evidence beyond these
  structural procedures.

No fluent paraphrase, exact Linear B homograph, registered prior, legacy
person/place profile, diagnostic winner, small
p-value without its effect-size gates, repeated token on one physical object,
or aggregate cross-script overlap without pair/domain metadata can promote a
claim.
In particular, R683's total-homograph `p = 0.000019999800` is an
orthographic-map calibration only. Its source-specific digitization split is
non-robust and cannot override the negative union/both endpoints.
R685's controlling exact-site-pair-stratum tail is `3/15 = 0.2`; all four
R685 nulls are post-discovery same-sample calibrations, not independent
confirmation. The three named sensitivity tails (`1/175`, `1/105`, `1/7`)
must remain separate, and the historical R657 `1/3003` must not be substituted,
selected, or combined. None licenses a support-conditioned function, reading,
value, gloss, translation, or affiliation claim.
R686's primary method-control result (minimum balanced accuracy
`0.887804878049`; `0/100000`; add-one `p = 0.000009999900`; Wilson upper
`0.000038413113`) is not a target-specific p-value. Its strict 42-control
support panel fails named-logogram recall at `1/3`, so
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN` controls. It cannot promote
R662's historical `*118` description, a sign class, value, reading, function,
or translation; the five linked R684 references remain `OPAQUE`/`ABSTAIN`.
