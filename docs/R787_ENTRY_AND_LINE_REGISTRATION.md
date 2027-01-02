# R787, registered: did the scribes of Haghia Triada keep an entry whole on its line?

**In short.** Did they take care that an entry (a word, a sign for the goods, an amount) stayed whole on its line, or
did the text run on to the edge of the clay? By luck alone many lines end where an entry ends: the edge falls most often
into the widest pieces, the words that begin the entries. So the real line ends are held against a made-up scribe who
writes the same tablets and looks no further than the next piece. The answer is a share, *q*: the lines end as if *q* of
the entries that no longer fitted had been moved whole. 0 is careless; Linear B's archives have 0.78 to 1, a printer who
breaks lists 0.01.

Registered on 2 January 2027, before anybody here had counted where lines of Linear A end inside entries.
**The one run is reported whatever comes out.** It is made not before 2027-01-02 18:00 UTC, once somebody who does not
count has held sixty line ends, drawn by lot, against the edition (`reports/r787/line_ends_to_check.tsv`; the answers
come in a copy, `line_ends_checked.tsv`). With more than three wrong (there the line ends at another sign, or nothing
decides) there is no run; up to three stay as they are. Any change is a new round.

## Who asked before

- **B. Montecchi** (*Contare a Haghia Triada*, 2019, 89), by eye: an entry of Linear A "è spesso diviso su due linee"
  (often split over two lines); in Linear B the scribes draw lines and try to give each entry one.
- **I. Schoep** (in *The Wor(l)ds of Linear A*, 2025, 148): a lay-out in which "entries would not be split over
  different lines" may be one of the developments behind the tablets of Linear B.
- **J. Younger** (home page, 2023, section 17): a *word* is seldom split; splits fall, it seems, between words, goods
  and numbers; a PDF there (not at hand) lists them all.
- Our R542 counted cuts. Nobody at hand has counted against chance (not at hand: J. Bennet 2008, H. Tomas 2011 to 2017).

## What has been seen already

- **HT 13, HT 104.** Of eight line ends in their lists four end an entry, one parts word and number, three cut a first
  word.
- **The cuts.** 21 of 100 line ends in the lists cut a word or a number (56 of 269; on sides without a break 22 of 79).
  With *q* = 1/2 at most 24 are cut, with a higher *q* fewer. So **as high as in Linear B it cannot be**; 0 or 1/2 is
  open.
