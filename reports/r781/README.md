# Does Linear A tell *e* from *i*, and *o* from *u*? (R781)

What stands behind the registered test `analysis/r781_e_and_i_o_and_u.py`, a small addition to R775: are the signs that
Linear B reads with *e* and *i*, or with *o* and *u*, mere variants in Linear A, as they could be if its language had
three vowels? It can only strike out this one view. `docs/R781_E_AND_I_O_AND_U_REGISTRATION.md` has the question, the
count and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `known_cases.json` | what the count gives for lists in known languages: rates, by language too; no word of a list | the program, with `--known-case`; the last two parts, `the reviewer's count` and `the last reader's count`, two others |
| `e_and_i_o_and_u.json` | the one registered run on Linear A, 1 January 2027, 02:40 UTC, right after that of R775 | the program, with `--registered` |

The run had been announced for 30 December 2026, not before 08:00 UTC. It was made two days later, since the allowance
of the AI system that does the work had run out; no file had changed.

## `known_cases.json`

Every row is a kind of list with its sounds in some state ("a third wrong"). The rates are "of 100 lists", every
language with the same weight.

- The kinds: *as they are* (first set: Linear B and 22 languages, on which everything was tried), *second set* (77
  more, counted once, when the rule was fixed), and lists *like Linear A* from 12 languages of the first set and 15 of
  the second: about its frequencies of signs, and as few plain vowels inside words. These are the ones to go by.
- `p` is the label that decides, by the larger of two p: `with all pairs`, and `without the pairs seen` (no pair of a
  sign with *e* or *i* and one with *a*). The other names are counts beside it. Each has five numbers: HOLD, the middle
  95% of HOLD if the languages are drawn again (two numbers), OPEN, NOT_SEEN. `r775` is the label of R775 for the
  vowels on the same lists, `with R775` both labels together: a row for each label of this count, a column for each of
  R775's.
- `each`: HOLD in every language. `languages`, `lists`: how many.
- `the reviewer's count`, the last part but one, is not made by the program: an independent reviewer counted these
  numbers with programs written for the review, on lists like Linear A from the same languages (27, or 15 where the
  part says so), and the program keeps them as they are. The registration says so wherever it uses them.
- `the last reader's count`, the last part, is not made by the program either. C. Tsirkas (*Auditing the Unread*,
  August 2026, 6.3) counted how much the vowels of neighbouring signs in Linear A hang together (mutual information,
  plain vowels among the others, every word as often as it stands), against vowels shuffled among all signs: with five
  vowels 1.33 standard deviations above chance (p 0.10), with *e* as *i* and *o* as *u* 0.34 below it (p 0.56). The
  last reader made the same count on new lists like Linear A and asked what this rule says of those in which both
  numbers stand, or nearly. *Five vowels*: lists as weak as that (below 1.7) among 972 with right sounds, and lists
  drawn to be so weak. *Mere variants*: every way to exchange the signs was taken for Linear B's own once. The words
  were counted once each, or as often as they might stand (some repeated by lot, two short ones very often). Three
  numbers are HOLD, OPEN, NOT_SEEN; `in words` is what the report prints.
- *three vowels, with the two cells seen*: every way to exchange the signs was taken for Linear B's own once; the rates
  are those of the ways in which *e* stands before *a* at most 0.7 times, and *a* before *e* at least 1.05 times, as
  often as by chance. Here a language weighs the more the more such ways it has. Like Linear A only 28 lists in three
  languages have any; the reviewer's trial (297 lists that have both numbers, 27 languages) takes its place in the
  registration.
- *vowels dealt anew*, *values by frequency alone*, *nonsense words*: lists in which the sounds say nothing.

More rows than in the registration, HOLD (its 95%) OPEN NOT_SEEN of 100:

|  | first set | second set | like Linear A, first | like Linear A, second |
|---|---:|---:|---:|---:|
| a fifth wrong | 34 (25-42) 23 44 | 47 (40-53) 23 31 | 22 (11-34) 18 60 | 25 (15-36) 21 54 |
| all wrong | 1 (0-2) 3 96 | 2 (1-4) 4 94 | <1 (0-1) 4 96 | <1 (0-1) 3 97 |
| three, a tenth wrong | <1 (0-2) 2 98 | 2 (1-2) 4 94 | <1 (0-1) 3 96 | 1 (0-2) 2 97 |
| the vowels shuffled | 1 (0-2) 4 95 | <1 (0-1) 3 96 | <1 (0-1) 4 96 | 0 (0-0) 3 97 |
| three, related words alike | 0 (0-0) 3 97 | 1 (1-2) 3 95 | <1 (0-1) 3 96 | 2 (1-4) 3 95 |
| four vowels (*e* = *i*) | 37 (23-52) 26 37 | 57 (48-67) 21 22 | 5 (2-8) 25 70 | 7 (4-10) 34 59 |
| four vowels (*o* = *u*) | 37 (26-48) 32 32 | 48 (39-57) 26 26 | 26 (12-43) 25 49 | 30 (15-47) 27 43 |
| third consonant | 21 (11-32) 27 53 | 36 (28-44) 28 37 | 3 (1-4) 20 77 | 4 (2-6) 21 75 |
| slips | 45 (33-57) 25 30 | 64 (56-72) 16 20 | 30 (14-49) 20 50 | 33 (18-48) 22 45 |
| seen, the label | <1 (0-1) 2 97 | <1 (0-1) 3 96 | <1 (0-1) 2 98 | no such list |
| seen, all pairs | 1 (1-3) 5 94 | 1 (1-1) 4 95 | 3 (0-19) 10 87 | no such list |
| seen, without | <1 (0-2) 3 96 | 1 (1-1) 4 95 | <1 (0-1) 2 97 | no such list |

