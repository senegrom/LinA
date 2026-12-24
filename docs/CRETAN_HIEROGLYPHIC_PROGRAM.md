# Cretan Hieroglyphic research programme

This programme treats Cretan Hieroglyphic (CH) as a potentially decisive
comparison corpus for Linear A while refusing to assume that the two scripts
encode the same language or that visually similar signs preserve their values.

## Evidence layers

The repository keeps four surfaces separate:

1. **Physical object and catalogue identity.** CHIC number, face, line, support,
   findspot, chronology, museum accession and source page.
2. **Raw sign identity.** Source sign number, exact custom-font glyph or image
   region, allograph, uncertainty, separator and orientation.
3. **Secondary homomorphic annotation.** Labels such as `KU-RO` supplied by a
   modern digital editor because a CH sign resembles a Linear A/B sign. These
   are useful hypotheses, not recovered CH sound values.
4. **Interpretive gloss.** Proposed meanings such as “total” or “commodity”.
   These are excluded from discovery and may be consulted only after a
   registered raw-sign test has been scored.

Collapsing layers 2–4 makes a circular decipherment almost inevitable. A search
for the string `KU-RO` in a source that already labels two CH signs `KU-RO`
does not independently confirm either sign value.

## Pinned secondary discovery corpus

The public `mwenge/linear0.xyz` repository is retained as a git submodule at:

```text
data/external/cretan_hieroglyphic/linear0
```

Pinned commit:

```text
02987e2e5797d696e256fcdf1eb1289b4be76b35
```

Initialise and import it with:

```bash
git submodule update --init data/external/cretan_hieroglyphic/linear0
python tools/import_cretan_hieroglyphic.py
```

The importer parses the JavaScript `Map` without executing JavaScript and
writes a raw-sign discovery layer under:

```text
data/external/cretan_hieroglyphic/derived/
```

The upstream repository exposes no license at the pinned commit. The submodule
therefore preserves provenance without copying its photographs, facsimiles,
font or interpretive dictionary into this repository. Raw source assets remain
in their source repository.

## Authority order

For sign identity and document reading, the order is:

1. CHIC catalogue and facsimile;
2. later object-level or sign-list corrections with explicit argument;
3. direct museum imagery or INSCRIBE 3D models;
4. secondary digital transcriptions;
5. computational or linguistic interpretations.

A lower layer can identify an issue but cannot silently overwrite a higher
layer. Every correction must name the object, source page or model, old reading,
new reading, and uncertainty class.

## Competing historical models

The programme compares three models.

### M0 — shared script ecology, different language

The scripts inherit administrative technology, numeral systems, document
layouts and pictorial sign traditions, while ordinary morphology and lexical
material do not correspond regularly.

### M1 — related or strongly convergent languages

Some grammatical and lexical structures transfer, especially names and
administrative vocabulary, but prediction weakens outside those domains.

### M2 — same language or a close dialect continuum

Construction slots, edge morphology, ordinary morphemes and sign features
transfer under regular correspondences after genre, support, site and period
are controlled.

The null is M0, not random text. A same-language result must outperform a model
that already knows the two scripts share an Aegean administrative tradition.

## Analysis order

The permitted order is:

```text
physical object
→ document function
→ construction topology
→ unnamed grammatical edge classes
→ logographic base–adjunct composition
→ held-out sign-feature mapping
→ provisional phonetic value
→ lexical READ
```

Sign shape and homomorphic transliteration are withheld until the earlier
levels are frozen. This protects against discovering only the assumptions used
to construct the digital source.

## Current rounds

- **r642:** audits the claimed CH `KU-RO` confirmation. The exact raw group
  recurs on two Malia objects, once list-initial and once isolated. The sound
  values and “total” meaning are not independently established.
- **r643:** the preregistered raw-codepoint administrative operator screen has
  now been executed on the pinned 317-document layer. Seventeen documents meet
  the numeral-rich gate; nine candidate-role tests produce zero corrected
  function candidates. The held-out raw group has two corpus attestations
  (`118`, `321`) but only document `118` is screen-eligible; isolated document
  `321` has zero numeral-bearing lines against the minimum of three. The one
  eligible context scores equally in all three registered roles and remains
  below recurrence and cross-site gates. No function, sound value or READ is
  promoted.
- **r648–r651, r727** (added on 2026-12-24, R757): B. Davis (2024) argues from
  neighbouring signs that Cretan Hieroglyphic writes the same language as Linear
  A. r651 finds that the pairs of signs agree more than chance allows, which does
  not tell one language from a shared script. r727 tried Davis's test on a
  known case: Greek in Linear B passes it against Linear A in 20 to 36% of samples,
  though seldom as clearly as Cretan Hieroglyphic does, so that the test does not
  decide. r648 shows that the scores of r643 cannot name a role. r650 could not
  identify sign 031 as a suffix. r649, the replacement for r643, was registered
  and never run. So far the programme decides nothing about the language.

The explicit corpus-versus-screen reconciliation is recorded in
`reports/r643/heldout_scope_reconciliation.json`. No result from this programme
can affect the Linear A language-affiliation estimate unless it predicts
held-out ordinary morphemes, not merely document layout, proper names or
visually selected signs.
