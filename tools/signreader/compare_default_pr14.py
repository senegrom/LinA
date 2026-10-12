"""PR #14 comparison of the default reader, step 4 (the registered test): does the whole default reader, retrained on
lineara.xyz PR #14's corrected image maps, become the default?

Registered in the commit that adds this file. At that point the arms' work directories had been prepared
(build_default_pr14.py) and nothing had been trained on them. The run's driver refuses to start or resume unless
tools/signreader is committed and its tree is the one recorded at the first start (<ROOT>/logs/registration.json), and
this script checks that its decisive files (build_default_pr14.DECISIVE) are those of that tree.

Why. The k-fold comparison (compare_kfold_pr14.py; registered in 3cae0d7, run in bf3479e) found that a classifier
trained on PR #14's maps reads the crops the corrections leave alone no better and no worse (-0.10 points, p = 0.72;
a noise-control run differed as much). Its one clear effect: ruling lines, which lineara.xyz stores as the numeral 10,
become a class of their own ('—'). The default reader is more than one classifier: a detector, three classifiers of
which a set is chosen on validation, a sequence model whose weight is chosen on validation, a word-break model, and
numeral components added up (layout.to_tokens: 90 + 7 -> 97). A ruling line read as 10 can add 10 to a total or stand
as a numeral of its own; a '—' ends a numeral, and scoring.pred_tokens ignores it. This test retrains the whole reader
on each arm and decides whether the reader trained on PR #14's maps replaces the default.

Arms (build_default_pr14.py; one work directory each under --root, LINA_PR14D_ROOT or signreader_pr14d beside WORK):
  a   the maps and pictures of lineara.xyz upstream master 9c81beb (build_pr14.py's index_a.json and
      items_image_map_a.json);
  b   PR #14's maps and the pictures it replaces (index_b.json and items_image_map_b.json);
  a2  arm a again with LINA_SEED_OFFSET=100: every trainer's seed 709 becomes 809. This noise control measures how
      far two runs on the same data differ end to end.
Arms a and b share seed 709 and the order of their training images (common random numbers), so b - a carries less
run-to-run variation than a2 - a, as far as seeds survive GPU nondeterminism. In the k-fold comparison, which had the
same design, arms a and b disagreed on 1,271 of the unchanged crops and arms a and a2 on 1,295: the shared seed kept b
barely closer to a. Condition 3 below measures b - a against a full retrain's variation, so it leans towards ADOPT for
harms no larger than one noise draw.
Shared: the SigLA and Linear B indexes of the main work directory; the splits (arm b keeps arm a's split of every
tablet, and the 24 held-out documents of config.HELDOUT_DOCS are test in both); the recipe and epochs of the default
reader. Each arm runs, in its own work directory:
  train_detector.py 12; train_classifier.py 30; train_classifier_v2.py 18 12; train_classifier_v3.py 15 10;
  select_classifiers.py; build_boundaries.py; train_boundary.py 25; boundary_combo.py; reader.py eval; rescore.py;
  eval_rulings_pr14.py --common-index <arm b>/data/index.json.
These are the commands and epochs of the current default models (their results files record 12, 30, 18 + 12, 15 + 10
and 25 epochs). The current default differs from arm a in its maps (lineara.xyz 43fe7cf, before PR #13's five map
fixes) and in 27 pictures that build_dataset.py skipped then (escaped file names). It is reported as context only.

Evaluation. Each arm's results/reader_eval_<tag>.json, tag being the classifier set the arm chose on validation, as
reader.py names it. Per-document scores are recomputed from the stored readings with scoring.py (gold_tokens,
pred_tokens, score), per view: photographs (22 documents) and drawings (23). Metrics, pooled over a view's documents:
  signs found (sign_recall)      matched signs / gold signs
  sign precision                 matched signs / predicted signs
  numeral recall                 matched numerals / gold numerals
  numeral precision              matched numerals / predicted numerals (computed here; scoring.py is unchanged)
  whole words (word_recall)      words read exactly / gold words
Paired test per view (`paired_test`), b against a and a2 against a. The unit is the document.
- p: two-sided exchange test. Each document's pair of scores (arm a's, arm b's) is swapped or not, and the statistic
  is the pooled difference b - a. For signs found and the other recalls both arms share the denominator, so this is the
  sign-flip test on the per-document differences in matched counts (`signflip_p` computes the same p another way), and
  the difference is their sum over the sum of gold (the ratio estimate). Exact: every swap pattern of the documents
  that differ (at most 23 here); with more than EXACT_MAX documents, 200,000 random patterns (as
  compare_kfold_v3r.tablet_tests). This p is the test.
- interval: 95 % percentile interval of the pooled difference over 10,000 document bootstrap resamples. It is
  descriptive: with few differing documents it can exclude zero while the exact p cannot go below 2 / 2^m (0.25 for
  three documents).
- each test draws from its own generator, seeded with SEED and the CRC-32 of the test's name.

DECISION RULE (registered; alpha 0.05, two-sided)
  Configuration: the README headline. Detected boxes, each arm's own classifier set and sequence-model weight chosen on
  its own validation split, and the word-break model (reader.py eval's mode detected+lm+wb), scored against the frozen
  baseline corpus (data/lineara.xyz/inscriptions.json, pinned) as reader.py eval scores it.
  Primary: signs found, on photographs and on drawings, each view on its own. Every arm has the same gold signs per
  document, so conditions 1 and 3 are decided on whole signs: delta is arm b's matched signs minus arm a's, summed over
  the view's documents, and the noise delta is a2's minus a's.
  A harm counts on a view when all three hold there:
    1. delta < 0: arm b finds fewer signs than arm a;
    2. the two-sided document-level p of b against a is below 0.05;
    3. |delta| > |noise delta|: arm b's loss is larger in size than the noise control's difference on the same view,
       whatever the sign of that difference.
  ADOPT if no harm counts on either view: the reader trained on PR #14's maps (arm b's models) becomes the default.
  KEEP otherwise: the default reader stays as it is.
  PENDING_NOISE_CONTROL while a2 has not run, if conditions 1 and 2 hold on a view.
  CHECKS_FAILED in place of any of these when a check fails (below).
  Ties are not harms (delta = 0, p of exactly 0.05, |delta| = |noise delta|). No gain has to be shown: PR #14's maps
  are corrections, and the test asks whether training on them costs signs. A loss in sign precision or in whole words
  is reported and does not block ADOPT, and neither does arm b scoring below the current default (which was itself
  chosen among several runs).
  Deviation from compare_kfold_pr14.py, whose noise clause also required the noise control to be not significant:
  here condition 3 compares sizes only, because ADOPT is what the rule returns when nothing is shown and the test is
  weak (see the positive control), and that clause would make a harm still harder to count. The noise control's own p
  is reported with the primary, and a KEEP resting on a view where it is below 0.05 carries the qualifier 'noise
  control significant': there the document-level test does not cover run-to-run variation, and the KEEP rests on a
  single noise draw.
  The classifier set and the sequence-model weight are chosen on each arm's own validation split. Both choices are near
  ties (on the current default's validation boxes v1 + v3 beat v3 alone by 0.15 points, and weight 0.4 beat 0.2 by
  4 of 1,332 boxes), so the arms may well choose differently; a change of set or weight is part of the treatment. The
  fixed-configuration rows (below) describe how much of a difference it explains.

Checks. Any failed check gives CHECKS_FAILED (the rule's output is still recorded, under rule_output):
- every arm evaluated the same held-out documents, with the same gold signs per document;
- each arm's recomputed scores reproduce the summary that reader.py eval stored;
- the baseline corpus is the pinned one (build_default_pr14.PINNED; it scores every arm and trains each arm's sequence
  model);
- the primary's exact p equals `signflip_p` of the same per-document differences;
- when the driver's registration record exists, the decisive files are those of the registered tree.
Before any of that, an arm is refused (SystemExit) unless it was prepared from the pinned data (index, SigLA and
Linear B indexes) and trained with its registered seed offset and recipe: the epochs above (stages 18 + 12 and
15 + 10), v1's classes equal to the arm's index's, and v2's and v3's training crops equal to the counts of the arm's
indexes (those trainers skip a picture that fails to open without a message).

POSITIVE CONTROL (registered; computed after the runs and reported with the verdict, which it does not change).
ADOPT means that no harm was detected, and the test is weak: on the current default's stored runs, the reader's own
headline change (v1 + v2 -> v1 + v3) was +3.3 points of signs found on photographs with p = 0.10. So, per view, harms
of 1, 2, 3, 4, 5, 6, 8 and 10 points (HARMS) are planted: a simulated arm b gets arm a's matched signs per document,
plus the noise control's per-document differences (a2 - a) each with a random sign, minus a binomial loss of arm a's
matched signs whose expected size is the planted harm, clipped to [0, gold]. The rule (conditions 1-3, against the
noise control's observed delta) is applied to 2,000 such draws per harm (SIMS), each from the test's own seeded
generator. Reported: the share of draws in which a harm counts, and the
smallest planted harm that counts in at least 80 % of draws (`min_detected_80`). An ADOPT does not exclude harms below
that size.

Reported, not decided. Secondary rows are not corrected for their number; a nominal p < 0.05 there is a lead.
- the numeral question, descriptive only. The ruling lines lie on three documents per view, so the exact test cannot
  go below p = 0.25 on them, and the expected effect is smaller than the differences in numeral precision between
  stored runs that differ in one component (detector v1 against v2: +3.8 and +4.1 points, p = 0.23 and 0.19).
  Reported: numeral recall and precision per view, b against a and a2 against a; eval_rulings_pr14.py's counts of
  what each arm reads at the ruling lines (detected boxes matched by its thin-box rule, and true boxes); the
  attribution: each arm's numeral recall and precision with every numeral read at a ruling line relabelled '—', i.e.
  what is left of a difference without the ruling lines; and every '—' read elsewhere, with how many split a total;
- sign precision and whole words;
- signs found with true boxes on one common box set: arm b's corrected boxes of the held-out images, read by every arm
  (mode common_boxes+lm+wb). Each arm's own index boxes differ on six held-out images, which would favour arm b by
  construction;
- the 45 images read by every arm with one fixed configuration (eval_rulings_pr14.FIXED: v1 + v3, v3 margin 0.12,
  sequence-model weight 0.4, the current default's), with detected and with common true boxes;
- the other faces of the held-out tablets (13 faces, each a photograph and a drawing: 186 gold signs and 70 gold
  numerals per view), with detected and with common true boxes. They hold TY 3b, the only held-out face where a ruling
  line read as 10 would join a numeral (two of its four), so the totals mechanism can be seen there, descriptively;
- the headline readings scored against R710's current corpus (rescore.CORPORA, as rescore.py scores them);
- arms a, b and a2 against the current default (the main work directory's reader_eval_v1+v3.json), as context.
The output also records both corpora's SHA-256, each arm's classifier candidates, sequence-model weight curve and v3
window margins, the code state (HEAD, tools/signreader's tree, uncommitted changes, the decisive files' blobs) and the
noise control's p.

Expectation, stated before any run (`--expectation` reproduces the counts from the two pinned indexes, and the power
from the main work directory's stored runs):
- ruling lines. PR #14's map has 12 on the 45 held-out images that reader.py eval reads, on three documents: HT 117a
  (one on the photograph, one on the drawing), HT 86a (one and one) and TY 3a (four and four). In arm a's maps 11 of
  them are boxes labelled 10; TY 3a's fourth one on the photograph has no box. 7 more lie on held-out faces that
  reader.py eval does not read (HT 9b, TY 3b, ZA 15b). Arm a should read most ruling lines it finds as 10, and arm b
  most as '—', as in the k-fold runs (arm a 74 of 82 as 10, arm b 75 of 82 as '—'). With the true boxes, none of the
  12 has a numeral next to it in its line (two of TY 3b's do), so a ruling line read as 10 there should stand as a
  numeral of its own rather than change a total.
- numerals. Read with their own map labels on their own true boxes, arm a's labels give 5 more predicted numerals than
  arm b's on the photographs (177 against 172) and 6 more on the drawings (181 against 175), and one numeral fewer
  matched on the drawings (162 against 163 of 172; 163 of 171 for both on the photographs): numeral precision 2.7 and
  3.6 points higher for arm b. The reader finds fewer numerals than the maps hold, so for it numeral precision should
  rise for arm b by a few points. Through the ruling lines, numeral recall should move by about one numeral at most
  per ruling line read differently (6 per view). '—' read on numeral strokes elsewhere would move it too; those are
  recorded.
- signs found: no change beyond the noise control. Ruling lines are not signs, and the corrections change about 2 % of
  the lineara.xyz training crops.
- power: with two stored runs of the current default that differ only in the detector (v1 + v2 with detector v1 and
  with detector v2; delta -11 of 513 gold signs on photographs, +7 of 527 on drawings) standing in for arm a and the
  noise control, the positive control counts a planted harm in at least 80 % of draws only from 6 points on
  photographs and from 5 on drawings (1 to 6 points: 6, 17, 31, 50, 69 and 82 % of draws on photographs; 10, 28, 54,
  76, 92 and 98 % on drawings). An ADOPT is therefore expected to leave harms of up to 5-6 points unexcluded.

Claim ceiling. Agreement with the corpus transliteration (lineara.xyz, after GORILA) on the 24 held-out documents
(22 photographs, 23 drawings), for the whole reader. ADOPT means that no harm was detected: harms smaller than the
positive control's 80 % size are not excluded. One run per arm plus one noise control: differences no larger than the
noise control's are not resolved, and larger ones only as far as the document-level test reaches. Nothing here bears
on whether PR #14's readings are right; that rests on the PR's own evidence (crops of the printed GORILA pages,
overlays of the maps on the site's pictures).

Usage: compare_default_pr14.py [--root DIR] [--main DIR] [--expectation]
  --root         the arms' parent directory (default: LINA_PR14D_ROOT, else signreader_pr14d next to config.WORK)
  --main         the main work directory, for the current default's readings and the pr14 indexes (default:
                 config.WORK; only read)
  --expectation  print the expectation from the pinned indexes and the stored runs, and stop (no arm results needed)
Output: <ROOT>/results/compare_default_pr14.json
"""
import argparse
import json
import os
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

