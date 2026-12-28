# R772, registered: did the scribes of Haghia Triada have fields of their own?

Registered on 28 December 2026, before anybody who worked on this round had counted which goods stand on the tablets of
which hand. (Earlier rounds of this project had counted parts of it, see below.) The commit that brings this file fixes
the design, the program (`analysis/r772_scribes_and_goods.py`), the table of hands, the known cases and the test. A
change after it is a new round.

## The question

In the palaces of Linear B many scribes wrote about one matter: one about sheep, another about cloth. Was it so at
Haghia Triada, where the largest archive in Linear A was found? Nobody signed a tablet, but editors tell the writers
apart by their writing; such a writer is called a *hand*. If two tablets of one hand name the same goods much more
often than chance gives, the scribes kept to a matter. If not, each wrote about what came. Either answer tells how the
office worked, and no word has to be read for it.

## Who asked before

- B. Montecchi (*Contare a Haghia Triada*, 2019) answers from reading the tablets, without a count: "i pochi scribi
  individuabili non erano comunque professionisti specializzati, poiché tavolette trovate in ambienti diversi e/o
  contenenti registrazioni diverse per contenuto e/o per messa in pagina furono redatte dallo stesso scriba" (81: they
  were no specialised professionals, since one scribe wrote tablets of different rooms, or with entries of different
  content or layout); "come mostra la Tab.4, le stesse persone sembrano occuparsi di prodotti diversi" (92: the same
  persons seem to deal with different products). The hands themselves rest "sul confronto tra pochi segni" (66), on
  comparing a few signs.
- P. Militello ("Gli scribi di Haghia Triada: alcune osservazioni", *La Parola del Passato* 44, 1989, 146; not at hand,
  after Montecchi, 92): writing "potesse essere assolto da chiunque si trovasse a ricevere o consegnare la merce", by
  anybody who took in or handed over goods. Militello's "Ayia Triada Tablets, Findspots and Scribes: A Reappraisal"
  (*Pasiphae* 5, 2011, 59–70) was not at hand either; by its abstract, seen through a search engine, hands 2 and 9
  probably put together what others had written.
- For Linear B T. G. Palaima, after J.-P. Olivier (1967): at Knossos "only two of the forty-one principal scribes do
  not specialize in documents concerned with a particular branch of the palace's economic life", at Pylos "at least ten
  main scribes wrote documents that are concerned with more than one branch" (*Praktika* of the second Peloponnesian
  congress 1, 1981–82, 319). Palaima also asks what stands behind our second label: "Are we to assume that the less
  well documented scribes would have evidenced a similar range of concerns if we had evidence from a longer period?"
  (*Pylos Comes Alive*, 1984, 39).
- Not at hand: I. Schoep (*Minos* 33–34, 1998–99, 273–294; *The Administration of Neopalatial Crete*, 2002) and H.
  Tomas, "Linear A Scribes and Their Writing Styles" (*Pasiphae* 5, 2011, 35–58).
- In this project R535 held the words of account against the hands and found no concentration.

We know of no count on Linear A with a chance level and a known case.

## What has been seen already

Nobody who worked on this round has made the table of hands against goods, or counted it. But the project is not blind.

- *Earlier rounds.* In May and June 2026 R433, R436, R442, R445 and R448 counted people, grain and oil by hand, and R535
  how many kinds of goods each hand names; the project's editions (`CORPUS_TRANSLATION*.md`) print the hand beside each
  text. Nobody opened these files to plan this round, but sentences in the programs were read:
  "personnel/livestock (VIR/\*301/\*21F), HT Scribe 9" (R442); grain is "dominated by ONE hand, HT Scribe 6" (R445);
  "No single scribe monopolises oil (HT Scribe 8/2/15 and KH Scribe 1 each handle a few)" (R448). That is why the label
  asks for the count without hands 9 and 6 as well.
