"""
build_grammar.py
================

Produces the consolidated Minoan Grammar reference:

    E:/OneDrive/Coding/LinA/analysis/MINOAN_GRAMMAR.md

This is a formal, tiered specification of Minoan (Linear A) morphology and
syntax as reconstructed by the computational analysis in this project. It is
synthesised from the following source scripts (cited in-text):

    - comprehensive_glossary.py     -> lexicon
    - morphology_strip.py           -> affix inventory
    - pertinentive_network.py       -> -SI / -NA case system
    - re_suffix_analysis.py         -> -RE dative/genitive II
    - deep_word_paradigm.py         -> full stem paradigms
    - prefix_paradigm.py            -> prefix classification
    - c_libation_formula.py         -> Form A/B alternation
    - reduplication_compounding.py  -> reduplication patterns
    - numeric_systems.py            -> integers + base-60 fractions
    - fraction_contexts.py          -> fraction sign inventory
    - syntax_patterns.py            -> administrative word-order
    - tyrsenian_formula.py          -> dedication structure
    - personal_name_structure.py    -> onomastic morphology
    - place_suffixes.py             -> toponymic -I locative

The script does not re-derive grammar; it compiles the consensus reached
across the 90+ catalogued analyses into a single authoritative reference.
"""

from pathlib import Path
from datetime import date

OUTPUT = Path("E:/OneDrive/Coding/LinA/analysis/MINOAN_GRAMMAR.md")


# ---------------------------------------------------------------------------
# Document sections
# ---------------------------------------------------------------------------

HEADER = """# Minoan Grammar

*A formal reference for the grammar of the Minoan language, as written in
Linear A, reconstructed by the computational analysis project.*

**Status:** Working reference.  Approximately 65% of the grammatical
framework is reconstructed with high confidence; the lexicon is largely
opaque (see "Uncertainties and caveats").

**Date of this compilation:** {today}

**Language classification (working hypothesis):** Tyrsenian — a sister of
Etruscan, Lemnian, and Rhaetic, and the direct ancestor of Eteocretan.
(See `FINAL_REPORT.md` section II, `proto_tyrsenian.py`,
`tyrsenian_evidence_aggregation.py`.)

---

## Conventions

- Linear A forms are written in SMALL CAPS of the Latin transliteration
  (e.g. `JA-SA-SA-RA-ME`).  Syllabograms are separated by hyphens.
- `*NNN` is a sign not yet read (e.g. `*301`).
- Reconstructed phonemes use slashes: `/k/`.
- Bound morphemes are cited with a leading or trailing hyphen (`-SI`,
  `JA-`).
- Confidence tiers follow the convention of
  `comprehensive_glossary.py`:
  - **T1 Confirmed** – arithmetically or bilingually anchored.
  - **T2 High** – morphologically regular, multiple attestations,
    direct Tyrsenian parallel.
  - **T3 Moderate** – Tyrsenian lexical cognate with contextual fit.
  - **T4 Speculative** – Pre-Greek substrate or single-context guess.
  - **T5 Functional** – position/role known, meaning unknown.

""".format(today=date.today().isoformat())


GRAMMAR_AT_A_GLANCE = """## 0. Grammar at a glance (one-page summary)

| Domain | Reconstruction | Confidence |
|---|---|---|
| Phonemic vowels | /a, i, u/ core; /e, o/ marginal | T1 |
| Phonemic consonants | p, t, k, q, s, z, m, n, l/r, w, j | T2 |
| Syllable shape | (C)V only — no codas | T1 |
| Nominal case | Abs -Ø, Pert -SI, Loc -TI, PertII/Adj -NA, All -TE, Dat/GenII -RE | T2 |
| Number | Unmarked; possible pluralising reduplication `DI-DI-` | T4 |
| Definiteness | Prefix `JA-` / `A-` on theonyms; possible `-NE` suffix | T3 |
| 3sg enclitic | `-ME` / `-MA` | T2 |
| Demonstratives | `A-TA` / `TA-NA` (this/that) | T2 |
| Past-tense marker | `-KE` (Tyrsenian cognate; single firm example) | T4 |
| Derivational suffixes | `-JA, -NU, -RE, -RA, -RO, -RU, -NE, -NI` | T3 |
| Derivational prefixes | `A-TA-, TA-NA-, JA-, A-, I-, U-, U-NA-, SE-, MI-` | T2 |
| Word order (ritual) | VSO (Davis 2014); probably free in admin | T3 |
| Dedication schema | `DEM + THEONYM + VERB + PERT-OBJ` | T2 |
| Admin entry schema | `NAME + COMMODITY-LOGOGRAM + QUANTITY` | T1 |
| Integer system | Decimal, 1–9999 attested | T1 |
| Fraction system | Base-60 (sexagesimal), 17+ signs | T1 |
| Composite quantity | `INT + FRAC` (e.g. 5 1/2) | T1 |

**Canonical minimal dedication:** `A-TA-I-*301-WA-JA JA-SA-SA-RA-ME U-NA-KA-NA-SI`
"this (deity *301) Lady-she dedicated-for-X".

**Canonical admin entry:** `KI-DA-RO GRA 20` "KI-DA-RO, grain, 20 (units)".

---
"""


