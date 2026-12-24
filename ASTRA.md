# Astra: review, lexical candidates, and research proposals

> **A review of September 2026, whose author the file does not name, kept as it was written. It was answered in [`docs/REEVALUATION_2026_09.md`](docs/REEVALUATION_2026_09.md), sections 6 and 43. Of its proposals, none of which had been carried out when it was written, the control asked for under A07 was run as R701 and R704, and A09, A11 and A12 were taken up by R747. What holds today: [`PAPER.md`](PAPER.md).**

Date: 2026-09-05. Original review: `e41ddba7f44d0b32ba4387ca81f08488f5d52297` (through R699). Branch base: `9d1eef78cc1e1f39462eeb89914f9ebf55b02d98` (including R700).

## Scope and status

This is the review and complete suggestion set requested for the **Astra** branch. It is a proposal overlay, not a new decipherment round, revised corpus, or claim-promotion decision. The original review followed the project-wide summaries into selected scripts, saved results, and tablet dossiers; it did not rerun every historical analysis. The branch-base check additionally inspected R700 and rechecked the R693 sampler and saved results.

No historical scripts, translations, source snapshots, READ/FUNCTION/OPAQUE grades, or affiliation claims are changed by this contribution. Proposed experiments below have **not** been executed. The one executable addition is a self-contained diagnostic using invented data; it demonstrates a sampler property, not a new Linear A result.

Supporting files:

- [Standalone R693 diagnostic](tools/astra/r693_null_diagnostic.py).
- [Saved diagnostic output](reports/astra/r693_null_diagnostic_results.json).
- [Five regression tests](tests/test_astra_diagnostic.py).

## 1. Overall judgement

The administrative reconstruction is the project's strongest asset: arithmetic checks, recurrent document formats, distinctions between administrative media, and separation of ritual and administrative contexts. The September reassessment also correctly distinguishes unsupported readings from readings rejected by a discriminating test. These are valuable foundations, not evidence that the full language has been recovered. Sources: [current synthesis](STATE.md), [administrative paper](PAPER_admin_system.md), and [September reassessment](docs/REEVALUATION_2026_09.md).

The main research risk is turning a property of an encoding or classifier into a property of the language. A name-slot label is not proof of a personal name; an ineligible candidate has not failed a linguistic test; an exhausted method is not an exhausted corpus. The following proposals address those distinctions.

## 2. Lexical candidates

### A01. KI-KI-NA: fig designation, perhaps a variety

**Status: priority lexical candidate; no promotion.** The review's HT88 example is `NI · KI-KI-NA 7`, where NI has the conventional fig-logogram interpretation. A PN rendering of KI-KI-NA should not rule out a commodity name or qualifier simply because the classifier supplies that label.

Steele and Meissner discuss HT88.2 and the comparison with the later gloss *keikyne*, sycamore or sycamore fig [E1, p. 107]. This is an existing scholarly proposal, not a new etymology discovered here. The narrower botanical identification remains a hypothesis.

Working alternatives:

| Parse | Interpretation to test |
|---|---|
| FIGS + recipient KI-KI-NA + 7 | Personal, institutional, or place-name entry |
| FIGS + spelled-out commodity + 7 | Logogram plus lexical spelling |
| FIGS + KI-KI-NA qualifier + 7 | Variety, quality, or condition of figs |

Collect **all** commodity-logogram -> syllabic-word -> quantity cases, including apparent order violations and words already labelled PN. Compare independent name evidence, commodity specificity, and physical placement. Inspect the HT88 edition/plate before claiming that the encoded order settles the syntax. The appropriate current gloss is **fig designation; possibly a variety**, not an unconditional translation as sycamore fig.

