# Round wholes and round amounts (R773)

What stands behind the registered test `analysis/r773_round_wholes.py`: do the irregular amounts of Linear A's lists
add up to round wholes, as in the flocks of Knossos, and do round amounts stand together on their tablets?
`docs/R773_ROUND_WHOLES_REGISTRATION.md` has the questions, the rules, the labels and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `known_cases.json` | what both counts give for made-up archives and for samples of Linear B, and how much of Linear A is left for them; counts only | the program, with `--known-case` |
| `round_wholes.json` | the one run, 28 December 2026: both answers, the counts beside them, and the lists and tablets by name | the program, with `--registered` |
| `after_the_run.json` | what the outcomes rest on, and how round KU-RO's totals are, counted after the run | `analysis/r773_after_the_run.py` |
| `totals_in_print.tsv` | the 20 numbers of KU-RO that the run counted, and seven more, held against the printed edition after the run | GORILA I and III |

An amount is *round* if it is a multiple of ten, else *irregular*.

## `known_cases.json`

- `linear_a`: how many lists each rule lets pass (`lists_that_pass`), how many of those of the main rule stand beside a
  line that is lost altogether, how many amounts they have; and how many tablets and different amounts the second count
  has, with and without the tablets known before, and with fractions. Every last digit was drawn by lot before this was
  counted, and nothing is said of single tablets.
- `line`: for each number of lists that count the most sums with which the label NOT_THE_RULE can come: at most 5 of
  100 made-up archives give as few (100,000 archives). In these a coin decides for every list whether it is part of a
  round whole, and the lists that then count are taken. Under four lists there is none.
- `linear_b`: the sums in the whole archives of Knossos and Pylos by the main rule: lists that pass, lists with two
  irregular amounts or more (not fives alone), how many of these add up to a multiple of ten, how many by chance, and
  p.
- `made_up`, `first_b`, `second_b`: one row for each known case, 500 archives or samples each. `lists`, `tens`,
  `by_chance`, `tablets`, `amounts`, `round`, `W`, `C`: means; `E`: 5, 50 and 95 of 100; `first`, `second`: how often
  each label of the first and of the second question comes, of 100.

*Made-up archives* are the tablets of Linear A with their goods, places, breaks and fractions, and with amounts drawn
anew inside their classes of size: every amount of every list for the first question, and as many different ones as a
tablet has, none twice, for the second. How they are drawn, the name of the row says; rows about lists alone have no
second question. *Samples of Linear B* have as many lists as Linear A, or as many tablets with as many different
amounts. The deals are fewer than in the run (999 and 499 instead of 9,999).

## Sources and their terms

| What | Source | Terms |
|---|---|---|
| amounts, goods and breaks of Linear B | linearb.xyz (LinearBExplorer) | names no licence; nothing is copied, only our counts stand here |
| doubtful digits of the same | DAMOS, Database of Mycenaean at Oslo, University of Oslo (damos.hf.uio.no) | CC BY-NC-SA 4.0; nothing is copied, only our counts stand here |
| the tablets of Linear A | `data/corpus_2026_12_25/` | as there |
| the hands of Linear A, left out one by one in the run | `reports/r772/hands.tsv` | as there |

The two copies of Linear B are not in the repository. The program reads them from the file that `LINA_LINEARB_JS` names
(LinearBInscriptions.js) and from the folder that `LINA_R772_DAMOS` names (search results of DAMOS: document, hand,
find place, numbers and signs for goods; the same as for R772), and says so if they are missing.

## What to know before using the numbers

- An amount is left out if a sign is lost in it or directly beside it, or if one of the two sources of Linear B doubts
  a digit. Directly before a break a third of the irregular numbers seem to have lost their units and look round.
- Flocks are the tablets of the series Db to Dg of Knossos (rams, ewes, old and missing sheep of one shepherd); "all
  other lists" leaves out the other sheep of Knossos as well, which had set sizes too.
- Pylos is one archive: each sample holds about six of ten of its tablets. So "of 100 samples" says how firmly Pylos
  shows a thing, not how often another archive would.
- By the luck of the draw a rate of 50 of 100 moves by 2.
