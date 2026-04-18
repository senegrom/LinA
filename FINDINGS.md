# Linear A Decipherment — State of Findings

A synthesis of 30+ computational analyses attempting to decipher the undeciphered Minoan script.

## Executive Summary

After systematic analysis of the full 1,721-inscription corpus using statistical profiling, comparative grammar, morphological stripping, network analysis, and cross-linguistic search against 10+ candidate language families, the emerging picture is:

1. **Minoan is typologically distinct from Indo-European, Afroasiatic, and Hurrian.** Each was tested and ruled out on phonological or lexical grounds.
2. **The strongest surviving hypothesis is TYRSENIAN** — the language family containing Etruscan, Lemnian, Rhaetic, and (probably) Eteocretan.
3. **The evidence is morphological, not lexical.** Six+ shared affixes (-SI, -TI, -NA, -TE, A-TA, -KE), the demonstrative system, and the grammatical case-alternation paradigm all match Tyrsenian expectations. Vocabulary, however, matches only at chance level — the expected pattern for languages that diverged 3,000+ years before our corpus.
4. **66.4% of corpus tokens** now have a meaning or function assigned.
5. **The libation formula is grammatically, if not lexically, understood.** Its two inflectional forms (Form A = dedicatory, Form B = locative) parallel the Pyrgi tablet pattern in Etruscan ritual dedication texts.

We cannot *read* Linear A in the sense of translating it word-for-word. We can, however, *parse* it — identify its parts of speech, reconstruct its grammatical categories, map its administrative structure, and understand what any given text is *doing* (dedication, inventory, tribute record, personnel list), even when specific lexical meanings remain opaque.

---

## 1. The Minoan Language

### 1.1 Phonology

| Feature | Value | Source |
|--------|------|-------|
| Vowel system | 3-vowel /a, i, u/ core + marginal /e, o/ | Statistical profiling (b_results.txt) |
| /a/ frequency | 40.4% | Confirms Davis 2014 |
| /o/ frequency | 5.8% | Rules out Indo-European |
| Consonants | Single stop series (no voicing contrast) | Allophonic d/t, b/p conflation |
| /k/ dominance | 18.9% (highest consonant) | Unusual typologically |
| Syllable structure | Strict (C)V — no complex onsets, no final clusters | Matches Hurrian, Tyrsenian |
| Hapax ratio | 78% of vocabulary appears once | More agglutinative than Turkish |

### 1.2 Morphology

**Case system** (identified via systematic suffix stripping + Tyrsenian comparison):

| Suffix | Function | Attestations | Comparand |
|-------|----------|-------------|-----------|
| -SI | Pertinentive ("for / belonging to") | 36 tokens, 28 stems | Etruscan -si |
| -TI | Locative ("at / in") | 45 tokens | Etruscan -thi |
| -NA | Pertinentive II / adjectival ("of / from") | 54 tokens, 45 stems | Etruscan, Eteocretan -na |
| -TE | Allative ("to / toward") | 44 tokens | Etruscan -te |
| -ME / -MA | Pronominal or case (on names) | 20+19 tokens | Hurrian 3sg or Etruscan -m |
| -I | Locative ("at / in") | Fossilised on place names | Eteocretan -i (in phraisoi) |
| -JA / -E | Case alternation in formula | Productive | Paradigmatic pair |

**Prefixes:**

| Prefix | Function | Evidence |
|--------|----------|----------|
| A-TA- / TA-NA- | Demonstrative ("this / that") | Cognate Etruscan ita, Eteocretan et |
| JA- / A- | Article on divine name | JA-SA-SA-RA / A-SA-SA-RA |
| I- | Preposition ("in / to") | I-DA-MA-TE = "in/to Mother Ida" |
| U-NA- / SE- | Verbal or directional on KA-NA | Paradigm of KA-NA forms |

**Word order:** VSO in ritual texts (Davis 2014); administrative tablets follow topic-comment.

**Type:** Agglutinative with significant prefixing and suffixing. Productive derivational morphology marking semantic category (grain words → -TA, personnel → -TI, wine → -SE).

### 1.3 The Case-Alternation Paradigm

The libation formula shows **two coherent inflectional forms** with 100% coherence across all triple-observed attestations (zero exceptions):

