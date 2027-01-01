# Do the sounds that Linear B gives the signs hold inside Linear A? (R775)

What stands behind the registered test `analysis/r775_sounds_inside.py`: do signs that share a consonant, or a vowel,
in Linear B behave alike in the words of Linear A? `docs/R775_SOUNDS_INSIDE_REGISTRATION.md` has the question, who
asked it before, the count and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `languages.tsv` | the 99 known languages beside Linear B: which set, what kind of list, its source, the family | made for this round, before the second set was counted |
| `known_cases.json` | what the count gives for lists in known languages: rates, by language too; no word of a list | the program, with `--known-case` |
| `sounds_inside.json` | the one registered run on Linear A, 1 January 2027, 02:40 UTC | the program, with `--registered` |
| `test_as_registered.txt` | the test of this round as it was registered | commit eef4964 |

The run had been announced for 30 December 2026, not before 08:00 UTC. It was made two days later, since the allowance
of the AI system that does the work had run out; no file had changed. The registered test expected a run in 2026 and
failed for that reason alone. So `tests/test_r775_sounds_inside.py` differs from the registered file in two places (the
year, and where it looks for its own registered text), and `tests/test_registered_files.py` holds it to that.

## `known_cases.json`

Every row is a kind of list with its sounds in some state ("a tenth of the signs wrong"). Its rates are "of 100 lists",
every language with the same weight. The first set, on which everything was tried, is Linear B with the 22 languages of
set 1 ("as they are"); the second, counted when the count was fixed, the 77 of set 2 ("second set", and the whole part
`second`). "Like Linear A" are lists of twelve languages of the first set, drawn so that every sign is about as
frequent as in Linear A.

- `languages`, `lists`: how many. `vowels`, `consonants`: how often each label comes, with the middle 95% if the
  languages are drawn again; `p`: how many lists have a p below 0.001, 0.01, 0.05, 0.2 and 0.5. `both`: the nine
  outcomes, a row for each label of the vowels, a column for each of the consonants. `each`: HOLD in every language,
  for the vowels and for the consonants.
- Rows that end in "with five vowels | counted as three" hold the vowels as they are and the same with *e* taken as *i*
  and *o* as *u*; those that end in "shuffled among all | among similarly common signs" hold the count and the stricter
  shuffle.
- The parts: `values` (right sounds, and a part of them wrong), `nothing` (sounds by frequency alone, 45 of them),
  `spoiled`, `families`, `texts`, `ways`, `sizes`, `causes`, `signs`, `second`; and, added when the second set had been
  counted: `three` (a language with three vowels), `fifty` (sounds by frequency alone, 50 of them, as many as the count
  shuffles), `nonsense` (words made by lot from the frequencies of Linear A's signs), `without` (lists with right
  sounds and a HOLD: how many lose it without the signs with one sound) and `facts` (lists that share two things that
  are known of Linear A). In `without` stand how many of 100 such lists lose their HOLD and how many are NOT_SEEN then,
  in `facts` how many of 100 have both. The program says at each part how it is made.

Of Linear A the known cases have its sizes alone: how many words of each length, how often each sign occurs.

## Sources and their terms

| What | Source | Terms |
|---|---|---|
| names of persons and of places, words of dictionaries, ancient words | the local lists of R770: `reports/r770/README.md` names the sources and their terms (Wikidata, GeoNames, Wikipedia, NorthEuraLex, Wiktionary, ORACC and others) | not in the repository, since some name real people and some have no clear licence |
| the names of 22 languages as sounds, for the part `ways` | made for this round from the same sources | not in the repository, for the same reason |
| running texts of 28 languages | the Universal Declaration of Human Rights in the plain texts of the project "UDHR in XML" (efele.net/udhr), as in R774 | none stated in the files; not in the repository |
| Linear B | R765's archives (`reports/r765/`), R761's lists (`reports/r761/`), the tablets of linearb.xyz | as there; linearb.xyz names no licence, only our counts stand here |
| Linear A | `data/corpus_2026_12_25/`; for one count beside it J. Younger's two pages of texts in their last state (2023), captures of the Wayback Machine | as there; the captures are not in the repository |
| doubtful readings | J. Younger's marks, collected by Zolden (`data/external/zolden/underdots.tsv`), with the eleven of R767 | as there |

The program finds the files that are not in the repository by five variables: `LINA_R770_LISTS` (the folder with
`persons.json`, `places.json`, `dictionary.json`, `ancient.json` and `mixtures.json`), `LINA_R774_DECLARATION` (the
folder with `udhr_txt.zip`), `LINA_LINEARB_JS` (`LinearBInscriptions.js` of linearb.xyz, with `lexicon.js` beside it),
`LINA_R775_SOUNDS` (the names as sounds) and, for the run alone, `LINA_R736_INPUTS` (the folder with `younger_pages/`).
Without them it says what is missing and makes nothing. The hashes of the two pages stand in the registration.

## What to know before using the numbers

- A known list is made of names from one country, or of the words of a dictionary, in a language that is mostly modern,
  written as Linear B would write it. None is Linear A.
- "Right" means that each sign has the sound with which the list was written; "wrong" that similarly common signs have
  exchanged theirs two by two, so that a wrong sign has another consonant and another vowel.
- The languages count, not the lists: lists of one language are drawn from the same words. The brackets are the luck of
  the choice of languages; by the luck of the draw alone a rate of 50 of 100 moves by 2 or 3 for 1,500 lists.
- 999 shuffles stand behind each p here, 9,999 behind the p of the run.
- No specialist has checked the lists or the spelling.
