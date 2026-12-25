# R760, the design: do the words of one tablet end alike?

Finished on 25 December 2026 as the text of a registered test, and never registered. Before the commit the count ran
once on Linear A by accident (see "What has been seen already"). Nobody saw its outcome, but a part of it could be
inferred. So this is no test fixed beforehand, although nothing in the rule was changed afterwards: the outcome is
reported as counted afterwards (`docs/REEVALUATION_2026_09.md`, section 57). The text stands as it was, but for these
lines, the words "counted afterwards" in the sentences, the paragraph on where they go, and the last sections.

## The question

A list of Linear B often holds one kind of word, or words in one case: nine towns with *-de*, "to"; smiths; the men of
one trade. So two words of one tablet share their last sign more often than chance gives. What the endings of Linear A
mean, nobody knows. But whether they go with the list in which a word stands can be counted without sounds and without
meanings. If they do, the end of a word carries something that belongs to its list.

## Who asked before

- On single tablets it has been seen. The three words of HT 104 end in "lo stesso suffisso o desinenza –TI" (B.
  Montecchi 2019, 203). J. Younger notes on his website (state of 2023) that the names on HT 28 "almost all end in -a",
  and that two words on HT 20 end alike.
- Y. Duhoux (1978, 126, after Davis) and B. Davis (2025, 46–48) argue for suffixes from pairs of words that differ at
  the end. Davis (*The Undeciphered Aegean Scripts*, 2026, 171–204) looks for affixes by counting, after D. W. Packard
  (1974) and with Linear B as the control; by its table of contents it goes by places in the word, not by tablets. That
  book was not at hand, nor were Packard (1974) and I. Schoep (2002).
- This project has asked about single endings (R510, R625), about the last sign and the one before it (R706), and about
  words that share all but the last sign (R690, R698); not this.

## What has been seen already

- **An accident.** On 2026-12-25, when the rule, the program, the known cases and this text were finished, a check of
  the tests started the count on Linear A in a throwaway copy. Its report was not printed and was deleted with the
  copy: nobody has seen a number, a word or the label. But from the tests that passed beside it, it follows that the
  label is not ENDINGS_GO_WITH_THE_LIST. Nothing has been changed since then but this paragraph, the first lines of
  this file and the test that had allowed it.
- Before that nobody who worked on the design had counted on Linear A whether words of one tablet share their last
  sign. But the lists are no secret: they stand in print and in this project's editions.
- Thirteen tablets are left out, because likeness or its lack had been noted or remembered before the run: HT 104, HT
  28 and HT 20 (above; five names of HT 28 were seen, no two with the same last sign); HT 9 and HT 13 (none alike on
  the sides looked at); HT 31 and TY 2 (words of theirs stand side by side in a list of R750); HT 119 and HT 89 (two of
  six in -TU; none of three); and, from memory of the print, HT 117 and HT 88 (three and two in -RE), HT 86 and HT 95
  (two of six in -RU). Most of them have words that end alike, so that without them the test is harder to pass.
- Two different words share the last sign with the chance 0.028 at Haghia Triada and 0.037 at Zakros. A quarter of the
  words of three signs and more in the accounts end in a sign that is read with *e* (`PAPER.md`).

## What is counted

The head of the program has all the rules. A word counts if it is the only word of a row with a number, on a tablet,
bar or lame of the current corpus; the sides of a tablet go together. Left out are broken words, words beside a break
or with an unread sign, words of account (KU-RO, PO-TO-KU-RO, KI-RO, SA-RA₂, A-DU, and KU-RA, which is KU-RO but for a
vowel and has by far the largest number of ZA 20), rows of totals, and four entries made of signs with a number only,
which may be signs for goods. Words that the editors doubt count. That leaves 104 tablets with 352 words, 64 of them
with two words or more, and 971 pairs of words on one tablet.

Two words of one tablet are a pair, and each pair counts once. A pair is left out if it may be one word in two forms:
if the two are the same, or one sign apart, without their last signs. (At the last sign this rule does not look.) On a
tablet of n words a pair has 1 / (n − 1) votes, so that long lists do not decide alone:

    V = the sum of 1 / (n − 1) over all pairs that share the last sign

