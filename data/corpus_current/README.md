# Current corpus (R710; class E added by R716, class F by R728, class G by R729, class G2 by R730, classes T and G3 by R731, class G4 by R732, class G5 by R734, class G6 by R735, class G7 by R737, class G8 by R738, class G9 by R740, class G10 by R741, class G11 by R742, class G12 by R743, class G13 by R746)

`linear_a_current.json` is the Linear A corpus with every adopted correction applied. It is **derived**:
`analysis/r710_current_corpus.py` regenerates it byte for byte from the frozen baseline
(`data/lineara.xyz/inscriptions.json`) and the committed overlays. It never replaces the baseline:
- every round up to R709 stays reproducible on the baseline;
- the rounds R710 to R762 read this file, and the tests that were registered on it stay on it.

**A newer version** of 25 December 2026 stands beside it, [`data/corpus_2026_12_25/`](../corpus_2026_12_25/README.md), with 26
corrections (R764). New work should read that one. This one is not changed any more.

The work on the corpus was done and reviewed by runs of Claude, an AI system made by Anthropic: "the lead" is the run
that carried out a round, "the reviewer" another run of the same system, "the user" the owner of the project, who
decided where the text says so. No specialist has checked it.

## What a record holds

The file is one JSON object with 1,721 records, roughly one for each inscribed side or piece, each under its name
(`HT104`, `HTWa1001`). The fields:

| Field | What it holds |
|---|---|
| `transliteratedWords` | the text, as a list of tokens (below) |
| `words` | the same tokens, place by place, in the signs of the script; the character U+1076B is a break or a lost sign |
| `translatedWords` | guesses of lineara.xyz at a meaning, kept for the record; they are no readings of ours |
| `parsedInscription` | the signs in one string, mostly with a line for each entry |
| `transcription` | the signs by the lines of the object (826 records have it) |
| `site`, `support`, `context` | find place, kind of object and period of the find context (`LMIB`), from lineara.xyz and corrected in part |
| `findspot`, `scribe` | the place of find within the site, and the scribe, from lineara.xyz and not corrected |
| `name`, `names` | the name of the record, and other names of the same piece |
| `images`, `facsimileImages`, `imageRights`, `imageRightsURL` | pictures at lineara.xyz, which are not kept here, their credit, and a link to the printed page |
| `r710` | in 557 records: what was corrected and what is open (see "Record annotations" below) |

A token of `transliteratedWords` is one of these:
- a word, its signs joined by hyphens (`DA-KU-SE-NE-TI`); `+` joins the parts of a compound sign (`OLE+DI`). But `-VS`
  (vase) belongs to the name of a vessel sign: `*411-VS` is one sign, and `*415-VS-SU-PU` a vessel with the word SU-PU;
- a single sign, for goods (`GRA`, `VIN`) or other (`KA`, `*301`);
- a whole number;
- a fraction, which stands after the whole number as a token of its own: either its signs, or the value that
  lineara.xyz gives them (`¹⁄₂` is the sign J, `¹⁄₄` E, `³⁄₄` JE, `¹⁄₈` F, `³⁄₈` E F, `⅝` J F, `¹⁄₁₆` K, `¹⁄₃` B,
  `¹⁄₅` D, `≈ ¹⁄₆` A or H, `≈ ¹⁄₄` Y, `13/20` J L2; and `.3` is X, `L` is L, `?` is B B, `double mina` is D D). Of
  these values ½ rests on a total and ¼ and ⅛ on an inscription on a wall; the others are proposals (`PAPER.md`,
  section 2);
- `𐄁`, a word divider; `—`, a ruled line; U+1076B by itself, a break; `≈`, which stands six times between two readings;
- `\n`, the end of an entry as the editors print it, which need not be the end of a line on the object.

A word with `[`, `]` or `?` is broken, or holds a sign that is lost or not identified (the conventions stand below the
table of corrections). But in the names of some whole signs the `[?]` belongs to the name: `VIR+[?]` (people),
`HIDE+[?]` (hides) and the compounds that begin with `QA2+[?]`. Beside a number, a fraction or a sign for goods a break
is marked by U+1076B in `words`, and hardly ever by a bracket.

## Terms of use

Our corrections and notes in this folder are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): use them
as you like and name the source (G. Heise, *Linear A: what holds today*, 2026, github.com/senegrom/LinA). That is our
part only. The digital text comes from lineara.xyz, whose author disclaims copyright in the data file. The readings go
back to printed editions and to J. Younger's web pages, which state no licence, and short quotations from them in the
notes stay theirs.

## What is not marked or not corrected here

- **Doubtful signs.** The editors put a dot under a sign that is hard to read, and J. Younger underlines it: in
  Younger's tables about one number and one word or sign in five. This file does not carry these marks, so that a doubtful sign
  looks like a clear one. (R758 makes the main counts without them.) PA-I-TO, for instance, has a doubtful last sign on both of its tablets (HT 97a and HT 120).
  `data/external/zolden/underdots.tsv` lists 717 such places.
- **Breaks.** On 36 sides that were held against the printed page no sign is misread and two of 189 whole numbers
  differ, but 11 of the 84 printed breaks are not marked (R757, `reports/r757/held_against_the_print.tsv`).
- **The field `scribe`** is that of lineara.xyz. Three-digit numbers are cut in it ('HT Wa Scribe 10' stands for 100,
  101 and 103 to 107, 'HT Wc Scribe 10' and '11' for 108 to 111), five roundels of Khania have 'H Wc Scribe 54' for
  'KH Wc Scribe 54', and about 75 records have none where J. Younger names one. Counts by scribe should not be made
  from it; `reports/r772/hands.tsv` has the lists of the editors for the tablets.
- **The fields `imageRightsURL` and `imageRights`** are those of lineara.xyz. 324 of the 1,468 links to GORILA open
  another page than the record's, mostly the page before; the right ones are in pull request 14 at mwenge/lineara.xyz
  (nearly all in commit 6). The photographs of KN Zg 57a and 58 are by Ph. Sapirstein (the field has "Saperstein");
  that of KN Zg 57b is from the excavator's archive.
- **The supplement of 2024** to the printed edition was not at hand (see "Not included" at the end).

## The corrections

