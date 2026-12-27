# R770, registered: do Linear A's words begin with fewer different signs than they end with?

Registered on 27 December 2026, before anybody who worked on it had computed the value that decides. The commit that
brings this file fixes the design, the program (`analysis/r770_beginnings_and_ends.py`), its known cases and its test.
A change after it is a new round.

## The question

Linear A has pairs of words like PA-RA-NE and A-PA-RA-NE, or TA-NA-TE and A-TA-NA-TE. They are a well-known argument
about its language: Y. Duhoux and B. Davis take them as evidence of prefixes, above all of a prefix A-. We know of
nobody who had tried this on languages whose prefixes and endings are known. The round has two parts.

- **A, the pairs, no test.** How often do known languages, those with prefixes and those that prefer endings, give as
  many such pairs in a list as long as ours? The numbers for Linear A were known beforehand (6 and 4, below), so that
  nothing can be registered about them. The program counts them once more on the corpus of 25 December 2026, without a
  label.
- **B, the registered test.** In lists of names such pairs tell little, but another count tells more. Where many words
  share a few prefixes, words begin with fewer different signs than they end with; where many share a few endings, it
  is the other way round. Which is it in Linear A?

## Who asked before

- Y. Duhoux ("Une analyse linguistique du linéaire A", 1978, 110–111 and 126; not at hand, cited after Davis and after
  Anastasiadou) and B. Davis (*Minoan Stone Vessels with Linear A Inscriptions*, 2014, 165–167, not at hand; "Recent
  Linguistics-Based Advances", in *The Wor(l)ds of Linear A*, 2025, 45–48). Davis lists pairs with one sign added
  (PA-RA-NE, SI-KI-RA, TA-NA-TE and KI-DA-RO with A-, DA-MA-TE with I-), with one sign exchanged (A-DI-KI-TE-TE and
  JA-DI-KI-TE-TE) and with several signs at one end or at both, and stresses prefixes of several syllables. Davis
  finds prefixes and suffixes "in approximately equal abundance", which is "not consistent with it being either
  Indo-European or Afroasiatic" (48). On such pairs no known language is tried in the pages at hand. Davis's book of
  2026 (*The Undeciphered Aegean Scripts*, chapter 4, 171–204; only the contents and the introduction were at hand)
  looks for affixes by the frequencies of the signs, after D. W. Packard (1974), "tested on Linear B" (10): of all
  that is named here this is nearest to part B.
- M. Anastasiadou (same volume, 35–42) names L. Godart (1976, 43–44) and M. Valério (2007, 9) for the prefix A- as
  well, adds four roundels (clay discs) whose words all begin with A-, and advises caution.
- C. Tsirkas (*Auditing the Unread*, 2026) finds affixes beyond chance, "surviving null testing", but their "direction
  is *not* measurable". Zolden (2026) finds more pairs than chance gives as well (as this project's documents report
  it; the text was not at hand).
- In this project: R510 (undetermined), R523 (A- not shown to be a prefix), R627 (no affix passes, by a test that R723
  found to be without power on Linear B), R692 and R706 (is the first or the last sign easier to guess?) and R705
  (underpowered). None of them had a language with prefixes as a known case.
- H. Hammarström (SIGTYP 2021, 81–89) measured the beginnings and ends of words in New Testaments in 1,030 languages.
  For 73 of 100 of the 306 languages that M. Dryer has classified too, both see the same side, prefixes or suffixes.
  That is running text of a whole book: no names, no short lists and no pairs.
- The classes of the known languages are M. Dryer's: chapter 26 of the *World Atlas of Language Structures* (WALS),
  "Prefixing vs. Suffixing in Inflectional Morphology".

## What has been seen already

The value of the test, E below, has been computed by nobody who worked on this round, and we know of nobody who has
published it. No table of first or of last signs was made for it. But much is known that lies near it, so that the
choice of the question is not blind:

- *The pairs.* A count of 23 December 2026 on 612 undamaged words: of 189 words of four signs or more 6 are another
  word and one sign at the front (A-SI-KI-RA, A-PA-RA-NE, A-TA-NA-TE, A-SA-SA-RA-ME, I-DA-MA-TE, JA-SA-SA-RA-ME), 4
  are one with a sign at the end (RU-MA-TA-SE, DA-KU-SE-NE-TI, RI-RU-MA-TI, A-RA-TU-ME).
- *Pairs in earlier rounds.* R705, with stems of two signs or more on the uncorrected corpus: 88 at the front, 120 at
  the end; A, I and SI are the signs added at the front most often. R523: A- stands before an attested word in 9 of 72
  cases, other frequent first signs in 59 of 364; on the corrected corpus 7 of 70 against 26 of 364, and 4 of 44
  against 2 of 146 if three signs are left. R627's test of the prefix A- on words held back: 32 of 99, p 0.07.
  Tsirkas: words of three signs alike but for the first 25, but for the last 25, and 51 pairs of unequal length with
  the same end (32, 35 and 81 with the texts that are no accounts).
