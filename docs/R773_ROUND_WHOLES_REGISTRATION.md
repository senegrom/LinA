# R773, registered: were round wholes divided, and do round amounts stand together?

Registered on 28 December 2026, before anybody who worked on this round had counted how round the amounts of single
tablets of Linear A are, or whether a list adds up to a multiple of ten. (Earlier rounds of this project had counted
all amounts together and the written totals, see below.) The commit that brings this file fixes the design, the program
(`analysis/r773_round_wholes.py`), the known cases and the test; a change after it is a new round.

## Two questions, two answers

An amount is *round* here if it is a multiple of ten, else *irregular*. The questions:
1. **Were round wholes divided?** On the tablets of the flocks of Knossos the numbers of rams, ewes and missing sheep
   are irregular but add up to a round one, since every flock had a set size. In how many lists of Linear A do the
   irregular amounts add up to a multiple of ten?
2. **Do round amounts stand together?** In Linear B some tablets give round amounts (herds, men posted on the coast)
   and others irregular ones (people counted). Is it so in Linear A?

Each question gets a label of its own, and neither answer hides the other. One asks because round numbers have long
been taken for amounts set beforehand, irregular ones for counts. **The numbers cannot tell that:** the tax of Pylos
(Ma) is irregular though a formula set it, and herds are round. So no text below says "planned" or "counted".

## Who asked before

- **Linear B.** M. Ventris and J. Chadwick (*Documents in Mycenaean Greek*, 1956, 197): "it was Sundwall (1936) who
  pointed out the curious fact that on most of the complete tablets the figures add up to 100 or a similar round
  number, including the deficit", so before the decipherment. M. I. Finley (1957, 130): "the frequency of round numbers
  in the totals show that these are not flock censuses"; J. Chadwick (1958, 122): "a census is excluded by the round
  numbers and the calculated deficit" (both after J. T. Killen, *BSA* 59, 1964, n. 10). Killen showed that the flocks
  were real and had a set size. P. Halstead (*BSA* 94, 1999, n. 27), on 76 flocks: "the addition of odd numbers of
  wethers and ewes makes up a multiple of 50 [...] in 61 flocks and a multiple of 10 (but not 50) in a further 7
  flocks". In cloth "multiples of five and ten regularly appear" in store, and there is "no evidence" for it "in
  records of deliveries of cloth to the palace" (Killen, *Minos* 37–38, 2002–03, 104–105).
