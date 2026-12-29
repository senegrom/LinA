# R775, registered: do the sounds that Linear B gives the signs hold inside Linear A?

**This is a repetition.** At least five projects of 2026 have asked the same: do signs that share a consonant, or a
vowel, in Linear B behave alike in the words of Linear A? All four that asked it of the consonants found it, one of
them weakly; of the five that asked it of the vowels one did, and four did not. One should expect the same. New against
them: a vowel is shuffled only among the signs with one consonant, a consonant only among those with one vowel; a
hundred languages say what each answer is worth; the corpus is corrected; the design is public hours before the run.

Registered on 29 December 2026, before anybody who worked on this had made the count on Linear A, and published by
itself that evening. The one run is made on 30 December, not before 08:00 UTC. The commit that brings this file fixes
words, count, lines, sentences, program (`analysis/r775_sounds_inside.py`) and tests; a change after it is a new round.
The result will stand in section 75 of `docs/REEVALUATION_2026_09.md` and in `PAPER.md`, section 4, "Sounds".

## The question

Linear A, the script of Minoan Crete, cannot be read. But most of its signs look like signs of Linear B, which can, and
so they are given the sounds that they have there: *ti*, *ka*, *ro*. What speaks for this comes nearly all from
outside, from words that both scripts seem to write alike. Can Linear A itself say whether the sounds are right?

Each such sign stands for a consonant and a vowel. In nearly every language sounds have habits: some vowels like to
follow each other, some consonants seldom begin a word. So signs that share a sound behave alike in the words. We ask
twice: do signs that share a **consonant** in Linear B behave alike in Linear A's words, and do signs that share a
**vowel**? The yardstick is a shuffle, as with cards: the vowels are dealt anew among the signs with one consonant,
9,999 times. If Linear B's vowels sort the signs no better than shuffled ones, Linear A shows nothing of them. The
consonants likewise. The labels: **HOLD** (Linear A shows it), **NOT_SEEN** (it does not), **OPEN** (between).

## Who asked before, and what one should expect

*p* says how often shuffled sounds do as well as Linear B's, by luck alone:

| project | consonants | vowels | shuffled among similarly common signs |
|---|---:|---:|---|
| N. Correll, *Linear A Atlas* (December, doi 10.5281/zenodo.25705102) | 0.003 | 0.35 | yes |
| D. Bourdeau, *cyphersolver* (September) | 0.0005 | 0.0385 | no |
| T. Collins, *glypheion* (December) | 0.001 | 0.25 | no |
| KLaci, *decipher* (December, written down before its run) | 0.015; by the neighbours alone 0.36 | 0.69 | only in a check |
| J. Frąckiewicz, *linear-a-decipherment-lab* (December) | not asked | 0.16 | no |

All rest on one printed edition and are no independent witnesses. **So one should expect: the consonants HOLD or stay
OPEN, the vowels are NOT_SEEN.** A rough guide: on known lists on which Correll's published program gives about what it
gives on Linear A, our consonants are HOLD, OPEN and NOT_SEEN in 53, 17 and 30 of 100 cases, our vowels in 28, 15 and
57 (nine kinds of lists, from all sounds right to all wrong, each as often).

G. Goi (December, doi 10.5281/zenodo.25558310) counted like vowels of neighbouring signs (p 0.41), with nine known
lists of words beside, and asked first how many vowels may be wrong: what Linear B shows is still seen in 97, 80, 45
and 26 of 100 samples with 10, 20, 30 and 40 of 100 wrong. So the hundred languages are new here, not the question.

Older: D. W. Packard (*Minoan Linear A*, 1974, 73-74, 113) shuffled sounds among similarly common signs; pairs like
DA-TA-RA and DA-TA-RE speak for a common consonant, "certainly not that the vowels are a and e". L. Godart (1996, 719)
proposed to compare the neighbours of every sign in both scripts; M. Vrancianu (*aegean-scripts*) plans this test.
Frostbyrne (doi 10.5281/zenodo.25362262) finds that Linear A's signs keep the company of the same sound in Linear B.
**Not at hand:** J. Georgopoulos, thesis, Adelaide 1996, by its summary a comparison of both scripts by numbers (nobody
here has opened it), and G. M. Facchetti, *Kadmos* 38, 1999, 1–11, on signs by place.

