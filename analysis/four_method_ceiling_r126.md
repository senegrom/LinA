# The Information-Theoretic Ceiling on Linear A's A-only Signs: A 4-Method Triangulation

*Round 126 synthesis. Inputs: R79 / R99 / R101 / R122 / R123 / R124 / R125.
Author: project pipeline. Scope: A-only signs only; AB-class anchored
signs are unaffected.*

---

## 1. Background: what are "A-only" signs, and why do they matter?

The R52 stratification of the Linear A syllabary partitions the ~98
attested signs into two classes by **external transfer evidence**.

- **AB-class signs** are those for which a Linear B (LB) cognate of
  identifiable Mycenaean phonetic value can be paired by either visual
  identity (Younger 2024, Salgarella 2020) or systematic
  transcription-table continuity (the canonical "AB" pairings).
  These signs inherit their Mycenaean LB phonetic readings as the
  working hypothesis. They cover ~73 of the ~98 signs and ~85% of
  corpus tokens.
- **A-only signs** are the ~25-sign residue with no visual / structural
  LB cognate, and no Cretan Hieroglyphic (CH) or Cypro-Minoan (CM)
  cognate of agreed phonetic value either. They are the leftover after
  cross-script triangulation — `*301`, `*304`, `*305`, `*306`, `*307`,
  `*308`, `*309`, `*310`, `*311`, `*312`, `*313`, `*314`, `*315`,
  `*316`, `*317`, `*318`, `*319`, `*320`, `*321`, `*322`, `*323`,
  `*325`, `*326`, `*328`, `*329`.

Their importance is asymmetric. Two of the A-only signs (`*301`,
`*304`) together account for ~6% of all corpus tokens; the other
~23 signs each contribute fewer than 25 tokens (often < 10) but are
disproportionately concentrated in specific Haghia Triada and
Khania tablet groups where they appear standalone, as if they
function as commodity-class logograms or unique transactional
markers (`*301+*311` on roundels; `*301+VINUM`; `*306-TU`).

Decipherment of these signs would be the single highest-leverage
move available to the project: it would move ~99 token occurrences
from LOW to MODERATE on the R76 confidence ladder (R79 aggregate
estimate), and it would close out the syllabic CV-grid, possibly
recovering Minoan-specific values (J-series, Q-series, an
H-series consonant) that LB never inherited because Mycenaean had
no such phonemes (R67).

Rounds 79 through 125 deployed six methodological families against
this residue. **All six hit the same ceiling.** The convergence is
itself the finding. This document is a synthesis of why.

## 2. The six method families tested

### 2.1 Distributional bigram cosine (R79, R99)

`a_only_signs_audit.py` (R79) and `a_only_signs_stage_b.py` (R99)
build a CV-CV bigram table over the LA corpus (1,156 / 1,130
distinct CV-CV bigrams after excluding targets), then compute
cosine similarity between each A-only sign's
(left-neighbour-distribution, right-neighbour-distribution) and
each LB syllabogram's distribution. The hypothesis is that signs
sharing phonetic value cluster together by left and right
co-occurrence pattern. The pipeline also scores candidate values
phonotactically against R67 vowel-frequency profile and tests CV-grid
gap-fit (e.g. is there an empty J-series slot the value could fill).

### 2.2 Text-only palaeographic Jaccard (R101)

`paleo_variant_detection.py` (R100/R101) attempts to test whether
any A-only signs are **palaeographic variants** of already-deciphered
AB signs that the Younger / Salgarella inventory misclassified. The
critical limitation is documented explicitly in the script: SigLA's
database is binary-encoded with no machine-readable sign images.
Shape descriptors are therefore curated from text labels
(`'logogram'`, `'stroke'`, `'vertical'`, `'palatalised'`,
`'compound'`) drawn from the AB transcription table notes,
script-form-comparison notes, and the CH / CM transfer registers.
The test is a Jaccard overlap on those descriptor token sets.

### 2.3 Genetic algorithm v1 (R122)

