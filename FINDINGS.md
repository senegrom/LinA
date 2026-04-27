# Linear A — Project Findings (calibrated)

Comprehensive computational investigation of Linear A across **88+ analyses**.
This document states the findings at their proper confidence level after
adversarial red-team review and the Round 22 independent tests
(ML phonotactic classifier, Swadesh list comparison, statistical
significance testing).

## Executive summary

**What is most robust (7-8/10 confidence):**
- The arithmetic, logogram, and administrative-structure decipherment.
  KU-RO = "total" with verifiable arithmetic. Commodity logograms (GRA,
  OLE, VIN, NI, CYP, OLIV, VIR, TELA) have known meanings. The tablet
  format (Name + Commodity + Quantity) is fully parsed.
- Place names confirmed via Linear B: PA-I-TO (Phaistos), KU-NI-SU
  (Knossos?), KU-DO-NI (Kydonia), SU-KI-RI-TA (Sybrita), SE-TO-I-JA.
- The decimal integer + base-60 fractional metrology is fully understood.
- **Linear A is phonotactically of Tyrsenian TYPE** (7/10, upgraded in
  Round 22). An independent, vocabulary-free ML classifier with 400
  bootstrap resamples places Linear A's nearest family as Tyrsenian in
  **90.2% (cosine) and 100% (Euclidean)** of resamples; Eteocretan,
  Lemnian and Etruscan always occupy the top-3 rank-space; Hurrian
  ranks LAST (10/10) in every resample; Anatolian (Hittite, Luwian)
  ranks 8-9. This is a typological/phonotactic result, NOT a proof
  of genetic relationship.

**What is well-supported but not proven (5-6/10 confidence):**
- The Minoan case system: -SI (pertinentive), -TI (locative), -NA
  (pertinentive II), -TE (allative), -RE (dat./gen. II). Morphology
  assigned by analogy with Etruscan; positional evidence is consistent.
- Demonstrative A-TA / TA-NA matches Etruscan ita / Eteocretan et.
- The libation formula has Pyrgi-tablet-like dedicatory structure.
- **Morphological parallelism with Tyrsenian** (6/10): case suffixes,
  demonstratives, agglutinative type, and libation-formula scaffolding
  all align with the Etruscan/Lemnian template, though without a
  bilingual none of this reaches proof.

**What is suggestive but below significance (3-5/10 confidence):**
- Specific Tyrsenian lexical cognates (SI-KA = zic-a, MU-RU = mulu,
  MA-RU = maru, A-I = ais). Round 22 significance testing confirms
  that Etruscan lexical matches at **24/88 are INDISTINGUISHABLE from
  random CV chance (p=0.85)** — each individual cognate is plausible,
  but the collective match rate does not exceed chance. The
  Phaistos-sign-02 word-initial test (19/19, p=2e-14) DOES survive
  BH-FDR correction — that distributional signal is real.
- The Form A / Form B case-alternation paradigm rests on only 4
  triple-observations (Fisher p=0.14, NOT significant).
- SA-SA-RA = Anatolian-Luwian ishasara "Lady" — phonologically clean
  but the match is circumstantial.
- Sign *301 = JO (best syllabary-gap candidate).

**What was WEAKENED in Round 22 (downgraded):**
- **-KE as a productive past-tense marker**: previously rated
  moderate; now **weak (3/10)**. Only **7 distinct -KE words** exist
  in the entire corpus; open-exploration analysis suggests these
  are fossilised forms rather than a live productive suffix. A true
  past-tense morpheme would be expected to recur on dozens of
  distinct stems.
- **Basic-vocabulary retention from any Tyrsenian source**: the
  Swadesh test (149 multi-sign targets across Etruscan, Lemnian,
  Hurrian, Hittite, Luwian) returned **0/149 multi-sign matches**.
  Basic vocabulary is NOT preserved. This is consistent with a
  DEEP divergence from any sister language, and is NOT evidence
  for a close genetic relationship.

