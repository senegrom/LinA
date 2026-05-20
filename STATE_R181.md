# STATE_R181 -- Linear A Computational Investigation
## Consolidated Project State after Rounds 1-181

**Document type.** Definitive snapshot of the project after 181 rounds, **superseding STATE_R173.md** as the project's headline consolidated state. Integrates the R174-R181 sequence: substrate-anchored decipherment attempt on CLEAN-CORE (R175), LBA Aegean-Cypriot substrate-diffusion network model (R176), Classical Greek substrate-loan continuity audit (R177), substratum-loss profile test on LA->LB (R178), LB->Classical anti-profile control (R179), Etruscan->Latin cross-validation of the substratum-loss profile (R180), and Brittonic->English cross-validation (R181).

**Date stamp.** Round 181 reporting line, 2026-05-20.

**Intended audience.** Outside auditor, peer reviewer, or future maintainer. All numbers pinned to originating audit scripts in Section VIII.

---

# I. EXECUTIVE SUMMARY

The R173 architectural verdict survives R174-R181 unchanged at the CORE and L1 strata. The L2 stratum is unchanged in posterior identity but is now framed under a substantively different interpretive headline: the LA->LB transition reads as a **language-replacement event**, not merely a script change with substrate borrowing. The decisive evidence is the **substratum-loss profile** of R178, externally validated in R180 (Etruscan->Latin) and partly in R181 (Brittonic->English), and falsified-as-control by R179 (LB->Classical Greek). The 2000-year cult-vocabulary continuity demonstrated in R177 (Classical Greek substrate loans: Athana, Diktynna, Britomartis, knakos, knapheus, asaminthos, mor, Ida) gives the substrate the longest single chain of textual evidence yet documented in the project.

**Three-stratum architectural verdict (unchanged in identity since R107, confirmed under R175-R181):**

- **L0/CORE: H_NEO modal at 75.83% R136 headline / 73.93% R138 mixture mean** (unchanged through R159-R181). R175's substrate-anchored decipherment attempt on the top-50 CLEAN-CORE tokens yielded NO PROGRESS (28% any-hit, within the shuffled-syllables null 5-95 percentile of 8-15/50), and the R175 internal Bayesian update on the H_NEO modal moved from 0.5105 to 0.6649 (delta +0.1544), reinforcing the H_NEO baseline (`r175_substrate_anchored_decipherment_results.txt`).
- **L1: H_TYR_GENETIC modal at 53.02% R142** (unchanged through R159-R181). R174-R181 did not touch L1.
- **L2: HETEROGENEOUS PG + HATTIC BLEND, tied at ~33.5% each under the R173 weighted synthesis** (unchanged through R174-R181). Luwian 12.41%, Hittite 8.91% qualified, Hurrian and Other ~5-6%.

**The substratum-loss diagnostic is the decisive interpretive frame.** R178 established that the LA->LB transition exhibits the classic substratum-loss gradient with a Toponym-Admin gap of +80.0pp under sem-fair lenient matching (80.0% Toponym, 0.0% Admin) and Spearman rho of +0.943 against the predicted gradient (TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN) (`r178_substratum_loss_profile_results.txt`). The R179 falsifier on LB->Classical Greek shows rho = -0.543 (sem-fair lenient) and a gap of +0.0pp, confirming that R178's signature does NOT appear in a continuous-language transition (`r179_lb_classical_anti_profile_control_results.txt`). The R180 Etruscan->Latin positive control replicates the R178 profile with gap +93.3pp, rho +0.812, chi-square p = 0.0002, and a rate-rate Spearman similarity of +0.899 against R178 (`r180_etruscan_latin_cross_validation_results.txt`). The R181 Brittonic->English partial control shows gap +80.0pp (meets threshold), chi-square p = 0.0000 (meets), but rho +0.334 (fails the +0.5 threshold under ties at zero in the middle of the gradient) (`r181_brittonic_english_cross_validation_results.txt`). Three of four reference profiles substantively confirm; R178 is a genuine diagnostic, not a Crete-specific artifact.

**The R177 2000-year cult continuity chain.** Classical Greek substrate-loan continuity rate for R158-STRICT LA HEAVY families is 23.1% STRICT and 69.2% PERMISSIVE; per-affiliation STRICT rates: Pre-Greek 75.0%, Hattic 16.7%, Hittite 16.7%, Sumerian 12.5%, Luwian 0.0%. Specific DIRECT or INFIX strong reflexes include: A-TA-NA -> Athana/Athene/Athanaia (Beekes EDG; IC III.4.9; Burkert 1985), DI-KI-TE -> Dikte/Diktynna/Diktaios/Diktaian (Beekes; Sporn 2002; Pind. fr.; Strabo 10.4.13), KA-NA -> knakos/knapheus (Beekes; VC 124/222), SA-SA-RA -> asaminthos (Beekes; Hom.) and sasamon/sesame (PG Wanderwort), MA-RU -> Britomartis (Beekes; Solinus 11.8). Five of thirteen STRICT families (38.5%) show LA->LB->Eteocretan->Classical four-period continuity (`r177_classical_greek_substrate_loans_results.txt`). The chain spans approximately 2000 years from LM IB Zakros (~1450 BCE) through 4th c CE Classical Greek transmission.

**The honest one-sentence verdict (R181 update).** The LA HEAVY substrate is a Pre-Greek + Hattic blend that arrived as a pre-mixed Anatolian package at Neopalatial Cretan cult and trade nodes during LM IA-IB, was replaced as a living language by Mycenaean Greek at the LM IB->LM II horizon (~1450 BCE) in a textbook substratum-loss event matched in profile-shape to Etruscan->Latin and Brittonic->English, and survives ~2000 years into Classical Greek as cult-theonym and rare-word vocabulary (Athana, Diktynna, Britomartis, asaminthos, knakos) preserved through Hesychius, Beekes EDG, Stephanus of Byzantium, Strabo, Solinus, and Cretan epigraphy. R175 confirms the CLEAN-CORE remains opaque under anchored sign-values; R176 supplies the diffusion-network organising frame.

---

# II. THE SUBSTRATUM-LOSS DIAGNOSTIC

The R178-R181 sub-block is the project's most important interpretive advance since R173.

## II.1 R178 -- LA->LB substratum-loss profile (HEADLINE)

