# Two arguments on the Phaistos Disk, tried on known languages (R774)

What stands behind the registered test `analysis/r774_phaistos_disk.py`: what are two published arguments worth, by
which B. Davis finds support that the Phaistos Disk is in Linear A's language?
`docs/R774_PHAISTOS_DISK_REGISTRATION.md` has the question, the rules and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `disk.tsv` | the text of the Disk in A. Evans's numbers; which signs look like signs of Linear A, after B. Davis and Y. Duhoux; the 45 values that Davis finds | the works named below |
| `languages.tsv` | the 57 known languages: half, source of the text, lists of names, family | made for this round, before any text or list was opened |
| `known_cases.json` | what the counts give for half A of the languages, for Linear B and for Linear A's own words: rates and values, no word of a text or a list | the program, with `--known-case` |
| `phaistos_disk.json` | the one run, on half B and on the Disk (28 December 2026) | the program, with `--registered` |
| `after_the_run.json` | on which readings of Linear A the Disk's own value rests, and what it is worth with and without them, counted after the run | `analysis/r774_after_the_run.py` |
| `readings_in_print.tsv` | the 17 pairs of the look-alikes that occur, with their inscriptions and what the edition, J. Younger and SigLA have there (after the run) | GORILA I, III, IV and V; the works named below |

## `disk.tsv`

Rows of the kind `word`: the 61 words from the rim inwards, A1 to A31 and B1 to B30. Rows of the kind `sign`, one for
each of the 45 signs:

- `shape`: the value of the sign of Linear A that it looks like (Davis 2026, table 1); `year`: in Davis's list since
  2018 or since 2026.
- `kept`: the value with which the search of 2026 begins (table 5). Signs 12 and 38 have been exchanged, 25 has a new
  value, 45 has been set free (note 13).
- `found`: the value in the end (table 49).
- `duhoux`: nine of the eleven look-alikes of Y. Duhoux (1983, 34, note 2); the two others, 24 and 43, have no number of
  today's lists there.

The text was held against Davis's tables 50 and 51: with the values under `found` it gives the 115 pairs printed
there.

## `known_cases.json`

Every rate (`reach`) is "of 100 texts", each language with the same weight; `95%` is its middle 95% if the languages
are drawn again; `lowest` is the lowest value of a single text.

- `lists`: the sizes of Linear A's list and of J. Younger's. `languages`: of 100 pieces of each running text of half
  A, how many are like the Disk by shape (under 5 a language gives no texts); whether its list of names is long
  enough.
- `bar`: the first table of the registration. How many texts have a value of 2 or more, and of 2.2 or more, against
  names in their own language, in another of its family and in other families; also if they are read backwards, dealt
  anew, or given wrong values. `labels`: the two labels as they come on half A, the first for each of these ways.
- `occurring`: of 100 pairs, how many occur with the right values, without any fit.
- `texts`: the second table, one row for each kind of texts: the value of 2018; how many pairs occur after changes
  like Davis's and the best fit, all of them and those outside the look-alikes that keep a value; letters as near to
  the list's as the Disk's are by Davis (0.21 or less); five words or more like words of the list; how many of the
  fitted values are right.
- `same language`: the measures of single texts made like the Disk in the language of the list. The run holds the
  Disk's values against them, in the unit of `yardstick`: mean and standard deviation of texts in other languages on
  the same kind of list. `means`: the means of all measures. `worth`: the third table; `times` against other languages
  with right values, `times, nothing` against those whose values mean nothing.
- `by steps`: all pairs of texts made like the Disk after Davis's steps of 2026, imitated by rule.
- `off`: by how many partners in all the look-alikes of the texts differ from those of the Disk, which have a hundred.
  `in the middle`: at which rank pieces of running texts lie among texts made like them. `missed`: how good the search
  is.

## Sources and their terms

| What | Source | Terms |
|---|---|---|
| look-alikes, values, the published solution | B. Davis, "Syllabotactic investigation into the text on the Phaistos Disk", *Annual of the British School at Athens*, First View (2 December 2026), doi 10.1017/S0068245426100446 | CC BY-NC-ND 4.0; facts are cited, nothing is copied |
| look-alikes of 1983 | Y. Duhoux, "Les langues du linéaire A et du disque de Phaestos", *Minos* 18 (1983), 33–68 | facts cited |
| the text of the Disk | the usual transcription in A. Evans's numbers (*Scripta Minoa* I, 1909), held against Davis's | public domain |
| names of persons and of places, running texts | the local lists of R770: `reports/r770/README.md` names the sources and their terms | not in the repository |
| running texts of fourteen languages | the Universal Declaration of Human Rights in the plain texts of the project "UDHR in XML" (efele.net/udhr) | none stated in the files; not in the repository |
| tablets of Knossos and Pylos | linearb.xyz, by way of R770's lists | names no licence; not in the repository, only our counts stand here |
| Greek words for which the dictionary cites Homer | `reports/r765/` | as there |
| Linear A | `data/corpus_2026_12_25/`; beside it J. Younger's two pages of texts in their last state (2023), captures of the Wayback Machine | as there; the captures are not in the repository |

The program finds the files that are not in the repository by three variables: `LINA_R770_LISTS` (the folder with
`persons.json`, `places.json`, `mixtures.json` and `tablets.json`), `LINA_R774_DECLARATION` (the folder with
`udhr_txt.zip`) and `LINA_R736_INPUTS` (the folder with `younger_pages/`). Without them it says what is missing and
counts nothing. Their hashes stand in the registration.

## What to know before using the numbers

- One of the registered tests, `test_the_steps_of_2026`, draws forty words in the order of a Python set, which changes with
  every start, and holds two searches against each other that are both short. In one of 200 such draws the cruder one
  found one pair more (counted on 29 December 2026), and then the test fails. Its file is fixed by the registration and
  stays as it is; start it again. The program, its results and the longer searches of the run are not touched by it.
- A known text is a piece of one document, the Declaration, in a modern language, written as Linear B would write it.
  The lists are names from one country. Neither is Linear A.
- "Values that mean nothing" are the values of the Disk's own look-alikes, given to signs of a known text.
- Texts of one language are pieces of the same document; so the languages count, not the texts.
- By the luck of the draw a rate of 50 of 100 moves by about 3 for 300 texts. The brackets are the luck of the choice
  of languages.
- Small rules of the program: words of one sign are left out; if a text has too few words of one length, the next shorter
  ones stand in. The signs that play the look-alikes make as many pairs with each other as on the Disk, four more or
  less, each stands in one, and with right values each occurs in the list. In texts made like the Disk they have about
  as many partners in the list as the Disk's values have in Linear A's. Lists of names are half persons and half places
  where both are there; if one length is lacking, other names fill it up.
- No specialist has checked the table of the Disk or the spelling.