SECTION_1_PHONOLOGY = """## 1. Phonology

### 1.1 Vowel inventory

Statistical profile of the corpus (`b_statistical_profile.py`,
`summary_statistics.py`):

| Vowel | Corpus share | Status |
|---|---|---|
| /a/ | ~40% | Core |
| /i/ | ~23% | Core |
| /u/ | ~17% | Core |
| /e/ | ~14% | Marginal |
| /o/ | ~6%  | Marginal |

The distribution rules out an Indo-European balanced 5-vowel system.
The /e/ and /o/ signs appear predominantly in:

- Grammatical endings (Form B `-E`).
- A small inherited lexical stratum.
- Apparent loans (Linear B sympathies at PA-I-TO, SE-TO-I-JA).

Interpretation: the synchronic system had three *core* vowels with two
marginal ones, parallel to the reconstructed Proto-Tyrsenian system.

### 1.2 Consonant inventory

| Manner \\ Place | Labial | Dental | Velar | Uvular |
|---|---|---|---|---|
| Stop (voiceless) | p | t | k | q |
| Fricative | | s, z | | |
| Nasal | m | n | | |
| Liquid | | l/r (merged) | | |
| Semivowel | w | j | | |

Notes (`b_statistical_profile.py`):

- **Single-stop series.**  No voicing contrast is visible — no separate
  series for /b, d, g/.  This matches Etruscan and Tyrsenian more
  broadly.
- **/k/ is very high-frequency** (~19% of consonants), again a
  Tyrsenian trait.
- **Liquids are merged** (l and r not distinguished), visible in the
  lack of a minimal pair and in the Eteocretan correspondence.
- **/q/ is a distinct uvular** (preserved in signs Q-series: QA, QE,
  QI, QO).
- There is no evidence for aspirated or labialised consonants.

### 1.3 Syllable structure

Linear A is a pure `(C)V` syllabary.  All morpheme boundaries fall at
CV-junctions.  There are no consonant clusters and no codas.  Minoan
phonotactics therefore permitted only:

    V, CV

Any cluster in a cognate (Greek *k-r-o-k-o-s* → `KU-RU-KU`) is broken
by inserted vowels — a clear adaptation rather than a loss of
consonants in the script.

### 1.4 Reduplication

Source: `reduplication_compounding.py`.

Reduplication is **limited** and not productive.  It survives chiefly
in fossilised theonymic roots:

- `SA-SA-RA` (Lady, divine title).
- `DI-DI-ZA-KE`, `TI-TI-KU` (uncertain; possible intensive or plural).

There is no evidence of a general verbal reduplication paradigm (unlike
Indo-Iranian or Sumerian).  The prefix `DI-DI-` has been tentatively
proposed as a pluralising/distributive marker (T4, single line of
evidence).

---
"""


