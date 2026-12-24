# Decipherment programme after r573

> **The programme of August 2026, kept as its record.** What holds today is told in
> [`PAPER.md`](../PAPER.md). All rounds on this page read the text as it stood before our
> corrections; new work reads `data/corpus_current/`. Some sentences that later rounds have
> corrected are marked; for the others see [`START_HERE.md`](../START_HERE.md), "The record", and
> the end of [`FINDINGS.md`](../FINDINGS.md).

## Strategic conclusion

The project has already run broad language-family, etymological, and phonetic
proposal batteries on the frozen 1,721-record corpus. Structural and class-level
hypotheses sometimes survive controlled nulls; specific lexical readings of
opaque forms have not (most of those tried could not have: R688). Repeating
unconstrained cognate searches would increase the look-elsewhere problem faster
than it increases information.

The next programme therefore used **new or revised evidence under a frozen
model**. Its first phase is `r617`–`r621`; registered formula/morphology controls
and 2026 source audits continue through `r686` (with intentional gaps
and parallel registered scripts in several batches). These rounds are complete at the
resolution of the currently inspected evidence. They improve provenance and
future testability but move no r573 headline.
Rounds from `r687` on (the September 2026 reevaluation and the rounds after it)
are recorded in [`REEVALUATION_2026_09.md`](REEVALUATION_2026_09.md), not in
this roadmap.

Direction since 2026-12-22, by the user's decision: no further round only
corrects details of the corpus, unless a new source turns up. The time goes
into tests of the main claims. Section 46 of the reevaluation document names
the candidates.

## Adjudicated status

