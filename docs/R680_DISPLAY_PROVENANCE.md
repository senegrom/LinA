# R680 display-span provenance contract

> **A record of August 2026 (added on 2026-12-24, R757).** The edition that it
> describes was made from the uncorrected text. "Current" on this page means
> August 2026. What holds today is told in [`PAPER.md`](../PAPER.md).

R680 is an additive provenance layer over the frozen R678 evidence-first
semantic frame. It answers one narrow question: which pinned diplomatic token
span produced each inherited display label?

It does **not** answer what a sign or word means. A
`display_source_refs` entry is never a `lexical_evidence_refs` entry. All 3,913
line-level lexical-semantic labels remain `NONE`, all 610 hypotheses remain
disabled, and the canonical translation is untouched.

## Population and result

The R678 edition contains 5,290 structural slots. The 849 lines cleared by the
R674 lexical-provenance audit contain 897 relevant display slots:

- 546 conventional catalogue/sign labels;
- 55 functional operator labels;
- 296 structural-category labels, including nine labels that are components
  of a compound personnel token.

R680 resolves exactly one source span for all 897 slots on all 849 lines. The
explicit fixed mappings are 546 conventional token-family links, 55 registered
operator tokens, 259 exact token identities, 28 inverse-normalized compound
hosts, and nine `COMPONENT_OF` links. The only repeated display group is the
two WINE slots on CRZg3 line 1; an order-preserving two-slot/two-token
bijection maps them to `VIN` and `VIN+RA`. Fuzzy matching is forbidden.

The 849 linked line keys must exactly equal the `lexical_semantics` line keys
in the pinned R678 interface ledger. Every one of the 897 resolved global word
indexes is also checked directly against the pinned raw baseline token. There
are 888 distinct source spans. Exactly nine are shared, each by one PERSONNEL
whole-token label and its registered compound-component label; no other span
sharing is allowed.

## Source-comparison status

Whole-token R664 status is joined using all three of:

1. exact baseline surface;
2. exact baseline document identifier;
3. exact global baseline `word_index` derived from the local token span.

This prevents a differing repeated token elsewhere on the same line from
contaminating the linked occurrence. A `JOIN_IN_SOURCE` or `SPLIT_IN_SOURCE`
event may instead match when its multi-token baseline span contains the exact
target document and word index. A pure boundary match is boundary-span review,
never whole-token exact. If available source pairs mix a whole-token event and
a boundary-span event, both per-event match kinds and the aggregate mixed kind
remain explicit; a whole-token sign conflict still controls `VARIANT_REVIEW`.
Status results are:

- `ALIGNED_EXACT_SIGN_SEQUENCE`: 91 slots;
- `ALIGNED_BOUNDARY_SPAN_REVIEW`: three slots (HT9a line 9 `KU-RO`, ARKH2
  line 2 `*131B`, and PEZg6 line 1 `TE`);
- `VARIANT_REVIEW`: 48 slots;
- `BASELINE_ONLY_NOT_ASSESSED`: 662 slots with explicit baseline-only events;
- `NO_TOKEN_LEVEL_COMPARISON_NOT_ASSESSED`: 93 slots with no matching token
  event.

The exclusive match-granularity cross-tab is 800 pure whole-token event slots,
three pure boundary-span event slots, one mixed slot, and 93 with no event. The
mixed positive control is ZA4a line 4 `SE`: R664-E006137 is a whole-token sign
substitution while R664-E006149 is a boundary join over `PI + SE`. Thus 801
slots have any whole-token event and four have any boundary-span event; those
overlapping counts must not be presented as disjoint.

The earlier descriptive count of 804 slots on lines carrying any R664 event ID
is retired as a status endpoint. Target-reference-aware event matching now
accounts for all 804 of those slots; 93 slots have no line event, and zero
event-bearing lines lack a target-reference match. Mere line-level presence
remains invalid evidence for assigning a token status.

Of the 91 whole-token exact slots, 89 have exact events in both available
aligned source pairs and two in one available pair. This records only the
available aligned layer comparison(s), not agreement by every source layer.

Aligned layers are source/transcription layers, not independent epigraphic
witnesses. Baseline-only and absent token comparison both mean “not assessed,”
while boundary differences and sign substitutions are review-only.

## Mutation and claim ceiling

R680 deep-copies R678, adds only `slot.display_source_refs`, removes that field
again, and requires the complete canonical JSON hash to return exactly to the
R678 hash. Every linked slot has one reference; all other slots have an empty
list.

The maximum permissible claim is renderer lineage to a pinned diplomatic
span. R680 promotes no reading, sign value, lexeme, gloss, grammar, scope,
attachment, translation, hypothesis, or language affiliation.

Rebuild with:

```bash
python analysis/r680_display_span_provenance.py --write-reports
python -m unittest tests.test_r680_display_span_provenance -v
```
