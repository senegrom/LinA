"""
R710 -- THE CURRENT CORPUS: A DERIVED, VERSIONED LAYER WITH EVERY ADOPTED CORRECTION APPLIED
=============================================================================================

Why. The frozen baseline (data/lineara.xyz/inscriptions.json) stays the reproducibility anchor of every round, so
corrections have so far lived only as overlays (R654, R702, R708, R709) and edition notes. This round materialises
them once, as a derived corpus that new work can load directly: data/corpus_current/linear_a_current.json,
with a per-record change log (data/corpus_current/changelog.tsv) and a manifest of input hashes. The baseline is not
touched; re-running this script regenerates the layer byte for byte.

What is applied (every change asserts its 'before' value):
  M   support metadata: the 53 adopted R654 METADATA_CHANGES (incl. the Zakros tablets tagged 'Stone vessel').
  D   the one ADOPTED, edition-anchored R654 transcription decision (HT119 line 2: 67 -> 68).
  A   R709 illegible-sign splits (69 occurrences in 57 records): the spurious divider goes and the illegible sign
      becomes explicit: two adjoining syllabic fragments on one line become one damaged word 'X-[?]-Y'; a fragment
      on one side only becomes 'X-[?]' or '[?]-Y'; with no syllabic fragment the divider becomes the token '[?]'.
  B   R709 erased text: the erased tokens of HT115a, ARKH1b, ARKH3a, ZA21b and HT86b are removed. ZA Wc 2's
      duplicated text becomes one token 'A-TI-KA-A-DU-KO-[?]' (its last sign is [[MI]] in GORILA and the numeral 2
      for Anastasiadou 2026; the word division is undecided) with a flag.
  B2  R709 monogram: HT24a's KI-MA-RU / MA-RU-ME become KI + MA+RU and MA+RU+ME.
  C   R709 sign labels: '*904' -> '*319' and '*560' -> '*559' (the stored glyphs are A319 and A559).
  E   R715 errata, adopted by R716 (2026-09-26): erased text the baseline keeps live in seven more records (HT36,
      HT34, HT46b, HT127b, MA4b, KH8, PKZg22) is removed, tokens and glyphs in step; the four misread numerals take
      the edition's value, which their own glyphs already encode (HT127b KU-RO 292, HT67 KU-RO 420, HT131b
      PO-TO-KU-RO 452, HT107 86). The edits carry baseline token indices, so no earlier step may re-index these
      records (checked).
  F   the reading corrections of lineara.xyz PR #14 not adopted before (analysis/r728_pr14_errata.py), adopted by R728
      (2026-10-11): PE1's U-KA-RE-A-SE-SI-NA is two words; SYZa2's JA-SU-MA-TU-OLIV and U-NA-KA-NA-SI-OLE are a word
      and a logogram each, and its '1' is a word divider; SKOZc1 reads QA-KI-ZU; ZA6a loses a spurious divider and
      takes GORILA's line breaks; GOWc3's '20,2' is the numerals 20 and 2; KNZg57b's glyph strings become its own face
      B words (they were a copy of KNZg57a's face A), which are transliterated; HTW231d-f lose the string 'None'.
      Unlike A-E, F sets all five text fields of its records (words, transliteratedWords, translatedWords,
      parsedInscription, transcription) to the PR's values. The edits carry baseline token indices, and F's records
      must still equal the baseline when F runs (checked).
  G   what R728 left open (analysis/r729_open_items_errata.py), adopted by R729 (2026-10-12): HT24a's MA+RU ME group
      ends line .4 (GORILA I 42-43), its monogram is stored as U+106E2 in all five lines and labelled *559 (*559+ME
      with ME; KI stays its own token), and its translatedWords takes the same split and line; KH43's transcription
      stores U+106E2 and its group is the complex logogram *559+RE, not a syllabic word; HT119's glyph token, gloss
      and glyph strings follow step D's 68; HTWc3017's transcription loses a duplicated A629. Each G record names the
      earlier steps that touched it, and the edits name the tokens those steps left (checked when G runs).
  G2  GORILA's complex signs and R729's leads (analysis/r730_complex_signs_errata.py), adopted by R730 (2026-10-15):
      every GORILA complex sign the layer wrote as one hyphenated token is one token written with '+' (NE+KI+[ ],
      *805+MI, GRA+PA3, SI+CYP, *304+PA+CYP+D; the user's decisions of 2026-10-12 and 2026-10-14); twelve tokens that
      join a complex sign or a sign to an item GORILA's tabular copy sets apart and GORILA V indexes apart become two;
      HT23a's cups and HT82's vase take the glyphs every source's reading gives; fifteen labels follow the stored glyph's
      GORILA formula; words across a stone's corner are one token on the face line that holds most of their signs
      (KNZa10, PKZa11, PKZa14, and on Younger's reading IOZa16 and IOZa12; as lineara.xyz encodes KOZa1); HT127a's numeral
      takes GORILA's break, HT23b GORILA's and Younger's divider. G2 undoes five of step A's changes, which were not
      illegible signs: AP Za 2's two merges across a gap between fragments (the fragments are written apart, without the
      baseline's dividers), IO Za 2's merge across a partly preserved divider, and the lost signs at HT 27b and HT 140
      where Younger restores a divider apart from the word (the baseline's divider returns). G2 keeps all three token
      lists of its records in step (its guard checks the lengths and where dividers and line breaks fall). As in G, each
      record names the earlier steps that touched it.
  T   translatedWords in step (analysis/r731_open_leads_errata.py, adopted by R731, 2026-10-18; right after G2):
      translatedWords is re-aligned in 60 records (72 edits) by R730's rules: a merged word takes its label, a word with a
      lost sign keeps its gloss, a divider read as a sign takes '[?]', the glosses of removed text and step A's divider
      glosses go, and a gloss follows a reading an earlier step adopted (numerals, erasures inside a token). Relabelled
      tokens keep the site's gloss, and HT68's [?]-JU and ZAWc2's A-TI-KA-A-DU-KO-[?] take their labels (the user's
      decisions of 2026-10-18). Each record names the earlier steps that touched it, and its edits the baseline glosses
      they expect (checked when T runs).
  G3  the leads R730 left open (the same module, adopted by R731; after T and before H): dividers that GORILA and Younger print and
      the record lacks, dividers that render a lost sign or a lost element that step A missed, and step A's [?] undone
      (the baseline's divider returns) at HT 73.2, where both editions print a divider set apart from any word, and at HT
      W 231c, where Younger's bare bullet between breaks agrees with the record's divider; PK Za 12's
      dividers and HT 37's doubled one; the sign groups across a corner at PK Za 16 and PK Za 11 (A-DI-KI-TE-TE-[?]-[?]-RE:
      one [?] per lost sign); KH 85's A 633 and HT 24a's A 546 as one '+' token (*304+CYP, KI+*559); KH 103's OLE+JA and
      OLE+TA, PE Ws's GRA+TI+E and PE Wy 5's OLE+*307, logograms with an adjunct; the fragments that KN Zb 35, KN Zf 31
      and PK Za 8 joined, written apart; the [?] step A's composition lost at IO Za 11 and PL Zf 1. G3 runs with G2's guards (each
      record names the earlier steps, T included, that touched it), and every G3 record ends with its three token lists
      in step.
  G4  R731's open leads and the two censuses it did not do (analysis/r732_fields_round_errata.py, adopted by R732, the
      user's decisions of 2026-10-21; after G3 and before H): readings both editions print against the record's sign
      (HT Zd 157+156's NE and word-final *319, TL Za 1's SI, HT 17's *164 and 38, ZA 22's 7); the sheep and goat
      logograms that contradict GORILA V's index and Younger (19 tokens in 15 records, THE tab.4's two); lost signs both
      editions print that the record writes as a sign, a break or nothing (HT 115b, HT 62, KN Za 18, KN Za 19, HT 49a,
      HT 6b); signs and sign groups the editions set apart (KN Zc 6, HT 96a, PH(?)31b, KH 97a, THE Zb 13); line breaks no
      source prints; erased text (HT 10a, KH Wc 2123, KH 99, THE Zb 3); THE Zb 13's second 120, PS Za 2's '6', HT 111b's
      order, KH 79's transliteration; glyph-string errors; RA and TE for A802 and A800; the lost-sign rule (bracket-only
      lacuna tokens join their [?] token, and one [?] per lost sign where the editions agree on the count);
      parsedInscription follows the layer where the site's string is defective or stale; three Younger-only records; TY 2
      in GORILA V's structure (group | logogram | numeral); SAM Wa 1's Hieroglyphic seal impression and PH 28b's graffito
      leave the token lists.
      87 records, with G3's guards (each record names the earlier steps, T and G3 included, that touched it); every G4
      record ends with its three token lists in step.
  G5  GORILA V's corrigenda, duplicate records and R732's mechanical leads (analysis/r734_corrigenda_duplicates_errata.py,
      adopted by R734, the user's decisions of 2026-10-23 and 2026-10-24; after G4 and before H): the corrigenda that
      Younger shares against every field (MA 6a's 45, HT 128a .4's ]GRA 1 on a token line of its own) and HT 9b .1's
      illegible sign (WA-JA-PI-[?]); KN Zc 6's line breaks as GORILA IV 121 and the record's transcription print them;
      KAM Zb 1's parsedInscription writes its token's three lacunae; the three token lists of the eleven records that hold
      another record's signs a second time are emptied (KH 79, HT Wa 1733, KH Wc 2096, 2091, 2092 and 2089, PE Wy 5, KN
      Wb 50 and 51, MY Zf 1, FO Zc 1), each keeping its record, flags and the site's glyph strings; MY Zf 2's label AI
      for the Linear B glyph its transliteration held; KN Wa 51's token, the editions' unread sign [?] for MI. 18
      records, with G4's guards (each record names the earlier steps, T, G3 and G4 included, that touched it); every G5
      record ends with its three token lists in step.
  G6  PR #14's final build (analysis/r735_pr14_final_errata.py, adopted by R735, the user's answers of 2026-11-04,
      Q1 B and Q2 A; after G5 and before H): the corrections of the final build's 23 commits that LinA's rules admit:
      the token lines of HT 97a, MI 2 and PH 28b as the editions' tabular rows; MA 1a's check mark *903 and I-DU-WI,
      and HT 96a's TE and NI, written apart; PYR Wc 4's side b logogram *829; ZA 6a .9-10 I-SE-[?]; HT 72 .1's lost
      sign hyphenated into SI-VIR+[?]-[?]; the lost or unread signs Younger prints in a word at GO 2r, IO Za 11, SY Za
      12 and SY Za 8; AP Za 2's parsedInscription without the two divider glyphs the lists no longer hold; MA 4b's
      erased number 137 in the transcription; and, by the answer Q1 B, the sign position both editions place where
      Younger reads an unread sign and GORILA writes the word into the break (SY Za 1 JA-[?], ARKH 4a PI-TI-NE-A-[?],
      IO Za 2 I-[?]-[?]). 17 records, with G5's guards (each record names the earlier steps, T, G3, G4 and G5
      included, that touched it); every G6 record ends with its three token lists in step.
  G7  what R736's census of Younger's bullets found (analysis/r737_younger_census_errata.py, adopted by R737, the
      user's decisions of 2026-11-15; after G6 and before H): IO Za 2 .2's last word reads I-DA-[?], DA being GORILA V
      19's reading and, in the last state of his page, Younger's; the token takes DA in its glyph and transliteration,
      both glyph strings take it before the site's mark of the illegible sign, and the gloss stays. One record, with
      G6's guards (it names the earlier steps, G6 included, that touched it), ending with its three token lists in
      step. R737's other five decisions change no text: they are annotations (below).
  G8  the lost elements of four complex signs (analysis/r738_lost_elements_errata.py, adopted by R738: the user's
      answer of 2026-11-22 left the token form to the lead, and the lead's decision of 2026-11-23; after G7 and before
      H): KH 8 .3's VIR+[?] and MA 6 a.1's, c.1's and c.2's HIDE+[?] read VIR+[?]+[ ] and HIDE+[?]+[ ], the site's
      name of the sign with the layer's '+[ ]' for the lost element that both editions print, as R730's step G2 wrote
      it at TY 3a. transliteratedWords only: the glyph, the gloss and both glyph strings stay. Three records, with
      G7's guards (each names the earlier steps that touched it; MA 6c, which none touched, is edited at baseline
      indices), each ending with its three token lists in step.
  G9  where the printed edition and the last state of Younger's page agree against the record
      (analysis/r740_younger_later_text_errata.py, adopted by R740, the user's decisions of 2026-11-25; after G8 and
      before H): HT 154 .1's TI[ reads *21F[ (GORILA V 75's corrigendum and V 176's index; Younger's QIf-[); PK Za 27
      takes what the first edition's transcription and Younger print, a lacuna and a divider before JA-SA-SA-RA-ME, a
      divider after it, and U-NA-KA with a lacuna in its glyph for the whole word U-NA-KA-NA-SI (the edition's
      restoration is not written; the line break stays after the new divider, at the word boundary nearest the
      corner, as since step G2); LACH Za 1 reads ]MI (a lacuna before MI in the glyph) and SE and the fraction ³⁄₄
      apart, not a word SE-JE; HT 97b reads SA, *332 and ¹⁄₄, the three signs that GORILA draws and the record's
      transcription stores, for SA-RA₂. Glyphs, transliterations and glosses follow, and both glyph strings (HT 97b:
      parsedInscription alone). Four records, with G8's guards (none was touched by an earlier step, so each is edited
      at baseline indices), each ending with its three token lists in step; three of them change length.
  G10 the first editions newly read (analysis/r741_first_editions_errata.py, adopted by R741: the user's answers of
      2026-11-29 and the lead's decisions on them; after G9 and before H): PE Zb 7 .b reads JA-WA-VIR+[?] and one
      unread sign, [?], for JA-WA-PI and the numeral 1, and PE Zg 6 takes a divider after each of its two words and,
      after its second ruling, a lost line for 'inf. mut.' (a lone lacuna on a line of its own, the layer's form of a
      text broken below) (Hallager 2012 and the last state of Younger's page agree against the record, R740's rule);
      DRA Zg 1 reads DA-DU-*301-[?]-[?] (two signs present and not read, a lacuna each in the glyph, for the record's
      break) and THE Zb 15 reads SE-*332 for RE-SA (each record's own edition, where no source held supports the
      record); LACH Za 1's ]MI takes the gloss MI for the site's 'liquid?' (the user's answer 5), and THE Zb 5's JE
      the gloss JE for '3/4' (after the round's data review); the text of PE Wy 5 moves from the record PEZg5 to the
      record PEWy5, which R734 had emptied, and PEZg5's token lists are emptied (the lead's decision on the user's
      answer 4: by the ground R734 gave for this pair the text stands under the name that the list of 2011 and
      Younger's last page give the document); PEWy5's support becomes 'Nodule' (the site has 'Tablet'; the first
      build of R741-07 kept it, and the first chain on that layer moved the values of scripts that select tablets:
      R712's C02, C09, C16 and C25, R713's ledger total; C01, C07 and R525's count of administrative documents moved
      too, and do not go back with 'Nodule', since their test admits nodules): the layer's first change of a support
      on its own reading of a source (Hallager 2012's 'nodulus(?)', the list's class W, the layer's 'Nodule' of four
      of the seven W documents that the site's snapshot calls 'Tablet'; PE Ws and PH Wy 42 keep 'Tablet' until step
      G11), the lead's decision, strikeable; the context is not carried over (until step G11),
      and no other record's metadata changes in G10. Glyphs, transliterations and
      glosses follow, and both glyph strings (LACH Za 1 and THE Zb 5: translatedWords alone; PE Wy 5 and PE Zg 5:
      the token lists alone, the two glyph strings being equal; PE Wy 5 also its support, with a row of kind
      support_metadata). Eight records, with G9's guards (each names the
      earlier steps that touched it: LACH Za 1 G9, PE Zg 6 A and T, PE Wy 5 G3 and G5; the other five, which none
      touched, are edited at baseline indices; PE Wy 5 reads PE Zg 5's tokens from the corpus before PE Zg 5 is
      emptied), each ending with its three token lists in step; PE Zg 6, PE Wy 5 and PE Zg 5 change length.
  G11 metadata fields changed or filled on sources read in this round, and seven glosses
      (analysis/r742_metadata_errata.py, adopted by R742: the lead's decisions on the user's answer 3 of 2026-11-30;
      after G10 and before H): fifteen fields outside the text in thirteen records, ten in the eight items that
      R741's question 3 named and the user's answer 3 ordered (PE Zg 6 support 'Clay object' and context MMIII; DRA
      Zg 1 support 'Clay
      object' and site 'Drama'; THE Zg 5 support 'Clay object'; LACH Za 1 site 'Tel Lachish'; PE Ws and PH Wy 42
      support 'Nodule'; MA Zb 15 context MMIII; PE Wy 5 context LMIB) and five that the round's review found with a
      source read in this round (TRO Zg 1, TRO Zg 2, KY Zg 1 and TY Zg 1 support 'Clay object'; PETS Wc site
      'Petsophas'); four of the fifteen were empty and are filled (three contexts, DRA Zg 1's site); rows of kind
      support_metadata, site_metadata and context_metadata, each asserting the old value; 'Clay object', 'Drama', 'Tel Lachish' and
      'Petsophas' are new values of their fields; and seven broken lone signs take their label as their gloss (HT 56a
      SA[, HT 108 JU[, HT 113ter ]MI[, IO Za 3 AU[, KH 1 and KH 50 ]JE, KN Zb 4 ]JU; translatedWords alone, each
      guarding its glyph and label). Twenty records, with G10's guards (each names the earlier steps that touched
      it); no glyph and no label changes.
  G12 two readings of the first edition of the Petras inscriptions, and three fields outside the text
      (analysis/r743_petras_first_edition_errata.py, adopted by R743: the lead's decisions on the user's answer 4
      of 2026-12-06; after G11 and before H): PE Zb 3's one token of eleven signs becomes two sign groups and a
      ligature, A-KA-RA | KI-TA-NA-SI-JA-SE | VIR+[?]+ZA, as the first edition (Tsipopoulou and Hallager 1996) and
      Younger have them (the glosses are the labels; no glyph string changes); PE Zc 4, which held two readings of
      the same two signs as text, ]A-JA[ ≈ ]JA-SI[, takes the one that the first edition holds most likely, in
      its three token lists and in both glyph strings; AN Zb 1's site 'Anemospilia' and IN Zb 1's site 'Inatos',
      which were empty, each from the paper that the record's own link opens; and PK Zg 22's support 'Clay
      object' (the record's own pictures are the first edition's pierced clay disc); rows of kind site_metadata
      and support_metadata, each asserting the old value; 'Anemospilia' and 'Inatos' are new values of their
      field. Five records, with G11's guards (each names the earlier steps that touched it: PK Zg 22 E, T and G4,
      the other four none). PE 1 and PE 2 are not changed: where the first edition and Younger differ, the text
      stays and the difference is an open variant (R731's rule).
  G13 four questions that R743 and R744 left open, decided (analysis/r746_dates_sites_phaistos_errata.py, adopted
      by R746: decided on the user's side on 2026-12-20, on the lead's recommendations, with the lead's own
      decisions inside the round, which the module's DECISIONS names and the user can strike; after G12 and
      before H):
      the field context of 102 records, empty until then, takes the period that R744's dating table reads for the
      record from Younger's page (81 from the head of the record's entry, 21 from the statement over the section
      of Zakros; no value is new to the field); the site of the twelve records named ARKH becomes 'Arkhanes'
      and that of ARG Zg 1 'Argos', two new values of the field; PH Wc 46, which held a syllabogram joined to
      *328, a '≈' and a TI, takes the sign and the fraction that GORILA V's index and Younger have, *328 | ¹⁄₄,
      in its three token lists and in both glyph strings; and four records of Phaistos that joined by a hyphen
      signs that GORILA V's index enters singly and Younger sets apart or divides otherwise are parted, the order
      of their tokens kept: PH 13 a (HIDE+[?] | *328, the break mark set beside the sign 328, so that
      parsedInscription changes), PH 13 c (]TE | ZU), PH 12 a (VIR+[?] | *339 | HIDE+[?]) and PH 9 b (*412-VS |
      VIN). Rows of kind context_metadata and site_metadata, each asserting the old value. 110 records, with
      G12's guards (each names the earlier steps that touched it). Seventeen of the table's 119 rows are not
      written, each with a flag: the fourteen that the table marks as doubted, by R743's rule for a context as
      it stood (a source gives it without reserve and in a value of the field); KN 49, by a case that R743 did
      not meet (MM IIA is no value of the field); and KH 94 and KH 99, by a condition of the round's own, that
      no edition held has the piece out of its context (the periods of their deposits are no values of the field
      either). What was decided had 117 of the 119 written and KH 94 and KH 99 waiting: that fifteen more are
      held back is the lead's, and so are two of the four parted records of Phaistos, PH 13 c (the lead's
      addition to PH 12 a and PH 13 a, which were decided) and PH 9 b (the independent reviewer's find).
  H   hidden damage made explicit: a syllabic token whose glyph carries a lacuna gets the break in its transliteration
      (']' before, '[' after, '[?]' inside, as in the printed editions), so transliteration-only readers see what the
      glyph field already records. Numerals and fractions keep their glyph marks only. Since R731 (the user's decisions
      of 2026-10-18) the test is R731's wide line: every part of a multi-sign token is a syllabic value or a sign written
      by number, a single token is a syllabic value other than NI, or one of three signs written by number that GORILA
      prints inside a broken sign group; logograms keep their damage in the glyph field only (107 of R730's rows are
      withheld, and recorded). Where the inner lacuna is the edge of an editorial restoration, the restored signs are
      written with edge brackets (IO Za 2's JA-SA-SA-RA[-ME, U-NA-KA-NA-]SI[; ZA 11a's damaged space ME[-]TA₂), and the
      real losses keep '[?]'. Since R732 a token whose only damage mark is a lost sign's [?] also takes ']' / '[' where its
      glyph starts / ends with a lacuna the [?] does not account for (R732-04's edge marks, 10 rows: ]NE-[?]-KI,
      [?]-[?]-TA-NE[, ...). R734 keeps R732's rule; on its layer step H writes 613 rows and withholds 111 marks (step G5
      removes the rows on KH 79 and HT 9b, and HT 128a's new GRA adds a withheld mark). R735 keeps it too: on its layer
      step H writes 607 rows, 11 of them edge marks (step G6 removes six rows where a token now ends with [?], and GO
      2r's ]SE[ becomes the edge mark [?]-SE[), and withholds 111 marks. R737 keeps it as well, and step G7 moves no
      row (607 rows, 11 edge marks, 111 marks withheld). R738 keeps it too, and step G8 moves no row (none of its
      four tokens takes a mark). R740 keeps it too; step G9 moves three rows (the row on HT 154 .1's TI goes, as G9
      writes the break itself, *21F[; LACH Za 1's MI takes ]MI, and PK Za 27's U-NA-KA takes U-NA-KA[), so it writes
      608 rows and still withholds 111 marks. R741 keeps it too; step G10 moves one row (DRA Zg 1's DA-DU-*301[ goes:
      a token that ends with its lost signs' [?] takes no mark, by R731's rule or by R732-04's edge marks), so it
      writes 607 rows and still withholds 111 marks; PE Zb 7's new [?] and JA-WA-VIR+[?] and PE Zg 6's lost line
      take none. R742 keeps it too; step G11 changes no glyph and no label, and step H writes the same 607 rows and
      withholds the same 111 marks. R743 keeps it too; step G12 moves PE Zc 4's rows alone (the record has one
      row, ]JA-SI[ at its first token, where it had two: the reading ]A-JA[ leaves the text), so it writes 606
      rows and still withholds 111 marks. R746 keeps it too; step G13 changes one row (PH 13 c's ]TE-ZU becomes
      ]TE) and gives PH 13 a's *328 a withheld mark (*328[), so it writes 606 rows and withholds 112 marks.
      Before R731
      (build(with_r731=False)) the test was R710's sign test on the label, which also bracketed single logograms (R730
      counts at least 79 on its layer), and every inner lacuna was written '[?]'.
translatedWords keeps the site's glosses. Since R731's step T every record has its three token lists in step (the same
length, dividers and line breaks at the same indices; checked when the layer is written); relabels keep the site's gloss
by design (usually the old label: step C's *560 and *904, G's *560 and *560-RE, G2's and G3's relabels), and F, G, G2, G3,
G4, G5 and G6 set it for their own records (F with the PR's values; the others with the site's glosses; G4's, G5's and
G6's glosses follow the readings they adopt, and a word with a lost sign keeps its gloss; G7's token keeps the site's
gloss, and G8 changes transliteratedWords alone; G9's new tokens take their labels (HT 154's *21F[, HT 97b's three,
LACH Za 1's SE and fraction: not the site's glosses of a lone *21F or SA), PK Za 27's fragment takes the site's gloss
of U-NA-KA at PK Za 20, and a token that the step does not rewrite keeps the site's: LACH Za 1's ]MI stays 'liquid?',
the site's gloss of a lone MI, although the edition reads the sign as the end of a word; since G10 its gloss is MI,
the user's answer 5 of 2026-11-29, and THE Zb 5's JE is glossed JE for the site's '3/4'; G10's other tokens take their
labels, DRA Zg 1's word keeps its gloss DA-DU-*301, as a word with a lost sign does, and PE Wy 5's tokens keep PE Zg 5's
glosses; since G11 seven more broken lone signs are glossed with their label, and four keep the site's gloss: HT 135a's
]MI, KH 9's MI[, ZA 20's ]MI[ and HT 23b's ]MU[; G12's tokens take their labels). Without R731, records that
A, B or E re-indexed have translatedWords of a different length from the other two lists, and records that A, C or E
corrected in place keep the old gloss there (R729 and R730 count both).
Recorded, not applied (record-level 'r710' annotations): the R654 OPEN_VARIANT decisions (baseline and alternative
readings with their sources) and MA4a's 53 / 63 (R728); the R709 flags (MI Zb 3: Cypro-Minoan attribution by Donnelly
2026) and R728's (KN Zg 57b: face B's reading unverified). R729 adds open variants for upstream lineara.xyz 9c81beb's
split of *304+PA (six records), HTWc3017's divider and HTWa1021bis's second sign; puts R654's GO 2 variant on GO2r;
notes where R635's SigLA order is a sort artefact (GO 2, KN Za 10, KH 104) and where a step rewrote a variant's locus
(AP Za 2, KN Za 10, PK 1, PE 1, PE 2); and moves the R654 variants that steps A and E settled (HT94b; HT107, HT127b,
HT131b, HT67, TY2) to 'resolved_variants', with R654's fields unchanged. R730 adds 20 open variants (readings the
printed pages do not settle, among them HT24a's GORILA-only dividers), replaces R729's 'layer' notes on AP Za 2 and KN Za
10, adds 'layer' notes to R729's six variants on the roundel and nodule pairs (G2 writes their token with '+'), and
resolves KN Za 10's variant (steps A and G2). R729's pass reads G2's records as they stood before G2. R731 adds 28 open
variants in 26 records (dividers that only GORILA or only Younger prints, HT 43's A 517, the loci of its own changes), a
flag on KN Zg 57a, notes on R730's variants at HT 27b (whose 'layer' entry goes: step H no longer marks GRA), HT 33 and HT
24a (loci G3 moved), and rewrites the translatedWords text of R729's six resolutions. Steps T, G3 and R731's H run on the
corpus forked after G2: a copy runs R730's tail (the old step H, R729's and R730's passes), and R731's pass re-checks the
inherited annotations against the new layer. R732 adds open variants (dividers one edition prints, readings the editions
do not share, TY 2's seven, KO(?) Zf 2's and PH Zb 5's GORILA readings, MA 6a's 45), moves R654's HT 10a and HT 17
variants, which step G4 settles, to 'resolved_variants', notes KH 7a's R730 variant (whose 'layer' entry goes: the edge
mark writes ]NE-[?]-KI), and adds flags (HT Zd 157+156, KN Wc 43, MI 2, PH 28b, PYR Wc 4, PYR Zb 5, PK Zb ?, SAM Wa 1,
KH 79). Steps G4 and R732's H run on the corpus forked a second time, after G3: the copy runs R731's tail (R731's step H
and pass), and R732's pass re-checks every inherited annotation against the new layer. R734 adds open variants (GORILA
V's corrigenda against Younger, Younger's KI+ME against his own number, the keepers of the emptied records, and by the
user's decision Q5 B the editions' alternatives: GORILA V's corrigenda apparatus and R732's sampled alternatives),
moves R732's MA 6a variant, which step G5 settles, to 'resolved_variants' (matched by its locus and its 'R732:' source),
and adds flags (duplicate_record on the emptied records, KH 79's after R732's; concordance_uncertain, THE Zb 13;
reading_unsupported, HT 60; uncounted_gap, PR Za 1, PK Za 12, KH 94, PE 2). Steps G5 and H run on the corpus forked a
third time, after G4: the copy runs R732's tail (R732's step H and pass), and R734's pass re-checks every inherited
annotation against the new layer (R732's own resolutions as R732 made them). R735 adds an open variant (MI 2 .1, where
GORILA prints the break alone and Younger reads an unread sign), notes on the inherited variants whose loci step G6
moves (MA 1a, MI 2, PH 28b, HT 96a, HT 72; IO Za 2's R731 variant, whose 'layer' entry gives way to I-[?]-[?]), and
flags (attribution_disputed, KN Ze 44; and on MI 2, PH 28b and PYR Wc 4, the resolution of R732's flags). Steps G6 and
H run on the corpus forked a fourth time, after G5: the copy runs R734's tail (R732's step H and R734's pass), and
R735's pass re-checks every inherited annotation against the new layer (R734's own resolution as R734 made it). R737
adds two open variants (PE Zb 7 .b, Younger's later reading against his page of 2019 and the record; CR Zg 3, his lost
element and alternative against the record's three sign tokens), a note on R732's SY Za 3 variant (Younger's own page
prints the run with no space at its joints), flags (lost_element_not_in_label, KH 8, MA 6a and MA 6c;
divider_or_unread_sign, PSI Za 2, KN 49, SY Za 11 and SY Za 12; attribution_disputed, CR Zg 3), and moves R731's IO Za
2 variant, which step G7 settles, to 'resolved_variants' (with R735's note on it, whose token check gives way). Steps
G7 and H run on the corpus forked a fifth time, after G6: the copy runs R735's tail (R732's step H and R735's pass),
and R737's pass re-checks every inherited annotation against the new layer. R738 withdraws R737's three flags
lost_element_not_in_label (KH 8, MA 6a and MA 6c), which step G8 makes false, and adds an open variant (SKO Zc 1,
Younger's ]QA-KI-TI[ against the first edition's ]QA-KI-ZU[, which the layer follows since step F). Steps G8 and H run
on the corpus forked a sixth time, after G7: the copy runs R737's tail (R732's step H and R737's pass), and R738's pass
re-checks every inherited annotation against the new layer (R737's own resolution as R737 made it). R740 moves
R734's HT 154 variant and R732's HT 97b variant, which step G9 settles, to 'resolved_variants', adds notes to six
inherited variants (HT 9a, HT 17, HT 19, HT 42+59 and KH 94: Younger's later text; PE Zg 5: the name PE Wy 5 has
sources), replaces the texts of R734's duplicate flag on PE Wy 5 and of R732's flag on SAM Wa 1, and adds eleven open
variants (HT 8b, KH 21, PH 22a, ZA Zg 34, MA Zb 15, PE Zg 6, LACH Za 1, HT 97b, PK Za 27, DRA Zg 1 and THE Zb 15) and
29 flags (attribution_disputed on thirteen records of documents that Del Freo and Zurbach 2011 list as doubtful;
concordance_uncertain; younger_later_text; reading_unverified). Steps G9 and H run on the corpus
forked a seventh time, after G8: the copy runs R738's tail (R732's step H and R738's pass), and R740's pass re-checks
every inherited annotation against the new layer. R741 moves R740's variants on DRA Zg 1, THE Zb 15 and PE Zg 6 and
R737's on PE Zb 7 .b, which step G10 settles, to 'resolved_variants'; replaces R740's variant on MA Zb 15 in place (the
record's fraction is the first edition's, Pelon 1995); moves R734's variant on PE Zg 5 with the text to PE Wy 5; adds
a note to R740's variant on HT 97b (Tzachili and Karnava 2016, n. 11); withdraws R740's flag concordance_uncertain on
MA Zb 15; replaces in place the texts of eleven inherited flags (PE Wy 5's duplicate flag, whose kind becomes
support_changed: the record holds the text, its support is 'Nodule' since G10 and its context empty until G11; DRA Zg
1's
and THE Zb 15's, which G10 makes false, and LACH Za 1's, which it makes incomplete; the ending of the lead's
extension on KN Wc 23, KN Wc 43, NE Za 1, PK Zb 23 and TI Zb 1; THE Zb 7's, whose kind becomes attribution_disputed,
and THE Zb 5's); and adds four open variants (PE Zb 7 .a, PE Zg 6's
second ruling, THE Zb 7 and THE Zb 5) and a flag duplicate_record on PE Zg 5, the emptied record. Steps G10
and H run on the corpus forked an eighth time, after G9: the copy runs R740's tail (R732's step H and R740's pass),
and R741's pass re-checks every inherited annotation against the new layer. R742 replaces in place the texts of
four inherited flags (PE Wy 5's support_changed flag: the recount of the scripts that read the field, the context
that G11 writes, the supports of PE Ws and PH Wy 42, and the first edition, Tsipopoulou and Hallager 1996, read in
R742; PE Zg 5's duplicate_record flag: the count of 'Stone object' and the first edition's name; PK Zg 22's
concordance_uncertain flag: its support fits neither object and is left; PE 2's uncounted_gap flag: the first
edition is held since R742 and not read for this text), appends a note to PE Wy 5's open variant
(the first edition prints the two signs apart; the variant stays open), and adds an open variant (KH 50 .2, GORILA's
numeral 1 against Younger's and the record's 2), one flag per changed field (support_changed, site_changed,
context_changed: fifteen), four flags site_gloss_kept (HT 135a, KH 9, ZA 20, HT 23b: the place examined and the
site's gloss left), a flag concordance_uncertain on PE Zb and a flag attribution_disputed on PE Wy 5 (its first
editors' own doubt). Steps G11 and H run on the corpus forked a ninth time, after G10: the copy runs R741's tail
(R732's step H and R741's pass), and R742's pass re-checks every inherited annotation against the new layer. R743
moves R654's variant on PE 1's first line to 'resolved_variants' (the first edition, read in R743, has the two words
that the layer has since step F; no row of step G12 settles it), adds five open variants (the first edition against
Younger: PE 1's two dividers, PE 2's four signs and two sign groups in the gap, PK Zg 22's signs; the divider of
PE Zb 3's drawings; and the first edition's other reading of PE Zc 4), appends a note to R654's variant on PE 2, to
PE Wy 5's variant and to R737's on CR Zg 3, replaces in place the texts of five inherited flags (PE 2's
uncounted_gap flag: what the first edition counts; PE Zg 5's duplicate_record flag: the count of 'Stone object'; PH
Wy 42's support_changed flag: PK Wy 22's support; CR Zg 3's attribution_disputed flag: what CMS XI no. 311, read in
R743, has; SAM We 4's younger_later_text flag: which volume of CMS is not held) and adds
eleven flags (one per changed field: site_changed, support_changed;
concordance_uncertain_resolved on PK Zg 22 and PK Zb 24, each after the older flag, which stands as written;
context_kept_empty on the six records whose empty context was examined and left empty: PE 1, PE 2, AN Zb 1, IN Zb
1, PK Zg 22 and PK Zb 24). Steps G12 and H run on the corpus forked a tenth time, after G11: the copy runs R742's
tail (R732's step H and R742's pass), and R743's pass re-checks every inherited annotation against the new layer.
R746 adds fifteen open variants (at PH 12 a Younger's sign groups and order, and the spacing of GORILA I's tabular
copy; Younger's order at PH 13 a; the copy's order at PH 13 c; the tabular copy's two signs side by side at PH 9 b;
and, on the ten records of the Arkhanes tablets, their date, for which three sources held name three dates),
appends a note to R731's variant on PH 12 a, replaces in place the texts of two inherited flags (AN Zb 1's
site_changed flag: the twelve records named ARKH have 'Arkhanes' now; PH 9 b's younger_later_text flag: the token
is two, and GORILA V 314 is read) and adds 132 flags (one per changed field: site_changed, context_changed; and
context_kept_empty on the seventeen rows of the dating table that are not written). Steps G13 and H run on the corpus
forked an eleventh time, after G12: the copy runs R743's tail (R732's step H and R743's pass), and R746's pass
re-checks every inherited annotation against the new layer.
Not included: RILA-S1 (no lawful copy), readings from the 2026 volume that the printed edition does not support.
build() is the current layer; build(with_r746=False) is R743's layer (2a2a7e75...); build(with_r743=False) is
R742's layer (dbfa13cd...); build(with_r742=False) is R741's
layer (c0fa041d...); build(with_r741=False) is
R740's layer (48ddd0cb...); build(with_r740=False) is R738's
layer (cd506675...); build(with_r738=False) is R737's
layer (8c6ee7ec...); build(with_r737=False) is R735's
layer (34cde298...); build(with_r735=False) is R734's layer (9dfbc914...); build(with_r734=False) is R732's
(1300f4e6...); build(with_r732=False) is R731's (6b7bdb99...); build(with_r731=False) is R730's (7693d51e...);
build(with_r730=False) is R729's (d8a5fedc...); build(with_r729=False) is R728's (f42b392e...); build(with_r728=False)
is R716's (7ad438c9...); build(with_r715=False, with_r728=False) is the layer before R716 (3bc21e1c...).

Claim ceiling. A data layer. It adds no reading, value or identification beyond the listed, individually sourced
corrections. Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import copy
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_DIR = ROOT / "data" / "corpus_current"
OUT_JSON = OUT_DIR / "linear_a_current.json"
OUT_LOG = OUT_DIR / "changelog.tsv"
OUT_MANIFEST = OUT_DIR / "manifest.json"
OUT_RESULTS = ROOT / "analysis" / "r710_current_corpus_results.txt"
R709_JSON = ROOT / "reports" / "r709" / "plate_collation_errata.json"
LACUNA = "\U0001076B"
DIVIDER = "\U00010101"
SIGN = re.compile(r"^(?:[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?)$")
LABEL_FIXES = {"*904": "*319", "*560": "*559"}
FLAGS = {"MIZb3": ["attribution_disputed: read as Cypro-Minoan CM 023-082 by Donnelly (Salgarella & Petrakis 2026, "
                   "71-72); listed as doubtful (D 9) in RILA-S1"],
         "ZAWc2": ["segmentation_uncertain", "final_sign_contested: [[MI]] (GORILA II 98) vs numeral 2 (Anastasiadou "
                   "2026, 37-41, after Perna 1994)"]}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r654d = _load("r654_consensus_translation_data", "analysis/r654_consensus_translation_data.py")
r709 = _load("r709_for_r710", "analysis/r709_plate_collation_errata.py")
r715 = _load("r715_for_r710", "analysis/r715_reader_collation_errata.py")
r728 = _load("r728_for_r710", "analysis/r728_pr14_errata.py")
r729 = _load("r729_for_r710", "analysis/r729_open_items_errata.py")
r730 = _load("r730_for_r710", "analysis/r730_complex_signs_errata.py")
r731 = _load("r731_for_r710", "analysis/r731_open_leads_errata.py")
r732 = _load("r732_for_r710", "analysis/r732_fields_round_errata.py")
r734 = _load("r734_for_r710", "analysis/r734_corrigenda_duplicates_errata.py")
r735 = _load("r735_for_r710", "analysis/r735_pr14_final_errata.py")
r737 = _load("r737_for_r710", "analysis/r737_younger_census_errata.py")
r738 = _load("r738_for_r710", "analysis/r738_lost_elements_errata.py")
r740 = _load("r740_for_r710", "analysis/r740_younger_later_text_errata.py")
r741 = _load("r741_for_r710", "analysis/r741_first_editions_errata.py")
r742 = _load("r742_for_r710", "analysis/r742_metadata_errata.py")
r743 = _load("r743_for_r710", "analysis/r743_petras_first_edition_errata.py")
r746 = _load("r746_for_r710", "analysis/r746_dates_sites_phaistos_errata.py")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha256(path: Path) -> str:
    """sha256 with CRLF read as LF. The module pins use it: the modules carry no -text attribute, so a checkout with
    git's autocrlf gives them CRLF line ends, and a raw hash would move although the code did not."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def is_syllabic(tok: str) -> bool:
    return bool(tok) and all(p and SIGN.match(p) for p in tok.split("-"))