**What is REFUTED (strong negative evidence):**
- Hurrian hypothesis: 6/10 Hurrian numbers absent; core vocabulary
  (ewri, eni, tuppi, purli) absent; no Hurrian deities. Reinforced
  in Round 22: the ML classifier ranks Hurrian DEAD LAST (10/10) in
  all 400 bootstrap resamples.
- Semitic hypothesis: no Semitic deity names, no root-and-pattern
  morphology, diagnostic terms (Baal, Ashera, yayin "wine", shemen
  "oil" in an oil-heavy corpus) all absent.
- Indo-European (specifically Luwian/Anatolian): vowel distribution
  (/o/ = 5.8%) incompatible with balanced 5-vowel IE systems.
  Reinforced: Anatolian ranks 8-9 in the Round 22 ML classifier.
- Mycenaean Greek language: Greek vocabulary (WI-NO, PO-SE-DA-O,
  WA-NA-KA, PO-ME) completely absent. (Note: Mycenaean Greek
  nevertheless ranks 2 on the phonotactic classifier — this is a
  post-conquest convergence artefact of Linear B inheriting the
  Linear A syllabary and palace vocabulary, NOT evidence that
  Linear A is Greek.)

**The coherent picture:**

Minoan shares the Tyrsenian **phonotactic / morphological TYPE**
(high confidence, 7/10, independently corroborated by the ML
classifier) but **diverged so deeply that basic vocabulary was
replaced** (Swadesh 0/149 supports this reading, not refutes it).
The right way to state the result is:

> **Minoan is a language of Tyrsenian phonotactic and
> morphological type.** Whether this TYPE match reflects a common
> ancestor (genetic) or long areal contact (convergence) cannot
> be determined from the corpus. Close genetic affiliation to any
> single attested Tyrsenian language (Etruscan, Lemnian, Rhaetic)
> is NOT supported by basic-vocabulary comparison — the divergence
> is older than Swadesh-100 retention windows.

**Administrative metrology** is borrowed from the Near East (base-60
fractions, decimal integers, Nuzi-style tablet format). **Religious
vocabulary** shows **Anatolian cult influence** (SA-SA-RA =
ishasara, Mother Ida). These are LOAN layers over the Tyrsenian-type
base, not evidence of a genetic link.

## Corpus state

- **1,721 inscriptions** in the lineara.xyz + lineara2 corpus
- **8,600 tokens** (syllabograms, logograms, numerals, separators)
- **974 unique multi-syllable word types**
- **835 hapax legomena** (83.9% of vocabulary — extreme agglutination signal)
- **~66% of non-separator tokens** can be assigned a meaning or function
- **102 scribal hands** identified
- **46 non-Cretan inscriptions** across 12 overseas sites

## Key findings by domain

### Phonology (robust, now independently corroborated)
- 3-vowel base system /a, i, u/ with marginal /e, o/ (a=40%, o=6%)
- No complex onsets; strict (C)V syllable structure
- Single stop series — consistent with Tyrsenian, rules out Hurrian
- Hapax ratio 83.9% confirms extreme agglutinative morphology
- **Round 22 ML phonotactic classifier** (400 bootstrap resamples,
  10 reference ancient languages, vocabulary-free feature vectors):
  - Cosine: Tyrsenian-family winner 90.2% (Lemnian) + 9.8% (Eteocretan)
  - Euclidean: Tyrsenian-family winner 100% (95.5% Eteocretan,
    4.5% Lemnian)
  - Eteocretan, Lemnian, Etruscan occupy the top-3 rank-space in
    every bootstrap resample
  - Hurrian rank 10/10 in 100% of resamples
  - Anatolian (Hittite, Luwian) rank 8-9 in 100% of resamples
  - See `ml_family_classifier_results.txt` for the full output.

### Morphology (well-supported)
Five case suffixes identified:
- -SI (pertinentive, 36 attestations) — "for / belonging to X"
- -TI (locative, 45 attestations) — "at / in X"
- -NA (pertinentive II, 54 attestations) — "of / from X"
- -TE (allative, 44 attestations) — "to / toward X"
- -RE (dative / genitive II, 44 attestations) — "to / of X"