- *Montecchi's judgement*, above.
- *The lead* knows from print that HT 85, 94, 117 and 122 (hand 9) are lists of persons, and on 28 December 2026,
  before this question was put, printed the texts of HT 27 (hand 11), HT 89 (hand 2) and HT 94 (hand 9) with the field
  "scribe" beside them. It has also seen, in this project's notes on Montecchi, the numbers of all tablets that
  Montecchi gives to hand 9, and knows the texts of many tablets of Haghia Triada from the rounds that corrected the
  corpus, though not by their hands.
- *The author of the design* met the numbers of tablets of Montecchi's hands 3, 8, 9 and 10, without goods, after the
  lines had been drawn, and knows from print that HT 13 is about wine and that HT 118 counts pigs.
- *The reviewer* read a paragraph on J. Younger's page from which the contents of some tablets of the Casa del Lebete
  can be guessed, right after the lists of hands, and so knows something of more hands than 9 and 6.
- *When these files were made* three pages of Montecchi's table 4 were printed once with all letters masked, to see the
  layout: tablets, rooms and hands in the order of the table, which is that of its classes.
- *Eight tablets* that were read for the design as "without a hand" have one in another list (HT 6, 15, 22, 23, 61,
  116, 137, 146; only HT 116 is among the agreed ones below). The known cases here do without them.
- *The last reader* of this text met on p. 67 of Montecchi's book a sign for goods that stands on two tablets of one
  hand, neither 9 nor 6, and in R535's results how many kinds of goods hands 9 and 23 name.
- *Totals:* of the 76 tablets to which the corpus gives a hand 62 name a known good, at Khania 36 of 43, at Zakros 10 of
  16, at Arkhanes 2 of 3.

All who worked on this round are runs of one AI system, which knows texts of Linear A from print.

## The data

The corpus is that of 25 December 2026. One unit is a tablet or bar, all its sides together.

**The hands** (`reports/r772/hands.tsv`; no goods stand in it). The corpus has P. Militello's hands of 1989, by way of
Younger's page ("Godart, GORILA V 83-113, revised by Militello 1989"), where two were lost that are put back here (HT
61 and HT 116). R757 warns of counts from this field, which is wrong or empty in some 195 records; on the other 76
tablets it has what Younger's page has. They are not the hands of GORILA V, which are L. Godart's (1985, 83–87):
Militello has 22 on 78 tablets, Godart 16 on 62, and of their 148 and 173 pairs of tablets of one hand only 102 are the
same. The choice would decide the outcome: if Godart's hands are the true ones and every scribe keeps to one matter, a
count on Militello's hands finds so in 13 of 100 trials (the review's count). **So two tablets are of one hand here only
if both say so.** That leaves 57 tablets: 17 hands with two or more (10, 7, three times 4, three times 3, nine times 2),
or 102 pairs, and HT 139 by itself. 35 tablets are from the Casa del Lebete and 22 from the villa; four hands have
tablets in both, where Montecchi (86) thinks of different writers. A doubted hand counts (HT 5, HT 144). HT 6, on which
Godart sees two hands, is out.

