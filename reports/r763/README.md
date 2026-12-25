# Old names of places by region (R763)

The tables behind `analysis/r763_places_by_region.py`: are the Cretan places on the tablets of Knossos nearer to the
later names of Crete than to those of the mainland of Greece? `docs/REEVALUATION_2026_09.md`, section 60, tells the
round. No word of Linear A is in these tables or was held against them.

| File | What it holds | Where it comes from |
|---|---|---|
| `lists_by_region.tsv` | the 2,552 names that count, one for each place, in thirteen regions, with their spelling in Linear B, their number in Pleiades and, where they are known, coordinates and the form in Greek letters | Pleiades, by `analysis/r763_lists_by_region.py` |
| `taken_out.tsv` | 1,463 names that a speaker of Greek or Latin would have understood | the same |
| `regions.tsv` | the outlines of the regions, and the eight groups in which they are counted | drawn for this round |
| `elements.tsv` | the 151 groups of Greek and Latin elements by which a name is taken out | made for this round |
| `pairs.tsv` | 52 names known from tablets and from later writing | made for this round |
| `places_of_pylos.tsv` | which of the 122 places on the tablets of Pylos are plainly Greek | a reviewer's eye |
| `languages.tsv` | how far words of 106 languages lie from the eight groups | NorthEuraLex 0.9 |
| `places_by_region.json` | the numbers of the round | `analysis/r763_places_by_region.py` |
| `later_names_in_the_words.json` | could a count find later names of Cretan places among the words of an archive? (on Linear B) | `analysis/r763_later_names_in_the_words.py` |

## Credit and terms

- Names, numbers, kinds of place, coordinates and Greek forms are from **Pleiades, a gazetteer of past places**
  (pleiades.stoa.org), as it stood on 25 December 2026, under the licence
  [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). It grew out of the *Barrington Atlas of the Greek and Roman
  World* (R. J. A. Talbert, ed., Princeton 2000). The page pleiades.stoa.org/places/(number) of a place names those who
  worked on it. We have changed it: one name is chosen for each place, written in small Latin letters without accents,
  and spelled as a scribe of Linear B would. The choice and its mistakes are ours.
- The distances in `languages.tsv` are made from the word lists of NorthEuraLex 0.9 (J. Dellert and others, CC BY 4.0),
  which are not here.
- The rest is ours, under the terms that the README of the repository gives for our texts and notes.

## What to know before using them

- The names, their spelling and their regions, and `elements.tsv`, were fixed before any two lists were compared. The
  coordinates, the Greek forms and `taken_out.tsv` were added later, for the questions of a review.
- The filter lets Greek names through, and more of them on the mainland: by the reviewer's eye 36% of a sample of the
  names there are plainly Greek, 24% of those in Crete.
- *ae* and *oe* of Latin forms are read as two vowels in some 20 names (*plataea*, *chaeronea*).
- Places without coordinates come in for seven of the thirteen regions only, those that have a map of their own in the
  Atlas. 140 of the 143 Cretan names go back to one compiler of the Atlas.
- No specialist has checked the choice of the names, the elements, the pairs or the marks.
