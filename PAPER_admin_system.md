# The Linear A Administrative System: A Recovered Bureaucracy on a Pronounceable but Largely Un-understood Script

*A standalone descriptive synthesis from the LinA computational-decipherment programme (github.com/senegrom/LinA), June 2026.*

*Scope.* This paper reports the **robust descriptive layer** — administrative function, structure, arithmetic, metrology, genre, and script-administrative-tradition comparisons — and is **firewalled from** the separate substrate-affiliation question (treated as a flagged ~16%-posterior hypothesis in §10, not a claim of this paper). Every quantitative statement traces to a numbered analysis round (cited inline as **RNNN**) whose script and saved output are committed in `analysis/`; the round index and data-availability statement are in §11. No figure here was re-computed or fabricated for the write-up.

---

## 1. Abstract

Linear A (LinA) is the undeciphered Bronze-Age script of Minoan Crete (c. 1800-1450 BCE), surviving in 1,721 inscriptions. This paper presents not a decipherment but a **recovered administrative system**: across a long computational programme we have reconstructed, validated, and coverage-scored the *function* of the corpus while its *language* remains mostly opaque. The picture is internally coherent and, where testable, out-of-sample predictive. LinA is a palace economy — a grain-centred redistributive apparatus with a Haghia Triada account spine — wrapped in two distinct sealing subsystems (an HT-nodule WHO system and a Khania-roundel WHAT system) and a pan-Aegean cult register. Two registers obey rigid positional slot grammars: a libation pericope (order-consistency C = 1.0) and an administrative ledger entry (`PN < CLF < COM < NUM`, C = 0.992), the latter shown to **generalise to held-out tablets at 99.3%** versus a ~46% random baseline. A small closed class of ~5 chancery operators (KU-RO "total", KI-RO "owed/deficit", PO-TO-KU-RO "grand total", SA-RA2, the ambiguous A-DU) drives the arithmetic; the integer notation is purely additive Aegean (99.6% glyph/editor match), administering O(10⁴) bulk staples and ~10³ personnel at palace scale in relative units, with only the fraction J = 1/2 arithmetically pinned. A complete commodity ladder runs grain > oil > wine ≈ figs ≈ olives > aromatics > livestock, with textile a null. Crucially, the **sign inventory is largely pronounceable** — the 59-sign syllabary fills a clean 5-vowel CV grid carrying standard sound-values — while only **~6% of word-types are securely read** and ~72% are function-assigned name/role slots. The script sits at the pivot of a transmission triangle, inheriting content from Cretan Hieroglyphic and bequeathing a tabular bureaucracy to Linear B; this is a fact about a shared *script-administrative tradition* and is firewalled from the separate, untouched question of what *language* LinA encodes. Finally, when candidate meanings are *directly proposed and falsification-tested* against within-corpus nulls, the results form a sharp dichotomy: class-level function, metrology, and sub-typing hypotheses can pass (and several do), but every specific phonetic or lexical reading of an opaque item fails — across Linear B and all three substrate-candidate comparand families (Anatolian, Semitic, Hurrian), including the two most-cited field "readings" (KU-RO as Semitic "all"; JA-SA-SA-RA-ME as the goddess Asherah), both of which fail strict correspondence at chance. The honest one-line position: **function recovered, language mostly not.**

---

## 2. Corpus and method

### 2.1 The corpus

The working corpus is the lineara.xyz edition of the GORILA record — **1,721 inscriptions**, all carrying transliterated word streams, with ~8,600 tokens across roughly 974 word-types (~1,252 distinct lexical-candidate types once numerals and structural markers are excluded). The material spans the Cretan Bronze Age (MM IIB through LM IB) and a few off-island findspots (Thera/Akrotiri, Kea, Samothrace). Every document carries a glyph stream (`words`) index-aligned with the transliteration, structure tokens (line break `\n`, word-divider U+10101, rule/paragraph break), and support and findspot metadata.

The corpus is diachronically **flat**: inventory, type/token ratio, opener/closer vocabulary, and the KU-RO totalling convention are all stable once rarefied, and the apparent commodity "drift" between early (Phaistos, Petras) and late (HT, Zakros, Khania) material resolves to *place* (site specialization, HT-vs-Khania χ² ≈ 148) rather than *time* (early-vs-late χ² ≈ 20) (R458). The only suggestive change is a ~3× rise in word-divider density, partly scribal. This temporal stability is what licenses treating the corpus as one synchronic administrative system.

### 2.2 Method

The pipeline is a **standard-library computational** apparatus — transparent rule-based classifiers, positional-order statistics with permutation nulls, cluster bootstraps/jackknives, information-theoretic measures, and arithmetic-closure checks — run over the transliterated and glyph streams. Three disciplines, adopted after an internal critical self-audit (R410-R417), govern every claim reported here:

1. **The descriptive-vs-affiliation firewall.** This paper covers only the robust *descriptive* layer (administrative function, structure, arithmetic, metrology, genre) plus the *script-administrative-tradition* comparisons with Cretan Hieroglyphic and Linear B. The separate question of LinA's substrate language *affiliation* — a structured-subjective hypothesis at ~16% posterior — is explicitly out of scope except for the single flagged paragraph in §10. Descriptive findings stand without any probabilistic frame; affiliation must never be conflated with them.
2. **Within-corpus null baselines and held-out validation are mandatory.** Any distinctiveness or order claim carries an N, a permutation/resampling null, and an effect size; classifier claims are tested out-of-sample with leakage-safe splits and both random and majority baselines.
3. **No phonetic decipherment beyond standard scholarly readings.** "Read" means only the established readings — KU-RO = total, the commodity logograms, the secure toponyms — never a function label, a speculative gloss, or an affiliation claim. The honest ceiling is function-recovery; the programme has yielded zero phonetic readings of opaque words that beat a within-corpus skeleton-match null (R350/R441/R421/R483).

A standing numeral guard (the "R464 guard") is applied throughout: a quantity must be a bare decimal or Aegean fraction with no letters and no `*`; subscript digits inside syllabograms (the "2" in I-RA2) and ASCII digits inside `*NNN` sign-ids (`*301`) are never counted as numerals. This prevents the most common artifact in the dataset.

---

## 3. The document-genre map

A transparent rule-based classifier (R476, the capstone synthesis) assigns every one of the 1,721 inscriptions a single functional document-genre, built from token features plus the editors' established control-word readings (KU-RO = total, KI-RO = owed) — purely functional/structural labels, no phonetic or affiliation claim. The full distribution:

| Genre | N | % | Description |
|---|---:|---:|---|
| SEAL_TAG | 854 | 49.6% | nodule sealing: single-sign / `*NNN` identity-category tag (WHO system) |
| LIBATION | 238 | 13.8% | cult / libation inscription (Z-series formula) |
| LEDGER | 191 | 11.1% | quantified multi-entry account (head + numeral; often KU-RO-totalled) |
| UNCLASSIFIABLE | 154 | 8.9% | empty / fragmentary / single opaque token |
| SEAL_WHAT | 123 | 7.1% | roundel / sealing: commodity or object-class sign (WHAT system) |
| NAMED_ALLOC | 77 | 4.5% | ≥2 named recipients, each with quantified entries (assessment) |
| SEAL_WHO | 45 | 2.6% | nodule sealing: personal-name tag (WHO) |
| MUSTER | 17 | 1.0% | VIR personnel headcount; anonymous workforce census |
| MIXED | 11 | 0.6% | two independent genre signatures (the KI-RO arrears + ledger tablets) |
| SEAL_OTHER | 5 | 0.3% | sealing on a non-WHO/WHAT support |
| LABEL_TAG | 3 | 0.2% | tiny non-sealing label/tag |
| TOTAL_ONLY | 2 | 0.1% | total/summary marker, little other content |
| ARREARS | 1 | 0.1% | KI-RO deficit / amount-owed list |

**91.1% of inscriptions receive a positive functional genre**; 8.9% are honestly left unclassifiable (fragments are not force-fitted). The shape resolves into three blocks: ~1,027 single-tag **sealings** (~60% of all records), ~299 economic **account** documents, and 238 **cult/libation** inscriptions.

Two crucial honesty caveats temper the 91% headline. First, the sealing and libation genres are heavily **support-keyed** — a Wa nodule's function is read off the support, not its token, so those buckets partly re-state the support typology rather than discovering genre from text. Pooling the semantically-open SEAL_TAG bucket (whose individual tags stay name-vs-category-ambiguous), the share whose *token* is not semantically resolved rises to ~59%. Second, the classifier's genuine text-discriminating work happens on the **~421 genuine multi-entry account documents** (tablets, bars, lames), where it achieves **71.0% clean** (299 with a positive economic genre) versus 29.0% opaque/fragmentary.

The genre × site cross-tabulation makes the architecture concrete: Haghia Triada (N = 1,110) carries the entire economic-account spine (LEDGER, NAMED_ALLOC, ARREARS, MUSTER) *plus* the ~858-nodule WHO-sealing archive; Khania (N = 226) is roundel-WHAT-sealing dominant (SEAL_WHAT = 95); the libation genre is the pan-Aegean one, spread across many small cult sites (Iouktas, Palaikastro, Knossos, Syme, Thera, Zakros). The corpus is thus not one archive but a federation of functionally distinct site-archives (R482).

---

## 4. The two sealing systems

The single largest fact about the corpus is that most of it is **sealed clay**. Two functionally opposed sealing subsystems are now characterized from the inside (R450/R460/R464/R467/R473).

### 4.1 The HT-nodule WHO system

The Haghia Triada "Wa" nodule series — an 858-nodule archive — is a **person/identity-tagging** system. It is strongly **block-structured**: identical tags occupy contiguous catalogue runs (29 runs versus a shuffle null of 720 ± 10, z = -69) worked by dedicated scribal hands (hand-purity z = -20), i.e. per-tag sealing dossiers (R464). A key internal refinement: the large blocks are **single-sign per-category tags**; only the multi-sign head (DA-KA / I-RA2 / SI-KA) is genuinely **per-person**. I-RA2 is upheld as a seal-tag personal name — 100% HT-Wa-nodule-internal, 8/8 sole token, commodity-agnostic, a contiguous dedicated two-hand block (R460); SI-KA behaves identically (6/6 sole HT-Wa identity-tags, R483). An honest confound is flagged: the nodules come from a single findspot, so contiguity equals *catalogue* order and ancient-deposit structure is unproven — but the hand-purity result is confound-free.

### 4.2 The Khania-roundel WHAT system

