# Known lists in the place of the vessels and of the accounts (R766)

What stands behind `analysis/r766_one_language_or_several.py`: can a count of consonants and vowels tell whether the
inscriptions on vessels are in the language of the accounts? `docs/REEVALUATION_2026_09.md`, section 62, tells the round.
No word of Linear A is in these files. The program holds none against another list.

| File | What it holds | Where it comes from |
|---|---|---|
| `local_trials.tsv` | the outcome of the trials that need lists which are not in the repository; its head explains the columns | the program, with `--local` |
| `one_language_or_several.json` | the numbers of the round | the program |

The words themselves come from `reports/r765/` (Akkadian, Hittite, Luwian, Greek, the living languages, the archives of
Linear B) and `reports/r761/` (names and places on the tablets of Knossos). `reports/r765/README.md` gives the credit and
the terms of each list.

## The lists that are not here

`--local` reads them from the folder that `LINA_R765_LISTS` names. They are the trial lists of R765, spelled as a scribe
of Linear B would write them.

| In the table | Source | Terms |
|---|---|---|
| names in Hittite texts, all languages of Anatolia mixed | M.-C. Trémouille, *Répertoire onomastique* (hethport.net) | none stated |
| Hattic | the list of A. Kassian (2010), by way of a collection on huggingface.co (Nacryos, ancient-scripts-datasets) | not clear |
| Hurrian (Palaeolexicon); Lycian, Etruscan and Eblaite | Palaeolexicon, eDiAna and ORACC, by way of the same collection | not clear |
| Akkadian of scholars and as inflected, Akkadian names of persons | ORACC, cams/gkab (texts of the first millennium BC) | CC BY-SA 3.0 or CC0 |
| Sumerian (ePSD2) | the electronic *Pennsylvania Sumerian Dictionary*, at ORACC | CC BY-SA 3.0 or CC0 |
| Hurrian (ORACC), Urartian | ORACC, dcclt, aemw and ecut | CC BY-SA 3.0 or CC0 |
| Sumerian (Wiktionary), Hittite (Wiktionary), Old Persian | the English Wiktionary, by way of kaikki.org | CC BY-SA 4.0 |
| Hebrew words and names | TBESH, STEPBible (Tyndale House, Cambridge) | CC BY 4.0 |

## What to know before using the table

- The Akkadian and the Hittite archive are made up of words and names from different lists. The words are those of texts
  of the second millennium BC and of a glossary of 1936; the Akkadian names are of the first millennium.
- Some lists are short. Hattic has 145 words that count, Hurrian 129 and 179, Sumerian in Wiktionary 295. 64 words drawn
  from such a list are nearly the same ones each time, so that the 400 trials of a row try one list again and again.
  Another list of the same language can come out otherwise, as the two of Hurrian do.
- A list of short words lies nearer by that alone. Where a row says "in Hattic's lengths", the words were drawn as long
  as those that Hattic allows; only such rows may be compared with Hattic.
- The rows of the chains are means over few languages: "one ancient language" over five (number 2 as low in 5% of the
  chains for Akkadian and in 92% for Lycian), "two languages of one land" over three pairs, a foreign language over 42
  pairs of 12 languages with five lands. Where a part of the words are names of the land (90 to 33%), 31 pairs are left,
  since the list of Etruscan names is too short to be divided. The rates by pair are far apart there: at 80% number 2 is
  as low in 9% of all chains, but in 56 and 62% for Hurrian beside Akkadian and Hebrew accounts and in none for 17 pairs.
- By the luck of the draw a rate of 50 of 100 moves by 2 or 3, if the trials are taken for independent.
- No specialist has checked the lists.
