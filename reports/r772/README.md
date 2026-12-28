# Hands and goods (R772)

What stands behind the registered test `analysis/r772_scribes_and_goods.py`: did the scribes of Haghia Triada have
fields of their own, as many scribes of Linear B had? `docs/R772_SCRIBES_AND_GOODS_REGISTRATION.md` has the question,
the rule and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `hands.tsv` | every tablet of Linear A to which an editor gives a hand: its hand in each list, building and room; no goods and no text | the lists named below |
| `known_cases.json` | what the count gives for made-up offices and for samples of Linear B; counts only | the program, with `--known-case` |
| `scribes_and_goods.json` | the one run, 28 December 2026: the counts that decide, those beside them, and every hand with its tablets and their goods | the program, with `--registered` |
| `after_the_run.json` | what the outcome rests on, counted after the run | `analysis/r772_after_the_run.py` |

A *hand* is a scribe whom the editors tell from others by the writing. Nobody signed a tablet.

## `hands.tsv`

One row for each tablet, its sides together. 84 tablets of Haghia Triada have a hand in one of the lists.

- `militello`: the hands of Haghia Triada after P. Militello (1989), as J. Younger's pages have them. The digital
  corpus (`corpus`) took them over and lost two on the way, HT 61 and HT 116; here they are put back. 78 tablets, 22
  hands.
- `gorila5`: L. Godart's hands in the fifth volume of GORILA. Haghia Triada: 62 tablets, 16 hands; and HT 6, which has
  two. Khania 43 tablets, Zakros 16, Arkhanes 3.
- `montecchi`: the hands of B. Montecchi's table 4, close to GORILA's, with some of them split (2, 2bis, 2ter). 59
  tablets and HT 6. The book's text (p. 92) speaks of 58 tablets and 19 hands, the table names twenty beside HT 6.
- `corpus`: the field "scribe" of the corpus. For Khania, Zakros and Arkhanes it is the same as `gorila5`.
- `building`: villa or Casa del Lebete, from the corpus; `room`: from Montecchi's table 4.
- "?": the editor doubts the hand or the room. "17+18": two hands on one tablet. "-": none.

**The hands that the test counts** are not a column of their own: two tablets are of one hand only if `militello` and
`gorila5` both say so. That leaves 57 tablets and 17 hands with two tablets or more.

GORILA's list of Haghia Triada was read twice from the page images, with the same result, the other places once; there
it agrees with the corpus on all 62 tablets. Montecchi's table was read by a program that kept tablet, hand and room
and nothing else, since the table also has the class of each tablet, that is its contents.

## `known_cases.json`

`offices` are made up: the agreed tablets with their true hands and buildings, and goods drawn from the tablets of
Haghia Triada that have no hand in any list (`tablets_without_a_hand` of them name a known good; `kinds` says how many
name which). The other parts are samples of Linear B, as many tablets a hand as here. Of 76 tablets with a hand 62 name
a known good (one total, counted without hands or goods beside it), so that every sample loses as large a share.

- `case`: what the sample is. "Dealt among all" or "inside a room": where the hands are dealt anew.
- `samples`; `tablets` and `hands`: the mean number of tablets in a sample, and of hands with two or more.
- `W`, `C`: the means over the samples. `E`, `E_four`: 5, 50 and 95 of 100 samples, for all hands and for the hands
  with four tablets or more alone.
- `labels`: of 100 samples, how many get each label.
- `archives`: how many tablets with a hand and a known good each archive has, and how many of them have three lines or
  more; "ones": if a list of ones is about people there too.

The halves of the hands of Knossos and Pylos were made by a coin before any likeness was counted. The line for E was
drawn on halves A and on made-up offices.

## Sources and their terms

| What | Source | Terms |
|---|---|---|
| hands of Haghia Triada | L. Godart, in L. Godart and J.-P. Olivier, *Recueil des inscriptions en linéaire A* 5 (1985), 83–87 (column "Scribe"; 83–113 for all sites) | printed edition; only the numbers of the hands are taken |
| the same, revised | P. Militello, "Gli scribi di Haghia Triada: alcune osservazioni", *La Parola del Passato* 44 (1989), 126–147; not at hand, after J. Younger's pages ("Godart, GORILA V 83-113, revised by Militello 1989") | only the numbers of the hands are taken |
| a third list, and the rooms | B. Montecchi, *Contare a Haghia Triada* (2019), table 4, 97–107 | CC BY-NC-ND 2.5; the numbers of the hands and the rooms are taken, no text |
| hands, find places and signs for goods of Linear B | DAMOS, Database of Mycenaean at Oslo, University of Oslo (damos.hf.uio.no) | CC BY-NC-SA 4.0; nothing is copied, only our counts stand here |
| the goods of the Knossos tablets a second time | linearb.xyz (LinearBExplorer) | names no licence; nothing is copied, only our counts stand here |
| the tablets of Linear A | `data/corpus_2026_12_25/` | as there |

The two copies of Linear B are not in the repository. The program reads them from the folder that `LINA_R772_DAMOS`
names (search results of DAMOS: document, hand, find place, numbers and signs for goods; no words) and from the file
that `LINA_LINEARB_JS` names, and says so if they are missing.

## What to know before using the numbers

- A hand is a judgement of editors who knew what stands on the tablets. In Linear B the hands were first told apart by
  the writing alone, later also by the kind of clay (R. J. Firth and J. L. Melena, *Minos* 39, 2016, 250–251).
- Linear B's tablets mostly name one good, ours one to five. The rows for tablets of three lines or more are the fairer
  comparison.
- By the luck of the draw a rate of 50 of 100 samples moves by 2.
- No specialist has checked the table of hands.