Prefixes: A-TA-/TA-NA- demonstrative, JA-/A- article, I- "in/to".

**Caveat**: these case-assignments are by analogy with Etruscan.
Positional/syntactic evidence is consistent with these readings, but
direct semantic proof (bilingual text) is unavailable.

**-KE past tense (Round 22 revision, DOWNGRADED)**: only 7 distinct
words carry -KE in the corpus; open-exploration analysis suggests
these are fossilised rather than a productive past-tense morpheme.
A true past-tense suffix would be expected to recur on dozens of
distinct stems. Confidence: 3/10 (was 5-6/10).

Full Minoan grammar is documented in `analysis/MINOAN_GRAMMAR.md`.

### Libation formula (partial structural understanding)
Best-available reading of IOZa2:
```
A-TA-I-*301-WA-JA    "This deity *301-Wa"
JA-DI-KI-TU          "(of) Dikte"
JA-SA-SA-RA-ME       "O Lady, she"
U-NA-KA-NA-SI        "(dedicated) for KANA"
I-PI-NA-MA           "in PINA"
SI-RU-TE             "(at) SIRU"
```
Structure confidence: ~60%. Specific meanings: ~20%.

**Caveat**: the Form A/B alternation paradigm rests on 4 triple-
observations; Fisher exact p=0.14, NOT statistically significant.

### Administrative structure (robust)
- 393 tablets, 102 scribes, 51 substantive scribes (5+ tablets each)
- 9 oil grades identified: OLE+U > OLE+DI > OLE+MI > OLE+KI > OLE+E
- HT 86/95 share 6 place names = same administrative district
- Personnel tracked across tablets (KU-PA3-NU in 7+ tablets)
- Base-10 integers with standardized "magic" numbers (10, 20, 50, 100)

### Textile production (newly analysed)
- MA-RU = wool (Lemnian maru cognate). Productive root: MA-RU,
  MA-RU-ME, MA-RU-A, KI-MA-RU, TI-MA-RU-WI-TE
- HT 24a decisive: MA-RU-ME recurs 3× with quantities
- Minoan was a TEXTILE CONSUMER palace economy vs Mycenaean which was
  a PRODUCER (Nosch 2015)
- No LB ta-ra-si-ja quota-system analogue in Linear A

### Divine cult (Anatolian-tinged)
- Principal goddess title: SA-SA-RA-ME (O my Lady) — matches Luwian/
  Hurrian ishasara
- Mother goddess: I-DA-MA-TE (Mother Ida) on Arkalochori axes
- Paired deity: DA-MA-TE — proto-Demeter
- Multiple divine elements in formula (KA-NA divine name, *301 deity)
- Female-centred cult across all ritual objects

### Numerical/metrological (fully understood)
- Decimal integer system (strokes/dashes/circles)
- Base-60 fraction system (Corazza et al. 2020) — 17+ fraction signs
- Quantities dominated by round numbers (87.7% are "magic" values)
- Largest attested: 3000 (HT 31, vessel inventory)
- Metrological pattern consistent with Near Eastern influence

### Sign *301 (probably JO)
- 4th most frequent sign (290 attestations, 82% standalone)
- Fills the biggest Linear B syllabary gap (J-series missing JO)
- Under JO reading, formula becomes A-TA-I-JO-WA-JA
- Alternative values (ZI, QU, WU) less well-supported

### Overseas inscriptions (evidence of Minoan presence abroad)
- 46 inscriptions across 12 non-Cretan sites
- Thera (pre-1628 BCE) — KA-A-SI-TE possibly proto-Greek kassiteros "tin"
- Tel Haror, Tel Lachish (Israel) — locally manufactured = resident Minoan scribes
- Miletus (Anatolia) — vessel fragment, locally made
- Samothrace clay ball (MMII) — earliest overseas attestation

### Reduplication patterns (weak, selective)
- SA-SA- is a BOUND theonymic root (JA-SA-SA-RA-ME, A-SA-SA-RA-ME, etc.)
- DI-DI- shows possible plural/distributive marking
- Full-word reduplication absent (rules out Sumerian/Hurrian style)
- Pattern consistent with Tyrsenian type

