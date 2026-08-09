# Cretan Hieroglyphic source acquisition

## Priority 1 — CHIC 1996

The authoritative starting point is Olivier, Godart and Poursat,
*Corpus hieroglyphicarum inscriptionum Cretae* (Études Crétoises 31, 1996),
447 pages, ISBN 978-2-86958-082-4.

A licensed PDF is available from Torrossa/Casalini. Store a lawfully acquired
copy only in the private intake path:

```text
data/intake/cretan_hieroglyphic/chic_1996.pdf
```

Do not commit a public copy. Record its SHA-256, page count, purchase or access
source and licence. Before text extraction, render representative catalogue,
sign-index and plate pages to verify that the PDF is complete and readable.

The first transcription pass should cover document identity and printed sign
IDs, not phonetic values. Use the templates documented in
`CHIC_TRANSCRIPTION_GUIDE.md`.

## Priority 2 — sign-list corrections

Ingest the open-access 2021 sign-list reassessment and the 2023 “Lost Signs”
study as correction ledgers. They should never overwrite CHIC automatically.
Each proposed inclusion, exclusion, split, merge or reassignment needs:

- CHIC object and source sign;
- revised sign identity or sign-status claim;
- page and figure;
- reason;
- accepted / rejected / unresolved adjudication.

This layer is essential because a model cannot learn stable sign values while
the underlying sign inventory is silently changing.

## Priority 3 — INSCRIBE 3D evidence

INSCRIBE provides selected 3D models of seals, nodules, bars, tablets, vessels
and receptacles. Add only metadata and stable links to the object crosswalk.
The models are licensed for scientific, non-profit use and may not be mirrored
or republished without permission.

For each autopsy, record:

```text
object identifier
model URL
view / lighting / orientation
observed strokes
alternative readings
observer
access date
adjudication status
```

A model observation is not equivalent to an edition reading; retain both.

## Priority 4 — post-CHIC objects

Post-1996 finds must enter a separate intake ledger before they receive CHIC-like
canonical identifiers. Required fields include excavation publication,
accession number, physical support, chronology, exact source page/figure and
whether the object is represented in INSCRIBE.

## Priority 5 — secondary digital discovery

The pinned `linear0.xyz` submodule supplies a reproducible discovery index. Its
raw glyph strings are useful for corpus reconnaissance, but its proposed
Linear-A-style syllabic annotations are not independent phonetic evidence and
its image rights remain with the named owners.

## Completion sequence

```text
acquire source
→ hash and register
→ render/inspect representative pages
→ transcribe physical objects
→ transcribe source sign IDs and uncertainty
→ validate
→ reconcile secondary aliases exactly
→ build raw-sign features
→ run registered biscriptal tests
```