| Round | Implemented task | Result |
|---:|---|---|
| `r617` | Exact public-upstream corpus delta plus pre-retraining scoring of all 35 r563 predictions | **0 added / 0 removed / 6 transcription changes / 53 metadata changes / 0 recurrence crossings.** Only the re-edition class `FC-H` fires. Three registered predictions require their named tests; none is automatically scored support, contradiction, or underpowered. |
| `r618` | KN Zg 58 rational constraint solver | **Non-identifiable.** Six distinct but anonymous fraction signs leave all `6! = 720` relative orders possible; no value is inferred. |
| `r619` | KN Zg 57 iconographic adjunct hypotheses tested out-of-sample against frozen corpus compounds | PA→vessel and KA→textile are underpowered. RU→vessel is strongly enriched at token level but occurs on only **one distinct vessel base**, so it remains a clustered follow-up lead rather than a semantic reading. |
| `r620` | Empirical transliteration ↔ Unicode-codepoint crosswalk, ambiguity flags, and manual KN Zg 57/58 observations | **267 rows / 260 labels / 262 codepoints**; seven one-to-many label mappings and five many-to-one codepoint mappings are retained rather than collapsed. Nine of ten KN Zg 57b glyphs receive provisional suggestions from training data that excludes all KN Zg 57/58 records. |
| `r621` | Recurrence-threshold queue and six-gate lexical promotion audit | **0 evidence increases / 0 threshold crossings / 0 function retests / 0 READ candidates / 0 promotions.** |
| `r623`–`r624` | Direct audit of the 2026 offering-formula and terminal `-JE` proposals | Formula order is real (16 documents / 50 comparisons / 0 inversions); `-JE` is an unnamed non-counted edge/relational candidate, not a named case or reading. (On the corrected corpus five words end in `-JE`, each once: too little for an ending, R757.) |
| `r625`–`r628` | Source robustness, deletion grammar, morphology/productivity, isolated-label, and formula-gap controls | No general paradigm, productive affix, gap token, or isolated-label meaning passes all registered gates; global held-out productivity is 0/100. (The gates would have missed Greek endings too: R688, R723.) |
| `r629` | Text-only FC-H named tests plus P36 registration | Useful measurements (17/26 closure, 6 upward edits, stable raw order), but the provisional P12/P34 `SUPPORT` labels are reclassified by r632 because r629 omitted metadata effects and the exact event thresholds did not fire. |
| `r630` | Compiled-edition correction adjudication and P36 blindness amendment | HT119 is reported as GORILA-edition-anchored through the external compilation; five corrections remain unadjudicated in-repo (since then all six have been found in the printed edition: R715 to R731); the known HT27a counter-instance is pre-declared and excluded from future blind P36 scoring. |
| `r631` | June 2026 SigLA Theran face/physical-object reconciliation | 7 face records / 6 objects / 1 exact object / 5 conflicts / 1 split object; source overlay only. |
| `r632` | Exact downstream sensitivity plus P12/P33/P34 adjudication | All three registered triggers remain unmet. P12 moves 16/26 to 17/27 inside its bound (16 of 27 on the corrected corpus, 59%, below it: R757); P33 remains 4/4; P34 archive order and scale remain stable. |
| `r633` | Direct audit of 31 named hypotheses in *The Wor(l)ds of Linear A* | 60/70 cited forms reproduce; only 6/7 central-root forms literally contain `I-*301`; VSO/acrophony are not identified. The four-site roundel `A-` result is no lead: `A-` is no commoner on roundels than elsewhere (4 of 61 first words against 77 of 499), and its p of 1.9e-6 was circular (corrected on 2026-12-24, R757). |
| `r634` | Rights-aware drawing/static-image/3D evidence audit | 7 drawing checks, 2 static checks, 2 3D metadata checks, 0 direct 3D checks/autopsies; no protected asset redistribution. |
| `r635` | SigLA 2026 remainder reconciliation and correction queue | 4 exact / 8 conflicts / 1 label-scheme-open / 5 extraction gaps; baseline unchanged. |
| `r636` | Current-source correction and recent-results audit | 18 exact AB21/AB22 family corrections across 14 documents; KH101 resolved in favour of the populated record; 1,378-row damage sidecar; no lexical, phonetic, grammatical, or affiliation promotion. |
| `r664`–`r670` | Source-critical alignment, typed semantic frame, scope/role controls, and known-script/domain-transfer tests | Witness differences are explicit; cross-line carry, masked role prediction, Linear-A sound transfer, and the transfer to sealings do not pass their promotion gates. (The carry-over could not have been found by this test, of the 22 numbered signs only `*301` could have passed, and the transfer to vessels was not tested, since most of them are the tablets of Zakros: R757.) R665 remains a frozen first-edition interface. |
| `r674`–`r678` | Detailed provenance, snapshot, confidence, and cross-witness alignment followed by the historical v2 interface | 849 legacy lexical-axis lines have 0 typed lexical references; R675 resolves the committed 772/4,942 SigLA payload as complete and the absent 802/5,144 declaration as a superseded snapshot; 80 exact-sign cases have differing lineation; the strong R677 invariance gate fails and yields a 157-slot review queue. R678 performs no promotion or canonical rewrite. |
| `r679` | Source-family dependence, queue-nuisance, and encoded-lineation calibration | The three aligned computational layers are dependent rather than independent epigraphic witnesses; 0 independent witnesses were directly inspected. All 157 queue rows remain review-only, and strict encoded ordinal lineation is 192/980/2,741 HIGH/MEDIUM/NONE. |
| `r680` | Typed display-to-diplomatic span provenance | Exactly 897 slots on 849 lines receive typed span links: 91 exact / 3 boundary / 48 variant / 662 baseline-only / 93 without token-level comparison. Lexical evidence remains empty. |
| `r681` | Evidence-first semantic-frame v3 migration | Encoded ordinal lineation becomes active; the R678 placement construct is retained only as legacy provenance; 157 transcription/apparatus-review annotations and all R680 references are preserved under exact reversal gates. |
| `r682` | Typed onomastic-provenance overlay under the R644 null | 29 references cover 19 exact token spans / 11 surfaces; zero new person/place resolutions, optional bundles disabled, imported anchors upstream-status-only, and no reading or lexical meaning promoted. |
| `r683` | Standalone orthography-preserving onomastic-selectivity calibration | Total homographs are 13 versus null mean 2.438690 (`p=0.000019999800`), but union/both name selectivity is not detected (`p=0.115698843012` / `0.141268587314`); source split is non-robust, 12 refs occupy 11 artifacts, and cross-site validation is 0/6. R683 is a companion, not an edition. |
| `r684` | Typed opaque-frontier semantic interface | R684 overlays directly on R682 and resolves all 93 clean-frontier occurrences to exact loci (85 types / 84 artifacts). Evidence channels and next-evidence blockers stay typed; every target remains OPAQUE/ABSTAIN and semantic mutations are zero. R684 is the last semantic edition/interface of the series, made from the uncorrected text; R683 remains a standalone companion. |
| `r685` | Standalone post-discovery site-conditioned recalibration of R657 | Primary exact-site-pair-stratum exact/broad/joint tails are 3/15 = 0.2. Named sensitivities are 9/1575 = 1/175, 15/1575 = 1/105, and 15/105 = 1/7; none is selected or combined. Status is `SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`; legacy R657 1/3003 is historical arithmetic only. |
| `r686` | Standalone post-discovery artifact/site deployment-transport audit of R662's historical `*118` description | Primary method control passes (minimum balanced accuracy 0.887804878049; 0/100000; add-one p = 0.000009999900; Wilson upper 0.000038413113), but the strict 42-control support panel fails named-logogram recall at 1/3 (it took the tablets of Zakros for stone vessels and says nothing of `*118`: R757). Status is `SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`; no class, value, reading, function, or translation is promoted, and five R684 refs remain opaque/abstain. |