`genetic_algorithm_decipherment.py` (R121) treats the A-only readings
as a 19-element genome (signs with ≥3 attestations) ranging over
~75 syllabic / logogram / classifier values. Fitness is a
weighted multi-objective over (F1) phonotactic plausibility of
rendered words, (F2) STRICT-cognate density against the R109 pool,
(F3) consistency of paradigm-pair renderings, (F4) toponym
preservation, (F5) substratum-loss penalty against the contact
layer. Six seeds, populations of 60, 100 generations, elitism = 5.

### 2.4 Genetic algorithm v2 (R125)

`genetic_algorithm_v2.py` (R122 refinement) addresses four
diagnosed weaknesses of v1: (FIX 1) F4 expanded from 7 sparse
toponym hits to 30 toponym-anchor tokens; (FIX 2) F2 hardened
from a gameable LCS metric to a STRICT R109/R103 cognate filter
(33 pairs / 26 unique); (FIX 3) added F6 palaeo-collision
penalty; (FIX 4) added F7 stroke-count penalty. Eight seeds,
populations of 80, 150 generations.

### 2.5 Reverse search (R123)

`reverse_search.py` (R123) inverts the inference direction. Take
the union of R109 + R103 STRICT cognates (33 LA-Greek pairs, 26
unique), then for each LA word, **check whether it contains an
A-only sign**. If yes, the implied phonetic value of that sign is
constrained by the Greek cognate. This is "backward" inference
from the strongest cognate evidence the project possesses.

### 2.6 Constraint propagation (R124)

`constraint_propagation.py` (R124) bypasses whole-genome search
and works at the local-context level. For each LA word
containing an A-only sign, enumerate which phonetic values
render the word plausibly given its anchored AB-class
neighbours. Build a graph with nodes `(sign, value)` and edges
between jointly-consistent assignments; greedy max-clique
search finds the largest mutually-consistent reading set.

## 3. The structural finding: same wall, six exposures

Each method exposes a different facet of why anchoring fails.

### 3.1 Distributional (R79 / R99): signal too weak per-sign

For low-attestation signs (`n` < 10 in-word bigram observations)
the cosine profile is dominated by sampling noise. For higher-
attestation signs (e.g. `*301`, `*304`) the top-cosine LB sign
is itself a frequency-weighted artefact: the LA bigram is so
sparse that the highest-cosine LB sign is whichever happens to
have the broadest left/right context (KO, NA, A, DE — all
high-token LB signs). The cosine *can* discriminate, but only
when the A-only sign has tens of in-word observations across
diverse contexts; only 6 of the 25 signs meet that threshold.

R79's top-1 candidate scoring produces a striking artefact: of
the four R79 signs scored with composite tables, three of four
(`*305`, `*306`, `*308`) get the same top-1 candidate (**JO**),
because all three resemble the small set of CV-grid gap fillers
(J / Q / H / Y series) that LB never fills. R79 itself flags
this as "internal inconsistency".

### 3.2 Palaeographic (R101): shape descriptors too coarse

Of 22 signs tested, R101 finds:
- 0 HIGH-confidence palaeo-variant identifications,
- 2 MODERATE (`*318` → PO, `*322` → ZU),
- 4 LOW (`*307` → ZU, `*312` → A, `*321` → ZU, `*329` → ZU),
- 13 VERY-LOW,
- 3 NONE.

The MODERATE results are the highest the method can produce: the
descriptor vocabulary (`stroke`, `compound`, `vertical`,
`palatalised`) is too coarse to discriminate between e.g.
`*318` and PO without actual sign-image comparison. The
method explicitly recommends re-running with image data (GORILA
plates, SigLA SVG export) but cannot do so without them.

### 3.3 Genetic algorithm v1 (R122): 90% of corpus is invariant

The GA v1 diagnostic is the most informative single finding of
the whole sequence. Of 4,814 distinct corpus tokens, **4,350 (90.4%)
are constant-render** under any A-only assignment — they contain
no A-only signs and so are evaluated identically by every genome.
The GA's fitness landscape is therefore almost entirely flat over
9.6% of the corpus (464 dynamic tokens). The 0.0863 fitness lift
over the all-LOGO baseline is real but small (0.6911 → 0.7774),
and cross-seed agreement is only ≥ 60% on 10 of 19 signs. Most
revealingly, the GA top-1 readings **disagree with R79's top-1
readings on 14 of 19 signs**, and the only sign with cross-seed
agreement at 100% (`*328` → LOGO) was also the R79 prediction.
The GA confirms the R79 distributional structure where R79 had
confidence, and otherwise generates locally-optimal but
unreproducible reassignments.

