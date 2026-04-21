"""
Update FINDINGS.md, FINAL_REPORT.md, and CONCLUSIONS.md with the
red-team-calibrated assessment and new findings from rounds 20-21.

This script regenerates those main documents from scratch with the
honest, updated conclusions.
"""
from pathlib import Path
from datetime import datetime

FINDINGS = Path("E:/OneDrive/Coding/LinA/FINDINGS.md")
CONCLUSIONS = Path("E:/OneDrive/Coding/LinA/analysis/CONCLUSIONS.md")
FINAL_REPORT = Path("E:/OneDrive/Coding/LinA/analysis/FINAL_REPORT.md")

FINDINGS_CONTENT = """# Linear A — Project Findings (calibrated)

Comprehensive computational investigation of Linear A across **80+ analyses**.
This document states the findings at their proper confidence level after
adversarial red-team review.

## Executive summary

**What is most robust (7-8/10 confidence):**
- The arithmetic, logogram, and administrative-structure decipherment.
  KU-RO = "total" with verifiable arithmetic. Commodity logograms (GRA,
  OLE, VIN, NI, CYP, OLIV, VIR, TELA) have known meanings. The tablet
  format (Name + Commodity + Quantity) is fully parsed.
- Place names confirmed via Linear B: PA-I-TO (Phaistos), KU-NI-SU
  (Knossos?), KU-DO-NI (Kydonia), SU-KI-RI-TA (Sybrita), SE-TO-I-JA.
- The decimal integer + base-60 fractional metrology is fully understood.

**What is well-supported but not proven (5-6/10 confidence):**
- Minoan shares typological and morphological features with the
  Tyrsenian family (Etruscan, Lemnian, Rhaetic). Whether this is
  GENETIC (common ancestor) or AREAL (contact diffusion) cannot be
  determined from the corpus.
- The Minoan case system: -SI (pertinentive), -TI (locative), -NA
  (pertinentive II), -TE (allative), -RE (dat./gen. II).
- Demonstrative A-TA / TA-NA matches Etruscan ita / Eteocretan et.
- The libation formula has Pyrgi-tablet-like dedicatory structure.

**What is suggestive but below significance (3-5/10 confidence):**
- Specific Tyrsenian lexical cognates (SI-KA = zic-a, MU-RU = mulu,
  MA-RU = maru, A-I = ais) — each individually plausible but the
  collective match rate does not exceed random-baseline for short
  forms.
- The Form A / Form B case-alternation paradigm rests on only 4
  triple-observations (Fisher p=0.14, NOT significant).
- SA-SA-RA = Anatolian-Luwian ishasara "Lady" — phonologically clean
  but the match is circumstantial.
- Sign *301 = JO (best syllabary-gap candidate).

**What is REFUTED (strong negative evidence):**
- Hurrian hypothesis: 6/10 Hurrian numbers absent; core vocabulary
  (ewri, eni, tuppi, purli) absent; no Hurrian deities.
- Semitic hypothesis: no Semitic deity names, no root-and-pattern
  morphology, diagnostic terms (Baal, Ashera, yayin "wine", shemen
  "oil" in an oil-heavy corpus) all absent.
- Indo-European (specifically Luwian/Anatolian): vowel distribution
  (/o/ = 5.8%) incompatible with balanced 5-vowel IE systems.
- Mycenaean Greek language: Greek vocabulary (WI-NO, PO-SE-DA-O,
  WA-NA-KA, PO-ME) completely absent.

**Our best current model:**

Minoan is a **language sharing morphological machinery with Tyrsenian**,
with **administrative metrology borrowed from the Near East** (base-60
fractions, decimal integers, Nuzi-style tablet format). The
**religious vocabulary** shows **Anatolian influence** (SA-SA-RA =
ishasara, the Mother Ida cult). Whether Minoan is a *genetic* member
of the Tyrsenian family or an independent Aegean language with
morphological convergence cannot be determined without a bilingual
inscription.

## Corpus state

- **1,721 inscriptions** in the lineara.xyz + lineara2 corpus
- **8,600 tokens** (syllabograms, logograms, numerals, separators)
- **974 unique multi-syllable word types**
- **835 hapax legomena** (83.9% of vocabulary — extreme agglutination signal)
- **~66% of non-separator tokens** can be assigned a meaning or function
- **102 scribal hands** identified
- **46 non-Cretan inscriptions** across 12 overseas sites

## Key findings by domain

### Phonology (robust)
- 3-vowel base system /a, i, u/ with marginal /e, o/ (a=40%, o=6%)
- No complex onsets; strict (C)V syllable structure
- Single stop series — consistent with Tyrsenian, rules out Hurrian
- Hapax ratio 83.9% confirms extreme agglutinative morphology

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

## What has been REFUTED

### Hurrian hypothesis — strongly refuted
Evidence against:
- 6 of 10 Hurrian numbers absent
- Core vocabulary missing: ewri (lord), eni (god), tuppi (tablet),
  purli (temple), tamgari (merchant)
- No Hurrian deity names
- No Suffixaufnahme detected

### Mycenaean Greek/IE — refuted as the language of Linear A
- Vowel distribution incompatible with balanced 5V system
- Greek admin vocabulary (WA-NA-KA, RA-WA-KE-TA) absent
- Core Greek content words (WI-NO, PO-ME) absent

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

2. **Our lexical cognates do not exceed chance significantly**. The
   Tyrsenian lexical match rate is comparable to what a random fake-
   language comparison would produce. Only the MORPHOLOGICAL match is
   strong.

3. **The Form A/B case paradigm is not statistically significant** at
   the sample size we have. It's suggestive but not proven.

4. **No bilingual text exists**. Without one, the language-family
   question cannot be definitively answered from the corpus alone.

5. **Sound-correspondence rules are not systematic**. We apply p~f,
   h-drop, echo vowels ad hoc. The comparative-method standard
   (Ringe, Campbell) is not met.

## Project inventory

- **80+ Python analysis scripts** in `analysis/`
- **75+ result .txt files** with detailed findings
- **Multiple markdown syntheses**: README.md, FINDINGS.md,
  approaches.md, linear-a-compendium.md, inscriptions.md,
  sign-inventory.md, bibliography.md
- **Corpus data**: full 1,721-inscription JSON + compact TSV export

## Outlook

Further progress requires:
1. **A bilingual inscription** (transformative)
2. **Corpus expansion** with longer well-preserved texts
3. **Systematic comparative-method work** with any future well-attested
   Tyrsenian material (more Lemnian? more Eteocretan?)

In the absence of those, the current analysis represents the best
available computational understanding of the Minoan language.

---

*Last updated: {date}*
"""