## What has been seen already

Whole tables of this kind on Linear A stand in print, so parts of the answer are known.
- *For the vowels, from inside.* Signs with *e* stand last about twice as often as elsewhere (R461, R528, R757), so the
  last place does not count for the vowels. Correll prints *e* and *o* by place (10 of 100 first signs, 13 to 15 of
  inner ones), part of our second table. Of 13 signs before a *w*-sign 6 have *u*, of the others 18 of 100; a plain
  vowel follows *-i* or *-u* 6 times, by chance 16 (KLaci). Both lie in our third table, but were read when it was
  fixed. Of 71 signs with a stop before *r* or *s* 26 have the vowel of the next sign, by chance 18 (R767).
- *From outside.* With Linear B's sounds the words of the accounts have the mixture of sounds of Cretan place names;
  with the vowels alone shuffled, as here, one trial in 700 comes as near (R761, counted afterwards).
- *Against them.* Neighbouring signs have like vowels no more often than by chance (0.98 times: R528, R725, several of
  the projects), and signs with *i* do not prefer the place before JA (Packard; Vrancianu: 14 of 56, by chance 15; in
  Linear B, before *ja*, 76 of 122). The table of vowels by next vowels has p 0.10 (C. Tsirkas).
- *For the consonants.* Neighbouring signs seldom share one (0.65 times chance: R528, R725): so such pairs do not
  count. Signs with *n* seldom begin a word (Packard 1974, 83), with *q* often (Bourdeau): parts of our second table.
- *A trap, met before.* By this very shuffle, words that differ in one sign shared its vowel 1.26 times as often as by
  chance (p 0.0024), its consonant 1.97 times (p 0.0001; R687, on the uncorrected corpus); J. Frąckiewicz found both
  too. But in Linear A a sign's frequency foretells its vowel, KLaci warns: with the frequencies held 1.02 times is
  left for the vowels, 1.36 times for the consonants (p 0.016; R750).
- *Who saw what.* R418, R528 and R725 print such tables or parts. The first author read them with figures masked. The
  second author and the last reader saw, after the count was fixed, some of R528 (*e* rare before *a*, *a* common
  before *e*; vowels of first, vowels and consonants of last places), the last reader Vrancianu's vowels before JA too,
  the reviewer and the files' author what stands here, the lead the first and inner signs of the accounts by sound
  (R767). Nobody saw a sum or *p* of this test. All are runs of one AI system that knows Linear A from print.
