# R744: the commodity mix by date (registration)

> **Registered before any target is scored.** This document fixes R744's design: the dating table, the population,
> the reader, the statistic, the test that decides, the robustness rule, the positive control and the checks of the
> instrument, the verdict and its readings, and what is reported beside them. The script that runs it
> (`analysis/r744_commodity_mix_by_date.py`) implements this document; where they differ, this document governs. The
> two are committed together, before any commodity token of a stratum taken by date has been tabulated by class, and
> neither is edited after that commit (the round's test pins the text of both).
>
> Not computed before this commit: the commodity mix of any stratum taken by date, any statistic or p of a contrast
> by date, any rate of the positive control on the corpus. **The round is not blind.** R458's results on nearly the
> same documents are committed, and from them the direction of the contrast is known and the verdict can be guessed:
> "Already seen" below says what is known and which verdict the lead expects.

## Why

R712's claim C16 is the synopsis sentence "the corpus is diachronically flat: commodity differences are place (HT vs
Khania chi2 ~148), not time (early vs late chi2 ~20, permutation p ~0.16)". R712 evaluates it on R458: the claim
holds while R458's label for its row "A. commodity-mix (tablet)" is unchanged, the permutation p of early against
late is above 0.05, and the chi-square of Haghia Triada against Khania is more than three times the chi-square of
early against late. On the current corpus C16 fails as registered: p 0.0371, label `weak`, chi-squares 144.4 and
29.68 (`reports/r712/synopsis_recheck.json`).

R742 examined the instrument behind the claim (`analysis/r742_claims_examined.py`, part (h); post hoc) and found:

- **The strata are sites.** R458's early stratum is Phaistos and Petras, its late one Haghia Triada, Zakros and
  Khania. R458 says why: the corpus's field `context` dates too few early records. The first edition dates Petras's
  tablets "most probably" to LM IB, so one of the two early sites is early by assumption only.
- **The label turns on single documents.** On the current corpus five of the 47 early tablets each return the label
  to FLAT/null when left out; on R741's layer five to seven of 49 each turned it to `weak`.
- **The label needs no data.** With every early tablet left out R458 prints p 1.0 and FLAT/null.
- **Flatness was never certified.** R458 has no positive control and no power figure; by R688's rule a null without
  one is not citable.

Two more things are wrong with the comparison itself, and this design answers both.

- **Two chi-squares of different sizes are not comparable.** A chi-square grows with the number of observations.
  R458's early stratum has 15 commodity signs and Khania's over a hundred, so "144 against 30" would hold for one
  and the same difference of mix. The design compares at equal size: it plants Khania's documents into the early
  stratum's own profile of sizes and asks how often the test tells them from Haghia Triada's.
- **R458's permutation moves whole ledgers into a stratum of fragments.** It permutes the stratum labels over all
  tablets. The early documents are small, and in most permutations the early stratum is filled with large late
  ledgers. If small documents have another mix than large ones, whatever their date, that test rejects. On a
  synthetic corpus of that kind, with no difference between the strata, it rejects 92.5% of 200 nulls at the 5% line,
  and the test registered here rejects 3% (the script's `--selftest`, which reads no corpus).

The user's decision. The lead's question 3 of 2026-12-05, as the lead's record of the questions has it: "A registered
successor to the claims check that reads computed quantities only, and a separate design for the diachronic question
(strata by date rather than by site, with a positive control)? I recommend yes, as the next analysis round." The
user's answer of 2026-12-06, verbatim: "2-6: yes each". The lead takes the two halves as two rounds. This is the
second half, the design for the diachronic question; the successor to the claims check follows as a round of its own
and takes C16 from here.

## What the run can still decide

Seen before registration, from features alone (`--margins`: no token is tabulated by class, no statistic):

| Stratum | Documents | With a commodity token | Commodity tokens |
|---|---|---|---|
| EARLY | 33 | 10 | 19 |
| LATE | 289 | 154 | 471 |
| OTHER | 5 | 1 | 1 |
| UNDATED | 24 | 9 | 37 |

- EARLY by site: Phaistos 22 documents (7 with a token, 7 tokens), Malia 6 (2, 11), Knossos 4 (1, 1), Kea 1 (0, 0).
  By period: MM II 21 (7, 7), MM III 8 (2, 11), MM IIIB doubted 2 (1, 1), MM IIA 1 and MM IIIB 1 without a token.
  The ten documents with a token hold 1, 1, 1, 1, 1, 1, 1, 1, 4 and 7 tokens. **By find spot**: Phaistos, Vano 25:
  six documents, six tokens; Malia, Palace room III 8: two documents, eleven tokens; Phaistos, between Vani LIII and
  LV: one, one; Knossos, Corridor by SE Insula: one, one. Two rooms hold 17 of the 19 tokens.
- LATE by site: Haghia Triada 151 (92, 317), Khania 94 (50, 116), Zakros 31 (10, 29), the ARKH records, whose site
  the layer writes 'Arkhalkhori', 7 (2, 9), Thera 3, Gournia 1, Palaikastro 1, Pyrgos 1 (no token). By period: LM IB
  275 (149, 465), LM IB doubted 10 (5, 6), LM IA 3, LM I 1. Documents by number of tokens: 69 with one, 28 with two,
  12 with three, 10 with four, 8 with five, 6, 5 and 9 with six, seven and eight, and 7 with nine or more. Khania's
  fifty: 24, 13 and 6 with one, two and three tokens, none with four, 2 with five, 2 with six, and one each with
  seven, eight and eleven.
- UNDATED with tokens: TY 3 (18 tokens), KH 103 (6), PE 1 (4), KH 104, PH 1 and PH(?) 31 (2 each), TY 2 and two
  fragments of Thera (1 each).
- **No site has commodity tokens in both strata.** A contrast of early against late within one place does not exist
  in this corpus. A difference between the strata can therefore never be given to time rather than to place, and the
  design has no verdict that says "drift".
- **The reader's reach.** R458's reader names a commodity for 19 of the 62 logogram tokens of the EARLY documents
  and for 471 of the 871 of the LATE ones; ten of the twenty EARLY documents that hold a logogram hold no token that
  it names (67 of 221 LATE ones). Ten of the 19 EARLY tokens are written with a lost element and read by their
  first element (27 of the 471 LATE ones). The size of a document, by which the bins are cut, is its number of
  NAMED tokens.
- By the layer's field `context` alone the early stratum would be eleven records with two commodity tokens.

The rule has three outcomes beside a failure of the instrument: no difference, with the power to have seen one; a
difference that cannot be attributed; and no decision. Each can occur in principle, and they are not equally likely:
a flat verdict needs a power that is not yet known, and what is already seen makes no decision the likeliest
end (below).

How the registered rule behaves at these sizes, by the synthetic trials of the reviewer's second round (the
registered bins, 154 late documents with the corpus's numbers of tokens, the twelve leave-outs with the find spots
by their places in the profile; invented mixes, clustered and unclustered; 200 worlds a row; a picture of the rule
and no forecast of the run):

