# R767, registered: how does Linear A write two consonants in a row?

Registered on 27 December 2026, before the pairs of signs that decide were looked at with their vowels. The commit
that brings this file fixes the design, the program (`analysis/r767_two_consonants.py`), its tables and its test. A
change after it is a new round.

## The question

A syllabary has no sign for a consonant alone. Linear B and, as a rule, the syllabary of Cyprus write a stop before *r*
(or *l*) and before *s* with the vowel of the next syllable: *ti-ri-po* for tripos, *to-ko-so-ta* for toxotas. Where a
vowel is borrowed in this way, two neighbouring signs have the same vowel more often than by chance. Do the words of
Linear A show this, if they are read with Linear B's sounds? The names of Praisos, Dreros and Sybrita (*su-ki-ri-ta*)
are a reason to expect such clusters. That in Knossos is not tested, since after a stop the mark is weak there in
Linear B itself (K, below, is 0.18 before *n* and 0.01 before *m* at Knossos, but 0.45 before *r* and 0.51 before *s*);
nor is that in Amnisos, since *m* is no stop. Nor does the test ask about that in which the two later scripts differ:
*r*, *l* or *s* before a stop, which Linear B leaves out (*pa-i-to*, Phaistos) and Cyprus writes with the vowel before
(*a-ra-ku-ro*, argurō). (*n* before a stop both leave out.)

## Who asked before

- B. Davis (*The Undeciphered Aegean Scripts*, Cambridge 2026, 5): names such as Knossos and Praisos "leave little
  doubt that consonant clusters occurred in Minoan as well", and how Linear A wrote them "will form an important part
  of any eventual decipherment". One principle of its orthography "may have included some spelling rules that reappear
  only in Linear B, but others that reappear only in Cypriot Syllabic". His section on it (5.4, 220–224) was not at
  hand. The rule tested here is common to both scripts, so that no answer tells one from the other.
- G. Goi (Zenodo 25480352, 21 December 2026; only the abstract was at hand) counted like vowels over *all*
  neighbouring signs: 1.37 times chance in Linear B, 1.01 in Linear A. So had this project (R418, R528; R725,
  registered: 1.3 and 0.98), with the conclusion that Linear A "either wrote few clusters or did not write them the
  Linear B way" (`STATE.md`).
- R528 asked this very question in June 2026: its section 8 gives Linear A's rate of like vowels by the consonant of
  the second sign (*r, n, m, s, z* in one) and by that of the first, never both, and without a chance level.

New are the pairs in which the rule leaves its mark, set apart; a number that can be read; and known cases for every
answer.

## What has been seen already

- Nobody who worked on this round has counted or listed the tested pairs of Linear A with their vowels. Where the
  program was tried on Linear A's texts, all vowels had been dealt anew by a lot that was not kept.
- The numbers of R528's section 8 are public, with its twelve commonest pairs of like signs, and so are R418's lists
  of the pairs of signs that occur; B. Davis (*Cretan Hieroglyphic*, 2024, tables 8.4 and 8.8) prints 140 and 52 pairs
  of Linear A. The author of the design, its reviewer, whoever made the files ready and a last reader opened none of
  these. For the lead see the end.
- Some words everybody knows: SU-KI-RI-TA (for SigLA SU-KI-RA-TA), KI-RI-TA₂, PA-RA-NE and A-PA-RA-NE, which hold a
  like pair each. All who worked on this round are runs of one AI system, which knows words of Linear A from print; its
  last readers and the lead remember more with such pairs, like and unlike, and nobody has looked them up for this or
  counted them.
- R725's rate over all pairs, 0.98 of chance, is lower than that of any of 600 samples from the tablets of Knossos and
  Pylos (1.11 to 1.32 in 90 of 100). So a mark as strong as theirs is not to be expected.
- By the consonants alone, *r* or *s* follows a stop hardly more often than it follows other signs (ratio of the odds
  1.10; 1.5 to 3.5 in such samples). That hints at few such clusters, or at a consonant that is not written.
- What these two numbers foretell: lists of living languages that have both give NEXT_VOWEL in 1, OPEN in 34 and
  NO_TRACE in 65 of 100 cases, if this rule and another way of writing are equally likely beforehand. That is rough,
  since few languages have both. The lists written by the rule alone give 2, 29 and 69, those in the other ways 1, 35
  and 64: after these two numbers the answer tells whether the mark is there, and little about the way of writing.
