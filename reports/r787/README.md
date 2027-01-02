# Did the scribes of Haghia Triada keep an entry whole on its line? (R787)

What stands behind the registered test `analysis/r787_entry_and_line.py`. `docs/R787_ENTRY_AND_LINE_REGISTRATION.md` has
the question, the count and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `known_cases.json` | what the count gives for made-up scribes, Linear B and printed lists: rates and shares, no text | the program, with `--known-case`; the last part by the reviewer |
| `line_ends_to_check.tsv` | sixty line ends drawn by lot; not what stands there | the program, with `--draw-line-ends` |
| `line_ends_checked.tsv` (before the run) | the same list with `right` or `wrong` for each | somebody who held them against the edition and did not count |
| `entry_and_line.json` (the run) | the one registered run on Linear A, 2 January 2027, 18:03 UTC | the program, with `--registered` |
| `twenty_by_eye.tsv` (after the run) | how twenty other line ends look to a person | the critic, before seeing what the program says of them |
| `after_the_run.json` (after the run) | what the outcome rests on | `analysis/r787_after_the_run.py` |

## The run

Registered in commit eeff18b (2 January 2027, 15:57 UTC), the design was published alone as 8b8dbbb at 15:58 UTC, on
the branch `registrations`. The one run began at 18:03:19 UTC and took nine seconds, on the files of commit 7e6528e and
the sixty checked line ends: 58 right, two wrong (HT 113 line 2, HT 123+124a line 3), where up to three were allowed.
The program does not run if a registered file was changed. Its outputs stand as it wrote them in commit 7da3999 and are
held by their hashes (`tests/test_registered_files.py`).

## After the run

A critic who had not worked on the round counted again and tried to explain the outcome away. Section 80 of
`docs/REEVALUATION_2026_09.md` says what came of it; `after_the_run.json` has the numbers.

- `the label`: what becomes of it. `with more draws`: 400,000 draws of the hands in the place of 9,999. `other ways`: the
  careless scribe reckoned in the eleven other ways that stand under `the careless scribe's F0` in `known_cases.json`
  (the twelfth serves F0 alone). `second program`: `analysis/r787_second_count.py`, which the critic wrote from the
  registration's text before opening the registered program. It was made shorter afterwards; in its first form it gave
  *q* 0.41 (0.24 to 0.58), OPEN as well.
- `at the edge`: real line ends, by luck, and for a scribe with *q* = 0.42 who cuts about as often as the real ones.
- `on the lines`: by how much less stands on the lines that end with an entry than on the others, in signs (the width of
  a sign of a word is 1); `of 100 sets as much`: how many of 200 made-up sets have as much as the real lines. This count
  tells an entry that was moved from an amount that was squeezed in. It does not tell *q* = 0 from *q* = 0.42.
- `whole sides`: the run called a side broken if a label had a bracket. VIR+[?] (people) and QA2+[?]+PU are names of
  whole signs: HT 7a, 12, 23a and 119 are whole. On HT 10a and 28b the break stands in the lines of the clay alone.
- `for a reader`: of the words that a line end cuts 14 are known from another tablet, of other words as long 16.5 would
  be. So nothing speaks for words that the editors joined over a line end.

## The made-up scribes

Each wrote the 101 sides of Haghia Triada 400 times. Rates are of 100 sets; F, W and the cuts are shares of the line ends.
`without the amounts, p < 0.01` is the second count, "whole" in the registration.

- `half of the hands`: the hands are drawn by lot, each with all its tablets.
- `a new line for each heading and total`: also behind a heading. `1, 2 and 10 always squeezed in`: amounts as narrow as
  that never begin a line. `amounts up to a sign wide`: also 3 to 5, 20 and 30.
- `an amount takes the piece before it along`: an amount that does not fit goes to the next line together with the word
  or sign before it, and nobody looks at the rest of the entry. Where an entry is one word and one amount this is the
  same as keeping it whole; the second count tells them apart.
- `a word is cut so that its end goes with the amount`: the extreme case of this. First pieces are cut at 28 of 100 line
  ends, more than all the cuts there are on the real tablets; the last condition of KEPT_WHOLE stops this case alone.
