# Current corpus (R710; class E added by R716, class F by R728, class G by R729)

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
| G | what R728 left open: HT 24a's MA+RU ME group ends line .4, not line .5; its monogram is stored as U+106E2 (A559) in all five lines and labelled `*559` (`*559+ME` with ME; KI stays its own token), and translatedWords follows the same split and line with the site's glosses; KH 43's transcription stores U+106E2, and its group is the complex logogram `*559+RE`, no longer a syllabic word; HT 119's glyph token, gloss and glyph strings follow class D's 68; HT Wc 3017's transcription loses a duplicated A629. Each record names the classes applied before G, and each edit names the tokens they left | R729 (`analysis/r729_open_items_errata.py`: GORILA I 42–43 and 203, II 77, III 70–71, V p. XX, 266 and 287; Younger; lineara.xyz's sign tables; the type label by the user's decision of 2026-10-12) |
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
  not applied**. "baseline" is always the frozen baseline's reading.
  - R728 adds MA 4a's HIDE+SA+L 53 / 63 (PR #14's last commit reads 63; GORILA and Younger read 53).
  - R729 adds eight, in six records. Upstream lineara.xyz 9c81beb splits `*304+PA` from the sign beside it in six
    records. On the roundels and nodule HT Wc 3016, 3017, 3020 and HT Wa <1021bis> the layer keeps one token (the
    user's decision of 2026-10-12), because GORILA V 287 numbers each pair as one complex sign (A 630, A 625, A 631)
    and the baseline writes five other complex signs of GORILA V 286 that have no code point as one token each
    (SI-CYP, TA₂-CYP, `*304-CYP`, `*306-CYP+E`, `*348-CYP`). HT 127a and HT Wa 1020 keep one sign group, as GORILA
    prints them. R729 also records HT Wc 3017b's possible divider and HT Wa <1021bis>'s second sign (`*316+D` in
    GORILA, CYP+D in Younger).
  - R654 files GO 2's variant, which covers both faces, under "GO2r/GO2v", which is not a record; since R729 it is on
    GO2r only. Its alternative's word order, and those of KN Za 10 and KH 104, come from R635's sort by a column of
    SigLA's extraction that is not a line number; a `note` gives SigLA's own order (on GO 2's verso, and for KN Za
    10's word order, it equals the baseline).
  - Where step A, F or H rewrote a variant's locus without settling it (AP Za 2, KN Za 10, PK 1, PE 1, PE 2), a
    `layer` entry gives the layer's reading and what the editions print. PE 1's variant stays open: the strokes after
    RE and after NA may be dividers, and the first edition has not been consulted.
- `resolved_variants` (R729): R654 variants that a later step settled: HT 107, HT 127b, HT 131b, HT 67 and TY 2 by
  step E, HT 94b by step A. R654's fields are unchanged; a `resolution` gives the step, the layer's reading, whether it
  is R654's alternative, the printed evidence, and that translatedWords still has the old value;
- `flags`: e.g. MI Zb 3, whose attribution to Cypro-Minoan (Donnelly 2026) is recorded, not applied; ZA Wc 2's
  undecided word division and contested last sign; KN Zg 57b's face B reading, the site's own, which no edition
  prints sign by sign.

**translatedWords** keeps the site's glosses of the baseline readings (for a numeral, the numeral). Steps A–E do not
update it; F and G keep it in step for their own records (F with the PR's values; G with the site's glosses, so HT 24a
and KH 43 keep `*560` and `*560-RE` for the monogram). F and G records aside, on the R729 layer 59 records have
translatedWords of a different length from the other two lists (re-indexed by step A 49, B 6, E 4), and 20 more keep,
at a token a step corrected in place, the gloss of the baseline reading (A 8: dividers now `[?]`; C 5: `*560` /
`*904`; E 7: four misread numerals and three erasures inside a token). None of the 46 scripts run on the current corpus
(R711's 17 rounds, R712's 21 sources, R713's two re-runs on it, the KU-RO and KI-RO rounds R397, R459 and R533 (R558 is
one of R712's), R717, R727 and the sign reader's rescoring) reads translatedWords: none names the field, in its own
code or in a local module it refers to (R729's adoption round checks this). Re-aligning it is left to a later
structural round.

**Files:**
- `changelog.tsv`: one row per change (record, class, locus, before, after, source).
- `manifest.json`: the hashes of the inputs and outputs. Since R729 the data modules are hashed as text with LF line
  ends, so a checkout that gives them CRLF line ends yields the same pins.

**Not included:**
- RILA-S1, for lack of a lawfully obtained copy;
- readings from the 2026 conference volume that the printed edition does not support.

The layer adds no reading, value or identification beyond the listed, individually sourced corrections.