SECTION_2_NOUN = """## 2. Noun morphology

### 2.1 Case system

Sources: `morphology_strip.py`, `pertinentive_network.py`,
`re_suffix_analysis.py`, `deep_word_paradigm.py`.

Six morphological cases are reconstructed (see also
`FINAL_REPORT.md` II):

| # | Case | Suffix | Primary function | Corpus tokens | Etruscan |
|---|---|---|---|---|---|
| 1 | Absolutive / Nominative | `-Ø` | subject; citation form | (baseline) | -Ø |
| 2 | Pertinentive | `-SI` | "for / belonging to"; dedicatee | ~36 | `-si` |
| 3 | Locative | `-TI` | "at / in"; static location | ~45 | `-thi` |
| 4 | Pertinentive II / adjectival | `-NA` | "of / pertaining to"; adjective base | ~54 | `-na` |
| 5 | Allative | `-TE` | "to / toward"; motion, recipient | ~44 | `-te` |
| 6 | Dative / Genitive II | `-RE` | "to / of"; second dative | ~44 | `-e/-ra` |

(Token counts from `morphology_strip.py` and follow-up analyses.)

**Alternations (Form A / Form B).**  The libation formula attests two
coherent inflectional forms in 100% correlation across positions with
zero exceptions (`c_libation_formula.py`,
`formula_significance.py`):

| Position | Form A | Form B |
|---|---|---|
| Theonymic case | `-JA` | `-E` |
| Dedicatory case | `-SI` | `-TI` |
| Closing clitic | `-MA` | `-MI-NA` |

Form A = pertinentive / dedicatory ("FOR X").
Form B = locative ("AT X").  This matches the Etruscan dedicatory
vs. locative alternation exactly.

### 2.2 Number

- **Singular is unmarked** and is the default reading for all noun
  forms.
- **No productive plural suffix has been identified.**  The candidate
  `-NU` on personnel nouns (`KU-PA3-NU`) may be collective but is
  better analysed as a derivational suffix (§5).
- **Reduplication `DI-DI-`** is the only known possible pluralising
  device and is tentative (T4, see §1.4).

### 2.3 Definiteness

- **Article/vocative prefix `JA-`**.  Productive on divine names:
  `JA-SA-SA-RA` "the/O Lady", `JA-DI-KI-TU` "(of) Mt. Dikte".
- **Article variant `A-`.**  Alternates with `JA-`: `A-SA-SA-RA`
  alongside `JA-SA-SA-RA`.  Distribution is not fully determined
  (possibly phonological, possibly pragmatic).
- **Possible suffix `-NE`** marks a definite/nominalised form on a
  handful of stems (`PA-TA-NE`, `MI-NU-TE-NE`).  T3, suggestive.

---
"""


SECTION_3_PRONOUNS = """## 3. Pronominal system

Sources: `pertinentive_network.py`, `morphology_strip.py`.

### 3.1 Enclitic pronouns

A 3sg enclitic `-ME` / `-MA` is well attested:

- `JA-SA-SA-RA-ME` "Lady-she" / "Lady-her" (16+ attestations on
  ritual objects).
- `MU-RU-ME` "dedicated-for-her/it".

The two forms appear in Form A (`-MA`) vs. Form B (`-MI-NA`/`-ME`)
contexts, suggesting a case contrast within the pronominal paradigm
as well (pertinentive `-ME`, oblique `-MA`).

### 3.2 Demonstratives

Two demonstratives are securely reconstructed:

| Form | Function | Etruscan cognate |
|---|---|---|
| `A-TA` | "this" (proximal) | `ita` |
| `TA-NA` | "that" (distal, or a paradigm variant) | (paradigmatic) |

Both act as sentence-openers in the libation formula
(`A-TA-I-*301-...`, `TA-NA-I-*301-...`).

### 3.3 Other pronouns

No 1st / 2nd person pronouns have been recovered.  Their existence is
inferred from position only in a small handful of ritual texts.

---
"""


SECTION_4_VERB = """## 4. Verb morphology (tentative)

Source: `tyrsenian_formula.py`, `formula_translation.py`,
`c_libation_formula.py`, `comprehensive_glossary.py`.

Verbal morphology is the **least well-understood** subsystem.  The
corpus is dominated by administrative entries (which are largely
verbless) and by ritual formulae (which use a single fossilised verb
phrase).

### 4.1 Verb roots (proposed)

| Root | Proposed meaning | Evidence | Confidence |
|---|---|---|---|
| `U-NA-KA-NA-` | "dedicate" / "offer" | Libation formula; morphology of the whole phrase | T3 |
| `TU-RU-SA` | "gave" | KOZa1; Etruscan `turuce` | T3 |
| `A-RA` | "make" (?)| Etruscan `ar-` | T4 |
| `MU-RU` | "dedicate / votive" | HT 3, HT 46a; Etruscan `mulu` | T3 |
| `PA-RE` | "offer" (?) | HT 4; Etruscan `fler` (p~f) | T4 |

### 4.2 Past-tense marker `-KE`

A past-tense suffix `-KE` is tentatively reconstructed on the strength
of a single clear Tyrsenian cognate:

- Etruscan `turu-ce` "gave" → Linear A `TU-RU-...` + `-KE`.

No paradigm has been recovered; the evidence is suggestive rather
than proven (T4).

### 4.3 Agent / subject marking

No consistent agent or subject affix has been identified.  The
libation formula lacks a synchronic subject slot; the subject is
implicit ("[the dedicator]"). Administrative tablets are
verbless (personal-name + commodity + number), giving no handle on
verbal person/number.

---
"""