The Khania roundel is a **commodity/object-labelling** system and a **one-slot label**. It confirms the WHO/WHAT contrast — personal names occur on 23.8% of roundels versus 3.7% of nodules (Cohen's h = 0.63) — but refines the original framing in a decisive way: the roundel's **quantity is carried OFF-text**, as rim seal-impressions, not as written numerals (numerals appear on 4.6% of roundels versus 77.1% of tablets) (R467). The split is sharpest as *Khania-roundel-WHAT versus HT-nodule-WHO* rather than pan-Cretan, since HT also bears WHO-roundels.

### 4.3 The object-class module

Many roundels are filled by a distinct **object/vessel-class sign module** (the `*4NN-VS` series, plus `*164`, `*322`, O, GAL) — a "WHICH-thing" inventory externally validated against the Unicode/GORILA ideogram block (R473). Its sign-stock is **disjoint** from the `*NNN` count-unit class (§6) and from the syllabary; it is roundel-concentrated but not roundel-bound (the same signs head counted ledger lines on HT/ZO/PH tablets). It is small: 32 types, 14 attested ≥2×.

---

## 5. Two rigid slot grammars, the chancery, and the arithmetic

Both of LinA's productive registers obey **rigid positional templates** — the deepest structural finding of the programme.

### 5.1 The libation pericope (cult register)

The cult/libation inscriptions realise a canonical, near-invariant order (R462):

> A-TA-I-`*301`-WA-JA  <  toponym  <  deity  <  U-NA-KA-NA-SI  <  I-PI-NA-MA  <  SI-RU-TE

with order-consistency **C = 1.0 versus a 0.5 random null (p = 5e-5)**, realised in heavily abbreviated optional fills (the deity slot is the sole detachable interior one, with site-conditioned variant fills). The slot names above ("toponym", "deity") are **positional/conventional labels, not readings** — the candidate deity-word JA-SA-SA-RA-ME fails a strict theonym test (§9.5, R518). It closes terminally on SI-RU-TE (~18× over base) and is cleanly **firewalled from administration** (0 of 6 formula tokens appear in 1,474 admin supports; the R412 register network finds zero cult↔admin co-occurrence edges). The cult system is Old-Palatial, not a Neopalatial innovation (the canonical formula is attested at MM IIIB, ~250 years before HT; R399).

### 5.2 The administrative entry line

The administrative ledger entry obeys the parallel rigid order (R478), measured over N = 915 multi-slot entries:

> **PN  <  CLF  <  COM  <  NUM**
> (personal-name-shaped token < `*NNN` count-unit/classifier < commodity logogram < numeral)

The order is *derived*, not assumed — all six pairwise precedences are **92-100% one-directional** — giving order-consistency **C = 0.992** (both raw literal line and hoisted logical entry) against a random-permutation null of ~0.50 (**p ≈ 0**). The **numeral is the sole obligatory slot** (last in 99.4% of entries); a head opens 85.6% of lines (a PN or commodity, the other hoisted to a section header); the `*NNN` classifier is optional and prefixes the commodity. The template is **invariant across genre**. This is the within-entry analogue of the libation pericope — both registers are rigid positional slot-templates, with the admin one shorter and flatter.

### 5.3 The chancery closed class (~5 operators)

The administrative "grammatical" vocabulary is a small **functional** closed class of roughly five operators, not a formal one — the operators are all formally name-shaped (the "non-name / non-commodity / non-numeral" residual is empty), so role and slot, not spelling, are the discriminator (R477):

- **KU-RO "total"** (34 docs) — bedrock; verified by arithmetic closure.
- **SA-RA2** (20 docs) — line-initial commodity-disbursement header; 18/20 followed by a commodity.
- **KI-RO "owed/deficit"** (12 docs) — a structurally-realised arrears term.
- **PO-TO-KU-RO "grand total"** (2 docs) — the apex.
- **A-DU** (10 docs) — the principal **null**: operator-versus-toponym remains unresolved (multi-site, productive base).

The hierarchy is: SA-RA2 feeds quantities → KU-RO subtotals → PO-TO-KU-RO apex; KI-RO arrears nest their own KU-RO. (TO-SO, the Linear B total-word, is absent.)

**Scope qualification (r529/r533/r535).** This operator system is, evidentially, a **Haghia Triada house practice**, not "Linear A administration" per se: outside HT, KI-RO appears in 0/12 of its documents, PO-TO-KU-RO 0/2, SA-RA2 0/20, and at Khania 0 of 74 quantity-bearing tablets carry *any* operator against ~15 expected (P(0) = 0.0005); only KU-RO (twice, incl. Zakros ZA15b in the canonical slot) and A-DU cross sites. At the archive scale the operators behave as coherent magnitude **tiers** (medians: KI-RO 1 < entries 4 ≲ SA-RA2 10 ≪ KU-RO 87) of one ledger world, not as a commodity-tiling flow system — the assessed = delivered + owed identity exists as a document *genre* exactly once (HT88). Within HT, operator use is **general scribal practice**, not a specialist sub-office (operator tablets fall on 17 hands against 17.7 expected under proportional spread; attribution-bias qualifier stated in r535). The HT-house-practice reading is additionally **damage-robust** (r547): although HT tablets *are* better preserved (mean damage score 0.49 vs 0.74 non-HT), damage-band-matched resampling still predicts ~32 operator documents among the non-HT quantity tablets against 2 observed (P < 1/2000) — the absence is administrative, not taphonomic. The site typology that emerges (r543) is **two marked regimes plus an island default**: HT (operator chancery + nodule bench) and Khania (roundel-receipt regime) are the marked configurations, while Zakros — and Arkhanes, which patterns with it — write the shared format with no chancery and no instrument bench. What *does* generalise across sites is the entry micro-syntax of §5.2 (≥0.95 at all eight computable sites, r543) and the metrology of §6.

### 5.4 The arithmetic

The chancery arithmetic is tested, not assumed (R397/R459). KU-RO = Σ(entries) closes (exact or within ±1 unit) at **61.5%** of testable sections (48% exact); the direction is far above a scale-aware random-pairing null (~4-6×). PO-TO-KU-RO nests subtotals to within one unit (HT122/HT127). KI-RO is realised as a *structural* deficit rather than a flat balancing addend (the assessed-delivered-shortfall cycle is itself a null, R469). The ±1 closure tolerance that makes KU-RO robust is precisely what prevents pinning individual fraction values (R419/R468; see §6). The numerals additionally carry the full **genuine-accounting signature** (R431): round-number bias on bulk staples (GRA 34.5% versus livestock 6.5%), measure-only fractions (11.7×, p = 0.0002), and Benford-like leading-1 — orthogonal confirmation of real economic data with no language claim. The error *typology* of the non-closing sections (r527) shows competent manual addition: the near-miss band is almost entirely **fraction-grain arithmetic** (residuals of ±¼, ±½, ¾) plus ±1-2 slips (jointly p = 0.0005 against a magnitude-scaled noise null), with the large misfits structurally shaped (damaged blocks, list/layout mismatches) rather than arithmetical; and there is **no assessed-quota roundness signature** at the operator level (r526) — KU-RO totals are indistinguishable from size-matched entries on every roundness metric, while KI-RO deficits lean ragged/fractional, i.e. exact arrears. Entry-level quantities are additionally a **single scale regime per commodity** (r539): the Mesopotamian ration-versus-harvest bimodality does not replicate inside any commodity; scale structure lives entirely in the operator tiers.

---

## 6. The commodity ladder and metrology

The commodity-subsystem series is now complete and ranked (R445/R448/R457/R470/R479/R480/R484):

**grain (bulk)  >  oil  >  wine ≈ figs ≈ olives  >  Cyperus/aromatics  >  livestock  >  textile (NULL)**

- **Grain (GRA)** is the economy's anchor — a two-tier HT economy (Villa Magazine bulk + Casa allocation), with cereal *kind* marked by word + classifier rather than separate logograms; grain rarely totals alone (it sits in allocation lists). It is ~61% of recorded commodity volume and the economy's spine.
- **Oil (OLE/OLIV)** is bulk-alimentary at ~10× below grain, with no pressing chain (OLE and OLIV are parallel commodities) and no perfumery (A-RE-PA absent).
- **Wine (VIN, ~740 units)** and **figs** (the NI ideogram = Linear B `*30`; there is *no* FIC/FIG token, and NI is disambiguated from its homophonous syllabogram, ~392 units) are mid-tier secondary staples at the oil/olive tier. In the commodity co-occurrence network they are the **bridge edibles** between the staple and aromatic cores (strongest tie VIN-FIG, lift 4.0).
- **Aromatics (CYP, Cyperus)** form a small, high-value Khania-centred specialty register — the sole aromatic ideogram, most-fractional commodity, its own sub-ledger (CYP > FIG > VIN).
- **Livestock** is the smallest subsystem (27 of 1,721 docs, 1.6%; ~282 head, ~10× below oil). OVIS/SUS/EQU are absent; counted livestock is the sex-marked `*21`/`*22`/`*23` caprid families, with **sex encoded by sign choice** (distinct consecutive ideogram codepoints, e.g. `*21F` U+10610 / `*21M` U+10611) — systematic and quantified.
- **Textile is a NULL.** There is no populated textile subsystem: TELA appears on a single tablet (HT38), and `*164` ("textile?") is 13 bare single-sign Khania roundels plus wool *ma-ru* on 4 docs — three to four orders of magnitude below grain/oil. This corrects the earlier "Khania textile hub" claim: under a roundel baseline the `*164` enrichment collapses from ×7.6 to ×1.5, a sealing-centre artifact (R480).

The commodity baskets form a **soft** staple-core/aromatic-core split (network modularity Q = 0.21) bridged by figs, wine, and oil; GRA and CYP anti-associate (R470). (The softness of this split is honestly reflected in its wide confidence interval — see §9.)

**Metrology.** The integer notation is a purely additive Aegean system (**99.6% glyph/editor match**), with a round-number preference (+3.6σ at ×5, +5.5σ at ×10). The economy administers O(10⁴) bulk staples and ~10³ personnel at palace/regional scale — but **absolute unit sizes are unknown**, so every figure is order-of-magnitude or relative only (R475); any litre/tonne conversion is analogy-dependent. The fraction system is a **single universal** one — no dry/liquid split, no commodity-specific unit (permutation p = 0.46); only the measure-versus-count divide survives (R451/R431). On fraction *values*, corpus arithmetic pins only **J = 1/2** (HT104), with U+10744 = 1/8 via additivity and all other ~15 fraction signs underdetermined; published per-sign values are external/epigraphic, not LinA-arithmetic (R468, confirming R419). On fraction *structure*, the system is **coherent but sparse** (R521): the recoverable core is a binary-halving spine {1/2, 1/4, 1/8} plus the single non-binary refinement 3/20, all sitting exactly on one /40 grid; but only **three** additive ligatures are genuinely priced in the entire corpus (3/8 = 1/4+1/8, 5/8 = 1/2+1/8, 13/20 = 1/2+3/20), so beyond {J + 1/8 + spine + 3/20} the base is not reconstructable — a regular core riding on an irregular, mostly-unpriced accretion. (Sign-doublings express unit multiplicity — e.g. a "double mina" weight — not fraction sums, and are excluded.)

---

## 7. People and places

**Named agents.** The ledger prosopography is a **shallow, fragmented star** around ~10 general-principal hubs (KU-PA3-NU, KA-PA, KI-RE-TA-NA, TA-NA-TI, QA-`*310`-I, JE-DI, and others), with commodity specialization weak or absent — these are general redistributive principals, not commodity specialists (R471, independently re-deriving the R433 hub core). Content-defined HT dossiers recover the physical findspot deposits (1.87× lift, p < 0.001), confirming the archival structure is real (R433).

**Workforce.** The VIR (man/personnel) subsystem is a **workforce-census apparatus** of ~1,538 counted person-units across 26 documents at estate/workshop scale (R442/R474, reconciliation-verified). VIR is classified by adjunct (KA = collective; `*313a/b/c` = graded per-document occupation labels that never co-occur, so they are not a co-tiered rank hierarchy; `*307`/`*306` = counting determinative).

**Gender on livestock, not people.** A sharp break from Linear B: **MUL (woman) is absent**. LinA marks sex on *livestock* (by the `*21`/`*22` codepoint choice, §6) but **not on people** — there is no gender marking in the personnel census (R442/R479, re-confirmed by R474). (The large `*22F` figures sit on Zakros *cult* vessels, an admin/cult split that is flagged.)

**Toponyms.** The administratively-used places are a **HT-centred handful** with no reach-network (R466): PA-I-TO (Phaistos), U-MI-NA-SI (Amnisos), and SU-KI-RI-TA (Sybrita) — each an exact standalone token with independent Linear B place-name attestation. PA-I-TO and U-MI-NA-SI are the two gold-standard Kom-el-Hetan (Egyptian-Keftiu) matches (R426). The SE-TO-I-JA anchor was corrected to a **Prassa cult-vessel ethnikon** (the -I-JA ending), not a Haghia Triada administrative toponym (R466). RU-KI-TO and KO-NO-SO are re-confirmed *absent* from the working corpus, and KU-NI-SU is a cereal, not Knossos.

**Onomastic morphology.** Name-formation shows a clear, statistically-enriched word-**edge** affix inventory — initial A- (z = +9.9), U-NA-, JA-SA-, A-TA-, and a broad word-final -E class (z = +6.7), of which the substrate-relevant narrow -(J)E ending is a real but minor subset (z = +2.4) (R461). But when these edge-affixes are tested as *morphemes* rather than mere frequencies, only the **-TE allative** clears the grammatical-function bar (R338/R510): the productive-prefix reading of U-NA-/JA-SA-/A-TA- is *falsified* (they are bound cult-formula formants), and the single strongest edge candidate, **A-, is a frequent onset, not a prefix** (its bare-stem alternation rate is *below* comparable control onsets; the onset null is not beaten; R523). The affix inventory is thus real as a distributional pattern but weak as morphology — consistent with the isolating-leaning typology. There is **no site-local onomastic signature**: apparent partitioning is a genre/commodity confound; the name stock is pan-Cretan. The onomastic layer is phonotactically separable from the lexical core, but the separator is **length + non-native bigrams, not suffix-absence** (hapaxes inflect at the same rate), so the operative tool down-weights likely names by length/rarity and must be used for sensitivity, not as a true onomastic classifier (R432/R446 caveat). On the broader typology, LinA is **isolating-leaning with weak affixation**: the productive-suffix system calibrates to a single verified suffix (-TE allative, R338/R377), with the other 8-10 candidates being phonotactic preferences rather than morphemes, and information theory independently types the language as isolating (no word-boundary entropy spike; within-word adjacent mutual information +0.60 bits over a frequency-matched shuffle, z = +37; R411/R463) with a categorical phonotactic adjacency-constraint system (R418).

---

## 8. The script-tradition triangle (firewalled from the language question)

LinA sits at the pivot of a three-script transmission triangle. **The following is a finding about a shared script-administrative tradition; it says nothing about what language LinA encodes and must not be conflated with the affiliation inference of §10.**

**The ancestor leg: Cretan Hieroglyphic → LinA (R488).** This is a *partial/mixed* inheritance and a *sharper* break than LinA→LinB. LinA inherits **content** from Cretan Hieroglyphic — the commodity ideograms, decimal-additive numerals (99.6% glyph/editor), a fraction-sign series (type only; CH values are undeciphered, a null), and the sealed-tag practice — but **innovates the administrative format**: the multi-line tabular ledger with the rigid `PN < CLF < COM < NUM` entry and the total/grand-total/deficit operator class (KU-RO/PO-TO-KU-RO/KI-RO) have no CH counterpart. Sign overlap is ~20% (graphically simplified); syllabogram-semantic continuity is a null. (CH facts are cited from the literature; there is no CH corpus in the repository.)

**The descendant leg: LinA → Linear B (R481).** This is administrative **continuity with specific Mycenaean reforms**, on a 16-feature tally: **11 continuity** features (the entry skeleton WHO→[classifier]→WHAT→NUM; the total/grand-total/deficit operator slots; sealed-clay tagging; a shared ideogram set with grain-first ordering, R449/R321; ~61.5% syllabary continuity), **2 divergence** features, and 2 partial. The two divergences are the sharpest signals and are *Mycenaean innovations*: Linear B splits metrology into separate dry/liquid systems (versus LinA's single universal fraction system), and Linear B foregrounds **human** gender-marking (versus LinA's no-MUL / gender-on-livestock).

**Triangle verdict.** LinA is the **pivot where Aegean tabular bureaucracy was invented**: Cretan Hieroglyphic supplied the ingredients (ideograms, numerals, sealing), LinA built the ledger-with-operators, and Linear B inherited it largely intact. The comparison is computed-LinA (reproducing prior rounds) versus cited-CH/cited-LinB, with the firewall enforced: this is a script-administrative-tradition result, not a linguistic-affiliation claim.

**What LinA does not record (the negative space).** The triangle also defines LinA's administrative **scope by its absences** (R493, with the sampling caveat below). Relative to Linear B, the surviving LinA corpus is a **narrower, movable-goods-focused** bureaucracy: it tracks commodities, people, arrears, and sealings, plus a vessel-borne cult register — but shows little or no trace of five Linear B categories: **land-tenure/cadastral** records (0 *ki-ti-me-na*/*ka-ma*/*o-na-to* lexemes, no cadastral document form); a **transaction-direction morphology** (0 *o-pe-ro*/*a-pu-do-si*; LinA marks only deficit, via the single lexeme KI-RO); **gendered + age-graded personnel** (MUL = 0, *ko-wo*/*ko-wa* = 0; §7); the **ta-ra-si-ja** work-assignment system and the chariot/armour/textile-industry series (0); and **named deities as accounting recipients** (cult is a vessel *formula*, §5.1, not an offering ledger). A dedicated probe for a **calendar/temporal apparatus** (month-names, dating slots, "month N" ordinals) likewise returns a clean null — the only document-initial formulae that beat a date-slot null are the libation invocation and the A-DU account header, neither temporal (R522). The argument from absence is **graded, not categorical**: five gaps are STRUCTURAL (a carrying genre is sampled, or the category is demonstrably available yet unused) while the military-industrial gaps are SAMPLE-confounded (the corpus is ~64% one site's LM IB destruction deposit). Conversely, LinA *has* what Linear B de-emphasises: the libation-formula cult class, a single universal fraction system, sex-on-livestock, and the `*NNN`-VS object-class roundel module (§4.3).

