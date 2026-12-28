# R774, registered: two arguments that the Phaistos Disk is in Linear A's language, tried on known languages

Registered on 28 December 2026, before anybody who worked on this round had counted the Disk against today's readings
of Linear A, or opened the languages on which the two labels rest. The commit that brings this file fixes the design,
the program (`analysis/r774_phaistos_disk.py`), the known cases and the test; a change after it is a new round.

## The Disk, and four words

The Phaistos Disk is a disc of fired clay from the palace of Phaistos in Crete, made in the first half of the second
millennium BC. Both sides bear signs that were stamped in a spiral, 241 of 45 kinds, in 61 words parted by lines. No
other text in this script is known for certain, and nobody can read it. The language of Linear A, the script of the
Cretan accounts, is not known either, but most of its signs can be sounded like those of Linear B.
- A **look-alike** is a sign of the Disk that looks like a sign of Linear A.
- Its **value** is that sign, or the syllable that it stands for: sign 07 looks like the sign for *ti*.
- A **pair** is two neighbouring signs inside a word; a word of four signs has three. The Disk has 115 different pairs.
- A pair **occurs** if a word of Linear A has the same two signs side by side in this order.

## Two arguments, and what we ask

B. Davis finds in such pairs support for the view that Disk and Linear A are in one language, or in two very close
ones, and says openly that it is no proof.

1. **The bar of 2018.** Fourteen look-alikes make 23 pairs with each other on the Disk. If each has the value of the
   sign that it looks like, more of these pairs occur in Linear A than if the fourteen values are dealt anew among
   them: 2.2 standard deviations more (read from a chart; 2026, 3). A standard deviation is the usual size of the ups
   and downs of chance. By Davis's rule 2 or more strongly suggests one language, less than 2 strongly suggests two.
   Held against Linear B the Disk comes to 0.4.
2. **The fit of 2026.** Two of now fifteen look-alikes exchange their values, one gets a new one and one is set free,
   to be sought anew, so that more pairs occur. Then the others get the values with which most pairs occur. In the end
   108 of 115 occur, 94%. Davis calls this an artificial exercise; it shows that the text can behave like Linear A.

For 2018 one known case was tried, and the rule was right both times: a Greek text in the script of Cyprus has 2.1
against Linear B, which is Greek too, and 0.3 against Linear A. For 2026 none is reported. So we ask what each argument
is worth: **take texts in languages that we know, treat them exactly like the Disk, and see how often as much comes out
if text and list of words are in one language, and how often if they are not.** Each argument gets a label. The Disk
stands beside them and gets none. What is tried is two arguments, not a person.

## Who asked before

- **Y. Duhoux** ("Les langues du linéaire A et du disque de Phaestos", *Minos* 18, 1983) compared both and kept samples
  of Linear B beside them as a check (36), so known cases have a precedent. "On retiendra, dès lors, comme une bonne
  hypothèse de travail l'idée que les langues du disque de Phaestos et du linéaire A puissent être identiques ou
  étroitement apparentées" (55). Of look-alikes (34, note 2, with a table): "ces exemples, isolés et de valeur très
  inégale, ne suffisent pas à identifier les deux systèmes graphiques".
- **T. Timm** (kereti.de/phaistosEngl.html, 2003–19) matched ten signs by looks, place in the word and frequency: "The
  result is 40 000 times better then expected by chance!" The signs for *ti* and *sa* are not Davis's.
- **B. Davis** ("The Phaistos Disk: a new way of viewing the language behind the script", *Oxford Journal of
  Archaeology* 37, 2018, 373–410; not at hand, after the article of 2026). *The Undeciphered Aegean Scripts* (Cambridge
  2026), chapter 8 (314–339, only the summary at hand): the Disk against Linear A "demonstrates a similarly
  overwhelming probability that both scripts do encode the same language". "Syllabotactic investigation into the text
  on the Phaistos Disk" (*Annual of the British School at Athens*, First View, December 2026), of the rule of 2018: 2
  or more is "strongly suggesting" one language, less "strongly suggests that S1 and S2 encode different languages"
  (2); "it is important to point out that the statistics do not prove that they do" (3). The premise of 2026: if the
  language is the same, "the overwhelming majority of the 115 WIPs on the Disk should be attested in LA as well" (4;
  WIPs are pairs). The likeness of consonants and vowels "cannot be an artefact of the process" (29), but taking it as
  support "would involve circular reasoning" (31). The result "does not by any means prove" the view, "it does support
  the viability of the hypothesis" (33).