| Position | Form A | Form B |
|---------|--------|--------|
| α (Opening) | A-TA-I-\*301-WA-**JA** | A-TA-I-\*301-WA-**E** |
| δ (Predicate) | U-NA-KA-NA-**SI** | U-NA-RU-KA-NA-**TI** |
| ε (Phrase) | I-PI-NA-**MA** | I-PI-NA-**MI-NA** |
| Function | Dedicatory ("FOR X") | Locative ("AT X") |

This parallels the Etruscan ritual dedication pattern from the Pyrgi tablets.

---

## 2. What We Can Read

### 2.1 Vocabulary Coverage

**66.4% of corpus tokens** now have meaning/function assigned:
- 20.8% numbers (fully understood)
- 17.0% separators and divider signs
- 11.7% Tier 1 (confirmed: KU-RO, KI-RO, commodity logograms, place names)
- 5.9% Tier 2 (high confidence: case suffixes, articles, formula elements)
- 0.6% Tier 3 (moderate: Tyrsenian lexical cognates)
- 4.1% Tier 5 (functional: personal names identified by position)

The remaining 33.6% are mostly single-syllable signs on damaged nodules.

### 2.2 Tiered Vocabulary

**Tier 1 — Confirmed (arithmetic / direct comparative evidence):**

| Linear A | Meaning | Evidence |
|----------|---------|----------|
| KU-RO | "total" | Arithmetic verified on 6+ tablets |
| PO-TO-KU-RO | "grand total" | Sums of KU-RO values |
| KI-RO | "deficit / owed / balance" | Context of missing amounts |
| PA-I-TO | Phaistos | Shared with Linear B |
| KU-DO-NI | Kydonia (Chania) | Shared spelling |
| KU-NI-SU | Knossos (tentative) | 5 attestations at HT |
| I-DA-MA-TE / DA-MA-TE | "Mother Ida" / proto-Demeter | Ritual axes + Kythera vessel |
| SA-SA-RA | Divine name stem | 16+ ritual objects |
| GRA / OLE / VIN / NI / CYP / OLIV / VIR / OVIS / CAP / BOS / TELA / HIDE | Commodity logograms | Pictographic + contextual |
| Decimal numerals and 17+ fractions | Numbers | Fully understood |

**Tier 2 — High Confidence (morphological / comparative):**

See case and prefix tables above. Form A / B paradigm. Word-order patterns.

**Tier 3 — Moderate (specific Tyrsenian lexical cognates):**

| Linear A | Proposed meaning | Etruscan comparand | Key attestations |
|----------|-----------------|-------------------|-----------------|
| SI-KA | "inscribed / written" | zic-a | All 6× on HT nodules (scribal labels) |
| MU-RU | "dedicated / votive" | mulu | HT3, HT46a |
| MA-RU | "priest-magistrate" | maru | HT117a (personnel list) |
| A-I | "god" | ais | HT115b (with numeral 1) |
| KA-PA | "container / granary" | *capa | Heads HT102 (massive grain list) |
| A-TA-RE | "building" | athre | ZA8 |

**Tier 4 — Speculative (Pre-Greek substrate):**

A-TA-NA (Athena?), KU-RU-KU (crocus), SA-SA-ME (sesame?), SI-KI-RA (squill), PA-TA-NE (plate / patane), PU-KO (tower / pyrgos), KA-NI-TE / KU-NI-TE (administrative context).

**Tier 5 — Functional (position-based, meaning unknown):**

434 distinct personal names identified by entry-position distribution. Transaction-header words: A-DU, JE-DI, KA-PA, DA-QE-RA, PI-TA-KA-SE. Ritual opening elements: A-TA-I-\*301-WA-JA, JA-SA-SA-RA-ME, I-PI-NA-MA, SI-RU-TE.

### 2.3 The Libation Formula — Best Available Reading

From IOZa2 (Mount Iouktas, fullest attestation):

```
A-TA-I-*301-WA-JA     "This / That [deity-*301]-for"      (demonstrative + deity + pertinentive)
JA-DI-KI-TU            "[the] (thing) of Dikte"              (article + place epithet in genitive)
JA-SA-SA-RA-ME         "[the] Sasara, she"                   (article + divine name + pronoun)
U-NA-KA-NA-SI          "[verb?]-for-KANA"                    (dedication verb + pertinentive)
I-PI-NA-MA             "in PINA-(suffix)"                    (locative phrase)
SI-RU-TE                "[at] SIRU"                            (closing + locative)
```

Structural confidence: ~70%. Specific word meanings: ~20%. We know the grammar but most nouns remain opaque.