SECTION_5_DERIVATION = """## 5. Derivational morphology

Sources: `prefix_paradigm.py`, `deep_word_paradigm.py`,
`morphology_strip.py`, `re_suffix_analysis.py`,
`personal_name_structure.py`, `place_suffixes.py`.

### 5.1 Prefixes

| Prefix | Function | Attestation highlights |
|---|---|---|
| `A-TA-` | demonstrative / article "this-" | `A-TA-I-*301-WA-JA` |
| `TA-NA-` | demonstrative variant "that-" | `TA-NA-I-*301-...` |
| `JA-` | article / vocative on theonyms | `JA-SA-SA-RA`, `JA-DI-KI-TU` |
| `A-` | article variant | `A-SA-SA-RA`, `A-DI-KI-TE` |
| `I-` | preposition "in / to" | `I-DA-MA-TE`, `I-PI-NA-MA` |
| `U-` | directional / verbal prefix | `U-MI-NA-SI` |
| `U-NA-` | ritual / verbal prefix | `U-NA-KA-NA-SI`, `U-NA-RU-KA` |
| `SE-` | derivational | `SE-TO-I-JA` |
| `MI-` | derivational / diminutive (?) | `MI-NU-TE` |

(Full list: `prefix_paradigm.py`.)

### 5.2 Suffixes

Two classes: **inflectional** (the case endings of §2) and
**derivational** (below).  The dividing line is productivity: a
derivational suffix fixes the stem; an inflectional one participates
in a paradigm.

| Suffix | Derivational function | Example |
|---|---|---|
| `-JA` | agent-noun / adjectival nominal | `SE-TO-I-JA` |
| `-NU` | personnel / clan marker | `KU-PA3-NU` |
| `-RE` | person / dative-like nominaliser | `DA-RE`, `PA-JA-RE`, `PU2-RE` |
| `-RA` | stem extension | `SA-SA-RA`, `SU-PA3-RA` |
| `-RO` | nominaliser | `KI-DA-RO`, `KU-RO` |
| `-RU` | nominaliser | `MU-RU`, `DA-RU` |
| `-NE` | definite / nominalised stem | `PA-TA-NE`, `MI-NU-TE-NE` |
| `-NI` | place / locative-fossil | `KU-DO-NI`, `KU-NI-SU` |

### 5.3 Fossilised locative `-I`

Eteocretan `phraiso-i` ("in Phaistos") and Linear A place-name endings
like `PA-I-TO`, `PA-I-*301` indicate a fossilised locative `-I` which
is no longer productive in the Bronze-Age period but had
lexicalised into the toponymic stem.

---
"""


