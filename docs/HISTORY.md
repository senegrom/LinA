# The front page as it stood until 23 December 2026

> **This is a record, not the current account.** It is the text of `README.md` after round R756, kept as it was, with the statements in it that have been withdrawn. What holds today is told in [`PAPER.md`](../PAPER.md); the front page is now the short [`README.md`](../README.md). Changed are only the targets of the links, which start in this folder, and the line with the author's address. Paths in code type start at the top of the repository.

What was found wrong in it, or withdrawn, by the review of 23 December 2026 (R757):

| It says | What holds |
|---|---|
| KU-RO: twelve of 21 totals agree with their lists, where 9% would by chance; 15 of 25 sections close | 13 of 23. The 9% was made of the hits themselves; if the totals are exchanged among the lists, 2% agree. By sections it is 16 of 27 |
| 4,661 undamaged items and their shares; 951 different signs and words | 3,932 and 848: words with a lost sign had been counted as undamaged, and so had numbers and signs for goods beside a break. The new shares are in the paper, section 3 |
| Outside Haghia Triada 20 documents with a word of account would be expected | 31 by the same rule, some 35 by the paper's: a word beside a break had not been seen |
| The words in the accounts lean to the names of Linear B (`FORMANT_LINK_CALIBRATED`) | Open. The count hangs on a few entries in the lists of names, and the test does not recognise names that are new to it |
| 8.7% of the word types are read | 69 of these 83 types are spellings of signs for goods. Of the other fourteen only two can be called read, KU-RO and PO-TO-KU-RO; the four that are names of places are not certain |
| Two sealing instruments: nodules with an "identity slot", roundels of Khania as "commodity labels" | What the signs on the nodules mean is not known. Of the 92 roundels of Khania with a text 25 have the sign of a vessel, eight that of a man and four that of an animal or a helmet; none has a known sign for grain, oil, wine, figs, olives or spices |
| Fisher p = 1.36e-42, "inflated → ~1e-14" | The audit (R410) put the defensible range at 1e-4 to 1e-11. The p-values that went in were rounded boundary values and not measured, and the thesis that the number served is retired as well |
| Without a bilingual a translation is "structurally impossible" | Linear B was read without one. But far more of it is left, and its language turned out to be Greek |
| "Kober-tripod (1948)" | A. Kober's "triplets" are meant, related endings of words in Linear B. In Linear A we have found none |
| 102 hands identified, 51 of them with five or more tablets | The editors told the hands apart, not this project. 34 of the 102 wrote tablets, eight of them five or more |
| R684 is the current semantic edition, and new translation work starts from it | It is of August 2026. R664 to R686 read the text as it stood before our corrections: of the 93 items that R684 lists as undamaged and not understood, 28 are not so in the corrected corpus |
| Seven independent repeats among these items (R657) | Five: one object stands twice in the digital corpus, and one of the seven is the beginning of a longer word |
| `*118` is deployed like a syllable sign (R662); the signs of Cretan Hieroglyphic show "transfer, not same-language identity" (R651) | R686 did not test the first: it took the tablets of Zakros for stone vessels, as the digital text has them. (R670 did not test vessels, for the same reason.) R651 does not tell one language from a shared script |
| The words in the accounts "do not end as Greek words do"; the endings speak against Greek | They do not end as the names in Linear B do. That speaks against Greek only if they are names |
| Sums at Haghia Triada: grain first by far, then figs, oil and wine | Vessels and people had been left out. The largest number of all, 3,000, stands beside a vessel, and people come to more than figs, oil or wine. The paper ranks no sums |
| A word stands before the goods in 109 of 110 rows | In 112 of 113: the signs for sheep, pigs and wool had not been known as such |
| 35 falsifiable predictions for future finds | Written in June 2026 on the uncorrected corpus and not kept up; at least four of them need a remark ([`START_HERE.md`](../START_HERE.md), "The predictions of June 2026") |
| All code and analysis are under the MIT License | The code is; the text of the licence is now in [`LICENSE`](../LICENSE). Our own texts, corrections and notes are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Python 3.12 or later, nothing to install, any script; seven rounds depend on the string hash | See "How to run it" on the front page. At least sixteen rounds depend on it |
| The "particularly load-bearing sources" | Twelve of them served the thesis on the language that was retired. The works that the results rest on are listed at the end of the paper. J. Younger's pages have been offline since February 2024 |

---

# Linear A — A Source-Critical Computational Study

> **The Bronze-Age script of Minoan Crete: a frozen r573 whole-corpus model followed by controlled r617–r686 external-evidence, source-alignment, and leakage-safe calibration tests and the r687–r756 reevaluation.**

