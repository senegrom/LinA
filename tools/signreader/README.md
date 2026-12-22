# Linear A sign reader

A program that reads Linear A signs from images of inscriptions (photographs of the clay and published line drawings).
It finds each sign, names it, puts the signs in reading order, joins them into words and adds up numeral strokes.

Pipeline (one image in, a line-by-line reading out):

1. **Detection** (`train_detector.py`): Faster R-CNN (ResNet-50-FPN v2, COCO weights), fine-tuned to put a box
   around every sign.
2. **Classification** (`train_classifier.py`, `train_classifier_v2.py`, `train_classifier_v3.py`) names each box.
   - v1 is a ResNet-34 (ImageNet weights) at 112 px, trained on Linear A only.
   - v2 is the same network pretrained on Linear A together with Linear B, then fine-tuned on Linear A. Linear B-only
     signs are masked out when reading.
   - v3 is a ConvNeXt-Tiny at 224 px, trained like v2 with mixup. Its input pipeline runs on the GPU: each sign is
     rendered once into a context canvas, the canvases are held in GPU memory, and the window around the box and all
     augmentation are computed there in batches. The reader prepares v3's input with the same code.
   - `select_classifiers.py` chooses on the validation split which classifiers the reader averages, and whether v3
     also reads each sign through several windows (test-time margins 0.06, 0.12, 0.20).
3. **Reading order and words** (`layout.py`): boxes are grouped into lines and read left to right.
   - Between two syllabic signs a word ends when they are far apart or when the word-break model says so
     (`train_boundary.py`, see below).
   - Numeral components are added up (90 + 7 → 97).
4. **Sequence model** (`seqlm.py`): a sign-bigram model of the corpus picks the most plausible path through each
   box's top-5 candidates (Viterbi).
   - The model is trained without the held-out documents.
   - Its weight is chosen on the validation split.

## Results (held-out documents)

The 24 documents in `config.HELDOUT_DOCS` are held out in every source and on every face. Photographs exist for 22 of
them and drawings for 23. Scoring aligns the reading with the corpus transliteration (`scoring.py`, Levenshtein).
Chance is the same reading scored against the other documents.

| Images | Signs found (chance) | Precision | Whole words (chance) | Numerals |
|---|---|---|---|---|
| Photographs | **63.5 %** (11.0 %) | 75.8 % | 27.5 % (1.7 %) | 41.5 % |
| Drawings | **83.1 %** (11.5 %) | 84.4 % | 52.4 % (3.2 %) | 55.8 % |

Since 2026-10-12 the default reader is the whole reader retrained on lineara.xyz PR #14's corrected image maps: arm b
of the registered test "Default reader retrained on PR #14's maps" below, whose verdict was ADOPT. Its models are that
arm's (see "Running it"). The rows use:
- the detector's boxes;
- the classifier set chosen on validation: v3, which reads each sign through three windows (margins 0.06, 0.12,
  0.20);
- the sequence model, at weight 0.4 chosen on validation;
- the word-break model (spacing rule or model, threshold 0.7, chosen on validation).

The previous default was v1 + v3 at weight 0.4, trained on lineara.xyz 43fe7cf's maps. It found 64.7 % / 80.5 % of
signs, with precision 72.5 % / 81.1 %, 28.1 % / 41.8 % of whole words and 45.0 % / 56.4 % of numerals.

Against it the new default:
- finds 1.2 points fewer signs on photographs (p = 0.67) and 2.7 points more on drawings (p = 0.04);
- reads 10.6 points more whole words on drawings (p = 0.003).

All three retrained arms gain on drawings by similar amounts, so that gain comes from what they share, not from PR
#14's corrections (see the test below).

With the true sign boxes instead, the new default finds 70.6 % of signs on photos and 83.9 % on drawings (the previous
default 71.5 % and 82.0 %). Before v3 (v1 + v2, weight 0.2) the reader found 61.4 % / 80.3 % of signs.

For a single sign given its true box (no reading order), the classifiers of the new default score:

| Classifier | Photos, top-1 | Photos, top-5 | Drawings, top-1 | Drawings, top-5 |
|---|---|---|---|---|
| v1 | 60.5 % | 80.4 % | 80.3 % | 93.7 % |
| v2 | 64.1 % | 82.8 % | 84.1 % | 94.0 % |
| v3 | **70.0 %** | **87.1 %** | **84.7 %** | **95.6 %** |

The previous default's v3 scored 69.0 %, 84.5 %, 85.1 % and 95.3 %.

The choice of set was made on the validation boxes (`results/classifier_choice.json`), scored as the mean of photos and
drawings:
- v3 with the three windows: 72.0 %;
- v3 alone: 71.5 %;
- v2 + v3: 71.3 %;
- v1 + v3: 70.3 %.

The previous default's validation chose v1 + v3 (69.2 %, against 69.1 % for v3 alone). Both choices are near ties.

On one out-of-distribution museum photograph (KH 5, Wikimedia Commons, colour, oblique light), the v1 reader found 16
of 22 signs.

**Against the corrected corpus.** `rescore.py` scores the same readings against R710's current corpus, where every
adopted correction is applied. Eleven of the 24 held-out documents change, for example `KU-RO` → `KU-RO[` (HT 85a),
`SI` + `NE-TI` → `SI-[?]-NE-TI` (PK 1), since R728, PE 1's first word split in two and SY Za 2's
`JA-SU-MA-TU-OLIV 1` written as a word, a logogram and a divider, and since R730, TY 3a's `NE-KI` and `]KI` written
as the complex signs `NE+KI+[ ]` and `KI+[ ]`. A damaged word's legible signs still count as gold signs, but the
damaged word no longer counts as a word to be read exactly. A complex sign is not a syllabic word, so it counts as
neither: TY 3a loses three gold signs and the word NE-KI. R730's other changes to held-out documents (HT 28a, HT 85a,
HT 86a, ZA 15a) touch only logogram tokens, which the scorer does not count. For the default reader:
- photographs: numerals (41.5 %) do not move, and signs found stay at 63.5 % (324 of 510 gold signs, from 326 of
  513 on the baseline: TY 3a's three gold signs leave, and the reader's matches drop by two);
- drawings: SY Za 2 adds four gold signs (the JA-SU-MA-TU its fused token had hidden from the scorer) and loses its
  "numeral", and TY 3a loses three gold signs without changing the reader's matches, so signs go 83.1 % → 83.7 %
  (442 of 528) and numerals 55.8 % → 56.1 %;
- whole words move slightly: photographs 27.5 % → 27.2 %, drawings 52.4 % → 52.5 %.