Repository witnesses to consult: [legacy functional edition](CORPUS_TRANSLATION.md), [September reading edition](CORPUS_TRANSLATION_2026_09.md), and [corpus snapshot](data/lineara.xyz/inscriptions.json). The [HT88 commentary](https://lineara.xyz/items/HT88.html) is a source-family pointer, not an additional independent epigraphic witness.

### A02. MA+RU / A559: wool sign versus syllabic words

**Status: disambiguation and lexical-anchor proposal.** Keep the compound wool-sign identification, a hypothesised underlying word conventionally rendered *ma-ru*, and standalone words containing MA-RU as three different claims. E1 discusses the wool ligature and possible lexical comparison; E2 provides the textile/logogram context.

[R480](analysis/r480_textile_subsystem.py) and its [saved report](analysis/r480_textile_subsystem_results.txt) assemble a lexical textile layer containing MA-RU and longer similar strings, while recognising a name-entry interpretation for MA-RU on HT117a. Substring resemblance cannot resolve these uses.

Retain separate fields for physical/catalogue sign, compound-logogram interpretation, conventional component readings, complete syllabic token, and contextual role. Do not globally convert MA-RU, MA-RU-ME, KI-MA-RU, MA-RU-A, or TI-MA-RU-WI-TE into wool vocabulary. Treat any lexical reading as an independently tested hypothesis, not an automatic expansion of a logogram.

### A03. HT31: vessel labels with materially constrained meanings

**Status: semantic restriction and plate-level research programme.** [R565](analysis/r565_target_815family_results.txt) supplies these vessel-associated labels and recorded quantities:

| Label | Quantity | Current defensible restriction |
|---|---:|---|
| QA-PA3 | 10 | Vessel-associated designation or qualification |
| SU-PU | 10 | Vessel-associated designation or qualification |
| KA-RO-PA3 | 10 | Vessel-associated designation or qualification |
| SU-PA3-RA | 300 | Vessel-associated designation or qualification |
| PA-TA-QE | 3000 | Vessel-associated designation or qualification |

PA3 here is the conventional catalogue/transliteration label, not a newly assigned sound value. Separate vessel name, shape, size, material, condition, capacity, and ownership as alternatives. In particular, the possibility that the high-count labels denote common small vessels is worth testing, but quantity does **not** establish size: 3000 cups is a hypothesis, not a translation.

R565 also records catalogue vessel identifiers collapsing to the same Unicode character. Encoded identity therefore cannot establish identity of the drawn vessels. Build an occurrence-level plate table recording handles, feet, neck, proportions, damage, and confidence before correlating shape with syllabic labels. Preserve uncertain drawing features rather than forcing a vessel type. This is a stronger path to concrete nouns than selecting attractive cognates from several language families.

### A04-A06. Administrative headings: constrain meaning before selecting a gloss

These are refinements of existing candidates, not new word discoveries. The [administrative synthesis](PAPER_admin_system.md) and the [corpus edition](CORPUS_TRANSLATION.md) are the starting witnesses.

| ID | Target | Working semantic range | Main unresolved distinction |
|---|---|---|---|
| A04 | SA-RA2 | Allocation, provisioning, or account-category heading | Incoming versus outgoing versus non-directional classification |
| A05 | A-DU | Account scope: authority, institution, place, or category | Named entity versus transaction term or verbal expression |
| A06 | KI-RI-TA2 | Provisioning account, recipient/institution, or occasion | Whole-basket heading versus cereal-specific label |

For SA-RA2, do not make outgoing disbursement the default without an independent directional cue. For A-DU, `account concerning A-DU` is an editorial paraphrase, not a literal lexical translation. For KI-RI-TA2, reconstruct the scope of the HT114/HT121 headings across the mixed goods; shared hand/find-context must be treated as dependence, not strong independent replication. Do not automatically merge KI-RI-TA2 with neighbouring KI-RE-/KI-RI- spellings.

Measure placement, section scope, commodity breadth, and independent entity evidence. Compare competing semantic models on observable predictions. A useful outcome may remain an account-heading range rather than a unique word gloss.

## 3. A07: the R693 excluded-prefix null

**Status: source-level sampler issue demonstrated; corpus replacement test not run.** Sources: [R693 implementation](analysis/r693_onomastic_formant_transfer.py), [saved report](analysis/r693_onomastic_formant_transfer_results.txt), and [machine-readable report](reports/r693/formant_transfer.json).

The implementation learns P(first), P(second | first), and P(second) from the same entry types whose attested initial pairs it then excludes. In `sample_elements`, a conditional-bigram proposal is used with probability 0.85 and a marginal fallback otherwise. But every conditional-bigram proposal is necessarily on the learned, attested support and is rejected when `exclude=elements`.

Let E be the observed initial-pair set. At the accepted-proposal level, the resulting law is

```text
Q(a,b | accepted) proportional to P(a) P(b) 1[(a,b) not in E].
```

It is an independent-marginal fallback conditioned on novelty, not the learned bigram distribution described as the primary phonotactic control. Unique-set accumulation adds duplicate rejection; it cannot restore the conditional branch. The finite `max_tries` cap is an additional issue to instrument: do not assume every returned set actually reaches the requested size.

The historical report records:

| Quantity | Saved R693 value |
|---|---:|
| Observed overlap with LB name initials | 38.2% |
| Observed overlap with LB non-name initials | 30.4% |
| Unattested-only surrogate tail | 0.0075 |
| Attested-allowed surrogate tail | 0.3378 |

These are **inherited saved values**, not this branch's new computations. The observed overlap is not erased by the sampler criticism. Conversely, 0.3378 is not automatically a corrected p-value: that variant also learns from the assessed data. Neither number by itself settles inherited name elements versus shared phonotactics.

Recommended interpretation pending replacement: **name-prefix enrichment observed; inherited name elements versus shared phonotactics unresolved**. This is a review recommendation, not an edit to R693's frozen verdict.

The included diagnostic uses three invented words. Its exact calculation and instrumented 100000-proposal run show zero accepted conditional-bigram proposals and a normalized off-support fallback law. It does not run R693 or use the Linear A corpus.

Replacement design: estimate controls independently or by declared cross-fitting; report conditional/fallback proposals, accepted proposals, unique-set sizes, and cap failures; calibrate on both a planted shared-formant signal and a phonotactic-only negative control. Specify the comparison population, length/frequency matching, multiplicity, and effect-size threshold before execution. Cross-fitting within this already explored corpus is not a newly discovered independent witness.

## 4. A08-A09: reopen the textile representation audit

**Status: concrete census discrepancy to reconcile, not an already corrected census.** R480 reports TELA on HT38 and argues for a very sparse textile subsystem. E2 discusses AB54 textile signs on HT16, HT20, HT38, and HT Wc3019, and their loom/cloth forms [E2, p. 127]. This gives an exact target list for checking whether a string-level TELA census misses uses encoded as WA or compounds.

Audit this chain at every target:

```text
physical occurrence -> catalogue sign -> source transcription
                    -> encoded label -> contextual use -> census inclusion
```

A cloth-logogram use of AB54/WA does not imply that all WA signs denote cloth, or that the complete Minoan word for cloth was wa. Confirm the discrepancy at occurrence level before publishing revised totals. Distinguish tablets, roundels, faces, physical objects, sign occurrences, and counted quantities. Keep source-family dependence explicit.

Separately, recorded counts in cloth units cannot be compared directly with grain-volume numerals as an economic-size ratio. The defensible statistics are documentation frequency and within-commodity quantities until an independently justified unit/value conversion exists. Review claims of orders-of-magnitude economic differences accordingly.

No scans, copyrighted plates, external transcription tables, or new corpus inputs are redistributed here. E1/E2 are bibliographic evidence pointers; actual future ingestion must follow [CONTRIBUTING](CONTRIBUTING.md) and the source-provenance policy.

## 5. A10-A12: calibrate the headline claims

### A10. Untestable is not refuted

[R688](analysis/r688_reading_battery_power_audit_results.txt) and the [September reassessment](docs/REEVALUATION_2026_09.md) distinguish missing comparands, length/category exclusions, matched-but-gated cases, and substantive failures. Their corrected substantively testable denominators are 4, 3, and 2 for R508, R518, and R519 respectively. Replace blanket statements that every specific reading failed with the corrected categories. Removing a defective gate does not confirm any old reading.

Carry these distinctions through the abstract, README, paper, STATE, and generated editions. Where appropriate, introduce both known-script positive controls and nonmatching/phonotactic negative controls. Power statements must specify the effect sizes, candidate categories, lengths, damage, and frequencies they actually cover.

### A11. 99.3% predicts typed field order, not meaning

[R485's raw by-tablet test](analysis/r485_predictive_validation_results.txt) reports 296/298 correct versus a 293/298 per-content-set majority baseline. Its 260 simple cases are **113 COM->NUM + 87 PN->NUM + 60 CLF->NUM**, not 260 independently established personal names. Only two raw test cases contain all four field classes. The hoisted variant has a different breakdown and a 295/298 majority baseline; keep the variants separate.

These results support highly regular administrative formatting. They do not independently validate the semantics of every PN/CLF/COM label or identify the language's full syntax. Report the incremental baseline gain, class composition, and multi-field subset. Investigate the minority COM-before-PN cases rather than discarding them as inconvenient order violations: some may expose commodity qualifiers omitted from the label inventory.

### A12. The lexical frontier includes FUNCTION-assigned words

The role/value distinction must also govern candidate selection. Name-shaped entries, ritual formula slots, and headings may remain lexically unknown despite a useful functional assignment. The open-and-opaque residue is a pipeline subset, not the only place where new meanings could be recovered. Likewise, corpus-specific recurrence thresholds are not a universal decipherment ceiling.

Search both FUNCTION-assigned and OPAQUE words, preserving uncertainty about the role labels. Retain the descriptive coverage counts but qualify method-dependent ceilings in the summaries. KI-KI-NA is a concrete test of whether default PN assignment has hidden a lexical candidate.

## 6. A13: R700 downstream note

R700 was added after the original review and is preserved in Astra's base. Its [generator](analysis/r700_reading_edition.py) and [reading edition](CORPUS_TRANSLATION_2026_09.md) carry R693/R696 onomastic annotations and retain name-slot renderings.

A descriptive dagger can record that a prefix occurs in the referenced LB name inventory. It should not by itself imply inherited name formation proven beyond phonotactics, a personal-name identification, or a word meaning. The R693 control concern and PN/qualifier ambiguity therefore need to reach R700's explanatory text and generator in a future correction, not just a footnote to R693. R696's stem matches remain independently subject to their existing chance-level caveat.

Do not hand-edit the generated edition. Amend the source interpretation with a new ledgered correction and regenerate only after its decision is approved. No such regeneration or semantic change is made here.

## 7. A14-A15: execution order and claim registry

| Priority | Work package | Deliverable | Success criterion |
|---|---|---|---|
| 1 | A07 R693 control repair | Instrumented replacement plus matched controls | Valid null and measured power; either scientific outcome permitted |
| 1 | A01 KI-KI-NA and qualifier census | All eligible contexts, alternatives, source loci | Better discrimination than default PN assignment; not a selected-example story |
| 1 | A02/A08 representation | MA+RU and AB54/WA/TELA crosswalks | Occurrence-level census reconciled without conflating sign and sound |
| 2 | A03 HT31 vessel labels | Plate-feature and label dossier | Materially constrained semantic classes; uncertainty preserved |
| 2 | A04-A06 headings | Section-scope/commodity-breadth comparisons | Observable separation of competing heading interpretations |
| 2 | A09-A13 claim corrections | Registry-backed headline and edition proposals | No stale blanket negatives, semantic order inflation, or unit conflation |

### A14. Match positive controls to the actual task

Use known Linear B examples reduced to comparable lengths, occurrence counts, damage, and contextual information. Test commodity-name/qualifier/recipient distinctions, not just sign recovery on a richer task. Freeze training and validation units by physical object; use site, scribe, form-family, and source-family sensitivities where support permits. Do not count repeated dependent tokens as new evidence.

Test every candidate actually searched, not only reported successes. Report denominators, effect sizes, uncertainty, and abstention. Follow the [new-round checklist](CONTRIBUTING.md); the above designs are research proposals, **not completed preregistrations**. Many targets were selected post hoc, so their existing evidence cannot become a pristine holdout retrospectively.

### A15. One claim-status registry, generated summaries

Create a small machine-readable register containing claim ID, exact proposition, evidence level, sources and source families, code version, scope/unit, effect size, uncertainty, controls, status, superseded claim IDs, and next discriminating test. Distinguish:

```text
SUPPORTED_AT_STATED_LEVEL
CONTRADICTED_BY_DISCRIMINATING_TEST
UNTESTABLE_BY_DESIGN
UNDERPOWERED_OR_INDETERMINATE
OPEN_CANDIDATE
SUPERSEDED
```

A statistical non-detection alone is not the second status. Generate current summaries from this registry while preserving historical files as historical. Keep sign identity, approximate phonetic value, contextual role, lexical meaning, and affiliation on separate axes. Use WITNESS-INDEPENDENT versus ANALYSIS-INDEPENDENT explicitly; neither a second digitization nor new code creates a new object.

Prefer these bounded, materially grounded projects to another unrestricted cognate sweep. The immediate target is a few defensible meanings, not an enlarged speculative dictionary.

## 8. Reproduction and validation

From the repository root:

```bash
python tools/astra/r693_null_diagnostic.py
python -m unittest discover -s tests -p 'test_astra_diagnostic.py' -v
```

The saved diagnostic reproduced byte-for-byte in the contribution environment. All five new tests passed. They check the saved output, rejected conditional branch, exact probability law, declared scope/denominator, and absence of input rewrites. They do **not** validate the whole corpus, rerun the original R693 experiment, or execute the proposed research programme.

The full repository test suite and `tools/repo_audit.py` were not run for this contribution. Before a scientific implementation is merged, run those maintained checks on a complete checkout and disclose any inherited failures separately from new ones.

## External bibliography

**E1.** Philippa M. Steele and Torsten Meissner (2017), *From Linear B to Linear A*, especially section 9, p. 107 (wool ligature and KI-KI-NA/fig discussion). [Author-uploaded text](https://www.academia.edu/57908424/From_Linear_B_to_Linear_A). The proposal is attributed to prior scholarship there; this review claims no novelty for it.

**E2.** Marie-Louise Nosch and Joerg Weilhartner (2025), *The Common Thread: Textiles and Wool Logograms in Linear A*, in E. Salgarella and V. Petrakis (eds.), *The Wor(l)ds of Linear A*, pp. 115-135, especially p. 127. [University bibliographic record](https://researchprofiles.ku.dk/da/publications/the-common-thread-textiles-and-wool-logograms-in-linear-a/) and [author-uploaded text](https://www.academia.edu/145903263/The_Common_Thread_Textiles_and_Wool_Logograms_in_Linear_A).

The bibliography and relevant searchable article text were checked during preparation. This is not a claim of plate collation, artifact autopsy, independent transcription, or access to protected original assets.