- **Under a true null** it ends "no difference, robust" in about four worlds of five and with a turned call in one
  of five (0.80 and 0.20; 0.785 and 0.215), and "different, robust" in none of 200. So a NOT_DECIDABLE cannot be told
  from a null either: a call is looked at twelve times more, and one look in five worlds turns it by chance. (The
  second reviewer's nulls, 20,000 worlds a cell: 0.74 to 0.83, 0.17 to 0.26, and "different, robust" in one or two
  worlds of a thousand; the lead's, 4,000 a cell: 0.76 to 0.80, 0.20 to 0.24, and one in a thousand.)
- **Where every early document is drawn from another mix** (five mixes: a share of 0.35 or 0.6 moved to one class
  that the late stratum holds, or a share of 0.35, 0.6 or 0.8 of a class that it lacks), 16% to 94% of the calls
  DIFFERENT are taken back by the leave-outs, most often by room III 8, which holds 11 of the 19 tokens. A class
  that the late stratum lacks must make up about four fifths of the early tokens before three calls DIFFERENT of
  four stand.
- **A difference in the document of seven tokens alone**, even where every one of its tokens is of a class that
  the late stratum lacks, ends "no difference, robust" in 0.06 to 0.34 of the worlds and with a turned call in
  nearly all the others; a weaker difference in that document ends "no difference, robust" more often.
- **What the find spots add**: where only room III 8 differs, or only the six singletons of Vano 25 (every token
  of them of a class that the late stratum lacks), leave-outs by document alone end "different, robust" in 0.16
  to 0.40 of the worlds, the registered rule in 0.015 to 0.03.

The registered run reports the same counts for planted sets of the corpus (below).

## Inputs (pinned; the run stops on a mismatch)

| Input | Pin |
|---|---|
| `data/corpus_current/linear_a_current.json` (the layer as R743 left it) | sha256 `2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208` |
| `reports/r744/dating.tsv` (text, line ends LF) | sha256 `8963da64c1f853dcef9539c88201f9e048d6ce65e416877f448a4ce0c386c29f` |
| `analysis/r744_dating_table.py` (text; its reader of the table is called) | sha256 `f737fcdf315c297297da6b8e86a26c577729a5d29b1b59983fd5b96ded6dd947` |
| `analysis/r458_diachronic_axis.py` (text; its reader and its statistic are called, not copied) | sha256 `8c797e1e99233a8a93e02e677aed381f93a3aff7640a6d066a5de2b72428b73a` |
| this document (text, line ends LF) | the script's `PINS["registration"]`; the test holds the same value |

The script's own text is pinned by the test. Younger's pages are not committed. `analysis/r744_dating_table.py` reads
them where they are at hand (the captures that R736 pins by sha256) and rebuilds the table; a test compares the
rebuilt table with the committed one, and another holds seventeen records against what the lead read in the page.

## The dating table

`analysis/r744_dating_table.py` (features only: it reads no text of an inscription).

- **Why the field is not enough.** The site filled `context` from the heads of the entries in John Younger's pages
  of texts, and only where a record's name is the entry's name. A tablet written on two sides is two records under
  one entry, and those records have no context although the entry's head names one (PH 8a and PH 8b under "PH 8 ...
  Vano 25, MM II context").
- **Records.** The 460 records of the layer whose field `support` is `Tablet`, `Lames (short thin tablet)`,
  `3-sided bar` or `4-sided bar`: the forms on which accounts are written. R458's row took every support whose name
  holds "tablet", which is the first two. The bars are added because the Middle Minoan accounts of Malia are written
  on them; they add four documents and no commodity token, so the choice moves no test. The support is the layer's,
  not Younger's kind of object: Younger heads PH 10, one of the ten early documents with a token, "label?".
- **Entries.** Younger's pages `HTtexts` and `misctexts` in their last state (captures 20231208100907 and
  20231103092052), cut into entries by R739's reader. A record's entry is the one with the longest name such that the
  record's name is the entry's name, or that name with a side of one or two small letters, an entry's name being
  tried whole (a join as written) and then by its first number; then R736's rule for joins; then thirteen pairs given
  by hand, each read in the page (the tablets of Akrotiri, which the layer and Younger name differently; HT 154
  itself beside its fragments A to N; HT W 231 D to F; PH <29>; KN 49). Six records have no entry (KH 103 to KH 105,
  KN sceau, PH 54, ZO 1).
- **Documents.** The records of one entry are one document (the sides, parts or states of one object); a record
  without an entry is a document of its own. 351 documents.