The previous default's scores against the corrected corpus: on drawings signs 80.5 % → 80.9 % and numerals 56.4 % →
56.7 %; on photographs signs 64.7 % → 65.3 % (332 of 513 → 333 of 510); whole words 28.1 % → 28.5 % (photographs) and
41.8 % → 42.0 % (drawings). Rescoring against the baseline reproduces the stored scores exactly. R728, R729,
R730, R731, R732, R734, R735, R737, R738, R740, R741, R742, R743 and R746 rerun the scoring on the baseline, on the
layer before their step and on the corrected layer (the adoption reports from R730 on give all three readers' numbers).
Only R728's and R730's steps move a score.

Since R731 the current corpus writes restored signs at a restoration edge with edge brackets inside the token (IO Za
2's `JA-SA-SA-RA[-ME`, TL Za 1's `I-PI-]NA-MA`) and ZA 11a's damaged space between two read signs as `ME[-]TA₂`.
`scoring.gold_tokens` strips a leading `]` and a trailing `[` on each part of a token and reads `[-]` as a damaged
space, so these 12 tokens in 9 records keep the 57 gold signs they kept in their earlier `[?]` forms and count as
damaged words (stripping only the token's edges would have dropped all 57). On the baseline and on R730's layer the
scorer gives every document the same gold as before. None of the nine records is a held-out document, and rescoring the
stored held-out readings (v1+v3, v1+v2 and the default reader) on R731's layer gives exactly their scores on R730's
layer: R731's other changes to the gold (HT 24a's `KI+*559`, KH 85's `*304+CYP`, and the logograms with an adjunct in
KH 103, PE Ws and PE Wy 5) touch no held-out document either. R731's step H no longer brackets single logograms, which
changes no gold: the scorer's own sign test passes `OLE` or `GRA` with or without the bracket.

**What the numbers mean.** The reader reproduces the editors' identifications (lineara.xyz / GORILA) from the pictures.
Agreement with the corpus measures that. It is not evidence for any reading, and the reader cannot see what the
editors could not.

### Word breaks

The sign maps record which word each sign belongs to, so every pair of neighbouring syllabic signs on a line is labelled
"break" or "no break" (`build_boundaries.py`). PR #14's maps, which the default reader uses, give 4,763 pairs and 783
breaks; 43fe7cf's maps, which the previous default used, gave 4,702 and 762. The spacing rule alone (gap wider than
0.45 median sign widths) finds only 45 of the 121 held-out breaks (37 %; on 43fe7cf's maps 45 of 118, 38 %).

The word-break model (`train_boundary.py`) is a ResNet-18 that looks at the stretch from the centre of the left sign
to the centre of the right one, so it sees dividers as well as spacing, plus the gap width. `boundary_combo.py` chose,
on the validation pairs, to call a break when the spacing rule fires *or* the model's probability is at least 0.7. For
the previous default it chose the same rule with 0.75.

| Held-out pairs (866, 121 breaks) | Precision | Recall | F1 | F1 of the spacing rule |
|---|---|---|---|---|
| Photographs | 69.2 % | 60.0 % | 0.643 | 0.519 |
| Drawings | 78.5 % | 83.6 % | 0.810 | 0.552 |
| All | 74.4 % | 71.9 % | 0.731 | 0.536 |

The previous default (865 held-out pairs, 118 breaks) scored precision 70.2 %, 65.3 % and 67.2 % (photographs,
drawings, all), recall 56.9 %, 78.3 % and 67.8 %, and F1 0.629, 0.712 and 0.675 (spacing rule 0.532, 0.558 and
0.545).

End to end, with the v1 + v2 classifiers and the previous default's word-break model, whole words read correctly rise
from 32.9 % to 40.0 % on drawings and from 19.8 % to 21.0 % on photographs. Sign scores do not change.

### Detector v2 (with Linear B)

`train_detector.py 12 --with-lb` adds the 553 Linear B training images whose boxes are complete (3,288 images in all).
End-to-end figures here use the v1 + v2 classifiers.

| Held-out | Detection F1 v1 | Detection F1 v2 | Signs found, v1 → v2 | Whole words, v1 → v2 |
|---|---|---|---|---|
| Photographs | 0.814 | 0.815 | 61.4 % → 59.3 % | 21.0 % → 21.6 % |
| Drawings | 0.897 | 0.903 | 80.3 % → 81.6 % | 40.0 % → 42.9 % |

None of these differences is clear of noise. The reader therefore keeps detector v1 by default (`--det det_frcnn_v2.pt`
selects v2). That also keeps the linearb.xyz material, which has no stated licence, out of the default model.

### Why photographs lag

With the true boxes of the validation and test documents, v3 names 64 % of photographed signs and 84 % of drawn ones.
Four checks narrow down why:

- **Resolution is not the cause.** Photo accuracy is flat across box sizes: 63 %, 62 %, 70 % and 65 % by quartile.
- **The gap is in every frequency band.** It is largest for signs with 8-30 training examples: 40 % against 71 % on
  drawings. For the commonest signs it is 80 % against 92 %.
- **The same sign in both views.** There are 1,535 signs whose tablet has one photograph and one drawing with the same
  labels. The drawing alone is read right 317 times, the photograph alone 46 times. A contact sheet of 48 such pairs
  shows mostly signs that the photograph does not show legibly (worn clay, halftone plates, shadow). The drawing records
  what the editor saw on the object.
- **Some photo boxes sit on the wrong sign.** 8.4 % of photo errors name a neighbouring box's label, against 3.6 % by
  chance. On drawings it is 1.4 %. Almost all of it comes from two image maps whose boxes run one sign off: HT 123+124a
  and HT 117a (a held-out document). Without HT 117a, test photo accuracy moves by 0.3 points.

### Classifier v4: no gain

`train_classifier_v4.py` fine-tunes v3 for photographs:
- photographs drawn twice as often;
- photo-style augmentation (illumination field, gamma, low contrast, texture, noise);
- cross-view distillation: frozen v3 reads a sign's drawing, and the student must match that distribution when it reads
  the same sign's photograph (5,440 training pairs).

On the test documents with true boxes it scores 69.3 % on photographs and 85.4 % on drawings, against v3's 69.0 % and
85.1 %. On the 897 paired test signs, "drawing right, photograph wrong" goes from 154 to 147. Its ablation (`--no-kd`:
same schedule without distillation) never beat v3 on validation. v4 is therefore not adopted. With the same data the
photo gap does not close. It needs photographs the model has not seen, and many of the failures are signs that cannot
be read from the photograph.

### INSCRIBE 3D renders: no measurable gain (local experiment, INSCRIBE-derived)

INSCRIBE's 3D models (a local research copy; see "Data") include 45 tablets that lineara.xyz has image maps for:
- all 24 Khania tablets;
- 16 from Phaistos;
- two each from Haghia Triada and Mallia;
- one from Knossos.

**Registration.** `inscribe3d.py` turns each tablet face into a height field on a 0.1 mm grid. The face's GORILA
facsimile image map is then registered onto the incised grooves of the relief. For 12 faces the facsimile does not fit,
and SigLA's tracing is used instead. Two reviewers checked every overlay by eye, and an independent second review
agreed with every face decision. 57 faces were accepted, keeping 649 of their 660 boxes; the 11 dropped boxes lie on
breaks. Three faces were rejected: two narrow sides of MA 6, and PH 11.

The second review flagged three more boxes, all faithful to an upstream image map that is itself wrong:
- KH 88 "8" covers 3 of the numeral's 4 stroke columns;
- PH 2 "1" lies beside its stroke;
- MA 4a "50": the relief shows a sixth dot.

These three are dropped for future runs. The runs below still contain them (3 of 577 training signs).

**Renders.** `build_inscribe.py` renders each face under 12 lights: eight azimuths at 35° elevation, two at 20° and two
at 55°. Shading is Lambertian with cast shadows, times the scan's vertex colour where there is one. That gives 684
renders. Splits follow the tablet:
- KH 5 and PH 6 (held-out documents): 50 test signs;
- KH 18 and PH 25 (validation documents): 17 signs;
- the other 53 faces: 577 training signs.

**Training.** `train_classifier_v3r.py` trains v3's recipe with the renders as a fourth source. Each physical sign
counts once, however many lights it is rendered under. The class list comes from the other sources, so every run
shares it. The renders' source weight was chosen on validation from 1, 2 and 4; weight 4 won (69.8 % against 69.7 %
for weights 1 and 2). The run without renders scored higher on validation still (70.4 %).

| Classifier (true boxes, held-out documents) | Val | Photos, top-1 / top-5 | Drawings, top-1 / top-5 | Renders of KH 5 and PH 6, top-1 |
|---|---|---|---|---|
| v3 of the previous default reader (43fe7cf maps; index before the file-name fix) | | 69.0 / 84.5 % | 85.1 / 95.3 % | 75.8 % |
| v3r, no renders (fixed index) | 70.4 % | 69.2 / 84.9 % | 86.0 / 96.0 % | 71.8 % |
| v3r, renders at weight 1 | 69.7 % | 68.7 / 86.4 % | 85.9 / 95.1 % | 78.3 % |
| v3r, renders at weight 2 | 69.7 % | 67.9 / 84.5 % | 86.0 / 95.0 % | 76.5 % |
| v3r, renders at weight 4 (chosen) | 69.8 % | 68.3 / 84.8 % | 86.5 / 95.8 % | 81.5 % |

Compared sign by sign with the run without renders (`compare_v3r.py base r4`):
- photographs: 69 signs only it reads right, against 59 only the render model reads right (exact McNemar p = 0.43);
- drawings: 25 against 31 (p = 0.50).

The render column covers only 50 signs. `eval_renders_v3r.py` scores it:
- the previous default reader's v3, which never saw a render, reads 75.8 % of the held-out renders;
- relighting helps: it reads 86 % of those signs right under at least one light, and 80 % from the mean over all
  twelve.