- *A like measure.* On the corrected corpus the first sign is easier to guess from the second than the last from the
  one before it, by 0.13 bits (R692). In the words of the entries alone, on the uncorrected corpus, it was the last,
  by 0.05 bits (R706).
- *Old tables.* On the uncorrected corpus 212 of 932 words begin with A, I or JA, and 135 end in JA, NA or RE (R627;
  the author of the design had set these two numbers side by side before the count and its lines were chosen). They
  come from a public table with the number of words for 46 first and 54 last signs
  (`reports/r627/affix_productivity.tsv`), from which a like value for that corpus could be worked out; R432 and R461
  print parts of such tables. Nobody who worked on this round has worked it out. R523 prints the commonest first signs
  of that corpus (read by the author of the design and by the lead, see the end). Of 594 words 146 begin with the sign
  of a plain vowel (R640, R757). Davis prints how often A stands first (2014, 263–264; not opened). On 26 December
  2026 a table was made of how often each consonant and each vowel stands in the first and in the inner signs of the
  words of the accounts, without the last signs; the lead has seen it (R767's registration tells of it), the others
  who worked on this round have not.

*What these numbers foretell.* R692's measure goes along with E: over 159 known lists of names and mixtures the rank
correlation is 0.86. Among their draws 182 are like Linear A in this measure (0.08 to 0.18) and in the share of words
that begin with a plain vowel (18 to 32%; Linear A has 25%). Their E lies between +0.01 and +0.72 in 80 of 100 cases;
of those from languages with prefixes (13 lists) 50 of 100 get the label FEW_BEGINNINGS, of the suffixing (6) and the
ancient ones (2) none. VOWELS_FIRST comes in one list alone (names in Hausa, which has little affixation), FEW_ENDS in
none. So a value above zero is to be expected, FEW_ENDS is not, VOWELS_FIRST hardly, and OPEN is the likeliest answer.

All who worked on this round are runs of one AI system, which knows words of Linear A from print; none has listed or
counted them by their first or last signs for this. For the design only numbers of words were counted: those of the
next section.

## The data

Linear A is the corpus of 25 December 2026, texts of every kind, read by the rules of R761 and R767: no broken word,
none beside a break, none with an unread sign or a sign for a vessel, a spice or wine, not the words of account
(KU-RO, PO-TO-KU-RO, KI-RO, SA-RA₂), no group of more than ten signs; words that the editors doubt count. A special
sign counts like the plain one (RA₂ as RA, PA₃ as PA, AU as A). A word counts once, however often it stands. Unlike
R767 every word counts and not one of each front, since here the last sign matters. That leaves 575 words, 423 of them
of three signs or more. **The test takes the 387 of these whose first and last sign have a known sound.** Of the 387,
274 stand in the accounts, 190 at Haghia Triada and 197 only elsewhere; 319 are left on clear readings alone.

## The count and the label

The variety of the signs in one place of the words is their entropy in bits, −Σ p log₂ p, where p is the share of each
sign. If sixteen signs are equally frequent, it is 4; if eight are, 3. So one bit more means: as varied as if twice as
many signs were in use, all equally often. ("Fewer different signs" is short for less variety: a place can have more
different signs and still less variety, if a few of them stand in most words.) Then

    E = variety of the last signs − variety of the first signs

| label | when |
|---|---|
| FEW_BEGINNINGS | E is +0.50 or more with all these words, and also without those that begin with a plain vowel |
| VOWELS_FIRST | E is +0.50 or more with all these words, but not without those that begin with a plain vowel |
| FEW_ENDS | E is −0.50 or less with all these words |
| OPEN | everything else |

There is no other line. The lines hold for the numbers as they are, not rounded (a value is taken to nine decimals, so
that one exactly on a line is on it); a number near a line is printed with as many decimals as it needs. At +0.50 the
last signs are as varied as if 1.4 times as many were in use as at the beginning.

*The count without the words in a plain vowel* keeps two findings apart. One sign stands for all words that begin with
the same vowel, whatever the vowel is there for. In suffixing languages E therefore rises with the share of such words
(rank correlation 0.47 over 57 lists of names, the review's count), and about a quarter of Linear A's words begin so.
If the value stays over the line without them, few beginnings are a trait of the whole list: FEW_BEGINNINGS. If only
the words that begin with a plain vowel carry it over the line, the label is VOWELS_FIRST. That is what the prefixes
proposed in print, A- and I-, would give, if there are enough of them, since this count takes away the very words that
would have them. To call it open would hide it, and so it has a label of its own. But anything else that lets many
words begin with a vowel would give it too.

*The sounds* matter for three things only: which special signs count as plain ones, which signs are plain vowels, and
which words are left out because a sign at one end has no known sound.

Printed beside it, without weight and without a label: the middle 95% of E if the words are drawn again (they held the
mean of a list in 94 of 100 trials); the accounts alone, Haghia Triada, the other places; clear readings alone, by the
marks of doubt that R758 placed; every sign, also those without a known sound; each family of words once, where two
words belong together if they are alike but for one sign at the beginning or at the end, and the words of a family
share one vote; the pairs of part A; where E stands among the known lists, whatever comes out. Last, when the value is
there, the two tables of first and of last signs, so that a reader can judge.

## The known cases

They stand in `reports/r770/known_cases.json` and, in words, in `known_cases.txt` beside it; the program makes them
with `--known-case` from lists that are not in the repository (`reports/r770/README.md` says where they come from and
what their terms are). "With prefixes" are languages that by Dryer have about as many prefixes as suffixes or more,
"suffixing" those that prefer suffixes, "little affixation" those with little or no inflection, which can still form
words with prefixes, as Tagalog does. The languages were chosen by rules written down before their lists were counted:
every text and every dictionary at hand whose language has a class, countries where one side rules, and every language
with a class and 250 surnames or more in Wikipedia's categories. All lists are written as Linear B would write them
and drawn 100 times (the mixtures 50 times) as long as Linear A's list, with as many words of each length, or as long
as there are words.

Of 100 lists; in brackets the middle 95% if the languages are drawn again. "Every family once" gives each family of
languages the same weight, for the label before it. "As many at the front": as many pairs with the sign at the front
as at the end or more, and five pairs at least.

| lists as long as Linear A's | languages (families) | E (without plain vowels) | FEW_BEGINNINGS | every family once | VOWELS_FIRST | every family once | FEW_ENDS | pairs, front : end | as many at the front |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **modern lists** | | | | | | | | | |
| names of persons, with prefixes | 13 (3) | +0.58 (+0.55) | 55 (29–81) | 22 | 8 (0–23) | 3 | 1 (0–2) | 6.0 : 4.8 | 53 (32–72) |
| names of persons, suffixing | 28 (7) | −1.10 (−1.05) | 0 | 0 | 0 | 0 | 66 (49–82) | 6.9 : 6.3 | 49 (33–66) |
| names of places, with prefixes | 29 (8) | +0.51 (+0.56) | 44 (27–60) | 22 | 0 (0–1) | 0 | 0 (0–1) | 5.1 : 6.6 | 36 (24–48) |
| names of places, suffixing | 24 (8) | −0.42 (−0.33) | 0 | 0 | 0 (0–1) | 1 | 40 (21–59) | 5.5 : 5.6 | 46 (35–58) |
| names of places, little affixation | 6 (3) | +0.21 (+0.26) | 33 (0–66) | 17 | 0 | 0 | 17 (0–50) | 6.8 : 11.4 | 19 (0–53) |
| three quarters names, a quarter of a text, with prefixes | 19 (6) | +0.36 (+0.36) | 33 (15–52) | 23 | 5 (0–16) | 1 | 1 (0–1) | 6.0 : 6.5 | 52 (35–68) |
| three quarters names, a quarter of a text, suffixing | 20 (7) | −0.39 (−0.33) | 0 | 0 | 0 | 0 | 39 (21–57) | 4.1 : 8.2 | 21 (12–30) |
| three quarters names, a quarter of a text, little affixation | 4 (2) | +0.37 (+0.43) | 24 (0–63) | 16 | 4 (0–12) | 3 | 0 | 5.2 : 12.4 | 6 (2–14) |
| the same, a tenth of the signs misread, with prefixes | 19 (6) | +0.31 (+0.32) | 27 (10–45) | 21 | 5 (0–16) | 1 | 0 (0–1) | 3.8 : 4.1 | 41 (29–53) |
| the same, a tenth of the signs misread, suffixing | 20 (7) | −0.35 (−0.28) | 0 | 0 | 0 | 0 | 29 (14–46) | 2.9 : 4.9 | 25 (17–34) |
| the same, a tenth of the signs misread, little affixation | 4 (2) | +0.30 (+0.37) | 12 (0–36) | 8 | 12 (0–38) | 8 | 0 | 3.5 : 7.9 | 12 (6–16) |
| words of a text, with prefixes | 29 (13) | +0.31 (+0.25) | 25 (10–42) | 18 | 13 (2–25) | 5 | 10 (0–24) | 17.5 : 13.5 | 50 (33–68) |
| words of a text, suffixing | 57 (25) | −0.36 (−0.34) | 0 | 0 | 2 (0–6) | 3 | 35 (23–47) | 5.8 : 25.7 | 1 (0–1) |
| words of a text, little affixation | 22 (6) | +0.05 (+0.11) | 21 (5–38) | 36 | 0 | 0 | 9 (0–23) | 7.4 : 13.9 | 15 (3–31) |
| words of a dictionary, with prefixes | 13 (8) | +0.99 (+0.36) | 35 (12–60) | 19 | 32 (11–57) | 29 | 0 | 6.7 : 17.0 | 23 (7–43) |
| words of a dictionary, suffixing | 72 (14) | −0.79 (−0.77) | 0 | 0 | 1 (0–4) | 0 | 61 (50–72) | 11.7 : 9.6 | 57 (47–68) |
| words of a dictionary, little affixation | 3 (3) | +0.56 (+0.15) | 8 (0–21) | 8 | 27 (0–79) | 27 | 1 (0–3) | 5.2 : 6.5 | 36 (13–80) |
| **ancient lists** | | | | | | | | | |
| Akkadian names of persons |  | +0.31 (+0.43) | 0 |  | 0 |  | 0 | 1.7 : 8.0 | 0 |
| Hebrew names of persons |  | +0.19 (−0.25) | 0 |  | 0 |  | 0 | 13.7 : 18.8 | 16 |
| Hebrew names of places |  | +0.17 (+0.07) | 0 |  | 0 |  | 0 | 2.0 : 7.0 | 0 |
| names in Hittite texts |  | −0.15 (0.00) | 0 |  | 0 |  | 0 | 2.9 : 6.8 | 3 |
| Etruscan names |  | −0.34 (−0.25) | 0 |  | 0 |  | 0 | 0.0 : 1.0 | 0 |
| Lycian names |  | +0.44 (+0.35) | 0 |  | 0 |  | 0 | 2.0 : 4.0 | 0 |
| Old Persian names |  | −0.18 (−0.52) | 0 |  | 0 |  | 0 | 3.0 : 9.7 | 0 |
| Urartian words |  | −0.26 (−0.57) | 0 |  | 0 |  | 0 | 3.0 : 7.0 | 0 |
| Sumerian words |  | +0.20 (+0.41) | 0 |  | 0 |  | 0 | 7.5 : 7.9 | 55 |
| Akkadian words of letters and accounts |  | −1.77 (−1.63) | 0 |  | 0 |  | 100 | 11.9 : 5.8 | 93 |
| Hebrew words |  | +0.61 (+0.55) | 68 |  | 23 |  | 0 | 8.6 : 14.8 | 12 |
| Hittite words |  | +0.18 (+0.36) | 0 |  | 0 |  | 0 | 6.5 : 23.2 | 0 |
| Luwian words |  | −0.09 (−0.04) | 0 |  | 0 |  | 0 | 10.4 : 17.3 | 4 |
| Lycian words |  | +0.03 (−0.03) | 0 |  | 0 |  | 0 | 5.0 : 19.0 | 0 |
| Linear B, names of persons, Knossos |  | −0.82 (−1.06) | 0 |  | 0 |  | 100 | 2.4 : 0.4 | 5 |
| Linear B, names of persons, Pylos |  | −0.66 (−1.04) | 0 |  | 0 |  | 100 | 0.0 : 2.4 | 0 |
| Linear B, whole tablets of Knossos |  | −0.51 (−0.80) | 0 |  | 0 |  | 57 | 2.3 : 9.7 | 0 |
| Linear B, whole tablets of Pylos |  | −0.25 (−0.49) | 0 |  | 0 |  | 0 | 2.2 : 14.2 | 0 |

The mixtures ("three quarters names") stand for our guess at what Linear A's words are: names of persons and of places
and a quarter of other words. Lists of Linear B are read by the same rules as Linear A.

Where the lists lie by their value, of 100, for names of persons; names of places; three quarters names; the same with
a tenth misread (for little affixation there is no list of persons):

| E | suffixing: as high or higher | with prefixes: as low or lower | little affixation: as high or higher |
|---:|---:|---:|---:|
| −0.50 | 34; 60; 61; 71 | 1; 0; 1; 0 | 83; 100; 100 |
| −0.25 | 16; 41; 32; 35 | 7; 4; 9; 8 | 66; 100; 98 |
| 0.00 | 7; 21; 13; 11 | 8; 16; 16; 18 | 58; 81; 80 |
| +0.25 | 0; 8; 0; 0 | 15; 33; 37; 40 | 49; 59; 48 |
| +0.50 | 0; 0; 0; 0 | 37; 56; 62; 68 | 33; 28; 25 |

**How the lines were drawn.** That of +0.50 stands where about 1 of 100 of the lists of names from suffixing languages
that had been looked at lay above it; that of −0.50 is its mirror. Looked at before were 16 lists of persons, 50 of
places and the texts of half of the families. Tried once afterwards: 29 lists of surnames, nine of places, the other
texts, all dictionaries and the ancient lists. There FEW_BEGINNINGS came in 41 of 100 lists of places with prefixes,
in 22 of texts and 35 of dictionaries with prefixes, in none of the surnames (28 suffixing languages and Basque) and
in fewer than 1 of 100 texts and dictionaries of suffixing languages. VOWELS_FIRST came in 11 of texts and 32 of
dictionaries with prefixes, in 8 and 1 of the suffixing ones, and in none of the surnames, of the nine lists of places
and of the ancient names. The count without plain vowels was added by the reviewer when all lists had been seen, and
is tried on no fresh one.

**Weak spots.**

- *Prefixes that are plain vowels are hard to see.* They can bring VOWELS_FIRST, never FEW_BEGINNINGS. If a- is put
  before 10, 20, 30 or 40% of the words in the lists of names from suffixing languages, VOWELS_FIRST comes in 3, 18,
  51 and 68 of 100 lists of persons and in 14, 37, 71 and 97 of places, FEW_BEGINNINGS in none, and FEW_ENDS less and
  less. The names of Ghana, where Akan has such prefixes, have +0.94 with all words and −0.08 without those in a
  vowel, and get VOWELS_FIRST in every draw. But of 100 of their words 42 begin with a vowel, of Linear A's 25. Where
  as many begin so as in Linear A (18 to 32 of 100), a- before 10 or 20% of the words gives the label in 4 and 10 of
  100 draws only, a- and i- in 4 and 1. So OPEN does not speak against a prefix A-.
- *What else gives VOWELS_FIRST.* Of the lists of names and mixtures from suffixing languages in which 18 to 32 of 100
  words begin with a plain vowel, as in Linear A (25 lists), fewer than 1 of 100 draws get it, and none
  FEW_BEGINNINGS. Of those with prefixes (15 lists) it is fewer than 1 and 32. A text in Axininca gets it in all
  draws, and rightly: the language prefers endings, but a-, i- and o- are its prefixes for persons. A dictionary of
  Ossetic, where some verbs have a prefix a-, gets it in nearly all, and so do names in Yoruba and in Hausa, many of
  the latter Arabic.
- *Few languages.* None of 40 suffixing languages (or countries) with names gets FEW_BEGINNINGS; so the true share can
  still be as high as 7 of 100 (95%). None of seven ancient lists of names gets it or VOWELS_FIRST; so the true share
  can still be a third. They lie higher than the modern ones, at +0.06 on average against −1.10 for persons and −0.42
  for places, and two of them come near the line: Lycian has +0.44 (+0.35 without plain vowels), and all 500 Akkadian
  names of persons together have +0.46 and +0.51.
- *Most of our names with prefixes are from one family,* Niger-Congo, and most of these Bantu: 11 of 13 lists of
  persons, 18 of 29 of places. With every family counted once FEW_BEGINNINGS is found in 21 to 23 of 100. And in the
  lists of persons the side goes with the source: with prefixes they come by country from Wikidata (and one from
  Wikipedia), suffixing from Wikipedia's surnames. Four suffixing countries from Wikidata, left out as doubles, have
  no such list either. The lists of places come from one source.
- *Little affixation is enough* for FEW_BEGINNINGS: names of places in Madagascar and Fiji get it, and so do texts in
  Yoruba, Tagalog, Khasi and Minangkabau. Lists drawn from Hebrew words get it in 68 of 100 cases, a Greenlandic text
  in 4 and a dictionary of Ossetic in 1.
- *A country is not a language*, a surname can come from abroad, and one table of letters served for all languages.
  For 27 languages of running text it was held against sounds learned from a dictionary (rank correlation of E 0.72).
  The reviewer counted all texts and names again with spelling rules of their own, and once with every consonant
  written: in neither did a list of names from a suffixing language reach +0.50. (These are the design's and the
  review's counts, not in the files.)
- *Linear B itself* gives FEW_ENDS for its names of persons in all draws. For the words of whole tablets, which are
  more than names, it does so in 57 of 100 at Knossos and in none at Pylos.

## What the pairs are worth

This is part A. It says nothing new about Linear A but about the argument.

- *As many at the front as at the end* is what Davis's conclusion rests on. In names of places, which come from one
  source, 36 of 100 lists with prefixes have it and 46 of 100 suffixing ones, in names of persons 53 and 49. (There
  the side goes with the source; by country, both from Wikidata, it is 57 and 29, the latter from four countries
  alone.) The reason: the count asks only whether the rest of a longer word is a word too, and names that share an
  ending give such pairs by themselves (Yokoyama and Koyama). So where endings are few, front pairs are many (rank
  correlation of E with their share −0.64 over 56 suffixing lists of names, the review's count). In the mixtures the
  two sides differ more (52 and 21), but with every family counted once it is the other way round (16 and 28).
- *The ancient lists of names* do otherwise: all seven have more pairs at the end, and so have the accounts of Linear
  B; its names of persons at Knossos have more at the front, but only 2.4 : 0.4. The seven are nearest to Linear A in
  age, but none is from a prefixing language (Davis classes the Indo-European ones as strongly and the Semitic ones as
  moderately suffixing; the names in Hittite texts are of all languages of Anatolia mixed), so that they cannot show
  what prefixes would do. Among the lists of other ancient words Akkadian ones of letters and accounts have as many at
  the front in 93 of 100 draws and Sumerian ones in 55.
- *In running text the argument has a true core.* There as many pairs stand at the front in 50 of 100 lists with
  prefixes (26 if every family counts once) and in 1 of 100 suffixing ones; if final stops are written, in up to 15
  (the review's count). Of the ten languages with about as many prefixes as suffixes, which is what Davis says of
  Linear A, Ndonga, Temne and Pipil show it, Toba in 27 of 100 lists, six never.
- *More front pairs than chance gives* (p below 0.01, the signs dealt anew place by place) are no evidence of
  prefixes. They are found in 45 of 100 suffixing lists of persons, 45 of places, 51 of texts and 64 of dictionaries,
  and in 55, 49, 98 and 59 of those with prefixes. In texts the two sides differ much, but there half of the suffixing
  ones have it too; in the mixtures it is 65 with prefixes and 32 suffixing.
- *Linear A's 6 and 4*, one more or less of each, are found in 6 to 11 of 100 modern lists with prefixes and in 6 to
  10 of 100 suffixing ones. So these two numbers show nothing. That is said of them, not of any number: ten front
  pairs or more, and twice as many as at the end, are found in 12 of 100 mixtures with prefixes and in 1 of 100
  suffixing ones, though in names of persons in 14 and 13.
- *A remark without weight.* A- makes four of the six. Among modern lists of names with 5 to 8 front pairs one sign
  makes two thirds of them in 1 of 1,973 suffixing ones, but with prefixes it is rare as well (4 to 14 of 100). It was
  seen beforehand, the line of two thirds is what was seen, and in running text suffixing languages do it too under
  other spellings (the review's count).
- *What was not tried:* prefixes of several syllables, pairs with an exchanged sign and pairs that change at both
  ends, on which Davis lays weight. Duhoux holds affixes most likely where two words share four signs or more in a row
  (Davis 2025, 47); PA-RA-NE has three. By the last reader's count, not in the files, such pairs tell no more in
  names: at least one at the front and no fewer than at the end have 44 of 100 lists of persons with prefixes and 42
  suffixing ones, 35 and 32 of places.
- *The step to the families.* Of 53 Afroasiatic languages in Dryer's chapter 14 have about as many prefixes as
  suffixes or more, all six Berber ones among them; so prefixes and suffixes in equal numbers do not exclude this
  family. For Indo-European Davis's step agrees with the chapter: only Irish of 53. Davis's second reason against
  Afroasiatic, that the forms with I-\*301 have affixes of several syllables and a root that never changes, is not
  touched here.

## What will be written

The program puts in the numbers of the run where curly brackets stand; those of the known cases are filled in already.
"Modern lists" are here the first four kinds of the table, and two numbers are the lowest and the highest of the four.
**The long text** goes into the report and into section 66 of `docs/REEVALUATION_2026_09.md`. Every outcome begins
with

> "Y. Duhoux and B. Davis take pairs of words such as PA-RA-NE and A-PA-RA-NE as evidence that Linear A has prefixes.
> Tried on lists of names in known languages, written as Linear B would write them, such pairs do not show prefixes:
> in about half of our modern lists of names from languages that prefer endings (suffixing languages) as many pairs
> have the added sign at the front as at the end, or more. Linear A has {front} such pairs with one sign added at the
> front and {end} with one added at the end; of 100 modern lists {near_with} have about these two numbers in languages
> with prefixes and {near_without} in suffixing ones. (Seven ancient lists of names, Akkadian, Hebrew and Lycian ones
> among them, have more at the end, as the accounts of Linear B do; but no ancient list of names from a prefixing
> language is at hand.) Davis also concludes, from prefixes and suffixes in about equal numbers, that the language is
> not Afroasiatic. That does not follow: of 53 such languages classified in the World Atlas of Language Structures 14
> have about as many prefixes as suffixes or more, all six Berber ones among them. (Davis's other reason, affixes of
> several syllables around a root that never changes, is not touched here. And in running text, unlike in names, such
> pairs do tell: there 50 of 100 lists with prefixes (26 if every family counts once) have as many at the front as at
> the end, and 1 of 100 suffixing ones.)"

> "A test fixed and published beforehand (R770) asked instead whether the words begin more alike than they end. It
> takes the variety of the last signs less that of the first, in bits, in the 387 words of three signs or more that
> have a known sound at both ends; at +1 the last signs are as varied as if twice as many were in use as at the
> beginning. The value is {E} (95% {low} to {high}), and {without} without the words that begin with a plain vowel.
> (In Linear B the names of persons have −0.82 at Knossos and −0.66 at Pylos, the words of the tablets −0.51 and
> −0.25.)"

Then follows, by the outcome,

- **FEW_BEGINNINGS:** "So the words of Linear A begin more alike than they end, by the line fixed beforehand (+0.50,
  with and without the words that begin with a plain vowel). Of 100 modern lists 27 to 55 do so in languages with
  prefixes, 12 to 33 in languages with little inflection, such as Malagasy and Fijian, and none in suffixing ones. None
  of the seven ancient lists of names does, but two come near to the line (Lycian +0.44, Akkadian as a whole +0.46),
  and lists drawn from Hebrew words pass it in 68 of 100 cases. Prefixes other than A- and I- would explain this, but
  so would articles or a few first parts of names; the count cannot tell them apart. It names no language and no
  family."
- **FEW_ENDS:** "So the words of Linear A end more alike than they begin, by the line fixed beforehand (−0.50). Of 100
  modern lists 29 to 66 do so in suffixing languages and fewer than 1 in languages with prefixes; the names of persons
  in Linear B do so too. In this the words are like the names of many suffixing languages. That does not exclude
  prefixes beside the endings, and it names no language and no family."
- **OPEN:** "By the rule fixed beforehand this decides nothing: the value lies between the two lines, −0.50 and +0.50.
  Of 100 modern lists {as_high} from suffixing languages have a value as high or higher, and {as_low} from languages
  with prefixes one as low or lower. The seven ancient lists of names, none from a prefixing language, lie between
  −0.34 and +0.44; {ancient_as_high} of them have a value as high or higher. So by this rule it counts neither for
  prefixes nor against them."
- **VOWELS_FIRST:** "So all words together reach the line fixed beforehand (+0.50), but without those that begin with
  a plain vowel they do not: these words carry the value over the line. Prefixes such as A- (Duhoux and Davis) and I-
  (Davis) can do this. But known lists seldom do: of 100 modern ones 0 to 8 in languages with prefixes, all from
  Ghana, and fewer than 1 in suffixing ones. And anything else that lets many words begin with a vowel would do it
  too, since one sign stands for all words with the same one: names in Hausa, many of them Arabic, reach the line only
  by such words. The further the value falls without these words, the more this leans towards prefixes of this kind;
  it does not prove them. It names no language and no family."

and every outcome ends with

> "In the words of the accounts alone the value is {accounts} (274 words)."

**The short text**, at most 44 words, goes into section 5 of `PAPER.md`. There it follows "Zolden and Tsirkas find
more such pairs than chance gives, at the beginning of words as at the end" and takes the place of "; ours are too few
to decide." It begins with

> "; no proof, since modern names from languages that prefer endings give as many."

and goes on with

- **FEW_BEGINNINGS:** "Linear A's words begin clearly more alike than they end (R770, fixed beforehand), as hardly
  ever in such names; prefixes other than A-, articles or frequent name parts would explain it."
- **FEW_ENDS:** "Linear A's words end clearly more alike than they begin (R770, fixed beforehand), as often in such
  names and hardly ever in those with prefixes; that does not exclude prefixes."
- **VOWELS_FIRST:** "Linear A's words begin clearly more alike than they end (R770, fixed beforehand), but not without
  those that begin with vowels; prefixes such as A- and I- could do this."
- **OPEN, E is above zero:** "Linear A's words begin more alike than they end; {per_cent_as_high} of such lists and
  {ancient_as_high} of seven ancient ones do so as much (R770, fixed beforehand: open)."
- **OPEN, E is below zero:** "Linear A's words end more alike than they begin; {per_cent_as_low} of lists with
  prefixes do as much, {per_cent_as_high} of those with endings less (R770, fixed beforehand: open)."
- **OPEN, E is printed as 0.00:** "Linear A's words begin as alike as they end (R770, fixed beforehand: open);
  {per_cent_as_high} of such lists begin more alike, {per_cent_as_low} with prefixes end so."

Whatever comes out, section 6 of `PAPER.md` counts the round among the tests fixed beforehand; the passages of
`STATE.md` and `FINDINGS.md` on prefixes, by which the counts made here neither show nor refute them, get the known
cases and the outcome; and lead 6 of section 46 of `docs/REEVALUATION_2026_09.md` gets a note that its known cases
have been made. No other claim changes, but for one case: with FEW_ENDS the sentences on the endings (R692, R706) get
a note, since those counts had not found the ends more alike than the beginnings.

## What it cannot show

- *That Linear A has prefixes, or that it has none.* FEW_BEGINNINGS would also come from articles (the names of places
  in Fiji have one, Na-) or from a few first parts of names, VOWELS_FIRST from anything that lets many words begin
  with a vowel; OPEN leaves prefixes possible, A- and I- included; FEW_ENDS leaves room for prefixes beside endings.
- *That a value between 0 and +0.50 points to prefixes.* Four of the seven ancient lists of names lie there.
- *A language or a family.*
- *What the words are.* How many of them are names is a guess. The known lists leave final consonants out, as Linear B
  does. If Linear A wrote them, as Cyprus does with the vowel e, its value is lower by that alone: in the review's
  recount with every consonant written the lists lay 0.2 to 0.6 bits lower.

## The files

sha256 with line ends LF; the program does not count if one of them has changed, nor if the run has been made.

| file | sha256 |
|---|---|
| `analysis/r770_beginnings_and_ends.py` | `e9764a313842f3028703c13ba9b95db51f470456b68edb13c39b4881fe9a85a0` |
| `analysis/r767_two_consonants.py` | `bdf135d0fd9b302832b9313041e5fe564e3bbd051a7c0e623749d57fcbef0758` |
| `analysis/r761_words_and_towns.py` | `ae27677c010e310765955def3ab60205d40a927425b4f1dd498c8c7580e76550` |
| `analysis/r758_clear_readings_alone.py` | `499062883d3d5770b0728b1227b9429deee953d3562a4fcaf4601a5d756a53d1` |
| `reports/r770/known_cases.json` | `a88fd09dbbd71a405b5bc91fa9fba99ee0e69a43c2f2bf91b2f1ab24bee8a9a7` |
| `reports/r761/linear_b_lists.tsv` | `f3f81aeb17ba809b6040106c310927145c4b4c86e679c996f0ea991773f0a9d5` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `data/external/zolden/underdots.tsv` | `0de333643e8e16da28cc640dfe5d092b353f6c90ca513034038da577e880faa3` |
| `tests/test_r770_beginnings_and_ends.py` | `b2e4dab803b0e4dfdf9792bd9020a7d87484ae6b96891d00b5c4a2fddfa3b883` |

## The lead's expectation

OPEN, in 78 of 100 cases; FEW_BEGINNINGS in 11, VOWELS_FIRST in 10, FEW_ENDS in 1. The lead is the run that has
carried out most rounds of this project since September 2026. It chose the question for the pairs alone; the count of
beginnings and ends came from the design, and its lines were drawn by others on known lists. When it chose the
question, on 27 December, it read the first pages of the results of R510, R523 and R705: R523 prints the ten commonest
first signs of 764 words of the uncorrected corpus (A 94, I 47, JA 44, KA 31 and so on), R705 the signs most often
added at either end in its pairs. It has read no table of last signs for this round. It has seen the table of 26
December named above, and knows many words of Linear A from the rounds that corrected the corpus.

## How the design was made

An author read what had been asked before, wrote down the rules for choosing languages, counted, drew the lines and
tried them once on lists not seen before. The question had been put for the pairs alone; the count of beginnings and
ends was added when the pairs had failed in names. An independent reviewer first counted six languages and four lists
of names with a program of their own, then all texts and names with their own spelling, confirmed the core and asked
for twelve mends; all were taken. Among them: the ancient lists, which the first text had left out, stand in the
tables; two labels for the pairs were dropped, one as useless and one because its line had been drawn at what had been
seen; the rates have intervals over languages; and the count without the words in a plain vowel was added, as a second
condition for FEW_BEGINNINGS. When the files were made ready, all lists were counted once more with a third program,
this one. It gave the author's numbers draw by draw, and three things changed. The rates of FEW_BEGINNINGS are now
those with both conditions (before, 32 to 63 of 100 lists with prefixes, now 27 to 55). Lists of Linear B are read
like Linear A, with special signs as plain ones, by which its names of persons have −0.82 and −0.66 instead of −0.92
and −0.88. And it was measured that the second condition hides the very prefixes proposed in print, A- and I-: the
outcome that they would give, all words over the line and the others not, was then OPEN. The lead gave it a label of
its own, VOWELS_FIRST, before the run; the lines and the other labels did not change. A last reader, who had not
worked on it, went over the registration, recounted the seventeen modern rows, tried the label on 3,408 made-up
outcomes, and asked for changes of wording; all were taken, before the run. The sentences say "more alike" where they
had said "fewer different signs", and the short ones "clearly" where a line is reached; that of FEW_BEGINNINGS says
that it speaks of other prefixes than A- and I-; that of VOWELS_FIRST gives the rates of this label alone, where it
had given those of all lists over the line; and Davis's other reason, the pairs in running text, Davis's book of 2026
and the public table of both ends are named.