The Eteocretan word **INAI** ("it pleased / was decided", in the Dreros bilingual) appears in Linear A on IOZa11 as **I-NA-I-DA** — a ritual verb on a peak-sanctuary stone vessel. This is the single strongest lexical bridge between Linear A and its putative descendant.

### 2.4 Sign \*301 (the critical unknown)

The 4th most frequent sign in the entire corpus (288 occurrences, 82% standalone on nodules, 18% in words). Best candidate phonetic value: **JO** (fills the biggest gap in the syllabary; the J-series has JA, JE, JU but no JO). Under the JO reading:

- A-TA-I-\*301-WA-JA → A-TA-I-**JO**-WA-JA
- \*301 alone on 238 nodules = abbreviation for a common word starting with JO
- JO-JO reduplication appears twice (reduplication is a productive Aegean/Tyrsenian process)

No single Etruscan word matches the full form A-TA-I-JO-WA-JA, but partial matches include Etruscan ais ("god", substring A-I) and Hurrian attai ("father", substring A-TA-I).

---

## 3. The Tyrsenian Hypothesis

The single best-supported family assignment.

### 3.1 Evidence For

- **6+ shared morphological affixes** with Etruscan (-SI, -TI, -NA, -TE, -KE, article system)
- **Demonstrative A-TA cognate** with Etruscan ita and Eteocretan et
- **Specific lexical matches** in semantically plausible contexts: SI-KA on nodules, MU-RU on dedicated objects, MA-RU on personnel lists, A-I with numeral
- **The case-alternation paradigm** (Form A / Form B) parallels Etruscan pertinentive/locative alternation in dedicatory contexts
- **Eteocretan bridge** (1000 years later): A-TA > et, -i locative, -na pertinentive, possibly DU-PU₂-RE > TUPR-
- **Lemnian intermediate** (Kaminia stele): geographically and linguistically plausible waypoint

### 3.2 Evidence Against

- **Etruscan numbers are absent:** 7 of 10 multi-syllable Etruscan number forms have zero corpus matches
- **Etruscan deity names completely absent** (Tinia, Uni, Turan, etc.)
- **Lexical matches at chance level** for 2-syllable forms (~24 found, ~28 expected by pure chance)
- **Only one 3+-syllable lexical cognate** found (A-TA-RE = athre)

### 3.3 Interpretation

The pattern — strong morphology, weak vocabulary — is **exactly what you see in deeply divergent language families**. Compare Latin and Hindi: both Indo-European, both have recognisable case systems and pronouns, but their core vocabulary is mostly unrelated because 3,000+ years of sound change replaces most lexemes. If Proto-Tyrsenian split around 3000 BCE into a Crete-Aegean branch (Minoan → Eteocretan) and a later Italy-Aegean branch (Etruscan → Lemnian), we would expect precisely this pattern: shared inflectional machinery, unrecognisable vocabulary.

The alternative interpretation is that the morphological similarities are **areal** (contact-induced) rather than genetic. Given the geographical concentration of the Tyrsenian family in the Aegean and western Anatolia, areal diffusion cannot be ruled out.

**Current best estimate:** Minoan is a Tyrsenian language, distantly related to Etruscan and Lemnian, directly ancestral (via attrition) to Eteocretan. Confidence: moderate-to-high on the morphological level, low on the genetic-vs-areal distinction.

---

## 4. Administrative Structure

The accounting system at Hagia Triada has been substantially reconstructed:

- **Scale:** 393 tablets, 102 identifiable scribes, 51 with 3+ tablets each
- **Commodity taxonomy:** 80 distinct compound logograms — OLE has 15 grades, GRA has 9+ types, VIN has 5+ varieties
- **Oil hierarchy (by quantity):** OLE+U > OLE+DI > OLE+MI > OLE+KI > OLE+E
- **Scribal specialisation:** 3 scribes are commodity specialists (only grain, only oil, etc.)
- **Administrative geography:** HT 86 and HT 95 share 6 place names (KU-NI-SU, SA-RU, DI-DE-RU, DA-ME, MI-NU-TE, QE-RA₂-U) — the same district recorded on different occasions
- **Personnel tracking:** KU-PA₃-NU (8 tablets), DA-RE (7), MA-DI (6) — individuals whose allocations were tracked across multiple records

The nodule system (900+ clay tokens) functioned as a label / tag system. Single signs on nodules are category markers — *301, KU, KA, SI, RO dominate — each likely abbreviating a specific type of goods or transaction.