class Log:
    def __init__(self):
        self.rows = []
        self.by_rec = collections.defaultdict(list)
        self.held = {}          # R731's step H: {(record, token index): (token, the mark withheld)}; logged nowhere else

    def add(self, rid, cid, kind, locus, before, after, ref):
        self.rows.append((rid, cid, kind, str(locus), before, after, ref))
        if cid not in self.by_rec[rid]:
            self.by_rec[rid].append(cid)


# ----------------------------------------------------------------------------
# M, D
# ----------------------------------------------------------------------------

def apply_metadata(corpus, log):
    for rid, (before, after, reason) in sorted(r654d.METADATA_CHANGES.items()):
        rec = corpus.get(rid)
        if rec is None:
            continue
        if rec.get("support") != before:
            raise AssertionError(f"M {rid}: support {rec.get('support')!r} != {before!r}")
        rec["support"] = after
        log.add(rid, "M", "support_metadata", "support", before, after, f"R654 METADATA_CHANGES ({reason})")


def apply_adopted_decisions(corpus, log):
    n = 0
    for d in r654d.DECISIONS:
        if d.decision_class != "ADOPTED" or not d.status.startswith("EDITION_ANCHORED"):
            continue
        rec = corpus[d.record_id]
        tw = rec["transliteratedWords"]
        m = re.match(r"line (\d+)", d.locus)
        line_no = int(m.group(1)) if m else None
        line, hits = 1, []
        for i, t in enumerate(tw):
            if t == "\n":
                line += 1
                continue
            if t == d.baseline and (line_no is None or line == line_no):
                hits.append(i)
        if len(hits) != 1:
            raise AssertionError(f"D {d.decision_id}: {len(hits)} candidate tokens for {d.baseline!r} at {d.locus}")
        tw[hits[0]] = d.selected
        log.add(d.record_id, "D", "adopted_reading", f"{d.locus} (token {hits[0]})", d.baseline, d.selected,
                f"R654 {d.decision_id} ({d.status}; {d.source})")
        n += 1
    return n