**The goods.** Eleven kinds: grain, figs, olives, oil, wine, spices, people, animals, cloth and wool, vessels, hides. A
sign counts wherever it stands on the tablet, by itself or in a '+', also beside a break. NI (figs), QI, MU and AU
(sheep, cattle, pig) are syllables as well: they count only by themselves in a row with a number, or as the heading of
such rows, and not with a bracket (NI[), the mark of a broken word. A side without a known good, but with a list of five
entries or more that are all ones, is about people (in Linear B 25 of 26 such lists name persons, R759). What is broken
off is not guessed. A tablet without a known good is left out. The rules were fixed on the 207 tablets without a hand
and on Linear B.

## The count and the label

- W: how often a tablet shares a good with the other tablets of its hand, the mean over all tablets of hands with two
  or more, each tablet counted once.
- C: the mean of W if the hands are dealt anew among the tablets of the same building, over all possible deals. A hand
  with tablets in both buildings is dealt in both.
- E = (W − C) / (1 − C): 0 as dealt, 1 if two tablets of one hand always share a good.
- p: how often chance gives as much: the hands are dealt 9,999 times, the true ones count as one deal more, and p is
  the share of these 10,000 in which W is as high or higher.

This is counted with all agreed hands and once more without Militello's hands 9 and 6 (13 tablets), of which something
was known. E is also taken for the five hands with four tablets or more (10, 7, 4, 4 and 4 tablets) by themselves.

| label | when |
|---|---|
| ONE_MATTER | p < 0.01 and E ≥ 0.55 in both counts, and E ≥ 0.55 for the hands with four tablets or more |
| ONE_MATTER_OR_ONE_DAY | the same, but the hands with four tablets or more fall short of 0.55 |
| LESS_THAN_AT_KNOSSOS | p < 0.01 in both counts, and E < 0.55 in one of them or in both |
| HANGS_ON_TWO_HANDS | p < 0.01 with all hands, but not without hands 9 and 6 |
| NO_MORE_THAN_CHANCE | p ≥ 0.01 and E < 0.10 in both counts |
| OPEN | everything else |

There is no other line, and every pair of counts gets one label. The lines hold for the numbers as they are, not
rounded.

*Beside it*, without weight and without a label, are printed: the hands of Militello, of GORILA V and of Montecchi,
each list by itself; the hands dealt among all tablets, and inside the rooms (Montecchi's); the count without people,
with tablets that name one good only, and with one good drawn from each tablet; each hand left out in turn, the lowest
and the highest E; the two buildings apart; Khania and Zakros. After all this the table of hands and goods, so that a
reader can judge.

## The known cases

They stand in `reports/r772/known_cases.json`; the program makes them with `--known-case` from two copies that are not
in the repository (`reports/r772/README.md` names sources and terms). 500 samples each, as many tablets a hand as ours,
62 of 76 of them kept. *Made-up offices* have the agreed tablets with their true buildings and Militello's hands as the
true ones; their goods are drawn from the tablets of Haghia Triada without a hand in any list, that is of the 35 of
them that name a known good. A scribe with a matter gets tablets that all name one good, alone or beside others; "in a
row" goes by the tablets' numbers; in the last office below a third of the scribes list only people. *Linear B* is
sampled as it is, dealt among all tablets or inside the rooms in which many hands met (Knossos I3 and C, Pylos 7, 8 and
the Chasm, two streets of Thebes); the largest hand and one of three tablets stand for hands 9 and 6. Each sample has
499 deals; with 9,999, as in the run, LESS_THAN_AT_KNOSSOS comes up to 5 of 100 more often and OPEN as much less.

| of 100 | tablets | W | C | E (5 to 95 of 100) | ONE_MATTER | ONE_MATTER_OR_ONE_DAY | LESS_THAN_AT_KNOSSOS | HANGS_ON_TWO_HANDS | NO_MORE_THAN_CHANCE | OPEN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **made-up offices** | | | | | | | | | | |
| everybody writes about everything | 46 | 33 | 33 | 0.00 (−0.14 to 0.18) | 0 | 0 | 0 | 1 | 78 | 21 |
| a matter of their own in a third of the tablets | 46 | 46 | 42 | 0.07 (−0.13 to 0.27) | 0 | 0 | 1 | 2 | 53 | 43 |
| in half | 46 | 55 | 46 | 0.17 (−0.05 to 0.44) | 0 | 1 | 12 | 8 | 25 | 54 |
| in two thirds | 47 | 68 | 51 | 0.34 (0.09 to 0.62) | 3 | 5 | 26 | 21 | 5 | 39 |
| in four fifths | 46 | 80 | 54 | 0.56 (0.28 to 0.84) | 30 | 14 | 27 | 16 | 1 | 12 |
| in all tablets | 46 | 100 | 62 | 1.00 (1.00 to 1.00) | 99 | 0 | 0 | 1 | 0 | 0 |
| in all, if GORILA V has the true hands | 47 | 100 | 61 | 1.00 (1.00 to 1.00) | 100 | 0 | 0 | 0 | 0 | 0 |
| in all, if Montecchi has the true hands | 46 | 91 | 60 | 0.77 (0.56 to 0.93) | 55 | 23 | 6 | 13 | 0 | 3 |
| a third of the scribes in all, the others in none | 47 | 54 | 42 | 0.20 (−0.01 to 0.49) | 1 | 0 | 15 | 12 | 20 | 52 |
| half of the scribes in all, the others in none | 47 | 68 | 48 | 0.36 (0.09 to 0.70) | 10 | 3 | 30 | 19 | 4 | 35 |
| hands 9 and 6 in all, the others in none | 46 | 51 | 41 | 0.16 (−0.03 to 0.39) | 0 | 0 | 1 | 20 | 31 | 49 |
| nobody, but two tablets in a row about one matter | 46 | 73 | 59 | 0.34 (0.07 to 0.59) | 1 | 8 | 27 | 8 | 5 | 51 |
| three tablets in a row | 46 | 81 | 59 | 0.53 (0.30 to 0.75) | 7 | 35 | 24 | 14 | 1 | 19 |
| four tablets in a row | 46 | 85 | 60 | 0.63 (0.37 to 0.86) | 19 | 47 | 14 | 11 | 0 | 9 |
| only lists of people or only lists of goods | 46 | 58 | 31 | 0.41 (0.15 to 0.64) | 6 | 5 | 63 | 13 | 2 | 10 |
| **samples of Linear B** | | | | | | | | | | |
| Knossos, all hands, dealt among all | 46 | 89 | 27 | 0.87 (0.68 to 1.00) | 93 | 6 | 1 | 0 | 0 | 0 |
| Knossos, all hands, dealt inside a room | 46 | 86 | 40 | 0.76 (0.60 to 0.93) | 63 | 34 | 2 | 0 | 0 | 0 |
| Knossos, half A, dealt among all | 46 | 90 | 26 | 0.87 (0.73 to 1.00) | 97 | 3 | 0 | 0 | 0 | 0 |
| Knossos, half A, dealt inside a room | 38 | 83 | 45 | 0.69 (0.53 to 0.89) | 46 | 37 | 12 | 5 | 0 | 0 |
| Knossos, half B, dealt among all | 46 | 89 | 28 | 0.85 (0.70 to 1.00) | 94 | 5 | 0 | 0 | 0 | 0 |
| Knossos, half B, dealt inside a room | 38 | 90 | 37 | 0.83 (0.74 to 0.98) | 94 | 6 | 0 | 0 | 0 | 0 |
| Pylos, all hands, dealt among all | 47 | 73 | 26 | 0.64 (0.44 to 0.82) | 53 | 15 | 31 | 1 | 0 | 0 |
| Pylos, all hands, dealt inside a room | 42 | 79 | 41 | 0.64 (0.45 to 0.83) | 51 | 16 | 24 | 8 | 0 | 1 |
| Pylos, half A, dealt among all | 40 | 82 | 33 | 0.74 (0.58 to 0.91) | 81 | 9 | 10 | 1 | 0 | 0 |
| Pylos, half A, dealt inside a room | 28 | 88 | 52 | 0.76 (0.53 to 1.00) | 45 | 3 | 2 | 47 | 0 | 3 |
| Pylos, half B, dealt among all | 40 | 61 | 22 | 0.50 (0.35 to 0.66) | 15 | 5 | 78 | 2 | 0 | 0 |
| Pylos, half B, dealt inside a room | 29 | 71 | 38 | 0.51 (0.32 to 0.76) | 16 | 2 | 37 | 41 | 0 | 3 |
| Thebes, all hands, dealt among all | 43 | 98 | 28 | 1.00 (0.92 to 1.00) | 100 | 0 | 0 | 0 | 0 | 0 |
| Thebes, all hands, dealt inside a room | 41 | 98 | 64 | 1.00 (0.84 to 1.00) | 86 | 0 | 0 | 14 | 0 | 0 |
| Knossos, tablets of three lines or more | 46 | 80 | 23 | 0.74 (0.63 to 0.85) | 67 | 33 | 0 | 0 | 0 | 0 |
| Pylos, tablets of three lines or more | 42 | 65 | 32 | 0.48 (0.32 to 0.64) | 13 | 9 | 66 | 9 | 0 | 3 |
| **Linear B, other readings** | | | | | | | | | | |
| Knossos, foods and people alone, all hands, dealt among all | 47 | 94 | 36 | 0.91 (0.77 to 1.00) | 97 | 3 | 0 | 0 | 0 | 0 |
| Knossos, foods and people alone, all hands, dealt inside a room | 37 | 94 | 46 | 0.88 (0.83 to 1.00) | 93 | 6 | 0 | 0 | 0 | 0 |
| Knossos, foods and people alone, half A, dealt among all | 47 | 96 | 38 | 0.93 (0.83 to 1.00) | 100 | 0 | 0 | 0 | 0 | 0 |
| Knossos, foods and people alone, half A, dealt inside a room | 23 | 90 | 82 | 0.44 (0.00 to 0.72) | 0 | 0 | 0 | 36 | 10 | 54 |
| Knossos, foods and people alone, half B, dealt among all | 40 | 90 | 34 | 0.84 (0.71 to 1.00) | 96 | 3 | 1 | 0 | 0 | 0 |
| Knossos, foods and people alone, half B, dealt inside a room | 20 | 100 | 54 | 1.00 (1.00 to 1.00) | 91 | 0 | 0 | 8 | 0 | 0 |
| Pylos, foods and people alone, all hands, dealt among all | 46 | 81 | 36 | 0.71 (0.52 to 0.88) | 70 | 17 | 12 | 1 | 0 | 0 |
| Pylos, foods and people alone, all hands, dealt inside a room | 42 | 81 | 50 | 0.61 (0.39 to 0.84) | 42 | 9 | 26 | 19 | 0 | 4 |
| Pylos, foods and people alone, half A, dealt among all | 35 | 88 | 45 | 0.79 (0.59 to 1.00) | 84 | 8 | 5 | 2 | 0 | 0 |
| Pylos, foods and people alone, half A, dealt inside a room | 28 | 89 | 52 | 0.77 (0.52 to 1.00) | 45 | 1 | 2 | 50 | 0 | 2 |
| Pylos, foods and people alone, half B, dealt among all | 37 | 75 | 34 | 0.61 (0.47 to 0.80) | 52 | 11 | 34 | 3 | 0 | 0 |
| Pylos, foods and people alone, half B, dealt inside a room | 28 | 74 | 56 | 0.40 (0.23 to 0.63) | 6 | 0 | 12 | 28 | 0 | 54 |
| Knossos, lists of ones are about people too | 46 | 88 | 27 | 0.85 (0.66 to 1.00) | 92 | 7 | 0 | 0 | 0 | 0 |
| Pylos, lists of ones are about people too | 46 | 73 | 26 | 0.64 (0.45 to 0.82) | 51 | 16 | 33 | 0 | 0 | 0 |
| Knossos, after linearb.xyz | 46 | 90 | 27 | 0.87 (0.71 to 1.00) | 94 | 6 | 1 | 0 | 0 | 0 |

**How the lines were drawn.** The hands of Knossos and Pylos had been halved by a coin. The line E = 0.55 was drawn so
that 95 of 100 samples from halves A, shaped like all 76 tablets, lay above it, and tried once on halves B: Knossos
passed, Pylos did not (hands 1, 2 and 21, the scribes of many matters, are there). With the agreed hands the lines did
not move: on halves A, dealt among all, the first two labels come in 100 and 89 of 100 samples, inside a room in 83 and
48 (at Pylos too few tablets are left there without two hands).

**What the labels are worth.**

- *A field or a batch.* If nobody has a field but each scribe writes three tablets in a row about one matter, the first
  label comes in 7 of 100 such offices, the second in 35. But Knossos gets the second too, and four in a row bring the
  first in 19.
- *Two hands.* HANGS_ON_TWO_HANDS does not say that only two scribes had a field. It comes in 21 of 100 offices in
  which every scribe keeps to a matter in two thirds of the tablets, and in 20 of 100 in which only these two hands do:
  without them too few tablets are left.
- *No more than chance* speaks against fields as at Knossos: no office with fields in all tablets gets it, whoever has
  the true hands. It does not speak against weaker ones: a matter in half of the tablets gives it in 25 of 100. In
  Linear B it comes in 10 of 100 samples of the foods and people of Knossos, half A, inside a room (five hands, some 23
  tablets), and hardly anywhere else.
- *The middle is mostly open*, and LESS_THAN_AT_KNOSSOS has several causes: weaker fields, scribes who wrote only lists
  of people or only lists of goods, or editors. If editors link two tablets of one scribe six times more easily when
  these share a good, a count on made-up tablets gives it in 67 of 100 (the review's count).
- *Tablets of three lines or more* are the fair comparison, since a short tablet mostly names one good. The sentences
  quote these rows.
- *Lists of ones.* If they count as people in Linear B too, its labels move by 1 or 2 of 100 (last rows), which can be
  the luck of the draw.

## What will be written

The program puts in the numbers of the run where curly brackets stand. W and C are always those of all agreed hands.
**The long text** goes into the report and into section 68 of `docs/REEVALUATION_2026_09.md`. Every outcome begins with

> "Editors tell the writers of unsigned tablets apart by their writing and call each a hand. Here two tablets of Haghia
> Triada are of one hand only if both L. Godart (GORILA V) and P. Militello (1989) say so. Such tablets share a known
> good (or people) in {W} of 100 cases, and in {C} if the hands are dealt anew among the tablets of each building
> ({tablets} tablets; E = {E}, where 0 is chance and 1 always; dealing gives as much in {p} of 10,000 trials). On
> tablets of three lines or more it is 80 and 23 at Knossos, 65 and 32 at Pylos."

Then follows, by the outcome,

- **ONE_MATTER:** "So most of these tablets were written by scribes who kept to one matter; the hands with four tablets
  or more show it too (E = {E_four}). Without people it is {W_plain} and {C_plain}. Reading the tablets had led to
  another view:"
- **ONE_MATTER_OR_ONE_DAY:** "So the scribes mostly kept to one matter, at least for some tablets; whether that was
  their field or one day's work stays open, since the hands with four tablets or more show it less (E = {E_four}).
  Without people it is {W_plain} and {C_plain}."
- **LESS_THAN_AT_KNOSSOS:** "That is more than chance, but less clear than at Knossos. Editors who told hands apart by
  the goods could cause it, or scribes who wrote only lists of people or only lists of goods. Without people it is
  {W_plain} and {C_plain}."
- **HANGS_ON_TWO_HANDS:** "That is more than chance, but only with two hands, 9 and 6, of which something was known.
  Without them it is {W_two} and {C_two}, and dealing gives as much in {p_two} of 10,000 trials; under 100 was needed.
  Perhaps too few tablets are left."
- **NO_MORE_THAN_CHANCE:** "So a hand tells next to nothing of the goods. Fields as clear as at Knossos these scribes
  did not have; weaker ones are not excluded. That agrees with a judgement from reading:"
- **OPEN:** "So neither chance nor a field weaker than at Knossos is excluded. Such a result comes in 21 of 100 made-up
  offices in which everybody writes about everything, and in 54 of 100 in which each scribe keeps to one matter in half
  of the tablets."

and every outcome ends with

> "B. Montecchi holds that the scribes were no specialised professionals and seem to have dealt with different products
> (2019, 81 and 92). Of training and profession the count says nothing. Half of the tablets have no hand, and hands are
> judgements of editors who knew the contents."

**The short text**, at most 40 words, goes into `PAPER.md`:

- **ONE_MATTER:** "Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or people) in {W}
  of 100 cases at Haghia Triada, by chance in {C} (Knossos: 80 and 23): most were written by scribes who kept to one
  matter."
- **ONE_MATTER_OR_ONE_DAY:** "Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or
  people) in {W} of 100 cases at Haghia Triada, by chance in {C} (Knossos: 80 and 23). That may be a field or one day's
  work."
- **LESS_THAN_AT_KNOSSOS:** "Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or
  people) in {W} of 100 cases at Haghia Triada, by chance in {C} (Knossos: 80 and 23, Pylos: 65 and 32). Perhaps
  editors went by the goods."
- **HANGS_ON_TWO_HANDS:** "Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or people)
  in {W} of 100 cases at Haghia Triada, by chance in {C}, but without two hands, 9 and 6 ({W_two} and {C_two}),
  chance is not excluded."
- **NO_MORE_THAN_CHANCE:** "Two tablets in one handwriting (Godart and Militello agreeing) share known goods (or
  people) no more often than chance allows at Haghia Triada: in {W} of 100 cases, by chance in {C} (Knossos, with
  clear fields: 80 and 23)."