## r617 — authoritative corpus delta and frozen predictions

The round performs these steps in order:

1. compare the frozen baseline with an explicitly pinned candidate snapshot;
2. apply only exact identifiers or the committed artefact crosswalk;
3. publish every added, removed, transcription-changed, and metadata-changed
   record;
4. identify lexical types crossing recurrence thresholds 2, 3, 5, and 10;
5. extract the structured 35-entry `r563` prediction ledger without executing
   its historical hard-coded path logic;
6. classify additions separately from corrections/re-editions; and
7. mark a prediction `TRIGGERED_REQUIRES_NAMED_TEST` whenever its registered
   find class fires but its own unit-of-analysis test has not yet been run.

The pinned public snapshot contains no new record. Its six transcription and 53
metadata changes are therefore classified as **FC-H re-editions**, not as new HT
or non-HT tablets. A generic count of changed records is not a valid power proxy
for triggers defined in documents, hands, entries, signs, or slot pairs.

The upstream JavaScript contains two conflicting `KH101` entries. The parser's
default is fail-closed. The pinned workflow reproduces JavaScript `Map`
last-value semantics only under an explicit option and records both value hashes,
source positions, and differing fields in
`reports/r617_upstream_duplicate_keys.json`.

A new record is never counted as confirmation merely because it looks
compatible. The full RILA-S1 document-level crosswalk must be built from the
edition itself; database-record totals are not subtracted from physical-document
totals.

## r618 — KN Zg 58 fraction constraints

The solver treats each sign as an unknown rational variable, accepts explicit
`<`/`>` relations and secure anchors, counts consistent relative orders, and can
enumerate assignments on an audit-only finite rational grid.

The current preliminary publication does not identify the six signs or state
which spatial direction corresponds to increasing value. Therefore all `6! =
720` relative rank assignments remain possible. The robust `J = 1/2` anchor
cannot constrain an anonymous sequence. This negative result is substantive: it
prevents the physical layout from being over-read as a numerical scale.

The script is ready to consume the exact sign IDs, restorations, and ordering
relations when a full edition becomes available.

## r619 — KN Zg 57 metope-supervised broad classes

The intake hypotheses associate `PA` and `RU` with the broad vessel class and
`KA` with the broad textile class. The test corpus excludes KN Zg 57 and asks
whether each adjunct is enriched on the same broad object class among
pre-existing compounds.

The result is deliberately cluster-aware in its interpretation:

- PA→vessel and KA→textile are underpowered;
- RU→vessel has an extreme token-level Fisher screen, but the seven target
  tokens all instantiate one independently classified vessel base; and
- repeated tokens are not independent observations.