- **V. Petrakis and P. Steele** (*The Wor(l)ds of Linear A*, 2025, 175) on 2018: "a startling result"; on this and
  later counts by Davis: "Such findings, if confirmed by further tests or alternative methods, may suggest a remarkable
  linguistic uniformity of the pre-Linear B inscriptions."
- **B. Montecchi, M. Streccioni and S. Ferrara** ("A Linear A Offspring or a Multi-Source Creation?", *Pasiphae* 18,
  2024, 271–282; not at hand) ask how many signs of the Disk go back to Linear A at all.
- **Our own R727** tried Davis's count for Hieroglyphic (*Cretan Hieroglyphic*, 2024, chapter 8): of 1,000 texts in
  Linear B 36 of 100 reached the bar against Linear A with 21 signs, 0.2 with ten. New are the Disk's signs, many
  languages, the fit of 2026, texts made like the Disk. We found no published examination of Davis 2018 or 2026.

## What has been seen already

Nobody who worked on this round has counted the Disk against a list of Linear A, neither with the values of 2018 nor
with a best fit nor turned. But the project is not blind.
- *Print.* Davis's tables 2, 3 and 50 show which pairs occur: among the look-alikes of 2018 15 of 23 (17 in 2018; two
  are no longer read, note 11), at the end 108 of 115, and 88 of the 93 that hold a sign other than the fourteen
  look-alikes whose values Davis keeps. So the 2.2 must have fallen. From two averages on known texts the author of the
  design reckoned that it is now **about one and a half**. That is why the Disk gets no label.
- *Our own older work.* Five programs of spring 2026 (such as R217 and R261) held the Disk beside Linear A by the shape
  of its words or with proposed values. R714 took them out; nothing rests on them, and no result of theirs was used.
- *Half A* of the languages, Linear B and Linear A's own words are the known cases; everything was tried on them.
- *Half B:* only the names of its languages were seen. Its lists lie in the same files as those of half A.
- *The lead* read the whole article, tables 1 to 5 and 48 to 54 among them, and tried the premise with a program of
  their own on Linear A's whole words (55 of 100 pairs occur).
- *Signs after A-*, which another round keeps unseen, are printed in Davis's tables. Nobody listed or counted them; the
  author of these files saw one more, in a piece of a broken word, when two readings of the list were compared.
- *All who worked on this round* are runs of one AI system, which knows Davis's earlier work and Linear A from print.

## The data

**The Disk** (`reports/r774/disk.tsv`): its words from the rim inwards in A. Evans's numbers, Davis's look-alikes and
values, Y. Duhoux's look-alikes. Text and values give the 115 pairs of Davis's table 50.

**Linear A's list.** Davis takes 904 words, broken ones too. Ours, from the corpus of 25 December 2026, has 908 words
and pieces, 586 of them whole, with 1,042 different pairs of 104 signs. Unlike in R767 and R770, broken words give
their unbroken pieces, RA₂ and the like stay signs of their own, and words of account are taken. Beside it stands the
list of J. Younger's pages, which Davis uses, read roughly: 941 words with 1,053 pairs; 987 pairs are in both.

**Known languages** (`reports/r774/languages.tsv`): all 57 of which R770's local lists have a running text, the
Universal Declaration of Human Rights, and names of persons or places; written as Linear B would write them. In the
order of the alphabet the first, third, fifth ... are half A (29), the others half B (28). Three of half B have a near
twin in half A, whose speakers they largely understand: Kirundi (Kinyarwanda), Tswana (Sotho) and Spanish (Portuguese).
The rates are given without them too. A language takes part with its text if at least 5 of 100 pieces of it are like
the Disk, and with its names if they fill four fifths of a list as long as Linear A's: in half A 26 and 21, 20 with
both. Lists of names have as many of each length as Linear A's. **Nearer in time** are the tablets of Knossos and Pylos
held against each other, Greek words of Homer against them, and Linear A's own words against the rest of its list.