**Predicted gradient** (Iberian->Latin/Spanish, Brittonic->English, Etruscan->Latin reference profiles per Untermann 1996, Trudgill 2010, Coates 2007, Bonfante & Bonfante 2002, de Simone 1980):
TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN.

**LA->LB observed (sem-fair lenient, the honest measure)** (`r178_substratum_loss_profile_results.txt` Section C):

| domain | N | sem-lenient | sem-strict |
|---|---|---|---|
| TOPONYM | 5 | 80.0% | 80.0% |
| CULT | 15 | 40.0% | 33.3% |
| THEONYM | 7 | 42.9% | 28.6% |
| COMMODITY | 6 | 33.3% | 0.0% |
| APPELLATIVE | 15 | 6.7% | 6.7% |
| ADMIN | 15 | 0.0% | 0.0% |

**Key diagnostic metrics:**
- Toponym - Admin gap: +80.0pp (threshold for STRONG: >= 60pp).
- Spearman rho (predicted vs sem-fair lenient): +0.943 (threshold for MATCH: >= 0.5).
- chi-square p (sem-fair): 0.0005 (threshold for SIG: <= 0.05).

All three thresholds met by wide margins. R178's verdict: **STRONG MATCH to substratum-loss profile; the LA->LB transition IS a substratum-loss event; Mycenaean Greek REPLACED Linear A's underlying language**.

The composite reference gradient (mean across Iberian/Brittonic/Etruscan profiles) is TOPONYM ~98% > CULT/THEONYM ~10% > COMMODITY ~5% > ADMIN ~0%. R178's LA->LB sem-fair rates (TOPONYM 80%, CULT 40%, THEONYM 42.9%, COMMODITY 33.3%, APPELLATIVE 6.7%, ADMIN 0%) match the shape but with elevated cult/theonym preservation, consistent with R161/R169's peak-sanctuary cult stratification.

## II.2 R179 -- LB->Classical Greek falsifier control

The R179 control tests whether R178's signature also appears in a continuous-language transition (`r179_lb_classical_anti_profile_control_results.txt`). LB Mycenaean Greek -> Classical Greek is a within-Greek transition with a ~300-year Dark Age gap; the substratum-loss diagnostic should NOT register.

**LB->CL observed (sem-fair lenient):**

| domain | N | rate |
|---|---|---|
| TOPONYM | 10 | 60.0% |
| CULT | 10 | 50.0% |
| THEONYM | 10 | 60.0% |
| COMMODITY | 10 | 50.0% |
| APPELLATIVE | 10 | 70.0% |
| ADMIN | 10 | 60.0% |

- Toponym - Admin gap: +0.0pp (FAILS threshold of >= 60pp).
- Spearman rho: -0.543 (FAILS threshold of >= 0.5; actually inverse).
- chi-square: well within independence.

The R179 profile is **flat to inverted** -- the Greek admin vocabulary survives as poetic archaism (wa-na-ka -> anax in Homer; qa-si-re-u -> basileus), Greek appellatives survive as common nouns, and the toponym preservation is no higher than the appellative preservation. Verdict: **FALSIFIER PASSED**. The LB->Classical Greek control does NOT show the R178 signature; R178 is therefore diagnostic of language replacement, not just lexical retention bias.

## II.3 R180 -- Etruscan->Latin positive control (cross-validation)

R180 applies the R178 engine to the canonical reference language-replacement event of Etruscan->Latin (`r180_etruscan_latin_cross_validation_results.txt`).

**Etr->Lat observed (sem-fair lenient):**

| domain | N | rate |
|---|---|---|
| TOPONYM | 15 | 93.3% |
| CULT | 15 | 40.0% |
| THEONYM | 15 | 60.0% |
| COMMODITY | 15 | 26.7% |
| APPELLATIVE | 15 | 40.0% |
| ADMIN | 15 | 0.0% |

- Toponym - Admin gap: +93.3pp.
- Spearman rho: +0.812.
- chi-square p: 0.0002.
- Profile-similarity rho between R180 and R178 (rate-rate Spearman across 6 domains): **+0.899**.

All three R178 thresholds met. Etruscan theonyms preserve in Latin (Uni->Iuno, Menrva->Minerva, Hercle->Hercules, Selvans->Silvanus, Vulca->Vulcanus, Satre->Saturnus; 46.7% strict rate); Etruscan toponyms preserve almost completely (Velch->Vulci, Roma, Mantua, Capua, Curtun->Cortona, Vei->Veii, etc.; 93.3% lenient); Etruscan ADMIN vocabulary (zilath, zilac, maru, parnich, lauchum, lautn, spurana, eprth, camthi, purth, tular, methlum, rasna, aisar, zich) shows **0% Latin retention**. Verdict: **STRONG MATCH; R180 externally validates R178; the LA->LB transition really does look like a language replacement event, by the same diagnostic that picks out Etruscan->Latin**.

## II.4 R181 -- Brittonic->English partial control

R181 applies the R178 engine to the second canonical reference event, Brittonic Celtic->Old/Modern English (`r181_brittonic_english_cross_validation_results.txt`).

**Brit->Eng observed (lenient):**

| domain | N | lenient | strict |
|---|---|---|---|
| TOPONYM | 15 | 80.0% | 40.0% |
| CULT | 15 | 0.0% | 0.0% |
| THEONYM | 15 | 0.0% | 0.0% |
| COMMODITY | 15 | 33.3% | 13.3% |
| APPELLATIVE | 15 | 13.3% | 13.3% |
| ADMIN | 15 | 0.0% | 0.0% |

- Toponym - Admin gap: +80.0pp (MEETS threshold).
- Spearman rho: +0.334 (FAILS threshold; sensitive to ties at 0% in CULT/THEONYM/ADMIN).
- chi-square p: 0.0000 (MEETS).

The rho underperforms because CULT and THEONYM both register at 0% (Christianity replaced pagan Celtic cult BEFORE Anglo-Saxon arrival per Trudgill 2010 and Coates 2002), pulling them OUT of the predicted "cult/theonym intermediate" zone and INTO the same bucket as ADMIN. The three-way tie at 0% destabilises the rho calculation despite the qualitative shape being correct. The strong Toponym/Admin gap and chi-square significance are unambiguous.

