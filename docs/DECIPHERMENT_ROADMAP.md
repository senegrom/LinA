# Decipherment programme after r573

## Strategic conclusion

The project has already run broad language-family, etymological, and phonetic
proposal batteries on the frozen 1,721-record corpus. Structural and class-level
hypotheses sometimes survive controlled nulls; specific lexical readings of
opaque forms have not. Repeating unconstrained cognate searches would increase
the look-elsewhere problem faster than it increases information.

The next programme therefore used **new or revised evidence under a frozen
model**. It is implemented as scientific rounds `r617`–`r621`. Those rounds are
complete at the resolution of the currently available public evidence. They
improve provenance and future testability but move no r573 headline.

## Adjudicated status

| Round | Implemented task | Result |
|---:|---|---|
| `r617` | Exact public-upstream corpus delta plus pre-retraining scoring of all 35 r563 predictions | **0 added / 0 removed / 6 transcription changes / 53 metadata changes / 0 recurrence crossings.** Only the re-edition class `FC-H` fires. Three registered predictions require their named tests; none is automatically scored support, contradiction, or underpowered. |
| `r618` | KN Zg 58 rational constraint solver | **Non-identifiable.** Six distinct but anonymous fraction signs leave all `6! = 720` relative orders possible; no value is inferred. |
| `r619` | KN Zg 57 iconographic adjunct hypotheses tested out-of-sample against frozen corpus compounds | PA→vessel and KA→textile are underpowered. RU→vessel is strongly enriched at token level but occurs on only **one distinct vessel base**, so it remains a clustered follow-up lead rather than a semantic reading. |
| `r620` | Empirical transliteration ↔ Unicode-codepoint crosswalk, ambiguity flags, and manual KN Zg 57/58 observations | **267 rows / 260 labels / 262 codepoints**; seven one-to-many label mappings and five many-to-one codepoint mappings are retained rather than collapsed. Nine of ten KN Zg 57b glyphs receive provisional suggestions from training data that excludes all KN Zg 57/58 records. |
| `r621` | Recurrence-threshold queue and six-gate lexical promotion audit | **0 evidence increases / 0 threshold crossings / 0 function retests / 0 READ candidates / 0 promotions.** |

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

## Remaining high-information inputs

1. an authorised RILA-S1 frontmatter/index and exact text transcription, with
   edition pages and redistribution terms;
2. the full sign-by-sign publication of KN Zg 57 and KN Zg 58;
3. image-level palaeographic crops or measurements licensed for analysis; and
4. genuinely new multi-entry archives capable of firing the quantitative r563
   triggers at adequate power.

Until those inputs exist, the correct result for several cells is
`UNDERPOWERED`, `ENRICHED_SINGLE_BASE_ONLY`, or `NON-IDENTIFIABLE`, not an
attractive conjectural reading.