CONCLUSIONS_CONTENT = """# Linear A — Calibrated Conclusions

Executive summary of 80+ computational analyses. Updated with
red-team review.

## The headline

Minoan is a language with:
- **Phonology** compatible with Tyrsenian (3V-base, simple CV syllables)
- **Morphology** recognizably parallel to Etruscan (case suffixes,
  demonstratives, agglutinative)
- **Religious vocabulary** showing Anatolian cult influence (SA-SA-RA
  = ishasara "Lady")
- **Metrology** borrowed from the Near East (base-60 fractions,
  decimal integers)
- **Administrative practice** matching Bronze Age palace economies

Whether this makes Minoan a *genetic* member of the Tyrsenian family
or an *areal* convergent language **cannot be determined from the
corpus alone**. The comparative-method standard for genetic proof is
not met.

## Calibrated confidence levels

| Claim | Confidence |
|-------|-----------|
| Arithmetic / admin / logogram decipherment | **7-8/10** (robust) |
| Place names (PA-I-TO, KU-NI-SU, etc.) | **8/10** |
| Morphological system (-SI, -TI, -NA, -TE, -RE) | **6/10** |
| Tyrsenian typological match | **5-6/10** |
| A-TA demonstrative = Etruscan ita | **5/10** |
| Sign *301 = JO | **5/10** |
| Specific lexical cognates (SI-KA, MU-RU, MA-RU) | **3/10** |
| Minoan = Tyrsenian (genetic) | **3/10** |
| Form A/B case-alternation paradigm (Fisher p=0.14 on n=4) | **3-4/10** |

## What's REFUTED

- Hurrian hypothesis (6/10 numbers absent, no core vocab)
- Semitic hypothesis (no deities, no root-pattern, no diagnostic words)
- Greek-as-Linear-A hypothesis (Greek content vocab absent)
- Language isolate (unfalsifiable, contributes nothing)

## The libation formula

Best-available reading of IOZa2 (Mount Iouktas, fullest attestation):

```
A-TA-I-*301-WA-JA    (DEM + deity + case)   "This deity *301-Wa"
JA-DI-KI-TU          (ART + Mt.Dikte + gen) "of Dikte"
JA-SA-SA-RA-ME       (VOC + Lady + PRON)    "O Lady, she"
U-NA-KA-NA-SI        (verb + PERT)           "dedicated for KA-NA"
I-PI-NA-MA           (LOC phrase)            "in PINA"
SI-RU-TE             (LOC closing)           "at SIRU"
```

**Confidence**: structure 60%, specific meanings 20%. Note: the
Form A vs Form B case alternation that we highlight has n=4 triple-
observations and Fisher p=0.14 — NOT significant.

## Inventory

80+ Python scripts, 75+ result files, pushed to
github.com/senegrom/LinA. See `MASTER_INDEX.md` for the full
browsable catalogue.

## For more detail

- `FINDINGS.md` — full findings document
- `FINAL_REPORT.md` — comprehensive project report
- `comprehensive_glossary_results.txt` — 71-entry vocabulary
- `tyrsenian_evidence_aggregation_results.txt` — full evidence list
- `red_team_review_results.txt` — adversarial critique of claims
- `negative_space_results.txt` — refutation of alternatives
"""

def main():
    FINDINGS.write_text(FINDINGS_CONTENT.format(date=datetime.now().strftime("%Y-%m-%d")), encoding="utf-8")
    print(f"Updated: {FINDINGS}")

    CONCLUSIONS.write_text(CONCLUSIONS_CONTENT, encoding="utf-8")
    print(f"Updated: {CONCLUSIONS}")

    # Also regenerate FINAL_REPORT via its own script
    import subprocess
    result = subprocess.run(
        ["python", "E:/OneDrive/Coding/LinA/analysis/final_report.py"],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        print(f"Updated: {FINAL_REPORT}")
    else:
        print(f"Warning: FINAL_REPORT regen failed: {result.stderr}")

if __name__ == "__main__":
    main()