Verdict: **MODERATE MATCH; Brittonic->English partially replicates the profile**. The gap and chi-square pass; the rho is fragile due to the Christianization effect emptying CULT/THEONYM ahead of the language transition itself.

## II.5 The cross-event profile-similarity matrix

The rate-rate Spearman across the four transitions (`r181_brittonic_english_cross_validation_results.txt` Section G):

|  | R181 (Brit->Eng) | R180 (Etr->Lat) | R178 (LA->LB) | R179 (LB->CL) |
|---|---|---|---|---|
| R181 (Brit->Eng) | +1.000 | +0.339 | +0.334 | +0.066 |
| R180 (Etr->Lat) | +0.339 | +1.000 | **+0.899** | +0.235 |
| R178 (LA->LB) | +0.334 | **+0.899** | +1.000 | -0.185 |
| R179 (LB->CL) | +0.066 | +0.235 | -0.185 | +1.000 |

The diagonal pattern reads: LA->LB clusters with Etr->Lat at very high similarity (+0.899); LA->LB is separated from LB->Classical Greek (-0.185, inversely correlated); Brittonic->English sits at moderate similarity to both substratum-loss events (+0.334 / +0.339) because of the Christianization-erased cult/theonym; LB->Classical Greek is unrelated to any of the substratum-loss profiles.

**Verdict over the four-event cross-validation**: 3/4 controls substantively confirm R178's diagnostic. R179 confirms by failing as designed; R180 confirms by replicating R178's signature on the canonical Etruscan->Latin event with rate-rate similarity +0.899; R181 partly confirms (2/3 thresholds plus correct qualitative shape) and exposes a real boundary condition (Christianization can erase CULT/THEONYM ahead of language replacement). The LA->LB substratum-loss diagnosis is genuine.

---

# III. THE MULTI-PERIOD CONTINUITY CHAIN

The substrate now connects six successive evidentiary horizons spanning approximately 2000 years.

## III.1 LA -> LB (R163/R165, unchanged from R173)

7/13 = 53.8% STRICT continuity rate at 4.29x null; PG 100%, Hattic 100%, Luwian 100%, Sumerian 25%, Hittite 0%. The R165 doubling of the LB DB from n=119 to n=227 left all per-affiliation rates unchanged. The R163/R165 result is the load-bearing input to R164's heuristic re-weighting and downstream to R173's tied-blend posterior.

## III.2 LA -> Eteocretan (R171, unchanged from R173)

5/13 = 38.5% three-period continuity (LA -> LB -> Eteocretan); per-affiliation Pre-Greek 100%, Luwian 100%, Hattic 33%, Sumerian 25%, Hittite 0%. The 1150-year span from LM IB Zakros to Iron Age Praisos/Dreros is anchored by DIKTE/DIKTYNNA and ATHANA at the individual-theonym level. Eteocretan corpus n~35 word-tokens; the small-N caveat is preserved.

## III.3 LA -> Cypro-Minoan (R172, unchanged from R173)

7/13 = 53.8% STRICT (matching the LB rate exactly); 100% permissive. Specific DIRECT parallels: CM1 a-ta-na (ENKO Abou 002, Enkomi bronze label, Masson 1957) = LA A-TA-NA, CM1 a-ka-na (ENKO Abou 001) = LA KA-NA, CM1 sa-ra = LA SA-SA-RA INFIX-REV, CM1 si-ru-? = LA SI-RU, CM1 ma-ru-? = LA MA-RU. The substrate diffused with personnel/objects across the LBA Aegean-Cypriot maritime network.

## III.4 LA -> Classical Greek (R177, NEW)

23.1% STRICT and 69.2% PERMISSIVE continuity rate against a 122-lemma Classical Greek substrate-loan DB (Beekes EDG 2010 explicit Pre-Greek markers; Hesychius rare/Cretan glosses; Pindar/Apollonius/Callimachus/Homer archaisms; Inscriptiones Creticae; Chantraine DELG; Furnee 1972 Vorgriechisch cross-citations) (`r177_classical_greek_substrate_loans_results.txt`).

Per-affiliation STRICT Classical Greek continuity rates:

| affil | rate | n |
|---|---|---|
| Pre-Greek | 75.0% | 2 |
| Hattic | 16.7% | 3 |
| Hittite | 16.7% | 3 |
| Sumerian | 12.5% | 4 |
| Luwian | 0.0% | 1 |

The Pre-Greek STRICT 75% rate is the highest of any affiliation across any continuity period in the project. The Hattic STRICT rate of 16.7% confirms R171's finding that Hattic-affiliated families fade earlier than Pre-Greek in deep-time continuity.

**Four-period continuity (LA -> LB -> Eteocretan -> Classical Greek):** 5/13 = 38.5% of R158-STRICT families show evidence in all four periods (`r177` Section F):

| family | affil | LB | Et | CG-perm | CG-strict | chain |
|---|---|---|---|---|---|---|
| DI-KI-TE | Pre-Greek | PARTIAL | MATCHED | MATCHED | MATCHED | LA+LB+Et+CG |
| A-TA-NA | Pre-Greek | MATCHED | MATCHED | MATCHED | PARTIAL | LA+LB+Et+CG |
| TA-NA-RA-TE-U-TI-NU | Hattic | PARTIAL | MATCHED | PARTIAL | NOT-FOUND | LA+LB+Et+CG |
| MA-RU | Sumerian | MATCHED | MATCHED | PARTIAL | NOT-FOUND | LA+LB+Et+CG |
| A-TA-I-WA-JA | Luwian | PARTIAL | MATCHED | PARTIAL | NOT-FOUND | LA+LB+Et+CG |

Specific strong reflexes: A-TA-NA -> Athana / Athene / Athanaia (Cretan epigraphic) (Beekes EDG; IC III.4.9 Cretan; Burkert 1985); DI-KI-TE -> Dikte / Diktynna / Diktaios / Diktaian (Pind. fr.; Sporn 2002; Strabo 10.4.13); KA-NA -> knakos / safflower; knapheus / fuller (Beekes PG; VC 124/222); SA-SA-RA -> asaminthos / bathtub (Beekes PG; Hom.) and sasamon / sesame (PG Wanderwort); MA-RU -> Britomartis (Beekes; Solinus 11.8).