---

## 9. Validation and limits

The descriptive layer is unusually well-checked for a study of an undeciphered script, and the limits are stated as forthrightly as the positives.

### 9.1 Out-of-sample validation (R485)

The whole-corpus-fit model was tested **out-of-sample** on 394 account tablets, with a leakage-safe by-tablet 70/30 split (seed 485; all rules re-fit on TRAIN only), against mandatory random and majority baselines. The result is a clean, honest split:

- **The slot-order template generalises.** A global slot order re-derived from TRAIN precedence votes alone recovers `PN < CLF < COM < NUM` and **predicts held-out entry order at 99.3%** (by-tablet) / 99.6% (by-entry) versus a **45.7% random baseline** (the per-set majority memorisation baseline reaches 98.3%). So R478 is a genuinely **generative micro-rule**, not post-hoc description.
- **Everything above the entry line fails to generalise.** KU-RO/total presence is weak (balanced accuracy 0.64, F1 0.25 over a 0.50/0.00 majority); genre-from-document-shape is a null (45% < 53% majority); exact total-position is a null (43% versus 22% random; only the coarse "sits low" tendency survives). 

The honest reading: **one rigid generative micro-syntax (slot order) plus a layer of contingent chancery choices (totalling, genre, placement) that the descriptive model does *not* predict.**