**Texts by shape** are pieces of a running text like the Disk: 61 words of the same lengths, 40 to 50 different signs,
100 to 130 pairs. (Linear A's own words and Homer's are drawn by lot, with the Disk's repeats.) Some signs play the
look-alikes: as frequent as the Disk's, with about as many pairs. Each has its *right value* if it is read as what it
is (*ka* as *ka*); its value *means nothing* if it is read like the look-alike whose part it plays (*ka* as *ti*).

**Texts made like the Disk** come nearer: 53 different words of the same lengths are so chosen that each look-alike has
as many different partners before and after it as on the Disk. By shape they miss 52 of a hundred partners, made like
it 2 to 9. Does the making itself raise the numbers? No: 104 pieces of real texts of half A, put in the place of the
Disk, lie in the middle of texts made like them (ranks 47, 50 and 54 of 100 for the value of 2018, for all pairs, and
for those outside the look-alikes). But such texts take over from the Disk how rich each look-alike is in partners. If
that alone is a mark of the language, comparing with them is unkind to the view; so rates by shape stand beside.

## The two counts and their labels

Both rest on half B alone, on texts by shape; a rate is "of 100 texts", with the same weight for every language. Each
language has 8 lists of names, each held against 8 texts in it and one in every other, and 12 texts against Linear A's.

**First.** The value of 2018 for the fourteen look-alikes with right values, against names in the text's own language
and in other families. Reckoned over all ways to deal the values, it gives Davis's four published values of 2024.

**Second.** The look-alikes keep the fourteen values with which Davis's search begins (12 *ka*, 38 *qe*, 25 *ta* and
eleven others; 45 is free), and a program gives the other signs those values of Linear A, no value twice, with which
the most pairs occur. How many texts in other languages reach what Davis reached for the Disk by hand, 88 of 93 pairs?

| label | when |
|---|---|
| TELLS | texts reach the bar at least 1.5 times as often against names in their own language as against names of other families, and the middle 95% of the difference, if the languages are drawn again, lies above 0 |
| DOES_NOT_TELL | everything else |
| ADDS | at most 5 of 100 texts in other languages reach 88 of 93, both with right values and with values that mean nothing |
| ADDS_LITTLE | everything else |

Every outcome gets one label of the first two and one of the last two. The numbers count as they are, not rounded.

## The Disk beside them

The labels are written into the report first. Then the program counts the Disk, once, and says beside each number how
many of 100 texts made like it have as much: in the other languages of half B, with right values and with values that
mean nothing; and in the language of the list (Linear A's own words, Knossos against Pylos and back, for the value of
2018 also texts of half B against names of their own). The lists for the same language are poorer than Linear A's whole
one; so shares, letters and words are counted from the average of other languages on the same kind of list. It also
says **how many times as often** a value like the Disk's, a quarter of a standard deviation more or less, comes in the
same language as in another with right values, and as with values that mean nothing (one beyond the middle 95% of the
others counts as lying at their edge). Each search on the Disk is made five times, and the middle result counts:
- the value of 2018 on our list, on Younger's, and on ours with the two pairs that are no longer read;
- all 115 pairs after changes like Davis's, made by rule: among the pairs of the look-alikes the best exchange of two
  values and the best new value, then the worst look-alike is set free, if two or more of its pairs do not occur;
- the pairs outside the look-alikes with the values of their shapes (90), and with those that Davis keeps (93);
- the steps of section 4 of 2026, imitated by rule: sign after sign gets the value with which most of its pairs with
  signs already read occur; how many pairs occur with Davis's own 45 values;
- the Disk read from the centre outwards; 200 rewirings, in which each sign keeps the number of its partners but gets
  others; nine of the eleven look-alikes of Duhoux 1983 (two have no number of today), older than any count of pairs;
