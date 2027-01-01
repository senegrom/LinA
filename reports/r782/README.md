# Can loanwords tell who lent them? (R782)

What stands behind `analysis/r782_loanwords_and_lenders.py`. The question was whether the words that Greek took over from
the older languages of the Aegean have the make of Linear A's words. Before such a count is made it has to find the
lender where it is known. It does not, often enough; so it was not made. `docs/REEVALUATION_2026_09.md`, section 77,
tells the round.

**Before you use this.** Nobody has held the words of Linear A, or the 77 Cretan places on the tablets of Knossos
(`reports/r761/`), against the pre-Greek or the inherited words of Greek by this count. They are kept unseen for a
better test. The program reads no word of Linear A; it has the number and the lengths of its words from R761.

| File | What it holds | Where it comes from |
|---|---|---|
| `known_cases.json` | what the count gives where the lender is known: rates and places; no word of a list | the program, with `--local` |
| `lenders.tsv` | the twenty lenders: how the World Loanword Database calls them, which list of words and which lists of names stand for them, and whether the rules were chosen on them ("first") or tried on them once ("kept"); and eleven languages whose names stand among those of the others | made for this round |

## `known_cases.json`

*Found* means: among the best five of a hundred languages that are related to neither side. The rules are A, B and D of
the program's head.

- `words`, `names`, `names among words`: a row for each pair, "recipient from lender". In the place of Linear A stands a
  list of the lender's words, or of names in its language held against names or against words of the other languages.
  `loans` and `languages`: how many loans count, and among how many languages the lender has its place. For each rule,
  "as it is" and with "a tenth wrong" (signs that make up a tenth of the text exchange their sounds, R761): in per cent
  of 30 lists drawn from the same words, how often the lender is the first, among the best five, among the best ten of a
  hundred.
- Only under `words`. `nearer`: how many of 100 lists of unrelated languages lie nearer to the loans than to the
  recipient's own words by R761's distance; by all four tables, by the vowels, by the consonants. `same branch`,
  `another branch`: how many relatives of the lender there are, and how often they are found, by A, B and D. `half of
  the loans`: how often one half of the loans itself is found, if it stands for the lender's list and the other half for
  the loans (three divisions; only with 120 loans or more).
- `no lender`: of each recipient's own words a third was called loans, drawn by their vowels alone, three times. `e and
  o`: their share of the vowels in these false loans and in the rest, in per cent. For each rule and for three groups of
  languages (*e* and *o* in 15% or less, in 25% or less, in 13 to 23% of their vowels): how many were found, of how many.
- `greek`: how many words count, and the share of *e* and *o*, for the lists drawn from Wiktionary; how many of 100 lists
  of 98 languages that are not Indo-European lie nearer to the pre-Greek nouns than to the inherited ones; and for lists
  of old languages in the place of Linear A their middle place in a hundred, and how often they are found, as the source
  of the pre-Greek nouns, of the Latin words and of the Semitic words of Greek.
- `akkadian`: the same for the words that Akkadian has from Sumerian.

`analysis/r782_loanwords_and_lenders_results.txt` puts the table of section 77 before them.

## Sources and their terms

| What | Source | Terms |
|---|---|---|
| words of 41 languages, how surely each is borrowed, and from which language | M. Haspelmath and U. Tadmor (eds), *World Loanword Database* (2009, wold.clld.org), in the edition of github.com/lexibank/wold | CC BY 4.0; not in the repository (`LINA_R782_WOLD`: the folder with `forms.csv`, `borrowings.csv`, `languages.csv` and `parameters.csv`) |
| words of 107 languages | NorthEuraLex 0.9 (J. Dellert and others 2020, github.com/lexibank/northeuralex) | CC BY 4.0; not in the repository (`LINA_NORTHEURALEX`) |
| Greek words, and what is said of their origin | the Ancient Greek entries of the English Wiktionary, by its contributors, as kaikki.org had them on 30 October 2026 | CC BY-SA 4.0; not in the repository (`LINA_R782_GREEK`: the file) |
| Akkadian words, the same | the Akkadian entries of the English Wiktionary, as kaikki.org had them in December 2026 | CC BY-SA 4.0; not in the repository (`LINA_R782_AKKADIAN`: the file) |
| names of persons and places; words and names of old languages | the local lists of R770: `reports/r770/README.md` names the sources and their terms (Wikipedia, Wikidata, GeoNames, ORACC and others) | not in the repository, since some name real people and some have no clear licence (`LINA_R770_LISTS`) |
| Ugaritic words | `reports/r765/` | as there |

The hashes stand in `data/provenance/corpus_sources.tsv`. The files come from others; read them with `python -I`. Lists
drawn from the first four could go into the repository with this credit and, for Wiktionary, under the same licence. They
are left out because only their counts matter here.

**How a Greek word was judged.** A noun or a name, no variant, not marked as medieval, and not formed inside Greek by
what the entry says. *Pre-Greek*: the entry names the pre-Greek substrate as a source and no other foreign language.
*Inherited*: from Proto-Indo-European or Proto-Hellenic, and "pre-Greek" is not mentioned. *Latin*, *Semitic*: all foreign
sources that it names are of this kind. Most of the pre-Greek judgements go back to R. S. P. Beekes, *Etymological
Dictionary of Greek* (2010), at second hand. Of a hundred entries of each kind drawn by lot and read by eye some 85 of the
pre-Greek and 92 of the inherited are what they should be.

## What to know before using the numbers

- No word stands on both sides: the lender's list leaves out the words for the things that the recipient has borrowed
  from it (and so do the lists of the other languages), and every list leaves out what is written, but for the last sign,
  like a loan or like one of the recipient's own words.
- Rule B was chosen among 63 variants on the pairs of the ten lenders marked "first". The variants, their numbers and the
  other trials of the design are not in the repository. After the trial one more was tried: to take away what a language
  scores with the loans of other lenders. It brought names to about half of the cases and did not help words.
- By names the rate hangs on who else is in the list. Without the eleven languages of `lenders.tsv` that lend nothing A
  finds about 50 of 100 lenders and B 45, with them 28 and 38. (A trial with fewer draws; not in `known_cases.json`.) No
  more than 1,500 names of a language are used.
- Old lists for the pre-Greek nouns: Akkadian words stand first by B whatever is done. Latin words stand twelfth, but
  third to seventh if the inherited words that are written like a pre-Greek one are left out of Greek's own words (a
  trial, not in `known_cases.json`).
- A second program, with a plainer reading of the Greek lists and nothing but the vowels, found 91 of 100 languages that
  are not Indo-European nearer to the pre-Greek words; here it is 81.
- The other languages are nearly all living ones. Old lists are nearer to old loans than these are, whoever lent them.
- The languages of NorthEuraLex are those of northern Eurasia; WOLD adds 33 from all over the world.
- WOLD's loans are mostly younger than the pre-Greek words can be, and were not chosen by their sounds.
- By the luck of the draw a rate moves by a few points. The choice of the lenders matters much more: in the design the
  rate by words lay between 42 and 72 of 100 when the lenders were drawn again.
- No specialist has checked the lists, the spelling or the judgements on the Greek words.
