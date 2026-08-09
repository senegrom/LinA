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

R643 preregisters an administrative-position screen using raw codepoint
signatures only. It tests three unnamed roles:

- `LIST_HEADER`;
- `TOTAL_OR_SUBTOTAL`;
- `QUANTIFIED_ENTRY_HEAD`.

The primary unit is the physical-document hint. Candidate discovery is limited
to documents containing at least three numeral-bearing lines; the null samples
positions inside the same documents; eligibility requires recurrence on at
least three documents and two known sites; Benjamini–Hochberg correction is
applied across the full candidate-role inventory.

The `KU-RO`-annotated raw group is held out until candidate ranking ends. A pass
can establish only an administrative FUNCTION. It cannot establish a sound
value, English gloss, Linear A cognate or language family.

The committed result is `PREREGISTERED_NOT_SCORED` because the pinned secondary
submodule is intentionally not copied into the repository tree. Initialise it
and generate the raw-sign layer locally before scoring:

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
It has not yet produced a new Linear A READ or a Cretan Hieroglyphic sign value.