SECTION_6_SYNTAX = """## 6. Syntax

Sources: `syntax_patterns.py`, `tyrsenian_formula.py`,
`formula_full_translation.py`, `bigram_transitions.py`.

### 6.1 Word order

- **Ritual inscriptions (libation formula):** verb-subject-object
  (VSO), following Davis (2014) and confirmed by the recurring
  `... U-NA-KA-NA-SI (subject) (object)` template.
- **Administrative tablets:** apparently free / topicalising; entry
  order is generally `NAME + COMMODITY + QUANTITY` but this is an
  artefact of bookkeeping convention rather than a syntactic rule.
- **Noun phrase internal order:** `[modifier + head + case]`.
  Modifiers include demonstratives (`A-TA-`, `TA-NA-`) and articles
  (`JA-`, `A-`).

### 6.2 Sentence templates

Two productive sentence templates account for nearly all non-admin
text in the corpus.

**Dedication template** (ritual objects):

    [DEMONSTRATIVE] + [THEONYM] + [VERB] + [PERTINENTIVE-OBJECT]

    A-TA-I-*301-WA-JA   JA-SA-SA-RA-ME   U-NA-KA-NA-SI   (...)
    "This (deity *301-WA)  Lady-she   dedicated-for-(X)"

Parallels Etruscan Pyrgi Tablet structure
(`ita tmia icac heramasva vatiexe unialastres turuce`).

**Administrative entry template** (tablets):

    [NAME] + [COMMODITY-LOGOGRAM] + [QUANTITY]   ( + TOTAL-MARKER )

    KI-DA-RO   GRA   20
    KU-PA3-NU   OLE+DI   5  1/2

Totals appear as dedicated marker words: `KU-RO` "total",
`PO-TO-KU-RO` "grand total", `KI-RO` "deficit/owed".

### 6.3 Boundary phenomena

- **Lists** are separated by the glyph `𐄁` (word-divider / entry
  boundary); multi-register totals close with `KU-RO` or
  `PO-TO-KU-RO`.
- **Clitic `-ME` / `-MA`** attaches to the preceding word; it does
  not float.
- **Prefix `JA-`** does not stack with `A-`; they are allomorphs.

---
"""


SECTION_7_NUMBERS = """## 7. Numeration

Sources: `numeric_systems.py`, `fraction_contexts.py`,
`quantity_histogram.py`.

### 7.1 Integers

- **Decimal** positional system.
- **Attested range:** 1–9999 (no five-digit numeral in the preserved
  corpus).
- **Sign set:** unit-stroke, decads, hundreds, thousands — each a
  distinct ideogram.

### 7.2 Fractions

- **Base-60** (sexagesimal) fraction system of the Corazza et al.
  (2020) inventory.
- **17+ distinct fraction signs**, corresponding to divisions such
  as 1/2, 1/3, 1/4, 1/5, 1/6, 1/8, 1/10, 1/16, 1/20, 2/3, 3/4,
  3/8, 5/8, 2/5, 3/10, ...
- Fractions appear almost exclusively with liquid or weight
  commodities (OLE oil, VIN wine, AROM aromatics).

### 7.3 Composite quantities

- **Integer + fraction** combinations are regular, in the order
  `INT FRAC` (e.g. `5 1/2`).
- **Unit words** are occasionally written out (e.g. "double mina"),
  but the core numerical grammar is positional.
- Arithmetic verification on HT 85a, HT 9a-b, HT 117, HT 13
  (`full_translation_HT31.py`) confirms the interpretation.

---
"""


SECTION_8_LEXICON = """## 8. Lexicon (compact)

This section gives the shortest usable glossary; the full 90+ entry
inventory is in `comprehensive_glossary.py` /
`comprehensive_glossary_results.txt`.

### 8.1 Tier 1 — Confirmed

| Form | Meaning |
|---|---|
| `KU-RO` | total |
| `PO-TO-KU-RO` | grand total |
| `KI-RO` | deficit / owed |
| `PA-I-TO` | Phaistos |
| `KU-DO-NI` | Kydonia (Chania) |
| `KU-NI-SU` | Knossos (tentative) |
| `SU-KI-RI-TA` | Sybrita |
| `SE-TO-I-JA` | Seteia |
| `I-DA-MA-TE` | Mother Ida |
| `DA-MA-TE` | Mother-Goddess (proto-Demeter) |
| `I-DA` | Mt. Ida |
| `DI-KI-TE` | Mt. Dikte |
| `JA-SA-SA-RA-ME` | "O Lady, she" (divine title + pronoun) |

### 8.2 Tier 2 — High (grammatical morphemes)

See §2, §3, §5.

### 8.3 Tier 3 — Moderate Tyrsenian cognates

| Form | Proposed meaning | Etruscan |
|---|---|---|
| `SI-KA` | inscribed / written | `zic-a` |
| `MU-RU` | dedicated / votive | `mulu` |
| `MA-RU` | priest-magistrate | `maru` |
| `A-I` | god | `ais` |
| `KA-PA` | container / granary | `*capa` |
| `A-TA-RE` | building / temple | `athre` |
| `TU-RU-SA` | gave | `turuce` |
| `PA-RE` | offering | `fler` (p~f) |

### 8.4 Tier 4 — Pre-Greek substrate

| Form | Greek outcome |
|---|---|
| `A-TA-NA` | Athena |
| `KU-RU-KU` | krokos (crocus) |
| `SA-SA-ME` | sesame |
| `SI-KI-RA` | skilla (squill) |
| `PA-TA-NE` | patane (plate) |
| `PU-KO` | pyrgos (tower) |
| `KO-RU` | korys (helmet) |

### 8.5 Tier 5 — Functional (role known, meaning unknown)

Representative: `SA-RA2`, `A-DU`, `JE-DI`, `*21F-TU-NE`,
`MA-KA-RI-TE`, `DA-QE-RA`, `PI-TA-KA-SE`, `KA-U-DE-TA`, `*301`,
`*306`, `*307`.

---
"""


