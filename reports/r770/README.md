# Beginnings and ends of words in known languages (R770)

What stands behind the registered test `analysis/r770_beginnings_and_ends.py`: do Linear A's words begin with fewer
different signs than they end with? ("Fewer different signs" is short for less variety.)
`docs/R770_BEGINNINGS_AND_ENDS_REGISTRATION.md` has the question, the rule and the sentences for every outcome.

| File | What it holds | Where it comes from |
|---|---|---|
| `known_cases.json` | one row for each list of names, of words or of a text in a known language | the program, with `--known-case` |
| `known_cases.txt` | the same in words: the tables of the registration, then every list | the same |
| `beginnings_and_ends.json` | the one run on Linear A, 27 December 2026 | the program, with `--registered` |
| `after_the_run.json` | what the value hangs on, counted after the run | `analysis/r770_after_the_run.py` |
| `two_ends_of_known_lists.json` | the two ends of the known lists apart, held against Linear A's (after the run) | the same, with `--local` |

Of Linear A the known cases have only the number of its words by length, since the lists are drawn as long as its own, and two
numbers that were known before (under `foreseen`). The report of the run in words stands in
`analysis/r770_beginnings_and_ends_results.txt`.

## The rows of `known_cases.json`

They stand in parts: `persons`, `places`, `mixtures`, `texts`, `dictionary`, `ancient`.

- `list`, `kind`: the language, or the country, and what its list holds. `mixed`: three quarters names (persons and
  places half and half, where both are there) and a quarter words of a text; `misread`: the same with a tenth of the
  signs exchanged for others.
- `class`: with prefixes (about as many as suffixes or more); suffixing; little affixation (little or no inflection;
  such a language can still form words with prefixes, as Tagalog does); ancient; Linear B. `wals` is M. Dryer's class
  behind it (P2 strongly and P1 weakly prefixing, P0 about as many of both, S1 weakly and S2 strongly suffixing, L little
  affixation), or P, S, L for a country whose languages are of one side. `family`: as in WALS.
- `seen`: whether the list had been looked at before the lines of the test were drawn. `double`: a country that is left
  out of the means, because the surnames of its language stand there too.
- `whole`: the list as it is. `draws`: how many lists as long as Linear A's were drawn from it, or 0 if it has fewer
  than 40 different words of three signs or of four.
- `words`: how many words count in a draw (three signs or more; mean of the draws, like all that follows). `E`: the
  variety of the last signs less that of the first, in bits; `low` and `high`: 5 and 95 of 100 draws; `without`: E
  without the words that begin with a plain vowel. `vowels`: of 100 words of a draw (two signs or more), how many begin
  with a plain vowel.
- `FEW_BEGINNINGS`, `VOWELS_FIRST`, `FEW_ENDS`: of 100 draws, how many get this label; the others are `OPEN`.
- `front`, `end`: words of four signs or more that are another word of the draw and one sign, at the front or at the
  end. `as many at the front`: of 100 draws, how many have as many at the front as at the end or more, and five
  together. `front above chance`: how many have more than chance gives (the signs dealt anew place by place, p below
  0.01). `one sign in two thirds`: in how many of the draws with 5 to 8 at the front one sign makes two thirds of them.
- `each`: the draws one by one (E in thousandths), for the kinds of which the sentences speak.

`made_up`: the same count after a made-up prefix a-, or a- and i-, was put before a part of the words in the lists of
names from suffixing languages; under "as many vowels as Linear A" those draws alone in which 18 to 32 of 100 words
begin with a plain vowel (in Linear A 25 do). `foreseen`: what two numbers foretell that were known of Linear A before
(a like measure of R692, and the share of words that begin with a plain vowel). `interval`: how often the middle 95% of
E, if the words are drawn again, hold the mean of a list.

## The lists, and their terms

The lists are not in the repository: some name real people, some have no clear licence, and all can be had from their
sources. The program reads them from the folder that `LINA_R770_LISTS` names. What stands here are our counts.

