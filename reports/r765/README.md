# Words of known languages, and the words of the accounts in Linear B (R765)

The tables behind `analysis/r765_what_sounds_can_tell.py`: can a count of consonants and vowels tell in which language
accounts are written? `docs/REEVALUATION_2026_09.md`, section 61, tells the round.

**Before you use them.** By this count nobody has held the words of Linear A, the 77 Cretan places on the tablets of
Knossos, the names of persons there that are not surely Greek, or the later names of Cretan places (R763) against the
Luwian, Hittite, Akkadian and Ugaritic words (section 61 tells of one side trial with other words; single words of
Linear A have been compared, in R317, R517 and R754). They are kept unseen for a better test. The program refuses the
places and the names; it reads no word of Linear A and would not know one.

| File | What it holds (in brackets: how many words count) | Where it comes from |
|---|---|---|
| `luwian_words.tsv` | 1,196 headwords (846) | Melchert 1993 |
| `hittite_words.tsv` | 1,134 headwords (821) | Sturtevant 1936 |
| `akkadian_words.tsv` | 2,895 nouns and adjectives of texts of the second millennium BC (1,105) | ORACC |
| `ugaritic_words.tsv` | 318 nouns, adjectives and numerals, with the vowels that scholars restore (239) | Wiktionary |
| `greek_words_cited_from_homer.tsv` | 6,615 words of alphabetic Greek for which the dictionary cites Homer (5,098) | Liddell, Scott and Jones |
| `living_languages.tsv` | the words of 107 languages, nouns and others; all but Latin are living | NorthEuraLex 0.9 |
| `archives.tsv` | 3,483 words that stand whole on tablets of Knossos, Pylos, Mycenae and Thebes | linearb.xyz |
| `local_trials.tsv` | the outcome of the trials that need other lists (below) | the program, with `--local` |
| `what_sounds_can_tell.json` | the numbers of the round | the program |

The words of the languages are spelled as a scribe of Linear B would write them; the head of each list gives the rules. A
word counts once, and of words of three signs or more that differ only in the last sign one counts.

## Credit and terms

The licences of this repository do not cover these lists. Each keeps the terms of its source.

- **Luwian.** H. C. Melchert, *Cuneiform Luvian Lexicon* (Lexica Anatolica 2, Chapel Hill 1993), online version of 2001.
  Copyright by the author, who writes there: "I hereby expressly give consent for it to be printed and further
  reproduced without charge. The work remains copyrighted and should be cited as such", and as 1993. Taken over are the
  headwords with short glosses.
- **Hittite.** E. H. Sturtevant, *A Hittite Glossary* (2nd edition, Philadelphia 1936); public domain.
- **Akkadian.** Glossaries of ORACC, the Open Richly Annotated Cuneiform Corpus (oracc.museum.upenn.edu): TCMA (Text
  Corpus of Middle Assyrian); The Amarna Letters, by J. Lauinger and T. Yoder on the transliterations of S. Izre'el;
  aemw/myamarna; the AEMW Ugarit Corpus; kish, rimanum, csik, obta and ckst. The files that ORACC offers for download
  say CC0, the pages of the projects [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). We follow the
  stricter one: this list is under CC BY-SA 3.0.
- **Ugaritic.** The Ugaritic entries of the English Wiktionary, by its contributors, as kaikki.org had them in December
  2026; [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and so is this list.
- **Greek.** H. G. Liddell, R. Scott and H. S. Jones, *A Greek-English Lexicon* (9th edition, 1940), in the text that H.
  Dik edited for Logeion (University of Chicago) on the digitization of the Perseus Digital Library (Tufts University);
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and so is this list.
- **Living languages.** NorthEuraLex 0.9 (J. Dellert and others 2020, github.com/lexibank/northeuralex),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **The accounts.** Made from the digital texts of linearb.xyz (commit 84e0b00), which names no licence. The table has
  the words alone and the archives in which they stand: no text, no tablet and no gloss.

What we have changed in all of them is the choice of the words and their spelling; the mistakes in this are ours. The
Hittite, Akkadian and Greek lists came to us through T. di Mino's collection kaphtor (github.com/plasma-ai/kaphtor,
commit e1da545), whose notice names the terms above.

## The lists that are not here

`--local` reads them from the folder that `LINA_R765_LISTS` names, and makes `local_trials.tsv`.

| List | Source | Terms |
|---|---|---|
| names of persons in Hittite texts, all languages of Anatolia mixed | M.-C. Trémouille, *Répertoire onomastique* (hethport.net) | none stated |
| Lycian, Etruscan, Hattic and Eblaite words and names, a part of the Hurrian words | Palaeolexicon, eDiAna, Kassian 2010 and ORACC, by way of a collection on huggingface.co (Nacryos) | not clear |
| Luwian words as the scribes wrote them | Melchert 1993 | as above |
| Hittite, Old Persian and Sumerian words from Wiktionary | kaikki.org | CC BY-SA 4.0 |
| Akkadian words, inflected forms and names of the first millennium BC; Hurrian and Urartian words; Sumerian words | ORACC (cams/gkab; dcclt, aemw and ecut; ePSD2) | CC BY-SA 3.0 or CC0 |
| Hebrew words and names | TBESH, STEPBible (Tyndale House, Cambridge) | CC BY 4.0 |
| the whole Greek dictionary | as above | CC BY-SA 4.0 |

Those that may be passed on are left out because they serve only as trials.

## What to know before using them

- `archives.tsv` does not mark a doubtful reading. Words that stand only beside a break, or erased, are left out. The two
  word tables in `data/external/zolden/` have them, unmarked: 986 of the 2,355 words that `lb2_lexicon.tsv` gives Knossos
  are of this kind.
- By eye, one of 200 words drawn from the four lists is a name (*Wiluša*); two are plural forms. The Luwian list has one
  more name of a town, *Pašūḫalta*. Many Luwian words have no known meaning, and some are loans from Hurrian.
- The Ugaritic dictionary is unfinished. It has too many words that begin with an aleph, and only every second one of
  these is taken.
- The Greek words are old ones, chosen by the dictionary's citations of Homer, because the tablets are so much older than
  most of its words.
- The languages of NorthEuraLex are those of northern Eurasia; 26 of the 70 that are not Indo-European are Uralic.
- No specialist has checked the lists.