import build_default_pr14 as bd
import eval_rulings_pr14 as er
import scoring as sc
from build_pr14 import classifier_boxes
from config import WORK
from layout import order_lines, to_tokens
from rescore import CORPORA

ALPHA = 0.05
EXACT_MAX, FLIPS, BOOT, SEED, CHUNK = 24, 200_000, 10_000, 20261012, 1 << 15
HARMS, SIMS, POWER = (1, 2, 3, 4, 5, 6, 8, 10), 2_000, 0.8       # the positive control: points, draws, share
ARMS = ("a", "b", "a2")
VIEWS = ("photo", "drawing")
PRIMARY_MODE = "detected+lm+wb"
PRIMARY = "sign_recall"
METRICS = {"sign_recall": ("sign_matches", "gold_signs"), "sign_precision": ("sign_matches", "pred_signs"),
           "numeral_recall": ("num_matches", "gold_nums"), "numeral_precision": ("num_matches", "pred_nums"),
           "word_recall": ("word_hits", "gold_words")}
NUMERAL_METRICS = ("numeral_recall", "numeral_precision")
# secondary groups read from eval_rulings_pr14.py's readings_pr14_<tag>.json: group -> stored mode
READING_GROUPS = {"common_boxes": "common_boxes+lm+wb",
                  "fixed_config": er.FIXED_PREFIX + "detected+lm+wb",
                  "fixed_config_common": er.FIXED_PREFIX + "common_boxes+lm+wb",
                  "other_faces": er.OTHER + "detected+lm+wb",
                  "other_faces_common": er.OTHER + "common_boxes+lm+wb"}