- after the fit the consonants and vowels (Davis: 80 of 381 letters off) and the words that share three signs in a row
  with a word of Linear A (Davis names five).

## The known cases

They stand in `reports/r774/known_cases.json`. The search is good: for texts put together from Linear A's own words it
found all pairs in 40 of 40. **The first test on half A:**

| of 100 texts by shape with 2 or more (95%); 2.2 or more | in the language of the names | in another of the family | in other families |
|---|---:|---:|---:|
| as it is | 36 (29 to 42); 28 | 21 (16 to 27); 17 | 15 (13 to 17); 11 |
| read backwards | 13 (9 to 17); 9 | 10 (7 to 13); 6 | 8 (6 to 10); 5 |
| its signs dealt anew | 12 (8 to 16); 8 | 7 (4 to 11); 4 | 6 (5 to 8); 4 |
| the values dealt anew | 2 (2 to 3); 2 | 3 (1 to 5); 2 | 3 (2 to 3); 2 |
| 2 of 14 values wrong | 26 (21 to 31); 20 | 15 (10 to 20); 11 | 12 (10 to 14); 8 |
| 4 of 14 values wrong | 16 (13 to 19); 11 | 9 (6 to 11); 6 | 10 (8 to 11); 7 |
| 5 of 14 values wrong | 13 (10 to 16); 9 | 11 (7 to 17); 8 | 8 (6 to 9); 5 |

The columns rest on 20, 22 and 26 languages. *Values dealt anew* is chance itself. By the rule above half A gives
TELLS: 36 of 100 against 15, a difference of 21 (95% 14 to 27); if its languages are drawn again, it is 1.5 times or
more in 100 of 100 draws. With the texts read backwards or five of the fourteen values wrong it would be DOES_NOT_TELL.

**Both tests against other lists.** The first rows have texts in other languages against Linear A's list. *Outside*:
the pairs outside the look-alikes that keep a value. *Letters*: as near to the list's as the Disk's are by Davis.
*Words*: five or more like a word of the list. *Right values*: how many of the fitted ones. *Without a fit*: how many
pairs occur if language and all values are right.

| kind of texts | languages | texts | value of 2018: 2 or more | all pairs, % | 108 of 115 | outside, % | 88 of 93 | letters | words | right values, % | without a fit, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| by shape, other languages, right values | 26 | 308 | 11 (7 to 15) | 89.3 | 3 (1 to 6) | 91.5 | 15 (10 to 21) | 18 | 39 | 3 |  |
| by shape, other languages, values that mean nothing | 26 | 307 | 1 (none to 2) | 90.2 | 4 (2 to 7) | 93.6 | 30 (23 to 38) | 23 | 31 | 2 |  |
| the same with right values, any four changed | 26 | 153 |  | 93.6 | 45 (33 to 57) |  |  |  |  |  |  |
| the same with right values, no value given | 26 | 153 |  | 99.6 | 100 (100) |  |  |  |  |  |  |
| the same with right values, pairs rewired | 26 | 153 |  | 89.1 | 5 (2 to 9) |  |  |  |  |  |  |
| the same, each look-alike chosen from two | 26 | 153 | 47 (38 to 56) |  |  |  |  |  |  |  |  |
| by shape, Linear A's own words against the rest | 1 | 60 | 72 | 92.3 | 17 | 94.1 | 37 | 77 | 87 | 9 | 67 |
| by shape, Linear A's whole words alone | 1 | 60 | 78 | 84.7 | none | 86.2 | none | 75 | 73 | 8 | 57 |
| by shape, Knossos against Pylos | 1 | 60 | 70 | 91.0 | 8 | 92.7 | 7 | 72 | 90 | 6 | 61 |
| by shape, Pylos against Knossos | 1 | 47 | 87 | 90.0 | none | 92.0 | 2 | 62 | 89 | 9 | 66 |
| by shape, Homer's words against Pylos | 1 | 60 | 62 | 87.9 | none | 90.0 | none | 52 | 73 | 7 | 55 |
| by shape, Homer's words against Knossos | 1 | 60 | 47 | 87.9 | none | 89.9 | none | 18 | 70 | 7 | 56 |
| by shape, Knossos against Linear A | 1 | 60 | 12 | 90.3 | 2 | 92.1 | 8 | 42 | 52 | 2 | 34 |
| by shape, Pylos against Linear A | 1 | 54 | 2 | 87.4 | none | 88.3 | none | 15 | 24 | 2 | 23 |
| made like the Disk, other languages, right values | 26 | 156 | 10 (6 to 13) | 91.9 | 15 (8 to 22) | 94.8 | 61 (51 to 71) | 23 | 36 | 3 |  |
| made like the Disk, other languages, values that mean nothing | 26 | 156 | 4 (3 to 5) | 91.7 | 17 (10 to 24) | 95.4 | 76 (67 to 85) | 24 | 36 | 2 |  |
| made like the Disk, Linear A's own words | 1 | 120 | 45 | 91.0 | 7 | 93.3 | 31 | 45 | 69 | 7 | 64 |
| made like the Disk, Knossos against Pylos | 1 | 80 | 44 | 89.9 | 1 | 92.8 | 12 | 52 | 92 | 8 | 60 |
| made like the Disk, Pylos against Knossos | 1 | 80 | 51 | 89.9 | none | 93.6 | 38 | 46 | 75 | 8 | 62 |
| the same, Linear A's own words, four shapes misleading | 1 | 120 |  | 91.6 | 11 |  |  |  |  |  |  |

