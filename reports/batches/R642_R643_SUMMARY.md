# R642–R643 — raw-sign Cretan Hieroglyphic programme

## Scope

These rounds restart the Cretan Hieroglyphic comparison from a non-circular
surface. They separate physical objects and raw sign groups from modern
Linear-A-style homomorphic annotations and from proposed meanings.

## R642 — circularity audit

A modern secondary corpus labels the raw two-sign group
`U+F2025 U+F20B1` as `KU-RO`. A separate computational project then reports a
Cretan Hieroglyphic `KU-RO` by literally querying that supplied string. This is
not an independent phonetic recovery.

The exact raw group is source-located on two Malia objects:

- document `118`: document-initial in a multi-line numerical list;
- document `321`: an isolated sign group.

Two further rows contain the proposed string only inside longer editorial
parses. All four rows lack an independent phonetic anchor.

**Verdicts**

- phonetic: `PHONETIC_COGNATE_NOT_TESTED`;
- functional: `RAW_GROUP_FUNCTION_UNDERPOWERED_AND_CONTEXT_MIXED`.

No value, gloss, `total` meaning, cognate or same-language conclusion is
promoted.

## R643 — raw-sign operator screen

R643 froze and then executed an administrative-position screen using raw
codepoint signatures only. It tested three unnamed roles:

- `LIST_HEADER`;
- `TOTAL_OR_SUBTOTAL`;
- `QUANTIFIED_ENTRY_HEAD`.

The primary unit is the physical-document hint. Candidate discovery was limited
to documents containing at least three numeral-bearing lines; the null sampled
positions inside the same documents; eligibility required recurrence on at
least three documents and two known sites; Benjamini–Hochberg correction was
applied across the full candidate-role inventory.

The pinned import contains 317 documents and 1,925 tokens. Seventeen documents
meet the numeral-rich gate. Three recurrent raw groups yield nine role tests;
none survives the registered corrected promotion rule. The result is therefore
`SCORED` with zero promoted function candidates.

The `KU-RO`-annotated raw group was held out from discovery and ranking. Its two
counts must be kept separate:

- **whole imported corpus:** two attestations, documents `118` and `321`;
- **numeral-rich screen:** one eligible attestation, document `118`;
- **excluded from the screen:** document `321`, because its isolated group has
  zero numeral-bearing lines against the registered minimum of three.

Document `118` is document- and line-initial and is followed by a numeral. Under
the frozen heuristic it scores 3.0 in all three registered roles, so that single
attestation does not distinguish header, total/subtotal, or quantified-entry
function. It is also below the recurrence and cross-site gates. The held-out
group therefore remains unscoreable as a function candidate.

This scope reconciliation changes no statistical result: the held-out group
never entered the nine candidate-role tests, and the corrected-candidate count
remains zero. It retires only the inaccurate description of one
screen-eligible attestation as one occurrence in the whole layer.

Reproduce the import and screen with:

```bash
git submodule update --init data/external/cretan_hieroglyphic/linear0
python tools/import_cretan_hieroglyphic.py
python analysis/r642_cretan_hieroglyphic_circularity_audit.py
python analysis/r643_cretan_hieroglyphic_operator_screen.py
```

## Source programme

The source order is:

1. CHIC physical objects, sign numbers and facsimiles;
2. explicit later sign-list or object-level corrections;
3. direct museum imagery and INSCRIBE 3D observations;
4. secondary digital transcriptions;
5. computational or linguistic interpretation.

The authoritative CHIC templates and validator preserve faces, lines, source
sign IDs, numerals, separators, lacunae, allographs, orientation and page-level
provenance. The secondary source reconciler permits exact declared aliases only.

## Scientific status

The cross-script route remains promising because it can test whether document
grammar, unnamed edge morphology and mixed base–adjunct composition transfer.
R643 supplies a corrected null result, not a new Linear A READ, Cretan
Hieroglyphic sign value, or independent `KU-RO` confirmation.