*Slips*: in a tenth of all places of these signs stands the other sign of the pair. *Third consonant*: in every third
consonant the *e*- and the *i*-sign have changed places. *Related words*: a quarter of the words are forms of others
and spelled like them. *Seen*: the two numbers seen before (above), by the label and by each of the two counts alone.

The counts beside the label, HOLD of 100 lists like Linear A, both sets together:

|  | five vowels | mere variants | frequency alone |
|---|---:|---:|---:|
| the label (the larger p) | 54 | <1 | <1 |
| with all pairs | 61 | <1 | <1 |
| without the pairs seen | 60 | <1 | <1 |
| e and i alone | 34 | <1 | <1 |
| o and u alone | 0 | 0 | 0 |
| among similarly common signs | 57 | <1 | <1 |
| with the last place in the word | 62 | <1 | <1 |

R775's label for the vowels and this one, on the same lists; of 100, all / like Linear A. R775's own rates stand in its
registration:

| R775, this label | all right | a tenth wrong | three vowels | three, a tenth wrong | a third wrong |
|---|---:|---:|---:|---:|---:|
| HOLD, HOLD | 83 / 54 | 62 / 37 | <1 / <1 | 1 / <1 | 14 / 5 |
| HOLD, OPEN | 8 / 20 | 16 / 17 | 3 / 2 | 3 / 2 | 12 / 6 |
| HOLD, NOT_SEEN | 6 / 24 | 13 / 31 | 79 / 74 | 60 / 53 | 19 / 12 |
| OPEN, HOLD | <1 / 0 | 2 / <1 | <1 / 0 | <1 / <1 | 3 / <1 |
| OPEN, OPEN | <1 / 1 | 1 / 2 | <1 / <1 | <1 / <1 | 5 / 3 |
| OPEN, NOT_SEEN | <1 / <1 | 2 / 7 | 10 / 14 | 16 / 19 | 12 / 18 |
| NOT_SEEN, HOLD | <1 / 0 | <1 / <1 | 0 / 0 | <1 / 0 | 3 / <1 |
| NOT_SEEN, OPEN | <1 / 0 | <1 / 1 | 0 / 0 | <1 / <1 | 4 / 4 |
| NOT_SEEN, NOT_SEEN | 1 / <1 | 3 / 4 | 7 / 10 | 19 / 24 | 29 / 51 |

Of Linear A the known cases use sizes alone: how many words of each length, how often each sign occurs, and, reckoned
from print, how many plain vowels stand inside words (about 39; the lists like Linear A have 32 to 85, half of them
fewer than 49).

## What was tried on the first set and given up

- R775's three tables with this exchange (HOLD in 40 of 100 lists like Linear A with right sounds), the next vowel
  without the plain vowels (58, but 61 instead of 82 on lists as they are), the kind of the next sign, the sign before,
  the vowel two signs on, other weights, an exchange among all signs with *e* or *i*: nothing better.
- Another question: are TE and TI used differently at all? If not, their *places* could be dealt anew. This gave a
  false HOLD in 12 to 81 of 100 lists with three vowels in which related words are spelled alike.
- A second label for *a*, *i*, *u* by themselves: R775's own label, and its count with three vowels, say the same
  better.

## Sources and their terms

The lists are those of R775 (`reports/r775/README.md`, `reports/r775/languages.tsv`), local and not in the repository.
The program finds them by the variable `LINA_R770_LISTS`. What it makes on the way is kept in `raw_known/`, which is
not committed either. The words of Linear A are those of `data/corpus_2026_12_25/`, read as in R775.

## What to know before using the numbers

- A known list is made of names from one country, or of the words of a dictionary, in a language that is mostly modern,
  written as Linear B would write it. None is Linear A. No specialist has checked the lists or the spelling.
- Lists *as they are* have more signs with *e* and *o* than Linear A and more plain vowels inside words: they flatter
  the count. By C. Tsirkas's count even the lists like Linear A do: with right sounds their vowels hang together 4.5
  standard deviations more than by chance (the median), Linear A's 1.33.
- In lists with more than 10,000 ways to exchange the signs 999 of them are drawn by lot; else all are counted.