| Lists | Source | Terms |
|---|---|---|
| the classes of the languages | M. S. Dryer, "Prefixing vs. Suffixing in Inflectional Morphology", chapter 26 of the *World Atlas of Language Structures Online* (M. S. Dryer and M. Haspelmath, eds., 2013), github.com/cldf-datasets/wals | CC BY 4.0 |
| persons by country | Wikidata: people by citizenship, the last word of the English label, at most 6,000 a country; by the public service QLever of the University of Freiburg | CC0 |
| surnames by language | titles in the English Wikipedia's categories "X-language surnames", by its contributors | CC BY-SA 4.0 |
| places | GeoNames (geonames.org): populated places with names of one word | CC BY 4.0 |
| words of texts | the Universal Declaration of Human Rights, in the plain texts of the project "UDHR in XML" (efele.net/udhr) | none stated in the files |
| words of dictionaries | NorthEuraLex 0.9 (J. Dellert and others 2020, github.com/lexibank/northeuralex) | CC BY 4.0 |
| words of dictionaries of twelve languages, nine of them with prefixes; names in Yoruba, Hausa and Navajo; names in Old Persian | the English Wiktionary, by its contributors, by way of kaikki.org | CC BY-SA 4.0 |
| Akkadian, Sumerian, Hurrian and Urartian | ORACC (oracc.museum.upenn.edu) | CC BY-SA 3.0 or CC0 |
| Hebrew | TBESH, STEPBible (Tyndale House, Cambridge) | CC BY 4.0 |
| Hittite words | E. H. Sturtevant, *A Hittite Glossary* (1936) | public domain |
| Luwian words | H. C. Melchert, *Cuneiform Luvian Lexicon* (1993) | free with this credit |
| names in Hittite texts | M.-C. Trémouille, *Répertoire onomastique* (hethport.net) | none stated |
| Lycian, Etruscan, Hattic, a part of the Hurrian words | Palaeolexicon, eDiAna and A. Kassian (2010), by way of a collection on huggingface.co (Nacryos) | not clear |
| Linear B | R761's lists (`reports/r761/`), R765's archives (`reports/r765/`), Zolden's lists of names by their place (`data/external/zolden/`), the tablets of linearb.xyz | as there; linearb.xyz names no licence |

The modern lists were fetched for this round on 27 December 2026, but for NorthEuraLex (R748) and the Declaration (R769).
The ancient ones are those of R765 (`reports/r765/README.md`). The licences:
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
[CC0](https://creativecommons.org/publicdomain/zero/1.0/).

**How a list was made.** One table of letters for all languages turns a name or a word into the sounds that Linear B can
tell apart (*b*, *p*, *f* are one, *g*, *k* and *x* too, *l* is *r*; accents, tones and *h* are not written); a few
letters are read otherwise where the alphabet does so. Then R748's rules write it as Linear B would: a stop before a
consonant takes the vowel of the next syllable, *r*, *l*, *n*, *m*, *s* before a consonant and every final consonant are
left out. Words of one sign and of more than eight do not count. Names of persons and places are drawn as often as they
occur in the source; a draw has each word once.

**Which languages.** Dryer's class was looked up first, and the choice was written down before the lists were counted:
every Declaration in Latin letters and every language of NorthEuraLex with a class of its own; Wiktionary for languages
with prefixes and for three with little affixation; countries where most people speak languages of one side; every
language with a class and 250 surnames or more in Wikipedia's categories. None was left out for its outcome. Left out for
other reasons: the places of Finland and Thailand (too large a file), the persons of some thirty more countries (the
service stopped answering after 17, and the surnames took their place), and lists with too few words (`draws` 0).

## What to know before using the numbers

- A country is not a language. Its names were given the class of the languages that most of its people speak.
- Persons with prefixes come by country from Wikidata (and Basque ones from Wikipedia), suffixing ones from Wikipedia's
  categories of surnames; so the side goes with the source. The lists of places have one source.
- Short lists give the same draw again and again: the Lycian names, for one, are 208 words that count.
- The classes speak of the endings and prefixes of verbs and nouns, not of names.
- By the luck of the draw a rate of 50 of 100 draws moves by 5. The brackets in the tables are the luck of the choice of
  languages, which is much larger.
- No specialist has checked the lists or the spelling.