### 3.4 Genetic algorithm v2 (R125): convergence improves, but disagrees with everyone

The four fixes worked exactly as intended on internal metrics. GA
v2 achieves 11 of 19 signs at ≥ 75% cross-seed agreement (vs ~5
of 19 in v1) and 6 of 19 at 100%. The toponym-anchor objective F4
lifts from 0.5714 (v1) to 0.6560 (v2), and the F4 score becomes
**invariant across seeds**, indicating real convergence to a
fitness basin. But the fitness basin GA v2 converges to is **not
the basin R124 propagation finds, nor the basin R79 distribution
finds**.

GA v2's 100%-agreement readings are: `*301` → SO, `*304` → DA,
`*306` → KA, `*312` → SO, `*314` → KA, `*323` → [LOGO]. R124's
top-1 readings for the same signs are: `*301` → RA, `*304` → RA,
`*306` → RA, `*312` → RA, `*314` → TA, `*323` → RA. R79/R99's
top-1 readings are: `*301` → JO, `*304` → [LOGO], `*306` → JO,
`*312` → [LOGO], `*314` → [LOGO], `*323` → [LOGO]. Every pair
disagrees on at least 4 of 6. **The convergence within method
is high; the convergence between methods is zero.**

This is the diagnostic that no single one of these is anchored.
A correct decipherment would force inter-method convergence; the
absence of inter-method convergence is the strongest evidence
that the per-method convergence is to a local optimum specific
to each method's loss surface.

### 3.5 Reverse search (R123): zero strict cognates contain A-only signs

The R123 result is the cleanest of all and the most diagnostic.
Of the 26 unique STRICT cognate pairs (R103 + R109), **zero
contain any A-only sign**. The full pair list reads:
DA-RE, KA-RU, KU-NI-SU, KU-PA, KU-PA-RI, KU-PA3-RI-JA, PA-I-TO,
PA-TA, SA-RA, SA-RA2, SA-SA-ME, SI-KI-RA, SU-KI-RI-TA, TE-RI.
Every one of these is built **exclusively from AB-class signs**.
The fallback search over R109 MODERATE rows (40 pairs) returns
the same result: zero A-only atoms.

This is **structural absence**, not a search-bound failure. The
A-only set is, by R52's definition, what's left over **after**
the cross-script-transfer signs have been resolved. The strongest
cognate evidence the project possesses is precisely the evidence
that, by construction, cannot anchor the residue.

### 3.6 Constraint propagation (R124): only 20 multi-A-only words; max clique = 2

R124 confirms the structural cause numerically. In the entire
1,721-inscription corpus, exactly **20 words contain ≥ 2 A-only
signs**, and exactly **2 distinct sign-pair co-occurrences exist**
(`*306+*318` and `*317+*323`, each in exactly one word).
The greedy max-clique is therefore capped at size 2 — not
because the algorithm is approximate, but because the corpus
contains only 2 candidate edges. Per-sign top-1/top-2 score
margins are degenerate: median margin 1.011, maximum 1.042
across the 22 signs. R124 cannot **discriminate** between
candidate values because the local context is empty: most
A-only signs appear standalone, and their few non-standalone
attestations are either with other A-only signs (no anchor) or
in short tokens whose AB-class neighbours admit dozens of
phonotactically-plausible values.

## 4. Why all six method families converge on the same wall

A-only signs are, by R52's construction, **the residue not
covered by external attestation**. Each method requires
external evidence to anchor:

- Distribution needs **bigram diversity** — but A-only signs
  are predominantly standalone (`*301`: 282 attestations, only
  31 with anchored AB neighbours; `*308`: 14 attestations, only
  1 with an AB neighbour).
- Palaeography needs **sign images** — but the corpus
  transcription is text only.
- GA fitness needs **cognate density and toponym anchors** — but
  zero STRICT cognates contain A-only atoms (R123), and the
  toponym pool is the same 30-token window across all seeds.