- *How much does this foretell?* If the sounds said nothing and these facts had come by luck, the vowels would HOLD in
  about 3 of 100 cases, not in 1; the consonants in 3 to 5 (words that differ in one sign) or 5 (Correll's result).

## The words, the signs, the count

1. **Words.** The corpus of 25 December 2026, texts of every kind; whole words of two to ten signs by the reader of
   R767 (none broken, beside a lost sign or with an unreadable one, no word of account such as KU-RO; \*21F is QI).
   Every word counts once, 576. Of words of three signs or more that differ in the last sign alone, what they share
   counts once, and their last signs do not count, neither by themselves nor as a next sign (the sign before them stays
   an inner one): 541 are left (153 of two signs, 208 of three, 113 of four, 46 of five, 21 of more).
2. **Signs.** Those with a consonant and a vowel in Linear B: 50 signs in 1,426 places. RA₂, PA₃, TA₂, PU₂ and NWA are
   signs of their own with the sounds of RA, PA, TA, PU and NA. Plain vowels (AU as A) are never shuffled, but a sign
   may stand before them. A sign without a known sound counts for nothing, nor does the pair with it. (In Linear B's
   lists A₂, A₃ and AI count as A; RO₂, NWO, TWO, TWE, DWE, DWO, PTE have the sounds of RO, NO, TO, TE, DE, DO, PE.)
3. **Weights.** *n*: how many places of a sign count, first, inner and last. All its counts are divided by 1 + *n*/100
   for the vowels, by 1 + *n*/50 for the consonants, so that the commonest signs do not drown the others.
4. **Three tables for the vowels**, a row for each of the five: the vowel of the *next* sign, if that has a consonant
   too; the *place*, first or inner; the *kind* of the next sign (one with *j*, one with *w*, a plain vowel, another).
   **Two for the consonants**, a row for each of the twelve: the consonant of the *next* sign, if it is another one;
   the *place*, first, inner or last. A pair of *next* signs is divided by the numbers of both.
5. **One number for each table**: G = 2 × the sum over all cells of O × ln(O/E). O is what stands in the cell, E the
   sum of its row times the sum of its column by the sum of all. In the consonants' first table, whose diagonal is
   empty, E = a(row) × b(column) off the diagonal: *b* begins as the sums of the columns; then 12 times *a* is made so
   that the rows have their sums, and *b* so that the columns have theirs.
6. **The shuffle.** 9,999 times (numpy, seed 775) the vowels are dealt anew among the signs with the same consonant, or
   the consonants among those with the same vowel, and G is counted again; the kinds of next signs stay.
7. **The sum.** The 10,000 values of each table, the true one among them, are brought to mean 0 and standard deviation
   1 and added up over the tables. *p* is the share of the 10,000 sums that are as large as the true one or larger.
8. **The label**, one for each question. **HOLD** if *p* < 0.01: signs that share this sound in Linear B share
   something in Linear A; the groups are real, as groups, but single signs may be wrong. **NOT_SEEN** if *p* ≥ 0.05:
   Linear A does not show it, which does not say that the sounds are wrong. **OPEN** else: neither.
9. **Among similarly common signs.** Beside each label stands the same count with a stricter shuffle: of the signs that
   share the other sound, the commoner half (the larger, if their number is odd; ties by the alphabet) and the rarer
   half are dealt apart. A HOLD *stands there too* if *p* < 0.01 there as well. The texts say so; the label stays.

**Beside it**, without a label: each table alone; the vowels counted as three (*e* as *i*, *o* as *u*); with the last
place and pairs of one consonant; without weights; Haghia Triada, and the words found only elsewhere; tablets and
sealings alone; without what J. Younger marks as doubtful; Younger's own list; special signs written as the plain ones,
or left out; without JU, ZU and PA₃, proposals in Linear B too; without the signs in which two words of three signs or
more differ; without the signs with each vowel and each consonant in turn. And a list of single signs, for later work.

## The known cases

They use Linear A's sizes alone: how many words of each length, how often each sign occurs. A **list** has 541 words,
as many of each length, drawn by lot from names of persons and places, in Linear B's spelling. *First set*, on which
everything was tried: Linear B (one language, three lists) and 22 others, 40 lists each. *Second set*, counted when the
count was fixed: 77 more languages (40 with names, 4 with words of ancient texts, 33 with a dictionary), 20 lists each.
999 shuffles; all languages count alike; in brackets the middle 95% of HOLD if languages are drawn again. *Wrong*:
similarly common signs have exchanged their sounds two by two, each for another consonant and vowel.

| HOLD (its 95%) OPEN NOT_SEEN, of 100 | vowels, first set | consonants | vowels, second set | consonants |
|---|---:|---:|---:|---:|
| all sounds right | 95 (86-100) <1 4 | 91 (85-96) 7 3 | 98 (95-100) <1 1 | 92 (86-96) 6 3 |
| a tenth wrong | 86 (76-94) 6 7 | 65 (55-76) 18 17 | 93 (89-96) 4 3 | 75 (69-80) 13 12 |
| a fifth wrong | 67 (57-77) 15 18 | 43 (34-52) 23 34 | 80 (74-84) 12 9 | 53 (46-59) 22 26 |
| a third wrong | 34 (25-44) 21 45 | 19 (14-25) 20 61 | 43 (38-48) 22 35 | 26 (21-30) 21 53 |
| half wrong | 10 (6-13) 15 76 | 5 (4-7) 12 83 | 13 (11-16) 16 71 | 7 (6-9) 13 80 |
| all wrong | 2 (1-3) 7 91 | 1 (1-2) 5 93 | 5 (3-7) 9 86 | 1 (1-2) 6 93 |
| three vowels in the language (*e* = *i*, *o* = *u*), all sounds right | 77 (62-90) 8 15 | 100 (99-100) <1 <1 | 84 (77-90) 9 7 | 99 (97-100) <1 <1 |
| three vowels in the language, a tenth wrong | 57 (42-72) 16 27 | 93 (90-96) 6 1 | 66 (58-73) 15 19 | 90 (86-94) 6 4 |
| a third of the vowels alone wrong | 34 (26-42) 21 45 | 80 (70-89) 14 6 | 40 (36-44) 24 36 | 83 (77-90) 8 8 |
| the vowels alone shuffled | 1 (1-2) 4 94 | 73 (61-84) 17 10 | <1 (0-1) 4 95 | 75 (67-82) 14 12 |
| the consonants alone shuffled | 90 (80-98) 5 5 | <1 (0-1) 4 95 | 95 (91-98) 3 2 | <1 (0-1) 4 95 |

| no sound right: HOLD (its 95%), of 100 | vowels | consonants | vowels, among similarly common signs too | consonants, there too |
|---|---:|---:|---:|---:|
| nonsense words from Linear A's own sign frequencies | 3.2 (3-4) | 2.9 (2-3) | 1.3 | 1.2 |
| frequency alone, first set | 1.0 (0-2) | 0.3 (0-0) | 0.7 | 0.3 |
| frequency alone, second set | 1.4 (1-2) | 0.6 (0-1) | 0.7 | 0.5 |

*All wrong* gives more than shuffled vowels, since an exchange can give a whole group of signs another vowel, and it
stays a group (HOLD in 65 of 100 lists in Northern Selkup, 21 in the four ancient languages). Lists *like Linear A*,
with its frequencies of signs (12 languages of the first set), give HOLD with right sounds in 99 (98-100) of 100 for
the vowels and 88 (71-100) for the consonants, a third wrong in 21 and 18, all wrong in 2 and 1. *Nonsense words* are
made by lot from the frequencies of Linear A's 101 signs, so that no sign has a habit, and read with Linear B's sounds
(4,000 lists). *Frequency alone*: the k-th commonest sign of a known list has the sounds of the k-th commonest of
Linear A's 50, so that only this link is left (*a* common, *o* rare). (With 45, special signs put to the plain ones,
the vowels had a HOLD in 1.3 (first set) and 2.5 (second) of 100.) Luck alone would give 1. So the trap of frequency,
KLaci's warning, is narrowed, not shut, for the consonants too. Among similarly common signs it is nearly shut, and of
100 right lists with a HOLD 97 (vowels) and 99 (consonants) stand there too, of those like Linear A 86 and 99.

