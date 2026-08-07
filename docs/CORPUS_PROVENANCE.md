# Corpus provenance and identifier policy

## Current computational baseline

The current analyses load
[`data/lineara.xyz/inscriptions.json`](../data/lineara.xyz/inscriptions.json), a
repository snapshot of the lineara.xyz corpus. Current project prose counts
**1,721 source records**. That number is a database-record count, not safely an
edition-level count of physical documents: recto/verso faces, fragments, joined
pieces, uncertain texts, and source-specific segmentation can change the unit.

Consequently, do not describe the difference between 1,721 records and another
edition's document total as “missing inscriptions” until an artefact-level
crosswalk exists.

## Authoritative corpus expansion target

Maurizio Del Freo and Julien Zurbach, *Recueil des inscriptions en linéaire A.
Supplément 1* (Études Crétoises 21.6, Athens, 2024; ISBN
978-2-86958-642-0), incorporates texts discovered since 1985 and published
through 2023. The official CNR description reports **107 added documents and
427 signs**, bringing that edition's corpus to **1,534 documents and 7,574
signs**. It also supplies a revised sign index, palaeographic tables, and a
separate doubtful-text section.

References:

- CNR announcement: https://www.cnr.it/en/news/13529/a-major-addition-to-the-linear-a-corpus
- Institutional record: https://hdl.handle.net/20.500.14243/544142

RILA-S1 is the preferred authority for the next corpus reconciliation. Its
numbers must be compared at document level, not subtracted directly from the
lineara.xyz record count.

## Post-RILA high-value documents

Kanta, Nakassis, Palaima, and Perna published a preliminary epigraphic account
of **KN Zg 57** (the ivory ring) and **KN Zg 58** (the handle) in 2025:
https://doi.org/10.26248/ariadne.vi.1841.

The publication describes KN Zg 57 as an approximately 119-sign inscription
organised into metopes, without numerals, and KN Zg 58 as a separate accounting
text whose sequence includes six fraction signs. These documents are especially
valuable because they add long, non-tablet contexts and direct iconographic or
metrological constraints. The current intake status is **pending an exact,
licensed machine-readable transcription and artefact crosswalk**; the
preliminary prose description must not be reverse-engineered into invented sign
sequences.

## Crosswalk schema

[`data/provenance/rila_s1_crosswalk.tsv`](../data/provenance/rila_s1_crosswalk.tsv)
uses one row per source-to-baseline relationship.

| Field | Meaning |
|---|---|
| `baseline_id` | Current lineara.xyz record id, blank for genuinely new items |
| `candidate_id` | Identifier in the candidate source |
| `canonical_artifact_id` | Stable physical-document identifier chosen for the project |
| `status` | `exact`, `alias`, `split`, `join`, `new`, `dubious`, or `pending` |
| `source_page` | Edition page/table/figure supporting the mapping |
| `source_edition` | Short source id from `corpus_sources.tsv` |
| `confidence` | `high`, `medium`, or `low` |
| `notes` | Face, fragment, restoration, or uncertainty details |

For `split` and `join` mappings, multiple rows may share a canonical artefact id.
Any analysis requiring independent documents must collapse to that canonical id
before resampling.

## Intake procedure

1. Register the source in `corpus_sources.tsv` and record access/licence terms.
2. Enter candidate metadata and transcription only from the authoritative
   edition; retain uncertainty marks.
3. Build the crosswalk before looking at headline frequency changes.
4. Run `tools/corpus_delta.py` and save both Markdown and JSON outputs.
5. Manually adjudicate every changed transliteration and every threshold
   crossing against edition pages.
6. Freeze the accepted candidate snapshot and its SHA-256 hash.
7. Only then run r617's held-out prediction and coverage tests.

The source dataset's `translatedWords` glosses are excluded from evidence. They
may be retained for provenance, but neither the delta tool nor a new analysis
may use them to validate a reading.
