# Old lists and later texts: the trials of R769

What stands behind `analysis/r769_old_lists_and_later_texts.py`: does a count of consonants and vowels lead from a list
of words to a text of the same language a thousand years later? The question had been put for Linear A and Eteocretan;
no such count was made. `docs/REEVALUATION_2026_09.md`, section 65, tells the round. `trials.json` has the rates of six
runs of the trials and the sizes of what they had: no word of any list, no text, and nothing of Eteocretan but sizes.
`analysis/r769_old_lists_and_later_texts_results.txt` prints it.

## What is not here

`--local` makes the trials again, a run in three to five minutes. It reads two folders.

**`LINA_R769_LISTS`**, made for this round. In `old/` a line has a form, "word" or "name", and its sounds.

| File | What | Source | Terms |
|---|---|---|---|
| `nel.json` | the words of 107 languages, all living but Latin, as sounds; their families and branches | NorthEuraLex 0.9 (J. Dellert and others 2020) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `udhr_sounds.json`, `udhr_errors.json` | the Universal Declaration of Human Rights in 65 of them as sounds; how many sounds came out wrong in words not used for learning | the plain texts of the project "UDHR in XML" (efele.net/udhr), read with tables learned from the spelled words of NorthEuraLex | none stated |
| `old/*.tsv` | words and names of 13 older stages, and Latin words | the English Wiktionary, by its contributors, as kaikki.org had it on 27 December 2026 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `texts/gortyn.txt` | the law of Gortyn, columns I to III.37 | typed by eye from C. D. Buck, *Introduction to the Study of the Greek Dialects* (Boston 1910), 261–265, with his restorations | public domain |
| `texts/iliad.xml`, `texts/caesar.xml` | the *Iliad* (D. B. Monro and T. W. Allen) and Caesar's *Gallic War* (T. Rice Holmes) | Perseus Digital Library (Tufts University) | CC BY-SA 4.0 |
| `texts/lycian.json` | the eleven longest Lycian inscriptions, among others | H. C. Melchert's corpus of Lycian | none stated |

**`LINA_R765_LISTS`**, the trial lists of R765: Hebrew, Akkadian and Etruscan names of persons, names in Hittite texts,
Luwian forms as written, Lycian words. `reports/r765/README.md` gives their sources and terms. From the repository come
the lists of Linear B, of Luwian words and of Greek words cited from Homer (`reports/r761/`, `reports/r765/`).

None of it is committed. For some of the texts and lists no terms are stated; the others serve only as trials, and
no specialist has checked them.

**Eteocretan.** The sizes were counted by two programs, which print no letter and are not here, from the transcriptions
on R. A. Brown's *Eteocretan Language Pages* (under copyright; the address stands in `bibliography_complete.md`). How
long the 54 stretches without a gap are stands in the program, because every text of the trials is cut like them.

## How the older stages were chosen

By a rule, before the first outcome was seen: every living language of NorthEuraLex whose older stage, by Wiktionary's
own tree of ancestors, is attested 800 to 1,800 years ago, has a list at kaikki.org that could be fetched and gives at
least 64 words with a vowel. Some 60 candidates were looked up by the size of the file alone. 13 stages with 25 later
languages were left, and none was dropped afterwards. The years are rough: the time of the stage's main texts.

| Older stage | words, names | Later languages with a real text |
|---|---:|---|
| Old High German | 1,428, 531 | German |
| Old Dutch | 1,061, 55 | Dutch |
| Old Norse | 2,886, 346 | Icelandic, Norwegian, Danish, Swedish |
| Old Irish | 1,617, 68 | Irish |
| Old Church Slavonic | 3,250, 58 | Bulgarian |
| Old East Slavic | 595, 53 | Ukrainian, Belarusian |
| Old Armenian | 3,823, 323 | Armenian |
| Old French | 4,946, 172 | French |
| Old Georgian | 544, 23 | Georgian |
| Old Turkic | 171, 20 | Turkish, North Azerbaijani, Northern Uzbek, Kazakh, Tatar, Sakha |
| Old English; Prakrit; Old Japanese | 4,550, 164; 1,392, 72; 298, 16 | none |

Three stages and Russian and Bashkir count only where the later text is made of words of the dictionary. The collection
has no Declaration in Bashkir, the Japanese one cannot be read by its letters, and in English, Russian, Hindi and
Bengali more than 8 of 100 sounds come out wrong. (That line was drawn after a first count. A review let the four in:
the rates stay as low.) The rows with names have the five stages with 64 names or more that have a real text.

## What to know before using the numbers

- "Found" means: no text of an unrelated language lies nearer to the list. A stage weighs the same whatever the
  number of its later languages. The rates of single pairs are no facts about these languages; they hang on how letters
  are read as sounds. A second count with its own rules for the letters had other rates for single pairs and the same
  answer.
- The state "as messy as ours" is a guess: half of the names from another language, a tenth of the signs misread, 4 of
  100 letters of the text wrong and a tenth of it Greek. Every list and every text is spoiled alike.
- The lists of names are short. Where 382 are asked for and there are fewer, the whole list is taken, so that it is
  tried again and again beside other passages.
- The later side is one kind of text, a declaration of rights; the law of Gortyn is another, the *Iliad* a third.
- Of Old English and Latin only the first 45 MB of the file were taken; by their first letters they are a fair draw.
- In `reports/r765/archives.tsv` commas join the sites of a word. A word of two archives counts in both: Knossos has
  1,432 different words, Pylos 1,908. PTE is read *pe*, as in R761.