### 9.2 Robustness bounds on the headlines (R489)

A bootstrap/jackknife audit (seed 489) reproduced all six headline point estimates and put confidence intervals on them, honestly separating robust from fragile:

**ROBUST:**
- Admin entry-template order-consistency **C = 0.992 [0.984-0.998]**.
- HT-Wa hand-purity **z = -20.0 ± 0.10** (the block-structure result that is free of the catalogue-order confound).
- Within-word mutual-information gap **0.60 [0.51-0.68] bits**.

**ROBUST-IN-VALUE BUT SMALL-N:**
- Libation order-consistency **C = 1.0**, but resting on only **77 pairs from 16 inscriptions**: a *single* inversion would drop it to 0.987. Resampling-stable (no inversions to resample) yet brittle to one re-segmentation decision.

**FRAGILE / WIDE (flagged honestly):**
- **KU-RO closure rate 61.5%, CI [40.7-80.8%]** — only 26 testable sections from 25 tablets. The *direction* is secure (even the ~41% lower bound is far above the random null), but the *rate* is imprecise; this widely-cited figure must not be presented as tight. The damage audit (r547) subsequently sharpened this with a known **direction of bias**: damaged blocks carry the entry-loss signature (positive residuals 4/4), so preservation can only have *deflated* the rate — the true closure rate is bounded **[61.5%, 80%]**, with 61.5% the conservative floor.
- **Commodity-basket modularity Q = 0.21, CI [0.04-0.47]** — straddles below the 0.30 community threshold; the least resampling-stable headline, confirming the soft-split hedge of R470.