def open_variants():
    out = collections.defaultdict(list)
    for d in r654d.DECISIONS:
        if d.decision_class == "OPEN_VARIANT":
            out[d.record_id].append({"locus": d.locus, "baseline": d.baseline, "alternative": d.alternative,
                                     "status": d.status, "source": d.source})
    return out


# ----------------------------------------------------------------------------
# A: illegible-sign splits (computed on the baseline, applied per record in one pass)
# ----------------------------------------------------------------------------

def apply_splits(corpus, splits, log):
    by_rec = collections.defaultdict(list)
    for s in splits:
        by_rec[s["record"]].append(s)
    for rid, occ in sorted(by_rec.items()):
        rec = corpus[rid]
        tw, gw = list(rec["transliteratedWords"]), list(rec["words"])
        drop, repl = set(), {}
        for s in occ:
            d = s["divider_index"]
            if tw[d] != DIVIDER:
                raise AssertionError(f"A {rid}: token {d} is not a divider")
            frag = {f["side"]: f["index"] for f in s["fragments"]}
            L, R = frag.get("left"), frag.get("right")
            if L is not None and R is not None and L == d - 1 and R == d + 1:
                repl[L] = (f"{tw[L]}-[?]-{tw[R]}", gw[L] + gw[R])
                drop.update({d, R})
                how = "merged"
            elif L is not None or R is not None:
                if L is not None:
                    repl[L] = (tw[L] + "-[?]", gw[L])
                if R is not None:
                    repl[R] = ("[?]-" + tw[R], gw[R])
                drop.add(d)
                how = "marked"
            else:
                repl[d] = ("[?]", LACUNA)
                how = "divider->[?]"
            before = " | ".join(tw[i] for i in (L, d, R) if i is not None).replace(DIVIDER, "DIVIDER")
            after = " ".join(repl[i][0] for i in sorted(repl) if i in (L, d, R))
            log.add(rid, "A", f"illegible_sign_split ({how})", f"divider token {d}", before, after,
                    "R709 part A (GORILA / Younger one-illegible-sign notation)")
        new_tw, new_gw = [], []
        for i, (t, g) in enumerate(zip(tw, gw)):
            if i in drop:
                continue
            if i in repl:
                t, g = repl[i]
            new_tw.append(t)
            new_gw.append(g)
        rec["transliteratedWords"], rec["words"] = new_tw, new_gw