- **The period of a record**, in this order: (1) the one period that the head of its entry names (the text up to the
  entry's first table or first indented block), doubted if a question mark follows one of its mentions; (2) else the
  statement of find context that stands over its section of the page; (3) else the layer's field; (4) else none.
- **The statements over a section.** Three sections carry one between their heading and their first entry, and all
  three are read: Haghia Triada "LM IB context"; Zakros "LM IB context."; Khania "The documents here all come from
  presumed LM IB contexts.", whose "presumed" is read as a doubt, as a question mark is. The head goes first, so the
  four tablets of Khania whose heads name a later period keep it. The eleven records that Khania's sentence dates
  include one tablet of the later excavations, KH 101, whose head gives a place and no period; its neighbour of the
  same reports, KH 102, and KH 100 before it are LM IIIA by their heads. The sentence was hardly written for it,
  and the doubt and the arm without the doubted dates cover it (one token). The script lists the sections whose
  own lines name a period and stops unless they are these three and two more, whose lines speak of something else
  and are not read
  (Mokhlos: the houses of two sherds that a newsletter mentions; Samothrace: the sequence of a site and a seal of
  Keos). Neither has a record on a support of account.
- **The find spot of a record**: the words of the head that end in a comma directly before the period, from the
  round bracket or semicolon before them ("Vano 25" in "(GORILA I: 299; Vano 25, MM II context)"). A head that sets
  its place off otherwise gives none: KE 1's "(Area N; found with KE Wc 2 and Zb 4; MM III context)" (no token).
- **What it gives.** 192 records take their period from the head, 237 from a statement over a section (Haghia Triada
  205, Zakros 21, Khania 11), none from the layer's field alone, and 31 have none. The table dates 119 records that
  the layer's field leaves empty (MM II 26, MM III 18, MM IIIB 5 of which 3 doubted, MM IIA 1, LM IA 3, LM IB 64 of
  which 11 doubted, LM II 1, LM IIIC 1). Where Younger's page and the field both name a period they agree (310
  records, no difference). Read the same way, the state of 2019 gives the same period to every record but KN 49,
  which has no entry there.
- **What it is not.** A reading of one source's statements of find context, which is the context of discard and not
  of writing. No date is established, and nothing is written into the layer: whether these periods should fill the
  layer's field is a question for the user.

## Population, documents, strata

- **Strata.** EARLY: Middle Minoan (`MMIA`, `MMIB`, `MMII`, `MMIIA`, `MMIIB`, `MMIII`, `MMIIIA`, `MMIIIB`). LATE:
  LM I (`LMI`, `LMIA`, `LMIB`). OTHER: any other period (LM II, LM IIIA, LM IIIC, and one record of Melos that
  Younger dates 'LB I', which is LM I by another scheme's name: it holds no commodity token, so its filing moves
  nothing). UNDATED: no period. OTHER and UNDATED enter no test of the verdict. A doubted period counts as its
  period.
