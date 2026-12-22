# R748, registered: do the words of other languages lean to Linear B's names as Linear A's do?

Registered on 2026-12-22, before the script has held a word of another language against Linear B's lists. The design,
the script (`analysis/r748_other_languages_control.py`) and its test (`tests/test_r748_other_languages_control.py`)
are fixed by the commit that brings this file. A change after it is a new round.

## The question

R701 and R704 found that the first two signs of Linear A's entry words recur among the first two signs of Linear B's
names more than among those of Linear B's common words. The difference is +0.091, against a mean of −0.006 for sets of
signs made from Linear A's own patterns. R704 gave this the size of a planted layer: "about a fifth of Linear A
name-slot initials behave like Linear B name initials". It is the one controlled link between the vocabulary of Linear
A and that of Linear B that the project states.

The controls of those rounds planted Linear B names (found) and Linear B words (not found). The rescan of 2026-12-22
(R747) noted what they leave open. Linear B's two lists differ in more than names against words: the words are Greek,
and many of the names are not. How do the real words of an unrelated language scatter in this test? If they lean to the
names as well, "a fifth" is measured from the wrong zero.

## Known before the run

Everything here is about Linear A and Linear B's own lists, or about made-up vocabularies. The script makes the numbers
of the first four points again with the same seeds, so that they are results already and not tests.

- **Linear A's values.** Baseline corpus: 176 initials, difference +0.091, surplus over the surrogates +0.097, z 3.32.
  Current corpus, which decides: 175 initials, +0.103, +0.115, z 3.93. 53% of its initials on the baseline and 53% on
  the current corpus begin a word of either Linear B list.
- **R701's and R704's p-values are too small** (found by the first reviewer of this design). Their surrogate sets
  leave out the pairs of the tested set itself, and that pushes their mean away from it. Of the sets drawn from Linear
  A's own sign patterns (40,000 for F1, 10,000 for F2 and F3), each tested as Linear A was, 7.9 / 4.9 / 9.1% have p <
  0.01 by the models F1 / F2 / F3 on the baseline corpus and 7.7 / 3.0 / 5.0% on the current one, not 1%. So
  calibrated, the p of Linear A's surplus is 0.0249 / 0.0036 / 0.0028 on the baseline (published: 0.0010, 0.0005 and
  0.0005) and 0.0089 / 0.0009 / 0.0004 on the current corpus. R704's rule asks for all three below 0.01: that gives
  INDETERMINATE on the baseline and FORMANT_LINK_CALIBRATED on the current corpus. (With the first 10,000 of these
  sets F1's p on the current corpus was 0.0110, above the line; 61,000 sets of other seeds and of other code gave
  0.0069, and the reviewer's own 40,000 gave 0.0081. The number of sets was raised to 40,000 for that reason, and the
  seeds were kept.)
- **R704's control has the same fault.** Its false-positive rate of 0.007 and its power (0.92 for a planted quarter)
  are those of another test: fresh sets against surrogates that leave out Linear A's pairs. At the line that one set
  in a hundred reaches when it is tested as Linear A was, a planted layer of 15 / 20 / 25 / 30% is found in 23 / 41 /
  65 / 81 of 100 sets on the baseline and in 22 / 42 / 63 / 79 on the current corpus.
- **The contrast inside Linear A.** Its words that stand in no entry are as little Greek as the others, and they do
  not lean (129 initials, surplus -0.017, z -0.5 on the baseline; 126, -0.030, z -0.8 on the current corpus). With the
  label "entry" dealt anew over its words the contrast has p 0.058 on the baseline and 0.028 on the current corpus.
  That is a hint and no proof that "not Greek" alone does not make words lean.
