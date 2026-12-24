# Derived computational evidence layer

This directory pins derived research tables from
`Zolden/DecipherLinearA`. They provide:

- Younger-based underdot uncertainty marks;
- SigLA document and sign metadata;
- a lineara.xyz ↔ SigLA divergence catalogue;
- candidate errata;
- two digitizations of Linear B lexicon/name-slot indexes; and
- dating and hypothesis registries.

These tables are not treated as RILA-S1 itself or as an independent
epigraphic witness. The Zolden compilation draws in part on SigLA,
GORILA and lineara.xyz, so agreement among the aligned tables is
dependent computational-layer agreement. The tables remain useful for
uncertainty, source-divergence, dating and held-out comparison audits.
Source provenance and the exact upstream commit are recorded in
`SOURCE.json` and `MANIFEST.sha256`; R679 records the dependence audit.

## The lists of names in Linear B

In `lb_name_slots.tsv` and `lb2_name_slots.tsv` a word counts as a name
by the place where it stands on a tablet (the column `slots`, by the
rules N1 to N7). Two things have to be known before they are used:

- N6 (the first word of lists of people) and N7 (the word before the sign
  for grain) were added after *da-i-pi-ta* and *ki-da-ro* had been found
  to be missing; the preprint says so itself (note on version 1.4). A
  count that takes these two words for names has to say so; by the rules
  N1 to N5 they are none.
- Some entries name no person. Six stand in both lists: *ki-ni-di-ja*
  (women of Knidos), *pi-ru-te* (a place), *pa-i-ti-ja*, *ra-ti-jo*,
  *ku-re-we* and *u-de-wi-ne* (R757).

## What Zolden had found before us

The preprint *Structure without Reading: a Reproducible Statistical
Framework for Linear A* (version 1.8, July 2026, on GitHub and in the
deposit by Zolden and Claude (Anthropic), *Linear A: a reproducible
statistical framework*, version 1.5, doi 10.5281/zenodo.21262274) has the eleven words of
three or more signs that both scripts write alike, and that chance gives fewer;
that the signs which are vowels in Linear B stand mostly at the beginning of
words in Linear A; and, on the wider of two samples, that signs which change at
the end of a word share their consonant more often than by chance (D. W.
Packard had counted this first, in 1974). `PAPER.md` cites it for all three.
(The script of R644 calls six forms of that work "hand-tested". They are the
outcome of a test of all words of three or more signs on the edition DĀMOS,
with rules fixed before it was loaded: I-JA-TE, I-TA-JA, PA-RA-NE and the
places PA-I-TO, SE-TO-I-JA and SU-KI-RI-TA; DA-I-PI-TA and KI-DA-RO are not
among them.)

## Terms and credits

The tables are "provided for research and verification purposes". Zolden's
`DATA_SOURCES.md` names what they were made from: for Linear A the edition
of L. Godart and J.-P. Olivier, J. Younger's web edition and G. Douros's
table, by way of lineara.xyz; for Linear B *The Knossos Tablets* (J. T.
Killen and J.-P. Olivier) and the edition of Pylos (E. L. Bennett and
others), by way of minoan.deaditerranean.com, and linearb.xyz. The tables
from SigLA (`sigla_docs.tsv`, `sigla_signs.tsv`, `divergences.tsv` and a
column of `dating.tsv`) are by Ester Salgarella and Simon Castellan, under
CC BY-NC-SA 4.0; see [`data/sigla/README.md`](../../sigla/README.md).

The licence of Zolden's repository, as of the commit that is pinned here:

```text
MIT License

Copyright (c) 2026 Zolden and contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

NOTE ON DATA: this license covers the source code and original text of this
repository. Derived data tables (corpus.pkl, underdots.tsv, lb_lexicon.tsv,
lb_name_slots.tsv, liber_tablets_index.json) are research databases built on
published scholarly editions; see DATA_SOURCES.md for provenance, credits and
the takedown policy. They are provided for research and verification purposes.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