# the numeral attribution: (images, box source) -> (readings as made, with ruling-line numerals relabelled '—')
ATTRIBUTION = {f"{scope}|{src}": (f"{pre}{er.WB[src]}", f"{pre}{er.WB[src]}{er.DASH}")
               for scope, pre in (("evaluated", ""), ("other_faces", er.OTHER)) for src in er.SOURCES}
RECIPE = {"detector_results.json": ("epochs", 12), "classifier_results.json": ("epochs", 30),
          "classifier_v2_results.json": ("stages", {"stage1": 18, "stage2": 12}),
          "classifier_v3_results.json": ("stages", {"stage1": 15, "stage2": 10}),
          "boundary_results.json": ("epochs", 25)}
TRAINER_RESULTS = tuple(RECIPE)
DEFAULT_TAG = "v1+v3"     # the current default reader's classifier set (the main work directory)
STORED_RUNS = ("v1+v2", "v1+v2_det_frcnn_v2")   # stored runs of the current default that differ only in the detector
FATAL = ("held_out_docs_equal", "gold_signs_equal", "baseline_corpus_pinned", "exact_p_is_signflip_p",
         "code_registered")


# ----------------------------------------------------------------------------- the decision rule (torch-free)

def decide(views: dict) -> dict:
    """The registered decision rule. views: {'photo': v, 'drawing': v}, each v = {'delta': arm b's matched signs minus
    arm a's (an int), 'p': p of b against a, 'noise_delta': a2's minus a's (an int; None until the noise control has
    run), 'noise_p': p of a2 against a (None until then)}, all on signs found, whose gold count every arm shares."""
    per, harm, pending, noisy = {}, False, False, False
    for view in VIEWS:
        v = views[view]
        for key in ("delta", "noise_delta"):
            if v[key] is not None and not isinstance(v[key], int):
                raise TypeError(f"{key} must be a whole number of signs, not {v[key]!r}")
        candidate = v["delta"] is not None and v["p"] is not None and v["delta"] < 0 and v["p"] < ALPHA
        counts = candidate and v["noise_delta"] is not None and abs(v["delta"]) > abs(v["noise_delta"])
        noise_significant = v.get("noise_p") is not None and v["noise_p"] < ALPHA
        pending = pending or (candidate and v["noise_delta"] is None)
        harm = harm or counts
        noisy = noisy or (counts and noise_significant)
        per[view] = {"candidate_harm": candidate, "harm_counts": counts, "noise_control_significant": noise_significant}
    return {"verdict": "KEEP" if harm else ("PENDING_NOISE_CONTROL" if pending else "ADOPT"),
            "qualifier": "noise control significant" if noisy else None, "views": per}