- How strong the mark is at Knossos and at Pylos was known before the rule was chosen, so that Pylos is no fresh case.
  Mycenae with Thebes and the languages kept for the trial were.

## The data

Linear A is the corpus of 25 December 2026, texts of every kind, read by the rules of R761: no broken word, none
beside a break, none with an unread sign or a sign for a vessel, a spice or wine, not the words of account (KU-RO,
PO-TO-KU-RO, KI-RO, SA-RA₂); words that the editors doubt count. Groups of more than ten signs are no words and are
left out (two, of 16 and 19 signs; a rule added after the trial, by their length alone). A word counts once, on one
side of a tablet or on many texts, and of words of three signs or more that differ only in the last sign one. That
leaves 541 words. The last sign of each is left out, as in R761. A special sign counts like the plain one (RA₂ as RA);
a sign without a known sound makes no pair.

- **The tested pairs:** a sign with a stop (*p, t, k, q, d*), then one with *r* or *s*. There are 71 (44 and 27), 49
  of them in the accounts. 26 begin with *q* or *d*, which are taken for stops and need not have been.
- **The other pairs:** a sign without a stop (a plain vowel too), then one with any other consonant; not *mn*, *nw* and
  *sm*, which Linear B writes out too. There are 221. They take out what a language does everywhere, such as vowel
  harmony.

## The count and the label

Of each kind of pairs

    K = (like − expected) / (pairs − expected)

*Like* are the pairs whose signs have the same vowel; *expected* is how many would, if the vowels of the second signs
were dealt anew among the second signs with the same consonant. K is 0 by chance and 1 if all pairs are alike. Then

    D = K (tested pairs) − K (other pairs)

In 97 known languages written by this rule D is about the share of the tested pairs that stand for two consonants in a
row (in two thirds of them it is off by −0.08 to +0.06; correlation 0.94). p is the exact chance of as many like
vowels in the tested pairs, or more.

| label | when |
|---|---|
| NEXT_VOWEL | D is 0.30 or more, and p is below 0.01 |
| NO_TRACE | D is 0.05 or less |
| OPEN | everything else |

The lines hold for the numbers as they are, not rounded; a number near a line is printed with as many decimals as it
needs. Which second consonants count, that the last sign does not, and the lines were chosen on Knossos and on 54
languages, by a criterion written down before, and then tried once on Pylos, on Mycenae with Thebes and on 53
languages of other families.

Printed beside it, without weight and without a label: the middle 95% of D if the words are drawn again (they held the
value in 96 of 100 trials); *p*, *t* and *k* alone; the accounts, Haghia Triada and the other places; *r* and *s*
apart; clear readings alone; *o* taken with *u* and *e* with *i*; the last sign counted too; without the words in
R761's lists; the vowels of the tested pairs as a table, and every word that holds one. Also Y, the same surplus for
signs *without* a stop before *r* and *s* (but *wr*): 0.31 to 0.39 in languages written as on Cyprus and −0.05 to 0.06
in the archives of Linear B, but 0.17 in the names found only at Knossos, so that nothing follows from it.

## The known cases

They stand in `reports/r767/known_cases.txt`, and the program makes them again with `--known-case`. A sample is drawn
as Linear A came to us: whole tablets by lot until there are as many words of each length; of those that differ only
in the last sign one; and of their pairs as many as Linear A has in words of the same lengths. Of 100 samples or
lists:

| what stands in the place of Linear A | NEXT_VOWEL | OPEN | NO_TRACE |
|---|---:|---:|---:|
| tablets of Knossos; of Pylos | 89; 90 | 11; 10 | 0; 0 |
| the same, signs of a tenth of the text with a wrong value | 64; 69 | 35; 31 | 0.2; 0.1 |
| of a fifth | 39; 46 | 60; 53 | 1.3; 0.7 |
| of a third | 22; 21 | 74; 73 | 5; 6 |
| every sign with the vowel of another sign of its row | 0; 0 | 21; 24 | 79; 76 |
| living languages in six other ways of writing*, both halves | 1.4; 0.8 | 39; 36 | 60; 64 |
| the same written as on Cyprus | 76; 74 | 23; 24 | 1.8; 1.8 |
| by this rule, such clusters in 45% or more of the pairs (40 languages) | 93 | 7 | 0 |
| by this rule, such clusters in 30 to 45% of the pairs (9 languages) | 75 | 25 | 0 |
| by this rule, such clusters in 15 to 30% of the pairs (26 languages) | 15 | 76 | 10 |
| by this rule, such clusters in under 15% of the pairs (22 languages) | 4 | 60 | 35 |