| spoiled lists, first set, 20 of each | vowels | consonants | frequency alone: vowels | consonants |
|---|---:|---:|---:|---:|
| *e* and *i* exchanged in the signs of every third consonant | 86 (76-95) 8 6 | 88 (80-94) 9 3 |  |  |
| a quarter of the words are forms of others | 92 (82-100) 3 5 | 81 (74-89) 11 8 | 1.1 (0-2) | 1.3 (0-2) |
| a formula: eight long words in eight forms each | 93 (83-100) 2 5 | 82 (74-90) 14 4 | 1.1 (0-2) | 0.4 (0-1) |
| a tenth of the words cut wrongly, a tenth joined | 95 (85-100) 1 4 | 92 (88-96) 6 2 | 1.3 (0-3) | 1.5 (0-3) |
| a tenth of all places misread | 92 (82-99) 3 5 | 81 (72-90) 13 6 | 2.8 (1-5) | 0.7 (0-1) |
| two languages, half and half | 99 (99-100) <1 0 | 95 (93-97) 4 1 | 1.1 (0-2) | 1.5 (0-3) |
| whole tablets of Linear B, 240 | 100 (100-100) 0 0 | 100 (100-100) 0 0 | 0.8 (0-2) | 0.8 (0-2) |
| all words of a text, 28 languages | 85 (71-96) 1 14 | 77 (59-91) 9 15 | 0.5 (0-1) | 0.2 (0-0) |