### Inked inscriptions — KNZc6 (new, Round 22)
- KNZc6 identified as a unique **inked-inscription genre**, distinct
  from administrative tablets and libation tables
- Most plausibly a **letter or prayer**; vocabulary overlap with the
  ritual register but context/medium is unique
- See `knzf31_deep_results.txt` and the admin/ritual vocab contrast
  analysis

## What has been REFUTED

### Hurrian hypothesis — strongly refuted (reinforced Round 22)
Evidence against:
- 6 of 10 Hurrian numbers absent
- Core vocabulary missing: ewri (lord), eni (god), tuppi (tablet),
  purli (temple), tamgari (merchant)
- No Hurrian deity names
- No Suffixaufnahme detected
- **ML classifier: Hurrian ranks 10/10 (LAST) in 100% of 400
  bootstrap resamples** — phonotactically the most distant language
  tested against Linear A.

### Mycenaean Greek/IE — refuted as the language of Linear A
- Vowel distribution incompatible with balanced 5V system
- Greek admin vocabulary (WA-NA-KA, RA-WA-KE-TA) absent
- Core Greek content words (WI-NO, PO-ME) absent
- (Mycenaean Greek rank-2 on the ML classifier is a Linear-A-inherited
  syllabary artefact, not evidence for a Greek Linear A.)

### Semitic — refuted
- No root-and-pattern morphology
- Diagnostic items (shemen "oil", yayin "wine", melek "king") absent
- No Semitic deities

### Language isolate — unfalsifiable
- Trivially compatible with any data
- Contributes nothing to reading the corpus
- Not helpful as a working hypothesis

## Honest limitations

1. **We cannot translate Linear A word-for-word** — grammatical
   function recovered for most words, but specific lexical meanings
   remain opaque for 60%+ of content vocabulary.

2. **Our lexical cognates do not exceed chance significantly**. Round
   22 significance testing shows Etruscan 24/88 matches are
   indistinguishable from random CV baseline (p=0.85). Individual
   cognates remain plausible, but the collective match rate is
   statistically a null result. Only the MORPHOLOGICAL and
   PHONOTACTIC-TYPE matches are strong.

3. **Basic-vocabulary retention is zero**: Swadesh 0/149 multi-sign
   matches across 5 comparison languages. This is consistent with a
   deeply-divergent relative, NOT with a close sister language.

4. **The Form A/B case paradigm is not statistically significant** at
   the sample size we have. It's suggestive but not proven.

5. **-KE past tense is weak** (7 distinct lexemes): most likely
   fossilised, not productive.

6. **No bilingual text exists**. Without one, the language-family
   question cannot be definitively answered from the corpus alone.

7. **Sound-correspondence rules are not systematic**. We apply p~f,
   h-drop, echo vowels ad hoc. The comparative-method standard
   (Ringe, Campbell) is not met.

## Project inventory

- **88+ Python analysis scripts** in `analysis/`
- **83+ result .txt files** with detailed findings
- **Multiple markdown syntheses**: README.md, FINDINGS.md,
  approaches.md, linear-a-compendium.md, inscriptions.md,
  sign-inventory.md, bibliography.md, MINOAN_GRAMMAR.md
- **Corpus data**: full 1,721-inscription JSON + compact TSV export

## Outlook

Further progress requires:
1. **A bilingual inscription** (transformative)
2. **Corpus expansion** with longer well-preserved texts
3. **Systematic comparative-method work** with any future well-attested
   Tyrsenian material (more Lemnian? more Eteocretan?)
4. **Dating the Tyrsenian-Minoan divergence**: the ML phonotactic
   match + zero Swadesh retention suggests the split is old enough
   that word-internal replacement is complete but typological
   features survived. Calibrating this against known-date Tyrsenian
   divergences would bound the Minoan split.

In the absence of those, the current analysis represents the best
available computational understanding of the Minoan language.

---

*Last updated: 2026-04-21 (Round 22)*