The default adopted on 2026-10-12 has not been run on the renders.

**Cross-validated, all tablets.** The held-out documents include only one Khania and one Phaistos tablet. The question
therefore needs the per-tablet folds of the collation readers (`train_classifier_kfold_v3r.py`): five folds, run twice
on the same indexes, without renders (`kbase`) and with them (`kren`, weight 4). A fold's renders are left out with its
tablet, so no tablet is read with the help of its own relief. `compare_kfold_v3r.py` fixed the test in e0bd50f, before
the render arm ran. Differences are top-1 with renders minus without, with tablet-bootstrap 95 % intervals and
tablet-level sign-flip p values:

| Signs | n | Without → with | Difference | p |
|---|---|---|---|---|
| **Khania and Phaistos tablets (primary)** | 2,024 | 68.3 → 69.4 % | +1.1 (−0.2 to +2.6) | 0.14 |
| the same, photographs | 1,012 | 61.5 → 63.6 % | +2.2 (+0.3 to +4.3) | 0.031 |
| the same, drawings | 1,012 | 75.1 → 75.1 % | 0.0 (−1.4 to +1.6) | 1.0 |
| Khania photographs | 739 | 65.0 → 67.5 % | +2.6 (+0.5 to +4.8) | 0.021 |
| Phaistos tablets | 549 | 60.5 → 60.8 % | +0.4 (−2.9 to +4.4) | 0.92 |
| every other site (no harm) | 13,238 | 72.4 → 72.5 % | +0.1 (−0.4 to +0.6) | 0.74 |

The registered primary test is not significant. The photo rows are secondary and uncorrected for the number of rows,
so the gain on Khania photographs (+2.6 points) is a lead, not a result. Nothing gets worse elsewhere.

**What it means.** At this size (577 physical signs, 49 Khania and Phaistos faces), relit renders do not measurably
improve reading photographs or drawings. They may help Khania photographs a little; confirming that needs more objects.
Two things would add them:
- INSCRIBE's seven inscribed bars (about 60 signs), whose faces need per-face frames;
- HT 114, a held-out tablet, which would add render test signs.

The more useful finding may be the other way round. The previous default reader's v3 already reads relit renders of
tablets it never saw at about the rate it reads photographs, and better when it can choose the light. The 3D models
could therefore serve as a third witness beside photograph and drawing when checking transcriptions.

The renders, their index and every model trained on them stay in the local work directory. Only this code and these
statistics are committed. The default reader does not use them.

### Corrected image maps from lineara.xyz PR #14: no measurable change

The reader's lineara.xyz data were extracted at lineara.xyz 43fe7cf (2026-08-03). Upstream master 9c81beb adds the map
fixes of PR #13 (ZA 5b, HT 117a, PK Za 12, HT 42+59: five images). PR #14 (draft) corrects more maps. It also
replaces pictures that show another nodule (HT Wa 1002-1005, KH Wa 1017, 1018 and 1020) or cut through a sign (the
PH 3a facsimile). `compare_kfold_pr14.py` registers a test of whether training on PR #14's maps changes held-out
accuracy. It was committed in 3cae0d7, before either arm was trained.

**Arms.** `build_pr14.py` builds both datasets into `<WORK>/pr14` and pins every input by SHA-256:
- a: the maps and pictures of 9c81beb;
- b: PR #14's maps and the 12 pictures it replaces (ten of them carry sign boxes).

Everything else is shared:
- the splits;
- the five folds of the kbase and kren runs (the tablets are the same, so the folds are identical);
- one class list: kbase's 213 classes, plus '—' and '*561';
- the recipe of `train_classifier_kfold_pr14.py`, which is kbase's code: 12 + 8 epochs, seeds 7140 + fold, no model
  selection.

A third run, a2, repeats arm a with other seeds as a noise control.

**What differs.** 127 of the 3,065 images change. Arm a has 15,581 classifier crops and arm b 15,590; 271 and 280
of them have no identical crop in the other arm (list: `<WORK>/pr14/crop_diff.tsv`).

| Kind of change | Count | In the held-out documents |
|---|---|---|
| label, same box | 174 (81 ruling lines, '10' → '—') | 17 |
| box moved, same label | 16 | 7 |
| box and label | 20 | 0 |
| picture replaced | 28 | 0 |
| box removed | 33 | 4 |
| box added | 42 | 4 |

The ruling lines shape the design. Arm a has no example of '—' (89 crops in arm b) or enough of '*561' (6), so on
the corrected labels it is wrong on those crops by construction. On the old labels, arm a is favoured the same way on
16 crops.

**Test.** Each fold's model reads its held-out tablets twice, with identical crops in every run:
- with PR #14's boxes and labels (the corrected set);
- with 9c81beb's (the old set).

The primary is top-1 on the 15,310 crops that are identical in both arms (same picture, box and label), photographs
and drawings pooled. It is tested with the tablet-level sign-flip test of `compare_kfold_v3r.py`. Neither arm is
right on these crops by construction, so the test asks whether the corrections change what the reader gets right
beyond the crops they touch. A significant difference counts only if the noise control on the same crops is not
significant and is smaller. The verdict is then GAIN or HARM. All crops of the corrected set, the changed crops and the
vocabulary crops are reported but not decided. A draft that took all corrected crops as the primary was set aside
before any arm was trained, because the vocabulary crops alone would win it for arm b. The full registration, with
every secondary group, is the docstring of `compare_kfold_pr14.py`.

**Results.** The verdict is NO_MEASURABLE_CHANGE. Accuracy is top-1, arm a → arm b. Differences are b − a in points,
with tablet-bootstrap 95 % intervals and tablet-level sign-flip p values:

| Crops (corrected labels unless marked) | n | a → b | Difference | p |
|---|---|---|---|---|
| **identical in both arms (primary)** | 15,310 | 72.7 → 72.6 % | −0.10 (−0.58 to +0.40) | 0.72 |
| the same, noise control (a → a2) | 15,310 | 72.7 → 72.7 % | +0.01 (−0.48 to +0.48) | 1.0 |
| every crop | 15,590 | 72.2 → 72.6 % | +0.41 (−0.10 to +0.94) | 0.14 |
| the same, photographs | 7,692 | 63.7 → 64.1 % | +0.40 (−0.39 to +1.21) | 0.33 |
| the same, drawings | 7,898 | 80.4 → 80.9 % | +0.42 (−0.17 to +1.02) | 0.18 |
| changed crops | 280 | 40.0 → 68.2 % | +28.2 (+16.4 to +44.1) | < 0.0001 |
| of them, '—' and '*561' (arm a cannot be right) | 95 | 0.0 → 85.3 % | +85.3 (+70.9 to +96.0) | < 0.0001 |
| of them, the others | 185 | 60.5 → 59.5 % | −1.1 (−5.5 to +2.9) | 0.80 |
| held-out documents | 2,230 | 78.7 → 79.5 % | +0.81 (−1.10 to +3.06) | 0.54 |
| old labels, every crop | 15,581 | 72.2 → 71.7 % | −0.55 (−1.08 to −0.02) | 0.045 |
| old labels, changed crops | 271 | 43.5 → 17.3 % | −26.2 (−42.1 to −14.7) | < 0.0001 |

On the crops that are the same in both arms, the reader trained on PR #14's maps is right on 15 fewer. That is
within the half point the registration expected, and two runs on the same data differ as much: arm a and arm b
disagree on 1,271 of these crops, arm a and a2 on 1,295. The draft primary that was set aside before training (every
crop of the corrected set) would have given the same verdict (+0.41 points, p = 0.14).