# ----------------------------------------------------------------------------- the per-document test (torch-free)

def _ratio(n, d):
    return float(n / d) if d else None


def _pooled_diff(X, totals, dn, dd):
    """The pooled difference b - a after swapping the documents marked 1 in each row of X (0 / 1 floats)."""
    na, da, nb, db = totals
    sn, sd = X @ dn, X @ dd
    with np.errstate(divide="ignore", invalid="ignore"):
        return (nb - sn) / (db - sd) - (na + sn) / (da + sd)


def paired_test(rows: list, name: str) -> dict:
    """rows: per document (num_a, den_a, num_b, den_b), e.g. (matched signs, gold signs) of arm a and of arm b.
    Returns both pooled values, their difference b - a, the two-sided p of the exchange test (exact when at most
    EXACT_MAX documents differ), and a 95 % document-bootstrap interval of the difference. Swap patterns that leave an
    arm without a denominator count as not extreme."""
    arr = np.asarray(rows, dtype=np.float64).reshape(-1, 4)
    na, da, nb, db = arr.T
    totals = tuple(float(x.sum()) for x in (na, da, nb, db))
    out = {"documents": len(arr), "a": _ratio(totals[0], totals[1]), "b": _ratio(totals[2], totals[3]),
           "counts_a": [int(totals[0]), int(totals[1])], "counts_b": [int(totals[2]), int(totals[3])]}
    differ = (na != nb) | (da != db)
    dn, dd = (nb - na)[differ], (db - da)[differ]
    m = len(dn)
    out["documents_differing"] = m
    if out["a"] is None or out["b"] is None:
        return {**out, "diff": None, "p": None, "exact": None, "ci95": None}
    obs = out["b"] - out["a"]
    thr = abs(obs) - 1e-12
    rng = np.random.default_rng([SEED, zlib.crc32(name.encode("utf-8"))])
    if m == 0:
        p = 1.0
    elif m <= EXACT_MAX:
        # Swapping every document negates the statistic, so the patterns that leave the last document unswapped give
        # the distribution of its absolute value.
        half, bits, hits = 1 << (m - 1), np.arange(m - 1), 0
        for s in range(0, half, CHUNK):
            codes = np.arange(s, min(s + CHUNK, half), dtype=np.int64)
            X = np.zeros((len(codes), m))
            X[:, :m - 1] = (codes[:, None] >> bits) & 1
            hits += int(np.sum(np.abs(_pooled_diff(X, totals, dn, dd)) >= thr))
        p = hits / half
    else:
        hits = 0
        for s in range(0, FLIPS, 20_000):
            X = rng.integers(0, 2, size=(min(20_000, FLIPS - s), m)).astype(np.float64)
            hits += int(np.sum(np.abs(_pooled_diff(X, totals, dn, dd)) >= thr))
        p = (hits + 1) / (FLIPS + 1)
    idx = rng.integers(0, len(arr), size=(BOOT, len(arr)))
    with np.errstate(divide="ignore", invalid="ignore"):
        boot = nb[idx].sum(1) / db[idx].sum(1) - na[idx].sum(1) / da[idx].sum(1)
    boot = boot[np.isfinite(boot)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {**out, "diff": obs, "p": p, "exact": m <= EXACT_MAX, "ci95": [float(lo), float(hi)]}


def signflip_p(d) -> float:
    """Exact two-sided sign-flip p of whole-number per-document differences d: the share of the 2^m sign patterns of
    the m non-zero differences whose sum is at least |sum(d)| in size. For signs found (the same gold count per document
    in both arms) this is paired_test's exact p; the positive control uses it because it is fast."""
    d = [int(x) for x in d if int(x) != 0]
    obs, total = abs(sum(d)), sum(abs(x) for x in d)
    counts = np.zeros(2 * total + 1, dtype=np.int64)
    counts[total] = 1
    for x in (abs(v) for v in d):
        new = np.zeros_like(counts)
        new[x:] += counts[:len(counts) - x]
        new[:len(counts) - x] += counts[x:]
        counts = new
    sums = np.abs(np.arange(-total, total + 1))
    return float(counts[sums >= obs].sum()) / float(1 << len(d))


# ----------------------------------------------------------------------------- the positive control (torch-free)

def positive_control(rows: list, name: str, harms=HARMS, sims=SIMS) -> dict:
    """The registered positive control on one view. rows: per document (arm a's matched signs, gold signs, a2's
    matched signs). For each planted harm h (points of signs found): sims draws of a simulated arm b = arm a's matches
    + the noise control's per-document differences with random signs - Binomial(arm a's matches, q), clipped to
    [0, gold], with q set so that the expected loss is h points; in each draw the rule's conditions 1-3 are checked
    against the noise control's observed delta. Returns the share of draws in which the harm counts, per h, and the
    smallest h counted in at least POWER of the draws (None if none is)."""
    arr = np.asarray(rows, dtype=np.int64).reshape(-1, 3)
    m, g, m2 = arr.T
    noise = m2 - m
    noise_delta, gold, matched = int(noise.sum()), int(g.sum()), int(m.sum())
    rng = np.random.default_rng([SEED, zlib.crc32(f"positive_control|{name}".encode("utf-8"))])
    rates, mean_loss = {}, {}
    for h in harms:
        q = min(1.0, h / 100 * gold / matched) if matched else 0.0
        hits, loss = 0, 0
        for _ in range(sims):
            b = np.clip(m + rng.choice((-1, 1), size=len(m)) * noise - rng.binomial(m, q), 0, g)
            d = b - m
            delta = int(d.sum())
            loss -= delta
            hits += int(delta < 0 and abs(delta) > abs(noise_delta) and signflip_p(d) < ALPHA)
        rates[str(h)] = hits / sims
        mean_loss[str(h)] = round(100 * loss / sims / gold, 3) if gold else None
    return {"documents": len(arr), "gold": gold, "noise_delta": noise_delta, "sims": sims, "rates": rates,
            "mean_loss_points": mean_loss,
            "min_detected_80": next((h for h in harms if rates[str(h)] >= POWER), None)}


# ----------------------------------------------------------------------------- scores from stored readings

def doc_scores(readings: dict, mode: str, data: dict | None = None) -> dict:
    """{view: {document: scoring.score of its reading, plus 'pred_nums'}} for one mode of stored readings, against the
    baseline corpus (data None) or another corpus."""
    out = {v: {} for v in VIEWS}
    for key, lines in readings.items():
        m, name = key.split("/", 1)
        if m != mode:
            continue
        doc, suffix = name.rsplit("-", 1)
        pred = sc.pred_tokens(lines)
        row = sc.score(sc.gold_tokens(doc, data), pred)
        row["pred_nums"] = len(pred[1])
        out["photo" if suffix == "Inscription" else "drawing"][doc] = row
    return out


def metric_rows(sa: dict, sb: dict, metric: str) -> list:
    """Per document (num_a, den_a, num_b, den_b) of one metric; both score sets must cover the same documents."""
    if sa.keys() != sb.keys():
        raise SystemExit(f"the two readings cover different documents: {sorted(sa.keys() ^ sb.keys())}")
    num, den = METRICS[metric]
    return [(sa[d][num], sa[d][den], sb[d][num], sb[d][den]) for d in sorted(sa)]


def compare_scores(sa: dict, sb: dict, name: str, metrics=tuple(METRICS)) -> dict:
    """{metric: {view: paired_test}} for two arms' document scores (doc_scores)."""
    return {m: {v: paired_test(metric_rows(sa[v], sb[v], m), f"{name}|{m}|{v}") for v in VIEWS} for m in metrics}


def numeral_counts(scores: dict) -> dict:
    """Pooled numeral counts and ratios of one view's document scores."""
    t = {k: sum(r[k] for r in scores.values()) for k in ("num_matches", "gold_nums", "pred_nums")}
    return {**t, "numeral_recall": _ratio(t["num_matches"], t["gold_nums"]),
            "numeral_precision": _ratio(t["num_matches"], t["pred_nums"])}


# ----------------------------------------------------------------------------- the expectation (torch-free)

def map_label_reading(images: dict, names: list, relabel: dict | None = None) -> dict:
    """Numeral and sign scores per view if a reader read every true box of the given images as its map's label (layout
    order_lines / to_tokens, no word-break model); relabel replaces labels (e.g. '—' -> '10')."""
    tot = {v: {"sign_matches": 0, "gold_signs": 0, "num_matches": 0, "gold_nums": 0, "pred_nums": 0} for v in VIEWS}
    for name in names:
        im = images[name]
        labels = [(relabel or {}).get(b[4], b[4]) for b in im["boxes"]]
        lines = to_tokens(order_lines([tuple(b[:4]) for b in im["boxes"]], labels))
        pred = sc.pred_tokens(lines)
        s = sc.score(sc.gold_tokens(im["doc"]), pred)
        t = tot["photo" if im["kind"] == "photo" else "drawing"]
        for k in ("sign_matches", "gold_signs", "num_matches", "gold_nums"):
            t[k] += s[k]
        t["pred_nums"] += len(pred[1])
    return tot


def expectation(index_a: dict, index_b: dict) -> dict:
    """From the two indexes alone: the ruling lines of PR #14's map on the held-out images, how many of them arm a's map
    labels 10 on the same box, whether a numeral stands next to each in its line when it is read as 10 (on arm b's true
    boxes), and the numeral scores of the map labels themselves."""
    rul = er.ruling_lines(index_b)
    for r in rul:
        a = index_a.get(r["image"], {"boxes": []})
        r["arm_a_label"] = next((b[4] for b in a["boxes"] if b[:4] == r["box"]), None)
        im = index_b[r["image"]]
        boxes = [tuple(b[:4]) for b in im["boxes"]]
        labels = ["10" if b[4] == er.RULING else b[4] for b in im["boxes"]]
        decoded = order_lines(boxes, labels)
        r["read_as_10"] = er.reading_at(decoded, *er.locate(decoded, tuple(r["box"])))["numeral"]
    evaluated = er.evaluated_images(index_b)
    return {"ruling_lines": [{k: r[k] for k in ("image", "kind", "pos", "evaluated", "arm_a_label", "read_as_10")}
                             for r in rul],
            "counts": {scope: {view: sum(1 for r in rul if (r["evaluated"] == (scope == "evaluated"))
                                     and view in (r["kind"], "both")) for view in ("photo", "drawing", "both")}
                       for scope in ("evaluated", "other_faces")},
            "arm_a_boxes_labelled_10": sum(1 for r in rul if r["evaluated"] and r["arm_a_label"] == "10"),
            "next_to_a_numeral": sum(1 for r in rul if r["evaluated"] and r["read_as_10"] == "merged"),
            "map_labels": {"a": map_label_reading(index_a, evaluated), "b": map_label_reading(index_b, evaluated)}}


def stored_power(main: Path) -> dict | None:
    """The positive control on two stored runs of the current default that differ only in the detector (STORED_RUNS,
    standing in for arm a and the noise control), per view; None if the main work directory lacks them."""
    paths = [main / "results" / f"reader_eval_{t}.json" for t in STORED_RUNS]
    if not all(p.exists() for p in paths):
        return None
    sa, sa2 = (doc_scores(load_json(p)["readings"], PRIMARY_MODE) for p in paths)
    return {v: positive_control([(sa[v][d]["sign_matches"], sa[v][d]["gold_signs"], sa2[v][d]["sign_matches"])
                                 for d in sorted(sa[v])], f"stored|{v}") for v in VIEWS}


def print_power(power: dict, label: str) -> None:
    for v, pc in power.items():
        print(f"{label} {v:<8} noise delta {pc['noise_delta']:+d} of {pc['gold']} gold signs; harm counted in "
              + ", ".join(f"{h} pt {r:.0%}" for h, r in pc["rates"].items())
              + f"; 80 % from {pc['min_detected_80'] or '> ' + str(HARMS[-1])} points")


def print_expectation(e: dict) -> None:
    print("ruling lines on held-out images (PR #14's map):")
    for r in e["ruling_lines"]:
        where = "read by reader.py eval" if r["evaluated"] else "other face"
        print(f"  {r['image']:<20} box {r['pos']:>3}  {where:<22}  arm a: {r['arm_a_label'] or 'no box'}  read as 10 "
              f"on the true boxes: {r['read_as_10']}")
    print(f"counts: {e['counts']}; arm a boxes labelled 10: {e['arm_a_boxes_labelled_10']}; next to a numeral: "
          f"{e['next_to_a_numeral']}")
    for arm, t in e["map_labels"].items():
        print(f"map labels, arm {arm}: " + "  ".join(f"{v} signs {t[v]['sign_matches']}/{t[v]['gold_signs']} numerals "
                                                     f"{t[v]['num_matches']}/{t[v]['gold_nums']} predicted "
                                                     f"{t[v]['pred_nums']}" for v in VIEWS))


# ----------------------------------------------------------------------------- loading the arms

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def train_crops(work: Path) -> dict:
    """The training crops v2 and v3 should record for an arm: the train-split boxes of its three indexes that those
    trainers keep (build_pr14.classifier_boxes, the same filter)."""
    out = {}
    for src, name in (("lineara", "index.json"), ("sigla", "index_sigla.json"), ("lb", "index_lb.json")):
        images = load_json(work / "data" / name)["images"]
        out[src] = sum(len(classifier_boxes(im)) for im in images.values() if im["split"] == "train")
    return out


def recipe_problems(work: Path, results: dict) -> list:
    """How an arm's trainer results depart from the registered recipe (epochs, stages, classes, training crops)."""
    out = []
    for f, (kind, want) in RECIPE.items():
        r = results[f]
        got = r.get("epochs") if kind == "epochs" else dict(Counter(h.get("stage") for h in r.get("history", [])))
        if got != want:
            out.append(f"{f}: {kind} {got}, registered {want}")
    if results["detector_results.json"].get("with_lb"):
        out.append("detector_results.json: trained with Linear B (--with-lb)")
    classes = len(load_json(work / "data" / "index.json")["classes"])
    if results["classifier_results.json"].get("classes") != classes:
        out.append(f"classifier_results.json: {results['classifier_results.json'].get('classes')} classes, the index "
                   f"has {classes}")
    want = train_crops(work)
    for f in ("classifier_v2_results.json", "classifier_v3_results.json"):
        if results[f].get("train_crops") != want:
            out.append(f"{f}: training crops {results[f].get('train_crops')}, the indexes hold {want}")
    return out


def load_arm(work: Path, arm: str) -> dict | None:
    """One arm's results (None if its reader has not been evaluated yet), after checking that the arm was prepared
    from the pinned data and trained with its registered seed offset and recipe."""
    choice_path = work / "results" / "classifier_choice.json"
    if not choice_path.exists():
        return None
    choice = load_json(choice_path)
    versions = choice["versions"]
    tag = "+".join(versions)
    ev_path = work / "results" / f"reader_eval_{tag}.json"
    if not ev_path.exists():
        return None
    man = load_json(work / "manifest.json")
    if man["arm"] != arm or man["seed_offset"] != bd.SEED_OFFSETS[arm]:
        raise SystemExit(f"{work} was prepared for arm {man['arm']} with seed offset {man['seed_offset']}")
    for name, pin in (("index.json", bd.PINNED["index_sha256"][bd.ARMS[arm]]),
                      ("index_sigla.json", bd.PINNED["sigla_index_sha256"]),
                      ("index_lb.json", bd.PINNED["lb_index_sha256"])):
        if bd.sha256((work / "data" / name).read_bytes()) != pin:
            raise SystemExit(f"{work}/data/{name} is not arm {arm}'s pinned {name}")
    missing = [f for f in TRAINER_RESULTS if not (work / "results" / f).exists()]
    if missing:
        raise SystemExit(f"arm {arm}: trainer results missing: {missing}")
    results = {f: load_json(work / "results" / f) for f in TRAINER_RESULTS}
    offsets = {f: r.get("seed_offset", 0) for f, r in results.items()}
    if set(offsets.values()) != {bd.SEED_OFFSETS[arm]}:
        raise SystemExit(f"arm {arm}: trainer results {offsets}, expected seed offset {bd.SEED_OFFSETS[arm]} in each "
                         f"of {TRAINER_RESULTS}")
    problems = recipe_problems(work, results)
    if problems:
        raise SystemExit(f"arm {arm} was not trained with the registered recipe: {problems}")
    ev = load_json(ev_path)
    if ev["classifiers"] != versions or ev["detector"] != "det_frcnn.pt" or PRIMARY_MODE not in ev["summary"]:
        raise SystemExit(f"{ev_path} is not the default reader's evaluation with word breaks")
    out = {"work": work.as_posix(), "tag": tag, "eval": ev, "versions": versions, "seed_offset": bd.SEED_OFFSETS[arm],
           "tta_margins": choice.get("tta_margins"), "candidates": choice.get("candidates"),
           "word_breaks": load_json(work / "results" / "boundary_combo.json")["choice"]}
    for key, name in (("readings", f"readings_pr14_{tag}.json"), ("rulings", f"rulings_pr14_{tag}.json")):
        out[key] = load_json(work / "results" / name) if (work / "results" / name).exists() else None
    return out


def reproduces(ev: dict, scores: dict) -> bool:
    """The recomputed pooled scores equal the summary reader.py eval stored (scoring.pooled on the same rows)."""
    return all(sc.pooled([{k: v for k, v in r.items() if k != "pred_nums"} for r in scores[v].values()])
               == ev["summary"][PRIMARY_MODE][v]["reader"] for v in VIEWS)


def code_check(root: Path) -> dict:
    """The code state now, the driver's registration record (<root>/logs/registration.json) if it exists, and whether
    the decisive files are those of the registered tree (None without a record)."""
    state = bd.code_state()
    rec_path = root / "logs" / "registration.json"
    out = {"state": state, "registration": None, "registered_blobs": None, "decisive_match": None}
    if rec_path.exists():
        rec = load_json(rec_path)
        reg = {f: bd.git("rev-parse", f"{rec['tree']}:{f}") for f in bd.DECISIVE}
        out.update(registration=rec, registered_blobs=reg,
                   decisive_match=all(reg[f] is not None and reg[f] == state["blobs"].get(f) for f in bd.DECISIVE))
    return out


# ----------------------------------------------------------------------------- main

def fmt(t: dict) -> str:
    if t["diff"] is None:
        return "n/a"
    return (f"{t['a']:.4f} -> {t['b']:.4f}  diff {t['diff'] * 100:+.2f} [{t['ci95'][0] * 100:+.2f}, "
            f"{t['ci95'][1] * 100:+.2f}]  p {t['p']:.4f}  docs differing {t['documents_differing']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path,
                    default=Path(os.environ.get("LINA_PR14D_ROOT", WORK.parent / "signreader_pr14d")))
    ap.add_argument("--main", type=Path, default=WORK)
    ap.add_argument("--expectation", action="store_true")
    a = ap.parse_args()
    idx = {}
    for d in ("a", "b"):
        p = a.main / "pr14" / "data" / f"index_{d}.json"
        if bd.sha256(p.read_bytes()) != bd.PINNED["index_sha256"][d]:
            raise SystemExit(f"{p} is not the pinned index of arm {d}")
        idx[d] = load_json(p)["images"]
    exp = expectation(idx["a"], idx["b"])
    if a.expectation:
        print_expectation(exp)
        power = stored_power(a.main)
        if power:
            print_power(power, f"power, stored runs {STORED_RUNS[0]} / {STORED_RUNS[1]}:")
        return
    arms = {arm: load_arm(a.root / arm, arm) for arm in ARMS}
    if arms["a"] is None or arms["b"] is None:
        raise SystemExit(f"arms a and b must have been evaluated (reader.py eval) under {a.root}")
    corpora = {name: {"path": p.as_posix(), "sha256": bd.sha256(p.read_bytes())} for name, p in CORPORA.items()}
    current = load_json(CORPORA["current"])
    docs = arms["a"]["eval"]["held_out_docs"]
    checks = {"held_out_docs_equal": all(x["eval"]["held_out_docs"] == docs for x in arms.values() if x),
              "baseline_corpus_pinned": corpora["baseline"]["sha256"] == bd.PINNED["baseline_corpus_sha256"]}
    warnings = {}
    scores = {}
    for arm, x in arms.items():
        if x is None:
            continue
        ev = x["eval"]["readings"]
        scores[arm] = {"headline": doc_scores(ev, PRIMARY_MODE),
                       "current_corpus": doc_scores(ev, PRIMARY_MODE, current)}
        if x["readings"] is not None:
            rd = x["readings"]["readings"]
            for group, mode in READING_GROUPS.items():
                scores[arm][group] = doc_scores(rd, mode)
            for key, (made, dashed) in ATTRIBUTION.items():
                scores[arm][f"attribution|{key}"] = doc_scores(rd, made)
                scores[arm][f"attribution|{key}{er.DASH}"] = doc_scores(rd, dashed)
            warnings[f"{arm}_readings_pinned"] = (
                x["readings"]["common_index"]["sha256"] == bd.PINNED["index_sha256"]["b"]
                and x["readings"]["lm_weight"] == x["eval"]["lm_weight"])
        if x["rulings"] is not None:
            warnings[f"{arm}_rulings_consistent"] = not x["rulings"]["consistency"]["differing_from_reader_eval"]
        checks[f"{arm}_scores_reproduce_reader_eval"] = reproduces(x["eval"], scores[arm]["headline"])
    gold = {arm: {v: {d: r["gold_signs"] for d, r in s["headline"][v].items()} for v in VIEWS}
            for arm, s in scores.items()}
    checks["gold_signs_equal"] = all(g == gold["a"] for g in gold.values())
    default_path = a.main / "results" / f"reader_eval_{DEFAULT_TAG}.json"
    default = load_json(default_path) if default_path.exists() else None
    tables = {}
    for group in ("headline", "current_corpus", *READING_GROUPS):
        tables[group] = {}
        for comp, (x, y) in (("b_vs_a", ("a", "b")), ("a2_vs_a", ("a", "a2"))):
            if x in scores and y in scores and group in scores[x] and group in scores[y]:
                tables[group][comp] = compare_scores(scores[x][group], scores[y][group], f"{group}|{comp}")
    if default is not None:
        sd = doc_scores(default["readings"], PRIMARY_MODE)
        for arm in scores:
            tables["headline"][f"{arm}_vs_current_default"] = compare_scores(sd, scores[arm]["headline"],
                                                                            f"headline|{arm}_vs_default")
    head = tables["headline"]
    noise = head.get("a2_vs_a")
    views = {}
    for v in VIEWS:
        t, n = head["b_vs_a"][PRIMARY][v], (noise[PRIMARY][v] if noise else None)
        views[v] = {"delta": t["counts_b"][0] - t["counts_a"][0], "gold": t["counts_a"][1], "diff": t["diff"],
                    "p": t["p"], "noise_delta": (n["counts_b"][0] - n["counts_a"][0]) if n else None,
                    "noise_diff": n["diff"] if n else None, "noise_p": n["p"] if n else None}
    sa = scores["a"]["headline"]
    flips = []
    for arm in ("b", "a2"):
        if arm in scores:
            comp = head["b_vs_a" if arm == "b" else "a2_vs_a"][PRIMARY]
            flips += [signflip_p([scores[arm]["headline"][v][d]["sign_matches"] - sa[v][d]["sign_matches"]
                                  for d in sorted(sa[v])]) == comp[v]["p"] for v in VIEWS]
    checks["exact_p_is_signflip_p"] = all(flips)
    code = code_check(a.root)
    checks["code_registered"] = code["decisive_match"]
    dec = decide(views)
    failed = [k for k, ok in checks.items()
              if ok is False and (k in FATAL or k.endswith("_scores_reproduce_reader_eval"))]
    verdict = "CHECKS_FAILED" if failed else dec["verdict"]
    control = ({v: positive_control([(sa[v][d]["sign_matches"], sa[v][d]["gold_signs"],
                                      scores["a2"]["headline"][v][d]["sign_matches"]) for d in sorted(sa[v])],
                                    f"headline|{v}") for v in VIEWS} if "a2" in scores else None)
    rulings = {arm: {"rulings": x["rulings"]["summary"], "dash_elsewhere": x["rulings"]["dash_summary"]}
               for arm, x in arms.items() if x and x["rulings"]}
    consistency = {arm: x["rulings"]["consistency"] for arm, x in arms.items() if x and x["rulings"]}
    attribution = {arm: {key: {v: {"as_read": numeral_counts(s[f"attribution|{key}"][v]),
                                   "rulings_as_dash": numeral_counts(s[f"attribution|{key}{er.DASH}"][v])}
                               for v in VIEWS} for key in ATTRIBUTION}
                   for arm, s in scores.items() if f"attribution|{next(iter(ATTRIBUTION))}" in s}
    attribution_tests = {}
    for comp, (x, y) in (("b_vs_a", ("a", "b")), ("a2_vs_a", ("a", "a2"))):
        if x in attribution and y in attribution:
            attribution_tests[comp] = {key: compare_scores(scores[x][f"attribution|{key}{er.DASH}"],
                                                           scores[y][f"attribution|{key}{er.DASH}"],
                                                           f"attribution|{key}|{comp}", NUMERAL_METRICS)
                                       for key in ATTRIBUTION}
    numerals = {comp: {m: head[comp][m] for m in NUMERAL_METRICS} for comp in ("b_vs_a", "a2_vs_a") if comp in head}
    out = {"rule": "compare_default_pr14.py's docstring (registered before any arm was trained)",
           "root": a.root.as_posix(), "verdict": verdict, "qualifier": dec["qualifier"], "checks_failed": failed,
           "rule_output": dec, "primary": views, "noise_control": "a2" if noise else None,
           "positive_control": control,
           "arms": {arm: (None if x is None else {k: x[k] for k in ("work", "tag", "versions", "tta_margins",
                                                                    "seed_offset", "word_breaks", "candidates")}
                          | {"lm_weight": x["eval"]["lm_weight"], "lm_weight_curve": x["eval"].get("lm_weight_curve")})
                    for arm, x in arms.items()},
           "numeral_question": {"tests": numerals, "attribution": attribution, "attribution_tests": attribution_tests,
                                "rulings": rulings},
           "tables": tables, "rulings_consistency": consistency, "expectation": exp, "checks": checks,
           "warnings": warnings, "code": code, "corpora": corpora,
           "current_default": default_path.as_posix() if default else None}
    (a.root / "results").mkdir(parents=True, exist_ok=True)
    path = a.root / "results" / "compare_default_pr14.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for arm, x in arms.items():
        print(f"arm {arm}: " + ("not run" if x is None else f"{x['tag']} (v3 margins {x['tta_margins']}), LM weight "
                                f"{x['eval']['lm_weight']}, word breaks {x['word_breaks']}, seed offset "
                                f"{x['seed_offset']}"))
    for group, comps in tables.items():
        for comp, t in comps.items():
            for m, per in t.items():
                for v in VIEWS:
                    print(f"{group:<19} {comp:<27} {m:<18} {v:<8} {fmt(per[v])}")
    for arm, s in rulings.items():
        for part, summ in s.items():
            for scope in ("evaluated", "other_faces"):
                for v in VIEWS:
                    d = summ.get(scope, {}).get(v)
                    if d:
                        print(f"{part} arm {arm:<3} {scope:<12} {v:<8} " + "  ".join(
                            f"{src}: {dict(sorted(c.items()))}" for src, c in d.items()))
    for arm, per in attribution.items():
        for key, vv in per.items():
            parts = []
            for v, c in vv.items():
                r, d = c["as_read"], c["rulings_as_dash"]
                parts.append(f"{v}: precision {r['numeral_precision'] or 0:.3f} -> {d['numeral_precision'] or 0:.3f} "
                             f"(predicted {r['pred_nums']} -> {d['pred_nums']}), recall "
                             f"{r['numeral_recall'] or 0:.3f} -> {d['numeral_recall'] or 0:.3f}")
            print(f"numerals arm {arm:<3} {key:<24} " + "  ".join(parts))
    if control:
        print_power(control, "positive control:")
    print(f"checks: {checks}; warnings: {warnings}; rulings consistency: {consistency}")
    print(f"code: HEAD {code['state']['head']}, tree {code['state']['tree']}, registered "
          f"{(code['registration'] or {}).get('tree')}, decisive files match: {code['decisive_match']}")
    for v in VIEWS:
        t = head["b_vs_a"][PRIMARY][v]
        print(f"primary, signs found, {v}: {fmt(t)}; delta {views[v]['delta']:+d} of {views[v]['gold']}; noise control "
              + (f"a2 - a {views[v]['noise_delta']:+d} (p {views[v]['noise_p']:.4f})"
                 if views[v]["noise_delta"] is not None else "not run")
              + f"; harm counts: {dec['views'][v]['harm_counts']}")
    print(f"verdict: {verdict}" + (f" ({dec['qualifier']})" if dec["qualifier"] else "")
          + (f"; failed checks: {failed} (the rule gives {dec['verdict']})" if failed else ""))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