- **OPEN:** "Whether the scribes of Haghia Triada had fields of their own cannot be told: two tablets in one
  handwriting (Godart and Militello agreeing) share known goods (or people) in {W} of 100 cases, by chance in {C}."

Whatever comes out, section 6 of `PAPER.md` counts the round among the tests fixed beforehand.

## What it cannot show

- *Trained professionals or not.* That is what Montecchi denies, and it is more than writing about one matter.
- *A field over the years.* The tablets are of one period (LM IB), perhaps of a few weeks.
- *The scribes themselves.* Half of the tablets have no hand, and those with words of account have one more often
  (R535: 70% against 41%). A hand is a judgement of editors who knew the contents.
- *Rooms that nobody noted.* The villa's tablets come from several places; if each had goods and scribes of its own,
  that alone gives one of the first two labels in 6 to 16 of 100 made-up offices, and LESS_THAN_AT_KNOSSOS in 18 to 34
  (the review's count).
- *What a tablet was about.* The count sees signs for goods, not the business: grain may be a harvest or a ration.
- *Other places.* It is one archive with 17 hands. At Khania 28 of 43 tablets are of one hand, and Zakros has too few.

## The files

sha256 with line ends LF; the program does not count if one of them has changed, nor if the run has been made.

| file | sha256 |
|---|---|
| `analysis/r772_scribes_and_goods.py` | `8b73c89e719642b4244c5035c710ff0cdf3542dff5abfde153ed7c500e7eb59a` |
| `reports/r772/hands.tsv` | `e09baf54c64af60818cdda28be4f5bd77447eaf2203e045a53cdf00ef772a115` |
| `reports/r772/known_cases.json` | `6f21c7c0dcbbb1c13564cc41ee7ecdc5a3933cb48b83fdaeb466302eec85b616` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `tests/test_r772_scribes_and_goods.py` | `e9b7fd0ca41282b246e0ca06fca2b5073d48b928185ba22beebd5fc983358ff3` |

## The lead's expectation

OPEN in 28 of 100 cases, LESS_THAN_AT_KNOSSOS in 22, HANGS_ON_TWO_HANDS in 20, NO_MORE_THAN_CHANCE in 14,
ONE_MATTER_OR_ONE_DAY in 8 and ONE_MATTER in 8. The reasons: hand 9 wrote several lists of persons, so that some
surplus is likely; and Montecchi, who read all tablets, saw the same hands at different products. The lead chose the
question; the measure and the lines are the author's, the choice of the hands and the checks the reviewer's.

## How the design was made

An author wrote down the rules for the goods on tablets without a hand and on Linear B, chose the measure on half of
the hands, drew the lines and tried them once on the other half. An independent reviewer counted Linear B with a
program of their own, confirmed the measure and found that the corpus's hands are not GORILA V's; the hands on which
both lists agree, the check against one day's work, the comparison with longer tablets and this list of what had been
seen are the reviewer's. The program here is a third one. A last reader counted made-up offices and fourteen rows
of the table with a fourth: W, C and E are the same to nine decimals, the rates within the luck of the draw.
