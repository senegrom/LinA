# R761, registered: are the words of the accounts built like the names of Cretan towns?

Registered on 25 December 2026, before the words of Linear A were held against the towns. The commit that brings this
file fixes the design, the program (`analysis/r761_words_and_towns.py`), its tables and its test. A change after it is
a new round.

## The question

The tablets of Knossos are in Greek, but most of the Cretan towns that they name (*pa-i-to*, *tu-ri-so*, *ru-ki-to*)
have names that are not Greek. The words of Linear A's accounts can be sounded out with Linear B's values. Two lists
of words of one language use the signs of a syllabary about equally often, at the beginning of words and inside them;
lists of two languages do not. Do the words of the accounts use them as the names of the Cretan towns do, and not as
Greek does? The answer concerns the list as a whole and no single word.

## Who asked before

- R. J. Firth (*Minos* 27–28, 1993, 83–100; 39, 2016, 379–400) fitted the names of persons at Knossos as a mixture of
  Greek names and of words like Linear A's, by consonants and plain vowels: 57% Greek (2016, 383, table 3); the names
  of Cretan places, by his second way, 0.5% (399, table B2). He tried it on groups that specialists had judged, not on
  another language: "non-Greekness is effectively defined by the lack of alignment to the Greek frequency array"
  (385).
- That some places are written alike in both scripts is an old argument for the sound values (Steele and Meißner 2017,
  table 6.4); it rests on single names. J. M. Jiménez Delgado (*Ariadne* Suppl. 5, 2024, 433–448) compares the endings
  of names.
- This project asked about the beginnings of words (R692, R701, R704, R748), their ends (R690, R706), whole words
  (R644, R696, R751) and single places (R466, R509). New are the vowels, the list of towns, and a scale tried on known
  cases.

## What has been seen already

- Nobody who worked on the design has computed T, W or N (below) for Linear A. Its reviewer and a last reader looked
  for traces of them and found none.
- The nearest thing to the outcome in print is Firth's own answer: the names of shepherds near Phaistos that are not
  Greek have Haghia Triada's shares of consonants and plain vowels, and so, for the most part, have those near
  Tylissos and Knossos (2016, 392–393, table 15; `PAPER.md`, section 4, quotes it).
- About half of T could be worked out from his tables 1, 4, 13, 14 and 17 (Linear A's consonants) and 16 (the plain
  vowels that begin its words). The author of the design had read them before the lines were drawn, and the reviewer
  has seen them. Whoever made the files ready saw three rows of table 4, after the rules had been fixed; the last
  reader saw table 16, the last number of table 1 and three shares (*d*, *s*, *w*) in the author's notes; whoever made
  the last mends saw no number, only that by table 16 no word of Haghia Triada begins with a plain *e*. For the lead
  see the end.
- Also known: signs with *o* are rare, and `PAPER.md`, section 4, gives the share of *e* before the last sign. 14% of
  the words at Haghia Triada and 36% of those elsewhere begin with a plain vowel (R750; Firth 2016, 393, has 15 and
  36%); in other signs the two hardly differ (a reviewer's count: `docs/REEVALUATION_2026_09.md`, section 46, lead
  15). The words begin more like Linear B's names than like its other words (R748; open again since R757).
- The words found only at Knossos differ from those found only at Pylos in the direction of Linear A's consonants
  (same section, lead 14). R759 has since weakened this: it holds for the names of persons and not for all words, and
  it is no evidence of a Minoan origin, since the names of Thebes and Mycenae pass the same test.
- The distances of all 106 languages had been printed once before any line was drawn (500 and 800 at first). The lines
  of 600 and 900 were then set without the languages kept for the trial.
- Most specialists will expect a yes.

## The data

Linear A is the current corpus: tablets, bars and lames; words of two signs or more, each once, and of words of three
signs or more that differ only in the last sign, one. Left out are broken words, words with a lost sign beside them
(also where only the line of text has the break), words with an unread sign or with a sign for a vessel, a spice or
wine (PU-VIN), the words of account (KU-RO, PO-TO-KU-RO, KI-RO, SA-RA₂), and five words that stand in one of the three
lists (KA-PA, PA-I-TO, KA-TI, TE-KE, TO-ME). Doubtful words count. That leaves 394 words. Twelve of them (\*301-NA,
\*86-KA and others) have no sign of known sound before the last and cannot count, so that 382 do: 262 at Haghia Triada
and 120 found only elsewhere. In 33 of these a sign without a known sound is passed over. The head of the program has
the rules in full.