**What a value of 2018 would be worth.** Of 100 texts made like the Disk, how many have it or more; then how many times
as often a value like it comes in the same language as in another (lowest and highest of the four kinds), with right
values in both; last, the same against values that mean nothing:

| value | other languages | values that mean nothing | Linear A's own words | Knossos against Pylos | Pylos against Knossos | text against names | times as often | the same, against values that mean nothing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 85 | 74 | 100 | 99 | 99 | 94 | under 0.1 to 0.5 | under 0.1 to 0.3 |
| 0.50 | 68 | 52 | 100 | 94 | 96 | 85 | 0.1 to 0.7 | 0.1 to 0.6 |
| 1.00 | 47 | 29 | 96 | 84 | 87 | 66 | 0.4 to 0.9 | 0.5 to 1.1 |
| 1.50 | 24 | 13 | 80 | 68 | 71 | 45 | 1.0 to 1.3 | 1.5 to 1.9 |
| 2.00 | 10 | 4 | 45 | 44 | 51 | 23 | 1.6 to 3.1 | 3.1 to 6.0 |
| 2.20 | 5 | 2 | 31 | 34 | 42 | 17 | 1.8 to 4.0 | 3.7 to 7.9 |
| 2.50 | 3 | 1 | 15 | 21 | 32 | 9 | 2.7 to 5.8 | 5.4 to 11.5 |

## What the known cases say

- *The bar can tell, weakly.* A text reaches it 2.4 times as often in the language of the list as in another. But
  almost two in three texts in the same language miss it, so "less than 2" does not show two languages: only values
  below about 0.4 are clearly rarer there with all four kinds of texts. Between that and 1.8 a value decides nothing
  between two languages, if the look-alikes are right in both. Against look-alikes that mean nothing it says more: near
  1.5 it comes 1.5 to 1.9 times as often.
- *It rests on the look-alikes.* With five of fourteen wrong the same language does no better than another with all
  right. And if each had been chosen from two candidates with an eye on the pairs, 47 of 100 texts in other languages
  would reach 2. How they were chosen no count can show; Duhoux's nine are the only check.
- *Without a fit* 55 to 67 of 100 pairs occur, never more than 75 in one text, though language and all values are
  right. So with a list like Linear A's the premise of 2026 fails on known texts, and 94% is a mark of the fitting, not
  of right values. Of the fitted values 6 to 9 of 100 are right even then.