- **Why the line runs after MM III.** The sets are R458's own for its cross-check (`EARLY_CTX`, MM IA to MM IIIB;
  `LATE_CTX`, LM IB), that is Middle against Late Minoan; LM IA and undivided LM I are added to the late side (four
  documents, no commodity token). MM III is often counted with LM I as Neopalatial, and the other cut is as
  defensible. The lead knew the margins when keeping R458's line, and knew that it puts both large early documents
  (Malia's, MM III: 11 of the 19 tokens) on the early side. The other cut is a reported arm.
- **The unit is the document**, not the record: the sides of one tablet are not two observations. The tablets of
  one room are not independent observations either: the robustness rule answers that as far as it can.
- **A test reads only the documents with at least one commodity token** (as R458's permutation does).

## The reader

R458's own: a record's `transliteratedWords` through R458's `tokens_classified()`, and each token of its class
`LOGO` through its `commodity_base()`, which gives the commodity class or nothing (GRA, OLE, OLIV, VIN, CYP, FIC,
VIR, VAS, TELA, TEL, LANA, AROM, CROC, BOS, OVIS, SUS, CAP, EQU, FAR, HIDE, MUL, RICE; NI counts as FIC). Called from
R458's file, not copied.

**One addition, R733's: the token `QI` is the commodity `OVIS`**, matched exactly. Since R732 the layer writes the
sheep sign QI, which R458's list does not name (R733's registration, "The lexicon", gives the evidence). One LATE
token; none EARLY.

What this reader is: a list of names. A sign counts only if the list names it, a composite sign only by its first
element (`*304+CYP` and `QI+SI` count for nothing: R458's rule, and R733's for `QI+SI`), and the numbered signs
without a name and the animal signs with a mark of sex count for nothing. HIDE is the site's name for the numbered
sign *180. Every statement below about "the commodity mix" is about the signs that this reader names.

## The statistic

R458's `chi_square_2xk` on the pooled commodity tokens of the two strata, with its pooling of the classes whose
expected count is below 1 in either row: the statistic of the claim. With 19 early tokens among 490, a class stands
by itself only if it holds about 26 tokens or more in both strata together (the line moves a little with the
permutation, in which the early stratum has 16 to 19 tokens); all thinner classes go into one bucket. The statistic
is in effect the frequent classes and the rest. The script computes it on count vectors and holds the result against
R458's function on the observed table (and, in the self-test, on random tables).

Reported beside it, through the same permutations: the total variation distance between the two mixes (half the sum
over the classes of the absolute difference of the two shares), and **a distance that weighs each document once** (the
same distance between the two strata's mean shares per document), with a p of its own. The second tells whether a
call belongs to the two large documents; it has no weight in the verdict.

## The test that decides

A permutation test of the stratum labels over the documents, **within bins of document size**. The size of a
document is its number of commodity tokens. In each permutation each bin keeps its number of early documents, and
which of its documents are early is drawn uniformly without replacement. The statistic is recomputed on the pooled
tokens.

- **The bins are 1; 2; 3-4; 5-7; 8 or more**, by this rule: in order of size, the narrowest ranges of sizes that
  hold at least 15 LATE documents with a token; what is left at the end joins the last range. The script recomputes
  the rule on the late stratum and stops if it gives other bins. The early document of four tokens stands with 22
  late ones, the one of seven with 19, the eight singletons with 69.
- Where the bins come from. The form of the rule and the number 15 are the reviewer's. The number was an example,
  given with the early profile and the late sizes in view (not the mix) and before anyone had worked out its bins;
  it has no other argument, and it is kept because a number named before its bins were known is as blind as this
  design gets. It matters: the last range closes with exactly 15 documents, and with 13 or 14 the document of seven
  would stand with 21 late ones, with 17 to 22 with 35. The lead's first bins (1; 2; 3; 4-5; 6-8; 9 or more) were
  drawn by eye with the early profile in view and gave no reason. Three arms stand around the registered bins: the
  first bins (the seven with 20 late documents), one bin for each size (with 5), and the rule at 20, which gives 1;
  2; 3-4; 5 or more (with 35). The four do not lean alike (below): one bin for each size is level; the first bins
  and the rule at 20, in which the document of seven stands lower in its bin, reject a true null less often than
  0.05 where the tokens of one document resemble each other (0.036 to 0.045 and 0.022 to 0.033 in the two
  reviewers' synthetic nulls; 0.041 to 0.042 and 0.029 in the lead's), so that even under a true null the
  registered p tends to be the smallest of the four: in clustered null worlds it is the smallest in about four
  of five (0.78 to 0.86 in the second reviewer's, 0.74 to 0.80 in the lead's; 0.25 if the four leaned alike).
- p = (1 + the number of permutations whose statistic is the observed one or more) / (1 + N), N = 1,000,000, seed
  744001.
- alpha = 0.05. **A p at most three Monte Carlo standard errors from alpha is no call** (the standard error taken at
  alpha: 0.00022 for N = 1,000,000, so the band is 0.04935 to 0.05065). Otherwise the call is DIFFERENT below alpha
  and SAME above it.
- The null of the test: among documents of one size bin, the early and the late ones are exchangeable. It does not
  ask the early fragments to look like whole late ledgers. It is false wherever documents differ by place, whatever
  their date; the verdicts are named accordingly.
- **The test leans at the real sizes.** The null is false, too, where the early documents are not of the sizes of
  the late ones of their bin, and here they are not: the documents of seven and of four tokens are each the
  largest size of their bin (5-7; 3-4), so a permutation gives the early stratum 16 to 19 tokens where the
  observed one has 19. Where the tokens of one document resemble each other, a stratum of larger documents lies
  further from the pooled mix by chance alone. In synthetic nulls of equal mixes with the real sizes (the
  reviewer's third round: invented mixes, 3,000 to 4,000 worlds a cell, the script's test) the test rejects at
  the 5% line in 0.07 to 0.10 of the worlds where documents are clustered and in 0.05 to 0.065 where they hardly
  are; one bin for each size keeps about 0.05 in all of them (0.043 to 0.060); and with the two large documents
  at the foot of their bins (five and three tokens) the registered test falls under 0.05 (0.023 to 0.041). A
  permutation test of the reviewer's own writing shows the same lean on 1,000 clustered worlds a cell (0.065 to
  0.094 against 0.048 to 0.063 for one bin for each size): it is not the script's code. The lead's own worlds (1,500 a
  cell) give the same: 0.089, 0.063 and 0.056 from clustered to unclustered for the registered bins, 0.043 to
  0.055 for one bin for each size, 0.035 to 0.047 at the foot.
  **The statistic adds a second source, which needs no resemblance.** A class stands by itself where it holds at
  least the number of all tokens divided by the number of early ones, and the observed stratum has the most
  tokens of any arrangement: it keeps a class apart that some of its permutations pool (a class of 26 to 30
  tokens in both strata together for the whole stratum, of 38 to 48 for the stratum without Vano 25). In
  synthetic nulls without any resemblance (the second reviewer's, 20,000 worlds a cell; the lead's, 5,000), in
  worlds with no class on any line every test is level (0.048 to 0.054); the test without Vano 25 rejects in
  0.072 to 0.076 where classes lie on its line (0.050 to 0.052 with one bin for each size on the same worlds),
  and the whole stratum in 0.053 to 0.057 where one lies on its own (0.046 to 0.050 with one bin for each
  size). By R458's late table (below) no class lies on the whole stratum's line and two lie on the other (VIR
  40, VIN 38).
  The leave-outs that keep a large document lean alike (eleven of the twelve; the reviewer measured three of
  them, the second reviewer each kind); the one without room III 8 does not: its eight singletons stand in a
  bin of one size, and no arrangement changes its number of early tokens or its line.
  What follows:
  - the p of the test may be somewhat too small. A p near the line is to be read beside the arm with one bin for
    each size and beside the level that the run measures on planted nulls at the real sizes (below);
  - **the verdict DIFFERENCE_CONFOUNDED keeps its level whatever the lean, as far as single documents are
    exchangeable**: the call must stand with room III 8 left out, and that test has no lean (eight singletons
    among the singletons). Six of the eight are of one room, Vano 25. Where the documents of one find spot
    resemble each other that test is not exact either, and what it then finds is the room: a difference by
    place, which the verdict names. In synthetic nulls at the real sizes the rule ends "different, robust" in
    one or two worlds of a thousand where single documents are exchangeable, and in 0.01 to 0.10 where the
    documents of a find spot share one mix and nothing differs by date or by site (the second reviewer's
    worlds: 0.008 to 0.098, from rooms mildly to very strongly of one kind; the lead's: 0.012 to 0.083);
  - under a true null the lean moves outcomes from "no difference, robust" to a turned call, that is from a
    possible FLAT_WITHIN_POWER to NOT_DECIDABLE; a false DIFFERENCE_CONFOUNDED stays bounded by that test, on
    the same condition;
  - the bins stay as the rule gave them: to choose others now would be to choose them with the early profile in
    view, and one bin for each size would leave the control with one document of Khania for the seven and none
    for the four.
- A difference that sits in one large document fixes no p: with the other nine as they are it can lie anywhere
  under one in twenty, and above it where late documents are each of one class. The rule on single documents
  answers it.

## Robustness: no call that one document or one find spot turns

The test is repeated with each early document left out in turn (ten tests), and with each early find spot that holds
more than one of these documents left out in turn (two tests: Vano 25 of Phaistos, room III 8 of the palace of
Malia; a find spot of one document is that document's test). N = 1,000,000 each, so the same band; seeds 744100 + i
for the i-th document and 744150 + j for the j-th find spot, both counted from 0 in the order of the dating table (a
find spot of one document keeps its place in the count). **The call is robust if every one of these gives the same
call as the whole stratum** (a test that lands in the band counts as another call). A call that is not robust, or
NEAR_LINE, is no call. The late stratum is not thinned: it has 154 documents.

What a robust DIFFERENT needs under this rule: the difference must show again in the eight singletons alone (room
III 8 left out) and again in the stratum without Vano 25 (four documents, 13 tokens): a replication in two parts. That
is a fair thing to ask of four find spots, and much to ask of 19 tokens. In tokens each part is mostly one room:
Vano 25 holds six of the eight singletons, room III 8 eleven of the 13 tokens. Two rooms that each differ from the
late stratum can satisfy the rule, and that is a difference by place.

What the rule cannot tell apart, and says so in its reading: a call that turns when one document or one find spot is
left out is what one odd document or room gives; it is what a difference in every document gives at this size unless
it is very strong; and it is what no difference at all gives in a good share of cases.

## The positive control and the checks of the instrument

The question a flat result must answer is whether the design would have seen a difference. The yardstick is the
claim's own: two places of one date, Haghia Triada and Khania, both LM IB.

**Planted sets.** The reference is the LATE documents of Haghia Triada with a token (92), the alternative those of
Khania (50). A planted early stratum follows the profile of the real one: for each real early document, largest
first, a place is drawn (the alternative with probability f, the reference otherwise) and a donor is drawn uniformly
among that place's unused documents of the same size bin; if there is none, among those of the nearest larger bin
that has one; if none is larger, among those of the nearest smaller bin that has one; if the place is used up, the
other place. A donor with more tokens than the early document is cut down to its number, the tokens drawn at random;
one with fewer is taken whole. The planted late stratum is every document of the reference that gave nothing. The
test above is then run on the planted set (2,000 permutations) and rejects at p of 0.05 or less (no band).

- f = 0, 0.25, 0.5, 0.75, 1; 2,000 planted sets for each.
- **Power** is the rejection rate at f = 1: every early document replaced by a document of Khania of its size bin.
  The line 0.80 has no band: the rate decides as it is estimated (its standard error is at most 0.011).
- **What the power stands for.** Ten documents of another place, which differ from Haghia Triada's as Khania's do,
  set against Haghia Triada's. It is the power against Khania's difference, not against "a difference of that size"
  in general (at one size the rate moves with the class in which the difference lies), and it is over Khania's
  documents as they are: Khania has no document of four tokens and one of seven, so the donor of the four is one of
  six documents of three tokens, taken whole, and the donor of the seven one of five documents of five to seven. The
  planted strata then hold 16 to 18 tokens where the real one holds 19, which by the reviewer's trials lowers the
  rate if anything. The report gives the planted strata's numbers of tokens and the rate for each pair of large
  donors.

**Two checks that the instrument is built as described.** If either fails the verdict is INSTRUMENT_FAIL and the
targets carry no label. Neither can fail short of an error in the code: the first holds by construction (the planted
early documents of f = 0 are drawn as the test's own permutations draw), and the outcome of the second is known.

1. **Size.** The rejection rate at f = 0 is at most 0.05 + 3 standard errors = 0.0646.
2. **The known difference at full size.** Khania's documents against Haghia Triada's, all of them, by the same test
   (N = 100,000): p at most 0.001. (R458 prints a chi-square of 144 for the two on tablets.)

Neither probes what could spoil the test in the corpus. One such thing is that documents of one date are not
exchangeable because they come from different places (sites, or rooms of one site): nothing can probe that (the
planted sets draw their donors across Haghia Triada, not by room), it is the confound that the verdicts are named
after. The other is that the two large early documents are the largest of their bins: the size check is
blind to it, since its planted nulls take their large donors at random in the bin, as the test's own permutations
do. The planted nulls at the real sizes (reported, below) are made to show it.

The requirement for a flat verdict: **power at f = 1 of 0.80 or more.**

## Verdict (fixed now)

| Verdict | Rule |
|---|---|
| INSTRUMENT_FAIL | a check of the instrument fails |
| DIFFERENCE_CONFOUNDED | the call is DIFFERENT and robust |
| FLAT_WITHIN_POWER | the call is SAME and robust, and power at f = 1 is 0.80 or more |
| NOT_DECIDABLE | anything else: a call on the line, a call that one early document or find spot turns, or SAME with power under 0.80 |

Readings, printed with the verdict:

- **FLAT_WITHIN_POWER.** Dated by find context, the test finds no difference between the commodity signs of the
  early and of the late documents of account, the call stands with any one early document or find spot left out, and
  ten documents of another place that differ from Haghia Triada's as Khania's do would have been told apart with the
  stated power. That is all that flat means here: a smaller difference is not excluded, nor one that sits in the two
  largest early documents alone, whose rate of detection is stated beside the power.
- **DIFFERENCE_CONFOUNDED.** Dated by find context, the early and the late documents of account differ in the
  commodity signs that the reader names, by more than documents of one size bin differ when the labels are shuffled,
  and the call stands with any one early document or find spot left out. No site holds both strata, so the
  difference cannot be given to time or to place: 'diachronically flat' is not supported, and a drift is not shown.
- **NOT_DECIDABLE.** The corpus does not decide the question, and neither flatness nor a difference can be claimed;
  the reasons are listed with the verdict. A call that turns when one document or one find spot is left out is what
  one odd document or room gives; it is what a difference in every document gives at this size unless it is very
  strong; and it is what no difference at all gives in a good share of cases, since the call is looked at twelve
  times more (the report gives that share for its planted nulls). The run cannot tell the three apart.
- **INSTRUMENT_FAIL.** A check of the instrument failed (its rejection rate on planted nulls, or its finding of the
  known difference between Khania and Haghia Triada). The targets are reported and carry no verdict, and nothing
  follows for the claim.

**What the verdict means for C16.** R712's C16 keeps the status that R712's rule gives it. C16 has two halves, "place"
and "not time".

- FLAT_WITHIN_POWER supports this much of "not time": no difference by date of the kind and size that the power
  covers (Khania's difference from Haghia Triada, in all ten documents). It does not support "no difference as large
  as the difference by place" in general, and not for a difference in the large documents alone.
- DIFFERENCE_CONFOUNDED: "diachronically flat" may not be claimed, because the strata differ; "not time" is then
  without support, and so is "time".
- NOT_DECIDABLE: "diachronically flat" may not be claimed, because the corpus cannot tell.
- INSTRUMENT_FAIL: nothing follows.

None supports "drift".

## Reported, with no weight in the verdict

Computed in the registered run only.

- The margins, every early document with its tokens and its find spot, and the mix of each stratum and of each late
  site.
- The two distances named under "The statistic", each with its null.
- **Two other nulls for the same statistic.** (a) Donors cut down: each early document is replaced by a late
  document drawn among those with at least as many tokens and cut down to its number (if none is left, the unused
  late document with the most tokens, whole); 200,000 draws. (b) R458's kind: the labels permuted over all documents
  without bins (200,000 permutations).
- **Of the planted sets:**
  - the unstratified test on the 2,000 planted sets of f = 0: how often R458's kind of test rejects a null;
  - **the 2,000 sets of f = 1 tested against the whole late stratum** (Haghia Triada's and Khania's unused documents
    and the other late sites'), beside the registered rate against Haghia Triada alone: the first is the rate for a
    stratum of Khania's own kind, the second, by the reviewer's synthetic trials, about the rate for a place that
    has no document in the late stratum, which is what the early sites are;
  - **a second planted difference: the two largest documents alone** from the alternative, the eight singletons from
    the reference (2,000 sets). A flat verdict states this rate beside the power and does not require it;
  - **the whole rule** on the first 300 planted sets of f = 0 and of f = 1: the call (p of 0.05 or less, no band),
    each planted early document left out in turn, and each of the two find spots left out by the places that its
    documents take in the profile (the profile runs largest first, equal sizes in the dating table's order; the
    room's two documents are the places 0 and 1, the vano's six the places 3 to 7 and 9 of the ten, counted from
    0), 2,000 permutations each: how many sets end DIFFERENT and robust, SAME and robust, or with a turned call;
  - the rejection rate at f = 1 for each pair of donors of the two largest documents;
  - **planted nulls at the real sizes**: 2,000 planted sets of f = 0 in which each donor has exactly the number of
    tokens of the early document that it stands for (Haghia Triada has three documents of seven tokens, nine of
    four and 39 of one), the registered test on each (2,000 permutations; rejection at p of 0.05 or less), and
    the whole rule on the first 300 of them: the level of the test, and the ends of the rule under a true null,
    at the real profile in Haghia Triada's world. The rate rests on three documents for the seven and is given
    for each of them. It has no weight: the two checks above stay the checks.
- **Where the observed statistic stands**: the chi-square of the early stratum against Haghia Triada's documents
  alone, among the planted statistics of f = 0 and of f = 1 (the share of planted nulls at or above it, the share of
  planted place-sized differences at or below it).
- **Eight arms**, each by the test above with N = 200,000: without the doubted dates (in both strata); MM II alone
  as the early stratum; MM III alone; the other cut (MM II early; MM III and LM I late); Haghia Triada alone as the
  late stratum; the lead's first bins; one bin for each size; the rule of the bins at 20.

## Already seen

- **R458's results on nearly the same documents.** R712 runs R458 on each layer: on the current corpus its row A
  reads `weak`, permutation p 0.0371 from 10,000 permutations at one seed, chi-square 29.68 for early against late on
  15 early commodity signs of 47 early tablets, and 144.4 for Haghia Triada against Khania. Its committed results
  file (the baseline's) prints the mix of its strata class by class. Late, 438 signs on the tablets of Haghia Triada
  and Khania: OLE 106, GRA 87, CYP 81, FIC 66, VIR 40, VIN 38, OLIV 17, TELA 2, CAP 1, HIDE 0. Early, 16 signs on
  the tablets of Phaistos and Petras: VIR 4, GRA 3, FIC 2, CAP 2, HIDE 2, OLE 1, CYP 1, VIN 1, with the notes that
  CAP stands on one tablet (PH(?) 31a) and HIDE on two fragments (PH 13a, PH 15b). And by site: Haghia Triada OLE
  31%, GRA 24%, FIC 13%, VIR 10%, VIN 10%, OLIV 5%; Khania CYP 51%, FIC 20%, GRA 9%, OLE 8%, VIR 7%, VIN 6%. Haghia
  Triada and Khania are 433 of this design's 471 late tokens. R458's early stratum and this design's share
  Phaistos's dated tablets and lames; they differ in Petras and in the undated tablets of Phaistos (R458 only) and
  in Malia and Knossos (here only).
- **R742's examination**: R458's p with 400,000 permutations (0.0360 on R742's layer); each early tablet and each
  early site left out; the two supports of R742 one at a time.
- **The margins above**, and with them which documents are early and hold a token (PH 8, PH 10, PH 12, PH 13, PH 14,
  PH 15 and PH 25; MA 4 and MA 6; KN 28), their sizes and their find spots.
- **The openings of some entries.** The lead's first listing of Younger's entries (a design-phase file) holds the
  opening of each, up to about 230 characters, and for thirty of the 33 early entries that reaches the table of
  the transcription (in MA 4's and PH 13's no further than its header). The lead printed thirteen of the early
  openings (KE 1, KN 1, KN 2, MA 1, MA 2, MA 4, MA 6, MA 10, PH 3, PH 6, PH 8, PH 9, PH 28). Three of them belong
  to the ten early documents with a token: MA 4's, which shows no row; MA 6's, which shows the sign *180 twice
  (the layer writes it HIDE); and PH 8's, whose first row shows a numbered vessel sign that the reader does not
  name. The other ten are of documents in which the reader names no sign; four of them show a numbered sign
  (KN 2, MA 1, MA 10, PH 3), none a commodity that the reader names. The openings of the remaining early entries
  are in the file and were not printed; among them are those of PH 10, PH 12 and PH 15, in which the reviewer
  found a commodity sign or a numbered sign (read with every sign masked). Of late and undated entries
  the lead printed 23 openings (17 late, 6 undated). A sign that the reader names shows in two of them, the oil
  sign at HT 2 and twice at TY 3, an undated tablet that enters no test; some late ones carry Schoep's or
  Montecchi's class of the tablet's content (oil, figs, personnel): nothing that R458's tables do not show of
  the late mix. The reviewer, learning how a page is built, saw the logogram column of MA 6 and the first lines
  of PH 8 in Younger's transcription, computed nothing from it and wrote none of it down. The second reviewer
  took from the lead's listing counts (how often one code stands in the lines of HT 2 and TY 3; yes or no for
  twenty early heads), three early heads with every word of content, every code and every numbered sign masked,
  the first 28 characters of four lines (name and kind of object: KE 1, KE Zb 4, MA 6, PH 8), the headings of
  the two files, and, unmasked, the opening of one late entry, HT 2, with the start of its first row (the oil
  sign that the lead's own printing shows); of an early document the second reviewer read no line of a
  transcription.
- **What this adds up to.** The late mix by date is known in the main, and it holds almost no HIDE. Three of the ten
  early documents are known to hold HIDE: PH 13 and PH 15, singletons of Vano 25, and MA 6, the largest, of whose
  seven tokens the lead knows two (those of its side a, which its opening shows). HIDE falls into the statistic's
  one bucket of thin classes, where the late stratum is thin (in R458's late table the classes under 26 signs
  hold 20 of 438). **The lead expects**: the test on the whole stratum calls DIFFERENT, with a p that hangs on
  MA 6; with MA 6 left out, or with room III 8 of Malia left out, it calls SAME; and the verdict is NOT_DECIDABLE,
  with MA 6 and the room named as what turns the call.
- **How far the synthetic pictures carry that expectation.** The reviewer's pictures of it (two singletons of one
  room of a class that the late stratum lacks; the large document with k of its seven tokens of that class; the
  rest null; two invented late mixes, in which the pooled classes hold 11% and 5% of the tokens; clustered and
  unclustered; 200 worlds a cell). Where the document holds the class throughout (k = 7), the rule ends with a
  turned call in 0.915 to 0.985 of the worlds, "no difference, robust" in 0 to 0.06 and "different, robust" in 0
  to 0.085. Where it holds it twice (k = 2), which is all that its opening shows, the rule ends with a turned
  call in 0.31 to 0.925, "no difference, robust" in 0.05 to 0.685 and "different, robust" in 0 to 0.025; which
  end is the likelier there turns on how thin the late stratum is in the pooled classes (the thinner, the more
  turned calls), and nobody may measure that on the strata by date before the run; R458's table by site, above,
  is nearer the thinner of the two mixes (20 of 438 is 4.6%). So NOT_DECIDABLE is the likeliest verdict and not
  the only one in view: if MA 6 holds the sign only twice and the late stratum is not thin where it falls, the
  rule's likeliest end is "no difference, robust", and the verdict is then flat or not by the power, which is
  not known. A DIFFERENCE_CONFOUNDED would need the eight singletons to carry a call by themselves. The likeliest
  sentence of the round is the one that R742 already wrote: flatness was never certified, and a drift is not
  shown.
- **Who fixed what, knowing this.** The rule on single documents was fixed before the lead saw MA 6's sign (it
  answers R742's finding on R458). The cut after MM III, the statistic that weighs a document by its tokens, the
  robustness by find spot (taken from the reviewer's first round) and the first bins were fixed by the lead with the
  margins in view and the mix in mind. The registered bins follow the reviewer's rule (above). None of this is a
  reason not to run it: a rule fixed in advance, a yardstick and a power figure are what R458 lacked.
- **The self-test's rates** (synthetic, above), the two reviewers' synthetic trials quoted above (their numbers
  of tokens per document are the corpus's; their mixes are invented; their scripts and outputs are kept with the
  design-phase files), and the lead's own synthetic checks of the test's level and of the rule's ends at the
  real sizes (kept there too).
- **Dry runs of the script.** Both reviewers ran the script's own `main()` to its end on the real documents with
  every commodity token replaced by one class (the reviewer in round 3, the second reviewer in rounds 4 and 5),
  and a test of the round has done so since. No mix exists in such a run (every statistic is 0 and every p is
  1): it shows the seeds, the shapes of the tests and that the outputs are written, and nothing of a stratum's
  mix.

## Not computed, not claimed

- The other rows of R458's table (opener and closer vocabulary, the KU-RO presence rate, the divider density) keep
  R458's strata by site. They are not redesigned here and nothing here speaks for or against them.
- No date is assigned to an undated document, and no period of the table is argued for beyond its source. The nine
  undated documents with a token (37 tokens) enter no test and no arm.
- A verdict here is about the commodity signs that R458's reader names, on the documents that one source dates.

## Registered constants

| Constant | Value |
|---|---|
| alpha | 0.05 |
| no call | p at most 3 standard errors (at alpha) from alpha |
| size bins (commodity tokens per document) | 1; 2; 3-4; 5-7; 8 or more (the narrowest ranges with at least 15 LATE documents) |
| the bins of the arm with the rule at 20 | 1; 2; 3-4; 5 or more |
| permutations: the test; each document or find spot left out; each arm; the full-size check | 1,000,000; 1,000,000; 200,000; 100,000 |
| draws and permutations of the two other nulls | 200,000; 200,000 |
| f | 0, 0.25, 0.5, 0.75, 1 |
| planted sets per f; permutations per planted set | 2,000; 2,000 |
| planted sets for the whole rule, of f = 0 and of f = 1 | 300 |
| the second planted difference | the 2 largest documents alone |
| planted nulls at the real sizes | 2,000 sets, 2,000 permutations each; the whole rule on the first 300 |
| power wanted at f = 1 | 0.80 |
| size check | 0.05 + 3 * sqrt(0.05 * 0.95 / 2000) = 0.0646 |
| full-size check | p at most 0.001 |
| reference, alternative | Haghia Triada, Khania |
| seeds | the test 744001; a document left out 744100 + i; a find spot left out 744150 + j; arms 744200 + i; full size 744300; donors cut down 744400; unstratified 744500; planted sets 744600 + the index of f; the second planted difference 744650; the test on a planted set 10,000,000 + 100,000 * the index of f + the set; the unstratified test on a planted null 20,000,000 + the set; the test of the second planted difference 30,000,000 + the set; against the whole late stratum 40,000,000 + the set; the whole rule on a planted set 50,000,000 + 1,000,000 * the index of f + 100 * the set, and then + the place in the profile of the document left out, or + 50 + k for the k-th find spot of more than one document, places and k from 0; planted nulls at the real sizes 744660; the test on one of them 60,000,000 + the set; the whole rule on one of them 70,000,000 + 100 * the set, and then as before. Every count is from 0: the arms in the order of the bullet "Eight arms", the values of f in the order of the row f, the sets in the order in which they are drawn |

## Outputs and run

`reports/r744/commodity_mix_by_date.json` and `analysis/r744_commodity_mix_by_date_results.txt`. The script has three
modes: `--selftest` (synthetic, no corpus), `--margins` (the table and the bullets above) and the registered run,
which stops unless this document, the dating table, its script, R458's script and the layer are the pinned files.
Standard library only; one process; every random draw from a seeded generator; no value of the report depends on the
order of a set (R458's function sums over one, so the script uses it only to hold its own statistic against). Between
this commit and the run the script has no results file, and the repository audit warns of it.

## Tests (`tests/test_r744_commodity_mix_by_date.py`, `tests/test_r744_dating_table.py`)

The pins of this document, of the script and of the inputs, and that the registered run stops on an empty or changed
pin; the constants of this document against the script's; the readings above against the script's, word for word; the
statistic against R458's function; the rule of the bins; the rule of the call and of the verdict on fabricated
values; the permutation test on tables small enough to count by hand; the leave-one-outs by document and by find
spot, with their seeds; the planted sets (no donor twice, by tokens that name their document; donors of the exact
sizes, in the power curve too) and the whole rule on one, with its seeds and with the set's own p; every seed that
a power curve hands to a test or to a generator of planted sets, none twice, and the late stratum of each kind of
planted test; the other null; the arms and their order; the self-test's rates; the stops (a pin, other bins than
the rule's at 15 or at 20, records of one document that differ); the script's `main()` to its end on the real
documents with every commodity token replaced by one class (few permutations, the outputs in a temporary
folder), with what it hands to each of its tests (the seed, the number of permutations, the numbers of early and
of late documents, the bins); the dating table's counts as stated above, the rule for a record's entry with a
join and a cross-reference, seventeen records typed from the page; with Younger's pages at hand, the table
rebuilt and compared; and, after the run, the report against the rules (every p of a test, a leave-out, an arm,
a check and the two other nulls from its counts, every call from its p, their seeds and numbers of
permutations, every planted rate from its count, the verdict from the report's own numbers).

## Review before registration

Five rounds by two independent reviewers, before this commit. Each worked from the files and from a brief that
stated the rule (nothing of a stratum by date may be computed), wrote trials of their own and kept a log; the lead
checked every finding against the files before acting on it. "The reviewer" in this document is the reviewer of
rounds 1 to 3; rounds 4 and 5 are a second reviewer's, who began from the files and the notes of the first.

| Round | New findings | More than wording | What they changed |
|---|---|---|---|
| 1 | 24 | 15 | the dating rule (of the three statements that stand over a section it had read one); one pairing; the bins, by a rule; robustness by find spot; what the planted sets report; the pins; the account of what was already seen; an arm that dated undated documents by their site was removed |
| 2 | 7 | 4 | the synthetic rates quoted here (they were the first draft's rule's); the find spots in the whole rule on planted sets; what the number 15 rests on, and the arm at 20; what the lead had printed of the openings |
| 3 | 5 | 2 | how strong the planted differences of the synthetic pictures were (the forecast drawn from them was overstated); the lean of the test at the real sizes, with the planted nulls at the real sizes as a reported line |
| 4 | 4 | 1 | the condition on which DIFFERENCE_CONFOUNDED keeps its level; the second source of the lean; tests of the new line, and the script's `main()` run to its end on blanked documents |
| 5 | 4 | 1 | the account of what the second reviewer had taken from the lead's listing (short, by that reviewer's own notes of round 4); who made dry runs; how four sentences of round 4's mends read; what `main()` hands to each of its tests, now held by the test of the dry run |

Every finding was taken; one in part, by the lead's choice (round 1: the second planted difference, the two
largest documents alone, is reported and not required for a flat verdict; the reviewer found that the reason
holds). Each round checked the mends of the round before it by its own means: round 2 found 20 of the 24 mended,
three with a remainder that round 3 found mended, and the one taken in part; round 3 found seven of seven,
round 4 five of five, round 5 four of four. Before taking the findings whose numbers stand in this text (the
lean at the real sizes, the arms, the rooms, the pooling line), the lead recounted each with code and worlds
written for that check.

**What no reviewer read.** The mends of round 5's four findings, the row of round 5 and this paragraph were
written after the last report; the lead checked them alone, by the round's tests and by 27 changes of the script
made in memory, one at a time, each of which a test now catches (among them the thirteen that the second reviewer
had found uncaught before the run; the list and its output are with the design-phase files). Three changes that
the second reviewer tried stay uncaught before the run: two that the reviewer called contrived, and the power read
from another row of the curve, which the test of the report catches after the run. The three hashes of the freeze
(this document's in the script; this document's and the script's in the test) were filled after that; the second
reviewer had shown on copies that the test of the pins accepts a state filled in that order and refuses an
inconsistent one. The second reviewer did not read the dating script's code, the dating table, Younger's pages
or R458's reader: the first reviewer checked these in rounds 1 and 2, and they have not changed since but for
one line of the dating script's docstring, which the second reviewer confirmed by the file's earlier hash. No
reviewer ran the registered run or counted a token by class in a stratum taken by date.

## Design-phase files

Outside the repository, with the lead's ledger of the round: the censuses of the layer's field and of Younger's heads
and sections from which the dating rule was made (the first listing holds the opening of each entry, not its head
alone: see "Already seen"), a view of the table for reading by eye, the two reviewers' notes of each round with
the scripts and outputs of their trials, the lead's answers to them, and the lead's own synthetic checks with
their outputs.
