# Corpus provenance and identifier policy

## Current computational baseline

The analyses load
[`data/lineara.xyz/inscriptions.json`](../data/lineara.xyz/inscriptions.json), a
frozen repository snapshot of lineara.xyz containing **1,721 source records**.
That is not safely equivalent to a count of physical documents: faces,
fragments, joins, doubtful texts, and source-specific segmentation differ.

Never describe the numerical difference between this record count and an
edition's document total as “missing inscriptions” without an artefact-level
crosswalk.

## RILA Supplement 1

Maurizio Del Freo and Julien Zurbach, *Recueil des inscriptions en linéaire A.
Supplément 1* (Études Crétoises 21.6, Athens, 2024; ISBN
978-2-86958-642-0), covers discoveries and re-editions published through 2023.
The institutional description reports **107 added documents and 427 signs**,
bringing that edition to **1,534 documents and 7,574 signs**, with a doubtful-
text section, revised sign index, and palaeographic tables.

The repository has provenance and crosswalk schemas ready, but it does **not**
claim the 107-document reconciliation is complete. The available institutional
file is access-restricted, and no exact redistribution-permitted
machine-readable edition has been supplied. `r617` therefore compares the
frozen baseline to a pinned public upstream snapshot while keeping RILA-S1 as a
separate blocked authority target.

## KN Zg 57 and KN Zg 58

Kanta, Nakassis, Palaima, and Perna, “An archaeological and epigraphical
overview of some inscriptions found in the Cult Center of the city of Knossos
(Anetaki plot),” *Ariadne* 29 (2024), 27–43, is explicitly preliminary.

The article provides aggregate and qualitative evidence but not a complete
sign-by-sign edition:

- KN Zg 57: an ivory ring, approximately 119 complete/partial/restored signs,
  metope-organised object/sign associations, and no numerals;
- KN Zg 58: an accounting handle including six distinct fraction signs, without
  published sign identities or a formal value ordering.

`data/intake/anetaki_constraints.json` records only facts present in that
publication. Public lineara.xyz entries for `KNZg57a`, `KNZg57b`, and `KNZg58`
are treated as provisional; the empty `KNZg58` placeholder is not evidence of
an empty inscription.

## Crosswalk schema

[`data/provenance/rila_s1_crosswalk.tsv`](../data/provenance/rila_s1_crosswalk.tsv)
uses one row per source-to-baseline relationship.

| Field | Meaning |
|---|---|
| `baseline_id` | Frozen lineara.xyz record id, blank for a genuinely new item |
| `candidate_id` | Identifier in the candidate source |
| `canonical_artifact_id` | Stable physical-document identifier |
| `status` | `exact`, `alias`, `split`, `join`, `new`, `dubious`, or `pending` |
| `source_page` | Edition page/table/figure supporting the mapping |
| `source_edition` | Source id from `corpus_sources.tsv` |
| `confidence` | `high`, `medium`, or `low` |
| `notes` | Face, fragment, restoration, and uncertainty details |

For splits and joins, multiple rows may share a canonical artefact id. Any
resampling analysis must collapse to physical document before treating records
as independent.

## Intake procedure

1. register the source and licence/access terms;
2. preserve editorial uncertainty exactly;
3. build the identifier crosswalk before inspecting headline changes;
4. freeze the candidate snapshot and source commit/hash;
5. run `tools/corpus_delta.py` / `r617` and publish the full delta;
6. score r563 predictions before changing any model;
7. adjudicate changed readings against edition pages; and
8. only then update the accepted corpus baseline.

The source field `translatedWords` is excluded from evidentiary analysis because
it contains legacy glosses. It may remain for provenance, but it cannot validate
a reading.