\* The first or the second consonant left out; always *a*, *i* or *u*; the vowel before. The numbers are the mean of
the six; the highest for NEXT_VOWEL is 3.4 (the second consonant left out).

In made-up lists of this size in which 10, 20, 30 or 40% of the tested pairs follow the rule, NEXT_VOWEL comes in 0.5,
10, 46 and 82 of 100 and NO_TRACE in 29, 4, 0.2 and 0. So NO_TRACE leaves room for a few such clusters written by this
rule.

As whole lists Knossos has D 0.42, Pylos 0.43, Mycenae with Thebes, which has fewer words than Linear A, 0.41. The
names of persons at Knossos that are not surely Greek have 0.50 (78 pairs), those of them that are found only there
and have no Greek ending 0.53 (32 pairs), the 77 Cretan places 0.46, on 14 pairs only (p 0.013). Weak spots:

- *The criterion,* written down before the lines were drawn, asked for NEXT_VOWEL in 80 of 100 samples of an archive
  and in 2 of 100 at most in other ways of writing, and for NO_TRACE in 50 of 100 where there is no mark and in 2 at
  most where there is one, also with a fifth of wrong values (5 being allowed). It holds, but the last point barely
  for the languages kept for the trial that have such clusters in 30% of the pairs or more: 0, 1.2 and 5 of 100 (as
  they are, a tenth, a fifth of wrong values).
- *The names of Cretan places* have few pairs, and their p is above the line of this test, by which they would be
  OPEN. What the sentence for NO_TRACE says of Cretan names rests on the names of persons.
- *If q and d were no stops,* 26 of the 71 pairs would be free of the rule: NEXT_VOWEL would come in 22 to 24 of 100,
  NO_TRACE in fewer than 1, with a fifth of wrong values besides in 7. *p*, *t* and *k* alone find the archives in 90
  to 94 of 100; so their D stands in every long sentence.
- *Linear A has few signs with e and o.* If its scribes had written half of the *e* as *i* and half of the *o* as *a*,
  NEXT_VOWEL would come in 31 to 38 of 100, NO_TRACE in fewer than 1.
- *Like vowels before r and s for other reasons:* of the 22 languages with such clusters in under 15% of the pairs
  Southern Yukaghir passes in 58 of 100 samples and Hokkaido Ainu in 15, the others in at most 6. (The samples are
  drawn from one short list each, Southern Yukaghir's from 29 pairs, so that these numbers hang on how its words are
  spelled.)
- *A list written by this rule can have few such clusters:* the 99 names of persons at Pylos that are Greek beyond
  doubt have D 0.14 (36 pairs).

## What will be written

The program puts the numbers in: L of the 71 pairs are alike, by chance E, with the chance P; K and R are the K of the
tested and of the other pairs; A to B is the 95%; C and G are D for *p*, *t*, *k* alone and for the accounts alone.
The whole sentence goes into the report and into a section of its own in `docs/REEVALUATION_2026_09.md`, the short form
below into section 4 of `PAPER.md`; section 6 there counts the round among the tests fixed beforehand, whatever comes
out. No other claim of the paper changes. With NEXT_VOWEL the conclusion quoted above from `STATE.md` gets a note that
this count speaks against it. Every outcome begins with

> "Linear B and the syllabary of Cyprus as a rule write a stop before r or s with the vowel of the next syllable, so
> that the two signs often have the same vowel. In the words of Linear A, read with Linear B's sounds and without
> their last sign, L of 71 such pairs of signs do; chance gives E (p P, one-sided). On a scale from 0 (chance) to 1
> (all pairs alike) that is K, against R for pairs of other signs. The difference, D (95% A to B), is in known
> languages written by this rule about the share of such pairs that stand for two consonants in a row; the archives of
> Linear B have 0.41 to 0.43."

and ends with

> "With p, t and k alone (q and d need not have been stops) the difference is C (45 pairs), in the words of the
> accounts alone G (49 pairs)."

Between them stands:

