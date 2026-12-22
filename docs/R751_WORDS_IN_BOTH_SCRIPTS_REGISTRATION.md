# R751, registered: do Linear A's words stand in Linear B more often than their signs alone would give?

Registered on 2026-12-22, before the words of any other language have been held against Linear B's words. The design,
the script (`analysis/r751_words_in_both_scripts.py`) and its test (`tests/test_r751_words_in_both_scripts.py`) are
fixed by the commit that brings this file. A change after it is a new round. (The commit is local at first; a push
needs the user's word.)

## The question

Eleven words of three signs or more are written with the same signs in Linear A and in Linear B. When the consonants
are dealt anew among the signs, it is two (R683, R750; D. W. Packard had found the like in 1974). That is good support
for the sound values. It does not yet say that the words are *shared*: common syllables are common in both scripts, and
words made of them meet by chance. If more words are met than that gives, some of them are the same words in both
scripts.

## Known before the run

- The eleven words on the current corpus: A-RO-TE, DA-I-PI-TA, DA-MA-TE, I-JA-TE, I-TA-JA, KI-DA-RO, PA-I-TO, PA-RA-NE,
  SE-TO-I-JA, SU-KI-RI-TA, TA-NA-TI: eight of three signs, three of four. With the consonants dealt anew it is 1.9 on
  average (R750), 2.2 for words of plain syllables alone (two reviewers' counts).
- OWN, defined below: Linear A's own signs, dealt anew place by place, would meet 3.51 words (3.45 of three signs, 0.06
  of four) and 12.6 but for the last vowel; of the regions that chance would meet 0.60 are at Knossos, of the pairs but
  for the last vowel 0.14 have U for O (the design's reviewer). So T1 gives p = 0.0009 at a RATIO of 1, MORE up to 1.37
  and p = 0.05 at 1.78. Without the three places it can give MORE only up to a RATIO of 0.83 (p = 0.026 at 1), so that
  NOT_SHOWN is to be expected there. RATIO is not known.
- Five words of the accounts are written like names in Linear B, where made-up words give 0.2 (R750). Whether the words
  met are names more often than chance has been asked and not shown (R644, R683): it is not asked again.
- D. W. Packard's surplus was with the words of Knossos and not with those of the mainland (after Steele and Meißner
  2017). R699 asked the like of the beginnings of names, with an open result and without a known case. T3 asks it of
  whole words.
- Of the pairs of T2 A-RA-NA-RE and a-ra-na-ro is in R696's table. From the literature the lead knows DI-DE-RU and
  di-de-ro, QA-QA-RU and qa-qa-ro, and that U for O at the end of a word is an old observation. The pairs have not been
  counted here.
- The lead knows that pa-i-to, se-to-i-ja and su-ki-ri-ta are places on the tablets of Knossos and that i-ja-te is
  Greek at Pylos (a physician). Where the other words stand in Linear B has not been looked up.
- Sizes: Linear A has 280 different undamaged words of three (184) or four (96) plain syllables on the current corpus,
  281 on the uncorrected one, and 44 longer ones, none of which stands in Linear B. Linear B has 3,109 in the two
  digitised lists. Of the 106 languages the shortest lists have 104 words of three signs (Nivkh) and 26 of four
  (Burushaski).
- No word of another language has been held against Linear B's words. R748 compared first pairs of signs only.

## The data

Linear A: `data/corpus_current/linear_a_current.json`, which decides, and the uncorrected digital text beside it,
without weight; words as R687 takes them (undamaged). Linear B: both digitised lists in `data/external/zolden/`. The
other languages: NorthEuraLex 0.9 (R748's two files, by their hashes), in Linear B's spelling by R748's rules with the
second i of a diphthong written, without Modern Greek: 106 languages of 21 families. Only different words of three or
four plain syllables are tested.

## The expected number

OWN: so many words of Linear B would be met if the signs of the tested words were dealt anew among them, place by
place, for each length; the number is exact. Real words are no such mixture, because their signs hang together. How
much that moves the number is measured on the other languages: RATIO is the number of words of Linear B that they meet
over the number that their own signs would give, both as means over the families, each family once. Linear A's expected
number is OWN x RATIO, with one RATIO for both lengths, and another one for T2; p is the chance of as many words or
more, three signs and four signs each met at their own rate.

| | question | rule |
|---|---|---|
| T1 | whole words | MORE at p of 0.01 or less, else NOT_SHOWN |
| T1a | the same without the three places, expected number as before | the same line |
| T2 | the same signs but for the vowel of the last one (a word that is there whole does not count) | the same line |
| T3 | do the met words stand at Knossos alone rather than on the mainland alone? Against the share that Linear A's own signs give; the three places are left out. Read only where T1 or T2 gives MORE | binomial, one-sided: YES at p of 0.01 or less, HINT at 0.05 or less |
| T5 | how often Linear A has U where Linear B has O among the pairs of T2 | a description |

T1 decides the question. The report gives count and expected number by length as well, without a p, because one RATIO
for both lengths expects too few words of four signs; further RATIO by family without weight, and what share of shared
words T1 would have seen.

## What follows from the outcomes

- **T1 MORE:** Linear A and Linear B share words, and the documents say how many of the eleven are beyond chance. It is
  said of the list as a whole and of no single word. If T1a does not give MORE as well, the documents add that this is
  not shown without the three places, with its count, expected number and p.
- **T1a MORE:** more than places are shared. That they are names of persons is not shown by it.
- **T1 NOT_SHOWN:** `PAPER.md` says beside the eleven words that Linear A's own common syllables would give so and so
  many. It does not say that the words are not shared.
- **T2 MORE:** the same for words with another last vowel. NOT_SHOWN: nothing is said of them.
- **T3 YES:** the words met, the three places apart, stand at Knossos more often than Linear A's own signs would give.
  HINT is named as a hint and carries nothing; NOT_SHOWN says little, since few words are counted.
- The table of `PAPER.md` stays as it is in every case: a match with a word that nobody can explain is no reading. No
  outcome says anything about the language of Linear A, since names travel.

## Limits that are known now

The words of the other languages are common words, not names; no list of names is at hand. If names hang together
otherwise than common words do, RATIO is not quite the right factor. Errors in the spelling of the languages' words
pull RATIO towards 1; where it is above 1, that works for MORE. p takes RATIO as known and as Linear A's own factor: if
that were 1.0, 1.34 or 1.75 with equal chance, MORE would come without cause in 1.8% of cases (the design's reviewer).
Editors read a doubtful sign of Linear A with an eye on Linear B (SU-KI-RI-TA is read SU-KI-RA-TA in one edition),
which can only add to the count. NorthEuraLex holds hardly any ancient language.

## How the design was made

The first draft took each language's share of words met for its rate and asked in how many languages as many words as
Linear A's would be met. An independent reviewer showed on made-up languages that the scatter of short lists alone
would have hidden a true surplus in more than half of the cases, that verbs in their dictionary form move the shares,
and that the test must not say "as in any language". The design above is the reviewer's, with one number from the
languages instead of 106. On made-up lists it gives MORE without cause in about 0.4% of the runs and finds a layer of
2% shared words in about half of them. A question on names (T4) was dropped because earlier rounds had answered it.