Linear B gives three lists (`analysis/r761_linear_b_lists.py`, from a local copy of linearb.xyz):

- TOWNS, 79 places of Crete on the tablets of Knossos, each with its source (29 in Firth's table 11, after A. L.
  Wilson 1977; three with the site's gloss alone; 12 with a doubt or a remark). They are called towns for short:
  *di-ka-ta* is Mount Dikte, *da-da-re-jo* a sanctuary, *sa-pa-ka-te-ri-ja* perhaps animals for sacrifice. Two
  (*\*47-da*, *\*47-so*) have no sign of known sound before the last, so that 77 count.
- WORDS, 466 words of the Greek accounts that are no names.
- NAMES, 99 names of persons at Pylos that are Greek beyond doubt. The author of the design judged this, by the
  elements of compounds and by eye; no specialist has. Two more are out again: *sa-ke-re-u* had come in by a false
  match (its dative *sa-ke-re-we* looks like a name in *-ke-re-we*), *a-ke-re-we* perhaps too. With them the towns lay
  at 1,369 from the names, without them at 1,456: the list is so short that two names matter.

## The count and the label

A word is taken without its last sign, where Greek has its endings. Of first signs and of inner signs it is counted
how often each consonant comes (13 rows; the plain vowels are one) and each vowel (*a*, *e*, *i*, and *o* with *u*). A
special sign counts like the plain one (RA₂ as RA, AU as A, NWA as NA). To every count 1/4 is added, so that a sign
which one of two lists lacks does not weigh too much. (By a side count that is not in the files, T would be 7 to 103
larger without it in the known cases of Linear B, and one of them, the other names of Pylos, UNDECIDED and not MIXED.)
G says how badly one set of shares fits two lists of n and m words (the likelihood ratio over the four tables of
counts); G0 is its mean when the same words are dealt at random into two such lists 2,000 times. Their distance is

    D = 1000 × (G − G0) × (1/n + 1/m)

as a whole number, from which the label is read. Two halves of one list lie at about 0. In other languages two lists
of one language lie at about 250 to 270 (the middle of many cases; the sentences call it the usual distance), of two
related languages at 1,300 to 1,600, of unrelated ones at about 2,200. T, W and N are the distances of Linear A's
words to TOWNS, WORDS and NAMES.

| label | when |
|---|---|
| ONE_KIND_WITH_THE_TOWNS | T is 600 or less, and W and N are both 900 or more |
| MIXED_OR_NOT_SPECIFIC | T is 600 or less, but W or N is below 900 |
| ANOTHER_KIND | T is 900 or more, whatever W and N are |
| UNDECIDED | T lies between 600 and 900 |

Printed beside it, without weight: p, the share of other languages that lie as near to the towns (one added to both
numbers, so that p cannot fall below 0.0094, 1 of 106; it has this value at any T below 749); the same count for
Haghia Triada, for the words found only elsewhere and on clear readings (but see the additions below); T by the
consonants and by the vowels alone; T without a tenth of the words, and of the towns; the distances to the 67 towns
without a doubt or a remark, to the names of persons at Knossos (Greek beyond doubt, and the others), and to the other
names and the places of Pylos.

## The known cases

All of them stand in `reports/r761/known_cases.txt`; the program makes them again with `--known-case`.

- **Linear B.** In the place of Linear A's words Greek words are ANOTHER_KIND in all of 200 samples of 382 words, and
  so are, as whole lists, the Greek names of Pylos (T 1,456) and Knossos (1,626) and the places of Pylos (1,177). The
  names of persons at Knossos, Cretan and Greek ones together, are MIXED in all samples (the whole list: T 117, W 492,
  N 648). Greek words against 77 names of Pylos, with the towns for the foreign lists, are ONE_KIND in 98 of 100
  samples, against 77 places of Pylos in 82 (1,000 samples each).
- **Other languages** (NorthEuraLex 0.9, Dellert and others 2020, in Linear B's spelling by the rules of R748). Up to
  382 words of a language that are no nouns stand for the accounts (40 of the 93 languages have only 250 to 381), 77
  of its nouns for the towns, and for Greek an unrelated language, drawn so that it lies at 900 or more from these
  nouns. ONE_KIND comes in 82 of 100 cases in the 41 languages kept for the trial (95% range 72 to 91, and 62 to 95 if
  whole families are drawn again, since there are only 8), in 89 in the 52 on which the lines were drawn, and in 79
  and 86 with a foreign language as near as Greek is to the towns. If the signs of a tenth of the text have one wrong
  value each, it is 75 (65 to 84), with a fifth 61.
- **False alarms.** At 600 or less lie 0.2 to 1.0 of 100 pairs of unrelated languages, 9 to 11 of related ones, and
  none of 2,100 lists from 105 languages against the real towns (the nearest 749; only 1,092 of these lists are
  different ones, since a language with no more words than Linear A gives the same list ten times). One language gives
  ANOTHER_KIND in 5 of 100 cases, with a fifth of wrong values in 15.
- **Mixtures.** With half of the words from the language that stands for Greek, ONE_KIND comes in 7 of 100 cases at
  most; with a quarter in 58 to 65, or in 27 to 34 if that language is as near as Greek. With half from a third
  language it comes in 41 to 53: the rule does not see that.
- **Weak spots.** With the three real lists ONE_KIND has no known positive, because no list in Linear B but the towns
  themselves is Cretan beyond doubt. The nearest are 99 names of Knossos that specialists take to be nearly all not
  Greek (of two signs, or in *-i*; Firth 2016, 382, table 2): they come out as MIXED (35, 540, 1,043), but 84 of them
  have two signs, so that one sign counts. Hebrew and Arabic are recognised in 7 and 10 of 100 cases only; 37 and 20
  come out as ANOTHER_KIND. The vowels are hardly tested: dealt anew within the rows of consonants, they still give
  ONE_KIND in 39 to 40.

## What will be written

The program puts the numbers in. The sentence goes into section 4 of `PAPER.md`; section 6 there counts the round
among the tests fixed beforehand, whatever comes out. No other claim of the paper changes.

- **ONE_KIND_WITH_THE_TOWNS:** "In how often their signs occur, read with Linear B's values, the words of the accounts
  are as near to the names of 77 Cretan places on the tablets of Knossos as two lists of one language are to each
  other (distance T; of 105 other languages none is nearer than 775 on average), and far from Greek words (W) and
  names (N). Related languages look the same in about one case of ten, and a list of which half is from a third
  language in about half of the cases. This is a likeness of whole lists: it names no language, reads no word, and
  does not show that the vowels are read rightly."
- **MIXED_OR_NOT_SPECIFIC:** "In how often their signs occur, read with Linear B's values, the words of the accounts
  are near to the names of 77 Cretan places on the tablets of Knossos (distance T), but at least one of the two Greek
  lists is not far either (words W, names N; the usual distance of two lists of one language is about 250, of two
  unrelated languages above 2,000). The names of persons at Knossos, Cretan and Greek ones together, give the same
  picture. So this does not tell of what kind the words are."
- **ANOTHER_KIND:** "In how often their signs occur, read with Linear B's values, the words of the accounts are as far
  from the names of 77 Cretan places on the tablets of Knossos as lists of two languages are from each other (distance
  T; from Greek words W, from Greek names N; the usual distance of two lists of one language is about 250, of two
  unrelated languages above 2,000). Two lists of one language lie at 900 or more in 5 of 100 cases, in Hebrew and
  Arabic in 29, and in 15 if the signs of a fifth of the text have a wrong value. So the words, the values or the
  habits of spelling differ; the count cannot say which."
- **UNDECIDED:** "Whether the words of the accounts are built like the names of 77 Cretan places on the tablets of
  Knossos could not be decided (a count fixed beforehand: distance T, between the lines of 600 and 900; the usual
  distance of two lists of one language is about 250, of two unrelated languages above 2,000)."

Three additions, each under its own condition only:

- ANOTHER_KIND, and C, the distance to the towns by the consonants alone, is 200 or less. Of lists that lie at 900 or
  more this holds for 94 of 170 of one language with wrong vowels, for one of 465 of an unrelated language and for 21
  of 993 of a related one. In the place of the sentence's last part, from "So the words", stands: "By the consonants
  alone the words and the names of the places are near to each other (C), so that it is the vowels that differ."
- Haghia Triada has T of 600 or less and the words found only elsewhere have 900 or more, or the reverse (3 of 930
  cases with one language): "The words of Haghia Triada and those found only elsewhere do not agree (distances T of
  the one and T of the other); two parts of one list lie so far apart in fewer than 2 of 100 cases. So the answer for
  the whole list does not hold for each of the two."
- Clear readings alone (327 words, without what is marked in R758's table) give another label (with one language in 4
  of 100 cases): "On clear readings alone (by J. Younger's marks of doubt, not by those of the printed edition) the
  distances to the places, to Greek words and to Greek names are T, W and N, which would give another answer (that
  answer in words), so that this one is not firm." That answer is, for the four labels in their order, "near to the
  places and far from Greek", "near to the places, but a Greek list is not far either", "far from the places" and "not
  decided".

## What it cannot show

A likeness in the shares of signs is not a language, as the false alarms and the mixtures show. Names of places can be
older than the language of those who live there, and ANOTHER_KIND can mean that as well. The towns were written by
scribes used to Greek, the accounts by others; their habits of spelling may differ. The lists of the other languages
hold no names of places.

## The files

sha256 with line ends LF; the program does not count if one of them has changed.

| file | sha256 |
|---|---|
| `analysis/r761_words_and_towns.py` | `ae27677c010e310765955def3ab60205d40a927425b4f1dd498c8c7580e76550` |
| `analysis/r761_linear_b_lists.py` | `922b976e06e49e37031d606f33358a9dcb9de6f860883ec1f22eea839c7521e1` |
| `analysis/r758_clear_readings_alone.py` | `499062883d3d5770b0728b1227b9429deee953d3562a4fcaf4601a5d756a53d1` |
| `reports/r761/towns_of_crete.tsv` | `2175d06b30434c6ea45f64adffc6abe666a304d95273e0c8107135d16c1206c9` |
| `reports/r761/linear_b_lists.tsv` | `f3f81aeb17ba809b6040106c310927145c4b4c86e679c996f0ea991773f0a9d5` |
| `reports/r761/languages_and_the_towns.tsv` | `b8e7c452c21631e29c7074bc1bfe0a5730409cdaf1bd26b9aa407793704233c5` |
| `reports/r761/known_cases.json` | `93241bb0c06cb44b187352f2ce93f0bf45f901e1e346d995317bbd3576f18646` |
| `data/corpus_current/linear_a_current.json` | `67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17` |
| `data/external/zolden/underdots.tsv` | `0de333643e8e16da28cc640dfe5d092b353f6c90ca513034038da577e880faa3` |
| `tests/test_r761_words_and_towns.py` | `8d422a63449b69576a63bf1d0ee3bb248463b5b6e85211cc21d9405da134e2c3` |

## The lead's expectation

The lead expects ONE_KIND_WITH_THE_TOWNS, but with little confidence (about two in five); next likely is UNDECIDED,
because Linear A has few signs that are read with o. The lead has not worked out any part of T from Firth's tables and
has seen no distance.

## How the design was made

The first design asked only whether T is 600 or less. An independent reviewer, with a program of their own that gave
the same distances, had nine points; all were taken. The names of persons at Knossos, which are Cretan only in part,
would have passed; six of 80 words were no towns, and five towns were missing; the power had been overstated; a second
question was dropped, since Linear B alone answers it. Then the second side of the rule was tried with a language as
near as Greek. A last reader, again with a program of their own and the same results, had 21 points; all were taken.
PU-VIN had counted as a word; one known case had been a lucky draw (90 of 100 samples for the places of Pylos); one
rate was wrong and one was missing; not all that had been seen was told; and the test let some faults pass.