# ----------------------------------------------------------------------------
# B, B2, C
# ----------------------------------------------------------------------------

def apply_erasures(corpus, log):
    for rid, spec in r709.ERASED_OVERLAY.items():
        rec = corpus[rid]
        tw, gw = rec["transliteratedWords"], rec["words"]
        for i, tok in spec["delete"]:
            if tw[i] != tok:
                raise AssertionError(f"B {rid}[{i}]: {tw[i]!r} != {tok!r}")
        drop = {i for i, _ in spec["delete"]}
        if rid == "ZAWc2":
            g = gw[0]
            keep_tw, keep_gw = ["A-TI-KA-A-DU-KO-[?]"], [g[:-1] + LACUNA]
            log.add(rid, "B", "duplicate_and_contested_sign", "tokens 0-2",
                    "A-TI-KA-A-DU-KO-MI / A-TI-KA-A-DU-KO-MI", keep_tw[0], spec["ref"])
        else:
            keep_tw, keep_gw = [], []
            removed = [tw[i].replace(DIVIDER, "DIVIDER") for i in sorted(drop) if tw[i] != "\n"]
            log.add(rid, "B", "erased_text_removed", f"tokens {sorted(drop)}", " ".join(removed), "", spec["ref"])
        first = min(drop)
        rec["transliteratedWords"] = [t for i, t in enumerate(tw) if i < first and i not in drop] + keep_tw + \
                                     [t for i, t in enumerate(tw) if i > first and i not in drop]
        rec["words"] = [g for i, g in enumerate(gw) if i < first and i not in drop] + keep_gw + \
                       [g for i, g in enumerate(gw) if i > first and i not in drop]


