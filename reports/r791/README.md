# Does the rare *i* and *u* before a vowel speak against a language? (R791)

What stands behind `analysis/r791_rare_i_and_u.py`. In Linear A's words signs with *i* or *u* hardly ever stand before
another vowel (TI-JA, TI-A, KU-WA). Could that speak against a language that was proposed for Linear A? A rule was
tried on known languages alone, and it cannot be told. **No old language but Greek was counted,** so that the others
are still unseen for a better test. `docs/REEVALUATION_2026_09.md`, section 82, tells the round.

| File | What it holds | Where it comes from |
|---|---|---|
| `rare_i_and_u.json` | Linear A in three readings; the Greek of Linear B and of Homer; *rja*, *tja*, *nwa* by one sign or by two; what comes of the known lists | the program |
| `known_cases.json` | six numbers for each known list, no word of a list; the choice of a habit | the program, with `--known-case` |

## What is counted

A *place* is a sign with a consonant and *i* or *u* that has a sign of known sound behind it. It is a *hit* if that
sign is a plain vowel, or begins with *j* (after *i*) or *w* (after *u*), and has another vowel: TI-JA, TI-A and KU-WA
are hits, TI-I and TI-WA are not. Every different word counts once, of words that differ in the last sign alone what
they share (R775). Each list is brought to Linear A's lengths of words (541 words). The readings:

- `as written`: every sign has the sound that it has in Linear B, RA₂ that of RA.
- `worst case`: every sign that can hide such a sequence does. RA₂ (for *rja*), TA₂, PA₃, PU₂ and every sign with *z*
  are one place and one hit of *i*; every sign with *q*, NWA, \*82 and \*86 of *u*.
- `finer`: *i* only after consonants that have few such signs in Linear A (not after *r*, *p*, *k*, *d*), *u* not after
  *k*. TA₂, NWA, \*82 and \*86 count, the signs with *z* and *q* only by their own vowel.
- `written out`, for known lists: as written, but *tja* as *ti-ja* and *kwa* as *ku-wa*. A list's own share is this
  one. A list that stands in Linear A's place is read as Linear A is: written out for `as written`, else the same
  reading.

## `known_cases.json`

For each language and list: hits and places written out, in the worst case, by the finer reading. Lists with fewer than
40 places by the finer reading are left out. Nobody knows how a scribe of Linear A would have written a known language,
so each list is there in four ways:

- `as Linear B's scribes wrote`: a stop before a consonant takes the next vowel; *v* is written as *w*;
- `v as w`: a consonant before another one is left out;
- `v a consonant`: the same, but *v* is a consonant of its own (*p*);
- `no h`: the same, and an *h* between two vowels does not part them.

`spelled otherwise` has the words of NorthEuraLex in five ways: as in the third of these; with a fixed *i*, or *u*,
behind a stop or an *s* before another consonant; with an *i* behind a last consonant too; and with *tja* as *ta*,
*nwa* as *na*.

`the choice of the habit`: the habit was picked because Linear A is odd in it. So each known list, cut to Linear A's
size, stood in Linear A's place, and of 17 habits (what follows a sign, by its vowel) the one was taken in which the
list is oddest. The three numbers: how many of 100 true languages are struck out by a line that was made to strike out
one; how many by the line for our habit alone, among lists with 3.5 to 7 hits of 100; and how many languages have such
a list.

## `rare_i_and_u.json`

- `linear_a`: hits and places of *i*, hits and places of *u*.
- `if ...`: hits and places of both together, if other signs hide such a sequence too: the signs without a known sound
  (`without a known sound, the commonest` says how many places they have, and how many the commonest of them), RA₂, TA₂
  and NWA alone, or the signs with *e* (a thought of Packard 1974, 115: signs for *e* and *o* may once have had a *j*
  or *w*).
- `linear_b`: hits of 100 places.
- `by one sign, by two`: how often *rja*, *tja* and *nwa* are written by RA₂, TA₂, NWA, and how often by two signs
  (RI-JA, RI-A and so on); then how often chance gives Linear A as many by one (Fisher's exact test). Only these three
  are counted, since for no others do both scripts have a sign, as far as we know.
- `away from the end`: hits and places as written where the next sign is not the last of its word.
- `known`, for each way: under `worst case` and `as written` for a line of 30 to 70 hits of 100 places how many
  languages have a list at the line or above, ancient Greek among them, and how many of 100 true languages it strikes
  out: counted in these languages; for a list that lies just at the line; on average over all lists at the line or
  above. The last two come from a straight line through all pairs of lists of one language, in log odds, and from how
  far the pairs lie from it. `finer, words and names at 30`: how many of 100 are struck out, among how many languages
  whose words and names both reach 30, and which are.
- `spelled otherwise`: how many of 100 true languages are struck out at 30 as written, if the scribe in Linear A's
  place writes so.

## The lists

They stand in one local file that is not in the repository, since some lists name real people and some have no clear
licence; `LINA_R791_LISTS` names it (sha256 b7095fbfe2eb774dfe120c27ccec458f636722e53adff211eca2fb2f8f59a659). For each
way, language and list it has the different words as signs: *ta~* stands for *tja*, *na^* for *nwa*, *a'* for a vowel
that an *h* or a stop in the throat parts from the one before. A list has 200 to 6,000 words of two to eight signs.
(The Greek lists are in the repository: `reports/r765/` has the words of the accounts and those cited from Homer,
`reports/r761/` the names and places.)

| Lists | Source |
|---|---|
| nouns, and other words, of 105 languages | NorthEuraLex 0.9 |
| words of 40 languages | *World Loanword Database* (R782) |
| words of a text in 44 languages | "UDHR in XML" (efele.net/udhr), the Universal Declaration of Human Rights |
| names of persons of 14 languages, surnames of 21, places of 34 | Wikidata, Wikipedia, GeoNames (R770) |
| words of 8 languages, names of 3 | Wiktionary by way of kaikki.org (R770) |

(So by the first way of writing; by the others a few are missing, which would be too short.) The first two are read
from their sounds, the others from their letters. There twenty languages have rules by hand, since many letters are no
sounds: Hungarian *gy*, *ly*, *ty* are one consonant each, Dutch and German *ie* is one long vowel, Spanish *gue* has
no *u*. Left out of them are Irish, English and French, the places whose names follow French rules, and Basque
surnames. `data/provenance/corpus_sources.tsv` has the addresses, terms and hashes.

## What to know before using the numbers

- The file holds two old languages too, Latin and Old High German. The program passes over them.
- The worst case is not the worst that could be: with the signs without a known sound, or with the signs for *e*, the
  share would be higher still (`if ...`).
- Signs may be misread (R790). That is not in this count; in trials before it, it made the errors larger.
- A line that strikes out none of 14 languages can still be wrong in one of five. So the two estimates from all pairs
  of lists stand beside the bare count.
- Languages weigh alike, whatever their family; most of them are of northern Eurasia, and names are often borrowed.
- An independent review counted Linear A from a description alone, then made lists of its own from the same sources,
  and came to the same answer. The last three of the four ways and the rules for twenty languages are its work.
- No specialist has checked the lists or the spelling.
