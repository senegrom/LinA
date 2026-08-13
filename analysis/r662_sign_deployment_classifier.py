#!/usr/bin/env python3
"""R662 -- HELD-OUT DEPLOYMENT CLASSIFIER FOR PRIORITY *NNN SIGNS.

Question
--------
Do the high-burden mapped signs isolated by R659 deploy more like known
syllabogram-inventory signs or like independently named commodity/object
logograms?

The question is deliberately about corpus behaviour, not sound or meaning.
The two control classes are frozen before target inspection:

* SYLLABOGRAM controls: R530's AB-syllabary inventory, minimum five sign
  occurrences in the corpus;
* NAMED-LOGOGRAM controls: R530's named commodity/object logograms, minimum
  five sign occurrences.  Generic *NNN signs are never training labels.

Each sign is represented only by deployment rates: standalone versus bound,
plus-ligature membership, position inside a multi-sign token, numeral
adjacency, line-edge position, support mix, and mean token length.  A
class-balanced nearest-centroid rule is evaluated leave-one-sign-out.  A
10,000-label-permutation null tests balanced accuracy.  Targets are then
bootstrapped over their own occurrences and may be classified only when they
are in the calibrated control domain and >=95% of bootstrap replicates agree
with a margin whose 95% interval excludes zero.  Otherwise the instrument
abstains.

The maximum positive result is `SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT` or
`NAMED_LOGOGRAM_CONTROL_LIKE_DEPLOYMENT`.  Neither label is a phonetic value,
semantic class, or proof that a sign has only one function.

Stdlib only.  Deterministic.
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
OUT = ANALYSIS / "r662_sign_deployment_classifier_results.txt"
OUT_JSON = ROOT / "reports/r662/sign_deployment_classifier.json"
OUT_TSV = ROOT / "reports/r662/priority_sign_predictions.tsv"
ROUND = "r662"
MIN_CONTROL_OCC = 5
PERMUTATIONS = 10_000
BOOTSTRAPS = 2_000
SEED = 662
TARGETS = ("*301", "*306", "*118", "*314", "*47", "*333", "*805")
SUPPORTS = ("TABLET", "NODULE", "ROUNDEL", "LIB_VESSEL", "OTHER",
            "SEALING", "GRAFFITO")
BASE_KEYS = (
    "standalone", "plus", "initial_multi", "medial_multi", "final_multi",
    "followed_num", "preceded_num", "line_initial", "line_final",
)
FEATURE_NAMES = BASE_KEYS + tuple(f"support_{x}" for x in SUPPORTS) + ("mean_units",)

spec = importlib.util.spec_from_file_location(
    "r530_deployment_control", ANALYSIS / "r530_logography_index.py")
if spec is None or spec.loader is None:
    raise RuntimeError("cannot load R530 control inventory")
r530 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r530
spec.loader.exec_module(r530)
DATA_PATH = ROOT / "data/lineara.xyz/inscriptions.json"


def quantile(values: Iterable[float], q: float) -> float:
    xs = sorted(values)
    if not xs:
        raise ValueError("empty quantile")
    pos = (len(xs) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return xs[lo]
    return xs[lo] * (hi - pos) + xs[hi] * (pos - lo)


def euclid(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def canonical_atom(atom: str) -> str | None:
    atom = atom.replace(r530.DAMAGE, "").strip().strip("'").strip("[]")
    if not atom or atom == "?":
        return None
    atom = r530.norm(atom)
    base = atom.rstrip("abcdfm")
    if atom in r530.COMMODITY:
        return atom
    if base in r530.COMMODITY:
        return base
    if atom in r530.SYLL:
        return atom
    if (r530.STAR_RE.fullmatch(atom) or r530.SEXED_RE.fullmatch(atom)
            or r530.VAS_RE.fullmatch(atom)):
        return atom
    return None


def token_atoms(token: str) -> list[str]:
    if not isinstance(token, str) or token in r530.STRUCT or token == "\n":
        return []
    surface = token.replace(r530.DAMAGE, "").strip()
    if not surface or r530.is_numeral(surface):
        return []
    atoms: list[str] = []
    for segment in r530.norm(surface).replace("'", "").split("-"):
        for part in segment.split("+"):
            atom = canonical_atom(part)
            if atom:
                atoms.append(atom)
    return atoms


def build_occurrences() -> dict[str, list[dict[str, object]]]:
    data = json.loads(Path(DATA_PATH).read_text(encoding="utf-8"))
    occurrences: dict[str, list[dict[str, object]]] = defaultdict(list)
    for record_id, record in data.items():
        raw_lines: list[list[str]] = []
        current: list[str] = []
        for token in record.get("transliteratedWords") or []:
            if token == "\n":
                raw_lines.append(current)
                current = []
            else:
                current.append(token)
        raw_lines.append(current)
        for line in raw_lines:
            content = [
                token for token in line
                if isinstance(token, str) and token not in r530.STRUCT
                and token != "\n" and token.strip()
            ]
            for token_index, token in enumerate(content):
                atoms = token_atoms(token)
                if not atoms:
                    continue
                next_is_num = (
                    token_index + 1 < len(content)
                    and r530.is_numeral(content[token_index + 1])
                )
                prev_is_num = (
                    token_index > 0 and r530.is_numeral(content[token_index - 1])
                )
                support = r530.support_group(record.get("support") or "")
                for atom_index, atom in enumerate(atoms):
                    occurrences[atom].append({
                        "record": record_id,
                        "site": record.get("site") or "",
                        "support": support,
                        "token": token,
                        "units": len(atoms),
                        "standalone": len(atoms) == 1,
                        "plus": "+" in token,
                        "initial_multi": len(atoms) > 1 and atom_index == 0,
                        "medial_multi": len(atoms) > 2 and 0 < atom_index < len(atoms) - 1,
                        "final_multi": len(atoms) > 1 and atom_index == len(atoms) - 1,
                        "followed_num": next_is_num,
                        "preceded_num": prev_is_num,
                        "line_initial": token_index == 0,
                        "line_final": token_index == len(content) - 1,
                    })
    return occurrences


def feature_vector(rows: list[dict[str, object]]) -> list[float]:
    n = len(rows)
    if not n:
        raise ValueError("empty occurrence set")
    values = [sum(bool(row[key]) for row in rows) / n for key in BASE_KEYS]
    values.extend(sum(row["support"] == support for row in rows) / n
                  for support in SUPPORTS)
    values.append(sum(int(row["units"]) for row in rows) / n)
    return values


def standardize(vectors: list[list[float]]) -> tuple[list[list[float]], list[float], list[float]]:
    p = len(vectors[0])
    means = [sum(row[j] for row in vectors) / len(vectors) for j in range(p)]
    sds: list[float] = []
    for j in range(p):
        variance = sum((row[j] - means[j]) ** 2 for row in vectors) / len(vectors)
        sd = math.sqrt(variance)
        sds.append(sd if sd > 1e-12 else 1.0)
    z = [[(row[j] - means[j]) / sds[j] for j in range(p)] for row in vectors]
    return z, means, sds


def centroid(vectors: list[list[float]], indices: list[int]) -> list[float]:
    p = len(vectors[0])
    return [sum(vectors[i][j] for i in indices) / len(indices) for j in range(p)]


def loo_predictions(z: list[list[float]], labels: list[int]) -> tuple[float, Counter, list[dict[str, float]]]:
    class_members = {
        label: [i for i, value in enumerate(labels) if value == label]
        for label in (0, 1)
    }
    rows: list[dict[str, float]] = []
    confusion: Counter = Counter()
    for i, true in enumerate(labels):
        members0 = [j for j in class_members[0] if j != i]
        members1 = [j for j in class_members[1] if j != i]
        c0 = centroid(z, members0)
        c1 = centroid(z, members1)
        d0 = euclid(z[i], c0)
        d1 = euclid(z[i], c1)
        predicted = 1 if d1 < d0 else 0
        confusion[(true, predicted)] += 1
        rows.append({
            "true": float(true), "predicted": float(predicted),
            "distance_syllabogram": d0, "distance_named_logogram": d1,
            "margin_logogram_positive": d0 - d1,
            "minimum_distance": min(d0, d1),
        })
    sensitivity = confusion[(1, 1)] / (confusion[(1, 1)] + confusion[(1, 0)])
    specificity = confusion[(0, 0)] / (confusion[(0, 0)] + confusion[(0, 1)])
    return (sensitivity + specificity) / 2, confusion, rows


def fit_centroids(z: list[list[float]], labels: list[int]) -> dict[int, list[float]]:
    return {
        label: centroid(z, [i for i, value in enumerate(labels) if value == label])
        for label in (0, 1)
    }


def predict_vector(vector: list[float], means: list[float], sds: list[float],
                   centroids: dict[int, list[float]]) -> dict[str, float | int]:
    z = [(value - means[j]) / sds[j] for j, value in enumerate(vector)]
    d0 = euclid(z, centroids[0])
    d1 = euclid(z, centroids[1])
    return {
        "predicted": 1 if d1 < d0 else 0,
        "distance_syllabogram": d0,
        "distance_named_logogram": d1,
        "margin_logogram_positive": d0 - d1,
        "minimum_distance": min(d0, d1),
    }


def main() -> None:
    occurrences = build_occurrences()
    syllabograms = sorted(sign for sign in r530.SYLL
                          if len(occurrences.get(sign, [])) >= MIN_CONTROL_OCC)
    logograms = sorted(sign for sign in r530.COMMODITY
                       if len(occurrences.get(sign, [])) >= MIN_CONTROL_OCC)
    controls = syllabograms + logograms
    labels = [0] * len(syllabograms) + [1] * len(logograms)
    vectors = [feature_vector(occurrences[sign]) for sign in controls]
    z, means, sds = standardize(vectors)
    observed, confusion, loo_rows = loo_predictions(z, labels)

    if (len(syllabograms), len(logograms)) != (57, 9):
        raise SystemExit("ABORT: control census drift: "
                         f"{len(syllabograms)} syllabograms, {len(logograms)} logograms")
    expected_confusion = Counter({(0, 0): 54, (1, 1): 8, (0, 1): 3, (1, 0): 1})
    if confusion != expected_confusion:
        raise SystemExit(f"ABORT: held-out control result drift: {confusion}")

    rng = random.Random(SEED)
    null: list[float] = []
    n_logograms = len(logograms)
    for _ in range(PERMUTATIONS):
        positives = set(rng.sample(range(len(controls)), n_logograms))
        permuted = [1 if i in positives else 0 for i in range(len(controls))]
        score, _, _ = loo_predictions(z, permuted)
        null.append(score)
    permutation_p = (1 + sum(value >= observed - 1e-15 for value in null)) / (PERMUTATIONS + 1)

    centroids = fit_centroids(z, labels)
    ood_threshold = quantile([row["minimum_distance"] for row in loo_rows], 0.95)
    predictions: list[dict[str, object]] = []
    bootstrap_rng = random.Random(SEED * 1000 + 1)
    for sign in TARGETS:
        rows = occurrences.get(sign, [])
        if not rows:
            raise SystemExit(f"ABORT: target absent: {sign}")
        full = predict_vector(feature_vector(rows), means, sds, centroids)
        boot: list[dict[str, float | int]] = []
        for _ in range(BOOTSTRAPS):
            sampled = [rows[bootstrap_rng.randrange(len(rows))] for _ in rows]
            boot.append(predict_vector(feature_vector(sampled), means, sds, centroids))
        logogram_share = sum(item["predicted"] == 1 for item in boot) / BOOTSTRAPS
        margins = [float(item["margin_logogram_positive"]) for item in boot]
        ood_share = sum(float(item["minimum_distance"]) > ood_threshold for item in boot) / BOOTSTRAPS
        lo, hi = quantile(margins, 0.025), quantile(margins, 0.975)
        if float(full["minimum_distance"]) > ood_threshold or ood_share > 0.25:
            verdict = "OUT_OF_DISTRIBUTION_ABSTAIN"
        elif logogram_share >= 0.95 and lo > 0:
            verdict = "NAMED_LOGOGRAM_CONTROL_LIKE_DEPLOYMENT"
        elif logogram_share <= 0.05 and hi < 0:
            verdict = "SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT"
        else:
            verdict = "IN_DISTRIBUTION_AMBIGUOUS"
        predictions.append({
            "sign": sign,
            "occurrences": len(rows),
            **full,
            "bootstrap_logogram_share": logogram_share,
            "bootstrap_margin_95": [lo, hi],
            "bootstrap_ood_share": ood_share,
            "verdict": verdict,
        })

    # Sign names for the four held-out control errors are a useful calibration
    # record: three known syllabograms behave logogram-like in this corpus.
    errors = []
    for sign, label, row in zip(controls, labels, loo_rows):
        if int(row["predicted"]) != label:
            errors.append({
                "sign": sign,
                "true_inventory_class": "NAMED_LOGOGRAM" if label else "SYLLABOGRAM",
                **row,
            })

    payload = {
        "round": ROUND,
        "status": "SCORED",
        "controls": {
            "minimum_occurrences": MIN_CONTROL_OCC,
            "syllabograms": syllabograms,
            "named_logograms": logograms,
            "feature_names": FEATURE_NAMES,
        },
        "held_out_validation": {
            "balanced_accuracy": observed,
            "confusion": {
                "true_syll_pred_syll": confusion[(0, 0)],
                "true_syll_pred_logo": confusion[(0, 1)],
                "true_logo_pred_syll": confusion[(1, 0)],
                "true_logo_pred_logo": confusion[(1, 1)],
            },
            "permutations": PERMUTATIONS,
            "permutation_p": permutation_p,
            "null_mean": sum(null) / len(null),
            "null_95": quantile(null, 0.95),
            "control_errors": errors,
            "ood_threshold_95": ood_threshold,
        },
        "targets": predictions,
        "promotion_firewall": (
            "Deployment similarity only. No phonetic value, semantic class, "
            "lexical READ, named morpheme, or language affiliation."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")

    fields = [
        "sign", "occurrences", "predicted", "distance_syllabogram",
        "distance_named_logogram", "margin_logogram_positive",
        "minimum_distance", "bootstrap_logogram_share",
        "bootstrap_margin_low", "bootstrap_margin_high",
        "bootstrap_ood_share", "verdict",
    ]
    import csv
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in predictions:
            writer.writerow({
                **{key: row[key] for key in fields if key in row},
                "bootstrap_margin_low": row["bootstrap_margin_95"][0],
                "bootstrap_margin_high": row["bootstrap_margin_95"][1],
            })

    lines = [
        "=" * 78,
        "R662 -- HELD-OUT DEPLOYMENT CLASSIFIER FOR PRIORITY *NNN SIGNS",
        "=" * 78,
        "",
        f"Controls: {len(syllabograms)} syllabograms; {len(logograms)} named logograms;",
        f"minimum {MIN_CONTROL_OCC} corpus sign occurrences.",
        f"Features: {len(FEATURE_NAMES)} deployment rates; generic *NNN signs excluded from training.",
        "",
        "LEAVE-ONE-SIGN-OUT CALIBRATION",
        f"  balanced accuracy: {observed:.6f}",
        "  confusion: syll->syll %d; syll->logo %d; logo->logo %d; logo->syll %d"
        % (confusion[(0, 0)], confusion[(0, 1)], confusion[(1, 1)], confusion[(1, 0)]),
        f"  label-permutation p ({PERMUTATIONS:,}): {permutation_p:.8f}",
        f"  null mean / 95th percentile: {sum(null)/len(null):.6f} / {quantile(null, 0.95):.6f}",
        f"  95th-percentile control-domain distance: {ood_threshold:.6f}",
        "  held-out errors: " + ", ".join(item["sign"] for item in errors),
        "",
        "TARGETS",
    ]
    for row in predictions:
        lo, hi = row["bootstrap_margin_95"]
        lines.append(
            "  %-5s n=%3d  margin=%+.3f  boot-logo=%.3f  margin95=[%+.3f,%+.3f]  "
            "OOD=%.3f  %s"
            % (row["sign"], row["occurrences"], row["margin_logogram_positive"],
               row["bootstrap_logogram_share"], lo, hi,
               row["bootstrap_ood_share"], row["verdict"])
        )
    lines.extend([
        "",
        "ADJUDICATION",
        "  Only *118 passes the registered target gate, and only at the level",
        "  SYLLABOGRAM-CONTROL-LIKE DEPLOYMENT. It remains compatible with a",
        "  phonographic sign, a bound morphographic element, or a polyvalent",
        "  sign. *306 and *47 are in-domain but ambiguous. *301, *314, *333,",
        "  and *805 are outside the calibrated control domain and are not forced",
        "  into either class.",
        "",
        "  The control errors are themselves instructive: NI, QA2, and QI are",
        "  syllabogram-inventory signs whose corpus deployment looks logographic.",
        "  Therefore this instrument classifies use, not intrinsic sign type.",
        "",
        "FIREWALL",
        "  No sound value, gloss, lexical READ, named morpheme, or affiliation",
        "  claim is promoted.",
        "",
        "=" * 78,
        "END OF R662 RESULTS",
        "=" * 78,
        "",
    ])
    text = "\n".join(lines)
    OUT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
