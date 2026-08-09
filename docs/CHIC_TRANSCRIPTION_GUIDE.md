# Authoritative CHIC transcription guide

The public digital discovery layer is not an authoritative edition. A serious
biscriptal test needs a page-attributed transcription of CHIC and explicit
integration of later corrections.

## Input files

Copy the templates and populate them without changing their columns:

```text
data/templates/cretan_hieroglyphic_chic_documents.tsv
data/templates/cretan_hieroglyphic_chic_sign_occurrences.tsv
```

### Documents table

One row represents one physical object, not one image, face or impression.
Required fields are:

- `document_id`: stable repository identifier, preferably `CHIC-NNN`;
- `chic_number`: printed catalogue number;
- `source_id`: edition or correction source;
- `source_page`: exact printed page or page range.

Aliases must be exact and separated with `|`. Never add an alias because two
strings merely look similar.

### Sign-occurrence table

One row represents one ordered token on one face and line. Preserve:

- source sign number rather than a newly normalised value;
- separators and punctuation;
- numerals and fractions as token classes;
- lacunae, restoration and damage;
- allograph and orientation information;
- page and figure provenance.

Token indexes restart at 1 for each `(document, face, line)` and must be
contiguous. A sign may remain `IMAGE_OR_SIGN_UNCERTAIN`; uncertainty is data,
not a nuisance to be normalised away.

## Validation

```bash
python tools/validate_chic_transcription.py \
  path/to/chic_documents.tsv \
  path/to/chic_sign_occurrences.tsv \
  --output data/canonical/cretan_hieroglyphic
```

The validator fails on:

- duplicate document IDs or CHIC numbers;
- one alias assigned to multiple objects;
- unknown document references;
- duplicate or non-contiguous token positions;
- absent page provenance;
- invalid token or uncertainty classes;
- premature `normalised_sign_id` or `phonetic_value` assignments.

Successful validation writes canonical JSONL surfaces while preserving the
source fields verbatim.

## Integrating later corrections

Do not edit the CHIC row in place. Add a correction ledger containing:

```text
document_id
face / line / token_index
old_source_sign_id
new_source_sign_id
old_uncertainty
new_uncertainty
correction_source_id
source_page / figure
reason
adjudication_status
```

An accepted correction creates a new resolved view while retaining both source
claims. This is especially important because the Cretan Hieroglyphic sign list
and the boundary between writing and image on seals remain under active
palaeographic reassessment.

## Images and 3D models

INSCRIBE models are used link-only. Record the object URL, model identifier,
access date and an observation ledger; do not mirror the model or screenshots
unless the rights holder explicitly permits it. Observations from a 3D model
must remain separate from readings taken from a printed drawing.

## Completion gate

The CH layer becomes suitable for confirmatory cross-script tests only when:

1. every included token has a page-attributed source;
2. faces and impressions are mapped to physical objects;
3. sign-list revisions are represented as competing readings;
4. numerals, separators and uncertainty survive;
5. secondary homomorphic values are absent from the canonical sign field.