Chance: 19,999 times the last signs are dealt anew among the different words of one find place and one length (two,
three, or four signs and more), while the rest of each word stays where it is. p is the share of the deals with a V as
high as the true one; z says by how many standard deviations the true V lies above their mean. The first sign and the
last but one are counted in the same way. (Haghia Triada has five find places: the magazine of the Villa, rooms 7 and 9
of the Casa, the Casa del Lebete and the portico. A word that stands in several is dealt in the one with the most
words. Every other site is one place.)

| label, read from the top | when |
|---|---|
| NOT_FOUND | p of the last sign is above 0.01 |
| SINGLE_TABLETS | p is above 0.05 when the count is made again without the tablet that adds most |
| PLACE_OPEN | z of the last sign is not at least 2.33 above z of the first sign and of the last but one |
| ENDINGS_GO_WITH_THE_LIST | in all other cases |

## The known cases

All are lists of Linear B, taken by the same rule (`analysis/r760_linear_b_lists.py`). With their table, a
local file, the program makes all this again (`--known-case`); `reports/r760/known_cases.txt` has the results in full.

**Whole archives.** At Knossos 266 of 2,389 pairs share the last sign, 124 expected; at Pylos 315 of 2,965, 162
expected (p = 0.0002 each). Both get the full label. Mycenae and Thebes together do not show it: 32 of 635, 34 expected
(p = 0.16). They are an exception, and not for want of size: cut to their sizes, Knossos and Pylos are found in 100 and
92 of 100 samples.

**Samples.** Each has the sizes of Linear A's 104 lists, cut at random from the lists of an archive, with endings made
as rare as Linear A's. The four numbers say how many of 100 get ENDINGS / PLACE_OPEN / SINGLE_TABLETS / NOT_FOUND (250
samples each, so give or take up to six). As they are, a middle sample has 1.9 times as many alike pairs as chance
gives, at Knossos and at Pylos; with half of the lists 1.5 and 1.4 times.

| samples | Knossos | Pylos |
|---|---|---|
| as they are | 86 / 6 / 1 / 7 | 86 / 10 / 3 / 1 |
| words cut at the front to Linear A's lengths | 91 / 6 / 0 / 3 | 92 / 2 / 3 / 3 |
| a tenth of the signs misread | 69 / 10 / 2 / 19 | 68 / 15 / 8 / 9 |
| half of the lists without likeness | 24 / 12 / 7 / 57 | 23 / 25 / 15 / 37 |
| likeness in the five strongest lists only | 58 / 11 / 4 / 26 | 57 / 31 / 8 / 3 |
| in the three strongest only | 24 / 9 / 6 / 60 | 30 / 24 / 28 / 18 |
| in the strongest only | 3 / 2 / 3 / 92 | 4 / 2 / 25 / 69 |
| names of persons only | 0 / 1 / 0 / 99 | 0 / 0 / 0 / 100 |

| other samples | |
|---|---|
| Pylos without its two strongest lists | 25 / 47 / 2 / 26 |
| all four archives, each dealt by itself | 52 / 17 / 10 / 22 |
| the same, names of persons only | 0 / 1 / 0 / 98 |
| made-up words, alike at all three places | 3 / 84 / 1 / 12 |

**Weak spots.**

- An archive is one known case and not 250: its samples are cuts of the same 78 (Knossos) and 88 (Pylos) longer lists.
- The rule was mended with all four archives in view, so that none is unseen for it. Its first form had passed at Pylos
  before anybody had looked there.
- At these sizes few lists carry it. Without its two strongest lists (nine towns in *-de*; four words of five in *-i*)
  Pylos is found in 74 of 100 samples and gets the full label in 25. And the full label comes in more than half of the
  samples in which five lists only have any likeness. So its sentence speaks of a part of the lists and gives the
  number of tablets.
- 29% of Linear A's words have two signs, 16% at Knossos and 6% at Pylos. Shorter words as such do little harm (second
  row), but whether words of two signs have endings Linear B cannot tell.