- **NEXT_VOWEL:** "So the words of Linear A show the mark of this rule. The count finds it in 89 to 90 of 100 samples
  of this size from the tablets of Knossos and Pylos, in 1 of 100 lists of words that are written in another way, and
  in 4 of 100 from 22 languages with few such clusters, most of them from one (Southern Yukaghir), whose vowels agree
  before r and s for other reasons. But over all neighbouring signs Linear A has no more like vowels than chance
  (0.98, known before this count), which none of 600 such samples shows. Of lists of other languages that are like
  Linear A in this and in how often a stop stands before r or s, 2 of 100 have the mark if they are written by the
  rule, and 1 of 100 if not. So this answer needs other evidence beside it. If it is the rule, the language had such
  clusters, and the vowels of these signs hold as a set. The count does not tell Linear B's way from that of Cyprus,
  gives no sound to a single sign and names no language."
- **NO_TRACE:** "So the words of Linear A do not show the mark of this rule. Of 2,000 samples of this size from the
  tablets of Knossos and Pylos none gives so little, and at most 2 of 100 do if the signs of a fifth of the text have
  wrong values. The names of persons at Knossos that are not surely Greek show the mark (78 pairs), and the names of
  Cretan places point the same way (14 pairs, p 0.013). So Linear A writes such clusters in another way, or its words
  hold fewer of them; the count cannot say which, since words of Japanese or Tamil, which have hardly any, show as
  little. That many of its signs had other vowels than in Linear B is a poor explanation, because the words of the
  accounts are built like the names of those places. A single word with the mark, such as SU-KI-RI-TA, does not speak
  against this. The answer was likely beforehand, since over all neighbouring signs Linear A has no more like vowels
  than chance (0.98)."
- **OPEN:** "Whether the words of Linear A follow this rule could not be decided (a count fixed beforehand: yes from
  0.30 on if p is below 0.01, no up to 0.05)."
- **NO_TRACE, and p is below 0.01,** besides: "The other pairs have more like vowels than chance gives as well, so that
  these do not point to the rule."
- **OPEN, and D is 0.15 or less,** besides: "As many such clusters as in the archives of Linear B, written by this
  rule, are unlikely: of 100 samples of this size from the tablets of Knossos and Pylos fewer than 1 give 0.15 or
  less, and 1 to 2 if the signs of a tenth of the text have wrong values."
- **OPEN, D is above 0.15, and p is below 0.01,** besides: "There are more like vowels than chance gives, but that is
  weak evidence for the rule: samples from the tablets of Knossos and Pylos give this answer in 10 to 11 of 100 cases,
  and in 29 to 33 if the signs of a tenth of the text have wrong values, lists written by the rule with such clusters
  in 15 to 30% of the pairs in 42, lists of words written in another way in 8."

**The short form for `PAPER.md`** begins with

> "Linear B writes a stop before *r* or *s* with the vowel of the next syllable (*ti-ri-po*, tripod), as the syllabary
> of Cyprus does as a rule, so that the two signs often share their vowel. A test fixed and published beforehand (R767)
> counted this in Linear A, read with Linear B's sounds: L of 71 such pairs of signs do, and chance gives E (p P). On a
> scale from 0 (chance) to 1 (all 71), less the same for other neighbouring signs, that is D (95% A to B). In other
> languages, written by this rule, it is about the share of such pairs that stand for two consonants in a row; the
> archives of Linear B have 0.41 to 0.43."

and goes on, by the label, with

- NEXT_VOWEL: "So the words of Linear A show the mark; lists written in another way do in 1 of 100 cases. But over all
  neighbouring signs Linear A has no more like vowels than chance gives, and of lists like it in this and in how often
  a stop stands before *r* or *s* 2 of 100 have the mark if written by the rule and 1 if not, so that this needs other
  evidence."
- NO_TRACE: "So the words of Linear A do not show the mark, which the names of persons at Knossos that are not surely
  Greek have in Linear B (0.50). Linear A writes such clusters in another way, or its words hold fewer of them; the
  count cannot say which. This was likely beforehand, since over all neighbouring signs Linear A has no more like
  vowels than chance gives."
- OPEN: "That does not decide whether Linear A follows this rule (fixed beforehand: yes from 0.30 on if p is below
  0.01, no up to 0.05)." If D is 0.15 or less, besides: "But as many such clusters as in the archives of Linear B,
  written by this rule, are unlikely." If D is above 0.15 and p below 0.01, besides: "There are more like vowels than
  chance gives, but lists written in another way give this answer too, in 8 of 100 cases."