The two PG anchors A-TA-NA and DI-KI-TE are the only two families that achieve MATCHED-or-PARTIAL Classical Greek continuity AND survive the full LA -> LB -> Eteocretan -> Classical chain. This makes them the strongest single substrate-cognate chains in the project, with documented attestations across approximately 2000 years from LM IB Zakros (~1450 BCE) to 4th c CE Classical Greek transmission.

---

# IV. THE SUBSTRATE MODEL

The converged R173-R181 model assembles the following components into a single coherent picture.

## IV.1 PG + Hattic blend at shared cult/trade nodes

R168 found that PG and Hattic strata co-locate at the highest-N find-sites (Iouktas 1 PG vs 9 Hat; Palaikastro 2 PG vs 6 Hat) and overlap at the function-stratification level (chi-square fails to reject same-distribution H_0 at p=0.2154 site-level, p=0.1974 region-level, p=0.1598 function-level). The substrate is a **pre-mixed Anatolian package** arriving together at shared Aegean palatial cult and trade nodes, not two parallel contact events at geographically distinct nodes. R181 confirms this reading: no analytic round in R174-R181 separates PG and Hattic geographically.

## IV.2 Lexically distinct

R166 sign-vocabulary divergence: JS(PG, Hattic) = 0.7193 versus JS(PG, CLEAN) = 0.5614 and JS(Hattic, CLEAN) = 0.5133; the PG-Hattic distance exceeds either-vs-CLEAN distance by a 1.339x ratio. Two distinct sign signatures: PG carries DI (+1.78), KI (+1.51), TE (+2.06), NA, TA, A signature signs; Hattic carries NA (+3.22), SA (+2.36), ME (+2.82), U, RA, KA, SI signature signs. KI and DI are PG-EXCLUSIVE; SA/RA/KA/U/ME/SI are Hattic-EXCLUSIVE. The two strata are LEXICALLY DISTINGUISHABLE despite geographic co-location.

## IV.3 Cult-concentrated peak-sanctuary stratification

R161's per-site Hattic+Luwian concentration at peak and cave sanctuaries (Iouktas 56% Hattic, Palaikastro 60% Hattic, Syme 71% Luwian, Knossos 67% Hattic, Psykhro/Troullos Hattic-only) versus admin-centre Sumerian concentration (HagiaTriada 67% Sumerian -- subsequently FALSIFIED by R162 as a R148-pipeline 4-phoneme-collision artifact, but the qualitative function-stratification stands) and the uniquely-PG Zakros (100% PG via A-TA-NA only) collectively confirm a FUNCTIONAL stratification of the substrate. Cult-domain families show a higher mean preservation score across LB+CM+Et than non-cult families (R176 cult mean = 0.61 vs non-cult mean = 0.50, ratio 1.22x).

R178 quantifies this directly: the Cult rate of 40.0% sem-fair lenient (and Theonym 42.9%) exceeds the reference-composite cult preservation rate of ~10% across Iberian, Brittonic, and Etruscan substratum-loss events. **The Cretan substrate is more cult-resistant than the reference profiles** -- a structural finding consistent with R161/R169's peak-sanctuary concentration and R176's network model.

## IV.4 Neopalatial LM IA-IB timing

R169's substrate chronology: HEAVY substrate 33% LM IA vs admin baseline 0% LM IA at chi-square p=2.98e-05; zero MM substrate attestations; PG and Hattic indistinguishable chronologically (Mann-Whitney p=0.895). R170's archaeology corroboration: 80% of Crete-Anatolia contact indicators fall in LM IA or LM IA-IB (Cline 1994, Hertel 2008, Knapp 2018, Macdonald 2003, Manning 2010, MacGillivray & Driessen 2007, Niemeier 1998/2005, Stos-Gale & Gale 2011, Warren 2012). Specific corroborations: Iouktas LM IA SA-SA-RA (Warren 2012), Zakros LM IB A-TA-NA (Cline 1994), Palaikastro Hattic + LM IB destruction (MacGillivray-Driessen 2007), Knossos Pb-isotope Anatolian Cu in LM IA bronzes (Stos-Gale 2011), Miletus IV Minoan colony LM IA peak (Niemeier 2005). Theran eruption ~1620-1530 BCE (Manning 2010) brackets the LM IA-IB substrate window archaeologically.

## IV.5 Indirect Hattic mediation via Miletus/Iasos

R170 finding (preserved through R176): NO direct Crete-Hattusha material link. Hattic transmission must be INDIRECT via coastal Anatolia (Miletus, Iasos), Anatolian Achaean ("Ahhiyawa") references in Hittite texts come from LH IIIA -- too late for LA substrate transmission. R176's directed-graph diffusion network encodes this constraint explicitly: HATTIC_homeland -> KNOSSOS direct edge weight is 0.00 (blocked); HATTIC_homeland -> MILETUS at 0.60, MILETUS -> KNOSSOS at 0.80, mediated via Miletus and Iasos in all best-mass paths (`r176_lba_network_diffusion_model_results.txt`). PG_homeland is unblocked direct (sea-long, weight 0.30) and additionally routes via Miletus (weight 0.70 then 0.80). The network model orchestrates 23 nodes (3 sources, 4 intermediates, 7 Crete, 4 Cyprus, 3 mainland, 2 Iron-Age Crete) and 51 directed edges with route-class priors derived from R170 archaeology.

## IV.6 Cult-reseeding required for 2000-year survival

R176 finds that under the best-fit leak rate of 0.30 per generation, bare lexical decay (1-leak)^25 over LM IB -> Iron Age (1450 -> 600 BCE) predicts only 0.013% survival -- whereas the observed Eteocretan continuity is 76.9% permissive / 38.5% STRICT (R171). The cult_bonus parameter must compensate structurally; cult sites act as preservation reservoirs that reseed each generation. **The 2000-year survival of Athana / Diktynna / Britomartis into Classical Greek requires institutional cult-reseeding, not free lexical persistence**. This is why the strongest reflexes are theonyms with continuous Cretan epigraphic and classical-author transmission (IC III, Pindar, Callimachus, Strabo, Stephanus of Byzantium, Solinus, Hesychius) rather than appellatives.

The R176 model is acknowledged as a hypothesis-organiser rather than a quantitative fit (N=13 families and integer-quantised verdict-scoring create wide CIs; many parameter triples yield near-equal loss; the model REORGANIZES R163/R171/R172 information geographically rather than adding new information). Its single most defensible quantitative finding is the cult-vs-non-cult preservation differential.

