# The sign after a prefix: known cases and trials of R771

What stands behind `analysis/r771_signs_after_a_prefix.py`: do the signs after a frequent first vowel tell whether it is
a prefix or a mere first sound? The question had been put for Linear A's A-. The signs do not tell it in known
languages, and so they were not counted in Linear A. `docs/REEVALUATION_2026_09.md`, section 67, tells the round.

| File | What it holds |
|---|---|
| `cases.tsv` | the 708 known cases: a list, a frequent first sign, and what it is there by the grammar |
| `trials.json` | the rates of the trials and the small counts beside them; no word of any list |

`analysis/r771_signs_after_a_prefix_results.txt` is `trials.json` as printed. Of Linear A both know only numbers that
R770 has printed: 66 words in A-, 275 in a consonant, 387 in all, their lengths, and that the five commonest first signs
with a consonant begin 32 of 100 of the 275.

## The known cases (`cases.tsv`)

- `list`: the list of R770, as `persons|Ghana` or `texts|Akan`. Under `mixtures|` stands a mixture that R770 made for a
  country: a quarter words of a text, the rest names of its persons and places.
- `p`: the first sign, a plain vowel (483 cases) or, in names, a sign with a consonant (225).
- `label`: `prefix`, if the grammar has *p-* as a prefix of nouns, names or verbs and most words in *p* have it;
  `plain`, if they merely begin with this sound; `partly`, if it is a prefix of some words only (*a-* "un-", the Arabic
  article, a preverb *o-*), or if the list mixes languages with and without it. `partly` is kept apart in all rates.
- `reason`: the ground for it. A mixture has the label that its lists of names have in common, else `partly`; its reason
  names these lists.
- `branch`, `family`: of the languages. `half`: A, on which the line was drawn, or B, which was kept aside.

*How the labels were made.* From grammars as we know them, before any second sign was counted. No specialist has checked
them. By a search on the web these were borne out: the prefixes of Akan, of the Gbe languages, of Berber and of
Karimojong, and the Abkhaz article; for Beti-Fang and Mbochi nothing was found. Left out were cases that we cannot
judge, and first signs that are an accident of the spelling, such as French *ou* for *w*. A reviewer who had made labels
of their own called one case wrong: 67 of the 124 different names of persons in Turkey that begin with *o-* have *Öz-*
("own") before a free word, a first part like the Irish O'. This case is `partly` now. (The change came after the trial, in which all 100 lists of it had passed.) The names in Yoruba, which share
a few first parts, and the lists of DR Congo and Mozambique, countries of many languages, seemed doubtful cases to them;
these have kept their labels.

*How the halves were made.* The branches were sorted by what their lists hold (a prefix in names, a prefix in words,
none), shuffled once with a fixed seed and dealt out in turn, so that near relatives stand in the same half.

## The trials (`trials.json`)

- `lines`: from which value on a list passes. `lines that each state alone would give`: how they were found, on half A
  by 500 draws a list. The highest one of names, mixtures, misread mixtures and words counts.
- `rates`: for groups of lists, for each state of the lists and each label, in half A, half B and both: how many lists,
  branches and families there are; `W`, how many of 100 lists pass, and `mean W`; the same for two signs. Of three
  numbers the first gives every list the same weight, the second every branch, the third every family.
- `whole lists`: W of whole lists of names with 150 words in *p* or more: list, *p*, label, W.
- `after a- in the names of persons in Turkey`: for *k* and *r*, of 100 names in *a-* how many have it next; of 100
  others how many begin with it, and how many have it second.
- `words in a-`: for lists of names in which *a-* is no prefix, and for Linear B's accounts, how many different words of
  three signs or more they have, and how many of 100 begin with *a-*. `words in a-, in short`: the quartiles of the
  modern lists, the shares of the ancient ones and of Linear B's, Linear A's 17 (66 of 387), and how many of its 66
  words could have a prefix, if as many of the others begin with a mere A- as in these lists.
- `cases`: each case. `words in p` and `others`: how many different words its list has in *p* and in another consonant;
  `five commonest`: of 100 of the others, how many begin with one of the five commonest signs. Then for each state the
  mean W and how many of 100 draws pass, and where two signs were tried the same two numbers for them. `W 0.20 or less`:
  how many of 100 draws of the names as they are have so low a value.

The states are explained at the head of the program and in the printed results.

## The lists

They are those of R770, with their sources and terms: `reports/r770/README.md`. They are not in the repository, since
some of them name real people. `--local` reads them from the folder that `LINA_R770_LISTS` names and makes all trials in
three to four minutes. The random numbers are fixed: two runs give the same files.

## What to know before using the numbers

- 42 of the 216 cases of names have fewer than 66 words in *p* (the fewest 44), 12 fewer than 275 others (the fewest
  124). Then all words are taken, and the draws are alike.
- The line hangs by a hundredth on the luck of the draw. In half B 8 to 10 of 100 lists without a prefix pass it, and
  not fewer than 5 as in half A.
- Names with a vowel as a prefix come from 11 branches in six families, six of the branches Niger-Congo. The rates by
  families hang on Ireland, the only list of its family with such a prefix.
- A list of a country is not one of a language. In Uganda, Congo and Madagascar not every word in *p* has the prefix.
- The made-up prefix stands before words that are not among the 275 others. If they may be, it is found more often: 75
  to 80 of 100 by one sign and 88 to 93 by two, instead of 70 to 74 and 72 to 77.
- For signs with a consonant the count finds 15 to 28 of 100 prefixes and takes 7 to 10 mere first signs for one.
- By the luck of the draw a rate of 50 of 100 draws moves by 5, and a mean over 25 lists by 1. The luck of the choice of
  languages is much larger.
- A made-up state such as "misread" says what would happen to a known list. How messy Linear A's is, nobody knows.
