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
| Photographs | **64.7 %** (11.2 %) | 72.5 % | 28.1 % (2.2 %) | 45.0 % |
| Drawings | **80.5 %** (11.6 %) | 81.1 % | 41.8 % (2.3 %) | 56.4 % |

Those rows use:
- the detector's boxes;
- the classifier set chosen on validation, v1 + v3;
- the sequence model, at weight 0.4 chosen on validation;
- the word-break model.

The previous reader (v1 + v2, weight 0.2) found 61.4 % / 80.3 % of signs, with precision 65.9 % / 80.7 %, and 21.0 % /
40.0 % of whole words. With the true sign boxes instead, signs found are 71.5 % on photos and 82.0 % on drawings (before:
65.9 % and 81.4 %).

For a single sign given its true box (no reading order):

| Classifier | Photos, top-1 | Photos, top-5 | Drawings, top-1 | Drawings, top-5 |
|---|---|---|---|---|
| v1 | 60.7 % | 79.9 % | 80.1 % | 93.5 % |
| v2 | 61.6 % | 79.8 % | 82.1 % | 93.8 % |
| v3 | **69.0 %** | **84.5 %** | **85.1 %** | **95.3 %** |

The choice of set was made on the validation boxes (`results/classifier_choice.json`). v1 + v3 scored 69.2 % (mean of
photos and drawings), v3 alone 69.1 %, v1 + v2 65.5 %. Adding v2 to v3 lowered the score, and so did test-time windows.

On one out-of-distribution museum photograph (KH 5, Wikimedia Commons, colour, oblique light), the v1 reader found 16
of 22 signs.

**Against the corrected corpus.** `rescore.py` scores the same readings against R710's current corpus, where every
adopted correction is applied. Seven of the 24 held-out documents change, for example `KU-RO` → `KU-RO[` (HT 85a) and
`SI` + `NE-TI` → `SI-[?]-NE-TI` (PK 1). A damaged word's legible signs still count as gold signs, but the damaged
word no longer counts as a word to be read exactly. Signs found and numerals do not move, because every legible sign is
the same in both. Whole words move slightly: photographs 28.1 % → 28.5 %, drawings 41.8 % → 41.6 %. The previous
reader moved the same way (21.0 % → 21.5 %, 40.0 % → 40.4 %). Rescoring against the baseline reproduces the stored
scores exactly.

**What the numbers mean.** The reader reproduces the editors' identifications (lineara.xyz / GORILA) from the pictures.
Agreement with the corpus measures that. It is not evidence for any reading, and the reader cannot see what the
editors could not.

### Word breaks

The sign maps record which word each sign belongs to, so every pair of neighbouring syllabic signs on a line is labelled
"break" or "no break" (`build_boundaries.py`: 4,702 pairs, 762 breaks). The spacing rule alone (gap wider than 0.45
median sign widths) finds only 38 % of the breaks.

The word-break model (`train_boundary.py`) is a ResNet-18 that looks at the stretch from the centre of the left sign
to the centre of the right one, so it sees dividers as well as spacing, plus the gap width. `boundary_combo.py` chose,
on the validation pairs, to call a break when the spacing rule fires *or* the model's probability is at least 0.75.

| Held-out pairs (865, 118 breaks) | Precision | Recall | F1 | F1 of the spacing rule |
|---|---|---|---|---|
| Photographs | 70.2 % | 56.9 % | 0.629 | 0.532 |
| Drawings | 65.3 % | 78.3 % | 0.712 | 0.558 |
| All | 67.2 % | 67.8 % | 0.675 | 0.545 |

End to end, with the v1 + v2 classifiers, whole words read correctly rise from 32.9 % to 40.0 % on drawings and from
19.8 % to 21.0 % on photographs. Sign scores do not change.

### Detector v2 (with Linear B)

`train_detector.py 12 --with-lb` adds the 553 Linear B training images whose boxes are complete (3,288 images in all).
End-to-end figures here use the v1 + v2 classifiers.

| Held-out | Detection F1 v1 | Detection F1 v2 | Signs found, v1 → v2 | Whole words, v1 → v2 |
|---|---|---|---|---|
| Photographs | 0.814 | 0.815 | 61.4 % → 59.3 % | 21.0 % → 21.6 % |
| Drawings | 0.897 | 0.903 | 80.3 % → 81.6 % | 40.0 % → 42.9 % |

None of these differences is clear of noise. The reader therefore keeps detector v1 by default (`--det det_frcnn_v2.pt`
selects v2). That also keeps the linearb.xyz material, which has no stated licence, out of the default model.

## Benchmark against BOTHROS

BOTHROS (github.com/jmacdonald263/bothros: YOLO11s detector + ConvNeXt-Tiny classifier, weights CC BY-NC-SA) reports a
Linear A "classifier oracle" of 79.3 % top-1. That is: the classifier is given the true box of each of 87 signs on 52
held-out tablets and must name the sign. BOTHROS ships those boxes.

We reproduced the 79.3 % with its benchmark weights and its own harness. All 52 photographs are byte-identical to
lineara.xyz files. For the comparison our classifiers were retrained without those 52 tablets (`make_bench_work.py`).
`benchmark_bothros.py` scores both models sign by sign.

