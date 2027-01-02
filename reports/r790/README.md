# How many signs can have another sound than in Linear B? (R790)

What stands behind `analysis/r790_signs_with_another_sound.py`. R775 found that signs which share a consonant in Linear
B behave alike in Linear A's words, clearly, and that those which share a vowel do so weakly. In known languages all
sounds are right. So some of the signs are given wrong sounds there, and the program asks with how many wrong ones
R775's two numbers still come out as in Linear A. `docs/REEVALUATION_2026_09.md`, section 79, tells the round.

| File | What it holds | Where it comes from |
|---|---|---|
| `known_cases.json` | R775's two sums for every list and every share of wrong signs, language by language; no word of a list | the program, with `--known-case` (`LINA_R770_LISTS`) |
| `signs_with_another_sound.json` | what comes of them: rates, limits, how well each share foretells Linear A's numbers | the program |

## `known_cases.json`

A row for each language and kind of list: *as they are* (R775's first set: Linear B and 22 languages), *second set* (77
more), and *like Linear A* (R781's 27 languages of which lists can be drawn with about Linear A's frequencies of signs
and as few plain vowels inside words). Of the first two kinds there are six lists from each language, of the third ten.

- `signs by lot`: for each share asked (0, 10, 20, 30, 40, 50 of 100 signs) the lists one by one, each with two sums:
  R775's sum of z for the consonants and for the vowels. The signs exchange their sounds two by two, as in R775.
- `the rarest signs first`: the same for the consonants alone, if the rarest signs exchange their sounds.
- `two kinds of vowels`: right consonants, and vowels right as to *a*, *e*, *o* against *i*, *u* and no further.
- `wrong`: of 100 signs, and of 100 places of theirs, how many have another consonant then, for each share.

## `signs_with_another_sound.json`

`a hundred languages` are the first two kinds together, `lists like Linear A` the third; every language has the same
weight. Where three numbers stand together, the second and third are the middle 95% if the languages are drawn again.

- `consonants as clear`, `vowels as weak`: of 100 lists, how many have a sum at least as high as Linear A's 6.88, and
  at most as high as its 4.90.
- `five of 100 as clear`: with how many wrong signs five of 100 lists are still as clear (between two shares by a
  straight line through the logarithms), for signs and for their places in the words.
- `both numbers foretold`: how densely the lists lie around Linear A's pair of numbers, held against the lists without
  a wrong sign; each list counts as a bell, 0.8 wide (0.6 and 1.1 beside it). Then by one of the two numbers alone.
- `an even bet`: if every share from none to a half had been as likely beforehand, where the half and 95 of 100 of the
  cases lie, and how many lie above a fifth and above a third.
- `two kinds of vowels`: how well these foretell the vowels' number, and both, held against vowels that are all right.

## What to know before using the numbers

- *Another sound* means another consonant and another vowel, those of a sign about as frequent. That the consonant
  alone, or the vowel alone, is another one was not counted here.
- The count knows groups, not sounds. If two whole series exchange their consonants, nothing changes.
- The brackets are the luck of the choice of languages. The languages differ much: in some no list is as clear as
  Linear A even with all sounds right, in others nearly all are.
- An independent check made the count with an exchange of its own (signs by lot, whatever their frequency) and 499
  shuffles in the place of 999; section 79 gives its numbers. It had no lists like Linear A.
- The lists are those of R775 and R781, and no specialist has checked them or their spelling (`reports/r775/README.md`,
  `reports/r781/README.md`).
