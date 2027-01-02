# Was Linear A's *d* an *l*? (R789)

What stands behind `analysis/r789_d_beside_r.py`. M. Lejeune (1958) took the signs that Linear B reads with *d* for
those of a Minoan *l*. In most languages *l* and *r* avoid each other in neighbouring syllables, *d* and *r* do not. So
the program counts how often signs with *d* stand beside signs with *r* in Linear A, and beside signs with *t*, and the
same in lists of known languages with *d* or *l* in that series. `docs/REEVALUATION_2026_09.md`, section 79, tells the
round.

| File | What it holds | Where it comes from |
|---|---|---|
| `d_beside_r.json` | Linear A: the two pairs, by themselves and by chance, in all words, in parts, without any one word or sign; Linear B's own *d*; the rates of the known lists | the program |
| `known_cases.json` | the same count for 663 lists in known languages; no word of a list | the program, with `--known-case` |

## `known_cases.json`

A row for each list: `set`, `kind`, `family`, and then for each sound that was put into the series of *d* (the head of
the program says how the others are written):

- `whole`: how often *d* stands beside *r*, and by chance; how often *d* beside *t*, and by chance; in the whole list.
- `cut` (first set alone, and only if the list gives enough words): ten lists of Linear A's size were drawn from it.
  How many of the ten are like *l* by the line (below 0.6 of chance, p below 0.01), how many have no *l* by it (0.8 or
  more), how many pass by both numbers (*d* beside *r* 0.8 or more, *d* beside *t* 0.7 or less), how many are at least
  as high as Linear A; then the middle value of each pair, as a multiple of chance.
- "no stop before r or l": without the words in which a *p*, *t*, *k* or the like stands right before *r* or *l*.

## The lists

They stand in one local file that is not in the repository, since some lists name real people and some have no clear
licence; `LINA_R789_SOUNDS` names it (sha256 0e20853e4087e8088fe879fe63fb7ff903851250707087ac20d7d62140f182a4). For
every list it has the different words, one letter for a sound: a e i o u; P W T D K M N S J Z Q R; L for *l*; H for the
*th* of *thin* and G for that of *this*; X for a lateral that is no plain *l*; a hyphen for *h* and a stop in the
throat. (R770's lists could not serve: in them *l* is written as *r* already.)

| Set | Lists | Source |
|---|---|---|
| 1 | words of 41 languages | *World Loanword Database* (R782) |
| 1 | names of places of 57 countries, of persons of 17, surnames of 30 languages | GeoNames, Wikidata, Wikipedia (R770), read letter by letter with R770's tables |
| 1 | words of 13 languages | Wiktionary by way of kaikki.org: the twelve of R770, and Chichewa |
| 1 | 25 lists of old languages, with Greek words and names | the sources of R765 and R770; for Greek the Wiktionary entries of R782 |
| 1 | 16 languages with a *th*, for that sound alone | NorthEuraLex 0.9 |
| 2 | words of 107 languages | NorthEuraLex 0.9, read by the checker in another way |
| 2 | the words of 357 versions of the Universal Declaration of Human Rights in Latin letters | "UDHR in XML" (efele.net/udhr) |

`reports/r770/README.md` and `reports/r782/README.md` have the terms, `data/provenance/corpus_sources.tsv` the
addresses and hashes.

## What to know before using the numbers

- The lines (0.6, 0.8, p 0.01) were written before the count on Linear A, by a reader who had tried them on 83
  languages of NorthEuraLex; the first set is made of lists that this reader did not have. Seven words of Linear A with
  a *d* beside an *r*, such as KI-DA-RO, were known from print.
- "Both numbers" was thought of after the count, by a checker who found the single line weaker on lists of their own.
- The author's own program had 93 and 78 lists in the place of our 94 and 79: no *l* by the line in 85 of 100 with *d*
  and 4 with *l* (here 84 and 5), both numbers in 56 and 0.5 (here 55 and 1). The checker's gave for the second set 49
  and 1 by both numbers (here 45 and 3): it writes an *l* before another consonant, as Linear B writes a stop, where
  ours leaves it out, as Linear B leaves out *r* and *l*; and it drops the *i* of a diphthong.
- A list is mostly modern, and a country is not a language. In names of Bantu languages *l* and *r* are often one
  sound.
- Only five lists with a *th* are large enough to be cut.
- The texts of the Declaration have few words; they count only if each pair is expected ten times or more.
- No specialist has checked the lists or the spelling.