- Constraint propagation needs **co-occurrence edges** — but
  only 2 distinct sign-pair co-occurrences exist in the entire
  corpus.

The constraint failure mode is the same in every case: **the
information needed to anchor is not in the corpus**. The
methods differ only in which channel they tried to extract it
from. The problem is informational, not algorithmic.

## 5. Cross-method disagreement table

The disagreement is the diagnostic. For the 19 GA-targetable
A-only signs (those with ≥ 3 attestations):

| Sign  | R79/R99  | R122 GA v1 (modal) | R125 GA v2 (modal) | R124 CP top-1 | Agreement |
|-------|----------|--------------------|--------------------|---------------|-----------|
| *301  | JO       | [LOGO]             | SO                 | RA            | none      |
| *304  | [LOGO]   | RI                 | DA                 | RA            | none      |
| *305  | [LOGO]   | SO                 | KU                 | RA            | none      |
| *306  | JO       | KA                 | KA                 | RA            | GA1=GA2   |
| *307  | JI       | [LOGO]             | [LOGO]             | A             | GA1=GA2   |
| *308  | [LOGO]   | [LOGO]             | [LOGO]             | A             | R79=GA1=GA2 |
| *309  | [LOGO]   | KA                 | YA                 | TA            | none      |
| *310  | [LOGO]   | KA                 | [LOGO]             | TA            | R79=GA2   |
| *312  | [LOGO]   | KA                 | SO                 | RA            | none      |
| *314  | [LOGO]   | KU                 | KA                 | TA            | none      |
| *316  | [LOGO]   | [LOGO]             | [LOGO]             | A             | R79=GA1=GA2 |
| *317  | [LOGO]   | [LOGO]             | ZU                 | RA            | R79=GA1   |
| *318  | [LOGO]   | DO                 | [LOGO]             | RA            | R79=GA2   |
| *321  | [LOGO]   | SO                 | JU                 | RI            | none      |
| *322  | [LOGO]   | KI                 | PU                 | TA            | none      |
| *323  | [LOGO]   | NU                 | [LOGO]             | RA            | R79=GA2   |
| *325  | [LOGO]   | DI                 | WA                 | I             | none      |
| *326  | [LOGO]   | [LOGO]             | [CLASSIFIER]       | A             | R79=GA1   |
| *328  | [LOGO]   | [LOGO]             | [LOGO]             | A             | R79=GA1=GA2 |

The only four signs on which any three of the four methods
agree are precisely the signs where the agreement value is
`[LOGO]` — i.e. **the agreement is the absence of a
syllabographic reading**, not the presence of one. Of 19 signs,
**not a single one** has four-method agreement on a phonetic
value. **Zero of 19** is the four-method anchoring rate.

Reverse search (R123) does not appear in the table because it
returns no readings at all — the constraint set is empty.

R101 palaeographic mappings (where MODERATE / LOW)
substantially disagree with all four columns: `*318` → PO (R101,
MODERATE) vs. RA (R124) vs. [LOGO] (R125); `*322` → ZU (R101,
MODERATE) vs. TA (R124) vs. PU (R125); `*307` → ZU (R101, LOW)
vs. A (R124) vs. [LOGO] (R125, R79 JI). The palaeographic
channel adds a sixth disagreement axis but no convergence.

## 6. What would break the ceiling

The R97 Kober-Ventris roadmap identifies three escape routes,
in descending order of probability:

1. **A new bilingual** (Stage D, R97 estimate ~40% probability
   within 3 years given the steady trickle of Aegean
   archaeological publications). A bilingual containing A-only
   sign tokens would crack them by the Champollion mechanism
   — phonetic value attaches to the Greek (or Egyptian, or
   Akkadian) gloss directly. This is the only mechanism with
   theoretical guarantee of HIGH-confidence readings.
2. **Sign-image data at image level** (not the curated text
   descriptors R101 was forced to use). High-resolution
   GORILA scans, SigLA SVG export, or a CV pipeline over
   tablet photographs would let palaeographic similarity be
   measured at glyph-stroke topology, not at text-label
   Jaccard. R101 explicitly recommends this. Probability:
   modest (data is institutionally fragmented).
