# R753, registered: are there totals without the word KU-RO?

Registered on 2026-12-22, before the heads and ends of the lists without KU-RO have been held against their sums. The
design, the script (`analysis/r753_totals_without_the_word.py`) and its test
(`tests/test_r753_totals_without_the_word.py`) are fixed by the commit that brings this file. A change after it is a
new round. (The commit is local; a push needs the user's word.)

## The question

KU-RO means "total". That is known by arithmetic and by nothing else: its number is the sum of a list. It is the one
word of the accounts whose meaning does not rest on a comparison with another language. A list can have a total without
the word, at its head ("so much in all: so much from A, so much from B") or at its end. If such numbers can be told
from others by counting, more of the accounts can be followed, and the words that stand beside them get a meaning in
the way KU-RO got its own.

## Known before the run

- HT 8 gave the idea. Its two lists write 10 and 5 at the head, and the numbers under them sum to 9½ and 6 with the
  site's values of the fraction signs (R747). It does not count, and is shown beside.
- Earlier rounds held KU-RO, PO-TO-KU-RO and KI-RO against the sums (R397, R459, R469, R527, R533, R747, R750). Two
  tried single tablets without the word: R549 the first, the last and any other number of Malia's tablets, and the bare
  220 of TY 3b; R506 the number of SA-RA₂. They found no total. The whole corpus has not been asked.
- HT 34 has 100, then 70, then KI-RO 30 (R750). Its list is not whole, so that it does not count here.
- J. Younger's commentary, which the lead has on file, has words such as "total" on the pages of many of these tablets.
  They have not been read for this round. Every fit will be looked up there after the run.
- From many rounds the lead has seen most of these tablets, and remembers no other list whose head or end is its sum.
- The corpus has 460 faces of tablets and bars; 198 have three numbers or more, and most of these are damaged or have
  the word. 31 lists without the word are whole, 29 of them from Haghia Triada. They give 44 cases.
- The controls pass. KU-RO's own numbers against the 13 lists that they close: 6 of 12 fit (sums of 10 or more), 0.3
  expected, p = 0.00004. The tablets with KU-RO, the word taken for any other: 4 of 17 cases fit (HT 9b, HT 11b, HT 104,
  HT 117a), 0.3 expected, p = 0.002.
- T1 passes in 0.1% of the cases when the heads and ends are dealt among the lists. If five of the 44 numbers are exact
  totals, it always passes, if four, in 99 of 100 cases, if three, in 46. But KU-RO's own numbers are often sloppy: of
  the twelve, six fit, three miss by one, and three by twenty or more. If the hidden totals miss as these do, five are
  found in 31 of 100 cases, eight in 65, twelve in 87.

## The rule

The docstring of the script says how lists, steps and misses are read. In short: the first number of a whole list is
held against the sum of all that follow, and the last against the sum of all before it. A number that is no total
misses the sum by one, two or five steps as easily as by none. So the near misses, one to five steps on either side,
say how many fits chance gives, and p is the binomial chance of as many fits or more, one in eleven each.

T1 decides: heads and ends together, where the other numbers sum to 10 or more. TOTALS_WITHOUT_THE_WORD at p of 0.01 or
less, else NOT_SHOWN. Beside it, without weight: smaller sums, the two faces of a tablet read as one list, HT 8, and
the uncorrected corpus.

## What follows from the outcomes

- **TOTALS_WITHOUT_THE_WORD:** `PAPER.md` says that some lists have a total without the word, how many fit and how many
  chance gives. The lists are named in the section of the round as candidates, none as certain, with what Younger says
  of them. A word gets the note "stands with totals" only if it has two signs or more and stands with a fitting number
  in two documents or more, and always with the number of T1's lists in which it stands in that place without a fit.
  (With five fits drawn at random some word would get the note in 10 of 100 cases.) No word gets a translation by it.
- **NOT_SHOWN:** `PAPER.md` says that we looked for totals without the word: so many fit, chance gives so many on
  average, and the difference is not shown (with p); and that a few totals as sloppy as KU-RO's own could have escaped
  us. The fitting lists are named in the section with the remark that chance may have given them. It is not said that
  there are none.
- The share of the accounts that can be followed (51%, R750) stays as it is in either case.

## Limits that are known now

Only whole lists count, a small part of those that there were. The values of the fraction signs other than J are the
editors'. A heading may count something else than the entries under it, and a list may go on on another tablet; both
hide totals and make none.

## How the design was made

An independent reviewer read the first draft, and then the second, without producing the outcome. The chance level held
(on made-up lists the zero has 7 to 10% of the near misses, up to 11.5% in short lists sorted by falling size). Nine
points were taken: six lists that were not whole; fraction signs without a value; a control that had been told the
word; the power, which had been given for exact totals only; a second question, on parts of lists, that could not have
found KU-RO's own totals and was dropped; the two earlier rounds; the rule for the note on words; two lists whose total
stands on the next face; and a test of the outcome's own code. The second look brought back one list, took out three
more with a loss beside a number, and made the sentences for NOT_SHOWN weaker.