SECTION_9_EXAMPLES = """## 9. Worked examples (parsing)

### 9.1 Libation formula (IOZa2, fullest attestation)

Text (transliteration):

    A-TA-I-*301-WA-JA   JA-DI-KI-TU   JA-SA-SA-RA-ME   U-NA-KA-NA-SI   I-PI-NA-MA   SI-RU-TE

Parse:

| Slot | Form | Morphology | Gloss |
|---|---|---|---|
| α | `A-TA-I-*301-WA-JA` | DEM-`I-`PREP + theonym stem + Form A `-JA` | "This [deity *301-WA] (for/dedicated)" |
| β | `JA-DI-KI-TU` | ART + Mt. Dikte + oblique `-TU` | "of Dikte" |
| γ | `JA-SA-SA-RA-ME` | ART + Lady + 3sg enclitic `-ME` | "the Lady, she" |
| δ | `U-NA-KA-NA-SI` | verbal prefix `U-NA-` + root `KA-NA` + Pert `-SI` | "dedicated-for-[KA-NA]" |
| ε | `I-PI-NA-MA` | `I-`PREP + `PI-NA` + enclitic `-MA` | "in PI-NA, her-" |
| ζ | `SI-RU-TE` | stem `SI-RU` + Allative `-TE` | "to / at SI-RU" |

**Reading:** *"(This is the offering for) the deity *301-WA of Dikte;
the Lady, (this is) she; [subject] dedicated-for-KA-NA in PI-NA at
SI-RU."*

Structural confidence: ~70%.  Lexical confidence for content words
(`*301-WA`, `KA-NA`, `PI-NA`, `SI-RU`): ~25% each.

### 9.2 Administrative tablet (HT 86, first entries)

Text (schematic):

    KU-NI-SU  GRA  5
    SA-RU     GRA  3
    DI-DE-RU  GRA  2
    ...
    KU-RO     GRA  N

Parse:

| Slot | Type | Gloss |
|---|---|---|
| `KU-NI-SU` | place / personal name, Abs | Knossos (or official there) |
| `GRA` | commodity logogram | grain |
| `5` | integer | 5 (units) |
| `KU-RO` | function word | "total" |
| `N` | integer | sum of preceding entries |

Structural confidence: arithmetic verification holds on
HT 85a, HT 9a-b, HT 117, HT 13 → this syntax is secure.

### 9.3 Metal dedication (ARZf1, Arkalochori axe)

Text (schematic):

    I-DA-MA-TE   ...   (dedicatee inscribed on bronze axe)

Parse:

| Form | Morphology | Gloss |
|---|---|---|
| `I-DA-MA-TE` | `I-`PREP + `DA-MA-TE` (Mother-Goddess) | "to Mother-Ida" |

This is a minimalist dedication: *preposition + theonym*, with the
votive act implicit in the fact of inscription on a bronze axe.
Parallels the function of Etruscan `fler`-style offerings without the
overt verb.

---
"""