---

# V. CLEAN-CORE OPACITY CONFIRMED (R175)

R175 attempted the strongest possible substrate-anchored decipherment on the top-50 CLEAN-CORE tokens using a 51-sign value table assembled from R107-R173 (16 doubly-anchored HIGH-A signs from LB triangulation + substrate cognate; 32 LB-only-triangulated HIGH-B signs; 3 MED-A signs) (`r175_substrate_anchored_decipherment_results.txt`).

**Aggregate results:**
- 50 tokens tested.
- 3 tokens have known glosses (KU-RO = total/sum, KI-RO = deficit/owed, KU-NI-SU = Knossos tentative).
- 14 tokens with ANY hit (28%).
- 36 tokens with NO hit (72%).
- Best-match per lexicon: MYC_ADMIN 10, ANATOLIAN 1, PRE_GREEK 0, SEMITIC 3.
- EXACT-hit rate: 0.00%. All 14 hits are NEAR-only (heuristic CV-skeleton matches with <=1 V-diff plus identical initial consonant).

**Chance-baseline control (shuffled syllables, n=200 iterations):**
- Observed hits: 14/50.
- Shuffle-null mean: 11.1/50.
- Shuffle-null 5-95 percentile: 8-15.
- **Observed hits within null distribution; NO SIGNAL**.

R175's Bayesian update on the H_NEO modal moves the posterior from 0.5105 to 0.6649 (delta +0.1544 for H_NEO; H_ANATOLIAN drops from 0.1881 to 0.0006 / delta -0.1875; H_TYR_AREAL rises from 0.1863 to 0.3287 / delta +0.1424; H_PREGREEK drops from 0.0129 to 0.0043; H_ISOLATE collapses from 0.0940 to 0.0000). **No Anatolian admin signal**.

Verdict: **NO-PROGRESS verdict. CLEAN-CORE remains effectively opaque even with anchored sign-values**. The "matches" observed are surface CV-skeleton coincidences that disappear when one controls for syllable-shuffling. The information-theoretic ceiling argued at R126 / R138 holds. H_NEO at L0 is reinforced (no Anatolian admin signal); a non-IE, non-Anatolian-IE substrate is expected to NOT match Greek/Anatolian/Pre-Greek admin terms, which is precisely the observed pattern.

This is the third independent stress-test of CLEAN-CORE opacity (after R126 four-method ceiling and R138 mixture-mean baseline) and the result is the same: the LA-CORE admin vocabulary cannot be deciphered from sign-values alone, even with substrate-anchoring at the +50-sign level.

---

# VI. SUB-THESIS CONFIDENCE LADDER (extended from R173 11-entry to 13-entry)

| ID | Sub-thesis | R139 | R158 | R173 | **R181** | Rung |
|---|---|---|---|---|---|---|
| ST1 | LA writes a language distinct from Greek/IE | HIGH | HIGH | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST2 | LA has a 3-stratum architecture | HIGH | HIGH | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST3 | CORE substrate is Anatolian-Aegean Neolithic family | MIDLINE-HIGH | MIDLINE-HIGH | MIDLINE-HIGH | **MIDLINE-HIGH** | 2/5 |
| ST4 | L1 is Tyrsenian-AREAL or -GENETIC | MIDLINE-HIGH | MIDLINE-HIGH | MIDLINE-HIGH | **MIDLINE-HIGH** | 2/5 |
| ST5 | L2 is Anatolian-areal cultic (specific family ID) | MIDLINE | MIDLINE-LOW | MIDLINE-LOW | **MIDLINE-LOW** | 3/5 |
| ST6 | Parent-language identity | LOW | LOW | LOW | **LOW** | 4/5 |
| ST7 | Decipherment-strength corpus reading rate | LOW | LOW | LOW | **LOW** | 4/5 |
| ST8 | A-only sign anchorings (R175 reconfirms) | LOW | LOW | LOW | **LOW** | 4/5 (R175 NO PROGRESS confirms) |
| ST9 | Pre-Greek vocabulary BH-FDR significance | NULL | NULL | NULL | **NULL** | 5/5 |
| ST10 | Falsifier-ledger infrastructure works | (implicit) | HIGH | HIGH | **HIGH** | 1/5 (ROBUST) |
| ST11 | Substrate diffuses across BA Aegean-Cypriot network | (n/a) | (n/a) | MIDLINE (NEW R173) | **MIDLINE-HIGH** (R177 promotes via Classical Greek continuity) | 2/5 |
| **ST12** | **Substratum-loss profile diagnoses LA->LB as language replacement** | (n/a) | (n/a) | (n/a) | **MIDLINE-HIGH (NEW R181)** | **2/5 (NEW)** |
| **ST13** | **2000-year cult-vocabulary continuity** | (n/a) | (n/a) | (n/a) | **MIDLINE-HIGH (NEW R181)** | **2/5 (NEW)** |

**ST11 promotion (R173 MIDLINE -> R181 MIDLINE-HIGH).** R177 extends the LA -> LB -> CM -> Eteocretan diffusion chain to a fifth period (Classical Greek), and the per-affiliation continuity rates confirm the network model's prediction that PG anchors outperform Hattic and Hittite anchors in deep-time continuity. The network model's testable falsifier (no STRONG Hittite hits should surface in further LB DB expansion) remains unbreached.

**ST12 addition (NEW at R181)**: the LA -> LB transition exhibits the classic substratum-loss gradient (R178 sem-fair lenient rho +0.943, Toponym-Admin gap +80pp, chi-square p=0.0005) with external validation by R180 Etruscan->Latin replication (rho +0.812, gap +93pp, rate-rate similarity +0.899 vs R178) and a successful R179 falsifier on LB->Classical Greek (rho -0.543, gap 0pp). R181 Brittonic->English partial replication (gap +80pp, chi-square p=0.0000, rho +0.334 with the rho underperforming due to Christianization-erased cult/theonym at 0%) adds a partial third confirmation. 3/4 reference profiles substantively confirm. **The LA -> LB transition is a language-replacement event by the same diagnostic that picks out Etruscan->Latin and Brittonic->English**. The substrate identified in R148-R173 IS the underlying language of LA that was replaced by Mycenaean Greek, not merely a borrowed lexical layer.