- **Linear A.** M. Pope (*BSA* 55, 1960, 204 f., in Killen's words, 1964, n. 49): "a number of Linear A tablets exhibit
  totals (like 95 [...]) which suggest that, for some reason, totals of 100, 50, &c, were on occasion reduced by 5 per
  cent". B. Montecchi (*Contare a Haghia Triada*, 2019) infers from regular amounts that they were set beforehand:
  "quantità prestabilite di orzo: 1) le cifre sono regolari" (94, HT 86 and 95); regularity "potrebbe accordarsi sia
  con registrazioni di assegnazioni prestabilite (come nella tavoletta lineare B PY Vn 20), sia con prelievi fiscali
  regolari" (120); wine in Linear B, after R. Palmer (1996, 278), was given out in quantities "modeste e regolari,
  probabilmente perché pianificate" and collected in such as were "assai maggiori e irregolari" (135). But "soltanto in
  pochissimi casi isolati è possibile ravvisare una certa regolarità matematica" (211; see also 184, 193–194 and 212).

So the inference "regular means set beforehand" is theirs, for Linear A too. New is only the count, list by list and
tablet by tablet, with a chance level and known cases.

## What has been seen already

How often lists without KU-RO add up to a multiple of ten, or how round amounts are spread, nobody has counted. But:
- *Earlier rounds.* R526 (June 2026, on the uncorrected corpus) counted all amounts together. Of 260 entries of ten or
  more 47% were multiples of ten, of the 237 without a fraction 51% (9% end in 5); grain 64%, Haghia Triada 51%. **Of
  20 totals after KU-RO 9 were multiples of ten**, where 2 to 4 would be if round and irregular entries were mixed on
  every list (the design's count, with last digits by lot). R526 took that for mere arithmetic, but it hints at an
  answer to both questions: at round wholes, or at lists of round amounts. So the first count leaves out every tablet
  with KU-RO, and the second is made once more without them. The older rounds R431, R475 and R499 were not opened.
  Lists were added up before for other questions (R753: in 31 whole lists without KU-RO the first and the last number
  against the rest; R549: Malia; R534: ZA 20 against its KU-RA). None asked for tens. R753 found one such number, on HT
  12, as the paper says; the tables of the three were not opened.
- *Print.* Montecchi names HT 11, 31, 86, 95, 118, 123 and 146 for their regular amounts, and R526's program has
  amounts of HT 37: these are the eight tablets "known before". The first count leaves them out too, since HT 86 and 95
  are known to be round. (R526's program also has a KI-RO of 400 on HT 15, which is no entry.)
- *The lead* knows from print many lists of Haghia Triada with their numbers (HT 13, 85, 86, 88, 94, 95, 102, 117 and
  122 among others) and has added up none without a written total. *The author of the design* remembers some written
  totals, and saw the rows of ten sides with every digit but the first masked, and so which of their amounts have a
  fraction (these now count in neither question). *The reviewer* saw the entries of HT 86, 95 and ZA 15 (it has KU-RO)
  in Montecchi's book, and single amounts of HT 13, 92 and 128.
- *When these files were made* the change log of the corpus was read, which has totals of HT 27a and 131b and one
  amount each of HT 43, 45b and 94a, and in Montecchi's book the broken figures of a small fragment. What is left for
  the two counts was counted with last digits drawn by lot, but with breaks, fractions and KU-RO where they stand; only
  sums over all tablets were printed, and some such rows, to see how breaks look. HT 43, 45, 92 and 128 do not count as
  known before. *The last reader* saw KU-RA's 130 on ZA 20 in an older document, and the one irregular number of HT 95
  in Montecchi.
- *All* who worked on this round are runs of one AI system, which knows texts of Linear A from print.

## The data

The corpus is that of 25 December 2026, its tablets and bars; rows, goods and numbers are read by the project's own
programs (R750, R755, R490). A heading gives its goods to the rows below it; goods whose sign is not understood count
as "no known sign", vessels, hides and other known signs as "other signs". Totals (KU-RO, PO-TO-KU-RO, what goes on
with one, and KU-RA on ZA 20 and ARKH 2, which is KU-RO but for a vowel: R760) and rows with KI-RO in them are no
entries. Further:
- An amount is *damaged* if a sign is lost in it or directly before or behind it; a damaged word before it is no
  matter. Damaged amounts count in neither question: in Linear B about a third of the irregular numbers directly before
  a break have lost their units and look round (the review's count). Nor do amounts *with a fraction*. (A break right
  before an amount of ten or more spares its units. Such amounts would add five lists, but on four of them nothing is
  left before the number, and nobody knows what it counts: they stay out.)
- A row *has lost its number* if it has none and breaks off where the number would stand, unless the next row is a
  number by itself. If no sign in it says what it is about, it may belong to any list of its side.

## The first count: lists and their sums

**A list** is the amounts of one kind of goods on one side of a tablet: two or more, none damaged, none with a
fraction, one of them ten or more. How strict to be beyond that was decided by the number of lists alone:
- no KU-RO on the same side (the design's rule) leaves 25 lists;
- no KU-RO on any side of the tablet, no tablet known before, and no list of fives alone, leaves 18;
- **and no list that may have an entry which has lost its number** leaves **15**. This is the main rule;
- and no list beside a line that is lost altogether leaves 10.

A list that lacks an entry cannot add up. If half of the lists are parts of round wholes, the last three rules give
ROUND_WHOLES in 34, 37 and 13 of 100 made-up archives and NOT_THE_RULE, wrongly, in 5, 2 and 2.

**What counts** are the irregular amounts of a list, small ones and repeats too. There must be two or more of them, not
all multiples of five (15 + 25 = 40 says nothing). About seven of the 15 lists will remain. For these:
- s: in how many the irregular amounts add up to a multiple of ten.
- c: the same if their last digits are dealt anew among these lists, those of amounts under ten by themselves and the
  others by themselves, the mean of 9,999 deals. A deal that makes a list of fives alone is made again.
- p: the share of the deals, with the true lists as one more, that give s or more.

| label of the first question | when |
|---|---|
| ROUND_WHOLES | p < 0.01 |
| NOT_THE_RULE | p ≥ 0.01, and s not above the line for so many lists (table below) |
| OPEN | the rest |

The line comes from 100,000 made-up archives in which a coin decides for every list whether it is part of a round
whole: of those with as many lists that count, at most 5 of 100 have no more sums than this. Under four lists: none.

| lists | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| at most | none | none | none | 0 | 0 | 0 | 1 | 1 | 1 | 2 | 2 | 3 | 3 | 3 | 4 |

## The second count: two amounts of one tablet

The undamaged amounts of ten or more without a fraction, both sides of a tablet together, each different amount of a
tablet once, on the tablets with two or more of them, 61 tablets with 183 amounts:
- W: how often two amounts of one tablet are alike, both round or both irregular. **Every amount weighs the same**: for
  each the share of its tablet's other amounts that are like it, and of these shares the mean. In all of Pylos the
  surplus over chance (E, below) is 0.24 this way, 0.12 if all pairs weigh the same, 0.32 if all tablets do.
- C: the mean of W if the *numbers* are dealt anew among the tablets of the same place, inside the four classes of size
  from ten on, so that no number stands twice on a tablet; 9,999 deals.
- E = (W − C) / (1 − C): 0 as dealt, 1 if all amounts of a tablet are always alike. p: as above, for W.

This is counted three times: as said; with the numbers dealt inside one kind of goods as well; and as said, but without
the tablets known before, that is all with KU-RO and the eight named above (41 tablets with 113 amounts remain).

| label of the second question | when |
|---|---|
| TOGETHER | p < 0.01 in both dealings, and p < 0.05 without the tablets known before |
| TOGETHER_OR_BY_GOODS | p < 0.01 in the first dealing alone, and p < 0.05 without the tablets known before |
| NOT_SEEN | p ≥ 0.01 in the first dealing, and E < 0.15 |
| OPEN | the rest |

Every outcome gets one label for each question; the lines hold for the numbers as they are, not rounded.

*Beside it*, without weight or label, are printed: the sums by the other three rules, and over whole sides; how many of
KU-RO's own numbers (ten or more, undamaged) are multiples of ten, against the sums of their entries dealt anew (seen
in part, R526); the second count with the other two weights and, with 999 deals, with fractions, without KU-RO's
tablets, at Haghia Triada alone, for multiples of five, where no known sign stands, and without the tablets of any one
hand (`reports/r772/hands.tsv`; lowest and highest E); then the lists and tablets by name.

## The known cases

They stand in `reports/r773/known_cases.json`; `--known-case` makes them from the corpus, whose last digits it first
draws by lot, and from two copies of Linear B that are not in the repository (`reports/r773/README.md` has sources and
terms). Each row has 500 archives or samples. *Made-up archives* are the tablets of Linear A with their goods, places,
breaks and fractions. For the first question every amount is drawn anew inside its class of size; for the second each
tablet gets as many different amounts of each size as it has, none twice. If a row does not say otherwise, every other
amount of ten or more is a multiple of ten, as in Linear A (R526). *Samples of Linear B* have as many lists as Linear
A, or as many tablets with as many different amounts.

In the whole archives the main rule finds sums that are multiples of ten in 102 of 105 flocks of Knossos (by chance
12), in 7 of 10 lists of its other sheep (0.8), and in 12 of 101 of all other lists of Knossos and Pylos (9.7).

| first question, of 100 | lists | add up | by chance | ROUND_WHOLES | NOT_THE_RULE | OPEN |
|---|---:|---:|---:|---:|---:|---:|
| **made-up archives** | | | | | | |
| nothing: every other amount is a ten | 7 | 0.7 | 0.7 | 0 | 72 | 28 |
| three in ten lists are parts of round wholes | 6 | 2.3 | 0.8 | 13 | 13 | 73 |
| half of the lists are | 6 | 3.3 | 0.8 | 40 | 4 | 56 |
| half of them are, but one beside a lost line is not complete | 6 | 2.4 | 0.8 | 16 | 12 | 72 |
| all lists are | 6 | 6.3 | 1.1 | 84 | 0 | 16 |
| a third of the lists in fives | 4 | 0.5 | 0.5 | 0 | 47 | 52 |
| half of the lists in fives | 3 | 0.3 | 0.4 | 0 | 29 | 71 |
| **samples of Linear B** | | | | | | |
| the flocks of Knossos | 12 | 11.4 | 1.5 | 100 | 0 | 0 |
| every other list a flock, the rest from all other lists | 11 | 6.5 | 1.2 | 94 | 0 | 6 |
| the other lists of Knossos, with other sheep | 8 | 2.0 | 0.8 | 8 | 31 | 60 |
| the other lists of Knossos, without sheep | 11 | 1.3 | 1.1 | 0 | 89 | 11 |
| Pylos | 10 | 1.2 | 1.0 | 0 | 84 | 16 |

| second question, of 100 | tablets | amounts | W | C | E (5 to 95 of 100) | TOGETHER | TOGETHER_OR_BY_GOODS | NOT_SEEN | OPEN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **made-up archives** | | | | | | | | | |
| nothing: every other amount is a ten | 61 | 183 | 48 | 48 | 0.00 (−0.12 to 0.11) | 0 | 1 | 99 | 0 |
| half of the tablets round (85 of 100 tens), half not (25) | 61 | 183 | 64 | 50 | 0.28 (0.14 to 0.41) | 76 | 5 | 5 | 14 |
| a third round (85), the others not (25) | 61 | 183 | 64 | 52 | 0.25 (0.12 to 0.38) | 65 | 9 | 10 | 16 |
| half of the tablets 75 of 100 tens, half 30 | 61 | 183 | 57 | 49 | 0.15 (0.02 to 0.27) | 21 | 8 | 51 | 20 |
| a fifth of the tablets 95 of 100 tens, the others 40 | 61 | 183 | 58 | 50 | 0.16 (0.04 to 0.28) | 28 | 10 | 45 | 17 |
| only the goods differ, those that we can read | 61 | 183 | 50 | 49 | 0.03 (−0.08 to 0.14) | 0 | 2 | 96 | 1 |
| and those that we cannot read | 61 | 183 | 53 | 50 | 0.07 (−0.05 to 0.19) | 2 | 4 | 85 | 9 |
| fractions throughout on a tenth of the tablets more | 55 | 165 | 49 | 48 | 0.00 (−0.10 to 0.11) | 0 | 0 | 98 | 1 |
| three scribes, each with a habit of their own | 61 | 183 | 63 | 55 | 0.16 (−0.04 to 0.50) | 37 | 6 | 48 | 10 |
| ten scribes, each with a habit of their own | 61 | 183 | 63 | 53 | 0.22 (0.04 to 0.41) | 52 | 6 | 26 | 16 |
| **samples of Linear B** | | | | | | | | | |
| Knossos without the flocks | 61 | 175 | 69 | 49 | 0.38 (0.30 to 0.45) | 84 | 10 | 0 | 7 |
| the flocks of Knossos alone | 61 | 142 | 76 | 61 | 0.36 (0.25 to 0.49) | 73 | 3 | 0 | 23 |
| Pylos | 61 | 183 | 62 | 49 | 0.26 (0.18 to 0.35) | 84 | 5 | 1 | 10 |
| Pylos without the armour tablets | 61 | 183 | 60 | 49 | 0.21 (0.13 to 0.29) | 56 | 7 | 11 | 26 |
| Pylos without the coast tablets | 61 | 183 | 60 | 49 | 0.22 (0.13 to 0.30) | 32 | 43 | 9 | 17 |
| Pylos without both | 61 | 183 | 57 | 49 | 0.16 (0.08 to 0.24) | 6 | 22 | 44 | 28 |

**The story of the trial.** The design had asked "planned or counted?" and given one label for both counts. It chose
its measure at Knossos and tried it once at Pylos, on the condition that the sorting by tablet, now our second
question, came out in 80 of 100 samples of Linear A's size. Pylos gave 80. With a condition added afterwards (it must
hold without the tablets known before) it gave 74, below that line, and the design's summary did not say so; 81 only
after the reading of Linear A had been mended. The review then found that the dealing let a number stand twice on a
tablet, so that the printed rates were too good (76 of 100 for round tablets beside others, not 95). By the rules above
Pylos gives TOGETHER in 84 of 100 samples. **But Pylos is one archive looked at many times**: a sample holds about six
of ten of its tablets. **And it rests on two scribes**: the eleven tablets with armour, of one hand, always have 20 and
10 or 22 and 12, the five with men posted on the coast, of another, round amounts alone. TOGETHER comes in 56 without
the armour, in 32 without the coast and in 6 without both. So this question comes second.

The design had also sorted groups of tablets of Linear B into planned and counted ones, which plays no part any more.
Three whose numbers had been seen went where these fitted: PY Vn 20 (round) to the planned ones, although a formula
gave it (Killen 1983, 77), Ma and An 610 (irregular) aside. In all groups that words call planned, taxes too, 63 of 150
amounts are round (0.42), among counted people 0.25.

**What the labels are worth.**
- *First question.* If nothing is there, ROUND_WHOLES comes in fewer than 1 of 100 archives, also if lists are written
  in fives. If all lists are parts of round wholes, as in the flocks, it comes in 84, if half are in 40, if three in
  ten are in 13: so it misses a real custom more often than not if not all lists follow it, it does not say how many
  do, and its absence does not say that none does. NOT_THE_RULE comes in 72 if nothing is there, and still in 13 if
  three in ten are parts: it speaks against a rule, not against single cases. In the archives of the second table,
  where tablets, goods or scribes differ and no whole is divided, ROUND_WHOLES comes in at most 1 of 100 and
  NOT_THE_RULE in 63 to 76.
- *Second question.* TOGETHER comes in 76 of 100 archives if half of the tablets are round (85 of 100 amounts) and half
  are not (25), but only in 21 if the difference is weaker (75 and 30); then NOT_SEEN comes in 51. So NOT_SEEN speaks
  against a clear division alone. With one kind of list TOGETHER and TOGETHER_OR_BY_GOODS come in fewer than 1 of 100.
  The latter does not prove the goods to be the reason: it comes in 5 if tablets differ, in 2 or 4 if only goods do.

## What will be written

Curly brackets: numbers of the run. **The long texts** go into the report and section 69 of
`docs/REEVALUATION_2026_09.md`, **the short ones** (at most 40 words) into `PAPER.md`; its section 6 counts the round.

**First question.** The long text begins with
> "The flocks of Knossos had round sizes: their irregular numbers (no multiples of ten) add up to a multiple of ten on
> 102 of 105 tablets, by chance on 12; in all lists of Knossos and Pylos but those of sheep at Knossos it is 12 of 101,
> by chance 9.7. In {s} of {n} lists of Linear A (one kind of goods on one side, undamaged, no fraction, no written
> total, two irregular amounts or more) these add up to a multiple of ten. Dealt anew they do so in {c}, and as many or
> more come in {p} of 10,000 trials."

and goes on by the label:
- **ROUND_WHOLES:** "So some of these lists look like round wholes that were divided. Whether the whole was a set size,
  a stock or a due, the count cannot tell, nor which of the lists come by chance." Short: "In {s} of {n} lists of
  Linear A the irregular amounts (no multiples of ten) add up to a multiple of ten, by chance in {c}: as if round
  wholes had been divided, as in the flocks of Knossos."
- **NOT_THE_RULE:** "If half of the lists were parts of round wholes, so few would come in at most 5 of 100 made-up
  archives. So that was not the rule in lists without a written total (of 20 known totals 9 are round). Single cases
  are not excluded, and some lists may have lost a line." Short: "In {s} of {n} lists without a total Linear A's
  irregular amounts (not round) add up to a multiple of ten, by chance in {c}. So dividing round wholes, as in the
  flocks of Knossos, was not the rule there."
- **OPEN:** "That excludes neither luck nor that half of the lists are parts of round wholes." Short: "Whether Linear
  A's irregular amounts are parts of round wholes, as with the flocks of Knossos, is open: in {s} of {n} lists they add
  up to a multiple of ten, by chance in {c}."

**Second question.** The long text begins with
> "Of two different amounts on one tablet of Linear A (ten or more, undamaged, without a fraction) both are multiples
> of ten or both are not in {W} of 100 cases. Dealt anew among the tablets of each place, inside classes of size, it is
> {C}, and as much or more comes in {p} of 10,000 trials ({tablets} tablets, {amounts} amounts; every amount weighs the
> same). At Knossos, without the flocks, it is 69 and 49, at Pylos 62 and 49, without two of its scribes 57 and 49."

and goes on by the label (OPEN can come in two ways: luck is not excluded, or it hangs on the tablets known before):
- **TOGETHER:** "So round amounts tend to stand together, inside one kind of goods too, and without the tablets known
  before. Why, the count cannot tell: kinds of lists, habits of scribes, goods without a known sign and divided round
  wholes look alike." Short: "In Linear A round amounts tend to stand together: two amounts of one tablet (ten or more)
  are alike, both multiples of ten or both not, in {W} of 100 cases, by chance in {C}. The reason stays open."
- **TOGETHER_OR_BY_GOODS:** "So round amounts tend to stand together, also without the tablets known before. Dealt
  inside one kind of goods too, as much or more comes in {p_goods} of 10,000 trials, and under 100 was needed: the
  goods may be the reason, or too few amounts are left." Short: "In Linear A two amounts of one tablet (ten or more)
  are alike, both multiples of ten or both not, in {W} of 100 cases, by chance in {C}. Inside one kind of goods this
  cannot be shown."
- **NOT_SEEN:** "So round and irregular amounts are not seen to keep apart. A weak difference would not show: if the
  amounts of half of the tablets were tens in 75 of 100 cases and those of the other half in 30, this outcome would
  still come in 51 of 100 archives." Short: "In Linear A round (multiples of ten) and irregular amounts are not seen to
  keep apart: two of one tablet, ten or more, are alike in {W} of 100 cases, by chance in {C}. A weak difference would
  not show."
- **OPEN:** "That is too little to exclude luck and too much to say that nothing is seen." Short: "Whether round
  (multiples of ten) and irregular amounts of Linear A keep apart cannot be told: two of one tablet, ten or more, are
  alike in {W} of 100 cases, by chance in {C}, too little to exclude luck."
- **OPEN, because of the tablets known before:** "But without the tablets of which something was known before it is
  {W_unseen} and {C_unseen}, and as much or more comes in {p_unseen} of 10,000 trials, where under 500 was needed. So
  the question stays open." Short: "Whether round (multiples of ten) and irregular amounts of Linear A keep apart stays
  open: two of one tablet, ten or more, are alike in {W} of 100 cases, by chance in {C}, but not surely without tablets
  known before."

## What it cannot show

- *Planned or counted*, see above; nor what a round whole was: a set size, a stock that was shared out, a due.
- *Wholes that do not stand on one side under one sign*, but on both sides, on two tablets or over several goods.
- *Complete lists.* 5 of the 15 lists stand beside a line that is lost altogether. If an entry of each went with it,
  NOT_THE_RULE comes wrongly in 12 of 100 instead of 4 where half of the lists are parts of round wholes. The grain of
  HT 101 and KH 10 stands beside a number that has lost its words and may be grain too.
- *What was missing.* At Knossos the missing sheep belong to the whole. KI-RO, which may be something like it, does not
  count here (it stands beside two lists, HT 1 and 15).
- *Why round amounts stand together*, if they do. Scribes with habits of their own give it as well as kinds of lists,
  and so do goods that we cannot read. The flocks show a trap: they are lists of one kind by one scribe and sort
  themselves all the same, since 80 and 20 are both round and 73 and 27 both not.

## The files

sha256 with line ends LF. The program does not count if one of them has changed or if the run has been made. The last
four are other rounds' readers; since R750's grows, the test asks after the run only that they give the same report.

| file | sha256 |
|---|---|
| `analysis/r773_round_wholes.py` | `0ba4796f6b22015b347f062b1870268e6871cfefb6088be2fbc709f7a32096c9` |
| `tests/test_r773_round_wholes.py` | `4c99dfa3a77306919daa2cd7f0577f3fb04edeb55b1b24f219575a75d55b139c` |
| `reports/r773/known_cases.json` | `ff0110b55c0f9dc86fed7f50d547c7ae4249c154101870f1c027087a8be64faa` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `reports/r772/hands.tsv` | `e09baf54c64af60818cdda28be4f5bd77447eaf2203e045a53cdf00ef772a115` |
| `analysis/r750_short_paper_numbers.py` | `40694c31e13fdb259c47de09992aefb890b3defbd4c19f127388b784400f9714` |
| `analysis/r755_counted_or_measured.py` | `1992b75afd981a2978c64e87882a48a26f6edb1be95e58f29c20f4984fdfc85a` |
| `analysis/r490_decipherment_scorecard.py` | `a937c6c127eb307a5d9405b7bda8f752a80684cd3a9322f424f5cc9a81461477` |
| `analysis/r747_headline_claims_reread.py` | `9857ec6720310f2e0dac3ea93a8828c8692bba016384184d30208d369146d232` |

## The lead's expectation

First question: ROUND_WHOLES in 12 of 100 cases, NOT_THE_RULE in 44, OPEN in 44. Second question: TOGETHER in 42,
TOGETHER_OR_BY_GOODS in 8, NOT_SEEN in 25, OPEN in 25. (Before the last reader's changes, when ten lists seemed to
count, the lead had written down 18, 53 and 29, and 45, 15, 22 and 18.)

## How the design was made

An author collected what had been said, found that the sums tell divided wholes from other lists, and drew the lines at
Knossos and on made-up archives. An independent reviewer counted Linear B again, from two texts, and agreed; the
dealing of numbers instead of marks, the fractions left out, the rules against KU-RO on another side and against lists
in fives, the story above and most of the short sentences are the reviewer's. The lead made two questions of one, put
the first one first, and asked for the rule against entries without their number and for a label that can say no. The
program here is a third one: it reads the same amounts as the design's (1,470 on tablets drawn by lot, 1,526 of Linear
B) and gives the same chance level as the review's and as an exact one. A last reader wrote both counts anew from this
text and agreed; KI-RO inside a row, KU-RA, the tablets known before, the two classes of the first count and the second
label of the second question were mended after that.
