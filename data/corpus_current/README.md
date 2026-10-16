# Current corpus (R710; class E added by R716, class F by R728, class G by R729, class G2 by R730)

`linear_a_current.json` is the Linear A corpus with every adopted correction applied. It is **derived**:
`analysis/r710_current_corpus.py` regenerates it byte for byte from the frozen baseline
(`data/lineara.xyz/inscriptions.json`) and the committed overlays. It never replaces the baseline:
- every round up to R709 stays reproducible on the baseline;
- **new work should read this file**.

| Class | What changed | Source |
|---|---|---|
| M | support metadata of 53 records (e.g. the Zakros tablets ZA 1–33 were tagged "Stone vessel") | R654 `METADATA_CHANGES` |
| D | HT 119 line 2: 67 → 68 | R654 decision R617-HT119 (edition-anchored) |
| A | 69 illegible signs that the digital transcription had turned into word dividers. Five of R709's detections are not illegible signs, and class G2 undoes them: AP Za 2's two gaps between fragments (now written apart without the baseline's dividers, as GORILA prints an open gap), IO Za 2's partly preserved divider, and the dividers Younger restores apart from the word at HT 27b and HT 140 (the baseline's divider returns) | R709 part A (GORILA / Younger notation) |
| B | erased text removed (HT 115a, ARKH 1b, ARKH 3a, ZA 21b, HT 86b); ZA Wc 2's duplicated text made one flagged token | R709 part B |
| B2 | HT 24a's MA+RU wool monogram no longer split into the "words" KI-MA-RU / MA-RU-ME | R709 part B2 |
| C | sign labels `*904` → `*319`, `*560` → `*559` (the stored glyphs are A319 / A559) | R709 part C |
| E | erased text kept live removed in seven more records (HT 36, HT 34, HT 46b, HT 127b, MA 4b, KH 8, PK Zg 22), tokens and glyphs in step; five misread numerals set to the value their own glyphs encode (HT 127b KU-RO 292, HT 67 KU-RO 420, HT 131b PO-TO-KU-RO 452, HT 107 86, TY 2 84) | R715 (GORILA I-III pages; PK Zg 22 on Younger), adopted by R716; TY 2 added by R717 |
| F | the reading corrections of lineara.xyz PR #14 not adopted before: PE 1's U-KA-RE-A-SE-SI-NA is two words; SY Za 2's JA-SU-MA-TU-OLIV and U-NA-KA-NA-SI-OLE are a word and a logogram each, and its "1" is a word divider; SKO Zc 1 reads QA-KI-ZU; ZA 6a loses a spurious divider and takes GORILA's line breaks; GO Wc 3's "20,2" is the numerals 20 and 2; KN Zg 57b's glyph strings become its own face B words (they were a copy of KN Zg 57a's face A), now transliterated; HT W 231d–f lose the string "None". F sets all five text fields of its records (words, transliteratedWords, translatedWords, parsedInscription, transcription) to the PR's values | R728 (`analysis/r728_pr14_errata.py`: GORILA III / V pages, Younger, the SKO Zc 1 and KN Zg 57 editions, the records' own fields) |
| G | what R728 left open: HT 24a's MA+RU ME group ends line .4, not line .5; its monogram is stored as U+106E2 (A559) in all five lines and labelled `*559` (`*559+ME` with ME; KI stays its own token), and translatedWords follows the same split and line with the site's glosses; KH 43's transcription stores U+106E2, and its group is the complex logogram `*559+RE`, no longer a syllabic word; HT 119's glyph token, gloss and glyph strings follow class D's 68; HT Wc 3017's transcription loses a duplicated A629. Each record names the classes applied before G, and each edit names the tokens they left | R729 (`analysis/r729_open_items_errata.py`: GORILA I 42–43 and 203, II 77, III 70–71, V p. XX, 266 and 287; Younger; lineara.xyz's sign tables; the type label by the user's decision of 2026-10-12) |
| G2 | every GORILA complex sign (A 501–A 664) that the layer wrote as one hyphenated token is one token written with `+`, so none is a syllabic word: made only of syllabograms (TY 3a `NE+KI+[ ]`, KH Wc 2054 and 2055 `*805+MI`, KH Wc 2065 `*805+*351`, HT 24b `SI+ME+KI`, KH 94 `QA+[?]+PU`) or containing a logogram (HT 93a `GRA+PA3`, and the 19 tokens R729 had kept with the baseline's hyphen, e.g. `I+GRA+PA`, `SI+CYP`, `TA2+CYP`, `*304+PA+CYP+D`); twelve tokens that joined a complex sign or a sign to an item that GORILA's tabular copy sets apart and GORILA V indexes apart become two (e.g. HT 24b `*539` and `*118`, HT 130 SI and CYP; GORILA V's numbering governs over the tabular columns, so the complex signs above stay one token); HT 23a's two cups and HT 82's vase take the glyphs every source's reading gives; fifteen labels follow the stored glyph's GORILA formula (e.g. `*401+RA`, `*307+*307`, `*317+KI`); words that run across a stone's corner are one token on the face line that holds most of their signs, as lineara.xyz encodes KO Za 1 (KN Za 10 JA-SA-SA-RA-MA-NA, PK Za 11, PK Za 14, and on Younger's reading alone IO Za 16 and IO Za 12; parsedInscription follows the token lists, the transcription keeps the physical break); five class A changes are undone (see class A); HT 127a's numeral takes GORILA's break (glyph field only); HT 23b gains GORILA's and Younger's divider. 95 corrections in 58 records, each record naming the classes applied before G2; G2 keeps its records' three token lists in step (the same length, dividers and line breaks at the same indices) | R730 (`analysis/r730_complex_signs_errata.py`: GORILA I–V pages, Younger, SigLA, lineara.xyz's sign tables; the writing conventions by the user's decisions of 2026-10-12 and 2026-10-14) |
| H | damage recorded only in the glyph field made explicit in the transliteration of 716 tokens | R709 part D census |

For class A:
- Two adjoining word fragments become one damaged word, e.g. `A-DU-[?]-ZA` for the old `A-DU | ZA`.
- A fragment on one side only becomes `X-[?]` or `[?]-Y`.
- With no fragment, the divider becomes `[?]`.

**Damage conventions in `transliteratedWords`:**
- `[?]`: an illegible or lost sign inside or beside a word.
- `]` at the start of a token: the text is broken before the word, which may have lost its beginning.
- `[` at the end: broken after the word, which may have lost its end.
- Step H adds these markers to tokens whose label passes R710's sign test: syllabic words, and also single logograms
  whose labels look like a syllable or a sign number. On the R730 layer it brackets at least 79 such logograms (GRA 15,
  NI read as FIC 27, OLE 14, `*22F` 7, `*131C` 5, `*559` 3, `*21F` 2, `*21M` 2, `*118`, `*556`, `*557` and `*801` 1
  each; R730 counted these labels, 78 on the R729 layer), although this README said syllabic tokens only. It also
  writes `[?]` inside a word wherever the glyph field has a lacuna there (24 rows on either layer). Some of these are
  lost signs (PE 2's `RU-PI-[?]-*305-MI`); others are the edge of a restoration bracket, not a lost sign (IO Za 2's
  `JA-SA-SA-RA-[?]-ME` and, since R730, `U-NA-KA-NA-[?]-SI[`; IO Za 9's `JA-SA-SA-[?]-RA-ME`; TL Za 1's
  `I-PI-[?]-NA-MA`). The main filters read the glyph field and are not affected; transliteration-only readers are
  (R558 counts HT 24a's `*559[` as damaged; the sign reader scores TY 3a's `OLE[` as gold signs). A later round
  changes step H behind its own build flag, so that the earlier layers still rebuild.
- Numerals, other logograms and fractions keep their damage in the glyph field (`words`), as before.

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
    fragments read apart). PE 1's variant stays open: the strokes after RE and after NA may be dividers, and the first
    edition has not been consulted.
  - R730 adds 20 in 19 records, readings the printed pages do not settle: GORILA against Younger (or SigLA) at HT 33,
    HT 45b, KN 2, KH Wc 2117, KH 14, KH 7a (GORILA V 78's corrigendum), TY 3b, and PH Wc 37, 39 and 40 (one sign group
    across the two faces in GORILA V's index; at PH Wc 40 GORILA and SigLA also read *320-*320-MA where the layer has
    TI-TI-MA); the first edition against Younger at KH 94 .2-.3; the dividers that only GORILA prints in HT 24a (.1,
    .4, .5), HT 14 .3, HT 16 .4 and HT 121 .1; HT 27b .6 (GORILA I 51 prints nothing between VIN and GRA); TY 3a's NE
    apart from KI+[ ] (GORILA I 327's tabular copy; the group spans two lines); KH 94's tentative A 510; and KH Wa
    1001/1002's first component (*317, or AB08 read A-KI-DA-RO). These are the disagreements R730 examined: GORILA V's
    other sign groups across two faces, and dividers beyond the records named, were not checked one by one. Where an
    earlier step or G2 rewrote the locus (TY 3a, KH 7a, HT 27b, KH 94, KH Wa 1001/1002), a `layer` entry gives the
    layer's reading.
- `resolved_variants` (R729, R730): R654 variants that a later step settled: HT 107, HT 127b, HT 131b, HT 67 and TY 2
  by step E, HT 94b by step A (R729); KN Za 10 by steps A and G2 (R730: step A reads DA-WA-[?]-DU-WA-TO, G2 joins
  JA-SA-SA-RA-MA-NA across the corner, and the alternative's word order is R635's sort artefact). R654's fields are
  unchanged; a `resolution` gives the steps, the layer's reading, how it relates to R654's readings (`alternative`,
  `alternative_lost_sign_marked`, or `superseded_lost_sign_marked`: the layer reads neither, but the edition's word
  with its lost sign marked), the printed evidence, and the state of translatedWords. A resolved entry keeps the
  `layer` and `note` keys the open variant carried;
- `flags`: e.g. MI Zb 3, whose attribution to Cypro-Minoan (Donnelly 2026) is recorded, not applied; ZA Wc 2's
  undecided word division and contested last sign; KN Zg 57b's face B reading, the site's own, which no edition
  prints sign by sign.

**translatedWords** keeps the site's glosses of the baseline readings (for a numeral, the numeral). Steps A–E do not
update it; F, G and G2 keep it in step for their own records (F with the PR's values; G and G2 with the site's glosses,
so HT 24a and KH 43 keep `*560` and `*560-RE` for the monogram). In G2's records:
- splits take the site's glosses of the parts (the label where the site has the part nowhere else);
- a word joined across a corner drops the second part's gloss and keeps the first part's site gloss (KN Za 10's
  JA-SA-SA-RA-MA-NA "this dedication", PK Za 11's A-SA-SA-RA-ME "A", PK Za 14's TU-ME-I "TU-ME", IO Za 16's
  JA-SA-SA-RA-ME '"to" A-SA-SA-RA', IO Za 12's JA-SA-SA-RA-ME "JA-SA");
- step A's merged words take their label (A-DU-[?]-ZA, DA-WA-[?]-DU-WA-TO), and a gloss follows the reading an
  earlier step adopted (HT 36's 44; `[?]` where step A read a divider as an illegible sign);
- relabels keep the site's gloss by design, usually the old label (`*401+RO`, `NE-KI`, `GRA-PA₃`; 36 records).

F, G and G2 records aside, on the R730 layer 48 records have translatedWords of a different length from the other two
lists (re-indexed by step A 40, B 5, E 3), and 17 more keep, at a token a step corrected in place, the gloss of the
baseline reading (A 5: dividers now `[?]`; C 5: `*560` / `*904`; E 7: four misread numerals and three erasures inside a
token). On the R729 layer the counts were 59 and 20. The difference is 14 records that G2 puts in step: 11 were out of
step (AP Za 2, HT 115a, HT 140, HT 27b, HT 36, HT 97a, IO Za 2, KH 11, KN Za 10, PK Za 11, TY 3a) and 3 kept a
divider's gloss at step A's `[?]` (IO Za 12, KH 91, MI 2). None of the 46 scripts run on the current corpus (R711's 17 rounds, R712's
21 sources, R713's two re-runs on it, the KU-RO and KI-RO rounds R397, R459 and R533 (R558 is one of R712's), R717,
R727 and the sign reader's rescoring) reads translatedWords: none names the field, in its own code or in a local
module it refers to (R729's and R730's adoption rounds check this). Re-aligning it is left to a later structural
round.

**Files:**
- `changelog.tsv`: one row per change (record, class, locus, before, after, source).
- `manifest.json`: the hashes of the inputs and outputs. Since R729 the data modules are hashed as text with LF line
  ends, so a checkout that gives them CRLF line ends yields the same pins; R730 adds `r730_module`.

**Not included:**
- RILA-S1, for lack of a lawfully obtained copy;
- readings from the 2026 conference volume that the printed edition does not support.

The layer adds no reading, value or identification beyond the listed, individually sourced corrections.