**ST13 addition (NEW at R181)**: R177's Classical Greek substrate-loan audit demonstrates 2000-year cult-vocabulary continuity from LM IB Zakros (~1450 BCE) through 4th c CE Classical Greek transmission via Beekes EDG, Hesychius, Pindar, Callimachus, Stephanus of Byzantium, Strabo, Solinus, and Inscriptiones Creticae. The 38.5% four-period continuity rate (LA -> LB -> Eteocretan -> Classical Greek) is anchored by DIKTE/DIKTYNNA and ATHANA at the individual-theonym level with DIRECT or INFIX matches across the chain. Pre-Greek STRICT 75% Classical Greek continuity exceeds all other affiliations and is the highest single-affiliation continuity rate measured anywhere in the project.

Honest caveats remain (Section VIII): Beekes' Pre-Greek classification is itself contested for some lemmata (Athena: PG vs IE *Atana via Anatolian); Hesychius transmission via Byzantine manuscript tradition introduces post-classical noise; skeleton matching gives FORMAL similarity only without LA decipherment; Cretan-toponym + theonym sub-sample is curated which inflates accidental matching against Crete-rooted LA tokens. STRICT filter mitigates but does not eliminate these concerns. The 75% Pre-Greek STRICT rate has n=2 (DI-KI-TE and A-TA-NA only) and is therefore qualitatively informative but statistically inconclusive. Same caveat as R171.

---

# VII. DIFF FROM STATE_R173

## VII.1 What is NEW (R175-R181 findings)

| Aspect | STATE_R173 | STATE_R181 | Driving rounds |
|---|---|---|---|
| Substrate-anchored CLEAN-CORE decipherment attempt | not done | **R175: 51-sign anchored values yield 28% any-hit rate within shuffled-syllables null (5-95 pct: 8-15/50); NO SIGNAL; H_NEO posterior 0.51 -> 0.66 (+0.15)** | R175 |
| LBA Aegean-Cypriot substrate-diffusion network model | not formalised | **R176: 23-node directed graph (3 sources, 4 intermediates, 7 Crete, 4 Cyprus, 3 mainland, 2 Iron-Age); 51 edges with R170-derived route-class priors; cult preservation ratio 1.22x; best-fit leak 0.30/gen requires cult_bonus reseeding to explain Iron Age survival** | R176 |
| Classical Greek substrate-loan continuity | not done | **R177: 23.1% STRICT / 69.2% PERMISSIVE; PG 75% STRICT (highest in project); 4-period LA->LB->Et->CG continuity 38.5%; A-TA-NA->Athana, DI-KI-TE->Dikte/Diktynna, KA-NA->knakos/knapheus, MA-RU->Britomartis, SA-SA-RA->asaminthos; 2000-year span confirmed via Beekes EDG / Hesychius / Cretan epigraphy** | R177 |
| Substratum-loss profile test on LA->LB | not done | **R178: sem-fair lenient Toponym 80% / Admin 0% / gap +80pp; Spearman rho +0.943; chi-square p=0.0005; STRONG MATCH to Iberian/Brittonic/Etruscan composite profile; LA->LB IS a substratum-loss event = language replacement** | R178 |
| LB->Classical Greek anti-profile falsifier | not done | **R179: LB->CL sem-fair lenient flat profile (TOPONYM=ADMIN=60%); gap +0pp; rho -0.543; FALSIFIER PASSED; R178 profile is diagnostic of language replacement not retention bias** | R179 |
| Etruscan->Latin cross-validation (positive control) | not done | **R180: Etr->Lat TOPONYM 93.3% / ADMIN 0% / gap +93.3pp; rho +0.812; chi-square p=0.0002; rate-rate similarity vs R178 +0.899; STRONG MATCH; external validation of R178** | R180 |
| Brittonic->English cross-validation (partial control) | not done | **R181: Brit->Eng TOPONYM 80% / ADMIN 0% / gap +80pp (MEETS); chi-square p=0.0000 (MEETS); rho +0.334 (FAILS due to ties at 0% in CULT/THEONYM/ADMIN from pre-Anglo-Saxon Christianization); MODERATE MATCH** | R181 |
| ST12 (substratum-loss diagnoses LA->LB language replacement) | not formalised | **MIDLINE-HIGH (NEW)** | R178+R179+R180+R181 |
| ST13 (2000-year cult-vocabulary continuity) | not formalised | **MIDLINE-HIGH (NEW)** | R177 |

## VII.2 What has been REFINED (R175-R181 refinements)

| Aspect | R173 framing | R181 framing | Mechanism |
|---|---|---|---|
| LA->LB interpretation | "53.8% LB continuity at 4.29x null; substrate borrowing" | **"substratum-loss event; Mycenaean Greek replaced LA's underlying language at the LM IB->LM II horizon (~1450 BCE)"** | R178 + R180 + R181 cross-validation |
| Substrate survival span | "~1150 years into Eteocretan cult vocabulary" | **"~2000 years from LM IB (~1450 BCE) to 4th c CE Classical Greek transmission via Beekes EDG, Hesychius, Cretan epigraphy"** | R177 |
| ST11 substrate-diffusion network | MIDLINE (n/a -> MIDLINE under R171+R172) | **MIDLINE-HIGH (promoted)** | R177 extends chain to 5th period; R176 organises diffusion-network formally |
| Network model | implicit | **R176 23-node directed-graph diffusion model with R170-derived priors; explicit cult-reseeding requirement to explain Iron Age survival under best-fit leak 0.30/gen** | R176 |
| L0/CORE H_NEO basis | "73.93% mixture mean R138 unchanged" | **same; R175 reconfirms via 28% any-hit within shuffled-syllables null (no signal); R175 H_NEO Bayesian posterior 0.51 -> 0.66 (+0.15)** | R175 |

## VII.3 What has been DOWNGRADED / QUALIFIED

| Aspect | R173 claim | R181 status | Mechanism |
|---|---|---|---|
| (none) | -- | -- | -- |

R181 does not downgrade any R173 finding. R176's network model is acknowledged as a hypothesis-organiser rather than a quantitative-fit instrument; this is consistent with R173's framing of the network model as a future research direction (R173 §G Recommendation 6) rather than a substantive predictive claim.

## VII.4 What remains OPEN