## What it cannot show

- *Which other way of writing it would be.* Counts for a fixed vowel and for the vowel before found them in 12 to 37
  of 100 cases (the design's, not in the files) and were dropped. The vowel before is no easy way out: it too raises
  the like vowels over all pairs, so that only 8 of 100 lists so written have Linear A's rate, against 20 to 33 for
  the other five.
- *That the vowels are right.* If the signs of a third of the text had wrong values, the archives would give NO_TRACE
  in 5 to 6 of 100 samples. But R761 leaves little room for that in the accounts (22 of the 71 pairs stand in other
  texts). Their words lie at 37 from the names of Cretan places; two lists of one language lie as near in 68 of 100
  cases, with a third of wrong values in 6, with all vowels dealt anew in 7. (Dealt anew in Linear A's own words, they
  came as near in one trial of 700; counted after R761's run.)
- *Anything about a single word or sign.* A name that both scripts write alike, such as SU-KI-RI-TA, does not decide
  about a list, and no answer gives a sign its sound or names a language.

## The files

sha256 with line ends LF; the program does not count if one of them has changed.

| file | sha256 |
|---|---|
| `analysis/r767_two_consonants.py` | `bdf135d0fd9b302832b9313041e5fe564e3bbd051a7c0e623749d57fcbef0758` |
| `analysis/r761_words_and_towns.py` | `ae27677c010e310765955def3ab60205d40a927425b4f1dd498c8c7580e76550` |
| `analysis/r758_clear_readings_alone.py` | `499062883d3d5770b0728b1227b9429deee953d3562a4fcaf4601a5d756a53d1` |
| `reports/r761/towns_of_crete.tsv` | `2175d06b30434c6ea45f64adffc6abe666a304d95273e0c8107135d16c1206c9` |
| `reports/r761/linear_b_lists.tsv` | `f3f81aeb17ba809b6040106c310927145c4b4c86e679c996f0ea991773f0a9d5` |
| `reports/r765/archives.tsv` | `13d9dab1a546963f329f49477f6eda9d4254ab9cc9ccdff11ac7abf57f182960` |
| `reports/r767/known_cases.json` | `64e7ae92eb60dad874a20bdf068c39c69207e178b02184f2acde3841a7a0ac73` |
| `reports/r767/living_languages.tsv` | `0320f42c9f6cf3b7f1f1ee88720b4cceaac718701066e04714665ddaf1a40597` |
| `data/corpus_2026_12_25/linear_a_2026_12_25.json` | `0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85` |
| `data/external/zolden/underdots.tsv` | `0de333643e8e16da28cc640dfe5d092b353f6c90ca513034038da577e880faa3` |
| `tests/test_r767_two_consonants.py` | `0efea853b55940afb9bff3cfb8f67cbabbf70330ec41f1bbbc8b04e54e86e7a8` |

## The lead's expectation

NO_TRACE, in 60 of 100 cases; OPEN in 32, NEXT_VOWEL in 8: for the two numbers that are known. The lead is the run that
has carried out most rounds of this project since September 2026. It may have printed the numbers of R528's section 8
when R712 and R745 ran that program again, and it decoded B. Davis's tables for R727; it remembers neither and opened
neither for this round. It knows the words named above and has read many others in the rounds that corrected the
corpus, and on 26 December it saw how often each consonant and each vowel stands in the first and in the inner signs of
the words of the accounts (a table made after R761's run), which says nothing of pairs.

## How the design was made

An author chose the rule and tried it. An independent reviewer counted again with a program of their own, got the same
numbers and asked for ten mends; all were taken: the label is called after the rule that both later scripts share (it
was LIKE_LINEAR_B), nothing is concluded from Y, samples are drawn as Linear A came to us (before, NEXT_VOWEL came in
94 to 99 of 100), and the sentence for OPEN gives both sides. When the files were made ready, a fault was found in the
lists of living languages: of a word of two signs and a longer one that begins with them, one had been lost (11% of the
words). Their numbers here come from the mended program. The rule and its lines did not change. A last reader counted
once more with a program of their own, got the same numbers and asked for five mends, two of them of errors (what K is
a share of; *n* on Cyprus). The short form for `PAPER.md` was added after that by the lead, with its tests, and one
more reader, who knew nothing of the work, had eleven points on it and on the rest, among them Amnisos; all were taken.