- **Two consonants in a row written otherwise** (R767's nine ways, 22 languages): right sounds HOLD in 78 to 100 of 100
  lists for the vowels, in 70 to 97 for the consonants, fewest where a stop before another consonant is left out.
- **Which languages do not show it** with right sounds? The vowels: Malagasy (none of 100 lists), Japanese (15), Navajo
  (65), Aleut (75), and in words of texts Basque, Ewe and Samoan. The consonants: Chukchi and Northern Selkup (none),
  Fijian (15), Akkadian (30), Ossetian, Navajo, Kinyarwanda, Ewe, Arabic and Japanese (40 to 60).
- **Three vowels.** "Linear A has a 3-vowel system, using a, u, and i" (T. G. Palaima and E. Sikkenga 1999, 603);
  Packard weighed it (1974, 114); Tsirkas (p 0.56), Goi (0.21) and Correll tried it. If the language does not tell *e*
  from *i* and *o* from *u*, the vowels HOLD less often even with right sounds (above). A count beside the others,
  *added when the second set had been counted*, tells this reason from the rest:

| the vowels counted as three: HOLD (its 95%) OPEN NOT_SEEN, of 100 | first set | second set | like Linear A |
|---|---:|---:|---:|
| all sounds right | 79 (64-92) 9 12 | 82 (74-89) 11 7 | 91 (75-100) 6 4 |
| three vowels in the language, all sounds right | 90 (80-99) 4 5 | 96 (93-98) 3 1 | 97 (92-100) 3 0 |
| three vowels in the language, a tenth wrong | 76 (63-88) 11 13 | 81 (76-86) 11 8 | 88 (78-96) 7 5 |
| a third wrong | 18 (11-25) 17 65 | 20 (16-24) 20 60 | 14 (9-22) 16 69 |
| the vowels shuffled | <1 (0-1) 3 96 | <1 (0-1) 4 96 | <1 (0-1) 3 96 |

  NOT_SEEN with five vowels but HOLD as three speaks for three vowels and few wrong sounds: 4 of 100 lists with three
  vowels do this if all sounds are right, 5 if a tenth are wrong, of the lists with five vowels fewer than 1. NOT_SEEN
  as three too speaks against it: of 100 lists with three vowels and a tenth wrong 9 do this.
- **What is known of Linear A already.** The two facts against the vowels (like vowels of neighbours at 0.93 to 1.03
  times chance, *-i* before *j* at 0.6 to 1.4) come together in 2 / 7 of 100 lists with right sounds, in 6 / 11 with
  three vowels and a tenth wrong, in 10 / 15 with a third wrong, in 22 / 32 with all wrong (all / like Linear A). So
  they speak against a simple transfer of all vowels to a language with five, if Linear A spells like Linear B. The
  count can still tell: of lists with both, by kind, the vowels HOLD in 80 to 100 of 100 with right sounds, in 26 to 47
  with three vowels and a tenth wrong (NOT_SEEN in 38 to 58), in 10 to 32 with a third wrong, in 1 to 4 with all wrong.

## What each outcome is worth

| consonants, vowels | all right | tenth wrong | three vowels, tenth wrong | third wrong | consonants alone right | vowels alone | none | A | B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HOLD, HOLD | 89 / 87 | 68 / 61 | 59 / 61 | 10 / 5 | <1 / <1 | <1 / 1 | <1 / 0 | over 1,000 | 7.5 |
| HOLD, OPEN | <1 / <1 | 3 / 9 | 13 / 18 | 5 / 3 | 4 / 2 | <1 / 0 | <1 / 0 | 17 | 0.35 |
| HOLD, NOT_SEEN | 1 / 0 | 2 / 4 | 18 / 15 | 8 / 10 | 70 / 66 | <1 / 0 | 1 / 1 | 1.5 | 0.20 |
| OPEN, HOLD | 5 / 10 | 12 / 13 | 3 / 2 | 9 / 4 | <1 / <1 | 4 / 4 | <1 / 0 | 36 | 0.94 |
| OPEN, OPEN | <1 / <1 | <1 / 1 | 1 / <1 | 5 / 4 | <1 / <1 | <1 / 0 | <1 / <1 | 1.0 | 0.11 |
| OPEN, NOT_SEEN | <1 / 0 | 1 / <1 | 1 / 2 | 7 / 14 | 14 / 15 | <1 / 0 | 5 / 4 | 0.15 | 0.11 |
| NOT_SEEN, HOLD | 3 / 3 | 12 / 8 | 2 / <1 | 21 / 11 | <1 / 0 | 90 / 84 | 4 / 2 | 2.0 | 0.35 |
| NOT_SEEN, OPEN | 0 / 0 | <1 / 2 | <1 / <1 | 12 / 14 | <1 / <1 | 3 / 10 | 8 / 4 | 0.03 | 0.02 |
| NOT_SEEN, NOT_SEEN | <1 / 0 | <1 / 1 | 1 / <1 | 23 / 35 | 11 / 15 | 2 / 2 | 81 / 88 | 0.01 | 0.02 |

Of 100 lists, all / like Linear A; *none*: all wrong. **A**: how many times as often it comes if nearly all are right
(all, or all but a tenth, half and half) as if none is (its labels' chances multiplied); **B**: as if a third is wrong.
- **Consonants HOLD, vowels NOT_SEEN**, which the others lead one to expect, would say: most consonants hold. It would
  not say why the vowels are not seen: the language has fewer, a part is wrong (a third of the vowels alone wrong gives
  it in 31 of 100, half in 61), it is one of the few that do not show them, or its spelling hides them. That the
  consonants alone are right is a case for the table, not a likely one: a sign was borrowed as a whole syllable.
- **Both HOLD**: most sounds are right; a third wrong gives it in 10 of 100, no sound right almost never. **Consonants
  HOLD, vowels OPEN** is commonest with three vowels. **Vowels HOLD, consonants NOT_SEEN**: rather right vowels than
  none, but frequency gives it too. **Both NOT_SEEN**: wrong sounds, or a language with few habits.

## What will be written

The labels choose the parts; the program fills the curly brackets, the rates from all hundred languages. {c} and {v}
count Linear B's own sounds among the 10,000, so that neither is below 1. After HOLD and NOT_SEEN, section 75 says too
what the count with three vowels adds (above), and that "only the consonants are right" is a case for the table.

**For the record** (at most 120 words): "Do signs that share a consonant, or a vowel, in Linear B behave alike in
Linear A's words (what follows, where they stand)? Shuffled consonants do as well as Linear B's in {c} of 10,000
trials, shuffled vowels in {v}."
- *Consonants.* HOLD: "Signs that share a consonant do, as others found, also among similarly common signs;" (or "…do,
  though not among similarly common signs;" if it does not stand there) OPEN: "For a shared consonant it stays open,
  though others found it;" NOT_SEEN: "For a shared consonant it is not seen, though others found it;"
- *Vowels.* HOLD: "signs that share a vowel do, also among similarly common signs; most others did not find this." (or
  "…do, though not among similarly common signs; most others did not find this.") OPEN: "for a shared vowel it stays
  open." NOT_SEEN: "for a shared vowel it is not seen, as most others found."
- *How often.* "Of 100 lists in known languages, {right} give this answer if all sounds are right, {second}, {last}."
  The second number, if the consonants HOLD and the vowels do not: "{x} with three vowels and a tenth wrong"; else:
  "{x} if a third are wrong". The last: "{x} if only the consonants are right" (or "vowels", whichever have the better
  label); if the labels are alike: "{x} if no sound is right".
- *Added.* With an OPEN: "(Open: 100 to 499.)" With a NOT_SEEN of the vowels: "Some vowels may be wrong, or the
  language has fewer, or no such habits, or its spelling hides them." Of the consonants: "Some consonants may be wrong,
  or the language lacks such habits, or its spelling hides them." Of both: "Some sounds may be wrong, or the language
  has fewer vowels, or no such habits, or its spelling hides them." If both HOLD: "A shared sound is the simplest
  reason." With a HOLD: "No single sign is proven."

**For the short paper** (at most 45 words):
- *Consonants.* HOLD: "Signs that share a consonant in Linear B behave alike in Linear A (p = {c}), as others found."
  (or "…, though not among similarly common signs.") OPEN: "Others found that signs sharing a consonant in Linear B
  behave alike in Linear A; here it stays open (p = {c})." NOT_SEEN: "Others found that signs sharing a consonant in
  Linear B behave alike in Linear A; we did not (p = {c}), though {rc} of 100 lists in known languages show it."
- *Vowels.* HOLD: "Signs that share a vowel do (p = {v}; R775)." (or "…, though not among similarly common signs.")
  OPEN: "For a shared vowel it stays open (p = {v}; R775)." NOT_SEEN: "A shared vowel does not show (p = {v}); {rv} of
  100 lists in known languages show it, {few} with three vowels, one sound in ten wrong (R775)." After an OPEN, or a
  HOLD that does not stand there: "A shared vowel does not show (p = {v}); {rv} of 100 lists in known languages show
  it, fewer with three vowels (R775)."
- *Both NOT_SEEN:* "Others found that signs sharing a consonant in Linear B behave alike in Linear A; we did not (p =
  {c}), nor for a shared vowel (p = {v}); {rc} and {rv} of 100 lists in known languages show it (R775)." *Both HOLD*,
  at the end: "That proves no single sign."

## Weak spots

- **HOLD leaves room for wrong signs:** with a fifth wrong it still comes in 57 to 80 of 100 lists for the vowels, in
  43 to 53 for the consonants. **NOT_SEEN has four readings:** wrong sounds, fewer vowels, no habits, another spelling.
- **What else can make groups?** If the signs with *e* and *o* were those of a second language's words in the archives,
  the vowels would HOLD in 12 of 100 lists with no sound right. Signs in two forms (RA, RA₂) give a false HOLD of the
  consonants in 4, signs taken for one another in 1 to 3. If common and rare signs like different places, nonsense
  words give a HOLD of the vowels in 4 to 9 (the reviewer's count).
- **One sound left out.** Of 100 right lists with a HOLD of the vowels 6 (like Linear A 27) are NOT_SEEN without the
  one vowel that matters most to them, of the consonants 10 (15) without one consonant. So a HOLD that is lost without
  *e* need not rest on *e* alone; this stands in the report only.
- **The vowels' third table** takes *j* and *w* from Linear B; if they are wrong it says nothing, but nothing false.
- **The known languages** are mostly modern, their lists names or dictionaries, spelled by one program and checked by
  no specialist. **There are only 50 signs**; half as many words again, from broken ones, would hardly help.

## The files

sha256 with line ends LF. The program does not count if one has changed, if the run has been made, or before its time.
*Local* files are not in the repository (`reports/r775/README.md`). After the run the second and the fifth change.
(numpy 2.4.6; another version may shuffle otherwise, which moves *p* a little.)

| file | sha256 |
|---|---|
| `analysis/r775_sounds_inside.py` | `5810b42428bd2124ba7d89199bd639d37c48eb6a4cd113a937b54a41053700a5` |
| `analysis/r775_sounds_inside_results.txt` | `aed7ae2da71680c77502329aa6adbbf4d47668b71a7d603285e2a6fbab09586b` |
| `reports/r775/known_cases.json` | `be77109cc3ef643d55a4acf0fffd2878876d1859acdb11c06792fe5e8b427111` |
| `reports/r775/languages.tsv` | `7579a77b9d4d84e0cf83e429ac2468b7ba463522ae49555e7b7109010b9f5576` |
| `reports/r775/README.md` | `4b9f5828b2ed486cd471e20ce64dac096e1ee83a7392004e352fd98b904d55cd` |
| `tests/test_r775_sounds_inside.py` | `62ddbda5aa6ce7cfa85c021fe74fdbfc87be9a284cf5c8910b877eba06a18753` |
| `analysis/r767_two_consonants.py` | `bdf135d0fd9b302832b9313041e5fe564e3bbd051a7c0e623749d57fcbef0758` |
| `analysis/r761_words_and_towns.py` | `ae27677c010e310765955def3ab60205d40a927425b4f1dd498c8c7580e76550` |
| `analysis/r767_after_the_run.py` | `1125d9e9cb7c299622c5509e69f913c67d12f6b2edc80cfe133919aefe692139` |
| `analysis/r758_clear_readings_alone.py` | `499062883d3d5770b0728b1227b9429deee953d3562a4fcaf4601a5d756a53d1` |
| `analysis/r774_phaistos_disk.py` | `c62fd7bd9b10d6da1d859facd64debd959e5f5a0046a47d565848399ad0de259` |
| `data/external/zolden/underdots.tsv` | `0de333643e8e16da28cc640dfe5d092b353f6c90ca513034038da577e880faa3` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `HTtexts_wayback_2023_last.html`, local | `5768f1bddca5b81ee8e8e041bf9fda0af0a5a7be9b5e3ad9a1d3fc8e1b71df92` |
| `misctexts_wayback_2023_last.html`, local | `aa07209ba7ab2a9c00548df44ebb1e1128fa0ceb973dee65b90891e4ae50340d` |

## The lead's expectation

The consonants: HOLD in 60 of 100 cases, OPEN in 17, NOT_SEEN in 23. The vowels: HOLD in 18, OPEN in 14, NOT_SEEN in
68. The likeliest pair is HOLD and NOT_SEEN (about 42 of 100). I would take it to mean that the consonants of most
signs were taken over with their sounds, and would not take it as a sign that the vowels are wrong: a language with
three vowels gives it too. What would surprise me: both NOT_SEEN (8 of 100), or the vowels alone.

## How the design was made

The lead tried the idea on known languages. An author found and mended faults: "a third wrong" was a sixth; of words
that differ in the last sign the first in the alphabet was kept; common signs drowned the others; the last place and
pairs of one consonant, known to speak for the sounds, went out. The count is still this author's. A second one made it
again from the text alone and got the same, found that in the trials the kind of the next sign had kept its consonant
in an exchange, made the known cases anew, then counted the second set. (A test had drawn one list of 68 of its
languages.) An independent reviewer counted a third time, with the same result, and found faults in what the outcomes
were said to mean: a sentence could be read as its opposite; three vowels, the best-known reason for a NOT_SEEN, were
missing; "by *e* alone" would have stood beside 4 to 27 of 100 right lists; frequency was said not to touch the
consonants; R761 and Goi were left out. What stands here on three vowels, no sound right, similarly common signs, one
sound left out and the two facts was counted after the second set. A last reader made count and known cases once more,
with the same results, and found R687 left out and a sentence for the paper that could be read as its opposite.