The one clear effect is on the ruling lines (`describe_pr14.py`, written after the test). 9c81beb stores 82 of them
as the numeral 10. Arm b reads 75 of those 82 as '—'; arm a reads 74 of them as 10, as its maps taught it. That is
most of the changed crops on both label sets, and most of the old-label row: of the 86 crops arm b loses there, 73 are
ruling lines it no longer calls 10. The new class costs the tens nothing:
- arm b calls only 7 crops '—' that are something else, one of them a ten;
- it reads the 333 unchanged tens as well as arm a (305 against 303).
On the other changed crops neither arm is better. Neither arm reads any of the six '*561' crops. They all lie on HT 24a
(as do SigLA's three), so the fold that reads them trains on none.

Sites (rows not corrected for the 16 sites):
- **HT** (Haghia Triada tablets), a registered row, shows the only nominal difference: +0.90 points, p = 0.019. Of
  the 65 crops arm b gains there, 40 are ruling lines. On its unchanged crops the difference is +0.36 points
  (p = 0.36), less than the noise control's +0.49 there.
- **PH** (Phaistos), broken down the same way after the run: its 521 unchanged crops come out 19 lower for arm b
  (−3.6 points, p = 0.023; 16 of the 19 on photographs). The noise control there is 8 lower (p = 0.41). With 16
  sites, about one such value is expected by chance, so it is a lead, not a result.

**What it means.** Training on PR #14's corrected maps does not measurably change what the classifier reads right on
the signs the corrections leave alone: no gain and no harm beyond about half a point. Its measurable effect is that
ruling lines become a class of their own instead of tens, at no cost to the tens. The full reader adds numeral
strokes up, so a ruling line read as 10 adds 10 to a total; that end-to-end effect was not measured here (the next
section measures it). As registered, none of this bears on whether PR #14's readings are right. The default
reader then still used the 43fe7cf maps; since the next section's test it uses PR #14's. The three runs took 45-46
minutes each.

### Default reader retrained on PR #14's maps: adopted

The k-fold test above covers one classifier given the true boxes. The default reader also has a detector, a
classifier set and a sequence-model weight chosen on validation, and word breaks, and it adds up numeral strokes. A
ruling line read as 10 can add 10 to a total or stand as a numeral of its own. A '—' ends a numeral, and the scorer
ignores it. `compare_default_pr14.py` registers a test of whether the whole reader, retrained on PR #14's maps,
becomes the default. It was committed (d9e8ccb, with a docstring fix in 4240685) before any arm was trained, and the
run's driver refuses to start or resume unless `tools/signreader` is committed and unchanged since its first start.

**Arms.** `build_default_pr14.py` prepares one work directory per arm from the `<WORK>/pr14` build. It trains nothing:
- a: the maps and pictures of 9c81beb;
- b: PR #14's maps and the pictures it replaces;
- a2: arm a again with `LINA_SEED_OFFSET=100`, so every trainer's seed 709 becomes 809. This is the noise control: it
  shows how far two runs on the same data differ end to end.

Every input is pinned by SHA-256, down to a digest of all the pictures each index references and the baseline corpus.
Arms a and b share seed 709 and the order of their training images. In the k-fold comparison, which did the same, a and
b disagreed on 1,271 unchanged crops and a and a2 on 1,295, so the shared seed keeps b barely closer to a. To the extent
that it does, b − a varies less than a2 − a, and condition 3 below leans towards ADOPT.

**Shared.**
- the SigLA and Linear B indexes;
- the splits: the 24 held-out documents are test in both arms;
- the default recipe, with the epochs the previous default's models (v1 + v3, 43fe7cf maps) record:
  `train_detector.py 12`, `train_classifier.py 30`, `train_classifier_v2.py 18 12`, `train_classifier_v3.py 15 10`,
  `select_classifiers.py`, the word-break steps (`train_boundary.py 25`) and `reader.py eval`. The test refuses an arm
  whose results record other epochs, or whose v2 and v3 record other training-crop counts than its indexes hold (both
  skip unreadable pictures silently).

**Evaluation.** `compare_default_pr14.py` scores each arm's stored readings again, document by document, with
`scoring.py`:
- photographs (22 documents) and drawings (23) are separate views;
- the document is the unit of the test. The p value is exact: it swaps each document's pair of scores or not, which
  for signs found is the sign-flip test on the per-document differences in matched signs. That p is the test. The
  95 % document-bootstrap interval is descriptive: with few documents differing it can exclude zero where the exact p
  cannot go below 2 / 2^m (0.25 for three documents).

`eval_rulings_pr14.py` records what each arm reads at every ruling line, with the true boxes and with the detector's.
IoU does not work for these long, thin boxes: the previous default's detector boxes 8 of the 12 scored ruling lines,
reads all 8 as 10, and only 2 of them reach IoU 0.5. So a detection matches a ruling line when its vertical span
contains the line's centre, it is at least 3 times as wide as high, and it spans at least 25 % of the line's width.
On the previous default's detections this matches those 8 and both ZA 15b lines, and none of the 49 sign boxes that
cross a line's centre. The script also:
- records every '—' read elsewhere, and whether it splits a total ('90', '—', '7' instead of 97);
- writes each arm's readings again with every numeral read at a ruling line relabelled '—', so that the numeral
  scores can be compared without the ruling lines;
- reads arm b's corrected boxes of the held-out images with every arm, so that the true-box scores use the same boxes;
- reads the 45 images with one fixed configuration for every arm (v1 + v3, weight 0.4), because each arm chooses its
  classifier set and weight on its own validation split and both choices are near ties;
- reads the other faces of the held-out tablets (186 gold signs and 70 numerals per view), among them TY 3b, the only
  held-out face where a ruling line read as 10 would join a numeral.

**Decision rule.** The configuration is the headline one: the detector's boxes, each arm's own classifier set and
sequence-model weight chosen on its validation split, and word breaks, scored against the frozen corpus. The primary
is signs found, on photographs and on drawings. Every arm has the same gold signs, so the rule counts whole signs. A
harm counts on a view when all of these hold there:
1. arm b finds fewer signs than arm a;
2. the two-sided document-level p is below 0.05;
3. b's loss is larger in size than the noise control's difference, |b − a| > |a2 − a| in matched signs (a tie is not
   a harm).

If no harm counts on either view, the verdict is ADOPT: the reader trained on PR #14's maps becomes the default.
Otherwise it is KEEP. Until a2 has run, a difference that meets 1 and 2 gives PENDING_NOISE_CONTROL. No gain has to be
shown, since the maps are corrections. Losses in precision or whole words do not block ADOPT, and neither does arm b
scoring below the previous default. Unlike the k-fold rule, a harm counts even if the noise control is itself
significant, since ADOPT is what the rule returns when nothing is shown. Such a KEEP is labelled "noise control
significant". The verdict is CHECKS_FAILED if:
- the arms' held-out documents or gold signs differ;
- recomputed scores do not reproduce `reader.py eval`'s;
- the baseline corpus is not the pinned one;
- the decisive code is not the registered code.

**Positive control.** ADOPT means only that no harm was detected, and the test is weak. On stored runs, the reader's
own headline change (v1 + v2 → v1 + v3) gained 3.3 points of signs on photographs with p = 0.10. After the runs, harms
of 1-10 points are therefore planted in a copy of arm a, with a2 − a's per-document differences (random signs) as
noise, and the rule is applied to 2,000 draws per harm. The output gives the smallest harm counted in at least 80 % of
the draws. With two stored runs that differ only in the detector standing in for a and a2, that is 6 points on
photographs and 5 on drawings (photographs: 6, 17, 31, 50, 69 and 82 % at 1-6 points; drawings: 10, 28, 54, 76 and
92 % at 1-5 points).

**Reported but not decided** (not corrected for their number; a nominal p < 0.05 is a lead):
- the numeral question: numeral recall and precision, b against a and a2 against a; what each arm reads at the
  ruling lines; the same numeral scores with the ruling lines relabelled '—'; and the '—' read elsewhere. The ruling
  lines lie on three documents per view, so no p value below 0.25 is possible there, and stored runs that differ in
  the detector alone differ by about 4 points in numeral precision. These rows describe; they cannot resolve the
  effect;
- sign precision and whole words;
- signs found with the common true boxes, with the fixed configuration, and on the other held-out faces;
- the same readings scored against R710's current corpus;
- arms a, b and a2 against the previous default (v1 + v3, 43fe7cf maps).

**Expectation, stated before any run** (`compare_default_pr14.py --expectation` reproduces the counts and the power):
- PR #14's map has 12 ruling lines on the 45 held-out images that `reader.py eval` reads: HT 117a (one on the
  photograph, one on the drawing), HT 86a (one and one) and TY 3a (four and four). 9c81beb has 11 of them as boxes
  labelled 10; the fourth on the TY 3a photograph has no box. Seven more lie on other faces of held-out tablets (HT 9b,
  TY 3b, ZA 15b), which `reader.py eval` does not read.