- *The 94% hardly tell languages apart.* With changes like Davis's 3 to 4 of 100 texts by shape in other languages
  reach them, and 15 to 17 of 100 of those made like the Disk. In the language of the list, with right values, none to
  17 of 100 by shape do and none to 11 of 100 made like it, even if the shapes misled in four signs, as Davis now
  holds. But their lists are poorer: on the same ones they have 1 to 2 of 100 pairs more than other languages. No text
  stays below 80%, while Davis held it possible that no matching brings half of the pairs (4).
- *What the fitted values add* outside the look-alikes 15 to 30 of 100 texts by shape in other languages reach too, and
  61 to 76 of 100 of those made like it. So half A gives ADDS_LITTLE.
- *Letters and words* are as near as the Disk's in 23 to 24 and 36 of 100 of the last, by the fitting alone; but in the
  language of the list in 45 to 52 and 69 to 92. That speaks for the view a little, though Davis does not count it.
- *Davis worked by steps, not by computer.* Imitated by rule, they bring the same texts to 86% on average, and none of
  100 to 94%; those in the language of the list to 82 to 84%, 1 to 2 points more than others on the same lists. The
  highest of 592 has 92%. So either the eye found more than the rule does, or the Disk is unlike all these texts.

## What will be written

The labels choose the parts of each text; curly brackets are gaps for numbers. *Languages* are those that take part,
with names of their own and with a text; *others* are names of other families. The Disk's value is the one on our list;
report and section 70 say which words the other two would get. The last number is like for like: of 100 texts in other
languages made like the Disk, how many reach, outside the look-alikes, what the same search finds for the Disk.

**The long text**, at most 150 words, for the report and section 70 of `docs/REEVALUATION_2026_09.md`, begins with "B.
Davis (2018, 2026) argues from pairs of signs, without claiming proof, that the Phaistos Disk is in Linear A's
language." Then:
- **TELLS:** "On {languages} known languages (R774) the test of 2018 can tell: {same} of 100 texts reach its bar, 2,
  against names in their language, {others} against others." And with the Disk's own value: "Today the Disk has {Z}
  (2.2 in 2018); with signs rightly matched, such a value comes {times} times as often in the same language as in
  another." What follows goes by the times as often and is no label. If they are 1.5 or more for every kind of texts
  (on half A from a value of about 1.8 on): "That speaks for one language." If they are two thirds or less for every
  kind (below about 0.4): "That speaks rather against one language." Else: "That decides nothing."
- **DOES_NOT_TELL:** "On {languages} known languages (R774) the test of 2018 hardly tells: {same} of 100 texts reach
  its bar, 2, against names in their language, {others} against others. So the Disk's value, {Z} on today's readings
  (2.2 in 2018), decides nothing."
- **ADDS_LITTLE:** "The 94% of 2026 come from fitting: where language and values are right, only {occurring}% of the
  pairs occur in such lists. What fitting adds, a computer finds for {second} of 100 texts in other languages; what it
  finds for the Disk, for {second_like} of 100 made like it."
- **ADDS:** "What the fitting of 2026 adds, a computer finds for few texts in other languages, {second} of 100; what it
  finds for the Disk, for {second_like} of 100 made like it. But where language and values are right, only {occurring}%
  of the pairs occur, not the 94% of 2026."
- The end: "It may still be one language." Or, if the value speaks for it: "Neither test gives a sign its value."

**On the steps**, not for the paper: "With Davis's steps of 2026, imitated by rule, {steps}% of the Disk's pairs occur
in Linear A;" If a known text does as well on its kind of list, or one of half A came as far: "of 100 texts made like
it, {others} in other languages and {same} in the language of their list do as well." Else: "none of {texts} known
texts made like it does as well on its list, in the same language or another, so no known case tells what this means."

**The short text**, at most 45 words, for `PAPER.md`: "B. Davis (2018, 2026) argues from pairs of signs that the
Phaistos Disk is probably in Linear A's language."
- **DOES_NOT_TELL:** "On known languages (R774) the test of 2018 hardly tells one language from two;"
- **TELLS**, by the Disk's value as above: "Tried on known languages (R774), the test of 2018 speaks for this, without
  proving it;" Or "On known languages (R774) the test of 2018 can tell, but today's value decides nothing;" Or "On
  known languages (R774) the test of 2018 can tell; today's value speaks rather against this;"
