# Linear A: what can be followed, and what cannot

## The accounts can be followed; most words cannot be read

*Author: G. Heise. The analyses were run and the texts written with Claude, an AI system made by Anthropic; no specialist has checked them.*
*Program period: Rounds 1-790 (April 2026 to January 2027; 790 is the last number and not a count). This page is a shorter version of the short paper, [`PAPER.md`](PAPER.md), which has the sources.*

> **Rewritten on 2026-12-24 (R757)**, after a review of the whole project, so that it agrees with the paper. The version before it told the project's synopsis of the summer, and some of that has been withdrawn or corrected since; the list is at the end of [`FINDINGS.md`](FINDINGS.md). The abstract of the early rounds (1-417), which sought the affiliation of the language, was retired by the audit R410-R417. All earlier versions are in git's history.

## Abstract

**The texts.** Linear A is a script of Minoan Crete, in use from about 1800 to 1450 BC. It has not been deciphered, and this is no decipherment. The corpus is the printed edition of Godart and Olivier with later finds, in the digital form of lineara.xyz, corrected by us: 1,721 records, roughly one for each inscribed side or piece. Seven in ten of all signs and words come from one place, Haghia Triada. Claims are tested against chance and, where that can be done, on Linear B, which can be read.

**The accounts.** An entry can have a word, the sign for the goods and a number. The word stands before the goods in 113 of the 114 rows that have both and no broken word, but fewer than one row in ten has all three, and what is counted is known in about four of ten rows with a number. KU-RO means "total". At Haghia Triada it closes 23 lists that can be added up on one side; thirteen of these totals agree with the sum within one unit, nine of them exactly, and if the totals are exchanged among the lists, 2% agree. Eight of the ten others have a damaged list. KI-RO is usually read as "owed" or "missing"; three tablets fit, which does not prove it. Of the signs for fractions J has long been taken for ½, and a total bears this out; for ¼ and ⅛ the best evidence is a wall at Haghia Triada (Pope 1960). Whether goods came in or went out we do not know.

**One script, several offices.** The sites share the common signs, the order of an entry and the fractions. They hardly share the words that run the accounts: KU-RO, PO-TO-KU-RO, KI-RO and SA-RA₂ stand on 53 of the 182 sides of tablets with a number from Haghia Triada and on two of 183 from elsewhere; if these had them as often as equally damaged ones from Haghia Triada, there would be some 35. That the centres kept their accounts in different ways was shown before us (Palmer 1995; Schoep 1999, 2002).

**The sealings.** Six signs, KU, KA, SI, RO, ZE and \*301, stand alone on 759 of the 883 nodules, nearly all from Haghia Triada. What they mean is not known, but they do not name the owner of the seal (R749, and before us D. Bourdeau 2026). On 52 of 137 roundels stands a sign for goods, an animal, a person or a vessel, on the others mostly a sign that is not understood; the number of seal impressions is usually taken for the quantity.

**How much is understood.** Of the 3,937 items that are written and not damaged 47% can be followed: numbers (32.6%), signs for goods, animals, people and vessels (13.5%) and words for totals (0.8%). On the tablets it is 65%, on nodules and other sealings 2%, on roundels 37%. Without the numbers it is 21%. Two words are understood, KU-RO and PO-TO-KU-RO. Another 454 words can be sounded out, roughly, and not understood.

**The words.** Most signs are read with the sounds of their counterparts in Linear B, for good reasons. The signs that are plain vowels there stand at the beginning of a word in 145 of 214 places, the other signs in 445 of 1,714, as is to be expected of vowels. Signs that share a consonant there behave alike in Linear A, as others found; so, weakly, do those with one vowel (KLaci, R775): two kinds of vowels, not five. No single sign is proven. Eleven words of three or more signs are written alike in both scripts, which speaks for the sounds too. Linear A's common syllables alone would give about five, so that it is not shown that they are also the same words (p = 0.016, and we ask for 0.01; R751); but the three words of four signs probably are, if their doubtful signs are read rightly (R757). The words in the accounts do not end as the names in Linear B do, which take Greek endings. Whether they begin like these names is open: the count hangs on a few entries in the lists of names (R757). No reading of an unread word has passed a test of ours, but of the 66 cases that we tried only five could have passed (R688).