Promotion would require recurrence on at least two independently classified
target bases and a document/base-clustered test that reproduces the effect. A
single-base effect remains an orthographic or local spelling fact. No result
supplies a sound value, concrete commodity gloss, or affiliation evidence.

## r620 — allographs before phonetics

Exact, damage-free token pairs in `transliteratedWords` and `words` generate an
empirical sign/codepoint table. The output distinguishes:

- stable one-to-one mappings;
- one canonical label with multiple codepoints;
- one codepoint used for multiple catalogue labels; and
- qualitative manual observations not representable in Unicode.

The differing `A`, `KA`, and `A+KA` forms associated with KN Zg 57 and KN Zg 58
are retained as hand/allograph evidence rather than normalized away. Glyph-only
suggestions for `KNZg57b` are trained after excluding **every KN Zg 57/58
record**, require a unique mapping above a recurrence gate, and remain
provisional pending the full epigraphic edition.

The empirical inventory currently exposes seven allograph-candidate labels and
five catalogue-alias/ambiguous codepoints. Neither class is silently merged.

## r621 — recurrence-gated lexical work

A form enters the queue when its count increases or crosses a registered
threshold. It is then tested against six gates:

1. epigraphic sign identity is secure;
2. sign values are independently defensible;
3. a reproducible internal paradigm exists;
4. at least two independent lexemes obey one sound correspondence;
5. the full searched set survives look-elsewhere correction; and
6. the reading predicts a held-out semantic or distributional fact.

The pinned public revision creates no count increase and no standard threshold
crossing. Passing internal gates could justify a function-level follow-up.
Passing all six would create only a human-review READ candidate; the script
performs zero automatic READ promotions.

## r623–r628 — formula and morphology stress tests

The fixed offering-formula family order survives, while successor, deletion,
gap, and segmentation tests block turning that order into a sentence-level
translation. Terminal `-JE` has a reproducible edge/non-counted distribution
(on the corrected corpus five words, each once: R757),
but Thera sensitivity, underdotted-source loss, corrected triplet tests, and
held-out productivity all prevent a named case or general inflection claim.
The two parallel controlled batches are summarised in
`reports/batches/R625_R628_SOURCE_ROBUSTNESS_SUMMARY.md` and
`reports/batches/R625_R628_SUMMARY.md`.

## r629–r630 — useful calibration, qualified scoring

R629 applied the six transcription substitutions and reproduced the frozen
arithmetic instrument. Its 17/26 closure cell, six upward edits, stable raw
archive order, and two tighter touched residuals remain valid descriptive
measurements. Its P12/P34 `SUPPORT` labels do not: the run omitted the 53
metadata changes and scored the coarse FC-H routing event even though the exact
r563 triggers were absent. R632 records this as an explicit reclassification,
not a deletion of the earlier ledger.

R630 records HT119 as GORILA-edition-anchored through the external
compilation, leaves the other five corrections unresolved at the available
in-repo image/sign resolution (all six have been found in the printed edition
since: R715 to R731, places in `data/corpus_current/changelog.tsv`),
and pre-declares an HT27a correction that would move its residual away from
closure. Those source findings and the append-only P36 blindness amendment are
retained unchanged.

## r631–r636 — source overlays, exact triggers, and current corrections

SigLA is represented as a face-to-physical-object overlay rather than a silent
replacement corpus. Its changes are propagated separately from the public
lineara.xyz corrections through P12, P33, P34, terminal `-JE`, formula order,
and archive-size sensitivities. None of the registered prediction triggers
fires.

The 2026 AURA volume is then audited claim by claim. Shared sequences and the
formula skeleton reproduce; VSO, verbhood, Hattic likeness, and acrophonic
commodity initials lack independent semantic controls. The roundel `A-` pattern
was retained as an explicitly post-selected lead; it is none (see the table).
Finally, R634 grades drawings,
static edition images, model metadata, and direct 3D inspection as distinct
evidence surfaces and records zero direct 3D autopsies. Full batch summary:
`reports/batches/R631_R634_SOURCE_AND_2026_AUDIT.md`.

