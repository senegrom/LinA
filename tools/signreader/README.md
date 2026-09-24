# Linear A sign reader

A program that reads Linear A signs from images of inscriptions (photographs of the clay and published line drawings).
It finds each sign, names it, puts the signs in reading order, joins them into words and adds up numeral strokes.

Pipeline (one image in, a line-by-line reading out):

1. **Detection** (`train_detector.py`): Faster R-CNN (ResNet-50-FPN v2, COCO weights), fine-tuned to put a box
   around every sign.
2. **Classification** (`train_classifier.py`, `train_classifier_v2.py`): ResNet-34 (ImageNet weights) names each box.
   - v1 is trained on Linear A only.
   - v2 is pretrained on Linear A together with Linear B, then fine-tuned on Linear A. Linear B-only signs are masked out
     when reading.
   - The reader averages v1 and v2.
3. **Reading order and words** (`layout.py`): boxes are grouped into lines and read left to right.
   - Signs close together form a word.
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
| Photographs | **61.4 %** (11.1 %) | 65.9 % | 19.8 % (1.3 %) | 40.4 % |
| Drawings | **80.3 %** (11.5 %) | 80.7 % | 32.9 % (1.6 %) | 54.7 % |

Those rows use the detector's boxes, the v1+v2 classifier and the sequence model. With the true sign boxes instead,
signs found rise to 65.9 % on photos and 81.4 % on drawings. For a single sign given its true box (no reading order),
v2 names it correctly first time for 61.6 % of photo signs and 82.1 % of drawing signs; the right sign is among its top 5
for 79.8 % and 93.8 %.

On one out-of-distribution museum photograph (KH 5, Wikimedia Commons, colour, oblique light), the v1 reader found 16
of 22 signs.

**What the numbers mean.** The reader reproduces the editors' identifications (lineara.xyz / GORILA) from the pictures.
Agreement with the corpus measures that. It is not evidence for any reading, and the reader cannot see what the
editors could not.

**Known weaknesses:**
- There is no word-divider detection; words are split by spacing only.
- On photographs, numerals and small strokes are often missed.
- Training images are mostly scans of printed plates, so accuracy on museum photos is lower.
- Rare signs fall into a RARE class.
- Labels inherit lineara.xyz conventions: '*904' is A319, and '*560' is A559.

## Data (nothing here is committed: images, drawings and weights stay local)

| Source | Use | Licence / status |
|---|---|---|
| lineara.xyz `items_image_map.js`: ~15,600 sign boxes with labels on 3,038 photos and drawings | main training and test data | the data file's author disclaims copyright; the images are GORILA plates (© École française d'Athènes), local research copies |
| SigLA (sigla.phis.me): 5,033 labelled sign boxes on 787 tracings | extra Linear A training data | CC BY-NC-SA 4.0: non-commercial; models trained with it are non-commercial too |
| linearb.xyz (github.com/mwenge/LinearBExplorer): 16,318 Linear B sign boxes; 13,211 labelled by transcription order (checked visually on 15 images) | Linear B pretraining | no licence stated: local research copy only |
| Wikimedia Commons museum photos | out-of-distribution checks | per-file free licences (see the catalogue manifest) |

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
python train_detector.py 12      # ~40 min on an RTX 5070 Ti
python train_classifier.py 30    # v1, ~20 min
python train_classifier_v2.py 18 12   # v2, ~5 min
python reader.py eval            # scores on the held-out documents
python reader.py read IMAGE.jpg --overlay out/   # read any image; writes a picture with boxes and labels
```

Rebuilding the three dataset indexes with these scripts reproduces the ones used for the reported models exactly.