(The HT-Wa contiguity z = -69 is stable but, as already flagged, catalogue-order-confounded; an early MI-bootstrap inflation was self-corrected with a delete-1 jackknife.)

### 9.3 The coverage scorecard (R490)

An audited READ / FUNCTION-ASSIGNED / OPAQUE partition at four granularities ("read" = standard scholarly readings only):

| Granularity | N | READ | FUNCTION | OPAQUE |
|---|---:|---:|---:|---:|
| SIGN | 305 | 120 (39%) | 92 (30%) | 93 (30%) |
| TYPE | 1,252 | 81 (6%) | 897 (72%) | 274 (22%) |
| TOKEN (lexical) | 3,610 | 570 (16%) | 1,631 (45%) | 1,409 (39%) |
| DOCUMENT | 1,721 | 59 (3%) | 1,518 (88%) | 144 (8%) |

The **SIGN row inverts the rest**: the programme can largely *pronounce* Linear A — the 59-sign syllabary carries standard CV sound-values and most commodity logograms have depicted referents — while *understanding* only a minority of its words. The 81 read word-types collapse to ~28 distinct *meanings* (14 lexical: chancery total-words + secure toponyms + cult titles; plus 14 commodity classes once the 67 commodity-logogram graphic variants are folded in). Of the 897 function-assigned types, **731 are personal-name slots** (role known, value not) — the large administrative onomasticon. The opaque frontier itself is now precisely diagnosed: ~10 residual lexical slots, blocked not by missing tools but by **LinA's own name-shaped slot grammar** — a quantified name-shaped entry head is equally a contributor name or a hoisted commodity, with nothing on-line to break the tie (R452/R483). Zero phonetic value has been recovered for these (R350/R441).

### 9.4 Standing limits

- Sealing/libation genre assignments are support-keyed (§3); the honest text-discriminating denominator is the ~421 account tablets.
- The HT-Wa contiguity result is catalogue-order-confounded (single findspot); only hand-purity is confound-free.
- Absolute metrology is unknown; all magnitudes are relative (§6).
- Only J = 1/2 of the fraction system is pinned by *pure* KU-RO closure (§6); adding ligature-additivity relations pins three more signs — 1/8 firmly, 1/4 and a new 3/20 weakly (N = 1 each) — but these rest on the additivity assumption + J, not independent closure (R507, §9.5).
- The KU-RO closure rate and the basket modularity are the two fragile headlines (§9.2) and should be cited with their wide CIs.
- The PN-shape filter is a length/rarity proxy, not a true onomastic classifier (§7).
- This is **function-recovery, not phonetic decipherment**: ~6% of word-types are securely read.

### 9.5 Hypothesis-driven decipherment: a propose-and-test dichotomy (R503-R519)

A nine-round effort directly *proposed* candidate meanings and *falsified* each against a within-corpus null (PASS / REJECT / UNDETERMINED). The outcome is a sharp dichotomy that is itself the strongest validation of the position above.

**Where the target is class-level FUNCTION, METROLOGY, or SUB-TYPING, meanings can be proposed *and pass a null*** — genuine incremental gains:
- The **\*4NN-VS series = a counted vessel/container class** (three independent predictions, including the Unicode Aegean vessel-ideogram block; specific identities remain undetermined). The same test *rejected* "O" as an object sign — it is the syllabogram /o/ (R505).
- The **count-unit class splits**: *308 (firmly) and *304 (weakly) are *divisible measures* (≈100% / ≈25% fractional against a ~4% count floor), whereas **\*307 is a head-count of *people***, not a bulk unit (R504).
- **SA-RA2 = a commodity-disbursement header** (the only one of four hypotheses to survive; total/cult/forward-feed rejected), and **A-DU tilts toward *toponym*** rather than operator (R506) — refining the chancery inventory of §5.
- **Ligature-additivity pins three fraction signs beyond J** — 1/8 (firm) and 1/4 and a *new* 3/20 (both weak, N = 1) — although *pure* KU-RO closure still pins only J (R507).
- **OLE adjuncts encode a bulk-vs-trace processing/scale axis** (trace oil co-occurs with aromatics; survives within Haghia Triada at p = 1e-4) and **CYP+D vs CYP+E is a genuine sub-type partition** (R511); the precise semantic axis stays opaque (R436/R441).
- Among the productive name affixes, **only -TE clears the grammatical-function bar** (re-verifying R338); the "productive prefix" reading of U-NA-/JA-SA-/A-TA- is *falsified* — they are bound cult-formula formants (R510).

**Where a specific PHONETIC or LEXICAL reading of an opaque item is required, every hypothesis fails its null:**
- **0 of 10** opaque recurring words receive a supported meaning against a frequency-matched null — the null *proves* that a name-shaped quantified head is statistically indistinguishable from the baseline (R503).
- **0 of 26** Linear-B-transfer phonetic readings beat the skeleton-match null (KU-NI-SU = Knossos again fails strict correspondence), confirming the frontier is real but exhausted (R508).
- **0** new administrative toponyms emerge: distribution alone cannot discriminate place from personal name (R509).

The lesson is decisive and methodological: **class-level function, metrology, and sub-typing are testable — and several propositions pass — but the specific language of the opaque lexicon is not recoverable.** No proposed reading moved the affiliation posterior (the firewall held), and the agents self-corrected repeatedly (the "O" object reading, the *307 grouping, the productive-prefix reading, a GRA+PA over-claim).

A second wave (R512-R519) **deepened the same dichotomy and tested the phonetic frontier to exhaustion.** On the passing side it added two more divisible measures (*131C, *316, extending the *308-class), the VIR-adjunct functions (KA = a collective/gang marker; *313a/b/c = a per-document occupation class), and a confirmed — if small (~8-19 documents) — quantity-less *LIST/ROSTER* register (with companion-face ledger artifacts filtered out). On the failing side it returned NULL across **all** the remaining routes: the phonetic-transfer null now holds not only for Linear B (R508) but **family-symmetrically for Anatolian/Luwian, Semitic, and Hurrian (R517: 0/0/0 over 66 cells)**; the libation words yield no theonym/liturgical reading (R518: 0/25 — *JA-SA-SA-RA-ME* = Asherah/Ishara fails strict sound-correspondence, and the only strict matches, *DA-MA-TE* ~ Demeter, are circular LA-derived self-matches); and the chancery operators yield no etymology (R519: 0/18 — the textbook *KU-RO* ~ Semitic \*kull- "all" resemblance is at chance for a disyllable). Notably, the two most-cited specific "readings" in the field — *KU-RO* as a Semitic word for "all" and *JA-SA-SA-RA-ME* as the goddess Asherah — **both fail a strict-correspondence test against their own skeleton-match null.** This is "function recovered, language mostly not," demonstrated by direct hypothesis-testing rather than asserted, and now robust across every comparand family tried.