R635 reconciles the remainder of SigLA's May/June releases and materializes the
standing correction queue. R636 then checks the current sources rather than
assuming that queue is static: 18 exact AB21/AB22 family-level positions are
confirmed across 14 documents, `KH101` is resolved in favour of the populated
record already in the baseline, and five further high-value disagreements are
added for plate collation. The 1,378-row damage-marker annex reconciles exactly
to r547. Recent computational work strengthens adequacy/falsification controls
but supplies no new decipherment result.

## R664–R686 — translation improvement under an evidence firewall

These rounds implement the next translation-facing programme without changing
the frozen baseline or canonical edition:

1. **align the witnesses before translating** (`r664`): direct Marshal decoding
   of the committed SigLA source, physical-artifact crosswalk, and separate
   sign, word-boundary, lineation, join, split, and source-only events;
2. **replace fluent certainty with typed evidence** (`r665`): diplomatic tokens,
   inherited functional rendering, structural paraphrase, five confidence axes,
   and disabled lexical/attachment hypotheses;
3. **test discourse scope instead of carrying it silently** (`r666`): neither
   entity nor commodity carry passes its frozen promotion rule;
4. **mask the target when classifying context** (`r667`): the role model fails
   effect-size/per-class gates and abstains on the entire clean core;
5. **require a known-script positive control** (`r668`): a narrow procedure
   passes held-out Linear B while keeping exact overlap diagnostic-only;
6. **freeze before touching Linear A** (`r669`): all 22 eligible numbered signs
   abstain under object/form-disjoint validation and familywise correction (only
   `*301` had words enough to pass);
7. **test domain transfer rather than extrapolating it** (`r670`): the
   sign-blind clay source control passes, the transfer to sealings fails, that
   to vessels was not tested (R757), and the
   stronger CH↔LA test abstains because the committed aggregate lacks exact
   pairs and object/material/site metadata;
8. **audit lexical provenance before showing English labels** (`r674`): all
   849 legacy non-NONE lexical-axis lines have zero typed lexical-evidence
   references, so display labels cannot be treated as translations;
9. **resolve the SigLA snapshot identity without inventing a diff** (`r675`):
   the tracked 772-document / 4,942-attestation Marshal map is fully traversed;
   the absent historical 802/5,144 snapshot is superseded, leaving only an
   unreconstructable aggregate +30/+202 difference;
10. **separate sign agreement from the legacy placement construct** (`r676`):
    80 legacy HIGH cases retain exact sign content but are split by encoded
    source-layer lineation;
11. **require structural invariance across aligned source layers** (`r677`):
    the strong gate fails and 157 slots enter a transcription-review queue,
    with no semantic mutation;
12. **publish the historical evidence-first v2 interface** (`r678`): six
    uncollapsed axes include the legacy placement construct at 343 HIGH / 829
    MEDIUM / 2,741 NONE, while lexical semantics remains NONE without typed
    evidence;
13. **calibrate source-family dependence and lineation** (`r679`): the aligned
    computational layers are dependent; Zolden is a derived compilation, not
    an independent epigraphic witness, and 0 independent epigraphic witnesses
    are directly inspected. All 157 queue rows remain review-only, and the
    measured construct is encoded ordinal lineation rather than direct physical
    placement. The detailed method and claim ceiling are in
    [`R679_SOURCE_FAMILY_ALIGNMENT.md`](R679_SOURCE_FAMILY_ALIGNMENT.md). Its restricted permutation is an exploratory dependence
    diagnostic only, not an epigraphic-correctness test or confidence input;
14. **attach display provenance without inventing lexemes** (`r680`): 897
    display slots on 849 lines receive exact typed diplomatic-span links while
    lexical evidence remains empty;
15. **migrate reversibly to semantic-frame v3** (`r681`): encoded ordinal
    lineation becomes active at 192 HIGH / 980 MEDIUM / 2,741 NONE, the R678
    construct remains legacy-only, and 157 typed review annotations preserve
    zero automatic changes; and
16. **expose onomastic material as typed provenance** (`r682`): 29 references
    on 19 exact spans remain controlled by the null R644 inventory screen, with
    zero new person/place resolutions and every optional bundle disabled;
    registered anchors retain only their upstream status; and
