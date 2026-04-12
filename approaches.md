# Approaches to Deciphering Linear A

A rigorous analysis of what can realistically be attempted, given the current corpus (1,721 inscriptions, ~7,400 signs) and the state of scholarship. Each approach is assessed for feasibility, data requirements, and expected yield.

## Table of Contents

1. [The Core Problem, Restated](#1-the-core-problem-restated)
2. [Approach A: Maximise What Can Be Understood Without Knowing the Language](#2-approach-a-maximise-what-can-be-understood-without-knowing-the-language)
3. [Approach B: Constraint-Based Language Family Elimination](#3-approach-b-constraint-based-language-family-elimination)
4. [Approach C: The Libation Formula as a Mini-Rosetta Stone](#4-approach-c-the-libation-formula-as-a-mini-rosetta-stone)
5. [Approach D: The Pre-Greek Substrate — A Partial Vocabulary Hiding in Plain Sight](#5-approach-d-the-pre-greek-substrate--a-partial-vocabulary-hiding-in-plain-sight)
6. [Approach E: The Keftiu Texts — Minoan Words in Egyptian Script](#6-approach-e-the-keftiu-texts--minoan-words-in-egyptian-script)
7. [Approach F: Network Analysis of the Administrative Corpus](#7-approach-f-network-analysis-of-the-administrative-corpus)
8. [Approach G: Information-Theoretic and Statistical Profiling](#8-approach-g-information-theoretic-and-statistical-profiling)
9. [Approach H: Computational Cognate Detection at Scale](#9-approach-h-computational-cognate-detection-at-scale)
10. [Approach I: Systematic Sound-Shift Analysis (Linear A vs. Linear B)](#10-approach-i-systematic-sound-shift-analysis-linear-a-vs-linear-b)
11. [Approach J: LLMs Trained on Parallel Administrative Corpora](#11-approach-j-llms-trained-on-parallel-administrative-corpora)
12. [Synthesis: A Combined Research Program](#12-synthesis-a-combined-research-program)

---

## 1. The Core Problem, Restated

The obstacle is **not** the script — roughly 75 signs can be read using Linear B phonetic values. The obstacle is the **language**. When we sound out Linear A words, we get sequences like *a-ta-i-\*301-wa-ja* and *ja-sa-sa-ra-me* that belong to no known language.

Three conditions would each independently enable decipherment:

| Condition | Probability | Notes |
|-----------|------------|-------|
| Bilingual text discovery | Low but non-zero | Unexcavated sites at Knossos/Malia could hold one |
| Language family identification | The realistic target | Even a partial match constrains the problem enormously |
| Corpus expansion (5–10×) | Depends on excavation | Would push past Barber's statistical threshold |

Since we cannot control archaeological discoveries, the question becomes: **what can we extract from the existing corpus that would either identify the language family or maximise understanding without that identification?**

The answer is: much more than has been done, using modern computational methods on the now-digitised corpus.

---

## 2. Approach A: Maximise What Can Be Understood Without Knowing the Language

### Principle

Even without knowing the language, the administrative texts have rigid, predictable structure. Every tablet with KU-RO ("total") follows the pattern:

```
[HEADER — transaction type, place name, or date?]
[ENTRY 1: name/toponym + commodity logogram + quantity]
[ENTRY 2: name/toponym + commodity logogram + quantity]
...
[KU-RO + sum of quantities]
```

The logograms (GRA, OLE, VIN, NI, etc.) and numbers are understood. The **syllabographic words** in the name/toponym slots are what we can't read — but we can classify them precisely by their structural role.

### Method

**Step 1: Build a formal grammar of tablet structure**

Parse every tablet in the corpus into a formal schema:
- Identify header position (typically first line, before any commodity+number pairs)
- Identify entry lines (word + logogram + number)
- Identify total lines (KU-RO or PO-TO-KU-RO + number)
- Tag every syllabographic word with its structural role: HEADER, ENTRY-NAME, TRANSACTION-SIGN, TOTAL-MARKER

This is fully automatable: commodity logograms are identifiable by their Unicode codepoints; numbers follow known patterns; KU-RO and PO-TO-KU-RO are known strings.

**Step 2: Arithmetic verification**

For every tablet with KU-RO, verify whether the entry quantities sum to the total. Where they do, we have high confidence in the parsing. Where they don't, the discrepancy reveals:
- Damaged portions with missing entries
- Possible transaction terms that modify quantities (like KI-RO = "deficit")
- More complex bookkeeping (taxes, percentages)

From the corpus, tablets like HT 1 can be checked immediately:
```
HT 1: KI-RO 197, ZU-SU 70, DI-DI-ZA-KE 52, KU-PA₃-NU 109, A-RA-NA-RE 105
       70 + 52 + 109 + 105 = 336 ≠ 197
```
This tablet uses KI-RO (not KU-RO) — confirming KI-RO is NOT "total" but rather something else (the 197 is the header amount, the entries below are contributors). This kind of structural analysis is extremely productive.

**Step 3: Build a prosopographic database**

Extract every word that appears in the ENTRY-NAME position across all tablets. Cross-reference: do the same names appear at different sites? With different commodities? Do certain names always appear together?

This produces:
- A list of probable personal names (appear with small quantities, vary between tablets)
- A list of probable place names (appear in header position, may appear at multiple sites)
- A list of probable occupational or administrative terms (appear in specific structural positions across many tablets)

### Expected yield

A comprehensive structural understanding of the administrative system — what each position means, which words are names vs. places vs. terms — without needing to know the language. This is foundational for all other approaches.

### Feasibility: **High**. Can be done immediately with the existing corpus and basic scripting.

---

## 3. Approach B: Constraint-Based Language Family Elimination

### Principle

Rather than asking "what language IS this?", ask "what language families can we RULE OUT?" Each elimination narrows the search space.

### Method

**B1: Vowel frequency discrimination**

Davis's vowel frequencies (a=39.3%, i=25.7%, u=18.1%, e=14%, o=2.9%) are a powerful discriminator:

| Language Family | Typical Vowel Distribution | Match? |
|----------------|---------------------------|--------|
| Indo-European | Relatively balanced 5-vowel system | **No** — /o/ at 2.9% is impossibly low for IE |
| Afroasiatic (Semitic) | 3-vowel system /a,i,u/ but with schwa allophones | **Partially** — right basic system but wrong in morphological patterns |
| Hurrian | 4+ vowel system with prominent /a,i,u/ | **Possible** — needs testing |
| Sumerian | Complex vowel system | **Unlikely** — geographic/temporal mismatch |
| Hattic | Too poorly attested to compare | Inconclusive |
| Kartvelian (Georgian) | 5-vowel system, relatively balanced | **No** — /o/ too rare |
| Dravidian | 5-vowel system with /a/ dominant | **Worth testing** — /a/-dominance matches |
| Basque (Vasconic) | 5-vowel system | **No** — /o/ too rare |

The near-absence of /o/ (2.9%) and rarity of /e/ (14%) strongly suggest a **three-vowel base system /a, i, u/** where /e/ and /o/ represent either:
- Allophonic variants of the base vowels
- Sounds that only appear in loanwords or specific environments
- Artifacts of the Linear B value assignments (wrong phonetic mappings)

This pattern is typologically consistent with:
- Afroasiatic (but ruled out by absence of root vowel alternation)
- Some Caucasian languages
- Hurrian (which had /a, i, u, e/ with /o/ rare)
- Some ancient Anatolian substrate languages

**B2: Consonant cluster analysis (phonotactics)**

Extract all word-initial and word-final consonant patterns from the corpus. Languages have strict rules about permissible clusters:
- Does Minoan allow initial clusters like /st-, kr-, pl-/? (IE tendency)
- Or does it prefer CV.CV.CV patterns? (agglutinative tendency)
- What about word-final consonants? (Linear A's syllabary would hide them)

The syllabary limitation is important: a CV syllabary cannot distinguish between /pa-ra/ and /par-a/ or /pa-ra-n/. But statistical patterns across many words can reveal whether the language has complex onsets or codas.

**B3: Morphological pattern matching**

The agglutinative pattern with significant prefixing rules out:
- Proto-Indo-European (primarily suffixing, with ablaut)
- Semitic (root-and-pattern morphology)

It is consistent with:
- Hurrian-Urartian (agglutinative, ergative, some prefixing)
- Hattic (prefixing and suffixing)
- Some Caucasian languages (Georgian is agglutinative with prefixing)
- Sumerian (agglutinative, but too far geographically)

**B4: Word-length distribution**

Different language types produce different word-length distributions:
- Analytic languages → shorter words
- Agglutinative languages → longer words with predictable structure
- Polysynthetic languages → very long words

Compute the distribution of syllable counts per word in the corpus and compare against known language types.

### Expected yield

A short-list of 2–3 candidate language families (or confirmation of isolate status). Even ruling out families is enormously valuable — it tells computational methods which direction NOT to look.

### Feasibility: **High**. The phonological data is extractable from the corpus. Comparison data for ancient languages is available in typological databases (WALS, Glottolog).

---

## 4. Approach C: The Libation Formula as a Mini-Rosetta Stone

### Principle

The libation formula appears on 41+ stone vessels from 27 sites. Its variants are **not random copies** but show systematic grammatical alternations. These alternations are our best window into Minoan morphology.

### The Full Variant Matrix

From the corpus, the libation formula attestations include:

| Position α (Opening) | Attestations |
|----------------------|-------------|
| A-TA-I-*301-WA-**JA** | IOZa2, IOZa3, IOZa7, SYZa1, SYZa2, SYZa3, SYZa4, SYZa8, TLZa1, PKZa12 |
| A-TA-I-*301-WA-**E** | PKZa11 |
| A-**NA**-TI-*301-WA-JA | IOZa8 |
| TA-NA-I-*301-**U-TI-NU** | IOZa6 |
| TA-NA-RA-TE-**U-TI-NU** | IOZa2 (line 2) |
| JA-TA-I-*301-**U-JA** | APZa1 |
| TA-NA-SU-TE-KE | PRZa1 |

| Position γ (Divine name) | Attestations |
|-------------------------|-------------|
| JA-SA-SA-RA-**ME** | IOZa2, IOZa6, IOZa9, IOZa12, IOZa16, TLZa1, PKZa8, PKZa14(?), PKZa27, PSZa2, PLZf1 |
| A-SA-SA-RA-**ME** | PRZa1 (variant *802), KHZc106, POZc1 (with *325) |
| JA-SA-SA-RA-**MA** | KNZa10 |
| A-SA-SA-**RA** | PKZa4 |

| Position δ (Predicate?) | Attestations |
|------------------------|-------------|
| U-NA-**KA-NA-SI** | IOZa2, PKZa27, KOZa1 |
| U-NA-**RU-KA-NA-SI** | IOZa16, TLZa1 |
| U-NA-**RU-KA-NA-TI** | PKZa11 |
| U-NA-**RU-KA-JA-SI** | PKZa12 |
| SE-**KA-NA-SI** | SYZa3 |

### What the Variants Reveal

**The α-position shows compositional structure:**
- The core is **\*301-WA** (or **\*301-U**)
- Preceded by **A-TA-I** or **TA-NA-I** or **TA-NA-RA-TE** — these look like variable prefixes
- Followed by **-JA** or **-E** or **-U-TI-NU** — these look like case endings or suffixes

This is extremely important: the alternation -JA / -E / -U-TI-NU in the same grammatical position suggests **case inflection**. If this is a dedicatory formula ("to X", "for X", "from X"), we may be seeing different grammatical cases.

**The γ-position shows a stem with variable ending:**
- Stem: **(J)A-SA-SA-RA**
- Endings: **-ME**, **-MA**, or truncated to just **-RA**
- The JA-/A- alternation is likely a prefix (article? demonstrative?)

**The δ-position shows a verb or predicate with complex morphology:**
- Core: **-KA-NA-SI** / **-KA-NA-TI**
- The -SI/-TI alternation could be verb conjugation (person marking?)
- Prefixed by U-NA- or SE-, with optional -RU- infix

### Method

**C1: Morphological paradigm extraction**

Align all variants in a matrix. Identify:
- Fixed stems (the invariant parts)
- Variable affixes (prefixes, suffixes, infixes)
- Which positions alternate freely and which are conditioned by each other

This produces a **partial morphological paradigm** — even without knowing what the forms mean, we know their structure.

**C2: Comparative paradigm matching**

Take the extracted paradigm and compare it against the morphological systems of candidate languages:
- Hurrian has ergative -š/-ž, absolutive -Ø, genitive -ve, dative -va, etc.
- Does the -JA/-E/-U-TI-NU alternation match any known case system?
- Does the -SI/-TI alternation match any known verbal inflection pattern?

**C3: Syntactic role assignment**

Using Davis's VSO word order determination:
- Position α = Subject (the deity being addressed?)
- Position γ = Object or vocative (the deity name JA-SA-SA-RA-ME)
- Position δ = Verb (U-NA-KA-NA-SI)

But wait — if this is a dedicatory formula, it might be more like: "To [deity], [dedicant] [verb] [this offering]." The subject might be implicit (the dedicant), and α might be a dative/directional phrase.

### Expected yield

A partial grammar of Minoan: case system, possibly verb conjugation, definiteness marking. This alone could be enough to identify the language family.

### Feasibility: **High**. The data is in the corpus. The method is classical comparative linguistics applied systematically.

---

## 5. Approach D: The Pre-Greek Substrate — A Partial Vocabulary Hiding in Plain Sight

### Principle

Later Greek contains hundreds of words that cannot be derived from Proto-Indo-European. These "Pre-Greek" words are widely believed to come from the language of the pre-Greek inhabitants of the Aegean — i.e., **the Minoan language** (or a close relative).

If this is correct, we already have a substantial vocabulary of Minoan-derived words — just written in Greek script.

### The Pre-Greek Corpus

Robert Beekes (2014) compiled approximately **1,000 Pre-Greek etyma** in his appendix to the *Etymological Dictionary of Greek*. Key characteristics:

**Phonological patterns:**
- Prenasalised stops: -nth-, -nd-, -mb-, -ng-
- Geminate consonants: -ss-, -tt-, -ll-
- Initial clusters unusual for Greek: gn-, kn-, bd-, pt-
- Suffixes: -nthos, -ssos, -ene, -ne, -nda, -mnos, -inth-

**Semantic fields:**
- Plants: ἐλαία (olive), κυπάρισσος (cypress), σέλινον (celery), ὑάκινθος (hyacinth), νάρκισσος (narcissus), μίνθη (mint)
- Animals: Not many, but κελέβη (beehive) may be relevant
- Geography: θάλασσα (sea), all place names in -ssos/-nthos
- Architecture/materials: πλίνθος (brick), λαβύρινθος (labyrinth), ἄσαμινθος (bathtub)
- Vessels/objects: κύμβαλον, λέβης (cauldron)
- Social terms: τύραννος (tyrant), βασιλεύς (king)

### Method

**D1: Extract phonological profile of Pre-Greek words**

Compile the consonant inventories, cluster patterns, vowel patterns, and morphological structures of all ~1,000 Pre-Greek words.

**D2: Extract phonological profile of Linear A words**

Using the Linear B sound values, transliterate all Linear A words and extract the same features.

**D3: Statistical comparison**

Do the two profiles match? Specifically:
- Do Pre-Greek consonant clusters correspond to what we'd expect from a language written in a CV syllabary?
- Do Pre-Greek suffixes (-nthos, -ssos) appear as recognisable patterns in Linear A?
- Do word-length distributions match?

**D4: Direct lexical matching**

Attempt to find Pre-Greek words in the Linear A corpus:
- θάλασσα "sea" → ta-ra-sa or da-ra-sa?
- λαβύρινθος "labyrinth" → ra-bu-ri-to?
- ἐλαία "olive" → e-ra-ja? (appears on olive-oil tablets?)
- τύραννος "ruler" → tu-ra-no?
- βασιλεύς "king" → pa-si-re-u? (matches Linear B qa-si-re-u but that's Greek)

This must be done carefully to avoid Gordon-style cherry-picking. The test is whether matches are **statistically significant** given the corpus size and the number of possible comparisons.

**D5: The crucial test — semantic context**

Any proposed match must make contextual sense. If we find *e-ra-ja* on a tablet listing OLE (olive oil), that strengthens the match. If it appears in a personnel list with no agricultural context, the match is likely coincidental.

### Expected yield

If the Pre-Greek substrate really is Minoan, this approach could yield dozens of confirmed vocabulary items — enough to begin understanding syntax. Even negative results (no matches found) would be informative: it would suggest the substrate language is NOT the same as the one behind Linear A.

### Feasibility: **Medium-High**. Beekes's data is published. The main risk is false positives from coincidental matches.

---

## 6. Approach E: The Keftiu Texts — Minoan Words in Egyptian Script

### Principle

Four Egyptian documents contain words identified as Keftiu (Minoan) language material written in Egyptian hieroglyphs. Since Egyptian hieroglyphs are well understood, these give us **Minoan words with known pronunciation** — independently of Linear A.

### The Sources

1. **Magic Papyrus Harris** (early 18th Dynasty, c. 1550–1500 BCE): Contains Keftiu incantations written in Egyptian script
2. **Writing board B.M. 5647** (early 18th Dynasty): Additional Keftiu material
3. **London Medical Papyrus** (late 18th Dynasty, c. 1350 BCE): Medical prescriptions including Keftiu terminology
4. **Aegean placard list**: Geographic/ethnic terms

### Method

**E1: Extract all Keftiu words from the Egyptian sources**

These have been published by various scholars (Helck, Strange, Davis). Compile a complete list with their Egyptian-script spellings and reconstructed pronunciations.

**E2: Convert to expected Linear A spellings**

Given the reconstructed pronunciation of each Keftiu word, predict what it would look like if written in Linear A (using the CV syllabary structure).

**E3: Search the Linear A corpus for matches**

Look for the predicted Linear A spellings in the corpus. Contextual plausibility is essential: a medical term should appear in a plausible context, a religious term should appear on ritual objects.

**E4: Consonant system comparison**

Even without individual word matches, compare the **overall consonant inventory** reconstructed from the Egyptian sources (nasals, stops, fricatives, approximants) against the consonant inventory implied by Linear A's syllabary. Do they match?

### Expected yield

Even 5–10 confirmed cross-identifications would be transformative. The Keftiu texts are the closest thing to a bilingual that exists.

### Feasibility: **Medium**. The Egyptian sources are real but short and debated. The reconstruction of Keftiu pronunciations from Egyptian hieroglyphs introduces uncertainty.

---

## 7. Approach F: Network Analysis of the Administrative Corpus

### Principle

The administrative tablets form an interconnected system. Names that appear on multiple tablets create a **network** whose structure encodes real-world relationships (economic, geographic, administrative).

### Method

**F1: Build the co-occurrence graph**

- Nodes = unique syllabographic words (excluding logograms and numbers)
- Edges = co-occurrence on the same tablet
- Edge weight = number of tablets on which two words co-occur

**F2: Community detection**

Apply community detection algorithms (Louvain, Leiden) to find clusters. Expected clusters:
- **Geographic communities**: Place names that belong to the same administrative district
- **Personnel communities**: People who appear in the same accounting contexts
- **Temporal communities**: Names that appear only in certain scribal hands (→ same time period)

**F3: Hub-and-spoke identification**

Words that connect many communities are likely:
- Major place names (administrative centres)
- High-ranking officials
- Common commodities or transaction types

Words that appear in only one community are likely:
- Minor place names
- Individual personal names
- Specialised terminology

**F4: Cross-site validation**

Words that appear at multiple sites (e.g., Hagia Triada AND Khania) are more likely to be place names or widespread administrative terms than personal names (who would be local).

From the corpus, we can check: does KU-NI-SU (tentatively = Knossos) appear at multiple sites? Do names from HT tablets also appear at KH?

### Expected yield

A functional classification of every word in the administrative corpus by role (name, place, term), even without knowing meanings. Combined with Approach A, this would produce a near-complete structural understanding.

### Feasibility: **High**. Standard network analysis tools (networkx, Gephi). The corpus is already in machine-readable form.

---

## 8. Approach G: Information-Theoretic and Statistical Profiling

### Principle

Every writing system encoding a real language has measurable statistical properties that constrain which language family it belongs to.

### Method

**G1: Entropy calculation**

Compute the Shannon entropy of Linear A at the sign level, bigram level, and trigram level. Compare against:
- Linear B (known: Mycenaean Greek)
- Cypro-Minoan (related script, unknown language)
- Cuneiform (Sumerian, Akkadian, Hittite)
- Egyptian hieratic

Languages of the same type (agglutinative, analytic, etc.) tend to have similar entropy profiles.

**G2: Zipf's law analysis**

Verify that Linear A word frequencies follow Zipf's law (they should, if it's a natural language). The **slope** of the Zipf distribution and the **vocabulary richness** (type-token ratio) can distinguish language types.

**G3: Hapax legomenon ratio**

What fraction of words appear only once? This ratio correlates with morphological complexity:
- Highly inflected languages → more hapax legomena (each word form appears less often)
- Analytic languages → fewer hapax legomena (word forms are reused)

**G4: Bigram transition probabilities**

Which signs tend to follow which other signs? These transition probabilities reveal:
- Phonotactic constraints (which sounds can be adjacent)
- Morphological boundaries (where affixes attach to stems)
- Sign-usage patterns that differ from known languages

**G5: Comparison with Cretan Hieroglyphic and Cypro-Minoan**

If all three undeciphered scripts encode the same or related languages, their statistical profiles should be more similar to each other than to scripts encoding known languages.

### Expected yield

A "statistical fingerprint" of the Minoan language that can be matched against known language families. This approach has been used successfully in authorship attribution and language identification for modern languages; applying it to ancient scripts is novel but promising.

### Feasibility: **High**. Entirely computational, requires only the corpus.

---

## 9. Approach H: Computational Cognate Detection at Scale

### Principle

The MIT team (Luo, Cao, Barzilay 2019) showed that neural methods can detect cognates between related scripts with 67% accuracy. Their method requires a known related language. Rather than giving up, we can **brute-force** the comparison against every ancient language.

### Method

**H1: Assemble comparison corpora**

Gather phonologically transcribed word lists from every plausible ancient language:
- Hurrian (Mittani letter, Tušratta letter, extensive lexicon)
- Hattic (ritual texts from Hattusa)
- Sumerian (enormous corpus)
- Elamite (Achaemenid inscriptions)
- Etruscan (Pyrgi tablets, Liber Linteus)
- Lemnian (Kaminia stele)
- Eteocretan (Praisos/Dreros inscriptions)
- Eteocypriot (Amathus bilingual)
- Pre-Greek substrate words (Beekes 2014)
- Kassite (horse-training terms, personal names)
- Every attested ancient Anatolian language (Hittite, Luwian, Palaic, Lycian, Lydian, Carian)

**H2: Apply minimum-cost flow cognate detection**

For each candidate language, run the Luo-Cao-Barzilay algorithm. The algorithm learns a mapping between sound systems that minimises the total "cost" of transformations needed to turn Linear A words into the candidate language's words.

**H3: Score and rank**

The candidate language with the lowest transformation cost is the best match. Even if no language scores well enough for "decipherment", the **ranking** tells us which language family Linear A is closest to.

**H4: Cascaded testing**

If a language family scores well, test all members of that family. For example, if Hurrian scores highest, also test Urartian and see if the score improves.

### Expected yield

Either identification of the language family (if any match is strong) or definitive confirmation of language-isolate status (if all matches are weak).

### Feasibility: **Medium**. The algorithm exists. The hard part is assembling comparable corpora for poorly-attested ancient languages. But this is a one-time cost.

---

## 10. Approach I: Systematic Sound-Shift Analysis (Linear A vs. Linear B)

### Principle

The 9–13% divergence between Linear A and Linear B phonetic values is assumed to be random. But what if it's **systematic**? Sound changes between related writing systems follow regular patterns. If Minoan had sounds that Greek lacked, the scribes who adapted Linear A into Linear B would have made consistent substitutions.

### Method

**I1: Identify all signs shared between Linear A and B**

Approximately 70% of signs are shared. For each shared sign, the Linear B phonetic value is known.

**I2: Look for systematic divergences**

Are there cases where a Linear A word's reading makes better sense with a slightly different phonetic value? For example:
- If Linear B "ro₂" corresponds to Linear A *ryo* or *lo*, this might explain why some readings don't match expected patterns
- If Linear B conflates two distinct Minoan sounds into one sign, the statistical distribution of that sign in Linear A would differ from its distribution in Linear B

**I3: The voicing question**

Linear B does not distinguish voiced from voiceless stops (pa = pa or ba; ta = ta or da; ka = ka or ga). Minoan almost certainly made these distinctions. Can we detect them from:
- Sign variants that might represent voiced vs. voiceless forms?
- The A-only signs (A 301–A 371) that might encode sounds Greek lacked?

**I4: Reconstruct the Minoan phoneme inventory**

Combining vowel frequencies, consonant patterns, the Egyptian Keftiu evidence, and the sound-shift analysis, attempt to reconstruct the full phoneme inventory of Minoan. This is independently valuable: a phoneme inventory constrains language family identification.

### Expected yield

Refined phonetic readings for Linear A signs, and a reconstructed phoneme inventory. This directly improves the quality of all other approaches.

### Feasibility: **Medium**. Requires careful statistical analysis and deep familiarity with comparative phonology.

---

## 11. Approach J: LLMs Trained on Parallel Administrative Corpora

### Principle

Linear A administrative texts record the same kinds of transactions as administrative texts from contemporary civilisations: inventories, disbursements, personnel records, offerings. An LLM trained on administrative texts from **known** languages could learn the **structural patterns** of ancient bookkeeping and apply them to Linear A.

### Method

**J1: Assemble parallel corpora**

Collect administrative texts with translations from:
- Linear B (Mycenaean Greek — the closest parallel, same script family, same economic context)
- Ugaritic (contemporary, similar economic structure, Semitic)
- Old Babylonian (well-attested, similar administrative system)
- Egyptian hieratic accounts (contemporary)
- Hittite administrative texts

**J2: Train a structural alignment model**

Train a model that learns:
- The abstract structure of administrative transactions
- How commodities, quantities, names, and transaction types relate
- Which positional patterns are universal vs. language-specific

**J3: Apply to Linear A**

Use the trained model to predict:
- Which Linear A words are most likely transaction types (should pattern like "received", "distributed", "owed")
- Which words are most likely place names (should pattern like administrative district references)
- What the header terms mean functionally

**J4: Cross-validate with known facts**

Check whether the model's predictions align with what we already know:
- Does it predict KU-RO is a totalling term? (It should.)
- Does it predict PA-I-TO is a place name? (It should.)
- If it correctly predicts the known facts, its predictions for unknown elements gain credibility.

### Expected yield

Functional understanding of the administrative vocabulary — not word-for-word translations, but knowledge of which words mean "paid", "owed", "from", "to", "on behalf of", etc.

### Feasibility: **Medium**. Requires curating parallel corpora and training specialised models. Brent Davis's Melbourne team is already working on related DNN approaches.

---

## 12. Synthesis: A Combined Research Program

### Phase 1: Foundation (3–6 months, mostly automated)

| Task | Approach | Deliverable |
|------|----------|-------------|
| Parse all tablets into formal structure | A | Structural database of all 1,721 inscriptions |
| Verify arithmetic on all KU-RO tablets | A | List of verified vs. discrepant sums |
| Build co-occurrence network | F | Graph of word relationships |
| Compute statistical profiles | G | Entropy, Zipf, hapax, bigram matrices |
| Extract all libation formula variants | C | Complete morphological variant matrix |
| Compile Pre-Greek word list | D | Phonologically transcribed Pre-Greek corpus |

### Phase 2: Analysis (6–12 months, requires expertise)

| Task | Approach | Deliverable |
|------|----------|-------------|
| Constraint-based elimination | B | Short-list of candidate language families |
| Morphological paradigm extraction from formula | C | Partial grammar of Minoan inflection |
| Pre-Greek substrate comparison | D | Statistical assessment of substrate match |
| Keftiu text cross-identification | E | Any confirmed cross-matches |
| Sound-shift analysis | I | Refined phonetic readings |

### Phase 3: Computational (12–24 months, requires ML infrastructure)

| Task | Approach | Deliverable |
|------|----------|-------------|
| Brute-force cognate detection | H | Language family ranking |
| LLM administrative corpus training | J | Functional vocabulary predictions |
| Integration of all results | All | Coherent proposal for language identification or definitive isolate confirmation |

### What Success Looks Like

**Full decipherment** is unlikely without a bilingual text or dramatic corpus expansion. But a realistic and ambitious target is:

1. **Functional understanding** of every word's role in the administrative system (name, place, term, commodity)
2. **Partial grammar**: case system, verb morphology, word order — from the libation formula variants
3. **Language family identification** or definitive isolate confirmation — from combined phonological, morphological, and computational evidence
4. **Tentative vocabulary** of 50–100 words with proposed meanings — from substrate comparison, Keftiu cross-matching, and administrative context

This would represent the most significant advance in Linear A studies since Ventris deciphered Linear B in 1952.

---

## Postscript: Why This Hasn't Been Done

The ideas above are not individually new. Versions of most have been proposed by various scholars. What's new is:

1. **The digital corpus now exists** (SigLA, lineara.xyz) — no previous generation had machine-readable data for computational analysis
2. **Modern NLP/ML tools** didn't exist when most Linear A scholarship was done
3. **The field is tiny** — perhaps a dozen active specialists worldwide. Most are classicists or archaeologists, not computational linguists
4. **No funding incentive** — Linear A is a niche problem with no commercial application

A systematic, computationally-assisted research program, built on the existing scholarship but leveraging modern tools, could achieve in years what has eluded decades of piecemeal effort.