### 9.6 Structural-stability probes: no hidden additional structure (R520-R525)

A final wave of six structural/distributional probes is reported here because its uniformly **negative** outcome is itself a result: continued probing of the assembled system returns "no more structure," the empirical signature of a comprehensive description. The syllabary is **pan-Cretan** — with Haghia Triada at ~64.5% of tokens, 0 of 59 signs are site-restricted beyond a sampling null; only sign-*usage* frequency varies by site (R524). The tablet archive is a set of **largely independent snapshots**, not a traceable ledger system: cross-document linkage of the same named party to the same commodity collapses to its null (5 matches, p = 0.09, mostly recto/verso of one tablet), names are site-faithful, and the only surviving cross-document structure is hub recurrence (R520, re-confirming the R433 dossiers). Within a tablet there is **no entry-sort** — entries are not quantity-ranked and the recurring name roster is a stable *set*, not a stable *order*; only the R449 grain-lead and a layout-driven commodity-contiguity hold (R525). And there is **no calendar** (R522, §8.4). These nulls do not weaken the positive findings; they bound them, showing the descriptive layer has been probed to the point of diminishing returns.

### 9.7 The pan-Cretan / site-local partition (r526-r541)

Two further waves of sixteen previously-unmined analyses sharpen the system's geography into the paper's clearest organizing distinction. A **pan-Cretan layer travels with the script**: the syllabary (R524), the entry template of §5.2 (non-HT concordance C = 0.9878, permutation p = 0.0002; the HT-trained slot order predicts non-HT entries at 99.2%, r529), the **orthographic convention** (spelling standardization index 0.75-0.90; the apparent within-site advantage collapses without HT and is null in the cross-sanctuary libation set; KU-RO is spelled identically at HT and Zakros; subscript signs are fixed per word — contrastive-leaning, not free allographs; r538), and the **metrology** (18 fraction signs at 13 sites with HT *below* its corpus share; the {½, ¼} spine head at every major site; spine co-occurrence within single documents at six sites; 98% of non-HT fraction-using documents carry no operator — metrology travels with the script, the chancery merely consumed it; r541). On top of this sit **site-local accounting regimes**: the HT operator chancery (§5.3 qualification), the Khania roundel-receipt regime (§4.2), and — under a corrected support gate, after discovering all 44 Zakros tablet-series records support-mistagged as 'Stone vessel' in the source data — **Zakros as a third regime** (r534): the shared format (template C = 0.9549; a canonical-slot KU-RO on ZA15b, which however does *not* close on its damaged surviving text) written over its own wine-led economy (49% of attributed quantity), with a VIN-ligature family disjoint from HT's and vocabulary overlap far below the within-HT split-half baseline. Three further results bound the lexicon: the isolating-leaning typology **passed a falsifiable test** (no grammatical-number agreement anywhere it had to appear, with passing positive controls, r532); the syllabified word-stock shows **no vowel harmony** but a genuine OCP-like deficit of identical-onset adjacent syllables — certified, however, only in the (largely onomastic) hapax tail, so it is carried as a naming-stock fact rather than a phonotactic grammar (r528/r536); and a distributional clustering with a passed held-out validation gate assigns 21 opaque types to slot-classes, updating coverage to **6.5% read / 73.3% function-assigned / 20.2% opaque** (token-level opacity 39.0% → 31.3%) while showing that 76% of the remaining opaque tail sits below the occurrence floor — **data-bounded, not method-bounded** (r537).

A closing wave (r542-r547) completed and stress-tested this map. The regime picture resolves to **two marked regimes plus an island default** (r543): Arkhanes patterns with Zakros, so "shared format, no chancery, no sealing bench" reads as the island-default configuration against which HT and Khania are the marked installations; Phaistos — the corpus's *early* (MM II) cluster — is the strongest candidate for a distinct fourth configuration, and Malia (a hide-ledger specialist with zero fractions) resists placement at n=6. No scribe label crosses sites (with the stated structural limit that site-scoped hand numbering cannot detect itinerants). The physical documents were **planned**, not improvised: writing density is flat with short *closing* lines (the last line is the document minimum on 62% of tablets), totals sit at 76% normalized depth, and versos are *sparser* continuation faces, not overflow (r542). Two site-texture results sit exactly on the partition: name-*form* composition shows a small certified HT-versus-Zakros texture (longer, E-final-heavy ZA names) inside one shared naming practice (r545), and commodity ligatures resolve into a **shared adjunct palette, locally recombined** (cross-site combination overlap far below null while the sign-palette layer sits exactly at it; r546). Finally, the **damage survivorship audit** (r547) measured preservation directly (HT is better preserved; Khania worst at 1.9% intact tablets) and confirmed the load-bearing contrasts survive damage-matching: the chancery absence is damage-robust (P < 1/2000), the entry template holds in every damage band, the coverage scorecard barely moves under exclusion rules, and the KU-RO closure rate acquires the one-sided bound reported in §9.2.

---

## 10. Conclusion