- **The spelling rules** give the attested spelling for sixteen Greek words whose sounds are known (each is looked up
  in Linear B's list by the test), and were looked at in nine sample words of each of ten languages.
- **Who will count.** By these rules 93 of the 107 lists have 176 different initials or more, Greek among them. So 92
  languages of 17 families count: Indo-European 29, Uralic 26, Turkic 8, and six families with one language each.
- **What the test does with made-up vocabularies** (the second reviewer's counts, on the current corpus's lines).
  Without a layer of Linear B names 0.3 of 100 samples reach Linear A's z; with a layer of 5, 10, 15 and 20% it is 3,
  10, 18 and 35 of 100, with mean surpluses of +0.032, +0.057, +0.078 and +0.100. By the verdict rule 92 languages
  that all have no layer give DO_NOT_LEAN always; a layer of 5% gives INDETERMINATE in three cases of four and
  DO_NOT_LEAN in one; of 10% LEAN_TOO in half and INDETERMINATE in half; of 15% and more LEAN_TOO always. If all
  languages lean alike, M decides alone; A decides where some lean and others do not. One family's only language has
  5/85 of A, so that one such language that leans in all its samples bars DO_NOT_LEAN by itself.
- **Wrong spellings are not neutral.** They take a lean away. In vocabularies with a layer of a fifth (300 for each
  step) M falls from 0.106 to 0.050, 0.031, 0.022 and 0.017 when 30, 50, 55 and 60% of the kinds of signs are read as
  others, and the share of initials that begin a word of either list falls from 0.59 to 0.45, 0.38, 0.365 and 0.35.
  Without any lean and without a misread sign that share is 0.40 to 0.43 for families of invented languages with
  common sounds (the reviewer's counts).
- No word of the lists has been held against Linear B's lists by this project, and no statistic of the test has been
  computed for any language of them. The lead has no expectation that would be worth stating, but for Greek: its words
  should lean to Linear B's words, with a surplus below zero.

## The data

NorthEuraLex 0.9 (Dellert and others 2020, CC-BY-4.0) in its CLDF edition: about a thousand concepts in each of 107
languages of 21 families, in phonetic segments. The two files stay outside the repository, and the script runs on them
alone: forms.csv, sha256 30601828761662c5bf8a3f1e4d8f07aa7de485a48ce2e165dd5e8f4017f21565; languages.csv, sha256
47f2b7190b3ebe5d978805474a65c7b63707190eb1a2ac400234a64cb7c20df0. Linear B's lists are the committed ones that R692,
R701 and R704 used (`data/external/zolden/`).

## The test

The script's docstring is the full text. In short: each language's words are written in Linear B's spelling by fixed
rules. Five random samples of its words are grown until each has 176 different initials (Linear A has 176 on the
baseline, 175 on the current corpus). Each sample goes through the test that Linear A went through, one set against one
bank of surrogates made from the language's own words, and gives a surplus and a z. Linear A is then read against these
samples. Every mean is taken over the samples of a language, then over the languages of a family, then over the
families.

Three numbers decide: MEET, the share of a sample's initials that begin a word of either Linear B list; A, the share of
samples whose z is at least Linear A's; and M, the mean surplus of the samples, held against S, Linear A's surplus.
Linear A is taken on the current corpus.

SIZE = 0.20 × (S − M) / 0.0951, with M below zero taken as zero: Linear A's lean above that of the other languages in
units of R704's planted layer. Without this control it would be 0.20 on the baseline and 0.24 on the current corpus.

## The verdict, and what follows from each

| verdict | condition, read from the top |
|---|---|
| OTHER_LANGUAGES_LEAN_TOO | A ≥ 0.20 or M ≥ S/2 |
| INDETERMINATE | A > 0.05 or M > S/4 |
| CONTROL_FAIL | MEET < 0.37 |
| OTHER_LANGUAGES_DO_NOT_LEAN | otherwise |

The line for MEET is where a true general lean of a fifth would fall below S/4 and pass for none. A low MEET therefore
bars "do not lean" and nothing else: a lean that is found is found.

**In every case**, whatever the languages do, the documents (STATE, FINDINGS, README, §8.1 of
`docs/REEVALUATION_2026_09.md` by a dated note, `analysis/README.md`, the preface of the reading edition) get these
corrections:
1. For R701's and R704's p-values the largest of the three calibrated p, on both corpora, since R704's rule asks for all
   three. The plain test is reported in the results and not quoted.
2. For R704's false-positive rate, power and "f80 = 0.25" the numbers of this round, with the reason.
3. For the label FORMANT_LINK_CALIBRATED what R704's rule gives with the calibrated numbers on each corpus.

**CONTROL_FAIL.** No lean is seen, but one could have been lost. Either the spelling rules are at fault, or these
languages begin their words with other pairs of signs than Linear B's lists do; the round cannot tell the two apart.
R704's sentence keeps the limit that the control with other languages has not worked.

**OTHER_LANGUAGES_LEAN_TOO.** R704's size, "about a fifth", is withdrawn wherever it stands, and with it the sentences
that rest on the link being special: that it sits "in the part of the Linear B onomasticon that Greek words lack",
that Linear A's initials favour the names "about four times as strongly as Greek names themselves do", and that this
is "what a Minoan component in the Mycenaean onomasticon would produce". What is left is the contrast inside Linear A,
with its p.

**OTHER_LANGUAGES_DO_NOT_LEAN.** R704's sentence stands for the current corpus, with that corpus's SIZE in place of
"about a fifth" and this control beside it. It says that common words of other languages do not lean. It does not say
that names of other languages would not, and the documents say with it that wrong spellings work towards this verdict.

**INDETERMINATE.** R704's sentence is marked as open and rewritten for the current corpus with its SIZE and with A.

In both cases the baseline's label, p and SIZE stand beside it. The sentence was made on the baseline, and there
R704's own rule gives INDETERMINATE with the calibrated numbers, whatever the languages do.

If Greek's mean surplus is not below zero, the verdict stands as computed, and the documents say beside it that the one
answer known beforehand did not come out.

The corpus that decides pushes one way. R704's sentence was made on the baseline, whose lines are lower (S +0.097, z
3.32); of the same made-up languages with a layer of 10% the current corpus's lines call 48% LEAN_TOO, the baseline's
95%. The current corpus decides because it is the corrected one; the label by the baseline's lines is printed beside
the verdict and quoted with it.

Reported without weight: the share of samples whose surplus is at least Linear A's; A and M without Indo-European, whose
languages are relatives of the language of the "words" list; the same with the second *i* of a diphthong left out;
Linear A with RA₂, PU₂, A₃ and the like folded into the plain signs; every language's values.

## What it cannot show

The lists hold common words, and Linear A's entry words may be names. There is no list of names of other languages here,
and such a list might lean where common words do not. The spelling rules are an approximation. Whatever comes out, no
name is identified, no word is read, and nothing follows for the affiliation of Linear A. A language whose samples lean
is no candidate for anything.

## The reviews of the design

The first draft had twelve findings by an independent reviewer and was not fit to be registered: its rule for
"detected" was not the line at which Linear A had been detected, its verdict could not see a general lean, and it did
not name the control that Linear A has in its own words outside entries. The design was made anew. A second, fresh
reviewer had fourteen findings, ten of them to be mended before the registration, among them a gate that could never
fail, numbers taken over from the first draft, and consequences that were not spelled out. That reviewer read the
mended design once more, made the calibration again with code of their own, and asked for three changes: the order of
the verdict rule (the gate had stood first and would have hidden a lean that was found), both reasons for a low MEET,
and the corpus for which a sentence stands. All were taken, with four cases that the tests had not held.