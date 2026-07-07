# Linear A — A Computational Decipherment Project

> **The Bronze-Age script of Minoan Crete, attacked with 500+ rounds of deterministic Python analysis, formal Bayesian inference, and repeated adversarial self-audit.**

![status](https://img.shields.io/badge/status-function%20recovered%2C%20language%20mostly%20not-brightgreen)
![rounds](https://img.shields.io/badge/rounds-573%2B-blue)
![analyses](https://img.shields.io/badge/analyses-200%2B-blue)
![dashboard](https://img.shields.io/badge/dashboard-v3%20available-success)
![paper](https://img.shields.io/badge/paper-PAPER__admin__system-informational)
![affiliation](https://img.shields.io/badge/affiliation-~16%25%20%5B0.05--0.30%5D%20prior--dominated-orange)
![coverage](https://img.shields.io/badge/types-74.8%25%20function--assigned%2C%206.5%25%20read-orange)
![corpus](https://img.shields.io/badge/corpus-1721%20inscriptions-lightgrey)
![python](https://img.shields.io/badge/python-3.14-blue)

---

## TL;DR

Linear A is the writing system of Minoan Crete (c. 1800–1450 BCE). It has been undeciphered for over a century. This project is a long-running, **573-round, 200+ analysis** computational investigation of the entire 1,721-inscription corpus. The converged headline is **"function recovered, language mostly not."** It does not claim to "solve" Linear A in the sense of word-for-word translation — that requires a bilingual inscription, which does not exist. What it does claim, after the **R410–R417 critical self-audit** corrected several earlier overstatements:

1. **The administrative *function* is substantially recovered.** KU-RO = "total" verifies arithmetically across the corpus (p ≈ 0.001). Commodity logograms, the `PN < CLASSIFIER < COMMODITY < NUMERAL` entry template (held-out accuracy 99.3%, R485), decimal+fractional metrology, the rigid libation-formula slot order, place names, and personnel records are all parseable. About **74.8% of word-types can be assigned a function or class**, 6.5% are securely *read*, and 18.7% remain opaque (coverage v3, r572; **token-level opacity 16.0%** after the final-target assault validated the sealing category-tags KU/KA/RO/ZE/SI and classed the *309/*815 families; no method can exceed 84.5% of types / 94.0% of tokens on this corpus). A full function-level rendering of every inscription is in **`CORPUS_TRANSLATION.md`**. At the *sign* level the script is overwhelmingly pronounceable — READ signs carry **85.8% of sign occurrences**. The deeper geography is a **partition** (r526–r553): the script, entry template, orthographic convention, and metrology are **pan-Cretan** — and, conditional on Phaistos's MM II dating, that shared platform is *centuries older* than the LM IB archives (r548) — while the accounting regimes are **site-local**: the operator chancery is a late Hagia Triada house practice (damage-robust, r547), Khania runs a roundel-receipt regime with no confirmed satellite, and Zakros — with Arkhanes — represents the island-default configuration (shared format, no chancery). KU-RO closure is bounded **[61.5%, 80%]** with one-sided damage bias. The capstone bound (r559): **95.5% of everything written is formula + names + numbers** — the open-and-opaque residue where new linguistic content could hide is **4.3%**.

2. **Specific genetic affiliation remains unproven and is treated as such.** Earlier rounds led with a Tyrsenian-areal / Neolithic-Anatolian-substrate thesis; the audit re-bounded affiliation to a **prior-dominated ~16% credible range [0.05–0.30]** (R415/R491). A strict descriptive-vs-affiliation **firewall** is now enforced: no proposed phonetic or lexical reading moves the affiliation posterior. Sound correspondences fail the Ringe/Bomhard test and Swadesh-100 returns no basic-vocabulary matches against any candidate family.

3. **The propose-and-test program found a sharp dichotomy.** *Class-level* function / metrology / sub-typing hypotheses can pass within-corpus null tests; **every specific phonetic/lexical reading of an opaque item fails its null** (tested against Linear B, Anatolian, Semitic, Hurrian, theonyms, and operator etymologies — R508/R517/R518/R519). The retired headline statistics (`Fisher p = 1.36e-42`, `ROC AUC = 1.0`, `P(H_NEO) ≈ 98.6%`) are documented as corrected, not quietly dropped.

This was framed as an **extraordinary claim** in earlier drafts — and the project's own red-team subsequently retired the extraordinary part. What survives is an ordinary but solid result: the recovered administrative machinery of a Bronze-Age chancery, with the language itself still mostly locked. For the current state see **`PAPER_admin_system.md`**, **`STATE_R417.md`**, and **`FINDINGS.md`**.

---

## Quick Start (2026 reader)

This README leads with the current converged state. The round-by-round history is **not** reproduced here — it lives in the git log and in `PAPER_admin_system.md`'s per-round citations.

**Current converged model (post-R417 audit).** The headline is **"function recovered, language mostly not."** The administrative *function* of the corpus is largely reconstructed — entry templates (`PN < CLASSIFIER < COMMODITY < NUMERAL`), decimal+fractional metrology, the commodity ladder (grain > oil > wine ≈ figs ≈ olives > aromatics > livestock > textile), two distinct sealing systems (HT-nodule = WHO, Khania-roundel = WHAT), and a ~5-operator chancery (KU-RO / PO-TO-KU-RO / KI-RO / SA-RA2 / A-DU) — the chancery being a **Hagia Triada house practice** (r529/r533) riding on **pan-Cretan metrology** (r541), with Zakros a wine-led **third regime** under the corrected data gate (r534). The *language* is not: 6.5% of word-types are securely **read**, 74.8% are **function/class-assigned**, 18.7% remain **opaque** (coverage v3, r572; token-level opacity 16.0% — the role of ~84% of all written tokens is now understood; the sign level: READ signs carry 85.8% of sign occurrences — the script is pronounceable, the words' *values* mostly aren't). Specific genetic **affiliation is unproven** — re-bounded by the R410–R417 self-audit to a prior-dominated **~16% credible range [0.05–0.30]** (R415/R491). The earlier three-stratum / `P(H_NEO)` framings were retired by that audit. A strict **descriptive-vs-affiliation firewall** now holds: no proposed reading moves the affiliation posterior, and every specific phonetic/lexical reading tested fails its within-corpus null (R508/R517/R518/R519).

**Calibration anchor.** **Kober-tripod (1948), not Ventris–Chadwick (1952)** — a partial sign grid and a structural/administrative skeleton, not decipherment-strength lexical reading. Without a bilingual anchor, that ceiling is structural.

**Where to start as a new reader.**

| Read | For |
|---|---|
| [`STATE_R417.md`](STATE_R417.md) | **Definitive current-state doc**, the canonical entry point |
| [`PAPER_admin_system.md`](PAPER_admin_system.md) | The standalone publishable paper on the recovered administrative system |
| [`FINDINGS.md`](FINDINGS.md) | Current findings ledger |
| [`CORPUS_TRANSLATION.md`](CORPUS_TRANSLATION.md) | Function-level rendering of all 1,721 inscriptions |
| [`dashboard_v3.html`](dashboard_v3.html) | Self-contained interactive reference (post-audit) |

**Honest framing.** The project delivers a securely reconstructed Bronze-Age administrative system, a coverage scorecard graded READ / FUNCTION-ASSIGNED / OPAQUE, and a pre-registered predictions ledger for future finds (`analysis/r563_predictions_ledger_results.txt`, the post-audit successor to an earlier falsifier statement several of whose criteria actually *fired* — the audit retired the affiliation headline and the inflated `Fisher p = 1.36e-42` / `ROC AUC = 1.0` statistics), all reproducible from the scripts. It does **not** deliver decipherment-strength reading in the Ventris–Chadwick sense.

---

## The Bottom Line

**Function recovered, language mostly not.** Linear A's administrative *system* is substantially reconstructed — two sealing subsystems (HT-nodule *WHO* / Khania-roundel *WHAT*), two rigid slot grammars (the libation pericope and the `PN < CLASSIFIER < COMMODITY < NUMERAL` ledger entry, which predicts held-out entries at 99.3%), a closed ~5-operator chancery whose arithmetic (KU-RO = total) closes on a bounded 61.5–80% of testable sections, a full commodity ladder, and an additive metrology — split into a **pan-Cretan layer that travels with the script** and **site-local accounting regimes**, on an ancient shared platform (conditional on the MM II dating of Phaistos). Coverage v3: **6.5% of word-types read, 74.8% function-assigned, 18.7% opaque** (lexical tokens 15.9 / 68.1 / 16.0); read signs carry **85.8% of sign occurrences**; **95.5% of everything written is formula, names, and numbers**, leaving a 3.99% open-and-opaque residue. Which substrate *language* the script encodes is a separate, **firewalled, prior-dominated ~16% [0.05–0.30] hypothesis** — held lightly, moved by no reading. See `STATE_R417.md` / `PAPER_admin_system.md`.

---

## Quick Navigation

| What you want | Where to go |
|---|---|
| **Read the standalone paper** (the administrative system, review-ready) | [`PAPER_admin_system.md`](PAPER_admin_system.md) |
| **Function-level rendering of every inscription** | [`CORPUS_TRANSLATION.md`](CORPUS_TRANSLATION.md) |
| **5-minute version** | [`ABSTRACT.md`](ABSTRACT.md) |
| **Browse interactively** (514 KB self-contained HTML) | [`dashboard_v3.html`](dashboard_v3.html) |
| **Browse the older dashboard** (with knowledge graph) | [`analysis/dashboard.html`](analysis/dashboard.html) · [`analysis/knowledge_graph.html`](analysis/knowledge_graph.html) |
| **Interactive visualisations** (map, timeline, browser, Sankey, network, ... — full set in the dashboard's Viz menu) | [`analysis/viz/interactive_map.html`](analysis/viz/interactive_map.html) |
| **Geographic map of the corpus** (53 sites, click to inspect) | [`analysis/viz/interactive_map.html`](analysis/viz/interactive_map.html) |
| **Chronological timeline** (MMIA → LMIIIA, click a period) | [`analysis/viz/interactive_timeline.html`](analysis/viz/interactive_timeline.html) |
| **Inscription browser** (all 1,721 inscriptions, filter & search) | [`analysis/viz/inscription_browser.html`](analysis/viz/inscription_browser.html) |
| **Commodity flow explorer** (sites → logograms → recipients) | [`analysis/viz/commodity_explorer.html`](analysis/viz/commodity_explorer.html) |
| **Find a specific analysis** (tiered catalogue) | [`analysis/MASTER_INDEX.md`](analysis/MASTER_INDEX.md) |
| **How the program got here** (two eras) | [`TIMELINE.md`](TIMELINE.md) |
| **Calibrated findings** (with confidence levels) | [`FINDINGS.md`](FINDINGS.md) |
| **Reconstructed Minoan grammar** | [`analysis/MINOAN_GRAMMAR.md`](analysis/MINOAN_GRAMMAR.md) |
| **Sign inventory & syllabary tables** | [`sign-inventory.md`](sign-inventory.md) |
| **Inscription catalogue** | [`inscriptions.md`](inscriptions.md) |
| **The pre-registered predictions ledger** (35 falsifiable predictions for future finds) | [`analysis/r563_predictions_ledger_results.txt`](analysis/r563_predictions_ledger_results.txt) |
| **Bibliography** | [`bibliography.md`](bibliography.md) · [`bibliography_complete.md`](bibliography_complete.md) |

---

## What we did

| Dimension | Scale |
|---|---|
| **Corpus** | 1,721 inscriptions (GORILA via lineara.xyz); ~1,237 word-types, ~3,591 lexical tokens, hapax-dominated |
| **Sites** | 53 findspots — Hagia Triada (~64% of tokens), Khania, Zakros, Phaistos, and ~40 further Cretan sites, plus a small off-island tail |
| **Scribes** | 102 hands identified (51 with 5+ tablets) |
| **Rounds** | ~573 incremental analysis cycles; from R410–R417 on, under a descriptive-vs-affiliation firewall |
| **Analysis code** | standard-library Python 3 only, one self-contained script per round in [`analysis/`](analysis/), each with saved stdout |
| **Method** | mandatory within-corpus null tests + held-out validation; no third-party numerics; no phonetic decipherment beyond standard readings |
| **Coverage grading** | every word-type graded READ / FUNCTION-ASSIGNED / OPAQUE (coverage v3) |

---

## Top findings

The surviving, correct-now findings at their proper confidence (calibrated ledger: [`FINDINGS.md`](FINDINGS.md)):

| # | Finding | Confidence |
|---|---------|------------|
| 1 | **KU-RO = "total"** — arithmetic, language-independent; ~48% of sections close exactly | Robust |
| 2 | **Admin entry template** `PN < CLASSIFIER < COMMODITY < NUMERAL` — order-consistency C = 0.992; predicts held-out entries 99.3% | Robust |
| 3 | **Two sealing systems** — HT-nodule = WHO, Khania-roundel = WHAT (quantity off-text) | Robust |
| 4 | **Pan-Cretan / site-local partition** — script, template, orthography, metrology pan-Cretan; the chancery a Hagia Triada house practice; ancient (conditional on MM II Phaistos) | Robust |
| 5 | **Coverage v3 + capstone** — 6.5% types read / 74.8% function / 18.7% opaque; 95.5% formula+names+numbers; ceiling ≤ 84.5% types / 94.0% tokens | Robust |
| 6 | **Script-tradition triangle** CH → LA → LB — Linear A the pivot where the tabular ledger was invented (firewalled from language) | Robust |
| 7 | **Propose-and-test dichotomy** — class/function hypotheses can pass a within-corpus null; every specific phonetic/lexical reading fails one | Robust |
| 8 | **KU-RO closure rate** — 61.5%, one-sided bound [61.5%, 80%]; direction secure, rate imprecise | Fragile |
| 9 | **Substrate affiliation** — a firewalled, prior-dominated ~16% [0.05–0.30] hypothesis; moved by no reading | Modest |
| 10 | **Corrected / retired** — Fisher p=1.36e-42 (→ ~1e-14), AUC=1.0 (retired), KU-NI-SU="Knossos" (it is a cereal), P(H_NEO)≈98.6% (re-bounded) | — |

---

## What this isn't

In the interest of intellectual honesty, here is what this project does **not** claim:

1. **It is not a decipherment.** Without a bilingual, word-for-word translation is structurally impossible. Administrative tablets are readable at the level of *function*; ritual texts only to their structural skeleton.

2. **Most word *values* are unread.** Only 15.9% of lexical tokens (6.5% of word-types) are securely read; grammatical/positional function is recovered for most words, specific lexical meaning is not.

3. **Substrate affiliation is not decided.** It is a firewalled, prior-dominated **~16% [0.05–0.30]** hypothesis (R415/R491) — never stated decisively, moved by no proposed reading. Sound correspondences fail the comparative-method regularity test against every candidate family; Swadesh comparison returns no basic-vocabulary matches.

4. **Every specific phonetic/lexical reading of an opaque item fails its within-corpus null** (Linear B, Anatolian, Semitic, Hurrian, theonyms, operator etymologies — including KU-RO ~ Semitic "all" and JA-SA-SA-RA-ME = Asherah).

5. **The fragile headlines must not be hardened:** the KU-RO closure *rate* (61.5%, one-sided [61.5%, 80%]), commodity-basket modularity (Q = 0.21 [0.04–0.47]), and the libation order-consistency C = 1.0 (small-N).

6. **Retired statistics** (documented as corrected, not quietly dropped): the 16-event Fisher p = 1.36e-42 (inflated → ~1e-14), ROC AUC = 1.0 (small-N artifact), the R403 Theran Jaccard, KU-NI-SU = "Knossos" (a cereal), *301 = JO, and the pre-audit P(H_NEO) ≈ 98.6% / Tyrsenian framing.

The successor to the earlier falsifier statement is the pre-registered **predictions ledger** ([`analysis/r563_predictions_ledger_results.txt`](analysis/r563_predictions_ledger_results.txt)) — 35 falsifiable predictions for future finds.

---

## Reproducibility

All results are deterministic and use **standard-library Python 3 only** (Python 3.12+) — no third-party numerics, no network, no randomness. Every quantitative claim traces to a committed script under `analysis/`, each of which writes its stdout to a sibling `*_results.txt`. To reproduce:

```bash
git clone https://github.com/senegrom/LinA.git
cd LinA
# Python 3.12+; nothing to install (standard library only)
python analysis/<round-script>.py     # any analysis/rNNN_*.py — prints and writes *_results.txt
```

The full corpus is in `data/lineara.xyz/inscriptions.json` (1,721 inscriptions, JSON) and `data/linear_a_corpus.tsv` (compact TSV). No API calls, no network dependencies — everything is local and deterministic. The pre-registered predictions ledger is `analysis/r563_predictions_ledger_results.txt`.

---

## Repository structure

```
LinA/
├── README.md                          ← you are here
├── STATE_R417.md                      ← authoritative current state (start here)
├── PAPER_admin_system.md              ← standalone post-audit paper
├── ABSTRACT.md                        ← 5-minute briefing (corrected)
├── FINDINGS.md                        ← calibrated findings ledger
├── TIMELINE.md                        ← two-era orientation + current state
├── CORPUS_TRANSLATION.md              ← function-level rendering of all 1,721 inscriptions
├── MONOGRAPH.md                       ← book-length historical synthesis (R1-R32; §§35.7-35.10 current)
├── dashboard_v3.html                  ← interactive self-contained HTML
├── linear-a-compendium.md             ← background: discovery, script, language
├── sign-inventory.md                  ← syllabary tables, logograms, fractions
├── inscriptions.md                    ← key inscription catalogue
├── bibliography.md                    ← scholarly references
├── approaches.md                      ← methodology overview
│
├── analysis/                          ← ~570 standard-library Python scripts (one per round) + *_results.txt
│   ├── MASTER_INDEX.md                ← tiered catalogue
│   ├── CONCLUSIONS.md                 ← round-by-round conclusions log
│   ├── MINOAN_GRAMMAR.md              ← reconstructed grammatical typology
│   ├── rNNN_*.py                      ← one self-contained script per round, each with a sibling *_results.txt
│   ├── r563_predictions_ledger_results.txt  ← 35 pre-registered predictions for future finds
│   ├── dashboard.html                 ← v2 dashboard (superseded)
│   ├── knowledge_graph.html           ← knowledge-graph viz
│   ├── viz/                           ← 11 interactive HTML visualisations
│   │   ├── interactive_map.html       ← geographic map (53 sites)
│   │   ├── inscription_browser.html   ← 1,721-inscription browser
│   │   ├── commodity_explorer.html    ← sites → logograms → recipients
│   │   ├── search.html                ← full-text search
│   │   ├── site_network.html          ← force-directed site/vocab graph
│   │   ├── morphology_explorer.html   ← prefix-stem-suffix explorer
│   │   ├── frequency_distribution.html  ← Zipf curve
│   │   ├── commodity_flow.html        ← Sankey diagram
│   │   ├── formula_alignment.html     ← libation formula alignment
│   │   ├── interactive_timeline.html  ← chronological timeline
│   │   └── timeline.html              ← period timeline
│   └── *_results.txt                  ← machine-readable outputs
│
└── data/
    ├── lineara.xyz/inscriptions.json  ← primary corpus (1,721 inscriptions)
    ├── lineara2-inscriptions/         ← secondary cross-validation source
    ├── linear_a_corpus.tsv            ← compact TSV export
    └── sigla/                         ← sign-shape databases
```

---

## How the rounds played out

The program ran in two eras: an early **affiliation-localization** effort (rejecting candidate language families in turn), and — from the **R410–R417 critical self-audit** onward — the **descriptive reconstruction** that is its actual result. The audit corrected the affiliation program's inflated statistics and re-bounded its central posterior to a prior-dominated ~16%. See [`TIMELINE.md`](TIMELINE.md) and [`STATE_R417.md`](STATE_R417.md).

---

## Citations and credits

This project synthesises ~50 scholarly references; full bibliography in [`bibliography.md`](bibliography.md) and [`bibliography_complete.md`](bibliography_complete.md). Particularly load-bearing sources:

**Linear A epigraphy and corpus**
- *GORILA* (Godart & Olivier 1976–1985) — corpus authority
- Younger, J. (continuously updated) — *Linear A Texts in Phonetic Transcription* — http://people.ku.edu/~jyounger/LinearA/
- Salgarella, E. (2020) — *Aegean Linear Script(s)* — Linear A → Linear B sign descent
- Davis, B. (2014) — syllabotactic statistical analysis
- Lineara.xyz (Davis, ed.) — the digital corpus this project uses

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

If you use this work, please cite the standalone paper:
```
Heise, G. (2026). The Linear A Administrative System:
A Recovered Bureaucracy on a Pronounceable but Largely Un-understood Script.
github.com/senegrom/LinA, PAPER_admin_system.md.
```

**Rounds 434-489 administrative-system synthesis (June 2026, Opus 4.8):**
A long arc that assembled the descriptive layer into one coherent picture
(full detail in STATE_R417.md, FINDINGS.md, dashboard_v3.html;
MONOGRAPH.md §35.10). A whole-corpus genre classifier (R476) shows the corpus
is a palace ECONOMY (the HT account spine) wrapped in two SEALING subsystems —
the HT nodule = person/WHO, the Khania roundel = commodity/WHAT (R450) — and a
CULT register. Both administrative registers obey rigid positional slot
templates: the libation pericope (R462, C=1.0) and the ledger entry
PN<CLF<COM<NUM (R478, C=0.992); the chancery is a ~5-operator functional
closed class (KU-RO/PO-TO-KU-RO/KI-RO/SA-RA2/A-DU; R477). The commodity ladder
is complete (grain > oil > wine ≈ figs ≈ olives > Cyperus/aromatics >
livestock > textile=NULL; R445/R448/R457/R470/R479/R480/R484); integers are
additive Aegean (R475), only J=½ pinned among fractions (R468). A LinA-vs-LinB
admin-format comparison (R481) finds the SAME bookkeeping system with specific
Mycenaean reforms (split metrology; human gender) — a SCRIPT-ADMINISTRATIVE
continuity that is explicitly **firewalled** from the linguistic-affiliation
question (still a ~16%-posterior hypothesis, untouched). Two more corrections:
the SE-TO-I-JA anchor is a Prassa cult-vessel ethnikon, not an HT admin
toponym (R466); the "Khania textile hub" collapses under a roundel baseline
(R480). The opaque lexical frontier is now precisely diagnosed at ~10 slots,
blocked by LinA's own name-shaped slot grammar, with zero phonetic value
recovered — consistent with the R350/R441 function-not-phonetics ceiling.

**Rounds 410-415 critical self-audit (May 2026, Opus 4.8):** A max-effort
internal red-team (R410) corrected several headline framings, and the
project endorses the corrections. (a) The **16-event chain Fisher
p=1.36e-42 is overstated** (non-independent tests + truncated p's +
tuned-event inclusion); the defensible value is the project's own
Brown-corrected ~1e-14 (R326) or ~1e-4. (b) R178's **AUC=1.0 is in-sample**
(held-out test in R417). (c) **KU-RO=total is bedrock** but its 15.8x-null
headline overstates (~4-6x against a scale-aware null). (d) The 3-stratum
joint posterior (~0.16 after R415) is a sub-16% event driven by analyst-set
likelihood ratios. (e) H_AEG_CYCLADIC (Thera n=18) is sample-size-fragile
(null test R416). New methods: R411 types LinA **isolating-leaning, weakly
inflecting** (information theory, independent of the morphology work); R413
gives a rigid 7-slot libation slot-grammar (100% coverage); R412 confirms
graph-separated cult/admin registers. R415's honest verdict: 70 rounds of
post-R340 evidence sharpen TYPOLOGY/REGISTER but barely move family
AFFILIATION. The **descriptive layer is robust and stands without the
Bayesian frame**; the affiliation inference does not.

**Rounds 418-424 discovery batch + toponym-anchor correction (May 2026):**
Built on the descriptive layer, all carrying the within-corpus-null
discipline. R418: LinA has a categorical phonotactic sign-adjacency grammar
(z=+11.45 vs null; no vowel harmony). R419 (honest null): only J=½ is
arithmetically pinned; the fraction system is not reconstructable from the
corpus. R420: a document-class-stratified administration (nodule-taggers vs
tablet-accountants; 7 scribe specializations survive the null). R421 (honest
null): the LinB-transfer phonetic frontier is real but exhausted — zero new
readings beat the skeleton-match null. **R424 corrected the toponym anchors:
RU-KI-TO is absent from the working corpus (GORILA + external-only); the
corpus-internal-secure anchors are PA-I-TO=Phaistos / SE-TO-I-JA=Setoia /
SU-KI-RI-TA=Sybrita; "Dikte" is cult-string segmentation.** R422: a grain-
centred redistributive palace economy (HT = 63% of recorded volume). R423:
R353's register partition is asymmetric — admin leaks onto cult vessels but
not vice versa.

**Rounds 425-433 (May 2026) — 2 refinements + 3 positives:** R425 refines
R423 — the register asymmetry is half artifact (~70% of admin-on-cult-vessel
cases are Zakros, which has no clay tablets), the robust half being that the
libation formula is medium-bound to votive vessels. R426: 2/5 Kom el-Hetan
Cretan toponyms are gold-standard (PA-I-TO, U-MI-NA-SI — the latter added to
the secure anchor set: PA-I-TO / U-MI-NA-SI / SE-TO-I-JA / SU-KI-RI-TA).
R428: the ligature system is two modules (commodity-subtype + *NNN classifier
core). R431 (positive): the numerals carry the full genuine-accounting
signature (round bulk estimates, measure-only fractions, Benford-like) —
orthogonal to R397. R432 (positive): the onomastic layer is phonotactically
separable (AUC ~0.75), giving a tool to down-weight likely-PNs. R433
(positive, validated): content-defined HT dossiers recover the physical
find-spot deposits (1.87x, p<0.001).

**Rounds 378-389 update (R363-R378, May 2026):** Twelve follow-up
rounds calibrated and confirmed corpus-internal claims. (a) The
R348/R362 9-suffix productive system DEFLATED to 1 TIER-1 unified
(-TE allative), 2 TIER-2 register-bounded (-ME Sharruma vocative,
-DU admin-bounded), 7 TIER-3 polysemous phonotactic. (b) NI=fig
elevated to TIER-1 LOGOGRAM via bifurcation analysis (71 standalone
LOGOGRAM-NI attestations show 100% numerical adjacency, peer-
commodity neighbours; CH 024+155 fig-tree palaeographic descent +
LinB *30 nikuleon match). (c) Khania textile-vessel (CYP/*164/
*411-VS/*401) + Malia hide-processing (HIDE 51.99x, strongest cell
in corpus) regional specialization CONFIRMED at Bonferroni p<0.01
over 504 tests; HT broad-portfolio center with Bonferroni-significant
depletion in Khania/Malia specialty tokens. (d) 28 of 212 candidate
LinA logograms confirmed as commodity ideograms; 6 NEW logogram
candidates (NI, QA2, DI, PA, E, *308). (e) Zakros R374 enrichment
RECLASSIFIED as libation-register signal on stone vessels, not
admin specialization.

**Rounds 366-376 update (R345-R362, May 2026):** Eleven follow-up
rounds corroborated the corpus-internal architecture at TIER-1
across orthogonal axes: (i) R338 -TE allative independently confirmed
by R348 positional-bias chi-square (p=1.8e-06) and -RO emerges as
strongest suffix-marker at p=1.4e-22; (ii) R362 confirmed a productive
9-suffix system across 28 variant families; (iii) R353 confirmed near-
perfect register partition (34/35 cult-tokens DEDICATORY-dominant
with ZERO tablet attestations); (iv) R354+R361 discovered a Zakros-
LOCAL administrative documentary tradition (11 stone vessels with
0% cult-formula, 48 NEW unique lexemes); (v) R346 benchmarked the
R178 +60pp substrate-loss threshold as WITHIN NORMAL RANGE versus
Iberian-Latin/Hattic/Coptic/Pictish published comparators; (vi) R347
anchored RU-KI-TO=Lyttos via TRIPLE attestation (LinA + LinB +
Egyptian Kom el-Hetan, c. 1390 BCE); (vii) R350 confirmed CH->LinA
semantic continuity for LOGOGRAMS but NULL for all syllabograms tested.

---

## License and contact

**License**: All code and analysis in this repository is released under the **MIT License**. The Linear A corpus (`data/lineara.xyz/`) is sourced from the public Lineara.xyz database; all third-party data retains its original licensing.

**Contact**: Issues, corrections, and counter-evidence are welcomed via [GitHub Issues](https://github.com/senegrom/LinA/issues). The project is **adversarial-friendly**: if you can falsify a claim, please try.

**Author**: Georg Heise (georg.heise@gresearch.co.uk).

---

> *"Function recovered, language mostly not."* — the converged headline

> *"95.5% of everything written is formula, names, and numbers; the open-and-opaque residue is 3.99% of the corpus."* — the capstone bound

> *"The substrate-affiliation hypothesis is a prior-dominated ~16% [0.05–0.30] range, firewalled from every descriptive result and moved by no reading."* — `STATE_R417.md`