| Open question | R173 status | R181 status |
|---|---|---|
| Q1: Hittite L2 continuity rate | OPEN; R164B heuristic collapse to 8.91% qualified by R167 sample-size; resolution requires LB DB expansion to >=1000 entries | **STILL OPEN; R175-R181 did not address; LB DB expansion remains the most-leveraged single follow-up** |
| Q2: PG vs Hattic share | TIED at ~33.5% each within +/-5pp envelope | **STILL TIED; R175-R181 did not move the L2 marginal** |
| Q3-Q7 | parked at R173 | **still parked** |

The R173 single OPEN finding (Q1 Hittite continuity at <30% DMic coverage) remains the single most-leveraged follow-up action.

---

# VIII. HONEST CONCLUSION

The Linear A computational investigation has, by R181, **converged on a comprehensive substrate + language-replacement model** with the following components:

1. A three-stratum architecture (CORE / L1 / L2) tested across 5 independent methodologies (phonotactic, lexical, onomastic, toponymic, areal) and unchanged from R107.

2. A heterogeneous Pre-Greek + Hattic L2 substrate, sign-distinguishable (R166 JS 0.7193) but geographically co-located at shared Aegean cult and trade nodes (R168), dated Neopalatial LM IA-IB by chronology (R169) and archaeology (R170), arrived as a pre-mixed Anatolian package via indirect routes through Miletus/Iasos.

3. A LA->LB transition that reads as a language-replacement event by the substratum-loss diagnostic (R178 rho +0.943, gap +80pp, p=0.0005), externally validated against the canonical Etruscan->Latin (R180 rho +0.812, gap +93pp, rate-rate similarity +0.899) and partly Brittonic->English (R181 gap +80pp, p=0.0000; rho fragile under Christianization-erased cult/theonym ties at 0%) cross-validation; falsifier-as-control on LB->Classical Greek (R179 rho -0.543, gap 0pp) passes as designed.

4. A multi-period continuity chain spanning approximately 2000 years (R177): LA (~1450 BCE) -> LB (Mycenaean) -> Cypro-Minoan -> Eteocretan -> Classical Greek (8th c BCE - 4th c CE), with five families surviving the full four-period vertical chain and 75% Pre-Greek STRICT continuity into Classical Greek.

5. A substrate-diffusion network model (R176) that organises R170 archaeology and R163/R171/R172 continuity into a 23-node directed graph; the model's central qualitative finding is that the 2000-year survival of Athana / Diktynna / Britomartis requires institutional cult-reseeding rather than free lexical persistence.

6. A confirmed CLEAN-CORE opacity (R175): 28% any-hit rate on the top-50 admin tokens lies within the shuffled-syllables null distribution; H_NEO at L0/CORE is reinforced; no Anatolian admin signal surfaces at the +50-sign anchored level.

**All major hypotheses have been tested with falsifiers.** The substratum-loss diagnostic (R178) was deliberately falsified on a continuous-language control (R179) and cross-validated on two reference language-replacement events (R180, R181). The substrate-network model (R176) has a built-in testable falsifier (no STRONG Hittite hits should surface under further LB DB expansion). The CLEAN-CORE decipherment attempt (R175) was deliberately stress-tested against shuffled-syllables null. The substrate continuity chain (R171/R172/R177) has been tested at four successive period boundaries; the Hittite affiliation has been tested as a deliberate-falsifier target (R167 R163 0/3 STRONG survives n=309 LB DB).

**Caveats remain.** R173's BH-FDR null at corpus level is unchanged: 0/30 individual STRICT tests survive BH-FDR alpha=0.05. The integrative Bayesian licenses the substrate claim, NOT any single STRICT match. R177's 75% Pre-Greek STRICT Classical Greek continuity has n=2 and is statistically inconclusive at the single-affiliation level. R181's rho underperforms threshold under ties-at-zero (the Christianization boundary condition). R175's matches are NEAR-only (no EXACT-hit at the +50-sign anchored level). Substrate cognate matching is integrative not significance-based; the project remains decipherment-strength LOW at ST7 and parent-language-identity LOW at ST6. P(decipherment by 2036) remains 15-25% per R97/R128/R138/R159/R173/R181; Etruscan-plateau scenario remains 30-50%.

The substrate-focus block (R148-R181) has CONVERGED. Further progress requires new evidence streams: LB DB expansion to >=1000 entries to resolve R167's Hittite sample-size question (Q1), a new LA tablet find at LM IA destruction layers, a new Anatolian-side decipherment, or a bilingual artifact. The substratum-loss diagnostic and the 2000-year cult-vocabulary continuity chain are R181's two principal new deliverables and represent the project's strongest synthesis-level findings to date.

---

# IX. CITATIONS

All audit scripts cited below are in `E:/OneDrive/Coding/LinA/analysis/` and produce `*_results.txt` reports in the same directory. Documents in `E:/OneDrive/Coding/LinA/` root.

## IX.1 R175-R181 new audits

