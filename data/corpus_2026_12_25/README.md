# The corpus of 25 December 2026 (R764)

`linear_a_2026_12_25.json` is the corpus of [`data/corpus_current/`](../corpus_current/README.md) with 26 changes in 24
of its 1,721 records. The older version stays beside it as it is, byte for byte, because registered tests were made on
it. Fields, tokens and marks are the same in both; the older README explains them.

**Why.** In round R762 (`docs/REEVALUATION_2026_09.md`, section 56) the corpus was held against B. Montecchi's book
*Contare a Haghia Triada* (Rome 2019). In 24 rows of the register (`reports/r762/montecchi_2019_readings.tsv`, class A)
the printed edition and the book agree against our record or our count. (In three the edition has it both ways, see
below.) The edition is GORILA: L. Godart and J.-P. Olivier, *Recueil des inscriptions en linéaire A*, with the
corrigenda in its volume V.

**How.** For each row the printed page was looked at again (R764, by a run of Claude, an AI system made by Anthropic;
no specialist has checked it), and what it shows went into the change log. A second run, blind, agrees. `analysis/r764_corpus_2026_12_25.py` makes the new file from the older one and the change log, and a test makes
it again byte for byte. Its sha256, with line ends LF, is
`0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85`.
A changed record has one field more, `corrected_2026_12_25`: the numbers of its rows in the change log.

**The change log**, `changelog.tsv`, has one row for each change in one record. The cells `fields`, `before` and `after`
hold as many parts, set apart by `; `, in the same order. A list of tokens has ` | ` between them and `/` for a line
end. The tokens are counted from 0 in the older version, line ends included. `also` names who reads the same and, after
"Differently", who does not (J. Younger's pages as they stood in 2023; SigLA is E. Salgarella's and S. Castellan's
database).

## The changes

| Rows | Record | Before | Now |
|---|---|---|---|
| 1, 12 | HT11a, HT93a | `VIR+[?]-I`: people | `*100-I`: a word, of which the man sign (AB 100/102) is a part |
| 21 | KHWc2100 | `VIR+[?]-*352-JA`: a person | `*100-*352-JA`: a word |
| 2 | HT11b | `*86-KA`, one word | `*86` and `KA`, two signs |
| 3, 4, 16 | HT16, HT20, HTWc3019 | `WA`, a syllable | `TELA`: the loom sign, the sign for cloth |
| 6 | HT27a | KU-RO 335 | KU-RO 355 (both fives doubtful, two of the tens restored) |
| 7, 8, 9 | HT27b | `VIN`, `GRA` and `VIN`, `SI` with dividers | `VIN+GRA` (twice) and `VIN+SI`: kinds of wine |
| 10 | HT33 | `QA2+[?]+RE+PU` | `QA2+[?]+PU`, as on HT 32 |
| 11 | HT43 | 5 and a break | 6 (doubtful) and a break |
| 13 | HT94a | 14 ½ | two entries: 11, then CYP ½ |
| 14 | HT123+124b | `*188-*308`, one word | `*188` and `*308`, two signs |
| 15 | HT131b | PO-TO-KU-RO 452 ½ | PO-TO-KU-RO 400 and a break; on the next line 52 ½ |
| 17, 18 | HTWa1025, HTWa1026 | `*905-*301`, `E-*301`: words | the fraction E (doubtful) and `*301`, on two faces |
| 19, 20 | HTWa1029, HTWa1030 | `*301-*301`, one word | `*301` on two faces |
| 23, 24 | PH(?)31a, PH(?)31b | `AU-SI-RE`, like a word | `AU+SI+RE`: a pig with two signs (on side b RE is restored) |
| 25, 26 | PHZb4, PHZb5 | no date | LM I |
| 27 | PYR1 | `*806+VIN` | `*316+RO+VIN`; \*806 was a number of the digital text |
| 28 | ZA15a | `*363-KE-MA-SE` | `*364-KE-MA-SE` |

Rows 5 and 22 are only remarks. HT21 has a graffito of crossing lines on its back. On PH11 our one row of
strokes stands for at least four, which the edition draws but neither transcribes nor counts.

## What was not changed, and why

- **Doubt and breaks.** Like the older version this one does not mark doubtful signs; the change log says which of the
  new readings the edition doubts. Three breaks that the edition prints beside a changed place, and that our record
  lacks, are only noted (rows 8, 10 and 13).
- **Where the edition has it both ways,** the notes say so: its table still has 452 on HT131b (row 15) and the two
  parts of the sign on PYR1 in two columns (row 27); volume I sets the signs for wine on HT27b apart, which the later
  index joins (rows 7 to 9); and the index takes the signs over the pig for a word (row 23), as those over the vessels
  of HT31, which stand here with `-`.
- **For the next version:** on HT45b, third line, A 510 (doubtful; the edition's index) for A 509; on KHZc106 `MI-RA-`
  and a doubtful sign (E. Hallager) for `SA-SA-RA-ME`, for which no source is known, and on KHWc2124 a form of O for
  `WA` (both after M. Del Freo, *Ariadne* Supplement 5, 2024, 100–102).
- **HT131b:** the 52 ½ at the head of a line is the end of a total; our programs take it for an entry.
- **The same signs elsewhere.** The loom sign by itself keeps the label `WA` on KHWc2124, ZAZg34 and ARGZg1, and the man
  sign the label `VIR+[?]` in the groups of signs on HT72, HT128b and PEZb7.
- **What the book alone reads** (classes B to D of the register) is not in the text.
- **The field `r710`** still has the notes to the older version. The changes settle its open variants at
  rows 6 to 11, 13 and 17, and its resolved variant on HT131b speaks of the older number.
- **The supplement of 2024** (M. Del Freo and J. Zurbach) was not at hand; what we know of it, and a slip on PH16a:
  `docs/CORPUS_PROVENANCE.md`.

## Which rounds used which version

- The registered tests (R724, R733, R744, R745, R748, R751, R753, R761) and the long trials whose results the paper
  takes over from earlier reports: the older version or an earlier state of it.
- The other rounds up to R762: that, or the digital text before our corrections, as each says.
- R767, R770, R772 to R778, R780, R781, R783, R789, R791, the counts of `PAPER.md` from 25 December on: this version.

## Credit and terms of use

As in the [older README](../corpus_current/README.md#terms-of-use), which also says how to name the source: our
corrections and notes, with the change log, are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). That is
our part only, and not the corpus as a whole. The digital text comes from lineara.xyz, whose author disclaims copyright
in the data file; the readings go back to the printed edition, to J. Younger's web pages and to the book, and short
quotations from them stay theirs.