- **ADDS_LITTLE:** "the 94% of 2026 come from fitting." **ADDS:** "few texts in other languages reach the fit of 2026."
- The end, with ADDS_LITTLE and unless the value speaks for one language: "It remains possible."

## What it cannot show

- *Whether the Disk is in Linear A's language.* A value of the first test shifts the odds, by a factor that the last
  table gives. No sign gains a value.
- *That two languages differ.* Kinship, or another language with Linear A's mixture of sounds, would raise the rates;
  wrong look-alikes would lower those for "the same language".
- *The Aegean of the time.* The known languages are modern, their texts pieces of one translated document, the lists
  names. Linear B and Linear A's own words are nearer, but there text and list are of one kind.

## The files

sha256 with line ends LF; the program does not count if one has changed, nor if the run has been made. *Local* files
are not in the repository (`reports/r774/README.md`).

| file | sha256 |
|---|---|
| `analysis/r774_phaistos_disk.py` | `c62fd7bd9b10d6da1d859facd64debd959e5f5a0046a47d565848399ad0de259` |
| `analysis/r748_other_languages_control.py` | `94112d2ce098cf48dd54a258e0daddb441002bd31bf253ba3a43b0f624986e37` |
| `reports/r774/disk.tsv` | `ccc1473efd17612197562addf800a3c1cb8554543101b3c5989bcefc4a824e42` |
| `reports/r774/languages.tsv` | `e58e705509baecbedfa63383eb4777f81f0a6635a3d28b255ffac0690a6a0529` |
| `reports/r774/known_cases.json` | `f337c9dd446caf514de79b8f80cd92d8040667797f69790c4f125e8b05eb7138` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `tests/test_r774_phaistos_disk.py` | `d29ef86f2555786c4a39339117bde42e746fcf76a10d0e4e541dae49933a2721` |
| `persons.json`, local | `0e4587712c07a55bc4c6a4b43820f1190f9349788bcabc7774cc462a65a29a33` |
| `places.json`, local | `4127300d8bb7f6466a02e58439cec12942d6c8d216526a6078b55a1f2c6a28dc` |
| `mixtures.json`, local | `3a199c1dd784b464b2a3bc038d0a9ec955126dc2601ae8783ee156611be5c57d` |
| `tablets.json`, local | `f6c0672bcfa8bdf493f84b9605cb8b67019d871ed17888d625f92c9f6c016f26` |
| `udhr_txt.zip`, local | `e69781d7d3b70a5493507123a8a8b306629124d09f5155ce9dd4150fed1e10bd` |
| `HTtexts_wayback_2023_last.html`, local | `5768f1bddca5b81ee8e8e041bf9fda0af0a5a7be9b5e3ad9a1d3fc8e1b71df92` |
| `misctexts_wayback_2023_last.html`, local | `aa07209ba7ab2a9c00548df44ebb1e1128fa0ceb973dee65b90891e4ae50340d` |

## The lead's expectation

The first test: TELLS in 88 of 100 cases, DOES_NOT_TELL in 12. The second: ADDS_LITTLE in 96, ADDS in 4. The Disk's
value of 2018 on our list: between 1.2 and 1.9 in 80 of 100 cases, so that it decides nothing in 70, speaks for one
language in 25 and rather against it in 5.

## How the design was made

An author designed a test with one label, on the Disk; an independent reviewer counted again with another program and
had it turned round. Three things were wrong at first: the brief had sign 05 for the look-alike of *ra₂* (it is 45);
the design let a computer change any four look-alikes, more than Davis took; and its label came out as rarely if all is
right as if nothing is. This program, a third one, showed that texts made like the Disk reach the 94% much more often
than texts by shape. A last reader found nearly the same rates with a fourth, and added the comparison with values that
mean nothing, the rates of *letters and words* in the same language, and the sentences on the steps.
