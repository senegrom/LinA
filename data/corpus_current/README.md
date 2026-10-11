# Current corpus (R710; class E added by R716, class F by R728)

`linear_a_current.json` is the Linear A corpus with every adopted correction applied. It is **derived**:
`analysis/r710_current_corpus.py` regenerates it byte for byte from the frozen baseline
(`data/lineara.xyz/inscriptions.json`) and the committed overlays. It never replaces the baseline:
- every round up to R709 stays reproducible on the baseline;
- **new work should read this file**.

| Class | What changed | Source |
|---|---|---|
| M | support metadata of 53 records (e.g. the Zakros tablets ZA 1–33 were tagged "Stone vessel") | R654 `METADATA_CHANGES` |
| D | HT 119 line 2: 67 → 68 | R654 decision R617-HT119 (edition-anchored) |
| A | 69 illegible signs that the digital transcription had turned into word dividers | R709 part A (GORILA / Younger notation) |
| B | erased text removed (HT 115a, ARKH 1b, ARKH 3a, ZA 21b, HT 86b); ZA Wc 2's duplicated text made one flagged token | R709 part B |
| B2 | HT 24a's MA+RU wool monogram no longer split into the "words" KI-MA-RU / MA-RU-ME | R709 part B2 |
| C | sign labels `*904` → `*319`, `*560` → `*559` (the stored glyphs are A319 / A559) | R709 part C |
| E | erased text kept live removed in seven more records (HT 36, HT 34, HT 46b, HT 127b, MA 4b, KH 8, PK Zg 22), tokens and glyphs in step; five misread numerals set to the value their own glyphs encode (HT 127b KU-RO 292, HT 67 KU-RO 420, HT 131b PO-TO-KU-RO 452, HT 107 86, TY 2 84) | R715 (GORILA I-III pages; PK Zg 22 on Younger), adopted by R716; TY 2 added by R717 |
| F | the reading corrections of lineara.xyz PR #14 not adopted before: PE 1's U-KA-RE-A-SE-SI-NA is two words; SY Za 2's JA-SU-MA-TU-OLIV and U-NA-KA-NA-SI-OLE are a word and a logogram each, and its "1" is a word divider; SKO Zc 1 reads QA-KI-ZU; ZA 6a loses a spurious divider and takes GORILA's line breaks; GO Wc 3's "20,2" is the numerals 20 and 2; KN Zg 57b's glyph strings become its own face B words (they were a copy of KN Zg 57a's face A), now transliterated; HT W 231d–f lose the string "None". F sets all five text fields of its records (words, transliteratedWords, translatedWords, parsedInscription, transcription) to the PR's values | R728 (`analysis/r728_pr14_errata.py`: GORILA III / V pages, Younger, the SKO Zc 1 and KN Zg 57 editions, the records' own fields) |
| H | damage recorded only in the glyph field made explicit in the transliteration of 710 syllabic tokens | R709 part D census |

For class A:
- Two adjoining word fragments become one damaged word, e.g. `A-DU-[?]-ZA` for the old `A-DU | ZA`.
- A fragment on one side only becomes `X-[?]` or `[?]-Y`.
- With no fragment, the divider becomes `[?]`.

**Damage conventions in `transliteratedWords`:**
- `[?]`: an illegible or lost sign inside or beside a word.
- `]` at the start of a token: the text is broken before the word, which may have lost its beginning.
- `[` at the end: broken after the word, which may have lost its end.
- These markers are added to syllabic tokens only. Numerals, logograms and fractions keep their damage in the glyph
  field (`words`), as before.

A token with any of `[`, `]` or `?` is not a clean word. The glyph field keeps its lacuna characters, so the standard
damage filter (R687/R692/R698) behaves exactly as on the baseline.

**Record annotations:** every changed or annotated record has an `r710` key:
- `corrections`: the classes applied to it;
- `open_variants`: R654 decisions left open, with the baseline reading, the alternative and the source; **recorded,
  not applied**. R728 adds MA 4a's HIDE+SA+L 53 / 63 (PR #14's last commit reads 63; GORILA and Younger read 53). The
  R654 variants of records that steps E and F later corrected (HT 107, HT 127b, HT 131b, HT 67, TY 2, PE 1) are still
  listed, with the baseline reading as "baseline";
- `flags`: e.g. MI Zb 3, whose attribution to Cypro-Minoan (Donnelly 2026) is recorded, not applied; ZA Wc 2's
  undecided word division and contested last sign; KN Zg 57b's face B reading, the site's own, which no edition
  prints sign by sign.

**Files:**
- `changelog.tsv`: one row per change (record, class, locus, before, after, source).
- `manifest.json`: the hashes of the inputs and outputs.

**Not included:**
- RILA-S1, for lack of a lawfully obtained copy;
- readings from the 2026 conference volume that the printed edition does not support.

The layer adds no reading, value or identification beyond the listed, individually sourced corrections.