- The likeness belongs to the kind of list as much as to the tablet. The last sign is shared by 11.1% of the pairs on
  one tablet at Knossos, by 8.4% of those on two tablets of one series and by 5.1% of the others (Pylos: 10.7, 9.1 and
  4.6%). Lists of persons alone do not show it.

## What will be written

The program fills in the numbers (X of Y pairs share the last sign, Z are expected) and prints the sentence.

- **ENDINGS_GO_WITH_THE_LIST:** "Two words of one tablet of Linear A share their last sign more often than chance gives
  (X of Y pairs, Z expected; counted afterwards), and this is clearer than for their first sign and their last but
  one. It rests on a part of the lists: on T of U tablets two words end alike, and chance would give V. So it is at
  Knossos and Pylos, though not at Mycenae and Thebes. There it comes above all from lists that hold one kind of word,
  or words in one case. What it comes from in Linear A, and what any ending means, stays open."
- **PLACE_OPEN:** "Two words of one tablet of Linear A share their last sign more often than chance gives (X of Y
  pairs, Z expected; counted afterwards). But it is not clearly more than for their first sign or their last but
  one. So the words of a list are alike, and it is not shown that their endings make them so."
- **SINGLE_TABLETS:** "On single tablets of Linear A the words end alike, above all on HT N: with it X of Y pairs of
  words share the last sign, Z expected (p = P; counted afterwards), without it the others do not show it (p =
  Q)."
- **NOT_FOUND:** "It is not shown that two words of one tablet of Linear A share their last sign more often than chance
  gives (X of Y pairs, Z expected, p = P; counted afterwards). A likeness as strong as at Knossos and Pylos would
  have been found in 93 and 99 of 100 cases, one in half of the lists in 43 and 63. This does not speak against
  endings: the words of Mycenae and Thebes have them, and their lists do not show it either."

With the first label, and only with it, a count beside it that does not find the likeness again (p above 0.05) adds its
sentence. The two counts find it again in 88 and 96, and in 98 and 98 of 100 samples of Knossos and Pylos:

- words of three signs and more: "The words of three signs and more alone do not show it (X of Y pairs, Z expected, p =
  P); of shorter words Linear B has too few to try the rule."
- clear readings: "Without the words that the editors doubt it is not shown (X of Y pairs, Z expected, p = P)."

## Printed beside it, without weight

The count without the three tablets that add most; only pairs with another last sign but one; the signs dealt within
one scribe's hand (a weak line: at Knossos, where a hand mostly writes one kind of list, it leaves 259 of 2,349 pairs
for 246.5 expected); Haghia Triada and the other places apart; all tablets, the thirteen with them; the same tablets in
the uncorrected text; and which words end alike on which tablets.

## What it cannot show

A yes does not tell a case from a kind of word, nor either from a sign of account that was written on to the words, nor
the tablet from the kind of list or the habit of a scribe. It gives no ending a meaning and says nothing about the
language. An editor who read a damaged sign may have looked at its neighbours; the count on clear readings is there for
that.

## The files

The count was made with the program as it stood when the design was finished (sha256 with line ends LF
`0d666ec40e9363a8aea6f456ba64a4dc1104a471ab227ea92ae5950416ae1f00`), on the corpus with the sha256
`67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17`. `analysis/r760_words_of_one_tablet.py` differs from
it only in what it says of itself. The table of Linear B's lists is not in the repository, since linearb.xyz gives no
licence; `analysis/r760_linear_b_lists.py` makes it from a local copy.

## How the design was made

The question came up on the way to another one that could not be answered (`docs/REEVALUATION_2026_09.md`, section 55,
number 2). An independent reviewer counted the known cases with a program of their own before reading the author's, and
got the same picture. But the first form hung on the order of the tablets, its label could take words that are alike
everywhere for words with like endings, and its negative was none. All mends were taken. When the files were made
ready, a word of several find places became one word and not several, four more tablets were left out, and the samples
with likeness in few lists and with shorter words were added.