- Montecchi's "spesso"; Younger's split words (HT 28b, 117a).
- Sizes: pieces, entries, widths, lines, line ends (221 of 224 agree with the boxes on lineara.xyz's drawings).
- All who worked here are runs of one AI system that knows many tablets from print.

## The count

1. **Text.** Tablets and bars in the corpus of 25 December 2026: its tokens (`words`) are laid beside the lines of the
   clay (`transcription`), sign by sign. A line end beside a sign that only one of them has is not used.
2. **A piece** is a token with a sign: a word, a sign for goods with what is joined to it, a single sign, read or not;
   a whole number with its fractions is one, the amount. Dividers, ruled lines and breaks are none. **An entry** is all
   after an amount, up to and with the next one; a heading goes with the entry below. A number behind a number goes on
   with it if it can (hundreds, tens, units, fractions), so one that runs over a line end is cut; else it is a new
   entry.
3. **The line ends that count** lie between the first and the last number of a side or cut one of them, not at a ruled
   line, with a legible sign on both sides: 269 line ends on 101 sides of 81 tablets at Haghia Triada, 46 at
   Zakros, 32 elsewhere.
4. **F.** At each of them one piece did not fit any more: the next line begins with it, or it is cut. F is the share of
   line ends at which it was the first piece of an entry; W is the share that split no entry.
5. **The careless scribe** writes the same pieces. One that does not fit begins the next line, or is cut (in half of the
   cases, if a sign of a word or a place of a number fits). A line holds as much as the longest of the side, give or
   take 15 of 100 (normal). Widths, from pictures of these tablets: a sign of a word 1 (inside 0.95), for goods 1.1, *n*
   units 0.4 + *n*/8, *n* tens 0.45 + 0.175*n*, hundreds 0.8, a fraction 0.65 behind a number, else 0.8. F0 is what this
   gives on average, each side weighing as much as its line ends.
6. ***q*.** A scribe who looks ahead also moves a whole entry that does not fit any more, but would on the longest line,
   in a share *q* of the cases. The estimate is the *q* whose F is the real one. *p*, for *q* = 0: how likely so many
   first pieces or more are, each line end with its side's chance. **The range** (95%): the hands drawn again 9,999
   times (seed 787), each with all its tablets; P. Militello (1989, after Younger) gives 57 of the 81 a hand, each other
   tablet is drawn by itself.

**Why F?** W falls when more is cut: by luck it is 0.34 to 0.58. F counts a cut first piece with the first pieces, so
cutting hardly moves it. **F0 is 0.57**: 0.56 to 0.58 whatever is cut and however the width of the lines is taken; 0.53
if every sign took the same room, against the pictures.

**The second count** leaves out the line ends where an amount did not fit. It shows care for the whole entry, not for
the amount alone.

**The label**, for Haghia Triada alone:
- **PARTED**: so few first pieces or fewer have a chance below 0.01. Else:
- **KEPT_WHOLE**: *p* < 0.01; the whole range of *q* lies above 1/4; W is above F0 (the W of a careless scribe who never
  cuts); at most 20 of 100 line ends cut the first piece of an entry.
- **CARELESS**: the whole range of *q* lies below 1/4. **OPEN**: else.

Why 1/4: the ranges of Linear B's archives begin at 0.40 or higher, the printer's ends at 0.07. The counts beside it
get no label.

## The known cases

*Made-up scribes* wrote the 101 sides 400 times each, with as many legible line ends. Of 100 sets ("whole": *p* < 0.01
in the second count):

| scribe | KEPT_WHOLE/OPEN/CARELESS | p < 0.01 | mean *q* | whole |
|---|---:|---:|---:|---:|
| q = 0, careless | 0/13/86 | 1 | 0.04 | <1 |
| q = 0.25 | 2/95/4 | 73 | 0.24 | 12 |
| q = 0.5 | 90/10/0 | 100 | 0.49 | 66 |
| half of the hands q = 0, half 1 | 53/47/0 | 100 | 0.49 | 66 |
| q = 0, headings on a new line, 1, 2, 10 squeezed in | 0/95/5 | 71 | 0.23 | 0 |
| q = 0, amounts up to a sign wide squeezed in | 38/63/0 | 100 | 0.39 | 5 |
| q = 0, an amount takes the piece before it along | 100/<1/0 | 100 | 0.78 | 0 |
| q = 0.5, a tenth of the amounts misread | 77/23/0 | 100 | 0.46 | 53 |
| q = 0.25, all signs equally wide | <1/77/23 | 31 | 0.15 | 14 |

PARTED comes in 2 of 100 sets at most (all signs equally wide: 11). The range holds the true *q* in 89 to 100, but
not with the three habits or other widths. Cutting as much as the real scribes, *q* = 0.5 has 83/17/0. *Real writers*:

| writer | line ends | F | F0 | *q* (95%) | label |
|---|---:|---:|---:|---:|---|
| Pylos | 1,030 | 0.83 | 0.35 | 1.00 (0.97 to 1.00) | KEPT_WHOLE |
| Knossos | 368 | 0.84 | 0.41 | 1.00 (0.93 to 1.00) | KEPT_WHOLE |
| Mycenae | 61 | 0.87 | 0.52 | 0.88 (0.49 to 1.00) | KEPT_WHOLE |
| Thebes | 55 | 0.76 | 0.40 | 0.78 (0.40 to 1.00) | KEPT_WHOLE |
| the tablets Ab of Pylos | 22 | 0.23 | 0.55 | 0.00 (0.00 to 0.00) | PARTED |
| printed books | 278 | 0.24 | 0.23 | 0.01 (0.00 to 0.07) | CARELESS |

At Haghia Triada's size each archive is KEPT_WHOLE in 100 of 100 cases, also with a tenth of the amounts misread; at
Zakros's size in 96 to 100.

## What will be written

**The record:** "At {W} of 100 line ends in the lists of Haghia Triada no entry (word, goods, amount) is split; a scribe
who looks no further than the next piece, and cuts as many, would have {W0}. That is as if {q} of 100 entries that no
longer fitted had been moved whole on purpose (95%: {low} to {high}); in Linear B's four archives {b}."
({W0}: F0 less the share of cut first pieces. PARTED: without the second sentence.) Then:

- KEPT_WHOLE: "So some care was taken to keep {what}, and line ends help to tell entries apart." {what}: "entries whole
  on their line" if the second count has *p* < 0.01, else "amounts beside what they count". Not: one entry to a line, or
  as in Linear B.
- CARELESS: "So the text mostly ran on to the edge of the clay; where a line ends hardly tells where an entry ends."
  Not: that they wrote without any plan.
- OPEN, *p* < 0.01: "So it is not luck ({p}), but it need not be care: small numbers squeezed in at the edge would do
  it." If the second count has *p* < 0.01 too: "So it is not luck ({p}) and not the small numbers alone: some care was
  taken, but how much stays open." Else: "Whether that is care or luck stays open."
- PARTED: "That is fewer than luck gives ({p}): either an entry is not what we take for one, or our level of chance is
  too high. Nothing is decided."

**The short paper**, only for a clear answer: "At Haghia Triada {clause}, as if {q} of 100 entries that overran were
moved whole (95%: {low} to {high}; Linear B {b}; R787)." {clause}: KEPT_WHOLE "some care was taken to keep {what}",
CARELESS "the lists mostly ran on to the edge of the clay", beside Montecchi's name.

## Limits

One place and 21 hands decide. One or two of 100 digital line ends may be wrong. Without a divider the editors say
whether a word runs on over a line end. On the printer's real lines the level of chance was right to one point of F (3.6
with other lists); a point is 0.03 of *q*, a doubt outside the range. Where signs are lost, entries look shorter than
they were. The tablets of Linear B are ruled and wider.

## The files

sha256 with line ends LF. The program refuses other files, a second or an early run, and one without the sixty answers.

| file | sha256 |
|---|---|
| `analysis/r787_entry_and_line.py` | `e41bc226b8f6e509e80e8bcb0c3a7b21c80e92f1f8c69dee517e3b4d412dda18` |
| `tests/test_r787_entry_and_line.py` | `60ae011c39b1c82f71de18150d3fa61fe6b0c24f5ba1b0e7ed74009a9cf1f055` |
| `reports/r787/known_cases.json` | `c280bd379f055c794d93841ad71b7d5bef188d2d5dd2888ebc4e1586b6b77808` |
| `reports/r787/line_ends_to_check.tsv` | `534420598fbfde7dd35490ef8e4e4ace8ed5c2cbc26e1cf61e845629f79e9913` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `reports/r772/hands.tsv` | `e09baf54c64af60818cdda28be4f5bd77447eaf2203e045a53cdf00ef772a115` |

**Expected** by the author, of 100: KEPT_WHOLE 20, OPEN 50, CARELESS 30. More: `reports/r787/README.md`.