![status](https://img.shields.io/badge/status-source--aligned%2C%20lexical%20claims%20firewalled-blue)
![rounds](https://img.shields.io/badge/programme-r756-blue)
![analyses](https://img.shields.io/badge/scientific%20scripts-230%2B-blue)
![paper](https://img.shields.io/badge/paper-PAPER.md-informational)
![language](https://img.shields.io/badge/language-not%20known-orange)
![coverage](https://img.shields.io/badge/word%20types-8.7%25%20read%2C%2018.0%25%20assigned%20to%20a%20class%2C%2047.8%25%20plain%20words%2C%2025.4%25%20opaque-orange)
![corpus](https://img.shields.io/badge/snapshot-1721%20records-lightgrey)
![python](https://img.shields.io/badge/python-3.12%2B-blue)

---

## TL;DR

**The accounts can be followed; most words cannot be read.** [`PAPER.md`](../PAPER.md) says on a few pages what holds today, and where each number comes from. The paragraphs below are the long form.

Linear A is the writing system of Minoan Crete (c. 1800–1450 BCE). It has been undeciphered for over a century. This project is a long-running, **numbered programme through r756**: a whole-corpus descriptive investigation through r573; controlled external-evidence, source-alignment, and robustness rounds r617–r686 over the committed 1,721-record snapshot; and the 2026 reevaluation rounds r687–r756 (`docs/REEVALUATION_2026_09.md`). Rounds r664–r686 expose and calibrate the evidence behind the rendering of the texts instead of presenting it as undifferentiated English. The project does not claim word-for-word decipherment.

1. **The accounts can be followed.** KU-RO = "total": of 21 testable totals under a list that can be added up as a whole twelve agree with its sum within one unit, where 9% would by chance; three more agree by the entries of one kind of goods (R527, R750). Commodity logograms, the order of a ledger entry (word, numbered sign, commodity, number), decimal+fractional metrology, the rigid libation-formula slot order, place names, and personnel records are all parseable. The order predicts 99.2% of held-out entries (R485/R712), but most of that is the number coming last: a rule that knows nothing else gets 91–94% (R747). Of the word types on the current corpus **8.7% are *read*** (69 of the 83 are spellings of commodity signs), **18.0% are assigned to a class** (by a compound, commodity or numbered sign in them, by a list, or by a test of their place), **47.8% are plain words** (written in signs of known sound, unread, names or not), and 25.4% are opaque (18.9 / 47.7 / 19.9 / 13.5% of the tokens). Of the 455 plain words 273 stand at least once in a counted entry, where some person, place or thing is entered; 182 never do. Until R747 they were all counted as "function-assigned" (65.8%), for their spelling alone. A function-level rendering of every inscription is in **`CORPUS_TRANSLATION.md`** (edition 4; its preface keeps the older sentences on roles and on "formula + names + numbers"). At the *sign* level the script is overwhelmingly pronounceable — READ signs carry **85.8% of sign occurrences** on the baseline (82.7% as R572 computes it on the current corpus; R742). The deeper geography is a **partition** (r526–r553): the script, entry template, orthographic convention, and metrology are **pan-Cretan** — and Phaistos's MM II tablets already carry it without the chancery (r548), though with one early archive time and place cannot be separated (r554) — while the accounting regimes are **site-local**: the operator chancery is a late Hagia Triada house practice (damage-robust, r547), Khania runs a roundel-receipt regime with no confirmed satellite, and Zakros — with Arkhanes — represents the island-default configuration (shared format, no chancery). KU-RO closes on **60%** of testable sections (15/25; one-sided damage bound 79%). The capstone "94.4% of everything written is formula + names + numbers" (r559/r572) is withdrawn as a finding: its names are the plain words, called so by their spelling (R747). Of everything written and not damaged (4,661 tokens) **35.7% are numbers, 12.1% are read, 30.7% are assigned to a class, 12.8% are plain words** (7.7% in a counted entry, 5.0% elsewhere) **and 8.7% are opaque**. More than half of the part "assigned to a class" (765 of 1,429 tokens) are six signs on sealings, KU, KA, SI, RO, ZE and \*301, whose meaning is unknown (R750). The open-and-opaque residue alone is **3.7%** (168 tokens) with the 71 words of the core that hold a lost sign set aside from it and from everything written (the reading that stands by the user's decision of 2026-12-19; R745, counted again on the current corpus by R746, post hoc), and 5.1% (239 tokens) with them counted as whole words, as the legacy reader does (R572's recipe on the current corpus's own core; R712's D6). R572's printed line, 4.72% (220 tokens), starts from the baseline's core of 228 tokens (baseline 3.99%).

2. **Which language it is, and of which family, is not known.** Earlier rounds led with a Tyrsenian-areal / Neolithic-Anatolian-substrate thesis; the audit (R410–R417) retired it, and no later round speaks for any family. A strict descriptive-vs-affiliation **firewall** is enforced: no proposed phonetic or lexical reading is taken as evidence for a family. The two affiliation negatives once cited (sound-correspondence regularity and Swadesh matches) are withdrawn as untested: neither test reliably detects Linear B's known relation to Classical Greek at its sample size (R718).

3. **The propose-and-test program found a sharp dichotomy.** *Class-level* function / metrology / sub-typing hypotheses can pass within-corpus null tests; **no specific phonetic/lexical reading of an opaque item has passed its null** (most proposals were untestable by construction, so they are unsupported rather than refuted, R688; the theonym test passes 1 of 9 known Linear B theonyms against their Classical forms, R724) (tested against Linear B, Anatolian, Semitic, Hurrian, theonyms, and operator etymologies — R508/R517/R518/R519). The retired headline statistics (`Fisher p = 1.36e-42`, `ROC AUC = 1.0`, `P(H_NEO) ≈ 98.6%`) are documented as corrected, not quietly dropped.

> **Source-status warning.** The R630/R640 independence phrasing preserved in
> the historical paragraph below is superseded by the R679 correction that
> immediately follows it.

**2026 evidence update (R617–R663).** The pinned public source adds no records but supplies six transcription and 53 metadata corrections; KN Zg 58 remains non-identifiable; KN Zg 57 yields a single-base RU–vessel lead; terminal `-JE` and the offering-formula order survive only at unnamed structural/function level; and the June SigLA Theran release creates five source conflicts. R629's text-only run provisionally labelled P12/P34 `SUPPORT`, while r630 independently anchored HT119 and pre-declared an HT27a counter-instance. R632 then applied the complete delta and the exact r563 thresholds: P12/P33/P34 are sensitivities because none of their registered triggers fired. Direct tests of 31 published hypotheses plus graded image/3D surfaces produce no lexical, phonetic, named grammatical, or affiliation promotion. R635 reconciles the remaining 18 documents of the 2026 SigLA releases and creates a standing correction queue. R636 then checks the current sources, confirms 18 exact AB21/AB22 family-level corrections across 14 documents, resolves the KH101 duplicate in favour of the populated baseline record, and records newer computational work as methodological controls only. R637 computes what the contested SigLA readings could move: numeral arithmetic is untouched by construction, the formula inventory and terminal -JE have measured zero exposure, and the one real sensitivity was HT9a's total line (SigLA SA-RO vs KU-RO, ≈1.5 closure points). R638 adjudicates it and retires it as an alignment artifact — SigLA's own sign table carries KU-RO on HT 9a inside an A-RU-KU-RO word-grouping join, SA-RO is the header on both sides, and the public drawings are visually consistent — leaving the closure instrument's word-identity flank clean. R639 shows the metrology core is correction-robust: J = ½ and the additivity-dependent ⅛ survive every contested fraction reading, singly and combined (R747: the relations behind the ⅛ are the site's own labels, so that only J is pinned), while everything beyond them stays underdetermined pending sign-level palaeography. R640 audits the independent Zolden hypothesis register — zero contradictions; its holdout onomasticon independently lands on three of our four anchors — and R641 cross-checks the SigLA dating layer: 99.3% era-level agreement, strata untouched, and Phaistos splitting 46 MM II vs 6 MM III keeps the partition-ancient conditionality intact under both floors. R642–R643 establish a raw-sign Cretan Hieroglyphic programme (literal look-alike matching shown circular; a held-out positional screen pre-registered). R644 systematizes the one reading-adjacent channel that needs no bilingual — LB name-slot homography — finding no inventory-wide personal-name enrichment but mechanically re-finding the three LB-visible anchors and adding four double-keyed anchor-candidates, all held at candidate tier. R645 runs the promotion gates: TA-NA-TI and KI-DA-RO strengthen (recurring counted-entry personal-name profiles with LB name-slot hapax twins), DA-I-PI-TA holds at Zakros, A-KA-TA downgrades to ambiguous — and the PA-I-TO control shows LA slots alone cannot separate person from place. R646 quality-types the 210-token opaque residue: 36% sits on source-contested documents and 18% on damage-bearing records, leaving a clean hard core of 93 tokens (≈1.77% of everything written) as the untouched part of that residue (the plain words were not in it: R747). R647 closes the five SigLA extraction gaps without a single new conflict, completing the reconciliation of every 2026 SigLA release document. R648–R651 tighten the Cretan Hieroglyphic identification (positional formulae cannot name operator labels; CH→LA sign overlap is transfer, not same-language identity), and R652 consolidates the correction queue and live predictions into regenerable surfaces under reports/queue/. R653 issues CORPUS_TRANSLATION.md edition 4: one adopted edition-anchored correction (HT119 67→68) plus a per-record source-trust layer (remaining correction statuses, divergence flags, plate questions, the clean-core residue hosts, and the anchor-candidates), folding the parallel r654 consensus branch's one decision into the readable flagship. R655 renders the 93-token clean core as `CLEAN_CORE.md`, that residue on one page, with the finding that it is barely lexical: 84/93 bear `*NNN` signs (a palaeography problem), not unknown words. (The plain words had been taken out beforehand, as names: R747.) R656–R663 then correct two of those descriptions and classify sign deployment: "open" meant *below r559's recurrence threshold of 3* rather than hapax (85 exact types; R657 historically found 6/7 exact and 7/7 broad support matches with global-pairing tail 45/135,135 = 1/3,003; R685 later supersedes that unconditioned null's inferential interpretation, with primary site-conditioned tail 3/15 = 0.2), and the frontier is **unvalued, not uncatalogued** — r620 already maps 48/55 sign IDs, leaving 77/84 tokens fully codepoint-mapped and seven true gaps. A held-out deployment classifier (balanced accuracy 0.918, permutation p = 0.0001) admits only `*118`, as syllabogram-control-like *deployment* rather than a sound value, and r530's logography index is restated as the band 0.486–0.525. None of the r573 headline percentages or affiliation bounds changes. See [`START_HERE.md`](../START_HERE.md) and [`STATE.md`](../STATE.md).

**R662 deployment-status correction (R686).** The R662
syllabogram-control-like description of `*118` is historical and is not a
current target-specific promotion. R686's artifact/site/support audit ends
`SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`: although its primary method
control passes, the strict 42-control support panel fails named-logogram recall
at 1/3. No sign class, value, reading, function, or translation follows.

**Source-family correction (R679).** R630's HT119 anchor came through a compiled
GORILA-errata layer, not a newly inspected independent witness. R640's
"independent Zolden" wording is also superseded: Zolden derives from SigLA,
GORILA/lineara.xyz, Younger, and related computational inputs. Its agreement is
a dependent-source computational convergence, not independent replication.
The historical independence clauses in the paragraph above must not be quoted
as current findings. See the
[`R679 source-family alignment note`](R679_SOURCE_FAMILY_ALIGNMENT.md).

**Translation-safety update (R664–R686).** R664 builds a sign/word/line critical
apparatus across the frozen baseline, the directly decoded SigLA witness, and
the older Zolden layer; it also exposes an unresolved SigLA snapshot mismatch
(claimed 802 documents/5,144 signs versus observed 772/4,942). R665 replaces
the single fluent surface with a rebuild-only semantic-frame edition: actual
diplomatic tokens, inherited functional rendering, five separate confidence
axes, and disabled lexical/attachment hypotheses. R666 promotes **no** implied
cross-line carry (entity 0/76; commodity 31/81, no better than null). R667's
masked context-role model fails its effect-size and per-class gates and
abstains on all 93 clean-core targets. R668 verifies the narrow masked-value
procedure on held-out Linear B (38/40 top-1; 38/38 among accepted predictions);
R669 then freezes it and searches 22 eligible Linear A numbered signs, yielding
**zero provisional value candidates**. None of these rounds rewrites the
canonical translation or promotes READ, gloss, grammar, or language identity.
R670 supplies a final domain check: a sign-blind topology control works inside
held-out clay sites, but fails when frozen and transferred to vessels or
sealings; the published aggregate CH→LA pair statistic cannot receive the
stronger degree/material/object test because the committed table lacks pair
identities and domain metadata. Cross-script structural transfer therefore
remains unidentified.

R674–R678 then audit and rebuild the historical v2 interface rather than adding readings.
R674 finds **849** legacy lines with non-`NONE` lexical semantics but **zero**
machine-verifiable typed lexical references. R675 resolves R664's frozen
snapshot warning as `HISTORICAL_SNAPSHOT_SUPERSEDED`: the tracked witness is a
fully traversed 772-document/4,942-attestation snapshot, while the historical
802/5,144 snapshot is absent; only the aggregate +30/+202 difference is known,
so an exact document/attestation diff is unavailable. R676 separates sign-content
agreement (**139 HIGH / 1,124 MEDIUM / 2,650 LOW**) from the then-named
line-local placement construct; **80** formerly HIGH combined labels have exact
sign content but non-invariant encoded lineation. R677's 781 comparable slots yield **611 exact, 13
boundary, and 157 substitution** outcomes (token agreement 0.799; artefact
agreement 0.793; bootstrap interval 0.751–0.832), so the strong invariance gate
fails and the 157 cases form a review queue only. R678 publishes the
evidence-first v2 frame with six separate axes, including the now-legacy R678
`physical_line_placement` construct at **343 HIGH / 829 MEDIUM / 2,741 NONE**, and clears all 849 unsupported
lexical fields. There are no promotions and no canonical rewrite.

R679–R686 tighten and calibrate that interface without adding readings. R679 establishes
that the aligned computational layers are dependent, replaces direct-physical
language with **encoded ordinal lineation**, and recommends 151 legacy
HIGH→strict MEDIUM construct/evidence-gate migrations; its strict counts are
**192 HIGH / 980 MEDIUM / 2,741 NONE**. R680 links 897 display labels on 849
lines to typed diplomatic spans without creating lexical evidence. R681 makes
that stricter lineation construct active in semantic-frame v3, preserves the
R678 field only as provenance, and attaches the 157 alignment cases as
transcription/apparatus review only. R682 adds 29 typed onomastic references on
19 exact token spans under R644's screen, which detected no inventory-wide
enrichment. It makes zero new person/place resolutions: the five R645 dossiers
and four optional bundles remain review-only/unresolved, while registered
anchors retain only their upstream status. Lexical semantics remain NONE on all
3,913 lines; 610 inherited line hypotheses plus four optional root bundles make
614 total, with zero enabled.

R683 is a **standalone calibration report**, not a semantic-frame overlay. Its
100,000 orthography-preserving permutations find 13 total homographs against a
null mean of 2.438690 (`p = 0.000019999800`), which calibrates the conventional
label map but is not semantic evidence. Name-slot selectivity is not robust:
union `p = 0.115698843012`, both-digitization `p = 0.141268587314`; the
digitization-1/2 split (`0.009059909401` / `0.695043049570`) is explicitly a
non-robust sensitivity. The 12 exact-name references occupy 11 physical
artifacts and **0 of 6** types have cross-site validation. No reading, entity
class, sign value, translation, hypothesis, or affiliation is promoted. See
the [`R683 calibration note`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md)
and closed [`R683 report schema`](schemas/r683_onomastic_selectivity_calibration.schema.json).

R684 is the **current semantic edition and translation-facing interface**. It
overlays directly on R682, attaches typed evidence and next-evidence blockers
to all 93 clean-frontier occurrences, and preserves every target as
`OPAQUE`/`ABSTAIN` with no semantic mutation. R683 remains a standalone
orthographic companion, not an intermediate edition. See the
[`R684 interface note`](R684_TYPED_OPAQUE_FRONTIER.md) and closed
[`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json).

R685 is a **standalone site-conditioned calibration companion**, not an edition. It retains
R657's `45/135135 = 1/3003` as historical global-pairing arithmetic but
supersedes that null's inferential interpretation because it did not preserve
site/support dependence. The post-discovery primary exact-site-pair-stratum
tail is **3/15 = 0.2** for exact, broad, and joint thresholds. Named
sensitivities are **9/1575 = 1/175**, **15/1575 = 1/105**, and
**15/105 = 1/7**; they are reported separately, never minimized or combined.
The status is
`SITE_CONDITIONED_ASSOCIATION_NOT_DETECTED_POST_DISCOVERY_NO_PROMOTION`.
P38 remains live, unchanged, and unevaluated. See the
[`R685 calibration note`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md)
and closed
[`R685 report schema`](schemas/r685_site_conditioned_support_recalibration.schema.json).

R686 is the **latest standalone post-discovery deployment-transport audit**,
not an edition. Its primary method control passes (minimum balanced accuracy
**0.887804878049**; **0/100000** joint label permutations; add-one
**p = 0.000009999900**; Wilson upper **0.000038413113**), but that is a method
control rather than a target-specific p-value. The strict non-HT
Tablet-versus-non-Tablet panel has **42 controls = 39 syllabograms + 3 named
logograms** and fails named-logogram recall at **1/3**. The controlling status
is therefore `SITE_OR_SUPPORT_SENSITIVE_DEPLOYMENT_ABSTAIN`: R662's historical
syllabogram-control-like deployment description for `*118` is not robustly
promoted/current. No sign class, value, reading, function, or translation is
promoted, and the five linked R684 frontier references remain
`OPAQUE`/`ABSTAIN`. See the
[`R686 audit note`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md) and closed
[`R686 report schema`](schemas/r686_artifact_site_deployment_transport.schema.json).

For current translation work, start with
[`docs/R684_TYPED_OPAQUE_FRONTIER.md`](R684_TYPED_OPAQUE_FRONTIER.md)
with its closed
[`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json),
overlaying R682 and inheriting the R681 v3 base documented in
[`docs/SEMANTIC_FRAME_EDITION_V3.md`](SEMANTIC_FRAME_EDITION_V3.md),
using the r664–r684 apparatus; treat `CORPUS_TRANSLATION.md` as the legacy whole-corpus
functional rendering, not a diplomatic or lexical edition.
R683 is the standalone orthographic companion; R685 is the standalone
site-conditioned companion; R686 is the latest standalone post-discovery
deployment-transport audit. None adds edition fields or supersedes R684.

This was framed as an **extraordinary claim** in earlier drafts — and the project's own red-team subsequently retired the extraordinary part. What survives is an ordinary but solid result: a structural model of Bronze-Age administrative practice, with the language itself still mostly locked. For the current state see **`PAPER.md`** (short), **`STATE.md`**, and **`FINDINGS.md`**.

---

## Quick Start (2026 reader)

This README leads with the current converged state. The round-by-round history is **not** reproduced here — it lives in the git log and in `PAPER_admin_system.md`'s per-round citations.

**Current model (after the audit R410–R417, read again in December 2026).** **The accounts can be followed; most words cannot be read.** What can be followed is their form and their arithmetic — entry templates (`PN < CLASSIFIER < COMMODITY < NUMERAL`), decimal+fractional metrology, the written sums of the commodities (at Haghia Triada grain first by far, then figs, oil and wine, then olives, aromatics and animals; they add numbers that count different things and rank no amounts, R747; textile open), two distinct sealing instruments (HT nodules carrying a single sign in an identity slot; Khania roundels labelling commodities), and a ~5-operator chancery (KU-RO / PO-TO-KU-RO / KI-RO / SA-RA2 / A-DU) — the chancery being a **Hagia Triada house practice** (r529/r533) riding on **pan-Cretan metrology** (r541), with Zakros a wine-led **third regime** under the corrected data gate (r534). Most words cannot be read: 8.7% of word types are **read**, 18.0% are assigned to a class, 47.8% are plain words (signs of known sound, unread, names or not), and 25.4% are **opaque** (current corpus, R712 and R747; the sign level: READ signs carry 85.8% of sign occurrences on the baseline, 82.7% as computed on the current corpus (R742) — the script is pronounceable, the words' *values* mostly aren't). Which language this is, and of which family, is **not known**; the earlier three-stratum / `P(H_NEO)` framings were retired by the R410–R417 self-audit. A strict **descriptive-vs-affiliation firewall** now holds: no proposed reading is taken as evidence for a family, and no specific phonetic/lexical reading tested has passed its within-corpus null, most of them untestable by construction (R508/R517/R518/R519, R688).

**Calibration anchor.** **Kober-tripod (1948), not Ventris–Chadwick (1952)** — a partial sign grid and a structural/administrative skeleton, not decipherment-strength lexical reading. Without a bilingual anchor, that ceiling is structural.

**Where to start as a new reader.**

| Read | For |
|---|---|
| [`PAPER.md`](../PAPER.md) | **The short paper: what holds today**, with the source of every number |
| [`START_HERE.md`](../START_HERE.md) | Operational repository map, maintained commands, and r617–r686 outputs |
| [`docs/R684_TYPED_OPAQUE_FRONTIER.md`](R684_TYPED_OPAQUE_FRONTIER.md) | Current semantic edition/interface: typed evidence and blockers for all 93 clean-frontier occurrences |
| [`docs/schemas/r684_semantic_frame_v3_frontier.schema.json`](schemas/r684_semantic_frame_v3_frontier.schema.json) | Closed machine contract for the current R684 interface |
| [`docs/R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md) | Latest standalone post-discovery deployment-transport audit; strict support-panel failure and abstention |
| [`docs/schemas/r686_artifact_site_deployment_transport.schema.json`](schemas/r686_artifact_site_deployment_transport.schema.json) | Closed machine contract for the R686 report, not an edition schema |
| [`docs/R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md) | Standalone site-conditioned calibration companion; primary tail 3/15 = 0.2, no promotion |
| [`docs/schemas/r685_site_conditioned_support_recalibration.schema.json`](schemas/r685_site_conditioned_support_recalibration.schema.json) | Closed machine contract for the R685 report, not an edition schema |
| [`docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md) | Standalone orthography-preserving calibration companion; no semantic-frame overlay or promotion |
| [`docs/schemas/r683_onomastic_selectivity_calibration.schema.json`](schemas/r683_onomastic_selectivity_calibration.schema.json) | Closed machine contract for the R683 report, not an edition schema |
| [`docs/R682_TYPED_ONOMASTIC_EVIDENCE.md`](R682_TYPED_ONOMASTIC_EVIDENCE.md) | Reversible typed onomastic predecessor inherited by R684 |
| [`docs/schemas/r682_semantic_frame_v3_onomastic.schema.json`](schemas/r682_semantic_frame_v3_onomastic.schema.json) | Closed machine contract for the R682 predecessor overlay |
| [`docs/SEMANTIC_FRAME_EDITION_V3.md`](SEMANTIC_FRAME_EDITION_V3.md) | Current evidence-first base interface: separate axes, diplomatic text, and disabled hypotheses |
| [`docs/R679_SOURCE_FAMILY_ALIGNMENT.md`](R679_SOURCE_FAMILY_ALIGNMENT.md) | Detailed source ancestry, dependence diagnostic, review queue, and lineation claim ceiling |
| [`docs/TRANSLATION_STATUS.md`](TRANSLATION_STATUS.md) | Current source alignment, scope tests, masked controls, and claim firewall |
| [`CLEAN_CORE.md`](../CLEAN_CORE.md) | The 93 clean tokens of the opaque residue on one page (r655; recurrence and sign-catalogue descriptions corrected by r656–r663) |
| [`CLEAN_CORE_RECURRENCE.md`](../CLEAN_CORE_RECURRENCE.md) | The corrected frontier: 85 exact types, seven support-stable independent repeats (r656/r657) |
| [`SIGN_PRIORITY.md`](../SIGN_PRIORITY.md) | Priority numbered signs — mapped-but-unvalued, ranked by deployment burden (r658/r659/r661) |
| [`STAR118_DOSSIER.md`](../STAR118_DOSSIER.md) | The `*118` dual-deployment dossier: classified by deployment, not by value (r662/r663) |
| [`STATE.md`](../STATE.md) | **Definitive current-state doc**, the canonical scientific entry point |
| [`PAPER_admin_system.md`](../PAPER_admin_system.md) | The long paper of June 2026, with its corrections beside the text; the record of the rounds, not the current account |
| [`FINDINGS.md`](../FINDINGS.md) | Current findings ledger |
| [`CORPUS_TRANSLATION.md`](../CORPUS_TRANSLATION.md) | Legacy function-level rendering of all 1,721 records; consult R664–R686 before reuse |

**Honest framing.** The project delivers accounts that can be followed (how an entry is built, what is counted where a known sign says so, where a total stands and whether it agrees), a coverage scorecard graded READ / FUNCTION-ASSIGNED / OPAQUE, and a pre-registered predictions ledger for future finds (`analysis/r563_predictions_ledger_results.txt`, the post-audit successor to an earlier falsifier statement several of whose criteria actually *fired* — the audit retired the affiliation headline and the inflated `Fisher p = 1.36e-42` / `ROC AUC = 1.0` statistics), all reproducible from the scripts. It does **not** deliver decipherment-strength reading in the Ventris–Chadwick sense.

---

## The Bottom Line

**The accounts can be followed; most words cannot be read.** What can be followed: two sealing instruments (HT-nodule identity slot / Khania-roundel commodity label), two fixed orders (the libation pericope, and the ledger entry's word, numbered sign, commodity and number, most of whose 99.2% is the number coming last), a closed ~5-operator chancery whose arithmetic (KU-RO = total) closes on 60% of testable sections (one-sided bound 79%), a record of commodities in which grain has the largest sums at Haghia Triada, and an additive metrology — split into a **pan-Cretan layer that travels with the script** and **site-local accounting regimes**, with Phaistos's MM II tablets already on the shared platform. On the current corpus **8.7% of word types are read, 18.0% assigned to a class, 47.8% plain words (unread, names or not), 25.4% opaque** (tokens 18.9 / 47.7 / 19.9 / 13.5; R747); read signs carry **85.8% of sign occurrences** on the baseline (82.7% computed on the current corpus). Of everything written and not damaged 35.7% are numbers, 12.1% read, 30.7% assigned to a class, 12.8% plain words and 8.7% opaque; the open-and-opaque residue is 3.7% with the 71 words that hold a lost sign set aside from it and from everything written (the reading that stands by the user's decision of 2026-12-19; R745), 5.1% with them counted as whole words, as the legacy reader does (R742; 4.72% by R572's printed line, from the baseline's core; both shares counted again on the current corpus by R746, post hoc). Which *language* the script encodes, and of which family, is not known. See `PAPER.md` / `STATE.md`.

---

## Quick Navigation

| What you want | Where to go |
|---|---|
| **Operational map and latest evidence rounds** | [`START_HERE.md`](../START_HERE.md); the 2026 reevaluation rounds r687–r756 are in [`docs/REEVALUATION_2026_09.md`](REEVALUATION_2026_09.md) |
| **Read the paper** (short: what holds today) | [`PAPER.md`](../PAPER.md) |
| The long paper of June 2026 (corrections beside its text) | [`PAPER_admin_system.md`](../PAPER_admin_system.md) |
| **Latest deployment-transport audit / current semantic interface** | Latest standalone deployment-transport audit: [`R686 artifact/site deployment transport`](R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md), validated by its [`report schema`](schemas/r686_artifact_site_deployment_transport.schema.json). Current semantic edition/interface: [`R684 typed opaque frontier`](R684_TYPED_OPAQUE_FRONTIER.md), validated by the [`R684 schema`](schemas/r684_semantic_frame_v3_frontier.schema.json). [`R683`](R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md) is the orthographic companion and [`R685`](R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md) the site-conditioned companion. |
| **Legacy function-level rendering of every inscription** | [`CORPUS_TRANSLATION.md`](../CORPUS_TRANSLATION.md) |
| **5-minute version** | [`ABSTRACT.md`](../ABSTRACT.md) |
| **Calibrated findings** (with confidence levels) | [`FINDINGS.md`](../FINDINGS.md) |
| **Sign inventory & syllabary tables** | [`sign-inventory.md`](../sign-inventory.md) |
| **The pre-registered predictions ledger** (35 falsifiable predictions for future finds) | [`analysis/r563_predictions_ledger_results.txt`](../analysis/r563_predictions_ledger_results.txt) |
| **Bibliography** | [`bibliography.md`](../bibliography.md) · [`bibliography_complete.md`](../bibliography_complete.md) |

---

## What we did

| Dimension | Scale |
|---|---|
| **Corpus** | 1,721 records (GORILA via lineara.xyz, corrected: `data/corpus_current/`); 951 different signs and words, 2,995 in all, not counting numbers and what is damaged; 683 of the 951 occur once |
| **Sites** | 57 find places with a text — Haghia Triada (two thirds of the signs and words), Khania, Zakros, Phaistos, and many smaller ones, most of them on Crete |
| **Scribes** | 102 hands identified (51 with 5+ tablets) |
| **Rounds** | Numbered programme through r756: scientific work r1–r573 and r617–r756 (with gaps); r574–r616 were maintenance-only |
| **Analysis code** | standard-library Python 3 only; numbered self-contained scripts and sibling results in [`analysis/`](../analysis/), with historical paths frozen |
| **Method** | mandatory within-corpus null tests + held-out validation; no third-party numerics; no phonetic decipherment beyond standard readings |
| **Coverage grading** | every word-type graded READ / FUNCTION-ASSIGNED / OPAQUE (coverage v3); since R747 the plain words, which were FUNCTION for their spelling, are told apart |

---

## Top findings

The surviving, correct-now findings at their proper confidence (calibrated ledger: [`FINDINGS.md`](../FINDINGS.md)):

| # | Finding | Confidence |
|---|---------|------------|
| 1 | **KU-RO = "total"** — arithmetic, language-independent; 15 of 25 testable sections close (60%), 40% exactly | Robust |
| 2 | **Order of a ledger entry**: word < numbered sign < commodity < number — C = 0.992, 99.2% of held-out entries. "The number comes last" alone gives 91–94%; without the number C is 0.94–0.95 on 124–165 pairs (word before commodity in 82 of 86 by R478's rule, and by a plainer one in 109 of 110 rows of tablets, outside Haghia Triada in all 36: R750), and numbered sign before commodity rests on 14 pairs against 3 (R747) | Robust; mostly the number |
| 3 | **Two sealing instruments** — HT-nodule identity-slot tags (KU, KA, RO, ZE and SI read as category or office tags, R567, R572; they do not name the owner of the seal, and whom or what they name is open, R749) / Khania-roundel commodity labels (quantity off-text) | Robust as instruments |
| 4 | **Pan-Cretan / site-local partition** — script, template, orthography, metrology pan-Cretan; the chancery a Hagia Triada house practice (damage-matched 20 expected vs 2 found outside HT) | Robust |
| 5 | **Coverage** (current corpus) — 8.7% of types read / 18.0% assigned to a class / 47.8% plain words, unread, names or not / 25.4% opaque (R747); open-and-opaque residue 3.7% with the words with a lost sign set aside from it and from everything written (the reading that stands: the user's decision of 2026-12-19, R745; counted again on the current corpus by R746), 5.1% with them counted as whole words, 4.72% as R572 prints it from the baseline's core | Counts; the residue turns on the notation (R745) |
| 6 | **A shared administrative tradition** — Linear B keeps 11 of 16 features of Linear A's accounts (R481), and Cretan Hieroglyphic, in use beside Linear A, lays out its entries in a very similar way. That the ledger was invented in Linear A is not shown (R747) | Compared by hand from handbooks, not counted |
| 7 | **Propose-and-test dichotomy** — class/function hypotheses can pass a within-corpus null; no specific phonetic/lexical reading has passed one (most untestable by construction, R688) | Robust |
| 8 | **KU-RO closure rate** — 60% (15/25; baseline 61.5%), one-sided bound 79%; direction secure, rate imprecise | Fragile |
| 9 | **Language and family** — not known. The words in the accounts do not end as Greek words do (R690, R706); nothing here speaks for any family | Open |
| 10 | **Corrected / retired** — Fisher p=1.36e-42 (→ ~1e-14), AUC=1.0 (retired), KU-NI-SU="Knossos" (a grain or a recipient: open), P(H_NEO)≈98.6% (retired) | — |

---

## What this isn't

In the interest of intellectual honesty, here is what this project does **not** claim:

1. **It is not a decipherment.** Without a bilingual, word-for-word translation is structurally impossible. The accounts can be followed, but most of their words cannot be read; of the ritual texts only the skeleton is known.

2. **Most words are unread.** 18.9% of lexical tokens (8.7% of word types) are read, most of them commodity signs. 47.7% belong to an assigned class. 19.9% are plain words, written in signs of known sound: the project used to call them all names, for their spelling alone (R747). Where such a word stands in a counted entry, as 12.0% of the tokens do, something is entered there; whether it is a person, a place or a thing is not shown.

3. **It names no language and no family.** The endings speak against Greek (R690, R706), and nothing here speaks for any other. No proposed reading is taken as evidence. The sound-correspondence and Swadesh negatives are withdrawn as untested (R718): run on Linear B against Classical Greek, a known relationship, those tests detect it in 29–65 % of draws. Davis 2024's syllabotactic case that Cretan Hieroglyphic and Linear A share a language was tested against known answers (R727): Greek in Linear B reaches his "same language" bar against Linear A in 20–36% of 60-pair samples and his CH→LA score sits above 93–98% of them, so the registered control does not decide.

4. **No specific phonetic/lexical reading of an opaque item has passed a within-corpus null** (Linear B, Anatolian, Semitic, Hurrian, theonyms, operator etymologies — including KU-RO ~ Semitic "all" and JA-SA-SA-RA-ME = Asherah). Most could not have passed by construction, so they are unsupported rather than refuted (R688). The theonym test also fails its positive control: it passes 1 of 9 known Linear B theonyms against their Classical forms (R724).

5. **The fragile headlines must not be hardened:** the KU-RO closure *rate* (60%, one-sided bound 79%), commodity-basket modularity (Q = 0.15, FRAGILE / WIDE; baseline 0.21 [0.04–0.47]), and the libation order-consistency C = 1.0 (small-N).

6. **Retired statistics** (documented as corrected, not quietly dropped): the 16-event Fisher p = 1.36e-42 (inflated → ~1e-14), ROC AUC = 1.0 (small-N artifact), the R403 Theran Jaccard, KU-NI-SU = "Knossos", *301 = JO, and the pre-audit P(H_NEO) ≈ 98.6% / Tyrsenian framing.

The successor to the earlier falsifier statement is the pre-registered **predictions ledger** ([`analysis/r563_predictions_ledger_results.txt`](../analysis/r563_predictions_ledger_results.txt)) — 35 falsifiable predictions for future finds.

---

## Reproducibility

The analysis rounds use **standard-library Python 3 only** (Python 3.12+), with no network access. Their random draws are seeded, and seven rounds (R692–R706) also need `PYTHONHASHSEED` pinned to reproduce exactly (R709). The sign reader in `tools/signreader/` is the exception: it needs PyTorch. Every quantitative claim traces to a committed script under `analysis/`, each of which writes its stdout to a sibling `*_results.txt`. To reproduce:

```bash
git clone https://github.com/senegrom/LinA.git
cd LinA
# Python 3.12+; nothing to install (standard library only)
python analysis/<round-script>.py     # any analysis/rNNN_*.py — prints and writes *_results.txt
```

The committed corpus snapshot is in `data/lineara.xyz/inscriptions.json` (1,721 database records, JSON) and `data/linear_a_corpus.tsv` (compact TSV). No API calls, no network dependencies — everything is local and deterministic. The test suite runs with `python -m unittest discover -s tests`. On 2026-12-22 it has 1,516 tests; the full run on Windows passes with 38 skips, or 5 with the local research inputs. The last run on a fresh checkout is the one that GitHub made of c8de4ed on 2026-12-22 (Linux): 1,428 tests, 34 skips. The pre-registered predictions ledger is `analysis/r563_predictions_ledger_results.txt`.

---

## Repository structure

```
LinA/
├── README.md                          ← project overview
├── START_HERE.md                     ← operational map and maintained commands
├── STATE.md                          ← authoritative current scientific state
├── PAPER.md                           ← the short paper: what holds today
├── PAPER_admin_system.md              ← the long paper of June 2026, with its corrections
├── ABSTRACT.md                        ← 5-minute briefing (corrected)
├── FINDINGS.md                        ← calibrated findings ledger
├── CORPUS_TRANSLATION.md              ← legacy function-level rendering of all 1,721 records
├── docs/SEMANTIC_FRAME_EDITION_V3.md  ← reversible R681 base contract
├── docs/R682_TYPED_ONOMASTIC_EVIDENCE.md ← R684's typed onomastic predecessor
├── docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md ← standalone orthographic companion
├── docs/R684_TYPED_OPAQUE_FRONTIER.md ← current semantic edition/interface
├── docs/R685_SITE_CONDITIONED_SUPPORT_RECALIBRATION.md ← standalone site-conditioned companion
├── docs/R686_ARTIFACT_SITE_DEPLOYMENT_TRANSPORT.md ← latest standalone deployment-transport audit
├── linear-a-compendium.md             ← background: discovery, script, language
├── sign-inventory.md                  ← syllabary tables, logograms, fractions
├── bibliography.md                    ← scholarly references
├── bibliography_complete.md           ← full external academic bibliography
├── docs/                              ← provenance, governance, and research roadmap
├── tools/                             ← maintained corpus/audit/export utilities
├── tests/                             ← standard-library regression suite
├── .github/workflows/                 ← direct-master audit and research automation
│
├── analysis/                          ← numbered scientific scripts + sibling results
│   ├── rNNN_*.py                      ← one self-contained script per round, each with a sibling *_results.txt
│   ├── r563_predictions_ledger_results.txt  ← 35 pre-registered predictions for future finds
│   ├── r617_* … r686_*                ← external-evidence/follow-up programme and saved outputs (with gaps)
│   ├── r687_* … r756_*                ← 2026 reevaluation rounds and saved outputs (r722 unused)
│   └── *_results.txt                  ← machine-readable outputs
│
└── data/
    ├── lineara.xyz/inscriptions.json  ← committed 1,721-record baseline snapshot
    ├── lineara2-inscriptions/         ← secondary cross-validation source
    ├── intake/                        ← quarantined external-evidence inputs
    ├── provenance/                    ← source and artefact crosswalk ledgers
    ├── allographs/                    ← sign/codepoint and manual-observation layers
    ├── linear_a_corpus.tsv            ← compact TSV export
    └── sigla/                         ← sign-shape databases
```

---

## How the rounds played out

The programme ran through an early **affiliation-localization** era, the **R410–R417 critical self-audit**, and the post-audit **descriptive reconstruction** that is its actual result. R617–R663 froze that model and tested revised public data, named hypotheses, source robustness, and sign deployment without reopening unconstrained cognate search. R664–R686 add a source-critical apparatus, evidence-first semantic-frame editions, explicit scope tests, calibrated masked controls, a cross-material/cross-script robustness gate, dependent-source calibration, typed display/onomastic/frontier provenance, standalone orthographic and site-conditioned calibrations, and an artifact/site/support deployment-transport audit. Those rounds improve traceability and falsification while making zero new lexical, phonetic, grammatical, functional, or affiliation promotions. The 2026 reevaluation, R687–R756, then reassessed the programme from the ground up. It tested the syllabary scaffold against Linear A's own alternations (R687), found the negative reading batteries without power at two syllables (R688), calibrated the onomastic bridge to Linear B names (R704; its p-values were too small: by R748 the largest is 0.025 on the baseline, where R704's rule then gives INDETERMINATE, and 0.009 on the current corpus, where FORMANT_LINK_CALIBRATED stands; the common words of 92 other languages do not lean to those names, but Greek did not behave as expected, and wrong spellings work towards that verdict), built a current corpus with every adopted correction (R710), re-ran the verdicts and the synopsis on it (R711, R712; R745 reads the synopsis's claims again on computed quantities, in a registered design), and positive-controlled earlier negatives (R718, R723, R724). R747 asked what the headline claims rest on, and withdrew fifteen sentences. R749 joined the signs on the nodules with their seals: the signs do not name the seals' owners. R750 wrote the short paper ([`PAPER.md`](../PAPER.md)) and carried out the user's decisions of 2026-12-22 on this page. R751, registered, asked whether Linear A's words stand in Linear B more often than their own common syllables would give: eleven do, five are expected, and by its rule that is not enough (p = 0.016 against a line of 0.01). R752 measured three ways to the signs without a sound; with the few texts there are none of them leads to one. R753, registered, looked for totals without the word KU-RO: one number of 44 is the sum of its list, where chance gives 0.6. R754 held the names of the vessels on HT 31, the best known argument for Semitic words, against dictionaries: four of the five fit an Akkadian name of a vessel, where other words of Linear A give 1.5, but a hundred other Akkadian nouns fit 3.6 of them as well. R755: where no sign says what a number counts, a fraction still makes it probable that something was measured; 199 of the 886 rows without a sign have one, though up to a fifth of these, or more, could still be counted things. R756 is an observation on the fraction signs B, K and L2 at Khania, where some amounts may go by the count that stands before them; it does not test their values. Its rounds are documented in [`docs/REEVALUATION_2026_09.md`](REEVALUATION_2026_09.md). See [`STATE.md`](../STATE.md).

---

## Citations and credits

This project synthesises ~50 scholarly references; full bibliography in [`bibliography.md`](../bibliography.md) and [`bibliography_complete.md`](../bibliography_complete.md). Particularly load-bearing sources:

**Linear A epigraphy and corpus**
- *GORILA* (Godart & Olivier 1976–1985) — corpus authority
- Younger, J. (continuously updated) — *Linear A Texts in Phonetic Transcription* — http://people.ku.edu/~jyounger/LinearA/
- Salgarella, E. (2020) — *Aegean Linear Script(s)* — Linear A → Linear B sign descent
- Davis, B. (2014) — syllabotactic statistical analysis
- Packard, D. W. (1974) — statistical tests of the Linear B sound values on Linear A, and of the words shared with Knossos
- Steele, P. M. & Meißner, T. (2017) — the arguments for those sound values
- lineara.xyz (the Linear A Explorer, github.com/mwenge/lineara.xyz; its text goes back to G. Douros's table of GORILA's inscriptions) — the digital corpus this project uses

**Tyrsenian comparison**
- Beekes, R. (2010) — *Etymological Dictionary of Greek* — Pre-Greek substrate
- Steinbauer, D. (1999) — Etruscan grammar
- Rix, H. (1991) — *Etruskische Texte* — ET corpus

**Cretan archaeology and aDNA**
- Hofmanová, Z. et al. (2016) — Anatolian-Neolithic farmer ancestry
- Lazaridis, I. et al. (2017, 2022) — Aegean genetic continuity
- Mathieson, I. et al. (2018) — Steppe-vs-Anatolian-Neolithic
- Tomkins, P. (2008, 2014) — Cretan EN-LM cultural continuity
- Broodbank, C. (2000, 2013) — Aegean prehistory

**Substrate linguistics**
- Beekes, R. (2014) — Pre-Greek substrate
- Soysal, O. (2004) — Pre-Hattic
- Krahe, H. (1964) — Old European hydronymy
- Vennemann, T. (2003) — Vasconic-Atlantic substrate

**Methodology**
- Ringe, D. (1996) and Bomhard, A. (2008) — comparative-method regularity standards
- Swadesh, M. (1955) — basic vocabulary lists
- Benjamini & Hochberg (1995) — BH-FDR multiple-testing correction
- Kullback-Leibler, Jensen-Shannon, gzip-NCD — distribution-divergence metrics

If you use this work, please cite the short paper:
```
Heise, G. (2026). Linear A: what holds today.
Working paper, github.com/senegrom/LinA, PAPER.md.
```

---

## License and contact

**License**: All code and analysis in this repository is released under the **MIT License**. The Linear A corpus (`data/lineara.xyz/`) is sourced from the public Lineara.xyz database; all third-party data retains its original licensing.

**Contact**: Issues, corrections, and counter-evidence are welcomed via [GitHub Issues](https://github.com/senegrom/LinA/issues). The project is **adversarial-friendly**: if you can falsify a claim, please try.

**Author**: as on the [front page](../README.md).

---

> *"The accounts can be followed; most words cannot be read."* — the headline since 2026-12-22

> *"Of everything written and not damaged 35.7% are numbers, 12.1% are read, 30.7% are assigned to a class, 12.8% are plain words and 8.7% are opaque."* — R747, in place of the former capstone ("94.4% is formula, names and numbers"), which called the plain words names by a rule of spelling. *(The open-and-opaque part, R712, R742, R745 and R746: 3.7% is the residue with the 71 words that hold a lost sign set aside from it and from everything written, the reading that stands by the user's decision of 2026-12-19; with them counted as whole words, as the legacy reader does, R572's recipe on the current corpus's own core gives 5.1%; R572's printed line, 4.72%, starts from the baseline's core of 228 tokens.)*

> *"Which language this is remains unknown."* — `PAPER.md`