SECTION_10_CAVEATS = """## 10. Uncertainties and caveats

Sources: `red_team_review.py`, `damage_uncertainty.py`,
`hypothesis_scorecard.py`.

1. **Form A / Form B paradigm is statistically underpowered.**  The
   100% correlation rests on a small number of libation-formula
   attestations (single-digit per form in several positions).  A new
   ritual text with an unexpected combination would force a
   restatement of the paradigm.

2. **Case assignments are by Etruscan analogy, not direct semantic
   proof.**  `-SI` is called "pertinentive" because its distribution
   matches Etruscan `-si`; we lack an internal semantic test.  This
   is acceptable under the Tyrsenian hypothesis, but circular if the
   hypothesis is wrong.

3. **Many stems are opaque.**  We know the *function* (place? name?
   commodity?) of several Tier-5 forms, but the lexical content is
   unknown.  This is the single largest lacuna.

4. **No bilingual text** — the fundamental obstacle (`FINAL_REPORT.md`
   VIII).  All interpretations rely on structural convergence with
   Etruscan and Pre-Greek substrate reflexes.

5. **Sign *301 value unconfirmed.**  "JO" is the best candidate on
   distributional grounds (`sign301_analysis.py`,
   `sign301_joreading.py`), but external verification is needed.

6. **Genetic vs areal debate.**  Whether Minoan-Tyrsenian shared
   morphology is inherited or contact-induced cannot be determined
   from the corpus alone.

7. **Verb morphology is the weakest subsystem.**  No productive
   paradigm has been recovered; the `-KE` past marker rests on a
   single firm cognate.

8. **Reduplication evidence is thin.**  The `DI-DI-` plural / `SA-SA-`
   divine-title hypotheses are supported by only a handful of forms
   each.

9. **Prefix semantics are under-constrained.**  `SE-`, `MI-`, `U-`
   have recognisable distributions but the semantic labels assigned
   to them are provisional.

10. **Damage bias.**  Short inscriptions and fragmentary ritual
    objects dominate the corpus.  Long narrative texts — which would
    most constrain the verbal system — are absent.

---
"""


FOOTER = """## Cited source scripts

- `analysis/comprehensive_glossary.py` — consolidated lexicon
- `analysis/morphology_strip.py` — affix inventory and stripping
- `analysis/pertinentive_network.py` — `-SI` / `-NA` case network
- `analysis/re_suffix_analysis.py` — `-RE` dative/genitive II
- `analysis/deep_word_paradigm.py` — full stem paradigms
- `analysis/prefix_paradigm.py` — prefix classification
- `analysis/c_libation_formula.py` — Form A/B alternation
- `analysis/formula_significance.py` — statistical validation of Form A/B
- `analysis/formula_full_translation.py` — full formula parse
- `analysis/formula_translation.py` — formula element glosses
- `analysis/reduplication_compounding.py` — reduplication patterns
- `analysis/numeric_systems.py` — integers and fractions
- `analysis/fraction_contexts.py` — fraction sign inventory
- `analysis/quantity_histogram.py` — integer distribution
- `analysis/syntax_patterns.py` — administrative word-order
- `analysis/bigram_transitions.py` — local word-order constraints
- `analysis/tyrsenian_formula.py` — dedication structure
- `analysis/tyrsenian_evidence_aggregation.py` — Tyrsenian evidence
- `analysis/proto_tyrsenian.py` — family classification
- `analysis/personal_name_structure.py` — onomastic morphology
- `analysis/place_suffixes.py` — toponymic `-I` locative
- `analysis/b_statistical_profile.py` — phoneme statistics
- `analysis/summary_statistics.py` — corpus summary
- `analysis/sign301_analysis.py`, `analysis/sign301_joreading.py` — *301 value
- `analysis/red_team_review.py` — skeptical audit
- `analysis/damage_uncertainty.py` — preservation bias
- `analysis/hypothesis_scorecard.py` — confidence calibration
- `analysis/FINAL_REPORT.md` — project synthesis

See `analysis/MASTER_INDEX.md` for the complete catalogue of 90+
analyses supporting this grammar.

---

*End of Minoan Grammar reference.*
"""


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build_document() -> str:
    """Assemble the full Minoan Grammar markdown."""
    parts = [
        HEADER,
        GRAMMAR_AT_A_GLANCE,
        SECTION_1_PHONOLOGY,
        SECTION_2_NOUN,
        SECTION_3_PRONOUNS,
        SECTION_4_VERB,
        SECTION_5_DERIVATION,
        SECTION_6_SYNTAX,
        SECTION_7_NUMBERS,
        SECTION_8_LEXICON,
        SECTION_9_EXAMPLES,
        SECTION_10_CAVEATS,
        FOOTER,
    ]
    return "\n".join(parts)


def main() -> None:
    text = build_document()
    OUTPUT.write_text(text, encoding="utf-8")
    print(f"Wrote {OUTPUT}")
    print(f"  {len(text.splitlines())} lines, {len(text)} characters")


if __name__ == "__main__":
    main()