- Arm a should read most of the ruling lines it finds as 10 and arm b most as '—', as in the k-fold runs (74 and 75
  of 82).
- With the true boxes, none of the 12 has a numeral next to it in its line. A ruling line read as 10 should therefore
  stand as a numeral of its own, which costs numeral precision rather than recall.
- If every true box were read as its map label, arm a's labels would give 5 more numerals than arm b's on
  photographs (177 against 172) and 6 more on drawings (181 against 175): numeral precision 2.7 and 3.6 points lower.
  Through the ruling lines, numeral recall should move by about one numeral at most per ruling line read differently;
  a '—' read on a numeral stroke elsewhere would also move it.
- Signs found should not change beyond the noise control.

**Claim ceiling.** The test measures agreement with the corpus transliteration on 24 documents, for the whole reader.
ADOPT does not exclude harms smaller than the positive control's 80 % size (expected from the stored runs: 6 points
on photographs, 5 on drawings). There is one run per arm plus one noise control, so differences no larger than the
noise control's are not resolved. It says nothing about whether PR #14's readings are right.

**Results** (run 2026-10-12 on 4240685, about 52 minutes per arm; `compare_default_pr14.py --root ARMS --main MAIN`):

Each arm chose its own configuration on its own validation split:
- arm a: v3 with the three windows, sequence-model weight 0.2;
- arm b: v3 with the three windows, weight 0.4;
- a2: v2 + v3 with the three windows, weight 0.2.

Every check passed:
- the held-out documents and gold;
- the stored scores reproduced;
- the baseline corpus pin;
- the exact p equal to the sign-flip p;
- the decisive files equal to the registered tree.

| Signs found | Arm a | Arm b | b − a (95 % interval) | Exact p | a2 − a (p) | Harm counts |
|---|---|---|---|---|---|---|
| Photographs (513 gold) | 65.3 % | 63.5 % | −9 signs, −1.75 points (−4.3 to +0.6) | 0.27 | +7 signs, +1.4 points (0.42) | no |
| Drawings (527 gold) | 82.7 % | 83.1 % | +2 signs, +0.38 points (−2.0 to +2.8) | 0.88 | +8 signs, +1.5 points (0.28) | no |

**Verdict: ADOPT.** No harm counts, because the document-level p is far above 0.05 on both views. On photographs arm
b's loss is larger than the noise control's difference (condition 3 holds) but not significant. As registered, arm
b's models are now the default reader (the headline at the top).

**Positive control.** A2 − a's per-document differences serve as the noise. Planted harms count in at least 80 % of
draws only from 6 points on photographs (84 %) and from 5 points on drawings (82 %). At 2 points they count in 18 % and
24 % of draws. The ADOPT therefore does not exclude a loss of up to about 5 points on photographs or 4 on drawings; the
observed −1.75 points lies well inside that range.

**Ruling lines** (`eval_rulings_pr14.py`):
- With the true boxes, arm a reads all 19 ruling lines on the held-out tablets as 10, and so does a2. Arm b reads all
  19 as '—'.
- With the detector's boxes and the thin-box match, of the 12 scored lines:
  - arm a finds 8 and reads all 8 as 10. On TY 3a two of them come out of the detector in two or three pieces, which
    the reader adds up to 20.
  - arm b finds 7 and reads all 7 as '—'.
  - a2 finds 5, all read as 10.
  - Only 3 (arm a) and 2 (arm b) of the 12 lines have a detection with IoU 0.5 or more.
- Arm b read '—' once anywhere else: a detection on TY 3b, beside NE, that matches no true box. It never read '—'
  between or beside numerals.

**Numerals.**
- On every scored face a ruling line read as 10 stands as a numeral of its own. A total changes in one place only: on
  the TY 3b drawing (not scored), where arms a and a2 read 1 as 11 with the true boxes.
- Relabelling the numerals arm a reads at ruling lines as '—' removes 4 of its 118 predicted numerals on photographs
  and 5 of 139 on drawings (true boxes: 6 of 174 and 6 of 183). Its numeral precision rises by 0.3 and 1.8 points
  (true boxes 2.4 and 2.7). With the detector's boxes, recall loses numerals that matched only by coincidence (2 of
  70 matched on photographs, 1 of 97 on drawings). With the true boxes it does not move.
- Between the whole readers, numeral recall differs by +0.6 and −0.6 points (p = 1.0). Numeral precision differs by
  −2.5 and −0.2 points with the detector's boxes (p = 0.47, 0.98) and by +3.0 and +1.9 with the common true boxes
  (p = 0.42, 0.36). A2 − a moves numeral recall on photographs by +4.1 points, so these differences are noise-sized.
  The registered expectation (precision up a few points for arm b) holds with the true boxes only.

**Secondary rows** (not corrected; nominal p < 0.05 is a lead):
- one row reaches it: with the fixed configuration (v1 + v3, weight 0.4), arm b's sign precision on drawings is 3.2
  points lower (p = 0.003). A2 − a moves the same row by −2.2 points (p = 0.18).
- signs found with the fixed configuration: +1.6 points on photographs (p = 0.31) and −1.7 on drawings (p = 0.18);
- with the common true boxes: −1.0 (p = 0.59) and −1.7 (p = 0.17);
- on the 13 other held-out faces: 0.0 and 0.0;
- against R710's current corpus, the differences are the same as against the baseline.

**Against the previous default** (context): all three retrained arms beat it on drawings:
- signs found: +2.3, +2.7 and +3.8 points (arms a, b, a2; p = 0.064, 0.038, 0.004);
- whole words: +10.6, +10.6 and +8.8 points (p = 0.008, 0.003, 0.03).

On photographs the arms differ from it by +0.6, −1.2 and +2.0 points (p ≥ 0.57). The drawing gain shows in all three
arms, so it comes from what they share: upstream's map fixes since 43fe7cf, the 27 pictures build_dataset.py used to
skip, and a fresh training run. It does not come from PR #14.

**What it means.** Retraining the whole reader on PR #14's maps costs no measurable signs: −1.75 points on photographs
(p = 0.27) and +0.4 on drawings, within a retrain's own variation (+1.4 and +1.5 points). Losses of up to about 5
points on photographs are not excluded. The one clear effect is on the ruling lines. The reader now reads them as '—'
and no longer as the numeral 10; in arm a they added 4 to 6 spurious numerals per view and, on TY 3b, one wrong
total. As registered, nothing here bears on whether PR #14's readings are right.

## Collation: cross-validated readers

A reader can check a transcription, or an image map, only on images it did not train on.
`train_classifier_kfold.py 12 8` trains five v3-recipe classifiers. Each leaves out one fifth of the 1,448 lineara.xyz
tablets (all images and faces of a tablet together, and the SigLA drawings of those tablets too), and each reads only
the tablets it left out. The five runs take 52 minutes. Held-out top-1 per fold is 59-66 % on photographs and 78-81 %
on drawings. Every one of the 15,346 lineara.xyz sign boxes thus has a reading from a model that never saw its tablet.
`collation_kfold.py` runs two checks on these readings, each with a positive control:

- **Misregistered image maps.** It asks whether the readings fit the labels shifted by one box better than the labels as
  given: the best run of four boxes, for offsets -1 and +1. Control: in clean images a run of 6-12 labels is shifted by
  one, and 92-99 % of these shifts are caught, depending on the threshold. Thirteen images score 8 or more. The top ones
  checked by eye are real:
  - HT 123+124a, photograph;
  - HT 117a, photograph;
  - ZA 5b, photograph (the map puts line 2's last sign KA at the start of line 3, and every later box sits one sign off);
  - PK Za 12, drawing (the first box sits on a damaged patch).
  The list is `results/kfold/misregistration.tsv`.
- **Transcription errors.** A wrong transcribed label is wrong in every image of a tablet, while a reader error usually
  shows in one image only.
  - Single-view flags are useless: 200-350 false flags per 1,000 signs.
  - Flagging a pair only when the photograph and the drawing both prefer the same other sign catches about 65 % of
    planted errors, with 16-38 false flags per 1,000 signs. That is an upper bound, since the "clean" labels may hold
    real errors.

  There are 217 such flags at a log-probability margin of 1. Most are things the reader cannot judge:
  - rare signs (56);
  - fraction signs that share a shape with syllabograms, which only context tells apart (39: RI / ⅕, E / ¼, ≈⅙ / PA);
  - ligatures (20).

  The syllabogram swaps and numeral counts (80 at margin 1.5) are the list for a human.

**What checking the flags found (R715).** The flags led to two whole-corpus checks and to these findings, each
checked against GORILA or against Younger's transcription:
- **Text errors.** One flag (the last numeral of HT 36) led to GORILA's erasure brackets. From there, a scan of every
  erasure in Younger's transcriptions and a check of every numeral against its own glyphs found errors in the
  lineara.xyz text:
  - seven records (eight erasures) where erased text is kept as live text, three of them by merging an erased numeral
    into a live one:
    HT 36 64 for ⟦20⟧ 44, HT 34 KI-RO 37 for 30 ⟦7⟧, HT 46b 6 for 2 ⟦4⟧;
  - five misread numerals, three of them totals (HT 127b KU-RO 291 for 292, HT 67 KU-RO 402 for 420, HT 131b
    PO-TO-KU-RO 451 for 452; also HT 107 and TY 2).
  R716 applied them to the current corpus; KU-RO closure there falls from 64 % to 60 %. A sample of nine more
  numeral flags checked against GORILA (R717) found the corpus right every time: outside erasures, the numeral flags
  are the reader's own miscounts.
- **Image data errors.** The strongest syllabogram flags were errors in lineara.xyz's image data, not its text:
  - a box labelled TE where the text (and the sign) has TU (HT 42+59);
  - a picture of another nodule filed under HT Wa 1005.

## Scribal hands (R720, R721)

`scribe_hands.py` asks whether SigLA's sign drawings carry the hand that wrote them. It crops every identified sign
of the SigLA documents (numerals, fractions and UNIDENTIFIED dropped) and embeds each two ways. The first is VGG19
(ImageNet) block-4 features with each sign's mean removed. The second is the binarised silhouette. Two documents are
compared only on the sign classes both contain.
- The default run takes the documents with at least 15 identified signs and writes
  `reports/r720/scribe_doc_similarity.json`.
- `--r721` takes those with at least 8 and writes `reports/r721/scribe_doc_similarity_min8.json`.

Only these document-by-document numbers are written; the drawings (CC BY-NC-SA 4.0) and the per-sign features
(`data/intake/local/`) stay local. The statistics are the standard-library rounds `analysis/r720_scribe_hands.py` and
`analysis/r721_scribe_hands_confirmation.py`.

## Benchmark against BOTHROS

BOTHROS (github.com/jmacdonald263/bothros: YOLO11s detector + ConvNeXt-Tiny classifier, weights CC BY-NC-SA) reports a
Linear A "classifier oracle" of 79.3 % top-1. That is: the classifier is given the true box of each of 87 signs on 52
held-out tablets and must name the sign. BOTHROS ships those boxes.

We reproduced the 79.3 % with its benchmark weights and its own harness (2026-09-24). All 52 photographs are
byte-identical to lineara.xyz files. For the comparison our classifiers were retrained without those 52 tablets
(`make_bench_work.py`). `benchmark_bothros.py` scores both models sign by sign. The oracle reads single boxes, so the
sequence model and the word breaks play no part.

The benchmark was first run with the previous default's recipe (v1 + v3, 43fe7cf maps). On 2026-10-21 it was rerun for
the 2026-10-12 default with the same protocol:
- The work directory holds copies of arm b's indexes (PR #14's maps; arm b's directory was only read), with the same
  52 tablets moved out of training and validation: 97 lineara.xyz images (48 photographs, 49 drawings) and 50 SigLA
  drawings, but no Linear B images. These are the images moved in 2026-09; no image filed under those tablets is left
  in training or validation. Three of the 52 photographs are also filed under other tablets, and those copies stayed in
  training, in 2026-09 as now (the same photograph, cropped differently): HT Wa 1005's photograph is
  HTWa1018-Inscription and shows HT Wa 1018 (R715; GORILA II 68), KH Wc 2034's is KHWc2035-Inscription and shows
  KH Wc 2035 (GORILA III 127), and KH Wc 2110's own photograph is also filed as KHWc2109-Inscription (GORILA III 145).
  The SigLA and Linear B indexes are byte-identical to 2026-09's. The lineara.xyz training set has 242
  more crops than in 2026-09 (11,888 against 11,646): 233 from the images saved under escaped names and 9 net from
  PR #14's maps.
- v1 and v3 were retrained there with arm b's recipe: the code arm b was trained with, the same epochs and the same
  seeds. The classifier choice is arm b's, made on its validation split: v3 with three windows (margins 0.06, 0.12,
  0.20).
- BOTHROS's side is its per-item records of 2026-09. Its `la_oracle.json` is unchanged (clone 6bcaae4): the same 87
  boxes, and the SHA-256 prefix recorded in those records.
- The photographs were staged again from lineara.xyz 43fe7cf. For HT Wa 1005, arm b reads PR #14's replacement picture.
  The benchmark crops the upstream picture, the one BOTHROS boxed (HT Wa 1018's photograph, see below).
- Control: the 2026-09 classifiers read the restaged photographs with today's code. On all 87 boxes they give exactly
  their 2026-09 readings.

| Signs | n | BOTHROS | ours: the default since 2026-10-12 (v3, three windows) | ours v1 + v3 (the previous default, 2026-09) | ours v3 (2026-09) | ours v1 + v2 (before v3) |
|---|---|---|---|---|---|---|
| all boxes (BOTHROS's protocol) | 87 | 79.3 % | 47.1 % | 44.8 % | 41.4 % | 39.1 % |
| box confirmed by lineara.xyz, same label in both annotations, a sign we can name, photograph not found in our training data | 54 | 83.3 % | 70.4 % | 66.7 % | 61.1 % | 57.4 % |
| the same signs, right answer among the top 5 | 54 | 87.0 % | 87.0 % | 87.0 % | 88.9 % | 85.2 % |
| boxes that frame no sign (PSZa2) | 16 | 75.0 % | 0 % | 0 % | 0 % | 0 % |

Without the four boxes on the three photographs also filed under other tablets, the first row has 83 boxes: BOTHROS
78.3 %, the default 47.0 %.

Retrained in 2026-10 in the same way, two more configurations score:
- v1 + v3 with one window (the previous default's set and the PR #14 test's fixed configuration): 46.0 %, 68.5 %,
  87.0 % and 0 % on these rows;
- v3 with one window: 47.1 %, 70.4 %, 87.0 % and 0 %.

The three windows change 8 of the 87 first choices. One of them becomes right and one becomes wrong.

**Where the like-for-like comparison stands.** On confirmed boxes BOTHROS still names more signs first time than our
reader: 83.3 % (95 % Wilson interval 71.3-91.0 %) against 70.4 % (57.2-80.9 %).

Sign by sign, with exact McNemar p:

| Our reader | BOTHROS alone right | Ours alone right | p |
|---|---|---|---|
| the default | 9 | 2 | 0.065 |
| the previous default | 12 | 3 | 0.035 |
| v1 + v2 | 16 | 2 | 0.0013 |
| v1 + v3, retrained in 2026-10 | 10 | 2 | 0.039 |

With 54 signs the default's gap is not significant at the 0.05 level. Among the top 5 the two are level (4 against 4,
p = 1).

Of these 54 signs, the default names 5 that the previous default missed and misses 3 that it named (p = 0.73). The gain
is within noise. The default's set was chosen on our validation split, not on this benchmark; that split holds 12 images
of six of the 52 tablets (14 boxes, 7 of them benchmark boxes), as the main work directory's did in 2026-09. v3 with one
window scores the same totals here.

**Strata.** A box counts as confirmed when it coincides with a box of lineara.xyz's 43fe7cf map of the same photograph
(`--strata-index`; upstream master 9c81beb gives the same strata), as in 2026-09. Counted as in 2026-09, with the four
boxes on the three shared photographs, the set has 58 signs: BOTHROS 84.5 %, the default 69.0 % (11 against 2,
p = 0.022), the previous default 65.5 % (14 against 3, p = 0.013). On those four boxes every reader of ours gives the
training copy's label (SI and KA from HT Wa 1018, O from KH Wc 2035, *86+*188 from KH Wc 2109): two count as wrong, two
as right. PR #14 replaces the HT Wa 1005 photograph; against its maps those two boxes are unconfirmed (56 signs), and
the other two shared photographs remain.

**The benchmark is not clean.**
- All 16 PSZa2 boxes lie on blank stone or on the paper background, checked at full resolution. The inscription runs
  down the right edge and across the lower fragment; lineara.xyz boxes only the drawing of PSZa2, not this photograph.
- BOTHROS's benchmark weights still name 12 of these 16 blank patches correctly, with median confidence 0.79. Pixels
  without a sign cannot carry that information, so these crops were in its training data despite the held-out claim.
- Whether other held-out tablets leaked cannot be settled from outside. The checkpoint's own validation accuracy
  (0.593, on crops of its training tablets) is lower than its held-out 0.793. That fits leakage, but it also fits an
  easy held-out set: mostly one-sign roundels and frequent signs.
- Three photographs are also lineara.xyz images of other tablets on which our classifiers were trained (see above);
  their four boxes are left out of the like-for-like set. BOTHROS gives the held-out tablet's label on all four. On
  the two where lineara.xyz's map of the same photograph under the other number differs, it gives DA (confidence 0.95)
  where that map has SI, and O (0.65) where it has *86+*188. The first photograph shows HT Wa 1018 (GORILA II 68), so
  BOTHROS names DA, the label of lineara.xyz's HT Wa 1005 map, on the sign HT Wa 1018's map labels SI, as it names
  PSZa2's blank patches; on one box this is not counted as a shown leak. The second is KH Wc 2110's own photograph
  (GORILA III 145): O is right, and the training copy's *86+*188 is wrong.
- A screen of all lineara.xyz pictures (2026-10-23: local features over every series, verified by alignment and by
  eye) found no other benchmark photograph among our training images. It would miss mirrored copies. The same screen
  found misfiled pictures in other lineara.xyz records (to be sent upstream); none of them is among the 24 held-out
  documents of our own test split.
- One box (HTWa1298) has zero size; both harnesses skip it.
- 7 of the 69 boxes that coincide with lineara.xyz boxes are labelled differently in the two annotations:
  - RA / RA2 (HTWa1008, HTWa1011);
  - PA / PA3 and PU / PU2 (MILZb2);
  - three *409 / *411 against *409-VS / *411-VS.

  Our models follow lineara.xyz, so their "RA2" on HTWa1008 and HTWa1011 is lineara.xyz's reading of those signs.

**Known weaknesses:**
- On photographs, numerals and small strokes are often missed. The default's first choice for a sign is still wrong
  more often than BOTHROS's when the right one is among the top 5 (see the benchmark, rerun for the 2026-10-12
  default).