- `all signs equally wide`: the scribe's signs are, and we count with the widths that we measured.
- `a tenth of the amounts misread`: taken for something else, so that two entries look like one.
- If the name does not say otherwise, a scribe cuts half of what fits in part. With q = 0 that gives 21 cuts of 100 line
  ends, as many as the real tablets have, with q = 1/2 only 12: there 85 of 100 have to be cut, with q = 1/4 65. The last
  reader made three rows again with the known share of cuts (KEPT_WHOLE/OPEN/CARELESS of 100, 1,200 sets each): q = 1/4
  2/95/4; q = 1/2 83/17/0 (cutting half, as in the table: 87/13/0); half of the hands q = 0, half 1, cutting 85: 46/54/0.
  And one more careless habit (400 sets), signs for goods and amounts up to a sign wide squeezed in wherever they stand:
  0/47/53.
- With q = 1/2 and the known share of cuts the second count stays above 0.01 in 22 of 100 KEPT_WHOLE sets. The sentence
  then speaks of amounts alone, though whole entries were moved: it says what is shown, and does not deny more.

## The widths

How far the right edge moves from one sign to the next on one line, by the boxes that lineara.xyz has round the signs on
its photographs and drawings of Haghia Triada's tablets, the middle sign of a word being 1. Averages by kind alone: signs
of words 1,158 places, units 372, tens 199. Photographs and drawings differ by 0.05 to 0.14; the count takes a value
between the two.

## The real writers

- The four archives are whole tablets of the digital Linear B (linearb.xyz, not in the repository). A measure and its
  number belong to the amount before them; erasures count as text.
- `the tablets Ab of Pylos` are the one known case of PARTED. Their first line has the grain and then TA and DA, which
  stand behind the amount; our rule puts them into the next entry, so the line seems to end inside an entry. It is not a
  form that parts entries on purpose.
- `printed books`: lists of three entries or more, each of up to eight words and a number, in running text whose lines
  are nearly full. Fourteen books and articles, not in the repository.

## The reviewer's count

The last part of `known_cases.json` is not made by the program. A reviewer wrote the count anew from the text of the
registration, before opening the program, and held both against each other on tablets that do not exist; drew tablets in
the place of hands; and took other printed lists. Seen of Linear A: the lines of HT 13 and HT 104 again
(of five line ends in the list of HT 13 three end an entry, one parts a word from its number, one cuts a first word; of
three on HT 104 one ends an entry, two cut a first word), and that at four
line ends (HT 1, 10a, 92, 102) the clay either cuts the first number of the side or has another sign than our tokens;
which of the two was not looked at.

## How the design was made

1. A reader of R786 dealt the lengths of the lines anew. The judge of R786 showed that a scribe who only keeps words whole
   passes that in 25 of 25 sets, and asked for the careless scribe.
2. The author took the share of line ends that split no entry, saw that its level of chance hangs on what is cut, and came
   to F. A cut first word counts in F like a whole one; W stands in the label for this.
3. The reviewer changed, before any count on Linear A: hands are drawn, not tablets; PARTED; the second count; the
   sentences, which had called every surplus care; the answers to the sixty line ends in a file of their own; and two
   small faults (the longest line of a side was rounded to the nearest quarter of a sign, so that what stands on it did
   not always fit; where tokens and lines differ its width was wrong).
4. A last reader, also before any count, added to the words of the registration: J. Younger's list of all places where a
   line end parts a word, a word from its goods or its number, or a number (`hypenization.pdf` on Younger's page; it is
   not at hand, and not to be opened before the run); what the second count leaves out; what a wrong line end is; that
   the words are the editors'; the rates with the known share of cuts. The count itself did not change.

## The digital line ends

A program laid the boxes that lineara.xyz has round the signs on the drawings of 84 sides beside the digital text. At 221
of 224 line ends the next sign stands lower and further left; not at HT 10b line 2, HT 18 line 2 and HT 62+73 line 11. Six
places inside a line look like a line end that our text lacks (HT 29 twice, 23b, 31, 32, 120). Seven line ends are left
out because a ruled line stands there (HT 8b, 22, 45b, 86a, 106, 108, 117a).

## Beside the count that decides

The second count; tablets drawn in the place of hands; lines of one width for all sides, and as many lines as the side
has; all signs equally wide; without line ends beside a heading or before KU-RO, PO-TO-KU-RO and KI-RO; entries of two
pieces, of three or more, without those of one; without the last line end of each side; one side for each tablet;
without the ten sides with most line ends; sides without a break; without one hand (lowest and highest *q*); Zakros; all
other places; the line ends of each side.
