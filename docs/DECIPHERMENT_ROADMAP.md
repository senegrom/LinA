# Decipherment roadmap after r573

## Strategic conclusion

The project has already performed a broad series of language-family,
etymological, and phonetic proposal tests. The recurring result is asymmetric:
structural and class-level hypotheses can sometimes pass, while specific
lexical readings of opaque forms fail the repository's chance controls. Running
more unconstrained cognate sweeps over the same 1,721-record snapshot would add
look-elsewhere exposure faster than information.

The highest-value next step is therefore **new evidence under a frozen model**:
reconcile the current database against the authoritative RILA Supplement 1 and
post-2023 publications, score old predictions before retraining, and exploit
new iconographic, palaeographic, and metrological constraints.

## Proposed analysis r617 — authoritative corpus delta and surprise test

### Primary question

Do genuinely new or newly corrected inscriptions confirm, contradict, or leave
untestable the administrative grammar, coverage tiers, and predictions frozen
at r563/r572/r573?

### Inputs

- frozen baseline: `data/lineara.xyz/inscriptions.json`;
- RILA-S1 document list and exact transcriptions where redistribution permits;
- KN Zg 57 and KN Zg 58 from the authoritative publication/final edition;
- artefact-level crosswalk with exact edition pages; and
- the unchanged r563 predictions ledger.

### Preregistered sequence

1. **Blind crosswalk.** Reconcile identifiers and segmentation without using
   whether a text helps a current claim.
2. **Freeze candidate snapshot.** Record SHA-256, source pages, and uncertainty.
3. **Generate delta.** Run `tools/corpus_delta.py`; publish all added, removed,
   and changed records, not a selected subset.
4. **Score old predictions first.** Each prediction is `confirmed`,
   `contradicted`, or `not testable`. “Not testable” is never support. No model
   tuning occurs before this table is frozen.
5. **Reproduce anchors.** Re-run the r490/r547/r553/r572 census and assert that
   matched baseline records reproduce the old totals before adding new data.
6. **Apply new data one source at a time.** Report the marginal effect of
   RILA-S1 corrections, genuinely new RILA-S1 documents, KN Zg 57, and KN Zg 58.
7. **Recalculate uncertainty.** Cluster by canonical physical document and run
   the standing damage/register sensitivities.
8. **Promote only preregistered outcomes.** Frequency growth makes a target
   testable; it does not make a proposed reading true.

### Primary outputs

- exact document crosswalk and unresolved mappings;
- prediction scorecard with denominators;
- types crossing recurrence thresholds 2, 3, 5, and 10;
- previously opaque types acquiring a held-out distributional role;
- changes to READ/FUNCTION/OPAQUE coverage with confidence intervals;
- new sites, supports, genres, sign variants, and fraction constraints; and
- contradictions to current claims, displayed as prominently as confirmations.

## KN Zg 57 — metope-supervised semantic classes

The ivory ring is potentially more informative than an ordinary long text
because iconography and writing are segmented into metopes. The first goal is
not phonetic translation. It is a controlled test of whether syllabic adjuncts
and ligatures classify visible object types.

### Data table

One row per metope:

```text
face | position | object_class | object_subclass | sign_sequence |
ligature_structure | damage | direction | publication_figure
```

Object labels must be assigned from the image without seeing candidate word
matches. Sign readings and object coding should ideally be performed by
separate annotators.

### Tests

- **Subtype consistency:** does the same adjunct recur with the same depicted
  vessel/textile/hide subclass more often than under permutations restricted to
  face and object class?
- **Compositionality:** does a ligature's base predict broad object class while
  its adjunct predicts subtype, treatment, or content?
- **Cross-support prediction:** mappings learned from KN Zg 57 must predict
  held-out logogram/adjunct combinations on administrative tablets or fail.
- **Direction and segmentation sensitivity:** repeat under every epigraphically
  plausible direction or damaged-sign restoration.

A pass can license a FUNCTION label such as “vessel-subtype adjunct.” It cannot
by itself license a phonetic value or a concrete commodity gloss.

## KN Zg 58 — fraction-order constraint solver

The handle reportedly contains a sequence of six fraction signs. Once the exact
sequence and uncertainties are available, treat it as an order constraint,
not as six automatically known values.

1. Encode each sign as an unknown rational variable.
2. Add only inequalities licensed by the physical sequence and layout.
3. Intersect those inequalities with arithmetic closures from the current
   corpus and candidate values from r419/r468/r507/r521/r541.
4. Enumerate every assignment that survives; report identifiability, not the
   most attractive single solution.
5. Hold out one closure document at a time and test whether the reduced system
   predicts it.
6. Repeat under all plausible sign restorations and order interpretations.

The useful result may be a partial order or the elimination of old value
assignments. Absolute fraction readings require independent arithmetic closure.

## Palaeography before phonetics

RILA-S1's revised sign index and palaeographic tables, plus the calligraphic
forms on KN Zg 57, justify a separate allograph layer:

```text
sign_token_id | canonical_sign | candidate_allograph | source | hand | site |
period | support | orientation | damage | editor_confidence
```

A hierarchical model should separate sign identity from site, date, support,
and hand. Evaluation must hold out entire objects or scribes, not individual
sign images from the same hand. This can improve tokenisation and determine
whether apparent alternations are linguistic or merely graphic; it should occur
before another phonetic family comparison.

## Distributional morphology with new attestations

New recurring forms should enter morphology tests only when they form a genuine
contrast set:

- same stem in more than one ending;
- same document slot or semantic class;
- independent documents and preferably independent sites/hands;
- damage-insensitive segmentation; and
- a held-out prediction of which form occupies which slot.

Use document-clustered permutation tests. Do not select a stem because one
external word resembles it and then call the resulting alternation evidence for
that language.

## Gate for a new lexical READ

A new lexical reading is promoted only if all six gates pass:

1. epigraphic sign identity is secure;
2. sign values are independently defensible;
3. the form belongs to a reproducible within-corpus paradigm;
4. at least two independent lexemes obey the same sound correspondence;
5. the full searched candidate set survives chance and look-elsewhere controls;
6. the reading predicts a held-out semantic or distributional fact.

Failure of any gate leaves the item FUNCTION or OPAQUE. This is deliberately
hard: the purpose is not to maximise the number of glosses, but to make the
first new gloss that survives genuinely informative.

## Proposed order of work

| Priority | Work package | Expected information gain |
|---:|---|---|
| 1 | r617 corpus crosswalk, delta, and frozen-prediction score | Highest; genuinely new evidence and direct falsification |
| 2 | KN Zg 58 fraction partial-order solver | High; numerical constraints independent of language family |
| 3 | KN Zg 57 metope/object-class analysis | High; unusually direct semantic supervision |
| 4 | allograph-aware sign-token layer | Medium-high; reduces transcription and sign-identity noise |
| 5 | new-attestation morphology tests | Conditional on recurrence thresholds |
| 6 | comparative lexical tests | Only after multi-item paradigms and held-out predictions exist |
