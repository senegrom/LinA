# Cretan Hieroglyphic ↔ Linear A alignment protocol

The objective is not to maximise resemblance. It is to ask whether a model
learned from one script predicts held-out structure in the other better than a
shared-administrative-tradition null.

## Common representation

Each script is reduced to the same non-phonetic object:

```text
physical object
  support / site / period / hand
  face
    line
      ordered token
        sign identity
        token class
        uncertainty
        separator relation
        numeral relation
        logographic-base candidate
```

No Linear A syllabic value is copied into CH during this stage.

## Stage A — document grammar

Compare only objects matched by support and function: tablet with tablet,
sealing with sealing, vessel inscription with vessel inscription. Features
include:

- number and placement of lines;
- separators and repeated frames;
- sign group before or after numeral;
- logogram–numeral adjacency;
- repeated entry topology;
- header and subtotal positions.

The control model already knows both systems are Aegean administrative scripts.
A positive result requires additional predictive structure.

## Stage B — unnamed edge morphology

Infer frequent initial and final raw signs independently in each script. Test
whether their *functions* align before comparing shape or proposed sound:

- destination/directional contexts;
- source, possession or association contexts;
- object labels;
- identity seals;
- quantified entry heads.

For Linear A, terminal `-TE` and candidate terminal `-JE` are held-out targets.
A CH class must be discovered without using those values or their visual
counterparts.

The decisive clitic test is attachment domain. A phrase-edge clitic should
attach to the final graphic element of heterogeneous phrases, including mixed
logographic compounds. An inflectional ending should select a narrower stem
class and form repeated paradigms.

## Stage C — mixed logographic composition

Build base-by-adjunct matrices separately. A transferable adjunct must recur
with multiple independently identified bases or predict a held-out base. One
base repeated many times cannot establish compositional meaning.

## Stage D — sign-feature correspondence

Only after stages A–C are frozen may sign shape or homomorphic values be
revealed. Candidate mappings are feature-level first:

```text
same vowel class
same consonant class
same grammatical edge function
same logographic category
```

A full CV value requires at least two independent lexical or morphological
families following the same correspondence and a held-out prediction.

## Holdouts

Every confirmatory test reserves at least one of:

- a complete site;
- a support class;
- a scribal hand;
- a physical-object family;
- all proper names;
- all visually proposed correspondences.

Faces, fragments and repeated seal impressions never form independent folds.

## Negative controls

Required controls include:

- within-script site-label permutation;
- numeral permutation inside each object;
- support-matched but functionally unrelated texts;
- visually similar signs with different structural distributions;
- proper-name-only mappings applied to ordinary words;
- shared-script-ecology simulations under M0.

## Promotion ladder

| Evidence | Maximum claim |
|---|---|
| Shared position or layout | construction FUNCTION |
| Recurrent edge role | unnamed grammatical FUNCTION |
| Cross-base modifier transfer | subtype/modifier FUNCTION |
| Held-out feature mapping | provisional consonant or vowel class |
| Two regular lexical families plus prediction | provisional sign value |
| Independent external semantic anchor | lexical READ |

A cross-script distribution alone cannot yield an English gloss or language
family.

## Registered tests

The full hypothesis, falsifier, holdout and promotion ledger is maintained in:

```text
data/cross_script/ch_la_theory_tests.tsv
```

Changing a target or null after inspecting its result requires a new numbered
round.