| Signs | n | BOTHROS | ours v1 + v3 (the reader) | ours v3 | ours v1 + v2 (before v3) |
|---|---|---|---|---|---|
| all boxes (BOTHROS's protocol) | 87 | 79.3 % | 44.8 % | 41.4 % | 39.1 % |
| box confirmed by lineara.xyz, same label in both annotations, a sign we can name | 58 | 84.5 % | 65.5 % | 60.3 % | 56.9 % |
| the same signs, right answer among the top 5 | 58 | 87.9 % | 86.2 % | 87.9 % | 84.5 % |
| boxes that frame no sign (PSZa2) | 16 | 75.0 % | 0 % | 0 % | 0 % |

**Where the like-for-like comparison stands.** On confirmed boxes BOTHROS still names the sign first time more often
than our reader. Sign by sign, BOTHROS alone is right on 14 signs and ours alone on 3 (exact McNemar p = 0.013); with
v1 + v2 it was 18 against 2 (p = 0.0004). Among the top 5 the two are level (5 against 4). The v1 + v3 set was chosen on
our validation split, not on this benchmark.

**The benchmark is not clean.**
- All 16 PSZa2 boxes lie on blank stone or on the paper background, checked at full resolution. The inscription runs
  down the right edge and across the lower fragment; lineara.xyz boxes only the drawing of PSZa2, not this photograph.
- BOTHROS's benchmark weights still name 12 of these 16 blank patches correctly, with median confidence 0.79. Pixels
  without a sign cannot carry that information, so these crops were in its training data despite the held-out claim.
- Whether other held-out tablets leaked cannot be settled from outside. The checkpoint's own validation accuracy
  (0.593, on crops of its training tablets) is lower than its held-out 0.793. That fits leakage, but it also fits an
  easy held-out set: mostly one-sign roundels and frequent signs.
- One box (HTWa1298) has zero size; both harnesses skip it.
- 7 of the 69 boxes that coincide with lineara.xyz boxes are labelled differently in the two annotations:
  - RA / RA2 (HTWa1008, HTWa1011);
  - PA / PA3 and PU / PU2 (MILZb2);
  - three *409 / *411 against *409-VS / *411-VS.

  Our models follow lineara.xyz, so their "RA2" on HTWa1008 and HTWa1011 is lineara.xyz's reading of those signs.

**Known weaknesses:**
- On photographs, numerals and small strokes are often missed, and the first choice for a sign is still wrong more
  often than BOTHROS's when the right one is among the top 5 (see the benchmark).
- The detector costs about 6 points of signs found on photographs (64.7 % with its boxes, 71.5 % with the true
  boxes). A detector at higher resolution is the next lever; training one here is CPU-bound on the loader.
- Training images are mostly scans of printed plates, so accuracy on museum photos is lower.
- Rare signs fall into a RARE class.
- Labels inherit lineara.xyz conventions: '*904' is A319, and '*560' is A559.
- Word breaks on photographs are still found only about half the time.

## Data (nothing here is committed: images, drawings and weights stay local)

| Source | Use | Licence / status |
|---|---|---|
| lineara.xyz `items_image_map.js`: ~15,600 sign boxes with labels on 3,038 photos and drawings | main training and test data | the data file's author disclaims copyright; the images are GORILA plates (© École française d'Athènes), local research copies |
| SigLA (sigla.phis.me): 5,033 labelled sign boxes on 787 tracings | extra Linear A training data | CC BY-NC-SA 4.0: non-commercial; models trained with it are non-commercial too |
| linearb.xyz (github.com/mwenge/LinearBExplorer): 16,318 Linear B sign boxes; 13,211 labelled by transcription order (checked visually on 15 images) | Linear B pretraining (classifier v2, detector v2) | no licence stated: local research copy only |
| Wikimedia Commons museum photos | out-of-distribution checks | per-file free licences (see the catalogue manifest) |
| BOTHROS `eval/heldout/la_oracle.json` and benchmark weights | benchmark only | CC BY-NC-SA 4.0; not redistributed |

**Legal basis for the local copies (Germany):**
- §§ 44b, 60c and 60d UrhG allow text and data mining and copies for non-commercial scientific research.
- § 68 UrhG (since 7 June 2021) removes related rights from faithful reproductions of public-domain visual works.

Drawings and tracings are not covered by § 68. Do not redistribute non-commercial material or material without a
stated licence. RILA-S1 is not used anywhere.

## Running it

Use the torch environment (`D:/PyEnv/torch`, Python 3.14, CUDA) for training and reading. The dataset builders need
only PIL and numpy. Paths come from `config.py`:
- `LINA_SIGNREADER_WORK` holds indexes, crops, models and results. It defaults to the gitignored
  `data/intake/local/signreader`.
- `LINA_IMAGE_CATALOGUE` holds the downloaded catalogue. It defaults to `data/intake/local/image_catalogue`; see
  `tools/image_catalogue/`.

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
python build_boundaries.py; python train_boundary.py 25; python boundary_combo.py   # word breaks, ~6 min
python reader.py eval            # scores on the held-out documents (--det det_frcnn_v2.pt for detector v2)
python rescore.py                # the same readings scored against the baseline and against R710's current corpus
python reader.py read IMAGE.jpg --overlay out/   # read any image; writes a picture with boxes and labels

# benchmark against BOTHROS (its clone with weights in BOTHROS_DIR; lineara.xyz photographs under BOTHROS_IMAGES
# at the relative paths of its la_oracle.json; its eval/eval_classifier_oracle.py writes the per-item records)
python make_bench_work.py BENCH  # indexes with BOTHROS's held-out tablets moved out of train/val
# with LINA_SIGNREADER_WORK=BENCH: train_classifier.py 30; train_classifier_v2.py 18 12; train_classifier_v3.py 15 10;
# copy results/classifier_choice.json from the main work directory (the choice is made on its val split); then
python benchmark_bothros.py --cls v1,v2 --bothros-records oracle_la_classifier_la_oracle.json
```

Rebuilding the three dataset indexes with these scripts reproduces the ones used for the reported models exactly.