| Class | What changed | Source |
|---|---|---|
| M | support metadata of 53 records (e.g. the Zakros tablets ZA 1–33 were tagged "Stone vessel") | R654 `METADATA_CHANGES` |
| D | HT 119 line 2: 67 → 68 | R654 decision R617-HT119 (edition-anchored) |
| A | 69 illegible signs that the digital transcription had turned into word dividers. Five of R709's detections are not illegible signs, and class G2 undoes them: AP Za 2's two gaps between fragments (now written apart without the baseline's dividers, as GORILA prints an open gap), IO Za 2's partly preserved divider, and the dividers Younger restores apart from the word at HT 27b and HT 140 (the baseline's divider returns). Class G3 undoes two more (HT 73.2, where both editions print a divider set apart from any word, and HT W 231c, where Younger's bare bullet between breaks agrees with the record's divider), writes five that step A missed, and restores the [?] its composition lost at IO Za 11 and PL Zf 1 | R709 part A (GORILA / Younger notation) |
| B | erased text removed (HT 115a, ARKH 1b, ARKH 3a, ZA 21b, HT 86b); ZA Wc 2's duplicated text made one flagged token | R709 part B |
| B2 | HT 24a's MA+RU wool monogram no longer split into the "words" KI-MA-RU / MA-RU-ME | R709 part B2 |
| C | sign labels `*904` → `*319`, `*560` → `*559` (the stored glyphs are A319 / A559) | R709 part C |
| E | erased text kept live removed in seven more records (HT 36, HT 34, HT 46b, HT 127b, MA 4b, KH 8, PK Zg 22), tokens and glyphs in step; five misread numerals set to the value their own glyphs encode (HT 127b KU-RO 292, HT 67 KU-RO 420, HT 131b PO-TO-KU-RO 452, HT 107 86, TY 2 84) | R715 (GORILA I-III pages; PK Zg 22 on Younger), adopted by R716; TY 2 added by R717 |
| F | the reading corrections of lineara.xyz PR #14 not adopted before: PE 1's U-KA-RE-A-SE-SI-NA is two words; SY Za 2's JA-SU-MA-TU-OLIV and U-NA-KA-NA-SI-OLE are a word and a logogram each, and its "1" is a word divider; SKO Zc 1 reads QA-KI-ZU; ZA 6a loses a spurious divider and takes GORILA's line breaks; GO Wc 3's "20,2" is the numerals 20 and 2; KN Zg 57b's glyph strings become its own face B words (they were a copy of KN Zg 57a's face A), now transliterated; HT W 231d–f lose the string "None". F sets all five text fields of its records (words, transliteratedWords, translatedWords, parsedInscription, transcription) to the PR's values | R728 (`analysis/r728_pr14_errata.py`: GORILA III / V pages, Younger, the SKO Zc 1 and KN Zg 57 editions, the records' own fields) |
| G | what R728 left open: HT 24a's MA+RU ME group ends line .4, not line .5; its monogram is stored as U+106E2 (A559) in all five lines and labelled `*559` (`*559+ME` with ME; KI stayed its own token until class G3 joined it, `KI+*559`), and translatedWords follows the same split and line with the site's glosses; KH 43's transcription stores U+106E2, and its group is the complex logogram `*559+RE`, no longer a syllabic word; HT 119's glyph token, gloss and glyph strings follow class D's 68; HT Wc 3017's transcription loses a duplicated A629. Each record names the classes applied before G, and each edit names the tokens they left | R729 (`analysis/r729_open_items_errata.py`: GORILA I 42–43 and 203, II 77, III 70–71, V p. XX, 266 and 287; Younger; lineara.xyz's sign tables; the type label by the user's decision of 2026-10-12) |
| G2 | every GORILA complex sign (A 501–A 664) that the layer wrote as one hyphenated token is one token written with `+`, so none is a syllabic word: made only of syllabograms (TY 3a `NE+KI+[ ]`, KH Wc 2054 and 2055 `*805+MI`, KH Wc 2065 `*805+*351`, HT 24b `SI+ME+KI`, KH 94 `QA+[?]+PU`) or containing a logogram (HT 93a `GRA+PA3`, and the 19 tokens R729 had kept with the baseline's hyphen, e.g. `I+GRA+PA`, `SI+CYP`, `TA2+CYP`, `*304+PA+CYP+D`); twelve tokens that joined a complex sign or a sign to an item that GORILA's tabular copy sets apart and GORILA V indexes apart become two (e.g. HT 24b `*539` and `*118`, HT 130 SI and CYP; GORILA V's numbering governs over the tabular columns, so the complex signs above stay one token); HT 23a's two cups and HT 82's vase take the glyphs every source's reading gives; fifteen labels follow the stored glyph's GORILA formula (e.g. `*401+RA`, `*307+*307`, `*317+KI`); words that run across a stone's corner are one token on the face line that holds most of their signs, as lineara.xyz encodes KO Za 1 (KN Za 10 JA-SA-SA-RA-MA-NA, PK Za 11, PK Za 14, and on Younger's reading alone IO Za 16 and IO Za 12; parsedInscription follows the token lists, the transcription keeps the physical break); five class A changes are undone (see class A); HT 127a's numeral takes GORILA's break (glyph field only); HT 23b gains GORILA's and Younger's divider. 95 corrections in 58 records, each record naming the classes applied before G2; G2 keeps its records' three token lists in step (the same length, dividers and line breaks at the same indices) | R730 (`analysis/r730_complex_signs_errata.py`: GORILA I–V pages, Younger, SigLA, lineara.xyz's sign tables; the writing conventions by the user's decisions of 2026-10-12 and 2026-10-14) |
| T | translatedWords put in step in 60 records (72 edits), so that every record's three token lists have the same length, with dividers and line breaks at the same indices: a merged word takes its label, a word with a lost sign keeps its gloss, a divider read as a sign takes `[?]`, the glosses of removed text and step A's divider glosses go, and a gloss follows a reading an earlier step adopted (numerals, erasures inside a token). Relabelled tokens keep the site's gloss (step C's five records, G's, G2's and G3's relabels), and HT 68's `[?]-JU` and ZA Wc 2's `A-TI-KA-A-DU-KO-[?]` take their labels. Each record names the classes applied before T, and each edit the baseline glosses it expects | R731 (`analysis/r731_open_leads_errata.py`; the rules of R730's translatedWords note; the user's decisions of 2026-10-18) |
| G3 | the leads R730 left open: dividers that GORILA and Younger print and the record lacks (HT 128a, HT 123+124b, HT 33, HT Zd 157+156, MA 1a, ZA Zb 3), PK Za 12's misplaced dividers and HT 37's doubled one; dividers that render a lost sign or a lost element, which step A missed (HT 29, PH 1a, HT 62+73.3, HT 93a, PH(?)31a); step A's `[?]` undone, the baseline's divider returning, at HT 73.2, where both editions print a divider set apart from any word, and at HT W 231c, where Younger's bare bullet between breaks agrees with the record's divider (an open variant keeps the unread-sign reading); the sign groups across a stone's corner at PK Za 16 (`PU₂-RE-JA[`) and PK Za 11 (`A-DI-KI-TE-TE-[?]-[?]-RE`); KH 85's A 633 and HT 24a's A 546 as one `+` token (`*304+CYP`, `KI+*559`); KH 103's `OLE+JA` and `OLE+TA`, PE Ws's `GRA+TI+E` and PE Wy 5's `OLE+*307`, logograms with an adjunct; the fragments KN Zb 35, KN Zf 31 and PK Za 8 joined, written apart; the `[?]` step A's composition lost at IO Za 11 and PL Zf 1. 46 corrections in 26 records, each record naming the classes applied before G3; every G3 record ends with its three token lists in step | R731 (`analysis/r731_open_leads_errata.py`: GORILA I-V pages, Younger, SigLA, the records' own fields; HT 24a's join and PK Za 11's two lost signs by the user's decisions of 2026-10-18) |
| G4 | R731's open leads and the two censuses it did not do: readings both editions print against the record's sign (HT Zd 157+156's NE and word-final `*319`, TL Za 1's SI, HT 17's *164 and 38, ZA 22's 7 after GORILA V 79's corrigendum); the sheep and goat logograms that contradict GORILA V 176-178 and Younger (19 tokens in 15 records; C. Tsirkas, August 2026, was the first to report the swap, for 14 of them: R636), and THE tab.4's two signs, OVIS after Boulotis 2008; lost signs both editions print that the record writes as a sign, a break or nothing (HT 115b .4, HT 62 .1, KN Za 18, KN Za 19, HT 49a .3 and .6, HT 6b .2-3, TY 2); signs and sign groups the editions set apart (KN Zc 6, HT 96a, PH(?)31b, KH 97a, THE Zb 13); line breaks no source prints (HT Zd 157+156, TL Za 1); erased text (HT 10a, KH Wc 2123, KH 99, THE Zb 3); numerals, an order and a transliteration no source has (THE Zb 13's second 120, PS Za 2's 6, HT 111b's order, KH 79's transliteration written in glyphs); glyph-string errors (lines filed under the wrong record, dividers, single signs, duplicates, an empty parsedInscription); RA and TE for the code points U+10762 and U+10760, which the site uses for GORILA's drawn shapes (decision Q6 A); one `[?]` per lost sign where the editions agree on the count, the bracket-only lacuna tokens joined to their `[?]` token (decision Q1 A); KAM Zb 1, SY Zb 7 and HT Zb 162 as Younger writes them (decision Q3 a); TY 2 as group, logogram and numeral in GORILA V 76's structure (decision Q5 A); SAM Wa 1's Hieroglyphic seal impression and PH 28b's graffito removed (decision Q4 A). parsedInscription completes the site's lost-sign notation and drops the text the token lists no longer hold; the transcription keeps the site's physical text (decision Q2 A). 200 corrections in 87 records, each record naming the classes applied before G4; every G4 record ends with its three token lists in step | R732 (`analysis/r732_fields_round_errata.py`: GORILA I-V pages, Younger, Boulotis 2008, Karnava and Nikolakopoulou 2005, the records' own fields; the user's decisions Q1-Q6 of 2026-10-21) |
| G5 | GORILA V's corrigenda (the whole table on pp. 70-80), duplicate records and R732's mechanical leads: the corrigenda that Younger shares against every field (MA 6a .1 35 → 45, GORILA V 75, which settles R732's open variant; HT 128a .4's entry ]GRA 1, GORILA V 74, on a token line of its own) and, by decision Q6 B, HT 9b .1's illegible sign (`WA-JA-PI-[?]`: GORILA V 71's count, which Younger's hyphenated `-[ ]` places in the word); KN Zc 6's line breaks as GORILA IV 121 and the record's transcription print them; KAM Zb 1's parsedInscription writes its token's three lacunae for two divider glyphs (decision Q2 A of 2026-10-21); the three token lists of the eleven records that hold another record's signs a second time are emptied, each keeping its record, its flags and the site's glyph strings (the user's decision of 2026-10-23 for KH 79; decision Q1 A for HT Wa 1733, KH Wc 2096, 2091, 2092 and 2089, PE Wy 5, KN Wb 50 and 51, MY Zf 1 and FO Zc 1); MY Zf 2's transliteration and gloss, which held the Linear B glyph U+10041 itself, take the label AI (decision Q2 A); KN Wa 51's MI becomes the editions' unread sign `[?]` (the first edition prints vestiges and offers MI only as compatible with them, Younger prints an unread sign; MI is an open variant). 24 corrections in 18 records, each record naming the classes applied before G5; every G5 record ends with its three token lists in step | R734 (`analysis/r734_corrigenda_duplicates_errata.py`: GORILA I-V pages, Younger, Hallager 1995, Palaima 2003, the records' own fields and pictures; the user's decisions of 2026-10-23 and of 2026-10-24, Q1-Q7) |
| G6 | PR #14's final build (23 commits, head a527928; *2026-11-08: the pull request has since gained the optional commits 24 and 25, head c8c0eb1, which step G6 and R735's census do not read; 2026-11-20: and the optional commit 26, head df5ad1f, which writes the token and glyphs of IO Za 2 .2 as class G7 does; its gloss repeats the reading, where the layer keeps `I`; 2026-11-29: and the optional commit 27, head 5334b59, which writes HT 154 .1, HT 97b, LACH Za 1 and PK Za 27 as class G9 does, with LACH Za 1's gloss as class G10 has it*): the corrections it carries that LinA's rules admit and the layer lacked, with the user's answers of 2026-11-04 (Q1 B, Q2 A). The token lines of HT 97a, MI 2 and PH 28b as the editions' tabular rows and the record's own glyph strings set them (which settles R732's `token_lines` flags on MI 2 and PH 28b); MA 1a's check mark `*903` and `I-DU-WI`, and HT 96a's TE and NI, written apart, as both editions write them and GORILA V indexes them; PYR Wc 4's side b logogram, the site's `*829` (U+1076F), which Younger, the only edition held, records as unknown and the token lists omitted (decision Q3 a of 2026-10-21; it settles R732's `glyph_strings_only_sign` flag); ZA 6a .9-10 `I-SE-[?]`, the illegible sign that GORILA III 157's normalised copy and Younger count (decision Q1 A of 2026-10-21); HT 72 .1's lost sign hyphenated into the word both editions attach it to (`SI-VIR+[?]-[?]`); the lost or unread signs Younger prints in a word, in four records that only Younger edits (GO 2r .4 `[?]-SE`, IO Za 11 .b `I-NA-I-DA-[?]`, SY Za 12 `A-[?]`, SY Za 8 `JA-JA-[?]-[?]-[?]`; decision Q3 a with Q1 A of 2026-10-21); AP Za 2's parsedInscription without the two divider glyphs the token lists no longer hold (decision Q2 A of 2026-10-21); MA 4b's erased number in the transcription, 137 as both editions read it (the face stays out of the token lists and parsedInscription); and, by the answer Q1 B, the sign position both editions place where Younger reads an unread sign and GORILA writes the word into the break, a hyphen that GORILA V's index counts as a sign (V 137, item 2): SY Za 1 `JA-[?]`, ARKH 4a .4-5 `PI-TI-NE-A-[?]`, IO Za 2 .2 `I-[?]-[?]` (`I-DA-[?]` since class G7). The transliteration-only edits keep the glyph and the gloss, as R734 wrote HT 9b. By the answer Q2 A the layer keeps LinA's decisions where the build's commits 9-23 write a place otherwise. 18 corrections in 17 records, each record naming the classes applied before G6; every G6 record ends with its three token lists in step; HT 96a then equals the final build | R735 (`analysis/r735_pr14_final_errata.py`: PR #14's final build (sha256 cf741f03..., git blob cde28194..., read through `LINA_PR14_FINAL_BUILD`), GORILA I, III, IV and V pages, Younger, the records' own fields, glyph strings and pictures; the user's decisions of 2026-10-21 and the answers of 2026-11-04, Q1 B and Q2 A) |
| G7 | what R736's census of Younger's bullets found, by the user's decisions of 2026-11-15: IO Za 2 .2's last word reads `I-DA-[?]`. DA is the second sign in GORILA V 19 (no dot) and, in the last state of his page, in Younger (underlined: doubtful); the page that the site copied had two unread signs after I. The token takes DA in its glyph and its transliteration, both glyph strings take it before the site's mark of the illegible sign, which now stands for the third sign, and the gloss stays the site's ("I"). It settles R731's open variant. R737's other five decisions change no text (see the annotations below). 2 corrections in 1 record, which names the classes applied before G7 and ends with its three token lists in step | R737 (`analysis/r737_younger_census_errata.py`: GORILA V 19, read again on the page, and V 188's index; Younger's page as the Wayback Machine holds its last state, a local input of R736's; the user's decisions of 2026-11-15) |
| G8 | the element that both editions print as not read at four complex signs, written in the layer's notation for a lost element of a complex sign, `+[ ]`, as R730's step G2 wrote it at TY 3a (the lead's decision of 2026-11-23; the user's answer of 2026-11-22 left the token form to the lead): KH 8 .3 `VIR+[?]+[ ]` (GORILA III 33: A 100/102 with a bracketed dot in ligature, 'non identifiable'; GORILA V's A 567, 100/102+[·]; Younger `VIR+[•][`), MA 6 a.1 `HIDE+[?]+[ ]` (GORILA I 275: two short strokes on top of AB 180, traces with no bracket; GORILA V's A 599, 180+[·]; Younger `]*180+[•]`) and MA 6 c.1 and c.2 `HIDE+[?]+[ ]` (GORILA I 277: an empty bracket in ligature). The `[?]` is part of the site's name of the sign; the `+[ ]` is the element. Only transliteratedWords changes: the glyph, the gloss and both glyph strings stay, as at TY 3a. R737's three `lost_element_not_in_label` flags are withdrawn. 4 corrections in 3 records, each naming the classes applied before G8 | R738 (`analysis/r738_lost_elements_errata.py`: R737's flags, which were checked on the pages in R737; the review of R738 read GORILA III 33, I 275, I 277 and V p. XXV again; the user's answers of 2026-11-22 and the lead's decision) |
| G9 | where the printed edition and the last state of Younger's page agree against the record, by the user's decisions of 2026-11-25 on R739's census: HT 154 .1 `*21F[` for TI (GORILA V 75's corrigendum, where GORILA I 243 had TI, underdotted; V 176's index; Younger `QIf-[`, underlined), which settles R734's open variant; PK Za 27 a lacuna and a divider before JA-SA-SA-RA-ME, a divider after it, and `U-NA-KA[` for the whole word U-NA-KA-NA-SI (Knappett, Del Freo and Zurbach 2017, 73-80, and Younger's `a-b:] • JA-SA-SA-RA-ME • U-NA-KA-[`: the edition's restoration of NA-SI, which neither prints in its text, is an open variant; the line break stays after the new divider, at the word boundary nearest the corner, as since class G2; the gloss of the fragment is the site's at PK Za 20); LACH Za 1 `]MI` (a lacuna before MI in the glyph) and `SE` and the fraction `³⁄₄` for the word SE-JE (Finkelberg, Uchitel and Ussishkin 1996, 197-198; Younger `]MI* RI-DA-U`, the logogram SE and the fractions J E); HT 97b `SA`, `*332` and `¹⁄₄` for SA-RA₂ (GORILA I 159 and V 73, 196, 301 and 317; Younger "the reading that GORILA draws"; the record's own transcription), which settles R732's open variant. Glyphs, transliterations and glosses follow, and both glyph strings (HT 97b: parsedInscription alone). The layer does not mark the editions' doubt (underdots, question marks). 9 corrections in 4 records (one of the nine rows, LACH Za 1's token 0, shows the label, MI before and after: the glyph token gains the lacuna, and the label changes in class H's row), none of which an earlier class touched; every G9 record ends with its three token lists in step | R740 (`analysis/r740_younger_later_text_errata.py`: GORILA I and V pages, the two first editions, Younger's pages as the Wayback Machine holds their last state (local inputs of R736's); the user's decisions of 2026-11-25; the round's data review, after which the restoration at PK Za 27 is not written) |
| G10 | the user's answers of 2026-11-29 to R740's questions, and four editions newly read: LACH Za 1's `]MI` glossed `MI`, its label, for the site's "liquid?" (the first edition reads the sign as the last syllable of a word; the user's answer 5); DRA Zg 1 `DA-DU-*301-[?]-[?]` for `DA-DU-*301[` (Fol and Schmitt 2000, 60-61, the record's own source: five signs on a reel that "was completely preserved", the last two there and not read; a second lacuna in the glyph) and THE Zb 15 `SE-*332 \| 2` for `RE-SA \| 2` (Tzachili and Karnava 2016, 33, "tentatively"; Maffre 1972, the first edition, gives no reading), each the lead's decision on the user's answer 3; PE Zb 7 .b `JA-WA-VIR+[?] \| [?]` for `JA-WA-PI \| 1` (Hallager 2012, 270-271, `JA-WA-100/102 [•]`, and the last state of Younger's page; `VIR+[?]` is the layer's name of A 100/102) and PE Zg 6 a divider after each word and a lost line after the second ruling, eleven tokens for seven (Hallager 2012, 267-268, and Younger's later text print the two dividers and "inf. mut."; the layer writes a text broken below as a lone lacuna on a line of its own), the lead's application of R740's rule to an edition newly at hand; THE Zb 5's lone `JE` glossed `JE` for the site's "3/4" (Younger: "sign, not fraction"; the lead's addition after the round's data review); and, by the lead's decision on the user's answer 4, the four tokens `OLE \| *307 \| 1 \| ¹⁄₂` move from PEZg5 to PEWy5, whose support becomes 'Nodule' (Hallager 2012, 267: "an inscribed nodulus(?) without seal impression"; the list's class W), and PEZg5's token lists are emptied (see the duplicate records below). The layer does not mark the editions' doubt. 14 corrections in 8 records: 13 change text, and one is PE Wy 5's support, the first field outside the five text fields that a round of the layer changed on its own reading of a source (step G11 changes fifteen more, step G12 three and step G13 115; step M's 53 supports are the site's later values); every G10 record ends with its three token lists in step | R741 (`analysis/r741_first_editions_errata.py`: Fol and Schmitt 2000, Tzachili and Karnava 2016, Maffre 1972, Hallager 2012, Michailidou 2000-2001 and Pelon 1995, local inputs; Younger's pages as the Wayback Machine holds their last state; the user's answers of 2026-11-29 and the lead's decisions on them, named in the module's table DECISIONS; the round's data review) |
| G11 | the user's answer 3 of 2026-11-30 to R741's questions: the metadata that sources read in the round correct, and the glosses of broken lone signs. Fifteen fields outside the text in thirteen records, the layer's first corrections of `site` and `context` on its own reading of a source and its second to tenth of `support`: PE Zg 6's support 'Clay object' for 'Stone object' and its context MMIII, which was empty (Hallager 2012, 267 and 269: "a terracotta rod", "the only pure MM III deposit from Petras"; Del Freo and Zurbach 2011, Younger and the excavator have a tablet, and the value takes the material and no side between rod and tablet); DRA Zg 1's support 'Clay object' and its site 'Drama', which was empty (Fol and Schmitt 2000, 56-57: "a pierced clay reel"); THE Zg 5's support 'Clay object' (Michailidou 2000-2001, 9-10: a sherd, "a genuine ostrakon"; the first edition, Michailidou 1992-1993, is not held); LACH Za 1's site 'Tel Lachish' for 'Larani' (Finkelberg, Uchitel and Ussishkin 1996, 195); PE Ws's and PH Wy 42's support 'Nodule' for 'Tablet' (Younger's page alone: "PE Ws, nodule unspecified"; "Wy = miscellaneous nodules (KN Wy 43; PE Wy 5; PH Wy 42; KAST Wy 1)"; no source has a tablet, and PE Ws's identity is not established; the first edition of the Petras inscriptions glosses the class Wy as "miscellaneous inscribed Linear A documents", which names no kind of object, Schoep 1998, 266 n. 92, names PH Wy 42 among "awkward documents, previously classified as roundels" that were given categories of their own, and GORILA II has it among the roundels: whichever kind each piece is, it is no tablet); MA Zb 15's context MMIII, which was empty (Pelon 1995, 585); PE Wy 5's context LMIB, which was empty (Hallager 2012, 267; Mavroudi 2012, 227; the first edition, Tsipopoulou and Hallager 1996, 18, found and read in this round); and five fields that the round's data review found: TRO Zg 1's, TRO Zg 2's, KY Zg 1's and TY Zg 1's support 'Clay object' (Fol and Schmitt 2000, 59: "two clay spindles"; GORILA IV 166: "Peson en argile"; GORILA IV 170: "Statuette en argile") and PETS Wc's site 'Petsophas' for 'Petras' (Younger's heading alone). The values 'Clay object', 'Drama', 'Tel Lachish' and 'Petsophas' are new to their fields; no `findspot` is filled. Seven glosses (translatedWords alone): the broken lone signs HT 56a `SA[`, HT 108 `JU[`, HT 113ter `]MI[`, IO Za 3 `AU[`, KH 1 `]JE`, KH 50 `]JE` and KN Zb 4 `]JU` take their label for the site's gloss of the lone sign ("flax", "flour", "liquid?", "pig", "3/4", "3/4", "flour"): GORILA and Younger print the sign in a broken sign-group, or as a syllabogram that no source takes for a fraction. Each is the lead's decision and can be struck. 22 corrections in 20 records; no token changes, and no earlier class's row moves | R742 (`analysis/r742_metadata_errata.py`: GORILA I to V and three papers that the site serves, the first editions of DRA Zg 1 and LACH Za 1 and Schoep 1998 (BSA 93), Hallager 2012 and Mavroudi 2012, Michailidou 2000-2001, Pelon 1995, Del Freo and Zurbach 2011, the first edition of the Petras inscriptions and Younger's pages as the Wayback Machine holds their last state, local inputs; the user's answer 3 of 2026-11-30 and the lead's decisions on it, named in the module's table DECISIONS; the round's data review, which found five of the fields) |
| G12 | the user's answer 4 of 2026-12-06 to R742's questions: the first edition of the Petras inscriptions read whole, and the remaining doubts about fields outside the text. Two texts: PE Zb 3's one token of eleven signs becomes the two sign groups and the ligature that the first edition (Tsipopoulou and Hallager 1996, 34) and Younger have, `A-KA-RA`, `KI-TA-NA-SI-JA-SE` and `VIR+[?]+ZA` (the glosses are the labels; no glyph string changes); PE Zc 4, which held two readings of the same two painted signs as text, `]A-JA[ ≈ ]JA-SI[`, takes the one that the edition holds most likely, `JA-SI`, in its three token lists and in both glyph strings. Three fields outside the text: AN Zb 1's site 'Anemospilia' and IN Zb 1's 'Inatos', both empty before and new values of the field, each from the paper that the record's own link opens; PK Zg 22's support 'Clay object' for 'Stone object' (the record's own pictures are the first edition's pierced clay disc). Five records, six rows; PE 1's and PE 2's tokens are not changed, since the first edition and Younger differ there, and no earlier class's row moves | R743 (`analysis/r743_petras_first_edition_errata.py`: the first edition of the Petras inscriptions, the papers that the site serves for AN Zb 1, IN Zb 1 and PK Zb 24, GORILA IV and V, CMS XI and XII and Platon 1957, Del Freo and Zurbach 2011 and Younger's pages as the Wayback Machine holds them, local inputs; the user's answer 4 of 2026-12-06 and the lead's decisions on it, named in the module's table DECISIONS; the round's data review, six rounds before the layer was first written and three before it was built again) |
| G13 | four of the seven questions that R743 and R744 left open, decided on the user's side on 2026-12-20, on the lead's recommendations, after the user's own words "Lina: you decide."; what the lead decided within the round, after reading the sources, the module's table DECISIONS names as the lead's, and each row can be struck. Fields outside the text, 115 in 109 records. The field `context` of 102 records, empty until then, takes the period that R744's dating table (`reports/r744/dating.tsv`, pinned by R744) reads for the record from Younger's page: 81 from the head of the record's entry and 21 from the statement that stands over the section of Zakros ("LM IB context."); LMIB 53, MMII 26, MMIII 18, LMIA 3 and MMIIIB 2, each a value that the field has, so that the step adds no value to it. Such a period is one source's statement of a find context, and no date is established by it. The table has a period for 119 records whose field is empty, and seventeen are not written, by the rule of R743's flags (a context is written only where a source gives it without reserve and in a value of the field) and the round's own condition that no edition held has the piece out of its context: the fourteen rows that the table marks as doubted (Khania's eleven, by the statement's "presumed"; KN 2, KN 28a and KN 28b, by a question mark in the head), KN 49 (MM IIA is no value of the field) and KH 94 and KH 99 (their first editions have them out of context, in deposits whose periods are no values of the field either). The six records of ARKH 1, ARKH 3 and ARKH 4 are written with Younger's LM IB, which the site wrote on the four other records of the seven tablets; three sources held name three dates for the tablets, and all ten records carry an open variant on the period. The field `site` of the twelve records named ARKH becomes 'Arkhanes' (GORILA III heads the tablets' section "1. ARKHANÈS", and Younger's page has the heading ARKHANES) and that of ARG Zg 1 'Argos' (Younger's heading ARGOS), two new values of the field, for the site's 'Arkhalkhori', which the two axes AR Zf 1 and AR Zf 2 keep. Five texts of Phaistos, of the twelve documents that GORILA V's index reduces to their signs, asserting no sign group and no direction of reading in them (V 138). PH Wc 46 held `*328-E`, `≈` and `TI`: a syllabogram joined to `*328`, the site's token between two readings, and a TI that no source held has; it takes the sign and the fraction that GORILA V's index and Younger have, `*328` and `¹⁄₄`, in its three token lists and in both glyph strings. Four records that joined by a hyphen signs that the index enters singly and that Younger sets apart or divides otherwise are parted, the order of their tokens kept: PH 13 a into `HIDE+[?]` and `*328` (the break mark stands after the sign 328, where GORILA I 303's copy has it, so that parsedInscription changes), PH 13 c into `]TE` and `ZU`, PH 12 a into `VIR+[?]`, `*339` and `HIDE+[?]`, and PH 9 b into `*412-VS` and `VIN`; a join or a spacing that one witness has and another has not, and an order of the signs that one witness alone gives, are open variants. PH 13 c is the lead's addition to what was decided, and PH 9 b an independent reviewer's find. Of the five records that held a token `≈` of its own, PH Wc 46 loses it; TRY Zb 1, ARG Zg 1, CR Zg 3 and TEL Zb 1 keep it. 122 corrections in 110 records (102 rows of kind context_metadata, 13 of site_metadata and seven of the five text records), each row of a field asserting the old value and each record naming the classes applied before G13; every G13 record ends with its three token lists in step, and no earlier class's row moves | R746 (`analysis/r746_dates_sites_phaistos_errata.py`: R744's dating table; GORILA I to V, the first editions of KH 94 to KH 96 and of KH 97 and KH 99 and the book on Archanes that R743 read, files that the site serves; Del Freo and Zurbach 2011; Younger's page in both of its archived states; all local inputs, which no part of the module's main() reads; the decisions of 2026-12-20 and the lead's within the round, named in the module's table DECISIONS; the round's data review, which began with an independent reviewer's own reading of the sources) |
| H | damage recorded only in the glyph field made explicit in the transliteration of 606 syllabic tokens (607 on R741's and R742's layers, where PE Zc 4 had two broken words for one; 608 on R740's layer, 607 on R735's to R738's layers, 613 on R734's, 615 on R732's, 607 on R731's; 716 on R730's layer, where step H also bracketed logograms); since R731 restored signs at a restoration edge are written with edge brackets; since R732 a token whose only damage mark is a lost sign's `[?]` takes the edge marks its glyph's lacunae call for (11 tokens; 10 before R735); R734 keeps R732's rule (step G5 removes the rows on KH 79 and HT 9b, and moves HT 128a's MA-RI[ three tokens on), and so does R735 (after step G6 six tokens that now end with `[?]` lose their row, at ZA 6a, SY Za 1, ARKH 4a, IO Za 11, SY Za 12 and SY Za 8; GO 2r's `]SE[` becomes the edge mark `[?]-SE[`; and HT 97a's `]A` moves from token 41 to 40); R737 keeps it too, and step G7 moves no row (IO Za 2's last token ends with `[?]` before and after); so does R738, and step G8 moves none (the four tokens are logograms, which the rule does not mark); R740 keeps it as well, and step G9 moves three rows (HT 154 .1's row goes, since G9 writes `*21F[` itself; LACH Za 1's `]MI` and PK Za 27's `U-NA-KA[` come); so does R741, and step G10 moves one row (DRA Zg 1's `DA-DU-*301[` goes: the token now ends with its unread signs' `[?]`); and so does R742, whose step G11 changes no token and moves no row; R746 keeps it too, and step G13 changes one row (PH 13 c's `]TE-ZU` becomes `]TE`), so that the count stays at 606 | R709 part D census; R731 (the rule and the notation, by the user's decisions of 2026-10-18); R732 (R732-04, with the sceptic's correction) |

**Who reported them first.** The 53 supports of step M and HT 119 (step D) had been reported at lineara.xyz by D. F.
Gurdzhi (there "deemkeen"; issue 6, pull requests 7 and 8), and of the five numerals of step E HT 127b by imafukka and
HT 107, HT 67, HT 131b and TY 2 by rizitis (issue 9). lineara.xyz had mended all of them by July 2026.

For class A:
- Two adjoining word fragments become one damaged word, e.g. `A-DU-[?]-ZA` for the old `A-DU | ZA`.
- A fragment on one side only becomes `X-[?]` or `[?]-Y`.
- With no fragment, the divider becomes `[?]`.

**Damage conventions in `transliteratedWords`** (since R731; the user's decisions of 2026-10-18 and, since R732, of
2026-10-21):
- `[?]`: an illegible or lost sign inside or beside a word. PK Za 11's two lost signs are written `[?]-[?]`
  (`A-DI-KI-TE-TE-[?]-[?]-RE`; step G3, by the user's decision 5 of 2026-10-18). Since R732 (decisions Q1 A and Q2 A)
  the layer writes one `[?]` per lost sign wherever R732 read both editions' count: HT 128b, TY 3a, KN Za 18 (twice),
  HT 122a, HT 135b, MI 2, HT 115b, HT 62 .1, THE Zb 13 (`KA-A-SI-[?]-[?]-TE`, two signs in the first edition's
  distortion) and ARKH 4a (`A-[?]-[?]-JU`), and, by decision Q3 a, Younger's counts at IO Za 11 and IO Za 12. The `[?]`
  is hyphenated into the word the editions attach it to, or is its own token where they set it apart (KN Za 18's last
  group, KN Za 19); an unread sign Younger prints in a group is written the same way (KAM Zb 1 `[?]-[?]-[?]`, SY Zb 7).
  The counts are a sample, not a census: elsewhere step H writes one `[?]` per lacuna of the glyph field and step A one
  per detection, and such a `[?]` may still stand for more than one sign; a `[?]` for a gap of unknown length stays
  where neither edition counts (PR Za 1's `TA-NA-SU-TE-[?]-KE`; PK Za 12, Younger "2?"). KN Zc 6's `[?]` is one sign,
  GORILA's s.8, with s.7 read as U after Younger. Since R734 HT 9b's `WA-JA-PI-[?]` counts GORILA V 71's illegible
  sign (decision Q6 B), and KN Wa 51's `[?]` is the editions' unread sign. Since R735 (step G6) ZA 6a's `I-SE-[?]`
  writes the illegible sign that GORILA III 157's normalised copy and Younger count, HT 72's lost sign is hyphenated into
  `SI-VIR+[?]-[?]`, and four records that only Younger edits write the signs Younger prints in a word (GO 2r `[?]-SE`,
  IO Za 11 `I-NA-I-DA-[?]`, SY Za 12 `A-[?]`, SY Za 8 `JA-JA-[?]-[?]-[?]`). By the user's answer Q1 B of 2026-11-04,
  where Younger reads an unread sign and GORILA writes the word into the break, a hyphen that GORILA V's index counts as
  a sign (V 137, item 2), the `[?]` is written too: SY Za 1 `JA-[?]`, ARKH 4a `PI-TI-NE-A-[?]`, IO Za 2 `I-[?]-[?]`.
  Where GORILA prints the break alone (MI 2 .1) the layer keeps it, and Younger's sign is an open variant. Since
  R737 (step G7) IO Za 2's word is `I-DA-[?]`: its second sign is the DA that GORILA V 19 prints and that Younger
  reads in the last state of his page, and its `[?]` is the third sign position of the answer Q1 B. Since R741 (step
  G10) DRA Zg 1's `DA-DU-*301-[?]-[?]` writes the two signs that its first edition sees on the reel and does not read.
- **Uncounted gaps** (since R734, decision Q4 A): the five gaps inside a word whose length the edition that the record
  follows does not give keep one `[?]` each (PR Za 1 token 0, PK Za 12 tokens 7 and 9, KH 94 token 6, PE 2 token 5), and
  their records carry an `uncounted_gap` flag that names the tokens and the editions' notation. A reader cannot tell
  such a `[?]` from one lost sign: the distinction lives in the flags only, and no reader moves. Two of the five have a
  published one-sign reading (Davis 2011 at PR Za 1, GORILA IV 38's apparatus and Younger's commentary at PK Za 12
  token 9). At PE 2 the first edition, read for R743, does count: four signs in the gap, in two sign groups. The
  record keeps Younger's one group and its one `[?]`, the flag says what the edition counts, and the difference is an
  open variant.
- Since R732 a lacuna token that is only a bracket of a lost sign is no token (its glyph joins the `[?]` token; 11 in 10
  records); a bare lacuna token that also stands for a break the editions print stays (KH 91's token 2, and HT 72's,
  token 1 since R735 joins its lost sign to the word), as does KN Wc 43's token 0 (flagged: side a's vestigia or the
  bracket of side b's lost sign).
- `]` at the start of a token: the text is broken before the word, which may have lost its beginning.
- `[` at the end: broken after the word, which may have lost its end.
- `[` or `]` inside a hyphenated (syllabic) token: the edge of a lacuna that the editions fill with restored signs. `[`
  follows the last read sign before the restored signs, `]` precedes the first read sign after them, as Younger and
  GORILA V's index write restorations: IO Za 2's `JA-SA-SA-RA[-ME` (ME restored) and `U-NA-KA-NA-]SI[` (U-NA-KA-NA
  restored), IO Za 9's `JA-SA-SA[-RA-ME`, TL Za 1's `I-PI-]NA-MA`. The restored signs are written, but were not read
  on the object. 11 tokens in 8 records (IO Za 2, IO Za 9, IO Za 14, IO Za 15, IO Za 16, SY Za 3, SY Za 8, TL Za 1);
  with ZA 11a's damaged space (`[-]`, below), step H writes 12 such forms in 9 records.
- Since R732 (R732-04) a token whose only damage mark is a lost sign's `[?]` also takes `]` where its glyph starts with
  a lacuna and the token does not start with `[?]`, and `[` where its glyph ends with one and the token does not end
  with `[?]` (11 tokens in 11 records since R735, which adds GO 2r's `[?]-SE[`; 10 before; e.g. ZA 4a `]PI-[?]-SE[`, KH
  7a `]NE-[?]-KI`, PK Za 9 `]JA-U-PA-MA-I-DA-[?]-DI[`); every other part of such a token must be one of the signs step H
  marks (below, NI included), and `+` tokens are excluded. The notation cannot show a break the editions print before a
  leading `[?]` or after a final `[?]` (KN Za 18 token 0, MI 2, IO Za 13, HT 135b and KH 90's opening breaks, HT 122a's
  and HT 49a .3's closing ones, and since R735 the closing ones after the final `[?]` that step G6 writes at ZA 6a, SY
  Za 1, ARKH 4a, IO Za 11, SY Za 12 and SY Za 8).
- `+[ ]` in a complex sign (a `+` token): an element the editions print as lost (e.g. TY 3a `NE+KI+[ ]`, `*401+[ ]`);
  `+[?]+`: an unread element (KH 94 `QA+[?]+PU`). The labels `VIR+[?]` and `HIDE+[?]` are the site's names of the
  plain signs A 100/102 and AB 180, and their `[?]` is no lost sign. Where the editions have those signs with an
  element in ligature that is not read (KH 8 .3; MA 6 a.1, c.1 and c.2) the layer writes it after the name, as at TY
  3a: `VIR+[?]+[ ]` and `HIDE+[?]+[ ]` (step G8, R738; on R737's layer the token was the plain name and a
  `lost_element_not_in_label` flag said so). Since step G12 (R743) the name also stands in ligature with a read sign,
  at PE Zb 3: `VIR+[?]+ZA` (the first edition's AB 100/102+17), where `+[?]+` is no unread element either. Since
  step G13 (R746) each of the two names is a token of its own at PH 12 a, and `HIDE+[?]` at PH 13 a, where the site had
  joined them to other signs by a hyphen. `+[ ]`
  stands for an element that GORILA V's list of complex signs
  prints as lost, `[ ]`, and for one that it prints as not identified, `[·]`: 17 tokens (13 before R738). The
  analysis scripts do not all read the two brackets as the layer names them: under R547's damage rule, which R559
  and R572 share, `+[ ]` is damage and `+[?]` an unidentified member of a ligature; R555's line tables count a
  `+[ ]` token as a clean type.
- `[-]`: a damaged space between two read signs, which may have held a divider (ZA 11a's `DI-DI-KO-RA-ME[-]TA₂`).
- Marks are written per token, and a bracket's scope ends with its token: SY Za 3's `A-TA-I-*301-WA[-JA` opens a
  restoration that no later token closes (the token lists lack Younger's ]•-•-• and [•] TE).
- Step H adds these marks to syllabic tokens only: a multi-sign token whose every part is one of lineara.xyz's 59
  syllabic values or a sign written by number, a single syllabic value other than NI (alone, NI is the fig logogram),
  and three signs written by number that GORILA prints inside a broken sign group (PH 15b `*357`, PH 17a `*359`, PH 26
  `*314`). On R730's layer step H also bracketed single logograms whose labels passed R710's sign test (GRA, OLE, NI read
  as FIC, signs written by number); R731 withholds those marks (107 on its build, 110 on R732's, 111 on R734's,
  R735's, R737's, R738's, R740's, R741's, R742's and R743's: HT 128a's new GRA; 112 on R746's: the break after PH 13
  a's `*328`, which step G13 sets apart from the hide sign) and no longer writes
  `[?]` at a restoration edge: of R730's 24 rows with a `[?]` inside a word, 11 were restoration edges and 1 ZA 11a's
  damaged space (now written as above), 3 joined fragments the editions print apart (now separate tokens) and 9 are
  lost signs, which keep `[?]` (KH 94, KN Zc 6, KN Ze 44, PE 2, PK Za 12 twice, PR Za 1, THE Zb 13, TY 2). Since R732
  step G4 writes THE Zb 13's and TY 2's `[?]`, and step H's lost signs inside a word are the other seven (KN Zc 6's at
  token 7, once R732-05 sets its first group apart); R735, R737, R738, R740, R741, R742, R743 and R746 move none
  of them.
  build(with_r731=False) rebuilds R730's layer, build(with_r732=False) R731's, build(with_r734=False) R732's,
  build(with_r735=False) R734's, build(with_r737=False) R735's, build(with_r738=False) R737's, build(with_r740=False)
  R738's, build(with_r741=False) R740's, build(with_r742=False) R741's, build(with_r743=False) R742's and
  build(with_r746=False) R743's.
- Numerals, logograms and fractions keep their damage in the glyph field (`words`) only, as CYP, VIN and OLIV always
  did. The glyph field cannot tell a restoration edge from a lost sign (both store one lacuna), and its lacunae do not
  count signs (a double lacuna stands for one lost sign in step A's merge at KN Za 10, for two at PK Za 11): the labels
  tell them apart, and since R732 they count the lost signs where the editions agree.

**Duplicate records** (since R734; the user's decision of 2026-10-23 for KH 79, decision Q1 A of 2026-10-24 for the
others): a record that holds another record's signs a second time keeps its record, its flags and the site's glyph
strings, and its three token lists are empty; a `duplicate_record` flag names the record that keeps the text (KH 79's
`duplicate_record_emptied` follows R732's flag). Emptied: KH 79 (KH 79+89 keeps it), HT Wa 1733 (HT Wa 1845+1733), KH Wc
2096 (KH Wc 2044), KH Wc 2091 and 2092 (KH Wc 2059), KH Wc 2089 (KH Wc 2088), PE Zg 5 (PE Wy 5; until R741 PE Wy 5, kept
by PE Zg 5), KN Wb 50 and 51 (KN Wa 50, 51), MY Zf 1 (MY Zf 2) and FO Zc 1 (ARKH Zc 8). Every legible sign of an emptied
record is in its keeper's tokens, except MY Zf 1's A 529 (SI+SE, Owens 1999), which MY Zf 2 records as an open variant
of its AI. The layer has 25 records with empty token lists (14 before R734; 1,696 records with tokens). An emptied
record's parsedInscription and transcription keep the site's text, an exception to decision Q2 A, so a census of glyph
strings against token lists must skip these eleven records. Since R741 (R741-07, the lead's decision on the user's
answer 4 of 2026-11-29) the record PE Wy 5 holds the text, in R734's two-token form of the user's decision Q3 B (PE Wy 5
is the name under which Del Freo and Zurbach 2011 list the document and to which Younger's last state moves it), and PE
Zg 5 is the emptied record of that pair; PE Wy 5's support is 'Nodule' (Hallager 2012, 267: "an inscribed nodulus(?)
without seal impression"), the first field outside the text that a round of the layer changed on its own reading of a
source. Since R742 (step G11) its context is LMIB, as PE Zg 5's is (Hallager 2012, 267; Mavroudi 2012, 227; the first
edition, Tsipopoulou and Hallager 1996, 18). R742 found and read that edition for this record: its entry is headed "PE
Wy 5", it calls the object "Nodulus?", it reads three signs and a numeral, the two first signs apart, as the record has
them, and at the entry its editors doubt that the incisions are an inscription and then decide that they are, which a
flag of the record now tells.

A token with any of `[`, `]` or `?` is not a clean word. The glyph field keeps its lacuna characters, so the standard
damage filter (R687/R692/R698) behaves exactly as on the baseline. Transliteration-only readers see what step H writes:
since R731 they read the withheld logograms as the baseline does (on R730's layer R558 counted HT 24a's `*559[` as
damaged). The sign reader's scorer passes `OLE` and `GRA` as gold signs with or without a bracket (its own sign test),
and keeps a restoration form's signs as gold signs (`tools/signreader/scoring.py`).

**Record annotations:** every changed or annotated record has an `r710` key:
- `corrections`: the classes applied to it;
- `open_variants`: R654 decisions left open, with the baseline reading, the alternative and the source; **recorded,
  not applied**. In R654's to R732's variants "baseline" is the frozen baseline's reading (a `layer` entry gives the
  layer's reading where a step rewrote it; R732's HT 96a .3 describes the layer's split). R734's variants give the
  reading the layer keeps at the locus, naming an earlier correction in parentheses where one applies (e.g. HT 49a
  token 13 "SU-[?] (R732's correction of SU-KI)"); where that reading is a correction, the frozen baseline's reading
  can be the alternative (HT 6b token 7 MA-RI-RE-I, HT 10a token 21 14, THE tab.4 token 0 CAPRA, KN Wa 51 token 0 MI).
  - R728 adds MA 4a's HIDE+SA+L 53 / 63 (PR #14's commit 8 reads 63; GORILA and Younger read 53).
  - R729 adds eight, in six records. Upstream lineara.xyz 9c81beb splits `*304+PA` from the sign beside it in six
    records. On the roundels and nodule HT Wc 3016, 3017, 3020 and HT Wa <1021bis> the layer keeps one token (the
    user's decision of 2026-10-12), because GORILA V 287 numbers each pair as one complex sign (A 630, A 625, A 631)
    and the baseline writes five other complex signs of GORILA V 286 that have no code point as one token each
    (SI-CYP, TA₂-CYP, `*304-CYP`, `*306-CYP+E`, `*348-CYP`). HT 127a and HT Wa 1020 keep one sign group, as GORILA
    prints them. R729 also records HT Wc 3017b's possible divider and HT Wa <1021bis>'s second sign (`*316+D` in
    GORILA, CYP+D in Younger). Since R730 the layer writes every one of these complex signs with `+` (`SI+CYP`,
    `TA2+CYP`, `*304+CYP`, `*306+CYP+E`, `*348+CYP`, `*304+PA+CYP+D`, `CYP+D+*304+PA`; the user's decision of
    2026-10-14), still as one token, and R730 adds a `layer` entry with that reading to the six variants on the four
    roundel and nodule records.
  - R654 files GO 2's variant, which covers both faces, under "GO2r/GO2v", which is not a record; since R729 it is on
    GO2r only. Its alternative's word order, and those of KN Za 10 and KH 104, come from R635's sort by a column of
    SigLA's extraction that is not a line number; a `note` gives SigLA's own order (on GO 2's verso, and for KN Za
    10's word order, it equals the baseline).
  - Where step A, F or H rewrote a variant's locus without settling it (AP Za 2, PK 1, PE 1, PE 2), a `layer` entry
    gives the layer's reading and what the editions print; since R730, AP Za 2's entry is R730's (step H, the two
    fragments read apart). PE 1's variant stayed open until R743, for the first edition had not been consulted; read
    for R743, it settles the segmentation (`resolved_variants`, below), and the strokes after RE and after NA, which it
    prints and draws as dividers, are a new open variant.
  - R730 adds 20 in 19 records, readings the printed pages do not settle: GORILA against Younger (or SigLA) at HT 33,
    HT 45b, KN 2, KH Wc 2117, KH 14, KH 7a (GORILA V 78's corrigendum), TY 3b, and PH Wc 37, 39 and 40 (one sign group
    across the two faces in GORILA V's index; at PH Wc 40 GORILA and SigLA also read *320-*320-MA where the layer has
    TI-TI-MA); the first edition against Younger at KH 94 .2-.3; the dividers that only GORILA prints in HT 24a (.1,
    .4, .5), HT 14 .3, HT 16 .4 and HT 121 .1; HT 27b .6 (GORILA I 51 prints nothing between VIN and GRA); TY 3a's NE
    apart from KI+[ ] (GORILA I 327's tabular copy; the group spans two lines); KH 94's tentative A 510; and KH Wa
    1001/1002's first component (*317, or AB08 read A-KI-DA-RO). These are the disagreements R730 examined: GORILA V's
    other sign groups across two faces, and dividers beyond the records named, were not checked one by one. Where an
    earlier step or G2 rewrote the locus (TY 3a, KH 7a, KH 94, KH Wa 1001/1002), a `layer` entry gives the layer's
    reading.
  - R731 adds 28 in 26 records, readings the pages do not settle. Bullets that only Younger prints, dividers or unread
    signs: HT 28b .6, KH 12, KH Wc 2066, KH Wc 2070 and ZA 1a around `*516` (at ZA 1a before it), MI 2 .4, PH 12a, and
    HT 123+124a .8, whose divider he reads as erased. Dividers that only GORILA prints: HT 11b .1, HT 25b .1 and .3,
    MA 1a and MA 1b after `*47`, KH 88 .2 and KN 32b .2; and ZA 20 .2, where only Younger's `]•` supports the record's
    divider. HT 43 .2 (A 517 as one complex sign; 6 for 5); KN Zb 40's A-PA-KI-U-NA-A, one sign group across lines
    .1-.2 in GORILA V 168; IO Za 2 .2 (GORILA's I-DA[), HT 34's SI-*516 (Younger's lacuna between SI and I+[?]) and
    HT 140 .2 (Younger's [?]-SI-*118 | KA). At R731's own changes: PH(?)31a's lost element (NE+[ ] in GORILA, [ ]+NE
    in Younger), HT 73.2's numeral 1 (GORILA prints none), PK Za 11's last sign (GORILA DA, Younger RE), KH 103's
    first sign (SigLA's A548), PE Ws's E (set apart in Younger) and HT W 231c's divider (Younger's bare bullet may be
    an unread sign). Five carry a `layer` entry (PH(?)31a, PK Za 11, KH 103, PE Ws, IO Za 2). R731 also adds a `note`
    to three of R730's variants: HT 27b .6, whose `layer` entry goes (step H no longer marks GRA, and the layer reads
    the baseline's VIN | DIVIDER | GRA there), and HT 33 .2 and HT 24a, whose loci step G3 moved. On R731's layer
    there were 77 open variants in 70 records.
  - R732 adds 33 in 22 records, readings the pages do not settle. Dividers the editions do not share (R732-16, from
    R732's census of GORILA's normalised copies): HT 32 .1, HT 96a .3 and .5, PH 28b .1, KH 10 .3, PK Za 15, HT 49a .2
    and TL Za 1 face b, and KH 97a's comma (the first edition); TL Za 1 .2's U-NA-KA-NA[-SI. Readings the editions do
    not share (R732-17): HT 115a's RI-SU-MA-NU-WI, HT 97b's SA | *332 | E, KH 83's A 650 before 15, the OVISf of HT
    128b and HT Wc 3024, THE tab.4's two signs (Younger's OVIS against Boulotis 2008's ram and ewe, which the layer
    reads), SY Za 3's unread signs (Younger), HT 27b's VIN+GRA and VIN+SI (A 597, A 590), HT 10a's two entries,
    which Younger reads as erased, and PH(?)31b's b.4 and b.5 (GORILA's lost sign before RU, where Younger reads RI,
    and its break before A-MI-DA-O). TY 2's seven (decision Q5 A): Younger's ligatures (all nine groups, and his main
    reading at .3a) and GORILA's readings at .2b, .3b, .4, .5a and .5b. The two refuted glyph-string items, KO(?) Zf 2's
    QA and PH Zb 5's WI (GORILA V readings that the transcriptions store), and MA 6a's 35 against Younger's 45 (the
    sign-reader collation of 2026-10-21). Nine carry a `layer` entry (TL Za 1, THE tab.4 twice, TY 2 six times). R732
    also adds a `note` to KH 7a's R730 variant, whose `layer` entry goes (R732's edge mark writes `]NE-[?]-KI`). On
    R732's layer there were 108 open variants in 88 records.
  - R734 adds 89 in 71 records. GORILA V's corrigenda against Younger, the layer keeping its reading (22 in 20 records:
    SA-*315 for SA-RO at HT 9a, 17, 19 and 42+59, HT 49a .4's ]-*315, the breaks after numerals that only GORILA V
    prints at HT 27b .1, HT 122b .6 and KH 30 .2, HT 31 .1's I-TI-SA, HT 60 .2's two readings, HT 72 .1 without GORILA
    I's illegible sign, HT 94a .5, HT 103 .2 as one group, HT 154 .1's *21F, PK 1 .1 and .6, PH 7b .3's stacked
    fraction, HT Wa 1025's E, ARKH 3a .1's *120B, KH 6 .5 and .7, KH 73 .1's NI). Younger's letters KI+ME against his
    own number {*545} at HT 26b and HT 127b. The keepers of emptied records: KN Wa 51's MI (with a `layer` entry: the
    layer reads the editions' unread sign), MY Zf 2's A 529 and PE Zg 5's one-token OLE+*307 (R731's form, an
    OPEN_CONVENTION variant, decision Q3 B). Younger's commentary on HT 9b's traces. And, by the user's decision Q5 B,
    the readings an edition offers only as an alternative, as per-record OPEN_EDITION variants: 33 from the apparatus
    rows of GORILA V's corrigenda, 3 apparatus readings in rows of other classes (KN 22a, PH 19, KN(?) Wc 26) and 25
    converted from R732's sampled alternatives (R732's divider census among them); GORILA I-IV's own apparatus is a
    later census. On R734's layer there were 196 open variants in 146 records.
  - R735 adds one, in R734's form: MI 2 .1's `PU-[?]`, Younger's unread sign after PU, where GORILA V 57 prints the
    break and keeps the trace to its apparatus (OPEN_EDITION_VS_YOUNGER; a `layer` entry gives step H's PU[); the
    user's answer Q1 B adds none. R735 also adds a `note` to the inherited variants whose locus step G6 moves (MA 1a,
    MI 2, PH 28b, HT 96a, HT 72), and R731's IO Za 2 variant gives up its `layer` entry (step A's I-[?]) for a note on
    `I-[?]-[?]`; its alternative, GORILA's DA, stays open. On R735's layer there were 197 open variants in 146
    records.
  - R737 adds two, in R734's form (OPEN_EDITION), by the user's decisions of 2026-11-15: PE Zb 7 .b, where the last
    state of Younger's page reads JA-WA-VIR (100/102) [•] for the JA-WA-PI 1 of his page of 2019 and of the
    record (Hallager 2008, which he cites, is not held, and the text does not change without it), and CR Zg 3,
    where Younger prints `VINum+[•]/FIC` ("doubtful signs") and the record has `VIN ≈ NI ≈ VIN+RA`, whose
    third alternative is in no source held. R737 also adds a `note` to R732's SY Za 3 variant, which stays open:
    Younger's own page prints the run with no space and no hyphen at its three joints, so the site's copy hid no
    spacing, and his text does not say whether the parts are one group. R731's IO Za 2 variant is resolved
    (below). On R737's layer there were 198 open variants in 147 records.
  - R738 adds one (OPEN_EDITION_VS_YOUNGER), by the user's answer of 2026-11-22: SKO Zc 1's fragment B, where Younger
    reads `]QA-KI-TI[`, each sign underlined, in both archived states of his page, and the layer follows the first
    edition's `]QA-KI-ZU[` since step F (Perna, Kanta and Tyree 2005, 327: `]AB 16-AB 67-AB 79[`, each sign
    underdotted). The site's token before step F was QA-KI-TI. The site's copy of Younger's commentary lacks both
    lines of his transcription of that page, and R728's entry, which cites the edition and PR #14, says that no other
    reading is published: superseded. The text does not change. The variant's field `baseline` holds the reading
    that the layer keeps, as in R734's variants; in the variants of R729 to R732 and R735 that field holds the
    site's token, and the `layer` entry the layer's reading. On R738's layer there were 199 open variants in 148 records.
  - R740 adds eleven, by the user's decisions of 2026-11-25 and, for the last two, by the lead after the round's data
    review. Where Younger's later text reads otherwise than the record and the edition does not decide for him or is
    not held: HT 8b (*188 set apart as a logogram and a mark after PA₃: GORILA V 70's corrigendum against V's own
    index), KH 21 .3 (GORILA's numeral 100 and traces that may be DU, against his QE), PH 22a (his `E E[` against
    GORILA I 311's `]J J`), ZA Zg 34 (his double ax, A), MA Zb 15 (his `*405VAS+E?` against the record's vase sign
    with the fraction K, which is the text of another entry of his) and PE Zg 6 (his dividers after both words and
    'inf mut' for the second ruling). What the edition and Younger do not share in class G9's records: LACH Za 1 (the
    break after the fraction, J and E as one sign or two, the dividers), HT 97b (SA and *332 as one group or two) and
    PK Za 27 (the first edition's two restorations, `U-NA-KA[-NA-SI` and `U-NA-KA-NA[-SI`). And two where the first
    edition stands alone against the record and Younger prints no text, so that the round's rule allows no
    correction: DRA Zg 1 (five signs, the last two present and not read, where the record has a break) and THE Zb 15
    (tentatively AB 09-A 332 2, where the record has RE-SA 2). R740 also adds a note to six inherited variants that
    quote Younger's text of 2019 (HT 9a, HT 17, HT 19 and HT 42+59: he now prints SA-*315/RO; KH 94: the number is in
    his row; PE Zg 5: the name PE Wy 5 has sources), and R734's HT 154 variant and R732's HT 97b variant are resolved
    (below). On R740's layer there were 208 open variants in 157 records.
  - R741 adds four, in R734's form (OPEN_EDITION_VS_YOUNGER), the lead's, each the edition against Younger with no
    change of text: PE Zb 7 .a (Hallager 2012's one complete A, before which three strokes "must be considered
    accidental scratches", against Younger's break, which the record follows), PE Zg 6's second ruling (the edition's,
    which Younger's later text does not print), THE Zb 7 (Michailidou 2000-2001, 12: "A 318 - AB 08, or 41, or 27",
    where the record has A-JE) and THE Zb 5 (her A 318 against JE). Four of the earlier variants are settled by step G10
    (below); R740's MA Zb 15 variant is replaced in place by one that sets the first edition against Younger (Pelon
    1995: the record's fraction K is the edition's reading, Olivier's, and `*405VAS+E?` has no source among those that
    Younger's entry cites); R734's variant on PE Zg 5, R731-09's one-token `OLE+*307`, moves with the text to PE Wy 5;
    and R740's HT 97b variant gains a note (Tzachili and Karnava 2016, 34 with n. 11, take A 332 there for a syllabogram
    in a group, against GORILA's logogram). On R741's layer there were 208 open variants in 157 records.
  - R742 adds one, in the same form, the lead's, with no change of text: KH 50 .2, where GORILA III 74-75 prints the
    numeral 1 after `]-JE` in both copies and in the drawing, and Younger and the record have 2. PE Wy 5's variant
    (R731-09's one-token `OLE+*307`) gains a note: the first edition prints the two signs apart, as the record does; the
    variant stays open, since the layer has no precedent for settling a variant while the record's text stands. On
    R742's layer there were 209 open variants in 158 records.
  - R743 adds five and resolves one. The first edition of the Petras inscriptions against Younger, the text unchanged:
    PE 1's two word dividers (a comma at each place in the edition's transliteration and a stroke in both facsimiles;
    Younger has none) and PE 2's gap (four signs that the edition sees and does not read and, by its count, two sign
    groups, where Younger and the record have one group with an uncounted gap). The divider that the edition's two
    drawings of PE Zb 3 have, and its printed text and Younger have not. PE Zc 4's other reading, `]A-JA[`, which was
    text until step G12. And at PK Zg 22 the first edition's signs (a hapax, an erased sign and a unique one) against
    Younger's `VIN`, which the record follows. R654's variant on PE 2 gains a note (the edition has the record's signs
    and no SA), and so does R737's on CR Zg 3 (its source says that CMS XI is not held; the volume is held since R743
    and was read for the record, and the variant stays open). The note on PE Wy 5's variant gains R743's sentences:
    R742's ground above was too broad, since R729 settled six variants with the record's text standing and R743
    settles PE 1's; what the layer lacks is a form that settles a variant for its baseline. On R743's layer there
    were 213 open variants in 161 records.
  - R746 adds fifteen and resolves none; each is in R734's form, the field `baseline` holding what the layer has since
    step G13. Five stand in the four records of Phaistos whose signs the step sets apart, a division or an order that
    one witness alone has: at PH 12 a Younger's division and order of the three signs (`• *180-*339 VIR`: the first two
    joined, VIR apart, in the opposite order to GORILA I 301's copy) and the spacing of GORILA I 301's tabular copy (the
    sign 100/102 and the sign 339 at one spacing with the sign before them, and the sign 180 at the distance of a
    column; the one OPEN_EDITION among the fifteen); at PH 13 a Younger's order of the two signs; at PH 13 c the order
    of GORILA I 303's copy from the left, where the record has Younger's; and at PH 9 b the vase sign and the wine sign
    side by side in GORILA I 298's tabular copy, which does not say whether they are one entry. And one stands on each
    of the ten records of the Arkhanes tablets, at the locus `period metadata`: the field has Younger's LM IB (written
    by step G13 on six of the records, by the site on four), where the book on Archanes that R743 read has "an LM IA
    level" and the statement of the tablets' editors, as GORILA III reports it, spans the two ("Arkhanès : MR I A-B");
    the editors' own publication is not held. R731's variant on PH 12 a (the bullet that only Younger prints) gains a
    note: its locus names the layer before R746, and the group is now the tokens 0 to 2. The layer has 228 open variants
    in 172 records.
- `resolved_variants` (R729, R730, R732, R734, R737, R740, R741, R743): variants that a later step settled: HT 107, HT 127b, HT 131b, HT
  67 and TY 2 by step E, HT 94b by step A (R729); KN Za 10 by steps A and G2 (R730: step A reads DA-WA-[?]-DU-WA-TO, G2
  joins JA-SA-SA-RA-MA-NA across the corner, and the alternative's word order is R635's sort artefact); HT 17 and HT 10a
  by step G4 (R732: HT 17 reads 38, R654's alternative; HT 10a reads 10 with the 4 erased, neither 14 nor 104); MA 6a's
  R732 variant by step G5 (R734: GORILA V 75's corrigendum reads 45, as Younger does; R732's variants are not R654
  decisions, so the resolution matches it by its locus and its `R732:` source). The variant's fields are unchanged; a
  `resolution` gives the steps, the layer's reading, how it relates to R654's readings (`alternative`,
  `alternative_lost_sign_marked`, `superseded_lost_sign_marked`: the layer reads neither, but the edition's word with
  its lost sign marked, or `superseded_erasure_removed`: neither, the editions' reading with the erased sign removed),
  the printed evidence, and the state of translatedWords. A resolved entry keeps the `layer` and `note` keys the open
  variant carried. R731 rewrites the translatedWords text of R729's six resolutions, which said the gloss was still the
  baseline's: step T has put it in step (e.g. HT 107's "in step since R731's step T: '86' for 86"). Step G6 settles no
  variant (R735: 10 resolved, as on R734's layer). Step G7 settles R731's IO Za 2 variant (R737: the token reads
  `I-DA-[?]`, the alternative's DA with the third sign position that R735-13 wrote; like R732's, R731's variants are not
  R654 decisions, so the resolution matches it by its locus and its `R731:` source; the entry keeps R735's note, which
  describes the layer before R737): 11 resolved. Step G9 settles two (R740: R734's HT 154 variant, since Younger's last
  state reads the sign of GORILA V's corrigendum, and R732's HT 97b variant, since it gives GORILA's three signs; each
  is matched by its locus and its source's round): 13 resolved. Step G10 settles four (R741: R740's on DRA Zg 1, THE Zb
  15 and PE Zg 6, the last but for its second ruling, which is R741's own variant, and R737's on PE Zb 7 .b, whose
  condition, the edition, R741 takes as met by the first edition, Hallager 2012, while Hallager 2008, which R737 named,
  is still not held; the fields are unchanged): 17 resolved. R743 settles one with no row of its own step: R654's
  variant on the segmentation of PE 1's first line, by the reading that step F wrote (the first edition, the page that
  R654's table names as what would settle it, has the two words; its `reads` is `alternative_without_its_divider`, since
  the alternative's divider is not written): 18 resolved. R746 settles none (18 resolved, as on R743's layer);
- `flags`: e.g. MI Zb 3, whose attribution to Cypro-Minoan (Donnelly 2026) is recorded, not applied; ZA Wc 2's undecided
  word division and contested last sign; KN Zg 57b's face B reading, the site's own, which no edition prints sign by
  sign; and since R731 KN Zg 57a's face A reading, also the site's own (Kanta, Nakassis, Palaima and Perna 2024 describe
  the face but print no sign-by-sign reading), whose token 0 label `*401+RU` contradicts its glyph A652. R732 flags HT
  Zd 157+156 (a stroke before WI that no source reads), KN Wc 43 (its bare lacuna token), MI 2 and PH 28b (token lines
  that match no edition's lines; PH 28b's graffito, removed), PYR Wc 4 (a sign only the glyph strings hold), PYR Zb 5
  (attribution disputed: Linear A or Cretan Hieroglyphic), PK Zb ? (two documents in one record), SAM Wa 1 (a
  Hieroglyphic seal impression, removed) and KH 79 (the signs of KH 79+89 a second time, with GORILA III 95's pre-join
  reading; since R734 its token lists are empty, the user's decision of 2026-10-23). R734 flags the eleven emptied
  records (`duplicate_record`, naming the record that keeps the text; KH 79's `duplicate_record_emptied` follows R732's
  flag), THE Zb 13 (`concordance_uncertain`: Younger's THE Zb 11 may describe the same pithos), HT 60
  (`reading_unsupported`: the record's fraction ¹⁄₄ is neither edition's reading, decision Q7 A) and PR Za 1, PK Za 12,
  KH 94 and PE 2 (`uncounted_gap`, decision Q4 A): 17 flags on 17 records (32 flags on 29 records on R734's layer). R735
  flags KN Ze 44 (`attribution_disputed`: Owens 1993c, after Boskamp 1990, reads a drawing on a stone block at Knossos
  as KN Ze 44, and Younger doubts that it is writing; not in GORILA) and adds a resolution flag where step G6 settles an
  R732 flag, which then describes the layer before R735: MI 2 and PH 28b (`token_lines_resolved`) and PYR Wc 4
  (`glyph_strings_only_sign_resolved`): 4 flags on 4 records (36 flags on 30 records on R735's layer). R737 flags, by
  the user's decisions of 2026-11-15, KH 8, MA 6a and MA 6c (`lost_element_not_in_label`: both editions have a complex
  sign with a lost element where the token is the site's name of the plain sign) and PSI Za 2, KN 49, SY Za 11 and SY Za
  12 (`divider_or_unread_sign`: the divider renders a lone bullet of Younger's at the edge of the text, which may be a
  sign that he could not read; he is the only edition held), and, outside those decisions, CR Zg 3
  (`attribution_disputed`: Del Freo and Zurbach 2011, 86, list it among the doubtful documents, which the look at that
  page for the decision on CR Zg 3 found): 8 flags on 8 records (44 flags on 38 records on R737's layer). R738 withdraws
  the three `lost_element_not_in_label` flags, whose "No token form is changed" step G8 makes false: 41 flags on 35
  records on R738's layer. R740 adds 29 flags, by the user's decisions of 2026-11-25 and the lead's additions (the
  module's table DECISIONS says which): `attribution_disputed` on thirteen records of documents that Del Freo and
  Zurbach 2011 mark doubtful (ARG Zg 1, ARM Zg 1, DRA Zg 1, TEL Zb 1, IN Zb 1, KN Ze 56, LACH Za 1; KN Wc 23, KN Wc 43,
  NE Za 1, PK Zb 23, TI Zb 1, THE Zb 15), each with what the first edition, or the edition that is held, says, where one
  was read; `concordance_uncertain` on seven (THE Zb 7 and THE Zb 5: which of the two is the list's doubtful "THE fr.
  vase", CTLA's TE Z 4; MA Zb 15: the record's text is that of another entry of Younger's; MIL Zb 4 and VRY Zb 2: two
  signs where the list excludes an isolated sign; PK Zb 24 and PK Zg 22: one handle for Younger's last state, two
  objects for the first edition); `younger_later_text`, a new kind, on five (PH 9a, PH 9b, HT 62+73, KH 82, SAM We 4:
  his later text differs and nothing is taken over); and `reading_unverified` on four (PK Zb 26, POR Zf 2, MIL Zb 2, MIL
  Zb 3: unpublished in the list, and no source is held for the record's text). It replaces the text of two inherited
  flags in place: PE Wy 5's `duplicate_record`, which said that the name has no source, and SAM Wa 1's `script_mixed`,
  which quoted the seal's text as Younger printed it in 2019: 70 flags on 63 records on R740's layer. R741 withdraws MA
  Zb 15's `concordance_uncertain` (Pelon 1995: Younger's two entries are one object, the sherd 89 P 33), flags PE Zg 5
  `duplicate_record`, the kind of R734's emptied records, and replaces eleven flag texts in place: PE Wy 5's
  `duplicate_record` becomes `support_changed`, a kind new to the layer (the record holds the text, its support is
  'Nodule' since step G10 and its context stays empty), and THE Zb 7's `concordance_uncertain` becomes
  `attribution_disputed` (the record is the list's doubtful "THE fr. vase"); DRA Zg 1's, THE Zb 15's and LACH Za 1's
  texts follow step G10, THE Zb 5's is reworded, and the ending of the six flags of the lead's extension in R740 (KN Wc
  23, KN Wc 43, NE Za 1, PK Zb 23, TI Zb 1, THE Zb 15) names its six documents: 70 flags on 63 records on R741's layer
  (`attribution_disputed` 18, `concordance_uncertain` 6). R742 adds twenty-one. One for each field that step G11
  changes: `support_changed` on nine more records (PE Zg 6, DRA Zg 1, THE Zg 5, PE Ws, PH Wy 42, TRO Zg 1, TRO Zg 2, KY
  Zg 1, TY Zg 1), and two kinds new to the layer, `site_changed` on three (DRA Zg 1, LACH Za 1, PETS Wc) and
  `context_changed` on three (PE Zg 6, MA Zb 15, PE Wy 5); each names the site's value, the new one and what the
  sources say. `site_gloss_kept`, a new kind, on the four broken lone signs that keep the site's gloss (HT 135a, KH 9,
  ZA 20, HT 23b: what GORILA and Younger print there, and that the place was examined). `concordance_uncertain` on PE
  Zb (the record is known from Younger's page alone and matches no document of Del Freo and Zurbach's list, of
  Hallager 2012's count or of the first edition). `attribution_disputed` on PE Wy 5: its first editors' own doubt at
  the entry ("We are not happy about this inscription, but the incisions taken one by one may be read as Linear A
  signs"), which their later pages do not keep up; the flag gives both, and it is of another sort than the kind's
  other eighteen flags, which rest on a doubt from outside the edition. R742 also replaces four flag texts in place:
  PE Wy 5's `support_changed` (it gains the first edition's heading, its "Nodulus?" and its count of three signs and
  a numeral, and R741's clause "the scripts that read the field take 'Nodule' for a sealing", which was broader than
  the scripts bear, gives way to a recount: of the 28 scripts run on the layer that read `support` or `context`, six
  put 'Nodule' into a class of sealing supports, R458, R476, R522 and R538, and R547 and R552 in a count, where R741
  named four, and twelve admit a nodule in their test of an administrative support); PE Zg 5's `duplicate_record` (the
  first edition's name, and the supports that step G11 changes); PK Zg 22's `concordance_uncertain` (its support,
  'Stone object', fits neither object that the record may be, and is left until that is settled); and PE 2's
  `uncounted_gap` (the first edition is held since R742 and has not been read for this text): 91 flags on 78 records
  on R742's layer (`attribution_disputed` 19, `concordance_uncertain` 7, `support_changed` 10). R743 adds eleven. One
  for each field that step G12 changes: `site_changed` on AN Zb 1 and IN Zb 1 and `support_changed` on PK Zg 22.
  `concordance_uncertain_resolved`, a new kind in R735's form, on PK Zg 22 and PK Zb 24: the older flag stands and the
  new one follows it, since the records' own pictures settle that they are two objects, the first edition's disc and
  its handle. `context_kept_empty`, a new kind, on the six records whose empty context was examined and left empty,
  each with the source's words: PE 1 and PE 2 (a surface level; the editors' LM IB is an inference with a reserve),
  PK Zg 22 (a surface find), AN Zb 1 (the book's "MM IIB-IIIA phase" for the sanctuary's vases; where the piece was
  found is not said), IN Zb 1 (the Neopalatial period, for the vase) and PK Zb 24 ("LM II–III A1 levels"); the last
  three name the site's convention for a context across two periods, the later one, and leave it to the user whether
  the layer follows it. R743 also replaces five flag texts in place: PE 2's `uncounted_gap` (the first edition, read
  now, counts four signs in the gap), PE Zg 5's `duplicate_record` (11 of the 26 records named Zg keep 'Stone object'),
  PH Wy 42's `support_changed` (PK Wy 22, the record PKZg22, has 'Clay object') and, after the round's second review,
  two flags whose words on what is held the round had overtaken: CR Zg 3's `attribution_disputed`, which said that CMS
  XI is not held (its no. 311, read for R743, has an ornament and line motifs on a seal of white limestone of unknown
  provenance, and names no script; the volume's introduction finds the lines of a limestone amygdaloid that it prints
  as no. 331, read here as a misprint for 311, uncharacteristic of the date that it assumes), and SAM We 4's
  `younger_later_text`, which said "CMS is not held" (two volumes of CMS are held since R743; the one that the flag
  means, CMS V Suppl. 3,2, is not): 102 flags on 80 records on R743's layer (`attribution_disputed` 19,
  `concordance_uncertain` 7, `support_changed` 11, `site_changed` 5, `context_kept_empty` 6). R746 adds 132, by the
  decisions of 2026-12-20 and the lead's within the round (the module's table DECISIONS says which). One for each field
  that step G13 changes: `context_changed` on 102 records, each with the words of the page from which R744's dating
  table reads the period (the bracket of the entry's head, or the statement over the section of Zakros), with what a
  source held adds (GORILA III on the tablets of Zakros and on KH 7; the first editions of KH 95, KH 96 and KH 97; for
  ARKH 1, ARKH 3 and ARKH 4 the three dates of three sources) and with the sentence that it is one source's statement of
  a find context, by which no date is established; and `site_changed` on thirteen (the twelve records named ARKH and ARG
  Zg 1), the site's flag before the context's on the six records that have both. `context_kept_empty` on the seventeen
  rows of the dating table that are not written, each with the period that the table gives, the page's words and the
  ground: the statement's "presumed" (Khania's eleven, with what GORILA III reports for KH 1 to KH 4 and for KH 79, and
  what the first edition of KH 95 says of KH 92 and KH 93), a question mark in the head (KN 2, KN 28a and KN 28b), a
  period that is no value of the field (KN 49's MM IIA; whether the field should take a new value for it goes back to
  the user) and a find out of its context (KH 94 and KH 99: the site's own field holds the period of such a deposit at
  KH 100 and at KH Wc 2123, and whether the two should follow that practice goes back to the user). R746 also replaces
  two flag texts in place, each keeping its words and gaining a passage: AN Zb 1's `site_changed` (the twelve records
  named ARKH have 'Arkhanes' since step G13 and the record keeps 'Anemospilia'; the words that their value "is not
  changed in this round" are R743's) and PH 9 b's `younger_later_text` (the token is two since step G13, and GORILA V
  314, read for R746, has `412VAS`, the number with dots under it). By the decisions of 2026-12-20 the layer writes no
  context by the site's later-value convention: PK Zb 24 and IN Zb 1 keep their empty context and R743's flags, whose
  words on that question are R743's. The layer has 234 flags on 199 records (`attribution_disputed` 19,
  `concordance_uncertain` 7, `support_changed` 11, `site_changed` 18, `context_changed` 105, `context_kept_empty` 23).

**translatedWords** keeps the site's glosses (for a numeral, the numeral). Since R731's step T every record has its
three token lists in step: the same length, with dividers and line breaks at the same indices (R710 checks this when it
writes the layer). Step T re-aligns translatedWords in 60 records (72 edits) by R730's rules: a merged word takes its
label (HT 87's `A-RA-[?]-A-TU`), a word with a lost sign keeps its gloss, a divider read as a sign takes `[?]`, the
glosses of removed text and step A's divider glosses go, and a gloss follows a reading an earlier step adopted (the
numerals, erasures inside a token, PK Zg 22's "wine"). By the user's decisions of 2026-10-18, relabels keep the site's
gloss, usually the old label (step C's five records HT 12, HT 132, HT Zd 155, HT Zd 157+156 and PH 3a keep `*560` and
`*904`; so do G's relabels, G2's in 36 records, e.g. `*401+RO`, `NE-KI`, `GRA-PA₃`, and G3's KH 103 `OLE-JA` and
`OLE-TA`, PE Ws `GRA-TI-E` and PE Wy 5 `OLE-*307`), and HT 68's `[?]-JU` and ZA Wc 2's `A-TI-KA-A-DU-KO-[?]` take
their labels (the site's "flour" glossed HT 68's JU as a logogram, and its two copies of ZA Wc 2 re-asserted the
contested MI). F, G, G2 and G3 set translatedWords for their own records (F with the PR's values; G, G2 and G3 with the
site's glosses, so HT 24a and KH 43 keep `*560` and `*560-RE` for the monogram):
- splits take the site's glosses of the parts (the label where the site has the part nowhere else), and so do the
  fragments G3 writes apart (KN Zb 35's JA, DI and WI; PK Za 8's JA-SA and "requesting");
- joins take the site's gloss of the pair: KH 85's `*304+CYP` "*304-CYP" (as at KH 13), HT 24a's `KI+*559`
  "KI-MA-RU" (the baseline token's gloss);
- a word joined across a corner drops the second part's gloss and keeps the first part's site gloss (KN Za 10's
  JA-SA-SA-RA-MA-NA "this dedication", PK Za 11's A-SA-SA-RA-ME "A", PK Za 14's TU-ME-I "TU-ME", IO Za 16's
  JA-SA-SA-RA-ME '"to" A-SA-SA-RA', IO Za 12's JA-SA-SA-RA-ME "JA-SA"; since R731 PK Za 16's PU₂-RE-JA "PU₂" and PK
  Za 11's A-DI-KI-TE-TE-[?]-[?]-RE "from Dikte");
- step A's merged words take their label (A-DU-[?]-ZA, DA-WA-[?]-DU-WA-TO), and a gloss follows the reading an
  earlier step adopted (HT 36's 44; `[?]` where step A read a divider as an illegible sign).

G4 sets translatedWords for its own records by the same rules: a gloss follows a reading G4 adopts (the sheep and goat
logograms take the site's gloss of the sign they now are, e.g. THE tab.4's "ram" and "ewe", and HT 38's and KH Wc 2063's
QI "sheep"), a joined word keeps the site's gloss of its first part (HT Zd 157+156's WI-JA-SU-MA-TI-TI-*319
"WI-JA-SU-MA-TI-TI"), split parts take the site's glosses, a word with a lost sign keeps its gloss, and a token the site
glosses nowhere takes its label. G5 follows the same rules: MA 6a's "45", HT 128a's new entry "grain" and "1", MY Zf 2's
and KN Wa 51's labels (AI, `[?]`), HT 9b's `WA-JA-PI-[?]` keeping the word's gloss; the emptied records lose all three
lists. Step G6 follows them too: HT 96a's TE and NI take the site's glosses ("TE", "figs"), MA 1a's `*903` and `I-DU-WI`
and PYR Wc 4's new `*829` are glossed with their labels, HT 72's joined `SI-VIR+[?]-[?]` keeps the gloss of its first
part ("SI-VIR+[?]"), and the eight records whose transliteration alone step G6 edits keep the word's gloss (e.g. ZA 6a's
`I-SE-[?]` "I-SE"). Step G7 keeps IO Za 2's gloss, the site's "I": the site's gloss of the complete word I-DA, "Mt Ida",
does not fit a word that goes on. Step G8 changes transliteratedWords alone. Step G9: HT 154's `*21F[`, HT 97b's three
tokens and LACH Za 1's `SE` and `³⁄₄` are glossed with their labels (not with the site's glosses of a lone *21F and a
lone SA, "ewe" and "flax"); PK Za 27's fragment takes the site's gloss of the fragment at PK Za 20 ("U-NA-KA"), not
"requesting", its gloss of the whole word; and LACH Za 1's `]MI`, which the step does not rewrite, keeps the site's
gloss of a lone MI ("liquid?"), as HT 135a's `]MI` does, although the edition reads the sign as the end of a word (the
lead's choice, and a lead: R740's note of leads). Step G10 glosses LACH Za 1's `]MI` with its label, MI (the user's
answer 5 of 2026-11-29), and THE Zb 5's lone JE with its label, not the site's "3/4" (the lead's addition after R741's
data review: Younger has "sign, not fraction"); PE Zb 7's `JA-WA-VIR+[?]` and `[?]` and THE Zb 15's SE-*332 take their
labels; DRA Zg 1's `DA-DU-*301-[?]-[?]` keeps the gloss of its readable signs, DA-DU-*301, the form of 58 of the layer's
85 words with a lost sign; PE Zg 6's dividers and lost line are glossed as the other two lists write them; and PE Wy 5
takes PE Zg 5's four glosses with its tokens. Step G11 (R742) examines the eleven other broken lone signs that kept a
gloss of the site's that is not their label. Seven take their label, as LACH Za 1's and THE Zb 5's did: HT 56a's `SA[`
(the site's "flax"), HT 108's `JU[` ("flour"), HT 113ter's `]MI[` ("liquid?"), IO Za 3's `AU[` ("pig"), KH 50's `]JE`
("3/4") and KN Zb 4's `]JU` ("flour"), which GORILA and Younger print in a broken sign-group (a hyphen against the
bracket), and KH 1's `]JE` ("3/4"), the syllabogram AB 46 before a divider in both, which no source reads as a
fraction. Four keep the site's gloss, each with a `site_gloss_kept` flag: HT 135a's `]MI`, KH 9's `MI[` and HT 23b's
`]MU[`, which Younger sets in his column of logograms and GORILA prints with no hyphen, and ZA 20's `]MI[`, printed
apart in both sources, both of which name the alternative `]DU-RE-ZA-SE-MI[`. The label at all eleven was not taken:
the lead's choice. Step G12 (R743) glosses PE Zb 3's three tokens with their labels, as the site glossed its one word,
and PE Zc 4's one word with `JA-SI`. Step G13 (R746) gives each token that it writes the gloss that R743's layer gives
every token of the same label, or the label where that layer has no token of it: the hide sign standing alone at PH 12 a
and PH 13 a is glossed "hide?", as the site glosses it at PH 10, PH 15b, MA 6b, MA 6d and MA Wc 7, and PH 9 b's `VIN`
"wine"; `VIR+[?]`, `*339`, `*328`, `*412-VS`, TE and ZU take their labels, and PH Wc 46's fraction `¹⁄₄`, the site's
label and gloss of the fraction sign E.

Before R731 (R730's layer, which build(with_r731=False) rebuilds), F, G and G2 records aside, 48 records had
translatedWords of a different length from the other two lists (re-indexed by step A 40, B 5, E 3), and 17 more kept, at
a token a step corrected in place, the gloss of the baseline reading (A 5: dividers now `[?]`; C 5: `*560` / `*904`; E
7: four misread numerals and three erasures inside a token). On the R729 layer the counts were 59 and 20. The difference
is 14 records that G2 put in step: 11 were out of step (AP Za 2, HT 115a, HT 140, HT 27b, HT 36, HT 97a, IO Za 2, KH 11,
KN Za 10, PK Za 11, TY 3a) and 3 kept a divider's gloss at step A's `[?]` (IO Za 12, KH 91, MI 2). On R730's layer none
of the 46 scripts run on the current corpus (R711's 17 rounds, R712's 21 sources, R713's two re-runs on it, the KU-RO
and KI-RO rounds R397, R459 and R533 (R558 is one of R712's), R717, R727 and the sign reader's rescoring) read
translatedWords: none names the field, in its own code or in a local module it refers to (R729's and R730's adoption
rounds check this, and R731's, R732's, R734's, R735's, R737's, R738's, R740's, R741's, R742's, R743's and R746's repeat
the check; on R746's layer the 46 scripts are those of R734's check, and none names the field).

R736's census of Younger's bullets (`analysis/r736_younger_bullets_census.py`) describes the layer as R735 left it,
which it rebuilds (build(with_r737=False)) and checks by its sha256; it changes nothing in this folder. On that layer it
found five unread or lost signs that Younger counts and the layer neither wrote nor recorded, each a lost element of a
complex sign (CR Zg 3's `VINum+[•]`, KH 8 .3's `VIR+[•]` and MA 6 a.1, c.1 and c.2's `*180+[•]`), and two readings that
Younger changed after the site copied him (IO Za 2 .2 and PE Zb 7 .b). R737 adopts what it found, by the user's
decisions of 2026-11-15: class G7, two open variants, a note on SY Za 3's variant and seven flags (above; an eighth
flag, on CR Zg 3's attribution, is not one of the decisions). R737's module runs the census again on this layer, and no
candidate is left: of the 135 groups of the census's class, 82 are written, 17 stand in the layer's notation, 10 in an
open variant, 4 are noted by a flag, 3 are leads that a note or a flag already held, 1 is Younger's reading of 2019
beside the later reading that the layer writes, and 18 need no entry (his commentary 12, a rule or a decision 3, pages
that are no record 3). *R738: the four that a flag noted are the four elements that step G8 writes; on the layer as
R738 left it 21 stand in the layer's notation and none is noted by a flag. R738's module runs the census on both
layers; its own matcher does not find Younger's `+[•]` in the new tokens and names MA 6b for the rows of MA 6, and
the outcome comes from R738's reasons, which check the tokens of KH 8, MA 6a and MA 6c.*

R739's census of Younger's later pages (`analysis/r739_younger_later_pages_census.py`) describes the layer as R738
left it, which it reads and checks by its sha256; it changes nothing in this folder. Between the capture that the site
copied (2019) and their last state (2023) Younger's two pages of texts changed in 79 rows and lines of transcription,
in 55 places. At 11 of them, and at three entries that he added, the layer writes the reading of 2019, or another, and
nothing recorded names the later one. His later reading is the edition's against the record at HT 154 .1 (which R734
holds as an open variant), at PK Za 27 and, in one point, at LACH Za 1. Six open variants of the kind
OPEN_EDITION_VS_YOUNGER (HT 154, HT 97b and the four places where GORILA V reads sign 315) quote his page of 2019 as
the other side, where his last state has the edition's reading, or has it in part. Two sentences of the layer were
written from his page of 2019 and are overtaken by his last state, which has `PE Wy 5 … (formerly PE Zg 5)`: `PE Wy 5
has no source` (the flag of PE Wy 5) and `not in GORILA, Younger or SigLA` (quoted in PE Zg 5's variant); and SAM Wa
1's flag quotes the seal's text as his page of 2019 had it. None of this is changed here: each is the user's decision
and would need an adoption round, which also has to classify R739's script as a reader of this layer
(`docs/REEVALUATION_2026_09.md` §35). *R740: the adoption round has been run (class G9 and R740's annotations, above). On the layer as R740 left it none of
the fourteen candidates is left: two are in the text, six are open variants and six carry a flag; two places that an
open variant held are in the text as well, and one lead became a variant. R740's module runs the census again from
R739's tables, and R739's script, which R740's adoption classifies as a reader of this layer, rebuilds the layer that
it describes (build(with_r740=False)).* *R741: run again from R739's tables with R740's moves on the layer as R741 left
it, the census moves five rows: PE Zb 7 .b's signs and PE Zg 6's dividers are in the text, PE Zg 6's second ruling stays
a variant (R741's), and two rows that were the same stay so, with checks that read PE Zg 6's new divider and, for the
entry PE Zg 5, the record PE Wy 5, where the text moved; no candidate is left.*

**Files:**
- `changelog.tsv`: one row per change (record, class, locus, before, after, source).
- `manifest.json`: the hashes of the inputs and outputs. Since R729 the data modules are hashed as text with LF line
  ends, so a checkout that gives them CRLF line ends yields the same pins; R730 adds `r730_module`, R731
  `r731_module`, R732 `r732_module`, R734 `r734_module`, R735 `r735_module`, R737 `r737_module`, R738
  `r738_module`, R740 `r740_module`, R741 `r741_module`, R742 `r742_module`, R743 `r743_module`, R746 `r746_module` and
  `r744_dating_table` (the text of R744's dating table, to which the module holds its rows).

**Not included:**
- RILA-S1, for lack of a lawfully obtained copy;
- readings from the 2026 conference volume that the printed edition does not support.

The layer adds no reading, value or identification beyond the listed, individually sourced corrections.