- The detector costs about 7 points of signs found on photographs (63.5 % with its boxes, 70.6 % with the true
  boxes). A detector at higher resolution is the next lever; training one here is CPU-bound on the loader.
- Training images are mostly scans of printed plates, so accuracy on museum photos is lower.
- Many photographed signs cannot be read from the photograph at all (see "Why photographs lag"); on those the drawing,
  i.e. the editor's reading of the object, is the only witness.
- A few lineara.xyz image maps put their boxes one sign off (`results/kfold/misregistration.tsv`, from readers trained
  on the 43fe7cf maps). Of the 13 maps that score 8 or more there, upstream PR #13 corrects three (PK Za 12, HT 117a,
  ZA 5b) and PR #14 changes nine others, HT 123+124a among them. The default reader trains on PR #14's maps, which
  include both; see "Corrected image maps from lineara.xyz PR #14".
- Rare signs fall into a RARE class.
- Labels inherit lineara.xyz conventions: '*904' is A319, and '*560' is A559. Since PR #14's maps, ruling lines are a
  class of their own ('—'), which the scorer ignores.
- Word breaks on photographs are still often missed: the default finds 36 of the 60 held-out breaks (60 %; the
  previous default 56.9 %).

## Data (nothing here is committed: images, drawings and weights stay local)

| Source | Use | Licence / status |
|---|---|---|
| lineara.xyz `items_image_map.js`: ~15,600 sign boxes with labels on 3,065 photos and drawings (before the escaped-name fix of 2026-10-04: 15,346 boxes on 3,038) | main training and test data | the data file's author disclaims copyright; the images are GORILA plates (© École française d'Athènes), local research copies |
| SigLA (sigla.phis.me): 5,033 labelled sign boxes on 787 tracings | extra Linear A training data | CC BY-NC-SA 4.0: non-commercial; models trained with it are non-commercial too |
| linearb.xyz (github.com/mwenge/LinearBExplorer): 16,318 Linear B sign boxes; 13,211 labelled by transcription order (checked visually on 15 images) | Linear B pretraining (classifier v2, detector v2) | no licence stated: local research copy only |
| Wikimedia Commons museum photos | out-of-distribution checks | per-file free licences (see the catalogue manifest) |
| BOTHROS `eval/heldout/la_oracle.json` and benchmark weights | benchmark only | CC BY-NC-SA 4.0; not redistributed |
| EFA photothèque (Archimage R3042): MA 10, colour slide, IIIF 4252x2610 | reference photograph | CC BY-NC-SA 4.0 |
| Montecchi 2019 (*Contare a Haghia Triada*, CNR eprints 23866): colour plates of HT 20, 27, 31, 94a, 100, 123a | colour test photographs | volume CC BY-NC-ND 2.5; photographs © Heraklion Archaeological Museum |
| Heraklion Archaeological Museum collection (ca.heraklionmuseum.gr): 19 Linear A-inscribed objects, 700 px, watermarked | colour views of non-tablet inscriptions | no licence stated: local research copy only |
| INSCRIBE (inscribercproject.com, ERC, Bologna): 3D models of 72 Linear A objects; 57 tablet faces registered with their GORILA image maps | relit renders for the v3r experiment (not in the default reader) | all rights reserved by INSCRIBE; local research copy (see the legal basis below); models, renders and weights stay local |

### Better sources (surveyed 2026-09-28)

The photographs above are GORILA's plates as 150 dpi grayscale scans; CEFAEL serves the same scans. SigLA's
drawings are Krita raster tracings of GORILA's drawings, one layer per sign (Salgarella and Castellan 2021, §3.2). They
therefore carry no stroke paths, and they record GORILA's draughtsman and SigLA's tracer before the scribe. That may be
why the drawings did not recover scribal hands (R720, R721).

The sources that would change this are not open:
- **INSCRIBE** (ERC, Bologna) has 3D models of **72 Linear A objects** (48 tablets, most from Khania and Phaistos),
  listed at inscribercproject.com/Linear_A.php. They are for viewing; reproduction needs written permission. A local
  research copy is used for the render experiment above.
- **RTI** of Linear A exists (Giorgi and Lopez 2026, doi:10.1016/j.daach.2026.e00508; the Greco and Flouda
  acquisitions at Heraklion), unreleased.
- The **EFA photothèque** publishes only ~7% of its holdings. Its one public Linear A slide (MA 10) resolves individual
  strokes and their overlaps at about four times GORILA's resolution.

Any of the three would allow stroke-level (ductus) features, which item E needs, and relit renderings for the reader.

**Legal basis for the local copies (Germany):**
- §§ 44b, 60c and 60d UrhG allow text and data mining and copies for non-commercial scientific research.
- § 68 UrhG (since 7 June 2021) removes related rights from faithful reproductions of public-domain visual works.

Drawings and tracings are not covered by § 68. Do not redistribute non-commercial material or material without a
stated licence. RILA-S1 is not used anywhere.

## Running it

Use a torch environment (Python 3.14, CUDA) for training and reading. The dataset builders need
only PIL and numpy. Paths come from `config.py`:
- `LINA_SIGNREADER_WORK` holds indexes, crops, models and results. It defaults to the gitignored
  `data/intake/local/signreader`. The default reader's models are those of arm b of the registered PR #14 test (the
  work directory `build_default_pr14.py b ARMS/b` prepared): point `LINA_SIGNREADER_WORK` at it to read with the
  default. The previous default (43fe7cf maps), the k-fold readers and the pr14 build stay in the main work directory
  (MAIN below).
- `LINA_IMAGE_CATALOGUE` holds the downloaded catalogue. It defaults to `data/intake/local/image_catalogue`; see
  `tools/image_catalogue/`.