3. **Acceptance of LOOSE-confidence readings only** — i.e.
   downgrading the threshold for what counts as "anchored".
   This is the cheap option, but it transfers the
   epistemic risk to the reader: a 0.5 phonotactic
   plausibility "match" is not a Champollion-grade reading
   even if it improves the GA fitness. The project's
   stratified confidence ladder (R76) is the current
   bulwark against this.

There is no purely-algorithmic fourth option. Once R79, R101,
R122, R123, R124, and R125 have all reached the same wall, the
correct epistemological move is to stop running new variants
and to wait for new evidence.

## 7. Implications for decipherment

A-only signs are the **irreducible residue** of the Linear A
corpus under current evidence. The project's stratified
model and overall 12% HIGH-translation rate **works without
anchoring them**: the residue lives in identifiable contexts
(e.g. `*301-WA` sequences) where the surrounding AB-class
signs and the slot's distributional profile suffice to read
the token as "(deity-stem)-WA" or "(toponym-stem)-NA"
semantically without **phonetically** resolving the
A-only sign itself. This is exactly the situation the R55
LA-CORE Pre-Greek substrate finding predicts: the
non-resolvable signs are concentrated in onomastic and
ritual material whose phonetic depth is intrinsically
opaque to bigram or cognate inference.

This means three things for users of the project output:

1. **Translations that depend on A-only signs should carry
   LOW confidence.** They are not gradeable to MODERATE under
   the current evidence base.
2. **A-only signs in HIGH translations are tagged as such.**
   The R76 ladder explicitly treats a HIGH-confidence
   reading containing an unresolved A-only sign as a HIGH
   sentential reading with a LOW lexical residue — and the
   downstream document should reflect both.
3. **Improvement of the AB-class anchored readings does not
   require resolving the A-only residue.** The two
   sub-problems are informationally independent.

## 8. Methodological lesson for extinct-language epigraphy

When six independent methodological families — distributional
profiling, palaeographic shape matching, multi-objective
evolutionary search (two variants), backward cognate
inference, and constraint propagation — converge on the same
ceiling, the constraint is in the data, not the methods.

The pattern is general. Any extinct-language script with
- < 2,000 inscriptions total,
- < 5,000 anchored cognate pairs,
- no machine-readable sign images, and
- a residual sign class **defined by cross-script absence**
will face this ceiling on its A-only-equivalent residue.

The pre-Hellenistic Iberian script, Sidetic, Carian's
unattested logograms, Olmec's poorly-anchored signs, and
Indus residue signs are all candidates for the same
diagnostic. The Linear A case provides a now-explicit
template: deploy distributional, palaeographic,
evolutionary, reverse-inference, and propagation methods
in parallel; if all converge on the same ceiling, the
ceiling is the data, not the analysis. Resource that
should go to "yet another algorithm" is better spent on
new bilingual searches, on sign-image digitisation, or on
auxiliary archaeological work (provenience, dating,
stratigraphic re-association of fragmentary tablets).

The honesty corollary: in a research environment where
methodological novelty is reward-aligned with publication,
this ceiling will be very easy to misreport. A method's
internal-fitness convergence is **not** evidence of
correctness. The four methods here each had high internal
convergence (R125 GA v2 fitness stdev = 0.0001 across 8
seeds; R124 propagation maximum clique well-defined) yet
**zero** four-method agreement on a phonetic value. The
diagnostic value of cross-method comparison is therefore
high, and projects studying similar residue signs should
build it in from the start.

---

*Round 126 is a synthesis only; it produces no new readings.
The 12% HIGH translation rate (R75 / R76) is unaffected.
A-only signs remain at LOW confidence on the project's
stratified ladder, awaiting Stage D evidence.*

*Inputs cited: `a_only_signs_audit_r79_results.txt`,
`a_only_signs_stage_b_r98_results.txt`,
`paleo_variant_detection_r100_results.txt`,
`genetic_algorithm_decipherment_r121_results.txt`,
`reverse_search_r123_results.txt`,
`constraint_propagation_r124_results.txt`,
`genetic_algorithm_v2_r122_results.txt`.*