17. **calibrate onomastic selectivity without extending the edition** (`r683`):
    100,000 orthography-preserving permutations detect an overall conventional-
    label overlap but no robust concentration in name slots. The source-1/2
    split is non-robust, 12 references reduce to 11 artifacts, and 0/6 types
    have cross-site validation. The output is a standalone report with zero
    edition fields or promotions;
18. **expose the opaque frontier through typed evidence, not guesses** (`r684`):
    overlay R682 directly, locate all 93 frontier occurrences exactly, keep
    recurrence/support/codepoint/deployment/role/value channels separate, and
    retain OPAQUE/ABSTAIN with zero semantic mutation; and
19. **recalibrate the legacy support association under site structure** (`r685`):
    enumerate four explicitly different post-discovery nulls. The controlling
    exact-site-pair-stratum tail is 3/15 = 0.2; sensitivities are 1/175,
    1/105, and 1/7, with no minimum-p selection or combination. The frozen
    R657 1/3003 is historical global-null arithmetic, not current inference;
    and
20. **audit deployment transport across artifacts, sites, and supports**
    (`r686`): distinguish the passing primary method control (minimum balanced
    accuracy 0.887804878049; 0/100000; add-one p = 0.000009999900; Wilson
    upper 0.000038413113) from the target claim. The strict non-HT
    Tablet-versus-non-Tablet panel has 42 controls (39 syllabograms + 3 named
    logograms) and fails named-logogram recall at 1/3 (but it took the tablets of
    Zakros for stone vessels: R757), so
    `SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN` controls. R662's historical
    `*118` deployment description is not robustly promoted/current; no sign
    class, value, reading, function, or translation moves, and the five R684
    references remain OPAQUE/ABSTAIN.

This sequence narrows the next legitimate translation gain to new evidence,
not a more expressive paraphraser. The R665 and R678 rebuilds remain frozen
historical interfaces. The last interface of the series is the R684 overlay,
made from the uncorrected text and documented in
[`R684_TYPED_OPAQUE_FRONTIER.md`](R684_TYPED_OPAQUE_FRONTIER.md), validated by
the closed
[`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json). It
overlays R682 directly and inherits the R681 v3 base contract documented in
[`SEMANTIC_FRAME_EDITION_V3.md`](SEMANTIC_FRAME_EDITION_V3.md).
The standalone
[`R683 onomastic-selectivity calibration`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md),
validated by its closed
[`report schema`](schemas/r683_onomastic_selectivity_calibration.schema.json),
is the orthographic companion. The standalone
[`R685 site-conditioned support recalibration`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md),
validated by its closed
[`report schema`](schemas/r685_site_conditioned_support_recalibration.schema.json),
is the site-conditioned companion. The latest standalone deployment-transport audit is the
[`R686 artifact/site deployment-transport audit`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md),
validated by its closed
[`report schema`](schemas/r686_artifact_site_deployment_transport.schema.json).
None of R683, R685, or R686 supersedes the R684 semantic edition/interface.
`CORPUS_TRANSLATION.md` remains a historical functional surface and must not be
read as a diplomatic or lexical edition. No round in this sequence promotes a
translation or rewrites that canonical file.

## Remaining high-information inputs

1. an authorised RILA-S1 frontmatter/index and exact text transcription, with
   edition pages and redistribution terms;
2. the full sign-by-sign publication of KN Zg 57 and KN Zg 58;
3. authorised direct manipulation or measurements from the INSCRIBE/pa-i-to
   3D and RTI surfaces, especially KH6, IOZa2, and contested Theran forms;
4. new roundels, for prediction P37 on words that begin with `A-` (the present
   ones speak against it);
5. genuinely new multi-entry archives capable of firing the quantitative r563
   triggers at adequate power; and
6. an independent semantic anchor (ideally a bilingual) capable of breaking
   the free relabelling of formula slots.

Until those inputs exist, the correct result for several cells is
`UNDERPOWERED`, `ENRICHED_SINGLE_BASE_ONLY`, or `NON-IDENTIFIABLE`, not an
attractive conjectural reading.