- `LINA_SEED_OFFSET` is added to the seed of every default trainer (detector, v1, v2, v3, word breaks). Unset, it is 0
  and the seeds are as before.

```
# 0. images: lineara.xyz images in data/intake/upstream/lineara_files/images/ (from the lineara.xyz repository);
#    SigLA and linearb.xyz data via tools/image_catalogue/ (sigla_scrape.py, sigla_annotations.py,
#    linearb_xyz_fetch.py, linearb_xyz_manifest.py)
python extract_imagemaps.py      # sign boxes from the lineara.xyz clone
python build_dataset.py          # index.json (splits by document; held-out documents -> test)
python la_code_labels.py         # Unicode sign -> lineara.xyz label table (for SigLA / Linear B)
python build_sigla.py            # index_sigla.json
python lb_parse.py; python lb_sizes.py; python build_lb.py   # index_lb.json
python train_detector.py 12      # ~40 min on an RTX 5070 Ti (add --with-lb for detector v2, ~55 min)
python train_classifier.py 30    # v1, ~20 min
python train_classifier_v2.py 18 12   # v2, ~5 min
python train_classifier_v3.py 15 10   # v3, ~15 min (needs ~10 GB of GPU memory)
python select_classifiers.py     # the classifier set and v3 test-time windows, chosen on val
python train_classifier_v4.py 12  # v4 (cross-view distillation; not adopted), ~20 min; --no-kd = the ablation
python train_classifier_kfold.py 12 8   # five cross-validated readers, ~52 min
python collation_kfold.py        # misregistered image maps and two-view transcription flags, with controls
python collation_control.py      # the planted-error control on the held-out documents alone
python build_boundaries.py; python train_boundary.py 25; python boundary_combo.py   # word breaks, ~6 min
python reader.py eval            # scores on the held-out documents (--det det_frcnn_v2.pt for detector v2)
python rescore.py                # the same readings scored against the baseline and against R710's current corpus
python reader.py read IMAGE.jpg --overlay out/   # read any image; writes a picture with boxes and labels

# INSCRIBE renders (local experiment, INSCRIBE-derived; WORK must lie outside the repository). The registration of the
# GORILA image maps onto the reliefs (boxes.json) is made outside this repository.
python build_inscribe.py         # renders of the registered faces -> index_inscribe.json (LINA_INSCRIBE_REG, LINA_INSCRIBE_PLY)
python train_classifier_v3r.py base --no-renders; python train_classifier_v3r.py r4 --src-weight 4   # (also r1, r2)
python compare_v3r.py base r4    # paired comparison on the held-out documents
python eval_renders_v3r.py cls_v3.pt cls_v3r_base.pt cls_v3r_r4.pt   # reading the renders of KH 5 and PH 6
python train_classifier_kfold_v3r.py kbase --no-renders; python train_classifier_kfold_v3r.py kren --src-weight 4
python compare_kfold_v3r.py kbase kren   # the registered Khania/Phaistos test

# PR #14's corrected image maps (registered in compare_kfold_pr14.py before any arm was trained; WORK holds
# data/index_sigla.json and data/index_lb.json; everything else goes to <WORK>/pr14)
python build_pr14.py --clone LINEARA_CLONE_WITH_9c81beb --pr-state PR14_BUILT_TREE   # both arms' data, no training
python train_classifier_kfold_pr14.py a a; python train_classifier_kfold_pr14.py b b   # about 45 min each
python train_classifier_kfold_pr14.py a a2 --seed-offset 100   # the noise control, about 45 min
python compare_kfold_pr14.py a b a2      # the registered test
python describe_pr14.py a b a2           # where the secondary differences come from (descriptive, after the test)

# The default reader retrained on PR #14's maps (registered in compare_default_pr14.py before any arm was trained).
# MAIN is the work directory that holds the pr14 build above; ARMS is the arms' parent directory (a folder
# outside the repository). On 2026-10-12 the whole sequence took about 50 minutes per arm, 24-33 of them the
# detector. A driver outside the repository (ARMS/run_driver.py) runs it at Idle priority, after committing the
# registration: it checks the committed code, the library versions and the free GPU memory before every step. Arm b's
# work directory now holds the default reader.
python build_default_pr14.py a ARMS/a --main MAIN     # also b ARMS/b and a2 ARMS/a2; data only
# then for each arm, with LINA_SIGNREADER_WORK=ARMS/<arm> (and LINA_SEED_OFFSET=100 for a2 only):
python build_default_pr14.py <arm> ARMS/<arm> --main MAIN --check   # also checks LINA_SEED_OFFSET
python train_detector.py 12; python train_classifier.py 30; python train_classifier_v2.py 18 12
python train_classifier_v3.py 15 10; python select_classifiers.py
python build_boundaries.py; python train_boundary.py 25; python boundary_combo.py
python reader.py eval; python rescore.py
python eval_rulings_pr14.py --common-index ARMS/b/data/index.json   # ruling lines and the extra readings
# and once all three arms are done:
python compare_default_pr14.py --root ARMS --main MAIN   # the registered test; --expectation prints the expectation

# benchmark against BOTHROS (its clone in BOTHROS_DIR; lineara.xyz photographs under BOTHROS_IMAGES at the relative
# paths of its la_oracle.json; its eval/eval_classifier_oracle.py, run with its weights, writes the per-item records
# RECORDS; the 2026-10-21 rerun rebuilt RECORDS from the rows of the 2026-09 results)
# with LINA_SIGNREADER_WORK=ARMS/b (the default's directory; it has no sign table, hence --labels):
python make_bench_work.py BENCH --labels MAIN/la_code_labels.json   # indexes with BOTHROS's tablets out of train/val
# with LINA_SIGNREADER_WORK=BENCH: train_classifier.py 30; train_classifier_v3.py 15 10 (train_classifier_v2.py 18 12
# for v2); copy results/classifier_choice.json from ARMS/b (the choice is made on its val split); then
python benchmark_bothros.py --cls v3 --strata-index MAIN/data/index.json --bothros-records RECORDS   # the default
python benchmark_bothros.py --cls v1,v3 --tta 0.12 --strata-index MAIN/data/index.json --bothros-records RECORDS
# --tta 0.12: one window for v3, as in 2026-09 (default: the windows chosen on val); --strata-index
# MAIN/data/index.json: lineara.xyz 43fe7cf's maps, the strata of 2026-09 (default: BENCH's own index, PR #14's maps)
# each run overwrites BENCH/results/benchmark_bothros.json: keep a copy per configuration. RECORDS needs only meta and,
# per box, tablet, gt_idx, top5, top5_probs, correct1, correct5 (rebuilt on 2026-10-21 from the bothros rows of the
# 2026-09 results). The 2026-09 bench: the same with LINA_SIGNREADER_WORK=MAIN for make_bench_work.py and the choice
# copied from MAIN.
python benchmark_bothros.py --resummarise COPY.json   # a copy of a stored result, scored again from its rows with
# today's stratum definitions (the rows keep their stored registrations; no torch): writes COPY.resummarised.json
# next to it; --versus OTHER.json adds a sign-by-sign comparison with another stored configuration. The figures for
# 54 signs of the 2026-09 runs come from re-summarised copies of their results.
```

The models of the main work directory and the 2026-09 benchmark's classifiers were trained before `build_dataset.py`
found the lineara.xyz images saved under escaped file names ('?', '<', '>'; fixed 2026-10-04). The main work directory
holds the previous default (v1 + v3, 43fe7cf maps), v4, detector v2 and the collation readers. The INSCRIBE runs, both
PR #14 tests, the default adopted on 2026-10-12 and the 2026-10 benchmark's classifiers were trained with those images.
Rebuilding `index.json` from the 43fe7cf clone now adds those 27 images (235 boxes: 25 training images and 2 validation
images, none held out). Ten of the new training boxes are '*21M' (on PH(?)31a/b). That brings '*21M' from 4 to 14
training boxes and makes it a class, so there are 154 classes instead of 153 and the class numbers after it shift by
one. `build_sigla.py` takes its splits from `index.json`, so four SigLA documents then change split: KNZg<21> and THE8
move to training, PE6 and PHWc42 to validation. Otherwise the three dataset indexes are reproduced exactly.