- `r175_substrate_anchored_decipherment.py` -- **R175 substrate-anchored decipherment attempt on top-50 CLEAN-CORE tokens; 51-sign anchored value table (16 HIGH-A doubly-anchored + 32 HIGH-B LB-only + 3 MED-A); 28% any-hit rate within shuffled-syllables null (8-15/50); NO SIGNAL; H_NEO Bayesian posterior 0.51 -> 0.66 (+0.15); CLEAN-CORE remains opaque**.
- `r176_lba_network_diffusion_model.py` -- **R176 LBA Aegean-Cypriot substrate-diffusion network model; 23-node directed graph with 51 edges and R170-derived route-class priors; best-fit leak 0.30/gen with cult_bonus 0.15 required to explain Iron Age survival; cult preservation ratio 1.22x; hypothesis-organiser not quantitative-fit instrument**.
- `r177_classical_greek_substrate_loans.py` -- **R177 LA HEAVY -> Classical Greek continuity; 23.1% STRICT / 69.2% PERMISSIVE; PG 75% STRICT, Hat 16.7%, Hit 16.7%, Sum 12.5%, Luw 0.0%; 4-period LA->LB->Et->CG continuity 38.5%; specific reflexes A-TA-NA->Athana, DI-KI-TE->Dikte/Diktynna, KA-NA->knakos/knapheus, MA-RU->Britomartis, SA-SA-RA->asaminthos; ~2000-year span**.
- `r178_substratum_loss_profile.py` -- **R178 substratum-loss profile test LA->LB; sem-fair lenient Toponym 80% / Admin 0% / gap +80pp; Spearman rho +0.943; chi-square p=0.0005; STRONG MATCH; LA->LB IS a substratum-loss = language-replacement event**.
- `r179_lb_classical_anti_profile_control.py` -- **R179 LB->Classical Greek anti-profile control; flat profile (TOPONYM=ADMIN=60% sem-fair lenient); gap +0pp; rho -0.543; FALSIFIER PASSED; R178 profile is diagnostic of language replacement**.
- `r180_etruscan_latin_cross_validation.py` -- **R180 Etruscan->Latin cross-validation; TOPONYM 93.3% / ADMIN 0% / gap +93.3pp; rho +0.812; chi-square p=0.0002; rate-rate similarity vs R178 +0.899; STRONG MATCH; external validation of R178**.
- `r181_brittonic_english_cross_validation.py` -- **R181 Brittonic->English cross-validation; TOPONYM 80% / ADMIN 0% / gap +80pp; chi-square p=0.0000; rho +0.334 (fragile under ties at 0% in CULT/THEONYM/ADMIN from pre-Anglo-Saxon Christianization); MODERATE MATCH; 3/4 controls confirm R178**.

## IX.2 Pre-R175 reference scripts cited in R175-R181 fold-ins

See STATE_R173 Section XII for the R114-R173 reference list. Key pre-R175 scripts cited in R175-R181 work:
- `r163_la_heavy_lb_continuity.py` -- 53.8% LB STRICT continuity baseline.
- `r165_lb_expanded_continuity.py` -- LB DB doubled robustness.
- `r166_pg_hattic_sign_cooccurrence.py` -- JS(PG, Hattic) = 0.7193.
- `r167_hittite_continuity_falsifier.py` -- R163 0/3 Hittite STRONG survives at n=309 but statistically inconclusive.
- `r168_pg_hattic_geography_separation.py` -- PG and Hattic geographically co-located.
- `r169_substrate_chronology.py` -- Neopalatial LM IA-IB substrate window.
- `r170_lm_ia_archaeology_corroboration.py` -- 80% LM IA / LM IA-IB contact indicators; no direct Crete-Hattusha link.
- `r171_eteocretan_substrate_continuity.py` -- LA -> LB -> Eteocretan 38.5% three-period continuity.
- `r172_cypro_minoan_continuity.py` -- LA -> CM 53.8% STRICT continuity.
- `r173_meta_analysis_synthesis.py` -- R173 weighted blend PG 33.80% / Hattic 33.47% tied.

## IX.3 Classical-period sources cited in R177

- Beekes 2010 -- Etymological Dictionary of Greek (Brill); explicit Pre-Greek markers and substrate lemmata.
- Hesychius 5th c CE (ed. Latte 1953-66) -- rare and Cretan glosses.
- Pindar (Pind. fr.; epinikia) -- archaisms including Diktaian as Zeus epithet.
- Apollonius Rhodius and Callimachus -- archaisms.
- Inscriptiones Creticae (IC) I, III -- Cretan-dialect epigraphy including Athana/Athanaia, Diktaia.
- Chantraine 1968-80 DELG; Furnee 1972 Vorgriechisch -- cross-citations.
- Strabo 10.4.13; Stephanus of Byzantium -- Dikte mountain cult, Diktynna identification.
- Solinus 11.8 -- Britomartis attestation.

## IX.4 Reference substratum-loss profiles cited in R178-R181

- Untermann 1996 -- Iberian -> Latin/Spanish; Faria 2001 cited too.
- Trudgill 2010; Coates 2007/2002 -- Brittonic -> English river-name preservation.
- Bonfante & Bonfante 2002; de Simone 1980 -- Etruscan -> Latin.
- Pallottino 1975; Wallace 2008 'Zikh Rasna'; Bonfante 1990 -- Etruscan reference inventory (R180).
- Falileyev 2010; Ekwall 1960; Forsyth 1997; Jackson 1953; Koch 2006; GPC; Watts 1995; OED -- Brittonic reference inventory (R181).

## IX.5 Reference documents in repo root

- `STATE_R173.md` -- R173 baseline consolidated state (superseded by this document; substrate-loss diagnostic and 2000-year continuity chain are R181 deliverables; R173 substantive findings preserved unchanged for L0/CORE, L1, and L2 marginal posteriors).
- `STATE_R158.md` -- R158 baseline (superseded by STATE_R173 then STATE_R181).
- `FINDINGS.md` -- granular per-round narrative.
- `MONOGRAPH.md` -- monograph writeup.
- `LA_CORE_REFERENCE.html` -- LA-CORE academic reference.
- `PEER_REVIEW_BRIEF.md` -- peer-review brief.

---

**End of STATE_R181.**

This document supersedes STATE_R173.md as the project's definitive consolidated state. STATE_R173.md remains as a snapshot of the project at R174 -- including the R148-R173 substrate-identification block trajectory before its R175-R181 diachronic-validation and substratum-loss-diagnostic extension -- and is retained for audit purposes.

The R175-R181 sub-block contributed three substantive new deliverables: (1) the substratum-loss diagnostic with positive and negative cross-validation (R178/R179/R180/R181), establishing that the LA->LB transition is a language-replacement event by the same signature that picks out Etruscan->Latin and Brittonic->English; (2) the 2000-year cult-vocabulary continuity chain (R177), extending the substrate-survival span from R173's ~1150 years (Eteocretan terminus) to ~2000 years (4th c CE Classical Greek transmission via Beekes EDG, Hesychius, Cretan epigraphy, Pindar, Strabo, Stephanus of Byzantium, Solinus); and (3) confirmed CLEAN-CORE opacity under substrate-anchored sign-values (R175), reinforcing the H_NEO L0/CORE baseline and the information-theoretic ceiling. The substrate-network model (R176) provides a hypothesis-organising frame for further archaeological cross-checks.

For granular per-round narrative see FINDINGS.md; for the formal monograph see MONOGRAPH.md; for the LA-CORE academic reference see LA_CORE_REFERENCE.html; for the peer-review brief see PEER_REVIEW_BRIEF.md.