**The language (not known).** Which language this is, and of which family, remains unknown. Except in their last sign, the words in the accounts have much the same mixture of sounds as the names of Cretan places on the tablets of Knossos, and not that of Greek (R761, published before the run); but hardly any of them is such a name (R776). Counted afterwards, these places are nearer to later Cretan names than to mainland ones (R763). If the words are names, their endings speak against Greek, and against any language whose names would show endings as regular in this script. Y. Duhoux (1978) and B. Davis (2025) find prefixes beside endings, and Davis concludes that the language is neither Indo-European nor Afroasiatic; our own test for prefixes, fixed beforehand, stayed open (R770). Three names of places are written with the same signs in Linear B, and none is free of doubt: SU-KI-RI-TA (probably Sybrita; SU-KI-RI-TE-I-JA looks like a form of it), PA-I-TO (Phaistos, if its last sign is read rightly) and SE-TO-I-JA (a place on the tablets of Knossos).

**How far to trust it.** One script makes the numbers of the paper from the corrected corpus and the reports of the rounds, and a test holds the text to them. The corpus still has faults: about one break in eight is not marked, and doubtful signs count like clear ones. The supplement to the edition (Del Freo and Zurbach 2024) and B. Davis's book *The Undeciphered Aegean Scripts* (2026) were not at hand. All reviewers were runs of the same AI system and would share its blind spots.

## Where to read on

- [`PAPER.md`](PAPER.md): the short paper, with the works cited.
- [`FINDINGS.md`](FINDINGS.md): the findings, each with its rounds; at its end what was withdrawn or corrected.
- [`STATE.md`](STATE.md): the state of the project and the record of the rounds; the rounds since September in detail: [`docs/REEVALUATION_2026_09.md`](docs/REEVALUATION_2026_09.md).
- [`data/corpus_2026_12_25/`](data/corpus_2026_12_25/README.md): the corrected corpus; [`data/corpus_current/`](data/corpus_current/README.md): the version before it.
- [`CORPUS_TRANSLATION_2026_09.md`](CORPUS_TRANSLATION_2026_09.md): every inscription in English, as far as it goes, still made from the uncorrected text (HT 34 has KI-RO 37 there, and 30 in the corrected corpus and in the paper). `CORPUS_TRANSLATION.md` is edition 4 of August 2026, kept as a record; its opening states a headline and shares that have been withdrawn since.
- `PAPER_admin_system.md`: the long paper of June 2026, with its corrections beside the text; a record, not the current account.
- `analysis/r563_predictions_ledger_results.txt`: 35 predictions for future finds, written in June 2026 on the uncorrected corpus; at least four of them need a remark, see the end of `FINDINGS.md`.

## Citations

The works that the paper rests on are listed at its end. The standard ones:

- Godart, L. & Olivier, J.-P. **GORILA** *Recueil des inscriptions en linéaire A*. Études Crétoises XXI, 5 vols. (1976-1985). *Supplément 1*, by M. Del Freo and J. Zurbach (2024), has not been used. [Working edition: lineara.xyz.]
- Olivier, J.-P. & Godart, L. **CHIC** *Corpus Hieroglyphicarum Inscriptionum Cretae*. Études Crétoises 31 (1996).
- **DMic** *Diccionario micénico* (Aura Jorro 1985-1993).
- Davis, B. *Minoan Stone Vessels with Linear A Inscriptions*. Aegaeum 36, Peeters (2014).
- Salgarella, E. *Aegean Linear Script(s)*. CUP (2020); *Writing in Bronze Age Crete*. CUP Elements (2025).
- Ventris, M. & Chadwick, J. *Documents in Mycenaean Greek*. CUP (1956; 2nd ed. 1973).
- Kober, A.E. "The Minoan Scripts: Fact and Theory." *American Journal of Archaeology* 52 (1948).
