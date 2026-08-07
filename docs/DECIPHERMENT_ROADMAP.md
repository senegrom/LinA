# Decipherment programme after r573

## Strategic conclusion

The project has already run broad language-family, etymological, and phonetic
proposal batteries on the frozen 1,721-record corpus. Structural and class-level
hypotheses sometimes survive controlled nulls; specific lexical readings of
opaque forms have not. Repeating unconstrained cognate searches would increase
the look-elsewhere problem faster than it increases information.

The next programme therefore uses **new evidence under a frozen model**. It is
implemented as scientific rounds `r617`–`r621`.

## Implementation status

| Round | Implemented task | Current evidentiary status |
|---:|---|---|
| `r617` | Exact public-upstream corpus delta plus pre-retraining scoring of all 35 r563 predictions | Operational. Full 107-document RILA-S1 reconciliation remains blocked until an exact authorised transcription/index is supplied. |
| `r618` | KN Zg 58 rational constraint solver | Operational. The preliminary paper publishes six distinct fraction signs but not their identities or value inequalities, so the present result is formal non-identifiability rather than guessed values. |
| `r619` | KN Zg 57 iconographic adjunct hypotheses tested out-of-sample against old corpus compounds | Operational. Only broad object-class/function claims can pass; the ring itself is excluded from the statistical corpus. |
| `r620` | Empirical transliteration ↔ Unicode-codepoint crosswalk, ambiguity flags, and manual KN Zg 57/58 hand observations | Operational. No one-to-many mapping is collapsed automatically. |
| `r621` | Recurrence-threshold queue and six-gate lexical promotion audit | Operational. Frequency growth never promotes a READ automatically. |

## r617 — authoritative corpus delta and frozen predictions

The round performs these steps in order:

1. compare the frozen baseline with an explicitly pinned candidate snapshot;
2. apply only exact identifiers or the committed artefact crosswalk;
3. publish every added, removed, changed, and metadata-changed record;
4. identify lexical types crossing recurrence thresholds 2, 3, 5, and 10;
5. extract the structured 35-entry `r563` prediction ledger without executing
   its historical hard-coded path logic;
6. classify which registered find classes fired; and
7. report `NOT_TRIGGERED`, `UNDERPOWERED`, or
   `TRIGGERED_REQUIRES_NAMED_TEST` before any retraining.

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

## r619 — KN Zg 57 metope-supervised broad classes

The published vessel adjuncts `PA` and `RU`, and textile adjunct `KA`, are used
as independently generated hypotheses. The test corpus excludes KN Zg 57 and
asks whether each adjunct is enriched on the same broad object class among
pre-existing compounds.

Promotion requires:

- a corrected enrichment result;
- adequate target and comparison counts; and
- recurrence on at least two independently classified target bases.

A single-base effect remains an orthographic fact. No result supplies a sound
value, concrete commodity gloss, or affiliation evidence.

## r620 — allographs before phonetics

Exact, damage-free token pairs in `transliteratedWords` and `words` generate an
empirical sign/codepoint table. The output distinguishes:

- stable one-to-one mappings;
- one canonical label with multiple codepoints;
- one codepoint used for multiple catalogue labels; and
- qualitative manual observations not representable in Unicode.

The differing `A`, `KA`, and `A+KA` forms on KN Zg 57 and KN Zg 58 are retained
as hand/allograph evidence rather than normalized away. Glyph-only suggestions
for `KNZg57b` require a unique mapping above a recurrence gate and remain
provisional pending the full epigraphic edition.

## r621 — recurrence-gated lexical work

A form enters the queue when its count increases or crosses a registered
threshold. It is then tested against six gates:

1. epigraphic sign identity is secure;
2. sign values are independently defensible;
3. a reproducible internal paradigm exists;
4. at least two independent lexemes obey one sound correspondence;
5. the full searched set survives look-elsewhere correction; and
6. the reading predicts a held-out semantic or distributional fact.

Passing internal gates can justify a function-level follow-up. Passing all six
only creates a human-review READ candidate; the script still performs zero
automatic READ promotions.

## Remaining high-information inputs

1. an authorised RILA-S1 frontmatter/index and exact text transcription, with
   edition pages and redistribution terms;
2. the full sign-by-sign publication of KN Zg 57 and KN Zg 58;
3. image-level palaeographic crops or measurements licensed for analysis; and
4. genuinely new multi-entry archives capable of firing the quantitative r563
   triggers at adequate power.

Until those inputs exist, the correct result for several cells is
`UNDERPOWERED` or `NON-IDENTIFIABLE`, not an attractive conjectural reading.