Linear A is best understood today as a **recovered administrative system on a pronounceable but largely un-understood script**. The corpus is a palace economy — a grain-centred redistributive apparatus with the Haghia Triada account spine at its centre — wrapped in two functionally opposed sealing subsystems (the HT-nodule WHO system and the Khania-roundel WHAT system) and a pan-Aegean cult register. Two registers are governed by rigid positional slot grammars (the libation pericope, C = 1.0; the ledger entry `PN < CLF < COM < NUM`, C = 0.992), the administrative one of which generalises to held-out tablets at 99.3%. A ~5-operator chancery — evidentially a **Haghia Triada house practice** riding on pan-Cretan metrology (§5.3, §9.7) — drives an arithmetic that closes well above chance, over a purely additive Aegean integer notation administering O(10⁴) staples and ~10³ personnel at palace scale. A commodity ladder runs grain > oil > wine ≈ figs ≈ olives > aromatics > livestock, textile a null (its middle rungs HT-shaped; Zakros is a wine-led third regime); sex is marked on livestock but not on people. The deeper geography is a **partition**: one pan-Cretan script-format-orthography-metrology culture, several site-local accounting regimes (§9.7). The script inherited its content from Cretan Hieroglyphic and bequeathed its tabular ledger to Linear B, making LinA the pivot where Aegean tabular bureaucracy was invented. And the overall position is quantified: the programme can pronounce the script (39% of signs read) while understanding a minority of its words (6.5% of types read, 73.3% function-assigned, 20.2% opaque after the r537 validated update; ~16% of running lexical tokens read), with the structural headlines CI-bounded and the two fragile ones honestly flagged — the KU-RO closure rate now carrying a one-sided damage bound of **[61.5%, 80%]** (preservation only ever deflated it, r547), basket modularity still wide. Repeated structural and hypothesis-driven probing now returns confirmations and nulls rather than new structure (§9.5-9.7), indicating that the descriptive picture has converged.

**The affiliation question is separate and untouched.** Everything above is the robust *descriptive* layer plus *script-administrative-tradition* comparisons. The distinct question of which substrate *language* (or languages) LinA encodes — the three-stratum hypothesis (an Aegean-Neolithic-derived administrative population, a Cycladic-distinctive substrate, a broad Anatolian-area cult-basilect influence) — is a **structured-subjective hypothesis at ~16% joint posterior**, driven by analyst-set likelihood ratios rather than a measured frequency, and it was left essentially unmoved by this entire descriptive arc. It must be held lightly and never conflated with the function-recovery reported here. The LinA→LinB administrative continuity of §8, in particular, is a fact about a shared bureaucratic *tradition* and carries **no** weight for the language question. And when meanings are *directly* proposed and falsification-tested (§9.5), the result is a clean dichotomy — class-level function/metrology/sub-typing hypotheses can pass a within-corpus null, but every specific phonetic or lexical reading of an opaque item fails one. The honest summary remains: **function recovered, language mostly not.**

---

## 11. Sources, data, and reproducibility

**Data.** The working corpus is the lineara.xyz digital edition of the GORILA record (Godart & Olivier, *Recueil des inscriptions en linéaire A*, 1976-1985) — 1,721 inscriptions with index-aligned transliteration and glyph (Unicode Linear A block) streams plus support/findspot metadata (`data/lineara.xyz/inscriptions.json`). AB syllabary sound-values and the CV grid follow the standard transliteration tables (Younger's online sign list, after GORILA); these are used as a descriptive scaffold only, never as a phonetic claim.

**Method and reproducibility.** All analyses are standard-library Python 3 (no third-party numerics), each a self-contained script with saved stdout under `analysis/rNNN_*.py` / `analysis/rNNN_*_results.txt`. Every quantitative claim in this paper is tagged with its round **RNNN** and is reproducible from that script. Three standing disciplines (§2.2) govern the work — the descriptive-vs-affiliation firewall, mandatory within-corpus nulls + held-out validation, and no phonetic decipherment beyond standard readings — adopted after the R410-R417 self-audit. Two recurring data hazards are guarded throughout: the "R464 guard" (`*NNN` sign-ids and subscript digits are not numerals) and the "ZA support-tag guard" (all 44 Zakros tablet-series records, ZA 1-33, are support-mistagged 'Stone vessel' in the lineara.xyz edition and must be gated by ID series — discovered r529; support-gated populations before that round silently excluded the second-largest non-HT ledger archive). The authoritative running state is `STATE_R417.md` (§§1-19); the round-by-round narrative is in `FINDINGS.md`, `MONOGRAPH.md` §§35.7-35.10, and `dashboard_v3.html`.

**Honest limits (recap).** The fragile, must-not-be-hardened results are: the KU-RO closure rate (61.5%, CI [40.7-80.8%]) and commodity-basket modularity (Q = 0.21, CI [0.04-0.47]) (R489, §9.2); the libation order-consistency C = 1.0 (small-N, 16 inscriptions); the ~10-slot opaque lexical frontier; the support-keyed genre shares (the text-discriminating denominator is the ~421 account tablets); the N=1 additivity-pinned fractions (R507); and the argument-from-absence in §8.4 (graded STRUCTURAL/SAMPLE). The substrate-affiliation hypothesis (§10) is a ~16% prior-dominated range, leaned on *less* not more, and is firewalled from every result above.

**Key rounds by section.** §3 genre map: R476. §4 sealing systems: R450, R460, R464, R467, R473. §5 slot grammars / chancery / arithmetic: R462, R478, R477, R397, R459, R431. §6 commodities / metrology: R445, R448, R457, R470, R479, R480, R484, R451, R475, R468, R521. §7 people/places/typology: R471, R433, R442, R474, R466, R426, R461, R510, R523, R411, R463, R418, R338. §8 triangle / negative space: R488, R481, R449, R321, R493, R522. §9 validation: R485, R489, R490, R503-R519 (propose-and-test), R520-R525 (structural-stability). §10 affiliation audit: R415, R491.

**External works relied on (cited, not re-derived).** GORILA (Godart & Olivier 1976-85); the Younger AB sign-value tables; CHIC (Olivier & Godart 1996) for the Cretan Hieroglyphic comparison (§8, R488); Ventris & Chadwick, *Documents in Mycenaean Greek* and the standard Linear B lexicon for the Linear B comparison (§8, R481) and transfer tests (R508); the Kom-el-Hetan Aegean list for the Egyptian-Keftiu toponym anchors (§7, R426); and, for the comparand phonetic tests (R508/R517/R518/R519), the standard etymological lexica — Kloekhorst (EDHIL), Melchert, Laroche (for Anatolian/Luwian and Hurrian/GLH), Beekes (EDG, Greek), and CAD / HALOT / Huehnergard / DUL (Semitic). All such facts are flagged in-text as external; no comparand corpus is held in the repository, and no comparand figure was fabricated.

---

*Programme provenance: drafted R492; extended with the R503-R519 propose-and-test results (§9.5), the R520-R525 structural-stability probes (§9.6), and the R493/R522 negative-space, R521 fraction-structure, and R523 onomastic refinements; brought to standalone form June 2026. Generated within the LinA computational-decipherment programme with Claude (Anthropic).*