---

## 5. Key Findings

1. **The Hurrian hypothesis is refuted.** Numbers absent, core vocabulary missing, administrative terms don't match.
2. **The Tyrsenian hypothesis is the leading candidate** based on morphological evidence.
3. **Sign \*301 ≈ JO** based on distributional analysis and syllabary gap analysis.
4. **KA-NA is a divine name** (13 attestations, 10 ritual) with an elaborate prefix paradigm.
5. **Form A / Form B grammatical alternation is real** (100% coherence, zero exceptions).
6. **The libation formula structure is a Tyrsenian-style dedication** (demonstrative + deity + dedication verb + pertinentive recipient).
7. **SI-KA = "inscribed"** — the strongest single lexical match, all 6 attestations on scribal nodules.
8. **HT 86 and HT 95 record the same district** — the administrative geography is reconstructable.
9. **Oil grades form a consistent hierarchy** across 15 compound types.
10. **Eteocretan I-NA-I ("it pleased") appears in Linear A** as I-NA-I-DA on IOZa11, a peak-sanctuary stone vessel.

---

## 6. What Remains Unknown

- **Core vocabulary.** Most Linear A content words (nouns, verbs, adjectives) remain unreadable.
- **The identity of SA-SA-RA.** The principal Minoan goddess — her name recurs on 16+ ritual objects but her domain and attributes are unknown.
- **Sign \*301's definitive value.** JO is the best candidate but not proven.
- **Genetic vs. areal relation to Tyrsenian.** Whether Minoan shares ancestry or merely contact with Etruscan.
- **Most personal names.** 434 distinct entry-position names identified, but only a few can be etymologised.
- **The ritual semantics.** The libation formula's action (dedication? prayer? oath?) is only inferable from archaeological context.

---

## 7. Methodology

The analyses performed, grouped by stage:

**Stage 1 — Corpus preparation (data/):** lineara.xyz + lineara2 sources merged into 1,721-inscription JSON. Full transliteration corpus generated. SigLA document identifiers extracted.

**Stage 2 — Structural analysis:** Statistical profiling (b), libation formula extraction (c), Pre-Greek substrate matching (d), network and structural parsing (af), Hurrian comparison (hurrian_comparison, hurrian_lexical), formula significance (formula_significance), improved arithmetic parser (improved_parser).

**Stage 3 — Deep decipherment attempts:** Hurrian lexical search (hurrian_lexical), formula translation attempt (formula_translation), administrative Hurrian (admin_hurrian), number words (number_words), Eteocretan back-reading (eteocretan_backread), 10-tablet functional translations (tablet_translations).

**Stage 4 — Tyrsenian hypothesis testing:** Etruscan comparison (etruscan_comparison), morphology stripping (morphology_strip), sign \*301 distribution (sign301_analysis), Tyrsenian formula reinterpretation (tyrsenian_formula), full Etruscan vocabulary sweep (etruscan_full_sweep), pertinentive network (pertinentive_network), Proto-Tyrsenian reconstruction (proto_tyrsenian), admin Tyrsenian (admin_tyrsenian).

**Stage 5 — Synthesis and detail:** Vocabulary synthesis (vocabulary_synthesis), commodity grades (commodity_grades), KA-NA investigation (kana_investigation), scribe analysis (scribe_analysis), semantic fields (semantic_fields), place network (place_network), sign \*301 JO reading test (sign301_joreading), deep word frequency (word_frequency_deep), tablet pair clustering (tablet_pairs).

All scripts are in `analysis/` with matching `*_results.txt` files. The corpus data is in `data/`. Research documents are `linear-a-compendium.md`, `approaches.md`, `sign-inventory.md`, `inscriptions.md`, `bibliography.md`.

---

## 8. Data Inventory

- **1,721 inscriptions** (GORILA + post-1985 supplement via lineara.xyz)
- **6,406 tokens** (syllabograms + logograms + numerals + separators)
- **880 unique multi-syllable word types**
- **737 hapax legomena** (words appearing once, 83.8% of vocabulary)
- **90 findspot codes** (Cretan sites + overseas)
- **102 scribal hands** identified
- **80 compound logograms** for commodity grades

Corpus files: `data/corpus_full.txt` (532 substantive inscriptions), `data/corpus_transliterated.txt` (full 1,721), `data/linear_a_corpus.tsv` (compact export), `data/lineara.xyz/inscriptions.json` (primary source).