def apply_r715(corpus, log, reindexed: set) -> int:
    recs = sorted(set(r715.ERASED_LIVE) | set(r715.NUMERAL_MISREAD))
    clash = set(recs) & reindexed
    if clash:
        raise AssertionError(f"E: records re-indexed by an earlier step: {sorted(clash)}")
    n = 0
    for rid in recs:
        for kind, locus, before, after, ref in r715.apply_record(rid, corpus[rid]):
            log.add(rid, "E", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r728(corpus, base, log, reindexed: set) -> int:
    """Step F. Its edits carry baseline indices: no earlier step may have touched the text of its records (the support
    field, which step M corrects, is not text)."""
    recs = sorted(r728.TEXT)
    clash = set(recs) & reindexed
    if clash:
        raise AssertionError(f"F: records re-indexed by an earlier step: {sorted(clash)}")
    n = 0
    for rid in recs:
        moved = [f for f in r728.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
        if moved:
            raise AssertionError(f"F {rid}: {moved} differ from the baseline before step F")
        for kind, locus, before, after, ref in r728.apply_record(rid, corpus[rid]):
            log.add(rid, "F", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r729(corpus, base, log, reindexed: set) -> int:
    """Step G, after F and before H. Each record names the correction classes earlier steps logged for it (M aside),
    and they must be exactly those. A record no earlier step touched is edited at baseline indices and must still equal
    the baseline in all five text fields, as for F; the edits of the others name the tokens the earlier steps left."""
    n = 0
    for rid in sorted(r729.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r729.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G {rid}: re-indexed by an earlier step")
            moved = [f for f in r729.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G {rid}: {moved} differ from the baseline before step G")
        for kind, locus, before, after, ref in r729.apply_record(rid, corpus[rid]):
            log.add(rid, "G", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r730(corpus, base, log, reindexed: set) -> int:
    """Step G2, after G and before H, with step G's guards: each record names the correction classes earlier steps
    logged for it (M aside), and they must be exactly those; a record no earlier step touched is edited at baseline
    indices and must still equal the baseline in all five text fields and must not have been re-indexed."""
    n = 0
    for rid in sorted(r730.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r730.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G2 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G2 {rid}: re-indexed by an earlier step")
            moved = [f for f in r730.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G2 {rid}: {moved} differ from the baseline before step G2")
        for kind, locus, before, after, ref in r730.apply_record(rid, corpus[rid]):
            log.add(rid, "G2", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r731_glosses(corpus, base, log) -> int:
    """Step T, right after the fork. Each record names the correction classes earlier steps logged for it (M aside), and
    they must be exactly those; its translatedWords must still be the baseline's, and its edits name the baseline glosses
    they expect; its three token lists end in step. The records that keep the site's gloss (step C's relabels) are
    checked to carry step C only."""
    for rid in r731.RELABELS_KEEP_SITE_GLOSS:
        if [c for c in log.by_rec.get(rid, []) if c != "M"] != ["C"]:
            raise AssertionError(f"T {rid}: a record that keeps the site's gloss carries steps other than C")
    n = 0
    for rid in sorted(r731.GLOSSES):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r731.GLOSSES[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"T {rid}: earlier steps {prior} != declared {declared}")
        if corpus[rid].get("translatedWords") != base[rid].get("translatedWords"):
            raise AssertionError(f"T {rid}: translatedWords is not the baseline's before step T")
        for kind, locus, before, after, ref in r731.apply_glosses(rid, corpus[rid]):
            log.add(rid, "T", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r731(corpus, base, log, reindexed: set) -> int:
    """Step G3, after T and before H, with step G2's guards: each record names the correction classes earlier steps
    logged for it (M aside, T included), and they must be exactly those; a record no earlier step touched is edited at
    baseline indices and must still equal the baseline in all five text fields and must not have been re-indexed; every
    G3 record ends with its three token lists in step."""
    n = 0
    for rid in sorted(r731.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r731.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G3 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G3 {rid}: re-indexed by an earlier step")
            moved = [f for f in r731.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G3 {rid}: {moved} differ from the baseline before step G3")
        for kind, locus, before, after, ref in r731.apply_record(rid, corpus[rid]):
            log.add(rid, "G3", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r732(corpus, base, log, reindexed: set) -> int:
    """Step G4, after G3 and before H, with step G3's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 included), and they must be exactly those; a record no earlier step touched is
    edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G4 record ends with its three token lists in step."""
    n = 0
    for rid in sorted(r732.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r732.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G4 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G4 {rid}: re-indexed by an earlier step")
            moved = [f for f in r732.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G4 {rid}: {moved} differ from the baseline before step G4")
        for kind, locus, before, after, ref in r732.apply_record(rid, corpus[rid]):
            log.add(rid, "G4", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r734(corpus, base, log, reindexed: set) -> int:
    """Step G5, after G4 and before H, with step G4's guards: each record names the correction classes earlier steps
    logged for it (M aside, T, G3 and G4 included), and they must be exactly those; a record no earlier step touched is
    edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G5 record ends with its three token lists in step (an emptied record's three lists are empty)."""
    n = 0
    for rid in sorted(r734.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r734.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G5 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G5 {rid}: re-indexed by an earlier step")
            moved = [f for f in r734.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G5 {rid}: {moved} differ from the baseline before step G5")
        for kind, locus, before, after, ref in r734.apply_record(rid, corpus[rid]):
            log.add(rid, "G5", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r735(corpus, base, log, reindexed: set) -> int:
    """Step G6, after G5 and before H, with step G5's guards: each record names the correction classes earlier steps
    logged for it (M aside, T, G3, G4 and G5 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G6 record ends with its three token lists in step."""
    n = 0
    for rid in sorted(r735.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r735.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G6 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G6 {rid}: re-indexed by an earlier step")
            moved = [f for f in r735.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G6 {rid}: {moved} differ from the baseline before step G6")
        for kind, locus, before, after, ref in r735.apply_record(rid, corpus[rid]):
            log.add(rid, "G6", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r737(corpus, base, log, reindexed: set) -> int:
    """Step G7, after G6 and before H, with step G6's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G6 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G7 record ends with its three token lists in step."""
    n = 0
    for rid in sorted(r737.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r737.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G7 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G7 {rid}: re-indexed by an earlier step")
            moved = [f for f in r737.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G7 {rid}: {moved} differ from the baseline before step G7")
        for kind, locus, before, after, ref in r737.apply_record(rid, corpus[rid]):
            log.add(rid, "G7", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r738(corpus, base, log, reindexed: set) -> int:
    """Step G8, after G7 and before H, with step G7's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G7 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G8 record ends with its three token lists in step."""
    n = 0
    for rid in sorted(r738.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r738.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G8 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G8 {rid}: re-indexed by an earlier step")
            moved = [f for f in r738.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G8 {rid}: {moved} differ from the baseline before step G8")
        for kind, locus, before, after, ref in r738.apply_record(rid, corpus[rid]):
            log.add(rid, "G8", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r740(corpus, base, log, reindexed: set) -> int:
    """Step G9, after G8 and before H, with step G8's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G8 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G9 record ends with its three token lists in step (three of the four change length)."""
    n = 0
    for rid in sorted(r740.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r740.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G9 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G9 {rid}: re-indexed by an earlier step")
            moved = [f for f in r740.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G9 {rid}: {moved} differ from the baseline before step G9")
        for kind, locus, before, after, ref in r740.apply_record(rid, corpus[rid]):
            log.add(rid, "G9", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r741(corpus, base, log, reindexed: set) -> int:
    """Step G10, after G9 and before H, with step G9's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G9 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices and must still equal the baseline in all five text fields and must not have been
    re-indexed; every G10 record ends with its three token lists in step."""
    n = 0
    for rid in sorted(r741.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r741.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G10 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G10 {rid}: re-indexed by an earlier step")
            moved = [f for f in r741.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G10 {rid}: {moved} differ from the baseline before step G10")
        for kind, locus, before, after, ref in r741.apply_record(rid, corpus[rid], corpus):   # R741-07 reads PEZg5
            log.add(rid, "G10", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r742(corpus, base, log, reindexed: set) -> int:
    """Step G11, after G10 and before H, with step G10's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G10 included), and they must be exactly those; a record no earlier step touched
    must still equal the baseline in all five text fields and must not have been re-indexed; every metadata row asserts
    the field's old value, and every gloss row its token's glyph and label."""
    n = 0
    for rid in sorted(r742.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r742.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G11 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G11 {rid}: re-indexed by an earlier step")
            moved = [f for f in r742.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G11 {rid}: {moved} differ from the baseline before step G11")
        for kind, locus, before, after, ref in r742.apply_record(rid, corpus[rid]):
            log.add(rid, "G11", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r743(corpus, base, log, reindexed: set) -> int:
    """Step G12, after G11 and before H, with step G11's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G11 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices, must still equal the baseline in all five text fields and must not have been
    re-indexed; every row of a field outside the text asserts the field's old value; every G12 record ends with its
    three token lists in step (PE Zb 3 and PE Zc 4 change length)."""
    n = 0
    for rid in sorted(r743.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r743.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G12 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G12 {rid}: re-indexed by an earlier step")
            moved = [f for f in r743.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G12 {rid}: {moved} differ from the baseline before step G12")
        for kind, locus, before, after, ref in r743.apply_record(rid, corpus[rid]):
            log.add(rid, "G12", kind, locus, before, after, ref)
            n += 1
    return n


def apply_r746(corpus, base, log, reindexed: set) -> int:
    """Step G13, after G12 and before H, with step G12's guards: each record names the correction classes earlier steps
    logged for it (M aside, T and G3 to G12 included), and they must be exactly those; a record no earlier step touched
    is edited at baseline indices, must still equal the baseline in all five text fields and must not have been
    re-indexed; every row of a field outside the text asserts the field's old value; every G13 record ends with its
    three token lists in step (the five records whose text the step edits change length: PH Wc 46, PH 9 b, PH 12 a,
    PH 13 a and PH 13 c)."""
    n = 0
    for rid in sorted(r746.TEXT):
        prior = [c for c in log.by_rec.get(rid, []) if c != "M"]
        declared = list(r746.TEXT[rid]["after_steps"])
        if prior != declared:
            raise AssertionError(f"G13 {rid}: earlier steps {prior} != declared {declared}")
        if not declared:
            if rid in reindexed:
                raise AssertionError(f"G13 {rid}: re-indexed by an earlier step")
            moved = [f for f in r746.TEXT_FIELDS if corpus[rid].get(f) != base[rid].get(f)]
            if moved:
                raise AssertionError(f"G13 {rid}: {moved} differ from the baseline before step G13")
        for kind, locus, before, after, ref in r746.apply_record(rid, corpus[rid]):
            log.add(rid, "G13", kind, locus, before, after, ref)
            n += 1
    return n


def pre_g2_view(corpus: dict, pre_g2: dict) -> dict:
    """The corpus with step G2's records as they stood before G2, with step H's marks applied to them: what R729's
    annotation pass was written against (its notes name tokens that G2 rewrites, e.g. step A's merged token in AP Za 2)."""
    view = dict(corpus)
    for rid, rec in pre_g2.items():
        v = copy.deepcopy(rec)
        tw, gw = v.get("transliteratedWords") or [], v.get("words") or []
        if len(tw) == len(gw):
            for i, (t, g) in enumerate(zip(tw, gw)):
                m = mark_damage(t, g)
                if m and m != t:
                    tw[i] = m
        view[rid] = v
    return view


def apply_monograms(corpus, log):
    new, mlog = r709.apply_logogram_overlay(corpus)
    for e in mlog:
        corpus[e["record"]] = new[e["record"]]
        for before, after in e["replaced"]:
            log.add(e["record"], "B2", "monogram_not_syllables", "HT24a", before, after, e["ref"])


def apply_label_fixes(corpus, log):
    n = 0
    for rid, rec in corpus.items():
        tw = rec.get("transliteratedWords") or []
        for i, t in enumerate(tw):
            parts = re.split(r"([-+])", t)
            if any(p in LABEL_FIXES for p in parts):
                new = "".join(LABEL_FIXES.get(p, p) for p in parts)
                log.add(rid, "C", "sign_label", f"token {i}", t, new, "R709 part C (label contradicts stored glyph)")
                tw[i] = new
                n += 1
    return n


# ----------------------------------------------------------------------------
# H: hidden damage made explicit (syllabic tokens only)
# ----------------------------------------------------------------------------

def mark_damage(tok: str, glyph: str) -> str | None:
    if LACUNA not in glyph or any(c in tok for c in "[]?") or not is_syllabic(tok):
        return None
    parts = tok.split("-")
    body = glyph.strip(LACUNA)
    lead, trail = glyph.startswith(LACUNA), glyph.endswith(LACUNA)
    inner_positions = []
    if LACUNA in body:
        chars = [c for c in body if c != LACUNA]
        if len(chars) == len(parts):
            k = 0
            for c in body:
                if c == LACUNA:
                    if k not in inner_positions:
                        inner_positions.append(k)
                else:
                    k += 1
        else:
            inner_positions = [len(parts)]
    out = []
    for k, p in enumerate(parts):
        if k in inner_positions and 0 < k:
            out.append("[?]")
        out.append(p)
    if len(parts) in inner_positions:
        out.append("[?]")
    s = "-".join(out)
    return ("]" if lead else "") + s + ("[" if trail else "")


def apply_hidden_damage(corpus, log, eligible=None, marker=None, held=None, edge=None):
    """Step H. Without arguments, R710's rule (R730's layer and before). R731 passes its rule: `eligible(rid, token)`
    decides whether a token may be marked (a rejected mark goes to `held`, {(record, token index): (token, mark)}, and no
    row is written), and `marker(rid, i, token, glyph)` gives the (form, ref) of a token whose inner lacuna is a
    restoration edge, or None. R732 adds `edge(rid, token, glyph)`: for a token the rule leaves unmarked because it
    carries a lost sign's [?], the (form, ref) of its edge marks, or None."""
    n = 0
    for rid, rec in corpus.items():
        tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
        if len(tw) != len(gw):
            continue
        for i, (t, g) in enumerate(zip(tw, gw)):
            new = mark_damage(t, g)
            if new and new != t:
                if eligible is not None and not eligible(rid, t):
                    if held is not None:
                        held[(rid, i)] = (t, new)
                    continue
                ref = "glyph field lacuna"
                form = marker(rid, i, t, g) if marker is not None else None
                if form is not None:
                    new, ref = form
                    if new == t:
                        continue
                log.add(rid, "H", "hidden_damage_explicit", f"token {i}", t, new, ref)
                tw[i] = new
                n += 1
            elif edge is not None and new is None:
                form = edge(rid, t, g)
                if form is not None and form[0] != t:
                    log.add(rid, "H", "hidden_damage_explicit", f"token {i}", t, form[0], form[1])
                    tw[i] = form[0]
                    n += 1
    return n


# ----------------------------------------------------------------------------

def _r730_tail(corpus, log, pre_g2, with_r728, with_r729, with_r730):
    """Step H with R710's rule and the annotation passes up to R730's, on the objects given (which it changes): the
    build's tail as R730 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log)
    variants = open_variants()
    flags = {rid: list(f) for rid, f in FLAGS.items()}
    if with_r728:
        for rid, vs in r728.OPEN_VARIANTS.items():
            variants[rid] = variants.get(rid, []) + vs
        for rid, fl in r728.FLAGS.items():
            flags[rid] = flags.get(rid, []) + fl
    resolved = {}
    if with_r729:
        view = pre_g2_view(corpus, pre_g2) if with_r730 else corpus
        variants, resolved = r729.annotate(view, variants, log.rows, r654d.DECISIONS)
    if with_r730:
        variants, resolved = r730.annotate(corpus, variants, resolved, log.rows, r654d.DECISIONS)
    return n_hid, variants, flags, resolved


def _r731_tail(corpus, log, variants, flags, resolved):
    """R731's step H and annotation pass on the objects given (which it changes): the build's tail as R731 wrote it.
    Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held)
    variants, resolved, flags = r731.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730)
    return n_hid, variants, flags, resolved


def _r732_tail(corpus, log, variants, flags, resolved):
    """R732's step H (R731's rule with R732's edge marks) and R732's annotation pass on the objects given (which it
    changes): the build's tail as R732 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r732.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731)
    return n_hid, variants, flags, resolved


def _r734_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R734's annotation pass on the objects given (which it changes): the build's tail as
    R734 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r734.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732)
    return n_hid, variants, flags, resolved


def _r735_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R735's annotation pass on the objects given (which it changes): the build's tail as
    R735 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r735.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734)
    return n_hid, variants, flags, resolved


def _r737_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R737's annotation pass on the objects given (which it changes): the build's tail as
    R737 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r737.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734,
                                              r735=r735)
    return n_hid, variants, flags, resolved


def _r738_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R738's annotation pass on the objects given (which it changes): the build's tail as
    R738 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r738.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734,
                                              r735=r735, r737=r737)
    return n_hid, variants, flags, resolved


def _r740_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R740's annotation pass on the objects given (which it changes): the build's tail as
    R740 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r740.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734,
                                              r735=r735, r737=r737, r738=r738)
    return n_hid, variants, flags, resolved


def _r741_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R741's annotation pass on the objects given (which it changes): the build's tail as
    R741 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r741.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734,
                                              r735=r735, r737=r737, r738=r738, r740=r740)
    return n_hid, variants, flags, resolved


def _r742_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R742's annotation pass on the objects given (which it changes): the build's tail as
    R742 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r742.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734,
                                              r735=r735, r737=r737, r738=r738, r740=r740, r741=r741)
    return n_hid, variants, flags, resolved


def _r743_tail(corpus, log, variants, flags, resolved):
    """R732's step H, unchanged, and R743's annotation pass on the objects given (which it changes): the build's tail as
    R743 wrote it. Returns (n_hid, variants, flags, resolved)."""
    n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible, marker=r731.restored_form, held=log.held,
                                edge=r732.edge_marks)
    variants, resolved, flags = r743.annotate(corpus, variants, resolved, flags, log.rows, log.held,
                                              r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732, r734=r734,
                                              r735=r735, r737=r737, r738=r738, r740=r740, r741=r741, r742=r742)
    return n_hid, variants, flags, resolved


def build(with_r715: bool = True, with_r728: bool = True, with_r729: bool | None = None,
          with_r730: bool | None = None, with_r731: bool | None = None, with_r732: bool | None = None,
          with_r734: bool | None = None, with_r735: bool | None = None, with_r737: bool | None = None,
          with_r738: bool | None = None, with_r740: bool | None = None, with_r741: bool | None = None,
          with_r742: bool | None = None, with_r743: bool | None = None, with_r746: bool | None = None):
    """The current corpus. with_r746=False gives the layer as it stood before R746 (step G13 and its annotations);
    with_r743=False gives the layer as it stood before R743 (step G12 and its annotations);
    with_r742=False gives the layer as it stood before R742 (step G11 and its annotations);
    with_r741=False gives the layer as it stood before R741 (step G10 and its annotations);
    with_r740=False gives the layer as it stood before R740 (step G9 and its annotations);
    with_r738=False gives the layer as it stood before R738 (step G8 and its annotations);
    with_r737=False gives the layer as it stood before R737 (step G7 and its annotations);
    with_r735=False gives the layer as it stood before R735 (step G6 and its annotations);
    with_r734=False the layer before R734 (step G5 and its annotations);
    with_r732=False the layer before R732 (step G4, R732's step H and its annotations); with_r731=False the layer
    before R731 (steps T and G3, R731's step H and its annotations);
    with_r730=False the layer before R730 (step G2 and its annotations); with_r729=False the layer before R729 (step G
    and its annotations); with_r728=False the layer before R728 adopted PR #14's corrections (step F, with its open
    variant and flag); with_r715=False and with_r728=False, the layer before R716 adopted R715 (step E).
    with_r729=None means 'with_r715 and with_r728': step G and R729's annotations are defined on top of steps E and F,
    so asking for them without both raises. with_r730=None means with_r729 as resolved: step G2 and R730's annotations
    are defined on top of step G, so asking for them without it raises. with_r731=None means with_r730 as resolved, and
    asking for R731 without step G2 raises; with_r732=None means with_r731 as resolved, and asking for R732 without
    R731 raises. With R731 the build forks after G2: a copy runs R730's tail (R710's step H, R729's and R730's passes),
    which gives the inherited annotations; the corpus then gets steps T and G3. Without R732 it then gets R731's step H
    (its withheld marks in log.held), and R731's pass re-checks the inherited annotations. With R732 it forks a second
    time, after G3: a copy runs R731's tail (R731's step H and pass), which gives the inherited annotations; the corpus
    then gets step G4 and R732's step H (R731's rule with R732's edge marks), and R732's pass re-checks every inherited
    annotation. with_r734=None means with_r732 as resolved, and asking for R734 without R732 raises. With R734 it forks a
    third time, after G4: a copy runs R732's tail (R732's step H and pass), which gives the inherited annotations; the
    corpus then gets step G5, and without R735 R732's step H, unchanged, and R734's pass, which re-checks every inherited
    annotation. with_r735=None means with_r734 as resolved, and asking for R735 without R734 raises. With R735 it forks
    a fourth time, after G5: a copy runs R734's tail (R732's step H and R734's pass), which gives the inherited
    annotations; the corpus then gets step G6 and, without R737, R732's step H, unchanged, and R735's pass, which
    re-checks every inherited annotation. with_r737=None means with_r735 as resolved, and asking for R737 without R735
    raises. With R737 it forks a fifth time, after G6: a copy runs R735's tail (R732's step H and R735's pass), which
    gives the inherited annotations; the corpus then gets step G7 and, without R738, R732's step H, unchanged, and
    R737's pass, which re-checks every inherited annotation. with_r738=None means with_r737 as resolved, and asking for
    R738 without R737 raises. With R738 it forks a sixth time, after G7: a copy runs R737's tail (R732's step H and
    R737's pass), which gives the inherited annotations; the corpus then gets step G8 and, without R740, R732's step H,
    unchanged, and R738's pass, which re-checks every inherited annotation. with_r740=None means with_r738 as resolved,
    and asking for R740 without R738 raises. With R740 it forks a seventh time, after G8: a copy runs R738's tail
    (R732's step H and R738's pass), which gives the inherited annotations; the corpus then gets step G9 and, without
    R741, R732's step H, unchanged, and R740's pass, which re-checks every inherited annotation. with_r741=None means
    with_r740 as resolved, and asking for R741 without R740 raises. With R741 it forks an eighth time, after G9: a copy
    runs R740's tail (R732's step H and R740's pass), which gives the inherited annotations; the corpus then gets step
    G10 and, without R742, R732's step H, unchanged, and R741's pass, which re-checks every inherited annotation.
    with_r742=None means with_r741 as resolved, and asking for R742 without R741 raises. With R742 it forks a ninth
    time, after G10: a copy runs R741's tail (R732's step H and R741's pass), which gives the inherited annotations;
    the corpus then gets step G11 and, without R743, R732's step H, unchanged, and R742's pass, which re-checks
    every inherited annotation. with_r743=None means with_r742 as resolved, and asking for R743 without R742
    raises. With R743 it forks a tenth time, after G11: a copy runs R742's tail (R732's step H and R742's pass),
    which gives the inherited annotations; the corpus then gets step G12 and, without R746, R732's step H, unchanged,
    and R743's pass, which re-checks every inherited annotation. with_r746=None means with_r743 as resolved, and asking
    for R746 without R743 raises. With R746 it forks an eleventh time, after G12: a copy runs R743's tail (R732's step
    H and R743's pass), which gives the inherited annotations; the corpus then gets step G13 and R732's step H,
    unchanged, and R746's pass re-checks every inherited annotation."""
    if with_r729 is None:
        with_r729 = with_r715 and with_r728
    elif with_r729 and not (with_r715 and with_r728):
        raise ValueError("step G and R729's annotations are defined on top of steps E and F (with_r715, with_r728)")
    if with_r730 is None:
        with_r730 = with_r729
    elif with_r730 and not with_r729:
        raise ValueError("step G2 and R730's annotations are defined on top of step G (with_r729)")
    if with_r731 is None:
        with_r731 = with_r730
    elif with_r731 and not with_r730:
        raise ValueError("steps T and G3, R731's step H and R731's annotations are defined on top of step G2 (with_r730)")
    if with_r732 is None:
        with_r732 = with_r731
    elif with_r732 and not with_r731:
        raise ValueError("step G4, R732's step H and R732's annotations are defined on top of R731 (with_r731)")
    if with_r734 is None:
        with_r734 = with_r732
    elif with_r734 and not with_r732:
        raise ValueError("step G5 and R734's annotations are defined on top of R732 (with_r732)")
    if with_r735 is None:
        with_r735 = with_r734
    elif with_r735 and not with_r734:
        raise ValueError("step G6 and R735's annotations are defined on top of R734 (with_r734)")
    if with_r737 is None:
        with_r737 = with_r735
    elif with_r737 and not with_r735:
        raise ValueError("step G7 and R737's annotations are defined on top of R735 (with_r735)")
    if with_r738 is None:
        with_r738 = with_r737
    elif with_r738 and not with_r737:
        raise ValueError("step G8 and R738's annotations are defined on top of R737 (with_r737)")
    if with_r740 is None:
        with_r740 = with_r738
    elif with_r740 and not with_r738:
        raise ValueError("step G9 and R740's annotations are defined on top of R738 (with_r738)")
    if with_r741 is None:
        with_r741 = with_r740
    elif with_r741 and not with_r740:
        raise ValueError("step G10 and R741's annotations are defined on top of R740 (with_r740)")
    if with_r742 is None:
        with_r742 = with_r741
    elif with_r742 and not with_r741:
        raise ValueError("step G11 and R742's annotations are defined on top of R741 (with_r741)")
    if with_r743 is None:
        with_r743 = with_r742
    elif with_r743 and not with_r742:
        raise ValueError("step G12 and R743's annotations are defined on top of R742 (with_r742)")
    if with_r746 is None:
        with_r746 = with_r743
    elif with_r746 and not with_r743:
        raise ValueError("step G13 and R746's annotations are defined on top of R743 (with_r743)")
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    corpus = copy.deepcopy(base)
    log = Log()
    splits = r709.detect_splits(base)
    split_recs = {s["record"] for s in splits}
    if split_recs & (set(r709.ERASED_OVERLAY) | set(r709.LOGOGRAM_OVERLAY)):
        raise AssertionError("A and B/B2 touch the same record; token indices would need composition")
    apply_metadata(corpus, log)
    n_dec = apply_adopted_decisions(corpus, log)
    apply_splits(corpus, splits, log)
    apply_erasures(corpus, log)
    apply_monograms(corpus, log)
    n_lab = apply_label_fixes(corpus, log)
    reindexed = split_recs | set(r709.ERASED_OVERLAY) | set(r709.LOGOGRAM_OVERLAY)
    if with_r715:
        apply_r715(corpus, log, reindexed)
        reindexed |= set(r715.ERASED_LIVE) | set(r715.NUMERAL_MISREAD)
    if with_r728:
        apply_r728(corpus, base, log, reindexed)
        reindexed |= set(r728.TEXT)
    if with_r729:
        apply_r729(corpus, base, log, reindexed)
        reindexed |= {rid for rid, spec in r729.TEXT.items() if spec["edits"]}
    pre_g2 = {}
    if with_r730:
        pre_g2 = {rid: copy.deepcopy(corpus[rid]) for rid in r730.TEXT}
        apply_r730(corpus, base, log, reindexed)
    if with_r731:
        snap, snap_log = copy.deepcopy(corpus), copy.deepcopy(log)          # the fork: R730's tail on a copy
        _, variants, flags, resolved = _r730_tail(snap, snap_log, pre_g2, with_r728, with_r729, with_r730)
        reindexed |= {rid for rid, spec in r730.TEXT.items() if spec["edits"]}
        apply_r731_glosses(corpus, base, log)
        apply_r731(corpus, base, log, reindexed)
        if with_r732:
            snap2, snap2_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the second fork: R731's tail on a copy
            _, variants, flags, resolved = _r731_tail(snap2, snap2_log, variants, flags, resolved)
            reindexed |= {rid for rid, spec in r731.TEXT.items() if spec["edits"]}
            apply_r732(corpus, base, log, reindexed)
            if with_r734:
                snap3, snap3_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the third fork: R732's tail on a copy
                _, variants, flags, resolved = _r732_tail(snap3, snap3_log, variants, flags, resolved)
                reindexed |= {rid for rid, spec in r732.TEXT.items() if spec["edits"]}
                apply_r734(corpus, base, log, reindexed)
                if with_r735:
                    snap4, snap4_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the fourth fork: R734's tail
                    _, variants, flags, resolved = _r734_tail(snap4, snap4_log, variants, flags, resolved)
                    reindexed |= {rid for rid, spec in r734.TEXT.items() if spec["edits"]}
                    apply_r735(corpus, base, log, reindexed)
                    if with_r737:
                        snap5, snap5_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the fifth fork: R735's tail
                        _, variants, flags, resolved = _r735_tail(snap5, snap5_log, variants, flags, resolved)
                        reindexed |= {rid for rid, spec in r735.TEXT.items() if spec["edits"]}
                        apply_r737(corpus, base, log, reindexed)
                        if with_r738:
                            snap6, snap6_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the sixth fork
                            _, variants, flags, resolved = _r737_tail(snap6, snap6_log, variants, flags, resolved)
                            reindexed |= {rid for rid, spec in r737.TEXT.items() if spec["edits"]}
                            apply_r738(corpus, base, log, reindexed)
                            if with_r740:
                                snap7, snap7_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the seventh fork
                                _, variants, flags, resolved = _r738_tail(snap7, snap7_log, variants, flags, resolved)
                                reindexed |= {rid for rid, spec in r738.TEXT.items() if spec["edits"]}
                                apply_r740(corpus, base, log, reindexed)
                                if with_r741:
                                    snap8, snap8_log = copy.deepcopy(corpus), copy.deepcopy(log)    # the eighth fork
                                    _, variants, flags, resolved = _r740_tail(snap8, snap8_log, variants, flags,
                                                                              resolved)
                                    reindexed |= {rid for rid, spec in r740.TEXT.items() if spec["edits"]}
                                    apply_r741(corpus, base, log, reindexed)
                                    if with_r742:
                                        snap9, snap9_log = copy.deepcopy(corpus), copy.deepcopy(log)  # the ninth fork
                                        _, variants, flags, resolved = _r741_tail(snap9, snap9_log, variants, flags,
                                                                                  resolved)
                                        reindexed |= {rid for rid, spec in r741.TEXT.items() if spec["edits"]}
                                        apply_r742(corpus, base, log, reindexed)
                                        if with_r743:
                                            # the tenth fork: R742's tail on a copy
                                            snap10, snap10_log = copy.deepcopy(corpus), copy.deepcopy(log)
                                            _, variants, flags, resolved = _r742_tail(snap10, snap10_log, variants,
                                                                                      flags, resolved)
                                            apply_r743(corpus, base, log, reindexed)
                                            if with_r746:
                                                # the eleventh fork: R743's tail on a copy
                                                snap11, snap11_log = copy.deepcopy(corpus), copy.deepcopy(log)
                                                _, variants, flags, resolved = _r743_tail(snap11, snap11_log,
                                                                                          variants, flags, resolved)
                                                reindexed |= {rid for rid, spec in r743.TEXT.items()
                                                              if spec.get("edits")}
                                                apply_r746(corpus, base, log, reindexed)
                                                n_hid = apply_hidden_damage(corpus, log, eligible=r731.eligible,
                                                                            marker=r731.restored_form,
                                                                            held=log.held, edge=r732.edge_marks)
                                                variants, resolved, flags = r746.annotate(
                                                    corpus, variants, resolved, flags, log.rows, log.held,
                                                    r654d.DECISIONS, r729=r729, r730=r730, r731=r731, r732=r732,
                                                    r734=r734, r735=r735, r737=r737, r738=r738, r740=r740,
                                                    r741=r741, r742=r742, r743=r743)
                                            else:
                                                n_hid, variants, flags, resolved = _r743_tail(corpus, log, variants,
                                                                                              flags, resolved)
                                        else:
                                            n_hid, variants, flags, resolved = _r742_tail(corpus, log, variants,
                                                                                          flags, resolved)
                                    else:
                                        n_hid, variants, flags, resolved = _r741_tail(corpus, log, variants, flags,
                                                                                      resolved)
                                else:
                                    n_hid, variants, flags, resolved = _r740_tail(corpus, log, variants, flags,
                                                                                  resolved)
                            else:
                                n_hid, variants, flags, resolved = _r738_tail(corpus, log, variants, flags, resolved)
                        else:
                            n_hid, variants, flags, resolved = _r737_tail(corpus, log, variants, flags, resolved)
                    else:
                        n_hid, variants, flags, resolved = _r735_tail(corpus, log, variants, flags, resolved)
                else:
                    n_hid, variants, flags, resolved = _r734_tail(corpus, log, variants, flags, resolved)
            else:
                n_hid, variants, flags, resolved = _r732_tail(corpus, log, variants, flags, resolved)
        else:
            n_hid, variants, flags, resolved = _r731_tail(corpus, log, variants, flags, resolved)
    else:
        n_hid, variants, flags, resolved = _r730_tail(corpus, log, pre_g2, with_r728, with_r729, with_r730)
    for rid in sorted(set(log.by_rec) | set(variants) | set(flags) | set(resolved)):
        if rid not in corpus:
            if with_r729:
                raise AssertionError(f"annotation for {rid}, which is not a record")
            continue
        ann = {}
        if log.by_rec.get(rid):
            ann["corrections"] = log.by_rec[rid]
        if variants.get(rid):
            ann["open_variants"] = variants[rid]
        if resolved.get(rid):
            ann["resolved_variants"] = resolved[rid]
        if flags.get(rid):
            ann["flags"] = flags[rid]
        corpus[rid]["r710"] = ann
    return base, corpus, log, splits, n_dec, n_lab, n_hid, variants, flags, resolved


def main():
    w("=" * 78)
    w("R710 -- THE CURRENT CORPUS: A DERIVED LAYER WITH EVERY ADOPTED CORRECTION APPLIED")
    w("=" * 78)
    base, corpus, log, splits, n_dec, n_lab, n_hid, variants, flags, resolved = build()
    kinds = collections.Counter(r[1] for r in log.rows)
    changed = sorted(log.by_rec)
    w(f"corrections: {len(log.rows)} in {len(changed)} records: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    w(f"  M support metadata {kinds['M']}; D adopted readings {n_dec}; A illegible-sign splits {kinds['A']} "
      f"({len(splits)} occurrences); B erasures {kinds['B']}; B2 monograms {kinds['B2']}; C labels {n_lab}; "
      f"E R715 errata {kinds['E']}; F PR #14 corrections {kinds['F']} in "
      f"{len({r[0] for r in log.rows if r[1] == 'F'})} records; "
      f"G R729 corrections {kinds['G']} in {len({r[0] for r in log.rows if r[1] == 'G'})} records; "
      f"G2 R730 corrections {kinds['G2']} in {len({r[0] for r in log.rows if r[1] == 'G2'})} records; "
      f"T R731 translatedWords edits {kinds['T']} in {len({r[0] for r in log.rows if r[1] == 'T'})} records; "
      f"G3 R731 corrections {kinds['G3']} in {len({r[0] for r in log.rows if r[1] == 'G3'})} records; "
      f"G4 R732 corrections {kinds['G4']} in {len({r[0] for r in log.rows if r[1] == 'G4'})} records; "
      f"G5 R734 corrections {kinds['G5']} in {len({r[0] for r in log.rows if r[1] == 'G5'})} records; "
      f"G6 R735 corrections {kinds['G6']} in {len({r[0] for r in log.rows if r[1] == 'G6'})} records; "
      f"G7 R737 corrections {kinds['G7']} in {len({r[0] for r in log.rows if r[1] == 'G7'})} records; "
      f"G8 R738 corrections {kinds['G8']} in {len({r[0] for r in log.rows if r[1] == 'G8'})} records; "
      f"G9 R740 corrections {kinds['G9']} in {len({r[0] for r in log.rows if r[1] == 'G9'})} records; "
      f"G10 R741 corrections {kinds['G10']} in {len({r[0] for r in log.rows if r[1] == 'G10'})} records; "
      f"G11 R742 corrections {kinds['G11']} in {len({r[0] for r in log.rows if r[1] == 'G11'})} records; "
      f"G12 R743 corrections {kinds['G12']} in {len({r[0] for r in log.rows if r[1] == 'G12'})} records; "
      f"G13 R746 corrections {kinds['G13']} in {len({r[0] for r in log.rows if r[1] == 'G13'})} records; "
      f"H hidden damage made explicit {n_hid} ({len(log.held)} marks withheld by R731's rule; "
      f"{sum(1 for r in log.rows if r[1] == 'H' and r[6] == r732.EDGE_REF)} edge marks on lost-sign tokens, R732)")
    w(f"annotated only: {sum(len(v) for v in variants.values())} open variants in {len(variants)} records; "
      f"{sum(len(v) for v in resolved.values())} variants resolved by later steps (R654's and, since R734, R732's MA 6a; "
      f"since R737, R731's IO Za 2; since R740, R734's HT 154 and R732's HT 97b; since R741, R740's DRA Zg 1, THE Zb "
      f"15 and PE Zg 6 and R737's PE Zb 7), in {len(resolved)} records; "
      f"flags on {', '.join(sorted(flags))}")
    # invariance: every record without a logged correction is identical to the baseline except the annotation key
    untouched_diff = [rid for rid in base if rid not in log.by_rec
                      and {k: v for k, v in corpus[rid].items() if k != "r710"} != base[rid]]
    w(f"records without a logged correction that differ from the baseline: {len(untouched_diff)}")
    lengths = [rid for rid, rec in corpus.items() if len(base[rid].get("transliteratedWords") or []) ==
               len(base[rid].get("words") or []) and len(rec.get("transliteratedWords") or []) != len(rec.get("words") or [])]
    w(f"records whose token and glyph lists fell out of step: {len(lengths)}")
    # since R731: every record's three token lists in step (the same length, dividers and line breaks at the same indices)
    out_of_step = [rid for rid, rec in corpus.items() if not r731.in_step(rec)]
    w(f"records whose three token lists are not in step (words, transliteratedWords, translatedWords): {len(out_of_step)}")
    if untouched_diff or lengths or out_of_step:
        raise AssertionError("invariance check failed")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(corpus, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    with OUT_LOG.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n")
        for row in log.rows:
            fh.write("\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n")
    manifest = {"round": "r710", "generator": "analysis/r710_current_corpus.py",
                "inputs": {"baseline": sha256(BASELINE), "r709_json": sha256(R709_JSON),
                           "r654_module": text_sha256(ROOT / "analysis" / "r654_consensus_translation_data.py"),
                           "r709_module": text_sha256(ROOT / "analysis" / "r709_plate_collation_errata.py"),
                           "r715_module": text_sha256(ROOT / "analysis" / "r715_reader_collation_errata.py"),
                           "r728_module": text_sha256(ROOT / "analysis" / "r728_pr14_errata.py"),
                           "r729_module": text_sha256(ROOT / "analysis" / "r729_open_items_errata.py"),
                           "r730_module": text_sha256(ROOT / "analysis" / "r730_complex_signs_errata.py"),
                           "r731_module": text_sha256(ROOT / "analysis" / "r731_open_leads_errata.py"),
                           "r732_module": text_sha256(ROOT / "analysis" / "r732_fields_round_errata.py"),
                           "r734_module": text_sha256(ROOT / "analysis" / "r734_corrigenda_duplicates_errata.py"),
                           "r735_module": text_sha256(ROOT / "analysis" / "r735_pr14_final_errata.py"),
                           "r737_module": text_sha256(ROOT / "analysis" / "r737_younger_census_errata.py"),
                           "r738_module": text_sha256(ROOT / "analysis" / "r738_lost_elements_errata.py"),
                           "r740_module": text_sha256(ROOT / "analysis" / "r740_younger_later_text_errata.py"),
                           "r741_module": text_sha256(ROOT / "analysis" / "r741_first_editions_errata.py"),
                           "r742_module": text_sha256(ROOT / "analysis" / "r742_metadata_errata.py"),
                           "r743_module": text_sha256(ROOT / "analysis" / "r743_petras_first_edition_errata.py"),
                           "r746_module": text_sha256(ROOT / "analysis" / "r746_dates_sites_phaistos_errata.py"),
                           "r744_dating_table": text_sha256(ROOT / "reports" / "r744" / "dating.tsv")},
                "outputs": {"linear_a_current.json": sha256(OUT_JSON), "changelog.tsv": sha256(OUT_LOG)},
                "records": len(corpus), "changed_records": len(changed), "corrections": dict(sorted(kinds.items())),
                "open_variant_records": len(variants), "open_variants": sum(len(v) for v in variants.values()),
                "resolved_variant_records": len(resolved), "flags": flags}
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    w("")
    w("Outputs:")
    for p in (OUT_JSON, OUT_LOG, OUT_MANIFEST):
        w(f"  {p.relative_to(ROOT).as_posix()}  sha256 {sha256(p)}")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return manifest


def load_current() -> dict:
    """The current corpus (baseline + every adopted correction). New rounds should read this; the frozen baseline
    stays the input of every round published before R710."""
    return json.loads(OUT_JSON.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
